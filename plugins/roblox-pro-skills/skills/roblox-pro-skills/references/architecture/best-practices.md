<!-- origin: legacy-lessons -->
# Architecture: Best Practices

> Architecture best practices and anti-patterns.
> Verify against current docs before relying on details.

## Best Practices

### Separation of Concerns

Each script or module should have a single, clear responsibility. A `CombatService` handles damage and health. A `DataService` handles saving and loading. They communicate via well-defined interfaces, not by reaching into each other's internals.

### Single Responsibility

One module = one job. If a module handles inventory AND crafting AND trading, split it into `InventoryModule`, `CraftingModule`, and `TradingModule`.

### Minimal Coupling

Modules should depend on abstractions (function calls, events), not on internal state of other modules. If module A needs data from module B, A calls `B.getData()` rather than reading `B._internalTable` directly.

### Server Owns State

The server is the **single source of truth** for all game state. Clients render and predict, but the server validates and authorizes.

```luau nocheck
-- BAD: Client decides damage and tells server
-- Client: FireServer("DealDamage", target, 9999)  -- exploiter sets 9999

-- GOOD: Client tells server "I attacked target", server calculates damage
-- Client: FireServer("AttackRequest", targetId)
-- Server: validates range, cooldown, calculates damage from weapon stats
```

### Validate All Client Input

Every `OnServerEvent` and `OnServerInvoke` handler must validate:
- **Type checking:** Is the argument the expected type? (`typeof(value) == "string"`)
- **Range checking:** Is the number within expected bounds?
- **Ownership checking:** Does this player have permission to perform this action?
- **Rate limiting:** Is this player sending requests too fast?

```luau
RemoteEvent.OnServerEvent:Connect(function(player, targetId, ...)
    -- Type check
    if typeof(targetId) ~= "string" then return end

    -- Existence check
    local target = findEntityById(targetId)
    if not target then return end

    -- Range check
    local character = player.Character
    if not character then return end
    local distance = (character.PrimaryPart.Position - target.Position).Magnitude
    if distance > MAX_INTERACTION_RANGE then return end

    -- Process the valid request
    processAction(player, target)
end)
```

### Use ModuleScripts Everywhere

Avoid putting game logic directly in Scripts or LocalScripts. Instead, keep Scripts/LocalScripts as thin bootstrappers that require and initialize ModuleScripts. This makes code reusable, testable, and organized.

### Centralize Remote Definitions

Create all RemoteEvents and RemoteFunctions in one place rather than scattering `Instance.new("RemoteEvent")` across multiple scripts.

```luau
-- ServerScriptService/CreateRemotes.server.lua (runs first)
local remoteFolder = Instance.new("Folder")
remoteFolder.Name = "Remotes"
remoteFolder.Parent = game:GetService("ReplicatedStorage")

local remotes = {
    "DamageEvent",
    "ShopPurchase",
    "ChatMessage",
    "PlayerReady",
}

for _, name in remotes do
    local remote = Instance.new("RemoteEvent")
    remote.Name = name
    remote.Parent = remoteFolder
end
```

### Use Types and Constants

Define shared constants and Luau types in `ReplicatedStorage` so both sides use the same definitions.

```luau
-- ReplicatedStorage/Modules/Constants.lua
local Constants = {
    MAX_HEALTH = 100,
    WALK_SPEED = 16,
    SPRINT_SPEED = 24,
    MAX_INVENTORY_SLOTS = 20,
    INTERACTION_RANGE = 10,

    ItemRarity = {
        Common = 1,
        Uncommon = 2,
        Rare = 3,
        Epic = 4,
        Legendary = 5,
    },
}

return Constants
```

---

## Anti-Patterns

### God Scripts

**Problem:** One massive script (500+ lines) that handles spawning, combat, data, UI, and everything else. Impossible to debug, modify, or collaborate on.

**Fix:** Break into ModuleScripts with clear responsibilities. The main script becomes a thin bootstrapper.

### Circular Requires

**Problem:** Module A requires Module B, which requires Module A. Causes one of them to receive an incomplete (empty table) reference.

**Fix:** Use the `init()` pattern (Section 6), dependency inversion, or event-driven decoupling.

### Server Logic in ReplicatedStorage

**Problem:** Placing server-only game logic modules in `ReplicatedStorage`. Exploiters can read the source code, understand validation logic, and craft exploits.

**Fix:** Keep server logic in `ServerScriptService` or `ServerStorage`. Only put genuinely shared code (types, constants, utilities) in `ReplicatedStorage`.

### Scripts in Workspace

**Problem:** Placing Scripts directly as children of Workspace or models in Workspace. These are visible to clients (exploiters can read them), are hard to find during development, and create organizational debt.

**Fix:** Put all server scripts in `ServerScriptService`. If you need a script to reference a specific model, have the script in `ServerScriptService` and use a path reference or CollectionService tag to find the model.

### Not Using ModuleScripts

**Problem:** Duplicating logic across multiple Scripts/LocalScripts instead of extracting shared code into ModuleScripts.

**Fix:** If two scripts share logic, extract it into a ModuleScript in the appropriate location (`ReplicatedStorage` for shared, `ServerStorage` for server-only).

### Trusting Client Data

**Problem:** Server blindly applies whatever the client sends (damage values, item quantities, positions).

**Fix:** The server must independently validate and calculate. The client sends **intent** ("I want to attack this target"), not **outcome** ("I dealt 500 damage").

### Polling Instead of Events

**Problem:** Using `while true do wait(1)` loops to check if something changed, instead of connecting to events.

**Fix:** Use `.Changed`, `.GetPropertyChangedSignal()`, `RemoteEvent`, or `BindableEvent` to react to changes.

```luau nocheck
-- BAD: polling
while true do
    task.wait(1)
    if player.Character and player.Character.Humanoid.Health <= 0 then
        handleDeath()
    end
end

-- GOOD: event-driven
humanoid.Died:Connect(function()
    handleDeath()
end)
```

### Overusing RemoteFunctions

**Problem:** Using `RemoteFunction` for everything, including fire-and-forget actions that do not need a return value. Each `InvokeServer` call yields the client thread until the server responds.

**Fix:** Use `RemoteEvent` for actions that do not need a response. Reserve `RemoteFunction` for when the client genuinely needs data back from the server.

### Ignoring `task` Library

**Problem:** Using deprecated `wait()`, `spawn()`, and `delay()` which have throttling issues and unclear behavior.

**Fix:** Use the `task` library: `task.wait()`, `task.spawn()`, `task.delay()`, `task.defer()`.

```luau nocheck
-- BAD
wait(1)
spawn(function() doWork() end)

-- GOOD
task.wait(1)
task.spawn(function() doWork() end)
```
