<!-- origin: legacy-lessons -->
# Architecture: Service Layer

> Server service hierarchy and script-type decisions (server/client/module placement).
> Verify against current docs before relying on details.

## Overview

**Load this reference when:**

- Starting a new Roblox game from scratch and need to decide where code and assets live
- Organizing or refactoring an existing codebase that has grown unwieldy
- Answering architecture questions: "Where should this script go?", "How should client talk to server?", "How do I structure modules?"
- Onboarding onto a Roblox project and need to understand the standard conventions
- Choosing between a flat script layout and a framework like Knit

This document covers the Roblox data model, service hierarchy, script types, client-server communication, module patterns, framework options, folder organization, best practices, and anti-patterns.

---

## Core Concepts

### The Data Model

Roblox games are built on a **tree of Instances**. Every object (parts, scripts, UI elements, sounds) is an Instance that lives somewhere in a hierarchy rooted at `game` (class `DataModel`). The hierarchy determines behavior: a `Script` placed in `ServerScriptService` runs on the server, but the same `Script` placed in `StarterPlayerScripts` will not run at all (only `LocalScript` and client-side `Script` run there).

### Client vs. Server Execution

| Aspect | Server | Client |
|---|---|---|
| **Runs on** | Roblox datacenter (one instance per game server) | Each player's device |
| **Script types** | `Script` (Luau), `ModuleScript` (when required by a server script) | `LocalScript`, `ModuleScript` (when required by a local script) |
| **Trust level** | Authoritative -- owns game state, data stores, physics arbitration | Untrusted -- can be exploited; never trust client input blindly |
| **Access** | Can see everything in the data model | Cannot see `ServerScriptService` or `ServerStorage` |

### Replication Model

Roblox automatically replicates (syncs) parts of the data model from server to clients:

- **Server to all clients:** Anything in `Workspace`, `ReplicatedStorage`, `ReplicatedFirst`, `Lighting`, `SoundService`, `Chat`, and `Teams` is visible to every connected client.
- **Server-only (hidden from clients):** `ServerScriptService` and `ServerStorage` are never sent to clients. This is the correct place for server logic and secret assets.
- **Per-player:** Each player gets their own `PlayerGui` (cloned from `StarterGui`), `PlayerScripts` (cloned from `StarterPlayerScripts`), `StarterGear` (cloned from `StarterPack`), and `Backpack`.
- **Client to server:** Clients can modify their own character and certain local objects, but those changes do **not** replicate to the server unless the server has granted network ownership of that instance.

**Key rule:** If the server creates or changes an instance in a replicated container, all clients see it. If a client creates something locally, only that client sees it (unless the server replicates it).

---

## Service Hierarchy

### ServerScriptService

**Purpose:** Contains `Script` instances that run exclusively on the server. Clients cannot see or access anything inside.

**Use for:**
- Core game logic (round systems, match management, scoring)
- Data persistence (DataStoreService calls)
- Server-side validation of player actions
- Anti-cheat enforcement
- NPC/AI controllers
- Server-side modules required only by server scripts

```text
ServerScriptService/
  GameManager.server.lua        -- Script: round system
  DataManager.server.lua        -- Script: save/load player data
  Modules/
    CombatService.lua           -- ModuleScript: damage calculations
    ShopService.lua             -- ModuleScript: purchase validation
```

### ServerStorage

**Purpose:** A server-only container for assets and modules that clients should never see or download.

**Use for:**
- Map models that get cloned into Workspace on demand
- Enemy/NPC models before spawning
- Server-only ModuleScripts (utility libraries, data schemas)
- Templates that should not exist on the client until needed

```text
ServerStorage/
  Maps/
    DesertArena.rbxm
    ForestArena.rbxm
  Templates/
    Loot/
      CommonChest.rbxm
  Modules/
    DataSchema.lua
```

### ReplicatedStorage

**Purpose:** Shared container visible to both server and client. Content is replicated to every client on join.

**Use for:**
- `RemoteEvent` and `RemoteFunction` instances (the communication bridge)
- Shared `ModuleScript` modules (utilities, constants, types, shared classes)
- Assets both sides reference (item models, particle effects, shared animations)
- Configuration values / game settings that both sides need

```text
ReplicatedStorage/
  Remotes/
    DamageEvent.RemoteEvent
    ShopPurchase.RemoteFunction
  Modules/
    ItemData.lua                -- shared item definitions
    MathUtils.lua               -- shared utility functions
    Types.lua                   -- shared type definitions
  Assets/
    Effects/
      HitEffect.rbxm
```

### ReplicatedFirst

**Purpose:** Scripts here run on the client **before** anything else loads. Content replicates to clients first.

**Use for:**
- Loading screens (show UI while the game streams in)
- Early client initialization
- Keeping it minimal -- only what is needed before the game fully loads

```text
ReplicatedFirst/
  LoadingScreen.client.lua      -- LocalScript: shows loading UI
```

### StarterGui

**Purpose:** UI template container. On each player spawn (or respawn, depending on `ResetOnSpawn`), the contents are **cloned** into that player's `PlayerGui`.

**Use for:**
- HUD elements (health bars, score displays, minimaps)
- Menu screens (settings, inventory, shop)
- UI-controlling LocalScripts that live inside ScreenGui

```text
StarterGui/
  HUD.ScreenGui
    HealthBar.Frame
    ScoreLabel.TextLabel
    HUDController.client.lua    -- LocalScript managing HUD updates
  ShopMenu.ScreenGui
    ShopController.client.lua
```

> **Note:** Set `ScreenGui.ResetOnSpawn = false` for persistent UI that should not re-clone on character respawn.

### StarterPlayer / StarterPlayerScripts

**Purpose:** `LocalScript` instances here are cloned into each player's `PlayerScripts` folder once on join. They persist across respawns.

**Use for:**
- Camera controllers
- Input handling systems
- Client-side game managers
- Music/ambient sound controllers

```text
StarterPlayer/
  StarterPlayerScripts/
    CameraController.client.lua
    InputManager.client.lua
    ClientBootstrap.client.lua
```

### StarterPlayer / StarterCharacterScripts

**Purpose:** Scripts here are cloned into the player's `Character` model each time the character spawns. They are destroyed when the character dies.

**Use for:**
- Per-character behaviors (footstep sounds, animation controllers)
- Character-specific effects (trails, auras)
- Anything that should reset on death

```text
StarterPlayer/
  StarterCharacterScripts/
    FootstepSounds.client.lua
    AnimationController.client.lua
```

### StarterPack

**Purpose:** `Tool` instances here are cloned into each player's `Backpack` on spawn.

**Use for:**
- Default weapons or items every player starts with
- Tools with embedded LocalScripts and Scripts

```text
StarterPack/
  Sword.Tool
    SwordClient.client.lua
    SwordServer.server.lua
    Handle.Part
```

### Workspace

**Purpose:** The 3D world. Everything visible in the game exists here at runtime: parts, models, terrain, cameras.

**Use for:**
- The physical game world (terrain, buildings, decorations)
- Spawned entities at runtime (cloned from ServerStorage)
- The Camera (each client has a local `Workspace.CurrentCamera`)

**Do NOT place Scripts directly in Workspace.** Use `ServerScriptService` instead. Workspace scripts are accessible to exploiters and create organizational chaos.

---

## Script Types

### Script (Server Script)

- **Runs on:** Server
- **Valid containers:** `ServerScriptService`, `ServerStorage` (when parented under certain conditions), `Workspace` (discouraged)
- **File convention:** `*.server.lua` in Rojo projects
- **Access:** Full access to server APIs (`DataStoreService`, `MessagingService`, `HttpService`, etc.)

```luau
-- ServerScriptService/GameManager.server.lua
local Players = game:GetService("Players")

Players.PlayerAdded:Connect(function(player)
    print(player.Name .. " joined the server")
end)
```

### LocalScript (Client Script)

- **Runs on:** Client (the specific player's device)
- **Valid containers:** `StarterPlayerScripts`, `StarterCharacterScripts`, `StarterGui`, `StarterPack`, a player's `Backpack`, `PlayerGui`, `PlayerScripts`, or `Character`
- **File convention:** `*.client.lua` in Rojo projects
- **Access:** Client APIs (`UserInputService`, `ContextActionService`, `Camera`, local player's GUI)

```luau
-- StarterPlayerScripts/InputManager.client.lua
local UserInputService = game:GetService("UserInputService")

UserInputService.InputBegan:Connect(function(input, gameProcessed)
    if gameProcessed then return end
    if input.KeyCode == Enum.KeyCode.E then
        print("Player pressed E")
    end
end)
```

### ModuleScript

- **Runs on:** Whichever side `require()`s it (server if required by a Script, client if required by a LocalScript)
- **Valid containers:** Anywhere, but location determines who can access it
  - `ServerScriptService` or `ServerStorage` -- server-only modules
  - `ReplicatedStorage` -- shared modules (accessible by both sides)
  - `StarterPlayerScripts` -- client-only modules
- **File convention:** `*.lua` (no `.server` or `.client` suffix) in Rojo projects
- **Returns:** Exactly one value (typically a table/dictionary acting as a module)

```luau
-- ReplicatedStorage/Modules/MathUtils.lua
local MathUtils = {}

function MathUtils.lerp(a: number, b: number, t: number): number
    return a + (b - a) * t
end

function MathUtils.clamp(value: number, min: number, max: number): number
    return math.max(min, math.min(max, value))
end

return MathUtils
```

**Requiring:**
```luau
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local MathUtils = require(ReplicatedStorage.Modules.MathUtils)

local result = MathUtils.lerp(0, 100, 0.5) -- 50
```

---
