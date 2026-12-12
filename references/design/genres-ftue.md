<!-- origin: legacy-lessons -->
# Game Design: Genres Ftue

> Genre selection and first-time-user experience design.
> Verify against current docs before relying on details.

> **Currency note:** this file came in from the older lesson library and has not been re-verified against the 2026 API. Treat engine facts as leads to confirm in the Creator docs; the patterns and failure modes are the durable part.

## Genre Theory

Each genre succeeds on Roblox for specific psychological reasons. Understanding these helps you design within a genre or innovate by combining elements.

### Simulators

**Pattern:** Collect -> Upgrade -> Unlock Zones -> Prestige

**Why it works:** Simulators tap into the "numbers going up" dopamine loop. The core satisfaction is watching your power, wealth, or collection grow visibly. Pet Simulator, Bee Swarm Simulator, and Mining Simulator all follow this template.

**Key design elements:**
- Exponential scaling -- each zone should feel like a massive jump in both challenge and reward. Going from earning 100/click to 10,000/click is inherently exciting.
- Visual power fantasy -- the player's character, pets, or tools should visibly reflect their progress. A new player and a veteran should look completely different.
- Prestige/rebirth -- when players hit the ceiling, let them reset for permanent multipliers. This turns one game into many playthroughs, each faster and more powerful than the last.
- Egg/gacha systems -- randomized rewards with visible rarity tiers. The "will I get the legendary?" moment is the emotional peak of the genre.
- AFK mechanics -- let players earn passively (at reduced rates) so they feel progress even when not actively playing. This respects time while encouraging return visits to collect accumulated rewards.

**Pitfall:** Simulators that are purely numbers with no variety become stale. Add mini-games, social events, and collection goals to break up the grind.

### Tycoons

**Pattern:** Build -> Earn -> Expand -> Automate

**Why it works:** Tycoons satisfy the empire-building fantasy. Players start with nothing and construct something visible and impressive. The satisfaction comes from spatial growth and increasing automation.

**Key design elements:**
- Visible construction -- the player's tycoon should physically grow as they invest. Walking through your own factory/restaurant/theme park is deeply satisfying.
- Automation tiers -- early game is manual. Mid game introduces helpers/machines. Late game is a self-running empire the player optimizes rather than operates.
- Customization -- let players choose layouts, colors, and decorations. Two maxed-out tycoons should look different based on player preference.
- Competition -- side-by-side tycoons where players can see each other's progress. Rivalry drives engagement.
- Income display -- always show the player how much they are earning per second/minute. Watching that number climb is the core reward.

**Pitfall:** Tycoons that are purely linear (step on pad, wall drops, step on next pad) feel dated. Modern tycoons need choice, strategy, and social elements.

### Obbys

**Pattern:** Attempt -> Fail -> Learn -> Succeed

**Why it works:** Obbys tap into skill mastery motivation. The satisfaction comes from overcoming a challenge through practiced skill, not time or spending. Each checkpoint conquered is a genuine achievement.

**Key design elements:**
- Checkpoint generosity -- frequent checkpoints reduce frustration without reducing challenge. The enemy is the obstacle, not lost progress.
- Difficulty curve -- start trivially easy, ramp gradually, spike occasionally for "boss" sections, then ease back. A sawtooth pattern with an upward trend.
- Visual variety -- change environments, mechanics, and aesthetics every 10-15 stages. Same difficulty in a new context feels fresh.
- Speedrun support -- timers, leaderboards, and ghost replays for competitive players. This extends the life of content enormously.
- Skip options -- selling stage skips for Robux is acceptable as long as the game does not artificially inflate difficulty to force purchases.

**Pitfall:** Obbys with unfair difficulty (invisible kill blocks, misleading visuals, pixel-perfect jumps without warning) feel cheap, not challenging. Difficulty should come from skill demands, not deception.

### RPGs

**Pattern:** Quest -> Fight -> Loot -> Level Up -> Explore

**Why it works:** RPGs combine narrative motivation with mechanical progression. Players grow attached to their character, invested in the story, and motivated by both what comes next and what gear drops.

**Key design elements:**
- Character identity -- classes, customization, and build variety. Players should feel that their character is unique.
- Loot anticipation -- randomized drops with visible rarity. The moment before opening a chest is more exciting than the contents.
- World design -- interconnected zones that reward exploration. Hidden areas, secret bosses, and lore fragments for dedicated players.
- Party systems -- encourage group play for dungeons and bosses. Social bonds form through shared challenges.
- Quest variety -- mix fetch quests, combat challenges, puzzles, and story quests. Repetitive quest types drain motivation.

**Pitfall:** RPGs on Roblox fail when they try to be too complex. Streamline systems, make combat feel responsive on mobile, and front-load exciting content. A 20-minute tutorial kills a Roblox RPG.

### Horror

**Pattern:** Explore -> Tension Build -> Scare -> Survive

**Why it works:** Horror games on Roblox benefit enormously from the social layer. Playing with friends transforms fear into fun. Screaming together, daring each other to go first, and laughing at jump scares creates memorable shared experiences.

**Key design elements:**
- Atmosphere first -- lighting, sound design, and environmental storytelling matter more than monster AI. A dark hallway with distant footsteps is scarier than a visible monster.
- Pacing -- horror needs rhythm. Tension must build and release. Constant scares become numbing; constant calm becomes boring. Alternate between dread and relief.
- Procedural elements -- randomized entity spawns, room layouts, or event sequences keep the game scary on repeat plays. Predictable horror is not scary.
- Social screaming -- design moments where one player's reaction triggers others'. The player who opens the door, the player who looks behind them, the player who gets separated from the group.
- Replayability through mystery -- hidden lore, multiple endings, secret rooms, and community-driven discovery (ARGs, hidden codes) extend horror games far beyond their content length.

**Pitfall:** Relying solely on jump scares. Effective horror uses dread (something bad is coming), tension (it could happen any moment), and relief (the scare passes) as a cycle. Jump scares are punctuation, not the entire sentence.

### Battle Royale

**Pattern:** Drop -> Loot -> Fight -> Survive

**Why it works:** Battle royale combines competitive tension with high stakes. Each match tells a story, and the shrinking play area forces escalating confrontation. The "one more game" pull is strong because each match is different.

**Key design elements:**
- Fast matches -- Roblox BR games should run 8-15 minutes, not 25. Session length matters.
- Skill expression -- movement mechanics, aim, building, or ability usage that separates good players from great ones.
- Loot variance -- different loadouts create different play experiences each match. The randomness is a feature, not a bug.
- Spectating -- let eliminated players watch friends. This keeps the social group engaged even when individuals are out.
- Cosmetic progression -- battle passes, ranked rewards, and win trackers give long-term goals beyond individual matches.

**Pitfall:** Matchmaking is critical and hard on Roblox. New players getting destroyed by veterans kills retention. Consider skill-based lobbies, bot backfill for low-skill matches, or protected beginner brackets.

---

## First-Time User Experience (FTUE)

The FTUE is the most important 60 seconds of your game's existence. Most players who leave in the first minute never return. Every second of the FTUE must be intentional.

### The First 30 Seconds

The player should understand what this game is and experience the core loop within 30 seconds of joining.

- **Immediate context** -- the player should know where they are and what they are supposed to do without reading anything. Visual language (arrows, glowing objects, NPC gestures) over text.
- **First action within 5 seconds** -- do not make the player wait through loading screens, cutscenes, or UI pop-ups before they can do something. Let them move, click, or interact immediately.
- **First reward within 15 seconds** -- the player should earn something (coins, an item, XP) almost instantly. This establishes the reward loop and sets expectations.
- **First "wow" moment within 30 seconds** -- a visual spectacle, a surprising interaction, or a satisfying feedback moment that makes the player think "this is cool."

### Minimal Tutorial

- **Learn by doing** -- do not explain mechanics with text walls. Put the player in a situation where the only option is the correct action. A room with one door teaches "walk through doors" better than a tooltip.
- **Contextual hints** -- show control hints when relevant, not all at once. Show "tap to attack" when an enemy appears, not during a menu screen.
- **Fail safely** -- early challenges should be impossible to fail, or failure should have no cost. Let players experiment without anxiety.

### Progressive Disclosure

Do not show the player everything at once. A screen full of UI, currencies, shops, and systems is overwhelming and causes immediate exit.

- **Wave 1 (0-5 minutes):** Core loop only. One currency, one action, one goal.
- **Wave 2 (5-15 minutes):** Introduce the first upgrade path and a secondary mechanic.
- **Wave 3 (15-30 minutes):** Open up social features, the shop, and secondary currencies.
- **Wave 4 (30+ minutes):** Reveal advanced systems, guilds, trading, prestige.

### Clear First Objective

The player should always know what to do next. A quest tracker, arrow, or highlighted objective prevents the "now what?" moment that kills engagement.

- Make the first objective trivially easy ("collect 10 coins").
- Make the second objective slightly harder but still obvious ("buy your first pet").
- Make the third objective introduce a new mechanic ("explore the second zone").

### Immediate Reward

The first reward should feel disproportionately generous. Give the player a taste of what the game feels like when you are invested.

- A free starter pet/item that is visually exciting (not the boring gray default).
- A burst of currency that lets them immediately make a meaningful purchase.
- An early achievement/badge that validates their decision to try the game.

---
