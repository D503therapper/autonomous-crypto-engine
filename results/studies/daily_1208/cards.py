"""12/8 daily studies - every posted leg of a day as stored (all keys, the card, the spares) + the open early rows.
python results/studies/daily_1208/cards.py [day]"""
import json
import sys

D = sys.argv[1] if len(sys.argv) > 1 else "2026-12-08"


def main():
    for r in json.load(open("data/sports/picks.json")):
        if r.get("date") == D:
            leg = r["legs"][0]
            print("=====", {k: v for k, v in r.items() if k != "legs"})
            for k, v in leg.items():
                if k in ("breakdown", "spare"):
                    continue
                print("  ", k, ":", json.dumps(v, ensure_ascii=False)[:700])
            for x in leg.get("breakdown", []):
                print("     |", x)
            for x in leg.get("spare", []):
                print("     s|", x)
    e = json.load(open("data/sports/early.json"))
    for r in e["picks"]:
        if str(r.get("start", ""))[:10] >= D:
            print("=== EARLY")
            for k, v in r.items():
                print("  ", k, ":", json.dumps(v, ensure_ascii=False)[:900])


if __name__ == "__main__":
    main()
