<!-- origin: legacy-lessons -->
# RPG: Overview

> RPG genre: audience, scope, and architecture blueprint.
> Verify against current docs before relying on details.

## Genre Overview

**Core Loop:** Quest → Fight → Loot → Level Up → Explore New Area

The RPG genre revolves around character progression. Players accept quests from NPCs, battle enemies to earn XP and loot, level up to grow stronger, allocate stat points, and unlock new zones with tougher challenges and better rewards. A compelling RPG hooks players through a steady drip of meaningful upgrades and narrative context for every action.

**Reference Games:**
- **Blox Fruits** — Devil-fruit combat powers, open-world zones gated by level, boss fights, grinding loops
- **Vesteria** — Classic MMORPG structure with classes, skill trees, party dungeons, and a quest-driven storyline

**Key Pillars:**
1. **Progression** — Every session should feel like forward movement (XP, gear, story)
2. **Choice** — Stat allocation, skill trees, gear loadouts, quest branching
3. **Exploration** — Level-gated zones that reward curiosity
4. **Combat** — Skill-based fights with stat-influenced outcomes

---

## Architecture Blueprint

```text
ServerScriptService/
  ├── CharacterStatsService.lua    -- HP, MP, STR, DEF, SPD, Level, XP, stat points
  ├── QuestService.lua             -- Quest accept/track/complete/reward pipeline
  ├── NPCService.lua               -- NPC spawning, AI state machine, loot drops
  ├── DialogService.lua            -- Dialog sequences, choice trees, quest giver hooks
  ├── ZoneService.lua              -- Zone definitions, level gates, streaming control
  └── CombatService.lua            -- Damage calculation, hit detection, cooldowns

ReplicatedStorage/
  ├── Modules/
  │   ├── CharacterStats.lua       -- Shared stat definitions and formulas
  │   ├── QuestDefinitions.lua     -- Quest data tables (objectives, rewards)
  │   ├── NPCDefinitions.lua       -- NPC stat blocks, spawn configs
  │   ├── DialogTrees.lua          -- Dialog node graphs
  │   ├── SkillTreeData.lua        -- Skill tree layouts and costs
  │   └── ZoneDefinitions.lua      -- Zone metadata (level range, enemies, resources)
  ├── Remotes/
  │   ├── StatsRemotes.lua         -- AllocateStat, GetStats
  │   ├── QuestRemotes.lua         -- AcceptQuest, CompleteQuest, GetActiveQuests
  │   ├── DialogRemotes.lua        -- StartDialog, SelectChoice
  │   └── ZoneRemotes.lua          -- RequestZoneEntry
  └── Types/
      └── RPGTypes.lua             -- Shared type definitions

StarterPlayerScripts/
  ├── StatsController.lua          -- Client-side stat display, stat allocation UI
  ├── QuestController.lua          -- Quest tracker HUD, objective markers
  ├── DialogController.lua         -- Dialog box UI, choice buttons
  └── ZoneController.lua           -- Zone transition effects, minimap

StarterGui/
  ├── StatsHUD/                    -- HP/MP bars, level indicator
  ├── QuestTracker/                -- Active quest objectives
  ├── DialogBox/                   -- NPC conversation window
  ├── InventoryUI/                 -- Gear and items
  └── SkillTreeUI/                 -- Skill tree allocation panel
```

**Key Modules:**

| Module | Responsibility |
|---|---|
| **CharacterStats** | Manages HP, MaxHP, MP, STR, DEF, SPD, Level, XP, StatPoints. All mutations server-side. |
| **QuestManager** | Tracks quest state per player: available, active, completed. Validates objective progress. |
| **NPCSystem** | Spawns NPCs from spawn points. Runs AI state machines. Handles death and loot drops. |
| **DialogManager** | Drives NPC conversations. Supports linear sequences and branching choice nodes. |
| **ZoneManager** | Enforces level requirements for zone entry. Manages zone streaming and transitions. |
| **SkillTree** | Skill point allocation, prerequisite checking, ability unlocking. |

---
