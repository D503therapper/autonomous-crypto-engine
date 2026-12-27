"""12/27 - THE DAY-GAME BACK-TO-BACK: how many posted hockey / NBA picks since 10/25 leaned on the phantom edge?
A posted moneyline pick whose leg carried the back-to-back edge (the reason "opponent on a back-to-back" or the
rested_vs_b2b flag) while OUR team's last game started inside 36 hours too (a day game yesterday, 29-36 hours).
Also: every such pick whether or not the leg carried the flag (the clock alone), and the early plays.
Run from the repo root: python results/studies/b2b_1227/phantom.py"""
import json
import os
import sys
from datetime import datetime

sys.path.insert(0, os.getcwd())
import sports_data as sd      # noqa: E402
import sports_form            # noqa: E402
import sports                 # noqa: E402

FROM = "2026-10-25"


def hrs(a, b):
    return (datetime.strptime(b[:16], "%Y-%m-%dT%H:%M") - datetime.strptime(a[:16], "%Y-%m-%dT%H:%M")).total_seconds() / 3600


def main():
    games = sd.load_games()
    games = games if isinstance(games, dict) else {g["id"]: g for g in games}
    starts = {}
    for g in games.values():
        if g.get("league") in ("nhl", "nba") and g.get("start"):
            for s in ("home", "away"):
                starts.setdefault((g["league"], g[s]), []).append(g["start"])
    for v in starts.values():
        v.sort()

    def last(lg, tm, st):
        p = [s for s in starts.get((lg, tm), []) if s < st]
        return hrs(p[-1], st) if p else None
    rows = []
    for src, fn in (("board", "picks.json"), ("early", "early.json")):
        try:
            d = json.load(open(os.path.join(sd.DATA, fn)))
        except (OSError, ValueError):
            continue
        d = d if isinstance(d, list) else d.get("plays") or d.get("picks") or []
        for p in d:
            legs = p.get("legs") or [p]
            if len(legs) != 1:
                continue
            leg = legs[0]
            lg = leg.get("league")
            g = games.get(leg.get("game_id"))
            if lg not in ("nhl", "nba") or not g or leg.get("market", "ml") != "ml" or p.get("lean"):
                continue
            day = sports_form.pt_day(g["start"])
            if day < FROM:
                continue
            side = leg.get("side")
            if side not in ("home", "away"):
                continue
            other = "away" if side == "home" else "home"
            hu, ht = last(lg, g[side], g["start"]), last(lg, g[other], g["start"])
            if hu is None or ht is None or not (ht <= 29 < hu < 36):
                continue
            rs = " | ".join(str(r) for r in (leg.get("reasons") or p.get("reasons") or []))
            leaned = "back-to-back" in rs or bool(leg.get("rested_vs_b2b"))
            res = str(p.get("status") or p.get("result") or p.get("grade") or "open").lower()
            u = sports.units_for(p) if src == "board" else (p.get("units") or 0)
            o = leg.get("odds") or p.get("american") or 0
            won, lost = res in ("w", "win", "won"), res in ("l", "loss", "lost")
            pl = (u * (o / 100 if o > 0 else 100 / -o)) if won else -u if lost else 0.0
            rows.append((day, src, lg, leg.get("team"), o, u, p.get("kind") or p.get("spot"), round(hu), round(ht), leaned,
                         "max" if leg.get("max_play") or p.get("max_play") else "", res, round(pl, 2), leg.get("dog_score")))
    rows.sort()
    for r in rows:
        print(r)
    for name, sel in (("carried the edge (reason / +3)", lambda r: r[9]), ("all, by the clock", lambda r: True)):
        for lg in ("nhl", "nba", None):
            x = [r for r in rows if sel(r) and (lg is None or r[2] == lg)]
            w = sum(str(r[11]).lower() in ("w", "win", "won") for r in x)
            l_ = sum(str(r[11]).lower() in ("l", "loss", "lost") for r in x)
            print(f"{name:32s} {lg or 'both':5s} n={len(x):3d}  {w}-{l_}  {sum(r[12] for r in x):+.2f}u on {sum(r[5] for r in x if str(r[11]).lower() != 'open'):.1f}u")


if __name__ == "__main__":
    main()
