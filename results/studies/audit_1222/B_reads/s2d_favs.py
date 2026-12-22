"""S2d - THE FAVORITE'S WEIGHED READ (w_p): what the study points do to a favorite -150..-101, and the hockey Lock.
lift = w_p minus the own read (non-hockey: the dog-across study points, FAV_CAP ±4, plus each favorite weight);
hockey: w_p minus the no-vig close (hockey's own read IS the line + rest)."""
import alib as A

R = A.load()
cells = 0
for lg in ("nhl", "nba", "nfl", "ncaaf", "ncaab"):
    F = [r for r in R if r["league"] == lg and -150 <= r["odds"] <= -101 and r.get("p_market")]
    W = [r for r in F if r.get("w_p") is not None]
    print(f"\n== {lg}: {len(F)} favorites -150..-101, {len(W)} carry a weighed read")
    A.line("every favorite in the band", F)
    A.line("no weighed read (nothing fired)", [r for r in F if r.get("w_p") is None])
    ref = (lambda r: r["p_market"]) if lg == "nhl" else (lambda r: r["own"] if r.get("own") is not None else r["p_market"])
    for lo, hi in ((-99, -4), (-4, -3), (-3, -2), (-2, -1), (-1, -0.01), (-0.01, 0.01), (0.01, 1), (1, 2), (2, 3), (3, 4), (4, 99)):
        sub = [r for r in W if lo <= 100 * (r["w_p"] - ref(r)) < hi]
        if len(sub) >= 20:
            cells += 1
            A.line(f"lift {lo:+.0f}..{hi:+.0f} pts", sub)
    cap = [r for r in W if abs(abs(100 * (r["w_p"] - ref(r))) - 4) < 0.06]
    print(f"   at the ±4 cap (FAV_CAP): {len(cap)} of {len(W)}")
    A.line("capped UP (+4)", [r for r in cap if r["w_p"] > ref(r)])
    A.line("capped DOWN (-4)", [r for r in cap if r["w_p"] < ref(r)])
    A.line("weighed read OVER the price (w_p x dec > 1)", [r for r in W if r["w_p"] * r["dec"] > 1])
    A.line("weighed read UNDER the price", [r for r in W if r["w_p"] * r["dec"] <= 1])
print("\n== THE HOCKEY LOCK (the board's kind 'lock', hockey) - 150 of the replay's 242 Locks")
K = [r for r in R if r.get("kind") == "lock" and r["league"] == "nhl"]
A.line("hockey Locks", K)
for lo, hi in ((-99, 0), (0, 1), (1, 2), (2, 3), (3, 99)):
    cells += 1
    A.line(f"  weighed read {lo}..{hi} pts over the PRICE", [r for r in K if r.get("w_p") is not None and lo <= 100 * (r["w_p"] - 1 / r["dec"]) < hi])
for lo, hi in ((-150, -131), (-130, -120), (-119, -101)):
    cells += 1
    A.line(f"  at {lo}..{hi}", [r for r in K if lo <= r["odds"] <= hi])
A.line("  home", [r for r in K if r["home"]])
A.line("  road", [r for r in K if not r["home"]])
for u in sorted({r.get("units") for r in K if r.get("units")}):
    A.line(f"  sized {u}u", [r for r in K if r.get("units") == u])
print("  the same favorites as VALUE plays (kind 'play', hockey) for scale:")
A.line("  hockey favorite value plays", [r for r in R if r.get("kind") == "play" and r["league"] == "nhl"])
print("  every hockey favorite -150..-101 by the blend, with the weighed read over the price by 1+ / not:")
F = [r for r in R if r["league"] == "nhl" and -150 <= r["odds"] <= -101 and r.get("w_p") is not None]
for lo, hi in ((0.50, 0.56), (0.56, 0.58), (0.58, 0.99)):
    A.line(f"  blend {lo:.2f}..{hi:.2f}, weighed 1+ over the price", [r for r in F if lo <= r["p"] < hi and r["w_p"] - 1 / r["dec"] >= 0.01])
    A.line(f"  blend {lo:.2f}..{hi:.2f}, weighed under that", [r for r in F if lo <= r["p"] < hi and r["w_p"] - 1 / r["dec"] < 0.01])
    cells += 2
print(f"\ncells read: {cells}")
