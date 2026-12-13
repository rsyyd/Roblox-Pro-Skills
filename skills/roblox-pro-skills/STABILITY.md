# Is this stable?

Short answer, dated 2026-12-11, version 1.1.x: **it works, and it is not finished.**

Those are separate claims and both are true. An agent can pick this up today and produce measurably
better Roblox work with it — 38 of 38 graded assertions against 18 of 38 for the same prompts without
it. The machinery that keeps the thing honest also works: validation, CI, packaging, and a reporting
vocabulary that makes "I didn't check" a thing you have to say out loud.

What is not finished is the long tail. Most of the inherited writing is prose nobody re-executed.
Some engine claims are dated. The surface is wide enough that quality varies as you move across it.

## What has been proven

| Claim | How it was proven | Repeatable |
|---|---|---|
| Structure, links, headers, deprecated calls, fence policy | `tools/validate.py`, zero errors | yes, in CI |
| The archives open and contain what they claim | `tools/package.py`, `tests/check_package.py` | yes, in CI |
| Every content file is reachable from the entry point | reachability test | yes, in CI |
| Routing covers real prompts | 26 routes, zero failures | yes, in CI |
| 539 Luau snippets compile | live Studio compiler | no, needs a Studio session |
| The remote rig blocks a forged price, an unknown item, a bad type, and a 20-call flood | Play session, 4 of 4 attacks | no, needs Studio |
| The save path debounces, skips a nil snapshot, and flushes real data | store double in Studio | no, needs Studio |
| DataStore round-trip, migration, receipt idempotency | in-memory Play DataStores | no, needs Studio |
| The HUD clears the top bar, meets 44 px targets, hits 12.8:1 contrast, and responds to a real click | measured viewport | no, needs Studio |
| The bundled example's eight checks pass | re-run independently, 8 of 8 | yes, with Lune |
| The skill improves output | blind A/B, two graders | partly — eight evals is a small sample |

## What has not been proven

**Roughly 45,000 lines of inherited prose.** 91 files came in from the older lesson library (31,649
lines), 48 from the current-API set (6,828). Only the example code was executed. Everything else is
described behaviour. The specific worry is age: the older library's engine facts date from early 2026
and were not re-verified line by line. Files that depend on them now carry a dated notice — but
noticed is not verified.

**Anything multiplayer.** No test with two or more clients. Replication, network ownership, lobby
flows, and round transitions are documented, never observed.

**DataStore under real conditions.** In-memory Play does not reproduce request throttling, a
hundred-player shutdown, or two servers contending for the same session lock.

**The map pipeline.** No SceneSpec was ever applied through a bridge — the gateway I tested with has
no applier. The specs are schema-valid and nothing more.

**Six of the eight evals are single samples.** One run per prompt, one pair of graders. Reliability
claims need repeated runs and a look at where the graders disagreed.

**The 25-second shutdown deadline** in the save path has never actually fired.

**Discovery on other hosts.** The folder layout matches each agent's published convention. It was
never installed and loaded there, because none of those agents runs on this machine.

## Where quality is uneven

| Area | State |
|---|---|
| Security, data, remote design | Strong. The rigs are executed and attacked on purpose. |
| Luau and UI | Good. Compiled, measured, and one claim corrected by measurement. |
| Gameplay, networking, animation | Mixed. Large inherited sections, prose only. |
| Genre templates | Useful skeletons. Persistence is deliberately absent, and now says so. |
| Design and psychology material | Dated, structurally sound. |

## If you want to push it further

Ordered by value per hour of work:

1. **A second eval iteration with repeated runs.** Cheapest way to find where the skill still
   misleads. About two hours.
2. **A two-client playtest of the lobby and round flow.** Closes the largest untested surface. About
   three hours.
3. **Re-verify the ten most-cited old claims** against the Creator docs and stamp each with a date.
   About four hours.
4. **A production DataStore soak** — test place, API Services on, fifty-player bot. Closes the
   throttling blind spot. About four hours.
5. **Apply one SceneSpec through a bridge** to prove the map path end to end. About two hours.

## The practical conclusion

Use it. Keep the reporting discipline, because that is what makes it safe while it is still
incomplete: the skill's own rules require saying `Unverified` when something was not observed. Do not
treat it as an authority on engine behaviour without checking the files marked as dated.
