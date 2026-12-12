<!-- origin: authored -->
# Intake interview

The question bank that runs before any game code is written. Every question earned its place: skipping
it cost a real project hours of rework, or a whole feature the owner then rejected. The "Prevents" line
names that failure.

## How to run it

- Ask with the question tool: **at most 4 questions per call**, 2–4 options each, recommended option
  first with "(Recommended)" at the end of its label. The tool adds "Other" itself; never add one.
- Go round by round, R0 → R10. After each round, append the answers to `docs/GAME_BRIEF.md` immediately,
  so a session that dies loses nothing.
- Some answers need words, not buttons: control specs, reference links, product lists, HUD rows. Ask
  those in plain chat, one short message with a numbered list of exactly what you need.
- Skip a question only when an earlier answer settles it. If the owner says "you decide", decide, write
  the choice and the reason in the brief, and flag it in the summary.
- A **beginner** (R0 Q0.1) gets plain-English options and no jargon. Define a term the first time it
  appears: CCU = players online at once, DataStore = Roblox's save system, Rojo = the tool that syncs
  files into Studio.
- After R10, show a **one-screen summary** of the brief and get an explicit "yes, build it". That yes is
  the gate in `workflows/build-from-brief.md`.

Template to fill in: `templates/game-project/GAME_BRIEF.md`.

---

## R0. You, your setup, your budget

**Q0.1 How much have you built on Roblox before?** *(header: Experience)*
- Never opened Studio
- Made small things in Studio
- Published a game before
- I code Luau myself

Prevents: jargon the owner cannot follow ("what is CCU"), and steps they do not know how to do (finding
a setting in Properties, deleting a duplicate import).

**Q0.2 How should code get into Roblox Studio?** *(header: Sync)*
- Studio MCP: the agent edits Studio directly (Recommended)
- Rojo live sync from files
- Both: files plus Rojo, MCP for testing
- Not sure, set it up for me

Prevents: "I don't know what you changed but it did nothing", where Studio ran stale code because Rojo
had disconnected. Whichever is chosen, check that Studio matches the files before saying "done".

**Q0.3 What AI plan or usage budget are you on?** *(header: AI budget)*
- Max-tier plan, long sessions are fine
- Mid plan: be careful with long runs
- Low: keep every pass small
- Pay-as-you-go: tell me costs

Prevents: "you already used about 50% of your 5 hour usage in that last pass alone".

**Q0.4 Budget for paid generators (AI 3D models, images, video)?** *(header: Gen budget)*
- $0: free tools and Blender only
- Small: ask me before every paid job (Recommended)
- Medium: up to a set monthly amount
- Whatever it takes for quality

Prevents: surprise generator bills, and expensive renders the owner then rejected.

---

## R1. The game in one breath

**Q1.1 What kind of game is it?** *(header: Genre)*
- Launch / distance progression (launch, fly, upgrade, repeat)
- Obby / parkour
- Tycoon / simulator
- Something else (describe it)

**Q1.2 Is there a reference game you want to be like?** *(header: Reference)*
- Yes: very close to it (same feel, our own art)
- Yes: loosely inspired
- No reference

Then ask in chat: **game names or links, plus 3–5 screenshots or a short screen recording.** For each
one, ask what to copy, what to change, and what to avoid. If the agent cannot play the game, the owner
records clips. `references/reference-games/` already holds dossiers for eleven shipped genres: start
there and ask only what the dossier cannot answer.

Prevents: "remember the references that looked way better, why doesn't ours", and half the later
pivots (a skill tree "exactly like the references", a camera "like the reference").

---

## R2. Controls and feel

**Q2.1 Skill or assisted?** *(header: Skill)*
- Skill-based: the player's timing and input decide the result (Recommended)
- Assisted: the game smooths it, harder to fail
- Mixed

Prevents: "too easy… it does it by itself", after the agent added aim assist nobody asked for.

**Q2.2 Which devices?** *(header: Devices)*
- Computer first, phone later
- Phone first
- Computer, phone, tablet, console

Prevents: a HUD that only works with a mouse, and console needing systems the game does not have.

**Q2.3 Camera.** Circle one: fixed chase / free orbit / top-down / side-on. Lock it once approved.

Prevents: an unrequested camera "improvement" that cost a whole review round.

**Q2.4 The control script.** Ask in chat, then read it back:

1. The input per device: mouse, touch, keyboard, gamepad.
2. What appears on screen, and what must **not** appear yet.
3. Success and fail outcomes, with numbers.
4. When the action is allowed, and what cancels it.
5. Whether it stacks or combos, and the multiplier.

Prevents: a launch control rebuilt three times (power bar → timing tap → drag-then-time), and "only the
bar moves, not the vehicle".

**Q2.5 Physical feel.** Ask in chat: does the player sit in the world or on it? Full collision or pass
through? Is a teleport or cut between phases acceptable? Height and world-edge behaviour: hard stop or
soft ceiling?

Prevents: "it looks like it's floating", clipping through ramps, and a height cap that "just stops".

---

## R3. Look

**Q3.1 Style point.** *(header: Style)*
- Cartoon
- Stylised, semi-real (Recommended for most genres)
- Realistic

Prevents: "too cartoonish" → "way too realistic" → "in between", three art passes later.

**Q3.2 Theme rule.** Ask in chat for one sentence every asset must obey ("everything is frozen and
snowy"). Every asset prompt repeats it.

Prevents: "what happened to the snowy theme?"

**Q3.3 Asset sources.** *(header: Assets)*
- Roblox parts and the free Toolbox, for now
- Blender built here, plus the free library
- Paid image-to-3D, quote first
- I supply models

**Q3.4 Placeholder policy.** *(header: Placeholders)*
- Grey boxes everywhere, list them (Recommended)
- Only props may be grey; hero scenery waits
- Nothing may look unfinished

Track the answer in `templates/game-project/PLACEHOLDERS.md`. Prevents: part-built landmarks shipped as
final, and "still made of parts".

---

## R4. World and progression

**Q4.1 Zones.** Ask in chat for the zones in order, with the look and 2–3 signature landmarks each.

**Q4.2 Roster.** *(header: Roster)*
- One hero character or vehicle
- A ladder with visible upgrades
- Skins only, no stat ladder

**Q4.3 Rebirth or prestige.** *(header: Prestige)*
- Yes, with a permanent multiplier and a new look
- Yes, but cosmetic only
- No

**Q4.4 Pacing targets.** Ask in chat for three numbers: first rebirth or milestone (minutes), last
content (hours), and what a maxed player reaches. These go in Config comments and in the balance probe.

Prevents: "rebirth 30 needed 9.4 trillion coins", "really grindy", and "only get to Italy".

---

## R5. UI

**Q5.1 UI style.** *(header: UI)*
- Rounded cards, one font, bold numbers (Recommended)
- Native Roblox look
- Minimal, corners only

**Q5.2 HUD table.** Ask in chat for four columns: **Element | Shows when | Hides when | Where**. Every
element has a row before it is built.

Prevents: a meter "in the way of the character", and panels covering END RUN and the scoreboards.

**Q5.3 Popups.** Ask: countdown timers allowed? How big is the decline button? Click outside to close?

Prevents: "the no thanks button is so damn small".

---

## R6. Robux

**Q6.1 Pushiness.** *(header: Pushiness)*
- Light: one shop button, an offer every 3–5 runs (Recommended)
- None: no monetization yet
- Strong: frequent offers

**Q6.2 Product table.** Ask in chat: **Product | Type | R$ | Exactly what it does | Button lives |
Button label**. Type is game pass (once) or developer product (repeatable). Gifts must be developer
products.

Get an explicit yes on the table. Prevents: "get rid of the R$5 on the end run", "the extra VIP prompt
is not what I meant".

---

## R7. Multiplayer and social

**Q7.1 Server size.** Ask for the number, and note it is set in Creator Hub > Places > Access, not in
code.

**Q7.2 Leaderboards.** *(header: Leaderboards)*
- In-game boards, saved by the game (Recommended)
- Creator Hub leaderboard
- Both
- None

Explain the difference before asking: in-game boards are written by the server to an OrderedDataStore
and are global; the Creator Hub board only reads one of those stores so Roblox can display it. They are
not the same thing.

Prevents: "I meant the leaderboard in Creator Hub… I thought you had access".

**Q7.3 Friends, groups, VIP.** Ask whether the game should reward friends, groups, or VIPs, and remember
a group costs Robux to create, so it is the owner's job.

**Q7.4 Live events.** Ask for the events and the effect of each. Cross-server broadcasts get an
`IsStudio` guard.

Prevents: "a Studio admin event reached live servers".

---

## R8. Tutorial and sound

**Q8.1 Tutorial.** *(header: Tutorial)*
- Yes: dims the screen, spotlights one action, few words, triggered by real game events (Recommended)
- Simple text tips
- None

The tutorial changes whenever a mechanic it teaches changes. Put "update tutorial" on the checklist of
every control change.

**Q8.2 Sounds.** *(header: Audio)*
- I supply my own sounds (Recommended if the owner has them)
- You source free, licence-safe sounds
- Mix: mine first, fill the gaps

Then ask: meme sounds OK? Music per state (menu / run / event)? Which events escalate? Note Roblox's
monthly audio upload cap, so batch uploads.

Prevents: "get rid of all of your sound effects and just use mine".

---

## R9. How we work together

**Q9.1 Before big changes.** *(header: Process)*
- Show a short plan first, then build (Recommended)
- Just build, I will review

**Q9.2 Report style.** *(header: Reports)*
- Short checklist: what changed, what to test (Recommended)
- Detailed explanations

**Q9.3 What may the agent do without asking?** *(header: Permissions, multi-select)*
- Stop and restart Studio play-tests (Recommended)
- Save the place file
- Spend generator credits under a set amount
- Commit to git

**Q9.4 Time limit for testing each change.** *(header: Test time)*
- About 2 minutes (Recommended)
- Up to 10 minutes
- As long as needed

Prevents: "make sure you aren't spending 20+ minutes to test every time", "did nothing for 12 minutes".

**Always, no question needed:**

- keep `docs/REVIEW_NOTES.md` with every review item, ticked off when done;
- keep the LOCKED list in `docs/AGENT_RULES.md`: approved mechanics and assets that must not change
  unless the owner asks;
- when a message has several items, echo them back as a checklist and tick each one off in the reply.

---

## R10. Accounts and Creator Hub

**Q10.1 Creator Hub access.** *(header: Hub access)*
- Your signed-in browser: you click, the agent reads (Recommended)
- Built-in browser after you sign in
- Open Cloud scopes you grant
- None: give me exact click paths

Never type a password. Prevents: "I don't know how to make it go onto the live game".

**Q10.2 Products already created?** Ask for pass and product ids, or whether the agent should create
them once the place is published. An id of 0 hides the button, which is how the game ships early.

**Q10.3 Group.** Ask whether a group exists, and its id if it does. A group id of 0 hides every
group-only button.

---

## Finish

1. Write the change log line for every "you decide" answer.
2. Show the one-screen summary: hook, control script, theme rule, zones, progression targets, HUD table,
   products, server size, budgets, allowed actions, first milestone.
3. Ask "Build it?". Record the date on the brief's approval line.
