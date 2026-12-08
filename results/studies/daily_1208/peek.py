"""12/8 daily studies - print game-file rows as stored.  python results/studies/daily_1208/peek.py <gid> [<gid> ...]"""
import json
import sys

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402


def main():
    games = sd.load_games()
    for k in sys.argv[1:]:
        if k in games:
            print(k, json.dumps(games[k], ensure_ascii=False))
        else:
            hits = [x for x in games if k in x or k in json.dumps([games[x].get("home_name"), games[x].get("away_name"), games[x].get("start")])]
            for x in hits[-12:]:
                g = games[x]
                print(x, g["start"], g.get("away_name"), g.get("away_score"), "@", g.get("home_name"), g.get("home_score"), g.get("status"), g.get("stype"), g.get("neutral"))


if __name__ == "__main__":
    main()
