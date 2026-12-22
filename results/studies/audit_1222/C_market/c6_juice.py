"""C6 - THE STACK PLAY BY ITS JUICE (the 11/11 watch "priced worse than -112", due to be read at 50 live plays).
The 12/17 replay rows (the closing number at its own juice) + the 41 live plays. Cover RATE, not only ROI (a cheaper price
pays more by itself). Control: every non-pool side by the same juice bands. Placebo: the pool's juice labels dealt at random.
A = seasons to 2024-25, B = 2025-26 + this season.
python results/studies/audit_1222/C_market/c6_juice.py"""
import glob
import json
import os
import random
from collections import defaultdict

import clib as c

say = c.Out("c6_juice.out")
rows, seen = [], set()
for f in sorted(glob.glob(os.path.expanduser("~/.cache/d503_daily1217/rows/s?.jsonl"))):
    for ln in open(f):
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
        rows.append(r)
pool = [r for r in rows if r["stack"] >= 0.05 - 1e-9]
rest = [r for r in rows if r["stack"] < 0.05 - 1e-9]
BANDS = (("-107 or cheaper", -107, 999), ("-108..-109", -109, -108), ("-110", -110, -110), ("-111..-112", -112, -111),
         ("-113..-115", -115, -113), ("-116 or worse", -999, -116))


def tab(rs, nm):
    say(nm)
    for b, lo, hi in BANDS:
        out = []
        for h in ("AB", "A", "B"):
            v = [r for r in rs if lo <= r["odds"] <= hi and r["h"] in h]
            w = sum(1 for r in v if r["won"])
            out.append(f"{h}: {w}-{len(v) - w} {w / max(1, len(v)) * 100:.1f}% covered, {sum(r['pf'] for r in v) / max(1, len(v)) * 100:+.1f}%")
        say(f"  {b:16s} " + " | ".join(out))


tab(pool, "THE POOL (stack +0.05 or more) by the juice on its side")
tab(rest, "CONTROL - every other spread side")
say("by season, the pool at -109 or cheaper vs -111 or worse (cover %):")
for s in sorted(set(r["s"] for r in pool)):
    a = [r for r in pool if r["s"] == s and r["odds"] >= -109]
    b = [r for r in pool if r["s"] == s and r["odds"] <= -111]
    say(f"  {s}: cheap {sum(r['won'] for r in a)}-{len(a) - sum(r['won'] for r in a)} ({sum(r['won'] for r in a) / max(1, len(a)) * 100:.0f}%) | "
        f"dear {sum(r['won'] for r in b)}-{len(b) - sum(r['won'] for r in b)} ({sum(r['won'] for r in b) / max(1, len(b)) * 100:.0f}%)")
# placebo: the cover-rate gap cheap (-109 or better) minus dear (-111 or worse)
for h in ("AB", "A", "B"):
    v = [r for r in pool if r["h"] in h and (r["odds"] >= -109 or r["odds"] <= -111)]
    lab = [r["odds"] >= -109 for r in v]
    w = [r["won"] for r in v]
    def gap(lab):
        a = [x for x, l in zip(w, lab) if l]
        b = [x for x, l in zip(w, lab) if not l]
        return sum(a) / len(a) - sum(b) / len(b)
    real = gap(lab)
    rnd = random.Random(9)
    hit = 0
    for _ in range(2000):
        rnd.shuffle(lab)
        if gap(lab) >= real:
            hit += 1
    say(f"  {h}: cheap minus dear {real * 100:+.1f} pts of cover rate on {len(v)}; the labels dealt at random as big {hit} of 2,000")
# the dear side's number: is -113 or worse a side the number is about to move TO (the next half point)?
say("")
J = [j for j in json.load(open(os.path.join(c.DATA, "pick_journal.json")))
     if j.get("market") == "spread" and j.get("league") == "ncaab" and j.get("result") in ("won", "lost")]
say(f"LIVE - the {len(J)} posted stack plays by the juice we took:")
for b, fn in (("-109 or cheaper", lambda o: o >= -109), ("-110", lambda o: o == -110), ("-111..-112", lambda o: -112 <= o <= -111),
              ("-113 or worse", lambda o: o <= -113)):
    v = [j for j in J if fn(j["odds"])]
    w = sum(1 for j in v if j["result"] == "won")
    bc = [j.get("beat_close_line_pts") for j in v if j.get("beat_close_line_pts") is not None]
    say(f"  {b:16s} {w}-{len(v) - w}; beat the close's number by {sum(bc) / max(1, len(bc)):+.2f} pts on {len(bc)}")
say.save()
