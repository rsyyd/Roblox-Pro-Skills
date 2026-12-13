<!-- origin: authored -->
# Grow a Garden — Simulator Reference

> A simulator is a number that gets bigger while the player watches. Grow a Garden makes that number
> physical: the crop is the size of a house, and the player is the size of a child standing next to it.
> Checked 2026-12-12.

## Identity

| Field | Value |
|---|---|
| Template | `templates/simulator/` |
| Genre | Farming / incremental simulator with trading |
| Creator | The Garden Game |
| Place | 126884695634066 |
| Scale at check | ~22,400 playing; 36.1B visits |
| Camera | Third person, low to the ground, wide enough to show a row of plots |
| Session | 10–30 minutes per visit; progress persists |
| Stills | `assets/examples/simulator-*.jpg` (five; see `SOURCES.md`) |

## Why this game

The loop is legible in one frame: plot, seed, crop, coin. There is no build order to memorise and no
map to learn. The visual trick is scale — a crop taller than the player turns an abstract growth timer
into something the player can stand beside and compare.

## Core loop

1. Buy a seed; plant it on a plot.
2. Wait through the growth timer; water or use gear to improve the yield.
3. Harvest; sell for coins or keep for a mutation or trade.
4. Buy more plots, better seeds, and gear.
5. Repeat with a rarer seed and a bigger number.

**Documented.** Crops grow on a timer, mutations and weather change value, pets and gear modify yield,
and trading moves items between players.

## Map

- **Shape.** A flat garden: parallel plots, a path, a shop, and a fence. The layout is a grid because
  the grid is the interface.
- **Scale.** Each plot is a few studs square, sized so a crop can overflow it. The shop is one short
  walk away; the whole garden is visible from the spawn.
- **Landmarks.** The shop stall, the seed stand, the sell counter, the biggest crop. No skyline; the
  player's own plot is the landmark.
- **Traversal.** Walk and jump. No vehicles, no climbing, no combat.
- **Boundaries.** A fence and a soft map edge. Falling is not a mechanic.
- **Verticality.** Almost none in the layout, but the crops grow upward and dominate the camera. That
  vertical growth is the spectacle.

## Art direction

| Hex | Share | Role |
|---|---|---|
| `#9a0805` | 23% | Ripe crop red |
| `#36601a` | 18% | Leaf green, shadow |
| `#dfb15c` | 15% | Straw hat, dry soil |
| `#dcead2` | 15% | Sky and cloud |
| `#36d673` | 13% | Saturated new growth |
| `#b1651d` | 13% | Wood, terracotta, path |

- **Materials.** Flat, saturated, almost no texture. A crop is a cluster of simple solids with a strong
  outline in value.
- **Lighting.** Bright midday, soft ambient, mild depth of field. The background is blurred so the
  crop reads as the subject even when it fills the frame.
- **Proportion.** Deliberately giant: a single crop is two to three times the player's height, and the
  player is a chunky toy. This is the entire visual joke.
- **Density.** Low. Rows, fence, a few trees; nothing between the plots and the camera.
- **Read at distance.** Colour and size. Ripe red against green is the harvest signal; no label needed.

## UI

| Zone | Element | Behaviour |
|---|---|---|
| Bottom | Hotbar | Seed, watering can, shovel, gear |
| Top-right | Coins | Large, animated on sale |
| Left | Inventory | Grid of seeds, crops, gear |
| Shop | Card grid | Seed, price, growth time, rarity |
| World | Plot prompt | Plant / water / harvest, one verb at a time |
| Event | Weather / mutation banner | Timed, one line, high contrast |

**Analysis.** The HUD is a shop catalogue with a game attached. Coins are the biggest number on screen
because the loop's reward is the number. Everything else — inventory, shop, gear — is one tap away and
never covers the plots. If a simulator puts a quest log and a battle pass over the garden, it has
forgotten what the player came to watch.

## UX flow

1. **First 10 seconds.** Spawn facing empty plots and a seed stand.
2. **First minute.** Plant a cheap seed, see the timer, harvest, sell.
3. **First session.** Buy a second plot, plant a rarer seed, see a bigger crop.
4. **Return.** The garden persists; a new seed or event is waiting.

The first harvest must happen inside the first minute. A simulator that gates the first crop behind a
tutorial loses the only thing it has.

## Icons and map markers

- Seeds: a packet silhouette with a colour band per rarity; the band matters more than the art.
- Coins: one coin glyph, reused for the shop, the sell prompt, and the balance.
- Gear: watering can, shovel, sprinkler — side profiles, one colour.
- Pets: a paw or egg, with a rarity ring.
- Weather: sun, rain cloud, snowflake; one icon at a time.
- Map: none. The garden is the map; a minimap would add a second grid to a game about one grid.

## Thumbnail: promise vs delivery

The still is a staged in-game render: a low camera inside a row of house-sized red crops, a farmer
centred in overalls, oversized white meme lettering behind the plants, and a blurred fence and sky. No
UI.

It promises **absurd scale**, and the game delivers it — the crop really is bigger than the player. The
gap is time: the thumbnail shows a mature garden, while a new player starts with empty plots. That gap
is the fantasy the genre sells, but the first minute must still produce a visible plant, or the promise
turns into a grind.

## Build notes

**Copy**
- A grid of plots visible from spawn, with the shop one short walk away.
- One crop silhouette that scales cleanly from seedling to giant.
- Rarity as a colour band on the seed packet, not a paragraph of stats.
- Coins as the largest number on screen; a sale should feel like a sale.
- Persistence for plots, pets, and seeds.

**Avoid**
- Realistic plant models; they lose the toy scale.
- A quest tracker or battle pass covering the garden.
- More than one currency in the first hour.
- A growth timer longer than the first session's patience. The first crop is the tutorial.

## Sources

- Official experience: https://www.roblox.com/games/126884695634066
- Game metadata and live counts: `https://games.roblox.com/v1/games?universeIds=7436755782` (checked 2026-12-12)
- Visual read: `assets/examples/simulator-*.jpg` (five stills; see `SOURCES.md`)
