<!-- origin: authored -->
# DOORS — Horror Reference

> The genre's cleanest lesson in restraint: one warm light, one corridor, and a number on a door.
> Checked 2026-12-12.

## Identity

| Field | Value |
|---|---|
| Template | `templates/horror/` |
| Genre | Round-based horror, procedural rooms |
| Creator | LSPLASH |
| Place | 6516141723 |
| Scale at check | ~12,600 playing; 8.1B visits |
| Camera | First person, limited vertical look, no sprint strafing |
| Session | 20–40 minutes for a full run |
| Stills | `assets/examples/horror-*.jpg` (five; see `SOURCES.md`) |

## Why this game

DOORS proves that horror on Roblox does not need realistic graphics. It needs a corridor that ends in
darkness, a sound cue that tells you something is coming, and a rule you can learn by dying once. The
still is almost monochrome; the fear comes from what the light does not reach.

## Core loop

1. Enter a hotel room, find the door, open it.
2. Search side rooms for gold and items.
3. Hear an entity cue, hide or run.
4. Reach the next checkpoint; buy supplies in the shop.
5. Repeat for 100 rooms.

**Documented.** The run is room-based and procedural; items are consumed per run; gold and revives
carry between runs; the shop appears at intervals. Death sends the player back to the last checkpoint,
not to the start.

## Map

- **Shape.** A chain of hotel rooms and corridors. Each room is a module: door wall, side walls, one or
  two side rooms, a ceiling. The next door is always visible but never close.
- **Scale.** Corridor width around three avatar widths. Doors are avatar-height plus a frame. A room is
  small enough that a flashlight cone covers most of it, large enough for one hiding spot.
- **Landmarks.** The door number, the wallpaper pattern, a lamp, a painting. No minimap; the room
  number is the map.
- **Traversal.** Walk, crouch, hide under beds and in closets. No jumping over obstacles during a chase.
- **Boundaries.** Walls are hard. The only exit is forward; backtracking is allowed but rarely useful.
- **Verticality.** Almost none within a room. The hotel implies floors above and below through stairs
  and ceiling height, not through platforms.

## Art direction

| Hex | Share | Role |
|---|---|---|
| `#050505` | 29% | Unlit space |
| `#150b09` | 17% | Deep brown shadow |
| `#3b2014` | 16% | Lit wood and wallpaper |
| `#270f0a` | 11% | Mid shadow |
| `#b29073` | 9% | Flashlight hit on a surface |

- **Materials.** Wallpaper, carpet, wood, brass. Roughness high; almost nothing is glossy except the
  doorknob and the flashlight lens.
- **Lighting.** One warm source per room, usually a lamp or the flashlight. Falloff is aggressive: two
  metres from the bulb, the wall is nearly black. Fog closes the far end of the corridor.
- **Proportion.** Doors and furniture are slightly oversized, which makes the player feel small and
  shortens the apparent distance to the ceiling.
- **Density.** Medium. Enough props to hide behind, never enough to block the path.
- **Read at distance.** Light pools and door frames. The eye follows the brightest patch, which is
  exactly where the game wants the player to walk.

## UI

| Zone | Element | Behaviour |
|---|---|---|
| Bottom-centre | Item slots | Four to six slots, silhouette icons, grey when empty |
| Top-right | Gold | Small coin + number, no panel |
| Top-left | Room / checkpoint | Minimal text, fades after a few seconds |
| Centre | Interaction prompt | "Open", "Hide", "Take" — one verb, small |
| Shop | Full-screen overlay | Grid of items, price, owned state |
| Death | Short overlay | Cause, retry, revive count |

**Analysis.** The HUD is deliberately quiet: no health bar to stare at, no quest log, no currency
animation. The screen is dark, so every bright UI element is a potential distraction from the corridor.
The item slots are the only permanent UI, and they are silhouettes so they do not glow.

## UX flow

1. **First 10 seconds.** A dark room, one door, one prompt.
2. **First minute.** Open doors, find gold, hear the first cue.
3. **First death.** Learn the rule: hide or run, not fight.
4. **First checkpoint.** Shop, restock, continue.
5. **Return.** Revives and gold persist; the next run is a new layout.

**Documented.** The game teaches by consequence. There is no tutorial screen; the first entity is the
tutorial.

## Icons

- Items are white line silhouettes with one accent colour per class: light, lock, heal, revive.
- Gold is a single coin glyph, never a stack.
- The door number is typography, not an icon; it is the only large number on screen.
- Shop cards use the same silhouette as the hotbar, plus a price tag. No new icon language.

## Map wayfinding and the thumbnail

The still shows a monster in a doorway with a flashlight beam — the game's promise. In play, most
rooms are empty and the threat is off-screen. The gap is honest: the thumbnail compresses a 30-minute
run into one frame, and the game's pacing is the opposite of that frame. Do not build the thumbnail's
monster density into the map; build the silence that makes the monster land.

## Build notes

**Copy**
- One warm light per room, aggressive falloff, fog at the corridor end.
- A modular room kit with three or four variants, not a hand-built hallway.
- Item silhouettes in the hotbar; nothing else permanent on screen.
- A checkpoint every N rooms, with a shop.
- Audio cues that arrive before the threat.

**Avoid**
- Jump-scare spam. The first one works; the fifth is comedy.
- A minimap. It removes the only thing the player is doing: reading the next room.
- Bright UI panels. They destroy night vision and the mood in one frame.
- Combat. The moment the player can fight back, the genre changes.

## Sources

- Official experience: https://www.roblox.com/games/6516141723
- Game metadata and live counts: `https://games.roblox.com/v1/games?universeIds=2440500124` (checked 2026-12-12)
- Visual read: `assets/examples/horror-*.jpg` (five stills; see `SOURCES.md`)
