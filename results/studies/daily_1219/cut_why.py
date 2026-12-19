"""12/19 daily studies - the board check: every line the page's check takes off today's cards, with the check's own
reason (tools/card_audit.shown with the note hook left on).
python results/studies/daily_1219/cut_why.py [day]"""
import json
import sys

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports_card_check as cc  # noqa: E402
import sports_dashboard as dash  # noqa: E402
import sports_card_guard  # noqa: E402

D = sys.argv[1] if len(sys.argv) > 1 else "2026-12-19"


def main():
    games = sd.load_games()
    dash._GAMES_[0] = games
    real = cc.note

    def note(*a, **k):
        print("      NOTE:", " | ".join(str(x) for x in a)[:400], {x: str(y)[:200] for x, y in k.items()})
        return real(*a, **k)
    cc.note = note
    for pk in json.load(open("data/sports/picks.json")):
        if pk.get("date") != D:
            continue
        leg = pk["legs"][0]
        print("=====", leg["team"])
        lines = [dash.pct_ok(x) for x in sports_card_guard.clean(
            [x for x in dash.fresh_lines(leg, leg.get("breakdown") or []) if isinstance(x, str) and dash.latest_ok(x)],
            leg.get("league"), leg.get("team", ""), leg.get("opp", ""))]
        wl = cc.check_one(pk, leg, leg.get("why_line") or "", games)
        cc.check(pk, leg, lines, games, why=wl)


if __name__ == "__main__":
    main()
