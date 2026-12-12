# Install

Two artifacts, different jobs:

| Artifact | Use |
|---|---|
| `dist/roblox-pro-skills.zip` | Full source repository (also attached to GitHub Releases) |: skill content, agents, tools, tests, docs |
| `dist/roblox-pro-skills.skill` | Single-file skill package (zip-based, root folder `roblox-pro-skills/`), for agents that import skill archives |
| `dist/roblox-pro-skills-single.md` | Flattened single Markdown document (lossy: all references inlined as appendices), for hosts that accept one skill document |

The `.skill` file is a ZIP archive by construction, following
`github.com/anthropics/skills` → `skills/skill-creator/scripts/package_skill.py`. It is not a renamed
`.md`; verify with `unzip -l` (see [Verify](#verify)). Releases on GitHub carry fresh builds from CI
(`.github/workflows/validate.yml`), so prefer downloading the release over stale local copies.

Every target agent can also use the unpacked folder. If an agent reads folders (most do), installing
the folder is the simplest and most reliable route.

## OpenCode

```bash
mkdir -p ~/.config/opencode/skills
cp -r roblox-pro-skills ~/.config/opencode/skills/roblox-pro-skills   # or: unzip dist/roblox-pro-skills.zip -d ~/.config/opencode/skills/
```

Or project-scoped: `.opencode/skills/roblox-pro-skills/`. Restart the session. OpenCode discovers
`SKILL.md` by frontmatter `name` and `description`.

## Claude Code

```bash
mkdir -p ~/.claude/skills
cp -r roblox-pro-skills ~/.claude/skills/roblox-pro-skills
```

Or `.claude/skills/` in the project for team scope. Confirm with `/skills` (or the skill listing) that
`roblox-pro-skills` appears. Claude Code loads `SKILL.md` body when the task matches the description.

## Codex

```bash
mkdir -p ~/.agents/skills
cp -r roblox-pro-skills ~/.agents/skills/roblox-pro-skills
```

Project scope: `.agents/skills/roblox-pro-skills/`. Codex and the broader Agent Skills ecosystem read
`.agents/skills/`; the root folder name must equal the frontmatter `name` (it does).

## Cursor

```bash
mkdir -p .cursor/skills
cp -r roblox-pro-skills .cursor/skills/roblox-pro-skills
```

Cursor also reads `.agents/skills/` in recent builds; either location works. Reload the window after
copying.

## Studio MCP (optional, strongly recommended)

The skill splits Studio access into two modes; connect either, or neither (offline mode is fully
supported):

1. **Official Studio MCP** — enable the built-in MCP server in Roblox Studio (Assistant → MCP) and
   register it with your agent. Tools look like `run_code`, `insert_model`, `start_stop_play`.
   Reference: `references/studio/official-mcp.md`.
2. **Local Studio bridge** (the local bridge) — install the upstream MCP server and Studio plugin from
   `github.com/the studio bridge project` (`packages/mcp-server`, `plugin/`), then run `studio_ping`.
   References: `references/studio/bridge-setup.md`, `references/studio/bridge-tools.md`.

Offline mode: all authoring guidance, code, SceneSpec drafts, and reviews still work; only live
inspection/playtest/captures are unavailable. Record that in your reports as `Unverified`.

## Verify

```bash
python3 tools/validate.py          # expect: 0 errors, 0 warnings
python3 tests/check_package.py     # expect: PASS
unzip -l dist/roblox-pro-skills.skill | head   # expect entries rooted at roblox-pro-skills/
unzip -t dist/roblox-pro-skills.skill          # expect "No errors detected"
```

Agent-side check: ask the agent to summarize `standards/quality-standards.md` and name the three
rigs. If it can, the skill is discoverable and readable.

## Updating

Replace the installed folder with the new version; keep `references/rigs/` intact (project-specific
edits belong in your project repo, not in the skill). Re-run the validator after any local edit.
