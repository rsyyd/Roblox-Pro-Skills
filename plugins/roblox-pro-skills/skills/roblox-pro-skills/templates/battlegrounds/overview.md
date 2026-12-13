<!-- origin: legacy-lessons -->
# Battlegrounds: Overview

> Battlegrounds/BR genre: audience, scope, and architecture blueprint.
> Verify against current docs before relying on details.

## Genre Overview

**Core Loop:** Drop --> Loot --> Survive --> Fight --> Win

Players deploy from a high point above the map, choose a landing spot, scavenge for weapons
and items, and fight to be the last player (or squad) standing while a shrinking safe zone
forces encounters.

**Key Pillars:**
- **Tension Curve** — Early game is looting and positioning; mid game is rotating to safe zone;
  late game is intense close-quarters combat.
- **Fair Starts** — Everyone drops with nothing. No permanent power advantages.
- **Emergent Gameplay** — Random loot placement and zone movement ensure no two matches feel the same.
- **High Stakes** — One life per match. Elimination is permanent (spectate or return to lobby).

**Roblox Examples:**
- BIG Paintball (arena variant with respawns, but loot/loadout loop applies)
- Arsenal (fast-paced weapon rotation, arena BR hybrid)
- Island Royale (classic BR format on Roblox)

**Typical Match Flow:**
1. Players gather in lobby while queue fills (30-60s)
2. Countdown begins once minimum player count reached
3. All players teleport to drop vehicle/sky platform
4. Free-fall with parachute to choose landing spot
5. Loot weapons, armor, consumables from spawn points
6. Storm/zone begins shrinking on a timer
7. Players eliminate each other; eliminated players spectate
8. Last player/squad alive wins
9. XP/rewards distributed, return to lobby

---

## Architecture Blueprint

```text
ServerScriptService/
  BattleRoyale/
    MatchManager.lua          -- State machine, round lifecycle
    StormSystem.lua           -- Zone shrink logic, damage ticks
    LootSpawner.lua           -- Item distribution across map
    EliminationTracker.lua    -- Kill feed, placements, stats
    DropSystem.lua            -- Sky deploy, parachute, landing
    SpectatorSystem.lua       -- Camera follow on elimination
    WeaponManager.lua         -- Weapon stats, rarity scaling
    InventoryManager.lua      -- Per-match inventory (not persistent)
    AntiCheat.lua             -- Server-side hit validation

ReplicatedStorage/
  BattleRoyale/
    Config.lua                -- Match settings, zone timings, loot tables
    WeaponDefs.lua            -- Weapon definitions and rarity stats
    Remotes/                  -- Folder of RemoteEvents/RemoteFunctions
      MatchState.lua          -- Replicate match phase to clients
      ZoneUpdate.lua          -- Broadcast zone position/radius
      KillFeed.lua            -- Broadcast eliminations
      SpectatorTarget.lua     -- Spectator camera target changes
      DropInput.lua           -- Player deploy/parachute input

StarterPlayerScripts/
  BattleRoyale/
    HUDController.lua         -- Health, kill count, alive count, zone timer
    MinimapController.lua     -- Minimap with zone overlay
    SpectatorController.lua   -- Spectator camera input
    DropController.lua        -- Parachute input and camera during drop
    LootPickupUI.lua          -- Proximity prompts for item pickup

StarterGui/
  BattleRoyaleHUD/
    KillFeed.gui              -- Kill feed overlay
    Minimap.gui               -- Minimap with storm circle
    MatchInfo.gui             -- Alive count, placement, zone timer
    Inventory.gui             -- Current loadout display
    VictoryScreen.gui         -- Winner announcement
    SpectatorHUD.gui          -- Spectating player info
```

**Module Responsibilities:**

| Module | Responsibility | Runs On |
|---|---|---|
| MatchManager | State machine, phase transitions, win detection | Server |
| StormSystem | Zone center, radius, shrink schedule, damage ticks | Server |
| LootSpawner | Place weapons/items at spawn points on match start | Server |
| EliminationTracker | Kill credit, placement tracking, kill feed broadcasts | Server |
| DropSystem | Sky teleport, free-fall physics, parachute deploy | Server + Client |
| SpectatorSystem | Camera assignment on elimination, player cycling | Server + Client |
| WeaponManager | Damage calculation, rarity stat scaling, hit validation | Server |
| InventoryManager | Per-match loadout, pickup/drop, ammo tracking | Server |

---
