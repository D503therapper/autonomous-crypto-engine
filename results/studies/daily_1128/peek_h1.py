"""11/28 daily studies - does the game file hold a first-half moneyline BEFORE the game (the 8 AM question)?
Games not started yet, by day: how many carry a full-game moneyline, how many a first-half one.
python results/studies/daily_1128/peek_h1.py"""
import os
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_data as sd  # noqa: E402


def main():
    for lg in ("ncaab", "ncaaf", "nfl", "nba"):
        G = sd.load_games(lg)
        by = defaultdict(lambda: [0, 0, 0])
        for g in G.values():
            if (g.get("start") or "") < "2026-11-20":
                continue
            k = (g["start"][:10], g.get("status"))
            by[k][0] += 1
            by[k][1] += bool(g.get("ml_home"))
            by[k][2] += bool(g.get("h1_ml_home"))
        print(lg, "day/status: games, with a moneyline, with a first-half moneyline")
        for k in sorted(by)[-14:]:
            print("   ", k, by[k])


if __name__ == "__main__":
    main()
