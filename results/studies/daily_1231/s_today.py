"""12/31 daily studies - TEN READS off today's board and the NFL's last week (the 12/28 rigs on today's code: hockey /
the NBA nine seasons, college hoops three, football nine; nflverse's games file 1999-2026 for the NFL's final week -
27 seasons where the 10/31 read had 8). None of these cuts is in SPORTS_FINDINGS (grepped first; the README lists what
was dropped as answered). The close, flat 1u, wins against the no-vig close, halves A / B, each season, a point worse,
a price-matched placebo of 2,000. Every cell fixed before the run.
    python results/studies/daily_1231/s_today.py > results/studies/daily_1231/s_today_out.txt"""
import bisect
import csv
import math
import os
import random
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ST = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(ST))
sys.path.insert(0, os.path.join(ST, "units_1228"))
sys.path.insert(0, os.path.join(ST, "winners_1228"))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_http                            # noqa: E402
sports_http.ON[0] = False
import ulib                                   # noqa: E402
from ulib import line                         # noqa: E402

say = print
CELLS = [0]
NFLV = os.path.expanduser("/home/user/nflverse/nfldata/data/games.csv")


def cut(name, rs, pool=None):
    CELLS[0] += 1
    return line(name, rs, say, 72, pool)


def rz(r):
    return " | ".join(r.get("reasons") or [])


# ---------------- the NFL (nflverse) ----------------
def dec(o):
    o = float(o)
    return 1 + (o / 100 if o > 0 else 100 / -o)


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def ats(name, rs, split):
    """rs: [(season, covered 1 / 0 / None push)] at -110 -> a line with halves and seasons"""
    CELLS[0] += 1
    rs = [(s, c) for s, c in rs if c is not None]
    if not rs:
        say(f"  {name:72s} -")
        return

    def h(v):
        if not v:
            return "-"
        w = sum(c for _, c in v)
        n = len(v)
        return f"{w}-{n - w} {w / n * 100:.1f}% ({(w * 0.9091 - (n - w)) / n * 100:+.1f}%, z{(w - n / 2) / math.sqrt(n / 4):+.1f})"
    by = defaultdict(list)
    for s, c in rs:
        by[s].append(c)
    up = sum(1 for v in by.values() if sum(v) * 2 > len(v))
    say(f"  {name:72s} {h(rs)} | A {h([x for x in rs if x[0] < split])} | B {h([x for x in rs if x[0] >= split])} | seas over half {up}/{len(by)}")


def mlrow(name, rs, split, pool=None):
    """rs: [(season, won, dec, no-vig p)] flat 1u"""
    CELLS[0] += 1
    if not rs:
        say(f"  {name:72s} -")
        return

    def h(v):
        if not v:
            return "-"
        w = sum(x[1] for x in v)
        e = sum(x[3] for x in v)
        var = sum(x[3] * (1 - x[3]) for x in v)
        roi = sum((x[2] - 1) if x[1] else -1 for x in v) / len(v) * 100
        return f"{w} of {len(v)} against {e:.1f} (z{(w - e) / math.sqrt(var):+.1f}) {roi:+.1f}%"
    pl = ""
    if pool and len(rs) >= 20:
        rnd = random.Random(7)
        bk = defaultdict(list)
        for x in pool:
            bk[int(x[3] * 100 / 3)].append(x)
        tgt = sum(x[1] - x[3] for x in rs)
        c = 0
        for _ in range(2000):
            t = 0.0
            for x in rs:
                q = rnd.choice(bk.get(int(x[3] * 100 / 3)) or pool)
                t += q[1] - q[3]
            c += (t >= tgt) if tgt >= 0 else (t <= tgt)
        pl = f" | placebo {c}/2000"
    by = defaultdict(float)
    for x in rs:
        by[x[0]] += (x[2] - 1) if x[1] else -1
    say(f"  {name:72s} {h(rs)} | A {h([x for x in rs if x[0] < split])} | B {h([x for x in rs if x[0] >= split])} | seas up {sum(v > 0 for v in by.values())}/{len(by)}{pl}")


def nfl():
    R = [r for r in csv.DictReader(open(NFLV)) if r["game_type"] == "REG" and r["home_score"] not in ("", "NA")]
    for r in R:
        r["s"] = int(r["season"])
        r["w"] = int(r["week"])
        r["m"] = float(r["home_score"]) - float(r["away_score"])
        r["sp"] = num(r["spread_line"])                      # + = the home team lays points
        r["tl"] = num(r["total_line"])
        r["pts"] = float(r["home_score"]) + float(r["away_score"])
    last = defaultdict(int)
    for r in R:
        last[r["s"]] = max(last[r["s"]], r["w"])
    full = {s for s in last if s <= 2025}                    # 2026's last week is not played
    fin = [r for r in R if r["s"] in full and r["w"] == last[r["s"]]]
    late = [r for r in R if r["s"] in full and last[r["s"]] - 3 <= r["w"] < last[r["s"]]]
    rest = [r for r in R if r["s"] in full and r["w"] < last[r["s"]]]
    say(f"\nnflverse: {len(R)} regular-season finals 1999-2026 | the final week {len(fin)} games in {len(full)} seasons | the three weeks before it {len(late)}")

    def ou(r, side):
        if r["tl"] is None or r["pts"] == r["tl"]:
            return None
        return int((r["pts"] > r["tl"]) == (side == "over"))

    say("\n== S8. THE NFL'S FINAL WEEK, THE TOTAL (the 10/31 read of that week was sides and moneylines on 8 seasons; the total")
    say("   was never read; nflverse 1999-2025, 27 final weeks; -110 a side; A = 1999-2012, B = 2013-25) ==")
    ats("every game before the final week, the UNDER (the base)", [(r["s"], ou(r, "under")) for r in rest], 2013)
    ats("the final week, the UNDER", [(r["s"], ou(r, "under")) for r in fin], 2013)
    ats("the final week, the UNDER, a spread of 7+ (somebody is done)", [(r["s"], ou(r, "under")) for r in fin if r["sp"] is not None and abs(r["sp"]) >= 7], 2013)
    ats("the final week, the UNDER, a spread inside 3.5", [(r["s"], ou(r, "under")) for r in fin if r["sp"] is not None and abs(r["sp"]) <= 3.5], 2013)
    ats("the final week, the UNDER, outdoors", [(r["s"], ou(r, "under")) for r in fin if r["roof"] in ("outdoors", "open")], 2013)
    ats("the final week, the UNDER, a total of 44+", [(r["s"], ou(r, "under")) for r in fin if (r["tl"] or 0) >= 44], 2013)
    ats("the final week, the UNDER, a total under 40", [(r["s"], ou(r, "under")) for r in fin if r["tl"] is not None and r["tl"] < 40], 2013)
    ats("the three weeks before it, the UNDER", [(r["s"], ou(r, "under")) for r in late], 2013)

    # the first meeting of the season between the same two teams
    first = {}
    pairs = []
    for r in sorted(R, key=lambda r: (r["s"], r["w"])):
        k = (r["s"], frozenset((r["home_team"], r["away_team"])))
        if k in first:
            pairs.append((first[k], r))
        else:
            first[k] = r
    say(f"\nsecond meetings of a season (the same two teams): {len(pairs)}; in the final week {sum(1 for a, b in pairs if b['s'] in full and b['w'] == last[b['s']])}")

    def side_rows(b, team):
        """-> (cover 1/0/None, ml tuple or None) for `team` in game b"""
        home = team == b["home_team"]
        cov = None
        if b["sp"] is not None:
            d = b["m"] - b["sp"]
            cov = None if d == 0 else int((d > 0) == home)
        ml = None
        hm, am = num(b["home_moneyline"]), num(b["away_moneyline"])
        if hm and am:
            ph, pa = 1 / dec(hm), 1 / dec(am)
            p = (ph if home else pa) / (ph + pa)
            ml = (b["s"], int((b["m"] > 0) == home) if b["m"] != 0 else 0, dec(hm if home else am), p, hm if home else am)
        return cov, ml

    say("\n== S9. THE FINAL WEEK IS A REMATCH: THE TEAM THAT LOST THE FIRST MEETING (every final-week game has been a division")
    say("   game since 2010; the 11/5 read of the in-season rematch was 44-76 sides on our own files; ATS at -110, the")
    say("   moneyline at nflverse's close 2006-25, A = to 2015 / B = 2016-25) ==")
    allml = []
    for a, b in pairs:
        for t in (b["home_team"], b["away_team"]):
            ml = side_rows(b, t)[1]
            if ml:
                allml.append(ml)
    fw = [(a, b) for a, b in pairs if b["s"] in full and b["w"] == last[b["s"]]]
    other = [(a, b) for a, b in pairs if not (b["s"] in full and b["w"] == last[b["s"]])]

    def loser(a):
        if a["m"] == 0:
            return None
        return a["away_team"] if a["m"] > 0 else a["home_team"]
    for nm, ps in (("the FINAL week", fw), ("every other second meeting", other)):
        L = [(b, loser(a)) for a, b in ps if loser(a)]
        ats(f"{nm}: the team that LOST the first meeting, ATS", [(b["s"], side_rows(b, t)[0]) for b, t in L], 2013)
        ats(f"{nm}: ... and lost it by 14+", [(b["s"], side_rows(b, t)[0]) for (b, t), (a, _) in zip(L, [(a, b) for a, b in ps if loser(a)]) if abs(a["m"]) >= 14], 2013)
        ml = [side_rows(b, t)[1] for b, t in L]
        mlrow(f"{nm}: the team that lost the first, a DOG +100..+350", [x[:4] for x in ml if x and 100 <= x[4] <= 350], 2016, [x[:4] for x in allml])
        mlrow(f"{nm}: the team that lost the first, a small favorite -150..-101", [x[:4] for x in ml if x and -150 <= x[4] <= -101], 2016, [x[:4] for x in allml])
    hd = []
    for a, b in fw:
        ml = side_rows(b, b["home_team"])[1]
        if ml and 100 <= ml[4] <= 350:
            hd.append(ml[:4])
    mlrow("the FINAL week: the HOME dog +100..+350 (10/31: -13.0% on 46, 2018-25)", hd, 2016, [x[:4] for x in allml])
    rd = []
    for a, b in fw:
        ml = side_rows(b, b["away_team"])[1]
        if ml and 100 <= ml[4] <= 350:
            rd.append(ml[:4])
    mlrow("the FINAL week: the ROAD dog +100..+350", rd, 2016, [x[:4] for x in allml])

    say("\n== S10. THE MARKET'S RE-RATING BETWEEN THE TWO MEETINGS (new: the second game's line against the first game's, the")
    say("   site turned round. s1 + s2 = twice the home edge when nothing changed; RE-RATE of the second game's home team =")
    say("   s1 + s2 - the era's median of that sum. ATS at -110, A = 1999-2012 / B = 2013-26) ==")
    two = [(a, b) for a, b in pairs if a["sp"] is not None and b["sp"] is not None and a["home_team"] == b["away_team"]
           and a["location"] == "Home" and b["location"] == "Home"]
    med = {}
    for era in ((1999, 2012), (2013, 2026)):
        v = sorted(a["sp"] + b["sp"] for a, b in two if era[0] <= b["s"] <= era[1])
        med[era] = v[len(v) // 2]
    say(f"   home-and-home second meetings with both lines: {len(two)}; the median of s1 + s2: {med}")

    def rr(a, b):
        era = (1999, 2012) if b["s"] <= 2012 else (2013, 2026)
        return a["sp"] + b["sp"] - med[era]                 # + = the market likes the second game's HOME team more than before
    up, dn = [], []
    for a, b in two:
        x = rr(a, b)
        for t, sgn in ((b["home_team"], 1), (b["away_team"], -1)):
            v = x * sgn
            c = side_rows(b, t)[0]
            wk = b["s"] in full and b["w"] == last[b["s"]]
            (up if v >= 4 else dn if v <= -4 else []).append((b["s"], c, v, wk, t == b["home_team"], a, b, t))
    ats("the team the market marked UP 4+ points since the first meeting, ATS", [(s, c) for s, c, *_ in up], 2013)
    ats("the team marked DOWN 4+ points, ATS", [(s, c) for s, c, *_ in dn], 2013)
    ats("marked DOWN 7+", [(s, c) for s, c, v, *_ in dn if v <= -7], 2013)
    ats("marked DOWN 4+, at home in the second game", [(s, c) for s, c, v, wk, hm, *_ in dn if hm], 2013)
    ats("marked DOWN 4+, on the road in the second game", [(s, c) for s, c, v, wk, hm, *_ in dn if not hm], 2013)
    ats("marked DOWN 4+, the FINAL week (the resting / done team's number)", [(s, c) for s, c, v, wk, *_ in dn if wk], 2013)
    ats("marked DOWN 4+, NOT the final week", [(s, c) for s, c, v, wk, *_ in dn if not wk], 2013)
    ats("marked DOWN 4+ and it WON the first meeting", [(s, c) for s, c, v, wk, hm, a, b, t in dn if loser(a) and loser(a) != t], 2013)
    ats("marked DOWN 4+ and it LOST the first meeting", [(s, c) for s, c, v, wk, hm, a, b, t in dn if loser(a) == t], 2013)
    mld = [side_rows(b, t)[1] for s, c, v, wk, hm, a, b, t in dn]
    mlrow("marked DOWN 4+, a DOG +100..+350 in the second game (moneyline)", [x[:4] for x in mld if x and 100 <= x[4] <= 350], 2016, [x[:4] for x in allml])
    mlrow("marked DOWN 4+, not the final week, a DOG +100..+350", [side_rows(b, t)[1][:4] for s, c, v, wk, hm, a, b, t in dn
                                                                    if not wk and side_rows(b, t)[1] and 100 <= side_rows(b, t)[1][4] <= 350], 2016, [x[:4] for x in allml])
    mlu = [side_rows(b, t)[1] for s, c, v, wk, hm, a, b, t in up]
    mlrow("marked UP 4+, a small favorite -150..-101 in the second game", [x[:4] for x in mlu if x and -150 <= x[4] <= -101], 2016, [x[:4] for x in allml])


def main():
    B = ulib.rows("nba")
    band = [r for r in B if -150 <= r["odds"] <= -101]
    play = [r for r in B if r.get("kind") == "nbafav"]
    say(f"NBA rows {len(B)} | favorites -150..-101 {len(band)} | the favorite play as the rig posts it {len(play)}")

    say("\n== S1. THE NBA FAVORITE PLAY BY ITS NAMED REASON (the Nuggets -130: 'sharp money moving this way' its only reason) ==")
    seen = defaultdict(int)
    for r in play:
        for x in r.get("reasons") or []:
            seen[x[:44]] += 1
    say("   reasons on the play:", dict(sorted(seen.items(), key=lambda kv: -kv[1])[:8]))
    sharp = lambda r: "sharp money" in rz(r)
    cut("THE PLAY, every one", play, band)
    cut("THE PLAY, 'sharp money' its ONLY reason", [r for r in play if len(r.get("reasons") or []) == 1 and sharp(r)], band)
    cut("THE PLAY, 'sharp money' + another reason", [r for r in play if len(r.get("reasons") or []) > 1 and sharp(r)], band)
    cut("THE PLAY, no 'sharp money' on it", [r for r in play if not sharp(r)], band)
    cut("THE PLAY, 'the stronger team' its ONLY reason", [r for r in play if (r.get("reasons") or []) == ["the stronger team"]], band)
    cut("every favorite -150..-101, 'sharp money' its only reason", [r for r in band if len(r.get("reasons") or []) == 1 and sharp(r)], band)

    say("\n== S2. THE PLAY BY ITS RAW OWN READ (the Nuggets: the ratings read 38.6% - 18 points UNDER the 56.5% the price needs;")
    say("   the weighed read starts from the price) ==")
    gap = lambda r: (r["raw_own"] - 1 / r["dec"]) * 100 if r.get("raw_own") is not None else None
    cut("THE PLAY, the raw read 10+ points UNDER the price", [r for r in play if gap(r) is not None and gap(r) <= -10], band)
    cut("THE PLAY, the raw read 3..10 under", [r for r in play if gap(r) is not None and -10 < gap(r) <= -3], band)
    cut("THE PLAY, the raw read within 3 / over", [r for r in play if gap(r) is not None and gap(r) > -3], band)
    cut("every favorite -150..-101, the raw read 10+ under", [r for r in band if gap(r) is not None and gap(r) <= -10], band)

    say("\n== S3. THE PLAY AT HOME / ON THE ROAD (the Nuggets are a ROAD favorite - the 'at a home dog' weight always is;")
    say("   the 12/28 read split the two weights, never the site; the rig keeps no last-game field on a favorite) ==")
    cut("THE PLAY, a ROAD favorite", [r for r in play if not r["home"]], band)
    cut("THE PLAY, a HOME favorite", [r for r in play if r["home"]], band)
    cut("every favorite -150..-101, road", [r for r in band if not r["home"]], band)
    cut("every favorite -150..-101, home", [r for r in band if r["home"]], band)

    H = ulib.rows("nhl")
    hd = [r for r in H if 100 <= r["odds"] <= 350]
    fb = [r for r in H if r.get("kind") == "dog" and not r.get("dog_gate")]
    gd = [r for r in H if r.get("kind") == "dog" and r.get("dog_gate")]
    say(f"\nhockey rows {len(H)} | dogs +100..+350 {len(hd)} | the Dog through the FALLBACK (score 3+, own read 2+ over) {len(fb)} | the gated Dog {len(gd)}")
    say("\n== S4. THE HOCKEY FALLBACK DOG BY ITS REASON AND ITS SITE (the Rangers +136 at the Stars: 'sharp money' + their top")
    say("   scorer out - the rig has no injury report, so the reason read is 'sharp money') ==")
    seen = defaultdict(int)
    for r in fb:
        for x in r.get("reasons") or []:
            seen[x[:44]] += 1
    say("   reasons on the fallback Dog:", dict(sorted(seen.items(), key=lambda kv: -kv[1])[:8]))
    cut("the fallback Dog, every one", fb, hd)
    cut("the fallback Dog, 'sharp money' on it", [r for r in fb if sharp(r)], hd)
    cut("the fallback Dog, no 'sharp money'", [r for r in fb if not sharp(r)], hd)
    cut("the fallback Dog, on the road", [r for r in fb if not r["home"]], hd)
    cut("the fallback Dog, at home", [r for r in fb if r["home"]], hd)
    cut("the fallback Dog, won its last game", [r for r in fb if r["x"].get("won")], hd)
    cut("the gated Dog, 'sharp money' on it", [r for r in gd if sharp(r)], hd)
    cut("the gated Dog, no 'sharp money'", [r for r in gd if not sharp(r)], hd)

    F = ulib.rows("ncaaf")
    ff = [r for r in F if -150 <= r["odds"] <= -101]
    lk = [r for r in F if r.get("kind") == "lock"]
    post = lambda r: str(r.get("stype") or "2") != "2"
    neu = lambda r: bool(r.get("neutral")) or str(r.get("neutral_g") or "0") not in ("0", "", "None")
    say(f"\ncollege football rows {len(F)} | favorites -150..-101 {len(ff)} | the Lock as the rig posts it {len(lk)}")
    say("\n== S5. THE COLLEGE FOOTBALL LOCK IN THE POSTSEASON AND AT A NEUTRAL SITE (⭐ Missouri -142 2u - a thin Lock in the")
    say("   Texas Bowl; the bowl reads so far were dogs and the floor) ==")
    thin = lambda r: (r.get("units") or 1.0) < 1
    cut("the Lock, the regular season", [r for r in lk if not post(r)], ff)
    cut("the Lock, the postseason", [r for r in lk if post(r)], ff)
    cut("the THIN Lock (the 1u, 2u under the ⭐), the regular season", [r for r in lk if thin(r) and not post(r)], ff)
    cut("the THIN Lock, the postseason", [r for r in lk if thin(r) and post(r)], ff)
    cut("the Lock, a neutral site (any month)", [r for r in lk if neu(r)], ff)
    cut("every favorite -150..-101, the postseason", [r for r in ff if post(r)], ff)
    cut("every favorite -150..-101, the postseason, Lock-grade read (56%+ weighed)", [r for r in ff if post(r) and (r.get("w_p") or r.get("p") or 0) >= 0.56], ff)

    C = ulib.rows("ncaab")
    dogs = [r for r in C if 100 <= r["odds"] <= 350]
    rd = [r for r in dogs if r.get("dog_read") is not None]
    true_road = lambda r: (not r["home"]) and not r.get("neutral") and str(r.get("neutral_g") or "0") in ("0", "", "None")
    slot = [r for r in rd if r.get("dog_read_ok") or (true_road(r) and 3 <= r["dog_read"] < 4
                                                      and (r.get("read_parts") or {}).get("games_ok"))]
    say(f"\ncollege hoops rows {len(C)} | dogs +100..+350 {len(dogs)} | with a dog read {len(rd)} | the slot's pool (read 4+, road 3+) {len(slot)}")
    say("\n== S6. THE SLOT'S DOG BY WHAT ITS READ IS MADE OF (Marquette +118: the ratings 2 + the studies 2 - a knowledge fact 1;")
    say("   yesterday's Lindenwood +206: the studies 3, the ratings 0) ==")
    rp = lambda r, k: (r.get("read_parts") or {}).get(k) or 0
    cut("the slot's pool, the RATINGS back the dog (ratings part 1+)", [r for r in slot if rp(r, "ratings") > 0], dogs)
    cut("the slot's pool, the ratings part 0 (the studies alone)", [r for r in slot if rp(r, "ratings") <= 0], dogs)
    cut("the slot's pool, a knowledge fact AGAINST it (knowledge under 0)", [r for r in slot if rp(r, "knowledge") < 0], dogs)
    cut("the slot's pool, knowledge 0 or better", [r for r in slot if rp(r, "knowledge") >= 0], dogs)
    cut("the road dog at a read of 3..4, the ratings back it", [r for r in slot if r["dog_read"] < 4 and rp(r, "ratings") > 0], dogs)
    cut("the road dog at a read of 3..4, the studies alone", [r for r in slot if r["dog_read"] < 4 and rp(r, "ratings") <= 0], dogs)
    cut("every dog with a read of 3+, the ratings back it", [r for r in rd if r["dog_read"] >= 3 and rp(r, "ratings") > 0], dogs)
    cut("every dog with a read of 3+, the studies alone", [r for r in rd if r["dog_read"] >= 3 and rp(r, "ratings") <= 0], dogs)

    import sports_data as sd
    G = sd.load_games("ncaab")
    res = defaultdict(list)
    for g in G.values():
        if g.get("status") == "final":
            try:
                hs, as_ = float(g["home_score"]), float(g["away_score"])
            except (TypeError, ValueError, KeyError):
                continue
            res[str(g["home"])].append((g["start"], hs > as_))
            res[str(g["away"])].append((g["start"], as_ > hs))
    for v in res.values():
        v.sort()

    def streak(r):
        g = G.get(r["gid"]) or {}
        tid = str(g.get("home") if r["side"] == "home" else g.get("away"))
        v = res.get(tid) or []
        i = bisect.bisect_left(v, (r["start"],)) - 1
        sea = r["sea"]
        n = 0
        while i >= 0 and v[i][1] and (int(v[i][0][:4]) if int(v[i][0][5:7]) >= 7 else int(v[i][0][:4]) - 1) == sea:
            n += 1
            i -= 1
        return n
    say("\n== S7. THE SLOT'S DOG ON ITS OWN WIN STREAK (Marquette won 6 straight; hockey's hot dog is a built fade, college")
    say("   hoops' was never read; yesterday's S7 was the skid) ==")
    for r in slot:
        r["ws"] = streak(r)
    cut("the slot's pool, a win streak of 0-1", [r for r in slot if r["ws"] <= 1], dogs)
    cut("the slot's pool, 2-3 straight", [r for r in slot if 2 <= r["ws"] <= 3], dogs)
    cut("the slot's pool, 4+ straight", [r for r in slot if r["ws"] >= 4], dogs)
    for r in rd:
        if "ws" not in r:
            r["ws"] = streak(r)
    cut("every dog with a read, 4+ straight wins", [r for r in rd if r["ws"] >= 4], dogs)
    cut("every dog with a read, 6+ straight wins", [r for r in rd if r["ws"] >= 6], dogs)

    nfl()
    say(f"\ncells read: {CELLS[0]}")


if __name__ == "__main__":
    main()
