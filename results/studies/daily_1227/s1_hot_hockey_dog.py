"""12/27 daily studies S1 - THE HOT HOCKEY DOG (the built -2, 10/29) ON THE SEASON THE STUDY NEVER SAW.
The weight has no stated judge and its tracker tag reached 30 graded at 19-11. What is new: every 2026-27 game since
the study (it read 2018-19 .. October 2026). The same definition the engine fires on (sports_form.team_states: the
win streak over regular-season / playoff finals, the last game inside 3 weeks), every NHL moneyline dog +100..+350 at
the game file's closing price, flat 1u: the dog on a 3+ game win streak against every other dog - by season, the
study's halves, this season, by the length of the streak and by the dog's price; wins against what the no-vig close
expected; a price-matched placebo on this season's cell. Data on disk only.
python results/studies/daily_1227/s1_hot_hockey_dog.py"""
import math
import random
import sys
from collections import defaultdict
from datetime import datetime

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports_form  # noqa: E402

FRESH = sports_form.FRESH_D


def dec(o):
    return 1 + (o / 100 if o > 0 else 100 / -o)


def t(s):
    return datetime.strptime(s[:16], "%Y-%m-%dT%H:%M")


games = [g for g in sd.load_games().values() if g["league"] == "nhl" and g.get("status") == "final"
         and (g.get("stype") or "2") in ("2", "3")]
games.sort(key=lambda g: g["start"])
streak, last = {}, {}
rows = []
for g in games:
    try:
        hs, as_ = float(g["home_score"]), float(g["away_score"])
    except (KeyError, ValueError):
        continue
    try:
        mh, ma = int(float(g["ml_home"])), int(float(g["ml_away"]))
    except (KeyError, TypeError, ValueError):
        mh = ma = None
    if mh is not None and (g.get("stype") or "2") == "2":
        ph, pa = 1 / dec(mh), 1 / dec(ma)
        for side, team, o, won, nv in (("home", g["home"], mh, hs > as_, ph / (ph + pa)), ("away", g["away"], ma, as_ > hs, pa / (ph + pa))):
            if 100 <= o <= 350 and team in last and (t(g["start"]) - t(last[team])).days <= FRESH:
                y = int(g["start"][:4]) - (1 if g["start"][5:7] < "08" else 0)
                rows.append({"season": y, "k": streak.get(team, 0), "o": o, "won": won, "nv": nv, "home": side == "home", "start": g["start"]})
    for team, us, them in ((g["home"], hs, as_), (g["away"], as_, hs)):
        k = streak.get(team, 0)
        streak[team] = (k + 1 if k >= 0 else 1) if us > them else (k - 1 if k <= 0 else -1) if us < them else 0
        last[team] = g["start"]


def line(name, rs):
    if not rs:
        return f"   {name:44s} none"
    w = sum(r["won"] for r in rs)
    net = sum(dec(r["o"]) - 1 if r["won"] else -1 for r in rs)
    ex = sum(r["nv"] for r in rs)
    var = sum(r["nv"] * (1 - r["nv"]) for r in rs)
    return (f"   {name:44s} {w:4d}-{len(rs) - w:<4d} {100 * net / len(rs):+6.1f}% on {len(rs):5d}   the close expected {ex:6.1f} "
            f"(z {(w - ex) / math.sqrt(var):+.1f})")


hot = [r for r in rows if r["k"] >= 3]
rest = [r for r in rows if r["k"] < 3]
print(f"NHL moneyline dogs +100..+350 at the close, regular season, the last game inside {FRESH} days: {len(rows)} ({rows[0]['start'][:10]} .. {rows[-1]['start'][:10]})")
print(line("every dog on a 3+ game win streak", hot))
print(line("every other dog", rest))
print("\nBY SEASON (the dog on a 3+ streak | every other dog)")
for y in sorted({r["season"] for r in rows}):
    print(f" {y}-{(y + 1) % 100:02d}")
    print(line("  hot", [r for r in hot if r["season"] == y]))
    print(line("  other", [r for r in rest if r["season"] == y]))
print("\nTHE STUDY'S OWN YEARS (through 2025-26) AGAINST THE SEASON IT NEVER SAW")
print(line("hot, 2018-19 .. 2025-26", [r for r in hot if r["season"] <= 2025]))
print(line("other, 2018-19 .. 2025-26", [r for r in rest if r["season"] <= 2025]))
print(line("hot, 2026-27", [r for r in hot if r["season"] == 2026]))
print(line("other, 2026-27", [r for r in rest if r["season"] == 2026]))
print(line("hot, 2026-27 from the 10/29 build on", [r for r in hot if r["start"] >= "2026-10-29"]))
print("\nBY THE LENGTH OF THE STREAK (all seasons | 2026-27)")
for lo, hi in ((1, 1), (2, 2), (3, 3), (4, 4), (5, 99)):
    print(line(f"streak {lo}{'+' if hi == 99 else ''}", [r for r in rows if lo <= r["k"] <= hi]))
    print(line(f"   2026-27", [r for r in rows if lo <= r["k"] <= hi and r["season"] == 2026]))
print("\nBY PRICE, the hot dog (all seasons | 2026-27)")
for lo, hi in ((100, 150), (151, 220), (221, 350)):
    print(line(f"+{lo}..+{hi}", [r for r in hot if lo <= r["o"] <= hi]))
    print(line(f"   2026-27", [r for r in hot if lo <= r["o"] <= hi and r["season"] == 2026]))
print("\nHOME / ROAD, the hot dog")
print(line("home", [r for r in hot if r["home"]]))
print(line("road", [r for r in hot if not r["home"]]))
# how often does ONE season's first ~N hot dogs run this far over the price? every season's hot dogs, in order, first N
cur = [r for r in hot if r["season"] == 2026]
n = len(cur)
net26 = sum(dec(r["o"]) - 1 if r["won"] else -1 for r in cur) / max(n, 1)
print(f"\nA SEASON'S FIRST {n} HOT DOGS, each season (ROI):")
for y in sorted({r["season"] for r in hot}):
    rs = [r for r in hot if r["season"] == y][:n]
    if len(rs) >= n * 0.8:
        print(f"   {y}-{(y + 1) % 100:02d}: {sum(r['won'] for r in rs)}-{len(rs) - sum(r['won'] for r in rs)} {100 * sum(dec(r['o']) - 1 if r['won'] else -1 for r in rs) / len(rs):+.1f}%")
random.seed(1227)
pool = [r for r in hot if r["season"] <= 2025]
hit = 0
for _ in range(2000):
    s = random.sample(pool, n)
    if sum(dec(r["o"]) - 1 if r["won"] else -1 for r in s) / n >= net26:
        hit += 1
print(f"   a random {n} of the 2018-26 hot dogs as good as this season's ({100 * net26:+.1f}%): {hit} of 2,000")
