"""🚑 WHAT A MISSING PLAYER IS WORTH (the owner, 10/2: "if the running backs are out and the wide receivers are out
and they got a bunch of backups, that changes everything" / the Red Wings without Dylan Larkin). The 10/2 studies
(our own box scores, 2021-26 regular seasons, the engine's own read replayed pre-game, vs a no-one-out control) - how
many points of win probability the engine's OWN read overstates a team when a key player is out:
  NFL      QB -8 (5 of 5 seasons), lead RB -3, a top-2 WR -3, two or more of those -10 (cap, never stacked)
  college  QB -3, two or more of QB / lead RB / top-2 WR -5 (RB / WR alone: the market and the ratings already have it)
  NHL      top point scorer -6, one of the top 2 -4, two of the top 3 -7, cap 8 (a backup goalie ~1: no weight)
  NBA      top scorer -9, two of the top 3 -11, cap 12 (every season the same way; the market prices it fully)
  MLB      a missing bat: noise - no weight
Key players come from the team's own recent box scores (no look-ahead): football its last 3 games (most pass attempts,
most rushing yards, top-2 receiving yards), hockey / hoops its last 10 (points). 'Out' = the injury report lists him
out / doubtful / suspended. Only the engine's OWN read moves (the market already prices most of it), and a starting QB
/ goalie the engine already treats as key keeps that path (the read goes to the market) - never counted twice."""
import json
import re

import sports_data as sd
import sports_roster as sr

WINDOW = {"nfl": 3, "ncaaf": 3, "nhl": 10, "nba": 10}
_TEAM = {}                                   # league -> {team id: [(start, gid, rows)]}


def _nm(x):
    return " ".join(re.sub(r"[^a-z ]", "", str(x or "").lower().replace(" jr", "").replace(" iii", "")
                           .replace(" ii", "")).split())


def _games(league):
    if league not in _TEAM:
        by = {}
        try:
            if league == "ncaab":                            # (11/18: college hoops is read for who MATTERS only - the
                import os                                    #  last box scores; this season's file, never six seasons)
                labs = sorted(f[len("ncaab_"):-7] for f in os.listdir(sr.DIR)
                              if f.startswith("ncaab_") and f.endswith(".csv.gz"))
                rows = sr.load(league, seasons=labs[-1:]) if labs else []
            else:
                rows = sr.load(league)
        except Exception:                                    # noqa: BLE001
            rows = []
        for r in rows:
            by.setdefault(r["team"], {}).setdefault(r["gid"], (r["start"], []))[1].append(r)
        _TEAM[league] = {t: sorted((s, gid, rs) for gid, (s, rs) in d.items()) for t, d in by.items()}
    return _TEAM[league]


def _num(x):
    try:
        return float(str(x).split("/")[-1] if "/" in str(x) else x)
    except (TypeError, ValueError):
        return 0.0


def key_players(games, league, team, before):
    """{"qb": name, "rb": name, "wr": [..2], "top": [..3]} from the team's last WINDOW real games before `before`."""
    n = WINDOW.get(league)
    if not n:
        return {}
    real = [(s, gid, rs) for s, gid, rs in _games(league).get(str(team), [])
            if s < before and str((games.get(gid) or {}).get("stype") or "2") in sd.REAL]
    last = real[-n:]
    tot = {}
    for _, _, rs in last:
        for r in rs:
            try:
                st = json.loads(r.get("stats") or "{}")
            except ValueError:
                continue
            t = tot.setdefault(r["player"], {})
            if league in ("nfl", "ncaaf"):
                t["pass"] = t.get("pass", 0) + _num(st.get("completions/passingAttempts"))
                t["rush"] = t.get("rush", 0) + _num(st.get("rushingYards"))
                t["rec"] = t.get("rec", 0) + _num(st.get("receivingYards"))
            else:
                t["pts"] = t.get("pts", 0) + (_num(st.get("points")) if league == "nba"
                                              else _num(st.get("goals")) + _num(st.get("assists")))
    if not tot:
        return {}
    top = lambda k, m: [p for p, v in sorted(tot.items(), key=lambda x: -x[1].get(k, 0)) if v.get(k, 0) > 0][:m]   # noqa: E731
    if league in ("nfl", "ncaaf"):
        qb = (top("pass", 1) or [None])[0]
        conf = chart_qb(league, team, before)        # 🏈 12/7: the chart-confirmed starter, never the fill-in with the
        if conf and qb and not match(qb, {_nm(conf)}):   # most passes (QB_CHART_REG_FROM)
            qb = conf
        return {"qb": qb, "rb": (top("rush", 1) or [None])[0], "wr": top("rec", 2)}
    return {"top": top("pts", 3)}


REGULARS = {"pass": 1, "rush": 2, "rec": 4, "tkl": 11}   # football: who actually plays (QB, 2 backs, 4 catchers, 11 tacklers)
PLAYED_WINDOW = {"nhl": 10, "mlb": 15}                   # hockey / baseball: the team's last N games...
PLAYED_MIN = 0.3                                         # ...a regular played in 30%+ of them (3 of 10 / 5 of 15)


def played_lately(games, league, team, before):
    """Normalized names of players who've actually been playing (in 30%+ of the team's last N box scores). None = no
    box scores (the old rule stays)."""
    real = [(s, gid, rs) for s, gid, rs in _games(league).get(str(team), [])
            if s < before and str(((games or {}).get(gid) or {}).get("stype") or "2") in sd.REAL]
    last = real[-PLAYED_WINDOW[league]:]
    if not last:
        return None
    seen = {}
    for _, _, rs in last:
        for p in {_nm(r["player"]) for r in rs}:
            seen[p] = seen.get(p, 0) + 1
    need = max(1, round(PLAYED_MIN * len(last)))
    return {p for p, k in seen.items() if k >= need} or None


NBA_ROTATION = 3                                         # hoops: played in 3+ of the team's last 10 games


def missed_lately(games, league, team, name, before, n=2):
    """10/23 (Air Force's QB L. Szarka, out since 10/10 - the backup started and won the last 2): a key player who sat
    the team's last `n` games is old news, never sold on a card as a fresh edge. False when we hold fewer box scores."""
    if snap_starter(league, team, name, before):             # 🧱 11/19: a lineman / corner the snap counts say STARTS
        return False                                         # is never 'sat lately' because no box score names him
    real = [(s, gid, rs) for s, gid, rs in _games(league).get(str(team), [])
            if s < before and str(((games or {}).get(gid) or {}).get("stype") or "2") in sd.REAL]
    if len(real) < n:
        return False
    return not any(match(name, {_nm(r["player"]) for r in rs}) for _, _, rs in real[-n:])


# 🧱 11/19 FABLE (the owner on the Colts +525 at the Texans - both starting tackles, a starting corner and a defensive
# tackle out, and the count read the Colts as the HEALTHIER side: "The starting fucking edges are key because then
# there's no pass protection ... This is not okay that we're not looking at this."). The box score names the QB, the
# backs, the catchers and the tacklers; an offensive lineman is in none of it. sports_starters reads who starts at
# every other spot (the snap counts: 70%+ of the snaps over the last 3 games, 50%+ up front on defense; else the depth
# chart's first string). unseen() = those men; plays() = the box score's regulars AND those men - what every card and
# the banged-up count read. No snap counts / no chart (college, a quiet source): the box score alone, as before.
def unseen(league, team, before):
    """{normalized name: (name, position, group)} - the starters the box score can't show ({} = none we can see)."""
    if league not in ("nfl", "ncaaf"):
        return {}
    try:
        import sports_starters
        return sports_starters.starters(league, str(team), before) or {}
    except Exception:                                        # noqa: BLE001 - the box-score rule stands
        return {}


def snap_starter(league, team, name, before):
    """(name, position, group) when this man is one of the starters the box score can't show, else None."""
    st = unseen(league, team, before)
    if not st:
        return None
    try:
        import sports_starters
        return sports_starters.find(st, name)
    except Exception:                                        # noqa: BLE001
        return None


def plays(games, league, team, before):
    """Everyone who actually plays: regulars() plus, in football, the starters a box score can't show (unseen). None
    when neither source can say."""
    reg = regulars(games, league, team, before)
    more = set(unseen(league, team, before))
    if reg is None and not more:
        return None
    return set(reg or ()) | more


SAME_MAN_KNOWN = True    # 🪪 12/29: two names the team's own box scores BOTH hold are two men, never one (False = as before)
_KNOWN = {}


def known_names(league, team):
    """Every normalized player name this team's box scores hold - the men we know are real and distinct."""
    k = (league, str(team))
    if k not in _KNOWN:
        try:
            _KNOWN[k] = {_nm(r.get("player")) for _, _, rs in _games(league).get(str(team), []) for r in rs} - {""}
        except Exception:                                    # noqa: BLE001 - no box scores: nothing is known
            _KNOWN[k] = set()
    return _KNOWN[k]


def match(name, pool, known=None):
    """Is this player in `pool` (normalized names from the box scores / the report)? The exact name, else the ONE pool
    name with the same last name whose first name starts the same way ('Mike Hughes' ~ 'Michael Hughes', "Brenton
    'Inky' Jones" ~ 'Brenten Jones', 'Kait Wheaton' ~ 'Kai Wheaton' - the 10/3 sweep: 23 of 485 official-report names
    were spelled differently from ESPN's box score, so a starter ruled out wasn't counted). Two candidates = no guess."""
    n = _nm(name)
    if not pool or not n:
        return False
    if n in pool:
        return True
    w = n.split()
    if len(w) < 2:
        return False
    k = 1 if len(w[0]) == 1 else 2                         # 'J. Dawson' (an injury page's short name) ~ 'Jalen Dawson'
    close = [p for p in pool if len(q := p.split()) >= 2 and q[-1] == w[-1] and q[0][:k] == w[0][:k]]
    if len(close) != 1:
        return False
    if SAME_MAN_KNOWN and known and n in known and close[0] in known:
        return False        # 🪪 12/29 (Oregon, the Alamo Bowl: QB 'Dante Moore' on the out list read as WR 'Dakorien
    #                         Moore' - same last name, both start 'Da'): `known` = the team's own box-score names; two
    #                         names the boxes both hold are two men - a spelling variant is one the boxes DON'T hold
    return True


def regulars(games, league, team, before):
    """Players who actually play for this team - football (its last 3 real games' box scores): the QB, the top 2 ball
    carriers, top 4 pass catchers, top 11 tacklers; hoops (its last 10): the rotation, anyone who played 3+ of them -
    normalized names. None = no box scores / not a league this covers (the old rule stays).
    (10/3, the owner: Saturday's board had NO college picks - college availability reports list backup linemen,
    redshirts and walk-ons, so nearly every team tripped '2+ out'. Only players who play count now.)"""
    if league in PLAYED_WINDOW:                              # hockey / baseball (10/3, the owner: "a lot of these times
        return played_lately(games, league, team, before)    # the teams still be doing good without them" - a player
    if league not in ("nfl", "ncaaf", "nba"):                # on the 10-day IL who hasn't played lately isn't a factor)
        return None
    real = [(s, gid, rs) for s, gid, rs in _games(league).get(str(team), [])
            if s < before and str(((games or {}).get(gid) or {}).get("stype") or "2") in sd.REAL]
    last = real[-WINDOW[league]:]
    if league == "nba":
        played = {}
        for _, _, rs in last:
            for r in rs:
                try:
                    st = json.loads(r.get("stats") or "{}")
                except ValueError:
                    continue
                if _num(st.get("minutes")) > 0:
                    played[_nm(r["player"])] = played.get(_nm(r["player"]), 0) + 1
        if not played:
            return None
        return {p for p, k in played.items() if k >= min(NBA_ROTATION, len(last))}
    tot = {}
    for _, _, rs in last:
        for r in rs:
            try:
                st = json.loads(r.get("stats") or "{}")
            except ValueError:
                continue
            t = tot.setdefault(r["player"], {})
            t["pass"] = t.get("pass", 0) + _num(st.get("completions/passingAttempts"))
            t["rush"] = t.get("rush", 0) + _num(st.get("rushingAttempts"))
            t["rec"] = t.get("rec", 0) + _num(st.get("receptions"))
            t["tkl"] = t.get("tkl", 0) + _num(st.get("totalTackles"))
    if not tot:
        return None
    out = set()
    conf = chart_qb(league, team, before)            # 🏈 12/7 (QB_CHART_REG_FROM): the chart-confirmed starter is the
    for k, n in REGULARS.items():                    # regular at quarterback - the fill-in with the most passes is not
        if k == "pass" and conf:
            out.add(_nm(conf))
            continue
        out |= {_nm(p) for p, v in sorted(tot.items(), key=lambda x: -x[1].get(k, 0))[:n] if v.get(k, 0) > 0}
    return out


QB_MIN_ATT = 8      # 🏈 11/7 daily study (results/studies/daily_1107/s1b_followups.py): a game's QB = its top passer, 8+ attempts


def qbs_used(games, league, team, before, rows=None):
    """🏈 11/7: {"n": distinct quarterbacks this season, "games": box games, "names": [in order of first start]} - a
    game's QB is its top passer by attempts (QB_MIN_ATT+), this season's real games before `before` only. None when the
    box scores hold under 2 such games (unknown, never a guess). `rows` = [(start, gid, rows)] for the tests."""
    if league not in ("nfl", "ncaaf"):
        return None
    before = str(before or "")
    if len(before) < 7:
        return None
    y, m = int(before[:4]), int(before[5:7])
    since = f"{y if m >= 7 else y - 1}-07-01"
    src = rows if rows is not None else _games(league).get(str(team), [])
    names = []
    n = 0
    for s, gid, rs in sorted(src, key=lambda x: x[0]):
        if not since <= s < before or str(((games or {}).get(gid) or {}).get("stype") or "2") not in sd.REAL:
            continue
        best, att = None, 0
        for r in rs:
            if r.get("group") != "passing":
                continue
            try:
                a = int(str(json.loads(r.get("stats") or "{}").get("completions/passingAttempts", "0/0")).split("/")[1])
            except (ValueError, IndexError, TypeError):
                continue
            if a > att:
                best, att = (r.get("pid") or r.get("player"), r.get("player") or ""), a
        if best is None or att < QB_MIN_ATT:
            continue
        n += 1
        if best[0] not in [x[0] for x in names]:
            names.append(best)
    if n < 2:
        return None
    return {"n": len(names), "games": n, "names": [nm for _, nm in names]}


def qb_changed(games, league, team, before, rows=None, last=2):
    """🏈 11/11 (the owner's OK on the 11/7 study): did the team's quarterback CHANGE in its last `last` games - the top
    passer (QB_MIN_ATT+ attempts) of any of them is not the top passer of the game before it? From the box scores of
    this season's real games before `before`; None when they hold under last + 1 such games (unknown, never a guess).
    -> {"changed": bool, "names": [the last last + 1 QBs, oldest first]} or None. `rows` as qbs_used."""
    if league not in ("nfl", "ncaaf"):
        return None
    before = str(before or "")
    if len(before) < 7:
        return None
    y, m = int(before[:4]), int(before[5:7])
    since = f"{y if m >= 7 else y - 1}-07-01"
    src = rows if rows is not None else _games(league).get(str(team), [])
    seq = []
    for s, gid, rs in sorted(src, key=lambda x: x[0]):
        if not since <= s < before or str(((games or {}).get(gid) or {}).get("stype") or "2") not in sd.REAL:
            continue
        best, att = None, 0
        for r in rs:
            if r.get("group") != "passing":
                continue
            try:
                a = int(str(json.loads(r.get("stats") or "{}").get("completions/passingAttempts", "0/0")).split("/")[1])
            except (ValueError, IndexError, TypeError):
                continue
            if a > att:
                best, att = (r.get("pid") or r.get("player"), r.get("player") or ""), a
        if best is not None and att >= QB_MIN_ATT:
            seq.append(best)
    if len(seq) < last + 1:
        return None
    tail = seq[-(last + 1):]
    return {"changed": any(tail[i][0] != tail[i + 1][0] for i in range(last)), "names": [nm for _, nm in tail]}


INT_LUCK_MIN_GAMES = 5                                   # 🏈 11/4 daily study 1: the season INT margin needs 5+ box games


def int_margin(games, league, team, before, rows=None):
    """🏈 11/4 daily study 1: {"margin": interceptions made minus thrown A GAME this season, "games": n} for a football
    team from its box scores before `before` (this season's real games only, INT_LUCK_MIN_GAMES+ of them), or None
    (no box scores / too few = unknown, never a guess). The box holds interceptions thrown (the passing group) and
    made (the interceptions group) - no fumbles. `rows` = [(start, gid, rows)] for the tests (else the saved box files)."""
    if league not in ("nfl", "ncaaf"):
        return None
    before = str(before or "")
    if len(before) < 7:
        return None
    y, m = int(before[:4]), int(before[5:7])
    since = f"{y if m >= 7 else y - 1}-07-01"
    src = rows if rows is not None else _games(league).get(str(team), [])
    real = [(s, gid, rs) for s, gid, rs in src if since <= s < before
            and str(((games or {}).get(gid) or {}).get("stype") or "2") in sd.REAL]
    if len(real) < INT_LUCK_MIN_GAMES:
        return None
    made = thrown = 0.0
    for _, _, rs in real:
        for r in rs:
            try:
                st = json.loads(r.get("stats") or "{}")
            except ValueError:
                continue
            if r.get("group") == "passing":
                thrown += _num(st.get("interceptions"))
            elif r.get("group") == "interceptions":
                made += _num(st.get("interceptions"))
    return {"margin": round((made - thrown) / len(real), 2), "games": len(real)}


YARD_LUCK_MIN_GAMES = 3                                  # 🏈 11/10 daily studies 4 / 8 (results/studies/daily_1110/s4_s8 +
YARD_LUCK_SLOPE = {"nfl": 0.0695, "ncaaf": 0.1089}       # s4b): points of margin per yard of margin, fit on 2021-22 only


def _yards(rs):
    """Passing + rushing yards in one team's box rows (None if the box carries neither)."""
    y, seen = 0.0, False
    for r in rs:
        g = r.get("group")
        if g not in ("passing", "rushing"):
            continue
        try:
            st = json.loads(r.get("stats") or "{}")
        except ValueError:
            continue
        v = st.get("passingYards" if g == "passing" else "rushingYards")
        if v is None or str(v).strip() == "":
            continue
        y += _num(v)
        seen = True
    return y if seen else None


def yard_luck(games, league, team, before, rows=None):
    """🏈 11/10 daily studies 4 / 8: {"luck": the team's point margin a game MINUS what its yard margin a game says it
    should be (YARD_LUCK_SLOPE), "games": n} this season before `before` - a game counts when both teams' box scores
    (passing + rushing yards) and the final score are on file, YARD_LUCK_MIN_GAMES+ of them; else None (unknown, never a
    guess). Big plus = the scoreboard has run ahead of the yards (returns, fumbles, red-zone luck - what the public
    reads as 'they just win'). `rows` = {team: [(start, gid, rows)]} for the tests (else the saved box files)."""
    if league not in YARD_LUCK_SLOPE:
        return None
    before = str(before or "")
    if len(before) < 7:
        return None
    y, m = int(before[:4]), int(before[5:7])
    since = f"{y if m >= 7 else y - 1}-07-01"
    src = rows if rows is not None else _games(league)
    n, pm, ym = 0, 0.0, 0.0
    for s, gid, rs in src.get(str(team), []):
        if not (since <= s < before):
            continue
        g = (games or {}).get(gid) or {}
        if str(g.get("stype") or "2") not in sd.REAL or g.get("status") != "final":
            continue
        home = str(g.get("home")) == str(team)
        opp = str(g.get("away") if home else g.get("home"))
        theirs = next((r2 for s2, gid2, r2 in src.get(opp, []) if gid2 == gid), None)
        if not theirs:
            continue
        mine_y, their_y = _yards(rs), _yards(theirs)
        if mine_y is None or their_y is None:
            continue
        try:
            hs, as_ = float(g["home_score"]), float(g["away_score"])
        except (KeyError, TypeError, ValueError):
            continue
        n += 1
        pm += (hs - as_) if home else (as_ - hs)
        ym += mine_y - their_y
    if n < YARD_LUCK_MIN_GAMES:
        return None
    return {"luck": round(pm / n - YARD_LUCK_SLOPE[league] * ym / n, 1), "games": n}


def _gone(status):
    """Ruled out: out / doubtful / a short IL stint, or long-term (injured reserve, suspended, out for the season) - a
    key player here PLAYED in the team's last games, so a fresh trip to IR is a new absence the results don't hold yet
    (the 10/3 sweep: a lead back put on injured reserve midweek was weighed as playing)."""
    s = str(status).lower()
    return any(x in s for x in sd.SHORT_TERM + sd.LONG_OUT)


QB_CALL_KEY_FROM = "2026-12-07"   # 🏈 12/7 pre-board check (the Cowboys +236 Dog: "opponent missing key players: QB Drew
#   Lock (their read -3)"): key_players takes the man with the most passes over the last few box scores - Drew Lock, the
#   Seahawks' fill-in for two of the last three - while Sam Darnold started the last game and ESPN's depth chart has him
#   first (qb_calls.json 'chart + last start'). From the games of this date the QB in the absence weight is the engine's
#   own call for THIS game when the chart confirmed him (sports_qb.call, logged per game / side); no chart call = the box
#   scores as before. None = off.
_CALLS = {}


def called_qb(g, side):
    """The chart-confirmed QB the engine called for this game and side (qb_calls.json, how 'chart ...'), else None."""
    if QB_CALL_KEY_FROM is None or (g.get("start") or "")[:10] < QB_CALL_KEY_FROM:
        return None
    if "log" not in _CALLS:
        try:
            import sports_qb
            with open(sports_qb.CALLS) as f:
                _CALLS["log"] = json.load(f)
        except Exception:                            # noqa: BLE001 - no log = no call
            _CALLS["log"] = {}
    c = ((_CALLS["log"].get(str(g.get("id"))) or {}).get(side)) or {}
    if c.get("called") and str(c.get("how") or "").startswith("chart"):
        return c["called"]
    return None


QB_CHART_REG_FROM = "2026-12-08"   # 🏈 12/7 daily board check - THE REST OF THE FILL-IN CLASS. The morning's two fixes
#   (sports_players.CHART_OVER_REG_FROM, QB_CALL_KEY_FROM above) took the fill-in out of "the starting QB is out" and out
#   of the absence weight. Two more readers still took "the man with the most passes in the last 3 box scores" for the
#   quarterback: key_players itself (the card check's man_weight - an out Drew Lock weighed 4, "the quarterback", and an
#   out Sam Darnold 0) and regulars (who counts in the banged-up count / who matters on a card: Lock was a "regular",
#   Darnold - the chart's starter, who started the last game - was not). For a game starting on / after this date both
#   read the engine's own chart-confirmed call for that game (qb_calls.json, how 'chart ...') when there is one; no
#   confirmed call = the box scores as before. None = off.
_CHART_QB = {}


def chart_qb(league, team, before):
    """The chart-confirmed QB the engine called for `team`'s game starting `before` (qb_calls.json, how 'chart ...'),
    or None. The file is keyed by game and side and carries no team id, so the side is the one whose called man is in
    THIS team's own box scores (a confirmed call always started the team's last game)."""
    before = str(before or "")
    if QB_CHART_REG_FROM is None or league not in ("nfl", "ncaaf") or before[:10] < QB_CHART_REG_FROM:
        return None
    k = (league, str(team), before[:16])
    if k in _CHART_QB:
        return _CHART_QB[k]
    if "log" not in _CALLS:
        try:
            import sports_qb
            with open(sports_qb.CALLS) as f:
                _CALLS["log"] = json.load(f)
        except Exception:                            # noqa: BLE001 - no file = no call
            _CALLS["log"] = {}
    mine = {_nm(r["player"]) for _, _, rs in _games(league).get(str(team), [])[-WINDOW[league]:] for r in rs
            if r.get("group") == "passing"}
    got = None
    for gid, sides in _CALLS["log"].items():
        if not str(gid).startswith(league + ":") or not isinstance(sides, dict):
            continue
        for c in sides.values():
            if (str(c.get("start") or "")[:16] == before[:16] and c.get("called")
                    and str(c.get("how") or "").startswith("chart") and match(c["called"], mine)):
                got = c["called"]
    if len(_CHART_QB) > 4000:
        _CHART_QB.clear()
    _CHART_QB[k] = got
    return got


def penalty(games, g, side, injuries, skip_qb=False):
    """(points of win prob off this side's OWN read, [who's out]) - 0 when nobody key is out."""
    lg = g.get("league")
    if lg not in WINDOW:
        return 0.0, []
    inj = (injuries or {}).get(lg)
    rows = sd._team_rows(inj, g[side], g[side + "_name"])
    out = {_nm(r[0]) for r in rows if _gone(r[2])}
    thru = set()                                     # 🏀 10/30: a questionable man the board treats as PLAYING (he plays
    if lg == "nba":                                  # through it - sports_questionable): no hold, so his 1-in-5 chance
        try:                                         # to sit is weighed here instead
            import sports
            thru = {_nm(r[0]) for r in rows if not _gone(r[2]) and any(x in str(r[2]).lower() for x in sd.UNSURE)
                    and sports.NBA_PLAYS_THROUGH and __import__("sports_questionable").usually_plays(r[0])}
        except Exception:                            # noqa: BLE001
            thru = set()
    if not out and not thru:
        return 0.0, []
    if thru:
        base = penalty(games, g, side, {lg: {g[side]: [r for r in rows if _nm(r[0]) not in thru]}}, skip_qb)
        worst = penalty(games, g, side, {lg: {g[side]: [r for r in rows if _nm(r[0]) not in thru]
                                                      + [(r[0], r[1], "Out") for r in rows if _nm(r[0]) in thru]}}, skip_qb)
        import sports_questionable as sq
        return base[0] + (1 - sq.USUALLY_PLAYS) * max(0.0, worst[0] - base[0]), base[1]
    kp = key_players(games, lg, g[side], g.get("start") or "9")
    known = known_names(lg, g[side])                 # 🪪 12/29: the men the box scores hold - two of them are never one
    is_out = lambda p: p is not None and match(p, out, known)   # noqa: E731
    if lg in ("nfl", "ncaaf") and kp.get("qb"):      # 🏈 12/7: the QB is the engine's own call for THIS game when the
        conf = called_qb(g, side)                    # depth chart confirmed him - never the fill-in with the most passes
        if conf and not match(kp["qb"], {_nm(conf)}) and not is_out(conf):
            kp = {**kp, "qb": conf}
    if lg in ("nfl", "ncaaf"):
        roles = [("QB", kp.get("qb"))] if not skip_qb else []
        roles += [("RB", kp.get("rb"))] + [("WR", w) for w in kp.get("wr") or []]
        seen_ = set()                                # (11/4 audit: one man, one role - C Michigan's Angel Flores was
        roles_ = []                                  #  the QB AND the 'RB' (his rushing yards) and counted twice)
        for r, p in roles:
            if p is not None and _nm(p) not in seen_:
                seen_.add(_nm(p))
                roles_.append((r, p))
        roles = roles_
        if lg == "ncaaf":                            # (11/4 audit: a college key man who ALREADY MISSED the team's last
            roles = [(r, p) for r, p in roles        #  game is no fresh hole - results/studies/audit_1104/qb_known_out:
                     if not missed_lately(games, lg, g[side], p, g.get("start") or "9", n=1)]   # the QB out again
            #   +0.1 pts vs the own read on 1,398 (the fresh one -3.0 on 1,309 = the built -3). The NFL's 'known' QB out
            #   still runs -3.1 on 400 (5 of 6 seasons) - the NFL keeps the weight.
        gone = [(r, p) for r, p in roles if is_out(p)]
        kinds = {r for r, _ in gone}
        if lg == "nfl":
            pts = 10 if len(kinds) >= 2 else 8 if "QB" in kinds else 3 if kinds else 0
        else:
            pts = 5 if len(kinds) >= 2 else 3 if "QB" in kinds else 0
        #   (11/16 EVERY FACT TRUE: the 11/15 Packers read said "WR T.J. Hockenson" - a tight end; a top-2 pass catcher
        #    the report lists at another spot is named by the report's own position, never a made-up one)
        rpos = {_nm(r[0]): str(r[1] or "").upper() for r in rows}

        def label(r, p):
            hit = next((v for k, v in rpos.items() if match(p, {k}, known)), "")
            return hit if r != "QB" and hit in ("TE", "RB", "WR", "FB", "HB") else r
        return pts / 100, [f"{label(r, p)} {p}" for r, p in gone]
    top = kp.get("top") or []
    gone = [p for p in top if is_out(p)]
    if not gone:
        return 0.0, []
    if lg == "nhl":
        pts = max(6 if top and is_out(top[0]) else 4 if any(is_out(p) for p in top[:2]) else 0,
                  7 if len(gone) >= 2 else 0)
        pts = min(pts, 8)
    else:
        pts = min(max(9 if is_out(top[0]) else 0, 11 if len(gone) >= 2 else 0), 12)
    return pts / 100, gone


# 🚑 11/18, the owner on the Nuggets card ("⚠️ Biggest knock on Nuggets: Nuggets go without Julian Strawther (G)" - a bench
# guard who had been out for weeks): "Strawther is not a key player ... This needs to be fixed permanently." A card names a
# man as OUT - as our knock or as a reason against them - only when he MATTERS, in every league, and never when he has
# been gone so long the team's results already hold it:
#   NBA            a top-3 scorer of the last 10 box scores, or a man who started 3+ of them
#   college hoops  one of the 5 men with the most minutes over the last 5 box scores
#   hockey         a top-6 forward / top-4 defenseman by ice time over the last 10 box scores, or the goalie who started
#                  the most of them
#   football       the box scores' regulars (the QB, top 2 backs, top 4 catchers, top 11 tacklers - regulars) and, from
#                  11/19, the starters a box score can't show - the offensive line, the corners / safeties, the men
#                  up front on defense (sports_starters: the snap counts, else the depth chart's first string - plays)
#   long-term      he played in none of the team's last LONG_GONE box scores: old news, never a card line
MATTERS_WINDOW = {"nba": 10, "ncaab": 5, "nhl": 10}
MATTERS_TOP = {"nba": 3, "ncaab": 5}
NHL_TOP_F, NHL_TOP_D = 6, 4
LONG_GONE = {"nba": 5, "ncaab": 5, "nhl": 5, "nfl": 2, "ncaaf": 2}


def _real(games, league, team, before):
    return [(s, gid, rs) for s, gid, rs in _games(league).get(str(team), [])
            if s < before and str(((games or {}).get(gid) or {}).get("stype") or "2") in sd.REAL]


def _toi(x):
    try:
        m, s = str(x or "0:0").split(":")[:2]
        return int(m) + int(s) / 60
    except (TypeError, ValueError):
        return 0.0


def who_matters(games, league, team, before):
    """Normalized names of the men whose absence is worth a card line (the table above). None = no box scores on file
    for the team / a league this doesn't cover - nothing is claimed either way."""
    if league in ("nfl", "ncaaf"):
        return plays(games, league, team, before)            # (11/19: the linemen / corners the snap counts name too)
    n = MATTERS_WINDOW.get(league)
    if not n:
        return None
    last = _real(games, league, team, before)[-n:]
    if not last:
        return None
    tot, starts, pos_of = {}, {}, {}
    for _, _, rs in last:
        for r in rs:
            try:
                st = json.loads(r.get("stats") or "{}")
            except ValueError:
                continue
            p = _nm(r["player"])
            pos_of[p] = str(r.get("pos") or "").upper()
            t = tot.setdefault(p, {"pts": 0.0, "min": 0.0, "toi": 0.0, "gp": 0})
            t["pts"] += _num(st.get("points"))
            t["min"] += _num(st.get("minutes"))
            t["toi"] += _toi(st.get("timeOnIce"))
            if _num(st.get("minutes")) > 0 or _toi(st.get("timeOnIce")) > 0:
                t["gp"] += 1
            if str(r.get("starter")) == "1":
                starts[p] = starts.get(p, 0) + 1
    if not tot:
        return None
    top = lambda ps, k, m: {p for p in sorted(ps, key=lambda q: -tot[q][k])[:m] if tot[p][k] > 0}   # noqa: E731
    if league == "nba":
        return top(tot, "pts", MATTERS_TOP["nba"]) | {p for p, k in starts.items() if k >= min(3, len(last))}
    if league == "ncaab":
        return top(tot, "min", MATTERS_TOP["ncaab"])
    per = lambda p: tot[p]["toi"] / max(1, tot[p]["gp"])     # noqa: E731 (ice time a game he dressed for)
    reg = [p for p in tot if pos_of.get(p) != "G" and tot[p]["gp"] >= max(1, round(0.3 * len(last)))]
    fwd = sorted((p for p in reg if pos_of.get(p) != "D"), key=lambda p: -per(p))[:NHL_TOP_F]
    dmen = sorted((p for p in reg if pos_of.get(p) == "D"), key=lambda p: -per(p))[:NHL_TOP_D]
    g1 = sorted((p for p in tot if pos_of.get(p) == "G"), key=lambda p: (-starts.get(p, 0), -tot[p]["toi"]))[:1]
    return set(fwd) | set(dmen) | set(g1)


def gone_long(games, league, team, name, before):
    """Has he sat the team's last LONG_GONE box scores (old news - the team's results already hold it)? False when we
    hold fewer box scores than that."""
    n = LONG_GONE.get(league)
    if not n:
        return False
    if snap_starter(league, team, name, before):             # (11/19: a starter by the snap counts just played)
        return False
    real = _real(games, league, team, before)
    if len(real) < n:
        return False
    return not any(match(name, {_nm(r["player"]) for r in rs}) for _, _, rs in real[-n:])


def matters(games, league, team, name, before):
    """Is this man's absence worth a card line: True / False, or None when the box scores can't say."""
    pool = who_matters(games, league, team, before)
    if pool is None:
        return None
    if gone_long(games, league, team, name, before):
        return False
    return bool(match(name, pool))
