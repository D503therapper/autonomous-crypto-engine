"""12/25 daily studies S1 - the one-game pick and the night pick, LIVE: every graded pick of kind solo / night in
picks.json (the leans already stripped on 11/16 are read back from leans_removed.json), split by the bar the 12/25
lean sweep puts on the one-game path: a lock / value grade leg whose read beats its price ("real") against the rest
(a lean-grade leg, or units on a price the read did not beat). Never a replay - the live record, as posted.
python results/studies/daily_1225/s1_one_game_live.py"""
import json
import sys
from collections import defaultdict

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports  # noqa: E402


def main():
    rows = json.load(open("data/sports/picks.json"))
    try:
        gone = json.load(open("data/sports/leans_removed.json"))
    except (OSError, ValueError):
        gone = []
    agg = defaultdict(lambda: [0, 0, 0, 0.0, 0.0])
    out = []
    for src, ps in (("board", rows), ("stripped lean", gone)):
        for p in ps:
            if p.get("kind") not in ("solo", "night") or p.get("status") not in ("won", "lost", "push"):
                continue
            leg = p["legs"][0]
            u = sports.units_for(p) or 0
            t = leg.get("tier") or p.get("tier")
            beats = bool(sports.beats_price(leg))
            cls = "real (lock / value grade, read beats the price)" if (t in ("lock", "value") and beats and not p.get("lean")) \
                else "lean grade, with units" if u else "lean, no units"
            pnl = u * (p["dec"] - 1) if p["status"] == "won" else -u if p["status"] == "lost" else 0.0
            for k in ((p["kind"], cls), ("both", cls)):
                a = agg[k]
                a[0] += p["status"] == "won"; a[1] += p["status"] == "lost"; a[2] += p["status"] == "push"
                a[3] += pnl; a[4] += u
            out.append((p["date"], p["kind"], src, leg.get("team"), leg.get("market"), leg.get("line"), leg.get("odds"), t, u,
                        round(leg.get("p") or 0, 3), round(1 / leg["dec"], 3), p["status"], cls[:10]))
    for k in sorted(agg):
        a = agg[k]
        roi = f"{100 * a[3] / a[4]:+.1f}%" if a[4] else "-"
        print(f"{k[0]:6} {k[1]:50} {a[0]}-{a[1]}" + (f"-{a[2]}" if a[2] else "") + f"  {a[3]:+.2f}u on {a[4]:g}u  {roi}")
    print()
    for r in sorted(out):
        print(*r)


if __name__ == "__main__":
    main()
