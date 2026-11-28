"""11/28 daily studies - the 11/27 pick audit re-run with the fix (the audit's close = the close record's). Read only:
prints, writes nothing.  python results/studies/daily_1128/yday4.py"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_audit as sa  # noqa: E402
import sports_data as sd  # noqa: E402


def main():
    games = {}
    for lg in ("nhl", "nba", "ncaab"):
        games.update(sd.load_games(lg))
    picks = json.load(open("data/sports/picks.json"))
    r = sa.audit_day(picks, games, "2026-11-27")
    print(json.dumps(r, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
