"""12/14 - THE WEEKLY SIZING + EDGES REVIEW - S5: THE ⛰️ ALTITUDE OVER - IS 1u RIGHT? (read only)
The rule re-built on fifteen_1112/lib.table WITH THIS SEASON'S GAMES IN (what the 11/12 sizing study could not see:
24 rule games of 2026-27), then the questions a size has to answer:
  (1) the rule at the close, this season in - both halves, seasons, a point / 1.5 worse;
  (2) the live 22: the number we took against the close, the record at OUR number and at the CLOSE on the same games,
      and the rule games of this season we did NOT bet;
  (3) is 11-11 a surprise? - the chance of it at the study's win rate, at a coin, and what the two together say;
  (4) the DAY: how many a day, does a day's games move together (the 0-6 of 12/5), the worst day and the worst stretch
      BY DAY at 1u and ½u, a cap of 2 / 3 a day;
  (5) the size: a quarter of Kelly with the live bets in, on the low end;
  (6) what ½u would have to be justified by - the same standing bar a bigger size answers.
Usage: python results/studies/weekly_1214/s5_alt.py > results/studies/weekly_1214/s5_alt.out"""
import json
import math
import os
import random
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "fifteen_1112"))
import lib as L  # noqa: E402

G = [g for g in L.table("ncaab", fresh=True) if L.reg(g) and g["tot"] is not None]


def fill(f):
    n = f["n"]
    if n >= 5:
        return f["pf"], f["pa"]
    pv = f.get("prev")
    if not pv or pv["n"] < 10:
        return None
    return (f.get("pf", 0) * n + (5 - n) * pv["pf"]) / 5, (f.get("pa", 0) * n + (5 - n) * pv["pa"]) / 5


def read(g):
    h, a = fill(g["H"]), fill(g["A"])
    if not h or not a:
        return None
    return (h[0] + a[1] + a[0] + h[1]) / 2


rule = []
for g in G:
    if g["neutral"] or (g["elev"] or 0) < 1400:
        continue
    if (g["ovo"] or -110) < -130:
        continue
    r = read(g)
    if r is None or r - g["tot"] < -3:
        continue
    rule.append(g)

print("==== (1) THE RULE AT THE CLOSE, THIS SEASON IN (season 26 = 2026-27, to 12/13)")
c = L.cell("altitude over, the 11/11 rule", [(g["season"], L.tot(g, "over")) for g in rule])
L.cell("  the over, the close + 1 point against us", [(g["season"], L.tot(g, "over", -1)) for g in rule])
L.cell("  the over, the close + 1.5 against us", [(g["season"], L.tot(g, "over", -1.5)) for g in rule])
L.cell("  November-December only", [(g["season"], L.tot(g, "over")) for g in rule if g["start"][5:7] in ("11", "12")])
L.cell("  this season only", [(g["season"], L.tot(g, "over")) for g in rule if g["season"] == max(x["season"] for x in rule)])
ps = [p for _, p in c["bets"]]
W, Lo = sum(1 for p in ps if p > 0), sum(1 for p in ps if p < 0)

print("\n==== (2) THE LIVE PLAYS - our number against the close")
by_id = {g["id"]: g for g in L.table("ncaab")}
ep = json.load(open(os.path.join(REPO, "data", "sports", "early.json")))["picks"]
ep = list(ep.values()) if isinstance(ep, dict) else ep
live = [p for p in ep if p.get("spot") == "alt_over" and p.get("result") in ("won", "lost") and not p.get("pulled")]
live.sort(key=lambda p: p["start"])


def pt(iso):
    return (datetime.strptime(iso[:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc) - timedelta(hours=8)).strftime("%Y-%m-%d")


def dec(o):
    return 1 + (o / 100 if o > 0 else 100 / -o)


n_at_close = [0, 0, 0]
net_u = net_close = 0.0
mv = []
bet_ids = set()
for p in live:
    gid = p["game_id"] if p["game_id"] in by_id else p["game_id"].split(":")[1]
    bet_ids.add(gid)
    g = by_id.get(gid)
    pts = (g["hs"] + g["as"]) if g else None
    cl = g["tot"] if g else p.get("close")
    o = p.get("odds") or -110
    net = p["units"] * (dec(o) - 1) if p["result"] == "won" else -p["units"]
    net_u += net
    at_close = None
    if pts is not None and cl is not None:
        at_close = "W" if pts > cl else "L" if pts < cl else "P"
        n_at_close["WLP".index(at_close)] += 1
        net_close += (dec(g["ovo"] or -110) - 1) if at_close == "W" else -1 if at_close == "L" else 0
        mv.append(cl - p["line"])
    hrs = None
    try:
        hrs = (datetime.strptime(p["start"][:16], "%Y-%m-%dT%H:%M") - datetime.strptime(p["posted"][:16], "%Y-%m-%dT%H:%M")).total_seconds() / 3600
    except (KeyError, ValueError, TypeError):
        pass
    print(f"  {pt(p['start'])} {p['opp'][:30]:30s} over {p['line']:5.1f} {o:+4d} {p['units']:g}u {p['result']:4s} | pts {pts} ({(pts - p['line']) if pts is not None else 0:+5.1f}) | close {cl} ({(cl - p['line']) if cl is not None else 0:+4.1f}) at the close {at_close}"
          f" | posted {hrs:.0f}h before" if hrs is not None else "")
w = sum(p["result"] == "won" for p in live)
print(f"  LIVE: {w}-{len(live) - w}, {net_u:+.2f}u on {sum(p['units'] for p in live):g}u | the same games at the CLOSE: {n_at_close[0]}-{n_at_close[1]} (push {n_at_close[2]}), {net_close:+.2f}u flat")
if mv:
    print(f"  the close against our number: up (our way) {sum(1 for m in mv if m > 0)}, the same {sum(1 for m in mv if m == 0)}, down {sum(1 for m in mv if m < 0)}; average {sum(mv) / len(mv):+.2f} points, median {sorted(mv)[len(mv) // 2]:+.1f}")
cur = max(x["season"] for x in rule)
first = min(pt(p["start"]) for p in live)
miss = [g for g in rule if g["season"] == cur and g["id"] not in bet_ids]
print(f"  the rule's games this season at the close: {sum(1 for g in rule if g['season'] == cur)}; not bet by us: {len(miss)}")
for g in miss:
    d = pt(g["start"])
    r = L.tot(g, "over")
    print(f"     {d} {g['an'][:16]:16s} @ {g['hn'][:16]:16s} close {g['tot']} pts {g['hs'] + g['as']} {'W' if r > 0 else 'L' if r < 0 else 'P'} {'(before the first live play)' if d < first else ''}")
since = [g for g in rule if g["season"] == cur and pt(g["start"]) >= first]
sw = sum(1 for g in since if L.tot(g, "over") > 0)
sl = sum(1 for g in since if L.tot(g, "over") < 0)
print(f"  the rule at the close since our first live play ({first}): {sw}-{sl}")

print("\n==== (3) IS 11-11 A SURPRISE?")


def binom_le(k, n, p):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))


n_l, k_l = len(live), w
p_study = W / (W + Lo)
for nm, p in ((f"the study's rate with this season in ({100 * p_study:.1f}%)", p_study), ("the break-even rate at -110 (52.4%)", 0.5238), ("a coin (50%)", 0.5)):
    print(f"  {k_l} or fewer wins of {n_l} if the true rate is {nm}: {100 * binom_le(k_l, n_l, p):.1f}%")
lr = (p_study ** k_l * (1 - p_study) ** (n_l - k_l)) / (0.5238 ** k_l * (1 - 0.5238) ** (n_l - k_l))
print(f"  how much more likely is {k_l}-{n_l - k_l} under 'no edge' than under the study's rate: x{1 / lr:.2f} (a 22-bet sample moves the odds by that and no more)")
print(f"  the study + the live bets at our numbers: {W + k_l}-{Lo + n_l - k_l} = {100 * (W + k_l) / (W + Lo + n_l):.1f}% (the live games are inside the study's count at the close; added here only to show the size of 19 against {W + Lo})")
# the 1.2% shooting night: how often does the rule have a 30-bet stretch as bad as 11-11's pace
seq = [1 if p > 0 else 0 for p in ps if p != 0]
worse = sum(1 for i in range(len(seq) - n_l + 1) if sum(seq[i:i + n_l]) <= k_l)
print(f"  in the rule's own history: {worse} of {len(seq) - n_l + 1} runs of {n_l} games in a row won {k_l} or fewer ({100 * worse / (len(seq) - n_l + 1):.1f}%)")

print("\n==== (4) THE DAY - how many a day, do a day's games move together")
day = defaultdict(list)
for g in rule:
    day[(g["season"], pt(g["start"]))].append(L.tot(g, "over"))
cnt = defaultdict(int)
for v in day.values():
    cnt[min(len(v), 6)] += 1
print("  plays a day (the close): " + ", ".join(f"{k}{'+' if k == 6 else ''}: {cnt[k]} days" for k in sorted(cnt)))
for lo, hi in ((1, 1), (2, 2), (3, 3), (4, 5), (6, 99)):
    vs = [x for v in day.values() if lo <= len(v) <= hi for x in v]
    if vs:
        ww, ll = sum(1 for x in vs if x > 0), sum(1 for x in vs if x < 0)
        print(f"  games on a day with {lo}{'-' + str(hi) if hi != lo and hi < 99 else '+' if hi == 99 else ''} plays: {ww}-{ll} {100 * ww / (ww + ll):.1f}% won, {100 * sum(vs) / len(vs):+.1f}%")
# correlation inside a day: the variance of the day's win count against independent games
big = [v for v in day.values() if len(v) >= 3]
obs = sum((sum(1 for x in v if x > 0) - p_study * len(v)) ** 2 for v in big)
exp = sum(len(v) * p_study * (1 - p_study) for v in big)
print(f"  days with 3+ plays ({len(big)}): the spread of the day's wins is x{obs / exp:.2f} of what independent games give (1.00 = no day effect)")
sweeps = sum(1 for v in day.values() if len(v) >= 4 and all(x < 0 for x in v))
print(f"  days with 4+ plays that lost every one: {sweeps} of {sum(1 for v in day.values() if len(v) >= 4)}; days with 5+ that went 0-5 or worse: {sum(1 for v in day.values() if len(v) >= 5 and sum(1 for x in v if x > 0) == 0)} of {sum(1 for v in day.values() if len(v) >= 5)}")


def by_day(size, cap=None, seed=7):
    rnd = random.Random(seed)
    per = []
    for k in sorted(day):
        v = day[k]
        if cap and len(v) > cap:
            v = rnd.sample(v, cap)
        per.append((k[0], size * sum(v), size * len(v)))
    net = sum(x[1] for x in per)
    risk = sum(x[2] for x in per)
    peak = dd = run = 0.0
    for _, x, _ in per:
        run += x
        peak = max(peak, run)
        dd = min(dd, run - peak)
    seas = defaultdict(float)
    for s, x, _ in per:
        seas[s] += x
    full = [v for s, v in seas.items() if s != cur]
    return net, risk, dd, min(x[1] for x in per), min(full), len(seas)


yrs = len({g["season"] for g in rule}) - 1 + 0.25
for nm, size, cap in (("1u, every play (today)", 1.0, None), ("½u, every play", 0.5, None), ("1u, at most 3 a day", 1.0, 3), ("1u, at most 2 a day", 1.0, 2),
                      ("1u the first 2 of a day, ½u the rest", None, None)):
    if size is None:
        per = []
        for k in sorted(day):
            v = day[k]
            per.append(sum(v[:2]) + 0.5 * sum(v[2:]))
        net = sum(per)
        risk = sum(min(len(v), 2) + 0.5 * max(0, len(v) - 2) for v in day.values())
        peak = dd = run = 0.0
        for x in per:
            run += x
            peak = max(peak, run)
            dd = min(dd, run - peak)
        print(f"  {nm:40s} {net / yrs:+6.1f}u a season ({net:+6.1f}u on {risk:6.1f}u, {100 * net / risk:+.1f}%) | worst stretch by day {dd:+5.1f}u | worst day {min(per):+.1f}u")
        continue
    net, risk, dd, wd, ws, ns = by_day(size, cap)
    print(f"  {nm:40s} {net / yrs:+6.1f}u a season ({net:+6.1f}u on {risk:6.1f}u, {100 * net / risk:+.1f}%) | worst stretch by day {dd:+5.1f}u | worst day {wd:+.1f}u | worst full season {ws:+.1f}u")

print("\n==== (5) THE SIZE - a quarter of Kelly (1u = 1% of the roll), the average win 0.909")
b = 0.909
for nm, k, n in (("the study, this season in", W, W + Lo), ("... with the live 22 counted a second time at our numbers (the hard way)", W + k_l, W + Lo + n_l)):
    p = k / n
    se = math.sqrt(p * (1 - p) / n)
    for z, lab in ((0, "the rate itself"), (1, "one standard error low"), (1.645, "the 5% low end"), (2, "two standard errors low")):
        q = p - z * se
        f = (q * b - (1 - q)) / b
        print(f"  {nm[:44]:44s} {lab:24s} {100 * q:.1f}% -> a quarter of Kelly {25 * f:.2f}u")
half1 = [x for g, x in zip(rule, ps) if g["season"] <= 2021]
half2 = [x for g, x in zip(rule, ps) if g["season"] >= 2022]
for nm, v in (("train 2018-21", half1), ("held 2022-26", half2)):
    ww, ll = sum(1 for x in v if x > 0), sum(1 for x in v if x < 0)
    p = ww / (ww + ll)
    se = math.sqrt(p * (1 - p) / (ww + ll))
    q = p - 1.645 * se
    print(f"  {nm}: {ww}-{ll} {100 * p:.1f}% -> a quarter of Kelly {25 * (p * b - (1 - p)) / b:.2f}u, on its 5% low end {25 * (q * b - (1 - q)) / b:.2f}u")

print("\n==== (6) WHAT WOULD ½u STAND ON?")
low = [L.tot(g, "over") for g in G if not g["neutral"] and (g["elev"] or 0) < 900]
print(f"  placebo: a random {len(ps)} low-ground home overs as good as the rule: {L.placebo(low, len(ps), sum(ps) / len(ps), k=2000)} of 2,000")
print(f"  the rule a point worse than the close: see (1); the live number is the close {sum(mv) / len(mv):+.2f} points on average (our way)")
print("  a smaller size is earned the way a bigger one is: a held-out record that says the bet is worse than its size.")
print(f"  the held-out record says the opposite; the live record is {k_l}-{n_l - k_l} - {100 * binom_le(k_l, n_l, p_study):.0f}% likely if the rule is exactly as good as its study.")

print("\n==== (7) THE JUDGE AT 50 (off under -5% on the units = 24 wins or fewer of 50 at about -110) FROM 11-11")
need = 24 - k_l
rest = 50 - n_l
for nm, p in ((f"the study's rate ({100 * p_study:.1f}%)", p_study), ("no edge (52.4% to break even is not reached: a coin)", 0.5)):
    print(f"  the chance the judge turns it OFF at 50 if the true rate is {nm}: {100 * binom_le(need, rest, p):.0f}% ({need} or fewer of the next {rest})")
for nm, p in (("the study's rate", p_study), ("a coin", 0.5)):
    ev = rest * (p * b - (1 - p))
    sd = math.sqrt(rest * p * (1 - p)) * (1 + b)
    print(f"  the next {rest} plays if the true rate is {nm}: at 1u {ev:+.1f}u (+/- {sd:.1f}u one standard deviation), at ½u {ev / 2:+.1f}u (+/- {sd / 2:.1f}u)")
