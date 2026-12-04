"""12/4 daily studies - the wired stamps on the real files: every football / NBA / hockey game of the next days with
what each team did in its last game against the number (sports_sched.last_result - the tracker's leads), and how
long the read takes.  python results/studies/daily_1204/live_check.py [first-day] [last-day]"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports_sched as ss  # noqa: E402


def main():
    lo = sys.argv[1] if len(sys.argv) > 1 else "2026-12-05"
    hi = sys.argv[2] if len(sys.argv) > 2 else "2026-12-08"
    games = sd.load_games()
    t = time.time()
    n = 0
    for g in sorted(games.values(), key=lambda x: x.get("start") or ""):
        lg = g.get("league")
        if lg not in ("nfl", "ncaaf", "nba", "nhl") or g.get("status") == "final" or not lo <= (g.get("start") or "")[:10] <= hi:
            continue
        if str(g.get("stype") or "2") != "2":
            continue
        out = []
        for side in ("home", "away"):
            x = ss.last_result(games, lg, g[side], g["start"])
            n += 1
            nm = g.get(side + "_name")
            if x is None:
                out.append(f"{nm}: unread")
            elif lg in ("nfl", "ncaaf"):
                kind = "no spread on file" if x["cov"] is None else ("WON, NO COVER" if x["won"] and not x["cov"] else
                                                                      "LOST, COVERED" if not x["won"] and x["cov"] else
                                                                      "won + covered" if x["won"] else "lost, no cover")
                out.append(f"{nm}: {kind}")
            else:
                cut = ss.UPSET_CUT[lg]
                out.append(f"{nm}: " + ("UPSET VICTIM" if x["ml"] is not None and not x["won"] and x["ml"] <= cut else "-"))
        if any(w in " ".join(out) for w in ("WON, NO COVER", "LOST, COVERED", "UPSET VICTIM")):
            print(f"  {g['start'][:16]} {lg:5s} {g.get('away_name')} {g.get('ml_away')} @ {g.get('home_name')} {g.get('ml_home')} | " + " | ".join(out))
    print(f"sides read: {n} in {time.time() - t:.1f}s")


if __name__ == "__main__":
    main()
