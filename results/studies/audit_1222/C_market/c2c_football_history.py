"""C2c - FOOTBALL ON THE PAID ODDS HISTORY (2020-25; tools/early_football_study.build - FAIR looks only, no look-ahead):
a side whose price got LONGER between the week's first fair number and the close, bet AT THE CLOSE - the live 5-19 cell's
history (c1b). The replay boards can't see it (their football drift stamp is always 0 - no fair-open tape in a replay).
Bands by the closing price; the move = the close's no-vig chance minus the first fair look's (median of the books).
Train 2020-22 / held 2023-25. Data on disk only.
python results/studies/audit_1222/C_market/c2c_football_history.py"""
import os
import random
import sys
from collections import defaultdict

import clib as c

sys.path.insert(0, c.ROOT)
sys.path.insert(0, os.path.join(c.ROOT, "tools"))
os.chdir(c.ROOT)
import early_football_study as ef     # noqa: E402

say = c.Out("c2c_football_history.out")
E, G = ef.E, ef.G


def bk(m):
    return "left 3+" if m <= -3 else "left 1-3" if m <= -1 else "came 3+" if m >= 3 else "came 1-3" if m >= 1 else "flat"


ORDER = ("left 3+", "left 1-3", "flat", "came 1-3", "came 3+")
allrows = {}
for lg in ("nfl", "ncaaf"):
    rows, n, miss = ef.build(lg)
    # pair the two sides of a game to get the close's no-vig chance
    out = []
    for i in range(0, len(rows) - 1, 2):
        a, b = rows[i], rows[i + 1]
        if a["side"] == b["side"] or E not in a["w"]:
            continue
        for me, op in ((a, b), (b, a)):
            pc = c.novig(me["close"], op["close"])
            mv = (pc - me["w"][E]["mkt"]) * 100
            out.append(dict(lg=lg, season=me["season"], won=me["won"], close=me["close"], mv=mv,
                            pf=(c.dec(me["close"]) - 1) if me["won"] else -1.0,
                            h="train" if me["season"] <= 2022 else "held",
                            mv_g=((me["w"][G]["mkt"] - me["w"][E]["mkt"]) * 100) if G in me["w"] else None,
                            pf_g=((c.dec(me["w"][G]["price"]) - 1) if me["won"] else -1.0) if G in me["w"] else None,
                            g_price=me["w"][G]["price"] if G in me["w"] else None))
    allrows[lg] = out
    say(f"== {lg}: {len(out)} sides with a first fair look and a close")
    for nm, lo, hi in (("favorites -150..-101", -150, -101), ("dogs +100..+199", 100, 199), ("dogs +200..+350", 200, 350)):
        say(f"  {nm} AT THE CLOSE, by the move since the first fair number:")
        for h in ("all", "train", "held"):
            g = defaultdict(list)
            for r in out:
                if lo <= r["close"] <= hi and (h == "all" or r["h"] == h):
                    g[bk(r["mv"])].append(r["pf"])
            say(f"    {h:5s} " + " | ".join(f"{k}: {c.fmt(g[k])}" for k in ORDER))
        say(f"  {nm} AT THE GAME-MORNING NUMBER, by the move first fair -> game morning:")
        for h in ("all", "train", "held"):
            g = defaultdict(list)
            for r in out:
                if r["g_price"] is not None and lo <= r["g_price"] <= hi and (h == "all" or r["h"] == h):
                    g[bk(r["mv_g"])].append(r["pf_g"])
            say(f"    {h:5s} " + " | ".join(f"{k}: {c.fmt(g[k])}" for k in ORDER))
both = allrows["nfl"] + allrows["ncaaf"]
say("== BOTH LEAGUES, every side -150..+350 at the game-morning number that had got 3+ points LONGER since the first fair number")
v = [r for r in both if r["g_price"] is not None and -150 <= r["g_price"] <= 350 and r["mv_g"] <= -3]
base = [r for r in both if r["g_price"] is not None and -150 <= r["g_price"] <= 350]
for h in ("all", "train", "held"):
    say(f"  {h:5s} left 3+: {c.fmt([r['pf_g'] for r in v if h == 'all' or r['h'] == h])} | every side of the band: "
        f"{c.fmt([r['pf_g'] for r in base if h == 'all' or r['h'] == h])}")
by = defaultdict(list)
for r in v:
    by[r["season"]].append(r["pf_g"])
say("  by season: " + ", ".join(f"{s}: {c.fmt(x)}" for s, x in sorted(by.items())))
rnd = random.Random(2)
pool = [r["pf_g"] for r in base]
m = sum(r["pf_g"] for r in v) / len(v)
say(f"  a random {len(v)} sides of the band as bad: {sum(1 for _ in range(2000) if sum(rnd.sample(pool, len(v))) / len(v) <= m)} of 2,000")
say.save()
