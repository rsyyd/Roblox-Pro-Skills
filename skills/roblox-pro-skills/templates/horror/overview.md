<!-- origin: legacy-lessons -->
# Horror: Overview

> Horror genre: audience, scope, and architecture blueprint.
> Verify against current docs before relying on details.

## Genre Overview

**Core Experience Loop:** Explore --> Tension Builds --> Scare --> Survive

Horror games on Roblox succeed when atmosphere dominates every design decision. The player should feel uneasy before anything dangerous actually happens. Sound design, lighting, and pacing are more important than complex mechanics.

**Design Pillars:**
- **Atmosphere is everything.** Darkness, fog, ambient drones, and environmental storytelling create dread without a single jumpscare.
- **Vulnerability drives tension.** The player must feel underpowered — limited light, no weapons, restricted movement.
- **Pacing controls fear.** Long stretches of quiet make sudden events devastating. Never spam scares.
- **Mystery sustains engagement.** Unanswered questions ("What happened here?") pull players deeper than action alone.

**Reference Games:**
- **Doors** — Procedural rooms, distinct monster behaviors, learn-or-die pattern recognition.
- **The Mimic** — Narrative-driven chapters, Japanese horror aesthetics, puzzle-gated progression.
- **Apeirophobia** — Liminal spaces, environmental horror, backrooms-inspired level design.
- **Identity Fraud** — Maze exploration, NPC imposters, social deduction elements.

---

## Architecture Blueprint

```text
StarterPlayerScripts/
  HorrorClient/
    AtmosphereController.luau      -- Lighting/fog transitions on the client
    FlashlightController.luau      -- Toggle, battery UI, light attachment
    JumpscareController.luau       -- Camera takeover, sound stingers, screen flash
    SoundController.luau           -- Ambient loops, positional audio, stingers
    UIController.luau              -- Battery meter, inventory, interaction prompts

ServerScriptService/
  HorrorServer/
    MonsterAI.luau                 -- State machine: Dormant/Patrol/Alert/Chase/Kill
    EventSequencer.luau            -- Proximity/progress-triggered scripted events
    DoorKeySystem.luau             -- Locked doors, key items, inventory tracking
    ProgressionManager.luau        -- Room/level advancement, difficulty scaling
    GameManager.luau               -- Round lifecycle, player spawning, win/loss

ReplicatedStorage/
  HorrorShared/
    Config.luau                    -- Tuning constants (speeds, timers, thresholds)
    Types.luau                     -- Type definitions for shared data
    Remotes/                       -- RemoteEvents and RemoteFunctions
      AtmosphereRemote.luau
      JumpscareRemote.luau
      FlashlightRemote.luau
      MonsterRemote.luau
```

**Key Modules:**

| Module | Responsibility | Runs On |
|---|---|---|
| AtmosphereManager | Dynamic lighting, fog, color correction transitions | Client |
| MonsterAI | Enemy state machine, pathfinding, line of sight | Server |
| EventSequencer | Trigger scripted horror events by proximity/progress | Server |
| JumpscareSystem | Camera control, scare visuals, sound stingers | Client |
| SoundManager | Ambient loops, positional audio, dynamic mixing | Client |
| FlashlightSystem | Light attachment, battery drain, toggle, pickups | Client + Server |
| DoorKeySystem | Locked doors, key inventory, unlock logic | Server |

---
