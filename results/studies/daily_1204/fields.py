"""12/3 daily studies - which box fields has SPORTS_FINDINGS.md never named? Prints every team-box / player-box field
of a league with how many lines of the findings carry its name (0 = never read).
python results/studies/daily_1203/fields.py"""
import csv
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def main():
    txt = open(os.path.join(ROOT, "SPORTS_FINDINGS.md")).read()
    for lg in ("nba", "nhl", "ncaab", "nfl", "ncaaf"):
        keys = {}
        for fn in [os.path.join(ROOT, "data/sports/teamstats", lg + ".jsonl")]:
            if not os.path.exists(fn):
                continue
            for i, ln in enumerate(open(fn)):
                if i % 200:
                    continue
                try:
                    r = json.loads(ln)
                except ValueError:
                    continue
                for side in (r.get("teams") or {}).values() if isinstance(r, dict) else []:
                    if isinstance(side, dict):
                        for k in side:
                            keys[k] = keys.get(k, 0) + 1
                for k in (r if isinstance(r, dict) else {}):
                    keys.setdefault("TOP:" + k, 0)
        print("==", lg, "team box:")
        print("  ", ", ".join(f"{k}({len(re.findall(re.escape(k.replace('TOP:', '')), txt))})" for k in sorted(keys)))
    for fn in sorted(glob.glob(os.path.join(ROOT, "data/sports/players/*.csv"))):
        keys = {}
        with open(fn) as f:
            for i, row in enumerate(csv.DictReader(f)):
                if i > 400000:
                    break
                if i % 500:
                    continue
                try:
                    for k in json.loads(row.get("stats") or "{}"):
                        keys[k] = keys.get(k, 0) + 1
                except ValueError:
                    pass
                cols = list(row.keys())
        print("==", os.path.basename(fn), cols)
        print("  ", ", ".join(f"{k}({len(re.findall(re.escape(k), txt))})" for k in sorted(keys)))


if __name__ == "__main__":
    main()
