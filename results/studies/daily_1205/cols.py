"""12/5 daily studies - how full each game-file column is, by league and year (which columns can carry a study).
python results/studies/daily_1205/cols.py"""
import collections
import csv
import glob

KS = ("h1_ml_home", "h1_spread_home", "total", "wx_rain", "wx_wind", "ml_home_open", "ls_home", "inj_home", "indoor")
for lg in ("nba", "nhl", "ncaab", "nfl", "ncaaf"):
    c, n = collections.Counter(), collections.Counter()
    for f in sorted(glob.glob(f"data/sports/games/{lg}/*.csv")):
        yr = f.split("/")[-1][:4]
        for r in csv.DictReader(open(f)):
            if r["status"] != "final":
                continue
            n[yr] += 1
            for k in KS:
                if r.get(k) not in (None, ""):
                    c[(yr, k)] += 1
    print(lg)
    for yr in sorted(n):
        print("  ", yr, n[yr], {k: c[(yr, k)] for k in KS})
