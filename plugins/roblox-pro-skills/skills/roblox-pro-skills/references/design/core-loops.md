<!-- origin: legacy-lessons -->
# Game Design: Core Loops

> Core loop design and retention mechanics for the Roblox platform.
> Verify against current docs before relying on details.

> **Currency note:** this file came in from the older lesson library and has not been re-verified against the 2026 API. Treat engine facts as leads to confirm in the Creator docs; the patterns and failure modes are the durable part.

## Overview

Game design on Roblox differs fundamentally from traditional game development. The platform is social-first, mobile-dominant, and session-driven. Players discover games through friends, algorithmic recommendations, and the home page -- not storefronts. Retention is king: a game that retains players climbs the algorithm, which brings more players, which funds development. Every design decision should be evaluated through the lens of "does this make a player want to come back tomorrow?"

Key platform realities that shape design:

- **Young demographic skewing older** -- the audience ranges from 8 to 25+, with the fastest-growing segment being 17-24. Design for accessibility but do not condescend.
- **Mobile dominance** -- over 60% of sessions happen on mobile. Touch controls, screen real estate, and performance constraints are first-class design considerations, not afterthoughts.
- **Short sessions, high frequency** -- average session length is 20-30 minutes. Design loops that deliver satisfaction within that window while leaving hooks for return.
- **Social discovery** -- players join games because friends are playing. Every system should have a social surface: something to show off, share, or do together.
- **Free-to-play economy** -- revenue comes from Robux purchases. Monetization must feel fair or players leave and review-bomb. Design generosity first, then offer acceleration.

---

## Core Loop Design

Every successful Roblox game has three interlocking loops operating at different time scales.

### Primary Action Loop (moment-to-moment, 5-30 seconds)

This is what the player does constantly. It must feel good on its own, independent of progression.

- **Pet Simulator 99:** Tap/click to break objects, collect coins, open eggs. The screen fills with numbers, particles, and pet animations. The loop is: hit thing -> stuff flies out -> collect stuff -> hit bigger thing.
- **Blox Fruits:** Find enemy -> combo attack -> defeat -> collect XP/drops -> find next enemy. Combat feels impactful with visual feedback and skill expression.
- **Doors:** Enter room -> scan for threats -> solve puzzle/avoid entity -> proceed. Tension builds with each door opened.
- **Brookhaven:** Choose role -> enter space -> interact with props/players -> create narrative. The loop is emergent and player-driven.

Design principles for the primary loop:
- It must feel satisfying with zero progression context. Clicking things in Pet Sim feels good before you understand anything about pets or upgrades.
- Visual and audio feedback is non-negotiable. Every action needs a response: particles, screen shake, sound effects, number popups.
- The loop cadence should be fast. If more than 5 seconds pass without the player doing something meaningful, something is wrong.

### Progression Engine (session-scale, 10-30 minutes)

This is how the player grows within a single session. It answers "what am I working toward right now?"

- **Currencies and upgrades** -- earn gold to buy better tools that earn gold faster. The classic incremental loop.
- **Zone unlocking** -- reach a threshold to access a new area with new visuals, enemies, and rewards. Provides concrete milestones.
- **Equipment/pet tiers** -- acquire increasingly rare and powerful items. Each tier feels meaningfully different.
- **Skill trees/ability unlocks** -- choose how to specialize. Gives players agency in their growth path.

The progression engine must deliver a meaningful milestone within a single session. If a player plays for 20 minutes and feels like they made no progress, they will not return.

### Meta-Progression (cross-session, days to months)

This is what persists and accumulates over a player's lifetime with the game. It is the primary retention driver.

- **Account-level unlocks** -- titles, badges, profile cosmetics that signal veteran status.
- **Collection completion** -- filling out a bestiary, pet index, or achievement log. Progress toward 100% is deeply motivating.
- **Prestige/rebirth systems** -- reset progress for permanent multipliers or exclusive rewards. Extends the game's lifespan by making the journey itself repeatable with new context.
- **Social investment** -- guild rank, trade history, friend connections. The more social capital a player builds, the harder it is to leave.
- **Seasonal exclusives** -- items that were only available during a specific event. They become status symbols and conversation starters.

### How the Loops Interconnect

The primary loop feeds the progression engine (actions generate resources for upgrades). The progression engine feeds meta-progression (session milestones contribute to long-term goals). Meta-progression enhances the primary loop (permanent bonuses make moment-to-moment play feel better). This creates a flywheel: each layer makes the others more engaging.

```text
Primary Loop (seconds)
    |
    v  [generates resources]
Progression Engine (minutes)
    |
    v  [contributes to long-term goals]
Meta-Progression (days/weeks)
    |
    v  [permanent bonuses enhance...]
Primary Loop (feels better) --> cycle repeats
```

---

## Retention Mechanics

Retention is the single most important metric on Roblox. The algorithm rewards games that bring players back, creating a virtuous cycle of visibility and growth. Day-1 retention (D1) above 30% is good. D7 above 15% is strong. D30 above 5% is exceptional.

### Daily Login Rewards

Structure escalating value over consecutive days to punish breaks without being cruel.

- **Days 1-3:** Small but useful resources (coins, basic items). Low commitment to start the habit.
- **Days 4-6:** Moderately valuable rewards (rare materials, mid-tier eggs/crates). The streak starts feeling worth protecting.
- **Day 7:** A significant reward (exclusive pet, large currency bundle, cosmetic). This is the anchor that keeps players coming back through the mundane early days.
- **Days 8-14:** Reset the cycle but with higher base values. Optionally add a Day 14 mega-reward.
- **Day 30:** A truly exclusive reward (unique title, legendary item). This becomes a flex and social proof.

Design rules:
- Never reset the streak to zero on a single missed day. Use a "streak freeze" mechanic or simply pause progress. Punishing players for having a life breeds resentment, not loyalty.
- Show the full reward calendar so players can see what they are working toward.
- Make the login reward collection feel ceremonial: a special UI, animation, and sound.

### Limited-Time Events

Seasonal and time-limited content creates urgency and gives lapsed players a reason to return.

- **Seasonal events** (Halloween, Winter, Summer) -- themed areas, exclusive collectibles, limited-time game modes. Plan these months in advance.
- **Collaboration events** -- partner with other Roblox games or IP for crossover content. Drives cross-pollination of player bases.
- **Weekend events** -- double XP, boosted drop rates, special challenges. Low development cost, high engagement impact.

Ethical FOMO guidelines:
- Time-limited cosmetics are fine. Time-limited power is not. Players who miss an event should not be permanently weaker.
- Bring back popular event items occasionally (maybe recolored) so players do not feel punished for discovering the game late.
- Communicate event schedules clearly. Surprise events feel exciting; surprise endings feel unfair.

### Social Features That Drive Return Visits

- **Guilds/clans/groups** -- players feel obligation to their social unit. Guild goals, guild leaderboards, and guild-exclusive content make the game feel like a shared commitment.
- **Friends list integration** -- show when friends are playing. "Join friend" is one of the most powerful retention hooks on Roblox.
- **Trading** -- when players invest time building a trade portfolio, they have sunk cost keeping them in the ecosystem. Trading also creates social bonds and community identity.
- **Gifting** -- let players send items to friends. Generosity loops create reciprocal engagement.

### Collection Completion

The "gotta catch 'em all" instinct is one of the most powerful motivators in game design.

- **Visible collection progress** -- show X/Y collected with clear categories. A 73% complete collection nags at a player's brain.
- **Rarity tiers** -- common, uncommon, rare, epic, legendary, mythical. Each tier up should feel meaningfully harder to obtain but not impossible.
- **Collection bonuses** -- completing a set grants a bonus (stat boost, cosmetic, title). This incentivizes collecting the "boring" items too.
- **Index/bestiary/album UI** -- make the collection browsable, sortable, and shareable. Silhouettes for undiscovered items create curiosity.

### Streak Systems

Beyond daily logins, streaks can be applied to many mechanics:

- **Play streaks** -- consecutive days with at least N minutes played.
- **Win streaks** -- consecutive victories in competitive modes.
- **Quest streaks** -- completing daily quests without missing a day.
- **Streak multipliers** -- each consecutive day increases rewards (1x, 1.2x, 1.5x, 2x, 3x). The accelerating value makes breaking the streak feel increasingly costly.

---
