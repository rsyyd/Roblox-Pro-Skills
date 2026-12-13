<!-- origin: authored -->
# Market: measure it yourself

`market-fit.md` holds a snapshot of one study. Snapshots age. This page is the recipe for replacing it
with today's numbers, so a niche decision can be made from evidence instead of memory.

Run `tools/market_probe.py`. It is the executable form of this page; read this when the probe fails or
when you need to check what it is actually measuring.

## What you are measuring

Four questions, in order:

1. **Is anyone playing this niche?** Total concurrent players across the games you found.
2. **Is one giant eating it?** Share of those players held by the top 3 and top 10 games.
3. **Is it alive?** How many found games clear 20 concurrent players, and how many have not been
   touched in 180 days.
4. **Do players care?** Favourites per visit, as a rough proxy for whether a visit turns into a
   bookmark.

Nothing here measures revenue. Roblox does not publish it, and any revenue number is a model with
assumptions attached. Say "unknown" rather than inventing one.

## The two endpoints

Both are undocumented and can change without notice. If either fails, report the failure and fall back
to the recorded snapshot in `market-fit.md`. Never fill the gap with guessed numbers.

```text
# 1. search: 40 game groups per page, follow nextPageToken
https://apis.roblox.com/search-api/omni-search
  ?searchQuery=<url-encoded query>
  &sessionId=<any stable string>
  &pageToken=<token from the previous response, empty on the first call>

# 2. details: up to 50 universe ids per call, comma separated
https://games.roblox.com/v1/games?universeIds=1,2,3
```

The search response nests games under `searchResults[].contents[]`, and only groups with
`contentGroupType == "Game"` are games. Each item carries `universeId` and `playerCount`. Deduplicate:
the same game can appear twice across pages.

The details response gives, per game: `name`, `playing`, `visits`, `favoritedCount`, `maxPlayers`,
`genre_l1`, `genre_l2`, `created`, `updated`. `playing` is the concurrent player count at the moment of
the call, which is why every measurement must be timestamped.

## Procedure

1. Pick the query a player would type, not the internal genre name: `obby`, `tycoon`, `simulator`,
   `tower defense`, `horror`. Run several; one query is one slice, not the market.
2. Check the relevance figure the probe prints: the share of returned games whose name contains the
   query. Under about 45%, the search padded the list with unrelated chart games and the numbers describe
   Roblox overall, not the niche. Reword and try again.
3. Walk pages until the token runs out or you hit your page cap. Ten pages is 400 games; the niches in
   `market-fit.md` were described with hundreds, not thousands.
4. Sleep about half a second between pages. Hammering an undocumented endpoint is how it gets closed.
5. Fetch details in batches of 50.
6. Compute:

```text
total_ccu       = sum(playing)
top3_share      = sum(3 largest playing) / total_ccu
top10_share     = sum(10 largest playing) / total_ccu
median_ccu      = median(playing)
active          = count(playing >= 20)
dead            = count(playing < 20 and updated older than 180 days)
zombie          = the rest
favourite_rate  = favoritedCount / visits      (guard against visits == 0)
```

6. Write the report with the query, the page count, the timestamp, and the total measured. A share with
   no denominator is not a measurement.

## Reading the result

| Shape | Reading |
|---|---|
| High total CCU, low top-3 share | Room to enter, and enough players to matter. |
| High total CCU, high top-3 share | One giant owns it. Enter only with a real twist. |
| Low total CCU | Proven demand is absent. A good game here is a portfolio piece, not a launch. |
| Most games dead | The niche is a fad that already passed. |
| Healthy CCU, very low favourites | Players visit and forget. Retention is the problem to solve first. |

Two cautions. A niche can look concentrated only because you searched one narrow phrase; widen the
query before concluding. And a snapshot at one hour of one day is not a trend: measure twice, a week
apart, before quoting a direction.

## What not to do

- Do not write crawled numbers into the skill as if they were stable facts. Numbers go in a report with
  a timestamp, or nowhere.
- Do not trust a search that padded its answer. Measured here: `obby` and `tycoon` come back 68-90%
  name-matched, while a nonsense query still returns 40 games, 1.8 million concurrent players, and a
  tidy concentration figure. Check the relevance line first; under about 45% the list is the chart, not
  the niche.
- Do not compare a fresh crawl against the snapshot in `market-fit.md` as if the difference were growth.
  Different sample, different day, different answer.
- Do not use the search endpoint to build a database of games. It is a spot measurement, and treating it
  as a crawl target is how the endpoint gets rate-limited for everyone.

Related: `references/design/market-fit.md`, `references/design/intake-interview.md`,
`tools/market_probe.py`, `references/design/review-loop.md`.
