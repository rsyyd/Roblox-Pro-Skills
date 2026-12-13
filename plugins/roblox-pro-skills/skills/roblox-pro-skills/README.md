# Roblox Pro Skills

An Agent Skill for building Roblox games with an AI agent, written for people who intend to ship
rather than demo. Luau, architecture, security, data safety, UI, world building, networking,
performance, testing, monetization, and Studio tooling — with gates that ask for evidence instead of
confidence.

The repository is also a Claude plugin marketplace: the plugin root is `plugins/roblox-pro-skills/`, and
this folder is its single skill (`plugins/roblox-pro-skills/skills/roblox-pro-skills/`). See the root
`README.md` for marketplace installation.

- **233 markdown files** (145 in the reference library), loaded in layers: a short entry point, a set of rules that always apply,
  and a deep library pulled in only when a task needs it.
- Every file carries an `origin:` header naming the body of work it belongs to. One licence covers
  the package: Apache-2.0, in `LICENSE`.
- **55 genre stills** — five per template in `assets/examples/`, mixing key art, gameplay, map,
  detail, and UI frames where the game publishes them. `SOURCES.md` records the game, creator,
  place, asset ID, and what to read from each frame.
- **Eleven genre dossiers** (`references/reference-games/`): for each template, a shipped reference
  game with its sampled palette, map shape, HUD zones, icon language, and the gap between its
  thumbnail and its gameplay. The dossiers are the spec; the stills are the mood board.
- **Three rigs** — implementation shapes you either follow or argue with in review:
  `references/rigs/remote-auth.md` (a hostile-input pipeline with a `RemoteGuard` module you can
  drop in), `references/rigs/cost-and-data-safety.md` (cost and persistence budgets, and the order
  writes happen in on shutdown), `references/rigs/publish-gate.md` (an evidence gate with a fixed
  set of status words).
- **Three Studio toolchains** are supported: the official Studio MCP, the local bridge, and the
  Rustudio gateway (`references/studio/rustudio.md`).
- **A tested starter kit** in `templates/starter-kit/` plus `tools/new_project.py`: Rojo tree, every
  number in Config, one `Net.luau`, a DataService with retries and migration, a server-authoritative
  purchase, and Lune tests. `bash tools/check_all.sh` must print `ALL CHECKS PASSED` before a slice
  counts as built.
- **A Blender asset pipeline** (`references/world/blender-pipeline.md`): official mesh limits, 1 unit
  = 1 stud setup, FBX export and Studio import fields, pivot/seating, PBR maps, collision fidelity, and
  `tools/audit_blender_asset.py` to fail the build before a bad mesh reaches a phone.
- **The owner-facing loop**: an intake interview (`references/design/intake-interview.md`), a one-screen
  brief to approve (`templates/game-project/GAME_BRIEF.md`), a LOCKED list against unrequested
  changes, a review log, a placeholder list, and a mistake file that names the rule each failure
  produced (`references/design/review-loop.md`).
- **Market evidence you can regenerate**: `tools/market_probe.py` measures a niche from live data
  (CCU, top-3 concentration, liveness, favourite rate), and `references/design/market-remeasure.md`
  documents the procedure and its limits, so no market number has to be taken on trust.
- Validation and packaging you can run yourself: `tools/validate.py`, `tools/package.py`,
  `tests/check_package.py`.
- Ships as a folder, a ZIP, and a `.skill` archive. `INSTALL.md` covers all three.

## Start here

1. Read `SKILL.md` — that is the entry point, and it is short on purpose.
2. Install for your agent: `INSTALL.md`.
3. Check it worked: `INSTALL.md#verify`.

## What is where

| Area | Where |
|---|---|
| Entry point and hard constraints | `SKILL.md` |
| Reference table of contents | `references/INDEX.md` |
| Workflow routes | `workflows/README.md` |
| Rules agents must follow | `standards/` |
| Specialist roles | `agents/README.md` |
| Rig implementations | `references/rigs/` |
| Genre and project templates | `templates/` |
| Validation, packaging | `tools/`, `tests/` |
| Intake, scaffold, project start | `workflows/kit-intake.md`, `templates/starter-kit/` |
| Runnable examples, actually tested | `examples/` |
| Images and screenshots | `assets/` |
| Package design and decisions | `docs/` |

## Stability
Read `STABILITY.md` before trusting anything here.

The short version: it is usable now, and honest about the split between what has been executed and
what has only been described. Blind-graded 38 of 38 against 18 of 38 for the same prompts without it.
539 Luau snippets compiled in a live Studio. The remote, save-path, and DataStore rigs were run, not
just written. What has not happened: the bulk of the inherited writing was never re-executed, and no
multiplayer feature has ever been tested with two clients.

## Quality model

No claim here gets the word "done" without one of five status labels — `Implemented`,
`Static-check passed`, `Tested`, `Visual-checked`, or `Unverified` — and each label needs an evidence
line. That rule is enforced three ways: in the standard, in the publish gate, and in the QA role.
It is the single most useful thing in the package, because it makes an optimistic answer impossible
to write by accident.

## Install

### Claude plugin marketplace

```bash
# Claude Code
/plugin marketplace add rsyyd/Roblox-Pro-Skills
/plugin install roblox-pro-skills@roblox-pro-skills
```

On claude.ai, open [claude.ai/plugins](https://claude.ai/plugins), choose **Add marketplace**, paste
`https://github.com/rsyyd/Roblox-Pro-Skills`, and install **Roblox Pro Skills**.

### Agent Skills folder

```bash
git clone https://github.com/rsyyd/Roblox-Pro-Skills.git
cp -r Roblox-Pro-Skills/plugins/roblox-pro-skills/skills/roblox-pro-skills \
  ~/.config/opencode/skills/roblox-pro-skills
```

Other hosts: `INSTALL.md`. Or download `roblox-pro-skills.skill` from Releases and unpack it.

**Folder name note:** the spec requires the installed folder to equal the frontmatter name, so install
as `roblox-pro-skills/`, not as `Roblox-Pro-Skills/`. The `.skill` archive already has the right root
folder, so unzipping it in the right place is enough.

## Validation

```bash
cd plugins/roblox-pro-skills/skills/roblox-pro-skills
python3 tools/validate.py        # structure, links, headers, deprecated calls, fence policy
python3 tests/check_package.py   # assertions, reachability, no placeholders, archive integrity
python3 tests/check_routing.py   # every documented route resolves to an existing file
python3 tools/package.py         # builds dist/: .zip, .skill, and a single-file markdown
```

From the repository root, also run `python3 tests/check_marketplace.py` to check the Claude marketplace
and plugin manifests. CI runs the checks on every push and attaches the build.

## Licensing

Apache-2.0, Copyright 2026 rsyyd — see `LICENSE`. Use it, modify it, ship what you build with it,
including commercially.
