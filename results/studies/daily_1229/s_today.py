"""12/29 daily studies - TEN READS (new data: the 12/28 rigs on today's code - hockey / the NBA nine seasons, football
nine - joined for the first time to the PLAYER boxes (both goalies of a night, 2021-26), the team boxes (hits) and the
schedule; none of these cuts is in the 12/28 tables or in SPORTS_FINDINGS). The close, flat 1u, wins against the
no-vig close, halves A / B (wlib.SPLIT), each season, a point worse, a price-matched placebo of 2,000.
Every cell fixed before the run.   python results/studies/daily_1229/s_today.py > .../s_today_out.txt"""
import json
import os
import sys
from collections import defaultdict
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ST = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(ST))
sys.path.insert(0, os.path.join(ST, "units_1228"))
sys.path.insert(0, os.path.join(ST, "winners_1228"))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_http                            # noqa: E402
sports_http.ON[0] = False
import sports_data as sd                      # noqa: E402
import sports_form as sf                      # noqa: E402
import sports_roster as sr                    # noqa: E402
import ulib                                   # noqa: E402
from ulib import line                         # noqa: E402

say = print
CELLS = [0]


def cut(name, rs, pool=None):
    CELLS[0] += 1
    return line(name, rs, say, 66, pool)


def ts(x):
    return datetime.strptime(str(x)[:16], "%Y-%m-%dT%H:%M")


def fnum(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def team_games(games, lg):
    """{team id: [(start, gid, won, margin, is_home)]} - finished regular-season games, oldest first"""
    by = defaultdict(list)
    for g in games.values():
        if g["league"] != lg or g.get("status") != "final" or str(g.get("stype") or "2") != "2":
            continue
        try:
            hs, as_ = int(float(g["home_score"])), int(float(g["away_score"]))
        except (TypeError, ValueError):
            continue
        by[str(g["home"])].append((g["start"], g["id"], hs > as_, hs - as_, True))
        by[str(g["away"])].append((g["start"], g["id"], as_ > hs, as_ - hs, False))
    for v in by.values():
        v.sort()
    return by


def before(lst, start, season_from=None):
    out = [x for x in lst if x[0] < start]
    if season_from:
        out = [x for x in out if x[0] >= season_from]
    return out


def season0(start):
    y, m = int(start[:4]), int(start[5:7])
    return f"{y if m >= 7 else y - 1}-07-01"


def main():
    games = sd.load_games()
    H = ulib.rows("nhl")
    dogs = [r for r in H if 100 <= r["odds"] <= 350 and r.get("x")]
    gated = [r for r in dogs if r.get("kind") in ("dog", "dogplay")]
    tg = team_games(games, "nhl")
    say(f"hockey rows {len(H)} | dogs +100..+350 {len(dogs)} | the board's Dog / runner-up {len(gated)}")

    # ---- the goalies of every night (the player boxes, 2021-26)
    gl = defaultdict(lambda: defaultdict(list))          # gid -> team -> [(name, sa, ga)]
    for r in sr.load("nhl"):
        if r.get("pos") != "G" and r.get("group") != "goalies":
            continue
        try:
            s = json.loads(r.get("stats") or "{}")
        except ValueError:
            continue
        sa = fnum(s.get("shotsAgainst"))
        if sa > 0:
            gl[r["gid"]][str(r["team"])].append((r["player"], sa, fnum(s.get("goalsAgainst"))))
    apps = defaultdict(list)                             # goalie -> [(start, gid, team, sa, ga, main, split)]
    two = {}                                             # (gid, team) -> the team used two goalies (5+ shots each)
    for gid, teams in gl.items():
        g = games.get(gid)
        if not g:
            continue
        for t, men in teams.items():
            men.sort(key=lambda m: -m[1])
            split = len(men) >= 2 and men[1][1] >= 5
            two[(gid, t)] = split
            for i, (nm, sa, ga) in enumerate(men):
                apps[nm].append((g["start"], gid, t, sa, ga, i == 0, split))
    for v in apps.values():
        v.sort()
    AVG, PRIOR = 0.9, 150

    def form(rows):
        sa = sum(x[3] for x in rows)
        return (sa - sum(x[4] for x in rows) + AVG * PRIOR) / (sa + PRIOR)

    def lately(start):
        t = ts(start)
        lo = max(datetime(t.year if t.month >= 7 else t.year - 1, 7, 1), datetime.fromordinal(t.toordinal() - 120))
        return lo.strftime("%Y-%m-%d")

    def read(gid, team, start):
        """tonight's main goalie of a team: (built form, all-appearances form, a split night in the built window)"""
        men = gl.get(gid, {}).get(str(team))
        if not men:
            return None
        nm = max(men, key=lambda m: m[1])[0]
        lo = lately(start)
        mine = [x for x in apps[nm] if lo <= x[0] < start]
        built = [x for x in mine if x[5]][-5:]           # as built: the nights he faced the most shots
        every = mine[-5:]                                # every night he was in the net
        return form(built), form(every), any(x[6] for x in built), built != every

    say("\n== S1. THE GOALIE-FORM EDGE WITH A SPLIT NIGHT IN IT (the Predators' +1 on 12/29 stood on the Lightning's")
    say("   Dennis Hildeby - 18 of 19 in RELIEF the night before, kept as a 'start'; our box keeps one goalie a night) ==")
    S1 = []
    chk = []
    for r in dogs:
        g = games.get(r["gid"])
        k = r["x"].get("key_edge")
        if not g or k is None or r["date"] < "2021-10-01":
            continue
        me, op = (g["away"], g["home"]) if r["side"] == "away" else (g["home"], g["away"])
        a, b = read(r["gid"], me, g["start"]), read(r["gid"], op, g["start"])
        if not a or not b:
            continue
        r["_kb"] = (a[0] - b[0]) * 50                    # rebuilt the engine's way (+ = OUR goalie is the hot one)
        r["_ka"] = (a[1] - b[1]) * 50                    # every appearance counted
        r["_split_opp"], r["_split_me"] = b[2] or b[3], a[2] or a[3]
        chk.append(abs(r["_kb"] - k))
        S1.append(r)
    chk.sort()
    say(f"  dogs read {len(S1)}; the rebuilt edge against the rig's own: median gap {chk[len(chk) // 2]:.3f}, 90th pct {chk[int(len(chk) * .9)]:.3f}")
    plus = [r for r in S1 if r["x"]["key_edge"] <= -0.4 and not r["x"].get("hot_key")]
    minus = [r for r in S1 if r["x"]["key_edge"] >= 0.4 and not r["x"].get("hot_key")]
    cut("every dog 2021-26 (the base)", S1)
    cut("the +1: the favorite's goalie is the hot one (edge <= -0.4)", plus, S1)
    cut("   his window is clean (every night his own start)", [r for r in plus if not r["_split_opp"]], S1)
    cut("   a split / relief night inside his window", [r for r in plus if r["_split_opp"]], S1)
    cut("   every appearance counted, still <= -0.4", [r for r in plus if r["_ka"] <= -0.4], S1)
    cut("   every appearance counted, the edge is gone (> -0.4)", [r for r in plus if r["_ka"] > -0.4], S1)
    cut("the -2: OUR goalie is the hot one (edge >= +0.4)", minus, S1)
    cut("   a split / relief night inside our goalie's window", [r for r in minus if r["_split_me"]], S1)
    cut("   every appearance counted, the edge is gone (< +0.4)", [r for r in minus if r["_ka"] < 0.4], S1)
    cut("gated Dog / runner-up carrying the +1", [r for r in plus if r.get("kind") in ("dog", "dogplay")], S1)
    cut("   ... with a split / relief night in that window", [r for r in plus if r.get("kind") in ("dog", "dogplay") and r["_split_opp"]], S1)

    say("\n== S2. THE OUT-HITTING +2 BY HOW FAR INSIDE THE TOP QUARTER (the Predators sat 8th of 32, ON the line) ==")
    by_gid = {r["gid"]: r for r in sf._nhl_team_rows()}
    hits = defaultdict(list)                              # team -> [(start, margin)]
    for g in sorted((g for g in games.values() if g["league"] == "nhl" and g.get("status") == "final"
                     and str(g.get("stype") or "2") == "2"), key=lambda g: g["start"]):
        tm = (by_gid.get(g["id"]) or {}).get("teams") or {}
        try:
            hh, ha = float(tm[str(g["home"])]["hits"]), float(tm[str(g["away"])]["hits"])
        except (KeyError, ValueError, TypeError):
            continue
        hits[str(g["home"])].append((g["start"], hh - ha))
        hits[str(g["away"])].append((g["start"], ha - hh))
    S2, HM = [], {}
    for r in dogs:
        g = games.get(r["gid"])
        if not g or r["date"] < "2021-10-01":
            continue
        me = str(g["away"] if r["side"] == "away" else g["home"])
        hm = HM.get(g["start"])
        if hm is None:
            hm = HM[g["start"]] = {}
            lo = datetime.fromordinal(ts(g["start"]).toordinal() - 40).strftime("%Y-%m-%dT%H:%M")
            for t, q in hits.items():
                q = [m for s, m in q if lo <= s < g["start"]]
                if len(q) >= 10:
                    hm[t] = sum(q[-10:]) / 10
        if me not in hm or len(hm) < 24:
            continue
        r["_hrank"] = sorted(hm.values(), reverse=True).index(hm[me]) + 1
        S2.append(r)
    cut("dogs read (the base)", S2)
    for lo, hi in ((1, 4), (5, 8), (9, 12), (13, 24), (25, 32)):
        cut(f"hits margin rank {lo}-{hi}", [r for r in S2 if lo <= r["_hrank"] <= hi], S2)
    cut("rank 7-8 (the last two inside the line)", [r for r in S2 if 7 <= r["_hrank"] <= 8], S2)
    cut("rank 9-10 (the first two outside it)", [r for r in S2 if 9 <= r["_hrank"] <= 10], S2)

    say("\n== S3. THE GATED DOG ON ITS OWN SECOND NIGHT (Predators: both teams played the night before) ==")
    b2 = lambda r: (r["x"].get("hrs_me") or 99) <= 29     # noqa: E731
    fb2 = lambda r: (r["x"].get("hrs_opp") or 99) <= 29   # noqa: E731
    cut("gated Dog / runner-up, the dog rested", [r for r in gated if not b2(r)], dogs)
    cut("gated Dog / runner-up, the dog on its second night", [r for r in gated if b2(r)], dogs)
    cut("   ... and the favorite on its second night too", [r for r in gated if b2(r) and fb2(r)], dogs)
    cut("   ... the favorite rested", [r for r in gated if b2(r) and not fb2(r)], dogs)
    cut("every dog, both on a second night (the 12/15 cell, on the rig)", [r for r in dogs if b2(r) and fb2(r)], dogs)

    say("\n== S4. THE DOG FACING A FAVORITE ON A LOSING STREAK (the Lightning had lost 4 straight) ==")
    for r in dogs:
        g = games.get(r["gid"])
        if not g:
            continue
        op = str(g["home"] if r["side"] == "away" else g["away"])
        q = before(tg.get(op, []), g["start"], season0(g["start"]))
        n = 0
        for x in reversed(q):
            if x[2]:
                break
            n += 1
        r["_opp_skid"] = n if len(q) >= 5 else None
    S4 = [r for r in dogs if r.get("_opp_skid") is not None]
    cut("the favorite lost its last 1-2", [r for r in S4 if 1 <= r["_opp_skid"] <= 2], S4)
    cut("the favorite lost its last 3", [r for r in S4 if r["_opp_skid"] == 3], S4)
    cut("the favorite lost its last 4+", [r for r in S4 if r["_opp_skid"] >= 4], S4)
    cut("   ... at +100..+150", [r for r in S4 if r["_opp_skid"] >= 4 and r["odds"] <= 150], S4)
    cut("   ... the gated Dog / runner-up", [r for r in S4 if r["_opp_skid"] >= 4 and r.get("kind") in ("dog", "dogplay")], S4)
    cut("gated Dog / runner-up, the favorite off a win", [r for r in S4 if r["_opp_skid"] == 0 and r.get("kind") in ("dog", "dogplay")], S4)

    say("\n== S5. LIVE: THE PRICE THE SECOND SOURCE DID NOT CONFIRM (Baylor -37.5 against a consensus of -36.5) ==")
    rec = defaultdict(lambda: [0, 0, 0.0, 0.0])
    for pk in json.load(open("data/sports/picks.json")):
        leg = pk["legs"][0]
        p2 = leg.get("price_2nd")
        if p2 is None or pk.get("status") not in ("won", "lost"):
            continue
        u = pk.get("units") or 0.5
        k = ("board, confirmed" if p2.get("ok") else "board, NOT confirmed")
        rec[k][0 if pk["status"] == "won" else 1] += 1
        rec[k][2] += u * (leg["dec"] - 1) if pk["status"] == "won" else -u
        rec[k][3] += u
    for p in json.load(open("data/sports/early.json"))["picks"]:
        p2 = p.get("price_2nd")
        if p2 is None or p.get("result") not in ("won", "lost"):
            continue
        o = p.get("odds") or -110
        dec = 1 + (o / 100 if o > 0 else 100 / -o)
        u = p.get("units") or 0.5
        k = ("early, confirmed" if p2.get("ok") else "early, NOT confirmed")
        rec[k][0 if p["result"] == "won" else 1] += 1
        rec[k][2] += u * (dec - 1) if p["result"] == "won" else -u
        rec[k][3] += u
    for k in sorted(rec):
        w, l, net, stake = rec[k]
        CELLS[0] += 1
        say(f"  {k:28s} {w}-{l}  {net:+.1f}u on {stake:.1f}u  ({100 * net / stake:+.1f}%)")

    N = ulib.rows("nba")
    ndogs = [r for r in N if 100 <= r["odds"] <= 350]
    nfavs = [r for r in N if -150 <= r["odds"] <= -101]
    mo = lambda r: int(r["date"][5:7])                    # noqa: E731
    say("\n== S6. THE NBA DOG OF THE DAY (the gate of 3, live from 12/29) BY MONTH ==")
    nd = [r for r in N if r.get("kind") == "dog"]
    cut("the Dog, Oct-Dec", [r for r in nd if mo(r) >= 10], ndogs)
    cut("the Dog, Jan-Feb", [r for r in nd if mo(r) in (1, 2)], ndogs)
    cut("the Dog, Mar-Apr", [r for r in nd if mo(r) in (3, 4)], ndogs)
    cut("every NBA dog, Jan-Feb (the pool)", [r for r in ndogs if mo(r) in (1, 2)])
    say("\n== S7. THE NBA FAVORITE PLAY (1u) BY MONTH ==")
    nf = [r for r in N if r.get("kind") == "nbafav"]
    cut("the favorite play, Oct-Dec", [r for r in nf if mo(r) >= 10], nfavs)
    cut("the favorite play, Jan-Feb", [r for r in nf if mo(r) in (1, 2)], nfavs)
    cut("the favorite play, Mar-Apr", [r for r in nf if mo(r) in (3, 4)], nfavs)

    say("\n== S8. THE NFL DOG ON ITS STUDIES (5+, live from 12/29): DIVISION GAMES (Week 18 is all division games) ==")
    DIV = {}
    for d, ts_ in (("AE", "Bills Dolphins Patriots Jets"), ("AN", "Ravens Bengals Browns Steelers"),
                   ("AS", "Texans Colts Jaguars Titans"), ("AW", "Broncos Chiefs Raiders Chargers"),
                   ("NE", "Cowboys Giants Eagles Commanders"), ("NN", "Bears Lions Packers Vikings"),
                   ("NS", "Falcons Panthers Saints Buccaneers"), ("NW", "Cardinals Rams 49ers Seahawks")):
        for t in ts_.split():
            DIV[t] = d
    DIV["Washington"] = DIV["Football Team"] = DIV["Redskins"] = "NE"
    F = ulib.rows("nfl")
    fd = [r for r in F if 100 <= r["odds"] <= 350 and r.get("study") is not None]
    known = [r for r in fd if r["team"] in DIV and r["opp"] in DIV]
    dv = lambda r: DIV[r["team"]] == DIV[r["opp"]]        # noqa: E731
    s5 = [r for r in known if r["study"] >= 5]
    say(f"  NFL dogs {len(fd)}, both teams placed {len(known)}, study part 5+ {len(s5)}")
    cut("study part 5+, a division game", [r for r in s5 if dv(r)], known)
    cut("study part 5+, not a division game", [r for r in s5 if not dv(r)], known)
    cut("study part 5+, a division game, on the road", [r for r in s5 if dv(r) and not r["home"]], known)
    cut("study part 5+, a division game, weeks 15+ (12/15 on)", [r for r in s5 if dv(r) and (r["date"][5:10] >= "12-15" or r["date"][5:7] == "01")], known)
    cut("every dog in a division game (the pool)", [r for r in known if dv(r)])

    say("\n== S9. THE HOCKEY FAVORITE VALUE PLAY (1u from 12/29) BY WHAT THE TEAM ACROSS DID LAST NIGHT (Flames: the Sharks won 5-0) ==")
    fav = [r for r in H if ulib.nhl_fav_play(r)]
    pool = [r for r in H if -150 <= r["odds"] <= -101]
    for r in fav + pool:
        g = games.get(r["gid"])
        r["_ol"] = None
        if not g:
            continue
        op = str(g["away"] if r["side"] == "home" else g["home"])
        q = before(tg.get(op, []), g["start"])
        if q:
            hrs = (ts(g["start"]) - ts(q[-1][0])).total_seconds() / 3600
            r["_ol"] = (hrs <= 29, q[-1][2], q[-1][3])
    fv = [r for r in fav if r["_ol"]]
    cut("the favorite value play, the dog across rested", [r for r in fv if not r["_ol"][0]], pool)
    cut("the favorite value play, the dog across on a second night", [r for r in fv if r["_ol"][0]], pool)
    cut("   ... it WON last night", [r for r in fv if r["_ol"][0] and r["_ol"][1]], pool)
    cut("   ... it won by 3+ last night", [r for r in fv if r["_ol"][0] and r["_ol"][2] >= 3], pool)
    cut("   ... it lost last night", [r for r in fv if r["_ol"][0] and not r["_ol"][1]], pool)
    cut("every favorite -150..-101 vs a second-night team that won by 3+", [r for r in pool if r["_ol"] and r["_ol"][0] and r["_ol"][2] >= 3], pool)

    say("\n== S10. THE DOG FACING A FAVORITE THAT USED TWO GOALIES ITS LAST GAME (the Lightning pulled Vasilevskiy on 12/28) ==")
    S10 = []
    for r in dogs:
        g = games.get(r["gid"])
        if not g or r["date"] < "2021-10-01":
            continue
        op = str(g["home"] if r["side"] == "away" else g["away"])
        q = before(tg.get(op, []), g["start"])
        if not q or (q[-1][1], op) not in two:
            continue
        r["_two"] = two[(q[-1][1], op)]
        r["_two_h"] = (ts(g["start"]) - ts(q[-1][0])).total_seconds() / 3600
        S10.append(r)
    cut("dogs read (the base)", S10)
    cut("the favorite used two goalies its last game", [r for r in S10 if r["_two"]], S10)
    cut("   ... and plays again inside 29 hours", [r for r in S10 if r["_two"] and r["_two_h"] <= 29], S10)
    cut("   ... 2+ days later", [r for r in S10 if r["_two"] and r["_two_h"] > 29], S10)
    cut("   ... the gated Dog / runner-up", [r for r in S10 if r["_two"] and r.get("kind") in ("dog", "dogplay")], S10)
    say(f"\ncells read: {CELLS[0]} - about {CELLS[0] * 0.05:.0f} clear |z| 2 by luck")


if __name__ == "__main__":
    main()
