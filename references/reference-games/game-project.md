<!-- origin: authored -->
# Brookhaven — Game Project Reference

> The most-played social sandbox on the platform, and the best argument that a wide, quiet map beats a
> dense, loud one when the players are the content. Checked 2026-12-12.

## Identity

| Field | Value |
|---|---|
| Template | `templates/game-project/` |
| Genre | Social roleplay sandbox |
| Creator | Brookhaven by Voldex |
| Place | 4924922222 |
| Scale at check | ~495,000 playing; 90.3B visits |
| Camera | Third person, default Roblox shoulder offset, free zoom |
| Session | 10–60 minutes, no win condition |
| Stills | `assets/examples/game-project-*.jpg` (five; see `SOURCES.md`) |

## Why this game

Every other game in this folder tries to hold attention with a loop. Brookhaven holds it with a place
to stand. That is the reference value for `game-project`: the map is the product, and the technical
job is to keep it cheap enough to run with 50 players who are all doing something different.

## Core loop

1. Join, pick or spawn at a house.
2. Choose a role: homeowner, driver, worker, visitor.
3. Use the phone to teleport, buy, or start a job.
4. Interact with other players; the game supplies props, not goals.
5. Leave and return with the same house and cash.

**Analysis.** There is no fail state, which means the map has to carry all the pacing. Nothing is
allowed to be more than a short walk from something to do, and nothing is allowed to be so interesting
that it pulls a crowd away from the players.

## Map

- **Shape.** A suburban grid: parallel streets, detached houses with driveways, a commercial strip, and
  civic buildings (school, hospital, police, shops) placed as destinations rather than a district.
- **Scale.** Roads are wide enough for two vehicles; blocks are short. The still shows a single street
  with a motorcycle, a house, and a shop front — three destinations in one frame.
- **Landmarks.** Colour and silhouette, not signage: a pitched roof, a palm, a marked crossing.
- **Traversal.** Walking, cars, bicycles, and phone teleport. Teleport is the accessibility valve; the
  map does not have to be small, only readable.
- **Boundaries.** Invisible walls at the map edge, softened by terrain. No fall damage in the town.
- **Density.** Low. Large lawns, empty sidewalks, few parked cars. Empty space is where players invent
  scenes.

## Art direction

| Hex | Share | Role |
|---|---|---|
| `#9898a9` | 31% | Road and pavement |
| `#d8d8d8` | 22% | House walls, overcast sky |
| `#6b4c5d` | 17% | Roofs and shaded façades |
| `#c3c5ca` | 15% | Secondary walls |
| `#cbdaec` | 1% | Sky and water accents |

- **Materials.** Smooth plastic, low texture. Roof and wall are different values, not different detail.
- **Lighting.** Neutral, soft midday. No strong coloured lights, so player avatars and vehicle paint are
  the most saturated things on screen.
- **Proportion.** Doors and ceilings are close to Roblox avatar scale; houses are slightly large so a
  group can stand inside without clipping.
- **Density.** Sparse by design. The still's street is almost empty; the interest is the player.
- **Read at distance.** House silhouettes and street direction. No map icon is needed to know where the
  road goes.

## UI

| Zone | Element | Behaviour |
|---|---|---|
| Bottom | Hotbar | Phone, inventory, carried tools |
| Phone | Full-screen app grid | Teleport, jobs, vehicles, settings |
| Top-right | Cash | Small, always visible |
| World | Prompt bubbles | "Sit", "Drive", "Enter" — diegetic and local |
| Menus | Rounded white cards | Blue accent, one action per card |

**Analysis.** Brookhaven hides almost all systems inside the phone. That keeps the screen clean and
teaches one interaction: open the phone. A combat game cannot copy the emptiness, but it can copy the
discipline of one entry point for secondary systems.

## UX flow

1. **First 10 seconds.** Spawn on a pavement, see a house and a road.
2. **First minute.** Open the phone, teleport somewhere, sit on furniture.
3. **First session.** Pick a job, earn cash, buy a vehicle.
4. **Return.** The house and cash persist; there is no daily quest.

The tutorial is the world. Nothing is gated behind a pop-up.

## Icons

- Phone apps use flat, single-colour glyphs: house, car, briefcase, shopping bag.
- World prompts are small white pills with a verb, not an icon.
- Cash uses a simple banknote glyph, never a number-only label.
- Vehicle and job icons are silhouettes in a rounded square, consistent with the phone grid.

## Map wayfinding and the thumbnail

The still is a staged version of the real street: same houses, same road, but the motorcycle and the
logo sit where a player would be. In play the street is wider and emptier, and the phone does most of
the navigation. The thumbnail promises "a town to live in"; the game delivers it, minus the traffic.

## Build notes

**Copy**
- A street grid with short blocks and three destinations visible from spawn.
- Low prop density, neutral lighting, saturated player avatars.
- One menu entry point (phone-style) instead of five HUD buttons.
- Persistence for the one thing players own.

**Avoid**
- Filling the map with interactables; it turns a social space into a chore list.
- Dark or highly saturated ambient light; it fights every avatar and vehicle colour.
- A quest tracker. This genre's retention comes from other players, not from checklists.

## Sources

- Official experience: https://www.roblox.com/games/4924922222
- Game metadata and live counts: `https://games.roblox.com/v1/games?universeIds=1686885941` (checked 2026-12-12)
- Visual read: `assets/examples/game-project-*.jpg` (five stills; see `SOURCES.md`)
