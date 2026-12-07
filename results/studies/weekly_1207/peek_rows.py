"""12/7 weekly review - a look at what a college hoops dog row of the replay rig holds (read only)."""
import glob
import json
import os
from collections import Counter

n = 0
kinds = Counter()
for f in sorted(glob.glob(os.path.expanduser("~/.cache/d503_dogs1117/rows/f*.jsonl"))):
    for ln in open(f):
        r = json.loads(ln)
        if r["league"] == "ncaab" and r["market"] == "ml" and r["odds"] >= 100:
            kinds[str(r.get("kind"))] += 1
            if r.get("kind") and n < 2:
                n += 1
                print(r)
print(kinds)
