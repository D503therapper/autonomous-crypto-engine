"""12/8 daily studies - after the 12/7 tied "final": every graded board pick and early play graded AGAIN off today's
game files (the scores as they stand now) and set against the grade on file. A mismatch = a pick graded on a score
that later changed (or a grader bug). Reads only.
python results/studies/daily_1208/regrade.py"""
import json
import sys
from collections import Counter
from datetime import datetime, timezone

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports  # noqa: E402


def main():
    games = sd.load_games()
    now = datetime.now(timezone.utc)
    c, bad = Counter(), []
    for pk in json.load(open("data/sports/picks.json")):
        if pk.get("status") not in ("won", "lost", "push") or len(pk.get("legs") or []) != 1:
            continue
        leg = pk["legs"][0]
        g = games.get(leg.get("game_id"))
        if not g:
            c["board: no game on file"] += 1
            continue
        again = sports.grade_leg(dict(leg, result=None), g, now)
        c["board: graded picks"] += 1
        if again != pk["status"]:
            c["board: MISMATCH"] += 1
            bad.append(("board", pk.get("date"), leg.get("team"), leg.get("market"), leg.get("line"), leg.get("odds"), "on file", pk["status"],
                        "today's files say", again, f"{g.get('away_name')} {g.get('away_score')} @ {g.get('home_name')} {g.get('home_score')} ({g.get('status')})"))
        if sd.tie_not_final(g):
            c["board: game still a tied final"] += 1
    for p in json.load(open("data/sports/early.json"))["picks"]:
        if p.get("result") not in ("won", "lost", "push"):
            continue
        g = games.get(p.get("game_id"))
        if not g:
            c["early: no game on file"] += 1
            continue
        leg = {"league": p.get("league"), "game_id": p["game_id"], "side": p.get("side"), "team": p.get("team"), "market": p.get("market") or "ml",
               "odds": p.get("odds"), "line": p.get("line"), "start": p.get("start"), "result": None}
        try:
            again = sports.grade_leg(leg, g, now)
        except Exception as e:  # noqa: BLE001
            c[f"early: could not regrade ({type(e).__name__})"] += 1
            continue
        c["early: graded plays"] += 1
        if again != p["result"]:
            c["early: MISMATCH"] += 1
            bad.append(("early", p.get("start"), p.get("team"), p.get("market"), p.get("line"), p.get("odds"), "on file", p["result"],
                        "today's files say", again, f"{g.get('away_name')} {g.get('away_score')} @ {g.get('home_name')} {g.get('home_score')} ({g.get('status')})"))
    n_tied = sum(1 for g in games.values() if sd.tie_not_final(g) and (g.get("start") or "") >= "2026-09-01" and str(g.get("stype")) != "1")
    print(dict(c))
    print("tied 'finals' in the game files this season (regular season, leagues that can't tie):", n_tied)
    for g in games.values():
        if sd.tie_not_final(g) and (g.get("start") or "") >= "2026-09-01" and str(g.get("stype")) != "1":
            print("   ", g["id"], g["start"], g.get("away_name"), g.get("away_score"), "@", g.get("home_name"), g.get("home_score"), "lines", g.get("ls_away"), "/", g.get("ls_home"))
    for b in bad:
        print("  ", b)


if __name__ == "__main__":
    main()
