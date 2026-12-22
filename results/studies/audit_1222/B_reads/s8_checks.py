"""S8 - THE FOLLOW-UP CHECKS on what S2 / S3 flagged (each named before the run):
 1. THE NBA 'MONEY RAN AWAY' -4 (drift): the dogs it moves across the Dog gate (4) and across the NBA floor's 0, by half.
 2. THE NBA 'OFF A 15+ WIN' -2 (more.last_margin) and 'HIGH TOTAL' -2 (more.total_vs_league): the same.
 3. THE LOCK AND THE 1-POINT EDGE: the board's Locks by the margin own_beats checks (the value play's rule, not asked of a Lock).
 4. THE STACK'S GATE: sides with TWO OR MORE weights for them and none against whose sum is +0.04 (two 0.02 weights) - season by season.
 5. HOCKEY rested_vs_b2b (+3) at the close, and with the stack.
 6. THIS SEASON'S DOGS AGAINST THE CLOSE, month by month (is the whole dog market cold, or the engine's picks?)."""
import math
import alib as A

R = A.load()
D = [r for r in R if r.get("parts") and r.get("dog_score") is not None and 100 <= r["odds"] <= 350]


def without(r, keys):
    sp = r["parts"]["_uncapped"] - r["dog_base"] - sum(r["parts"].get(k, 0) for k in keys)
    return r["dog_base"] + max(-6, min(6, sp))


N = [r for r in D if r["league"] == "nba"]
ok = lambda r: not r.get("trap") and not r.get("fighting")
for nm, keys in (("1. drift (-4, the money ran away since the open)", ("drift",)), ("2a. more.last_margin (-2, off a 15+ win)", ("more.last_margin",)),
                 ("2b. more.total_vs_league (-2)", ("more.total_vs_league",)), ("2c. the three together", ("drift", "more.last_margin", "more.total_vs_league"))):
    print(f"\n== NBA {nm}")
    fs = [r for r in N if any(k in r["parts"] for k in keys)]
    A.line("every NBA dog it fires on", fs)
    A.line("  ...at +100..+199 (the NBA half-unit band)", [r for r in fs if r["odds"] <= 199])
    for g, lab in ((4.0, "the Dog gate 4"), (0.0, "the NBA floor's 0")):
        ko = [r for r in fs if ok(r) and r["dog_score"] < g <= without(r, keys)]
        A.line(f"kept UNDER {lab} by it", ko)
        A.line(f"   ...at +100..+199", [r for r in ko if r["odds"] <= 199])
    A.line("NBA dogs over the gate 4 as scored today", [r for r in N if ok(r) and r["dog_score"] >= 4])
    A.line("NBA dogs over 4 WITHOUT it", [r for r in N if ok(r) and without(r, keys) >= 4])
    A.line("NBA dogs 0+ as scored today, +100..+199", [r for r in N if ok(r) and r["dog_score"] >= 0 and r["odds"] <= 199])
    A.line("NBA dogs 0+ WITHOUT it, +100..+199", [r for r in N if ok(r) and without(r, keys) >= 0 and r["odds"] <= 199])
    pool = [r for r in N if ok(r)]
    ko = [r for r in fs if ok(r) and r["dog_score"] < 0 <= without(r, keys) and r["odds"] <= 199]
    print(f"     placebo: a random {len(ko)} NBA dogs as good as the floor's kept-out set {A.placebo(ko, pool)} of 2,000")

print("\n== 3. THE BOARD'S LOCKS by the margin of the read own_beats checks over what the price needs")


def margin(r):
    if r.get("w_p") is not None and r["league"] in ("nhl", "nba"):
        return r["w_p"] - 1 / r["dec"]
    if r.get("edge_own") is None:
        return None
    return r["edge_own"] / r["dec"]


K = [r for r in R if r.get("kind") == "lock"]
A.line("every Lock", K)
for lo, hi in ((-0.99, 0.0), (0.0, 0.01), (0.01, 0.02), (0.02, 0.03), (0.03, 0.99)):
    A.line(f"margin {100 * lo:+.0f}..{100 * hi:+.0f} pts", [r for r in K if margin(r) is not None and lo <= margin(r) < hi])
A.line("margin under 1 pt (the value play's rule would stop it)", [r for r in K if margin(r) is not None and margin(r) < 0.01])
A.line("margin 1+ pts", [r for r in K if margin(r) is not None and margin(r) >= 0.01])
for lg in ("nhl", "ncaab", "ncaaf", "nfl"):
    A.line(f"  {lg}: under 1 pt", [r for r in K if r["league"] == lg and margin(r) is not None and margin(r) < 0.01])
    A.line(f"  {lg}: 1+ pts", [r for r in K if r["league"] == lg and margin(r) is not None and margin(r) >= 0.01])
lo1 = [r for r in K if margin(r) is not None and margin(r) < 0.01]
print(f"     placebo: a random {len(lo1)} Locks as BAD as the under-1-pt ones {A.placebo(lo1, K, worse=True)} of 2,000")

print("\n== 4. THE STACK: two or more weights for the side, none against, the sum +0.04 (two 0.02 weights) - not a play today")
S = A.load(stack=True)
import s2c_stack_terms as T
for r in S:
    r["t"] = T.terms(r)
    r["sum"] = round(sum(r["t"].values()), 3)
    r["h"] = "A" if r["sea"] <= 2024 else "B" if r["sea"] == 2025 else "NOW"


def cov(rs):
    n = len(rs)
    if not n:
        return "    -"
    w = sum(r["y"] for r in rs)
    return f"{w:4d}-{n - w:<4d} {100 * w / n:5.1f}% {100 * sum(A.flat(r) for r in rs) / n:+6.1f}% (1pt worse {100 * sum(A.flat(r, 1.0) for r in rs) / n:+6.1f}%)"


two = [r for r in S if abs(r["sum"] - 0.04) < 1e-6 and sum(1 for v in r["t"].values() if v > 0) >= 2 and not any(v < 0 for v in r["t"].values())]
mixed = [r for r in S if abs(r["sum"] - 0.04) < 1e-6 and r not in two]
pool = [r for r in S if r["sum"] >= 0.05 - 1e-9]
print(f"  two 0.02 weights, none against: {cov(two)}")
print(f"  +0.04 made with a weight against (0.03+0.03-0.02): {cov(mixed)}")
print(f"  today's pool (+0.05 or more): {cov(pool)}")
for s in sorted({r["sea"] for r in S}):
    print(f"   season {s}: two 0.02s {cov([r for r in two if r['sea'] == s])} | the pool {cov([r for r in pool if r['sea'] == s])}")
import collections
cm = collections.Counter(" + ".join(sorted(k.split(" (")[0] for k in r["t"])) for r in two)
for k, n in cm.most_common():
    print(f"   {k:60s} {cov([r for r in two if ' + '.join(sorted(q.split(' (')[0] for q in r['t'])) == k])}")
import random
rnd = random.Random(1222)
allf = [A.flat(r) for r in S]
mine = sum(A.flat(r) for r in two) / len(two)
print(f"     placebo: a random {len(two)} spread sides as good {sum(1 for _ in range(2000) if sum(rnd.sample(allf, len(two))) / len(two) >= mine)} of 2,000")
print("  -- and the other way: today's pool WITHOUT the 'across a top scorer who sat' term (12/17 closed it as 'it stays' - re-read here only as the sizes' check)")
nt = [r for r in S if round(r["sum"] - r["t"].get("across a top scorer who sat (+0.03)", 0) - r["t"].get("top scorer sat (own, -0.03)", 0), 3) >= 0.05 - 1e-9]
print(f"  the pool with the term at 0: {cov(nt)} | A {cov([r for r in nt if r['h'] == 'A'])} | B {cov([r for r in nt if r['h'] == 'B'])} | NOW {cov([r for r in nt if r['h'] == 'NOW'])}")
print(f"  today's pool:                {cov(pool)} | A {cov([r for r in pool if r['h'] == 'A'])} | B {cov([r for r in pool if r['h'] == 'B'])} | NOW {cov([r for r in pool if r['h'] == 'NOW'])}")

print("\n== 5. HOCKEY: the rested dog against a back-to-back favorite (+3) at the close")
H = [r for r in D if r["league"] == "nhl"]
b = [r for r in H if "rested_vs_b2b" in r["parts"]]
A.line("every rested hockey dog vs a b2b favorite", b)
A.line("  at +100..+150", [r for r in b if r["odds"] <= 150])
A.line("  score 6+ (gated)", [r for r in b if r["dog_score"] >= 6 and ok(r) and r.get("dog_own_ok")])
A.line("  score 8+ (the max-play spot's cut)", [r for r in b if r["dog_score"] >= 8 and ok(r) and r.get("dog_own_ok")])
A.line("  score 6+ WITHOUT the +3", [r for r in b if without(r, ("rested_vs_b2b",)) >= 6 and ok(r) and r.get("dog_own_ok")])
A.line("  over the gate only because of the +3", [r for r in b if r["dog_score"] >= 6 > without(r, ("rested_vs_b2b",)) and ok(r) and r.get("dog_own_ok")])
A.line("gated hockey dogs WITHOUT the b2b spot", [r for r in H if "rested_vs_b2b" not in r["parts"] and r["dog_score"] >= 6 and ok(r) and r.get("dog_own_ok")])

print("\n== 6. THIS SEASON, MONTH BY MONTH: every dog +100..+350 against the close, and the board's own picks")
for lg in ("nhl", "nba", "nfl", "ncaaf", "ncaab"):
    for m in ("2026-10", "2026-11", "2026-12"):
        dd = [r for r in R if r["league"] == lg and r["date"][:7] == m and 100 <= r["odds"] <= 350]
        pk = [r for r in R if r["league"] == lg and r["date"][:7] == m and r.get("kind")]
        a, p = A.st(dd), A.st(pk)
        if a:
            print(f"  {lg:6s} {m}: every dog {A.s(a)} | the board's picks {A.s(p) if p else '-'}")
