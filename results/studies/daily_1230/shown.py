"""12/12 daily studies - the board check: every card of a day AS THE PAGE SHOWS IT (the card check and the guard run
on the stored lines - tools/card_audit.shown), with the lines the check took off.
python results/studies/daily_1227/shown.py [day]"""
import json
import sys

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
from tools import card_audit as ca  # noqa: E402

D = sys.argv[1] if len(sys.argv) > 1 else "2026-12-12"


def main():
    games = sd.load_games()
    for pk in json.load(open("data/sports/picks.json")):
        if pk.get("date") != D or not pk.get("legs"):
            continue
        leg = pk["legs"][0]
        r = ca.shown(pk, leg, games)
        wl, lines = (r if isinstance(r, tuple) else (None, r))
        print("=====", leg["team"], leg.get("odds"), "| under the pick:", wl)
        shown = [str(x) for x in (lines or [])]
        for x in shown:
            print("    |", x)
        for x in leg.get("breakdown") or []:
            if not any(str(x)[:25] in y for y in shown):
                print("    CUT / REWRITTEN:", x)


if __name__ == "__main__":
    main()
