"""11/30 - THE WEEKLY FABLE SIZING + EDGES REVIEW - S3: THE ⭐'S 2u ON A 1u PLAY - THE COLLEGE HOOPS READ-4 SLOT DOG.
The open question: a ⭐ that sits on a college hoops dog-slot play at a dog read of 4 (1u by its own size). TODAY'S CODE
MAKES IT 2u when its price is +150 or shorter (sports.best_2u_ok: "a play that is 1u+ by its own size" - the 11/24
Illinois St +100 posted 1u -> 2u, read 4.0, stamped best_2u); past +150 it stays 1u (the 11/22 Nicholls +195).
Since 11/22 the ⭐ goes on the board's BIGGEST play, so its 2u raise now lands only on days when nothing on the board is
2u by itself - a different set from the one the raise was sized on (11/17, kind-first: Locks and Dogs first).
What this prints (tlib - the board today's code builds, re-built to 11/29, the ⭐ as mark_best makes it today):
  (1) the ⭐ at the units it carries, and the days with none;
  (2) THE RAISE by what it sits on - the ADDED unit's record by half, a point worse, the placebo against (a) a random play
      under 2u and (b) a random play OF ITS OWN KIND at its own size (does the ⭐ find the better ones?);
  (3) the read-4 slot dog, ⭐ or not, by price - the cell a 2u has to be earned on;
  (4) the board's money under each option.
Usage: python results/studies/weekly_1130/s3_star.py > results/studies/weekly_1130/s3_star.out"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tlib as T  # noqa: E402

P, NL, half, flat, line, k = T.P, T.NL, T.half, T.flat, T.line, T.k
M = T.M

print("===== (1) THE ⭐ TODAY (the biggest play, its honest size, 2u on a Lock / Dog / 1u+ play at +150 or shorter, none under a bigger play)")
stars = list(T.STAR.values())
line("the ⭐s, flat", stars)
line("the ⭐s at the units they carry", stars, units=lambda r: r["u"])
for t in ("½u", "1u", "2u"):
    line(f"   the ⭐ carrying {t}", [r for r in stars if T.tier(r["u"]) == t])
line("every other unit play, flat", [r for r in P if not r["star"]])
print(f"   days with a ⭐ {len([d for d in T.STAR if half(d) != 'live'])}, days with no ⭐ under a bigger play {len([d for d in T.NO_STAR if half(d) != 'live'])} (train + held)")

print("\n===== (2) THE 2u RAISE BY WHAT IT SITS ON - the added units")
sub2 = [r for r in NL if r["u0"] < 2]


def add_line(nm, rs, sib=None):
    nl = [r for r in rs if half(r["date"]) != "live"]
    if not nl:
        print(f"  {nm:58s}   0 plays")
        return
    adds = [r["u"] - r["u0"] for r in nl]
    o = {}
    for h in ("train", "held"):
        x = [(r, a) for r, a in zip(nl, adds) if half(r["date"]) == h]
        o[h] = (sum(a * flat(r) for r, a in x), sum(a for _, a in x), len(x), sum(r["result"] == "won" for r, _ in x))
    mine = o["train"][0] + o["held"][0]
    w1 = sum(a * T.D.flat(r, 1.0) for r, a in zip(nl, adds))

    def plc(pool):
        if len(pool) <= len(adds):
            return "  -"
        fl = [flat(r) for r in pool]
        rnd = random.Random(1130)
        return f"{sum(1 for _ in range(2000) if sum(a * b for a, b in zip(adds, rnd.sample(fl, len(adds)))) >= mine - 1e-9):4d}"
    seas = {}
    for r, a in zip(nl, adds):
        seas[T.season(r["date"])] = seas.get(T.season(r["date"]), 0.0) + a * flat(r)
    lv = [r for r in rs if half(r["date"]) == "live"]
    print(f"  {nm:58s} {len(nl):3d} plays | the added units {mine:+6.1f}u on {sum(adds):5.1f}u ({M.roi(mine, sum(adds)):+6.1f}%)"
          f" | train {o['train'][3]}-{o['train'][2] - o['train'][3]} {o['train'][0]:+5.1f}u ({M.roi(o['train'][0], o['train'][1]):+6.1f}%)"
          f" | HELD {o['held'][3]}-{o['held'][2] - o['held'][3]} {o['held'][0]:+5.1f}u ({M.roi(o['held'][0], o['held'][1]):+6.1f}%)"
          f" | 1pt worse {M.roi(w1, sum(adds)):+6.1f}% | up {sum(v > 0 for v in seas.values())}/{len(seas)}"
          f" | placebo: a random play under 2u {plc(sub2)} of 2,000" + (f", a random play of its own kind {plc(sib)} of 2,000" if sib is not None else "")
          + f" | replay-live {sum(r['result'] == 'won' for r in lv)}-{sum(r['result'] != 'won' for r in lv)}")


R = T.RAISED
add_line("THE WHOLE RAISE (to 2u)", R)
add_line("a ½u Lock / Dog -> 2u", [r for r in R if r["u0"] < 1])
add_line("a 1u play -> 2u", [r for r in R if r["u0"] >= 1], [r for r in NL if 0.75 < r["u0"] < 1.25 and r["odds"] <= 150])
kinds = sorted({k(r) for r in R})
for kk in kinds:
    add_line(f"   ... {kk}", [r for r in R if k(r) == kk], [r for r in NL if k(r) == kk and r["odds"] <= 150])

print("\n===== (3) THE COLLEGE HOOPS DOG SLOT AT A READ OF 4 (1u by its own size) - the cell a 2u has to be earned on")
r4 = [r for r in P if k(r) == "college hoops dog slot, read 4"]
r5 = [r for r in P if k(r) == "college hoops dog slot, read 5+"]
line("read 4, every play", r4)
line("read 4, +100..+150 (the ⭐'s 2u can land here)", [r for r in r4 if r["odds"] <= 150])
line("read 4, +151..+350", [r for r in r4 if r["odds"] > 150])
line("read 4 AND the ⭐ (2u today)", [r for r in r4 if r["star"] and r["u"] > r["u0"]])
line("read 4, +100..+150, NOT the ⭐", [r for r in r4 if r["odds"] <= 150 and not r["star"]])
line("read 5+ (2u by its own size)", r5)
line("read 5+, +100..+150", [r for r in r5 if r["odds"] <= 150])
x = [r for r in r4 if r["star"] and r["u"] > r["u0"]]
p_ = T.placebo(x, [r for r in r4 if r["odds"] <= 150])
print(f"   the ⭐'d read-4 dogs against a random same-size draw of the read-4 dogs at +100..+150: as good {p_} of 2,000")
p_ = T.placebo([r for r in r4 if r["odds"] <= 150], [r for r in NL if 0.75 < r["u0"] < 1.25])
print(f"   the read-4 dogs at +100..+150 against a random same-size draw of every 1u play: as good {p_} of 2,000")
p_ = T.placebo([r for r in r4 if r["odds"] <= 150], [r for r in NL if T.tier(r["u0"]) == "2u"])
print(f"   ... against a random same-size draw of the plays that ARE 2u by their own size: as good {p_} of 2,000")
for r in sorted(x, key=lambda r: r["date"]):
    print(f"      {r['date']} {str(r['team'])[:18]:18s} {r['odds']:+5d} {r['result']:4s} {half(r['date'])}")

print("\n===== (4) THE BOARD'S MONEY UNDER EACH OPTION (units a year, the worst stretch)")
base = T.board(lambda r: r["u"])
print(T.brow("TODAY (the ⭐'s 2u on any 1u+ play at +150 or shorter)", base))


def opt(test):
    return lambda r: r["u0"] if (r["star"] and r["u"] > r["u0"] and test(r)) else r["u"]


print(T.brow("the ⭐ on a read-4 hoops slot dog keeps its 1u", T.board(opt(lambda r: k(r) == "college hoops dog slot, read 4")), base))
print(T.brow("the ⭐ on ANY 1u play keeps its 1u (Lock / Dog raise stays)", T.board(opt(lambda r: r["u0"] >= 1)), base))
print(T.brow("the ⭐ a label (no raise at all)", T.board(lambda r: r["u0"]), base))
print(T.brow("every read-4 hoops slot dog at +150 or shorter 2u", T.board(lambda r: 2.0 if (k(r) == "college hoops dog slot, read 4" and r["odds"] <= 150) else r["u"]), base))
