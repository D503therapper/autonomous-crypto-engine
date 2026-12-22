"""PART A / 7 - THE MONEY IN PILES THAT DON'T OVERLAP (every graded play since 10/25, then December): each play sits in
the FIRST pile it fits, so the piles add up to the whole record.   python a7_buckets.py > a7_buckets.out"""
import arec as lib

rows = [r for r in lib.load() if r["date"] >= lib.FROM]
PILES = [
    ("1. the raw own read 6c+ over the price (board moneylines)", lambda r: r["src"] == "board" and r["market"] == "ml" and r["edge_own"] is not None and r["edge_own"] >= 0.06),
    ("2. early spots since paused (hammered, blowout) + the exam scan", lambda r: r["kind"] in ("early: hammered", "early: blowout", "early: exam scan")),
    ("3. hockey (everything left)", lambda r: r["lg"] == "nhl"),
    ("4. the NBA (everything left)", lambda r: r["lg"] == "nba"),
    ("5. football (everything left)", lambda r: r["lg"] in ("nfl", "ncaaf")),
    ("6. college hoops spread stack", lambda r: r["kind"] == "college hoops spread stack"),
    ("7. the altitude over", lambda r: r["kind"] == "early: alt_over"),
    ("8. college hoops moneylines (the slot, the max play, the floor)", lambda r: r["lg"] == "ncaab"),
    ("9. anything else", lambda r: True),
]
for title, rs in (("LIVE SINCE 10/25", rows), ("DECEMBER", [r for r in rows if r["date"] >= lib.DEC]), ("10/25 -> 11/30", [r for r in rows if r["date"] < lib.DEC])):
    print(f"\n==== {title}")
    left = list(rs)
    tot = 0.0
    for name, f in PILES:
        mine = [r for r in left if f(r)]
        left = [r for r in left if not f(r)]
        x = lib.fmt(name, mine, 64)
        if x:
            print(x)
            tot += sum(r["pnl"] for r in mine)
    print(f"  the piles add to {tot:+.1f}u")
    print(lib.fmt("ALL", rs, 64))
    nh = [r for r in rs if r["lg"] != "nhl"]
    print(lib.fmt("everything that is NOT hockey", nh, 64))
    print(lib.fmt("hockey", [r for r in rs if r["lg"] == "nhl"], 64))
    b = [r for r in rs if r["u"] >= 1.75]
    print(lib.fmt("the plays at 2u or more", b, 64))
    print(lib.fmt("the plays under 2u", [r for r in rs if r["u"] < 1.75], 64))
