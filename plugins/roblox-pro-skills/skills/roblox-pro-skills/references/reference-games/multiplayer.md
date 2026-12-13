<!-- origin: authored -->
# BedWars — Multiplayer Arena Reference

> Four teams, four beds, one generator economy. BedWars is the reference for "readable team state":
> a player should know who is alive, who is rich, and which bed is still standing without opening a menu.
> Checked 2026-12-12.

## Identity

| Field | Value |
|---|---|
| Template | `templates/multiplayer/` |
| Genre | Team PvP, base defence, round-based |
| Creator | listed as `[ Content Deleted 5774246 ]` on the public API |
| Place | 6872265039 |
| Scale at check | ~34,000 playing; 11.9B visits |
| Camera | Third person, Roblox default, lock-on not required |
| Session | 15–30 minutes per match |
| Stills | `assets/examples/multiplayer-*.jpg` (five; see `SOURCES.md`) |

## Why this game

The whole mode fits in one sentence: protect your bed, destroy theirs. Every system — generators,
shop, bridges, kits — exists to make that sentence more interesting without making it harder to
understand. That is the standard for a multiplayer template.

## Core loop

1. Spawn on a team island with a bed and a generator.
2. Collect iron and gold from the generator.
3. Buy blocks, weapons, armour, and tools from the shopkeeper.
4. Bridge to another island, break their bed, eliminate the team.
5. Last bed standing wins.

**Documented.** Resources are iron, gold, diamonds, and emeralds, generated at different rates and
locations. Beds are the respawn anchor: break the bed and the team can no longer respawn. Shops are
NPC-anchored, not a menu button.

## Map

- **Shape.** A ring of team islands around a centre island, connected by player-built bridges. Each
  island is a small plateau with a bed platform, a generator, and a shop.
- **Scale.** An island is roughly 60–80 studs across; the gap between islands is a 20–40 stud bridge.
  That distance is the risk dial: long enough to be exposed, short enough to attempt.
- **Landmarks.** Team colour on the bed, the banner, and the island trim. The centre island is the
  tallest structure and the only shared objective.
- **Traversal.** Running, jumping, and bridging with placed blocks. No vehicles, no teleport.
- **Boundaries.** Void below. Falling is the main non-combat death.
- **Verticality.** Two levels per island: the bed platform and the generator platform. Bridging adds a
  third, temporary level above the void.

## Art direction

| Hex | Share | Role |
|---|---|---|
| `#723838` | 20% | Team red / roof |
| `#9a795a` | 19% | Wood and path |
| `#8da58a` | 16% | Grass and foliage |
| `#d8ab7b` | 15% | Sand and lit stone |
| `#bdd9f0` | 14% | Sky |

- **Materials.** Chunky, blocky, low texture. Wood grain and stone are readable at a glance.
- **Lighting.** Bright daylight, soft shadows. Team colour is the only strong hue; everything else is
  earth-toned so the bed and the banner pop.
- **Proportion.** Blocks are the unit of measure; a player is roughly three blocks tall. Buildings are
  built from the same grid the player builds with, so the map teaches the build system.
- **Density.** Medium-low. Enough cover to fight around, not enough to hide a whole team.
- **Read at distance.** Team colour patches and the bed. A player on the centre island can see which
  islands still have beds.

## UI

| Zone | Element | Behaviour |
|---|---|---|
| Bottom | Hotbar | Blocks, sword, pickaxe, bow; number keys |
| Top | Team bed status | One icon per team, crossed out when the bed dies |
| Right | Resource counters | Iron, gold, diamond, emerald with distinct icons |
| Centre | Crosshair / hit marker | Small, colour-coded on hit |
| Shop | NPC dialog panel | Category tabs, item cards, price in resource icons |
| Scoreboard | Tab overlay | Kills, beds, final kills per team |

**Analysis.** The team bed row is the best idea in the HUD: it turns the win condition into a permanent,
glanceable status. Resource counters use shape, not just colour, so colour-blind players can still
distinguish iron from gold. The shop is attached to an NPC in the world, which keeps the player's eyes
on the map between purchases.

## UX flow

1. **First 10 seconds.** Spawn beside a bed and a generator; the generator gives iron without input.
2. **First minute.** Buy blocks and a sword; the shop is one interaction away.
3. **First fight.** Learn that the bed, not the player, is the target.
4. **First loss.** The bed breaks; the team stops respawning; the match ends quickly.
5. **Return.** Kits and cosmetics change the opening, not the rules.

## Icons

- Resources: iron ingot, gold ingot, diamond, emerald — four silhouettes, four hues, never text-only.
- Weapons: sword, pickaxe, bow, potion — side profiles, consistent stroke weight.
- Bed: a simple bed silhouette, used for the win condition and the team status row.
- Team: colour plus banner shape; no team names in the HUD.

## Map wayfinding and the thumbnail

The still shows a close fight on a green island with a bed — accurate to play. The gap is scale: the
real map is a ring of islands separated by void, and most of the match is spent bridging, not duelling.
The thumbnail sells the fight; the game is a economy and a bridge. Build both, and make the bridge
interesting.

## Build notes

**Copy**
- One sentence win condition, repeated in the HUD as a status row.
- Resource icons that differ by shape, not only colour.
- Team colour applied to bed, banner, and trim — three confirmations of the same fact.
- Shop as a world NPC, not a permanent menu.
- Void as the main hazard; it is cheap, readable, and fair.

**Avoid**
- A shop button in the corner. It pulls players out of the map and flattens the risk of crossing.
- More than four resources. The economy stops being readable at five.
- Symmetric islands with no centre objective; the match becomes four separate duels.

## Sources

- Official experience: https://www.roblox.com/games/6872265039
- Game metadata and live counts: `https://games.roblox.com/v1/games?universeIds=2619619496` (checked 2026-12-12)
- Visual read: `assets/examples/multiplayer-*.jpg` (five stills; see `SOURCES.md`)
