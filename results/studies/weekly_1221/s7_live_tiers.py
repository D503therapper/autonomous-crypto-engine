"""12/21 - THE WEEKLY SIZING + EDGES REVIEW - S7: THE LIVE SIZE TIERS, BOARD + EARLY BOX, AND WHAT IS IN THE 1u TIER
(read only - the dashboard's own ledger, sports.units_ledger, the way the 12/6 skeptic's audit counted: every graded
unit play once). The audit: "1u plays 35-53, -9.6u; 2u+ plays 23-11, +45u". The question for a size: is the 1u tier's
loss a group that still posts at 1u TODAY, or groups a dated rule already cut / paused / re-sized?
Each 1u play is put in one of: PAUSED (the kind no longer posts), RE-SIZED (the kind posts at another size today),
STILL 1u (posts at 1u today).
Usage: python results/studies/weekly_1221/s7_live_tiers.py > results/studies/weekly_1221/s7_live_tiers.out"""
import csv
import glob
import json
import math
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
os.chdir(REPO)
sys.path.insert(0, REPO)
import sports           # noqa: E402
import sports_early     # noqa: E402

D = "data/sports/"


def dec(o):
    o = float(o)
    return 1 + (o / 100 if o > 0 else 100 / -o)


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


GAMES = {}
for f in glob.glob(D + "games/*/*.csv"):
    with open(f) as fh:
        for r in csv.DictReader(fh):
            GAMES[r["id"]] = r


def close_p(gid, side, market, line):
    """the close's no-vig chance of our bet at our number (a spread point = 3 points of cover chance, a total point
    2.5 - the audit's rough yardstick); None = no close on file"""
    g = GAMES.get(gid)
    if not g:
        return None
    if market == "ml":
        a, b = num(g["ml_home"]), num(g["ml_away"])
        if not a or not b:
            return None
        mine, opp = (a, b) if side == "home" else (b, a)
        return (1 / dec(mine)) / (1 / dec(mine) + 1 / dec(opp))
    if market == "spread":
        sh = num(g["spread_home"])
        if sh is None or line is None:
            return None
        return min(0.95, max(0.05, 0.5 + 0.03 * (float(line) - (sh if side == "home" else -sh))))
    if market == "total":
        t = num(g["total"])
        if t is None or line is None:
            return None
        return min(0.95, max(0.05, 0.5 + 0.025 * ((t - float(line)) if side == "over" else (float(line) - t))))
    return None


P = json.load(open(D + "picks.json"))
E = sports_early.load().get("picks") or []
led = sports.units_ledger(P, E)
ebykey = {}
for e in E:
    if e.get("result") in ("won", "lost", "push") and e.get("odds") and e.get("start"):
        day = datetime.strptime(e["start"][:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc).astimezone(sports.PT).strftime("%Y-%m-%d")
        ebykey[(day, e["team"], e["odds"])] = e


def board_kind(p, l):
    lg = l.get("league")
    if p.get("max_play"):
        return "💎 hockey max play"
    if p.get("gap") is not None:
        return "🔍 gap play - college football" if lg == "ncaaf" else "🔍 gap play - college hoops"
    if p.get("ncaab_play"):
        return "college hoops dog slot" if (p["ncaab_play"] or {}).get("slot") == "dog" else "college hoops favorite slot"
    if p.get("stack_play"):
        return "college hoops spread stack"
    if p.get("floor"):
        return "NBA floor" if (p["floor"] or {}).get("nba") else "daily floor"
    if p.get("nba_fav"):
        return "NBA favorite play"
    if p.get("dog_play"):
        return "runner-up dog - " + str(lg)
    if p.get("kind") == "dog":
        return "Dog of the Day - " + str(lg)
    if p.get("kind") in ("lock", "solo"):
        return "Lock - " + str(lg)
    if p.get("kind") == "pick":
        return "old September picks"
    return "value play - " + ("favorite" if float(l.get("odds") or 0) < 0 else "dog") + " - " + str(lg)


def status_1u(kind, r):
    """where a play that posted at 1u-1.5u would stand today"""
    d, o = r["date"], r["odds"]
    if kind == "🔍 gap play - college football":
        return "PAUSED", "paused 11/13"
    if kind.startswith("EARLY: blowout") or kind.startswith("EARLY: engine") or kind.startswith("EARLY: hammered"):
        return "PAUSED", "the spot is paused"
    if kind.startswith("EARLY: bye"):
        return "RE-SIZED", "½u from 11/17"
    if kind.startswith("EARLY: nba_open"):
        return "RE-SIZED", "½u from 11/3"
    if kind.startswith("EARLY: exam") or kind.startswith("EARLY: None") or kind.startswith("EARLY: best"):
        return "RE-SIZED", "½u flat from 11/16"
    if kind.startswith("EARLY: alt_over"):
        return "STILL 1u", "the altitude over"
    if kind.startswith("EARLY:"):
        return "RE-SIZED", "the other early spots are ½u"
    if kind.startswith("Dog of the Day - nhl") or kind.startswith("Dog of the Day - nfl"):
        return "RE-SIZED", "2u at +100..+150, ½u past it (10/31)"
    if kind.startswith("Dog of the Day - ncaaf"):
        return ("STILL 1u", "the long college football Dog") if o > 150 else ("RE-SIZED", "2u at +100..+150")
    if kind.startswith("Dog of the Day - nba"):
        return "STILL 1u", "the NBA Dog (1u with the own read over)"
    if kind.startswith("Lock - nfl"):
        return "RE-SIZED", "½u from 11/17"
    if kind.startswith("Lock"):
        return "STILL 1u", "the Lock (college football / the big-gap Lock)"
    if kind.startswith("value play") or kind in ("daily floor", "NBA floor"):
        return "RE-SIZED", "½u (it was the ⭐'s lift to 1u - off 11/24 - or an October size)"
    if kind == "old September picks":
        return "RE-SIZED", "September's sizes"
    if kind.startswith("runner-up dog"):
        return "RE-SIZED", "2u short hockey / ½u (11/17)"
    return "STILL 1u", kind


ROWS = []
for p, u, net, _usd in led["rows"]:
    if u <= 0 or net == 0:
        continue
    l = p["legs"][0]
    if p.get("kind") == "early":
        e = ebykey.get((p["date"], l["team"], l["odds"])) or {}
        kind = "EARLY: " + str(e.get("spot") or "exam scan")
        row = dict(date=p["date"], kind=kind, lg=e.get("league"), odds=float(l["odds"]), early=True, best=False,
                   c=close_p(e.get("game_id"), e.get("side"), e.get("market") or "ml", e.get("line")), team=l["team"])
    else:
        row = dict(date=p["date"], kind=board_kind(p, l), lg=l.get("league"), odds=float(l["odds"]), early=False, best=bool(p.get("best")),
                   c=close_p(l.get("game_id"), l.get("side"), l.get("market") or "ml", l.get("line")), team=l["team"])
    row.update(u=u, net=net, won=net > 0)
    ROWS.append(row)


def tier(u):
    return "½u" if u < 0.75 else "1u-1.5u" if u < 1.75 else "2u+"


def show(nm, rs, pad=52):
    if not rs:
        return
    n = len(rs)
    w = sum(r["won"] for r in rs)
    net, risk = sum(r["net"] for r in rs), sum(r["u"] for r in rs)
    fl = sum((dec(r["odds"]) - 1) if r["won"] else -1 for r in rs) / n
    be = sum(1 / dec(r["odds"]) for r in rs)
    cr = [r for r in rs if r["c"] is not None]
    ce = sum(r["c"] for r in cr)
    var = sum(r["c"] * (1 - r["c"]) for r in cr)
    z = (sum(r["won"] for r in cr) - ce) / math.sqrt(var) if var else 0.0
    print(f"  {nm:{pad}s} {w:3d}-{n - w:<3d} {net:+6.1f}u on {risk:5.1f}u ({100 * net / risk:+6.1f}%) | flat {100 * fl:+6.1f}% | break-even wins {be:5.1f} | the close expects {ce:5.1f} of {len(cr)} (z {z:+.2f})")


for title, rs in (("EVERY GRADED UNIT PLAY ON FILE (board + early box)", ROWS), ("SINCE 10/25", [r for r in ROWS if r["date"] >= "2026-10-25"]),
                  ("SINCE 11/17 (the max-profit sizes)", [r for r in ROWS if r["date"] >= "2026-11-17"]), ("THE WEEK 12/14 -> 12/20", [r for r in ROWS if "2026-12-14" <= r["date"] <= "2026-12-20"])):
    print(f"\n==== {title}: {len(rs)}")
    show("all", rs)
    show("  the board", [r for r in rs if not r["early"]])
    show("  the early box", [r for r in rs if r["early"]])
    for t in ("½u", "1u-1.5u", "2u+"):
        show(f"  {t}", [r for r in rs if tier(r["u"]) == t])
        show(f"     {t} - the board", [r for r in rs if tier(r["u"]) == t and not r["early"]])
        show(f"     {t} - the early box", [r for r in rs if tier(r["u"]) == t and r["early"]])

one = [r for r in ROWS if tier(r["u"]) == "1u-1.5u"]
print(f"\n==== THE 1u TIER, EVERY PLAY ON FILE ({len(one)}): where would each stand TODAY?")
grp = defaultdict(list)
why = defaultdict(lambda: defaultdict(list))
for r in one:
    st, note = status_1u(r["kind"], r)
    grp[st].append(r)
    why[st][f"{r['kind']} ({note})"].append(r)
for st in ("PAUSED", "RE-SIZED", "STILL 1u"):
    show(st, grp[st])
    for kk, v in sorted(why[st].items(), key=lambda kv: -len(kv[1])):
        show("     " + kk[:78], v, pad=84)
print("\n   the same, since 10/25:")
for st in ("PAUSED", "RE-SIZED", "STILL 1u"):
    show(st, [r for r in grp[st] if r["date"] >= "2026-10-25"])
print("   ... and the 'STILL 1u' group without the altitude over:")
show("STILL 1u, the board's 1u kinds", [r for r in grp["STILL 1u"] if not r["kind"].startswith("EARLY")])
show("STILL 1u, the board's 1u kinds since 10/25", [r for r in grp["STILL 1u"] if not r["kind"].startswith("EARLY") and r["date"] >= "2026-10-25"])

two = [r for r in ROWS if tier(r["u"]) == "2u+"]
print(f"\n==== THE 2u+ TIER, EVERY PLAY ON FILE ({len(two)}) by kind")
by = defaultdict(list)
for r in two:
    by[r["kind"]].append(r)
for kk, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
    show("  " + kk, v)
show("the 2u+ tier since 10/25", [r for r in two if r["date"] >= "2026-10-25"])
show("the 2u+ tier without its 5 biggest wins", sorted(two, key=lambda r: -r["net"])[5:])

print("\n==== BY KIND SINCE 10/25 (board + early), 5+ graded")
by = defaultdict(list)
for r in ROWS:
    if r["date"] >= "2026-10-25":
        by[r["kind"]].append(r)
for kk, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
    if len(v) >= 5:
        show("  " + kk, v)
