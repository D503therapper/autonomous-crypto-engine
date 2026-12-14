"""12/14 daily studies S2 - COLLEGE HOOPS: THE TOP SCORER WHO SAT THE LAST GAME, BY WHAT THE TEAM DID WITHOUT HIM.
Asked by the 12/14 board: the Charleston -1.5 stack play stands on Belmont's top scorer Jack Smiley sitting their last
game - a game Belmont WON at UAB as a +245 dog. The built read (sports_ncaab_roster.top_out as it runs live, box scores
2021-26; the 11/20 machinery - results/studies/daily_1120/fA_tuneup.py): the spread side ACROSS such a team, split by
that team's result in the game he missed - won / lost, covered / didn't, won it as the dog, by how much.
ESPN's close at its own juice; TRAIN 2021-23 / HELD 2024-26; cells fixed before the run.
python results/studies/daily_1214/s2_topout.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "daily_1120"))
import lib  # noqa: E402
import h  # noqa: E402
import s_game as sg  # noqa: E402
import sports_data as sd  # noqa: E402
import sports_model as sm  # noqa: E402
import sports_ncaab_roster as nr  # noqa: E402


class Out(h.Out):
    def save(self):
        open(os.path.join(HERE, self.tag + "_out.txt"), "w").write("\n".join(self.lines) + "\n")


A0 = "ACROSS a top scorer who sat the last game"


def main():
    P = Out("s2_cbb_top_scorer_sat_by_the_result_without_him", (2021, 2023), [2024, 2025, 2026])
    raw = sd.load_games("ncaab")
    d1 = sm.ncaab_d1(sm.finals(raw, "ncaab"))
    fin = sg.load("ncaab")
    last = {}
    n = 0
    for g in fin:
        s = g["season"]
        if s >= 2021 and g["stype"] == "2" and g["mlh"] and g["mla"] and g["hs"] != g["as"] \
                and str(g["home"]) in d1 and str(g["away"]) in d1:
            hw = g["hs"] > g["as"]
            for side, o, won in (("home", g["mlh"], hw), ("away", g["mla"], not hw)):
                other = "away" if side == "home" else "home"
                x = last.get((s, g[other]))
                if not x:
                    continue
                try:
                    to = nr.top_out(raw, g[other], g["start"])
                    mine = nr.top_out(raw, g[side], g["start"])
                except Exception:  # noqa: BLE001
                    continue
                if to is None:
                    continue
                n += 1
                at, b, pr = lib.ats(g, side), h.band(o), lib.profit(won, lib.dec(o))
                nm = ["ALL"]
                xm = (x["hs"] - x["as"]) * (1 if x["home"] == g[other] else -1)
                ctl = f"CONTROL every side across a team that {'WON' if xm > 0 else 'LOST'} its last D1 game"
                nm.append(ctl)
                if not to["out"]:
                    nm.append(ctl + ", its top scorer in it")
                if to["out"] and not (mine and mine["out"]):
                    th = g[other]
                    xh = x["home"] == th
                    mar = (x["hs"] - x["as"]) * (1 if xh else -1)
                    xo = x["mlh"] if xh else x["mla"]
                    cov = lib.ats(x, "home" if xh else "away") if x.get("sp") is not None else None
                    A = "ACROSS a top scorer who sat the last game"
                    nm.append(A)
                    nm.append(f"{A} | they {'WON' if mar > 0 else 'LOST'} without him")
                    if mar > 0:
                        nm.append(f"{A} | they won by {'10+' if mar >= 10 else '1-9'}")
                    else:
                        nm.append(f"{A} | they lost by {'10+' if mar <= -10 else '1-9'}")
                    if xo:
                        if mar > 0 and xo >= 100:
                            nm.append(f"{A} | they won it AS THE DOG (Belmont at UAB)")
                        if mar > 0 and xo < 0:
                            nm.append(f"{A} | they won it as the favorite")
                        if mar < 0 and xo < 0:
                            nm.append(f"{A} | they lost it as the favorite")
                        if mar < 0 and xo >= 100:
                            nm.append(f"{A} | they lost it as the dog")
                    if cov is not None:
                        nm.append(f"{A} | they {'COVERED' if cov > 0 else 'did NOT cover'} without him")
                    nm.append(f"{A} | our side is the {'ROAD' if side == 'away' and not g['neutral'] else 'home / neutral'} team")
                for k in nm:
                    if at is not None:
                        P.add(f"{k} | ats", s, at)
                    if b:
                        P.add(f"{k} | {b}", s, pr, o)
        if str(g["home"]) in d1 and str(g["away"]) in d1:      # (the last D1 game - the live read leaves a tune-up out)
            last[(s, g["home"])] = g
            last[(s, g["away"])] = g
    P.p(f"sides with a known answer: {n}; TRAIN 2021-23 / HELD 2024-26; ESPN's close at its own juice")
    res = P.show(minn=20)
    for a in sorted(P.c):
        if a.endswith("| ats") and a != "ALL | ats" and len(P.c[a]) >= 100:
            v, p = P.c[a], P.c["ALL | ats"]
            P.placebo(a, "ALL | ats", fade=sum(x[1] for x in v) / len(v) < sum(x[1] for x in p) / len(p))
    import random
    for cell, pool in ((A0 + " | they WON without him | dog", "CONTROL every side across a team that WON its last D1 game, its top scorer in it | dog"),
                       (A0 + " | they won it as the favorite | dog", "CONTROL every side across a team that WON its last D1 game, its top scorer in it | dog"),
                       (A0 + " | they LOST without him | dog", "CONTROL every side across a team that LOST its last D1 game, its top scorer in it | dog"),
                       (A0 + " | they WON without him | ats", "CONTROL every side across a team that WON its last D1 game, its top scorer in it | ats"),
                       (A0 + " | they LOST without him | ats", "CONTROL every side across a team that LOST its last D1 game, its top scorer in it | ats")):
        rs, pl = P.c[cell], P.c[pool]
        got = sum(x[1] for x in rs) / len(rs)
        base = sum(x[1] for x in pl) / len(pl)
        bins = {}
        for _, pr, o in pl:
            bins.setdefault(int((o or 0) // 50), []).append(pr)
        rnd, hit = random.Random(11), 0
        for _ in range(2000):
            v = sum(rnd.choice(bins.get(int((o or 0) // 50)) or [pr]) for _, pr, o in rs) / len(rs)
            hit += (v <= got) if got < base else (v >= got)
        P.p(f"  price-matched placebo {cell} ({got * 100:+.1f}% on {len(rs)}) against its own control ({base * 100:+.1f}% on {len(pl)}): {hit} of 2000 as {'bad' if got < base else 'good'}")
    P.p(f"cells: {len(res)}")
    P.save()


if __name__ == "__main__":
    main()
