<!-- origin: legacy-lessons -->
# Troubleshooting: Sharp Edges Medium

> Medium footguns: mobile part counts, require-time yields, nil gaps, yields.
> Verify against current docs before relying on details.

> **Currency note:** this file came in from the older lesson library and has not been re-verified against the 2026 API. Treat engine facts as leads to confirm in the Creator docs; the patterns and failure modes are the durable part.

## Contents

- [SE-7 | Medium | Part Count on Mobile](#se-7-medium-part-count-on-mobile)
  - [Description](#description)
  - [Symptoms](#symptoms)
  - [Solution](#solution)
  - [Code Example](#code-example)
- [SE-8 | Medium | Yielding in Module Require](#se-8-medium-yielding-in-module-require)
  - [Description](#description)
  - [Symptoms](#symptoms)
  - [Solution](#solution)
  - [Code Example](#code-example)
- [SE-9 | Medium | Table Length with Nil Gaps](#se-9-medium-table-length-with-nil-gaps)
  - [Description](#description)
  - [Symptoms](#symptoms)
  - [Solution](#solution)
  - [Code Example](#code-example)
- [SE-11 | Medium | Infinite Yield Warning](#se-11-medium-infinite-yield-warning)
  - [Description](#description)
  - [Symptoms](#symptoms)
  - [Solution](#solution)
  - [Code Example](#code-example)

---

## SE-7 | Medium | Part Count on Mobile

### Description

Mobile devices (especially low-end Android phones and older iPads) have significantly less
GPU and CPU headroom than desktop PCs. A map with 50,000 parts may run at 60 FPS on desktop
but 10 FPS on mobile. Roblox's renderer must process every part for shadows, lighting, and
physics. Exceeding roughly 10,000 visible parts on mobile causes frame drops, overheating,
and crashes.

### Symptoms

- Good FPS on desktop/console, unplayable on phones.
- Mobile crash reports with no obvious scripting error.
- Players on mobile complain about lag in specific areas of the map.
- Battery drain reports from mobile players.

### Solution

- Keep visible part count under **10,000** for mobile targets.
- Enable **StreamingEnabled** to only load geometry near the player.
- Use **MeshPart** and **unions** to reduce draw calls.
- Configure **LOD** (Level of Detail) for distant objects.
- Use the **MicroProfiler** to identify rendering bottlenecks.

### Code Example

```luau
-- Workspace configuration (set via Properties or a setup script)

-- Enable StreamingEnabled on Workspace
local Workspace = game:GetService("Workspace")

-- StreamingEnabled must be set before the game starts (in Studio properties)
-- These properties control streaming behavior at runtime:
Workspace.StreamingMinRadius = 128   -- Always load parts within 128 studs
Workspace.StreamingTargetRadius = 256 -- Try to load parts within 256 studs
Workspace.StreamingPauseMode = Enum.StreamingPauseMode.ClientPhysicsPause

-- ModelStreamingMode on individual models controls their streaming behavior:
-- Example: Mark a distant mountain as "Opportunistic" so it unloads aggressively
local distantMountain = Workspace:FindFirstChild("DistantMountain")
if distantMountain and distantMountain:IsA("Model") then
    distantMountain.ModelStreamingMode = Enum.ModelStreamingMode.Opportunistic
end

-- Mark important gameplay models as "Persistent" so they never unload
local spawnArea = Workspace:FindFirstChild("SpawnArea")
if spawnArea and spawnArea:IsA("Model") then
    spawnArea.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
end

-- LOD via RenderFidelity on MeshParts
-- Automatic: Roblox picks LOD based on distance (recommended)
-- Performance: Always use lowest LOD
-- Precise: Always use highest LOD
for _, meshPart in Workspace:GetDescendants() do
    if meshPart:IsA("MeshPart") then
        meshPart.RenderFidelity = Enum.RenderFidelity.Automatic
    end
end
```

---

## SE-8 | Medium | Yielding in Module Require

### Description

When you `require()` a ModuleScript, Luau executes the module body **synchronously** on the
requiring thread. If the module body contains a yielding call (`WaitForChild`, `task.wait`,
an HTTP request, etc.), **every script that requires this module blocks** until the yield
resolves. If two modules require each other and both yield, you get a deadlock. If the yield
never resolves (e.g., `WaitForChild` on a nonexistent child), the game never loads.

### Symptoms

- Game takes abnormally long to start.
- Scripts appear to hang during loading with no errors.
- Adding a new `require()` to a module causes unrelated scripts to break.
- Circular dependency deadlocks that are extremely hard to debug.

### Solution

**Never yield in a module's body.** The module body should only define functions and return
a table. Use an explicit `:Init()` and `:Start()` lifecycle pattern. A bootstrap script
calls `Init()` on all modules first (for setup), then `Start()` on all modules (for runtime
logic that may depend on other modules being initialized).

### Code Example

```luau
-- WRONG: Yielding in module body
-- local MyModule = {}
-- local someInstance = workspace:WaitForChild("ImportantThing") -- BLOCKS ALL REQUIRERS
-- function MyModule.doSomething()
--     return someInstance.Name
-- end
-- return MyModule

-- CORRECT: No yields in module body; use Init/Start pattern
-- ReplicatedStorage/Shared/CombatSystem.luau

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CombatSystem = {}

local weaponConfig: Folder? = nil
local remotes: Folder? = nil

-- Init: called first, safe to reference other modules but DO NOT start gameplay logic
function CombatSystem:Init()
    -- WaitForChild is fine here because Init is called by the bootstrap,
    -- not during require()
    weaponConfig = ReplicatedStorage:WaitForChild("WeaponConfig", 10)
    remotes = ReplicatedStorage:WaitForChild("Remotes", 10)

    if not weaponConfig then
        error("[CombatSystem] WeaponConfig folder not found!")
    end
end

-- Start: called after ALL modules have Init'd. Safe to connect events and run logic.
function CombatSystem:Start()
    if remotes then
        local attackRemote = remotes:FindFirstChild("Attack")
        if attackRemote and attackRemote:IsA("RemoteEvent") then
            attackRemote.OnServerEvent:Connect(function(player, ...)
                CombatSystem:_handleAttack(player, ...)
            end)
        end
    end
end

function CombatSystem:_handleAttack(player: Player, targetId: number)
    -- Combat logic here
end

return CombatSystem
```

```luau
-- ServerScriptService/Bootstrap.server.luau
-- Orchestrates module initialization in the correct order

local modules = {
    require(script.Parent.Services.PlayerDataService),
    require(script.Parent.Services.CurrencyService),
    require(script.Parent.Services.CombatSystem),
    require(script.Parent.Services.ShopService),
}

-- Phase 1: Init all modules (order-independent setup)
for _, mod in modules do
    if mod.Init then
        mod:Init()
    end
end

-- Phase 2: Start all modules (gameplay logic, event connections)
for _, mod in modules do
    if mod.Start then
        mod:Start()
    end
end

print("[Bootstrap] All systems initialized and started.")
```

---

## SE-9 | Medium | Table Length with Nil Gaps

### Description

The `#` (length) operator in Luau is only reliable for **sequence tables** — arrays with
consecutive integer keys starting at 1 and no `nil` gaps. If you remove an element by setting
it to `nil` (e.g., `myTable[3] = nil`), the table now has a hole. The `#` operator may return
any valid boundary — it could return 2, or 5, or any index where `t[n] ~= nil` and
`t[n+1] == nil`. This is not a bug; it is defined behavior that catches many developers off
guard.

### Symptoms

- `for i = 1, #tbl` skips elements or processes fewer than expected.
- Inventory displays missing items that exist in the data.
- Random off-by-one errors that seem to "fix themselves" after a while.
- Different behavior on different servers for the same data.

### Solution

- **Never set array elements to `nil`.** Use `table.remove()` to shift elements down.
- Use `ipairs()` for ordered iteration — it stops at the first `nil`.
- If you need sparse data, use a dictionary (string keys) and iterate with `pairs()`.
- Track array length explicitly if you must use sparse arrays.

### Code Example

```luau
-- DANGEROUS: Using # on a table with nil gaps
local inventory = { "Sword", "Shield", nil, "Potion", "Bow" }
print(#inventory) -- Could print 2 or 5 — UNRELIABLE

-- SAFE PATTERN 1: Use table.remove instead of setting nil
local items = { "Sword", "Shield", "Helmet", "Potion" }
-- Remove "Helmet" (index 3) — shifts "Potion" down to index 3
table.remove(items, 3)
print(#items) -- Reliably prints 3: { "Sword", "Shield", "Potion" }

-- SAFE PATTERN 2: Use ipairs for iteration (stops at first nil)
local data = { 10, 20, nil, 40 }
local sum = 0
for _, value in ipairs(data) do
    sum += value -- Only adds 10 + 20 = 30; stops before nil
end

-- SAFE PATTERN 3: Use a dictionary for sparse data
local equippedSlots: { [string]: string } = {
    Head = "Crown",
    -- Chest is intentionally empty (key absent, not nil)
    Legs = "Iron Greaves",
    Feet = "Boots",
}

for slot, item in equippedSlots do
    print(slot, item) -- Iterates all entries; no nil confusion
end

-- SAFE PATTERN 4: Track length explicitly for sparse arrays
local SparseArray = {}
SparseArray.__index = SparseArray

function SparseArray.new()
    return setmetatable({ _data = {}, _length = 0 }, SparseArray)
end

function SparseArray:push(value: any)
    self._length += 1
    self._data[self._length] = value
end

function SparseArray:removeAt(index: number)
    -- Swap with last element to avoid shifting
    self._data[index] = self._data[self._length]
    self._data[self._length] = nil
    self._length -= 1
end

function SparseArray:length(): number
    return self._length -- Always accurate
end
```

---

## SE-11 | Medium | Infinite Yield Warning

### Description

`Instance:WaitForChild(name)` without a timeout parameter will yield the current thread
**forever** if the child never appears. Roblox will print an "Infinite yield possible" warning
after 5 seconds, but the thread remains stuck. If this happens in a critical path (like a
module body or initialization script), the entire system hangs silently. The warning is easy
to miss in a noisy output log.

This is especially common when:
- A developer renames an instance but forgets to update code referencing the old name.
- StreamingEnabled is on and the instance has not streamed in yet.
- The instance is created dynamically and a race condition prevents its creation.

### Symptoms

- "Infinite yield possible" warnings in output (often ignored or missed).
- Scripts that appear to "do nothing" — they are actually stuck yielding.
- Features that work in Studio but fail in live servers (due to streaming or load order).
- Debugging shows the script is alive but never progresses past a specific line.

### Solution

**Always pass a timeout** to `WaitForChild`. Handle the `nil` return when the timeout expires.
Use the timeout to fail fast and log a meaningful error instead of hanging forever.

### Code Example

```luau
-- DANGEROUS: No timeout — hangs forever if "WeaponSystem" doesn't exist
-- local weaponSystem = ReplicatedStorage:WaitForChild("WeaponSystem")

-- SAFE: Timeout with error handling
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local WAIT_TIMEOUT = 5 -- seconds

local function safeWaitForChild(
    parent: Instance,
    childName: string,
    timeout: number?
): Instance?
    local child = parent:WaitForChild(childName, timeout or WAIT_TIMEOUT)

    if not child then
        warn(
            string.format(
                "[safeWaitForChild] '%s' not found in '%s' after %d seconds. "
                    .. "Check that it exists and is spelled correctly.",
                childName,
                parent:GetFullName(),
                timeout or WAIT_TIMEOUT
            )
        )
    end

    return child
end

-- Usage: gracefully handle missing instances
local weaponFolder = safeWaitForChild(ReplicatedStorage, "Weapons", 10)
if not weaponFolder then
    -- Fall back, disable the feature, or error out early
    error("[Init] Cannot start without Weapons folder!")
end

-- Chain safely
local swordConfig = weaponFolder and safeWaitForChild(weaponFolder, "SwordConfig")
if swordConfig then
    print("Sword damage:", swordConfig:GetAttribute("Damage"))
end

-- For client scripts with StreamingEnabled, instances may not be streamed in yet.
-- Use WaitForChild with a generous timeout:
local function waitForStreamedModel(name: string): Model?
    local model = safeWaitForChild(workspace, name, 30) -- 30s for streaming
    if not model then
        warn(name, "did not stream in within 30 seconds")
    end
    return model :: Model?
end
```

---
