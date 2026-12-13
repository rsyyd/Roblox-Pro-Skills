# Roblox Pro Skills

Production Roblox development skills for Claude. This repository is a Claude plugin marketplace with one
plugin, `roblox-pro-skills`, and the same content installs as a plain Agent Skill in OpenCode, Codex,
Cursor, or Claude Code's skills directory.

The skill covers Luau, architecture, client-server security, DataStores, UI/UX, world building,
performance, monetization, testing, and Studio tooling. It ships 233 markdown files (145 in the reference
library), mandatory implementation rigs, eleven genre dossiers, a tested starter kit, and a validator that
fails when the package stops making sense.

## Install

### Claude Code plugin marketplace

```bash
/plugin marketplace add rsyyd/Roblox-Pro-Skills
/plugin install roblox-pro-skills@roblox-pro-skills
```

The marketplace manifest is at `.claude-plugin/marketplace.json`; it points at the plugin in
`plugins/roblox-pro-skills/`. That plugin carries its own `.claude-plugin/plugin.json` and the skill at
`skills/roblox-pro-skills/`. The plugin lives in a subdirectory because claude.ai skips a plugin whose
`source` is the marketplace root (`"."`).

### claude.ai

1. Open [claude.ai/plugins](https://claude.ai/plugins) and choose **Add marketplace**.
2. Paste `https://github.com/rsyyd/Roblox-Pro-Skills` and confirm **Synchronize**.
3. Open the marketplace and install **Roblox Pro Skills**.

If an earlier sync failed, remove that marketplace under **Add > Manage marketplaces** first, then add
the URL again. claude.ai caches the failed entry, so re-adding is what picks up the fixed layout.

### OpenCode, Codex, Cursor, or a skills directory

```bash
git clone https://github.com/rsyyd/Roblox-Pro-Skills.git
cp -r Roblox-Pro-Skills/plugins/roblox-pro-skills/skills/roblox-pro-skills \
  ~/.config/opencode/skills/roblox-pro-skills
```

Use the matching destination for your host: `~/.claude/skills/roblox-pro-skills/`,
`~/.agents/skills/roblox-pro-skills/`, or `.cursor/skills/roblox-pro-skills/`. The installed folder name
must equal the frontmatter `name` (`roblox-pro-skills`). Full instructions are in
[`plugins/roblox-pro-skills/skills/roblox-pro-skills/INSTALL.md`](plugins/roblox-pro-skills/skills/roblox-pro-skills/INSTALL.md).

## What is inside

| Area | Where |
|---|---|
| Entry point and hard constraints | [`plugins/roblox-pro-skills/skills/roblox-pro-skills/SKILL.md`](plugins/roblox-pro-skills/skills/roblox-pro-skills/SKILL.md) |
| Reference table of contents | [`plugins/roblox-pro-skills/skills/roblox-pro-skills/references/INDEX.md`](plugins/roblox-pro-skills/skills/roblox-pro-skills/references/INDEX.md) |
| Workflow routes | [`plugins/roblox-pro-skills/skills/roblox-pro-skills/workflows/README.md`](plugins/roblox-pro-skills/skills/roblox-pro-skills/workflows/README.md) |
| Mandatory implementation rigs | [`plugins/roblox-pro-skills/skills/roblox-pro-skills/references/rigs/`](plugins/roblox-pro-skills/skills/roblox-pro-skills/references/rigs/) |
| Genre templates and starter kit | [`plugins/roblox-pro-skills/skills/roblox-pro-skills/templates/`](plugins/roblox-pro-skills/skills/roblox-pro-skills/templates/) |
| Package design and validation reports | [`plugins/roblox-pro-skills/skills/roblox-pro-skills/docs/`](plugins/roblox-pro-skills/skills/roblox-pro-skills/docs/) |

Start with the skill entry point, then follow only the routes a task needs.

## Validate

```bash
python3 tests/check_marketplace.py

cd plugins/roblox-pro-skills/skills/roblox-pro-skills
python3 tools/validate.py
python3 tests/check_package.py
python3 tests/check_routing.py
python3 tools/package.py --out ../../../../dist
```

The marketplace check asserts that `.claude-plugin/marketplace.json`, `.claude-plugin/plugin.json`, and
the skill folder agree on the plugin name and that the skill's frontmatter is valid. CI runs it on every
push and attaches the built `.zip`, `.skill`, and single-file Markdown to the workflow run.

## Licensing

Apache-2.0, Copyright 2026 rsyyd — see [`LICENSE`](LICENSE). Use it, modify it, and ship what you build
with it, including commercially.
