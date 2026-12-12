<!-- origin: legacy-lessons -->
# Tooling: Templates

> Rojo project templates and tooling best practices.
> Verify against current docs before relying on details.

## Rojo Project Templates

### Solo Developer — Minimal Structure

```text
my-game/
├── aftman.toml
├── default.project.json
├── wally.toml
├── selene.toml
├── stylua.toml
├── .gitignore
├── Packages/                  (git-ignored, populated by wally install)
├── src/
│   ├── server/
│   │   ├── Services/
│   │   │   ├── DataService.server.luau
│   │   │   └── GameService.server.luau
│   │   └── init.server.luau   (bootstrap — requires and starts services)
│   ├── client/
│   │   ├── Controllers/
│   │   │   ├── InputController.client.luau
│   │   │   └── UIController.client.luau
│   │   └── init.client.luau   (bootstrap — requires and starts controllers)
│   └── shared/
│       ├── Constants.luau
│       ├── Types.luau
│       └── Utils.luau
└── tests/
    └── run.luau
```

### Team Project — Full Structure

```text
my-game/
├── .github/
│   └── workflows/
│       └── ci.yml
├── .vscode/
│   ├── settings.json
│   └── extensions.json
├── aftman.toml
├── default.project.json
├── wally.toml
├── wally.lock
├── selene.toml
├── stylua.toml
├── .gitignore
├── .luaurc                    (Luau configuration for aliases)
├── Packages/                  (git-ignored)
├── src/
│   ├── server/
│   │   ├── Services/
│   │   │   ├── DataService/
│   │   │   │   ├── init.luau
│   │   │   │   ├── DataSchema.luau
│   │   │   │   └── Migrations.luau
│   │   │   ├── CombatService/
│   │   │   │   ├── init.luau
│   │   │   │   ├── DamageCalculator.luau
│   │   │   │   └── HitDetection.luau
│   │   │   └── MatchmakingService/
│   │   │       └── init.luau
│   │   ├── Components/
│   │   │   ├── Loot.luau
│   │   │   └── NPC.luau
│   │   └── init.server.luau
│   ├── client/
│   │   ├── Controllers/
│   │   │   ├── InputController.luau
│   │   │   ├── CameraController.luau
│   │   │   └── UIController.luau
│   │   ├── Components/
│   │   │   ├── Billboard.luau
│   │   │   └── Interactable.luau
│   │   ├── UI/
│   │   │   ├── Screens/
│   │   │   │   ├── HUD.luau
│   │   │   │   ├── Inventory.luau
│   │   │   │   └── Settings.luau
│   │   │   └── Components/
│   │   │       ├── Button.luau
│   │   │       └── Tooltip.luau
│   │   └── init.client.luau
│   ├── character/
│   │   ├── Animate.client.luau
│   │   └── Health.client.luau
│   ├── shared/
│   │   ├── Constants.luau
│   │   ├── Types.luau
│   │   ├── Enums.luau
│   │   ├── Utils/
│   │   │   ├── Math.luau
│   │   │   ├── String.luau
│   │   │   └── Table.luau
│   │   └── Network/
│   │       ├── Remotes.luau
│   │       └── Middleware.luau
│   ├── server-storage/
│   │   ├── Maps/
│   │   └── Assets/
│   └── ui/
│       └── Widgets/
├── tests/
│   ├── run.luau
│   ├── server/
│   │   └── DataService.spec.luau
│   └── shared/
│       └── Utils.spec.luau
├── .lune/
│   ├── build.luau
│   └── deploy.luau
├── assets/                    (raw assets: PSD, blend files, etc.)
└── docs/
    └── architecture.md
```

### .luaurc for Path Aliases

```json
{
  "aliases": {
    "Packages": "Packages",
    "Shared": "src/shared",
    "Server": "src/server",
    "Client": "src/client"
  }
}
```

---

## Best Practices

### Use External Tooling for Any Serious Project

- Even solo developers benefit from Rojo + Git. You get version history, the ability to roll back mistakes, and a professional code editor.
- The initial setup cost (30 minutes) pays for itself the first time you accidentally delete a script in Studio.

### Automate Quality Checks

- Run `selene` and `stylua --check` in CI on every pull request. This prevents lint regressions and formatting inconsistencies from ever reaching production.
- Add type checking via `luau-lsp analyze` in CI to catch type errors before they become runtime bugs.

### Version Control Everything

- All game code belongs in Git. No exceptions.
- Commit `wally.lock` for reproducible builds (so every team member and CI gets the same package versions).
- Commit `aftman.toml` so every contributor uses the same tool versions.
- Tag releases with semver (`v1.0.0`, `v1.1.0`) so you can always identify what's deployed.

### Lock Tool Versions

- Use Aftman to pin exact versions of Rojo, Wally, Selene, StyLua, and Lune. This prevents "works on my machine" issues.

### Structure Code by Domain

- Organize `src/server/Services/` by game system, not by script type.
- Each service folder should be self-contained with its own `init.luau`.
- Shared types and constants go in `src/shared/` where both server and client can access them.

### Write Tests

- Use Lune for unit tests on pure logic (math, data transformations, state machines).
- Use TestEZ for integration tests that run inside Studio.
- Even minimal test coverage on critical systems (data saving, economy) prevents costly bugs.

---

## Anti-Patterns

### Studio-Only Development Without Backups

**Problem:** All code lives exclusively inside a Roblox place file. If the file corrupts, Studio crashes, or you accidentally delete a script, the work is gone. Roblox auto-saves are not a reliable backup strategy.

**Fix:** Use Rojo to keep code on the filesystem and commit to Git. Even a basic `git init` + `git commit` cycle provides infinite undo.

### Manual Formatting

**Problem:** Every developer uses different indentation, quote styles, and line lengths. Code reviews waste time on style nitpicks. Merges produce unnecessary diff noise.

**Fix:** Add `stylua.toml` to the project, enable format-on-save, and run `stylua --check` in CI. Formatting becomes invisible and automatic.

### No Linting

**Problem:** Typos in variable names, unused variables, and incorrect API usage are only caught at runtime (if at all). Developers waste time debugging errors that a linter would catch instantly.

**Fix:** Add `selene.toml` with `std = "roblox"` and run it in CI. Start with default rules and tighten over time.

### Committing Packages/ to Git

**Problem:** The `Packages/` directory contains third-party code installed by Wally. Committing it bloats the repository, creates noisy diffs on updates, and duplicates what the registry already provides.

**Fix:** Add `Packages/` to `.gitignore`. Run `wally install` as part of your setup and CI scripts. Commit `wally.lock` for reproducibility.

### Committing Build Artifacts

**Problem:** `.rbxl` and `.rbxlx` files are large binaries that change on every build. Committing them inflates repository size and makes Git operations slow.

**Fix:** Add `*.rbxl` and `*.rbxlx` to `.gitignore`. Build from source in CI. If you need a base place file for non-code assets, commit exactly one `base.rbxlx` and keep it updated intentionally.

### Not Using Type Annotations

**Problem:** Luau has a powerful type system, but many developers ignore it. Without types, refactoring is risky, autocomplete is limited, and bugs slip through.

**Fix:** Annotate function signatures, especially on public module APIs. Use `--!strict` at the top of critical modules. Run `luau-lsp analyze` in CI.

### Ignoring Wally Lock Files

**Problem:** Without committing `wally.lock`, different developers (and CI) may resolve to different package versions, causing subtle and hard-to-diagnose inconsistencies.

**Fix:** Commit `wally.lock`. Run `wally install` (which respects the lock file) rather than manually editing versions.

### Monolithic Scripts

**Problem:** A single 2,000-line server script that handles combat, data, matchmaking, and UI updates. Impossible to test, review, or maintain.

**Fix:** Split into focused services/modules. Each module should do one thing. Use `init.luau` folders to group related files. Aim for files under 300 lines.
