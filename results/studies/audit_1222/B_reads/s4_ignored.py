"""S4 - WHAT THE READ DOES NOT LOOK AT. First reads on the replay rows (the close), each fixed before the run:
 a. THE CLASS OF THE TEAM ACROSS: a dog +100..+350 facing a team with a top season record (65%+ / 75%+ won, 10+ games
    in - built from the rows themselves, only games before tonight), against the same dog facing an ordinary / a bad one.
    All dogs, then the board's own dog picks (dog / dogplay / floor / nbafloor / ncaabplay / gap).
 b. THE DOG'S OWN CLASS: the dog with a losing record (under 40%) and with a winning one (55%+).
 c. THE MISMATCH IN COLLEGE: the dog at a short price (+100..+150) whose raw rating sits 100+ Elo points under the favorite.
 d. THE CLOSE AGAINST US: board picks by where the price went from the open to the close (the row's drift: + = the money
    left our side). The replay bets the close, so this is 'the market disagreed with the pick by game time'."""
from collections import defaultdict
import alib as A

R = sorted(A.load(), key=lambda r: (r["date"], r["gid"]))
rec = defaultdict(lambda: [0, 0])
seen = set()
by_day = defaultdict(list)
for r in R:
    by_day[r["date"]].append(r)
for d in sorted(by_day):
    day = by_day[d]
    for r in day:                                       # stamp BEFORE tonight's results go in
        k = (r["league"], r["sea"], r["team"])
        ko = (r["league"], r["sea"], r["opp"])
        w, n = rec[k]
        ow, on = rec[ko]
        r["wp"], r["gp"] = (w / n if n else None), n
        r["owp"], r["ogp"] = (ow / on if on else None), on
    for r in day:
        if (r["gid"], r["side"]) in seen:
            continue
        seen.add((r["gid"], r["side"]))
        k = (r["league"], r["sea"], r["team"])
        rec[k][0] += r["y"]
        rec[k][1] += 1
cells = 0
DOGK = ("dog", "dogplay", "floor", "nbafloor", "ncaabplay", "gap")
print("== a / b. THE CLASS OF THE TEAM ACROSS AND OF THE DOG (10+ games in for the team read)")
for lg in ("nhl", "nba", "nfl", "ncaaf", "ncaab"):
    mg = 10 if lg in ("nhl", "nba", "ncaab") else 5
    D = [r for r in R if r["league"] == lg and 100 <= r["odds"] <= 350 and r["ogp"] >= mg and r["gp"] >= mg]
    print(f"\n-- {lg} ({len(D)} dogs, both teams {mg}+ games)")
    A.line("every such dog", D)
    for nm, sel in (("facing a 75%+ team", lambda r: r["owp"] >= 0.75), ("facing a 65-75% team", lambda r: 0.65 <= r["owp"] < 0.75),
                    ("facing a 50-65% team", lambda r: 0.5 <= r["owp"] < 0.65), ("facing a team under 50%", lambda r: r["owp"] < 0.5),
                    ("the dog itself under 40%", lambda r: r["wp"] < 0.40), ("the dog itself 40-55%", lambda r: 0.40 <= r["wp"] < 0.55),
                    ("the dog itself 55%+", lambda r: r["wp"] >= 0.55),
                    ("a 55%+ dog facing a team with a WORSE record", lambda r: r["wp"] >= 0.55 and r["owp"] < r["wp"]),
                    ("a sub-40% dog facing a 65%+ team", lambda r: r["wp"] < 0.40 and r["owp"] >= 0.65)):
        cells += 1
        A.line(nm, [r for r in D if sel(r)])
    P = [r for r in D if r.get("kind") in DOGK]
    if len(P) >= 30:
        print("   the board's own dog picks:")
        A.line("   all", P)
        for nm, sel in (("facing a 65%+ team", lambda r: r["owp"] >= 0.65), ("facing a 50-65% team", lambda r: 0.5 <= r["owp"] < 0.65),
                        ("facing a team under 50%", lambda r: r["owp"] < 0.5), ("the dog itself under 40%", lambda r: r["wp"] < 0.40),
                        ("the dog itself 55%+", lambda r: r["wp"] >= 0.55)):
            cells += 1
            A.line("   " + nm, [r for r in P if sel(r)])
print("\n== c. THE COLLEGE MISMATCH AT A SHORT PRICE (dog +100..+150, raw rating 100+ / 50-100 / inside 50 Elo points of the favorite)")
for lg in ("ncaab", "ncaaf"):
    D = [r for r in R if r["league"] == lg and 100 <= r["odds"] <= 150 and (r.get("x") or {}).get("elo_raw") is not None]
    for nm, sel in (("rated 100+ under", lambda r: r["x"]["elo_raw"] <= -100), ("rated 50-100 under", lambda r: -100 < r["x"]["elo_raw"] <= -50),
                    ("inside 50", lambda r: -50 < r["x"]["elo_raw"] < 50), ("rated 50+ OVER the favorite", lambda r: r["x"]["elo_raw"] >= 50)):
        cells += 1
        A.line(f"{lg} short dog {nm}", [r for r in D if sel(r)])
print("\n== d. THE CLOSE AGAINST US - the board's picks by the open -> close move on their side (points of no-vig win chance)")
P = [r for r in R if r.get("kind") and r.get("ml_home_open") not in ("", None)]
A.line("every board pick with an open on file", P)
for lo, hi, nm in ((0.02, 9, "the money LEFT us 2+ pts"), (0.005, 0.02, "left us 0.5-2"), (-0.005, 0.005, "flat"), (-0.02, -0.005, "came to us 0.5-2"), (-9, -0.02, "came to us 2+ pts")):
    cells += 1
    A.line(nm, [r for r in P if lo <= (r.get("drift") or 0) < hi])
for k in ("lock", "dog", "dogplay", "ncaabplay", "nbafloor", "floor", "nbafav", "play"):
    for lo, hi, nm in ((0.01, 9, "left us 1+"), (-9, -0.01, "came to us 1+")):
        cells += 1
        A.line(f"  {k}: {nm}", [r for r in P if r["kind"] == k and lo <= (r.get("drift") or 0) < hi])
print(f"\ncells read: {cells}")
