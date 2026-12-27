"""12/27 daily studies - the tracker: every tag whose name carries a judge ("judge" / "lead" / "fade") that is about a
kind THE CORE BOARD turned off on 12/28 - an NBA moneyline dog or a football side - with its graded record today.
They keep logging (the tracker logs every side before the board drops it); at their judges they are read for a kind's
way BACK (the five checks at a Monday review), never for a play that posts.
python results/studies/daily_1227/moot.py"""
import os
import sys
from collections import defaultdict

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports_leads as sl  # noqa: E402

games = {}
for lg in ("nfl", "ncaaf", "nhl", "nba", "ncaab", "mlb"):
    games.update(sd.load_games(lg))
rec = defaultdict(lambda: [0, 0, 0.0])
for r in sl.load():
    g = games.get(r["game_id"]) or {}
    if g.get("status") != "final":
        continue
    try:
        hs, as_ = float(g["home_score"]), float(g["away_score"])
    except (KeyError, TypeError, ValueError):
        continue
    if r.get("market") == "spread":
        try:
            m = (hs - as_ if r["side"] == "home" else as_ - hs) + float(r["line"])
        except (KeyError, TypeError, ValueError):
            continue
        if m == 0:
            continue
        won, d = m > 0, 1 + 100 / 110
    elif hs == as_:
        continue
    else:
        o = r.get("odds") or 100
        won, d = (hs > as_) == (r["side"] == "home"), 1 + (o / 100 if o > 0 else 100 / -o)
    for t in r["tags"]:
        if sl.counts(t, r.get("odds")):
            x = rec[t]
            x[0 if won else 1] += 1
            x[2] += d - 1 if won else -1
foot = ("NFL", "football", "college dog", "college favorite", "college fav", "bye", "4th down")
for name, pick in (("NBA DOG TAGS", lambda t: "NBA" in t and "dog" in t.lower() and "fav" not in t.lower()),
                   ("FOOTBALL TAGS", lambda t: any(w in t for w in foot) and "hoops" not in t)):
    rows = sorted(((t, v) for t, v in rec.items() if pick(t)), key=lambda kv: -(kv[1][0] + kv[1][1]))
    print(f"\n== {name}: {len(rows)} tags logging")
    for t, (w, l_, net) in rows:
        if "judge" in t or w + l_ >= 30:
            print(f"   {t[:100]:100s} {w:3d}-{l_:<3d} {100 * net / (w + l_):+6.1f}% on {w + l_}")
