<!-- origin: authored -->
# Tower of Hell — Obby Reference

> A vertical course with one rule: the floor is the enemy. Tower of Hell is the genre's clearest
> demonstration that colour and checkpoint rhythm do more for readability than any amount of detail.
> Checked 2026-12-12.

## Identity

| Field | Value |
|---|---|
| Template | `templates/obby/` |
| Genre | Vertical obby, section-based, race to the top |
| Creator | YXceptional Studios |
| Place | 1962086868 |
| Scale at check | ~10,700 playing; 29.6B visits |
| Camera | Third person, player-controlled zoom, wide enough to see the next platform |
| Session | 5–15 minutes per tower |
| Stills | `assets/examples/obby-*.jpg` (five; see `SOURCES.md`) |

## Why this game

Every section answers the same question — *can I land there?* — and nothing else is allowed to compete
with that answer. The tower changes colour, shape, and hazard every few platforms, but the read stays
constant: safe surface, deadly gap, next checkpoint. That is the whole design.

## Core loop

1. Spawn at the base of a randomly assembled tower.
2. Clear a section, touch the checkpoint.
3. Die, respawn at the last checkpoint, retry the jump.
4. Reach the top before the timer or the other players.
5. Earn coins, buy skips or cosmetics, run again.

**Documented.** Towers are assembled from a pool of sections rather than hand-built end to end, so the
same tower is not the same run twice. Coins, skips, and mutators change the run's rules.

## Map

- **Shape.** A vertical stack of self-contained sections, each a platform island with a gap, a hazard,
  or a climb. There are no side routes; the only axis is up.
- **Scale.** Each section is roughly 30–60 studs across and 10–20 studs tall. A jump is tuned to the
  default character's run speed, so the player never needs a custom movement system.
- **Landmarks.** Colour. Each section owns one hue, which makes "where am I" a glance instead of a
  memory test. The checkpoint is the only object that repeats between sections.
- **Traversal.** Run and jump, occasionally climb or ride a moving part. No vehicles, no tools, no
  combat.
- **Boundaries.** Falling off is the primary failure. Some sections have walls, most do not; the void
  is the boundary.
- **Verticality.** Total, by definition. The camera has to handle looking up and down without losing the
  platform under the player's feet.

## Art direction

| Hex | Share | Role |
|---|---|---|
| `#8d9399` | 22% | Mid-grey structure |
| `#5c6167` | 20% | Shadowed faces |
| `#4b3e40` | 17% | Warm dark accents |
| `#adb3b9` | 15% | Lit platform tops |
| `#dcdfe3` | 10% | Highlights and portal glow |

- **Materials.** Flat plastic, no textures. Every surface is a value, not a pattern.
- **Lighting.** Even and neutral, with a bright portal or sky at the top. The still is nearly monochrome;
  in play the sections supply the colour.
- **Proportion.** Chunky platforms, oversized banners, a doorway tall enough to read from the base. The
  scale is theatrical, not realistic.
- **Density.** Near zero. Nothing sits on the jump line that is not a platform, a hazard, or a
  checkpoint.
- **Read at distance.** Bright top surface against dark side face. If a player cannot tell which face is
  walkable at 40 studs, the section is broken.

## UI

| Zone | Element | Behaviour |
|---|---|---|
| Top-left | Timer | Counts up per run; turns urgent near the end |
| Top-centre | Section / height | Small progress read, not a full map |
| Top-right | Coins | Persistent, small |
| Bottom | Skip button | One tap, priced; intentionally a little too prominent |
| Side | Mutator card | Names the rule change for this run |
| End | Winner banner | Name, time, crown |

**Analysis.** The HUD is thin because the player's eyes are on their feet. The one aggressive element is
the skip button, which is the monetisation thesis of the genre: frustration has a price. A build that
wants a kinder reputation should move it off the fail path.

## UX flow

1. **First 10 seconds.** Spawn facing the first jump; the tower is visible above.
2. **First minute.** Fall once, respawn at the checkpoint, learn that retry is cheap.
3. **First tower.** Reach a personal best height, earn coins.
4. **Return.** A new tower layout and a cosmetic goal.

There is no tutorial because the first platform is the tutorial. The spawn must point at it.

## Icons and map markers

- **No map.** The tower is the map; a minimap would spoil the only thing the player is reading.
- Section progress: a thin vertical bar or a number, not a diagram.
- Checkpoint: a flag or ring, the same silhouette in every section.
- Skip: fast-forward chevrons, high contrast, deliberately louder than the timer.
- Winner: crown, name, time. No confetti iconography in the HUD.
- Coins: one coin shape at every size; never a text label alone.

## Thumbnail: promise vs delivery

The still is **not gameplay**. It is a staged white corridor with red banners, a blinding portal, and the
line "Do whatever it takes to reach the top." The camera is low and centred; the composition is a
symmetric tunnel, not a platforming view. Its job is to sell ascent and drama in one frame.

That is an honest gap. The game is a colourful, chaotic stack of jumps; the thumbnail is a quiet,
cathedral-like approach. Both say "go up". A builder should copy the **promise** (a clear destination
and a reason to climb) and not the **layout** (a corridor). If your thumbnail shows a specific tower
section, that section had better be in the game.

## Build notes

**Copy**
- One hue per section, with the checkpoint as the only repeated object.
- A checkpoint cadence that makes a death cost seconds, not minutes.
- Kill parts in a colour that never appears on a walkable surface.
- A camera that keeps the next landing visible while looking down.
- Randomised assembly from tested sections, not random geometry.

**Avoid**
- Decorations on the jump line; they read as platforms and kill trust.
- Difficulty spikes caused by a section that was never tested at default jump height.
- A minimap, a quest log, or a shop panel that covers the tower.
- Invisible kill parts. Every failure must be legible in hindsight.

## Sources

- Official experience: https://www.roblox.com/games/1962086868
- Game metadata and live counts: `https://games.roblox.com/v1/games?universeIds=703124385` (checked 2026-12-12)
- Visual read: `assets/examples/obby-*.jpg` (five stills; see `SOURCES.md`)
