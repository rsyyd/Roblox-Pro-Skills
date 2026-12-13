# Standard: Quality and Verification

<!-- origin: authored -->
<!-- confidence: process gate; vocabulary mirrors references/rigs/publish-gate.md -->

## Verification vocabulary

| Word | Defined as |
|---|---|
| Implemented | Code exists and is wired in |
| Static-check passed | linter/typecheck/validator ran and passed on the changed files |
| Tested | a test/playtest executed and its result was observed |
| Visual-checked | a capture or measured value was inspected |
| Unverified | none of the above; say what is missing |

Only these words appear in status reports. "Should work", "basically done", and "works on my
machine" are not statuses.

## Rules

1. **Claims carry evidence** — command/tool + observed output. No observation, no claim.
2. **Ship gates**: `references/rigs/publish-gate.md` rows decide "ready"; Critical/High findings
   block regardless of other scores.
3. **Fail loudly, fix early**: a reproducible failing check outranks new features.
4. **Scope cuts are explicit**: unverified checks out of scope are listed with the blocker, not
   silently dropped.
5. **No fake completion**: placeholder UI text, `TODO` handlers, and unimplemented "config" paths
   are defects, not a phase.
6. **Honest evidence wins over favorable evidence**: partial samples and known-bad cases are
   recorded as such; cherry-picking good runs is a process failure.
7. **Verification is per change**: passing a full audit last week is not evidence for today's slice.

## Evidence formats

- Quality dashboard: `docs/quality-dashboard.md`
- Publish evidence: `references/rigs/publish-gate.md` output block
- Findings: `agents/reviewer.md` format

Related: `workflows/test-project.md`, `agents/qa-release.md`,
`references/rigs/publish-gate.md`.
