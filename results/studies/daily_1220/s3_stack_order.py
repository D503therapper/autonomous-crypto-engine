"""12/20 daily studies S3 - WHICH STACK PLAYS THE CAP KEEPS. Today Arizona St -13.5 (the 13:38 preview's third play)
lost the three-a-night cap to Army +21.5 on the order - the stack, then how many weights, then the SPREAD RANK - all
three at +0.05 on two weights, so the rank decided. Never asked: inside the play pool, does the spread rank order
winners? (If it doesn't, the cap is a coin between equal stacks - fine. If it runs backwards, the order is costing.)
The 12/17 rows; A = 2021-22 .. 2024-25, B = 2025-26 + this season. Cells fixed before the run:
  the pool by thirds of the spread rank inside its own night's pool / across the whole pool; the plays the replay
  POSTED against the pool sides the cap left out; nights with 4+ in the pool: the top 3 by the live order against the
  ones left out; the same nights, 3 picked at random (2,000 draws)
python results/studies/daily_1220/s3_stack_order.py"""
import importlib.util
import os
import random
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("s_stack", os.path.join(HERE, "..", "daily_1217", "s_stack.py"))
ss = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ss)
E = 1e-9


def main():
    say, line, st = ss.say, ss.line, ss.st
    R = ss.load()
    P = [r for r in R if r["stack"] >= 0.05 - E]
    say(f"the pool: {len(P)} sides")
    line("the pool", P, R)
    rk = sorted(r["rank_p"] for r in P if r.get("rank_p") is not None)
    a, b = rk[len(rk) // 3], rk[2 * len(rk) // 3]
    say(f"\n== the pool by thirds of the spread rank (cuts {a:.3f} / {b:.3f})")
    line("the bottom third", [r for r in P if (r.get("rank_p") or 0) < a], P, fade=True)
    line("the middle third", [r for r in P if a <= (r.get("rank_p") or 0) < b], P)
    line("the top third", [r for r in P if (r.get("rank_p") or 0) >= b], P)
    by = defaultdict(list)
    for r in P:
        by[r["date"]].append(r)
    order = lambda v: sorted(v, key=lambda r: (-r["stack"], -(r.get("stack_n") or 0), -(r.get("rank_p") or 0), r["gid"]))   # noqa: E731
    say("\n== nights with 4 or more in the pool: the live order's top three against the ones it leaves out")
    big = {d: order(v) for d, v in by.items() if len(v) >= 4}
    top = [r for v in big.values() for r in v[:3]]
    rest = [r for v in big.values() for r in v[3:]]
    allb = top + rest
    line(f"the top three ({len(big)} nights)", top, allb)
    line("the ones left out", rest, allb, fade=True)
    tie = [(v[:3], v[3:]) for v in big.values()]
    # the plays where ONLY the rank decided: the last one in and the first one out share the stack and the count
    edge_in = [v[2] for v in big.values() if (v[2]["stack"], v[2].get("stack_n")) == (v[3]["stack"], v[3].get("stack_n"))]
    edge_out = [v[3] for v in big.values() if (v[2]["stack"], v[2].get("stack_n")) == (v[3]["stack"], v[3].get("stack_n"))]
    line("the last one IN when only the rank decided", edge_in, allb)
    line("the first one OUT when only the rank decided", edge_out, allb)
    del tie
    rnd = random.Random(7)
    got = sum(r["pf"] for r in top)
    hit = 0
    for _ in range(2000):
        t = sum(r["pf"] for v in big.values() for r in rnd.sample(v, 3))
        hit += t >= got
    say(f"  three picked at random on the same nights do as well as the live order {hit} of 2,000 times")
    say("\n== the replay's posted plays against the pool sides it did not post (its cap was two a night)")
    line("posted", [r for r in P if r.get("kind") == "stackplay"], P)
    line("in the pool, not posted", [r for r in P if r.get("kind") != "stackplay"], P)
    say(f"\ncells read: {ss.CELLS[0]}")
    open(os.path.join(HERE, "s3_stack_order_out.txt"), "w").write("\n".join(ss.out) + "\n")


if __name__ == "__main__":
    main()


def cap_table():
    """the pool at ½u flat under a cap of 2 / 3 / 4 / none a night (the live order): units, the worst stretch by night"""
    R = ss.load()
    P = [r for r in R if r["stack"] >= 0.05 - E]
    by = defaultdict(list)
    for r in P:
        by[r["date"]].append(r)
    lines = ["", "== the pool at ½u flat by the nightly cap (the live order; the worst stretch night by night)"]
    for cap in (2, 3, 4, 99):
        tot = run = worst = 0.0
        n = w = 0
        seas = defaultdict(float)
        for d in sorted(by):
            v = sorted(by[d], key=lambda r: (-r["stack"], -(r.get("stack_n") or 0), -(r.get("rank_p") or 0), r["gid"]))[:cap]
            x = 0.5 * sum(r["pf"] for r in v)
            tot += x
            n += len(v)
            w += sum(r["won"] for r in v)
            seas[v[0]["s"]] += x
            run = min(0.0, run + x)
            worst = min(worst, run)
        lines.append(f"  cap {cap if cap < 99 else 'none'}: {w}-{n - w} ({100 * w / n:.1f}%), {tot:+.1f}u on {0.5 * n:.0f}u ({100 * tot / (0.5 * n):+.1f}%), "
                     f"the worst stretch {worst:+.1f}u | by season " + " ".join(f"{s % 100}:{seas[s]:+.1f}" for s in sorted(seas)))
    extra = [r for d in by for r in sorted(by[d], key=lambda r: (-r["stack"], -(r.get("stack_n") or 0), -(r.get("rank_p") or 0), r["gid"]))[3:]]
    lines.append(f"  the 4th and later side a night: {sum(r['won'] for r in extra)}-{len(extra) - sum(r['won'] for r in extra)}, "
                 f"a point worse than the close: " + ss.f1(ss.worse(extra)))
    print("\n".join(lines))
    open(os.path.join(HERE, "s3_stack_order_out.txt"), "a").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    cap_table()
