"""Probe: the daily CSVs in bikerlfh/probetsapp (datasets/YYYYMMDD.csv) - rows, odds coverage, leagues, time stamps."""
import collections
import csv
import glob
import sys

D = sys.argv[1]
tot = odd = 0
by_day = {}
lg = collections.Counter()
lgo = collections.Counter()
stage = collections.Counter()
ids = set()
dup = 0
ex = []
for f in sorted(glob.glob(D + "/datasets/*.csv")):
    n = o = 0
    for r in csv.DictReader(open(f, encoding="utf-8"), delimiter=";"):
        n += 1
        if r["external_id"] in ids:
            dup += 1
        ids.add(r["external_id"])
        lg[(r["league"], r["gender"])] += 1
        stage[r["stage"]] += 1
        if r["h_odds"] and r["a_odds"]:
            o += 1
            lgo[(r["league"], r["gender"])] += 1
            if len(ex) < 5:
                ex.append(r)
    by_day[f[-12:-4]] = (n, o)
    tot += n
    odd += o
print(tot, odd, "dup ids", dup, "days", len(by_day))
print(" ".join("%s:%d/%d" % (k[4:], v[1], v[0]) for k, v in by_day.items()))
for k, v in lg.most_common():
    print(k, v, lgo[k])
print(stage)
for r in ex:
    print(r)
