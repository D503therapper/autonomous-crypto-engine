"""12/5 daily studies - the wired stamps on the real files: every priced game of the next days as board candidates
(both sides, the moneyline and the spread), through sports.mark_building / weigh_ncaab_building_fav / mark_1205 and the
tracker's tags - what reads, what it costs in seconds. Nothing is saved.
python results/studies/daily_1205/live_check2.py [first-day] [last-day]"""
import json
import os
import sys
import time
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports  # noqa: E402
import sports_data as sd  # noqa: E402
import sports_leads as sl  # noqa: E402
import sports_model as sm  # noqa: E402


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def main():
    lo = sys.argv[1] if len(sys.argv) > 1 else "2026-12-06"
    hi = sys.argv[2] if len(sys.argv) > 2 else "2026-12-08"
    games = sd.load_games()
    elo = sm.ratings(games, json.load(open("data/sports/model.json")))
    cands = []
    for g in games.values():
        lg = g.get("league")
        if lg not in ("ncaab", "nba", "nfl") or not lo <= (g.get("start") or "")[:10] <= hi or g.get("status") == "final":
            continue
        mh, ma, sp = num(g.get("ml_home")), num(g.get("ml_away")), num(g.get("spread_home"))
        for side, o, line in (("home", mh, sp), ("away", ma, None if sp is None else -sp)):
            base = {"league": lg, "side": side, "home": side == "home", "team": g.get(side + "_name"), "game_id": g["id"],
                    "start": g["start"], "dog_ctx": {}, "reasons": []}
            if o:
                d = 1 + (o / 100 if o > 0 else 100 / -o)
                cands.append({**base, "market": "ml", "odds": o, "dec": d, "edge_own": 0.0})
            if line is not None:
                cands.append({**base, "market": "spread", "odds": -110, "line": line})
    t0 = time.time()
    sports.mark_building(games, cands)
    sports.weigh_ncaab_building_fav(cands)
    t1 = time.time()
    sports.mark_1205(games, cands, elo)
    t2 = time.time()
    print(f"candidates {len(cands)}: mark_building {t1 - t0:.1f}s, mark_1205 {t2 - t1:.1f}s")
    cnt, tags = Counter(), Counter()
    for c in cands:
        for k in ("weak_building", "league_early", "building_fav", "short_night", "vs_short_night", "cross_conf", "faced_best"):
            if k in c:
                cnt[(c["league"], k, c[k])] += 1
        for t in sl.daily_1205_tags(c, sports):
            tags[t] += 1
            print(f"   {c['start'][:16]} {c['league']} {c['market']:6s} {c['side']:4s} {str(c['team'])[:18]:18s} {c.get('odds')} {c.get('line') or ''} -> {t[:80]}")
    for k in sorted(cnt, key=str):
        print("  stamp", k, cnt[k])
    for t, n in tags.most_common():
        print("  tag", n, t)


if __name__ == "__main__":
    main()
