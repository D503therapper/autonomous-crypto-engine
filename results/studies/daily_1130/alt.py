"""11/30 daily studies - the altitude over's LIVE record (data/sports/early.json, spot alt_over) in two lines, against
its replay (499-342 +13.1% at the close 2018-26). Read only - NOT a study: the play is judged at 50 graded by its own
quit rule (sports_early.ALT_OVER_QUIT).  python results/studies/daily_1130/alt.py [-v]"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_data as sd  # noqa: E402


def main():
    e = json.load(open("data/sports/early.json"))
    games = sd.load_games("ncaab")
    rows = [p for p in e["picks"] if p.get("spot") == "alt_over"]
    if "-v" in sys.argv:
        print(sorted(rows[-1].keys()) if rows else "none")
    w = l = 0
    u = 0.0
    beat = n_close = 0
    for p in rows:
        g = games.get(p.get("game_id")) or {}
        st = p.get("status") or p.get("result")
        units = float(p.get("units") or 0)
        dec = sd.decimal(p["odds"]) if p.get("odds") else 1.91
        if st == "won":
            w += 1
            u += units * (dec - 1)
        elif st == "lost":
            l += 1
            u -= units
        lr = p.get("line_record") or {}
        tot = None
        try:
            tot = float(g.get("total"))
        except (TypeError, ValueError):
            pass
        try:
            pts = float(g["home_score"]) + float(g["away_score"])
        except (KeyError, TypeError, ValueError):
            pts = None
        line = p.get("line") if p.get("line") is not None else p.get("total")
        if st in ("won", "lost") and tot is not None and line is not None:
            n_close += 1
            beat += float(line) < tot
        print(f"{p.get('day') or p.get('date')} {g.get('away_name')} @ {g.get('home_name')}: over {line} ({p.get('odds')}) {units}u"
              f" -> {st}, {pts} points, closed {tot}; line_record {json.dumps(lr)[:160]}")
    print(f"LIVE: {w}-{l}, {u:+.2f}u; got a lower number than the closing total on {beat} of {n_close}")


if __name__ == "__main__":
    main()
