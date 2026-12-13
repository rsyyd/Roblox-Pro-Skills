<!-- origin: legacy-lessons -->
# Gameplay: Combat Cooldowns

> Weapon-combat framework comparisons and cooldown design.
> Verify against current docs before relying on details.

## WCS (Weapon Combat System) Framework

### What It Is

WCS is a community-built framework for Roblox combat that provides:

- Skill/ability definition with built-in cooldowns
- Status effects (buffs, debuffs, DoTs)
- Moveset management (assign skills to characters)
- Client-server synchronization out of the box
- Holdable skills, channeling, and charge mechanics

### When to Use WCS

| Scenario | Recommendation |
|---|---|
| Complex skill-based combat (RPG, fighting game) | **Use WCS** -- saves weeks of boilerplate |
| Many unique abilities with varied behavior | **Use WCS** -- skill definition system is well designed |
| Simple melee/ranged with few weapons | **Build custom** -- WCS adds unnecessary overhead |
| Learning combat fundamentals | **Build custom** -- understand the internals first |
| Very custom combo/input systems | **Build custom or extend WCS** -- may fight the framework |

### Basic WCS Skill Definition

```luau
-- Example: a fireball skill in WCS
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local WCS = require(ReplicatedStorage.Packages.WCS)

local Fireball = WCS.RegisterSkill("Fireball")
Fireball.CooldownTime = 3
Fireball.MaxHoldTime = 2

function Fireball:OnStartServer()
    -- Server-side fireball logic
    local character = self.Character
    -- spawn projectile, deal damage, etc.
end

function Fireball:OnStartClient()
    -- Client-side VFX
    -- play casting animation, spawn particle emitter
end
```

Install WCS via Wally: `wcs = "digest/wcs@latest"` or grab the model from the toolbox.

---

## Cooldown Systems

### Server-Side Cooldown Tracking

All cooldowns must be tracked on the server. The client can display a timer, but the server rejects actions that violate cooldowns.

```luau
--!strict
-- CooldownManager.luau (ModuleScript in ServerScriptService)

local CooldownManager = {}
CooldownManager.__index = CooldownManager

type CooldownMap = {[string]: number} -- abilityName -> expiry timestamp
type PlayerCooldowns = {[Player]: CooldownMap}

local cooldowns: PlayerCooldowns = {}

function CooldownManager.initialize(player: Player)
    cooldowns[player] = {}
end

function CooldownManager.cleanup(player: Player)
    cooldowns[player] = nil
end

function CooldownManager.isReady(player: Player, abilityName: string): boolean
    local playerCooldowns = cooldowns[player]
    if not playerCooldowns then
        return false
    end

    local expiry = playerCooldowns[abilityName]
    if not expiry then
        return true
    end

    return os.clock() >= expiry
end

function CooldownManager.startCooldown(player: Player, abilityName: string, duration: number)
    local playerCooldowns = cooldowns[player]
    if not playerCooldowns then
        return
    end

    playerCooldowns[abilityName] = os.clock() + duration
end

function CooldownManager.getRemainingTime(player: Player, abilityName: string): number
    local playerCooldowns = cooldowns[player]
    if not playerCooldowns then
        return 0
    end

    local expiry = playerCooldowns[abilityName]
    if not expiry then
        return 0
    end

    return math.max(0, expiry - os.clock())
end

return CooldownManager
```

### Client-Side Cooldown Display

```luau
-- CooldownUI.luau (LocalScript in StarterPlayerScripts)

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local cooldownEvent = ReplicatedStorage:WaitForChild("CooldownStarted") :: RemoteEvent

local activeCooldowns: {[string]: {startTime: number, duration: number, frame: Frame}} = {}

cooldownEvent.OnClientEvent:Connect(function(abilityName: string, duration: number)
    local frame = findAbilityFrame(abilityName) -- your UI lookup
    if not frame then
        return
    end

    local overlay = frame:FindFirstChild("CooldownOverlay") :: Frame
    local label = frame:FindFirstChild("CooldownLabel") :: TextLabel

    activeCooldowns[abilityName] = {
        startTime = os.clock(),
        duration = duration,
        frame = frame,
    }
end)

RunService.RenderStepped:Connect(function()
    for abilityName, data in activeCooldowns do
        local elapsed = os.clock() - data.startTime
        local remaining = data.duration - elapsed

        if remaining <= 0 then
            -- Cooldown finished
            local overlay = data.frame:FindFirstChild("CooldownOverlay") :: Frame?
            if overlay then
                overlay.Size = UDim2.fromScale(1, 0)
            end
            local label = data.frame:FindFirstChild("CooldownLabel") :: TextLabel?
            if label then
                label.Text = ""
            end
            activeCooldowns[abilityName] = nil
            continue
        end

        -- Update sweep and text
        local fraction = remaining / data.duration
        local overlay = data.frame:FindFirstChild("CooldownOverlay") :: Frame?
        if overlay then
            overlay.Size = UDim2.fromScale(1, fraction)
        end
        local label = data.frame:FindFirstChild("CooldownLabel") :: TextLabel?
        if label then
            label.Text = string.format("%.1f", remaining)
        end
    end
end)
```

---
