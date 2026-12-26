"""12/26 board check - the Lightning at the Panthers, the Dog of the Day the 13:38 UTC preview had at +105 2u:
its row rebuilt at each price our line tape saw that morning (+105 / +100 / -105), the goalie page as it stands.
python results/studies/daily_1226/lightning.py"""
import json
import sys
from datetime import datetime, timezone, date

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports  # noqa: E402

GID = "nhl:401892994"


def main():
    games = sd.load_games()
    model = json.load(open("data/sports/model.json"))
    sports.load_states(games)
    now = datetime(2026, 12, 26, 16, 0, tzinfo=timezone.utc)
    inj = {lg: {} for lg in ("nba", "nfl", "ncaaf", "ncaab")}
    inj["nhl"] = {t: [] for g in games.values() if g["league"] == "nhl" and g["start"] > "2026-12-20" for t in (g["home"], g["away"])}
    sd.fetch_injuries = lambda lg: inj.get(lg)
    for h, a in ((-125, 105), (-120, 100), (-115, -105)):
        games[GID]["ml_home"], games[GID]["ml_away"] = str(h), str(a)
        cands = sports.candidates(games, model, now, date(2026, 12, 26), inj)
        for c in cands:
            if c.get("game_id") == GID and c.get("market") == "ml" and c.get("side") == "away":
                sports.score_reason(c)
                try:
                    sc = round(sports.dog_score(c), 2)
                except Exception as e:  # noqa: BLE001
                    sc = repr(e)
                print(f"Lightning {a:+d} (Panthers {h:+d}): read {c['p']:.3f} own {c.get('raw_own')} mkt {c.get('p_market'):.3f} "
                      f"dog score {sc} gate {sports.dog_gate(c) if hasattr(sports, 'dog_gate') else '-'} "
                      f"waiting {c.get('waiting')} reasons {c.get('reasons')} good {sports.good(c)}")


if __name__ == "__main__":
    main()
