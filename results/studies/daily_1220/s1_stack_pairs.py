"""12/20 daily studies S1 / S2 - THE ½u SPREAD STACK PLAY BY WHAT ITS STACK IS MADE OF, AND BY THE NIGHT.
Yesterday's three stack plays all lost (by 28, 22 and 8) and all three stood on "across the hot-ATS side"; two of them
(Xavier, Ohio State) and two of today's (Army, Bryant) are the same PAIR and nothing else: across the hot-ATS side
(+0.03) + across a team lucky from three (+0.02) = exactly the +0.05 a play needs. Both halves of that pair say the
same thing about the same opponent - "they have been running hot, it comes back down" - so the question never asked:
is the pair one fact counted twice?  The 12/17 replay cut the pool by the number, the month, the floor, how MANY
weights fired and each term taken out - never by WHICH weights make the stack, and never by the night.
The rig: the 12/17 rows (funnel7.py - every college hoops spread side the board today's code would have seen, the
closing number, 2021-22 -> 12/16/2026; ~/.cache/d503_daily1217/rows). A = 2021-22 .. 2024-25 (the weights were fit
with these seen), B = 2025-26 + this season (the clean half). Cells fixed before the run:
  s1  the pool (stack +0.05 or more) by its make-up: the regression pair alone / only "comes back down" terms
      (hot-ATS, lucky from three) / at least one STATE term (the man who sat, the glass, the top-25 road team, the
      tune-up, the deep team) / each two-term pair with 40+ plays
  s2  the posted plays by the night: 3-play nights 3-0 / 2-1 / 1-2 / 0-3 against independent plays at the posted rate;
      the same for nights whose three plays all carry the hot-ATS term
python results/studies/daily_1220/s1_stack_pairs.py"""
import importlib.util
import math
import os
import random
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("s_stack", os.path.join(HERE, "..", "daily_1217", "s_stack.py"))
ss = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ss)
E = 1e-9
NAMES = ("sat", "glass", "ats", "ranked", "tuneup", "deep", "three")
STATE = ("sat", "glass", "ranked", "tuneup", "deep")


def parts(r):
    x = r["x"]
    d = {}
    d["sat"] = (-0.03 if x.get("top_out") else 0.0) + (0.03 if x.get("opp_top_out") and not x.get("top_out") else 0.0)
    rg = x.get("reb_gap")
    d["glass"] = 0.0 if rg is None else 0.02 if rg >= 6 else -0.02 if rg <= -6 else 0.0
    ag = x.get("ats_gap")
    d["ats"] = 0.0 if ag is None else -0.03 if ag >= 3 else 0.03 if ag <= -3 else 0.0
    d["ranked"] = -0.03 if x.get("ranked_road") else 0.03 if x.get("vs_ranked_road") else 0.0
    d["tuneup"] = r["rw"].get("tuneup", 0.0)
    d["deep"] = r["rw"].get("deep", 0.0)
    d["three"] = round(r["stack"] - sum(d.values()), 3)
    return d


def main():
    say, line, st, f1 = ss.say, ss.line, ss.st, ss.f1
    R = ss.load()
    for r in R:
        r["parts"] = parts(r)
        r["pos"] = tuple(k for k in NAMES if r["parts"][k] > E)
        r["neg"] = tuple(k for k in NAMES if r["parts"][k] < -E)
    P = [r for r in R if r["stack"] >= 0.05 - E]
    posted = [r for r in R if r.get("kind") == "stackplay"]
    say(f"rows: {len(R)} spread sides, {min(r['date'] for r in R)} -> {max(r['date'] for r in R)}; the pool {len(P)}, the posted plays {len(posted)}")
    say("\n== THE BASE")
    line("stack +0.05 or more (the play pool)", P, R)
    line("the replay's POSTED stack plays", posted, R)

    say("\n== S1 THE POOL BY WHAT THE STACK IS MADE OF (placebo: a random draw of the same size from the pool)")
    pair = [r for r in P if set(r["pos"]) == {"ats", "three"} and not r["neg"]]
    line("THE REGRESSION PAIR ALONE: across hot-ATS + across lucky-from-three", pair, P, fade=True)
    line("  the same, a point worse than the close", ss.worse(pair))
    line("  the same, the posted plays only", [r for r in pair if r.get("kind") == "stackplay"], posted, fade=True)
    only = [r for r in P if not any(k in STATE for k in r["pos"])]
    line("only 'comes back down' terms for it (hot-ATS / three), any against", only, P, fade=True)
    some = [r for r in P if any(k in STATE for k in r["pos"])]
    line("at least one STATE term for it (sat / glass / ranked / tune-up / deep)", some, P)
    line("  ... and the hot-ATS term too", [r for r in some if "ats" in r["pos"]], P)
    line("  ... and no hot-ATS term", [r for r in some if "ats" not in r["pos"]], P)
    line("the hot-ATS term for it, lucky-from-three NOT", [r for r in P if "ats" in r["pos"] and "three" not in r["pos"]], P)
    line("lucky-from-three for it, the hot-ATS term NOT", [r for r in P if "three" in r["pos"] and "ats" not in r["pos"]], P)
    say("  -- every make-up with 40+ plays in the pool")
    c = Counter((r["pos"], r["neg"]) for r in P)
    for (pos, neg), n in c.most_common():
        if n < 40:
            continue
        rs = [r for r in P if r["pos"] == pos and r["neg"] == neg]
        line("  +" + " +".join(pos) + (" | -" + " -".join(neg) if neg else ""), rs, P, fade=st(rs)[2] < st(P)[2])
    say("  -- the pair by the size of the hot-ATS gap behind it (is a bigger gap a better pair?)")
    for lo, hi in ((-99, -6), (-6, -4.5), (-4.5, -3 + E)):
        line(f"  the pair, the gap {lo if lo > -99 else 'under'} .. {hi:.1f}", [r for r in pair if lo < (r['x'].get('ats_gap') or 0) <= hi], P, fade=True)
    say("  -- the pair by the month")
    for m in ("11", "12", "01", "02", "03"):
        line(f"  the pair, month {m}", [r for r in pair if r["date"][5:7] == m], P, fade=True)
    say("  -- does the three-point half add anything to a hot-ATS side? (sides the hot-ATS term is FOR, any stack)")
    A = [r for r in R if "ats" in r["pos"]]
    line("across the hot-ATS side, every one", A, R)
    line("  ... across a lucky-from-three team too", [r for r in A if "three" in r["pos"]], A)
    line("  ... the three-point term silent", [r for r in A if r["parts"]["three"] == 0], A)
    line("  ... the three-point term AGAINST (we are the lucky ones)", [r for r in A if "three" in r["neg"]], A, fade=True)
    T = [r for r in R if "three" in r["pos"]]
    line("across a lucky-from-three team, every one", T, R)
    line("  ... the hot-ATS term silent", [r for r in T if r["parts"]["ats"] == 0], T)

    say("\n== S1b JANUARY (drawn AFTER the table above showed the pair flat in January - the 12/17 S4 watch: the pool 249-220 there)")
    J = [r for r in P if r["date"][5:7] == "01"]
    line("the pool in January", J, P, fade=True)
    line("  the regression pair alone", [r for r in J if r in pair], P, fade=True)
    line("  every other play in the pool", [r for r in J if r not in pair], P)
    line("    ... with the hot-ATS term", [r for r in J if r not in pair and "ats" in r["pos"]], P)
    line("    ... without it", [r for r in J if r not in pair and "ats" not in r["pos"]], P)
    for nm, k in (("across the hot-ATS side, every side (any stack)", "ats"), ("across a lucky-from-three team, every side (any stack)", "three")):
        say(f"  -- {nm}, by month")
        for m in ("12", "01", "02", "03"):
            line(f"  month {m}", [r for r in R if k in r["pos"] and r["date"][5:7] == m], [r for r in R if k in r["pos"]], fade=m == "01")
    say("  -- the pair in January by the first / second half of the month, and league games (both teams' league from the row, when it has it)")
    line("  the pair, Jan 1-15", [r for r in pair if r["date"][5:7] == "01" and r["date"][8:10] <= "15"], P, fade=True)
    line("  the pair, Jan 16-31", [r for r in pair if r["date"][5:7] == "01" and r["date"][8:10] > "15"], P, fade=True)
    line("  the pair, Feb-Mar", [r for r in pair if r["date"][5:7] in ("02", "03", "04")], P)
    line("  the pool without the pair, Feb-Mar", [r for r in P if r not in pair and r["date"][5:7] in ("02", "03", "04")], P)
    line("  the pool without the pair, Nov-Dec", [r for r in P if r not in pair and r["date"][5:7] in ("11", "12")], P)

    say("\n== S2 THE POSTED PLAYS BY THE NIGHT")
    for label, days_ in (("every 2-play night of the replay (its cap was 2 a night)", None),):
        ss.CELLS[0] += 1
        by2 = defaultdict(list)
        for r in posted:
            by2[r["date"]].append(r)
        dd = [d for d in by2 if len(by2[d]) == 2]
        k2 = Counter(sum(r["won"] for r in by2[d]) for d in dd)
        pp = sum(sum(r["won"] for r in by2[d]) for d in dd) / (2 * len(dd))
        say(f"  {label}: {len(dd)} nights, covered {100 * pp:.1f}% | 2-0 {k2[2]} (independent {len(dd) * pp * pp:.1f}) · 1-1 {k2[1]} "
            f"({len(dd) * 2 * pp * (1 - pp):.1f}) · 0-2 {k2[0]} ({len(dd) * (1 - pp) ** 2:.1f})")
        both = [d for d in dd if all("ats" in r["pos"] for r in by2[d])]
        k3 = Counter(sum(r["won"] for r in by2[d]) for d in both)
        p3 = sum(sum(r["won"] for r in by2[d]) for d in both) / max(1, 2 * len(both))
        say(f"  ... both plays across a hot-ATS side: {len(both)} nights, covered {100 * p3:.1f}% | 2-0 {k3[2]} ({len(both) * p3 * p3:.1f}) · 1-1 {k3[1]} "
            f"({len(both) * 2 * p3 * (1 - p3):.1f}) · 0-2 {k3[0]} ({len(both) * (1 - p3) ** 2:.1f})")
    # the pool's top three a night (the live cap from 11/15): the stack, then how many weights
    ss.CELLS[0] += 1
    byp = defaultdict(list)
    for r in P:
        byp[r["date"]].append(r)
    t3 = {d: sorted(v, key=lambda r: (-r["stack"], -(r.get("stack_n") or 0), r["gid"]))[:3] for d, v in byp.items() if len(v) >= 3}
    k = Counter(sum(r["won"] for r in v) for v in t3.values())
    pp = sum(sum(r["won"] for r in v) for v in t3.values()) / (3 * len(t3))
    say(f"  the pool's top three a night (the live cap): {len(t3)} nights, covered {100 * pp:.1f}% | 3-0 {k[3]} (independent "
        f"{len(t3) * pp ** 3:.1f}) · 2-1 {k[2]} ({len(t3) * 3 * pp * pp * (1 - pp):.1f}) · 1-2 {k[1]} ({len(t3) * 3 * pp * (1 - pp) ** 2:.1f}) · "
        f"0-3 {k[0]} ({len(t3) * (1 - pp) ** 3:.1f})")
    by = defaultdict(list)
    for r in posted:
        by[r["date"]].append(r)
    p = sum(r["won"] for r in posted) / len(posted)
    days = sorted(by)
    say(f"  nights: {len(days)}; by plays a night: " + ", ".join(f"{i}: {sum(1 for d in days if len(by[d]) == i)}" for i in (1, 2, 3)))
    # the worst run of nights at ½u flat, the replay's posted plays
    run = worst = 0.0
    for d in days:
        run = min(0.0, run + 0.5 * sum(r["pf"] for r in by[d]))
        worst = min(worst, run)
    say(f"  the posted plays at ½u flat: {0.5 * sum(r['pf'] for r in posted):+.1f}u on {0.5 * len(posted):.0f}u, the worst stretch {worst:+.1f}u; "
        f"the posted rate {100 * p:.1f}%")
    # how ordinary is 19-16 (the live record) at the posted rate?
    n, w = 35, 19
    tail = sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(w + 1))
    say(f"  live 19-16: at the replay's posted rate a 35-play stretch is 19 wins or fewer {100 * tail:.0f}% of the time")
    # every 35-play window of the replay's posted plays
    seq = [r["won"] for r in sorted(posted, key=lambda r: (r["date"], r["gid"]))]
    win = [sum(seq[i:i + 35]) for i in range(len(seq) - 34)]
    say(f"  the replay's own 35-play windows: {sum(1 for x in win if x <= 19)} of {len(win)} at 19 wins or fewer, the worst {min(win)}-{35 - min(win)}")
    say(f"\ncells read: {ss.CELLS[0]}")
    open(os.path.join(HERE, "s1_stack_pairs_out.txt"), "w").write("\n".join(ss.out) + "\n")


if __name__ == "__main__":
    random.seed(7)
    main()
