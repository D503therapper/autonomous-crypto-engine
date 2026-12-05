"""12/5 daily studies - the building read and the early league game on the real files: how many teams are ranked this
season, and what a day's college hoops slate reads (the wired stamps, before they go on the board).
python results/studies/daily_1205/live_building.py [day ...]"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_building as sb  # noqa: E402
import sports_data as sd  # noqa: E402


def main():
    days = sys.argv[1:] or ["2026-12-05", "2026-12-06"]
    games = sd.load_games("ncaab")
    t0 = time.time()
    e = sb.edges(games, 2026)
    print(f"ranked this season: {len(e)} teams, weak: {sum(1 for q in e.values() if q <= sb.WEAK_Q)} ({time.time() - t0:.1f}s)")
    n = w = lg = 0
    for g in sorted(games.values(), key=lambda x: x.get("start") or ""):
        if (g.get("start") or "")[:10] not in days:
            continue
        n += 1
        wk, le = sb.weak(games, g["home"], g["start"]), sb.league_early(games, g)
        w += wk is True
        lg += le is True
        if wk or le:
            print(f"  {g['start'][:16]} {g.get('away_name')} {g.get('ml_away')} @ {g.get('home_name')} {g.get('ml_home')} sp {g.get('spread_home')}"
                  f" | weak building: {wk} | league game before Jan 1: {le} | neutral {g.get('neutral')}")
    print(f"games {n}, in a weak building {w}, early league games {lg}")


if __name__ == "__main__":
    main()
