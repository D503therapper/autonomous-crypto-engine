"""12/6 daily studies - the six altitude overs of 12/5 (all lost) and the play's live file, FACTS ONLY (not a study -
the play is judged at 50 graded by its own quit rule, the size is the owner's call): for every live altitude over
the floor's height, the number we took / the close, the read the rule checks (both teams' season scoring), the final
and the halves, each team's shooting that night against its season; then THIS SEASON's whole universe of the rule's
games (a true home floor 1,400 m+, a closing total) - the over's record at the close and the average miss - beside
the same weeks of the seasons before.  python results/studies/daily_1206/alt6.py"""
import json
import os
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports_early as se  # noqa: E402
import sports_model as sm  # noqa: E402


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def season(start):
    y, m = int(start[:4]), int(start[5:7])
    return y if m >= 7 else y - 1


def main():
    games = sd.load_games("ncaab")
    e = json.load(open("data/sports/early.json"))
    rows = [p for p in e["picks"] if p.get("spot") == "alt_over"]
    print("keys:", sorted(rows[-1].keys()))
    w = l = 0
    miss = []
    for p in rows:
        g = games.get(p.get("game_id")) or {}
        pts = (num(g.get("home_score")) or 0) + (num(g.get("away_score")) or 0) if g.get("status") == "final" else None
        st = p.get("result") or p.get("status")
        w += st == "won"
        l += st == "lost"
        if pts is not None and st in ("won", "lost"):
            miss.append(pts - float(p["line"]))
        print(f"{g.get('start', '')[:16]} {g.get('away_name')} @ {g.get('home_name')} elev {g.get('elev')} m neutral {g.get('neutral')}"
              f" | posted {p.get('posted')} over {p.get('line')} ({p.get('odds')}) {p.get('units')}u close {p.get('close')} game-file close {g.get('total')}"
              f" open {g.get('total_open')} | read {p.get('read')} | {st} {pts} | halves {g.get('ls_home')} / {g.get('ls_away')}")
        for k in ("why", "facts"):
            if p.get(k) and p.get("start", "") >= "2026-12-05":
                print("      ", k, json.dumps(p[k], ensure_ascii=False)[:700])
    print(f"LIVE {w}-{l}; points against our number, each: {[round(m, 1) for m in miss]}; mean {sum(miss) / max(1, len(miss)):+.1f}")
    # the rule's universe, season by season, the same weeks (through Dec 6)
    by = defaultdict(lambda: [0, 0, 0.0, 0, 0, 0.0])
    for g in games.values():
        if g.get("status") != "final" or str(g.get("neutral") or "0") in ("1", "True", "true"):
            continue
        if (sm._num(g.get("elev")) or 0) < se.ALT_HI_M or str(g.get("stype") or "2") != "2":
            continue
        tot, hs, as_ = num(g.get("total")), num(g.get("home_score")), num(g.get("away_score"))
        if tot is None or hs is None or as_ is None or hs + as_ == tot:
            continue
        s = season(g["start"])
        md = g["start"][5:10]
        early = "11-01" <= md <= "12-06"
        r = by[s]
        r[3] += hs + as_ > tot
        r[4] += 1
        r[5] += hs + as_ - tot
        if early:
            r[0] += hs + as_ > tot
            r[1] += 1
            r[2] += hs + as_ - tot
    print("season | through Dec 6: over W-N, mean points over the close | whole season")
    for s in sorted(by):
        r = by[s]
        if r[4]:
            print(f"  {s}-{str(s + 1)[2:]}: {r[0]}-{r[1] - r[0]} {r[2] / max(1, r[1]):+.1f}  |  {r[3]}-{r[4] - r[3]} {r[5] / r[4]:+.1f}")
    # this season by floor
    fl = defaultdict(lambda: [0, 0, 0.0])
    for g in games.values():
        if g.get("status") != "final" or str(g.get("neutral") or "0") in ("1", "True", "true") or season(g["start"]) != 2026:
            continue
        if (sm._num(g.get("elev")) or 0) < se.ALT_HI_M:
            continue
        tot, hs, as_ = num(g.get("total")), num(g.get("home_score")), num(g.get("away_score"))
        if tot is None or hs is None or hs + as_ == tot:
            continue
        r = fl[(g["home_name"], g.get("elev"))]
        r[0] += hs + as_ > tot
        r[1] += 1
        r[2] += hs + as_ - tot
    for k, r in sorted(fl.items(), key=lambda kv: -kv[1][1]):
        print(f"   {k[0]:<18} {k[1]:>5} m  over {r[0]}-{r[1] - r[0]}  {r[2] / r[1]:+.1f}")


if __name__ == "__main__":
    main()
