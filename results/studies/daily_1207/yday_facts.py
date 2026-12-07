"""12/7 daily studies - yesterday's graded picks (the Pacific day before), the facts the review line needs: the halves, the
open / our price / the close, each team's shooting in the game (the over's six), the day's units.
python results/studies/daily_1207/yday_facts.py [day]"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports_ncaab_box as nb  # noqa: E402

D = sys.argv[1] if len(sys.argv) > 1 else "2026-12-05"


def dec(o):
    return 1 + (o / 100 if o > 0 else 100 / -o)


def main():
    games = sd.load_games()
    box = nb.load_box()
    tot = 0.0
    print("== the board")
    for r in json.load(open("data/sports/picks.json")):
        if r.get("date") != D:
            continue
        leg = r["legs"][0]
        g = games.get(leg["game_id"]) or {}
        u = r.get("units") or 0
        pnl = u * (dec(leg["odds"]) - 1) if r.get("status") == "won" else -u if r.get("status") == "lost" else 0
        tot += pnl
        side = leg.get("side")
        print(f"{leg['team']} {leg.get('line') or ''} {leg['odds']} {u}u {r.get('status')} {pnl:+.2f}u | {g.get('away_name')} {g.get('away_score')} @ "
              f"{g.get('home_name')} {g.get('home_score')} | halves home {g.get('ls_home')} away {g.get('ls_away')} | open ml {g.get('ml_' + side + '_open')}"
              f" close ml {g.get('ml_' + side)} spread_home {g.get('spread_home')} | posted {r.get('posted')}")
    print(f"board units {tot:+.2f}")
    print("== the early box")
    et = 0.0
    for p in json.load(open("data/sports/early.json"))["picks"]:
        g = games.get(p.get("game_id")) or {}
        if not g or not (D + "T08:00Z" <= g.get("start", "") <= D[:8] + f"{int(D[8:]) + 1:02d}T08:00Z"):
            continue
        u = p.get("units") or 0
        pnl = u * (dec(p["odds"]) - 1) if p.get("result") == "won" else -u if p.get("result") == "lost" else 0
        et += pnl
        b = box.get(p["game_id"]) or {}
        sh = " | ".join(f"{k}: {v['fgm']}-{v['fga']} fg, {v['tpm']}-{v['tpa']} 3s, {v['ftm']}-{v['fta']} ft, {v['poss']:.0f} poss, {v['to']} to"
                        for k, v in b.items())
        print(f"{p.get('spot')} {p.get('team')} {p.get('odds')} {u}u {p.get('result')} {pnl:+.2f}u close {p.get('close')} | "
              f"{g.get('away_name')} {g.get('away_score')} @ {g.get('home_name')} {g.get('home_score')} | halves {g.get('ls_home')} / {g.get('ls_away')} | {sh}")
    print(f"early units {et:+.2f}; the day {tot + et:+.2f}")
    # the six overs' shooting together
    t3 = [0, 0]
    ft = [0, 0]
    for p in json.load(open("data/sports/early.json"))["picks"]:
        if p.get("spot") == "alt_over" and (p.get("start") or "")[:10] in (D, D[:8] + f"{int(D[8:]) + 1:02d}") and p.get("result"):
            for v in (box.get(p["game_id"]) or {}).values():
                t3[0] += v["tpm"]
                t3[1] += v["tpa"]
                ft[0] += v["ftm"]
                ft[1] += v["fta"]
    if t3[1]:
        print(f"the overs' twelve teams from three: {t3[0]} of {t3[1]} ({100 * t3[0] / t3[1]:.1f}%); at the line {ft[0]} of {ft[1]}")


if __name__ == "__main__":
    main()
