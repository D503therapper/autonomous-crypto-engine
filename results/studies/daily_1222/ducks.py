"""12/22 daily studies - the board check: the 13:38 UTC preview had the Ducks +102 as the 2u hockey Dog (dog score 12.0,
the Golden Knights on a back-to-back). They did not post. The day's candidate rows are built again offline (no network,
nothing saved) and the Ducks row is printed with what the Dog's own rules say about it.
python results/studies/daily_1222/ducks.py [team] [HH:MM utc]"""
import json
import sys
from datetime import datetime, timezone, date

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports  # noqa: E402

TEAM = sys.argv[1] if len(sys.argv) > 1 else "Ducks"
HM = sys.argv[2] if len(sys.argv) > 2 else "16:00"


def main():
    games = sd.load_games()
    model = json.load(open("data/sports/model.json"))
    now = datetime(2026, 12, 22, int(HM[:2]), int(HM[3:]), tzinfo=timezone.utc)
    sports.load_states(games)
    for label, price in (("AS POSTED AT (the price on file, -102 from 13:40 UTC)", None), ("THE PREVIEW'S PRICE (+102 / -122)", ("102", "-122"))):
        if price:
            g = games["nhl:401892993"]
            g["ml_home"], g["ml_away"] = price
        cands = sports.candidates(games, model, now, date(2026, 12, 22), None)
        for c in cands:
            if c.get("team") == TEAM and c.get("market") == "ml":
                print("=====", label, "|", c.get("team"), c.get("odds"))
                for k in ("p", "p_market", "raw_own", "edge", "edge_own", "hrs_me", "hrs_opp", "rested_vs_b2b", "day_game_me",
                          "reasons", "hurt", "waiting", "trap", "absent_lift"):
                    print("   ", k, ":", json.dumps(c.get(k), ensure_ascii=False, default=str))
                try:
                    c["dog_score"] = sports.dog_score(c)
                except Exception as e:  # noqa: BLE001
                    print("    dog_score failed:", e)
                print("    dog_score:", c.get("dog_score"), "| max play score:", sports.max_play_score(c),
                      "| the max-play spot:", sports.max_play_leg(c), "| fighting:", sports.fighting(c),
                      "| own beats the price:", sports.own_beats(c))
                print("    the value play's bar (sports.plays): good", sports.good(c), "| tier", sports.leg_tier(c), "| real value",
                      sports.real_value(c), "| by a real point", sports.value_edge_ok(c), "| own margin", sports.own_margin(c),
                      "| a favorite's price (under +100)", c["odds"] < 100)


if __name__ == "__main__":
    main()
