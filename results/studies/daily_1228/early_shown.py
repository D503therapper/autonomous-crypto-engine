"""12/28 daily studies - the board check: every open early row AS THE PAGE SHOWS IT (sports_card_check.early_lines on
the stored why + facts), with what the check took off and why.
python results/studies/daily_1228/early_shown.py"""
import io
import json
import sys
from contextlib import redirect_stdout

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports_card_check as cc  # noqa: E402


def main():
    games = sd.load_games()
    for p in json.load(open("data/sports/early.json"))["picks"]:
        if p.get("result") or p.get("pulled"):
            continue
        lines = [p.get("why")] + list(p.get("facts") or [])
        buf = io.StringIO()
        with redirect_stdout(buf):
            r = cc.early_lines(p, lines, games=games)
        out = r[0] if isinstance(r, tuple) else r
        print("=====", p.get("team"), p.get("line"), p.get("odds"), p.get("start"))
        for a, b in zip(lines, list(out) + [""] * len(lines)):
            print("   stored:", a)
            if a != b:
                print("   SHOWN :", b)
        if buf.getvalue().strip():
            print("   log:", buf.getvalue().strip()[:600])
        if isinstance(r, tuple):
            print("   why:", r[1:])


if __name__ == "__main__":
    main()
