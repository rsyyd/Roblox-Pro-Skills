<!-- origin: legacy-lessons -->
# Tooling: Rojo Wally

> Rojo sync workflow and Wally package management.
> Verify against current docs before relying on details.

## Overview

**Load this reference when:** setting up Rojo for filesystem-based development, configuring external tooling (linting, formatting, testing), building CI/CD pipelines, managing packages with Wally, or onboarding a team to professional Roblox workflows.

The modern Roblox development stack moves work out of Studio and into the filesystem, enabling version control, code review, automated testing, and all the practices expected in professional software engineering. The core toolchain is:

| Tool       | Purpose                        | Install Via        |
| ---------- | ------------------------------ | ------------------ |
| **Rojo**   | Filesystem <-> Studio sync     | Aftman / Cargo     |
| **Wally**  | Package manager                | Aftman / Cargo     |
| **Selene** | Luau linter                    | Aftman / Cargo     |
| **StyLua** | Luau/Lua formatter             | Aftman / Cargo     |
| **Lune**   | Luau runtime outside Roblox    | Aftman / Cargo     |
| **Aftman** | Toolchain manager (installs all above) | Cargo       |

---

## Rojo

Rojo syncs a filesystem project into Roblox Studio (and back). It is the foundation of all external tooling workflows.

### Installation

```bash
# Option A — Aftman (recommended toolchain manager)
cargo install aftman          # one-time
aftman init                   # creates aftman.toml in project root
aftman add rojo-rbx/rojo      # pins a specific version

# Option B — Cargo directly
cargo install rojo

# Option C — GitHub releases / Foreman (legacy)
# Download binary from https://github.com/rojo-rbx/rojo/releases
```

After installing via Aftman, the `aftman.toml` in your project root looks like:

```toml
[tools]
rojo = "rojo-rbx/rojo@7.4.4"
wally = "UpliftGames/wally@0.3.2"
selene = "Kampfkarren/selene@0.27.1"
stylua = "JohnnyMorganz/StyLua@0.20.0"
lune = "lune-org/lune@0.8.9"
```

### File Naming Conventions

Rojo determines the Roblox class of each file by its suffix:

| File Name Pattern         | Roblox Class      | Example                         |
| ------------------------- | ----------------- | ------------------------------- |
| `*.server.luau`           | `Script`          | `main.server.luau`              |
| `*.client.luau`           | `LocalScript`     | `controller.client.luau`        |
| `*.luau` (no prefix)      | `ModuleScript`    | `Utils.luau`                    |
| `init.luau`               | Folder becomes a `ModuleScript` | `MyModule/init.luau` |
| `init.server.luau`        | Folder becomes a `Script`       | `GameService/init.server.luau` |
| `init.client.luau`        | Folder becomes a `LocalScript`  | `HUD/init.client.luau`         |
| `init.meta.json`          | Sets properties on the folder   | `MyFolder/init.meta.json`      |
| `*.model.json`            | Rojo model file   | `part.model.json`               |

> **Note:** `.lua` also works, but `.luau` is the modern standard and enables better LSP support.

### project.json — Complete Example

```json
{
  "name": "MyGame",
  "tree": {
    "$className": "DataModel",

    "ServerScriptService": {
      "$className": "ServerScriptService",
      "Server": {
        "$path": "src/server"
      }
    },

    "ServerStorage": {
      "$className": "ServerStorage",
      "Storage": {
        "$path": "src/server-storage"
      }
    },

    "ReplicatedStorage": {
      "$className": "ReplicatedStorage",
      "Shared": {
        "$path": "src/shared"
      },
      "Packages": {
        "$path": "Packages"
      }
    },

    "StarterPlayer": {
      "$className": "StarterPlayer",
      "StarterPlayerScripts": {
        "$className": "StarterPlayerScripts",
        "Client": {
          "$path": "src/client"
        }
      },
      "StarterCharacterScripts": {
        "$className": "StarterCharacterScripts",
        "Character": {
          "$path": "src/character"
        }
      }
    },

    "StarterGui": {
      "$className": "StarterGui",
      "UI": {
        "$path": "src/ui"
      }
    },

    "Workspace": {
      "$className": "Workspace",
      "$properties": {
        "FilteringEnabled": true
      }
    },

    "Lighting": {
      "$className": "Lighting",
      "$properties": {
        "Technology": "Future"
      }
    },

    "SoundService": {
      "$className": "SoundService"
    },

    "HttpService": {
      "$className": "HttpService",
      "$properties": {
        "HttpEnabled": true
      }
    }
  }
}
```

### Common Commands

```bash
# Initialize a new project
rojo init my-game

# Start the live sync server (default port 34872)
rojo serve

# Serve a specific project file
rojo serve default.project.json

# Build a .rbxlx place file from the project
rojo build -o game.rbxlx

# Build a .rbxl (binary format)
rojo build -o game.rbxl

# Build a model file
rojo build -o model.rbxm
```

### Two-Way Sync

Rojo supports two-way sync via the Studio plugin. When connected:

- Changes made on the filesystem are pushed into Studio in real time.
- Changes made inside Studio (e.g., moving parts, editing properties) can be pulled back to the filesystem when using `*.model.json` files or `init.meta.json`.
- Script content changes in Studio are synced back to `.luau` files.

> **Caveat:** Two-way sync for non-script instances is limited. For level design, most teams use a `.rbxlx` place file committed to Git and build/serve on top of it.

---

## Wally — Package Manager

Wally is the community-standard package manager for Roblox, maintained by Uplift Games.

### wally.toml — Complete Example

```toml
[package]
name = "yourname/my-game"
version = "0.1.0"
registry = "https://github.com/UpliftGames/wally-index"
realm = "shared"
license = "Apache-2.0"
description = "My awesome Roblox game"
authors = ["Your Name <you@example.com>"]

[dependencies]
Promise = "evaera/promise@4.0.0"
Knit = "sleitnick/knit@1.6.0"
Signal = "sleitnick/signal@2.0.0"
Trove = "sleitnick/trove@1.1.0"
TableUtil = "sleitnick/table-util@1.2.0"
Timer = "sleitnick/timer@1.1.0"
Component = "sleitnick/component@2.4.0"
ProfileService = "madstudioroblox/profileservice@1.2.0"

[server-dependencies]
DataStoreService = "sleitnick/datastore-service@0.1.0"

[dev-dependencies]
TestEZ = "roblox/testez@0.4.1"
```

### Realms

Wally uses **realms** to control where packages end up:

| Realm      | Destination             | Visible To          |
| ---------- | ----------------------- | ------------------- |
| `shared`   | `ReplicatedStorage`     | Server + Client     |
| `server`   | `ServerScriptService`   | Server only         |
| `dev`      | `ReplicatedStorage`     | Development only    |

### Common Commands

```bash
# Install all dependencies listed in wally.toml
wally install

# Search for a package
wally search promise

# Add a specific package (edits wally.toml)
# Note: manual editing of wally.toml is common

# Login for publishing
wally login

# Publish your own package
wally publish
```

After `wally install`, packages appear in a `Packages/` directory. Your `project.json` should map this directory into `ReplicatedStorage` (or another appropriate service).

### Popular Packages

| Package              | Author           | Purpose                                      |
| -------------------- | ---------------- | -------------------------------------------- |
| `evaera/promise`     | evaera           | Promise implementation for Luau              |
| `sleitnick/knit`     | sleitnick        | Lightweight service/controller framework     |
| `sleitnick/signal`   | sleitnick        | Custom signal (event) implementation         |
| `sleitnick/trove`    | sleitnick        | Cleanup/maid utility                         |
| `sleitnick/component`| sleitnick        | Component pattern for CollectionService tags |
| `madstudioroblox/profileservice` | madstudio | Robust DataStore wrapper             |
| `roblox/testez`      | Roblox           | BDD-style testing framework                  |
| `evaera/cmdr`        | evaera           | In-game admin command framework              |
| `stravant/goodsignal`| stravant         | Optimized signal implementation              |
| `sleitnick/table-util`| sleitnick       | Table utility functions                      |

### Publishing Your Own Packages

1. Set up your `wally.toml` with a unique `name` field: `"your-username/package-name"`.
2. Ensure `version` follows semver.
3. Include an `init.luau` at the package root that exports your module.
4. Run `wally login` to authenticate via GitHub.
5. Run `wally publish` to push to the Wally registry.

### Wally Package Sourcemap

After running `wally install`, generate a sourcemap so the Luau LSP can resolve package types:

```bash
rojo sourcemap default.project.json -o sourcemap.json
```

Some LSP configurations pick this up automatically.

---
