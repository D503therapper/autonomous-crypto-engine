"""11/30 - THE WEEKLY FABLE SIZING + EDGES REVIEW - S2: EVERY SIZE TIER AGAINST ITS REPLAY RECORD, AND THE DRIFT.
The rig: tlib (the board today's code builds, re-built this week to 11/29, today's sizes: the 💎 at 2u, the ⭐ at its
honest size with the 11/17 2u raise, no ⭐ under a bigger play).
(1) every size tier / fine kind / sport / price band on the replay, by half; (2) THE DRIFT - the real live record
(picks.json since 10/25) against what the replay's edge at those prices would win: |z| under 2 = inside variance;
(3) THE SAME DAYS - the rig's own rows for 10/25 -> 11/29 against the board that really posted (does the replay build
the board we post? how many plays of each kind, how many the same side).
NOT a new sizing hunt (~300 size cells were tried 11/17-11/23 - no repeats): the standing weekly table.
Usage: python results/studies/weekly_1130/s2_tiers.py > results/studies/weekly_1130/s2_tiers.out"""
import json
import math
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tlib as T  # noqa: E402

P, half, flat, tier, band, line = T.P, T.half, T.flat, T.tier, T.band, T.line
FROM = "2026-10-25"

print(f"==== THE REPLAY BOARD (today's code, today's sizes, {T.DAYS[0]} -> {T.DAYS[-1]} at the close), flat 1u a play")
print(f"     {len(P)} unit plays on {len(T.DAYS)} board days with a play; ⭐ on {len(T.STAR)} days, no ⭐ (a bigger play it can't sit on) {len(T.NO_STAR)} days")
line("every unit play", P)
print(" -- by the size it carries today (the ⭐'s 2u in)")
for t in ("½u", "1u", "2u"):
    line(t, [r for r in P if tier(r["u"]) == t])
print(" -- by its OWN size (no ⭐)")
for t in ("½u", "1u", "2u"):
    line(t + " own size", [r for r in P if tier(r["u0"]) == t])
print(" -- by the fine kind (its own size in the name; the 💎 rows are 2u today)")
by = defaultdict(list)
for r in P:
    by[r["k"]].append(r)
for kk, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
    line(kk, v)
print(" -- by sport")
for lg in ("nhl", "nba", "nfl", "ncaaf", "ncaab"):
    line(lg, [r for r in P if r["league"] == lg])
print(" -- by price")
for b in ("fav -150..-101", "+100..+150", "+151..+199", "+200..+350"):
    line(b, [r for r in P if band(r["odds"]) == b])
print(" -- size (today) x price")
for t in ("½u", "1u", "2u"):
    for b in ("fav -150..-101", "+100..+150", "+151..+199", "+200..+350"):
        line(f"{t} {b}", [r for r in P if tier(r["u"]) == t and band(r["odds"]) == b])
print(" -- THE BOARD'S MONEY on today's sizes")
print(T.brow("today's sizes", T.board(lambda r: r["u"])))
print(T.brow("flat 1u a play", T.board(lambda r: 1.0)))


# ---------------------------------------------------------------- the drift: live vs the replay's edge
def live_kind(p):
    if p.get("max_play"):
        return "max"
    if p.get("floor"):
        return "nbafloor" if (p["floor"] or {}).get("nba") else "floor"
    if p.get("dog_play"):
        return "dogplay"
    if p.get("gap") is not None:
        return "gap"
    if p.get("ncaab_play"):
        return "ncaabplay"
    if p.get("nba_fav"):
        return "nbafav"
    return p.get("kind")


live = []
for p in json.load(open(os.path.join(T.REPO, "data", "sports", "picks.json"))):
    if p.get("lean") or p.get("status") not in ("won", "lost") or not p.get("units") or len(p.get("legs") or []) != 1 or p["date"] < FROM:
        continue
    l = p["legs"][0]
    if (l.get("market") or "ml") != "ml":
        continue
    live.append(dict(date=p["date"], team=l.get("team"), u=float(p["units"]), dec=p["dec"], won=p["status"] == "won", odds=l.get("odds"),
                     lg=l.get("league"), kind=live_kind(p), read=l.get("dog_read"), road3=bool((p.get("ncaab_play") or {}).get("road3"))))


def drift(name, lv, rep):
    """live rows vs the replay rows of the same group: the replay's flat ROI r means a win chance of (1 + r) / dec at
    each live price; z = (live wins - that) / sd. Also what the PRICES alone expect (z0)."""
    rep = [r for r in rep if half(r["date"]) != "live"]
    if not lv or len(rep) < 30:
        return
    roi = sum(flat(r) for r in rep) / len(rep)
    ps = [min(0.95, (1 + roi) / r["dec"]) for r in lv]
    exp, var = sum(ps), sum(q * (1 - q) for q in ps)
    w = sum(r["won"] for r in lv)
    e0 = sum(1 / r["dec"] for r in lv)
    v0 = sum(1 / r["dec"] * (1 - 1 / r["dec"]) for r in lv)
    fl = sum((r["dec"] - 1) if r["won"] else -1 for r in lv) / len(lv)
    net = sum(r["u"] * (r["dec"] - 1) if r["won"] else -r["u"] for r in lv)
    z = (w - exp) / math.sqrt(var) if var else 0.0
    print(f"  {name:38s} live {w:3d}-{len(lv) - w:<3d} {net:+6.1f}u flat {100 * fl:+6.1f}% | the prices expect {e0:5.1f} (z {(w - e0) / math.sqrt(v0):+.2f}) "
          f"| the replay {100 * roi:+5.1f}% on {len(rep):4d} would win {exp:5.1f} | drift z {z:+.2f} {'<-- OUTSIDE 2' if abs(z) >= 2 else ''}")


print(f"\n==== THE DRIFT - live moneyline unit plays since {FROM} against the replay's edge for the same group")
drift("every unit play", live, P)
for t in ("½u", "1u", "2u"):
    drift(f"size {t}", [r for r in live if tier(r["u"]) == t], [r for r in P if tier(r["u"]) == t])
drift("size 3u (one play, 11/19) vs the 💎 cell", [r for r in live if r["u"] >= 2.75], [r for r in P if r["max"]])
for kk, nm in (("dog", "Dog of the Day"), ("max", "💎 hockey max play"), ("floor", "floor"), ("nbafloor", "NBA floor"), ("dogplay", "runner-up dog"),
               ("play", "value play (favorites)"), ("ncaabplay", "college hoops slot (all)"), ("lock", "Lock"), ("gap", "🔍 gap play"), ("nbafav", "NBA favorite play")):
    rep = [r for r in P if (r["kind"] == kk if kk != "max" else r["max"])]
    if kk == "dog":
        rep = [r for r in P if r["kind"] == "dog" and not r["max"]]
    drift(nm, [r for r in live if r["kind"] == kk], rep)
slot = [r for r in live if r["kind"] == "ncaabplay"]
drift("  the slot, read 4 (1u)", [r for r in slot if (r["read"] or 0) < 5 and not r["road3"]], [r for r in P if T.k(r) == "college hoops dog slot, read 4"])
drift("  the slot, read 5+ (2u)", [r for r in slot if (r["read"] or 0) >= 5], [r for r in P if T.k(r) == "college hoops dog slot, read 5+"])
for lg in ("nhl", "nba", "nfl", "ncaaf", "ncaab"):
    drift(f"sport {lg}", [r for r in live if r["lg"] == lg], [r for r in P if r["league"] == lg])
for b in ("fav -150..-101", "+100..+150", "+151..+199", "+200..+350"):
    drift(f"price {b}", [r for r in live if band(r["odds"]) == b], [r for r in P if band(r["odds"]) == b])
drift("hockey ½u", [r for r in live if r["lg"] == "nhl" and r["u"] < 0.75], [r for r in P if r["league"] == "nhl" and r["u"] < 0.75])
drift("hockey 2u", [r for r in live if r["lg"] == "nhl" and tier(r["u"]) == "2u"], [r for r in P if r["league"] == "nhl" and tier(r["u"]) == "2u"])
drift("NBA ½u", [r for r in live if r["lg"] == "nba" and r["u"] < 0.75], [r for r in P if r["league"] == "nba" and r["u"] < 0.75])
drift("college hoops 2u", [r for r in live if r["lg"] == "ncaab" and tier(r["u"]) == "2u"], [r for r in P if r["league"] == "ncaab" and tier(r["u"]) == "2u"])
drift("college football 1u", [r for r in live if r["lg"] == "ncaaf" and tier(r["u"]) == "1u"], [r for r in P if r["league"] == "ncaaf"])
print("  (the live college football 1u plays are 8 🔍 gap plays, paused 11/13 - no rows on this board - and the long Dog / the Lock)")

# ---------------------------------------------------------------- the same days: the rig's rows vs the board that posted
print(f"\n==== THE SAME DAYS - {FROM} -> {T.DAYS[-1]}: the board the rig builds (the close, no injury report, TODAY's code on every day) vs the board that posted")
rig = [r for r in P if r["date"] >= FROM]
rk = {(r["date"], r["team"]) for r in rig}
lk = {(r["date"], r["team"]) for r in live}
print(f"   the rig {len(rig)} moneyline unit plays, the live board {len(live)} graded | the same side on both: {len(rk & lk)}")
cnt = defaultdict(lambda: [0, 0, 0])
for r in rig:
    cnt[r["kind"]][0] += 1
    cnt[r["kind"]][2] += (r["date"], r["team"]) in lk
for r in live:
    cnt["dog" if r["kind"] == "max" else r["kind"]][1] += 1
for kk, (a, b, c) in sorted(cnt.items(), key=lambda kv: -kv[1][1]):
    print(f"   {str(kk):12s} the rig {a:3d} | live {b:3d} | the same side {c:3d}")
print("   by week, the college hoops slot (the kind posting most): the rig / live")
wk = defaultdict(lambda: [0, 0])
for r in rig:
    if r["kind"] == "ncaabplay":
        wk[r["date"][:8] + ("0" if r["date"][8:] < "08" else "1" if r["date"][8:] < "15" else "2" if r["date"][8:] < "22" else "3")][0] += 1
for r in live:
    if r["kind"] == "ncaabplay":
        wk[r["date"][:8] + ("0" if r["date"][8:] < "08" else "1" if r["date"][8:] < "15" else "2" if r["date"][8:] < "22" else "3")][1] += 1
for w_, (a, b) in sorted(wk.items()):
    print(f"      {w_[:7]} week {int(w_[-1]) + 1}: the rig {a} | live {b}")
print("   the college hoops slot on the rig by month, every season (plays a month):")
mo = defaultdict(int)
for r in P:
    if r["kind"] == "ncaabplay" and r["odds"] >= 100:
        mo[r["date"][:7]] += 1
print("      " + "  ".join(f"{m} {n}" for m, n in sorted(mo.items())))

print("\n==== THE WEEK SIDE BY SIDE (11/23 -> 11/29, the code nearly today's on every day): the rig's moneyline plays vs the ones that posted")
A, Z = "2026-11-23", "2026-11-29"
rw = {(r["date"], r["team"]): r for r in rig if A <= r["date"] <= Z}
lw = {(r["date"], r["team"]): r for r in live if A <= r["date"] <= Z}
for key in sorted(set(rw) | set(lw)):
    a, b = rw.get(key), lw.get(key)
    print(f"   {key[0]} {str(key[1])[:18]:18s} | the rig: " + (f"{a['kind']:10s} {a['odds']:+5d} {a['u']:g}u {a['result']:4s}" if a else "-" + " " * 25)
          + " | posted: " + (f"{b['kind']:10s} {b['odds']:+5d} {b['u']:g}u {'won' if b['won'] else 'lost'}" if b else "-"))
both = set(rw) & set(lw)
print(f"   the rig {len(rw)}, posted {len(lw)}, the same side {len(both)}; the same side AND the same size {sum(abs(rw[x]['u'] - lw[x]['u']) < 1e-9 for x in both)}")

print("\n==== THE 💎 CELL ON THIS WEEK'S REBUILD (for the record - the size was settled 11/23, not re-opened)")
mx = [r for r in P if r["max"]]
sib = [r for r in P if r["kind"] == "dog" and r["league"] == "nhl" and r["odds"] <= 150 and not r["max"]]
line("the 💎 cell (b2b spot, score 8+)", mx)
line("the hockey Dog +100..+150 beside it (2u)", sib)
print(f"   a random same-size draw of the hockey Dogs +100..+150 (the 💎 rows in) as good: {T.placebo(mx, sib + [r for r in mx if r['odds'] <= 150])} of 2,000")
