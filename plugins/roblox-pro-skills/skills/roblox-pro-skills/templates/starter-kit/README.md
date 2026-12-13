<!-- origin: authored -->
# Starter kit

A small, tested Roblox project the skill scaffolds with `tools/new_project.py`. Extend it instead of
replacing it: every rule in `references/design/review-loop.md` assumes these files exist.

## Creating a project

```bash
python3 <skill-dir>/tools/new_project.py ~/games/penguin-launch penguin-launch
cd ~/games/penguin-launch
rokit install --no-trust-check
bash tools/check_all.sh        # must print ALL CHECKS PASSED
```

`--brief path/to/GAME_BRIEF.md` copies an approved brief into `docs/` instead of the blank template.
The script refuses a non-empty target and replaces `__GAME_SLUG__` in every text file.

## What is in the box

```text
default.project.json   Rojo tree: src/server, src/client, src/shared
rokit.toml             pinned rojo 7.7.1, StyLua 2.6.0, selene 0.32.0, lune 0.11.1, luau-lsp 1.70.1
selene.toml            std = "roblox"
stylua.toml            tabs, 120 columns
src/server/            init.server.luau boots every Services/* module, DataService first
  Services/DataService.luau     profiles, retries, autosave, shutdown save, memory mode, migration
  Services/UpgradeService.luau  server-authoritative purchase with a rate limit
src/client/            init.client.luau boots Controllers/* then UI/*
  Controllers/ClientState.luau  replicated view of the local profile
  UI/HUD.luau                   corner HUD built in code
src/shared/            Net.luau, Config/, ProfileTemplate.luau, Economy/Costs.luau
tools/lune/            offline tests: compile check for every source file plus unit suites
tools/check_all.sh     rojo build, selene, stylua --check, lune tests
docs/PLACEHOLDERS.md   shipped with the kit; the other three docs come from templates/game-project/
```

## The rules it encodes

1. **Every tunable number in `src/shared/Config/`**, with a comment saying what "bigger" means. An owner
   request becomes a one-line diff you can quote back.
2. **The server decides, the client asks.** `UpgradeService` is the worked example: the client sends an
   upgrade id; the server reads the price from Config, checks coins, level, and rate, then writes.
3. **Pure modules for logic** (`Economy/Costs.luau` never touches `game`), so Lune tests them in
   seconds and the server and client can share them.
4. **One `Net.luau`** names every remote. The server creates it, the client waits. Every remote the
   client uses should have a server handler; a missing one froze a real garage screen.
5. **One `DataService`** owns profiles: `UpdateAsync` with backoff, autosave about every 60 s, save on
   leave and on `BindToClose`, a schema `version` with migration, and a loud memory-mode warning when
   DataStores are off.

## Before shipping a slice

- `bash tools/check_all.sh` green.
- A screenshot from Play of the exact thing changed.
- `docs/REVIEW_NOTES.md` and `docs/PLACEHOLDERS.md` updated in the same change.
- Studio source hash matches disk.
- Publish gate rows for the change (`references/rigs/publish-gate.md`).

Related: `references/architecture/service-layer.md`, `references/data/schema-migration.md`,
`references/ui/patterns.md`, `workflows/kit-intake.md`.
