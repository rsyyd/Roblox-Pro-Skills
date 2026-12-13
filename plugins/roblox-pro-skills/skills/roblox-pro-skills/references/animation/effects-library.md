<!-- origin: authored -->
# Event effect library: admin events, eggs, and pets

> A reusable recipe set for the three effect families every simulator ships: server-wide
> **admin events**, **egg hatching**, and **pet effects**. Each entry gives the timing model,
> the visual recipe, the sound cue, and the cost ceiling.
> Use when building a hatch animation, a pet aura/trail, a global event broadcast, or any
> one-shot effect that must look the same on every client.

## Contents

- [The effect contract](#the-effect-contract)
- [Server/client split](#serverclient-split)
- [Timing](#timing)
- [The effect module](#the-effect-module)
- [One-shot emitters](#one-shot-emitters)
- [Admin and server events](#admin-and-server-events)
- [Egg hatching](#egg-hatching)
- [Pet effects](#pet-effects)
- [Sound layer](#sound-layer)
- [Cost budget](#cost-budget)
- [Failure modes](#failure-modes)
- [Verification](#verification)

---

## The effect contract

Every effect, whatever its family, answers the same five questions. Write them down before
writing code; an effect that cannot answer them is a feature request, not a task.

| Question | Answer it with |
| --- | --- |
| Who triggers it? | A server event, a purchase result, a timer, an animation marker |
| Who sees it? | Everyone in the server, one player, or everyone near the actor |
| How long? | Total duration; longest particle lifetime; longest sound |
| What plays? | VFX list, SFX list, UI change — one row each |
| What cleans up? | Pool return, `Clear()`, `Destroy`, or `Debris` deadline |

Keep the effect's parameters in one table. Hard-coded numbers spread across a script are how a
"same effect" ends up slightly different in two places.

```luau
--!strict
export type EffectSpec = {
    name: string,
    duration: number, -- seconds, whole effect including tail
    sfxId: string,
    sfxVolume: number,
    particles: number, -- peak burst count
    tint: Color3,
}

local SPECS: { [string]: EffectSpec } = {
    hatch = {
        name = "egg.hatch",
        duration = 2.4,
        sfxId = "rbxassetid://1234567890",
        sfxVolume = 0.8,
        particles = 60,
        tint = Color3.fromRGB(255, 220, 120),
    },
}

local function spec(key: string): EffectSpec
    local s = SPECS[key]
    assert(s, `unknown effect: {key}`)
    return s
end

return { spec = spec }
```

---

## Server/client split

- The **server** owns state: the event is real, the egg was purchased, the pet was equipped.
  It never animates cosmetics for other players.
- The **client** draws: it receives a small payload and plays the effect locally. This keeps the
  frame cost on the machine that pays for it and lets each client apply its own volume and
  quality settings.
- The payload carries **data, not instructions**: effect key, actor id, world position, variant
  index. Never let a client pick an effect key that grants something.
- Cosmetic effects are safe to fire from a `RemoteEvent` fired by the server. Gameplay effects
  (damage, currency) are not — see `../rigs/remote-auth.md`.

```luau
-- Server: broadcast a global event
local Remote = game:GetService("ReplicatedStorage").Remotes.PlayEffect -- RemoteEvent

local function broadcastEffect(key: string, position: Vector3, variant: number)
    Remote:FireAllClients(key, position, variant)
end
```

```luau
-- Client: draw it locally
local Players = game:GetService("Players")
local Remote = game:GetService("ReplicatedStorage").Remotes.PlayEffect

Remote.OnClientEvent:Connect(function(key: string, position: Vector3, variant: number)
    local Effects = require(script.Parent.Effects)
    Effects.play(key, position, variant)
end)
```

Payload rules: effect key from a fixed table (never a raw asset id from the client), position
rounded to a small grid, variant an integer in range.

---

## Timing

Three timing sources, in order of preference:

1. **Animation markers** — `track:GetMarkerReachedSignal("Hit")`. Use when the effect must land
   on a specific frame of an attack or hatch animation. This is the only source that stays in
   sync when the animation speed changes.
2. **Tween completion** — `tween.Completed`. Use for staged sequences where each stage is a
   movement or fade.
3. **`task.delay`** — last resort. Fixed timeouts drift: if the animation is interrupted, the
   effect still fires. Prefer a signal.

```luau
-- Marker-driven effect (correct): fires when the frame is reached, whatever the speed.
local function onHit()
    Effects.play("hit.impact", targetPosition, 0)
end
track:GetMarkerReachedSignal("Hit"):Connect(onHit)
```

```luau
-- Time-driven effect (fragile): fires 0.35s after the swing started, even if the swing was cancelled.
task.delay(0.35, function()
    Effects.play("hit.impact", targetPosition, 0)
end)
```

Never use `wait()`. Use `task.wait()`.

---

## The effect module

One module owns the effect catalogue so the server, the HUD, and the pet system all call the same
entry point.

```luau
--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Effects = {}
Effects.__index = Effects

local EFFECTS_FOLDER = Instance.new("Folder")
EFFECTS_FOLDER.Name = "Effects"
EFFECTS_FOLDER.Parent = workspace

local TEMPLATES: { [string]: Instance } = {}

-- Templates are built once at load and cloned per play.
local function template(key: string): Instance
    local t = TEMPLATES[key]
    if t == nil then
        error(`no effect template: {key}`)
    end
    return t
end

function Effects.register(key: string, instance: Instance)
    instance.Name = key
    instance.Parent = EFFECTS_FOLDER
    TEMPLATES[key] = instance
end

--[[
    Play an effect at a world position.

    @param key      Registered effect key.
    @param position World position.
    @param variant  Integer variant index (seed for randomisation).
]]
function Effects.play(key: string, position: Vector3, variant: number)
    local t = template(key)
    local clone = t:Clone()
    clone.Parent = EFFECTS_FOLDER
    local root = clone:FindFirstChild("Root")
    if root and root:IsA("BasePart") then
        root.CFrame = CFrame.new(position)
    end

    for _, child in clone:GetDescendants() do
        if child:IsA("ParticleEmitter") then
            child.Rate = 0
            child:Emit(child:GetAttribute("BurstCount") or 20)
        end
    end

    -- Lifetime: longest particle life plus the sound, plus one second of slack.
    local lifetime = (clone:GetAttribute("Lifetime") or 2) + 1
    Debris:AddItem(clone, lifetime)
end

function Effects.getTemplate(key: string): Instance
    return template(key)
end

return setmetatable(Effects, { __index = Effects })
```

Rules the module enforces by construction: the effect key exists (a typo fails loudly at the
call site, not silently at the player), the effect is cloned (the template stays reusable), and
cleanup is a deadline (no leak if the caller forgets).

---

## One-shot emitters

Continuous emitters are for ambience. A hit, a hatch, a sparkle burst is a **one-shot**: set
`Rate = 0` and call `Emit(n)`. Continuous `Rate` on a one-shot effect leaves the emitter running
and leaking particles after the effect is over.

```luau
-- WRONG: the emitter keeps running forever after the "one" burst.
local emitter = Instance.new("ParticleEmitter")
emitter.Rate = 40
emitter.Parent = part

-- RIGHT: manual emission only.
local emitter = Instance.new("ParticleEmitter")
emitter.Rate = 0
emitter.Parent = part
emitter:Emit(30)
```

Before disabling or destroying an emitter, clear it. `Enabled = false` alone leaves the live
particles on screen; `:Clear()` removes them.

```luau
emitter.Enabled = false
emitter:Clear()   -- removes particles already in flight
emitter:Destroy()
```

Reset a pooled emitter the same way: `Enabled = false` + `:Clear()` on release, then
`Emit(n)` on the next use. A pool that never clears shows ghosts from the previous use.

**Texture rules.** Particle textures must be square and power-of-two (64, 128, 256). A non-square
texture stretches or leaves a border artefact. Flipbook animations need a square sheet whose
frames tile evenly; a 4×2 grid in a 512×256 sheet is not square and will not tile.

**Overdraw is the mobile bottleneck.** Every transparent particle is a full-screen-ish quad.
Budget the *number of transparent quads on screen*, not the number of particles per emitter.
Foliage cards, glass, and big soft glows cost more than the triangle counts suggest. Test on a
low-end phone, not a desktop.

---

## Admin and server events

Admin events are global, timed, and visible to every player. They fail when the effect is
per-player inconsistent or when the crowd cost is unbounded.

### Sequence

1. Server announces the event (state change, duration, effect key).
2. Server broadcasts the visual trigger; every client plays it locally.
3. Clients apply their own quality: low-end devices get a reduced variant.
4. Server ends the event and broadcasts the end so clients can clean up.

### Rules

- **One authoritative timer.** The server owns the start and the end. Clients never count down
  locally.
- **Variant, not divergence.** The payload carries a variant index; the client picks from a
  small set of pre-authored variants. Clients must not build their own effect.
- **Crowd budget.** A global event means *N players × effect cost*. A 60-particle burst per
  player at 60 players is 3,600 transparent quads. Scale the burst by player count, and cut the
  effect entirely on low-end clients.
- **End the event.** If the effect is a persistent object (light, beam, fog), broadcast the end
  and destroy it. Leaked global effects are the classic "my server got slower over time" bug.

```luau
-- Server: the event is a state change, not a visual call.
local EventState = require(script.Parent.EventState)

EventState.start("double_xp", 300, function()
    Remote:FireAllClients("event.double_xp", "event.start", 0)
end)

EventState.onEnd(function()
    Remote:FireAllClients("event.double_xp", "event.end", 0)
end)
```

```luau
-- Client: quality-scaled variant.
Remote.OnClientEvent:Connect(function(key: string, phase: string, variant: number)
    local quality = UserSettings().GameSettings.SavedQualityLevel
    local reduced = quality == Enum.SavedQualitySetting.Automatic
        and settings().Rendering.QualityLevel <= 3

    if phase == "event.start" then
        Effects.play(key, workspace.Glass.CFrame.Position, reduced and 1 or variant)
    else
        Effects.stop(key)
    end
end)
```

### Admin-event checklist

- Server-owned start and end, with an explicit end broadcast.
- Client-side playback only; the server never creates per-player cosmetics.
- Burst count scaled by player count and quality level.
- Persistent objects (lights, beams) destroyed on end.
- A screen-shake effect is local and short; never tie it to the server's camera.

---

## Egg hatching

The egg hatch is a three-act sequence: **shake → crack → reveal**. It is the most reused effect
in a simulator, and the easiest to get wrong: it must play on the client, it must be
interruptible, and it must look the same for every player.

### Timing table

| Act | Window | Visual | Sound |
| --- | --- | --- | --- |
| Shake | 0.0 – 1.2 s | Egg wobble (tween), small dust particles at the base | Low rattle loop, rising in pitch |
| Charge | 1.2 – 1.8 s | Glow ring grows, light intensity ramps, eggs shake harder | Rising chime, one per 0.2 s |
| Crack | 1.8 – 2.1 s | Crack decals flash, light pulses at the moment of the crack | Sharp crack, single hit |
| Burst | 2.1 – 2.4 s | Particle burst, flash, screen shake | Pop, then the reveal sting |
| Reveal | 2.4 s onward | Pet model appears, scales in, aura starts | Reveal sting, pet idle loop |

Total: ~2.4 s. Anything longer than 3 s gets skipped by impatient players; keep the reveal sting
short and let the pet's own effects carry the moment.

### Implementation

- The server decides **what** hatched (a pet id, a variant index) and broadcasts it.
- The client plays the sequence locally with tweens and markers.
- The pet is revealed from a **server-replicated model**; the client must not invent the pet.
- The sequence is cancellable: if the player leaves or the egg is destroyed mid-hatch, the
  tweens and emitters are cleaned up.

```luau
--!strict
local TweenService = game:GetService("TweenService")

local HATCH = {
    shake = 1.2,
    charge = 0.6,
    crack = 0.3,
    burst = 0.3,
}

local function hatch(egg: BasePart, petModel: Model, onDone: () -> ())
    -- 1. Shake
    local base = egg.CFrame
    local shake = TweenService:Create(egg, TweenInfo.new(HATCH.shake, Enum.EasingStyle.Sine,
        Enum.EasingDirection.InOut, 8, true), {
        Position = base.Position + Vector3.new(0, 0.08, 0),
        Rotation = base.Rotation * Vector3.new(0, 0, 1.5),
    })
    shake:Play()

    -- 2. Charge: light ramps with the shake
    local light = egg:FindFirstChildOfClass("PointLight")
    if light then
        TweenService:Create(light, TweenInfo.new(HATCH.shake, Enum.EasingStyle.Sine), {
            Brightness = 6,
            Range = 14,
        }):Play()
    end

    -- 3. Burst, then reveal
    shake.Completed:Once(function()
        Effects.play("egg.burst", egg.Position, 0)
        petModel.Parent = egg.Parent
        petModel.CFrame = egg.CFrame * CFrame.new(0, 1.2, 0)
        TweenService:Create(petModel, TweenInfo.new(0.25, Enum.EasingStyle.Back,
            Enum.EasingDirection.Out), {
            Size = petModel:GetPivot().Size * 0.6,
        }):Play()
        onDone()
    end)
end

return hatch
```

### Hatch rules

- The egg shakes, the **pet does not** — the pet appears at the burst, not before.
- The glow uses one light, ramped with a tween, destroyed with the egg.
- The reveal sting plays **after** the burst, not on top of it, so the two are legible.
- Rare results may add an extra beat (a second burst, a longer sting); keep it under 1 s.

---

## Pet effects

Pets are the most persistent cosmetics in a game: they follow the player for the whole session.
Their cost is paid every frame, not once.

| Effect | When | Implementation | Ceiling |
| --- | --- | --- | --- |
| Idle aura | Pet equipped, near the player | One `ParticleEmitter`, `Rate` 4–8, small, `LightEmission` 0.5 | ≤ 20 particles |
| Follow trail | Pet moving | `Trail` on the pet root, `Lifetime` 0.2–0.4 | ≤ 30 segments |
| Footstep puffs | Pet walking | Marker on the pet's walk animation, one-shot `Emit(4)` | ≤ 4 particles per step |
| Attack hit | Pet attack lands | Marker-driven burst + SFX at the hit frame | ≤ 30 particles |
| Equip / unequip | Player toggles the pet | Scale tween in, destroy on unequip | — |
| Evolution | Rare event | Full-screen tint tween + burst at the pet | ≤ 60 particles |

Rules:

- **One emitter per pet.** A pet that owns five emitters multiplies the cost by the number of
  pets. Pets share one emitter per effect type.
- **Distance culling.** Pets beyond ~60 studs do not need their aura. Toggle the emitter off.
- **No permanent lights.** A pet with a `PointLight` and `Shadows = true` costs every frame on
  every client. Use `Shadows = false`, or no light at all.
- **Aura is client-side.** The server replicates the pet model and its state; the client owns
  the cosmetic emitters.

```luau
-- Client: one shared aura, culled by distance.
local aura = Instance.new("ParticleEmitter")
aura.Rate = 6
aura.Lifetime = NumberRange.new(0.6, 1.0)
aura.Size = NumberSequence.new(0.2)
aura.Transparency = NumberSequence.new({ ColorSequenceKeypoint.new(0, 0.8) })
aura.LightEmission = 0.5
aura.Texture = "rbxasset://textures/particles/sparkles_main.dds"
aura.Parent = petRoot

local function updateAura(distance: number)
    aura.Enabled = distance < 60
end
```

### Pet-effect checklist

- One emitter per effect type per pet, shared where possible.
- Auras culled by distance.
- No shadow-casting lights.
- Hit effects driven by an animation marker, not a timer.
- Equipping and unequipping destroy every emitter the pet owned.

---

## Sound layer

Effects and sound are one decision. A silent effect reads as broken; a sound that fires before
the visual reads as mistimed.

- One sound cue per effect moment. Crack, burst, reveal are three separate assets, not one
  long file with a fade.
- Keep a table of asset ids next to the effect specs so a designer can swap a cue without
  touching logic.
- Spatial cues belong to the actor; global cues play in 2D.
- Match `PlaybackSpeed` to the animation speed; a swing at 1.4× speed with a 1.0× impact sound
  sounds late.
- Use the current audio stack (`AudioPlayer` + `AudioEmitter` + `Wire`); see
  `../audio/current-api.md` for the graph, distance attenuation, and the classic `Sound`
  fallback.

```luau
-- Client-side one-shot sound with the Audio API.
local function playCue(assetId: string, position: Vector3, volume: number)
    local player = Instance.new("AudioPlayer")
    player.Asset = assetId
    player.Volume = volume

    local emitter = Instance.new("AudioEmitter")
    emitter.Parent = workspace.CurrentCamera -- follow the listener for UI/global cues
    emitter:Destroy()

    player.Parent = emitter
    player:Play()
    player.Ended:Once(function()
        player:Destroy()
    end)
end
```

---

## Cost budget

Per screen, on a low-end phone, with the crowd present:

| Item | Budget |
| --- | --- |
| Transparent particle quads on screen | ≤ 400 |
| Active one-shot emitters | ≤ 20 |
| Continuous emitters | ≤ 10 |
| Active shadow-casting lights | 0 for cosmetics |
| Simultaneous sounds | ≤ 8 |
| Post-effects | 1 |

A global event multiplies the particle line by the player count. 20 players × 60 particles is
already over budget — reduce the burst or drop to a shared variant.

---

## Failure modes

| Symptom | Cause | Fix |
| --- | --- | --- |
| Effect plays twice for one event | Server and client both play it | Server announces, clients draw only |
| Effect fires after the animation was cancelled | `task.delay` timing | Signal-driven (marker or tween completion) |
| Particles linger after the effect | `Enabled = false` without `:Clear()` | Clear before disable or destroy |
| Ghost particles from a previous use | Pooled emitter not reset | Clear on release |
| Stretched particle sprites | Non-square texture | Square, power-of-two texture |
| Mobile frame drops during an event | Transparent overdraw × players | Scale burst by player count, cull by quality |
| Hatch looks different per player | Client picks its own variant | Server sends the variant index |
| Server gets slower over time | Global effect never destroyed | Broadcast the end, destroy the object |
| Pet aura costs the whole session | Emitter on every pet, no culling | Share emitters, cull by distance |

---

## Verification

- Play on a **phone** during a full event with a crowd. Frame time, not vibes.
- Watch for a full event cycle: the effect must end, not just look right at its peak.
- Check the console for orphan instances after 10 event cycles.
- Confirm two clients see the same variant and the same timing.
- Confirm a client that joins mid-event is not left with a stuck effect.

## Related

`references/animation/best-practices.md` (budgets, pooling),
`references/animation/particles-beams.md` (emitter and beam recipes),
`references/audio/current-api.md` (audio graph),
`references/ui/hud-and-tutorial.md` (result screen),
`references/rigs/remote-auth.md` (what a client may not decide).
