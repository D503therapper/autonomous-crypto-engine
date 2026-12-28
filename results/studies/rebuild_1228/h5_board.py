"""H5 - THE HOCKEY BOARD, TODAY AGAINST THE REBUILD, nine seasons. The rig's own board (the Dog, the runner-up, the
floor) plus the favorite value play the way the LIVE board posts it (a favorite -150..-101 that is a real play - good,
a lock / value tier, never fighting - with its weighed read a point over the real price; the rig's "lock" rows are the
thin favorites the live board demotes to that play), sized as the engine sizes them on 12/28, then with the rebuild's
changes. Units a season, the worst stretch, at the CLOSE and at the EARLY price (the paid 8 AM look 2021-23, ESPN's
open 2023-26 - for 2023 on the rig's line-move weight reads open -> close, so the early price there flatters us; the
close is the honest column).
A hockey-only rig fills its floor with hockey dogs every day; live the college plays count toward the floor's two, so
the floor's VOLUME here is a ceiling - its quality is what matters."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hlib import *

R = load("nhl")
for r in R:
    r["early"] = early_dec(r)
    r["unc"] = (r.get("parts") or {}).get("_uncapped", r.get("dog_score"))
    r["wgap"] = (r["w_p"] - pm(r)) * 100 if r.get("w_p") is not None else None
    r["marg"] = (r["w_p"] - 1 / r["dec"]) * 100 if r.get("w_p") is not None else None


def cap(r, u):
    if (r.get("edge_own") or 0) >= 0.06 - 1e-9 or r["odds"] >= 200:      # the 12/22 caps
        return min(u, 0.5)
    return u


def fav_play(r):
    """the hockey favorite value play as the live board posts it"""
    return (-150 <= r["odds"] <= -101 and r.get("marg") is not None and r["marg"] >= 1.0 and not r.get("fighting")
            and r.get("good") and r.get("leg_tier") in ("lock", "value"))


def units(r, fav=0.5, floor_min=0.0, short_lo=2.0, short_hi=2.0):
    k = r.get("kind")
    if r["odds"] < 0:
        return cap(r, fav) if fav_play(r) else 0.0
    if k == "dog":
        if not r.get("dog_gate"):
            return 0.5                                                   # the fallback Dog (12/21)
        mx = (r.get("x") or {}).get("rested_vs_b2b") and r["dog_score"] >= 8
        if r["odds"] <= 150:
            return cap(r, short_hi if r["unc"] >= 9 else short_lo)
        return cap(r, 2.0 if mx else 0.5)
    if k == "dogplay":
        return cap(r, (short_hi if r["unc"] >= 9 else short_lo) if r["odds"] <= 150 else 0.5)
    if k == "floor":
        return 0.5 if (r.get("dog_score") or 0) >= floor_min else 0.0
    return 0.0


def run(name, fn, price="dec"):
    days, seas, sstake = defaultdict(float), defaultdict(float), defaultdict(float)
    n = w = 0
    for r in R:
        u = fn(r)
        if not u:
            continue
        dec = r["early"] if price == "early" else r["dec"]
        if not dec:
            continue
        net = u * (dec - 1) if r["y"] else -u
        days[r["date"]] += net
        seas[r["sea"]] += net
        sstake[r["sea"]] += u
        n += 1
        w += r["y"]
    tot, stk = sum(seas.values()), sum(sstake.values())
    path = [days[d] for d in sorted(days)]
    ss = sorted(seas)
    full = [s for s in ss if s not in (2019, 2026) and (price != "early" or s >= 2021)]   # 2019-20 was cut short, 2026-27 is a third in
    per = sum(seas[s] for s in full) / len(full) if full else 0.0
    pst = sum(sstake[s] for s in full) / len(full) if full else 0.0
    print(f"  {name:56s} {w:4d}-{n - w:<4d} {tot:+7.1f}u on {stk:6.1f}u ({100 * tot / stk if stk else 0:+5.1f}%) | a full season {per:+6.1f}u on {pst:5.1f}u | "
          f"worst stretch {worst(path):+6.1f}u | " + " ".join(f"{str(s)[2:]}:{seas[s]:+.0f}" for s in ss))
    return tot, stk, worst(path)


if __name__ == "__main__":
    for price in ("dec", "early"):
        print(f"\n===== at the {'CLOSE' if price == 'dec' else 'EARLY price (2021 on)'} =====")
        run("TODAY (12/28): the hockey board", units, price)
        run("   ... the Dog of the Day", lambda r: units(r) if r.get("kind") == "dog" else 0, price)
        run("   ... the runner-up dog", lambda r: units(r) if r.get("kind") == "dogplay" else 0, price)
        run("   ... the floor (score 0+)", lambda r: units(r) if r.get("kind") == "floor" else 0, price)
        run("       ... the floor's dogs at 0..3", lambda r: 0.5 if r.get("kind") == "floor" and 0 <= (r.get("dog_score") or 0) < 3 else 0, price)
        run("       ... the floor's dogs at 3+", lambda r: 0.5 if r.get("kind") == "floor" and (r.get("dog_score") or 0) >= 3 else 0, price)
        run("   ... the favorite value play (½u)", lambda r: units(r) if r["odds"] < 0 else 0, price)
        print("  -- one change at a time")
        run("NOT WIRED: the floor at a dog score of 3+", lambda r: units(r, floor_min=3), price)
        run("the favorite value play at 1u", lambda r: units(r, fav=1.0), price)
        run("NOT WIRED: short gated dogs 1u, 2u at uncapped 9+", lambda r: units(r, short_lo=1, short_hi=2), price)
        run("NOT WIRED: short gated dogs 2u, 3u at uncapped 9+", lambda r: units(r, short_lo=2, short_hi=3), price)
        print("  -- THE REBUILD (wired from the 12/29 games)")
        run("THE REBUILD: the favorite value play 1u", lambda r: units(r, fav=1.0), price)
