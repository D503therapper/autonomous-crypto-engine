"""12/26 daily studies - the DAILY FLOOR live (the general floor, not the NBA one): every posted floor play with its
dog score, whether it was a FALLBACK (a dog the floor's own rules skip, up only so the day has a unit play), its named
reasons and its result. A live read of our own file - four fallbacks prove nothing; the Monday review sizes it.
python results/studies/daily_1226/floor_live.py"""
import json


def main():
    rows = []
    for pk in json.load(open("data/sports/picks.json")):
        fl = pk.get("floor")
        if not fl or fl.get("nba"):
            continue
        leg = pk["legs"][0]
        rows.append((pk["date"], leg.get("team"), leg.get("odds"), fl.get("dog_score"), fl.get("fallback") or "",
                     pk.get("status"), (pk.get("pnl") or 0) / 100 * (pk.get("units") or 0.5),
                     [str(r)[:44] for r in leg.get("reasons") or []]))
    for r in rows:
        print(f"{r[0]} {str(r[1]):14s} {r[2]:+5d} score {str(r[3]):6s} {r[5]:5s} {'FALLBACK: ' + r[4] if r[4] else '':52s} {r[7]}")

    def rec(name, rs):
        g = [r for r in rs if r[5] in ("won", "lost")]
        w = sum(r[5] == "won" for r in g)
        print(f"{name:44s} {w}-{len(g) - w}  {sum(r[6] for r in g):+.2f}u  (open {sum(r[5] == 'open' for r in rs)})")
    print()
    rec("the daily floor, every play", rows)
    rec("  a regular floor play", [r for r in rows if not r[4]])
    rec("  a FALLBACK", [r for r in rows if r[4]])
    rec("  dog score under 0", [r for r in rows if (r[3] if r[3] is not None else 0) < 0])
    rec("  dog score 0 or better", [r for r in rows if (r[3] if r[3] is not None else 0) >= 0])
    rec("  the line move its only named reason", [r for r in rows if r[7] == ["sharp money moving this way"]])


if __name__ == "__main__":
    main()
