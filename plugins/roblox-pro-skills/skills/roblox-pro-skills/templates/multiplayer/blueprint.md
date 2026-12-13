# Template: Multiplayer Arena / PVP

<!-- origin: authored -->
<!-- confidence: genre blueprint, original synthesis; verify engine details against current-api references -->

Scope: round-based PvP arena (8–16 players). Every technical decision here follows from server
authority over damage, movement, and the round loop.

## Loop

| Scale | Loop |
|---|---|
| 30 s | Fight → KO → respawn or spectate |
| 3 min | Round → winner → intermission → new round |
| Return | Rating/rank, unlock cosmetics, daily challenge |

## Architecture

- `RoundService` (server): round lifecycle state machine, scoring, intermission.
- `CombatService` (server): hit validation (range, LOS, cooldown, facing), damage math.
  See `references/gameplay/combat-architecture.md` and the remote-auth rig.
- `KitService` (server): kit/loadout config; kit validation and assignment, and per-round kit grants.
- `RatingService` (server): rating math on match end only (`references/data/current-api.md`).
- Client: local prediction (swing animation, movement), hit confirmation from server, HUD.

## Hard requirements

- **Clients predict, server decides.** Movement, swing animation, hit sounds play locally on
  action; damage applies when the server validates. Latency must not delay input feel.
- **Hit validation** rejects: dead attacker, dead target, out-of-range, on cooldown, no line of sight,
  team damage. Aim assist is client-only.
- **Round state machine**: JOINING → RUNNING → ENDED → INTERMISSION; transitions server-only; player
  join mid-round goes to spectator, not combat.
- **Rate limits**: swings, ability casts, pings. PvP games are the primary remote flood target.
- **No persistent advantages**: kits are balanced or cosmetic; rating affects matchmaking only.

## Matchmaking / servers

- Use `TeleportService` with reserved servers for private matches (`references/teleport/current-api.md`).
- For small scope, keep one server with round flow; reserve complexity for the matchmaking service.

## Verification

- Two test clients, one with artificial latency (150 ms): input feel stays instant, damage applies
  once per validated hit.
- Kill during round end window: no cash/XP award duplication.
- Flood test on combat remote: sustained 100 calls/s per player causes no server errors, no
  duplicate damage.
- 16 players: server frame < 8 ms, bandwidth per player within budget.
