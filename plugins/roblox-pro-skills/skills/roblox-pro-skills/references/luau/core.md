<!-- origin: legacy-lessons -->
# Luau: Core

> Luau language core: values, closures, metatables, idioms, and Roblox-specific patterns.
> Verify against current docs before relying on details.

## Contents

- [Overview](#overview)
- [Core Concepts](#core-concepts)
  - [Variables](#variables)
  - [Functions](#functions)
  - [Tables](#tables)
  - [Control Flow](#control-flow)
  - [String Manipulation](#string-manipulation)
  - [Math Operations](#math-operations)
- [Roblox-Specific Patterns](#roblox-specific-patterns)
  - [Instance Creation and Manipulation](#instance-creation-and-manipulation)
  - [Service Access](#service-access)
  - [Event Connections](#event-connections)
  - [Task Library](#task-library)
  - [RemoteEvents and RemoteFunctions](#remoteevents-and-remotefunctions)
- [Common Idioms](#common-idioms)
  - [Table Operations](#table-operations)
  - [String Patterns](#string-patterns)
  - [Instance Tree Traversal](#instance-tree-traversal)
  - [Math Helpers](#math-helpers)

---

## Overview

Load this reference when the task involves:

- General Luau syntax questions or code generation
- Type system usage, annotations, or generics
- Roblox-specific API patterns (services, events, instances)
- OOP design with metatables and module-based classes
- Async/concurrent programming (coroutines, Promises, task library)
- Performance optimization or idiomatic Luau style
- Debugging common pitfalls (1-based indexing, nil in tables, deprecated APIs)

Luau is Roblox's fork of Lua 5.1 with gradual typing, performance improvements, and additional built-in functions. It is NOT standard Lua 5.1 — it has its own type system, generics, `continue` keyword, compound assignment operators (`+=`, `-=`, etc.), string interpolation, and other extensions.

---

## Core Concepts

### Variables

All variables should be declared `local`. Global variables pollute the shared environment and cause hard-to-trace bugs.

```luau
-- Correct: always use local
local playerName = "Alice"
local score = 0
local isAlive = true

-- Constants use UPPER_CASE by convention
local MAX_HEALTH = 100
local RESPAWN_TIME = 5

-- Multiple assignment
local x, y, z = 1, 2, 3

-- Compound assignment (Luau extension, not in Lua 5.1)
score += 10
score -= 5
score *= 2
score /= 2
```

### Functions

```luau
-- Standard function declaration
local function calculateDamage(baseDamage: number, multiplier: number): number
    return baseDamage * multiplier
end

-- Anonymous function / closure
local onHit = function(target: Part)
    target:Destroy()
end

-- Variadic functions
local function logMessage(prefix: string, ...: any)
    local args = { ... }
    local message = prefix .. ": " .. table.concat(args, ", ")
    print(message)
end

-- Functions are first-class values
local function applyToAll(items: { Instance }, action: (Instance) -> ())
    for _, item in items do
        action(item)
    end
end

-- Multiple return values
local function getPosition(): (number, number, number)
    return 10, 20, 30
end

local x, y, z = getPosition()
```

### Tables

Tables are the only compound data structure in Luau. They serve as arrays, dictionaries, objects, and namespaces.

```luau
-- Array (sequential integer keys, 1-based)
local fruits = { "apple", "banana", "cherry" }
print(fruits[1]) --> "apple"
print(#fruits)   --> 3

-- Dictionary (string keys)
local player = {
    name = "Alice",
    health = 100,
    inventory = {},
}
print(player.name)       --> "Alice"
print(player["health"])  --> 100

-- Mixed table (legal but discouraged — see Sharp Edges)
-- Avoid mixing array and dictionary parts

-- Nested tables
local config = {
    graphics = {
        quality = "high",
        shadows = true,
    },
    audio = {
        volume = 0.8,
        music = true,
    },
}
print(config.graphics.quality) --> "high"

-- Table as a namespace / module
local MathUtils = {}

function MathUtils.lerp(a: number, b: number, t: number): number
    return a + (b - a) * t
end

function MathUtils.clampedLerp(a: number, b: number, t: number): number
    return MathUtils.lerp(a, b, math.clamp(t, 0, 1))
end
```

### Control Flow

```luau
-- if / elseif / else
local health = 50
if health <= 0 then
    print("Dead")
elseif health < 30 then
    print("Critical")
else
    print("Alive")
end

-- Numeric for (start, end, step)
for i = 1, 10 do
    print(i)
end

for i = 10, 1, -1 do
    print(i) -- countdown
end

-- Generic for with ipairs (array iteration, respects order)
local items = { "sword", "shield", "potion" }
for index, item in ipairs(items) do
    print(index, item)
end

-- Generalized iteration (Luau extension — preferred over ipairs/pairs)
for index, item in items do
    print(index, item)
end

-- Dictionary iteration
local stats = { health = 100, mana = 50, stamina = 75 }
for key, value in stats do
    print(key, value)
end

-- while loop
local count = 0
while count < 10 do
    count += 1
end

-- repeat-until loop (condition checked AFTER body, body always runs at least once)
local attempts = 0
repeat
    attempts += 1
    local success = attempts >= 3
until success

-- continue (Luau extension — skips to next iteration)
for i = 1, 10 do
    if i % 2 == 0 then
        continue
    end
    print(i) -- prints odd numbers only
end

-- break exits the loop
for i = 1, 100 do
    if i > 10 then
        break
    end
    print(i)
end
```

### String Manipulation

```luau
-- String interpolation (Luau extension — backtick strings)
local name = "Alice"
local level = 42
local message = `{name} reached level {level}!`
print(message) --> "Alice reached level 42!"

-- Expressions in interpolation
local price = 19.99
local tax = 0.08
print(`Total: ${price * (1 + tax)}`) --> "Total: $21.5892"

-- Concatenation (use sparingly — see Anti-Patterns)
local greeting = "Hello, " .. name .. "!"

-- Common string functions
print(string.len("hello"))           --> 5
print(string.upper("hello"))         --> "HELLO"
print(string.lower("HELLO"))         --> "hello"
print(string.sub("hello", 2, 4))     --> "ell"
print(string.rep("ab", 3))           --> "ababab"
print(string.reverse("hello"))       --> "olleh"
print(string.byte("A"))              --> 65
print(string.char(65))               --> "A"
print(string.find("hello world", "world")) --> 7 11
print(string.format("%.2f", 3.14159))     --> "3.14"

-- String patterns (NOT regex — see Common Idioms section)
local matched = string.match("score: 42", "%d+")
print(matched) --> "42"

-- string.split (Luau extension)
local parts = string.split("a,b,c", ",")
-- parts = {"a", "b", "c"}
```

### Math Operations

```luau
-- Arithmetic
local sum = 10 + 5       --> 15
local diff = 10 - 5      --> 5
local product = 10 * 5   --> 50
local quotient = 10 / 3  --> 3.3333...
local intDiv = 10 // 3   --> 3 (floor division, Luau extension)
local remainder = 10 % 3 --> 1
local power = 2 ^ 10     --> 1024

-- Math library
print(math.abs(-5))              --> 5
print(math.ceil(3.2))            --> 4
print(math.floor(3.8))           --> 3
print(math.max(1, 5, 3))         --> 5
print(math.min(1, 5, 3))         --> 1
print(math.sqrt(16))             --> 4
print(math.pi)                   --> 3.14159...
print(math.huge)                 --> inf
print(math.clamp(15, 0, 10))     --> 10 (Luau extension)
print(math.sign(-7))             --> -1 (Luau extension)
print(math.round(3.5))           --> 4 (Luau extension)

-- Random numbers
print(math.random())             --> [0, 1) float
print(math.random(10))           --> [1, 10] integer
print(math.random(5, 15))        --> [5, 15] integer

-- For better randomness, use Random.new()
local rng = Random.new()
print(rng:NextNumber())          --> [0, 1) float
print(rng:NextInteger(1, 100))   --> [1, 100] integer

-- Trigonometry (radians)
print(math.sin(math.pi / 2))    --> 1
print(math.cos(0))               --> 1
print(math.rad(180))             --> pi
print(math.deg(math.pi))        --> 180
```

---

## Roblox-Specific Patterns

### Instance Creation and Manipulation

```luau
-- Creating instances
local part = Instance.new("Part")
part.Name = "Floor"
part.Size = Vector3.new(50, 1, 50)
part.Position = Vector3.new(0, 0, 0)
part.Anchored = true
part.Material = Enum.Material.Grass
part.BrickColor = BrickColor.new("Bright green")
part.Parent = workspace -- ALWAYS set Parent last for performance

-- Cloning
local clone = part:Clone()
clone.Name = "FloorCopy"
clone.Position = Vector3.new(0, 0, 60)
clone.Parent = workspace

-- Destroying
part:Destroy() -- removes from hierarchy and disconnects all events
```

### Service Access

```luau
-- GetService is the canonical way to access Roblox services
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local TweenService = game:GetService("TweenService")
local HttpService = game:GetService("HttpService")
local CollectionService = game:GetService("CollectionService")
local PhysicsService = game:GetService("PhysicsService")
local MarketplaceService = game:GetService("MarketplaceService")
local DataStoreService = game:GetService("DataStoreService")
local Debris = game:GetService("Debris")

-- Services should be declared at the top of each script
-- and stored in local variables for performance and clarity
```

### Event Connections

```luau
-- Connecting to events returns an RBXScriptConnection
local Players = game:GetService("Players")

local connection: RBXScriptConnection
connection = Players.PlayerAdded:Connect(function(player: Player)
    print(`{player.Name} joined the game`)
end)

-- Disconnecting when no longer needed (prevents memory leaks)
connection:Disconnect()

-- One-shot connection with :Once()
Players.PlayerAdded:Once(function(player: Player)
    print(`First player to join: {player.Name}`)
    -- Automatically disconnects after firing once
end)

-- Waiting for an event to fire (yields the current thread)
local player = Players.PlayerAdded:Wait()
print(`{player.Name} joined`)

-- Common event patterns
local RunService = game:GetService("RunService")

-- Heartbeat fires every frame after physics (use for most game logic)
RunService.Heartbeat:Connect(function(deltaTime: number)
    -- deltaTime is seconds since last frame
end)

-- Stepped fires every frame before physics
RunService.Stepped:Connect(function(elapsedTime: number, deltaTime: number)
    -- use for input processing or pre-physics logic
end)

-- Property change events
local part = workspace:FindFirstChild("MyPart") :: Part
part:GetPropertyChangedSignal("Position"):Connect(function()
    print(`Part moved to {part.Position}`)
end)

-- Child events
workspace.ChildAdded:Connect(function(child: Instance)
    print(`New child: {child.Name}`)
end)
```

### Task Library

The `task` library is the modern replacement for deprecated globals `wait()`, `spawn()`, and `delay()`.

```luau
-- task.wait: yields the current thread for a duration (returns actual elapsed time)
local elapsed = task.wait(2) -- waits ~2 seconds
print(`Actually waited {elapsed} seconds`)

-- task.spawn: runs a function immediately in a new thread (resumes caller after)
task.spawn(function()
    print("This runs immediately in a new coroutine")
    task.wait(5)
    print("This runs 5 seconds later")
end)
print("This also runs immediately, after the spawned function yields")

-- task.delay: runs a function after a delay
task.delay(3, function()
    print("This runs after 3 seconds")
end)

-- task.defer: runs a function at the end of the current resumption cycle
-- Useful for deferring work without a delay
task.defer(function()
    print("This runs after the current thread and any task.spawn calls finish")
end)

-- task.cancel: cancels a thread created by task.spawn or task.delay
local thread = task.delay(10, function()
    print("This will never run")
end)
task.cancel(thread)

-- task.synchronize / task.desynchronize: for Parallel Luau
-- task.synchronize() -- switch to serial execution
-- task.desynchronize() -- switch to parallel execution
```

### RemoteEvents and RemoteFunctions

```luau
-- Server-client communication

-- SERVER SIDE
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")

local damageEvent = Instance.new("RemoteEvent")
damageEvent.Name = "DamageEvent"
damageEvent.Parent = ReplicatedStorage

-- Listen for client requests
damageEvent.OnServerEvent:Connect(function(player: Player, targetName: string, amount: number)
    -- ALWAYS validate client input on the server
    if typeof(targetName) ~= "string" then
        return
    end
    if typeof(amount) ~= "number" or amount < 0 or amount > 100 then
        return
    end

    local target = Players:FindFirstChild(targetName)
    if not target then
        return
    end

    -- Process validated request
    applyDamage(target, amount)
end)

-- Fire to a specific client
damageEvent:FireClient(somePlayer, "You took damage!", 25)

-- Fire to all clients
damageEvent:FireAllClients("Boss spawned!", bossPosition)

-- CLIENT SIDE
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local damageEvent = ReplicatedStorage:WaitForChild("DamageEvent")

-- Listen for server messages
damageEvent.OnClientEvent:Connect(function(message: string, data: any)
    print(message)
end)

-- Send request to server
damageEvent:FireServer("EnemyA", 50)
```

---

## Common Idioms

### Table Operations

```luau
-- table.insert: append to array
local queue = {}
table.insert(queue, "task1")
table.insert(queue, "task2")
-- queue = {"task1", "task2"}

-- table.insert at index: insert at position (shifts others right)
table.insert(queue, 1, "urgent")
-- queue = {"urgent", "task1", "task2"}

-- table.remove: remove by index (shifts others left), returns removed value
local removed = table.remove(queue, 1) --> "urgent"

-- table.remove without index removes last element
local last = table.remove(queue) --> "task2"

-- table.find: search for value in array (returns index or nil)
local fruits = { "apple", "banana", "cherry" }
local index = table.find(fruits, "banana") --> 2
local missing = table.find(fruits, "grape") --> nil

-- table.sort: in-place sort
local numbers = { 5, 3, 8, 1, 9 }
table.sort(numbers) -- ascending by default
-- numbers = {1, 3, 5, 8, 9}

-- Custom sort comparator
local players = {
    { name = "Alice", score = 150 },
    { name = "Bob", score = 200 },
    { name = "Charlie", score = 100 },
}
table.sort(players, function(a, b)
    return a.score > b.score -- descending by score
end)

-- table.concat: join array elements into string
local parts = { "Hello", "world", "!" }
print(table.concat(parts, " ")) --> "Hello world !"

-- table.freeze / table.isfrozen (Luau extension — immutable tables)
local CONFIG = table.freeze({
    MAX_PLAYERS = 50,
    ROUND_TIME = 300,
    MAP_SIZE = 500,
})
-- CONFIG.MAX_PLAYERS = 100 --> ERROR: attempt to modify a frozen table

-- table.clone (Luau extension — shallow copy)
local original = { 1, 2, 3, sub = { 4, 5 } }
local copy = table.clone(original)
copy[1] = 99
print(original[1]) --> 1 (not affected)
-- NOTE: sub-tables are still shared references (shallow copy)

-- table.move (copy elements between tables or within a table)
local src = { 10, 20, 30, 40, 50 }
local dst = {}
table.move(src, 2, 4, 1, dst) -- copy src[2..4] into dst starting at dst[1]
-- dst = {20, 30, 40}

-- table.clear (Luau extension — remove all keys, keep table reference)
local t = { 1, 2, 3 }
table.clear(t) -- t is now empty but same reference

-- Deep copy utility (not built-in — write your own)
local function deepCopy<T>(original: T): T
    if typeof(original) ~= "table" then
        return original
    end
    local copy = table.clone(original :: any)
    for key, value in copy do
        if typeof(value) == "table" then
            copy[key] = deepCopy(value)
        end
    end
    return copy :: T
end
```

### String Patterns

Luau uses **Lua patterns**, which are NOT regular expressions. They are simpler and more limited.

```luau
-- Character classes
-- %a  letters          %A  non-letters
-- %d  digits           %D  non-digits
-- %l  lowercase        %L  non-lowercase
-- %u  uppercase        %U  non-uppercase
-- %w  alphanumeric     %W  non-alphanumeric
-- %s  whitespace       %S  non-whitespace
-- %p  punctuation      %P  non-punctuation
-- .   any character
-- %%  literal %

-- Quantifiers
-- *   0 or more (greedy)
-- +   1 or more (greedy)
-- -   0 or more (lazy)
-- ?   0 or 1

-- string.match: extract matches
local year, month, day = string.match("2026-03-04", "(%d+)-(%d+)-(%d+)")
print(year, month, day) --> "2026" "03" "04"

-- string.gmatch: iterate over all matches
local text = "score=100, level=42, health=75"
for key, value in string.gmatch(text, "(%w+)=(%d+)") do
    print(key, value)
end

-- string.gsub: replace matches
local cleaned = string.gsub("Hello   World", "%s+", " ")
print(cleaned) --> "Hello World"

-- Escaping pattern characters: use % before special chars
-- Special chars: ( ) . % + - * ? [ ] ^ $
local escaped = string.gsub("file.txt", "%.", "_")
print(escaped) --> "file_txt"

-- Anchors
-- ^ matches start of string
-- $ matches end of string
local isEmail = string.match("user@example.com", "^%w+@%w+%.%w+$") ~= nil
```

### Instance Tree Traversal

```luau
-- FindFirstChild: returns first direct child with name (or nil)
local head = character:FindFirstChild("Head")
if head then
    print("Found head")
end

-- FindFirstChild with recursive flag
local sword = workspace:FindFirstChild("Sword", true) -- searches entire subtree

-- FindFirstChildOfClass: by ClassName
local humanoid = character:FindFirstChildOfClass("Humanoid")

-- FindFirstChildWhichIsA: by class hierarchy (includes inherited classes)
local basePart = model:FindFirstChildWhichIsA("BasePart")

-- WaitForChild: yields until child exists (with optional timeout)
local tool = player.Backpack:WaitForChild("Sword")
local toolOrNil = player.Backpack:WaitForChild("Sword", 5) -- 5 second timeout

-- GetChildren: returns array of direct children
local children = workspace:GetChildren()
for _, child in children do
    print(child.Name)
end

-- GetDescendants: returns array of ALL descendants (recursive)
local allParts: { BasePart } = {}
for _, descendant in workspace:GetDescendants() do
    if descendant:IsA("BasePart") then
        table.insert(allParts, descendant)
    end
end

-- Filtering with CollectionService (tag-based)
local CollectionService = game:GetService("CollectionService")
local enemies = CollectionService:GetTagged("Enemy")
for _, enemy in enemies do
    print(enemy.Name)
end

-- Listen for tagged instances
CollectionService:GetInstanceAddedSignal("Enemy"):Connect(function(instance)
    setupEnemy(instance)
end)

CollectionService:GetInstanceRemovedSignal("Enemy"):Connect(function(instance)
    cleanupEnemy(instance)
end)
```

### Math Helpers

```luau
-- Clamping values
local health = math.clamp(currentHealth, 0, MAX_HEALTH)

-- Linear interpolation
local function lerp(a: number, b: number, t: number): number
    return a + (b - a) * t
end

-- Mapping a value from one range to another
local function map(value: number, inMin: number, inMax: number, outMin: number, outMax: number): number
    return outMin + (outMax - outMin) * ((value - inMin) / (inMax - inMin))
end

-- Distance between two Vector3s
local distance = (posA - posB).Magnitude

-- Normalized direction
local direction = (target - origin).Unit

-- Rounding to decimal places
local function roundTo(value: number, places: number): number
    local factor = 10 ^ places
    return math.round(value * factor) / factor
end
print(roundTo(3.14159, 2)) --> 3.14
```

---
