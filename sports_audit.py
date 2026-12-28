"""🔎 THE DAILY PICK AUDIT (the owner, 10/2: "we need to put a review on the engine's picks every day to make sure it
made the picks with the right data and the right decisions" - after the Steelers card called two BACKUP QBs the
starters). Every graded pick of a day, checked against what really happened:
  - every player we said was OUT: did he play? (the game's box score)  -> FLAG: false injury data
  - the QB / goalie we read as the starter vs who really started      -> FLAG: wrong starter
  - units: a lean never carries units; a thin edge is ½u              -> FLAG: wrong size
  - the price we posted vs the close (did we beat the market?)        -> the CLV line
Writes data/sports/pick_audit.json; runs every hour on the last 3 days (box scores land a few hours after a game).
No Claude usage - the engine checks itself."""
import csv
import glob
import gzip
import json
import os
import re
from datetime import datetime, timezone

import sports_data as sd
import sports_model as sm

PATH = os.path.join(sd.DATA, "pick_audit.json")
_ROSTER = {}


def _nm(x):
    return " ".join(str(x or "").lower().replace(".", "").replace(" jr", "").replace(" sr", "").replace(" iii", "")
                    .replace(" ii", "").split())


def played(league, gid):
    """{normalized names} of everyone in the game's box score, or None when we don't hold it yet."""
    key = league
    if key not in _ROSTER:
        rows = {}
        for f in sorted(glob.glob(os.path.join(sd.DATA, "roster", f"{league}_*.csv.gz")))[-1:]:
            try:
                with gzip.open(f, "rt", newline="") as fh:
                    for r in csv.DictReader(fh):
                        rows.setdefault(r.get("gid"), set()).add(_nm(r.get("player")))
            except (OSError, EOFError, ValueError):
                continue
        _ROSTER[key] = rows
    return _ROSTER[key].get(gid)


def _started(league, gid, team):
    """The QB / goalie who really started for `team` in this game (our box scores), or None."""
    import sports_players as sp
    for r in sp.CACHE.get(league) or []:
        if r.get("gid") == gid and str(r.get("team")) == str(team):
            return r.get("player")
    return None


SEEN = re.compile(r"^(.*?) \((.*?)\)$")


STREAK = re.compile(r"(\d+) straight (?:W's|wins|Ws)", re.I)
NAMED_OUT = re.compile(r"(?:no|without|down|out:?)\s+([A-Z][a-z]+(?: [A-Z][a-zA-Z'\.-]+)+)")


def _streak(games, league, team, before):
    """The team's current win streak going into `before` (finals only)."""
    res = []
    for g in sorted((g for g in games.values() if g.get("league") == league and g.get("status") == "final"
                     and team in (g.get("home"), g.get("away")) and (g.get("start") or "") < before),
                    key=lambda g: g["start"]):
        try:
            m = float(g["home_score"]) - float(g["away_score"])
        except (TypeError, ValueError, KeyError):
            continue
        res.append((m if g["home"] == team else -m) > 0)
    n = 0
    for w in reversed(res):
        if not w:
            break
        n += 1
    return n


def _streak_d1(games, league, team, before, run):
    """12/13: a college hoops card says the Division I games of the team's current win streak (12/12, breakdown VERSION
    95 - a tune-up is never form), so the audit takes that count too: how many of the last `run` wins were over D1
    teams. Another league, no streak, can't tell who is D1 = the run itself."""
    if league != "ncaab" or not run:
        return run
    try:
        import sports_card_check as cc
        d1 = cc.d1_set(games)
    except Exception:                                        # noqa: BLE001
        d1 = None
    if d1 is None:
        return run
    gs = sorted((g for g in games.values() if g.get("league") == league and g.get("status") == "final"
                 and team in (g.get("home"), g.get("away")) and (g.get("start") or "") < before), key=lambda g: g["start"])
    gs = [g for g in gs if str(g.get("home_score") or "").strip() and str(g.get("away_score") or "").strip()]
    return sum(1 for g in gs[-run:] if str(g["away"] if g["home"] == team else g["home"]) in d1)


def card_facts(leg, games):
    """The card's own words vs the real games and the injury report it was posted with (10/2, the owner: "check all
    injury reports ... absolutely everything, no bugs"): a win streak it states, 'road game' / 'at home', and every
    player it names as out. Reports only - never touches a pick."""
    out = []
    g = games.get(leg.get("game_id")) or {}
    lines = list(leg.get("breakdown") or []) + [leg.get("why_line") or ""]
    text = " ".join(lines)
    side, other = leg.get("side"), "away" if leg.get("side") == "home" else "home"
    us, them = leg.get("team") or "", leg.get("opp") or ""
    for ln in lines:
        m = STREAK.search(ln)
        if m and g:
            who = g.get(side) if us and us in ln else g.get(other) if them and them in ln else None
            if who is not None:
                real = _streak(games, leg.get("league"), who, g.get("start") or "")
                if real != int(m.group(1)) and _streak_d1(games, leg.get("league"), who, g.get("start") or "", real) != int(m.group(1)):
                    out.append(f"the card says {m.group(1)} straight wins, the games say {real}: '{ln[:80]}'")
        if g and str(g.get("neutral")) != "1":
            if re.search(r"road game for " + re.escape(us), ln, re.I) and side == "home":
                out.append(f"the card calls it a road game for {us} - they're at home")
    seen = " ".join(list(leg.get("outs") or []) + list(leg.get("opp_outs") or []) + list((leg.get("key_seen") or {}).keys()))
    why = " ".join(str(x) for x in (leg.get("reasons") or []))
    for m in NAMED_OUT.finditer(text):
        nm = m.group(1)
        if nm in (us, them) or nm.split()[0] in ("The", "Both", "Backups", "Neither"):
            continue
        if nm in why and "missed their last game" in why:   # (12/13: the 🪑 "played their last game without <their top
            continue                                         #  scorer>" line is the BOX SCORE's fact and the leg's own
            #   reason - never a claim about the injury report; the Tarleton St -6.5 card was flagged for it)
        if nm not in seen and leg.get("outs") is not None:
            out.append(f"the card names {nm} as out - he's not on the injury report it was posted with")
    return out


def audit_day(picks, games, day, hist=None):
    """-> {"flags": [...], "clv": [...], "checked": n} for the graded picks of `day` (YYYY-MM-DD).
    hist = the line history (sports_clv._hist()); None = read it from the files."""
    import sports
    flags, clv, n = [], [], 0
    if hist is None:                                         # 📈 11/28: ONE close for the audit and the close record
        try:
            import sports_clv
            hist = sports_clv._hist()
        except Exception:                                    # noqa: BLE001 - a report, never blocks a run
            hist = {}
    for pk in picks:
        if pk.get("date") != day or pk.get("status") not in ("won", "lost", "push") or not pk.get("legs"):
            continue
        n += 1
        u = sports.units_for(pk)
        label = f"{pk['kind']} {pk['legs'][0].get('team')} {pk['legs'][0].get('odds')}"
        if pk.get("lean") and u and day >= sports.THIN_FROM:
            flags.append(f"{label}: a lean carried {u}u - leans never carry units")
        if not pk.get("lean") and pk.get("kind") != "dog" and u > 0.5 and day >= sports.THIN_FROM \
                and not (pk.get("best") and day >= sports.BEST_FROM) \
                and not (pk.get("nba_fav") or pk.get("gap") is not None or pk.get("ncaab_play") or pk.get("ncaab_max")) \
                and not (sports.thin_lock_1u(pk) or sports.dog_play_2u(pk) or sports.dog_play_1u(pk) or sports.stack_play_1u(pk)
                         or sports.nhl_fav_1u(pk)) \
                and sports.thin_edge(pk["legs"][0]):        # (11/11 sweep: the NBA favorite play is 1u BY ITS RULE - its
            #                                                read starts at the books' price, NBA_FAV_UNITS; the 🔍 gap play
            #                                                1u and the college hoops dog slot 1u-2u size by their own
            #                                                rules too. The Celtics -124 nba_fav of 11/10 was flagged
            #                                                "should be ½u" on every run - a false flag hides a real one. The Dog
            #                                                of the Day has its own size too - hockey flat 1u, the
            #                                                rest 1u-2u by edge (the owner, 10/10): 1u is its floor, not a miss)
            flags.append(f"{label}: {u}u on a thin edge (under {sports.THIN_EDGE:.0%}) - should be ½u")
        for leg in pk["legs"]:
            g = games.get(leg.get("game_id")) or {}
            lg = leg.get("league")
            box = played(lg, leg.get("game_id", ""))
            for who, status in (leg.get("key_seen") or {}).items():
                m = SEEN.match(who)
                name = m.group(1) if m else who
                if "out" in str(status).lower() and box is not None and _nm(name) in box:
                    flags.append(f"{label}: we had {name} OUT ({status}) - he played (false injury data)")
            if lg in ("nfl", "ncaaf", "nhl") and box is not None:
                for side in ("home", "away"):
                    real = _started(lg, leg.get("game_id"), g.get(side))
                    said_out = [SEEN.match(w).group(1) for w, st_ in (leg.get("key_seen") or {}).items()
                                if SEEN.match(w) and g.get(f"{side}_name", "?") in SEEN.match(w).group(2)
                                and str(st_).lower() != "confirmed in net"]   # (10/6: a goalie we had CONFIRMED in net
                    #                                                           starting is the point, not false injury data)
                    if real and _nm(real) in {_nm(x) for x in said_out}:
                        flags.append(f"{label}: {real} started for the {g.get(f'{side}_name')} - we had him out")
            flags += [f"{label}: {x}" for x in card_facts(leg, games)]
            close = ml_close(leg, g, hist) if leg.get("market") == "ml" else None
            if close is not None and leg.get("odds"):
                a, b = sd.decimal(leg["odds"]), sd.decimal(close)
                line = (f"{leg.get('team')} {sports.fmt_american(leg['odds'])} posted, closed {sports.fmt_american(close)}"
                        f" - {'beat the close' if a > b else 'same as the close' if a == b else 'the close was better'}")
                if line not in clv:
                    clv.append(line)
            if leg.get("market") == "spread" and leg.get("line") is not None and leg.get("odds"):
                line = spread_clv_line(leg, g, hist)         # 📏 11/26: a spread pick gets its close line too
                if line and line not in clv:
                    clv.append(line)
    return {"flags": flags, "clv": clv, "checked": n}


def ml_close(leg, g, hist):
    """📈 11/28 daily look-back (Heat +130, 11/27: the audit said "closed +125 - beat the close" off the game file's
    stored price - saved 23:29Z - while the close record said +131, the line history's last look before the tip at
    23:41Z: two files, two answers on the same pick). The audit's moneyline close is the close record's own
    (sports_clv.close_for: the line history's last pre-game look, else the game's stored price only when it was saved
    before the start) - a price saved after the start is an in-game line and is no close: no line, never a guess.
    A game file with no save stamp at all (an old file) keeps its stored price, as the audit always read it."""
    try:
        import sports_clv
        c = sports_clv.close_for(leg, g, hist or {})
    except Exception:                                        # noqa: BLE001
        c = None
    if c is None and g and not g.get("odds_time"):
        return sm._int(g.get(f"ml_{leg.get('side')}"))
    return c


def spread_clv_line(leg, g, hist=None):
    """📏 11/26 daily look-back (Providence +2.5 / Texas St -26.5, the ½u spread stack plays - the audit's close lines
    were moneylines only, so the board's most common play never had one): 'Texas St -26.5 (-108) posted, closed -27.5
    (-112) - beat the close by 1 point'. The number first, the juice only when the number is the same. None when the
    game holds no closing spread."""
    import sports
    side = leg.get("side")
    got = None
    if hist:                                                 # (11/28: the line history's last pre-game look first -
        try:                                                 #  the close record's own close, sports_clv.spread_close)
            import sports_clv
            if hist.get(leg.get("game_id")):
                got = sports_clv.spread_close(leg, g, hist)
        except Exception:                                    # noqa: BLE001
            got = None
    try:
        mine = float(leg["line"])
        close = got[0] if got else float(g.get("spread_home")) if side == "home" else -float(g.get("spread_home"))
    except (TypeError, ValueError, KeyError):
        return None
    co = got[1] if got else sm._int(g.get(f"spread_{side}_odds"))
    f = lambda x: "pick'em" if x == 0 else f"{x:+g}"         # noqa: E731
    head = (f"{leg.get('team')} {f(mine)} ({sports.fmt_american(leg['odds'])}) posted, closed {f(close)}"
            + (f" ({sports.fmt_american(co)})" if co is not None else ""))
    d = round(mine - close, 1)                               # + = our number was the better one
    if d:
        pts = f"{abs(d):g} point{'s' if abs(d) != 1 else ''}"
        return head + (f" - beat the close by {pts}" if d > 0 else f" - the close was {pts} better")
    if co is None:
        return head + " - same number as the close"
    a, b = sd.decimal(leg["odds"]), sd.decimal(co)
    return head + (" - same number, better juice than the close" if a > b else " - same number and juice as the close"
                   if a == b else " - same number, the close had the better juice")


def run(picks, games, days):
    """Audit each day in `days`, keep the file to the last 30 days, print every flag (the run log + the review)."""
    try:
        with open(PATH) as f:
            st = json.load(f)
    except (OSError, ValueError):
        st = {}
    try:                                                     # (11/28: the line history read once for every day)
        import sports_clv
        hist = sports_clv._hist()
    except Exception:                                        # noqa: BLE001
        hist = {}
    for d in days:
        r = audit_day(picks, games, d, hist)
        if r["checked"]:
            r["at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
            if (st.get(d) or {}).get("card_check"):          # (11/13: the card check's catches for the day stay)
                r["card_check"] = st[d]["card_check"]
            st[d] = r
            for x in r["flags"]:
                print(f"PICK AUDIT FLAG {d}: {x}", flush=True)
    st = {k: st[k] for k in sorted(st)[-30:]}
    with open(PATH, "w") as f:
        json.dump(st, f, indent=1, sort_keys=True)
    return st
