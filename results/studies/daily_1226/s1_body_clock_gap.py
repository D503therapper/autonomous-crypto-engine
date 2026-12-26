"""12/26 daily studies S1 - THE BODY-CLOCK REASON BY THE SIZE OF ITS GAP, AS THE ENGINE FIRES IT (never read: the
10/9 hockey, 10/10 college, 10/27 NBA and 11/19 NFL time-zone studies each read a named spot - a start time, a
direction; none read the engine's own "travel" factor by dose, and none at a neutral site). The factor is the zones
the OTHER team crossed minus the zones WE crossed (home zones on standard time, a home team in its own building
crossed none); "opponent's body clock is off" was a named reason from a gap of one zone. The Minnesota +150 floor
fallback of 12/26 stood on it alone (a bowl in Tempe: UCF two zones from home, Minnesota one).
Our game files, ESPN's close at its own juice, regular season + the bowls, 2018-26; a moneyline DOG +100..+350 (the
bands the engine bets). Every cell fixed before the run:
  A  the dog by the gap: the other team crossed 1 / 2 / 3+ zones MORE than the dog did (and the base: gap 0 or less)
  B  A at a neutral site only
  C  A for the HOME dog (the visitor crossed the zones) - where the reason nearly always fires
Wins against the no-vig close + the ROI at the dog's own price; halves 2018-21 / 2022-26; each league apart.
python results/studies/daily_1226/s1_body_clock_gap.py"""
import sys
from collections import defaultdict

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports_model as sm  # noqa: E402


def imp(o):
    return 100 / (o + 100) if o > 0 else -o / (-o + 100)


def pay(o):
    return o / 100 if o > 0 else 100 / -o


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def rows(lg):
    g = [x for x in sd.load_games(lg).values() if x.get("status") == "final" and x["start"] >= "2017-08"]
    g.sort(key=lambda x: x["start"])
    home_tz, out = {}, []
    for x in g:
        t = sm._ts(x["start"])
        tzo = sm.std_tz(num(x.get("tzo")), t)
        neutral = str(x.get("neutral")) == "1"
        mh, ma = num(x.get("ml_home")), num(x.get("ml_away"))
        hs, as_ = num(x.get("home_score")), num(x.get("away_score"))
        if x["start"] >= "2018-08" and None not in (mh, ma, hs, as_, tzo) and hs != as_ \
                and x["home"] in home_tz and x["away"] in home_tz:
            def lag(tm):
                return 0 if (tm == x["home"] and not neutral) else abs(tzo - home_tz[tm])
            ph, pa = imp(mh), imp(ma)
            for side, o, me, opp in (("home", mh, x["home"], x["away"]), ("away", ma, x["away"], x["home"])):
                if not 100 <= o <= 350:
                    continue
                gap = lag(opp) - lag(me)
                yr = int(x["start"][:4]) - (1 if x["start"][5:7] < "08" else 0)
                out.append(dict(yr=yr, gap=round(gap), odds=o, p=(ph if side == "home" else pa) / (ph + pa),
                                won=(hs > as_) if side == "home" else (as_ > hs), home=side == "home", neutral=neutral))
        if not neutral and num(x.get("tzo")) is not None:
            home_tz[x["home"]] = tzo
    return out


def line(name, rs):
    n = len(rs)
    if n < 5:
        return f"{name:52s} {n} rows"
    w = sum(r["won"] for r in rs)
    e = sum(r["p"] for r in rs)
    v = sum(r["p"] * (1 - r["p"]) for r in rs)
    roi = sum(pay(r["odds"]) if r["won"] else -1 for r in rs) / n
    tr = [r for r in rs if r["yr"] <= 2021]
    he = [r for r in rs if r["yr"] >= 2022]

    def h(q):
        return f"{sum(pay(r['odds']) if r['won'] else -1 for r in q) / len(q) * 100:+6.1f}% on {len(q):4d}" if q else "   none"
    return (f"{name:52s} {w:4d} of {n:5d} against {e:7.1f} (z {(w - e) / v ** 0.5:+.1f})  {roi * 100:+6.1f}%  "
            f"| 2018-21 {h(tr)} | 2022-26 {h(he)}")


def main():
    allr = []
    for lg in ("nfl", "ncaaf", "nba", "nhl", "ncaab"):
        rs = rows(lg)
        allr += rs
        print(f"\n== {lg}: {len(rs)} dogs +100..+350 with both home zones known")
        show(rs)
    print("\n== all five leagues")
    show(allr)


def show(rs):
    cuts = (("gap 0 or less (the base)", lambda r: r["gap"] <= 0), ("the other team crossed 1 zone more", lambda r: r["gap"] == 1),
            ("... 2 zones more", lambda r: r["gap"] == 2), ("... 3+ zones more", lambda r: r["gap"] >= 3),
            ("... 2+ zones more", lambda r: r["gap"] >= 2))
    for nm, f in cuts:
        print(line("A  " + nm, [r for r in rs if f(r)]))
    for nm, f in cuts:
        print(line("B  neutral site: " + nm, [r for r in rs if r["neutral"] and f(r)]))
    for nm, f in cuts[1:]:
        print(line("C  home dog: " + nm, [r for r in rs if r["home"] and not r["neutral"] and f(r)]))


if __name__ == "__main__":
    main()
