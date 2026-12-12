# Workflow: Test Project

<!-- origin: authored -->

Testing is evidence, not reassurance. A test exists to catch a specific failure and report the
observed result. Do not claim playtest when only static checks ran.

## Test pyramid

1. **Static** — validate skill/project syntax, Luau typecheck, StyLua, Selene, link checks. Every
   changed file, every run.
2. **Unit** — pure logic modules (currency math, progression thresholds, inventory mutations). Run in
   Lune or TestEZ. Deterministic, no Roblox services.
3. **Integration** — service collaboration (purchase → grant → save, combat → damage → respawn).
   Mock only external services, not the boundary under test.
4. **Playtest** — real Studio server + ≥ 2 clients for replication, remotes, respawn, network
   ownership, UI. Repeat at mobile emulation.
5. **Visual** — viewport captures at target classes. A game can pass unit tests and still be unreadable.
6. **Load** — expected concurrency or bot equivalent; collect MicroProfiler/Dev Console numbers.

## Before a test

- Name the behavior and the failure it catches.
- Isolate writes to live DataStores, economy, purchases, moderation, or Open Cloud. Use a test place
  and test keys; never test a live place key.
- If the test runs ordinary project code through Studio MCP, treat it as privileged code; inspect it
  first. Use a working copy and disable external writes.

## Test matrix (minimum shippable loop)

| System | Happy path | Adversarial path | Lifecycle path |
|---|---|---|---|
| Remote | Valid intent accepted | Wrong type, NaN, flood, spoofed target rejected | Player leaves during action |
| Persistence | Save then load same data | API failure/retry | Server shutdown / player rejoin |
| Purchase | Receipt grants item once | Duplicate `PurchaseId` grants once | Reconnect after interrupted receipt |
| Combat | Valid hit damages target | Out of range / dead / cooldown rejected | Attacker/target respawns |
| UI | Every control usable | Empty/full/error state | Respawn, viewport resize, device input |
| Round flow | Start/finish/award | Join during round, disconnect | Server empties mid-round |

## Reporting

Record what executed and observed in `docs/progress.md` or `docs/publish-evidence.md`:

- command/tool and parameters,
- Studio mode and active place (if applicable),
- observed output, not inferred output,
- failures and environment limitations.

Status words are defined in `references/rigs/publish-gate.md`. If a tool isn't available, report the
next manual test precisely; do not claim an equivalent test passed.

Related: `references/testing/current-api.md`, `references/testing/frameworks.md`,
`references/testing/mocking-integration.md`, `references/rigs/publish-gate.md`.
