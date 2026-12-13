# Roblox Pro Skills

A Claude plugin for building, reviewing, and shipping production Roblox games. It bundles one skill,
`roblox-pro-skills`, with nine specialist role prompts inside the skill for design, architecture,
implementation, review, performance, UI/UX, QA, release, and routing.

The skill covers Luau engineering, client-server architecture, server-authoritative security, DataStore
persistence, UI/UX, world building, networking, performance, monetization, testing, and Roblox Studio
tooling. It carries a 146-file reference library, mandatory implementation rigs with security and
data-safety gates, eleven genre dossiers, a tested starter kit, and validation scripts.

## Install

In Claude Code:

```bash
/plugin marketplace add rsyyd/Roblox-Pro-Skills
/plugin install roblox-pro-skills@roblox-pro-skills
```

On claude.ai, open **Customize > Plugins > Add marketplace**, enter
`https://github.com/rsyyd/Roblox-Pro-Skills`, then install **Roblox Pro Skills**.

The marketplace manifest at the repository root lists this folder as
`./plugins/roblox-pro-skills`. The skill lives at `skills/roblox-pro-skills/SKILL.md`.

The plugin only ships Markdown, JSON, and Python validation tools. It does not bundle an MCP server, run
background services, or send project data anywhere. Studio access is optional and documented in the
skill's `references/studio/`.

Licensed under Apache-2.0. See `skills/roblox-pro-skills/LICENSE` and the repository `LICENSE`.
