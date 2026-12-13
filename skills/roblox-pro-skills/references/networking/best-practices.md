<!-- origin: legacy-lessons -->
# Networking: Best Practices

> Instance lifecycle management, networking best practices and anti-patterns.
> Verify against current docs before relying on details.

## Contents

- [Instance Management](#instance-management)
  - [Server Types](#server-types)
  - [Reserved Servers](#reserved-servers)
  - [Server Capacity](#server-capacity)
  - [Detecting Server Type](#detecting-server-type)
- [Best Practices](#best-practices)
  - [Handle Disconnects Gracefully](#handle-disconnects-gracefully)
  - [Auto-Save During Rounds](#auto-save-during-rounds)
  - [Validate Player Counts](#validate-player-counts)
  - [Anti-AFK System](#anti-afk-system)
  - [Handle Mid-Round Joins](#handle-mid-round-joins)
  - [BindToClose for Server Shutdowns](#bindtoclose-for-server-shutdowns)
- [Anti-Patterns](#anti-patterns)
  - [Not Handling Teleport Failures](#not-handling-teleport-failures)
  - [Losing Data During Server Hop](#losing-data-during-server-hop)
  - [Unbalanced Teams](#unbalanced-teams)
  - [No Reconnection / Rejoin Support](#no-reconnection-rejoin-support)
  - [Not Cleaning Up State on Player Leave](#not-cleaning-up-state-on-player-leave)
  - [Trusting Client for Match-Critical Logic](#trusting-client-for-match-critical-logic)
- [Quick Reference: Service Summary](#quick-reference-service-summary)

---

## Instance Management

### Server Types

| Type | Cost | Creation | Use Case |
|---|---|---|---|
| **Public Server** | Free | Automatic (Roblox fills them) | Default gameplay |
| **Reserved Server** | Free | `TeleportService:ReserveServer()` | Matchmaking, private matches, instanced dungeons |
| **Private Server (VIP)** | Paid (Robux, set by developer) | Player purchases via game page | Player-owned private spaces |

### Reserved Servers

Reserved servers are the backbone of custom matchmaking. They are created on demand, receive an access code, and only players with that code can join.

```luau
-- Create a reserved server
local accessCode = TeleportService:ReserveServer(placeId)

-- This code can be:
-- 1. Used immediately to teleport players
-- 2. Stored in a DataStore for later use (e.g., persistent worlds)
-- 3. Shared via MessagingService so other servers can direct players to it
```

### Server Capacity

```luau
local Players = game:GetService("Players")

-- Maximum players for this server (set in Game Settings)
print(Players.MaxPlayers) -- e.g., 50

-- Preferred player count (Roblox matchmaker target)
-- Set via Game Settings > Places > Max Players
-- For reserved servers, the limit is the place's MaxPlayers setting
```

### Detecting Server Type

```luau
-- On the destination server:
local privateServerId = game.PrivateServerId
local privateServerOwnerId = game.PrivateServerOwnerId

if privateServerId ~= "" and privateServerOwnerId == 0 then
    print("This is a Reserved Server (matchmaking)")
elseif privateServerId ~= "" and privateServerOwnerId ~= 0 then
    print(`This is a VIP/Private Server owned by UserId {privateServerOwnerId}`)
else
    print("This is a public server")
end
```

---

## Best Practices

### Handle Disconnects Gracefully

```luau
-- Save data BEFORE teleporting (data can be lost during server hops)
local function safeTeleport(player: Player, placeId: number, options: TeleportOptions?)
    -- Save all player data first
    local DataManager = require(script.Parent.Modules.DataManager)
    DataManager.savePlayerData(player)

    -- Small delay to ensure save completes
    task.wait(0.5)

    -- Then teleport
    pcall(function()
        TeleportService:TeleportAsync(placeId, { player }, options)
    end)
end
```

### Auto-Save During Rounds

```luau
-- Periodic auto-save to prevent data loss from crashes
local AUTO_SAVE_INTERVAL = 120 -- every 2 minutes

task.spawn(function()
    while true do
        task.wait(AUTO_SAVE_INTERVAL)
        for _, player in Players:GetPlayers() do
            task.spawn(function()
                pcall(function()
                    DataManager.savePlayerData(player)
                end)
            end)
        end
    end
end)
```

### Validate Player Counts

```luau
-- Before starting a round, verify enough players are still connected
local function validatePlayerCount(minimum: number): boolean
    local count = #Players:GetPlayers()
    if count < minimum then
        warn(`Not enough players to start: {count}/{minimum}`)
        return false
    end
    return true
end
```

### Anti-AFK System

```luau
-- ServerScriptService/AntiAfk.luau

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local AFK_TIMEOUT = 300 -- 5 minutes
local AFK_WARNING = 240 -- warn at 4 minutes

local AfkPingRemote = Instance.new("RemoteEvent")
AfkPingRemote.Name = "AfkPing"
AfkPingRemote.Parent = ReplicatedStorage

local AfkWarningRemote = Instance.new("RemoteEvent")
AfkWarningRemote.Name = "AfkWarning"
AfkWarningRemote.Parent = ReplicatedStorage

local lastActivity: { [Player]: number } = {}

-- Client pings on any input (mouse move, key press, touch)
AfkPingRemote.OnServerEvent:Connect(function(player: Player)
    lastActivity[player] = os.time()
end)

Players.PlayerAdded:Connect(function(player)
    lastActivity[player] = os.time()
end)

Players.PlayerRemoving:Connect(function(player)
    lastActivity[player] = nil
end)

-- Check loop
task.spawn(function()
    while true do
        task.wait(10)
        local now = os.time()
        for player, lastTime in lastActivity do
            if player.Parent ~= Players then continue end

            local idle = now - lastTime
            if idle >= AFK_TIMEOUT then
                player:Kick("You were kicked for being AFK.")
                lastActivity[player] = nil
            elseif idle >= AFK_WARNING then
                AfkWarningRemote:FireClient(player, AFK_TIMEOUT - idle)
            end
        end
    end
end)
```

**Client-side AFK ping:**

```luau
-- StarterPlayerScripts/AfkPing.client.luau

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local afkPing = ReplicatedStorage:WaitForChild("AfkPing")

local PING_THROTTLE = 10 -- only ping every 10 seconds max
local lastPing = 0

UserInputService.InputBegan:Connect(function()
    local now = os.clock()
    if now - lastPing >= PING_THROTTLE then
        lastPing = now
        afkPing:FireServer()
    end
end)
```

### Handle Mid-Round Joins

```luau
-- When a player joins during an active round, decide what to do:
Players.PlayerAdded:Connect(function(player)
    if currentState == "Playing" then
        -- Option A: Add them as a spectator
        player.Team = lobbyTeam
        -- Show spectator UI

        -- Option B: Add them to the round (if team-based, pick smaller team)
        -- player.Team = getSmallestTeam({ redTeam, blueTeam })
        -- player:LoadCharacterAsync()
        -- teleportToSpawn(player, getSpawnPoints(player.Team.Name))
        -- playerScores[player] = 0

    elseif currentState == "Intermission" then
        -- Normal join, they'll be included in the next round
        player.Team = lobbyTeam
        player:LoadCharacterAsync()
    end
end)
```

### BindToClose for Server Shutdowns

```luau
-- Ensure data saves even when Roblox shuts down the server
game:BindToClose(function()
    for _, player in Players:GetPlayers() do
        task.spawn(function()
            pcall(function()
                DataManager.savePlayerData(player)
            end)
        end)
    end

    -- Give DataStore calls time to complete
    task.wait(3)
end)
```

---

## Anti-Patterns

### Not Handling Teleport Failures

```luau
-- BAD: Fire and forget
TeleportService:TeleportAsync(placeId, { player })

-- GOOD: Wrap in pcall, retry on failure
local success, err = pcall(function()
    TeleportService:TeleportAsync(placeId, { player })
end)
if not success then
    warn(`Teleport failed: {err}`)
    -- Retry or notify player
end
```

### Losing Data During Server Hop

```luau
-- BAD: Teleport without saving
QueueRemote.OnServerEvent:Connect(function(player, action)
    if action == "join" then
        TeleportService:TeleportAsync(arenaPlaceId, { player })
    end
end)

-- GOOD: Save then teleport
QueueRemote.OnServerEvent:Connect(function(player, action)
    if action == "join" then
        DataManager.savePlayerData(player)
        task.wait(0.5)
        pcall(function()
            TeleportService:TeleportAsync(arenaPlaceId, { player })
        end)
    end
end)
```

### Unbalanced Teams

```luau
-- BAD: Random or first-come assignment
player.Team = if math.random() > 0.5 then redTeam else blueTeam

-- GOOD: Always assign to the smallest team
player.Team = getSmallestTeam({ redTeam, blueTeam })
```

### No Reconnection / Rejoin Support

If your game involves long sessions (RPGs, survival), consider allowing rejoins:

```luau
-- Store the reserved server access code in a DataStore keyed by UserId
-- When a player reconnects, check if they have an active session:

local function checkActiveSession(player: Player): string?
    local success, code = pcall(function()
        return sessionStore:GetAsync(`session_{player.UserId}`)
    end)
    if success and code then
        return code -- reserved server access code
    end
    return nil
end

Players.PlayerAdded:Connect(function(player)
    local activeCode = checkActiveSession(player)
    if activeCode then
        -- Offer to rejoin
        -- If accepted:
        local options = Instance.new("TeleportOptions")
        options.ReservedServerAccessCode = activeCode
        pcall(function()
            TeleportService:TeleportAsync(ARENA_PLACE_ID, { player }, options)
        end)
    end
end)
```

### Not Cleaning Up State on Player Leave

```luau
-- BAD: State tables grow forever
Players.PlayerRemoving:Connect(function(player)
    -- Nothing cleaned up
end)

-- GOOD: Remove player from all state tables
Players.PlayerRemoving:Connect(function(player)
    playerScores[player] = nil
    readyPlayers[player] = nil
    lastActivity[player] = nil

    local idx = table.find(roundParticipants, player)
    if idx then
        table.remove(roundParticipants, idx)
    end

    removeFromQueue(player)
end)
```

### Trusting Client for Match-Critical Logic

```luau
-- BAD: Client tells server the score
ScoreRemote.OnServerEvent:Connect(function(player, score)
    playerScores[player] = score -- Exploiter sends 999999
end)

-- GOOD: Server tracks all scoring
-- Only the server increments scores based on validated game events
-- (e.g., server detects a kill via Humanoid.Died and awards points)
```

---

## Quick Reference: Service Summary

| Service | Purpose | Key Methods/Events |
|---|---|---|
| **Players** | Player management | `PlayerAdded`, `PlayerRemoving`, `GetPlayers()`, `MaxPlayers` |
| **Teams** | Team assignment | `Team.AutoAssignable`, `Team:GetPlayers()`, `player.Team` |
| **TeleportService** | Cross-place movement | `TeleportAsync`, `ReserveServer`, `TeleportOptions` |
| **MessagingService** | Cross-server messaging | `PublishAsync`, `SubscribeAsync` |
| **DataStoreService** | Persistent data (ELO, sessions) | `GetAsync`, `SetAsync`, `UpdateAsync` |
