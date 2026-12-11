"""12/11 fights study - BOXING. No public boxing price history was found (README section 1), so nothing here is against
a price: it is what results alone say. File: Open Boxing's world-title-bout archive as carried by Mykeil-tzul/ringrank
@a468eefb (data/bouts.csv - world title bouts only, 1912 -> today; a non-title fight is NOT in it).
FIGHTS_CACHE=... python study_boxing.py > study_boxing.out"""
import collections, csv, math, os, statistics
CACHE = os.environ.get("FIGHTS_CACHE", "/tmp/fights_cache")
B = [r for r in csv.DictReader(open(os.path.join(CACHE, "ringrank/data/bouts.csv"), encoding="utf-8")) if r["status"] == "FINISHED" and r["date"] <= "2026-12-10"]
B.sort(key=lambda r: r["date"])
print("world title bouts finished to 12/10/2026: %d (%s .. %s); since 2000: %d; heavyweight since 2000: %d" % (
    len(B), B[0]["date"], B[-1]["date"], sum(r["date"] >= "2000" for r in B), sum(r["date"] >= "2000" and r["weight_class"] == "Heavyweight" for r in B)))
print("results:", collections.Counter(r["winner"] for r in B).most_common(), "\nmethods since 2000:", collections.Counter(r["method_of_victory"] for r in B if r["date"] >= "2000").most_common(12))

key = lambda r, s: r["boxer_%s_champion_id" % s] or ("n:" + r["boxer_%s_name" % s])
def run(K, since="1990"):
    elo = collections.defaultdict(lambda: 1500.0); n = collections.Counter(); last = {}; rows = []
    for r in B:
        a, b = key(r, "a"), key(r, "b")
        pa = 1 / (1 + 10 ** ((elo[b] - elo[a]) / 400))
        w = {"BOXER A": 1.0, "BOXER B": 0.0}.get(r["winner"], 0.5)
        if r["date"] >= since:
            rows.append(dict(r=r, pa=pa, w=w, na=n[a], nb=n[b], ea=elo[a], eb=elo[b], la=last.get(a), lb=last.get(b)))
        elo[a] += K * (w - pa); elo[b] -= K * (w - pa); n[a] += 1; n[b] += 1; last[a] = r; last[b] = r
    return rows, elo, n
print("\n== B1. A RATING ON TITLE BOUTS ONLY (Elo, walk-forward) - how well does it call title fights? (decided bouts since 2000, both men 2+ title bouts before)")
for K in (16, 24, 32, 48):
    rows, _, _ = run(K)
    d = [x for x in rows if x["w"] != .5 and x["r"]["date"] >= "2000" and x["na"] >= 2 and x["nb"] >= 2]
    ll = statistics.mean(-(math.log(x["pa"]) if x["w"] else math.log(1 - x["pa"])) for x in d)
    acc = statistics.mean((x["pa"] > .5) == (x["w"] == 1) for x in d)
    print("   K %2d: n %d  the rated favorite won %.1f%%  log loss %.4f (a coin 0.6931)" % (K, len(d), 100 * acc, ll))
rows, elo, n = run(32)
d = [x for x in rows if x["w"] != .5 and x["r"]["date"] >= "2000" and x["na"] >= 2 and x["nb"] >= 2]
print("   calibration (K 32) - the rating's favorite by its own number:")
for lo, hi in ((.5, .55), (.55, .6), (.6, .65), (.65, .7), (.7, .8), (.8, 1.01)):
    z = [(max(x["pa"], 1 - x["pa"]), (x["pa"] > .5) == (x["w"] == 1)) for x in d if lo <= max(x["pa"], 1 - x["pa"]) < hi]
    if z: print("     rated %2.0f-%3.0f%%: n %4d  rating said %.1f%%  won %.1f%%" % (100 * lo, 100 * hi, len(z), 100 * statistics.mean(q[0] for q in z), 100 * statistics.mean(q[1] for q in z)))
print("   NOTE: boxer A is the champion / the A-side in this file: boxer A won %.1f%% of decided title bouts since 2000 - the belt-holder's edge a rating on title bouts alone under-reads" % (
    100 * statistics.mean(x["w"] for x in rows if x["w"] != .5 and x["r"]["date"] >= "2000")))

print("\n== B2. HOW TITLE FIGHTS END (decided bouts)")
def meth(t, z):
    z = [r for r in z if r["winner"] in ("BOXER A", "BOXER B")]
    if not z: return
    ko = sum(r["method_of_victory"] in ("KO", "TKO", "RTD") for r in z); dec = sum(r["method_of_victory"] in ("UD", "SD", "MD", "PTS", "TD") for r in z)
    print("   %-44s n %4d  stoppage %4.1f%%  decision %4.1f%%  other %4.1f%%" % (t, len(z), 100 * ko / len(z), 100 * dec / len(z), 100 * (len(z) - ko - dec) / len(z)))
meth("all divisions since 2000", [r for r in B if r["date"] >= "2000"])
meth("all divisions since 2015", [r for r in B if r["date"] >= "2015"])
for wc in ("Heavyweight", "Cruiserweight", "Light Heavyweight", "Middleweight", "Welterweight", "Lightweight", "Featherweight", "Bantamweight", "Flyweight"):
    meth(wc + " since 2000", [r for r in B if r["date"] >= "2000" and r["weight_class"] == wc])
meth("Heavyweight since 2015", [r for r in B if r["date"] >= "2015" and r["weight_class"] == "Heavyweight"])
hw = [r for r in B if r["date"] >= "2000" and r["weight_class"] == "Heavyweight" and r["winner"] in ("BOXER A", "BOXER B") and r["method_of_victory"] in ("KO", "TKO", "RTD")]
rd = collections.Counter(min(12, int(float(r["total_rounds"] or 0))) for r in hw)
print("   heavyweight title stoppages since 2000 by round: " + "  ".join("r%d %d" % (k, rd[k]) for k in sorted(rd)) + "   (rounds 1-6: %.0f%%)" % (100 * sum(v for k, v in rd.items() if k <= 6) / len(hw)))
dr = [r for r in B if r["date"] >= "2000"]; print("   draws: %.1f%% of title bouts since 2000 (heavyweight %.1f%%)" % (100 * sum(r["winner"] == "DRAW" for r in dr) / len(dr),
      100 * statistics.mean(r["winner"] == "DRAW" for r in dr if r["weight_class"] == "Heavyweight")))

print("\n== B3. SPOTS IN TITLE BOUTS (results only - a win rate, NOT against a price; the book may have all of it)")
def spot(t, cond):
    z = [(x["w"] if s == "a" else 1 - x["w"], x["pa"] if s == "a" else 1 - x["pa"]) for x in rows if x["w"] != .5 and x["r"]["date"] >= "2000" for s in ("a", "b") if cond(x, s)]
    if z: print("   %-66s n %4d  won %.1f%%  (the rating expected %.1f%%)" % (t, len(z), 100 * statistics.mean(q[0] for q in z), 100 * statistics.mean(q[1] for q in z)))
lastof = lambda x, s: x["l" + s]
def lost_last(x, s):
    l = lastof(x, s)
    if not l: return None
    me = key(x["r"], s); wa = key(l, "a") == me
    return (l["winner"] == "BOXER B") if wa else (l["winner"] == "BOXER A")
def ko_last(x, s): return bool(lost_last(x, s)) and lastof(x, s)["method_of_victory"] in ("KO", "TKO", "RTD")
days = lambda x, s: (__import__("datetime").date.fromisoformat(x["r"]["date"]) - __import__("datetime").date.fromisoformat(lastof(x, s)["date"])).days if lastof(x, s) else None
o = lambda s: "b" if s == "a" else "a"
spot("lost his last title bout (other man did not)", lambda x, s: lost_last(x, s) and lost_last(x, o(s)) is False)
spot("stopped in his last title bout (other man did not lose his)", lambda x, s: ko_last(x, s) and lost_last(x, o(s)) is False)
spot("both lost their last title bout - the higher-rated man", lambda x, s: lost_last(x, s) and lost_last(x, o(s)) and x["e" + s] > x["e" + o(s)])
spot("2+ years since his last title bout (other man under 1 year)", lambda x, s: (days(x, s) or 0) >= 730 and days(x, o(s)) is not None and days(x, o(s)) < 365)
spot("first title bout against a man with 5+", lambda x, s: x["n" + s] == 0 and x["n" + o(s)] >= 5)
spot("10+ title bouts against a man with 10+ (the higher-rated)", lambda x, s: x["n" + s] >= 10 and x["n" + o(s)] >= 10 and x["e" + s] > x["e" + o(s)])
spot("rematch (the two met in a title bout before) - the man who won the last one", lambda x, s: False)
# rematches
seen = {}; rm = []
for x in rows:
    a, b = key(x["r"], "a"), key(x["r"], "b"); k = tuple(sorted((a, b)))
    if k in seen and x["w"] != .5 and x["r"]["date"] >= "2000" and seen[k][1] != .5:
        prevw = seen[k][0]; rm.append(1.0 if (prevw == a) == (x["w"] == 1) else 0.0)
    if x["w"] != .5: seen[k] = (a if x["w"] == 1 else b, x["w"])
    else: seen[k] = (None, .5)
print("   %-66s n %4d  won %.1f%%" % ("title rematch: the man who won the last meeting", len(rm), 100 * statistics.mean(rm)))
hwv = [x for x in rows if x["r"]["date"] >= "2000" and x["r"]["weight_class"] == "Heavyweight" and x["w"] != .5 and x["r"]["titles"] and "vacant" in x["r"]["titles"].lower()]
print("   title 'vacant' flag in the file: %d heavyweight rows carry the word - not usable" % len(hwv))

print("\n== B4. TONIGHT: Tyson Fury vs Anthony Joshua on this rating (title bouts only, K 32)")
for nm_ in ("Tyson Fury", "Anthony Joshua", "Oleksandr Usyk", "Deontay Wilder", "Daniel Dubois"):
    ids = {key(r, s) for r in B for s in ("a", "b") if r["boxer_%s_name" % s] == nm_}
    for i in ids:
        hist = [(r["date"], r["boxer_b_name"] if key(r, "a") == i else r["boxer_a_name"], ("W" if (r["winner"] == "BOXER A") == (key(r, "a") == i) else "L") if r["winner"] != "DRAW" else "D", r["method_of_victory"], r["total_rounds"]) for r in B if i in (key(r, "a"), key(r, "b"))]
        print("   %-16s rating %.0f after %d title bouts: " % (nm_, elo[i], n[i]) + "; ".join("%s %s %s %s r%s" % h for h in hist[-8:]))
f = [key(r, s) for r in B for s in ("a", "b") if r["boxer_%s_name" % s] == "Tyson Fury"][0]; j = [key(r, s) for r in B for s in ("a", "b") if r["boxer_%s_name" % s] == "Anthony Joshua"][0]
for K in (16, 24, 32, 48):
    _, e, _ = run(K)
    print("   K %2d: Fury %.0f, Joshua %.0f -> Fury %.1f%%" % (K, e[f], e[j], 100 / (1 + 10 ** ((e[j] - e[f]) / 400))))
