"""12/12 daily studies - the board check: a team's season, game by game, with the non-D1 schools marked.
python results/studies/daily_1212/sched.py <league> <team name> [more names]"""
import sys

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd           # noqa: E402
import sports_model as sm          # noqa: E402


def main():
    lg = sys.argv[1]
    games = sd.load_games()
    fin = [g for g in sm.finals(games, lg) if g["start"] >= "2026-10-01"]
    d1 = sm.ncaab_d1(sm.finals(games, "ncaab")) if lg == "ncaab" else None
    for name in sys.argv[2:]:
        print("==", name)
        for g in fin:
            if name in (g.get("home_name"), g.get("away_name")):
                home = g["home_name"] == name
                us, th = [int(float(x)) for x in ((g["home_score"], g["away_score"]) if home else (g["away_score"], g["home_score"]))]
                oid = g["away"] if home else g["home"]
                tag = "" if lg != "ncaab" or d1 is None or str(oid) in d1 else "  (NOT D1)"
                print("  ", g["start"][:10], "H" if home else "A", "N" if str(g.get("neutral")) in ("1", "True") else " ",
                      "W" if us > th else "L", f"{us}-{th}", g["away_name"] if home else g["home_name"], tag)


if __name__ == "__main__":
    main()
