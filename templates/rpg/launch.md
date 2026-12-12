<!-- origin: legacy-lessons -->
# RPG: Launch

> RPG progression, monetization, performance, and launch checks.
> Verify against current docs before relying on details.

## Progression Design

### XP Curve

| Level | XP to Next | Cumulative XP |
|---|---|---|
| 1 | 100 | 0 |
| 2 | 150 | 100 |
| 3 | 225 | 250 |
| 5 | 506 | 862 |
| 10 | 3,844 | 8,488 |
| 15 | 29,193 | 66,430 |
| 20 | 221,689 | 509,607 |
| 25 | 1,683,670 | 3,876,894 |

**Formula:** `XP_needed = floor(100 * 1.5 ^ (level - 1))`

This exponential curve keeps early levels fast (minutes) and late levels rewarding (hours). Tune the base (100) and growth factor (1.5) to adjust pacing.

### Stat Scaling Per Level

- **Base growth (automatic):** +10 MaxHP, +5 MaxMP per level
- **Stat points (player choice):** 3 points per level into STR, DEF, SPD, MaxHP, or MaxMP
- **Soft caps:** Consider diminishing returns above 100 in any single stat to encourage diversification

### Gear Tiers

| Tier | Color | Stat Multiplier | Drop Source |
|---|---|---|---|
| **Common** | White | 1.0x | All enemies |
| **Uncommon** | Green | 1.3x | Level 5+ enemies |
| **Rare** | Blue | 1.7x | Level 15+ enemies, quest rewards |
| **Epic** | Purple | 2.2x | Bosses, rare drops |
| **Legendary** | Gold | 3.0x | World bosses, raid clears |

**Stat ranges per tier (example sword at level 10):**
- Common: STR +3-5
- Uncommon: STR +5-8
- Rare: STR +8-12, bonus effect (e.g., +2% crit)
- Epic: STR +12-18, bonus effect, socket slot
- Legendary: STR +18-25, unique passive ability, 2 socket slots

### Skill Trees

- Each class (Warrior, Mage, Ranger) has its own skill tree
- Earn 1 skill point per 2 levels
- Skills have prerequisite skills (tree structure)
- Active skills (abilities with cooldowns) and passive skills (stat bonuses, procs)
- Respec available for gold cost (increases each time)

---

## Monetization Strategy

| Product | Type | Price Range | Impact |
|---|---|---|---|
| **2x XP Boost** | GamePass | 299-499 Robux | Doubles XP gain permanently. Does not affect stat points or gear drops. |
| **Exclusive Class** | GamePass | 499-799 Robux | Unique class (e.g., Shadow Knight) with its own skill tree. Balanced to be different, not stronger. |
| **Exclusive Weapon** | GamePass | 199-399 Robux | Cosmetically unique weapon with stats equivalent to an Uncommon-tier drop of the player's level. |
| **Expanded Inventory** | GamePass | 149-299 Robux | Double inventory slots (e.g., 20 → 40). Quality-of-life, not power. |
| **Cosmetic Bundles** | Developer Product | 99-299 Robux | Skins, particle effects, name colors. No gameplay impact. |
| **Premium Quest Line** | GamePass | 399-599 Robux | Exclusive story content with unique cosmetic rewards. XP/gold rewards match free quests. |
| **Pet Companion** | GamePass | 299-499 Robux | Auto-loot, small XP bonus (+5%), cosmetic variety. |

**Guidelines:**
- Never gate core progression behind purchases
- XP boosts are the highest-converting RPG monetization product
- Cosmetics have the best long-term revenue and lowest churn impact
- Avoid "pay to win" perception: premium gear should never exceed what free players can earn

---

## Performance Considerations

### NPC Count Management
- **Despawn distant NPCs:** If a player is more than 200 studs from an NPC's spawn zone, despawn the NPC model. Re-spawn when a player enters range.
- **NPC pool limit:** Cap active NPC count per zone (e.g., 30 max). Use a spawn queue when at capacity.
- **Stagger AI ticks:** Do not update all NPC AI on every frame. Rotate through subsets (e.g., update 10 NPCs per Heartbeat).

### LOD for NPCs
- **Close (< 50 studs):** Full model, animations, name tag
- **Medium (50-150 studs):** Simplified mesh, no accessories, name tag
- **Far (150-200 studs):** Billboard sprite or no visual, AI still ticks at reduced rate
- **Beyond 200 studs:** Despawned entirely

### Zone Streaming
- Enable `Workspace.StreamingEnabled = true`
- Set `StreamingTargetRadius` to match zone sizes (256-512 studs)
- Use `StreamingMinRadius` to keep the immediate area loaded (64 studs)
- Place zone barriers as non-streamed persistent parts
- Preload assets for adjacent zones when player approaches a zone gate

### General Tips
- Use `CollectionService` tags for batch operations on NPCs and collectibles
- Pool frequently created/destroyed objects (damage numbers, loot pickups)
- Limit particle emitters on mobile: reduce `Rate` and `Lifetime` per platform
- Profile with MicroProfiler regularly; target < 16ms server Heartbeat

---

## Launch Checklist

### Balance Testing
- [ ] XP curve feels right: levels 1-5 in first 20 minutes, noticeable slowdown by level 10
- [ ] No stat allocation that trivializes content (e.g., all-DEF making player invincible)
- [ ] Gear drops feel rewarding but not game-breaking
- [ ] Boss difficulty scales with expected level and gear tier
- [ ] Economy sinks: gold spent on respecs, potions, repairs balances quest gold income

### Quest Flow Verification
- [ ] Every quest can be accepted, progressed, and completed without soft-locks
- [ ] Prerequisite chains work correctly (quest B unavailable until quest A is turned in)
- [ ] Quest objective counters increment correctly for kill, collect, and talk types
- [ ] Quest rewards (XP, gold, items) are granted exactly once on turn-in
- [ ] Quest tracker UI updates in real-time as objectives progress

### NPC Pathfinding Check
- [ ] NPCs do not get stuck on terrain geometry
- [ ] NPCs return to spawn point after losing a target
- [ ] NPCs heal to full HP when returning to spawn
- [ ] NPC aggro range does not pull through walls or floors
- [ ] NPCs respawn correctly after death (correct position, full HP, proper delay)

### Security Audit
- [ ] All stat mutations are server-authoritative (no client → server stat writes)
- [ ] Quest completion validated server-side (client cannot claim false objective progress)
- [ ] Zone entry level checks are server-side (client cannot bypass level gates)
- [ ] RemoteEvent payloads validated for type and range on every handler
- [ ] Rate limiting on stat allocation, quest accept, and zone entry remotes

### Data Persistence
- [ ] Player stats save on leave and load on join (use ProfileService/ProfileStore)
- [ ] Quest progress persists across sessions
- [ ] Inventory and gear persist across sessions
- [ ] Graceful handling of DataStore failures (retry with backoff, warn player)

### Performance Validation
- [ ] Server Heartbeat stays under 16ms with 20+ players
- [ ] NPC count per zone stays within budget
- [ ] StreamingEnabled tested on low-end mobile devices
- [ ] No memory leaks from NPC spawn/despawn cycles (check with MicroProfiler)

### Player Experience
- [ ] Tutorial quest teaches core mechanics (move, attack, quest accept, level up)
- [ ] Clear UI indicators for: quest givers, level-gated zones, objectives
- [ ] Death and respawn flow is smooth (no disorientation)
- [ ] Loading screens or zone transitions feel polished
