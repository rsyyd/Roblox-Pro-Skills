# Routing Test

Executed 2026-12-11 against `references/INDEX.md`, `workflows/README.md`, `agents/skill-router.md`.
The test is file-resolution + coverage, which is what the validator and `tests/check_package.py`
enforce: for each realistic prompt, the route must name files that exist and cover the request.

Result: **24/24 routes resolve** to existing files. Coverage gaps and forward references closed as
listed at the end.

| # | Prompt | Route | Files exist |
|---|---|---|---|
| 1 | "Build me a tycoon" | `workflows/build-from-brief.md`; `templates/tycoon/overview.md` | yes |
| 2 | "My combat remote lets players deal any damage" | `references/rigs/remote-auth.md`; `references/gameplay/combat-architecture.md`; `references/security/server-authoritative-design.md` | yes |
| 3 | "Players lose their data when the server shuts down" | `references/rigs/cost-and-data-safety.md`; `references/data/profileservice.md`; `references/troubleshooting/sharp-edges-critical.md` | yes |
| 4 | "The shop UI breaks on mobile" | `standards/ui-ux-standards.md`; `references/ui/layout.md`; `references/ui/input.md` | yes |
| 5 | "Make the map feel less empty" | `workflows/build-map.md`; `standards/ui-ux-standards.md`; `references/world/current-api.md` | yes |
| 6 | "FPS drops after 5 minutes" | `workflows/optimize-project.md`; `references/performance/guide.md`; `references/performance/profiling.md` | yes |
| 7 | "Set up Rojo and CI" | `references/tooling/rojo-wally.md`; `references/tooling/git-cicd.md`; `references/tooling/ci-workflow.md` | yes |
| 8 | "Connect Studio so you can edit it" | `workflows/integrate-mcp.md`; `references/studio/official-mcp.md`; `references/studio/bridge-setup.md` | yes |
| 9 | "Is `Humanoid:LoadAnimation` okay?" | `references/luau/deprecated-apis.md`; `references/luau/current-api.md`; `references/animation/current-api.md` | yes |
| 10 | "GamePass purchase gives the item twice" | `references/monetization/gamepasses-products.md`; `references/rigs/cost-and-data-safety.md`; `references/security/current-api.md` | yes |
| 11 | "Our NPCs lag the server at 40 bots" | `references/npc-ai/scaling.md`; `references/npc-ai/current-api.md`; `references/performance/guide.md` | yes |
| 12 | "Make the trading system exploit-proof" | `references/gameplay/trading-shop.md`; `references/rigs/remote-auth.md`; `references/security/exploit-vectors.md` | yes |
| 13 | "Add a lobby and rounds" | `references/networking/lobby-rounds.md`; `references/gameplay/systems-rounds.md` | yes |
| 14 | "Review this script before I publish" | `workflows/audit-project.md`; `workflows/code-review.md`; `references/code-review/current-api.md` | yes |
| 15 | "Ship the game" | `references/rigs/publish-gate.md`; `workflows/ship-game.md` | yes |
| 16 | "Write tests for my currency logic" | `workflows/test-project.md`; `references/testing/frameworks.md`; `references/testing/mocking-integration.md` | yes |
| 17 | "Design an economy that doesn't feel greedy" | `agents/game-designer.md`; `references/monetization/pricing-ethics.md`; `references/design/core-loops.md` | yes |
| 18 | "StreamingEnabled broke my map" | `references/architecture/streaming.md`; `workflows/build-map.md` | yes |
| 19 | "Physics is jittery for vehicles" | `references/physics/recipes.md`; `references/physics/server-authority.md` | yes |
| 20 | "Add leaderboard via OrderedDataStore" | `references/data/ordered-and-cross-server.md`; `references/data/current-api.md` | yes |
| 21 | "Open Cloud webhook for purchase events" | `references/open-cloud/webhooks.md`; `references/open-cloud/current-api.md` | yes |
| 22 | "Text chat commands" | `references/chat/recipes.md`; `references/chat/current-api.md` | yes |
| 23 | "Analyze retention with analytics events" | `references/analytics/current-api.md`; `references/design/core-loops.md` | yes |
| 24 | "Review my UI for accessibility" | `standards/ui-ux-standards.md`; `references/ui/current-api.md`; `workflows/code-review.md` | yes |

## Forward references closed during the test

- `references/rigs/publish-gate.md` → `workflows/ship-game.md` (now exists).
- `references/rigs/remote-auth.md` → `workflows/audit-project.md` (now exists).
- `workflows/build-map.md` → `workflows/integrate-mcp.md` (now exists).
- `references/studio/mcp-orchestration.md` → `references/studio/bridge-tools.md` (exists).
- `standards/ui-ux-standards.md` moved out of `references/` to the top-level `standards/` folder.

## Coverage gaps accepted

- No dedicated reference for localization/translation depth (B mentions TextChat/locale in passing).
- No dedicated mobile performance profile beyond `references/performance/guide.md` mobile section.
- Voice chat (SpatialVoice) is covered only at rules level in `references/audio/current-api.md`.

Verification of "resolves" = every path exists in the package (checked by `tests/check_package.py`
for `SKILL.md` links and by `tools/validate.py` for all links).
