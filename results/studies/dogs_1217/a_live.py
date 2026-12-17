"""12/17 - THE 2u DOGS - PART A: THE TRUTH FIRST (read only: data/sports/picks.json, early.json, the game files' close).
Every graded unit play since 10/25 by the size it carried: W-L, units, ROI, the wins its own prices expected and the wins
the CLOSE expected (z), how often it beat the close; every 2u+ play listed; the 2u tier by kind; 12/3 -> 12/16 apart.
Usage: python results/studies/dogs_1217/a_live.py > results/studies/dogs_1217/a_live.out"""
import csv
import glob
import json
import math
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
os.chdir(REPO)
sys.path.insert(0, REPO)
import sports           # noqa: E402
import sports_early     # noqa: E402

D = "data/sports/"
FROM = "2026-10-25"


def dec(o):
    o = float(o)
    return 1 + (o / 100 if o > 0 else 100 / -o)


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


GAMES = {}
for f in glob.glob(D + "games/*/*.csv"):
    with open(f) as fh:
        for r in csv.DictReader(fh):
            GAMES[r["id"]] = r


def close(gid, side, market, line, odds):
    """-> (the close's no-vig chance of our bet, our price's break-even minus the closing price's: + = we beat it)"""
    g = GAMES.get(gid)
    if not g:
        return None, None, None
    if market == "ml":
        a, b = num(g["ml_home"]), num(g["ml_away"])
        if not a or not b:
            return None, None, None
        mine, opp = (a, b) if side == "home" else (b, a)
        return (1 / dec(mine)) / (1 / dec(mine) + 1 / dec(opp)), 100 * (1 / dec(mine) - 1 / dec(odds)), mine
    if market == "spread":
        sh = num(g["spread_home"])
        if sh is None or line is None:
            return None, None, None
        mv = float(line) - (sh if side == "home" else -sh)
        return min(0.95, max(0.05, 0.5 + 0.03 * mv)), 3 * mv, (sh if side == "home" else -sh)
    if market == "total":
        t = num(g["total"])
        if t is None or line is None:
            return None, None, None
        mv = (t - float(line)) if side == "over" else (float(line) - t)
        return min(0.95, max(0.05, 0.5 + 0.025 * mv)), 2.5 * mv, t
    return None, None, None


P = json.load(open(D + "picks.json"))
E = sports_early.load().get("picks") or []
led = sports.units_ledger(P, E)
ebykey = {}
for e in E:
    if e.get("result") in ("won", "lost", "push") and e.get("odds") and e.get("start"):
        day = datetime.strptime(e["start"][:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc).astimezone(sports.PT).strftime("%Y-%m-%d")
        ebykey[(day, e["team"], e["odds"])] = e


def kind_of(p, l):
    lg = l.get("league")
    if p.get("max_play"):
        return "💎 hockey max play"
    if p.get("ncaab_max"):
        return "💎 college hoops max play"
    if p.get("gap") is not None:
        return "🔍 gap play - " + str(lg)
    if p.get("ncaab_play"):
        return "college hoops dog slot" if (p["ncaab_play"] or {}).get("slot") == "dog" else "college hoops favorite slot"
    if p.get("stack_play"):
        return "college hoops spread stack"
    if p.get("floor"):
        return "NBA floor" if (p["floor"] or {}).get("nba") else "daily floor"
    if p.get("nba_fav"):
        return "NBA favorite play"
    if p.get("dog_play"):
        return "runner-up dog - " + str(lg)
    if p.get("kind") == "dog":
        return "Dog of the Day - " + str(lg)
    if p.get("kind") in ("lock", "solo"):
        return "Lock - " + str(lg)
    return "value play - " + ("favorite" if float(l.get("odds") or 0) < 0 else "dog") + " - " + str(lg)


ROWS = []
for p, u, net, _usd in led["rows"]:
    if u <= 0 or net == 0 or p["date"] < FROM:
        continue
    l = p["legs"][0]
    if p.get("kind") == "early":
        e = ebykey.get((p["date"], l["team"], l["odds"])) or {}
        c, beat, cl = close(e.get("game_id"), e.get("side"), e.get("market") or "ml", e.get("line"), l["odds"])
        row = dict(kind="EARLY: " + str(e.get("spot") or "exam scan"), lg=e.get("league"), early=True, best=False, score=None, read=None,
                   own=None, mkt=None, market=e.get("market") or "ml", score_line="")
    else:
        c, beat, cl = close(l.get("game_id"), l.get("side"), l.get("market") or "ml", l.get("line"), l["odds"])
        row = dict(kind=kind_of(p, l), lg=l.get("league"), early=False, best=bool(p.get("best")), score=l.get("dog_score"),
                   read=l.get("dog_read"), own=l.get("raw_own"), mkt=l.get("p_market"), market=l.get("market") or "ml", score_line=p.get("score") or l.get("score") or "",
                   home=l.get("home"), rb=bool(l.get("rested_vs_b2b")), wp=l.get("p"), games_in=l.get("games_in"))
    row.update(date=p["date"], team=l["team"], opp=l.get("opp"), odds=float(l["odds"]), u=u, net=net, won=net > 0, c=c, beat=beat, cl=cl)
    ROWS.append(row)
json.dump(ROWS, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "a_live_rows.json"), "w"), indent=0, default=str)


def tier(u):
    return "½u" if u < 0.75 else "1u-1.5u" if u < 1.75 else "2u+"


def binom_le(w, ps):
    """chance of w or fewer wins given each play's own win chance (exact, by the convolution)"""
    dist = [1.0]
    for q in ps:
        nd = [0.0] * (len(dist) + 1)
        for i, v in enumerate(dist):
            nd[i] += v * (1 - q)
            nd[i + 1] += v * q
        dist = nd
    return sum(dist[:w + 1])


def show(nm, rs, pad=50):
    if not rs:
        return
    n = len(rs)
    w = sum(r["won"] for r in rs)
    net, risk = sum(r["net"] for r in rs), sum(r["u"] for r in rs)
    fl = sum((dec(r["odds"]) - 1) if r["won"] else -1 for r in rs) / n
    bp = [1 / dec(r["odds"]) for r in rs]
    cr = [r for r in rs if r["c"] is not None]
    ce = sum(r["c"] for r in cr)
    var = sum(r["c"] * (1 - r["c"]) for r in cr)
    wc = sum(r["won"] for r in cr)
    z = (wc - ce) / math.sqrt(var) if var else 0.0
    bt = [r for r in cr if r["beat"] is not None]
    b, wo = sum(r["beat"] > 0.25 for r in bt), sum(r["beat"] < -0.25 for r in bt)
    avg = sum(r["beat"] for r in bt) / len(bt) if bt else 0.0
    pl = binom_le(wc, [r["c"] for r in cr]) if cr else 1.0
    print(f"  {nm:{pad}s} {w:3d}-{n - w:<3d} {net:+6.1f}u on {risk:5.1f}u ({100 * net / risk:+6.1f}%) | flat {100 * fl:+6.1f}% | its prices expect {sum(bp):5.1f} wins"
          f" | the close expects {ce:5.1f} of {len(cr)} (z {z:+.2f}, this bad or worse {100 * pl:4.0f}%) | beat the close {b} of {len(bt)} (worse {wo}), {avg:+.2f} pts")


for title, lo, hi in (("SINCE 10/25", FROM, "2099"), ("SINCE 11/17 (the max-profit sizes)", "2026-11-17", "2099"), ("10/25 -> 12/2", FROM, "2026-12-02"),
                      ("THE LAST TWO WEEKS, 12/3 -> 12/16", "2026-12-03", "2026-12-16")):
    rs = [r for r in ROWS if lo <= r["date"] <= hi]
    print(f"\n==== {title}: {len(rs)} graded unit plays (board + early box)")
    show("all", rs)
    for t in ("½u", "1u-1.5u", "2u+"):
        show(f"{t}", [r for r in rs if tier(r["u"]) == t])
        show(f"   {t} - the board", [r for r in rs if tier(r["u"]) == t and not r["early"]])
        show(f"   {t} - the board's DOGS (+100 on, moneyline)", [r for r in rs if tier(r["u"]) == t and not r["early"] and r["market"] == "ml" and r["odds"] >= 100])
        show(f"   {t} - the early box", [r for r in rs if tier(r["u"]) == t and r["early"]])

two = [r for r in ROWS if tier(r["u"]) == "2u+"]
print(f"\n==== EVERY 2u+ PLAY SINCE 10/25 ({len(two)})")
print("  date        units  play                         kind                              ⭐  score  read  own%  mkt%  close  beat  result")
for r in sorted(two, key=lambda r: r["date"]):
    f = lambda v, s="{:5.1f}": s.format(v) if v is not None else "    -"
    print(f"  {r['date']}  {r['u']:4.1f}  {(r['team'] + ' ' + ('%+d' % r['odds']))[:27]:27s}  {r['kind'][:32]:32s}  {'⭐' if r['best'] else '  '} {f(r['score'])} {f(r['read'])} "
          f"{f(100 * r['own'] if r['own'] else None)} {f(100 * r['mkt'] if r['mkt'] else None)}  {('%+d' % r['cl']) if r['cl'] is not None and r['market'] == 'ml' else '    -':>5s} {f(r['beat'], '{:+5.1f}')}  "
          f"{'WON ' if r['won'] else 'LOST'} {r['net']:+5.2f}u  {r['score_line']}")
print("\n==== THE 2u+ TIER BY KIND, SINCE 10/25")
by = defaultdict(list)
for r in two:
    by[r["kind"]].append(r)
for k, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
    show(k, v)
show("the ⭐ at 2u+", [r for r in two if r["best"]])
show("2u+ not the ⭐", [r for r in two if not r["best"]])
show("2u+ hockey", [r for r in two if r["lg"] == "nhl"])
show("2u+ college hoops", [r for r in two if r["lg"] == "ncaab"])
show("2u+ football", [r for r in two if r["lg"] in ("nfl", "ncaaf")])
show("2u+ NBA", [r for r in two if r["lg"] == "nba"])
print("\n==== THE 2u+ TIER BY HALF-MONTH")
for lo, hi in (("2026-10-25", "2026-11-08"), ("2026-11-09", "2026-11-23"), ("2026-11-24", "2026-12-02"), ("2026-12-03", "2026-12-16")):
    show(f"{lo[5:]} -> {hi[5:]}", [r for r in two if lo <= r["date"] <= hi])
print("\n==== THE 1u TIER BY KIND, SINCE 10/25")
by = defaultdict(list)
for r in ROWS:
    if tier(r["u"]) == "1u-1.5u":
        by[r["kind"]].append(r)
for k, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
    show(k, v)
print("\n==== 12/3 -> 12/16: EVERY PLAY AT 1u OR MORE")
for r in sorted(ROWS, key=lambda r: r["date"]):
    if "2026-12-03" <= r["date"] <= "2026-12-16" and r["u"] >= 1:
        print(f"  {r['date']}  {r['u']:3.1f}u  {(r['team'] + ' ' + ('%+d' % r['odds'])):26s} {r['kind'][:34]:34s} {'⭐' if r['best'] else '  '} close {('%+d' % r['cl']) if r['cl'] is not None and r['market'] == 'ml' else '-':>5s} "
              f"{'WON ' if r['won'] else 'LOST'} {r['net']:+5.2f}u  {r['score_line']}")
# the coin-flip test the owner asked for: is "2u loses, 1u wins" a real gap?
print("\n==== 2u+ AGAINST 1u, THE SAME TEST: wins minus what the close expected, a play")
for lo, hi, nm in ((FROM, "2099", "since 10/25"), ("2026-12-03", "2026-12-16", "12/3 -> 12/16")):
    for t in ("½u", "1u-1.5u", "2u+"):
        rs = [r for r in ROWS if lo <= r["date"] <= hi and tier(r["u"]) == t and r["c"] is not None]
        if rs:
            d = sum(r["won"] - r["c"] for r in rs)
            se = math.sqrt(sum(r["c"] * (1 - r["c"]) for r in rs))
            print(f"  {nm:14s} {t:8s} n {len(rs):3d}  wins over the close's count {d:+5.1f} (one standard error is {se:.1f})")
