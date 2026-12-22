"""PART A / 2b - EVERY KIND LIVE AGAINST ITS OWN REPLAY NUMBER. The replay's flat ROI for each kind is read off the
studies' own tables (the source is named on each row - nothing re-built), turned into a win chance at each live bet's
price ((1 + ROI) / decimal price), and the live wins are set against it: drift z under -2 = running under its replay
beyond chance. Three yardsticks a kind: the no-vig price at the post (a coin at the price), the replay, and the close.
   python a3_drift.py > a3_drift.out"""
import math
import arec as lib

rows = [r for r in lib.load() if r["date"] >= lib.FROM]
W = "weekly_1221/s2_tiers.out"
# (name, filter, replay flat ROI %, replay n, source)
K = [
    ("EVERY board moneyline unit play", lambda r: r["src"] == "board" and r["market"] == "ml", 14.0, 1084, W + " 'every unit play' 576-508"),
    ("  the same, the replay's TRAIN half", lambda r: r["src"] == "board" and r["market"] == "ml", 10.6, 686, W + " train 348-338"),
    ("  the same, 'a point worse than the close'", lambda r: r["src"] == "board" and r["market"] == "ml", 11.5, 1084, W),
    ("size ½u (board moneylines)", lambda r: r["src"] == "board" and r["market"] == "ml" and r["u"] < 0.75, 9.0, 597, W),
    ("size 1u (board moneylines)", lambda r: r["src"] == "board" and r["market"] == "ml" and 0.75 <= r["u"] < 1.75, 21.6, 204, W),
    ("size 2u+ (board moneylines)", lambda r: r["src"] == "board" and r["market"] == "ml" and r["u"] >= 1.75, 18.9, 283, W),
    ("Dog of the Day - hockey, gated (+ the 💎)", lambda r: r["kind"] in ("Dog of the Day - hockey (gated 6+)", "💎 hockey max play"), 18.7, 255, "weekly_1221 README: the gated Dog 138-117 +18.7%"),
    ("Dog of the Day - hockey, fallback", lambda r: r["kind"] == "Dog of the Day - hockey (fallback)", 0.2, 115, "weekly_1221 README: the fallback pool 52-63 +0.2%"),
    ("runner-up dog (hockey / NFL)", lambda r: r["kind"] == "runner-up dog", 39.1, 64, W + " runner-up dog - hockey"),
    ("floor (general, incl. fallback)", lambda r: r["kind"] in ("floor", "floor (fallback)"), 1.4, 166, W + " drift table 'floor'"),
    ("NBA floor", lambda r: r["kind"] == "NBA floor", 18.9, 159, W + " NBA floor dog 79-80"),
    ("value play - favorite", lambda r: r["kind"] == "value play - favorite", 5.6, 187, W + " drift table"),
    ("college hoops slot dog (all reads)", lambda r: r["kind"].startswith("college hoops slot"), 28.1, 101, W + " drift table"),
    ("  the slot posted at 2u (read 5+/6+)", lambda r: r["kind"].startswith("college hoops slot") and r["u"] >= 1.75, 34.2, 33, W + " read 5+ 18-15"),
    ("  the slot posted at 1u / ½u", lambda r: r["kind"].startswith("college hoops slot") and r["u"] < 1.75, 21.8, 64, W + " read 4 32-32"),
    ("🔍 gap play (college hoops)", lambda r: r["kind"] == "🔍 gap play (college hoops)", 0.4, 31, W + " both hoops gap rows 14-17"),
    ("🔍 gap play (college football) - paused 11/13", lambda r: r["kind"] == "🔍 gap play (college football)", -7.5, 206, "CLAUDE.md 11/17 re-check: the road rule -7.5% on 206"),
    ("Lock (every sport)", lambda r: r["kind"] == "Lock", 18.2, 36, W + " drift table"),
    ("Dog of the Day - NBA", lambda r: r["kind"] == "Dog of the Day - nba", 30.6, 23, W + " Dog - NBA 13-10"),
    ("Dog of the Day - college football", lambda r: r["kind"] == "Dog of the Day - ncaaf", 22.9, 14, W + " Dog - college football +100..+150 8-6 (the long one 18-17 +64.3%, CLAUDE.md)"),
    ("college hoops spread stack", lambda r: r["kind"] == "college hoops spread stack", 7.3, 1282, "CLAUDE.md: the stack +0.05+ 56%, ATS +7.3% on 1,282"),
    ("💎 college hoops max play", lambda r: r["kind"] == "💎 college hoops max play", 21.9, 128, "CLAUDE.md: 91-37 +21.9%"),
    ("⛰️ altitude over", lambda r: r["kind"] == "early: alt_over", 13.1, 841, "CLAUDE.md: 499-342 +13.1%"),
    ("🏀 NBA over, the main guys sit", lambda r: r["kind"] == "early: nba_out_over", 11.0, 608, "CLAUDE.md: 354-254 +11.0%"),
    ("🏀 NBA opening-line play", lambda r: r["kind"] == "early: nba_open", 19.0, 0, "CLAUDE.md: favorites-only +19% blind; the paid odds -6.9% on 361"),
    ("early: hammered - paused 11/22", lambda r: r["kind"] == "early: hammered", 23.0, 48, "CLAUDE.md: 25-23 +23.0% on 48"),
    ("early: blowout - paused 11/11", lambda r: r["kind"] == "early: blowout", -7.4, 182, "CLAUDE.md: held out -7.4% on 182"),
    ("sport: hockey (board ml)", lambda r: r["src"] == "board" and r["market"] == "ml" and r["lg"] == "nhl", 9.6, 538, W),
    ("sport: NBA (board ml)", lambda r: r["src"] == "board" and r["market"] == "ml" and r["lg"] == "nba", 20.9, 262, W),
    ("sport: NFL (board ml)", lambda r: r["src"] == "board" and r["market"] == "ml" and r["lg"] == "nfl", 5.6, 79, W),
    ("sport: college football (board ml)", lambda r: r["src"] == "board" and r["market"] == "ml" and r["lg"] == "ncaaf", 12.3, 44, W),
    ("sport: college hoops (board ml)", lambda r: r["src"] == "board" and r["market"] == "ml" and r["lg"] == "ncaab", 21.8, 161, W),
    ("price: fav -150..-101 (board ml)", lambda r: r["src"] == "board" and r["market"] == "ml" and r["odds"] < 0, 12.6, 296, W),
    ("price: +100..+150 (board ml)", lambda r: r["src"] == "board" and r["market"] == "ml" and 100 <= r["odds"] <= 150, 12.2, 564, W),
    ("price: +151..+199 (board ml)", lambda r: r["src"] == "board" and r["market"] == "ml" and 150 < r["odds"] < 200, 11.2, 183, W),
    ("price: +200..+350 (board ml)", lambda r: r["src"] == "board" and r["market"] == "ml" and r["odds"] >= 200, 60.8, 41, W),
]
print(f"{'kind':48s} {'live':>9s} {'units':>8s} {'flat':>7s} | {'price z':>7s} | {'replay':>7s} {'n':>5s} {'would win':>9s} {'DRIFT z':>8s} | close pts (t) / worth at the no-vig close")
out = []
for name, f, roi, n, src in K:
    rs = [r for r in rows if f(r) and r["res"] != "push"]
    if not rs:
        continue
    s = lib.stat(rs)
    ps = [min(0.97, (1 + roi / 100) / r["dec"]) for r in rs]
    ex = sum(ps)
    var = sum(p * (1 - p) for p in ps)
    dz = (s["w"] - ex) / math.sqrt(var)
    # the replay's own noise: its ROI is known to about +-(1/sqrt(n)) x ~1.05 - widen the drift for it
    se_roi = 105 / math.sqrt(n) if n else None
    flag = " <-- UNDER 2" if dz <= -2 else " <-- OVER 2" if dz >= 2 else ""
    c = "" if s["cavg"] is None else f"{s['cavg']:+.2f} ({s['ct']:+.1f})" if s["ct"] is not None else f"{s['cavg']:+.2f}"
    e = "" if s["ev"] is None else f" / {s['ev']:+.1f}%"
    print(f"{name:48s} {s['w']:4d}-{s['l']:<4d} {s['net']:+7.1f}u {s['flat']:+6.1f}% | {s['z']:+7.2f} | {roi:+6.1f}% {n:5d} {ex:9.1f} {dz:+8.2f} | {c}{e}{flag}")
    out.append((name, dz, s, src))
print("\nsources:")
for name, dz, s, src in out:
    print(f"  {name.strip():46s} {src}")
m = len(out)
print(f"\n{m} drift cells read. With {m} looks, one at |z| 2 is what chance gives (5% x {m} = {0.05 * m:.1f} expected). Bonferroni needs |z| >= "
      f"{[z / 100 for z in range(150, 500) if math.erfc(z / 100 / math.sqrt(2)) <= 0.05 / m][0]:.2f}.")
print("UNDER 2: " + "; ".join(f"{n.strip()} ({dz:+.2f})" for n, dz, s, src in out if dz <= -2))
print("OVER 2: " + "; ".join(f"{n.strip()} ({dz:+.2f})" for n, dz, s, src in out if dz >= 2))

# the whole record against three stories
print("\n==== THE WHOLE LIVE RECORD AGAINST THREE STORIES (every graded play since 10/25, flat 1u a play)")
rs = [r for r in rows if r["res"] != "push"]
import random
random.seed(1222)
fl = sum((r["dec"] - 1) if r["res"] == "won" else -1 for r in rs) / len(rs)


def story(name, pf):
    ps = [pf(r) for r in rs]
    ex = sum(ps)
    var = sum(p * (1 - p) for p in ps)
    w = sum(r["res"] == "won" for r in rs)
    exroi = sum(p * r["dec"] - 1 for p, r in zip(ps, rs)) / len(rs)
    sims = []
    for _ in range(4000):
        sims.append(sum((r["dec"] - 1) if random.random() < p else -1 for p, r in zip(ps, rs)) / len(rs))
    below = sum(x <= fl for x in sims) / len(sims)
    print(f"  {name:58s} expects {ex:6.1f} wins, flat {100 * exroi:+5.1f}% | live {w} wins, flat {100 * fl:+.1f}% | z {(w - ex) / math.sqrt(var):+.2f} | "
          f"a record this bad or worse {100 * below:.0f}% of the time")


story("(a) a coin at the no-vig price at the post", lambda r: r["nv"])
story("(b) the no-vig CLOSE is right (where we have it)", lambda r: r["nv_close"] if (r.get("nv_close") and r["market"] == "ml" and r["clv_pts"] is not None) else r["nv"])
story("(c) the replay's +14.0% flat on every play", lambda r: min(0.97, 1.14 / r["dec"]))
story("(d) the replay's 'point worse' +11.5%", lambda r: min(0.97, 1.115 / r["dec"]))
story("(e) half the replay: +7%", lambda r: min(0.97, 1.07 / r["dec"]))
