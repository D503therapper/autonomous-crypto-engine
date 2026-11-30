"""📉 THE WORST NIGHT OF ITS SEASON (11/30 daily studies S4 / S5 / S8; results/studies/daily_1130/ s_today.py ->
s_follow.py f5 / f4 / f8 -> s_follow2.py; ESPN's close, D1-vs-D1 regular season 2018-26).

  COLLEGE HOOPS. A team whose LAST game (a D1 game, inside 6 days) was its fewest points of the season is marked down
  too far, and the dog across it pays for that: the dog +100..+350 FACING it won 267 of 860 where the no-vig close
  expected 305.2 (z -2.8), -19.2% flat (train 2018-21 -22.2% / held 2022-26 -16.3%, under every dog in 8 of 8 full
  seasons, ESPN's open -17.8% on 304, a price-matched random set as bad 3 of 2,000). The dose is the season's depth:
  5-7 games before that night -6.0%, 8-10 -15.9%, 11-15 -22.6%, 16-22 -28.9%, 23+ -25.2% - at 10+ games 154 of 545
  against 193.1 (z -3.5; -25.2%; 8 of 8 seasons down; price-matched placebo 1 of 2,000).
  WHERE IT MEETS THE ENGINE: sports.dog_spots gives a college dog +2 when "the favorite lost its last game" (-2.9% on
  6,997 against -6.5% for every dog - right). When that loss was the favorite's season-low night 10+ games in, the
  same dog is 129 of 447 against 158.9 expected (z -3.0), -24.1% (train -25.0% / held -23.2%, 8 of 8 seasons down, the
  open -26.6% on 157, placebo 5 of 2,000); every other "favorite lost its last" dog is -1.3% on 6,312. So from the
  12/1 games the +2 is TAKEN BACK there (sports.NCAAB_LOW_NIGHT_FROM / ncaab_low_night_pts: -2 in dog_spots) - a
  correction to a built weight, never a gate: the dog reads what every other dog reads.
  NOT SHOWN, SAID PLAINLY: this season is +22% on 24 (all inside the first 9 games, where the cell is nothing); the
  NBA does not carry it (55 of 165 against 58.4); "scored 12+ under its average, not a season low" is -9.1% on 1,243
  (a random set as bad 764 of 2,000) - it is the season LOW, not any bad night. About 600 cells were read that day.

  THE NBA DOG OFF ITS SEASON-HIGH NIGHT (10+ games in, inside 4 days): 53 of 187 against 66.1 expected (z -2.0),
  -25.1% (train -38.4% / held -13.9%, the open -19.5% on 67, price-matched placebo 28 of 2,000). 187 bets and no
  college twin (-9.0% on 773): a tracker LEAD (sports_leads.NBA_HIGH_NIGHT_TAG), never read by the board.

  THE MOUNTAIN TEAM VISITING ANOTHER MOUNTAIN FLOOR (college hoops; its own home floor 4,600 ft+, tonight's floor
  4,600 ft+, not a neutral site): against the spread +15.8% on 231 (train +19.7%, 4 of 4 / held +12.0%, 4 of 4 full
  seasons; a random set of road sides as good 7 of 2,000) - the thin air is priced as the home team's edge and this
  visitor lives in it. 231 games: a tracker LEAD (sports_leads.NCAAB_HIGH_VISITOR_TAG).
Unknown (no D1 set, the last game not a regular-season game between two D1 teams, too long ago, too few games) = no read."""
import statistics
from datetime import datetime

LOW_GAMES = 10               # the weight: this many games before the night that set the low
LOW_MIN = 5                  # the read: a low / a high needs this many games before it (college), NBA_MIN in the NBA
NBA_MIN = 10
DAYS = {"ncaab": 6.25, "nba": 4.25}   # tonight is within this many days of that night (the study's 6 / 4 days + 6 hours)
HIGH_M = 1400                # 4,600 ft - the altitude over's floor (sports_early.ALT_HI_M)
_IDX = {}


def season_of(start):
    y, m = int(str(start)[:4]), int(str(start)[5:7])
    return y if m >= 7 else y - 1


def _idx(games, lg):
    """{team: [(start, gid)] oldest first} - the league's finished regular-season / postseason games, one pass a run."""
    key = (id(games), len(games or {}), lg)
    if key not in _IDX:
        if len(_IDX) > 6:
            _IDX.clear()
        import sports_data as sd
        by = {}
        for gid, g in (games or {}).items():
            if not str(g.get("id") or gid).startswith(lg + ":") or g.get("status") != "final":
                continue
            if str(g.get("stype") or "2") not in sd.REAL:
                continue
            s = str(g.get("start") or "")
            for t in (g.get("home"), g.get("away")):
                by.setdefault(str(t), []).append((s, g.get("id") or gid))
        for v in by.values():
            v.sort()
        _IDX[key] = by
    return _IDX[key]


def _pts(g, team):
    try:
        hs, as_ = float(g["home_score"]), float(g["away_score"])
    except (KeyError, TypeError, ValueError):
        return None
    return (hs, hs > as_) if str(g.get("home")) == str(team) else (as_, as_ > hs)


def night(games, lg, team, start):
    """None (unread) or {"low", "high", "n" (games before that night), "won", "pts"}: the team's LAST finished game
    this season before `start` - a regular-season game (college: between two Division I teams), inside DAYS - against
    every regular-season game (college: D1 games) it played before that one."""
    start = str(start or "")
    if lg not in DAYS or len(start) < 10:
        return None
    d1 = None
    if lg == "ncaab":
        import sports_ncaab_roster as nr
        d1 = nr.d1_set(games)
        if d1 is None or str(team) not in d1:
            return None
    lo = f"{season_of(start)}-07-01"
    mine = [(s, gid) for s, gid in _idx(games, lg).get(str(team)) or [] if lo <= s < start]
    if not mine:
        return None

    def ok(g):
        if str(g.get("stype") or "2") != "2":
            return False
        return d1 is None or (str(g.get("home")) in d1 and str(g.get("away")) in d1)
    last = (games or {}).get(mine[-1][1]) or {}
    if not ok(last):
        return None
    try:
        a = datetime.fromisoformat(mine[-1][0].replace("Z", "+00:00"))
        b = datetime.fromisoformat(start.replace("Z", "+00:00"))
    except ValueError:
        return None
    if not 0 < (b - a).total_seconds() / 86400.0 <= DAYS[lg]:
        return None
    lp = _pts(last, team)
    if lp is None:
        return None
    prev = []
    for s, gid in mine[:-1]:
        g = (games or {}).get(gid) or {}
        if ok(g):
            p = _pts(g, team)
            if p is not None:
                prev.append(p[0])
    need = NBA_MIN if lg == "nba" else LOW_MIN
    if len(prev) < need:
        return None
    return {"low": lp[0] < min(prev), "high": lp[0] > max(prev), "n": len(prev), "won": bool(lp[1]), "pts": lp[0]}


def home_height(games, team, start):
    """The median height (m) of the college team's true home floors this season before `start` (3+ games; else last
    season's), or None."""
    start = str(start or "")
    if len(start) < 10:
        return None
    yr = season_of(start)
    for y in (yr, yr - 1):
        hs = []
        for s, gid in _idx(games, "ncaab").get(str(team)) or []:
            if not (f"{y}-07-01" <= s < min(start, f"{y + 1}-07-01")):
                continue
            g = (games or {}).get(gid) or {}
            if str(g.get("home")) != str(team) or str(g.get("neutral") or "0") == "1":
                continue
            try:
                hs.append(float(g.get("elev")))
            except (TypeError, ValueError):
                continue
        if len(hs) >= 3:
            return statistics.median(hs)
    return None


def high_visitor(games, g):
    """True = a college team whose own floor is 4,600 ft+ visiting another 4,600 ft+ floor (not a neutral site);
    False = not; None = unread."""
    if not g or str(g.get("neutral") or "0") == "1":
        return False
    try:
        floor = float(g.get("elev"))
    except (TypeError, ValueError):
        return None
    if floor < HIGH_M:
        return False
    mine = home_height(games, g.get("away"), g.get("start"))
    return None if mine is None else mine >= HIGH_M
