"""12/11 fights study - the five checks on what study_ufc.py turned up, and the method props (the other file).
FIGHTS_CACHE=... python check_ufc.py > check_ufc.out"""
import collections, csv, math, random, statistics
import numpy as np
import fl

F = fl.load(); S = list(fl.sides(F)); P = [f for f in F if f["odds"] and f["won"]]
rng = random.Random(5); CELLS = [0]
ok = lambda v: v is not None
A = lambda cond: [x for x in S if cond(*x)]


def five(tag, rows, pl=2000):
    CELLS[0] += 1
    print(fl.line(tag, rows, S, pl, rng))
    c1 = fl.cell(rows, "mid", .01); c2 = fl.cell(rows, "mid", .02)
    print("       a point worse than the mid close %+.1f%%, two points worse %+.1f%%" % (100 * c1["roi"], 100 * c2["roi"]))


print("== C1. THE AGE GAP (study_ufc S5: the older man by 5+ years won 827 where the close expected 923)")
gap = lambda a, b: (b["age"] - a["age"]) if ok(a["age"]) and ok(b["age"]) else None
for lo, hi in ((0, 2), (2, 4), (4, 6), (6, 8), (8, 10), (10, 99)):
    rows = A(lambda f, a, b: ok(gap(a, b)) and lo <= gap(a, b) < hi)
    CELLS[0] += 2
    c = fl.cell(rows); cf = fl.cell([x for x in rows if x[1]["pc"] >= .5]); cd = fl.cell([x for x in rows if x[1]["pc"] < .5])
    print("   the YOUNGER man by %2d-%2d yrs: n=%5d won %4d vs %6.1f exp (z %+4.1f) ROI %+5.1f%% | as the favorite n=%4d z %+4.1f ROI %+5.1f%% | as the dog n=%4d z %+4.1f ROI %+5.1f%%" % (
        lo, hi, c["n"], c["w"], c["e"], c["z"], 100 * c["roi"], cf["n"], cf["z"], 100 * cf["roi"], cd["n"], cd["z"], 100 * cd["roi"]))
yf = A(lambda f, a, b: ok(gap(a, b)) and gap(a, b) >= 5 and a["pc"] >= .5)
five("THE YOUNGER MAN BY 5+ YEARS AS THE FAVORITE (close)", yf)
for lo, hi in ((.5, .6), (.6, .7), (.7, .8), (.8, 1.01)):
    five("   ... favorite at %d-%d%%" % (100 * lo, 100 * hi), [x for x in yf if lo <= x[1]["pc"] < hi], 2000)
five("   ... never past -300 (close no-vig under 75%)", [x for x in yf if x[1]["pc"] < .75])
five("   ... -150 or shorter only (no-vig under 60%)", [x for x in yf if x[1]["pc"] < .60])
five("   ... and the older man is 35+", [x for x in yf if x[2]["age"] >= 35])
five("   ... and the older man is under 35", [x for x in yf if x[2]["age"] < 35])
five("   ... men", [x for x in yf if not x[0]["women"]]); five("   ... women", [x for x in yf if x[0]["women"]])
five("   ... 3-round fights", [x for x in yf if x[0]["rounds"] == 3]); five("   ... 5-round fights", [x for x in yf if x[0]["rounds"] == 5])
print("   by year (ROI at the mid close): " + "  ".join("%d %+.0f%% (%d)" % (y, 100 * fl.cell([x for x in yf if x[0]["year"] == y])["roi"], len([x for x in yf if x[0]["year"] == y])) for y in range(2013, 2027)))
# the clean bet: at the OPEN, by what the open knew
yo = A(lambda f, a, b: ok(gap(a, b)) and gap(a, b) >= 5 and a["po"] >= .5)
CELLS[0] += 1
c = fl.cell(yo, "o"); h1 = fl.cell([x for x in yo if x[0]["date"] < fl.SPLIT], "o"); h2 = fl.cell([x for x in yo if x[0]["date"] >= fl.SPLIT], "o")
yrs = collections.defaultdict(list)
for x in yo: yrs[x[0]["year"]].append(x)
print("   THE SAME BET AT THE OPENING LINE (the younger man by 5+, the opening favorite): n=%d  ROI at the open %+.1f%%  13-19 %+.1f%% (%d)  20-26 %+.1f%% (%d)  years up %d/%d ; the line then moved TO him by %.1f pts on average" % (
    c["n"], 100 * c["roi"], 100 * h1["roi"], h1["n"], 100 * h2["roi"], h2["n"], sum(fl.cell(v, "o")["roi"] > 0 for v in yrs.values()), len(yrs), 100 * statistics.mean(x[1]["pc"] - x[1]["po"] for x in yo)))
od = A(lambda f, a, b: ok(gap(a, b)) and gap(a, b) <= -5 and a["po"] < .5)
c = fl.cell(od, "o"); print("   the older man by 5+ as the opening dog, at the open: n=%d ROI %+.1f%%" % (c["n"], 100 * c["roi"])); CELLS[0] += 1

print("\n== C2. THE BIG FAVORITE (close no-vig 75-85%, about -300 to -570)")
five("favorite at 75-85% at the close", A(lambda f, a, b: .75 <= a["pc"] < .85))
five("favorite at 70-90% at the close", A(lambda f, a, b: .70 <= a["pc"] < .90))
five("the dog at 15-25% (the fade)", A(lambda f, a, b: .15 <= a["pc"] < .25))

print("\n== C3. THE OTHER CELLS THAT STOOD OUT IN S5")
five("won 5+ straight in the UFC, as the dog", A(lambda f, a, b: a["streak"] >= 5 and a["pc"] < .5))
sig = lambda a: (a["sigl"] - a["absorbed"]) / (a["secs"] / 60) if a["secs"] >= 900 else None
five("out-lands the other man by 1.5+ a minute, as the dog", A(lambda f, a, b: ok(sig(a)) and ok(sig(b)) and sig(a) - sig(b) >= 1.5 and a["pc"] < .5))
five("ranked against an unranked man", A(lambda f, a, b: ok(a["rank"]) and not ok(b["rank"])))
five("the champion as the dog in a title defense", A(lambda f, a, b: f["title"] and a["champ"] and a["pc"] < .5))
five("reach edge 13+ cm as the favorite", A(lambda f, a, b: ok(a["reach"]) and ok(b["reach"]) and a["reach"] - b["reach"] >= 13 and a["pc"] >= .5))
five("southpaw favorite against an orthodox man", A(lambda f, a, b: a["stance"] == "Southpaw" and b["stance"] == "Orthodox" and a["pc"] >= .5))
five("off a loss against a man off a win, as the dog", A(lambda f, a, b: a["res"] == "L" and b["res"] == "W" and a["pc"] < .5))
five("a dog in the first two fights of a card", A(lambda f, a, b: f["pos"] >= 11 and a["pc"] < .5))

print("\n== C4. THE FITTED READ, WALK-FORWARD (refit every January on everything before it; first bets 2017)")
def feats(f, a, b):
    lg = math.log(a["pc"] / (1 - a["pc"]))
    g = lambda x, y, sc: ((x - y) / sc) if (x is not None and y is not None) else 0.0
    return [lg, (a["elo"] - b["elo"]) / 400, g(a["age"], b["age"], 5), g(a["reach"], b["reach"], 10), (a["res"] == "L") - (b["res"] == "L"),
            float(a["lossko"]) - float(b["lossko"]), (a["stance"] == "Southpaw") - (b["stance"] == "Southpaw")]
def fit(X, y, l2=2.0, it=60):
    w = np.zeros(X.shape[1]); w[0] = 1.0; e0 = np.eye(1, X.shape[1], 0)[0]
    for _ in range(it):
        p = 1 / (1 + np.exp(-X @ w)); g = X.T @ (p - y) + l2 * (w - e0); H = (X * (p * (1 - p))[:, None]).T @ X + l2 * np.eye(X.shape[1])
        w -= np.linalg.solve(H, g)
    return w
bets = collections.defaultdict(list); lls = []
for yr in range(2017, 2027):
    tr = [f for f in P if f["year"] < yr]; te = [f for f in P if f["year"] == yr]
    X = np.array([feats(f, f["sides"][0], f["sides"][1]) for f in tr]); y = np.array([f["sides"][0]["won"] for f in tr], float)
    w = fit(np.vstack([X, -X]), np.concatenate([y, 1 - y]))
    for f in te:
        a, b = f["sides"]; p = float(1 / (1 + math.exp(-float(np.array(feats(f, a, b)) @ w))))
        lls.append((-(math.log(p) if a["won"] else math.log(1 - p)), -(math.log(a["pc"]) if a["won"] else math.log(1 - a["pc"]))))
        for th in (.02, .03, .04, .05):
            if p - 1 / a["mid"] >= th: bets[th].append((f, a, b))
            if (1 - p) - 1 / b["mid"] >= th: bets[th].append((f, b, a))
    if yr in (2017, 2026): print("   weights fit before %d: " % yr + "  ".join("%+.3f" % v for v in w) + "   (logit close, ratings, age/5y, reach/10cm, off a loss, off a KO loss, southpaw)")
print("   2017-26 log loss: the fitted read %.4f   the close %.4f   (n %d)" % (statistics.mean(x[0] for x in lls), statistics.mean(x[1] for x in lls), len(lls)))
SP = fl.SPLIT; fl.SPLIT = "2022-01-01"
for th in (.02, .03, .04, .05):
    five("fitted read %d+ pts over what the mid price needs (halves here: 17-21 / 22-26)" % (100 * th), bets[th])
    r = bets[th]; print("       favorites %d, dogs %d; by year: " % (sum(x[1]["pc"] >= .5 for x in r), sum(x[1]["pc"] < .5 for x in r)) + "  ".join("%d %+.0f%% (%d)" % (y, 100 * fl.cell([x for x in r if x[0]["year"] == y])["roi"], len([x for x in r if x[0]["year"] == y])) for y in range(2017, 2027) if [x for x in r if x[0]["year"] == y]))
fl.SPLIT = SP

print("\n== C5. THE METHOD PROPS (shortlikeafox/ultimate_ufc_dataset: one closing price a prop, 2019-26) - blind, by price band")
rows = [r for r in csv.DictReader(open(fl.UM, encoding="utf-8")) if r["Winner"] in ("Red", "Blue")]
fin = lambda r: {"U-DEC": "dec", "S-DEC": "dec", "M-DEC": "dec", "KO/TKO": "ko", "SUB": "sub"}.get(r["finish"])
have = [r for r in rows if r.get("r_dec_odds") not in ("", None) and fin(r)]
print("   fights with prop prices and a method on file: %d (%s .. %s)" % (len(have), min(r["date"] for r in have), max(r["date"] for r in have)))
mid = sorted(r["date"] for r in have)[len(have) // 2]
for prop, t in (("dec", "wins by decision"), ("ko", "wins by KO/TKO"), ("sub", "wins by submission")):
    bet = []
    for r in have:
        for c, W in (("r", "Red"), ("b", "Blue")):
            v = r.get("%s_%s_odds" % (c, prop))
            if v in ("", None): continue
            try: dd = fl.dec(v)
            except Exception: continue
            ml = fl.fl(r["R_odds"] if c == "r" else r["B_odds"])
            bet.append((r["date"], dd, r["Winner"] == W and fin(r) == prop, ml))
    for lo, hi in ((1, 2), (2, 3.5), (3.5, 6), (6, 11), (11, 999)):
        b = [x for x in bet if lo <= x[1] < hi]
        if not b: continue
        CELLS[0] += 1
        roi = lambda z: (sum((x[1] - 1) if x[2] else -1 for x in z) / len(z)) if z else float("nan")
        print("   %-20s priced %5.2f-%-6.2f n=%5d  hit %4.1f%% vs %4.1f%% the price needs  ROI %+6.1f%%  | first half %+6.1f%%  second half %+6.1f%%" % (
            t, lo, hi, len(b), 100 * sum(x[2] for x in b) / len(b), 100 * statistics.mean(1 / x[1] for x in b), 100 * roi(b), 100 * roi([x for x in b if x[0] < mid]), 100 * roi([x for x in b if x[0] >= mid])))
    for t2, cond in (("the favorite's", lambda x: x[3] is not None and x[3] < 0), ("the dog's", lambda x: x[3] is not None and x[3] > 0)):
        b = [x for x in bet if cond(x)]; CELLS[0] += 1
        print("   %-20s %-16s n=%5d  ROI %+6.1f%%  | first half %+6.1f%%  second half %+6.1f%%" % (t, t2, len(b), 100 * roi(b), 100 * roi([x for x in b if x[0] < mid]), 100 * roi([x for x in b if x[0] >= mid])))
print("\nCELLS READ IN THIS FILE: %d" % CELLS[0])
