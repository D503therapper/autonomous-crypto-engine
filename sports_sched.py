"""🗓️ 12/1 DAILY STUDIES (results/studies/daily_1201/) - what the SCHEDULE around tonight's game says.

S1 - THE NBA DOG ON THE SECOND NIGHT OF A BACK-TO-BACK, AT THE MORNING PRICE (a WEIGHT, sports.NBA_SECOND_NIGHT_FROM).
  The 11/30 Nuggets +105 half a unit posted at 8:07 AM; both teams had played the night before, and an hour before
  the tip the Nuggets sat Jamal Murray, Aaron Gordon and Christian Braun - the price closed +154 and they lost 112-99.
  The board bets the MORNING number. NBA 2020-26, the dog +100..+350 at the early price (the paid 8 AM look 2020-22,
  ESPN's open 2023-26) on the second night of a back-to-back, whoever it plays: won 351 of 1,076 where that early
  price expected 378.2 (z -1.8), -12.2% flat against -6.0% for every dog (the 8 AM look -12.7% on 566 / the open
  -11.6% on 510, under the pool 5 of 7 seasons, a price-matched random set as bad 69 of 2,000). The close moves
  0.8 points of win chance against it on average (t -3.7; 1.3 points when the favorite is rested, t -5.6) while every
  other dog's close does not move (-0.1) - and AT THE CLOSE the same dog is a fair bet (356 of 1,012 against 354.7
  expected, 2018-26). WHY: a top-3 minutes man who played the night before sits 29.9% of second nights against 18.5%
  of other nights, and that word comes out after the board posts - the second-night dog whose top-3 man sat won 78 of
  295 against 101.1 expected at the early price (-27.4%); with all three playing it is an ordinary dog (-6.5%).
  So an NBA moneyline dog on its own second night reads 1 point less on the dog score - HALF the usual weight, on
  purpose: z 1.8 on wins, the placebo at 3.5%, about 500 cells read that day, and the dog slot's own replay rows are
  not on the study machine. A WEIGHT inside STUDY_CAP, never a gate, a hold or a size; no favorite read, spread or
  total moves; unread = 0. Its judge is the tracker tag sports_leads.NBA_SECOND_NIGHT_TAG at 60 graded.

TWO TRACKER LEADS the board never reads (sports.SCHED_LEADS_FROM):
  alt_hangover   S2: a hockey team's FIRST GAME AFTER A ROAD GAME IN DENVER / SALT LAKE CITY (inside 80 hours, tonight
                 under 3,300 ft) - its dog won 36 of 121 where the close expected 47.4 (z -2.2), -31.2% (train -34.0% /
                 held -29.7%, 8 of 9 seasons down, ESPN's open -19.9% on 53, a price-matched placebo 14 of 2,000);
                 still on the road 19 of 77 against 29.2. The NBA twin is nothing (71 of 204 against 72.0), the
                 second straight road game with no altitude is the pool (-6.1% on 2,611). 121 games.
  before_break   S7: a hockey team's LAST GAME BEFORE 3+ DAYS OFF (its next regular-season game starts 96+ hours
                 later) - its dog won 168 of 493 against 194.9 (z -2.5), -17.8% (train -14.7% / held -20.8%, the
                 open -20.1% on 169, placebo 28 of 2,000), 4+ days -22.2% on 233, on a back-to-back that night 41 of
                 153 against 59.5; two days off is the pool. The NBA twin leans the same way and is not clear (86 of
                 255 against 90.9). Read only when the team's NEXT game is on file - else unread, never a guess.
Not wired (the game files hold the schedule about four days out - these need it a week / two weeks out): the college
hoops small favorite in its last game before 7+ days off (S9) and the NFL game before the bye (S8) - SPORTS_FINDINGS."""
from datetime import datetime

HIGH_HOME = {"nhl": frozenset(("Avalanche", "Mammoth", "Utah Hockey Club", "Utah"))}   # the buildings a mile up
HANG_HOURS = 80               # tonight starts within this many hours of the game at altitude
LOW_M = 1000                  # ...in a building under 3,300 ft
BREAK_HOURS = 96              # "3+ days off": the next game starts this many hours or more after tonight's
_IDX = {}


def _t(iso):
    return datetime.strptime(str(iso)[:16], "%Y-%m-%dT%H:%M")


def hours(a, b):
    """Hours from start a to start b (None when either can't be read)."""
    try:
        return (_t(b) - _t(a)).total_seconds() / 3600.0
    except (TypeError, ValueError):
        return None


def season_of(start):
    y, m = int(str(start)[:4]), int(str(start)[5:7])
    return y if m >= 7 else y - 1


def _idx(games, lg):
    """{team: [(start, gid)] oldest first} - every game of the league that was or will be played (final / live / pre;
    a void game is no game), one pass a run."""
    key = (id(games), len(games or {}), lg)
    if key not in _IDX:
        if len(_IDX) > 6:
            _IDX.clear()
        by = {}
        for gid, g in (games or {}).items():
            if not str(g.get("id") or gid).startswith(lg + ":") or g.get("status") not in ("final", "live", "in", "pre"):
                continue
            s = str(g.get("start") or "")
            if len(s) < 16:
                continue
            for t in (g.get("home"), g.get("away")):
                by.setdefault(str(t), []).append((s, g.get("id") or gid))
        for v in by.values():
            v.sort()
        _IDX[key] = by
    return _IDX[key]


def last_game(games, lg, team, start):
    """The team's last game this season that started before `start` (the game dict), or None."""
    start = str(start or "")
    if len(start) < 16:
        return None
    lo = f"{season_of(start)}-07-01"
    mine = [x for x in _idx(games, lg).get(str(team)) or [] if lo <= x[0] < start]
    return (games or {}).get(mine[-1][1]) if mine else None


def second_night(games, lg, team, start):
    """True = the team's last game started inside the back-to-back clock (sports_form.B2B_HOURS) of tonight's; False =
    it did not; None = no earlier game this season on file / unread."""
    import sports_form
    g = last_game(games, lg, team, start)
    if not g:
        return None
    h = hours(g.get("start"), start)
    return None if h is None else 0 < h <= sports_form.B2B_HOURS


def altitude_hangover(games, lg, g, side):
    """True = `side`'s last game (inside HANG_HOURS) was a ROAD game in one of the league's mile-high buildings and
    tonight is under 3,300 ft and the team is not a mountain team itself; False = not; None = unread."""
    high = HIGH_HOME.get(lg)
    if not high or not g or side not in ("home", "away"):
        return None
    if g.get(f"{side}_name") in high:
        return False
    try:
        if float(g.get("elev")) >= LOW_M:
            return False
    except (TypeError, ValueError):
        return None
    p = last_game(games, lg, g.get(side), g.get("start"))
    if not p:
        return None
    h = hours(p.get("start"), g.get("start"))
    if h is None:
        return None
    return bool(0 < h <= HANG_HOURS and p.get("home_name") in high and str(p.get("home")) != str(g.get(side)))


def before_break(games, lg, team, start, gap=BREAK_HOURS):
    """True = the team's next game on file is a regular-season game that starts `gap`+ hours after `start`; False = it
    plays again sooner; None = no later game of its on file (the schedule on file doesn't reach that far, or the
    season is over - unread, never a guess) or the next game is not a regular-season game."""
    start = str(start or "")
    if len(start) < 16:
        return None
    by = _idx(games, lg)
    nxt = [x for x in by.get(str(team)) or [] if x[0] > start]
    if nxt:
        h = hours(start, nxt[0][0])
        if h is None:
            return None
        if h < gap:
            return False
        n = (games or {}).get(nxt[0][1]) or {}
        return True if str(n.get("stype") or "2") == "2" and season_of(nxt[0][0]) == season_of(start) else None
    return None                                              # (nothing after tonight on file: the season's end or the
    #                                                          file's edge - either way no "break" is claimed)
