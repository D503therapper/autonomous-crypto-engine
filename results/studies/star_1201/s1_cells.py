"""12/1 - WHICH ⭐s EARN 2u - S1: THE RAISE CELL BY CELL.
The owner, 12/1: "Run Fable. We need whatever's going to make me and the engine the most money." - settle the ⭐'s size.
Builds on weekly_1130 (its rig, its rows - ~/.cache/d503_dogs1117/rows, the board today's code builds 2023-10 -> 2026-11-29
at the close; nothing re-built). Yesterday's s3_star answered ONE cell (the read-4 hoops slot dog). NEW here:
  (1) the ⭐'s 2u raise as it fires today, by the kind it sits on, and the 11/17 raise (kind-first) by kind;
  (2) EVERY KIND THE RAISE CAN LAND ON, as a cell of its own: every play of the kind at +150 or shorter, ⭐ or not (11/22:
      the ⭐ picks no better play than the rest of its kind - so the kind's own record is what a 2u stands on), and the
      same kind on the days the ⭐ CAN land on it (no play on the board 2u by its own size);
  (3) the placebo both ways: against a random same-size draw of the plays under 2u, and of the plays that ARE 2u.
Usage: python results/studies/star_1201/s1_cells.py > results/studies/star_1201/s1_cells.out"""
import os
import random
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "weekly_1130"))
import tlib as T  # noqa: E402

P, NL, half, flat, line, k, M = T.P, T.NL, T.half, T.flat, T.line, T.k, T.M
B = T.B


def fam(r):
    """the kind a ⭐'s 2u can sit on, the way the rule would name it"""
    kk = k(r)
    if kk == "Dog - NBA":
        return "Dog of the Day - NBA"
    if kk.startswith("Dog - "):
        return "Dog of the Day - " + kk[6:]
    return kk


def addline(nm, rs, pool_lo, pool_own=None, to=2.0):
    """the ADDED units when these plays go from their own size to `to`"""
    nl = [r for r in rs if half(r["date"]) != "live" and r["u0"] < to]
    if not nl:
        print(f"  {nm:50s}   0 plays")
        return
    adds = [to - r["u0"] for r in nl]
    o = {}
    for h in ("train", "held"):
        x = [(r, a) for r, a in zip(nl, adds) if half(r["date"]) == h]
        o[h] = (sum(a * flat(r) for r, a in x), sum(a for _, a in x), len(x), sum(r["result"] == "won" for r, _ in x))
    mine = o["train"][0] + o["held"][0]
    w1 = sum(a * T.D.flat(r, 1.0) for r, a in zip(nl, adds))
    seas = defaultdict(float)
    for r, a in zip(nl, adds):
        seas[T.season(r["date"])] += a * flat(r)

    def plc(pool):
        pool = [r for r in pool if half(r["date"]) != "live"]
        if len(pool) <= len(adds):
            return "   -"
        fl = [flat(r) for r in pool]
        rnd = random.Random(1201)
        return f"{sum(1 for _ in range(2000) if sum(a * b for a, b in zip(adds, rnd.sample(fl, len(adds)))) >= mine - 1e-9):4d}"
    per = defaultdict(float)
    for r in nl:
        per[r["date"]] += to * flat(r)
    lv = [r for r in rs if half(r["date"]) == "live"]
    print(f"  {nm:50s} {len(nl):3d} plays {sum(r['result'] == 'won' for r in nl):3d}-{sum(r['result'] != 'won' for r in nl):<3d}"
          f"| added {mine:+6.1f}u on {sum(adds):5.1f}u ({M.roi(mine, sum(adds)):+6.1f}%)"
          f" | train {o['train'][3]}-{o['train'][2] - o['train'][3]} ({M.roi(o['train'][0], o['train'][1]):+6.1f}%)"
          f" | HELD {o['held'][3]}-{o['held'][2] - o['held'][3]} ({M.roi(o['held'][0], o['held'][1]):+6.1f}%)"
          f" | 1pt worse {M.roi(w1, sum(adds)):+6.1f}% | up {sum(v > 0 for v in seas.values())}/{len(seas)}"
          f" | placebo vs plays under 2u {plc(pool_lo)}" + (f", vs its own kind {plc(pool_own)}" if pool_own is not None else "")
          + f" /2,000 | its worst stretch at {to:g}u {T.worst(per):+5.1f}u | replay-live {sum(r['result'] == 'won' for r in lv)}-{sum(r['result'] != 'won' for r in lv)}")


SUB2 = [r for r in NL if r["u0"] < 2]
TWO = [r for r in NL if T.tier(r["u0"]) == "2u"]
BIG_DAY = {d for d, ps in T.ALL.items() if any(x["u0"] >= 2 for x in ps)}      # a play 2u by its own size is up

if __name__ == "__main__":
    print("===== (1) THE ⭐'S 2u RAISE AS IT FIRES TODAY (the biggest play first, 11/22) - by the kind it sits on")
    R = T.RAISED
    addline("THE WHOLE RAISE", R, SUB2)
    for f in sorted({fam(r) for r in R}):
        addline("   " + f, [r for r in R if fam(r) == f], SUB2, [r for r in NL if fam(r) == f and r["odds"] <= 150])
    print("   by season, the added units: " + "  ".join(
        f"{s} {sum((r['u'] - r['u0']) * flat(r) for r in R if T.season(r['date']) == s and half(r['date']) != 'live'):+.1f}u"
        for s in sorted({T.season(r['date']) for r in R if half(r['date']) != 'live'})))

    print("\n===== (1b) THE 11/17 RAISE THE WAY IT WAS SIZED (the ⭐ kind-first: the Lock, then the Dog ...) on these rows - by kind")
    KF = B.pick(B.kind_first)
    RK = [r for r in KF.values() if T.raise_ok(r) and r["u0"] < 2]
    addline("THE WHOLE RAISE, kind-first", RK, SUB2)
    for f in sorted({fam(r) for r in RK}):
        addline("   " + f, [r for r in RK if fam(r) == f], SUB2, [r for r in NL if fam(r) == f and r["odds"] <= 150])

    print("\n===== (2) EVERY KIND THE RAISE CAN LAND ON - the kind's own record at +150 or shorter, ⭐ or not (flat)")
    ELIG = [r for r in P if T.raise_ok(r) and r["u0"] < 2]
    fams = sorted({fam(r) for r in ELIG}, key=lambda f: -len([r for r in ELIG if fam(r) == f]))
    for f in fams:
        rs = [r for r in ELIG if fam(r) == f]
        line(f, rs, w=50)
        line("   ... on a day nothing is 2u by itself", [r for r in rs if r["date"] not in BIG_DAY], w=50)
        line("   ... in the ⭐'s pool (read over the price)", [r for r in rs if any(r is x for x in T.POOL.get(r["date"]) or [])], w=50)
        print(f"      placebo, flat: a random same-size draw of the plays under 2u as good {T.placebo(rs, SUB2)} of 2,000"
              f" | of the plays that ARE 2u {T.placebo(rs, TWO)} of 2,000")
    line("ALL of them together", ELIG, w=50)
    line("the plays 2u by their own size (the yardstick)", TWO, w=50)
    line("   ... at +150 or shorter", [r for r in TWO if r["odds"] <= 150], w=50)

    print("\n===== (3) EVERY KIND AT 2u - the added units if EVERY play of the kind at +150 or shorter were 2u (not only the ⭐)")
    for f in fams:
        addline(f, [r for r in ELIG if fam(r) == f], SUB2)

    print("\n===== (4) THE COLLEGE HOOPS DOG SLOT BY READ (the kind today's ⭐ sits on: UNC Greensboro +120, read 4, 1u)")
    slot = [r for r in P if r["kind"] == "ncaabplay" and r["odds"] >= 100]
    for nm, f in (("read 4 (1u)", lambda r: 4 <= (r.get("dog_read") or 0) < 5), ("read 5 (2u)", lambda r: 5 <= (r.get("dog_read") or 0) < 6),
                  ("read 6+ (2u)", lambda r: (r.get("dog_read") or 0) >= 6), ("road dog, read 3 (½u)", lambda r: (r.get("dog_read") or 0) < 4)):
        line(nm + ", every price", [r for r in slot if f(r)], w=50)
        line(nm + ", +100..+150", [r for r in slot if f(r) and r["odds"] <= 150], w=50)
    r4 = [r for r in slot if 4 <= (r.get("dog_read") or 0) < 5 and r["odds"] <= 150]
    line("read 4, +100..+150, true road", [r for r in r4 if not r["home"] and not r.get("neutral")], w=50)
    line("read 4, +100..+150, home", [r for r in r4 if r["home"] and not r.get("neutral")], w=50)
    line("read 4, +100..+150, neutral site", [r for r in r4 if r.get("neutral")], w=50)
    line("read 4, +100..+150, a day nothing is 2u", [r for r in r4 if r["date"] not in BIG_DAY], w=50)
