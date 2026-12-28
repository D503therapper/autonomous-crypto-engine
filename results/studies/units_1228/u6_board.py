"""U6 - THE BOARD, TODAY AGAINST 12/29: every unit play the rigs make, sized as the live board sizes it on 12/28 and
as it does from the 12/29 games (every 💎 3u - the hockey b2b spot and the college hoops max play, never on a play a
12/22 cap holds). The tiers after, units a season, the worst stretch. The ⭐'s raise is not in the rigs
(a 💎 takes the ⭐ and is 3u either way). The college hoops 💎 is taken one a night, the bigger weighed edge first."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ulib import *  # noqa
say = tee(__file__.replace(".py", ".out"))
D = {lg: rows(lg) for lg in ("nhl", "nba", "ncaab", "nfl", "ncaaf")}
ALLR = []
for lg, R in D.items():
    g = {id(r) for r in cbb_gems(R)} if lg == "ncaab" else None
    for r in R:
        r["now_u"], r["lab"] = now_u(r)
        r["aft_u"], r["alab"] = after_u(r)
        if lg == "ncaab" and "💎" in (r["lab"] or ""):            # the max play as it posts: one a night
            if id(r) not in g and min(r.get("games_in") or 99, r.get("opp_games_in") or 99) >= 10:
                pass
    if lg == "ncaab":
        for r in R:
            if cbb_max(r) and not r["now_u"] and id(r) in g:     # a passing side the rig's board had no kind for
                r["now_u"], r["lab"], r["aft_u"], r["alab"] = 2.0, "cbb 💎 max play", 3.0, "cbb 💎 max play"
    ALLR += R
say("== THE 💎 MAX PLAYS AT 3u")
H = [r for r in D["nhl"] if r["alab"] == "nhl 💎 max play"]
C = [r for r in D["ncaab"] if r["alab"] == "cbb 💎 max play"]
S = [r for r in D["nhl"] if gem_stack(r)]
for nm, rs, pool in (("hockey 💎 (rested dog, b2b favorite, score 8+)", H, [r for r in D["nhl"] if gem_ok(r)]),
                     ("NOT a 💎 - the stack 10+ (in sample)", S, [r for r in D["nhl"] if gem_ok(r)]),
                     ("college hoops 💎 (2024-27 on today's code)", C, [r for r in D["ncaab"] if -150 <= r["odds"] <= -101]), ("every 💎", H + C, None)):
    line(nm, rs, say, pool=pool)
    mline("      at today's sizes", rs, lambda r: r["now_u"], say); mline("      at 3u", rs, lambda r: 3.0, say)
import math
def streak(rs):
    best = cur = 0
    for r in sorted(rs, key=lambda r: (r["date"], r["gid"])):
        cur = cur + 1 if not r["y"] else 0; best = max(best, cur)
    return best
say(f"  the longest losing run: hockey 💎 {streak(H)} in a row (-{3 * streak(H)}u), college hoops 💎 {streak(C)} (-{3 * streak(C)}u)")
ns = defaultdict(int)
for r in H: ns[r["sea"]] += 1
say("  hockey 💎 a season: " + " ".join(f"{s}:{n}" for s, n in sorted(ns.items())) + f" | days with two: {sum(1 for d in {r['date'] for r in H} if sum(1 for r in H if r['date'] == d) > 1)}")
for lg, nm in (("nhl", "HOCKEY"), ("ncaab", "COLLEGE HOOPS (moneylines)"), ("ncaaf", "COLLEGE FOOTBALL"), ("nba", "THE NBA"), ("nfl", "THE NFL")):
    R = D[lg]; say(f"\n== {nm}")
    a = mline("the board TODAY", [r for r in R if r["now_u"]], lambda r: r["now_u"], say)
    b = mline("the board FROM 12/29", [r for r in R if r["aft_u"]], lambda r: r["aft_u"], say)
    ss = sorted(set(a["seas"]) | set(b["seas"]))
    full = [s for s in ss if s not in (2019, 2026)] if lg in ("nhl", "nba") else [s for s in ss if s != 2026]
    say(f"      a full season: {sum(a['seas'].get(s, 0) for s in full) / len(full):+.1f}u -> {sum(b['seas'].get(s, 0) for s in full) / len(full):+.1f}u | worst stretch {a['worst']:+.1f}u -> {b['worst']:+.1f}u (x{b['worst'] / a['worst'] if a['worst'] else 0:.2f})"
        + " | by season " + " ".join(f"{str(s)[2:]}:{a['seas'].get(s, 0):+.0f}>{b['seas'].get(s, 0):+.0f}" for s in ss))
    ch = [r for r in R if r["now_u"] != r["aft_u"]]
    if ch:
        line("the plays whose size moved", ch, say)
        mline("   the units the change adds / takes", ch, lambda r: r["aft_u"] - r["now_u"], say)
say("\n== THE TIERS AFTER (every league's rig; held out = the B half)")
for u in (0.5, 1.0, 2.0, 3.0):
    T = [r for r in ALLR if r["aft_u"] == u]
    line(f"tier {u:g}u", T, say)
    labs = defaultdict(list)
    for r in T: labs[r["alab"]].append(r)
    for lab, rs in sorted(labs.items(), key=lambda kv: -len(kv[1])):
        a = st(rs); B = st([r for r in rs if r["half"] == "B"])
        say(f"        {lab:38s} {a['w']:4d}-{a['n'] - a['w']:<4d} {a['roi']:+6.1f}% | held out " + (f"{B['w']}-{B['n'] - B['w']} {B['roi']:+.1f}%" if B else "-"))
mline("EVERY RIG, today", [r for r in ALLR if r["now_u"]], lambda r: r["now_u"], say)
mline("EVERY RIG, from 12/29", [r for r in ALLR if r["aft_u"]], lambda r: r["aft_u"], say)
