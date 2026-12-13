# Skill Catalog

Every content file, what it does, and which body of work it belongs to. `authored` was written for
this package, `legacy-lessons` is the oldest layer, `current-api` tracks the 2026 engine, and
`studio-bridge` documents the local bridge. One licence covers all of it: Apache-2.0, in `LICENSE`.

## agents

| File | Origin | Purpose |
|---|---|---|
| `agents/game-designer.md` | authored | Agent: Game Designer |
| `agents/implementer.md` | authored | Agent: Implementer |
| `agents/master-orchestrator.md` | authored | Agent: Master Orchestrator |
| `agents/performance-engineer.md` | authored | Agent: Performance Engineer |
| `agents/qa-release.md` | authored | Agent: QA and Release |
| `agents/reviewer.md` | authored | Agent: Reviewer |
| `agents/roblox-architect.md` | authored | Agent: Roblox Architect |
| `agents/skill-router.md` | authored | Agent: Skill Router |
| `agents/ui-ux-specialist.md` | authored | Agent: UI/UX Specialist |

## docs

| File | Origin | Purpose |
|---|---|---|
| `docs/final-report.md` | authored | Roblox Pro Skills — Final Build Report |
| `docs/quality-dashboard.md` | authored | Quality Dashboard |
| `docs/routing-test.md` | authored | Routing Test |
| `docs/team.md` | authored | Team Guide |
| `docs/ui-claim-verification.md` | authored | Kebenaran Klaim UI yang Terbantah — "interactive UI uses `ScreenInsets = CoreUISafeInsets`; nothing critical under the notch or the top |
| `docs/validation-report.md` | authored | Validation Report |

## references/analytics

| File | Origin | Purpose |
|---|---|---|
| `references/analytics/current-api.md` | current-api | Analytics and live operations — Analytics events, funnels, and live-ops rules. |

## references/animation

| File | Origin | Purpose |
|---|---|---|
| `references/animation/best-practices.md` | legacy-lessons | Animation and VFX: Best Practices — VFX best practices, anti-patterns, and a complete hit-effect implementation. |
| `references/animation/character-animation.md` | legacy-lessons | Animation and VFX: Character Animation — Loading, playing, and blending animations; Animator vs AnimationController. |
| `references/animation/character-controller.md` | current-api | Character Controller Library (CCL) — beta — Character controller library notes. |
| `references/animation/current-api.md` | current-api | Characters and animation — Character and animation rules kept current. |
| `references/animation/effects-library.md` | authored | Event Effect Library — admin event, egg hatch, and pet effect recipes with timing tables, one-shot emitters, sound layer, and cost ceilings. |
| `references/animation/particles-beams.md` | legacy-lessons | Animation and VFX: Particles Beams — ParticleEmitter, Beam, and Trail recipes with performance limits. |
| `references/animation/sound-camera.md` | legacy-lessons | Animation and VFX: Sound Camera — Sound design, spatial audio, and camera shake/FOV effects. |
| `references/animation/tween-vfx-lighting.md` | legacy-lessons | Animation and VFX: Tween Vfx Lighting — Tweens for VFX and lighting/atmosphere changes for mood. |

## references/architecture

| File | Origin | Purpose |
|---|---|---|
| `references/architecture/best-practices.md` | legacy-lessons | Architecture: Best Practices — Architecture best practices and anti-patterns. |
| `references/architecture/current-api.md` | current-api | Roblox game architecture — Architecture rules kept current against the 2026 engine API. |
| `references/architecture/ecosystem.md` | current-api | Roblox open-source ecosystem (2026) — Framework and library ecosystem survey. |
| `references/architecture/frameworks.md` | legacy-lessons | Architecture: Frameworks — Framework choices (Knit/Flamework/plain), folder layout, and scaling conventions. |
| `references/architecture/remotes-and-modules.md` | legacy-lessons | Architecture: Remotes And Modules — Remote design and module architecture: contracts, loading order, dependency flow. |
| `references/architecture/service-layer.md` | legacy-lessons | Architecture: Service Layer — Server service hierarchy and script-type decisions (server/client/module placement). |
| `references/architecture/streaming.md` | current-api | Instance streaming — settings and client patterns — StreamingEnabled behaviour and map implications. |

## references/audio

| File | Origin | Purpose |
|---|---|---|
| `references/audio/current-api.md` | current-api | Roblox audio — Audio design rules, SpatialVoice, audio API currency. |

## references/chat

| File | Origin | Purpose |
|---|---|---|
| `references/chat/current-api.md` | current-api | Chat and text safety — TextChatService rules kept current. |
| `references/chat/recipes.md` | current-api | Chat recipes — Chat command and channel recipes. |

## references/code-review

| File | Origin | Purpose |
|---|---|---|
| `references/code-review/current-api.md` | current-api | Roblox code review — Severity-ranked review process and how to report findings. |

## references/data

| File | Origin | Purpose |
|---|---|---|
| `references/data/basics.md` | legacy-lessons | Data: Basics — DataStoreService fundamentals, budgets, and the leaderstats pattern. |
| `references/data/best-practices.md` | legacy-lessons | Data: Best Practices — Persistence best practices, anti-patterns, and data-loss sharp edges. |
| `references/data/current-api.md` | current-api | Roblox data stores and cloud services — Persistence rules kept current (2026 API). |
| `references/data/memory-messaging.md` | current-api | MemoryStore and MessagingService recipes — MemoryStore and cross-server messaging. |
| `references/data/ordered-and-cross-server.md` | legacy-lessons | Data: Ordered And Cross Server — Leaderboards, OrderedDataStore, and cross-server data via MemoryStore/MessagingService. |
| `references/data/profileservice.md` | legacy-lessons | Data: Profile Libraries (ProfileService / ProfileStore) — Session-locking theory and library usage for player-data profiles. |
| `references/data/raw-datastore.md` | current-api | Player data with raw DataStoreService (session-locked) — Raw DataStore API reference with retry semantics. |
| `references/data/schema-migration.md` | legacy-lessons | Data: Schema Migration — Schema design, versioning, and migration. |

## references/design

| File | Origin | Purpose |
|---|---|---|
| `references/design/best-practices.md` | legacy-lessons | Game Design: Best Practices — Design best practices, anti-patterns, and the pre-production checklist. |
| `references/design/core-loops.md` | legacy-lessons | Game Design: Core Loops — Core loop design and retention mechanics for the Roblox platform. |
| `references/design/difficulty-social.md` | legacy-lessons | Game Design: Difficulty Social — Difficulty curves, social systems, and live update strategy. |
| `references/design/genres-ftue.md` | legacy-lessons | Game Design: Genres Ftue — Genre selection and first-time-user experience design. |
| `references/design/intake-interview.md` | authored | Intake interview: the R0-R10 question bank that runs before game code. |
| `references/design/market-fit.md` | authored | Choosing a niche: measured market data, read with its limits. |
| `references/design/market-remeasure.md` | authored | Re-measure a niche live: endpoints, procedure, formulas, cautions. |
| `references/design/review-loop.md` | authored | Review loop, milestone order, and the mistake file. |
| `references/design/prompt-library.md` | authored | Copy-paste prompts for the five build phases, each naming its route. |

## references/gameplay

| File | Origin | Purpose |
|---|---|---|
| `references/gameplay/combat-architecture.md` | legacy-lessons | Gameplay: Combat Architecture — Combat architecture, hit validation, and state machines. |
| `references/gameplay/combat-complete-system.md` | legacy-lessons | Gameplay: Combat Complete System — Complete melee system reference implementation and combat checklists. |
| `references/gameplay/combat-cooldowns.md` | legacy-lessons | Gameplay: Combat Cooldowns — Weapon-combat framework comparisons and cooldown design. |
| `references/gameplay/combat-damage.md` | legacy-lessons | Gameplay: Combat Damage — Damage math, melee/ranged implementation, server authority for hits. |
| `references/gameplay/current-api.md` | current-api | Game systems recipes — Gameplay system rules kept current against the 2026 engine API. |
| `references/gameplay/equipment-loot.md` | legacy-lessons | Gameplay: Equipment Loot — Equipment slots, tool wiring, and server-authoritative loot/drop rolls. |
| `references/gameplay/inventory-model.md` | legacy-lessons | Gameplay: Inventory Model — Item data model and inventory storage design (server-owned state, replicated views). |
| `references/gameplay/inventory-module.md` | legacy-lessons | Gameplay: Inventory Module — Full InventoryManager module walkthrough as a reference implementation. |
| `references/gameplay/inventory-persistence.md` | legacy-lessons | Gameplay: Inventory Persistence — Persisting inventory safely, plus inventory-specific best practices. |
| `references/gameplay/systems-combat.md` | current-api | Server-validated combat — Combat system notes (current API). |
| `references/gameplay/systems-inventory-shop.md` | current-api | Inventory, equipment, shop, pets — Inventory and shop notes (current API). |
| `references/gameplay/systems-progression.md` | current-api | Progression recipes — Progression, leveling, and reward notes (current API). |
| `references/gameplay/systems-rounds.md` | current-api | Round-based game loop — Round-system notes (current API). |
| `references/gameplay/trading-shop.md` | legacy-lessons | Gameplay: Trading Shop — Trade handshake protocol (atomic, two-phase) and shop purchase validation. |
| `references/gameplay/game-feel.md` | authored | Game feel: the control contract, physics rules, camera. |

## references/luau

| File | Origin | Purpose |
|---|---|---|
| `references/luau/async.md` | legacy-lessons | Luau: Async — Scheduling and concurrency: task library, coroutines, cleanup, cancellation. |
| `references/luau/best-practices.md` | legacy-lessons | Luau: Best Practices — Luau best practices, anti-patterns, and the sharp edges that cost debugging hours. |
| `references/luau/core.md` | legacy-lessons | Luau: Core — Luau language core: values, closures, metatables, idioms, and Roblox-specific patterns. |
| `references/luau/current-api.md` | current-api | Modern Luau for Roblox — Luau language rules kept current against the 2026 engine API. |
| `references/luau/deprecated-apis.md` | current-api | Deprecated and superseded Roblox APIs (engine reference, Studio 0.740, September 2026) — Deprecated API map with replacements. |
| `references/luau/oop.md` | legacy-lessons | Luau: Oop — OOP and composition patterns for Luau: classes, inheritance, ECS-lite, DI. |
| `references/luau/stdlib.md` | current-api | Luau standard library on Roblox — cheat sheet — Luau standard library cheatsheet (verified signatures). |
| `references/luau/type-system-deep.md` | current-api | Luau type system (new solver) — reference — Luau type-system deep dive with strict-mode examples. |
| `references/luau/types.md` | legacy-lessons | Luau: Types — Luau type system: annotations, inference, generics, unions, strictness modes. |

## references/monetization

| File | Origin | Purpose |
|---|---|---|
| `references/monetization/ads-and-extras.md` | current-api | Rewarded video ads, commerce products, Premium and Roblox Plus, 18+ rate — Ads, engagement payouts, and extras. |
| `references/monetization/current-api.md` | current-api | Roblox monetization — Monetization rules kept current (2026 API). |
| `references/monetization/gamepasses-products.md` | legacy-lessons | Monetization: Gamepasses Products — GamePasses, Developer Products, and ProcessReceipt correctness. |
| `references/monetization/pricing-ethics.md` | legacy-lessons | Monetization: Pricing Ethics — Pricing, DevEx math, premium payouts, ads, and ethical monetization. |
| `references/monetization/economy-balance.md` | authored | Economy: balance by probe, plus the design rules. |
| `references/monetization/publishing-store.md` | authored | Publishing, Creator Hub settings, store page, go-live list. |

## references/networking

| File | Origin | Purpose |
|---|---|---|
| `references/networking/best-practices.md` | legacy-lessons | Networking: Best Practices — Instance lifecycle management, networking best practices and anti-patterns. |
| `references/networking/current-api.md` | current-api | Roblox networking — Remote rules: channels, serialization, budgets. |
| `references/networking/lobby-rounds.md` | legacy-lessons | Networking: Lobby Rounds — Lobby state machine and round-based game loops. |
| `references/networking/messaging-matchmaking.md` | legacy-lessons | Networking: Messaging Matchmaking — MessagingService cross-server messaging and matchmaking design. |
| `references/networking/patterns.md` | current-api | Networking patterns — Networking patterns and remote modules. |
| `references/networking/players-teams.md` | legacy-lessons | Networking: Players Teams — Player lifecycle, join/leave handling, and team assignment. |
| `references/networking/teleport.md` | legacy-lessons | Networking: Teleport — TeleportService, reserved servers, and safe teleport flows. |
| `references/networking/social-and-events.md` | authored | Leaderboards, multiplayer presentation, live events. |

## references/npc-ai

| File | Origin | Purpose |
|---|---|---|
| `references/npc-ai/current-api.md` | current-api | NPCs and AI — NPC AI rules: pathfinding, behaviour trees, budgets. |
| `references/npc-ai/scaling.md` | current-api | Scaling NPCs — Scaling many NPCs without killing the server. |

## references/open-cloud

| File | Origin | Purpose |
|---|---|---|
| `references/open-cloud/current-api.md` | current-api | Roblox Open Cloud and HttpService — Open Cloud API usage, keys, and scope rules. |
| `references/open-cloud/webhooks.md` | current-api | Verifying Roblox webhooks — Open Cloud webhooks. |

## references/performance

| File | Origin | Purpose |
|---|---|---|
| `references/performance/current-api.md` | current-api | Roblox performance — Performance rules kept current (2026 API). |
| `references/performance/guide.md` | legacy-lessons | Performance: Guide — Performance targets, per-domain optimization, profiling, and anti-patterns. |
| `references/performance/profiling.md` | current-api | Profiling walkthrough — Profiling workflow and tooling. |

## references/physics

| File | Origin | Purpose |
|---|---|---|
| `references/physics/current-api.md` | current-api | Roblox physics and spatial queries — Physics rules: ownership, constraints, raycasting. |
| `references/physics/recipes.md` | current-api | Physics recipes — Physics recipes (vehicles, projectiles, platforms). |
| `references/physics/server-authority.md` | current-api | Server authority model — Server authority and network ownership. |

## references/rigs

| File | Origin | Purpose |
|---|---|---|
| `references/rigs/cost-and-data-safety.md` | authored | Rig: Cost & Data Safety Budget |
| `references/rigs/publish-gate.md` | authored | Rig: Publish Gate |
| `references/rigs/remote-auth.md` | authored | Rig: Remote Auth Pipeline |

## references/security

| File | Origin | Purpose |
|---|---|---|
| `references/security/best-practices.md` | legacy-lessons | Security: Best Practices — Security best practices, anti-patterns, and a ship-blocking checklist. |
| `references/security/checklist.md` | current-api | Security review checklist — Security review checklist. |
| `references/security/current-api.md` | current-api | Roblox security — Anti-exploit rules kept current (2026 API). |
| `references/security/exploit-vectors.md` | legacy-lessons | Security: Exploit Vectors — Known exploit vectors, defenses, and what must never replicate to clients. |
| `references/security/rate-limiting.md` | legacy-lessons | Security: Rate Limiting — Token-bucket rate limiting, flood defense, and why obfuscation is not security. |
| `references/security/remote-validation.md` | legacy-lessons | Security: Remote Validation — Trust model and argument validation for every remote handler. |
| `references/security/server-authoritative-design.md` | legacy-lessons | Security: Server Authoritative Design — Server-authoritative patterns for movement, combat, economy, and inventory. |

## references/studio

| File | Origin | Purpose |
|---|---|---|
| `references/studio/bridge-safety.md` | studio-bridge | Safety — Bridge safety boundaries and managed roots. |
| `references/studio/bridge-setup.md` | studio-bridge | Setup — Installing the local Studio bridge (MCP server + plugin). |
| `references/studio/bridge-tools.md` | studio-bridge | Tool Guide — Local Studio bridge tool reference. |
| `references/studio/bridge-troubleshooting.md` | studio-bridge | Troubleshooting — Bridge troubleshooting. |
| `references/studio/mcp-orchestration.md` | legacy-lessons | Roblox Studio: Mcp Orchestration — MCP mode detection, orchestration patterns, and safe operation in Studio. |
| `references/studio/official-client-setup.md` | current-api | Connecting MCP clients to Roblox Studio — Client setup for the official Studio MCP server. |
| `references/studio/official-mcp.md` | current-api | Working in Roblox Studio through MCP — Official Studio MCP server: tools, setup, limits. |
| `references/studio/protocol.md` | studio-bridge | Protocol — Bridge HTTP/plugin protocol details. |
| `references/studio/rustudio.md` | authored | Studio Toolchain: Rustudio |
| `references/studio/scene-spec.md` | studio-bridge | SceneSpec — SceneSpec format for declarative map builds. |
| `references/studio/owner-session.md` | authored | Studio session workflow: MCP abilities, sync, checklists. |

## references/teleport

| File | Origin | Purpose |
|---|---|---|
| `references/teleport/current-api.md` | current-api | Teleports, places, and matchmaking — Teleport and matchmaking rules kept current. |

## references/testing

| File | Origin | Purpose |
|---|---|---|
| `references/testing/cloud-test-runner.md` | current-api | Running tests in the cloud with Open Cloud Luau Execution — Cloud test runner setup. |
| `references/testing/current-api.md` | current-api | Testing Roblox games — Testing rules kept current (2026 API). |
| `references/testing/frameworks.md` | legacy-lessons | Testing: Frameworks — TestEZ/Jest-Lua setup, unit-testing modules, and DI for testability. |
| `references/testing/mocking-integration.md` | legacy-lessons | Testing: Mocking Integration — Mocking engine services, integration tests, and MCP-driven test runs. |
| `references/testing/organization-ci.md` | legacy-lessons | Testing: Organization Ci — Test organization, CI, manual QA workflows, and a worked example. |

## references/tooling

| File | Origin | Purpose |
|---|---|---|
| `references/tooling/ci-workflow.md` | current-api | GitHub Actions CI for a Rojo project — GitHub Actions CI workflow for Roblox. |
| `references/tooling/current-api.md` | current-api | Roblox tooling — Tooling rules kept current (Rojo, Wally, CI). |
| `references/tooling/git-cicd.md` | legacy-lessons | Tooling: Git Cicd — Git workflow, editor setup, CLI CI, and the Lune runtime. |
| `references/tooling/lint-format.md` | legacy-lessons | Tooling: Lint Format — Selene lint config and StyLua formatting rules. |
| `references/tooling/rojo-wally.md` | legacy-lessons | Tooling: Rojo Wally — Rojo sync workflow and Wally package management. |
| `references/tooling/templates.md` | legacy-lessons | Tooling: Templates — Rojo project templates and tooling best practices. |

## references/troubleshooting

| File | Origin | Purpose |
|---|---|---|
| `references/troubleshooting/sharp-edges-critical.md` | legacy-lessons | Troubleshooting: Sharp Edges Critical — Critical production footguns: data loss, currency exploits, receipt handling. |
| `references/troubleshooting/sharp-edges-high.md` | legacy-lessons | Troubleshooting: Sharp Edges High — High-severity footguns: leaks, remote flooding, shutdown timeouts. |
| `references/troubleshooting/sharp-edges-low.md` | legacy-lessons | Troubleshooting: Sharp Edges Low — Low-severity footguns and the severity summary table. |
| `references/troubleshooting/sharp-edges-medium.md` | legacy-lessons | Troubleshooting: Sharp Edges Medium — Medium footguns: mobile part counts, require-time yields, nil gaps, yields. |

## references/ui

| File | Origin | Purpose |
|---|---|---|
| `references/ui/animation-input.md` | legacy-lessons | UI: Animation Input — UI motion with tweens and input handling for mouse, touch, gamepad. |
| `references/ui/current-api.md` | current-api | Roblox UI — UI rules kept current: safe areas, flex, StyleSheets, tokens. |
| `references/ui/foundations.md` | legacy-lessons | UI: Foundations — ScreenGui/PlayerGui model, core GUI instances, text, images, buttons. |
| `references/ui/input.md` | current-api | Roblox input and camera — Cross-platform input: ContextActionService, UserInputService, gamepad, touch. |
| `references/ui/layout.md` | legacy-lessons | UI: Layout — Layout systems (list/grid/page/flex), Scale vs Offset, responsive and safe-area rules. |
| `references/ui/patterns.md` | legacy-lessons | UI: Patterns — Reusable UI patterns (HUD, shop, inventory grid, toasts, modals) plus anti-patterns. |
| `references/ui/styling-frameworks.md` | current-api | UI styling and declarative frameworks — UI styling and framework options (React-lua, Fusion, Vide). |
| `references/ui/hud-and-tutorial.md` | authored | HUD table rules and the accepted tutorial pattern. |

## references/world

| File | Origin | Purpose |
|---|---|---|
| `references/world/current-api.md` | current-api | World building with code — World-building rules: terrain, lighting, art direction, scale. |
| `references/world/art-and-audio-pipeline.md` | authored | Asset sources, batch import, fit across many models, audio. |
| `references/world/blender-pipeline.md` | authored | Blender modeling, UV, PBR, FBX export, Studio import, collision, and the asset audit gate. |

## standards

| File | Origin | Purpose |
|---|---|---|
| `standards/architecture-standards.md` | authored | Standard: Architecture |
| `standards/coding-standards.md` | authored | Standard: Coding |
| `standards/performance-standards.md` | authored | Standard: Performance |
| `standards/quality-standards.md` | authored | Standard: Quality and Verification |
| `standards/security-standards.md` | authored | Standard: Security |
| `standards/ui-ux-standards.md` | authored | Standard: Visual Quality Bar |

## templates/battlegrounds

| File | Origin | Purpose |
|---|---|---|
| `templates/battlegrounds/launch.md` | legacy-lessons | Battlegrounds: Launch — Battlegrounds progression, monetization, performance, and launch checks. |
| `templates/battlegrounds/overview.md` | legacy-lessons | Battlegrounds: Overview — Battlegrounds/BR genre: audience, scope, and architecture blueprint. |
| `templates/battlegrounds/systems.md` | legacy-lessons | Battlegrounds: Systems — Battlegrounds core systems: round flow, kits, zone shrink, respawn. |

## templates/game-project

| File | Origin | Purpose |
|---|---|---|
| `templates/game-project/core-modules.md` | legacy-lessons | Game Project Template: Core Modules — GameManager, DataManager, RemoteHandler, and client controller reference code. |
| `templates/game-project/manual-setup.md` | legacy-lessons | Game Project Template: Manual Setup — Manual scaffolding in Studio without MCP, plus extension points. |
| `templates/game-project/mcp-instructions.md` | legacy-lessons | Game Project Template: Mcp Instructions — Scaffolding the project through MCP Studio tools. |
| `templates/game-project/structure.md` | legacy-lessons | Game Project Template: Structure — Canonical project folder structure and placement rules. |
| `templates/game-project/AGENT_RULES.md` | authored | Project rules: LOCKED list, permissions, per-change checklist. |
| `templates/game-project/GAME_BRIEF.md` | authored | The blank brief the intake interview fills in. |
| `templates/game-project/PLACEHOLDERS.md` | authored | Placeholder register and labelling rules. |
| `templates/game-project/REVIEW_NOTES.md` | authored | Review log format, in the owner's words. |

## templates/horror

| File | Origin | Purpose |
|---|---|---|
| `templates/horror/launch.md` | legacy-lessons | Horror: Launch — Horror progression, monetization, performance, and launch checks. |
| `templates/horror/overview.md` | legacy-lessons | Horror: Overview — Horror genre: audience, scope, and architecture blueprint. |
| `templates/horror/systems-interactions.md` | legacy-lessons | Horror Template: Systems (Interactions) — Jumpscare, flashlight, and door/key systems for the horror genre template. |
| `templates/horror/systems.md` | legacy-lessons | Horror: Systems — Horror core systems: stamina, flashlight, monster AI, objectives. |

## templates/multiplayer

| File | Origin | Purpose |
|---|---|---|
| `templates/multiplayer/blueprint.md` | authored | Template: Multiplayer Arena / PVP |

## templates/obby

| File | Origin | Purpose |
|---|---|---|
| `templates/obby/launch.md` | legacy-lessons | Obby: Launch — Obby progression, monetization, performance, and launch checks. |
| `templates/obby/overview.md` | legacy-lessons | Obby: Overview — Obby genre: audience, scope, and architecture blueprint. |
| `templates/obby/systems.md` | legacy-lessons | Obby: Systems — Obby core systems: checkpointing, stage flow, leaderboards. |

## templates/rpg

| File | Origin | Purpose |
|---|---|---|
| `templates/rpg/launch.md` | legacy-lessons | RPG: Launch — RPG progression, monetization, performance, and launch checks. |
| `templates/rpg/overview.md` | legacy-lessons | RPG: Overview — RPG genre: audience, scope, and architecture blueprint. |
| `templates/rpg/systems.md` | legacy-lessons | RPG: Systems — RPG core systems: stats, quests, inventory, combat, NPCs. |

## templates/runner

| File | Origin | Purpose |
|---|---|---|
| `templates/runner/blueprint.md` | authored | Template: Endless Runner / Obby Runner |

## templates/simulator

| File | Origin | Purpose |
|---|---|---|
| `templates/simulator/launch.md` | legacy-lessons | Simulator: Launch — Simulator progression, monetization, performance, and launch checks. |
| `templates/simulator/overview.md` | legacy-lessons | Simulator: Overview — Simulator genre: audience, scope, and architecture blueprint. |
| `templates/simulator/systems.md` | legacy-lessons | Simulator: Systems — Simulator core systems: zones, collect, pets, rebirth. |

## templates/survival

| File | Origin | Purpose |
|---|---|---|
| `templates/survival/blueprint.md` | authored | Template: Survival |

## templates/tower-defense

| File | Origin | Purpose |
|---|---|---|
| `templates/tower-defense/blueprint.md` | authored | Template: Tower Defense |

## templates/tycoon

| File | Origin | Purpose |
|---|---|---|
| `templates/tycoon/launch.md` | legacy-lessons | Tycoon: Launch — Tycoon progression, monetization, performance, and launch checks. |
| `templates/tycoon/overview.md` | legacy-lessons | Tycoon: Overview — Tycoon genre: audience, scope, and architecture blueprint. |
| `templates/tycoon/systems.md` | legacy-lessons | Tycoon: Systems — Tycoon core systems: droppers, buttons, purchases, plot cloning. |

## templates/starter-kit

| File | Origin | Purpose |
|---|---|---|
| `templates/starter-kit/README.md` | authored | Starter kit: contents and the five rules it encodes. |

## workflows

| File | Origin | Purpose |
|---|---|---|
| `workflows/audit-project.md` | authored | Workflow: Audit Project |
| `workflows/build-from-brief.md` | authored | Workflow: Build From Brief |
| `workflows/build-map.md` | authored | Workflow: Build Map |
| `workflows/code-review.md` | legacy-lessons | Code Review Workflow |
| `workflows/create-new-game.md` | legacy-lessons | Workflow: New Game Creation — I detected **{Genre}** from your description. I will use the {Genre} template to structure your game. Does that sound right, or would you prefer a different genre? |
| `workflows/debug-project.md` | legacy-lessons | Iterative Debugging Workflow |
| `workflows/integrate-mcp.md` | authored | Workflow: Integrate MCP Studio |
| `workflows/integrate-rustudio.md` | authored | Workflow: Integrate Rustudio |
| `workflows/monetization-audit.md` | legacy-lessons | Monetization Audit Workflow |
| `workflows/optimize-project.md` | legacy-lessons | Performance Audit Workflow |
| `workflows/security-audit.md` | legacy-lessons | Security Audit Workflow |
| `workflows/ship-game.md` | legacy-lessons | Publish Checklist |
| `workflows/test-project.md` | authored | Workflow: Test Project |
| `workflows/kit-intake.md` | authored | Workflow: Kit Intake and Scaffold - questions to tested project. |

