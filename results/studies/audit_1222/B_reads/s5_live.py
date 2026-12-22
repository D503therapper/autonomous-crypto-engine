"""S5 - THE LIVE SIDE (read only: data/sports/pick_journal.json, lead_tracker.json, the game files).
 a. LIVE CALIBRATION: every graded moneyline pick in the journal - what the price said (price_says, juice in), what the
    engine's read said (win_p; dog_p for a dog off the dog score), what happened. By sport, by kind, by how far the
    read sat over the price.
 b. EVERY TRACKER TAG WITH 25+ GRADED (the weights' judges and the leads): W-L, what the posted prices expected, z,
    flat ROI - the live record of each weight next to its study's direction. A tag that says (fade) should LOSE."""
import csv, glob, json, math, os, sys
from collections import defaultdict

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
J = json.load(open(os.path.join(REPO, "data/sports/pick_journal.json")))


def dec(o):
    return 1 + (o / 100 if o > 0 else 100 / -o)


def show(name, rs, read):
    rs = [r for r in rs if r.get("result") in ("won", "lost")]
    if not rs:
        return
    w = sum(r["result"] == "won" for r in rs)
    ps = sum(1 / dec(r["odds"]) for r in rs)
    rd = [read(r) for r in rs]
    rdn = [x for x in rd if x is not None]
    net = sum((dec(r["odds"]) - 1) if r["result"] == "won" else -1 for r in rs)
    un = sum(r.get("pnl_units") or 0 for r in rs)
    var = sum(1 / dec(r["odds"]) * (1 - 1 / dec(r["odds"])) for r in rs)
    print(f"  {name:44s} {w:3d}-{len(rs) - w:<3d} | the price needed {ps:5.1f} (z {(w - ps) / math.sqrt(var):+5.2f}) | the read claimed {sum(rdn) * len(rs) / max(1, len(rdn)):5.1f} "
          f"({100 * (sum(rdn) / max(1, len(rdn)) - ps / len(rs)):+5.1f} pts a pick over the price) | flat {100 * net / len(rs):+6.1f}% | units {un:+6.2f}")


def read(r):
    return r.get("dog_p") or r.get("weighed") or r.get("win_p")


print("== a. LIVE CALIBRATION - the journal's graded picks (since 10/25 where the journal starts)")
print(f"   journal rows {len(J)}, graded {sum(1 for r in J if r.get('result') in ('won', 'lost'))}, first {min(r['date'] for r in J)}, last {max(r['date'] for r in J)}")
ML = [r for r in J if r.get("market") == "ml" and not r.get("lean") and (r.get("units") or 0) > 0]
SP = [r for r in J if r.get("market") == "spread" and not r.get("lean") and (r.get("units") or 0) > 0]
show("every moneyline unit pick", ML, read)
show("every spread unit pick", SP, read)
for lg in ("nhl", "nba", "nfl", "ncaaf", "ncaab"):
    show(f"moneyline: {lg}", [r for r in ML if r["league"] == lg], read)
    show(f"   {lg} dogs", [r for r in ML if r["league"] == lg and r["odds"] >= 100], read)
    show(f"   {lg} favorites", [r for r in ML if r["league"] == lg and r["odds"] < 100], read)
print("  -- by how far the read sat over the price (the read's claimed edge, points of win chance)")
for lo, hi in ((-99, 0), (0, 2), (2, 4), (4, 6), (6, 9), (9, 99)):
    show(f"claimed edge {lo:+d}..{hi:+d} pts", [r for r in ML if read(r) is not None and lo <= 100 * (read(r) - 1 / dec(r["odds"])) < hi], read)
print("  -- the same, the OWN read (own_read) instead of the weighed one")
for lo, hi in ((-99, -3), (-3, 0), (0, 2), (2, 4), (4, 8), (8, 99)):
    show(f"own read {lo:+d}..{hi:+d} pts over the price", [r for r in ML if r.get("own_read") is not None and lo <= 100 * (r["own_read"] - 1 / dec(r["odds"])) < hi], lambda r: r.get("own_read"))
print("  -- by month")
for m in ("2026-10", "2026-11", "2026-12"):
    show(f"moneyline {m}", [r for r in ML if r["date"][:7] == m], read)
    show(f"spread {m}", [r for r in SP if r["date"][:7] == m], read)
print("  -- beat the close or not (beat_close_pts: + = we got a better price than the close)")
for nm, sel in (("beat the close by 1+ pts", lambda r: (r.get("beat_close_pts") or 0) >= 1), ("inside a point", lambda r: r.get("beat_close_pts") is not None and abs(r["beat_close_pts"]) < 1),
                ("the close beat us by 1+ pts", lambda r: (r.get("beat_close_pts") or 0) <= -1), ("no close on file", lambda r: r.get("beat_close_pts") is None)):
    show(nm, [r for r in ML if sel(r)], read)

# b. the tracker
G = {}
for f in glob.glob(os.path.join(REPO, "data/sports/games/*/*.csv")):
    lg = f.split(os.sep)[-2]
    for g in csv.DictReader(open(f)):
        G[g.get("id")] = g
LT = json.load(open(os.path.join(REPO, "data/sports/lead_tracker.json")))
rec = defaultdict(lambda: dict(w=0, l=0, exp=0.0, var=0.0, net=0.0, first="9", last="0"))
for r in LT:
    g = G.get(r["game_id"]) or {}
    if g.get("status") != "final":
        continue
    try:
        hs, as_ = float(g["home_score"]), float(g["away_score"])
    except (KeyError, ValueError, TypeError):
        continue
    o = r.get("odds") or 100
    if r.get("market") == "spread":
        try:
            m = (hs - as_ if r["side"] == "home" else as_ - hs) + float(r["line"])
        except (KeyError, TypeError, ValueError):
            continue
        if m == 0:
            continue
        won, p = m > 0, 0.5
    elif hs == as_:
        continue
    else:
        won, p = (hs > as_) == (r["side"] == "home"), 1 / dec(o)
    for t in r["tags"]:
        if r.get("tease"):
            continue
        x = rec[t]
        x["w" if won else "l"] += 1
        x["exp"] += p
        x["var"] += p * (1 - p)
        x["net"] += (dec(o) - 1) if won else -1
        x["first"], x["last"] = min(x["first"], r["day"]), max(x["last"], r["day"])
print(f"\n== b. THE TRACKER - {len(rec)} tags graded here, the {sum(1 for x in rec.values() if x['w'] + x['l'] >= 25)} with 25+ graded (exp = the posted price's wins, juice in; a spread tag against 50%)")
print(f"  {'tag':96s} {'W-L':>9s} {'exp':>6s} {'z':>6s} {'flat':>7s}  first")
rows = [(t, x) for t, x in rec.items() if x["w"] + x["l"] >= 25]
for t, x in sorted(rows, key=lambda q: (q[1]["w"] - q[1]["exp"]) / math.sqrt(q[1]["var"])):
    n = x["w"] + x["l"]
    z = (x["w"] - x["exp"]) / math.sqrt(x["var"])
    fade = "(fade)" in t or "judge" in t
    flag = ""
    if "(fade)" in t and z > 1.0:
        flag = "  <-- a FADE that is WINNING"
    elif "(fade)" in t and z < -1.0:
        flag = "  (fade holding)"
    print(f"  {t[:96]:96s} {x['w']:4d}-{x['l']:<4d} {x['exp']:6.1f} {z:+6.2f} {100 * x['net'] / n:+6.1f}%  {x['first'][5:]}{flag}")
