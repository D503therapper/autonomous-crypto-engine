"""Probe: how many of the JKM872 repo's table tennis rows carry a pre-match price AND a final result."""
import collections
import glob
import json
import sys

D = sys.argv[1]
rs = json.load(open(D + "/outputs/result_store.json"))
print(len(rs), collections.Counter(v.get("sport") for v in rs.values()))
tt = {k: v for k, v in rs.items() if v.get("sport") == "table_tennis"}
print(list(tt.items())[:2])
print(collections.Counter(v.get("status") for v in tt.values()))
o = hit = 0
seen = set()
days = collections.Counter()
for f in sorted(glob.glob(D + "/results/*table_tennis*.json")):
    d = json.load(open(f))
    for m in d.get("matches", []):
        k = m.get("matchUrl")
        od = m.get("odds") or {}
        if not (od.get("home") and od.get("away")) or k in seen:
            continue
        seen.add(k)
        o += 1
        r = rs.get(k)
        if r and r.get("status") == "finished":
            hit += 1
            days[d["date"][:7]] += 1
print(o, hit, sorted(days.items()))
