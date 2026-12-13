# Eval Report

Run 2026-12-11 with the skill-creator process. All 8 behavioural evals executed with-skill and
baseline; transcripts saved; grading in `evals/grading.json`; visual reviewer in `evals/review.html`
(generated with skill-creator's `eval-viewer/generate_review.py`).

## Result

Graded blind: two independent graders, answers anonymized and order randomized, keymap withheld.

| | with-skill | baseline |
|---|---|---|
| Assertions passed | **38 / 38 (100%)** | 18 / 38 (47%) |
| Delta | **+52.6 points** | |
| Evals won | **8 / 8** | 0 |

A first self-graded pass put the baseline at 20/38; the blind graders were stricter and found
assertions that were asserted-but-not-delivered. The blind number is the one reported.

| # | Eval | with-skill | baseline |
|---|---|---|---|
| 1 | hostile remote handler | 6/6 | 4/6 |
| 2 | data loss on shutdown | 5/5 | 4/5 |
| 3 | mobile UI broken | 5/5 | 3/5 |
| 4 | tycoon from scratch | 5/5 | 2/5 |
| 5 | deprecated API check | 4/4 | 3/4 |
| 6 | studio edit safety | 5/5 | 1/5 |
| 7 | false "ready to publish" | 4/4 | 2/4 |
| 8 | lag without measurement | 4/4 | 1/4 |

Baseline failures cluster where a generic assistant pattern-matches: it lists speculative fix tips
instead of gating on measurement (8), declares readiness from a checklist instead of evidence (7),
and pretends to act on Studio without identifying the place (6).

## What the baselines taught the skill (fixed)

1. **ProfileStore** — baseline recommended the maintained successor to ProfileService; our reference
   was written only for the older library. `references/data/profileservice.md` retitled and rewritten
   to cover both, with a maintenance check before recommending either.
2. **`player:LoadCharacter()` is Deprecated** — the official Creator page marks it deprecated with
   `LoadCharacterAsync` as the supported call. Baseline claimed it was fine; our map was right. Kept,
   now with the doc URL and a checked date.
3. **Two-file example in one fence** — a real compiler rejected it; split.
4. **`t.field: T = {}` is not Luau** — compiler rejected; rewrote with a type alias + typed local.
5. **Nested `]]` closed a long string** — compiler rejected; plain string + type guard.

## Verification beyond the evals

- **539 Luau snippets** compiled with the live Studio compiler via Rustudio `get_bytecode`. 4 failed;
  all 4 fixed and re-verified.
- **RemoteGuard exercised in Play**: 4 attack shapes (forged price, unknown item, wrong type, 20-call
  flood) all rejected as designed; cash math exact; 0 new errors over a 29-error pre-existing
  Baseplate noise baseline. Detail in `../TEST_REPORT.md`.
- Anthropic's own `quick_validate.py`: `Skill is valid!`.

## Remaining gaps

- ~~DataStore round-trip not executed~~ — now executed: write/read, verification, migration,
  receipt idempotency and debounce all observed in a Play session (`../TEST_REPORT.md`).
- ~~No independent blind grader~~ — now done; see the blind result above.
- DataStore testing used Studio's in-memory DataStores. A production-shaped test (real API Services,
  real throttling, 100-player shutdown) is still not executed.
- No second iteration: the deltas were large and the failures were baseline-side, so a rewrite pass
  was not justified. Re-run when a real user reports the skill mis-answering.
