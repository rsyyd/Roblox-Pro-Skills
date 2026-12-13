<!-- origin: legacy-lessons -->
# Gameplay: Combat Damage

> Damage math, melee/ranged implementation, server authority for hits.
> Verify against current docs before relying on details.

## Contents

- [Damage Calculation](#damage-calculation)
  - [Formula](#formula)
  - [Implementation](#implementation)
  - [Damage Numbers Display (Client)](#damage-numbers-display-client)
- [Melee Combat](#melee-combat)
  - [Swing Detection](#swing-detection)
  - [Combo System](#combo-system)
  - [Parry / Block](#parry-block)
  - [Knockback](#knockback)
- [Ranged Combat](#ranged-combat)
  - [Projectile System](#projectile-system)
  - [Hitscan (Instant Raycast)](#hitscan-instant-raycast)
  - [Bullet Drop](#bullet-drop)
  - [Spread / Bloom Patterns](#spread-bloom-patterns)

---

## Damage Calculation

### Formula

```text
finalDamage = baseDamage
            * weaponMultiplier
            * (1 + totalBuffPercent)
            * (1 - defensePercent)
            * critMultiplier
            * comboMultiplier
            * typeEffectiveness
```

### Implementation

```luau
--!strict
-- DamageCalculator.luau (ModuleScript in ServerScriptService)

export type DamageType = "Physical" | "Magical" | "Fire" | "Ice" | "Lightning"

export type WeaponStats = {
    baseDamage: number,
    weaponMultiplier: number,
    damageType: DamageType,
    critChance: number,    -- 0.0 to 1.0
    critMultiplier: number, -- e.g. 1.5 = 150% damage on crit
}

export type CombatStats = {
    attackBuff: number,   -- 0.0 to 1.0 (e.g. 0.25 = 25% buff)
    defense: number,      -- 0.0 to 1.0 (e.g. 0.3 = 30% damage reduction)
    resistances: {[DamageType]: number}, -- 0.0 to 1.0 per type
}

export type DamageResult = {
    rawDamage: number,
    finalDamage: number,
    isCritical: boolean,
    damageType: DamageType,
    blocked: boolean,
}

local DamageCalculator = {}

local COMBO_MULTIPLIERS = { 1.0, 1.1, 1.25, 1.5 }
local BLOCK_REDUCTION = 0.8 -- blocking reduces damage by 80%
local MIN_DAMAGE = 1

function DamageCalculator.calculate(
    weapon: WeaponStats,
    attackerStats: CombatStats,
    defenderStats: CombatStats,
    comboHit: number,
    isBlocking: boolean
): DamageResult
    local baseDamage = weapon.baseDamage * weapon.weaponMultiplier

    -- Buff multiplier
    local buffMultiplier = 1 + attackerStats.attackBuff

    -- Defense multiplier
    local defenseMultiplier = 1 - math.clamp(defenderStats.defense, 0, 0.9) -- cap at 90%

    -- Elemental resistance
    local resistance = defenderStats.resistances[weapon.damageType] or 0
    local typeMultiplier = 1 - math.clamp(resistance, 0, 0.9)

    -- Critical hit
    local isCritical = math.random() < weapon.critChance
    local critMultiplier = if isCritical then weapon.critMultiplier else 1.0

    -- Combo scaling
    local comboIndex = math.clamp(comboHit, 1, #COMBO_MULTIPLIERS)
    local comboMultiplier = COMBO_MULTIPLIERS[comboIndex]

    -- Combine
    local rawDamage = baseDamage * buffMultiplier * critMultiplier * comboMultiplier
    local finalDamage = rawDamage * defenseMultiplier * typeMultiplier

    -- Blocking
    local blocked = false
    if isBlocking then
        finalDamage *= (1 - BLOCK_REDUCTION)
        blocked = true
    end

    finalDamage = math.max(math.floor(finalDamage), MIN_DAMAGE)

    return {
        rawDamage = rawDamage,
        finalDamage = finalDamage,
        isCritical = isCritical,
        damageType = weapon.damageType,
        blocked = blocked,
    }
end

return DamageCalculator
```

### Damage Numbers Display (Client)

```luau
-- DamageDisplay.luau (ModuleScript in ReplicatedStorage, called from client)

local TweenService = game:GetService("TweenService")

local DamageDisplay = {}

local COLORS = {
    Normal = Color3.fromRGB(255, 255, 255),
    Critical = Color3.fromRGB(255, 50, 50),
    Blocked = Color3.fromRGB(150, 150, 150),
    Heal = Color3.fromRGB(50, 255, 50),
}

function DamageDisplay.show(target: Model, amount: number, isCritical: boolean, blocked: boolean)
    local head = target:FindFirstChild("Head") :: BasePart?
    if not head then
        return
    end

    local billboard = Instance.new("BillboardGui")
    billboard.Size = UDim2.fromOffset(100, 40)
    billboard.StudsOffset = Vector3.new(math.random(-2, 2), 2, 0)
    billboard.AlwaysOnTop = true
    billboard.Parent = head

    local label = Instance.new("TextLabel")
    label.Size = UDim2.fromScale(1, 1)
    label.BackgroundTransparency = 1
    label.Text = tostring(amount)
    label.Font = Enum.Font.GothamBold
    label.TextScaled = true

    if blocked then
        label.TextColor3 = COLORS.Blocked
        label.Text = amount .. " (Blocked)"
    elseif isCritical then
        label.TextColor3 = COLORS.Critical
        label.Text = amount .. "!"
        label.TextSize = 28
    else
        label.TextColor3 = COLORS.Normal
    end

    label.Parent = billboard

    -- Float up and fade
    local tweenInfo = TweenInfo.new(1.0, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
    local tween = TweenService:Create(billboard, tweenInfo, {
        StudsOffset = billboard.StudsOffset + Vector3.new(0, 3, 0),
    })

    local fadeTween = TweenService:Create(label, tweenInfo, {
        TextTransparency = 1,
    })

    tween:Play()
    fadeTween:Play()

    fadeTween.Completed:Once(function()
        billboard:Destroy()
    end)
end

return DamageDisplay
```

---

## Melee Combat

### Swing Detection

The server creates a hitbox in front of the attacker for the duration of the attack state. Only characters that intersect the box during the active window take damage.

```luau
local function performMeleeAttack(attacker: Model, weapon: WeaponStats, comboHit: number): {DamageResult}
    local rootPart = attacker:FindFirstChild("HumanoidRootPart") :: BasePart
    if not rootPart then
        return {}
    end

    local targets = getHitTargets(rootPart, weapon.range or 7, weapon.width or 5, weapon.height or 6)
    local results: {DamageResult} = {}

    for _, targetModel in targets do
        local humanoid = targetModel:FindFirstChildWhichIsA("Humanoid")
        if not humanoid or humanoid.Health <= 0 then
            continue
        end

        local defenderStats = getStatsForCharacter(targetModel) -- your stats lookup
        local isBlocking = getStateMachine(targetModel):getState() == "Blocking"

        local result = DamageCalculator.calculate(weapon, getStatsForCharacter(attacker), defenderStats, comboHit, isBlocking)
        humanoid:TakeDamage(result.finalDamage)
        table.insert(results, result)
    end

    return results
end
```

### Combo System

Track consecutive hits within the combo window. Each successive hit escalates damage:

| Combo Hit | Multiplier | Typical Effect |
|---|---|---|
| 1 | 1.0x | Normal swing |
| 2 | 1.1x | Faster animation |
| 3 | 1.25x | Wider hitbox |
| 4 | 1.5x | Finisher with knockback |

The state machine tracks `comboCount`. When the combo window expires (player doesn't attack within `COMBO_WINDOW` seconds), the count resets to 0 on transition back to Idle.

### Parry / Block

- **Block**: Hold a button to enter Blocking state. Incoming damage is reduced by `BLOCK_REDUCTION` (80%). Blocking drains a stamina resource (optional). If stamina hits 0, the block breaks and the player is Stunned.
- **Parry**: A precisely timed block (within ~0.15s of an incoming attack) negates all damage and stuns the attacker instead. Implementation: check if the defender entered Blocking state within a `PARRY_WINDOW` before the hit lands.

```luau
local PARRY_WINDOW = 0.15

local function isParry(defenderStateMachine): boolean
    if defenderStateMachine:getState() ~= "Blocking" then
        return false
    end
    local blockDuration = os.clock() - defenderStateMachine.context.stateStartTime
    return blockDuration <= PARRY_WINDOW
end
```

### Knockback

Apply knockback on combo finishers or heavy attacks using `LinearVelocity` (preferred over deprecated `BodyVelocity`):

```luau
local function applyKnockback(targetRootPart: BasePart, direction: Vector3, force: number, duration: number)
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

    task.delay(duration, function()
        linearVelocity:Destroy()
    end)
end
```

---

## Ranged Combat

### Projectile System

Create a physical part that moves each frame. Good for visible, dodgeable projectiles.

```luau
local RunService = game:GetService("RunService")

local function fireProjectile(origin: CFrame, speed: number, maxDistance: number, gravity: number, onHit: (RaycastResult) -> ())
    local projectile = Instance.new("Part")
    projectile.Size = Vector3.new(0.3, 0.3, 1)
    projectile.CFrame = origin
    projectile.Anchored = true
    projectile.CanCollide = false
    projectile.Parent = workspace

    local velocity = origin.LookVector * speed
    local distanceTraveled = 0

    local raycastParams = RaycastParams.new()
    raycastParams.FilterType = Enum.RaycastFilterType.Exclude
    raycastParams.FilterDescendantsInstances = { projectile }

    local connection: RBXScriptConnection
    connection = RunService.Heartbeat:Connect(function(dt: number)
        -- Apply gravity
        velocity += Vector3.new(0, -gravity * dt, 0)

        local displacement = velocity * dt
        local rayResult = workspace:Raycast(projectile.Position, displacement, raycastParams)

        if rayResult then
            connection:Disconnect()
            onHit(rayResult)
            projectile:Destroy()
            return
        end

        projectile.CFrame = CFrame.new(projectile.Position + displacement, projectile.Position + displacement + velocity)
        distanceTraveled += displacement.Magnitude

        if distanceTraveled >= maxDistance then
            connection:Disconnect()
            projectile:Destroy()
        end
    end)
end
```

### Hitscan (Instant Raycast)

For sniper rifles, laser beams, or any instant-hit weapon:

```luau
local function hitscanAttack(attacker: Model, aimDirection: Vector3, maxRange: number): RaycastResult?
    local rootPart = attacker:FindFirstChild("HumanoidRootPart") :: BasePart
    if not rootPart then
        return nil
    end

    local origin = rootPart.Position + Vector3.new(0, 1.5, 0) -- eye height
    local raycastParams = RaycastParams.new()
    raycastParams.FilterType = Enum.RaycastFilterType.Exclude
    raycastParams.FilterDescendantsInstances = { attacker }

    return workspace:Raycast(origin, aimDirection.Unit * maxRange, raycastParams)
end
```

### Bullet Drop

Simulate gravity over distance by bending the ray. For longer ranges, split into segments:

```luau
local function raycastWithDrop(origin: Vector3, direction: Vector3, segments: number, dropPerSegment: number): RaycastResult?
    local segmentLength = direction.Magnitude / segments
    local currentPos = origin
    local currentDir = direction.Unit

    local raycastParams = RaycastParams.new()
    raycastParams.FilterType = Enum.RaycastFilterType.Exclude

    for i = 1, segments do
        local drop = Vector3.new(0, -dropPerSegment * i, 0)
        local segmentDir = (currentDir * segmentLength) + drop

        local result = workspace:Raycast(currentPos, segmentDir, raycastParams)
        if result then
            return result
        end

        currentPos += segmentDir
    end

    return nil
end
```

### Spread / Bloom Patterns

Add random deviation within a cone for shotguns, automatic weapons, or hip-fire:

```luau
local function applySpread(direction: Vector3, spreadAngleDegrees: number): Vector3
    local spreadRadians = math.rad(spreadAngleDegrees)
    local randomAngle = math.random() * math.pi * 2
    local randomSpread = math.random() * spreadRadians

    local right = direction:Cross(Vector3.yAxis).Unit
    local up = right:Cross(direction).Unit

    local offset = (right * math.cos(randomAngle) + up * math.sin(randomAngle)) * math.sin(randomSpread)

    return (direction.Unit + offset).Unit
end

-- Usage: shotgun with 8 pellets, 12-degree spread
for i = 1, 8 do
    local spreadDir = applySpread(aimDirection, 12)
    local result = hitscanAttack(attacker, spreadDir, 50)
    if result then
        -- process hit
    end
end
```

---
