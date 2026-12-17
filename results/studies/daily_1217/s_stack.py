"""12/17 daily studies - THE ½u SPREAD STACK PLAY ON ITS OWN REPLAY (funnel7.py's rows: every college hoops spread side
the board today's code would have seen, 2023-24 -> 12/16/2026, at the closing number and its own juice).
Cells fixed before the run. A = the seasons 2021-22 .. 2024-25, B = 2025-26 + this season. The stack's weights were
fit with 2018-25 seen (b5's held-out half was 2023-25), so B is the clean half - said on every table.
  s1  the stack play pool (+0.05 or more) BY THE SIZE OF THE NUMBER (laying / getting 0.5-7, 7.5-14.5, 15+, 20+) -
      today's Oklahoma -26.5 and yesterday's Wright St -17.5; never cut before (the 11/13 "by the number" was the leans)
  s2  THE 12/5 BUILDING WEIGHT IN THE STACK (-0.02 on a home side laying points in a weak building, +0.02 on the visitor
      getting them) - "NOT in the stack until the stack play's own replay sees it"
  s3  every OTHER built spread-rank weight that is not in the stack, the same way (what it would add to / drop from
      the play pool)
  s4  the pool by month and by floor (home / road / neutral)
  s5  the pool by how many weights fired
python results/studies/daily_1217/s_stack.py"""
import glob
import json
import math
import os
import random
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = os.path.expanduser("~/.cache/d503_daily1217/rows")
E = 1e-9
out = []
CELLS = [0]


def say(s=""):
    print(s)
    out.append(s)


def season(d):
    return int(d[:4]) + (1 if d[5:7] >= "07" else 0)


def load():
    rows, seen = [], set()
    for f in sorted(glob.glob(ROWS + "/s?.jsonl")):
        for ln in open(f):
            if not ln.strip():
                continue
            r = json.loads(ln)
            k = (r["gid"], r["side"])
            if k in seen or r.get("result") not in ("won", "lost") or r.get("line") is None:
                continue
            seen.add(k)
            r["won"] = r["result"] == "won"
            r["pf"] = (r["dec"] - 1) if r["won"] else -1.0
            r["s"] = season(r["date"])
            r["h"] = "A" if r["s"] <= 2025 else "B"   # (A: 2021-22 .. 2024-25; B: 2025-26 + this season)
            r["stack"] = r.get("spread_stack") or 0.0
            r["x"] = r.get("x") or {}
            r["rw"] = r.get("rank_w") or {}
            rows.append(r)
    return rows


def st(rs):
    n = len(rs)
    if not n:
        return None
    w = sum(r["won"] for r in rs)
    return n, w, 100 * sum(r["pf"] for r in rs) / n


def f1(rs):
    x = st(rs)
    return "-" if not x else f"{x[1]}-{x[0] - x[1]} ({100 * x[1] / x[0]:.1f}%) {x[2]:+.1f}%"


def line(name, rs, pool=None, fade=False):
    CELLS[0] += 1
    x = st(rs)
    if not x:
        say(f"  {name:<62} none")
        return
    n, w, roi = x
    z = (w - 0.5 * n) / math.sqrt(0.25 * n)
    seas = " ".join(f"{s % 100}:{f1([r for r in rs if r['s'] == s]).split(' ')[0]}" for s in sorted({r['s'] for r in rs}))
    up = sum(1 for s in {r['s'] for r in rs} if st([r for r in rs if r['s'] == s])[2] > 0)
    pl = ""
    if pool is not None and n >= 30 and len(pool) > n:
        rnd = random.Random(7)
        pf = [r["pf"] for r in pool]
        tot = roi * n / 100
        hit = 0
        for _ in range(2000):
            t = sum(rnd.sample(pf, n))
            hit += (t <= tot) if fade else (t >= tot)
        pl = f" | placebo {hit} of 2,000"
    say(f"  {name:<62} {f1(rs):<26} z {z:+.1f} | A {f1([r for r in rs if r['h'] == 'A'])} / B {f1([r for r in rs if r['h'] == 'B'])} | {seas} ({up} up){pl}")


def worse(rs, pts=1.0):
    """the same sides graded a point worse than the close (pushes dropped)"""
    out_ = []
    for r in rs:
        try:
            hs, as_ = float(r["hs"]), float(r["as"])
        except (TypeError, ValueError, KeyError):
            continue
        m = (hs - as_ if r["side"] == "home" else as_ - hs) + r["line"] - pts
        if m == 0:
            continue
        out_.append(dict(r, won=m > 0, pf=(r["dec"] - 1) if m > 0 else -1.0))
    return out_


def band(r):
    a = abs(r["line"])
    if a < 0.25:
        return "pick'em"
    who = "laying" if r["line"] < 0 else "getting"
    return f"{who} " + ("0.5-7" if a <= 7 else "7.5-14.5" if a <= 14.5 else "15+")


def main():
    R = load()
    say(f"rows: {len(R)} college hoops spread sides with a result, {min(r['date'] for r in R)} -> {max(r['date'] for r in R)}; "
        f"by season: " + ", ".join(f"{s}: {sum(1 for r in R if r['s'] == s)}" for s in sorted({r['s'] for r in R})))
    P = [r for r in R if r["stack"] >= 0.05 - E]
    posted = [r for r in R if r.get("kind") == "stackplay"]
    say("\n== THE BASE")
    line("every spread side", R)
    line("stack +0.05 or more (the play pool)", P, R)
    line("  stack +0.05", [r for r in P if r["stack"] < 0.06 - E], R)
    line("  stack +0.06 or more", [r for r in P if r["stack"] >= 0.06 - E], R)
    line("the replay's POSTED stack plays (3 a night, the biggest first)", posted, R)
    line("stack +0.03..+0.04", [r for r in R if 0.03 - E <= r["stack"] < 0.05 - E], R)
    line("stack -0.05 or worse (the mirror)", [r for r in R if r["stack"] <= -0.05 + E], R, fade=True)

    say("\n== S1 THE PLAY POOL BY THE SIZE OF THE NUMBER (placebo: a random draw of the same size from the play pool)")
    for b in ("laying 0.5-7", "laying 7.5-14.5", "laying 15+", "getting 0.5-7", "getting 7.5-14.5", "getting 15+", "pick'em"):
        rs = [r for r in P if band(r) == b]
        line(b, rs, P, fade=st(rs) is not None and st(rs)[2] < st(P)[2])
    line("laying 20+", [r for r in P if r["line"] <= -20], P, fade=True)
    line("getting 20+", [r for r in P if r["line"] >= 20], P)
    line("every favorite in the pool", [r for r in P if r["line"] < 0], P, fade=True)
    line("every dog in the pool", [r for r in P if r["line"] > 0], P)
    say("  -- the same bands on EVERY spread side (what the number does with no stack)")
    for b in ("laying 0.5-7", "laying 7.5-14.5", "laying 15+", "getting 0.5-7", "getting 7.5-14.5", "getting 15+"):
        line(b, [r for r in R if band(r) == b])
    say("  -- the POSTED plays")
    for b in ("laying 0.5-7", "laying 7.5-14.5", "laying 15+", "getting 0.5-7", "getting 7.5-14.5", "getting 15+"):
        line(b, [r for r in posted if band(r) == b])

    say("\n== S2 / S3 THE BUILT RANK WEIGHTS THAT ARE NOT IN THE STACK - what each would do to the play pool")
    names = sorted({k for r in R for k in r["rw"]})
    say("  rank weights seen on the rows: " + ", ".join(names))
    INSTACK = {"top_out", "fable", "across", "tuneup", "deep"}
    for nm in [n for n in names if n not in INSTACK]:
        fo = [r for r in R if r["rw"].get(nm, 0) > 0]
        ag = [r for r in R if r["rw"].get(nm, 0) < 0]
        say(f"  -- {nm} (sizes: {sorted({r['rw'][nm] for r in R if nm in r['rw']})})")
        line(f"{nm}: every side it is FOR", fo, R)
        line(f"{nm}: every side it is AGAINST", ag, R, fade=True)
        line(f"{nm}: FOR, stack +0.05+ (already a play)", [r for r in fo if r["stack"] >= 0.05 - E], P)
        line(f"{nm}: AGAINST, stack +0.05+ (already a play)", [r for r in ag if r["stack"] >= 0.05 - E], P, fade=True)
        add = [r for r in fo if r["stack"] < 0.05 - E and r["stack"] + r["rw"][nm] >= 0.05 - E]
        drop = [r for r in ag if r["stack"] >= 0.05 - E and r["stack"] + r["rw"][nm] < 0.05 - E]
        line(f"{nm}: ADDED to the pool by the weight", add, R)
        line(f"{nm}: DROPPED from the pool by the weight", drop, P, fade=True)
        newp = [r for r in R if r["stack"] + r["rw"].get(nm, 0) >= 0.05 - E]
        line(f"{nm}: the NEW pool (stack with the weight in)", newp)

    say("\n== S3b THE STAR'S 2ND GAME BACK (built 11/4 on the seasons to 2024-25; 'add it when b5 is re-run') - the side ACROSS")
    fo = [r for r in R if r["rw"].get("star_back", 0) > 0]
    line("across a star's 2nd game back: every spread side", fo, R)
    line("  the seasons the 11/4 study never saw (2025-26, this one)", [r for r in fo if r["s"] >= 2026], [r for r in R if r["s"] >= 2026])
    line("  a point worse than the close", worse(fo))
    line("  laying points", [r for r in fo if r["line"] < 0], R)
    line("  getting points", [r for r in fo if r["line"] > 0], R)
    for nm, lo, hi in (("stack under 0 (the stack is AGAINST it)", -9, -0.001), ("stack 0..+0.01", -0.001, 0.015),
                       ("stack +0.02..+0.04 (the weight would make it a play)", 0.015, 0.045), ("stack +0.05+ (a play already)", 0.045, 9)):
        line(f"  {nm}", [r for r in fo if lo <= r["stack"] < hi], R)
    add = [r for r in fo if 0.015 <= r["stack"] < 0.045]
    line("ADDED, a point worse than the close", worse(add))
    drop = [r for r in R if r["rw"].get("star_back", 0) < 0 and r["stack"] >= 0.05 - E and r["stack"] - 0.03 < 0.05 - E]
    chg = add + [dict(r, won=not r["won"], pf=(0.909 if not r["won"] else -1.0)) for r in drop]
    line("THE CHANGE (added as bet + dropped as faded)", chg, R)
    newp = [r for r in R if r["stack"] + r["rw"].get("star_back", 0) >= 0.05 - E]
    for nm, pool_ in (("the pool today", P), ("the pool with the star's 2nd game back in", newp)):
        seq = sorted(pool_, key=lambda r: (r["date"], r["gid"]))
        run = peak = dd = 0.0
        for r in seq:
            run += 0.5 * r["pf"]
            peak = max(peak, run)
            dd = min(dd, run - peak)
        yrs = len({r["s"] for r in seq}) - 0.7                 # (this season is about a third of one)
        say(f"  {nm}: {f1(pool_)} | {run:+.1f}u at ½u on {len(seq)} plays, about {run / yrs:+.1f}u a season, worst stretch {dd:.1f}u")

    say("\n== S4 THE PLAY POOL BY MONTH AND BY FLOOR")
    for nm, fn in (("November", lambda r: r["date"][5:7] == "11"), ("December", lambda r: r["date"][5:7] == "12"),
                   ("January", lambda r: r["date"][5:7] == "01"), ("February", lambda r: r["date"][5:7] == "02"),
                   ("March-April", lambda r: r["date"][5:7] in ("03", "04")),
                   ("home (true floor)", lambda r: r["home"] and not r.get("neutral")),
                   ("road (true floor)", lambda r: not r["home"] and not r.get("neutral")),
                   ("neutral site", lambda r: bool(r.get("neutral")))):
        rs = [r for r in P if fn(r)]
        line(nm, rs, P, fade=st(rs) is not None and st(rs)[2] < st(P)[2])

    say("\n== S5 THE PLAY POOL BY HOW MANY WEIGHTS FIRED")
    for k in (1, 2, 3, 4):
        rs = [r for r in P if (r.get("stack_n") or 0) == k] if k < 4 else [r for r in P if (r.get("stack_n") or 0) >= 4]
        line(f"{k}{'+' if k == 4 else ''} weights", rs, P, fade=st(rs) is not None and st(rs)[2] < st(P)[2])

    line("3 or more weights", [r for r in P if (r.get("stack_n") or 0) >= 3], P)
    three = [r for r in P if (r.get("stack_n") or 0) >= 3]
    line("  3 or more, a point worse than the close", worse(three))
    line("  3 or more among the POSTED plays", [r for r in posted if (r.get("stack_n") or 0) >= 3], posted)
    line("  2 weights among the POSTED plays", [r for r in posted if (r.get("stack_n") or 0) == 2], posted, fade=True)
    for nm, u3 in (("the posted plays at ½u flat", 0.5), ("the posted plays, 3+ weights at 1u", 1.0)):
        seq = sorted(posted, key=lambda r: (r["date"], r["gid"]))
        run = peak = dd = risk = 0.0
        for r in seq:
            u = u3 if (r.get("stack_n") or 0) >= 3 else 0.5
            run += u * r["pf"]
            risk += u
            peak = max(peak, run)
            dd = min(dd, run - peak)
        say(f"  {nm}: {run:+.1f}u on {risk:.0f}u ({100 * run / risk:+.1f}%), worst stretch {dd:.1f}u")

    say("\n== S6 EACH TERM OF THE STACK TAKEN OUT (a term comes out of the stack on the stack play's own replay - 12/11)")
    def parts(r):
        x = r["x"]
        d = {}
        d["the top scorer who sat (both ways)"] = (-0.03 if x.get("top_out") else 0.0) + (0.03 if x.get("opp_top_out") and not x.get("top_out") else 0.0)
        rg = x.get("reb_gap")
        d["the glass"] = 0.0 if rg is None else 0.02 if rg >= 6 else -0.02 if rg <= -6 else 0.0
        ag = x.get("ats_gap")
        d["the hot-ATS gap"] = 0.0 if ag is None else -0.03 if ag >= 3 else 0.03 if ag <= -3 else 0.0
        d["the top-25 road team"] = -0.03 if x.get("ranked_road") else 0.03 if x.get("vs_ranked_road") else 0.0
        d["the tune-up"] = r["rw"].get("tuneup", 0.0)
        d["the deep team's second day"] = r["rw"].get("deep", 0.0)
        d["lucky from three (both ways - the remainder)"] = round(r["stack"] - sum(d.values()), 3)
        return d
    for r in R:
        r["parts"] = parts(r)
    for nm in list(R[0]["parts"]):
        say(f"  -- {nm}")
        fo = [r for r in R if r["parts"][nm] > 1e-9]
        ag = [r for r in R if r["parts"][nm] < -1e-9]
        line(f"every side it is FOR", fo, R)
        line(f"every side it is AGAINST", ag, R, fade=True)
        car = [r for r in P if r["stack"] - r["parts"][nm] < 0.05 - E]
        out_ = [r for r in R if r["stack"] < 0.05 - E and r["stack"] - r["parts"][nm] >= 0.05 - E]
        line(f"plays the term CARRIES (no play without it)", car, P, fade=True)
        line(f"plays the term KEEPS OUT (a play without it)", out_, R)
        line(f"the pool WITHOUT the term", [r for r in R if r["stack"] - r["parts"][nm] >= 0.05 - E])

    say(f"\ncells read: {CELLS[0]}")
    open(os.path.join(HERE, "s1_s5_cbb_the_spread_stack_play_on_its_own_replay_out.txt"), "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
