"""12/28 PICK WINNERS - NBA DOGS on the rebuild's nine-season rows (today's code, the close; ESPN's open from 2023):
the kinds the board makes (the gated Dog, the NBA floor), the study part against the own-read term, the floor's bar,
the price band, home / road, the early price, and the 8 AM leads (second night, top man sat, the paint)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wlib import *  # noqa
from collections import defaultdict
say = tee(__file__.replace(".py", ".out"))
rows = load("nba", hlib.ROWS)
dogs = [r for r in rows if 100 <= r["odds"] <= 350 and r.get("dog_score") is not None and r.get("dog_base") is not None]
for r in dogs:
    r["study"] = round(r["dog_score"] - r["dog_base"], 2)
    r["x"] = r.get("x") or {}
say(f"{len(rows)} NBA moneyline sides, {len(dogs)} dogs +100..+350, seasons {sorted({r['sea'] for r in rows})}; halves: A 2018-22, B 2023-26")
for nm, gap in (("the dog score", lambda r: r["dog_score"] / 100), ("the STUDY part", lambda r: r["study"] / 100), ("the OWN-READ term", lambda r: r["dog_base"] / 100)):
    b, z, n = slope(dogs, gap); bA, zA, _ = slope([r for r in dogs if r["half"] == "A"], gap); bB, zB, _ = slope([r for r in dogs if r["half"] == "B"], gap)
    bN, zN, nN = slope([r for r in dogs if r["sea"] == 2026], gap)
    say(f"  a point of {nm:18s} is worth {b:+.2f} (z{z:+.1f}) | A {bA:+.2f} z{zA:+.1f} | B {bB:+.2f} z{zB:+.1f} | this season {bN:+.2f} z{zN:+.1f} n{nN}")
say("== the kinds")
for k in ("dog", "nbafloor", "floor"):
    K = [r for r in rows if r.get("kind") == k]
    line(f"kind {k}", K, say, pool=dogs)
    line(f"   +100..+150", [r for r in K if r["odds"] <= 150], say); line(f"   +151..+199", [r for r in K if 150 < r["odds"] <= 199], say)
    line(f"   +200..+350", [r for r in K if r["odds"] >= 200], say)
    line(f"   home", [r for r in K if r["home"]], say); line(f"   road", [r for r in K if not r["home"]], say)
    for lo, hi in ((-99, 0), (0, 1), (1, 2), (2, 3), (3, 4), (4, 6), (6, 99)):
        line(f"   dog score {lo}..{hi}", [r for r in K if lo <= r["dog_score"] < hi], say)
    for lo, hi in ((-99, 0), (0, 2), (2, 4), (4, 99)):
        line(f"   study part {lo}..{hi}", [r for r in K if lo <= r["study"] < hi], say)
    line(f"   this season", [r for r in K if r["sea"] == 2026], say)
    op = [r for r in K if hlib.early_dec(r)]
    if op:
        net = sum((hlib.early_dec(r) - 1) if r["y"] else -1 for r in op)
        say(f"   at ESPN's open ({len(op)}, 2023 on): {100 * net / len(op):+.1f}% | the same rows at the close {st(op)['roi']:+.1f}%")
say("== THE NBA FLOOR'S BAR: the day's best NBA dog by score (one a day; +100..+199, not a trap, not fighting), by the bar")
byd = defaultdict(list)
for r in dogs:
    if r["odds"] <= 199 and not r.get("trap") and not r.get("fighting"):
        byd[r["date"]].append(r)
for key, nm in (("dog_score", "the dog score"), ("study", "the study part")):
    for bar in (0, 1, 2, 3, 4):
        best = []
        for d, v in byd.items():
            v = [r for r in v if r[key] >= bar]
            if v:
                best.append(max(v, key=lambda r: (r[key], -r["odds"])))
        a = line(f"best a day by {nm}, bar {bar}+", best, say, pool=dogs)
        line(f"     this season", [r for r in best if r["sea"] == 2026], say)
        op = [r for r in best if hlib.early_dec(r)]
        net = sum((hlib.early_dec(r) - 1) if r["y"] else -1 for r in op)
        say(f"     at ESPN's open ({len(op)}): {100 * net / len(op):+.1f}% | same rows at the close {st(op)['roi']:+.1f}%")
say("== every dog at / over a score (the pool, not one a day)")
for bar in (0, 2, 3, 4, 5, 6):
    line(f"dog score {bar}+ (+100..+199, not a trap, not fighting)", [r for r in dogs if r["dog_score"] >= bar and r["odds"] <= 199 and not r.get("trap") and not r.get("fighting")], say, pool=dogs)
    line(f"dog score {bar}+ at +200..+350", [r for r in dogs if r["dog_score"] >= bar and r["odds"] >= 200 and not r.get("trap") and not r.get("fighting")], say, pool=dogs)
say("== the facts on the row (dogs carrying each, at the close and at the open)")
cnt = defaultdict(list)
for r in dogs:
    for k, v in (r.get("parts") or {}).items():
        if not k.startswith("_") and k not in ("edge_own", "edge", "p_market", "dec"):
            cnt[(k, "+" if v > 0 else "-")].append(r)
for (k, sg), v in sorted(cnt.items(), key=lambda kv: -len(kv[1])):
    if len(v) >= 60:
        line(f"{k} ({sg})", v, say, w=34, pool=dogs)
