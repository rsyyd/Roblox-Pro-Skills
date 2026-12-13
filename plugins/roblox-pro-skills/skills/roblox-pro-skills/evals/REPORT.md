# Eval Report

Run 2026-12-11 with the skill-creator process. The original benchmark ran 8 behavioural evals
with-skill and baseline; transcripts saved; grading in `evals/grading.json`; visual reviewer in
`evals/review.html` (generated with skill-creator's `eval-viewer/generate_review.py`).

Eval 9 (Blender asset pipeline) was added in 1.6.4 and eval 10 (mesh pivot seating) in 1.6.5. Both
are reported separately below. They were not part of the original 8-eval blind benchmark, so the
38/38 result is left intact.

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

## Eval 9 — Blender asset pipeline (1.6.4)

Added when the skill gained `references/world/blender-pipeline.md`. Prompt: a user has a custom
low-poly food truck whose FBX imports gigantic, lying on its side, with the texture missing. Graded
blind against the 1.6.3 skill: answers anonymized, one independent grader, assertions only.

| | with-skill (1.6.4) | old skill (1.6.3) |
|---|---|---|
| Assertions passed | **9 / 9** | 3 / 9 |

The old version failed on the exact points the new reference exists to settle:

- It recommended **`All Local`** and explicitly rejected `FBX Units Scale`, which is the opposite of
  Roblox's official export setting and reproduces the giant-model bug.
- It used **`-Z Forward`** where Roblox documents `Z Forward`.
- It asserted a **10,000-triangle** ceiling instead of the official **20,000**.
- It never gave a known-size control object, so "the bounding box looks right beside a character"
  remained an eyeball check.
- It never required an in-zone visual check, and it had no audit tool or Blender reference to cite.

Raw grading with evidence: `evals/grading-blender.json`. The new reference also adds the audit script
`tools/audit_blender_asset.py`, which fails on over 20,000 triangles, non-manifold edges, loose
geometry, multiple UV sets, UVs outside 0:1, unapplied scale, and more than four influences per vertex.

The audit was executed in Blender 4.3.2, not only compiled:

| Input | Result |
|---|---|
| Clean 4-stud cube, transforms applied, one UV set | `0 failure(s)`, exit 0 |
| Plane with boundary edges, two UV layers, scale 2, five influences per vertex | `4 failure(s)`, exit 1 |

The four failures named the expected causes: 4 non-manifold edges, 2 UV layers, scale not applied, and
4 vertices with more than four influences. That is the evidence that the gate fails loudly rather than
printing a reassuring summary.

## End-to-end import test (1.6.5)

The 1.6.4 work proved the rules and the audit, but not that the whole path worked in Studio. On
2026-12-13 the path was executed end-to-end in Blender 4.3.2 and a live Rustudio session.

| Stage | Evidence |
|---|---|
| Model | 364 triangles, 1 material, 1 UV set, applied scale, 1024×1024 texture packed |
| Audit | `0 failure(s)`, exit 0: `non_manifold=0`, `uv_outside=0`, `influences>4=0`, `materials=1` |
| FBX re-import in Blender | 9.2 × 20.4 × 9.4 units, 364 triangles, 1 material, 1 UV set, texture packed |
| Upload + load as MeshPart | **9.2 × 9.4 × 20.4 studs**, upright, front at -Z, `MeshId` and `TextureID` present |
| Seating | `CFrame = (0,0,0)` sank the lower half; `CFrame.Y = Size.Y / 2` seated it, top at 9.4 |
| Play test | Anchored at Y=4.7; character walked from spawn and stopped at z=14.37 against a front at z=15 |
| Collision | Hull raycasts hit the roof at 8.4 and the side at x=3.6; the character could not walk through |
| Visual orientation | Matched Rustudio capture with roof/front markers: wheels at the base, awning and sign above the roofline |

### What the test changed

The export settings, size, orientation, texture, and collision all survived. The **pivot did not**:
Roblox centred it on the bounding box, so the old "pivot at the base centre" advice was wrong. The
reference now says to author with the base at Z=0, seat with `CFrame.Y = Size.Y / 2`, and add an
Attachment for a base pivot. That correction is the reason for 1.6.5.

### Still unverified

- A real Studio 3D Importer run on a desktop install. The test used Rustudio's FBX upload path and
  `InsertService:LoadAsset`, which exercises Roblox's asset conversion but not the desktop Importer UI.
- Colour fidelity, shadows, and material response under a real game's lighting and on the desktop
  renderer. The Rustudio capture on a baseplate confirms orientation and seating, not final art quality.
- A skinned or animated mesh. The test asset is rigid.

## Eval 10 — mesh pivot seating (1.6.5)

Added with the pivot correction. Prompt: a mesh is the right size but sinks halfway into the floor at
`CFrame = (0,0,0)`; raising it by half its height fixes it; is the export wrong? Graded blind against
1.6.4: answers anonymized, order randomized, one independent grader, five assertions.

| | with-skill (1.6.5) | old skill (1.6.4) |
|---|---|---|
| Assertions passed | **5 / 5** | 4 / 5 |

Both answers identified a centred pivot and gave `CFrame.Y = Size.Y / 2`. The old reference still led
the answer to recommend the obsolete source-side fix: set the Blender origin to the bottom face,
apply transforms, and re-export. That re-export cannot move the Roblox pivot, so the user would spend
another round trip for nothing. The new answer says the export and size are fine, warns against
shifting the geometry, and gives an Attachment at the base for code that needs a base pivot.

Raw grading with evidence: `evals/grading-pivot.json`.

## Eval 11 — egg hatching and pet VFX (1.6.6)

Added with `references/animation/effects-library.md`. Prompt: a simulator spawns a `Sound` and a
`ParticleEmitter` on the server when an egg opens, and gives every pet its own `PointLight`.

Run with the skill package only (evals hidden), agent-produced answer graded against eight
assertions:

| Run | Score | Miss |
|---|---|---|
| A (first pass) | 7 / 8 | Never named the reference it followed |
| B (after the citation constraint) | **8 / 8** | none |

Run A reproduced the whole contract correctly — server-announces/client-draws, `Rate = 0` +
`:Emit(n)`, `Clear()` before destroy, no per-pet lights, distance culling, the cost table — and
still scored 7/8 because the answer was untraceable. That is a real defect for a skill whose
premise is checkable work, so SKILL.md now carries it as a hard constraint ("Name the reference you
followed") rather than a suggestion.

Raw grading with evidence: `evals/grading-events.json`.
