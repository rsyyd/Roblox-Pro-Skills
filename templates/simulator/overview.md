<!-- origin: legacy-lessons -->
# Simulator: Overview

> Simulator genre: audience, scope, and architecture blueprint.
> Verify against current docs before relying on details.

## Genre Overview

**Load this template when:** Building a simulator-genre Roblox game (collect, upgrade, unlock, prestige).

### The Core Loop

Simulators are the highest-grossing and most-played genre on Roblox. Every simulator follows a tightly coupled feedback loop:

```text
COLLECT --> UPGRADE --> UNLOCK ZONES --> PRESTIGE/REBIRTH
   ^                                          |
   |__________________________________________|
        (reset with permanent multiplier)
```

1. **Collect** -- The player taps, clicks, or auto-collects a resource (coins, gems, fruit, honey, fish). This is the atomic action repeated thousands of times per session.
2. **Upgrade** -- Collected currency buys permanent multipliers (click power, auto-collect speed, luck, storage capacity). Each upgrade makes collecting faster.
3. **Unlock Zones** -- Currency thresholds gate new areas. Each zone has better resource nodes, rarer pets, and higher yields. Zones create visible goals on the horizon.
4. **Prestige/Rebirth** -- The player resets most progress in exchange for a permanent multiplier that stacks across rebirths. This extends the game's lifespan by orders of magnitude.

### Why Simulators Are Addictive

- **Numbers going up** -- Humans are wired to enjoy watching quantities grow. The bigger the numbers, the more dopamine. Start at 1 coin/tap and scale to millions.
- **Collection completionism** -- Pet indexes, badge walls, zone completion percentages. Players want to fill every slot.
- **Visible progression** -- New zones, bigger pets, flashier effects. Every session should feel like a step forward.
- **Social comparison** -- Leaderboards, rare pets displayed overhead, exclusive zones. Players flex on each other.
- **Idle accumulation** -- Auto-collect and offline rewards ensure the player always has something waiting when they return.

### Reference Games

| Game | Notable Mechanic |
|---|---|
| **Pet Simulator 99** | Massive pet collection with merging, enchanting, and tiered rarity. Eggs with visible odds. |
| **Bee Swarm Simulator** | Deep progression with unique bee abilities, quests, and zone-gated content. |
| **Blox Fruits** | Action-combat hybrid with fruit collection, leveling, and zone progression across seas. |
| **Anime Defenders** | Tower defense + simulator hybrid with unit gacha, upgrading, and wave-based progression. |
| **Muscle Legends** | Classic click-to-grow with rebirths, pets, and zone unlocks. |

---

## Architecture Blueprint

Build on the base scaffold from `templates/game-project/structure.md`. The following extends it with simulator-specific modules.

### Folder Structure

```text
game
+-- ServerScriptService
|   +-- Main.server.lua                  -- Bootstrapper: requires and inits all services
|   +-- Services/
|   |   +-- CollectionService.lua        -- Resource node spawning, collection logic, multiplier application
|   |   +-- PetService.lua               -- Egg hatching, pet inventory, equip/unequip, leveling, merging
|   |   +-- ZoneService.lua              -- Zone unlock checks, zone gates, zone-specific resource tables
|   |   +-- UpgradeService.lua           -- Permanent upgrade purchases, multiplier calculations
|   |   +-- PrestigeService.lua          -- Rebirth logic, requirement checks, permanent multiplier grants
|   |   +-- ShopService.lua              -- GamePass/DevProduct handling, shop validation
|   |   +-- DataService.lua              -- ProfileService/ProfileStore wrapper for player data
|   |   +-- LeaderboardService.lua       -- Global leaderboards (rebirths, total collected, rarest pet)
|   +-- Components/
|       +-- ResourceNode.lua             -- Server-side resource node behavior (respawn, depletion)
|       +-- ZoneGate.lua                 -- Zone entry validation, teleportation
+-- ServerStorage
|   +-- Assets/
|   |   +-- Pets/                        -- Pet models (Common/ Uncommon/ Rare/ Epic/ Legendary/)
|   |   +-- Eggs/                        -- Egg models per zone
|   |   +-- ResourceNodes/              -- Resource node models per zone
|   |   +-- Zones/                       -- Zone map chunks (streamed on demand)
|   +-- Modules/
|       +-- DataSchema.lua               -- Player data shape, defaults, migrations
|       +-- PetDefinitions.lua           -- All pet stats, rarity, zone availability
|       +-- UpgradeDefinitions.lua       -- Upgrade costs, multipliers, max levels
|       +-- ZoneDefinitions.lua          -- Zone unlock costs, resource tables, spawn configs
+-- ReplicatedStorage
|   +-- Remotes/
|   |   +-- CollectResource (RemoteEvent)
|   |   +-- HatchEgg (RemoteEvent)
|   |   +-- EquipPet (RemoteEvent)
|   |   +-- UnequipPet (RemoteEvent)
|   |   +-- BuyUpgrade (RemoteEvent)
|   |   +-- Prestige (RemoteEvent)
|   |   +-- UnlockZone (RemoteEvent)
|   |   +-- GetPlayerData (RemoteFunction)
|   +-- Modules/
|   |   +-- Constants.lua                -- Shared constants (max pets equipped, max storage, rarity colors)
|   |   +-- Types.lua                    -- Shared type definitions
|   |   +-- FormatNumber.lua             -- Number abbreviation (1.2M, 3.4B, 5.6T)
|   +-- Assets/
|       +-- Effects/                     -- Collection particles, hatch animations, prestige VFX
|       +-- UI/                          -- Shared UI prefabs
+-- StarterGui
|   +-- HUD (ScreenGui)
|   |   +-- CurrencyDisplay.Frame       -- Shows coins, gems, rebirth count
|   |   +-- CollectionCounter.Frame     -- Floating +coin text
|   +-- PetMenu (ScreenGui)             -- Pet inventory grid, equip/unequip, pet details
|   +-- ShopMenu (ScreenGui)            -- Upgrades, eggs, GamePasses, DevProducts
|   +-- ZoneMenu (ScreenGui)            -- Zone map with unlock status
|   +-- PrestigeMenu (ScreenGui)        -- Rebirth confirmation, multiplier preview
|   +-- Controllers/
|       +-- HUDController.client.lua
|       +-- PetMenuController.client.lua
|       +-- ShopController.client.lua
|       +-- CollectionController.client.lua  -- Click/tap detection, VFX triggers
+-- StarterPlayer
|   +-- StarterPlayerScripts/
|       +-- ClientMain.client.lua        -- Client bootstrapper
|       +-- Controllers/
|           +-- InputController.lua      -- Click/tap input handling
|           +-- CameraController.lua     -- Zone-aware camera
|           +-- PetDisplayController.lua -- Render equipped pets following player
+-- Workspace
    +-- Zones/
    |   +-- Zone1_Grasslands/
    |   |   +-- ResourceNodes/           -- Folder of clickable resource parts
    |   |   +-- EggStation.Model         -- Where players hatch eggs
    |   |   +-- ZoneGate_Zone2.Model     -- Gate to next zone
    |   +-- Zone2_Desert/
    |   +-- Zone3_Arctic/
    |   +-- Zone4_Volcano/
    |   +-- Zone5_Space/
    +-- Spawn/
```

### Key Module Responsibilities

| Module | Side | Responsibility |
|---|---|---|
| `CollectionService` | Server | Validates collection requests, applies multipliers, awards currency |
| `PetService` | Server | Hatches eggs with weighted RNG, manages pet inventory, equip slots, leveling |
| `ZoneService` | Server | Validates zone unlock purchases, manages zone gates, tracks unlocked zones |
| `UpgradeService` | Server | Validates upgrade purchases, calculates composite multiplier |
| `PrestigeService` | Server | Validates prestige requirements, resets progress, applies permanent multiplier |
| `ShopService` | Server | Handles GamePass/DevProduct purchases, currency packs |
| `DataService` | Server | ProfileService wrapper for save/load, session locking, data migrations |
| `CollectionController` | Client | Detects clicks/taps on resource nodes, fires RemoteEvent, plays VFX |
| `PetDisplayController` | Client | Renders equipped pets following the player character |

---
