"""12/28 PICK WINNERS - FOOTBALL on the replay board (today's code, the close, 2018-26): what each read is worth
against the closing price, what each kind of play the board makes does, and the cells inside them."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wlib import *  # noqa
say = tee(__file__.replace(".py", ".out"))

for lg, pre in (("nfl", "nfl"), ("ncaaf", "cfb")):
    rows = load(pre)
    say(f"\n################ {lg.upper()}: {len(rows)} graded moneyline sides, seasons {sorted({r['sea'] for r in rows})}")
    dogs = [r for r in rows if 100 <= r["odds"] <= 350]
    favs = [r for r in rows if -150 <= r["odds"] <= -101]
    say("== the base"); line("every dog +100..+350", dogs, say); line("every favorite -150..-101", favs, say)
    line("every favorite past -150", [r for r in rows if r["odds"] < -150], say)
    say("== what a point of each read is worth against the close (1 = the read's gap to the close is all true)")
    for nm, gap, pool in (("dog score (per point, dogs)", lambda r: (r.get("dog_score") or 0) / 100 if r.get("dog_score") is not None else None, dogs),
                          ("weighed read w_p - close (favorites -150..-101)", lambda r: r["w_p"] - pm(r) if r.get("w_p") is not None else None, favs),
                          ("blend p - close (favorites)", lambda r: r["p"] - pm(r), favs),
                          ("raw own read - close (favorites)", lambda r: r["raw_own"] - pm(r) if r.get("raw_own") is not None else None, favs),
                          ("raw own read - close (dogs)", lambda r: r["raw_own"] - pm(r) if r.get("raw_own") is not None else None, dogs),
                          ("blend p - close (dogs)", lambda r: r["p"] - pm(r), dogs),
                          ("weighed read - close (all sides)", lambda r: r["w_p"] - pm(r) if r.get("w_p") is not None else None, rows)):
        b, z, n = slope(pool, gap)
        bA, zA, _ = slope([r for r in pool if r["half"] == "A"], gap)
        bB, zB, _ = slope([r for r in pool if r["half"] == "B"], gap)
        bN, zN, nN = slope([r for r in pool if r["sea"] == 2026], gap)
        say(f"  {nm:52s} {b:+.2f} (z{z:+.1f}, n{n}) | A {bA:+.2f} z{zA:+.1f} | B {bB:+.2f} z{zB:+.1f} | this season {bN:+.2f} z{zN:+.1f} n{nN}")
    say("== the dose: dogs by dog score")
    for lo, hi in ((-99, -6), (-6, -3), (-3, 0), (0, 3), (3, 6), (6, 8), (8, 10), (10, 99)):
        line(f"dog score {lo}..{hi}", [r for r in dogs if r.get("dog_score") is not None and lo <= r["dog_score"] < hi], say)
    say("== the kinds the board makes (one-league board: more floor plays than the live board posts)")
    for k in ("lock", "dog", "solo", "play", "dogplay", "gap", "floor", "night"):
        line(f"kind {k}", [r for r in rows if r.get("kind") == k], say, pool=dogs if k in ("dog", "floor", "dogplay", "gap") else favs)
    say("== LOCK cells")
    L = [r for r in rows if r.get("kind") == "lock"]
    line("lock, own read under 3c over the price (thin)", [r for r in L if (r.get("edge_own") or 0) < 0.03], say)
    line("lock, own read 3c+ over the price", [r for r in L if (r.get("edge_own") or 0) >= 0.03], say)
    line("lock, raw own under 6 pts over the close", [r for r in L if r["raw_own"] - pm(r) < 0.06], say)
    line("lock, raw own 6-12 pts over the close", [r for r in L if 0.06 <= r["raw_own"] - pm(r) < 0.12], say)
    line("lock, raw own 12+ pts over the close", [r for r in L if r["raw_own"] - pm(r) >= 0.12], say)
    line("lock, home", [r for r in L if r["home"]], say); line("lock, road", [r for r in L if not r["home"]], say)
    say("== every LOCK-GRADE favorite -150..-101 (the pool the Lock is drawn from: leg_tier lock, good, not trap)")
    LG = [r for r in favs if r.get("leg_tier") == "lock" and r.get("good") and not r.get("trap")]
    line("lock-grade favorites", LG, say, pool=favs)
    line(" ... thin (own read < 3c over)", [r for r in LG if (r.get("edge_own") or 0) < 0.03], say, pool=favs)
    line(" ... not thin", [r for r in LG if (r.get("edge_own") or 0) >= 0.03], say, pool=favs)
    line(" ... home", [r for r in LG if r["home"]], say); line(" ... road", [r for r in LG if not r["home"]], say)
    line(" ... -119..-101", [r for r in LG if r["odds"] >= -119], say); line(" ... -150..-120", [r for r in LG if r["odds"] < -120], say)
    for lo, hi in ((-1, 0), (0, .02), (.02, .05), (.05, .1), (.1, 1)):
        line(f" ... weighed read {lo:+.2f}..{hi:+.2f} over the close", [r for r in LG if r.get("w_p") is not None and lo <= r["w_p"] - pm(r) < hi], say)
    say("== favorites -150..-101 by the reads (all, not just lock-grade)")
    for lo, hi in ((-1, -.04), (-.04, 0), (0, .03), (.03, .06), (.06, .1), (.1, 1)):
        line(f"raw own {lo:+.2f}..{hi:+.2f} over the close", [r for r in favs if lo <= r["raw_own"] - pm(r) < hi], say)
    for lo, hi in ((-1, -.02), (-.02, 0), (0, .02), (.02, .05), (.05, 1)):
        line(f"weighed read {lo:+.2f}..{hi:+.2f} over the close", [r for r in favs if r.get("w_p") is not None and lo <= r["w_p"] - pm(r) < hi], say)
    line("home favorites -150..-101", [r for r in favs if r["home"]], say); line("road favorites -150..-101", [r for r in favs if not r["home"]], say)
    say("== DOG cells")
    D = [r for r in rows if r.get("kind") == "dog"]
    line("Dog of the Day +100..+150", [r for r in D if r["odds"] <= 150], say); line("Dog of the Day +151..+350", [r for r in D if r["odds"] > 150], say)
    line("Dog of the Day home", [r for r in D if r["home"]], say); line("Dog of the Day road", [r for r in D if not r["home"]], say)
    G = [r for r in dogs if r.get("dog_gate")]
    line("every dog passing the Dog gate", G, say, pool=dogs)
    line(" ... and dog_own_ok", [r for r in G if r.get("dog_own_ok")], say, pool=dogs)
    line(" ... and the honest weighed check (wdb)", [r for r in G if r.get("wdb")], say, pool=dogs)
    line(" ... home", [r for r in G if r["home"]], say); line(" ... road", [r for r in G if not r["home"]], say)
    line(" ... +100..+150", [r for r in G if r["odds"] <= 150], say); line(" ... +151..+350", [r for r in G if r["odds"] > 150], say)
    say("== FLOOR cells")
    F = [r for r in rows if r.get("kind") == "floor"]
    line("floor home", [r for r in F if r["home"]], say); line("floor road", [r for r in F if not r["home"]], say)
    line("floor, fallback flag", [r for r in F if (r.get("x") or {}).get("floor_fallback")], say)
    line("floor, not fallback", [r for r in F if not (r.get("x") or {}).get("floor_fallback")], say)
    for lo, hi in ((-99, 0), (0, 3), (3, 6), (6, 99)):
        line(f"floor dog score {lo}..{hi}", [r for r in F if lo <= (r.get("dog_score") or 0) < hi], say)
    line("floor +100..+150", [r for r in F if r["odds"] <= 150], say); line("floor +151..+199", [r for r in F if 150 < r["odds"] <= 199], say)
    line("floor +200..+350", [r for r in F if r["odds"] >= 200], say)
    say("== all dogs: home / road, by price, by the honest check")
    line("home dogs", [r for r in dogs if r["home"]], say); line("road dogs", [r for r in dogs if not r["home"]], say)
    line("dogs with wdb (studies over the real price)", [r for r in dogs if r.get("wdb")], say, pool=dogs)
    line("dogs wdb, road", [r for r in dogs if r.get("wdb") and not r["home"]], say, pool=dogs)
    line("dogs wdb, home", [r for r in dogs if r.get("wdb") and r["home"]], say, pool=dogs)
    line("dogs dog_spots >= 3", [r for r in dogs if (r.get("dog_spots") or 0) >= 3], say, pool=dogs)
    line("dogs dog_spots <= -3", [r for r in dogs if (r.get("dog_spots") or 0) <= -3], say, pool=dogs)
    for lo, hi in ((-99, -3), (-3, 0), (0, 0.01), (0.01, 3), (3, 6), (6, 99)):
        line(f"dog_spots {lo}..{hi}", [r for r in dogs if r.get("dog_spots") is not None and lo <= r["dog_spots"] < hi], say)
