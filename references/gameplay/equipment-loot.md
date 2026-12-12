<!-- origin: legacy-lessons -->
# Gameplay: Equipment Loot

> Equipment slots, tool wiring, and server-authoritative loot/drop rolls.
> Verify against current docs before relying on details.

## Equipment System

### Equip Slots

```luau
local EQUIP_SLOTS = {
    "Weapon",
    "Helmet",
    "Armor",
    "Boots",
    "Accessory1",
    "Accessory2",
}

-- Map item categories to valid equip slots
local CATEGORY_TO_SLOT: { [string]: { string } } = {
    Weapon    = { "Weapon" },
    Helmet    = { "Helmet" },
    Armor     = { "Armor" },
    Boots     = { "Boots" },
    Accessory = { "Accessory1", "Accessory2" },
}
```

### Equip Flow

1. **Validate ownership** -- Confirm the item exists in the player's backpack.
2. **Validate slot compatibility** -- Ensure the item's category matches the target slot.
3. **Unequip current** -- If the target slot is occupied, move the current item back to backpack (requires space check).
4. **Remove from backpack** -- Take the item out of the backpack slot.
5. **Place in equip slot** -- Assign the item instance to the equipment table.
6. **Apply stat bonuses** -- Recalculate the player's stats.
7. **Update visuals** -- Attach the Tool or Accessory to the character model.

### Unequip Flow

Reverse of equip: validate backpack has space, remove from equip slot, add to backpack, remove stat bonuses, remove visual.

### Code Example

```luau
-- Inside InventoryManager (see full module in Section 11)

local function getItemDef(itemId: number)
    return ItemDefinitions[itemId]
end

local function findBackpackSlot(playerData, itemId: number, uuid: string?): number?
    for slot, item in playerData.backpack do
        if item.itemId == itemId then
            if uuid == nil or (item.metadata and item.metadata.uuid == uuid) then
                return slot
            end
        end
    end
    return nil
end

local function findEmptyBackpackSlot(playerData): number?
    for i = 1, MAX_BACKPACK_SLOTS do
        if playerData.backpack[i] == nil then
            return i
        end
    end
    return nil
end

function InventoryManager.equip(player: Player, backpackSlot: number, equipSlot: string): (boolean, string?)
    local playerData = InventoryManager._getPlayerData(player)
    if not playerData then
        return false, "Player data not found"
    end

    local item = playerData.backpack[backpackSlot]
    if not item then
        return false, "No item in that backpack slot"
    end

    local def = getItemDef(item.itemId)
    if not def then
        return false, "Unknown item"
    end

    -- Validate slot compatibility
    local validSlots = CATEGORY_TO_SLOT[def.Category]
    if not validSlots or not table.find(validSlots, equipSlot) then
        return false, "Item cannot be equipped in that slot"
    end

    -- If slot is occupied, ensure we have room to unequip
    local currentEquip = playerData.equipment[equipSlot]
    if currentEquip then
        local emptySlot = findEmptyBackpackSlot(playerData)
        if not emptySlot then
            return false, "Inventory full, cannot unequip current item"
        end
        -- Move current equipment to backpack
        playerData.backpack[emptySlot] = currentEquip
    end

    -- Move item from backpack to equipment
    playerData.equipment[equipSlot] = item
    playerData.backpack[backpackSlot] = nil

    -- Recalculate stats
    InventoryManager._recalculateStats(player)

    -- Update character visuals
    InventoryManager._updateVisuals(player, equipSlot, item)

    return true, nil
end
```

### Visual Updates

```luau
function InventoryManager._updateVisuals(player: Player, equipSlot: string, item: any?)
    local character = player.Character
    if not character then return end

    if equipSlot == "Weapon" then
        -- Remove existing tool
        for _, tool in character:GetChildren() do
            if tool:IsA("Tool") and tool:GetAttribute("EquipSlot") == "Weapon" then
                tool:Destroy()
            end
        end
        -- Add new tool if item provided
        if item then
            local def = getItemDef(item.itemId)
            local toolTemplate = ServerStorage.Tools:FindFirstChild(def.Name)
            if toolTemplate then
                local tool = toolTemplate:Clone()
                tool:SetAttribute("EquipSlot", "Weapon")
                tool.Parent = character
            end
        end
    elseif equipSlot == "Helmet" or equipSlot == "Armor" or equipSlot == "Boots" then
        -- Handle Accessories attached to the Humanoid
        local humanoid = character:FindFirstChildOfClass("Humanoid")
        if not humanoid then return end

        -- Remove old accessory for this slot
        for _, acc in character:GetChildren() do
            if acc:IsA("Accessory") and acc:GetAttribute("EquipSlot") == equipSlot then
                acc:Destroy()
            end
        end
        -- Add new accessory
        if item then
            local def = getItemDef(item.itemId)
            local accTemplate = ServerStorage.Accessories:FindFirstChild(def.Name)
            if accTemplate then
                local acc = accTemplate:Clone()
                acc:SetAttribute("EquipSlot", equipSlot)
                humanoid:AddAccessory(acc)
            end
        end
    end
end
```

---

## Loot / Drop Systems

### Rarity Weights

Standard rarity tiers with drop weights:

| Rarity    | Weight | Approximate Chance |
|-----------|--------|--------------------|
| Common    | 60     | 60%                |
| Uncommon  | 25     | 25%                |
| Rare      | 10     | 10%                |
| Epic      | 4      | 4%                 |
| Legendary | 1      | 1%                 |

### Drop Tables

Each enemy or chest defines a drop table listing which items can drop and at what rarity:

```luau
local DropTables = {
    Goblin = {
        { itemId = 1001, rarity = "Common" },
        { itemId = 1002, rarity = "Common" },
        { itemId = 1003, rarity = "Uncommon" },
        { itemId = 2001, rarity = "Legendary" },
    },
    TreasureChest = {
        { itemId = 1003, rarity = "Uncommon" },
        { itemId = 1004, rarity = "Rare" },
        { itemId = 2001, rarity = "Epic" },
        { itemId = 2002, rarity = "Legendary" },
    },
}
```

### Weighted Random Selection Algorithm

```luau
local RARITY_WEIGHTS: { [string]: number } = {
    Common = 60,
    Uncommon = 25,
    Rare = 10,
    Epic = 4,
    Legendary = 1,
}

local function weightedRandomPick(dropTable: { { itemId: number, rarity: string } }): number?
    -- Build weighted entries
    local entries = {}
    local totalWeight = 0
    for _, entry in dropTable do
        local weight = RARITY_WEIGHTS[entry.rarity] or 0
        if weight > 0 then
            totalWeight += weight
            table.insert(entries, { itemId = entry.itemId, weight = weight })
        end
    end

    if totalWeight == 0 then
        return nil
    end

    -- Roll
    local roll = math.random() * totalWeight
    local cumulative = 0
    for _, entry in entries do
        cumulative += entry.weight
        if roll <= cumulative then
            return entry.itemId
        end
    end

    -- Fallback (should not reach here)
    return entries[#entries].itemId
end
```

### Pity System (Guaranteed Drop After N Attempts)

Prevents extreme bad luck by guaranteeing a rare+ drop after a threshold of attempts with no rare+ drop.

```luau
local PITY_THRESHOLD = 50  -- guarantee rare+ after 50 kills with none

local pityCounters: { [number]: number } = {}  -- [playerId] = count since last rare+

local function rollWithPity(player: Player, dropTable): number?
    local userId = player.UserId
    pityCounters[userId] = pityCounters[userId] or 0

    local itemId = weightedRandomPick(dropTable)
    if not itemId then return nil end

    local def = getItemDef(itemId)
    local isRarePlus = def and (
        def.Rarity == "Rare" or def.Rarity == "Epic" or def.Rarity == "Legendary"
    )

    if isRarePlus then
        pityCounters[userId] = 0
        return itemId
    end

    pityCounters[userId] += 1

    if pityCounters[userId] >= PITY_THRESHOLD then
        -- Force a rare+ drop
        local rareItems = {}
        for _, entry in dropTable do
            local r = entry.rarity
            if r == "Rare" or r == "Epic" or r == "Legendary" then
                table.insert(rareItems, entry.itemId)
            end
        end
        if #rareItems > 0 then
            pityCounters[userId] = 0
            return rareItems[math.random(1, #rareItems)]
        end
    end

    return itemId
end
```

---
