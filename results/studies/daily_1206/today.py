"""12/6 daily studies - today's posted picks with their sizes and tags, and the card audit as stored.
python results/studies/daily_1206/today.py [day]"""
import json
import sys

D = sys.argv[1] if len(sys.argv) > 1 else "2026-12-06"
SKIP = ("legs", "american", "date", "dec", "kind", "lean", "p_hit", "pnl", "posted", "round", "stake", "status", "tier")


def main():
    p = json.load(open("data/sports/picks.json"))
    for r in p:
        if r.get("date") == D:
            leg = r["legs"][0]
            print(r["kind"], leg["team"], leg["odds"], leg.get("line"), "status", r.get("status"), "pnl", r.get("pnl"),
                  "posted", r.get("posted"), {k: v for k, v in r.items() if k not in SKIP})
    a = json.load(open("data/sports/card_audit.json"))
    print(json.dumps(a, ensure_ascii=False)[:7000])


if __name__ == "__main__":
    main()
