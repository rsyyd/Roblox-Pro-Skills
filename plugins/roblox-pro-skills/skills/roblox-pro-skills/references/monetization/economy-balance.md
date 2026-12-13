<!-- origin: authored -->
# Economy: balance by simulation

Balance with probes over the real simulation, and lean on a handful of design rules that survived
contact with owners. The numbers live in Config; the curve is proven by a bot, not by a spreadsheet.

## Targets from the brief

R4 gives three numbers: time to the first rebirth or milestone, time to the last content, and what a
fully upgraded, max-rebirth player reaches. Put them in Config comments and print them in the probe
output so a drift is visible.

## Probe, then show a table

Build a small bot in the offline test runner. It plays the real simulation with a simple policy: perform
well, buy the cheapest useful upgrade, presto when able. Then probe:

| Probe | Prints |
|---|---|
| balance | coins, distance or score, and upgrades over the first 30 min |
| rebirth | minutes to each rebirth, the result reached, and whether coins or the skill goal bound it |
| feature | the headline stat of a special feature, e.g. peak height and seconds of airtime per rebirth |
| roster | the result gained per unlock versus the starter |

Run them after **every** economy or physics change, and show the owner a table, not adjectives. The
offline runner is in `templates/starter-kit/tools/lune/`; it needs no Studio and no published place.

Real failures these caught, or would have caught:

- A late rebirth required 9.4 trillion coins and a 53 km run. Rebalanced to 21.7 billion and 27 km,
  about 18 hours.
- After a ramp was removed, maxed players got **0 s** in the headline feature, silently.
- A world 130 km long meant players "only get to Italy". Pulled in to 55 km across 13 zones.
- Roster tiers at +1% felt like nothing. At +3% per tier plus perks, the result went up 38%, 76%, 155%,
  then 202% across tiers.
- Timing launches lowered average power and broke pacing that had assumed full power.

## Design rules

- **Rebirth and prestige** reset currency and upgrades, keep a permanent multiplier (×1.5, 2, 2.5 … ×12
  by the twelfth, then +2 each), and grant a new look or unlock. Require currency **and** a skill or
  result goal each cycle.
- **Monotonic tiers.** Add a test that every tier is at least the previous one on every stat. A tier
  worse than the one before it shipped once.
- **Spread caps.** If two of five nodes already hit a ceiling, the rest are dead weight. Every node
  should help.
- **No buyable hard caps.** An unlockable speed cap cheapens the game. Use soft curves.
- **Removing a stat** means migrating owned nodes into something useful. Never delete a purchase
  silently.
- **Off-season currencies** need a use when no event runs, or they become dead weight.
- **Rare boosts stay rare**, and small. A common ring at +22 studs/s made everything trivial; +4 and
  rarer fixed it.
- **Upgrade trees** reveal through darkness as they unlock, gate late branches behind rebirths, and
  allow a node when a neighbour is owned. Tell the owner **exactly what every upgrade does**, as a
  table.
- **Paid items give fixed amounts.** Random paid items raise the maturity rating and read as loot
  boxes. See `references/monetization/pricing-ethics.md`.

## Daily rewards

A seven-day streak on UTC, with one big day early (day two: a multiple of the last run, plus a short
coin multiplier) and a cosmetic on day seven. Show the streak in the HUD table, not as a surprise popup.

Related: `references/rigs/cost-and-data-safety.md`, `references/monetization/gamepasses-products.md`,
`templates/game-project/GAME_BRIEF.md`, `references/design/review-loop.md`.
