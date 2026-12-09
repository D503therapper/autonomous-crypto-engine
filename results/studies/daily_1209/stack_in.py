"""12/9 daily studies - the board check: what each posted college hoops leg's stack / read stands on, as stored.
python results/studies/daily_1209/stack_in.py [day]"""
import json
import sys

D = sys.argv[1] if len(sys.argv) > 1 else "2026-12-09"
KEYS = ("cold_shoot", "opp_cold_shoot", "efg_gap", "opp_efg_gap", "tp_net", "opp_tp_net", "ranked_road", "vs_ranked_road",
        "ats_gap", "reb_gap", "top_out", "opp_top_out", "units", "units_posted", "home", "neutral", "games_in",
        "opp_games_in", "weak_building", "league_early", "p", "w_p", "edge", "edge_own", "raw_own", "dog_score")


def main():
    for r in json.load(open("data/sports/picks.json")):
        if r.get("date") == D:
            leg = r["legs"][0]
            print(leg["team"], {k: leg.get(k) for k in KEYS})
            print("   ", {k: leg[k] for k in leg if any(w in k for w in ("tune", "deep", "rank", "unit", "stack"))})
            print("    record:", {k: r.get(k) for k in ("units", "stake", "tier", "kind", "stack_play", "ncaab_play", "best")})


if __name__ == "__main__":
    main()
