"""C6d - THE SPREAD JUICE IN THE GAME FILES, SEASON BY SEASON (every league with spreads).
On a true pre-game close (our tape, this season) the DEAR side covers more (c6b: -116 or worse 53.7%, -107 or cheaper 46.9%
in college hoops) - the juice leans to the side the number is about to move to. The 12/17 replay rows said the opposite.
Here: every final game in data/sports/games, cover rate of the side the FILE calls cheap (-107 or cheaper) and dear (-113 or
worse), by season. A season where the "cheap" side covers 53% has its two juice columns the wrong way round (or is not a
pre-game row). Then what it does to the stack pool's ROI "at its own juice".
python results/studies/audit_1222/C_market/c6d_juice_by_season.py"""
import glob
import json
import os
from collections import defaultdict

import clib as c

say = c.Out("c6d_juice_by_season.out")
for lg in ("ncaab", "nba", "ncaaf", "nfl"):
    G = c.games(lg)
    cells = defaultdict(lambda: [0, 0, 0, 0, 0, 0])
    for g in G.values():
        try:
            if g["status"] != "final":
                continue
            sp, ho, ao = float(g["spread_home"]), float(g["spread_home_odds"]), float(g["spread_away_odds"])
            m = float(g["home_score"]) - float(g["away_score"])
        except Exception:
            continue
        s = int(g["start"][:4]) + (1 if g["start"][5:7] >= "07" else 0)
        cells[s][4] += 1
        cells[s][5] += ho != ao
        for o, mm, ln in ((ho, m, sp), (ao, -m, -sp)):
            if mm + ln == 0:
                continue
            if o >= -107:
                cells[s][0] += 1
                cells[s][1] += (mm + ln) > 0
            elif o <= -113:
                cells[s][2] += 1
                cells[s][3] += (mm + ln) > 0
    say(f"== {lg}: season: the file's CHEAP side covered | the file's DEAR side covered | games (uneven juice)")
    for s in sorted(cells):
        v = cells[s]
        if v[0] < 30:
            continue
        say(f"  {s}: cheap {v[1] / v[0] * 100:.1f}% of {v[0]} | dear {v[3] / max(1, v[2]) * 100:.1f}% of {v[2]} | {v[4]} ({v[5]})")

# the stack pool's ROI with the juice the right way round (the other side's column) in the seasons that are turned
say("")
rows = {}
for f in sorted(glob.glob(os.path.expanduser("~/.cache/d503_daily1217/rows/s?.jsonl"))):
    for ln in open(f):
        r = json.loads(ln)
        if r.get("line") is not None:
            rows[(r["gid"], r["side"])] = r
for lo, hi, nm in ((2022, 2026, "seasons 2021-22 .. 2025-26"), (2027, 2027, "this season")):
    a, b, n, dear = [], [], 0, 0
    for (gid, side), r in rows.items():
        s = int(r["date"][:4]) + (1 if r["date"][5:7] >= "07" else 0)
        if not (lo <= s <= hi) or r.get("result") not in ("won", "lost") or (r.get("spread_stack") or 0) < 0.05 - 1e-9:
            continue
        o = rows.get((gid, "away" if side == "home" else "home"))
        if not o:
            continue
        w = r["result"] == "won"
        a.append((c.dec(r["odds"]) - 1) if w else -1.0)
        b.append((c.dec(o["odds"]) - 1) if w else -1.0)
        dear += o["odds"] < r["odds"]
        n += 1
    say(f"THE STACK POOL, {nm}: at the file's juice {c.fmt(a)} | with the two columns turned round {c.fmt(b)} "
        f"(our side is the dearer one after the turn in {dear} of {n})")
say.save()
