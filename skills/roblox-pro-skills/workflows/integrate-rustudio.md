# Workflow: Integrate Rustudio

<!-- origin: authored -->

Apply changes to a real Roblox Studio place through the Rustudio gateway. Tool surface:
`references/studio/rustudio.md`.

## 0. Preflight (always)

1. `session_info` → pid, title, place, mode, instance count.
2. More than one live window? `rstudio_windows`, then `rstudio_target` with the tab the user named.
   Never edit a place chosen by guess.
3. If the gateway reports no window ("Tidak ada jendela Rustudio"), the Studio tab is paused/closed.
   Tell the user to open it. Do not create a new MCP entry or fall back silently.
4. State: place name, target root, intended change, and the posture (read-only / author / verify).

## 1. Inspect

- `get_tree` around the target root; `get_properties` on the exact instances; `get_source` on the
  scripts you will touch; `grep_scripts` for references (remotes, DataStores, services).
- `read_output` for existing errors before you add more.
- Record what you will preserve. Anything outside the named root is untouched.

## 2. Plan and preview

- Map build: prefer a Rojo/Argon project + `apply_project` with `dry_run=true` (report instances,
  scripts, files, deletions). There is no SceneSpec tool here; scripted builds via `run_luau`
  (`target="edit"`) are acceptable but must create instances under one managed root, in bounded
  batches, and be undoable.
- Property/instance edits: list the exact paths and values first.
- Scripts: quote the diff. Check for HTTP, DataStore, marketplace, `while true` loops, unbounded
  creation, `loadstring`, and anything that writes outside the project.
- Backup before destructive work: `save_place` with `copy=true` to a named file, or export a model.

## 3. Apply

- Use the smallest tool per change: `set_properties` (one undo step), `create_instance`,
  `move_instance`, `clone_instance`, `delete_instances` (one undo step for a list).
- `set_source` replaces a whole script; prefer it only when the full source is reviewed.
- Do not `save_place` over the user's file, do not `open_place(discard_changes=true)`, do not
  `ui_action("save")` on a place the user did not ask to save, do not `upload_asset` (spends Robux),
  do not `join_team_create` or commit drafts without instruction.

## 4. Verify in the same place

1. Re-read the changed instances (`get_properties`, `get_source`) — confirms the write, not behavior.
2. `play` → `read_output` (errors) → `send_input` for the actual interaction → `screenshot`.
3. Visual claim: inspect the `screenshot`, or `inspect_pixel` for a specific pixel question.
4. Performance: `capture_profile` before/after with `save_path`, then `profile_diff`.
5. `stop` and confirm the editor returned to edit mode.

## 5. Report

```text
Place: <name> (<pid>)   Posture: author   Root: <path>
Changed: <tool calls, paths>
Play: <observed output / input result / screenshot inspected>
Perf: <before/after numbers or "not measured">
Unverified: <items>
```

Never claim connected, edited, playtested, visually verified, or saved on the strength of a tool
descriptor. Only observed results count.

Related: `references/studio/rustudio.md`, `workflows/integrate-mcp.md`,
`references/rigs/publish-gate.md`, `agents/qa-release.md`.
