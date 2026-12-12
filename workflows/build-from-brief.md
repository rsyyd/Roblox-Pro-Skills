# Workflow: Build From Brief

<!-- origin: authored -->

Use when the user wants a game, a major feature, or a system built. This workflow runs the design
conversation first, gates on a design, then implements against standards. It is short because the
knowledge lives in references.

## 0. Preflight

- Read `SKILL.md`. Detect Studio capability: official MCP (`run_code`, `start_stop_play`), local
  bridge (`studio_ping`, `map_apply_scene_spec`), or offline. Record the mode; it changes verification
  but not the design.
- Inspect existing project if there is one: file tree, Rojo project, or Studio hierarchy. Never build
  on assumptions about a codebase you have not read.

## 1. Understand intent (ask, don't guess)

Questions only when the answer changes what gets built. One at a time, in the user's own terms:

- **What is the core loop**, and why will a player come back tomorrow?
- **Who is this for** (age band, device class), and what does success look like (retention, revenue,
  completion, portfolio piece)?
- **Scope**: prototype to validate the loop, vertical slice, or shippable game?
- **Constraints**: existing code/art, deadline, monetization expectations, co-dev.

Play back your understanding in ≤ 200 words and list what you filled in as proposals, not as their
words. End with what you would build first.

## 2. Plan and gate

For anything beyond a trivial prototype, present **2–3 approaches** with tradeoffs and your pick:

- Genre/fun shape (loop variants, social surface).
- Architecture size (flat vs services vs framework — see
  `standards/architecture-standards.md`).
- Data and monetization shape (save model, purchase types).

On approval, write a short design in `docs/design.md`: intent, non-goals, loop, systems, data model,
UI screens, map needs, monetization, acceptance checks (the rows from
`references/rigs/publish-gate.md` that apply). Approval of the design is the gate; don't start
product code before it unless the user explicitly authorized the build with a complete brief.

## 3. Scaffold

- Copy the folder shape from `templates/game-project/structure.md`.
- Load the matching genre template in `templates/{obby,simulator,tycoon,rpg,horror,battlegrounds}/`
  and take its architecture and launch checks, not its raw code verbatim — adapt to the design and
  the standards.
- Create the shared contracts (types, remotes, constants) first. Everything else imports them.
- Set the cost and data budgets in `docs/budget.md` from
  `references/rigs/cost-and-data-safety.md` before the first feature.

## 4. Implement in vertical slices

Each slice = one playable, observable behavior end to end (client input → remote → server logic →
replication → UI feedback). Order of preference:

1. Core loop mechanics (player action → reward → feedback).
2. Persistence of the loop's currency/progress (rig required).
3. One UI screen per step, meeting `standards/ui-ux-standards.md`.
4. Content and map (workflow: `workflows/build-map.md`).
5. Monetization only after retention surfaces exist.
6. Polish (VFX, sound, camera) last, but before "done".

After each slice: run the relevant checks (static, Studio playtest, capture). Fix before the next
slice. Keep a running `docs/progress.md`: slice, status word (`Implemented` / `Static-check passed` /
`Tested` / `Visual-checked` / `Unverified`), evidence.

## 5. Verify and report

- Run `workflows/audit-project.md` before calling the project done.
- Run `references/rigs/publish-gate.md` for the applicable gate rows.
- Report remaining `Unverified` items explicitly; never present an assumed result as observed.

## What not to do

- Do not generate every system from a genre template at once; that is scaffolding, not a game.
- Do not skip the design gate for "obviously simple" features that cross systems (economy, data,
  multiplayer).
- Do not add a framework, a service layer, or abstractions that the project size does not justify.

Related: `workflows/build-map.md`, `workflows/audit-project.md`, `templates/game-project/structure.md`,
`references/design/core-loops.md`.
