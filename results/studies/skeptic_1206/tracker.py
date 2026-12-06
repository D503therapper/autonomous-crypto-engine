"""THE SKEPTIC'S AUDIT, part 2: the tracker tags (every candidate the engine logged, bet or not) against the close.
Run from the repo root:  python3 results/studies/skeptic_1206/tracker.py > results/studies/skeptic_1206/tracker.out"""
import csv, glob, json, math, re, collections, random
from datetime import datetime

D = "data/sports/"
random.seed(1206)


def dec(o):
    o = float(o)
    return 1 + (o / 100 if o > 0 else 100 / -o)


def imp(o):
    return 1 / dec(o)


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

# ---- is the file's "close" a real close? how long before the start was the price last read
gaps = []
for g in GAMES.values():
    if g["start"] >= "2026-10-01" and g["status"] == "final" and g.get("odds_time"):
        try:
            a = datetime.strptime(g["start"][:16], "%Y-%m-%dT%H:%M"); b = datetime.strptime(g["odds_time"][:16], "%Y-%m-%dT%H:%M")
            gaps.append((a - b).total_seconds() / 3600)
        except ValueError:
            pass
gaps.sort()
if gaps:
    print("THE CLOSE: hours between the last price read and the start, finals since 10/1: n %d, median %.1f, 75th %.1f, 90th %.1f, share inside 2h %.0f%%, share 6h+ %.0f%%"
          % (len(gaps), gaps[len(gaps) // 2], gaps[int(len(gaps) * .75)], gaps[int(len(gaps) * .9)], 100 * sum(x <= 2 for x in gaps) / len(gaps), 100 * sum(x >= 6 for x in gaps) / len(gaps)))

T = json.load(open(D + "lead_tracker.json"))
src = open("sports_leads.py").read() + open("sports.py").read()
tag = collections.defaultdict(lambda: {"n": 0, "w": 0, "e": 0.0, "var": 0.0, "units": 0.0, "first": "9999", "spread": 0, "ne": 0, "we": 0})
allml = {"n": 0, "w": 0, "e": 0.0, "var": 0.0}
for r in T:
    g = GAMES.get(r["game_id"])
    if not g or g["status"] != "final":
        continue
    hs, as_ = num(g["home_score"]), num(g["away_score"])
    if hs is None or as_ is None:
        continue
    o = r.get("odds") or 100
    p = None
    if r.get("market") == "spread":
        if r.get("line") is None:
            continue
        m = (hs - as_ if r["side"] == "home" else as_ - hs) + float(r["line"])
        if m == 0:
            continue
        won, p, spread = m > 0, 0.5, 1
    else:
        if hs == as_:
            continue
        won, spread = (hs > as_) == (r["side"] == "home"), 0
        a, b = num(g["ml_home"]), num(g["ml_away"])
        if a and b:
            mine, opp = (a, b) if r["side"] == "home" else (b, a)
            p = imp(mine) / (imp(mine) + imp(opp))
            allml["n"] += 1; allml["w"] += won; allml["e"] += p; allml["var"] += p * (1 - p)
    net = (dec(o) - 1) if won else -1.0
    for t in r["tags"]:
        x = tag[t]
        x["n"] += 1; x["w"] += won; x["units"] += net; x["spread"] += spread
        x["first"] = min(x["first"], r["day"])
        if p is not None:
            x["ne"] += 1; x["we"] += won; x["e"] += p; x["var"] += p * (1 - p)
print("SANITY: every tracked moneyline row against the no-vig close: %d rows, won %d, the close expected %.1f, z %+.2f"
      % (allml["n"], allml["w"], allml["e"], (allml["w"] - allml["e"]) / math.sqrt(allml["var"])))


def want(t):
    """What the study behind the tag said: -1 = this side LOSES to its price (a fade / a -N weight's judge), +1 = it wins,
    0 = a control / a judge with no stated direction."""
    s = t.lower()
    if "(fade)" in s or "the -1's judge" in s or "taken back" in s or "weighed down" in s:
        return -1
    if ("control" in s or "judge" in s or "score 0-6" in s or "the cut's record" in s or "no studied weight" in s
            or s in ("70%+ of tickets", "money 10+ over tickets", "reverse line move to it")):
        return 0                                              # (market-watch tags and controls: no stated direction)
    return 1


rows = []
for t, x in tag.items():
    if x["ne"] < 1:
        continue
    z = (x["we"] - x["e"]) / math.sqrt(x["var"]) if x["var"] else 0
    rows.append((t, x, z, want(t)))
print("\ntags logged: %d; with any graded row: %d" % (len(tag), len(rows)))
for lo in (20, 30, 50, 100):
    rr = [r for r in rows if r[1]["ne"] >= lo and r[3] != 0]
    right = sum((r[2] > 0) == (r[3] > 0) for r in rr)
    sig = sum(abs(r[2]) >= 1.64 and (r[2] > 0) == (r[3] > 0) for r in rr)
    sigw = sum(abs(r[2]) >= 1.64 and (r[2] > 0) != (r[3] > 0) for r in rr)
    pooled_num = sum(r[3] * (r[1]["we"] - r[1]["e"]) for r in rr)
    pooled_den = math.sqrt(sum(r[1]["var"] for r in rr)) or 1
    print("tags with %3d+ graded rows and a stated direction: %3d | running the way the study said: %3d (%.0f%%) | clearly right (z 1.64+): %d | clearly wrong: %d | pooled z in the studies' direction %+.2f"
          % (lo, len(rr), right, 100 * right / max(1, len(rr)), sig, sigw, pooled_num / pooled_den))
zz = [r[2] for r in rows if r[1]["ne"] >= 30]
mean = sum(zz) / len(zz)
print("THE SPREAD OF THE z SCORES across the %d tags with 30+ rows: standard deviation %.2f (pure noise = 1.00), share beyond +/-1.64: %.0f%% (pure noise = 10%%)"
      % (len(zz), math.sqrt(sum((z - mean) ** 2 for z in zz) / (len(zz) - 1)), 100 * sum(abs(z) >= 1.64 for z in zz) / len(zz)))
# the same, daily-study era only (a tag first logged from 11/15 on)
for era, sel in (("first logged before 11/15", lambda x: x["first"] < "2026-11-15"), ("first logged 11/15 on (the daily-studies era)", lambda x: x["first"] >= "2026-11-15")):
    for lo in (20, 30):
        rr = [r for r in rows if r[1]["ne"] >= lo and r[3] != 0 and sel(r[1])]
        right = sum((r[2] > 0) == (r[3] > 0) for r in rr)
        pooled_num = sum(r[3] * (r[1]["we"] - r[1]["e"]) for r in rr)
        pooled_den = math.sqrt(sum(r[1]["var"] for r in rr)) or 1
        print("  %-48s %2d+ rows: %3d tags, %3d the study's way (%.0f%%), pooled z %+.2f" % (era, lo, len(rr), right, 100 * right / max(1, len(rr)), pooled_num / pooled_den))
print("  all tags by era:", collections.Counter("before 11/15" if x["first"] < "2026-11-15" else "11/15 on" for x in tag.values()))
print("  tags by graded rows:", collections.Counter("0-9" if x["n"] < 10 else "10-29" if x["n"] < 30 else "30-49" if x["n"] < 50 else "50-99" if x["n"] < 100 else "100+" for x in tag.values()))

print("\nEVERY TAG WITH 30+ GRADED ROWS (moneyline: won vs what the no-vig close expected; spread: covered vs half) - want: -1 the study said it loses, +1 wins")
print("%-4s %-5s %4s %4s %7s %6s %7s %-10s %s" % ("want", "ok?", "n", "won", "expect", "z", "ROI", "first", "tag"))
for t, x, z, wnt in sorted(rows, key=lambda r: -r[1]["ne"]):
    if x["ne"] < 30:
        continue
    ok = "-" if wnt == 0 else ("yes" if (z > 0) == (wnt > 0) else "NO")
    print("%+4d %-5s %4d %4d %7.1f %+6.2f %+6.1f%% %-10s %s%s" % (wnt, ok, x["ne"], x["we"], x["e"], z, 100 * x["units"] / x["n"], x["first"], t[:110], "  [spread]" if x["spread"] else ""))

# ---- the wired weights: dated switches in the engine
froms = sorted(set(re.findall(r"^([A-Z][A-Z0-9_]*_FROM)\s*=", open("sports.py").read(), re.M)))
print("\ndated rule switches (*_FROM) in sports.py: %d; in sports_early.py: %d; tag constants in sports_leads.py: %d"
      % (len(froms), len(set(re.findall(r"^([A-Z][A-Z0-9_]*_FROM)\s*=", open("sports_early.py").read(), re.M))),
         len(set(re.findall(r"^([A-Z][A-Z0-9_]*_TAG)\s*=", open("sports_leads.py").read(), re.M)))))
print("daily study folders:", len(glob.glob("results/studies/daily_*")), "| all study folders:", len(glob.glob("results/studies/*/")))
# judge tags of BUILT weights
print("\nTHE BUILT WEIGHTS' OWN JUDGES (a tag that says 'judge' / is named as a built weight's record):")
for t, x, z, wnt in sorted(rows, key=lambda r: -r[1]["ne"]):
    if "judge" in t.lower():
        print("  n %3d  won %3d  expect %5.1f  z %+5.2f  ROI %+6.1f%%  %s" % (x["ne"], x["we"], x["e"], z, 100 * x["units"] / max(1, x["n"]), t[:120]))
