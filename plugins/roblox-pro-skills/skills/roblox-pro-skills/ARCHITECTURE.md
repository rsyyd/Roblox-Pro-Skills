# Architecture

The skill lives at `plugins/roblox-pro-skills/skills/roblox-pro-skills/` in the marketplace repository.
The repository root holds `.claude-plugin/marketplace.json`, whose one plugin entry uses
`source: "./plugins/roblox-pro-skills"`. The plugin folder holds `.claude-plugin/plugin.json` and the
skill. The plugin sits in a subdirectory because claude.ai skips a plugin whose source is the marketplace
root. Paths below are relative to the skill folder, which is also the standalone `.skill` package root.

## The model

One Agent Skill, loaded in layers, with the entry point always in view.

```text
roblox-pro-skills/            entry point (agent always reads)
├── SKILL.md                 routing + hard constraints (frontmatter = discovery metadata)
├── README.md, INSTALL.md, LICENSE, CHANGELOG.md
├── INTEGRATION_REPORT.md, CONFLICT_RESOLUTION.md, COMPATIBILITY.md, TEST_REPORT.md, SKILL_CATALOG.md
├── standards/               rules (small, always-enforced)      always
├── references/              knowledge (large, on-demand)       on-demand
│   ├── INDEX.md             one-page route table for the library
│   ├── rigs/                original mandatory implementation shapes
│   ├── {domain}/current-api.md  API-currency authority per domain (current-api origin)
│   └── {domain}/*.md        deep, worked, and genre material (all origins)
├── workflows/               process routes (build, audit, map, test, ship)
├── templates/               genre/project starting points
├── agents/                  role prompts and their reporting contract
├── docs/                    package-level docs
├── tools/                   validate.py, package.py
└── tests/                   check_package.py (assertions)
```

### Level 0 — discovery

`SKILL.md` frontmatter (`name`, `description`) is all an agent sees until a task matches. The
`description` carries the routing keywords (`roblox`, `luau`, `datastore`, `UI/UX`, `map`, `ship`,
`audit`) so the skill triggers on real requests.

### Level 1 — entry point

`SKILL.md` (≤ 260 lines) holds the routing table, the hard constraints, and the verification
vocabulary. Standards and rigs are one hop away and are the only files that are rules rather than
knowledge.

### Level 2 — on-demand knowledge

Nothing in `references/` is loaded "just in case". A request routes to 1–3 files. The INDEX gives the
map. Sizes are capped by the validator (1200 lines references, 1500 templates, 900 workflows) so no
single load blows context.

## Why this shape

- **One skill, not twenty-five.** Every extra skill is another description competing for the same
  trigger, and most of the knowledge ends up written twice. A single entry point with an internal
  routing table keeps discovery cheap and the knowledge in one place.
- **Roles, not a pipeline.** The files under `agents/` are hats you put on, each with a reporting
  contract. One agent can wear them in sequence; a coordinator can hand them out. Neither is required.
- **Rigs draw a line between knowing and doing.** Three rigs are the difference between a skill that
  has read a lot about Roblox and one that will not let you ship an insecure remote handler.

## Quality gates in the build itself

- `tools/validate.py`: frontmatter spec compliance, link resolution, orphan detection, provenance
  headers, deprecated-API scan inside code fences, fence language policy, size caps.
- `tests/check_package.py`: frontmatter + payload assertions + validator subprocess + archive
  integrity when packaged.
- `tools/package.py`: zip + `.skill` (zip-based Agent Skills distribution; single root folder).

## Extension policy

New domain → `references/<domain>/current-api.md` + topic files + INDEX row + catalog regeneration.
New workflow → file + README row. New rule → a standard, not a reference. Detail is never added to
`SKILL.md` itself.
