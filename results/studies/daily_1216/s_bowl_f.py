"""12/16 daily studies - f1: the bowl opt-out cells of s_bowl.py S2, checked three ways (marked follow-up cuts):
  (a) both halves (the 2021-22 bowls / the 2023-25 bowls) and every season
  (b) the HARD spots only - the QB, the lead back, the top 5 tacklers (a catcher with no catch reads "missing" and a
      losing team throws to fewer men - the soft spot is left out)
  (c) when in bowl season (before 12/24, 12/24-12/31, January) and with the playoff games left out
python results/studies/daily_1216/s_bowl_f.py"""
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s_bowl as sb  # noqa: E402
lib = sb.lib


def main():
    miss = sb.read_all()
    fin = [g for g in lib.finals("ncaaf") if g["stype"] == "3" and 2021 <= g["season"] <= 2025]
    cells, bys = defaultdict(list), defaultdict(lambda: defaultdict(list))
    for g in fin:
        mh, ma = miss.get((g["id"], g["home"])), miss.get((g["id"], g["away"]))
        if not mh or not ma:
            continue
        ph = lib.nv(g["mlh"], g["mla"])
        d = g["start"][5:10]
        when = "before 12/24" if "12-01" <= d < "12-24" else "12/24-12/31" if d >= "12-24" else "January"
        for side, me, th, o, won, _ in lib.sides(g):
            mm, mt = (mh, ma) if side == "home" else (ma, mh)
            p = ph if side == "home" else 1 - ph
            gap = mm["w"] - mt["w"]
            hard = lambda m: sum({"QB": 4, "RB1": 2, "DEF": 1}.get(sp, 0) for sp in m["spots"])   # noqa: E731
            hg = hard(mm) - hard(mt)
            tags = []
            half = "2021-22" if g["season"] <= 2022 else "2023-25"
            if gap >= 3:
                tags += ["missing 3+ MORE", f"missing 3+ MORE | {half}", f"missing 3+ MORE | {when}"]
                if g["neutral"]:
                    tags.append("missing 3+ MORE | neutral site (no playoff home game)")
            if hg >= 3:
                tags += ["HARD spots (QB / lead back / tacklers) missing 3+ MORE", f"HARD spots missing 3+ MORE | {half}"]
            if mm["qb"] and not mt["qb"]:
                tags += ["OUR QB sat, theirs played", f"OUR QB sat, theirs played | {half}"]
            for tg in tags:
                cells[tg].append((won, p))
                bys[tg][g["season"]].append((won, p))
    for tg in sorted(cells):
        sb.line(tg, cells[tg])
        if "|" not in tg:
            sb.P("      by season: " + "  ".join(f"{s}: {sum(1 for w, _ in v if w)} of {len(v)} against {sum(p for _, p in v):.1f}"
                                                for s, v in sorted(bys[tg].items())))
    open(os.path.join(HERE, "f1_ncaaf_the_bowl_opt_out_halves_hard_spots_and_when_out.txt"), "w").write("\n".join(sb.L) + "\n")


if __name__ == "__main__":
    main()
