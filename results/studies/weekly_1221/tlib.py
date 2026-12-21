"""12/21 - THE WEEKLY SIZING + EDGES REVIEW - the shared rig.
best_1122's board (money_1117's R3L: the board TODAY's code builds, every board day 2023-10 -> 2026-11-29 at the closing
price, the live post's shape) - the rows RE-BUILT this week on today's code (results/studies/weekly_1221/run_board.sh ->
~/.cache/d503_dogs1117/rows, never the repo) - 12/7: the SAME rows as 11/30 and 12/1, NOT re-built (the weights added
12/1-12/6 are half-weights of 1 point on a dog score and are not on a row) - with TODAY's sizes on it:
  - the 💎 hockey max play 2u (11/25 - the rig's "3u" rows; the 36-hour "rested" rule of 11/30 is not on a replay row);
  - the ⭐ the way mark_best makes it today: the BIGGEST play of the day's pool (the 💎 first, then the size, then the
    edge on the read, then the kind - 11/22), NO lift to 1u (11/24), 2u when it sits on a Lock / a Dog of the Day / a
    Dog of the Day ONLY (12/1 - best_2u_kinds), at +150 or shorter, never a floor play (11/17 - best_2u_ok), and NO ⭐ when another
    play on the board is bigger than the ⭐ would be (11/24);
  - 12/21: the 12/18 hoops sizes in (dogs_1217: every college hoops slot dog at a read of 4+ and the hoops gap play 1u).
  The rows are still the 11/30 ones (2023-10 -> 2026-11-29); the 12/17 chunk (11/30 -> 12/15) is read through
  dogs_1217/xlib.py where a study needs this season. The spread stack and the college max play are not on these rows -
  the stack has its own replay (daily_1217/funnel7.py rows).
One row = one unit play: r["u0"] its own size, r["u"] the size it carries today (the ⭐'s 2u in), r["star"], r["max"].
Train = to 2025-06-30, held out = 2025-07-01 -> 2026-10-12 (the later half - not a clean blind test), the rig's own
live weeks (10/13 on) apart."""
import math
import os
import random
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "best_1122"))
import blib as B  # noqa: E402

M, D = B.M, B.D
half, season, flat = B.half, B.season, B.flat
P, ALL, POOL, DAYS = B.P, B.ALL, B.POOL, B.DAYS
YEARS = 3.03                      # 2023-10-01 -> 2026-10-12 (train + held), the same as profit_1117

for _r in P:
    _r["max"] = _r["u0"] >= 3
    if _r["max"]:
        _r["u0"] = 2.0
    if _r["league"] == "ncaab" and _r["kind"] in ("ncaabplay", "gap") and _r["u0"] >= 2:
        _r["u0"] = 1.0                      # 12/18 (dogs_1217): every hoops slot dog at a read of 4+ and the hoops gap play 1u
    _r["u"], _r["star"] = _r["u0"], False


def k(r):
    return r["k"].rsplit(" (", 1)[0]


def raise_ok(r):
    """sports.best_2u_ok on a replay row"""
    if r["odds"] > 150 or r["kind"] in ("floor", "nbafloor"):
        return False
    return r["kind"] in ("lock", "dog")          # 12/1: a Lock / a Dog of the Day only (sports.BEST_2U_KINDS_FROM)


def star_key(r):
    return (0 if r["max"] else 1, -r["u0"], -M.margin(r), M.RANK.get(r["kind"], 9))


STAR = {}
NO_STAR = []
for _d in DAYS:
    _pl = POOL.get(_d) or []
    if not _pl:
        continue
    _b = min(_pl, key=star_key)
    _u = max(_b["u0"], 2.0) if raise_ok(_b) else _b["u0"]
    if any(x is not _b and x["u0"] > _u + 1e-9 for x in ALL[_d]):
        NO_STAR.append(_d)
        continue
    _b["star"], _b["u"] = True, _u
    STAR[_d] = _b
NL = [r for r in P if half(r["date"]) != "live"]
RAISED = [r for r in STAR.values() if r["u"] > r["u0"] + 1e-9]


def tier(u):
    return "½u" if u < 0.75 else "1u" if u < 1.25 else "2u" if u < 2.25 else "3u"


def band(o):
    return "fav -150..-101" if o < 100 else "+100..+150" if o <= 150 else "+151..+199" if o < 200 else "+200..+350"


def st(rs, units=None, pts=0.0):
    n = len(rs)
    if not n:
        return None
    w = sum(r["result"] == "won" for r in rs)
    us = [(units(r) if units else 1.0) for r in rs]
    net = sum(u * D.flat(r, pts) for r, u in zip(rs, us))
    bev = sum(1 / r["dec"] for r in rs)
    var = sum(1 / r["dec"] * (1 - 1 / r["dec"]) for r in rs)
    return dict(n=n, w=w, net=net, risk=sum(us), roi=100 * net / sum(us), z=(w - bev) / math.sqrt(var) if var else 0.0, exp=bev)


def s(o):
    return f"{o['w']:4d}-{o['n'] - o['w']:<4d} {o['roi']:+6.1f}%" if o else "   -              "


def line(name, rs, w=46, units=None, say=print):
    """train + held: record, flat ROI (or on `units`), z against the prices, each half, seasons up, a point worse."""
    nl = [r for r in rs if half(r["date"]) != "live"]
    a = st(nl, units)
    if not a:
        return None
    t, h = st([r for r in nl if half(r["date"]) == "train"], units), st([r for r in nl if half(r["date"]) == "held"], units)
    lv = st([r for r in rs if half(r["date"]) == "live"], units)
    seas = defaultdict(float)
    for r in nl:
        seas[season(r["date"])] += (units(r) if units else 1.0) * flat(r)
    w1 = st(nl, units, 1.0)
    say(f"  {name:{w}s} {s(a)} z {a['z']:+5.2f} | train {s(t)} | HELD {s(h)} | up {sum(v > 0 for v in seas.values())}/{len(seas)}"
        f" | 1pt worse {w1['roi']:+6.1f}% | replay-live {s(lv).strip() if lv else '-'}")
    return dict(all=a, train=t, held=h, up=sum(v > 0 for v in seas.values()), ns=len(seas), w1=w1)


def placebo(rs, pool, draws=2000, seed=1130):
    """how many of 2,000 random same-size draws from `pool` (train + held) do as well, flat"""
    rs = [r for r in rs if half(r["date"]) != "live"]
    pool = [r for r in pool if half(r["date"]) != "live"]
    n = len(rs)
    if n < 5 or len(pool) <= n:
        return None
    mine = sum(flat(r) for r in rs) / n
    fl = [flat(r) for r in pool]
    rnd = random.Random(seed)
    return sum(1 for _ in range(draws) if sum(rnd.sample(fl, n)) / n >= mine - 1e-9)


def worst(per):
    return D.worst(per)


def board(units):
    """the whole board on a size rule: units / year, ROI, halves, the worst stretch, seasons up"""
    per, seas = defaultdict(float), defaultdict(float)
    t = defaultdict(lambda: [0.0, 0.0])
    for r in P:
        u = units(r)
        h = half(r["date"])
        t[h][0] += u * flat(r)
        t[h][1] += u
        if h != "live":
            per[r["date"]] += u * flat(r)
            seas[season(r["date"])] += u * flat(r)
    net, risk = t["train"][0] + t["held"][0], t["train"][1] + t["held"][1]
    return dict(net=net, risk=risk, roi=100 * net / risk, tr=t["train"], he=t["held"], lv=t["live"], dd=worst(per),
                up=sum(v > 0 for v in seas.values()), ns=len(seas), seas=dict(seas))


def brow(name, o, base=None, w=58):
    out = (f"  {name:{w}s} {o['net'] / YEARS:+6.1f}u/yr ({o['net']:+6.1f}u on {o['risk']:6.1f}u) ROI {o['roi']:+5.1f}% | train {o['tr'][0]:+6.1f}u "
           f"{M.roi(*o['tr']):+5.1f}% | held {o['he'][0]:+6.1f}u {M.roi(*o['he']):+5.1f}% | worst stretch {o['dd']:+6.1f}u | up {o['up']}/{o['ns']}")
    if base:
        out += f" | vs today {(o['net'] - base['net']) / YEARS:+5.1f}u/yr, worst x{o['dd'] / base['dd']:.2f}"
    return out
