"""LIVE VALUE: watch every live game, find in-game bets where the engine's number beats the live line.

Every second (.github/workflows/sports-live.yml) - live lines move every second, so we stay on the ball:
  1. Action Network's live scoreboard: score, period, clock, (football) who has the ball and where, live odds.
  2. The engine's live win chance, on the curve the comeback study (sports_comeback.py) learned from 10 seasons of
     period-by-period scores: the pregame strength still to come + the scoreboard + the ball + momentum.
  3. A side goes up only when ALL of this holds:
       - plus money (live plays are plus money only), and a 5%+ edge on the live price;
       - substantial reasons: history backs it (teams in this exact spot came back / held on more often than the
         price needs) plus at least one more (better team coming in, the algorithm liked them pregame, the ball in
         scoring range, momentum where the study says it carries). A better team alone is never enough.
     At most MAX_PLAYS on the board; a play comes off the moment its value's gone. Each gets a short line and a
     tap-to-open Full breakdown. Every play that went up is logged and graded (its own record).
  4. 🎾 Tennis (ATP + WTA) rides the same rules: the score from ESPN's tennis scoreboards (sets, games, points when
     the feed has them), the live price from Bovada's tennis feed, and a point-by-point Markov model started from
     the pre-match chance (sports_tennis_live). Reasons: the engine liked the player pregame (our pick, or a strong
     favorite on our numbers) AND the score isn't as bad as the price says. On one of OUR pregame picks who's
     trailing and now plus money, it's a DOUBLE DOWN. ESPN's tennis score runs behind: a suspended market, a score
     that hasn't moved in too long, or a price miles from what the score says = no play. Tennis live plays count in
     the LIVE PLUS MONEY record only - never the tennis pregame records or our main record.
Writes docs/sports/live.json (phones check it every 10 seconds) and data/sports/live_log.json."""
import json
import math
import os
import re
import sys
import tempfile
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import sports_comeback as sc
import sports_lingo
import sports_data as sd
import sports_http as sh
import sports_model as sm
import sports_players as sp
import sports_tennis as stn
import sports_tennis_live as stl

PT = ZoneInfo("America/Los_Angeles")
LIVE_JSON = "docs/sports/live.json"
LOG = os.path.join(sd.DATA, "live_log.json")
LIVE_MIN_EDGE = 0.05          # live lines move fast and carry more juice: we want a real 5%+ edge
DOG_MIN = 100                 # live plays are plus money only
LATE = 0.06                   # the last ~3.5 minutes of a football game: who has the ball decides it
PAUSED = {"mlb"}              # the owner, 10/4: "pause MLB" - live baseball went 0-5 at long prices (and the inning-half
#                               bug hit every one); no new MLB live bets until he turns it back on (grading still runs)
FAV_PRE = 0.55                # a pregame favorite (55%+) tied or ahead at plus money needs two books agreeing
MAX_GAP = 0.20                # our live chance (score, clock, who has the ball and where) vs the confirmed price: a
                              # bigger gap means the book knows something the scoreboard can't show (injury, ejection)
STAY_MAX_ODDS = 500              # ...and comes down if the price blows out past +500 (a prayer, not a live bet)
STAY_EDGE, STAY_P = 0.0, 0.15    # never count a live dog out: a play that's up stays while there's ANY value left;
                                 # it only comes down when the value's gone or it's shitting the bed (under a 15% chance)
PAUSE_HOLD_S = 90             # the book pauses its line (drive in the red zone, review) or we can't confirm the price:
                              # the card holds, marked LINE PAUSED, up to 90s - then it comes down
LATE_REAL = 1 / 3             # the last third of a game: a trailing team's chance is pulled halfway to the real history
LATE_HIST_W = {"mlb": 1.0, "nhl": 1.0}   # 10/1 live check (2024-26, late trailing teams): baseball / hockey go ALL the way
#   to the real history (MLB curve 25.6%, half 23.3%, history 20.9%, won 21.7%; NHL 26.1 / 25.4 / 24.7 / 24.6) - the
#   other sports stay halfway (their curve already lands on it)
LIVE_MIN_P = 0.40             # ACCURACY FIRST: a new live bet is one we think has a real shot (40%+)...
TENNIS_MAX_GAP = 0.08         # tennis: our live read vs the price. 9/29 twice - Garcia (-150 real, +125 on our line) and
                              # Kudermetova (-150 real, +100 to +133 on ours) - a favorite priced like a dog was a bad
                              # price, not value. A gap past 8 points: don't trust the price
BOOKS_AGREE = 0.05            # two books on the same match must be within 5 points of each other, or neither counts
LINE_MAX_AGE_S = 60           # a live price the book last touched 60+ seconds ago is no price (its feeds sit in a
                              # cache): no new play, no alert; one that's up shows "line paused", then comes down
MOVE_TOL = 0.03               # the price may lag the score a bit, never go the other way (against_the_score)
HEARTBEAT_S = 15              # live.json goes out at least this often (the page drops a play not re-checked in 45s)
WATCHDOG_S = 120              # one check stuck this long (a feed or git call hung): the watch restarts itself
#   (11/15: was 90 - a 25-game Saturday night check takes 60-90s on its own, so with the next-watch queue on the same
#   clock the watch "hung" every 3 minutes, restarted, never reached the grader, and the board sat stale 3+ hours;
#   each step has its own clock now. The page still drops a price not re-checked in PLAY_FRESH_S - never a frozen price)
# 10/1 LIVE CHECK (every line score 2018-26, the live curve at each period's end vs what happened; learned on 2018-23,
# checked on 2024-26): the curve is right in the NFL / NBA / college hoops; a few spots run high, the same way in both:
# MLB trailing pregame favorites (said 38-39%, won 36%), college football tied favorites (57% / 51%) and trailing
# favorites (45% / 41-42%), NHL trailing pregame dogs (30-31% / 24-28%). Those come down by the gap.
LIVE_CAL = {("mlb", "trail", "fav"): -0.025, ("ncaaf", "tied", "fav"): -0.05, ("ncaaf", "trail", "fav"): -0.035,
            ("nhl", "trail", "dog"): -0.03}
LIVE_MAX_ODDS = 250           # ...and never longer than +250 when it goes up (the +270..+425 ones kept losing)
MAX_PLAYS = 2                 # NEVER more than 2 on the board at once (the owner, 9/28): one's value goes, the next can take its slot
SIGMA = sc.SIGMA            # final-margin spread per sport (the study scales it)
LENGTH = {"nfl": (4, 15), "ncaaf": (4, 15), "nba": (4, 12), "ncaab": (2, 20), "nhl": (3, 20), "mlb": (9, None)}
DONE = ("complete", "closed", "final", "cancelled", "canceled", "postponed", "scheduled", "created")


def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def phi_inv(p):
    p = min(max(p, 1e-4), 1 - 1e-4)
    lo, hi = -6.0, 6.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if phi(mid) < p else (lo, mid)
    return (lo + hi) / 2


def _clock_min(clock):
    m = re.match(r"(\d+):(\d+)", str(clock or ""))
    return int(m.group(1)) + int(m.group(2)) / 60 if m else None


def time_left(league, period, clock, half=None):
    """Fraction of the game still to play (0..1)."""
    periods, mins = LENGTH[league]
    period = max(1, int(period or 1))
    if league == "mlb":
        h = str(half or "").lower()                       # top / bottom / end (of the inning)
        done = period - 1 + (1.0 if h.startswith("e") else 0.5 if h.startswith("b") else 0.0)
        return max(0.02, (9 - done) / 9)
    left_in = _clock_min(clock)
    if league == "nhl" and period > 4 and not left_in:   # (10/4 audit: a SHOOTOUT has no clock - it read as a full
        return 0.02                                       #  20 minutes left, and a 60% favorite "55%" to win a coin flip)
    left_in = mins if left_in is None else left_in
    if period > periods:                                  # overtime
        return max(0.02, left_in / (periods * mins) / 2)
    return max(0.02, ((periods - period) * mins + left_in) / (periods * mins))


KICK = {}                     # espn game id -> the team that took the opening kickoff (the other one gets the 2nd half)
HALF_BALL = 0.6               # receiving the 2nd-half kickoff: a drive from about its own 25 (~0.6 expected points)


def halftime(league, ang, box):
    if league not in ("nfl", "ncaaf"):
        return False
    clock = str(box.get("clock") or "")
    return "half" in str(ang.get("status_display") or ang.get("status") or "").lower() or \
        (int(box.get("period") or 0) == 2 and clock.replace("0", "").replace(":", "") == "")


def second_half_ball(league, g):
    """'home' / 'away': who receives to start the 2nd half (the team that didn't take the opening kickoff)."""
    eid = g["id"].split(":", 1)[1]
    if eid not in KICK:
        try:
            s = _get(f"https://site.api.espn.com/apis/site/v2/sports/{sd.LEAGUES[league][0]}/summary?event={eid}")
            drives = (s.get("drives") or {}).get("previous") or []
            KICK[eid] = str(((drives[0].get("team") or {}).get("id")) or "") if drives else ""
        except Exception as e:                               # noqa: BLE001
            sd.ERRORS.append(f"kickoff {eid}: {str(e)[:60]}")
            return None
    first = KICK[eid]
    if not first:
        return None
    return "away" if first == str(g["home"]) else "home" if first == str(g["away"]) else None


def ball_value(league, g, box):
    """Football: expected points for the team with the ball, from home's side (+ = home has it)."""
    if league not in ("nfl", "ncaaf"):
        return 0.0
    sit = box.get("situation") or {}
    pos, ytg = sit.get("possession"), sit.get("yards_to_endzone")
    if pos is None or ytg is None:
        return 0.0
    ep = max(-0.5, 5.5 - 0.065 * float(ytg))
    return ep if str(pos) == str(g.get("home_team_id")) else -ep


def live_prob(league, p_pre, margin, left, ball=0.0, last=0.0, fit=None):
    """Home win chance now: the pregame edge still to come + the scoreboard + the ball (+ momentum), on the curve
    the comeback study learned for this sport (untuned curve if there's no study yet)."""
    fit = fit or {"s": 1.0, "w": 1.0, "m": 0.0}
    s = SIGMA[league] * fit["s"]
    mu0 = SIGMA[league] * phi_inv(p_pre)                  # pregame expected final margin
    return phi((margin + fit["w"] * mu0 * left + fit["m"] * last + ball) / (s * math.sqrt(left)))


# ---------------------------------------------------------------- why we see the value (substantial reasons only)
def reasons(st, league, side_p_pre, my, their, left, ml, has_ball, ball_txt, last_mine, last_theirs, pre_value, fit,
            home=None):
    """Concrete reasons this live price is wrong. [(kind, facts)]. History is the backbone: a trailing team needs
    past teams in the same spot to have come back more often than this price needs."""
    out = []
    be = 1 / sd.decimal(ml)                                   # how often it has to hit to break even
    fav = side_p_pre >= 0.5
    if my != their:
        h = (sc.spot(st, league, left, their - my, fav, home) if my < their else sc.lead_spot(st, league, left, my - their, fav))
        if h and h[1] >= be + 0.02:
            out.append(("history", {"n": h[0], "rate": h[1], "be": be, "k": h[2], "b": h[3], "trail": my < their, "fav": fav,
                                    "d": abs(their - my)}))
    if fav:
        out.append(("better", {"p": side_p_pre}))
    if pre_value:
        out.append(("pre", {}))
    if has_ball:
        out.append(("ball", {"txt": ball_txt}))
    if fit and fit.get("m", 0) > 0 and last_mine > last_theirs:
        out.append(("momentum", {"won": last_mine, "lost": last_theirs}))
    return out


def substantial(rs, tied):
    """History has to back it (a tie has no history bucket, so it needs two other reasons), plus at least one more."""
    kinds = {k for k, _ in rs} - {"half"}            # the 2nd-half kickoff is in the numbers, not a reason on its own
    if tied:
        return len(kinds) >= 2
    return "history" in kinds and len(kinds) >= 2


# ---------------------------------------------------------------- the words (our lingo - sports_lingo rolls them)
# Every line is rolled from the play's own seed (its id), so a play reads the same every second it's up (the facts in
# it - the score, the price - update; the wording doesn't flicker), and different plays / days read differently.
# No 4-word run twice inside one play; cycle() keeps the plays on the board from sharing one either.
ICON = {"nfl": "🏈", "ncaaf": "🏈", "nba": "🏀", "ncaab": "🏀", "nhl": "🏒", "mlb": "⚾"}


def blurb(league, us, them, trail, margin_txt, rs, seed, used=None, pre_odds=None):
    """The short line: why we see the value - in our lingo, rolled by the play's seed. pre_odds: our side's pregame
    price - a team that was already the plus-money DOG pregame and is tied / ahead gets the honest pool (lv:even_dog),
    never "tied and still plus money, the book got it wrong" (10/21: Sam Houston +114 pregame, tied at +105)."""
    kinds = {kk for kk, _ in rs}
    used = set() if used is None else used
    kw = dict(i=ICON[league], us=us, them=them, m=margin_txt)
    if not trail and pre_odds is not None and pre_odds >= 100:
        return sports_lingo.say("lv:even_dog", seed, used, pre=f"+{pre_odds}",
                                score_word="tied" if margin_txt == "0" else f"up {margin_txt}", **kw)
    if trail and "ball" in kinds:
        return sports_lingo.say("lv:ball", seed, used, **kw)
    if trail and "better" in kinds:
        return sports_lingo.say("lv:better", seed, used, **kw)
    if trail and "momentum" in kinds:
        return sports_lingo.say("lv:momentum", seed, used, per=sc.PNAME[league], **kw)
    if trail:
        return sports_lingo.say("lv:trail_nhl" if league == "nhl" else "lv:trail", seed, used, **kw)
    if margin_txt != "0":
        return sports_lingo.say("lv:up", seed, used, **kw)
    return sports_lingo.say("lv:tied", seed, used, **kw)


UNIT = {"nfl": "points", "ncaaf": "points", "nba": "points", "ncaab": "points", "nhl": "goals", "mlb": "runs"}


def full_breakdown(league, us, them, rs, seed, rate_mine=None, used=None):
    """Tap-to-open: every reason we trust it, in our lingo, one line each (rolled by the play's seed)."""
    out = []
    used = set() if used is None else used
    say = lambda key, **kw: sports_lingo.say(key, f"{seed}|{key}", used, **kw)
    for kind, f in rs:
        if kind == "history":
            spot, d = sc.when(league, f["k"]), f["d"]
            who = ("favorites" if f["fav"] else "teams") if f["trail"] else ("favorites" if f["fav"] else "dogs")
            kw = dict(ng=f"{f['n']:,}", who=who, d=d, spot=spot, rate=f"{f['rate']:.0%}", be=f"{f['be']:.0%}")
            out.append(say("bd:hist_trail", **kw) if f["trail"] else say("bd:hist_up", us=us, **kw))
        elif kind == "better":
            out.append(say("bd:better", us=us, them=them))
        elif kind == "pre":
            out.append(say("bd:pre", us=us))
        elif kind == "half":
            out.append(say("bd:half", us=us))
        elif kind == "ball":
            out.append(say("bd:ball", us=us, them=them, txt=f["txt"]))
        elif kind == "momentum":
            out.append(say("bd:momentum", us=us, them=them, per=sc.PNAME[league], w=f["won"], l=f["lost"]))
    out.append(say("bd:bottom"))
    return [x for x in out if x]


# ---------------------------------------------------------------- one watch cycle
def fresh_url(url):
    """ESPN's servers hand out older copies (a tennis score flipped 1-3, 1-2, 1-3; Kalieva's stuck at 5-4 after the match
    ended - 9/29): a new address every second gets a fresh one."""
    return f"{url}{'&' if '?' in url else '?'}_={int(time.time())}"


def _get(url, tries=2):
    """GET json; one quick retry (feeds hiccup - a connection reset shouldn't cost a check)."""
    for i in range(tries):
        try:
            return _get1(url)
        except Exception:                                    # noqa: BLE001
            if i == tries - 1:
                raise
            time.sleep(0.5)


def plain_tennis(url):
    """🎾 11/2: the tennis reads went plain first (Bovada's tennis feeds answer a plain request empty since 10/29; the
    pre-match prices come from The Odds API - sports_tennis.oddsapi). Since the owner's 11/2 call on the rest ("Do
    whatever Fable recommends") EVERY read goes out plain - this only says which reads are tennis."""
    u = str(url).lower()
    return "/tennis" in u or ("bovada" in u and "/scores/" in u)     # (the score feed is read for tennis only)


PLAIN_HDR = dict(sh.JSON_HDR)   # (11/2) the engine's own name - never a browser User-Agent, Referer or Origin


def _get1(url):
    hdr = PLAIN_HDR if "bovada" in url else {}             # (11/2: no disguise, any sport - Bovada gets the engine's own
    req = urllib.request.Request(url, headers=hdr)         #  name; ESPN / Action Network get Python's default, as always)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def an_live_url(league, day=None):
    """Action Network's v2 scoreboard for the live watcher (v1 retired 11/11): the consensus book only - the watcher
    reads the status, teams and boxscore (score, clock, possession, latest_odds.live), never the pregame markets."""
    return sd.an_url(league, day=day, books=(sd.AN_CLOSE,))


def fetch_live(league):
    if league not in sd.AN_WEEKS:                          # day-based leagues: today's (and last night's late) games
        day = datetime.now(PT)
        out = []
        for d in (day - timedelta(days=1), day):
            try:
                out += _get(an_live_url(league, d)).get("games") or []
            except Exception as e:                           # noqa: BLE001
                sd.ERRORS.append(f"live {league}: {str(e)[:100]}")
        return list({g.get("id"): g for g in out}.values())       # a game can be on both days' lists
    try:
        return _get(an_live_url(league)).get("games") or []          # football: the current week
    except Exception as e:                                   # noqa: BLE001
        sd.ERRORS.append(f"live {league}: {str(e)[:100]}")
        return []


AN_DOWN = {}                  # league -> when Action Network last failed (the watcher's on ESPN's game list meanwhile)


def fetch_live_any(league):
    """Which games are live: Action Network's list, or ESPN's scoreboard (in the same shape) the moment Action
    Network fails - the owner, 9/29: when one source goes down, the next one takes over."""
    n = len(sd.ERRORS)
    got = fetch_live(league)
    failed = any(str(x).startswith(f"live {league}:") for x in sd.ERRORS[n:])
    if got or not failed:
        AN_DOWN.pop(league, None)
        return got
    AN_DOWN[league] = time.time()
    try:
        path = sd.LEAGUES[league][0]
        extra = sd.LEAGUES[league][1] or ""
        day = datetime.now(PT)
        evs = []
        for d in (day - timedelta(days=1), day):
            url = ESPN_SB.format(path=path) + f"?dates={d:%Y%m%d}&limit=300{extra}"
            evs += (_get(fresh_url(url)) or {}).get("events") or []
        return [x for x in (espn_as_an(league, e) for e in {e.get("id"): e for e in evs}.values()) if x]
    except Exception as e:                                   # noqa: BLE001
        sd.ERRORS.append(f"espn live list {league}: {str(e)[:80]}")
        return []


def espn_as_an(league, ev):
    """One ESPN scoreboard event in Action Network's shape (what the watcher reads): status, teams, start, and a
    boxscore with the period, clock, score by period, inning half, and - football - who has the ball and where."""
    comp = (ev.get("competitions") or [{}])[0]
    st = comp.get("status") or ev.get("status") or {}
    ty = st.get("type") or {}
    side = {c.get("homeAway"): c for c in comp.get("competitors") or []}
    if "home" not in side or "away" not in side:
        return None
    team = lambda c: {"id": str((c.get("team") or {}).get("id")), "full_name": (c.get("team") or {}).get("displayName"),
                      "abbr": (c.get("team") or {}).get("abbreviation")}
    h, a = team(side["home"]), team(side["away"])
    state = ty.get("state")
    status = "inprogress" if state == "in" else "complete" if state == "post" or ty.get("completed") else "scheduled"
    if str(ty.get("name") or "") in ("STATUS_POSTPONED", "STATUS_CANCELED", "STATUS_SUSPENDED", "STATUS_FORFEIT"):
        status = "postponed"                                # (a called-off game is DELAYED on the card, never Final)
    lh = [float(x.get("value") or 0) for x in side["home"].get("linescores") or []]
    la = [float(x.get("value") or 0) for x in side["away"].get("linescores") or []]
    box = {"period": st.get("period"), "clock": st.get("displayClock"),
           "total_home_points": int(float(side["home"].get("score") or 0)),
           "total_away_points": int(float(side["away"].get("score") or 0)),
           "linescore": [{"home_points": x, "away_points": y} for x, y in zip(lh, la)], "latest_odds": {}}
    short = str(ty.get("shortDetail") or "")
    if league == "mlb":
        box["inning_half"] = _espn_half(short)
    sit = comp.get("situation") or {}
    if league in ("nfl", "ncaaf") and sit.get("possession"):
        pos = str(sit["possession"])
        spot = re.match(r"([A-Z]+)\s+(\d+)", str(sit.get("possessionText") or ""))
        ours = h if pos == h["id"] else a
        ytg = None
        if spot:
            ytg = 100 - int(spot.group(2)) if spot.group(1) == ours.get("abbr") else int(spot.group(2))
        elif str(sit.get("possessionText") or "").strip().endswith(" 50"):
            ytg = 50
        box["situation"] = {"possession": pos, "yards_to_endzone": ytg, "display_short": sit.get("downDistanceText") or ""}
    win = next((c for c in (side["home"], side["away"]) if c.get("winner")), None)
    return {"id": f"espn:{ev.get('id')}", "status": status, "real_status": status, "start_time": ev.get("date"),
            "teams": [h, a], "home_team_id": h["id"], "away_team_id": a["id"], "boxscore": box, "src": "espn",
            "winning_team_id": team(win)["id"] if win else None}


def grade_from_games(log, games):
    """Live bets graded from our own stored finals too (not just Action Network's list), so a bet posted while the
    watcher ran on ESPN's list - or whose game dropped off a feed - still grades."""
    for pid, e in log["plays"].items():
        if e.get("result") is not None or e.get("league") == "tennis" or pid.count(":") < 2:
            continue
        gid, side = pid.rsplit(":", 1)
        g = (games or {}).get(gid)
        if g and g.get("status") == "void":
            e["result"] = "void"                             # (10/2 audit: a called-off game never graded - stuck
            continue                                         #  on STILL GOING)
        if not g or g.get("status") != "final" or sd.tie_not_final(g):   # 🏒 12/7: a tied "final" in hockey is no final
            continue
        try:
            hs, as_ = int(g["home_score"]), int(g["away_score"])
        except (KeyError, TypeError, ValueError):
            continue
        e["result"] = "void" if hs == as_ else "won" if (hs > as_) == (side == "home") else "lost"   # (a tie: void)


def _match(games, league, ang):
    """Our stored game for an Action Network game (same teams, start within 3 hours)."""
    teams = {t.get("id"): t for t in ang.get("teams") or []}
    home, away = teams.get(ang.get("home_team_id")), teams.get(ang.get("away_team_id"))
    if not home or not away or not ang.get("start_time"):
        return None
    t = datetime.strptime(ang["start_time"][:16], "%Y-%m-%dT%H:%M")
    for g in games.values():
        if g["league"] != league or not g.get("start") or (g.get("stype") or "?") not in sd.REAL:
            continue                                         # (10/9: a preseason game is never watched - no live bet,
        #                                                       no score card; the board never has a pick on one)
        gt = datetime.strptime(g["start"][:16], "%Y-%m-%dT%H:%M")
        if abs((gt - t).total_seconds()) <= 3 * 3600 and sd._same(g["home_name"], home.get("full_name") or "") \
                and sd._same(g["away_name"], away.get("full_name") or ""):
            return g
    return None


def _last_period(box):
    """(home, away) points in the last completed period."""
    ls = box.get("linescore") or []
    done = max(0, int(box.get("period") or 1) - 1)
    if not done or len(ls) < done:
        return 0, 0
    p = ls[done - 1]
    return int(p.get("home_points") or 0), int(p.get("away_points") or 0)


def _team_words(league, us, them, trail, m, rs, pid, pre_odds=None):
    """words(n) -> (line, breakdown) for a play. n=0: its own wording (seeded by its id); 1, 2, 3: other ways to say
    the same thing, for when a play already on the board says it that way (cycle picks n once and keeps it)."""
    def words(n=0):
        seed, used = (pid if not n else f"{pid}|{n}"), set()
        return blurb(league, us, them, trail, m, rs, seed, used, pre_odds), full_breakdown(league, us, them, rs, seed, used=used)
    return words


def _runs(pl):
    """The 4-word runs in a play's words (its names and numbers don't count)."""
    return sports_lingo._grams(" ".join([pl.get("line") or ""] + list(pl.get("breakdown") or [])),
                               [x for x in (pl.get("team"), pl.get("opp")) if x])


def settle_words(plays, prev, log):
    """Pin each play's wording: a play that's up keeps the wording it went up with (its `words` number - only the
    facts in it move), and a new one takes the first wording that shares no 4-word run with the rest of the board."""
    taken = set()
    for pl in sorted(plays, key=lambda p: p["id"] not in prev):      # plays already up keep theirs first
        words = pl.pop("_words", None)
        if words is None:
            taken |= _runs(pl)
            continue
        n = (prev.get(pl["id"]) or {}).get("words")
        if n is None:
            n = (log.get("plays", {}).get(pl["id"]) or {}).get("words")
        if n is None:
            n = 0
            for i in range(4):
                ln, bd = words(i) if i else (pl["line"], pl["breakdown"])
                if not _runs({**pl, "line": ln, "breakdown": bd}) & taken:
                    n = i
                    break
        if n:
            pl["line"], pl["breakdown"] = words(n)
        pl["words"] = n
        taken |= _runs(pl)
    return plays


def evaluate(league, g, box, mlh, mla, st, pre_model_p, pre_market_p, ball, ball_txt, key, checked=False, hold=(),
             half_ball=None, lost_last=()):
    """Both sides of one live game -> plays that clear every bar (plus money, 5%+ edge, substantial reasons)."""
    fit = ((st.get(league) or {}).get("curve") or {})
    if fit.get("ll") is None or pre_market_p is None:
        return []                                             # no study for this sport yet: no history, no bet
    hs, as_ = _score(box, "home"), _score(box, "away")
    left = time_left(league, box.get("period"), box.get("clock"), box.get("inning_half") or box.get("half"))
    sit = box.get("situation") or {}
    blind = league in ("nfl", "ncaaf") and left < LATE and (sit.get("possession") is None or sit.get("yards_to_endzone") is None)
    lh, la = _last_period(box)
    ph = live_prob(league, pre_market_p, hs - as_, left, ball, lh - la, fit)
    out = []
    book_h = sd.no_vig(mlh, mla)
    for side, p, ml in (("home", ph, mlh), ("away", 1 - ph, mla)):
        my, their = (hs, as_) if side == "home" else (as_, hs)
        if my < their and left <= LATE_REAL:                 # late and behind: lean on what really happened to teams
            h = sc.spot(st, league, left, their - my, (pre_market_p >= 0.5) == (side == "home"), side == "home")   # in this exact spot (home/away split -
            if h:                                            # in baseball the home team bats last)
                w_ = LATE_HIST_W.get(league, 0.5)
                p = (1 - w_) * p + w_ * h[1]
        p += LIVE_CAL.get((league, "trail" if my < their else "lead" if my > their else "tied",
                           "fav" if (pre_market_p >= 0.5) == (side == "home") else "dog"), 0.0)
        edge = p * sd.decimal(ml) - 1
        up = f"{g['id']}:{side}" in hold                    # already on the board: it stays while value's still there
        if not up and blind:
            continue                                         # late in a football game and we can't see who has the ball
        if league == "mlb" and side in lost_last and (pre_market_p >= 0.5) == (side == "home"):
            p -= SERIES_LOST_LIVE   # 9/30 (the Astros, +133 down 1-0 in the 1st): a playoff FAVORITE that lost the last game of
            edge = p * sd.decimal(ml) - 1   # the series won ~8-10 points under its price (the board's study) - weighed,
            #                                 not banned (the owner: no rigid rules): what's left has to still be value
        if ml < DOG_MIN or edge < (STAY_EDGE if up else LIVE_MIN_EDGE) or p < (STAY_P if up else min_p()) \
                or (up and ml > STAY_MAX_ODDS) or (not up and ml > LIVE_MAX_ODDS):
            continue                                         # plus money, real value, a real chance
        if not checked and p - (book_h if side == "home" else 1 - book_h) > MAX_GAP:
            continue       # only one source and the price is miles from what the score says: can't tell a real
                           # price from a glitch, so no play. Two sources agreeing = a real price = it plays.
        if not up and not checked and my >= their and (pre_market_p if side == "home" else 1 - pre_market_p) >= FAV_PRE:
            continue       # (10/1, the owner: the Devils, a -180 favorite TIED after 2, showed +145 - the books had
            #                -174.) A pregame favorite that isn't losing at plus money is a wrong line until a second
            #                book says the same price - like tennis's favorite-priced-like-a-dog rule
        us, them = (g["home_name"], g["away_name"]) if side == "home" else (g["away_name"], g["home_name"])
        side_pre = pre_market_p if side == "home" else 1 - pre_market_p
        pre_value = pre_model_p is not None and ((pre_model_p - pre_market_p) if side == "home" else (pre_market_p - pre_model_p)) >= 0.02
        has_ball = ball_txt and (ball > 0 if side == "home" else ball < 0) and abs(ball) >= 2.2   # ball near scoring range
        lm, lt = (lh, la) if side == "home" else (la, lh)
        rs = reasons(st, league, side_pre, my, their, left, ml, has_ball, ball_txt, lm, lt, pre_value, fit, side == "home")
        if half_ball == side:                               # counted in the numbers above; said in the breakdown
            rs.append(("half", {}))
        if not up and not substantial(rs, my == their):       # the reasons get it up; value keeps it up
            continue
        pid = f"{g['id']}:{side}"
        pro = league in ("nfl", "nba", "mlb", "nhl")
        the_us, the_them = (f"the {us}", f"the {them}") if pro else (us, them)
        words = _team_words(league, the_us, the_them, my < their, f"{abs(my - their)}", rs, pid,
                            sm._int(g.get(f"ml_{side}")))      # (its pregame price - the honest tied / ahead line)
        out.append({
            "id": pid, "league": league, "emoji": sd.LEAGUES[league][3], "sport": sd.LEAGUES[league][2],
            "team": us, "opp": them, "odds": ml, "edge": round(edge, 4), "p": round(p, 3),
            "score": f"{g['away_name']} {as_} @ {g['home_name']} {hs}", "clock": _clock_txt(league, box),
            "ball": ball_txt or "", "reasons": [kk for kk, _ in rs],
            "line": words(0)[0], "breakdown": words(0)[1], "_words": words,
        })
    return out


BOOKS = {}                    # what the sportsbook feed returned this cycle, per league (diagnostics)
FINALS = set()                # games seen final (a new one = grade the board right away)
WATCHING = [0]
PRICED = [0]                  # live games with a USABLE sportsbook price this cycle (Bovada / BetRivers, or DraftKings
#                               confirmed by one of them) - WATCHING = live games seen (the dashboard says whether games are going)
DK_ONLY = [0]                 # live games whose only price was DraftKings' via ESPN, unconfirmed: no bet can post on them
ESPN_ONLY = [0]               # games this check whose score came only from ESPN's board (Action Network's list had no match)
#                               (10/9: these counted as 'priced', so the health check read '5 of 18 priced' on a night
#                               Bovada had no team-sport lines at all and not one of those prices could post a bet)
PRICE_SRC = {}                # (11/2) this check's usable prices by source: bovada / betrivers / draftkings (confirmed) /
#                               draftkings+an - live.json "price_src" shows which honest source carries the live board
NO_SOURCE = ("no legit live price source answered - Bovada and BetRivers gave no live line to a plain request and "
             "DraftKings (via ESPN) had no second source agreeing; Live Plus Money stays quiet (never a bet without a "
             "real price)")


def dk_an_agree(dk, an):
    """(11/2) DraftKings' live line (via ESPN) and Action Network's own live line (the game list the watcher reads anyway,
    a plain request) both there and within BOOKS_AGREE of each other = a confirmed price. Either missing, or the two
    apart = no price (DraftKings alone has no time stamp - the owner, 10/4)."""
    ok = lambda x: x is not None and len(x) == 2 and all(isinstance(v, int) and (v >= 100 or v <= -100) for v in x)
    if not ok(dk) or not ok(an):
        return False
    return abs(sd.no_vig(*dk) - sd.no_vig(*an)) <= BOOKS_AGREE


BOVADA ="https://www.bovada.lv/services/sports/event/v2/events/A/description/{path}?marketFilterId=def&liveOnly=true&lang=en"
BOVADA_OLD = "https://www.bovada.lv/services/sports/event/coupon/events/A/description/{path}?marketFilterId=def&liveOnly=true&lang=en"
BOVADA_ALL = "https://www.bovada.lv/services/sports/event/v2/events/A/description/{path}?marketFilterId=def&lang=en"
BOVADA_SPORT = "https://www.bovada.lv/services/sports/event/v2/events/A/description/{sport}?marketFilterId=def&liveOnly=true&lang=en"
# 9/29: the book serves these feeds from a cache (10 minutes per address) - our +125 on Garcia came out of it (the real
# line: -150). An address nobody asked for yet comes back fresh (prices 0-1s old), and eventsLimit=N (N <= 50) makes a
# new address for each N. So every check reads a never-used-lately address (N x the order of the parameters: 600+ of
# them, more than 10 minutes' worth at one a second), and per match we keep the NEWEST version seen (lastModified).
import itertools as _it
_BOV_KEYS = []
for _n in range(30, 51):                                   # (at least 30: never cut off a busy league's live games)
    for _ps in (["liveOnly=true", "lang=en", f"eventsLimit={_n}"],
                ["liveOnly=true", "lang=en", f"eventsLimit={_n}", "marketFilterId=all"]):
        _BOV_KEYS += ["&".join(o) for o in _it.permutations(_ps)]
BOV_BASE = "https://www.bovada.lv/services/sports/event/v2/events/A/description/{path}?"
BOV_SPLIT = {"tennis": ("tennis/atp", "tennis/wta")}       # tennis: tour by tour (a few live matches each, never 50+)
BOV_EV = {}                   # (path, event id) -> (lastModified, its group without events, the event): the newest seen
BOV_TURN = {}                 # sub-path -> where its rotation is (one address a check each: 630 checks to come around)
BOV_BAD = set()               # addresses the book turned away (a 400/404): out of the rotation


def bovada_fresh(path):
    """Bovada's live events for `path`, each the newest version any address has shown us (see above).
    Same shape as the feed (groups with events), one event per group."""
    subs = BOV_SPLIT.get(path, (path,))
    urls = []
    for sub in subs:
        for _ in range(len(_BOV_KEYS)):
            BOV_TURN[sub] = (BOV_TURN.get(sub, -1) + 1) % len(_BOV_KEYS)
            if _BOV_KEYS[BOV_TURN[sub]] not in BOV_BAD:
                break
        urls.append(BOV_BASE.format(path=sub) + _BOV_KEYS[BOV_TURN[sub]])
    with ThreadPoolExecutor(len(urls)) as ex:
        got = list(ex.map(_safe_get, urls))
    if all(g is None for g in got) and not any(k[0] == path for k in BOV_EV):
        raise RuntimeError("no Bovada address answered")
    for data in got:
        remember_events(path, data)
    now_ms = time.time() * 1000
    for k in [k for k, v in BOV_EV.items() if now_ms - v[0] > 15 * 60 * 1000]:
        del BOV_EV[k]                                         # (over, or gone from the board)
    return [{**grp, "events": [ev]} for (pth, _), (_, grp, ev) in BOV_EV.items() if pth == path]


def remember_events(path, data):
    for grp in data if isinstance(data, list) else []:
        if not isinstance(grp, dict):
            continue
        meta = {k: v for k, v in grp.items() if k != "events"}
        for ev in grp.get("events") or []:
            mod = ev.get("lastModified") or 0
            k = (path, str(ev.get("id")))
            if k not in BOV_EV or mod > BOV_EV[k][0]:
                BOV_EV[k] = (mod, meta, ev)


def _safe_get(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=PLAIN_HDR), timeout=8) as r:   # (11/2: plain,
            #                                                          every sport - the owner's no-disguise rule)
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code in (400, 404) and "?" in url:
            BOV_BAD.add(url.split("?", 1)[1])                 # that address shape isn't one the book takes
        return None
    except Exception:                                         # noqa: BLE001
        return None
# (the liveOnly feed went empty on 2026-09-27 while games were live: the full feed still flags each event live=True)
# 10/9: it happened again all of 10/8 night ("Bovada has no live lines for mlb, nba, ncaaf, nfl, nhl" every check,
# tennis fine) - BetRivers was the only book. Now, when the liveOnly feed shows no fresh live event for a league with
# games going, the FULL feed (BOVADA_ALL's address, the same rotation trick) is read and ONLY its events flagged live,
# started, and touched within LINE_MAX_AGE_S count - the same bar as the live feed. A pregame price never passes.
_BOV_ALL_KEYS = []
for _n in range(30, 51):
    for _ps in (["lang=en", f"eventsLimit={_n}"], ["lang=en", f"eventsLimit={_n}", "marketFilterId=all"]):
        _BOV_ALL_KEYS += ["&".join(o) for o in _it.permutations(_ps)]
ALL_FEED = "|all"             # BOV_EV / BOV_TURN key suffix: the full feed's events are kept apart from the live feed's
FALLBACK = {}                 # league -> how many fresh live events the full feed gave this cycle (the health line)


def bovada_all_live(path):
    """The full feed's events for `path` (one never-used-lately address a check, newest version kept, like
    bovada_fresh) - only those the book flags live. Same shape as the feed (groups with events)."""
    sub = path + ALL_FEED
    for _ in range(len(_BOV_ALL_KEYS)):
        BOV_TURN[sub] = (BOV_TURN.get(sub, -1) + 1) % len(_BOV_ALL_KEYS)
        if _BOV_ALL_KEYS[BOV_TURN[sub]] not in BOV_BAD:
            break
    data = _safe_get(BOV_BASE.format(path=path) + _BOV_ALL_KEYS[BOV_TURN[sub]])
    if data is None and not any(k[0] == sub for k in BOV_EV):
        raise RuntimeError("no Bovada full-feed address answered")
    remember_events(sub, data)
    now_ms = time.time() * 1000
    for k in [k for k, v in BOV_EV.items() if k[0] == sub and now_ms - v[0] > 15 * 60 * 1000]:
        del BOV_EV[k]
    return [{**grp, "events": [ev]} for (pth, _), (_, grp, ev) in BOV_EV.items() if pth == sub and ev.get("live")]


def live_fresh_groups(data, path, now_ms):
    """Only this league's groups, only events the book flags live, already started, touched in the last
    LINE_MAX_AGE_S - the one bar every Bovada price (live feed or full feed) has to clear."""
    return [{**g, "events": [e for e in g.get("events") or [] if e.get("live")
                             and (not e.get("startTime") or e.get("startTime") <= now_ms)         # never a pregame price
                             and now_ms - (e.get("lastModified") or 0) <= LINE_MAX_AGE_S * 1000]}   # fresh prices only
            for g in (data if isinstance(data, list) else []) if isinstance(g, dict)
            and path in str(((g.get("path") or [{}])[0] or {}).get("link", path))]     # only this league's group


ESPN_ODDS ="https://sports.core.api.espn.com/v2/sports/{sport}/leagues/{league}/events/{eid}/competitions/{eid}/odds"
BOVADA_PATH = {"nfl": "football/nfl", "ncaaf": "football/college-football", "nba": "basketball/nba",
               "ncaab": "basketball/college-basketball", "nhl": "hockey/nhl", "mlb": "baseball/mlb"}
AGREE = 0.08                  # the sportsbook (Bovada) and Action Network must agree within 8 points of win chance


def _clean(name):
    return re.sub(r"\s*\(#?\d+\)\s*", " ", str(name or "")).strip()


def bovada_live(league, live_games=1):
    """[{home, away, ml_home, ml_away}] - the sportsbook's LIVE moneylines right now. live_games: how many of this
    league's games are going per our game list (ESPN / Action Network) - with games on and the liveOnly feed showing
    no fresh live event, the full feed's live events are read instead (same freshness / live bar)."""
    data = []
    path = BOVADA_PATH[league]
    FALLBACK.pop(league, None)
    try:
        data = bovada_fresh(path)
    except Exception as e:                                   # noqa: BLE001
        sd.ERRORS.append(f"bovada live {league}: {str(e)[:100]}")
        BOOKS[league] = f"error {str(e)[:60]}"
        data = []
    now_ms = time.time() * 1000
    data = live_fresh_groups(data, path, now_ms)
    n_live = sum(len(g.get("events") or []) for g in data)
    note = ""
    if not n_live and live_games:                           # games on, the live feed shows nothing: the full feed
        try:
            data = live_fresh_groups(bovada_all_live(path), path, now_ms)
        except Exception as e:                               # noqa: BLE001
            sd.ERRORS.append(f"bovada full feed {league}: {str(e)[:100]}")
            data = []
        n_live = sum(len(g.get("events") or []) for g in data)
        FALLBACK[league] = n_live
        note = f" (liveOnly feed empty: {n_live} fresh live from the full feed)"
    BOOKS[league] = f"{len(data or [])} groups, {n_live} fresh events{note}"
    out = []
    for grp in data or []:
        for ev in grp.get("events") or []:
            comps = {("home" if c.get("home") else "away"): _clean(c.get("name")) for c in ev.get("competitors") or []}
            if len(comps) != 2:
                continue
            for dg in ev.get("displayGroups") or []:
                for mk in dg.get("markets") or []:
                    per = mk.get("period") or {}
                    if "moneyline" not in str(mk.get("description", "")).lower() or not per.get("live") or not per.get("main"):
                        continue
                    import sports_books                         # (10/1: never the 3-way / regulation-only line - a tie
                    if not sports_books.two_way(f'{mk.get("description", "")} {per.get("description", "")}',
                                                mk.get("outcomes")):   # loses it, so its price runs long)
                        continue
                    px = {}
                    for o in mk.get("outcomes") or []:
                        v = str((o.get("price") or {}).get("american") or "").upper()
                        px[_clean(o.get("description"))] = 100 if v == "EVEN" else int(v) if re.match(r"^[+-]?\d+$", v) else None
                    h, a = px.get(comps["home"]), px.get(comps["away"])
                    if h is not None and a is not None:
                        out.append({"home": comps["home"], "away": comps["away"], "ml_home": h, "ml_away": a,
                                    "src": "bovada"})
    return with_backups(out, backup_team(league))


def backup_team(league):
    """BetRivers live moneylines for one league (sports_books) - [] if they fail (never breaks the watch)."""
    try:
        import sports_books
        return sports_books.team_backup(league)
    except Exception as e:                                   # noqa: BLE001
        sd.ERRORS.append(f"backup books {league}: {str(e)[:80]}")
        return []


def with_backups(first, backups, now_ms=None):
    """Bovada's fresh prices first; a backup book fills in any game Bovada has no fresh price for (blocked, cached,
    down, or not offering it) - only when the backup's own price is fresh too. book_line() takes the first match."""
    now_ms = now_ms if now_ms is not None else time.time() * 1000
    out = list(first)
    for x in backups:
        if now_ms - (x.get("mod") or 0) > LINE_MAX_AGE_S * 1000:
            continue                                         # a stale backup price is no price either
        if any(sd._same(x["home"], y["home"]) and sd._same(x["away"], y["away"]) for y in first):
            continue                                         # Bovada has this game: Bovada's price stands
        out.append(x)
    return out


ESPN_SB = "https://site.api.espn.com/apis/site/v2/sports/{path}/scoreboard"
_ELO = {}
SEEN = {}                     # play -> when it started qualifying (every check since): it shows once it's held HOLD_S
HOLD_S = 1                    # a play goes up (and pings) once it's held 2 checks in a row (~2 seconds). The owner,
                              # 9/29: a 15-second wait is too slow - "we need to get these pings right away"


ESPN_HALF = {}                # ⚾ espn event id -> "top" / "bottom" / "end" of the inning (ESPN's "Top 5th" / "Mid 5th" /
#                               "Bot 5th" / "End 5th"). 10/4 audit: Action Network's box never said which half - every
#                               baseball bet (0-5) read "Inning 7" and the clock counted the home team's at-bat as still
#                               to come (half an inning too much game left, the wrong history bucket late)


def _espn_half(short):
    s = str(short or "").lower()
    return "top" if s.startswith("top") else "end" if s.startswith("end") else "bottom"   # (mid = the bottom's next)


ESPN_LIVE = {}                # league -> {espn event id: the event in Action Network's shape} from this check's ESPN
#                               scoreboard - the score backstop for a game Action Network's list misses or misnames


def espn_scores(league):
    """{espn event id: (home score, away score)} for games going right now - a second source for the score."""
    try:
        d = _get(fresh_url(ESPN_SB.format(path=sd.LEAGUES[league][0]) + "?limit=300" + (sd.LEAGUES[league][1] or "")))
    except Exception as e:                                   # noqa: BLE001
        sd.ERRORS.append(f"espn scores {league}: {str(e)[:80]}")
        return {}
    out = {}
    evs = {}
    for ev in d.get("events") or []:
        c = (ev.get("competitions") or [{}])[0]
        t = {x.get("homeAway"): x for x in c.get("competitors") or []}
        try:
            out[str(ev.get("id"))] = (int(float(t["home"]["score"])), int(float(t["away"]["score"])))
        except (KeyError, TypeError, ValueError):
            pass
        if league == "mlb":
            short = ((c.get("status") or ev.get("status") or {}).get("type") or {}).get("shortDetail")
            if short:
                ESPN_HALF[str(ev.get("id"))] = _espn_half(short)
        try:
            ang = espn_as_an(league, ev)
            if ang:
                evs[str(ev.get("id"))] = ang
        except Exception:                                    # noqa: BLE001 - one odd event never costs the others
            pass
    ESPN_LIVE[league] = evs
    return out


def _started_lgs(games, now):
    """Leagues where one of our own stored games (regular season / playoffs) started in the last 6 hours - the ESPN
    scoreboard gets read for them even when Action Network's list shows nothing live there (10/10: Wyoming at San José
    St was going for an hour with no score on the board - the watcher only looked where Action Network said to)."""
    days = {(now - timedelta(days=k)).strftime("%Y-%m-%d") for k in (0, 1)}
    out = set()
    for g in games.values():
        start = g.get("start") or ""
        if start[:10] not in days or (g.get("stype") or "?") not in sd.REAL or g["league"] in out:
            continue                                         # (a string check first: 131k stored games, every 10 seconds)
        try:
            st = datetime.strptime(start[:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
        except ValueError:
            continue
        if 0 <= (now - st).total_seconds() <= 6 * 3600:
            out.add(g["league"])
    return out


def espn_backstop(games, leagues):
    """Every stored game ESPN's scoreboard shows started (live or final) that this check's Action Network list didn't
    put a score on - by ESPN's event id (our own game id), no name matching at all. The owner watches the live score
    of every game on the board; a missing or misspelled Action Network row never blanks one again."""
    n = 0
    for lg in leagues:
        for eid, ang in (ESPN_LIVE.get(lg) or {}).items():
            gid = f"{lg}:{eid}"
            g = games.get(gid)
            if not g or gid in SCORES or (g.get("stype") or "?") not in sd.REAL:
                continue
            if _keep_game_score(lg, g, ang.get("boxscore") or {}, str(ang.get("status") or "").lower(), src="espn"):
                n += 1
    return n


def fill_half(lg, g, box):
    """⚾ The inning half for an Action Network box that doesn't say (from ESPN's scoreboard, read this same check);
    the pending pick's clock says it too. True if it was filled in."""
    if lg != "mlb" or box.get("inning_half") or box.get("half"):
        return False
    half = ESPN_HALF.get(g["id"].split(":", 1)[1])
    if not half:
        return False
    box["inning_half"] = half
    if g["id"] in SCORES and SCORES[g["id"]].get("live"):
        SCORES[g["id"]]["clock"] = _clock_txt(lg, box)
    return True


def dk_live(league, g):
    """DraftKings' LIVE moneyline for our game, through ESPN's odds feed: (home ml, away ml) or (None, None)."""
    sport, lg = sd.LEAGUES[league][0].split("/")
    try:                                                     # (10/2 audit: a fresh copy, never ESPN's cached one)
        items = _get(fresh_url(ESPN_ODDS.format(sport=sport, league=lg, eid=g["id"].split(":", 1)[1]))).get("items") or []
    except Exception as e:                                   # noqa: BLE001
        sd.ERRORS.append(f"dk live {g['id']}: {str(e)[:80]}")
        return None, None
    for it in items:
        name = str((it.get("provider") or {}).get("name", "")).lower()
        if "live" not in name or "draft" not in name:
            continue                                         # (10/2 audit: DraftKings' live line only, not any "live")
        h, a = (it.get("homeTeamOdds") or {}).get("moneyLine"), (it.get("awayTeamOdds") or {}).get("moneyLine")
        try:
            return int(h), int(a)
        except (TypeError, ValueError):
            return None, None
    return None, None


def _ok(ml):
    """A real moneyline: +100 or longer, -100 or shorter (books list 0 while a line's pulled)."""
    return isinstance(ml, int) and (ml >= 100 or ml <= -100)


def two_books(dk, bov):
    """The live price: Bovada's line (a real sportsbook - enough on its own); DraftKings' (via ESPN) when Bovada has
    none. confirmed = the other book roughly agrees, which also switches off the too-far-off filter."""
    ok = [_ok(x[0]) and _ok(x[1]) for x in (dk, bov)]
    if ok[0] and ok[1] and abs(sd.no_vig(*bov) - sd.no_vig(*dk)) > AGREE:
        return None, None, False     # (10/1, the Devils +145 - the books had -174: two books far apart = one of them
        #                              is the wrong line or glitched = no price, never a play off it)
    if ok[1]:
        return bov[0], bov[1], ok[0]
    if ok[0]:
        return dk[0], dk[1], False
    return None, None, False


def book_src(lines, g):
    """Which book our game's live line came from (bovada / betrivers), or "?"."""
    for ln in lines:
        if sd._same(g["home_name"], ln["home"]) and sd._same(g["away_name"], ln["away"]):
            return ln.get("src") or "?"
    return "?"


def book_line(lines, g):
    """(home ml, away ml) for our game from the sportsbook's live lines, or (None, None)."""
    for ln in lines:
        if sd._same(g["home_name"], ln["home"]) and sd._same(g["away_name"], ln["away"]):
            return ln["ml_home"], ln["ml_away"]
    return None, None


def confirmed_line(book, an, both=False):
    """The live price we trust: the sportsbook's line, cross-checked with Action Network's when it has one.
    Far apart = one of them is glitched = no price. both=True also says whether the two sources agreed."""
    if book[0] is None or book[1] is None:
        return (None, None, False) if both else (None, None)
    two = an[0] is not None and an[1] is not None
    if two and abs(sd.no_vig(*book) - sd.no_vig(*an)) > AGREE:
        return (None, None, False) if both else (None, None)
    return (book[0], book[1], two) if both else book


def live_line(box):
    """(home ml, away ml) from the LIVE line only. Action Network's "game" line is the pregame price - using it
    once made a 7-0 lead look like +272 value. No live line = no play."""
    odds = ((box.get("latest_odds") or {}).get("live")) or {}
    return sd.parse_american(odds.get("ml_home")), sd.parse_american(odds.get("ml_away"))


def locked_sides(log, now):
    """{game id: side} we're already on today - a live play (or today's pregame pick) locks the game in: we never go
    back and back the other team in the same game."""
    today = now.astimezone(PT).date().isoformat()
    days = {today, (now.astimezone(PT) - timedelta(days=1)).date().isoformat()}   # (a game still going past midnight)
    out = {}
    try:
        with open(os.path.join(sd.DATA, "picks.json")) as f:
            import sports as _sp
            for pk in json.load(f):
                if _sp.LEANS_GONE and _sp.is_lean_pick(pk):  # 🚫 11/17 sweep: a lean no longer exists - a row a stale
                    continue                                 # copy of the file still holds never locks a side
                if pk.get("date") in days and pk.get("status") != "waiting":
                    for leg in pk.get("legs") or []:
                        if leg.get("market") != "total":     # (an over/under isn't a side)
                            out.setdefault(leg["game_id"], leg["side"])
    except (OSError, ValueError, KeyError):
        pass
    try:                                                     # ⏰ an open early play locks its game too (the owner, 10/8:
        import sports_early                                  # live plus money NEVER takes the other side of a pick we
        for pk in sports_early.load().get("picks") or []:    # have - board picks above, early plays here; the 🌍 under
            if pk.get("side") not in ("home", "away") or not pk.get("game_id"):   # takes no side)
                continue
            if pk.get("result") is None or str(pk.get("start") or "")[:10] in days:
                out.setdefault(pk["game_id"], pk["side"])
    except Exception:                                        # noqa: BLE001 - never breaks a live check
        pass
    for mid, side in stl.our_picks().items():               # 🎾 our pregame tennis picks lock their match too
        out.setdefault(f"tennis:{mid}", str(side))
    for pid, e in log.get("plays", {}).items():
        if e.get("date") in days and e.get("result") != "void":
            out[pid.rsplit(":", 1)[0]] = pid.rsplit(":", 1)[1]
    return out


def never_against_us(plays, locked):
    """Drop any live play on the other side of a game we're already on (a board pick, an early play, a live bet). The
    same side as our pick is fine (the owner, 10/4: "Jaguars can be both")."""
    return [p for p in plays if locked.get(p["id"].rsplit(":", 1)[0], p["id"].rsplit(":", 1)[1]) == p["id"].rsplit(":", 1)[1]]


def board(plays, showing=()):
    """Max 2 at once: plays already up keep their slot while they still qualify; open slots go to the best edge."""
    return sorted(plays, key=lambda x: (x["id"] not in showing, -x["edge"]))[:MAX_PLAYS]


SERIES_LOST_LIVE = 0.08       # the live knock on that spot (baseball: favorites that lost the last game, 50% vs ~58-60%)
_SERIES = {"at": 0.0, "games": {}}


def series_lost(g):
    """Playoffs: the side(s) that lost the last game of this series (sports.lost_last_in_series), the games file read
    at most every 10 minutes."""
    if (g.get("stype") or "") != "3":
        return set()
    try:
        if time.time() - _SERIES["at"] > 600:
            _SERIES.update(at=time.time(), games=sd.load_games())
        import sports
        return {side for side in ("home", "away") if sports.lost_last_in_series(_SERIES["games"], g, side)}
    except Exception:                                        # noqa: BLE001 - never blocks a live check
        return set()


def _judge(lg, ang, box, g, dk_f, scores_f, books_f, model, elo, st, now, showing, judged):
    """One live game -> its plays (marked judged when it had a real price)."""
    plays = []
    if lg in PAUSED:
        return plays                                       # (the owner, 10/4)
    es = scores_f[lg].result().get(g["id"].split(":", 1)[1]) if lg in scores_f else None
    if es is not None and es != (_score(box, "home"), _score(box, "away")):
        return plays                                       # the two score feeds disagree (a few seconds apart): wait
    fill_half(lg, g, box)                                  # ⚾ top / bottom of the inning when the box doesn't say
    lines_ = books_f[lg].result() if lg in books_f else []
    bov_ = book_line(lines_, g)
    dk_ = dk_f.result()
    mlh, mla, checked = two_books(dk_, bov_)
    src = book_src(lines_, g) if (mlh, mla) == tuple(bov_) and mlh is not None else "draftkings"   # (10/1: which book
    #                                                             the price came from - the Devils +145 never said)
    if mlh is None or mla is None:
        return plays                                       # the book paused its line: wait
    if src == "draftkings" and not checked and dk_an_agree(dk_, live_line(box)):
        checked, src = True, "draftkings+an"               # (11/2: no Bovada / BetRivers price to a plain request -
        #                                                    Action Network's own live line, in the list we already read,
        #                                                    is the second source; both must say the same thing)
    if src == "draftkings" and not checked:
        DK_ONLY[0] += 1                                    # (counted apart: it's no price we can bet on)
        return plays                                       # (the owner, 10/4: DraftKings via ESPN has no time stamp - a
    #                                                        cached price could post a bet: alone it needs a 2nd book)
    PRICED[0] += 1
    PRICE_SRC[src] = PRICE_SRC.get(src, 0) + 1
    judged.add(g["id"])
    params = model["params"].get(lg) or sm.default_params(lg)
    f = elo[lg].features(g)
    mkt = sm.market_p(g)
    p_model = sm.final_p(params, f, g) if mkt is not None else None
    ball = ball_value(lg, ang, box)
    ball_txt = (box.get("situation") or {}).get("display_short") or "" if ball else ""
    rec = None
    if lg in ("nfl", "ncaaf") and int(box.get("period") or 0) == 2:
        rec = second_half_ball(lg, g)            # who gets the ball to start the 2nd half
        if rec:
            if not ball and halftime(lg, ang, box):  # halftime: they have the ball next
                ball = HALF_BALL if rec == "home" else -HALF_BALL
                ball_txt = ""                        # not a scoring-range drive: no "they got the ball" reason
            elif not halftime(lg, ang, box):         # 2nd quarter: it counts more as the half runs out
                mins = _clock_min(box.get("clock"))
                ball += (HALF_BALL if rec == "home" else -HALF_BALL) * (1 - (mins if mins is not None else 15) / 15)
    lost = series_lost(g)
    for pl in evaluate(lg, g, box, mlh, mla, st, p_model, mkt, ball, ball_txt, now.hour, checked, showing, rec, lost):
        pl["an_id"] = ang.get("id")
        pl["src"] = src + ("+confirmed" if checked else "")
        plays.append(pl)
    return plays


NTFY_TOPIC = os.environ.get("NTFY_TOPIC", "d503-live-7b1123")     # subscribe in the free ntfy app to get the pushes
DASH_URL = "https://d503therapper.github.io/autonomous-crypto-engine/sports/"
NOTIFY = [True]               # (tests turn it off)


def notify(pl, back=False):
    """📲 Push a new live bet to phones through ntfy (free, no account): the team, the price, the score. Never blocks."""
    if not NOTIFY[0] or not NTFY_TOPIC:
        return
    o = f"+{pl['odds']}" if pl["odds"] > 0 else str(pl["odds"])
    body = f"{pl['team']} ML {o} — {pl.get('score', '')}, {pl.get('clock', '')}. {pl.get('line', '')}".strip()
    title = f"{'BACK ON: ' if back else ''}🔥 LIVE PLUS MONEY: {pl['team']} {o}"
    return alert(title, body, "rotating_light", ref=pl.get("id"))


def alert(title, body, tag="rotating_light", ref=None):
    """📲 One alert to everybody: the dashboard's own 🔔 alerts (straight to our Worker) + the ntfy channel. Never blocks."""
    raw = None
    req = urllib.request.Request(f"https://ntfy.sh/{NTFY_TOPIC}", data=body.encode(), method="POST", headers={
        "Title": title.encode("latin-1", "ignore").decode("latin-1"), "Tags": tag, "Click": DASH_URL, "Priority": "high"})
    try:
        raw = urllib.request.urlopen(req, timeout=5).read()
    except Exception as e:                                   # noqa: BLE001 - a push failing never stops the watch
        sd.ERRORS.append(f"notify: {str(e)[:60]}")
    return sd.web_push(raw, title, body, ref=ref)            # 🔔 the dashboard's alerts - even if ntfy is down


def hold(plays, showing, now_s):
    """A new play (or one coming back on) goes up - and pings every phone - only once it's qualified every check for
    HOLD_S seconds. A check it misses starts its clock over. A play already up stays under the usual rules."""
    held = {p["id"]: SEEN.get(p["id"], now_s) for p in plays}
    SEEN.clear()
    SEEN.update(held)
    return [p for p in plays if p["id"] in showing or now_s - held[p["id"]] >= HOLD_S]


def cycle(games, model, log, now=None, st=None, showing=(), prev=None):
    """Scan every live game -> the plays on the board right now. Max 2 at a time, no limit per day: a play that's
    up stays up while its value's still there (`showing`); a new one only takes a slot that's open."""
    now = now or datetime.now(timezone.utc)
    st = sc.load() if st is None else st
    key = (id(games), len(games))
    if _ELO.get("key") != key:                                   # ratings replay once per games reload, not every cycle
        _ELO.update(key=key, elo=sm.ratings(games, model))
    elo = _ELO["elo"]
    plays = []
    SCORES.clear()                # rebuilt every check (finals stay while the feed still lists them)
    judged = set()                # games priced and judged this check (the rest were paused / out of sync)
    WATCHING[0] = PRICED[0] = DK_ONLY[0] = ESPN_ONLY[0] = 0
    BOOKS.clear()
    PRICE_SRC.clear()
    with ThreadPoolExecutor(12) as ex:                          # everything in parallel: live lines move fast
        angs_by = dict(zip(sd.LEAGUES, ex.map(fetch_live_any, sd.LEAGUES)))
        live_lgs = [lg for lg, angs in angs_by.items()
                    if any((a.get("boxscore") or {}).get("period") and str(a.get("status") or "").lower() not in DONE
                           for a in angs)]
        score_lgs = live_lgs + sorted(_started_lgs(games, now) - set(live_lgs))   # (+ where our own schedule says a
        scores_f = {lg: ex.submit(espn_scores, lg) for lg in score_lgs}           #  game's on: ESPN's board by game id)
        books_f = {lg: ex.submit(bovada_live, lg, len(angs_by[lg])) for lg in live_lgs}
        todo = []
        for lg, angs in angs_by.items():
            for ang in angs:
                status = str(ang.get("status") or ang.get("real_status") or "").lower()
                box = ang.get("boxscore") or {}
                _keep_score(games, lg, ang, box, status)
                if status in DONE or not box.get("period"):
                    _grade(log, ang)
                    if status in ("complete", "closed", "final") and ang.get("id"):
                        FINALS.add(ang.get("id"))
                    continue
                WATCHING[0] += 1                               # a game going right now
                g = _match(games, lg, ang)
                if g:
                    todo.append((lg, ang, box, g, ex.submit(dk_live, lg, g)))
        for lg, ang, box, g, dk_f in todo:
            try:
                plays += _judge(lg, ang, box, g, dk_f, scores_f, books_f, model, elo, st, now, showing, judged)
            except Exception as e:                           # noqa: BLE001 - one bad game never sinks the whole check
                sd.ERRORS.append(f"live {g['id']}: {type(e).__name__} {str(e)[:80]}")
        for lg, f in scores_f.items():                       # ESPN's board by game id: a score for every stored game
            try:                                             # going that Action Network's list missed or misnamed
                f.result()
            except Exception:                                # noqa: BLE001
                pass
        ESPN_ONLY[0] = espn_backstop(games, list(scores_f))
    if TENNIS_ON[0]:
        try:                                                 # 🎾 tennis: same board, same rules
            plays += tennis_plays(log, now, showing, judged, plays)
        except Exception as e:                               # noqa: BLE001 - tennis never sinks the whole check
            sd.ERRORS.append(f"live tennis: {type(e).__name__} {str(e)[:80]}")
    stamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    for p in plays:
        p["seen"], p["paused"] = stamp, False
    have = {p["id"] for p in plays}
    for pid, old in (prev or {}).items():                    # a play that's up, on a game the book paused this check:
        if pid in have or pid not in showing or pid.rsplit(":", 1)[0] in judged:
            continue                                         # (judged and no longer value = it comes down)
        seen = datetime.strptime(old.get("seen", stamp)[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
        if (now - seen).total_seconds() <= PAUSE_HOLD_S:
            plays.append({**old, "paused": True})            # hold it - the line's coming back
    uniq = {}
    for p in plays:                                          # one play per game side (a game can be on two days' lists)
        if p["id"] not in uniq or (uniq[p["id"]].get("paused") and not p.get("paused")):
            uniq[p["id"]] = p
    plays = list(uniq.values())
    plays = never_against_us(plays, locked_sides(log, now))
    plays = hold(plays, showing, now.timestamp())             # held 2 checks in a row (no one-check blips)
    plays = settle_words(board(plays, showing), prev or {}, log)   # the wording stays put while a play is up
    for pl in plays:                                          # log the first time each play goes up (graded later)
        if pl["id"] not in log["plays"]:
            log["plays"][pl["id"]] = {"posted": now.strftime("%Y-%m-%dT%H:%MZ"), "team": pl["team"], "odds": pl["odds"],
                                      "league": pl["league"], "score_at_post": pl["score"], "clock_at_post": pl["clock"],
                                      "side": pl["id"].rsplit(":", 1)[1], "an_id": pl["an_id"], "result": None,
                                      "reasons": pl["reasons"], "date": now.astimezone(PT).date().isoformat(),
                                      "p": pl["p"]}
            log["plays"][pl["id"]].update({k: pl[k] for k in ("tour", "match", "double_down", "tennis", "sport", "opp", "src")
                                           if k in pl and pl["league"] == "tennis"})
            if pl.get("src") and pl["league"] != "tennis":
                log["plays"][pl["id"]]["src"] = pl["src"]   # (10/1: every live bet says which book priced it)
            notify(pl)                                        # a new live bet: push it to everybody's phone
        elif log["plays"][pl["id"]].get("down") and log["plays"][pl["id"]].get("result") is None:
            log["plays"][pl["id"]].pop("down", None)          # it came down, now it's value again: back on top, quietly
            #                                                  (9/29: 'BACK ON' pings for bets we're already in read like
            #                                                  duplicates - one ping per bet, ever)
        pl["posted"] = log["plays"][pl["id"]]["posted"]
        if "words" in pl:
            log["plays"][pl["id"]].setdefault("words", pl["words"])   # (back up later = the same wording)
        e = log["plays"][pl["id"]]
        if not pl.get("paused") and e.get("result") is None:     # the longest the line got while the play was up
            e["best_odds"] = max(e.get("best_odds", e["odds"]), pl["odds"])
    for pid in showing:                                       # came down this check: remember, in case it comes back
        if pid not in {p["id"] for p in plays} and pid in log["plays"]:
            log["plays"][pid]["down"] = True
    return plays


# ---------------------------------------------------------------- 🎾 tennis
TENNIS_STALE_S = 600          # ESPN's tennis score runs behind: a score that hasn't moved in 10 minutes (a game takes
                              # ~4) can't be trusted against a live price - no new play, a play that's up holds paused
TENNIS_STRONG_PRE = 0.60      # "the engine liked this player pregame": one of our picks, or 60%+ on our own numbers
TENNIS_MAX_DOWN = 2           # the score isn't as bad as the price says: at most a break (2 games) down in this set
# 10/1, the owner ("we gotta tighten it up" - tennis live was 3-6 and popping up all night): a NEW tennis live play needs
# SUPER value - the books had this player as a big favorite before the match (65%+, about -185 or shorter) and now
# he's plus money, AND the engine's live read beats the live price by 10%+ (double every other sport's bar).
TENNIS_SUPER_PRE = 0.65
TENNIS_MIN_EDGE = 0.10
SCORE_SEEN = {}               # match id -> (score, first time we saw it): how long the score has sat still
TENNIS = {"watching": 0, "priced": 0, "stale": 0, "suspended": 0, "books": ""}
TENNIS_ON = [True]
TENNIS_BETS = [True]          # (the switch for new live tennis bets - scores + grading run either way. 9/29: back on
                              # with the price guards: match moneyline only, books agree, TENNIS_MAX_GAP)
_TN_CSV = [0.0]               # last time ungraded tennis plays were checked against matches.csv


PREV_TN = [0.0, []]           # yesterday's tennis scoreboards (a 30-second cache)


def tennis_feeds():
    """(live match rows from ESPN's ATP + WTA scoreboards, all their rows (for grading), Bovada live tennis lines)."""
    rows, seen = [], set()
    nxt = (datetime.now(timezone.utc) + timedelta(days=1)).strftime("%Y%m%d")
    prv = (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y%m%d")
    if time.time() - PREV_TN[0] > 30:                       # 10/1, the owner: Volynets (11 PM ET) won and the box still
        got = []                                             # said Algorithm 2 - a late-night match sits on YESTERDAY's
        for tour in stn.TOURS:                               # scoreboard, which the watcher never read, so it never saw
            try:                                             # it end. Now it does (every 30 seconds).
                got += stn.parse_espn(_get(fresh_url(stn.ESPN.format(tour=tour) + f"?dates={prv}")), tour)
            except Exception as e:                           # noqa: BLE001
                sd.ERRORS.append(f"espn tennis {tour} yesterday: {str(e)[:80]}")
        PREV_TN[0], PREV_TN[1] = time.time(), got
    for tour in stn.TOURS:
        for q in ("", f"?dates={nxt}"):                     # Asia's matches sit on the next day's scoreboard
            try:
                for r in stn.parse_espn(_get(fresh_url(stn.ESPN.format(tour=tour) + q)), tour):
                    if r["id"] not in seen:
                        seen.add(r["id"])
                        rows.append(r)
            except Exception as e:                           # noqa: BLE001
                sd.ERRORS.append(f"espn tennis {tour}: {str(e)[:80]}")
    for r in PREV_TN[1]:                                     # (today's copy wins when a match is on both)
        if r["id"] not in seen:
            seen.add(r["id"])
            rows.append(r)
    lines, ok = [], False
    for _ in (1,):
        try:
            raw_ = bovada_fresh("tennis")
            lines = stn.parse_bovada(raw_, live=True)
            for g_ in raw_ if isinstance(raw_, list) else []:          # event id -> the home player (for its scores)
                for e_ in g_.get("events") or []:
                    for c_ in e_.get("competitors") or []:
                        if c_.get("home"):
                            BOV_HOME[str(e_.get("id"))] = c_.get("name") or ""
            ok = True
        except Exception as e:                               # noqa: BLE001
            sd.ERRORS.append(f"bovada live tennis: {str(e)[:80]}")
            TENNIS["books"] = f"error {str(e)[:60]}"
            continue
    now_ms = time.time() * 1000
    lines = [{**ln, "stale": True} if not ln.get("mod") or now_ms - ln["mod"] > LINE_MAX_AGE_S * 1000 else ln
             for ln in lines]                                 # a price the book hasn't touched in 60s: not a live price
    lines = tennis_with_backups(lines, backup_tennis(), now_ms)
    if ok:
        by = {}
        for x in lines:
            if not x.get("stale"):
                by[x.get("src", "bovada")] = by.get(x.get("src", "bovada"), 0) + 1
        TENNIS["books"] = f"{len(lines)} live lines, {sum(by.values())} fresh" + \
            (" (" + ", ".join(f"{k} {v}" for k, v in sorted(by.items())) + ")" if by else "")
    return [r for r in rows if stn._state(r) == "live"], rows, lines


def backup_tennis():
    try:
        import sports_books
        return sports_books.tennis_backup()
    except Exception as e:                                   # noqa: BLE001
        sd.ERRORS.append(f"backup books tennis: {str(e)[:80]}")
        return []


def tennis_with_backups(lines, backups, now_ms):
    """Bovada's tennis lines + BetRivers for any match Bovada has no fresh price on. Fresh prices sort
    first (match_line takes the first line that fits a match), so a stale Bovada line never beats a fresh backup."""
    fresh_bov = [ln for ln in lines if not ln.get("stale")]
    out = list(lines)
    for x in backups:
        if now_ms - (x.get("mod") or 0) > LINE_MAX_AGE_S * 1000:
            x = {**x, "stale": True}
        if any(stn._last(x["a"]) in (stn._last(y["a"]), stn._last(y["b"])) and
               stn._last(x["b"]) in (stn._last(y["a"]), stn._last(y["b"])) for y in fresh_bov):
            continue                                         # Bovada has a fresh price on it: Bovada's stands
        out.append(x)
    return sorted(out, key=lambda ln: bool(ln.get("stale")))


def books_agree(m, lines):
    """Every book with a fresh, open price on this match says about the same thing (within BOOKS_AGREE)."""
    ps = []
    for src in {x.get("src", "bovada") for x in lines}:
        ln, flip = stn.match_line(m, [x for x in lines if x.get("src", "bovada") == src], hours=12)
        if ln is None or ln.get("stale") or ln.get("suspended") or not (_ok(ln.get("a_ml")) and _ok(ln.get("b_ml"))):
            continue
        a, b = (ln["b_ml"], ln["a_ml"]) if flip else (ln["a_ml"], ln["b_ml"])
        ps.append(sd.no_vig(a, b))
    return not ps or max(ps) - min(ps) <= BOOKS_AGREE


def tennis_stale(m, now_s):
    """ESPN's score is behind: it hasn't moved in TENNIS_STALE_S, or the feed says the match is held up."""
    key = (m.get("sets1"), m.get("sets2"), m.get("pts1"), m.get("pts2"))
    old = SCORE_SEEN.get(m["id"])
    if not old or old[0] != key:
        SCORE_SEEN[m["id"]] = (key, now_s)
        old = SCORE_SEEN[m["id"]]
    held = any(k in str(m.get("detail") or "").lower() for k in ("delay", "suspend", "rain", "interrupt"))
    return held or now_s - old[1] > TENNIS_STALE_S


def _ord(n):
    return {1: "1st", 2: "2nd", 3: "3rd"}.get(n, f"{n}th")


def _on_serve(s, side):
    """Is the current set on serve from `side`'s view? True / False / None (the feed doesn't say who's serving)."""
    ga, gb = s["games"] if side == 1 else s["games"][::-1]
    if ga == gb:
        return True
    if s["server"] not in (1, 2) or abs(ga - gb) > 1:
        return False if abs(ga - gb) > 1 else None
    nxt = s["server"] if side == 1 else 3 - s["server"]     # 1 = our player serves next
    first = nxt if (ga + gb) % 2 == 0 else 3 - nxt          # who served the set's first game
    leader = 1 if ga > gb else 2
    return leader == first                                  # the set's first server one game up = on serve


def tennis_situation(s, side, he):
    """'dropped the first set, but it's on serve in the 2nd' - the score from our player's side, in plain words."""
    sm_, st_ = s["sets"] if side == 1 else s["sets"][::-1]
    gm, gt = s["games"] if side == 1 else s["games"][::-1]
    n, os_ = s["set_no"], _on_serve(s, side)
    if sm_ < st_:
        first = "dropped the first set" if len(s["done"]) == 1 else f"is down {sm_}-{st_} in sets"
        if (gm, gt) == (0, 0):
            return first + f" and the {_ord(n)} is just starting"
        if gm > gt:
            return first + f", but {he}'s up {gm}-{gt} in the {_ord(n)}"
        if os_:
            return first + f", but the {_ord(n)} is on serve ({gm}-{gt})"
        return first + f" and trails {gm}-{gt} in the {_ord(n)}"
    if sm_ > st_:
        return f"is up {sm_}-{st_} in sets" + (f" and {gm}-{gt} in the {_ord(n)}" if (gm, gt) != (0, 0) else "")
    if gm < gt:
        return f"is down {gm}-{gt} in the {_ord(n)} set" + (" (on serve)" if os_ else "")
    if gm > gt:
        return f"is up {gm}-{gt} in the {_ord(n)} set"
    return f"is level at {gm}-{gt} in the {_ord(n)} set" if n > 1 or gm else "is level"


def tennis_reasons(s, side, p, ml, ours, model_pre):
    """The substantial reasons, tennis: the engine liked this player pregame (our pick, or a strong favorite on our
    numbers) AND the score state isn't as bad as the price implies."""
    out = []
    if ours:
        out.append(("ours", {}))
    if model_pre is not None and model_pre >= TENNIS_STRONG_PRE:
        out.append(("strong", {"p": model_pre}))
    gm, gt = s["games"] if side == 1 else s["games"][::-1]
    be = 1 / sd.decimal(ml)
    if gt - gm <= TENNIS_MAX_DOWN and p >= be + 0.02:
        out.append(("state", {"be": be, "p": p, "on_serve": _on_serve(s, side)}))
    return out


def tennis_substantial(rs):
    kinds = {k for k, _ in rs}
    return "state" in kinds and bool(kinds & {"ours", "strong"})


def _trailing(s, side):
    sm_, st_ = s["sets"] if side == 1 else s["sets"][::-1]
    gm, gt = s["games"] if side == 1 else s["games"][::-1]
    return sm_ < st_ or (sm_ == st_ and gm < gt)


def tennis_words(pl, s, side, rs, used, hold, n=0):
    """(the short line, the breakdown) in our voice - he/she by tour, rolled by the play's id (n: another wording, see
    settle_words), no 4-word run twice inside the play. `used` (the board's phrases) only collects ours: picking by
    it would make a play's words flicker as other plays come and go - settle_words keeps the board apart instead."""
    wta = pl["tour"] == "wta"
    he, him, his = ("she", "her", "her") if wta else ("he", "him", "his")
    me = stn._say_name(pl["team"])
    o = f"+{pl['odds']}"
    sit = tennis_situation(s, side, he)
    kinds = dict(rs)
    pct, be = round(100 * pl["p"]), round(100 * kinds["state"]["be"]) if "state" in kinds else None
    seed, mine = (pl["id"] if not n else f"{pl['id']}|{n}"), set()
    say = lambda key, **kw: sports_lingo.say(key, f"{seed}|{key}", mine, **kw)
    if pl["double_down"]:
        line = say("tl:dd", me=me, he=he, him=him, o=o, sit=sit)
    elif _trailing(s, side):
        line = say("tl:trail", me=me, he=he, him=him, o=o, sit=sit)
    else:
        line = say("tl:level", me=me, he=he, him=him, o=o, sit=sit)
    bd = []
    if "ours" in kinds:
        bd.append(say("tl:ours", me=me, he=he, him=him))
    if "strong" in kinds:
        bd.append(say("tl:strong", me=me, sp=round(100 * kinds["strong"]["p"])))
    if "state" in kinds:
        serve = {True: " and it's on serve", False: "", None: ""}[kinds["state"]["on_serve"]]
        bd.append(say("tl:state", me=me, sit=sit, serve=serve, he=he, his=his, hp=round(100 * hold)))
        bd.append(say("tl:math", me=me, him=him, pct=pct, o=o, be=be))
    bd.append(say("tl:bottom"))
    if used is not None:
        used |= mine
    return line, [x for x in bd if x]


def against_the_score(pre_p1, live_p1, book_p1, tol=MOVE_TOL):
    """The live price moved AGAINST the score (9/29: Garcia -115 pregame, up a break, and our line said +125 - the
    book's feed was minutes old, the real price was -150). A player the score helped since the first ball can't be
    longer than before it, and the other way round. True = don't trust this price."""
    helped = live_p1 - pre_p1
    moved = book_p1 - pre_p1
    return (helped > tol and moved < -tol) or (helped < -tol and moved > tol)


def evaluate_tennis(m, line, flip, pre, ours_side, hold=(), used=None):
    """Both players of one live match -> plays that clear every bar (plus money, LIVE_MIN_EDGE, the tuned min p,
    the MAX_GAP guard vs the price, the substantial reasons). line: Bovada's live line (not suspended)."""
    pre_p1 = pre.get("mkt_p1") if pre.get("mkt_p1") is not None else pre.get("model_p1")
    if pre_p1 is None:
        return []                                             # no pre-match number: no bet
    ml1, ml2 = (line["b_ml"], line["a_ml"]) if flip else (line["a_ml"], line["b_ml"])
    if not (_ok(ml1) and _ok(ml2)):
        return []
    p1, (pa, pb), s = stl.p1_live(m, pre_p1)
    book1 = sd.no_vig(ml1, ml2)
    up_any = any(f"tennis:{m['id']}:{k}" in hold for k in (1, 2))
    if abs(p1 - book1) > (MAX_GAP if up_any else TENNIS_MAX_GAP):
        return []                  # the price and the score don't agree (a bad price, a stale score, or the book knows).
        #                            A new bet needs them within 8 points; one that's up only comes down past 20
        #                            (9/29: Snigur went up and came right back down over a small price move)
    if against_the_score(pre_p1, p1, book1):
        return []                  # the score moved one way and the price the other: an old or wrong line, never value
    out = []
    used = set() if used is None else used
    for side, p, ml in ((1, p1, ml1), (2, 1 - p1, ml2)):
        pid = f"tennis:{m['id']}:{side}"
        up = pid in hold
        edge = p * sd.decimal(ml) - 1
        if ml < DOG_MIN or edge < (STAY_EDGE if up else LIVE_MIN_EDGE) or p < (STAY_P if up else min_p()) \
                or (up and ml > STAY_MAX_ODDS) or (not up and ml > LIVE_MAX_ODDS):
            continue
        mkt_pre = pre.get("mkt_p1")
        if not up and (edge < TENNIS_MIN_EDGE or mkt_pre is None
                       or (mkt_pre if side == 1 else 1 - mkt_pre) < TENNIS_SUPER_PRE):
            continue                   # (super value only: a big pre-match favorite gone plus money, 10%+ edge)
        mp = pre.get("model_p1")
        model_pre = None if mp is None else (mp if side == 1 else 1 - mp)
        ours = ours_side == side
        rs = tennis_reasons(s, side, p, ml, ours, model_pre)
        if not up and not tennis_substantial(rs):
            continue
        me, them = (m["p1_name"], m["p2_name"]) if side == 1 else (m["p2_name"], m["p1_name"])
        tour = stn.tour_of(m)
        if ours and _trailing(s, side) and tour != "wta" and not up:
            continue                   # DOUBLE DOWN is women's tennis only (the crew's call): no chasing a men's pick that's down
        pl = {"id": pid, "league": "tennis", "tour": tour, "emoji": "🎾",
              "sport": "Women's Tennis" if tour == "wta" else "Men's Tennis", "team": me, "opp": them, "odds": ml,
              "src": line.get("src", "bovada"),
              "edge": round(edge, 4), "p": round(p, 3), "score": stl.score_text(m, s), "clock": stl.clock_text(m, s),
              "ball": "", "an_id": None, "reasons": [k for k, _ in rs], "match": m["id"], "double_down": bool(ours and _trailing(s, side)),
              "tennis": {"sets": list(s["sets"]), "games": list(s["games"]), "done": [list(x) for x in s["done"]],
                         "pts": list(s["pts"]) if s["pts"] else None, "set_no": s["set_no"], "side": side}}
        hp = stl.hold_p(pa if side == 1 else pb)
        pl["line"], pl["breakdown"] = tennis_words(pl, s, side, rs, used, hp)
        pl["_words"] = lambda n, pl=pl, s=s, side=side, rs=rs, hp=hp: tennis_words(pl, s, side, rs, None, hp, n)
        out.append(pl)
    return out


def _tennis_result(m, side):
    st_ = stn._state(m)
    if st_ == "void" or (st_ == "retired" and int(m.get("done") or 0) < 1):
        return "void"
    if st_ in ("final", "retired") and int(m.get("winner") or 0) in (1, 2):
        return "won" if int(m["winner"]) == int(side) else "lost"
    return None


def grade_tennis(log, rows):
    """Grade logged tennis live plays once their match is over (retired before a set was done / walkover = void)."""
    by = {r["id"]: r for r in rows}
    for e in log["plays"].values():
        if e.get("league") == "tennis" and e.get("result") is None and e.get("match") in by:
            e["result"] = _tennis_result(by[e["match"]], e["side"])


def _grade_tennis_csv(log, now_s):
    """Plays whose match already left the live scoreboard: check the engine's stored results (every 10 minutes)."""
    if now_s - _TN_CSV[0] < 600 or not any(e.get("league") == "tennis" and e.get("result") is None for e in log["plays"].values()):
        return
    _TN_CSV[0] = now_s
    grade_tennis(log, list(stn.load_matches().values()))


def tennis_plays(log, now, showing=(), judged=None, taken=()):
    """Every live ATP / WTA match -> tennis plays (graded plays settle here too)."""
    judged = set() if judged is None else judged
    live, rows, lines = tennis_feeds()
    grade_tennis(log, rows)
    _grade_tennis_csv(log, time.time())
    pre = stl.load_prematch()
    ours = stl.our_picks()
    live_pending = {e.get("match") for e in log["plays"].values() if e.get("league") == "tennis" and e.get("result") is None}
    grade_tennis(log, rows)                                  # (graded here first, so the page rebuild has the result)
    TENNIS.update(watching=len(live), priced=0, stale=0, suspended=0)
    for m in rows:                                           # sets + games next to our pending tennis picks
        try:
            state = stn._state(m)
            if m["id"] in live_pending and state in ("final", "retired", "void"):
                FINALS.add(f"tennis:{m['id']}")                 # a live bet's match is over: its review goes up now
            if m["id"] in ours and state in ("final", "retired", "void"):
                FINALS.add(f"tennis:{m['id']}")                 # one of our matches is over: grade it right now
            if state == "live" or (state != "pre" and m["id"] in ours):
                mine = ours.get(m["id"]) or next((int(x.rsplit(":", 1)[1]) for x in showing
                                                  if x.startswith(f"tennis:{m['id']}:")), None)
                SCORES[f"tennis:{m['id']}"] = {**_tennis_score(m, mine), "tennis": True, "live": state == "live",
                                               "delayed": any(k in str(m.get("status", "")).upper() for k in ("DELAY", "SUSPEND", "RAIN"))}
                if state == "live" and mine:                    # ours / a live play up: Bovada's faster score
                    ln_, _ = stn.match_line(m, lines, hours=12)
                    k_ = f"tennis:{m['id']}"
                    SCORES[k_] = faster_score(SCORES[k_], _bovada_score(m, ln_, mine))
                if state == "live":                             # the book's point-by-point score: who's serving,
                    k_ = f"tennis:{m['id']}"                    # 15-0 / 30-0 (the owner, 9/29) - when it's as far along
                    lb, _ = stn.match_line(m, [x for x in lines if x.get("live")], hours=12)
                    bk = book_score(m, lb, SCORES[k_])
                    if bk and _games(bk) >= _games(SCORES[k_]):
                        SCORES[k_] = {**bk, "tennis": True, "live": True, "delayed": SCORES[k_].get("delayed", False)}
                    else:                                       # ESPN's points sit frozen ("0-15 sitting there
                        SCORES[k_] = {**SCORES[k_], "pts": None}   # forever", 9/29): only the book's, or none
                k_ = f"tennis:{m['id']}"
                SCORES[k_] = BEST.setdefault(k_, SCORES[k_]) if SCORES[k_].get("live") and \
                    _games(SCORES[k_]) < _games(BEST.get(k_, SCORES[k_])) else SCORES[k_]
                BEST[k_] = SCORES[k_]                        # a score never goes backwards (ESPN's servers disagree)
        except Exception:                                    # noqa: BLE001
            pass
    import sports_breakdown as sb
    used = sb.slang_in([x for p in taken for x in [p.get("line", "")] + list(p.get("breakdown") or [])])
    out = []
    now_s = time.time()
    for m in sorted(live, key=lambda r: r["id"]):
        stale = tennis_stale(m, now_s)
        ln, flip = stn.match_line(m, lines, hours=12)
        if ln is None or m["id"] not in pre:
            continue
        if not books_agree(m, lines):
            TENNIS["disagree"] = TENNIS.get("disagree", 0) + 1
            continue                                         # two books, two different prices: neither is trusted
        if ln.get("stale"):
            TENNIS["stale_line"] = TENNIS.get("stale_line", 0) + 1
            continue                                         # no confirmed price: nothing new; one that's up shows
                                                             # "line paused" and comes down after PAUSE_HOLD_S
        if ln.get("suspended"):
            TENNIS["suspended"] += 1
            continue                                         # the book suspended it: wait (a play that's up holds)
        TENNIS["priced"] += 1
        if stale:
            TENNIS["stale"] += 1
            continue                                         # the score's behind: never act on it
        judged.add(f"tennis:{m['id']}")
        out += evaluate_tennis(m, ln, flip, pre[m["id"]], ours.get(m["id"]), showing, used)
    return out if TENNIS_BETS[0] else []                     # (scores + grading above keep running either way)


SCORES = {}                   # {game id: live score + clock} for the dashboard's pending picks (every sport + tennis)


FINAL_AT_PATH = os.path.join(sd.DATA, "final_at.json")   # game id -> when the watcher first saw it final (UTC)


def _final_at():
    try:
        return json.load(open(FINAL_AT_PATH))
    except (OSError, ValueError):
        return {}


FINAL_AT = _final_at()


def mark_final(gid, now=None):
    """The moment a game goes final: a lost parlay's 3 hours on the board count from its first losing game's end,
    not from whenever the grader caught up (the owner, 9/29)."""
    if not gid or gid in FINAL_AT:
        return
    now = now or datetime.now(timezone.utc)
    FINAL_AT[gid] = now.strftime("%Y-%m-%dT%H:%MZ")
    cut = (now - timedelta(days=3)).strftime("%Y-%m-%dT%H:%MZ")
    for k in [k for k, v in FINAL_AT.items() if v < cut]:
        FINAL_AT.pop(k, None)
    try:
        with open(FINAL_AT_PATH + ".tmp", "w") as f:
            json.dump(FINAL_AT, f, indent=1, sort_keys=True)
        os.replace(FINAL_AT_PATH + ".tmp", FINAL_AT_PATH)
    except OSError:
        pass


def _keep_score(games, lg, ang, box, status):
    """The score and time left of one game (live, or final) - shown next to our pending picks with the LIVE tag."""
    try:
        if not box.get("period"):
            return
        g = _match(games, lg, ang)
        if not g:
            return
        _keep_game_score(lg, g, box, status)
    except Exception:                                         # noqa: BLE001 - a score never breaks the watch
        pass


def _keep_game_score(lg, g, box, status, src=None):
    """Write one stored game's score card (SCORES[g id]) from a box in Action Network's shape. True when written."""
    try:
        if not box.get("period"):
            return False
        if status in ("scheduled", "created"):
            return False                                      # not started yet - never "Final" (9/29: the Blackhawks
        #                                                       read "FINAL 0-0" ten minutes after puck drop: the odds feed
        #                                                       still said "scheduled", and that sat in DONE)
        if status in ("cancelled", "canceled", "postponed"):
            SCORES[g["id"]] = {"away": g["away_name"], "home": g["home_name"], "a": _score(box, "away"),
                               "h": _score(box, "home"), "clock": "Postponed", "live": False, "delayed": True}
        else:
            final = status in ("complete", "closed", "final")
            if final:
                mark_final(g["id"])
            SCORES[g["id"]] = {"away": g["away_name"], "home": g["home_name"], "a": _score(box, "away"),
                               "h": _score(box, "home"), "clock": "Final" if final else _clock_txt(lg, box), "live": not final}
        if src:
            SCORES[g["id"]]["src"] = src                      # (which feed it came from: a live check on the runner
        return True                                           #  shows how often Action Network's list misses a game)
    except Exception:                                         # noqa: BLE001 - a score never breaks the watch
        return False


BOV_HOME = {}                 # Bovada live tennis event id -> its home player
BOV_SCORE = {}                # event id -> (fetched at, score json)
BOV_SCORE_URL = "https://services.bovada.lv/services/sports/results/api/v1/scores/{eid}"
# (11/2: BOV_HDR - a Mac Chrome User-Agent + a Bovada Referer / Origin - is gone; every Bovada read sends PLAIN_HDR.)


def _bovada_score(m, ln, side):
    """🎾 Bovada's live score for one of our matches (games per set, who's serving - it posts each game within
    seconds; ESPN can lag a game or more). Same shape as _tennis_score, from OUR player's side. None if no luck."""
    eid = str((ln or {}).get("event") or "")
    if not eid:
        return None
    now_s = time.time()
    got = BOV_SCORE.get(eid)
    if not got or now_s - got[0] >= 3:                    # (at most every 3s a match - never hammer the book)
        try:
            with urllib.request.urlopen(urllib.request.Request(BOV_SCORE_URL.format(eid=eid), headers=PLAIN_HDR), timeout=5) as r:
                BOV_SCORE[eid] = got = (now_s, json.load(r))
        except Exception:                                 # noqa: BLE001
            BOV_SCORE[eid] = got = (now_s, (got or (0, None))[1])
    j = got[1]
    if not j:
        return None
    home = BOV_HOME.get(eid, "")
    same = lambda a, b: stn._last(a) == stn._last(b) or set(stn._norm(a)) == set(stn._norm(b))
    p1_home = bool(home) and same(home, m["p1_name"])
    if not p1_home and not (home and same(home, m["p2_name"])):
        return None                                       # can't tell who's who: leave it to ESPN
    hv = lambda d: (d.get("home", 0), d.get("visitor", 0)) if p1_home else (d.get("visitor", 0), d.get("home", 0))
    sets = [list(hv(x)) for x in j.get("previousPeriodsScore") or []]
    cur = j.get("currentPeriodScore")
    final = str((j.get("clock") or {}).get("period") or "").upper() == "FINAL"
    if cur and not final:
        sets.append(list(hv(cur)))
    elif cur and final and (not sets or list(hv(cur)) != sets[-1]):
        sets.append(list(hv(cur)))
    srv_ = ((j.get("sportDetails") or {}).get("tennis") or {}).get("server")
    srv = None if srv_ not in ("home", "visitor") else (0 if (srv_ == "home") == p1_home else 1)
    names = [stn._say_name(m["p1_name"]), stn._say_name(m["p2_name"])]
    done = len(j.get("previousPeriodsScore") or []) + (1 if final else 0)
    if side == 2:                                         # our player first
        names, sets = names[::-1], [x[::-1] for x in sets]
        srv = None if srv is None else 1 - srv
    return {"n": names, "sets": sets, "pts": None, "srv": srv, "done": done, "tennis": True, "live": not final,
            "src": "bovada", "first": 2 if side == 2 else 1}


BEST = {}                     # match -> the furthest-along score seen (ESPN's servers hand out older copies)


def _games(sc):
    return sum(a + b for a, b in (sc or {}).get("sets") or [])


def _set_over(g):
    a, b = g
    return max(a, b) >= 7 or (max(a, b) >= 6 and abs(a - b) >= 2)


def book_score(m, ln, base):
    """🎾 The book's live score (BetRivers posts every point) in the page's shape, lined up with `base` (our
    _tennis_score for this match: same names, same side first) - or None. Who's serving + 15-0 / 30-0 when it has them."""
    lv = (ln or {}).get("live")
    if not lv or not base:
        return None
    sets = [[a, b] for a, b in lv["sets"] if a >= 0 and b >= 0]
    while len(sets) > 1 and sets[-1] == [0, 0] and not _set_over(sets[-2]):
        sets.pop()                                           # (unplayed sets the book lists as 0-0)
    while len(sets) > 1 and sets[-1] == [0, 0] and sets[-2] == [0, 0]:
        sets.pop()
    if sets and _set_over(sets[-1]) and len(sets) < int(m.get("bo") or 3):
        sets.append([0, 0])                                  # a set just ended: the next one's at 0-0
    home = lv.get("home") or ""
    other = ln["b"] if home == ln.get("a") else ln["a"] if home == ln.get("b") else None
    got, home_is_p2 = stn.match_line(m, [{"a": home, "b": other, "start": ln.get("start"), "tour": ln.get("tour")}], hours=12) \
        if other else (None, False)
    if got is None:
        return None                                          # (can't tell who's who: never guess a score)
    p1_first = base["n"][0] == stn._say_name(m["p1_name"]) and base["n"][1] == stn._say_name(m["p2_name"])
    home_first = (not home_is_p2) == p1_first
    sw = (lambda t: list(t)) if home_first else (lambda t: [t[1], t[0]])
    pts = sw(lv["pts"]) if lv.get("pts") else None
    srv = None if lv.get("home_serves") is None else (0 if lv["home_serves"] == home_first else 1)
    return {**base, "sets": [sw(x) for x in sets], "pts": pts, "srv": srv, "done": max(0, len(sets) - 1), "src": "book"}


def faster_score(espn, bov):
    """ESPN's tennis score vs Bovada's: whichever is further along wins (Bovada usually posts each game first).
    ESPN's points only stay when both are on the same game - points from the last game would be wrong."""
    if not bov:
        return espn
    tot = lambda x: sum(a + b for a, b in x.get("sets") or [])
    if tot(bov) < tot(espn):
        return espn
    out = {**espn, **bov}
    out["pts"] = espn.get("pts") if tot(bov) == tot(espn) else None
    if out["pts"] is not None:
        out["srv"] = espn.get("srv", bov.get("srv"))
    return out


def _tennis_score(m, side=None):
    """A scoreboard like on TV, from OUR player's side when we're on the match: names, games per set, the current
    game's points, who's serving. {"n": [us, them], "sets": [[6, 4], [3, 2]], "pts": ["30", "15"], "srv": 0}"""
    s = stl.score_state(m)
    flip = side == 2
    sw = (lambda t: (t[1], t[0]) if t else t) if flip else (lambda t: t)
    names = [stn._say_name(m["p2_name"]), stn._say_name(m["p1_name"])] if flip else \
        [stn._say_name(m["p1_name"]), stn._say_name(m["p2_name"])]
    sets = [list(sw(x)) for x in s["done"]]
    g = sw(s["games"])
    if g and (g != (0, 0) or s.get("pts") or not sets):
        sets.append(list(g))
    pts = None
    if s.get("pts"):
        a, b = sw(s["pts"])
        name = {0: "0", 1: "15", 2: "30", 3: "40", 4: "AD"}
        pts = [str(a), str(b)] if s["games"] == (6, 6) else [name.get(a, str(a)), name.get(b, str(b))]
    srv = {1: 0, 2: 1}.get(s.get("server"))
    if flip and srv is not None:
        srv = 1 - srv
    return {"n": names, "sets": sets, "pts": pts, "srv": srv, "done": len(s["done"]), "first": 2 if flip else 1}
    # ("first": whose score is listed first - the page turns it to each box's own player. 10/1: a box read a score
    #  listed for OUR pick's player as its own, and a side-2 player showed the other guy's sets / a WIN as a LOSS)


def _score(box, side):
    for k in (f"total_{side}_points", f"{side}_score", f"{side}_points"):
        if box.get(k) is not None:
            return int(box[k])
    ls = box.get("linescore") or []
    return int(sum((p.get(f"{side}_points") or 0) for p in ls))


def _ord(n):
    return {1: "1st", 2: "2nd", 3: "3rd"}.get(n, f"{n}th")


def _clock_txt(league, box):
    """The game clock said plain, same way ESPN says it (the owner, 9/29: the time, the period, and whether it's an
    intermission or halftime): '6:12 - 2nd', '1st Intermission', 'Halftime', 'End of 3rd', 'OT', 'Top 5th'."""
    try:
        per = int(box.get("period") or 0)
    except (TypeError, ValueError):
        per = 0
    if league == "mlb":
        half = str(box.get("inning_half") or box.get("half") or "").lower()
        side = "Top" if half.startswith("t") else "Bot" if half.startswith("b") else "End" if half.startswith("e") else "Inning"
        return f"{side} {_ord(per)}" if per else side
    clk = str(box.get("clock") or "").strip()
    zero = clk in ("0:00", "00:00", "0.0", "0")                       # (an empty clock is no clock, not a break)
    if not per:
        return clk
    if league == "nhl":
        if per == 4:
            return f"{clk} - OT" if clk and not zero else "OT"
        if per > 4:                                                   # a shootout (no clock) or playoff 2OT, 3OT...
            return f"{clk} - {per - 3}OT" if clk and not zero else "SO"
        if zero:
            return f"{_ord(per)} Intermission" if per < 3 else "End of 3rd"
        return f"{clk} - {_ord(per)}" if clk else _ord(per)
    halves = league == "ncaab"
    last = 2 if halves else 4
    if per > last:
        return f"{clk} - OT" if clk and not zero else "OT"
    if zero:
        return "Halftime" if per == (1 if halves else 2) else f"End of {_ord(per)}{' Half' if halves else ''}"
    unit = " Half" if halves else ""
    return f"{clk} - {_ord(per)}{unit}" if clk else f"{_ord(per)}{unit}"


def _grade(log, ang):
    """Grade logged plays once their game is final."""
    status = str(ang.get("status") or "").lower()
    if status not in ("complete", "closed", "final"):
        return
    win = ang.get("winning_team_id")
    if win is None:
        return            # (10/2 audit: "complete" with no winner yet graded BOTH sides lost, for good - wait for it)
    for pid, e in log["plays"].items():
        if e["result"] is None and e.get("an_id") == ang.get("id"):
            e["result"] = "won" if (win == (ang.get("home_team_id") if e["side"] == "home" else ang.get("away_team_id"))) else "lost"


def record(log):
    w = sum(e["result"] == "won" for e in log["plays"].values())
    lo = sum(e["result"] == "lost" for e in log["plays"].values())
    return {"won": w, "lost": lo}


_DATA = {}


def _data(reload=False):
    """Games, model and key-player edges: loaded once, refreshed every ~10 minutes (not every 10-second check)."""
    if reload or not _DATA or time.time() - _DATA["t"] > 600:
        games = sd.load_games()
        sp.CACHE = sp.load()
        sm.KEY_EDGE = sp.key_edges(games, sp.CACHE)
        _DATA.update(t=time.time(), games=games, model=json.load(open(os.path.join(sd.DATA, "model.json"))))
    return _DATA["games"], _DATA["model"]


def _live_days():
    import sports_dashboard as sdb
    return sdb.live_days(datetime.now(PT))


def sources_status():
    """Each backup book's last read (for the hourly bug check): {"betrivers:mlb": "ok 3" | "down HTTP 403"}."""
    try:
        import sports_books
        now = time.time()
        out = {k: (f"ok {v.get('n', 0)}" if v.get("ok") else f"down {v.get('err', '')}")
               for k, v in sports_books.STATUS.items() if now - v.get("at", 0) < 600}
        out.update({f"actionnetwork:{lg}": "down - on ESPN's game list" for lg, t in AN_DOWN.items() if now - t < 600})
        return out
    except Exception:                                         # noqa: BLE001
        return {}


def today_bets(log):
    """Today's live bets (pending ones too) for the page's LIVE PLUS MONEY list - it adds any the built page
    doesn't have yet, so a bet shows the moment it's logged, not at the next page rebuild. Newest last."""
    import sports_dashboard as sdb
    days = sdb.live_days(datetime.now(PT))                   # (till the next board drops at 8 AM PT)
    out = []
    todays = [e for e in log.get("plays", {}).values() if e.get("date") in days]
    try:                                                     # its note, same as the built page's (9/29: a new bet
        stories = sdb.live_stories(todays)                   # showed with no note till the next rebuild)
    except Exception:                                        # noqa: BLE001
        stories = {}
    for pid, e in sorted(log.get("plays", {}).items(), key=lambda kv: kv[1].get("posted", "")):
        if e.get("date") not in days:
            continue
        story = stories.get(id(e), "")
        lg = e.get("league", "")
        tennis = lg == "tennis"
        out.append({"pid": pid, "team": e.get("team", ""), "odds": e.get("odds"), "result": e.get("result"),
                    "start": e.get("posted", ""),
                    "icon": "🎾" if tennis else sd.LEAGUES.get(lg, ("", "", "", "🏟️"))[3],
                    "sport": ("Women's Tennis" if e.get("tour") == "wta" else "Men's Tennis") if tennis
                    else sd.LEAGUES.get(lg, ("", "", lg.upper()))[2], "dd": bool(e.get("double_down")), "story": story})
    return out


def run():
    t0 = time.time()
    games, model = _data()
    log = json.load(open(LOG)) if os.path.exists(LOG) else {"plays": {}}
    try:
        prev = {p["id"]: p for p in json.load(open(LIVE_JSON)).get("plays") or []}
    except (OSError, ValueError):
        prev = {}
    _TUNED.update(self_tune(log))
    plays = cycle(games, model, log, showing=list(prev), prev=prev)
    grade_from_games(log, games)
    health = health_check()
    out = {"updated": int(time.time() * 1000), "plays": plays, "record": record(log),
           "live_games": WATCHING[0] + TENNIS["watching"], "tennis": dict(TENNIS), "scores": dict(SCORES),
           "done": {pid: e["result"] for pid, e in log["plays"].items()          # today's graded live bets: a page
                    if e.get("date") in _live_days() and e.get("result")},   # still showing one
                                                                                                      # pending refreshes
           "today": today_bets(log),
           "sources": sources_status(),
           "health": health,
           "priced": PRICED[0], "dk_only": DK_ONLY[0], "min_p": round(min_p(), 3),   # (the bar a new bet needs now)
           "price_src": dict(PRICE_SRC), "ua": sh.UA,                          # (11/2: which honest source priced it)
           "espn_only": ESPN_ONLY[0],                                          # (scores Action Network's list missed)
           "errors": sd.ERRORS[-3:], "books": dict(BOOKS),
           "took_s": round(time.time() - t0, 1)}
    del sd.ERRORS[:]
    os.makedirs(os.path.dirname(LIVE_JSON), exist_ok=True)
    with open(LIVE_JSON, "w") as f:
        json.dump(out, f, indent=1)
    with open(LOG, "w") as f:
        json.dump(log, f, indent=1, sort_keys=True)
    print(f"{datetime.now(timezone.utc):%H:%M:%S} live ({time.time() - t0:.1f}s): {WATCHING[0]} games live, {PRICED[0]} priced by a sportsbook, {len(plays)} plays on the board" + "".join(f"\n   {p['team']} {p['odds']:+d} ({p['score']}, {p['clock']}) edge {p['edge']:.1%} [{p.get('src', '?')}]"
                                                    + (f" [{p['src']}]" if p.get("src") else "") for p in plays))
    return plays


TUNE = os.path.join(sd.DATA, "live_tune.json")
TUNE_N = 10                   # graded live bets (with the chance we gave them) before the engine grades itself


def self_tune(log):
    """The live feature grades itself: the chance we gave our last 30 live bets vs how often they actually hit.
    Hitting less than we said (by 8%+) = raise the bar for new bets; hitting more = ease it back toward the floor."""
    rows = sorted((e for e in log["plays"].values() if e.get("result") in ("won", "lost") and e.get("p")),
                  key=lambda e: e["posted"])[-30:]
    try:
        with open(TUNE) as f:
            t = json.load(f)
    except (OSError, ValueError):
        t = {"min_p": LIVE_MIN_P}
    if len(rows) < TUNE_N or t.get("n_seen") == len(rows) and t.get("last") == rows[-1]["posted"]:
        return t
    said = sum(e["p"] for e in rows) / len(rows)
    hit = sum(e["result"] == "won" for e in rows) / len(rows)
    mp = t.get("min_p", LIVE_MIN_P)
    if hit < said - 0.08:
        mp = min(0.55, mp + 0.03)
    elif hit > said + 0.05:
        mp = max(LIVE_MIN_P, mp - 0.02)
    t = {"min_p": round(mp, 3), "said": round(said, 3), "hit": round(hit, 3), "n": len(rows), "n_seen": len(rows),
         "last": rows[-1]["posted"], "updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")}
    with open(TUNE, "w") as f:
        json.dump(t, f, indent=1)
    print(f"LIVE SELF-CHECK: said {said:.0%}, hit {hit:.0%} over {len(rows)} -> new bets need {mp:.0%}+", flush=True)
    return t


_TUNED = {}


def min_p():
    return max(LIVE_MIN_P, _TUNED.get("min_p", LIVE_MIN_P))


def health_check():
    """The live feature checks itself every cycle: games going but few or no sportsbook prices = something's broken.
    Problems go into live.json ("health") and the log, loud."""
    issues = []
    if WATCHING[0] and not PRICED[0]:                        # (11/2: plain requests only - when no honest source
        issues.append(NO_SOURCE)                             #  prices a live game, the feature says so and stays quiet)
    if WATCHING[0] >= 3 and PRICED[0] < WATCHING[0] / 2:
        issues.append(f"only {PRICED[0]} of {WATCHING[0]} live games have a sportsbook price we can bet on")
    if DK_ONLY[0]:
        issues.append(f"{DK_ONLY[0]} live game{'s' if DK_ONLY[0] > 1 else ''} priced only by DraftKings (via ESPN), no second "
                      "source (Bovada, BetRivers or Action Network's live line) agreeing - no live bet can post there")
    empty = [lg for lg, v in BOOKS.items() if v.startswith("0 groups") or v.startswith("error") or " 0 events" in v
             or ", 0 fresh events" in v]
    if empty and WATCHING[0]:
        issues.append("Bovada has no live lines for " + ", ".join(sorted(empty)))
    used = {lg: n for lg, n in FALLBACK.items() if n}
    if used:                                                 # (10/9: the liveOnly feed went dark, the full feed carried it)
        issues.append("Bovada's liveOnly feed had nothing for " + ", ".join(sorted(used)) + " - used the full feed's "
                      "live events instead (" + ", ".join(f"{lg} {n}" for lg, n in sorted(used.items())) + ")")
    issues += tennis_score_check()
    for x in issues:
        print(f"HEALTH: {x}", flush=True)
    return issues


NO_PTS = {}                   # tennis score id -> since when it's had no points / no server (live)
PTS_SEEN = {}                 # tennis score id -> (score, since when): a point score that never moves is frozen
PTS_FROZEN_S = 180            # (a point takes ~30s; 3 minutes on the same point = the feed's stuck)
NO_PTS_S = 60                 # a live tennis match on our page this long without the points or who's serving: flag it


def tennis_score_check(now_s=None):
    """🎾 The owner, 9/29: the points (15-30-40) and who's serving have to be right, to the second, and checked all
    the time. Every check: a live tennis match on our page that's gone a minute without points or a server gets
    flagged in live.json's health (the hourly bug check reads it too)."""
    now_s = now_s or time.time()
    out = []
    live_ids = set()
    for k, sc in SCORES.items():
        if not (k.startswith("tennis:") and sc.get("live") and not sc.get("delayed")):
            continue
        live_ids.add(k)
        key = (tuple(tuple(x) for x in sc.get("sets") or []), tuple(sc.get("pts") or ()))
        last = PTS_SEEN.get(k)
        if not last or last[0] != key:
            PTS_SEEN[k] = (key, now_s)
        elif sc.get("pts") and now_s - last[1] >= PTS_FROZEN_S:   # the same points for minutes: frozen, not live
            out.append(f"tennis {' vs '.join(sc.get('n') or [k])}: points frozen at "
                       f"{'-'.join(sc['pts'])} for {int(now_s - last[1])}s")
        if sc.get("pts") and sc.get("srv") in (0, 1):
            NO_PTS.pop(k, None)
            continue
        since = NO_PTS.setdefault(k, now_s)
        if now_s - since >= NO_PTS_S:
            n = " vs ".join(sc.get("n") or [k])
            out.append(f"tennis {n}: no {'points' if not sc.get('pts') else 'server'} for {int(now_s - since)}s")
    for k in [k for k in NO_PTS if k not in live_ids]:
        NO_PTS.pop(k, None)
    for k in [k for k in PTS_SEEN if k not in live_ids]:
        PTS_SEEN.pop(k, None)
    return out


def any_live_soon(games, within_min=45):
    """Is anything live now or starting soon? (else the watcher can rest) - 🎾 a priced tennis match counts too."""
    now = datetime.now(timezone.utc)
    if TENNIS_ON[0] and stl.any_live_soon(now, within_min):
        return True
    for g in games.values():
        if not g.get("start"):
            continue
        t = datetime.strptime(g["start"][:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
        if g["status"] == "live" or (g["status"] == "pre" and now - timedelta(hours=4) <= t <= now + timedelta(minutes=within_min)):
            return True
    return False


def _git(*args, timeout=60):
    """git, never hanging the watch (9/29: one stuck git call froze the live board on a dead +125 for minutes)."""
    import subprocess
    try:
        return subprocess.run(["git", *args], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        sd.ERRORS.append(f"git {args[0]} timed out")
        return subprocess.CompletedProcess(["git", *args], 124, "", "timeout")


LIVE_BRANCH = "live-data"      # live.json goes out on its own branch (one tiny commit, force-pushed) the moment it
                               # changes; phones read it from there. The graded log still lives on main.


def sync_log():
    """Every live bet any watch logged: main's copy + the one shipped with the board (live-data), merged."""
    try:
        mine = json.load(open(LOG)) if os.path.exists(LOG) else {"plays": {}}
        merged = sd.merge_live_logs(mine, sd.live_log_from_branch())
        if merged != mine:
            with open(LOG, "w") as f:
                json.dump(merged, f, indent=1, sort_keys=True)
    except Exception as e:                                    # noqa: BLE001
        sd.ERRORS.append(f"log sync: {str(e)[:80]}")


def unstick():
    """A pull that stopped mid-rebase leaves git refusing every later commit and push - silently (9/29: an hour of live
    bets never reached main). Clear it."""
    g = os.path.join(".git")
    if os.path.isdir(os.path.join(g, "rebase-merge")) or os.path.isdir(os.path.join(g, "rebase-apply")):
        _git("rebase", "--abort")
        sd.ERRORS.append("cleared a stuck rebase")
    if os.path.exists(os.path.join(g, "MERGE_HEAD")):
        _git("merge", "--abort")


UNMERGED_FIX = True   # 🧊 12/9 (the board review - what the 12/8 grading fixes did not reach): the watcher's grader
#   settled the Flyers at 02:38 UTC and South Dakota at 04:00 UTC, minutes after each final, and NEITHER grade reached
#   main from that watch - the hourly run shipped the first at 02:56, the next job's fresh checkout the second at 04:20.
#   From 02:23 to 04:50 the watch started 36 graders and landed 2 commits. WHY: the grader writes files it never commits
#   (the card audit, the pick / slate checks, the goalie page, the source status ...); the hourly run commits its own
#   copies of the same files; the watcher's next "pull --rebase --autostash" rebases fine, then cannot put its dirty
#   copy back - git exits 0 ("Applying autostash resulted in conflicts"), leaves the file full of conflict markers and
#   UNMERGED in the index, and from then on refuses EVERY commit and EVERY pull ("you have unmerged files") until the
#   job ends, 45 minutes later. Nothing said so: unstick() looks for a stopped rebase / merge, and _ship never printed
#   a refused commit or push (results/studies/daily_1209/stall_repro.sh shows it on two throwaway repos; watch_log_out.txt
#   is the night). NOW: any unmerged file is put back to main's copy the moment a pull leaves one (main's is the newer
#   hourly copy - the watcher's was a side file it never ships), the leftover autostash is dropped, the log says so,
#   and a refused commit / push is printed ("SHIP FAILED"). False = as before.


def clear_unmerged():
    """Files a pull left unmerged (its autostash would not go back on) -> main's copy, the index clean again, the
    leftover autostash dropped. [the files] - empty when the checkout is fine."""
    if not UNMERGED_FIX:
        return []
    r = _git("diff", "--name-only", "--diff-filter=U")
    files = [f.strip() for f in (r.stdout or "").splitlines() if f.strip()] if r.returncode == 0 else []
    if not files:
        return []
    _git("reset", "-q")                                      # the index back to HEAD (nothing in the worktree moves)
    for i in range(0, len(files), 50):
        _git("checkout", "HEAD", "--", *files[i:i + 50])     # main's copy of each file - never one with conflict markers
    top = (_git("stash", "list", "--format=%gs").stdout or "").splitlines()[:1]
    if top and "autostash" in top[0].lower():                # (git kept the copy it could not put back "safe" - it is
        _git("stash", "drop", "-q")                          #  the stale side file; one would pile up every pull)
    msg = (f"the checkout was stuck on {len(files)} unmerged file{'s' if len(files) != 1 else ''} after a pull "
           f"({', '.join(os.path.basename(f) for f in files[:4])}{' ...' if len(files) > 4 else ''}) - main's copy taken, "
           "commits and pulls work again")
    sd.ERRORS.append(msg)
    print(f"{datetime.now(timezone.utc):%H:%M:%S} {msg}", flush=True)
    return files


PULL_ONE_BRANCH = True   # 🏁 12/10 daily studies - WHY A GRADE WAITS AT THE START OF EVERY WATCH (results/studies/daily_1210/
#   shallow_pull_time.sh, measured on throwaway clones): the job's checkout is a depth-1 clone (actions/checkout) and
#   the watcher's pull named no branch, so git fetched EVERY branch of the repository (30 of them) with its whole
#   history - 353 to 376 seconds and 2.6 GB, against the 60-second limit on every git call here. The first pull of every
#   job was killed at the limit, so the new watch graded the copy it was born with (E Michigan and Maryland were each
#   "settled" a second time by the next job) and its pushes were refused "fetch first" about 90 seconds apart (a pull
#   to the limit, then a push): the night of 12/9 printed SHIP FAILED five times, every one in a job's first minutes,
#   and BYU's grade - settled 05:13 UTC - reached main from the hourly run at 05:28. The same pull naming its branch
#   ("git pull ... origin main"): 8 seconds, 40 commits behind. The hourly job always named its branch. False = as before.


def pull_args():
    """("origin", <this checkout's branch>) - the one branch the watcher needs; () when the switch is off or the
    checkout sits on no branch (then git pulls as before)."""
    if not PULL_ONE_BRANCH:
        return ()
    b = str(getattr(_git("rev-parse", "--abbrev-ref", "HEAD"), "stdout", "") or "").strip()
    return ("origin", b) if b and b != "HEAD" else ()


def pull():
    """Pull main safely: clear a stuck rebase / an unmerged file first, never leave one behind (clear_unmerged), and
    put back any live bet a conflicting pull dropped from the log."""
    unstick()
    clear_unmerged()                                         # (a checkout frozen by an earlier pull refuses this one)
    r = _git("pull", "-q", "--rebase", "--autostash", "-X", "theirs", *pull_args())
    clear_unmerged()                                         # (🧊 12/9: the autostash that would not go back on)
    sync_log()
    return r


def push_live():
    """Force-push docs/sports/live.json as the only file of the live-data branch (seconds, no history pile-up)."""
    blob = _git("hash-object", "-w", LIVE_JSON).stdout.strip()
    entries = f"100644 blob {blob}\tlive.json\n"
    if os.path.exists(LOG):                                  # the live-bet log rides along: it never depends on main
        entries += f"100644 blob {_git('hash-object', '-w', LOG).stdout.strip()}\tlive_log.json\n"
    import subprocess
    tree = subprocess.run(["git", "mktree"], input=entries, capture_output=True, text=True,
                          timeout=30).stdout.strip()
    commit = _git("commit-tree", tree, "-m", f"live {datetime.now(timezone.utc):%H:%M:%S}").stdout.strip()
    for _ in range(3):
        if _git("push", "-q", "-f", "origin", f"{commit}:refs/heads/{LIVE_BRANCH}", timeout=20).returncode == 0:
            return True
        time.sleep(2)
    return False


GRADER = [None]              # the background grading job (a game ended): the live board never waits on it
GRADER_AT = [0.0]            # when it started
GRADER_MAX_S = 8 * 60        # 11/12 (the owner: "Not updating, it should be"): a grader stuck past this is killed - it
#                              held git 'busy' with no limit, so the watch never pulled or graded again while the live
#                              board's heartbeat kept the health check happy (03:35-04:04 UTC, nothing graded)


def grade_in_background(msg, recheck=False):
    """Grade + rebuild the page in a separate process - it can take minutes on the runner, and the live board must keep
    updating every few seconds meanwhile. One at a time. recheck = the watch is only looking again for a grade (the
    2-minute look after a final, the overdue-pick look): a pass that grades nothing ends there (sports.quick)."""
    import subprocess
    if grading():
        return False
    GRADER[0] = subprocess.Popen([sys.executable, "-u", "-c",
                                  f"import sports_live; sports_live.publish_results({msg!r}, recheck={bool(recheck)!r})"])
    GRADER_AT[0] = time.time()
    _grader_pid(GRADER[0].pid)
    print(f"{datetime.now(timezone.utc):%H:%M:%S} grading in the background", flush=True)
    return True


GRADER_PID = os.path.join(tempfile.gettempdir(), "d503_grader.pid")   # 11/15 FABLE AUDIT: the grader a watch started
#   outlives that watch when the watchdog restarts it (os._exit) - the new watch knew nothing of it and started a second
#   grader on the same checkout (two git commits / pushes at once). The pid is on disk: a grader still alive from the
#   watch before counts as "grading" until it ends or passes GRADER_MAX_S.


def _grader_pid(pid=None):
    """Write the running grader's pid (pid given) - or read back (pid, started) of the last one, None when unreadable."""
    try:
        if pid is not None:
            with open(GRADER_PID, "w") as f:
                f.write(f"{pid} {time.time():.0f}")
            return None
        a, b = open(GRADER_PID).read().split()
        return int(a), float(b)
    except (OSError, ValueError):
        return None


ORPHAN_KILL = True    # 🧊 12/9: a grader the watch BEFORE this one started, still alive past GRADER_MAX_S, was only
#   IGNORED - the new watch started a second grader on the same checkout beside it (two processes committing and
#   pulling at once; the night of 12/8 the watchdog restarted the watch at 02:37 UTC, 12 minutes after it had started
#   a grader - full passes ran 9-15 minutes that night - and a second one started at 02:38 whether the first was done
#   or not). The watch's own stuck grader is killed at the limit (11/12);
#   now the orphan is too - only when the pid is still a grader (its command line says so; a reused pid is never
#   touched). False = ignored, as before.


def _kill_old_grader(pid, age_s):
    """Kill an orphan grader past GRADER_MAX_S (never a pid that is something else now). True = killed."""
    if not ORPHAN_KILL:
        return False
    try:
        with open(f"/proc/{pid}/cmdline", "rb") as f:
            cmd = f.read().replace(b"\0", b" ").decode("utf-8", "replace")
    except OSError:
        return False
    if "sports_live.publish_results" not in cmd:
        return False
    try:
        os.kill(pid, 9)
    except (OSError, ProcessLookupError):
        return False
    msg = f"a grader left by the watch before ran {age_s / 60:.0f} min - killed, the next one starts fresh"
    sd.ERRORS.append(msg)
    print(f"{datetime.now(timezone.utc):%H:%M:%S} {msg}", flush=True)
    return True


def orphan_grading(now=None):
    """Is a grader a watch BEFORE this one started still running (alive, younger than GRADER_MAX_S)?"""
    got = _grader_pid()
    if not got or (GRADER[0] is not None and GRADER[0].pid == got[0]):
        return False
    pid, at = got
    if (now or time.time()) - at > GRADER_MAX_S:
        _kill_old_grader(pid, (now or time.time()) - at)     # 🧊 12/9: past the limit it is killed, never just ignored
        return False
    try:
        os.kill(pid, 0)                                      # (signal 0: is it there?)
    except (OSError, ProcessLookupError):
        return False
    try:                                                     # (a finished child nobody reaped is a zombie - not grading)
        with open(f"/proc/{pid}/stat") as f:
            if f.read().rsplit(")", 1)[-1].split()[0] == "Z":
                return False
    except (OSError, IndexError):
        pass
    return True


CARD_NEWS_S = 5 * 60          # 11/13 (the owner: "the goalie info on the Predators card needs to update as soon as he's
GAMEDAY_AFTER_MIN = 150       # 🟢 11/23: ...and this long after the start while a questionable man is unsettled
CARD_NEWS_AHEAD_H = 4         # ruled to play ... always up to date"): while the watch runs, every 5 minutes the posted
#                               cards whose games start within 4 hours re-read the goalie page and the injury report
#                               (the hourly engine run did it alone - a goalie confirmed at 3:10 showed at 4:00)


GAMEDAY_OUT_MIN = 75          # 🧾 12/27: how long after the start a card with a man OUT (no game-day word yet) is re-read


def out_unsettled(leg):
    """🧾 12/27: the men a card has out (its lists, the ones it added, their top scorer the 🪑 line says sat the last
    game) the game-day read has not spoken for yet."""
    import sports
    gd = leg.get("gameday") or {}
    men = [sports._named(x) for k in ("outs", "opp_outs", "absent") for x in leg.get(k) or []] + list(leg.get("added_outs") or [])
    who = leg.get("opp_top_out_who")
    who = who[0] if isinstance(who, (list, tuple)) and who else who
    if isinstance(who, str) and who:
        men.append(who)
    return [n for n in dict.fromkeys(men) if n and n not in gd]


def card_news_due(games, picks, now=None):
    """The open posted legs whose games haven't started and start within CARD_NEWS_AHEAD_H hours."""
    import sports
    now = now or datetime.now(timezone.utc)
    out = []
    for p in picks or []:
        if p.get("status") != "open":
            continue
        for l in p.get("legs") or []:
            g = (games or {}).get(l.get("game_id"))
            if not g or g.get("status") not in sports.WATCH_STATUS or not g.get("start"):   # (11/18: through the game)
                continue
            try:
                t = datetime.strptime(g["start"][:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
            except ValueError:
                continue
            ahead = (t - now).total_seconds()
            if 0 <= ahead <= CARD_NEWS_AHEAD_H * 3600:
                out.append(l)
            elif -GAMEDAY_AFTER_MIN * 60 <= ahead < 0 and any(
                    c == "q" and n not in (l.get("gameday") or {}) for n, c in (l.get("rep_status") or {}).items()):
                out.append(l)                                # 🟢 11/23: a man still on the card's ❓ game-time line
                #   after the start - the live box score settles him ("is playing"), so the card keeps being re-read
            elif -GAMEDAY_OUT_MIN * 60 <= ahead < 0 and getattr(sports, "TRUTH_1227", False) and out_unsettled(l):
                out.append(l)                                # 🧾 12/27: ... and a man the card has OUT with no game-day
                #   word yet - if he is playing, the box score shows him inside the first hour (Franz Wagner, 12/12)
    return out


def publish_card_news(msg):
    """Re-check the posted cards' goalie / injury names now (sports.fresh_card_facts), rebuild the page and push when
    a card changed. Runs in the background slot, like the grader."""
    import importlib
    import sports
    try:
        pull()
        importlib.reload(sports)
        games = sd.load_games()
        path = os.path.join(sd.DATA, "picks.json")
        picks = json.load(open(path))
        legs = card_news_due(games, picks)
        if not legs:
            return
        sp.CACHE = sp.load()
        if any(l.get("league") == "nhl" for l in legs):
            import sports_goalies
            sports_goalies.sync(games)
        injuries = {lg: sd.fetch_injuries(lg) for lg in {l["league"] for l in legs} if lg in sd.INJ_LEAGUES}
        key = lambda: json.dumps([(l.get("stale"), l.get("fresh"), l.get("confirmed"), l.get("gameday"))
                                  for l in legs], sort_keys=True)
        before = key()
        sports.fresh_card_facts(games, legs, injuries)
        if key() == before:
            return
        sports._save("picks.json", picks)
        sports.quick()                                       # (rebuilds the page and the brain from the saved picks)
    except Exception as e:                                   # noqa: BLE001 - never stop watching over this
        print(f"card news failed: {e}", flush=True)
        return
    paths = [os.path.join(sd.DATA, "picks.json"), os.path.join(sd.DATA, "nhl_goalies.json"), "docs/sports/index.html",
             "docs/sports/brain.json", "docs/sports/reads.json"]
    _git("add", *[p for p in paths if os.path.exists(p)])
    if _git("diff", "--cached", "--quiet").returncode == 0:
        return
    _git("commit", "-qm", msg)
    for _ in range(4):
        pull()
        if _git("push", "-q").returncode == 0:
            return
        time.sleep(3)


def card_news_in_background(msg):
    import subprocess
    if grading():
        return False
    GRADER[0] = subprocess.Popen([sys.executable, "-u", "-c", f"import sports_live; sports_live.publish_card_news({msg!r})"])
    GRADER_AT[0] = time.time()
    _grader_pid(GRADER[0].pid)
    return True


def grading():
    """Is the background grader still going? One stuck past GRADER_MAX_S is killed (and the next one can start)."""
    g = GRADER[0]
    if g is None or g.poll() is not None:
        return orphan_grading()                              # (11/15: a grader the watch before this one left running)
    if time.time() - GRADER_AT[0] > GRADER_MAX_S:
        try:
            g.kill()
        except Exception:                                    # noqa: BLE001
            pass
        sd.ERRORS.append(f"grader stuck {(time.time() - GRADER_AT[0]) / 60:.0f} min - killed")
        print(f"{datetime.now(timezone.utc):%H:%M:%S} grader stuck - killed, the next one starts fresh", flush=True)
        GRADER[0] = None
        return False
    return True


def publish_results(msg, recheck=False):
    """Grade the picks the moment games end and rebuild the dashboard (sports.quick), then push picks + page to main.
    recheck (🏁 12/9) = only looking again for a grade: nothing graded = nothing rebuilt, the grader is free again."""
    import importlib
    import sports
    import sports_dashboard
    try:
        pull()   # grade the latest picks, never a stale copy (10/1 audit: pull FIRST, then reload - the reload ran
        #          the code from before this pull)
        importlib.reload(sports_dashboard)                   # the watcher runs for 50 min: always rebuild the page
        importlib.reload(sports)                             # with the newest pulled code, never an older look
        tn = 0
        try:                                                 # 🎾 our tennis picks first (the page below shows them)
            import sports_tennis
            tn = sports_tennis.quick_grade()
        except Exception as e:                               # noqa: BLE001
            print(f"tennis quick grade failed: {e}", flush=True)
        sports.QUICK_HOOK[0] = lambda: _ship(f"{msg}: grades first")   # 🏁 12/8: the grades go out before the slow pass
        try:
            graded, posted = sports.quick(recheck=recheck)   # grades the board + rebuilds the page
        finally:
            sports.QUICK_HOOK[0] = None
    except Exception as e:                                   # noqa: BLE001 - never stop watching over this
        print(f"quick grade failed: {e}", flush=True)
        return
    ok = _ship(f"{msg}: {len(graded)} graded, {len(posted)} new, {tn} tennis")
    if ok and posted:
        ping_posted(posted)                                  # 💰 1/1: a play the grader posts rings now, not next hour


def ping_posted(posted, popen=None):
    """💰 1/1 (sports_pings.GRADER_PINGS): the mid-day unit plays this grader just posted AND shipped are handed to a
    side process that rings each one once the live page shows its card - the hourly run's queue was the only ping and
    it rang two hours late on 1/1. Never raises, never touches git; the side process is no grader (its command line
    says so), so the watch never waits on it or kills it. -> the pings handed over."""
    try:
        import sports_pings
        if not sports_pings.GRADER_PINGS:
            return []
        q = sports_pings.for_picks(posted)
        if not q:
            return []
        import subprocess
        (popen or subprocess.Popen)([sys.executable, "-u", "sports_pings.py", json.dumps(q)], start_new_session=True,
                                    cwd=os.path.dirname(os.path.abspath(__file__)))
        for p in q:
            print(f"{datetime.now(timezone.utc):%H:%M:%S} mid-day ping handed to the page watcher: {p['title']}", flush=True)
        return q
    except Exception as e:                                   # noqa: BLE001 - the hourly run still pings
        print(f"grader ping failed: {str(e)[:80]}", flush=True)
        return []


SHIP_TRIES = 8   # 🏁 12/10 (the live log's first "SHIP FAILED": BYU's grade was ready at 05:25 UTC and 4 pushes 3 seconds
#   apart were all refused "fetch first" - the watchdog had restarted the watch at 05:30:55 and its own pull ran on the
#   same checkout at the same moment; the grade reached main at 05:44). Now 8 tries with a growing wait (3, 6, 9, 12,
#   15 s ...), and a ship that still fails says what the last pull said.


SHIP_MAX_S = 300   # 🏁 12/10 (daily studies - the night of 12/9 in the watcher's own job logs, results/studies/daily_1210/
#   watch_log_out.txt): FIVE grades printed "SHIP FAILED ... 4 pushes were refused" (02:07, 03:38, 04:23, 05:19, 05:31
#   UTC) and the four tries were NOT seconds apart - BYU settled at 05:13:18 and the fourth refusal printed at 05:19:24,
#   about 90 seconds a try (a pull running to its 60-second limit, then a push refused "fetch first" - the cause of
#   the slow pull is PULL_ONE_BRANCH above, fixed there). Main takes a commit every minute at night (the dashboard
#   refresh), so a try that slow never wins; and 8 tries at that pace is 12 minutes - past GRADER_MAX_S, so the watch
#   would kill the grader in the middle of a pull. Two things stay behind the fix, for the next slow night:
#   (1) the ship stops trying after SHIP_MAX_S seconds and says how long the tries took (inside the grader's limit);
#   (2) SHIP_LEFT: the grade's commit stays on the checkout, and the NEXT pass pushes it even when that pass has
#   nothing new to commit - before, a pass with nothing staged returned without a push, so a refused grade waited for
#   the next pass that happened to change a file (BYU: 05:19 -> 05:44, with "results 05:35"). False / 0 = as before.
SHIP_LEFT = True


def _unpushed():
    """How many commits this checkout holds that main does not (a ship that was refused leaves its commit here)."""
    r = _git("rev-list", "--count", "@{u}..HEAD")
    try:
        return int((r.stdout or "").strip() or 0) if r.returncode == 0 else 0
    except ValueError:
        return 0


def _ship(msg):
    """Commit + push the grader's files (picks, early plays, games, the page) to main."""
    paths = [LOG, TUNE, os.path.join(sd.DATA, "picks.json"), "docs/sports/index.html", "docs/sports/reads.json",
             "docs/sports/brain.json",   # (11/12, the owner: "Brain not updated" - the grader rebuilt it and never shipped it)
             os.path.join(sd.DATA, "games"), os.path.join(sd.DATA, "tennis", "picks.json"), FINAL_AT_PATH,
             os.path.join(sd.DATA, "early.json"), os.path.join(sd.DATA, "compound.json")]
    clear_unmerged()                                         # 🧊 12/9: a frozen checkout refuses every commit
    _git("add", *[p for p in paths if os.path.exists(p)])
    if _git("diff", "--cached", "--quiet").returncode == 0:
        left = _unpushed() if SHIP_LEFT else 0               # 🏁 12/10: a grade an earlier refused push left here
        if not left:
            return None
        print(f"{datetime.now(timezone.utc):%H:%M:%S} {left} commit{'s' if left != 1 else ''} an earlier refused push "
              "left on this checkout - pushing", flush=True)
    else:
        c = _git("commit", "-qm", msg)
        if c.returncode != 0:                                # (never silent again - 12/9: 34 of 36 graders shipped nothing)
            return _ship_failed(msg, "the commit was refused", c)
    r = p = None
    t0, n = time.time(), 0
    for i in range(SHIP_TRIES):
        p = pull()
        r = _git("push", "-q")
        n = i + 1
        if r.returncode == 0:
            if i:
                print(f"{datetime.now(timezone.utc):%H:%M:%S} shipped on try {n} ({time.time() - t0:.0f}s): {msg}", flush=True)
            return True
        if SHIP_MAX_S and time.time() - t0 > SHIP_MAX_S:     # 🏁 12/10: never tried past the grader's own limit
            break
        time.sleep(min(3 * (i + 1), 15))
    why = " ".join(str(getattr(p, "stderr", "") or "").split())[:160] if p is not None and p.returncode else ""
    took = time.time() - t0
    return _ship_failed(msg, f"{n} pushes were refused" + (f" in {took:.0f}s" if took >= 20 else "")
                        + (f" (the pull said: {why})" if why else "")
                        + (" - the commit stays on this checkout, the next pass pushes it" if SHIP_LEFT else ""), r)


def _ship_failed(msg, what, r):
    """Say a grade that did not reach main (the job log + the health list) - False."""
    err = " ".join(str(getattr(r, "stderr", "") or getattr(r, "stdout", "") or "").split())[:200]
    line = f"SHIP FAILED ({msg}): {what}{' - ' + err if err else ''}"
    sd.ERRORS.append(line)
    print(f"{datetime.now(timezone.utc):%H:%M:%S} {line}", flush=True)
    return False


def publish(msg):
    """Commit + push the live log to main - only when a play is first logged or graded. (live.json itself only
    goes out on the live-data branch; phones read it there.)"""
    clear_unmerged()                                         # 🧊 12/9: a frozen checkout refuses every commit
    _git("add", *[p for p in (LOG, TUNE) if os.path.exists(p)])
    if _git("diff", "--cached", "--quiet").returncode == 0:
        return
    _git("commit", "-qm", msg)
    for _ in range(4):
        pull()
        if _git("push", "-q").returncode == 0:
            return
        time.sleep(3)


def _board_key():
    try:
        d = json.load(open(LIVE_JSON))
    except (OSError, ValueError):
        return None
    return json.dumps([{k: v for k, v in p.items() if k not in ("posted", "seen")} for p in d.get("plays") or []], sort_keys=True) \
        + str(d.get("live_games"))


def _scores_key():
    try:
        return json.dumps(json.load(open(LIVE_JSON)).get("scores"), sort_keys=True)
    except (OSError, ValueError):
        return None


def _log_key():
    try:
        return open(LOG).read()
    except OSError:
        return None


CODE = ("sports_live.py", "sports_comeback.py", "sports_data.py", "sports_model.py", "sports_tennis.py",
        "sports_tennis_live.py")


def _code_hash():
    import hashlib
    h = hashlib.sha1()
    for p in CODE:
        try:
            with open(p, "rb") as f:
                h.update(f.read())
        except OSError:
            pass
    return h.hexdigest()


def backstop():
    """Every ~10 min while watching: if the tennis slate is due and not up, start the engine (GitHub skips schedules)."""
    if not os.environ.get("GH_TOKEN"):
        return
    import subprocess
    try:
        r = subprocess.run(["bash", "tools/backstop.sh"], capture_output=True, text=True, timeout=90,
                           env={**os.environ, "SKIP_LIVE": "1"})
        if r.stdout.strip():
            print(f"{datetime.now(timezone.utc):%H:%M:%S} {r.stdout.strip()[:200]}", flush=True)
    except Exception as e:                                        # noqa: BLE001 - never stops the watch
        print(f"backstop skipped: {e}", flush=True)


def queue_next():
    """Queue the next watch right behind this one (GitHub's 30-minute schedule can skip runs - a skipped run once left
    the live board stale). Needs GH_TOKEN (the workflow passes its own token). True if queued."""
    if not os.environ.get("GH_TOKEN"):
        return False
    import subprocess
    try:
        r = subprocess.run(["gh", "workflow", "run", "sports-live.yml", "--ref", "main"], capture_output=True, text=True,
                           timeout=60)
    except subprocess.TimeoutExpired:
        return False
    print(f"{datetime.now(timezone.utc):%H:%M:%S} next watch queued: {r.returncode == 0} {r.stderr.strip()[:100]}", flush=True)
    return r.returncode == 0


OVERDUE_EVERY_S = 5 * 60     # 🏁 11/21: how often an overdue open pick is re-graded (see overdue_picks)
GAME_LEN_MIN = {"ncaab": 120, "nba": 150, "nhl": 160, "ncaaf": 215, "nfl": 205, "mlb": 200, "tennis": 240}
OVERDUE_WINDOW_MIN = 240     # ...for this long after the game should have ended (a postponed game stops asking)


def overdue_picks(now=None, picks_path=None, early_path=None):
    """Open picks (the board's and the early box's) whose game should be over by now - its start + GAME_LEN_MIN for
    the league - and still sit ungraded, inside OVERDUE_WINDOW_MIN. [(game id, team)]."""
    now = now or datetime.now(timezone.utc)
    out = []

    def check(gid, team, start, lg):
        try:
            t = datetime.strptime(str(start)[:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
        except ValueError:
            return
        late = (now - t).total_seconds() / 60 - GAME_LEN_MIN.get(lg, 180)
        if 0 <= late <= OVERDUE_WINDOW_MIN:
            out.append((gid, team))
    try:
        d = json.load(open(picks_path or os.path.join(sd.DATA, "picks.json")))
        for p in (d.get("picks") if isinstance(d, dict) else d) or []:
            if p.get("status") != "open":
                continue
            for l in p.get("legs") or []:
                if l.get("result") in (None, "") and l.get("start"):
                    check(l.get("game_id"), l.get("team"), l["start"], l.get("league") or str(l.get("game_id", "")).split(":")[0])
    except (OSError, ValueError, AttributeError):
        pass
    try:
        e = json.load(open(early_path or os.path.join(sd.DATA, "early.json")))
        for p in e.get("picks") or []:
            if not p.get("result") and p.get("start"):
                check(p.get("game_id"), p.get("team"), p["start"], p.get("league") or "")
    except (OSError, ValueError, AttributeError):
        pass
    return out

REGRADE_S = 60 * 60   # after a game ends: re-grade every 2 min for this long (the results feed lags the live one -
#                       10/2: ESPN still had Blues-Stars 'live' 20+ min after the 4-0 final; the 20-minute window ran out
#                       and the Dog sat ungraded, so TODAY'S RESULTS never showed till a manual run)
STAY_MIN = 120     # a game within 2 hours keeps the watch up (idling) - it never shuts off right before kickoff again


BEAT = [0.0]      # when the watch last started a check (the watchdog reads it)
WATCHDOG_MAX_S = 480   # 11/15 FABLE AUDIT: the limit grows with each watchdog restart inside one job (the workflow counts
#                        them in WATCHDOG_TRIPS): 120s, 240s, 360s, 480s. A HUNG call is cured by the first restart; a check
#                        that is just SLOW (11/14: 25 games, 60-90s a check; a 50-game Saturday can pass 120s) tripped the
#                        same limit again every time - the watch never finished a check, never pushed the board and never
#                        reached the grader. The second try gets twice the room, so a slow night can't loop.


GRADE_TAIL_S = 240     # a watch whose time is up keeps checking this long while its own grader finishes (inside the
GRADE_END_WAIT_S = 45  # workflow's 5 spare minutes); after that the frozen wait for the grader is this short with games on


def own_grader_running():
    """Is the grader THIS watch started still going?"""
    g = GRADER[0]
    return g is not None and g.poll() is None


def watchdog_limit(trips=None):
    """The watchdog's limit for this watch: WATCHDOG_S, one more WATCHDOG_S for each restart the job has already had."""
    try:
        n = int(os.environ.get("WATCHDOG_TRIPS") or 0) if trips is None else int(trips)
    except ValueError:
        n = 0
    return min(WATCHDOG_MAX_S, WATCHDOG_S * (1 + max(0, n)))


def watchdog(limit=None):
    """A check stuck past WATCHDOG_S (a feed or git call hung - 9/29 the board froze on a dead +125): exit, and the
    workflow starts a fresh watch right away. Never a frozen board with games on."""
    import threading

    limit = limit or watchdog_limit()

    def run():
        while True:
            time.sleep(5)
            if BEAT[0] and time.time() - BEAT[0] > limit:
                print(f"{datetime.now(timezone.utc):%H:%M:%S} watchdog: a check hung {time.time() - BEAT[0]:.0f}s - restarting",
                      flush=True)
                os._exit(75)
    threading.Thread(target=run, daemon=True).start()


def loop(minutes, every_s=1):
    """Watch live games every `every_s` seconds for `minutes`. Phones see every change right away (live-data
    branch, plus a heartbeat every minute); the graded log goes to main when it changes. Rests when nothing's live."""
    end = time.time() + minutes * 60
    code = _code_hash()
    queued = False
    games, idle_since, started, last_board, last_log, last_push = None, None, False, None, _log_key(), 0.0
    last_pull, last_scores, last_grade, regrade_until = 0.0, None, 0.0, 0.0
    finals_seen = None
    last_news = [0.0]
    print(f"{datetime.now(timezone.utc):%H:%M:%S} watch starting", flush=True)
    BEAT[0] = time.time() + 120                                 # (startup gets 2 extra minutes)
    watchdog()
    _git("fetch", "-q", "origin", LIVE_BRANCH)                  # pick up where the last watch left off: plays that
    board = _git("show", f"origin/{LIVE_BRANCH}:live.json")      # are up stay up (they don't have to re-qualify)
    sync_log()
    if board.returncode == 0 and board.stdout.strip():
        with open(LIVE_JSON, "w") as f:
            f.write(board.stdout)
    resting, graded_first = False, False
    while time.time() < end or (own_grader_running() and time.time() < end + GRADE_TAIL_S):
        #   (11/15 audit: a grade still running at the end of the watch - the watch keeps CHECKING until it finishes, up to
        #    GRADE_TAIL_S, instead of standing still: the old wind-down waited up to 7 minutes on the grader with the board
        #    frozen and the next watch stuck behind it - a board 5+ minutes stale gets the run cancelled by the bug check,
        #    and the grader dies with it. The bug check logged "froze (5 min) - cancelled" on 11/14 02:04 / 21:31 and
        #    11/15 03:19 / 08:18 UTC - the last one after the watchdog fix; the run logs weren't at hand to pin each one.)
        t0 = time.time()
        BEAT[0] = t0
        if games is None or t0 - last_pull > 600:                      # pull the latest games/model every ~10 min
            last_pull = t0
            print(f"{datetime.now(timezone.utc):%H:%M:%S} pulling", flush=True)
            if not grading():                                # (the grader has git busy - pull next time)
                pull()
            BEAT[0] = time.time()                            # (11/12: each step gets its own clock - a 60s pull + a 30s
            #                                                  load tripped the 90s watchdog and the watch restarted
            #                                                  itself over and over, never reaching a game)
            if _code_hash() != code and not grading():      # new live code landed: restart on it right now, so a fix
                left = max(1.0, (end - time.time()) / 60)   # never waits behind a watch running the old code
                print(f"{datetime.now(timezone.utc):%H:%M:%S} new code - restarting on it ({left:.0f} min left)", flush=True)
                os.execv(sys.executable, [sys.executable, "-u", "sports_live.py", "--loop", f"{left:.1f}"])
            print(f"{datetime.now(timezone.utc):%H:%M:%S} loading data", flush=True)
            try:
                games, _ = _data(reload=True)
            except Exception as e:                           # noqa: BLE001 - (10/2 audit: a bad reload killed the
                print(f"data reload failed, keeping the last copy: {str(e)[:80]}", flush=True)   # whole watch)
            BEAT[0] = time.time()
            backstop()
            BEAT[0] = time.time()
        if any_live_soon(games, STAY_MIN) and not queued:       # the next watch lines up behind this one
            queued = queue_next()
            BEAT[0] = time.time()                                # (11/15: the queue call gets its own clock)
        if not any_live_soon(games, STAY_MIN):
            idle_since = idle_since or time.time()
            if (not started or time.time() - idle_since > 5 * 60) and time.time() >= regrade_until:   # nothing on (and
                #                                              nothing left to grade): don't burn the clock
                print("live: nothing on - resting")
                resting = True
                break
        else:
            idle_since = None
        started = True
        if finals_seen is None and not graded_first and not grading():   # (11/15 audit) A WATCH GRADES FIRST: whatever
            #   ended while no watch was up is graded BEFORE the first live check - on 11/14 the checks never finished, so
            #   the grade that sat behind them never started and a won play stayed open for 3+ hours. (The grade after the
            #   first check still runs as before - it is the one that marks the finals seen.)
            graded_first = grade_in_background(f"results {datetime.now(timezone.utc):%H:%M}")
        BEAT[0] = time.time()                                    # (11/15: the live check gets its own clock)
        try:
            run()
        except Exception as e:                                      # noqa: BLE001 - keep watching, and say why
            import traceback
            print(f"live cycle error: {e}", flush=True)
            traceback.print_exc()
            try:
                out = json.load(open(LIVE_JSON))
                out["crash"] = traceback.format_exc()[-800:]
                with open(LIVE_JSON, "w") as f:
                    json.dump(out, f, indent=1)
            except (OSError, ValueError):
                pass
        board = _board_key()
        scores = _scores_key()
        if board != last_board or (scores != last_scores and time.time() - last_push > 5) or time.time() - last_push > HEARTBEAT_S:
            print(f"{datetime.now(timezone.utc):%H:%M:%S} pushing the board", flush=True)
            if push_live():
                last_board, last_scores, last_push = board, scores, time.time()
        if time.time() - last_news[0] > CARD_NEWS_S and not grading():   # 🔄 11/13: posted cards keep up with the news
            try:
                if card_news_due(games, json.load(open(os.path.join(sd.DATA, "picks.json")))):
                    card_news_in_background(f"card news {datetime.now(timezone.utc):%H:%M}")
            except (OSError, ValueError):
                pass
            last_news[0] = time.time()
        if _log_key() != last_log and not grading():            # (git one job at a time)
            publish(f"live log {datetime.now(timezone.utc):%H:%M}")
            last_log = _log_key()
        if finals_seen is None:                                   # a watch starts: grade whatever ended meanwhile
            if grade_in_background(f"results {datetime.now(timezone.utc):%H:%M}"):
                finals_seen, last_grade = set(FINALS), time.time()
        elif FINALS - finals_seen:                                # a game just ended: grade it and post results now
            print(f"{datetime.now(timezone.utc):%H:%M:%S} games ended: grading", flush=True)
            if grade_in_background(f"results {datetime.now(timezone.utc):%H:%M}"):   # (busy? it stays queued)
                finals_seen, last_grade, regrade_until = set(FINALS), time.time(), time.time() + REGRADE_S
        elif time.time() < regrade_until and time.time() - last_grade > 120 and not grading():
            # the results feed can lag the live feed: keep grading every 2 min for an hour after a
            # game ends, so a pick never sits ungraded (the owner, 9/28: graded right away)
            if grade_in_background(f"results {datetime.now(timezone.utc):%H:%M}", recheck=True):
                last_grade = time.time()
        elif time.time() - last_grade > OVERDUE_EVERY_S and not grading() and overdue_picks():
            # 🏁 11/21 (the owner, on UT Rio Grande +160 2u: "The Rio game finished over 15 mins ago" / "Fix this bug
            # permanently"): a small-school game the live feeds don't carry never reaches FINALS, so its pick waited for
            # the hourly run. Any open pick whose game should be over is graded every few minutes until it is.
            print(f"{datetime.now(timezone.utc):%H:%M:%S} a pick's game should be over: grading", flush=True)
            if grade_in_background(f"results {datetime.now(timezone.utc):%H:%M}", recheck=True):
                last_grade = time.time()
        time.sleep(max(0.2, every_s - (time.time() - t0)))    # as tight as the feeds allow: a fresh look every second
    BEAT[0] = 0.0                                                 # (the wind-down isn't a hung check)
    if grading():                                                 # let a background grade finish before the job ends -
        try:                                                      # minutes when nothing's on, seconds when games are (the
            GRADER[0].wait(timeout=420 if resting else GRADE_END_WAIT_S)   # next watch is waiting and it grades first)
        except Exception:                                         # noqa: BLE001
            pass
    if os.path.exists(LIVE_JSON):                                 # end of watch: an empty board if nothing's on
        out = json.load(open(LIVE_JSON))
        if not started:
            out.update(plays=[], live_games=0)
        out["updated"] = int(time.time() * 1000)
        with open(LIVE_JSON, "w") as f:
            json.dump(out, f, indent=1)
        push_live()
    if _log_key() != last_log:
        publish("live: end of watch")


if __name__ == "__main__":
    if "--loop" in sys.argv:
        loop(float(sys.argv[sys.argv.index("--loop") + 1]))
    else:
        run()
    sys.exit(0)
