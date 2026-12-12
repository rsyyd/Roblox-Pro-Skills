<!-- origin: legacy-lessons -->
# Luau: Best Practices

> Luau best practices, anti-patterns, and the sharp edges that cost debugging hours.
> Verify against current docs before relying on details.

## Contents

- [Best Practices](#best-practices)
  - [Naming Conventions](#naming-conventions)
  - [Module Structure](#module-structure)
  - [General Guidelines](#general-guidelines)
- [Anti-Patterns](#anti-patterns)
  - [Deprecated Global Functions](#deprecated-global-functions)
  - [Polling Instead of Events](#polling-instead-of-events)
  - [String Concatenation in Loops](#string-concatenation-in-loops)
  - [Global Variables](#global-variables)
  - [Missing pcall on Fallible Calls](#missing-pcall-on-fallible-calls)
  - [Trusting Client Input](#trusting-client-input)
- [Sharp Edges](#sharp-edges)
  - [1-Based Indexing](#1-based-indexing)
  - [The `#` Operator and Nil Gaps](#the-operator-and-nil-gaps)
  - [Nil in Tables](#nil-in-tables)
  - [Metatables: Powerful but Error-Prone](#metatables-powerful-but-error-prone)
  - [Equality and Type Coercion](#equality-and-type-coercion)
  - [Table Reference Semantics](#table-reference-semantics)
  - [Scope and Closures](#scope-and-closures)

---

## Best Practices

### Naming Conventions

```luau
-- PascalCase: classes, modules, services, types, enums
local CombatService = {}
local WeaponManager = require(script.WeaponManager)
type PlayerData = { name: string, level: number }

-- camelCase: variables, function names, method names, parameters
local playerHealth = 100
local function calculateDamage(baseDamage: number): number end
function Weapon.getDurability(self: Weapon): number end

-- UPPER_CASE: constants
local MAX_HEALTH = 100
local RESPAWN_DELAY = 5
local DEFAULT_SPEED = 16

-- Prefix private members with underscore (convention, not enforced)
function MyClass._internalMethod(self: MyClass) end
local _cachedValue = nil
```

### Module Structure

```luau
-- Standard module template
-- File: ReplicatedStorage/Modules/InventoryManager.lua

-- Services at the top
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")

-- Dependencies
local Types = require(ReplicatedStorage.Shared.Types)
local Signal = require(ReplicatedStorage.Packages.Signal)

-- Constants
local MAX_SLOTS = 20
local STACK_LIMIT = 99

-- Module table
local InventoryManager = {}

-- Private state
local inventories: { [Player]: Types.Inventory } = {}

-- Public API with type annotations
function InventoryManager.getInventory(player: Player): Types.Inventory?
    return inventories[player]
end

function InventoryManager.addItem(player: Player, itemId: string, quantity: number): boolean
    local inventory = inventories[player]
    if not inventory then
        return false
    end
    -- ... implementation
    return true
end

-- Initialization
function InventoryManager.init()
    Players.PlayerAdded:Connect(function(player: Player)
        inventories[player] = { slots = {}, gold = 0 }
    end)

    Players.PlayerRemoving:Connect(function(player: Player)
        inventories[player] = nil
    end)
end

return InventoryManager
```

### General Guidelines

- Use `local` for every variable and function declaration.
- Add type annotations on all public module function signatures.
- Use `task.wait()` / `task.spawn()` / `task.delay()` / `task.defer()` instead of deprecated globals.
- Use `typeof()` instead of `type()` for Roblox-aware type checking.
- Set `Instance.Parent` last after configuring all properties (avoids unnecessary replication and change events).
- Clean up event connections and instances when no longer needed to avoid memory leaks.
- Validate all data received from clients on the server. Never trust the client.
- Use `pcall` / `xpcall` around any call that can fail (DataStores, HTTP, etc.).
- Prefer `string.format()` or string interpolation over `..` concatenation in hot paths.
- Use `table.freeze()` for configuration tables that should not be modified.

---

## Anti-Patterns

### Deprecated Global Functions

```luau nocheck
-- BAD: deprecated, unpredictable resume timing, no cancellation
wait(2)
spawn(function() end)
delay(2, function() end)

-- GOOD: modern task library equivalents
task.wait(2)
task.spawn(function() end)
task.delay(2, function() end)
```

### Polling Instead of Events

```luau nocheck
-- BAD: polling wastes CPU cycles
while true do
    local target = findNearestEnemy()
    if target then
        attack(target)
    end
    task.wait(0.1)
end

-- GOOD: use events or Heartbeat with state checks
local RunService = game:GetService("RunService")
RunService.Heartbeat:Connect(function(dt: number)
    local target = findNearestEnemy()
    if target then
        attack(target)
    end
end)

-- GOOD: use events when possible
CollectionService:GetInstanceAddedSignal("Enemy"):Connect(function(enemy)
    onEnemySpawned(enemy)
end)
```

### String Concatenation in Loops

```luau nocheck
-- BAD: creates a new string every iteration (O(n^2) memory)
local result = ""
for i = 1, 1000 do
    result = result .. tostring(i) .. ","
end

-- GOOD: collect into table, join once (O(n))
local parts = {}
for i = 1, 1000 do
    table.insert(parts, tostring(i))
end
local result = table.concat(parts, ",")

-- GOOD: string interpolation for small, fixed concatenations is fine
local name = `{firstName} {lastName}`
```

### Global Variables

```luau nocheck
-- BAD: pollutes shared environment, hard to track, no type checking
score = 0
function updateScore(amount)
    score += amount
end

-- GOOD: local variables, module scope
local score = 0
local function updateScore(amount: number)
    score += amount
end
```

### Missing pcall on Fallible Calls

```luau nocheck
-- BAD: crashes the script if the call fails
local data = dataStore:GetAsync("key")
local response = HttpService:RequestAsync({ Url = "https://api.example.com" })

-- GOOD: wrap in pcall
local success, data = pcall(dataStore.GetAsync, dataStore, "key")
if not success then
    warn("DataStore read failed:", data)
    data = {} -- fallback
end

local success, response = pcall(HttpService.RequestAsync, HttpService, {
    Url = "https://api.example.com",
})
if not success then
    warn("HTTP request failed:", response)
end
```

### Trusting Client Input

```luau nocheck
-- BAD: applying client values without validation
remoteEvent.OnServerEvent:Connect(function(player, damage, targetName)
    local target = Players:FindFirstChild(targetName)
    target.Character.Humanoid:TakeDamage(damage) -- client controls damage!
end)

-- GOOD: validate everything, use server-authoritative logic
remoteEvent.OnServerEvent:Connect(function(player: Player, targetName: unknown)
    -- Type validation
    if typeof(targetName) ~= "string" then
        return
    end

    -- Existence validation
    local target = Players:FindFirstChild(targetName)
    if not target or not target.Character then
        return
    end

    local targetHumanoid = target.Character:FindFirstChildOfClass("Humanoid")
    if not targetHumanoid then
        return
    end

    -- Server calculates damage based on attacker's weapon, not client data
    local weapon = getEquippedWeapon(player)
    if not weapon then
        return
    end

    -- Range check
    local attackerPos = player.Character and player.Character:GetPivot().Position
    local targetPos = target.Character:GetPivot().Position
    if not attackerPos or (attackerPos - targetPos).Magnitude > weapon.range then
        return
    end

    -- Cooldown check
    if not canAttack(player) then
        return
    end

    targetHumanoid:TakeDamage(weapon.damage)
end)
```

---

## Sharp Edges

### 1-Based Indexing

Luau arrays are 1-indexed. The first element is `array[1]`, not `array[0]`.

```luau
local items = { "first", "second", "third" }
print(items[1]) --> "first"
print(items[0]) --> nil (NOT an error, just nil)

-- Off-by-one errors are common when porting from other languages
for i = 1, #items do -- correct: 1 to length
    print(items[i])
end
```

### The `#` Operator and Nil Gaps

The `#` (length) operator is only reliable for **contiguous arrays** with no nil gaps.

```luau
-- Reliable: contiguous array
local a = { 1, 2, 3, 4, 5 }
print(#a) --> 5 (correct)

-- UNRELIABLE: array with nil gap
local b = { 1, 2, nil, 4, 5 }
print(#b) --> could be 2 or 5 (undefined behavior!)

-- The length operator finds ANY valid boundary where t[n] ~= nil and t[n+1] == nil
-- With gaps, multiple boundaries exist, and the result is unpredictable

-- SAFE: if you need to handle sparse data, use a dictionary with explicit count
local sparse: { [number]: string } = {}
local count = 0
sparse[1] = "a"
count += 1
sparse[5] = "e"
count += 1
-- Use count, not #sparse
```

### Nil in Tables

```luau
-- Setting a table value to nil REMOVES the key
local t = { a = 1, b = 2, c = 3 }
t.b = nil
-- t is now { a = 1, c = 3 } — "b" key no longer exists

-- This means you cannot store nil as a meaningful value in a table
-- Use a sentinel value instead if you need to distinguish "absent" from "nil"
local NONE = newproxy(false) -- unique sentinel
local cache = {}
cache["key"] = NONE -- means "we checked, value is absent"
-- cache["other"] is nil, meaning "we haven't checked yet"

-- nil in arrays causes gaps (see # operator issue above)
local list = { 1, 2, 3 }
list[2] = nil -- creates a gap — DO NOT DO THIS
-- Use table.remove(list, 2) instead to shift elements down
```

### Metatables: Powerful but Error-Prone

```luau nocheck
-- Common mistake: forgetting __index
local MyClass = {}
-- Missing: MyClass.__index = MyClass

function MyClass.new()
    return setmetatable({}, MyClass)
end

function MyClass.doSomething(self: any)
    print("doing something")
end

local obj = MyClass.new()
obj:doSomething() --> ERROR: attempt to call a nil value
-- Because __index is not set, method lookup fails

-- Common mistake: using . instead of : for method definitions
function MyClass.method(self: any) end  -- explicit self (works with both . and :)
function MyClass:method() end            -- implicit self (syntactic sugar)
-- Both are valid, but be consistent. The explicit self style with type annotation
-- is preferred in modern Luau for better type checking.

-- Common mistake: modifying the metatable instead of the instance
function MyClass.setName(self: any, name: string)
    -- BAD: this sets it on the class table, shared by all instances!
    MyClass.name = name

    -- GOOD: set on the instance
    self.name = name
end
```

### Equality and Type Coercion

```luau
-- Luau does NOT coerce types in comparisons (unlike JavaScript)
print(0 == "0")    --> false
print(1 == true)   --> false
print("" == false) --> false

-- Only nil and false are falsy
-- 0, "", and empty tables are TRUTHY
if 0 then print("0 is truthy") end         --> prints
if "" then print("empty string is truthy") end --> prints
if {} then print("empty table is truthy") end  --> prints

-- This means you cannot use `if value then` to check for empty strings or zero
-- Be explicit:
if value ~= nil and value ~= "" then end
if value ~= nil and value ~= 0 then end
```

### Table Reference Semantics

```luau
-- Tables are passed and assigned by REFERENCE, not by value
local original = { 1, 2, 3 }
local alias = original
alias[1] = 99
print(original[1]) --> 99 (both point to the same table)

-- To get an independent copy, use table.clone (shallow) or a deep copy function
local copy = table.clone(original)
copy[1] = 0
print(original[1]) --> 99 (unaffected)

-- But nested tables are still shared in a shallow clone
local nested = { data = { 1, 2, 3 } }
local shallowCopy = table.clone(nested)
shallowCopy.data[1] = 99
print(nested.data[1]) --> 99 (shared reference!)
-- Use a deep copy for nested structures
```

### Scope and Closures

```luau
-- Common loop closure bug
local functions = {}
for i = 1, 5 do
    functions[i] = function()
        return i
    end
end
-- In Luau, each loop iteration creates a new 'i' variable,
-- so this actually works correctly (unlike some other languages)
print(functions[1]()) --> 1
print(functions[5]()) --> 5

-- But watch out with while loops — the variable is shared
local fns = {}
local i = 1
while i <= 5 do
    fns[i] = function()
        return i
    end
    i += 1
end
print(fns[1]()) --> 6 (all functions share the same 'i' which is now 6)

-- Fix: capture the value in a local
local fns2 = {}
local j = 1
while j <= 5 do
    local captured = j
    fns2[j] = function()
        return captured
    end
    j += 1
end
print(fns2[1]()) --> 1 (correct)
```
