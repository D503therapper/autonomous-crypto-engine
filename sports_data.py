"""Sports data: games, final scores and moneyline odds from ESPN's public scoreboard API (no key).
Games are kept in data/sports/games/<league>/<YYYY-MM>.csv so an hourly commit only rewrites the
current month's file."""
import csv
import glob
import json
import os
import re
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ESPN = "https://site.api.espn.com/apis/site/v2/sports/{path}/scoreboard?dates={day}&limit=1000{extra}"
DATA = "data/sports"

PT_ = ZoneInfo("America/Los_Angeles")          # Pacific, both sides of the clock change (never a fixed -7h)

# league key -> ESPN path, extra query, display name, emoji
LEAGUES = {
    "nfl": ("football/nfl", "", "NFL", "🏈"),
    "ncaaf": ("football/college-football", "&groups=80", "College Football", "🏈"),
    "nba": ("basketball/nba", "", "NBA", "🏀"),
    "mlb": ("baseball/mlb", "", "MLB", "⚾"),
    "nhl": ("hockey/nhl", "", "NHL", "🏒"),
    "ncaab": ("basketball/mens-college-basketball", "&groups=50", "College Basketball", "🏀"),   # men's D1 only
}

ERRORS = []      # failed calls this run (only the first few are printed)
FIELDS = ["id", "league", "start", "status", "home", "away", "home_name", "away_name",
          "home_score", "away_score", "ml_home", "ml_away", "odds_time", "neutral",
          "ml_home_open", "ml_away_open", "spread_home", "spread_home_odds", "spread_away_odds",
          "inj_home", "inj_away", "sp_home", "sp_away", "stype", "country", "intl", "city", "state", "indoor",
          "elev", "wx_temp", "wx_wind", "wx_rain", "tzo", "ls_home", "ls_away",
          "h1_ml_home", "h1_ml_away", "h1_spread_home", "h1_spread_home_odds", "h1_spread_away_odds",
          "total", "over_odds", "under_odds", "tbd"]
# tbd (10/1 audit): ESPN's timeValid false - no start time set yet (stored at midnight ET, the wrong Pacific day: the
# Padres' NLDS Game 1 read as a Friday game). "1" = the board and the early plays skip it until a real time comes.
REAL = ("2", "3", "5", "?")     # regular season + playoffs (+ the NBA play-in, type 5); preseason / spring training /
#                                 all-star games don't count (10/1 audit: the play-in was left out, all-star games in)
EXHIBITION = {"AFC", "NFC", "American", "National", "EAST", "WEST", "World", "USA", "Canada", "Finland", "Sweden",
              "Atlantic", "Central", "Metro", "Pacific"}   # all-star / Pro Bowl / 4 Nations sides - never real games


NCAAB_REAL = {"American", "Pacific"}   # 🏀 11/3 opening-night audit: American (Patriot League) and Pacific (WCC) are
#   real Division I schools - the all-star names above read 632 of their college hoops games (305 priced) as exhibitions:
#   never a candidate, never in the ratings (sports_model.finals), their opponents' Elo short a game.


def exhibition(g):
    """An all-star / Pro Bowl / international showcase game (its 'teams' aren't franchises)."""
    real = NCAAB_REAL if g.get("league") == "ncaab" else ()
    return any((str(g.get(k) or "") in EXHIBITION and str(g.get(k) or "") not in real) or (g.get("league") in ("nba", "nhl")
               and str(g.get(k) or "").startswith("Team ")) for k in ("home_name", "away_name"))
ODDS = ["ml_home", "ml_away", "spread_home", "spread_home_odds", "spread_away_odds"]


# ---------------------------------------------------------------- 🔔 live bet alerts
def _push_key():
    """The engine's key for the Worker's /push (both sides make it from the Cloudflare secrets the repo already has;
    never printed, never stored)."""
    import hashlib
    a, t = os.environ.get("CLOUDFLARE_ACCOUNT_ID", ""), os.environ.get("CLOUDFLARE_API_TOKEN", "")
    return hashlib.sha256(f"d503-push|{a}|{t}".encode()).hexdigest() if a and t else ""


def web_push(ntfy_raw, title=None, body=None, ref=None):
    """After an ntfy post: hand its message id to the Worker's /push (from ask_url.txt) so the dashboard's native
    Web Push alerts ring too. The Worker looks the id up on ntfy itself, so no secret is needed. Runs in its own
    thread with a 5s timeout: never blocks, never raises (errors are logged). Returns the thread (tests join it)."""
    key = _push_key()
    try:
        nid = json.loads(ntfy_raw or b"{}").get("id") if ntfy_raw else None
        with open(os.path.join(DATA, "ask_url.txt")) as f:
            url = f.read().strip().rstrip("/")
    except Exception as e:                                   # noqa: BLE001 - no id / no Worker: ntfy still went out
        print(f"   web push skipped: {str(e)[:60]}")
        return None
    if not url.startswith("https://") or not (nid or (key and title)):
        return None
    # straight to the Worker with the engine's key (no ntfy lookup - Cloudflare can be blocked from ntfy); else the id
    payload = {"key": key, "title": title, "body": body or ""} if key and title else {"ntfy_id": nid}
    if ref:
        payload["ref"] = ref                                 # the bet: the Worker rings phones once per bet, ever

    def go():
        req = urllib.request.Request(f"{url}/push", data=json.dumps(payload).encode(), method="POST",
                                     headers={"Content-Type": "application/json", "User-Agent": "d503-engine"})
        try:
            urllib.request.urlopen(req, timeout=5).read()
        except Exception as e:                               # noqa: BLE001
            ERRORS.append(f"web push: {str(e)[:60]}")
            print(f"   web push failed: {str(e)[:60]}")

    t = threading.Thread(target=go, name="web-push")
    t.start()
    return t


# ---------------------------------------------------------------- odds helpers
def parse_american(x):
    """'+150' / '-175' / 150 / 'EVEN' -> int american odds, or None."""
    if x is None:
        return None
    if isinstance(x, (int, float)):
        return int(x) if abs(x) >= 100 else None
    s = str(x).strip().upper().replace("−", "-")
    if s in ("EVEN", "EV", "PK"):
        return 100
    try:
        v = int(float(s))
    except ValueError:
        return None
    return v if abs(v) >= 100 else None


def decimal(american):
    return 1 + (american / 100 if american > 0 else 100 / -american)


def implied(american):
    return 1 / decimal(american)


def no_vig(ml_home, ml_away):
    """Market's fair home-win probability with the bookmaker margin removed."""
    ph, pa = implied(ml_home), implied(ml_away)
    return ph / (ph + pa)


# ---------------------------------------------------------------- ESPN parsing
def _num(x):
    try:
        return float(str(x).replace("−", "-").replace("+", ""))
    except (TypeError, ValueError):
        return None


ODDS_BY_TEAM = True     # 🔀 11/30 (the weekly review, results/studies/weekly_1130/relist.out): ESPN turns a neutral-site
#   game's two teams round (home <-> away) hours after it first lists it - 14 college hoops games in four days of
#   Thanksgiving week - and in all six with a price in both snapshots THE PRICE STAYED IN ITS SLOT: one of the two
#   listings had the favorite's price on the other TEAM (Maryland -192 / San Diego St +160 at the 8:51 AM run, San Diego
#   St -218 / Maryland +180 in the final file). The game's home / away label is ESPN's editors'; the odds block is the
#   book's. When the block NAMES its own home and away teams and they are the game's teams the other way round, the
#   prices are read by TEAM - never by the label. A block that names no teams (or names them the same way round) reads
#   exactly as before - nothing is guessed. False = the label alone again.
ODDS_TURNED = []        # this run: (game home id, away id) of every odds block read by team - sync() says so in the log
RELISTED = []           # this run: (game id, "turned" / "stayed" / "no price", words) of every game ESPN re-listed - merge()


def _odds_turned(comp, o):
    """🔀 Does this odds block name its home team as the game's AWAY team and its away team as the game's home team?
    False whenever the block names no teams."""
    if not ODDS_BY_TEAM:
        return False
    ids = {c.get("homeAway"): str((c.get("team") or {}).get("id") or "") for c in comp.get("competitors") or []}
    h = str(((o.get("homeTeamOdds") or {}).get("team") or {}).get("id") or "")
    a = str(((o.get("awayTeamOdds") or {}).get("team") or {}).get("id") or "")
    return bool(h and a and h != a and ids.get("home") and ids.get("away") and h == ids["away"] and a == ids["home"])


def _odds_says(comp):
    """🔀 What the first odds block itself says about WHO its prices belong to, in a few words for the run log (never
    stored, never read by a pick): its "details" line (the favorite's short name and the spread) and the teams it names
    as home / away. "" when it says nothing."""
    for o in comp.get("odds") or []:
        def who(k):
            t = (o.get(k) or {}).get("team") or {}
            return str(t.get("abbreviation") or t.get("id") or "")
        bits = [str(o.get("details") or "").strip(), f"home {who('homeTeamOdds')}" if who("homeTeamOdds") else "",
                f"away {who('awayTeamOdds')}" if who("awayTeamOdds") else ""]
        return ", ".join(b for b in bits if b)[:80]
    return ""


JUICE_PREGAME_ONLY = True   # 🧾 12/22 FULL AUDIT, part C (results/studies/audit_1222/C_market c6 - c6e): THE SPREAD JUICE OF A
#   GAME WE FIRST PRICE AFTER IT STARTED IS NOT A PRE-GAME PRICE. In the 2024-25 and 2025-26 game files (backfilled as
#   finished games) the "cheap" spread side covered 63.3% / 59.4% in college hoops, 64.7% / 64.1% in the NBA, 61.5% in the
#   NFL - against 47-53% in every other season and 46.9% on this season's true pre-game closes: no pre-game price does
#   that. A started game's block is read for its CLOSE only (the nested pointSpread close; the flat spreadOdds /
#   "current" row of a started game is whatever the book showed last) - no close named = the juice is UNKNOWN and is
#   stored flat (-110 / -110), never a post-start price; the Action Network backfill (attach_an) does the same for a
#   game that has started. The NUMBER of a started game takes the named close (then the open) before any current
#   row. Facts only - no pick, price or size reads a finished game's juice. False = as before.
JUICE_VOID_FROM, JUICE_VOID_TO = "2024-07-01", "2026-07-01"   # the two backfilled seasons whose stored juice is void


def juice_void(g):
    """🧾 Is this game's stored spread JUICE not a pre-game price: a game in the two backfilled seasons (JUICE_VOID_FROM
    .. JUICE_VOID_TO), or any game whose odds we never saw before it started (odds_time blank) from JUICE_VOID_FROM on?
    A study cuts nothing "by the juice" on these - spread_juice() reads them flat."""
    st_ = str(g.get("start") or "")
    if st_[:10] < JUICE_VOID_FROM:
        return False
    return st_[:10] < JUICE_VOID_TO or (g.get("status") == "final" and not g.get("odds_time"))


def spread_juice(g, side):
    """The spread price on `side` ("home" / "away") a study may trust: the stored one, or -110 flat where the stored
    juice is not a pre-game price (juice_void) or is missing."""
    if juice_void(g):
        return -110
    return parse_american(g.get(f"spread_{side}_odds")) or -110


def _odds(comp, started=False):
    """Moneylines (current + opening), home spread line and its prices from a competition's odds.
    ESPN has shipped two shapes: flat homeTeamOdds.moneyLine / spread, and nested
    moneyline|pointSpread.{home,away}.{open,close,current}. 🔀 A block that names its two teams the other way round
    from the game's own listing is read by TEAM (ODDS_BY_TEAM / _odds_turned). 🧾 started (12/22): the game is under way
    or over - its spread is read off the block's CLOSE only (JUICE_PREGAME_ONLY)."""
    out = {"ml_home": None, "ml_away": None, "ml_home_open": None, "ml_away_open": None,
           "spread_home": None, "spread_home_odds": None, "spread_away_odds": None}
    for o in comp.get("odds") or []:
        ho, ao = o.get("homeTeamOdds") or {}, o.get("awayTeamOdds") or {}
        ml, ps = o.get("moneyline") or {}, o.get("pointSpread") or {}

        def nested(block, side, key, keys=("close", "current", "open"), parse=parse_american):
            d = block.get(side) or {}
            for k in keys:
                v = parse((d.get(k) or {}).get(key))
                if v is not None:
                    return v
            return None
        h = parse_american(ho.get("moneyLine"))
        a = parse_american(ao.get("moneyLine"))
        if h is None or a is None:
            h, a = nested(ml, "home", "odds"), nested(ml, "away", "odds")
        if h is None or a is None:
            continue
        out["ml_home"], out["ml_away"] = h, a
        out["ml_home_open"] = parse_american((ho.get("open") or {}).get("moneyLine")) or nested(ml, "home", "odds", ("open",))
        out["ml_away_open"] = parse_american((ao.get("open") or {}).get("moneyLine")) or nested(ml, "away", "odds", ("open",))
        late = bool(started and JUICE_PREGAME_ONLY)          # 🧾 12/22: a started game - the close, never the current row
        line = nested(ps, "home", "line", ("close", "open") if late else ("close", "current", "open"), parse=_num)
        if line is None and late:
            line = nested(ps, "home", "line", parse=_num)    # (only a current row: the number is kept - the ATS files
            #                                                  need one - its juice is not)
        if line is None:
            line = _num(o.get("spread"))
        if line is not None and abs(line) < 60:
            out["spread_home"] = line
            if late:
                hj, aj = nested(ps, "home", "odds", ("close",)), nested(ps, "away", "odds", ("close",))
                if hj is None or aj is None:                 # (the flat spreadOdds row of a started game names no
                    hj = aj = -110                           #  close: unknown = flat, never a post-start price)
                out["spread_home_odds"], out["spread_away_odds"] = hj, aj
            else:
                out["spread_home_odds"] = parse_american(ho.get("spreadOdds")) or nested(ps, "home", "odds") or -110
                out["spread_away_odds"] = parse_american(ao.get("spreadOdds")) or nested(ps, "away", "odds") or -110
        if _odds_turned(comp, o):                            # 🔀 the block's home is the game's away team: by TEAM
            out["ml_home"], out["ml_away"] = out["ml_away"], out["ml_home"]
            out["ml_home_open"], out["ml_away_open"] = out["ml_away_open"], out["ml_home_open"]
            if out["spread_home"] is not None:
                out["spread_home"] = -out["spread_home"]
                out["spread_home_odds"], out["spread_away_odds"] = out["spread_away_odds"], out["spread_home_odds"]
            ids = {c.get("homeAway"): str((c.get("team") or {}).get("id") or "") for c in comp.get("competitors") or []}
            ODDS_TURNED.append((ids.get("home"), ids.get("away")))
        return out
    return out


US = ("USA", "United States", "US", "U.S.A.")


def _international(league, country, neutral):
    """A game played outside the US (London, Germany, Mexico City, Paris...). Canadian teams' normal home games
    don't count; a neutral-site game in Canada does."""
    if not country or country in US:
        return False
    if country == "Canada" and league in ("nba", "nhl", "mlb", "ncaab") and not neutral:
        return False
    return True


TIE_SRC_FROM = "2026-12-08"   # 🏒 12/8 daily studies - THE ROOT OF THE 12/7 "PUSH" (the owner: "one of our hockey games
#   pushed, which is impossible ... never happen again"). The live watcher's 02:59 UTC read of ESPN's scoreboard had the
#   Blue Jackets @ Lightning game COMPLETED with the score still 2-2 while the same payload's period-by-period line
#   already carried the shootout (Lightning "0,0,2,0,0", Blue Jackets "1,1,0,0,1" = 3-2): ESPN closes a shootout game
#   a beat before it adds the winner's goal to the score, and this parser wrote "final, 2-2" into the game file. From
#   a game starting on / after this date, in a league that can't end tied (NO_TIE, never a preseason game), a
#   completed game whose score is tied is read off the feed's OWN line scores when they name a winner (in 14,677 of
#   14,686 stored hockey finals the line scores add up to the final score; 1,055 of 1,057 shootouts) - and when they
#   don't, it is NOT final yet: status "live", no score, the next read settles it. No tied final is ever written.
#   The graders' own wait (sports.TIE_WAIT_FROM, 12/7) stays as the second lock. None = off.
TIED_FINALS = []              # this run: (game id, "line scores" / "not final yet", words) - said in the run log


def untie(league, stype, start, hs, as_, lh, la):
    """(status, home score, away score, how) for a game the feed calls completed. how is None when nothing was done."""
    try:
        if (TIE_SRC_FROM is None or league not in NO_TIE or str(stype) == "1" or str(start)[:10] < TIE_SRC_FROM
                or hs == "" or as_ == "" or int(hs) != int(as_)):
            return "final", hs, as_, None
        a, b = [int(x) for x in str(lh).split(",") if x != ""], [int(x) for x in str(la).split(",") if x != ""]
        if a and len(a) == len(b) and sum(a) != sum(b) and min(sum(a), sum(b)) >= int(hs):
            return "final", sum(a), sum(b), "line scores"
        return "live", "", "", "not final yet"
    except (TypeError, ValueError):
        return "final", hs, as_, None


def parse_scoreboard(league, payload):
    """ESPN scoreboard JSON -> list of game dicts (FIELDS)."""
    out = []
    for ev in payload.get("events") or []:
        comps = ev.get("competitions") or []
        if not comps:
            continue
        comp = comps[0]
        teams = {c.get("homeAway"): c for c in comp.get("competitors") or []}
        if "home" not in teams or "away" not in teams:
            continue
        st = ((comp.get("status") or ev.get("status") or {}).get("type") or {})
        state, name = st.get("state", ""), st.get("name", "")
        if name in ("STATUS_POSTPONED", "STATUS_CANCELED", "STATUS_SUSPENDED", "STATUS_FORFEIT"):
            status = "void"
        elif st.get("completed") or state == "post":
            status = "final"
        elif state == "in":
            status = "live"
        else:
            status = "pre"

        def team(side):
            t = teams[side].get("team") or {}
            return (str(t.get("id") or t.get("abbreviation") or t.get("displayName")),
                    t.get("shortDisplayName") or t.get("displayName") or t.get("abbreviation") or "?")

        def score(side):
            s = teams[side].get("score")
            if isinstance(s, dict):
                s = s.get("value", s.get("displayValue"))
            try:
                return int(float(s))
            except (TypeError, ValueError):
                return ""
        def lines(side):                                 # period-by-period points (the comeback study)
            out = []
            for x in teams[side].get("linescores") or []:
                v = x.get("value", x.get("displayValue")) if isinstance(x, dict) else x
                try:
                    out.append(str(int(float(v))))
                except (TypeError, ValueError):
                    return ""
            return ",".join(out)
        (hid, hname), (aid, aname) = team("home"), team("away")
        stype_ = str((ev.get("season") or {}).get("type") or "?")
        hs_, as__, lh_, la_ = score("home"), score("away"), lines("home"), lines("away")
        if status == "final":                            # 🏒 12/8: a tied "final" where no game ends tied - fixed at the feed
            status, hs_, as__, how = untie(league, stype_, ev.get("date") or comp.get("date", ""), hs_, as__, lh_, la_)
            if how:
                TIED_FINALS.append((f"{league}:{ev.get('id')}", how, f"{aname} {as__} @ {hname} {hs_}"))
        od = _odds(comp, started=status != "pre")           # 🧾 12/22: a started game's spread = its close, never a live row
        venue = comp.get("venue") or {}
        addr = venue.get("address") or {}
        country = addr.get("country") or ""

        def probable(side):
            for pr in teams[side].get("probables") or []:
                a = pr.get("athlete") or {}
                if a.get("displayName") or a.get("fullName"):
                    return a.get("displayName") or a.get("fullName")
            return ""
        out.append({
            "id": f"{league}:{ev.get('id')}", "league": league, "start": ev.get("date") or comp.get("date", ""),
            "status": status, "home": hid, "away": aid, "home_name": hname, "away_name": aname,
            "home_score": hs_ if status == "final" else "", "away_score": as__ if status == "final" else "",
            "odds_time": "", "neutral": 1 if comp.get("neutralSite") else 0, "inj_home": "", "inj_away": "",
            "country": country, "intl": 1 if _international(league, country, comp.get("neutralSite")) else 0,
            "city": addr.get("city") or "", "state": addr.get("state") or "",
            "indoor": 1 if venue.get("indoor") or league in ("nba", "nhl", "ncaab") else 0,
            "sp_home": probable("home"), "sp_away": probable("away"),
            "stype": stype_,                             # 1 preseason, 2 regular, 3 playoffs
            "ls_home": lh_ if status == "final" else "", "ls_away": la_ if status == "final" else "",
            "tbd": "1" if comp.get("timeValid") is False or ev.get("timeValid") is False else "",
            "odds_says": _odds_says(comp),               # (🔀 11/30: for the re-listing log line only - not a stored field)
            **{k: ("" if v is None else v) for k, v in od.items()},
        })
    return out


# 10/1 data audit: ESPN's all-of-FBS feed (groups=80) gives only ~25 games a Saturday now - college football 2024-25
# had ~500 finished games a season instead of ~930. Conference by conference gets them all (each conference's games,
# non-conference ones too; the same game from two conferences is one game): ACC, Big 12, Big Ten, SEC, Pac-12, C-USA,
# MAC, Mountain West, Sun Belt, American, FBS independents - plus the FBS feed itself.
SPLIT = {"ncaaf": ("&groups=80", "&groups=81") + tuple(f"&groups={c}" for c in (1, 4, 5, 8, 9, 12, 15, 17, 37, 151, 18))}
# (10/1, the owner: "we don't want any gaps" - groups=81 is FCS, the smaller schools the big ones play: Samford,
# McNeese, Texas Southern had only their games against FBS teams, so their records were half a picture)
# 10/1 audit: groups=81 is capped at 25 games like 80 was - FCS conference by conference too (Big Sky, MVFC, Ivy, MEAC,
# NEC, OVC, Patriot, Pioneer, Southern, Southland, SWAC, CAA, Big South, UAC, FCS independents). OPTIONAL: a failed or
# wrong id never fails the day - the FBS calls above stay required (tools/ncaaf_backfill.py logs what each returns).
SPLIT_OPTIONAL = {"ncaaf": tuple(f"&groups={c}" for c in (20, 21, 22, 24, 25, 26, 27, 28, 29, 30, 31, 48, 40, 176, 32))}


def fetch_day(league, day, retries=2):
    if league in SPLIT:
        out = {}
        for extra in SPLIT[league]:
            rows = _fetch_one(league, day, extra, retries)
            if rows is None:
                return None                              # one conference missing = the day failed (it's retried)
            for r in rows:
                out[r["id"]] = r
        for extra in SPLIT_OPTIONAL.get(league, ()):
            for r in _fetch_one(league, day, extra, 1, quiet=True) or []:   # (never fails the day, never holds it)
                out.setdefault(r["id"], r)
        return list(out.values())
    return _fetch_one(league, day, LEAGUES[league][1], retries)


def _fetch_one(league, day, extra, retries=2, quiet=False):
    path = LEAGUES[league][0]
    url = ESPN.format(path=path, day=day.strftime("%Y%m%d"), extra=extra)
    for i in range(retries):
        try:
            with urllib.request.urlopen(url, timeout=12) as r:     # plain request: ESPN 403s custom user agents
                return parse_scoreboard(league, json.load(r))
        except Exception as e:                       # noqa: BLE001 - network: retry, then give up on this day
            if i == retries - 1:
                if quiet:
                    return None
                ERRORS.append(f"{league} {day:%Y-%m-%d}: {str(e)[:120]}")
                if len(ERRORS) <= 5:
                    print(f"   {ERRORS[-1]}", flush=True)
                return None
            time.sleep(1.5 * (i + 1))


# ---------------------------------------------------------------- storage
def _month_file(league, start):
    return os.path.join(DATA, "games", league, f"{start[:7]}.csv")


VENUE_FIX = {   # 🏔️ 11/19 DAILY S2: three cities the geocoder put on a mountain - (lat, lon, elevation m, time zone).
    # "Maui" landed on Haleakala's slope (1,619 m - the Maui Invitational is played at sea level in Lahaina: 70 college
    # hoops games read as thin air, the week of Thanksgiving every year), "Vancouver" in the middle of Vancouver Island
    # (1,128 m - EVERY Canucks home game since 2016, 445 of them, was a thin-air game to the ratings) and "Santo
    # Domingo" in the Dominican hills (1,459 m). Fixed where the games are read (load_games), where the venue file is
    # written (sports_weather.sync heals venues.json and the game rows) and where it is read (sports_context.venues).
    "Maui|HI|": (20.9, -156.68, 10.0, "Pacific/Honolulu"),
    "Maui|HI|USA": (20.9, -156.68, 10.0, "Pacific/Honolulu"),
    "Vancouver|BC|": (49.2778, -123.1089, 5.0, "America/Vancouver"),
    "Vancouver|BC|Canada": (49.2778, -123.1089, 5.0, "America/Vancouver"),
    "Santo Domingo||": (18.4861, -69.9312, 14.0, "America/Santo_Domingo"),
    "Santo Domingo||Dominican Republic": (18.4861, -69.9312, 14.0, "America/Santo_Domingo"),
    # 🕐 12/2 board check: the geocoder put six more cities in the wrong place - and the wrong TIME ZONE. "Morehead|KY"
    # landed in western Kentucky (Central time; Morehead St plays on Eastern) and the 12/3 Morehead St card said
    # Bellarmine - from Louisville, Eastern - was "playing off their home time zone"; "Fairfield|CT" landed in California
    # (every Fairfield home game read as a Pacific team's); "Montreal|PQ" in Wisconsin, "Moncton|NB" in Washington state,
    # "London|UK" / "London||" in Ohio, "St. Augustine|FL" in Ontario. The time zone fixes the games' 'tzo' too.
    "Morehead|KY|": (38.1840, -83.4327, 226.0, "America/New_York"),
    "Morehead|KY|USA": (38.1840, -83.4327, 226.0, "America/New_York"),
    "Fairfield|CT|": (41.1412, -73.2637, 10.0, "America/New_York"),
    "Fairfield|CT|USA": (41.1412, -73.2637, 10.0, "America/New_York"),
    "Montreal|PQ|": (45.5088, -73.5878, 216.0, "America/Toronto"),
    "Moncton|NB|": (46.0945, -64.7965, 30.0, "America/Moncton"),
    "London|UK|": (51.5085, -0.1257, 25.0, "Europe/London"),
    "London||": (51.5085, -0.1257, 25.0, "Europe/London"),
    "St. Augustine|FL|": (29.8947, -81.3145, 5.0, "America/New_York"),
    "St. Augustine|FL|USA": (29.8947, -81.3145, 5.0, "America/New_York"),
    # 🗺️ 12/2 daily studies (results/studies/daily_1202/venue_scan.py - every key against its own state): 27 more. The
    # geocoder asked for 10 answers and, when none was in the named state, took the biggest town of that name anywhere:
    # "Riverdale|NY" (Manhattan - 138 home games) is a street in Glendale, California on PACIFIC time; "Clinton|SC"
    # (Presbyterian, 153) sat in Maryland and "Hamilton|NY" (Colgate, 162) in Ohio - the right clock, the trip 500 miles
    # wrong; and a country in the state slot read as an American town - "Nassau|Bahamas" (197 games, the Atlantis
    # tournament) a beach in Delaware, "Saint Thomas|Virgin Islands" (97) in North Dakota, "George Town|Cayman Islands"
    # (78) in South Carolina, "Rome|Italy" in Georgia, "Paris||" in Texas, "Shanghai" in Alabama, "Tokyo" in Texas.
    # The root is fixed too (sports_weather.pick: a named state none of the answers is in = unknown, never a guess).
    "Riverdale|NY|": (40.8898, -73.902, 40.0, "America/New_York"),
    "Riverdale|NY|USA": (40.8898, -73.902, 40.0, "America/New_York"),
    "Clinton|SC|": (34.4726, -81.8807, 207.0, "America/New_York"),
    "Clinton|SC|USA": (34.4726, -81.8807, 207.0, "America/New_York"),
    "Hamilton|NY|": (42.827, -75.5446, 344.0, "America/New_York"),
    "Hamilton|NY|USA": (42.827, -75.5446, 344.0, "America/New_York"),
    "Rosemont|PA|": (40.0273, -75.3277, 110.0, "America/New_York"),
    "Rosemont|PA|USA": (40.0273, -75.3277, 110.0, "America/New_York"),
    "Madison|AL|": (34.6993, -86.7483, 210.0, "America/Chicago"),
    "Madison|AL|USA": (34.6993, -86.7483, 210.0, "America/Chicago"),
    "Nassau|Bahamas|": (25.0582, -77.3431, 5.0, "America/Nassau"),
    "Freeport|Bahamas|": (26.5333, -78.7, 5.0, "America/Nassau"),
    "Bimini|Bahamas|": (25.7286, -79.297, 3.0, "America/Nassau"),
    "George Town|Cayman Islands|": (19.2866, -81.3744, 5.0, "America/Cayman"),
    "Montego Bay|Jamaica|": (18.4762, -77.8939, 5.0, "America/Jamaica"),
    "Saint Thomas|Virgin Islands|": (18.3419, -64.9307, 10.0, "America/St_Thomas"),
    "San Juan|Puerto Rico|": (18.4663, -66.1057, 8.0, "America/Puerto_Rico"),
    "San Juan||": (18.4663, -66.1057, 8.0, "America/Puerto_Rico"),
    "Dublin|Ireland|": (53.3331, -6.2489, 17.0, "Europe/Dublin"),
    "Rome|Italy|": (41.8919, 12.5113, 20.0, "Europe/Rome"),
    "Ramstein|Germany|": (49.4461, 7.5544, 240.0, "Europe/Berlin"),
    "Paris||": (48.8534, 2.3488, 42.0, "Europe/Paris"),
    "Saint-Denis||France": (48.9357, 2.358, 33.0, "Europe/Paris"),
    "Madrid||": (40.4165, -3.7026, 665.0, "Europe/Madrid"),
    "Berlin||": (52.5244, 13.4105, 74.0, "Europe/Berlin"),
    "Shanghai|China|": (31.2222, 121.4581, 12.0, "Asia/Shanghai"),
    "Shanghai||": (31.2222, 121.4581, 12.0, "Asia/Shanghai"),
    "Tokyo|Japan|": (35.6895, 139.6917, 40.0, "Asia/Tokyo"),
    "Nuevo Leon|Mexico|": (25.6751, -100.3185, 540.0, "America/Monterrey"),
    "Melbourne|VIC|": (-37.814, 144.9633, 25.0, "Australia/Melbourne"),
    "Belleville|ON|Canada": (44.1628, -77.3832, 80.0, "America/Toronto"),
    "Sudbury|ON|Canada": (46.49, -80.99, 350.0, "America/Toronto"),
    "Sydney|NS|Canada": (46.1368, -60.1942, 10.0, "America/Halifax"),
    "Trois Rivieres|QC|Canada": (46.3433, -72.5421, 20.0, "America/Toronto"),
}
_FIX_CITIES = {k.split("|")[0] for k in VENUE_FIX}


def venue_key(g):
    return f'{g.get("city", "")}|{g.get("state", "")}|{g.get("country", "")}'


def venue_fix(g):
    """The corrected (lat, lon, elevation, time zone) for a game in one of VENUE_FIX's cities, else None."""
    return VENUE_FIX.get(venue_key(g)) if g.get("city") in _FIX_CITIES else None


def fix_tzo(fx, start):
    """🕐 12/2: a VENUE_FIX city's UTC offset on game day (its real time zone), or None."""
    try:
        from zoneinfo import ZoneInfo
        at = datetime.strptime(str(start)[:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
        return round(at.astimezone(ZoneInfo(fx[3])).utcoffset().total_seconds() / 3600, 1)
    except Exception:                                        # noqa: BLE001
        return None


TWIN_FROM = "2026-12-30"   # 👯 12/30 board check: ESPN listed Akron @ UMass (12/30, 23:00Z) TWICE - the game we had held
#   since the schedule came out (ncaab:401911067, priced) and a second id for the same two teams, the same building,
#   the same minute (ncaab:401955576, no price), first seen 12/28. The slate check called the copy "a small-school
#   game the books skip"; had both rows gone final, both teams' records, streaks, last games and every box-score
#   average would have counted the night twice ("never false information"). From the games of this UTC day a game
#   listed twice - the same league, home team, road team and start minute - is read as ONE: the final row over the
#   one that isn't, then the row with a price, then the one with a time on its price, then the older id. The copy is
#   dropped on load (TWINS says which, and the slate check says so once); the hourly file keeps both rows. A doubleheader
#   has two start times and is never touched; two rows with the teams the other way round are two games (the NHL's
#   split-squad nights). None = every row as before.
TWINS = {}                 # the last load: {dropped game id: the id it is read as}


def _twin_rank(g):
    return (g.get("status") != "final", g.get("ml_home") in ("", None) and g.get("spread_home") in ("", None),
            not g.get("odds_time"), str(g.get("id")))


def drop_twins(games):
    """👯 Take the second listing of the same game out of `games` in place (see TWIN_FROM) -> {dropped id: kept id}."""
    out = {}
    if not TWIN_FROM:
        return out
    by = {}
    for g in games.values():
        st = g.get("start") or ""
        if st[:10] < TWIN_FROM or not (_real_team(g.get("home")) and _real_team(g.get("away"))):
            continue
        by.setdefault((g.get("league"), str(g.get("home")), str(g.get("away")), st[:16]), []).append(g)
    for rows in by.values():
        if len(rows) > 1:
            rows.sort(key=_twin_rank)
            for g in rows[1:]:
                out[g["id"]] = rows[0]["id"]
                games.pop(g["id"], None)
    return out


def load_games(league=None):
    """{game id: game} for one league (or all)."""
    games = {}
    pattern = os.path.join(DATA, "games", league or "*", "*.csv")
    for p in sorted(glob.glob(pattern)):
        with open(p) as f:
            for row in csv.DictReader(f):
                if row.get("city") in _FIX_CITIES:                     # (🏔️ 11/19 / 🕐 12/2: VENUE_FIX)
                    fx = VENUE_FIX.get(venue_key(row))
                    if fx:
                        if row.get("elev", "") != "":
                            row["elev"] = str(round(fx[2]))
                        if row.get("tzo", "") != "":                   # (🕐 12/2: the venue's real clock)
                            z = fix_tzo(fx, row.get("start"))
                            if z is not None:
                                row["tzo"] = str(z)
                games[row["id"]] = row
    tw = drop_twins(games)                                             # (👯 12/30: a game ESPN lists twice is one game)
    if league is None:
        TWINS.clear()
    else:
        for k in [k for k in TWINS if k.startswith(league + ":")]:
            TWINS.pop(k)
    TWINS.update(tw)
    return games


def save_games(games):
    """Write every month file that holds these games (other months untouched)."""
    by_file = {}
    for g in games.values():
        if g.get("start"):
            by_file.setdefault(_month_file(g["league"], g["start"]), []).append(g)
    for p, rows in by_file.items():
        os.makedirs(os.path.dirname(p), exist_ok=True)
        rows.sort(key=lambda r: (r["start"], r["id"]))
        tmp = p + ".tmp"
        with open(tmp, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
        os.replace(tmp, p)


def _real_team(tid):
    """A real team id (ESPN's placeholders for a not-yet-known team are -1 / -2 / 0 / empty)."""
    try:
        return int(str(tid)) > 0
    except ValueError:
        return bool(str(tid or "").strip())


def merge(old, new, now_iso):
    """Update a stored game with a fresh read. Pre-game odds are kept once the game starts (ESPN often
    drops them), so the last odds seen before the start serve as the closing line. The first odds
    ever seen stand in for the opening line when ESPN doesn't give one (for line movement)."""
    g = dict(old or new)
    relisted = bool(old is not None and _real_team(new.get("home")) and _real_team(new.get("away"))
                    and str(new.get("home")) != str(new.get("away"))
                    and str(new.get("home")) == str(old.get("away")) and str(new.get("away")) == str(old.get("home")))
    if old is not None:
        for k in ("start", "status", "home_name", "away_name", "home_score", "away_score", "neutral", "sp_home", "sp_away",
                  "stype", "country", "intl", "city", "state", "indoor"):
            g[k] = new[k]
        g["tbd"] = new.get("tbd", "")                        # (a time that's been set clears it)
        for k in ("ls_home", "ls_away"):
            if new.get(k):
                g[k] = new[k]
        for k in ("home", "away"):                           # a playoff game gets posted with "TBD" teams (id -1 / -2):
            if _real_team(new.get(k)) and str(new.get(k)) != str(g.get(k)):
                g[k] = new[k]                                # once ESPN fills them in, take the real team (9/29: the
                #                                              Astros stayed "-1", the engine knew 0 games for them and
                #                                              skipped White Sox +102 @ Astros entirely)
    has = new["ml_home"] != "" and new["ml_away"] != ""
    if has and (new["status"] == "pre" or old is None or old.get("ml_home", "") == ""):
        for k in ODDS:
            if new.get(k, "") != "" or k == "spread_home":
                g[k] = new.get(k, "")
        if new["status"] == "pre":
            g["odds_time"] = now_iso
    if relisted:                                             # 🔀 11/30: ESPN turned the two teams round
        how = relist_prices(old, g)
        if how == "turned":                                  # the prices went with their teams: so does the first price
            g["ml_home_open"], g["ml_away_open"] = old.get("ml_away_open", ""), old.get("ml_home_open", "")   # we ever saw
        words = (f"{new.get('away_name')} @ {new.get('home_name')} ({g.get('id')}) - was {old.get('away_name')} "
                 f"{old.get('ml_away') or '-'} @ {old.get('home_name')} {old.get('ml_home') or '-'}, now {g.get('away_name')} "
                 f"{g.get('ml_away') or '-'} @ {g.get('home_name')} {g.get('ml_home') or '-'}")
        if new.get("odds_says"):                             # (the block's own word on who the favorite is)
            words += f" | ESPN's odds block says: {new['odds_says']}"
        RELISTED.append((g.get("id"), how, words))
        print("🔀 RE-LISTED by ESPN, " + {"turned": "the prices went with their teams: ", "no price": "no price to compare: ",
                                           "stayed": "THE PRICES STAYED IN THEIR SLOTS - one listing has them on the wrong teams, "
                                                     "check the second source: "}[how] + words)
    for side in ("home", "away"):
        if g.get(f"ml_{side}_open", "") == "":
            g[f"ml_{side}_open"] = new.get(f"ml_{side}_open", "") or g.get(f"ml_{side}", "")
    return g


RELIST_GAP = 0.04         # two prices under 4 points of win chance apart can't say which slot is which (a pick'em)


def relist_prices(old, g):
    """🔀 After ESPN turned a game's two teams round: did the two moneylines go with their teams ("turned" - the home
    slot holds what the away slot held) or stay in their slots ("stayed" - the favorite's price now sits on the other
    TEAM: one of the two listings had the prices on the wrong teams)? "no price" when either read holds none or the two
    prices are too close to tell (RELIST_GAP)."""
    am = [parse_american(x) for x in (old.get("ml_home"), old.get("ml_away"), g.get("ml_home"), g.get("ml_away"))]
    if None in am:
        return "no price"
    oh, oa, nh, na = (implied(x) for x in am)
    if abs(oh - oa) < RELIST_GAP:
        return "no price"
    return "turned" if abs(nh - oa) + abs(na - oh) < abs(nh - oh) + abs(na - oa) else "stayed"


UNLISTED_H = 8            # a scheduled game this long past its start that ESPN no longer lists on any day we re-read


def drop_unlisted(games, seen, lo, now):
    """(10/3 sweep) A 'pre' game whose start is UNLISTED_H+ hours gone that ESPN dropped from the schedule - a playoff
    'if necessary' game the sweep made moot, a game moved under a new id - is marked void, never left 'pre' forever:
    three Wild Card Game 3s that were never played read as "3 recent games have no final score yet" and held the 10/3
    board. seen: {league: ids ESPN returned}; lo: {league: first day fully re-read} (a league with a failed day is left
    alone - we can't tell). ESPN's day pages run on Eastern time, so a game is judged only from the day after `lo`."""
    cutoff = (now - timedelta(hours=UNLISTED_H)).strftime("%Y-%m-%dT%H:%MZ")
    n = 0
    for g in games.values():
        lg = g.get("league")
        if lg not in lo or g.get("status") != "pre" or not g.get("start") or g["start"] >= cutoff:
            continue
        if g["start"][:10] < (lo[lg] + timedelta(days=1)).isoformat() or g["id"] in seen.get(lg, set()):
            continue
        g["status"] = "void"
        n += 1
    return n


DEEP_DAYS = 3650          # how far back the engine studies: 10 full seasons in every sport
DEEP_CHUNK = 365          # history pulled per league per hourly run (a season at a time)
SEASONS_BACK = 10


AHEAD_DAYS = {"nfl": 8, "ncaaf": 8}   # football lines come out a week early (Sunday / Monday for the next weekend) -
                                       # the early value plays need them the day they open (the owner, 9/30)


def days_ahead(league, default=3):
    return AHEAD_DAYS.get(league, default)


def sync(state, backfill_days=550, ahead_days=3, max_days=600, workers=8, budget_s=540):
    """Refresh every league: re-read the last few days + next few, and backfill history on first run.
    Stops starting new calls after budget_s; unfinished days count as failed, so the next run resumes there.
    Returns (games dict, number of API calls, number of failures)."""
    today = datetime.now(timezone.utc).date()
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    games = load_games()
    jobs = []
    recent_lo = {}                                       # league -> first day of this run's full re-read
    for lg in LEAGUES:
        synced = state.setdefault("synced", {}).get(lg)
        if any(not g.get("stype") or g.get("intl", "") == "" or g.get("indoor", "") == ""
               for g in games.values() if g["league"] == lg) or lg not in state.setdefault("ls_walk", []):
            synced = None                                # stored before season types / venues were kept: re-read everything
            state.setdefault("from", {}).pop(lg, None)
        start = (datetime.strptime(synced, "%Y-%m-%d").date() - timedelta(days=3)) if synced \
            else today - timedelta(days=backfill_days)
        start = max(start, today - timedelta(days=max_days))
        recent_lo[lg] = start
        d = start
        while d <= today + timedelta(days=days_ahead(lg, ahead_days)):
            jobs.append((lg, d))
            d += timedelta(days=1)
    deep = {}                                            # older history: 120 days per league per run, back to DEEP_DAYS
    for lg in LEAGUES:
        frm = datetime.strptime(state.setdefault("from", {}).get(lg, (today - timedelta(days=backfill_days)).isoformat()),
                                "%Y-%m-%d").date()
        target = today - timedelta(days=DEEP_DAYS)
        if frm > target:
            lo = max(target, frm - timedelta(days=DEEP_CHUNK))
            deep[lg] = lo
            d = lo
            while d < frm:
                jobs.append((lg, d))
                d += timedelta(days=1)
    fails = {}
    deadline = time.time() + budget_s
    done = [0]

    def run(job):
        if time.time() > deadline:
            return job, None
        rows = fetch_day(*job)
        done[0] += 1
        if done[0] % 250 == 0:
            print(f"   synced {done[0]}/{len(jobs)} league-days", flush=True)
        return job, rows
    if jobs and fetch_day("nfl", today) is None and fetch_day("mlb", today) is None:
        print("   ESPN unreachable - keeping stored games", flush=True)
        return games, 2, 2
    del ODDS_TURNED[:], RELISTED[:]                      # 🔀 11/30: this run's re-listed games / odds blocks read by team
    del TIED_FINALS[:]
    with ThreadPoolExecutor(workers) as ex:
        results = list(ex.map(run, jobs))
    for gid_, how_, words_ in TIED_FINALS[:8]:            # 🏒 12/8: a completed game the feed still had tied
        print(f"🏒 TIED FINAL AT THE FEED: {gid_} - " + (f"read off the line scores: {words_}" if how_ == "line scores"
                                                        else "the score is not in yet - kept live, no final written"), flush=True)
    if ODDS_TURNED:
        print(f"🔀 ODDS BY TEAM: {len(ODDS_TURNED)} odds block(s) named their teams the other way round from the game's "
              f"listing - the prices were read by team (home / away ids: {', '.join(f'{h} / {a}' for h, a in ODDS_TURNED[:6])})", flush=True)
    seen = {}                                            # league -> every game id ESPN listed this run
    for (lg, d), rows in results:
        if rows is None:
            if not (lg in deep and d < deep[lg] + timedelta(days=DEEP_CHUNK + 1)):   # old-history misses don't reset the cursor
                fails[lg] = min(fails.get(lg, d), d)
            continue
        seen.setdefault(lg, set()).update(r["id"] for r in rows)
        for r in rows:
            games[r["id"]] = merge(games.get(r["id"]), r, now_iso)
    drop_unlisted(games, seen, {lg: lo for lg, lo in recent_lo.items() if lg not in fails}, datetime.now(timezone.utc))
    for lg, lo in deep.items():
        if not any(lo <= d < datetime.strptime(state["from"].get(lg, today.isoformat()), "%Y-%m-%d").date()
                   for (l2, d), r in results if l2 == lg and r is None):
            state["from"][lg] = lo.isoformat()
    for lg in LEAGUES:
        # next run starts from the first failed day, else from today
        upto = fails.get(lg, today + timedelta(days=1)) - timedelta(days=1)
        if upto >= today - timedelta(days=max_days):
            state["synced"][lg] = min(upto, today).strftime("%Y-%m-%d")
    for lg in LEAGUES:                                   # history re-walk started for the quarter-by-quarter scores
        if lg not in state["ls_walk"]:
            state["ls_walk"].append(lg)
    save_games(games)
    TWINS.update(drop_twins(games))                      # (👯 12/30: the file keeps both rows, the run reads one)
    return games, len(jobs), sum(1 for _, r in results if r is None)


# ---------------------------------------------------------------- injuries
# every status a player can be off the roster with - baseball too (9/29: ESPN had Aaron Judge as "10-Day-IL" and the
# reader dropped it, so every MLB injured-list player was invisible). Short stints count as missing; long ones are
# already priced into the team's results.
SHORT_TERM = ("out", "doubtful", "7-day", "10-day", "15-day", "paternity", "bereavement", "restricted",
              "not with team", "personal")
UNSURE = ("questionable", "game-time", "game time", "day-to-day", "day to day")   # not known yet: wait for news
LONG_OUT = ("reserve", "suspen", "season", "60-day")   # injured reserve / suspended / out for the season / 60-day IL
INJ_LEAGUES = ("nfl", "ncaaf", "nhl", "nba", "mlb", "ncaab")   # leagues where a missing report means we can't know who
#   plays (10/10 college hoops readiness check: ncaab was left out, so a day every hoops injury read failed - None - put
#   up a college hoops Lock WITH UNITS and two leans blind, while the NBA / NHL games waited on their reports)
KEY_POS = {"nfl": {"QB"}, "ncaaf": {"QB"}, "nhl": {"G"}, "nba": None, "mlb": "stars", "ncaab": set()}
# None = any player; "stars" = the team's best bats by name (mlb_stars: MLB's own season stats)


OFFICIAL_PATH = os.path.join(DATA, "injuries_official.json")
PRO = ("nfl", "nba", "nhl", "mlb")       # ESPN's pro feeds list every team that has anybody hurt: a team missing = healthy


def official(league, day=None):
    """{team id: [(player, position, status)]} from the official availability reports kept in injuries_official.json
    for today / tomorrow (Pacific) - what the ESPN feed doesn't carry (10/2: its college feed listed 3 teams)."""
    try:
        with open(OFFICIAL_PATH) as f:
            d = json.load(f)
    except (OSError, ValueError):
        return {}
    now = datetime.now(timezone.utc).astimezone(PT_)   # (10/3 audit: a fixed -7h is wrong from Nov 1 - Pacific is UTC-8)
    out = {}
    for k in sorted({(now + timedelta(days=i)).date().isoformat() for i in (-1, 0, 1)} if day is None else {day}):
        for tid, t in ((d.get(k) or {}).get(league) or {}).items():
            out[str(tid)] = [tuple(x) for x in t.get("players") or []]
    return out


def covered(inj, league, team_id, team_name=""):
    """Does the injury data really cover this team? A pro feed lists every team with anybody hurt (missing = nobody);
    a college team only counts when it's IN the data (ESPN or an official report) - never 'nobody hurt' by default."""
    if inj is None:
        return False
    if team_id in inj or (team_name and _team_rows(inj, team_id, team_name)):
        return True
    return league in PRO


WEB_INJ = {"ncaaf": "https://www.rotowire.com/cfootball/tables/injury-report.php?team=ALL&pos=ALL",
           "ncaab": "https://www.rotowire.com/cbasketball/tables/injury-report.php?team=ALL&pos=ALL"}
WEB_MIN_ROWS = 20                     # fewer rows than this = a broken read, never 'these teams are healthy'
WEB_ALIAS = {  # college hoops names on Covers' page (10/10) -> ours
             "university at albany": "ualbany", "arkansas pine bluff": "ar pine bluff", "bethune cookman": "bethune",
             "boston university": "boston u", "california baptist": "ca baptist", "central connecticut st": "c connecticut",
             "charleston southern": "charleston so", "cal state bakersfield": "bakersfield", "cal state fullerton": "fullerton",
             "cal state northridge": "csu northridge", "east tennessee st": "etsu", "florida gulf coast": "fgcu",
             "purdue fort wayne": "purdue fw", "grambling st": "grambling", "george washington": "g washington",
             "houston christian": "hou christian", "liu": "long island", "loyola maryland": "loyola md",
             "loyola marymount": "lmu", "maryland eastern shore": "md eastern", "mississippi valley st": "miss valley st",
             "north carolina aandt": "nc aandt", "north carolina central": "nc central", "new orleans": "lsu n orleans",
             "nicholls st": "nicholls", "northwestern st": "nwestern st", "prairie view aandm": "prairie view",
             "queens university": "queens", "southeastern louisiana": "se louisiana", "southeast missouri st": "se missouri",
             "seattle": "seattle u", "siu edwardsville": "siue", "southern university": "southern",
             "tennessee martin": "ut martin", "texas aandm corpus christi": "texas aandm cc",
             "ut rio grande valley": "ut rio grande", "uc santa barbara": "santa barbara",
             "unc charlotte": "charlotte", "miami fl": "miami", "miami oh": "miami oh", "southern california": "usc",
             "louisiana state": "lsu", "texas christian": "tcu", "brigham young": "byu", "central florida": "ucf",
             "nevada las vegas": "unlv", "southern methodist": "smu", "mississippi": "ole miss",
             "connecticut": "uconn", "massachusetts": "umass", "texas san antonio": "utsa", "texas el paso": "utep",
             "middle tennessee": "mtsu", "florida international": "fiu", "florida atlantic": "fau",
             "louisiana monroe": "ul monroe", "san jose state": "san jose st", "hawaii": "hawai'i",
             "appalachian st": "app st", "coastal carolina": "coastal", "georgia southern": "ga southern",
             "western kentucky": "western ky", "louisiana lafayette": "louisiana", "ul lafayette": "louisiana",
             "stephen f austin": "sf austin", "north carolina st": "nc state", "pittsburgh": "pitt",
             "jacksonville st": "jax st", "north dakota st": "n dakota st", "south dakota st": "s dakota st",
             "south carolina st": "sc state", "southern mississippi": "southern miss", "sam houston st": "sam houston"}
_DIR = {"eastern": "e", "western": "w", "northern": "n", "southern": "s", "central": "c"}   # 'Eastern Michigan' = ESPN's 'E Michigan'


def _close(w, keys):
    """The one ESPN name within difflib's 0.9 of a report's school name - never a DIFFERENT school whose name is the
    other plus a word (10/4 review: 'North Carolina State' read as North Carolina at 0.903, 'South Carolina State' as
    South Carolina - the Wolfpack's and the Bulldogs' hurt players would have landed on the Tar Heels and the
    Gamecocks). None = no match (the school stays unknown, never guessed)."""
    import difflib
    m = difflib.get_close_matches(w, keys, n=1, cutoff=0.9)
    if not m:
        return None
    a, b = w.split(), m[0].split()
    if a != b and (a[:len(b)] == b or b[:len(a)] == a):
        return None
    return m[0]


def _wn(x):
    import unicodedata
    x = unicodedata.normalize("NFKD", str(x or "")).encode("ascii", "ignore").decode()     # 'San José St'
    x = x.lower().replace("&", "and").replace("(", " ").replace(")", " ").replace("-", " ").replace(".", "")
    x = " ".join(x.replace("'", "").split())
    return x.replace(" state", " st") if x.endswith(" state") else x


def web_injuries(league, names, get=None):
    """(10/3, the owner: "I can get injury reports at any second from Google, and the engine needs to be able to do the
    same") Rotowire's college injury report - every school it lists, every player Out / Doubtful / Questionable, read
    straight from its data feed each run. -> {ESPN team id: [(player, pos, status)]} for the schools it names (a
    school it lists = covered with those players). `names`: {ESPN team id: team name}. {} on a broken / thin read."""
    url = WEB_INJ.get(league)
    if not url:
        return {}
    import sports_http as sh
    src = f"rotowire_{league}"
    try:                                                     # (11/2: a plain request - the Linux Chrome User-Agent it
        rows = get(url) if get else json.load(urllib.request.urlopen(          # sent is gone; if Rotowire refuses an
            urllib.request.Request(url, headers=sh.JSON_HDR), timeout=20))      # honest read, Covers / ESPN / the
    except Exception as e:                                   # noqa: BLE001 - official reports carry it, and a school
        print(f"   {league} web injuries: {str(e)[:100]}")   # none of them lists stays UNKNOWN - no pick)
        sh.note(src, False, err=sh.err_text(e), how="plain request - the other college injury sources carry it")
        return {}
    if not isinstance(rows, list) or len(rows) < WEB_MIN_ROWS:
        print(f"   {league} web injuries: only {len(rows) if isinstance(rows, list) else 0} rows - not used")
        sh.note(src, False, n=len(rows) if isinstance(rows, list) else 0,
                how=f"plain request - under {WEB_MIN_ROWS} rows, not used (the other college injury sources carry it)")
        return {}
    sh.note(src, True, n=len(rows), how="plain request")
    by = {}
    for tid, nm in names.items():
        by.setdefault(_wn(nm), tid)
    keys = list(by)
    out, miss = {}, set()
    for r in rows:
        school = _wn(r.get("RotoSchoolName") or r.get("team"))
        school = WEB_ALIAS.get(school, school)
        tid = by.get(school) or by.get(_wn(school))
        if tid is None:
            m = _close(school, keys)
            tid = by[m] if m else None
        if tid is None:
            miss.add(school)
            continue
        status = str(r.get("IR") or r.get("status") or "").strip()
        if status:
            out.setdefault(str(tid), []).append((r.get("player") or "", r.get("position") or "", status))
    print(f"   {league} web injuries: {len(rows)} players, {len(out)} schools matched, {len(miss)} unmatched"
          + (f" ({', '.join(sorted(miss)[:6])})" if miss else ""))
    return out


WEB_PAGE = {"ncaaf": "https://www.covers.com/sport/football/ncaaf/injuries",
            "ncaab": "https://www.covers.com/sport/basketball/ncaab/injuries"}   # (10/10, the owner: "all the injury
#                                       reports any way possible" - 364 of 365 D1 schools on one page, checked 10/10)   # every school on one page, the
#                                       ones with nobody hurt included ("No injuries to report.") - Rotowire's college
#                                       football feed only carries a handful of rows (7 on 10/3), so football reads this
WEB_MIN_TEAMS = 20                     # fewer schools than this = a broken read, never 'these teams are healthy'
DTD_SPACED = True      # 🔁 12/30: the pro page writes "Day To Day" with SPACES (the 12/29 log, the first day it named
#                        the words it could not read: 'Day To Day' x34 on the NBA page, x14 on the hockey page - "THE
#                        PAGE COUNTS 97 MEN, 63 READ"). The same word as the feed's "Day-To-Day" - read, and said that
#                        way. 'Injured' (the NFL page, x69) names no status and stays unread. False = the 12/29 reader.
_STATUS = re.compile(r"^(Out|Doubtful|Questionable|Probable|Day-To-Day|Day To Day|Suspended|Injured Reserve|IR|Game Time Decision|PUP|NFI)"
                     r"\b[^-]*?(?: - |$)", re.I)   # (12/28: the pro pages' own words - IR, a game-time decision)
_STATUS_1229 = re.compile(r"^(Out|Doubtful|Questionable|Probable|Day-To-Day|Suspended|Injured Reserve|IR|Game Time Decision|PUP|NFI)"
                          r"\b[^-]*?(?: - |$)", re.I)
_PAGE_NICK = {}        # team name on the page -> the line after it (a pro page: city, then nickname), last parse


def _status_word(st):
    """The page's status in the report's own words: 'IR' / 'IR-LT' / 'PUP' / 'NFI' = Injured Reserve (a long list)."""
    t = str(st or "").strip()
    if DTD_SPACED and re.match(r"^Day To Day\b", t, re.I):
        return "Day-To-Day" + t[10:]
    return "Injured Reserve" if re.match(r"^(IR|PUP|NFI)\b", t, re.I) else t


def _page_lines(url):
    import importlib.util
    import sports_http as sh
    spec = importlib.util.spec_from_file_location("fp", os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools", "fetch_pages.py"))
    fp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fp)
    with urllib.request.urlopen(urllib.request.Request(url, headers=sh.HDR), timeout=25) as r:   # (11/2: plain request)
        return fp.text_of(r.read().decode("utf-8", "replace"))


def parse_team_page(lines, pro=False):
    """Covers' injury page (as text lines) -> {school: [(player, pos, status)]}: a school's block starts at its
    'Status' header (the school name is the line after the '">' marker a few lines up), then player / position / 'Out -
    Undisclosed' rows; 'No injuries to report.' = listed, nobody hurt. A block with no school name is skipped - never
    guessed."""
    out, cur = {}, None
    _PAGE_DATE.clear()
    _PAGE_NICK.clear()
    _PAGE_COUNT.clear()
    _PAGE_UNREAD.clear()
    for i, x in enumerate(lines):
        if x == "Status":
            mk = [j for j in range(max(0, i - 8), i) if lines[j].endswith('">')]    # code | `"> | School | Mascot | (1) |
            nm = lines[mk[-1] + 1] if mk else ""                                     # Player | POS | Status
            cur = nm if nm and nm not in ("Player", "POS", "Status") and re.search(r"[A-Za-z]", nm) else None
            if cur and pro and mk and mk[-1] + 2 < i:        # (12/28: a pro page says the city, then the nickname -
                nx = lines[mk[-1] + 2]                       #  two teams share 'Los Angeles' / 'New York': the block
                if nx not in ("Player", "POS", "Status") and re.search(r"[A-Za-z]", nx) and not nx.startswith("("):
                    _PAGE_NICK[cur + " " + nx] = nx          #  is keyed by both, never by the city alone)
                    cur = cur + " " + nx
            #     (the line after the marker IS the school - the code sits before it; 10/4: all-caps schools like
            #      LSU / USC / BYU were skipped)
            if cur:
                out.setdefault(cur, [])
                cnt = [re.fullmatch(r"\((\d+)\)", lines[j]) for j in range(mk[-1] + 1, i)]   # (12/29: the block's own
                cnt = [int(m.group(1)) for m in cnt if m]                                    #  head count, "(3)")
                if cnt:
                    _PAGE_COUNT[cur] = _PAGE_COUNT.get(cur, 0) + cnt[-1]
            continue
        if cur and i >= 2 and (_STATUS if DTD_SPACED else _STATUS_1229).match(x) and re.fullmatch(r"[A-Z]{1,4}(?:[/-][A-Z]{1,3})?", lines[i - 1]) \
                and re.match(r"^[A-Z][\w'.\-]*\.? [A-Z]", lines[i - 2]):   # (10/4: 'Jean-Luc', 'José' are players too -
            #                                                                 a dropped row read as 'nobody hurt')
            out[cur].append((lines[i - 2], lines[i - 1], _status_word(x.split(" - ")[0].strip())))
            d = re.match(r"^\(\s*(?:[A-Z][a-z]{2}, )?([A-Z][a-z]{2}) (\d{1,2})\)", " ".join(lines[i + 1:i + 3]))
            if d:                                            # the note's date: "(" | "Sat, Oct 17)" (10/31 - stale_rows)
                _PAGE_DATE[(cur, lines[i - 2])] = (d.group(1), int(d.group(2)))
        elif cur and i >= 2 and x not in ("Player", "POS", "Status") and re.fullmatch(r"[A-Z]{1,4}(?:[/-][A-Z]{1,3})?", lines[i - 1]) \
                and re.match(r"^[A-Z][\w'.\-]*\.? [A-Z]", lines[i - 2]) and (not UNREAD_WORDS_ONLY or re.search(r"[A-Za-z]", x)):   # (12/29: a player row whose status word the
            w = " ".join(str(x).split(" - ")[0].split()[:3])[:30]          #  reader does not know - counted, never guessed)
            _PAGE_UNREAD[w] = _PAGE_UNREAD.get(w, 0) + 1
    return out


_PAGE_DATE = {}        # (school, player) -> (month, day) of the page's note, from the last parse_team_page
_PAGE_COUNT = {}       # team on the page -> the men its block's own header counts ("(3)"), from the last parse_team_page
UNREAD_WORDS_ONLY = True   # 🔁 12/31 board check: every pro run's log said "status words the reader does not know: '`">' x27"
#   (hockey; x17 the NBA, x29 the NFL) - not a status: the next team's header ("Dallas Stars" | "DAL" | the '">' marker)
#   has the shape of a player row (a two-word name, a short capital code), so each team after the first was counted as
#   a man with an unknown status. A catch that fires every run is a bug (the 11/19 sweep): an "unknown status" has a
#   letter in it. The reader itself never took those rows; only the log's count was wrong. False = as before.
_PAGE_UNREAD = {}      # a status word the reader did not know -> how many player rows carried it, the last parse_team_page
_MONTHS = {m: n for n, m in enumerate(("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov",
                                       "Dec"), 1)}


def _note_day(md, now=None):
    """('Oct', 17) -> the latest such date not after today (Pacific) - the page writes no year."""
    now = now or datetime.now(timezone.utc)
    today = (now - timedelta(hours=8)).date()
    try:
        d = today.replace(month=_MONTHS[md[0]], day=md[1])
    except (KeyError, ValueError):
        return None
    if d > today:
        try:
            d = d.replace(year=d.year - 1)
        except ValueError:
            return None
    return d


def stale_rows(league, tid, school, rows, now=None):
    """🚑 10/31 (Kansas St's J. Knuth): Covers' page keeps a row up with its OLD note - "Questionable - Undisclosed
    (Sat, Oct 17) ... unclear if he will play against Arizona State" - and Knuth then started 10/24 (41 passes) and
    still read questionable, holding the 🔍 play on a two-week-old note about a game already played. A row whose note
    is dated BEFORE a game our box scores show the player in (a later Pacific date) is stale - he has played since -
    and is dropped. Only rows proven stale go: no date, no box scores, or no later game = the row stands.
    Returns the rows to drop."""
    try:
        import sports_absences as sa
        games_ = sa._games(league).get(str(tid)) or []
    except Exception:                                        # noqa: BLE001 - no box scores: nothing is proven stale
        return []
    drop = []
    for r in rows:
        md = _PAGE_DATE.get((school, r[0]))
        nd = _note_day(md, now) if md else None
        if nd is None:
            continue
        for start, _gid, rs in games_:
            try:
                gday = (datetime.strptime(str(start)[:16], "%Y-%m-%dT%H:%M") - timedelta(hours=8)).date()
            except ValueError:
                continue
            if nd < gday <= (now or datetime.now(timezone.utc)).date() \
                    and sa.match(r[0], {sa._nm(x.get("player")) for x in rs}):
                drop.append(r)
                break
    return drop


def page_injuries(league, names, get=None, now=None):
    """(10/3, the owner: "I can get injury reports at any second from Google, and the engine needs to be able to do the
    same") The public college injury page (WEB_PAGE) read every run -> {ESPN team id: [(player, pos, status)]} for
    every school it names (listed = covered, an empty list = nobody hurt). {} on a broken / thin read."""
    url = WEB_PAGE.get(league)
    if not url:
        return {}
    import sports_http as sh
    src = f"covers_{league}"
    try:
        lines = get(url) if get else _page_lines(url)
        teams = parse_team_page(lines)
    except Exception as e:                                   # noqa: BLE001 - a missed read never blocks the board
        print(f"   {league} injury page: {str(e)[:100]}")
        sh.note(src, False, err=sh.err_text(e), how="plain request - a school no other source lists stays UNKNOWN")
        return {}
    if len(teams) < WEB_MIN_TEAMS:
        print(f"   {league} injury page: only {len(teams)} schools - not used ({len(lines)} lines, "
              f"{lines.count('Status')} 'Status', starts: {' | '.join(lines[:3])[:120]})")
        sh.note(src, False, n=len(teams), how=f"plain request - under {WEB_MIN_TEAMS} schools, not used")
        return {}
    sh.note(src, True, n=len(teams), how="plain request")
    by = {}
    for tid, nm in names.items():
        by.setdefault(_wn(nm), tid)
    keys = list(by)
    out, miss, stale_n = {}, set(), 0
    for school, rows in teams.items():
        w = _wn(school)
        short = " ".join(_DIR.get(p, p) if n == 0 else p for n, p in enumerate(w.split()))
        tid = next((by[c] for c in (_wn(WEB_ALIAS.get(w, "")), w, short) if c in by), None)   # (10/4: the alias
        if tid is None:                                      # normalized like the keys - 'nc state' is 'nc st' there)
            m = _close(w, keys)
            tid = by[m] if m else None
        if tid is None:
            miss.add(w)
            continue
        old_ = stale_rows(league, tid, school, rows, now)
        if old_:                                             # (10/31: a note older than a game he has played since)
            stale_n += len(old_)
            rows = [r for r in rows if r not in old_]
        out.setdefault(str(tid), []).extend(rows)
    if stale_n:
        print(f"   {league} injury page: {stale_n} stale rows dropped (a note dated before a game the player played since)")
    print(f"   {league} injury page: {len(teams)} schools ({sum(map(len, teams.values()))} players), {len(out)} matched,"
          f" {len(miss)} unmatched" + (f" ({', '.join(sorted(miss)[:6])})" if miss else ""))
    return out


# 🔁 12/28 THE DEEP REBUILD - A SECOND SOURCE FOR THE PROS (the owner: "It makes these mistakes on the breakdowns of
#   who's out"; the 11/23 rule's last open line: "still single-sourced: the pros' injury statuses before game day -
#   ESPN's feed alone"; 12/27: the men that feed alone had out for the OTHER team played 6 of 15 on our NFL cards).
#   The same public page the college reads already use (covers_ncaab / covers_ncaaf answer a plain request every run),
#   the pro leagues' pages - one page a league, every team, read as itself (sports_http.HDR), parsed by the same
#   parser. It is a WITNESS, never a new list: its rows go in INJ_SRC under "covers" beside ESPN's and are NOT merged
#   into the rows the read weighs - so it can only make a claim more careful (two sources agree = sure; one out, one
#   questionable = the cautious word; a man it still lists is never "off the injury report"), never add one.
#   A page that doesn't answer, comes back thin or names fewer than PRO_MIN_TEAMS teams we can place goes QUIET
#   (source_status.json "covers_<league>"; SRC_OK) and the pros read as before, said single-sourced on the health line.
PRO_PAGE = {"nba": "https://www.covers.com/sport/basketball/nba/injuries",
            "nhl": "https://www.covers.com/sport/hockey/nhl/injuries",
            "nfl": "https://www.covers.com/sport/football/nfl/injuries"}
PRO_PAGE_FROM = "2026-12-29"           # the first Pacific day the pro pages are read (None = off)
PRO_MIN_TEAMS = 20                     # fewer teams placed than this = a broken read - quiet, never "nobody hurt"
PRO_EMPTY_QUIET = True                 # 🔁 12/29: every team listed and not one man read = a page we can't read - QUIET
#                                        (False = the 12/28 read: an all-empty league counts as answered)
SRC_OK = {}                            # {league: {source: True / False}} - which sources ANSWERED on the last read


def second_source_ok(league):
    """Did a second source (not ESPN's feed) answer for this league on the last injury read?"""
    return any(v for k, v in (SRC_OK.get(league) or {}).items() if k != "espn")


def _pro_team(page_name, nick, by):
    """The one team of ours a pro page's block is: the page says 'Atlanta' + 'Hawks' (or 'Atlanta Hawks'), our games
    say 'Hawks'. A name that fits two of ours, or none, is None - never guessed."""
    cands = [_wn(x) for x in (page_name if nick and page_name.endswith(nick) else (f"{page_name} {nick}" if nick else ""),
                              nick or "", page_name) if x]
    for c in cands:
        hit = {tid for k, tid in by.items() if c == k or c.endswith(" " + k)}
        if len(hit) == 1:
            return hit.pop()
    return None


def pro_page_injuries(league, names, get=None, now=None):
    """🔁 12/28: the public pro injury page (PRO_PAGE) -> {ESPN team id: [(player, pos, status)]} for every team it
    names (an empty list = listed, nobody hurt). None = QUIET (off, no answer, a thin read) - never 'nobody hurt'."""
    url = PRO_PAGE.get(league)
    if not url:
        return None
    if get is None:
        today = ((now or datetime.now(timezone.utc)).astimezone(PT_)).date().isoformat()
        if not PRO_PAGE_FROM or today < PRO_PAGE_FROM:
            return None
    import sports_http as sh
    src = f"covers_{league}"
    how = "plain request - the second source on the pros' injury statuses"
    try:
        lines = get(url) if get else _page_lines(url)
        teams = parse_team_page(lines, pro=True)
        nick = dict(_PAGE_NICK)
    except Exception as e:                                   # noqa: BLE001 - a missed read never blocks the board
        print(f"   {league} second injury source: {str(e)[:100]}")
        sh.note(src, False, err=sh.err_text(e), how=how + " (quiet: the feed's word stands alone, said so)")
        return None
    by = {}
    for tid, nm in names.items():
        by.setdefault(_wn(nm), tid)
    out, miss, stale_n = {}, set(), 0
    said_n, read_n = sum(_PAGE_COUNT.values()), sum(map(len, teams.values()))   # 🔁 12/29: what the page COUNTS / what we read
    unread = ", ".join(f"'{w}' x{n}" for w, n in sorted(_PAGE_UNREAD.items(), key=lambda kv: -kv[1])[:5])
    if PRO_EMPTY_QUIET and len(teams) >= PRO_MIN_TEAMS and read_n == 0:
        # (the first live day, 12/29: "nfl second injury source: 32 teams (0 men)" all day and marked OK - every team
        #  placed, not one man read. A whole pro league with nobody on its injury page is a page we cannot read, never
        #  "nobody hurt": QUIET, said so, with what the page counts and the status words it used.)
        print(f"   {league} second injury source: {len(teams)} teams and NOT ONE MAN READ - not used"
              + (f" (the page counts {said_n} men)" if said_n else "")
              + (f"; status words the reader does not know: {unread}" if unread else "")
              + f" ({len(lines)} lines)")
        sh.note(src, False, n=0, how=how + " - every team listed and not one man read, not used (quiet: the feed's word stands alone)")
        return None
    for team, rows in teams.items():
        tid = _pro_team(team, nick.get(team), by)
        if tid is None:
            miss.add(team)
            continue
        old_ = stale_rows(league, tid, team, rows, now)
        if old_:
            stale_n += len(old_)
            rows = [r for r in rows if r not in old_]
        out.setdefault(str(tid), []).extend(rows)
    if len(out) < PRO_MIN_TEAMS:
        print(f"   {league} second injury source: only {len(out)} teams placed of {len(teams)} on the page - not used "
              f"({len(lines)} lines, starts: {' | '.join(lines[:3])[:120]})")
        sh.note(src, False, n=len(out), how=how + f" - under {PRO_MIN_TEAMS} teams placed, not used")
        return None
    sh.note(src, True, n=len(out), how=how)
    print(f"   {league} second injury source: {len(out)} teams ({sum(map(len, out.values()))} men)"
          + (f", {stale_n} stale rows dropped" if stale_n else "")
          + (f", {len(miss)} not placed ({', '.join(sorted(miss)[:4])})" if miss else "")
          + (f" - THE PAGE COUNTS {said_n} MEN, {read_n} READ" if said_n and read_n < said_n else "")
          + (f"; status words the reader does not know: {unread}" if unread else ""))
    return out


PRO_PAGE_PATH = os.path.join(DATA, "second_src.json")   # the last good read a league: {"<league>": {"at", "teams"}}
PRO_PAGE_EVERY_MIN = 25                # the live watcher reads injuries every few minutes - the page is asked at most
PRO_PAGE_KEEP_MIN = 90                 # this often; a read that fails falls back on a copy no older than this, then QUIET


def second_source(league, names, now=None, get=None):
    """🔁 12/28: pro_page_injuries behind a small file memory - one plain request a league every PRO_PAGE_EVERY_MIN
    minutes at most (never a page hammered by the 5-minute watcher). None = quiet."""
    if league not in PRO_PAGE:
        return None
    now = now or datetime.now(timezone.utc)
    if get is None and (not PRO_PAGE_FROM or now.astimezone(PT_).date().isoformat() < PRO_PAGE_FROM):
        return None
    try:
        with open(PRO_PAGE_PATH) as f:
            mem = json.load(f)
    except (OSError, ValueError):
        mem = {}
    cur = mem.get(league) or {}

    def age():
        try:
            return (now - datetime.strptime(cur["at"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)).total_seconds() / 60
        except (KeyError, ValueError, TypeError):
            return 1e9
    old = {k: [tuple(r) for r in v] for k, v in (cur.get("teams") or {}).items()}
    if cur.get("teams") and 0 <= age() < PRO_PAGE_EVERY_MIN:
        return old
    got = pro_page_injuries(league, names, get=get, now=now)
    if got is None:
        return old if cur.get("teams") and 0 <= age() < PRO_PAGE_KEEP_MIN else None
    mem[league] = {"at": now.strftime("%Y-%m-%dT%H:%MZ"), "teams": got}
    try:
        with open(PRO_PAGE_PATH + ".tmp", "w") as f:
            json.dump(mem, f)
        os.replace(PRO_PAGE_PATH + ".tmp", PRO_PAGE_PATH)
    except OSError:
        pass
    return got


def still_listed(league, team_id, team_name, name):
    """🔁 12/28: is this man on ANY source's injury list right now (out, doubtful, questionable, day-to-day)? A man one
    source dropped and another still lists is never 'off the injury report' and never 'plays'."""
    try:
        return any(status_class(v) for v in sources_of(league, team_id, team_name, name).values())
    except Exception:                                        # noqa: BLE001 - can't tell = not listed (the old answer)
        return False


_NAMES = {}


def team_names(league):
    """{ESPN team id: team name} for a league, from our games (once per run)."""
    if league not in _NAMES:
        nm = {}
        try:
            for g in load_games(league).values():
                for s in ("home", "away"):
                    if g.get(s) and g.get(s + "_name"):
                        nm[str(g[s])] = g[s + "_name"]
        except Exception:                                    # noqa: BLE001
            pass
        _NAMES[league] = nm
    return _NAMES[league]


INJ_SRC = {}           # 🔁 11/23 DOUBLE-CHECKED, EVERY SOURCE (the owner: "double checking sources always"):
#   {league: {team key: [[shown name, {source: status}]]}} - what EACH source said about each man on the last read
#   (espn / rotowire / covers / official), kept beside the merged rows the engine weighs. The merged rows are unchanged;
#   the card reads this to say a man no stronger than his sources do (said_as / cautious_rows).
SRC_WORD = {"espn": "ESPN", "rotowire": "Rotowire", "covers": "Covers", "official": "the official report"}


def _same_man(a, b):
    """Two report spellings of one man: the same plain name, or the same last name + first initial when one of them is
    an initial ('J. Knuth' = 'Jacob Knuth' - Covers' page abbreviates)."""
    a, b = _fold(a).split(), _fold(b).split()         # (12/28: 'Tim Stützle' on one source is 'Tim Stutzle' on another)
    if not a or not b:
        return False
    if a == b:
        return True
    return len(a) > 1 and len(b) > 1 and a[-1] == b[-1] and a[0][:1] == b[0][:1] and (len(a[0]) == 1 or len(b[0]) == 1)


def _fold(name):
    """_plain without the accents - two sources' spellings of one man compare equal."""
    import unicodedata
    return _plain(unicodedata.normalize("NFKD", str(name or "")).encode("ascii", "ignore").decode())


def _src_note(league, src, teams):
    """Remember what one source said: teams = {team key: [(player, pos, status)]}."""
    book = INJ_SRC.setdefault(league, {})
    for tid, rows in (teams or {}).items():
        men = book.setdefault(str(tid), [])
        for r in rows or []:
            if not r or not r[0]:
                continue
            hit = next((m for m in men if _same_man(m[0], r[0])), None)
            if hit is None:
                men.append([r[0], {src: str(r[2])}])
            else:
                hit[1][src] = str(r[2])


def status_class(status):
    """'out' (out / doubtful / an injured list / suspended), 'q' (questionable / game-time / day-to-day / probable) or ''."""
    t = str(status or "").lower()
    if any(x in t for x in UNSURE) or "probable" in t:
        return "q"
    return "out" if any(x in t for x in SHORT_TERM + LONG_OUT) else ""


def sources_of(league, team_id, team_name, name):
    """{source: status} - every source that named this man on the last injury read ({} = none on file)."""
    book = INJ_SRC.get(league) or {}
    men = book.get(str(team_id))
    if men is None:
        men = next((v for k, v in book.items() if team_name and not k.isdigit()
                    and (k.endswith(" " + team_name) or k == team_name)), [])
    hit = next((m for m in men if _same_man(m[0], name)), None)
    return dict(hit[1]) if hit else {}


def said_as(league, team_id, team_name, name, status=None):
    """How the card may say a man: {"word": 'out' / 'q' / '', "src": {source: status}, "conflict": bool}. Two sources
    that disagree (one out, one questionable) = the more CAUTIOUS word - questionable, a game-time call - never the
    stronger one; one source alone is said as that source says it."""
    src = sources_of(league, team_id, team_name, name)
    cls = {status_class(v) for v in src.values()} - {""}
    own = status_class(status) if status is not None else ""
    if own:
        cls.add(own)
    word = "q" if "q" in cls else ("out" if "out" in cls else "")
    return {"word": word, "src": src, "conflict": len(cls) > 1}


def cautious_rows(league, team_id, team_name, rows):
    """The rows as a CARD may say them: a man one source has out and another questionable reads 'Questionable'. The
    engine's own weighing keeps the merged rows - this is wording only."""
    out = []
    for r in rows or []:
        try:
            s_ = said_as(league, team_id, team_name, r[0], r[2])
        except Exception:                                # noqa: BLE001 - can't tell = the row as it is
            s_ = None
        if s_ and s_["conflict"] and status_class(r[2]) == "out":
            out.append((r[0], r[1], "Questionable"))
        else:
            out.append(r)
    return out


def conflicts(league, inj=None):
    """[(team key, player, {source: status})] - every man two sources disagree on, on the last read."""
    out = []
    for tid, men in (INJ_SRC.get(league) or {}).items():
        if not str(tid).isdigit() and any(str(k).isdigit() for k in (INJ_SRC.get(league) or {})):
            continue                                     # (ESPN files a team under its id AND its name: once)
        for nm, src in men:
            if len({status_class(v) for v in src.values()} - {""}) > 1:
                out.append((tid, nm, dict(src)))
    return out


def fetch_injuries(league):
    """{team id or name: [(player, position, status)]} for players listed Out / Doubtful - ESPN's feed plus the
    official availability reports we keep (injuries_official.json). None = we DON'T KNOW (the board waits on it)."""
    got = _fetch_espn_injuries(league)
    INJ_SRC[league] = {}
    _src_note(league, "espn", got)
    espn_down = got is None
    SRC_OK[league] = {"espn": not espn_down}
    if espn_down and league in PRO:
        return None
    if league in PRO_PAGE and got:                       # 🔁 12/28: the pros' second source - a witness beside the
        try:                                             # feed, never merged into the rows the read weighs
            pro_ = second_source(league, team_names(league))
        except Exception as e:                           # noqa: BLE001 - never blocks the injury read
            print(f"   {league} second injury source failed: {str(e)[:100]}")
            pro_ = None
        SRC_OK[league]["covers"] = pro_ is not None
        _src_note(league, "covers", pro_ or {})
    if espn_down:                                        # (10/10) college: ESPN's feed is ~3 teams on a good day - its
        got = {}                                         # failing never throws away Rotowire's report / the official
    #                                                      reports below; None only when NONE of the reads came back
    if league in PRO and not got:                        # (10/3 sweep) a pro feed that came back EMPTY isn't "every team
        return None                                      # healthy" - covered() reads a missing pro team as nobody hurt,
    #                                                      so a blank feed would have cleared every team to be picked blind
    if league in WEB_INJ:                                # college: Rotowire's report fills every school it lists
        web_ = web_injuries(league, team_names(league))
        _src_note(league, "rotowire", web_)
        for tid, rows in web_.items():                   # (ESPN's college feed: ~3 teams)
            got.setdefault(tid, list(rows))
    if league in WEB_PAGE:                               # college football: Covers' page - every school, healthy ones too
        page_ = page_injuries(league, team_names(league))
        _src_note(league, "covers", page_)
        for tid, rows in page_.items():
            got.setdefault(tid, list(rows))
    _src_note(league, "official", official(league))
    for tid, rows in official(league).items():
        named = {_plain(r[0]) for r in rows}             # the official report is the full game-status list for that
        long = [r for r in got.get(tid) or [] if any(s in str(r[2]).lower() for s in LONG_OUT)   # team; ESPN's long-term
                and _plain(r[0]) not in named]           # rows (injured reserve / suspended) it never lists stay
        got[tid] = list(rows) + long
    if espn_down and not got:                            # every read failed: we DON'T KNOW (the board waits - never a
        return None                                      # college hoops pick made blind)
    return got


def _plain(name):
    return " ".join(str(name or "").lower().replace(".", "").split())


def _fetch_espn_injuries(league):
    path = LEAGUES[league][0]
    url = f"https://site.api.espn.com/apis/site/v2/sports/{path}/injuries"
    for i in range(3):                               # the injury report matters too much to give up on one hiccup
        try:
            with urllib.request.urlopen(url, timeout=20) as r:
                return parse_injuries(json.load(r), league)
        except Exception as e:                       # noqa: BLE001
            print(f"   {league} injuries (try {i + 1}): {str(e)[:120]}")
            if i < 2:
                time.sleep(2 * (i + 1))
    return None                                      # None = we DON'T KNOW who's hurt (the board waits on it)


INJ_NOTES = {}         # {league: {plain name: {"status", "note"}}} - EVERY man on ESPN's report, the probable ones too,
#                        with the note the rows drop ('minutes restriction', 'expected to play') - the NBA roster read
#                        (sports_nba_roster, the owner 10/20) weighs a player by his status, not just 'on the report'


def parse_injuries(payload, league=None):
    out = {}
    notes = {}
    for t in payload.get("injuries") or []:
        rows = []
        for i in t.get("injuries") or []:
            status = str(i.get("status") or (i.get("type") or {}).get("description") or "").lower()
            a = i.get("athlete") or {}
            if a.get("displayName"):
                det = i.get("details") or {}
                note = " ".join(str(x) for x in (i.get("longComment"), i.get("shortComment"), det.get("detail"),
                                                 det.get("returnDate") and f"return {det.get('returnDate')}") if x)
                notes[_plain(a.get("displayName"))] = {"status": status, "note": note,
                                                       "date": str(i.get("date") or "")}   # (🩹 12/26: the row's own date)
            if not any(s in status for s in SHORT_TERM + UNSURE + LONG_OUT):
                continue
            rows.append((a.get("displayName") or "?", (a.get("position") or {}).get("abbreviation") or "",
                         status.title().replace("-Il", "-IL").replace(" Il", " IL")))
        for key in (str(t.get("id") or ""), t.get("displayName") or ""):
            if key:
                out[key] = rows
    if league:
        INJ_NOTES[league] = notes
    return out


def _team_rows(inj, team_id, team_name):
    if not inj:
        return []
    if team_id in inj:
        return inj[team_id]
    for k, v in inj.items():
        if team_name and not k.isdigit() and (k.endswith(" " + team_name) or k == team_name):
            return v
    return []


def team_injuries(inj, team_id, team_name):
    """Players ruled Out / Doubtful: (name, position, status)."""
    return [r for r in _team_rows(inj, team_id, team_name) if any(s in r[2].lower() for s in SHORT_TERM)]


def _is_key(r, league, team_name):
    keys = KEY_POS.get(league, set())
    if keys == "stars":                                  # baseball: the team's best bats, by name
        return r[0] in team_stars(team_name)
    return keys is None or r[1] in (keys or set())


NO_TIE = ("nhl", "nba", "ncaab", "mlb", "ncaaf", "wnba")   # 🏒 12/7 (the owner: "one of our hockey games pushed, which
#   is impossible ... never happen again"): leagues where a game never ENDS tied - overtime, a shootout, extra innings.
#   The Blue Jackets +124 graded a PUSH off "final, 2-2" - a feed called the game final at the end of regulation and
#   the 3-2 overtime winner landed minutes later. A tied "final" in these leagues is no final: every grader waits.
#   (The NFL can end tied - it is not on the list.)


def tie_not_final(g):
    """True when a stored game reads final but tied in a league that can't end tied - the score isn't final yet."""
    try:
        return (str((g or {}).get("league") or str((g or {}).get("id") or "").split(":")[0]) in NO_TIE
                and str(g.get("status")) == "final" and str(g.get("home_score")) != ""
                and int(float(g["home_score"])) == int(float(g["away_score"])))
    except (KeyError, TypeError, ValueError):
        return False


_TIED = re.compile(r" (\d+) @ .+ (\d+)$")


def tied_score(score):
    """True when a graded leg's score line ("Blue Jackets 2 @ Lightning 2") reads tied."""
    m = _TIED.search(str(score or ""))
    return bool(m) and m.group(1) == m.group(2)


STARTER_OF = None      # (league, team id, name) -> True / False / None (unknown) - set by sports_players: is he the
#                        team's real starter at QB / in goal lately? (10/2: two backup QBs read as "starting QB out")


def _starter(r, league, team_id, maybe=False):
    if league not in ("nfl", "ncaaf", "nhl", "nba"):
        return True
    if STARTER_OF is None:                               # (the starter list isn't loaded: nothing is claimed)
        try:
            import sports_players                        # noqa: F401 - installs STARTER_OF
        except Exception:                                # noqa: BLE001
            return False
        if STARTER_OF is None:
            return False
    try:
        ok = STARTER_OF(league, team_id, r[0])
    except Exception:                                    # noqa: BLE001
        ok = None
    return ok is True or (maybe and ok is None)          # (the owner, 10/2: "that absolutely cannot ever happen
    #   again") - only a VERIFIED starter (started one of the team's last 3 games in our box scores) is key; unknown
    #   (no box scores yet - week 1, a small school) is never claimed or weighed (never false information)


def team_key_out(inj, team_id, team_name, league, maybe=False):
    """Key players (the STARTING QB / goalie, a team's best bats) who are out - short or long term. The ratings can't
    see these. A backup QB / goalie on the report is never one (10/2)."""
    return [r for r in _team_rows(inj, team_id, team_name)
            if KEY_POS.get(league) is not None and _is_key(r, league, team_name)
            and any(s in r[2].lower() for s in SHORT_TERM + LONG_OUT) and _starter(r, league, team_id, maybe)]


def team_unsure(inj, team_id, team_name, league, maybe=False):
    """Key players whose status is still up in the air (e.g. a questionable QB, a day-to-day slugger)."""
    return [r for r in _team_rows(inj, team_id, team_name)
            if any(s in r[2].lower() for s in UNSURE) and _is_key(r, league, team_name) and _starter(r, league, team_id, maybe)]
#   maybe=True (the safety blocks only - an early play, a pick waiting on news): an unverified QB / goalie still BLOCKS
#   the bet; it's never claimed on a card or weighed in the read


# ---------------------------------------------------------------- baseball: who the stars are, who's in the lineup
MLB_API = "https://statsapi.mlb.com/api/v1"
STARS_PATH = os.path.join(DATA, "mlb_stars.json")
STARS_N, STARS_SHARE = 3, 0.4          # a team's 3 best bats by OPS among real regulars: 40%+ of the trips to the
#                                        plate its busiest hitter has (a star who missed time still counts - Judge,
#                                        285 of Rice's 667; a hot part-timer doesn't - works in April and September)
_STARS = {}
_STARS_TRY = [0.0]
STARS_V = 2                            # bump when the rule changes: today's saved list gets rebuilt


def _mlb_get(path):
    import sports_http as sh                               # (11/2: the engine's own name, never a browser's)
    with urllib.request.urlopen(urllib.request.Request(MLB_API + path, headers=sh.JSON_HDR), timeout=20) as r:
        return json.load(r)


def parse_stars(payload, n=STARS_N, share=STARS_SHARE):
    """MLB's season hitting stats (every player) -> {team name: [its best bats]}. Each team's hitters, as that team
    (a traded player counts where he played); regulars only (share of the team's most trips to the plate)."""
    teams = {}
    for sp in ((payload.get("stats") or [{}])[0].get("splits") or []):
        st, who, team = sp.get("stat") or {}, (sp.get("player") or {}).get("fullName"), (sp.get("team") or {}).get("name")
        try:
            pa, ops = int(st.get("plateAppearances") or 0), float(st.get("ops") or 0)
        except (TypeError, ValueError):
            continue
        if who and team:
            teams.setdefault(team, []).append((pa, ops, who))
    out = {}
    for team, rows in teams.items():
        floor = max(30, share * max(r[0] for r in rows))
        out[team] = [w for _, _, w in sorted(((o, p, w) for p, o, w in rows if p >= floor), reverse=True)[:n]]
    return out


def mlb_stars(refresh=False):
    """{team: [best bats]} - refreshed once a day from MLB's own stats site, else the saved copy."""
    if (_STARS or time.time() - _STARS_TRY[0] < 600) and not refresh:
        return _STARS                                        # (a failed read waits 10 min - never a hang per check)
    _STARS_TRY[0] = time.time()
    old = {}
    try:
        old = json.load(open(STARS_PATH))
    except (OSError, ValueError):
        pass
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if old.get("day") == day and old.get("v") == STARS_V and old.get("teams") and not refresh:
        _STARS.update(old["teams"])
        return _STARS
    try:
        yr = datetime.now(timezone.utc).year
        teams = parse_stars(_mlb_get(f"/stats?stats=season&group=hitting&season={yr}&sportId=1&playerPool=ALL&limit=3000"))
        if teams:
            json.dump({"day": day, "v": STARS_V, "teams": teams}, open(STARS_PATH, "w"), indent=1)
            _STARS.clear()
            _STARS.update(teams)
            return _STARS
    except Exception as e:                                   # noqa: BLE001 - the saved copy still works
        print(f"   mlb stars: {str(e)[:100]}")
    _STARS.update(old.get("teams") or {})
    return _STARS


def team_stars(team_name):
    """A team's best bats ('Yankees' finds 'New York Yankees')."""
    st = mlb_stars()
    for t, v in st.items():
        if team_name and (t == team_name or t.endswith(" " + team_name)):
            return v
    return []


def parse_lineups(payload):
    """MLB's schedule (hydrate=lineups) -> {(away team, home team, start): {"away": [...], "home": [...]}} for every
    game whose confirmed lineups are out (a few hours before first pitch)."""
    out = {}
    for d in payload.get("dates") or []:
        for g in d.get("games") or []:
            lu = g.get("lineups") or {}
            if not lu.get("homePlayers") and not lu.get("awayPlayers"):
                continue
            t = g.get("teams") or {}
            key = ((t.get("away") or {}).get("team", {}).get("name"), (t.get("home") or {}).get("team", {}).get("name"),
                   str(g.get("gameDate") or "")[:16])
            out[key] = {"away": [p.get("fullName") for p in lu.get("awayPlayers") or []],
                        "home": [p.get("fullName") for p in lu.get("homePlayers") or []]}
    return out


def mlb_lineups(day):
    """Today's confirmed lineups ({} when none are out yet or the site's down)."""
    try:
        return parse_lineups(_mlb_get(f"/schedule?sportId=1&date={day}&hydrate=lineups"))
    except Exception as e:                                   # noqa: BLE001
        print(f"   mlb lineups: {str(e)[:100]}")
        return {}


def lineup_for(lineups, g, side):
    """The confirmed lineup for one side of our game, or None (not posted yet). Same two teams within 3 hours of our
    start time (a doubleheader's other game never counts)."""
    same = lambda full, short: bool(full) and bool(short) and (full == short or full.endswith(" " + str(short)))
    try:
        ours = datetime.strptime(str(g.get("start"))[:16], "%Y-%m-%dT%H:%M")
    except ValueError:
        return None
    for (a, h, st), lu in lineups.items():
        try:
            gap = abs((datetime.strptime(st[:16], "%Y-%m-%dT%H:%M") - ours).total_seconds())
        except ValueError:
            continue
        if same(a, g.get("away_name")) and same(h, g.get("home_name")) and gap <= 3 * 3600:
            return lu.get(side) or None
    return None


# ---------------------------------------------------------------- Action Network: odds history
# ESPN drops the odds once a game is over. Action Network's public scoreboard keeps them for finished
# games: book 15 = market consensus (used as the closing line), book 30 = the opening line.
# (11/11: AN retired the v1 scoreboard - every /web/v1/scoreboard call answers 404 "No Content found" since ~15:24
#  UTC, any league, any parameters. The v2 scoreboard carries the same games, ids, boxscore and latest_odds, but the
#  lines sit in "markets" - {book: {period: {moneyline / spread / total: [one entry per side]}}} - instead of v1's flat
#  "odds" list. an_url builds the v2 call; an_odds turns v2's markets back into v1's rows, so every reader below -
#  and sports_live / sports_h1log - sees the rows it always did.)
AN_BASE = "https://api.actionnetwork.com/web/v2/scoreboard/{lg}"
AN_EXTRA = {"ncaaf": "&division=FBS", "ncaab": "&division=D1"}
AN_CLOSE, AN_OPEN = 15, 30


def an_url(lg, day=None, week=None, books=(AN_CLOSE, AN_OPEN), periods=None):
    """The v2 scoreboard call: one day (a date / datetime / 'YYYYMMDD' -> date=), a football week ((season, seasonType,
    week) -> season= / week= / seasonType=), or neither (football: the current week). books = AN book ids (15 the
    consensus, 30 the open); periods e.g. ("event", "firsthalf") adds those markets (without it v2 sends the full game
    only). College adds its division, as v1 did."""
    q = [f"bookIds={','.join(str(b) for b in books)}"] if books else []
    if periods:
        q.append("periods=" + ",".join(periods))
    if week is not None:
        season, typ, wk = week
        q.append(f"season={season}&week={wk}&seasonType={typ}")
    elif day is not None:
        q.append("date=" + (day if isinstance(day, str) else day.strftime("%Y%m%d")))
    if AN_EXTRA.get(lg):
        q.append(AN_EXTRA[lg].lstrip("&"))
    return AN_BASE.format(lg=lg) + ("?" + "&".join(q) if q else "")


AN_PERIOD = {"event": "game"}            # v2's full-game period is "event"; v1 called it "game" (1H etc. keep their names)


def an_odds(g):
    """A game's lines as v1's flat rows - [{book_id, type (game / firsthalf / ...), ml_home, ml_away, spread_home,
    spread_away, spread_home_line, spread_away_line, total, over, under}] - from v2's "markets" (a v1 "odds" list passes
    straight through). Pregame lines only: v2 lists a book's in-game line next to its pregame one (is_live) and the
    pregame one is the line (the closing line once the game starts); alternate lines never count. The side comes from
    the team id when there is one, never the label alone. A market AN didn't send stays out - never a zero."""
    if isinstance(g.get("odds"), list):
        return g["odds"]
    hid, aid = g.get("home_team_id"), g.get("away_team_id")
    out = []
    for bk, periods in (g.get("markets") or {}).items():
        if not isinstance(periods, dict):
            continue
        try:
            book = int(bk)
        except (TypeError, ValueError):
            book = bk
        for per, mks in periods.items():
            if not isinstance(mks, dict):
                continue
            row = {}
            for typ in ("moneyline", "spread", "total"):
                for o in mks.get(typ) or []:
                    if not isinstance(o, dict) or o.get("is_live") or o.get("is_alt_market") or o.get("odds") is None:
                        continue
                    side = o.get("side")
                    if typ != "total" and o.get("team_id") is not None:
                        side = "home" if o["team_id"] == hid else "away" if o["team_id"] == aid else None
                    if typ == "moneyline" and side in ("home", "away"):
                        row.setdefault(f"ml_{side}", o["odds"])
                    elif typ == "spread" and side in ("home", "away") and f"spread_{side}" not in row:
                        row[f"spread_{side}"], row[f"spread_{side}_line"] = o.get("value"), o["odds"]
                    elif typ == "total" and side in ("over", "under") and side not in row:
                        row[side] = o["odds"]
                        row.setdefault("total", o.get("value"))
            if row:
                out.append({"book_id": book, "type": AN_PERIOD.get(per, per), **row})
    return out


AN_SEEN = {"pages": 0, "games": 0, "rows": 0, "errs": []}   # this run's reads (games = finished ones) -> an_note
_AN_LOCK = threading.Lock()


def an_note():
    """Say how this run's odds-history reads went in source_status.json ("actionnetwork_odds") - loudly when the feed
    answered with finished games but no consensus line on any of them (a shape change reads as empty, never as real)."""
    import sports_http as sh
    s = AN_SEEN
    if not s["pages"] and not s["errs"]:
        return
    if s["games"] and not s["rows"]:
        err = f"{s['games']} finished games on {s['pages']} pages, NONE with a consensus moneyline - feed shape changed?"
    else:
        err = "; ".join(s["errs"]) or None
    sh.note("actionnetwork_odds", bool(s["rows"]) or (not s["games"] and not s["errs"]), n=s["rows"], err=err,
            how="plain request (v2 scoreboard)")


def parse_an(payload):
    out = []
    for g in payload.get("games") or []:
        teams = {t.get("id"): t for t in g.get("teams") or []}
        home, away = teams.get(g.get("home_team_id")), teams.get(g.get("away_team_id"))
        if not home or not away or not g.get("start_time"):
            continue
        books = {o.get("book_id"): o for o in an_odds(g) if o.get("type", "game") == "game"}
        close, open_ = books.get(AN_CLOSE) or {}, books.get(AN_OPEN) or {}
        row = {"start": g["start_time"][:16] + "Z", "home_full": home.get("full_name") or "", "away_full": away.get("full_name") or "",
               "ml_home": parse_american(close.get("ml_home")), "ml_away": parse_american(close.get("ml_away")),
               "ml_home_open": parse_american(open_.get("ml_home")), "ml_away_open": parse_american(open_.get("ml_away")),
               "spread_home": _num(close.get("spread_home")),
               "spread_home_odds": parse_american(close.get("spread_home_line")), "spread_away_odds": parse_american(close.get("spread_away_line")),
               "total": _num(close.get("total")), "over_odds": parse_american(close.get("over")),
               "under_odds": parse_american(close.get("under")),
               "ls_home": ",".join(str(p.get("home_points") or 0) for p in (g.get("boxscore") or {}).get("linescore") or []),
               "ls_away": ",".join(str(p.get("away_points") or 0) for p in (g.get("boxscore") or {}).get("linescore") or [])}
        lo = (g.get("boxscore") or {}).get("latest_odds") or {}
        part = lo.get("firstfiveinnings") or lo.get("firsthalf") or {}      # first half / MLB first 5 innings (backtests)
        row.update({"h1_ml_home": parse_american(part.get("ml_home")), "h1_ml_away": parse_american(part.get("ml_away")),
                    "h1_spread_home": _num(part.get("spread_home")),
                    "h1_spread_home_odds": parse_american(part.get("spread_home_line")),
                    "h1_spread_away_odds": parse_american(part.get("spread_away_line"))})
        if row["ml_home"] is not None and row["ml_away"] is not None:
            out.append(row)
    return out


AN_WEEKS = {"nfl": (("reg", 18), ("post", 5)), "ncaaf": (("reg", 15), ("post", 1))}   # football pages by week


def fetch_an_day(league, day):
    """One day's games (baseball, basketball, hockey) or, for football, day = (season, type, week)."""
    if league in AN_WEEKS:
        url = an_url(league, week=day)
        day = datetime(day[0], 1, 1)                  # only for the error message
    else:
        url = an_url(league, day=day)
    for i in range(2):
        try:
            with urllib.request.urlopen(url, timeout=15) as r:
                payload = json.load(r)
            rows = parse_an(payload)
            with _AN_LOCK:
                AN_SEEN["pages"] += 1
                AN_SEEN["games"] += sum(1 for g in payload.get("games") or []
                                        if str(g.get("status") or "").lower() in ("complete", "closed", "final"))
                AN_SEEN["rows"] += len(rows)
            return rows
        except Exception as e:                       # noqa: BLE001
            if i == 1:
                ERRORS.append(f"AN {league} {day:%Y-%m-%d}: {str(e)[:120]}")
                with _AN_LOCK:
                    if len(AN_SEEN["errs"]) < 2:
                        AN_SEEN["errs"].append(f"{league} {day:%Y-%m-%d}: {str(e)[:50]}")
                if len(ERRORS) <= 5:
                    print(f"   {ERRORS[-1]}", flush=True)
                return None
            time.sleep(2)


def _plain(x):
    """A team name with the accents, apostrophes and periods gone, lower case (10/10: ESPN says 'San José St' and
    'Hawai'i', the books say 'San Jose State' and 'Hawaii' - Wyoming at San José St was live with no score card)."""
    import unicodedata
    x = unicodedata.normalize("NFKD", str(x or "")).encode("ascii", "ignore").decode()
    return " ".join(x.lower().replace("'", "").replace("’", "").replace(".", "").split())


def _same(short, full):
    """ESPN's short name vs a book's full name. The first-word fallback ('Miami OH' ~ 'Miami (OH) RedHawks') also needs
    the rest of the short name in there - 10/1 audit: 'UC Davis' matched any 'UC ...' school, 'Texas St' the Longhorns.
    Accents and apostrophes never decide it ('San José St' = 'San Jose State Spartans'), and a book's long name for a
    school we call by its letters counts too ('Florida International Panthers' = 'FIU', WEB_ALIAS)."""
    short, full = _plain(short), _plain(full)
    if not short:
        return False
    fulls = [full] + [_plain(v) + full[len(_plain(k)):] for k, v in WEB_ALIAS.items() if full.startswith(_plain(k) + " ")]
    for f in fulls:
        if short in f:
            return True
        words = short.split(" ")
        rest = [w.strip("()") for w in words[1:] if w.strip("()")]
        if f.startswith(words[0] + " ") and all(w in f for w in rest):
            return True
    return False


H1 = ("h1_ml_home", "h1_ml_away", "h1_spread_home", "h1_spread_home_odds", "h1_spread_away_odds")
TOT = ("total", "over_odds", "under_odds")          # over/unders: kept for the totals study + ASK THE ENGINE


AN_PRE_REFRESH = True    # 💲 12/29: a pre-game price that only Action Network gives is RE-READ every run and time-stamped
#   (False = filled once and left - the 12/29 Baylor -37.5 stack play posted at 8 AM on a number filled the day before
#   with no time on it; the consensus was -36.5 by then and the pick check's price-age rule had nothing to read)
_AN_PRICED = {}          # {game id: the odds_time this fill stamped} when no state is passed (one process)


def attach_an(games, league, rows, seen=None, now_iso=None):
    """Fill odds on stored games from Action Network rows (same teams, start within 3 hours).
    Returns how many games got odds they didn't have.
    💲 12/29: a game ESPN does not price gets Action Network's consensus line - it was filled ONCE, when blank, with no
    odds_time, and never read again before the game (the total was). Now a PRE-game price this fill wrote (odds_time
    blank, or still the stamp this fill left in `seen` - ESPN's own merge has not priced it since) is re-read on every
    run and stamped with the time, so the price-age check, the close and the beat-the-close read it like any other."""
    marks = seen if seen is not None else _AN_PRICED
    now_iso = now_iso or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    idx = {}
    for g in games.values():
        if g["league"] == league and g.get("start"):
            idx.setdefault(g["start"][:10], []).append(g)
    filled = 0
    for r in rows:
        t = datetime.strptime(r["start"], "%Y-%m-%dT%H:%MZ")
        cands = [g for d in {(t + timedelta(days=k)).strftime("%Y-%m-%d") for k in (-1, 0, 1)} for g in idx.get(d, [])]
        for g in cands:
            gt = datetime.strptime(g["start"][:16], "%Y-%m-%dT%H:%M")
            if abs((gt - t).total_seconds()) > 3 * 3600:
                continue
            if not (_same(g["home_name"], r["home_full"]) and _same(g["away_name"], r["away_full"])):
                continue
            blank = g.get("ml_home", "") == ""
            ours = AN_PRE_REFRESH and g.get("status") == "pre" and (
                not g.get("odds_time") or marks.get(g.get("id")) == g.get("odds_time"))
            if blank or ours:
                filled += 1 if blank else 0
                for k in ("ml_home", "ml_away", "spread_home", "spread_home_odds", "spread_away_odds"):
                    if r[k] is not None:
                        g[k] = r[k]
                if AN_PRE_REFRESH and g.get("status") == "pre" and any(
                        r[k] is not None for k in ("ml_home", "spread_home")):   # the time we last saw this pre-game price
                    g["odds_time"] = now_iso
                    marks[g.get("id")] = now_iso
                if JUICE_PREGAME_ONLY and g.get("status") in ("final", "in", "live") and g.get("spread_home", "") != "":
                    g["spread_home_odds"] = g["spread_away_odds"] = -110   # 🧾 12/22: a row read after the start -
                    #   the juice is not a pre-game price (C_market c6): stored flat, never a post-start one
            if r["ml_home_open"] is not None and r["ml_away_open"] is not None:
                g["ml_home_open"], g["ml_away_open"] = r["ml_home_open"], r["ml_away_open"]
            for k in H1:
                if r.get(k) is not None and g.get(k, "") == "":
                    g[k] = r[k]
            if r.get("total") is not None and (g.get("total", "") == "" or g.get("status") == "pre"):
                for k in TOT:                                # the latest before the start = the closing total
                    if r.get(k) is not None:
                        g[k] = r[k]
            if r.get("ls_home") and g.get("status") == "final" and not g.get("ls_home"):
                g["ls_home"], g["ls_away"] = r["ls_home"], r["ls_away"]
            break
    return filled


def _flag(lg, back):
    """State key marking a past football season as fully loaded (keeps the old names for 1-2 seasons back)."""
    return f"{lg}_past" if back == 1 else f"{lg}_past{back}"


def sync_odds_history(games, state, backfill_days=550, workers=6, budget_s=420):
    """Backfill closing + opening odds for finished games, a stretch per run until caught up."""
    today = datetime.now(timezone.utc).date()
    AN_SEEN.update(pages=0, games=0, rows=0, errs=[])
    if not state.get("an_h1"):                          # re-walk the odds history once to keep first-half / F5 lines
        state["an_synced"], state["an_from"], state["an_h1"] = {}, {}, True
    if not state.get("an_tot"):                          # ...and once more to keep over/under totals
        state["an_synced"], state["an_from"], state["an_tot"] = {}, {}, True
    cur = state.setdefault("an_synced", {})
    jobs = []
    weeks = []
    for lg, parts in AN_WEEKS.items():                # last season once, this season every run (cheap)
        seasons = [today.year] + [today.year - b for b in range(1, SEASONS_BACK + 1) if not cur.get(_flag(lg, b))]
        weeks += [(lg, (y, typ, w)) for y in seasons for typ, n in parts for w in range(1, n + 1)]
    for lg in LEAGUES:
        if lg in AN_WEEKS:
            continue
        start = datetime.strptime(cur[lg], "%Y-%m-%d").date() - timedelta(days=2) if lg in cur \
            else today - timedelta(days=backfill_days)
        d = start
        while d <= today + timedelta(days=1):
            jobs.append((lg, d))
            d += timedelta(days=1)
    deep = {}
    for lg in LEAGUES:
        if lg in AN_WEEKS:
            continue
        frm = datetime.strptime(state.setdefault("an_from", {}).get(lg, (today - timedelta(days=backfill_days)).isoformat()),
                                "%Y-%m-%d").date()
        target = today - timedelta(days=DEEP_DAYS)
        if frm > target:
            lo = max(target, frm - timedelta(days=DEEP_CHUNK))
            deep[lg] = (lo, frm)
            d = lo
            while d < frm:
                jobs.append((lg, d))
                d += timedelta(days=1)
    deadline = time.time() + budget_s

    def run(job):
        return job, (fetch_an_day(*job) if time.time() < deadline else None)
    with ThreadPoolExecutor(workers) as ex:
        results = list(ex.map(run, jobs))
        wres = list(ex.map(run, weeks))
    filled = 0
    for lg in AN_WEEKS:
        for back in range(1, SEASONS_BACK + 1):
            past = [r for (l2, (y, _, _)), r in wres if l2 == lg and y == today.year - back]
            if past and all(r is not None for r in past):
                cur[_flag(lg, back)] = True
    marks = state.setdefault("an_priced", {})               # 💲 12/29: the pre-game prices only this fill gives
    for k in [k for k in marks if (games.get(k) or {}).get("status") != "pre"]:
        marks.pop(k, None)
    for (lg, _), rows in wres:
        if rows is not None:
            filled += attach_an(games, lg, rows, seen=marks)
    fails = {}
    for (lg, d), rows in results:
        if rows is None:
            if not (lg in deep and d < deep[lg][1]):
                fails[lg] = min(fails.get(lg, d), d)
            continue
        filled += attach_an(games, lg, rows, seen=marks)
    for lg, (lo, hi) in deep.items():
        if all(r is not None for (l2, d), r in results if l2 == lg and lo <= d < hi):
            state["an_from"][lg] = lo.isoformat()
    for lg in LEAGUES:
        if lg in AN_WEEKS:
            continue
        upto = fails.get(lg, today + timedelta(days=1)) - timedelta(days=1)
        if lg in cur or upto >= today - timedelta(days=backfill_days):
            new = min(upto, today).strftime("%Y-%m-%d")
            cur[lg] = max(cur[lg], new) if lg in cur else new   # (11/11 sweep: a failed run never walks the mark BACK -
            #   the next run starts 2 days before the mark, so a failure on its first day set the mark 3 days earlier
            #   every run: with the source down since 11/10 the four leagues walked from 11/9 back to 9/5 in 21 runs,
            #   12 more dead calls and ~5s more each run (55 calls / 5s -> 311 calls / 120s) with no end. The mark
            #   stays; the 2-day re-read picks the failed days up when the source answers again.)
    an_note()
    return filled, len(jobs) + len(weeks), sum(1 for _, r in results + wres if r is None)


def merge_live_logs(a, b):
    """Two copies of the live-bet log -> one with every bet in either (9/29: the watcher's saves to main failed for an
    hour and that night's live bets never reached the page). Per bet: a graded copy beats an ungraded one, else the
    fuller copy."""
    out = {"plays": dict((a or {}).get("plays") or {})}
    for pid, e in ((b or {}).get("plays") or {}).items():
        mine = out["plays"].get(pid)
        if mine is not None and mine.get("result") == "void":
            continue                                          # a void (the owner's call) always stands (10/2 audit)
        if mine is None or e.get("result") == "void" or (e.get("result") and not mine.get("result")) or \
                (bool(e.get("result")) == bool(mine.get("result")) and len(e) > len(mine)):
            out["plays"][pid] = e
    for k, v in ((a or {}).items()):
        if k != "plays":
            out[k] = v
    return out


def live_log_from_branch():
    """The live-bet log the watcher ships with every board push (the live-data branch), or {}."""
    import subprocess
    try:
        subprocess.run(["git", "fetch", "-q", "origin", "live-data"], capture_output=True, timeout=30)
        r = subprocess.run(["git", "show", "origin/live-data:live_log.json"], capture_output=True, text=True, timeout=30)
        return json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip() else {}
    except Exception:                                         # noqa: BLE001
        return {}


# 📈 LINE HISTORY (10/1, the owner: the engine has to KNOW early value, not guess): every upcoming game's moneyline,
# every run, saved when it changes - so the midweek price (what an early play would really get) is kept, and the
# early-price exam can grade on it instead of the stale summer "open" (data audit). data/sports/line_history/YYYY-MM.jsonl
LINE_HIST_DIR = os.path.join(DATA, "line_history")
LINE_HIST_DAYS = 10


def record_lines(games, now=None, path=None):
    """Append {"g": game id, "t": when, "h": home ml, "a": away ml, "sp": home spread} for every game starting in the next LINE_HIST_DAYS
    whose price changed since it was last saved. Returns how many rows were added."""
    now = now or datetime.now(timezone.utc)
    d = path or LINE_HIST_DIR
    os.makedirs(d, exist_ok=True)
    last_p = os.path.join(d, "last.json")
    try:
        with open(last_p) as f:
            last = json.load(f)
    except (OSError, ValueError):
        last = {}
    stamp, hi = now.strftime("%Y-%m-%dT%H:%MZ"), (now + timedelta(days=LINE_HIST_DAYS)).strftime("%Y-%m-%dT%H:%MZ")
    rows = []
    for g in games.values():
        if g.get("status") != "pre" or not (stamp < (g.get("start") or "") <= hi):
            continue
        h, a, sp = g.get("ml_home"), g.get("ml_away"), g.get("spread_home") or ""
        spo = [g.get("spread_home_odds") or "", g.get("spread_away_odds") or ""]   # (10/1 books study: the juice
        #                                   moves before the number - a shaded spread moved its way 66% of the time)
        if (h in (None, "") or a in (None, "")) and sp == "":
            continue
        cur = [str(h), str(a), str(sp), str(spo[0]), str(spo[1])]
        h1 = [g.get("h1_ml_home") or "", g.get("h1_ml_away") or ""]   # 📈 11/28 daily S1: the FIRST-HALF moneyline, kept
        #   from the run it first shows (the study: a college hoops dog the book's first-half price likes more than
        #   its full-game price says -1.7% on 5,403 against -11.1% on 6,904 - but the price is not in the file when
        #   the board posts (2 of 46 games at 10 AM), and nothing on file said WHEN it shows or what it was then)
        if "" not in h1:
            cur += [str(h1[0]), str(h1[1])]
        if last.get(g["id"]) == cur or (last.get(g["id"]) in ([str(h), str(a)], [str(h), str(a), str(sp)])
                                        and spo == ["", ""] and (sp == "" or len(last[g["id"]]) == 3)):
            continue
        last[g["id"]] = cur
        rows.append({"g": g["id"], "t": stamp, "s": g["start"], "h": h, "a": a, "sp": sp, "spo": spo})   # (10/1: the home
        #   spread too - the engine's read beats the TUESDAY NFL number, so the live play needs that number kept)
        if "" not in h1:
            rows[-1]["h1"] = h1
    if rows:
        with open(os.path.join(d, f"{stamp[:7]}.jsonl"), "a") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
    keep = (now - timedelta(days=2)).strftime("%Y-%m-%d")
    last = {k: v for k, v in last.items() if (games.get(k) or {}).get("start", "9999")[:10] >= keep}
    with open(last_p, "w") as f:
        json.dump(last, f)
    return len(rows)
