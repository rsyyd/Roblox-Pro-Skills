<!-- origin: legacy-lessons -->
# Networking: Messaging Matchmaking

> MessagingService cross-server messaging and matchmaking design.
> Verify against current docs before relying on details.

## Contents

- [MessagingService](#messagingservice)
  - [Basic Pub/Sub](#basic-pubsub)
  - [Rate Limits](#rate-limits)
  - [Use Case: Global Server List](#use-case-global-server-list)
  - [Use Case: Cross-Server Global Events](#use-case-cross-server-global-events)
- [Matchmaking](#matchmaking)
  - [Concepts](#concepts)
  - [ELO/MMR Tracking](#elommr-tracking)
  - [Queue System with Reserved Servers](#queue-system-with-reserved-servers)

---

## MessagingService

MessagingService provides cross-server publish/subscribe messaging. Messages sent from one server can be received by all other servers in the same experience.

### Basic Pub/Sub

```luau
local MessagingService = game:GetService("MessagingService")

local TOPIC = "GlobalAnnouncements"

-- Subscribe to a topic (do this once on server startup)
local success, subscription = pcall(function()
    return MessagingService:SubscribeAsync(TOPIC, function(message)
        -- message.Data contains the published data
        -- message.Sent is the Unix timestamp when it was published
        local data = message.Data
        print(`[Global] {data.text} (from server {data.serverId})`)

        -- Broadcast to all players on this server
        for _, player in game:GetService("Players"):GetPlayers() do
            -- Fire a remote to show announcement UI
        end
    end)
end)

if not success then
    warn(`Failed to subscribe to {TOPIC}: {subscription}`)
end

-- Publish a message (all subscribed servers receive it, including this one)
local function announce(text: string)
    local success, err = pcall(function()
        MessagingService:PublishAsync(TOPIC, {
            text = text,
            serverId = game.JobId,
            timestamp = os.time(),
        })
    end)

    if not success then
        warn(`Failed to publish to {TOPIC}: {err}`)
    end
end
```

### Rate Limits

MessagingService has strict rate limits. Exceeding them causes errors.

| Limit | Value |
|---|---|
| **PublishAsync** | 150 + 60 * numPlayers messages per minute |
| **SubscribeAsync** | 5 + 2 * numPlayers subscriptions per minute |
| **Message size** | 1 KB per message |
| **Messages received** | (150 + 60 * numPlayers) * numSubscriptions per minute |

For a server with 20 players: 150 + 60 * 20 = **1,350 publishes per minute**.

### Use Case: Global Server List

```luau
-- ServerScriptService/ServerList.luau

local MessagingService = game:GetService("MessagingService")
local Players = game:GetService("Players")
local HttpService = game:GetService("HttpService")

local HEARTBEAT_TOPIC = "ServerHeartbeat"
local HEARTBEAT_INTERVAL = 30 -- seconds

-- Subscribe to heartbeats from other servers
local serverList: { [string]: { playerCount: number, maxPlayers: number, lastSeen: number } } = {}

pcall(function()
    MessagingService:SubscribeAsync(HEARTBEAT_TOPIC, function(message)
        local data = message.Data
        serverList[data.jobId] = {
            playerCount = data.playerCount,
            maxPlayers = data.maxPlayers,
            lastSeen = os.time(),
        }
    end)
end)

-- Broadcast this server's info periodically
task.spawn(function()
    while true do
        pcall(function()
            MessagingService:PublishAsync(HEARTBEAT_TOPIC, {
                jobId = game.JobId,
                playerCount = #Players:GetPlayers(),
                maxPlayers = Players.MaxPlayers,
            })
        end)
        task.wait(HEARTBEAT_INTERVAL)
    end
end)

-- Prune stale servers
task.spawn(function()
    while true do
        task.wait(60)
        local now = os.time()
        for jobId, info in serverList do
            if now - info.lastSeen > 90 then
                serverList[jobId] = nil
            end
        end
    end
end)
```

### Use Case: Cross-Server Global Events

```luau
-- Trigger a global event (e.g., double XP, boss spawn, holiday event)
local EVENTS_TOPIC = "GlobalEvents"

-- Publisher (admin server or admin command)
local function triggerGlobalEvent(eventName: string, duration: number)
    pcall(function()
        MessagingService:PublishAsync(EVENTS_TOPIC, {
            event = eventName,
            startTime = os.time(),
            duration = duration,
        })
    end)
end

-- Subscriber (every server)
pcall(function()
    MessagingService:SubscribeAsync(EVENTS_TOPIC, function(message)
        local data = message.Data
        if data.event == "DoubleXP" then
            -- Set a global multiplier
            _G.XPMultiplier = 2
            task.delay(data.duration, function()
                _G.XPMultiplier = 1
            end)
        end
    end)
end)
```

---

## Matchmaking

Roblox does not provide a built-in matchmaking service. You must build one using DataStores, TeleportService, and optionally MessagingService.

### Concepts

- **Skill-Based Matching:** Track player skill (ELO, MMR, rank) in a DataStore. Match players with similar ratings.
- **Queue System:** Players join a queue. When enough players are queued, create a reserved server and teleport them.
- **Party Queuing:** Groups of friends queue together as a unit.

### ELO/MMR Tracking

```luau
-- ServerScriptService/Modules/EloSystem.luau

local DataStoreService = game:GetService("DataStoreService")
local eloStore = DataStoreService:GetDataStore("PlayerElo")

local EloSystem = {}

local DEFAULT_ELO = 1000
local K_FACTOR = 32

function EloSystem.getElo(userId: number): number
    local success, elo = pcall(function()
        return eloStore:GetAsync(`elo_{userId}`)
    end)
    return if success and elo then elo else DEFAULT_ELO
end

function EloSystem.saveElo(userId: number, elo: number)
    pcall(function()
        eloStore:SetAsync(`elo_{userId}`, math.floor(elo))
    end)
end

function EloSystem.calculateNewElo(winnerElo: number, loserElo: number): (number, number)
    local expectedWinner = 1 / (1 + 10 ^ ((loserElo - winnerElo) / 400))
    local expectedLoser = 1 - expectedWinner

    local newWinnerElo = winnerElo + K_FACTOR * (1 - expectedWinner)
    local newLoserElo = loserElo + K_FACTOR * (0 - expectedLoser)

    return math.floor(newWinnerElo), math.max(0, math.floor(newLoserElo))
end

return EloSystem
```

### Queue System with Reserved Servers

```luau
-- ServerScriptService/MatchmakingQueue.luau

local TeleportService = game:GetService("TeleportService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local EloSystem = require(script.Parent.Modules.EloSystem)

local ARENA_PLACE_ID = 123456789
local MATCH_SIZE = 2 -- 1v1
local ELO_RANGE = 200 -- max ELO difference for matching
local ELO_RANGE_EXPAND_INTERVAL = 15 -- expand range every 15 seconds
local ELO_RANGE_EXPAND_AMOUNT = 50

-- Remotes
local QueueRemote = Instance.new("RemoteEvent")
QueueRemote.Name = "QueueRemote"
QueueRemote.Parent = ReplicatedStorage

local QueueStatusRemote = Instance.new("RemoteEvent")
QueueStatusRemote.Name = "QueueStatus"
QueueStatusRemote.Parent = ReplicatedStorage

-- Queue state
type QueueEntry = {
    player: Player,
    elo: number,
    joinedAt: number,
}

local queue: { QueueEntry } = {}

local function removeFromQueue(player: Player)
    for i = #queue, 1, -1 do
        if queue[i].player == player then
            table.remove(queue, i)
            return
        end
    end
end

local function isInQueue(player: Player): boolean
    for _, entry in queue do
        if entry.player == player then
            return true
        end
    end
    return false
end

local function findMatch(entry: QueueEntry): QueueEntry?
    local now = os.time()
    local waitTime = now - entry.joinedAt
    local expandedRange = ELO_RANGE + math.floor(waitTime / ELO_RANGE_EXPAND_INTERVAL) * ELO_RANGE_EXPAND_AMOUNT

    for _, other in queue do
        if other.player == entry.player then continue end
        if math.abs(entry.elo - other.elo) <= expandedRange then
            return other
        end
    end
    return nil
end

local function createMatch(players: { Player })
    -- Reserve a server
    local success, accessCode = pcall(function()
        return TeleportService:ReserveServer(ARENA_PLACE_ID)
    end)

    if not success then
        warn(`Failed to reserve server: {accessCode}`)
        for _, player in players do
            QueueStatusRemote:FireClient(player, "Error", "Failed to create match. Please try again.")
        end
        return
    end

    -- Build match data
    local matchData = {
        matchId = game:GetService("HttpService"):GenerateGUID(false),
        players = {},
    }
    for _, player in players do
        table.insert(matchData.players, { userId = player.UserId, name = player.Name })
    end

    -- Teleport
    local teleportOptions = Instance.new("TeleportOptions")
    teleportOptions.ReservedServerAccessCode = accessCode
    teleportOptions:SetTeleportData(matchData)

    for _, player in players do
        QueueStatusRemote:FireClient(player, "MatchFound", "Teleporting to arena...")
    end

    local teleportSuccess, err = pcall(function()
        TeleportService:TeleportAsync(ARENA_PLACE_ID, players, teleportOptions)
    end)

    if not teleportSuccess then
        warn(`Match teleport failed: {err}`)
    end
end

-- Queue processing loop
task.spawn(function()
    while true do
        task.wait(1)

        -- Clean disconnected players
        for i = #queue, 1, -1 do
            if queue[i].player.Parent ~= Players then
                table.remove(queue, i)
            end
        end

        -- Attempt to find matches
        local matched: { [Player]: boolean } = {}

        for _, entry in queue do
            if matched[entry.player] then continue end

            local opponent = findMatch(entry)
            if opponent and not matched[opponent.player] then
                matched[entry.player] = true
                matched[opponent.player] = true

                -- Remove both from queue and create match
                removeFromQueue(entry.player)
                removeFromQueue(opponent.player)
                task.spawn(createMatch, { entry.player, opponent.player })
            end
        end
    end
end)

-- Handle queue join/leave
QueueRemote.OnServerEvent:Connect(function(player: Player, action: string)
    if action == "join" then
        if isInQueue(player) then return end

        local elo = EloSystem.getElo(player.UserId)
        table.insert(queue, {
            player = player,
            elo = elo,
            joinedAt = os.time(),
        })
        QueueStatusRemote:FireClient(player, "Queued", `Searching... (ELO: {elo})`)

    elseif action == "leave" then
        removeFromQueue(player)
        QueueStatusRemote:FireClient(player, "Left", "Removed from queue.")
    end
end)

-- Auto-remove on disconnect
Players.PlayerRemoving:Connect(function(player)
    removeFromQueue(player)
end)
```

---
