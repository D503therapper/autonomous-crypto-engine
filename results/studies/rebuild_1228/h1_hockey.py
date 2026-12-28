"""H1 - HOCKEY, THE SCORE ON SEASONS NO RIG EVER RAN. Is the weighed read (the close + the dog score) honest against the
close on 2018-23, and where is its dose?"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hlib import *

R = load("nhl")
dogs = [r for r in R if 100 <= r["odds"] <= 350 and r.get("dog_score") is not None]
favs = [r for r in R if r["odds"] < 0 and r.get("w_p") is not None]
print(f"hockey rows {len(R)}, dogs +100..+350 {len(dogs)}, favorites with a weighed read {len(favs)}")
print("\n== 1. CALIBRATION: slope of (won - close) on (read - close) ==")
for nm, rs, gap in (("dogs: the dog score (pts/100)", dogs, lambda r: r["dog_score"] / 100),
                    ("dogs: the UNCAPPED stack", dogs, lambda r: ((r.get("parts") or {}).get("_uncapped", r["dog_score"])) / 100),
                    ("dogs: the own read", dogs, lambda r: (r["edge_own"] + 1) / r["dec"] - pm(r) if r.get("edge_own") is not None else None),
                    ("favorites: the weighed read", favs, lambda r: r["w_p"] - pm(r))):
    out = []
    for e in ("old", "mid", "held", "now", None):
        b, z, n = slope([r for r in rs if e is None or r["era"] == e], gap)
        out.append(f"{e or 'ALL'} {b:+.2f} (z{z:+.1f}, n{n})")
    print(f"  {nm:34s} " + "  ".join(out))
print("   by season, the dog score:")
for sea in sorted({r["sea"] for r in dogs}):
    b, z, n = slope([r for r in dogs if r["sea"] == sea], lambda r: r["dog_score"] / 100)
    print(f"     {sea}: {b:+.2f} z{z:+.1f} n{n}")

print("\n== 2. THE DOSE: every dog +100..+350 by its dog score ==")
for lo, hi in ((-99, -6), (-6, -3), (-3, 0), (0, 3), (3, 6), (6, 8), (8, 10), (10, 99)):
    line(f"score {lo:+d}..{hi:+d}", [r for r in dogs if lo <= r["dog_score"] < hi])
print("   uncapped stack:")
for lo, hi in ((-99, -6), (-6, 0), (0, 3), (3, 6), (6, 9), (9, 12), (12, 99)):
    line(f"uncapped {lo:+d}..{hi:+d}", [r for r in dogs if lo <= (r.get("parts") or {}).get("_uncapped", r["dog_score"]) < hi])

print("\n== 3. WHAT THE BOARD MADE OF IT (kind), at the close ==")
for k in ("dog", "dogplay", "floor", "lock", "play"):
    line(f"kind {k}", [r for r in R if r.get("kind") == k])
gate = [r for r in dogs if r["dog_score"] >= 6]
line("every dog at score 6+", gate)
line("  ... +100..+150", [r for r in gate if r["odds"] <= 150])
line("  ... +151..+350", [r for r in gate if r["odds"] > 150])
print("  placebo (a random same-size set of dogs as good, of 2,000):", placebo(gate, dogs))
for e in ("old", "mid", "held", "now"):
    g_ = [r for r in gate if r["era"] == e]
    print(f"    {e}: placebo {placebo(g_, [r for r in dogs if r['era'] == e])} of 2,000 on {len(g_)}")
print("\n== 4. the gate by season ==")
for sea in sorted({r["sea"] for r in dogs}):
    line(f"{sea} score 6+", [r for r in gate if r["sea"] == sea], eras=())
    line(f"{sea} score 0..6", [r for r in dogs if r["sea"] == sea and 0 <= r["dog_score"] < 6], eras=())
print("\n== 5. favorites by the weighed read's gap to the close ==")
for lo, hi in ((-99, -3), (-3, -1), (-1, 1), (1, 3), (3, 99)):
    line(f"fav gap {lo:+d}..{hi:+d} pts", [r for r in favs if lo <= (r["w_p"] - pm(r)) * 100 < hi])
band = [r for r in favs if -150 <= r["odds"] <= -101]
for lo, hi in ((-99, -1), (-1, 1), (1, 2), (2, 3), (3, 99)):
    line(f"fav -150..-101 gap {lo:+d}..{hi:+d}", [r for r in band if lo <= (r["w_p"] - pm(r)) * 100 < hi])
