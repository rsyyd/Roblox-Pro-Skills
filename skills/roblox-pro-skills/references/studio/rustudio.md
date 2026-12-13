# Studio Toolchain: Rustudio

<!-- origin: authored -->
<!-- confidence: tool list taken from the live gateway catalog; verify names if the gateway updates -->

Rustudio is a Studio gateway exposing the open place as MCP tools: inspection, edits, scripts, Rojo,
playtests, captures, profiling. It is a **third toolchain** alongside the official Studio MCP and the
the local Studio bridge. Detect it by tool namespacing (`rustudio.*`, e.g. `session_info`, `get_tree`,
`run_luau`).

## Rules

1. **Identify the window first.** `session_info` (pid, title, place, mode, instance). If several live
   windows, lock one with `rstudio_target` (`rstudio_windows` lists them). Never edit a place you have
   not identified.
2. **Read before write.** `get_tree`, `get_properties`, `get_source`, `grep_scripts`, `read_output`.
   Preserve instances outside the target.
3. **One undo step per intent.** `set_properties`, `create_instance`, `delete_instances`, `set_source`
   are undoable; group related changes. Back up before destructive edits: save a copy with
   `save_place`(`copy=true`) or `insert_model` an exported model.
4. **Scripts are code execution.** `set_source` and `run_luau` change real projects. Review for
   DataStore/marketplace/HTTP, destructive loops, unbounded instance creation. `run_luau` targets:
   `edit` | `server` | `client` — use `server`/`client` only inside Play.
5. **Prove behavior.** `play` → `read_output` (errors/warnings) → `send_input` → `screenshot`; `stop`.
   A successful `create_instance` is not proof of gameplay. Report each verification step.
6. **Visual claims need pixels.** `screenshot` (3D viewport after load) or `inspect_pixel` (the exact
   path that produced a pixel: HDR/sRGB, shader terms). No visual claim otherwise.
7. **Performance uses real captures.** `capture_profile` (MicroProfiler + Luau profiler) before and
   after, then `profile_diff` for frame deltas. Numbers or it did not happen.
8. **Rojo/Argon** via `apply_project` (`dry_run=true` first), `file_sync_attach`/`file_sync_diff`/
   `file_sync_status`. Never `delete_extra=true` without saying what will be deleted.
9. **Assets** via `upload_asset(s)`. State creator (personal/group) and expected price first; uploads
   spend real Robux where priced and cannot be undone. Treat uploads as user-approval actions.
10. **Places** via `open_place`/`open_roblox_place`/`save_place`. `discard_changes` destroys unsaved
    work — never set it without explicit instruction. Live Team Create: `team_create_status`,
    `team_create_wait`, `team_create_commit_drafts`; `join_team_create` changes collaboration state.
11. **`ui_action` clicks the editor.** It runs menu/ribbon buttons (e.g. `"save"`, `"test"`). Same risk
    as a human click; state that you performed it.
12. **Plugins** (`load_plugin`/`reload_plugin`/`unload_plugin`) execute arbitrary plugin code. Only with
    explicit user instruction and a named file.

## Postures

| Posture | Tools | When |
|---|---|---|
| Read-only | `session_info`, `get_tree`, `get_properties`, `get_source`, `grep_scripts`, `read_output` | Start of every session, audits |
| Author | read set + `set_properties`, `create_instance`, `set_source`, `delete_instances`, `move_instance`, `clone_instance`, `insert_model` | Building and repairing |
| Verify | `play`, `stop`, `send_input`, `read_output`, `screenshot`, `inspect_pixel`, `run_luau` (`server`/`client` in Play) | After edits |
| Measure | `capture_profile`, `profile_diff`, `get_bytecode`, `capture_profile` with `save_path` | Performance |
| Ship prep | `save_place` (copy), `apply_project` dry run, `file_sync_*`, `upload_asset(s)` | Before release |

## Tool map

| Task | Tool |
|---|---|
| Identify the open window / place | `session_info` (`rstudio_windows`, `rstudio_target`) |
| Hierarchy | `get_tree` |
| Instance properties/attributes/tags | `get_properties`, `set_properties` |
| Create / delete / move / clone | `create_instance`, `delete_instances`, `move_instance`, `clone_instance` |
| Script source | `get_source`, `set_source`, `grep_scripts` |
| Run code | `run_luau` (`target`: edit/server/client) |
| Output console | `read_output` (`levels`, `contains`, `since`) |
| Playtest | `play` (`play`/`run`), `stop`, `send_input` |
| Viewport image | `screenshot`, `set_camera`, `inspect_pixel` |
| Profiling | `capture_profile`, `profile_diff`, `get_bytecode` |
| Rojo / File Sync | `apply_project`, `file_sync_attach`, `file_sync_diff`, `file_sync_status`, `file_sync_detach` |
| Models | `insert_model` |
| Places | `open_place`, `open_roblox_place`, `save_place` |
| Team Create | `team_create_status`, `team_create_wait`, `team_create_commit_drafts`, `join_team_create` |
| Assets | `upload_asset`, `upload_assets` |
| Plugins | `list_plugins`, `load_plugin`, `reload_plugin`, `unload_plugin` |
| Editor actions | `ui_action` |

## Mapping from other toolchains

| Official MCP / shiro bridge | Rustudio equivalent |
|---|---|
| `run_code` / `execute_luau` | `run_luau` |
| `get_tree` / `studio_get_tree` | `get_tree` |
| `studio_set_properties` | `set_properties` |
| `studio_patch_instances` | several `set_properties`/`create_instance`/`delete_instances` calls |
| `start_stop_play` | `play` + `stop` |
| `get_console_output` | `read_output` |
| `map_apply_scene_spec` | `apply_project` (Rojo) or a scripted `run_luau` build; no SceneSpec tool |
| `studio_capture_viewport` | `screenshot` / `inspect_pixel` |

Related: `workflows/integrate-rustudio.md`, `workflows/integrate-mcp.md`,
`references/studio/mcp-orchestration.md`, `references/rigs/publish-gate.md`.
