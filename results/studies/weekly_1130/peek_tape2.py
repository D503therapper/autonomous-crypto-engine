"""11/30 weekly review - is the hockey tape quiet, or is hockey quiet? Every game on the November line tape, by league:
the share whose moneyline changed at all inside the last 6 hours / the last 2 hours before the start, and the median
hours between the last tape row and the start. (The tape writes a row when a number changes.)
Usage: python results/studies/weekly_1130/peek_tape2.py >> results/studies/weekly_1130/peek_tape.out"""
import glob
import json
import os
import statistics
from collections import defaultdict
from datetime import datetime

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
hist = defaultdict(list)
for f in sorted(glob.glob(os.path.join(REPO, "data", "sports", "line_history", "2026-11.jsonl"))):
    for ln in open(f):
        try:
            r = json.loads(ln)
        except ValueError:
            continue
        if r.get("t") and r.get("s") and r["t"] < r["s"] and r.get("h") is not None:
            hist[r["g"]].append(r)


def ts(x):
    return datetime.strptime(x[:16], "%Y-%m-%dT%H:%M")


by = defaultdict(list)
for g, rows in hist.items():
    rows.sort(key=lambda r: r["t"])
    s = ts(rows[-1]["s"])
    ch = [(s - ts(b["t"])).total_seconds() / 3600 for a, b in zip(rows, rows[1:]) if a.get("h") != b.get("h")]
    by[g.split(":")[0]].append((min(ch) if ch else 99.0, (s - ts(rows[-1]["t"])).total_seconds() / 3600))
print("\n==== the November tape by league: when the moneyline last MOVED before the start")
for lg, v in sorted(by.items()):
    n = len(v)
    print(f"  {lg:6s} games {n:4d} | moved inside 6h {100 * sum(x[0] <= 6 for x in v) / n:4.0f}% | inside 2h {100 * sum(x[0] <= 2 for x in v) / n:4.0f}% "
          f"| never moved {100 * sum(x[0] == 99.0 for x in v) / n:4.0f}% | median last move {statistics.median(x[0] for x in v):5.1f}h out")
