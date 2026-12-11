"""12/11 daily studies - the day's NEW reads. The well of conventional questions is dry (12/8 - 12/10); both reads
below come off the last two boards and use data no replay study could see - what was stored on the posted legs.

S1  OUR OWN MEN OUT AT THE POST (yesterday's Trail Blazers +106, the NBA floor: Holiday, Lillard, Sharpe and Krejci
    listed out on OUR side when it posted, three Mavericks across; lost 129-95). The replay boards carry no injury
    report, so no study has read a posted play by the men its own leg listed out. Every graded single-leg board unit
    play by leg["outs"] / leg["opp_outs"]: nobody of ours out / 1-2 / 3+; ours more than theirs / theirs more than
    ours; the NBA and hockey apart. Wins against the no-vig close (a spread side: a coin), the units, the close.
S2  THE ONLY PLAY ON THE BOARD (today: Purdue +2.5 is the one board play on a 23-game day). The 11/20 study asked the
    replay whether the NEXT side in line on a thin day is worth adding (no). Never asked: are the plays that DO post
    on a thin day a different bet from the ones on a full board? Every graded single-leg board unit play by how many
    such plays its Pacific day carried: 1 / 2 / 3-4 / 5+.

Read-only, no network.   python results/studies/daily_1211/s_today.py [s1|s2]"""
import json
import math
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd            # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
CELLS = [0]
MOVE = "sharp money moving this way"


def dec(o):
    o = float(o)
    return 1 + (o / 100 if o > 0 else 100 / -o)


def num(x):
    try:
        v = float(x)
        return v if v == v else None
    except (TypeError, ValueError):
        return None


class Cell:
    """wins against the no-vig close: n, won, expected, z, units at the posted price and size, the close."""
    def __init__(self):
        self.r = []

    def add(self, won, p, d, units, day, clv):
        self.r.append((bool(won), p, d, units, day, clv))

    def z(self):
        v = sum(x[1] * (1 - x[1]) for x in self.r)
        return (sum(x[0] for x in self.r) - sum(x[1] for x in self.r)) / math.sqrt(v) if v > 0 else 0.0

    def line(self, name, split="2026-11-10"):
        CELLS[0] += 1
        n = len(self.r)
        if not n:
            return f"  {name:<66} n 0"
        w = sum(x[0] for x in self.r)
        e = sum(x[1] for x in self.r)
        u = sum(x[3] * (x[2] - 1) if x[0] else -x[3] for x in self.r)
        st = sum(x[3] for x in self.r)
        flat = sum((x[2] - 1) if x[0] else -1 for x in self.r) / n
        cl = [x[5] for x in self.r if x[5] is not None]
        s = (f"  {name:<66} {w:>3}-{n - w:<3} against {e:5.1f}  z {self.z():+.2f}  {u:+6.2f}u on {st:5.1f}u  flat {flat * 100:+6.1f}%"
             f"  | close {sum(c > 0 for c in cl)} beat / {sum(c == 0 for c in cl)} same / {sum(c < 0 for c in cl)} worse")
        a, b = [x for x in self.r if x[4] < split], [x for x in self.r if x[4] >= split]
        for h in (a, b):
            s += f" | {sum(x[0] for x in h)} of {len(h)} vs {sum(x[1] for x in h):.1f}" if h else " | -"
        return s


def plays():
    """Every graded single-leg board unit play -> (pick, leg, won, p no-vig close, decimal price, units, close pts)."""
    games = sd.load_games()
    clv = {}
    try:
        for r in json.load(open("data/sports/clv_record.json")).get("picks", []):
            clv[(r["date"], r["team"], r["market"])] = r.get("pts")
    except (OSError, ValueError):
        pass
    out = []
    for r in json.load(open("data/sports/picks.json")):
        if r.get("lean") or len(r.get("legs") or []) != 1 or r.get("status") not in ("won", "lost"):
            continue
        if r.get("kind") not in ("lock", "dog", "solo", "night", "play"):
            continue
        leg = r["legs"][0]
        u = r.get("units")
        if not u:
            continue
        g = games.get(leg.get("game_id")) or {}
        mk = leg.get("market", "ml")
        if mk == "ml":
            h, a = num(g.get("ml_home")), num(g.get("ml_away"))
            if not h or not a:
                continue
            ph, pa = 1 / dec(h), 1 / dec(a)
            p = ph / (ph + pa) if leg.get("side") == "home" else pa / (ph + pa)
        else:
            p = 0.5
        out.append((r, leg, r["status"] == "won", p, dec(leg["odds"]), float(u), clv.get((r["date"], leg.get("team"), mk))))
    return out


def s1():
    out = ["S1  OUR OWN MEN OUT AT THE POST - graded single-leg board unit plays by the men the stored leg lists out",
           "    (wins against the no-vig close - a spread side a coin; units at the posted price and size; halves before / from 11/10)"]
    C = defaultdict(Cell)
    for r, leg, won, p, d, u, c in plays():
        if "outs" not in leg and "opp_outs" not in leg:
            continue
        a, b = len(leg.get("outs") or []), len(leg.get("opp_outs") or [])
        k = "nobody of ours listed out" if a == 0 else "1-2 of ours out" if a <= 2 else "3+ of ours out"
        m = "ours more than theirs" if a > b else "theirs more than ours" if b > a else "level"
        lg = leg.get("league")
        for grp in ("all", lg if lg in ("nba", "nhl") else None, "moneyline dogs" if leg.get("market", "ml") == "ml" and leg["odds"] > 0 else None):
            if grp:
                C[(grp, k)].add(won, p, d, u, r["date"], c)
                C[(grp, m)].add(won, p, d, u, r["date"], c)
        if a >= 3:                                           # where the 3+ cell lives: the league, the kind of play
            C[("3+ of ours out, by league", str(lg))].add(won, p, d, u, r["date"], c)
            C[("3+ of ours out, by kind", str(r.get("kind")))].add(won, p, d, u, r["date"], c)
    for k in sorted(C):
        out.append(C[k].line(" / ".join(k)))
    txt = "\n".join(out)
    print(txt)
    open(os.path.join(OUT, "s1_our_own_men_out_at_the_post_out.txt"), "w").write(txt + "\n")
    return C


def s2():
    out = ["S2  THE ONLY PLAY ON THE BOARD - graded single-leg board unit plays by how many such plays the day carried"]
    C = defaultdict(Cell)
    P = plays()
    n = Counter(r["date"] for r, *_ in P)
    for r, leg, won, p, d, u, c in P:
        k = n[r["date"]]
        size = "the only play of its day" if k == 1 else "2 plays that day" if k == 2 else "3-4 plays" if k <= 4 else "5+ plays"
        C[("all", size)].add(won, p, d, u, r["date"], c)
        if r["date"] >= "2026-11-17":
            C[("since 11/17 (no leans, today's sizes)", size)].add(won, p, d, u, r["date"], c)
        C[("all", "a thin day (1-2 plays)" if k <= 2 else "a full day (3+)")].add(won, p, d, u, r["date"], c)
    for k in sorted(C):
        out.append(C[k].line(" / ".join(k)))
    txt = "\n".join(out)
    print(txt)
    open(os.path.join(OUT, "s2_the_only_play_on_the_board_out.txt"), "w").write(txt + "\n")
    return C


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    cells = {}
    if which in ("all", "s1"):
        cells.update({("s1",) + k: v for k, v in s1().items()})
    if which in ("all", "s2"):
        cells.update({("s2",) + k: v for k, v in s2().items()})
    if which == "all":
        n = CELLS[0]
        # the family bar: two-sided Bonferroni at 5% across every cell printed today
        lo, hi = 0.0, 8.0
        for _ in range(60):
            mid = (lo + hi) / 2
            if math.erfc(mid / math.sqrt(2)) * n > 0.05:
                lo = mid
            else:
                hi = mid
        best = sorted(((abs(v.z()), len(v.r), k) for k, v in cells.items() if len(v.r) >= 8), reverse=True)[:6]
        txt = [f"THE FAMILY: {n} cells read today. Counted against all of them a cell needs |z| {hi:.2f}.", "the biggest:"]
        txt += [f"  |z| {z:.2f} on {m} plays - {' / '.join(k)}" for z, m, k in best]
        print("\n".join(txt))
        open(os.path.join(OUT, "family_out.txt"), "w").write("\n".join(txt) + "\n")


if __name__ == "__main__":
    main()
