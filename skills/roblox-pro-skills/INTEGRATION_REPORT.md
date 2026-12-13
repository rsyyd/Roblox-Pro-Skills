# Integration Report

What I looked at, what I kept, what I changed, and what I threw away.

## What was inspected

Three separate Roblox skill repositories, cloned on 2026-12-11 and left untouched while I worked:

| Repo | Files | What was inside |
|---|---|---|
| The lesson library | 67 | a main skill file, 16 deep references, 7 templates, 8 workflows, 32 planning docs |
| The current-API set | 73 | 23 topic skills with their references, validators, installers, plugin metadata |
| The studio bridge | 89 | one skill plus references, protocol and safety docs, an MCP server, a Studio plugin, tests, examples |

The clones stayed on disk the whole time. Nothing upstream was modified or deleted — if a claim in
this package needs checking, the original is still there to compare against.

## The lesson library

This was the biggest source and the messiest to absorb. It arrives as prose: 16 references, six genre
templates plus a game scaffold, eight workflows.

Thirteen of those files ran to 1,500 lines or more; one was 59 KB. Loading that into an agent's
context would be wasteful, so I split each by its `##` headings into 63 topic files under
`references/` and `templates/`. The split is mechanical — a script did it — so the text inside each
section is unchanged, in the original order. Every output file carries a header saying where it came
from.

What I did fix:

- Fences tagged `lua` became `luau`, and fences with no language got one inferred.
- Teaching examples used `Player:LoadCharacter()` and `Humanoid:LoadAnimation`. Those are deprecated,
  so the executable ones now call `LoadCharacterAsync()` and `Animator:LoadAnimation()`.
- Snippets that exist *to show bad code* are marked `nocheck` — otherwise the validator flags the
  deprecated call and the lesson disappears.

The workflow files came through as-is. They had no dead links and already understood MCP modes.
The planning docs stayed out; they were scaffolding, not knowledge.

The imported material is covered by this project's `LICENSE` (Apache-2.0, Copyright 2026 rsyyd),
the same as everything else in the package.

## The current-API set

Twenty-three topic skills plus 25 reference files, reorganised under `references/`.

This set does the job the lesson library cannot: it tracks what the engine actually does now. So each
domain gets a `current-api.md` built from this material, and where the two sources disagree the
current one wins.

Four changes: I stripped the frontmatter (the root skill owns discovery now), demoted the H1 to a file
title, rewrote internal links, and added a short routing header. The plugin metadata, GitHub
workflows, installer scripts, and npm packaging stayed out — they belong to that project's own
distribution model, not this one.

## The studio bridge

Six documents — setup, tools, SceneSpec, protocol, safety, troubleshooting — became
`references/studio/*`, alongside a new toolchain reference and a workflow for the gateway I tested
against.

The bridge's TypeScript server and Studio plugin source are **not** shipped. Documenting a contract
is useful; maintaining someone else's server is not, and bundling it would create a supply-chain
problem I could not keep current. Install the bridge from upstream, then read the contract here.

## What I wrote myself

- `standards/` — six files of rules, the layer nothing upstream had.
- `references/rigs/` — three: the hostile-input pipeline with a working `RemoteGuard` module, the
  cost and data budget with an injectable save path, and the publish gate with its evidence
  vocabulary.
- Five workflows: build from brief, build a map, audit a project, test a project, integrate MCP.
- Four genre blueprints none of the sources covered at depth: survival, tower defense, PVP arena,
  runner.
- Nine agent role files, the validator and packager, the test suite, and the package-level docs.

## Where things collided

Full detail is in `CONFLICT_RESOLUTION.md`. The rule I applied throughout: current API beats older
prose, the rigs beat both wherever they set process, and duplicated material stays duplicated only
when one copy is a rule and the other is an explanation.

## What is missing, on purpose

No live Studio session was available through most of the build, so the MCP paths were documented and
gated rather than executed — that is recorded as `Unverified` where it matters. Luau snippets were
not typechecked until a Studio connection appeared late in the work; the 539-snippet compile sweep in
`TEST_REPORT.md` is what came out of that. The upstream planning documents were excluded as build
artifacts.
