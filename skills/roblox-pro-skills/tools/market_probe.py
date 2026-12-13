#!/usr/bin/env python3
"""Measure a Roblox niche from live data: concurrent players, concentration, liveness.

    python3 tools/market_probe.py --query "obby" --pages 10
    python3 tools/market_probe.py --query "simulator" --pages 20 --out /tmp/sim.json

What it does
  1. Walks the Explore search for a query, following `pageToken` until it runs dry or --pages is hit,
     and keeps every unique universeId.
  2. Fetches game details in batches of 50 (name, playing, visits, favourites, genre, created, updated).
  3. Prints the numbers that matter for a niche decision: CCU per sub-genre, top-3 share, liveness
     tiers, and the favourite-to-visit ratio.

Read references/design/market-remeasure.md before trusting the output.

The endpoints are not documented by Roblox and can change without notice. If one breaks, this prints
the failure and exits non-zero. Report that plainly; never substitute guessed numbers.

Standard library only. No writes outside --out.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter

SEARCH = "https://apis.roblox.com/search-api/omni-search?searchQuery={q}&sessionId={s}&pageToken={t}"
DETAILS = "https://games.roblox.com/v1/games?universeIds={ids}"
UA = {"User-Agent": "Mozilla/5.0 (market_probe)"}
BATCH = 50
ACTIVE_CCU = 20          # Roblox's own "active" bar used by the niche study
DEAD_DAYS = 180


def get(url: str) -> dict:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def crawl(query: str, pages: int, pause: float) -> list[int]:
    ids: list[int] = []
    token = ""
    session = "market_probe"
    for page in range(pages):
        try:
            data = get(SEARCH.format(q=urllib.parse.quote(query), s=session, t=urllib.parse.quote(token)))
        except (urllib.error.URLError, json.JSONDecodeError) as exc:
            print(f"search failed on page {page}: {exc}", file=sys.stderr)
            break
        before = len(ids)
        for group in data.get("searchResults", []):
            if group.get("contentGroupType") != "Game":
                continue
            for item in group.get("contents", []):
                uid = item.get("universeId")
                if isinstance(uid, int):
                    ids.append(uid)
        ids = list(dict.fromkeys(ids))
        token = data.get("nextPageToken") or ""
        print(f"page {page + 1}: +{len(ids) - before} new, {len(ids)} unique", file=sys.stderr)
        if not token or len(ids) == before:
            break
        time.sleep(pause)
    return ids


def details(ids: list[int]) -> list[dict]:
    out: list[dict] = []
    for i in range(0, len(ids), BATCH):
        batch = ids[i:i + BATCH]
        try:
            data = get(DETAILS.format(ids=",".join(map(str, batch))))
        except (urllib.error.URLError, json.JSONDecodeError) as exc:
            print(f"details failed for batch at {i}: {exc}", file=sys.stderr)
            continue
        out.extend(data.get("data", []))
        time.sleep(0.4)
    return out


def days_since(iso: str) -> float | None:
    from datetime import datetime, timezone

    try:
        stamp = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        return None
    return (datetime.now(timezone.utc) - stamp).total_seconds() / 86400


def relevance(query: str, games: list[dict]) -> float:
    """Share of returned games whose name actually contains the query.

    Roblox search pads a thin or nonsense query with unrelated top games, so a probe that trusts the
    result set will happily describe the whole chart instead of the niche. Measured: "oby" and
    "tycoon" land 68-90% name hits, a nonsense query lands 0%.
    """
    words = [w for w in query.lower().replace("-", " ").split() if len(w) > 2]
    if not words or not games:
        return 0.0
    hits = sum(1 for g in games if any(w in (g.get("name") or "").lower() for w in words))
    return hits / len(games)


def report(query: str, games: list[dict]) -> dict:
    ccu = sorted((g.get("playing") or 0 for g in games), reverse=True)
    total = sum(ccu)
    by_theme: Counter[str] = Counter()
    ccu_by_theme: Counter[str] = Counter()
    tier = Counter()
    for g in games:
        theme = f"{g.get('genre_l1') or 'unknown'} / {g.get('genre_l2') or 'unknown'}"
        by_theme[theme] += 1
        ccu_by_theme[theme] += g.get("playing") or 0
        age = days_since(g.get("updated") or "")
        if (g.get("playing") or 0) >= ACTIVE_CCU:
            tier["active"] += 1
        elif age is not None and age > DEAD_DAYS:
            tier["dead"] += 1
        else:
            tier["zombie"] += 1

    def ratio(g: dict) -> float:
        visits = g.get("visits") or 0
        return (g.get("favoritedCount") or 0) / visits if visits else 0.0

    favs = sorted((ratio(g) for g in games if (g.get("visits") or 0) > 0), reverse=True)
    median_fav = favs[len(favs) // 2] if favs else 0.0

    return {
        "query": query,
        "relevance": round(relevance(query, games), 3),
        "measured_games": len(games),
        "total_ccu": total,
        "top3_share": round(sum(ccu[:3]) / total, 3) if total else None,
        "top10_share": round(sum(ccu[:10]) / total, 3) if total else None,
        "median_ccu": ccu[len(ccu) // 2] if ccu else 0,
        "tiers": dict(tier),
        "median_favourite_rate": round(median_fav, 5),
        "themes_by_ccu": [
            {"theme": t, "games": n, "ccu": c}
            for t, n, c in ((t, by_theme[t], ccu_by_theme[t]) for t in ccu_by_theme)
        ][:12],
        "top_games": [
            {"name": g.get("name"), "ccu": g.get("playing"), "visits": g.get("visits")}
            for g in sorted(games, key=lambda g: g.get("playing") or 0, reverse=True)[:10]
        ],
    }


def print_report(r: dict) -> None:
    pct = lambda v: "-" if v is None else f"{v * 100:.1f}%"
    print(f"query: {r['query']}")
    print(f"games measured: {r['measured_games']}  total CCU: {r['total_ccu']:,}  median CCU: {r['median_ccu']:,}")
    print(f"relevance: {pct(r['relevance'])} of returned games name the query")
    if r["relevance"] < 0.45:
        print("  WARNING: the search padded this list with unrelated games. Narrow or reword the query "
              "before you use these numbers.")
    print(f"concentration: top 3 hold {pct(r['top3_share'])}, top 10 hold {pct(r['top10_share'])}")
    print(f"liveness: {r['tiers']}  (active = {ACTIVE_CCU}+ CCU; dead = quiet {DEAD_DAYS} days)")
    print(f"median favourite rate: {pct(r['median_favourite_rate'])} of visits")
    print("\nby theme (CCU):")
    for row in r["themes_by_ccu"]:
        print(f"  {row['ccu']:>10,}  {row['games']:>3} games  {row['theme']}")
    print("\ntop games:")
    for g in r["top_games"]:
        print(f"  {g['ccu'] or 0:>10,}  {(g['name'] or '')[:56]}")
    print("\nA low top-3 share with real CCU is room to enter. A high share means one giant owns the niche.")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--query", required=True, help="what players would type, e.g. obby, tycoon, simulator")
    ap.add_argument("--pages", type=int, default=10, help="search pages to walk, 40 games each (default 10)")
    ap.add_argument("--pause", type=float, default=0.5, help="seconds between search pages (default 0.5)")
    ap.add_argument("--out", help="also write the JSON report here (outside the skill folder)")
    args = ap.parse_args()

    ids = crawl(args.query, max(1, args.pages), max(0.0, args.pause))
    if not ids:
        print("no games found; the search endpoint changed or returned nothing. Report that, do not guess.",
              file=sys.stderr)
        return 1
    games = details(ids)
    if not games:
        print("no game details returned; the details endpoint changed. Report that, do not guess.",
              file=sys.stderr)
        return 1
    result = report(args.query, games)
    print_report(result)
    if args.out:
        from pathlib import Path

        Path(args.out).write_text(json.dumps(result, indent=1), encoding="utf-8")
        print(f"\nwrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
