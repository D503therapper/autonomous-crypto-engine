"""S3 - THE GATES: the marginal band just over and just under each gate, on the replay rows (the close, no injuries).
A gate is too LOOSE when the band just over it loses; too TIGHT when the band just under it wins like the plays.
train = 2023-25 seasons, held = 2025-26, NOW = this season (7/1/2026 -> 12/15)."""
import math
from collections import defaultdict
import alib as A

R = A.load()
cells = 0


def L(name, rs, w=46, pool=None):
    global cells
    cells += 1
    o = A.line(name, rs, w)
    return o


print("== 1. THE DOG SCORE GATES (dogs +100..+350, not a trap, not fighting, the own-read rule passed - the gate's own askings)")
GATE = {"nhl": 6.0, "nba": 4.0, "nfl": 8.0, "ncaaf": 4.0}
for lg, g in GATE.items():
    base = [r for r in R if r["league"] == lg and r.get("dog_score") is not None and 100 <= r["odds"] <= 350
            and not r.get("trap") and not r.get("fighting") and r.get("dog_own_ok")]
    alld = [r for r in R if r["league"] == lg and r.get("dog_score") is not None and 100 <= r["odds"] <= 350]
    print(f"\n-- {lg} (gate {g}): {len(base)} dogs the gate would look at, of {len(alld)}")
    L("every dog +100..+350", alld)
    for lo, hi in ((-99, g - 6), (g - 6, g - 4), (g - 4, g - 2), (g - 2, g - 1), (g - 1, g), (g, g + 1), (g + 1, g + 2), (g + 2, g + 4), (g + 4, 99)):
        tag = "  <- JUST UNDER" if hi == g else "  <- JUST OVER" if lo == g else ""
        L(f"score {lo:+5.1f}..{hi:+5.1f}{tag}", [r for r in base if lo <= r["dog_score"] < hi])
    over = [r for r in base if r["dog_score"] >= g]
    L("ALL over the gate", over)
    pl = A.placebo(over, alld)
    print(f"     placebo: a random {len(over)} dogs as good {pl} of 2,000")
    for alt in (g - 2, g - 1, g + 1, g + 2):
        L(f"if the gate were {alt:+.0f}", [r for r in base if r["dog_score"] >= alt])
    print("   the board's own picks (kind), by score:")
    for kind in ("dog", "dogplay", "floor", "nbafloor"):
        ks = [r for r in R if r["league"] == lg and r.get("kind") == kind]
        if len(ks) < 10:
            continue
        L(f"  {kind}: all", ks)
        if kind in ("dog", "dogplay"):
            L(f"  {kind}: score < gate (fallback paths)", [r for r in ks if (r.get("dog_score") or -99) < g])
            L(f"  {kind}: gate..gate+2", [r for r in ks if g <= (r.get("dog_score") or -99) < g + 2])
            L(f"  {kind}: gate+2 and up", [r for r in ks if (r.get("dog_score") or -99) >= g + 2])
        else:
            for lo, hi in ((-99, 0), (0, 2), (2, 4), (4, 99)):
                L(f"  {kind}: score {lo}..{hi}", [r for r in ks if lo <= (r.get("dog_score") or -99) < hi])

print("\n== 2. THE COLLEGE HOOPS DOG READ (gate 4; a true road dog 3) - dogs +100..+350, both teams 4+ games")
H = [r for r in R if r["league"] == "ncaab" and r.get("dog_read") is not None and 100 <= r["odds"] <= 350 and (r.get("read_parts") or {}).get("games_ok")]
L("every hoops dog with a read", H)
for lo, hi in ((-99, -2), (-2, 0), (0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 99)):
    L(f"read {lo:+d}..{hi:+d}", [r for r in H if lo <= r["dog_read"] < hi])
for ven, sel in (("true road", lambda r: not r["home"] and not r["neutral"]), ("home", lambda r: r["home"] and not r["neutral"]), ("neutral", lambda r: r["neutral"])):
    print(f"  -- {ven}")
    for lo, hi in ((2, 3), (3, 4), (4, 5), (5, 6), (6, 99)):
        L(f"   {ven} read {lo}..{hi}", [r for r in H if sel(r) and lo <= r["dog_read"] < hi])
print("  -- by price inside the read 4+")
for b in ("+100..150", "+151..199", "+200..350"):
    L(f"   read 4+ at {b}", [r for r in H if r["dog_read"] >= 4 and A.band(r["odds"]) == b])
print("  -- the read's three parts (weights = the capped study points, ratings, knowledge)")
for nm in ("weights", "ratings", "knowledge"):
    vals = sorted({round(r["read_parts"][nm]) for r in H})
    for v in vals:
        sub = [r for r in H if round(r["read_parts"][nm]) == v]
        if len(sub) >= 60:
            L(f"   {nm} = {v:+d}", sub)
print("  -- read 4+ made mostly of ONE part")
P4 = [r for r in H if r["dog_read"] >= 4]
L("   read 4+: ratings 0 (weights + knowledge only)", [r for r in P4 if r["read_parts"]["ratings"] <= 0])
L("   read 4+: ratings 2", [r for r in P4 if r["read_parts"]["ratings"] == 2])
L("   read 4+: ratings 4 (the 15-point gap)", [r for r in P4 if r["read_parts"]["ratings"] >= 4])
L("   read 4+: weights <= 0 (ratings + knowledge only)", [r for r in P4 if r["read_parts"]["weights"] <= 0])
L("   read 4+: weights 1-2", [r for r in P4 if 0 < r["read_parts"]["weights"] <= 2])
L("   read 4+: weights 3+", [r for r in P4 if r["read_parts"]["weights"] > 2])
print("  -- each knowledge fact (all dogs with a read)")
facts = defaultdict(list)
for r in H:
    for f in r["read_parts"].get("facts") or []:
        facts[f].append(r)
for f, rs in sorted(facts.items(), key=lambda x: -len(x[1])):
    L(f"   fact {f}", rs)
print("  -- the board's slot picks (kind ncaabplay / gap)")
for kind in ("ncaabplay", "gap"):
    ks = [r for r in R if r["league"] == "ncaab" and r.get("kind") == kind]
    L(f"   {kind}", ks)
    for lo, hi in ((3, 4), (4, 5), (5, 6), (6, 99)):
        L(f"   {kind} read {lo}..{hi}", [r for r in ks if r.get("dog_read") is not None and lo <= r["dog_read"] < hi])

print("\n== 3. THE LOCK'S 56% (moneyline favorites -150..-101, a real play ('good'), by the blended win %)")
for lg in ("all", "nhl", "nba", "nfl", "ncaaf", "ncaab"):
    F = [r for r in R if -150 <= r["odds"] <= -101 and (lg == "all" or r["league"] == lg)]
    print(f"  -- {lg}: every favorite -150..-101")
    L("   every favorite in the band", F)
    for lo, hi in ((0.50, 0.53), (0.53, 0.55), (0.55, 0.56), (0.56, 0.57), (0.57, 0.58), (0.58, 0.60), (0.60, 0.99)):
        L(f"   blend {lo:.2f}..{hi:.2f}, good", [r for r in F if r.get("good") and lo <= r["p"] < hi])
        if lg == "all":
            L(f"   blend {lo:.2f}..{hi:.2f}, any", [r for r in F if lo <= r["p"] < hi])
ks = [r for r in R if r.get("kind") == "lock"]
L("  the board's Locks", ks)
for lg in ("nhl", "nba", "nfl", "ncaaf", "ncaab"):
    L(f"   Locks: {lg}", [r for r in ks if r["league"] == lg])
for lo, hi in ((0.5, 0.56), (0.56, 0.58), (0.58, 0.60), (0.60, 0.99)):
    L(f"   Locks at blend {lo:.2f}..{hi:.2f}", [r for r in ks if lo <= r["p"] < hi])


def margin(r):
    if r.get("w_p") is not None and r["league"] in ("nhl", "nba"):
        return r["w_p"] - 1 / r["dec"]
    if r.get("edge_own") is None:
        return None
    return r["edge_own"] / r["dec"]


print("\n== 4. THE VALUE PLAY'S 1-POINT EDGE (the read own_beats checks, over what the price needs)")
for nm, pool in (("favorite value plays the board made (kind play)", [r for r in R if r.get("kind") == "play"]),
                 ("every 'good' favorite -150..-101", [r for r in R if -150 <= r["odds"] <= -101 and r.get("good")])):
    print(f"  -- {nm}")
    L("   all", pool)
    for lo, hi in ((-0.99, 0.0), (0.0, 0.01), (0.01, 0.02), (0.02, 0.03), (0.03, 0.05), (0.05, 0.99)):
        L(f"   margin {100 * lo:+.0f}..{100 * hi:+.0f} pts", [r for r in pool if margin(r) is not None and lo <= margin(r) < hi])
    for lg in ("nhl", "nba", "nfl", "ncaaf", "ncaab"):
        L(f"   {lg}", [r for r in pool if r["league"] == lg])

print("\n== 5. EVERY KIND OF PLAY THE BOARD MAKES - this season against before")
for kind in ("lock", "dog", "dogplay", "play", "gap", "ncaabplay", "nbafav", "nbafloor", "floor"):
    ks = [r for r in R if r.get("kind") == kind]
    L(f"  {kind}", ks)
    for lg in ("nhl", "nba", "nfl", "ncaaf", "ncaab"):
        sub = [r for r in ks if r["league"] == lg]
        if len(sub) >= 15 and len(sub) < len(ks):
            L(f"     {lg}", sub)
print(f"\ncells read: {cells}")
