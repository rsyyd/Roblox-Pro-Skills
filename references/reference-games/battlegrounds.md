<!-- origin: authored -->
# RIVALS — Battlegrounds Reference

> The cleanest lesson in the genre: a shooter reads by silhouette and contrast, not by detail.
> Observed from the official still and Roblox's public game API; mechanics marked Documented; design
> judgements marked Analysis. Checked 2026-12-12.

## Identity

| Field | Value |
|---|---|
| Template | `templates/battlegrounds/` |
| Genre | Fast-paced arena FPS with round-based modes |
| Creator | Nosniy Games |
| Place | 17625359962 |
| Scale at check | ~346,000 playing; 19.7B visits |
| Camera | First person, weapon viewmodel occupying the lower right |
| Session | 5–20 minutes, rounds of roughly one to three minutes |
| Stills | `assets/examples/battlegrounds-*.jpg` (five; see `SOURCES.md`) |

## Why this game

RIVALS strips the genre to its readable core. Flat red enemies, white-grey cover, blue sky. No texture
noise competes with the target. A new player understands "red means shoot" before the first round
starts, and that is the whole onboarding.

## Core loop

1. Spawn with a loadout, no loot phase.
2. Fight across a compact arena with hard cover.
3. Die, respawn in seconds, re-enter the same fight.
4. Earn currency and cosmetics between rounds.
5. Repeat until the match score resolves.

**Analysis.** The loop is short enough that losing costs almost nothing, which is why the game can
afford to be difficult. A battle royale cannot copy this pacing; it needs looting and downtime. Copy
the readability, not the tempo.

## Map

- **Shape.** A closed box of modular walls, ramps, and crates, roughly the footprint of a small
  warehouse. Every route loops back; there are no dead ends longer than a few seconds.
- **Scale.** Sightlines mostly 40–80 studs. Long enough for a rifle, short enough that a melee push is
  possible. Cover height alternates between waist-high and full-body so crouching matters.
- **Landmarks.** Colour-coded zones and a small number of elevated platforms. In the still, the white
  wall panels and the blue sky do the wayfinding; there is almost no signage.
- **Verticality.** One or two levels, connected by ramps rather than ladders. Falling is punished by
  exposure, not by damage.
- **Boundaries.** Hard walls. No invisible walls in the play space; the arena edge is visible geometry.

## Art direction

Palette sampled from the still:

| Hex | Share | Role |
|---|---|---|
| `#e60203` | 24% | Enemy bodies — the only saturated hue |
| `#c1cbdd` | 20% | Lit wall faces |
| `#9fa5c3` | 18% | Wall shadow |
| `#4e5b84` | 17% | Deep shadow and sky gradient |
| `#e9e5e1` | 11% | Highlights, muzzle flash |

- **Materials.** Flat, low-roughness surfaces. Almost no texture; edges and value contrast carry form.
- **Lighting.** High-key, soft, one dominant sky light. Very few local lights, so enemies never fall
  into a dark pocket where the red reads as brown.
- **Proportion.** Realistic weapon models against stylised, simplified characters. The mismatch is
  deliberate: the gun sells the fantasy, the flat body keeps the target legible.
- **Density.** Low. Cover, a few crates, nothing decorative at player height.
- **Read at distance.** Red on cool grey. That is the entire visual system.

## UI

Reconstructed layout, not a pixel measurement:

| Zone | Element | Behaviour |
|---|---|---|
| Centre | Crosshair | Small, high contrast, expands with spread |
| Bottom-left | Health | Numeric + bar, turns red under a threshold |
| Bottom-right | Ammo | Magazine and reserve, large enough to read mid-fight |
| Top-centre | Round timer / score | Thin bar, team colours |
| Top-right | Kill feed | Two to three lines, fades in under a second |
| Between rounds | Loadout / shop | Full-screen panel, weapon cards, currency |

**Analysis.** Every element sits at the edge of the safe area so the centre stays clean. The HUD never
uses more than two type sizes. If a Roblox build adds a quest tracker, a backpack, and a battle-pass
button to this layout, it stops being a shooter HUD.

## UX flow

1. **First 10 seconds.** Spawn facing the fight. No cutscene, no tutorial gate.
2. **First minute.** Die once, respawn, understand the map loop.
3. **First session.** Unlock one cosmetic, learn two weapons.
4. **Return.** Daily reward and a visible next unlock.

The game never asks the player to read. Controls are the default Roblox set plus click-to-fire.

## Icons

- Weapon silhouettes, not illustrations: the outline has to read at 24 px.
- Team and rank badges are geometric; no text inside.
- Currency uses a single coin shape, reused at every size.
- Kill feed uses the same weapon silhouette as the inventory card.

## Map wayfinding and the thumbnail

The still is close to gameplay: same arena language, same red bodies, same sky. The difference is
framing. Marketing pushes the camera close to a weapon and a target; in play the camera is wider and
the arena is legible as a whole. That is an honest gap — the thumbnail promises "fast shooting", and
the game delivers it.

## Build notes

**Copy**
- One saturated enemy colour against a desaturated map.
- Cover at two heights, routes that loop.
- Round length under three minutes, respawn under five seconds.
- HUD confined to the frame edges.

**Avoid**
- Pure-white floors: they blow out under Roblox's default lighting and hide muzzle flashes.
- Decorative props at chest height; they read as cover and players will try to use them.
- A backpack or crafting system in a game whose fun is "shoot now".

## Sources

- Official experience: https://www.roblox.com/games/17625359962
- Game metadata and live counts: `https://games.roblox.com/v1/games?universeIds=6035872082` (checked 2026-12-12)
- Visual read: `assets/examples/battlegrounds-*.jpg` (five stills; see `SOURCES.md`)
