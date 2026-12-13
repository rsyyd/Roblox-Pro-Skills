<!-- origin: authored -->
# Kit: review loop and the mistake file

How each change is worked, and the failures this loop exists to prevent. The mistake file is not
decoration: every row cost a real owner time, and each one names the rule that stops it.

## The loop, per piece of work

1. **Plan.** If the owner asked to see plans first (R9), send a short numbered plan, plus a cost
   estimate for anything paid.
2. **Snapshot.** Commit, or copy the folder, before touching anything.
3. **Change only what was asked.** No bonus "improvements". An unrequested camera tweak cost a whole
   review round.
4. **Test.** Run `tools/check_all.sh` in the project made from `templates/starter-kit/`, or only the
   relevant tests for a small number change. Re-run balance or physics probes if the change touched
   either.
5. **Verify Studio sync.** Compare a hash of a script in Studio with the file on disk before saying
   "done". "I don't know what you changed but it did nothing" is the worst sentence in the process.
6. **Show it.** A screenshot from Play, plus an explicit "not checked" line.
7. **Log it.** `docs/REVIEW_NOTES.md` gets the round, newest on top, ticked off. Any new placeholder goes
   in `docs/PLACEHOLDERS.md`.

A review message with several items is echoed back as a numbered checklist and ticked off item by item.

## Milestone order

Work in order of risk, not in order of fun:

1. Core loop feel, grey-box, in Studio, with a screenshot in the first session.
2. Progression and economy, with a probe table.
3. UI against `standards/ui-ux-standards.md`.
4. Art pass, one approved hero asset before a batch.
5. Monetization, only after retention surfaces exist.
6. Social and live events.
7. Tutorial, then audio.
8. Polish, then the store page.

## The mistake file

### Process

| What happened | Rule |
|---|---|
| An overnight multi-agent build of several milestones was never run in Studio. First look: "it looks terrible". | A vertical slice in Studio with screenshots in the first session; small reviewed steps after that. |
| Approval stops were skipped, so identity decisions were baked in (roster ladder, chart-style tree, auto tricks) and all later reverted. | Run the intake interview. Get the yes on the brief. Stop at milestones. |
| "I don't even see your new edits". | Verify that Studio's source matches disk before saying done, or say exactly what to reconnect. |
| "You had it right the first time… put it back how it was", after a change broke a working mechanic. | LOCKED list, snapshot before each change, regression-test the core controls. |
| A camera "improvement" nobody asked for. | Change only what was asked. |
| A test value in Config while the owner played. | Debug values live only in a Studio-only dev panel. |
| "Owner purchase prompt" built as a custom test prompt; "admin event" misread. | Restate ambiguous requests in one line and confirm before building. |
| "I am not having a fun time reading all this", "tell me exactly what you are going to do". | Short checklists and level-by-level tables. Plan first when R9 says so. |
| "Did nothing for 12 minutes", "20+ minutes to test every time". | Time-box play-tests to about 2 minutes; never idle while holding Studio; batch work. |
| Half a usage window burned in one pass; credits gone on rejected renders. | Ask the budgets in R0; quote costs; one cheap sample before a batch. |
| Docs went stale after a pivot, claiming assets were not imported when they were. | One living `REVIEW_NOTES` and one `PLACEHOLDERS` file, updated in the same change. |
| The game was renamed mid-way and docs disagreed. | Lock the final title early; it drives the logo, icon, and store copy. |
| The store description said 12 countries when there were 13. | Generate store copy from Config facts. |
| Stray renders landed outside the project folder. | Confine every output path to the project. |
| A bare `python` did not resolve on the owner's machine. | Pin full tool paths in `AGENT_RULES.md` once found. |

### Controls and feel

| What happened | Rule |
|---|---|
| The launch control was rebuilt three times (power bar → timing tap → drag-then-time). | Frame-by-frame control script plus a reference clip, read back and approved. |
| Tricks played themselves. | Ask skill versus assisted (R2). |
| A timing slider showed before the pull-back; "only the bar moves, not the vehicle". | The HUD table plus the control script say exactly what shows when. |
| Holding W after a missed landing looped forever; the run never ended. | Fuzz the state machine with held inputs, one test per edge case. |
| Backflips capped at a number of turns per jump. | No hidden caps on player skill; test long holds. |
| Floating on water, clipping ramps, a cut at the start, a jump at the start. | Per-hull water height, full collision, continuous camera, the same scenery seed across phases. |
| Removing a ramp silently killed a whole feature. | Feature probes re-run after physics changes. |
| Ramp heights snapped because the simulation treated a ramp as a point. | Give the simulation the real shape; visuals derive from it. |
| A hard height cap "just kind of stops". | Soft knees: ease into a ceiling. |

### Art and audio

| What happened | Rule |
|---|---|
| 55 script-built models: "awful", "AI slop". | Hero assets from real meshes or image-to-3D; scripts for props only. |
| "Too cartoonish" → "way too realistic" → "in between". | Style point and postcards before any 3D. |
| "What happened to the snowy theme?" | A theme rule in every asset prompt; check against approved assets. |
| Part-built landmarks shipped ("still made of parts"). | Showing nothing beats an ugly stand-in for hero scenery. List placeholders. |
| Attachments floated or clipped on different models; hands off the handlebars. | Raycast fitting, per-model offsets in Config, render every model × part. |
| A prop drew 1.2 studs tall; a mustard-yellow landmark. | Verify size and colour in place through the dev panel. |
| A loose plate floated off an import. | Check imports for loose islands. |
| The importer dropped colours. | Colour by name suffix. |
| "No asset content representation", "asset type does not match". | Recheck after processing; track broken ids. |
| Mixed "exports" and "previews" folders, duplicate imports. | One folder per batch with a numbered checklist. |
| Sounds played late. | Preload and clone. |
| "Get rid of all of your sound effects and just use mine." | Ask about the owner's library and meme sounds first. |
| Volumes off several times. | Volumes in Config; the owner listens. |

### UI and tutorial

| What happened | Rule |
|---|---|
| A meter "in the way of the character"; panels covering END RUN and the boards. | HUD in corners; hide overlays by phase. |
| "The no thanks button is so damn small." | Big buttons; click anywhere to close. |
| A box 58 px too high. | Full-screen GUIs measure from under the top bar. |
| Tiles overlapped. | One UIScale per element. |
| A line on the rebirth screen. | Dim overlays cover the full screen. |
| Tutorial redone five times. | Dark spotlight, one to three words, event-triggered; update it with every mechanic change. |
| The first jump was too short to teach flips. | Check tutorial steps against the physics. |
| Console: stick focus, B double-fire. Phone: panels off-screen after rotation. | Test with a gamepad and a phone; list what was not tested. |

### Economy, store, social, publishing

| What happened | Rule |
|---|---|
| A late rebirth needed 9.4 trillion coins; "really grindy". | Pacing targets in the brief; bot probes over the whole curve. |
| A tier worse than the one before it. | A monotonic-tiers test. |
| Upgrades "don't make an impact". | Measure the outcome delta per unlock. |
| Upgrades stopped mattering at a cap. | Migrate owned nodes to a useful stat. |
| "Keeps saying you already own this." | The creator owns every pass in Studio; skip that grant; the dev panel resets. |
| A screen froze: a remote with no server handler. | A test that every remote has a handler; client call timeouts. |
| A Studio admin event reached live servers. | Guard cross-server messaging with `RunService:IsStudio()`. |
| Product ids stayed 0 until late. | Publish privately early; grant Open Cloud scopes. |
| The maturity rating came out 13+. | Answer carefully; no paid random items. |
| Studio signed out so saves failed, minimised so no screenshots, local file so no DataStores. | Session checklist in `references/studio/mcp-orchestration.md`. |

Related: `workflows/build-from-brief.md`, `workflows/test-project.md`,
`references/rigs/publish-gate.md`, `templates/game-project/AGENT_RULES.md`.
