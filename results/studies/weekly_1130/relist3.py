"""11/30 weekly review - THE RE-LISTED GAME ON OUR OWN BOARD: every posted pick whose game ESPN re-listed after the post
(the leg carries side_moved - sports.sync_sides, 11/24), and every posted neutral-site pick: the price it posted at,
the two prices on the line tape at the post and at the close (h / a, the file's slots), and the final listing.
On a re-listed game the price at the post sat in the slot our team was listed in THEN; the final listing puts our team
in the other slot - so the price the OTHER slot held at the post is what the final listing says our team really was.
Usage: python results/studies/weekly_1130/relist3.py >> results/studies/weekly_1130/relist.out"""
import glob
import json
import os
from collections import defaultdict

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
hist = defaultdict(list)
for f in sorted(glob.glob(os.path.join(REPO, "data", "sports", "line_history", "*.jsonl"))):
    for ln in open(f):
        try:
            r = json.loads(ln)
        except ValueError:
            continue
        if r.get("t") and r.get("s") and r["t"] < r["s"]:
            hist[r["g"]].append(r)


def dec(o):
    o = float(o)
    return 1 + (o / 100 if o > 0 else 100 / -o)


print("\n==== our posted moneyline picks on a game ESPN re-listed after the post (side_moved), and every neutral-site pick")
tot = [0, 0.0, 0.0]
for p in json.load(open(os.path.join(REPO, "data", "sports", "picks.json"))):
    if len(p.get("legs") or []) != 1 or not p.get("units"):
        continue
    l = p["legs"][0]
    if (l.get("market") or "ml") != "ml" or not (l.get("side_moved") or l.get("neutral")):
        continue
    rows = sorted(hist.get(l.get("game_id")) or [], key=lambda x: x["t"])
    posted = (p.get("posted") or "")[:16]
    at = [x for x in rows if x["t"][:16] <= posted] or rows[:1]
    a0, z0 = (at[-1] if at else {}), (rows[-1] if rows else {})
    was = (l.get("side_moved") or "").split("->")[0] or l.get("side")
    other = "away" if was == "home" else "home"
    k_was, k_oth = was[0], other[0]
    line_ = (f"{p['date']} {str(l.get('team'))[:16]:16s} {l.get('odds'):+5d} {p['units']:g}u {str(p.get('status')):5s} | listed {was} at the post"
             f"{' -> RE-LISTED ' + l['side_moved'] if l.get('side_moved') else ''} | the tape at the post: its slot {a0.get(k_was)} / the other slot {a0.get(k_oth)}"
             f" | the last tape row: {was} slot {z0.get(k_was)} / {other} slot {z0.get(k_oth)}")
    if l.get("side_moved") and a0.get(k_oth) is not None and p.get("status") in ("won", "lost"):
        true_o = float(a0[k_oth])
        u = float(p["units"])
        got = u * (p["dec"] - 1) if p["status"] == "won" else -u
        real = u * (dec(true_o) - 1) if p["status"] == "won" else -u
        tot[0] += 1
        tot[1] += got
        tot[2] += real
        line_ += f" | IF THE FINAL LISTING IS THE TRUE ONE our team was {int(true_o):+d} at the post: graded {got:+.2f}u, at that price {real:+.2f}u"
    print(line_)
print(f"\n{tot[0]} graded picks on a re-listed game: graded {tot[1]:+.2f}u; at the other slot's price {tot[2]:+.2f}u (a difference of {tot[1] - tot[2]:+.2f}u)")
