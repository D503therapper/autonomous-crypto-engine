"""12/21 - THE WEEKLY SIZING + EDGES REVIEW - S5: THE ½u SPREAD STACK PLAY - THE NIGHTLY CAP AND THE 1u ON 3+ WEIGHTS,
READ TOGETHER (questions 1 and 3 - they pull on the same plays). The 12/17 rows (daily_1217/funnel7.py: every college
hoops spread side today's code would have seen, 2021-22 -> 12/16/2026, the closing number and its own juice; rows in
~/.cache/d503_daily1217/rows - no new pull, no rebuild). A = 2021-22 .. 2024-25 (the stack's weights were fit with
these seen), B = 2025-26 + this season (the clean half).
The play pool = stack +0.05 or more at a price the play takes (0.56 x the price > 1, about -127), never a trap, one a
game; the live order = the stack, then how many weights, then the spread rank.
Cells fixed before the run:
  a  the pool by HOW MANY WEIGHTS AGREE (2 / 3 / 4+) and by the stack's size (+0.05 / +0.06 / +0.07+) - is "3+" a dose or
     the stack's size by another name?
  b  the pool by its PLACE in the night's order (1st .. 3rd, 4th-5th, 6th-8th, 9th+)
  c  THE BOARD: cap 2 / 3 / 4 / 5 / 6 / 8 / none  x  size (½u flat | 1u on 3+ weights) - units, both halves, seasons,
     the worst stretch (night by night), the worst single night, a point worse than the close
  d  the units each change ADDS, on their own: both halves, seasons, a point worse, a placebo (a random same-size draw
     of pool plays)
python results/studies/weekly_1221/s5_stack.py"""
import importlib.util
import os
import random
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("s_stack", os.path.join(HERE, "..", "daily_1217", "s_stack.py"))
ss = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ss)
E = 1e-9
say, f1, st = ss.say, ss.f1, ss.st
YEARS = 5.3            # 2021-22 .. 2025-26 full + six weeks of this season


def order(v):
    return sorted(v, key=lambda r: (-r["stack"], -(r.get("stack_n") or 0), -(r.get("rank_p") or 0), r["gid"]))


def cell(name, rs, pool=None, fade=False):
    x = st(rs)
    if not x:
        say(f"  {name:<58} none")
        return
    n, w, roi = x
    w1 = st(ss.worse(rs))
    seas = sorted({r["s"] for r in rs})
    up = sum(1 for s in seas if st([r for r in rs if r["s"] == s])[2] > 0)
    pl = ""
    if pool is not None and n >= 20 and len(pool) > n:
        rnd = random.Random(1221)
        pf = [r["pf"] for r in pool]
        tot = roi * n / 100
        hit = sum(1 for _ in range(2000) if ((sum(rnd.sample(pf, n)) <= tot) if fade else (sum(rnd.sample(pf, n)) >= tot)))
        pl = f" | placebo {hit} of 2,000"
    say(f"  {name:<58} {f1(rs):<24} | A {f1([r for r in rs if r['h'] == 'A'])} / B {f1([r for r in rs if r['h'] == 'B'])} | "
        f"up {up}/{len(seas)} | 1pt worse {w1[1]}-{w1[0] - w1[1]} {w1[2]:+.1f}%{pl}")


def board(by, cap, size):
    """-> dict: the plays a night under `cap`, each at size(r)"""
    tot = risk = run = worst = wn = 0.0
    n = w = 0
    seas, hf, hr = defaultdict(float), defaultdict(float), defaultdict(float)
    worst_night = 0.0
    big = 0.0
    tot1 = 0.0
    for d in sorted(by):
        v = order(by[d])[:cap]
        x = sum(size(r) * r["pf"] for r in v)
        rk = sum(size(r) for r in v)
        big = max(big, rk)
        tot += x
        risk += rk
        n += len(v)
        w += sum(r["won"] for r in v)
        seas[v[0]["s"]] += x
        hf[v[0]["h"]] += x
        hr[v[0]["h"]] += rk
        run = min(0.0, run + x)
        worst = min(worst, run)
        worst_night = min(worst_night, x)
        for r in ss.worse(v):
            tot1 += size(r) * r["pf"]
    del wn
    return dict(n=n, w=w, tot=tot, risk=risk, worst=worst, wn=worst_night, big=big, seas=dict(seas), hf=dict(hf), hr=dict(hr), tot1=tot1)


def brow(name, o, base=None):
    s = (f"  {name:<34} {o['w']}-{o['n'] - o['w']} ({100 * o['w'] / o['n']:.1f}%) {o['tot']:+6.1f}u on {o['risk']:5.0f}u ({100 * o['tot'] / o['risk']:+5.1f}%) "
         f"= {o['tot'] / YEARS:+5.1f}u/season | A {o['hf'].get('A', 0):+5.1f}u ({100 * o['hf'].get('A', 0) / o['hr']['A']:+.1f}%) / B {o['hf'].get('B', 0):+5.1f}u ({100 * o['hf'].get('B', 0) / o['hr']['B']:+.1f}%) | "
         f"seasons " + " ".join(f"{k % 100}:{v:+.1f}" for k, v in sorted(o["seas"].items())) + f" | worst stretch {o['worst']:+5.1f}u, worst night {o['wn']:+.1f}u, most on a night {o['big']:.1f}u | 1pt worse {o['tot1']:+.1f}u")
    if base:
        s += f" | vs today {(o['tot'] - base['tot']) / YEARS:+.1f}u/season, worst x{o['worst'] / base['worst']:.2f}"
    return s


def main():
    R = ss.load()
    P0 = [r for r in R if r["stack"] >= 0.05 - E]
    P = [r for r in P0 if 0.56 * r["dec"] > 1 and not r.get("trap")]
    seen, Q = set(), []
    for r in order(P):
        if (r["date"], r["gid"]) not in seen:
            seen.add((r["date"], r["gid"]))
            Q.append(r)
    P = Q
    say(f"the raw pool (stack +0.05+): {len(P0)} sides; at a price the play takes, never a trap, one a game: {len(P)}")
    cell("the play pool", P, R)
    by = defaultdict(list)
    for r in P:
        by[r["date"]].append(r)
    say(f"nights with a play: {len(by)}; with 4+: {sum(len(v) >= 4 for v in by.values())}, 6+: {sum(len(v) >= 6 for v in by.values())}, "
        f"10+: {sum(len(v) >= 10 for v in by.values())}; the deepest night {max(len(v) for v in by.values())}")

    say("\n== a. BY HOW MANY WEIGHTS AGREE, AND BY THE STACK'S SIZE (placebo: a random same-size draw of pool plays)")
    n_of = lambda r: r.get("stack_n") or 0   # noqa: E731
    for nm, f in (("2 weights (or fewer)", lambda r: n_of(r) <= 2), ("3 weights", lambda r: n_of(r) == 3), ("4+ weights", lambda r: n_of(r) >= 4),
                  ("3+ weights", lambda r: n_of(r) >= 3)):
        cell(nm, [r for r in P if f(r)], P, fade=nm.startswith("2"))
    for nm, f in (("stack +0.05", lambda r: r["stack"] < 0.06 - E), ("stack +0.06", lambda r: 0.06 - E <= r["stack"] < 0.07 - E), ("stack +0.07 or more", lambda r: r["stack"] >= 0.07 - E)):
        cell(nm, [r for r in P if f(r)], P)
    say("  -- the two against each other")
    for a, fa in (("stack +0.05", lambda r: r["stack"] < 0.06 - E), ("stack +0.06+", lambda r: r["stack"] >= 0.06 - E)):
        for b, fb in (("2 weights", lambda r: n_of(r) <= 2), ("3+ weights", lambda r: n_of(r) >= 3)):
            cell(f"{a}, {b}", [r for r in P if fa(r) and fb(r)], P)
    say("  -- 3+ weights season by season")
    for s in sorted({r["s"] for r in P}):
        say(f"     {s}: 3+ {f1([r for r in P if r['s'] == s and n_of(r) >= 3])} | 2 {f1([r for r in P if r['s'] == s and n_of(r) <= 2])}")

    say("\n== b. BY ITS PLACE IN THE NIGHT'S ORDER (the live order)")
    place = {}
    for d, v in by.items():
        for i, r in enumerate(order(v)):
            place[id(r)] = i + 1
    for nm, lo, hi in (("1st", 1, 1), ("2nd", 2, 2), ("3rd", 3, 3), ("1st-3rd (today's board)", 1, 3), ("4th", 4, 4), ("5th", 5, 5), ("4th-5th", 4, 5),
                       ("6th-8th", 6, 8), ("9th and later", 9, 99), ("4th and later (what the cap leaves out)", 4, 99)):
        cell(nm, [r for r in P if lo <= place[id(r)] <= hi], P)
    out3 = [r for r in P if place[id(r)] >= 4]
    say("  -- the 4th and later: by how many weights")
    cell("4th and later, 2 weights", [r for r in out3 if n_of(r) <= 2], P)
    cell("4th and later, 3+ weights", [r for r in out3 if n_of(r) >= 3], P)

    say("\n== c. THE BOARD - the cap x the size")
    half = lambda r: 0.5                                       # noqa: E731
    three = lambda r: 1.0 if n_of(r) >= 3 else 0.5             # noqa: E731
    base = board(by, 3, half)
    say(brow("TODAY: cap 3, ½u flat", base))
    for cap in (2, 4, 5, 6, 8, 99):
        say(brow(f"cap {cap if cap < 99 else 'none'}, ½u flat", board(by, cap, half), base))
    say("")
    for cap in (3, 4, 5, 6, 8, 99):
        say(brow(f"cap {cap if cap < 99 else 'none'}, 1u on 3+ weights", board(by, cap, three), base))
    say("")
    say("  -- no cap on the count, a cap on the NIGHT'S UNITS (½u flat): the first N by the order")
    for capu in (2.0, 2.5, 3.0, 4.0):
        say(brow(f"at most {capu:g}u a night", board(by, int(capu / 0.5), half), base))

    say("\n== d. WHAT EACH CHANGE ADDS, ON ITS OWN")
    say("  -- the cap: the plays it adds (½u each)")
    for lo, hi, nm in ((4, 4, "cap 3 -> 4 adds the 4th"), (4, 5, "cap 3 -> 5 adds the 4th-5th"), (4, 6, "cap 3 -> 6 adds the 4th-6th"), (4, 99, "cap 3 -> none adds the 4th+")):
        cell(nm, [r for r in P if lo <= place[id(r)] <= hi], P)
    say("  -- the 1u: the extra ½u on a posted play (cap 3) with 3+ weights")
    cell("posted (1st-3rd), 3+ weights", [r for r in P if place[id(r)] <= 3 and n_of(r) >= 3], [r for r in P if place[id(r)] <= 3])
    cell("posted (1st-3rd), 2 weights", [r for r in P if place[id(r)] <= 3 and n_of(r) <= 2], [r for r in P if place[id(r)] <= 3], fade=True)
    say("  -- the clustering check: how the worst nights look with no cap")
    nights = sorted(((sum(0.5 * r["pf"] for r in v), d, len(v)) for d, v in by.items()))[:8]
    for x, d, n in nights:
        say(f"     {d}: {n} plays, {x:+.2f}u")
    open(os.path.join(HERE, "s5_stack.out"), "w").write("\n".join(ss.out) + "\n")


if __name__ == "__main__":
    main()


def months():
    """e. by month: the top three, the 4th and later, the 3+ weights (January is the pool's soft month - 12/17)"""
    R = ss.load()
    P = [r for r in R if r["stack"] >= 0.05 - E and 0.56 * r["dec"] > 1 and not r.get("trap")]
    by = defaultdict(list)
    for r in P:
        by[r["date"]].append(r)
    place = {}
    for d, v in by.items():
        for i, r in enumerate(order(v)):
            place[id(r)] = i + 1
    lines = ["", "== e. BY MONTH - the top three a night | the 4th and later | 3+ weights | 2 weights in the top three"]
    for m in ("11", "12", "01", "02", "03"):
        x = [r for r in P if r["date"][5:7] == m]
        lines.append(f"  month {m}: top three {f1([r for r in x if place[id(r)] <= 3])} | 4th+ {f1([r for r in x if place[id(r)] >= 4])} | "
                     f"3+ weights {f1([r for r in x if (r.get('stack_n') or 0) >= 3])} | 2 weights, top three {f1([r for r in x if place[id(r)] <= 3 and (r.get('stack_n') or 0) <= 2])}")
    x = [r for r in P if place[id(r)] >= 4]
    rnd = random.Random(1221)
    pf = [r["pf"] for r in R]
    tot = sum(r["pf"] for r in x)
    hit = sum(1 for _ in range(2000) if sum(rnd.sample(pf, len(x))) >= tot)
    lines.append(f"  the 4th and later against EVERY spread side: a random {len(x)} sides as good {hit} of 2,000")
    x = [r for r in P if (r.get("stack_n") or 0) >= 3]
    for nm, pool in (("the pool", P), ("every spread side", R)):
        pf = [r["pf"] for r in pool]
        tot = sum(r["pf"] for r in x)
        hit = sum(1 for _ in range(2000) if sum(rnd.sample(pf, len(x))) >= tot)
        lines.append(f"  3+ weights against {nm}: a random {len(x)} as good {hit} of 2,000")
    import math
    w, n = sum(r["won"] for r in x), len(x)
    p0 = sum(r["won"] for r in P if (r.get("stack_n") or 0) <= 2) / sum(1 for r in P if (r.get("stack_n") or 0) <= 2)
    lines.append(f"  3+ weights {w}-{n - w} against the 2-weight rate {100 * p0:.1f}%: z {(w - p0 * n) / math.sqrt(n * p0 * (1 - p0)):+.2f}")
    print("\n".join(lines))
    open(os.path.join(HERE, "s5_stack.out"), "a").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    months()
