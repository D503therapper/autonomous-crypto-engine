"""12/17 - THE 2u DOGS - PART B: THE 20 STUDIES ON THE UNDERDOG READS (xlib's rig: R3 on today's code 2023-10 -> 11/29 +
the NEW rows 11/30 -> 12/16). Each line: record, flat ROI at the close, (points of win chance over the no-vig close),
wins against the close's count, z; TRAIN (to 6/30/25) | HELD (7/1/25 -> 10/12/26) | NOW (this season - nothing was fit
on it) | seasons up | a point worse than the close.  pl = a PRICE-MATCHED placebo, of 2,000 (how many random draws of
the same count from each price band of the named pool did as well / as badly).
Usage: python results/studies/dogs_1217/s_studies.py > results/studies/dogs_1217/s_studies.out"""
import os
import statistics
import sys
from collections import defaultdict
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xlib as X  # noqa: E402

R = X.load()
cell, season = X.cell, X.season
print(f"rows: {len(R)} sides ({sum(1 for r in R if r.get('new'))} new, 11/30 -> 12/16); "
      f"NOW = {min(r['date'] for r in R if r['h'] == 'now')} -> {max(r['date'] for r in R)}")
DOG = [r for r in R if 100 <= r["odds"] <= 350]
CB = [r for r in DOG if r["league"] == "ncaab" and r.get("dog_read") is not None and (r.get("read_parts") or {}).get("games_ok")]
NH = [r for r in DOG if r["league"] == "nhl"]
NB = [r for r in DOG if r["league"] == "nba"]
FB = [r for r in DOG if r["league"] in ("nfl", "ncaaf")]
SLOT = X.slot(R)                       # the hoops slot as live (road dog at 3 ½u / read 4 1u / 5+ 2u)
SLOT4 = [r for r in SLOT if r["dog_read"] >= 4]
HDOG = [r for r in NH if r["kind"] in ("dog", "dogplay")]          # the hockey Dog of the Day + the runner-up
H2U = [r for r in HDOG if r["odds"] <= 150]                        # ... the ones that carry 2u today


def pl(rs, pool, lo=False):
    v = X.placebo(rs, pool, lo=lo)
    return "pl -" if v is None else f"pl {v} of 2,000 {'as bad' if lo else 'as good'}"


def hdr(n, t):
    print(f"\n{'=' * 150}\nSTUDY {n}. {t}")


def openfav(r):
    try:
        return float(r["ml_home_open"] if r["side"] == "home" else r["ml_away_open"]) < 100
    except (TypeError, ValueError):
        return None


# ----------------------------------------------------------------------------------------------------- COLLEGE HOOPS
hdr(1, "THE HOOPS SLOT, BUILT AS LIVE: does the read that earns 2u (5+) win MORE than the 1u band (4)? [the 11/17 size, re-read on today's code + this season - NEW rows]")
cell("the slot, every play", SLOT)
cell("  the road dog at a read of 3 (½u)", [r for r in SLOT if r["dog_read"] < 4])
a4 = cell("  read 4 (1u)", [r for r in SLOT if 4 <= r["dog_read"] < 5])
a5 = cell("  read 5+ (2u)", [r for r in SLOT if r["dog_read"] >= 5])
cell("     read 5", [r for r in SLOT if 5 <= r["dog_read"] < 6])
cell("     read 6", [r for r in SLOT if 6 <= r["dog_read"] < 7])
cell("     read 7+", [r for r in SLOT if r["dog_read"] >= 7])
print("  by season, read 4 | read 5+:")
for sn in sorted({season(r["date"]) for r in SLOT4}):
    a, b = X.st([r for r in SLOT4 if season(r["date"]) == sn and r["dog_read"] < 5]), X.st([r for r in SLOT4 if season(r["date"]) == sn and r["dog_read"] >= 5])
    print(f"    {sn}   read 4 {X.s(a)}   |   read 5+ {X.s(b)}")
print("  read 5+ against the slot's read-4 plays:", pl([r for r in SLOT if r["dog_read"] >= 5], [r for r in SLOT if 4 <= r["dog_read"] < 5]))
print("  read 5+ against every hoops dog (both 4+ games):", pl([r for r in SLOT if r["dog_read"] >= 5], CB))
print("  read 4 against every hoops dog:", pl([r for r in SLOT if 4 <= r["dog_read"] < 5], CB))
for nm, f in (("today: ½u / 1u / 2u at 5+", lambda r: r["su"]), ("2u at 6+ (the 11/4 ladder)", lambda r: 0.5 if r["dog_read"] < 4 else 2.0 if r["dog_read"] >= 6 else 1.0),
              ("1u flat at 4+ (no 2u)", lambda r: 0.5 if r["dog_read"] < 4 else 1.0), ("2u flat at 4+", lambda r: 0.5 if r["dog_read"] < 4 else 2.0)):
    tot = defaultdict(lambda: [0.0, 0.0])
    for r in SLOT:
        tot[r["h"]][0] += f(r) * X.flat(r)
        tot[r["h"]][1] += f(r)
        tot["all"][0] += f(r) * X.flat(r)
        tot["all"][1] += f(r)
    print(f"    {nm:30s} " + " | ".join(f"{k} {tot[k][0]:+6.1f}u on {tot[k][1]:5.1f}u ({100 * tot[k][0] / max(tot[k][1], 1e-9):+5.1f}%)" for k in ("all", "train", "held", "now"))
          + f" | worst stretch {X.worst([(r, f(r)) for r in SLOT]):+5.1f}u")

hdr(2, "CALIBRATION OF THE HOOPS DOG READ: a read of N says N points over the close - what did each band deliver? (every dog, both teams 4+ games)")
for nm, lo, hi in (("read -6 or worse", -99, -5.5), ("read -5..-3", -5.5, -2.5), ("read -2..-1", -2.5, -0.5), ("read 0..1", -0.5, 1.5), ("read 2", 1.5, 2.5), ("read 3", 2.5, 3.5),
                   ("read 4", 3.5, 4.5), ("read 5", 4.5, 5.5), ("read 6", 5.5, 6.5), ("read 7+", 6.5, 99)):
    rs = [r for r in CB if lo <= r["dog_read"] < hi]
    cell(f"{nm} (says {statistics.mean(r['dog_read'] for r in rs):+.1f})" if rs else nm, rs)
cell("read 5+ together", [r for r in CB if r["dog_read"] >= 5])

hdr(3, "WHAT THE READ IS MADE OF AT 4+: the study weights / the efficiency ratings / the knowledge facts - which part carries, which is over-weighted")
G4 = [r for r in CB if r["dog_read"] >= 4]
G3 = [r for r in CB if r["dog_read"] >= 3]
cell("every dog at a read of 4+", G4)
for nm, f in (("ratings +4 (the 15-point efficiency gap)", lambda r: r["read_parts"]["ratings"] == 4), ("ratings +2 (backed, under 15)", lambda r: r["read_parts"]["ratings"] == 2),
              ("ratings 0 or against", lambda r: r["read_parts"]["ratings"] <= 0), ("study weights 3+", lambda r: r["read_parts"]["weights"] >= 3),
              ("study weights 2", lambda r: 2 <= r["read_parts"]["weights"] < 3), ("study weights under 2 (the ratings / facts carry it)", lambda r: r["read_parts"]["weights"] < 2),
              ("a knowledge fact for it (+1 / +2)", lambda r: r["read_parts"]["knowledge"] >= 1), ("no knowledge fact", lambda r: r["read_parts"]["knowledge"] == 0)):
    rs = [r for r in G4 if f(r)]
    cell("  " + nm, rs, w=54)
W2 = [r for r in G4 if r["read_parts"]["weights"] < 2]
print("  study weights under 2 against the other read-4+ dogs:", pl(W2, [r for r in G4 if r["read_parts"]["weights"] >= 2], lo=True), "| against every hoops dog:", pl(W2, CB, lo=True))
print("  ... the same cut one step down (read 3+):")
cell("  read 3+, study weights 2+", [r for r in G3 if r["read_parts"]["weights"] >= 2], w=54)
cell("  read 3+, study weights under 2", [r for r in G3 if r["read_parts"]["weights"] < 2], w=54)
cell("  read 3+, study weights 0 or less", [r for r in G3 if r["read_parts"]["weights"] <= 0], w=54)
print("  ... and the efficiency gap by itself, every dog (the read gives +2 for backed, +2 more at 15 points):")
for lo, hi in ((-1, 0.05), (0.05, 0.10), (0.10, 0.15), (0.15, 0.20), (0.20, 1)):
    cell(f"  efficiency read {lo:+.2f}..{hi:+.2f} over the close", [r for r in CB if r["x"].get("eff_p") is not None and lo <= r["x"]["eff_p"] - r["nv"] < hi], w=54)

hdr(4, "THE 2u BAND BY PRICE: hockey's 2u stops at +150 - should the hoops slot's? (read 4 and read 5+ dogs)")
for lo, hi in ((100, 150), (151, 350)):
    cell(f"read 4   +{lo}..+{hi}", [r for r in G4 if r["dog_read"] < 5 and lo <= r["odds"] <= hi])
    cell(f"read 5+  +{lo}..+{hi}", [r for r in G4 if r["dog_read"] >= 5 and lo <= r["odds"] <= hi])
cell("read 3+  +100..+150", [r for r in G3 if r["odds"] <= 150])
cell("read 3+  +151..+350", [r for r in G3 if r["odds"] > 150])

hdr(5, "THE 2u BAND BY FLOOR: home / true road / neutral site (the home -1 is already in the read)")
for nm, f in (("home", lambda r: r["home"] and not r["neutral"]), ("true road", lambda r: not r["home"] and not r["neutral"]), ("neutral site", lambda r: r["neutral"])):
    cell(f"read 3-4  {nm}", [r for r in G3 if r["dog_read"] < 5 and f(r)])
    cell(f"read 5+   {nm}", [r for r in G4 if r["dog_read"] >= 5 and f(r)])

hdr(6, "THIN DATA: is a read of 5+ built on 4-7 games honest? (the fewer games of the two teams)")
for lo, hi in ((4, 7), (8, 11), (12, 99)):
    f = lambda r: lo <= min(r["games_in"] or 0, r["opp_games_in"] or 0) <= hi      # noqa: E731
    cell(f"read 3-4  games {lo}-{hi}", [r for r in G3 if r["dog_read"] < 5 and f(r)])
    cell(f"read 5+   games {lo}-{hi}", [r for r in G4 if r["dog_read"] >= 5 and f(r)])
for nm, mo in (("November", ("11",)), ("December", ("12",)), ("January-March", ("01", "02", "03"))):
    cell(f"read 3-4  {nm}", [r for r in G3 if r["dog_read"] < 5 and r["date"][5:7] in mo])
    cell(f"read 5+   {nm}", [r for r in G4 if r["dog_read"] >= 5 and r["date"][5:7] in mo])

hdr(7, "THE DOG THAT OPENED AS THE FAVORITE (the line flipped on it - Pacific 12/15): hoops / hockey / NBA, every dog and the board's")
for lg, pool in (("ncaab", [r for r in DOG if r["league"] == "ncaab"]), ("nhl", NH), ("nba", NB)):
    fl = [r for r in pool if openfav(r)]
    cell(f"{lg}: a dog at the close, the favorite at the open", fl, w=58)
    cell(f"{lg}:   ... not at a neutral site", [r for r in fl if not r.get("neutral")], w=58)
    cell(f"{lg}: a dog at both", [r for r in pool if openfav(r) is False], w=58)
    cell(f"{lg}: POSTED, the favorite at the open", [r for r in fl if r["kind"]], w=58)
    cell(f"{lg}: POSTED, a dog at both", [r for r in pool if openfav(r) is False and r["kind"]], w=58)
    print(f"  {lg} flipped (no neutral) against every {lg} dog:", pl([r for r in fl if not r.get("neutral")], pool))
cell("hoops read 3+: the favorite at the open", [r for r in G3 if openfav(r)], w=58)
cell("hoops read 3+: a dog at both", [r for r in G3 if openfav(r) is False], w=58)

hdr(8, "THE MOVE FROM THE OPEN ON THE DOGS THE READ LIKES (+ = the money LEFT the dog): do the dogs the market fades lose?")
for lo, hi, nm in ((-1, -0.02, "the money came 2+ points TO it"), (-0.02, 0.02, "flat"), (0.02, 1, "the money LEFT it 2+ points")):
    cell(f"hoops read 3+: {nm}", [r for r in G3 if lo <= (r["drift"] or 0) < hi], w=58)
    cell(f"hoops read 5+: {nm}", [r for r in G4 if r["dog_read"] >= 5 and lo <= (r["drift"] or 0) < hi], w=58)
    cell(f"the hockey 2u Dogs: {nm}", [r for r in H2U if lo <= (r["drift"] or 0) < hi], w=58)

# ----------------------------------------------------------------------------------------------------------- HOCKEY
hdr(9, "CALIBRATION OF THE HOCKEY DOG SCORE: the score says N points over the close - what did each band deliver? (every hockey dog +100..+150, then the board's)")
for nm, lo, hi in (("score under -3", -99, -3), ("score -3..0", -3, 0), ("score 0..3", 0, 3), ("score 3..6", 3, 6), ("score 6..7 (the gate)", 6, 7), ("score 7..8", 7, 8), ("score 8+ (the 💎's band)", 8, 99)):
    rs = [r for r in NH if r["odds"] <= 150 and lo <= r["dog_score"] < hi]
    cell(f"{nm} (says {statistics.mean(r['dog_score'] for r in rs):+.1f})" if rs else nm, rs, w=52)
cell("POSTED at 2u (the Dog + the runner-up, +100..+150)", H2U, w=52)
for nm, lo, hi in (("  score 6..7", 6, 7), ("  score 7..8", 7, 8), ("  score 8+", 8, 99)):
    cell(nm, [r for r in H2U if lo <= r["dog_score"] < hi], w=52)
cell("  the Dog of the Day", [r for r in H2U if r["kind"] == "dog"], w=52)
cell("  the runner-up", [r for r in H2U if r["kind"] == "dogplay"], w=52)
print("  the 2u hockey Dogs against every hockey dog:", pl(H2U, NH))

hdr(10, "STACKING: the study angles are capped at 6 - is a dog whose angles add to far MORE than the cap a better bet, or the same angle counted twice?")
for nm, lo, hi in (("the angles add to 6..8", 6, 8), ("8..10", 8, 10), ("10..12", 10, 12), ("12+", 12, 99)):
    cell(f"hockey 2u Dogs: {nm}", [r for r in H2U if lo <= r["parts"]["_uncapped"] - r["dog_base"] < hi], w=52)
np_ = lambda r: sum(1 for k, v in r["parts"].items() if k != "_uncapped" and isinstance(v, (int, float)) and v > 0)      # noqa: E731
nn_ = lambda r: sum(1 for k, v in r["parts"].items() if k != "_uncapped" and isinstance(v, (int, float)) and v < 0)      # noqa: E731
for n in (1, 2, 3, 4):
    cell(f"hockey 2u Dogs: {n}{'+' if n == 4 else ''} angles for it", [r for r in H2U if (np_(r) == n if n < 4 else np_(r) >= 4)], w=52)
cell("hockey 2u Dogs: an angle AGAINST it too", [r for r in H2U if nn_(r) >= 1], w=52)
cell("hockey 2u Dogs: nothing against it", [r for r in H2U if nn_(r) == 0], w=52)
for lg, pool in (("NBA", [r for r in NB if r["kind"]]), ("football", [r for r in FB if r["kind"]])):
    for n in (0, 1, 2, 3):
        cell(f"{lg} posted dogs: {n}{'+' if n == 3 else ''} angles for it", [r for r in pool if (np_(r) == n if n < 3 else np_(r) >= 3)], w=52)

hdr(11, "THE DOG (the day's best score) AGAINST THE RUNNER-UP (the second): both 2u - is the engine's own ORDER worth anything? What breaks the tie at the cap?")
by = defaultdict(list)
for r in NH:
    if r["dog_gate"] and r["dog_own_ok"]:
        by[r["date"]].append(r)
r1, r2, r3 = [], [], []
for d, v in by.items():
    v.sort(key=lambda r: -r["dog_score"])
    r1.append(v[0])
    r2 += v[1:2]
    r3 += v[2:]
cell("the day's best gated hockey dog", r1)
cell("the second", r2)
cell("the third on", r3)
cell("the best, a day with only one", [v[0] for v in by.values() if len(v) == 1])
cell("the best, a day with two or more", [v[0] for v in by.values() if len(v) > 1])
G = [r for v in by.values() for r in v]
print("  what orders them - the own-read term (the score past its capped study part):")
for nm, lo, hi in (("own-read term under 0.5", -9, 0.5), ("0.5..1.5", 0.5, 1.5), ("1.5..3", 1.5, 3), ("3+", 3, 99)):
    cell(f"gated hockey dogs, {nm}", [r for r in G if lo <= r["dog_base"] < hi])
print("  the second on against the best:", pl(r2 + r3, r1))

hdr(12, "THE FAVORITE'S BACK-TO-BACK BY THE CLOCK: the hockey dog's b2b spot when the favorite's first game was a DAY game (26+ hours before) - the 12/15 Flames spot")
B = [r for r in NH if r["x"].get("rested_vs_b2b") and r["x"].get("hrs_opp")]
cell("every rested hockey dog vs a b2b favorite", B)
cell("  the favorite played under 24.5 hours ago (night-night)", [r for r in B if r["x"]["hrs_opp"] < 24.5], w=58)
cell("  24.5 to 26", [r for r in B if 24.5 <= r["x"]["hrs_opp"] < 26], w=58)
cell("  26 to 29 (the first game was an afternoon game)", [r for r in B if r["x"]["hrs_opp"] >= 26], w=58)
cell("  POSTED, under 26 hours", [r for r in B if r["kind"] in ("dog", "dogplay") and r["x"]["hrs_opp"] < 26], w=58)
cell("  POSTED, 26 to 29", [r for r in B if r["kind"] in ("dog", "dogplay") and r["x"]["hrs_opp"] >= 26], w=58)
cell("hockey 2u Dogs WITH the b2b spot", [r for r in H2U if r["x"].get("rested_vs_b2b")], w=58)
cell("hockey 2u Dogs WITHOUT it", [r for r in H2U if not r["x"].get("rested_vs_b2b")], w=58)

hdr(13, "THE REPEAT DOG: the same team was our hockey Dog / runner-up inside the last 10 days (the Flyers five times in a month) - does the read keep paying on the same team?")
last = {}
rep, fresh, rep_w, rep_l = [], [], [], []
for r in sorted(HDOG, key=lambda r: r["date"]):
    p = last.get(r["team"])
    d = datetime.strptime(r["date"], "%Y-%m-%d")
    if p and d - p[0] <= timedelta(days=10):
        rep.append(r)
        (rep_w if p[1] else rep_l).append(r)
    else:
        fresh.append(r)
    last[r["team"]] = (d, r["won"])
cell("a repeat team (ours inside 10 days)", rep)
cell("  ... it WON for us last time", rep_w)
cell("  ... it LOST for us last time", rep_l)
cell("a fresh team", fresh)
print("  repeat against fresh:", pl(rep, fresh, lo=True))

hdr(14, "INSIDE THE 2u PRICE BAND: +100..+115 / +116..+130 / +131..+150 (a Lock is barred at -119..-101 - is the near pick'em Dog soft too?)")
for lo, hi in ((100, 115), (116, 130), (131, 150)):
    cell(f"hockey 2u Dogs +{lo}..+{hi}", [r for r in H2U if lo <= r["odds"] <= hi])
for lo, hi in ((151, 199), (200, 350)):
    cell(f"hockey Dog / runner-up +{lo}..+{hi} (½u)", [r for r in HDOG if lo <= r["odds"] <= hi])
cell("hockey 2u Dogs at home", [r for r in H2U if r["home"]])
cell("hockey 2u Dogs on the road", [r for r in H2U if not r["home"]])

hdr(15, "TIME OF SEASON: the hockey 2u Dogs by month (October reads stand on a handful of games)")
for nm, mo in (("October", ("10",)), ("November", ("11",)), ("December", ("12",)), ("January", ("01",)), ("February", ("02",)), ("March-April", ("03", "04")), ("May-June (playoffs)", ("05", "06"))):
    cell(nm, [r for r in H2U if r["date"][5:7] in mo])

hdr(16, "THE READ CELLS ON THE HOCKEY 2u DOG (the 12/14 review's watch, read again with the new rows): the weighed read and the own read against the price")
wo = lambda r: (r["p"] or 0) * r["dec"] > 1          # noqa: E731  the weighed read over the real price
oo = lambda r: (r["raw_own"] or 0) * r["dec"] > 1    # noqa: E731  the own read over the real price
for nm, f in (("both reads over the price", lambda r: wo(r) and oo(r)), ("weighed UNDER / own OVER (12/14's option)", lambda r: not wo(r) and oo(r)),
              ("weighed over / own under", lambda r: wo(r) and not oo(r)), ("neither over", lambda r: not wo(r) and not oo(r))):
    cell(nm, [r for r in H2U if f(r)])
    cell("   ... the Dog only", [r for r in H2U if f(r) and r["kind"] == "dog"])
WU = [r for r in H2U if not wo(r) and oo(r) and r["kind"] == "dog"]
print("  the Dog, weighed under / own over, against the other 2u hockey Dogs:", pl(WU, [r for r in H2U if r not in WU], lo=True))

hdr(17, "THE HOCKEY DOG UNDER THE GATE AS A ½u FLOOR PLAY: the short ones (+100..+150) against the long ones")
FL = [r for r in NH if r["kind"] == "floor"]
cell("every hockey floor dog", FL)
SF = [r for r in FL if r["odds"] <= 150]
cell("  +100..+150", SF)
cell("  +151..+350", [r for r in FL if r["odds"] > 150])
cell("  +100..+150, score under 3", [r for r in SF if r["dog_score"] < 3])
cell("  +100..+150, score 3 to 6", [r for r in SF if r["dog_score"] >= 3])
cell("every hockey dog +100..+150 at a score of 0..6, not posted", [r for r in NH if r["odds"] <= 150 and 0 <= r["dog_score"] < 6 and not r["kind"]], w=58)
print("  the short floor dog against every hockey dog at a score of 0..6:", pl(SF, [r for r in NH if 0 <= r["dog_score"] < 6], lo=True), "| against every hockey dog:", pl(SF, NH, lo=True))
print("  by season:", {sn: X.s(X.st([r for r in SF if season(r["date"]) == sn])).strip() for sn in sorted({season(r["date"]) for r in SF})})

# -------------------------------------------------------------------------------------------------- NBA / FOOTBALL
hdr(18, "CALIBRATION OF THE NBA DOG SCORE (the NBA Dog at 4+, the NBA floor at 0+): what each band delivered; the ⭐'s raise sits on the NBA Dog")
for nm, lo, hi in (("score under -3", -99, -3), ("score -3..0", -3, 0), ("score 0..2", 0, 2), ("score 2..4", 2, 4), ("score 4..6", 4, 6), ("score 6+", 6, 99)):
    rs = [r for r in NB if r["odds"] <= 199 and lo <= r["dog_score"] < hi]
    cell(f"every NBA dog +100..+199, {nm}", rs, w=52)
for k in ("dog", "nbafloor", "floor"):
    cell(f"POSTED: {k}", [r for r in NB if r["kind"] == k], w=52)
cell("POSTED NBA Dog at +150 or shorter (the ⭐'s 2u)", [r for r in NB if r["kind"] == "dog" and r["odds"] <= 150], w=52)

hdr(19, "FOOTBALL: the Dog of the Day at +100..+150 (2u) and past it - the score by band (the season is nearly done; small)")
for lg in ("nfl", "ncaaf"):
    d = [r for r in FB if r["league"] == lg]
    for nm, lo, hi in (("score under 0", -99, 0), ("score 0..4", 0, 4), ("score 4..8", 4, 8), ("score 8+", 8, 99)):
        cell(f"{lg}: every dog, {nm}", [r for r in d if lo <= r["dog_score"] < hi], w=52)
    cell(f"{lg}: POSTED Dog +100..+150 (2u)", [r for r in d if r["kind"] == "dog" and r["odds"] <= 150], w=52)
    cell(f"{lg}: POSTED Dog past +150", [r for r in d if r["kind"] == "dog" and r["odds"] > 150], w=52)
    cell(f"{lg}: POSTED floor", [r for r in d if r["kind"] == "floor"], w=52)

hdr(20, "THE WHOLE 2u TIER ON THE REPLAY, EACH KIND AGAINST THE 1u / ½u KIND BESIDE IT - with the new rows")
GAP = [r for r in R if r["kind"] == "gap" and r["league"] == "ncaab"]
kinds = (("hockey Dog of the Day +100..+150", [r for r in H2U if r["kind"] == "dog"], NH), ("hockey runner-up +100..+150", [r for r in H2U if r["kind"] == "dogplay"], NH),
         ("hoops slot, read 5+", [r for r in SLOT if r["dog_read"] >= 5], CB), ("hoops slot, read 4 (1u)", [r for r in SLOT if 4 <= r["dog_read"] < 5], CB),
         ("hoops slot, road dog read 3 (½u)", [r for r in SLOT if r["dog_read"] < 4], CB),
         ("🔍 hoops gap play, read 6+ (2u)", [r for r in GAP if (r.get("dog_read") or 0) >= 6], CB), ("🔍 hoops gap play, read under 6 (1u)", [r for r in GAP if (r.get("dog_read") or 0) < 6], CB),
         ("💎 hockey: Dog, b2b spot, score 8+", [r for r in NH if r["kind"] == "dog" and r["x"].get("rested_vs_b2b") and r["dog_score"] >= 8], NH),
         ("football Dog +100..+150", [r for r in FB if r["kind"] == "dog" and r["odds"] <= 150], FB), ("NBA Dog +100..+150", [r for r in NB if r["kind"] == "dog" and r["odds"] <= 150], NB),
         ("NBA floor (½u)", [r for r in NB if r["kind"] == "nbafloor"], NB), ("hockey floor (½u)", FL, NH))
for nm, rs, pool in kinds:
    cell(nm, rs, w=40)
    print(f"      {pl(rs, pool)} (price-matched, every dog of its sport)")
TWO = [r for nm, rs, _ in kinds if "(1u)" not in nm and "(½u)" not in nm for r in rs]
seen = set()
TWO = [r for r in TWO if not (id(r) in seen or seen.add(id(r)))]
cell("THE 2u TIER, ALL OF IT", TWO, w=40)
cell("  without college hoops", [r for r in TWO if r["league"] != "ncaab"], w=40)
cell("  college hoops", [r for r in TWO if r["league"] == "ncaab"], w=40)
