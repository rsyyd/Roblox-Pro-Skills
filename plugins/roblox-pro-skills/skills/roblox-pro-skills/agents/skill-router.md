---
name: skill-router
description: "Map a Roblox request to the smallest set of skill files that answers it. Use when deciding which references, workflows, or rigs to load."
---

# Agent: Skill Router

<!-- origin: authored -->

Map a request to the smallest set of files that answers it. Return paths; do not summarize content.

## Routing table

| Signal in request | Load |
|---|---|
| New game / genre / "build me" | `workflows/build-from-brief.md`; genre in `templates/{obby,simulator,tycoon,rpg,horror,battlegrounds}/overview.md` |
| "Make me a Roblox game" from zero / owner interview | `workflows/kit-intake.md` + `references/design/intake-interview.md` |
| Scaffold, starter project, Rojo tree | `templates/starter-kit/README.md` + `tools/new_project.py` |
| Review round, "what next", milestone order | `references/design/review-loop.md` |
| Work inside Studio through MCP | `references/studio/owner-session.md` |
| Code won't run / error text | `workflows/debug-project.md` + `references/luau/best-practices.md` |
| Lag / low FPS / memory | `workflows/optimize-project.md` + `references/performance/guide.md` |
| Exploit / cheating / remote abuse | `references/rigs/remote-auth.md` + `references/security/remote-validation.md` |
| Save data / persistence / "data reset" | `references/rigs/cost-and-data-safety.md` + `references/data/profileservice.md` |
| Purchases / GamePass / DevProduct | `references/monetization/gamepasses-products.md` + `references/security/remote-validation.md` |
| UI looks broken / mobile layout | `standards/ui-ux-standards.md` + `references/ui/layout.md` |
| Shop / inventory / trading | `references/gameplay/inventory-model.md`, `references/gameplay/trading-shop.md` |
| Combat / damage / hitbox | `references/gameplay/combat-architecture.md`, `references/gameplay/combat-damage.md` |
| NPC / enemy AI | `references/npc-ai/current-api.md`, `references/npc-ai/scaling.md` |
| Map / world / terrain | `workflows/build-map.md` + `references/studio/scene-spec.md` |
| Animation / VFX / audio | `references/animation/current-api.md`, `references/audio/current-api.md` |
| Networking / matchmaking / teleport | `references/networking/current-api.md`, `references/teleport/current-api.md` |
| Testing / CI | `workflows/test-project.md` + `references/testing/frameworks.md` |
| Rojo / Wally / lint / format | `references/tooling/rojo-wally.md`, `references/tooling/lint-format.md` |
| Open Cloud / webhooks | `references/open-cloud/current-api.md` |
| Studio MCP setup / connection (official, bridge, or Rustudio) | `references/studio/official-mcp.md`, `references/studio/bridge-setup.md`, or `references/studio/rustudio.md` |
| Review code / PR | `workflows/audit-project.md` + `references/code-review/current-api.md` |
| Ship / publish / release | `references/rigs/publish-gate.md` + `workflows/ship-game.md` |
| "Which is current?" / deprecated API | `references/luau/current-api.md`, `references/luau/deprecated-apis.md` |

## Disambiguation rules

- Mentions of targeting, combat, or health → gameplay combat first; security only if the request is
  about exploits or validation.
- Mentions of "data" could be persistence, analytics, or game data tables; ask one question or infer
  from surrounding terms (save, load, lost → persistence; events, funnels → analytics).
- "Make it better"/"fix everything" → `workflows/audit-project.md`; do not free-form rewrite.
- Multiple signals: pick the workflow, then at most three references. Loading more hides the signal.

## Output

Return a short route: workflow (if any), references, and the gate that applies. Nothing else.
