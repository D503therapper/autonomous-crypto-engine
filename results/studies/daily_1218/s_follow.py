"""12/18 daily studies - the controls on the one S4 cell that stood out (the cut was fixed before this ran):
  f4  NHL  THE SECOND NIGHT AFTER A COMFORTABLE WIN (the team on its second night, the other side rested, won the
           first night by 3+ goals): every price pooled, each band AGAINST ITS OWN CONTROL (every tired team in the
           band - the engine already takes 3 off a tired hockey dog), the dose by the first night's margin, the rested
           side across it in the bands the engine bets (the hockey Dog's own spot), and the NBA twin (15+ points).
python results/studies/daily_1218/s_follow.py"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "daily_1205"))
import lib  # noqa: E402
import s_today as T  # noqa: E402

last_game, mar, hours = T.last_game, T.mar, T.hours
B2B = 29.0
out = []


def say(s=""):
    print(s)
    out.append(s)


def st(rs):
    n = len(rs)
    if not n:
        return None
    w = sum(r["won"] for r in rs)
    ex = sum(r["p"] for r in rs)
    var = sum(r["p"] * (1 - r["p"]) for r in rs)
    roi = sum(lib.profit(r["won"], lib.dec(r["o"])) for r in rs) / n
    return dict(n=n, w=w, ex=ex, z=(w - ex) / math.sqrt(var), roi=100 * roi, over=100 * (w - ex) / n)


def line(name, rs, ctl=None, seed=5):
    a = st(rs)
    if not a:
        say(f"  {name:74s} -")
        return
    tr, he = st([r for r in rs if r["s"] <= 2022]), st([r for r in rs if r["s"] >= 2023])
    op = [lib.profit(r["won"], lib.dec(r["oo"])) for r in rs if r["oo"]]
    seas = sorted({r["s"] for r in rs})
    dn = sum(1 for s in seas if (st([r for r in rs if r["s"] == s]) or {"over": 0})["over"] < 0)
    t = (f"  {name:74s} n {a['n']:4d} won {a['w']:4d} vs {a['ex']:6.1f} (z {a['z']:+.2f}) flat {a['roi']:+6.1f}% | "
         f"2018-22 {tr['roi']:+.1f}%/{tr['n']} 2023-26 {he['roi']:+.1f}%/{he['n']}" if tr and he else
         f"  {name:74s} n {a['n']:4d} won {a['w']:4d} vs {a['ex']:6.1f} (z {a['z']:+.2f}) flat {a['roi']:+6.1f}%")
    t += f" | open {100 * sum(op) / len(op):+.1f}%/{len(op)}" if op else ""
    t += f" | seasons under their price {dn}/{len(seas)}"
    if ctl and len(ctl) > len(rs):
        rnd = random.Random(seed)
        lo = sum(st(rnd.sample(ctl, len(rs)))["over"] <= a["over"] for _ in range(2000))
        t += f" | a random {len(rs)} of ITS CONTROL as far under {lo} / as far over {2000 - lo} of 2,000"
    say(t)


def collect(lg, big):
    rows = []

    def make(g, side, me, th, r, hist):
        pm, pt = last_game(hist, g, me, 30), last_game(hist, g, th, 30)
        if not pm or not pt:
            return ()
        mb, tb = hours(pm, g) <= B2B, hours(pt, g) <= B2B
        if mb == tb:
            return ()
        t = me if mb else th
        streak = 0
        for x in reversed(hist[(g["season"], t)]):
            if mar(x, t) <= 0:
                break
            streak += 1
        return (("tired", mar(pm, me), streak) if mb else ("rested", mar(pt, th), streak),)   # (rested: THEIR first night)
    F = T.flagged(lg, make)
    import st as S
    for g in S.priced(lg):
        for side, me, th in T.sides(g):
            f = F.get((g["id"], side))
            if not f:
                continue
            o = g["mlh"] if side == "home" else g["mla"]
            p = lib.nv(g["mlh"], g["mla"])
            oo = (g["oh"] if side == "home" else g["oa"]) if g.get("oh") and g.get("oa") else None
            rows.append(dict(s=g["season"], o=o, won=(g["hs"] > g["as"]) == (side == "home"), p=p if side == "home" else 1 - p,
                             oo=oo, kind=f[0][0], m=f[0][1], streak=f[0][2], home=side == "home"))
    return rows


def main():
    for lg, big, unit in (("nhl", 3, "goals"), ("nba", 15, "points")):
        rows = collect(lg, big)
        tired = [r for r in rows if r["kind"] == "tired" and -400 <= r["o"] <= 350]
        rest = [r for r in rows if r["kind"] == "rested" and -400 <= r["o"] <= 350]
        say(f"\n######## {lg.upper()} - one team on its second night (inside 29 hours), the other rested; prices -400..+350")
        say("== THE TIRED TEAM, every price")
        line("every tired team (the control)", tired)
        line(f"won the first night by {big}+ {unit}", [r for r in tired if r["m"] >= big], tired)
        line(f"won the first night by less", [r for r in tired if 0 < r["m"] < big], tired)
        line(f"lost the first night by less than {big}", [r for r in tired if -big < r["m"] < 0], tired)
        line(f"lost the first night by {big}+ {unit}", [r for r in tired if r["m"] <= -big], tired)
        for lo, hi, word in ((100, 350, "dog +100..+350"), (-150, -101, "small fav -150..-101"), (-400, -151, "favorite -151..-400")):
            band = [r for r in tired if lo <= r["o"] <= hi]
            say(f"== the tired team as a {word}")
            line("the control: every tired team in the band", band)
            line(f"won the first by {big}+", [r for r in band if r["m"] >= big], band)
            line(f"lost the first by {big}+", [r for r in band if r["m"] <= -big], band)
            if lo == 100 and lg == "nhl":
                say("   the dose (the tired dog by the first night's margin):")
                for a, b, nm in ((-99, -3, "lost by 3+"), (-2, -1, "lost by 1-2"), (1, 1, "won by 1"), (2, 2, "won by 2"), (3, 3, "won by 3"), (4, 99, "won by 4+")):
                    line(f"   {nm}", [r for r in band if a <= r["m"] <= b])
                line("   won by 3+, at home", [r for r in band if r["m"] >= 3 and r["home"]])
                line("   won by 3+, on the road", [r for r in band if r["m"] >= 3 and not r["home"]])
                line("   won by 3+, NOT on a 3+ game win streak (the built hot-dog -2 does not see it)", [r for r in band if r["m"] >= 3 and r["streak"] < 3], band)
                line("   won by 3+, on a 3+ game win streak", [r for r in band if r["m"] >= 3 and r["streak"] >= 3])
                line("   won by 3+, +100..+150 (the 2u band)", [r for r in band if r["m"] >= 3 and r["o"] <= 150], [r for r in band if r["o"] <= 150])
        say("== THE RESTED SIDE ACROSS (the hockey Dog's / the max play's own spot when it is the dog)")
        for lo, hi, word in ((100, 350, "dog +100..+350"), (100, 150, "dog +100..+150"), (-150, -101, "small fav -150..-101")):
            band = [r for r in rest if lo <= r["o"] <= hi]
            line(f"{word}: the control (every rested side vs a tired team)", band)
            line(f"{word}: they won the first night by {big}+", [r for r in band if r["m"] >= big], band)
            line(f"{word}: they lost the first night by {big}+", [r for r in band if r["m"] <= -big], band)
    open(os.path.join(HERE, "f4_the_second_night_after_a_comfortable_win_out.txt"), "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
