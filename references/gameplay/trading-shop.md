<!-- origin: legacy-lessons -->
# Gameplay: Trading Shop

> Trade handshake protocol (atomic, two-phase) and shop purchase validation.
> Verify against current docs before relying on details.

## Contents

- [Trading System](#trading-system)
  - [Trade Flow](#trade-flow)
  - [Trade Logging](#trade-logging)
  - [Code Example -- Trade Execution](#code-example----trade-execution)
- [Shop / Store System](#shop-store-system)
  - [NPC Shop Definition](#npc-shop-definition)
  - [Purchase Flow (Atomic)](#purchase-flow-atomic)
  - [Sell Flow](#sell-flow)

---

## Trading System

### Trade Flow

1. **Player A sends trade request** to Player B (via RemoteEvent).
2. **Player B accepts** the request, opening the trade window for both.
3. **Both players add/remove items** to their offer. Each change is sent to the server and validated.
4. **Both players confirm** ("Ready" / "Lock in").
5. **Server validates** both players still own all offered items, both have inventory space for incoming items, and neither set of items has changed since confirmation.
6. **Atomic swap** -- server removes all offered items from both players and grants the received items. If any step fails, the entire trade is rolled back.
7. **Trade logged** with timestamp, both player IDs, and item details for dispute resolution.

### Trade Logging

```luau
local function logTrade(
    playerA: Player,
    playerB: Player,
    itemsFromA: { any },
    itemsFromB: { any }
)
    local entry = {
        timestamp = os.time(),
        playerA = { userId = playerA.UserId, name = playerA.Name },
        playerB = { userId = playerB.UserId, name = playerB.Name },
        fromA = itemsFromA,
        fromB = itemsFromB,
    }
    -- Persist to a DataStore or external logging service
    local success, err = pcall(function()
        local TradeLogStore = DataStoreService:GetDataStore("TradeLogs")
        local key = `trade_{entry.timestamp}_{playerA.UserId}_{playerB.UserId}`
        TradeLogStore:SetAsync(key, entry)
    end)
    if not success then
        warn("[TradeLog] Failed to log trade:", err)
    end
end
```

### Code Example -- Trade Execution

```luau
function InventoryManager.executeTrade(
    playerA: Player,
    playerB: Player,
    offerA: { { backpackSlot: number } },
    offerB: { { backpackSlot: number } }
): (boolean, string?)
    local dataA = InventoryManager._getPlayerData(playerA)
    local dataB = InventoryManager._getPlayerData(playerB)
    if not dataA or not dataB then
        return false, "Player data not found"
    end

    -- 1. Validate all offered items still exist
    local itemsFromA = {}
    for _, offer in offerA do
        local item = dataA.backpack[offer.backpackSlot]
        if not item then
            return false, "Player A missing offered item"
        end
        table.insert(itemsFromA, { slot = offer.backpackSlot, item = item })
    end

    local itemsFromB = {}
    for _, offer in offerB do
        local item = dataB.backpack[offer.backpackSlot]
        if not item then
            return false, "Player B missing offered item"
        end
        table.insert(itemsFromB, { slot = offer.backpackSlot, item = item })
    end

    -- 2. Validate both have space for incoming items
    local freeA = 0
    local freeB = 0
    for i = 1, MAX_BACKPACK_SLOTS do
        if dataA.backpack[i] == nil then freeA += 1 end
        if dataB.backpack[i] == nil then freeB += 1 end
    end

    -- After removing offered items, they gain slots back
    local netSpaceA = freeA + #itemsFromA - #itemsFromB
    local netSpaceB = freeB + #itemsFromB - #itemsFromA
    if netSpaceA < 0 then
        return false, "Player A does not have enough inventory space"
    end
    if netSpaceB < 0 then
        return false, "Player B does not have enough inventory space"
    end

    -- 3. Atomic swap -- remove all first, then grant all
    -- Remove from A
    for _, entry in itemsFromA do
        dataA.backpack[entry.slot] = nil
    end
    -- Remove from B
    for _, entry in itemsFromB do
        dataB.backpack[entry.slot] = nil
    end

    -- Grant B's items to A
    for _, entry in itemsFromB do
        local emptySlot = findEmptyBackpackSlot(dataA)
        if not emptySlot then
            -- Rollback: this should not happen given the space check above
            warn("[Trade] Critical: space check passed but no slot found. Rolling back.")
            -- Restore all items (rollback logic)
            for _, e in itemsFromA do dataA.backpack[e.slot] = e.item end
            for _, e in itemsFromB do dataB.backpack[e.slot] = e.item end
            return false, "Trade failed unexpectedly"
        end
        dataA.backpack[emptySlot] = entry.item
    end

    -- Grant A's items to B
    for _, entry in itemsFromA do
        local emptySlot = findEmptyBackpackSlot(dataB)
        if not emptySlot then
            warn("[Trade] Critical: space check passed but no slot found. Rolling back.")
            for _, e in itemsFromA do dataA.backpack[e.slot] = e.item end
            for _, e in itemsFromB do dataB.backpack[e.slot] = e.item end
            return false, "Trade failed unexpectedly"
        end
        dataB.backpack[emptySlot] = entry.item
    end

    -- 4. Log the trade
    logTrade(playerA, playerB, itemsFromA, itemsFromB)

    return true, nil
end
```

---

## Shop / Store System

### NPC Shop Definition

```luau
local ShopDefinitions = {
    WeaponSmith = {
        name = "Grog's Weapons",
        items = {
            { itemId = 1001, buyPrice = 100, sellPrice = 40 },
            { itemId = 1005, buyPrice = 500, sellPrice = 200 },
            { itemId = 1006, buyPrice = 2000, sellPrice = 800 },
        },
    },
    Alchemist = {
        name = "Elara's Potions",
        items = {
            { itemId = 1002, buyPrice = 25, sellPrice = 10 },
            { itemId = 1007, buyPrice = 75, sellPrice = 30 },
        },
    },
}
```

### Purchase Flow (Atomic)

1. Validate the shop and item exist.
2. Validate the player has enough currency.
3. Validate the player has inventory space.
4. Deduct currency.
5. Grant item.

If any step fails, nothing changes. Steps 4 and 5 must both succeed or both be reverted.

```luau
function InventoryManager.buyFromShop(
    player: Player,
    shopId: string,
    itemIndex: number,
    quantity: number
): (boolean, string?)
    local shop = ShopDefinitions[shopId]
    if not shop then
        return false, "Shop not found"
    end

    local listing = shop.items[itemIndex]
    if not listing then
        return false, "Item not in shop"
    end

    local totalCost = listing.buyPrice * quantity
    local playerData = InventoryManager._getPlayerData(player)
    if not playerData then
        return false, "Player data not found"
    end

    -- Validate currency
    if playerData.currency < totalCost then
        return false, "Not enough currency"
    end

    -- Validate space / stackability
    local def = getItemDef(listing.itemId)
    if not def then
        return false, "Unknown item"
    end

    if def.Stackable then
        -- Find existing stack or need a new slot
        local existingSlot = nil
        for slot, item in playerData.backpack do
            if item.itemId == listing.itemId then
                if item.quantity + quantity <= def.MaxStack then
                    existingSlot = slot
                    break
                end
            end
        end
        if existingSlot then
            playerData.currency -= totalCost
            playerData.backpack[existingSlot].quantity += quantity
            return true, nil
        end
    end

    -- Need a new slot (non-stackable or no existing stack with room)
    local emptySlot = findEmptyBackpackSlot(playerData)
    if not emptySlot then
        return false, "Inventory full"
    end

    -- Commit (atomic: currency deduction + item grant)
    playerData.currency -= totalCost
    playerData.backpack[emptySlot] = {
        itemId = listing.itemId,
        quantity = quantity,
        metadata = {},
    }

    return true, nil
end
```

### Sell Flow

```luau
function InventoryManager.sellToShop(
    player: Player,
    shopId: string,
    backpackSlot: number,
    quantity: number
): (boolean, string?)
    local shop = ShopDefinitions[shopId]
    if not shop then
        return false, "Shop not found"
    end

    local playerData = InventoryManager._getPlayerData(player)
    if not playerData then
        return false, "Player data not found"
    end

    local item = playerData.backpack[backpackSlot]
    if not item then
        return false, "No item in that slot"
    end

    -- Find sell price from shop listing
    local sellPrice = nil
    for _, listing in shop.items do
        if listing.itemId == item.itemId then
            sellPrice = listing.sellPrice
            break
        end
    end
    if not sellPrice then
        return false, "This shop does not buy that item"
    end

    if item.quantity < quantity then
        return false, "Not enough of that item"
    end

    -- Commit
    local totalValue = sellPrice * quantity
    item.quantity -= quantity
    if item.quantity <= 0 then
        playerData.backpack[backpackSlot] = nil
    end
    playerData.currency += totalValue

    return true, nil
end
```

---
