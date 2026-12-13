<!-- origin: legacy-lessons -->
# Game Design: Best Practices

> Design best practices, anti-patterns, and the pre-production checklist.
> Verify against current docs before relying on details.

> **Currency note:** this file came in from the older lesson library and has not been re-verified against the 2026 API. Treat engine facts as leads to confirm in the Creator docs; the patterns and failure modes are the durable part.

## Best Practices

### Test with Real Players Early

Do not wait until the game is "done" to show it to players. Roblox makes this easy: publish a beta, invite playtesters, and watch what they do.

- Watch new players without guiding them. Where do they get confused? Where do they get bored? Where do they leave?
- If you have to explain something, the design needs to communicate better.
- Track quantitative data (session length, drop-off points, purchase rates) alongside qualitative feedback (fun, confusion, frustration).

### Iterate on Analytics Data

Roblox provides analytics. Use them.

- **Session length** -- if average session length is under 10 minutes, the core loop is not engaging enough.
- **D1/D7/D30 retention** -- track these religiously. If D1 drops, your FTUE is broken. If D7 drops, your progression is too slow or too fast. If D30 drops, your endgame lacks depth.
- **Monetization per session** -- this tells you if players feel the game is worth spending in, not just playing.
- **Drop-off points** -- where do players quit? Map this to game content and fix the weak points.

### Balance Depth and Accessibility

The best Roblox games are "easy to learn, hard to master." A new player and a 1,000-hour veteran should both find something to enjoy.

- Surface-level simplicity: anyone can understand the core loop in seconds.
- Hidden depth: experienced players discover advanced strategies, optimizations, and build paths over time.
- Multiple engagement modes: casual players have fun playing 10 minutes. Hardcore players have fun optimizing for 10 hours.

### Respect Players' Time

Players are choosing to spend their limited time in your game. Honor that choice.

- Every session should deliver progress. Even a 5-minute session should yield something.
- Do not waste time with unnecessary animations, loading screens, or forced waits that serve no design purpose.
- AFK rewards at reduced rates are better than zero -- they acknowledge that life exists outside the game.
- If something takes a long time, clearly communicate the expected duration so players can plan.

### Make the First Minute Amazing

The first minute determines whether a player ever comes back. Invest disproportionate effort into this window.

- Frontload spectacle. The most visually impressive moment should happen early, not after hours of play.
- Give instant gratification. A quick reward, a cool item, a satisfying interaction.
- Create curiosity. Show the player something they cannot yet access -- a locked door, a high-level player's equipment, a teased zone in the distance.
- Remove all friction. No mandatory account linking, no required name entry, no forced tutorials. Let the player play.

---

## Anti-Patterns

These are common design mistakes that kill Roblox games. Avoid them.

### Infinite Grind with No Variety

The problem: the player does the same action for hours with only numbers changing. No new mechanics, no new visuals, no new challenges -- just bigger numbers.

Why it fails: even players who enjoy grinding need novelty. The numbers stop feeling meaningful when the action is monotonous. Introduce new mechanics, areas, and challenges at regular intervals to keep the core loop fresh.

### Pay-to-Win

The problem: paying players have a significant competitive advantage over non-paying players in competitive contexts.

Why it fails: competitive integrity is sacred. When a player loses because their opponent spent money, not because they were better, the game feels unfair. In competitive or PvP games, monetization must be cosmetic-only or convenience-only (time savers that do not affect PvP). Even in PvE games, pay-to-win creates a sense of inequity that erodes community trust.

### Neglecting Mobile

The problem: the game is designed for PC first with mobile as an afterthought (or ignored entirely).

Why it fails: over 60% of Roblox players are on mobile. If your game is unplayable or significantly worse on mobile, you are locking out the majority of your potential audience.

- Test on mobile from day one.
- Design UI for thumb reach, not mouse precision.
- Simplify controls for touch. If a mechanic requires five simultaneous inputs, redesign it.
- Optimize performance. Mobile devices have less memory and weaker GPUs. Target 30fps on mid-range phones minimum.

### No Social Features

The problem: the game is a purely solo experience with no meaningful player interaction.

Why it fails: Roblox is a social platform. A game without social features is fighting against the platform's fundamental nature. Players discover games through friends, stay for social bonds, and leave when they feel alone.

Even primarily solo games should have: visible other players, leaderboards, chat, cosmetic expression, and at minimum the ability to invite and play alongside friends.

### Copying Without Understanding

The problem: cloning a successful game's surface-level features without understanding why those features work.

Why it fails: every successful game has an invisible design layer -- the tuning, the pacing, the emotional arc, the balancing -- that is not visible from playing. Copying Pet Simulator's egg system without understanding its drop rate curves, its dopamine pacing, or its long-tail collection design produces a hollow imitation that players see through immediately.

Study successful games deeply. Understand the principles behind the features. Then apply those principles to your unique vision instead of photocopying someone else's.

---

## Quick Reference: Design Checklist

Before launching or updating a Roblox game, verify:

- [ ] Core loop is satisfying within 10 seconds of first play
- [ ] First meaningful reward happens within 30 seconds
- [ ] A new player knows what to do without reading text
- [ ] Mobile experience is tested and functional
- [ ] At least one social feature is present (even if simple)
- [ ] Session delivers progress within 15-20 minutes
- [ ] A reason to return tomorrow exists (daily reward, streak, unfinished goal)
- [ ] Monetization is optional and does not feel required for fun
- [ ] Performance is acceptable on mid-range mobile devices
- [ ] No dead-end states where the player is stuck with no clear path forward
