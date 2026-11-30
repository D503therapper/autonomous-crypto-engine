"""11/30 - THE WEEKLY FABLE SIZING + EDGES REVIEW - S0: THE WEEK DAY BY DAY (data/sports/picks.json + early.json, read
only). Every graded play with units by its PACIFIC game day: the board's day is the pick's date, an early play's day is
its start in Pacific time (a 7 PM tip is the next day in UTC). The check on the day counts in the brief.
Usage: python results/studies/weekly_1130/s0_days.py > results/studies/weekly_1130/s0_days.out"""
import json
import os
from collections import defaultdict
from datetime import datetime, timedelta, timezone

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
A, Z = "2026-11-23", "2026-11-29"


def pt_day(iso):
    t = datetime.strptime(iso[:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc) - timedelta(hours=8)
    return t.strftime("%Y-%m-%d")


day = defaultdict(lambda: [0, 0, 0.0, 0.0])
rows = []
for p in json.load(open(os.path.join(REPO, "data", "sports", "picks.json"))):
    if not (A <= p["date"] <= Z) or p.get("status") not in ("won", "lost") or not p.get("units"):
        continue
    l = (p.get("legs") or [{}])[0]
    w = p["status"] == "won"
    net = p["units"] * (p["dec"] - 1) if w else -p["units"]
    rows.append((p["date"], "board", l.get("team"), l.get("odds"), l.get("market") or "ml", p["units"], w, net))
e = json.load(open(os.path.join(REPO, "data", "sports", "early.json")))["picks"]
for p in (list(e.values()) if isinstance(e, dict) else e):
    if p.get("result") not in ("won", "lost") or not p.get("units") or p.get("pulled") or not p.get("start"):
        continue
    d = pt_day(p["start"])
    if not (A <= d <= Z):
        continue
    o = p.get("odds") or -110
    dec = 1 + (o / 100 if o > 0 else 100 / -o)
    w = p["result"] == "won"
    rows.append((d, "early " + str(p.get("spot")), p.get("team"), o, p.get("market") or "ml", p["units"], w, p["units"] * (dec - 1) if w else -p["units"]))
for r in sorted(rows):
    print(f"  {r[0]} {r[1]:20s} {str(r[2])[:22]:22s} {r[3]:+5d} {r[4]:6s} {r[5]:g}u {'W' if r[6] else 'L'} {r[7]:+.2f}u")
    d = day[r[0]]
    d[0] += r[6]
    d[1] += not r[6]
    d[2] += r[7]
    d[3] += r[5]
print()
tw = tl = 0
tn = tr = 0.0
for d in sorted(day):
    w, l, n, r = day[d]
    tw, tl, tn, tr = tw + w, tl + l, tn + n, tr + r
    print(f"  {d}: {w}-{l}  {n:+.2f}u on {r:g}u")
print(f"  THE WEEK {A} -> {Z}: {tw}-{tl}  {tn:+.2f}u on {tr:g}u ({100 * tn / tr:+.1f}%)")
