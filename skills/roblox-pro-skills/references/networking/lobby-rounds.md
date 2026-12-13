<!-- origin: legacy-lessons -->
# Networking: Lobby Rounds

> Lobby state machine and round-based game loops.
> Verify against current docs before relying on details.

## Contents

- [Lobby System](#lobby-system)
  - [Server-Side Lobby Manager](#server-side-lobby-manager)
  - [Client-Side Ready-Up GUI](#client-side-ready-up-gui)
- [Round-Based Games](#round-based-games)
  - [Round Lifecycle State Machine](#round-lifecycle-state-machine)
  - [Complete Round Manager Implementation](#complete-round-manager-implementation)
  - [Client-Side Round HUD](#client-side-round-hud)

---

## Lobby System

A lobby holds players in a waiting area until enough are ready to start a round. This implementation tracks ready states, shows a ready-up GUI, enforces a minimum player threshold, and auto-starts after a timeout.

### Server-Side Lobby Manager

```luau
-- ServerScriptService/LobbyManager.luau

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local LobbyRemotes = Instance.new("Folder")
LobbyRemotes.Name = "LobbyRemotes"
LobbyRemotes.Parent = ReplicatedStorage

local ReadyUpEvent = Instance.new("RemoteEvent")
ReadyUpEvent.Name = "ReadyUp"
ReadyUpEvent.Parent = LobbyRemotes

local LobbyStatusEvent = Instance.new("RemoteEvent")
LobbyStatusEvent.Name = "LobbyStatus"
LobbyStatusEvent.Parent = LobbyRemotes

-- Configuration
local MIN_PLAYERS = 2
local MAX_WAIT_TIME = 60 -- seconds to auto-start after minimum reached
local COUNTDOWN_DURATION = 10 -- final countdown before round starts

-- State
local readyPlayers: { [Player]: boolean } = {}
local lobbyActive = true
local countdownRunning = false

local function getReadyCount(): number
    local count = 0
    for player, isReady in readyPlayers do
        -- Verify the player is still connected
        if isReady and player.Parent == Players then
            count += 1
        end
    end
    return count
end

local function getTotalPlayers(): number
    return #Players:GetPlayers()
end

local function broadcastStatus(message: string, countdown: number?)
    for _, player in Players:GetPlayers() do
        LobbyStatusEvent:FireClient(player, message, countdown, getReadyCount(), getTotalPlayers())
    end
end

local function shouldStart(): boolean
    return getTotalPlayers() >= MIN_PLAYERS and getReadyCount() >= MIN_PLAYERS
end

local function startCountdown()
    if countdownRunning then return end
    countdownRunning = true

    for i = COUNTDOWN_DURATION, 1, -1 do
        if not lobbyActive then
            countdownRunning = false
            return
        end

        -- Recheck player count (someone may have left)
        if getTotalPlayers() < MIN_PLAYERS then
            broadcastStatus("Not enough players. Waiting...", nil)
            countdownRunning = false
            return
        end

        broadcastStatus(`Round starting in {i}...`, i)
        task.wait(1)
    end

    countdownRunning = false
    lobbyActive = false
    broadcastStatus("Round starting!", 0)

    -- Signal to round manager (see Section 5)
    local RoundManager = require(script.Parent:WaitForChild("RoundManager"))
    RoundManager.startRound()
end

-- Handle ready-up toggle
ReadyUpEvent.OnServerEvent:Connect(function(player: Player)
    if not lobbyActive then return end

    readyPlayers[player] = not readyPlayers[player]
    broadcastStatus(
        if readyPlayers[player] then `{player.Name} is ready!` else `{player.Name} unreadied.`,
        nil
    )

    if shouldStart() and not countdownRunning then
        task.spawn(startCountdown)
    end
end)

-- Clean up when players leave
Players.PlayerRemoving:Connect(function(player: Player)
    readyPlayers[player] = nil

    if lobbyActive then
        broadcastStatus(`{player.Name} left the lobby.`, nil)
    end
end)

-- Auto-start timer: once minimum players are present, start a background timer
task.spawn(function()
    local waitElapsed = 0
    while lobbyActive do
        task.wait(1)
        if getTotalPlayers() >= MIN_PLAYERS then
            waitElapsed += 1
            if waitElapsed >= MAX_WAIT_TIME and not countdownRunning then
                -- Force all present players to ready
                for _, player in Players:GetPlayers() do
                    readyPlayers[player] = true
                end
                task.spawn(startCountdown)
            end
        else
            waitElapsed = 0
        end
    end
end)

-- Public API for reset
local LobbyManager = {}

function LobbyManager.reset()
    readyPlayers = {}
    lobbyActive = true
    countdownRunning = false
    broadcastStatus("Lobby open. Ready up!", nil)
end

return LobbyManager
```

### Client-Side Ready-Up GUI

```luau
-- StarterPlayerScripts/LobbyGui.client.luau

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")
local lobbyRemotes = ReplicatedStorage:WaitForChild("LobbyRemotes")
local readyUpEvent = lobbyRemotes:WaitForChild("ReadyUp")
local lobbyStatusEvent = lobbyRemotes:WaitForChild("LobbyStatus")

-- Build GUI
local screenGui = Instance.new("ScreenGui")
screenGui.Name = "LobbyGui"
screenGui.ResetOnSpawn = false
screenGui.Parent = playerGui

local frame = Instance.new("Frame")
frame.Size = UDim2.fromScale(0.3, 0.15)
frame.Position = UDim2.fromScale(0.35, 0.8)
frame.BackgroundColor3 = Color3.fromRGB(30, 30, 30)
frame.BackgroundTransparency = 0.3
frame.Parent = screenGui

local uiCorner = Instance.new("UICorner")
uiCorner.CornerRadius = UDim.new(0, 12)
uiCorner.Parent = frame

local statusLabel = Instance.new("TextLabel")
statusLabel.Size = UDim2.fromScale(1, 0.5)
statusLabel.BackgroundTransparency = 1
statusLabel.TextColor3 = Color3.new(1, 1, 1)
statusLabel.TextScaled = true
statusLabel.Text = "Waiting for players..."
statusLabel.Parent = frame

local readyButton = Instance.new("TextButton")
readyButton.Size = UDim2.fromScale(0.6, 0.4)
readyButton.Position = UDim2.fromScale(0.2, 0.55)
readyButton.BackgroundColor3 = Color3.fromRGB(0, 170, 0)
readyButton.TextColor3 = Color3.new(1, 1, 1)
readyButton.TextScaled = true
readyButton.Text = "Ready Up"
readyButton.Parent = frame

local readyCorner = Instance.new("UICorner")
readyCorner.CornerRadius = UDim.new(0, 8)
readyCorner.Parent = readyButton

local isReady = false

readyButton.Activated:Connect(function()
    isReady = not isReady
    readyButton.Text = if isReady then "Unready" else "Ready Up"
    readyButton.BackgroundColor3 = if isReady
        then Color3.fromRGB(170, 0, 0)
        else Color3.fromRGB(0, 170, 0)
    readyUpEvent:FireServer()
end)

lobbyStatusEvent.OnClientEvent:Connect(function(message: string, countdown: number?, readyCount: number, totalCount: number)
    statusLabel.Text = `{message}\nReady: {readyCount}/{totalCount}`

    if countdown and countdown == 0 then
        screenGui.Enabled = false
    end
end)
```

---

## Round-Based Games

### Round Lifecycle State Machine

A production round system follows a clear state machine:

```text
Intermission --> Countdown --> Playing --> Results --> Intermission
```

Each state has entry/exit logic, and the system must handle players joining and leaving at any point.

### Complete Round Manager Implementation

```luau
-- ServerScriptService/RoundManager.luau

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Teams = game:GetService("Teams")

-- Remotes
local RoundRemotes = Instance.new("Folder")
RoundRemotes.Name = "RoundRemotes"
RoundRemotes.Parent = ReplicatedStorage

local RoundStateEvent = Instance.new("RemoteEvent")
RoundStateEvent.Name = "RoundState"
RoundStateEvent.Parent = RoundRemotes

local ScoreUpdateEvent = Instance.new("RemoteEvent")
ScoreUpdateEvent.Name = "ScoreUpdate"
ScoreUpdateEvent.Parent = RoundRemotes

-- Configuration
local INTERMISSION_TIME = 15
local COUNTDOWN_TIME = 5
local ROUND_TIME = 120 -- 2 minutes per round
local RESULTS_TIME = 10
local SCORE_TO_WIN = 10

-- Map pool (models stored in ServerStorage/Maps/)
local MAP_NAMES = { "Desert", "Forest", "City" }

-- State
export type RoundState = "Intermission" | "Countdown" | "Playing" | "Results"

local currentState: RoundState = "Intermission"
local currentMap: Model? = nil
local currentMapName: string = ""
local roundNumber = 0
local mapRotationIndex = 0
local playerScores: { [Player]: number } = {}
local roundParticipants: { Player } = {}

-- Teams (assumed created elsewhere or created here)
local redTeam = Teams:FindFirstChild("Red")
local blueTeam = Teams:FindFirstChild("Blue")
local lobbyTeam = Teams:FindFirstChild("Lobby")

local RoundManager = {}

-- Utility: broadcast state to all clients
local function broadcastState(state: RoundState, data: { [string]: any }?)
    for _, player in Players:GetPlayers() do
        RoundStateEvent:FireClient(player, state, data or {})
    end
end

-- Utility: broadcast scores
local function broadcastScores()
    local scores = {}
    for player, score in playerScores do
        if player.Parent == Players then
            scores[player.Name] = score
        end
    end
    for _, player in Players:GetPlayers() do
        ScoreUpdateEvent:FireClient(player, scores)
    end
end

-- Map Selection: sequential rotation (can be changed to random)
local function selectNextMap(): string
    mapRotationIndex = (mapRotationIndex % #MAP_NAMES) + 1
    return MAP_NAMES[mapRotationIndex]
end

-- Load map into workspace
local function loadMap(mapName: string): Model?
    local mapsFolder = ServerStorage:FindFirstChild("Maps")
    if not mapsFolder then
        warn("Maps folder not found in ServerStorage")
        return nil
    end

    local mapTemplate = mapsFolder:FindFirstChild(mapName)
    if not mapTemplate then
        warn(`Map "{mapName}" not found`)
        return nil
    end

    local mapClone = mapTemplate:Clone()
    mapClone.Name = "ActiveMap"
    mapClone.Parent = workspace
    return mapClone
end

-- Remove current map
local function unloadMap()
    if currentMap then
        currentMap:Destroy()
        currentMap = nil
    end
end

-- Get spawn points from the active map
local function getSpawnPoints(teamName: string): { BasePart }
    if not currentMap then return {} end

    local spawns = {}
    local spawnFolder = currentMap:FindFirstChild(teamName .. "Spawns")
    if spawnFolder then
        for _, spawn in spawnFolder:GetChildren() do
            if spawn:IsA("BasePart") then
                table.insert(spawns, spawn)
            end
        end
    end
    return spawns
end

-- Teleport player to a spawn point
local function teleportToSpawn(player: Player, spawnPoints: { BasePart })
    if #spawnPoints == 0 then return end
    if not player.Character then return end

    local rootPart = player.Character:FindFirstChild("HumanoidRootPart")
    if not rootPart then return end

    local spawn = spawnPoints[math.random(1, #spawnPoints)]
    rootPart.CFrame = spawn.CFrame + Vector3.new(0, 5, 0)
end

-- Teleport player back to lobby
local function teleportToLobby(player: Player)
    local lobbySpawn = workspace:FindFirstChild("LobbySpawn")
    if not lobbySpawn or not player.Character then return end

    local rootPart = player.Character:FindFirstChild("HumanoidRootPart")
    if rootPart then
        rootPart.CFrame = lobbySpawn.CFrame + Vector3.new(0, 5, 0)
    end
end

-- Assign players to balanced teams
local function assignTeams()
    local players = Players:GetPlayers()
    roundParticipants = {}

    -- Shuffle for fairness
    for i = #players, 2, -1 do
        local j = math.random(1, i)
        players[i], players[j] = players[j], players[i]
    end

    for i, player in players do
        if i % 2 == 1 then
            player.Team = redTeam
        else
            player.Team = blueTeam
        end
        playerScores[player] = 0
        table.insert(roundParticipants, player)
    end
end

-- Register a kill/score
function RoundManager.addScore(player: Player, points: number)
    if currentState ~= "Playing" then return end
    if not playerScores[player] then return end

    playerScores[player] += points
    broadcastScores()
end

-- Determine winner
local function determineWinner(): (string, Player?)
    local topPlayer: Player? = nil
    local topScore = 0

    -- Individual scores
    for player, score in playerScores do
        if player.Parent == Players and score > topScore then
            topScore = score
            topPlayer = player
        end
    end

    -- Team scores
    local redScore, blueScore = 0, 0
    for player, score in playerScores do
        if player.Parent ~= Players then continue end
        if player.Team == redTeam then
            redScore += score
        elseif player.Team == blueTeam then
            blueScore += score
        end
    end

    local winningTeam = "Tie"
    if redScore > blueScore then
        winningTeam = "Red"
    elseif blueScore > redScore then
        winningTeam = "Blue"
    end

    return winningTeam, topPlayer
end

-- Check if a player reached the score limit
local function checkScoreLimit(): boolean
    for _, score in playerScores do
        if score >= SCORE_TO_WIN then
            return true
        end
    end
    return false
end

-- State: Intermission
local function stateIntermission()
    currentState = "Intermission"
    roundNumber += 1

    -- Move all players to lobby team
    for _, player in Players:GetPlayers() do
        player.Team = lobbyTeam
        task.spawn(function()
            player:LoadCharacterAsync()
            task.wait(0.5)
            teleportToLobby(player)
        end)
    end

    unloadMap()
    currentMapName = selectNextMap()
    broadcastState("Intermission", { duration = INTERMISSION_TIME, nextMap = currentMapName, round = roundNumber })

    for i = INTERMISSION_TIME, 1, -1 do
        broadcastState("Intermission", { timeLeft = i, nextMap = currentMapName, round = roundNumber })
        task.wait(1)
    end
end

-- State: Countdown
local function stateCountdown()
    currentState = "Countdown"

    -- Load map
    currentMap = loadMap(currentMapName)

    -- Assign teams and reset scores
    assignTeams()

    -- Spawn characters at team spawn points
    for _, player in roundParticipants do
        if player.Parent ~= Players then continue end

        task.spawn(function()
            player:LoadCharacterAsync()
            task.wait(0.5) -- brief wait for character to load

            local teamName = if player.Team == redTeam then "Red" else "Blue"
            teleportToSpawn(player, getSpawnPoints(teamName))
        end)
    end

    -- Freeze players during countdown (disable movement)
    -- This is optional but improves feel
    for i = COUNTDOWN_TIME, 1, -1 do
        broadcastState("Countdown", { timeLeft = i })
        task.wait(1)
    end
end

-- State: Playing
local function statePlaying()
    currentState = "Playing"
    playerScores = {}
    for _, player in roundParticipants do
        if player.Parent == Players then
            playerScores[player] = 0
        end
    end

    broadcastState("Playing", { duration = ROUND_TIME })
    broadcastScores()

    -- Round timer with early exit on score limit
    for i = ROUND_TIME, 1, -1 do
        if currentState ~= "Playing" then break end

        if checkScoreLimit() then
            break
        end

        broadcastState("Playing", { timeLeft = i })
        task.wait(1)
    end
end

-- State: Results
local function stateResults()
    currentState = "Results"

    local winningTeam, topPlayer = determineWinner()
    local topPlayerName = if topPlayer then topPlayer.Name else "Nobody"

    broadcastState("Results", {
        winningTeam = winningTeam,
        topPlayer = topPlayerName,
        duration = RESULTS_TIME,
    })

    task.wait(RESULTS_TIME)
end

-- Handle player death during a round (respawn at team spawn)
local function onCharacterDied(player: Player)
    if currentState ~= "Playing" then return end

    task.wait(3) -- respawn delay
    if player.Parent ~= Players then return end
    if currentState ~= "Playing" then return end

    player:LoadCharacterAsync()
    task.wait(0.5)

    local teamName = if player.Team == redTeam then "Red" else "Blue"
    teleportToSpawn(player, getSpawnPoints(teamName))
end

-- Wire up character death tracking
Players.PlayerAdded:Connect(function(player)
    player.CharacterAdded:Connect(function(character)
        local humanoid = character:WaitForChild("Humanoid")
        humanoid.Died:Connect(function()
            onCharacterDied(player)
        end)
    end)
end)

-- Clean up player from round on disconnect
Players.PlayerRemoving:Connect(function(player)
    playerScores[player] = nil
    local idx = table.find(roundParticipants, player)
    if idx then
        table.remove(roundParticipants, idx)
    end
end)

-- Main game loop
function RoundManager.startRound()
    while true do
        stateIntermission()
        stateCountdown()
        statePlaying()
        stateResults()
    end
end

-- Start automatically or called from LobbyManager
return RoundManager
```

### Client-Side Round HUD

```luau
-- StarterPlayerScripts/RoundHud.client.luau

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")

local roundRemotes = ReplicatedStorage:WaitForChild("RoundRemotes")
local roundStateEvent = roundRemotes:WaitForChild("RoundState")
local scoreUpdateEvent = roundRemotes:WaitForChild("ScoreUpdate")

-- Build HUD (top-center status bar)
local screenGui = Instance.new("ScreenGui")
screenGui.Name = "RoundHud"
screenGui.ResetOnSpawn = false
screenGui.Parent = playerGui

local statusLabel = Instance.new("TextLabel")
statusLabel.Size = UDim2.fromScale(0.4, 0.06)
statusLabel.Position = UDim2.fromScale(0.3, 0.02)
statusLabel.BackgroundColor3 = Color3.fromRGB(20, 20, 20)
statusLabel.BackgroundTransparency = 0.4
statusLabel.TextColor3 = Color3.new(1, 1, 1)
statusLabel.TextScaled = true
statusLabel.Font = Enum.Font.GothamBold
statusLabel.Parent = screenGui

local uiCorner = Instance.new("UICorner")
uiCorner.CornerRadius = UDim.new(0, 8)
uiCorner.Parent = statusLabel

roundStateEvent.OnClientEvent:Connect(function(state: string, data: { [string]: any })
    if state == "Intermission" then
        local timeLeft = data.timeLeft or data.duration
        statusLabel.Text = `INTERMISSION | Next: {data.nextMap or "?"} | {timeLeft}s`
        statusLabel.BackgroundColor3 = Color3.fromRGB(40, 40, 100)
    elseif state == "Countdown" then
        statusLabel.Text = `GET READY! {data.timeLeft}`
        statusLabel.BackgroundColor3 = Color3.fromRGB(200, 150, 0)
    elseif state == "Playing" then
        statusLabel.Text = `ROUND | {data.timeLeft or data.duration}s`
        statusLabel.BackgroundColor3 = Color3.fromRGB(0, 120, 0)
    elseif state == "Results" then
        statusLabel.Text = `{data.winningTeam} wins! MVP: {data.topPlayer}`
        statusLabel.BackgroundColor3 = Color3.fromRGB(150, 50, 0)
    end
end)

scoreUpdateEvent.OnClientEvent:Connect(function(scores: { [string]: number })
    -- Update a scoreboard UI (implementation depends on your UI framework)
end)
```

---
