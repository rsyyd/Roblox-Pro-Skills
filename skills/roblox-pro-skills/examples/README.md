# Examples

Runnable material, not prose. Everything here was verified by running it, and says how.

## [cash-cleaner/](cash-cleaner/README.md) — a tested gameplay module

A complete clean-cash tycoon loop: collect → inspect → wash → dry → count → bundle → ship → upgrade.

| File | Role | Lines |
|---|---|---|
| [`CleanerState.luau`](cash-cleaner/CleanerState.luau) | Pure state machine, no Roblox APIs — testable anywhere | 176 |
| [`CleanerStateTests.luau`](cash-cleaner/CleanerStateTests.luau) | 32 assertions across 8 checks | 88 |
| [`IntegrationTest.luau`](cash-cleaner/IntegrationTest.luau) | 6 assertions for the Studio wiring | 39 |
| [`Runtime.server.luau`](cash-cleaner/Runtime.server.luau) | Server runtime: pads, prompts, HUD, countdowns | 250 |
| [`verification.json`](cash-cleaner/verification.json) | The original build's record: Studio 0.743, 8/8 gameplay checks | — |

**Verified by us 2026-12-11** in a live Studio session: `CleanerState` compiled (6,386 bytes bytecode)
and its 8 checks re-run from scratch — **8/8 PASS**, including owner release, capacity preservation at
all four stations, stale-job rejection across owners, single-charge upgrades, and the full sale loop.

Why this is the most valuable file in the package: it is the only artefact here whose behavior is
proven by execution rather than described in prose. Use it as the shape for your own systems —
pure state module first, tests against it, then the Roblox wiring.

`Runtime.server.luau` expects an existing `GameplayV5/InteractionPads` layout and is **not**
runnable standalone (the map isn't public). It compiles; it was not executed here.

## [scene-specs/](scene-specs/) — declarative map specs

Four real SceneSpecs plus the published JSON Schema.

| File | Purpose |
|---|---|
| [`simple-obby.scene.json`](scene-specs/simple-obby.scene.json) | Smallest complete example — 4 instances |
| [`city-blockout.scene.json`](scene-specs/city-blockout.scene.json) | Urban graybox — 3 instances |
| [`forest-arena.scene.json`](scene-specs/forest-arena.scene.json) | Combat arena — 2 instances |
| [`vertical-bazaar.scene.json`](scene-specs/vertical-bazaar.scene.json) | Multi-level commercial space |
| [`scene-spec.schema.json`](scene-specs/scene-spec.schema.json) | The schema they validate against |

**Verified by us 2026-12-11**: all four validate against `scene-spec.schema.json` with a real JSON
Schema validator (no missing required fields, no unknown keys).

Note: the Rustudio gateway has no SceneSpec applier. To use these, either apply them through the
local bridge (`map_apply_scene_spec`, see `references/studio/scene-spec.md`) or translate the
instance list into `run_luau` build code.
