<!-- origin: authored -->
# UI: HUD table and tutorial pattern

Two artefacts a new game needs before UI code: the HUD table from the brief, and a tutorial that matches
the physics. Both come from owners correcting the same mistakes in the same order.

## The HUD table is law

Every element gets a row in the brief before it is built:

| Element | Shows when | Hides when | Where |
|---|---|---|---|
| Launch bar | fully pulled back | released or cancelled | bottom centre |
| Hint line | at the hub | run starts | bottom centre |
| Coins | always | — | top right |
| Distance meter and progress bar | run | results | top centre |
| Action buttons | run, only when usable | results | bottom right |
| Upgrades / shop | hub only | start | left side |
| End run | run | results | bottom left |

## Rules

1. **Never cover the character.** The HUD lives in the corners.
2. **Show a control only while it is usable.** Hide locked content, or reveal it through darkness as it
   unlocks. A slider shown before the pull-back was one owner's complaint.
3. **Context-aware hints.** "Click and drag LEFT to pull back", "Drag LEFT to pull back" on touch,
   "Hold R2 to pull back" on a gamepad. Then "Let go in the GREEN!" with the key word coloured. RichText
   does this cheaply.
4. **Match Roblox's own round buttons** near the top bar: 44 px circles, 12 px from the top, placed next
   to Roblox's, not on top of them.
5. **Popups** get big buttons, click anywhere outside to close, no countdown timers, and a big decline
   button. "The no thanks button is so damn small" is the exact complaint this rule answers.
6. **Dim overlays cover the full screen.** A shade that stops short leaves a visible line across the
   screen.
7. **One UIScale per element.** Roblox honours one scale, so put it on a holder frame, not on both a
   frame and its children.
8. **Full-screen GUIs measure from under the top bar.** A panel 58 px too high is usually a missing
   `IgnoreGuiInset` on the full-screen container.
9. **No boxes inside boxes**, and no price clutter on buttons unless the product table asks for it.
10. **Build UI in code** with one small helper library: rounded frames, strokes, gradients, a single
    font. It diffs, reviews, and changes cleanly; hand-placed instances in the place file do not.
11. **Test on a phone-sized viewport and with a gamepad**: stick focus, B double-firing, invisible
    backdrops stealing focus, rotation pushing panels off-screen. Studio emulation is not a real phone,
    so say what was not tested.
12. **Hide owner and developer buttons during a run.** They once covered the end-run button.

## The tutorial pattern owners accepted

It took five versions to land this:

- **Dark screen with an iris spotlight** on the one thing to do.
- **One to three big, bouncing words** per step: "DRAG LEFT!" → "PULL BACK!" → "WAIT FOR GREEN…" → "LET
  GO!" → "NICE LAUNCH!". Animated hand or key caps press themselves.
- **Triggered by real game events**, never timers. Slow motion at the key moment: the ramp lip, the
  nitro window.
- **Moves on after two tries**, so nobody is stuck. Saved per player (`tutorialStep`) and replayable from
  the developer panel.
- **Order matches the physics.** Teach what is possible first. If the first jump is too short to flip,
  move the ramp or teach upgrades first.
- **Ends with a gift**, then daily rewards, then "YOU'RE READY!".
- **Every change to a taught mechanic updates the tutorial in the same change.** Add "update tutorial" to
  the checklist for any control edit.

## Loading screen

Make it feel like the game: the real vehicle idling while a meter fills, then the launch. Use the real
logo, keep it shorter than the asset preload, and cap it at about 45 s so it never becomes the
experience.

Related: `standards/ui-ux-standards.md`, `references/ui/patterns.md`,
`references/ui/foundations.md`, `references/gameplay/game-feel.md`.
