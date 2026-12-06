"""12/6 daily studies - one posted leg, every key but the write-up.  python results/studies/daily_1206/leg.py Ducks [day]"""
import json
import sys

D = sys.argv[2] if len(sys.argv) > 2 else "2026-12-06"


def main():
    for r in json.load(open("data/sports/picks.json")):
        if r.get("date") == D and r["legs"][0]["team"] == sys.argv[1]:
            leg = r["legs"][0]
            for k in sorted(leg):
                if k not in ("breakdown", "spare"):
                    print(f"{k}: {json.dumps(leg[k], ensure_ascii=False)[:700]}")
            print("spare:", len(leg.get("spare") or []))
            for x in leg.get("spare") or []:
                print("   s|", json.dumps(x, ensure_ascii=False)[:300])


if __name__ == "__main__":
    main()
