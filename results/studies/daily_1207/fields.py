"""12/7 daily studies - what a game row holds, a league at a time (how often each field is filled on the finished
games), and the columns of the QB file - the check before a study is planned on a column.
python results/studies/daily_1207/fields.py"""
import csv
import sys
from collections import Counter

sys.path.insert(0, ".")
import sports_data as sd      # noqa: E402


def main():
    for lg in ("nfl", "ncaaf", "nba", "nhl", "ncaab"):
        games = sd.load_games(lg)
        fin = [g for g in games.values() if g.get("status") == "final"]
        c = Counter()
        for g in fin:
            for k, v in g.items():
                if v not in (None, ""):
                    c[k] += 1
        print(f"== {lg}: {len(fin)} finals, first {min(g['start'] for g in fin)[:10]}")
        print("  ", ", ".join(f"{k} {v * 100 // len(fin)}%" for k, v in sorted(c.items())))
    for lg in ("nfl", "ncaaf"):
        rows = list(csv.DictReader(open(f"data/sports/players/{lg}.csv")))
        print(f"== players/{lg}.csv: {len(rows)} rows, {rows[0]['start'][:10]} .. {rows[-1]['start'][:10]}; columns {list(rows[0].keys())}")


if __name__ == "__main__":
    main()
