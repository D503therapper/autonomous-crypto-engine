"""11/30 daily studies - yesterday's picks (11/29: New Mexico +1.5 half a unit, Celtics +164 half a unit; copied from 11/28: Heat +130
half a unit, Wichita St +170 half a unit) read off the files: the legs, the pick audit, the close.
python results/studies/daily_1128/yday.py [-v]"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
DAY = "2026-11-29"
SKIP = ("breakdown", "facts", "spare", "bd_tags", "review", "sold")


def main():
    p = json.load(open("data/sports/picks.json"))
    for r in p:
        if r.get("date") == DAY:
            for leg in r["legs"]:
                print("\n##", {k: v for k, v in r.items() if k != "legs"})
                print({k: leg[k] for k in sorted(leg) if k not in SKIP})
                if "-v" in sys.argv:
                    for k in ("breakdown", "review"):
                        print(k.upper(), json.dumps(leg.get(k), ensure_ascii=False)[:2500])
    for fn in ("pick_audit.json", "clv_record.json", "pick_check.json"):
        try:
            a = json.load(open("data/sports/" + fn))
        except (OSError, ValueError) as e:
            print("==", fn, e)
            continue
        print("\n==", fn, list(a.keys())[:12] if isinstance(a, dict) else len(a))
        if isinstance(a, dict) and DAY in a:
            print(json.dumps(a[DAY], ensure_ascii=False, indent=0)[:6000])
        if fn == "clv_record.json":
            print("spreads_moved:", json.dumps(a.get("spreads_moved"))[:600])
            for k, v in a.items():
                if isinstance(v, list):
                    for x in v:
                        if isinstance(x, dict) and (x.get("date") == DAY or x.get("day") == DAY):
                            print(k, json.dumps(x, ensure_ascii=False)[:500])


if __name__ == "__main__":
    main()
