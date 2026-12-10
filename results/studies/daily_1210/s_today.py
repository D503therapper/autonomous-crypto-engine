"""12/10 daily studies - the day's NEW reads. The well of conventional questions is dry (12/8, 12/9); both reads below
come off today's own board and use data no earlier study could see - the cards and the named reasons stored on the
posted legs.

S1  THE SHORT CARD (today's Vermont +4.5: 2 fact lines, the floor is 6, and the files truly hold nothing more for that
    side). Is a play whose card cannot find its facts a worse bet? Every graded single-leg board unit play: the fact
    lines the page counts on its stored card (sports_breakdown_v24.counted) - under the floor of 6 / at it; 3 or fewer;
    moneyline and spread apart; the cards the sell writer wrote (11/22 on) apart. Wins against the no-vig close
    (a spread side: a coin), the units, the close.
S2  THE PLAY THAT STANDS ON THE LINE MOVE ALONE (today's Penguins +154 and Mammoth -142: the one named reason on each
    leg is "sharp money moving this way" - the price has come 8+ points of win chance from the open). A named reason
    is what the floor, the value plays and good() ask a side for; a move is already the price. Every graded board
    unit play by its named reasons: the move the ONLY reason / the move beside another reason / no move reason; the
    score-only dogs ("the dog score backs it") apart; and how many reasons a leg carries (1 / 2 / 3+).

Read-only, no network.   python results/studies/daily_1210/s_today.py [s1|s2]"""
import json
import math
import os
import sys
from collections import defaultdict

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd            # noqa: E402
import sports_breakdown_v24 as bd   # noqa: E402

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
    out = ["S1  THE SHORT CARD - graded single-leg board unit plays by the fact lines on the stored card (the floor is 6)",
           "    (wins against the no-vig close - a spread side a coin; units at the posted price and size; halves before / from 11/10)"]
    C = defaultdict(Cell)
    n_no = 0
    for r, leg, won, p, d, u, c in plays():
        lines = leg.get("breakdown") or []
        if not lines:
            n_no += 1
            continue
        try:
            k = bd.counted(lines, leg)
        except Exception:                                    # noqa: BLE001
            continue
        mk = "spread / total" if leg.get("market", "ml") != "ml" else "moneyline"
        size = "under the floor (5 or fewer)" if k < 6 else "at the floor (6+)"
        for era in ("every card", "the sell writer's cards (11/22 on)" if r["date"] >= "2026-11-22" else None):
            if not era:
                continue
            C[(era, "all", size)].add(won, p, d, u, r["date"], c)
            C[(era, mk, size)].add(won, p, d, u, r["date"], c)
            if k <= 3:
                C[(era, "all", "3 fact lines or fewer")].add(won, p, d, u, r["date"], c)
            if k >= 8:
                C[(era, "all", "8+ fact lines")].add(won, p, d, u, r["date"], c)
    out.append(f"    (graded plays with no stored card: {n_no})")
    for k in sorted(C):
        out.append(C[k].line(" / ".join(k)))
    txt = "\n".join(out)
    print(txt)
    open(os.path.join(OUT, "s1_the_short_card_out.txt"), "w").write(txt + "\n")
    return C


def s2():
    out = ["S2  THE PLAY THAT STANDS ON THE LINE MOVE ALONE - graded single-leg board unit plays by the named reasons on the leg"]
    C = defaultdict(Cell)
    for r, leg, won, p, d, u, c in plays():
        rs = [str(x) for x in (leg.get("reasons") or [])]
        score_only = [x for x in rs if "dog score backs it" in x or "the dog read is" in x]
        other = [x for x in rs if x != MOVE]
        if MOVE in rs and not other:
            k = "the line move is the ONLY named reason"
        elif MOVE in rs:
            k = "the line move beside another reason"
        elif not rs:
            k = "no named reason on the leg"
        else:
            k = "named reasons, no line move"
        mk = "spread / total" if leg.get("market", "ml") != "ml" else "moneyline"
        C[("all", k)].add(won, p, d, u, r["date"], c)
        C[(mk, k)].add(won, p, d, u, r["date"], c)
        if leg.get("league") == "nhl":
            C[("hockey", k)].add(won, p, d, u, r["date"], c)
        if rs:
            C[("all", f"{min(len(rs), 3)}{'+' if len(rs) >= 3 else ''} named reason{'s' if len(rs) != 1 else ''}")].add(won, p, d, u, r["date"], c)
        if score_only and len(rs) == len(score_only):
            C[("all", "the score / the read is the only named reason")].add(won, p, d, u, r["date"], c)
    for k in sorted(C):
        out.append(C[k].line(" / ".join(k)))
    txt = "\n".join(out)
    print(txt)
    open(os.path.join(OUT, "s2_the_play_that_stands_on_the_line_move_alone_out.txt"), "w").write(txt + "\n")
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
