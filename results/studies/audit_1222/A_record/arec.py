"""12/22 FULL ENGINE AUDIT, part A - THE LIVE RECORD FORENSICS - the shared loader (read only).
Every graded board unit play (data/sports/picks.json) and early play (early.json), joined to the pick journal's
close (pick_journal.json), our own line tape (data/sports/line_history - the price at the post, an hour later and
the last look before the start, both sides, so the no-vig number) and the final scores (data/sports/games)."""
import csv
import glob
import json
import math
import os
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
DS = os.path.join(REPO, "data", "sports")
PT = ZoneInfo("America/Los_Angeles")
FROM = "2026-10-25"
DEC = "2026-12-01"
SPREAD_PT = 3.0      # one point of spread ~ 3 points of cover chance (a convention, said in the README)


def ts(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc) if s else None


def dec_of(o):
    return 1 + (o / 100 if o > 0 else 100 / -o)


def imp(o):
    return 1 / dec_of(o)


def cents(ours, close):
    """how many cents better our American price is than the close (+ = we beat it), across the 100 gap."""
    f = lambda o: (o - 100) if o > 0 else (o + 100)
    return f(ours) - f(close)


def novig(a, b):
    try:
        pa, pb = imp(a), imp(b)
        return pa / (pa + pb)
    except Exception:
        return None


_tape = None


def tape():
    global _tape
    if _tape is None:
        _tape = defaultdict(list)
        for f in sorted(glob.glob(os.path.join(DS, "line_history", "2026-*.jsonl"))):
            for ln in open(f):
                d = json.loads(ln)
                _tape[d["g"]].append(d)
        for g in _tape:
            _tape[g].sort(key=lambda d: d["t"])
    return _tape


_games = None


def games():
    global _games
    if _games is None:
        _games = {}
        for f in glob.glob(os.path.join(DS, "games", "*", "2026-*.csv")):
            for r in csv.DictReader(open(f)):
                _games[r["id"]] = r
    return _games


def kind_of(p):
    l = p["legs"][0]
    k = p.get("kind")
    if p.get("max_play"):
        return "💎 hockey max play"
    if p.get("ncaab_max"):
        return "💎 college hoops max play"
    if p.get("floor"):
        f = p["floor"] or {}
        return "NBA floor" if f.get("nba") else "floor (fallback)" if f.get("fallback") else "floor"
    if p.get("dog_play"):
        return "runner-up dog"
    if p.get("gap") is not None:
        return "🔍 gap play " + ("(college football)" if l.get("league") == "ncaaf" else "(college hoops)")
    if p.get("stack_play"):
        return "college hoops spread stack"
    if p.get("ncaab_play"):
        return "college hoops slot (road dog, read 3)" if (p["ncaab_play"] or {}).get("road3") else \
            "college hoops slot " + ("dog" if (l.get("odds") or 0) > 0 else "favorite")
    if p.get("nba_fav"):
        return "NBA favorite play"
    if p.get("forced"):
        return "forced ⭐ side"
    if k == "dog":
        if l.get("league") == "nhl":
            s = l.get("dog_score")
            return "Dog of the Day - hockey " + ("(gated 6+)" if s is not None and s >= 6 else "(fallback)")
        return "Dog of the Day - " + str(l.get("league"))
    if k == "lock":
        return "Lock"
    if k == "play":
        o = l.get("odds") or 0
        return "value play - " + ("spread" if (l.get("market") or "ml") != "ml" else "favorite" if o < 0 else "dog")
    return str(k)


def snap_side(sn, slot, market):
    """our price in one tape look. slot 'h' / 'a'."""
    if market == "ml":
        o, x = sn.get(slot), sn.get("a" if slot == "h" else "h")
        return o, x, None
    spo = sn.get("spo") or [None, None]
    sp = sn.get("sp")
    if sp is None:
        return None, None, None
    i = 0 if slot == "h" else 1
    return spo[i], spo[1 - i], (sp if slot == "h" else -sp)


def tape_read(g, slot, market, posted, start, odds, line=None):
    """the tape at the post, an hour after, and the last look before the start. Returns a dict (missing = None)."""
    out = dict(tp_n=0, relist=False)
    sns = tape().get(g) or []
    if not sns or not posted:
        return out
    pt, st = ts(posted), ts(start) if start else None
    out["tp_n"] = len(sns)
    before = [s for s in sns if ts(s["t"]) <= pt + timedelta(minutes=5)]
    at = before[-1] if before else sns[0]
    o, x, ln = snap_side(at, slot, market)
    # a re-listed game: the price sits in the other slot
    if market == "ml" and o is not None and x is not None and odds is not None:
        if abs(imp(o) - imp(odds)) > 0.035 and abs(imp(x) - imp(odds)) < 0.015:
            slot = "a" if slot == "h" else "h"
            out["relist"] = True
            o, x, ln = snap_side(at, slot, market)
    out.update(post_o=o, post_x=x, post_line=ln, post_t=at["t"], post_gap_min=(pt - ts(at["t"])).total_seconds() / 60)
    if o is not None and x is not None and o != 0 and x != 0:
        out["nv_post"] = novig(o, x)
    hr = [s for s in sns if pt + timedelta(minutes=5) < ts(s["t"]) <= pt + timedelta(minutes=75) and (not st or ts(s["t"]) <= st)]
    if hr:
        o1, x1, l1 = snap_side(hr[-1], slot, market)
        out.update(h1_o=o1, h1_x=x1, h1_line=l1)
    pre = [s for s in sns if not st or ts(s["t"]) <= st + timedelta(minutes=2)]
    if pre and ts(pre[-1]["t"]) > pt:
        oc, xc, lc = snap_side(pre[-1], slot, market)
        out.update(cl_o=oc, cl_x=xc, cl_line=lc, cl_t=pre[-1]["t"],
                   cl_gap_min=((st - ts(pre[-1]["t"])).total_seconds() / 60) if st else None)
        if oc and xc:
            out["nv_close"] = novig(oc, xc)
    return out


def turned(g):
    """did the tape see the two prices change places between two looks (ESPN turned the game round)?"""
    sns = tape().get(g) or []
    for a, b in zip(sns, sns[1:]):
        try:
            ha, aa, hb, ab = imp(a["h"]), imp(a["a"]), imp(b["h"]), imp(b["a"])
        except Exception:
            continue
        if abs(ha - aa) > 0.12 and abs(hb - aa) < 0.03 and abs(ab - ha) < 0.03:
            return b["t"]
        if a.get("sp") and b.get("sp") and abs(a["sp"]) >= 2.5 and a["sp"] == -b["sp"]:
            return b["t"]
    return None


def regrade(g, slot, market, line, side=None):
    """the result off the final score in the game file ('won' / 'lost' / 'push' / None)."""
    r = games().get(g)
    if not r or r.get("status") != "final":
        return None
    try:
        hs, as_ = float(r["home_score"]), float(r["away_score"])
    except (ValueError, TypeError):
        return None
    if market == "total":
        tot = hs + as_
        d = tot - float(line)
        if side == "under":
            d = -d
    else:
        d = (hs - as_) if slot == "h" else (as_ - hs)
        if market == "spread":
            d += float(line)
    return "won" if d > 0 else "lost" if d < 0 else "push"


def band(o, market):
    if market != "ml":
        return "spread / total"
    return "fav -150..-121" if o <= -121 else "fav -120..-101" if o < 100 else "+100..+120" if o <= 120 else \
        "+121..+150" if o <= 150 else "+151..+199" if o < 200 else "+200..+350"


def tier(u):
    return "½u" if u < 0.75 else "1u" if u < 1.25 else "1.5u" if u < 1.75 else "2u" if u < 2.25 else "2.5-3u" if u < 3.25 else "4u+"


def load():
    ps = json.load(open(os.path.join(DS, "picks.json")))
    jr = {}
    for j in json.load(open(os.path.join(DS, "pick_journal.json"))):
        jr[(j["date"], j["game_id"], j["team"], j["market"], j.get("kind"))] = j
        jr.setdefault((j["date"], j["game_id"], j["team"], j["market"]), j)
    rows = []
    for p in ps:
        if p.get("lean") or p.get("status") not in ("won", "lost", "push") or not p.get("units") or len(p.get("legs") or []) != 1 \
                or p.get("pulled"):
            continue
        l = p["legs"][0]
        mk = l.get("market") or "ml"
        slot = "h" if (l.get("side") == "home" or (l.get("side") is None and l.get("home"))) else "a"
        j = jr.get((p["date"], l.get("game_id"), l.get("team"), mk, p.get("kind"))) or jr.get((p["date"], l.get("game_id"), l.get("team"), mk)) or {}
        o = l.get("odds")
        r = dict(src="board", date=p["date"], kind=kind_of(p), rawkind=p.get("kind"), u=float(p["units"]), dec=p["dec"], odds=o,
                 res=p["status"], lg=l.get("league"), team=l.get("team"), opp=l.get("opp"), g=l.get("game_id"), market=mk,
                 line=l.get("line"), slot=slot, home=bool(l.get("home")), neutral=bool(l.get("neutral")), posted=p.get("posted"),
                 start=l.get("start"), midday=bool(p.get("midday")), best=bool(p.get("best")), best_2u=bool(p.get("best_2u")),
                 p2=l.get("price_2nd"), p_market=l.get("p_market"), p=l.get("p"), edge_own=l.get("edge_own"),
                 score=l.get("dog_score"), inj_alerts=l.get("injury_alerts") or [], line_alerts=l.get("line_alerts") or [],
                 fresh=l.get("fresh") or [], reasons=l.get("reasons") or [], j_close=j.get("close"), j_pts=j.get("beat_close_pts"),
                 j_close_line=j.get("close_line"), j_line_pts=j.get("beat_close_line_pts"), in_journal=bool(j),
                 owner_post=bool(p.get("owner_post")), upgraded=bool(p.get("upgraded") or p.get("was_dog")),
                 floor=p.get("floor"), fb_thin=bool(l.get("fb_thin_lock")), side=None)
        rows.append(r)
    e = json.load(open(os.path.join(DS, "early.json")))
    for p in e["picks"]:
        if p.get("result") not in ("won", "lost", "push") or not p.get("units") or p.get("pulled"):
            continue
        o = p.get("odds") or -110
        mk = p.get("market") or "ml"
        slot = "h" if p.get("side") == "home" else "a"
        sp = str(p.get("spot") or (p.get("spots") or ["exam scan"])[0] if (p.get("spot") or p.get("spots")) else "exam scan")
        d = ts(p["start"]).astimezone(PT).strftime("%Y-%m-%d")
        rows.append(dict(src="early", date=d, kind="early: " + sp, rawkind="early", u=float(p["units"]), dec=dec_of(o), odds=o,
                         res=p["result"], lg=p.get("league"), team=p.get("team"), opp=p.get("opp"), g=p.get("game_id"), market=mk,
                         line=p.get("line"), slot=slot, home=p.get("side") == "home", neutral=False, posted=p.get("posted"),
                         start=p.get("start"), midday=False, best=False, best_2u=False, p2=p.get("price_2nd"),
                         p_market=p.get("mkt"), p=p.get("own"), edge_own=None, score=None, inj_alerts=[], line_alerts=[],
                         fresh=[], reasons=[], j_close=p.get("close"), j_pts=p.get("clv"), j_close_line=None, j_line_pts=None,
                         in_journal=p.get("close") is not None, owner_post=False, upgraded=False, floor=None, fb_thin=False,
                         side=p.get("side"), key_news=p.get("key_news"), key_out=p.get("key_out"), e_open=p.get("open")))
    for r in rows:
        finish(r)
    return rows


def finish(r):
    mk = r["market"]
    t = tape_read(r["g"], r["slot"], mk, r["posted"], r["start"], r["odds"], r["line"]) if mk in ("ml", "spread") else dict(tp_n=0, relist=False)
    r.update(t)
    r["regrade"] = regrade(r["g"], r["slot"], mk, r["line"], r.get("side"))     # the leg's side follows its team (sync_sides)
    r["turned"] = turned(r["g"])
    if r.get("relist"):       # prices in the other slot at the post (a turn AFTER the post can be real news - Magic 11/24)      # a re-listed game: no close we can trust (CLAUDE.md, the 11/30 rule)
        for k in ("cl_o", "cl_x", "cl_line", "nv_close", "h1_o", "h1_line"):
            r[k] = None
        r["j_close"] = r["j_close_line"] = None
        r["relisted_game"] = True
    # the price-expected win chance: no-vig at the post
    nv = r.get("nv_post")
    if mk == "ml":
        if nv is None or (r.get("post_o") is not None and abs(imp(r["post_o"]) - imp(r["odds"])) > 0.04):
            nv = r["p_market"] if (r["p_market"] and r["src"] == "board") else imp(r["odds"]) / 1.045
        r["nv"] = nv
    else:
        r["nv"] = nv if (nv is not None and mk == "spread" and r.get("post_line") is not None and r["line"] is not None
                         and abs(r["post_line"] - r["line"]) < 0.01) else 0.5
    # the close: prob points (+ = we beat it), cents, and what the bet was worth at the no-vig close
    r["clv_pts"] = r["clv_c"] = r["clv_ev"] = None
    r["clv_src"] = None
    if mk == "ml":
        co = None
        if r.get("cl_o") is not None and r["cl_o"] != 0:
            co, r["clv_src"] = r["cl_o"], "tape"
        elif r["src"] == "board" and r.get("j_close") is not None:
            co, r["clv_src"] = r["j_close"], "journal"
        elif r["src"] == "early" and isinstance(r.get("j_close"), (int, float)) and abs(r["j_close"]) >= 100:
            co, r["clv_src"] = r["j_close"], "early file"
        if co is not None:
            pts = 100 * (imp(co) - imp(r["odds"]))
            if abs(pts) > 20:                 # no close we can trust (a re-listed game with the prices left in their slots)
                r["clv_bad"] = True
            else:
                r["clv_pts"], r["clv_c"] = pts, cents(r["odds"], co)
                if r.get("nv_close") is not None and r["clv_src"] == "tape":
                    r["clv_ev"] = 100 * (r["nv_close"] * r["dec"] - 1)
    elif mk == "spread":
        cl, co = (r.get("cl_line"), r.get("cl_o")) if r.get("cl_line") is not None else (r.get("j_close_line"), r.get("j_close"))
        if cl is None and r.get("j_close") is not None and r.get("j_close_line") is None and r["src"] == "board" and r["in_journal"]:
            cl, co = r["line"], r["j_close"]       # the journal: no moved number = the same number
        if cl is not None and r["line"] is not None:
            lp = r["line"] - cl
            jp = 100 * (imp(co) - imp(r["odds"])) if co else 0.0
            if abs(lp) <= 6:
                r["clv_line"] = lp
                r["clv_pts"] = SPREAD_PT * lp + jp
                r["clv_c"] = cents(r["odds"], co) if co else None
                r["clv_src"] = "tape" if r.get("cl_line") is not None else "journal"
                if r.get("nv_close") is not None and r.get("cl_line") is not None:
                    r["clv_ev"] = 100 * (min(0.99, r["nv_close"] + SPREAD_PT * lp / 100) * r["dec"] - 1)
            else:
                r["clv_bad"] = True
    elif mk == "total" and r.get("j_pts") is not None:
        r["clv_line"] = r["j_pts"]
        r["clv_pts"] = SPREAD_PT * 0.5 * r["j_pts"]        # a point of total ~ 1.5 points of chance
        r["clv_src"] = "early file"
    # the hour after the post
    r["h1_pts"] = None
    if mk == "ml" and r.get("h1_o") and r.get("post_o") and abs(imp(r["post_o"]) - imp(r["odds"])) < 0.04:
        r["h1_pts"] = 100 * (imp(r["h1_o"]) - imp(r["odds"]))
    elif mk == "spread" and r.get("h1_line") is not None and r["line"] is not None and r.get("h1_o"):
        r["h1_pts"] = SPREAD_PT * (r["line"] - r["h1_line"]) + 100 * (imp(r["h1_o"]) - imp(r["odds"]))
    pt, st = ts(r["posted"]), ts(r["start"]) if r["start"] else None
    r["lead_h"] = (st - pt).total_seconds() / 3600 if (pt and st) else None
    lp = pt.astimezone(PT) if pt else None
    r["post_hr"] = lp.hour + lp.minute / 60 if lp else None
    r["post_day"] = lp.strftime("%Y-%m-%d") if lp else None
    r["dow"] = datetime.strptime(r["date"], "%Y-%m-%d").strftime("%a")
    r["pnl"] = r["u"] * (r["dec"] - 1) if r["res"] == "won" else -r["u"] if r["res"] == "lost" else 0.0


def stat(rs):
    rs = [r for r in rs]
    n = len(rs)
    g = [r for r in rs if r["res"] != "push"]
    w = sum(r["res"] == "won" for r in g)
    net = sum(r["pnl"] for r in rs)
    risk = sum(r["u"] for r in rs)
    fl = sum((r["dec"] - 1) if r["res"] == "won" else -1 for r in g)
    ex = sum(r["nv"] for r in g)
    var = sum(r["nv"] * (1 - r["nv"]) for r in g)
    z = (w - ex) / math.sqrt(var) if var > 0 else 0.0
    cs = [r["clv_pts"] for r in rs if r["clv_pts"] is not None]
    cc = [r["clv_c"] for r in rs if r.get("clv_c") is not None]
    ev = [r["clv_ev"] for r in rs if r.get("clv_ev") is not None]
    m = sum(cs) / len(cs) if cs else None
    sd = math.sqrt(sum((c - m) ** 2 for c in cs) / (len(cs) - 1)) if len(cs) > 1 else None
    t = m / (sd / math.sqrt(len(cs))) if (sd and sd > 0) else None
    return dict(n=n, w=w, l=len(g) - w, push=n - len(g), net=net, risk=risk, roi=100 * net / risk if risk else 0, flat=100 * fl / len(g) if g else 0,
                ex=ex, z=z, cn=len(cs), beat=sum(c > 0.05 for c in cs), worse=sum(c < -0.05 for c in cs), cavg=m, ct=t,
                cents=sum(cc) / len(cc) if cc else None, ev=sum(ev) / len(ev) if ev else None, evn=len(ev))


def fmt(name, rs, pad=44):
    if not rs:
        return None
    s = stat(rs)
    c = "no close" if not s["cn"] else (f"close {s['beat']}/{s['cn']} beat, {s['worse']} worse, {s['cavg']:+.2f} pts"
                                        + (f" (t {s['ct']:+.1f})" if s["ct"] is not None else "")
                                        + (f", {s['cents']:+.1f}c" if s["cents"] is not None else "")
                                        + (f", worth {s['ev']:+.1f}% at the no-vig close [{s['evn']}]" if s["ev"] is not None else ""))
    pu = f"-{s['push']}" if s["push"] else ""
    return (f"  {name:{pad}s} {s['w']:3d}-{s['l']}{pu:<3s} {s['net']:+6.1f}u on {s['risk']:5.1f}u ({s['roi']:+6.1f}%) flat {s['flat']:+6.1f}% "
            f"| exp {s['ex']:5.1f} z {s['z']:+.2f} | {c}")
