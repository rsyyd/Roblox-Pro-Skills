<!-- origin: legacy-lessons -->
# Animation and VFX: Character Animation

> Loading, playing, and blending animations; Animator vs AnimationController.
> Verify against current docs before relying on details.

## Overview

Load this reference when working on:

- Character or NPC animations (idle, walk, attack, emotes)
- Particle effects (fire, smoke, sparkles, magic, weather)
- Beams and trails (lasers, sword swings, magic projectiles)
- TweenService-driven visual feedback (hit flashes, pulses, transitions)
- Lighting and post-processing (mood, atmosphere, glow)
- Sound design and positional audio
- Camera effects (shake, zoom, cutscenes)
- General visual polish and juice

---

## Character Animation

### Animator Service on Humanoid

Every `Humanoid` has (or should have) an `Animator` child. The `Animator` is the engine that plays, blends, and prioritizes animation tracks on a character rig.

```luau
local character = player.Character or player.CharacterAdded:Wait()
local humanoid = character:WaitForChild("Humanoid")
local animator = humanoid:FindFirstChildOfClass("Animator")
    or humanoid:WaitForChild("Animator")
```

### Loading and Playing Animations

```luau
-- 1. Create an Animation instance with the asset ID
local slashAnim = Instance.new("Animation")
slashAnim.AnimationId = "rbxassetid://123456789"

-- 2. Load it through the Animator (returns an AnimationTrack)
local slashTrack = animator:LoadAnimation(slashAnim)

-- 3. Play / Stop
slashTrack:Play()
-- Optional fade time and weight
slashTrack:Play(0.2)          -- 0.2s fade-in
slashTrack:Stop(0.3)          -- 0.3s fade-out

-- 4. Adjust speed at runtime
slashTrack:AdjustSpeed(1.5)   -- 1.5x playback
slashTrack:AdjustWeight(0.8)  -- 80% blend weight
```

### Animation Priorities

Priorities determine which animation wins when multiple tracks affect the same joints. Higher priority overrides lower.

| Priority                              | Use Case                           |
| ------------------------------------- | ---------------------------------- |
| `Enum.AnimationPriority.Core`         | Internal Roblox (avoid overriding) |
| `Enum.AnimationPriority.Idle`         | Breathing, idle sway               |
| `Enum.AnimationPriority.Movement`     | Walk, run, jump, fall              |
| `Enum.AnimationPriority.Action`       | Attack, interact, emote            |
| `Enum.AnimationPriority.Action2`      | Higher-priority actions            |
| `Enum.AnimationPriority.Action3`      | Even higher-priority actions       |
| `Enum.AnimationPriority.Action4`      | Highest action tier                |

Order matters: `Core < Idle < Movement < Action < Action2 < Action3 < Action4`. Set `Priority`
explicitly on every track you load; the default (`Idle`) silently loses to the `Animate` script's
walk and runs at the wrong weight.

```luau
slashTrack.Priority = Enum.AnimationPriority.Action
```

### Cost and loading

- `animator:LoadAnimation(anim)` can yield the first time it loads an asset. Load at spawn (or on
  `CharacterAdded`), not inside an attack handler — a yield mid-combo reads as input lag.
- There is a per-`Animator` track cap. Reuse tracks; don't `LoadAnimation` on every action.
- `ContentProvider:PreloadAsync({animation})` preloads the asset so the first play does not hitch.
- Update the `AnimationId`/`Priority` on `CharacterAdded`; a track loaded against the old character
  is dead once the character respawns.
- The asset must be owned by (or shared with) the experience owner, or it silently fails to play in
  live servers.
- **Where to play**: the local player's own character on the client (replicates through its
  `Animator`); NPCs on the server, or on clients for purely cosmetic high-count NPCs. Gameplay
  outcomes (damage, currency) stay server-validated regardless of where the animation plays.

### MarkerReachedSignal

Animation events let you fire logic at exact frames inside an animation (set markers in the Animation Editor). This is the only timing source that stays in sync when animation speed changes — never replace it with `task.wait`.

```luau
slashTrack:GetMarkerReachedSignal("HitFrame"):Connect(function(paramValue: string)
    -- Spawn hitbox, play sound, emit particles, etc.
    print("Hit frame reached!", paramValue)
end)
```

Track events: `track.Stopped` (stopped or interrupted), `track.Ended` (reached its end naturally),
`track:GetMarkerReachedSignal(name)` (marker). `KeyframeReached` is superseded by markers.

### Blending Between Animations

Roblox automatically blends overlapping tracks based on priority and weight. To cross-fade manually:

```luau
local walkTrack = animator:LoadAnimation(walkAnim)
local runTrack  = animator:LoadAnimation(runAnim)

walkTrack:Play(0.2)

-- Later, cross-fade to run
walkTrack:Stop(0.3)
runTrack:Play(0.3)
```

For partial-body layering (e.g., upper body attack while legs run), set different priorities and ensure the lower-priority animation only drives lower body joints.

---

## AnimationController

Use `AnimationController` for anything that is NOT a `Humanoid` -- props, doors, creatures with custom rigs, cutscene actors, etc.

```luau
local model = workspace.DragonNPC
local animController = Instance.new("AnimationController")
animController.Parent = model

local flyAnim = Instance.new("Animation")
flyAnim.AnimationId = "rbxassetid://987654321"

local flyTrack = animController:LoadAnimation(flyAnim)
flyTrack.Looped = true
flyTrack:Play()
```

### Custom Rigs

- The model needs `Motor6D` joints connecting its parts, just like a character rig.
- Root part should be the `PrimaryPart` of the model.
- Animations are authored in the Animation Editor against this rig, then exported.

### Attaching to Models

```luau
-- Typical setup for an animated NPC without Humanoid
local npc = Instance.new("Model")
npc.Name = "CrystalGolem"

local rootPart = Instance.new("Part")
rootPart.Name = "HumanoidRootPart" -- convention for animation rigs
rootPart.Anchored = false
rootPart.Parent = npc
npc.PrimaryPart = rootPart

local animController = Instance.new("AnimationController")
animController.Parent = npc

-- Add Motor6D joints, mesh parts, then load animations
```

---
