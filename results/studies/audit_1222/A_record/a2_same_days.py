"""PART A / 2 - LIVE AGAINST THE REPLAY ON THE SAME DAYS. The weekly review's board rig (weekly_1221/tlib.py - the board
today's code builds at the CLOSE, no injury report; rows under ~/.cache/d503_dogs1117, read only, nothing re-built)
against the board that really posted, 10/25 -> 11/29 (the days both hold). Three piles: the plays BOTH made, the plays
only the RIG makes, the plays only the LIVE board made. If the replay's profit sits in the rig-only pile and the live
loss in the live-only pile, the replay is not a replay of what we post.   python a2_same_days.py > a2_same_days.out"""
import math
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import arec as lib  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "..", "weekly_1221"))
import tlib as T  # noqa: E402

A, Z = "2026-10-25", T.DAYS[-1]
rig = [r for r in T.P if A <= r["date"] <= Z]
live = [r for r in lib.load() if r["src"] == "board" and A <= r["date"] <= Z and r["market"] == "ml"]
print(f"the days {A} -> {Z}: the rig {len(rig)} moneyline unit plays, the live board {len(live)} graded moneyline unit plays")
print("rig row keys:", sorted(rig[0].keys()))


def rstat(name, rs):
    if not rs:
        print(f"  {name:52s} -")
        return
    w = sum(1 for r in rs if r["result"] == "won")
    l = sum(1 for r in rs if r["result"] == "lost")
    fl = sum(T.flat(r) for r in rs)
    ex = sum(1 / lib.dec_of(r["odds"]) / 1.045 for r in rs)
    var = sum((1 / lib.dec_of(r["odds"]) / 1.045) * (1 - 1 / lib.dec_of(r["odds"]) / 1.045) for r in rs)
    print(f"  {name:52s} {w:3d}-{l:<3d} flat {100 * fl / len(rs):+6.1f}% ({fl:+.1f}u at 1u) | the prices expect {ex:.1f}, z {(w - ex) / math.sqrt(var):+.2f}")


rk = defaultdict(list)
for r in rig:
    rk[(r["date"], r["team"])].append(r)
lk = defaultdict(list)
for r in live:
    lk[(r["date"], r["team"])].append(r)
both = set(rk) & set(lk)
print("\n==== THE RIG'S OWN ROWS")
rstat("every rig play on these days", rig)
rstat("the rig plays the live board ALSO posted", [r for k in both for r in rk[k]])
rstat("the rig plays the live board NEVER posted", [r for k in rk if k not in both for r in rk[k]])
print("\n==== THE LIVE BOARD (moneyline unit plays)")
print(lib.fmt("every live play on these days", live, 52))
print(lib.fmt("the live plays the rig ALSO makes", [r for k in both for r in lk[k]], 52))
print(lib.fmt("the live plays the rig NEVER makes", [r for k in lk if k not in both for r in lk[k]], 52))
print("\n==== THE SAME BET, TWO PRICES: on the plays both made - the live post's price vs the rig's (the close)")
d = []
for k in both:
    a, b = lk[k][0], rk[k][0]
    d.append(100 * (lib.imp(b["odds"]) - lib.imp(a["odds"])))
print(f"  {len(d)} plays: the rig's price is {sum(d) / len(d):+.2f} points of win chance from ours on average (+ = our post was the better number); "
      f"{sum(x > 0.05 for x in d)} better at the post, {sum(x < -0.05 for x in d)} worse")
print("\n==== BY KIND: the live-only pile (what the live board posts that the rig does not)")
by = defaultdict(list)
for k in lk:
    if k not in both:
        for r in lk[k]:
            by[r["kind"]].append(r)
for kk, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
    print(lib.fmt(kk, v, 52))
print("\n==== BY KIND: the rig-only pile (what the rig bets that never posted)")
by = defaultdict(list)
for k in rk:
    if k not in both:
        for r in rk[k]:
            by[r["k"]].append(r)
for kk, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
    rstat(kk, v)
print("\n==== THE RIG ON EARLIER SEASONS' SAME CALENDAR WINDOW (10/25 -> 11/29), for scale")
for y in ("2023", "2024", "2025"):
    rstat(f"{y}", [r for r in T.P if f"{y}-10-25" <= r["date"] <= f"{y}-11-29"])
