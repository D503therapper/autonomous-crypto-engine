"""12/9 daily studies - peek at one stored game row / the journal row keys.
python results/studies/daily_1209/peek.py <game id>"""
import json
import sys

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd   # noqa: E402


def main():
    games = sd.load_games()
    for gid in sys.argv[1:]:
        g = games.get(gid) or {}
        print(gid, json.dumps(g, ensure_ascii=False)[:2500])


if __name__ == "__main__":
    main()
