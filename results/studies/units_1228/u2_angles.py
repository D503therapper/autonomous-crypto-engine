"""U2 - WHAT IS "AN EDGE ON A GOOD ANGLE"? Every dog +100..+350 in every sport by how many separate study angles point
FOR it (npos), how many AGAINST (nneg), and the size of the study part - all dogs, then the plays the board makes.
The owner's 10/1 rule: several things agreeing, never one factor."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ulib import *  # noqa
say = tee(__file__.replace(".py", ".out"))
for lg in ("nhl", "nba", "nfl", "ncaaf"):
    R = rows(lg)
    for r in R:
        r["now_u"], r["lab"] = now_u(r)
    dogs = [r for r in R if 100 <= r["odds"] <= 350 and r.get("study") is not None and not r.get("trap")]
    say(f"\n################ {lg}: {len(dogs)} dogs +100..+350")
    for nm, pool in (("EVERY DOG", dogs), ("THE BOARD'S DOG PLAYS (Dog / runner-up / floor)", [r for r in dogs if r["now_u"]]),
                     ("THE DOG / RUNNER-UP", [r for r in dogs if r.get("kind") in ("dog", "dogplay")])):
        say(f"== {nm} ({len(pool)})")
        say(" -- angles FOR (npos), none against")
        for n in (0, 1, 2, 3, 4):
            line(f"npos {n}{'+' if n == 4 else ''}, nneg 0", [r for r in pool if (r["npos"] == n if n < 4 else r["npos"] >= 4) and r["nneg"] == 0], say, pool=dogs)
        say(" -- angles FOR, at least one against")
        for n in (1, 2, 3):
            line(f"npos {n}{'+' if n == 3 else ''}, nneg 1+", [r for r in pool if (r["npos"] == n if n < 3 else r["npos"] >= 3) and r["nneg"] >= 1], say, pool=dogs)
        say(" -- the study part (uncapped)")
        for lo, hi in ((-99, 0), (0, 2), (2, 4), (4, 6), (6, 8), (8, 10), (10, 99)):
            line(f"unc {lo}..{hi}", [r for r in pool if lo <= r["unc"] < hi], say, pool=dogs)
        say(" -- 2+ angles for, none against, by price")
        S = [r for r in pool if r["npos"] >= 2 and r["nneg"] == 0]
        for lo, hi in ((100, 150), (151, 199), (200, 350)):
            line(f"  +{lo}..+{hi}", [r for r in S if lo <= r["odds"] <= hi], say, pool=dogs)
        line("  home", [r for r in S if r["home"]], say); line("  road", [r for r in S if not r["home"]], say)
