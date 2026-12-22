"""C2b - FOOTBALL: THE ENGINE'S OWN DRIFT STAMP (from its first FAIR number, not the summer open) ON THE REPLAY ROWS.
c1b: live, the football picks whose price had got longer before the post went 5-19 and the engine's drift stamp saw 17 of
them. sports.money_against (never the Lock / a play at 3+ points of drift) leaves football OUT (STALE_OPEN - written when the
drift ran from the stored summer open; it runs from the fair open now). Is a football side the money has left a worse bet on
the replay rows (2023-10 .. 2026-12, the close)? Favorites -150..-101 (the Lock's band) and dogs +100..+350; the replay's own
football picks; A = seasons 2023-24 + 2024-25, B = 2025-26 + this season.
python results/studies/audit_1222/C_market/c2b_football_drift.py"""
import glob
import json
import os
import random
from collections import defaultdict

import clib as c

say = c.Out("c2b_football_drift.out")
rows, seen = [], set()
for f in sorted(glob.glob(os.path.expanduser("~/.cache/d503_dogs1117/rows/f?0.jsonl"))) + [os.path.expanduser("~/.cache/d503_dogs1217/fE0.jsonl")]:
    for ln in open(f):
        r = json.loads(ln)
        k = (r["gid"], r["side"], r["market"])
        if k in seen or r.get("result") not in ("won", "lost") or r["market"] != "ml" or r["league"] not in ("nfl", "ncaaf"):
            continue
        seen.add(k)
        r["pf"] = (r["dec"] - 1) if r["result"] == "won" else -1.0
        s = int(r["date"][:4]) + (1 if r["date"][5:7] >= "07" else 0)
        r["h"] = "A" if s <= 2025 else "B"
        r["s"] = s
        r["d"] = (r.get("drift") or 0.0) * 100
        rows.append(r)
say(f"football moneyline candidates: {len(rows)}; with a drift stamp that is not 0: {sum(1 for r in rows if r['d'])}; replay picks {sum(1 for r in rows if r.get('kind'))}")


def bk(d):
    return "left 3+" if d >= 3 else "left 2-3" if d >= 2 else "came 2+" if d <= -2 else "inside 2"


def tab(rs, nm):
    say(nm)
    for h in ("AB", "A", "B"):
        g = defaultdict(list)
        for r in rs:
            if r["h"] in h:
                g[bk(r["d"])].append(r["pf"])
        say(f"  {h:2s} " + " | ".join(f"{k}: {c.fmt(g[k])}" for k in ("left 3+", "left 2-3", "inside 2", "came 2+")))


for lg in ("nfl", "ncaaf"):
    tab([r for r in rows if r["league"] == lg and -150 <= r["odds"] <= -101], f"{lg} favorites -150..-101, by the money (the engine's drift stamp, points)")
    tab([r for r in rows if r["league"] == lg and 100 <= r["odds"] <= 350], f"{lg} dogs +100..+350")
tab([r for r in rows if -150 <= r["odds"] <= -101], "football favorites -150..-101, both leagues")
tab([r for r in rows if r.get("kind")], "THE REPLAY'S OWN FOOTBALL PICKS (every kind)")
tab([r for r in rows if r.get("kind") == "lock"], "  the Lock")
tab([r for r in rows if r.get("kind") and r["odds"] > 0], "  its dogs")
fav = [r for r in rows if -150 <= r["odds"] <= -101]
left = [r["pf"] for r in fav if r["d"] >= 3]
by = defaultdict(list)
for r in fav:
    if r["d"] >= 3:
        by[r["s"]].append(r["pf"])
say("favorites the money left 3+, by season: " + ", ".join(f"{s}: {c.fmt(v)}" for s, v in sorted(by.items())))
rnd = random.Random(4)
allf = [r["pf"] for r in fav]
m = sum(left) / max(1, len(left))
hit = sum(1 for _ in range(2000) if sum(rnd.sample(allf, len(left))) / len(left) <= m) if left else 0
say(f"a random {len(left)} favorites of the band as bad: {hit} of 2,000")
say.save()
