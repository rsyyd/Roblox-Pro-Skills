<!-- origin: legacy-lessons -->
# Gameplay: Combat Complete System

> Complete melee system reference implementation and combat checklists.
> Verify against current docs before relying on details.

## Contents

- [Complete Melee Combat System](#complete-melee-combat-system)
  - [Client-Side Input Handler](#client-side-input-handler)
- [Best Practices](#best-practices)
  - [Server Authority](#server-authority)
  - [Hit Registration Integrity](#hit-registration-integrity)
  - [Fair PvP](#fair-pvp)
  - [Performance](#performance)
- [Anti-Patterns](#anti-patterns)
  - [Client-Side Damage Calculation](#client-side-damage-calculation)
  - [Trusting Client Hitbox Results](#trusting-client-hitbox-results)
  - [No Cooldown Enforcement](#no-cooldown-enforcement)
  - [No State Validation](#no-state-validation)
  - [Instant Unavoidable Attacks](#instant-unavoidable-attacks)
  - [Floating Point Stat Stacking](#floating-point-stat-stacking)
- [Quick Reference: Required RemoteEvents](#quick-reference-required-remoteevents)
- [Quick Reference: Module Locations](#quick-reference-module-locations)

---

## Complete Melee Combat System

This ties together the state machine, hitbox detection, damage calculation, and cooldowns into a working server-side combat handler.

```luau
--!strict
-- MeleeCombatServer.luau (Script in ServerScriptService)

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local CombatStateMachine = require(ReplicatedStorage:WaitForChild("CombatStateMachine"))
local DamageCalculator = require(game.ServerScriptService:WaitForChild("DamageCalculator"))
local CooldownManager = require(game.ServerScriptService:WaitForChild("CooldownManager"))

-- RemoteEvents
local attackRemote = ReplicatedStorage:WaitForChild("AttackRemote") :: RemoteEvent
local blockRemote = ReplicatedStorage:WaitForChild("BlockRemote") :: RemoteEvent
local dodgeRemote = ReplicatedStorage:WaitForChild("DodgeRemote") :: RemoteEvent
local combatResultRemote = ReplicatedStorage:WaitForChild("CombatResultRemote") :: RemoteEvent
local cooldownRemote = ReplicatedStorage:WaitForChild("CooldownStarted") :: RemoteEvent

-- Per-player state
local playerStateMachines: {[Player]: typeof(CombatStateMachine.new(nil :: any))} = {}

-- Weapon config (in production, load from a data module)
local DEFAULT_WEAPON: DamageCalculator.WeaponStats = {
    baseDamage = 20,
    weaponMultiplier = 1.0,
    damageType = "Physical",
    critChance = 0.1,
    critMultiplier = 1.5,
}

local DEFAULT_STATS: DamageCalculator.CombatStats = {
    attackBuff = 0,
    defense = 0,
    resistances = {},
}

local ATTACK_COOLDOWN = 0.3
local DODGE_INVULN_TAG = "DodgeInvuln"

-- Hitbox detection
local function getHitTargets(attackerRootPart: BasePart, range: number, width: number, height: number): {Model}
    local cf = attackerRootPart.CFrame * CFrame.new(0, 0, -range / 2)
    local size = Vector3.new(width, height, range)

    local overlapParams = OverlapParams.new()
    overlapParams.FilterType = Enum.RaycastFilterType.Exclude
    overlapParams.FilterDescendantsInstances = { attackerRootPart.Parent }

    local parts = workspace:GetPartBoundsInBox(cf, size, overlapParams)

    local hitCharacters: {[Model]: true} = {}
    local results: {Model} = {}

    for _, part in parts do
        local model = part:FindFirstAncestorWhichIsA("Model")
        if model and model:FindFirstChildWhichIsA("Humanoid") and not hitCharacters[model] then
            hitCharacters[model] = true
            table.insert(results, model)
        end
    end

    return results
end

-- Knockback helper
local function applyKnockback(targetRootPart: BasePart, direction: Vector3, force: number)
    local attachment = targetRootPart:FindFirstChild("RootAttachment") :: Attachment?
    if not attachment then
        return
    end

    local linearVelocity = Instance.new("LinearVelocity")
    linearVelocity.Attachment0 = attachment
    linearVelocity.VelocityConstraintMode = Enum.VelocityConstraintMode.Vector
    linearVelocity.MaxForce = math.huge
    linearVelocity.VectorVelocity = direction.Unit * force
    linearVelocity.Parent = targetRootPart

    task.delay(0.3, function()
        linearVelocity:Destroy()
    end)
end

-- Parry check
local PARRY_WINDOW = 0.15

local function isParry(defenderSM: typeof(CombatStateMachine.new(nil :: any))): boolean
    if defenderSM:getState() ~= "Blocking" then
        return false
    end
    return (os.clock() - defenderSM.context.stateStartTime) <= PARRY_WINDOW
end

-- Get state machine for a character model (NPC or player)
local function getStateMachineForCharacter(character: Model): typeof(CombatStateMachine.new(nil :: any))?
    local player = Players:GetPlayerFromCharacter(character)
    if player then
        return playerStateMachines[player]
    end
    return nil
end

-- Handle attack
local function onAttack(player: Player)
    local sm = playerStateMachines[player]
    if not sm then
        return
    end

    -- Cooldown check
    if not CooldownManager.isReady(player, "Attack") then
        return
    end

    -- State machine check
    if not sm:tryAttack() then
        return
    end

    CooldownManager.startCooldown(player, "Attack", ATTACK_COOLDOWN)

    -- Get character
    local character = player.Character
    if not character then
        return
    end
    local rootPart = character:FindFirstChild("HumanoidRootPart") :: BasePart?
    if not rootPart then
        return
    end

    -- Hitbox detection
    local comboHit = sm:getComboCount()
    local range = if comboHit >= 4 then 9 else 7
    local width = if comboHit >= 3 then 7 else 5
    local targets = getHitTargets(rootPart, range, width, 6)

    for _, targetModel in targets do
        local targetHumanoid = targetModel:FindFirstChildWhichIsA("Humanoid")
        if not targetHumanoid or targetHumanoid.Health <= 0 then
            continue
        end

        -- Check dodge invulnerability
        if targetModel:FindFirstChild(DODGE_INVULN_TAG) then
            continue
        end

        -- Check parry
        local targetSM = getStateMachineForCharacter(targetModel)
        if targetSM and isParry(targetSM) then
            -- Parry: stun the attacker instead
            sm:applyStun(1.2)
            combatResultRemote:FireClient(player, "Parried", targetModel)

            local targetPlayer = Players:GetPlayerFromCharacter(targetModel)
            if targetPlayer then
                combatResultRemote:FireClient(targetPlayer, "ParrySuccess", character)
            end
            continue
        end

        -- Calculate damage
        local isBlocking = if targetSM then targetSM:getState() == "Blocking" else false
        local attackerStats = DEFAULT_STATS -- replace with real stats lookup
        local defenderStats = DEFAULT_STATS -- replace with real stats lookup

        local result = DamageCalculator.calculate(DEFAULT_WEAPON, attackerStats, defenderStats, comboHit, isBlocking)
        targetHumanoid:TakeDamage(result.finalDamage)

        -- Knockback on combo finisher
        local targetRootPart = targetModel:FindFirstChild("HumanoidRootPart") :: BasePart?
        if comboHit >= 4 and targetRootPart then
            local knockDir = (targetRootPart.Position - rootPart.Position)
            applyKnockback(targetRootPart, knockDir, 50)
        end

        -- Notify all relevant clients
        combatResultRemote:FireAllClients("DamageDealt", {
            target = targetModel,
            amount = result.finalDamage,
            isCritical = result.isCritical,
            blocked = result.blocked,
            comboHit = comboHit,
        })
    end
end

-- Handle block
local function onBlock(player: Player, isBlocking: boolean)
    local sm = playerStateMachines[player]
    if not sm then
        return
    end

    if isBlocking then
        sm:tryBlock()
    else
        sm:releaseBlock()
    end
end

-- Handle dodge
local function onDodge(player: Player)
    local sm = playerStateMachines[player]
    if not sm then
        return
    end

    if not sm:tryDodge() then
        return
    end

    local character = player.Character
    if not character then
        return
    end
    local rootPart = character:FindFirstChild("HumanoidRootPart") :: BasePart?
    if not rootPart then
        return
    end

    -- Add invulnerability tag
    local tag = Instance.new("BoolValue")
    tag.Name = DODGE_INVULN_TAG
    tag.Parent = character

    -- Apply dodge movement
    local moveDir = rootPart.CFrame.LookVector
    applyKnockback(rootPart, moveDir, 60)

    -- Notify client for cooldown display
    cooldownRemote:FireClient(player, "Dodge", 1.5)

    -- Remove tag after dodge duration
    task.delay(0.5, function()
        tag:Destroy()
    end)
end

-- Player setup / teardown
Players.PlayerAdded:Connect(function(player: Player)
    CooldownManager.initialize(player)

    player.CharacterAdded:Connect(function()
        local sm = CombatStateMachine.new(player)
        playerStateMachines[player] = sm
    end)

    player.CharacterRemoving:Connect(function()
        local sm = playerStateMachines[player]
        if sm then
            sm:destroy()
            playerStateMachines[player] = nil
        end
    end)
end)

Players.PlayerRemoving:Connect(function(player: Player)
    CooldownManager.cleanup(player)
    local sm = playerStateMachines[player]
    if sm then
        sm:destroy()
        playerStateMachines[player] = nil
    end
end)

-- Update state machines every frame
RunService.Heartbeat:Connect(function()
    for _, sm in playerStateMachines do
        sm:update()
    end
end)

-- Connect remotes
attackRemote.OnServerEvent:Connect(onAttack)
blockRemote.OnServerEvent:Connect(function(player: Player, isBlocking: boolean)
    if typeof(isBlocking) ~= "boolean" then
        return -- type validation
    end
    onBlock(player, isBlocking)
end)
dodgeRemote.OnServerEvent:Connect(onDodge)
```

### Client-Side Input Handler

```luau
--!strict
-- CombatInput.luau (LocalScript in StarterPlayerScripts)

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local attackRemote = ReplicatedStorage:WaitForChild("AttackRemote") :: RemoteEvent
local blockRemote = ReplicatedStorage:WaitForChild("BlockRemote") :: RemoteEvent
local dodgeRemote = ReplicatedStorage:WaitForChild("DodgeRemote") :: RemoteEvent

-- Attack: left mouse click
UserInputService.InputBegan:Connect(function(input: InputObject, gameProcessed: boolean)
    if gameProcessed then
        return
    end

    if input.UserInputType == Enum.UserInputType.MouseButton1 then
        attackRemote:FireServer()
    elseif input.KeyCode == Enum.KeyCode.F then
        blockRemote:FireServer(true)
    elseif input.KeyCode == Enum.KeyCode.Q then
        dodgeRemote:FireServer()
    end
end)

-- Release block
UserInputService.InputEnded:Connect(function(input: InputObject, gameProcessed: boolean)
    if input.KeyCode == Enum.KeyCode.F then
        blockRemote:FireServer(false)
    end
end)
```

---

## Best Practices

### Server Authority

- **All damage is applied server-side.** The client never calls `Humanoid:TakeDamage()`.
- **Validate every RemoteEvent argument.** Check `typeof()`, clamp numeric ranges, verify the player owns the weapon they claim to use.
- **Run hitbox detection on the server** using the server's known character positions, not client-reported positions.

### Hit Registration Integrity

- Use `OverlapParams.FilterDescendantsInstances` to exclude the attacker's own character from hitbox results.
- Deduplicate hits: track which characters were already hit during a single attack swing to prevent multi-hit exploits.
- Limit hit targets per swing (e.g., max 5) to prevent AoE exploits.

### Fair PvP

- Normalize base stats in PvP arenas so gear differences don't create unfair advantages, or use matchmaking tiers.
- Telegraph attacks: give enemies visual/audio cues (wind-up animation, sound effect) before damage lands so they can react.
- Balance risk vs. reward: powerful attacks should have longer recovery, wider parry windows, or more telegraphing.

### Performance

- Don't create new `OverlapParams` / `RaycastParams` every frame. Create once, reuse, update the filter list as needed.
- Pool damage number BillboardGuis instead of creating/destroying them constantly.
- For large-scale battles (20+ players), consider spatial partitioning to limit hitbox checks to nearby characters only.

---

## Anti-Patterns

### Client-Side Damage Calculation

```luau
-- BAD: Client decides damage and tells server
attackRemote:FireServer(targetPlayer, 9999) -- exploiter sends any number

-- GOOD: Client sends intent, server calculates
attackRemote:FireServer() -- server determines targets and damage
```

### Trusting Client Hitbox Results

```luau
-- BAD: Client reports who it hit
attackRemote:FireServer(hitTargets) -- exploiter sends all players on server

-- GOOD: Server runs its own hitbox detection
-- Client sends nothing except "I attacked"
```

### No Cooldown Enforcement

```luau
-- BAD: Only client checks cooldowns (exploiter removes the check)
-- BAD: Server tracks cooldown but doesn't reject early attacks

-- GOOD: Server rejects and silently drops requests that violate cooldowns
if not CooldownManager.isReady(player, "Attack") then
    return -- silently ignore, don't send error messages exploiters can use
end
```

### No State Validation

```luau
-- BAD: Allow attacking while stunned, dead, or in menus
-- BAD: Allow blocking and attacking simultaneously

-- GOOD: State machine enforces valid transitions
if not stateMachine:canTransition("Attacking") then
    return
end
```

### Instant Unavoidable Attacks

- Every attack should have a counter: dodging, blocking, parrying, or spacing.
- If an attack is instant, it should deal low damage. If it deals high damage, it should be telegraphed and avoidable.
- Avoid homing projectiles that are both fast and undodgeable.

### Floating Point Stat Stacking

```luau
-- BAD: uncapped buff stacking
totalBuff = totalBuff + newBuff -- can exceed 100%, goes to infinity

-- GOOD: clamp all multipliers
totalBuff = math.clamp(totalBuff + newBuff, 0, 1.0) -- cap at 100% buff
defense = math.clamp(defense, 0, 0.9) -- cap at 90% reduction, minimum damage always gets through
```

---

## Quick Reference: Required RemoteEvents

Create these in ReplicatedStorage for the complete system:

| RemoteEvent Name | Direction | Purpose |
|---|---|---|
| `AttackRemote` | Client -> Server | Player pressed attack |
| `BlockRemote` | Client -> Server | Player started/stopped blocking |
| `DodgeRemote` | Client -> Server | Player pressed dodge |
| `CombatResultRemote` | Server -> Client | Damage dealt, parry, etc. for VFX |
| `CooldownStarted` | Server -> Client | Ability cooldown began (for UI) |

---

## Quick Reference: Module Locations

| Module | Location | Purpose |
|---|---|---|
| `CombatStateMachine` | ReplicatedStorage | State machine (shared types) |
| `DamageCalculator` | ServerScriptService | Damage formula (server only) |
| `CooldownManager` | ServerScriptService | Cooldown tracking (server only) |
| `DamageDisplay` | ReplicatedStorage | Floating damage numbers (client) |
| `MeleeCombatServer` | ServerScriptService | Main combat handler (server) |
| `CombatInput` | StarterPlayerScripts | Input -> RemoteEvent (client) |
