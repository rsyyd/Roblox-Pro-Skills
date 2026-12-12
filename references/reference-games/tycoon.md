<!-- origin: authored -->
# Restaurant Tycoon 3 — Tycoon Reference

> A tycoon sells ownership. The first frame should show a place the player wants to own, and the first
> minute should hand them an empty lot with the same footprint.
> Checked 2026-12-12.

## Identity

| Field | Value |
|---|---|
| Template | `templates/tycoon/` |
| Genre | Restaurant management tycoon |
| Creator | Ultraw |
| Place | 119048529960596 |
| Scale at check | ~6,400 playing; 402.7M visits |
| Camera | Third person, low and wide, building framed like a diorama |
| Session | 20–60 minutes; progress persists |
| Stills | `assets/examples/tycoon-*.jpg` (five; see `SOURCES.md`) |

## Why this game

The loop is a floor plan. Build the room, place the tables, hire the staff, set the menu, and watch
customers fill the seats. Every upgrade is visible from the camera, so the player never has to open a
spreadsheet to see progress.

## Core loop

1. Buy or claim a plot; start with an empty building.
2. Build the dining room and kitchen; place tables, decor, and equipment.
3. Hire staff and set the menu and prices.
4. Open; customers arrive, eat, pay, and rate.
5. Reinvest in expansion, better food, and more seats.

**Documented.** The game is a management tycoon: construction, staff, menu, and rating feed a repeatable
service loop; progress persists between sessions.

## Map

- **Shape.** A plot with a building footprint, a frontage, and an outdoor seating area, set in a low
  suburban block. Expansion happens outward from the same footprint.
- **Scale.** The building is one room deep and a few tables wide, sized so the camera can hold the whole
  façade. The street is wide enough for a delivery van and a queue.
- **Landmarks.** The sign, the door, the terrace, the lamp posts. The sign is the player's name and
  rating; it is the only text the game needs in the world.
- **Traversal.** Walk, place, rotate. No vehicles in the build loop.
- **Boundaries.** The plot fence and the street. The buildable area is explicit, so the player never
  guesses where a wall can go.
- **Verticality.** Low. A second floor is an expansion, not a traversal mechanic.

## Art direction

| Hex | Share | Role |
|---|---|---|
| `#342e1d` | 26% | Hedge and roof shadow |
| `#5c5635` | 22% | Foliage midtone |
| `#ac8b60` | 16% | Brick and warm path |
| `#84b1c3` | 12% | Dusk sky |
| `#c8d7d6` | 11% | Window light and sign |
| `#758058` | 10% | Grass and hedge light |

- **Materials.** Stylised low-poly with a few high-value details: brick courses, roof shingles, warm
  window glass. Nothing photoreal; everything readable.
- **Lighting.** Dusk: cool sky, warm interior spill, lamp posts as practicals. The building glows like a
  dollhouse, which is the ownership fantasy.
- **Proportion.** Slightly oversized doors and signs, toy-like trees. The building is a model the player
  can imagine picking up.
- **Density.** Medium outside, high inside. The terrace is staged with tables and a cart; the frame is
  full but not cluttered.
- **Read at distance.** Warm windows against a cool sky, plus the sign. That is the "open for business"
  read.

## UI

| Zone | Element | Behaviour |
|---|---|---|
| Top-left | Cash | Persistent, animated on sale |
| Top-centre | Rating | Stars plus a number; the review is the score |
| Bottom | Build bar | Wall, floor, table, decor, kitchen |
| Side | Staff / menu | Tabs, cards, hire and price controls |
| World | Customer bubbles | Mood and order icons over heads |
| Objectives | Checklist | Three short goals, collapsible |

**Analysis.** The rating is the game's real health bar. Putting it at the top centre, next to the cash,
tells the player what the business is actually about. The build bar stays at the bottom where a
controller can reach it; the world stays visible because the player is always decorating.

## UX flow

1. **First 10 seconds.** An empty lot with a build grid and a starter budget.
2. **First minute.** Place a table, a counter, and a sign; open the door.
3. **First service.** A customer arrives, orders, pays, leaves a rating.
4. **First upgrade.** Add a seat or a menu item; the room visibly fills.
5. **Return.** The restaurant persists; a new expansion or menu tier is available.

## Icons and map markers

- Cash: a coin or banknote glyph; one shape, reused.
- Rating: a star, filled/half/empty; never a thumbs-up.
- Build: wall, floor, table, plant — isometric silhouettes, consistent stroke.
- Staff: a person glyph with a role badge (chef, waiter, cleaner).
- Menu: a fork-and-knife glyph; the menu itself is a card list, not an icon grid.
- Map: none. The plot is the map; expansion is visible from the same camera.

## Thumbnail: promise vs delivery

The still is close to gameplay: a finished "French Bistro" cottage at dusk, warm windows, a terrace, a
sign reading **2.2 stars**, hedges and trees framing the shot. No UI. The 2.2-star sign is the best
detail in the set: it promises a restaurant with a story, not a perfect showroom.

The gap is state. The thumbnail shows a mature, decorated business; the game starts with an empty lot.
That is the tycoon contract — *this is what you are building toward* — but it only works if the first
ten minutes produce a visible change: a table, a sign, a customer. A thumbnail of a finished restaurant
with no build loop behind it is false advertising.

## Build notes

**Copy**
- A diorama camera that holds the whole façade; the building is the character.
- Warm interior light against a cool exterior; "open" should be readable from the street.
- A rating at the top centre, next to the cash; it is the real score.
- An explicit build grid and a visible plot boundary.
- A sign the player can name and rate; ownership needs a label.

**Avoid**
- A realistic architectural style; it loses the toy scale and the camera read.
- A menu-first UI that covers the dining room while customers are being served.
- Expansion that moves the camera too far to see the original room.
- A five-star thumbnail when the game's own sign says 2.2; the joke is the honesty.

## Sources

- Official experience: https://www.roblox.com/games/119048529960596
- Game metadata and live counts: `https://games.roblox.com/v1/games?universeIds=7094518649` (checked 2026-12-12)
- Visual read: `assets/examples/tycoon-*.jpg` (five stills; see `SOURCES.md`)
