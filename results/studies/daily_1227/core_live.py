"""12/27 daily studies - THE CORE BOARD's kinds, live (picks.json + early.json, graded, from 10/25): each kind's
record, units, what its prices expected, and its number against the close (the pick journal's beat_close_pts where the
journal holds the pick). A read of the record, not a study - sizes are the Monday review's.
python results/studies/daily_1227/core_live.py"""
import json
import math
import sys
from collections import defaultdict

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports  # noqa: E402


def dec(o):
    return 1 + (o / 100 if o > 0 else 100 / -o)


def kind_of(p, leg):
    lg, mk, o = leg.get("league"), leg.get("market", "ml"), leg.get("odds") or 0
    if p.get("stack_play") or p.get("spot") == "stack_night":
        return "hoops spread stack"
    if p.get("spot") == "alt_over":
        return "altitude over"
    if p.get("spot") == "nba_out_over":
        return "NBA over (main guys sit)"
    if p.get("nba_fav"):
        return "NBA favorite play (1u)"
    if lg == "nba" and mk == "ml" and o < 0:
        return "NBA favorite, other (Lock / value / opening line)"
    if lg == "nba" and mk == "ml":
        return "x OFF: NBA dog"
    if lg in ("nfl", "ncaaf") and mk in ("ml", "spread"):
        return "x OFF: football side"
    if lg == "nhl":
        if p.get("max_play") or leg.get("max_play"):
            return "hockey 💎 max play"
        if p.get("kind") == "dog":
            return "hockey Dog of the Day"
        if p.get("dog_play") or p.get("dog_play_2u") or p.get("dog_play_1u"):
            return "hockey runner-up dog"
        if p.get("floor"):
            return "hockey floor dog (½u)"
        if p.get("kind") == "lock":
            return "hockey Lock"
        return "hockey favorite value play (½u)" if o < 0 else "hockey other dog play"
    if lg == "ncaab":
        np_ = p.get("ncaab_play") or {}
        if p.get("ncaab_max"):
            return "hoops 💎 max play"
        if np_.get("slot") == "dog":
            return "hoops slot dog"
        if np_.get("slot") == "fav":
            return "hoops favorite slot"
        if p.get("gap") is not None:
            return "x OFF: hoops 🔍 gap play (paused 12/23)"
        return "hoops other"
    return f"other ({lg} {mk})"


rows = []
for p in sports.dedupe_picks(json.load(open("data/sports/picks.json"))):
    if p.get("date", "") < "2026-10-25" or p.get("status") not in ("won", "lost") or p.get("lean") or len(p.get("legs") or []) != 1:
        continue
    u = sports.units_for(p) or 0
    if u <= 0:
        continue
    leg = p["legs"][0]
    rows.append((kind_of(p, leg), p["status"] == "won", u, leg.get("odds"), p["date"], leg.get("game_id"), leg.get("side"), leg.get("market", "ml")))
for e in json.load(open("data/sports/early.json"))["picks"]:
    if e.get("result") not in ("won", "lost") or str(e.get("start", ""))[:10] < "2026-10-25" or not e.get("units"):
        continue
    rows.append((kind_of(e, e), e["result"] == "won", e["units"], e.get("odds"), str(e.get("start"))[:10], e.get("game_id"), e.get("side"), e.get("market", "ml")))
clv = {}
for j in json.load(open("data/sports/pick_journal.json")):
    if j.get("beat_close_pts") is not None:
        clv[(j.get("game_id"), j.get("market"), j.get("odds"))] = j["beat_close_pts"]
agg = defaultdict(list)
for r in rows:
    agg[r[0]].append(r)
    agg["ALL THE CORE" if not r[0].startswith("x OFF") else "ALL THAT IS OFF"].append(r)
print(f"{'kind':52s} {'W-L':>7s} {'units':>16s} {'ROI':>7s} {'expected':>9s} {'z':>5s}  the close")
for k in sorted(agg):
    rs = agg[k]
    w = sum(r[1] for r in rs)
    net = sum(r[2] * (dec(r[3]) - 1) if r[1] else -r[2] for r in rs)
    st = sum(r[2] for r in rs)
    ps = [1 / dec(r[3]) for r in rs]
    ex, var = sum(ps), sum(q * (1 - q) for q in ps)
    cs = [clv[(r[5], r[7], r[3])] for r in rs if (r[5], r[7], r[3]) in clv]
    cl = f"{sum(cs) / len(cs):+.2f} pts on {len(cs)}" if cs else "-"
    print(f"{k:52s} {w:3d}-{len(rs) - w:<3d} {net:+7.2f}u on {st:5.1f}u {100 * net / st:+6.1f}% {ex:9.1f} {(w - ex) / math.sqrt(var):+5.1f}  {cl}")
