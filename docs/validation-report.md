# Validation Report

Run: 2026-12-11, aarch64 Linux, Python 3.13.5.

## Commands and results

```text
$ python3 tools/validate.py
192 markdown files | 0 errors | 0 warnings

$ python3 tests/check_package.py
PASS — 0 failed assertion(s)

$ python3 tests/check_routing.py
24 routes, 63 targets, 0 failures

$ python3 tests/check_routing.py
26 routes, 68 targets, 0 failures

$ python3 tools/package.py
zip:   dist/roblox-pro-skills.zip   (196 files)
skill: dist/roblox-pro-skills.skill (190 files)
single: dist/roblox-pro-skills-single.md (176 inlined appendices, 0 unresolved relative links)
test:  OK | 190 entries | root entries: ['roblox-pro-skills']

$ unzip -t dist/roblox-pro-skills.skill
No errors detected in compressed data.
```

Eval run (skill-creator): blind-graded with-skill 38/38, baseline 18/38 (+52.6 points), 8/8 evals
won. DataStore round-trip + migration + receipt idempotency verified in Play. See `evals/REPORT.md`.

Live Studio verification: 539 snippets compiled (4 failures fixed and re-verified), and the
RemoteGuard rig playtested in Play mode with 4/4 attack shapes blocked. See `TEST_REPORT.md`.

Anthropic's `quick_validate.py`: `Skill is valid!`

Full test narrative and the list of checks that could not run: `TEST_REPORT.md`.
