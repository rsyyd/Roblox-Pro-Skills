<!-- origin: legacy-lessons -->
# Gameplay: Combat Architecture

> Combat architecture, hit validation, and state machines.
> Verify against current docs before relying on details.

## Contents

- [Overview](#overview)
- [Combat Architecture](#combat-architecture)
  - [The Golden Rule](#the-golden-rule)
  - [Why Not Client-Authoritative?](#why-not-client-authoritative)
  - [Latency Compensation](#latency-compensation)
- [Hitbox Detection](#hitbox-detection)
  - [Area Detection (Melee / AoE)](#area-detection-melee-aoe)
  - [Alternative: `GetPartsInPart`](#alternative-getpartsinpart)
  - [Raycast Detection (Ranged / Hitscan)](#raycast-detection-ranged-hitscan)
  - [Hitbox Sizing Guidelines](#hitbox-sizing-guidelines)
- [State Machines](#state-machines)
  - [State Diagram](#state-diagram)
  - [Complete State Machine Implementation](#complete-state-machine-implementation)
  - [Tuning Constants](#tuning-constants)

---

## Overview

Combat is one of the most exploited systems in Roblox. Every design decision must start from the principle: **the server is the sole authority on damage, health, and combat state**. The client's job is to send *intent* ("I pressed attack"), show responsive animations/VFX, and display server-confirmed results.

This reference covers:

- Server-authoritative architecture
- Hitbox detection (spatial queries and raycasts)
- Combat state machines
- Damage calculation formulas
- Melee and ranged combat patterns
- Cooldown enforcement
- Anti-exploit hardening

All code examples are production-grade Luau. Adapt to your game's scale.

---

## Combat Architecture

### The Golden Rule

> The client sends **intent**. The server **validates and applies**.

```text
Client                          Server
------                          ------
Player presses attack
  |
  +--> FireServer("Attack")
         |
         +--> Validate cooldown
         +--> Validate state (not stunned, not dead)
         +--> Run hitbox detection
         +--> Calculate damage
         +--> Apply damage to targets
         +--> Update attacker state/cooldowns
         |
  <-- FireClient(results) ------+
  |
  +--> Play hit VFX/SFX
  +--> Show damage numbers
```

### Why Not Client-Authoritative?

Exploiters can modify LocalScripts, fire RemoteEvents with fabricated data, and teleport their character. If the client decides who gets hit or how much damage to deal, a single exploiter ruins the entire server.

### Latency Compensation

For fast-paced combat, pure server-side hitboxes can feel unresponsive. Two strategies:

1. **Predictive VFX** -- Client plays the swing animation and VFX immediately on input. Server confirms the hit separately. If the server says "miss," the client shows no damage numbers. Players perceive responsiveness from the animation even if the server takes 50-100ms to confirm.

2. **Client hint with server validation** -- Client sends its estimated hit targets along with the attack request. Server re-runs the hitbox check using the character's server-side position. If the server's check agrees, damage applies. If not, the client hint is discarded. This catches teleport exploits while tolerating minor positional lag.

---

## Hitbox Detection

### Area Detection (Melee / AoE)

Use `workspace:GetPartBoundsInBox()` for volume-based detection:

```luau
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
```

### Alternative: `GetPartsInPart`

When you have a physical hitbox part (e.g., a sword blade):

```luau
local overlapParams = OverlapParams.new()
overlapParams.FilterType = Enum.RaycastFilterType.Exclude
overlapParams.FilterDescendantsInstances = { swordModel }

local touchingParts = workspace:GetPartsInPart(hitboxPart, overlapParams)
```

### Raycast Detection (Ranged / Hitscan)

```luau
local function hitscanRaycast(origin: Vector3, direction: Vector3, ignoreList: {Instance}): RaycastResult?
    local raycastParams = RaycastParams.new()
    raycastParams.FilterType = Enum.RaycastFilterType.Exclude
    raycastParams.FilterDescendantsInstances = ignoreList

    return workspace:Raycast(origin, direction, raycastParams)
end
```

### Hitbox Sizing Guidelines

| Weapon Type | Range (studs) | Width (studs) | Height (studs) |
|---|---|---|---|
| Dagger / Fist | 4-5 | 4 | 5 |
| Sword | 6-8 | 5 | 6 |
| Greatsword | 8-12 | 7 | 7 |
| Spear / Polearm | 10-14 | 3 | 5 |
| AoE Slam | 8-10 | 10 | 8 |

Position the hitbox CFrame in front of the character's HumanoidRootPart. Offset by half the range on the Z axis so the box starts at the character and extends forward.

---

## State Machines

Combat states prevent invalid action combinations (e.g., attacking while stunned) and enforce recovery windows.

### State Diagram

```text
                    +-----------+
            +------>|   Idle    |<------+
            |       +-----+-----+       |
            |             |             |
       (recovery      (attack      (block
        expires)       input)       input)
            |             |             |
            |       +-----v-----+      |
            |       | Attacking |      |
            |       +-----+-----+      |
            |             |            |
            |        (attack       +---+----+
            |         ends)        | Blocking|
            |             |        +---+----+
            |       +-----v-----+      |
            +-------+ Recovery  |      |
            |       +-----------+  (release
            |                       block)
            |                         |
       +----+-----+            +-----v-----+
       | Stunned  +----------->|   Idle    |
       +----------+ (stun      +-----------+
                    expires)

       Dodge can interrupt Idle or Blocking:
       Idle/Blocking --> Dodging --> Idle
```

### Complete State Machine Implementation

```luau
--!strict
-- CombatStateMachine.luau (ModuleScript in ReplicatedStorage)

export type CombatState = "Idle" | "Attacking" | "Recovery" | "Blocking" | "Dodging" | "Stunned"

export type StateTransition = {
    from: {CombatState},
    to: CombatState,
    condition: ((context: StateMachineContext) -> boolean)?,
}

export type StateMachineContext = {
    player: Player,
    currentState: CombatState,
    stateStartTime: number,
    lastAttackTime: number,
    comboCount: number,
    stunEndTime: number,
    dodgeCooldownEnd: number,
}

local CombatStateMachine = {}
CombatStateMachine.__index = CombatStateMachine

local RECOVERY_DURATION = 0.4
local DODGE_DURATION = 0.5
local DODGE_COOLDOWN = 1.5
local STUN_DEFAULT_DURATION = 1.0
local ATTACK_DURATION = 0.35
local COMBO_WINDOW = 0.8
local MAX_COMBO = 4

local VALID_TRANSITIONS: {StateTransition} = {
    { from = { "Idle" }, to = "Attacking" },
    { from = { "Attacking" }, to = "Recovery" },
    { from = { "Recovery" }, to = "Idle" },
    { from = { "Recovery" }, to = "Attacking" }, -- combo: attack during recovery window
    { from = { "Idle" }, to = "Blocking" },
    { from = { "Blocking" }, to = "Idle" },
    { from = { "Idle", "Blocking" }, to = "Dodging" },
    { from = { "Dodging" }, to = "Idle" },
    { from = { "Idle", "Attacking", "Recovery", "Blocking", "Dodging" }, to = "Stunned" },
    { from = { "Stunned" }, to = "Idle" },
}

function CombatStateMachine.new(player: Player)
    local self = setmetatable({}, CombatStateMachine)
    self.context = {
        player = player,
        currentState = "Idle" :: CombatState,
        stateStartTime = os.clock(),
        lastAttackTime = 0,
        comboCount = 0,
        stunEndTime = 0,
        dodgeCooldownEnd = 0,
    } :: StateMachineContext
    self._onStateChanged = {} :: {(CombatState, CombatState) -> ()}
    return self
end

function CombatStateMachine:getState(): CombatState
    return self.context.currentState
end

function CombatStateMachine:getComboCount(): number
    return self.context.comboCount
end

function CombatStateMachine:onStateChanged(callback: (CombatState, CombatState) -> ())
    table.insert(self._onStateChanged, callback)
end

function CombatStateMachine:canTransition(to: CombatState): boolean
    local from = self.context.currentState

    for _, transition in VALID_TRANSITIONS do
        if transition.to == to and table.find(transition.from, from) then
            if transition.condition and not transition.condition(self.context) then
                continue
            end
            return true
        end
    end

    return false
end

function CombatStateMachine:transition(to: CombatState): boolean
    if not self:canTransition(to) then
        return false
    end

    local from = self.context.currentState
    self.context.currentState = to
    self.context.stateStartTime = os.clock()

    for _, callback in self._onStateChanged do
        callback(from, to)
    end

    return true
end

function CombatStateMachine:tryAttack(): boolean
    local now = os.clock()
    local ctx = self.context

    -- Combo: if in Recovery and within combo window, allow chaining
    if ctx.currentState == "Recovery" then
        local timeSinceAttack = now - ctx.lastAttackTime
        if timeSinceAttack <= COMBO_WINDOW and ctx.comboCount < MAX_COMBO then
            ctx.comboCount += 1
            ctx.lastAttackTime = now
            return self:transition("Attacking")
        end
        return false
    end

    if ctx.currentState ~= "Idle" then
        return false
    end

    ctx.comboCount = 1
    ctx.lastAttackTime = now
    return self:transition("Attacking")
end

function CombatStateMachine:tryBlock(): boolean
    return self:transition("Blocking")
end

function CombatStateMachine:releaseBlock(): boolean
    if self.context.currentState ~= "Blocking" then
        return false
    end
    return self:transition("Idle")
end

function CombatStateMachine:tryDodge(): boolean
    local now = os.clock()
    if now < self.context.dodgeCooldownEnd then
        return false
    end

    if self:transition("Dodging") then
        self.context.dodgeCooldownEnd = now + DODGE_COOLDOWN
        return true
    end
    return false
end

function CombatStateMachine:applyStun(duration: number?)
    local stunDuration = duration or STUN_DEFAULT_DURATION
    self.context.stunEndTime = os.clock() + stunDuration
    self:transition("Stunned")
end

function CombatStateMachine:update()
    local now = os.clock()
    local ctx = self.context
    local elapsed = now - ctx.stateStartTime

    if ctx.currentState == "Attacking" and elapsed >= ATTACK_DURATION then
        self:transition("Recovery")
    elseif ctx.currentState == "Recovery" and elapsed >= RECOVERY_DURATION then
        ctx.comboCount = 0
        self:transition("Idle")
    elseif ctx.currentState == "Dodging" and elapsed >= DODGE_DURATION then
        self:transition("Idle")
    elseif ctx.currentState == "Stunned" and now >= ctx.stunEndTime then
        self:transition("Idle")
    end
end

function CombatStateMachine:destroy()
    table.clear(self._onStateChanged)
end

return CombatStateMachine
```

### Tuning Constants

| Constant | Default | Effect |
|---|---|---|
| `ATTACK_DURATION` | 0.35s | How long the attack hitbox is active |
| `RECOVERY_DURATION` | 0.4s | Window after attack before returning to Idle |
| `COMBO_WINDOW` | 0.8s | Time after an attack during which the next attack counts as a combo |
| `MAX_COMBO` | 4 | Maximum consecutive hits in a combo chain |
| `DODGE_DURATION` | 0.5s | Invulnerability / movement duration |
| `DODGE_COOLDOWN` | 1.5s | Time between dodge uses |
| `STUN_DEFAULT_DURATION` | 1.0s | Default stun length |

---
