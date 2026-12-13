<!-- origin: authored -->
# Workflow: Kit Intake and Scaffold

The guided path from "I want to make a Roblox game" to a tested project folder. It is the owner-facing
front end of `workflows/build-from-brief.md`; that workflow owns the design gate, this one owns the
questions and the scaffold.

Use when the owner wants to start, continue, or remake a game and has not signed off a brief yet.

## 1. Phase 0: check the setup

Tell the owner plainly what is missing and the exact fix:

1. **Roblox Studio** installed and signed in. Saves fail with "requires an authenticated user" when
   signed out.
2. **A Studio toolchain**: the official Studio MCP, the local bridge, or Rustudio. Probe it; if absent,
   follow the setup page for that toolchain (`references/studio/`).
3. **Rokit** (`rokit --version`), which installs rojo, StyLua, selene, Lune, and luau-lsp at the
   versions pinned in `templates/starter-kit/rokit.toml`. On a fresh machine the first install needs
   `rokit install --no-trust-check`; without that flag it stops at an untrusted-tool prompt.
4. **git**, for snapshots. Commit only when the owner allowed it (R9).
5. Optional, only if the brief needs them: Blender, ffmpeg.

Do not install anything system-wide without asking.

## 2. Phase 1: intake interview

Run `references/design/intake-interview.md` round by round, R0 to R10, at most four questions per call,
recommended option first. Append answers to the brief after every round. Get words, not buttons, for
the control script, reference links, zones, the product table, and the HUD table.

An owner continuing an **existing** game still gets R0, R9, and R10, plus the rounds covering the area
they want changed. Read their code and docs first; do not ask what the code already answers.

## 3. Phase 2: brief sign-off

Show a one-screen summary: hook, control script, style point and theme rule, zones, progression
targets, HUD table, products, server size, budgets, what may be done without asking, and the first
milestone. Ask "Build it?". No game code before an explicit yes. Record the approval date on the
brief.

## 4. Phase 3: scaffold

```bash
python3 <skill-dir>/tools/new_project.py <target-folder> <game-slug> --brief <path-to-brief>
cd <target-folder> && rokit install --no-trust-check && bash tools/check_all.sh
```

`check_all.sh` must print `ALL CHECKS PASSED`: Rojo builds the tree, selene lints, StyLua checks
formatting, and Lune runs the unit tests plus a compile check of every source file.

What the starter gives you (see `references/architecture/service-layer.md` for the shape and
`templates/starter-kit/README.md` for the file list):

- server / client / shared folders with a boot order;
- every tunable number in `src/shared/Config/`;
- one `Net.luau` naming every remote;
- a `DataService` with retries, autosave, shutdown save, and migration;
- one server-authoritative purchase with a rate limit;
- Lune tests, including a profile migration test.

The scaffold copies `GAME_BRIEF.md`, `REVIEW_NOTES.md`, `AGENT_RULES.md`, and `PLACEHOLDERS.md` into
`docs/`. Fill the LOCKED table of `AGENT_RULES.md` as things are approved.

**Publish a private place early.** DataStores, Open Cloud, products, and real leaderboards all need a
published place. Ask the owner to publish privately as soon as the slice runs
(`references/monetization/publishing-store.md`).

## 5. Phase 4: vertical slice, first session

Build the smallest playable core loop: one round, start to finish, real controls, grey-box art. Then
play it through the Studio MCP, time-boxed to about two minutes, screenshot it, and show the owner the
screenshot plus what is placeholder. Get their reaction on **feel and camera** before any art, UI
polish, or meta systems.

Never spend hours on features the owner has not seen run. A real project lost its first day this way:
"it looks terrible", "the skill tree is abhorrent".

## 6. Phase 5 onwards

Continue in `workflows/build-from-brief.md` (slices, verification vocabulary) and
`references/design/review-loop.md` (milestone order, the review loop, the mistake file). Publishing
finishes in `workflows/ship-game.md` and the publish gate.

Related: `references/design/intake-interview.md`, `references/studio/owner-session.md`,
`templates/game-project/GAME_BRIEF.md`, `templates/starter-kit/README.md`,
`references/design/review-loop.md`.
