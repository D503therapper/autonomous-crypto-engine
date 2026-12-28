"""12/28 PICK WINNERS - FOOTBALL DOGS: THE STUDY PART IS THE READ, THE OWN-READ TERM IS NOISE. The dog score = the own
read over the no-vig close (dog_score_base, with its cliff at OWN_CAP) + the studies. f1 says football's own read knows
nothing against the close (slope -0.10 NFL / +0.04 college on dogs). Here: dogs by the STUDY part alone (score - base),
the gate the board uses today against a gate on the study part, the cliff, and what each makes of the Dog of the Day."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wlib import *  # noqa
say = tee(__file__.replace(".py", ".out"))
for lg, pre, gate in (("nfl", "nfl", 8.0), ("ncaaf", "cfb", 4.0)):
    rows = load(pre)
    dogs = [r for r in rows if 100 <= r["odds"] <= 350 and r.get("dog_score") is not None and r.get("dog_base") is not None]
    for r in dogs:
        r["study"] = round(r["dog_score"] - r["dog_base"], 2)
    say(f"\n################ {lg.upper()}: {len(dogs)} dogs +100..+350")
    b, z, n = slope(dogs, lambda r: r["study"] / 100); bA, zA, _ = slope([r for r in dogs if r["half"] == "A"], lambda r: r["study"] / 100)
    bB, zB, _ = slope([r for r in dogs if r["half"] == "B"], lambda r: r["study"] / 100)
    say(f"  a point of the STUDY part is worth {b:+.2f} (z{z:+.1f}) | A {bA:+.2f} z{zA:+.1f} | B {bB:+.2f} z{zB:+.1f}")
    b, z, n = slope(dogs, lambda r: r["dog_base"] / 100); bA, zA, _ = slope([r for r in dogs if r["half"] == "A"], lambda r: r["dog_base"] / 100)
    bB, zB, _ = slope([r for r in dogs if r["half"] == "B"], lambda r: r["dog_base"] / 100)
    say(f"  a point of the OWN-READ term is worth {b:+.2f} (z{z:+.1f}) | A {bA:+.2f} z{zA:+.1f} | B {bB:+.2f} z{zB:+.1f}")
    say("== the dose on the study part")
    for lo, hi in ((-99, -3), (-3, 0), (0, 0.01), (0.01, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 99)):
        line(f"study part {lo}..{hi}", [r for r in dogs if lo <= r["study"] < hi], say)
    say("== cut-offs on the study part (every dog at or over it)")
    for k in (2, 3, 4, 5, 6):
        line(f"study part {k}+", [r for r in dogs if r["study"] >= k], say, pool=dogs)
        line(f"   ... road", [r for r in dogs if r["study"] >= k and not r["home"]], say, pool=dogs)
        line(f"   ... home", [r for r in dogs if r["study"] >= k and r["home"]], say, pool=dogs)
        line(f"   ... +100..+150", [r for r in dogs if r["study"] >= k and r["odds"] <= 150], say, pool=dogs)
        line(f"   ... +151..+350", [r for r in dogs if r["study"] >= k and r["odds"] > 150], say, pool=dogs)
        line(f"   ... this season", [r for r in dogs if r["study"] >= k and r["sea"] == 2026], say)
    say("== the own-read term inside the study part 3+ dogs (does it add anything?)")
    S = [r for r in dogs if r["study"] >= 3]
    for lo, hi in ((-99, -2), (-2, 0.001), (0.001, 3), (3, 99)):
        line(f"study 3+, own-read term {lo}..{hi}", [r for r in S if lo <= r["dog_base"] < hi], say)
    say(f"== today's gate (score {gate}+ with the own-read term) against the study part alone")
    G = [r for r in dogs if r.get("dog_gate")]
    line("today's gate passes", G, say, pool=dogs)
    line("   ... study part under 3 (carried by the own read)", [r for r in G if r["study"] < 3], say)
    line("   ... study part 3..4", [r for r in G if 3 <= r["study"] < 4], say)
    line("   ... study part 4+", [r for r in G if r["study"] >= 4], say)
    line("study part 4+ that today's gate turns away", [r for r in dogs if r["study"] >= 4 and not r.get("dog_gate")], say, pool=dogs)
    line("   ... not fighting, not a trap", [r for r in dogs if r["study"] >= 4 and not r.get("dog_gate") and not r.get("fighting") and not r.get("trap")], say, pool=dogs)
    say("== THE DAY'S BEST: one dog a board day by the study part (ties: the shorter price), at k+")
    from collections import defaultdict
    byd = defaultdict(list)
    for r in dogs:
        if not r.get("trap"):
            byd[r["date"]].append(r)
    for k in (3, 4, 5, 6):
        best = []
        for d, v in byd.items():
            v = [r for r in v if r["study"] >= k]
            if v:
                best.append(max(v, key=lambda r: (r["study"], -r["odds"])))
        line(f"the day's best dog, study part {k}+", best, say, pool=dogs)
        line(f"   ... +100..+150", [r for r in best if r["odds"] <= 150], say); line(f"   ... +151..+350", [r for r in best if r["odds"] > 150], say)
        second = []
        for d, v in byd.items():
            v = sorted([r for r in v if r["study"] >= k], key=lambda r: (r["study"], -r["odds"]), reverse=True)
            second += v[1:]
        line(f"   the rest of the {k}+ dogs that day (not the best)", second, say)
    say("== which study facts carry it (dogs with the fact in their score, by its sign)")
    cnt = defaultdict(list)
    for r in dogs:
        for k, v in (r.get("parts") or {}).items():
            if not k.startswith("_") and k not in ("edge_own", "edge", "p_market", "dec"):
                cnt[(k, "+" if v > 0 else "-")].append(r)
    for (k, sg), v in sorted(cnt.items(), key=lambda kv: -len(kv[1])):
        if len(v) >= 40:
            line(f"{k} ({sg})", v, say, w=40, pool=dogs)
