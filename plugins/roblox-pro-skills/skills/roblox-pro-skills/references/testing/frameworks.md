<!-- origin: legacy-lessons -->
# Testing: Frameworks

> TestEZ/Jest-Lua setup, unit-testing modules, and DI for testability.
> Verify against current docs before relying on details.

## Overview

Load this reference when:

- Writing unit or integration tests for Roblox game modules
- Setting up test infrastructure for a new or existing project
- Configuring CI/CD pipelines for automated linting, formatting, and test runs
- Refactoring modules to improve testability
- Debugging failures caught during playtesting or production monitoring

Testing in Roblox is non-trivial because game code depends heavily on engine services (`Players`, `DataStoreService`, `ReplicatedStorage`, etc.) that are unavailable outside Studio. The patterns here show how to write testable code, mock those services, and automate verification at every stage of development.

---

## TestEZ Framework

### Installation via Wally

Add TestEZ as a dev dependency in `wally.toml`:

```toml
[dev-dependencies]
TestEZ = "roblox/testez@0.4.1"
```

Run `wally install` and the package lands in `DevPackages/`. Sync it into Studio via your Rojo project file (typically under `ReplicatedStorage.DevPackages`).

### Test File Conventions

- Test files use the suffix `.spec.luau` (e.g., `CurrencyManager.spec.luau`).
- Each spec file lives alongside or mirrors the module it tests.
- TestEZ discovers specs by recursively scanning a root container you point it at.

### Core Syntax

```luau
return function()
    describe("CurrencyManager", function()
        local CurrencyManager

        beforeEach(function()
            -- Fresh module state before every test
            CurrencyManager = require(script.Parent.CurrencyManager)
        end)

        afterEach(function()
            -- Teardown: reset any shared state
        end)

        it("should initialize a player with zero gold", function()
            local data = CurrencyManager.newPlayerData()
            expect(data.gold).to.equal(0)
        end)

        it("should add currency correctly", function()
            local data = CurrencyManager.newPlayerData()
            CurrencyManager.addGold(data, 100)
            expect(data.gold).to.equal(100)
        end)

        it("should never allow negative gold", function()
            local data = CurrencyManager.newPlayerData()
            CurrencyManager.addGold(data, 50)
            CurrencyManager.removeGold(data, 999)
            expect(data.gold).to.equal(0)
        end)
    end)
end
```

### Assertion API Highlights

```luau
expect(value).to.equal(expected)          -- strict equality
expect(value).to.be.ok()                  -- truthy
expect(value).to.be.a("table")            -- type check
expect(value).never.to.equal(unexpected)  -- negation
expect(function()
    error("boom")
end).to.throw()                           -- error expected
expect(value).to.be.near(3.14, 0.01)      -- float tolerance
```

### Running Tests Inside Studio

Create a test runner script in `ServerScriptService`:

```luau
local TestEZ = require(game.ReplicatedStorage.DevPackages.TestEZ)
local results = TestEZ.TestBootstrap:run({
    game.ReplicatedStorage.Shared,       -- scan these containers
    game.ServerScriptService.Server,
})
```

---

## Unit Testing ModuleScripts

Unit tests target **pure logic** — functions that take inputs and return outputs without touching engine APIs.

### Good Candidates for Unit Testing

| Module Type | Examples |
|---|---|
| Damage calculation | `calculateDamage(baseDmg, armor, crit)` |
| Inventory operations | `addItem(inventory, itemId, qty)` |
| Data transforms | `serializeLoadout(loadout)` / `deserializeLoadout(raw)` |
| Config validators | `validateWeaponConfig(config)` |
| Math/utility | `clamp`, `lerp`, `formatNumber` |

### Pattern: Test a Pure Module

Module under test (`DamageCalc.luau`):

```luau
local DamageCalc = {}

function DamageCalc.calculate(baseDamage: number, armor: number, isCrit: boolean): number
    local reduction = math.clamp(armor / 100, 0, 0.75)
    local damage = baseDamage * (1 - reduction)
    if isCrit then
        damage *= 2
    end
    return math.floor(damage)
end

return DamageCalc
```

Spec (`DamageCalc.spec.luau`):

```luau
return function()
    local DamageCalc = require(script.Parent.DamageCalc)

    describe("calculate", function()
        it("should apply armor reduction", function()
            -- 50 armor = 50% reduction on 100 base = 50
            expect(DamageCalc.calculate(100, 50, false)).to.equal(50)
        end)

        it("should cap armor reduction at 75%", function()
            expect(DamageCalc.calculate(100, 200, false)).to.equal(25)
        end)

        it("should double damage on crit", function()
            expect(DamageCalc.calculate(100, 0, true)).to.equal(200)
        end)

        it("should floor the result", function()
            expect(DamageCalc.calculate(33, 10, false)).to.equal(29)
        end)
    end)
end
```

### Keep Modules Testable

The key rule: **avoid calling `game:GetService()` or accessing `game.*` directly inside functions you want to unit test.** Extract engine interactions to the boundary and pass data in.

```luau
-- BAD: untestable, reaches into the engine
function Module.getPlayerHealth(player)
    local char = player.Character
    local humanoid = char:FindFirstChildOfClass("Humanoid")
    return humanoid.Health
end

-- GOOD: testable, accepts the value it needs
function Module.isLowHealth(currentHealth: number, threshold: number): boolean
    return currentHealth <= threshold
end
```

---

## Dependency Injection for Testability

When a module must interact with a Roblox service, inject the service as a parameter instead of hard-coding `game:GetService()`.

### Pattern: Constructor Injection

```luau
local InventoryManager = {}
InventoryManager.__index = InventoryManager

-- Accept services through the constructor
function InventoryManager.new(dataStoreService, messagingService)
    local self = setmetatable({}, InventoryManager)
    self._dataStore = dataStoreService:GetDataStore("Inventory")
    self._messaging = messagingService
    return self
end

function InventoryManager:saveInventory(playerId: number, inventory: { [string]: number })
    local key = "inv_" .. tostring(playerId)
    self._dataStore:SetAsync(key, inventory)
end

function InventoryManager:loadInventory(playerId: number): { [string]: number }
    local key = "inv_" .. tostring(playerId)
    return self._dataStore:GetAsync(key) or {}
end

return InventoryManager
```

### Production Wiring

```luau
local DataStoreService = game:GetService("DataStoreService")
local MessagingService = game:GetService("MessagingService")
local InventoryManager = require(path.to.InventoryManager)

local manager = InventoryManager.new(DataStoreService, MessagingService)
```

### Test Wiring (inject mocks)

```luau
local MockDataStoreService = require(script.Parent.Mocks.MockDataStoreService)
local InventoryManager = require(script.Parent.InventoryManager)

local manager = InventoryManager.new(MockDataStoreService.new(), mockMessaging)
```

### Alternative: Module-Level Injection via `.init()`

For modules that are singletons rather than classes:

```luau
local Module = {}
local _players = nil

function Module.init(playersService)
    _players = playersService
end

function Module.getPlayerCount(): number
    return #_players:GetPlayers()
end

return Module
```

---
