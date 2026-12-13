<!-- origin: legacy-lessons -->
# Gameplay: Inventory Module

> Full InventoryManager module walkthrough as a reference implementation.
> Verify against current docs before relying on details.

## Complete InventoryManager Module

A full, self-contained `InventoryManager` module combining all systems above.

```luau
-- ServerScriptService/Modules/InventoryManager.luau
local DataStoreService = game:GetService("DataStoreService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ServerStorage = game:GetService("ServerStorage")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ItemDefinitions = require(ReplicatedStorage.Shared.ItemDefinitions)

local InventoryStore = DataStoreService:GetDataStore("PlayerInventory_v1")

--------------------------------------------------------------------------------
-- Constants
--------------------------------------------------------------------------------

local MAX_BACKPACK_SLOTS = 30

local EQUIP_SLOTS = { "Weapon", "Helmet", "Armor", "Boots", "Accessory1", "Accessory2" }

local CATEGORY_TO_SLOT: { [string]: { string } } = {
    Weapon    = { "Weapon" },
    Helmet    = { "Helmet" },
    Armor     = { "Armor" },
    Boots     = { "Boots" },
    Accessory = { "Accessory1", "Accessory2" },
}

local RARITY_WEIGHTS: { [string]: number } = {
    Common    = 60,
    Uncommon  = 25,
    Rare      = 10,
    Epic      = 4,
    Legendary = 1,
}

local PITY_THRESHOLD = 50

--------------------------------------------------------------------------------
-- Module
--------------------------------------------------------------------------------

local InventoryManager = {}

-- Private state: [userId] = playerData
local playerDataCache: { [number]: any } = {}
local pityCounters: { [number]: number } = {}

--------------------------------------------------------------------------------
-- Internal Helpers
--------------------------------------------------------------------------------

local function getItemDef(itemId: number)
    return ItemDefinitions[itemId]
end

function InventoryManager._getPlayerData(player: Player)
    return playerDataCache[player.UserId]
end

local function findEmptyBackpackSlot(playerData): number?
    for i = 1, MAX_BACKPACK_SLOTS do
        if playerData.backpack[i] == nil then
            return i
        end
    end
    return nil
end

local function findStackableSlot(playerData, itemId: number, addQty: number): number?
    local def = getItemDef(itemId)
    if not def or not def.Stackable then
        return nil
    end
    for slot, item in playerData.backpack do
        if item.itemId == itemId and item.quantity + addQty <= def.MaxStack then
            return slot
        end
    end
    return nil
end

local function generateUUID(): string
    return HttpService:GenerateGUID(false)
end

--------------------------------------------------------------------------------
-- Serialization
--------------------------------------------------------------------------------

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

local function deserializeInventory(saved: { [string]: any }?): { [string]: any }
    if not saved then
        return {
            currency = 0,
            backpack = {},
            equipment = {
                Weapon = nil, Helmet = nil, Armor = nil,
                Boots = nil, Accessory1 = nil, Accessory2 = nil,
            },
        }
    end

    local playerData = {
        currency = saved.currency or 0,
        backpack = {},
        equipment = {
            Weapon = nil, Helmet = nil, Armor = nil,
            Boots = nil, Accessory1 = nil, Accessory2 = nil,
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

--------------------------------------------------------------------------------
-- Save / Load
--------------------------------------------------------------------------------

function InventoryManager.save(player: Player)
    local playerData = playerDataCache[player.UserId]
    if not playerData then return end

    local serialized = serializeInventory(playerData)
    local key = `player_{player.UserId}`

    local success, err = pcall(function()
        InventoryStore:SetAsync(key, serialized)
    end)
    if not success then
        warn(`[InventoryManager] Save failed for {player.Name}: {err}`)
    end
end

function InventoryManager.load(player: Player)
    local key = `player_{player.UserId}`
    local success, saved = pcall(function()
        return InventoryStore:GetAsync(key)
    end)

    local playerData
    if success then
        playerData = deserializeInventory(saved)
    else
        warn(`[InventoryManager] Load failed for {player.Name}, using defaults`)
        playerData = deserializeInventory(nil)
    end

    playerDataCache[player.UserId] = playerData
    pityCounters[player.UserId] = 0
end

function InventoryManager.unload(player: Player)
    InventoryManager.save(player)
    playerDataCache[player.UserId] = nil
    pityCounters[player.UserId] = nil
end

--------------------------------------------------------------------------------
-- Add / Remove Items
--------------------------------------------------------------------------------

function InventoryManager.addItem(
    player: Player,
    itemId: number,
    quantity: number?,
    metadata: { [string]: any }?
): (boolean, string?)
    local playerData = InventoryManager._getPlayerData(player)
    if not playerData then
        return false, "Player data not loaded"
    end

    local def = getItemDef(itemId)
    if not def then
        return false, "Unknown item ID"
    end

    local qty = quantity or 1

    -- Try stacking first
    if def.Stackable then
        local stackSlot = findStackableSlot(playerData, itemId, qty)
        if stackSlot then
            playerData.backpack[stackSlot].quantity += qty
            return true, nil
        end
    end

    -- Need a new slot
    local emptySlot = findEmptyBackpackSlot(playerData)
    if not emptySlot then
        return false, "Inventory full"
    end

    local meta = metadata or {}
    if not def.Stackable and not meta.uuid then
        meta.uuid = generateUUID()
    end

    playerData.backpack[emptySlot] = {
        itemId = itemId,
        quantity = qty,
        metadata = meta,
    }

    return true, nil
end

function InventoryManager.removeItem(
    player: Player,
    backpackSlot: number,
    quantity: number?
): (boolean, string?)
    local playerData = InventoryManager._getPlayerData(player)
    if not playerData then
        return false, "Player data not loaded"
    end

    local item = playerData.backpack[backpackSlot]
    if not item then
        return false, "No item in that slot"
    end

    local qty = quantity or item.quantity
    if item.quantity < qty then
        return false, "Not enough quantity"
    end

    item.quantity -= qty
    if item.quantity <= 0 then
        playerData.backpack[backpackSlot] = nil
    end

    return true, nil
end

--------------------------------------------------------------------------------
-- Equip / Unequip
--------------------------------------------------------------------------------

function InventoryManager._recalculateStats(player: Player)
    local playerData = InventoryManager._getPlayerData(player)
    if not playerData then return end

    local totalStats: { [string]: number } = {}

    for _, slotName in EQUIP_SLOTS do
        local item = playerData.equipment[slotName]
        if item then
            local def = getItemDef(item.itemId)
            if def and def.Stats then
                for stat, value in def.Stats do
                    totalStats[stat] = (totalStats[stat] or 0) + value
                end
            end
        end
    end

    -- Apply stats to player (implementation depends on your stat system)
    -- Example: store on leaderstats or a custom Attributes system
    for stat, value in totalStats do
        player:SetAttribute(`EquipStat_{stat}`, value)
    end

    playerData.calculatedStats = totalStats
end

function InventoryManager._updateVisuals(player: Player, equipSlot: string, item: any?)
    local character = player.Character
    if not character then return end

    if equipSlot == "Weapon" then
        for _, tool in character:GetChildren() do
            if tool:IsA("Tool") and tool:GetAttribute("EquipSlot") == "Weapon" then
                tool:Destroy()
            end
        end
        if item then
            local def = getItemDef(item.itemId)
            if def then
                local toolTemplate = ServerStorage:FindFirstChild("Tools")
                    and ServerStorage.Tools:FindFirstChild(def.Name)
                if toolTemplate then
                    local tool = toolTemplate:Clone()
                    tool:SetAttribute("EquipSlot", "Weapon")
                    tool.Parent = character
                end
            end
        end
    else
        local humanoid = character:FindFirstChildOfClass("Humanoid")
        if not humanoid then return end

        for _, acc in character:GetChildren() do
            if acc:IsA("Accessory") and acc:GetAttribute("EquipSlot") == equipSlot then
                acc:Destroy()
            end
        end
        if item then
            local def = getItemDef(item.itemId)
            if def then
                local accTemplate = ServerStorage:FindFirstChild("Accessories")
                    and ServerStorage.Accessories:FindFirstChild(def.Name)
                if accTemplate then
                    local acc = accTemplate:Clone()
                    acc:SetAttribute("EquipSlot", equipSlot)
                    humanoid:AddAccessory(acc)
                end
            end
        end
    end
end

function InventoryManager.equip(
    player: Player,
    backpackSlot: number,
    equipSlot: string
): (boolean, string?)
    local playerData = InventoryManager._getPlayerData(player)
    if not playerData then
        return false, "Player data not loaded"
    end

    if not table.find(EQUIP_SLOTS, equipSlot) then
        return false, "Invalid equip slot"
    end

    local item = playerData.backpack[backpackSlot]
    if not item then
        return false, "No item in that backpack slot"
    end

    local def = getItemDef(item.itemId)
    if not def then
        return false, "Unknown item"
    end

    local validSlots = CATEGORY_TO_SLOT[def.Category]
    if not validSlots or not table.find(validSlots, equipSlot) then
        return false, "Item cannot go in that slot"
    end

    -- Handle currently equipped item
    local currentEquip = playerData.equipment[equipSlot]
    if currentEquip then
        local emptySlot = findEmptyBackpackSlot(playerData)
        if not emptySlot then
            return false, "Inventory full, cannot unequip current item"
        end
        playerData.backpack[emptySlot] = currentEquip
        InventoryManager._updateVisuals(player, equipSlot, nil)
    end

    playerData.equipment[equipSlot] = item
    playerData.backpack[backpackSlot] = nil

    InventoryManager._recalculateStats(player)
    InventoryManager._updateVisuals(player, equipSlot, item)

    return true, nil
end

function InventoryManager.unequip(player: Player, equipSlot: string): (boolean, string?)
    local playerData = InventoryManager._getPlayerData(player)
    if not playerData then
        return false, "Player data not loaded"
    end

    local item = playerData.equipment[equipSlot]
    if not item then
        return false, "Nothing equipped in that slot"
    end

    local emptySlot = findEmptyBackpackSlot(playerData)
    if not emptySlot then
        return false, "Inventory full"
    end

    playerData.backpack[emptySlot] = item
    playerData.equipment[equipSlot] = nil

    InventoryManager._recalculateStats(player)
    InventoryManager._updateVisuals(player, equipSlot, nil)

    return true, nil
end

--------------------------------------------------------------------------------
-- Loot / Drops
--------------------------------------------------------------------------------

local function weightedRandomPick(dropTable: { { itemId: number, rarity: string } }): number?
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

    local roll = math.random() * totalWeight
    local cumulative = 0
    for _, entry in entries do
        cumulative += entry.weight
        if roll <= cumulative then
            return entry.itemId
        end
    end

    return entries[#entries].itemId
end

function InventoryManager.rollLoot(
    player: Player,
    dropTable: { { itemId: number, rarity: string } }
): (boolean, number?, string?)
    local userId = player.UserId
    pityCounters[userId] = pityCounters[userId] or 0

    local itemId = weightedRandomPick(dropTable)
    if not itemId then
        return false, nil, "Empty drop table"
    end

    local def = getItemDef(itemId)
    local isRarePlus = def and (
        def.Rarity == "Rare" or def.Rarity == "Epic" or def.Rarity == "Legendary"
    )

    if isRarePlus then
        pityCounters[userId] = 0
    else
        pityCounters[userId] += 1
        if pityCounters[userId] >= PITY_THRESHOLD then
            local rareItems = {}
            for _, entry in dropTable do
                local r = entry.rarity
                if r == "Rare" or r == "Epic" or r == "Legendary" then
                    table.insert(rareItems, entry.itemId)
                end
            end
            if #rareItems > 0 then
                pityCounters[userId] = 0
                itemId = rareItems[math.random(1, #rareItems)]
            end
        end
    end

    local success, err = InventoryManager.addItem(player, itemId)
    if not success then
        return false, itemId, err
    end

    return true, itemId, nil
end

--------------------------------------------------------------------------------
-- Trading
--------------------------------------------------------------------------------

function InventoryManager.executeTrade(
    playerA: Player,
    playerB: Player,
    slotsFromA: { number },
    slotsFromB: { number }
): (boolean, string?)
    local dataA = InventoryManager._getPlayerData(playerA)
    local dataB = InventoryManager._getPlayerData(playerB)
    if not dataA or not dataB then
        return false, "Player data not found"
    end

    -- Snapshot items for validation and rollback
    local itemsA = {}
    for _, slot in slotsFromA do
        local item = dataA.backpack[slot]
        if not item then
            return false, `Player A missing item in slot {slot}`
        end
        table.insert(itemsA, { slot = slot, item = item })
    end

    local itemsB = {}
    for _, slot in slotsFromB do
        local item = dataB.backpack[slot]
        if not item then
            return false, `Player B missing item in slot {slot}`
        end
        table.insert(itemsB, { slot = slot, item = item })
    end

    -- Space check
    local freeA, freeB = 0, 0
    for i = 1, MAX_BACKPACK_SLOTS do
        if dataA.backpack[i] == nil then freeA += 1 end
        if dataB.backpack[i] == nil then freeB += 1 end
    end

    if (freeA + #itemsA - #itemsB) < 0 then
        return false, "Player A lacks inventory space"
    end
    if (freeB + #itemsB - #itemsA) < 0 then
        return false, "Player B lacks inventory space"
    end

    -- Remove all offered items
    for _, entry in itemsA do
        dataA.backpack[entry.slot] = nil
    end
    for _, entry in itemsB do
        dataB.backpack[entry.slot] = nil
    end

    -- Grant B's items to A
    for _, entry in itemsB do
        local emptySlot = findEmptyBackpackSlot(dataA)
        if not emptySlot then
            -- Rollback
            for _, e in itemsA do dataA.backpack[e.slot] = e.item end
            for _, e in itemsB do dataB.backpack[e.slot] = e.item end
            return false, "Trade failed: space error during swap"
        end
        dataA.backpack[emptySlot] = entry.item
    end

    -- Grant A's items to B
    for _, entry in itemsA do
        local emptySlot = findEmptyBackpackSlot(dataB)
        if not emptySlot then
            -- Rollback
            for _, e in itemsA do dataA.backpack[e.slot] = e.item end
            for _, e in itemsB do dataB.backpack[e.slot] = e.item end
            return false, "Trade failed: space error during swap"
        end
        dataB.backpack[emptySlot] = entry.item
    end

    -- Log trade
    pcall(function()
        local TradeLogStore = DataStoreService:GetDataStore("TradeLogs")
        local key = `trade_{os.time()}_{playerA.UserId}_{playerB.UserId}`
        TradeLogStore:SetAsync(key, {
            timestamp = os.time(),
            playerA = playerA.UserId,
            playerB = playerB.UserId,
            fromA = slotsFromA,
            fromB = slotsFromB,
        })
    end)

    return true, nil
end

--------------------------------------------------------------------------------
-- Shop
--------------------------------------------------------------------------------

local ShopDefinitions = {}

function InventoryManager.registerShop(shopId: string, shopData: any)
    ShopDefinitions[shopId] = shopData
end

function InventoryManager.buyFromShop(
    player: Player,
    shopId: string,
    itemIndex: number,
    quantity: number?
): (boolean, string?)
    local shop = ShopDefinitions[shopId]
    if not shop then
        return false, "Shop not found"
    end

    local listing = shop.items[itemIndex]
    if not listing then
        return false, "Item not in shop"
    end

    local qty = quantity or 1
    local totalCost = listing.buyPrice * qty
    local playerData = InventoryManager._getPlayerData(player)
    if not playerData then
        return false, "Player data not loaded"
    end

    if playerData.currency < totalCost then
        return false, "Not enough currency"
    end

    local def = getItemDef(listing.itemId)
    if not def then
        return false, "Unknown item"
    end

    -- Try stacking
    if def.Stackable then
        local stackSlot = findStackableSlot(playerData, listing.itemId, qty)
        if stackSlot then
            playerData.currency -= totalCost
            playerData.backpack[stackSlot].quantity += qty
            return true, nil
        end
    end

    local emptySlot = findEmptyBackpackSlot(playerData)
    if not emptySlot then
        return false, "Inventory full"
    end

    playerData.currency -= totalCost
    playerData.backpack[emptySlot] = {
        itemId = listing.itemId,
        quantity = qty,
        metadata = {},
    }

    return true, nil
end

function InventoryManager.sellToShop(
    player: Player,
    shopId: string,
    backpackSlot: number,
    quantity: number?
): (boolean, string?)
    local shop = ShopDefinitions[shopId]
    if not shop then
        return false, "Shop not found"
    end

    local playerData = InventoryManager._getPlayerData(player)
    if not playerData then
        return false, "Player data not loaded"
    end

    local item = playerData.backpack[backpackSlot]
    if not item then
        return false, "No item in that slot"
    end

    local sellPrice = nil
    for _, listing in shop.items do
        if listing.itemId == item.itemId then
            sellPrice = listing.sellPrice
            break
        end
    end
    if not sellPrice then
        return false, "Shop does not buy that item"
    end

    local qty = quantity or item.quantity
    if item.quantity < qty then
        return false, "Not enough quantity"
    end

    local totalValue = sellPrice * qty
    item.quantity -= qty
    if item.quantity <= 0 then
        playerData.backpack[backpackSlot] = nil
    end
    playerData.currency += totalValue

    return true, nil
end

--------------------------------------------------------------------------------
-- Lifecycle Hooks (call from a server Script)
--------------------------------------------------------------------------------

function InventoryManager.init()
    Players.PlayerAdded:Connect(function(player)
        InventoryManager.load(player)
    end)

    Players.PlayerRemoving:Connect(function(player)
        InventoryManager.unload(player)
    end)

    game:BindToClose(function()
        for _, player in Players:GetPlayers() do
            InventoryManager.save(player)
        end
    end)
end

return InventoryManager
```

### Usage from a Server Script

```luau
-- ServerScriptService/InventoryServer.server.luau
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local InventoryManager = require(script.Parent.Modules.InventoryManager)

InventoryManager.init()

-- Register shops
InventoryManager.registerShop("WeaponSmith", {
    name = "Grog's Weapons",
    items = {
        { itemId = 1001, buyPrice = 100, sellPrice = 40 },
    },
})

-- Wire up RemoteEvents
local Remotes = ReplicatedStorage:WaitForChild("Remotes")

Remotes.EquipItem.OnServerEvent:Connect(function(player, backpackSlot, equipSlot)
    if typeof(backpackSlot) ~= "number" or typeof(equipSlot) ~= "string" then
        return
    end
    local success, err = InventoryManager.equip(player, backpackSlot, equipSlot)
    Remotes.EquipResult:FireClient(player, success, err)
end)

Remotes.UnequipItem.OnServerEvent:Connect(function(player, equipSlot)
    if typeof(equipSlot) ~= "string" then return end
    local success, err = InventoryManager.unequip(player, equipSlot)
    Remotes.UnequipResult:FireClient(player, success, err)
end)

Remotes.BuyItem.OnServerEvent:Connect(function(player, shopId, itemIndex, quantity)
    if typeof(shopId) ~= "string" or typeof(itemIndex) ~= "number" then return end
    local qty = if typeof(quantity) == "number" then quantity else 1
    local success, err = InventoryManager.buyFromShop(player, shopId, itemIndex, qty)
    Remotes.BuyResult:FireClient(player, success, err)
end)

Remotes.SellItem.OnServerEvent:Connect(function(player, shopId, backpackSlot, quantity)
    if typeof(shopId) ~= "string" or typeof(backpackSlot) ~= "number" then return end
    local qty = if typeof(quantity) == "number" then quantity else 1
    local success, err = InventoryManager.sellToShop(player, shopId, backpackSlot, qty)
    Remotes.SellResult:FireClient(player, success, err)
end)
```
