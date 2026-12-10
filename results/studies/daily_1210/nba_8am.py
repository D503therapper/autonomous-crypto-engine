"""12/10 daily studies - the board check: a 13-game NBA night and no NBA play. Every NBA game of the day with the
moneylines our line tape held at the 8:00 AM board (the last row at or before 16:02 UTC) and the ones it holds now -
which dogs were inside the NBA floor's +100..+199 band when the board was built.
python results/studies/daily_1210/nba_8am.py [day] [board stamp]"""
import glob
import json
import sys
from datetime import datetime, timedelta

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd   # noqa: E402

D = sys.argv[1] if len(sys.argv) > 1 else "2026-12-10"
AT = sys.argv[2] if len(sys.argv) > 2 else "2026-12-10T16:02"


def main():
    games = sd.load_games()
    lo = datetime.strptime(D, "%Y-%m-%d") + timedelta(hours=8)
    hi = lo + timedelta(hours=24)
    day = {k: g for k, g in games.items() if g["league"] == "nba" and g.get("start")
           and lo <= datetime.strptime(g["start"][:16], "%Y-%m-%dT%H:%M") < hi}
    tape = {k: [] for k in day}
    for f in sorted(glob.glob("data/sports/line_history/*.jsonl"))[-2:]:
        for ln in open(f):
            try:
                r = json.loads(ln)
            except ValueError:
                continue
            if r.get("g") in tape:
                tape[r["g"]].append(r)
    for k, g in sorted(day.items(), key=lambda x: x[1]["start"]):
        rows = sorted(tape[k], key=lambda r: r["t"])
        at8 = [r for r in rows if r["t"][:16] <= AT]
        b = at8[-1] if at8 else {}
        dog8 = None
        try:
            a, h = float(b.get("a")), float(b.get("h"))
            dog8 = (g["away_name"], a) if a > h else (g["home_name"], h)
        except (TypeError, ValueError):
            pass
        band = dog8 is not None and 100 <= dog8[1] <= 199
        print(f"  {g['start'][11:16]} {g['away_name']} @ {g['home_name']}: at the board {b.get('a')} / {b.get('h')} ({b.get('t')}), "
              f"now {g.get('ml_away')} / {g.get('ml_home')}, open {g.get('ml_away_open')} / {g.get('ml_home_open')} | the dog at the board: "
              f"{dog8} {'IN the floor band' if band else 'outside +100..+199'} | men counted out {g.get('inj_away')} / {g.get('inj_home')}")


if __name__ == "__main__":
    main()
