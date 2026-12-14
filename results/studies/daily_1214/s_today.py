"""12/14 daily studies - the day's NEW reads (each checked against SPORTS_FINDINGS.md first). Cells fixed before the run;
nothing from after the game unless the cell says LOOK-AHEAD; regular season. The machinery is the 12/2 run's
(results/studies/daily_1202: lib / h / st / y / s_today.early_rows + early_print - the paid 8 AM look where we hold it,
ESPN's open 2023-26, the same side again at the close).

  s1  NHL   THE HOCKEY HOLD: a side with 2+ men out carries no units (sports.hurt - CLAUDE.md: "Hockey / baseball (not
            studied yet) keep the 2+ out / 4+ questionable no-units rule"; football got its study 10/4, the NBA 10/28).
            Does a hockey side missing 2+ everyday skaters lose against its price? By the box: an EVERYDAY skater =
            in 8+ of the 10 team games before the team's last one; kA = how many of them sat the LAST game (on file
            at 8 AM). LOOK-AHEAD twins (the report's proxy): everyday men (8+ of the last 10) / the rule's own
            regulars (3+ of the last 10, sports_absences.played_lately) not in TONIGHT's box.
  s2  CBB   THE TOP SCORER WHO SAT THE LAST GAME, BY WHAT THE TEAM DID WITHOUT HIM (asked by the 12/14 board - the
            Charleston -1.5 stack play: Belmont won at UAB as a +245 dog without Jack Smiley). The built read's ground
            (sports_ncaab_roster.top_out, D1 game missed): the spread side ACROSS, split by won / lost, covered / not,
            won as a dog.
python results/studies/daily_1214/s_today.py [s1 s2]"""
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "daily_1202"))
import lib  # noqa: E402
import h  # noqa: E402
import st  # noqa: E402
import s_today as t2  # noqa: E402  (early_rows / early_print / nhl_state)


class Out(h.Out):
    def save(self):
        open(os.path.join(HERE, self.tag + "_out.txt"), "w").write("\n".join(self.lines) + "\n")


def nhl_men():
    """{(gid, team): (kA, top3_sat_last, eb, kb)} - see the module doc. 12+ team games this season."""
    rows = lib.box_rows("nhl")
    hist = defaultdict(list)                      # (season, team) -> [set of skaters who played], oldest first
    out = {}
    for g in st.full("nhl"):
        bx = rows.get(g["id"])
        for t in (g["home"], g["away"]):
            k = (g["season"], t)
            played = set()
            for r in (bx or {}).get(str(t), []):
                if r.get("group") in ("goalies", "goalie") or r.get("pos") == "G":
                    continue
                if (lib.toi(r["st"].get("timeOnIce")) or 0.0) > 0:
                    played.add(r["pid"])
            hs = hist[k]
            if bx and played and len(hs) >= 12:
                last, b10, l10 = hs[-1], hs[-11:-1], hs[-10:]
                cnt_b, cnt_l = defaultdict(int), defaultdict(int)
                for s in b10:
                    for p in s:
                        cnt_b[p] += 1
                for s in l10:
                    for p in s:
                        cnt_l[p] += 1
                every_b = {p for p, c in cnt_b.items() if c >= 8}
                ka = sum(1 for p in every_b if p not in last)
                eb = sum(1 for p, c in cnt_l.items() if c >= 8 and p not in played)
                kb = sum(1 for p, c in cnt_l.items() if c >= 3 and p not in played)
                still = sum(1 for p in every_b if p not in last and p not in played)
                out[(g["id"], t)] = (ka, eb, kb, still)
            if played:
                hs.append(played)
    return out


def s1():
    O = Out("s1_nhl_the_hold_2_or_more_everyday_skaters_out", (2021, 2023), [2024, 2025, 2026])
    men, ns = nhl_men(), t2.nhl_state()
    C = defaultdict(list)
    back = [0, 0]
    for g, side, me, th, row in t2.early_rows("nhl"):
        a, b = men.get((g["id"], me)), men.get((g["id"], th))
        if a is None or b is None:
            continue
        top = ns.get((g["id"], me))
        C["EVERY side"].append(row)
        ka = a[0]
        C[f"8 AM | everyday men who sat the last game: {'0' if ka == 0 else '1' if ka == 1 else '2+'}"].append(row)
        if ka >= 2:
            back[0] += ka
            back[1] += ka - a[3]
            C["8 AM | 2+ everyday men sat the last game (THE HOLD by the box)"].append(row)
            C["8 AM | 2+ sat | " + ("the other side whole (0)" if b[0] == 0 else "the other side short too (1+)")].append(row)
            if top is not None:
                C["8 AM | 2+ sat | " + ("a top-3 ice-time man among the missing (the built -1)" if top[0] >= 1 else "all three top ice-time men played")].append(row)
        if ka >= 3:
            C["8 AM | 3+ everyday men sat the last game"].append(row)
        if ka == 0 and b[0] >= 2:
            C["8 AM | ACROSS: whole, THEY had 2+ everyday men sit the last game"].append(row)
        C[f"LOOK-AHEAD | everyday men out TONIGHT: {'0' if a[1] == 0 else '1' if a[1] == 1 else '2+'}"].append(row)
        if a[1] >= 3:
            C["LOOK-AHEAD | everyday men out TONIGHT: 3+"].append(row)
        if a[2] >= 2:
            C["LOOK-AHEAD | the rule's regulars (3+ of the last 10) out tonight: 2+"].append(row)
        if a[2] >= 4:
            C["LOOK-AHEAD | the rule's regulars (3+ of the last 10) out tonight: 4+"].append(row)
        if a[1] == 0 and b[1] >= 2:
            C["LOOK-AHEAD | ACROSS: whole tonight, THEY have 2+ everyday men out"].append(row)
    O.p(f"sides: {len(C['EVERY side'])}; of the everyday men who sat the last game on a 2+ side, back tonight: {back[1]} of {back[0]}")
    t2.early_print(O, C, t2.BANDS_E + ((-400, -151, "FAVORITE -151..-400 at the EARLY price"),),
                   placebo=(("8 AM | 2+ everyday men sat the last game (THE HOLD by the box)", True),
                            ("8 AM | 3+ everyday men sat the last game", True),
                            ("LOOK-AHEAD | everyday men out TONIGHT: 2+", True),
                            ("8 AM | ACROSS: whole, THEY had 2+ everyday men sit the last game", False)))
    O.p(f"cells: {3 * len(C)}")
    O.save()


RUN = {"s1": s1}

if __name__ == "__main__":
    for a in sys.argv[1:] or sorted(RUN):
        RUN[a]()
