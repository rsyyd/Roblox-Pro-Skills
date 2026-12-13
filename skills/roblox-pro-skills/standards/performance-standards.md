# Standard: Performance

<!-- origin: authored -->
<!-- confidence: budget framework; numeric targets are project-set, see references/rigs/cost-and-data-safety.md -->

## Rules

1. **Budgets before features.** `docs/budget.md` holds the numbers (parts in view, frame budget,
   server memory, bandwidth, remote rate, datastore headroom). Defaults in
   `references/rigs/cost-and-data-safety.md`.
2. **Measure, attribute, fix, re-measure.** No optimization without a baseline and a named top cost
   from the profiler.
3. **Per-frame discipline**: no allocations in steady-state loops, no instance churn, event-driven
   over polling, `task.wait` loops only for coarse jobs.
4. **Replication discipline**: high-frequency state is unreliable, batched, and delta-based; client
   visuals are predicted locally and confirmed by the server.
5. **Map discipline**: `StreamingEnabled` above ~4k parts, merged geometry, LOD, bounded particle
   rates, no unique-texture spam.
6. **NPC discipline**: cap active NPCs, stagger pathfinding cadence, reuse characters, sleep far-away
   NPCs (see `references/npc-ai/scaling.md`).
7. **Data discipline**: debounce writes, batch transactions, stay under 60% of the datastore request
   budget (see `references/data/current-api.md`).
8. **Mobile is the target device** unless the brief says otherwise; test on the lowest tier you
   intend to support.

## Regression guard

Any system with a per-frame loop ships with a cheap instrument (timing or counter) that warns above
budget. Removing the instrument requires a recorded reason.

Related: `references/performance/guide.md`, `references/performance/profiling.md`,
`references/performance/current-api.md`, `agents/performance-engineer.md`.
