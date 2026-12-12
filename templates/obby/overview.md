<!-- origin: legacy-lessons -->
# Obby: Overview

> Obby genre: audience, scope, and architecture blueprint.
> Verify against current docs before relying on details.

## Genre Overview

**Core Loop:** Attempt > Fail > Learn > Succeed > Next Stage

The obby (obstacle course) genre is one of Roblox's most proven formats. Players navigate a sequence of increasingly difficult platforming challenges. Death resets the player to their last checkpoint, creating a tight feedback loop that drives engagement through mastery.

**Why Obbys Work:**
- Extremely low development cost — geometry-driven, minimal scripting
- High replay value via speedrun mechanics and stage counts
- Monetization is natural (skip stage, save progress, cosmetics)
- Easy to expand — adding stages is additive, not disruptive
- Broad audience appeal across all age groups

**Reference Games:**
- **Tower of Hell** — Procedurally generated tower obby, no checkpoints, competitive timer
- **Mega Easy Obby** — 2000+ stages, casual difficulty, heavy monetization through skips
- **Escape Room Obby** — Themed worlds with puzzle-obby hybrid stages

**Typical Metrics:**
- Session length: 15-45 minutes
- D1 retention target: 30-40%
- Monetization: skip stages, checkpoint saves, cosmetics, VIP areas

---

## Architecture Blueprint

```text
StarterPlayer/
  StarterPlayerScripts/
    TimerClient.client.luau        -- HUD timer display and sync
    CheckpointUI.client.luau       -- Checkpoint notification popups

ServerScriptService/
  StageManager.server.luau         -- Stage progression, unlocking, completion
  CheckpointSystem.server.luau     -- Checkpoint saving, respawn logic
  ObstacleManager.server.luau      -- Obstacle behavior (kill bricks, moving platforms, etc.)
  TimerSystem.server.luau          -- Speedrun timing per stage and overall
  LeaderboardManager.server.luau   -- OrderedDataStore for fastest times

ReplicatedStorage/
  SharedTypes.luau                 -- Type definitions for stage/checkpoint data
  StageConfig.luau                 -- Stage metadata (name, theme, difficulty, order)

Workspace/
  Stages/
    Stage_1/
      Obstacles/                   -- Kill bricks, moving platforms, etc.
      Checkpoints/                 -- Checkpoint parts (named Checkpoint_1, Checkpoint_2, ...)
      StageClear/                  -- Part that triggers stage completion
    Stage_2/
    ...
```

### Key Modules

| Module | Responsibility |
|---|---|
| **StageManager** | Tracks which stage each player is on, handles unlocking the next stage upon completion, persists progress via DataStore |
| **CheckpointSystem** | Detects checkpoint touches, saves last checkpoint per player, handles respawn positioning on death |
| **ObstacleManager** | Drives all obstacle behaviors — kill bricks, moving platforms, disappearing blocks, spinners, conveyors |
| **TimerSystem** | Tracks elapsed time per stage and overall run, syncs to client for GUI display |
| **LeaderboardManager** | Reads/writes fastest completion times to OrderedDataStore, surfaces top times on in-game leaderboards |

---
