<!-- origin: authored -->
# Prompt library

Copy-paste prompts for the five phases a new Roblox project actually passes through. Each one names
the files the agent should read, so the prompt does not have to carry the process itself.

Replace the bracketed parts. Keep the prompts short; a long prompt invites the agent to guess.

## 1. Start: intake

```text
I want to build a Roblox game: [one line about the idea, or "no idea yet, help me pick"].

Read workflows/kit-intake.md, then references/design/intake-interview.md. Run the interview round by
round, at most four questions per call, recommended option first. Write my answers into
docs/GAME_BRIEF.md as we go. Do not write game code until I approve the brief.

If I have no idea, read references/design/market-fit.md first and give me three niches with the catch
for each, then run the interview.
```

Files: `workflows/kit-intake.md`, `references/design/intake-interview.md`,
`references/design/market-fit.md`, `templates/game-project/GAME_BRIEF.md`.

## 2. Scaffold

```text
The brief is approved. Scaffold the project.

Read templates/starter-kit/README.md, then run tools/new_project.py [target] [slug] --brief
docs/GAME_BRIEF.md. Run rokit install --no-trust-check and tools/check_all.sh; it must print
ALL CHECKS PASSED before you continue. Fill the LOCKED table in docs/AGENT_RULES.md with what I just
approved, and list the placeholders the starter ships with in docs/PLACEHOLDERS.md.

Tell me the exact manual steps I have to do (publish privately, API access) instead of doing them
silently.
```

Files: `templates/starter-kit/README.md`, `references/architecture/service-layer.md`,
`references/data/schema-migration.md`, `references/rigs/cost-and-data-safety.md`.

## 3. Vertical slice

```text
Build the smallest playable core loop from the brief: [one round / one run / one placement], real
controls, grey-box art.

Read references/gameplay/game-feel.md and the control script in docs/GAME_BRIEF.md before writing
input code. Keep every tunable number in src/shared/Config/. Server decides, client asks: follow
references/rigs/remote-auth.md for anything the client can reach.

Then play it in Studio through the MCP, time-boxed to two minutes, screenshot it, and tell me what is
placeholder. Do not add art, UI polish, or meta systems until I have seen it run.
```

Files: `references/gameplay/game-feel.md`, `references/rigs/remote-auth.md`,
`references/ui/hud-and-tutorial.md`, `references/studio/owner-session.md`.

## 4. Review round

```text
Here is my review: [paste the list, in my words].

Read references/design/review-loop.md. Repeat my items back as a numbered checklist, fix them one at a
time, and tick each one off with what changed and where. Run the tests for anything you touch, plus the
economy or physics probe if either moved. Add a "Not checked:" line for anything you could not verify.

Do not change anything I did not ask for. If a fix would break a LOCKED item, stop and ask.
```

Files: `references/design/review-loop.md`, `templates/game-project/REVIEW_NOTES.md`,
`templates/game-project/AGENT_RULES.md`.

## 5. Publish

```text
I want to publish. Read references/monetization/publishing-store.md and
references/rigs/publish-gate.md.

Walk the go-live checklist and report every line with one of the gate words: Implemented,
Static-check passed, Tested, Visual-checked, or Unverified. Generate the store description from facts
in Config so the numbers are true. Tell me which lines only I can do, and say plainly that no tool can
press Publish for me.
```

Files: `references/monetization/publishing-store.md`, `references/rigs/publish-gate.md`,
`references/networking/social-and-events.md`.

## Notes

- One phase per message. Asking for the scaffold and the slice together is how a project ends up with
  code nobody has seen run.
- If the agent starts building before the brief is approved, the prompt was too vague about the gate.
- "You decide" is allowed, but it must come back with the decision written down and flagged in the
  summary, not silently chosen.

Related: `workflows/kit-intake.md`, `references/design/intake-interview.md`,
`references/design/review-loop.md`, `references/design/market-fit.md`.
