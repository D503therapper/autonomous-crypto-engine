"""12/27 daily studies S2 - THE TWO WEIGHTS THE 🏀 NBA FAVORITE PLAY STANDS ON, ON THE SEASON THE STUDY NEVER SAW.
From 12/28 the NBA's only side play is the favorite -150..-101, and its 1u play fires on two 10/22 value weights:
the favorite OFF A 20+ WIN and the favorite AT A HOME DOG IN THE DOG'S GAMES 31-60. The first one's tracker tag is
32-19, -16.1% on 51 this season (every price). What is new: every 2026-27 game. Every NBA regular-season moneyline
favorite at the game file's closing price, flat 1u, wins against the no-vig close: the band -150..-101 and every
price; by season; this season; never a team's games 1-5 (the play's own rule). Data on disk only.
python results/studies/daily_1227/s2_nba_fav_weights.py"""
import math
import random
import sys
from collections import defaultdict

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402


def dec(o):
    return 1 + (o / 100 if o > 0 else 100 / -o)


games = [g for g in sd.load_games().values() if g["league"] == "nba" and g.get("status") == "final" and (g.get("stype") or "2") == "2"]
games.sort(key=lambda g: g["start"])
last_margin, n_games = {}, defaultdict(int)
rows = []
for g in games:
    try:
        hs, as_ = float(g["home_score"]), float(g["away_score"])
    except (KeyError, ValueError):
        continue
    y = int(g["start"][:4]) - (1 if g["start"][5:7] < "08" else 0)
    kh, ka = (y, g["home"]), (y, g["away"])
    try:
        mh, ma = int(float(g["ml_home"])), int(float(g["ml_away"]))
    except (KeyError, TypeError, ValueError):
        mh = ma = None
    if mh is not None and (mh < 0) != (ma < 0):
        ph, pa = 1 / dec(mh), 1 / dec(ma)
        fav_home = mh < 0
        fk, dk = (kh, ka) if fav_home else (ka, kh)
        o = mh if fav_home else ma
        if n_games[fk] >= 5 and n_games[dk] >= 5:
            rows.append({"season": y, "o": o, "won": (hs > as_) == fav_home, "nv": (ph if fav_home else pa) / (ph + pa),
                         "blow": last_margin.get(fk, 0) >= 20, "home_dog_mid": (not fav_home) and 31 <= n_games[dk] + 1 <= 60,
                         "start": g["start"]})
    for k, m in ((kh, hs - as_), (ka, as_ - hs)):
        last_margin[k] = m
        n_games[k] += 1


def line(name, rs):
    if not rs:
        return f"   {name:50s} none"
    w = sum(r["won"] for r in rs)
    net = sum(dec(r["o"]) - 1 if r["won"] else -1 for r in rs)
    ex = sum(r["nv"] for r in rs)
    var = sum(r["nv"] * (1 - r["nv"]) for r in rs)
    return (f"   {name:50s} {w:4d}-{len(rs) - w:<4d} {100 * net / len(rs):+6.1f}% on {len(rs):5d}   the close expected {ex:6.1f} "
            f"(z {(w - ex) / math.sqrt(var):+.1f})")


band = [r for r in rows if -150 <= r["o"] <= -101]
print(f"NBA regular-season moneyline favorites at the close, both teams 5+ games in: {len(rows)} ({rows[0]['start'][:10]} .. {rows[-1]['start'][:10]}); in the band -150..-101: {len(band)}")
for name, key in (("OFF A 20+ WIN", "blow"), ("AT A HOME DOG IN ITS GAMES 31-60", "home_dog_mid")):
    print(f"\n== {name}")
    print(line("the band, with it", [r for r in band if r[key]]))
    print(line("the band, without it", [r for r in band if not r[key]]))
    print(line("every price, with it", [r for r in rows if r[key]]))
    print(line("every price, without it", [r for r in rows if not r[key]]))
    print(" by season, the band (with | without)")
    for y in sorted({r["season"] for r in rows}):
        print(line(f"  {y}-{(y + 1) % 100:02d} with", [r for r in band if r[key] and r["season"] == y]))
        print(line(f"  {y}-{(y + 1) % 100:02d} without", [r for r in band if not r[key] and r["season"] == y]))
    print(line("the band with it, 2018-19 .. 2021-22 (the study's train)", [r for r in band if r[key] and r["season"] <= 2021]))
    print(line("the band with it, 2022-23 .. 2025-26 (its blind)", [r for r in band if r[key] and 2022 <= r["season"] <= 2025]))
    print(line("the band with it, 2026-27 (never seen)", [r for r in band if r[key] and r["season"] == 2026]))
    print(line("every price with it, 2026-27", [r for r in rows if r[key] and r["season"] == 2026]))
    print(line("every price without it, 2026-27", [r for r in rows if not r[key] and r["season"] == 2026]))
both = [r for r in band if r["blow"] or r["home_dog_mid"]]
print("\n== THE PLAY'S POOL (the band, either weight)")
print(line("all seasons", both))
print(line("2018-19 .. 2021-22", [r for r in both if r["season"] <= 2021]))
print(line("2022-23 .. 2025-26", [r for r in both if 2022 <= r["season"] <= 2025]))
print(line("2026-27", [r for r in both if r["season"] == 2026]))
print(line("the band, neither weight, all seasons", [r for r in band if not (r["blow"] or r["home_dog_mid"])]))
random.seed(1227)
n = len(both)
net = sum(dec(r["o"]) - 1 if r["won"] else -1 for r in both) / n
hit = sum(1 for _ in range(2000) if sum(dec(r["o"]) - 1 if r["won"] else -1 for r in random.sample(band, n)) / n >= net)
print(f"   a random {n} favorites of the band as good as the pool ({100 * net:+.1f}%): {hit} of 2,000")
