"""THE SKEPTIC'S AUDIT (12/6): every live kind of unit play against (1) its own price, (2) the closing line.
Run from the repo root:  python3 results/studies/skeptic_1206/audit.py  > results/studies/skeptic_1206/audit.out
Reads only files in the repo. Changes nothing."""
import csv, glob, json, math, os, random, sys, collections
from datetime import datetime, timezone

sys.path.insert(0, os.getcwd())
import sports, sports_early

D = "data/sports/"
random.seed(1206)
SIMS = 20000
PT_SPREAD = 0.03      # one point of a hoops / football spread ~ 3 points of cover chance (rough - said so in the README)
PT_TOTAL = 0.025      # one point of a college / NBA total ~ 2.5 points


def dec(o):
    o = float(o)
    return 1 + (o / 100 if o > 0 else 100 / -o)


def imp(o):
    return 1 / dec(o)


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


GAMES = {}
for f in glob.glob(D + "games/*/*.csv"):
    with open(f) as fh:
        for r in csv.DictReader(fh):
            GAMES[r["id"]] = r


def close_of(gid, side, market, line=None):
    """-> (the no-vig closing chance of OUR bet at OUR number, our side's closing price, line points we beat the close
    by, None when the file has no close)."""
    g = GAMES.get(gid)
    if not g:
        return None
    if market == "ml":
        a, b = num(g["ml_home"]), num(g["ml_away"])
        if not a or not b:
            return None
        mine, opp = (a, b) if side == "home" else (b, a)
        return {"p": imp(mine) / (imp(mine) + imp(opp)), "close": mine, "pts": None}
    if market == "spread":
        sh = num(g["spread_home"])
        if sh is None or line is None:
            return None
        cl = sh if side == "home" else -sh
        pts = float(line) - cl                                # + = we got more points than the close gives
        oh, oa = num(g["spread_home_odds"]), num(g["spread_away_odds"])
        return {"p": min(0.95, max(0.05, 0.5 + PT_SPREAD * pts)), "close": (oh if side == "home" else oa), "pts": pts, "close_line": cl}
    if market == "total":
        t = num(g["total"])
        if t is None or line is None:
            return None
        pts = (t - float(line)) if side == "over" else (float(line) - t)
        return {"p": min(0.95, max(0.05, 0.5 + PT_TOTAL * pts)), "close": num(g["over_odds" if side == "over" else "under_odds"]), "pts": pts, "close_line": t}
    return None


# ---------------------------------------------------------------- the rows: every graded unit play, once (the dashboard's own ledger)
P = json.load(open(D + "picks.json"))
E = sports_early.load().get("picks") or []
led = sports.units_ledger(P, E)


def board_class(p, l):
    lg = l.get("league")
    if p.get("kind") == "pick":
        return "old Sept picks (parlay-leg era)"
    if p.get("max_play"):
        return "hockey max play"
    if p.get("ncaab_max"):
        return "college hoops max play"
    if p.get("gap"):
        return "gap play - college football (PAUSED 11/13)" if lg == "ncaaf" else "gap play - college hoops"
    if p.get("ncaab_play"):
        return "college hoops %s slot" % ((p["ncaab_play"] or {}).get("slot") or "?")
    if p.get("stack_play"):
        return "college hoops spread stack play"
    if p.get("floor"):
        return "NBA floor" if (p["floor"] or {}).get("nba") else "daily floor"
    if p.get("nba_fav"):
        return "NBA favorite play"
    if p.get("dog_play"):
        return "runner-up dog"
    if p.get("kind") == "dog":
        return "Dog of the Day - " + {"nhl": "hockey", "nba": "NBA", "nfl": "football", "ncaaf": "football"}.get(lg, lg)
    if p.get("kind") in ("lock", "solo"):
        return "Lock of the Day"
    return "other value plays (favorites)" if float(l.get("odds") or 0) < 0 else "other value plays (dogs)"


EARLY_NAME = {"alt_over": "altitude over (college hoops)", "nba_out_over": "NBA over, main guys out", "bye": "bye-week dog",
              "blowout": "blew-somebody-out spot (PAUSED 11/11)", "engine": "college engine spot (PAUSED 10/24)",
              "hammered": "hammered spot (PAUSED 11/22)", "nba_open": "NBA opening-line play", "euro_under": "Europe morning NFL under",
              "monday": "Monday night dog", "east_west": "East-to-West dog", "best": "exam scan / best early dog", None: "exam scan / best early dog"}

ROWS = []
ebykey = {}
for e in E:
    if e.get("result") in ("won", "lost", "push") and e.get("odds"):
        day = datetime.strptime(e["start"][:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc).astimezone(sports.PT).strftime("%Y-%m-%d")
        ebykey[(day, e["team"], e["odds"])] = e
for p, u, net, _usd in led["rows"]:
    if u <= 0:
        continue
    l = p["legs"][0]
    if p.get("kind") == "early":
        e = ebykey.get((p["date"], l["team"], l["odds"]))
        market = e.get("market") or "ml"
        row = {"date": p["date"], "cls": "EARLY: " + EARLY_NAME.get(e.get("spot"), str(e.get("spot"))), "league": e.get("league"),
               "team": e["team"], "market": market, "odds": e["odds"], "line": e.get("line"), "gid": e["game_id"], "side": e["side"],
               "early": True, "best": False}
    else:
        row = {"date": p["date"], "cls": board_class(p, l), "league": l.get("league"), "team": l["team"], "market": l.get("market") or "ml",
               "odds": l["odds"], "line": l.get("line"), "gid": l.get("game_id"), "side": l.get("side"), "early": False, "best": bool(p.get("best"))}
    row.update(u=u, net=net, won=net > 0, push=net == 0)
    row["c"] = close_of(row["gid"], row["side"], row["market"], row["line"])
    ROWS.append(row)


def sim_p(rows, key="net"):
    """How often luck alone does this: every bet a coin weighted at the CLOSE's no-vig chance of it (no edge on the
    market, the vig paid) - the share of SIMS runs whose units are at or over what we really made."""
    rows = [r for r in rows if r["c"] and not r["push"]]
    if not rows:
        return None
    real = sum(r["net"] for r in rows)
    hit = 0
    for _ in range(SIMS):
        s = 0.0
        for r in rows:
            s += r["u"] * (dec(r["odds"]) - 1) if random.random() < r["c"]["p"] else -r["u"]
        hit += s >= real
    return hit / SIMS


def line(name, rows, sims=True):
    rows = [r for r in rows if not r["push"]]
    n = len(rows)
    if not n:
        return None
    w = sum(r["won"] for r in rows)
    units, staked = sum(r["net"] for r in rows), sum(r["u"] for r in rows)
    flat = sum((dec(r["odds"]) - 1) if r["won"] else -1 for r in rows) / n
    e_be = sum(imp(r["odds"]) for r in rows)                  # wins needed to break even at the prices we took
    cr = [r for r in rows if r["c"]]
    e_cl = sum(r["c"]["p"] for r in cr)
    var = sum(r["c"]["p"] * (1 - r["c"]["p"]) for r in cr)
    wc = sum(r["won"] for r in cr)
    z = (wc - e_cl) / math.sqrt(var) if var else None
    ml = [r for r in cr if r["market"] == "ml"]
    mv = [(imp(r["c"]["close"]) - imp(r["odds"])) * 100 for r in ml]   # + = the close is shorter than we paid = we beat it
    sp = [r for r in cr if r["market"] != "ml"]
    lp = [r["c"]["pts"] for r in sp]
    beat = sum(m > 0.05 for m in mv) + sum(x > 0 for x in lp)
    same = sum(abs(m) <= 0.05 for m in mv) + sum(x == 0 for x in lp)
    worse = sum(m < -0.05 for m in mv) + sum(x < 0 for x in lp)
    ev = sum(r["c"]["p"] * dec(r["odds"]) - 1 for r in cr) / len(cr) if cr else None   # what the close says each bet was worth
    rets = [(dec(r["odds"]) - 1) if r["won"] else -1 for r in rows]
    se = math.sqrt(sum((x - flat) ** 2 for x in rets) / max(1, n - 1) / n)   # one standard error of the flat ROI
    return {"se": se, "name": name, "n": n, "w": w, "l": n - w, "units": units, "staked": staked, "roi_u": units / staked, "flat": flat,
            "e_be": e_be, "e_cl": e_cl, "n_cl": len(cr), "w_cl": wc, "z": z, "beat": beat, "same": same, "worse": worse,
            "mv": sum(mv) / len(mv) if mv else None, "lp": sum(lp) / len(lp) if lp else None, "ev": ev,
            "luck": sim_p(rows) if sims else None}


def show(x):
    if not x:
        return
    f = lambda v, s: "   n/a" if v is None else s % v
    print("%-46s %3d-%-3d %+7.2fu on %5.1fu  ROI %+6.1f%%  flat %+6.1f%% | break-even wins %5.1f | close expects %5.1f of %3d, got %3d, z %s, luck %s | CLV beat %d same %d worse %d, ML move %s pts, line %s pts | close-EV %s"
          % (x["name"][:46], x["w"], x["l"], x["units"], x["staked"], 100 * x["roi_u"], 100 * x["flat"], x["e_be"], x["e_cl"], x["n_cl"], x["w_cl"],
             f(x["z"], "%+.2f"), f(x["luck"], "%.3f"), x["beat"], x["same"], x["worse"], f(x["mv"], "%+.2f"), f(x["lp"], "%+.2f"),
             "n/a" if x["ev"] is None else "%+.1f%%" % (100 * x["ev"])))


OUT = {}
print("=" * 30, "THE WHOLE BOARD (every graded unit play, the dashboard's own ledger)")
for nm, sel in (("ALL unit plays 9/27-12/5", lambda r: True), ("  board plays only", lambda r: not r["early"]), ("  early plays only", lambda r: r["early"]),
                ("since 10/25", lambda r: r["date"] >= "2026-10-25"), ("since 11/17 (today's sizing)", lambda r: r["date"] >= "2026-11-17"),
                ("before 10/25", lambda r: r["date"] < "2026-10-25"),
                ("moneyline DOGS (plus money)", lambda r: r["market"] == "ml" and r["odds"] > 0), ("moneyline FAVORITES", lambda r: r["market"] == "ml" and r["odds"] < 0),
                ("spreads + totals", lambda r: r["market"] != "ml")):
    x = line(nm, [r for r in ROWS if sel(r)])
    OUT[nm.strip()] = x
    show(x)
print()
print("=" * 30, "BY SIZE")
for nm, lo, hi in (("½u", 0, 0.75), ("1u-1.5u", 0.75, 1.75), ("2u-2.5u", 1.75, 2.75), ("3u+", 2.75, 99)):
    show(line(nm, [r for r in ROWS if lo < r["u"] <= hi]))
print()
print("=" * 30, "BY SPORT")
for lg in sorted({r["league"] for r in ROWS if r["league"]}):
    show(line(lg, [r for r in ROWS if r["league"] == lg]))
print()
print("=" * 30, "BY KIND (each play in ONE kind; the ⭐ is an overlay below)")
kinds = collections.defaultdict(list)
for r in ROWS:
    kinds[r["cls"]].append(r)
for k in sorted(kinds, key=lambda k: (k.startswith("EARLY"), -len(kinds[k]))):
    x = line(k, kinds[k])
    OUT[k] = x
    show(x)
print()
show(line("⭐ ENGINE'S BEST PICK (overlay)", [r for r in ROWS if r["best"]]))
show(line("Dog of the Day - all sports", [r for r in ROWS if r["cls"].startswith("Dog of the Day") or r["cls"] == "hockey max play"]))
show(line("college hoops - every unit play", [r for r in ROWS if r["league"] == "ncaab"]))
print()
print("=" * 30, "MONTH BY MONTH")
for m in sorted({r["date"][:7] for r in ROWS}):
    show(line(m, [r for r in ROWS if r["date"][:7] == m], sims=False))
print()
print("=" * 30, "WEEK BY WEEK (units)")
wk = collections.defaultdict(list)
for r in ROWS:
    wk[datetime.strptime(r["date"], "%Y-%m-%d").strftime("%G-W%V")].append(r)
for k in sorted(wk):
    x = line(k, wk[k], sims=False)
    print("  %s  %2d-%-2d  %+6.2fu" % (k, x["w"], x["l"], x["units"]))
print()
print("=" * 30, "THE BIGGEST SINGLE RESULTS (does the profit stand on a few bets?)")
top = sorted(ROWS, key=lambda r: -r["net"])[:8]
for r in top:
    print("  %s %-22s %+5d  %.1fu  %+.2fu  %s" % (r["date"], r["team"][:22], r["odds"], r["u"], r["net"], r["cls"]))
tot = sum(r["net"] for r in ROWS)
print("  total %+.2fu; without the top 3 wins %+.2fu; without the top 5 %+.2fu" % (tot, tot - sum(r["net"] for r in top[:3]), tot - sum(r["net"] for r in top[:5])))
print()
print("=" * 30, "ONE STANDARD ERROR OF THE FLAT ROI (how wide the luck is at this sample)")
for k, x in OUT.items():
    if x:
        print("  %-46s n %3d  flat %+6.1f%%  +/- %4.1f%%  (the 95%% range %+.0f%% .. %+.0f%%)" % (k[:46], x["n"], 100 * x["flat"], 100 * x["se"], 100 * (x["flat"] - 1.96 * x["se"]), 100 * (x["flat"] + 1.96 * x["se"])))
print()
print("=" * 30, "THE TOTALS PLAYS ROW BY ROW (our number against the closing number)")
for r in ROWS:
    if r["market"] == "total":
        print("  %s %-34s our %s %s  close %s  pts %+.1f  %s" % (r["date"], r["cls"][7:41], r["side"], r["line"], r["c"]["close_line"], r["c"]["pts"], "won" if r["won"] else "lost"))
no_close = [r for r in ROWS if not r["c"]]
print("\nrows with no close on file: %d of %d" % (len(no_close), len(ROWS)))
json.dump({k: v for k, v in OUT.items() if v}, open("results/studies/skeptic_1206/kinds.json", "w"), indent=1)
