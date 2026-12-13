# Templates

Starting points, not pastes. Each template gives the loop, architecture boundaries, hard
requirements, and the checks that prove it works. Adapt names and scope to the brief; keep the
non-negotiable rules and the rigs.

## Genres (A-origin, deep reference code)

| Genre | Overview | Systems | Launch |
|---|---|---|---|
| Obby | [obby/overview.md](obby/overview.md) | [obby/systems.md](obby/systems.md) | [obby/launch.md](obby/launch.md) |
| Simulator | [simulator/overview.md](simulator/overview.md) | [simulator/systems.md](simulator/systems.md) | [simulator/launch.md](simulator/launch.md) |
| Tycoon | [tycoon/overview.md](tycoon/overview.md) | [tycoon/systems.md](tycoon/systems.md) | [tycoon/launch.md](tycoon/launch.md) |
| RPG | [rpg/overview.md](rpg/overview.md) | [rpg/systems.md](rpg/systems.md) | [rpg/launch.md](rpg/launch.md) |
| Horror | [horror/overview.md](horror/overview.md) | [horror/systems.md](horror/systems.md), [horror/systems-interactions.md](horror/systems-interactions.md) | [horror/launch.md](horror/launch.md) |
| Battlegrounds / BR | [battlegrounds/overview.md](battlegrounds/overview.md) | [battlegrounds/systems.md](battlegrounds/systems.md) | [battlegrounds/launch.md](battlegrounds/launch.md) |

## Blueprints (original, standards-aligned)

| Genre | Blueprint | Key risk covered |
|---|---|---|
| Survival | [survival/blueprint.md](survival/blueprint.md) | Building validation, threat budget, base persistence |
| Tower defense | [tower-defense/blueprint.md](tower-defense/blueprint.md) | Enemy pooling, targeting cadence, placement authority |
| PVP arena | [multiplayer/blueprint.md](multiplayer/blueprint.md) | Hit validation, round state machine, flood abuse |
| Runner | [runner/blueprint.md](runner/blueprint.md) | Server-authoritative distance and movement |

## What the genre should look like

Each template has a reference dossier: a shipped game, its palette sampled from an official still, its
map shape, HUD zones, icon language, and the gap between its thumbnail and its gameplay.

| Template | Reference game | Dossier |
|---|---|---|
| battlegrounds | RIVALS | `../references/reference-games/battlegrounds.md` |
| game-project | Brookhaven | `../references/reference-games/game-project.md` |
| horror | DOORS | `../references/reference-games/horror.md` |
| multiplayer | BedWars | `../references/reference-games/multiplayer.md` |
| obby | Tower of Hell | `../references/reference-games/obby.md` |
| rpg | Blox Fruits + Fisch | `../references/reference-games/rpg.md` |
| runner | Sonic Speed Simulator | `../references/reference-games/runner.md` |
| simulator | Grow a Garden | `../references/reference-games/simulator.md` |
| survival | 99 Nights in the Forest | `../references/reference-games/survival.md` |
| tower-defense | Toilet Tower Defense | `../references/reference-games/tower-defense.md` |
| tycoon | Restaurant Tycoon 3 | `../references/reference-games/tycoon.md` |

Read the dossier before modelling. The still in `assets/examples/` is a mood board; the dossier is the
spec: what to copy, what to avoid, and what the thumbnail is allowed to promise.

## Project skeleton

- [game-project/GAME_BRIEF.md](game-project/GAME_BRIEF.md) — the brief the intake interview fills in
- [game-project/AGENT_RULES.md](game-project/AGENT_RULES.md) — LOCKED list and per-change rules
- [game-project/REVIEW_NOTES.md](game-project/REVIEW_NOTES.md) — every owner review item, ticked off
- [game-project/PLACEHOLDERS.md](game-project/PLACEHOLDERS.md) — what is still a stand-in
- [starter-kit/README.md](starter-kit/README.md) — tested project: Rojo, Config, Net, DataService, Lune tests
- [game-project/structure.md](game-project/structure.md) — folder tree and placement rules
- [game-project/core-modules.md](game-project/core-modules.md) — GameManager/DataManager/RemoteHandler
- [game-project/mcp-instructions.md](game-project/mcp-instructions.md) — scaffold through MCP
- [game-project/manual-setup.md](game-project/manual-setup.md) — manual scaffolding and extension points
