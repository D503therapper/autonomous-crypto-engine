"""11/30 weekly review - a look at the line tape behind the 'same as the close' picks: for every graded board moneyline
unit play since 10/25, how many DIFFERENT prices the tape holds for the side between the post and the start, the time of
the last tape row before the start, and how long before the start that is. A tape that stops hours early (or holds one
price all day) makes "the close" the post price.
Usage: python results/studies/weekly_1130/peek_tape.py > results/studies/weekly_1130/peek_tape.out"""
import glob
import json
import os
from collections import defaultdict
from datetime import datetime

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


def ts(x):
    return datetime.strptime(x[:16], "%Y-%m-%dT%H:%M")


agg = defaultdict(lambda: [0, 0, 0, 0.0, 0])
for p in json.load(open(os.path.join(REPO, "data", "sports", "picks.json"))):
    if p["date"] < "2026-10-25" or p.get("status") not in ("won", "lost") or not p.get("units") or len(p.get("legs") or []) != 1:
        continue
    l = p["legs"][0]
    if (l.get("market") or "ml") != "ml":
        continue
    rows = sorted(hist.get(l.get("game_id")) or [], key=lambda r: r["t"])
    k = "h" if l.get("side") == "home" else "a"
    vals = [r.get(k) for r in rows if r.get(k) is not None]
    a = agg[l.get("league")]
    a[0] += 1
    if not rows:
        a[1] += 1
        print(f"{p['date']} {l.get('league'):6s} {str(l.get('team'))[:16]:16s} {l.get('odds'):+5d}  NO TAPE")
        continue
    gap = (ts(rows[-1]["s"]) - ts(rows[-1]["t"])).total_seconds() / 3600
    nd = len(set(vals))
    a[2] += nd <= 1
    a[3] += gap
    a[4] += 1
    print(f"{p['date']} {l.get('league'):6s} {str(l.get('team'))[:16]:16s} {l.get('odds'):+5d}  rows {len(rows):3d}  prices seen {nd:2d}  "
          f"last row {gap:5.1f}h before the start  last {vals[-1] if vals else None}  src {rows[-1].get('src') or rows[-1].get('p') or ''}")
print()
for lg, a in sorted(agg.items()):
    print(f"{lg:6s} picks {a[0]:3d}  no tape {a[1]:2d}  one price all day {a[2]:2d}  the last tape row on average {a[3] / max(1, a[4]):.1f}h before the start")
