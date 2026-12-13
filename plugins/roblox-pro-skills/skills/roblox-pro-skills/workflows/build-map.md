# Workflow: Build Map

<!-- origin: authored -->

For building or changing a map/world. Works with either Studio toolchain (official MCP `run_code`,
local bridge SceneSpec, or manual authoring guidance). The quality bar is the same; only the tool
calls differ.

## 1. Read the game, not just the map

- Loop and pacing: where the player spends time, what the route pressure is.
- Movement: sprint, dash, jump height, flight — dimensions follow movement.
- Genre and mood from the design brief. The map's palette and lighting are recorded there.
- Existing content to preserve; the map root and managed build roots when Studio is connected.

## 2. Plan before geometry

Write a short layout brief:

- **Route**: spawn → first objective → core loop area → progression gate. One primary route; the
  player should see the next objective from the current one.
- **Scale**: door/wall/floor numbers at player height (doors ~7–9 studs tall); movement-tested, not
  eyeballed.
- **Zones** and their function (combat, social, shop, progression). Named, with landmark intent.
- **Landmarks**: 2–3 unique, visible silhouettes for orientation.
- **Budget**: part/mesh counts and draw-call ceilings from `references/rigs/cost-and-data-safety.md`.

## 3. Pick the build path

| Situation | Tool | Reference |
|---|---|---|
| Studio bridge available | SceneSpec → `map_apply_scene_spec` dry run → apply → `map_validate` | `references/studio/scene-spec.md` |
| Official MCP only | `run_code` instance scripts, one bounded batch | `references/studio/official-mcp.md` |
| No Studio | Script generation or manual build instructions for the user | `templates/game-project/manual-setup.md` |

Procedure with the local bridge: preflight `studio_ping`, inspect hierarchy, state the place and
target root, dry-run the SceneSpec, review the plan (roots, object count, scripts touched), apply,
validate on the exact returned root with `strictGeometry=true`, then `studio_capture_viewport` for
visual review. Keep new work under the managed roots (e.g. `Workspace/MapDrafts`). See
`references/studio/bridge-safety.md` and `workflows/integrate-mcp.md`.

## 4. Blockout, then detail

- Graybox the route first with the scale numbers. Verify the route is walkable and the objectives
  are visible before styling.
- Then pass by pass: structure mass → palette/materials → lighting and atmosphere → props/dressing →
  audio/VFX (wind, particles, birds). One pass changes one concern.
- Custom meshes for props, vehicles, or landmarks: follow
  `references/world/blender-pipeline.md` from blockout through FBX import and the audit gate.
- Mobile budget from the start: stream, merge, LOD; use `references/performance/guide.md`.

## 5. Composition rules (the part that makes maps feel designed)

- One dominant value mass + one secondary + one accent per view (see
  `standards/ui-ux-standards.md` for the visual bar).
- Fixed palette for the world (recorded before building).
- Ground everything: no accidental floating; intentional floating reads as intentional.
- Clutter with variation, not one-off novelty: < 8 distinct prop types per area.
- Leave room for players and events; avoid perfectly symmetric rooms without cause.

## 6. Validate and report

- Walk the route as a player; run it at player speed. Check the journey (facing, wayfinding, no
  dead ends without purpose).
- Verify performance: part count in view, frame time on target device class.
- Capture views at the primary viewpoints and check against the brief.
- Report with status words: `Visual-checked` only with captures; otherwise `Unverified` + what is
  missing.

## What not to do

- No random decorative parts to simulate detail; no "terrain + trees = done".
- Do not block the route or block doorways with validation warnings left unrepaired.
- Do not apply a full SceneSpec without a dry run when the bridge offers one.
- Do not edit outside the stated target root.

Related: `references/world/current-api.md`, `references/studio/scene-spec.md`,
`references/architecture/streaming.md`, `templates/game-project/structure.md`.
