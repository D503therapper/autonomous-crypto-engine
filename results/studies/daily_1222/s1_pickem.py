"""12/22 daily studies - S1: THE BACK-TO-BACK SPOT A NOTCH UNDER EVEN MONEY (today's Ducks).
The Ducks were the 💎 max-play spot at +102 (rested, the Golden Knights inside the 29-hour clock, dog score 12.0) until
13:40 UTC; the price went to -102 / -118 and at the 8 AM board they were no dog (the Dog starts at +100), no Lock
(nothing at -119..-101) and no value play (under 56%). THE QUESTION, never asked of the price: the RESTED side against
a team on a back-to-back when the book still has it as the LESS-FAVORED side but at minus money (both sides minus -
"the short side of a pick'em") - is it the dog's bet (the built +3) or the small favorite's (at its price)?

Every cell fixed before the run. Regular season, 2018-19 -> today; the close at ESPN's own juice and, apart, ESPN's
open (banded and graded at the open - the board bets the morning number). Rested = last game 36+ hours before (the
11/29 rule) or none in 6 days; the other side's last game started inside 29 hours. Halves: train 2018-22 / held 2023-26.
A = the spot; B = every side in the same band NOT on the spot (the control).
python results/studies/daily_1222/s1_pickem.py [nhl|nba]"""
import math
import random
import sys
from collections import defaultdict
from datetime import datetime

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402

LG = sys.argv[1] if len(sys.argv) > 1 else "nhl"
TRAIN = (2018, 2022)


def dec(o):
    return 1 + (o / 100 if o > 0 else 100 / -o)


def num(x):
    try:
        v = float(x)
        return v if v == v and v != 0 else None
    except (TypeError, ValueError):
        return None


def ts(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%MZ").timestamp()


def season(start):
    y = int(start[:4])
    return y if int(start[5:7]) >= 7 else y - 1


BANDS = (("dog +100..+150", lambda o, p: 100 <= o <= 150),
         ("SHORT SIDE OF A PICK'EM: -119..-101, the book's less-favored side", lambda o, p: -119 <= o <= -101 and p < 0.5),
         ("-119..-101, the book's favored / level side", lambda o, p: -119 <= o <= -101 and p >= 0.5),
         ("small fav -150..-120", lambda o, p: -150 <= o <= -120))


def rows(which):
    games = [g for g in sd.load_games().values() if g["league"] == LG and g["status"] == "final" and g["start"] >= "2018-08-01"]
    games.sort(key=lambda g: g["start"])
    last = {}
    out = []
    for g in games:
        t = ts(g["start"])
        hrs = {}
        for side in ("home", "away"):
            p = last.get(g[side])
            hrs[side] = (t - p) / 3600.0 if p else None
        if str(g.get("stype") or "2") == "2":
            k = ("ml_home", "ml_away") if which == "close" else ("ml_home_open", "ml_away_open")
            h, a = num(g.get(k[0])), num(g.get(k[1]))
            try:
                hs, as_ = int(g["home_score"]), int(g["away_score"])
            except (ValueError, TypeError, KeyError):
                hs = as_ = None
            if h and a and hs is not None and hs != as_ and abs(h) >= 100 and abs(a) >= 100:
                ph = (1 / dec(h)) / (1 / dec(h) + 1 / dec(a))
                for side, o, p, won, other in (("home", h, ph, hs > as_, "away"), ("away", a, 1 - ph, as_ > hs, "home")):
                    me, th = hrs[side], hrs[other]
                    rested = me is None or me >= 36 or me > 144
                    spot = rested and th is not None and th < 29
                    mirror = (me is not None and me < 29) and (th is None or th >= 36)
                    out.append({"s": season(g["start"]), "o": o, "p": p, "won": won, "spot": spot, "mirror": mirror,
                                "home": side == "home", "id": g["id"]})
        for side in ("home", "away"):
            last[g[side]] = t
    return out


def line(name, rs):
    if not rs:
        return f"  {name:28s} -"
    n = len(rs)
    w = sum(r["won"] for r in rs)
    e = sum(r["p"] for r in rs)
    v = sum(r["p"] * (1 - r["p"]) for r in rs)
    roi = sum((dec(r["o"]) - 1) if r["won"] else -1 for r in rs) / n
    by = defaultdict(float)
    for r in rs:
        by[r["s"]] += (dec(r["o"]) - 1) if r["won"] else -1
    return (f"  {name:28s} {w:4d} of {n:5d} against {e:7.1f} expected (z {((w - e) / math.sqrt(v)) if v else 0:+.2f}) "
            f"ROI {roi * 100:+6.1f}% | seasons up {sum(1 for x in by.values() if x > 0)}/{len(by)}")


def placebo(a, pool, n=2000):
    """How often a random set of the band's sides, the same size, wins as many over its expectation as the spot did."""
    if not a or len(pool) < len(a):
        return None
    d = sum(r["won"] - r["p"] for r in a)
    rnd = random.Random(1222)
    hit = sum(1 for _ in range(n) if sum(r["won"] - r["p"] for r in rnd.sample(pool, len(a))) >= d)
    return hit


def main():
    for which in ("close", "open"):
        rs = rows(which)
        print(f"===== {LG.upper()} - banded and graded at the {which.upper()} ({len(rs)} sides)")
        for name, ok in BANDS:
            band = [r for r in rs if ok(r["o"], r["p"])]
            a = [r for r in band if r["spot"]]
            b = [r for r in band if not r["spot"]]
            m = [r for r in band if r["mirror"]]
            print(name)
            print(line("A the spot, all", a))
            print(line("A train 2018-22", [r for r in a if TRAIN[0] <= r["s"] <= TRAIN[1]]))
            print(line("A held 2023-26", [r for r in a if r["s"] > TRAIN[1]]))
            print(line("A at home", [r for r in a if r["home"]]))
            print(line("A on the road", [r for r in a if not r["home"]]))
            print(line("B the band, not the spot", b))
            print(line("M the mirror (we're tired)", m))
            print(line("M train 2018-22", [r for r in m if TRAIN[0] <= r["s"] <= TRAIN[1]]))
            print(line("M held 2023-26", [r for r in m if r["s"] > TRAIN[1]]))
            print(f"  a random same-size set of the band as good as the mirror: {placebo(m, band)} of 2,000")
            print(f"  a random same-size set of the band as good: {placebo(a, band)} of 2,000")


if __name__ == "__main__":
    main()
