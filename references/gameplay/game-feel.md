<!-- origin: authored -->
# Game feel: the control contract

Input is the part owners notice first and describe least precisely. Write it down, get a yes, then
code. This page is the contract and the physics rules that keep it feeling right.

## Write the control script first

Numbered steps, per device, in the order the player meets them:

1. The input on mouse, touch, keyboard, and gamepad.
2. What appears on screen, and what must **not** appear yet.
3. Success and fail outcomes, with the numbers attached.
4. When the action is allowed, and what cancels it.
5. Whether it stacks or combos, and the multiplier.

Store the approved version in `docs/GAME_BRIEF.md` under R2 and copy the decisions into the LOCKED table
of `docs/AGENT_RULES.md`. Changing a control means updating the tutorial and re-testing the other core
controls in the same change.

## Worked example: a timing launch

The approved shape after three rebuilds:

1. Click or touch and **drag left or down** to pull back. The vehicle follows the drag and the engine
   revs. Space, R2, or A pulls back steadily while held.
2. The timing bar is **hidden until fully pulled back**, then it appears.
3. Zones red | orange | yellow | GREEN | yellow | orange | red. **Only the marker moves**, one second
   per sweep. The vehicle does not oscillate.
4. Let go:

   | Grade | Where | Power |
   |---|---|---|
   | PERFECT | green, half-width 0.06 | 100% |
   | GREAT | half-width 0.17 | 93–100% |
   | GOOD | half-width 0.30 | 85–93% |
   | OK | edge of the bar | 72–85% |

   The floor stays at 72% so a new player still clears the first obstacle.
5. Releasing before full pull-back cancels: no launch.
6. Server side: the marker is a function of server time; the client sends only its release time;
   releases older than 0.5 s are refused; an "auto launch" pass always scores perfect, checked on the
   server. The pipeline is `references/rigs/remote-auth.md`.
7. Grade sizes are felt, not huge: about 164 / 154 / 143 / 123 studs across the four grades.

The two rejected versions are worth remembering: "the whole thing goes back and forth" made the
vehicle oscillate, and "a counter or slider before I start pulling back" showed UI before it was
relevant.

## Worked example: air tricks

- W/S flip, A/D spin, on arrows, phone swipe, or stick. Allowed in **every** hop, including after a
  dive pop-up.
- Rates: flip 1.6 turns/s, spin 1.8 turns/s.
- A clean landing is within `LandingTolerance` of upright: 0.09 turns, about 32°. 0.07, about 25°, felt
  too strict to the owner.
- Reward: +5% speed, plus 2% per extra trick; coin bonus +4% per landing, 2% per extra trick, capped at
  +80%. Labels sit **above the vehicle**: "BACKFLIP ×2 + 360", not in the screen centre and not over the
  rider's head.
- A missed landing **when too slow to continue settles the run**; otherwise it dives. Without that rule,
  holding W looped flip → miss → dive → pop-up forever.
- Fuzz test: a bot holding each key for a whole run must still end the run.

## Physics rules that survived every redesign

- **Sit in, not on.** Each hull or character has its own ground or water height in Config. "It looks
  like it's floating" came back repeatedly until this was per-model.
- **Full-body collision.** Anything the player touches reacts: breaks, bounces, or blocks. Nothing
  passes through.
- **No cuts or teleports** between phases: hub → start → run → results. Move the camera continuously,
  and build the same scenery seed in the hub as in the run so nothing pops at the start.
- **Soft knees, not hard caps.** Height and speed ceilings that "just stop" read as broken. Ease into
  them.
- **Ramps and boosts scale with current speed** when upgrades should matter. If a boost ignores
  upgrades, the upgrade ladder stops feeling real.
- **Rare specials stay rare.** A glowing pad about once per 3 km, a rarer pad about one in ten of those.
  A ring worth +4 studs/s, not +22, or the common case becomes trivial.
- **Check the tutorial against the physics.** A first jump of 0.8 s was too short to teach flips; moving
  the first ramp to 75 studs fixed it.

## Camera

- Ask once (R2 Q2.3), then **lock it**. The usual answer is a fixed chase camera behind and slightly
  above, at the same angle in every phase.
- Do not improve the camera unasked. Owners notice, and they roll it back.
- Effects follow the camera, or they drift to one side. Make sure the big moment is in frame;
  fireworks "so zoomed in I can't see them" happened once.
- If the player is the vehicle rather than an avatar, set `Players.CharacterAutoLoads = false` and drive
  the camera from a client controller.

## Test the feel, not just the numbers

- Play the slice yourself through the Studio MCP, time-boxed to about two minutes.
- Screenshot the exact moment: mid-air, at the bar, mid-turn.
- Ask the owner about **feel and camera** before art, UI polish, or meta systems. That is the review
  that saves a rebuild.

Related: `standards/ui-ux-standards.md`, `references/ui/input.md`,
`references/design/review-loop.md`, `references/studio/mcp-orchestration.md`.
