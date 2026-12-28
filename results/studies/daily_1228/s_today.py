"""12/28 daily studies - TEN READS ON THE REPLAY RIGS (new data: the rigs were rebuilt on this machine on 12/28 -
hockey / the NBA on NINE seasons, college hoops on three, football on nine - and the three 12/28 studies cut them by
score, size, angle count and study part; none of the cuts below is in their tables). Today's code, the close, flat
1u, wins against the no-vig close, halves A / B (wlib.SPLIT), each season, a point worse, a price-matched placebo.
Every cell fixed before the run.   python results/studies/daily_1228/s_today.py > .../s_today_out.txt"""
import os, sys
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
ST = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ST, "units_1228"))
sys.path.insert(0, os.path.join(ST, "winners_1228"))
import ulib                                   # noqa: E402
from ulib import line, pm                     # noqa: E402

say = print
CELLS = [0]


def cut(name, rs, pool=None):
    CELLS[0] += 1
    return line(name, rs, say, 62, pool)


def month(r):
    return int(r["date"][5:7])


def main():
    H = ulib.rows("nhl")
    for r in H:
        r["u"], r["lab"] = ulib.now_u(r)
    dogs = [r for r in H if 100 <= r["odds"] <= 350]
    floor = [r for r in H if r.get("kind") == "floor" and r["odds"] >= 100]
    gated = [r for r in H if r.get("kind") in ("dog", "dogplay")]
    favp = [r for r in H if r["lab"] == "nhl fav value play"]
    board = floor + gated + favp
    say(f"hockey rows {len(H)} | dogs +100..+350 {len(dogs)} | floor {len(floor)} | Dog / runner-up {len(gated)} | favorite value play {len(favp)}")

    say("\n== S1. THE HOCKEY FLOOR BY PRICE (Lightning +180, 12/28) ==")
    for lo, hi in ((100, 125), (126, 150), (151, 199), (200, 350)):
        cut(f"floor +{lo}..+{hi}", [r for r in floor if lo <= r["odds"] <= hi], dogs)
    cut("floor +151..+350", [r for r in floor if r["odds"] >= 151], dogs)
    cut("floor +100..+150", [r for r in floor if r["odds"] <= 150], dogs)
    cut("(control) every dog +151..+350", [r for r in dogs if r["odds"] >= 151])
    cut("(control) every dog +100..+150", [r for r in dogs if r["odds"] <= 150])

    say("\n== S2. THE HOCKEY FLOOR AT HOME / ON THE ROAD (the NFL home floor dog is off since 11/15) ==")
    cut("floor, home dog", [r for r in floor if r["home"]], dogs)
    cut("floor, road dog", [r for r in floor if not r["home"]], dogs)
    cut("floor, road dog +100..+150", [r for r in floor if not r["home"] and r["odds"] <= 150], dogs)
    cut("floor, home dog +100..+150", [r for r in floor if r["home"] and r["odds"] <= 150], dogs)
    cut("(control) every home dog", [r for r in dogs if r["home"]])
    cut("(control) every road dog", [r for r in dogs if not r["home"]])

    say("\n== S3. THE FLOOR'S FIRST AND SECOND PLAY OF A DAY (Red Wings +120 was the day's second, 12/28) ==")
    by = defaultdict(list)
    for r in floor:
        by[r["date"]].append(r)
    first, second = [], []
    for d, v in by.items():
        v.sort(key=lambda r: -(r.get("dog_score") or -99))
        first.append(v[0])
        second += v[1:]
    gd = {r["date"] for r in gated} | {r["date"] for r in favp}
    cut("the day's first floor play (best score)", first, dogs)
    cut("the day's second floor play", second, dogs)
    cut("floor play on a day with a Dog / runner-up / favorite play up", [r for r in floor if r["date"] in gd], dogs)
    cut("floor play on a day with no other hockey play", [r for r in floor if r["date"] not in gd], dogs)

    say("\n== S4. THE HOCKEY BOARD BY SLATE SIZE (sides the engine read that day; 12/28 was a 7-game night) ==")
    for nm, lo, hi in (("thin slate (under 12 sides)", 0, 11), ("12-19 sides", 12, 19), ("20+ sides", 20, 999)):
        cut(f"floor, {nm}", [r for r in floor if lo <= (r.get("n_cands") or 0) <= hi], dogs)
        cut(f"Dog / runner-up, {nm}", [r for r in gated if lo <= (r.get("n_cands") or 0) <= hi], dogs)

    say("\n== S5. THE FLOOR DOG THAT CARRIES A FADE INSIDE ITS SCORE (Lightning: gives the puck away on the road) ==")
    cut("floor, a study part AGAINST it (1+)", [r for r in floor if r["nneg"] >= 1], dogs)
    cut("floor, no part against", [r for r in floor if r["nneg"] == 0], dogs)
    cut("floor, 1+ against and 0-1 for", [r for r in floor if r["nneg"] >= 1 and r["npos"] <= 1], dogs)
    cut("floor, no named study part either way", [r for r in floor if r["nneg"] == 0 and r["npos"] == 0], dogs)

    say("\n== S6. THE HOCKEY BOARD BY MONTH, NINE SEASONS (January is next) ==")
    for nm, ms in (("Oct-Nov", (10, 11)), ("Dec", (12,)), ("Jan", (1,)), ("Feb", (2,)), ("Mar-Apr", (3, 4))):
        cut(f"Dog / runner-up, {nm}", [r for r in gated if month(r) in ms], dogs)
        cut(f"floor, {nm}", [r for r in floor if month(r) in ms], dogs)
        cut(f"favorite value play, {nm}", [r for r in favp if month(r) in ms])
        cut(f"(control) every dog, {nm}", [r for r in dogs if month(r) in ms])

    C = ulib.rows("ncaab")
    for r in C:
        r["u"], r["lab"] = ulib.now_u(r)
    cdogs = [r for r in C if 100 <= r["odds"] <= 350]
    slot = [r for r in C if r.get("kind") == "ncaabplay" and r["odds"] >= 100]
    read4 = [r for r in cdogs if r.get("dog_read_ok")]
    cmax = [r for r in C if ulib.cbb_max(r)]
    say(f"\ncollege hoops rows {len(C)} | dogs {len(cdogs)} | the slot's dogs {len(slot)} | every dog the read clears {len(read4)} | max-play favorites {len(cmax)}")
    say("\n== S7. THE COLLEGE HOOPS DOG SLOT BY MONTH (league play starts this week; three seasons on today's code) ==")
    for nm, ms in (("Nov", (11,)), ("Dec", (12,)), ("Jan", (1,)), ("Feb", (2,)), ("Mar", (3, 4)), ("Jan-Mar", (1, 2, 3, 4)), ("Nov-Dec", (11, 12))):
        cut(f"slot dog, {nm}", [r for r in slot if month(r) in ms], cdogs)
        cut(f"every dog the read clears, {nm}", [r for r in read4 if month(r) in ms], cdogs)
    say("\n== S8. THE COLLEGE HOOPS MAX-PLAY FAVORITE BY MONTH ==")
    cfav = [r for r in C if -150 <= r["odds"] <= -101]
    for nm, ms in (("Nov-Dec", (11, 12)), ("Jan", (1,)), ("Feb", (2,)), ("Mar", (3, 4)), ("Jan-Mar", (1, 2, 3, 4))):
        cut(f"max-play favorite, {nm}", [r for r in cmax if month(r) in ms], cfav)
        cut(f"(control) every favorite -150..-101, {nm}", [r for r in cfav if month(r) in ms])

    F = ulib.rows("ncaaf")
    for r in F:
        r["u"], r["lab"] = ulib.now_u(r)
    fb = [r for r in F if r["u"]]
    fdogs = [r for r in F if 100 <= r["odds"] <= 350]
    bowl = lambda r: str(r.get("stype")) == "3" or (month(r) == 12 and int(r["date"][8:10]) >= 14) or month(r) == 1   # noqa: E731
    say(f"\ncollege football rows {len(F)} | board plays {len(fb)} | bowl-season sides {sum(1 for r in F if bowl(r))}")
    say("\n== S9. COLLEGE FOOTBALL: THE BOARD'S PLAYS IN BOWL SEASON (12/14 on + the postseason) ==")
    for k, nm in (("dog", "the Dog"), ("floor", "the floor"), ("lock", "the Lock")):
        cut(f"{nm}, bowl season", [r for r in fb if r.get("kind") == k and bowl(r)], fdogs if k != "lock" else None)
        cut(f"{nm}, the regular season", [r for r in fb if r.get("kind") == k and not bowl(r)], fdogs if k != "lock" else None)
    cut("every board play, bowl season", [r for r in fb if bowl(r)])
    cut("(control) every dog +100..+350, bowl season", [r for r in fdogs if bowl(r)])
    cut("every dog with a study part of 4+, bowl season", [r for r in fdogs if bowl(r) and (r.get("study") or 0) >= 4], fdogs)
    cut("every dog with a study part of 4+, the regular season", [r for r in fdogs if not bowl(r) and (r.get("study") or 0) >= 4], fdogs)

    N = ulib.rows("nfl")
    for r in N:
        r["u"], r["lab"] = ulib.now_u(r)
    nb = [r for r in N if r["u"]]
    ndogs = [r for r in N if 100 <= r["odds"] <= 350]
    late = lambda r: (month(r) == 12 and int(r["date"][8:10]) >= 21) or (month(r) == 1 and int(r["date"][8:10]) <= 10 and str(r.get("stype")) == "2")   # noqa: E731
    say(f"\nNFL rows {len(N)} | board plays {len(nb)} | sides in the last three weeks {sum(1 for r in N if late(r))}")
    say("\n== S10. THE NFL: THE BOARD'S PLAYS IN THE LAST THREE WEEKS OF THE REGULAR SEASON (12/21 on) ==")
    for k, nm in (("dog", "the Dog (study 5+)"), ("floor", "the floor"), ("lock", "the Lock")):
        cut(f"{nm}, the last three weeks", [r for r in nb if r.get("kind") == k and late(r)], ndogs if k != "lock" else None)
        cut(f"{nm}, before", [r for r in nb if r.get("kind") == k and not late(r) and str(r.get("stype")) == "2"], ndogs if k != "lock" else None)
    cut("every dog with a study part of 5+, the last three weeks", [r for r in ndogs if late(r) and (r.get("study") or 0) >= 5], ndogs)
    cut("every dog with a study part of 5+, before", [r for r in ndogs if not late(r) and str(r.get("stype")) == "2" and (r.get("study") or 0) >= 5], ndogs)
    cut("(control) every dog, the last three weeks", [r for r in ndogs if late(r)])
    say(f"\ncells cut: {CELLS[0]} - about {CELLS[0] * 0.05:.0f} clear |z| 2 by luck")


if __name__ == "__main__":
    main()
