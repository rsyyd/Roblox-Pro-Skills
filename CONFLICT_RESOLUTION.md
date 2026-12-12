# Conflict Resolution

When two inherited documents said different things, one of them had to win. This is the record of
which one won and why, so nobody has to re-litigate it later.

## Who outranks whom

1. The official Roblox Creator documentation.
2. The current-API reference set — the material that is actually maintained against the 2026 engine.
3. The rigs and standards in this package. They set process and safety; they do not claim engine facts.
4. The older lesson library, which has the best worked examples and the oldest engine assumptions.
5. The studio bridge docs, authoritative for the bridge and nothing else.

## The actual disagreements

**How to build UI.** One set teaches raw instances: create a Frame, set properties, maintain a
pattern catalogue. The other insists on Scale plus constraints, flex layouts, StyleSheets and design
tokens, with React-lua or Fusion as an option.

I kept the current-API approach as the rule and the older patterns as worked examples. Frameworks
stay optional — `references/ui/styling-frameworks.md` explains them, `standards/ui-ux-standards.md`
does not require one. The reasoning is simple: a framework choice should come from project size, not
from a skill's preference.

**Remote design.** Both sources cover it; one goes deep on lobbies, rounds, and teleports, the other
on serialization, typing, and bandwidth. They overlap on validation, and the validation text was
duplicated.

Resolution: the rig is now the single mandatory shape for a handler. The lobby-and-round material
stayed because it is genuinely useful and nobody else covers it. Duplicated validation prose was
dropped rather than merged.

**Security.** Three voices: a ten-section deep guide, a concise rule list with a checklist, and my
seven-stage pipeline. No contradictions on substance — all three agree the server decides — the
argument was only about how much process to mandate.

The rig mandates the pipeline. The deep guide explains why each stage exists. The checklist stays as
the fast pass before shipping.

**Data.** One source has the ProfileService narrative (session locking, migrations, the whole story).
The other has the API surface (UpdateAsync, MemoryStore, retry semantics). Neither is wrong; they
answer different questions.

Both survive. The rig adds the piece neither had: the ordering — debounce, write, verify, then flush
with a deadline on shutdown — plus the kill-test that proves it.

**Performance numbers.** One source gives concrete targets, the other gives current API. No real
conflict, so the targets became the defaults in `references/rigs/cost-and-data-safety.md`, explicitly
labelled as engineering targets to re-measure rather than platform guarantees. That distinction
matters: a number presented as a platform fact ages badly.

**Purchase handling.** The disagreement was narrow but real — where the idempotency check belongs in
the receipt flow. The rig won on ordering (persistence before granting, keyed by purchase id), and
the current-API set won on call names, which are now all `*Async`.

**Tooling.** Straight duplication: Rojo, Wally, Selene, StyLua, CI. One keeps the deep guide, the
other the checklist. No merge needed, and merging would have lost the depth.

**Studio access.** Three overlapping models: mode detection with full/standard/offline, an official
Studio MCP skill, and a local bridge skill. Three ways to describe the same doorway is a trap for an
agent.

Resolution: one workflow, `workflows/integrate-mcp.md`, that makes the capability check once and then
dispatches. The references stay separate because the tool surfaces genuinely differ — pretending one
document covers all three is how an agent ends up calling a tool that does not exist.

**Code review.** One source had a review workflow with patterns; the other had a severity-ranked
process and a deprecation map. Different depth, same intent.

The unified process lives in `workflows/audit-project.md`. The severity format from the current-API
set governs how findings are written, because a finding without a severity is a complaint. The older
checklists remain as reference.

**Design content.** Only one source covers game design at all, so there was nothing to reconcile. The
original blueprints filled the genres it did not cover.

**How many skills.** One source ships a single skill that routes internally; another ships 23 separate
skills; a third ships one skill plus an MCP server.

One skill won. Twenty-three descriptions competing at discovery time is twenty-three chances to
trigger on the wrong task, and it duplicates knowledge across entries. The internal routing table in
`SKILL.md` plus the library index gives the same reach with one discovery surface.

**Deprecated APIs.** The oldest material teaches with calls that have since been deprecated. The
current-API set tracks the replacements.

The deprecation map wins. Executable examples were patched to the current calls during the import, and
snippets that exist to demonstrate bad code are marked `nocheck` so the lesson survives the linter.

**Licensing.** One licence covers the package: Apache-2.0, Copyright 2026 rsyyd, in `LICENSE`. The
`origin:` header on each file records which body of work it belongs to, for maintenance rather than
for attribution. Imported code was rewritten, repaired, and re-tested during integration, so the
package is a single edited work rather than a bundle of copied files.
