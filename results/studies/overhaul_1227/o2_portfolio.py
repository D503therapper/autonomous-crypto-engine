"""12/27 - THE PROFIT OVERHAUL, step 2: THE PORTFOLIO. The same live bets since 10/25 (o1's loader), split into the
board the overhaul keeps (THE CORE) and what it turns off, with what the prices expected, the close, the worst
stretch and the plays a day - today's engine against the new one ON THE SAME BETS. In sample by construction (the
cut was chosen after seeing these bets); the README says what stands behind each cut besides this table.
Read only.   python results/studies/overhaul_1227/o2_portfolio.py > results/studies/overhaul_1227/o2_portfolio.out"""
import os
import sys
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "audit_1222", "A_record"))
import arec as lib  # noqa: E402

rows = sorted([r for r in lib.load() if r["date"] >= lib.FROM], key=lambda r: (r["date"], r["posted"] or ""))
PAUSED = ("🔍 gap play", "early: exam scan", "early: hammered", "early: blowout", "forced")     # already off before 12/27


def off_1228(r):
    """what THE CORE BOARD turns off from the 12/28 games. '' = it stays."""
    if r["market"] in ("ml", "spread") and r["lg"] in ("nfl", "ncaaf"):
        return "football side (moneyline / spread, board + early box)"
    if r["src"] == "board" and r["market"] == "ml":
        if r["lg"] == "nba" and r["odds"] >= 100:
            return "NBA moneyline dog"
        if r["floor"] and (r["floor"] or {}).get("fallback"):
            return "the floor's fallback"
    if r["src"] == "early" and r["kind"] in ("early: nba_open",) and r["odds"] >= 100:
        return "NBA moneyline dog"
    return ""


def already(r):
    return any(r["kind"].startswith(k) for k in PAUSED)


def stretch(rs):
    run = peak = worst = 0.0
    for r in rs:
        run += r["pnl"]
        peak = max(peak, run)
        worst = min(worst, run - peak)
    return worst


def line(name, rs):
    if not rs:
        return f"  {name}: none"
    days = len({r["date"] for r in rs})
    span = len({r["date"] for r in rows})
    return lib.fmt(name, rs, 46) + f" | worst stretch {stretch(rs):+.1f}u | {len(rs) / span:.1f} plays a day, a play on {days} of {span} days"


print("===== TODAY'S ENGINE vs THE CORE, the same live bets since 10/25 =====")
print(line("everything that posted", rows))
live = [r for r in rows if not already(r)]
print(line("today's engine (the paused kinds out)", live))
core = [r for r in live if not off_1228(r)]
cut = [r for r in live if off_1228(r)]
print(line("THE CORE (what posts from 12/28)", core))
print(line("what the overhaul turns off", cut))
by = defaultdict(list)
for r in cut:
    by[off_1228(r)].append(r)
for k, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
    print(line("   " + k, v))
print(line("already paused before 12/27", [r for r in rows if already(r)]))
print()
print("-- THE CORE by sport")
by = defaultdict(list)
for r in core:
    by[{"nhl": "hockey", "nba": "NBA", "ncaab": "college hoops", "nfl": "NFL", "ncaaf": "college football"}[r["lg"]]].append(r)
for k, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
    print(line(k, v))
print("-- THE CORE by kind")
by = defaultdict(list)
for r in core:
    by[r["kind"]].append(r)
for k, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
    print(line(k, v))
print("-- THE CORE by month / by size")
for k in ("2026-10", "2026-11", "2026-12"):
    print(line(k, [r for r in core if r["date"][:7] == k]))
for k in ("½u", "1u", "2u"):
    print(line(k, [r for r in core if lib.tier(r["u"]) == k]))
print()
print("-- what is off, the kinds inside it")
by = defaultdict(list)
for r in cut:
    by[r["kind"] + " / " + r["lg"]].append(r)
for k, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
    print(line(k, v))
print()
print("-- the stack play by its size, and the reasons that leaned on the other side's injuries")
st = [r for r in rows if r["kind"] == "college hoops spread stack"]
for k in ("½u", "1u"):
    print(line("stack " + k, [r for r in st if lib.tier(r["u"]) == k]))
inj = [r for r in rows if r["src"] == "board" and any("opponent missing key" in str(x) or "banged-up" in str(x) or "offensive line is short" in str(x) for x in r["reasons"])]
print(line("a named reason was the other side's injuries", inj))
print(line("   ... hockey", [r for r in inj if r["lg"] == "nhl"]))
print(line("   ... not hockey", [r for r in inj if r["lg"] != "nhl"]))
print(line("   ... NFL", [r for r in inj if r["lg"] == "nfl"]))
print()
print("-- the own read against the price (board moneylines): edge_own on the leg")
ml = [r for r in rows if r["src"] == "board" and r["market"] == "ml" and r["edge_own"] is not None]
for name, f in (("own read under the price", lambda e: e < 0), ("0-3c over", lambda e: 0 <= e < .03), ("3-6c over", lambda e: .03 <= e < .06), ("6c+ over", lambda e: e >= .06)):
    print(line(name, [r for r in ml if f(r["edge_own"])]))
    print(line("    hockey", [r for r in ml if f(r["edge_own"]) and r["lg"] == "nhl"]))
    print(line("    the rest", [r for r in ml if f(r["edge_own"]) and r["lg"] != "nhl"]))
print()
print("-- football moneylines, both leagues, every kind (the paused ones in)")
fb = [r for r in rows if r["lg"] in ("nfl", "ncaaf") and r["market"] == "ml"]
print(line("football moneylines", fb))
print(line("   dogs", [r for r in fb if r["odds"] >= 100]))
print(line("   favorites", [r for r in fb if r["odds"] < 100]))
print(line("football + NBA moneyline dogs", [r for r in rows if r["market"] == "ml" and r["odds"] >= 100 and r["lg"] in ("nfl", "ncaaf", "nba")]))
