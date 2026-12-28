"""12/28 weekly - S3b: every NBA dog +100..+350 at the close, home against road, by season (winners_1228's AFTER rows).
Usage: python results/studies/weekly_1228/s3b_nba_home.py > results/studies/weekly_1228/s3b_nba_home.out"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "units_1228"))
from ulib import *  # noqa
D = [r for r in rows("nba") if 100 <= r["odds"] <= 350]
print("every NBA dog +100..+350 at the close, home against road, by season (winners_1228's rows)")
for nm, fn in (("home", lambda r: r["home"]), ("road", lambda r: not r["home"])):
    line(nm, [r for r in D if fn(r)], print)
    by = defaultdict(list)
    for r in D:
        if fn(r):
            by[r["sea"]].append(r)
    print("     " + "  ".join(f"{s}: {st(v)['w']}-{st(v)['n'] - st(v)['w']} {st(v)['roi']:+.0f}% z{st(v)['z']:+.1f}" for s, v in sorted(by.items())))
