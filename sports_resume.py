"""🏆 THE RESUME DOG (12/3 daily studies S1 -> f1; results/studies/daily_1203/ s_today.py / s_follow.py; ESPN's close,
D1-vs-D1 regular season 2018-26, a walk-forward rating - nothing from after the game).

  WHAT WAS ASKED. The cards sell a dog with its best win ("🏆 ... beat a team rated above tonight's opponent") - a
  fact pool built for words and never put against the price. The cell, fixed before the run: a college hoops dog
  +100..+350 rated BELOW tonight's favorite that already BEAT a team rated above that favorite, while the favorite
  already LOST to a team rated below the dog - both teams 5+ D1 games in. The resume a tout quotes.
  WHAT CAME BACK. That dog won 1,288 of 3,844 where the no-vig close expected 1,377.2 (z -3.0), -11.2% flat against
  -5.9% for the other dogs rated below their favorite (train 2018-21 -15.1% / held 2022-26 -8.3%; ESPN's open -9.4%
  on 1,453; a price-matched random set as bad 10 of 2,000). The market pays for the resume and then some.
  THE CONTROLS (run after, said so): it is not the built cold dog (no 5+ game skid: -10.4% on 3,641) and not the
  upset hangover (the win older than the last game: -11.9% on 3,407). It IS league play and it IS away from home:
  January-March on the road or a neutral floor 833 of 2,748 against 939.4 expected (z -4.3), -15.6% (train -18.3% /
  held -13.6%; the open -12.8% on 1,097; placebo 0 of 2,000; by season -14 / -25 / -6 / -22 / -21 / -14 / -18 / +1 -
  7 of 8 down, the last one flat) against -5.0% on 3,364 for the dogs without the resume on the same floors; at home
  in those months -3.5% on 848 (nothing); November-December +11.9% on 248 (the other way, and small).
  THE FOOTBALL TWIN: the NFL dog that beat a team rated above tonight's favorite 154 of 493 against 173.7 (z -1.9),
  -17.7% (train -10.7% / held -23.1%); college football says nothing (205 of 565 against 198.9).
  WHERE IT MEETS THE ENGINE: sports.ncaab_resume_pts takes 1 point off that dog's score (dog_spots, inside
  STUDY_CAP) for a January-March game away from home - HALF the usual weight on purpose: the month / floor cut came
  out of the control table, the last full season is flat, about 730 cells were read that day, and the board's own
  replay rows were not re-run with it. A weight, never a gate.

  A LEAD FROM THE SAME DAY (S7 -> f7n), never read by the board: the NBA road dog +100..+350 facing a home team that
  lost its last 3 home games won 135 of 299 where the close expected 111.7 (z +2.8), +16.4% (train +20.4% / held
  +12.0%, 7 of 8 seasons up, the open +6.0% on 102, a price-matched set as good 7 of 2,000); not the cold-team skid
  (the home team NOT on a 5+ losing streak: +13.8% on 230). No college or hockey twin.
Unknown (no D1 set, a team under 5 D1 games, a rating we do not hold) = no read."""
import math

K, HFA = 20.0, 60.0          # the study's walk: K 20 with the log of the margin, 60 points of home floor, a third of the
MIN_GAMES = 5                # gap to 1500 off each new season; both teams this many D1 games in
L3_GAMES = 6                 # the NBA lead: both teams this many games in
_C = {}


def season_of(start):
    y, m = int(str(start)[:4]), int(str(start)[5:7])
    return y if m >= 7 else y - 1


def _walk(games):
    """(r, hist): r = {team: rating now}, hist[(season, team)] = [(start, opponent, margin)] of its regular-season
    D1-vs-D1 games, oldest first. One pass a run; None when the D1 set can't be told."""
    key = (id(games), len(games or {}))
    if _C.get("key") == key:
        return _C.get("walk")
    _C["key"], _C["walk"] = key, None
    import sports_model as sm
    import sports_ncaab_roster as nr
    d1 = nr.d1_set(games)
    if not d1:
        return None
    r, seas, hist = {}, {}, {}
    for g in sm.finals(games, "ncaab"):
        h_, a_ = str(g["home"]), str(g["away"])
        try:
            m = float(g["home_score"]) - float(g["away_score"])
            s = season_of(g["start"])
        except (TypeError, ValueError):
            continue
        for t in (h_, a_):
            if seas.get(t) != s:
                r[t] = 1500 + (r.get(t, 1500) - 1500) * (2 / 3)
                seas[t] = s
        if h_ not in d1 or a_ not in d1:
            continue                                         # (a game with a non-D1 school moves no rating)
        rh, ra = r[h_], r[a_]
        pe = 1 / (1 + 10 ** (-((rh - ra) + (0 if str(g.get("neutral")) == "1" else HFA)) / 400))
        d = K * math.log(abs(m) + 1) * ((1.0 if m > 0 else 0.0 if m < 0 else 0.5) - pe)
        r[h_], r[a_] = rh + d, ra - d
        if str(g.get("stype") or "2") == "2":
            hist.setdefault((s, h_), []).append((g["start"], a_, m))
            hist.setdefault((s, a_), []).append((g["start"], h_, -m))
    _C["walk"] = (r, hist)
    return _C["walk"]


def read(games, me, them, start):
    """The resume read for `me` against `them` in the game that starts at `start`:
    {"below": me is rated below them, "wins": D1 wins this season over teams rated above THEM, "their_losses": their
    D1 losses this season to teams rated below ME, "resume": below and both}. None = unknown."""
    w = _walk(games)
    if not w:
        return None
    r, hist = w
    me, them, s = str(me), str(them), season_of(start)
    a = [x for x in hist.get((s, me)) or [] if x[0] < start]
    b = [x for x in hist.get((s, them)) or [] if x[0] < start]
    if len(a) < MIN_GAMES or len(b) < MIN_GAMES or me not in r or them not in r:
        return None
    wins = sum(1 for _, o, m in a if m > 0 and r.get(o, 1500.0) > r[them])
    tl = sum(1 for _, o, m in b if m < 0 and r.get(o, 1500.0) < r[me])
    below = r[me] < r[them]
    return {"below": below, "wins": wins, "their_losses": tl, "resume": bool(below and wins and tl)}


def home_lost3(games, lg, g):
    """The NBA lead's read: True when the HOME team of game g lost its last 3 home games this season (a true home
    floor each time) with both teams L3_GAMES+ regular-season games in; False when it did not; None = unknown."""
    if not g or str(g.get("neutral")) == "1":
        return None
    start, home, away = str(g.get("start") or ""), str(g.get("home")), str(g.get("away"))
    if len(start) < 10:
        return None
    s = season_of(start)
    n = {home: 0, away: 0}
    res = []
    for x in (games or {}).values():
        if x.get("league") != lg or x.get("status") != "final" or str(x.get("stype") or "2") != "2":
            continue
        xs = str(x.get("start") or "")
        if len(xs) < 10 or xs >= start or season_of(xs) != s:
            continue
        for t in (str(x.get("home")), str(x.get("away"))):
            if t in n:
                n[t] += 1
        if str(x.get("home")) == home and str(x.get("neutral")) != "1":
            try:
                res.append((xs, float(x["home_score"]) > float(x["away_score"])))
            except (TypeError, ValueError, KeyError):
                continue
    if n[home] < L3_GAMES or n[away] < L3_GAMES or len(res) < 3:
        return None
    return not any(w for _, w in sorted(res)[-3:])
