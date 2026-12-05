"""12/5 daily studies - what the box rows and the game dicts hold (builds the day's caches).
python results/studies/daily_1205/probe.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
import st  # noqa: E402

for lg in ("nba", "ncaab", "nhl"):
    rows = lib.box_rows(lg)
    gids = sorted(rows)
    print(lg, "boxed games", len(gids), gids[0], gids[-1])
    g = rows[gids[-1]]
    t = next(iter(g))
    for r in g[t][:3]:
        print("   ", {k: r[k] for k in ("pid", "player", "pos", "group", "starter")}, r["st"])
    seas = {}
    full = {x["id"]: x for x in st.full(lg)}
    for gid in gids:
        if gid in full:
            seas[full[gid]["season"]] = seas.get(full[gid]["season"], 0) + 1
    print("    by season", seas)
for lg in ("nba", "nhl", "ncaab", "nfl", "ncaaf"):
    f = st.priced(lg)
    print(lg, "priced", len(f), f[-1]["start"], {k: f[-1][k] for k in ("season", "mlh", "mla", "oh", "oa", "sp", "total", "neutral")})
