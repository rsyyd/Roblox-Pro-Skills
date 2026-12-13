<!-- origin: authored -->
# 99 Nights in the Forest — Survival Reference

> Survival horror on Roblox is a lighting problem before it is a monster problem. 99 Nights puts one
> campfire in a black frame, then lets a cartoon wolf lean into the light.
> Checked 2026-12-12.

## Identity

| Field | Value |
|---|---|
| Template | `templates/survival/` |
| Genre | Co-op survival, day/night cycle, crafting |
| Creator | Grandma's Favourite Games |
| Place | 79546208627805 |
| Scale at check | ~201,400 playing; 30.9B visits |
| Camera | Third person, close enough that the fire fills the lower frame |
| Session | 30–90 minutes; progress across days |
| Stills | `assets/examples/survival-*.jpg` (five; see `SOURCES.md`) |

## Why this game

It gets the genre's core tension from a single resource: light. The campfire is warmth, safety, and
the only thing the camera can see. Every other system — wood, food, crafting, weapons — exists to keep
that fire alive until morning.

## Core loop

1. Wake at camp; check the day counter and supplies.
2. Gather wood, stone, and food before dark.
3. Build or refuel the campfire; craft tools and weapons.
4. Survive the night: wolves and other threats push toward the light.
5. Reach morning; repair, expand, and repeat.

**Documented.** The game is built around a day/night cycle and a shrinking safe zone around the fire;
crafting and resource gathering are the daytime verbs, defence is the night verb.

## Map

- **Shape.** A forest clearing surrounded by trees, rocks, and darkness. The camp is the centre; the
  resource ring is the day's route; the tree line is the night's edge.
- **Scale.** The clearing is small enough to cross in seconds and large enough to hold a fire, beds, and
  a crafting bench. The forest beyond is a resource field, not a landmark field.
- **Landmarks.** The fire, the tent, a distinctive dead tree, a rock outcrop. At night, the fire is the
  only landmark that matters.
- **Traversal.** Walk, run, chop, mine. No vehicles. Fall damage is possible but not the main threat.
- **Boundaries.** Dense trees and fog close the map; the edge is soft and dark rather than walled.
- **Verticality.** Low. A ridge or a fallen log gives a vantage point; the game is about proximity to
  the fire, not platforming.

## Art direction

| Hex | Share | Role |
|---|---|---|
| `#090807` | 27% | Unlit forest |
| `#090909` | 23% | Night sky / void |
| `#30170f` | 20% | Warm brown fur and wood |
| `#040404` | 11% | Deep shadow |
| `#977349` | 10% | Firelit ground |
| `#140b09` | 7% | Ember shadow |

- **Materials.** Flat, cartoonish, low-poly. Fur is a solid colour, eyes are white circles, the fire is a
  simple animated mesh. Nothing aims for realism.
- **Lighting.** One warm point light at the fire, aggressive falloff, no ambient fill. The rest of the
  frame is black or near-black. The monster is lit only where it enters the fire's reach.
- **Proportion.** The wolf is taller than a standing player and its eyes are oversized; the player is a
  blocky toy. The mismatch is the scare.
- **Density.** Low around the fire, medium at the tree line. Props are silhouettes, not detail.
- **Read at distance.** Fire orange and eye white. Those are the two things visible at the edge of the
  light, which is exactly the information the player needs.

## UI

| Zone | Element | Behaviour |
|---|---|---|
| Top-centre | Day counter | Large, persistent; the run's clock |
| Bottom-left | Health / hunger / warmth | Three thin bars, no numbers |
| Bottom | Hotbar | Axe, weapon, food, torch |
| Right | Crafting | Collapsible recipe list, one ingredient row per item |
| World | Fire prompt | Add wood / light / extinguish |
| Night | Threat cue | Audio first, then a direction; no red arrow |

**Analysis.** The HUD is deliberately poor at telling the player where the threat is. The fire is the
compass. A minimap or a red enemy arrow would remove the only navigation the night has. The day counter
is the one big number because "how many nights left" is the run's entire meaning.

## UX flow

1. **First 10 seconds.** Wake beside a fire; the forest is visible, the day counter is not yet urgent.
2. **First minute.** Chop a tree, add wood, see the fire grow.
3. **First night.** Hear a wolf, move toward the light, survive until morning.
4. **First death.** Lose the run or respawn at camp; learn that the fire is the priority.
5. **Return.** A new forest layout and a longer day count.

## Icons and map markers

- Fire: a flame silhouette with a fuel ring; the same icon on the HUD and the world prompt.
- Resources: log, stone, meat, hide — side profiles, no text.
- Threat: a paw print for wolves, a claw for the larger predator; shown only after the audio cue.
- Time: sun and moon pair; the day counter is typography, not an icon.
- Map: none in the still. If a build adds one, it should show the camp and the fire radius, never the
  monsters. The unknown is the game.

## Thumbnail: promise vs delivery

The still is a staged render: a sleeping player in a bedroll, a campfire, and a cartoon wolf with huge
white eyes leaning over the scene, all against black. No UI, no HUD, no gameplay camera.

It promises **a threat at the edge of the light**, which is exactly what the game delivers at night. The
gap is density: the thumbnail has a monster in the first frame; the game spends most of its time on
wood, food, and fire management. That is an honest compression, as long as the first night actually
delivers a threat. If it does not, the thumbnail is a lie.

## Build notes

**Copy**
- One warm light source with aggressive falloff; black is a material, not an absence.
- A day counter that means something; the run should have a visible horizon.
- A fire that is both a resource and a safe zone, with a fuel UI in the world.
- Threats that are heard before they are seen, and lit only when they enter the fire's reach.
- A cartoon silhouette language; realism at this light level reads as mud.

**Avoid**
- Ambient fill light. It kills the only mechanic.
- A minimap with enemy dots; it turns survival into a tower defence.
- Jump-scare spam. The first wolf works because the frame was quiet.
- Combat that is fun in daylight; the night should be the only fight that matters.

## Sources

- Official experience: https://www.roblox.com/games/79546208627805
- Game metadata and live counts: `https://games.roblox.com/v1/games?universeIds=7326934954` (checked 2026-12-12)
- Visual read: `assets/examples/survival-*.jpg` (five stills; see `SOURCES.md`)
