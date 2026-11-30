"""11/30 weekly review - WHY IS THE COLLEGE HOOPS DOG SLOT POSTING MORE THIS NOVEMBER THAN THE REPLAY'S NOVEMBERS?
(16 on the rig for 11/2026, 5-8 in 11/2023 - 11/2025, the same code.) Every college hoops dog +100..+350 on the rig by
month: how many games carried a moneyline at all, how many dogs had a dog read on file, how many read 4+, and which
facts the read stood on. A thin month = fewer priced games or fewer reads, not a different rule.
Usage: python results/studies/weekly_1130/peek_rate.py > results/studies/weekly_1130/peek_rate.out"""
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dogs_1117"))
import dlib as D  # noqa: E402

R = [r for r in D.r3() if r["league"] == "ncaab"]
mo = defaultdict(lambda: defaultdict(int))
facts = defaultdict(Counter)
for r in R:
    m = r["date"][:7]
    mo[m]["sides"] += 1
    if not 100 <= r["odds"] <= 350:
        continue
    mo[m]["dogs"] += 1
    dr = r.get("dog_read")
    if dr is None:
        dr = (r.get("x") or {}).get("dog_read")
    if dr is not None:
        mo[m]["read on file"] += 1
        mo[m]["read 3+"] += dr >= 3
        mo[m]["read 4+"] += dr >= 4
        mo[m]["read 5+"] += dr >= 5
    if r.get("kind") == "ncaabplay":
        mo[m]["THE SLOT"] += 1
        for k_, v in (r.get("parts") or {}).items():
            if v:
                facts[m[:4] + ("-fall" if m[5:] >= "07" else "-spring")][k_] += 1
    gi, og = r.get("games_in"), r.get("opp_games_in")
    if gi is not None and og is not None and min(gi, og) >= 4:
        mo[m]["both 4+ games"] += 1
cols = ["sides", "dogs", "both 4+ games", "read on file", "read 3+", "read 4+", "read 5+", "THE SLOT"]
print("month    " + " ".join(f"{c:>14s}" for c in cols))
for m in sorted(mo):
    print(f"{m}  " + " ".join(f"{mo[m][c]:14d}" for c in cols))
print("\nthe facts under the slot's plays (how many plays carried each part of the read), by half-season:")
for s_ in sorted(facts):
    print(f"  {s_}: " + ", ".join(f"{k_} {n}" for k_, n in facts[s_].most_common(12)))
print("\nkeys on a slot row:", sorted(next((r for r in R if r.get("kind") == "ncaabplay"), {}).keys()))
