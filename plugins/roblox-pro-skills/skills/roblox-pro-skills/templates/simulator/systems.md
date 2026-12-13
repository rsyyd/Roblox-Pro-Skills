<!-- origin: legacy-lessons -->
# Simulator: Systems

> Simulator core systems: zones, collect, pets, rebirth.
> Verify against current docs before relying on details.

## Contents

- [Core Systems (Luau Code)](#core-systems-luau-code)
  - [3.1 Data Schema](#31-data-schema)
  - [3.2 Collection Mechanic](#32-collection-mechanic)
  - [3.3 Pet / Companion System](#33-pet-companion-system)
  - [3.4 Zone System](#34-zone-system)
  - [3.5 Upgrade System](#35-upgrade-system)
  - [3.6 Prestige / Rebirth System](#36-prestige-rebirth-system)
  - [3.7 Server Bootstrapper](#37-server-bootstrapper)

---

## Core Systems (Luau Code)

All code below is server-authoritative. The client sends intent; the server validates and mutates state.

### 3.1 Data Schema

Define the player data shape. All systems read from and write to this structure.

```luau
-- ServerStorage/Modules/DataSchema.lua
local DataSchema = {}

function DataSchema.getDefaults(): { [string]: any }
    return {
        -- Currency
        Coins = 0,
        Gems = 0,
        TotalCoinsEarned = 0,

        -- Upgrades (level-based, starting at 0)
        Upgrades = {
            ClickPower = 0,
            AutoCollectSpeed = 0,
            Luck = 0,
            StorageCapacity = 0,
        },

        -- Pets
        Pets = {},          -- array of PetData: { Id, Name, Rarity, Level, XP, Equipped }
        MaxPetStorage = 25,
        MaxEquipped = 3,

        -- Zones
        UnlockedZones = { "Zone1_Grasslands" },
        CurrentZone = "Zone1_Grasslands",

        -- Prestige
        Rebirths = 0,
        TotalRebirths = 0,

        -- Timestamps
        LastLogin = 0,
        PlayTime = 0,
    }
end

return DataSchema
```

### 3.2 Collection Mechanic

Players click/tap resource nodes to collect currency. The amount is multiplied by upgrades, pets, rebirths, and GamePasses.

```luau
-- ServerScriptService/Services/CollectionService.lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")

local CollectionService = {}

-- Dependencies (injected via init)
local DataService
local UpgradeService
local PetService

-- Configuration
local BASE_COLLECT_AMOUNT = 1
local COLLECTION_COOLDOWN = 0.2 -- seconds between collections per player
local MAX_COLLECT_DISTANCE = 15

-- Rate limiting
local lastCollectTime: { [number]: number } = {}

function CollectionService.init(services)
    DataService = services.DataService
    UpgradeService = services.UpgradeService
    PetService = services.PetService
end

function CollectionService.start()
    local collectRemote = ReplicatedStorage.Remotes:FindFirstChild("CollectResource")
    if not collectRemote then
        collectRemote = Instance.new("RemoteEvent")
        collectRemote.Name = "CollectResource"
        collectRemote.Parent = ReplicatedStorage.Remotes
    end

    collectRemote.OnServerEvent:Connect(function(player: Player, nodeInstance: Instance)
        CollectionService._handleCollect(player, nodeInstance)
    end)

    Players.PlayerRemoving:Connect(function(player: Player)
        lastCollectTime[player.UserId] = nil
    end)
end

function CollectionService._handleCollect(player: Player, nodeInstance: Instance)
    -- Type validation
    if typeof(nodeInstance) ~= "Instance" then
        return
    end

    -- Verify node exists and is a valid resource node
    if not nodeInstance:IsA("BasePart") then
        return
    end
    if not nodeInstance:GetAttribute("ResourceNode") then
        return
    end
    if nodeInstance:GetAttribute("Depleted") then
        return
    end

    -- Rate limiting
    local userId = player.UserId
    local now = os.clock()
    local lastTime = lastCollectTime[userId] or 0
    if now - lastTime < COLLECTION_COOLDOWN then
        return
    end
    lastCollectTime[userId] = now

    -- Distance check
    local character = player.Character
    if not character then
        return
    end
    local primaryPart = character:FindFirstChild("HumanoidRootPart")
    if not primaryPart then
        return
    end
    local distance = (primaryPart.Position - nodeInstance.Position).Magnitude
    if distance > MAX_COLLECT_DISTANCE then
        return
    end

    -- Calculate collection amount with all multipliers
    local amount = CollectionService._calculateAmount(player, nodeInstance)

    -- Award currency
    local data = DataService.getData(player)
    if not data then
        return
    end
    data.Coins += amount
    data.TotalCoinsEarned += amount

    -- Deplete node temporarily
    CollectionService._depleteNode(nodeInstance)

    -- Notify client for VFX
    local collectRemote = ReplicatedStorage.Remotes.CollectResource
    collectRemote:FireClient(player, nodeInstance, amount)
end

function CollectionService._calculateAmount(player: Player, nodeInstance: Instance): number
    local data = DataService.getData(player)
    if not data then
        return BASE_COLLECT_AMOUNT
    end

    -- Base amount from node's zone
    local zoneMultiplier = nodeInstance:GetAttribute("ZoneMultiplier") or 1

    -- Click power upgrade multiplier
    local clickMultiplier = UpgradeService.getMultiplier(player, "ClickPower")

    -- Pet bonus (sum of equipped pet boosts)
    local petMultiplier = PetService.getEquippedBoost(player)

    -- Rebirth multiplier: 1 + 0.1 * rebirths
    local rebirthMultiplier = 1 + 0.1 * (data.Rebirths or 0)

    -- GamePass multiplier (2x coins if owned)
    local gamePassMultiplier = 1
    if player:GetAttribute("CoinMultiplier") then
        gamePassMultiplier = player:GetAttribute("CoinMultiplier")
    end

    local total = BASE_COLLECT_AMOUNT
        * zoneMultiplier
        * clickMultiplier
        * petMultiplier
        * rebirthMultiplier
        * gamePassMultiplier

    return math.floor(total)
end

function CollectionService._depleteNode(nodeInstance: Instance)
    nodeInstance:SetAttribute("Depleted", true)
    nodeInstance.Transparency = 0.8

    local respawnTime = nodeInstance:GetAttribute("RespawnTime") or 3

    task.delay(respawnTime, function()
        if nodeInstance and nodeInstance.Parent then
            nodeInstance:SetAttribute("Depleted", false)
            nodeInstance.Transparency = 0
        end
    end)
end

return CollectionService
```

**Client-side collection controller** (click detection and VFX):

```luau
-- StarterGui/Controllers/CollectionController.client.lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")

local player = Players.LocalPlayer
local mouse = player:GetMouse()

local collectRemote = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("CollectResource")

-- VFX: floating +coins text
local function showCollectVFX(node: Instance, amount: number)
    local billboard = Instance.new("BillboardGui")
    billboard.Size = UDim2.fromOffset(100, 40)
    billboard.StudsOffset = Vector3.new(0, 3, 0)
    billboard.Adornee = node
    billboard.Parent = player.PlayerGui

    local label = Instance.new("TextLabel")
    label.Size = UDim2.fromScale(1, 1)
    label.BackgroundTransparency = 1
    label.Text = "+" .. tostring(amount)
    label.TextColor3 = Color3.fromRGB(255, 215, 0)
    label.TextScaled = true
    label.Font = Enum.Font.GothamBold
    label.Parent = billboard

    -- Animate upward and fade
    local tweenService = game:GetService("TweenService")
    local tweenInfo = TweenInfo.new(0.8, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)

    tweenService:Create(billboard, tweenInfo, {
        StudsOffset = Vector3.new(0, 6, 0),
    }):Play()

    tweenService:Create(label, tweenInfo, {
        TextTransparency = 1,
    }):Play()

    task.delay(0.8, function()
        billboard:Destroy()
    end)
end

-- Click/tap to collect
local function onInputBegan(input: InputObject, gameProcessed: boolean)
    if gameProcessed then
        return
    end

    local isClick = input.UserInputType == Enum.UserInputType.MouseButton1
    local isTap = input.UserInputType == Enum.UserInputType.Touch

    if not isClick and not isTap then
        return
    end

    local target = mouse.Target
    if not target then
        return
    end
    if not target:GetAttribute("ResourceNode") then
        return
    end
    if target:GetAttribute("Depleted") then
        return
    end

    collectRemote:FireServer(target)
end

-- Listen for server confirmation to play VFX
collectRemote.OnClientEvent:Connect(function(node: Instance, amount: number)
    showCollectVFX(node, amount)
end)

UserInputService.InputBegan:Connect(onInputBegan)
```

### 3.3 Pet / Companion System

Full production-ready pet system: egg hatching with weighted rarity, pet inventory, equip/unequip, leveling, and storage.

**Pet definitions (shared config):**

```luau
-- ServerStorage/Modules/PetDefinitions.lua
local PetDefinitions = {}

-- Rarity weights (must sum to 100 within each egg)
PetDefinitions.Rarities = {
    Common    = { Color = Color3.fromRGB(180, 180, 180), Weight = 60 },
    Uncommon  = { Color = Color3.fromRGB(50, 200, 50),   Weight = 25 },
    Rare      = { Color = Color3.fromRGB(50, 100, 255),  Weight = 10 },
    Epic      = { Color = Color3.fromRGB(160, 50, 255),  Weight = 4  },
    Legendary = { Color = Color3.fromRGB(255, 200, 50),  Weight = 1  },
}

-- Pet catalog: keyed by pet ID
PetDefinitions.Pets = {
    -- Zone 1 Pets
    dog   = { Name = "Dog",   Rarity = "Common",    BaseBoost = 1.05, Zone = "Zone1_Grasslands", Model = "Dog"   },
    cat   = { Name = "Cat",   Rarity = "Common",    BaseBoost = 1.05, Zone = "Zone1_Grasslands", Model = "Cat"   },
    bunny = { Name = "Bunny", Rarity = "Uncommon",  BaseBoost = 1.15, Zone = "Zone1_Grasslands", Model = "Bunny" },
    fox   = { Name = "Fox",   Rarity = "Rare",      BaseBoost = 1.30, Zone = "Zone1_Grasslands", Model = "Fox"   },
    eagle = { Name = "Eagle", Rarity = "Epic",      BaseBoost = 1.60, Zone = "Zone1_Grasslands", Model = "Eagle" },
    dragon= { Name = "Dragon",Rarity = "Legendary", BaseBoost = 2.00, Zone = "Zone1_Grasslands", Model = "Dragon"},

    -- Zone 2 Pets
    cactus_cat = { Name = "Cactus Cat", Rarity = "Common",    BaseBoost = 1.10, Zone = "Zone2_Desert", Model = "CactusCat" },
    scorpion   = { Name = "Scorpion",   Rarity = "Uncommon",  BaseBoost = 1.25, Zone = "Zone2_Desert", Model = "Scorpion"  },
    sphinx     = { Name = "Sphinx",     Rarity = "Rare",      BaseBoost = 1.50, Zone = "Zone2_Desert", Model = "Sphinx"    },
    phoenix    = { Name = "Phoenix",    Rarity = "Epic",      BaseBoost = 1.80, Zone = "Zone2_Desert", Model = "Phoenix"   },
    anubis     = { Name = "Anubis",     Rarity = "Legendary", BaseBoost = 2.50, Zone = "Zone2_Desert", Model = "Anubis"    },
}

-- Egg definitions: which pets can hatch from which egg
PetDefinitions.Eggs = {
    BasicEgg = {
        Name = "Basic Egg",
        Cost = 100,
        Zone = "Zone1_Grasslands",
        Pets = { "dog", "cat", "bunny", "fox", "eagle", "dragon" },
    },
    DesertEgg = {
        Name = "Desert Egg",
        Cost = 5000,
        Zone = "Zone2_Desert",
        Pets = { "cactus_cat", "scorpion", "sphinx", "phoenix", "anubis" },
    },
}

-- Leveling: XP required per level
-- Formula: xpRequired = baseXP * level^1.5
PetDefinitions.LevelConfig = {
    BaseXP = 50,
    MaxLevel = 25,
    BoostPerLevel = 0.02, -- each level adds 2% to base boost
}

return PetDefinitions
```

**Pet service (server-side, production-ready):**

```luau
-- ServerScriptService/Services/PetService.lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Players = game:GetService("Players")
local HttpService = game:GetService("HttpService")

local PetDefinitions = require(ServerStorage.Modules.PetDefinitions)

local PetService = {}

-- Dependencies
local DataService

-- Rate limiting
local hatchCooldowns: { [number]: number } = {}
local HATCH_COOLDOWN = 1.0

function PetService.init(services)
    DataService = services.DataService
end

function PetService.start()
    local remotes = ReplicatedStorage.Remotes

    local hatchRemote = remotes:FindFirstChild("HatchEgg") or Instance.new("RemoteEvent")
    hatchRemote.Name = "HatchEgg"
    hatchRemote.Parent = remotes

    local equipRemote = remotes:FindFirstChild("EquipPet") or Instance.new("RemoteEvent")
    equipRemote.Name = "EquipPet"
    equipRemote.Parent = remotes

    local unequipRemote = remotes:FindFirstChild("UnequipPet") or Instance.new("RemoteEvent")
    unequipRemote.Name = "UnequipPet"
    unequipRemote.Parent = remotes

    hatchRemote.OnServerEvent:Connect(function(player: Player, eggId: string)
        PetService._handleHatch(player, eggId)
    end)

    equipRemote.OnServerEvent:Connect(function(player: Player, petUUID: string)
        PetService._handleEquip(player, petUUID)
    end)

    unequipRemote.OnServerEvent:Connect(function(player: Player, petUUID: string)
        PetService._handleUnequip(player, petUUID)
    end)

    Players.PlayerRemoving:Connect(function(player: Player)
        hatchCooldowns[player.UserId] = nil
    end)
end

-------------------------------------------------
-- EGG HATCHING with weighted rarity RNG
-------------------------------------------------

function PetService._handleHatch(player: Player, eggId: string)
    -- Type validation
    if typeof(eggId) ~= "string" then
        return
    end

    -- Rate limiting
    local userId = player.UserId
    local now = os.clock()
    if (hatchCooldowns[userId] or 0) > now - HATCH_COOLDOWN then
        return
    end
    hatchCooldowns[userId] = now

    -- Validate egg exists
    local eggDef = PetDefinitions.Eggs[eggId]
    if not eggDef then
        return
    end

    -- Validate player data
    local data = DataService.getData(player)
    if not data then
        return
    end

    -- Check pet storage capacity
    if #data.Pets >= data.MaxPetStorage then
        ReplicatedStorage.Remotes.HatchEgg:FireClient(player, nil, "PET_STORAGE_FULL")
        return
    end

    -- Check zone unlock
    local zoneUnlocked = false
    for _, zone in data.UnlockedZones do
        if zone == eggDef.Zone then
            zoneUnlocked = true
            break
        end
    end
    if not zoneUnlocked then
        return
    end

    -- Check and deduct cost
    if data.Coins < eggDef.Cost then
        return
    end
    data.Coins -= eggDef.Cost

    -- Roll for pet using weighted rarity
    local rolledPetId = PetService._rollPet(eggDef, player)
    local petDef = PetDefinitions.Pets[rolledPetId]

    -- Create pet instance data
    local newPet = {
        UUID = HttpService:GenerateGUID(false),
        Id = rolledPetId,
        Name = petDef.Name,
        Rarity = petDef.Rarity,
        Level = 1,
        XP = 0,
        Equipped = false,
    }

    table.insert(data.Pets, newPet)

    -- Notify client with hatched pet data
    ReplicatedStorage.Remotes.HatchEgg:FireClient(player, newPet, "SUCCESS")
end

function PetService._rollPet(eggDef: { Pets: { string } }, player: Player): string
    -- Build weighted pool from pets in this egg
    local pool: { { petId: string, weight: number } } = {}
    local totalWeight = 0

    for _, petId in eggDef.Pets do
        local petDef = PetDefinitions.Pets[petId]
        if petDef then
            local rarityInfo = PetDefinitions.Rarities[petDef.Rarity]
            if rarityInfo then
                local weight = rarityInfo.Weight

                -- Apply luck multiplier: boosts rare+ drop rates
                local data = DataService.getData(player)
                if data then
                    local luckLevel = data.Upgrades.Luck or 0
                    -- Luck increases rare weights, decreases common weights
                    if petDef.Rarity ~= "Common" then
                        weight = weight * (1 + luckLevel * 0.05)
                    end
                end

                -- Apply 2x luck GamePass
                if player:GetAttribute("LuckyEgg") and petDef.Rarity ~= "Common" then
                    weight = weight * 2
                end

                totalWeight += weight
                table.insert(pool, { petId = petId, weight = totalWeight })
            end
        end
    end

    -- Weighted random selection
    local roll = math.random() * totalWeight
    for _, entry in pool do
        if roll <= entry.weight then
            return entry.petId
        end
    end

    -- Fallback: return first pet
    return eggDef.Pets[1]
end

-------------------------------------------------
-- EQUIP / UNEQUIP
-------------------------------------------------

function PetService._handleEquip(player: Player, petUUID: string)
    if typeof(petUUID) ~= "string" then
        return
    end

    local data = DataService.getData(player)
    if not data then
        return
    end

    -- Count currently equipped
    local equippedCount = 0
    local targetPet = nil

    for _, pet in data.Pets do
        if pet.Equipped then
            equippedCount += 1
        end
        if pet.UUID == petUUID then
            targetPet = pet
        end
    end

    if not targetPet then
        return
    end

    if targetPet.Equipped then
        return -- already equipped
    end

    if equippedCount >= data.MaxEquipped then
        return -- no slots available
    end

    targetPet.Equipped = true

    -- Notify client to render pet following player
    ReplicatedStorage.Remotes.EquipPet:FireClient(player, targetPet)
end

function PetService._handleUnequip(player: Player, petUUID: string)
    if typeof(petUUID) ~= "string" then
        return
    end

    local data = DataService.getData(player)
    if not data then
        return
    end

    for _, pet in data.Pets do
        if pet.UUID == petUUID and pet.Equipped then
            pet.Equipped = false
            ReplicatedStorage.Remotes.UnequipPet:FireClient(player, petUUID)
            return
        end
    end
end

-------------------------------------------------
-- PET LEVELING
-------------------------------------------------

function PetService.addPetXP(player: Player, petUUID: string, xpAmount: number)
    local data = DataService.getData(player)
    if not data then
        return
    end

    for _, pet in data.Pets do
        if pet.UUID == petUUID then
            local config = PetDefinitions.LevelConfig
            if pet.Level >= config.MaxLevel then
                return
            end

            pet.XP += xpAmount
            local requiredXP = config.BaseXP * pet.Level ^ 1.5

            while pet.XP >= requiredXP and pet.Level < config.MaxLevel do
                pet.XP -= requiredXP
                pet.Level += 1
                requiredXP = config.BaseXP * pet.Level ^ 1.5
            end

            return
        end
    end
end

-------------------------------------------------
-- STAT CALCULATIONS
-------------------------------------------------

function PetService.getEquippedBoost(player: Player): number
    local data = DataService.getData(player)
    if not data then
        return 1
    end

    local totalBoost = 1

    for _, pet in data.Pets do
        if pet.Equipped then
            local petDef = PetDefinitions.Pets[pet.Id]
            if petDef then
                local config = PetDefinitions.LevelConfig
                local levelBonus = 1 + (pet.Level - 1) * config.BoostPerLevel
                totalBoost *= petDef.BaseBoost * levelBonus
            end
        end
    end

    return totalBoost
end

function PetService.getPetCount(player: Player): number
    local data = DataService.getData(player)
    if not data then
        return 0
    end
    return #data.Pets
end

return PetService
```

### 3.4 Zone System

Zones unlock with currency thresholds. Each zone has better resources and exclusive eggs/pets.

```luau
-- ServerStorage/Modules/ZoneDefinitions.lua
local ZoneDefinitions = {}

ZoneDefinitions.Zones = {
    Zone1_Grasslands = {
        Name = "Grasslands",
        Order = 1,
        UnlockCost = 0,            -- Starting zone, free
        ResourceMultiplier = 1,
        RespawnTime = 3,
        NodeCount = 20,
    },
    Zone2_Desert = {
        Name = "Desert",
        Order = 2,
        UnlockCost = 10000,
        ResourceMultiplier = 5,
        RespawnTime = 2.5,
        NodeCount = 25,
    },
    Zone3_Arctic = {
        Name = "Arctic",
        Order = 3,
        UnlockCost = 100000,
        ResourceMultiplier = 25,
        RespawnTime = 2,
        NodeCount = 30,
    },
    Zone4_Volcano = {
        Name = "Volcano",
        Order = 4,
        UnlockCost = 1000000,
        ResourceMultiplier = 125,
        RespawnTime = 1.5,
        NodeCount = 35,
    },
    Zone5_Space = {
        Name = "Space",
        Order = 5,
        UnlockCost = 10000000,
        ResourceMultiplier = 625,
        RespawnTime = 1,
        NodeCount = 40,
    },
}

return ZoneDefinitions
```

```luau
-- ServerScriptService/Services/ZoneService.lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local ZoneDefinitions = require(ServerStorage.Modules.ZoneDefinitions)

local ZoneService = {}

local DataService

function ZoneService.init(services)
    DataService = services.DataService
end

function ZoneService.start()
    local unlockRemote = ReplicatedStorage.Remotes:FindFirstChild("UnlockZone")
        or Instance.new("RemoteEvent")
    unlockRemote.Name = "UnlockZone"
    unlockRemote.Parent = ReplicatedStorage.Remotes

    unlockRemote.OnServerEvent:Connect(function(player: Player, zoneId: string)
        ZoneService._handleUnlock(player, zoneId)
    end)
end

function ZoneService._handleUnlock(player: Player, zoneId: string)
    if typeof(zoneId) ~= "string" then
        return
    end

    local zoneDef = ZoneDefinitions.Zones[zoneId]
    if not zoneDef then
        return
    end

    local data = DataService.getData(player)
    if not data then
        return
    end

    -- Check if already unlocked
    for _, unlockedZone in data.UnlockedZones do
        if unlockedZone == zoneId then
            return
        end
    end

    -- Check if previous zone is unlocked (enforce sequential unlock)
    local previousUnlocked = false
    for prevId, prevDef in ZoneDefinitions.Zones do
        if prevDef.Order == zoneDef.Order - 1 then
            for _, unlockedZone in data.UnlockedZones do
                if unlockedZone == prevId then
                    previousUnlocked = true
                    break
                end
            end
            break
        end
    end

    if zoneDef.Order > 1 and not previousUnlocked then
        return
    end

    -- Check cost
    if data.Coins < zoneDef.UnlockCost then
        return
    end

    -- Deduct and unlock
    data.Coins -= zoneDef.UnlockCost
    table.insert(data.UnlockedZones, zoneId)

    ReplicatedStorage.Remotes.UnlockZone:FireClient(player, zoneId, "SUCCESS")
end

function ZoneService.isZoneUnlocked(player: Player, zoneId: string): boolean
    local data = DataService.getData(player)
    if not data then
        return false
    end

    for _, zone in data.UnlockedZones do
        if zone == zoneId then
            return true
        end
    end
    return false
end

return ZoneService
```

### 3.5 Upgrade System

Permanent multipliers purchased with currency. Cost scales exponentially.

```luau
-- ServerStorage/Modules/UpgradeDefinitions.lua
local UpgradeDefinitions = {}

-- cost = BaseCost * CostMultiplier ^ currentLevel
UpgradeDefinitions.Upgrades = {
    ClickPower = {
        Name = "Click Power",
        Description = "Increases coins per click",
        BaseCost = 50,
        CostMultiplier = 1.35,
        MaxLevel = 100,
        MultiplierPerLevel = 0.15,  -- each level adds 15% to collection
    },
    AutoCollectSpeed = {
        Name = "Auto Collect",
        Description = "Automatically collects nearby resources",
        BaseCost = 200,
        CostMultiplier = 1.50,
        MaxLevel = 50,
        MultiplierPerLevel = 0.10,
    },
    Luck = {
        Name = "Luck",
        Description = "Increases rare pet drop rates",
        BaseCost = 500,
        CostMultiplier = 1.60,
        MaxLevel = 30,
        MultiplierPerLevel = 0.05,  -- 5% boost to rare weights per level
    },
    StorageCapacity = {
        Name = "Pet Storage",
        Description = "Increases maximum pet storage",
        BaseCost = 300,
        CostMultiplier = 1.40,
        MaxLevel = 40,
        MultiplierPerLevel = 5,     -- adds 5 storage slots per level (used differently)
    },
}

return UpgradeDefinitions
```

```luau
-- ServerScriptService/Services/UpgradeService.lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local UpgradeDefinitions = require(ServerStorage.Modules.UpgradeDefinitions)

local UpgradeService = {}

local DataService

function UpgradeService.init(services)
    DataService = services.DataService
end

function UpgradeService.start()
    local buyRemote = ReplicatedStorage.Remotes:FindFirstChild("BuyUpgrade")
        or Instance.new("RemoteEvent")
    buyRemote.Name = "BuyUpgrade"
    buyRemote.Parent = ReplicatedStorage.Remotes

    buyRemote.OnServerEvent:Connect(function(player: Player, upgradeId: string)
        UpgradeService._handleBuy(player, upgradeId)
    end)
end

function UpgradeService._handleBuy(player: Player, upgradeId: string)
    if typeof(upgradeId) ~= "string" then
        return
    end

    local upgradeDef = UpgradeDefinitions.Upgrades[upgradeId]
    if not upgradeDef then
        return
    end

    local data = DataService.getData(player)
    if not data then
        return
    end

    local currentLevel = data.Upgrades[upgradeId] or 0
    if currentLevel >= upgradeDef.MaxLevel then
        return
    end

    -- Exponential cost: baseCost * multiplier ^ level
    local cost = math.floor(upgradeDef.BaseCost * upgradeDef.CostMultiplier ^ currentLevel)
    if data.Coins < cost then
        return
    end

    data.Coins -= cost
    data.Upgrades[upgradeId] = currentLevel + 1

    -- Special handling for storage capacity upgrade
    if upgradeId == "StorageCapacity" then
        data.MaxPetStorage = 25 + (currentLevel + 1) * 5
    end

    ReplicatedStorage.Remotes.BuyUpgrade:FireClient(player, upgradeId, currentLevel + 1, data.Coins)
end

function UpgradeService.getMultiplier(player: Player, upgradeId: string): number
    local data = DataService.getData(player)
    if not data then
        return 1
    end

    local upgradeDef = UpgradeDefinitions.Upgrades[upgradeId]
    if not upgradeDef then
        return 1
    end

    local level = data.Upgrades[upgradeId] or 0
    return 1 + level * upgradeDef.MultiplierPerLevel
end

function UpgradeService.getCost(player: Player, upgradeId: string): number?
    local upgradeDef = UpgradeDefinitions.Upgrades[upgradeId]
    if not upgradeDef then
        return nil
    end

    local data = DataService.getData(player)
    if not data then
        return nil
    end

    local currentLevel = data.Upgrades[upgradeId] or 0
    if currentLevel >= upgradeDef.MaxLevel then
        return nil
    end

    return math.floor(upgradeDef.BaseCost * upgradeDef.CostMultiplier ^ currentLevel)
end

return UpgradeService
```

### 3.6 Prestige / Rebirth System

Reset progress for a permanent multiplier. Escalating requirements keep players pushing further each cycle.

```luau
-- ServerScriptService/Services/PrestigeService.lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local DataSchema = require(ServerStorage.Modules.DataSchema)

local PrestigeService = {}

local DataService

-- Rebirth requirement: baseRequirement * multiplier ^ currentRebirths
local BASE_REQUIREMENT = 10000
local REQUIREMENT_MULTIPLIER = 2.5
local MAX_REBIRTHS = 100

function PrestigeService.init(services)
    DataService = services.DataService
end

function PrestigeService.start()
    local prestigeRemote = ReplicatedStorage.Remotes:FindFirstChild("Prestige")
        or Instance.new("RemoteEvent")
    prestigeRemote.Name = "Prestige"
    prestigeRemote.Parent = ReplicatedStorage.Remotes

    prestigeRemote.OnServerEvent:Connect(function(player: Player)
        PrestigeService._handlePrestige(player)
    end)
end

function PrestigeService._handlePrestige(player: Player)
    local data = DataService.getData(player)
    if not data then
        return
    end

    if data.Rebirths >= MAX_REBIRTHS then
        return
    end

    -- Calculate requirement for next rebirth
    local requirement = PrestigeService.getRequirement(data.Rebirths)

    if data.TotalCoinsEarned < requirement then
        ReplicatedStorage.Remotes.Prestige:FireClient(player, "INSUFFICIENT", requirement)
        return
    end

    -- Store persistent values before reset
    local newRebirths = data.Rebirths + 1
    local totalRebirths = data.TotalRebirths + 1
    local pets = data.Pets          -- Pets survive rebirth
    local maxPetStorage = data.MaxPetStorage

    -- Reset to defaults
    local defaults = DataSchema.getDefaults()
    for key, value in defaults do
        -- Only reset non-persistent fields
        if key ~= "Pets" and key ~= "MaxPetStorage"
            and key ~= "Rebirths" and key ~= "TotalRebirths"
            and key ~= "LastLogin" and key ~= "PlayTime" then
            data[key] = value
        end
    end

    -- Restore persistent data
    data.Rebirths = newRebirths
    data.TotalRebirths = totalRebirths
    data.Pets = pets
    data.MaxPetStorage = maxPetStorage

    -- Unequip all pets on rebirth (zones reset, pets may be zone-locked)
    for _, pet in data.Pets do
        pet.Equipped = false
    end

    -- Notify client
    local newMultiplier = PrestigeService.getMultiplier(newRebirths)
    ReplicatedStorage.Remotes.Prestige:FireClient(player, "SUCCESS", newRebirths, newMultiplier)
end

function PrestigeService.getRequirement(currentRebirths: number): number
    return math.floor(BASE_REQUIREMENT * REQUIREMENT_MULTIPLIER ^ currentRebirths)
end

function PrestigeService.getMultiplier(rebirths: number): number
    -- Each rebirth gives +10% permanent multiplier
    -- Formula: 1 + 0.1 * rebirths
    return 1 + 0.1 * rebirths
end

return PrestigeService
```

### 3.7 Server Bootstrapper

Wire everything together with the `init/start` pattern to avoid circular dependencies.

```luau
-- ServerScriptService/Main.server.lua
local ServerStorage = game:GetService("ServerStorage")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

-- Create Remotes folder if it does not exist
if not ReplicatedStorage:FindFirstChild("Remotes") then
    local folder = Instance.new("Folder")
    folder.Name = "Remotes"
    folder.Parent = ReplicatedStorage
end

-- Require all services
local DataService       = require(script.Parent.Services.DataService)
local CollectionService = require(script.Parent.Services.CollectionService)
local PetService        = require(script.Parent.Services.PetService)
local ZoneService       = require(script.Parent.Services.ZoneService)
local UpgradeService    = require(script.Parent.Services.UpgradeService)
local PrestigeService   = require(script.Parent.Services.PrestigeService)
local ShopService       = require(script.Parent.Services.ShopService)

-- Build services table for dependency injection
local services = {
    DataService       = DataService,
    CollectionService = CollectionService,
    PetService        = PetService,
    ZoneService       = ZoneService,
    UpgradeService    = UpgradeService,
    PrestigeService   = PrestigeService,
    ShopService       = ShopService,
}

-- Init phase: inject dependencies (no cross-calls yet)
for _, service in services do
    if service.init then
        service.init(services)
    end
end

-- Start phase: connect events, begin game logic
for _, service in services do
    if service.start then
        service.start()
    end
end

print("[Simulator] All services initialized and started")
```

---
