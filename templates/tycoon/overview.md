<!-- origin: legacy-lessons -->
# Tycoon: Overview

> Tycoon genre: audience, scope, and architecture blueprint.
> Verify against current docs before relying on details.

## Genre Overview

**Load this template when:** Building a tycoon-style game where players earn currency, purchase buildings/machines, and expand a personal base.

### Core Loop

```text
Earn --> Purchase --> Build --> Automate --> Expand --> (Prestige)
```

1. **Earn** -- Currency flows in from droppers (active) and buildings (passive).
2. **Purchase** -- Player steps on button pads to buy new structures.
3. **Build** -- Purchased models spawn onto the player's plot in predefined positions.
4. **Automate** -- Upgraded droppers and auto-collectors reduce manual effort.
5. **Expand** -- Higher tiers unlock new plot sections, machines, and income sources.
6. **Prestige (optional)** -- Reset progress for a permanent multiplier, extending replayability.

### Reference Games

| Game | Notable Mechanic |
|---|---|
| Retail Tycoon 2 | Customer AI, supply chain, store layout freedom |
| Restaurant Tycoon 2 | Staff management, recipe unlocks, decoration rating |
| Theme Park Tycoon 2 | Ride placement, guest happiness, park rating |
| Lumber Tycoon 2 | Resource harvesting, open-world building |
| My Restaurant | Conveyor-style food delivery, tiered upgrades |

### What Makes Tycoons Work

- **Visible progress.** Players see their base grow physically. Each purchase adds geometry to the world.
- **Low skill floor.** Walk onto a pad, spend currency, watch something appear. Accessible to all ages.
- **Satisfying feedback loops.** Dropper parts clinking into collectors, cash registers ringing, buildings popping into existence.
- **Session flexibility.** Players can leave and return; passive income accumulates (if implemented).
- **Social comparison.** Adjacent plots let players see each other's progress, driving aspiration.

---

## Architecture Blueprint

### Module Overview

```text
ServerScriptService/
  TycoonServer.server.lua          -- Bootstrapper: requires and inits all modules
  Services/
    TycoonManager.lua              -- Orchestrates tycoon lifecycle (create, assign, reset)
    PlotSystem.lua                 -- Plot claiming, boundaries, ownership tracking
    DropperSystem.lua              -- Spawns dropper parts on intervals, manages conveyors
    ButtonPadManager.lua           -- TouchPart purchase pads, cost checks, model spawning
    UpgradeTree.lua                -- Tiered unlock dependencies and progression
    IncomeManager.lua              -- Passive + active income calculation and distribution
    PrestigeSystem.lua             -- Optional prestige/rebirth logic

ServerStorage/
  TycoonAssets/
    Plots/
      Plot1.Model                  -- Complete plot template with all pad positions
    Buildings/
      Tier1/
        BasicDropper.Model
        SmallCollector.Model
        Conveyor.Model
      Tier2/
        AdvancedDropper.Model
        LargeCollector.Model
      Tier3/
        MegaDropper.Model
        AutoCollector.Model

ReplicatedStorage/
  Remotes/
    TycoonRemotes/                 -- Folder for all tycoon-related remotes
      CurrencyUpdate (RemoteEvent)
      BuildingPurchased (RemoteEvent)
      PrestigeRequest (RemoteEvent)
  Modules/
    TycoonConfig.lua               -- Shared config: building costs, income rates, tier data
    TycoonTypes.lua                -- Type definitions shared between client and server

StarterGui/
  TycoonHUD (ScreenGui)
    CurrencyDisplay.Frame
    UpgradePanel.Frame
    PrestigeButton.Frame

StarterPlayer/
  StarterPlayerScripts/
    TycoonClient.client.lua        -- Client bootstrapper
    Controllers/
      TycoonUIController.lua       -- Updates HUD, listens for currency changes
      DropperEffects.lua           -- Client-side VFX for dropper parts (optional)
```

### Data Flow

```json
[Dropper] --spawns Part--> [Conveyor] --moves Part--> [Collector] --fires event-->
[IncomeManager] --adds currency--> [Player Data] --fires remote--> [Client HUD]
```

### Key Architectural Decisions

| Decision | Rationale |
|---|---|
| All currency math is server-side | Prevents exploiters from giving themselves money (SE-2) |
| Building models stored in ServerStorage | Clients cannot inspect unreleased buildings or manipulate templates |
| Button pads use server-side Touched | Client Touched events are not authoritative; server validates proximity |
| Dropper parts are server-owned | Physics authority stays on server to prevent teleporting parts |
| Config is in ReplicatedStorage | Client needs costs/names for UI display; server validates against same source |

---
