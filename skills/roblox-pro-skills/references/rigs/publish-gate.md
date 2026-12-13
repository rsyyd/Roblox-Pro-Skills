# Rig: Publish Gate

<!-- origin: authored -->
<!-- confidence: process gate; Roblox policy items link to the official docs and must be re-checked at publish time -->

Nothing is called "ready" because code compiles. A build passes the gate only when every row below
is **observed**, not assumed. Each row names the evidence required. "Checked" means a tool or a
person produced output, and the output is recorded in `docs/publish-evidence.md`.

## Verification vocabulary

Use these exact words in every status report, plans, and handoffs:

| Word | Means |
|---|---|
| Implemented | Code exists and is wired into the game |
| Static-check passed | Selene/StyLua/luau-lsp (or the validator in this repo) passed on the changed files |
| Tested | A test or playtest executed and its result was observed (say how) |
| Visual-checked | A screenshot or viewport capture was inspected for this change |
| Unverified | None of the above; state what is missing and why |

Never upgrade a row to Tested because it "looks right" or because a similar row passed earlier.

## Gate rows

### Gate A — Function (every build)

| # | Check | Evidence |
|---|---|---|
| A1 | Spawn → first 30 s playable loop works | Playtest note with what was done and observed |
| A2 | Every remote handler passes the attack-case table | `references/rigs/remote-auth.md` + notes per remote |
| A3 | Save/load round-trip survives a server kill | Kill-test recorded (device/session or Studio) |
| A4 | Purchases are receipt-idempotent | Manual purchase + reconnect note (Dev Product) |
| A5 | No server output errors or infinite-yield warnings in a 3-minute session | Dev Console capture |
| A6 | Respawn, rejoin, and team-switch paths do not leak connections | Observed after 3 respawns (client script count stable) |

### Gate B — Quality

| # | Check | Evidence |
|---|---|---|
| B1 | UI legible at phone (portrait), tablet, 1080p, and 4K | Four captures, one per class |
| B2 | Touch, mouse, and gamepad all reach every interactive element | Input matrix note |
| B3 | Frame time within the cost budget on the lowest target device | `docs/budget.md` measurement |
| B4 | Accessibility: contrast ≥ 4.5:1 for body text, interactive targets ≥ 44 px | Checked values, or tooling output |
| B5 | Content matches the design brief (loop, progression pacing, monetization framing) | One-line sign-off against the brief |

### Gate C — Policy and safety (Roblox)

| # | Check | Evidence |
|---|---|---|
| C1 | No client-trusted economy, no fake rewards or "free Robux" patterns | Code review note |
| C2 | Text/label content follows Roblox community standards; no external links in UI or chat | Search of string literals |
| C3 | Age-appropriate by design; no gambling-like paid randomness without disclosure and odds | Design note |
| C4 | Data handling: only necessary personal data collected, nothing secrets in client code | Data inventory |
| C5 | Third-party code and assets are licensed and attributed | `CREDITS.md` updated in the game repo |

Re-read the current official policy pages before publishing; rules change and this gate's wording is
not the source of truth. Record the date the policies were checked.

### Gate D — Delivery

| # | Check | Evidence |
|---|---|---|
| D1 | Place published with correct name, description, icon, thumbnails, genre | Published listing inspected |
| D2 | Private server / join settings match the design | Settings screenshot |
| D3 | Analytics events present for FTUE, retention, and monetization funnels | Event list with names |
| D4 | Rollback plan exists (previous version saved, datastore untouched by code change) | Version id noted |
| D5 | A 24 h post-launch watch plan exists (crash rate, error budget, retention) | Plan written |

## Gate output format

Paste this into `docs/publish-evidence.md` per build. Rows you cannot evidence stay `Unverified`
and block the gate:

```text
Build: <version> (<date>)
A1 Tested       — joined, finished first loop, note: ...
A2 Static-check — RemoteGuard schema reviewed for 6 remotes; attack table passed for UseSkill
A3 Unverified   — kill test blocked: no test place with persistence
...
Verdict: BLOCKED on A3, C5
```

## False gates to refuse

- "It works in Studio Play Solo" — Play Solo hides replication and latency bugs.
- "No errors in output" — errors may be swallowed by `pcall`; check game state too.
- "The screenshot looks fine" — one viewport capture is not a device matrix.
- "The validator passed" — the validator checks structure and API currency; it cannot see gameplay.

Related: `workflows/audit-project.md`, `workflows/ship-game.md`, `references/testing/current-api.md`,
`references/troubleshooting/sharp-edges-critical.md`.
