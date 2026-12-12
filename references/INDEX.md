# Reference Index

Task-focused entry points. Load a topic file, not the whole folder.

## Roblox development

- Luau: `luau/{current-api,core,types,type-system-deep,oop,async,stdlib,best-practices,deprecated-apis}.md`
- Architecture: `architecture/{current-api,service-layer,remotes-and-modules,frameworks,ecosystem,streaming,best-practices}.md`
- Security: `security/{current-api,remote-validation,server-authoritative-design,exploit-vectors,rate-limiting,checklist,best-practices}.md`; mandatory handler pattern `rigs/remote-auth.md`
- Data: `data/{current-api,basics,profileservice,schema-migration,ordered-and-cross-server,memory-messaging,raw-datastore,best-practices}.md`; safety budget `rigs/cost-and-data-safety.md`
- Networking: `networking/{current-api,players-teams,lobby-rounds,teleport,messaging-matchmaking,patterns,best-practices}.md`
- Gameplay: `gameplay/` (combat, inventory, trading, progression, rounds)
- UI: `ui/{current-api,foundations,layout,animation-input,patterns,styling-frameworks,input}.md`; quality gate `../standards/ui-ux-standards.md`
- Animation/VFX: `animation/` (character, particles/beams, tweens/lighting, sound/camera)
- Performance: `performance/{current-api,guide,profiling}.md`; cost budget `rigs/cost-and-data-safety.md`
- Testing: `testing/{current-api,frameworks,mocking-integration,organization-ci,cloud-test-runner}.md`
- Monetization: `monetization/{current-api,gamepasses-products,pricing-ethics,ads-and-extras}.md`
- Studio toolchains: `studio/` — official MCP, the local Studio bridge, **Rustudio gateway** (`rustudio.md`), SceneSpec, protocol, safety, troubleshooting
- Design: `design/` (core loops, genres/FTUE, difficulty/social, standards)
- Genre look: `reference-games/` — one dossier per template: the reference game, palette sampled from
  the official still, map shape, HUD zones, icon language, and the gap between thumbnail and gameplay.
  Start at `reference-games/README.md`.
- Tooling: `tooling/` (Rojo/Wally, lint/format, git/CI, templates)
- World, physics, NPC, audio, chat, telemetry, Open Cloud, teleport: respective folders

## Runnable examples

- `../examples/cash-cleaner/` — pure state machine + 32 assertions; 8/8 verified in Studio
- `../examples/scene-specs/` — 4 SceneSpecs + JSON Schema, all schema-valid

## Where it came from

Every file opens with an `origin:` header naming the body of work it belongs to: `authored`,
`legacy-lessons`, `current-api`, or `studio-bridge`. The split is for maintenance, so a defect can be
traced to one group. `LICENSE` (Apache-2.0) covers all of it.
