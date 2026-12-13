<!-- origin: legacy-lessons -->
# Game Project Template: Structure

> Canonical project folder structure and placement rules.
> Verify against current docs before relying on details.

## Overview

This is the universal foundation for ANY Roblox game regardless of genre. Use this as the starting point before applying genre-specific templates (simulator, tycoon, obby, RPG, horror, battle royale, etc.). Genre templates build on top of this scaffold -- they never replace it.

This scaffold provides:
- Standard folder structure with clear separation of concerns
- Server game lifecycle management
- Player data persistence using the ProfileService pattern
- Centralized remote event validation with rate limiting
- Client initialization and system bootstrapping
- Shared type definitions and constants

All code uses `.luau` extension, Luau type annotations, and follows production best practices.

---

## Folder Structure

```text
game/
├── ServerScriptService/
│   ├── GameManager.server.luau      -- Game lifecycle: init, load modules, create remotes, game loop
│   ├── DataManager.server.luau      -- Player data persistence (ProfileService pattern)
│   └── RemoteHandler.server.luau    -- Centralized remote validation, rate limiting, dispatch
├── ServerStorage/
│   ├── Modules/                     -- Server-only modules (not visible to clients)
│   │   └── ItemDefinitions.luau     -- Item/asset data tables, drop rates, pricing
│   └── Assets/                      -- Server-only models/assets (cloned on demand)
├── ReplicatedStorage/
│   ├── Shared/                      -- Shared modules (both server and client can require)
│   │   ├── Types.luau               -- Shared type definitions (PlayerData, ItemData, etc.)
│   │   └── Constants.luau           -- Shared constants (intervals, limits, enums)
│   ├── Remotes/                     -- RemoteEvents and RemoteFunctions (created at runtime by GameManager)
│   └── Assets/                      -- Client-visible assets (effects, animations, UI prefabs)
├── StarterGui/
│   └── MainGui/                     -- Primary ScreenGui container for all UI
├── StarterPlayer/
│   └── StarterPlayerScripts/
│       └── ClientController.client.luau  -- Client initialization, input, UI wiring
└── Workspace/
    └── Map/                         -- Game world geometry and spawn locations
```

### Placement Rules

| Content | Location | Why |
|---------|----------|-----|
| Game logic, data, anti-cheat | `ServerScriptService` | Hidden from clients, server-authoritative |
| Secret configs, drop tables, pricing | `ServerStorage/Modules` | Clients cannot read server storage |
| Cloneable models, maps, NPCs | `ServerStorage/Assets` | Loaded on demand, hidden until needed |
| Shared types, constants, utilities | `ReplicatedStorage/Shared` | Both sides need identical definitions |
| RemoteEvents/Functions | `ReplicatedStorage/Remotes` | Must be accessible from both sides |
| Client-visible effects, animations | `ReplicatedStorage/Assets` | Client needs to render these |
| UI layouts | `StarterGui` | Cloned into PlayerGui on spawn |
| Client controllers | `StarterPlayerScripts` | Persist across respawns |
| 3D world | `Workspace/Map` | The live game environment |

---
