"""S2c / S3c - THE COLLEGE HOOPS SPREAD STACK, term by term, on its own replay rows (every spread side today's code sees,
2021-22 -> 12/16/2026, the closing number and its own juice). A = 2021-24 seasons (the weights were fit with these
seen), B = 2025-26, NOW = this season (11/3/2026 on) - the only games no stack weight was fit on.
Terms re-derived from the row's flags with sports.py's constants (checked against the row's own stack: see 'match').
ATS: cover % (pushes are not rows), break-even 52.4% at -110."""
import math
from collections import defaultdict
import alib as A

S = [r for r in A.load(stack=True)]
for r in S:
    r["h"] = "A" if r["sea"] <= 2024 else "B" if r["sea"] == 2025 else "NOW"


def terms(r):
    x = r.get("x") or {}
    t = {}
    if x.get("top_out"):
        t["top scorer sat (own, -0.03)"] = -0.03
    if x.get("opp_top_out") and not x.get("top_out"):
        t["across a top scorer who sat (+0.03)"] = 0.03
    lucky = x.get("tp_net") is not None and x["tp_net"] >= 0.05 - 1e-9
    if lucky:
        t["lucky from three (own, -0.02)"] = -0.02
    if x.get("opp_tp_net") is not None and x["opp_tp_net"] >= 0.05 - 1e-9 and not lucky:
        t["across a lucky-three team (+0.02)"] = 0.02
    if x.get("ranked_road"):
        t["top-25 road team Nov-Dec (-0.03)"] = -0.03
    elif x.get("vs_ranked_road"):
        t["across a top-25 road team (+0.03)"] = 0.03
    g = x.get("ats_gap")
    if g is not None and g >= 3:
        t["hot-ATS side (own, -0.03)"] = -0.03
    elif g is not None and g <= -3:
        t["across the hot-ATS side (+0.03)"] = 0.03
    rg = x.get("reb_gap")
    if rg is not None and rg >= 6:
        t["the glass (+0.02)"] = 0.02
    elif rg is not None and rg <= -6:
        t["out-rebounded (-0.02)"] = -0.02
    for nm, lab in (("tuneup", "tune-up"), ("deep", "deep 2nd day")):
        v = (r.get("rank_w") or {}).get(nm)
        if v:
            t[f"{lab} ({v:+.2f})"] = v
    return t


def cov(rs):
    n = len(rs)
    if not n:
        return "      -        "
    w = sum(r["y"] for r in rs)
    net = sum(A.flat(r) for r in rs)
    z = (w - 0.5 * n) / math.sqrt(0.25 * n)
    return f"{w:5d}-{n - w:<5d} {100 * w / n:5.1f}% {100 * net / n:+6.1f}% z{z:+5.2f}"


def row(name, rs, w=40):
    print(f"  {name:{w}s} {cov(rs)} | A {cov([r for r in rs if r['h'] == 'A'])} | B {cov([r for r in rs if r['h'] == 'B'])} | NOW {cov([r for r in rs if r['h'] == 'NOW'])}")


ok = bad = 0
for r in S:
    r["t"] = terms(r)
    st = round(sum(r["t"].values()), 3)
    if abs(st - (r.get("spread_stack") or 0.0)) < 1e-6:
        ok += 1
    else:
        bad += 1
print(f"match: the re-derived stack equals the row's own on {ok} of {ok + bad} sides\n")
row("every spread side", S)
print("\n== 1. EACH TERM BY ITSELF (every side it fires on, whatever else fires)")
names = sorted({k for r in S for k in r["t"]})
cells = 0
for k in names:
    cells += 1
    row(k, [r for r in S if k in r["t"]])
print("\n== 2. EACH TERM ALONE (the only term on the side - no help from another)")
for k in names:
    cells += 1
    row(k, [r for r in S if list(r["t"]) == [k]])
print("\n== 3. THE DOSE - the stack's sum (the play needs +0.05)")
for v in (-0.08, -0.07, -0.06, -0.05, -0.04, -0.03, -0.02, -0.01, 0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08):
    sub = [r for r in S if abs(round(sum(r["t"].values()), 3) - v) < 1e-6] if v not in (-0.08, 0.08) else \
        [r for r in S if (round(sum(r["t"].values()), 3) <= v if v < 0 else round(sum(r["t"].values()), 3) >= v)]
    cells += 1
    row(f"stack {v:+.2f}{' or past' if abs(v) == 0.08 else ''}", sub)
P = [r for r in S if round(sum(r["t"].values()), 3) >= 0.05 - 1e-9]
print("\n== 4. THE PLAY POOL (stack +0.05 or more) - by how many weights, and by which weights carry it")
row("the pool", P)
row("the board's own stack plays (kind)", [r for r in S if r.get("kind") == "stackplay"])
for n in (2, 3, 4):
    cells += 1
    row(f"{n}{'+' if n == 4 else ''} weights for it", [r for r in P if (sum(1 for v in r['t'].values() if v > 0) == n if n < 4 else sum(1 for v in r['t'].values() if v > 0) >= n)])
row("a weight AGAINST it inside the pool", [r for r in P if any(v < 0 for v in r["t"].values())])
print("  -- pool sides WITH each term, and the pool sides that are in ONLY because of it (stack without it < +0.05)")
for k in names:
    w = [r for r in P if k in r["t"] and r["t"][k] > 0]
    if len(w) < 20:
        continue
    cells += 2
    row(f"with: {k}", w)
    row(f"   only because of it", [r for r in w if round(sum(r["t"].values()) - r["t"][k], 3) < 0.05 - 1e-9])
    row(f"   pool WITHOUT this term on the side", [r for r in P if k not in r["t"]])
print("  -- sides a NEGATIVE term kept OUT of the pool (stack without it >= +0.05)")
for k in names:
    o = [r for r in S if k in r["t"] and r["t"][k] < 0 and round(sum(r["t"].values()), 3) < 0.05 - 1e-9 and round(sum(r["t"].values()) - r["t"][k], 3) >= 0.05 - 1e-9]
    if len(o) >= 15:
        cells += 1
        row(f"kept out by: {k}", o)
print("\n== 5. THE COMBINATIONS (exact sets of positive terms on pool sides)")
combos = defaultdict(list)
for r in P:
    combos[" + ".join(sorted(k.split(" (")[0] for k, v in r["t"].items() if v > 0))].append(r)
for k, rs in sorted(combos.items(), key=lambda x: -len(x[1])):
    if len(rs) >= 25:
        cells += 1
        row(k[:78], rs, 78)
print("\n== 6. DOUBLE-COUNTING: how often two terms fire together against chance, and what the pair does against each alone")
pos = [k for k in names if "+" in k.split("(")[-1]]
N = len(S)
for i, a in enumerate(pos):
    for b in pos[i + 1:]:
        na, nb = sum(1 for r in S if a in r["t"]), sum(1 for r in S if b in r["t"])
        both = [r for r in S if a in r["t"] and b in r["t"]]
        if len(both) < 30:
            continue
        cells += 1
        lift = len(both) / (na * nb / N)
        print(f"  {a.split(' (')[0]:36s} x {b.split(' (')[0]:36s} together {len(both):5d} = {lift:4.2f}x chance | both {cov(both)} | NOW {cov([r for r in both if r['h'] == 'NOW'])}")
print(f"\ncells read: {cells}")
