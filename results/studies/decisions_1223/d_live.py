"""12/23 - FABLE DECIDES (II): the live numbers behind each call. Data on disk only (picks.json, early.json,
pick_journal.json, lead_tracker.json, the game files) - nothing is fetched, nothing is written but this output.
python results/studies/decisions_1223/d_live.py > results/studies/decisions_1223/d_live_out.txt"""
import json
import math
import os
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports_leads as sl  # noqa: E402

SINCE = "2026-10-25"


def dec(o):
    return 1 + (o / 100 if o > 0 else 100 / -o)


def rec(rows):
    """rows: (won True/False, american, units). -> words."""
    rows = [r for r in rows if r[0] is not None]
    if not rows:
        return "0-0"
    w = sum(1 for r in rows if r[0])
    u = sum(r[2] * (dec(r[1]) - 1) if r[0] else -r[2] for r in rows)
    st = sum(r[2] for r in rows)
    exp = sum(1 / dec(r[1]) for r in rows)                   # (the price's own win chance, the vig left in)
    var = sum((1 / dec(r[1])) * (1 - 1 / dec(r[1])) for r in rows)
    z = (w - exp) / math.sqrt(var) if var else 0
    return f"{w}-{len(rows) - w}, {u:+.1f}u on {st:g}u ({100 * u / st:+.1f}%) - the prices expected {exp:.1f} wins (z {z:+.1f})"


picks = [p for p in json.load(open("data/sports/picks.json")) if p.get("date", "") >= SINCE and len(p.get("legs") or []) == 1
         and p.get("status") in ("won", "lost") and not p.get("lean") and p.get("units")]
journal = {(r.get("date"), r.get("game_id"), r.get("market"), r.get("kind")): r for r in json.load(open("data/sports/pick_journal.json"))}


def row(p):
    return (p["status"] == "won", p["legs"][0]["odds"], p["units"])


def L(p):
    return p["legs"][0]


print("== CALL 1 - the star's 2u on a Dog of the Day whose own size is 1/2u ==")
nba_dog = [p for p in picks if p["kind"] == "dog" and L(p)["league"] == "nba"]
print("NBA Dog of the Day, live:", rec([row(p) for p in nba_dog]))
for p in nba_dog:
    print(f"   {p['date']} {L(p)['team']} {L(p)['odds']:+d} {p['units']:g}u {'STAR-2u ' if p.get('best_2u') else ''}{p['status']}")
raise_ = [p for p in picks if p.get("best_2u") and p["kind"] == "dog" and L(p)["league"] == "nba"]
print("the raise itself (the extra 1.5u on an NBA Dog):", rec([(p["status"] == "won", L(p)["odds"], 1.5) for p in raise_]))
star2 = [p for p in picks if p.get("best_2u")]
print("every 2u star, live:", rec([row(p) for p in star2]))
print("   ... hockey:", rec([row(p) for p in star2 if L(p)["league"] == "nhl"]))
print("   ... not hockey:", rec([row(p) for p in star2 if L(p)["league"] != "nhl"]))
nba_dogs_all = [p for p in picks if L(p)["league"] == "nba" and L(p).get("market", "ml") == "ml" and L(p)["odds"] >= 100]
print("every NBA moneyline dog we bet (any kind), live:", rec([row(p) for p in nba_dogs_all]))
print("   ... at +100..+150:", rec([row(p) for p in nba_dogs_all if L(p)["odds"] <= 150]))
print("   ... flat 1u, +100..+150:", rec([(p["status"] == "won", L(p)["odds"], 1.0) for p in nba_dogs_all if L(p)["odds"] <= 150]))
by = defaultdict(list)
for p in picks:
    by[(p["units"], "hockey" if L(p)["league"] == "nhl" else "the rest")].append(row(p))
for k in sorted(by):
    print(f"   size {k[0]:g}u, {k[1]}: {rec(by[k])}")

print()
print("== CALL 2 - the NBA dog on its second night: 8 AM or after its report ==")
games = {}
for lg in ("nhl", "nba", "ncaab"):
    games.update(sd.load_games(lg))
tag = defaultdict(list)
for r in sl.load():
    g = games.get(r["game_id"]) or {}
    if g.get("status") != "final" or r.get("market") == "spread":
        continue
    try:
        hs, as_ = float(g["home_score"]), float(g["away_score"])
    except (KeyError, TypeError, ValueError):
        continue
    if hs == as_:
        continue
    for t in r["tags"]:
        if sl.counts(t, r.get("odds")):
            tag[t].append(((hs > as_) == (r["side"] == "home"), r.get("odds") or 100, 1.0))
for t in ("NBA dog on the second night of a back-to-back, the 8 AM price (the -1's judge)",
          "NBA dog whose top-3 minutes man sat its last game, the 8 AM price (the -1's judge)",
          "NBA small fav -150..-101, its top three all played its last game, not a second night, the 8 AM price (lead)",
          "NHL dog whose top-3 ice-time skater sat its last game, the 8 AM price (the -1's judge)"):
    print(f"tracker, every side the engine saw: {t}\n      {rec(tag.get(t, []))}")
print("our own NBA dog bets against the close (pick_journal):")
moved = []
for p in nba_dogs_all:
    j = journal.get((p["date"], L(p)["game_id"], "ml", p["kind"])) or next(
        (r for r in journal.values() if r.get("date") == p["date"] and r.get("game_id") == L(p)["game_id"] and r.get("market") == "ml"), None)
    if not j or j.get("close") in (None, ""):
        continue
    d = 100 * (1 / dec(j["close"]) - 1 / dec(L(p)["odds"]))        # + = the close liked our side more than our price
    moved.append((d, p))
print(f"   {len(moved)} with a close; the close moved our way on {sum(d > 0.5 for d, _ in moved)}, against on {sum(d < -0.5 for d, _ in moved)}")
for lo, hi, name in ((-99, -2, "the close moved 2+ points AGAINST us"), (-2, 2, "inside 2 points"), (2, 99, "2+ points our way")):
    rs = [row(p) for d, p in moved if lo <= d < hi]
    print(f"   {name}: {rec(rs)}")
sn = [p for p in nba_dogs_all if L(p).get("second_night") is True or L(p).get("b2b_me") is True]
print("our NBA dog bets on their own second night (leg stamp b2b_me / second_night):", rec([row(p) for p in sn]))
for p in sn:
    j = next((r for r in journal.values() if r.get("date") == p["date"] and r.get("game_id") == L(p)["game_id"] and r.get("market") == "ml"), {})
    print(f"   {p['date']} {L(p)['team']} {L(p)['odds']:+d} {p['units']:g}u {p['status']} - closed {j.get('close')}, ours out at the post: {L(p).get('outs') or []}")

print()
print("== CALL 4 - the stack play's nightly cap ==")
stack = [p for p in json.load(open("data/sports/picks.json")) if p.get("stack_play") and p.get("status") in ("won", "lost")]
print("the stack play, live:", rec([row(p) for p in stack]))
print("   ... games from 12/22 (the cap of 6):", rec([row(p) for p in stack if p["date"] >= "2026-12-22"]))
n_by_day = defaultdict(int)
for p in stack:
    n_by_day[p["date"]] += 1
print("   nights by how many posted:", dict(sorted(((k, sum(1 for v in n_by_day.values() if v == k)) for k in set(n_by_day.values())))))
posted = {(p["date"], L(p)["game_id"]) for p in json.load(open("data/sports/picks.json")) if p.get("stack_play")}
side = defaultdict(list)
for r in sl.load():
    if "college hoops spread side, study stack +0.05+" not in r["tags"] or r.get("market") != "spread":
        continue
    g = games.get(r["game_id"]) or {}
    if g.get("status") != "final":
        continue
    try:
        m = (float(g["home_score"]) - float(g["away_score"])) * (1 if r["side"] == "home" else -1) + float(r["line"])
    except (KeyError, TypeError, ValueError):
        continue
    if m:
        side["posted" if (r["day"], r["game_id"]) in posted else "not posted (the cap, the price check, a hold, a game we were on)"].append((m > 0, -110, 0.5))
for k, v in side.items():
    print(f"   tracker, stack +0.05 sides {k}: {rec(v)}")

print()
print("== CALL 5 - the rest ==")
early = json.load(open("data/sports/early.json")).get("picks") or []
alt = [e for e in early if e.get("spot") == "alt_over" and e.get("result") in ("won", "lost")]
print("the altitude over, live:", rec([(e["result"] == "won", e.get("odds") or -110, e.get("units") or 1.0) for e in alt]))
for spot in ("nba_out_over", "bye", "euro_under"):
    rs = [e for e in early if e.get("spot") == spot and e.get("result") in ("won", "lost")]
    print(f"early spot {spot}, live:", rec([(e["result"] == "won", e.get("odds") or -110, e.get("units") or 0.5) for e in rs]))
hk = [p for p in picks if L(p)["league"] == "nhl" and p["kind"] in ("dog", "play") and 100 <= L(p)["odds"] <= 150 and p["units"] >= 2]
print("hockey dogs at 2u+ (+100..+150), live:", rec([row(p) for p in hk]))
gap = [p for p in picks if p.get("gap") is not None and L(p)["league"] == "ncaab"]
print("the hoops gap play, live:", rec([row(p) for p in gap]))
slot = [p for p in picks if (p.get("ncaab_play") or {}).get("slot") == "dog"]
print("the hoops dog slot, live:", rec([row(p) for p in slot]))
for u in sorted({p["units"] for p in slot}):
    print(f"   ... posted at {u:g}u:", rec([row(p) for p in slot if p["units"] == u]))
print("every unit play since 10/25 (the board):", rec([row(p) for p in picks]))
