"""12/3 daily studies - every key of the posted legs of a day (the board check / yesterday).
python results/studies/daily_1203/legs.py 2026-12-03 [width]"""
import json
import sys


def main():
    days = [a for a in sys.argv[1:] if a.startswith("20")] or ["2026-12-03"]
    w = int(next((a for a in sys.argv[1:] if a.isdigit()), 500))
    for r in json.load(open("data/sports/picks.json")):
        if r.get("date") in days:
            print("=====", {k: v for k, v in r.items() if k != "legs"})
            for leg in r["legs"]:
                for k, v in leg.items():
                    print("   ", k, ":", json.dumps(v, ensure_ascii=False)[:w])


if __name__ == "__main__":
    main()
