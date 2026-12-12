"""12/12 daily studies - the day's reads on OUR OWN posted plays (data no replay study could see - what is stored on
the posted legs). S1 / S2 (the futures board) are in s_futures.py.

S3  THE SAME TEAM AGAIN (today's Penguins +124 2u are the hockey Dog of the Day for the third time in eleven days:
    12/2 +114 2u, 12/10 +154 half a unit, 12/12). Never read: is a play on a team we already bet inside the last 7 days
    a different bet - and does it matter whether the earlier one won or lost?
S4  THE PUBLIC STAMP ON OUR OWN PLAYS (four of today's five legs carry public "fade" - the tickets are on the other
    side). The tracker reads the public on every game; nobody has read OUR plays by the stamp on the leg.
S5  THE WEIGHED READ UNDER THE PRICE (today's Penguins: the weighed read 43.3% against the 44.6% a +124 needs, the own
    read 47.7% over it - the hockey Dog's rule asks the own read and the score gate, not the weighed read). Moneyline
    board plays by whether the stored weighed read / the stored own read clears what the posted price needs.

S6  HOURS FROM THE POST TO THE START - a play that sits all day takes the day's news (the 11/30 Nuggets); one posted
    two hours before its game takes none. Never read on our own plays.
S7  OUR OWN PLAYS AT HOME AND ON THE ROAD - the live record by the floor (the replay's home-dog tilt is a known hole in
    football's old fit; live, by league, it has not been read).

Read-only, no network.   python results/studies/daily_1212/s_today.py"""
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


def s3():
    out = ["S3  THE SAME TEAM AGAIN - graded single-leg board unit plays by whether we had a play on that team in the 7 days before",
           "    (wins against the no-vig close - a spread side a coin; units at the posted price and size; halves before / from 11/10)"]
    C = defaultdict(Cell)
    P = sorted(plays(), key=lambda x: x[0]["date"])
    seen = defaultdict(list)                                 # (league, team) -> [(date, won)]
    import datetime as dt
    for r, leg, won, p, d, u, c in P:
        key = (leg.get("league"), leg.get("team"))
        day = dt.date.fromisoformat(r["date"])
        prior = [(x, w) for x, w in seen[key] if 0 < (day - dt.date.fromisoformat(x)).days <= 7]
        k = "first play on the team in 7 days" if not prior else "the same team again inside 7 days"
        lg = leg.get("league")
        for grp in ("all", lg if lg in ("nba", "nhl", "ncaab") else None):
            if grp:
                C[(grp, k)].add(won, p, d, u, r["date"], c)
                if prior:
                    C[(grp, "... and the last one " + ("WON" if prior[-1][1] else "LOST"))].add(won, p, d, u, r["date"], c)
        opp = (leg.get("league"), leg.get("opp"))
        ag = [(x, w) for x, w in seen[opp] if 0 < (day - dt.date.fromisoformat(x)).days <= 7]
        if ag:
            C[("all", "AGAINST a team we bet on inside 7 days")].add(won, p, d, u, r["date"], c)
        seen[key].append((r["date"], won))
    for k in sorted(C):
        out.append(C[k].line(" / ".join(k)))
    txt = "\n".join(out)
    print(txt)
    open(os.path.join(OUT, "s3_the_same_team_again_out.txt"), "w").write(txt + "\n")
    return C


def s4():
    out = ["S4  THE PUBLIC STAMP ON OUR OWN PLAYS - graded single-leg board unit plays by leg['public']",
           "    ('fade' = the tickets are on the other side, 'ride' = on ours, none = no split read)"]
    C = defaultdict(Cell)
    for r, leg, won, p, d, u, c in plays():
        k = {"fade": "the public is on the other side", "ride": "the public is on our side"}.get(leg.get("public"), "no split read")
        lg = leg.get("league")
        ml = leg.get("market", "ml") == "ml"
        for grp in ("all", lg if lg in ("nba", "nhl", "ncaab", "nfl", "ncaaf") else None,
                    "moneyline dogs" if ml and leg["odds"] > 0 else "moneyline favorites" if ml else "spread plays"):
            if grp:
                C[(grp, k)].add(won, p, d, u, r["date"], c)
    for k in sorted(C):
        out.append(C[k].line(" / ".join(k)))
    txt = "\n".join(out)
    print(txt)
    open(os.path.join(OUT, "s4_the_public_stamp_on_our_own_plays_out.txt"), "w").write(txt + "\n")
    return C


def s5():
    out = ["S5  THE WEIGHED READ UNDER THE PRICE - graded single-leg MONEYLINE board unit plays by whether the stored weighed",
           "    read (leg['p']) and the stored own read (leg['raw_own']) clear what the posted price needs (1 / decimal)"]
    C = defaultdict(Cell)
    for r, leg, won, p, d, u, c in plays():
        if leg.get("market", "ml") != "ml" or leg.get("p") is None:
            continue
        need = 1 / d
        w_ok = leg["p"] >= need
        o = leg.get("raw_own")
        o_ok = None if o is None else o >= need
        k = "the weighed read clears the price" if w_ok else "the weighed read is UNDER the price"
        lg = leg.get("league")
        kinds = ("all", "dogs" if leg["odds"] > 0 else "favorites", lg if lg in ("nba", "nhl") else None,
                 "the Dog of the Day" if r.get("kind") == "dog" else None,
                 "hockey Dog of the Day" if r.get("kind") == "dog" and lg == "nhl" else None)
        for grp in kinds:
            if grp:
                C[(grp, k)].add(won, p, d, u, r["date"], c)
                if o_ok is not None:
                    C[(grp, ("weighed over" if w_ok else "weighed UNDER") + " / " + ("own over" if o_ok else "own UNDER"))].add(
                        won, p, d, u, r["date"], c)
    for k in sorted(C):
        out.append(C[k].line(" / ".join(k)))
    txt = "\n".join(out)
    print(txt)
    open(os.path.join(OUT, "s5_the_weighed_read_under_the_price_out.txt"), "w").write(txt + "\n")
    return C


def s6():
    out = ["S6  HOURS FROM THE POST TO THE START - graded single-leg board unit plays by how long the play sat before its game",
           "    (pick['posted'] -> leg['start']; today's Tarleton St posted 2 hours before its tip, the Magic 8.5 hours)"]
    C = defaultdict(Cell)
    import datetime as dt
    for r, leg, won, p, d, u, c in plays():
        try:
            a = dt.datetime.strptime(r["posted"][:16], "%Y-%m-%dT%H:%M")
            b = dt.datetime.strptime(leg["start"][:16], "%Y-%m-%dT%H:%M")
        except (KeyError, ValueError, TypeError):
            continue
        h = (b - a).total_seconds() / 3600
        k = "under 3 hours" if h < 3 else "3-6 hours" if h < 6 else "6-9 hours" if h < 9 else "9+ hours"
        lg = leg.get("league")
        for grp in ("all", lg if lg in ("nba", "nhl", "ncaab") else None):
            if grp:
                C[(grp, k)].add(won, p, d, u, r["date"], c)
    for k in sorted(C):
        out.append(C[k].line(" / ".join(k)))
    txt = "\n".join(out)
    print(txt)
    open(os.path.join(OUT, "s6_hours_from_the_post_to_the_start_out.txt"), "w").write(txt + "\n")
    return C


def s7():
    out = ["S7  OUR OWN PLAYS AT HOME AND ON THE ROAD - graded single-leg board unit plays by leg['home'] (today: two road",
           "    dogs, two road spread sides, one home spread side); a neutral floor is left out when the leg says so"]
    C = defaultdict(Cell)
    for r, leg, won, p, d, u, c in plays():
        if leg.get("neutral") or leg.get("home") is None:
            continue
        ml = leg.get("market", "ml") == "ml"
        kind = ("dog" if leg["odds"] > 0 else "favorite") if ml else "spread side"
        k = ("home " if leg["home"] else "road ") + kind
        lg = leg.get("league")
        for grp in ("all", lg if lg in ("nba", "nhl", "ncaab", "ncaaf", "nfl") else None):
            if grp:
                C[(grp, k)].add(won, p, d, u, r["date"], c)
    for k in sorted(C):
        out.append(C[k].line(" / ".join(k)))
    txt = "\n".join(out)
    print(txt)
    open(os.path.join(OUT, "s7_our_own_plays_at_home_and_on_the_road_out.txt"), "w").write(txt + "\n")
    return C


FUTURES_CELLS = 93                                           # s_futures.py's count (S1 / S2), read the same day


def main():
    cells = {}
    for name, f in (("s3", s3), ("s4", s4), ("s5", s5), ("s6", s6), ("s7", s7)):
        cells.update({(name,) + k: v for k, v in f().items()})
    n = CELLS[0] + FUTURES_CELLS
    lo, hi = 0.0, 8.0                                        # the family bar: two-sided Bonferroni at 5% across every cell
    for _ in range(60):
        mid = (lo + hi) / 2
        if math.erfc(mid / math.sqrt(2)) * n > 0.05:
            lo = mid
        else:
            hi = mid
    best = sorted(((abs(v.z()), len(v.r), k) for k, v in cells.items() if len(v.r) >= 8), reverse=True)[:8]
    txt = [f"THE FAMILY: {n} cells read today ({CELLS[0]} here + {FUTURES_CELLS} on the futures board). Counted against all of them a cell needs |z| {hi:.2f}.",
           "the biggest here (the futures board's biggest: |z| 2.38 on 335 - this season's hockey dogs at the open, the BASE):"]
    txt += [f"  |z| {z:.2f} on {m} plays - {' / '.join(k)}" for z, m, k in best]
    print("\n".join(txt))
    open(os.path.join(OUT, "family_out.txt"), "w").write("\n".join(txt) + "\n")


if __name__ == "__main__":
    main()
