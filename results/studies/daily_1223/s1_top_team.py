"""12/23 daily studies - S1 / S2: THE 12/22 AUDIT'S TWO RECORD LEADS ON SEASONS THE AUDIT NEVER SAW.
The audit (part B s4) read the replay board's rows 2023-26 and left two tracker leads:
  (1) the NFL dog FACING a team at 65%+ wins, both 5+ games in: 58 of 222 where the close expected 76.8 (z -2.7);
  (2) a dog under 40% wins facing a 65%+ team, both 10+ games in: NBA 30-93 against 36.1, NFL 14-49 against 19.9,
      college hoops 60-157 against 66.4, college football 13-34 against 14.5.
WHAT IS NEW: the seasons before the replay - the NFL 2006-22 off nflverse's public schedule file (its closing
moneylines; a plain download, ~/.cache/d503_daily1223/games.csv - never the paid history), and the NBA / college hoops /
college football / hockey 2018-22 off the game files' close. 2023-26 is shown apart (the audit's own seasons).
Every cell fixed before the run: regular season, a moneyline DOG +100..+350 at the close, the record = wins / (wins +
losses) in this season's earlier games. Control = every other dog in the band with the same games-in gate. Placebo =
2,000 random same-size sets of the control + the cell (the band), as far under its expected wins.
python results/studies/daily_1223/s1_top_team.py"""
import csv
import math
import os
import random
import sys
from collections import defaultdict

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402

NFLV = os.path.join(os.path.expanduser("~"), ".cache", "d503_daily1223", "games.csv")
TOP, BAD = 0.65, 0.40


def dec(o):
    return 1 + (o / 100 if o > 0 else 100 / -o)


def num(x):
    try:
        v = float(x)
        return v if v == v and v != 0 else None
    except (TypeError, ValueError):
        return None


def nfl_rows():
    gs = [r for r in csv.DictReader(open(NFLV)) if num(r["home_score"]) is not None or r["home_score"] == "0"]
    gs = [r for r in gs if r["home_score"] != "" and r["away_score"] != ""]
    gs.sort(key=lambda r: (r["gameday"], r["game_id"]))
    rec = defaultdict(lambda: [0, 0])
    out = []
    for r in gs:
        s = int(r["season"])
        hs, as_ = float(r["home_score"]), float(r["away_score"])
        h, a = num(r["home_moneyline"]), num(r["away_moneyline"])
        if r["game_type"] == "REG" and h and a and hs != as_ and s >= 2006:
            ph = (1 / dec(h)) / (1 / dec(h) + 1 / dec(a))
            for side, team, opp, o, p, won in (("home", r["home_team"], r["away_team"], h, ph, hs > as_),
                                               ("away", r["away_team"], r["home_team"], a, 1 - ph, as_ > hs)):
                me, th = rec[(s, team)], rec[(s, opp)]
                out.append({"lg": "nfl", "s": s, "o": o, "p": p, "won": won, "home": side == "home",
                            "neutral": r["location"] == "Neutral", "me": tuple(me), "th": tuple(th)})
        if r["game_type"] == "REG" and hs != as_:
            rec[(s, r["home_team"])][0 if hs > as_ else 1] += 1
            rec[(s, r["away_team"])][0 if as_ > hs else 1] += 1
    return out


def season(start):
    y = int(start[:4])
    return y if int(start[5:7]) >= 7 else y - 1


def file_rows(lg):
    games = [g for g in sd.load_games(lg).values() if g["status"] == "final" and g["start"] >= "2018-07-01"]
    games.sort(key=lambda g: g["start"])
    rec = defaultdict(lambda: [0, 0])
    out = []
    for g in games:
        s = season(g["start"])
        try:
            hs, as_ = int(g["home_score"]), int(g["away_score"])
        except (ValueError, TypeError, KeyError):
            continue
        reg = str(g.get("stype") or "2") == "2"
        h, a = num(g.get("ml_home")), num(g.get("ml_away"))
        if reg and h and a and hs != as_ and abs(h) >= 100 and abs(a) >= 100:
            ph = (1 / dec(h)) / (1 / dec(h) + 1 / dec(a))
            for side, o, p, won, other in (("home", h, ph, hs > as_, "away"), ("away", a, 1 - ph, as_ > hs, "home")):
                out.append({"lg": lg, "s": s, "o": o, "p": p, "won": won, "home": side == "home",
                            "neutral": str(g.get("neutral") or "").lower() in ("1", "true", "y", "yes"), "me": tuple(rec[(s, g[side])]), "th": tuple(rec[(s, g[other])])})
        if hs != as_ and (reg or lg in ("ncaab", "ncaaf")):
            rec[(s, g["home"])][0 if hs > as_ else 1] += 1
            rec[(s, g["away"])][0 if as_ > hs else 1] += 1
    return out


def line(name, rs):
    if not rs:
        return f"  {name:44s} -"
    n = len(rs)
    w = sum(r["won"] for r in rs)
    e = sum(r["p"] for r in rs)
    v = sum(r["p"] * (1 - r["p"]) for r in rs)
    roi = sum((dec(r["o"]) - 1) if r["won"] else -1 for r in rs) / n
    by = defaultdict(float)
    for r in rs:
        by[r["s"]] += (r["won"] - r["p"])
    return (f"  {name:44s} {w:4d} of {n:5d} against {e:7.1f} (z {((w - e) / math.sqrt(v)) if v else 0:+.2f}) "
            f"ROI {roi * 100:+6.1f}% | seasons under their wins {sum(1 for x in by.values() if x < 0)}/{len(by)}")


def placebo(a, band, n=2000, seed=1223):
    if not a or len(band) <= len(a):
        return None
    d = sum(r["won"] - r["p"] for r in a)
    rnd = random.Random(seed)
    return sum(1 for _ in range(n) if sum(r["won"] - r["p"] for r in rnd.sample(band, len(a))) <= d)


def pct(t):
    return t[0] / (t[0] + t[1]) if (t[0] + t[1]) else None


def cell_top(r, gate):
    return sum(r["me"]) >= gate and sum(r["th"]) >= gate and pct(r["th"]) >= TOP


def cell_bad(r, gate=10):
    return cell_top(r, gate) and pct(r["me"]) < BAD


def show(title, rs, cell, gate, new, mid=None):
    band = [r for r in rs if 100 <= r["o"] <= 350 and sum(r["me"]) >= gate and sum(r["th"]) >= gate]
    a = [r for r in band if cell(r)]
    b = [r for r in band if not cell(r)]
    lo, hi = new
    an = [r for r in a if lo <= r["s"] <= hi]
    bn = [r for r in band if lo <= r["s"] <= hi]
    print(title)
    print(line(f"UNSEEN {lo}-{hi}: the cell", an))
    if mid:
        print(line(f"  first half {lo}-{mid}", [r for r in an if r["s"] <= mid]))
        print(line(f"  second half {mid + 1}-{hi}", [r for r in an if r["s"] > mid]))
    print(line("  at home", [r for r in an if r["home"] and not r["neutral"]]))
    print(line("  on the road", [r for r in an if not r["home"] and not r["neutral"]]))
    print(line("  +100..+199", [r for r in an if r["o"] <= 199]))
    print(line("  +200..+350", [r for r in an if r["o"] >= 200]))
    print(line(f"UNSEEN {lo}-{hi}: every other dog in the band", [r for r in b if lo <= r["s"] <= hi]))
    print(f"  a random same-size set of the band as far under its wins: {placebo(an, bn)} of 2,000")
    print(line(f"the audit's own seasons {hi + 1}-2026: the cell", [r for r in a if r["s"] > hi]))
    print(line(f"the audit's own seasons: every other dog", [r for r in b if r["s"] > hi]))
    print()


def main():
    nfl = nfl_rows()
    print(f"NFL sides off nflverse's closes: {len(nfl)} ({min(r['s'] for r in nfl)}-{max(r['s'] for r in nfl)})\n")
    show("S1 - THE NFL DOG FACING A 65%+ TEAM, BOTH 5+ GAMES IN", nfl, lambda r: cell_top(r, 5), 5, (2006, 2022), 2014)
    show("S2 - NFL: A DOG UNDER 40% FACING A 65%+ TEAM, BOTH 10+ GAMES IN", nfl, cell_bad, 10, (2006, 2022), 2014)
    for lg in ("nba", "ncaab", "ncaaf", "nhl"):
        rs = file_rows(lg)
        show(f"S2 - {lg.upper()}: A DOG UNDER 40% FACING A 65%+ TEAM, BOTH 10+ GAMES IN", rs, cell_bad, 10, (2018, 2022), 2020)
        if lg != "nhl":
            show(f"S2b - {lg.upper()}: ANY DOG FACING A 65%+ TEAM, BOTH 10+ GAMES IN (the wider cell)", rs,
                 lambda r: cell_top(r, 10), 10, (2018, 2022), 2020)


if __name__ == "__main__":
    main()
