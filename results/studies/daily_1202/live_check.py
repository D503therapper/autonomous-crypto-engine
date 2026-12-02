"""12/2 daily studies - the engine's own read of today's wiring on the games on file (nothing saved): each NBA / hockey
team playing in the next two days, how many of its three top-minutes men sat its last game (sports_sched.top_sat_last),
and the hockey leads' stamps.  python results/studies/daily_1202/live_check.py [from-day] [to-day]"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports_sched as ss  # noqa: E402


def main():
    lo = sys.argv[1] if len(sys.argv) > 1 else "2026-12-02T12"
    hi = sys.argv[2] if len(sys.argv) > 2 else "2026-12-04T12"
    for lg in ("nba", "nhl"):
        games = sd.load_games(lg)
        n = {None: 0, 0: 0, 1: 0, 2: 0, 3: 0}
        for g in sorted(games.values(), key=lambda x: x["start"]):
            if not lo <= g["start"] < hi:
                continue
            for side in ("home", "away"):
                x = ss.top_sat_last(games, lg, g[side], g["start"])
                n[x] += 1
                extra = ""
                if lg == "nhl":
                    extra = f" was_fav_last={ss.was_fav_last(games, lg, g, side)} longest={ss.longest_price(games, lg, g, side)}"
                print(lg, g["start"][:16], f"{g[side + '_name']:16s}", "ml", g.get("ml_" + side), "top_sat_last =", x, extra)
        print(lg, "counts", n)


if __name__ == "__main__":
    main()
