"""12/31 daily studies - yesterday's early-box plays (games of the Pacific day D) with the box score, the close and the units.
python results/studies/daily_1231/yday_early.py 2026-12-30"""
import json, sys, glob, os, csv
from datetime import datetime, timedelta
D = sys.argv[1] if len(sys.argv) > 1 else "2026-12-30"
def ptday(s):
    return (datetime.strptime(s[:16], "%Y-%m-%dT%H:%M") - timedelta(hours=8)).strftime("%Y-%m-%d")
K = ("totalRebounds", "offensiveRebounds", "fieldGoalsMade-fieldGoalsAttempted", "threePointFieldGoalsMade-threePointFieldGoalsAttempted", "freeThrowsMade-freeThrowsAttempted", "turnovers")
def box(gid):
    for f in sorted(glob.glob("data/sports/teamstats/ncaab*.jsonl")) + sorted(glob.glob("data/sports/teamstats/ncaab/*.jsonl")):
        for ln in open(f):
            if gid in ln:
                r = json.loads(ln)
                if r.get("gid") == gid:
                    return r["teams"]
tot = 0.0; w = l = 0
for r in json.load(open("data/sports/early.json"))["picks"]:
    if r.get("start") and ptday(r["start"]) == D and r.get("result"):
        u = r.get("units") or 0; dec = 1 + (100 / -r["odds"] if r["odds"] < 0 else r["odds"] / 100)
        pnl = u * (dec - 1) if r["result"] == "won" else -u if r["result"] == "lost" else 0
        tot += pnl; w += r["result"] == "won"; l += r["result"] == "lost"
        print(f"{r['team']} {r.get('line')} ({r['odds']}) {u}u {r['spot']} stack {r.get('stack')} n {r.get('stack_n')} -> {r['result']} {pnl:+.2f} | {r.get('score')} | 8am {r.get('line_8am')} close {r.get('close')} clv {r.get('clv')} | 2nd {(r.get('price_2nd') or {}).get('line')}")
        b = box(r["game_id"]) or {}
        for tid, st in b.items():
            print("     ", tid, {k.split("-")[0][:14]: st.get(k) for k in K})
print(f"early box {w}-{l} {tot:+.2f}u")
