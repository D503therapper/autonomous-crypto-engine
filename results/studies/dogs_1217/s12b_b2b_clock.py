"""12/17 - THE 2u DOGS - STUDY 12b: THE FAVORITE'S BACK-TO-BACK BY THE CLOCK, ON EVERY HOCKEY GAME ON FILE (the raw rig:
data/sports/games/nhl, regular season, the closing moneyline, nothing fit). The b2b spot (+3 on the dog score, the 💎's
spot) reads a favorite whose last game STARTED inside 29 hours. When that first game was an afternoon game the favorite
has had a night's sleep. A rested dog (+100..+350, its own last game 36+ hours back) against a favorite inside 29 hours,
by how many hours ago the favorite's last game started.
Usage: python results/studies/dogs_1217/s12b_b2b_clock.py > results/studies/dogs_1217/s12b_b2b_clock.out"""
import csv
import glob
import math
import os
import random
from collections import defaultdict
from datetime import datetime

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
G = []
for f in sorted(glob.glob(os.path.join(REPO, "data", "sports", "games", "nhl", "*.csv"))):
    for r in csv.DictReader(open(f)):
        if r["status"] != "final" or r.get("stype") not in ("2", "", None):
            continue
        try:
            r["t"] = datetime.strptime(r["start"][:16], "%Y-%m-%dT%H:%M")
            r["hs"], r["as_"] = int(r["home_score"]), int(r["away_score"])
        except (ValueError, TypeError):
            continue
        G.append(r)
G.sort(key=lambda r: r["t"])


def dec(o):
    o = float(o)
    return 1 + (o / 100 if o > 0 else 100 / -o)


last = {}
ROWS = []
for g in G:
    hrs = {}
    for side, tid in (("home", g["home"]), ("away", g["away"])):
        p = last.get(tid)
        hrs[side] = (g["t"] - p).total_seconds() / 3600 if p else None
    try:
        mh, ma = float(g["ml_home"]), float(g["ml_away"])
    except (ValueError, TypeError):
        mh = ma = None
    if mh and ma:
        for side, mine, opp in (("home", mh, ma), ("away", ma, mh)):
            if 100 <= mine <= 350 and opp < 0:
                o = "away" if side == "home" else "home"
                nv = (1 / dec(mine)) / (1 / dec(mine) + 1 / dec(opp))
                won = (g["hs"] > g["as_"]) == (side == "home")
                y, m = g["t"].year, g["t"].month
                ROWS.append(dict(date=g["start"][:10], season=y if m >= 7 else y - 1, odds=mine, dec=dec(mine), nv=nv, won=won, me=hrs[side], opp=hrs[o], home=side == "home"))
    last[g["home"]] = last[g["away"]] = g["t"]


def st(rs):
    n = len(rs)
    if not n:
        return "-"
    w = sum(r["won"] for r in rs)
    ex = sum(r["nv"] for r in rs)
    var = sum(r["nv"] * (1 - r["nv"]) for r in rs)
    roi = 100 * sum((r["dec"] - 1) if r["won"] else -1 for r in rs) / n
    return f"{w:4d}-{n - w:<4d} {roi:+6.1f}% won {w} / close expects {ex:6.1f} (z {(w - ex) / math.sqrt(var):+.2f})"


def cell(nm, rs):
    a = [r for r in rs if r["season"] <= 2021]
    b = [r for r in rs if r["season"] >= 2022]
    seas = defaultdict(float)
    for r in rs:
        seas[r["season"]] += (r["dec"] - 1) if r["won"] else -1
    print(f"  {nm:62s} {st(rs)} | 2016-21 {st(a)} | 2022-26 {st(b)} | seasons up {sum(v > 0 for v in seas.values())}/{len(seas)}")


print(f"hockey dogs +100..+350 at the close, regular season: {len(ROWS)} ({ROWS[0]['date']} -> {ROWS[-1]['date']})")
cell("every dog", ROWS)
R36 = [r for r in ROWS if r["me"] is not None and r["me"] >= 36 and r["opp"] is not None]
B = [r for r in R36 if r["opp"] <= 29]
cell("a rested dog (36+ hours) vs a favorite inside 29 hours", B)
for lo, hi, nm in ((0, 24.5, "the favorite's last game started under 24.5 hours ago"), (24.5, 26, "24.5 to 26 hours"), (26, 29.01, "26 to 29 hours (an afternoon game, then a night game)")):
    cell("   " + nm, [r for r in B if lo <= r["opp"] < hi])
cell("   26 to 29, the dog at +100..+150", [r for r in B if r["opp"] >= 26 and r["odds"] <= 150])
cell("   under 26, the dog at +100..+150", [r for r in B if r["opp"] < 26 and r["odds"] <= 150])
cell("a rested dog vs a favorite 29 to 36 hours out (not a b2b by the clock)", [r for r in R36 if 29 < r["opp"] <= 36])
cell("a rested dog vs a rested favorite (36+ both)", [r for r in R36 if r["opp"] > 36])
late = [r for r in B if r["opp"] >= 26]
pool = [r for r in B if r["opp"] < 26]
rnd = random.Random(1217)
mine = sum((r["dec"] - 1) if r["won"] else -1 for r in late) / len(late)
fl = [(r["dec"] - 1) if r["won"] else -1 for r in pool]
c = sum(1 for _ in range(2000) if sum(rnd.sample(fl, len(late))) / len(late) <= mine)
print(f"  the 26-29 hour spot against the under-26 spot: a random same-size draw as bad {c} of 2,000")
