"""C3 - THE SPREAD STACK PLAY: WHEN IS ITS NUMBER BEST, AND IS IT A MONEYLINE AT SMALL NUMBERS?
Rows: the 12/17 replay of the stack play on today's code (~/.cache/d503_daily1217/rows - every college hoops spread side
2021-22 .. 12/16/2026 with its stack, the closing number and both moneylines, ESPN's opening moneyline).
 (a) this season's pool (stack +0.05 or more, every side - not only the 3 / 6 a night that post) joined to OUR line tape:
     the number at the tape's first look, at 8 AM Pacific (16:00Z; 15:00Z before the clocks changed 11/1), at the close.
 (b) every season: the MONEYLINE's open -> close on the pool's sides (does the market come to the stack's side?) -
     the only path the history holds (no opening spread on file).
 (c) the pool at small numbers: the spread bet vs the same side's moneyline (the close, both at their own prices).
 (d) the pool by the closing number's landing spots (hoops key numbers) and by the juice.
A = seasons to 2024-25, B = 2025-26 + this season (the stack's weights saw 2018-25: B is the clean half).
python results/studies/audit_1222/C_market/c3_stack_path.py"""
import glob
import json
import os
import random
from collections import defaultdict
from datetime import timedelta

import clib as c

say = c.Out("c3_stack_path.out")
rows, seen = [], set()
for f in sorted(glob.glob(os.path.expanduser("~/.cache/d503_daily1217/rows/s?.jsonl"))):
    for ln in open(f):
        if not ln.strip():
            continue
        r = json.loads(ln)
        k = (r["gid"], r["side"])
        if k in seen or r.get("result") not in ("won", "lost") or r.get("line") is None:
            continue
        seen.add(k)
        r["won"] = r["result"] == "won"
        r["pf"] = (r["dec"] - 1) if r["won"] else -1.0
        r["s"] = int(r["date"][:4]) + (1 if r["date"][5:7] >= "07" else 0)
        r["h"] = "A" if r["s"] <= 2025 else "B"
        r["stack"] = r.get("spread_stack") or 0.0
        try:
            r["margin"] = (float(r["hs"]) - float(r["as"])) * (1 if r["side"] == "home" else -1)
        except Exception:
            r["margin"] = None
        rows.append(r)
pool = [r for r in rows if r["stack"] >= 0.05 - 1e-9]
say(f"spread sides {len(rows)}; the play pool (stack +0.05 or more) {len(pool)}: {c.fmt([r['pf'] for r in pool])}")
for h in "AB":
    say(f"  half {h}: {c.fmt([r['pf'] for r in pool if r['h'] == h])}")
by = defaultdict(list)
for r in rows:
    by[r["gid"]].append(r)

# ---------- (a) this season on the tape
TP = c.tape()
say("")
say("(a) THIS SEASON'S POOL ON OUR LINE TAPE (the number for OUR side; + pts = a better number for us than the close)")
cur = [r for r in pool if r["date"] >= "2026-11-01" and r["gid"] in TP]


def ours(row, side):
    return float(row["sp"]) if side == "home" else -float(row["sp"])


def cover(line, margin):
    v = margin + line
    return 1.0 if v > 0 else 0.0 if v < 0 else 0.5


recs = []
for r in cur:
    tr = TP[r["gid"]]
    start = r["start"]
    op, cl = c.first(tr, "sp"), c.close(tr, "sp")
    # 8 AM Pacific on the game's Pacific day
    d = (c.T(start) - timedelta(hours=8)).strftime("%Y-%m-%d")
    am = c.at(tr, d + "T16:10Z", "sp")
    eve = c.at(tr, c.iso(c.T(d + "T16:00Z") - timedelta(hours=10)), "sp")     # 10 PM Pacific the night before
    if not (op and cl) or r["margin"] is None:
        continue
    x = dict(r=r, open=ours(op, r["side"]), close=ours(cl, r["side"]), am=ours(am, r["side"]) if am else None,
             eve=ours(eve, r["side"]) if eve else None, t_open=op["t"],
             lead_h=(c.T(d + "T16:00Z") - c.T(op["t"])).total_seconds() / 3600)
    recs.append(x)
say(f"pool sides this season with a tape: {len(recs)}; with a number already up at 8 AM: {sum(1 for x in recs if x['am'] is not None)}; "
    f"up by 10 PM the night before: {sum(1 for x in recs if x['eve'] is not None)}")
A = [x for x in recs if x["am"] is not None]


def avg(v):
    return sum(v) / len(v) if v else float("nan")


def path(xs, nm):
    if not xs:
        return
    o = [x["open"] - x["close"] for x in xs]
    a = [x["am"] - x["close"] for x in xs]
    oa = [x["open"] - x["am"] for x in xs]
    co = [cover(x["open"], x["r"]["margin"]) for x in xs]
    ca = [cover(x["am"], x["r"]["margin"]) for x in xs]
    cc = [cover(x["close"], x["r"]["margin"]) for x in xs]
    say(f"  {nm:34s} n {len(xs):3d} | open vs 8AM {avg(oa):+.2f} (better {sum(1 for v in oa if v > 0)} / same "
        f"{sum(1 for v in oa if v == 0)} / worse {sum(1 for v in oa if v < 0)}) | 8AM vs close {avg(a):+.2f} "
        f"(better {sum(1 for v in a if v > 0)} / worse {sum(1 for v in a if v < 0)}) | open vs close {avg(o):+.2f} | "
        f"covered at open {avg(co) * 100:.1f}%, 8AM {avg(ca) * 100:.1f}%, close {avg(cc) * 100:.1f}%")


path(A, "the pool, a number up at 8 AM")
path([x for x in A if x["lead_h"] >= 6], "  first look 6h+ before 8 AM")
path([x for x in A if x["lead_h"] < 6], "  first look inside 6h of 8 AM")
path([x for x in A if x["r"]["line"] < 0], "  laying points")
path([x for x in A if x["r"]["line"] > 0], "  getting points")
path([x for x in A if x["r"]["stack"] >= 0.07], "  stack +0.07 or more")
path([x for x in A if x["r"]["date"] < "2026-12-01"], "  November")
path([x for x in A if x["r"]["date"] >= "2026-12-01"], "  December")
E2 = [x for x in recs if x["eve"] is not None and x["am"] is not None]
if E2:
    ev = [x["eve"] - x["am"] for x in E2]
    say(f"  10 PM the night before vs 8 AM: {avg(ev):+.2f} pts on {len(E2)} (better {sum(1 for v in ev if v > 0)} / same "
        f"{sum(1 for v in ev if v == 0)} / worse {sum(1 for v in ev if v < 0)}); covered at the 10 PM number "
        f"{avg([cover(x['eve'], x['r']['margin']) for x in E2]) * 100:.1f}% vs the 8 AM number "
        f"{avg([cover(x['am'], x['r']['margin']) for x in E2]) * 100:.1f}%")
# the control: every NON-pool side this season the same way (is it the stack, or every number drifting?)
ctrl = []
for r in rows:
    if r["date"] < "2026-11-01" or r["gid"] not in TP or r["stack"] >= 0.05 - 1e-9 or r["margin"] is None:
        continue
    tr = TP[r["gid"]]
    op, cl = c.first(tr, "sp"), c.close(tr, "sp")
    d = (c.T(r["start"]) - timedelta(hours=8)).strftime("%Y-%m-%d")
    am = c.at(tr, d + "T16:10Z", "sp")
    if op and cl and am:
        ctrl.append(dict(r=r, open=ours(op, r["side"]), close=ours(cl, r["side"]), am=ours(am, r["side"]),
                         lead_h=(c.T(d + "T16:00Z") - c.T(op["t"])).total_seconds() / 3600))
path(ctrl, "CONTROL: every non-pool side")
path([x for x in ctrl if x["r"]["stack"] <= -0.05 + 1e-9], "CONTROL: stack -0.05 or worse")
for lo, hi in ((0.03, 0.05), (0.05, 0.06), (0.06, 0.08), (0.08, 9)):
    path([x for x in recs + ctrl if x.get("am") is not None and lo - 1e-9 <= x["r"]["stack"] < hi - 1e-9],
         f"stack {lo:+.2f} .. {hi:+.2f}")
# how much of the move had happened by when
say("  how early is the first look? hours before 8 AM: " + ", ".join(
    f"{q}%: {sorted(x['lead_h'] for x in A)[int(len(A) * q / 100)]:.0f}h" for q in (10, 25, 50, 75, 90)) if A else "")

# ---------- (b) the moneyline path, every season
say("")
say("(b) EVERY SEASON - the MONEYLINE open -> close on the pool's sides (no-vig points, + = the market came to our side)")


def mlmv(r):
    try:
        h, a, ho, ao = float(r["ml_home"]), float(r["ml_away"]), float(r["ml_home_open"]), float(r["ml_away_open"])
        if not (h and a and ho and ao):
            return None
    except Exception:
        return None
    if max(abs(h), abs(a), abs(ho), abs(ao)) > 1500:
        return None
    me = r["side"] == "home"
    return ((c.novig(h, a) if me else c.novig(a, h)) - (c.novig(ho, ao) if me else c.novig(ao, ho))) * 100


for nm, rs in (("the pool", pool), ("  half A", [r for r in pool if r["h"] == "A"]), ("  half B", [r for r in pool if r["h"] == "B"]),
               ("every other side", [r for r in rows if r["stack"] < 0.05 - 1e-9]),
               ("stack -0.05 or worse", [r for r in rows if r["stack"] <= -0.05 + 1e-9])):
    v = [m for m in (mlmv(r) for r in rs) if m is not None]
    n, m, z = c.stat(v)
    say(f"  {nm:22s} {m:+.2f} pts on {n} (t {z:+.1f}); came to us 1+ {sum(1 for x in v if x >= 1)}, ran 1+ {sum(1 for x in v if x <= -1)}")
say("  the pool's ATS record by what the moneyline did (the bet is the closing number - the move is done when it is made):")
for h in ("AB", "A", "B"):
    g = defaultdict(list)
    for r in pool:
        if r["h"] not in h:
            continue
        m = mlmv(r)
        if m is None:
            continue
        g["against 1+" if m <= -1 else "toward 1+" if m >= 1 else "flat"].append(r["pf"])
    say(f"    {h:2s} " + " | ".join(f"{k}: {c.fmt(g[k])}" for k in ("against 1+", "flat", "toward 1+")))

# ---------- (c) spread vs moneyline at small numbers
say("")
say("(c) THE POOL AT SMALL NUMBERS - the spread bet vs the SAME side's closing moneyline")


def mlpf(r):
    try:
        o = float(r["ml_home"] if r["side"] == "home" else r["ml_away"])
    except Exception:
        return None
    if not o or r["margin"] is None or r["margin"] == 0:
        return None
    return (c.dec(o) - 1) if r["margin"] > 0 else -1.0


for lo, hi, nm in ((0.5, 1.5, "laying 0.5-1.5"), (2, 3, "laying 2-3"), (3.5, 4.5, "laying 3.5-4.5"), (5, 7, "laying 5-7"),
                   (-1.5, -0.5, "getting 0.5-1.5"), (-3, -2, "getting 2-3"), (-4.5, -3.5, "getting 3.5-4.5"),
                   (-7, -5, "getting 5-7")):
    for h in ("AB", "A", "B"):
        rs = [r for r in pool if lo <= -r["line"] <= hi and r["h"] in h]
        m = [(r["pf"], mlpf(r)) for r in rs]
        m = [x for x in m if x[1] is not None]
        if not m:
            continue
        say(f"  {nm:16s} {h:2s} spread: {c.fmt([x[0] for x in m])} | moneyline: {c.fmt([x[1] for x in m])}")
# all sides (not the pool): the price of the two ways to bet a small number
say("  EVERY side (pool or not), the same two bets - what the vig costs each way:")
for lo, hi, nm in ((0.5, 1.5, "laying 0.5-1.5"), (2, 3, "laying 2-3"), (-1.5, -0.5, "getting 0.5-1.5"), (-3, -2, "getting 2-3"),
                   (-4.5, -3.5, "getting 3.5-4.5"), (-7, -5, "getting 5-7"), (-12, -7.5, "getting 7.5-12")):
    rs = [r for r in rows if lo <= -r["line"] <= hi]
    m = [(r["pf"], mlpf(r)) for r in rs]
    m = [x for x in m if x[1] is not None]
    say(f"  {nm:16s}    spread: {c.fmt([x[0] for x in m])} | moneyline: {c.fmt([x[1] for x in m])}")

# ---------- (d) landing spots + juice
say("")
say("(d) HOOPS KEY NUMBERS - how often a college game lands exactly on the favorite's margin (all games in the rows)")
fav = [r for r in rows if r["line"] < 0 and r["margin"] is not None]
tot = len(fav)
cnt = defaultdict(int)
for r in fav:
    cnt[int(r["margin"])] += 1
say("  favorite wins by exactly: " + ", ".join(f"{k}: {cnt[k] / tot * 100:.1f}%" for k in range(1, 13)))
say("  (pushes are not in the rows - a pushed spread was never graded won / lost)")
say("  the pool by where its number sits:")
for nm, fn in (("on a whole number", lambda L: L == int(L)), ("on a half", lambda L: L != int(L)),
               ("laying 1.5 / 2.5 / 3.5 (hook past 1, 2, 3)", lambda L: L in (-1.5, -2.5, -3.5)),
               ("getting 1.5 / 2.5 / 3.5", lambda L: L in (1.5, 2.5, 3.5))):
    for h in ("AB", "A", "B"):
        say(f"    {nm:42s} {h:2s} {c.fmt([r['pf'] for r in pool if fn(r['line']) and r['h'] in h])}")
say("  the pool by its juice (the 11/11 watch: worse than -112):")
for nm, fn in (("-108 or cheaper", lambda o: o >= -108), ("-109..-112", lambda o: -112 <= o <= -109), ("-113..-118", lambda o: -118 <= o <= -113),
               ("-119 or worse", lambda o: o <= -119)):
    for h in ("AB", "A", "B"):
        say(f"    {nm:42s} {h:2s} {c.fmt([r['pf'] for r in pool if fn(r['odds']) and r['h'] in h])}")
say.save()

# ---------- (e) what a point is worth on the pool, and the test of the tape's move
say = c.Out("c3_stack_path_e.out")
say("(e) WHAT A BETTER NUMBER IS WORTH ON THE POOL (the pool's own final margins; a push = half; at -110)")
for h in ("AB", "A", "B"):
    rs = [r for r in pool if r["h"] in h and r["margin"] is not None]
    out = []
    for d in (-1.0, -0.5, 0.0, 0.5, 1.0, 1.5):
        cv = sum(cover(r["line"] + d, r["margin"]) for r in rs) / len(rs)
        out.append(f"{d:+.1f} pt: {cv * 100:.1f}% ({(cv * 1.909 - 1) * 100:+.1f}%)")
    say(f"  {h:2s} n {len(rs)}: " + " | ".join(out))
rs = [r for r in rows if r["margin"] is not None]
out = []
for d in (-1.0, -0.5, 0.0, 0.5, 1.0):
    cv = sum(cover(r["line"] + d, r["margin"]) for r in rs) / len(rs)
    out.append(f"{d:+.1f} pt: {cv * 100:.2f}%")
say("  every side: " + " | ".join(out))
# signed test this season: the stack's sign x the number's move, pool + mirror, vs the control
sg = [(x["open"] - x["am"]) for x in A] + [-(x["open"] - x["am"]) for x in ctrl if x["r"]["stack"] <= -0.05 + 1e-9]
n, m, z = c.stat(sg)
say(f"  this season, the number open -> 8 AM in the stack's direction (pool + the mirror sides, signed): {m:+.2f} pts on {n} (t {z:+.1f})")
# one row a game (a game's two sides are one observation)
seen_g, sg2 = set(), []
for x in A + [y for y in ctrl if y["r"]["stack"] <= -0.05 + 1e-9]:
    if x["r"]["gid"] in seen_g:
        continue
    seen_g.add(x["r"]["gid"])
    sg2.append((x["open"] - x["am"]) * (1 if x["r"]["stack"] > 0 else -1))
n, m, z = c.stat(sg2)
say(f"  one row a game: {m:+.2f} pts on {n} games (t {z:+.1f}); moved our way {sum(1 for v in sg2 if v > 0)}, the other way {sum(1 for v in sg2 if v < 0)}, flat {sum(1 for v in sg2 if v == 0)}")
rnd = random.Random(11)
allmv = [x["open"] - x["am"] for x in ctrl]
hit = 0
for _ in range(2000):
    smp = [rnd.choice(allmv) * rnd.choice((1, -1)) for _ in range(len(sg2))]
    if sum(smp) / len(smp) >= m:
        hit += 1
say(f"  a random set of {len(sg2)} sides moved as far: {hit} of 2,000")
# the moneyline history, by season
say("  the moneyline's open -> close on the pool, by season: " + ", ".join(
    f"{s}: {c.stat([m_ for m_ in (mlmv(r) for r in pool if r['s'] == s) if m_ is not None])[1]:+.2f} on "
    f"{sum(1 for r in pool if r['s'] == s and mlmv(r) is not None)}" for s in sorted(set(r['s'] for r in pool))))
# the pool's moneyline at the OPEN vs the CLOSE (the only bet the history can price at the open)
say("  the pool's side on the MONEYLINE, ESPN's open vs the close (a price both ways, |price| <= 400):")
for h in ("AB", "A", "B"):
    o_, c_ = [], []
    for r in pool:
        if r["h"] not in h or r["margin"] is None or r["margin"] == 0:
            continue
        try:
            oc = float(r["ml_home"] if r["side"] == "home" else r["ml_away"])
            oo = float(r["ml_home_open"] if r["side"] == "home" else r["ml_away_open"])
        except Exception:
            continue
        if not oc or not oo or abs(oc) > 400 or abs(oo) > 400:
            continue
        w = r["margin"] > 0
        o_.append((c.dec(oo) - 1) if w else -1.0)
        c_.append((c.dec(oc) - 1) if w else -1.0)
    say(f"    {h:2s} at the open {c.fmt(o_)} | at the close {c.fmt(c_)}")
say.save()
