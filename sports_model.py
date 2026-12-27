"""The sports engine's brain. Retuned every day from real results.

1. Team strength: an Elo rating per team (margin of victory counts; ratings drift back toward
   average over the off-season). K (reaction speed) and home advantage are re-picked daily by the
   lowest log loss on recent games.
2. Our own view: a logistic model on the Elo edge + recent form (last 10 games vs expectation) +
   rest days + back-to-backs + injuries (players Out/Doubtful). Its weights are refit daily.
3. Market blend: the betting market is sharp, so the final probability starts from the market's
   no-vig odds and moves toward our view by a learned "trust", plus a learned weight on line
   movement (the open -> current move is where sharp money shows up in free data):
       logit p = logit(market) + trust * (logit(ours) - logit(market)) + move_w * line_move
   If our view adds nothing, trust falls toward 0 by itself.
4. Spreads (NFL, NBA): expected margin from the same inputs (least squares), blended with the
   market's line the same way; cover chance from a normal curve with the learned spread of results.
Every tune is logged so the dashboard can show what the engine learned and what changed."""
import json
import math
import os
from datetime import datetime, timezone

from zoneinfo import ZoneInfo

import sports_data as sd

PT = ZoneInfo("America/Los_Angeles")

BASE_K = {"nfl": 20, "ncaaf": 25, "nba": 20, "mlb": 4, "nhl": 6, "ncaab": 22}
DEFAULT_HFA = {"nfl": 48, "ncaaf": 60, "nba": 70, "mlb": 24, "nhl": 30, "ncaab": 80}
SPREAD_LEAGUES = ("nfl", "ncaaf", "nba", "ncaab")   # no run lines (MLB) or puck lines (NHL)
K_MULTS = [0.5, 0.75, 1.0, 1.5, 2.0]
HFA_GRID = [0, 20, 40, 60, 80, 100]
MIN_ODDS_GAMES = 80        # below this many games with odds, trust stays cautious
TRUST_CAUTIOUS = 0.15
TRAIN_GAMES = 8000         # fit the weights on the most recent this many games (the ratings still use all history)
EVAL_GAMES = 900           # tune on (at most) the most recent this many finished games
TUNE_KEEP = 0.001          # (11/11) the log-loss a new reaction speed / home edge has to beat the standing one by
BLEND_STABLE_FROM = "2026-11-13"   # 🎚️ 11/12 FABLE DEEP PROGRAM (A3 / A4 - results/studies/deep_1112): THE BLEND'S FOUR DIALS
BLEND_LAM = 400.0                  # (trust in the ratings read, the line move, 'cal' = favorites / longshots, 'hdog' = the
#   home dog) were re-fit every morning on the LAST 900 games with odds, lam 8, the trust pulled to 0.15 - and four
#   dials on 900 games is noise: the NBA's 'cal' swung -0.28..+0.19 over 68 re-fits and sat at +0.24 on 11/12 (every NBA
#   favorite read 2-4 points OVER the close, every dog under it; favorites the blend had at 56%+ won 52.8% on 670, 0 of
#   9 seasons up), college football's 'cal' sat at -0.05 against a long-run +0.09 (se 0.03), college hoops' home-dog
#   dial at +0.23 against +0.06. Walked forward on every close 2018-26 (each game priced by dials fit ONLY on earlier
#   games), the live fit is WORSE than the plain close in the NFL (z +2.0), college football (+1.9), the NBA (+3.2),
#   baseball (+3.3) and hockey (+0.9); the same four dials fit on EVERY earlier game, pulled to zero at lam 400, are level
#   with the close in the pros (z -0.1..+1.1) and BEAT it in college hoops (z -5.6) and college football (-0.9) - where a
#   real favorite / longshot bias lives (hoops cal +0.147, se 0.015, the same in both halves). From the 11/13 Pacific
#   day the tune fits them that way; a read then leaves the close only where the long run (or a study weight) says so.
NCAAF_FBS_FIT_FROM = "2026-11-14"  # 🏈 11/12 (A5): the college football ratings read ('w', and the margin fit 'sw') was fit on
NCAAF_FBS_FIT_MIN = 1500           # EVERY game - a fifth of them an FBS team hosting a lower-division school (the home side
#   won 93.7% of 938; the read said 74.5%), which taught it an extra home edge on top of the ratings' own: on FBS-vs-FBS
#   games it said the home team wins 61.2% and it won 58.7%. Fit on FBS-vs-FBS games only (walk-forward, each August):
#   59.7% said, log loss 0.5770 -> 0.5722 on the same 4,858 games (z -3.4, both halves). What it does NOT fix: the read
#   still sits ~9 points over the close on a college HOME DOG and the close is right (its gap to the close knows nothing,
#   b = -0.06, se 0.07) - no rule may stand on that gap. From the 11/14 games' tune (Saturday's slate).
REGRESS, BREAK_DAYS = 1 / 3, 75
FORM_N = 10
THIN_AIR_M = 1000   # below ~1000 meters the air is the same for everybody (Chicago's 179m is not an altitude game)
FEATURES = ["elo", "form", "rest", "b2b", "inj", "key", "revenge", "letdown", "bye", "short", "intl",
            "alt", "cold", "weather", "travel"]   # our view (+ intercept)
BIG_WIN = {"nfl": 17, "ncaaf": 21, "nba": 15, "ncaab": 15, "mlb": 5, "nhl": 3}   # a blowout, for letdown spots
KEY_EDGE = {}      # {game id: key player edge} (QB / starting pitcher / goalie form), set by sports.run
NCAAB_D1_MIN = 20  # 🏀 11/4 (the owner on South Dakota +124 off a 95-57 win over Mount Marty: "a no-name non-D1 team,
#   that doesn't mean much"): a college hoops team is Division I when it has this many finals in one season in our
#   files (every D1 team plays 25+; the 850-odd non-D1 opponents play 1-3 D1 games a year and sit at 1500 like an
#   average D1 team - South Dakota earned +19.9 Elo and a 'blowout win' off Mount Marty, VMI +117 off VA Lynchburg).
#   A game against a non-D1 school moves NO rating, no form, no 'blowout win' and is never a training row.


NCAAB_D1_REAL = 50  # the rule reads a real file only (368 D1 teams qualify): a small hand-built slate (a test's three
#                     teams) can't tell D1 from non-D1, so every game counts there


def ncaab_d1(fin):
    """The Division I college hoops teams in these finals: NCAAB_D1_MIN+ games in one season (Aug-Jul). None when
    the file is too small to tell (under NCAAB_D1_REAL such teams) - then every game counts, as before."""
    seen = {}
    for g in fin:
        y, m = int(g["start"][:4]), int(g["start"][5:7])
        s = y if m >= 8 else y - 1
        for t in (g["home"], g["away"]):
            d = seen.setdefault(t, {})
            d[s] = d.get(s, 0) + 1
    out = {t for t, d in seen.items() if max(d.values()) >= NCAAB_D1_MIN}
    return out if len(out) >= NCAAB_D1_REAL else None


_DST = {}


def us_dst(t):
    """Is this moment (a UTC timestamp) inside U.S. daylight time (2nd Sunday of March - 1st Sunday of November)?"""
    y = datetime.fromtimestamp(t, timezone.utc).year
    if y not in _DST:
        def nth_sunday(month, n):
            d = datetime(y, month, 1, tzinfo=timezone.utc)
            first = 1 + (6 - d.weekday()) % 7
            return datetime(y, month, first + 7 * (n - 1), 9, 0, tzinfo=timezone.utc).timestamp()
        _DST[y] = (nth_sunday(3, 2), nth_sunday(11, 1))
    a, b = _DST[y]
    return a <= t < b


def std_tz(tzo, t):
    """A game's UTC offset said on STANDARD time (🕐 11/19 sweep). 'tzo' is the venue's clock offset on game day, so
    it moves an hour every March and November: Duke's last home game before the clocks changed was -4, its next one
    -5 - and the read called DUKE, at home, a team "off its home time zone" (41 of 141 college football games the
    week of 11/19; the card: "Body-clock problems for Florida St" in Tallahassee). The summer hour is no time zone
    crossed. (A no-daylight-time home - Arizona - reads an hour off across the change; a home team is never jet-lagged
    at home, see Elo.features.)"""
    return None if tzo is None else (tzo - 1 if us_dst(t) else tzo)


def _ts(iso):
    try:
        return datetime.strptime(iso[:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc).timestamp()
    except ValueError:
        return 0.0


def logit(p):
    p = min(max(p, 1e-6), 1 - 1e-6)
    return math.log(p / (1 - p))


def sigmoid(z):
    return 1 / (1 + math.exp(-max(-30.0, min(30.0, z))))


def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def _int(x):
    try:
        return int(float(x))
    except (TypeError, ValueError):
        return None


def market_p(g, open_line=False):
    h, a = (_int(g.get("ml_home_open")), _int(g.get("ml_away_open"))) if open_line else \
        (_int(g.get("ml_home")), _int(g.get("ml_away")))
    if h is None or a is None:
        return None
    return sd.no_vig(h, a)


def line_move(g):
    now, op = market_p(g), market_p(g, open_line=True)
    return 0.0 if now is None or op is None else logit(now) - logit(op)


def finals(games, league):
    out = [g for g in games.values() if g["league"] == league and g["status"] == "final"
           and g["home_score"] != "" and g["away_score"] != "" and (g.get("stype") or "?") in sd.REAL
           and not sd.exhibition(g)]
    out.sort(key=lambda g: (g["start"], g["id"]))
    return out


def p_home(r_home, r_away, hfa, neutral=False):
    return 1 / (1 + 10 ** (-((r_home - r_away) + (0 if neutral else hfa)) / 400))


def _b2b_gap(start, rh_d, ra_d):
    """The back-to-back feature, home minus away rest read: +1 when only the away team played inside 1.2 days, -1 when
    only the home team did. 😮‍💨 12/27 (sports_form.REST_GAP_FROM - the Trail Blazers +105: the Pistons 23 hours back, the
    Blazers 30, a day game yesterday): from that Pacific day the edge is a REST GAP - when the other team's last game
    started inside sports_form.DAY_GAME_HOURS too, both played yesterday and the feature is 0. Games before it (every
    game the weights were fit on) read as they always did."""
    b = float(ra_d <= 1.2) - float(rh_d <= 1.2)
    if b:
        import sports_form
        if not sports_form.rest_gap(start, max(rh_d, ra_d) * 24):
            return 0.0
    return b


class Elo:
    """Ratings + everything the features need about each team's recent games."""

    def __init__(self, k, hfa, league=None):
        self.k, self.hfa, self.league = k, hfa, league
        self.r, self.last, self.n, self.form = {}, {}, {}, {}
        self.last_vs = {}       # (team, opponent) -> did team win their last meeting
        self.last_big = {}      # team -> won its last game by a blowout
        self.home_elev, self.home_temp = {}, {}   # team -> what it's used to at home (elevation m, game-day temp F)
        self.home_tz = {}                         # team -> its home time zone (UTC offset hours)
        self.d1 = None                            # 🏀 college hoops: the D1 teams (ncaab_d1) - None = every team counts

    def non_d1(self, g):
        """🏀 11/4: a college hoops game with a non-D1 school on either side (never moves a rating / form / a blowout)."""
        return self.d1 is not None and (g["home"] not in self.d1 or g["away"] not in self.d1)

    def rating(self, team, t):
        r = self.r.get(team, 1500.0)
        if team in self.last and t - self.last[team] > BREAK_DAYS * 86400:
            done = getattr(self, "_regressed", None)
            if done is None:
                done = self._regressed = {}
            if done.get(team) != self.last[team]:           # (10/20 audit: once per offseason - every features() call
                done[team] = self.last[team]                 #  on a cached Elo regressed AGAIN: 148 -> 99 pts on call 2)
                r = 1500 + (r - 1500) * (1 - REGRESS)
                self.r[team] = r
                self.form[team] = []
        return r

    def features(self, g):
        """Pre-game inputs for a game (finished or upcoming), home minus away."""
        t = _ts(g["start"])
        rh, ra = self.rating(g["home"], t), self.rating(g["away"], t)
        neutral = str(g.get("neutral")) == "1"
        pe = p_home(rh, ra, self.hfa, neutral)

        def form(tm):
            f = self.form.get(tm, [])[-FORM_N:]
            return sum(f) / len(f) if f else 0.0

        def rest(tm):
            return min(10.0, (t - self.last[tm]) / 86400) if tm in self.last else 10.0
        rh_d, ra_d = rest(g["home"]), rest(g["away"])
        ih, ia = _int(g.get("inj_home")) or 0, _int(g.get("inj_away")) or 0
        h, a = g["home"], g["away"]

        def revenge(tm, opp):                                   # lost the last meeting with this opponent
            return 1.0 if self.last_vs.get((tm, opp)) is False else 0.0
        football = self.league in ("nfl", "ncaaf")
        elev, temp = _num(g.get("elev")), _num(g.get("wx_temp"))
        wind, rain = _num(g.get("wx_wind")) or 0.0, _num(g.get("wx_rain")) or 0.0

        def thin_air(tm):                                      # playing way higher than home
            if elev is None or elev < THIN_AIR_M:              # real altitude only (Denver, Utah, Mexico City...)
                return 0.0
            return max(0.0, elev - self.home_elev.get(tm, elev)) / 1000

        def shock(tm):                                         # warm-weather / dome team in the cold
            return max(0.0, self.home_temp.get(tm, 70.0) - temp) / 30 if temp is not None and temp < 45 else 0.0
        nasty = (max(0.0, wind - 15) / 10 + min(rain, 20) / 10) if temp is not None else 0.0
        tzo = std_tz(_num(g.get("tzo")), t)                    # (11/19: on standard time - see std_tz)

        def jet_lag(tm):                                       # time zones crossed to get here
            if tm == h and not neutral:
                return 0.0                                     # (a team in its own building crossed nothing)
            return abs(tzo - self.home_tz[tm]) / 3 if tzo is not None and tm in self.home_tz else 0.0
        return {
            "p_elo": pe, "elo": logit(pe), "elo_pts": (rh - ra + (0 if neutral else self.hfa)),
            "elo_raw": rh - ra,                    # (11/4: the ratings alone, no home edge - "the stronger team" needs it)
            "form": form(g["home"]) - form(g["away"]),
            "rest": (rh_d - ra_d) / 7,
            "b2b": _b2b_gap(g["start"], rh_d, ra_d),            # + when only the away team is on a back-to-back
            "inj": (ia - ih) / 5,
            "key": KEY_EDGE.get(g["id"], 0.0),
            "revenge": revenge(h, a) - revenge(a, h),
            "letdown": float(self.last_big.get(a, False)) - float(self.last_big.get(h, False)),   # + = away flat spot
            "bye": (float(rh_d >= 10) - float(ra_d >= 10)) if football else 0.0,
            "days_home": ((t - self.last[h]) / 86400) if h in self.last else None,   # (11/16: the real days since each
            "days_away": ((t - self.last[a]) / 86400) if a in self.last else None,   #  side's last game - never capped)
            "short": (float(ra_d <= 5) - float(rh_d <= 5)) if football else 0.0,
            "intl": 1.0 if str(g.get("intl")) == "1" else 0.0,      # overseas game: how the "home" side really does
            "alt": thin_air(a) - thin_air(h),                          # + = the visitors are the ones in thin air
            "cold": shock(a) - shock(h),                               # + = the visitors are the ones freezing
            "weather": nasty * (1.0 if rh + self.hfa < ra else -1.0),  # + = sloppy conditions with the home side the dog
            "travel": jet_lag(a) - jet_lag(h),                          # + = the visitors crossed more time zones
            "known": min(self.n.get(g["home"], 0), self.n.get(g["away"], 0)),
        }

    def update(self, g):
        f = self.features(g)
        t = _ts(g["start"])
        rh, ra = self.r.get(g["home"], 1500.0), self.r.get(g["away"], 1500.0)
        hs, as_ = int(g["home_score"]), int(g["away_score"])
        res = 1.0 if hs > as_ else 0.0 if hs < as_ else 0.5
        p = f["p_elo"]
        margin = abs(hs - as_)
        diff_w = f["elo_pts"] * (1 if res >= 0.5 else -1)
        mult = math.log(margin + 1) * 2.2 / (diff_w * 0.001 + 2.2) if margin else 1.0
        d = self.k * mult * (res - p)
        if self.non_d1(g):                        # 🏀 11/4: a tune-up against a non-D1 school - the date counts (rest),
            for tm in (g["home"], g["away"]):     # the game doesn't: no rating move, no form, no 'blowout win', no
                self.last[tm] = t                 # last-meeting memory (Mount Marty 95-57 earned South Dakota +19.9
                self.n[tm] = self.n.get(tm, 0) + 1   # Elo and a 'rolling off a blowout win' reason - a fiction)
                self.last_big[tm] = False
            return f, res, hs - as_
        self.r[g["home"]], self.r[g["away"]] = rh + d, ra - d
        e_, t_ = _num(g.get("elev")), _num(g.get("wx_temp"))
        if _num(g.get("tzo")) is not None and str(g.get("intl")) != "1" and str(g.get("neutral")) != "1":
            self.home_tz[g["home"]] = std_tz(_num(g.get("tzo")), t)
        if e_ is not None and str(g.get("intl")) != "1" and str(g.get("neutral")) != "1":
            self.home_elev[g["home"]] = 0.8 * self.home_elev.get(g["home"], e_) + 0.2 * e_
        if str(g.get("indoor")) == "1" and str(g.get("neutral")) != "1":
            self.home_temp[g["home"]] = 70.0
        elif t_ is not None and str(g.get("neutral")) != "1":
            self.home_temp[g["home"]] = 0.9 * self.home_temp.get(g["home"], t_) + 0.1 * t_
        big = BIG_WIN.get(self.league, 10**9)
        self.last_vs[(g["home"], g["away"])], self.last_vs[(g["away"], g["home"])] = hs > as_, as_ > hs
        self.last_big[g["home"]], self.last_big[g["away"]] = hs - as_ >= big, as_ - hs >= big
        for tm, s in ((g["home"], res - p), (g["away"], p - res)):
            self.form.setdefault(tm, []).append(s)
            self.form[tm] = self.form[tm][-FORM_N:]
            self.last[tm] = t
            self.n[tm] = self.n.get(tm, 0) + 1
        return f, res, hs - as_


def replay(fin, k, hfa, league=None):
    """Run the ratings through finished games in order -> (Elo, [(game, features, result, home margin)])."""
    e = Elo(k, hfa, league or (fin[0]["league"] if fin else None))
    if e.league == "ncaab":                       # 🏀 11/4: non-D1 games move nothing and never train the model
        e.d1 = ncaab_d1(fin)
    rows = []
    for g in fin:
        row = (g, *e.update(g))
        if not e.non_d1(g):
            rows.append(row)
    return e, rows


def logloss(pairs):
    s = 0.0
    for p, y in pairs:
        p = min(max(p, 1e-6), 1 - 1e-6)
        s -= y * math.log(p) + (1 - y) * math.log(1 - p)
    return s / max(1, len(pairs))


# ---------------------------------------------------------------- tiny linear algebra
def _solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        if abs(M[piv][c]) < 1e-12:
            continue
        M[c], M[piv] = M[piv], M[c]
        for r in range(n):
            if r != c and M[r][c]:
                f = M[r][c] / M[c][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] if abs(M[i][i]) > 1e-12 else 0.0 for i in range(n)]


def fit_logistic(X, y, prior, lam=5.0, iters=25):
    """Newton's method for logistic regression, L2-pulled toward `prior` (so thin data changes little)."""
    w = list(prior)
    d = len(w)
    for _ in range(iters):
        g = [lam * (w[j] - prior[j]) for j in range(d)]
        H = [[lam if i == j else 0.0 for j in range(d)] for i in range(d)]
        for x, t in zip(X, y):
            p = sigmoid(sum(a * b for a, b in zip(w, x)))
            r, s = p - t, p * (1 - p)
            for i in range(d):
                g[i] += r * x[i]
                xi = s * x[i]
                for j in range(d):
                    H[i][j] += xi * x[j]
        step = _solve(H, g)
        w = [a - b for a, b in zip(w, step)]
        if max(abs(s) for s in step) < 1e-6:
            break
    return w


def fit_logistic_offset(X, y, off, prior, lam=5.0, iters=25):
    """Logistic regression with a fixed per-row offset (the market's own logit), L2-pulled toward prior."""
    w = list(prior)
    d = len(w)
    for _ in range(iters):
        g = [lam * (w[j] - prior[j]) for j in range(d)]
        H = [[lam if i == j else 0.0 for j in range(d)] for i in range(d)]
        for x, t, o in zip(X, y, off):
            p = sigmoid(o + sum(a * b for a, b in zip(w, x)))
            r, s = p - t, p * (1 - p)
            for i in range(d):
                g[i] += r * x[i]
                for j in range(d):
                    H[i][j] += s * x[i] * x[j]
        step = _solve(H, g)
        w = [a - b for a, b in zip(w, step)]
        if max(abs(v) for v in step) < 1e-6:
            break
    return w


def fit_linear(X, y, lam=1.0):
    d = len(X[0])
    A = [[sum(x[i] * x[j] for x in X) + (lam if i == j and i else 0.0) for j in range(d)] for i in range(d)]
    b = [sum(x[i] * t for x, t in zip(X, y)) for i in range(d)]
    return _solve(A, b)


def _own_x(f):
    return [1.0] + [f[k] for k in FEATURES]


def _spread_x(f):
    return [1.0, f["elo_pts"] / 25, f["form"], f["rest"], f["b2b"], f["inj"], f["key"],
            f["revenge"], f["letdown"], f["bye"], f["short"], f["intl"], f["alt"], f["cold"], f["weather"], f["travel"]]


def own_p(params, f):
    return sigmoid(sum(a * b for a, b in zip(params["w"], _own_x(f))))


def final_p(params, f, g):
    """Home win probability: market, moved toward our own view by the learned trust."""
    m = market_p(g)
    if m is not None and params.get("hockey") is not None:   # NHL (the hockey study): the line, plus only what it's
        return sigmoid(logit(m) + sum(w * f.get(k, 0.0) for k, w in params["hockey"].items()))   # proven to miss
    ours = own_p(params, f)
    if m is None:
        return ours
    return sigmoid(logit(m) + params["trust"] * (logit(ours) - logit(m)) + params["move_w"] * line_move(g)
                   + params.get("cal", 0.0) * logit(m) + params.get("hdog", 0.0) * home_dog(m, g))


def home_dog(m, g):
    """1 when the home team is the underdog (Vegas has historically shaded home dogs), else 0."""
    return 1.0 if m < 0.5 and str(g.get("neutral")) != "1" else 0.0


def margin_mu(params, f, g):
    """Expected home margin: the market's line moved toward ours by the learned spread trust."""
    ours = sum(a * b for a, b in zip(params["sw"], _spread_x(f)))
    line = _num(g.get("spread_home"))
    return ours if line is None else -line + params["strust"] * (ours - (-line))


BIG_FAV_LINE = 7.0     # a big favorite: laying more than a touchdown (football) / 7 points (hoops)


def big_fav(line):
    """How big a favorite the home team is past BIG_FAV_LINE, in touchdowns (+ home big fav, - away big fav)."""
    return (-line - BIG_FAV_LINE) / 7 if -line > BIG_FAV_LINE else (line - BIG_FAV_LINE) / -7 if line > BIG_FAV_LINE else 0.0


def cover_p(params, f, g, side):
    """Chance the side covers its spread. The normal curve, corrected by the cover study: big favorites often win
    without covering, and the engine learns exactly how often from every past game with a spread."""
    line = _num(g.get("spread_home"))
    if line is None:
        return None
    mu, sd_ = margin_mu(params, f, g), params["sigma"]
    z = (mu + line) / sd_                               # home covers when margin + line > 0
    p = min(max(phi(z), 1e-4), 1 - 1e-4)
    p = sigmoid(logit(p) + params.get("bfav", 0.0) * big_fav(line))
    return p if side == "home" else 1 - p


def _num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------- daily tune
BLEND_STABLE_SKIP = ("nfl", "ncaaf")   # 🏈 FOOTBALL'S FOUR DIALS STAY ON THE OLD FIT - THE OWNER'S CALL (a7, the replay board
#   on today's code, both arms, 572 held-out board days 2025-04 -> 2026-11): with the dials honest, football's own read is
#   the close, so "own read over the price" (the owner's 10/18 / 10/23 money check) shuts and the board posts almost no
#   football unit play - college football 45-32 +27.5% on 77 under the old fit, 3-0 under the new. Everywhere else the
#   plays the fix drops are break-even or worse (college hoops 67-51 -0.3%, baseball 19-17 -6.9%) and the ones it keeps
#   win more (college hoops 15-3). In football the old gate was open by accident and the dog score / weighed read behind
#   it did the picking - re-basing that check is a change to his rule, so football kept the old fit until it was studied.
#   THE 11/12 DAILY STUDIES (results/studies/daily_1112/mc1-mc3 - the replay board on today's code, every football board
#   day 2023-10 -> 2026-11, three arms) KEEP IT: the honest dials (BLEND_STABLE_SKIP = ()) shut the football Dog and most
#   favorites, and the favorites they drop are the ones that WIN out of sample - the old fit's football favorites 28-11
#   held out (+5.9u on 25u), 21-9 this season, live 8-4 +9.1u; the honest dials + a weighed favorite check keep 15-4
#   (+3.2u on 9.5u). The leak was the DOG half, and that is re-based instead (sports.FOOTBALL_CHECK_FROM: a football dog
#   also needs the close + its dog score's STUDY part over the real price - the honest weighed read).
#   (The cover read's big-favorite dial takes the pull in every league - no unit rides on it.)


def blend_stable(day=None, league=None):
    """🎚️ 11/12: the blend's dials are fit on every game with odds, pulled to zero (BLEND_LAM) - from BLEND_STABLE_FROM,
    in every league but BLEND_STABLE_SKIP."""
    return league not in BLEND_STABLE_SKIP and (day or datetime.now(PT).strftime("%Y-%m-%d")) >= BLEND_STABLE_FROM


def calib_key(day=None):
    """🎚️ 11/12 DAILY STUDIES: which dated calibration switches are on for `day` (None = today, Pacific) - the blend's
    stable dials per league and the college football FBS fit. The live tune only re-runs on new finals / odds / box
    scores, and a switch day's 8 AM board can come before any of them (Friday night's last finals are in before midnight):
    sports.run re-tunes whenever this key changes, so a dated fix is in the tune on the morning it starts."""
    d = day or datetime.now(PT).strftime("%Y-%m-%d")
    return ",".join(lg for lg in sd.LEAGUES if blend_stable(d, lg)) + "|fbs" * (d >= NCAAF_FBS_FIT_FROM)


def ncaaf_fbs_rows(games, train, day=None):
    """🏈 11/12: the college football training rows that are FBS-vs-FBS (sports_players.fbs_set, walk-forward) - the rows
    as they are before NCAAF_FBS_FIT_FROM, when the files can't say, or when too few are left (a small test slate)."""
    if (day or datetime.now(PT).strftime("%Y-%m-%d")) < NCAAF_FBS_FIT_FROM:
        return train
    try:
        import sports_players as sp
        keep = []
        for r in train:
            fbs = sp.fbs_set(games, r[0]["start"])
            if fbs is not None and r[0]["home"] in fbs and r[0]["away"] in fbs:
                keep.append(r)
    except Exception as e:                        # noqa: BLE001 - never blocks the tune: every game, as before
        print(f"ncaaf FBS fit skipped: {str(e)[:80]}")
        return train
    return keep if len(keep) >= NCAAF_FBS_FIT_MIN else train


def tune(games, league, prev=None, day=None):
    """Re-pick every setting for one league from its finished games. Returns a params dict. day = the Pacific day the
    tune is for (the dated 11/12 calibration fixes read it; None = today)."""
    fin = finals(games, league)
    if len(fin) < 60:
        return prev
    best, held = None, None
    for km in K_MULTS:
        k = BASE_K[league] * km
        for hfa in HFA_GRID:
            _, rows = replay(fin, k, hfa)
            # (11/11: the windows count the rows the replay KEEPS - since 11/4 college hoops drops its non-D1 games,
            #  so a window cut on len(fin) ran past the end: every grid point scored on 0 games, the first combo (half K,
            #  home edge 0) "won" and the college hoops retune sat stuck at home edge 0 / the starting trust)
            warm = max(30, len(rows) // 4)
            ev_from = max(warm, len(rows) - EVAL_GAMES)
            ll = logloss([(f["p_elo"], y) for _, f, y, _ in rows[ev_from:] if y != 0.5])
            if best is None or ll < best[0]:
                best = (ll, k, hfa, rows)
            if prev and (k, hfa) == (prev.get("k"), prev.get("hfa")) and len(rows) - ev_from >= MIN_ODDS_GAMES:
                held = (ll, k, hfa, rows)
    # (11/11 sweep: THE RATINGS DON'T FLIP ON A TIE. The grid's top two sit 0.0004-0.0008 log-loss apart on 900 games -
    #  nothing - so every final that came in flipped the pick: college football's reaction speed went 25 -> 37.5 -> 25
    #  six times on Saturday 11/7 and eight on 10/31, hockey's 11 times in 10/20-11/5, and each flip re-rated every team
    #  (Kansas St's raw read 68% at 25, 58% at 37.5 - the 🔍 gap play's own number, 10 points apart an hour apart with no
    #  news). Yesterday's speed / home edge stay unless another point beats them by TUNE_KEEP or more.)
    if held is not None and held[0] - best[0] < TUNE_KEEP:
        best = held
    ll_elo, k, hfa, rows = best
    warm = max(30, len(rows) // 4)
    ev_from = max(warm, len(rows) - EVAL_GAMES)
    train = [(g, f, y, m) for g, f, y, m in rows[warm:] if y != 0.5][-TRAIN_GAMES:]   # weights: the recent seasons
    if league == "ncaaf":                             # 🏈 11/12: the read is fit on FBS-vs-FBS games (NCAAF_FBS_FIT_FROM)
        train = ncaaf_fbs_rows(games, train, day)
    ev = [r for r in rows[ev_from:] if r[2] != 0.5]
    # 2. our own view
    w = fit_logistic([_own_x(f) for _, f, _, _ in train], [y for _, _, y, _ in train],
                     prior=[0.0, 1.0] + [0.0] * (len(FEATURES) - 1))
    params = {"w": w, "trust": TRUST_CAUTIOUS, "move_w": 0.0}
    ll_own = logloss([(own_p(params, f), y) for _, f, y, _ in ev])
    # 3. market blend (trust + line movement), fit on recent games that had odds
    odds = [(g, f, y) for g, f, y, _ in ev if market_p(g) is not None]
    ll_mkt = logloss([(market_p(g), y) for g, _, y in odds]) if odds else None
    ll_final = None
    stable = blend_stable(day, league)                # 🎚️ 11/12: the dials on EVERY game with odds, pulled to zero
    b_prior, b_lam = ([0.0, 0.0, 0.0, 0.0], BLEND_LAM) if stable else ([TRUST_CAUTIOUS, 0.0, 0.0, 0.0], 8.0)
    if stable:
        params["trust"] = 0.0                         # (the ratings read's gap to the close knows nothing - A2 / A4)
    if len(odds) >= MIN_ODDS_GAMES:
        # what Vegas misses, learned from history: how far to trust our read, line movement, Vegas's own
        # favorite/longshot bias (cal) and home underdogs (hdog)
        if stable:
            odds = [(g, f, y) for g, f, y, _ in rows[warm:] if y != 0.5 and market_p(g) is not None]
            ll_mkt = logloss([(market_p(g), y) for g, _, y in odds])   # (the close on the same games as the blend)
        X = [[logit(own_p(params, f)) - logit(market_p(g)), line_move(g), logit(market_p(g)), home_dog(market_p(g), g)]
             for g, f, _ in odds]
        off = [logit(market_p(g)) for g, _, _ in odds]
        w4 = fit_logistic_offset(X, [y for _, _, y in odds], off, prior=b_prior, lam=b_lam)
        w4[0] = min(1.0, max(0.0, w4[0]))
        params["trust"], params["move_w"], params["cal"], params["hdog"] = w4
        params["blend"] = "stable" if stable else "last900"
        ll_final = logloss([(sigmoid(o + sum(a * b for a, b in zip(w4, x))), y) for o, x, (_, _, y) in zip(off, X, odds)])
        # the honest test: fit the blend on the first 2/3 of these games, grade it on the last 1/3 it never saw
        cut = len(odds) * 2 // 3
        wt = fit_logistic_offset(X[:cut], [y for _, _, y in odds[:cut]], off[:cut], prior=b_prior, lam=b_lam)
        wt[0] = min(1.0, max(0.0, wt[0]))
        test = [(sigmoid(o + sum(a * b for a, b in zip(wt, x))), y) for o, x, (_, _, y) in zip(off[cut:], X[cut:], odds[cut:])]
        mk_test = [(sigmoid(o), y) for o, (_, _, y) in zip(off[cut:], odds[cut:])]
        params["oos"] = {"games": len(test), "acc": round(sum((q > 0.5) == (y == 1.0) for q, y in test) / len(test), 4),
                         "acc_market": round(sum((q > 0.5) == (y == 1.0) for q, y in mk_test) / len(mk_test), 4),
                         "ll": round(logloss(test), 4), "ll_market": round(logloss(mk_test), 4)}
    # 4. spreads: expected margin
    sp = {}
    if league in SPREAD_LEAGUES:
        sw = fit_linear([_spread_x(f) for _, f, _, _ in train], [m for _, _, _, m in train])
        res = [m - sum(a * b for a, b in zip(sw, _spread_x(f))) for _, f, _, m in train]
        sigma = max(6.0, math.sqrt(sum(r * r for r in res) / max(1, len(res))))
        lined = [(g, f, m) for g, f, _, m in rows[ev_from:] if _num(g.get("spread_home")) is not None]
        strust = 0.2
        if len(lined) >= MIN_ODDS_GAMES:
            def err(t):
                return sum((m - (-_num(g["spread_home"]) + t * (sum(a * b for a, b in zip(sw, _spread_x(f)))
                                                                 + _num(g["spread_home"])))) ** 2 for g, f, m in lined)
            strust = min([i / 20 for i in range(21)], key=err)
        sp = {"sw": sw, "sigma": sigma, "strust": strust, "spread_games": len(lined)}
        # the cover study: do big favorites cover as often as the curve says? (every past game with a spread)
        ats = [(g, f, 1.0 if m + _num(g["spread_home"]) > 0 else 0.0) for g, f, _, m in rows
               if _num(g.get("spread_home")) is not None and m + _num(g["spread_home"]) != 0]
        base = {**params, **sp, "bfav": 0.0}
        big = [(g, f, y) for g, f, y in ats if big_fav(_num(g["spread_home"]))]
        if len(big) >= 40:
            off = [logit(cover_p(base, f, g, "home")) for g, f, _ in ats]
            X = [[big_fav(_num(g["spread_home"]))] for g, _, _ in ats]
            sp["bfav"] = fit_logistic_offset(X, [y for _, _, y in ats], off, prior=[0.0],   # 🎚️ 11/12 (B5): the same pull
                                             lam=BLEND_LAM if blend_stable(day) else 4.0)[0]          # as the blend's dials - at
            #   lam 4 the dial was noise in the pros (the NFL's flips sign season to season, se 0.15-0.2; the side it
            #   picked on every 7.5+ NFL spread covered 47.2% on 386) and it alone chose the spread lean on every game
            #   with a big favorite (live NBA leans laying 12.5-16.5: 0-4). College hoops' is real (-0.03 to -0.05, se
            #   0.02, the dog on a big number 51.1-51.4%) and comes through the pull.
        fav_cov = [y if big_fav(_num(g["spread_home"])) > 0 else 1 - y for g, _, y in big]
        sp["big_fav_games"] = len(big)
        sp["big_fav_cover"] = round(sum(fav_cov) / len(fav_cov), 3) if fav_cov else None
    acc = sum((own_p(params, f) > 0.5) == (y == 1.0) for _, f, y, _ in ev) / max(1, len(ev))
    mkt_acc = sum((market_p(g) > 0.5) == (y == 1.0) for g, _, y in odds) / len(odds) if odds else None
    return {
        "k": k, "hfa": hfa, **params, **sp,
        "weights": {name: round(v, 3) for name, v in zip(FEATURES, w[1:])},
        "games": len(fin), "eval_games": len(ev), "odds_games": len(odds),
        "logloss_elo": round(ll_elo, 4), "logloss_own": round(ll_own, 4),
        "logloss_market": round(ll_mkt, 4) if ll_mkt is not None else None,
        "logloss_final": round(ll_final, 4) if ll_final is not None else None,
        "accuracy": round(acc, 4), "market_accuracy": round(mkt_acc, 4) if mkt_acc is not None else None,
        "tuned": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"),
    }


def tune_all(games, model):
    """Self-tune: refresh every league's params and append what changed to the learning log."""
    today = datetime.now(PT).strftime("%Y-%m-%d")
    for lg in sd.LEAGUES:
        prev = model["params"].get(lg)
        new = tune(games, lg, prev)
        if not new or new is prev:
            continue
        if lg == "nhl":                                   # the hockey study: the line + only the factors it proved
            try:
                with open(os.path.join(sd.DATA, "hockey.json")) as fh:
                    hk = json.load(fh)
                new["hockey"] = {k: v for k, v in (hk.get("weights") or {}).items() if k in ("b2b", "rest")}
            except (OSError, ValueError):
                pass
        change = []
        if prev:
            if new["k"] != prev["k"]:
                change.append(f"reaction speed {prev['k']:g} → {new['k']:g}")
            if new["hfa"] != prev["hfa"]:
                change.append(f"home edge {prev['hfa']} → {new['hfa']}")
            if abs(new["trust"] - prev["trust"]) > 1e-9:
                change.append(f"trust {prev['trust']:.0%} → {new['trust']:.0%}")
            for name in FEATURES[1:]:
                a, b = prev.get("weights", {}).get(name, 0), new["weights"][name]
                if abs(b - a) >= 0.05:
                    change.append(f"{name} weight {a:+.2f} → {b:+.2f}")
        model["params"][lg] = new
        if not change and prev and any(e["date"] == today and e["league"] == lg for e in model["log"][-50:]):
            continue                                   # retrained, nothing moved: one log line per day is enough
        model["log"].append({"date": today, "league": lg, **{k: new[k] for k in (
            "k", "hfa", "trust", "move_w", "games", "odds_games", "logloss_own", "logloss_market",
            "logloss_final", "accuracy", "market_accuracy")},
            "change": "; ".join(change) or ("first tune" if not prev else "no change")})
    model["log"] = model["log"][-3000:]
    model["tuned_on"] = datetime.now(timezone.utc).astimezone(PT).strftime("%b %-d, %-I:%M %p PT")
    return model


def default_params(league):
    return {"k": BASE_K[league], "hfa": DEFAULT_HFA[league], "w": [0.0, 1.0] + [0.0] * (len(FEATURES) - 1),
            "trust": TRUST_CAUTIOUS, "move_w": 0.0, "sw": [0.0, 1.0] + [0.0] * (len(FEATURES) - 1), "sigma": 13.0, "strust": 0.2}


def ratings(games, model):
    """Current ratings per league with today's params -> {league: Elo}."""
    out = {}
    for lg in sd.LEAGUES:
        p = model["params"].get(lg) or default_params(lg)
        out[lg], _ = replay(finals(games, lg), p["k"], p["hfa"])
    return out
