"""C6e - WHAT THE 2024-25 / 2025-26 SPREAD ROWS IN THE GAME FILES ARE (c6d: the file's "cheap" side covered 63% / 59% in
college hoops, 65% / 64% in the NBA those two seasons - no pre-game price does that).
 (1) every spread side's flat ROI "at its own juice" by season (a blind bettor loses about 4.5% - a season far above that
     is paying winners a price nobody could get);
 (2) is the NUMBER itself clean? The closing moneyline is (c5 b: calibrated). Fit number ~ moneyline on the clean seasons,
     then by season: the side the file's number is KINDER to than its moneyline says (0.75+ pts) - if the number were an
     in-game one that side would have been losing when it was read, and would cover far under half;
 (3) the stack pool and the stack's other sides at a FLAT -110, by season - the play's record with the juice taken out.
python results/studies/audit_1222/C_market/c6e_leak.py"""
import glob
import json
import math
import os
from collections import defaultdict

import clib as c

say = c.Out("c6e_leak.out")
for lg in ("ncaab", "nba", "nfl", "ncaaf"):
    G = c.games(lg)
    rows = []
    for g in G.values():
        try:
            if g["status"] != "final":
                continue
            sp, ho, ao = float(g["spread_home"]), float(g["spread_home_odds"]), float(g["spread_away_odds"])
            mh, ma = float(g["ml_home"]), float(g["ml_away"])
            m = float(g["home_score"]) - float(g["away_score"])
        except Exception:
            continue
        if not mh or not ma or abs(ho) < 100 or abs(ao) < 100:
            continue
        s = int(g["start"][:4]) + (1 if g["start"][5:7] >= "07" else 0)
        p = c.novig(mh, ma)
        if not 0.03 < p < 0.97:
            continue
        rows.append((s, sp, ho, ao, m, math.log(p / (1 - p))))
    # (1)
    say(f"== {lg}")
    by = defaultdict(list)
    for s, sp, ho, ao, m, lo in rows:
        for o, mm, ln in ((ho, m, sp), (ao, -m, -sp)):
            if mm + ln != 0:
                by[s].append((c.dec(o) - 1) if mm + ln > 0 else -1.0)
    say("  (1) every side at the file's juice, flat: " + ", ".join(f"{s}: {sum(v) / len(v) * 100:+.1f}%" for s, v in sorted(by.items()) if len(v) > 200))
    # (2) number ~ k * logit on clean seasons (through the origin)
    clean = [r for r in rows if r[0] in (2022, 2023, 2024, 2027)]
    k = sum(r[1] * r[5] for r in clean) / sum(r[5] ** 2 for r in clean)
    out = []
    for s in sorted(set(r[0] for r in rows)):
        w = n = 0
        for ss, sp, ho, ao, m, lo in rows:
            if ss != s:
                continue
            res = sp - k * lo                  # + = the file gives HOME more points than its moneyline says
            if abs(res) < 0.75 or m + sp == 0:
                continue
            n += 1
            w += ((m + sp) > 0) == (res > 0)   # the side the number is kinder to covered
        if n >= 50:
            out.append(f"{s}: {w / n * 100:.1f}% of {n}")
    say(f"  (2) the side the number is 0.75+ kinder to than the moneyline says, covered: " + ", ".join(out))

say("")
rows, seen = [], set()
for f in sorted(glob.glob(os.path.expanduser("~/.cache/d503_daily1217/rows/s?.jsonl"))):
    for ln in open(f):
        r = json.loads(ln)
        k = (r["gid"], r["side"])
        if k in seen or r.get("result") not in ("won", "lost") or r.get("line") is None:
            continue
        seen.add(k)
        r["s"] = int(r["date"][:4]) + (1 if r["date"][5:7] >= "07" else 0)
        rows.append(r)
say("(3) THE STACK PLAY WITH THE JUICE TAKEN OUT (a flat -110 on every side)")
for nm, fn in (("the pool (+0.05 or more)", lambda r: (r.get("spread_stack") or 0) >= 0.05 - 1e-9),
               ("every other side", lambda r: (r.get("spread_stack") or 0) < 0.05 - 1e-9)):
    out = []
    for s in sorted(set(r["s"] for r in rows)) + [0]:
        v = [r for r in rows if fn(r) and (r["s"] == s or s == 0)]
        if not v:
            continue
        w = sum(1 for r in v if r["result"] == "won")
        own = sum((r["dec"] - 1) if r["result"] == "won" else -1.0 for r in v) / len(v)
        out.append(f"{s or 'ALL'}: {w}-{len(v) - w} {w / len(v) * 100:.1f}%, at -110 {(w / len(v) * 1.9091 - 1) * 100:+.1f}%, at the file's juice {own * 100:+.1f}%")
    say(f"  {nm}:")
    for o in out:
        say("    " + o)
say.save()
