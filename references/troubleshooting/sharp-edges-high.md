<!-- origin: legacy-lessons -->
# Troubleshooting: Sharp Edges High

> High-severity footguns: leaks, remote flooding, shutdown timeouts.
> Verify against current docs before relying on details.

> **Currency note:** this file came in from the older lesson library and has not been re-verified against the 2026 API. Treat engine facts as leads to confirm in the Creator docs; the patterns and failure modes are the durable part.

## Contents

- [SE-4 | High | Memory Leaks from Undisconnected Events](#se-4-high-memory-leaks-from-undisconnected-events)
  - [Description](#description)
  - [Symptoms](#symptoms)
  - [Solution](#solution)
  - [Code Example](#code-example)
- [SE-5 | High | RemoteEvent Flooding](#se-5-high-remoteevent-flooding)
  - [Description](#description)
  - [Symptoms](#symptoms)
  - [Solution](#solution)
  - [Code Example](#code-example)
- [SE-6 | High | BindToClose Timeout](#se-6-high-bindtoclose-timeout)
  - [Description](#description)
  - [Symptoms](#symptoms)
  - [Solution](#solution)
  - [Code Example](#code-example)

---

## SE-4 | High | Memory Leaks from Undisconnected Events

### Description

Every call to `:Connect()` on a Roblox event returns an `RBXScriptConnection`. If you do not
store and eventually `:Disconnect()` these connections, they persist for the lifetime of the
script — even if the object the event belongs to is destroyed. In long-running server scripts,
this means connections accumulate over hours, consuming memory and executing stale callbacks
on objects that should be garbage collected.

This is especially dangerous in per-player systems: if you connect events when a player joins
but never disconnect them when the player leaves, memory grows linearly with every player who
has ever been in the server.

### Symptoms

- Server memory usage climbs steadily over time (visible in Developer Console).
- Server FPS degrades after running for several hours.
- Callbacks fire for players who left the game.
- Eventual server crash from out-of-memory.

### Solution

Store every connection and disconnect it during cleanup. Use a **Maid** or **Trove** (Janitor)
pattern to group connections and clean them all at once. For per-player systems, create one
Maid per player and clean it on `PlayerRemoving`.

### Code Example

```luau
-- Shared/Trove.luau (simplified cleanup utility)

local Trove = {}
Trove.__index = Trove

function Trove.new()
    return setmetatable({
        _objects = {},
    }, Trove)
end

-- Add a connection, instance, or cleanup function
function Trove:Add(object: any): any
    table.insert(self._objects, object)
    return object
end

-- Shorthand: connect an event and track the connection
function Trove:Connect(signal: RBXScriptSignal, callback: (...any) -> ()): RBXScriptConnection
    local connection = signal:Connect(callback)
    table.insert(self._objects, connection)
    return connection
end

-- Destroy everything tracked by this Trove
function Trove:Clean()
    for _, object in self._objects do
        if typeof(object) == "RBXScriptConnection" then
            object:Disconnect()
        elseif typeof(object) == "Instance" then
            object:Destroy()
        elseif typeof(object) == "function" then
            object()
        end
    end
    table.clear(self._objects)
end

return Trove
```

```luau
-- ServerScriptService/PlayerSetup.luau
-- Demonstrates per-player cleanup to prevent memory leaks

local Players = game:GetService("Players")
local Trove = require(game.ReplicatedStorage.Shared.Trove)

local playerTroves: { [Player]: typeof(Trove.new()) } = {}

local function onPlayerAdded(player: Player)
    local trove = Trove.new()
    playerTroves[player] = trove

    -- All connections go through the trove
    trove:Connect(player.CharacterAdded, function(character)
        local humanoid = character:WaitForChild("Humanoid")

        -- This connection is ALSO tracked — cleaned when the trove cleans
        trove:Connect(humanoid.Died, function()
            print(player.Name, "died — respawning in 3 seconds")
            task.wait(3)
            player:LoadCharacterAsync()
        end)
    end)

    -- Track created instances too
    local billboard = trove:Add(Instance.new("BillboardGui"))
    billboard.Name = "PlayerLabel"
    billboard.Parent = player.Character and player.Character:FindFirstChild("Head")
end

local function onPlayerRemoving(player: Player)
    local trove = playerTroves[player]
    if trove then
        trove:Clean() -- Disconnects ALL connections, destroys ALL instances
        playerTroves[player] = nil
    end
end

Players.PlayerAdded:Connect(onPlayerAdded)
Players.PlayerRemoving:Connect(onPlayerRemoving)
```

---

## SE-5 | High | RemoteEvent Flooding

### Description

RemoteEvents and RemoteFunctions have no built-in rate limiting. An exploiter can fire a
RemoteEvent thousands of times per second. If your server handler does any nontrivial work
(DataStore calls, instance creation, raycasting), this floods the server and causes lag for
every player. In extreme cases, it crashes the server entirely.

### Symptoms

- Sudden server lag spikes that correlate with a specific player being in the server.
- Server crash logs showing thousands of remote calls per frame.
- Exploiters triggering actions (attacks, item pickups) faster than humanly possible.
- DataStore throttling from excessive save/load calls triggered by remote spam.

### Solution

Implement a per-player, per-remote rate limiter on the server. Drop requests that exceed
the limit. Optionally kick repeat offenders.

### Code Example

```luau
-- ServerScriptService/RateLimiter.luau

local RateLimiter = {}
RateLimiter.__index = RateLimiter

export type Config = {
    maxRequests: number,  -- Max requests allowed in the window
    windowSeconds: number, -- Time window in seconds
    kickAfter: number?,    -- Kick player after this many violations (nil = never)
}

function RateLimiter.new(config: Config)
    return setmetatable({
        _config = config,
        _playerData = {} :: { [Player]: { count: number, windowStart: number, violations: number } },
    }, RateLimiter)
end

function RateLimiter:check(player: Player): boolean
    local now = os.clock()
    local data = self._playerData[player]

    if not data then
        data = { count = 0, windowStart = now, violations = 0 }
        self._playerData[player] = data
    end

    -- Reset window if expired
    if now - data.windowStart >= self._config.windowSeconds then
        data.count = 0
        data.windowStart = now
    end

    data.count += 1

    if data.count > self._config.maxRequests then
        data.violations += 1

        if self._config.kickAfter and data.violations >= self._config.kickAfter then
            player:Kick("Rate limit exceeded.")
        end

        return false -- Request denied
    end

    return true -- Request allowed
end

function RateLimiter:removePlayer(player: Player)
    self._playerData[player] = nil
end

return RateLimiter
```

```luau
-- ServerScriptService/CombatRemotes.luau

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local RateLimiter = require(script.Parent.RateLimiter)

local AttackRemote = ReplicatedStorage.Remotes.Attack :: RemoteEvent

-- Allow 10 attack requests per second; kick after 5 violations
local attackLimiter = RateLimiter.new({
    maxRequests = 10,
    windowSeconds = 1,
    kickAfter = 5,
})

AttackRemote.OnServerEvent:Connect(function(player: Player, targetId: number)
    if not attackLimiter:check(player) then
        return -- Silently drop the request
    end

    -- Validate and process the attack (server-authoritative)
    -- ...
end)

Players.PlayerRemoving:Connect(function(player)
    attackLimiter:removePlayer(player)
end)
```

---

## SE-6 | High | BindToClose Timeout

### Description

`game:BindToClose()` gives you **at most 30 seconds** to run cleanup code before Roblox
forcefully shuts down the server. If you save player data sequentially (one player at a time),
and each save takes 1-2 seconds due to DataStore latency, you can only save 15-30 players
before the timeout. In a 50-player server, the rest lose their data.

### Symptoms

- Data loss specifically during server shutdowns (updates, Roblox maintenance).
- No data loss during normal play, only when the server closes.
- Players who were "last" in the save queue lose data more often.
- Studio testing works fine (only 1 player to save).

### Solution

Save all players **in parallel** using `task.spawn`. Do not yield between player saves.
Collect all save threads and wait for them to complete (or hit the 30-second deadline).

### Code Example

```luau
-- ServerScriptService/ShutdownHandler.luau

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local PlayerDataService = require(script.Parent.PlayerDataService)

local IS_STUDIO = RunService:IsStudio()

game:BindToClose(function()
    -- In Studio, BindToClose fires on stop — skip if no real players
    if IS_STUDIO then
        task.wait(1)
        return
    end

    local savingPlayers = Players:GetPlayers()
    if #savingPlayers == 0 then
        return
    end

    -- Save ALL players in parallel
    local completed = 0
    local total = #savingPlayers

    for _, player in savingPlayers do
        task.spawn(function()
            -- ProfileService:Release() handles save + session unlock
            local profile = PlayerDataService.getProfile(player)
            if profile then
                profile:Release()
            end
            completed += 1
        end)
    end

    -- Wait until all saves complete OR we approach the 30s deadline
    local deadline = os.clock() + 27 -- Leave 3s buffer
    while completed < total and os.clock() < deadline do
        task.wait(0.1)
    end

    if completed < total then
        warn(
            string.format(
                "[Shutdown] Saved %d/%d players before timeout!",
                completed,
                total
            )
        )
    else
        print(string.format("[Shutdown] All %d players saved successfully.", total))
    end
end)
```

---
