"""C5 - WHAT THE VIG COSTS BY KIND, AND DO A NIGHT'S PLAYS WIN AND LOSE TOGETHER?
(a) the two-way juice on the market each live unit pick was bet into (the tape at the post), by kind - and the share of it
    our side pays (a book loads more of its margin on the long side; the "fair" price here is the plain no-vig split, so
    the long-side load shows up as dogs running under their no-vig chance in (b)).
(b) the replay candidates 2023-26 (the close): every side by league and price band - wins against the no-vig count and
    flat ROI: where the vig is cheapest and dearest for a blind bettor in the bands the engine bets.
(c) live: per day with 3+ graded unit picks, the spread of the day's result against what independent bets would give
    (the picks' own no-vig chances) - are a night's plays one bet?
python results/studies/audit_1222/C_market/c5_vig_corr.py"""
import glob
import json
import math
import os
import random
from collections import defaultdict

import clib as c

say = c.Out("c5_vig_corr.out")
R = json.load(open(os.path.join(c.HERE, "c1_rows.json")))
TP = c.tape()
J = {(j["date"], j["team"]): j for j in json.load(open(os.path.join(c.DATA, "pick_journal.json")))}
say("(a) THE JUICE ON THE MARKET WE BET INTO (live unit picks, the tape at the post)")
g = defaultdict(list)
for r in R:
    j = J.get((r["date"], r["team"]))
    if not j or j["game_id"] not in TP:
        continue
    row = c.at(TP[j["game_id"]], r["posted"], "h" if r["market"] == "ml" else "sp")
    if not row:
        continue
    if r["market"] == "ml":
        h = c.hold(row["h"], row["a"])
    else:
        spo = row.get("spo")
        if not spo or None in spo:
            continue
        h = c.hold(*spo)
    g[r["lab"]].append((h, j["units"]))
    g["ALL"].append((h, j["units"]))
for k in sorted(g):
    v = g[k]
    if len(v) < 5:
        continue
    say(f"  {k:26s} n {len(v):3d}: two-way juice {sum(x[0] for x in v) / len(v) * 100:.2f}% "
        f"(a blind bettor's cost about {sum(x[0] for x in v) / len(v) * 50:.1f}% a bet); units-weighted {sum(x[0] * x[1] for x in v) / sum(x[1] for x in v) * 100:.2f}%")

say("")
say("(b) EVERY replay candidate 2023-26 at the close, by league and price band: wins vs the no-vig count, flat ROI, the juice")
rows, seen = [], set()
for f in sorted(glob.glob(os.path.expanduser("~/.cache/d503_dogs1117/rows/f?0.jsonl"))) + [os.path.expanduser("~/.cache/d503_dogs1217/fE0.jsonl")]:
    for ln in open(f):
        r = json.loads(ln)
        k = (r["gid"], r["side"], r["market"])
        if k in seen or r.get("result") not in ("won", "lost") or r["market"] != "ml":
            continue
        seen.add(k)
        try:
            h, a = float(r["ml_home"]), float(r["ml_away"])
        except Exception:
            continue
        if not h or not a:
            continue
        me, op = (h, a) if r["side"] == "home" else (a, h)
        r["nv"] = c.novig(me, op)
        r["hold"] = c.hold(h, a)
        r["pf"] = (c.dec(me) - 1) if r["result"] == "won" else -1.0
        r["o"] = me
        rows.append(r)
BANDS = (("fav -150..-101", -150, -101), ("dog +100..+150", 100, 150), ("dog +151..+199", 151, 199), ("dog +200..+350", 200, 350))
for lg in ("nhl", "nba", "ncaab", "nfl", "ncaaf"):
    for nm, lo, hi in BANDS:
        rs = [r for r in rows if r["league"] == lg and lo <= r["o"] <= hi]
        if len(rs) < 100:
            continue
        w = sum(1 for r in rs if r["pf"] > 0)
        e = sum(r["nv"] for r in rs)
        sd = math.sqrt(sum(r["nv"] * (1 - r["nv"]) for r in rs))
        say(f"  {lg:6s} {nm:16s} n {len(rs):5d}: won {w} where the no-vig price says {e:.1f} (z {(w - e) / sd:+.1f}); flat "
            f"{sum(r['pf'] for r in rs) / len(rs) * 100:+.1f}%; two-way juice {sum(r['hold'] for r in rs) / len(rs) * 100:.2f}%")

say("")
say("(c) DO A NIGHT'S PLAYS WIN AND LOSE TOGETHER? (live, days with 3+ graded unit picks)")
days = defaultdict(list)
for r in R:
    j = J.get((r["date"], r["team"]))
    if not j:
        continue
    p = j.get("price_says") or c.imp(j["odds"])
    days[r["date"]].append((1 if r["won"] else 0, p, j["league"], j["market"]))


def disp(dd):
    z2 = []
    for d, v in dd.items():
        if len(v) < 3:
            continue
        e = sum(x[1] for x in v)
        var = sum(x[1] * (1 - x[1]) for x in v)
        z2.append((sum(x[0] for x in v) - e) ** 2 / var)
    return len(z2), (sum(z2) / len(z2) if z2 else float("nan"))


n, d = disp(days)
say(f"  every unit pick: {n} days; the day's wins swing {d:.2f}x what independent bets would (1.00 = independent; a ratio well over 1 = a night's plays move together)")
for lg in ("ncaab", "nhl"):
    dd = defaultdict(list)
    for k, v in days.items():
        dd[k] = [x for x in v if x[2] == lg]
    n, d = disp(dd)
    say(f"  {lg} picks only: {n} days, {d:.2f}x")
dd = defaultdict(list)
for k, v in days.items():
    dd[k] = [x for x in v if x[3] == "spread"]
n, d = disp(dd)
say(f"  the spread stack plays only: {n} days, {d:.2f}x")
# a placebo: shuffle the results' days
rnd = random.Random(5)
allp = [x for v in days.values() for x in v]
sizes = [len(v) for v in days.values()]
real = disp(days)[1]
hit = 0
for _ in range(2000):
    rnd.shuffle(allp)
    i, dd = 0, {}
    for k, s in enumerate(sizes):
        dd[k] = allp[i:i + s]
        i += s
    if disp(dd)[1] >= real:
        hit += 1
say(f"  the same picks dealt to random days swing as much {hit} of 2,000 times")
say.save()
