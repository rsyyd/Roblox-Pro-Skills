# Template: Survival

<!-- origin: authored -->
<!-- confidence: genre blueprint, original synthesis; verify engine details against current-api references -->

Scope: a small-team survival experience (4–8 players/server, 20–40 min sessions). Not a Rust-scale
sim; Roblox survival succeeds on readable pressure, not simulation depth.

## Loop

| Scale | Loop |
|---|---|
| 30 s | Gather → craft → survive the night pressure |
| 10 min | Build shelter → expand range → unlock tool tier |
| Session | Day/night cycle with escalating threat, extract/defend at night |
| Return | Daily objectives, base persistence, seasonal modifiers |

## Architecture

- `SurvivalService` (server): world state, day/night, threat director.
- `InventoryService`: authoritative items, stacks, equipment (rig: `remote-auth`).
- `CraftingService`: recipes from server-only config; validates materials, consumes atomically.
- `BuildingService`: placement validation (grid, collision, budget), ownership per plot.
- `NeedsController` (client display only): hunger/thirst/heat bars mirror server values.
- `DataService`: base layout, inventory, unlocks; session-locked, versioned.

Data model: `{ version, unlocks, inventory, base = { plot, parts[] }, stats }`. Base layout stored as
data (part id, position, rotation), not instances.

## Hard requirements

- **Day/night** is server-time driven; clients render the same phase (replicate phase, not timers).
- **Threat director** caps concurrent hostiles by player count and device class; see
  `references/npc-ai/scaling.md`.
- **Building** validates every placement server-side: plot bounds, overlap, part budget, ownership.
  Client preview is cosmetic.
- **Needs** decay server-side; client never writes them. Death penalty is explicit in design.
- **Persistence** writes on meaningful events (craft, build, unlock, night survived), debounced.

## Scope discipline

Cut in this order if time is short: seasons → base sharing → multiple biomes → weather → farming.
Never cut: server-authoritative inventory, building validation, persistence of the base.

## Verification

- Two players: one builds, one tries to place inside the other's plot → rejected.
- Disconnect mid-night → base and inventory intact on rejoin.
- 8 players + full base → frame time within budget on the target device class.

Related: `references/gameplay/inventory-model.md`, `references/npc-ai/current-api.md`,
`references/data/profileservice.md`, `references/rigs/cost-and-data-safety.md`.
