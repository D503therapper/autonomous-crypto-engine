"""12/18 daily studies S1 - THE HOCKEY DOG OF THE DAY BY THE PATH IT TOOK (today's Avalanche +100 2u: the Dog through the
best-hockey-dog FALLBACK - a dog score of 3.74 against the gate of 6, its own read 2.9 points over the no-vig market).
Never cut: the 10/30 sizing split the hockey Dog by PRICE (2u at +100..+150, ½u past it), the 12/17 dogs study read
the score's calibration on every hockey dog and the posted 2u Dogs as one cell (142-124). The question: is the 2u
earned on BOTH paths - the gated Dog (score 6+) and the fallback Dog (3..6, own read 2+ over the market)?
Rows: the 12/17 rig (dogs_1217/xlib.py - the board today's code builds, 2023-10 -> 12/15/2026, the close).
Cells fixed before the run: posted hockey Dogs / runner-ups at +100..+150, by dog_gate; the same past +150; every
hockey dog +100..+150 at a score of 3..6 with own_gap_ok (the fallback's pool, posted or not).
python results/studies/daily_1218/s1_nhl_dog_path.py"""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "dogs_1217"))
import xlib as X  # noqa: E402

out = []


def say(s=""):
    print(s)
    out.append(s)


def placebo(cell, pool, n=2000, seed=7):
    """How many of n random same-size draws of the pool run as far over / under the close as the cell."""
    a = X.st(cell)
    if not a or len(pool) < len(cell):
        return None
    rnd = random.Random(seed)
    hi = lo = 0
    for _ in range(n):
        b = X.st(rnd.sample(pool, len(cell)))
        hi += b["over"] >= a["over"]
        lo += b["over"] <= a["over"]
    return hi, lo


def main():
    rows = [r for r in X.load() if r["league"] == "nhl" and r["market"] == "ml"]
    dogs = [r for r in rows if r.get("kind") in ("dog", "dogplay")]
    short = [r for r in dogs if 100 <= r["odds"] <= 150]
    long_ = [r for r in dogs if r["odds"] > 150]
    say("S1 - THE HOCKEY DOG BY ITS PATH (posted on the replay board: kind dog / dogplay)")
    say("== +100..+150 (the 2u band)")
    for kind in ("dog", "dogplay"):
        for name, f in (("gated (score 6+)", lambda r: r.get("dog_gate")), ("fallback (under the gate)", lambda r: not r.get("dog_gate"))):
            c = [r for r in short if r["kind"] == kind and f(r)]
            X.cell(f"{kind:8s} {name}", c, say=say)
    g = [r for r in short if r.get("dog_gate")]
    fb = [r for r in short if not r.get("dog_gate")]
    X.cell("ALL gated", g, say=say)
    X.cell("ALL fallback", fb, say=say)
    p = placebo(fb, short)
    say(f"   the fallback Dogs against a random same-size draw of the posted short Dogs: as good {p[0]} / as bad {p[1]} of 2,000")
    say("   fallback by score band:")
    for lo, hi in ((3, 4), (4, 5), (5, 6)):
        X.cell(f"   score {lo}..{hi}", [r for r in fb if lo <= (r.get("dog_score") or -99) < hi], say=say)
    say("   fallback by the own read's gap over the no-vig market (raw_own - p_market):")
    for lo, hi in ((0.02, 0.03), (0.03, 0.05), (0.05, 1)):
        X.cell(f"   gap {lo:.2f}..{hi:.2f}", [r for r in fb if r.get("raw_own") is not None and lo <= r["raw_own"] - r["nv"] < hi], say=say)
    say("   fallback: home / road; the favorite on a back-to-back (rested_vs_b2b) or not:")
    X.cell("   home", [r for r in fb if r["home"]], say=say)
    X.cell("   road", [r for r in fb if not r["home"]], say=say)
    X.cell("   vs a b2b favorite", [r for r in fb if r["x"].get("rested_vs_b2b")], say=say)
    X.cell("   no b2b", [r for r in fb if not r["x"].get("rested_vs_b2b")], say=say)
    say("== past +150 (the ½u band)")
    X.cell("gated", [r for r in long_ if r.get("dog_gate")], say=say)
    X.cell("fallback", [r for r in long_ if not r.get("dog_gate")], say=say)
    say("== the fallback's POOL - every hockey dog +100..+150, score 3..6, own read 2+ over the market (posted or not)")
    pool = [r for r in rows if 100 <= r["odds"] <= 150 and not r.get("dog_gate") and 3 <= (r.get("dog_score") or -99) < 6
            and r.get("raw_own") is not None and r["raw_own"] - r["nv"] >= 0.02]
    X.cell("the pool", pool, say=say)
    X.cell("the pool, not posted", [r for r in pool if r.get("kind") not in ("dog", "dogplay")], say=say)
    alld = [r for r in rows if 100 <= r["odds"] <= 150]
    X.cell("every hockey dog +100..+150", alld, say=say)
    p = placebo(pool, alld)
    say(f"   the pool against a random same-size draw of every hockey dog +100..+150: as good {p[0]} / as bad {p[1]} of 2,000")
    say("== the money at 2u against ½u on the fallback Dogs (+100..+150), flat at the close")
    for nm, c in (("fallback", fb), ("gated", g)):
        net = sum(X.flat(r) for r in c)
        say(f"   {nm}: {len(c)} plays, {net:+.1f} a unit staked -> at 2u {2 * net:+.1f}u, at ½u {0.5 * net:+.1f}u")
    open(os.path.join(HERE, "s1_nhl_the_dog_of_the_day_by_the_path_it_took_out.txt"), "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
