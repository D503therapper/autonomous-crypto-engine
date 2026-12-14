"""12/14 - THE WEEKLY SIZING + EDGES REVIEW - S9: THE BRIEF'S FLAGGED CELLS ON THE REPLAY BOARD (tlib - the 11/30 rows).
 (a) THE READ CELLS (the 12/12 note: live, weighed read under the price / own read over 18-31 on 49; neither read over
     37-22): every moneyline board play by which of its two reads clears the price it posts at - r["p"] the weighed
     read, r["raw_own"] the own read - and the ⭐ inside each cell, the ⭐'s 2u raise inside each cell.
 (b) FOOTBALL'S "sharp money moving this way" on the board's own plays: with it, with it as the ONLY named reason.
 (c) THE NFL LOCK at ½u, season by season, and the board without it.
Usage: python results/studies/weekly_1214/s9_reads.py > results/studies/weekly_1214/s9_reads.out"""
import tlib as T

P, NL, line, placebo, half = T.P, T.NL, T.line, T.placebo, T.half
ML = [r for r in P if r["market"] == "ml" and r.get("p") is not None and r.get("raw_own") is not None]


def cell(r):
    need = 1 / r["dec"]
    w, o = r["p"] > need, r["raw_own"] > need
    return "both over" if w and o else "weighed UNDER / own OVER" if o else "weighed over / own under" if w else "neither over"


print(f"==== (a) THE READ CELLS - {len(ML)} moneyline board plays with both reads on the row (of {len(P)})")
CELLS = ("both over", "weighed UNDER / own OVER", "weighed over / own under", "neither over")
for c in CELLS:
    rs = [r for r in ML if cell(r) == c]
    line(c, rs)
    pl = placebo(rs, ML)
    print(f"       a random same-size draw of the board's moneyline plays as good: {pl} of 2,000 (as bad: {2000 - pl if pl is not None else '-'})")
print(" -- the weak cell (weighed under / own over) by kind, by size, by sport")
WK = [r for r in ML if cell(r) == "weighed UNDER / own OVER"]
for nm, f in (("kind", lambda r: r["k"]), ("size today", lambda r: T.tier(r["u"])), ("sport", lambda r: r["league"]), ("price", lambda r: T.band(r["odds"]))):
    for v in sorted({f(r) for r in WK}):
        rs = [r for r in WK if f(r) == v]
        if len([r for r in rs if half(r["date"]) != "live"]) >= 8:
            line(f"  {nm}: {v}", rs)
print(" -- the same kind OUTSIDE the weak cell (is it the cell or the kind?)")
for v in sorted({r["k"] for r in WK}):
    a = [r for r in WK if r["k"] == v]
    b = [r for r in ML if r["k"] == v and cell(r) != "weighed UNDER / own OVER"]
    if len([r for r in a if half(r["date"]) != "live"]) >= 15 and len(b) >= 15:
        line(f"  {v} - IN the cell", a)
        line(f"  {v} - outside it", b)
        pl = placebo(a, a + b)
        print(f"       a random same-size draw of this kind as BAD as the cell's: {2000 - pl if pl is not None else '-'} of 2,000")
print(" -- THE ⭐ by cell (the label today's rule makes), and the 2u raise inside each")
ST = [r for r in T.STAR.values() if r["market"] == "ml" and r.get("p") is not None and r.get("raw_own") is not None]
for c in CELLS:
    rs = [r for r in ST if cell(r) == c]
    line(f"the ⭐ - {c}", rs)
    line(f"   on its units", rs, units=lambda r: r["u"])
    rz = [r for r in rs if r["u"] > r["u0"] + 1e-9]
    if rz:
        line(f"   the RAISED ⭐s there (the added units)", rz, units=lambda r: r["u"] - r["u0"])
pl = placebo([r for r in ST if cell(r) == "weighed UNDER / own OVER"], ST)
print(f"   a random same-size draw of the ⭐s as BAD as the weak cell's ⭐s: {2000 - pl if pl is not None else '-'} of 2,000")
base = T.board(lambda r: r["u"])
print(T.brow("the board today", base))
print(T.brow("... the weak cell's plays at ½u (never bigger)", T.board(lambda r: min(r["u"], 0.5) if r in WK or (r["market"] == "ml" and r.get("p") is not None and r.get("raw_own") is not None and cell(r) == "weighed UNDER / own OVER") else r["u"]), base))
print(T.brow("... the ⭐'s 2u raise never in the weak cell", T.board(lambda r: r["u0"] if (r["star"] and r["market"] == "ml" and r.get("p") is not None and r.get("raw_own") is not None and cell(r) == "weighed UNDER / own OVER") else r["u"]), base))
print(T.brow("... the weak cell not bet at all", T.board(lambda r: 0.0 if (r["market"] == "ml" and r.get("p") is not None and r.get("raw_own") is not None and cell(r) == "weighed UNDER / own OVER") else r["u"]), base))

SM = "sharp money moving this way"
print("\n==== (b) 'sharp money moving this way' ON THE BOARD'S OWN PLAYS (the rig reads the stored open, as live does)")
for lg in ("nfl", "ncaaf", "nhl", "nba", "ncaab"):
    rs = [r for r in P if r["league"] == lg and r["market"] == "ml"]
    w = [r for r in rs if SM in (r.get("reasons") or [])]
    only = [r for r in w if len([x for x in r["reasons"] if x != SM]) == 0]
    line(f"{lg}: every board play", rs)
    line(f"{lg}: carrying the reason", w)
    line(f"{lg}: the reason is its ONLY named reason", only)
    line(f"{lg}: no such reason", [r for r in rs if SM not in (r.get("reasons") or [])])
    for kd in sorted({r["kind"] for r in only}):
        line(f"   only-reason, kind {kd}", [r for r in only if r["kind"] == kd])
FB = [r for r in P if r["league"] in ("nfl", "ncaaf") and r["market"] == "ml"]
onlyfb = [r for r in FB if SM in (r.get("reasons") or []) and len(r["reasons"]) == 1]
pl = placebo(onlyfb, FB)
print(f"   football, the only-reason plays against a random same-size draw of the football plays: as good {pl} of 2,000")
print(T.brow("the board today", base))
print(T.brow("... no football play whose ONLY reason is the move", T.board(lambda r: 0.0 if r in onlyfb else r["u"]), base))

print("\n==== (c) THE NFL LOCK (½u today)")
NFLL = [r for r in P if r["league"] == "nfl" and r["kind"] == "lock"]
line("the NFL Lock, every one", NFLL)
by = {}
for r in NFLL:
    by.setdefault(T.season(r["date"]), []).append(r)
for s_, rs in sorted(by.items()):
    w = sum(r["result"] == "won" for r in rs)
    print(f"     season {s_}: {w}-{len(rs) - w}  flat {sum(T.flat(r) for r in rs):+.2f}u  thin {sum(1 for r in rs if r.get('thin'))} of {len(rs)}")
line("  thin", [r for r in NFLL if r.get("thin")])
line("  not thin", [r for r in NFLL if not r.get("thin")])
pl = placebo(NFLL, [r for r in P if r["odds"] < 100 and r["market"] == "ml"])
print(f"   a random same-size draw of the board's favorite plays as BAD as the NFL Lock: {2000 - pl if pl is not None else '-'} of 2,000")
print(T.brow("the board today", base))
print(T.brow("... no NFL Lock", T.board(lambda r: 0.0 if r in NFLL else r["u"]), base))
print(T.brow("... the NFL Lock at 1u", T.board(lambda r: 1.0 if r in NFLL else r["u"]), base))
