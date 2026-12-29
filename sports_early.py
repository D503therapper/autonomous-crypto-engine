"""⏰ EARLY VALUE PLAYS - get it before the line moves (the owner, 9/30: "this is what the sharps do - get in early on
these lines for the value").

The 9/30 night studies (tools/): the engine's own read spots the right underdogs BEFORE the market does - the money
followed its 8+ point dogs 73-79% of the time - but the value is only in the EARLY price (the engine retrained on
seasons before 7/2024 only, graded on the two since: NFL own +4..8 dogs +11%, own +8 +20%; NHL own +8 +10%, at the
morning price; at game-time prices the same dogs lose). So these don't wait for the 8 AM board:

Every engine run (hourly), every upcoming game with a line (the NFL a week out, the NHL the night before):
  - a +100 .. +280 moneyline dog in a league that passed the exam (EARLY),
  - the engine's OWN read (its model, not the market blend) EARLY[league]+ points over the price right now,
  - the money hasn't already moved it: the price is still within MOVED_MAX cents of the opening line,
  - not a trap spot (sports_dogs), no key player out on its side, the game 2+ hours away,
goes up right then at that price, with a push to everybody. Graded at the posted price, its own record (never ours).
Posted = final (the owner's rule: a posted pick is never changed).
"""
import re
import sports_owner_lingo
import json
import os
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import sports_data as sd
import sports_intl
import sports_model as sm

PT = ZoneInfo("America/Los_Angeles")
PATH = os.path.join(sd.DATA, "early.json")
EXAM_PATH = os.path.join(sd.DATA, "early_exam.json")
PARAMS_PATH = os.path.join(sd.DATA, "early_params.json")   # the engine retrained on recent seasons (a week's cache)
ON = True                               # the owner OK'd it 9/30 (the box, the game-day box, the ping)
PINGS = False                           # the owner, 10/4: "no need to send notifications anymore for early value plays"
#                                         (was on since 10/1: one ping each once the dashboard showed it - tools/early_ping.py)
LEARN_Y = 3                             # the engine for these learns on the last 3 seasons only: the owner's call
                                        # (9/30: "the sports have changed"), and the exam agreed - NBA and college
                                        # football only pass it learning recent, the NFL passes both ways
LEAGUES = ("nfl", "ncaaf", "nba", "ncaab", "nhl", "mlb")   # every sport takes the exam, 3 times a day
BANDS = ((0.04, 0.08, 100, 280), (0.08, 1.0, 100, 280),   # (how far the engine's own read beats the early price,
         (0.08, 0.12, 100, 149))                          #  the dog's price range): +4..8, +8 or more, and short dogs
                                                          # +100..+149 at +8..12 (9/30, with who's pitching / in net:
                                                          # MLB 4 of 4 seasons +11.5%, NHL 3 of 3 +7.4%)
PASS_N, PASS_SEASON_N, PASS_ROI = 60, 20, 0.02   # a band passes: 60+ dogs, 20+ in each exam season, +2% in EACH
EARLY = {}                              # 10/1: nothing until an exam on bettable prices passes (the 9/30 NFL / NBA
#                                         passes were graded at the NFL's summer look-ahead opens - see bettable())
DOG_MIN, DOG_MAX = 100, 280
MOVED_MAX = 15                          # cents the price may have already moved toward the dog since the open
LEAD_H = 2                              # the game at least this many hours away
AHEAD_D = 8                             # look this many days ahead (the NFL posts a week out)



def _poss(name):
    """A team's possessive the way people write it: "Mavericks' defense", "Denver's defense" (11/15: "Mavericks's")."""
    name = str(name or "")
    return name + ("'" if name.endswith("s") else "'s")

def load(path=None):
    try:
        with open(path or PATH) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"picks": []}


NEVER_PULL_AT = "2026-11-16T22:45"   # 📌 ONCE A PLAY IS POSTED, IT STAYS (the owner, 11/16, on the open Minnesota +114 2u:
#   "don't pull Minnesota because we're not pulling plays anymore. Once a play is posted, it stays. Otherwise, we look
#   like some clowns."). This replaces his 10/17 "an early play a Fable audit says should come off gets pulled without
#   asking". No code path pulls an early play: a check may stop a play BEFORE it posts, a posted row's words may update
#   (key_out, the card), the play itself - side, price, units - stays and is graded. The pulls made before this hour
#   (UTC) stay pulled (the "pulled" list; repost_ok still reads it); a pull stamped later is ignored everywhere.


def keep_posted(st, before):
    """📌 The 11/16 rule's net at the save: every posted early play in `before` (the file as it stands) that `st` no
    longer carries - and that was not pulled before NEVER_PULL_AT - goes back in, as it was. -> the rows put back."""
    key = lambda p: (str(p.get("game_id")), p.get("market") or "ml", str(p.get("side")), p.get("posted"))   # noqa: E731
    have = {key(p) for p in st.get("picks") or []}
    old = {key(x) for x in (st.get("pulled") or []) + ((before or {}).get("pulled") or [])
           if isinstance(x, dict) and str(x.get("pulled_at") or x.get("pulled") or "")[:16] < NEVER_PULL_AT}
    back = [p for p in (before or {}).get("picks") or []
            if isinstance(p, dict) and p.get("posted") and key(p) not in have and key(p) not in old]
    if back:
        st.setdefault("picks", []).extend(back)
        st["picks"].sort(key=lambda p: (p.get("posted") or "", str(p.get("game_id"))))
        for p in back:
            print(f"📌 EARLY PLAY KEPT: {p.get('team')} {p.get('odds')} was missing from the save - once a play is "
                  "posted, it stays (the owner, 11/16)", flush=True)
    return back


def save(st, path=None):
    path = path or PATH
    try:                                                     # 📌 11/16: a posted play is never saved off the board
        with open(path) as f:
            keep_posted(st, json.load(f))
    except (OSError, ValueError, TypeError, AttributeError):
        pass
    with open(path + ".tmp", "w") as f:
        json.dump(st, f, indent=1)
    os.replace(path + ".tmp", path)


def _t(s):
    return datetime.strptime(str(s)[:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)


def _int(x):
    try:
        return int(float(x))
    except (TypeError, ValueError):
        return None


def band(b):
    """(lo, hi, min price, max price) - older 2-number bands cover every dog +100..+280."""
    b = tuple(b)
    return b if len(b) == 4 else (b[0], b[1], DOG_MIN, DOG_MAX)


def band_name(b):
    lo, hi, omin, omax = band(b)
    return (f"+{round(lo * 100)}{'..' + str(round(hi * 100)) if hi < 1 else '+'}"
            + ("" if (omin, omax) == (DOG_MIN, DOG_MAX) else f" (+{omin}..+{omax} dogs)"))


def passed(path=None):
    """league -> the bands that passed the latest early-price exam."""
    try:
        with open(path or EXAM_PATH) as f:
            ex = json.load(f)
        return {lg: [tuple(b) for b in v["passed"]] for lg, v in ex["leagues"].items() if v.get("passed")}
    except (OSError, ValueError, KeyError, TypeError):
        return dict(EARLY)


_RECENT = {}


def recent_params(games, now=None, leagues=None):
    """The engine retrained on the last LEARN_Y seasons only (cached in early.json for a week: a retrain is slow)."""
    now = now or datetime.now(timezone.utc)
    leagues = leagues or list(passed())
    try:                                                 # (its own file: post() saves early.json after this and
        with open(PARAMS_PATH) as f:                     #  would drop the cache - it retrained every hour, 9/30)
            st = json.load(f)
    except (OSError, ValueError):
        st = {}
    cache = st.get("params") or {}
    fresh = st.get("tuned") and now - _t(st["tuned"]) < timedelta(days=7)
    if fresh and all(lg in cache for lg in leagues):
        return {lg: cache[lg] for lg in leagues}
    since = (now - timedelta(days=365 * LEARN_Y)).strftime("%Y-%m-%d")
    recent = {k: g for k, g in games.items() if g.get("start", "") >= since}
    for lg in leagues:
        p = sm.tune(recent, lg)
        if p:
            cache[lg] = p
    st["params"], st["tuned"] = cache, now.strftime("%Y-%m-%dT%H:%MZ")
    with open(PARAMS_PATH, "w") as f:
        json.dump(st, f)
    return {lg: cache[lg] for lg in leagues if lg in cache}


def _dec(o):
    return 1 + (o / 100 if o > 0 else 100 / -o)


def exam(games, now=None, leagues=LEAGUES, path=None):
    """THE EARLY-PRICE EXAM (runs with the studies, 3x a day). Retrain on the LEARN_Y seasons before the last two, then
    on those two it never saw: every +100..+280 dog, at the EARLY price (the open) and at game time, by how far the
    engine's own read beat that price. A band goes live only if it made PASS_ROI+ in EACH of the two seasons."""
    now = now or datetime.now(timezone.utc)
    y = now.year if now.month >= 7 else now.year - 1
    split, mid = f"{y - 2}-07-01", f"{y - 1}-07-01"
    learn = {k: g for k, g in games.items() if f"{y - 2 - LEARN_Y}-07-01" <= g.get("start", "") < split}
    if not sm.KEY_EDGE:                                  # who's pitching / in net / at QB (form from earlier starts only):
        try:                                             # the live scan has it, so the exam has to grade with it too
            import sports_players as sp
            sm.KEY_EDGE = sp.key_edges(games, sp.load())
        except Exception as e:                           # noqa: BLE001
            print(f"   early exam: no starters ({str(e)[:60]})")
    out = {}
    for lg in leagues:
        p = sm.tune(learn, lg)
        if not p or "w" not in p:
            continue
        _, played = sm.replay(sm.finals(games, lg), p["k"], p["hfa"], lg)
        rows = {}
        for g, f, *_ in played:
            if g["start"] < split:
                continue
            try:
                hs, as_ = float(g["home_score"]), float(g["away_score"])
            except (KeyError, ValueError):
                continue
            oh, oa, ch, ca = (_int(g.get(k)) for k in ("ml_home_open", "ml_away_open", "ml_home", "ml_away"))
            if hs == as_ or None in (oh, oa, ch, ca) or (oh, oa) == (ch, ca):
                continue                                 # no real early price
            own = sm.own_p(p, f)
            for price, (a, b) in (("early", (oh, oa)), ("game time", (ch, ca))):
                pa, pb = 1 / _dec(a), 1 / _dec(b)
                mk = pa / (pa + pb)
                for o, won, ow, m, c in ((a, hs > as_, own, mk, ch), (b, as_ > hs, 1 - own, 1 - mk, ca)):
                    if not DOG_MIN <= o <= DOG_MAX:
                        continue
                    if price == "early" and not bettable(o, c):
                        continue                         # 10/1 audit: the live scan never posts once the price has
                        #                                  run MOVED_MAX+ toward the dog - and the NFL's "open" is often
                        #                                  the summer look-ahead line (Ravens opened -250, closed +265),
                        #                                  a price nobody can bet a week out. Grading at it made the NFL
                        #                                  look +57% on exactly those dogs (-23% on the rest).
                    for b in BANDS:
                        lo, hi, omin, omax = b
                        if lo <= ow - m < hi and omin <= o <= omax:
                            rows.setdefault((price, b), []).append((g["start"] >= mid, won, _dec(o)))
        roi = lambda b: round(sum((d - 1) if w else -1 for _, w, d in b) / len(b), 4) if b else None
        res, ok = {}, []
        for (price, bd), b in sorted(rows.items()):
            s1, s2 = [r for r in b if not r[0]], [r for r in b if r[0]]
            res[f"{price} {band_name(bd)}"] = {
                "dogs": len(b), "won": round(sum(r[1] for r in b) / len(b), 3), "money": roi(b),
                "season1": [len(s1), roi(s1)], "season2": [len(s2), roi(s2)]}
            if price == "early" and len(b) >= PASS_N and min(len(s1), len(s2)) >= PASS_SEASON_N \
                    and roi(s1) >= PASS_ROI and roi(s2) >= PASS_ROI:
                ok.append(list(bd))
        out[lg] = {"bands": res, "passed": ok}
    ex = {"at": now.strftime("%Y-%m-%dT%H:%MZ"), "learned_on": [f"{y - 2 - LEARN_Y}-07", split[:7]],
          "exam": [split[:7], now.strftime("%Y-%m")], "leagues": out,
          "proven": [f"{lg} {band_name(b)}" for lg, v in out.items() for b in v["passed"]]}
    if path is not False:
        with open(path or EXAM_PATH, "w") as f:
            json.dump(ex, f, indent=1)
    return ex


def study(games):
    return exam(games)


def bettable(open_ml, close_ml):
    """Could the live scan have posted this dog at its open? Only if the price hadn't run MOVED_MAX+ cents toward it -
    the exam grades the same dogs the scan would take (10/1: the NFL's summer look-ahead opens made it look +57%)."""
    return moved_toward(open_ml, close_ml) <= MOVED_MAX


def moved_toward(open_ml, now_ml):
    """How many cents the dog's price has come in since the open (+ = toward the dog). 0 when there's no real open."""
    if open_ml is None or now_ml is None or open_ml == now_ml:
        return 0
    return open_ml - now_ml                          # +160 -> +140 = 20 cents toward the dog


def exam_band_ok(bands_lg, own, odds, mkt, open_odds=None, opp_open=None):
    """Is this dog in a PROVEN exam band - at the price now AND at the EARLY price the exam graded (the open)?
    10/17: the exam grades every dog by how far the read beat its OPEN price, but the scan posted by the gap at the price
    NOW - Tennessee +270 (10/16) read 15 points UNDER its +100 open (the band only opened once the market ran to +270),
    San Diego St +245 read 8.7 over its +260 open (the +8+ band, which FAILED the exam) and slid into +4..8 as the price
    came in. Blind 2024-26 (the exam's own walk-forward): the dogs in +4..8 at the close but NOT at the open ran -6.3%
    on 41 (the 37 the market had moved away from: -2.8%); the exam's own 60 ran +7.4% at the open, +19.6% at the close.
    The scan posts what the exam proved. No open on record = the price now is the early price."""
    gap = own - mkt
    if not any(lo <= gap < hi and omin <= odds <= omax for lo, hi, omin, omax in map(band, bands_lg)):
        return False
    if open_odds is None or opp_open is None:
        return True
    a, b = _imp(open_odds), _imp(opp_open)
    gap_o = own - a / (a + b)
    return any(lo <= gap_o < hi and omin <= open_odds <= omax for lo, hi, omin, omax in map(band, bands_lg))


def scan(games, model, now=None, injuries=None, trap=None):
    """-> the NEW early value dogs right now (not yet posted), each {game_id, league, side, team, opp, odds, open,
    own, mkt, gap, start}."""
    now = now or datetime.now(timezone.utc)
    bands = passed()
    model = {"params": {**(model.get("params") or {}), **{lg: p for lg, p in recent_params(games, now).items()}}}
    elo = sm.ratings(games, model)
    out = []
    cfin = None
    for g in games.values():
        lg = g.get("league")
        if lg not in bands or g.get("status") != "pre" or (g.get("stype") or "?") not in sd.REAL:
            continue
        try:
            start = _t(g["start"])
        except (KeyError, ValueError):
            continue
        if start < now + timedelta(hours=LEAD_H) or start > now + timedelta(days=AHEAD_D):
            continue
        if start.astimezone(PT).date() <= now.astimezone(PT).date():
            continue                                 # game day is the daily board's, never "early" (9/30: the Kings
            #                                          went up at 5 PM for a 7 PM game - the owner: "that's not early")
        mkt = sm.market_p(g)
        if mkt is None:
            continue
        params = (model.get("params") or {}).get(lg) or sm.default_params(lg)
        if "w" not in params:
            continue
        f = elo[lg].features(g)
        if f.get("known", 0) < 3:
            continue
        if lg == "ncaaf":                            # (10/17) a college team whose games we don't all hold gets no
            if cfin is None:                         # early play (CLAUDE.md: seen_all) - the spots checked, the exam
                cfin = [x for x in games.values() if x.get("league") == "ncaaf" and x.get("status") == "final"
                        and (x.get("stype") or "?") in sd.REAL and _t(x["start"]) < now]   # scan never did
            import sports_breakdown_v24 as v24
            if not (v24.seen_all(cfin, g["home"], start, lg) and v24.seen_all(cfin, g["away"], start, lg)):
                continue
        own = sm.own_p(params, f)                    # the engine's OWN read (the model the exam graded)
        inj = (injuries or {}).get(lg)
        for side, o_mkt, o_own in (("home", mkt, own), ("away", 1 - mkt, 1 - own)):
            other = "away" if side == "home" else "home"
            odds = _int(g.get(f"ml_{side}"))
            if odds is None or not DOG_MIN <= odds <= DOG_MAX:
                continue
            gap = o_own - o_mkt
            if not exam_band_ok(bands[lg], o_own, odds, o_mkt, _int(g.get(f"ml_{side}_open")), _int(g.get(f"ml_{other}_open"))):
                continue                             # in a proven band now AND at the early price the exam graded
            if lg == "mlb" and not (g.get("sp_home") and g.get("sp_away")):
                continue                             # baseball: both starting pitchers announced, or no read at all
            if moved_toward(_int(g.get(f"ml_{side}_open")), odds) > MOVED_MAX:
                continue                             # the money already took the value
            if injuries is not None and inj is None:
                continue                             # (11/4 audit: the feed down = UNKNOWN - the check below skipped)
            if inj is not None and not sd.covered(inj, lg, g[side], g[f"{side}_name"]):
                continue                             # (10/3 sweep) no injury data on this team = unknown, never a play
            if inj and sd.team_key_out(inj, g[side], g[f"{side}_name"], lg, maybe=True):
                continue                             # a key player out on OUR side: the ratings can't see it
            if inj and sd.team_unsure(inj, g[side], g[f"{side}_name"], lg, maybe=True):
                continue                             # ...or QUESTIONABLE (the owner, 9/30: the good early price is only
                                                     # good because the book's guessing he plays - then he's ruled out)
            if trap and trap(lg, odds, side == "home"):
                continue
            out.append({"game_id": g["id"], "league": lg, "side": side, "team": g[f"{side}_name"],
                        "opp": g[f"{other}_name"], "odds": odds, "opp_odds": _int(g.get(f"ml_{other}")), "sp": g.get(f"sp_{side}") or None, "open": _int(g.get(f"ml_{side}_open")),
                        "own": round(o_own, 4), "mkt": round(o_mkt, 4), "gap": round(gap, 4), "start": g["start"]})
    return out


BOOK_LEAGUES = ("nfl", "ncaaf", "nba", "nhl", "mlb", "ncaab")


def with_book_lines(games, st, now, fetch=None):
    """The owner (9/30): 'as soon as the lines come out, that's when we need to see them - some books have lines before
    others.' A book's line (BetRivers posts football a week out) fills any upcoming game ESPN has no price for yet, and
    the FIRST price any of our books ever showed is kept as that game's open. Returns a copy - the stored games and
    the main board never see these."""
    if fetch is None:
        import sports_books
        fetch = sports_books.pregame
    seen = st.setdefault("first_seen", {})
    out = dict(games)
    for lg in [x for x in BOOK_LEAGUES if x in passed()]:
        try:
            rows = fetch(lg)
        except Exception as e:                           # noqa: BLE001 - a book down never breaks the scan
            print(f"   early lines {lg}: {str(e)[:60]}")
            continue
        for r in rows:
            try:
                t = datetime.strptime(r["start"][:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
            except (KeyError, ValueError):
                continue
            for gid, g in games.items():
                if g.get("league") != lg or g.get("status") != "pre" or not g.get("start"):
                    continue
                if abs((_t(g["start"]) - t).total_seconds()) > 3 * 3600 or not sd._same(g["home_name"], r["home"]) \
                        or not sd._same(g["away_name"], r["away"]):
                    continue
                seen.setdefault(gid, {"ml_home": r["ml_home"], "ml_away": r["ml_away"], "src": r.get("src", "book"),
                                      "at": now.strftime("%Y-%m-%dT%H:%MZ")})
                g2 = dict(g)
                if str(g.get("ml_home", "")) == "":          # ESPN hasn't priced it yet: the book's line is the line
                    g2.update(ml_home=str(r["ml_home"]), ml_away=str(r["ml_away"]))
                if str(g.get("ml_home_open", "")) == "":     # the first line any book showed = the open
                    g2.update(ml_home_open=str(seen[gid]["ml_home"]), ml_away_open=str(seen[gid]["ml_away"]))
                out[gid] = g2
                break
    return out


PULL_COOL_H = 12        # hours after a pull before the same game can post again (only if it clears the whole bar again)


def repost_ok(p, now):
    """A pulled play may post again: PULL_COOL_H hours after its pull (pulled_at), and only through a fresh scan."""
    at = p.get("pulled_at") or p.get("pulled")
    if not isinstance(at, str):
        return False
    try:
        t = datetime.strptime(at[:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
    except ValueError:
        return False
    return (now - t).total_seconds() >= PULL_COOL_H * 3600


def early_ok(c, games, injuries, now):
    """🔎 11/4 AUDIT: an early play passes the same pre-post input check as every board pick (sports.pick_checks - the
    game not started, a fresh book price, the injury data covering both teams, every college game held, never a non-D1
    school, its starting QB not questionable / out unseen). A fail never posts; it's logged."""
    import sports
    tot = c.get("market") == "total"
    odds = c.get("odds")
    leg = {"league": c.get("league"), "game_id": c.get("game_id"), "side": c.get("side"), "team": c.get("team"),
           "market": "total" if tot else "ml", "odds": odds, "dec": sd.decimal(odds) if odds else None,
           "p": c.get("own") if c.get("own") is not None else 0.5, "p_market": c.get("mkt") if c.get("mkt") is not None else 0.5,
           "reasons": [], "waiting": []}
    try:
        chk = sports.pick_checks({"kind": "early", "legs": [leg]}, games, injuries, now, unit=True)
    except Exception as e:                                   # noqa: BLE001
        chk = [("checker", "fail", str(e)[:80])]
    bad = [f"{n} - {w}" for n, r, w in chk if r == "fail"]
    q = qb_unsettled(c, games)
    if q:
        bad.append(q)
    if bad:
        print(f"   early play held by the pick check: {c.get('team')} {odds}: {'; '.join(bad)}", flush=True)
    return not bad


QB_EARLY_FROM = "2026-11-19"   # 🏈 11/19 (the owner on the Wyoming +245 early play - posted 11/16, its QB Tyler Hughes ruled
#   out 11/19: "if these two cost us money we can't let this happen again"): the QB was ALREADY unsettled when it went up
#   - Hughes threw 9 passes on 11/8 and sat 11/15 (Landon Sims started). A football early side whose quarterback changed
#   in its last QB_EARLY_GAMES games (sports_absences.qb_changed - the 🔍 gap play's rule: those dogs -12.0% on 73 vs
#   +9.2% on 202) never posts early: the week's news can't be read off a QB room in flux. Posts from this UTC day.
QB_EARLY_GAMES = 2


def qb_unsettled(c, games, now=None):
    """'' or why the early football side's quarterback is unsettled (changed in its last QB_EARLY_GAMES games)."""
    if c.get("league") not in ("nfl", "ncaaf") or c.get("market") == "total" or c.get("side") not in ("home", "away"):
        return ""
    if (now or datetime.now(timezone.utc)).strftime("%Y-%m-%d") < QB_EARLY_FROM:
        return ""
    g = (games or {}).get(c.get("game_id")) or {}
    team, start = g.get(c["side"]), g.get("start") or c.get("start")
    if not team or not start:
        return ""
    try:
        import sports_absences
        q = sports_absences.qb_changed(games, c["league"], team, start, last=QB_EARLY_GAMES)
    except Exception:                                        # noqa: BLE001 - unknown: the old rule
        return ""
    if q and q.get("changed"):
        return f"qb unsettled - the quarterback changed in the last {QB_EARLY_GAMES} games ({' -> '.join(q.get('names') or [])})"
    return ""


ONE_VOICE_FROM = "2026-11-12"            # 🗣️ ONE VOICE (the owner, 11/11: "I don't want the algorithm to confuse itself" - the
#   Grizzlies +146 opening-line play read 45.8% on its own model while the 8 AM board's read on the same side was 36.5%
#   against the 40.8% the price needs: two engine opinions on one game). For games from this Pacific day, EVERY early
#   moneyline play (the football spots, the 🏀 opening-line play, the exam scan) posts only when the engine's MAIN read
#   for that side - the board's own row for the game (sports.candidates -> sports.read_of: a dog's weighed read, the
#   weighed read, else the own read), held against the price we'd bet - is NOT under what that price needs. The early
#   model can add weight; it never overrides a main read that's fighting it. No main read for the side = no early play
#   (unknown is never fine). The 🌍 under / ⛰️ over take no side of a game and keep their own studied rules.
#   THE TEST (results/studies/early_1111/s11_one_voice.py - the board's blind replay rows 2023-26): the opening-line
#   play walk-forward, 333 nights: the main read agrees 34 -> 20-14 +59.3% (z vs the price +2.9, both halves up); it
#   fights 299 -> 147-152 +7.3% (z of the ROI 1.1; first half +9.7%, second +2.6%; the dogs' second half -11.4%) - flat,
#   not a loser, so the gate costs a pile that ran about even to get one opinion a game. Football spot dogs under the
#   live bar: the NFL fought 52 -> +10.2% (z 0.5), college fought 136 -> -9.4%; live, fought 9-9 / agreed 5-6.


def main_read(c, games, model, injuries, now, cache=None):
    """🗣️ -> (the main read, what our price needs) for an early play's side, from the board's own row for that game on
    its Pacific day - or None when the board holds no read on it (or it's a total)."""
    if c.get("market") == "total" or c.get("side") not in ("home", "away") or not c.get("odds"):
        return None
    import sports
    r = main_row(c, games, model, injuries, now, cache)
    if r is not None:
        rd = sports.read_of(r)
        if rd is not None:
            return rd, 1.0 / sd.decimal(c["odds"])
    return None


def main_row(c, games, model, injuries, now, cache=None):
    """The board's own moneyline row for an early play's side on its Pacific day (sports.candidates) - or None."""
    import sports
    try:
        day = _t(c["start"]).astimezone(PT).date()
    except (KeyError, ValueError):
        return None
    cache = cache if cache is not None else {}
    if day not in cache:
        try:
            cache[day] = sports.relist_hold(sports.candidates(games, model, now, day, injuries), games, now)   # (🔀 12/23:
            #   a game ESPN re-listed with the prices left in their slots has no main read until a second source confirms)
        except Exception as e:                               # noqa: BLE001 - no read is a hold, never a crash
            print(f"   one voice: the board's read failed for {day}: {str(e)[:80]}", flush=True)
            cache[day] = []
    for r in cache[day]:
        if r.get("game_id") == c["game_id"] and r.get("side") == c["side"] and r.get("market") == "ml":
            return r
    return None


EXAM_1116_FROM = "2026-11-16"            # 🧪 11/15 FABLE FULL ENGINE AUDIT (results/studies/audit_1115/ s1 / s2): THE EXAM-SCAN
#   PLAY'S GATE (scan() - an early dog with no "spot": the raw ratings read 4-8 points over the early price, the one band
#   of 18 the exam passes). Its SIZE is the 11/15 sizing study's (EXAM_FLAT_FROM / EXAM_FLAT_UNITS below - ½u flat, the
#   same finding from both runs: no dose in the Kelly size). THE GATE: its only check against the board was ONE VOICE,
#   and for a college home dog that read is the close + the old football fit's home-dog tilt (Minnesota +114: the board's
#   47.1% against the 46.7% the price needs - the whole 0.4 is that tilt; its dog score's study part is -4.0, the angles
#   AGAINST it). Walked forward 2018-26 (each season's read learned on the three before it): at the EARLY price (opens on
#   file 2023-26) the band went 41-65 -0.4% on 106, 2 of 4 seasons, this season 8-21 -26.6%, a random 106 dogs as good
#   385 times in 2,000. Joined to the 11/14 football replay board: the band's dogs whose HONEST weighed read (sports.
#   weighed_dog_beats - the no-vig price + the dog score's study part, over the price we pay) clears went 16-16 +29.6%
#   on 32 at the early price (3 of 4 seasons) / 42-49 +22.4% on 91 at the close (7 of 9); the rest 23-48 -18.3% on 71 /
#   80-143 -3.6% on 223 - the same split the 11/12 daily studies found on the board's football dogs (and it carries the
#   home dog: the home dog that fails it 8-24 -35.8% / 38-74 -11.7%). FROM THIS DATE'S POSTS (the same clock as the size)
#   a FOOTBALL exam dog posts only when the board's row for the side passes the honest weighed check at the price we'd
#   bet (the board's own 11/14 football dog rule, on the one path that walked past it), and every exam play carries a
#   line (exam_words). "9999" = the old scan.


EXAM_OFF_FROM = "2026-12-23"             # ⏸️ 12/22 - THE FULL ENGINE AUDIT (results/studies/audit_1222/A_record): THE EXAM-SCAN
#   PLAY IS PAUSED for posts from this UTC day. Every one of its graded plays with a close closed WORSE than we paid
#   (3 of 3, -3.4 points of win chance on average, worth -12.8% at the no-vig close); it has never beaten a close; its
#   own replay at the open was -0.4% on 106 (11/15) and the read it stands on - the raw own read over the price - is the
#   leak the audit names first. The spots, the 🏀 opening-line play and the totals are untouched. None = on again (the
#   owner's call: it needs a version that beats a close first).


def exam_off(c, now=None):
    """⏸️ Is this an exam-scan play (no spot, a side) the 12/22 audit pauses - a post on / after EXAM_OFF_FROM?"""
    if c.get("spot") or c.get("market") == "total" or not EXAM_OFF_FROM:
        return False
    return (now or datetime.now(timezone.utc)).strftime("%Y-%m-%d") >= EXAM_OFF_FROM


def exam_1116(now=None, posted=None):
    """🧪 Is this post under the 11/15 audit's exam-scan rules (posted on / after EXAM_1116_FROM - read like
    EXAM_FLAT_FROM, off the post's own stamp)?"""
    try:
        s = posted or (now or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%MZ")
        return bool(EXAM_1116_FROM) and str(s) >= EXAM_1116_FROM
    except (TypeError, ValueError):
        return False


EXAM_READS = ("🧠 {t} at {pr}: the dog angles back it.",        # (11/19, the owner: never our number against the line
              "🧠 {t} at {pr} - every dog angle we grade likes it.",   #  makers' - the read sentence says the pick and why)
              "🧠 We got in early on {t} at {pr}: the dog angles say so.")


def exam_words(c, games, now):
    """🧪 11/15 audit: an exam-scan play went up with NO line under it (Minnesota +114 2u read "Minnesota ML +114 vs
    Northwestern" and nothing else - the box only wrote a why for the spots). From EXAM_1116_FROM it carries one: the
    read in words (it only posts when the read AND the study angles beat the price) + both teams' last games with the
    scores. A fact we can't see = no fact, never a guess."""
    o = c.get("odds") or 0
    pr = f"+{o}" if o > 0 else str(o)
    read = EXAM_READS[sum(map(ord, str(c.get("game_id", "")))) % len(EXAM_READS)].format(t=c.get("team", ""), pr=pr)
    said = []
    try:
        import sports_breakdown_v24 as v24
        g = games[c["game_id"]]
        sched = _schedule(games)
        pro = c.get("league") in ("nfl", "nba", "mlb", "nhl")
        for side in (c["side"], "away" if c["side"] == "home" else "home"):
            p = _prev(sched, c["league"], g[side], g["start"])
            if not p or p.get("status") != "final" or (_t(g["start"]) - _t(p["start"])).days > 21:
                continue
            won = v24._line(p, g[side]).startswith("W")      # 👍 11/18 (cards_1118): the line under an early pick argues
            if won != (side == c["side"]):                   #  for us - OUR last game only when we won it, THEIRS only
                continue                                     #  when they lost it ("Minnesota is off a 42-14 loss" under
            #                                                   a Minnesota pick was a knock on our own side)
            said.append(f"{g[side + '_name']} {'are' if pro else 'is'} off a {v24._said(p, g[side], pro)} {ago(p['start'], now)}")
    except Exception:                                        # noqa: BLE001 - no fact, never a crash or a guess
        said = []
    c["why"] = read + (" " + said[0] + "." if said else "")
    if len(said) > 1:
        c["facts"] = [said[1] + "."]
    return c


def exam_honest(c, games, model, injuries, now, cache=None):
    """🧪 11/15: may this exam-scan dog post? Before EXAM_1116_FROM, a spot play and a non-football dog: yes (their own
    rules). A football exam dog: only when the board's row for the side has its HONEST weighed read over the price we'd
    bet (sports.weighed_dog_beats). No row = no play."""
    if c.get("spot") or c.get("market") == "total" or c.get("league") not in ("nfl", "ncaaf") or not exam_1116(now):
        return True
    import sports
    r = main_row(c, games, model, injuries, now, cache)
    ok = False
    if r is not None and c.get("odds"):
        try:
            ok = bool(sports.weighed_dog_beats({**r, "dec": sd.decimal(c["odds"])}))
        except Exception as e:                               # noqa: BLE001 - unknown is a hold, never a crash
            print(f"   exam scan: the honest check failed on {c.get('team')}: {str(e)[:80]}", flush=True)
    c["honest"] = ok
    if not ok:
        print(f"   exam scan: {c.get('team')} {c.get('odds')} - the raw read likes it, the studies don't beat the price "
              f"- no early play", flush=True)
    return ok


CORE_SAID = set()                                    # (game, spot) the core rule's log line was printed for - once a process


def core_off(c):
    """🎯 (12/27 THE PROFIT OVERHAUL) '' or why an early SIDE play is off: the board's own rule (sports.core_off - a
    football side, an NBA moneyline dog, a game on / after sports.CORE_FROM). A total never; the college hoops
    night-before stack play (a hoops spread) is not football and is never touched."""
    try:
        import sports
        return sports.core_off(c)
    except Exception:                                # noqa: BLE001 - a check that can't run stops nothing
        return ""


def one_voice(c, games, model, injuries, now, cache=None):
    """🗣️ May this early play post? True for a total and for a game before ONE_VOICE_FROM (the old rule); else only
    when the main read is at or over what the price needs. Stamps the play with the two numbers (c['main'],
    c['main_need']) so the card and the record carry one opinion."""
    if c.get("market") == "total":
        return True
    try:
        if _pt_day_of(_t(c["start"])) < ONE_VOICE_FROM:
            return True
    except (KeyError, ValueError):
        return True
    mr = main_read(c, games, model, injuries, now, cache)
    if mr is None:
        print(f"   one voice: no main read on {c.get('team')} {c.get('odds')} - no early play", flush=True)
        return False
    c["main"], c["main_need"] = round(mr[0], 4), round(mr[1], 4)
    if mr[0] + 1e-9 < mr[1]:
        print(f"   one voice: the main read fights {c.get('team')} {c.get('odds')} ({mr[0] * 100:.1f}% vs the "
              f"{mr[1] * 100:.1f}% the price needs) - no early play", flush=True)
        return False
    return True


def post(games, model, now=None, injuries=None, trap=None, path=None, ping=None, lines=None):
    """Scan, post the new ones (once per game), grade the finished ones. Returns the new posts."""
    now = now or datetime.now(timezone.utc)
    st = load(path)
    if not ON:
        return []
    games = with_book_lines(games, st, now, lines)
    have = {p["game_id"] for p in st["picks"] if p.get("market") != "total"} \
        | {p.get("game_id") for p in st.get("pulled") or [] if not repost_ok(p, now)}
    #   (the owner, 10/15: "if a game is pulled it can't be re-posted - I do not like that! Shit changes." A pulled play
    #   comes back if it clears the WHOLE bar again on a fresh scan, once PULL_COOL_H hours have passed since the pull -
    #   so a pull the owner just made isn't undone by the next hourly run. Was: never comes back - 10/2 audit.)
    have_tot = {p["game_id"] for p in st["picks"] if p.get("market") == "total"}   # (10/5 sweep: the 🌍 under is its
    new = []                                         # own bet on the total - a side play on the same game never blocks it, nor it them)
    voice = {}                                       # 🗣️ the board's rows by Pacific day, built once a run when needed
    for c in scan(games, model, now, injuries, trap):
        if c["game_id"] in have:
            continue                                 # one early dog per game, posted = final
        if spot_off(c.get("spot"), c.get("start")) or spot_quit(st, c.get("spot")):
            continue                                 # ⏸️ a paused spot (the owner, 10/14) / a quit one never posts
        if core_off(c):
            continue                                 # 🎯 12/27 THE PROFIT OVERHAUL: off the board = off the early box
        if not early_ok(c, games, injuries, now):
            continue
        if not one_voice(c, games, model, injuries, now, voice):
            continue                                 # 🗣️ 11/11: the engine's main read fights it - one opinion a game
        if not exam_honest(c, games, model, injuries, now, voice):
            continue                                 # 🧪 11/15: a football exam dog needs the honest weighed read too
        if exam_off(c, now):
            print(f"   exam scan: {c.get('team')} {c.get('odds')} - the exam-scan play is paused (the 12/22 audit)", flush=True)
            continue                                 # ⏸️ 12/22 FULL AUDIT: the exam-scan play is paused
        if exam_1116(now) and not c.get("spot"):
            exam_words(c, games, now)                # (11/15: it says why - the read in words + both last games)
        c.update(posted=now.strftime("%Y-%m-%dT%H:%MZ"), result=None)
        g = games.get(c["game_id"]) or {}
        inj = (injuries or {}).get(c["league"])
        if inj is not None:                          # already out at post (priced in): the watch only flags NEW outs
            c["out_at_post"] = [r[0] for r in sd.team_key_out(inj, g.get(c["side"]), c["team"], c["league"])]
        st["picks"].append(c)
        have.add(c["game_id"])
        new.append(c)
        if ping and not st.get("launched"):          # 🚨 the one-time breakthrough ping - with the FIRST real play
            st["launched"] = now.strftime("%Y-%m-%dT%H:%MZ")   # (the owner, 9/30: "send it when the first play posts")
            try:
                ping(None)
            except Exception as e:                   # noqa: BLE001
                print(f"   launch ping failed: {str(e)[:60]}")
        if ping:
            try:
                ping(c)
            except Exception as e:                   # noqa: BLE001 - an alert never breaks the engine
                print(f"   early dog ping failed: {str(e)[:60]}")
    try:                                                     # 🧪 the six spots (the owner, 10/1)
        elo = None

        def own_of(g, side):
            nonlocal elo
            p_ = (model.get("params") or {}).get(g["league"]) or sm.default_params(g["league"])
            if "w" not in p_:
                return None
            elo = elo or sm.ratings(games, model)
            f = elo[g["league"]].features(g)
            if f.get("known", 0) < 3:
                return None
            o = sm.own_p(p_, {**f, "inj": 0.0, "key": 0.0, "weather": 0.0, "cold": 0.0})   # Tuesday-known only
            return o if side == "home" else 1 - o
        ws_ = week_start(now)
        room = 10 ** 6 if SPOT_MAX_WEEK is None else SPOT_MAX_WEEK - sum(
            1 for p in st.get("picks", []) if p.get("spot") and p.get("posted") and _t(p["posted"]) >= ws_)
        for c in pick_spots(spot_scan(games, now, injuries, own_of), st, now, have) + \
                min_one(games, st, now, injuries, own_of, have) + nba_open_scan(games, st, now, injuries, have):
            if c["game_id"] in have or spot_off(c.get("spot"), c.get("start")) or spot_quit(st, c.get("spot")):
                continue                                     # (10/26: a paused spot never posts on this path either)
            if core_off(c):                                  # 🎯 12/27 daily: THE SPOTS' OWN PATH asks the core rule too -
                if (c["game_id"], c.get("spot")) not in CORE_SAID:   # the overhaul put it on the exam scan's loop only,
                    CORE_SAID.add((c["game_id"], c.get("spot")))     # and the football spots (the bye dog, the Monday
                    print(f"   🎯 the core board: {c.get('team')} {c.get('odds')} ({c.get('spot')}) - "   # night dog,
                          f"{core_off(c)} - no early play", flush=True)   # East-West) and the NBA opening-line dog post
                continue                                     # HERE: the 12/28 dry run had Texans +182 (Monday night,
            #                                                  1/4) at the pre-post check with nobody asking
            if room <= 0:
                break                                        # (10/1 audit: never past 2 a week, both paths together)
            if not early_ok(c, games, injuries, now):
                continue
            if not one_voice(c, games, model, injuries, now, voice):
                continue                                     # 🗣️ 11/11: one engine, one opinion a game
            room -= 1
            c.update(posted=now.strftime("%Y-%m-%dT%H:%MZ"), result=None)
            st["picks"].append(pick_wording(c, st))
            have.add(c["game_id"])
            new.append(c)
            if ping:                                         # (10/2 audit: the spots - the only football path -
                try:                                         #  never pinged; the Jaguars went up silent)
                    ping(c)
                except Exception as e:                       # noqa: BLE001
                    print(f"   early spot ping failed: {str(e)[:60]}")
    except Exception as e:                                   # noqa: BLE001 - the spots never break the engine
        print(f"   early spots failed: {str(e)[:120]}")
    try:                                                     # 🌍 the Europe morning NFL under (the owner, 10/4)
        for c in euro_unders(games, st, now):
            if c["game_id"] in have_tot or not early_ok(c, games, injuries, now):
                continue
            st["picks"].append(c)
            have_tot.add(c["game_id"])
            new.append(c)
    except Exception as e:                                   # noqa: BLE001 - never breaks the engine
        print(f"   europe under failed: {str(e)[:120]}")
    try:                                                     # ⛰️ the college hoops over at altitude (11/3 deep study)
        for c in alt_overs(games, st, now):
            if c["game_id"] in have_tot or not early_ok(c, games, injuries, now):
                continue
            st["picks"].append(c)
            have_tot.add(c["game_id"])
            new.append(c)
    except Exception as e:                                   # noqa: BLE001 - never breaks the engine
        print(f"   altitude over failed: {str(e)[:120]}")
    try:                                                     # 🏀 the NBA over when the main men sit (11/12, 15 studies)
        import sports_nba_out
        for c in sports_nba_out.candidates(games, st, now, (injuries or {}).get("nba")):
            if c["game_id"] in have_tot or spot_off("nba_out_over", c.get("start")) or not early_ok(c, games, injuries, now):
                continue
            st["picks"].append(c)
            have_tot.add(c["game_id"])
            new.append(c)
    except Exception as e:                                   # noqa: BLE001 - never breaks the engine
        print(f"   nba out over failed: {str(e)[:120]}")
    try:                                                     # 🌙 12/22 FULL AUDIT: the spread stack play, the night before
        for c in stack_night(games, model, injuries, st, now, voice):
            st["picks"].append(c)
            have.add(c["game_id"])
            new.append(c)
        stack_night_8am(st, games, now)                      # (its judge: the number we took against the 8 AM number)
    except Exception as e:                                   # noqa: BLE001 - never breaks the engine
        print(f"   night-before stack failed: {str(e)[:120]}")
    for c in new:
        stamp_units(c)                                       # (10/25 sweep: the posted size, frozen)
    try:                                                     # 🔁 11/23 DOUBLE-CHECKED, EVERY SOURCE: each new play's
        import sports_verify                                 # price looked up on a second plain source and stamped
        rows_, at_ = {}, now.strftime("%Y-%m-%dT%H:%MZ")     # (price_2nd) - flagged in the log, never a play held
        for c in st["picks"]:
            if c.get("posted") == at_ and not c.get("result") and "price_2nd" not in c:
                if sports_verify.stamp(c, games, now, rows_) is not None and sports_verify.words(c):
                    print(sports_verify.words(c), flush=True)
    except Exception as e:                                   # noqa: BLE001 - the second look never blocks a play
        print(f"   early price check failed: {str(e)[:60]}")
    watch(st, games, injuries, now)
    try:
        sync_starts(st, games)                               # 🕐 11/19: a moved game moves its row
        heal(st)                                             # 🩹 11/19: a saved row's wording slip is fixed once
    except Exception as e:                                   # noqa: BLE001 - never breaks the engine
        print(f"   early heal failed: {str(e)[:80]}")
    if grade(st, games, now):                                # 📈 11/11: a play graded this run - the early plays' own
        say = line_record_say(line_record(st, games))        # record against the close goes in the log
        if say:
            print("   " + say, flush=True)
    save(st, path)
    return new


def euro_quit(st):
    """The quit rule: 15+ graded and under 50% = no more posts."""
    w, l_, _ = spot_record(st).get("euro_under", (0, 0, 0.0))
    return w + l_ >= EURO_QUIT[0] and w / (w + l_) < EURO_QUIT[1]


def euro_unders(games, st, now):
    """🌍 THE EUROPE MORNING NFL UNDER - ½u, its own record (the owner, 10/4: "we can't wait years to prove anything -
    the books will catch up by then ... half unit with the quit rule, build it"). Every NFL game in Europe kicking off
    before noon ET (sports_intl.fits): the UNDER at the number the night before (from EURO_FROM_PT the day before the
    game, PT) - the 10/4 study: 17-9 under since 2018 in those games (SPORTS_FINDINGS). A live test the owner OK'd on a
    small sample, not a proven edge; under 50% after 15 = it's off (EURO_QUIT)."""
    import sports_intl
    if euro_quit(st):
        return []
    out = []
    for g in games.values():
        if not sports_intl.fits(g) or g.get("status") != "pre":
            continue
        tot, odds = sports_intl._f(g.get("total")), _int(g.get("under_odds")) or -110
        if tot is None or odds < -150:
            continue                                         # (no number yet / the -150 rule)
        st_ = _t(g["start"])
        eve = datetime.combine((st_.astimezone(PT) - timedelta(days=1)).date(), datetime.min.time(),
                               tzinfo=PT).replace(hour=EURO_FROM_PT)
        if not eve <= now < st_ or now.astimezone(PT).date() >= st_.astimezone(PT).date():
            continue                                         # the night before only - never game day
        w, l_, _ = spot_record(st).get("euro_under", (0, 0, 0.0))
        city = g.get("city") or g.get("country") or "Europe"
        out.append({"game_id": g["id"], "league": "nfl", "market": "total", "side": "under", "line": tot,
                    "team": f"Under {tot:g}", "opp": f"{g.get('away_name')} @ {g.get('home_name')}", "odds": odds,
                    "start": g["start"], "spot": "euro_under", "spots": ["euro_under"], "fades": [],
                    "why": f"🌍 {city}, {st_.astimezone(PT):%-I:%M %p} PT kickoff. NFL games in Europe that start "
                           f"this early went 17-9 to the under since 2018"
                           + (f" - {w}-{l_} since we started betting it." if w > l_ else "."),
                    "posted": now.strftime("%Y-%m-%dT%H:%MZ"), "result": None})
    return out


def alt_quit(st):
    """The judge: ALT_OVER_QUIT[0]+ graded and the ROI on the units risked under ALT_OVER_QUIT[1] = no more posts."""
    w, l_, u = spot_record(st).get("alt_over", (0, 0, 0.0))
    n = w + l_
    risk = sum(units(p) for p in st.get("picks", []) if p.get("spot") == "alt_over" and p.get("result") in ("won", "lost"))
    return n >= ALT_OVER_QUIT[0] and risk > 0 and u / risk < ALT_OVER_QUIT[1]      # (11/12: the units really risked -
    #                                                                                 the plays are ½u and 1u now)


def _hoops_season(start):
    y, m = int(str(start)[:4]), int(str(start)[5:7])
    return y if m >= 8 else y - 1


def scoring_avgs(games, league, season, before):
    """{team key: (points for a game, points against a game, games)} - this season's finals that tipped before `before`
    (any venue, any opponent: the read the 11/3 study used)."""
    acc = {}
    for g in games.values():
        if g.get("league") != league or g.get("status") != "final" or (g.get("stype") or "2") not in sd.REAL:
            continue
        if _hoops_season(g.get("start") or "") != season or _t(g["start"]) >= before:
            continue
        try:
            hs, as_ = float(g["home_score"]), float(g["away_score"])
        except (KeyError, TypeError, ValueError):
            continue
        for t, f, a in ((g.get("home"), hs, as_), (g.get("away"), as_, hs)):
            r = acc.setdefault(t, [0.0, 0.0, 0])
            r[0] += f; r[1] += a; r[2] += 1
    return {t: (r[0] / r[2], r[1] / r[2], r[2]) for t, r in acc.items() if r[2]}


def alt_read(av, g):
    """⛰️ The points read for a college hoops game at altitude (the 11/3 deep study, s4c): both teams' season scoring
    (home for + away against + away for + home against) / 2, plus ALT_READ_ADJ (the plain read's -1.0 + the altitude
    bump +2.5, both fit on 2018-22 only). av = scoring_avgs(...). None = a team under ALT_MIN_GAMES finals this season
    (no read, no play)."""
    h, a = av.get(g.get("home")), av.get(g.get("away"))
    if not h or not a or h[2] < ALT_MIN_GAMES or a[2] < ALT_MIN_GAMES:
        return None
    return (h[0] + a[1] + a[0] + h[1]) / 2 + ALT_READ_ADJ


def alt_overs(games, st, now):
    """⛰️ THE COLLEGE HOOPS OVER AT ALTITUDE - ½u, its own record (the 11/3 deep study "where basketball books are weak";
    the owner's 10/30 rule: the best findings go in). College totals don't carry the thin air: at a home floor 1,220 m+
    (4,000 ft - Air Force, Wyoming, Colorado, Colorado St, New Mexico, BYU, Utah, Utah St, Nevada, N Arizona, Weber St,
    N Colorado, Montana St, Idaho St, Southern Utah...) games score +4.0 points over both teams' own season norms (every
    final 2016-26, no prices) while the closing total carries only about 1.5 of it. Never one factor: the play needs the
    WHOLE points read (both teams' season scoring + the altitude) ALT_OVER_GAP+ over the total - then the over went
    445-318 (58.3%, +11.1%) at the close 2018-26, 5 of 5 train seasons and 3 of 3 held out up (1+ / 3+ the same).
    Neutral sites never count; both teams need ALT_MIN_GAMES finals. Posted the night before (from EURO_FROM_PT PT the
    day before - never game day), the over at the number then, -150 rule. Judged at ALT_OVER_QUIT[0]: under -5% = off."""
    if alt_quit(st):
        return []
    out, avs, avs2 = [], {}, {}
    for g in games.values():
        if g.get("league") != "ncaab" or g.get("status") != "pre" or (g.get("stype") or "2") != "2":
            continue
        if alt_1111(g):                                      # ⛰️ 11/11: 4,600 ft+, the read not fighting, from the
            c = alt_over_1111(games, g, st, now, avs2)       # first number (alt_over_1111)
            if c:
                out.append(c)
            continue
        if str(g.get("neutral") or "0") in ("1", "True", "true") or (sm._num(g.get("elev")) or 0) < ALT_OVER_M:
            continue
        tot, odds = sm._num(g.get("total")), _int(g.get("over_odds")) or -110
        if tot is None or odds < -150:
            continue
        st_ = _t(g["start"])
        eve = datetime.combine((st_.astimezone(PT) - timedelta(days=1)).date(), datetime.min.time(),
                               tzinfo=PT).replace(hour=EURO_FROM_PT)
        if not eve <= now < st_ or now.astimezone(PT).date() >= st_.astimezone(PT).date():
            continue                                         # the night before only - never game day
        s = _hoops_season(g["start"])
        if s not in avs:                                     # (one pass over the finals a season, through now)
            avs[s] = scoring_avgs(games, "ncaab", s, now)
        read = alt_read(avs[s], g)
        if read is None or read - tot < ALT_OVER_GAP:
            continue
        w, l_, _ = spot_record(st).get("alt_over", (0, 0, 0.0))
        feet = round((sm._num(g.get("elev")) or 0) * 3.281 / 100) * 100
        out.append({"game_id": g["id"], "league": "ncaab", "market": "total", "side": "over", "line": tot,
                    "team": f"Over {tot:g}", "opp": f"{g.get('away_name')} @ {g.get('home_name')}", "odds": odds,
                    "start": g["start"], "spot": "alt_over", "spots": ["alt_over"], "fades": [], "read": round(read, 1),
                    "why": f"⛰️ {g.get('home_name')} plays about {feet:,} feet up - the thin air adds points. "
                           f"College games 4,000+ feet up with our read 2+ over the total went 445-318 to the over "
                           f"since 2018"
                           + (f" - {w}-{l_} since we started betting it." if w > l_ else "."),
                    "posted": now.strftime("%Y-%m-%dT%H:%MZ"), "result": None})
    return out


def alt_1111(g):
    """Is this game under the 11/11 altitude rule? (its Pacific game day is ALT_1111_FROM or later)"""
    try:
        return bool(ALT_1111_FROM) and _t(g["start"]).astimezone(PT).date().isoformat() >= ALT_1111_FROM
    except (KeyError, TypeError, ValueError):
        return False


def alt_early_read(now_av, prev_av, g):
    """The plain points read (no altitude bump) for the 11/11 rule: (home for + away against + away for + home
    against) / 2 on this season's finals; a team under ALT_MIN_GAMES finals gets last season's scoring for the games
    it's short ((n x this season + (5 - n) x last season) / 5 - last season alone before its first game). None = a
    short team with under ALT_EARLY_PREV finals last season (no read - the engine never leans on what it can't see)."""
    def side(t):
        cur, prev = now_av.get(t), prev_av.get(t)
        if cur and cur[2] >= ALT_MIN_GAMES:
            return cur[0], cur[1]
        if not prev or prev[2] < ALT_EARLY_PREV:
            return None
        k = cur[2] if cur else 0
        f, a = (cur[0] * k, cur[1] * k) if cur else (0.0, 0.0)
        return ((f + (ALT_MIN_GAMES - k) * prev[0]) / ALT_MIN_GAMES, (a + (ALT_MIN_GAMES - k) * prev[1]) / ALT_MIN_GAMES)
    h, a = side(g.get("home")), side(g.get("away"))
    if not h or not a:
        return None
    return (h[0] + a[1] + a[0] + h[1]) / 2


def _alt_last(games, team, season, before, league="ncaab"):
    """A team's last final this season before `before` - 'Wyoming beat Idaho St 82-73 last time out' - or ''."""
    best = None
    for x in games.values():
        if x.get("league") != league or x.get("status") != "final" or team not in (x.get("home"), x.get("away")):
            continue
        if _hoops_season(x.get("start") or "") != season or _t(x["start"]) >= before:
            continue
        if best is None or x["start"] > best["start"]:
            best = x
    if not best:
        return ""
    try:
        hs, as_ = int(float(best["home_score"])), int(float(best["away_score"]))
    except (KeyError, TypeError, ValueError):
        return ""
    home = best.get("home") == team
    me, opp = (best.get("home_name"), best.get("away_name")) if home else (best.get("away_name"), best.get("home_name"))
    ms, os_ = (hs, as_) if home else (as_, hs)
    if not me or not opp or ms == os_:
        return ""
    return f"{me} {'beat' if ms > os_ else 'lost to'} {opp} {max(ms, os_)}-{min(ms, os_)} last time out ({ms + os_} points)"


def _alt_side(now_av, prev_av, t):
    """(points for, points against, games this season, filled from last season?) - the same blend alt_early_read uses."""
    cur, prev = now_av.get(t), (prev_av or {}).get(t)
    if cur and cur[2] >= ALT_MIN_GAMES:
        return cur[0], cur[1], cur[2], False
    if not prev or prev[2] < ALT_EARLY_PREV:
        return None
    k = cur[2] if cur else 0
    f, a = (cur[0] * k, cur[1] * k) if cur else (0.0, 0.0)
    return ((f + (ALT_MIN_GAMES - k) * prev[0]) / ALT_MIN_GAMES, (a + (ALT_MIN_GAMES - k) * prev[1]) / ALT_MIN_GAMES, k, True)


def alt_facts(games, g, now_av, read, tot, feet, st, now, prev_av=None):
    """⛰️ The card's fact lines for an altitude over (the owner: never vague, every line a number or a name; never a
    win %, never the line moving). 11/14 (the owner: "it says this team averages this, and the other team averages that.
    Neither team averages what that over is"): the card says what the bet is about in ONE projection - what each team
    should score against the other's defense, the same blend the read uses (last season filling in for a team under 5
    games, said so), the total that adds up to, and the thin air on top; a last game shows only when it went over this
    number (a 124-point game argues the under)."""
    s = _hoops_season(g["start"])
    out = [f"⛰️ {g.get('home_name')}'s floor sits about {feet:,} feet up"]
    hn, an = g.get("home_name"), g.get("away_name")
    h, a = _alt_side(now_av, prev_av, g.get("home")), _alt_side(now_av, prev_av, g.get("away"))
    #   (11/19, the owner: "we can't say that we're better at pricing the lines than the fucking line makers" - no scoring
    #    projection against the number; the thin air, how much it adds, a last game over it and the record say it)
    out.append("Games this high run about 4 points over both teams' norms")   # (11/19: never what the books do or do not have in the number)
    for side in ("home", "away"):
        ln = _alt_last(games, g.get(side), s, now)
        m = re.search(r"\((\d+) points\)$", ln or "")
        if ln and m and float(m.group(1)) > tot:             # (only a last game that went over this number)
            out.append(ln)
    w, l_, _ = spot_record(st).get("alt_over", (0, 0, 0.0))
    out.append(f"Overs on college floors 4,600+ feet up are {ALT_REC} since 2018"
               + (f", {w}-{l_} since we started betting it" if w > l_ else ""))
    out.append(f"Good to {tot + ALT_GOOD_TO:g} - don't take it past that, or worse than {ALT_MAX_PRICE}")
    return out


POST_LEAD_MIN = 35   # 🕐 11/18 (the owner: "It didn't post before the game" - the Hornets / Lakers over was decided 7:34 PM PT,
#   reached the page 7:46, tip 8:00): a game-day play is made 35+ minutes before the start or not at all - a run takes about
#   12 minutes to reach the page, and people need time to bet it (sports.MIN_LEAD_MIN is the board's twin)


def alt_over_1111(games, g, st, now, avs=None):
    """⛰️ THE 11/11 ALTITUDE OVER (the over/under studies - the owner's brother's engine's best spot, re-tested on our
    closes): a college regular-season game on a home floor ALT_HI_M+ (4,600 ft; never a neutral site), the OVER, ½u, its
    own record (SPOTS 'alt_over' - the 11/3 play's record and its judge-at-50 carry on). Never one factor: the plain
    points read (alt_early_read - last season filling in before a team has 5 finals) may sit at most ALT_FIGHT under the
    total, which is also the total limit - a number that has run past read + 3 is no bet. Price no worse than
    ALT_MAX_PRICE. Posted the moment a number shows, any time before the Pacific game day (the tape: the number shows
    about a day ahead and climbs 1.3 points overnight) - game day too since 11/12 (ALT_GAME_DAY - the one early total that may),
    never a game that started. None = no play."""
    avs = {} if avs is None else avs
    if str(g.get("neutral") or "0") in ("1", "True", "true") or (sm._num(g.get("elev")) or 0) < ALT_HI_M:
        return None
    tot, odds = sm._num(g.get("total")), _int(g.get("over_odds")) or -110
    if tot is None or odds < ALT_MAX_PRICE:
        return None
    st_ = _t(g["start"])
    if not now < st_ - timedelta(minutes=POST_LEAD_MIN):
        return None                                          # never a game that started - nor one about to (11/18)
    if now.astimezone(PT).date() >= st_.astimezone(PT).date() and not ALT_GAME_DAY:
        return None                                          # never game day (the owner's early-play rule)
    s = _hoops_season(g["start"])
    for k in (s, s - 1):
        if k not in avs:                                     # (one pass over the finals a season)
            avs[k] = scoring_avgs(games, "ncaab", k, now)
    read = alt_early_read(avs[s], avs[s - 1], g)
    if read is None or read - tot < -ALT_FIGHT:
        return None                                          # no read / the read is fighting the over (the total limit)
    feet = round((sm._num(g.get("elev")) or 0) * 3.281 / 100) * 100
    facts = alt_facts(games, g, avs[s], read, tot, feet, st, now, prev_av=avs[s - 1])
    return {"game_id": g["id"], "league": "ncaab", "market": "total", "side": "over", "line": tot,
            "team": f"Over {tot:g}", "opp": f"{g.get('away_name')} @ {g.get('home_name')}", "odds": odds,
            "start": g["start"], "spot": "alt_over", "spots": ["alt_over"], "fades": [], "read": round(read, 1),
            "rule": "1111", "good_to": tot + ALT_GOOD_TO, "facts": facts[1:],
            "why": f"{facts[0]}, and college overs 4,600+ feet up are {ALT_REC} since 2018.",
            "posted": now.strftime("%Y-%m-%dT%H:%MZ"), "result": None}


WATCH_STATUS = ("pre", "live", "in")     # 🚑 11/18 (Victor: "It gives out plays hella early but we don't even know injuries
#   yet"; the owner: "These bugs are unacceptable"): a posted early play's key men are watched EVERY run until the game
#   ENDS (sports.WATCH_STATUS - the board's rule), not only until the kickoff
KEY_RANK = {None: 0, "questionable": 1, "out": 2}


def _report_class(status):
    s = str(status or "").lower()
    if any(x in s for x in sd.SHORT_TERM + sd.LONG_OUT):
        return "out"
    return "questionable" if any(x in s for x in sd.UNSURE) else None


def key_men_now(g, side, league, inj, games=None):
    """🚑 Our side's KEY men who are on the injury report right now: {name: (pos, "out" | "questionable")}.
    Football: the verified starting quarterback (sd.team_key_out / team_unsure - a backup is never one) and the box
    scores' lead ball carrier and top two pass catchers (sports_absences.key_players - the men the absence penalty
    weighs). The NBA: a top-3 scorer or a verified starter (sports.nba_key_man, the 10/28 definition). Hockey: the
    starting goalie. Baseball: the team's best bats. Unknown is never key - a man we can't place is never named."""
    name = g.get(f"{side}_name") or ""
    out = {}
    try:
        for r in sd.team_key_out(inj, g.get(side), name, league):
            out[r[0]] = (r[1], "out")
        for r in sd.team_unsure(inj, g.get(side), name, league):
            out.setdefault(r[0], (r[1], "questionable"))
    except Exception:                                        # noqa: BLE001 - unknown stays unknown
        pass
    rows = sd._team_rows(inj, g.get(side), name)
    if league in ("nfl", "ncaaf"):
        try:
            import sports_absences
            kp = sports_absences.key_players(games or {}, league, g.get(side), g.get("start") or "9") or {}
            pool = {sports_absences._nm(x) for x in [kp.get("rb")] + list(kp.get("wr") or []) if x}
            for r in rows:
                c = _report_class(r[2])
                if c and r[0] not in out and r[1] != "QB" and sports_absences.match(r[0], pool):
                    out[r[0]] = (r[1], c)
        except Exception:                                    # noqa: BLE001
            pass
    elif league == "nba":
        try:
            import sports
            for r in rows:
                s_ = str(r[2] or "").lower()
                c = _report_class(r[2])
                if c and not (c == "out" and "season" in s_) and sports.nba_key_man(g, side, r[0]):
                    out[r[0]] = (r[1], c)
        except Exception:                                    # noqa: BLE001
            pass
    return out


def open_leagues(st=None):
    """The leagues of the open early SIDE plays - the run pulls their injury reports so the watch can read them."""
    st = st if st is not None else load()
    return {p.get("league") for p in st.get("picks") or [] if not p.get("result") and p.get("market") != "total"} - {None}


def _second_lists(g, name):
    """🔁 12/28: does a source other than the feed still list this man for either team (sports.second_still_lists)?"""
    try:
        import sports as _s
        return bool(g) and _s.second_still_lists(g, name)
    except Exception:                                        # noqa: BLE001 - can't tell = the old answer
        return False


def watch(st, games, injuries, now=None):
    """🚑 THE EARLY CARD KEEPS UP WITH THE INJURY NEWS (11/18 - Victor: "It gives out plays hella early but we don't even
    know injuries yet"). An early play posts days before the week's injury reports, so every run until its game ENDS
    (WATCH_STATUS) our side's key men (key_men_now) are read against the report:
      - a key man OUT or QUESTIONABLE now who wasn't when we posted (p['key_at_post'] - that was in the price) goes on
        p['key_news'] {name: {st, pos, at}} and the card shows a loud ⚠️ line (news_lines); p['key_out'] / p['key_q']
        name the first of each (the game-day row's label reads key_out);
      - THE NEWEST WORD WINS: questionable -> out, out -> questionable replace the man's line; a man the report lists
        again with a clean status (probable / active) comes off at once;
      - A ONE-RUN GAP NEVER SAYS "PLAYING": a man missing from the report stays on the card until he's missing TWO runs
        in a row before the game (the 11/18 Avdija feed gap), and after the start a missing name never clears (ESPN's
        feed flaps once the game is on); a report with nobody on it for either team is a feed that didn't load;
      - a league whose report didn't come back this run is left alone (unknown is never 'healthy').
    The play itself never changes (the owner's rule - NEVER_PULL_AT): the card says it plain and loud, the bettor
    decides. Every piece of news is logged on the play (p['key_log']) so the alert builds its own record."""
    now = now or datetime.now(timezone.utc)
    stamp = now.strftime("%Y-%m-%dT%H:%MZ")
    for p in st["picks"]:
        g = games.get(p["game_id"])
        if p.get("sp") and g and not p.get("result") and g.get(f"sp_{p['side']}") and g[f"sp_{p['side']}"] != p["sp"]:
            p["key_out"] = f"{p['sp']} (SP)"                 # the owner, 9/30: a last-minute pitcher swap blows up the
            continue                                         # line - our starter isn't going: don't chase it
        inj = (injuries or {}).get(p["league"])
        if p.get("spot") == "nba_out_over" and not p.get("result") and g and g.get("status") in WATCH_STATUS and inj is not None:
            try:                                             # 🔄 11/17 sweep: the 🏀 over names who sits - a man the
                import sports_nba_out                        # report no longer has out comes off its card (the owner,
                how = sports_nba_out.back_how(p, g, inj)     # 11/12: "outdated information ... needs to be updated
                if how is not None:                          # always"); the play never changes
                    wait, ok = p.setdefault("back_wait", {}), []
                    for n, h in how.items():
                        if h == "listed" or n in (p.get("back") or []):
                            ok.append(n)                     # (the report says so in words / already cleared twice)
                        elif g.get("status") == "pre" and wait.get(n) and not _second_lists(g, n):
                            ok.append(n)                     # (11/18: off the report two runs in a row, before the tip;
                            #                                  🔁 12/28: and off the second source's list too)
                        else:
                            wait[n] = 1                      # (one run off the list may be a feed gap; after the tip
                    for n in [n for n in wait if n not in how or n in ok]:   # the feed flaps - never "he plays")
                        wait.pop(n, None)
                    p["back"] = ok or None
            except Exception as e:                           # noqa: BLE001 - never breaks the watch
                print(f"nba over news check failed: {str(e)[:60]}")
        if p.get("result") or not g or g.get("status") not in WATCH_STATUS or inj is None or p.get("market") == "total":
            continue
        side, other = p["side"], "away" if p["side"] == "home" else "home"
        rows = sd._team_rows(inj, g.get(side), g.get(f"{side}_name") or p["team"])
        now_ = key_men_now({**g, f"{side}_name": g.get(f"{side}_name") or p["team"]}, side, p["league"], inj, games)
        if "key_at_post" not in p:                   # who was already out / questionable when it posted: priced in,
            if "out_at_post" in p:                   # not news (a play from before 11/18: start from here)
                p["key_at_post"] = {**{n: c for n, (_, c) in now_.items() if c == "questionable"},
                                    **{n: "out" for n in p["out_at_post"]}}
            else:
                p["key_at_post"] = {n: c for n, (_, c) in now_.items()}
                p["out_at_post"] = [n for n, (_, c) in now_.items() if c == "out"]
        at_post, news = p["key_at_post"], dict(p.get("key_news") or {})
        wait, back = p.setdefault("key_wait", {}), list(p.get("key_back") or [])
        pre = g.get("status") == "pre"
        for n, (pos, c) in now_.items():
            wait.pop(n, None)
            if KEY_RANK[c] <= KEY_RANK[at_post.get(n)]:
                news.pop(n, None)                    # (back to where he was when we posted: no news anymore)
                continue
            if (news.get(n) or {}).get("st") != c:   # the newest word on a man replaces the old
                news[n] = {"st": c, "pos": pos, "at": stamp}
                p.setdefault("key_log", []).append({"t": stamp, "who": n, "pos": pos, "st": c, "odds": _int(g.get(f"ml_{side}"))})
                print(f"⚠️ early play injury alert: {n} ({pos}) is {c} - {p.get('team')} {p.get('odds')} ({p['league']})", flush=True)
            back = [x for x in back if x != n]
        if rows or sd._team_rows(inj, g.get(other), g.get(f"{other}_name")):   # (nobody listed for either team: a feed
            for n in [n for n in news if n not in now_]:                        #  that didn't load - never 'cleared')
                row = next((r for r in rows if r[0] == n), None)
                if row is not None and _report_class(row[2]):
                    continue                         # (still listed out / questionable: the alert stands)
                if row is None and (not pre or not wait.get(n)):
                    wait[n] = 1                      # one run off the list is maybe a feed gap; after the start, never
                    continue
                if row is None and _second_lists(g, n):
                    continue                         # 🔁 12/28: the second source still lists him - never "off the report"
                news.pop(n)                          # listed clean, or off the report twice in a row before the game
                wait.pop(n, None)
                if n not in back:
                    back.append(n)
                p.setdefault("key_log", []).append({"t": stamp, "who": n, "st": "back"})
        for n in [n for n in wait if n not in news]:
            wait.pop(n, None)
        p["key_news"] = news or None
        p["key_back"] = back or None
        first = lambda c: next((f"{n} ({v['pos']})" if v.get("pos") else n for n, v in news.items() if v["st"] == c), None)   # noqa: E731
        p["key_out"], p["key_q"] = first("out"), first("questionable")


def news_lines(p):
    """⚠️ The loud lines an early card shows when the injury news moved after we posted (watch fills them): one a man,
    his newest word only. [] for a graded play (history) - and never a word about the pick changing: it doesn't."""
    if p.get("result"):
        return []
    out = []
    team = p.get("team") or "them"
    if p.get("sp") and str(p.get("key_out") or "").endswith("(SP)"):
        return [f"⚠️ INJURY ALERT: {p['sp']} isn't starting for {team} anymore - scratched since we posted it. "
                "The pick stays - don't chase it at a new price."]
    for n, v in (p.get("key_news") or {}).items():
        who = f"{n} ({v['pos']})" if v.get("pos") else n
        if v.get("st") == "out":
            out.append(f"⚠️ INJURY ALERT: {who} ruled out since we posted it - {team} play without him. "
                       "The pick stays - don't chase it at a new price.")
        else:
            out.append(f"⚠️ INJURY ALERT: {who} is questionable for {team} now - he wasn't on the report when we posted it. "
                       "The pick stays - watch his status before you add to it.")
    if not p.get("key_news") and p.get("key_out"):           # (a row stamped by the old watch: the name only)
        out.append(f"⚠️ INJURY ALERT: {p['key_out']} ruled out since we posted it. The pick stays - don't chase it at a new price.")
    for n in p.get("key_back") or []:
        out.append(f"🔄 Update: {n} is off the injury report now.")   # (🔁 11/23: what the source says, never
        #   stronger - "expected to play" was said of a man who sat)
    return out


ALERT_STYLE = "color:#ff2d2d;font-weight:900"                # the card's loud line: red, heavy (never dull gray)


def news_html(p, E):
    return "".join('<span class="eva"' + ("" if x.startswith("🔄") else f' style="{ALERT_STYLE}"') + f'>{E(x)}</span>'
                   for x in news_lines(p))


def news_record(st):
    """📋 The alert's own record (11/18 study S2: the NFL dog whose key man went out after the number, 68-137 -9.8% on
    205 at the early price - no worse than a random set, so a tracker line, never a rule): graded early side plays
    that ever carried a key-man OUT alert vs the rest -> {"alert": (w, l, units), "clean": (w, l, units)}."""
    out = {"alert": [0, 0, 0.0], "clean": [0, 0, 0.0]}
    for p in st.get("picks") or []:
        if p.get("market") == "total" or p.get("result") not in ("won", "lost") or "out_at_post" not in p:
            continue
        k = "alert" if any(e.get("st") == "out" for e in p.get("key_log") or []) or p.get("key_out") else "clean"
        u = units(p)
        out[k][0 if p["result"] == "won" else 1] += 1
        out[k][2] += u * (_dec(p["odds"]) - 1) if p["result"] == "won" else -u
    return {k: (v[0], v[1], round(v[2], 2)) for k, v in out.items()}


def grade(st, games, now=None):
    now = now or datetime.now(timezone.utc)                  # (10/7: the run's clock, never the wall clock - a test's
    done = 0                                                 #  made-up game read as 4 days stale and voided)
    try:                                                     # 🔀 11/24: the game file re-listed with the teams the other
        import sports as _sp                                 # way round - the play stays on its TEAM (sports.sync_sides)
        _sp.sync_sides(st["picks"], games, "early")
    except Exception as ex:                                  # noqa: BLE001 - never blocks a grade
        print(f"early side check failed: {str(ex)[:60]}")
    for p in st["picks"]:
        g = games.get(p["game_id"])
        if p.get("result") in ("won", "lost", "push") and sd.tied_score(p.get("score")) and g \
                and str(g.get("league") or "") in sd.NO_TIE and g.get("status") == "final" and not sd.tie_not_final(g) \
                and (p.get("graded_at") or "") >= "2026-12-07":
            print(f"🏒 REGRADE (early): {p.get('team')} was graded {p['result']} on a tied score that was never final")
            p["result"] = None                               # 🏒 12/7: graded on a tie that was never final - again
        if p.get("result"):
            continue
        if g and sd.tie_not_final(g):                        # 🏒 12/7: a tied "final" where no game ends tied: wait
            continue
        if not g or g.get("status") != "final":
            stale = bool(p.get("start")) and now - _t(p["start"]) > timedelta(days=4)
            if (g and g.get("status") in ("void", "postponed", "canceled", "cancelled")) or stale:
                p["result"] = "void"                         # (10/2 audit: a game that never went final was stuck
            continue                                         #  pending forever - 4 days, like the board's picks)
        try:
            hs, as_ = float(g["home_score"]), float(g["away_score"])
        except (KeyError, ValueError):
            continue
        if p.get("market") == "total":                       # 🌍 a total: points vs the line we took
            d = (hs + as_ - p["line"]) * (-1 if p["side"] == "under" else 1)
            p["result"] = "won" if d > 0 else "lost" if d < 0 else "push"
        elif p.get("market") == "spread":                    # 🌙 12/22: a spread - our margin plus the points we took
            us, them = (hs, as_) if p["side"] == "home" else (as_, hs)
            d = us - them + float(p["line"])
            p["result"] = "won" if d > 0 else "lost" if d < 0 else "push"
        else:
            us, them = (hs, as_) if p["side"] == "home" else (as_, hs)
            p["result"] = "won" if us > them else "lost" if us < them else "push"
        p["graded_at"] = now.strftime("%Y-%m-%dT%H:%MZ")     # (11/19 sweep: the run's clock, like the rest of grade)
        p["score"] = f'{g["away_name"]} {g["away_score"]} @ {g["home_name"]} {g["home_score"]}'
        stamp_units(p)                                       # (10/25 sweep: graded at these units, forever)
        stamp_close(p, g)                                    # 📈 11/11: the close it went off at, next to what we got
        done += 1
    return done


def close_of(p, g):
    """(the closing price on our side, the other side's) from a final game's file - (None, None) without both. A
    total: (the closing number, None)."""
    if p.get("market") == "total":
        try:
            return float(g.get("total")), None
        except (TypeError, ValueError):
            return None, None
    if p.get("side") not in ("home", "away"):
        return None, None
    if p.get("market") == "spread":                          # 🌙 12/22: (the closing number on our side, None)
        return side_line(g, p["side"]), None
    other = "away" if p["side"] == "home" else "home"
    c, o = _int(g.get(f"ml_{p['side']}")), _int(g.get(f"ml_{other}"))
    return (c, o) if c and o else (None, None)


def clv(p, close, close_opp=None):
    """📈 How far we beat the close, + = we beat it. A moneyline: points of no-vig win % (the close's read of our side
    minus what we paid for - both prices with the juice taken out; without the other side's price at the post, the
    raw prices). A total: points of the number (an over that closed higher / an under that closed lower = +)."""
    if close is None:
        return None
    if p.get("market") == "total":
        if p.get("line") is None:
            return None
        return round((close - p["line"]) * (1 if p.get("side") == "over" else -1), 1)
    if p.get("market") == "spread":                          # 🌙 12/22: points of the number - we hold more points than
        if p.get("line") is None:                            #    the close gives = +
            return None
        return round(float(p["line"]) - float(close), 1)
    if p.get("odds") is None:
        return None
    if close_opp is not None and p.get("opp_odds") is not None:
        got = _imp(p["odds"]) / (_imp(p["odds"]) + _imp(p["opp_odds"]))
        end = _imp(close) / (_imp(close) + _imp(close_opp))
    else:
        got, end = _imp(p["odds"]), _imp(close)
    return round((end - got) * 100, 1)


def stamp_close(p, g):
    """At the grade: keep the closing price next to the price we got (p['close'], p['close_opp'], p['clv']). Adds
    facts to a graded play - never touches the pick, its price or its units."""
    c, o = close_of(p, g or {})
    if c is None:
        return
    p["close"] = c
    if o is not None:
        p["close_opp"] = o
    v = clv(p, c, o)
    if v is not None:
        p["clv"] = v


CLV_SAME = 0.25                          # inside a quarter point of the close = "same"
MONEY_LEFT_PTS = 2.0                     # 📈 the money-left LEAD (11/11 s6 / s6c - NOT a weight): a dog whose price had run
#   2+ points AWAY since the first fair number when we posted. The paid history's second early look: -11.0% on 290
#   (train -13.0%, held -9.2%, 6 of 7 seasons down, both leagues) against -1.5% for the dogs inside a point - but a
#   random 290 of those dogs did as badly 314 of 2,000 times (z -1.5): a lead. Its live record builds from p['moved'].


def line_record(st, games=None):
    """📈 The early plays against the close - the engine's own answer to "did we beat the line": {key: {"n", "clv" (the
    average, + = beat it), "beat", "same", "worse", "w", "l"}} for "all", every spot, and the money-left split
    ("money left 2+" / "money flat" / "money came 2+", from the move stamped at the post). Reads the close stamped at the
    grade; an older graded play without one is read off `games` when given (never written back)."""
    out = {}

    def add(k, v, res):
        d = out.setdefault(k, {"n": 0, "clv": 0.0, "beat": 0, "same": 0, "worse": 0, "w": 0, "l": 0})
        d["n"] += 1
        d["clv"] += v
        d["beat" if v > CLV_SAME else "worse" if v < -CLV_SAME else "same"] += 1
        if res in ("won", "lost"):
            d["w" if res == "won" else "l"] += 1
    for p in st.get("picks", []):
        if p.get("result") not in ("won", "lost", "push"):
            continue
        v = p.get("clv")
        if v is None and games is not None:
            g = games.get(p.get("game_id")) or {}
            if g.get("status") == "final":
                v = clv(p, *close_of(p, g))
        if v is None:
            continue
        add("all", v, p["result"])
        add(p.get("spot") or "exam band", v, p["result"])
        m = p.get("moved")
        if m is not None and p.get("market", "ml") == "ml":
            add("money left 2+" if m <= -MONEY_LEFT_PTS else "money came 2+" if m >= MONEY_LEFT_PTS else "money flat",
                v, p["result"])
    for d in out.values():
        d["clv"] = round(d["clv"] / d["n"], 2)
    return out


def line_record_say(rec):
    """One log line off line_record."""
    def one(k):
        d = rec[k]
        return f"{k} {d['clv']:+.1f} on {d['n']} (beat {d['beat']} / worse {d['worse']}, {d['w']}-{d['l']})"
    if not rec.get("all"):
        return ""
    return "📈 early plays vs the close: " + "; ".join(one(k) for k in ["all"] + sorted(k for k in rec if k != "all"))


def record(st):
    ps = [p for p in st.get("picks", []) if p.get("result") in ("won", "lost")]
    w = sum(p["result"] == "won" for p in ps)
    units = sum((_dec(p["odds"]) - 1) if p["result"] == "won" else -1 for p in ps)   # (10/2 audit: -150 won = -1.5u)
    return {"won": w, "lost": len(ps) - w, "units": round(units, 2)}


LAUNCH = ("🚨 MAJOR ENGINE BREAKTHROUGH",                     # the owner's pick (#1), 9/30 - sent once, with the first play
          "We just found an edge on underdogs: get in early before the line moves. 🔥 Most plays start next week.")


def ping_text(c):
    """The push: short, the price front and center (it's taken before it moves). None = the launch ping."""
    if c is None:
        return LAUNCH
    t = _t(c["start"]).astimezone(PT)
    day = f'{when(c["start"], datetime.now(timezone.utc))}, game starts at {t.strftime("%-I:%M %p").replace(":00 ", " ")} PT'
    return (f"⏰ EARLY VALUE PLAY: {c['team']} +{c['odds']}",
            f"{c['team']} ML +{c['odds']} vs {c['opp']}. {day}. Get it before the line moves.")


def send(c):
    title, body = ping_text(c)
    sd.web_push(None, title, body, ref=f"early:{c['game_id']}" if c else "early:launch")


NBA_OPEN_UNITS_FROM = "2026-10-31"   # 🏀 10/30 NBA UNIT-PLAY STUDIES (the owner, 10/30: "find ways to get good unit plays -
NBA_OPEN_UNITS = 1.0                 # 1u, 2u, 3u plays"): the opening-line play goes to 1u FLAT from this date's posts
#                                      (was ½u, the 10/23 lead size). The sizing-by-margin study (SPORTS_FINDINGS 10/30,
#                                      332 plays blind at the open 2023-27): a bigger read margin does NOT earn more -
#                                      4-5 pts +18.9%, 5-7 +13.7%, 7+ +8.7%, 8+ -3.9% - so no ½u / 1u / 2u ladder; the
#                                      edge is the same size on every play, and flat 1u is the only honest size-up
#                                      (+44.7u vs +22.4u at ½u, worst stretch -14.1u vs -7.0u, up all 4 seasons). A
#                                      posted play keeps the size it posted at (stamp_units). The owner's sizing call -
#                                      None = stays ½u. ON - the owner 10/30: "whatever is recommended for the best profits is what we need to do".
NBA_OPEN_HALF_FROM = "2026-11-03"    # 🏀 11/2 NBA ODDS-HISTORY STUDY 1 (the owner's paid 2020-23 odds, results/studies/
NBA_OPEN_HALF_UNITS = 0.5            # nba_odds_1102/s1): BACK TO ½u from this date's posts. The same module fit
#                                      walk-forward on 2020-21 / 2021-22 / 2022-23 (seasons no test of it ever saw) LOST
#                                      at the earliest price that data holds (the game-day morning, ~10h before tip):
#                                      145-216 -6.9% on 361 (2020 -27%, 2021 -6%, 2022 +14% - 1 of 3 up); picked at the
#                                      close -7.5% (vs +3.4% for 2023-25 at the close). A true next-day line exists for
#                                      only ~4% of those games, so the OPEN edge itself can't be re-tested - but the old
#                                      seasons give the model's read no support, and the 10/30 bar for a bigger size is
#                                      "won more in BOTH halves". ½u (its 10/23 lead size) with its own record (judge at 40,
#                                      under -5% = off). Posted plays keep their units; None = stays 1u.
EXAM_FLAT_FROM = "2026-11-16"        # 🎓 11/15 FABLE - SIZING + BEST PICKS (results/studies/sizing_1115/e2_exam_size.out,
EXAM_FLAT_UNITS = 0.5                # e3_exam_paid.out): THE EXAM-SCAN EARLY DOG IS ½u FLAT from this date's posts - never
#                                      a quarter of Kelly on the RAW own read (Georgia St +170 went up 1.5u and lost 34-17;
#                                      Minnesota +114 went up 2u on 11/15 with the MAIN read 0.4 over its price). The scan
#                                      posts a dog whose raw read is 4-8 points over the early price, so Kelly sizes every
#                                      one of them 1u-2.5u (1.75u on average - the biggest average size on the engine) on
#                                      the one read the 11/12 program found knows nothing past the close. Two rebuilds of
#                                      the scan's plays in college football (the only league whose band passes the exam):
#                                      (1) the exam walk-forward at the open, 2023-26: 41-65 -0.4% flat on 106, 2 of 4
#                                      seasons (2026: 8-21); (2) the paid odds history at the first fair look, 2020-26:
#                                      86-127 +10.3% on 213 (z +1.3; 2020-22 -10.3% / 2023-26 +21.9%, 4 of 7 seasons).
#                                      NO DOSE in either: the Kelly sizes dealt at RANDOM over the same plays did as well
#                                      or better 311 and 1,587 of 2,000 times; Kelly's biggest sizes (2.5u+) ran -7.9% on
#                                      45; Kelly's worst stretch -24.9u / -30.3u against -6.3u / -8.2u at ½u, for the same
#                                      or a lower return on the units (+3.8% vs -0.4%; +8.1% vs +10.3%; the last three
#                                      seasons alone on the paid history: Kelly +19.1% a unit, flat +21.9%). The size
#                                      Kelly adds is only "bet more". A lead whose level the two rebuilds don't agree on
#                                      (-0.4% vs +10.3%) is a ½u play like every other unproven early spot. FLAT 1u is
#                                      the OWNER'S option, not wired: on the paid history's last three seasons the band
#                                      ran +21.9% on 136 (3 of 4 seasons; 2026 2-6) - +29.8u at 1u, +14.9u at ½u; the
#                                      worst stretch over all seven seasons -16.4u at 1u, -8.2u at ½u (Kelly -30.3u).
#                                      Home vs road dogs flip between the two
#                                      rebuilds - no cut. A posted play keeps the units it posted at (Minnesota stays
#                                      2u). None = Kelly again.


BYE_HALF_FROM = "2026-11-17T08:00"    # 🛌 THE ⏰ BYE SPOT IS ½u (the owner, 11/16: "Yes, add all that" - the 11/15 ten studies' S1):
BYE_OLD_UNITS = 1.0                   # for plays POSTED from the 11/17 Pacific day (this stamp is midnight Pacific in UTC, the
#   post stamps' clock). It was the one early spot at 1u, on the 10/1 odds-history study's "+29% NFL / +16% college";
#   nflverse's closing moneylines 2006-26 say the NFL dog off its bye is an ordinary dog (-7.7% on 184 over 21 seasons -
#   the board's own +3 for it came off 11/16, sports.NFL_BYE_DOG_OFF_FROM) and the paid history's bye rows (NFL +15.6% on
#   52, college +6.0% on 186) earn no bigger size than the other spots. A size is bigger only where the bigger-size
#   cell won more in both halves - so ½u like every other spot. A posted play keeps the units it posted at (the stamp
#   on the row; an older row with no stamp reads 1u). None = 1u again.


def bye_units(p, now=None):
    """🛌 The bye spot's size by when the play posted (post() stamps the time before the size; a row with no post stamp
    is a candidate - today's size, or the size at `now` when one is handed in)."""
    at = p.get("posted") or (now.strftime("%Y-%m-%dT%H:%MZ") if now is not None else None)
    if not BYE_HALF_FROM:
        return BYE_OLD_UNITS
    return SPOTS["bye"][1] if at is None or str(at)[:16] >= BYE_HALF_FROM else BYE_OLD_UNITS


def units(p):
    """⏰ An early play's units: the size frozen on it at post; else its spot's fixed size (SPOTS, the 🏀 opening-line and
    ⛰️ altitude rules); an exam-scan play (no spot) is ½u flat from EXAM_FLAT_FROM. Before that date it was a quarter of
    the Kelly stake on the raw own read (sports.kelly_units, ½u-5u) - the 9/30 sizing study behind that graded the NFL's
    look-ahead opens (the 10/1 audit) and the 11/15 walk-forward found no dose in it; old rows keep what they posted at."""
    if p.get("units") is not None:                           # (10/25 sweep: a posted play keeps the units it posted at -
        return float(p["units"])                             #  a spot's size changing later never re-sizes the record)
    if p.get("spot") == "nba_open" and NBA_OPEN_HALF_FROM and (p.get("posted") or "") >= NBA_OPEN_HALF_FROM:
        return NBA_OPEN_HALF_UNITS                           # 🏀 (11/2: back to ½u - the 2020-23 seasons didn't back it)
    if p.get("spot") == "nba_open" and NBA_OPEN_UNITS_FROM and (p.get("posted") or "") >= NBA_OPEN_UNITS_FROM:
        return NBA_OPEN_UNITS                                # 🏀 (10/30: the opening-line play at 1u flat - no margin ladder)
    if p.get("spot") == "alt_over":                          # ⛰️ 11/12: 1u for games from the ALT_1U_FROM Pacific day
        return ALT_1U if alt_1u(p) else ALT_HALF             # (earlier games keep the ½u they were built at)
    if p.get("spot") == "bye":                               # 🛌 11/16, the owner: ½u for plays posted from 11/17
        return bye_units(p)
    if p.get("spot") in SPOTS:                               # 🧪 a spot play: its fixed size until it proves
        return SPOTS[p["spot"]][1]                           # itself live (the owner, 10/1)
    if not p.get("spot") and EXAM_FLAT_FROM and (p.get("posted") or "") >= EXAM_FLAT_FROM:
        return EXAM_FLAT_UNITS                               # 🎓 (11/15: the exam-scan dog, ½u flat - never Kelly on the raw read)
    import sports
    return sports.kelly_units(p.get("own"), p["odds"])


def alt_1u(p):
    """⛰️ Is this altitude over under the 11/12 size (its Pacific game day is ALT_1U_FROM or later)?"""
    try:
        return bool(ALT_1U_FROM) and _t(p["start"]).astimezone(PT).date().isoformat() >= ALT_1U_FROM
    except (KeyError, TypeError, ValueError):
        return False


def stamp_units(c):
    """Freeze an early play's units on it (at post, and at grading for the older rows without one) - the record reads the
    frozen size, like the board's picks (sports.units_for: graded = the units it was graded at, forever)."""
    if c.get("units") is None:
        c["units"] = units(c)
    return c


# ---------------------------------------------------------------- 🧪 THE SIX EARLY SPOTS (the owner, 10/1: "there's only
# one way to prove anything - you do it"). The studies on the odds history (SPORTS_FINDINGS, 10/1) - every one at a
# FAIR price (posted after both teams' last games ended) - live, small, each with its OWN record so the real ones show.
# The one that held every honest test gets 1 unit; the leads get ½ unit until they prove it (30-40 live bets each).
SPOTS = {   # key: (label, units, leagues)
    "bye":       ("🛌 Off a bye vs a team that played", 0.5, ("nfl", "ncaaf")),   # NFL +29% / college +16% (fair); ½u for
    #                                                                              plays posted from 11/17 (BYE_HALF_FROM -
    #                                                                              was 1u; units())
    "hammered":  ("🔨 Hammered early", 0.5, ("nfl", "ncaaf")),                  # in 4+ win-% pts since the first fair price - PAUSED 11/22 (SPOTS_OFF_FROM)
    "mnf":       ("🏈 Monday night dog", 0.5, ("nfl",)),                          # NFL +21%, 5 of 6
    "eastwest":  ("✈️ East Coast team flying West", 0.5, ("nfl",)),              # NFL +17%, 6 of 6
    "blowout":   ("💥 Blew somebody out last week", 0.5, ("ncaaf",)),           # (10/17 the owner: off in the NFL -
    #                                                                              blind -12.5% on 94, live 1-8)      # +8 / +9%, both sports
    "engine":    ("🧠 Engine likes it, the line moved away", 0.5, ("ncaaf",)),  # college +8%, the cutoffs around it too
    "best":      ("🎯 The engine's best dog of the week", 0.5, ("nfl", "ncaaf")),   # the minimum-one rule (10/1)
    "euro_under": ("🌍 Europe morning NFL under", 0.5, ("nfl",)),               # 17-9 since 2018 - live test (10/4)
    "alt_over":  ("⛰️ College hoops over at altitude", 1.0, ("ncaab",)),        # 445-318 +11.1% 2018-26, 8 of 8 seasons
    #                                                                              up - the 11/3 deep study (alt_overs);
    #                                                                              11/11: 4,600 ft+ floors, 499-342 +13.1%
    #                                                                              (alt_over_1111), same record; 11/12: 1u from the
    #                                                                              11/13 games (units() / ALT_1U_FROM)
    "stack_night": ("🌙 College hoops spread - got the number the night before", 0.5, ("ncaab",)),   # 12/22 full audit
    #                                                                              (stack_night): the board's spread stack
    #                                                                              play at 8 PM PT the night before - ½u,
    #                                                                              1u on 3+ weights (stamped on the row)
    "nba_out_over": ("🏀 NBA over, the main guys sitting", 0.5, ("nba",)),     # 11/12 (15 studies, sports_nba_out): 3+ of
    #                                                                              the six top-minutes men out - 354-254
    #                                                                              +11.0% on 615, 8 of 8 seasons; ½u, its
    #                                                                              own record, judged at 40
    "nba_open":  ("🏀 NBA opening line", 0.5, ("nba",)),                       # the owner OK'd 10/23: the whole-model read
    #                                                                              at the first price, best side a night -
    #                                                                              282 bets +13.7% blind 2023-25 (sports_nba_open)
}
SPOTS_OFF = {"engine"}                   # ⏸️ paused spots. 10/14 the owner paused "blowout" (0-6 live) and "engine"; 10/15 he
#                                         turned both back on ("no risk no reward - if the test looked good we keep it"), the
#                                         college read counting at most 5 points (NCAAF_GAP_MAX). 10/24 AUDIT (the owner:
#                                         "don't even ask me, just fix everything accordingly"): "engine" PAUSED again - live
#                                         3-6 (-1.2u, -27%; six of them on 10/24 alone, 2-4), and the history under it is
#                                         gone: the spot is the college own read 4+ over the market plus "the line moved
#                                         away 2+" - the 10/15-16 recalibration found the college read holds NOTHING the
#                                         market lacks (fitted shrink 0.000 on 6,009 games; the 5-10 point gap bucket -7.1%
#                                         train / -24% 2026 at the close, -10.1% / -55.7% at the first fair price), and the
#                                         10/7 study found the side the money runs from loses in every sport at the close
#                                         (college's first look a coin flip). Its game-day twin, the 🔍 gap play, stays
#                                         (15+ points, rating-backed) - one bet on that read, not two. "blowout" stays ON,
#                                         FBS wins only (BLOWOUT_FBS_ONLY). Turning "engine" back on = the owner's call.
#                                         A paused spot's pulled plays can come back once it's on (repost_ok).
SPOTS_OFF_FROM = {"blowout": "2026-11-12", "hammered": "2026-11-22"}   # ⏸️ ("hammered": 11/20 audit - below.) 11/11 FABLE: BEATING THE LINE (results/studies/early_1111/ s5b / s3b / s11; the
#   owner, 11/11: "tighten the engine up ... on the early plays ... don't ask me anything, just fix what needs to be
#   fixed") - THE BLOWOUT SPOT IS PAUSED for games from this Pacific day. He kept it 10/15 on "if the test looked good
#   we keep it"; split by season the test doesn't: under the live bar the college dog off a 17+ win is +21.4% on 112
#   in 2020-22 and -7.4% on 182 held out (by season +33% / +47% / -7% / +12% / -14% / -1% / -42%; 2026 6-18), the NFL
#   one +25.2% -> -5.4% on 92. It BEATS THE CLOSE (+0.83 points, t 4.3; +2.8 this season, 68% of the time) and loses
#   anyway - the money that comes to it is the public chasing last week's score: this season's 25 college dogs off a
#   17+ win went 5-20 on our tape, live the spot is 3-11 (five of those posted on a stale number). Its quit rule
#   (SPOT_QUIT, 25 graded under 35%) would have let it run 11 more. Back on = the owner's call.
#   ⏸️ THE HAMMERED SPOT IS PAUSED for games from the 11/22 Pacific day (11/20 FABLE - EARLY PLAYS + THIN DAYS, the owner:
#   "early plays have been trash"; results/studies/early_thin_1120/ e1_hammered_tape). NOT THE BET THAT WAS STUDIED: the
#   study's cell (10/1 study 4, early_1111 s3 / s6d on the paid history) is a dog the money came 4+ points to between
#   TUESDAY's first fair look and a look two days later - 25-23 +23.0% on 48 (NFL 26 / college 22, z 1.3). The owner's
#   3-day rule has the live spot fire Saturday night -> Tuesday, a stretch the paid history can't see: on our tape all
#   11 live fires came 2-27 hours after the book's FIRST number of the week, 7 of them measured off that opener itself
#   (Tulane's "+14.2 points" was +425 -> +195 in 8 hours of a Sunday) - the opener settling, not money. The only record
#   of THAT window is one season of our own tape (10-14 +13.0% on 24, z 0.45, our own plays in it). Live 1-5, -1.0u, all
#   college, 5 of 6 closed WORSE than we paid (Wyoming +245 closed +310). Its judge (20 graded) would not read before
#   next season. The open plays stay as posted (nothing is pulled); a paused spot adds no weight to another spot's total
#   either. Back on = the owner's call, or a study of the Sunday window once the tape holds a second season.
BLOWOUT_FBS_ONLY = True                  # 💥 the blowout spot counts a college team's blowout only over an FBS team (the
#                                         10/16 finding: 104 of 250 FBS blowout wins this season were vs FCS tune-ups - a
#                                         52-0 over an FCS school says nothing the books missed; the 10/1 study's +4.4% on
#                                         610 was the spot WITH the engine liking it). The FBS set is the one the QB-form fix
#                                         reads (sports_players.fbs_set, walk-forward); no set on file = no filter.
EURO_QUIT = (15, 0.5)                    # the owner, 10/4: "half unit with the quit rule" - under 50% after 15 = it's off
EURO_FROM_PT = 18                        # posted the night before (6 PM PT on): the line's set, nobody moves it overnight
ALT_OVER_M = 1220                        # ⛰️ the college hoops altitude over (11/3 deep study): a home floor 1,220 m+ = 4,000 ft
#                                         (the 10/10 study's line; sm.THIN_AIR_M's 1,000 m is the sides' - 900-1,219 m games
#                                         run UNDER both teams' norms, -3.0 pts, so the over starts at 4,000 ft)
ALT_READ_ADJ = 1.46                      # the points read = both teams' season scoring + this (plain read -1.01 + the altitude
#                                         bump +2.47, fit on 2018-22 only - results/studies/deep_bb_market/s4c)
ALT_OVER_GAP = 2.0                       # the read must sit 2+ points over the total (1+ / 3+ ran the same - not a tuned edge)
ALT_MIN_GAMES = 5                        # both teams' finals this season before the read counts
ALT_OVER_QUIT = (50, -0.05)              # judged at 50 graded: ROI under -5% on the units risked = it's off
# ⛰️ 11/11 - THE OVER/UNDER STUDIES (the owner's brother's engine bets every over at seven floors 4,600+ ft up and was 9-2;
# SPORTS_FINDINGS "11/11 - FABLE: THE OVER/UNDER STUDIES", results/studies/totals_1111/). On our closes 2018-26 the edge is
# the FLOOR'S HEIGHT, and it starts at 4,600 ft: home floors 1,400 m+ the over 585-401 +13.1% on 993 (train 2018-21 +8.5%
# 4 of 4 seasons up, blind 2022+ +17.3% 5 of 5, z +4.4; 0 of 500 random sets of floors did it), 1,200-1,399 m +0.8%
# (blind +1.6%, 2 of 5) - the 11/3 play's 1,220-1,399 m leg ran +2.2% (blind -2.2%). The 11/3 "read 2+ over" gate is not
# where the edge lives either: at 4,600 ft+ the over wins at every read gap (read under the total by up to 3: +9.1%; over
# it: +13.4%), and in the games BEFORE both teams have 5 finals - November, where the 11/3 play could never fire and the
# brother's engine is betting - it ran +20.5% on 137 (blind +28.5%, 5 of 5). From the Pacific game day ALT_1111_FROM:
ALT_1111_FROM = "2026-11-12"             # the 11/11 rule starts with this Pacific game day's games (earlier = the 11/3 rule)
ALT_HI_M = 1400                          # a home floor 1,400 m+ = 4,600 ft (Wyoming, N Arizona, Air Force, Southern Utah,
#                                         Colorado, Denver, Colorado St, New Mexico, Montana St, Utah Valley, N Colorado)
ALT_FIGHT = 3.0                          # never one factor: the points read (both teams' scoring, no altitude bump) may sit
#                                         at most 3 points UNDER the total - past that the read is fighting the over and the
#                                         number has run too far: no bet (read within 3 or over: 499-342 +13.1% on 848,
#                                         train +10.4% 4 of 4, blind +15.5% 5 of 5; every cut -6 / -3 / 0 ran +12.5..+14% -
#                                         not a tuned line). This is the play's TOTAL LIMIT: no over past read + 3.
ALT_EARLY_PREV = 10                      # a team under ALT_MIN_GAMES finals gets last season's scoring filled in for the
#                                         games it's short (needs 10+ finals last season; none = no read, no play)
ALT_MAX_PRICE = -130                     # "don't bet worse than": every over at -130 still made +4.9% (z 1.8), at -140
#                                         +1.7%, at -150 it loses - the play's price limit (was the board's -150 rule)
ALT_GOOD_TO = 1.5                        # the card's "good to" number: the over at the close + 1 point +7.9%, + 2 points
#                                         +3.3% (train -0.9%), + 3 points -2.5% - past 1.5 over our number it's gone
ALT_GAME_DAY = True                      # ON from 11/12 (the owner, 11/12: "Fix what you need to fix ... win more and lose
#                                         less" - built and tested 11/11, left off for his OK). The altitude over is the
#                                         ONE early-box total that may post on its own game day, before the tip: the
#                                         study's price IS the close, so a game-day number is the tested price, and
#                                         about 1 game in 10 shows no number the day before (11/11: both of his
#                                         brother's plays). Never a started game; the total limit (read + 3) and the
#                                         -130 price limit still hold; one play a game (have_tot).
ALT_1U_FROM = "2026-11-13"               # ⛰️ 1u from this Pacific game day (the owner, 11/12: "add units what you need to add
ALT_1U, ALT_HALF = 1.0, 0.5              # to ... do everything that we need to be profitable"). THE SIZING CHECK
#                                         (results/studies/fifteen_1112/s14a_alt_size.py - the rule built a third time
#                                         from scratch): 500-342 +13.2% on 849, train +10.4% 4 of 4 seasons up, blind
#                                         +15.7% 5 of 5, z +4.1; a full point WORSE than the close still +8.2% (9 of 9
#                                         seasons up), 1.5 worse +5.9%; 0 of 2,000 random low-ground sets matched it.
#                                         Quarter-Kelly on the win rate's 5% low end (56.6%) = 2.2u - 1u is under half
#                                         of that. At 1u: +111.8u on 849, worst stretch -8.0u, the worst 30 in a row
#                                         -5.2u, the worst SEASON +3.4u. Games before 11/13 keep ½u; a posted play
#                                         keeps the units it posted at. The judge (ALT_OVER_QUIT) reads the units risked.
ALT_REC = "499-342"                      # the rule's record at the close, 2018-26 (s3 (e)) - what the card quotes
# THE ENGINE NEVER PICKS OFF ONE FACTOR (the owner, 10/1: "an East Coast dog out West still gets blown out - weigh
# everything, never automatically take a pick because the numbers back one thing"). A spot only ADDS weight to the
# engine's own full read (ratings, form, rest, injuries...); the fades take weight away. An early play posts only when
# the engine's read isn't fighting the side AND everything added up clears SPOT_MIN_TOTAL - ranked by that total.
SPOT_WEIGHT = {"best": 0.0, "bye": 0.04, "mnf": 0.015, "eastwest": 0.03, "blowout": 0.02, "hammered": 0.02, "engine": 0.0}
FADE_WEIGHT = {"ice cold": -0.04, "coach's first season": -0.04, "losing streak": -0.04}
SPOT_MIN_TOTAL = 0.05                   # the engine's edge + the spots + the fades, in win-% points
SPOT_FIGHT = 0.01                       # the engine's own read may not be more than 1 point under the price
SPOT_MAX_WEEK = None                    # the owner, 10/1 (later): "I don't want to cap the early value plays at two -
#                                         build it the best for us": every play that clears the whole bar posts, the
#                                         moment it's found (waiting costs the price). None = no cap. (Was 2.) The engine
#                                         ranks everything it finds and posts the best 2 a week (Tuesday to Monday)
SPOT_ORDER = ("bye", "mnf", "eastwest", "blowout", "hammered", "engine", "best")
SPOT_MIN_WEEK = 0                       # the owner, 10/1: "one minimum, two max early value plays" - a week the spots
MIN_ONE_FROM = (2, 6)                   # find nothing, the engine's best weighed dog goes up (½u) from Wednesday 6 AM
#                                         PT on - early, before the line moves (dog prices only shorten in the week)   # most believed first
SPOT_WINDOW_H = 72                      # an early play posts within 3 days of its first fair number - after that the
#                                         early number's gone (the owner, 10/1: "we're already late" on a Thursday)
SPOT_SLATE_HOUR_PT = 6                  # it waits for the whole slate: college numbers come Sunday, the NFL's after
#                                         Monday night - it ranks them all together Tuesday 6 AM PT, then fills
SPOT_DOG = (100, 350)                 # the dog spots: +100 to +220 (the owner, 10/1: "never no damn +400" - the
#                                         +130..+160 that moves toward a favorite is the target, a +220 now and then)
SPOT_ANY = (-150, 350)                # the engine spot: any side, never past -150 (the -150 rule) or +220
REST_BYE, REST_NORMAL = 13, 8           # off a bye: 13+ days since its last game; the other team on a normal week
HAMMER_PTS, ENGINE_OUT_PTS, ENGINE_GAP = 4.0, 2.0, 0.04
BLOWOUT = 17


def _imp(o):
    return 1 / _dec(o)


def _schedule(games):
    """{team key: [(start, game)]} by league - every real game, in order."""
    out = {}
    for g in games.values():
        if not g.get("start") or (g.get("stype") or "?") not in sd.REAL:
            continue
        for side in ("home", "away"):
            out.setdefault((g.get("league"), g[side]), []).append((g["start"], g))
    for v in out.values():
        v.sort(key=lambda x: x[0])
    return out


def ago(prev_start, now):
    """When their last game was (10/3, the owner: an Alabama card said 'beat Mississippi St 56-23 last week' the same
    afternoon they played): 'last week' only when it was 5+ days before we post, else the day with its date ('on
    Saturday 10/3') - the line is saved once and stays on the card all week, so never 'today' / 'yesterday'."""
    t = _t(prev_start).astimezone(PT)
    d = (now.astimezone(PT).date() - t.date()).days
    return "last week" if 5 <= d <= 9 else f"on {t:%A} {t.month}/{t.day}"   # (10/4: the blowout spot reaches back
    #   21 days - a team off a bye beat somebody two Saturdays ago, never 'last week')


def when(start, now):
    """The day an early play's game is on: 'Tomorrow', else the weekday WITH the date ('Saturday 10/10') - a bare
    'Saturday' posted on a Saturday read like tonight (10/3, the owner: "Alabama vs Georgia today?")."""
    t = _t(start).astimezone(PT)
    d = (t.date() - now.astimezone(PT).date()).days
    return "Today" if d <= 0 else "Tomorrow" if d == 1 else f"{t:%A} {t.month}/{t.day}"


def spot_why(sched, g, side, other, lg, spot, now=None, own=None, odds=None):
    """The early play's reason in plain words (the owner, 10/1: "'blew somebody out last week' is very vague"; 10/4:
    the spot is ONE weight - lead with the engine's own read, the spot is the fact behind it). One line. -> a list of
    wordings (READS); pick_spots / the save takes one no other early card on the board is using ("no same wording
    across the two")."""
    me, opp = g.get(f"{side}_name") or "They", g.get(f"{other}_name") or "them"
    p = _prev(sched, lg, g[side], g["start"])
    facts = {"mnf": ["Monday night dog.", f"{me} on Monday night, as the dog.", "A Monday night dog."],
             "eastwest": [f"{me} flying from the East Coast out West.", f"{me} crossing the country to play out West.",
                          f"East Coast team, West Coast kickoff - {me} make the trip."],
             "hammered": [f"The money hit {me} early.", f"Early money already came in on {me}.",
                          f"The first bets of the week landed on {me}."],
             #   (11/17 sweep: the third wording was "The books moved {me} shorter early - the money's on 'em." - line-move
             #    talk under a pick (the owner, 10/23: never); the card check cut it off the Wyoming +245 card on every
             #    build. Fixed at the root: the pool never writes it. The paused college "engine" spot's three facts were
             #    ALL "the line moved away / the price drifted / their number got bigger" - it says its read alone now.)
             "engine": ["", "", ""]}.get(spot, [""] * 3)
    try:
        if spot == "blowout" and p:
            mine = p["home"] == g[side]
            us, them = (p["home_score"], p["away_score"]) if mine else (p["away_score"], p["home_score"])
            vs = p.get("away_name") if mine else p.get("home_name")
            sc, when_ = f"{int(float(us))}-{int(float(them))}", ago(p["start"], now or datetime.now(timezone.utc))
            facts = [f"They beat {vs} {sc} {when_}.", f"Coming off a {sc} beatdown of {vs} {when_}.",
                     f"Fresh off smacking {vs} {sc} {when_}.", f"Last time out: {me} {sc} over {vs} {when_}.",
                     f"{vs} got handled {sc} {when_}.", f"{me} put {vs} away {sc} {when_}."]
        if spot == "bye" and p:
            facts = [f"{me} had last week off; {opp} played.", f"Rested - {me} sat last week, {opp} didn't.",
                     f"{opp} played last week, {me} got the week off."]
    except (KeyError, ValueError, TypeError):
        pass
    pr = f"+{odds}" if odds and odds > 0 else "this price"
    pc = round(own * 100) if own is not None else 0
    if pc > sports_owner_lingo.SHOW_PCT_OVER:               # a win % only shows over the owner's bar (10/7: never) - 55.2% rounds to
        #                                                      "55%", so it's judged after the rounding (10/4 audit: Fresno St)
        reads = [f"🧠 Our numbers got {me} winning {pc}% - way more than {pr} pays for.",
                 f"🧠 {me} at {pr} is a gift: we got 'em winning {pc}% of the time.",
                 f"🧠 The books got {me} as the dog; our read has 'em winning {pc}%.",
                 f"🧠 We have {me} at {pc}% - {pr} pays like they're a long shot.",
                 f"🧠 {pc}% for {me} on our read, and {pr} on the board. That's the gap.",
                 f"🧠 {pr} undersells {me} - our numbers say {pc}%."]
    else:
        reads = [f"🧠 We got in early on {me} at {pr}.", f"🧠 {me} at {pr}, early.",      # (11/19: never our number
                 f"🧠 Early number on {me}: {pr}.", f"🧠 {me} at {pr} - we took it early.",   #  against the line makers')
                 f"🧠 {pr} on {me}, before the week moves it.", f"🧠 We're on {me} at {pr}."]
    facts = (list(facts) * 2)[:len(reads)]                   # (10/5: 6 wordings - 7 open cards ran out of 3)
    return [(r + (" " + f if f else "")).strip() for r, f in zip(reads, facts)]


_PCT_RE = re.compile(r"\d{1,2}%")
NO_PCT_READS = ("🧠 We got in early on {t} at {pr}.", "🧠 {t} at {pr}, early.", "🧠 Early number on {t}: {pr}.")


def no_pct(p):
    """The early row's why line with no win % in it (the owner, 10/7: "we don't need to see win percentages ever") -
    a line already saved with one gets its read sentence said in words, the fact after it kept."""
    why = p.get("why") or SPOTS.get(p.get("spot"), ("",))[0]
    if not _PCT_RE.search(why) or p.get("spot") == "stack_night":   # (🌙 12/22: the night-before stack row's line is the
        return why                                                   #  board's own card line - a shooting % is no win %)
    rest = why.split(". ", 1)[1] if ". " in why else ""
    if _PCT_RE.search(rest):
        rest = ""
    o = p.get("odds") or 0
    pr = f"+{o}" if o > 0 else (str(o) if o else "this price")
    read = NO_PCT_READS[sum(map(ord, str(p.get("game_id", "")))) % len(NO_PCT_READS)]
    return (read.format(t=p.get("team", ""), pr=pr) + (" " + rest if rest else "")).strip()


def pick_wording(c, st):
    """One wording for a new early play no open early card already uses (the owner, 10/4: no same wording across
    the cards)."""
    ws = c.pop("whys", None)
    if not ws:
        return c
    used = [p.get("why_t") for p in st.get("picks", []) if not p.get("result")]
    k = min(range(len(ws)), key=lambda i: (used.count(i), i))   # the least-used wording (10/5 sweep: with more open
    #                                                             cards than wordings, every extra card fell back to
    #                                                             the first one - four cards said the same line)
    c.update(why=ws[k], why_t=k)
    return c


def _prev(sched, lg, team, start):
    """The team's previous game before `start` (any status), or None."""
    prev = None
    for st, g in sched.get((lg, team), []):
        if st >= start:
            break
        prev = g
    return prev


def ready(sched, g):
    """When both teams' last games were over (their start + 4h) - an early price only counts after that (10/1)."""
    ps = [_prev(sched, g["league"], g[s], g["start"]) for s in ("home", "away")]
    ps = [p for p in ps if p]
    return (_t(max(p["start"] for p in ps)) + timedelta(hours=4)) if ps else None


def _home_tz(games):
    tz = {}
    for g in games.values():
        if str(g.get("neutral")) != "1" and g.get("tzo") not in (None, ""):
            try:
                tz.setdefault((g.get("league"), g["home"]), []).append(float(g["tzo"]))
            except ValueError:
                pass
    return {k: max(set(v), key=v.count) for k, v in tz.items()}


EW_STD_FROM = "2026-11-20"   # 🕐 11/19 DAILY S1 (the 11/19 sweep's open item - "a studied spot: a Fable study should say
#   which definition the study meant"): THE NFL EAST-TO-WEST SPOT (and the board's two reads of the same trip - the
#   dog score's "East Coast team out West" +3 and the West Coast road favorite's +2) READ THE REAL CLOCK from the games
#   of this UTC day. The old read compared two RAW wall-clock offsets: the road team's "home offset" was the most
#   common tzo of its home games (-4 for 13 Eastern teams, -5 for the Bengals / Bills / Eagles / Ravens AND the Bears /
#   Packers / Texans / Titans / Vikings, -6 for the Chiefs / Cowboys / Saints - whichever half of the season had more
#   home games on file), the venue's was the game day's - so "East Coast team flying West" took five Central teams,
#   never three others, and added Denver the week the clocks changed. THE STUDY (results/studies/daily_1119/
#   s1_east_west.py - nflverse's closes 2006-26 + the paid history's first fair number 2020-26, road dogs
#   +100..+350): the Eastern team at a venue whose clock is 3 HOURS behind (a Pacific venue; Arizona while the rest
#   of the country is on daylight time) is the whole spot - first fair +19.1% on 64 (train +25.0% / held +14.8%,
#   5 of 7 seasons), the close +15.0% on 163 over 21 seasons (13 up); everything else the raw read let in (Central
#   teams, Denver, Arizona on standard time) -3.1% on 37 at the first fair number (train +43.5% / HELD -64.3%, 1 of 6
#   seasons up) and +0.4% on 97 at the close (7 of 21). The West favorite's twin: at an EASTERN venue +8.7% on 50
#   (-150..-101), at a Central venue -9.6% on 34 - the raw read took Central venues before the clocks changed.
#   Fewer plays (about 8 a season, not 12), the same weight and size. None = the raw read again.


def home_tz_std(games):
    """{(league, team): its home clock on STANDARD time} - the most common sm.std_tz of its home games (never a neutral
    site). Eastern -5, Central -6, Mountain -7, Pacific -8 whatever the month (🕐 EW_STD_FROM)."""
    tz = {}
    for g in games.values():
        if str(g.get("neutral")) != "1" and g.get("tzo") not in (None, "") and g.get("start"):
            try:
                tz.setdefault((g.get("league"), g["home"]), []).append(sm.std_tz(float(g["tzo"]), sm._ts(g["start"])))
            except (ValueError, TypeError):
                pass
    return {k: max(sorted(set(v)), key=v.count) for k, v in tz.items()}


def ew_std(g):
    """Does this game read the trip on the real clock (🕐 EW_STD_FROM)?"""
    return bool(EW_STD_FROM and (g.get("start") or "")[:10] >= EW_STD_FROM)


def venue_std(g):
    """The venue's clock on standard time (None when the game has no offset / start)."""
    try:
        return sm.std_tz(float(g.get("tzo")), sm._ts(g["start"]))
    except (TypeError, ValueError, KeyError):
        return None


def east_to_west(g, team, htz, htz_std=None):
    """✈️ An EASTERN-time team in a building whose clock is 3 hours behind (🕐 EW_STD_FROM; never a neutral site - the
    callers check). Before EW_STD_FROM (or with no standard-time table): the old raw read - the team's raw home offset
    >= -5 and the venue's raw offset <= -7."""
    lg = g.get("league")
    if ew_std(g) and htz_std is not None:
        mine, v = htz_std.get((lg, team)), venue_std(g)
        return mine is not None and v is not None and mine >= -5 and v <= -8
    mine = htz.get((lg, team))
    try:
        gtz = float(g.get("tzo"))
    except (TypeError, ValueError):
        return False
    return mine is not None and mine >= -5 and gtz <= -7


def west_to_east(g, team, htz):
    """The West Coast team (raw home offset <= -7: the Pacific teams + Arizona) in an EASTERN-time building: from
    EW_STD_FROM the venue is read on standard time (Eastern only, any month); before it the raw read (>= -5 on the
    wall clock - which took Central venues until the clocks changed)."""
    if (htz.get((g.get("league"), team)) or 0) > -7:
        return False
    if ew_std(g):
        v = venue_std(g)
        return v is not None and v >= -5
    try:
        return float(g.get("tzo")) >= -5
    except (TypeError, ValueError):
        return False


def first_fair(gid, since, hist_dir=None):
    """The first price we recorded for this game at or after `since`: (home ml, away ml) - from the line history the
    engine keeps every hour (sports_data.record_lines)."""
    d = hist_dir or sd.LINE_HIST_DIR
    best = None
    try:
        files = sorted(f for f in os.listdir(d) if f.endswith(".jsonl"))[-2:]
    except OSError:
        return None
    for fn in files:
        with open(os.path.join(d, fn)) as f:
            for x in f:
                try:
                    r = json.loads(x)
                except ValueError:
                    continue
                if r.get("g") != gid or (since and r.get("t", "") < since.strftime("%Y-%m-%dT%H:%MZ")):
                    continue
                if best is None or r["t"] < best["t"]:
                    best = r
    if not best:
        return None
    h, a = _int(best.get("h")), _int(best.get("a"))
    return (h, a) if h is not None and a is not None else None


_COACH = {}


def _first_season_coach(lg, team_name, season):
    """An NFL team in its head coach's first season with it (real coach history - sports_coach_history)."""
    if lg != "nfl":
        return False
    if "exp" not in _COACH:
        try:
            import sports_coach_history as ch
            _COACH["exp"] = ch.experience(ch.load(), "nfl")
        except Exception:                                    # noqa: BLE001
            _COACH["exp"] = {}
    for (team, s_), (_, _, first, _) in _COACH["exp"].items():
        if s_ == season and team_name and sd._same(team_name, team):
            return bool(first)
    return False


def _fades(sched, g, side, lg, et):
    """The fades that held (10/1 studies, game-day AND early prices): ice cold (last 3 games 7+ points worse than its
    season, 5+ games in), an NFL team in its coach's first season, a college team on a 3+ game losing streak, a
    Thursday night dog."""
    start = g["start"]
    season = int(start[:4]) if int(start[5:7]) >= 7 else int(start[:4]) - 1
    lo = f"{season}-07-01"
    ms = []
    for st, x in sched.get((lg, g[side]), []):
        if st >= start:
            break
        if st < lo or x.get("status") != "final":
            continue
        try:
            m = float(x["home_score"]) - float(x["away_score"])
        except (KeyError, ValueError, TypeError):
            continue
        ms.append(m if x["home"] == g[side] else -m)
    out = []
    if len(ms) >= 5 and sum(ms[-3:]) / 3 - sum(ms) / len(ms) <= -7:
        out.append("ice cold")
    other = "away" if side == "home" else "home"
    if _first_season_coach(lg, g.get(f"{side}_name"), season) and \
            not _first_season_coach(lg, g.get(f"{other}_name"), season):   # (10/1 audit: both coaches new cancels,
        out.append("coach's first season")                               # like the game-day dog score does)
    if lg == "ncaaf" and len(ms) >= 3 and all(m < 0 for m in ms[-3:]):
        out.append("losing streak")
    return out   # (no Thursday-night fade - the owner, 10/1: "that's a night of football like any other... a small
    #               sample." Checked: 91 NFL Thursday dogs at the close since 2018, up 5 of 9 seasons, the -9% from 3 bad
    #               years; college 72, all over the place. Noise - every game gets read on its own)


def blowout_counts(games, lg, prev, team):
    """💥 Does the team's blowout win in `prev` count for the spot? College: only over an FBS team (BLOWOUT_FBS_ONLY -
    the 10/16 finding; sports_players.fbs_set, walk-forward from the game files). No FBS set on file = can't tell = it
    counts (the files before 2018 and the test slates). Every other league: yes."""
    if lg != "ncaaf" or not BLOWOUT_FBS_ONLY:
        return True
    opp = prev["away"] if prev.get("home") == team else prev.get("home")
    try:
        import sports_players as sp
        fbs = sp.fbs_set(games, prev["start"])
    except Exception:                                        # noqa: BLE001 - the files can't say: no filter
        return True
    return fbs is None or opp in fbs


FRESH_FROM = "2026-11-12"                # 📈 11/11 FABLE: BEATING THE LINE (results/studies/early_1111/ s1b / s10). THE FRESH
STALE_WAIT_H = 15                        # NUMBER RULE, for games from this Pacific day: a football early spot posts only
FRESH_SLACK_H = 1                        # on a number the book has RE-HUNG since the teams' last games - our line tape
#   (it keeps a row only when a price changes) shows a change at or after the fair moment (less FRESH_SLACK_H: a game
#   that ended early), or STALE_WAIT_H hours have gone by. WHY: the feed keeps showing the LOOK-AHEAD number hung before
#   last week's games until the book re-hangs it (every NFL game on our tape 10/3-11/11, 71 of 71, and 60 of 240 college
#   games; re-hung a median 1h after the fair moment in the NFL, 5h in college, 90% inside 7h / 15h; it jumps 2.2 / 3.3
#   points on average, 5+ in 23% of college games - and TOWARD a dog that just blew somebody out 9 of 11 times, +3.5
#   points). 8 of our 49 football early plays posted on that number inside the first hour (Alabama +130, Ole Miss +190
#   and +130, Bengals +150, Arizona +215, Northwestern +230, Chargers +285, Steelers +150): a price nobody could bet,
#   1-6 graded, and the whole of our "we beat the close" (+8.6 points on those 7 vs +0.4 on the 42 real numbers). A
#   check that the price is real - like "fair prices only" - not a factor in the pick.


def _pt_day_of(start):
    return start.astimezone(PT).date().isoformat()


def line_fresh(gid, r, now, hist_dir=None):
    """Has the book re-hung this game's number since the fair moment `r`? True when our line tape holds a row at or
    after r - FRESH_SLACK_H (a price change = the book touched it), or STALE_WAIT_H hours have passed, or there is no
    fair moment (a season opener: nothing to be stale against)."""
    if r is None or now >= r + timedelta(hours=STALE_WAIT_H):
        return True
    return first_fair(gid, r - timedelta(hours=FRESH_SLACK_H), hist_dir) is not None


def spot_scan(games, now=None, injuries=None, own_of=None, hist_dir=None, any_dog=False):
    """-> the six spots' new candidates right now: {game_id, league, side, team, opp, odds, opp_odds, start, spot,
    spots, own}. Fair prices only, never game day, never a side with a key player out / questionable."""
    now = now or datetime.now(timezone.utc)
    sched = _schedule(games)
    htz = _home_tz(games)
    htz_std = home_tz_std(games) if EW_STD_FROM else None
    out = []
    cfin = None
    for g in games.values():
        lg = g.get("league")
        if lg not in ("nfl", "ncaaf") or g.get("status") != "pre" or (g.get("stype") or "?") not in sd.REAL \
                or g.get("tbd") == "1":                      # (no start time set yet: "game day" can't be known)
            continue
        try:
            start = _t(g["start"])
        except (KeyError, ValueError):
            continue
        if start < now + timedelta(hours=LEAD_H) or start > now + timedelta(days=AHEAD_D) or \
                start.astimezone(PT).date() <= now.astimezone(PT).date():
            continue                                         # never on its own game day (the owner, 9/30)
        r = ready(sched, g)
        if r and now < r:
            continue                                         # last week's games aren't over: not a fair price yet
        if r and now > r + timedelta(hours=SPOT_WINDOW_H):
            continue                                         # the early number's gone - late is not early (10/1; the
            #                                                  audit: the backup path skipped this - the Jaguars, 95h)
        oh, oa = _int(g.get("ml_home")), _int(g.get("ml_away"))
        if oh is None or oa is None:
            continue
        if _pt_day_of(start) >= FRESH_FROM and not line_fresh(g["id"], r, now, hist_dir):
            continue                                         # 📈 11/11: still the look-ahead number hung before the
            #                                                  teams' last games - not a price anybody can bet yet
        mk_h = _imp(oh) / (_imp(oh) + _imp(oa))
        ff = None
        inj = (injuries or {}).get(lg)
        if injuries is not None and inj is None:
            continue                                         # no injury report = we can't see who's out: never post
        et = start.astimezone(ZoneInfo("America/New_York"))
        if lg == "ncaaf":                                    # (10/1: Delaware "off a bye" - we were missing their
            if cfin is None:                                 # 9/26 game at Virginia) a college spot needs every game
                cfin = [x for x in games.values() if x.get("league") == "ncaaf" and x.get("status") == "final"
                        and (x.get("stype") or "?") in sd.REAL and _t(x["start"]) < now]
            import sports_breakdown_v24 as v24           # both teams played this season, or it's a guess
            if not (v24.seen_all(cfin, g["home"], start, lg) and v24.seen_all(cfin, g["away"], start, lg)):
                continue
        for side, other, odds, opp_odds in (("home", "away", oh, oa), ("away", "home", oa, oh)):
            if inj is not None and not sd.covered(inj, lg, g[side], g[f"{side}_name"]):
                continue                                     # (10/3 sweep) a team the injury data doesn't cover is
                #                                              UNKNOWN, never 'healthy' - the board already refuses a
                #                                              blind pick; an early play (units, always) does too
            if inj and (sd.team_key_out(inj, g[side], g[f"{side}_name"], lg, maybe=True) or
                        sd.team_unsure(inj, g[side], g[f"{side}_name"], lg, maybe=True)):
                continue                                     # a dog whose QB is questionable: -21% (10/1) - never
            mk = mk_h if side == "home" else 1 - mk_h
            me_prev = _prev(sched, lg, g[side], g["start"])
            op_prev = _prev(sched, lg, g[other], g["start"])
            hit = []
            moved_pts = None                                 # (11/11: what the price did since the first fair number,
            #                                                  stamped on the play - the money-left lead's own record)
            dog = SPOT_DOG[0] <= odds <= SPOT_DOG[1]
            if dog and me_prev and op_prev:
                rest = (start - _t(me_prev["start"])).days
                orest = (start - _t(op_prev["start"])).days
                if rest >= REST_BYE and orest <= REST_NORMAL:
                    hit.append("bye")
            if dog and lg == "nfl" and et.weekday() == 0:
                hit.append("mnf")
            if dog and lg == "nfl" and str(g.get("neutral")) != "1" and side == "away":
                if east_to_west(g, g[side], htz, htz_std):   # (🕐 11/19 daily S1: the real clock - EW_STD_FROM)
                    hit.append("eastwest")
            if dog and me_prev and me_prev.get("status") == "final" and \
                    (_t(g["start"]) - _t(me_prev["start"])).days <= 21:
                try:
                    m = float(me_prev["home_score"]) - float(me_prev["away_score"])
                    m = m if me_prev["home"] == g[side] else -m
                    if m >= BLOWOUT and blowout_counts(games, lg, me_prev, g[side]):
                        hit.append("blowout")
                except (KeyError, ValueError, TypeError):
                    pass
            if dog or (lg == "ncaaf" and SPOT_ANY[0] <= odds <= SPOT_ANY[1]):
                if ff is None:
                    ff = first_fair(g["id"], r, hist_dir) or False
                if ff:
                    f_odds = ff[0] if side == "home" else ff[1]
                    f_opp = ff[1] if side == "home" else ff[0]
                    f_mk = _imp(f_odds) / (_imp(f_odds) + _imp(f_opp))
                    moved = (mk - f_mk) * 100                # + = the price came IN toward this side
                    moved_pts = round(moved, 1)
                    if dog and moved >= HAMMER_PTS:
                        hit.append("hammered")
                    own = own_of(g, side) if own_of else None
                    if lg == "ncaaf" and own is not None and own - mk >= ENGINE_GAP and moved <= -ENGINE_OUT_PTS:
                        hit.append("engine")
            if not hit:
                continue
            hit = [h for h in hit if lg in SPOTS[h][2] and not spot_off(h, start)]   # (10/26 daily: a paused spot
            #   never counts here either - only the scan() path checked SPOTS_OFF, so the "engine" spot paused 10/24
            #   still posted Old Dominion +120, UL Monroe +130, South Alabama +180 on 10/25-26)
            if any_dog and dog and not hit:
                hit = ["best"]                               # the minimum-one week: the engine's best weighed dog
            if not hit or not dog:
                continue                                     # (10/1 price-path study: a favorite's price only gets
                #                                              worse through the week - favorites on game day, never
                #                                              early; a dog's only shortens - dogs early. NFL 6 of 7
                #                                              seasons, college 6 of 7, 2026 too)
            own = own_of(g, side) if own_of else None
            if own is None or own < mk - SPOT_FIGHT:
                continue                                     # no engine read, or the engine's read is fighting it
            fades = _fades(sched, g, side, lg, et)
            extra = lead_weights(games, g, side, other, lg, own, mk) if dog else 0.0
            gap = spot_gap(lg, own, mk)                      # the engine's read over the price, capped / trapped
            total = round(gap + sum(SPOT_WEIGHT[h] for h in hit) + sum(FADE_WEIGHT[f] for f in fades) + extra, 4)
            if total < (0.0 if any_dog else SPOT_MIN_TOTAL):
                continue                                     # everything weighed together doesn't say value
            main = max(hit, key=lambda h: (SPOTS[h][1], -SPOT_ORDER.index(h) if h in SPOT_ORDER else -99))   # (the bigger
            #                                                  size, then the spots' own order - the bye first, as it was at 1u)
            whys = spot_why(sched, g, side, other, lg, main, now, own, odds)
            out.append({"game_id": g["id"], "league": lg, "side": side, "team": g[f"{side}_name"], "opp": g[f"{other}_name"],
                        "odds": odds, "opp_odds": opp_odds, "start": g["start"], "spot": main, "spots": hit,
                        "fades": fades, "score": round(total, 4), "why": whys[0], "whys": whys, "mkt": round(mk, 4), "own": round(own, 4),
                        "fair_at": r.strftime("%Y-%m-%dT%H:%MZ") if r else None,
                        **({"moved": moved_pts} if moved_pts is not None else {})})
    sides = {}
    for c in out:
        sides.setdefault(c["game_id"], set()).add(c["side"])
    return [c for c in out if len(sides[c["game_id"]]) == 1]   # both sides of one game hit (the engine likes one,
    #                                                             the money hammered the other): they cancel - no play


def sports_own_cap():
    import sports
    return sports.OWN_CAP


SPOT_TRAP = ("nfl", "nba")             # a read 12+ points over the price counts NOTHING (not the cap) in these leagues.
NCAAF_GAP_MAX = 0.05                   # the owner, 10/15 ("2" - the middle ground): a college read over the price counts
#                                        at most 5 points, however big the gap (was: past 12 it counted nothing). Every
#                                        college bucket past 5 points lost blind, so 5 is the most it earns.
#  NFL / NBA: the 10/1 study (sports.OWN_TRAP). College (10/15, the BYU +300 vs Notre Dame post - own 48%, market 24%):
#  the college read is NOT a coin-flip finder - blind 2024-26 (learned before 7/2024, 1,885 priced games), the side the
#  read liked 10+ points more than the market won 37.7% (10-15 pts, market said 37.5%), 34.6% (15-20, market 33.9%),
#  29.8% (20-25, market 30.8%), 25.6% (25+, market 23.7%) while the read called each near 50%. Every 5+ bucket lost at
#  the close (-8% to -22%); the tune's own college trust is 0.0 blind / 0.02 live. A capped 12 cleared SPOT_MIN_TOTAL
#  alone, through a fade - the market is right when the gap is huge, so it's a trap, like the NFL's.


def spot_gap(lg, own, mk):
    """The engine's read over the price, in win-% points, as the spots weigh it: capped at sports.OWN_CAP, and in the
    SPOT_TRAP leagues a read past the cap counts nothing at all (the market is the one that's right there)."""
    gap = own - mk
    if lg == "ncaaf":
        return min(gap, NCAAF_GAP_MAX)
    cap = sports_own_cap()
    if gap * 100 > cap:
        return 0.0 if lg in SPOT_TRAP else cap / 100
    return gap


LEAD_W = {"win_pct": 0.015, "neutral": 0.015, "win_streak": 0.01, "go4": 0.01, "style": -0.02, "rain": 0.015}
#  rain (10/1 audit - standing on fair prices, never wired till now): college dogs with rain / snow in the forecast,
#  outdoors (0.5+, early_round3's cut) +8.1% on 822, the engine liking them +10.9%, 5 of 6 seasons


def lead_weights(games, g, side, other, lg, own, mk):
    """The believed-but-unproven leads, weighed in (the owner, 10/1: "the engine needs all the good things we found -
    even the ones you couldn't prove - for the early plays too"): a .700+ college dog, a neutral-site dog the engine
    likes, an NFL dog on a 3+ win streak, 4th-down nerve (NFL), college coaching style. Small weights, never a trigger."""
    try:
        import sports
        mo = sports._dog_more(games, g, side, other, lg) or {}
    except Exception:                                        # noqa: BLE001 - extra facts never block a play
        return 0.0
    w = 0.0
    if lg == "ncaaf" and (mo.get("win_pct") or 0) >= 0.70:
        w += LEAD_W["win_pct"]
    if mo.get("neutral") and own > mk:
        w += LEAD_W["neutral"]
    if lg == "nfl" and (mo.get("win_streak") or 0) >= 3:
        w += LEAD_W["win_streak"]
    gap = mo.get("go4_gap")
    if lg == "nfl" and gap is not None:
        import sports_go4
        w += -LEAD_W["go4"] if gap <= sports_go4.GAP_LO else LEAD_W["go4"] if gap >= sports_go4.GAP_HI else 0.0
    if lg == "ncaaf" and (mo.get("conservative") or mo.get("fast")) and not _style_off(g):
        w += LEAD_W["style"]                                 # (🧾 12/22 audit: off with the board's -2 - the wrong way)
    try:
        wet = str(g.get("indoor")) != "1" and float(g.get("wx_rain") or 0) >= 0.5
    except (TypeError, ValueError):
        wet = False
    if lg == "ncaaf" and wet:
        w += LEAD_W["rain"]
    return round(w, 4)


def _style_off(g):
    """🏈 (12/22 audit) the college coaching-style weight is off for this game (sports.NCAAF_STYLE_OFF_FROM)?"""
    try:
        import sports
        return bool(sports.NCAAF_STYLE_OFF_FROM and _pt_day_of(_t(g["start"])) >= sports.NCAAF_STYLE_OFF_FROM)
    except Exception:                                        # noqa: BLE001 - unknown = the old rule
        return False


def week_start(now):
    """This betting week's start: the latest Tuesday 00:00 PT."""
    loc = now.astimezone(PT)
    d = loc.date() - timedelta(days=(loc.weekday() - 1) % 7)
    return datetime(d.year, d.month, d.day, tzinfo=PT)


def pick_spots(cands, st, now, have=()):
    """The best SPOT_MAX_WEEK a week (the owner, 10/1: "the most confident ones" - two): ranked by the engine's whole
    weighed total (its own read + the spots - the fades), never one factor. Before Tuesday 6 AM PT it waits for the whole slate (the NFL's numbers come after
    Monday night) - unless a play's early window would close first."""
    ws = week_start(now)
    loc = now.astimezone(PT)
    d = loc.date() + timedelta(days=(1 - loc.weekday()) % 7)        # the coming Tuesday (today, on a Tuesday)
    slate = datetime(d.year, d.month, d.day, SPOT_SLATE_HOUR_PT, tzinfo=PT)
    if SPOT_MAX_WEEK is not None and loc.weekday() in (5, 6, 0, 1) and now < slate:   # (a cap: hold for Tuesday's
        #                                                   full slate to rank it - no cap: post it now, before it moves)
        cands = [c for c in cands if c.get("fair_at") and _t(c["fair_at"]) + timedelta(hours=SPOT_WINDOW_H) < slate]
    cands = [c for c in cands if c["game_id"] not in have]   # (10/1 bug check: an already-posted game used a slot)
    taken = sum(1 for p in st.get("picks", []) if p.get("spot") and p.get("posted") and _t(p["posted"]) >= ws)
    room = len(cands) if SPOT_MAX_WEEK is None else max(0, SPOT_MAX_WEEK - taken)
    cands.sort(key=lambda c: -(c.get("score") or 0))          # everything weighed together - the best total first
    return cands[:room]


def min_one(games, st, now, injuries, own_of, have=()):
    """The owner, 10/1: "one minimum, two max." A week with no early play yet: from Wednesday 6 AM PT, the engine's best
    weighed dog (+100..+220, the engine not fighting it, everything weighed - its read, the spots, the fades, the leads)
    for an upcoming game this week, ½u. Never on its own game day; never a total that says it's overpriced."""
    ws = week_start(now)
    if not SPOT_MIN_WEEK:
        return []                                           # (10/1: paused - the owner: "I don't want to force early
        #                                                     plays if the algorithm doesn't believe")
    if sum(1 for p in st.get("picks", []) if p.get("spot") and p.get("posted") and _t(p["posted"]) >= ws) >= SPOT_MIN_WEEK:
        return []                                           # (the week already has its early play)
    loc = now.astimezone(PT)
    if ((loc.weekday() - 1) % 7, loc.hour) < (MIN_ONE_FROM[0] - 1, MIN_ONE_FROM[1]):
        return []                                            # (Tuesday's slate gets the first shot)
    nxt = ws + timedelta(days=7)
    cands = [c for c in spot_scan(games, now, injuries, own_of, any_dog=True)
             if c["game_id"] not in have and _t(c["start"]) < nxt and (c.get("score") or 0) > 0]
    cands.sort(key=lambda c: -(c.get("score") or 0))
    out = cands[:SPOT_MIN_WEEK]                             # the minimum one: the best weighed dog
    out += [c for c in cands[SPOT_MIN_WEEK:SPOT_MAX_WEEK or len(cands)] if c["score"] >= SPOT_MIN_TOTAL]   # a 2nd if it clears
    for c in out:                                           # the normal bar too ("one minimum, two max")
        c["spot"] = "best"                                  # (10/1 audit: a backup pick skipped the spots' own window -
    return out                                              # it counts as the engine's best dog, never in a spot's record)


# ---------------------------------------------------------------- 🏀 THE NBA OPENING-LINE PLAY (the owner OK'd it 10/23)
BOARD_PATH = os.path.join(sd.DATA, "picks.json")
NBA_OPEN_READS = (
    "🧠 {t} at {pr} on the first number.",                       # (11/19: never our number against the line makers')
    "🧠 We took {t} at {pr} the hour the line went up.",
    "🧠 First number up: {t} at {pr}.",
)


def board_sides(path=None):
    """{game id: side} of every pick on the board (Lock / Dog / plays / leans / night picks), any day - an early play never
    takes the other side of a pick we have (sports_live.never_against_us's rule, the owner 10/8). The 🌍 under takes no
    side, so a total never locks a game."""
    out = {}
    try:
        with open(path or BOARD_PATH) as f:
            for pk in json.load(f):
                if pk.get("status") == "void":
                    continue
                for leg in pk.get("legs") or []:
                    if leg.get("market") != "total" and leg.get("game_id") and leg.get("side") in ("home", "away"):
                        out.setdefault(leg["game_id"], leg["side"])
    except (OSError, ValueError, TypeError):
        pass
    return out


def nba_open_why(c, fx):
    """The card's one line, every piece a fact (the owner: never vague): the read at the open, then the records, the last
    game's margin, the rest. No win % (10/7). -> the wordings (pick_wording takes one no open card is using)."""
    me, pr = c["team"], (f"+{c['odds']}" if c["odds"] > 0 else str(c["odds"]))
    bits = []
    #   👍 11/18 (cards_1118 - the owner, 11/17: "we can't be saying nothing bad about the Capitals when we're picking
    #   them in the one-liner"): this line read "Grizzlies are 6-3, Raptors 5-4; Grizzlies lost their last by 31" and
    #   "Pelicans lost their last by 6" - a knock on our own side under the pick. Every piece now argues for us: the
    #   records only when ours is the better one, OUR last game only when we won it, THEIR last game only when they
    #   lost it, the back-to-back only when it is theirs.
    _ws = lambda r: (lambda a: a[0] / max(1, a[0] + a[1]))([int(x) for x in str(r).split("-")[:2]])   # noqa: E731
    if fx.get("rec") and fx.get("opp_rec") and _ws(fx["rec"]) > _ws(fx["opp_rec"]):
        bits.append(f"{me} are {fx['rec']}, {c['opp']} {fx['opp_rec']}")
    if fx.get("last") and str(fx["last"]).startswith("won"):
        bits.append(f"{me} {fx['last']}")
    if fx.get("opp_last") and str(fx["opp_last"]).startswith("lost"):
        bits.append(f"{c['opp']} {fx['opp_last']}")
    if fx.get("rest") is not None and fx.get("opp_rest") is not None and fx["rest"] != fx["opp_rest"] \
            and fx["opp_rest"] == 1:
        #   (11/16 EVERY FACT TRUE: the 11/7 Pelicans card read "2 days off to Clippers's 4" - the 11/15 rule
        #    (sports_breakdown_v24.REST_B2B_ONLY: in the NBA a card talks rest ONLY on a back-to-back; the 10/30 study:
        #    the rested NBA favorite loses to its price) never reached this line. Now the back-to-back, or nothing.)
        tired = me if fx["rest"] == 1 else c["opp"]
        bits.append(f"{tired} played the night before")
    fact = ("; ".join(bits) + ".") if bits else ""
    return [(r.format(t=me, pr=pr) + (" " + fact if fact else "")).strip() for r in NBA_OPEN_READS]


def nba_open_weigh(games, facts=None):
    """🏀 10/29 (the owner: "plug everything in the engine that needs to be plugged in"): the board's NBA dog weights on
    the opening-line read - `weigh(gid, side, ml)` for sports_nba_open.best_tonight. A plus-money side gets what the
    board's dog score adds for the same facts (sports.nba_dog_weights - the 10/21 twenty studies, the 10/28 12+ game
    slate +2 (the slate = every game scheduled that night, priced or not - the schedule is known when the line opens)
    and the favorite's soft next game -2 - and the 10/25 cold dog -2, sports.cold_dog), capped at ±STUDY_CAP like
    every stack of studies on one dog (the owner, 10/2), in win-% points / 100. A favorite gets 0 (the studies are dog
    studies). `facts` (a dict) keeps each side's dog facts for the card. Never a trigger: the model's 37-factor read
    plus these weights has to clear the 4-point bar together."""
    import sports
    facts = facts if facts is not None else {}

    def weigh(gid, side, ml):
        if ml is None or ml < 100:
            return 0.0
        g = games.get(gid)
        if not g:
            return 0.0
        other = "away" if side == "home" else "home"
        try:
            mo = sports._dog_more(games, g, side, other, "nba") or {}
            c = {"league": "nba", "market": "ml", "odds": ml, "dog_more": mo, "home": side == "home",
                 "season_games": mo.get("games_in")}
            pts = sports.nba_dog_weights(c) - (sports.COLD_DOG_PTS if sports.cold_dog("nba", mo) else 0)
        except Exception:                                    # noqa: BLE001 - no facts = no weight, never a crash
            return 0.0
        facts[(gid, side)] = mo
        return max(-sports.STUDY_CAP, min(sports.STUDY_CAP, pts)) / 100.0
    return weigh


def nba_key_hole(g, side, inj):
    """🏀 the early rule's injury check for an NBA side (the owner, 10/1: never an early play on a side with a key player
    out or questionable): the KEY men (sports.nba_key_man - the 10/28 definition: a top-3 scorer over the last 10 box
    scores or a verified starter; a team with no box scores keeps every man key) on this side who are out / doubtful
    (short term - a season-long absence is in the team's results already) or questionable / day-to-day right now.
    [] = clear. (10/29: sports.hurt returns [] for every NBA side with box scores since 10/28 - the board WEIGHS NBA
    absences - so the opening-line play had no key-man check at all.)"""
    import sports
    rows = sd._team_rows(inj, g[side], g.get(f"{side}_name"))
    out = []
    for r in rows:
        s = (r[2] or "").lower()
        hole = (any(x in s for x in sd.SHORT_TERM) and "season" not in s) or any(x in s for x in sd.UNSURE)
        if hole and sports.nba_key_man(g, side, r[0]):
            out.append(r[0])
    return out


def nba_open_scan(games, st, now=None, injuries=None, have=(), board=None, model=None):
    """🏀 -> the NBA opening-line candidates right now (sports_nba_open.best_tonight): for every slate date AFTER today
    (never game day - the early rule; the line history says every regular-season NBA price so far landed the night
    before or earlier, 0 of 79 on game day) within AHEAD_D, the ONE side the model's read PLUS the board's NBA dog
    weights (nba_open_weigh) likes best at the price now - the first price we hold (ESPN posts the NBA 1-4 days out;
    sd.record_lines keeps every hour's). It posts only when: both teams' last games are over (ready - a fair price),
    the price hasn't already run MOVED_MAX+ toward us, the side has no injury hole (sports.hurt, and no KEY man out or
    questionable - nba_key_hole; no report = UNKNOWN = no play), we hold no pick on the other side (board_sides / an
    open early play), and that slate has no 🏀 play yet (one a night, the #2 side loses). When the night's #1 side isn't
    bettable yet (its team plays tonight), nothing posts for that night - never the #2."""
    now = now or datetime.now(timezone.utc)
    if "nba_open" in SPOTS_OFF:
        return []
    today = now.astimezone(PT).date()
    up = [g for g in games.values() if g.get("league") == "nba" and g.get("status") == "pre" and str(g.get("stype")) == "2"
          and g.get("tbd") != "1" and str(g.get("ml_home", "")) != "" and str(g.get("ml_away", "")) != "" and g.get("start")]
    up = [g for g in up if today < _t(g["start"]).astimezone(PT).date() <= today + timedelta(days=AHEAD_D)]
    if not up:
        return []
    import sports_nba_open as no
    import sports
    tab = no.table(games)
    model = model or no.current(games, now, tab=tab)
    if not model:
        return []
    taken = {p.get("date") or no._us_date(p["start"]).isoformat() for p in st.get("picks", []) if p.get("spot") == "nba_open"}
    taken |= {p.get("date") or no._us_date(p["start"]).isoformat() for p in st.get("pulled") or []
              if p.get("spot") == "nba_open" and p.get("start") and not repost_ok(p, now)}   # (a pulled night stays
    #                                                                                            quiet - never the #2)
    board = board_sides() if board is None else board
    sched = _schedule(games)
    inj = (injuries or {}).get("nba")
    dog_facts = {}
    weigh = nba_open_weigh(games, dog_facts)                 # 🏀 10/29: the board's NBA dog weights ride on the read
    out = []
    for d in sorted({tab[g["id"]]["date"] for g in up if g["id"] in tab}):   # the slate nights (the table's US dates)
        if d in taken:
            continue
        c = no.best_tonight(games, d, model, tab=tab, weigh=weigh)
        if not c:
            continue
        g = games.get(c["game_id"])
        if not g or c["game_id"] in have or _t(g["start"]) < now + timedelta(hours=LEAD_H):
            continue
        r = ready(sched, g)
        if r and now < r:
            continue                                         # a team plays before this: not a fair price yet (no #2)
        if board.get(c["game_id"], c["side"]) != c["side"]:
            continue                                         # never against a pick we hold
        if moved_toward(_int(g.get(f"ml_{c['side']}_open")), c["odds"]) > MOVED_MAX:
            continue                                         # the money already took the open's value
        if injuries is not None and inj is None:
            continue                                         # no NBA injury report = UNKNOWN, never a play
        if inj is not None and (not sd.covered(inj, "nba", g[c["side"]], c["team"]) or sports.hurt(g, c["side"], {"nba": inj})):
            continue                                         # a banged-up side (the hoops 2+ out / 4+ questionable rule)
        if inj is not None and nba_key_hole(g, c["side"], inj):
            continue                                         # a KEY man out / questionable on our side (the early rule;
            #                                                  the 10/28 key-man definition - never every player)
        fx = no.facts(tab[c["game_id"]], c["side"])
        whys = nba_open_why(c, fx)
        mo = dog_facts.get((c["game_id"], c["side"])) or {}
        c.update(league="nba", spot="nba_open", spots=["nba_open"], fades=[], why=whys[0], whys=whys,
                 fair_at=r.strftime("%Y-%m-%dT%H:%MZ") if r else None, open=_int(g.get(f"ml_{c['side']}_open")),
                 slate=mo.get("slate"), dog_more={k: mo[k] for k in ("slate", "opp_next_soft", "record", "lose_streak")
                                                  if k in mo})
        out.append(c)
    return out


SPOT_QUIT = {"blowout": (25, 0.35),    # 💥 11/11 (the Fable book study, under the owner's 11/11 "wire anything you and Fable
#                                         recommend"): the blowout spot was 3-11 live - judged at 25 graded: under 35% won =
#                                         it stops posting, like a paused spot (the owner can turn it back on).
             "nba_open": (20, 0.40),   # 🧾 11/16 FABLE - WHY WE LOSE (results/studies/forensics_1116/cause_out.txt): the two
             "hammered": (20, 0.25)}   # early spots still running with a losing live record and NO judge. The 🏀 NBA
#   opening-line play is 3-5, -1.5u live (its prices need ~47%); its one test on seasons nothing saw - the paid 2020-23
#   odds - lost (-6.9% on 361 at the earliest price, 11/2), and the 11/12 one-voice rule has let none post since. The
#   hammered spot (the money came 4+ points to the dog since the first fair number) is 1-4, -0.5u, all five college (0-3
#   on 11/7, all three posted before the fresh-number / one-voice rules; its prices need ~31%). (The 11/15 sizing study's
#   "HAMMERED" row - e4_spots_paid - graded a dog that LOST BY 21+ its last game, a different thing; the live spot has
#   no row on the paid history yet.) Neither record proves anything (3.7 and 1.6 wins were expected) - so no pause, a JUDGE like every other test
#   play's: at 20 graded, the NBA opening-line play under 40% won / the hammered spot under 25% = no more posts (the
#   owner can turn either back on).


def spot_off(spot, start=None):
    """A paused spot: in SPOTS_OFF, or dated off (SPOTS_OFF_FROM) for a game on / after its Pacific day (`start`: the
    game's start, a datetime or the stored string; none = the date can't be read = paused)."""
    if spot in SPOTS_OFF:
        return True
    d = SPOTS_OFF_FROM.get(spot)
    if not d:
        return False
    try:
        st_ = _t(start) if isinstance(start, str) else start
        return st_ is None or _pt_day_of(st_) >= d
    except (ValueError, TypeError):
        return True


def spot_quit(st, spot):
    """A spot's judge (SPOT_QUIT): its own graded record at n+ and under the win rate = no more posts."""
    if spot not in SPOT_QUIT:
        return False
    w, l_, _ = spot_record(st).get(spot, (0, 0, 0.0))
    n, r = SPOT_QUIT[spot]
    return w + l_ >= n and w / (w + l_) < r


def spot_record(st):
    """{spot: (won, lost, units)} - each spot's own live record (the owner: the real ones show)."""
    out = {}
    for p in st.get("picks", []):
        if not p.get("spot") or p.get("result") not in ("won", "lost"):
            continue
        w, l_, u = out.get(p["spot"], (0, 0, 0.0))
        uu = units(p)
        if p["result"] == "won":
            out[p["spot"]] = (w + 1, l_, u + uu * (_dec(p["odds"]) - 1))
        else:
            out[p["spot"]] = (w, l_ + 1, u - uu)
    return out


# ---------------------------------------------------------------- 🌙 THE SPREAD STACK PLAY, THE NIGHT BEFORE (12/22 audit)
STACK_NIGHT_FROM = "2026-12-24"    # 🌙 12/22 - THE FULL ENGINE AUDIT, part C (results/studies/audit_1222/C_market c3 / c3b; the
STACK_NIGHT_HOUR_PT = 20           # owner, 12/22: "Wire in whatever Fable finds, don't ask me" - his OK for an earlier post).
STACK_NIGHT_JUDGE = (40, 0.3)      # THE ONE THING IN THE AUDIT THAT CLEARS: the college hoops spread stack play's number is
STACK_NIGHT_FACTS = 4              # best the NIGHT BEFORE. The stack reads nothing about the line (the top scorer who sat,
#   three-point luck, the hot-ATS gap, the glass, the tune-up, the deep team's second day) - all of it is known when the
#   number first goes up - and the market then moves TO the stack's side: the pool's moneyline open -> close +1.44 no-vig
#   points on 758 (t +9.3; halves +1.12 / +2.01; 4 of 4 seasons +0.94 / +1.30 / +2.00 / +2.06), every other side -0.05 on
#   21,270, the mirror -1.36 on 858. On this season's tape, the spread itself: 8 PM the night before is +0.40 points
#   better than 8 AM (42 of 48 games had a number up; 16 better / 5 worse), the 41 posted plays +0.41 against the number
#   we took, a control of 3,579 sides 0.00 (a random 48 moved as far 6 of 2,000). A point on the pool is worth about 3
#   points of ROI (the close +8.5%, half a point better +10.7%, a point better +13.9%, a point WORSE +1.7%).
#   THE RULE: for a game on / after STACK_NIGHT_FROM (Pacific day), from STACK_NIGHT_HOUR_PT (8 PM PT) the night before
#   until midnight, the SAME play the 8 AM board would post - sports.ncaab_stack_plays on the board's own rows for the
#   game day: the stack +0.05, the price check, never a trap, never a side the injury rules hold or one still waiting on
#   news, every pre-post pick check - goes up in the early box at the SAME size (½u; 1u on 3+ weights, sports.
#   ncaab_stack_1u_ok), under the SAME cap a night (sports.ncaab_stack_play_cap - the night-before plays and the 8 AM
#   board's count together; the board never doubles one: sports.EARLY_ONE_SIDE_FROM). NEVER on a game where either team
#   played (or plays) the night before - its last box is not in, the read is not the 8 AM read: those wait for the 8 AM
#   board as today. Never on a held side's first clean read (the hold memory is read, never written). The injury watch
#   runs on the row like every early play; the pick, its number and its units never change once posted.
#   THE JUDGE: every row is stamped with the 8 AM number of its game day (line_8am - the first run from 8 AM PT while
#   the game has not started); at STACK_NIGHT_JUDGE[0] stamped rows the average must be STACK_NIGHT_JUDGE[1]+ points
#   better than 8 AM, or the night post is off and the play goes back to the 8 AM board (stack_night_quit). Its W-L
#   record is its own line (SPOTS "stack_night"); the spread stack play's 100-graded judge keeps reading the board's.
#   WHAT IS THIN, said plainly: the spread's own clock is ONE season of tape (48 games, 41 live plays); the history
#   that holds in both halves is the moneyline's path on the same sides. None in STACK_NIGHT_FROM = off.


def side_line(g, side):
    """The spread on `side` ("home" / "away") in a game's file right now - None without one."""
    try:
        v = float((g or {}).get("spread_home"))
    except (TypeError, ValueError):
        return None
    return v if side == "home" else -v


def _mk_word(p):
    """The small market word beside an early row's team: 'ML', or a spread's number ('+4.5')."""
    if p.get("market") == "spread" and p.get("line") is not None:
        return f'{float(p["line"]):+g}'
    return "ML"


def _game_day(p):
    try:
        return _t(p["start"]).astimezone(PT).date().isoformat()
    except (KeyError, TypeError, ValueError):
        return ""


def stack_night_count(rows, iso):
    """How many night-before stack plays are up for this Pacific game day (a voided one never counts)."""
    return sum(1 for p in rows or [] if p.get("spot") == "stack_night" and p.get("result") != "void" and _game_day(p) == iso)


def stack_night_gain(p):
    """Points our number beat the 8 AM number by (+ = we hold more points than 8 AM gave) - None without the stamp."""
    if p.get("spot") != "stack_night" or p.get("line") is None or p.get("line_8am") is None:
        return None
    return round(float(p["line"]) - float(p["line_8am"]), 2)


def stack_night_record(st):
    """(rows with the 8 AM stamp, their average gain in points, better, worse) - the night post's judge."""
    v = [x for x in (stack_night_gain(p) for p in st.get("picks") or []) if x is not None]
    if not v:
        return 0, 0.0, 0, 0
    return len(v), round(sum(v) / len(v), 2), sum(x > 0 for x in v), sum(x < 0 for x in v)


def stack_night_quit(st):
    """The night post's judge: STACK_NIGHT_JUDGE[0]+ stamped rows averaging under STACK_NIGHT_JUDGE[1] points better
    than the 8 AM number = no more night posts (the play goes back to the 8 AM board)."""
    n, avg, _, _ = stack_night_record(st)
    return n >= STACK_NIGHT_JUDGE[0] and avg < STACK_NIGHT_JUDGE[1]


def played_night_before(games, g, day):
    """Does either team of this game have ANOTHER game on the Pacific day before `day` (played or still to play)? Its
    last box is not in the night before - the stack is not the 8 AM stack. Unknown teams = True (it waits)."""
    prev = day - timedelta(days=1)
    teams = {str(g.get("home") or ""), str(g.get("away") or "")} - {""}
    if len(teams) != 2:
        return True
    for x in games.values():
        if x.get("league") != g.get("league") or x.get("id") == g.get("id"):
            continue
        if not teams & {str(x.get("home") or ""), str(x.get("away") or "")}:
            continue
        try:
            if _t(x["start"]).astimezone(PT).date() == prev and x.get("status") not in ("void", "postponed", "canceled", "cancelled"):
                return True
        except (KeyError, TypeError, ValueError):
            return True
    return False


def stack_night_8am(st, games, now):
    """Stamp each open night-before stack play with its game day's 8 AM number (line_8am / odds_8am / at_8am): the
    first run from 8 AM PT on its Pacific game day while the game has not started. Facts for the judge - never the pick."""
    local = now.astimezone(PT)
    n = 0
    for p in st.get("picks") or []:
        if p.get("spot") != "stack_night" or p.get("result") or p.get("line_8am") is not None:
            continue
        g = games.get(p.get("game_id")) or {}
        if _game_day(p) != local.date().isoformat() or local.hour < 8 or g.get("status") != "pre":
            continue
        ln = side_line(g, p.get("side"))
        if ln is None:
            continue
        p["line_8am"], p["at_8am"] = ln, now.strftime("%Y-%m-%dT%H:%MZ")
        o = _int(g.get(f"spread_{p['side']}_odds"))
        if o:
            p["odds_8am"] = o
        n += 1
        print(f"   🌙 night-before stack: {p.get('team')} posted {float(p['line']):+g}, the 8 AM number {ln:+g} "
              f"({stack_night_gain(p):+g} pts)", flush=True)
    if n:
        k, avg, b, w = stack_night_record(st)
        print(f"   🌙 night-before stack vs 8 AM: {avg:+.2f} pts on {k} (better {b} / worse {w}; judge at "
              f"{STACK_NIGHT_JUDGE[0]}: under {STACK_NIGHT_JUDGE[1]:+g} = back to 8 AM)", flush=True)
    return n


def _stack_card(leg, games, model, injuries, st, elo=None):
    """(the line under the pick, up to STACK_NIGHT_FACTS fact lines) for a night-before stack play - the board's own
    card writer on the board's own leg; ('', []) when it can't write one (the row then says its spot, nothing made up)."""
    try:
        import sports
        import sports_breakdown
        import sports_model as sm_
        used = {t for p in st.get("picks") or [] if not p.get("result") for t in p.get("bd_tags") or []}
        leg["tier"] = "value"
        if elo is not None and not elo:
            elo.update(sm_.ratings(games, model))            # (built once a run, shared by the night's rows)
        lines = sports_breakdown.breakdown(leg, games, elo if elo else sm_.ratings(games, model), injuries, used) or []
        facts = [x for x in lines if isinstance(x, str) and "Bottom line" not in x and not x.startswith("⚠️")]
        return str(leg.get("why_line") or ""), facts[:STACK_NIGHT_FACTS]
    except Exception as e:                                   # noqa: BLE001 - the words never block the play
        print(f"   night-before stack: no card for {leg.get('team')}: {str(e)[:80]}", flush=True)
        return "", []


def stack_night(games, model, injuries, st, now, cache=None, board_path=None):
    """🌙 -> the NEW night-before college hoops spread stack plays (rows for the early box) - see STACK_NIGHT_FROM."""
    if not STACK_NIGHT_FROM or not ON:
        return []
    local = now.astimezone(PT)
    if local.hour < STACK_NIGHT_HOUR_PT:
        return []
    day = local.date() + timedelta(days=1)
    iso = day.isoformat()
    if iso < STACK_NIGHT_FROM or "stack_night" in SPOTS_OFF:
        return []
    import copy
    import sports
    if not sports.NCAAB_STACK_PLAY_ON or iso < sports.NCAAB_STACK_PLAY_FROM or iso in getattr(sports, "HOLD_DAYS", ()):
        return []
    try:
        with open(board_path or BOARD_PATH) as f:
            board = json.load(f)
    except (OSError, ValueError, TypeError):
        board = []
    if sports.ncaab_stack_play_quit(board) or stack_night_quit(st):
        return []
    on_board = sum(1 for p in board if p.get("stack_play") and p.get("date") == iso and p.get("status") != "void")
    cap_ = sports.ncaab_stack_play_cap(iso, board, st.get("picks"))   # (🏀 12/23: no nightly cap unless its judge tripped)
    room = cap_ - stack_night_count(st.get("picks"), iso) - on_board
    if room <= 0:
        return []
    injuries = dict(injuries or {})
    if injuries.get("ncaab") is None:                        # (the early run reads the leagues its spots need - this
        injuries["ncaab"] = sd.fetch_injuries("ncaab")       #  play needs college hoops' report like the 8 AM board)
    cache = cache if cache is not None else {}
    key = (day, "ncaab-inj")                                 # (a row built without college hoops' report is not the board's)
    if key not in cache:
        cache[key] = sports.relist_hold(sports.candidates(games, model, now, day, injuries), games, now)   # (🔀 12/23)
    rows = [c for c in cache[key] if not any("(not in our data)" in w for w in c.get("waiting") or [])]
    try:                                                     # (the board's own holds - read, never written)
        sports.hold_memory(rows, {"hold_seen": copy.deepcopy((model or {}).get("hold_seen") or {})}, now, iso)
        sports.susp_hold(rows)
        gaps = sports.data_gaps(games, rows, now)
        rows = [c for c in rows if not any((c["league"], (games.get(c["game_id"]) or {}).get(s_)) in gaps
                                           for s_ in ("home", "away"))]
    except Exception as e:                                   # noqa: BLE001 - a hold we can't read = no night post
        print(f"   night-before stack: the board's holds could not be read ({str(e)[:80]}) - nothing posts tonight", flush=True)
        return []
    pool = [c for c in rows if not c.get("hurt") and not c.get("waiting")]
    taken = {p.get("game_id") for p in st.get("picks") or [] if p.get("side") in ("home", "away") and p.get("result") != "void"} \
        | set(board_sides(board_path))
    out, elo = [], {}
    for c in sports.ncaab_stack_plays(pool, taken):
        if room <= 0:
            break
        g = games.get(c["game_id"]) or {}
        try:
            if g.get("status") != "pre" or _t(g["start"]).astimezone(PT).date() != day:
                continue
        except (KeyError, TypeError, ValueError):
            continue
        if played_night_before(games, g, day):
            print(f"   🌙 night-before stack: {c.get('team')} {c.get('line'):+g} waits for 8 AM - a team in this game "
                  f"plays the night before", flush=True)
            continue
        leg = copy.deepcopy(c)
        try:
            chk = sports.pick_checks({"kind": "early", "legs": [leg]}, games, injuries, now, unit=True)
        except Exception as e:                               # noqa: BLE001
            chk = [("checker", "fail", str(e)[:80])]
        bad = [f"{n_} - {w_}" for n_, r_, w_ in chk if r_ == "fail"]
        if bad:
            print(f"   🌙 night-before stack held by the pick check: {c.get('team')} {c.get('line'):+g}: {'; '.join(bad)}", flush=True)
            continue
        one_u = sports.ncaab_stack_1u_ok(leg, iso, board)
        why, facts = _stack_card(leg, games, model, injuries, st, elo)
        row = {"game_id": c["game_id"], "league": "ncaab", "market": "spread", "side": c["side"], "line": float(c["line"]),
               "team": c.get("team"), "opp": c.get("opp"), "odds": int(c["odds"]), "start": g["start"],
               "spot": "stack_night", "spots": ["stack_night"], "fades": [],
               "stack": c.get("spread_stack"), "stack_n": c.get("spread_stack_n"), "stack_1u": bool(one_u),
               "units": sports.NCAAB_STACK_1U_UNITS if one_u else sports.NCAAB_STACK_PLAY_UNITS,
               "bd_tags": list(leg.get("bd_tags") or []),
               "nth": int(cap_ - room + 1),                  # (🏀 12/23: its place in the night - the no-cap judge)
               "posted": now.strftime("%Y-%m-%dT%H:%MZ"), "result": None}
        if why:
            row["why"] = why
        if facts:
            row["facts"] = facts
        inj = (injuries or {}).get("ncaab")
        if inj is not None:                                  # already out at post (priced in): the watch flags NEW outs
            row["out_at_post"] = [r[0] for r in sd.team_key_out(inj, g.get(c["side"]), c.get("team"), "ncaab")]
        out.append(row)
        taken.add(c["game_id"])
        room -= 1
        print(f"   🌙 night-before stack: {c.get('team')} {float(c['line']):+g} ({c.get('odds')}) - stack "
              f"{c.get('spread_stack') or 0:+.2f} on {c.get('spread_stack_n') or 0} weights, {row['units']:g}u, posted "
              f"{local.strftime('%-I:%M %p')} PT for {iso} (the 8 AM number gets stamped tomorrow)", flush=True)
    return out


def now_line(p, games):
    """📈 Got it at -> now (the owner, 10/5: "put what we got in the early value plays for and what they move to now"):
    one line under an early card - the price we got, the price now, and what the move means. '' with no price now."""
    g = (games or {}).get(p.get("game_id")) or {}
    if not g or p.get("result") or g.get("status") not in (None, "pre") or not p.get("side") or p.get("odds") is None:
        return ""
    am = lambda o: f"+{o}" if o > 0 else str(o)               # noqa: E731
    if p.get("market") == "total":                           # 🌍 the under / ⛰️ the over: the number (and its price) now
        over = p.get("side") == "over"
        tot, o = g.get("total"), _int(g.get("over_odds" if over else "under_odds"))
        try:
            tot = float(tot)
        except (TypeError, ValueError):
            return ""
        if o is None:
            return ""
        better = tot > p["line"] if over else tot < p["line"]      # (11/3: an over beats the number when it goes UP)
        call = ("🔥 we beat the number" if better else
                f"👀 the number went {'down' if over else 'up'}" if tot != p["line"] else "")
        return (f"📈 Got it at {p['line']:g} ({am(p['odds'])}) ➜ now {tot:g} ({am(o)})"
                + (f" · {call}" if call else " · hasn't moved"))
    if p.get("market") == "spread":                          # 🌙 12/22: the number we took -> the number now
        ln = side_line(g, p["side"])
        if ln is None or p.get("line") is None:
            return ""
        if ln == p["line"]:
            return f"📈 Got it at {p['line']:+g} ({am(p['odds'])}) ➜ still {ln:+g} · hasn't moved"
        return (f"📈 Got it at {p['line']:+g} ({am(p['odds'])}) ➜ now {ln:+g} · "
                + ("🔥 we beat the number" if p["line"] > ln else "👀 the number went the other way"))
    now_odds = _int(g.get(f"ml_{p['side']}"))
    if now_odds is None:
        return ""
    if now_odds == p["odds"]:
        return f"📈 Got it at {am(p['odds'])} ➜ still {am(now_odds)} · hasn't moved"
    opp = _int(g.get(f"ml_{'away' if p['side'] == 'home' else 'home'}"))
    call = label({**p, "key_out": None}, now_odds, opp)
    return f"📈 Got it at {am(p['odds'])} ➜ now {am(now_odds)}" + (f" · {call}" if call else "")


_REC_RE = re.compile(r"\b\d+-\d+\b")


_LIVE_ONLY = re.compile(r"^(\d+-\d+) since we started betting it\.?$")


def fresh_facts(facts, why=""):
    """An early row's fact lines minus what its why line already said (11/12 audit: the ⛰️ altitude over's row read
    "college overs 4,600+ feet up are 499-342 since 2018" in the why and again as a fact - never the same line twice on
    a card). A clause whose records (W-L) are all in the why goes; what's left of the line stays ("3-1 since we started
    betting it")."""
    out = []
    for x in facts or []:
        keep = [c for c in x.split(", ") if not (_REC_RE.search(c) and all(r in (why or "") for r in _REC_RE.findall(c)))]
        if keep:
            s = ", ".join(keep)
            m = _LIVE_ONLY.match(s)
            if m:                                            # (11/19 sweep: the leftover read "2-0 since we started
                w_, l_ = (int(x) for x in m.group(1).split("-"))   # betting it" - a line with no subject; a losing
                if w_ <= l_:                                 #  live record is never a line at all - the records live
                    continue                                 #  in the records)
                s = f"We're {m.group(1)} on this play since we started betting it"
            out.append(s if len(keep) == len(x.split(", ")) else s[:1].upper() + s[1:])
    return out


def card_facts(p):
    """An early row's fact lines as they stand now (🔄 11/17 sweep: the 🏀 NBA over drops a man who is no longer out)."""
    if p.get("spot") == "nba_out_over" and p.get("back"):
        try:
            import sports_nba_out
            return sports_nba_out.card_facts(p)
        except Exception:                                    # noqa: BLE001
            pass
    return p.get("facts") or []


def sync_starts(st, games):
    """🕐 11/19 sweep - A GAME THAT MOVED: an early play posts days ahead and kept the start time it posted with. When
    the league moves the game (a flexed kickoff, a time set on a 'TBD' game, a new date) the row kept saying the old
    day and hour - and the early box / the 🎯 game-day box put it on the wrong day. Every run an OPEN row takes the
    schedule's start as it reads now (never a time that isn't set - tbd); the old one is kept as 'start_was'. The pick
    never changes. Returns the rows moved."""
    moved = []
    for p in st.get("picks") or []:
        g = (games or {}).get(p.get("game_id"))
        if p.get("result") or not g or g.get("status") != "pre" or g.get("tbd") == "1":
            continue
        new = g.get("start")
        if new and p.get("start") and new != p["start"]:
            p.setdefault("start_was", p["start"])
            print(f"   🕐 early play's game moved: {p.get('team')} {p.get('odds')} {p['start']} -> {new}", flush=True)
            p["start"] = new
            moved.append(p)
    return moved


def heal(st):
    """🩹 11/19 sweep - A CATCH THAT FIRES EVERY RUN IS A BUG: the page's check cut "The books moved Wyoming shorter
    early - the money's on 'em." off the Wyoming +245 row on every build for three days (56 log lines) because the
    row was SAVED with it before the pool was fixed; a "0-1 since we started betting it" fact the same. An open early
    row's saved lines go through the wording checks that never depend on the day (line-move talk, a losing live
    record, a knock on our own side, 's's) ONCE, and what is left is saved - the pick, its price and its units never
    change. Returns how many rows were healed."""
    try:
        import sports_card_check as cc
    except Exception:                                        # noqa: BLE001
        return 0
    n = 0
    for p in st.get("picks") or []:
        if p.get("result"):
            continue
        leg = cc._early_leg(p)

        def fix(x):
            y, _ = cc._no_move(x)
            return cc.early_for_us(y, leg)[0] if y else y
        try:
            why = p.get("why")
            new_why = fix(why) if why else why
            new_facts = [y for y in (fix(x) for x in p.get("facts") or []) if y]
        except Exception:                                    # noqa: BLE001 - never breaks the run
            continue
        if new_why != why or (p.get("facts") is not None and new_facts != list(p.get("facts") or [])):
            if why and new_why != why:
                p["why"] = new_why
            if p.get("facts") is not None:
                p["facts"] = new_facts
            n += 1
            print(f"   🩹 early row healed (wording only, the play unchanged): {p.get('team')} {p.get('odds')}", flush=True)
    return n


def _cc_lines(p, lines):
    """🧾 11/13: an early row's lines through the card check (sports_card_check.early_lines) - never breaks the box."""
    try:
        import sports_card_check
        out = sports_card_check.early_lines(p, [x for x in lines or [] if x])
    except Exception:                                        # noqa: BLE001
        return [x for x in lines or [] if x]
    return _note_once(p, lines, out)


EARLY_NOTE_ONCE = True      # 📝 12/29 board check: "(not counting the X game)" shows once on an early row (False = as before)


def _note_once(p, lines, out):
    """📝 12/29 board check (the Dartmouth -7.5 night-before stack row said "(not counting the Texas Tech and Notre Dame
    games)" under its why line AND under the next fact line - the board cards say it once, 11/24): the games-left-out
    note shows ONCE on an early row, on the first line that carries it - the row's why line counts as said when these
    are the fact lines. Only what the page shows: the stored line keeps its note (the number check reads it)."""
    if not EARLY_NOTE_ONCE:
        return out
    try:
        import sports_card_sell
        why = no_pct(p) if (p.get("spot") in SPOTS or p.get("why")) else ""
        lead = [why] if why and [x for x in lines or [] if x] != [why] else []
        return [x for x in sports_card_sell.note_once(lead + list(out))[len(lead):] if x]
    except Exception:                                        # noqa: BLE001 - never breaks the box
        return out


def html(st, E, now=None, show_units=None, games=None, day=None):
    """The box under today's board: the early plays whose game day hasn't come yet (the owner, 9/30: on game day
    they're no longer early plays - they leave the box; no grading shown here). `day` = the dashboard's board day
    (11/19 sweep: after midnight PT the board is still YESTERDAY's - till 1 AM, or till 8 AM with a game still open -
    and a play whose game is 'today' sat in neither box: gone from the page for an hour or a night. It stays in this
    box until the board's day reaches its game day and the 🎯 box takes it)."""
    now = now or datetime.now(timezone.utc)
    if not ON or not st.get("picks"):
        return ""
    today = now.astimezone(PT).date()
    if day:
        try:
            today = min(today, date.fromisoformat(day))
        except (TypeError, ValueError):
            pass
    up = sorted((p for p in st["picks"] if not p.get("result") and _t(p["start"]).astimezone(PT).date() > today),
                key=lambda p: p["start"])

    def row(p):
        t = _t(p["start"]).astimezone(PT)
        o = p["odds"]
        tot = p.get("market") == "total"                     # 🌍 a total: 'Under 46.5 (-110)', the game below
        return (f'<div class="evr"><div><b>{E(p["team"])}</b> <small>{"" if tot else _mk_word(p)}</small> '
                f'<em>{"+" if o > 0 else ""}{o}</em>'
                f'<span>{"" if tot else "vs "}{E(p["opp"])} · {E(p["league"].upper())}</span>'
                + "".join(f'<span>{E(x)}</span>' for x in _cc_lines(p, [no_pct(p)] if p.get("spot") in SPOTS or p.get("why") else []))
                #   (11/15 audit: an exam-scan play with a why line shows it too - it had no line at all)
                + "".join(f'<span>{E(x)}</span>' for x in _cc_lines(p, fresh_facts(card_facts(p), no_pct(p) if p.get("spot") in SPOTS or p.get("why") else ""))) +   # ⛰️ (11/11: the fact lines)
                f'<u>{when(p["start"], now)} · game starts at {t.strftime("%-I:%M %p").replace(":00 ", " ")} PT</u>'
                + (f'<span class="evm">{E(now_line(p, games))}</span>' if now_line(p, games) else "")
                + news_html(p, E)                            # ⚠️ 11/18: a key man out / questionable since we posted
                + (show_units(units(p), p.get("team", ""), p.get("odds")) if show_units else "") + '</div></div>')
    body = "".join(row(p) for p in up) or \
        '<div class="evn">👀 Watching every new line. The next one posts the second it shows up.</div>'
    rec = spot_record(st)                                    # 🧪 each spot's own live record (the owner, 10/1)
    num = lambda u: f"{u:.2f}".rstrip("0").rstrip(".")      # +0.65u, +1.5u, -1u
    recs = " · ".join(f'{E(SPOTS[k][0])} {w}-{l_} ({"+" if u >= 0 else ""}{num(u)}u)' for k, (w, l_, u) in rec.items()
                      if k in SPOTS)
    return (f'<section class="pk evx" style="--c1:#ff2d2d;--c2:#ff7a00"><div class="pk-h"><span class="pk-i evi">⏰</span>'
            f'<span class="pk-l evt">EARLY VALUE PLAYS</span></div>'
            f'<div class="evb">🔥 GET IT BEFORE THE LINE MOVES 🔥</div>{body}'
            + (f'<div class="evn">🧪 How each spot\'s doing live: {recs}</div>' if recs else "") + '</section>')


def label(p, now_odds, opp_now=None):
    """The game-day row's call (the owner, 9/30): the price came our way = we beat the line; it got bigger and the engine
    still likes it = better price now; bigger and it doesn't = the money went against it; no move = no label.
    opp_now: the other side's price right now (the 10/4 audit: the market's number was read off the opponent's price
    at post time, not today's)."""
    if p.get("key_out"):                                  # our QB / goalie ruled out since we posted
        return f"🚑 {p['key_out'].split(' (')[0]} out - don't chase it"
    if now_odds is None or now_odds == p["odds"]:
        return ""
    if now_odds < p["odds"]:                              # +185 -> +150 / -120: the money came our way
        return "🔥 we beat the line"
    dec = _dec(now_odds)
    opp = _int(opp_now) if opp_now is not None else None
    mkt_now = 1 / dec / (1 / dec + 1 / _dec(opp if opp is not None else _int(p.get("opp_odds")) or -200))
    if p.get("own") is not None and p["own"] - mkt_now >= min(band(b)[0] for b in (passed().get(p["league"]) or [(0.04, 1)])):
        return "💰 better price now"
    return "👀 money went against it"


MOVE_SAY = {   # (10/1, the owner: every row explains the move - "the line moved in our favor, let's go to work")
    "🔥 we beat the line": (   # (10/29: plain words - a favorite at -107 that's -110 now = we got the CHEAPER price)
        "We got {t} at {a}, it's {n} now - we got the better number. Let's go to work.",
        "{a} when we got in, {n} now. The books moved toward us - we already got the better number.",
        "Grabbed {t} at {a}; the book's at {n} now. Our price was the better one, and it's locked in."),
    "💰 better price now": (
        "{t} went from {a} to {n}, and the engine still likes 'em. Line got worse for us, but this still gon' smack.",
        "We took {a}, it's {n} now - a bigger price and our read didn't move. Still riding.",
        "{a} to {n}: the price drifted off us, but the engine still has the edge on {t}."),
    "👀 money went against it": (
        "{a} when we got in, {n} now - the money went the other way. Our number's locked; we see how it plays.",
        "The line ran from {a} to {n} against us. We already got ours - now it's on the field.",
        "Money came in on the other side ({a} to {n}). We're holding {a}."),
    "": (
        "Still {a}, same as when we got in. Nobody's touched this line.",
        "{t} hasn't moved off {a}. The books ain't budging, and neither are we."),
}


def move_say(p, now_odds, call):
    """The plain-words line under a game-day early row: what the price did since we got in, and where that leaves us."""
    if now_odds is None or p.get("result") or call.startswith("🚑"):
        return ""
    pool = MOVE_SAY.get(call) or MOVE_SAY[""]
    am = lambda o: f"+{o}" if o > 0 else str(o)
    line = pool[sum(map(ord, p.get("game_id", "") + p.get("team", ""))) % len(pool)]
    return line.format(t=p.get("team", ""), a=am(p["odds"]), n=am(now_odds))


GRADED_STAYS_H = 24                                       # a graded row stays ALL DAY, like every card on the board
#   (the owner, 10/25: "the early plays hits are not up" - was 2 hours; the row goes with its board day, board_day)


def gameday_html(st, games, E, now=None, show_units=None, day=None):
    """🎯 WE GOT IN EARLY: on game day the early plays move onto Today's Board - one box, one row each: the price we got
    -> the price now. A graded row stays all day with its ✅ / ❌ (the board's rule), then it goes with the board day
    (`day`, the dashboard's board_day - yesterday's board till 1 AM PT)."""
    now = now or datetime.now(timezone.utc)
    if not ON:
        return ""
    today = date.fromisoformat(day) if day else now.astimezone(PT).date()
    rows, day_rows = [], []
    for p in sorted(st.get("picks") or [], key=lambda p: p["start"]):
        t = _t(p["start"]).astimezone(PT)
        if t.date() != today:
            continue
        same_day = posted_same_day(p)                        # (11/15, the owner: "How tf is it early play" - a total
        #   posted on its own game day goes up as a regular 🔥 VALUE PLAY, never under WE GOT IN EARLY)
        if p.get("result") and p.get("graded_at") and now - _t(p["graded_at"]) > timedelta(hours=GRADED_STAYS_H):
            continue
        g = games.get(p["game_id"]) or {}
        sprd = p.get("market") == "spread"                   # 🌙 12/22: the night-before stack play - a spread row
        now_odds = _int(g.get(f"ml_{p['side']}")) if not p.get("result") and g.get("status") == "pre" \
            and p.get("market") != "total" and not sprd else None   # (a total / a spread: no price-move call)
        mark = {"won": "✅", "lost": "❌", "push": "➖"}.get(p.get("result"), "")
        other = "away" if p.get("side") == "home" else "home"
        call = mark or label(p, now_odds, g.get(f"ml_{other}") if now_odds is not None else None)
        am = lambda o: f"+{o}" if o > 0 else str(o)
        price = f'<s>{am(p["odds"])}</s>' + (f'<em>➜</em><b>{am(now_odds)}</b>' if now_odds is not None else "")
        tot = p.get("market") == "total"
        if tot:                                              # 🌍 the under: the number we got -> the number now (10/5 sweep:
            tn = sports_intl._f(g.get("total")) if not p.get("result") and g.get("status") == "pre" else None   # the row
            price = f'<s>{p["line"]:g} ({am(p["odds"])})</s>' + (f'<em>➜</em><b>{tn:g}</b>' if tn is not None else "")
            if not mark and tn is not None and tn != p["line"]:   # showed a struck-out price and nothing after the arrow)
                over = p.get("side") == "over"               # (11/11: an over beats the number when it goes UP - the
                call = ("🔥 we beat the number" if (tn > p["line"] if over else tn < p["line"])   # row read every total
                        else f"👀 the number went {'down' if over else 'up'}")                    # as an under)
        if sprd:                                             # 🌙 the number we took -> the number now
            sn = side_line(g, p["side"]) if not p.get("result") and g.get("status") == "pre" else None
            price = f'<s>{p["line"]:+g} ({am(p["odds"])})</s>' + (f'<em>➜</em><b>{sn:+g}</b>' if sn is not None else "")
            if not mark and sn is not None and sn != p["line"]:
                call = "🔥 we beat the number" if p["line"] > sn else "👀 the number went the other way"
        gone = (f' data-gone="{int((_t(p["graded_at"]).timestamp() + GRADED_STAYS_H * 3600) * 1000)}"'
                if p.get("result") and p.get("graded_at") else "")   # (10/10, the owner: Iowa's ✅ row sat on the page
        (day_rows if same_day else rows).append(f'<div class="egr{" gn" if gone else ""}"{gone}><div class="egl"><b>{E(p["team"])}</b> <small>{"" if tot else _mk_word(p)}</small>'
                    f'<span>{"" if tot else "vs "}{E(p["opp"])} · {E(p["league"].upper())}</span>'
                    # (10/7, the owner: "I never saw any live score that whole game" - the row's time is the board's
                    #  live tag now: 🔴 LIVE + the score under it, FINAL / ✅ HIT the second it ends)
                    + ('<div class="lt egt"><span class="fnb">🏁 Final</span></div>' if mark else   # (11/12 audit: a
                       #   graded ❌ row still carried the live tag - with no score feed the page called it 🔴 LIVE for
                       #   6 hours after the start; a graded row is final, like a graded card's leg)
                       f'<div class="lt egt"><span class="tm" data-start="{E(g.get("start") or p["start"])}" '
                       f'data-gid="{E(p["game_id"])}" data-side="{E(p.get("side", ""))}" '
                       f'data-mk="{"total" if tot else "spread" if sprd else "ml"}"'
                       + (f' data-line="{float(p["line"]):g}"' if sprd else "") + '>Today · game starts at '
                       f'{_t(g.get("start") or p["start"]).astimezone(PT).strftime("%-I:%M %p").replace(":00 ", " ")} PT</span></div>')
                    + (f'<span>{E(SPOTS[p["spot"]][0])}</span>' if p.get("spot") in SPOTS
                       and not (p.get("spot") == "stack_night" and p.get("why") and not p.get("result")) else   # (🌙 12/22: the
                       #   night-before stack row says its own reason on game day too, never just the spot's name)
                       "".join(f'<span>{E(x)}</span>' for x in _cc_lines(p, [no_pct(p)])) if p.get("why") and not p.get("result")
                       else "")                              # (11/15 audit: the exam-scan play's own why line)
                    + "".join(f'<span>{E(x)}</span>' for x in _cc_lines(p, card_facts(p)) if not p.get("result"))   # ⛰️ 11/11
                    + (f'<span>The engine has them at {round(p["own"] * 100)}%</span>'   # a win % only over 55%
                       if (p.get("own") or 0) * 100 > sports_owner_lingo.SHOW_PCT_OVER else "")   # (10/7: never)
                    + (f'<span>{E(move_say(p, now_odds, call))}</span>' if move_say(p, now_odds, call) else "")
                    + news_html(p, E)                        # ⚠️ 11/18: the injury news since we posted, loud
                    + (f'<span class="egres">{E(graded_line(p, g))}</span>' if p.get("result") and graded_line(p, g) else "")
                    + (show_units(units(p), p.get("team", ""), p.get("odds")) if show_units else "")
                    + f'</div><div class="egp">{price}{f"<i>{call}</i>" if call else ""}</div></div>')
    out = ""
    if rows:
        out += ('<section class="pk gdx" style="--c1:#ff2d2d;--c2:#ff7a00"><div class="pk-h"><span class="pk-i evi">🎯</span>'
                '<span class="pk-l evt">WE GOT IN EARLY</span></div><div class="egh">WE GOT IT AT ➜ NOW</div>'
                + "".join(rows) + '</section>')
    if day_rows:
        out += ('<section class="pk gdx" style="--c1:#ff8a00;--c2:#ffc233"><div class="pk-h"><span class="pk-i evi">🔥</span>'
                f'<span class="pk-l evt">{GAMEDAY_BOX}</span></div><div class="egh">WE GOT IT AT ➜ NOW</div>'
                + "".join(day_rows) + '</section>')   # (the board's 🔥 VALUE PLAY colors - sports_dashboard.KIND "play")
    return out



def graded_line(p, g=None):
    """🏁 11/21 (the owner, on the Minnesota +114 2u early play that cashed: "Game not reflecting units" / "Fix this bug
    permanently"): a graded early row says what it did - the units won or lost at its posted size and price, and the
    final score when the games file holds it ("✅ Cashed +2.28 units · Final: Minnesota 31, Northwestern 20")."""
    r = p.get("result")
    if r not in ("won", "lost", "push"):
        return ""
    try:
        u = float(units(p) or 0)
        o = int(p.get("odds") or -110)
    except (TypeError, ValueError):
        return ""
    if r == "won":
        amt = u * (o / 100 if o > 0 else 100 / abs(o))
        head = f"✅ Cashed +{amt:.2f} units"
    elif r == "lost":
        head = f"❌ -{u:g} unit{'s' if u != 1 else ''}"
    else:
        head = "➖ Push - no units moved"
    g = g or {}
    try:
        hs, as_ = int(float(g.get("home_score"))), int(float(g.get("away_score")))
        hn, an = g.get("home_name") or "", g.get("away_name") or ""
        if hn and an:
            hi, lo = ((hn, hs), (an, as_)) if hs >= as_ else ((an, as_), (hn, hs))
            return f"{head} · Final: {hi[0]} {hi[1]}, {lo[0]} {lo[1]}"
    except (TypeError, ValueError):
        pass
    return head

GAMEDAY_BOX = "VALUE PLAY"   # (11/15, the owner: "It should just be value play regular unless it was posted live") - the
#   ⛰️ altitude over / 🏀 main-guys-sit over posted on the day of the game read as a regular 🔥 VALUE PLAY


def posted_same_day(p):
    """Was this early-box play posted on its own game day (Pacific)? The ⛰️ altitude over may post before the tip when no
    number showed the day before, and the 🏀 main-guys-sit over is game-day news - neither is 'early'."""
    try:
        return _t(p["posted"]).astimezone(PT).date() == _t(p["start"]).astimezone(PT).date()
    except (KeyError, TypeError, ValueError):
        return False


PINGS_PATH = os.path.join(sd.DATA, "early_pings.json")
PING_FRESH_MIN = 50                                      # a queue older than this is a past run's: never re-sent


def queue_pings(items, now, path=None):
    """This run's pings (None = the breakthrough ping), written for tools/early_ping.py - it sends them only once the
    live dashboard shows the play (the owner, 9/29-9/30: never a ping for something that's not on the dashboard).
    Written every run, empty when there's nothing, so a past run's pings never go out twice."""
    with open(path or PINGS_PATH, "w") as f:
        json.dump({"at": now.strftime("%Y-%m-%dT%H:%MZ"), "pings": items}, f)


def pending(now, path=None):
    """This run's queued pings (fresh only), or []."""
    try:
        with open(path or PINGS_PATH) as f:
            q = json.load(f)
    except (OSError, ValueError):
        return []
    return q.get("pings") or [] if now - _t(q.get("at") or "2000-01-01T00:00") <= timedelta(minutes=PING_FRESH_MIN) else []


def send_queued(page, now=None, path=None, send_fn=None):
    """-> the pings sent: only a fresh queue, and only plays whose team the live `page` (html text) already shows."""
    now = now or datetime.now(timezone.utc)
    try:
        with open(path or PINGS_PATH) as f:
            q = json.load(f)
    except (OSError, ValueError):
        return []
    if not q.get("pings") or now - _t(q["at"]) > timedelta(minutes=PING_FRESH_MIN):
        return []
    plays = [c for c in q["pings"] if c]
    box = ""
    for title in ("EARLY VALUE PLAYS", f'evt">{GAMEDAY_BOX}<'):   # (11/15: a game-day total pings once ITS box shows it -
        #   the box's own header tag: a bare "VALUE PLAY" is also inside "EARLY VALUE PLAYS" and on every board value
        #   card, so the search landed on the first of those and never on the game-day box - 11/15 audit)
        b = page[page.find(title):] if title in page else ""
        box += b[:b.find("</section>")] if "</section>" in b else b   # (10/2 audit: the box only, never the
    #                                                                   results further down the page)
    if not plays or not all(c["team"] in box for c in plays):
        return []                                        # not live yet: wait (the caller checks again)
    send_fn = send_fn or send
    for c in q["pings"]:
        send_fn(c)
    return q["pings"]
