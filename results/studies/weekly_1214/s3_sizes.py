"""12/14 - THE WEEKLY SIZING + EDGES REVIEW - S3: EVERY SIZE THE BRIEF ASKS ABOUT, ON THE REPLAY BOARD
(tlib: the board today's code builds, 2023-10 -> 2026-11-29 at the close, the 11/30 rows - not re-built - with today's
sizes: the 12/1 ⭐ rule in). For each size that could come DOWN (the skeptic's audit's question) and each that the
brief names: the cell's record by half, a point worse, seasons, a placebo against the plays of the tier BELOW it
(does the bigger size sit on a better bet than the smaller plays?), and the board's money / worst stretch if it moved.
THE STANDING BAR for a move either way: both halves, most seasons, placebo < 5% (100 of 2,000), the worst stretch no
deeper than today's x1.5, a point worse than the close.
Usage: python results/studies/weekly_1214/s3_sizes.py > results/studies/weekly_1214/s3_sizes.out"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tlib as T  # noqa: E402

P, NL, half, flat, line, k = T.P, T.NL, T.half, T.flat, T.line, T.k
M = T.M


def plc(rs, pool, seed=1214):
    """how many of 2,000 random same-size draws from `pool` do as well as rs (flat, train + held)"""
    return T.placebo(rs, pool, seed=seed)


def plc_low(rs, pool, seed=1214):
    """... do as BADLY (for a size that might come down)"""
    rs = [r for r in rs if half(r["date"]) != "live"]
    pool = [r for r in pool if half(r["date"]) != "live"]
    n = len(rs)
    if n < 5 or len(pool) <= n:
        return None
    mine = sum(flat(r) for r in rs) / n
    fl = [flat(r) for r in pool]
    rnd = random.Random(seed)
    return sum(1 for _ in range(2000) if sum(rnd.sample(fl, n)) / n <= mine + 1e-9)


half_u = [r for r in NL if r["u0"] < 0.75]
one_u = [r for r in NL if 0.75 <= r["u0"] < 1.25]
two_u = [r for r in NL if r["u0"] >= 1.75]
base = T.board(lambda r: r["u"])
print("==== THE BOARD TODAY")
print(T.brow("today's sizes (the 12/1 ⭐ rule in)", base))
print(T.brow("flat 1u a play", T.board(lambda r: 1.0), base))
print(T.brow("flat ½u a play", T.board(lambda r: 0.5), base))

print("\n==== (b) THE ⭐'S 2u ON A LOCK / A DOG OF THE DAY (the 12/1 rule) - the raise's own plays")
R = T.RAISED
line("the raised ⭐s (a ½u / 1u Lock or Dog -> 2u), flat", R)
for kk in sorted({k(r) for r in R}):
    line(f"   {kk}", [r for r in R if k(r) == kk])
adds = [(r, r["u"] - r["u0"]) for r in R if half(r["date"]) != "live"]
tot = sum(a * flat(r) for r, a in adds)
tr = sum(a * flat(r) for r, a in adds if half(r["date"]) == "train")
print(f"   the ADDED units: {tot:+.1f}u on {sum(a for _, a in adds):.1f}u | train {tr:+.1f}u | held {tot - tr:+.1f}u")
sub2 = [r for r in NL if r["u0"] < 2]
fl = [flat(r) for r in sub2]
rnd = random.Random(1214)
hit = sum(1 for _ in range(2000) if sum(a * b for (_, a), b in zip(adds, rnd.sample(fl, len(adds)))) >= tot - 1e-9)
print(f"   the same added units dealt to a random play under 2u: as good {hit} of 2,000")
stars = list(T.STAR.values())
line("every ⭐, flat", stars)
line("every ⭐ at the units it carries", stars, units=lambda r: r["u"])
line("   the ⭐ carrying 2u", [r for r in stars if r["u"] >= 1.75])
line("   the ⭐ carrying 2u by its OWN size (no raise)", [r for r in stars if r["u0"] >= 1.75])
line("every other unit play, flat", [r for r in P if not r["star"]])
print(T.brow("the ⭐ a label (no raise at all)", T.board(lambda r: r["u0"]), base))

print("\n==== (d) THE HOCKEY DOG, THE 💎 AND THE RUNNER-UP")
hd = [r for r in P if k(r) == "Dog - hockey +100..+150"]
mx = [r for r in P if r["max"]]
ru = [r for r in P if k(r) == "runner-up dog - hockey" and r["u0"] >= 1.75]
ru_all = [r for r in P if k(r) == "runner-up dog - hockey"]
line("the hockey Dog +100..+150 (2u)", hd)
print(f"     against a random draw of the ½u plays: as good {plc(hd, half_u)} of 2,000, as bad {plc_low(hd, half_u)}; of the 1u plays: as good {plc(hd, one_u)}, as bad {plc_low(hd, one_u)}; of the OTHER 2u plays: as bad {plc_low(hd, [r for r in two_u if k(r) != 'Dog - hockey +100..+150'])}")
line("the 💎 cell (2u since 11/25)", mx)
line("the hockey Dog +100..+150 and the 💎 together", hd + mx)
line("the short hockey runner-up (2u)", ru)
line("every hockey runner-up", ru_all)
line("the hockey Dog past +150 (½u)", [r for r in P if k(r) == "Dog - hockey +151..+350"])
print(T.brow("the hockey Dog +100..+150 at 1u", T.board(lambda r: 1.0 if k(r) == "Dog - hockey +100..+150" and not r["star"] else (min(r["u"], 2.0) if k(r) != "Dog - hockey +100..+150" else r["u"])), base))
print(T.brow("the hockey Dog +100..+150 at 1u, ⭐ or not", T.board(lambda r: 1.0 if k(r) == "Dog - hockey +100..+150" else r["u"]), base))
print(T.brow("the 💎 at 3u again", T.board(lambda r: 3.0 if r["max"] else r["u"]), base))
print(T.brow("the 💎 at 1u", T.board(lambda r: 1.0 if r["max"] else r["u"]), base))

print("\n==== (e) SHOULD ANY SIZE COME DOWN? - each 2u / 1u kind against the tier below it")
for nm, rs, below in (("the college hoops dog slot, read 5+ (2u)", [r for r in P if k(r) == "college hoops dog slot, read 5+"], one_u),
                      ("the college football Dog +100..+150 (2u)", [r for r in P if k(r) == "Dog - college football +100..+150"], one_u),
                      ("the 🔍 college hoops gap play (2u at a read of 6+)", [r for r in P if r["kind"] == "gap" and r["u0"] >= 1.75], one_u),
                      ("the 🔍 college hoops gap play (1u)", [r for r in P if r["kind"] == "gap" and r["u0"] < 1.75], half_u),
                      ("the college hoops dog slot, read 4 (1u)", [r for r in P if k(r) == "college hoops dog slot, read 4"], half_u),
                      ("the NBA favorite play (1u)", [r for r in P if k(r) == "NBA favorite play"], half_u),
                      ("the 2u tier, every play", [r for r in P if r["u0"] >= 1.75], one_u),
                      ("the 1u tier, every play", [r for r in P if 0.75 <= r["u0"] < 1.25], half_u)):
    line(nm, rs)
    print(f"     against a random same-size draw of the tier below: as good {plc(rs, below)} of 2,000, as bad {plc_low(rs, below)} of 2,000")
print(T.brow("every 2u play at 1u", T.board(lambda r: min(r["u"], 1.0)), base))
print(T.brow("every 1u play at ½u (the 2u plays stay)", T.board(lambda r: 0.5 if 0.75 <= r["u"] < 1.25 else r["u"]), base))
print(T.brow("the hoops slot at read 5+ 1u", T.board(lambda r: 1.0 if k(r) == "college hoops dog slot, read 5+" else r["u"]), base))
print(T.brow("the 🔍 hoops gap play 1u flat", T.board(lambda r: 1.0 if r["kind"] == "gap" else r["u"]), base))
print(T.brow("the 🔍 hoops gap play ½u flat", T.board(lambda r: 0.5 if r["kind"] == "gap" else r["u"]), base))
print(T.brow("no 🔍 hoops gap play", T.board(lambda r: 0.0 if r["kind"] == "gap" else r["u"]), base))

print("\n==== COULD ANY SIZE GO UP? (the two the 11/17 plan left 'next to earn it' and the hot live kinds)")
for nm, rs, same in (("the NBA favorite play (1u -> 2u?)", [r for r in P if k(r) == "NBA favorite play"], one_u),
                     ("the college hoops dog slot, read 4 (1u -> 2u?)", [r for r in P if k(r) == "college hoops dog slot, read 4"], one_u),
                     ("the hockey favorite value play (½u -> 1u?)", [r for r in P if k(r) == "value play - hockey favorite"], half_u),
                     ("the daily floor's hockey dog (½u -> 1u?)", [r for r in P if k(r) == "floor - hockey dog"], half_u)):
    line(nm, rs)
    print(f"     against a random same-size draw of its OWN tier: as good {plc(rs, same)} of 2,000")
