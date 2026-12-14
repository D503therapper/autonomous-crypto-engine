"""12/14 - THE WEEKLY SIZING + EDGES REVIEW - S8: IS FOOTBALL'S "SHARP MONEY MOVING THIS WAY" A LOOK-AHEAD OPEN
RE-PRICED? (read only - the paid odds history's timestamped looks, never re-pulled; the game files' stored opens)

The reason fires when the price has moved 0.08 logit toward a side from the STORED OPEN (sports.SHARP_ON). In football
the stored open is hung before the two teams' last games; the first FAIR number is the first look after both ended
(tools/early_football_study.ready_at - the early box's own 11/11 FRESH NUMBER definition). So the move splits in two:
   the RE-PRICING  = stored open -> the first fair number (last week's score, not money)
   the GAME WEEK   = the first fair number -> the game-day look (money on a number anybody could bet)
Every side the reason would fire on at the game-day look, by which half carried it, at the game-day price and at the
close. NEW against the 'line-move shape / look-ahead overreaction' studies: those read the paid looks against each
other; this reads the engine's own REASON (the stored ESPN open) - never done.
Usage: STUDY_CACHE=~/.cache/d503_daily1212 python results/studies/weekly_1214/s8_sharp.py > results/studies/weekly_1214/s8_sharp.out"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("STUDY_CACHE", os.path.join(os.path.expanduser("~"), ".cache", "d503_daily1212"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "daily_1212"))
import lib as L  # noqa: E402
import sports_data as sd  # noqa: E402
import sports_model as sm  # noqa: E402

ON, KEEP = 0.08, 0.04


def lg_(p):
    p = min(max(p, 1e-4), 1 - 1e-4)
    return math.log(p / (1 - p))


def rows(lg):
    games = sd.load_games(lg)
    out = []
    for r in L.load_football(lg):
        g = games.get(r["id"])
        if not g or not r["all_ml"] or not r["ml"]:
            continue
        p_open = sm.market_p(g, open_line=True)
        p_close = sm.market_p(g)
        if p_open is None or p_close is None or r["margin"] == 0:
            continue
        looks = sorted(r["all_ml"], key=lambda x: x[0])           # nearest the game first
        now = looks[0]
        if now[0] > 1.6:
            continue                                               # no game-day / day-before look
        fair = max(r["ml"], key=lambda x: x[0])                    # the FIRST fair look (the most days out)
        dh, da, p_now = L.ml_med(now[1])
        _, _, p_fair = L.ml_med(fair[1])
        for side, s in (("home", 1), ("away", -1)):
            won = (r["margin"] > 0) == (s == 1)
            d_now = dh if s == 1 else da
            o_c = L.num(g.get("ml_home" if s == 1 else "ml_away"))
            if o_c is None:
                continue
            total = s * (lg_(p_now) - lg_(p_open))
            week = s * (lg_(p_now) - lg_(p_fair))
            pre = s * (lg_(p_fair) - lg_(p_open))
            am = (d_now - 1) * 100 if d_now >= 2 else -100 / (d_now - 1)
            out.append(dict(lg=lg, season=r["season"], won=won, d=d_now, am=am, dc=L.dec(o_c), total=total, week=week, pre=pre,
                            fair_same=fair[0] == now[0], pn=(p_now if s == 1 else 1 - p_now),
                            pc=(p_close if s == 1 else 1 - p_close)))
    return out


def show(name, rs, pool=None):
    if not rs:
        print(f"  {name:66s} -")
        return
    n, w = len(rs), sum(r["won"] for r in rs)
    exp = sum(r["pn"] for r in rs)
    var = sum(r["pn"] * (1 - r["pn"]) for r in rs)
    roi = sum((r["d"] - 1) if r["won"] else -1 for r in rs) / n
    roic = sum((r["dc"] - 1) if r["won"] else -1 for r in rs) / n
    mid = sorted(r["season"] for r in rs)[n // 2]
    a = [r for r in rs if r["season"] < 2023]
    b = [r for r in rs if r["season"] >= 2023]

    def h(x):
        if not x:
            return "   -"
        return f"{sum(r['won'] for r in x)}-{len(x) - sum(r['won'] for r in x)} {100 * sum((r['d'] - 1) if r['won'] else -1 for r in x) / len(x):+.1f}%"
    clv = 100 * sum(r["pc"] - r["pn"] for r in rs) / n
    out = (f"  {name:66s} {w:4d}-{n - w:<4d} won {w} / the no-vig price expects {exp:6.1f} (z {(w - exp) / math.sqrt(var):+.2f}) | "
           f"game-day price {100 * roi:+6.1f}% | close {100 * roic:+6.1f}% | 2020-22 {h(a)} | 2023-26 {h(b)} | the close moved {clv:+.2f} pts its way after")
    if pool:
        fl = [((r["d"] - 1) if r["won"] else -1) for r in pool]
        rnd = random.Random(1214)
        out += f" | placebo {sum(1 for _ in range(2000) if sum(rnd.sample(fl, n)) / n >= roi - 1e-9)}/2000"
    print(out)


for lg in ("nfl", "ncaaf"):
    R = rows(lg)
    band = [r for r in R if -150 <= r["am"] <= 350 and not (-100 < r["am"] < 100)]
    fired = [r for r in band if r["total"] >= ON]
    print(f"==== {lg.upper()}: {len(R) // 2} games with a stored open, a first fair look and a game-day look (seasons {min(r['season'] for r in R)}-{max(r['season'] for r in R)}); sides in -150..+350: {len(band)}")
    print(f"  the stored open -> the first fair number: |move| 0.08+ in {sum(abs(r['pre']) >= ON for r in R) // 2} of {len(R) // 2} games ({100 * sum(abs(r['pre']) >= ON for r in R) / len(R):.0f}%); 0.16+ in {100 * sum(abs(r['pre']) >= 0.16 for r in R) / len(R):.0f}%")
    print(f"  the first fair number -> game day:        |move| 0.08+ in {100 * sum(abs(r['week']) >= ON for r in R) / len(R):.0f}% of games")
    show("every side in the band", band)
    show("THE REASON FIRES (open -> game day 0.08+)", fired, band)
    wk = [r for r in fired if r["week"] >= ON]
    rp = [r for r in fired if r["week"] < KEEP]
    mid = [r for r in fired if KEEP <= r["week"] < ON]
    show("  ... the GAME WEEK carried it (fair -> game day 0.08+)", wk, band)
    show("  ... in between (fair -> game day 0.04-0.08)", mid, band)
    show("  ... ALL RE-PRICING (fair -> game day under 0.04)", rp, band)
    show("  ...... of those, the week moved AGAINST the side (under 0)", [r for r in rp if r["week"] < 0], band)
    show("NOT fired on the open, but the game week moved 0.08+ its way", [r for r in band if r["total"] < ON and r["week"] >= ON], band)
    show("the FIX's reason: fair -> game day 0.08+ (any open)", [r for r in band if r["week"] >= ON], band)
    for nm, f in (("favorites -150..-101", lambda r: r["am"] < 0), ("dogs +100..+350", lambda r: r["am"] > 0)):
        print(f" -- {nm}")
        show("  every side", [r for r in band if f(r)])
        show("  the reason fires", [r for r in fired if f(r)], [r for r in band if f(r)])
        show("  ... the game week carried it", [r for r in wk if f(r)], [r for r in band if f(r)])
        show("  ... all re-pricing", [r for r in rp if f(r)], [r for r in band if f(r)])
        show("  the fix's reason (fair -> game day 0.08+)", [r for r in band if f(r) and r["week"] >= ON], [r for r in band if f(r)])
    print(" -- season by season (the game-day price): the reason on a dog / the all-re-pricing dog / the all-re-pricing favorite")
    for sn in sorted({r["season"] for r in band}):
        def rc(xs):
            xs = [r for r in xs if r["season"] == sn]
            return f"{sum(r['won'] for r in xs)}-{len(xs) - sum(r['won'] for r in xs)} {100 * sum((r['d'] - 1) if r['won'] else -1 for r in xs) / max(1, len(xs)):+.0f}%"
        print(f"     {sn}: dog with the reason {rc([r for r in fired if r['am'] > 0])} | re-priced dog {rc([r for r in rp if r['am'] > 0])} | re-priced favorite {rc([r for r in rp if r['am'] < 0])} | every dog {rc([r for r in band if r['am'] > 0])}")
    print(f"  share of the reason's firings that are all re-pricing: {len(rp)} of {len(fired)} ({100 * len(rp) / max(1, len(fired)):.0f}%); carried by the game week: {len(wk)} ({100 * len(wk) / max(1, len(fired)):.0f}%)")
