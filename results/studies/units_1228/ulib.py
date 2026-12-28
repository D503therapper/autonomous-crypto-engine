"""12/28 - 1u AND 2u PLAYS ON A REAL EDGE: the shared loader. Every league's replay rows on today's code (the rebuild's
hockey / college hoops rows, the winners study's AFTER rows for the NFL / college football / the NBA - the board the
12/28 wiring builds), each row with the size the LIVE board gives it on 12/28 (`now_u`) and its ANGLES:
  study  = the dog score's study part, capped (dog_score - dog_base)      unc = the same before STUDY_CAP
  npos / nneg = how many study parts point FOR / AGAINST the dog          own = the own-read term (dog_base)
Halves: A / B by wlib.SPLIT (football 2018-21 / 2022-26, NBA / hockey 2018-22 / 2023-26, college hoops 2024-25 / 2025-27)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "winners_1228"))
from wlib import *  # noqa
import wlib, hlib

AFTER = os.path.join(os.path.dirname(W), "rows_after")


def prep(r):
    p = r.get("parts") or {}
    base = r.get("dog_base") or 0.0
    sc = r.get("dog_score")
    r["unc_score"] = p.get("_uncapped", sc)
    r["study"] = (sc - base) if sc is not None else None
    r["unc"] = (r["unc_score"] - base) if r["unc_score"] is not None else None
    ks = [(k, v) for k, v in p.items() if k != "_uncapped" and isinstance(v, (int, float))]
    r["npos"] = sum(1 for _, v in ks if v > 0)
    r["nneg"] = sum(1 for _, v in ks if v < 0)
    r["own"] = base
    r["wgap"] = (r["w_p"] - pm(r)) * 100 if r.get("w_p") is not None else None
    r["marg"] = (r["w_p"] - 1 / r["dec"]) * 100 if r.get("w_p") is not None else None
    r["early"] = hlib.early_dec(r) if r["league"] in ("nhl",) else _open(r)
    r["x"] = r.get("x") or {}
    return r


def _open(r):
    ho, ao = r.get("ml_home_open"), r.get("ml_away_open")
    if ho in (None, "") or ao in (None, ""):
        return None
    try:
        return hlib._dec(ho if r["side"] == "home" else ao)
    except ValueError:
        return None


def rows(lg):
    if lg == "nhl":
        R = load("nhl", hlib.ROWS)
    elif lg == "ncaab":
        R = load("cbb", hlib.ROWS)
    elif lg == "nba":
        R = load("nba", AFTER)
    elif lg == "nfl":
        R = load("nfl", AFTER)
    else:
        R = load("cfb", AFTER)
    return [prep(r) for r in R]


def cap(r, u):
    """the 12/22 caps: the raw own read 6c+ over the price / a dog at +200 or longer = ½u"""
    if (r.get("edge_own") or 0) >= 0.06 - 1e-9 or r["odds"] >= 200:
        return min(u, 0.5)
    return u


def max_spot(r):
    """the hockey 💎 spot: the gated Dog, rested (36h), the favorite on a back-to-back, the dog score 8+ (the replay has
    no injury report, so the score is the no-absence score)"""
    x = r["x"]
    return bool(r["league"] == "nhl" and r.get("kind") == "dog" and r.get("dog_gate") and x.get("rested_vs_b2b")
                and (r.get("dog_score") or 0) >= 8 and not x.get("day_game_me") and (x.get("hrs_me") or 99) >= 36)


def nhl_fav_play(r):
    return (-150 <= r["odds"] <= -101 and r.get("marg") is not None and r["marg"] >= 1.0 and not r.get("fighting")
            and r.get("good") and r.get("leg_tier") in ("lock", "value"))


def cbb_max(r):
    """the college hoops 💎: a favorite -150..-101 Lock-grade on its WEIGHED read (56%+, over the no-vig market and the
    real price, a real play)"""
    return bool(r["league"] == "ncaab" and -150 <= r["odds"] <= -101 and r.get("w_p") is not None and r["w_p"] >= 0.56
                and r["w_p"] * r["dec"] > 1 and r["w_p"] > pm(r) and r.get("good") and not r.get("fighting") and not r.get("trap"))


def now_u(r):
    """the size the live board gives this row on 12/28 (after the rebuild / winners wiring); 0 = no play.
    -> (units, label)"""
    lg, k, o = r["league"], r.get("kind"), r["odds"]
    if lg == "nhl":
        if o < 0:
            return (cap(r, 1.0), "nhl fav value play") if nhl_fav_play(r) else (0, None)
        if k == "dog":
            if not r.get("dog_gate"):
                return 0.5, "nhl fallback Dog"
            if max_spot(r):
                return cap(r, 2.0), "nhl 💎 max play"
            return (cap(r, 2.0), "nhl Dog +100..+150") if o <= 150 else (0.5, "nhl Dog +151..+350")
        if k == "dogplay":
            return (cap(r, 2.0), "nhl runner-up +100..+150") if o <= 150 else (0.5, "nhl runner-up +151..+350")
        if k == "floor":
            return 0.5, "nhl floor"
        return 0, None
    if lg == "nba":
        if k == "dog":
            return (cap(r, 1.0), "nba Dog, own read over") if r.get("own_beats") else (0.5, "nba Dog, thin")
        if k == "nbafav":
            return cap(r, 1.0), "nba favorite play"
        if k == "nbafloor":
            return 0.5, "nba floor"
        if k == "floor":
            return 0.5, "nba (general floor)"
        if k in ("lock", "play", "solo", "dogplay"):
            return 0.5, "nba other"
        return 0, None
    if lg == "ncaab":
        if k == "ncaabplay":
            if o < 0:
                return 0.5, "cbb favorite slot"
            return (0.5, "cbb slot dog, road read 3") if (r.get("dog_read") or 0) < 4 else (cap(r, 1.0), "cbb slot dog")
        if k == "floor":
            return 0, None                       # the general floor takes no college hoops dog
        if cbb_max(r) and k in ("lock", "play"):
            return 2.0 if min(r.get("games_in") or 99, r.get("opp_games_in") or 99) >= 10 else 1.0, "cbb 💎 max play"
        if k in ("lock", "play"):
            return 0.5, "cbb other fav"
        return 0, None
    if lg == "nfl":
        if k in ("dog", "dogplay", "floor", "lock", "play", "solo", "night"):
            return 0.5, {"dog": "nfl Dog (study 5+)", "dogplay": "nfl runner-up", "floor": "nfl floor", "lock": "nfl Lock"}.get(k, "nfl other")
        return 0, None
    if lg == "ncaaf":
        if k == "dog":
            if not r.get("dog_gate") and not (r.get("study") or 0) >= 4:
                return 0.5, "cfb fallback Dog"
            return (cap(r, 2.0), "cfb Dog +100..+150") if o <= 150 else (cap(r, 1.0), "cfb Dog +151..+350")
        if k == "lock":                           # (live the thin college Lock is STAMPED 1u since 11/17; the rig's own units say ½u)
            return cap(r, 1.0), ("cfb Lock, thin (1u since 11/17)" if (r.get("units") or 1.0) < 1 else "cfb Lock, not thin")
        if k in ("floor", "play", "solo", "dogplay", "night"):
            return 0.5, {"floor": "cfb floor", "play": "cfb value play"}.get(k, "cfb other")
        return 0, None
    return 0, None


def stack(r):
    """the study angles' sum before STUDY_CAP, WITHOUT the line-move points (the replay's line move reads open -> close;
    live it reads open -> 8 AM) - what sports.angle_stack reads"""
    return (r["unc"] - (r["parts"].get("drift") or 0)) if r.get("unc") is not None else None


def gem_ok(r):
    """where a 💎 may sit in hockey: the gated Dog / runner-up under +200 whose raw own read is not 6c+ over the price
    (the 12/22 caps hold those to ½u - and a 💎 is 3u)"""
    return bool(r["league"] == "nhl" and r.get("dog_gate") and r.get("kind") in ("dog", "dogplay") and 100 <= r["odds"] < 200
                and (r.get("edge_own") or 0) < 0.06)


def gem(r):
    """the hockey 💎 from 12/29: the spot it has - the Dog, rested, the favorite on a back-to-back, score 8+ - where a
    12/22 cap doesn't hold the play (under +200, the raw own read not 6c+ over). THE STACK (10+ before the cap, the line
    move left out) is NOT a 💎: in sample - u4 / the README."""
    return gem_ok(r) and max_spot(r)


def gem_stack(r):
    """the candidate that did not earn the label: the gated Dog / runner-up whose angles add to 10+ (no line move)"""
    return gem_ok(r) and (stack(r) or 0) >= 10


def cbb_gems(R):
    """the college hoops 💎 as it posts: one a night, the bigger weighed edge first, both teams 10+ games"""
    by = defaultdict(list)
    for r in R:
        if cbb_max(r) and min(r.get("games_in") or 99, r.get("opp_games_in") or 99) >= 10:
            by[r["date"]].append(r)
    return [max(v, key=lambda r: (round(r["w_p"] * r["dec"], 4), r["w_p"])) for v in by.values()]


def after_u(r):
    """the size from the 12/29 games: every 💎 3u, the rest as today"""
    if r["league"] == "nhl" and gem(r):
        return 3.0, "nhl 💎 max play"
    u, lab = now_u(r)
    if lab == "nhl 💎 max play":                  # (a 💎 spot at +200 or longer / the own read 6c+ over: no label, the Dog's own size)
        return (cap(r, 2.0), "nhl Dog +100..+150") if r["odds"] <= 150 else (0.5, "nhl Dog +151..+350")
    if lab == "cbb 💎 max play":
        return (3.0, lab) if u == 2.0 else (1.0, "cbb favorite under 10 games (no 💎)")
    return u, lab


def money(rs, uf, price="dec"):
    """-> dict(net, stake, n, w, lowA.., worst, hv) over rs under size fn uf"""
    net = stk = 0.0
    hv = {"A": 0.0, "B": 0.0}
    seas = defaultdict(float)
    days = defaultdict(float)
    n = w = 0
    for r in rs:
        u = uf(r)
        if not u:
            continue
        dec = r[price] if price != "dec" else r["dec"]
        if not dec:
            continue
        g = u * (dec - 1) if r["y"] else -u
        net += g; stk += u; hv[r["half"]] += g; seas[r["sea"]] += g; days[r["date"]] += g
        n += 1; w += r["y"]
    return dict(net=net, stake=stk, n=n, w=w, hv=hv, seas=dict(seas), worst=worst([days[d] for d in sorted(days)]),
                roi=100 * net / stk if stk else 0.0)


def mline(name, rs, uf, say=print, price="dec", w=44):
    m = money(rs, uf, price)
    up = sum(1 for v in m["seas"].values() if v > 0)
    say(f"  {name:{w}s} {m['w']:4d}-{m['n'] - m['w']:<4d} {m['net']:+7.1f}u on {m['stake']:6.1f}u ({m['roi']:+5.1f}%) | A {m['hv']['A']:+6.1f}u B {m['hv']['B']:+6.1f}u | "
        f"seas {up}/{len(m['seas'])} | worst {m['worst']:+6.1f}u")
    return m
