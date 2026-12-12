<!-- origin: legacy-lessons -->
# Networking: Teleport

> TeleportService, reserved servers, and safe teleport flows.
> Verify against current docs before relying on details.

## TeleportService

TeleportService handles moving players between places (separate experiences within a universe) or between servers of the same place.

### Multi-Place Architecture

A typical multi-place setup:

```text
Universe (Experience)
  |-- Hub/Lobby Place (start place)
  |-- Arena Place
  |-- Minigame Place A
  |-- Minigame Place B
```

Each place has its own PlaceId. Players start at the start place and are teleported to sub-places.

### TeleportAsync

```luau
local TeleportService = game:GetService("TeleportService")
local Players = game:GetService("Players")

local ARENA_PLACE_ID = 123456789 -- Replace with your actual PlaceId

-- Teleport a single player
local function teleportPlayer(player: Player)
    local success, result = pcall(function()
        return TeleportService:TeleportAsync(ARENA_PLACE_ID, { player })
    end)

    if not success then
        warn(`Teleport failed for {player.Name}: {result}`)
    end
end

-- Teleport a group of players together (they land on the same server)
local function teleportGroup(players: { Player })
    local success, result = pcall(function()
        return TeleportService:TeleportAsync(ARENA_PLACE_ID, players)
    end)

    if not success then
        warn(`Group teleport failed: {result}`)
    end
end
```

### TeleportOptions and Data Passing

`TeleportOptions` lets you configure the teleport and pass data between places.

```luau
local function teleportWithData(players: { Player }, matchData: { [string]: any })
    local teleportOptions = Instance.new("TeleportOptions")

    -- Pass data that all players in this teleport can read on arrival
    teleportOptions:SetTeleportData({
        matchId = matchData.matchId,
        gameMode = matchData.gameMode,
        teams = matchData.teams,
    })

    -- Optionally target a reserved server
    if matchData.reservedCode then
        teleportOptions.ReservedServerAccessCode = matchData.reservedCode
    end

    local success, result = pcall(function()
        return TeleportService:TeleportAsync(ARENA_PLACE_ID, players, teleportOptions)
    end)

    if not success then
        warn(`Teleport with data failed: {result}`)
    end
end
```

### Reading Teleport Data on Arrival

```luau
-- In the destination place's server script
local TeleportService = game:GetService("TeleportService")
local Players = game:GetService("Players")

Players.PlayerAdded:Connect(function(player: Player)
    local joinData = player:GetJoinData()
    local teleportData = joinData.TeleportData

    if teleportData then
        print(`Player {player.Name} arrived with match ID: {teleportData.matchId}`)
        print(`Game mode: {teleportData.gameMode}`)
        -- Use this data to set up the match
    end
end)
```

### ReservedServer for Private Matches

Reserved servers are free, programmatically-created private servers. They are essential for matchmaking.

```luau
local TeleportService = game:GetService("TeleportService")

local ARENA_PLACE_ID = 123456789

-- Step 1: Reserve a server (returns an access code)
local success, accessCode = pcall(function()
    return TeleportService:ReserveServer(ARENA_PLACE_ID)
end)

if not success then
    warn(`Failed to reserve server: {accessCode}`)
    return
end

-- Step 2: Teleport players to the reserved server
local teleportOptions = Instance.new("TeleportOptions")
teleportOptions.ReservedServerAccessCode = accessCode
teleportOptions:SetTeleportData({
    matchId = "MATCH_001",
    gameMode = "Deathmatch",
})

local success2, err = pcall(function()
    TeleportService:TeleportAsync(ARENA_PLACE_ID, playersToTeleport, teleportOptions)
end)

if not success2 then
    warn(`Teleport to reserved server failed: {err}`)
end
```

### Teleport Error Handling

Teleports can fail for many reasons (rate limits, player in another teleport, server full). Always handle failures.

```luau
local TeleportService = game:GetService("TeleportService")

-- Listen for teleport failures (fires on the client)
-- Server-side retry pattern:
local MAX_RETRIES = 3
local RETRY_DELAY = 2

local function teleportWithRetry(placeId: number, players: { Player }, options: TeleportOptions?)
    for attempt = 1, MAX_RETRIES do
        local success, result = pcall(function()
            return TeleportService:TeleportAsync(placeId, players, options)
        end)

        if success then
            return true
        end

        warn(`Teleport attempt {attempt}/{MAX_RETRIES} failed: {result}`)

        if attempt < MAX_RETRIES then
            task.wait(RETRY_DELAY)

            -- Remove disconnected players before retry
            local validPlayers = {}
            for _, player in players do
                if player.Parent then
                    table.insert(validPlayers, player)
                end
            end
            players = validPlayers

            if #players == 0 then
                return false
            end
        end
    end

    warn("All teleport retries exhausted")
    return false
end
```

### TeleportInitFailed (Client-Side)

```luau
-- StarterPlayerScripts/TeleportHandler.client.luau

local TeleportService = game:GetService("TeleportService")

TeleportService.TeleportInitFailed:Connect(function(player, teleportResult, errorMessage)
    warn(`Teleport failed: {teleportResult} - {errorMessage}`)
    -- Show error UI to the player
end)
```

---
