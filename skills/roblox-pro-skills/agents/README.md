# Agent Package

Specialist roles for the Roblox Pro Skills ecosystem. The orchestrator dispatches; each role has one
job, a small input, and a verification contract.

| Agent | Responsibility | Use when |
|---|---|---|
| [master-orchestrator.md](master-orchestrator.md) | Routing, gates, integration, honest reporting | Any multi-step request |
| [skill-router.md](skill-router.md) | Map request → minimal files | Unsure what to load |
| [game-designer.md](game-designer.md) | Loop, scope, economy, acceptance checks | Idea → buildable design |
| [roblox-architect.md](roblox-architect.md) | Services, remotes, data, boundaries | Design → technical plan |
| [implementer.md](implementer.md) | One vertical slice, smallest correct code | Plan → code |
| [ui-ux-specialist.md](ui-ux-specialist.md) | Design tokens, screens, states, device matrix | Any player-facing UI |
| [reviewer.md](reviewer.md) | Severity-ranked code review | Before merge / ship |
| [qa-release.md](qa-release.md) | Test evidence, publish gates, launch watch | Before release |
| [performance-engineer.md](performance-engineer.md) | Measure, attribute, fix, guard | Lag / memory / network |

## Contract

Every agent reports with the verification vocabulary in `references/rigs/publish-gate.md`
(`Implemented`, `Static-check passed`, `Tested`, `Visual-checked`, `Unverified`) and names the
evidence for each line. No agent may upgrade its own claim without observed output.
