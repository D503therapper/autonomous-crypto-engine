"""12/28 PICK WINNERS - THE BOARD AFTER THE WIRING: the same rig run again on the wired code (~/.cache/d503_winners1228/rows_after) beside the rows
before it. Every kind the board makes in the NFL, college football and the NBA: record, ROI at the close, both halves,
seasons, placebo, a point worse, and the units under the sizes the board carries (the NFL Dog through the study gate
½u; everything else the rig's own units_for)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wlib import *  # noqa
say = tee(__file__.replace(".py", ".out"))
AFTER = os.path.join(os.path.dirname(W), "rows_after")   # the rig run again on the wired code


def money(rs, uf):
    net = st_ = 0.0
    run = low = 0.0
    hv = {"A": 0.0, "B": 0.0}
    for r in sorted(rs, key=lambda r: (r["date"], r["gid"])):
        u = uf(r)
        if not u:
            continue
        g = u * (r["dec"] - 1) if r["y"] else -u
        net += g; st_ += u; hv[r["half"]] += g
        run = min(0.0, run + g); low = min(low, run)
    return f"{net:+.1f}u on {st_:.1f}u ({100 * net / st_ if st_ else 0:+.1f}%), halves {hv['A']:+.1f}u / {hv['B']:+.1f}u, worst stretch {low:.1f}u"


def nfl_u(r):
    if r.get("kind") == "dog" and r["league"] == "nfl" and r.get("study_gate_new"):
        return 0.5
    return r.get("units") or 0


for lg, old, new, where in (("NFL", "nfl", "nfl", W), ("COLLEGE FOOTBALL", "cfb", "cfb", W), ("NBA", "nba", "nba", None)):
    try:
        b = load(old, where if where else hlib.ROWS); a = load(new, AFTER)
    except Exception as e:  # noqa: BLE001
        say(f"{lg}: rows missing ({e})"); continue
    if not a:
        say(f"{lg}: the after rows are not built"); continue
    say(f"\n################ {lg}: {len(b)} rows before, {len(a)} after (through {max(r['date'] for r in a)})")
    last = max(r["date"] for r in a)
    b = [r for r in b if r["date"] <= last]
    for r in a:
        if r["league"] == "nfl" and r.get("kind") == "dog":
            r["study_gate_new"] = True
    dogs = [r for r in a if 100 <= r["odds"] <= 350]
    for nm, rows in (("BEFORE", b), ("AFTER", a)):
        say(f"== {nm}")
        for k in ("lock", "dog", "dogplay", "floor", "nbafloor", "nbafav", "night", "solo", "play", "gap"):
            K = [r for r in rows if r.get("kind") == k]
            if K:
                line(f"kind {k}", K, say, pool=[r for r in rows if (100 <= r["odds"] <= 350) == (K[0]["odds"] >= 100)] if k != "play" else None)
                if k in ("dog", "floor", "nbafloor"):
                    line("   ... this season", [r for r in K if r["sea"] == 2026], say)
                    line("   ... road", [r for r in K if not r["home"]], say); line("   ... home", [r for r in K if r["home"]], say)
        U = [r for r in rows if r.get("kind") and r.get("units")]
        say(f"   every unit play: {st(U)['w']}-{st(U)['n'] - st(U)['w']}, {money(U, nfl_u if nm == 'AFTER' else (lambda r: r.get('units') or 0))}")
        D = [r for r in rows if r.get("kind") == "dog"]
        if D:
            say(f"   the Dog of the Day: {money(D, nfl_u if nm == 'AFTER' else (lambda r: r.get('units') or 0))}")
            if nm == "AFTER" and lg == "NFL":
                say(f"   the Dog of the Day at the 10/30 price split instead: {money(D, lambda r: r.get('units') or 0)}")
                say(f"   the Dog of the Day at 1u on the road, ½u at home: {money(D, lambda r: 0.5 if r['home'] else 1.0)}")
                P = [r for r in rows if r.get("kind") in ("dog", "dogplay")]
                say(f"   the Dog + the runner-up, ½u each: {money(P, lambda r: 0.5)}")
                for nm2, f2 in (("road", lambda r: not r["home"]), ("home", lambda r: r["home"])):
                    for lo, hi in ((100, 199), (200, 350)):
                        line(f"   Dog + runner-up, {nm2} +{lo}..+{hi}", [r for r in P if f2(r) and lo <= r["odds"] <= hi], say)
    kb = {(r["gid"], r["side"], r["market"]): r for r in b if r.get("kind")}
    ka = {(r["gid"], r["side"], r["market"]): r for r in a if r.get("kind")}
    line("plays the wiring ADDED", [r for k, r in ka.items() if k not in kb], say)
    line("plays the wiring DROPPED", [r for k, r in kb.items() if k not in ka], say)
    line("plays that changed kind", [r for k, r in ka.items() if k in kb and kb[k]["kind"] != r["kind"]], say)
