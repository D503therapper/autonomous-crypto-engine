"""N1 - THE NBA on the rebuilt rig (today's code, 2018-19 -> 12/27/2026 at the close, no injury reports): the favorite
play the core board keeps, the reads' calibration, and the dog kinds the 12/27 overhaul turned off (the record only -
a cut kind comes back on NEW games, never on a re-read of old ones). Seasons: old = 2018-23, mid = 2023-25,
held = 2025-26, now = this season."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hlib import *

R = load("nba")
for r in R:
    r["early"] = early_dec(r) if r.get("ml_home_open") not in (None, "") else None
print(f"NBA rows {len(R)}")
print("\n== the kinds ==")
for k in ("nbafav", "dog", "nbafloor", "floor", "dogplay", "lock", "play"):
    rs = [r for r in R if r.get("kind") == k]
    line(f"kind {k}", rs)
    for sea in sorted({r["sea"] for r in rs}):
        print(f"        {sea}: {s(st([r for r in rs if r['sea'] == sea]))}")
    e = [r for r in rs if r["early"]]
    if e:
        print(f"        at ESPN's open (2023 on): {s(st(e, key='early'))}  | the same rows at the close {st(e)['roi']:+.1f}%")
fav = [r for r in R if r.get("kind") == "nbafav"]
band = [r for r in R if -150 <= r["odds"] <= -101]
print("  the favorite play against a random set of band favorites:", placebo(fav, band), "of 2,000")
dogs = [r for r in R if 100 <= r["odds"] <= 350 and r.get("dog_score") is not None]
gd = [r for r in R if r.get("kind") == "dog"]
print("  the gated Dog against a random set of dogs:", placebo(gd, dogs), "of 2,000")
print("\n== calibration: slope of (won - close) on (read - close) ==")
favs = [r for r in R if r["odds"] < 0 and r.get("w_p") is not None]
for nm, rs, gap in (("dogs: the dog score", dogs, lambda r: r["dog_score"] / 100), ("favorites: the weighed read", favs, lambda r: r["w_p"] - pm(r))):
    print(f"  {nm:30s} " + "  ".join(f"{e or 'ALL'} {slope([r for r in rs if e is None or r['era'] == e], gap)[0]:+.2f} (z{slope([r for r in rs if e is None or r['era'] == e], gap)[1]:+.1f}, n{slope([r for r in rs if e is None or r['era'] == e], gap)[2]})" for e in ("old", "mid", "held", "now", None)))
print("\n== the dose: every dog +100..+350 by its dog score (the NBA Dog's gate is 4) ==")
for lo, hi in ((-99, -4), (-4, 0), (0, 2), (2, 4), (4, 6), (6, 99)):
    line(f"score {lo:+d}..{hi:+d}", [r for r in dogs if lo <= r["dog_score"] < hi])
print("\n== favorites -150..-101 by the weighed read's gap ==")
for lo, hi in ((-99, -2), (-2, -0.5), (-0.5, 0.5), (0.5, 2), (2, 99)):
    line(f"gap {lo:+g}..{hi:+g}", [r for r in favs if -150 <= r["odds"] <= -101 and lo <= (r["w_p"] - pm(r)) * 100 < hi])
