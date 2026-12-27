"""12/27 - THE PROFIT OVERHAUL, step 1: the honest live picture through 12/26. Every graded board unit play and early
play since 10/25 (the 12/22 audit's loader, results/studies/audit_1222/A_record/arec.py - picks.json, early.json, the
pick journal's close, our own line tape, the final scores), by sport / kind / size / price band / month, hockey apart.
Read only.   python results/studies/overhaul_1227/o1_live.py > results/studies/overhaul_1227/o1_live.out"""
import os
import sys
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "audit_1222", "A_record"))
import arec as lib  # noqa: E402

rows = [r for r in lib.load() if r["date"] >= lib.FROM]


def table(title, rs, key, minn=1, pad=46):
    by = defaultdict(list)
    for r in rs:
        k = key(r)
        if k is not None:
            by[k].append(r)
    print(f" -- {title}")
    for k in sorted(by, key=lambda k: -len(by[k])):
        if len(by[k]) >= minn:
            print(lib.fmt(str(k), by[k], pad))


def sport(r):
    return {"nhl": "hockey", "nba": "NBA", "ncaab": "college hoops", "ncaaf": "college football", "nfl": "NFL"}.get(r["lg"], str(r["lg"]))


def fd(r):
    if r["market"] == "total":
        return "total"
    if r["market"] == "spread":
        return "spread"
    return "ML favorite" if r["odds"] < 0 else "ML dog"


for name, rs in (("EVERYTHING since 10/25", rows), ("DECEMBER", [r for r in rows if r["date"] >= "2026-12-01"]),
                 ("SINCE 12/23 (the audit's wiring)", [r for r in rows if r["date"] >= "2026-12-23"])):
    print(f"\n===== {name} =====")
    print(lib.fmt("all", rs))
    print(lib.fmt("board", [r for r in rs if r["src"] == "board"]))
    print(lib.fmt("early box", [r for r in rs if r["src"] == "early"]))
    table("by sport", rs, sport)
    table("by sport x side", rs, lambda r: sport(r) + " / " + fd(r))
    table("by kind", rs, lambda r: r["kind"])
    table("by kind x sport", rs, lambda r: r["kind"] + " / " + sport(r), minn=3, pad=60)
    table("by size", rs, lambda r: lib.tier(r["u"]))
    table("by size, hockey apart", rs, lambda r: lib.tier(r["u"]) + (" hockey" if r["lg"] == "nhl" else " the rest"))
    table("by price band", rs, lambda r: lib.band(r["odds"], r["market"]))
    table("by price band, hockey apart", rs, lambda r: lib.band(r["odds"], r["market"]) + (" hockey" if r["lg"] == "nhl" else " the rest"), pad=50)
    table("by month", rs, lambda r: r["date"][:7])
    table("by month, hockey apart", rs, lambda r: r["date"][:7] + (" hockey" if r["lg"] == "nhl" else " the rest"))
    table("home / road / neutral (sides)", rs, lambda r: None if r["market"] == "total" else ("neutral" if r["neutral"] else "home" if r["home"] else "road") + " " + fd(r))

print("\n===== THE RUNNING TOTAL BY WEEK (board + early) =====")
wk = defaultdict(list)
import datetime
for r in rows:
    d = datetime.date.fromisoformat(r["date"])
    wk[(d - datetime.timedelta(days=d.weekday())).isoformat()].append(r)
run = 0
for k in sorted(wk):
    s = lib.stat(wk[k])
    run += s["net"]
    print(f"  week of {k}: {s['w']}-{s['l']} {s['net']:+6.1f}u on {s['risk']:5.1f}u   running {run:+6.1f}u")
