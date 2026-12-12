# Team Guide

Who the roles are for, how to run them, and where the boundaries are.

## Role map

| Role | Reads | Produces | Never does |
|---|---|---|---|
| Orchestrator | `SKILL.md`, route table | Plan, dispatch, final honest report | Deep work itself |
| Router | request text | Minimal file set | Summaries |
| Designer | brief, `references/design/*` | Loop, scope, economy, acceptance checks | Code |
| Architect | design, `references/architecture/*` | Services, contracts, data schema, folder tree | Implementation |
| Implementer | design, standards, existing code | One vertical slice | Broad refactors |
| UI specialist | `standards/ui-ux-standards.md`, `references/ui/*` | Tokens, screens, states, captures | Server logic |
| Reviewer | diff, `workflows/audit-project.md` | Severity-ranked findings | Rewrites |
| QA/release | test matrix, publish gate | Evidence-filled gates | Optimistic claims |
| Performance | profiler output, budget rig | Before/after numbers | Guesswork |

## Running a project

1. Designer produces `docs/design.md` (approved before building).
2. Architect produces service/remote/data map; implementer takes one slice at a time.
3. UI specialist owns the interface layer; reviewer checks every slice touching a boundary.
4. QA runs the matrix and fills `references/rigs/publish-gate.md`.
5. Orchestrator reports with the verification vocabulary; the user decides to publish.

## Parallelism rules

- Safe: designer (loop) + performance baseline; UI tokens + architecture design; static checks + a
  playtest.
- Unsafe: two implementers editing the same service, UI + gameplay overlays, two people changing the
  same data schema.
- Always sequential: data schema change → migration → tests.

## When the agent is solo

One agent per role work, roles used as hats, each handoff written down in `docs/progress.md` with the
status words. The contract is the same: a transition is only real when its evidence line exists.
