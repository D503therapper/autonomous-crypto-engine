"""12/2 daily studies - how many games each suspect venue key holds, by league, and the keys with no state at all.
python results/studies/daily_1202/venue_games.py"""
import collections
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_data as sd  # noqa: E402

SUS = ("Belleville|ON", "Clinton|SC", "Hamilton|NY", "Madison|AL", "Riverdale|NY", "Rosemont|PA", "Sudbury|ON",
       "Sydney|NS", "Trois Rivieres|QC", "Bimini|", "Dublin|Ireland", "Freeport|Bahamas", "George Town|", "Montego Bay|",
       "Nassau|", "Nuevo Leon|", "Ramstein|", "Rome|Italy", "Saint Thomas|", "San Juan|", "Shanghai|", "Tokyo|",
       "Melbourne|VIC", "Madrid|", "Berlin|")


def main():
    v = json.load(open("data/sports/venues.json"))
    n = collections.Counter()
    last = {}
    tz = collections.defaultdict(collections.Counter)
    for g in sd.load_games().values():
        k = sd.venue_key(g)
        n[(k, g["league"])] += 1
        tz[k][g.get("tzo", "")] += 1
        if g.get("start", "") > last.get(k, ("",))[0]:
            last[k] = (g["start"], g.get("home_name"), g.get("away_name"), g.get("elev"), g.get("tzo"))
    for (k, lg), c in sorted(n.items()):
        if k.startswith(SUS):
            print(k, lg, c, v.get(k), last.get(k), dict(tz[k]))
    print("== no state")
    for k, row in sorted(v.items()):
        if row and k.split("|")[1] == "":
            print("  ", k, [round(x, 2) if isinstance(x, float) else x for x in row],
                  sum(c for (kk, _), c in n.items() if kk == k))


if __name__ == "__main__":
    main()
