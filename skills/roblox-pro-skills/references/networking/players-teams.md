<!-- origin: legacy-lessons -->
# Networking: Players Teams

> Player lifecycle, join/leave handling, and team assignment.
> Verify against current docs before relying on details.

## Overview

**Load this reference when:**

- Designing multiplayer game loops (rounds, lobbies, arenas)
- Implementing matchmaking or queue systems
- Building cross-server features (global chat, trading, server browsing)
- Working with TeleportService for multi-place games
- Creating team-based gameplay
- Managing player lifecycles in a multiplayer context
- Setting up private/reserved servers

This document covers player management, team systems, lobby implementation, round-based game loops, TeleportService, MessagingService, matchmaking, server instance management, and production best practices for multiplayer Roblox games.

---

## Player Management

### Players Service

The `Players` service is the root of all player-related functionality. Every connected player is represented by a `Player` instance that lives as a child of `Players`.

```luau
local Players = game:GetService("Players")

-- Current player count
local count = #Players:GetPlayers()

-- Server capacity
local maxPlayers = Players.MaxPlayers

-- Iterate all connected players
for _, player in Players:GetPlayers() do
    print(player.Name, player.UserId)
end
```

### PlayerAdded / PlayerRemoving

These are the two most important events for multiplayer games. They fire on the server when a player joins or leaves.

```luau
-- ServerScriptService/PlayerManager.luau

local Players = game:GetService("Players")

local function onPlayerAdded(player: Player)
    -- Load saved data
    -- Initialize player state (score, team assignment, inventory)
    -- Grant starter gear
    -- Teleport to lobby spawn
    print(`{player.Name} joined (UserId: {player.UserId})`)
end

local function onPlayerRemoving(player: Player)
    -- Save player data (CRITICAL: do this before the player object is destroyed)
    -- Clean up any per-player state tables
    -- Notify other players
    -- Update team balance
    print(`{player.Name} leaving`)
end

Players.PlayerAdded:Connect(onPlayerAdded)
Players.PlayerRemoving:Connect(onPlayerRemoving)

-- Handle players who joined before this script ran (studio edge case)
for _, player in Players:GetPlayers() do
    task.spawn(onPlayerAdded, player)
end
```

**Critical rule:** Always handle `PlayerRemoving` to save data. The player object and its descendants are destroyed shortly after this event fires. If you yield too long (e.g., a slow DataStore call), you risk losing the save. Use `game:BindToClose()` as a fallback for server shutdowns.

### CharacterAdded / CharacterRemoving

Each player's character is a `Model` in `Workspace` that contains the `Humanoid`, body parts, and accessories. Characters are created and destroyed on respawn.

```luau
local function onCharacterAdded(character: Model)
    local humanoid = character:WaitForChild("Humanoid")
    local rootPart = character:WaitForChild("HumanoidRootPart")

    -- Set custom health
    humanoid.MaxHealth = 150
    humanoid.Health = 150

    -- Listen for death
    humanoid.Died:Connect(function()
        -- Award kill to attacker, update scoreboard, etc.
    end)
end

player.CharacterAdded:Connect(onCharacterAdded)
```

### LoadCharacter (Manual Respawning)

By default, Roblox auto-spawns characters. For round-based games, disable auto-spawn and control it manually:

```luau
-- In StarterPlayer properties: set CharacterAutoLoads = false
-- Or set it in script:
Players.CharacterAutoLoads = false

-- Spawn a specific player
player:LoadCharacterAsync()

-- Spawn all players
for _, player in Players:GetPlayers() do
    task.spawn(function()
        player:LoadCharacterAsync()
    end)
end
```

### Player Instance Lifecycle

Understanding the lifecycle prevents common bugs:

1. `PlayerAdded` fires -- Player instance exists, no character yet.
2. `CharacterAdded` fires -- Character model is parented to Workspace.
3. `CharacterRemoving` fires -- Character is about to be destroyed (death or manual removal).
4. `CharacterAdded` fires again -- Respawn.
5. `PlayerRemoving` fires -- Player is disconnecting. Character may or may not exist.

**Gotcha:** `player.Character` can be `nil` at any point. Always nil-check before accessing it.

---

## Team Systems

### Teams Service

The `Teams` service holds `Team` objects. Teams are automatically replicated to all clients and show up in the default leaderboard.

```luau
local Teams = game:GetService("Teams")

-- Create teams programmatically (or place them in Studio under Teams)
local redTeam = Instance.new("Team")
redTeam.Name = "Red"
redTeam.TeamColor = BrickColor.new("Bright red")
redTeam.AutoAssignable = false -- Don't auto-assign players
redTeam.Parent = Teams

local blueTeam = Instance.new("Team")
blueTeam.Name = "Blue"
blueTeam.TeamColor = BrickColor.new("Bright blue")
blueTeam.AutoAssignable = false
blueTeam.Parent = Teams

local lobbyTeam = Instance.new("Team")
lobbyTeam.Name = "Lobby"
lobbyTeam.TeamColor = BrickColor.new("Medium stone grey")
lobbyTeam.AutoAssignable = true -- New players go here
lobbyTeam.Parent = Teams
```

### Assigning Players to Teams

```luau
-- Direct assignment
player.Team = redTeam

-- The player's nametag, leaderboard entry, and spawn location
-- all update automatically based on TeamColor.

-- Get all players on a team
local redPlayers = redTeam:GetPlayers()
print(`Red team has {#redPlayers} players`)
```

### Team-Based Logic

Always check teams on the **server** before applying damage or other competitive interactions:

```luau
local function canDamage(attacker: Player, victim: Player): boolean
    -- No friendly fire
    if attacker.Team == victim.Team then
        return false
    end

    -- No damaging lobby players
    if victim.Team == lobbyTeam then
        return false
    end

    return true
end

-- In a weapon hit handler (server-side)
local function onWeaponHit(attacker: Player, victimCharacter: Model)
    local victim = Players:GetPlayerFromCharacter(victimCharacter)
    if not victim then return end

    if not canDamage(attacker, victim) then return end

    local humanoid = victimCharacter:FindFirstChild("Humanoid")
    if humanoid then
        humanoid:TakeDamage(25)
    end
end
```

### Auto-Balancing Teams

```luau
local function getSmallestTeam(teamList: {Team}): Team
    local smallest = teamList[1]
    local smallestCount = #smallest:GetPlayers()

    for i = 2, #teamList do
        local count = #teamList[i]:GetPlayers()
        if count < smallestCount then
            smallest = teamList[i]
            smallestCount = count
        end
    end

    return smallest
end

-- Assign player to the team with fewer members
local function assignToBalancedTeam(player: Player)
    player.Team = getSmallestTeam({ redTeam, blueTeam })
end
```

---
