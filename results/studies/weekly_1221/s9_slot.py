"""12/21 - THE WEEKLY SIZING + EDGES REVIEW - S9: THE COLLEGE HOOPS SLOT DOG AT 1u SINCE 12/18 (question 5 - A READ, not
a study: dogs_1217 settled the size four days ago and nothing here re-opens it). Live since 12/18, the slot's live record
by the size it posted at, and ONE drift check the routine owes: live dogs at +200..+350 are 1-11 on the board since
10/25 (z -2.8 against the replay) and two of the week's 1u slot dogs were past +200 (Lindenwood +206, Utah Tech +324) -
the slot as live on the 12/17 rows (dogs_1217/xlib.slot) by price band, every play 1u.
python results/studies/weekly_1221/s9_slot.py > results/studies/weekly_1221/s9_slot.out"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "dogs_1217"))
import xlib as X  # noqa: E402

print("==== LIVE: every graded college hoops slot dog (picks.json)")
tot = {}
for p in json.load(open(os.path.join(REPO, "data", "sports", "picks.json"))):
    np_ = p.get("ncaab_play") or {}
    if np_.get("slot") != "dog" or p.get("status") not in ("won", "lost") or not p.get("units"):
        continue
    l = p["legs"][0]
    w = p["status"] == "won"
    net = p["units"] * (p["dec"] - 1) if w else -p["units"]
    era = "12/18 on (every read 4+ at 1u)" if p["date"] >= "2026-12-18" else "before 12/18"
    for k in (era, f"posted at {p['units']:g}u", "all", "+200..+350" if l["odds"] >= 200 else "+151..+199" if l["odds"] > 150 else "+100..+150"):
        t = tot.setdefault(k, [0, 0, 0.0, 0.0, 0.0])
        t[0] += w
        t[1] += not w
        t[2] += net
        t[3] += p["units"]
        t[4] += 1 / p["dec"]
    if p["date"] >= "2026-12-14":
        print(f"  {p['date']} {l['team'][:18]:18s} {l['odds']:+5d} {p['units']:g}u read {np_.get('dog_read')} {p['status']}")
for k, t in tot.items():
    print(f"  {k:34s} {t[0]}-{t[1]}  {t[2]:+.1f}u on {t[3]:g}u | the prices expect {t[4]:.1f} wins")

print("\n==== THE SLOT AS LIVE ON THE 12/17 ROWS (2023-10 -> 12/15/2026, the close), by price - every play flat")
R = X.load()
S = X.slot(R)
X.cell("the slot, every play", S)
for nm, lo, hi in (("+100..+150", 100, 150), ("+151..+199", 151, 199), ("+200..+350", 200, 350), ("+250..+350", 250, 350)):
    X.cell("  " + nm, [r for r in S if lo <= r["odds"] <= hi])
print("  (dogs_1217 study 4: no price split inside the slot - this is the same answer on every read, not a new cut)")
