# Install

The repository is both a Claude plugin marketplace and a plain Agent Skill package. Pick the route that
matches your host.

| Artifact | Use |
|---|---|
| Claude plugin marketplace (this repo) | Claude Code and claude.ai: install once, receive updates from the repo |
| `plugins/roblox-pro-skills/skills/roblox-pro-skills/` folder | OpenCode, Codex, Cursor, and any Agent Skills client that reads a skills directory |
| `dist/roblox-pro-skills.zip` | Full source archive (also attached to GitHub Releases) |
| `dist/roblox-pro-skills.skill` | Single-file skill package (zip-based, root folder `roblox-pro-skills/`) |
| `dist/roblox-pro-skills-single.md` | Flattened single Markdown document (lossy: all references inlined as appendices) |

The `.skill` file is a ZIP archive by construction, following
`github.com/anthropics/skills` → `skills/skill-creator/scripts/package_skill.py`. It is not a renamed
`.md`; verify with `unzip -l` (see [Verify](#verify)). Releases on GitHub carry fresh builds from CI
(`.github/workflows/validate.yml`), so prefer downloading the release over stale local copies.

## Claude plugin marketplace

### Claude Code

```bash
/plugin marketplace add rsyyd/Roblox-Pro-Skills
/plugin install roblox-pro-skills@roblox-pro-skills
```

The marketplace manifest is at `.claude-plugin/marketplace.json` in the repository root. It points at the
plugin in `plugins/roblox-pro-skills/`, which has its own `.claude-plugin/plugin.json` and the skill at
`skills/roblox-pro-skills/`. The plugin is in a subdirectory because claude.ai skips a plugin whose
`source` is the marketplace root (`"."`). After installing, the skill loads when a task matches its
description; the plugin command is `/roblox-pro-skills:roblox-pro-skills`.

### claude.ai

1. Open [claude.ai/plugins](https://claude.ai/plugins) and choose **Add marketplace**.
2. Paste `https://github.com/rsyyd/Roblox-Pro-Skills` and confirm **Synchronize**.
3. Open the marketplace and install **Roblox Pro Skills**.

If an earlier sync failed, remove that marketplace under **Add > Manage marketplaces** first, then add
the URL again. claude.ai caches the failed entry, so re-adding is what picks up the fixed layout.

## Agent Skills folder

Every target agent can use the unpacked skill folder. If an agent reads folders (most do), copying the
folder is the simplest and most reliable route. Run these commands from a clone of the repository.

### OpenCode

```bash
mkdir -p ~/.config/opencode/skills
cp -r Roblox-Pro-Skills/plugins/roblox-pro-skills/skills/roblox-pro-skills \
  ~/.config/opencode/skills/roblox-pro-skills
```

Or project-scoped: `.opencode/skills/roblox-pro-skills/`. Restart the session. OpenCode discovers
`SKILL.md` by frontmatter `name` and `description`.

### Claude Code skills directory

```bash
mkdir -p ~/.claude/skills
cp -r Roblox-Pro-Skills/plugins/roblox-pro-skills/skills/roblox-pro-skills \
  ~/.claude/skills/roblox-pro-skills
```

Or `.claude/skills/` in the project for team scope. Confirm with `/skills` (or the skill listing) that
`roblox-pro-skills` appears.

### Codex

```bash
mkdir -p ~/.agents/skills
cp -r Roblox-Pro-Skills/plugins/roblox-pro-skills/skills/roblox-pro-skills \
  ~/.agents/skills/roblox-pro-skills
```

Project scope: `.agents/skills/roblox-pro-skills/`. Codex and the broader Agent Skills ecosystem read
`.agents/skills/`; the root folder name must equal the frontmatter `name` (it does).

### Cursor

```bash
mkdir -p .cursor/skills
cp -r Roblox-Pro-Skills/plugins/roblox-pro-skills/skills/roblox-pro-skills \
  .cursor/skills/roblox-pro-skills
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

Run these from the skill folder
(`plugins/roblox-pro-skills/skills/roblox-pro-skills/` in the repository):

```bash
python3 tools/validate.py          # expect: 0 errors, 0 warnings
python3 tests/check_package.py     # expect: PASS
python3 tests/check_routing.py     # expect: 0 failures
python3 tools/package.py --out ../../../../dist
unzip -l ../../../../dist/roblox-pro-skills.skill | head   # expect entries rooted at roblox-pro-skills/
unzip -t ../../../../dist/roblox-pro-skills.skill          # expect "No errors detected"
```

From the repository root, check the Claude marketplace manifests:

```bash
python3 tests/check_marketplace.py
```

Agent-side check: ask the agent to summarize `standards/quality-standards.md` and name the three
rigs. If it can, the skill is discoverable and readable.

## Updating

Replace the installed folder with the new version; keep `references/rigs/` intact (project-specific
edits belong in your project repo, not in the skill). Re-run the validator after any local edit. Users of
the Claude marketplace receive updates when the plugin version changes and the marketplace is synced.
