<!-- origin: legacy-lessons -->
# Animation and VFX: Sound Camera

> Sound design, spatial audio, and camera shake/FOV effects.
> Classic `Sound` recipes below; for the modular audio graph, distance attenuation, effects, and
> voice, start with `../audio/current-api.md`.

## Sound Design

### Which audio system

Two coexist: the classic **`Sound`** (one object, parented to a part or `SoundService`, routed
through `SoundGroup`s) and the **Audio API** (`AudioPlayer` → `Wire` → `AudioEmitter`/`AudioListener`
→ `Wire` → `AudioDeviceOutput`). `Sound` is fine for simple SFX and existing code; use the Audio API
when you need mixing graphs, effect objects, analyzers, voice processing, or TTS.

Rules that apply to both:
- `ContentProvider:PreloadAsync({...})` the sounds you need at join; not everything.
- Start client-side audio for UI and local feedback; the server plays only sounds everyone must hear.
- Destroy or pool one-shots — a `Sound` per shot with no `Ended` cleanup is a leak.
- Always give the player Music and SFX volume controls (`SoundGroup.Volume` or `AudioFader`).

### Sound Objects

```luau
local sound = Instance.new("Sound")
sound.SoundId = "rbxassetid://111222333"
sound.Volume = 0.8            -- 0 to 10
sound.PlaybackSpeed = 1       -- 0.5 = half speed, 2 = double speed
sound.Looped = false
sound.RollOffMode = Enum.RollOffMode.InverseTapered
sound.RollOffMaxDistance = 100
sound.RollOffMinDistance = 10
sound.Parent = somePart       -- positional audio: parent to a Part
sound:Play()
```

### SoundService for Global/Ambient Audio

```luau
local SoundService = game:GetService("SoundService")

-- Ambient music (non-positional, parent to SoundService or a ScreenGui)
local bgm = Instance.new("Sound")
bgm.SoundId = "rbxassetid://444555666"
bgm.Volume = 0.3
bgm.Looped = true
bgm.Parent = SoundService
bgm:Play()
```

### Positional Audio

Parent a `Sound` to a `Part` in the workspace. The engine automatically applies 3D rolloff based on `RollOffMinDistance`, `RollOffMaxDistance`, and `RollOffMode`.

```luau
-- Waterfall ambient sound
local waterSound = Instance.new("Sound")
waterSound.SoundId = "rbxassetid://777888999"
waterSound.Volume = 1
waterSound.Looped = true
waterSound.RollOffMode = Enum.RollOffMode.InverseTapered
waterSound.RollOffMinDistance = 10
waterSound.RollOffMaxDistance = 80
waterSound.Parent = workspace.Waterfall.MainPart
waterSound:Play()
```

### SoundGroup for Volume Control

`SoundGroup` lets you control volume for categories of sounds (SFX, Music, Ambient) from one place, which is ideal for settings menus.

```luau
local sfxGroup = Instance.new("SoundGroup")
sfxGroup.Name = "SFX"
sfxGroup.Volume = 1
sfxGroup.Parent = SoundService

local musicGroup = Instance.new("SoundGroup")
musicGroup.Name = "Music"
musicGroup.Volume = 0.5
musicGroup.Parent = SoundService

-- Assign sounds to groups
hitSound.SoundGroup = sfxGroup
bgm.SoundGroup = musicGroup

-- Player adjusts SFX volume:
sfxGroup.Volume = 0.3  -- all SFX sounds update
```

### Triggering Sounds with Animation Events

Sync to an animation **marker**, not a timer. Replace the `task.wait` guesses with a marker named in
the Animation Editor; the marker fires on the frame regardless of playback speed.
```luau
-- Sync a footstep sound to walk animation markers
walkTrack:GetMarkerReachedSignal("Footstep"):Connect(function()
    local footstep = Instance.new("Sound")
    footstep.SoundId = "rbxassetid://112233445"
    footstep.Volume = 0.5
    footstep.PlaybackSpeed = 0.9 + math.random() * 0.2  -- slight variation
    footstep.Parent = character.HumanoidRootPart
    footstep:Play()
    footstep.Ended:Connect(function()
        footstep:Destroy()
    end)
end)
```

---

## Camera Effects

### Camera Shake

```luau
local camera = workspace.CurrentCamera
local RunService = game:GetService("RunService")

local function shakeCamera(intensity: number, duration: number)
    local elapsed = 0
    local originalCFrame = camera.CFrame
    local connection: RBXScriptConnection

    connection = RunService.RenderStepped:Connect(function(dt: number)
        elapsed += dt
        if elapsed >= duration then
            connection:Disconnect()
            -- Camera returns to normal since CameraType is usually
            -- "Custom" (player-controlled)
            return
        end

        local progress = 1 - (elapsed / duration)  -- decay over time
        local shakeX = (math.random() - 0.5) * 2 * intensity * progress
        local shakeY = (math.random() - 0.5) * 2 * intensity * progress
        local shakeZ = (math.random() - 0.5) * 2 * intensity * progress

        camera.CFrame = camera.CFrame * CFrame.new(shakeX, shakeY, shakeZ)
    end)
end

-- Usage: moderate shake for 0.3 seconds
shakeCamera(0.5, 0.3)
```

### Zoom Effect

```luau
local TweenService = game:GetService("TweenService")
local camera = workspace.CurrentCamera

local function zoomCamera(targetFOV: number, duration: number)
    local tween = TweenService:Create(camera, TweenInfo.new(duration, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
        FieldOfView = targetFOV,
    })
    tween:Play()
    return tween
end

-- Zoom in for dramatic moment
local zoomIn = zoomCamera(40, 0.5)
zoomIn.Completed:Connect(function()
    task.wait(1)
    zoomCamera(70, 0.8)  -- zoom back to normal
end)
```

### Focus / CFrame Lerp

```luau
local function focusOnPoint(targetCFrame: CFrame, duration: number)
    camera.CameraType = Enum.CameraType.Scriptable

    local startCFrame = camera.CFrame
    local elapsed = 0
    local connection: RBXScriptConnection

    connection = RunService.RenderStepped:Connect(function(dt: number)
        elapsed += dt
        local alpha = math.clamp(elapsed / duration, 0, 1)
        -- Smooth step for natural feel
        local smoothAlpha = alpha * alpha * (3 - 2 * alpha)
        camera.CFrame = startCFrame:Lerp(targetCFrame, smoothAlpha)

        if alpha >= 1 then
            connection:Disconnect()
        end
    end)
end
```

### Cutscene Waypoint System

```luau
type CutsceneWaypoint = {
    cframe: CFrame,
    duration: number,
    easingStyle: Enum.EasingStyle?,
    holdTime: number?,  -- pause at this point before moving on
}

local function playCutscene(waypoints: { CutsceneWaypoint })
    camera.CameraType = Enum.CameraType.Scriptable

    for i, waypoint in waypoints do
        local style = waypoint.easingStyle or Enum.EasingStyle.Quad
        local info = TweenInfo.new(waypoint.duration, style, Enum.EasingDirection.InOut)

        local tween = TweenService:Create(camera, info, {
            CFrame = waypoint.cframe,
        })
        tween:Play()
        tween.Completed:Wait()

        if waypoint.holdTime and waypoint.holdTime > 0 then
            task.wait(waypoint.holdTime)
        end
    end

    -- Return camera control to player
    camera.CameraType = Enum.CameraType.Custom
end

-- Usage
playCutscene({
    { cframe = CFrame.new(0, 50, 0) * CFrame.Angles(math.rad(-90), 0, 0), duration = 2, holdTime = 1 },
    { cframe = CFrame.new(20, 10, 20) * CFrame.lookAt(Vector3.new(20, 10, 20), Vector3.zero), duration = 3 },
    { cframe = camera.CFrame, duration = 1.5, easingStyle = Enum.EasingStyle.Sine },
})
```

---
