"""11/30 weekly review - THE WEEK'S PLAYS THE RIG MADE AND THE BOARD DID NOT (11/23 -> 11/29): for each, the price on our
line tape at the 8:35 AM Pacific post (16:35Z) against the close the rig used, and when the tape first saw a price.
A play the rig makes at the close that had no price / a different price at 8:35 AM is the replay's known limit (it
bets the close), not a bug; one whose price was the same at the post is a real miss to explain (injury holds, the
morning read, a cap).
Usage: python results/studies/weekly_1130/peek_miss.py > results/studies/weekly_1130/peek_miss.out"""
import glob
import json
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tlib as T  # noqa: E402

A, Z = "2026-11-23", "2026-11-29"
hist = defaultdict(list)
for f in sorted(glob.glob(os.path.join(T.REPO, "data", "sports", "line_history", "2026-11.jsonl"))):
    for ln in open(f):
        try:
            r = json.loads(ln)
        except ValueError:
            continue
        if r.get("t") and r.get("s") and r["t"] < r["s"]:
            hist[r["g"]].append(r)
posted = set()
for p in json.load(open(os.path.join(T.REPO, "data", "sports", "picks.json"))):
    if A <= p["date"] <= Z and len(p.get("legs") or []) == 1:
        posted.add((p["date"], p["legs"][0].get("team")))
        posted.add((p["date"], p["legs"][0].get("game_id")))
for r in sorted([r for r in T.P if A <= r["date"] <= Z], key=lambda r: (r["date"], r["league"])):
    if (r["date"], r["team"]) in posted:
        continue
    rows = sorted(hist.get(r["gid"]) or [], key=lambda x: x["t"])
    k_ = "h" if r["side"] == "home" else "a"
    post_t = r["date"] + "T16:35"
    at_post = [x.get(k_) for x in rows if x["t"][:16] <= post_t and x.get(k_) is not None]
    first = next((x["t"][:16] for x in rows if x.get(k_) is not None), None)
    same_game = (r["date"], r["gid"]) in posted
    print(f"{r['date']} {r['league']:6s} {str(r['team'])[:16]:16s} the rig: {r['kind']:10s} {r['odds']:+5d} (the close) {r['u']:g}u {r['result']:4s} | "
          f"at the 8:35 AM post: {at_post[-1] if at_post else 'NO PRICE YET'} | the tape's first price {first} | start {r['start'][:16]}"
          f"{' | WE POSTED THE OTHER PLAY ON THIS GAME' if same_game else ''} | read {r.get('dog_read')} score {r.get('dog_score')}")
