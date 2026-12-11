"""12/11 fights study - UFC against the price. Every cell printed here is COUNTED (the last line says how many).
FIGHTS_CACHE=... python study_ufc.py > study_ufc.out"""
import collections, math, random, statistics, sys
import numpy as np
import fl

F = fl.load()
S = list(fl.sides(F))
P = [f for f in F if f["odds"] and f["won"]]
CELLS = [0]
rng = random.Random(11)


def show(tag, rows, placebo=0):
    CELLS[0] += 1
    print(fl.line(tag, rows, S, placebo, rng))


def three(tag, rows, placebo=0):
    show(tag + " - all", rows, placebo)
    show(tag + " - as the dog", [x for x in rows if x[1]["pc"] < 0.5], placebo)
    show(tag + " - as the favorite", [x for x in rows if x[1]["pc"] >= 0.5], placebo)


print("UFC: %d fights in the file (%s .. %s), %d with an opening line + a closing range and a winner; %d fighter-sides\n" % (
    len(F), F[0]["date"], F[-1]["date"], len(P), len(S)))

print("== S1. THE TOLL (the book's cut on a two-way moneyline)")
for k, t in (("vig_o", "the opening line"), ("vig_c", "the close, middle of the books"), ("vig_worst", "the close, worst book"), ("vig_best", "the close, best price of each side across books")):
    print("   %-52s %.1f%%   13-19 %.1f%%   20-26 %.1f%%" % (t, 100 * statistics.mean(f[k] for f in P),
          100 * statistics.mean(f[k] for f in P if f["date"] < fl.SPLIT), 100 * statistics.mean(f[k] for f in P if f["date"] >= fl.SPLIT)))
print("   by year, the close (middle):", "  ".join("%d %.1f%%" % (y, 100 * statistics.mean(f["vig_c"] for f in P if f["year"] == y)) for y in sorted({f["year"] for f in P})))

print("\n== S2. FAVORITES AND LONGSHOTS - by the closing price (no-vig win chance of the side)")
bands = [(0, .15), (.15, .25), (.25, .35), (.35, .45), (.45, .5), (.5, .55), (.55, .65), (.65, .75), (.75, .85), (.85, 1.01)]
for lo, hi in bands:
    show("close no-vig %2.0f-%2.0f%%" % (100 * lo, 100 * hi), [x for x in S if lo <= x[1]["pc"] < hi])
print("   the same by the OPENING price, bet at the open (a clean bet - the band is known when the bet is made):")
for lo, hi in bands:
    rows = [x for x in S if lo <= x[1]["po"] < hi]
    CELLS[0] += 1
    c = fl.cell(rows, "o"); h1 = fl.cell([x for x in rows if x[0]["date"] < fl.SPLIT], "o"); h2 = fl.cell([x for x in rows if x[0]["date"] >= fl.SPLIT], "o")
    eo = sum(x[1]["po"] for x in rows)
    print("   open no-vig %2.0f-%2.0f%%  n=%5d  won %4d vs %6.1f exp at the open  ROI at the open %+6.1f%%  | 13-19 %+6.1f%%  20-26 %+6.1f%%" % (
        100 * lo, 100 * hi, c["n"], c["w"], eo, 100 * c["roi"], 100 * h1["roi"], 100 * h2["roi"]))

print("\n== S3. DOES THE CLOSE BEAT THE OPEN?")
ll = lambda p, w: -(math.log(max(p, 1e-9)) if w else math.log(max(1 - p, 1e-9)))
for t, rows in (("all", P), ("13-19", [f for f in P if f["date"] < fl.SPLIT]), ("20-26", [f for f in P if f["date"] >= fl.SPLIT])):
    print("   %-6s log loss: open %.4f   close %.4f   ratings alone %.4f   coin 0.6931   (n %d)" % (t,
          statistics.mean(ll(f["sides"][0]["po"], f["won"][0]) for f in rows), statistics.mean(ll(f["sides"][0]["pc"], f["won"][0]) for f in rows),
          statistics.mean(ll(f["sides"][0]["pe"], f["won"][0]) for f in rows), len(rows)))
mv = [abs(f["sides"][0]["pc"] - f["sides"][0]["po"]) for f in P]
print("   the line moves a median %.1f points of win chance open -> close; 10+ points on %.0f%% of fights" % (100 * statistics.median(mv), 100 * sum(m >= .10 for m in mv) / len(mv)))
for lo, hi, t in ((.03, .06, "3-6 pts"), (.06, .10, "6-10 pts"), (.10, 9, "10+ pts")):
    show("side the money came TO by %s, bet at the close" % t, [x for x in S if lo <= x[1]["pc"] - x[1]["po"] < hi])
    show("side the money LEFT by %s, bet at the close" % t, [x for x in S if lo <= x[1]["po"] - x[1]["pc"] < hi])
print("   (the 'open' column on those rows is look-ahead: nobody knows at the open which way it moves)")
CELLS[0] += 2
for t, rows in (("every side that OPENED the dog, bet at the open", [x for x in S if x[1]["po"] < .5]), ("every side that OPENED the favorite, bet at the open", [x for x in S if x[1]["po"] >= .5])):
    c = fl.cell(rows, "o"); cc = fl.cell(rows, "mid")
    print("   %-52s n=%5d  ROI at the open %+5.1f%%, the same sides at the close %+5.1f%%" % (t, c["n"], 100 * c["roi"], 100 * cc["roi"]))

print("\n== S4. THE RATINGS (Elo, walk-forward, K 32, warmed up on 2010-13) AGAINST THE PRICE")
for lo, hi, t in ((.05, .10, "ratings 5-10 pts OVER the no-vig close"), (.10, .20, "ratings 10-20 pts OVER"), (.20, 9, "ratings 20+ pts OVER"),
                  (-.10, -.05, "ratings 5-10 pts UNDER"), (-.20, -.10, "ratings 10-20 pts UNDER"), (-9, -.20, "ratings 20+ pts UNDER")):
    rows = [x for x in S if lo <= x[1]["pe"] - x[1]["pc"] < hi and x[1]["n"] >= 3 and x[2]["n"] >= 3]
    three(t + " (both 3+ UFC fights)", rows)
# a fitted read: logit(close) + ratings + facts, fit on 2013-19, judged on 2020-26
def feats(f, a, b):
    lg = math.log(a["pc"] / (1 - a["pc"]))
    g = lambda x, y, sc: ((x - y) / sc) if (x is not None and y is not None) else 0.0
    return [lg, (a["elo"] - b["elo"]) / 400, g(a["age"], b["age"], 5), g(a["reach"], b["reach"], 10), g(min(a["lay"] or 200, 800), min(b["lay"] or 200, 800), 365),
            (a["n"] == 0) - (b["n"] == 0), (a["res"] == "L") - (b["res"] == "L"), float(a["lossko"]) - float(b["lossko"]),
            (a["stance"] == "Southpaw") - (b["stance"] == "Southpaw"), lg - math.log(a["po"] / (1 - a["po"]))]
NAMES = ["logit close", "ratings gap", "age gap /5y", "reach gap /10cm", "layoff gap /yr", "debut", "off a loss", "off a KO loss", "southpaw", "line move (logit)"]
def fit(X, y, l2=1.0, it=400):
    w = np.zeros(X.shape[1]); w[0] = 1.0
    for _ in range(it):
        p = 1 / (1 + np.exp(-X @ w)); g = X.T @ (p - y) + l2 * (w - np.eye(1, X.shape[1], 0)[0]); H = (X * (p * (1 - p))[:, None]).T @ X + l2 * np.eye(X.shape[1])
        w -= np.linalg.solve(H, g)
    return w
tr = [(f, f["sides"][0], f["sides"][1]) for f in P if f["date"] < fl.SPLIT]; te = [(f, f["sides"][0], f["sides"][1]) for f in P if f["date"] >= fl.SPLIT]
Xtr = np.array([feats(*x) for x in tr]); ytr = np.array([x[1]["won"] for x in tr], float)
# antisymmetric by construction except ordering - add the mirrored rows
Xtr = np.vstack([Xtr, -Xtr]); ytr = np.concatenate([ytr, 1 - ytr])
w = fit(Xtr, ytr)
print("   fitted read (fit 2013-19; a weight of 1.0 on 'logit close' and 0 on the rest = the price is the whole truth):")
print("     " + "  ".join("%s %+.3f" % (n, v) for n, v in zip(NAMES, w)))
pm = lambda x: float(1 / (1 + math.exp(-float(np.array(feats(*x)) @ w))))
print("   held out 2020-26 (n %d): log loss close %.4f   fitted read %.4f" % (len(te), statistics.mean(ll(x[1]["pc"], x[1]["won"]) for x in te), statistics.mean(ll(pm(x), x[1]["won"]) for x in te)))
for th in (.02, .04, .06):
    rows = []
    for f, a, b in te:
        p = pm((f, a, b))
        if p - 1 / a["mid"] >= th: rows.append((f, a, b))
        if (1 - p) - 1 / b["mid"] >= th: rows.append((f, b, a))
    show("held out: fitted read %d+ pts over what the MID price needs" % (100 * th), rows)

print("\n== S5. THE ANGLES - a fact known before the fight, the flagged side against its closing price")
A = lambda cond: [x for x in S if cond(*x)]
ok = lambda v: v is not None
three("older by 5+ years", A(lambda f, a, b: ok(a["age"]) and ok(b["age"]) and a["age"] - b["age"] >= 5), 2000)
three("younger by 5+ years", A(lambda f, a, b: ok(a["age"]) and ok(b["age"]) and b["age"] - a["age"] >= 5), 2000)
three("35 or older", A(lambda f, a, b: ok(a["age"]) and a["age"] >= 35), 2000)
three("35 or older against a man under 30", A(lambda f, a, b: ok(a["age"]) and ok(b["age"]) and a["age"] >= 35 and b["age"] < 30), 2000)
three("38 or older", A(lambda f, a, b: ok(a["age"]) and a["age"] >= 38))
three("under 25", A(lambda f, a, b: ok(a["age"]) and a["age"] < 25))
three("reach edge 8+ cm", A(lambda f, a, b: ok(a["reach"]) and ok(b["reach"]) and a["reach"] - b["reach"] >= 8))
three("reach edge 13+ cm", A(lambda f, a, b: ok(a["reach"]) and ok(b["reach"]) and a["reach"] - b["reach"] >= 13))
three("taller by 8+ cm", A(lambda f, a, b: ok(a["height"]) and ok(b["height"]) and a["height"] - b["height"] >= 8))
three("southpaw against an orthodox man", A(lambda f, a, b: a["stance"] == "Southpaw" and b["stance"] == "Orthodox"))
three("switch stance", A(lambda f, a, b: a["stance"] == "Switch" and b["stance"] != "Switch"))
three("layoff a year or more (opponent under a year)", A(lambda f, a, b: ok(a["lay"]) and a["lay"] >= 365 and ok(b["lay"]) and b["lay"] < 365), 2000)
three("layoff 18+ months", A(lambda f, a, b: ok(a["lay"]) and a["lay"] >= 540))
three("back inside 45 days", A(lambda f, a, b: ok(a["lay"]) and a["lay"] <= 45))
three("UFC debut against a man with 3+ UFC fights", A(lambda f, a, b: a["n"] == 0 and b["n"] >= 3), 2000)
three("3+ UFC fights against a debut", A(lambda f, a, b: b["n"] == 0 and a["n"] >= 3))
three("both in their UFC debut - the opening favorite", A(lambda f, a, b: a["n"] == 0 and b["n"] == 0 and a["po"] > .5))
three("10+ UFC fights against a man with 2 or fewer", A(lambda f, a, b: a["n"] >= 10 and b["n"] <= 2))
three("off a loss (opponent off a win)", A(lambda f, a, b: a["res"] == "L" and b["res"] == "W"))
three("off a KO / TKO loss", A(lambda f, a, b: a["lossko"]), 2000)
three("off a KO / TKO loss, back inside 150 days", A(lambda f, a, b: a["lossko"] and ok(a["lay"]) and a["lay"] <= 150))
three("knocked out 2+ times in the UFC before", A(lambda f, a, b: a["kol"] >= 2 and b["kol"] < 2))
three("lost 2+ straight", A(lambda f, a, b: a["streak"] <= -2))
three("won 3+ straight (opponent not)", A(lambda f, a, b: a["streak"] >= 3 and b["streak"] < 3))
three("won 5+ straight", A(lambda f, a, b: a["streak"] >= 5))
mv_up = lambda f, a: a["pdiv"] and f["div"] and a["pdiv"] in fl.LBS and f["div"] in fl.LBS and fl.LBS[f["div"]] > fl.LBS[a["pdiv"]]
mv_dn = lambda f, a: a["pdiv"] and f["div"] and a["pdiv"] in fl.LBS and f["div"] in fl.LBS and fl.LBS[f["div"]] < fl.LBS[a["pdiv"]]
three("moved UP a weight class since the last fight", A(lambda f, a, b: mv_up(f, a) and not mv_up(f, b)))
three("moved DOWN a weight class since the last fight", A(lambda f, a, b: mv_dn(f, a) and not mv_dn(f, b)))
three("title fight", A(lambda f, a, b: f["title"]))
three("the champion defending", A(lambda f, a, b: f["title"] and a["champ"]))
three("5-round fight that is not for a title", A(lambda f, a, b: f["rounds"] == 5 and not f["title"]))
three("main event", A(lambda f, a, b: f["pos"] == 1))
three("the first two fights of the card", A(lambda f, a, b: f["pos"] >= 11))
three("women's fight", A(lambda f, a, b: f["women"]))
three("heavyweight", A(lambda f, a, b: f["div"] == "heavyweight"))
three("flyweight / bantamweight (men)", A(lambda f, a, b: f["div"] in ("flyweight", "bantamweight")))
fin_rate = lambda a: (a["fin"] / (a["fin"] + a["dec_w"])) if (a["fin"] + a["dec_w"]) >= 3 else None
three("a finisher (3+ UFC wins, 2/3+ by stoppage) vs a decision man (1/3 or less)", A(lambda f, a, b: ok(fin_rate(a)) and ok(fin_rate(b)) and fin_rate(a) >= .667 and fin_rate(b) <= .334))
three("a decision man vs a finisher", A(lambda f, a, b: ok(fin_rate(a)) and ok(fin_rate(b)) and fin_rate(b) >= .667 and fin_rate(a) <= .334))
sig = lambda a: (a["sigl"] - a["absorbed"]) / (a["secs"] / 60) if a["secs"] >= 900 else None
three("out-lands opponents by 1.5+ sig. strikes a minute MORE than the other man does", A(lambda f, a, b: ok(sig(a)) and ok(sig(b)) and sig(a) - sig(b) >= 1.5))
td = lambda a: a["tdl"] / (a["secs"] / 900) if a["secs"] >= 900 else None
three("the wrestler: 2+ more takedowns per 15 min than the other man", A(lambda f, a, b: ok(td(a)) and ok(td(b)) and td(a) - td(b) >= 2))
three("ranked against an unranked man", A(lambda f, a, b: ok(a["rank"]) and not ok(b["rank"])))
three("the lower-ranked of two ranked men", A(lambda f, a, b: ok(a["rank"]) and ok(b["rank"]) and a["rank"] > b["rank"]))
three("fight outside the USA", A(lambda f, a, b: f["country"] != "USA"))
three("fight in Brazil", A(lambda f, a, b: f["country"] == "Brazil"))
three("the pandemic year, 5/2020-6/2021 (no crowd)", A(lambda f, a, b: "2020-05-01" <= f["date"] <= "2021-06-30"))
three("coming off a split-decision fight? no - the opening favorite that DRIFTED 5+ pts yet stayed the favorite", A(lambda f, a, b: a["po"] > .5 and a["pc"] > .5 and a["po"] - a["pc"] >= .05))

print("\n== S6. HOW FIGHTS END (base rates - no historical prop prices in the nlbair file)")
D = [f for f in F if f["fin"] in ("decision", "ko_tko", "submission")]
def rate(t, rows):
    n = len(rows)
    if n:
        print("   %-44s n=%5d  decision %4.1f%%  KO/TKO %4.1f%%  submission %4.1f%%" % (t, n, 100 * sum(f["fin"] == "decision" for f in rows) / n,
              100 * sum(f["fin"] == "ko_tko" for f in rows) / n, 100 * sum(f["fin"] == "submission" for f in rows) / n))
rate("all", D); rate("13-19", [f for f in D if f["date"] < fl.SPLIT]); rate("20-26", [f for f in D if f["date"] >= fl.SPLIT])
for dv in ("heavyweight", "lightheavyweight", "middleweight", "welterweight", "lightweight", "featherweight", "bantamweight", "flyweight", "womensbantamweight", "womensflyweight", "womensstrawweight"):
    rate(dv, [f for f in D if f["div"] == dv])
rate("3 rounds", [f for f in D if f["rounds"] == 3]); rate("5 rounds", [f for f in D if f["rounds"] == 5])
for lo, hi in ((.5, .6), (.6, .7), (.7, .8), (.8, 1.01)):
    rate("the favorite at %d-%d%% (close)" % (100 * lo, 100 * hi), [f for f in D if f["odds"] and lo <= max(s["pc"] for s in f["sides"]) < hi])
print("   who wins a decision: the favorite wins %.1f%% of fights that go to the judges, %.1f%% of fights that end early" % (
    100 * statistics.mean((s["won"]) for f in P if f["fin"] == "decision" for s in f["sides"] if s["pc"] > .5),
    100 * statistics.mean((s["won"]) for f in P if f["fin"] in ("ko_tko", "submission") for s in f["sides"] if s["pc"] > .5)))
print("   split decisions: the favorite wins %.1f%% (n %d)" % (100 * statistics.mean(s["won"] for f in P if f["split"] for s in f["sides"] if s["pc"] > .5), sum(1 for f in P if f["split"])))

print("\nCELLS READ IN THIS FILE: %d" % CELLS[0])
