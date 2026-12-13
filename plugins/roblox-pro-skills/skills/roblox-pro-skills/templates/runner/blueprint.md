# Template: Endless Runner / Obby Runner

<!-- origin: authored -->
<!-- confidence: genre blueprint, original synthesis; verify engine details against current-api references -->

Scope: endless runner / auto-runner or movement-based endless obstacle course. 5–15 min sessions,
mobile-heavy audience.

## Loop

| Scale | Loop |
|---|---|
| 1–3 s | Dodge → jump → land next segment |
| 30 s | Distance milestone → reward → risk/reward speed ramp |
| Session | Best distance, run upgrade purchases, daily mission |

## Architecture

- `RunService` (server): run lifecycle, distance tracking, leaderboard submission.
- `SegmentService` (server): chunk spawning ahead of the runner, recycling behind; deterministic
  pattern tables.
- `UpgradeService` (server): per-run and persistent upgrades (rig: `remote-auth` for purchases).
- Client: input handling only (tap/space swipe), camera, UI; **no client-side distance authority**.

## Hard requirements

- **Distance is server-derived** from validated checkpoints or authoritative position sampling at a
  capped rate. Never trust a client-submitted distance.
- **Server-authoritative position** with a server-validated speed cap, because the gameplay is
  literally "don't hit things": a client that can move freely isn't playing an obby.
  Reject impossible accelerations, teleports beyond tolerance, and movement while dead.
- **Obstacle collision** is server-validated at the checkpoint level: obstacles that kill must be
  server-triggered (server owns the server-side hitboxes or triggers), not client-declared.
- **Spawning** recycles pooled segment models; instance counts stay flat over a long run.
- **Latency tolerance**: input-based movement only (no "server moves you with 200 ms input lag").

## Data model

- Persistent: best distance, coins, unlocks, daily mission state.
- Leaderboard: OrderedDataStore by all-time and weekly (see `references/data/ordered-and-cross-server.md`).

## Verification

- Fuzzed input: rapid taps, reverse direction, packet loss (client teleport attempt) → no reward, no
  progress.
- 30-minute continuous run: instance count stable, frame time stable.
- Reconnect mid-run: no double-submission to the leaderboard (idempotent submit by run id).
- Mobile portrait and landscape both playable.
