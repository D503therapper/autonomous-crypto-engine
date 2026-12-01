"""12/1 - WHICH ⭐s EARN 2u - S2: THE RULES, THE BOARD'S MONEY.
The ⭐'s 2u raise today (sports.best_2u_ok, 11/17): a Lock / a Dog of the Day / "a play that is 1u+ by its own size", at
+150 or shorter. S1 split it by kind. Here each rule is run on the whole board (weekly_1130's rig - today's code, the
close, 2023-10 -> 2026-11-29): units a year, ROI, both halves, the worst stretch, seasons up - and the raise itself:
the added units by half, a point worse than the close, the placebo (the same added units dealt to a random same-size
set of the plays under 2u).
  (1) the rules;
  (2) THE "1u+ PLAY" CLAUSE AS A CELL: the replay's ⭐ almost never lands on a 1u play (3 times in three seasons - a
      Lock / Dog is nearly always the bigger edge), but live it has (Illinois St 11/24, today's UNC Greensboro) - the
      feed carries 1.7x the college hoops games this season. So the cell the clause stands on is every 1u play at +150
      or shorter on a day nothing on the board is 2u - the days the ⭐ CAN land on one;
  (3) the whole-kind sizes yesterday's review left as options, with the bar read on each.
Usage: python results/studies/star_1201/s2_rules.py > results/studies/star_1201/s2_rules.out"""
import os
import random
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "weekly_1130"))
import tlib as T  # noqa: E402
import s1_cells as S  # noqa: E402

P, NL, half, flat, line, k, M = T.P, T.NL, T.half, T.flat, T.line, T.k, T.M
SUB2, BIG_DAY, fam = S.SUB2, S.BIG_DAY, S.fam


def lock_dog(r):
    return r["kind"] in ("lock", "dog")


def rule(test):
    """the ⭐ as today, its 2u raise only where test(row) - elsewhere the ⭐ keeps the play's own size"""
    return lambda r: r["u"] if not (r["star"] and r["u"] > r["u0"]) or test(r) else r["u0"]


def raise_stats(units):
    """the plays a size rule lifts over their own size: the added units by half, 1pt worse, seasons, the placebo"""
    rs = [r for r in NL if units(r) > r["u0"] + 1e-9]
    if not rs:
        return "         the raise: 0 plays"
    adds = [units(r) - r["u0"] for r in rs]
    o = {}
    for h in ("train", "held"):
        x = [(r, a) for r, a in zip(rs, adds) if half(r["date"]) == h]
        o[h] = (sum(a * flat(r) for r, a in x), sum(a for _, a in x), len(x), sum(r["result"] == "won" for r, _ in x))
    mine = o["train"][0] + o["held"][0]
    w1 = sum(a * T.D.flat(r, 1.0) for r, a in zip(rs, adds))
    seas = defaultdict(float)
    for r, a in zip(rs, adds):
        seas[T.season(r["date"])] += a * flat(r)
    fl = [flat(r) for r in SUB2]
    hits = []
    for seed in (1201, 1202, 1203):
        rnd = random.Random(seed)
        hits.append(sum(1 for _ in range(2000) if sum(a * b for a, b in zip(adds, rnd.sample(fl, len(adds)))) >= mine - 1e-9))
    return (f"         the raise: {len(rs)} plays {sum(r['result'] == 'won' for r in rs)}-{sum(r['result'] != 'won' for r in rs)},"
            f" the added units {mine:+.1f}u on {sum(adds):.1f}u ({M.roi(mine, sum(adds)):+.1f}%)"
            f" | train {o['train'][3]}-{o['train'][2] - o['train'][3]} {M.roi(o['train'][0], o['train'][1]):+.1f}%"
            f" | HELD {o['held'][3]}-{o['held'][2] - o['held'][3]} {M.roi(o['held'][0], o['held'][1]):+.1f}%"
            f" | 1pt worse {M.roi(w1, sum(adds)):+.1f}% | up {sum(v > 0 for v in seas.values())}/{len(seas)}"
            f" | placebo (three seeds) {hits} of 2,000")


print("===== (1) THE RULES - the board's money (units a year, the worst stretch) and the raise each one makes")
base = T.board(lambda r: r["u"])
RULES = [
    ("TODAY: 2u on a ⭐'d Lock / Dog / any 1u+ play, +150 or shorter", lambda r: r["u"]),
    ("A. 2u ONLY ON A ⭐'d LOCK / DOG OF THE DAY; a play keeps its size", rule(lock_dog)),
    ("B. 2u only on a ⭐'d NBA Dog of the Day", rule(lambda r: r["kind"] == "dog")),
    ("C. 2u only on a ⭐'d college football Lock", rule(lambda r: r["kind"] == "lock")),
    ("D. the ⭐ a label - no raise at all", lambda r: r["u0"]),
]
for nm, u in RULES:
    print(T.brow(nm, T.board(u), None if u is RULES[0][1] else base, w=66))
    print(raise_stats(u))

print("\n===== (2) THE \"1u+ PLAY\" CLAUSE AS A CELL - every 1u play at +150 or shorter that is not a Lock / a Dog, on a day nothing is 2u")
plays1 = [r for r in P if T.raise_ok(r) and not lock_dog(r) and r["u0"] < 2]
day1 = [r for r in plays1 if r["date"] not in BIG_DAY]
line("every 1u play the clause covers, +150 or shorter", plays1, w=58)
line("   ... on a day nothing is 2u (where the ⭐ can land)", day1, w=58)
for f in sorted({fam(r) for r in day1}):
    line("       " + f, [r for r in day1 if fam(r) == f], w=58)
print(f"   placebo, flat - the no-2u-day cell against a random same-size draw of the plays under 2u: as good {T.placebo(day1, SUB2)} of 2,000")
S.addline("the cell at 2u (the added unit)", day1, SUB2)
ld = [r for r in P if T.raise_ok(r) and lock_dog(r) and r["u0"] < 2]
line("the Lock / Dog side of the raise, every play", ld, w=58)
line("   ... on a day nothing is 2u", [r for r in ld if r["date"] not in BIG_DAY], w=58)
print(f"   placebo, flat - against a random same-size draw of the plays under 2u: as good {T.placebo(ld, SUB2)} of 2,000")
S.addline("the Lock / Dog side at 2u (the added units)", ld, SUB2)
# the live-shape stress: on every no-2u day that holds a 1u play of the clause and NO Lock / Dog the raise can sit on,
# the ⭐ sits on one of them (the bigger edge on its read) at 2u
stress = {}
for d in sorted({r["date"] for r in day1}):
    pool = [r for r in (T.POOL.get(d) or [])]
    c = [r for r in day1 if r["date"] == d]
    if any(lock_dog(r) and T.raise_ok(r) for r in pool):
        continue
    stress[d] = max(c, key=lambda r: M.margin(r))
st_rows = list(stress.values())
line("the stress: one a day at 2u where no Lock / Dog can take it", st_rows, w=58)
S.addline("   ... its added unit", st_rows, SUB2)

print("\n===== (3) THE WHOLE-KIND SIZES LEFT AS OPTIONS - each against rule A (the board's money) and the bar")
A = rule(lock_dog)
baseA = T.board(A)
print(T.brow("RULE A", baseA, w=66))


def with_kind(test, to):
    return lambda r: max(A(r), to) if test(r) else A(r)


OPTS = [
    ("every NBA Dog of the Day at +150 or shorter 2u (⭐ or not)", with_kind(lambda r: fam(r) == "Dog of the Day - NBA" and r["odds"] <= 150, 2.0)),
    ("every NBA favorite play 2u", with_kind(lambda r: k(r) == "NBA favorite play", 2.0)),
    ("every read-4 hoops slot dog at +150 or shorter 2u", with_kind(lambda r: k(r) == "college hoops dog slot, read 4" and r["odds"] <= 150, 2.0)),
    ("every college football Lock 2u", with_kind(lambda r: k(r).startswith("Lock - college football"), 2.0)),
    ("the 🔍 hoops gap play at 1u -> ½u", lambda r: 0.5 if (k(r) == "🔍 college hoops gap play" and r["u0"] < 2) else A(r)),
    ("the 🔍 hoops gap play off (every size)", lambda r: 0.0 if k(r) == "🔍 college hoops gap play" else A(r)),
]
for nm, u in OPTS:
    print(T.brow(nm, T.board(u), baseA, w=66))
    rs = [r for r in NL if u(r) > A(r) + 1e-9]
    if rs:
        adds = [u(r) - A(r) for r in rs]
        tr = [(r, a) for r, a in zip(rs, adds) if half(r["date"]) == "train"]
        he = [(r, a) for r, a in zip(rs, adds) if half(r["date"]) == "held"]
        mine = sum(a * flat(r) for r, a in zip(rs, adds))
        fl = [flat(r) for r in SUB2]
        rnd = random.Random(1201)
        hit = sum(1 for _ in range(2000) if sum(a * b for a, b in zip(adds, rnd.sample(fl, len(adds)))) >= mine - 1e-9)
        print(f"         the added units {mine:+.1f}u on {sum(adds):.1f}u | train {M.roi(sum(a * flat(r) for r, a in tr), sum(a for _, a in tr)):+.1f}% on {len(tr)}"
              f" | HELD {M.roi(sum(a * flat(r) for r, a in he), sum(a for _, a in he)):+.1f}% on {len(he)} | placebo {hit} of 2,000")

print("\n===== (4) THE SIZE TIERS UNDER RULE A (the size each play carries)")
for t in ("½u", "1u", "2u"):
    line(t, [r for r in P if T.tier(A(r)) == t], w=58)
