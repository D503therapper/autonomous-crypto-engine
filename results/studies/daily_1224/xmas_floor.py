"""12/24 daily studies - the Christmas NBA slate at tomorrow's 8 AM board, with today's files and no injury lists
(tomorrow's report is not in yet): each dog's score and the NBA floor's own verdict - the floor's 20th play, the one
its judge reads. python results/studies/daily_1224/xmas_floor.py"""
import json
import sys
from datetime import datetime, timezone, date

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports  # noqa: E402


def main():
    games = sd.load_games()
    model = json.load(open("data/sports/model.json"))
    now = datetime(2026, 12, 25, 16, 0, tzinfo=timezone.utc)
    inj = {"nba": {t: [] for g in games.values() if g["league"] == "nba" and g["start"] > "2026-12-01" for t in (g["home"], g["away"])}}
    sd.fetch_injuries = lambda lg: inj.get(lg)
    sports.load_states(games)
    cands = sports.candidates(games, model, now, date(2026, 12, 25), inj)
    for c in cands:
        if c.get("league") == "nba" and c.get("market") == "ml" and (c.get("odds") or 0) >= 100:
            print(f"{c['team']:14s} {c['odds']:+5d} vs {c.get('opp'):14s} score {round(sports.dog_score(c), 2)} p {c.get('p'):.3f} "
                  f"mkt {c.get('p_market'):.3f} second_night {c.get('second_night')} top_sat {c.get('top_sat_last')} "
                  f"fighting {sports.fighting(c)}")
            print("      reasons:", c.get("reasons"))
    print()
    for t, o, w in sports.nba_floor_why(cands):
        print(f"{t} {o:+d}: {w}")
    picks = json.load(open("data/sports/picks.json"))
    print("\nthe floor's record:", sports.nba_floor_record(picks), "| the judge says off:", sports.nba_floor_quit(picks))
    for st in ("won", "lost"):
        q = picks + [{"date": "2026-12-25", "status": st, "floor": {"nba": True}, "legs": []}]
        print(f"   the 20th {st}: {sports.nba_floor_record(q)} -> off {sports.nba_floor_quit(q)}")


if __name__ == "__main__":
    main()
