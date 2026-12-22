"""PART A / 5 - THE SIZING LEAK: the units each size tier won or lost against the same plays at a flat ½u, at the
same total stake, and at TODAY's sizes (the 12/18 and 12/21 re-sizes put on the old plays). And the run of the
bankroll: the peak, the drop, and how often a board with no edge / the replay's edge falls that far.
   python a5_sizing.py > a5_sizing.out"""
import math
import random
from collections import defaultdict
import arec as lib

allr = [r for r in lib.load() if r["date"] >= lib.FROM]


def flat_units(r, u):
    return u * (r["dec"] - 1) if r["res"] == "won" else -u if r["res"] == "lost" else 0.0


def today_size(r):
    """the size the same play would carry under the sizes in force for the 12/22 games (dated rules since it posted)."""
    k, u = r["kind"], r["u"]
    if k.startswith("college hoops slot") and u >= 1.75:
        return 1.0                      # 12/18: every hoops slot dog at a read of 4+ is 1u
    if k == "🔍 gap play (college hoops)" and u >= 1.75:
        return 1.0                      # 12/18
    if k == "Dog of the Day - hockey (fallback)" and u > 0.5:
        return 0.5                      # 12/21
    if k == "💎 hockey max play":
        return 2.0                      # 11/25
    if k == "🔍 gap play (college football)":
        return 0.0                      # paused 11/13
    if k in ("early: hammered", "early: blowout", "forced ⭐ side"):
        return 0.0                      # paused 11/22 / 11/11; no forced ⭐ from 11/12
    if k == "early: exam scan":
        return 0.5                      # 11/16
    if r["best"] and not r["best_2u"] and r["u"] == 1.0 and k in ("floor", "NBA floor", "value play - favorite", "value play - dog", "floor (fallback)"):
        return 0.5                      # 11/24: the ⭐'s lift to a full unit is off
    return u


def run(title, rs):
    print(f"\n{'=' * 118}\n==== {title}: {len(rs)} graded\n{'=' * 118}")
    net = sum(r["pnl"] for r in rs)
    risk = sum(r["u"] for r in rs)
    g = [r for r in rs if r["res"] != "push"]
    fl = sum(flat_units(r, 1) for r in rs)
    half = sum(flat_units(r, 0.5) for r in rs)
    same = fl / len(rs) * risk
    td = sum(flat_units(r, today_size(r)) for r in rs)
    tdr = sum(today_size(r) for r in rs)
    print(f"  AS POSTED               {net:+7.2f}u on {risk:6.1f}u ({100 * net / risk:+.1f}%)")
    print(f"  every play flat ½u      {half:+7.2f}u on {0.5 * len(rs):6.1f}u ({100 * half / (0.5 * len(rs)):+.1f}%)")
    print(f"  flat, the SAME stake    {same:+7.2f}u on {risk:6.1f}u (every play {risk / len(rs):.2f}u)   -> THE SIZING put {net - same:+.2f}u on top of / under a flat bet of the same money")
    print(f"  TODAY's sizes on them   {td:+7.2f}u on {tdr:6.1f}u ({100 * td / tdr if tdr else 0:+.1f}%)   -> the dated re-sizes / pauses since would have saved {td - net:+.2f}u")
    print("  -- by the size posted: W-L, units, what the same plays make at ½u, the no-vig price's z, the close")
    by = defaultdict(list)
    for r in rs:
        by[lib.tier(r["u"])].append(r)
    for t in ("½u", "1u", "1.5u", "2u", "2.5-3u", "4u+"):
        if t in by:
            v = by[t]
            s = lib.stat(v)
            h = sum(flat_units(r, 0.5) for r in v)
            print(f"  {t:7s} {s['w']:3d}-{s['l']:<3d} {s['net']:+7.2f}u on {s['risk']:5.1f}u ({s['roi']:+6.1f}%) | at ½u {h:+6.2f}u -> the size cost {s['net'] - h:+6.2f}u | price z {s['z']:+.2f} | "
                  f"close {s['cavg']:+.2f} pts" + (f", worth {s['ev']:+.1f}%" if s["ev"] is not None else ""))
    print("  -- the size as a signal: does a bigger size win more against its price? (wins over the no-vig price's count, a bet)")
    for t in ("½u", "1u", "2u"):
        v = [r for r in by.get(t, []) if r["res"] != "push"]
        if v:
            s = lib.stat(v)
            print(f"  {t:7s} {100 * (s['w'] - s['ex']) / len(v):+5.1f} points of win chance over the price a bet ({len(v)} bets)")
    print("  -- the plays at 2u+, by kind")
    b2 = defaultdict(list)
    for r in rs:
        if r["u"] >= 1.75:
            b2[r["kind"] + (" ⭐" if r["best_2u"] else "")].append(r)
    for k, v in sorted(b2.items(), key=lambda kv: sum(r["pnl"] for r in kv[1])):
        print(lib.fmt(k, v, 46))
    print("  -- the ⭐'s raise (best_2u): the unit(s) the ⭐ added on top of the play's own size")
    st = [r for r in rs if r["best_2u"]]
    if st:
        own = {"Dog of the Day - nba": 0.5}
        add = sum(flat_units(r, r["u"] - own.get(r["kind"], 1.0 if "hoops" in r["kind"] or r["kind"] == "Lock" else r["u"])) for r in st)
        print(lib.fmt("the ⭐ at 2u", st, 46))
        for r in st:
            print(f"      {r['date']} {str(r['team'])[:18]:18s} {r['odds']:+5d} {r['u']:g}u {r['res']:4s} {r['kind']}")


run("LIVE SINCE 10/25 (board + early)", allr)
run("DECEMBER (board + early)", [r for r in allr if r["date"] >= lib.DEC])
run("10/25 -> 11/30", [r for r in allr if r["date"] < lib.DEC])
run("THE WEEK 12/14 -> 12/20", [r for r in allr if "2026-12-14" <= r["date"] <= "2026-12-20"])

# ---- the run of the bankroll
print(f"\n{'=' * 118}\n==== THE RUN OF THE BANKROLL (units, by Pacific day, board + early since 10/25)\n{'=' * 118}")
day = defaultdict(float)
for r in allr:
    day[r["date"]] += r["pnl"]
cum, peak, pk_day, dd, dd_from, dd_to = 0.0, 0.0, None, 0.0, None, None
curve = []
for d in sorted(day):
    cum += day[d]
    curve.append((d, cum))
    if cum > peak:
        peak, pk_day = cum, d
    if cum - peak < dd:
        dd, dd_from, dd_to = cum - peak, pk_day, d
print("  " + "  ".join(f"{d[5:]} {c:+.1f}" for d, c in curve[::4]))
print(f"  the peak: {peak:+.1f}u on {pk_day}; now {cum:+.1f}u; the deepest drop {dd:.1f}u ({dd_from} -> {dd_to})")
worst = min(range(len(curve)), key=lambda i: curve[i][1] - max([0] + [c for _, c in curve[:i + 1]]))

# how often does a board fall this far? the same bets, the same sizes, the same order
random.seed(1222)
order = sorted(allr, key=lambda r: (r["date"], r["posted"] or ""))


def sim(pf, n=4000):
    deep, end = [], []
    for _ in range(n):
        c = p_ = lo = 0.0
        for r in order:
            if r["res"] == "push":
                continue
            c += r["u"] * (r["dec"] - 1) if random.random() < pf(r) else -r["u"]
            p_ = max(p_, c)
            lo = min(lo, c - p_)
        deep.append(lo)
        end.append(c)
    return deep, end


for name, pf in (("no edge: a coin at the no-vig price", lambda r: r["nv"]),
                 ("the replay's edge (+14% flat on every play)", lambda r: min(0.97, 1.14 / r["dec"])),
                 ("half the replay (+7%)", lambda r: min(0.97, 1.07 / r["dec"]))):
    deep, end = sim(pf)
    print(f"  {name:46s}: a drop of {dd:.1f}u or deeper somewhere in these {len(order)} bets {100 * sum(x <= dd for x in deep) / len(deep):.0f}% of the time; "
          f"median end {sorted(end)[len(end) // 2]:+.1f}u; ending at {cum:+.1f}u or lower {100 * sum(x <= cum for x in end) / len(end):.0f}%")
