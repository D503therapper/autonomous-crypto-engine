"""12/14 - THE WEEKLY SIZING + EDGES REVIEW - S10: THE FIX ON THE BOARD'S OWN FOOTBALL PLAYS (tlib's rows x the paid
looks - read only). Every football board play of the replay that carries "sharp money moving this way": did the GAME
WEEK move it (the first fair look -> the last look before the game, 0.04+ its way), or was it all re-pricing? The
plays whose ONLY named reason is a re-pricing would not post if the reason came off (a floor play needs a named
reason); the rest keep their other reasons. NOT WIRED - see s11 (the fair number on an hourly tape is not settled). And this season's live football picks that carried the reason.
Usage: python results/studies/weekly_1214/s10_sharp_board.py > results/studies/weekly_1214/s10_sharp_board.out"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("STUDY_CACHE", os.path.join(os.path.expanduser("~"), ".cache", "d503_daily1212"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "daily_1212"))
import lib as L  # noqa: E402
sys.path.insert(0, HERE)
import tlib as T  # noqa: E402

SM = "sharp money moving this way"


def lg_(p):
    return math.log(p / (1 - p))


LOOKS = {}
for lg in ("nfl", "ncaaf"):
    for r in L.load_football(lg):
        if r["all_ml"] and r["ml"]:
            now = min(r["all_ml"], key=lambda x: x[0])
            fair = max(r["ml"], key=lambda x: x[0])
            LOOKS[r["id"]] = (L.ml_med(fair[1])[2], L.ml_med(now[1])[2], fair[0], now[0])
FB = [r for r in T.P if r["league"] in ("nfl", "ncaaf") and r["market"] == "ml" and SM in (r.get("reasons") or [])]
print(f"==== football board plays of the replay carrying the reason: {len(FB)}; with paid looks: {sum(r['gid'] in LOOKS for r in FB)}")
G = {"the game week moved it (0.04+)": [], "ALL RE-PRICING (the fix takes the reason off)": [], "no paid look": []}
for r in FB:
    lk = LOOKS.get(r["gid"])
    if not lk:
        G["no paid look"].append(r)
        continue
    s = 1 if r["side"] == "home" else -1
    wk = s * (lg_(lk[1]) - lg_(lk[0]))
    r["_wk"] = wk
    G["the game week moved it (0.04+)" if wk >= 0.04 else "ALL RE-PRICING (the fix takes the reason off)"].append(r)
for k, rs in G.items():
    T.line(k, rs)
    only = [r for r in rs if len(r["reasons"]) == 1]
    T.line("   ... its ONLY named reason", only)
    for r in only:
        print(f"        {r['date']} {r['league']} {r['team']:18s} {r['odds']:+5d} {r['kind']:8s} {r['u']}u {r['result']}  week move {r.get('_wk', float('nan')):+.3f}")
drop = [r for r in G["ALL RE-PRICING (the fix takes the reason off)"] if len(r["reasons"]) == 1]
base = T.board(lambda r: r["u"])
print(T.brow("the board today", base))
print(T.brow("... the fix (the re-priced only-reason plays not posted)", T.board(lambda r: 0.0 if r in drop else r["u"]), base))

print("\n==== THIS SEASON, LIVE: graded football board picks whose stored reasons carry it, on OUR line tape - the first fair")
print("     row (after both teams' last games) -> the last row at / before the post (no wait - s11 reads the wait)")
sys.path.insert(0, T.REPO)
import sports  # noqa: E402
import sports_clv  # noqa: E402
import sports_data as sd  # noqa: E402
import sports_early as se  # noqa: E402
import sports_model as sm  # noqa: E402

hist = sports_clv._hist()
GAMES = {}
for lg in ("nfl", "ncaaf"):
    GAMES.update(sd.load_games(lg))
sched = se._schedule(GAMES)
n = w = nr = wr = 0
for p in json.load(open(os.path.join(T.REPO, "data", "sports", "picks.json"))):
    legs = p.get("legs") or []
    if len(legs) != 1 or p.get("status") not in ("won", "lost") or not p.get("units"):
        continue
    leg = legs[0]
    if leg.get("league") not in ("nfl", "ncaaf") or SM not in (leg.get("reasons") or []) or leg.get("market") != "ml":
        continue
    g = GAMES.get(leg["game_id"])
    r = se.ready(sched, g) if g else None
    rows_ = [x for x in hist.get(leg["game_id"]) or [] if sm._int(x[1]) is not None and sm._int(x[2]) is not None]
    fair = next((x for x in rows_ if r and x[0] >= r.strftime("%Y-%m-%dT%H:%MZ")), None)
    post = [x for x in rows_ if x[0] <= (p.get("posted") or "")]
    wk = None
    if fair and post and post[-1][0] >= fair[0]:
        s_ = 1 if leg["side"] == "home" else -1
        wk = s_ * (sm.logit(sm.market_p({"ml_home": post[-1][1], "ml_away": post[-1][2]})) - sm.logit(sm.market_p({"ml_home": fair[1], "ml_away": fair[2]})))
    op = s_ * sm.line_move(g) if g and wk is not None else None
    n += 1
    w += p["status"] == "won"
    rep = wk is not None and wk < sports.SHARP_KEEP
    nr += rep
    wr += rep and p["status"] == "won"
    print(f"   {p['date']} {leg['team']:16s} {leg['odds']:+5d} {p['units']}u {p.get('kind'):6s} {p['status']:4s} | the game week moved {('%+.3f' % wk) if wk is not None else 'unknown'}"
          f"{'  <- ALL RE-PRICING' if rep else ''} | reasons {leg['reasons']}")
print(f"   all {w}-{n - w}; the re-priced ones {wr}-{nr - wr}")
