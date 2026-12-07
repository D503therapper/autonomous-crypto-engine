"""12/7 daily studies - the board check: every path that names / weighs a quarterback, for one NFL game.
python results/studies/daily_1207/qb_paths.py nfl:401873108"""
import json
import sys

sys.path.insert(0, ".")
import sports_absences as sa      # noqa: E402
import sports_data as sd          # noqa: E402
import sports_players as sp       # noqa: E402
import sports_qb as sq            # noqa: E402


def main():
    gid = sys.argv[1] if len(sys.argv) > 1 else "nfl:401873108"
    games = sd.load_games()
    g = games[gid]
    print({k: g[k] for k in ("home", "away", "home_name", "away_name", "start", "status")})
    sp.CACHE = sp.load()
    rows = sp.CACHE["nfl"]
    for side in ("home", "away"):
        t = g[side]
        print(side, [(r["start"][:10], r["player"], r.get("att"), r.get("yds")) for r in rows if r["team"] == t][-13:])
        print("  call      ", sq.call(rows, "nfl", t, g["start"], team_name=g[side + "_name"]))
        print("  key_players", sa.key_players(games, "nfl", t, g["start"]))
        print("  regular   ", sp._regular_now("nfl", t), "| qb_changed", sa.qb_changed(games, "nfl", t, g["start"]))
        try:
            print("  regulars  ", sorted(sa.regulars(games, "nfl", t, g["start"]) or [])[:60])
        except Exception as e:                       # noqa: BLE001
            print("  regulars ERR", e)
    print("qb_calls:", json.load(open("data/sports/qb_calls.json")).get(gid))


if __name__ == "__main__":
    main()
