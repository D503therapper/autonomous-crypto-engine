"""Key players: starting QBs (NFL, college), starting pitchers (MLB) and goalies (NHL), from ESPN box scores.

Stored in data/sports/players/<league>.csv (one row per starter per finished game). Used two ways:
  - the model: a "key player" edge per game (recent form of each side's QB / starting pitcher / goalie),
    whose weight the engine learns like every other input;
  - the Full breakdown: "3 picks in his last 2 games", "getting shelled his last 3 starts"."""
import csv
import json
import os
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import sports_data as sd

CACHE = {}          # {league: rows} loaded once per run, for the breakdowns

SUMMARY = "https://site.api.espn.com/apis/site/v2/sports/{path}/summary?event={eid}"
ROLE = {"nfl": "QB", "ncaaf": "QB", "mlb": "SP", "nhl": "G"}
FIELDS = ["gid", "start", "team", "player", "role", "att", "cmp", "yds", "td", "int", "ip", "h", "r", "er", "bb", "k",
          "sa", "ga"]
RECENT = {"QB": 4, "SP": 5, "G": 5}          # games of form that count
# league-average priors, so a few games can't swing a rating too far
QB_AVG, QB_PRIOR_ATT = 6.0, 80               # adjusted yards per attempt
SP_AVG, SP_PRIOR_IP = 4.5, 20                # runs allowed per 9 innings
G_AVG, G_PRIOR_SA = 0.900, 150               # save percentage


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def _ip(x):
    """'6.2' innings -> 6.667."""
    whole, _, part = str(x).partition(".")
    return _f(whole) + (_f(part) / 3 if part else 0)


def parse_box(league, gid, start, payload):
    """Starters' lines from an ESPN summary: [{FIELDS...}]."""
    out = []
    for team in (payload.get("boxscore") or {}).get("players") or []:
        tid = str((team.get("team") or {}).get("id") or "")
        for grp in team.get("statistics") or []:
            keys = grp.get("keys") or []
            ath = [a for a in grp.get("athletes") or [] if a.get("stats")]
            if not ath:
                continue
            row = None
            if league in ("nfl", "ncaaf") and grp.get("name") == "passing":
                def att(a):
                    return _f(str(a["stats"][keys.index("completions/passingAttempts")]).split("/")[-1])
                a = max(ath, key=att)
                s = dict(zip(keys, a["stats"]))
                c, _, n = str(s.get("completions/passingAttempts", "0/0")).partition("/")
                row = {"att": _f(n), "cmp": _f(c), "yds": _f(s.get("passingYards")), "td": _f(s.get("passingTouchdowns")),
                       "int": _f(s.get("interceptions"))}
            elif league == "mlb" and "fullInnings.partInnings" in keys:
                a = ath[0]                                     # the starter is listed first
                s = dict(zip(keys, a["stats"]))
                row = {"ip": _ip(s.get("fullInnings.partInnings")), "h": _f(s.get("hits")), "r": _f(s.get("runs")),
                       "er": _f(s.get("earnedRuns")), "bb": _f(s.get("walks")), "k": _f(s.get("strikeouts"))}
            elif league == "nhl" and grp.get("name") == "goalies":
                a = max(ath, key=lambda a: _f(dict(zip(keys, a["stats"])).get("shotsAgainst")))
                s = dict(zip(keys, a["stats"]))
                row = {"sa": _f(s.get("shotsAgainst")), "ga": _f(s.get("goalsAgainst"))}
            if row:
                out.append({"gid": gid, "start": start, "team": tid, "player": (a.get("athlete") or {}).get("displayName") or "?",
                            "role": ROLE[league], **row})
    return out


def fetch_box(league, gid, start):
    path = sd.LEAGUES[league][0]
    url = SUMMARY.format(path=path, eid=gid.split(":", 1)[1])
    for i in range(2):
        try:
            with urllib.request.urlopen(url, timeout=15) as r:
                return parse_box(league, gid, start, json.load(r))
        except Exception as e:                           # noqa: BLE001
            if i == 1:
                sd.ERRORS.append(f"box {gid}: {str(e)[:100]}")
                return None
            time.sleep(1.5)


def _nm(x):
    return " ".join(str(x or "").lower().replace(".", "").replace(" jr", "").replace(" sr", "").replace(" iii", "")
                    .replace(" ii", "").split())


def recent_starters(league, team_id, n=3):
    """The names that started at QB / in goal for this team in its last `n` games (our box scores), or None when we
    hold none (unknown). The 10/2 Steelers card: 'both teams are down their starting quarterback' - Drew Allar and
    Taylen Green, two BACKUPS on the injury report; Rodgers and Watson started. Only a real starter is a key player."""
    rows = [r for r in CACHE.get(league) or [] if str(r.get("team")) == str(team_id)]
    if not rows:
        return None
    gids = []
    for r in reversed(rows):                         # rows are sorted by start: the last n games
        if r["gid"] not in gids:
            gids.append(r["gid"])
        if len(gids) >= n:
            break
    return {_nm(r["player"]) for r in rows if r["gid"] in gids}


_NBA = {}


def nba_starters(team_id, n=10, need=3):
    """NBA: the players who started 3+ of the team's last 10 games (the roster box scores), or None when we hold none
    this season. (10/2, the owner: "that goes for all sports" - any NBA player on the report counted as key, the 15th
    man too.)"""
    if "rows" not in _NBA:
        import csv
        import glob
        import gzip
        from datetime import datetime, timedelta, timezone
        rows = []
        for f in sorted(glob.glob(os.path.join(sd.DATA, "roster", "nba_*.csv.gz")))[-1:]:
            try:
                with gzip.open(f, "rt", newline="") as fh:
                    rows = [r for r in csv.DictReader(fh) if r.get("starter") == "1"]
            except (OSError, EOFError, ValueError):
                rows = []
        cut = (datetime.now(timezone.utc) - timedelta(days=60)).strftime("%Y-%m-%d")
        _NBA["rows"] = [r for r in rows if (r.get("start") or "") >= cut]
    rows = [r for r in _NBA["rows"] if str(r.get("team")) == str(team_id)]
    if not rows:
        return None
    gids = sorted({(r["start"], r["gid"]) for r in rows})[-n:]
    keep = {g for _, g in gids}
    count = {}
    for r in rows:
        if r["gid"] in keep:
            count[_nm(r["player"])] = count.get(_nm(r["player"]), 0) + 1
    return {p for p, k in count.items() if k >= min(need, len(keep))}


REGULAR_NOW = None      # (tests / a replay: the clock _regular_now reads - None = the real one)


def _regular_now(lg, tid, now=None):
    """🏈 The team's regular QB this season as of now (qb_regular on the loaded box scores) - None before
    QB_REGULAR_FROM, with no box scores, or with fewer than QB_REGULAR_MIN starts to his name (a game or two makes
    nobody the regular: Cooper Rush's 2 fill-in starts never made him the Falcons' starter - the owner, 10/5)."""
    from datetime import datetime, timezone
    now = now or REGULAR_NOW or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    if now[:10] < QB_REGULAR_FROM:
        return None
    rows = [r for r in CACHE.get(lg) or [] if str(r.get("team")) == str(tid)]
    if not rows:
        return None
    team = rows[0]["team"]
    reg = qb_regular(rows, team, now)
    return reg if reg and qb_starts(rows, team, now)[0].get(reg, 0) >= QB_REGULAR_MIN else None


CHART_OVER_REG_FROM = "2026-12-07"   # 🏈 12/7 pre-board check (the Cowboys +236 card: "We on Cowboys: the Seahawks
#   are without QB Drew Lock" - Lock was the FILL-IN: he started the Seahawks' games while Sam Darnold was hurt, so he
#   held the most starts and read as "the regular"; Darnold started the last game and ESPN's depth chart has him first -
#   the QB call 'chart + last start'). CLAUDE.md: when the depth chart confirms the man, the chart's word stands over the
#   fill-in rule - the regular rule is for the no-chart path. From this date the regular is never added to the starters
#   when the chart has CONFIRMED a different man (how 'chart + box' / 'chart + last start'); no chart, a chart that
#   disagrees or an unknown call = the 11/16 reading. None = off.


def _chart_names_other(lg, tid, reg, now=None):
    """True when the team's depth chart has confirmed a starting QB other than `reg` (sports_qb.call 'chart ...')."""
    from datetime import datetime, timezone
    if CHART_OVER_REG_FROM is None:
        return False
    now = now or REGULAR_NOW or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    if now[:10] < CHART_OVER_REG_FROM:
        return False
    try:
        import sports_qb
        rows = [r for r in CACHE.get(lg) or [] if str(r.get("team")) == str(tid)]
        if not rows:
            return False
        got = sports_qb.call(rows, lg, rows[0]["team"], now)
    except Exception:                                        # noqa: BLE001 - the chart never breaks a board
        return False
    name = got.get("name")
    return bool(name) and str(got.get("how") or "").startswith("chart") and not sports_qb.same(name, reg)


def _starter_of(lg, tid, name):
    st = nba_starters(tid) if lg == "nba" else recent_starters(lg, tid, n=1 if lg in ("nfl", "ncaaf") else 3)
    #   (10/5, the owner: "⚠️ Cooper Rush (Falcons QB) is now out" - Rush started 2 of the Falcons' last 3, but Penix
    #   started the latest one: in football the starting QB is the one who started the LAST game; hockey keeps 3 - goalies
    #   split starts)
    if st is None:
        return None
    if lg in ("nfl", "ncaaf"):                          # 🏈 11/16: ...and the season's REGULAR starter is the starting
        reg = _regular_now(lg, tid)                     # QB too, whoever threw last (Kyler Murray on the out list read
        if reg and not _chart_names_other(lg, tid, reg):   # 'backup' after one Wentz fill-in game - QB_REGULAR_FROM)
            st = set(st) | {_nm(reg)}
    if _nm(name) in st:
        return True
    #   (10/31 college sweep: Covers' college page - the report behind most FBS schools - lists "J. Knuth", the box
    #   score "Jacob Knuth": the exact-name check called every Covers-listed starting QB a backup, so Kansas St's
    #   questionable starter never held the board and a starting QB ruled out was never weighed. The absences'
    #   matcher - the one same-last-name starter whose first name starts the same way, two candidates = no guess.
    #   Football only: the pro feeds write full names, and in the NBA "Jaylin Williams" would pass for Jalen)
    if lg not in ("nfl", "ncaaf"):
        return False
    import sports_absences
    return sports_absences.match(name, {sports_absences._nm(x) for x in st})


sd.STARTER_OF = _starter_of


def _path(league):
    return os.path.join(sd.DATA, "players", f"{league}.csv")


def load():
    """{league: [rows sorted by start]}"""
    out = {}
    for lg in ROLE:
        p = _path(lg)
        rows = []
        if os.path.exists(p):
            with open(p) as f:
                rows = list(csv.DictReader(f))
        rows.sort(key=lambda r: (r["start"], r["gid"]))
        out[lg] = rows
    return out


def save(players):
    for lg, rows in players.items():
        p = _path(lg)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p + ".tmp", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
            w.writeheader()
            w.writerows(sorted(rows, key=lambda r: (r["start"], r["gid"])))
        os.replace(p + ".tmp", p)


def sync(games, state, workers=8, budget_s=420):
    """Fetch box scores for finished real games we don't have yet (a stretch per run until caught up)."""
    import sports_model as sm
    players = load()
    have = {r["gid"] for rows in players.values() for r in rows} | set(state.get("box_none", []))
    jobs = [(lg, g["id"], g["start"]) for lg in ROLE for g in sm.finals(games, lg) if g["id"] not in have]
    jobs.sort(key=lambda j: j[2], reverse=True)            # newest first: they matter most
    deadline = time.time() + budget_s

    def run(job):
        return job, (fetch_box(*job) if time.time() < deadline else None)
    with ThreadPoolExecutor(workers) as ex:
        results = list(ex.map(run, jobs))
    got = 0
    none = set(state.get("box_none", []))
    for (lg, gid, _), rows in results:
        if rows is None:
            continue
        if rows:
            players[lg].extend(rows)
            got += 1
        else:
            none.add(gid)                                   # ESPN has no box score for this one: don't ask again
    state["box_none"] = sorted(none)[-20000:]
    save(players)
    return got, len(jobs), sum(1 for _, r in results if r is None)


# ---------------------------------------------------------------- college: FBS or not (the game files carry no marker)
# 10/16 (the Sam Houston +100 lean, 10/14: "our QB's been playing better" stood on 322 yards / 4 TD against FCS
# Nicholls, 59-0; the announcers then said Sam Houston hadn't scored in six quarters): a college quarterback's form
# counts only his games against FBS teams. Blind 2018-26, the 723 'better QB' labels that stood on an FCS game went
# 59.2% against a market expecting 59.8% (ROI -5.1%) - noise; the labels that stand on FBS games alone beat the market
# by ~2 points every season (2021-26: 67.0% vs 65.3%). An opponent-strength adjust on top added nothing (not built).
# FBS membership is read from the games themselves, walk-forward: last season's FBS set (membership is sticky), grown
# by this season's teams with FBS_MIN_GAMES+ games whose opponents are mostly FBS (a new member's conference mates);
# the first priced season seeds on the well-priced many-game teams. Checked against the real lists: 130 teams 2018-21,
# 131 in 2022 (James Madison), 133 in 2023 (Sam Houston, Jax State), 134 in 2024 (Kennesaw St), 136 in 2025 (Delaware,
# Missouri St) - every change the real one. A season no set can be built for (no prices yet) filters nothing.
FBS_MIN_GAMES = 8        # a season's FBS member has played at least this many games in it (FCS sides we only hold
#                          through their FBS games have 1-4; a full FCS schedule still fails the opponent test)
FBS_SEED_PRICED = 0.75   # first priced season: a many-game team priced in 75%+ of its games seeds the set
FBS_OPP_SHARE = 0.5      # a many-game team whose opponents are mostly (50%+) FBS joins the set
_FBS = {}                # (season, month) -> frozenset of FBS team ids in force that month, or None
_FIN = {}                # the finished college games of the games dict last seen (fbs_set)


def _season(start):
    y, m = int(start[:4]), int(start[5:7])
    return y if m >= 7 else y - 1


def fbs_members(fin, season, prev=None, min_games=FBS_MIN_GAMES, partial=False):
    """The FBS teams of `season` judged from its finished regular-season games in `fin` (ncaaf finals). None when no
    set can be built (no previous set and no prices in the season). partial: the season is still going - last season's
    members all stay (few games in yet), newcomers join once they have min_games."""
    from collections import defaultdict
    import sports_model as sm
    n, priced, opps = defaultdict(int), defaultdict(int), defaultdict(list)
    for g in fin:
        if _season(g["start"]) != season or (g.get("stype") or "2") != "2":
            continue
        p = sm.market_p(g) is not None or g.get("spread_home") not in (None, "")
        for t, o in ((g["home"], g["away"]), (g["away"], g["home"])):
            n[t] += 1
            priced[t] += p
            opps[t].append(o)
    many = {t for t in n if n[t] >= min_games}
    if prev is not None:
        cur = set(prev) if partial else many & set(prev)
    elif any(priced.values()):
        cur = {t for t in many if priced[t] >= FBS_SEED_PRICED * n[t]}
    else:
        return None
    for _ in range(10):
        nxt = cur | {t for t in many if sum(o in cur for o in opps[t]) >= FBS_OPP_SHARE * len(opps[t])}
        if nxt == cur:
            break
        cur = nxt
    return frozenset(cur)


def fbs_set(games, start):
    """The FBS teams in force on `start` (walk-forward: finished college games before that month only), or None when
    the files can't say (no priced season before it)."""
    season = _season(start)
    key = (season, start[:7])
    if key in _FBS:
        return _FBS[key]
    import sports_model as sm
    if _FIN.get("key") != (id(games), len(games)):            # (one pass over the games per run, not one per month)
        _FIN["key"], _FIN["fin"] = (id(games), len(games)), sm.finals(games, "ncaaf")
    fin = [g for g in _FIN["fin"] if g["start"] < start[:7]]
    if not fin:
        _FBS[key] = None
        return None
    first = _season(fin[0]["start"])
    prev = None
    for s in range(first, season):                           # the complete seasons before this one (every game held)
        k = (s, "full")
        if k not in _FBS:
            _FBS[k] = fbs_members([g for g in fin if _season(g["start"]) == s], s, prev,
                                  min_games=6 if s == 2020 else FBS_MIN_GAMES)   # (2020: the Covid season, 4-11 games)
        prev = _FBS[k] if _FBS[k] is not None else prev
    if prev is None:                                         # nothing to go on yet: no filter
        _FBS[key] = None
        return None
    _FBS[key] = fbs_members(fin, season, prev, partial=True)   # last season's set + this season's newcomers
    return _FBS[key]


def fbs_only(league, rows, games, before):
    """A college QB's starts against FBS teams only (every other league: the rows as they are). A start whose game
    we don't hold, or a season the files can't judge, stays."""
    if league != "ncaaf" or not rows or not games:
        return rows
    fbs = fbs_set(games, before)
    if fbs is None:
        return rows
    out = []
    for r in rows:
        g = games.get(r["gid"])
        if not g:
            out.append(r)
            continue
        opp = g["away"] if str(r["team"]) == str(g["home"]) else g["home"]
        if opp in fbs:
            out.append(r)
    return out


# ---------------------------------------------------------------- form of one player / one team's starter
def last_starter(rows, team, before):
    for r in reversed(rows):
        if r["team"] == team and r["start"] < before:
            return r["player"]
    return None


QB_SETTLED_FROM = "2026-11-16"   # 🏈 11/15, THE OWNER ("These fucking mistakes ... false information and outdated
QB_SETTLED_GAMES = 2             # bullshit is costing people a lot of money"): the Packers Lock's card said "Carson Wentz
#   has 0 TDs, 2 picks and 81 yards in his last 1 game for Vikings" - Wentz threw in the Vikings' last game only because
#   Kyler Murray (4 of the 5 starts before it) was hurt, and KIRK COUSINS started 11/15 (Vikings 30-10). The QB was "the
#   top passer of the last box score" and always read as known, so the card line, the "better QB play lately" reason and
#   the key-player weight all stood on a man who didn't play. From games on this date a QB is KNOWN only when the SAME
#   man started the team's last QB_SETTLED_GAMES games (and the card checks he isn't on the out list); anything else is
#   UNKNOWN - no QB line, no QB edge in the read. "9999" = the last starter again.


def qb_settled(rows, team, before):
    """The team's QB only when it's settled: the same top passer in each of its last QB_SETTLED_GAMES games before
    `before` (fewer games on file: the ones there are, all the same man). A change = None (unknown, never a guess)."""
    names, seen = [], set()
    for r in reversed(rows):
        if r["team"] == team and r["start"] < before and r.get("gid") not in seen:
            seen.add(r.get("gid"))
            names.append(r["player"])
            if len(names) >= QB_SETTLED_GAMES:
                break
    if not names or len(set(names)) > 1:
        return None
    return names[0]


QB_REGULAR_FROM = "2026-11-16"   # 🏈 11/16 FABLE - WHY WE LOSE (results/studies/forensics_1116/qb_fillin.py, reboard.py):
#   THE FILL-IN IS NOT THE QUARTERBACK. The 11/15 night rule ("the same man started the last 2 = known") still names a
#   fill-in once he has two starts - the 11/16 Monday board's only unit play (Chargers +185) carried "better QB play
#   lately" against the Ravens' Joe Fagnano (2 starts, 151 yards) with Lamar Jackson (4 starts) and Tyler Huntley (3)
#   behind him on the report and the Ravens priced -225. Every team-game on file 2018-26 (the box score's top passer):
#   the settled man who is ALSO the season's regular (most starts) started the next game 92.2% of 4,129 in the NFL
#   (93.0% / 90.6% by half) and 89.3% of 12,885 in college; the settled FILL-IN (another QB has more starts this season)
#   76.4% of 352 (71.8% / 82.9%) and 71.0% of 892 (71.7% / 69.9%) - no better than a QB change (78.4% / 76.2%), which the
#   11/15 rule already calls unknown. From games on this date a QB is known only when he is settled AND the season's
#   regular; a fill-in = unknown (no QB line, no key-player edge). AND THE REGULAR ON THE OUT LIST IS THE STARTING QB OUT
#   (_starter_of): "the starter is the man who started the LAST game" read Kyler Murray - 5 of the Vikings' 8 starts,
#   Wentz the last of them - as a backup, so the board's own rule for a missing starting QB (go by the market,
#   sports.candidates) never fired on the 11/15 Packers game: re-built from the posting commit with Murray read as the
#   starter the Packers are 55.9%, under the Lock's 56% - a lean, no units (as it ran: 59.1%, the Lock, the ⭐ 1u, lost
#   30-10). "9999" = the 11/15 night rule alone.
QB_REGULAR_MIN = 3               # starts this season before a man on the out list reads as "the starting QB" off his
#                                  season alone (the last game's starter always does)


def qb_starts(rows, team, before):
    """{QB: starts} for `team` this season (from July 1) before `before` - one a game, the box score's top passer -
    and the order they last started in (the most recent last)."""
    b = (before or "")[:10]
    try:
        y = int(b[:4]) - (1 if b[5:7] < "07" else 0)
    except ValueError:
        return {}, []
    lo, count, order, seen = f"{y}-07-01", {}, [], set()
    for r in rows:
        if r["team"] == team and lo <= r["start"] < before and r.get("gid") not in seen:
            seen.add(r.get("gid"))
            count[r["player"]] = count.get(r["player"], 0) + 1
            order.append((r["start"], r["player"]))
    return count, [n for _, n in sorted(order)]


def qb_regular(rows, team, before):
    """The team's REGULAR quarterback this season: the man with the most starts before `before` (a tie: the one who
    started most recently). None = no start on file this season."""
    count, order = qb_starts(rows, team, before)
    if not count:
        return None
    top = max(count.values())
    for n in reversed(order):
        if count[n] == top:
            return n
    return None


def qb_for(rows, team, before, league=None, team_name=""):
    """Who the engine names / weighs at QB for a game starting `before`: from QB_SETTLED_FROM the man the box scores AND
    the depth chart agree on (sports_qb.call - 11/16 every-fact-true: the chart's first healthy quarterback started the
    team's last game); with NO chart on file the settled QB of the last 2 box scores, off the out list - and from
    QB_REGULAR_FROM only when he is also the season's regular (11/16 why-we-lose: a settled fill-in started the next game
    76% / 71%, no better than a change; the chart, today's own word, overrides that). Before QB_SETTLED_FROM the last
    starter (the old reading, kept for the replays). None = unknown - no QB line, no QB edge."""
    day = (before or "")[:10]
    if day < QB_SETTLED_FROM:
        return last_starter(rows, team, before)
    got = None
    try:
        import sports_qb
        if day >= sports_qb.QB_CHART_FROM:
            lg = league or str((rows[0].get("gid") if rows else "") or "").split(":")[0]
            got = sports_qb.call(rows, lg, team, before, team_name=team_name)
    except Exception:                                        # noqa: BLE001 - the chart never breaks a board
        got = None
    if got is not None:
        name = got.get("name")
        if not name or str(got.get("how") or "").startswith("chart"):
            return name                                      # the chart's call (or unknown) stands
    else:
        name = qb_settled(rows, team, before)
    if name and day >= QB_REGULAR_FROM and qb_regular(rows, team, before) != name:
        return None                                          # a settled fill-in with no chart behind him: unknown
    return name


PROJ_GAMES = 10         # 🥅 11/6: the projected goalie reads the team's last 10 starts THIS season (sports_goalies' #1 window)
PROJ_MIN = 3            # ...with 3+ of them on file (fewer: the last starter, as before)
PROJ_B2B_DAYS = 1.5     # the team played within 36 hours: the 2nd night of a back-to-back
PROJ_SAT = 2            # a #1 who didn't start either of the team's last 2 games stays out of the projection
PAGE_GUESS_FROM = "2026-11-13"   # 🥅 11/13 DAILY STUDIES S2: with no confirmed / likely starter, the goalie page's own
#   'unconfirmed' name comes BEFORE our projection (sports_goalies.guess - right 77.3% vs 62.2% on 476 morning sides
#   10/6-11/13; where they disagreed 107-35 the page's way). A GUESS still: the card says 'projected', the roles weight
#   and the questionable-goalie hold never read it. "9999" = our projection first again.


def _hours(a, b):
    from datetime import datetime
    try:
        return (datetime.strptime(b[:16], "%Y-%m-%dT%H:%M") - datetime.strptime(a[:16], "%Y-%m-%dT%H:%M")).total_seconds() / 3600
    except (TypeError, ValueError):
        return 1e9


def projected_starter(rows, team, before):
    """🥅 THE MORNING GOALIE GUESS (11/5 study 3 + the 11/6 replay, results/studies/daily_1106/s1): with nobody confirmed,
    the team's LAST starter starts tonight only 48% of rested nights and 9% of back-to-backs (2023-26 box scores). The
    projection: on a RESTED night the team's #1 (most starts in its last PROJ_GAMES this season - a tie goes to the last
    starter, then the most recent; a #1 who sat the last PROJ_SAT games in a row -> the last starter); on the 2nd night of a back-to-back the most-used OTHER goalie of those games (none
    on file: the last starter). Right 62.5% rested / 78% b2b (2023-26). Under PROJ_MIN starts this season: the last
    starter (the old guess). A guess, never a fact - the card says 'projected' (sports_breakdown_v24)."""
    last = last_starter(rows, team, before)
    if not last:
        return None
    y, m = int(before[:4]), int(before[5:7])
    floor = f"{y if m >= 9 else y - 1}-09-01"
    seq, seen, last_at = [], set(), None
    for r in reversed(rows):
        if str(r["team"]) != str(team) or not floor <= r["start"] < before or r.get("role", "G") != "G" or r["gid"] in seen:
            continue
        seen.add(r["gid"])
        seq.append(r["player"])                              # newest first
        last_at = last_at or r["start"]
        if len(seq) >= PROJ_GAMES:
            break
    if len(seq) < PROJ_MIN or seq[0] != last:
        return last
    from collections import Counter
    cnt = Counter(seq)
    if _hours(last_at, before) < PROJ_B2B_DAYS * 24:        # the 2nd night of a back-to-back: the other goalie
        others = [p for p in seq if p != last]
        if not others:
            return last
        top = max(cnt[p] for p in others)
        return next(p for p in others if cnt[p] == top)      # (a tie: the one who started most recently)
    top = max(cnt.values())
    if cnt[last] == top:
        return last
    n1 = next(p for p in seq if cnt[p] == top)
    return n1 if n1 in seq[:PROJ_SAT] else last              # (a #1 who sat the last 2 in a row - hurt / benched: the
    #                                                          last starter; 61.3% vs 60.6% right on rested nights 2023-26)


def starter_for(rows, g, side):
    """The goalie to weigh for a side of an NHL game: the CONFIRMED / likely starter when one is known (sports_goalies -
    the 10/6 build; spelled the way our box scores spell him), else the PROJECTED starter (projected_starter - 11/6: the
    #1 on a rested night, the other goalie on a back-to-back; the old guess, the last starter, was right 43% of nights
    2023-26, the projection 63%). Any other league: the last starter."""
    if g.get("league") == "nhl":
        try:
            import sports_goalies
            k = sports_goalies.starter(g.get("id"), side)
            if not k and (g.get("start") or "")[:10] >= PAGE_GUESS_FROM:
                k = sports_goalies.guess(g.get("id"), side)  # (11/13: the page's own 'unconfirmed' name beats our
                #                                              projection - 77% vs 62% right; still a guess, never known)
        except Exception:                                    # noqa: BLE001 - unknown: the old guess
            k = None
        if k and k.get("name"):
            want = _nm(k["name"])
            for r in reversed(rows):
                if r["team"] == g[side] and _nm(r["player"]) == want:
                    return r["player"]
            return k["name"]                                 # (no box score of his yet: the form reads 'not enough')
        return projected_starter(rows, g[side], g["start"])
    return last_starter(rows, g[side], g["start"])


def score(role, starts):
    """One number per role, shrunk toward league average: QB adjusted yards/attempt, SP runs per 9, G save %."""
    if role == "QB":
        att = sum(_f(r["att"]) for r in starts)
        val = sum(_f(r["yds"]) + 20 * _f(r["td"]) - 45 * _f(r["int"]) for r in starts)
        return (val + QB_AVG * QB_PRIOR_ATT) / (att + QB_PRIOR_ATT)
    if role == "SP":
        ip = sum(_f(r["ip"]) for r in starts)
        runs = sum(_f(r["r"]) for r in starts)
        return (runs + SP_AVG / 9 * SP_PRIOR_IP) / (ip + SP_PRIOR_IP) * 9
    sa = sum(_f(r["sa"]) for r in starts)
    saves = sum(_f(r["sa"]) - _f(r["ga"]) for r in starts)
    return (saves + G_AVG * G_PRIOR_SA) / (sa + G_PRIOR_SA)


def edge_units(role, home, away):
    """Home-minus-away key player edge on a common scale (positive = home's guy is better)."""
    if role == "QB":
        return (home - away) / 2          # 2 yards/attempt ~ one unit
    if role == "SP":
        return (away - home) / 2          # fewer runs allowed is better
    return (home - away) * 50             # .020 of save % ~ one unit


def key_edges(games, players, only=None):
    """{game id: key player edge} for every game in stored leagues (finished: the actual starters; upcoming: the
    announced starting pitcher, else the team's most recent starter). `only`: just these leagues' UPCOMING games (the
    board re-reads football's once this run's injury report is in - sports.post_board)."""
    out = {}
    for lg, role in ROLE.items():
        if only is not None and lg not in only:
            continue
        rows = players.get(lg) or []
        if not rows:
            continue
        by_game = {}
        for r in rows:
            by_game.setdefault(r["gid"], {})[r["team"]] = r["player"]
        by_player = {}
        for r in rows:
            by_player.setdefault(r["player"], []).append(r)
        for g in games.values():
            if g["league"] != lg or (only is not None and g["status"] == "final"):
                continue
            start = g["start"]
            names = {}
            for side in ("home", "away"):
                if g["status"] == "final":
                    who = by_game.get(g["id"], {}).get(g[side])
                elif role == "SP":
                    who = g.get("sp_" + side) or None
                elif role == "G":
                    who = starter_for(rows, g, side)         # (the confirmed / likely goalie when known)
                else:
                    who = qb_for(rows, g[side], start, lg, g.get(side + "_name") or "")   # (11/15: a QB change =
                    #                                           unknown; 11/16: the depth chart has to agree - sports_qb)
                names[side] = who
            if not names["home"] or not names["away"]:
                continue
            lo = recent_floor(lg, start)
            h = score(role, fbs_only(lg, [r for r in by_player.get(names["home"], []) if lo <= r["start"] < start],
                                     games, start)[-RECENT[role]:])
            a = score(role, fbs_only(lg, [r for r in by_player.get(names["away"], []) if lo <= r["start"] < start],
                                     games, start)[-RECENT[role]:])
            out[g["id"]] = edge_units(role, h, a)
    return out


KEY_DAYS = 120          # a key player's "form lately" is starts from the last 120 days of THIS season (never last spring)
SEASON_MONTH = {"mlb": 3}   # the season's first month (July for the rest): baseball's spring starts count in July


def recent_floor(league, start):
    """The earliest start date that still counts as a key player's recent form before `start` (10/15 truth audit: on
    10/5 the Senators' 'hotter goalie' weight stood on 4 of Ullmark's 5 starts from LAST season while the card said
    'over his last 1 start' - the weight and the words now mean the same 'lately': this season, the last KEY_DAYS).
    Early in a season a player has few or no starts inside it, and score() shrinks him to league average: no edge."""
    from datetime import datetime, timedelta
    try:
        t = datetime.strptime(start[:10], "%Y-%m-%d")
    except (TypeError, ValueError):
        return ""
    m0 = SEASON_MONTH.get(league, 7)
    season0 = datetime(t.year if t.month >= m0 else t.year - 1, m0, 1)
    return max(t - timedelta(days=KEY_DAYS), season0).strftime("%Y-%m-%d")


def form_line(league, player, rows, before, games=None):
    """Plain-talk recap of a player's last few starts, and whether that's good or bad: (text, 'hot'|'cold'|None).
    College (with `games`): his starts against FBS teams only - an FCS game neither counts nor prints (10/16)."""
    role = ROLE.get(league)
    try:                                                     # (10/1 audit: "lately" was last May's playoff starts -
        from datetime import datetime, timedelta             # a 45-day window, so "lately" means this season)
        lo = (datetime.strptime(before[:10], "%Y-%m-%d") - timedelta(days=45)).strftime("%Y-%m-%d")
    except (TypeError, ValueError):
        lo = ""
    mine = [r for r in rows if r["player"] == player and lo <= r["start"] < before]
    starts = fbs_only(league, mine, games, before)           # (`games` below is the wording, not the dict)
    fcs_dropped = len(starts) < len(mine)
    starts = starts[-3:]
    if not role or not starts:
        return None, None
    n = len(starts)
    MOOD_MIN = 2            # (10/15 truth audit: "Linus Ullmark has been a brick wall - ... over his last 1 start" -
    #                          one start is a night, not a hot or cold stretch: the facts still print, no verdict on them)
    games = f"his last {n} game{'s' if n > 1 else ''}" if role == "QB" else f"his last {n} start{'s' if n > 1 else ''}"
    if fcs_dropped:          # (the words match the numbers: an FCS game is out of both)
        games += " against FBS teams"
    if role == "QB":
        td, it = sum(_f(r["td"]) for r in starts), sum(_f(r["int"]) for r in starts)
        yds = sum(_f(r["yds"]) for r in starts)
        txt = f"{td:.0f} TD{'s' if td != 1 else ''}, {it:.0f} pick{'s' if it != 1 else ''} and {yds:.0f} yards in {games}"
        mood = "cold" if it >= 2 and it >= td else "hot" if td >= 2 * n and it <= 1 else None
    elif role == "SP":
        ip, r, k = sum(_f(x["ip"]) for x in starts), sum(_f(x["r"]) for x in starts), sum(_f(x["k"]) for x in starts)
        txt = f"{r:.0f} runs in {ip:.0f} innings with {k:.0f} K's over {games}"
        ra9 = r / ip * 9 if ip else 9
        mood = "cold" if ra9 >= 5.5 else "hot" if ra9 <= 2.8 else None
    else:
        sa, ga = sum(_f(x["sa"]) for x in starts), sum(_f(x["ga"]) for x in starts)
        pct = (sa - ga) / sa if sa else 0.9
        txt = f"a {pct:.3f} save % ({ga:.0f} goals on {sa:.0f} shots) over {games}"
        mood = "cold" if pct < 0.885 else "hot" if pct >= 0.925 else None
    return txt, (mood if n >= MOOD_MIN else None)

