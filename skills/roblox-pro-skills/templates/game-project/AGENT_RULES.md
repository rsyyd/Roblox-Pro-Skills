<!-- origin: authored -->
# Project Rules

Read this at the start of every session. The owner can edit it at any time, and their edit wins.

## LOCKED: approved, do not change unless the owner asks for that exact change

| What | Approved on | Notes |
|---|---|---|
| (e.g. launch input: drag back, bar appears only at full pull, only the marker moves) | | |
| (e.g. chase camera angle and distance) | | |

Approved mechanics and assets go here as they are signed off. This list is what stops a later
"improvement" from quietly undoing a decision the owner already made.

## Allowed without asking

- (from the brief, R9: e.g. stop/restart Studio play-tests, save the place file)

## Always ask first

- Anything paid: quote the cost before the job, one sample before a batch.
- Anything published, public, or sent to another person.
- Git commits, unless the owner allowed them above.
- Deleting assets, and any change to a LOCKED row.

## Never

- Spend Robux, type passwords, create accounts, or take over the mouse. In-engine Studio input through
  the MCP is fine.
- Leave test values in `src/shared/Config/` or leave test objects in Studio.
- Say "done" without checking that Studio holds the change.
- Present a placeholder as final.

## Paths on this machine

- Python:
- Blender:
- Project root:

Pin full tool paths here once they are found. A bare `python` that does not resolve has cost real
sessions before.

## Per change

1. Snapshot (commit or local copy).
2. Change only what was asked.
3. Tests, plus the economy or physics probes if the change touched either.
4. Regression-test the core controls.
5. Verify that Studio matches disk; then look at it in Play.
6. Screenshot, then update `docs/REVIEW_NOTES.md` and `docs/PLACEHOLDERS.md`.
7. If a taught mechanic changed, update the tutorial in the same change.
