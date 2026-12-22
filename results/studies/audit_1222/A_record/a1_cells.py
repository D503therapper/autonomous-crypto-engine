"""PART A / 1 + 3 - WHERE THE MONEY WENT: every graded board unit play and early play since 10/25, and December apart,
cut by kind / sport / size / price / favorite-dog / floor / when it posted / weekday. Per cell: W-L, units, ROI, what the
no-vig price at the post expected (z), the close (beat / worse, points of win chance, cents, what the bet was worth at
the no-vig close). Then the multiple-testing count.   python a1_cells.py > a1_cells.out"""
import math
from collections import defaultdict
import arec as lib

rows = lib.load()
CELLS = []          # (window, dimension, name, stat) for the correction at the end


def table(win, title, rs, key, order=None, minn=1, pad=44):
    by = defaultdict(list)
    for r in rs:
        k = key(r)
        for kk in (k if isinstance(k, (list, tuple)) else [k]):
            if kk is not None:
                by[kk].append(r)
    print(f" -- {title}")
    ks = order or sorted(by, key=lambda k: -len(by[k]))
    for k in ks:
        if k in by and len(by[k]) >= minn:
            print(lib.fmt(str(k), by[k], pad))
            CELLS.append((win, title, str(k), lib.stat(by[k])))


def when(r):
    if r["src"] == "early":
        return "early box"
    if r["post_day"] != r["date"]:
        return "posted a day before"
    h = r["post_hr"]
    return "the 8 AM board (to 8:30)" if h < 8.6 else "8:30-noon PT add" if h < 12 else "afternoon / night add"


def lead(r):
    h = r["lead_h"]
    if h is None:
        return None
    return "under 1h to the start" if h < 1 else "1-3h" if h < 3 else "3-6h" if h < 6 else "6-12h" if h < 12 else "12-48h" if h < 48 else "2 days+"


def site(r):
    if r["market"] == "total":
        return "a total"
    return "neutral floor" if r["neutral"] else "home" if r["home"] else "road"


def favdog(r):
    if r["market"] == "total":
        return "total"
    if r["market"] == "spread":
        return "spread, laying points" if (r["line"] or 0) < 0 else "spread, getting points"
    return "moneyline favorite" if r["odds"] < 0 else "moneyline dog"


def month(r):
    return r["date"][:7]


def week(r):
    import datetime
    d = datetime.date.fromisoformat(r["date"])
    m = d - datetime.timedelta(days=d.weekday())
    return "wk of " + m.isoformat()


def run(win, rs):
    print(f"\n{'=' * 130}\n==== {win}: {len(rs)} graded (board + early)\n{'=' * 130}")
    print(lib.fmt("ALL", rs))
    print(lib.fmt("the board", [r for r in rs if r["src"] == "board"]))
    print(lib.fmt("the early box", [r for r in rs if r["src"] == "early"]))
    CELLS.append((win, "all", "ALL", lib.stat(rs)))
    table(win, "by kind (the path that put it up)", rs, lambda r: r["kind"])
    table(win, "the ⭐", rs, lambda r: ("⭐ at 2u (best_2u)" if r["best_2u"] else "⭐ other") if r["best"] else ("not the ⭐" if r["src"] == "board" else None))
    table(win, "by sport", rs, lambda r: r["lg"])
    table(win, "by size", rs, lambda r: lib.tier(r["u"]), ["½u", "1u", "1.5u", "2u", "2.5-3u", "4u+"])
    table(win, "by price", rs, lambda r: lib.band(r["odds"], r["market"]),
          ["fav -150..-121", "fav -120..-101", "+100..+120", "+121..+150", "+151..+199", "+200..+350", "spread / total"])
    table(win, "favorite / dog", rs, favdog)
    table(win, "home / road / neutral", rs, site)
    table(win, "home / road x favorite / dog (moneylines)", [r for r in rs if r["market"] == "ml"], lambda r: site(r) + " " + ("fav" if r["odds"] < 0 else "dog"))
    table(win, "when it went up (Pacific)", rs, when)
    table(win, "time from the post to the start", rs, lead, ["under 1h to the start", "1-3h", "3-6h", "6-12h", "12-48h", "2 days+"])
    table(win, "weekday (the Pacific game day)", rs, lambda r: r["dow"], ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    table(win, "by month", rs, month, sorted({month(r) for r in rs}))
    table(win, "by week", rs, week, sorted({week(r) for r in rs}))
    table(win, "sport x favorite / dog", rs, lambda r: f"{r['lg']} {favdog(r)}", minn=3)
    table(win, "sport x size", rs, lambda r: f"{r['lg']} {lib.tier(r['u'])}", minn=3)
    table(win, "kind x size", rs, lambda r: f"{lib.tier(r['u'])} {r['kind']}", minn=3, pad=52)
    table(win, "the read: own-read edge on a board moneyline (cents on the dollar over the price)", [r for r in rs if r["src"] == "board" and r["market"] == "ml" and r["edge_own"] is not None],
          lambda r: "own read under the price" if r["edge_own"] < 0 else "0-3c (thin)" if r["edge_own"] < 0.03 else "3-6c" if r["edge_own"] < 0.06 else "6c+",
          ["own read under the price", "0-3c (thin)", "3-6c", "6c+"])
    table(win, "the close on this bet (the bets split by what the close did)", [r for r in rs if r["clv_pts"] is not None],
          lambda r: "beat the close by 2+ pts" if r["clv_pts"] >= 2 else "beat it by under 2" if r["clv_pts"] > 0.05 else "same" if r["clv_pts"] >= -0.05 else "worse by under 2" if r["clv_pts"] > -2 else "worse by 2+ pts",
          ["beat the close by 2+ pts", "beat it by under 2", "same", "worse by under 2", "worse by 2+ pts"])


live = [r for r in rows if r["date"] >= lib.FROM]
run("LIVE SINCE 10/25", live)
run("DECEMBER (12/1 on)", [r for r in rows if r["date"] >= lib.DEC])
run("10/25 -> 11/30 (before December)", [r for r in live if r["date"] < lib.DEC])
run("EVERYTHING ON FILE (9/27 on)", rows)

# ---- the correction
print(f"\n{'=' * 130}\n==== HOW MANY CELLS WERE READ, AND WHICH SURVIVE\n{'=' * 130}")


def pval(z):
    return 0.5 * math.erfc(abs(z) / math.sqrt(2)) * 2


for win in ("LIVE SINCE 10/25", "DECEMBER (12/1 on)"):
    cs = [(d, n, s) for (w, d, n, s) in CELLS if w == win and s["n"] >= 10]
    m = len(cs)
    print(f"\n{win}: {m} cells of 10+ bets read (of {sum(1 for c in CELLS if c[0] == win)} printed).")
    print(f"  Bonferroni at 5% two-sided needs |z| >= {abs(_z) if (_z := 0) else ''}", end="")
    # z threshold for Bonferroni
    lo, hi = 0.0, 8.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if pval(mid) > 0.05 / m:
            lo = mid
        else:
            hi = mid
    print(f"{hi:.2f}")
    print("  -- wins against the price, |z| >= 1.64:")
    for d, n, s in sorted(cs, key=lambda c: c[2]["z"]):
        if abs(s["z"]) >= 1.64:
            print(f"     z {s['z']:+.2f} (p {pval(s['z']):.3f}; x{m} = {min(1, pval(s['z']) * m):.2f}) {s['w']}-{s['l']} {s['net']:+.1f}u  [{d}] {n}{'   <-- SURVIVES' if abs(s['z']) >= hi else ''}")
    print("  -- the close, |t| >= 2 on 10+ closes:")
    for d, n, s in sorted(cs, key=lambda c: (c[2]["ct"] or 0)):
        if s["ct"] is not None and s["cn"] >= 10 and abs(s["ct"]) >= 2:
            print(f"     t {s['ct']:+.2f} avg {s['cavg']:+.2f} pts on {s['cn']}  {s['w']}-{s['l']} {s['net']:+.1f}u  [{d}] {n}{'   <-- SURVIVES' if abs(s['ct']) >= hi else ''}")
