# Compatibility

## Format

Root `SKILL.md` follows the Agent Skills specification
(https://agentskills.io/specification): YAML frontmatter with `name` (matches folder,
`roblox-pro-skills`), `description` (≤ 1024 chars), optional `license`, `metadata`. Body is markdown.
Resources live in subdirectories; links are relative and resolve inside the folder.

## Agents

| Agent | Install location | Discovery | Status |
|---|---|---|---|
| OpenCode | `~/.config/opencode/skills/<name>/` or `.opencode/skills/` | `SKILL.md` frontmatter | Documented, not executed here |
| Claude Code | `~/.claude/skills/<name>/` or `.claude/skills/` | `/skills` listing, description match | Documented, not executed here |
| Codex | `~/.agents/skills/<name>/` or `.agents/skills/` | Agent Skills folder scan | Documented, not executed here |
| Cursor | `.cursor/skills/<name>/` or `.agents/skills/` | Skill list, description match | Documented, not executed here |
| Other Agent Skills clients | any skills directory | spec-compliant `SKILL.md` | Expected, untested |

Read the status column literally. The folder layout follows each product's published convention and
passes the spec, but no install was run on this machine — none of those agents is here to run it.
`TEST_REPORT.md` says the same thing in the list of what could not be checked.

## Studio toolchains

| Toolchain | Detected by | Supported | Notes |
|---|---|---|---|
| Official Studio MCP | `run_code`, `insert_model`, `start_stop_play` | Yes | `references/studio/official-mcp.md`; `workflows/integrate-mcp.md` |
| Local bridge | `studio_ping`, `map_apply_scene_spec`, `studio_patch_instances` | Yes | Install server and plugin from upstream, then read `references/studio/bridge-*.md` |
| Rustudio gateway | `session_info`, `get_tree`, `run_luau`, `play`, `screenshot`, `capture_profile` | Yes | `references/studio/rustudio.md`; `workflows/integrate-rustudio.md` |
| Offline | none of the above | Yes | Authoring still works; verification drops to static checks and your own playtests |

Requires nothing beyond Python 3.11 + stdlib for `tools/` and `tests/`.

## Packaging

- `.skill` = ZIP archive, entries rooted at `roblox-pro-skills/`, produced by `tools/package.py`,
  matching Anthropic's `package_skill.py` format. Verified with `zipfile.testzip()` and entry listing
  in `tests/check_package.py`.
- `.zip` = full source archive (same content plus tools/tests/docs).

## Known incompatibilities

- The per-skill installers and plugin marketplaces used by the upstream projects do not apply here.
  `INSTALL.md` is the only install path that matches this package.
- The skill does not bundle the Studio bridge binaries; it documents them and links upstream.
- There is no PowerShell installer. The copy commands work unchanged on any shell.
