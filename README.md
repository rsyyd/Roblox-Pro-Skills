# Roblox Pro Skills

Production Roblox development skills for Claude. This repository is a Claude plugin marketplace with one
plugin, `roblox-pro-skills`, and the same content installs as a plain Agent Skill in OpenCode, Codex,
Cursor, or Claude Code's skills directory.

The skill covers Luau, architecture, client-server security, DataStores, UI/UX, world building,
performance, monetization, testing, and Studio tooling. It ships 232 markdown files (144 in the reference
library), mandatory implementation rigs, eleven genre dossiers, a tested starter kit, and a validator that
fails when the package stops making sense.

## Install

### Claude Code plugin marketplace

```bash
/plugin marketplace add rsyyd/Roblox-Pro-Skills
/plugin install roblox-pro-skills@roblox-pro-skills
```

The plugin is the repository root, so `marketplace.json` and `plugin.json` both live in
`.claude-plugin/`, and the skill lives at `skills/roblox-pro-skills/`.

### claude.ai

1. Open [claude.ai/plugins](https://claude.ai/plugins) and choose **Add marketplace**.
2. Paste `https://github.com/rsyyd/Roblox-Pro-Skills` and confirm **Synchronize**.
3. Open the marketplace and install **Roblox Pro Skills**.

### OpenCode, Codex, Cursor, or a skills directory

```bash
git clone https://github.com/rsyyd/Roblox-Pro-Skills.git
cp -r Roblox-Pro-Skills/skills/roblox-pro-skills ~/.config/opencode/skills/roblox-pro-skills
```

Use the matching destination for your host: `~/.claude/skills/roblox-pro-skills/`,
`~/.agents/skills/roblox-pro-skills/`, or `.cursor/skills/roblox-pro-skills/`. The installed folder name
must equal the frontmatter `name` (`roblox-pro-skills`). Full instructions are in
[`skills/roblox-pro-skills/INSTALL.md`](skills/roblox-pro-skills/INSTALL.md).

## What is inside

| Area | Where |
|---|---|
| Entry point and hard constraints | [`skills/roblox-pro-skills/SKILL.md`](skills/roblox-pro-skills/SKILL.md) |
| Reference table of contents | [`skills/roblox-pro-skills/references/INDEX.md`](skills/roblox-pro-skills/references/INDEX.md) |
| Workflow routes | [`skills/roblox-pro-skills/workflows/README.md`](skills/roblox-pro-skills/workflows/README.md) |
| Mandatory implementation rigs | [`skills/roblox-pro-skills/references/rigs/`](skills/roblox-pro-skills/references/rigs/) |
| Genre templates and starter kit | [`skills/roblox-pro-skills/templates/`](skills/roblox-pro-skills/templates/) |
| Package design and validation reports | [`skills/roblox-pro-skills/docs/`](skills/roblox-pro-skills/docs/) |

Start with the skill entry point, then follow only the routes a task needs.

## Validate

```bash
python3 tests/check_marketplace.py

cd skills/roblox-pro-skills
python3 tools/validate.py
python3 tests/check_package.py
python3 tests/check_routing.py
python3 tools/package.py --out ../../dist
```

The marketplace check asserts that `.claude-plugin/marketplace.json`, `.claude-plugin/plugin.json`, and
the skill folder agree on the plugin name and that the skill's frontmatter is valid. CI runs it on every
push and attaches the built `.zip`, `.skill`, and single-file Markdown to the workflow run.

## Licensing

Apache-2.0, Copyright 2026 rsyyd — see [`LICENSE`](LICENSE). Use it, modify it, and ship what you build
with it, including commercially.
