# Test Report

Executed 2026-12-11 on this machine (aarch64, Debian proot, Python 3.13.5). Every claim below lists
the command and observed output. What was not run is stated with the reason.

## Executed and passing

| Check | Command | Observed |
|---|---|---|
| Structural validation | `python3 tools/validate.py` | `192 markdown files \| 0 errors \| 0 warnings` |
| Package assertions | `python3 tests/check_package.py` | `PASS — 0 failed assertion(s)` (7 test groups) |
| Routing test | `python3 tests/check_routing.py` | `24 routes, 63 targets, 0 failures` |
| Origin coverage | part of validator | every reference, template, workflow, and standard carries an origin header |
| Link integrity | part of validator | all relative links resolve; no orphan content files |
| Deprecated-API scan | part of validator | no deprecated API calls in executable (`luau`) fences |
| Packaging | `python3 tools/package.py` | `roblox-pro-skills.zip` + `roblox-pro-skills.skill` written; `testzip()` clean, single root folder `roblox-pro-skills/` |
| Archive integrity | `tests/check_package.py` (dist phase) | `.zip` and `.skill` both pass `zipfile.testzip()`, contain `SKILL.md` + `references/` |
| Frontmatter spec | `tests/check_package.py` | `name` matches directory, description within 1024 chars, allowed keys only |
| Rig content | `tests/check_package.py` | remote-auth/cost-data/publish-gate rigs contain their mandatory sections |
| Routing-test doc | `docs/routing-test.md` | table matches the executed route set; forward references closed |

## Checks performed but requiring caveat

| Check | Caveat |
|---|---|
| Deprecated-API scan | Covers the curated regex list (the deprecation map plus the `LoadCharacter*` and `LoadAnimation` additions). Not a full API-currency audit of every snippet. |
| Link integrity | Local links only; external URLs are not fetched in this environment. |
| Catalog generation | `SKILL_CATALOG.md` purposes are extracted from each file's first purpose line; a file without one falls back to its title. |

## Not executed, and why

| Missing check | Reason | Impact |
|---|---|---|
| Luau typecheck (`luau-lsp` new solver) | `luau-lsp` / Roblox type definitions not available on this aarch64 box | Snippets in `luau` fences are syntactically normalized and deprecation-scanned, but not typechecked. `RemoteGuard` and the save-path module were hand-verified line-by-line instead. |
| StyLua/Selene formatting pass | Binaries not installed | Formatting of embedded examples is not machine-enforced. |
| ~~Live Studio MCP session~~ | Superseded: a Rustudio gateway window was live, and the rig was executed in it (see above). The official Studio MCP and the local bridge remain unexercised. | `run_luau`/`create_instance`/`set_source`/`delete_instances` were observed working; playtests and viewport captures were not run. |
| Skill discovery in a host agent | No OpenCode/[CC]/Codex/Cursor installation here | Frontmatter is spec-validated; discovery itself documented (`COMPATIBILITY.md`), not executed. |
| The upstream project's own validator | Needs its toolchain (luau-lsp, type definitions) | Imported material came from an already-validated tree; every ported file was re-checked with this package's validator instead. |

## Live Studio verification (Rustudio gateway, 2026-12-11)

Studio window `tab1` (place "Baseplate", pid 24718, mode edit) was live through the Rustudio gateway.

| Check | Tool | Observed |
|---|---|---|
| Window/place identification | `rstudio_windows` | 1 live window, place "Baseplate", edit mode |
| RemoteGuard compiles and evaluates | `create_instance` + `set_source` + `run_luau` | module required, 8/8 attack cases matched expectations (`valid` accepted; arity-none, arity-extra, type-swap, NaN, inf, huge-vector, unknown-enum all rejected) |
| Token-bucket rate limiter | `run_luau` | burst of 10 → exactly 6 allowed, 4 dropped; one token recovered after 0.5 s at 12/s refill |
| Test cleanup | `delete_instances` | "Deleted 1 instance(s)" — no residue left in ServerStorage |

Not verified in Studio: the persistence module (needs a place with DataStores enabled and a real
save/load round-trip), and map/SceneSpec flows (no SceneSpec tool in this gateway).

## Honest assessment

Structural, routing, provenance, packaging, and API-currency checks: executed, passing. Semantic
quality (does an agent actually build better with this skill): the pieces that enforce it —
standards, rigs, gates, evidence vocabulary — are in place and machine-checked for presence and
shape, but no end-to-end agent run with a live Studio was possible in this environment.

### Playtest (Rustudio `play` + `run_luau` client + `read_output`)

Harness built in `Workspace/__RigPlaytest` (RemoteEvent `BuyItem` + server `Script` implementing the
rig's pipeline, server-owned price table, 5-token bucket at 10/s). Client fired four attack shapes
from inside Play.

| Attack | Sent | Server result | Verdict |
|---|---|---|---|
| Forged price | `FireServer("sword", 0)` | `accept ... bought sword for 50, cash now 50` — extra arg ignored, **server price used** | blocked |
| Unknown item | `FireServer("godmode")` | `reject ... bad itemId (godmode)` | blocked |
| Wrong type | `FireServer(12345)` | `reject ... bad itemId (12345)` | blocked |
| Flood | 20× `FireServer("shield")` in one frame | 1 accepted (`cash now 10`), 3 rejected on funds, **16 rejected `rate limit`** | blocked |

Cash math: 100 → 50 (sword) → 10 (shield), never negative, never double-charged.

**Pre-existing client errors:** a plain Baseplate Play run produces 29 client errors before any of our
code exists (`CorePackages...TimeToInteractiveTracker`, `Requested module experienced an error while
loading`, `StarterScript:187: Script timeout`) plus one Studio warn. The rig added **0** new errors.
Any future playtest report must subtract this baseline instead of blaming game code.

Cleanup: `stop` returned to edit mode; `delete_instances` removed the harness; tree verified clean.

### Data-safety rig (DataStore round-trip, in-memory Play session)

Studio Play keeps DataStores in memory, so this exercises the real API without touching live data.
Harness: `ServerStorage/__DataRig` (ModuleScript) run with `run_luau({target="server"})`.

| Check | Observed |
|---|---|
| Write + read round trip | `UpdateAsync` then `GetAsync` returned `{version=2, coins=500, items={"sword"}}` |
| Write verification | re-read compared field-by-field, matched (`writeVerified = true`) |
| Migration v1 → v2 | fresh key: wrote v1, migrated to v2, `coins` preserved, `pets` added, second load skipped re-migration |
| Receipt idempotency | `grantOnce("receipt-abc")` → true, repeat → **false**, new id → true |
| Write debounce | two writes inside a 6 s window: first `written`, second `debounced` |
| Cleanup | `RemoveAsync` on the test key; harness deleted; `ServerStorage` verified clean |

### Save path rig rewritten and tested

The original `### The save path shape` snippet in `references/rigs/cost-and-data-safety.md` shipped
broken code: `saveNow(player, {} :: any)` wrote an empty table and `BindToClose` iterated a table whose
values were only `true`. Rewritten as an injectable `createSavePath(store, snapshotFor)` module, then
executed in Studio with a store double:

| Behaviour | Observed |
|---|---|
| First save writes | 1 write, correct key (`UserId`) |
| Second save inside 6 s | **no** write (debounced) |
| `snapshotFor` returns nil | **no** write, entry stays dirty (not reported as saved) |
| `flushAll` after providing a snapshot | writes the real data (`{coins=5}`) |
| Compiled | 1,968 bytes bytecode, no errors |

25 s shutdown deadline still not exercised (Studio Play does not run `BindToClose` teardown).

One honest note: the first migration run reported `from = 2` because that key had already been written
by an earlier test. Re-run on a fresh key produced the expected `1 → 2`. The anomaly was the test, not
the rig — but it is recorded here because it happened.

### UI verified by measurement (Rustudio, live, Android viewport 859×273)

Built a real HUD (`StarterGui/ProHUD`: ScreenGui → Root(UIPadding) → TopBar(Cash, Level) +
ActionBar(Shop, Play) + Toast, plus `HUDClient` LocalScript and `HUDServer` leaderstats).

| Measurement | Result |
|---|---|
| HUD reaches `PlayerGui` in Play | yes |
| `ResetOnSpawn` | false (survives respawn) |
| Cash label bound to leaderstats | "1250" (from server value) |
| Button absolute size | 180 × 56 px (≥ 44 target) |
| Bottom bar inside viewport | yes |
| Contrast: cash gold on top bar surface | **12.8:1** (≥ 4.5 required) |
| Text ramp | 20 / 18 / 16 px (3 of 4 planned sizes in use) |
| Click a button (real `send_input`) | toast text changed "Saved" → **"Play pressed"** — handler fired |

**Bug found in our own standard.** `ScreenInsets = CoreUISafeInsets` did **not** move content:
TopBar stayed at `Y = 8` with `GuiInset.Y = 58`, i.e. underneath the Roblox top bar. Changing
`IgnoreGuiInset` or switching to `DeviceSafeInsets` did not help (measured −50 and 8). The working fix
is explicit padding from `GuiService:GetGuiInset()`:

```luau
root.UIPadding.PaddingTop = UDim.new(0, GuiService:GetGuiInset().Y + 8)
```

After the fix: TopBar at `Y = 66`, gap above inset 8 px, buttons unchanged. Claims corrected in
`standards/ui-ux-standards.md` and `references/ui/current-api.md`; evidence in
`docs/ui-claim-verification.md`.

### Bundled example re-verified from scratch

`examples/cash-cleaner/CleanerState.luau` was copied into Studio as a ModuleScript, compiled
(6,386 bytes), and its 8 checks re-run independently: **8/8 PASS** — owner release, capacity
preservation at all four stations, stale-job rejection across owners, single-charge upgrades, full
sale loop. This is the first artefact in the package proven by execution rather than description.

`examples/scene-specs/*.scene.json` (4 files) validated against `scene-spec.schema.json` with a real
JSON Schema validator: all VALID.

## Snippet compile sweep (Rustudio `get_bytecode`)

All non-`nocheck` Luau fences in the package were extracted and compiled by the live Studio
compiler. 539 snippets, all compiled; 4 failures found and fixed:

| Snippet | Failure | Fix |
|---|---|---|
| `references/architecture/remotes-and-modules.md:230` | `Expected <eof>, got 'local'` — two files' worth of code in one fence | split into two fences; each verified |
| `references/gameplay/inventory-model.md:82` | `Expected identifier when parsing expression, got '{'` — bare table literal is not a statement | rewritten as `type ItemInstance` + typed example value; verified |
| `templates/game-project/core-modules.md:911` | `Expected identifier when parsing method name, got '{'` — `t.field: T = {}` is not valid Luau | named type alias + typed local + assignment; verified |
| `workflows/debug-project.md:125` | `Expected identifier when parsing expression, got ']'` — `[[ --[[ ... ]] ]]` nests long-bracket delimiters | replaced with a plain string + type guard on the target; verified |

Result files and the per-chunk pass/fail record: `/tmp/opencode/compile_results_*.json` (transient;
the summary above is the durable record). A snippet that fails to compile is now a package defect,
not a style note.
