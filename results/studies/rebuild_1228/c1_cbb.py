"""C1 - COLLEGE HOOPS MONEYLINES on the rebuilt rig (today's code; 2024-25, 2025-26 and this season through 12/27 at
the close, no injury reports): the dog slot (the dog read), the favorite side (the weighed read - the favorite slot,
the max play), calibration. mid = 2024-25, held = 2025-26, now = this season. The spread stack play and the altitude
over are not moneylines - their own replays (weekly_1221 s5_stack, fifteen_1112 s14a) stand; they are not re-run."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hlib import *

R = load("cbb")
E = ("mid", "held", "now")
print(f"college hoops moneyline rows {len(R)}")
dogs = [r for r in R if 100 <= r["odds"] <= 350]
rd = [r for r in dogs if r.get("dog_read") is not None]
print("\n== the kinds the rig's board makes ==")
for k in ("ncaabplay", "lock", "play", "gap", "floor"):
    line(f"kind {k}", [r for r in R if r.get("kind") == k], eras=E)
slot = [r for r in R if r.get("kind") == "ncaabplay"]
line("  the slot: dogs", [r for r in slot if r["odds"] >= 100], eras=E)
line("  the slot: favorites", [r for r in slot if r["odds"] < 0], eras=E)
print("  the slot's dogs against a random set of dogs:", placebo([r for r in slot if r["odds"] >= 100], dogs), "of 2,000")
print("\n== the dog read, every dog +100..+350 ==")
for lo, hi in ((-99, 0), (0, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 99)):
    line(f"dog read {lo}..{hi}", [r for r in rd if lo <= r["dog_read"] < hi], eras=E)
ok = [r for r in rd if r.get("dog_read_ok")]
line("the read clears its gate (dog_read_ok)", ok, eras=E)
line("  ... home", [r for r in ok if r.get("home")], eras=E)
line("  ... road / neutral", [r for r in ok if not r.get("home")], eras=E)
line("  ... +100..+150", [r for r in ok if r["odds"] <= 150], eras=E)
line("  ... +151..+199", [r for r in ok if 150 < r["odds"] < 200], eras=E)
line("  ... +200..+350", [r for r in ok if r["odds"] >= 200], eras=E)
print("  placebo:", placebo(ok, dogs), "of 2,000")
for e in E + (None,):
    b, z, n = slope([r for r in rd if e is None or r["era"] == e], lambda r: r["dog_read"] / 100)
    print(f"  slope of the dog read {e or 'ALL'}: {b:+.2f} (z{z:+.1f}, n{n})")
print("\n== favorites -150..-101 by the weighed read's gap to the close (the favorite slot / the max play read it) ==")
favs = [r for r in R if -150 <= r["odds"] <= -101 and r.get("w_p") is not None]
for lo, hi in ((-99, -1), (-1, 1), (1, 3), (3, 5), (5, 99)):
    line(f"gap {lo}..{hi}", [r for r in favs if lo <= (r["w_p"] - pm(r)) * 100 < hi], eras=E)
line("weighed read 56%+ and over the real price", [r for r in favs if r["w_p"] >= 0.56 and r["w_p"] * r["dec"] > 1], eras=E)
line("every favorite -150..-101", [r for r in R if -150 <= r["odds"] <= -101], eras=E)
line("every dog +100..+350", dogs, eras=E)
