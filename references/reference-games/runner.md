<!-- origin: authored -->
# Sonic Speed Simulator — Runner Reference

> A runner sells one sensation: the next second will be faster than this one. Sonic Speed Simulator
> wraps that in a licensed character, loops, and a zone portal, but the design is still a track that
> never asks the player to stop.
> Checked 2026-12-12.

## Identity

| Field | Value |
|---|---|
| Template | `templates/runner/` |
| Genre | Endless / zone-based speed platformer |
| Creator | Gamefam x Sonic |
| Place | 9049840490 |
| Scale at check | ~5,000 playing; 1.55B visits |
| Camera | Third person, tight follow, high FOV, slight lag on turns |
| Session | 3–10 minutes per run; long-tail character grinding |
| Stills | `assets/examples/runner-*.jpg` (five; see `SOURCES.md`) |

## Why this game

The track is the spectacle. Rings, loops, springs, and rails are placed to be read at speed, and the
character is the only detailed object in the frame. Everything else is a coloured shape that tells the
player where to go before they arrive.

## Core loop

1. Spawn at a zone start; the path is visible ahead.
2. Run, jump, homing-attack, and ride rails; collect rings.
3. Hit a checkpoint or portal; the zone's next segment loads.
4. Finish the run; earn currency and XP.
5. Unlock a character or trail; run the next zone faster.

**Documented.** Zones are discrete, themed areas rather than one infinite strip; characters have
different stats; rings are both currency and a run resource.

## Map

- **Shape.** A ribbon, not a field. The path folds back on itself with loops, ramps, and alternate
  lanes, but it never becomes an open world. Side routes are shortcuts with a risk.
- **Scale.** Track width is roughly three character widths; a loop is large enough to read as a loop
  from a distance. Obstacles are spaced for reaction at top speed, not for walking.
- **Landmarks.** Checkered cliffs, palm trees, giant flowers, portal rings. Each zone owns a palette so
  the player knows a load happened without a loading screen.
- **Traversal.** Running, jumping, homing attack, rails, springs, boost pads. No inventory, no combat
  stance.
- **Boundaries.** Invisible walls at the track edge, softened by scenery; falling off returns the player
  to the last checkpoint quickly.
- **Verticality.** High: loops, ramps, and upper rails. The camera has to survive a 360° roll without
  flipping the player's controls.

## Art direction

| Hex | Share | Role |
|---|---|---|
| `#202ec6` | 24% | Sonic blue, shadow side |
| `#206fb6` | 18% | Blue midtone and sky reflection |
| `#081aa4` | 17% | Deep blue outline |
| `#3db581` | 16% | Green Hill grass |
| `#dcdfca` | 13% | Glove, cloud, checkered stone |
| `#0126b9` | 8% | Saturated accent |

- **Materials.** Glossy character shading against matte, low-detail terrain. The character is the only
  thing with a specular highlight.
- **Lighting.** Bright daylight, strong key, blue sky. Shadows are short and readable, so a gap never
  hides in darkness.
- **Proportion.** Realistic-ish character against a toy track. Path elements are oversized: rings the
  size of the character's torso, springs the size of a car.
- **Density.** Low on the track, medium at the edges. Nothing decorative inside the run line.
- **Read at distance.** Path colour and ring lines. A trail of rings is a better arrow than any sign.

## UI

| Zone | Element | Behaviour |
|---|---|---|
| Top-left | Rings | Count, small pop on pickup |
| Top-right | Speed / XP | Numeric, bar fills during the run |
| Bottom-left | Mission list | Two or three objectives, collapsible |
| Bottom-right | Character / trail | Quick swap between runs |
| Centre | Boost / trick prompt | Appears only when available |
| End | Results card | Time, rings, XP, next unlock |

**Analysis.** The HUD is corners-only. At speed, the centre of the screen is the game; any panel there
is a crash waiting to happen. The mission list is the retention hook, but it never blocks the view.

## UX flow

1. **First 10 seconds.** Spawn facing a straight with rings; the first input is forward.
2. **First minute.** Hit a spring, miss a rail, respawn at a checkpoint, keep running.
3. **First run.** Finish, see a character unlock bar move.
4. **Return.** A new zone, a faster route, a daily mission.

There is no fail screen worth reading. Death is a two-second interruption, then the track again.

## Icons and map markers

- Rings: a single gold ring silhouette, used for currency, pickups, and the mission icon.
- Boost: lightning bolt or chevrons; never a word.
- Character unlock: a locked portrait with a ring-cost badge.
- Zone portal: a large ring with the zone's hue, readable from across the map.
- Map: zone select is a horizontal strip of portal cards, not a top-down map. A runner has no use for
  a floor plan.
- Missions: star or checkmark, one accent colour, no progress text until hover.

## Thumbnail: promise vs delivery

The still is a **character face-off**: Sonic and Metal Sonic, nose to nose, Green Hill behind them, no
track and no UI. It sells rivalry and speed through posture and colour, not through a diagram of the
level.

This is the correct thumbnail for the genre. A runner's fantasy is *being fast*, not *knowing the
route*. The game delivers the speed, the loops, and the zones; the thumbnail delivers the attitude. The
only thing to be careful about is character licensing: a new build needs its own hero silhouette, not a
blue hedgehog.

## Build notes

**Copy**
- A ribbon track with loops and shortcuts; never an open field.
- Ring trails as wayfinding; the collectible is also the arrow.
- One palette per zone, with a portal that reads from a distance.
- Checkpoints every 20–30 seconds of run time.
- A camera that survives loops and a respawn under two seconds.

**Avoid**
- Decorative props on the run line; at speed they are indistinguishable from obstacles.
- A centre-screen mission panel or damage vignette.
- Realistic terrain detail; it turns into noise at 60 studs per second.
- A licensed character silhouette. Build your own; the shape is the brand.

## Sources

- Official experience: https://www.roblox.com/games/9049840490
- Game metadata and live counts: `https://games.roblox.com/v1/games?universeIds=3405618667` (checked 2026-12-12)
- Visual read: `assets/examples/runner-*.jpg` (five stills; see `SOURCES.md`)
