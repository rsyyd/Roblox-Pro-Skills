# Workflow: Audit Project

<!-- origin: authored -->

Use to review an existing game or a finished slice: correctness, security, data, performance,
visual quality, policy. Output is a ranked findings report, not a rewrite.

Run the passes in this order. Security and data findings outrank style; a critical finding stops the
review from reporting "approved".

## Pass 0 — Inventory what you are auditing

- Files (Rojo project) or Studio hierarchy. Record the shape: services, controllers, remotes,
  datastores, UI root, map root.
- Note execution mode: official MCP, local bridge, or static only. This bounds what can be verified.
- Do not modify anything in this pass.

## Pass 1 — Security (highest priority)

Load `references/security/current-api.md` + `references/rigs/remote-auth.md`.

- Enumerate every `RemoteEvent`, `RemoteFunction`, `UnreliableRemoteEvent` and its handlers.
- For each handler, mark which pipeline stages exist: schema, type/range/finite, rate limit, state
  check, ownership, server recompute.
- Search for the classic exploits: client-set currency, client-reported damage, client-set stats,
  `LoadCharacter` on demand, prompt/click handlers without checks, trust in `Humanoid` values from
  the client, unscoped `GetChildren()` writes.
- Check what replicates that shouldn't: secret config, drop tables, admin flags in `ReplicatedStorage`.
- Check purchase handlers for `ProcessReceipt` idempotency.

Deliverable: findings with `file:line`, severity, exploit narrative (one sentence), and fix.

## Pass 2 — Data safety

Load `references/rigs/cost-and-data-safety.md` + `references/data/best-practices.md`.

- One writer per key? Session locking?
- Save triggers, debounce, `BindToClose` deadline, retry policy, migration versioning.
- Kill-test if the environment allows; otherwise mark `Unverified` and say what is missing.

## Pass 3 — Architecture and code

Load `standards/architecture-standards.md`, `standards/coding-standards.md`,
`references/code-review/current-api.md`.

- Server/client responsibility split, shared contracts, load order, cyclic requires.
- Deprecated APIs (`references/luau/deprecated-apis.md`), memory leaks (undisconnected events,
  uncancelled loops), error handling, dead code.
- Proportionality: over-engineering is a finding too. Name the abstraction and what it costs.

## Pass 4 — Performance

Load `references/performance/guide.md` + `references/performance/profiling.md`.

- Measure first: MicroProfiler capture, script-perf stats, memory, network. If no measurement is
  possible, report "no measurement available" rather than predicted bottlenecks.
- Then check the usual suspects: per-frame loops, instance churn, unanchored physics props, remote
  batching, unstreamed large maps.

## Pass 5 — Visual and UX

Load `standards/ui-ux-standards.md`.

- Device matrix check (phone portrait, tablet, 1080p). Captures required to claim a pass.
- Target sizes, contrast, type ramp, state coverage, feedback latency.

## Pass 6 — Policy and shipping

Load `references/rigs/publish-gate.md` and complete the rows for the build's stage. Policy wording
must be re-read from Roblox's current docs — this repo is not the source of truth for policy.

## Report format

```text
Audit: <project> (<date>, mode: official MCP | local bridge | static)
Critical (block ship)
  1. <file:line> — <severity> — <what breaks> — <fix>
High
  ...
Medium / Low
  ...
Unverified
  - <what could not be checked, and why>
Verdict: <approved | blocked on N findings>
```

Fix order: critical → data-loss risk → exploit surface → perf cliffs under load → polish. Re-run the
failing pass after each fix; do not re-audit the whole project to confirm one fix.

Related: `workflows/optimize-project.md`, `workflows/debug-project.md`, `workflows/security-audit.md`,
`workflows/code-review.md`, `workflows/monetization-audit.md`, `workflows/test-project.md`.
