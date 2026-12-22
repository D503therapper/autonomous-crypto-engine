"""S1 - CALIBRATION: does each read add anything over the no-vig close, sport by sport, season by season?
One row a game side on the replay board (closing prices). Reads:
  close   = the books' no-vig closing price (p_market)
  blend   = the engine's blended win % (c["p"] - what picks are ranked on)
  own     = the engine's own read ((edge_own+1)/dec - the blend of ratings + line dials)
  raw     = the raw ratings read (raw_own)
  weighed = favorites: w_p (own + the study points on the dog across, FAV_CAP) where set; dogs: close + dog_score/100
For each: log-loss and Brier against what happened, and b = the slope of (won - close) on (read - close):
b = 1 the gap is all true, b = 0 the gap knows nothing, b < 0 the gap points the wrong way. z = b / its standard error."""
import math, sys
from collections import defaultdict
import alib as A

R = A.load()
LG = ("nhl", "nba", "nfl", "ncaaf", "ncaab")


def clip(p):
    return min(0.99, max(0.01, p))


def ll(rs, f):
    return sum(-(r["y"] * math.log(clip(f(r))) + (1 - r["y"]) * math.log(1 - clip(f(r)))) for r in rs) / len(rs)


def br(rs, f):
    return sum((r["y"] - f(r)) ** 2 for r in rs) / len(rs)


def slope(rs, f):
    sxx = sum((f(r) - r["p_market"]) ** 2 for r in rs)
    if sxx <= 0:
        return None, None
    b = sum((f(r) - r["p_market"]) * (r["y"] - r["p_market"]) for r in rs) / sxx
    res = sum((r["y"] - r["p_market"] - b * (f(r) - r["p_market"])) ** 2 for r in rs) / max(1, len(rs) - 1)
    return b, b / math.sqrt(res / sxx)


def weighed(r):
    if r["odds"] < 0:
        return r["w_p"] if r.get("w_p") is not None else None
    if r.get("dog_score") is not None:
        return clip(r["p_market"] + r["dog_score"] / 100)
    return None


READS = (("blend", lambda r: r["p"]), ("own", lambda r: r["own"]), ("raw", lambda r: r.get("raw_own")), ("weighed", weighed))
print("S1a - LOG-LOSS / BRIER against the close, and the slope of the read's gap to the close (every side with a closing price)\n")
cells = 0
for lg in LG:
    base = [r for r in R if r["league"] == lg and r.get("p_market")]
    print(f"== {lg} ({len(base)} sides)")
    for nm, f in READS:
        for grp, sub in (("all", base), ("train", [r for r in base if r["half"] == "train"]), ("held", [r for r in base if r["half"] == "held"]),
                         ("NOW", [r for r in base if r["half"] == "now"])):
            rs = [r for r in sub if f(r) is not None]
            if len(rs) < 100:
                continue
            cells += 1
            b, z = slope(rs, f)
            mg = sum(abs(f(r) - r["p_market"]) for r in rs) / len(rs)
            print(f"  {nm:8s} {grp:5s} n {len(rs):6d} | log-loss read {ll(rs, f):.4f} close {ll(rs, lambda r: r['p_market']):.4f} ({'WORSE' if ll(rs, f) > ll(rs, lambda r: r['p_market']) else 'better'} {1e4 * (ll(rs, f) - ll(rs, lambda r: r['p_market'])):+6.1f}) "
                  f"| Brier {br(rs, f):.4f} vs {br(rs, lambda r: r['p_market']):.4f} | avg |gap| {100 * mg:4.1f} pts | slope b {b:+.2f} (z {z:+.1f})")
    print()

print("\nS1b - WHERE THE READ IS OVER-CONFIDENT: the gap (read - close, points) binned; what the close expected, what the read expected, what happened")
BINS = ((-99, -10), (-10, -6), (-6, -3), (-3, -1), (-1, 1), (1, 3), (3, 6), (6, 10), (10, 15), (15, 99))
for lg in LG:
    for nm, f in READS:
        for sidenm, sel in (("dogs +100..+350", lambda r: 100 <= r["odds"] <= 350), ("favs -150..-101", lambda r: -150 <= r["odds"] <= -101)):
            rs = [r for r in R if r["league"] == lg and r.get("p_market") and f(r) is not None and sel(r)]
            if len(rs) < 200:
                continue
            print(f"== {lg} {nm} - {sidenm} ({len(rs)})")
            for lo, hi in BINS:
                sub = [r for r in rs if lo <= 100 * (f(r) - r["p_market"]) < hi]
                if len(sub) < 25:
                    continue
                cells += 1
                o = A.st(sub)
                rd = sum(f(r) for r in sub)
                nw = A.st([r for r in sub if r["half"] == "now"])
                print(f"   gap {lo:+4d}..{hi:+4d}: n {o['n']:5d} won {o['w']:5d} | close expected {o['exp']:7.1f} (z {o['z']:+5.2f}) | the read expected {rd:7.1f} | flat {o['roi']:+6.1f}% | NOW {A.s(nw, 1)}")
print(f"\ncells read: {cells}")
