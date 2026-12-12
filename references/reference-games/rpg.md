<!-- origin: authored -->
# Blox Fruits + Fisch — RPG References

> Two answers to the same brief. Blox Fruits says an RPG is a power fantasy painted in ember and gold.
> Fisch says it is a quiet afternoon with a rod and an impossible fish. Both are correct, and a new RPG
> has to pick one before it models anything.

## Identity

| Field | Value |
|---|---|
| Template | `templates/rpg/` |
| Genre | Progression RPG: combat (Blox Fruits) and cozy skilling (Fisch) |
| Creators | Gamer Robot Inc; Fisching |
| Places | 2753915549; 16732694052 |
| Scale at check | Blox Fruits ~332,700 playing, 66.0B visits; Fisch ~111,800 playing, 5.2B visits |
| Camera | Third person, free zoom; Blox Fruits pulls in for skills, Fisch stays wide |
| Session | 30–120 minutes; both are long-horizon games |
| Stills | `assets/examples/rpg-*.jpg` (five; see `SOURCES.md`) |

## Why these two

An RPG template usually collapses into "big map plus numbers". These games show the two viable shapes:

- **Blox Fruits** — vertical power. Islands are level gates, fruits are builds, bosses are milestones.
  The art is loud because the fantasy is loud.
- **Fisch** — horizontal calm. The map is a place to stand, the rod is the progression, and the biggest
  reward is a fish that does not exist in reality.

Pick one shape. A game that tries to be both ends up with a combat UI on a fishing trip.

## Core loop — Blox Fruits

1. Spawn on a starter island, take a quest from an NPC.
2. Grind enemies to the island's level band.
3. Unlock a fruit, sword, gun, or fighting style; respec the build.
4. Sail to the next island; fight the boss; repeat.
5. At the sea gate, move to the next sea and start a higher band.

**Documented.** Progression is level-gated by island and sea; fruits are the headline power system;
quests are NPC-issued and repeatable.

## Core loop — Fisch

1. Pick a spot, equip a rod and bait.
2. Cast; play the reel minigame; land the fish.
3. Appraise and sell; record it in the bestiary.
4. Buy a better rod or bait; chase a rarer catch.
5. Repeat in different weather, time, and location.

**Documented.** Fishing is a timing minigame, not a dice roll; rods, bait, weather, and location change
the catch table; fish have weight and rarity.

## Map

### Blox Fruits

- **Shape.** An archipelago per sea. Each island is a self-contained biome with a town, a training
  ground, and a boss arena; the ocean between them is traversal, not empty space.
- **Scale.** Islands are large enough to hold a quest hub and a fight, small enough that the next
  objective is visible from the dock. Sightlines alternate between jungle (short) and coast (long).
- **Landmarks.** Silhouette first: a giant tree, a volcano, a castle, a skull rock. Players navigate by
  skyline, not by coordinates.
- **Traversal.** Walk, climb, swim, sail. Boats are the sea's pacing device: the trip is the downtime
  between fights.
- **Boundaries.** Ocean and cliffs. Falling in water is a setback, not a death, in most zones.
- **Verticality.** Moderate. Towns are flat; boss arenas use cliffs and platforms.

### Fisch

- **Shape.** A handful of small islands and docks on open water, connected by boat. The shoreline is the
  main stage; the water is the play space.
- **Scale.** A dock is a few dozen studs; the horizon does the rest. Long views are the point.
- **Landmarks.** Palm, rock arch, lighthouse, wreck. Colour is soft enough that a silhouette carries.
- **Traversal.** Walk, swim, boat. No fall damage, no combat.
- **Boundaries.** The water plane and the map edge, both soft.
- **Verticality.** Low. A cliff to cast from is a vantage point, not a platforming challenge.

## Art direction

### Blox Fruits (key art)

| Hex | Share | Role |
|---|---|---|
| `#101818` | 22% | Night sky and deep shadow |
| `#2b2a29` | 22% | Silhouette mass |
| `#796046` | 17% | Skin, stone, warm midtone |
| `#a2915a` | 15% | Gold armour and rim light |
| `#d3cc79` | 12% | Bright rim, ember highlights |
| `#653625` | 9% | Fire and cloth shadow |

- **Materials.** Cel-shaded characters with dark outlines against a painted key-art background. In game
  the environment is simpler than the art; the VFX carry the fidelity.
- **Lighting.** High contrast, strong rim light, warm effects against cool night. Every skill is a light
  source.
- **Proportion.** Heroic: oversized weapons, a dragon the size of a building, a character who reads at
  thumbnail scale.
- **Density.** Medium in towns, low in combat arenas. Effects fill the frame, not props.
- **Read at distance.** Colour-coded elements and huge silhouettes. A fire skill is orange, ice is cyan,
  and the player never has to read a tooltip mid-fight.

### Fisch (render)

| Hex | Share | Role |
|---|---|---|
| `#e6ede5` | 25% | Sky and cloud |
| `#485557` | 22% | Rock and whale shadow |
| `#8dd5e3` | 21% | Water and sky reflection |
| `#4b968a` | 13% | Deep water and foliage |
| `#929eac` | 11% | Stone midtone |
| `#e0e2b5` | 6% | Sand and sunlit edge |

- **Materials.** Flat low-poly with soft gradients. Rock is faceted, foliage is chunky, water is a
  shader with a readable horizon.
- **Lighting.** Bright midday, soft shadows, mild depth of field. Nothing is scary; nothing is muddy.
- **Proportion.** Deliberately wrong: the fish is whale-sized, the rod bends like a whip, the avatar is
  a blocky toy. The exaggeration is the joke and the promise.
- **Density.** Low. A palm, a dock, a rock, and a lot of air.
- **Read at distance.** Big shapes against sky and water; no texture needed.

## UI

### Blox Fruits

| Zone | Element | Behaviour |
|---|---|---|
| Bottom-centre | Skill bar | Four fruit skills + weapon, cooldown sweeps |
| Bottom-left | Health / energy | Two bars, thin, always visible |
| Top-left | Level + XP | Numeric, with a thin progress bar |
| Top-right | Beli / fragments | Two currencies, distinct icons |
| Side | Quest tracker | One active quest, distance and objective |
| Menu | Map | Island pins by sea, level band on hover |
| Menu | Inventory | Fruit and item grid, rarity borders |

### Fisch

| Zone | Element | Behaviour |
|---|---|---|
| Bottom | Rod / bait | Two slots, durability and count |
| Centre | Cast meter | Power arc, then a reel tension bar |
| On catch | Fish card | Name, weight, rarity, best-ever comparison |
| Side | Bestiary | Grid of silhouettes; undiscovered stays dark |
| Top-right | Coins | Small, no animation |
| Menu | Map | Docks and islands, no combat markers |

**Analysis.** Blox Fruits uses the edges of the screen for state and keeps the centre for effects. Fisch
does the opposite: the centre is a single minigame, and almost everything else is hidden until needed.
Both keep one primary verb on screen at all times — *fight* or *fish*.

## UX flow

### Blox Fruits

1. **First 10 seconds.** Spawn in a town, an NPC with a quest marker is visible.
2. **First minute.** Kill three enemies, fill the XP bar, see the next island's level band.
3. **First session.** Buy a fruit or a sword; the build changes visibly.
4. **Return.** Daily rewards, a boss timer, a new sea at the level gate.

### Fisch

1. **First 10 seconds.** A dock, a rod, water.
2. **First minute.** Cast, miss the timing, cast again, land a common fish.
3. **First session.** Sell the catch, buy bait, see a rarer silhouette in the bestiary.
4. **Return.** Weather and time rotate the catch table; the next rod is a clear goal.

## Icons and map markers

- **Blox Fruits:** fruit swirl, sword, fist, gun — one silhouette per build. Rarity frames do the
  sorting: common, uncommon, rare, legendary, mythical. The map uses island pins with a level band, a
  skull for a boss island, and an anchor for the current sea. Currency: a coin for Beli, a shard for
  fragments.
- **Fisch:** fish silhouettes by family, not by individual species; rod and bait as side profiles; a
  sun/moon pair for time; a raindrop for weather. The map uses dock pins and a boat marker, no skulls.
- **Shared rule:** an icon must survive at 24 px and in one colour. If it needs a label to be understood,
  it is an illustration, not an icon.

## Thumbnail: promise vs delivery

**Blox Fruits** is painted key art: a hero, a dragon, a pagoda, a moon, and the logo. No gameplay, no UI.
It promises *scale and power*, and the game delivers both — slowly, through grinding. The still is
honest about the fantasy and silent about the time cost.

**Fisch** is a 3D render: a blocky angler leaning against a rod, a whale-sized catch breaking the
surface, a palm, a bright sky. It promises *a big catch* and delivers a timing minigame. The scale is a
lie in the character's favour, which is the correct kind of lie for a fishing game.

Neither thumbnail shows the map. For an RPG, that is the right call: sell the verb, not the floor plan.

## Build notes

**Copy**
- Choose vertical power or horizontal calm; do not mix the HUDs.
- One silhouette per build/role, one rarity frame language, one currency icon per currency.
- Level bands tied to places, so the map teaches progression.
- A bestiary or codex that shows the next unknown, not just the owned list.
- Exaggerated reward scale: the catch or the hit should be bigger than the character.

**Avoid**
- A minimap that turns exploration into a checklist.
- More than two currencies on screen at once.
- Combat UI in a skilling game, or a fishing minigame in a combat game.
- A thumbnail that shows a max-level build the player cannot reach in the first hour.

## Sources

- Blox Fruits: https://www.roblox.com/games/2753915549
- Fisch: https://www.roblox.com/games/16732694052
- Metadata and live counts: `https://games.roblox.com/v1/games?universeIds=994732206,5750914919` (checked 2026-12-12)
- Visual read: `assets/examples/rpg-*.jpg` (five stills; see `SOURCES.md`)
