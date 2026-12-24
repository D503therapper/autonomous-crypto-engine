"""12/23 daily studies - the board check: why the NBA floor took the 76ers (+181) and not the Nuggets (the 13:38 UTC
preview's play). Today's NBA moneyline dogs built again offline at the 8 AM board with the injury lists the posted leg
carries for its own game and nobody else's (the morning's report is not kept), each with the floor's own verdict.
python results/studies/daily_1224/nba_floor.py"""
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
    now = datetime(2026, 12, 23, 16, 0, tzinfo=timezone.utc)
    inj = {"nba": {t: [] for g in games.values() if g["league"] == "nba" and g["start"] > "2026-12-01" for t in (g["home"], g["away"])}}
    g76 = games["nba:401910179"]
    inj["nba"][g76["home"]] = [("LeBron James", "F", "Out"), ("Joel Embiid", "C", "Out"), ("Ariel Hukporti", "C", "Out")]
    inj["nba"][g76["away"]] = [("Jabari Smith Jr.", "F", "Out")]
    sd.fetch_injuries = lambda lg: inj.get(lg)
    sports.load_states(games)
    cands = sports.candidates(games, model, now, date(2026, 12, 23), inj)
    for c in cands:
        if c.get("league") == "nba" and c.get("market") == "ml" and (c.get("odds") or 0) >= 100:
            try:
                sc = round(sports.dog_score(c), 2)
            except Exception as e:  # noqa: BLE001
                sc = str(e)[:40]
            print(f"{c['team']:14s} {c['odds']:+5d} vs {c.get('opp'):14s} score {sc} p {c.get('p'):.3f} mkt {c.get('p_market'):.3f} "
                  f"raw_own {c.get('raw_own')} second_night {c.get('second_night')} top_sat {c.get('top_sat_last')} "
                  f"fighting {sports.fighting(c)} trap {c.get('trap')}")
            print("      reasons:", c.get("reasons"))
    print()
    for t, o, w in sports.nba_floor_why(cands):
        print(f"{t} {o:+d}: {w}")
    # the second-night hold (live from the 12/24 games), DRY-RUN on today's slate with the switch date moved back
    print()
    print("the second-night hold, dry-run on today's slate (the switch moved to 12/23):")
    sports.NBA_2ND_NIGHT_HOLD_FROM = "2026-12-23"
    from datetime import timedelta
    m = {}
    kept = sports.second_night_hold(cands, now, m)
    print("   held at the 8 AM board:", sorted(m.get("second_night_seen") or {}))
    late = datetime(2026, 12, 24, 0, 30, tzinfo=timezone.utc) - timedelta(hours=3)
    back = sports.second_night_hold(cands, late, m, say=None)
    print("   rows at 8 AM:", len(cands), "->", len(kept), "| 3 hours before a 4:30 PM PT tip:", len(back),
          "| carrying the morning price:", [(c["team"], c.get("held_2nd")) for c in back if c.get("held_2nd")])


if __name__ == "__main__":
    main()
