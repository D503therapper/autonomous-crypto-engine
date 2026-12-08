"""12/3 daily studies - the board check: the posted legs, the pick check, the slate check.
python results/studies/daily_1208/board.py [day]"""
import json
import sys

D = sys.argv[1] if len(sys.argv) > 1 else "2026-12-03"
KEYS = ("team", "opp", "odds", "line", "market", "units", "p", "p_market", "raw_own", "dog_read", "spread_stack",
        "start", "result", "price_2nd", "game_id", "side")


def main():
    p = json.load(open("data/sports/picks.json"))
    for r in p:
        if r.get("date") == D:
            print({k: v for k, v in r.items() if k not in ("legs", "ncaab_play")})
            for leg in r["legs"]:
                print("  ", {k: leg.get(k) for k in KEYS})
                print("   keys:", [k for k in leg if any(w in k for w in ("unit", "clos", "best", "max", "score"))])
    for fn in ("pick_check.json", "slate_check.json"):
        print("==", fn, json.dumps(json.load(open("data/sports/" + fn)), ensure_ascii=False)[:3000])


if __name__ == "__main__":
    main()
