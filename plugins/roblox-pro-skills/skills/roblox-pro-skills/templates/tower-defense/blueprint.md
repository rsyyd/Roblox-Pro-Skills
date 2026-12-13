# Template: Tower Defense

<!-- origin: authored -->
<!-- confidence: genre blueprint, original synthesis; verify engine details against current-api references -->

Scope: 4-player co-op wave defense, 15–25 min matches. The loop is placement, economy timing, and
boss pressure.

## Loop

| Scale | Loop |
|---|---|
| 5–10 s | Kill waves → earn cash → place/upgrade towers |
| 1–2 min | Wave clear → intermission → harder wave |
| Match | 20–40 waves, boss at 10/20/30, win = survive 40 |

## Architecture

- `WaveService` (server): spawner, wave table, difficulty curve. Owns all enemy instances.
- `TowerService` (server): placement validation (cost, range, occupancy grid), targeting, damage.
- `EconomyService` (server): cash per kill, wave bonus, sell refunds. All client cash values are
  mirrors.
- `EnemyService` (server): enemy defs, path following, health, rewards.
- Client: HUD (wave, cash, health), placement ghost with grid snapping, range rings, upgrade panel.

## Hard requirements

- **Pathfinding**: predefined waypoints; enemies interpolate. No per-enemy `PathfindingService`
  recalculation mid-wave except for slow movers with explicit budget.
- **Targeting** runs server-side on a fixed cadence (e.g. 4–10 Hz), not per frame; towers store
  range/cost/damage in server config.
- **Placement** is validated against an occupancy grid; the client ghost never places.
- **Enemies** use a pooled set of models; health bars via `BillboardGui` throttled to on-change.
- Boss waves reuse the same spawn service with composed stats; no separate boss service.

## Data model

- Match: `{ wave, cash per player, baseHealth, towers[] = { defId, cell, level } }`.
- Persistent: player stats, unlocks, win history (`references/data/profileservice.md`).

## Verification

- 20 waves with 4 players, 40+ concurrent enemies: server frame < 8 ms, no unbounded instance growth
  (pool reuse confirmed by instance count before/after).
- Sell/refund round-trip matches cash math to the coin.
- Disconnect mid-match: match continues; rejoin restores spectator, not combat state.
