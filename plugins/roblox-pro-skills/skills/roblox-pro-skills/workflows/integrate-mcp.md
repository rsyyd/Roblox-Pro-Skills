# Workflow: Integrate MCP Studio

<!-- origin: authored -->

Use when the user wants edits applied to an open Roblox Studio place through an MCP bridge. The
bridge is a tool, not permission to modify arbitrary places. User intent selects the action; the tool
only supplies reach.

## 1. Identify capability and place

- Detect which toolchain the user has: **official Studio MCP** (`run_code`, `insert_model`,
  `start_stop_play`), **local bridge** (`studio_ping`, `map_apply_scene_spec`,
  `studio_patch_instances`, `studio_export_model`), or **Rustudio gateway** (`session_info`,
  `get_tree`, `run_luau` — use `workflows/integrate-rustudio.md` for that path). Never assume both
  or all.
- For the local bridge: call `rstudio_windows` and inspect all live tabs (place, mode, process).
  If multiple live places, explicitly target the one the user named using `rstudio_target`. If none,
  stop and report offline; do not guess.
- For official MCP: inspect the active place and intended target with a read-only query. Never use a
  remote connection check to claim Studio identity.
- State exact place, target root, and intended changes before applying.

## 2. Read first

- Get the relevant tree and properties. Preserve content outside the target.
- For a substantial repair/build, create a private backup (`studio_export_model`) before edits.
- Read `references/studio/bridge-safety.md` (local) or
  `references/studio/official-mcp.md` (official).
- If the request touches scripts, inspect the exact scripts before executing or replacing them.

## 3. Plan, preview, apply

- Map/terrain: `map_apply_scene_spec` with `dryRun=true`; report object count, services touched,
  files, risk warnings. Apply with `dryRun=false` only if the request asked for the build or approved
  the specific plan.
- Small edits: patch only named instances/properties. Prefer a batch of related edits to repeated
  calls; do not replace a larger subtree than needed.
- Scripts: review source for arbitrary HTTP, DataStore, marketplace, destructive loops, or
  unbounded instance creation. Execute ordinary project code only after user authorized that edit.
- Never publish the place, change place/account settings, install assets from external creators, or
  move unrelated content without explicit user request.

## 4. Verify in the same target

- Validate the exact returned root (`strictGeometry=true` where available).
- Playtest only the described behavior. A successful tool call is not proof of gameplay.
- Capture a viewport and inspect it for visual claims; don't substitute desktop screenshots.
- If code touches persistence, purchases, or external calls, run in an isolated test place with
  external writes disabled.

## 5. Report

Say which place/root changed, list the edits, report observed validator/play results, list what was
not checked. Never claim connected, edited, play-tested, visually verified, or published based only
on an MCP discovery response.

Related: `references/studio/bridge-tools.md`, `references/studio/official-mcp.md`,
`references/studio/scene-spec.md`, `references/studio/rustudio.md`, `references/rigs/publish-gate.md`.
