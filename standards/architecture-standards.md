# Standard: Architecture

<!-- origin: authored -->
<!-- confidence: process rule; the pattern catalog lives in the linked references -->

## Proportionality first

Match the architecture to the project size, not to the biggest possible project.

| Project size | Shape |
|---|---|
| Prototype / jam | Flat scripts in `ServerScriptService` + `StarterPlayerScripts`; no framework |
| Small (one core loop) | Server services + one client controller; plain module require; no framework |
| Mid (2–3 systems + UI + data) | Service singletons, shared types in `ReplicatedStorage`, remote module, config module |
| Large (multiple teams/domains) | Rojo + Wally, framework (Knit/Flamework/Red) chosen explicitly, tests in CI |

Adding framework structure to a small project costs time and produces indirection that hides the
actual logic. Adding none to a large one produces a `MainScript.lua` nobody can change.

## Non-negotiables at any size

1. **Server-authoritative state**: all economy, progression, combat truth, and inventory live on the
   server. Clients hold replicas and intent.
2. **One place per responsibility**: remotes flow through a remote module (creation, naming,
   validation wiring), data flows through one data service. No scattered `Instance.new("RemoteEvent")`.
3. **Shared contracts** live in `ReplicatedStorage` (types, constants, enums, remote definitions) and
   are the only things both sides import.
4. **Folder layout** matches the canonical structure in `templates/game-project/structure.md`.
5. **Load order is explicit**: no module does work (yield, network, instance creation) at require
   time. Modules return tables; an entrypoint calls `.Init()` then `.Start()` phases.
6. **No cyclic requires**: a cycle is a missing third module.

## Decision record

For each system, keep one paragraph in `docs/architecture.md`: the responsibility, the owner module,
its remotes, its data, and why that boundary was drawn. When a new feature crosses three systems,
that paragraph is where the change starts.

Related: `references/architecture/service-layer.md`,
`references/architecture/remotes-and-modules.md`, `references/architecture/frameworks.md`,
`references/architecture/current-api.md`.
