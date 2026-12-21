"""12/21 - THE WEEKLY SIZING + EDGES REVIEW - S8: THE ⭐'s 2u ON A DOG OF THE DAY WHOSE OWN SIZE IS ½u (question 4 -
today's Knicks +105: the thin NBA Dog became the Dog of the Day and the ⭐ made it 2u, with Brunson out).
star_1201 settled WHICH kinds earn the ⭐'s 2u (a Lock / a Dog of the Day at +150 or shorter) on the 11/30 rows; its
raise was 14 NBA Dogs (10-4) and 7 college football Locks. NOT re-studied. What is read here, and is NEW:
  a  the raise on TODAY's sizes (the 12/18 hoops sizes in), split by the play's OWN size (½u -> 2u against 1u -> 2u)
  b  the ½u Dog of the Day the raise can land on, by league and by WHY it is ½u (the NBA thin Dog - the own read under
     the price; a Dog past +150 never gets it)
  c  THE KIND on a wider sample than the 14: every NBA dog +100..+150 at the Dog's gate (score 4+) on the R3 rows + the
     12/17 chunk (2023-10 -> 12/15/2026), posted as the Dog or not - by the own read over / under the price (thin)
  d  the same for hockey's FALLBACK dog (question 2's kind): would the ⭐'s 2u be earned on it if its own size were ½u?
  e  live: every ⭐ raise and every NBA Dog of the Day on file
python results/studies/weekly_1221/s8_star_thin.py > results/studies/weekly_1221/s8_star_thin.out"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "dogs_1217"))
import tlib as T  # noqa: E402
import xlib as X  # noqa: E402

print("==== a. THE ⭐'s RAISE ON TODAY'S SIZES (the 11/30 rows; train + held), by the play's own size")
T.line("every raised ⭐ (flat)", T.RAISED)
for nm, f in (("own size ½u -> 2u", lambda r: r["u0"] < 0.75), ("own size 1u -> 2u", lambda r: r["u0"] >= 0.75)):
    rs = [r for r in T.RAISED if f(r)]
    T.line(nm, rs)
    pl = T.placebo(rs, [r for r in T.P if r["u0"] < 2])
    add = sum((r["u"] - r["u0"]) * T.flat(r) for r in rs if T.half(r["date"]) != "live")
    risk = sum((r["u"] - r["u0"]) for r in rs if T.half(r["date"]) != "live")
    print(f"      the added units {add:+.1f}u on {risk:.1f}u | a random same-size draw of the board's plays under 2u as good: {pl} of 2,000")
    for kk in sorted({T.k(r) for r in rs}):
        T.line("   " + kk, [r for r in rs if T.k(r) == kk])
print("\n==== b. EVERY ½u DOG OF THE DAY AT +150 OR SHORTER ON THE BOARD (the ⭐ on it or not)")
half_dogs = [r for r in T.P if r["kind"] == "dog" and r["u0"] < 0.75 and r["odds"] <= 150]
T.line("every ½u Dog of the Day, +150 or shorter", half_dogs)
for lg in sorted({r["league"] for r in half_dogs}):
    T.line("   " + lg, [r for r in half_dogs if r["league"] == lg])
T.line("the same, the ⭐ on it (raised)", [r for r in half_dogs if r["star"]])
T.line("the same, no ⭐", [r for r in half_dogs if not r["star"]])
print("  the board's money: the ⭐'s raise never on a ½u Dog  vs  today")
base = T.board(lambda r: r["u"])
print(T.brow("today's sizes", base))
print(T.brow("the ⭐'s 2u never on a Dog whose own size is ½u", T.board(lambda r: r["u0"] if (r["star"] and r["kind"] == "dog" and r["u0"] < 0.75) else r["u"]), base))
print(T.brow("the ⭐ on a ½u Dog at 1u, not 2u", T.board(lambda r: 1.0 if (r["star"] and r["kind"] == "dog" and r["u0"] < 0.75) else r["u"]), base))

R = X.load()
print("\n==== c. THE KIND, WIDER: every NBA dog +100..+150 at the Dog's gate (dog_gate) on the R3 rows + the 12/17 chunk")
nba = [r for r in R if r["league"] == "nba" and r["market"] == "ml" and 100 <= r["odds"] <= 150]
gate = [r for r in nba if r.get("dog_gate")]
X.cell("every NBA dog +100..+150", nba)
X.cell("at the gate (score 4+)", gate)
print(f"      a price-matched random draw of NBA dogs as good: {X.placebo(gate, nba)} of 2,000")
thin = lambda r: not r.get("own_beats")   # noqa: E731
X.cell("  gate, the own read OVER the price (1u by its own size)", [r for r in gate if not thin(r)])
X.cell("  gate, the own read UNDER the price (thin - ½u)", [r for r in gate if thin(r)])
print(f"      thin, a price-matched random draw of NBA dogs as good: {X.placebo([r for r in gate if thin(r)], nba)} of 2,000")
X.cell("  gate, posted as the Dog of the Day", [r for r in gate if r.get("kind") == "dog"])
X.cell("  gate, thin, posted as the Dog of the Day", [r for r in gate if r.get("kind") == "dog" and thin(r)])
X.cell("  gate, not the Dog that day", [r for r in gate if r.get("kind") != "dog"])
for lo, hi in ((4, 5), (5, 6), (6, 8), (8, 99)):
    X.cell(f"  gate, score {lo}..{hi}", [r for r in gate if lo <= (r.get('dog_score') or -99) < hi])
X.cell("  gate, the favorite on its second night (rested_vs_b2b)", [r for r in gate if r["x"].get("rested_vs_b2b")])
X.cell("  gate, not that spot", [r for r in gate if not r["x"].get("rested_vs_b2b")])

print("\n==== d. HOCKEY'S FALLBACK DOG (question 2's kind): +100..+150, under the gate, score 3..6, own read 2+ over the market")
nhl = [r for r in R if r["league"] == "nhl" and r["market"] == "ml" and 100 <= r["odds"] <= 150]
pool = [r for r in nhl if not r.get("dog_gate") and 3 <= (r.get("dog_score") or -99) < 6 and r.get("raw_own") is not None and r["raw_own"] - r["nv"] >= 0.02]
X.cell("the fallback's pool", pool)
X.cell("the gated Dog / runner-up (score 6+), posted", [r for r in nhl if r.get("dog_gate") and r.get("kind") in ("dog", "dogplay")])

print("\n==== e. LIVE")
for p in json.load(open(os.path.join(REPO, "data", "sports", "picks.json"))):
    l = (p.get("legs") or [{}])[0]
    if not p.get("units"):
        continue
    isdog = p.get("kind") == "dog" or p.get("tier") == "dog"
    if p.get("best_2u") or (l.get("league") == "nba" and isdog):
        print(f"  {p['date']} {str(l.get('team'))[:18]:18s} {l.get('odds'):+5d} {p['units']:g}u {p.get('status'):7s} kind {p.get('kind')}/{p.get('tier')} best={bool(p.get('best'))} best_2u={bool(p.get('best_2u'))} "
              f"own size {p.get('units_own') or p.get('units_pre_best') or '?'} thin={l.get('thin')}")
