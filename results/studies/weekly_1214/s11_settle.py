"""12/14 - THE WEEKLY SIZING + EDGES REVIEW - S11: WHEN IS THE FIRST FAIR NUMBER FAIR? (read only)
S8 measured the game week from the paid history's first look after both teams' last games ended - looks come every
two days, so that look is hours to a day and a half AFTER the games. Our own tape has a row every hour: the first row
after the games end is the book's un-touched look-ahead number still hanging (the 11/20 hammered study: the opener
settling, 2-27 hours). (1) the paid looks: hours from 'both last games over' to the first fair look. (2) our tape, this
season's football games: the reason's firings at the last pre-game row, and the share that are ALL RE-PRICING when the
fair number is the first row 0 / 6 / 12 / 15 / 24 / 36 hours after the games ended - which wait reproduces S8's shares
(NFL 58%, college 48%)? (3) the live football picks that carried the reason, at each wait.
Usage: python results/studies/weekly_1214/s11_settle.py > results/studies/weekly_1214/s11_settle.out"""
import json
import math
import os
import statistics
import sys
from datetime import timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("STUDY_CACHE", os.path.join(os.path.expanduser("~"), ".cache", "d503_daily1212"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "daily_1212"))
import lib as L  # noqa: E402
import sports  # noqa: E402
import sports_clv  # noqa: E402
import sports_data as sd  # noqa: E402
import sports_early as se  # noqa: E402
import sports_model as sm  # noqa: E402
from tools import early_football_study as ef  # noqa: E402

SM = "sharp money moving this way"
WAITS = (0, 6, 12, 15, 24, 36, 48)
print("==== (1) THE PAID LOOKS: hours from 'both teams' last games over' to the first fair look")
GAMES = {}
for lg in ("nfl", "ncaaf"):
    games = sd.load_games(lg)
    GAMES.update(games)
    ready = ef.ready_at(games, lg)
    hrs = []
    for r in L.load_football(lg):
        rd = ready.get(r["id"])
        if rd is None or not r["ml"]:
            continue
        fair = max(r["ml"], key=lambda x: x[0])
        hrs.append(((ef._t(r["start"]) - timedelta(days=fair[0])) - rd).total_seconds() / 3600)
    hrs.sort()
    q = lambda p: hrs[int(p * (len(hrs) - 1))]
    print(f"  {lg}: {len(hrs)} games | 10% {q(.1):.0f}h | 25% {q(.25):.0f}h | median {q(.5):.0f}h | 75% {q(.75):.0f}h | 90% {q(.9):.0f}h | under 12h: {100 * sum(h < 12 for h in hrs) / len(hrs):.0f}%")

hist = sports_clv._hist()
sched = se._schedule(GAMES)


def pm(h, a):
    return sm.market_p({"ml_home": h, "ml_away": a})


def week(gid, side, wait, upto=None):
    g = GAMES.get(gid)
    r = se.ready(sched, g) if g else None
    if r is None:
        return None
    since = (r + timedelta(hours=wait)).strftime("%Y-%m-%dT%H:%MZ")
    rows = [x for x in hist.get(gid) or [] if sm._int(x[1]) is not None and sm._int(x[2]) is not None and (upto is None or x[0] <= upto)]
    fair = next((x for x in rows if x[0] >= since), None)
    if not fair or not rows:
        return None
    s = 1 if side == "home" else -1
    return s * (sm.logit(pm(rows[-1][1], rows[-1][2])) - sm.logit(pm(fair[1], fair[2])))


print("\n==== (2) OUR TAPE, this season's football games: the reason's firings at the last pre-game row (stored open -> then, 0.08+, -150..+350)")
for lg in ("nfl", "ncaaf"):
    fired = []
    for gid, rows in hist.items():
        g = GAMES.get(gid)
        if not g or g.get("league") != lg or g.get("status") != "final":
            continue
        rows = [x for x in rows if sm._int(x[1]) is not None and sm._int(x[2]) is not None]
        po = sm.market_p(g, open_line=True)
        if not rows or po is None:
            continue
        pn = pm(rows[-1][1], rows[-1][2])
        for side, s in (("home", 1), ("away", -1)):
            o = sm._int(rows[-1][1 if s == 1 else 2])
            if not (-150 <= o <= 350) or s * (sm.logit(pn) - sm.logit(po)) < sports.SHARP_ON:
                continue
            won = (float(g["home_score"]) > float(g["away_score"])) == (s == 1)
            fired.append((gid, side, o, won))
    print(f"  {lg}: {len(fired)} firings")
    for w in WAITS:
        ws = [(week(gid, side, w), o, won) for gid, side, o, won in fired]
        kn = [x for x in ws if x[0] is not None]
        rp = [x for x in kn if x[0] < sports.SHARP_KEEP]
        mv = [x for x in kn if x[0] >= sports.SHARP_KEEP]

        def rec(xs):
            if not xs:
                return "-"
            w_ = sum(x[2] for x in xs)
            return f"{w_}-{len(xs) - w_} {100 * sum(((x[1] / 100 if x[1] > 0 else 100 / -x[1]) if x[2] else -1) for x in xs) / len(xs):+.1f}%"
        print(f"     the fair number = the first row {w:2d}h after the last games ended: known {len(kn):3d} | ALL RE-PRICING {len(rp):3d} ({100 * len(rp) / max(1, len(kn)):.0f}%) {rec(rp)} | the game week moved it {rec(mv)}")

print("\n==== (3) THE LIVE FOOTBALL PICKS THAT CARRIED THE REASON, the game-week move at the post by the wait")
n = 0
tot = {w: [0, 0] for w in WAITS}
for p in json.load(open(os.path.join(L.ROOT, "data", "sports", "picks.json"))):
    legs = p.get("legs") or []
    if len(legs) != 1 or p.get("status") not in ("won", "lost") or not p.get("units"):
        continue
    leg = legs[0]
    if leg.get("league") not in ("nfl", "ncaaf") or SM not in (leg.get("reasons") or []) or leg.get("market") != "ml":
        continue
    ws = {w: week(leg["game_id"], leg["side"], w, p.get("posted")) for w in WAITS}
    for w, v in ws.items():
        if v is not None and v < sports.SHARP_KEEP:
            tot[w][0] += p["status"] == "won"
            tot[w][1] += 1
    others = [x for x in leg["reasons"] if x != SM]
    print(f"   {p['date']} {leg['team']:15s} {leg['odds']:+5d} {p['units']}u {p.get('kind'):5s} {p['status']:4s} | " + " ".join(f"{w}h {('%+.2f' % v) if v is not None else '  ? '}" for w, v in ws.items()) + f" | other reasons {len(others)}")
for w in WAITS:
    print(f"   wait {w:2d}h: all re-pricing {tot[w][0]}-{tot[w][1] - tot[w][0]}")
