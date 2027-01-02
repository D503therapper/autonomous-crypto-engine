"""🏟️ 12/5 daily studies - THE BUILDING and THE EARLY LEAGUE GAME (college hoops; results/studies/daily_1205/README.md).

THE BUILDING (S4 -> f4): the books price home court about flat; a team's own home edge is not flat and it carries
over. A team's HOME EDGE = (its margin a game at home - its margin a game on the road) / 2 over the two seasons BEFORE
this one, Division I games on true home floors, 12+ of each; ranked among the teams that have one. The bottom fifth is
a WEAK building. At ESPN's close 2018-26 the home team in a weak building fails its number - ATS -8.4% on 5,066 (train
-10.6% / held -6.6%, every season but one down, a random set of home sides as bad 2 of 2,000), laying points -10.5% on
3,440 (0 of 2,000; the visitor +1.5%) - and as a small favorite -150..-101 it won 357 of 723 where the close expected
386.4 (z -2.2), -11.6% (train -14.0% / held -10.0%, 9 of 9 seasons down, a price-matched set as bad 23 of 2,000).
A step, not a slope: the other four fifths sit on the base. One season back says the same thing more quietly.

THE EARLY LEAGUE GAME (S1 -> f1): two teams that met in last season's Jan 10 - Mar 8 schedule (league mates) meeting
before Jan 1 on a true home floor. The home side ATS -9.2% on 972 (9 of 9 seasons down), the home favorite -151..-400
-12.3% on 271; the road dog 160 of 412 against 147.1. Tracker leads only.

Facts off the game files, nothing guessed: unknown (no D1 set, a team without two seasons on file) = None."""
import sports_sched as ss

MIN_GAMES = 12            # home games AND road games over the two seasons before, Division I against Division I
WEAK_Q = 0.2              # the bottom fifth of the ranked teams
MIN_TEAMS = 20            # a ranking needs this many teams
MATES = ("01-10", "03-08")   # last season's league schedule: a true home / road game inside these dates
_C = {}


def _d1(games):
    try:
        import sports_ncaab_roster as nr
        return nr.d1_set(games)
    except Exception:                                        # noqa: BLE001
        return None


def _tables(games):
    """One pass a run over the college hoops finals: ({(season, team): [home margin, n, road margin, n]},
    {season: the league-mate pairs of that season's Jan 10 - Mar 8 schedule}) - D1 against D1, true home floors,
    regular season."""
    key = (id(games), len(games or {}))
    if _C.get("key") != key:
        d1 = _d1(games)
        sums, mates = {}, {}
        if d1:
            for gid, g in (games or {}).items():
                if not str(g.get("id") or gid).startswith("ncaab:") or g.get("status") != "final":
                    continue
                if str(g.get("neutral") or "0") == "1" or str(g.get("stype") or "2") != "2":
                    continue
                h, a, start = str(g.get("home")), str(g.get("away")), str(g.get("start") or "")
                if len(start) < 10 or h not in d1 or a not in d1:
                    continue
                try:
                    m = float(g["home_score"]) - float(g["away_score"])
                except (KeyError, TypeError, ValueError):
                    continue
                s = ss.season_of(start)
                x, y = sums.setdefault((s, h), [0.0, 0, 0.0, 0]), sums.setdefault((s, a), [0.0, 0, 0.0, 0])
                x[0] += m
                x[1] += 1
                y[2] -= m
                y[3] += 1
                if MATES[0] <= start[5:10] <= MATES[1]:
                    mates.setdefault(s, set()).add(frozenset((h, a)))
        _C.clear()
        _C.update(key=key, sums=sums, mates=mates, rank={})
    return _C["sums"], _C["mates"]


def edges(games, season):
    """{team: its quantile (0 = the weakest home edge) among the ranked teams} for `season`, off the two seasons
    before it. {} when under MIN_TEAMS teams can be ranked."""
    sums, _ = _tables(games)
    rank = _C["rank"]
    if season not in rank:
        e = {}
        for t in {k[1] for k in sums if k[0] in (season - 1, season - 2)}:
            x = [v for v in (sums.get((season - 1, t)), sums.get((season - 2, t))) if v]
            hn, rn = sum(v[1] for v in x), sum(v[3] for v in x)
            if hn >= MIN_GAMES and rn >= MIN_GAMES:
                e[t] = (sum(v[0] for v in x) / hn - sum(v[2] for v in x) / rn) / 2
        vals = sorted(e.values())
        rank[season] = {t: sum(1 for v in vals if v <= x) / len(vals) for t, x in e.items()} if len(vals) >= MIN_TEAMS else {}
    return rank[season]


def weak(games, team, start):
    """True = `team`'s building is in the bottom fifth of home edges (the two seasons before this one); False = it is
    ranked and is not; None = unread."""
    start = str(start or "")
    if len(start) < 10:
        return None
    q = edges(games, ss.season_of(start)).get(str(team))
    return None if q is None else q <= WEAK_Q


def league_early(games, g):
    """True = a college hoops game before Jan 1, on a true home floor, between two teams that met in LAST season's
    Jan 10 - Mar 8 schedule (league mates); False = it is not; None = unread (no start, a neutral floor, no table)."""
    start = str((g or {}).get("start") or "")
    if len(start) < 10 or not g.get("home") or not g.get("away"):
        return None
    if str(g.get("neutral") or "0") == "1" or start[5:7] not in ("11", "12"):
        return False if len(start) >= 10 and start[5:7] not in ("11", "12") else None
    _, mates = _tables(games)
    last = mates.get(ss.season_of(start) - 1)
    if not last:
        return None
    return frozenset((str(g["home"]), str(g["away"]))) in last


LEAGUE_GAP = 0.4          # 1/2 daily studies S9: league win % this far under the other team's
LEAGUE_MIN = 4            # league games each
LEAGUE_ALL_MIN = 10       # Division I games each, this season
_L = {}


def league_behind(games, g):
    """🏀 1/2 daily studies S9 (results/studies/daily_0102/s_today.py s9 f9): {"home": bool, "away": bool} - True for the
    side whose LEAGUE win % this season (games against last season's Jan 10 - Mar 8 league mates, Division I, regular
    season, before tonight) is LEAGUE_GAP or more under the other team's, both teams LEAGUE_MIN+ league games and
    LEAGUE_ALL_MIN+ games in. None = unread (no start, a neutral floor, not league mates, a short record)."""
    start = str((g or {}).get("start") or "")
    if len(start) < 10 or not g.get("home") or not g.get("away") or str(g.get("neutral") or "0") == "1":
        return None
    _, mates = _tables(games)
    season = ss.season_of(start)
    last = mates.get(season - 1)
    h, a = str(g["home"]), str(g["away"])
    if not last or frozenset((h, a)) not in last:
        return None
    key = (id(games), len(games or {}), season)
    if _L.get("key") != key:
        d1 = _d1(games)
        rows = {}
        if d1:
            for gid, x in (games or {}).items():
                if not str(x.get("id") or gid).startswith("ncaab:") or x.get("status") != "final":
                    continue
                if str(x.get("stype") or "2") != "2":
                    continue
                xs, xh, xa = str(x.get("start") or ""), str(x.get("home")), str(x.get("away"))
                if len(xs) < 10 or ss.season_of(xs) != season or xh not in d1 or xa not in d1:
                    continue
                try:
                    m = float(x["home_score"]) - float(x["away_score"])
                except (KeyError, TypeError, ValueError):
                    continue
                if not m:
                    continue
                lg = frozenset((xh, xa)) in last and str(x.get("neutral") or "0") != "1"
                rows.setdefault(xh, []).append((xs, m > 0, lg))
                rows.setdefault(xa, []).append((xs, m < 0, lg))
        _L.clear()
        _L.update(key=key, rows=rows)
    out = {}
    for t in (h, a):
        mine = [r for r in _L["rows"].get(t, ()) if r[0] < start]
        lgs = [r for r in mine if r[2]]
        if len(lgs) < LEAGUE_MIN or len(mine) < LEAGUE_ALL_MIN:
            return None
        out[t] = sum(1 for r in lgs if r[1]) / len(lgs)
    return {"home": out[h] - out[a] <= -LEAGUE_GAP, "away": out[a] - out[h] <= -LEAGUE_GAP}
