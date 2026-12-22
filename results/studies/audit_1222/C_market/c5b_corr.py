"""C5b - the night's plays swinging together (c5 (c): 1.40x, 35 of 2,000): is it the same game bet twice, a hot / cold
stretch, or the night itself? One pick a game; then the placebo deals results only inside the same 14-day block (so a
hot month can't pass for a night's plays moving together); then by month.
python results/studies/audit_1222/C_market/c5b_corr.py"""
import json
import os
import random
from collections import defaultdict

import clib as c

say = c.Out("c5b_corr.out")
J = [j for j in json.load(open(os.path.join(c.DATA, "pick_journal.json")))
     if not j.get("lean") and j.get("result") in ("won", "lost") and j.get("units")]
dup = defaultdict(list)
for j in J:
    dup[(j["date"], j["game_id"])].append(j)
say(f"graded unit picks {len(J)}; games bet more than once the same day: {sum(1 for v in dup.values() if len(v) > 1)} "
    f"({sum(len(v) for v in dup.values() if len(v) > 1)} picks)")
one = [v[0] for v in dup.values()]


def build(js):
    d = defaultdict(list)
    for j in js:
        d[j["date"]].append((1 if j["result"] == "won" else 0, j.get("price_says") or c.imp(j["odds"]), j["date"]))
    return d


def disp(dd, k=3):
    z2 = []
    for v in dd.values():
        if len(v) < k:
            continue
        e = sum(x[1] for x in v)
        var = sum(x[1] * (1 - x[1]) for x in v)
        z2.append((sum(x[0] for x in v) - e) ** 2 / var)
    return len(z2), (sum(z2) / len(z2) if z2 else float("nan"))


def placebo(js, block=None, n=2000):
    days = build(js)
    real = disp(days)[1]
    rnd = random.Random(3)
    keys = sorted(days)
    groups = defaultdict(list)
    for i, k in enumerate(keys):
        groups[(i // block) if block else 0].append(k)
    hit = 0
    for _ in range(n):
        dd = {}
        for ks in groups.values():
            pool = [x for k in ks for x in days[k]]
            rnd.shuffle(pool)
            i = 0
            for k in ks:
                dd[k] = pool[i:i + len(days[k])]
                i += len(days[k])
        if disp(dd)[1] >= real:
            hit += 1
    return disp(days), hit


for nm, js in (("every pick", J), ("one pick a game", one),
               ("one a game, October", [j for j in one if j["date"][5:7] == "10"]),
               ("one a game, November", [j for j in one if j["date"][5:7] == "11"]),
               ("one a game, December", [j for j in one if j["date"][5:7] == "12"])):
    (n, d), h = placebo(js)
    (_, _), hb = placebo(js, block=10)
    say(f"  {nm:24s} {n} days with 3+: {d:.2f}x independent; dealt to random days as big {h} of 2,000; dealt inside "
        f"10-board-day blocks {hb} of 2,000")
# the worst and best days
days = build(one)
tab = []
for k, v in days.items():
    if len(v) >= 4:
        e = sum(x[1] for x in v)
        tab.append((sum(x[0] for x in v) - e, k, sum(x[0] for x in v), len(v), e))
tab.sort()
say("  the days furthest under / over (one a game, 4+ picks): " + "; ".join(f"{k} {w}-{n - w} (expected {e:.1f})" for _, k, w, n, e in tab[:5] + tab[-4:]))
# same-league nights: college hoops unit picks on one night
say.save()

# ---- the same on the replay board (today's code, 2023-10 .. 2026-12-15, the close) and on the stack pool
import glob
say = c.Out("c5b_replay.out")
rows, seen = [], set()
for f in sorted(glob.glob(os.path.expanduser("~/.cache/d503_dogs1117/rows/f?0.jsonl"))) + [os.path.expanduser("~/.cache/d503_dogs1217/fE0.jsonl")]:
    for ln in open(f):
        r = json.loads(ln)
        k = (r["gid"], r["side"], r["market"])
        if k in seen or r.get("result") not in ("won", "lost") or not r.get("kind"):
            continue
        seen.add(k)
        rows.append({"date": r["date"], "result": r["result"], "odds": r["odds"], "price_says": None, "league": r["league"], "units": 1})
say(f"THE REPLAY BOARD's picks: {len(rows)}")
for nm, js in (("every replay pick", rows), ("college hoops picks", [r for r in rows if r["league"] == "ncaab"]),
               ("hockey picks", [r for r in rows if r["league"] == "nhl"]), ("NBA picks", [r for r in rows if r["league"] == "nba"])):
    (n, d), h = placebo(js)
    say(f"  {nm:24s} {n} days with 3+: {d:.2f}x independent; dealt to random days as big {h} of 2,000")
pool = []
for f in sorted(glob.glob(os.path.expanduser("~/.cache/d503_daily1217/rows/s?.jsonl"))):
    for ln in open(f):
        r = json.loads(ln)
        if r.get("result") in ("won", "lost") and r.get("line") is not None and (r.get("spread_stack") or 0) >= 0.05 - 1e-9:
            pool.append({"date": r["date"], "result": r["result"], "odds": r["odds"], "price_says": 0.5, "units": 1})
(n, d), h = placebo(pool)
say(f"  the stack pool (cover chance 50%)   {n} days with 3+: {d:.2f}x independent; dealt to random days as big {h} of 2,000")
say.save()
