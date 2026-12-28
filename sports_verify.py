"""🔁 DOUBLE-CHECKED, EVERY SOURCE (11/23 - the owner: "I just want to make sure we're always getting the accurate
information across lines, injuries, everything, and double checking sources always").

What the 11/23 accuracy audit measured on the cards of 11/2-11/23 (results/studies/accuracy_1123/README.md):
  - every posted price was the number on our own line tape at the post minute (62 of 62 board moneylines, 13 of 13 early
    ones) - but the tape IS the source (ESPN's scoreboard, DraftKings' line), and not one posted price had a second
    source's number saved beside it;
  - every injury claim on a pro card stood on ESPN's injury feed alone.

This module is the second look. It never builds, changes, sizes or holds a pick - facts and flags only:

  PRICES   second(league, ...) reads the same games off a second plain source we already use - Action Network's
           consensus line (its v2 scoreboard, the page the odds history is built from), BetRivers' pregame list when
           Action Network gives nothing -
           and confirm() says whether the price a pick posts at is one the second source shows too (inside TOL points
           of win chance, the same number on a spread / a total). stamp() writes the answer on the leg ("price_2nd")
           the moment the pick posts: confirmed, NOT confirmed (the two numbers, loud in the run log), or "no second
           source lists it". A pick is never held for it (Live Plus Money keeps its own no-confirmed-price-no-bet rule).
  CLAIMS   claims(pk, leg, ...) lists every injury / starter / price claim a live card makes with how many sources back
           it; report() is the standing health line (tools/card_audit.py -> card_audit.json "double_check" ->
           tools/health.py): a claim two sources DISAGREE on, or a posted price a second source does not show, is a
           PROBLEM line that names the card; a claim only one source makes is named on the hourly line as
           single-sourced.

Every request goes out as the engine itself (sports_http.JSON_HDR). A source that refuses or answers empty goes quiet
and says so (source_status.json "actionnetwork_pregame"); it is never worked around, and no paid odds are pulled.
"""
import json
import re
import time
import urllib.request
from datetime import datetime, timedelta, timezone

import sports_data as sd
import sports_http as sh

ON = [True]                   # (tests turn it off - never a real request from a test; GET feeds a fixture instead)
GET = None                    # tests: a callable url -> payload
TOL = 0.03                    # a moneyline is "the same price" inside 3 points of win chance (-145 vs -135: 2 points)
TOL_JUICE = 0.04              # the juice on a spread / a total
TOL_LINE = 0.0                # the number itself on a spread / a total has to be the same number
TTL = 600                     # one second-source read per league at most every 10 minutes
_CACHE = {}                   # league -> (read at, {game id: row})
SRC_WORD = {"actionnetwork": "Action Network's consensus line", "betrivers": "BetRivers"}


def _get(url):
    if GET is not None:
        return GET(url)
    with urllib.request.urlopen(urllib.request.Request(url, headers=sh.JSON_HDR), timeout=12) as r:
        return json.load(r)


def _p(american):
    try:
        a = float(american)
    except (TypeError, ValueError):
        return None
    if a == 0:
        return None
    return 100 / (a + 100) if a > 0 else -a / (-a + 100)


def _t(iso):
    return datetime.strptime(str(iso)[:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)


def _match(games, league, rows, home_key, away_key, src, out):
    """Second-source rows -> our games (the same teams, the start inside 3 hours); the first source to list a game
    keeps it."""
    for r in rows or []:
        try:
            t = _t(r["start"])
        except (KeyError, ValueError, TypeError):
            continue
        for gid, g in games.items():
            if gid in out or g.get("league") != league or g.get("status") != "pre" or not g.get("start"):
                continue
            try:
                if abs((_t(g["start"]) - t).total_seconds()) > 3 * 3600:
                    continue
            except ValueError:
                continue
            if sd._same(g.get("home_name") or "", r.get(home_key) or "") and sd._same(g.get("away_name") or "", r.get(away_key) or ""):
                out[gid] = {**{k: r.get(k) for k in ("ml_home", "ml_away", "spread_home", "spread_home_odds",
                                                      "spread_away_odds", "total", "over_odds", "under_odds")}, "src": src}
                break
    return out


def second(league, games, now=None, days=None):
    """{game id: {"src", ml_home, ml_away, spread_home, spread_home_odds, spread_away_odds, total, over_odds,
    under_odds}} - a second plain source's CURRENT pregame line on each upcoming game of this league. {} when the reads
    are off or nobody answered (then nothing is confirmed, and the stamp says so)."""
    if not ON[0] and GET is None:
        _RAW.pop(league, None)
        return {}
    hit = _CACHE.get(league)
    if hit and time.time() - hit[0] < TTL and GET is None:
        return hit[1]
    now = now or datetime.now(timezone.utc)
    out = {}
    try:                                                     # 1. Action Network's consensus line (book 15)
        if league in sd.AN_WEEKS:
            urls = [sd.an_url(league, books=(sd.AN_CLOSE,))]                      # (football: the current week)
        else:
            days = days or sorted({(now - timedelta(hours=5) + timedelta(days=k)).strftime("%Y%m%d") for k in (0, 1)})
            urls = [sd.an_url(league, day=d, books=(sd.AN_CLOSE,)) for d in days]
        rows = []
        for u in urls:
            rows += sd.parse_an(_get(u))
        _match(games, league, rows, "home_full", "away_full", "actionnetwork", out)
        _RAW[league] = [("home_full", "away_full", "actionnetwork", rows)]   # (🔀 12/23: kept for by_team)
        sh.note("actionnetwork_pregame", bool(rows), n=len(rows),
                how="plain request (v2 scoreboard, the consensus line) - the second look at a posted price"
                    + ("" if rows else " - answered with no priced game"))
    except Exception as e:                                   # noqa: BLE001 - quiet, and it says so
        sh.note("actionnetwork_pregame", False, err=sh.err_text(e),
                how="plain request (v2 scoreboard, the consensus line) - the second look at a posted price")
    try:                                                     # 2. Action Network gave nothing for this league: BetRivers'
        if GET is None and not out:                          #    pregame list (moneylines) is the second look
            import sports_books
            br_ = sports_books.pregame(league)
            _match(games, league, br_, "home", "away", "betrivers", out)
            _RAW.setdefault(league, []).append(("home", "away", "betrivers", br_))
    except Exception:                                        # noqa: BLE001 (sports_books keeps its own status line)
        pass
    _CACHE[league] = (time.time(), out)
    return out


_RAW = {}                     # league -> [(home key, away key, source, rows)] of the last second() read (by_team)


def by_team(league, g, games=None, now=None):
    """🔀 12/23 (a game ESPN re-listed with the prices left in their slots): the second source's moneyline ON EACH TEAM
    of this game, whichever way round that source lists the two - {"home": american on g's home TEAM, "away": american
    on g's away TEAM, "src"} or None when no second source lists the two teams inside 3 hours of the start (or the
    reads are off). Names decide, never a slot. A plain request, the same read second() makes; games = the whole
    slate (None = only what the last second() read kept)."""
    try:
        if games is not None:                                # (the whole slate, or the 10-minute cache would hold one game)
            second(league, games, now)
        t0 = _t(g["start"])
    except Exception:                                        # noqa: BLE001 - quiet = nothing confirmed
        return None
    hn, an = g.get("home_name") or "", g.get("away_name") or ""
    for hk, ak, src, rows in _RAW.get(league) or []:
        for r in rows or []:
            try:
                if abs((t0 - _t(r["start"])).total_seconds()) > 3 * 3600:
                    continue
            except (KeyError, ValueError, TypeError):
                continue
            rh, ra = r.get(hk) or "", r.get(ak) or ""
            if sd._same(hn, rh) and sd._same(an, ra):
                h, a = r.get("ml_home"), r.get("ml_away")
            elif sd._same(hn, ra) and sd._same(an, rh):      # (the source has the two teams the other way round)
                h, a = r.get("ml_away"), r.get("ml_home")
            else:
                continue
            if _p(h) is None or _p(a) is None:
                continue
            return {"home": int(h), "away": int(a), "src": src}
    return None


def confirm(leg, row):
    """{"ok": True / False / None, "src", "odds", "line", "why"} - does the second source show the price this leg posts
    at? None = it doesn't list this game / this market (nothing to compare - never 'confirmed')."""
    if not row:
        return {"ok": None, "why": "no second source lists this game"}
    mk, side, src = leg.get("market") or "ml", leg.get("side"), row.get("src")
    mine = _p(leg.get("odds"))
    if mine is None:
        return {"ok": None, "why": "no price on the pick"}
    if mk == "ml" and side in ("home", "away"):
        theirs = row.get(f"ml_{side}")
        if _p(theirs) is None:
            return {"ok": None, "src": src, "why": "the second source has no moneyline on this game"}
        ok = abs(mine - _p(theirs)) <= TOL + 1e-9
        return {"ok": ok, "src": src, "odds": int(theirs),
                "why": "" if ok else f"posted {int(leg['odds']):+d}, {SRC_WORD.get(src, src)} has {int(theirs):+d}"}
    if mk == "spread" and side in ("home", "away"):
        ln, px = row.get("spread_home"), row.get(f"spread_{side}_odds")
        if ln is None or _p(px) is None or leg.get("line") is None:
            return {"ok": None, "src": src, "why": "the second source has no spread on this game"}
        ln = float(ln) if side == "home" else -float(ln)
        ok = abs(ln - float(leg["line"])) <= TOL_LINE + 1e-9 and abs(mine - _p(px)) <= TOL_JUICE + 1e-9
        return {"ok": ok, "src": src, "odds": int(px), "line": ln,
                "why": "" if ok else f"posted {float(leg['line']):+g} ({int(leg['odds']):+d}), "
                                     f"{SRC_WORD.get(src, src)} has {ln:+g} ({int(px):+d})"}
    if mk == "total" and side in ("over", "under"):
        ln, px = row.get("total"), row.get(f"{side}_odds")
        if ln is None or _p(px) is None or leg.get("line") is None:
            return {"ok": None, "src": src, "why": "the second source has no total on this game"}
        ok = abs(float(ln) - float(leg["line"])) <= TOL_LINE + 1e-9 and abs(mine - _p(px)) <= TOL_JUICE + 1e-9
        return {"ok": ok, "src": src, "odds": int(px), "line": float(ln),
                "why": "" if ok else f"posted {side} {float(leg['line']):g} ({int(leg['odds']):+d}), "
                                     f"{SRC_WORD.get(src, src)} has {float(ln):g} ({int(px):+d})"}
    return {"ok": None, "why": "a market the second look doesn't read"}


def stamp(leg, games, now=None, rows=None):
    """Write the second look on a leg as it posts (leg["price_2nd"]) and return it. Never raises, never holds a pick,
    never touches its price. rows: {league: second(...)} already read this run (one read per league)."""
    now = now or datetime.now(timezone.utc)
    try:
        lg = leg.get("league")
        if rows is not None and lg in rows:
            got = rows[lg]
        else:
            got = second(lg, games, now)
            if rows is not None:
                rows[lg] = got
        if not got and not ON[0] and GET is None:
            return None                                      # (the reads are off: nothing is claimed either way)
        res = confirm(leg, got.get(leg.get("game_id")))
    except Exception as e:                                   # noqa: BLE001
        res = {"ok": None, "why": f"the second look failed: {str(e)[:60]}"}
    res = {k: v for k, v in res.items() if v not in ("", None) or k == "ok"}
    res["at"] = now.strftime("%Y-%m-%dT%H:%MZ")
    leg["price_2nd"] = res
    return res


def words(leg):
    """The run log's line for a leg's second look ('' when confirmed)."""
    r = leg.get("price_2nd") or {}
    who = f"{leg.get('team')} {leg.get('odds')}"
    if r.get("ok") is True:
        return ""
    if r.get("ok") is False:
        return f"PRICE CHECK: {who} NOT confirmed by a second source - {r.get('why')}"
    return f"PRICE CHECK: {who} single-sourced - {r.get('why') or 'no second source'}"


# ---------------------------------------------------------------- the standing health line
PROBLEM_H = 6                 # an unconfirmed price is a PROBLEM line for this long after the post, then a note


def _fresh(at, now=None):
    try:
        return ((now or datetime.now(timezone.utc)) - _t(at)).total_seconds() <= PROBLEM_H * 3600
    except (ValueError, TypeError):
        return True
def claims(pk, leg, g=None, now=None):
    """Every injury / starter / price claim a live card makes, with what backs it:
    [{"what", "state": 'confirmed' / 'single' / 'disagree' / 'waiting' / 'unconfirmed', "why"}]."""
    out = []
    gday = leg.get("gameday") or {}
    src = leg.get("inj_src") or {}
    notes = {n.split(":")[0]: n for n in leg.get("src_notes") or []}

    def name(x):
        import sports_card_check as cc
        return (cc._card_names([x]) or [""])[0]
    stale = set(leg.get("stale") or [])
    for key in ("outs", "opp_outs"):
        for x in leg.get(key) or []:
            nm = name(x)
            if not nm or nm in stale:
                continue
            if gday.get(nm) == "inactive" or len(src.get(nm) or []) > 1:
                out.append({"what": f"{nm} out", "state": "confirmed", "why": ""})
            else:
                out.append({"what": f"{nm} out", "state": "single",
                            "why": "only " + (", ".join(sd.SRC_WORD.get(s, s) for s in src.get(nm) or [])
                                              or ("ESPN's injury feed" if leg.get("league") in sd.PRO else "one source"))
                                   + " says so"})
    for nm, c in (leg.get("rep_status") or {}).items():
        if c != "q" or nm in gday or nm in stale:
            continue
        out.append({"what": f"{nm} questionable", "state": "waiting",
                    "why": "no game-day word on him yet - the card says game-time, never out"})
    for nm, n in notes.items():
        out.append({"what": f"{nm}", "state": "disagree", "why": n.split(":", 1)[1].strip()})
    pr = leg.get("price_2nd")
    if pr is not None:
        if pr.get("ok") is True:
            out.append({"what": f"the price {leg.get('odds')}", "state": "confirmed", "why": ""})
        elif pr.get("ok") is False and _fresh(pr.get("at"), now):
            out.append({"what": f"the price {leg.get('odds')}", "state": "unconfirmed", "why": pr.get("why") or ""})
        elif pr.get("ok") is False:                          # (the check is the POST's - lines move after; hours later
            out.append({"what": f"the price {leg.get('odds')}", "state": "single",   # it is history, not a live problem)
                        "why": f"not confirmed at the post - {pr.get('why') or ''}"})
        else:
            out.append({"what": f"the price {leg.get('odds')}", "state": "single", "why": pr.get("why") or "no second source"})
    return out


# ---------------------------------------------------------------- 🧾 12/27: the card's who-plays words against the newest source
TRUTH = True                  # (False = the 11/23 report only)
STALE_MIN = 130               # a live card's injury words not re-read for this long = a PROBLEM (the hourly run + the
#                               live watcher both stamp leg["facts_at"]; two missed hours means the watch is down)
NEAR_H = 3                    # ... on a card whose game starts inside this many hours, or is on
_UPD = re.compile(r"^🔄 Update: (.+?) is (active|starting|playing|inactive|OUT now|out|off the injury report now|"
                  r"questionable now|not on the game-day roster)\b")
_IN, _GONE = ("active", "starting", "playing"), ("inactive", "not dressed")
_SAYS_IN = ("active", "starting", "playing")
_SAYS_OUT = ("inactive", "OUT now", "out", "not on the game-day roster")


def _name(x):
    import sports_card_check as cc
    return (cc._card_names([x]) or [""])[0]


def _report_now(leg, g, injuries):
    """{plain name: (shown name, 'out' / 'q')} for both teams off this run's injury report - None when the league's
    report didn't come back, or came back with nobody on it for either side (a hiccup is never 'everybody healthy')."""
    inj = (injuries or {}).get(leg.get("league"))
    if inj is None or not g:
        return None
    rows = [r for s_ in ("home", "away") for r in sd._team_rows(inj, g.get(s_), g.get(s_ + "_name"))]
    if not rows:
        return None
    out = {}
    for r in rows:
        c = sd.status_class(r[2])
        if r[0] and c:
            out[sd._plain(r[0])] = (r[0], c)
    return out


def _on(rep, name):
    """The report's word on a man ('' = he is not on it)."""
    for k, (shown, c) in (rep or {}).items():
        if sd._same_man(shown, name):
            return c
    return ""


def wrong_words(pk, leg, g, injuries=None, now=None):
    """🧾 12/27 THE BREAKDOWN TRUTH SWEEP (the owner: "My buddy says that Mike Evans is out. The engine says he's in"):
    every who-plays word a LIVE card shows - its who's-out lists, the men it added, each 🔄 Update line, each ⚠️ alert -
    against the newest source the engine holds: the game-day word (the inactives list / the box score - it outranks
    the report) and this run's injury report. [str] - each one a line the card is showing that the newest source says
    is WRONG, the man named; [] = every word agrees. It never changes a card."""
    if not TRUTH or not g or g.get("status") == "final":
        return []
    out = []
    gday = leg.get("gameday") or {}
    stale = set(leg.get("stale") or [])
    pre = g.get("status") == "pre"
    rep = _report_now(leg, g, injuries)
    said = {}                                               # man -> [(what the card says, the line)]
    for key in ("outs", "opp_outs", "absent", "added_outs"):
        for x in leg.get(key) or []:
            nm = _name(x) if key != "added_outs" else str(x)
            if nm and nm not in stale:
                said.setdefault(nm, []).append(("out", "the card's who's-out list"))
    for x in leg.get("fresh") or []:
        m = _UPD.match(str(x))
        if m:
            said.setdefault(m.group(1), []).append((m.group(2), str(x)))
    try:
        import sports_dashboard as dash
        alerts = dash.alerts_shown(leg)
    except Exception:                                        # noqa: BLE001
        alerts = list(leg.get("injury_alerts") or [])
    for a in alerts:
        nm = str(a).split(" (", 1)[0].split(" is ", 1)[0]
        t = str(a).lower()
        w = ("off the injury report now" if "off the injury report" in t else
             "out" if (" is now out" in t or "injured reserve" in t or "doubtful" in t) else
             "questionable now" if any(u in t for u in sd.UNSURE) else "")
        if nm and w:
            said.setdefault(nm, []).append((w, "⚠️ " + str(a).split(" — ")[0]))
    for nm, words in said.items():
        gd = next((w for k, w in gday.items() if k == nm or sd._same_man(k, nm)), None)
        on = _on(rep, nm) if rep is not None else None
        for w, line in words:
            if gd in _IN and w in _SAYS_OUT:
                out.append(f"{nm}: the card says {w} - the game-day read has him {gd} ({line})")
            elif gd in _GONE and w in _SAYS_IN + ("off the injury report now",):
                out.append(f"{nm}: the card says {w} - the game-day read has him {gd} ({line})")
            elif gd is None and pre and rep is not None:
                if w == "off the injury report now" and on:
                    out.append(f"{nm}: the card says off the injury report - the report has him "
                               f"{'out' if on == 'out' else 'questionable'} now ({line})")
                elif w in _SAYS_IN and on == "out":
                    out.append(f"{nm}: the card says {w} - the report has him out now ({line})")
                elif w in ("out", "OUT now") and line == "the card's who's-out list" and on == "q" \
                        and nm not in (leg.get("rep_status") or {}):
                    out.append(f"{nm}: the card lists him out - the report has him questionable now")
        kinds = {("in" if w in _SAYS_IN else "out" if w in _SAYS_OUT else w) for w, ln in words if ln.startswith(("🔄", "⚠️"))}
        if len(kinds) > 1:
            out.append(f"{nm}: two words on one man - " + " / ".join(sorted(str(k) for k in kinds)))
    # the watch itself: a card with men on it whose words have not been re-read
    try:
        now = now or datetime.now(timezone.utc)
        mins = (_t(g["start"]) - now).total_seconds() / 60
        watched = bool(said) or any(c == "q" for c in (leg.get("rep_status") or {}).values())
        if watched and mins <= NEAR_H * 60 and leg.get("facts_at"):
            age = (now - _t(leg["facts_at"])).total_seconds() / 60
            if age > STALE_MIN:
                out.append(f"the card's injury words were last re-read {int(age)} minutes ago ({leg['facts_at']}) - "
                           "the watch is behind")
    except Exception:                                        # noqa: BLE001
        pass
    return list(dict.fromkeys(out))


def report(picks, games, now=None, injuries=None):
    """The double-check report on the live cards (open picks whose games haven't ended):
    {"cards", "claims", "confirmed", "single": [...], "disagree": [...], "unconfirmed": [...], "waiting": [...]}."""
    rep = {"cards": 0, "claims": 0, "confirmed": 0, "single": [], "disagree": [], "unconfirmed": [], "waiting": [],
           "wrong": [], "quiet": []}
    try:                                                     # 🔁 12/28: a pro league with a live card whose second
        rep["quiet"] = quiet_second(picks, games, now)       # injury source did not answer - said, every hour
    except Exception:                                        # noqa: BLE001 - the audit never breaks a run
        pass
    for pk in picks or []:
        if pk.get("status") != "open":
            continue
        for leg in pk.get("legs") or []:
            g = (games or {}).get(leg.get("game_id"))
            if not g or g.get("status") == "final":
                continue
            rep["cards"] += 1
            for c in claims(pk, leg, g, now):
                rep["claims"] += 1
                if c["state"] == "confirmed":
                    rep["confirmed"] += 1
                else:
                    rep[c["state"]].append(f"{leg.get('team')} card ({pk.get('date')}): {c['what']} - {c['why']}"[:200])
            try:                                             # 🧾 12/27: a word the newest source says is wrong
                for w in wrong_words(pk, leg, g, injuries, now):
                    rep["wrong"].append(f"{leg.get('team')} card ({pk.get('date')}): {w}"[:260])
            except Exception as e:                           # noqa: BLE001 - the audit never breaks a run
                rep["wrong"].append(f"{leg.get('team')} card ({pk.get('date')}): the who-plays check broke - {str(e)[:60]}")
    return rep


def quiet_second(picks, games, now=None):
    """🔁 12/28 THE DEEP REBUILD: the pro leagues with a live card whose SECOND injury source (sports_data.PRO_PAGE)
    did not answer on its last read -> ["nba: <why>"]. [] before PRO_PAGE_FROM. The feed's word stands alone there -
    the board reads as before, and the bug check names the league until the page answers again."""
    today = ((now or datetime.now(timezone.utc)) - timedelta(hours=8)).date().isoformat()
    if not getattr(sd, "PRO_PAGE_FROM", None) or today < sd.PRO_PAGE_FROM:
        return []
    lgs = sorted({leg.get("league") for pk in picks or [] if pk.get("status") == "open" for leg in pk.get("legs") or []
                  if leg.get("league") in sd.PRO_PAGE and ((games or {}).get(leg.get("game_id")) or {}).get("status") != "final"})
    if not lgs:
        return []
    import sports_http as sh
    try:
        with open(sh.PATH) as f:
            seen = (json.load(f) or {}).get("sources") or {}
    except (OSError, ValueError):
        seen = {}
    seen = {**seen, **sh.SEEN}
    out = []
    for lg in lgs:
        row = seen.get(f"covers_{lg}")
        if not row:
            out.append(f"{lg}: never read")
        elif not row.get("ok"):
            out.append(f"{lg}: {row.get('err') or row.get('how') or 'no answer'} (last try {row.get('at')})"[:160])
    return out


def health_lines(rep):
    """(problems, ok) lines for the hourly health check from a report()."""
    probs, ok = [], []
    if not rep:
        return probs, ok
    for x in (rep.get("wrong") or [])[:8]:                   # 🧾 12/27: the card's word against the newest source
        probs.append(f"double check: WRONG WORD ON A LIVE CARD - {x}"[:300])
    for x in (rep.get("disagree") or [])[:6]:
        probs.append(f"double check: SOURCES DISAGREE - {x}"[:240])
    for x in (rep.get("quiet") or [])[:4]:                   # 🔁 12/28
        probs.append(f"double check: SECOND INJURY SOURCE QUIET - {x} - the feed's word stands alone on those cards"[:260])
    for x in (rep.get("unconfirmed") or [])[:6]:
        probs.append(f"double check: PRICE NOT CONFIRMED - {x}"[:240])
    n1, nw = len(rep.get("single") or []), len(rep.get("waiting") or [])
    line = (f"double check: {rep.get('claims', 0)} injury / starter / price claims on {rep.get('cards', 0)} live cards - "
            f"{rep.get('confirmed', 0)} confirmed by a second source, {n1} single-sourced, {nw} waiting on a game-day word")
    if n1:
        line += " · single: " + "; ".join((rep.get("single") or [])[:4])
    if nw:
        line += " · waiting: " + "; ".join((rep.get("waiting") or [])[:4])
    ok.append(line[:600])
    return probs, ok
