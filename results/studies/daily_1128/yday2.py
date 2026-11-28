"""11/28 daily studies - one game's player box (who played, minutes, points) and its game file / team box.
python results/studies/daily_1128/yday2.py nba:401909326 [name filter]"""
import csv
import gzip
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_data as sd  # noqa: E402


def main():
    gid = sys.argv[1]
    lg = gid.split(":")[0]
    flt = sys.argv[2].lower() if len(sys.argv) > 2 else ""
    g = sd.load_games(lg).get(gid) or {}
    print({k: v for k, v in g.items() if not isinstance(v, (dict, list)) and v not in (None, "")})
    try:
        import sports_roster as sr
        for r in sr.team_rows(lg):
            if r["gid"] == gid:
                for t, b in r["teams"].items():
                    print("TEAM", t, json.dumps(b)[:900])
    except Exception as e:  # noqa: BLE001
        print("no team box", e)
    try:
        with gzip.open(os.path.join(sd.DATA, "roster", f"{lg}_2026.csv.gz"), "rt") as f:
            for row in csv.DictReader(f):
                if row["gid"] == gid and flt in row["player"].lower():
                    st = json.loads(row["stats"] or "{}")
                    print(row["team"], row["player"], row.get("group"), row.get("starter"),
                          {k: st[k] for k in list(st)[:9]})
    except OSError as e:
        print("no player box", e)


if __name__ == "__main__":
    main()
