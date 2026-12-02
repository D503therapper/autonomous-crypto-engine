"""11/29 daily studies - each 11/28 card as the page's check lets it stand today (what it cut, and why).
python results/studies/daily_1129/yday3.py [team]"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_data as sd  # noqa: E402
import sports_card_check as cc  # noqa: E402

DAY = sys.argv[2] if len(sys.argv) > 2 else "2026-12-01"


def main():
    want = sys.argv[1] if len(sys.argv) > 1 else ""
    games = {}
    for lg in ("nhl", "nba", "ncaab", "ncaaf"):
        games.update(sd.load_games(lg))
    for pk in json.load(open("data/sports/picks.json")):
        if pk.get("date") != DAY:
            continue
        leg = pk["legs"][0]
        if want and want not in leg.get("team", ""):
            continue
        n0 = len(cc.CAUGHT) if hasattr(cc, "CAUGHT") else 0
        lines = cc.check(pk, leg, list(leg.get("breakdown") or []), games, leg.get("why_line") or "")
        print("\n###", leg["team"], "| stored", len(leg.get("breakdown") or []), "-> page", len(lines))
        for x in lines:
            print("   ", x)
        if hasattr(cc, "CAUGHT"):
            for c in list(cc.CAUGHT)[n0:]:
                print("  CAUGHT", str(c)[:260])


if __name__ == "__main__":
    main()
