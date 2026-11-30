"""11/30 - THE WEEKLY FABLE SIZING + EDGES REVIEW - S4: EVERY QUIT RULE AND WHERE ITS LIVE COUNT STANDS (read only -
picks.json, early.json and the engine's own quit functions). A judge reads at its own sample size, never before.
Usage: python results/studies/weekly_1130/s4_judges.py > results/studies/weekly_1130/s4_judges.out"""
import json
import os
import sys
from collections import defaultdict

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
os.chdir(REPO)
sys.path.insert(0, REPO)
import sports           # noqa: E402
import sports_early     # noqa: E402
import sports_nba_out   # noqa: E402

ps = json.load(open(os.path.join(REPO, "data", "sports", "picks.json")))
gr = [p for p in ps if p.get("status") in ("won", "lost") and p.get("units") and not p.get("lean") and len(p.get("legs") or []) == 1]


def rec(rs):
    w = sum(p["status"] == "won" for p in rs)
    net = sum(p["units"] * (p["dec"] - 1) if p["status"] == "won" else -p["units"] for p in rs)
    risk = sum(p["units"] for p in rs)
    return f"{w}-{len(rs) - w}, {net:+.1f}u on {risk:g}u ({100 * net / risk if risk else 0:+.0f}%), {100 * w / len(rs) if rs else 0:.0f}% won"


def row(name, rs, rule, off):
    n, bar = rule
    what = f"under {100 * bar:.0f}% won" if bar > 0 else f"under {100 * bar:+.0f}% on the units"
    print(f"  {name:44s} {len(rs):3d} of {n:3d} graded | {rec(rs) if rs else '-':46s} | off at {n}: {what} | the engine says: {'OFF' if off else 'on'}")


print("==== THE BOARD'S JUDGES")
row("💎 hockey max play", [p for p in gr if p.get("max_play")], sports.MAX_PLAY_QUIT, sports.max_play_quit(ps))
row("💎 college hoops max play", [p for p in gr if p.get("ncaab_max")], sports.NCAAB_MAX_PLAY_QUIT, sports.ncaab_max_play_quit(ps))
row("the runner-up dog", [p for p in gr if p.get("dog_play")], sports.DOG_PLAY_QUIT, sports.dog_play_quit(ps))
row("the NBA floor", [p for p in gr if (p.get("floor") or {}).get("nba")], sports.NBA_FLOOR_QUIT, sports.nba_floor_quit(ps))
row("the college hoops spread stack (½u)", [p for p in gr if p.get("stack_play")], sports.NCAAB_STACK_PLAY_QUIT, sports.ncaab_stack_play_quit(ps))
for slot in ("dog", "fav"):
    row(f"the college hoops {slot} slot", [p for p in gr if (p.get("ncaab_play") or {}).get("slot") == slot], sports.NCAAB_PLAY_QUIT, sports.ncaab_play_quit(ps, slot))
gp = [p for p in gr if p.get("gap") is not None]
for lg in ("ncaaf", "ncaab"):
    x = [p for p in gp if p["legs"][0].get("league") == lg]
    print(f"  {'🔍 gap play - ' + lg:44s} {len(x):3d} of  50 graded | {rec(x) if x else '-':46s} | judged at 50: cut under -5%"
          + (" | paused 11/13" if lg == "ncaaf" else ""))

print("\n==== THE EARLY BOX'S JUDGES (every graded early play on file, never a pulled one)")
st = json.load(open(os.path.join(REPO, "data", "sports", "early.json")))
ep = st["picks"]
ep = list(ep.values()) if isinstance(ep, dict) else ep
by = defaultdict(list)
for p in ep:
    if p.get("result") in ("won", "lost") and p.get("units") and not p.get("pulled"):
        by[str(p.get("spot") or (p.get("spots") or ["exam scan"])[0])].append(p)


def erec(rs):
    w = sum(p["result"] == "won" for p in rs)
    net = 0.0
    for p in rs:
        o = p.get("odds") or -110
        net += p["units"] * (o / 100 if o > 0 else 100 / -o) if p["result"] == "won" else -p["units"]
    risk = sum(p["units"] for p in rs)
    return f"{w}-{len(rs) - w}, {net:+.1f}u on {risk:g}u ({100 * net / risk:+.0f}%)"


rules = dict(sports_early.SPOT_QUIT)
rules["euro_under"] = sports_early.EURO_QUIT
rules["alt_over"] = sports_early.ALT_OVER_QUIT
rules["nba_out_over"] = sports_nba_out.QUIT
off = set(getattr(sports_early, "SPOTS_OFF", set())) | set(getattr(sports_early, "SPOTS_OFF_FROM", {}) or {})
for sp, rs in sorted(by.items(), key=lambda kv: -len(kv[1])):
    r = rules.get(sp)
    j = (f"off at {r[0]}: " + (f"under {100 * r[1]:.0f}% won" if r[1] > 0 else f"under {100 * r[1]:+.0f}% on the units")) if r else "no judge of its own"
    print(f"  {sp:16s} {len(rs):3d}{(' of ' + str(r[0])) if r else '':7s} graded | {erec(rs):34s} | {j}{' | PAUSED' if sp in off else ''}")
