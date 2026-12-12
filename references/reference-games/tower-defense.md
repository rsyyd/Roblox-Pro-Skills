<!-- origin: authored -->
# Toilet Tower Defense — Tower Defense Reference

> In tower defence, the path is the interface. Toilet Tower Defense proves it: a grey track with arrows,
> a few placement pads, and one loud unit doing all the visual work.
> Checked 2026-12-12.

## Identity

| Field | Value |
|---|---|
| Template | `templates/tower-defense/` |
| Genre | Wave-based tower defence with unit collection |
| Creator | Telanthric Development |
| Place | 13775256536 |
| Scale at check | ~79,500 playing; 6.3B visits |
| Camera | Fixed-ish third person, high enough to see the whole path |
| Session | 15–30 minutes per match |
| Stills | `assets/examples/tower-defense-*.jpg` (five; see `SOURCES.md`) |

## Why this game

The map is almost bare: a tiled path, arrows, crates, a building edge. That bareness is the point. Every
unit, projectile, and hit effect has to read against a neutral background, so the player can tell what
is firing at what without reading a combat log.

## Core loop

1. Join a lobby; pick a loadout of units.
2. Place units on pads beside the path.
3. Survive waves; earn cash per kill.
4. Upgrade units or summon a new one.
5. Beat the wave count; collect currency and a new unit.

**Documented.** Units are placed on fixed pads, upgraded with cash, and obtained through a summon
system; waves scale in health and speed.

## Map

- **Shape.** A single winding path from spawn to exit, with placement pads on both sides. The path is
  the only route; there are no alternate lanes.
- **Scale.** The path is wide enough for a crowd of enemies, the pads are one unit wide, and the whole
  board fits in one camera frame. Zoom is limited because the player needs the full route.
- **Landmarks.** Spawn portal, exit, the sharpest turn, the boss pad. Arrows on the floor do the
  wayfinding; no signs.
- **Traversal.** None for the player — you stand and place. The camera can pan, not walk.
- **Boundaries.** The board edge and the void beyond the path. Enemies that reach the exit cost lives.
- **Verticality.** Flat by design. A raised pad is a cosmetic variant, not a second floor.

## Art direction

| Hex | Share | Role |
|---|---|---|
| `#1c2248` | 23% | Deep indigo shadow |
| `#a48ec0` | 22% | Lavender unit body |
| `#b49eca` | 17% | Lit violet panel |
| `#5e3573` | 16% | Purple armour |
| `#cbb3d9` | 12% | Highlight and glow |
| `#766391` | 7% | Midtone |

- **Materials.** Chunky low-poly with a glossy finish; the unit is a toy, the map is a board.
- **Lighting.** Cool ambient with a hot magenta rim on the unit. Projectiles and eyes are emissive.
- **Proportion.** Units are oversized relative to the path, so a single tower reads as a character.
  Enemies are smaller and repeated; the boss is the exception.
- **Density.** Low on the board, high in the effects layer. Crates and buildings sit outside the path
  and never block the read.
- **Read at distance.** Silhouette plus glow. A purple unit on a grey board is visible at a glance;
  two purple units need different outlines.

## UI

| Zone | Element | Behaviour |
|---|---|---|
| Top | Wave counter | Current / total, one line |
| Top-right | Cash and gems | Two currencies, distinct icons |
| Bottom | Unit bar | Four to six cards, cost, cooldown |
| Side | Upgrade panel | Selected unit, level, damage, range |
| World | Placement pads | Highlight green/red on hover |
| End | Results | Waves cleared, rewards, next unlock |

**Analysis.** The unit bar is the real inventory. It has to show cost, cooldown, and rarity in a card
smaller than a thumbnail. The map is visible behind it at all times; a full-screen shop is a pacing
mistake in a game where the next wave is already walking.

## UX flow

1. **First 10 seconds.** The path is visible, pads are highlighted, one cheap unit is affordable.
2. **First minute.** Place a unit, watch it kill, earn cash, place another.
3. **First loss.** A leak reaches the exit; the player moves a unit to the turn.
4. **First win.** Reward screen, a new unit, a harder board.

## Icons and map markers

- Currency: coin for cash, gem for premium; never the same shape twice.
- Units: portrait plus rarity frame; the frame colour is the sorting system.
- Elements: fire, ice, lightning — one glyph each, used on both the unit card and the damage number.
- Wave: skull for a boss wave, flag for a normal one.
- Path: floor arrows, not HUD arrows. The map teaches the route without a minimap.
- Placement: a pad outline that turns green/red; no text prompt.

## Thumbnail: promise vs delivery

The still is a **low-angle hero shot** of one unit: a TV-headed violet tower with a bow tie and spiked
arms, magenta glow, grey tiled path and arrows behind it. No UI, no wave, no other units.

It promises **one unit worth collecting**, which is the game's monetisation and its fantasy: the roster
is the content. The gap is army scale — the game is about placing many units, the thumbnail is about
owning one. That is the correct gap for a collection game, but the first match must still let the
player place three units and see a wave break, or the hero shot has nothing behind it.

## Build notes

**Copy**
- One path, one camera frame, pads on both sides; the board must be readable without panning.
- A neutral board palette so unit colour and effects pop.
- Unit cards with cost, cooldown, and rarity visible at a glance.
- Floor arrows for wayfinding; no minimap.
- A boss wave with a silhouette that differs from the normal crowd.

**Avoid**
- Multiple lanes in the first board; they split the read and the player's attention.
- Decorations on the path; they look like blockers.
- A full-screen shop during a wave.
- Rarity by colour alone; add a frame shape for colour-blind players.

## Sources

- Official experience: https://www.roblox.com/games/13775256536
- Game metadata and live counts: `https://games.roblox.com/v1/games?universeIds=4778845442` (checked 2026-12-12)
- Visual read: `assets/examples/tower-defense-*.jpg` (five stills; see `SOURCES.md`)
