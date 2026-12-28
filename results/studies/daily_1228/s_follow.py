"""12/28 daily studies - FOLLOW-UP CUTS (made after seeing s_today_out.txt - marked, never counted as a first read):
S3's "floor play on a day with another hockey play up" by score, price, season and against the day's count of gated
dogs; S10's NFL floor in the last three weeks under the 12/29 study-part rule.
python results/studies/daily_1228/s_follow.py > .../s_follow_out.txt"""
import os, sys
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
ST = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ST, "units_1228"))
sys.path.insert(0, os.path.join(ST, "winners_1228"))
import ulib                                   # noqa: E402
from ulib import line, pm, flat               # noqa: E402

say = print


def main():
    H = ulib.rows("nhl")
    for r in H:
        r["u"], r["lab"] = ulib.now_u(r)
    dogs = [r for r in H if 100 <= r["odds"] <= 350]
    floor = [r for r in H if r.get("kind") == "floor" and r["odds"] >= 100]
    other = defaultdict(int)
    for r in H:
        if r.get("kind") in ("dog", "dogplay") or r["lab"] == "nhl fav value play":
            other[r["date"]] += 1
    w = [r for r in floor if other[r["date"]]]
    a = [r for r in floor if not other[r["date"]]]
    say("== S3 follow-up: the hockey floor play WITH another hockey play up that day (w) / ALONE (a) ==")
    say(f"  mean dog score w {sum(r.get('dog_score') or 0 for r in w) / len(w):.2f} / a {sum(r.get('dog_score') or 0 for r in a) / len(a):.2f}"
        f" | mean price chance w {sum(pm(r) for r in w) / len(w):.3f} / a {sum(pm(r) for r in a) / len(a):.3f}")
    for nm, lo, hi in (("score under 0", -99, 0), ("score 0..3", 0, 3), ("score 3..6", 3, 99)):
        line(f"w, {nm}", [r for r in w if lo <= (r.get("dog_score") or -99) < hi], say, 62, dogs)
        line(f"a, {nm}", [r for r in a if lo <= (r.get("dog_score") or -99) < hi], say, 62, dogs)
    for nm, f in (("road", lambda r: not r["home"]), ("home", lambda r: r["home"]), ("+100..+150", lambda r: r["odds"] <= 150), ("+151..+350", lambda r: r["odds"] > 150)):
        line(f"w, {nm}", [r for r in w if f(r)], say, 62, dogs)
        line(f"a, {nm}", [r for r in a if f(r)], say, 62, dogs)
    say("  by season (w | a):")
    for s in sorted({r["sea"] for r in floor}):
        ws, as_ = [r for r in w if r["sea"] == s], [r for r in a if r["sea"] == s]
        f = lambda v: f"{sum(r['y'] for r in v)}-{len(v) - sum(r['y'] for r in v)} {100 * sum(flat(r) for r in v) / max(1, len(v)):+.0f}%"   # noqa: E731
        say(f"    {s}: {f(ws):16s} | {f(as_)}")
    line("w, exactly one other play up", [r for r in w if other[r["date"]] == 1], say, 62, dogs)
    line("w, two or more other plays up", [r for r in w if other[r["date"]] >= 2], say, 62, dogs)
    # the same question one step out: EVERY ungated dog (score 0..6, a floor shape) on a day a gated dog exists
    gd = {r["date"] for r in H if r.get("dog_gate") and 100 <= r["odds"] <= 350}
    shape = [r for r in dogs if not r.get("dog_gate") and (r.get("dog_score") or -99) >= 0 and not r.get("fighting") and r.get("n_reasons")]
    line("every floor-shaped dog (score 0+, a reason, not fighting), a gated dog that day", [r for r in shape if r["date"] in gd], say, 62, dogs)
    line("every floor-shaped dog, no gated dog that day", [r for r in shape if r["date"] not in gd], say, 62, dogs)

    N = ulib.rows("nfl")
    for r in N:
        r["u"], r["lab"] = ulib.now_u(r)
    ndogs = [r for r in N if 100 <= r["odds"] <= 350]
    mo = lambda r: int(r["date"][5:7])   # noqa: E731
    late = lambda r: (mo(r) == 12 and int(r["date"][8:10]) >= 21) or (mo(r) == 1 and int(r["date"][8:10]) <= 10 and str(r.get("stype")) == "2")   # noqa: E731
    fl = [r for r in N if r.get("kind") == "floor"]
    say("\n== S10 follow-up: the NFL floor in the last three weeks, by the 12/29 study-part rule (2+) and by road / home ==")
    for nm, f in (("study part 2+", lambda r: (r.get("study") or 0) >= 2), ("study part under 2", lambda r: (r.get("study") or 0) < 2),
                  ("road", lambda r: not r["home"]), ("home", lambda r: r["home"])):
        line(f"the floor, the last three weeks, {nm}", [r for r in fl if late(r) and f(r)], say, 62, ndogs)
        line(f"the floor, before, {nm}", [r for r in fl if not late(r) and f(r)], say, 62, ndogs)
    shape = [r for r in ndogs if (r.get("dog_score") or -99) >= 0 and not r.get("fighting") and r.get("n_reasons") and not r["home"]]
    line("every floor-shaped ROAD dog (score 0+), the last three weeks", [r for r in shape if late(r)], say, 62, ndogs)
    line("every floor-shaped ROAD dog (score 0+), before", [r for r in shape if not late(r)], say, 62, ndogs)


def pool_level():
    """(the tag's own cell) EVERY hockey dog +100..+350 at a score of 3..6 - under the gate - by whether another
    hockey dog cleared the gate that day; the early price too (hlib.early_dec, 2021 on)."""
    H = ulib.rows("nhl")
    dogs = [r for r in H if 100 <= r["odds"] <= 350]
    gd = defaultdict(set)
    for r in dogs:
        if r.get("dog_gate"):
            gd[r["date"]].add(r["gid"])
    near = [r for r in dogs if not r.get("dog_gate") and 3 <= (r.get("dog_score") or -99) < 6]
    w = [r for r in near if gd[r["date"]] - {r["gid"]}]
    a = [r for r in near if not (gd[r["date"]] - {r["gid"]})]
    say("\n== S3 follow-up, the pool: every hockey dog at a score of 3..6 (under the gate) ==")
    line("another dog cleared the gate that day", w, say, 62, dogs)
    line("no dog cleared the gate that day", a, say, 62, dogs)
    for nm, f in (("a reason, not fighting", lambda r: r.get("n_reasons") and not r.get("fighting")), ("road", lambda r: not r["home"]), ("home", lambda r: r["home"])):
        line(f"another dog cleared the gate, {nm}", [r for r in w if f(r)], say, 62, dogs)
        line(f"no dog cleared the gate, {nm}", [r for r in a if f(r)], say, 62, dogs)
    for nm, rs in (("another dog cleared the gate", w), ("no dog cleared the gate", a)):
        e = [r for r in rs if r.get("early")]
        if e:
            n = len(e)
            net = sum((r["early"] - 1) if r["y"] else -1 for r in e)
            say(f"  at the EARLY price, {nm}: n {n}, {100 * net / n:+.1f}% (the close on the same rows {100 * sum(flat(r) for r in e) / n:+.1f}%)")
    say("  by season (another cleared | none cleared):")
    for s in sorted({r["sea"] for r in near}):
        f = lambda v: f"{sum(r['y'] for r in v)}-{len(v) - sum(r['y'] for r in v)} {100 * sum(flat(r) for r in v) / max(1, len(v)):+.0f}%"   # noqa: E731
        say(f"    {s}: {f([r for r in w if r['sea'] == s]):16s} | {f([r for r in a if r['sea'] == s])}")
    # is it the SLATE (more games = more chances of a gated dog)?
    for nm, lo, hi in (("under 12 sides", 0, 11), ("12-19 sides", 12, 19), ("20+ sides", 20, 999)):
        line(f"another cleared, {nm}", [r for r in w if lo <= (r.get("n_cands") or 0) <= hi], say, 62, dogs)
        line(f"none cleared, {nm}", [r for r in a if lo <= (r.get("n_cands") or 0) <= hi], say, 62, dogs)


if __name__ == "__main__":
    main()
    pool_level()
