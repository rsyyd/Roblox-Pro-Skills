<!-- origin: legacy-lessons -->
# Architecture: Remotes And Modules

> Remote design and module architecture: contracts, loading order, dependency flow.
> Verify against current docs before relying on details.

## Contents

- [Client-Server Communication](#client-server-communication)
  - [RemoteEvent (Async, One-Way)](#remoteevent-async-one-way)
  - [RemoteFunction (Sync, Two-Way / Request-Response)](#remotefunction-sync-two-way-request-response)
  - [BindableEvent (Same-Side Communication)](#bindableevent-same-side-communication)
  - [UnreliableRemoteEvent (High-Frequency, Loss-Tolerant)](#unreliableremoteevent-high-frequency-loss-tolerant)
  - [Communication Summary Table](#communication-summary-table)
- [Module Script Architecture](#module-script-architecture)
  - [Basic Module Pattern](#basic-module-pattern)
  - [The `require()` Pattern](#the-require-pattern)
  - [Avoiding Circular Dependencies](#avoiding-circular-dependencies)
  - [OOP Module Pattern (Class-based)](#oop-module-pattern-class-based)

---

## Client-Server Communication

### RemoteEvent (Async, One-Way)

Use for fire-and-forget messages. The sender does not wait for a response.

**Server to Client:**
```luau
-- ReplicatedStorage/Remotes/NotifyEvent (RemoteEvent instance)

-- SERVER: fire to one client
local NotifyEvent = game:GetService("ReplicatedStorage").Remotes.NotifyEvent

NotifyEvent:FireClient(player, "You picked up a coin!", 1)

-- SERVER: fire to ALL clients
NotifyEvent:FireAllClients("A boss has spawned!")
```

```luau
-- CLIENT: listen for server messages
local NotifyEvent = game:GetService("ReplicatedStorage").Remotes.NotifyEvent

NotifyEvent.OnClientEvent:Connect(function(message, amount)
    print("Server says:", message, amount)
end)
```

**Client to Server:**
```luau
-- CLIENT: fire to server
local DamageEvent = game:GetService("ReplicatedStorage").Remotes.DamageEvent
DamageEvent:FireServer(targetId, 25)
```

```luau
-- SERVER: listen for client messages (player is auto-injected as first arg)
local DamageEvent = game:GetService("ReplicatedStorage").Remotes.DamageEvent

DamageEvent.OnServerEvent:Connect(function(player, targetId, damage)
    -- ALWAYS validate! Never trust the client.
    if not isValidTarget(targetId) then return end
    if damage > MAX_ALLOWED_DAMAGE then return end

    applyDamage(player, targetId, damage)
end)
```

### RemoteFunction (Sync, Two-Way / Request-Response)

Use when the caller needs a return value. **Only use `InvokeServer` (client calling server).** Avoid `InvokeClient` because if the client disconnects or errors, the server thread hangs.

```luau
-- CLIENT: request data from server
local GetInventory = game:GetService("ReplicatedStorage").Remotes.GetInventory

local inventory = GetInventory:InvokeServer()
for _, item in inventory do
    print(item.Name, item.Quantity)
end
```

```luau
-- SERVER: handle the request
local GetInventory = game:GetService("ReplicatedStorage").Remotes.GetInventory

GetInventory.OnServerInvoke = function(player)
    -- player is auto-injected
    local data = DataManager.getPlayerData(player)
    return data.Inventory
end
```

> **Warning:** Never use `RemoteFunction:InvokeClient()`. If the client's callback errors or the player leaves, the server-side calling thread yields forever. Use `RemoteEvent` pairs instead if you need server-to-client request/response.

### BindableEvent (Same-Side Communication)

Use for decoupled communication between scripts on the **same** side (server-to-server or client-to-client). Does not cross the network boundary.

```luau
-- SERVER: script A fires, script B listens
local RoundEndEvent = Instance.new("BindableEvent")
RoundEndEvent.Name = "RoundEndEvent"
RoundEndEvent.Parent = game:GetService("ServerScriptService")

-- Script A
RoundEndEvent:Fire("Team Alpha", 15)

-- Script B
RoundEndEvent.Event:Connect(function(winningTeam, score)
    print(winningTeam .. " won with " .. score .. " points")
end)
```

### UnreliableRemoteEvent (High-Frequency, Loss-Tolerant)

Use for data that is sent very frequently where occasional packet loss is acceptable. Roblox may drop packets to reduce bandwidth. Ideal for cosmetic/visual updates.

**Use cases:** Character facing direction, cursor position, cosmetic effects, real-time position hints.

**Do NOT use for:** Damage, purchases, state changes, anything where a missed packet causes bugs.

```luau
-- ReplicatedStorage/Remotes/CursorPosition (UnreliableRemoteEvent instance)

-- CLIENT: send cursor position every frame
local RunService = game:GetService("RunService")
local CursorEvent = game:GetService("ReplicatedStorage").Remotes.CursorPosition

RunService.RenderStepped:Connect(function()
    local mousePos = UserInputService:GetMouseLocation()
    CursorEvent:FireServer(mousePos)
end)
```

```luau
-- SERVER: relay to other players
CursorEvent.OnServerEvent:Connect(function(player, mousePos)
    -- Relay to everyone except the sender
    for _, otherPlayer in Players:GetPlayers() do
        if otherPlayer ~= player then
            CursorEvent:FireClient(otherPlayer, player, mousePos)
        end
    end
end)
```

### Communication Summary Table

| Type | Direction | Blocking? | Reliable? | Use Case |
|---|---|---|---|---|
| `RemoteEvent` | Client <-> Server | No | Yes | Actions, notifications, state changes |
| `RemoteFunction` | Client -> Server only (safe) | Yes (yields) | Yes | Data requests, queries |
| `BindableEvent` | Same side | No | N/A (local) | Decoupled same-side messaging |
| `BindableFunction` | Same side | Yes (yields) | N/A (local) | Same-side request/response |
| `UnreliableRemoteEvent` | Client <-> Server | No | No | High-frequency cosmetic data |

---

## Module Script Architecture

### Basic Module Pattern

Every ModuleScript returns a single table. Functions and data are fields on that table.

```luau
-- ReplicatedStorage/Modules/InventoryModule.lua
local InventoryModule = {}

local playerInventories: { [Player]: { [string]: number } } = {}

function InventoryModule.init()
    -- Called once during startup to wire up connections
    game:GetService("Players").PlayerRemoving:Connect(function(player)
        playerInventories[player] = nil
    end)
end

function InventoryModule.addItem(player: Player, itemId: string, quantity: number)
    local inv = playerInventories[player]
    if not inv then
        inv = {}
        playerInventories[player] = inv
    end
    inv[itemId] = (inv[itemId] or 0) + quantity
end

function InventoryModule.getItem(player: Player, itemId: string): number
    local inv = playerInventories[player]
    if not inv then return 0 end
    return inv[itemId] or 0
end

function InventoryModule.getAll(player: Player): { [string]: number }
    return playerInventories[player] or {}
end

return InventoryModule
```

### The `require()` Pattern

```luau
-- ServerScriptService/Main.server.lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

-- Shared modules (both sides can require these)
local ItemData = require(ReplicatedStorage.Modules.ItemData)

-- Server-only modules
local InventoryModule = require(ServerStorage.Modules.InventoryModule)

-- Initialize modules that need setup
InventoryModule.init()
```

**Key facts about `require()`:**
- The module runs **once**. Subsequent `require()` calls return the cached result.
- The module runs in the **context** of the first requirer (server or client).
- If a server Script requires a module in `ReplicatedStorage`, it runs on the server. If a LocalScript requires the same module, a separate client-side copy runs.

### Avoiding Circular Dependencies

Circular dependencies occur when Module A requires Module B, and Module B requires Module A. This causes an infinite loop or returns `nil`.

**Problem** — two separate files that require each other (each block is one file; compiled
together they are not a valid single chunk):
```luau
-- ModuleA.lua
local ModuleB = require(script.Parent.ModuleB) -- ModuleB hasn't finished loading
-- ...
return ModuleA
```
```luau
-- ModuleB.lua
local ModuleA = require(script.Parent.ModuleA) -- ModuleA hasn't finished loading
-- ...
return ModuleB
```

**Solution 1: Deferred initialization with `init()` pattern**
```luau
-- ModuleA.lua
local ModuleA = {}
local ModuleB -- forward declaration

function ModuleA.init(modules)
    ModuleB = modules.ModuleB
end

function ModuleA.doSomething()
    ModuleB.helper()
end

return ModuleA
```

```luau
-- Main.server.lua (the bootstrapper)
local ModuleA = require(path.to.ModuleA)
local ModuleB = require(path.to.ModuleB)

-- Wire up cross-references after all modules are loaded
local modules = { ModuleA = ModuleA, ModuleB = ModuleB }
ModuleA.init(modules)
ModuleB.init(modules)

-- Now start the game
ModuleA.start()
```

**Solution 2: Dependency inversion -- extract shared logic into a third module**

Instead of A and B depending on each other, extract the shared concern into module C that both depend on. Dependencies flow in one direction.

**Solution 3: Event-driven decoupling with BindableEvents**

Instead of calling directly into another module, fire a BindableEvent that the other module listens to. Neither module requires the other.

### OOP Module Pattern (Class-based)

```luau
-- ReplicatedStorage/Modules/Weapon.lua
local Weapon = {}
Weapon.__index = Weapon

export type Weapon = typeof(setmetatable({} :: {
    name: string,
    damage: number,
    cooldown: number,
    _lastFired: number,
}, Weapon))

function Weapon.new(name: string, damage: number, cooldown: number): Weapon
    local self = setmetatable({}, Weapon)
    self.name = name
    self.damage = damage
    self.cooldown = cooldown
    self._lastFired = 0
    return self
end

function Weapon.canFire(self: Weapon): boolean
    return (os.clock() - self._lastFired) >= self.cooldown
end

function Weapon.fire(self: Weapon): number?
    if not self:canFire() then
        return nil
    end
    self._lastFired = os.clock()
    return self.damage
end

return Weapon
```

```luau
-- Usage
local Weapon = require(ReplicatedStorage.Modules.Weapon)
local sword = Weapon.new("Iron Sword", 25, 0.8)

if sword:canFire() then
    local dmg = sword:fire()
end
```

---
