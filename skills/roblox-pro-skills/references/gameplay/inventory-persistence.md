<!-- origin: legacy-lessons -->
# Gameplay: Inventory Persistence

> Persisting inventory safely, plus inventory-specific best practices.
> Verify against current docs before relying on details.

## DataStore Integration

### Serialization

Inventory data must be serialized into DataStore-safe format. Rules:

- No Instance references (no `tool`, `accessory`, or any Roblox object).
- Convert everything to plain tables of numbers, strings, and booleans.
- Prefer item ID references over storing full definition data. Definitions live in code; only instance data goes to the DataStore.

```luau
local function serializeInventory(playerData): { [string]: any }
    local serialized = {
        currency = playerData.currency,
        backpack = {},
        equipment = {},
    }

    for slot, item in playerData.backpack do
        serialized.backpack[tostring(slot)] = {
            itemId = item.itemId,
            qty = item.quantity,
            meta = item.metadata or {},
        }
    end

    for slotName, item in playerData.equipment do
        if item then
            serialized.equipment[slotName] = {
                itemId = item.itemId,
                qty = item.quantity,
                meta = item.metadata or {},
            }
        end
    end

    return serialized
end

local function deserializeInventory(saved: { [string]: any }): { [string]: any }
    local playerData = {
        currency = saved.currency or 0,
        backpack = {},
        equipment = {
            Weapon = nil,
            Helmet = nil,
            Armor = nil,
            Boots = nil,
            Accessory1 = nil,
            Accessory2 = nil,
        },
    }

    if saved.backpack then
        for slotStr, data in saved.backpack do
            local slot = tonumber(slotStr)
            if slot then
                playerData.backpack[slot] = {
                    itemId = data.itemId,
                    quantity = data.qty or 1,
                    metadata = data.meta or {},
                }
            end
        end
    end

    if saved.equipment then
        for slotName, data in saved.equipment do
            playerData.equipment[slotName] = {
                itemId = data.itemId,
                quantity = data.qty or 1,
                metadata = data.meta or {},
            }
        end
    end

    return playerData
end
```

### Handling Large Inventories

- **DataStore limit**: 4MB per key (4,194,304 bytes).
- Each item slot serializes to roughly 50-200 bytes depending on metadata. A 500-slot inventory with moderate metadata is well under 1MB.
- If inventories grow very large, split across multiple DataStore keys (e.g., `inv_backpack`, `inv_equipment`, `inv_overflow`).
- Use `HttpService:JSONEncode()` to estimate payload size before saving:

```luau
local HttpService = game:GetService("HttpService")

local function estimateSize(data: any): number
    local json = HttpService:JSONEncode(data)
    return #json
end
```

### Save and Load

```luau
local DataStoreService = game:GetService("DataStoreService")
local InventoryStore = DataStoreService:GetDataStore("PlayerInventory_v1")

local function savePlayerInventory(player: Player)
    local playerData = InventoryManager._getPlayerData(player)
    if not playerData then return end

    local serialized = serializeInventory(playerData)
    local key = `player_{player.UserId}`

    local success, err = pcall(function()
        InventoryStore:SetAsync(key, serialized)
    end)

    if not success then
        warn(`[Inventory] Failed to save for {player.Name}: {err}`)
    end
end

local function loadPlayerInventory(player: Player): { [string]: any }
    local key = `player_{player.UserId}`
    local success, saved = pcall(function()
        return InventoryStore:GetAsync(key)
    end)

    if success and saved then
        return deserializeInventory(saved)
    else
        -- Return default new-player inventory
        return {
            currency = 0,
            backpack = {},
            equipment = {
                Weapon = nil,
                Helmet = nil,
                Armor = nil,
                Boots = nil,
                Accessory1 = nil,
                Accessory2 = nil,
            },
        }
    end
end
```

---

## Best Practices

- **Server owns all inventory state.** The client renders what the server tells it. Every add, remove, equip, trade, and purchase is a server operation.
- **Validate every operation.** Check ownership, quantities, capacity, and item existence before every mutation. Never trust client-supplied item data.
- **Log item transactions.** Record every significant inventory change (trades, purchases, loot drops, item deletions) with timestamps and player IDs. This is essential for player support and detecting exploits.
- **Handle edge cases explicitly:**
  - Full inventory on loot: notify the player, use overflow storage, or drop on ground.
  - Disconnect during trade: cancel the trade, return all items. Never leave items in limbo.
  - Disconnect during save: use `PlayerRemoving` plus `game:BindToClose()` to ensure saves complete.
  - Duplicate item IDs: use UUIDs for non-stackable items so copies are distinguishable.
- **Item versioning for balance changes.** When you change item stats (nerf/buff), update `ItemDefinitions` in code. Since instances only store `itemId`, all players automatically see new stats on next session. If you need to preserve old versions, add a `version` field to instance metadata.
- **Use `UpdateAsync` over `SetAsync` for saves when data contention is possible.** `UpdateAsync` provides atomic read-modify-write to avoid overwriting concurrent changes.
- **Debounce saves.** Do not save on every inventory change. Save periodically (every 60-120 seconds) and on `PlayerRemoving`.

---

## Anti-Patterns

**Client-side inventory (exploitable):**
Never store the "real" inventory on the client. An exploiter can modify LocalScripts and RemoteEvents to give themselves any item. The client should only have a *read-only mirror* for UI rendering.

**Trusting client item data:**
Never accept full item definitions from the client (e.g., "I have an item with 9999 Attack"). The client sends an action ("equip slot 3") and the server looks up what is actually in slot 3.

**Not validating trades server-side:**
If the server does not verify both players own the items they are offering at the moment of execution, a player can offer an item, then drop it, and still "trade" it -- duplicating the item.

**No overflow handling:**
If loot is granted without checking capacity, items either vanish silently (data loss) or the system errors. Always check before granting, and handle the full case gracefully.

**Storing full item definitions in DataStore:**
Storing name, description, stats, and icon per instance wastes space and causes data drift when definitions change. Store only `itemId` and instance-specific metadata.

**Using string keys for backpack slots in runtime:**
Keep numeric keys at runtime for fast iteration. Convert to string keys only during serialization (DataStore requires string keys for dictionary-style tables).

**No save retry / no BindToClose:**
If the save on `PlayerRemoving` fails and there is no `BindToClose` fallback, data is lost when the server shuts down.

---
