<!-- origin: legacy-lessons -->
# Architecture: Frameworks

> Framework choices (Knit/Flamework/plain), folder layout, and scaling conventions.
> Verify against current docs before relying on details.

## Framework Patterns

### Knit Framework

Knit provides a structured way to define **Services** (server) and **Controllers** (client) with automatic networking.

**Server Service:**
```luau
-- ServerScriptService/Services/CoinService.lua
local Knit = require(game:GetService("ReplicatedStorage").Packages.Knit)

local CoinService = Knit.CreateService({
    Name = "CoinService",

    -- Declare client-exposed API
    Client = {
        CoinCollected = Knit.CreateSignal(), -- auto-creates RemoteEvent
    },
})

function CoinService.Client:GetCoins(player)
    -- Client calls this via controller; auto-creates RemoteFunction
    return self.Server:_getCoins(player)
end

function CoinService:_getCoins(player)
    return playerCoins[player] or 0
end

function CoinService:KnitStart()
    -- Runs after all services are initialized
end

function CoinService:KnitInit()
    -- Runs first, set up state here
end

return CoinService
```

**Client Controller:**
```luau
-- StarterPlayerScripts/Controllers/CoinController.lua
local Knit = require(game:GetService("ReplicatedStorage").Packages.Knit)

local CoinController = Knit.CreateController({
    Name = "CoinController",
})

function CoinController:KnitStart()
    local CoinService = Knit.GetService("CoinService")

    -- Call server method (yields, returns value)
    local coins = CoinService:GetCoins()
    print("I have", coins, "coins")

    -- Listen for server signal
    CoinService.CoinCollected:Connect(function(amount)
        print("Collected", amount, "coins!")
    end)
end

return CoinController
```

**Bootstrapper:**
```luau
-- ServerScriptService/KnitServer.server.lua
local Knit = require(game:GetService("ReplicatedStorage").Packages.Knit)

-- Load all services
for _, module in script.Parent.Services:GetChildren() do
    if module:IsA("ModuleScript") then
        require(module)
    end
end

Knit.Start():andThen(function()
    print("Knit server started")
end):catch(warn)
```

### Single Script Architecture (SSA)

One Script on the server, one LocalScript on the client. Each requires a "loader" module that initializes all other modules in order.

```luau
-- ServerScriptService/Main.server.lua
require(game:GetService("ServerStorage").Loader)
```

```luau
-- ServerStorage/Loader.lua
local Loader = {}

local modules = {
    require(script.Parent.Modules.DataService),
    require(script.Parent.Modules.CombatService),
    require(script.Parent.Modules.ShopService),
}

-- Init phase (no cross-dependencies yet)
for _, mod in modules do
    if mod.init then mod:init() end
end

-- Start phase (all modules available)
for _, mod in modules do
    if mod.start then mod:start() end
end

return Loader
```

### Comparison

| Aspect | No Framework (Manual) | Single Script Architecture | Knit |
|---|---|---|---|
| **Complexity** | Low | Medium | Medium-High |
| **Boilerplate** | Minimal | Low | Moderate |
| **Networking** | Manual RemoteEvent setup | Manual | Automatic (Services expose Client API) |
| **Learning curve** | Just Roblox APIs | Small pattern to learn | Framework-specific concepts |
| **Scalability** | Degrades without discipline | Good with init/start pattern | Good, enforced structure |
| **Dependency management** | Manual require chains | Centralized loader | Built-in service discovery |
| **Community adoption** | Universal | Common | Popular but third-party |
| **Best for** | Jams, small projects, learning | Medium projects, teams wanting control | Larger projects, teams wanting convention |

---

## Folder Organization

### Small Game (Simple / Flat)

For game jams, prototypes, or games with under ~10 scripts.

```text
game
+-- ServerScriptService
|   +-- GameManager.server.lua
|   +-- DataHandler.server.lua
+-- ServerStorage
|   +-- Maps/
+-- ReplicatedStorage
|   +-- Remotes/
|   |   +-- DamageEvent (RemoteEvent)
|   |   +-- ShopPurchase (RemoteFunction)
|   +-- SharedConfig.lua (ModuleScript)
+-- ReplicatedFirst
|   +-- LoadingScreen.client.lua
+-- StarterGui
|   +-- HUD (ScreenGui)
+-- StarterPlayer
|   +-- StarterPlayerScripts
|       +-- CameraController.client.lua
+-- Workspace
    +-- Map/
    +-- SpawnLocations/
```

### Medium Game (Modular)

Organized into feature folders. Each feature has its own server module, client module, and shared definitions.

```text
game
+-- ServerScriptService
|   +-- Main.server.lua               -- Bootstrapper: requires and inits all modules
|   +-- Services/
|   |   +-- CombatService.lua
|   |   +-- DataService.lua
|   |   +-- ShopService.lua
|   |   +-- RoundService.lua
|   +-- Components/
|       +-- LootDrop.lua
|       +-- DoorSystem.lua
+-- ServerStorage
|   +-- Assets/
|   |   +-- Maps/
|   |   +-- NPCs/
|   +-- Modules/
|       +-- DataSchema.lua
+-- ReplicatedStorage
|   +-- Remotes/                       -- All RemoteEvents/Functions here
|   +-- Modules/
|   |   +-- ItemData.lua
|   |   +-- Constants.lua
|   |   +-- Types.lua
|   |   +-- MathUtils.lua
|   +-- Assets/
|       +-- Effects/
|       +-- Animations/
+-- ReplicatedFirst
|   +-- LoadingScreen.client.lua
+-- StarterGui
|   +-- HUD (ScreenGui)
|   +-- ShopMenu (ScreenGui)
|   +-- SettingsMenu (ScreenGui)
+-- StarterPlayer
|   +-- StarterPlayerScripts
|       +-- ClientMain.client.lua      -- Client bootstrapper
|       +-- Controllers/
|           +-- CameraController.lua
|           +-- InputController.lua
|           +-- UIController.lua
+-- Workspace
    +-- World/
    +-- Lighting/
```

### Large Game (Framework-Based with Rojo)

Uses a framework (e.g., Knit), Rojo for file sync, and a strict folder convention. File system mirrors the Roblox hierarchy.

```text
src/
+-- server/                            --> syncs to ServerScriptService
|   +-- KnitServer.server.lua          -- Knit bootstrapper
|   +-- services/
|   |   +-- PlayerDataService.lua
|   |   +-- CombatService.lua
|   |   +-- EconomyService.lua
|   |   +-- MatchService.lua
|   |   +-- LeaderboardService.lua
|   +-- components/
|       +-- Destructible.lua
|       +-- Interactable.lua
+-- client/                            --> syncs to StarterPlayerScripts
|   +-- KnitClient.client.lua          -- Knit bootstrapper
|   +-- controllers/
|   |   +-- InputController.lua
|   |   +-- CameraController.lua
|   |   +-- UIController.lua
|   |   +-- SoundController.lua
|   +-- ui/
|       +-- components/
|       |   +-- Button.lua
|       |   +-- HealthBar.lua
|       +-- screens/
|           +-- ShopScreen.lua
|           +-- InventoryScreen.lua
+-- shared/                            --> syncs to ReplicatedStorage
|   +-- modules/
|   |   +-- ItemData.lua
|   |   +-- Constants.lua
|   |   +-- Types.lua
|   |   +-- Util.lua
|   +-- network/
|   |   +-- Remotes.lua                -- Central remote definitions
|   +-- assets/
+-- serverStorage/                     --> syncs to ServerStorage
|   +-- assets/
|   |   +-- maps/
|   |   +-- npcs/
|   +-- modules/
|       +-- DataSchema.lua
+-- starterGui/                        --> syncs to StarterGui
|   +-- HUD.gui.lua
+-- first/                             --> syncs to ReplicatedFirst
    +-- Loading.client.lua
```

---
