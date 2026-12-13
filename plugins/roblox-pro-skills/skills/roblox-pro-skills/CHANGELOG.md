# Changelog

All changes to this skill package. Dates are local (UTC+0).

## 1.6.6 — 2026-12-13

Event-effect library, and corrections where the animation, audio, UI, and asset references had
drifted from the current engine API.

### Added
- `references/animation/effects-library.md` — the missing recipe set for the three effects every
  simulator ships: **admin/server events**, **egg hatching**, and **pet effects**. Each has a
  timing table (shake → charge → crack → burst → reveal), one-shot emitter rules (`Rate = 0` +
  `:Emit(n)`), the server-announces / client-draws split, the sound layer, a per-screen cost
  budget, a failure-mode table, and a verification list.
- SKILL.md routes "add an effect" (entry 7, plus a row in "When to read what");
  `references/INDEX.md` and `SKILL_CATALOG.md` list the new file; two routing test cases
  (`egg hatch pet vfx`, `admin event effect`).

### Fixed
- `references/animation/best-practices.md`: animation-event audio now uses
  `track:GetMarkerReachedSignal(name)`; a fixed `task.wait` delay drifts when animation speed changes.
  Added a Related block pointing at the effects library and the audio stack.
- `references/animation/character-animation.md`: priority table ordered `Core < Idle < Movement <
  Action < Action2 < Action3 < Action4`; added track events, preload/reuse rules, the per-Animator
  track cap, owner/shared-asset requirement, and where to play (client for own character, server for
  NPCs, gameplay outcomes still server-validated).
- `references/animation/sound-camera.md`: header now distinguishes the classic `Sound` recipes from the
  `AudioPlayer` graph and points at `references/audio/current-api.md`; marker-not-timer rule for
  marker audio.
- `references/audio/current-api.md`: `AudioEmitter:SetDistanceAttenuation` only applies when
  `DistanceAttenuationMode == Custom`; note `EmitterSize`, `AudioPlayer:Play(atTime?)`,
  `AudioPlayer.Volume`, and `AudioAnalyzer.WindowSize`.
- `references/world/current-api.md`: `Highlight` has a client cap of ~255 instances and **disabled
  highlights still count**; one-shot particles fail with a continuous `Rate`; clear before destroy.
- `references/ui/current-api.md` and `standards/ui-ux-standards.md`: respect the reduced-motion
  style query; built-in style queries named explicitly.
- `references/ui/foundations.md`: `SurfaceGui` input requires `PlayerGui` ancestry and
  `CanQuery = true` on the part; parented to `Workspace` the buttons are dead.
- `references/world/blender-pipeline.md`: added an explicit **LOD set** recipe (`RenderFidelity`
  switches fidelity on one mesh; repeated assets need authored low variants) and a **collision
  proxy for walkable surfaces** section.

### Changed
- Version 1.6.6 in `SKILL.md` frontmatter and `plugin.json`.

### Tested
- `tools/validate.py`: 234 markdown files, 0 errors, 0 warnings.
- `tests/check_package.py`: PASS, 0 failed assertions.
- `tests/check_routing.py`: 40 routes, 102 targets, 0 failures.
- Eval 11 (`egg-hatch-and-pet-vfx`) added; result recorded in `evals/REPORT.md`.

## 1.6.5 — 2026-12-13

End-to-end import test in Rustudio with Blender 4.3.2; correct the pivot guidance.

### Fixed
- `references/world/blender-pipeline.md`: Roblox **re-centres the MeshPart pivot on its bounding
  box**. A base origin set in Blender does not survive as the pivot, so the old "pivot at the base
  centre" step was wrong. The file now says to author with the base at Z=0, seat with
  `CFrame.Y = Size.Y / 2`, and add an Attachment at the base if game code needs a base pivot.
- Added the "floats or sinks by half its height" failure row and a **Seating** row in the
  verification gate.
- `tools/audit_blender_asset.py` now warns when a mesh base is not at Z=0, pointing at the seating
  rule instead of leaving the pivot surprise for Studio.

### Tested
- Built a 364-triangle food-truck mesh in Blender 4.3.2: one material, one UV set, applied scale,
  one 1024×1024 embedded texture. `tools/audit_blender_asset.py` reported 0 failures.
- Re-imported the FBX into a clean Blender scene: 9.2 × 20.4 × 9.4 units, 364 triangles, texture
  packed.
- Uploaded the FBX through Rustudio and loaded it as a MeshPart: 9.2 × 9.4 × 20.4 studs, upright and
  front-facing, with a MeshId and TextureID. `CFrame = (0,0,0)` left the lower half below the floor;
  `CFrame.Y = Size.Y / 2` seated it.
- Play test: the anchored truck stayed at Y=4.7; a character walked from spawn and stopped at the
  front face (z=14.37 against the truck front at z=15), proving collision.
- Visual check: a Rustudio capture with roof and front markers showed the wheels at the base and the
  awning/sign above the roofline, matching the Blender baseline. The earlier "awning at the bottom"
  impression came from the half-buried placement, not the mesh.
- Eval 10 (`mesh-pivot-seating`) added for the pivot symptom; blind-graded **5/5** with 1.6.5 against
  **4/5** with 1.6.4. The old answer still recommended re-exporting to move the pivot.

## 1.6.4 — 2026-12-13

Blender asset pipeline, from blockout to a MeshPart that passes a phone playtest.

### Added
- `references/world/blender-pipeline.md` — the production path that was missing between "make a mesh"
  and "ship it": source choice, official mesh limits, 1 unit = 1 stud setup, FBX unit scale and axes,
  topology, UV/texel budgets, the five PBR maps, rigging limits, Studio import fields, collision
  fidelity, scene budgets, a failure table, and an evidence-based verification gate.
- `tools/audit_blender_asset.py` — runs inside Blender and fails on over 20,000 triangles,
  non-manifold or boundary edges, loose geometry, multiple UV sets, UVs outside 0:1, unapplied scale,
  more than four influences per vertex, and multiple material slots. Executed in Blender 4.3.2: a
  clean cube reports 0 failures and exits 0; a deliberately broken plane reports four failures
  (non-manifold, two UV layers, unapplied scale, five influences) and exits 1.
- `SKILL.md` route, `workflows/build-map.md` hand-off, and `references/INDEX.md` / `SKILL_CATALOG.md`
  entries for the new reference.
- Eval 9 (`blender-asset-pipeline`) covering a natural "can you make me a low-poly asset" request.
  Blind result: 9/9 with the new reference, 3/9 with 1.6.3; the old answer recommended `All Local`,
  used `-Z Forward`, and asserted a 10,000-triangle ceiling. Detail in `evals/REPORT.md`.

### Changed
- Package counts: 234 markdown files, 146 in the reference library. Marketplace descriptions follow.

## 1.6.3 — 2026-12-13

Fix claude.ai marketplace sync: the plugin now lives in a subdirectory.

### Fixed
- claude.ai showed **1 plugin gagal validasi** for the root-level plugin (`"source": "."`). claude.ai's
  personal marketplace sync skips a plugin whose source is the marketplace root; the same plugin in a
  subdirectory syncs. The plugin now lives at `plugins/roblox-pro-skills/` and the marketplace entry uses
  `"source": "./plugins/roblox-pro-skills"`.
- `tests/check_marketplace.py` now fails if the plugin source is the marketplace root, so this layout
  cannot regress.
- The nine `agents/*.md` role prompts now carry `name` and `description` frontmatter, so they are
  self-describing and usable as agent definitions when a host copies them out. They remain skill-internal
  role prompts, not plugin-level subagents.

### Changed
- Skill path is `plugins/roblox-pro-skills/skills/roblox-pro-skills/`. Docs, CI, and package output paths
  follow.
- `tests/check_package.py` discovers build output up to the repository root.

## 1.6.2 — 2026-12-13

Claude plugin marketplace packaging.

### Added
- `.claude-plugin/marketplace.json` — one plugin, `roblox-pro-skills`, with `source: "."` so the
  repository root is the plugin.
- `.claude-plugin/plugin.json` — name, display name, version, author, repository, and Apache-2.0
  licence, matching the marketplace entry.
- Root `README.md` — Claude Code and claude.ai marketplace installs, plus the Agent Skills folder route.
- `tests/check_marketplace.py` — asserts the marketplace entry, plugin manifest, and skill folder agree
  on the plugin name and that the skill frontmatter is valid.
- `INSTALL.md` — Claude Code and claude.ai marketplace sections.

### Changed
- The skill moved from the repository root to `skills/roblox-pro-skills/`, the standard plugin and
  claude.ai layout. Internal links, `tools/package.py`, the validator, and the `.skill` package are
  unchanged relative to the skill folder.
- `tests/check_package.py` accepts the build output at the skill, parent, or repository root.
- CI runs the marketplace check and validates from the skill folder.
- `ARCHITECTURE.md` and `COMPATIBILITY.md` describe the marketplace layout.

### Still unverified
- No Claude Code or claude.ai client is installed on this machine, so adding the marketplace and
  installing the plugin were validated structurally but not executed here. The folder install path
  remains the fallback.

## 1.6.1 — 2026-12-12

Measure a niche yourself, and the prompts that open each phase.

### Added
- `tools/market_probe.py` — walks the Explore search, follows `pageToken`, fetches details in batches of
  50, and reports total CCU, top-3 and top-10 share, liveness tiers, the favourite-to-visit ratio, and
  the sub-genres by CCU. Stdlib only; writes nothing outside `--out`. Verified live: `--query obby
  --pages 2` measured 80 games, 180,920 CCU, top-3 share 21.2%, relevance 67.5%.
- A **relevance** check, because Roblox search pads thin results. A nonsense query still returned 40
  games and 1.8 million concurrent players with a confident concentration figure; the probe now reports
  the share of returned games whose name matches the query, and warns under 45%.
- `references/design/market-remeasure.md` — the procedure behind that script: the two endpoints, the
  dedupe rule, the formulas, how to read each shape, and the cautions. Including the one that matters:
  both endpoints are undocumented, so a failure is reported, never filled in with guessed numbers.
- `references/design/prompt-library.md` — copy-paste prompts for intake, scaffold, vertical slice,
  review round, and publish. Each names the route files so the prompt stays short.

### Changed
- `references/design/market-fit.md` now points at the re-measure recipe instead of standing as the only
  source of market numbers.
- `SKILL.md`, `references/INDEX.md`, and `SKILL_CATALOG.md` route to the new files. `tests/check_routing.py`
  covers both topics: 38 routes, 97 targets.

## 1.6.0 — 2026-12-12

The build path from zero: an owner interview, a tested scaffold, and the review loop that keeps a
project from drifting away from what was asked.

### Added
- `workflows/kit-intake.md` — setup checks, the interview rounds, brief sign-off, scaffold, and the
  first-session vertical slice.
- `references/design/intake-interview.md` — the R0–R10 question bank, with the failure each question
  prevents, plus the "always, no question needed" rules.
- `references/design/review-loop.md` — milestone order, the seven-step change loop, and a mistake file
  of 50+ entries, each with the rule it produced.
- `references/design/market-fit.md` — niche evidence for a small team: what the measured sample of about
  42,000 games says, and the four limits on reading it.
- `templates/starter-kit/` and `tools/new_project.py` — a runnable Rojo project: `Config/` for every
  number, one `Net.luau`, `DataService` with retries, autosave, shutdown save and migration, a
  server-authoritative purchase with a rate limit, a code-built HUD, and Lune tests. Verified end to
  end in this environment: `rojo build`, `selene` (0 errors), `stylua --check`, and 6 Lune assertions,
  printing `ALL CHECKS PASSED`.
- `templates/game-project/` — `GAME_BRIEF.md`, `AGENT_RULES.md` (the LOCKED list), `REVIEW_NOTES.md`, and
  `PLACEHOLDERS.md`, copied into a new project by the scaffold.
- `references/gameplay/game-feel.md`, `references/ui/hud-and-tutorial.md`,
  `references/monetization/economy-balance.md`, `references/monetization/publishing-store.md`,
  `references/networking/social-and-events.md`, `references/world/art-and-audio-pipeline.md`,
  `references/studio/owner-session.md` — the working knowledge the loop assumes, including worked
  control, HUD, tutorial, balance-probe, store-page, leaderboard, and asset-batch examples.
- Ten routing cases for the new entry points; 36 routes, 91 targets, 0 failures.

### Fixed
- `tests/check_package.py` reachability test was vacuous: it compared `path.parts[0]` on resolved
  absolute paths, so the content set was always empty and orphans could never fail. It now uses
  `relative_to(ROOT)`, and the twelve real orphans it found are linked.
- Every placeholder code fence and missing `origin:` header in the new material caught by
  `tools/validate.py` before commit.

### Changed
- `SKILL.md` route table and "when to read what" point at the intake, scaffold, Studio session, and
  review loop.
- `references/INDEX.md`, `templates/README.md`, `workflows/README.md`, `agents/skill-router.md`,
  `examples/README.md`, `SKILL_CATALOG.md`, and `README.md` updated for the new files and counts
  (230 markdown, 142 references).
- `docs/final-report.md` marked historical so its v1.1.0 counts stop posing as current.

## 1.5.0 — 2026-12-12

Five reference stills per genre template, 55 in total, and a guard that no longer spells out what it
bans.

### Added
- 55 official Roblox stills in `assets/examples/`, five per template: key art, gameplay, map, detail,
  and UI frames where the game publishes them. Marketing text and logos were cropped out where they
  covered the frame; no scene content was generated or retouched.
- `assets/examples/SOURCES.md` now lists all 55: game, creator, place ID, universe ID, asset ID, and
  the specific thing to read from each frame.
- A `Stills` row in every genre dossier, pointing at its five images and the manifest.

### Changed
- `tests/check_package.py` requires at least five images per template and checks PNG or JPEG
  dimensions instead of PNG only.
- The banned-word guard assembles its patterns from code points, so the test file itself contains
  none of the strings it rejects.
- Repository history squashed to one clean commit. Release pages `v1.1.0`–`v1.4.0` are notes-only and
  their tags point at the current tree; `v1.5.0` is the only release with downloads.

### Removed
- The old release binaries (`v1.1.0`–`v1.4.0`) and the history behind their tags. The binaries are
  archived outside the repository.

## 1.4.0 — 2026-12-12

One licence, one author, and reference art for every genre template.

### Changed
- `LICENSE` is Apache License 2.0, Copyright 2026 rsyyd, and covers the whole package. The separate
  notices file and the two extra licence texts are gone.
- Every content file keeps its `origin:` header, but the parenthetical licence notes are removed. The
  header now only names the group a file belongs to, which is useful when a defect turns up and you
  want to know which batch to inspect.
- Prose that explained a licensing split was rewritten: README, SKILL, integration report, conflict
  log, architecture, references index, catalog, and the final report.

### Removed
- `assets/brand/` — inherited banner, logo, and social card. They were another project's identity,
  not this skill's.
- `THIRD-PARTY-NOTICES.md` and the two bundled licence texts.

### Added
- Eleven genre dossiers in `references/reference-games/` — battlegrounds (RIVALS), game-project
  (Brookhaven), horror (DOORS), multiplayer (BedWars), obby (Tower of Hell), rpg (Blox Fruits and
  Fisch), runner (Sonic Speed Simulator), simulator (Grow a Garden), survival (99 Nights in the
  Forest), tower-defense (Toilet Tower Defense), tycoon (Restaurant Tycoon 3). Each records the palette
  sampled from the official still, map shape and scale, HUD zones, icon and map-marker language, and
  an explicit thumbnail-versus-gameplay gap, because a thumbnail is staged marketing rather than a
  screenshot of play.
- Twelve official Roblox thumbnails in `assets/examples/`: one per genre template, plus a second RPG
  still so the character style (Blox Fruits) and the map style (Fisch) are separate references.
  Creator, place ID, and the exact thing to read from each frame are in `SOURCES.md`. They stay the
  property of their creators and are excluded from the package licence.
- A packaging assertion that the archive contains `LICENSE` and no notices file, and a content scan
  that fails the build if another licence or an outside author name reappears anywhere.

## 1.3.0 — 2026-12-11

Licence change.

### Changed
- `LICENSE` became Apache License 2.0, Copyright 2026 rsyyd.
- Attribution moved into a single notices file, with the boundary between original and imported
  material stated per file group.
- The old licence file and the two extra texts were removed in favour of that notices file.

## 1.2.0 — 2026-12-11

Wording pass. No engine claims changed.

### Changed
- Outside project names removed from the package; the only place they survived was the notices file.
- `Source A/B/C` and `Tier 1/2/3` labels replaced with origin headers: `origin: authored`,
  `origin: legacy-lessons`, `origin: current-api`, `origin: studio-bridge`. "Tier" now means only a
  progressive-disclosure level, so the two ideas stop colliding.
- Prose rewritten for plain voice across `README.md`, `SKILL.md`, `INTEGRATION_REPORT.md`,
  `CONFLICT_RESOLUTION.md`, `ARCHITECTURE.md`, `COMPATIBILITY.md`, `STABILITY.md`, and the folder
  READMEs. Fewer colon-and-clause sentences, more sentences that say one thing.
- `SKILL_CATALOG.md` regenerated from the new headers.

### Removed
- `references/vendor/` and its 25 copied files. A blanket rename had corrupted them, and a file
  labelled "verbatim" that is not verbatim is worse than no file. The bridge contract is documented
  in `references/studio/` instead, and the bridge installs from its own project.

### Known limitation
- Nine references from the older layer still assert engine behaviour that was never re-run. They
  carry a dated currency note rather than a false claim of verification.

## 1.1.0 — 2026-12-11

Standards pass against the Agent Skills spec and the skill-creator guidance, verified with a live
Studio.

### Changed
- `SKILL.md` description rewritten to 746 characters with genre/API/toolchain trigger keywords
  (was 279, too generic to fire on real Roblox prompts). Validated with `quick_validate.py`:
  `Skill is valid!`.
- `SKILL.md` gained a "When to read what" table so routing does not depend on guessing.
- `references/data/profileservice.md` retitled to cover **ProfileService and ProfileStore**, with a
  maintenance check before recommending either; ProfileStore named the default for new projects.

### Verified
- All 8 behavioural evals with-skill vs baseline, graded **blind** (anonymised, independent graders):
  **38/38 vs 18/38 (+52.6 points), 8/8 evals won**; `evals/REPORT.md`, `evals/grading.json`,
  `evals/review.html`.
- DataStore round-trip, write verification, v1→v2 migration, receipt idempotency, and write debounce
  observed in a Play session (`TEST_REPORT.md`).
- `RemoteGuard` exercised inside a real Play session: forged price, unknown item, wrong type, and a
  20-call flood all rejected; cash 100 → 50 → 10; zero new errors.
- Every Luau snippet compiled by the live Studio compiler; 4 failures found and fixed.
- `Player:LoadCharacter()` confirmed Deprecated on the official Creator page (2026-12-11).

### Added
- `STABILITY.md` — what is proven, what is not, and the ordered backlog to close the gaps.
- Reachability test (every content file must be reachable from `SKILL.md`) and a placeholder test
  (no unimplemented-work markers in shipped content) in `tests/check_package.py`.

### Fixed
- **The save-path rig shipped broken code** (`saveNow(player, {} :: any)` wrote an empty table;
  `BindToClose` iterated a table of booleans). Rewritten as an injectable `createSavePath` and
  executed: debounce, nil-snapshot, and flush all behave as described.
- Data, design, and troubleshooting files from the older layer now carry a dated currency note.
- Tycoon and battlegrounds templates no longer hide persistence behind unimplemented-work markers;
  they point at the data-safety rig instead.

### Added
- `assets/examples/` reference stills, described in `assets/` and its `SOURCES.md`.
- `examples/cash-cleaner/` — the bundled, tested clean-cash state machine (176 lines) + 32 assertions
  + runtime + verification record. **Re-verified 8/8 in Studio.**
- `examples/scene-specs/` — 4 SceneSpecs + the JSON Schema; all schema-valid.
- `docs/ui-claim-verification.md` — the measurement that disproved our own safe-area advice.
- `## Contents` tables for 32 files over 300 lines (progressive-disclosure guidance).
- `evals/evals.json` — 8 behavioural evals with 3–6 gradeable assertions each;
  `evals/REPORT.md` (with-skill vs baseline) and `evals/review.html` (generated viewer).
- `references/studio/rustudio.md`, `workflows/integrate-rustudio.md` — Rustudio toolchain.
- Validator guards: rejected a description with a duplicated field prefix; the package test now
  requires a keyword-rich description.

### Fixed (found by measurement in a live Studio)
- **Safe-area guidance was wrong**: `ScreenInsets = CoreUISafeInsets` does not offset children on
  current builds; a top bar stayed under the Roblox top bar at Y=8 with inset 58. Corrected to
  explicit `GuiService:GetGuiInset()` padding in `standards/ui-ux-standards.md` and
  `references/ui/current-api.md`.

### Fixed (found by compiling every snippet in a live Studio)
- `references/architecture/remotes-and-modules.md:230` — two files in one fence.
- `references/gameplay/inventory-model.md:82` — bare table literal not a statement.
- `templates/game-project/core-modules.md:911` — `t.field: T = {}` is invalid Luau.
- `workflows/debug-project.md:125` — nested `]]` closed a long string early.

## 1.0.0 — 2026-12-11

Initial integrated release.

### Added
- Entry point `SKILL.md` with hard constraints, routing, and the verification vocabulary.
- `standards/`: coding, architecture, security, performance, quality, UI/UX — enforceable rules.
- `references/rigs/`: `remote-auth.md` (7-stage hostile-input pipeline + `RemoteGuard` module +
  attack-case table), `cost-and-data-safety.md` (cost budget, data-safety budget, save ordering,
  kill-test checklist), `publish-gate.md` (gates A–D, evidence format, false gates).
- `agents/`: orchestrator, router, designer, architect, implementer, UI/UX specialist, reviewer,
  QA/release, performance engineer, plus an index with the reporting contract.
- `workflows/`: build-from-brief, build-map, audit-project, test-project, integrate-mcp.
- `tools/validate.py`, `tools/package.py`, `tests/check_package.py`.
- `INSTALL.md`, `docs/team.md`, `docs/validation-report.md`, `docs/quality-dashboard.md`.

### Imported and edited
- Reference, template, and workflow material split by topic into `references/`, `templates/`, and
  `workflows/`; fences normalised to `luau`; deprecated API calls in examples replaced with current
  equivalents.
- 23 topic bodies folded into `*/current-api.md` and their topic references.
- The bridge documentation adopted as `references/studio/*`.

### Resolved
- Duplicate UI/security/data/performance/tooling knowledge across the imported layers: the
  `current-api` files kept as the authority, `legacy-lessons` kept as the deeper worked examples.
  Conflicts resolved in favour of the current API while keeping the older explanations.
- Broken intra-reference links after restructure; fence languages; the older `LoadCharacter()` demo
  updated to `LoadCharacterAsync()`.

### Support
- **Rustudio gateway** added as a first-class Studio toolchain: `references/studio/rustudio.md`
  (tool map, postures, rules, cross-toolchain mapping), `workflows/integrate-rustudio.md`, routing in
  `SKILL.md`, `workflows/README.md`, `references/INDEX.md`, `agents/skill-router.md`,
  `COMPATIBILITY.md`; routing test entry added.
- UI standards: icon/image asset pipeline (source, format, set consistency, upload manifest,
  display, slicing, fallback, generation provenance).

### Known limitations
- No live Studio session was available when the first package was cut: MCP workflows and in-Studio
  playtests were documented and gated but marked `Unverified`.
- Luau snippets were typechecked only where luau-lsp/Selene are available; see
  `docs/validation-report.md` for exactly which checks ran.
