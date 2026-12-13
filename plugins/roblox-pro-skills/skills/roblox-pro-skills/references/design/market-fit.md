<!-- origin: authored -->
# Choosing a niche to build

What the numbers say about where a small team can launch on Roblox, and how to read them honestly. The
figures come from a measured study of about 42,000 discoverable games, with a deep measurement pass over
the top 5,000 by concurrent players. They are a snapshot, not a promise.

## Read this first

- **The sample is the visible market, not a census.** Good on what players do now, weak on revenue.
  Revenue figures are a three-case model (low, base, high), not a measurement.
- **Gap scores rank opportunity, not destiny.** They weigh demand, how concentrated the niche is, and how
  easy it is for a beginner to build. A high score still needs a taste most players never get.
- **A snapshot ages.** Check the current numbers on the Creator Hub or a live chart before committing;
  the shape of the advice survives longer than the exact counts.
- **One caveat undercuts every income estimate**: a long climb of visits pays nothing if nobody buys.
  Price per player matters as much as players.

## What the study found

- Most discovered games never take off. Roughly two thirds sit between 1 and 19 concurrent players, and
  about 7% are dead. Together they hold around 1% of players.
- Players concentrate in a few themes. The top two themes hold about 23% of concurrent players, so a
  niche that looks "crowded" can still have room, if no single game dominates it.
- The best first build for a beginner solo developer is a **difficulty-chart or tower obby**. It has
  proven demand, low concentration (the top three games hold well under a third of it), and the lowest
  build cost of the shortlist.
- Two more are worth a look: a **goal-driven sandbox builder**, and an **escape or run-from chase
  obby**. Both are proven, both are harder to make feel finished.

| Niche | Why it suits a first game | The catch |
|---|---|---|
| Difficulty chart / tower obby | Cheap to build, proven demand, no dominant giant | Long tail of short sessions; not a revenue engine |
| Goal-driven sandbox builder | Broad appeal, room for a twist | Building and placing systems are the hard part |
| Escape / run-from chase obby | High demand, simple loop | Needs a strong chase threat to feel alive |

## Finding the twist

The most useful output of the study is not "build the safest niche". It is the **spaces between**
clusters: a small set of hybrids where a known loop meets a different vehicle, pace, or theme. If a pitch
is "the same as the leader, but", find the "but" in data before building. Test three thumbnails and two
titles before building past the vertical slice.

## Marketing realism

- **Start at $0**: short-form clips, a Roblox group and a Discord, launch codes, an A/B on thumbnails.
- **Spend only after day-one retention clears its bar.** Sponsorship on a game nobody stays in buys
  visits, not players.
- Track the first sixty seconds. Every niche decision after launch should answer to that funnel.

## Replace the snapshot with today's numbers

This page is a dated snapshot. Before committing to a niche, measure it again with
`tools/market_probe.py`; the procedure, the endpoints, the formulas, and the cautions are in
`market-remeasure.md`.

## How this becomes a brief

Use the niche table to answer R1 in `references/design/intake-interview.md`, then use the genre dossiers in
`references/reference-games/` to answer "what does this niche look like?" before modelling, and the
pacing targets in `references/monetization/economy-balance.md` to make the loop winnable.

Related: `references/design/core-loops.md`, `references/design/genres-ftue.md`,
`workflows/kit-intake.md`, `references/monetization/publishing-store.md`.
