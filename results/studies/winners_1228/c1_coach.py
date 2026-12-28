"""12/28 PICK WINNERS - the coach angles (the 12/27 49ers -149 Lock that lost 9-20 at the Chiefs: "Shanahan 0-5 vs the
Chiefs ... Andy Reid owns him", "the 49ers had not won in Kansas City in 45 years"). nflverse's public games file
(github.com/nflverse/nfldata data/games.csv - a plain git clone, /home/user/nflverse/nfldata): every NFL game 1999-2026
with both head coaches; the closing moneylines / spread from 2006. Histories are built on EVERY game from 1999 (playoffs
in); a cell is read on the regular-season + playoff games with a closing moneyline (2006 on) BEFORE the game is added.
For each cell: the side that 'owns' the matchup - won vs what the no-vig close expected (z), flat ROI at the close,
ATS, train 2006-15 / held 2016-26, seasons up, a price-matched placebo (random sides within 3 points of win chance)."""
import csv, math, random, sys
from collections import defaultdict

F = "/home/user/nflverse/nfldata/data/games.csv"
FR = {"OAK": "LV", "SD": "LAC", "STL": "LA"}
out = open(__file__.replace(".py", ".out"), "w")


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    out.write(s + "\n")


def dec(o):
    o = float(o)
    return 1 + o / 100 if o > 0 else 1 + 100 / -o


games = []
for r in csv.DictReader(open(F)):
    if r["home_score"] in ("", "NA") or r["away_score"] in ("", "NA"):
        continue
    r["hs"], r["as"] = int(r["home_score"]), int(r["away_score"])
    r["h"], r["a"] = FR.get(r["home_team"], r["home_team"]), FR.get(r["away_team"], r["away_team"])
    games.append(r)
games.sort(key=lambda r: (r["gameday"], r["game_id"]))
say(f"{len(games)} graded games {games[0]['gameday']} .. {games[-1]['gameday']}; with both moneylines:",
    sum(1 for r in games if r["home_moneyline"] not in ("", "NA") and r["away_moneyline"] not in ("", "NA")))

pair = defaultdict(list)      # (coach, other coach) -> [(date, won 1/0/0.5)]
cfr = defaultdict(list)       # (coach, other franchise)
bld = defaultdict(list)       # (team, home team) visits -> results of the visitor
h2h = defaultdict(list)       # (team, team)
sides = []                    # every priced side with the histories as they stood BEFORE the game


def rec(lst, date, years=None, last=None):
    l = lst
    if years:
        y0 = str(int(date[:4]) - years) + date[4:]
        l = [x for x in l if x[0] >= y0]
    if last:
        l = l[-last:]
    w = sum(1 for _, v in l if v == 1)
    return w, sum(1 for _, v in l if v == 0)


def streak(lst):
    """+k = won the last k, -k = lost the last k (a tie ends it)"""
    k = 0
    for _, v in reversed(lst):
        if v == 0.5:
            break
        s = 1 if v == 1 else -1
        if k and (k > 0) != (s > 0):
            break
        k += s
    return k


for r in games:
    d = r["gameday"]
    hc, ac = r["home_coach"], r["away_coach"]
    res_h = 1 if r["hs"] > r["as"] else 0 if r["hs"] < r["as"] else 0.5
    if r["home_moneyline"] not in ("", "NA") and r["away_moneyline"] not in ("", "NA") and res_h != 0.5:
        dh, da = dec(r["home_moneyline"]), dec(r["away_moneyline"])
        ph = (1 / dh) / (1 / dh + 1 / da)
        sp = float(r["spread_line"]) if r["spread_line"] not in ("", "NA") else None   # (home favored by sp)
        marg = r["hs"] - r["as"]
        neutral = r["location"] != "Home"
        for me, op, mc, oc, dd, p, y, home in ((r["h"], r["a"], hc, ac, dh, ph, res_h, True), (r["a"], r["h"], ac, hc, da, 1 - ph, 1 - res_h, False)):
            cov = None
            if sp is not None:
                m = (marg - sp) if home else (sp - marg)
                cov = 1 if m > 0 else 0 if m < 0 else None
            sides.append(dict(d=d, sea=int(r["season"]), me=me, op=op, mc=mc, oc=oc, dec=dd, p=p, y=int(y), home=home, neutral=neutral,
                              cov=cov, odds=float(r["home_moneyline"] if home else r["away_moneyline"]),
                              pr=rec(pair[(mc, oc)], d), pr5y=rec(pair[(mc, oc)], d, years=5), prl5=rec(pair[(mc, oc)], d, last=5),
                              pr_st=streak(pair[(mc, oc)]),
                              cf=rec(cfr[(mc, op)], d), cf5y=rec(cfr[(mc, op)], d, years=5), cf_st=streak(cfr[(mc, op)]),
                              ocf=rec(cfr[(oc, me)], d),
                              b_st=streak(bld[(me, op)]) if not home and not neutral else 0,
                              b_n=len(bld[(me, op)]) if not home else 0,
                              b_first=bld[(me, op)][0][0] if (not home and bld[(me, op)]) else None,
                              h_st=streak(h2h[(me, op)]), game=r["game_id"]))
    pair[(hc, ac)].append((d, res_h)); pair[(ac, hc)].append((d, 1 - res_h))
    cfr[(hc, r["a"])].append((d, res_h)); cfr[(ac, r["h"])].append((d, 1 - res_h))
    h2h[(r["h"], r["a"])].append((d, res_h)); h2h[(r["a"], r["h"])].append((d, 1 - res_h))
    if r["location"] == "Home":
        bld[(r["a"], r["h"])].append((d, 1 - res_h))

say(f"{len(sides)} priced sides {sides[0]['d']} .. {sides[-1]['d']}")
base = sides


def st(rs):
    n = len(rs)
    if not n:
        return None
    w = sum(r["y"] for r in rs); e = sum(r["p"] for r in rs); v = sum(r["p"] * (1 - r["p"]) for r in rs)
    net = sum((r["dec"] - 1) if r["y"] else -1 for r in rs)
    cv = [r["cov"] for r in rs if r["cov"] is not None]
    return dict(n=n, w=w, e=e, z=(w - e) / math.sqrt(v) if v else 0, roi=100 * net / n, net=net, ats=(sum(cv), len(cv)))


def placebo(rs, n=2000, seed=11):
    """price-matched: for each side a random side of the base within 3 points of win chance; how many of n draws win
    at least as many games over what the close expected"""
    rnd = random.Random(seed)
    bk = defaultdict(list)
    for r in base:
        bk[int(r["p"] * 100 / 3)].append(r)
    tgt = sum(r["y"] - r["p"] for r in rs)
    c = 0
    for _ in range(n):
        t = 0.0
        for r in rs:
            q = rnd.choice(bk[int(r["p"] * 100 / 3)])
            t += q["y"] - q["p"]
        if (t >= tgt) if tgt >= 0 else (t <= tgt):
            c += 1
    return c


def show(name, rs, pl=True):
    a = st(rs)
    if not a:
        say(f"  {name:62s} -")
        return
    tr, he = st([r for r in rs if r["sea"] <= 2015]), st([r for r in rs if r["sea"] >= 2016])
    seas = defaultdict(float)
    for r in rs:
        seas[r["sea"]] += r["y"] - r["p"]
    up = sum(1 for v in seas.values() if v > 0)
    f = lambda o: f"{o['w']}/{o['n']} exp {o['e']:.1f} z{o['z']:+.1f} {o['roi']:+.1f}%" if o else "-"
    ats = f"ATS {a['ats'][0]}-{a['ats'][1] - a['ats'][0]} ({100 * a['ats'][0] / a['ats'][1]:.1f}%)" if a["ats"][1] else ""
    say(f"  {name:62s} {f(a)} | train {f(tr)} | held {f(he)} | seas over {up}/{len(seas)} | {ats}"
        + (f" | placebo {placebo(rs)}/2000" if pl and a["n"] >= 25 else ""))


def bands(name, rs):
    show(name, rs)
    show("   ... as a favorite -150..-101 (the Lock / value band)", [r for r in rs if -150 <= r["odds"] <= -101], pl=False)
    show("   ... as a favorite past -150", [r for r in rs if r["odds"] < -150], pl=False)
    show("   ... as a dog +100..+350 (the Dog band)", [r for r in rs if 100 <= r["odds"] <= 350], pl=False)


say("\n=== THE BASE: every priced side"); show("every side", sides, pl=False)
show("every dog +100..+350", [r for r in sides if 100 <= r["odds"] <= 350], pl=False)
show("every favorite -150..-101", [r for r in sides if -150 <= r["odds"] <= -101], pl=False)

say("\n=== 1. COACH vs COACH - the coach who OWNS the other one (the same two head coaches), the next meeting")
for nm, key in (("all meetings before", "pr"), ("the last 5 years", "pr5y"), ("the last 5 meetings", "prl5")):
    say(f" -- by {nm}")
    for lab, f in (("N-0, N>=3", lambda w, l: w >= 3 and l == 0), ("N-0 or N-1, N>=3 (the brief)", lambda w, l: w >= 3 and l <= 1),
                   ("N-0, N>=5 (Reid over Shanahan: 5-0)", lambda w, l: w >= 5 and l == 0), ("N-0 or N-1, N>=5", lambda w, l: w >= 5 and l <= 1),
                   ("4+ more wins than losses", lambda w, l: w - l >= 4), ("won 75%+ of 6+ meetings", lambda w, l: w + l >= 6 and w >= 0.75 * (w + l))):
        bands(f"owns him {lab}", [r for r in sides if f(*r[key])])
say(" -- by the streak: the same two coaches")
for k in (3, 4, 5, 6):
    show(f"won the last {k}+ against this coach", [r for r in sides if r["pr_st"] >= k])
say(" -- the OWNED coach's side (the mirror: 0-N / 1-N, N>=3 against this coach)")
bands("owned: 0-N or 1-N, N>=3, all meetings", [r for r in sides if r["pr"][1] >= 3 and r["pr"][0] <= 1])
bands("owned: 0-N, N>=5", [r for r in sides if r["pr"][1] >= 5 and r["pr"][0] == 0])
say(" -- division games out (a pair that meets twice a year is half of it)")
div = lambda r: False
import itertools
DIVS = ["BUF MIA NE NYJ", "BAL CIN CLE PIT", "HOU IND JAX TEN", "DEN KC LV LAC", "DAL NYG PHI WAS", "CHI DET GB MIN", "ATL CAR NO TB", "ARI LA SF SEA"]
DV = {t: i for i, d in enumerate(DIVS) for t in d.split()}
isdiv = lambda r: DV.get(r["me"]) == DV.get(r["op"])
show("owns him N-0/N-1 N>=3, a division game", [r for r in sides if r["pr"][0] >= 3 and r["pr"][1] <= 1 and isdiv(r)])
show("owns him N-0/N-1 N>=3, NOT a division game", [r for r in sides if r["pr"][0] >= 3 and r["pr"][1] <= 1 and not isdiv(r)])
show("owns him, home", [r for r in sides if r["pr"][0] >= 3 and r["pr"][1] <= 1 and r["home"]])
show("owns him, on the road", [r for r in sides if r["pr"][0] >= 3 and r["pr"][1] <= 1 and not r["home"]])

say("\n=== 2. COACH vs THE OTHER FRANCHISE (the same coach, any coach across) - 'Shanahan 0-5 vs the Chiefs'")
for nm, key in (("all meetings before", "cf"), ("the last 5 years", "cf5y")):
    say(f" -- by {nm}")
    for lab, f in (("N-0 or N-1, N>=3", lambda w, l: w >= 3 and l <= 1), ("N-0, N>=5", lambda w, l: w >= 5 and l == 0),
                   ("N-0 or N-1, N>=5", lambda w, l: w >= 5 and l <= 1), ("N-0 or N-1, N>=8", lambda w, l: w >= 8 and l <= 1)):
        bands(f"coach owns the franchise {lab}", [r for r in sides if f(*r[key])])
    for lab, f in (("0-N or 1-N, N>=3", lambda w, l: l >= 3 and w <= 1), ("0-N, N>=5 (Shanahan vs the Chiefs)", lambda w, l: l >= 5 and w == 0),
                   ("0-N or 1-N, N>=5", lambda w, l: l >= 5 and w <= 1)):
        bands(f"coach OWNED by the franchise {lab}", [r for r in sides if f(*r[key])])
say(" -- the 49ers spot itself: a FAVORITE -150..-101 whose coach is 0-N (N>=3) against the franchise / the coach across")
show("small favorite, coach 0-3+ vs the franchise", [r for r in sides if -150 <= r["odds"] <= -101 and r["cf"][1] >= 3 and r["cf"][0] == 0])
show("small favorite, coach 0-3+ vs the coach across", [r for r in sides if -150 <= r["odds"] <= -101 and r["pr"][1] >= 3 and r["pr"][0] == 0])
show("small ROAD favorite, coach 0-3+ vs the franchise", [r for r in sides if -150 <= r["odds"] <= -101 and not r["home"] and r["cf"][1] >= 3 and r["cf"][0] == 0])

say("\n=== 3. THE BUILDING: a visitor that lost its last k trips to this team's home (history from 1999 - '45 years' can't be seen; the file starts 1999)")
for k in (3, 4, 5, 6, 8):
    bands(f"visitor lost its last {k}+ trips here", [r for r in sides if r["b_st"] <= -k])
for k in (3, 5):
    show(f"HOME team facing a visitor that lost its last {k}+ trips here", [r for r in sides if r["home"] and not r["neutral"] and
         next((x["b_st"] for x in () ), 0) == 0 and False])
home_vs = {}
for r in sides:
    if not r["home"]:
        home_vs[r["game"]] = r["b_st"]
for k in (3, 5):
    show(f"the HOME side when the visitor lost its last {k}+ trips here", [r for r in sides if r["home"] and home_vs.get(r["game"], 0) <= -k])
for k in (3, 5):
    show(f"visitor WON its last {k}+ trips here", [r for r in sides if r["b_st"] >= k])

say("\n=== 4. HEAD TO HEAD STREAKS (the two franchises, any coach, any building)")
for k in (3, 4, 5, 6, 8):
    bands(f"won the last {k}+ meetings", [r for r in sides if r["h_st"] >= k])
say("\n=== 5. Everything read that day: about 90 cells. A cell is a WEIGHT only on the standing bar: both halves, most seasons, a placebo under 5% (100 of 2,000).")
out.close()
