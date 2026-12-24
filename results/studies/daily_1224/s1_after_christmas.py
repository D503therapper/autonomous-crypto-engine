"""12/24 daily studies S1 - THE NBA TEAM IN ITS FIRST GAME AFTER PLAYING ON CHRISTMAS DAY (never read: the 10/31
holiday study read the Christmas games themselves, never the game after). Ten teams a year play the showcase, then go
back on the road / home on 12/26-12/28 against teams that had three days off. Our game files, ESPN's close at its own
juice, regular season 2016-25 (ten Christmases, 100 team-games). Every cell fixed before the run:
  A  the Christmas team's next game - wins against the no-vig close, ATS
  B  A when the other team did NOT play on Christmas (the rest mismatch)
  C  B by the Christmas team's price: favorite / dog
  D  B by what it did on Christmas: won / lost
  E  B when the next game is the very next day (12/26)
Halves 2016-20 / 2021-25; a placebo for B (2,000 random same-size sets of the same seasons' 12/26-12/29 team-games
against a team that did not play on Christmas).
python results/studies/daily_1224/s1_after_christmas.py"""
import random
import sys
from collections import defaultdict
from datetime import datetime, timedelta

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402


def imp(o):
    return 100 / (o + 100) if o > 0 else -o / (-o + 100)


def pay(o):
    return o / 100 if o > 0 else 100 / -o


def ptday(s):
    return (datetime.strptime(s[:16], "%Y-%m-%dT%H:%M") - timedelta(hours=8)).date()


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def rows():
    g = [x for x in sd.load_games("nba").values() if x.get("status") == "final" and (x.get("stype") or "2") in sd.REAL]
    g.sort(key=lambda x: x["start"])
    by = defaultdict(list)
    for x in g:
        by[x["home"]].append(x)
        by[x["away"]].append(x)
    out, pool = [], []
    for yr in range(2016, 2026):
        xmas = [x for x in g if ptday(x["start"]).isoformat() == f"{yr}-12-25"]
        teams = {}
        for x in xmas:
            hs, as_ = num(x["home_score"]), num(x["away_score"])
            teams[x["home"]] = hs > as_
            teams[x["away"]] = as_ > hs
        seen = set()
        for x in g:
            d = ptday(x["start"]).isoformat()
            if not f"{yr}-12-26" <= d <= f"{yr}-12-29":
                continue
            for side, other in (("home", "away"), ("away", "home")):
                t, o = x[side], x[other]
                mh, ma = num(x.get("ml_home")), num(x.get("ml_away"))
                if mh is None or ma is None:
                    continue
                first = t not in seen and all(ptday(y["start"]).isoformat() <= f"{yr}-12-25" or y["id"] == x["id"]
                                              for y in by[t] if y["start"] <= x["start"] and y["start"][:4] in (str(yr),))
                ph, pa = imp(mh), imp(ma)
                p = (ph if side == "home" else pa) / (ph + pa)
                odds = mh if side == "home" else ma
                hs, as_ = num(x["home_score"]), num(x["away_score"])
                won = (hs > as_) if side == "home" else (as_ > hs)
                sp = num(x.get("spread_home"))
                cov = None
                if sp is not None:
                    m = (hs - as_ + sp) if side == "home" else (as_ - hs - sp)
                    cov = None if m == 0 else m > 0
                r = dict(yr=yr, day=d, team=t, opp=o, p=p, odds=odds, won=won, cov=cov, side=side,
                         xmas=t in teams, opp_xmas=o in teams, won_xmas=teams.get(t), first=first)
                if t in teams and first:
                    seen.add(t)
                    out.append(r)
                elif t not in teams and o not in teams:
                    pool.append(r)
                elif t not in teams:
                    pass
    return out, pool


def line(name, rs):
    n = len(rs)
    if not n:
        return f"{name:58s} none"
    w = sum(r["won"] for r in rs)
    e = sum(r["p"] for r in rs)
    v = sum(r["p"] * (1 - r["p"]) for r in rs)
    z = (w - e) / v ** 0.5 if v else 0
    roi = sum(pay(r["odds"]) if r["won"] else -1 for r in rs) / n
    c = [r for r in rs if r["cov"] is not None]
    cw = sum(r["cov"] for r in c)
    return (f"{name:58s} {w:3d} of {n:3d} against {e:5.1f} (z {z:+.1f})  ML {roi * 100:+6.1f}%  "
            f"ATS {cw}-{len(c) - cw} ({cw / len(c) * 100 if c else 0:.1f}%)")


def main():
    a, pool = rows()
    print("the Christmas teams' first game after, 2016-25:", len(a), "| the placebo pool (neither team played on Christmas):", len(pool))
    print(line("A  every Christmas team, its next game", a))
    b = [r for r in a if not r["opp_xmas"]]
    print(line("B  ... against a team that did NOT play on Christmas", b))
    for nm, f in (("2016-20", lambda r: r["yr"] <= 2020), ("2021-25", lambda r: r["yr"] >= 2021)):
        print(line(f"   B {nm}", [r for r in b if f(r)]))
    print(line("C  B as the favorite", [r for r in b if r["odds"] < 0]))
    print(line("C  B as the dog", [r for r in b if r["odds"] > 0]))
    print(line("C  B on the road", [r for r in b if r["side"] == "away"]))
    print(line("C  B at home", [r for r in b if r["side"] == "home"]))
    print(line("D  B, won on Christmas", [r for r in b if r["won_xmas"]]))
    print(line("D  B, lost on Christmas", [r for r in b if not r["won_xmas"]]))
    print(line("E  B, the very next day (12/26)", [r for r in b if r["day"][5:] == "12-26"]))
    print(line("E  B, 12/27 or later", [r for r in b if r["day"][5:] != "12-26"]))
    print(line("   the pool: 12/26-12/29, neither team played on Christmas", pool))
    # the placebo on ATS and on wins-over-expected for B
    random.seed(1224)
    c = [r for r in b if r["cov"] is not None]
    got_ats = sum(r["cov"] for r in c) / len(c)
    got_w = sum(r["won"] for r in b) - sum(r["p"] for r in b)
    pc = [r for r in pool if r["cov"] is not None]
    lo_a = lo_w = 0
    for _ in range(2000):
        s = random.sample(pc, len(c))
        if sum(r["cov"] for r in s) / len(s) <= got_ats:
            lo_a += 1
        s = random.sample(pool, len(b))
        if sum(r["won"] for r in s) - sum(r["p"] for r in s) <= got_w:
            lo_w += 1
    print(f"placebo (2,000 random sets from the pool): as bad or worse ATS {lo_a} | as far under its wins {lo_w}")
    for yr in range(2016, 2026):
        print(line(f"   B {yr}", [r for r in b if r["yr"] == yr]))


if __name__ == "__main__":
    main()
