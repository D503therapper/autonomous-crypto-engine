"""12/21 daily studies S1 - THE PRICE ON THE WRONG TEAM. Yesterday's FAU +187 sat on a game ESPN re-listed (the
prices stayed in their slots), and FAU's 12/12 game against VCU shows the same fingerprint in our own line tape: the
home slot read +419 all morning and -596 from 15:27 UTC. How often does a game's price jump from one team to the other
in the tape (this season - the tape starts 2026-11), which look was right (a plain walk-forward rating off the scores,
nothing else), and how many FINAL files carry a close on the wrong team?
python results/studies/daily_1221/s1_relist.py > results/studies/daily_1221/s1_relist_out.txt"""
import glob
import json
import math
import os
import sys
from collections import defaultdict

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402

FLIP = 0.20          # a "jump": the home slot's no-vig win chance moves this much between two looks in a row


def dec(o):
    return 1 + (o / 100 if o > 0 else 100 / -o)


def nv(h, a):
    try:
        ph, pa = 1 / dec(float(h)), 1 / dec(float(a))
        return ph / (ph + pa)
    except (TypeError, ValueError, ZeroDivisionError):
        return None


def tape():
    out = defaultdict(list)
    for f in sorted(glob.glob("data/sports/line_history/*.jsonl")):
        for ln in open(f):
            try:
                r = json.loads(ln)
            except ValueError:
                continue
            if r.get("t") and r.get("s") and r["t"] < r["s"]:
                p = nv(r.get("h"), r.get("a"))
                if p is not None:
                    out[r["g"]].append((r["t"], p, r.get("h"), r.get("a")))
    for v in out.values():
        v.sort()
    return out


def elo(games, lg, k=20.0, hfa=60.0):
    """{gid: the home team's win chance by a plain walk-forward rating BEFORE the game} (scores only)."""
    r, out = {}, {}
    fin = sorted((g for g in games.values() if g.get("league") == lg and g.get("status") == "final"), key=lambda g: g["start"])
    for g in fin:
        try:
            m = float(g["home_score"]) - float(g["away_score"])
        except (TypeError, ValueError):
            continue
        rh, ra = r.get(g["home"], 1500.0), r.get(g["away"], 1500.0)
        pe = 1 / (1 + 10 ** (-((rh - ra) + (0 if str(g.get("neutral")) == "1" else hfa)) / 400))
        out[g["id"]] = pe
        d = k * math.log(abs(m) + 1) * ((1.0 if m > 0 else 0.0 if m < 0 else 0.5) - pe)
        r[g["home"]], r[g["away"]] = rh + d, ra - d
    return out


def main():
    T = tape()
    for lg in ("ncaab", "nba", "nhl", "nfl", "ncaaf"):
        games = sd.load_games(lg)
        games = games if isinstance(games, dict) else {g["id"]: g for g in games}
        E = elo(games, lg)
        n = flips = neutral_n = neutral_f = 0
        first_right = last_right = cant = 0
        wrong_close = []
        for gid, rows in T.items():
            g = games.get(gid)
            if not g or g.get("league") != lg or g.get("status") != "final" or len(rows) < 2:
                continue
            n += 1
            neu = str(g.get("neutral")) == "1"
            neutral_n += neu
            jump = [(a, b) for a, b in zip(rows, rows[1:]) if abs(a[1] - b[1]) >= FLIP and (a[1] - 0.5) * (b[1] - 0.5) < 0]
            if not jump:
                continue
            flips += 1
            neutral_f += neu
            a, b = jump[-1]
            e = E.get(gid)
            # which look does the rating back? (the home slot's chance before / after the jump against the rating's)
            if e is None or abs(e - 0.5) < 0.05:
                cant += 1
                side = "can't say"
            elif (a[1] - 0.5) * (e - 0.5) > 0:
                first_right += 1
                side = "the FIRST look fits the rating"
                wrong_close.append(gid)
            else:
                last_right += 1
                side = "the LAST look fits the rating"
            print(f"  {lg} {gid} {g['start'][:10]} {g['away_name']} @ {g['home_name']}{' (neutral)' if neu else ''}: home slot "
                  f"{a[2]} -> {b[2]} at {b[0][5:16]} | rating has the home team {e if e is None else round(e, 2)} | {side} | "
                  f"final {g.get('away_score')}-{g.get('home_score')}")
        print(f"== {lg}: {n} finished games on the tape, {flips} with the price jumping from one team to the other "
              f"({neutral_f} of them on a neutral floor; {neutral_n} neutral games in all) - the first look fits the rating "
              f"{first_right}, the last look {last_right}, can't say {cant}")
        print(f"   FINAL FILES WITH A CLOSE THE RATING SAYS IS ON THE WRONG TEAM: {len(wrong_close)}")


if __name__ == "__main__":
    main()


def logged():
    """The re-listings the run log still holds where the prices STAYED IN THEIR SLOTS (the tape can't see these - it
    has no team names): which listing does the rating back?"""
    import re
    print("== the run log's 'RE-LISTED ... STAYED' lines against the rating")
    seen = set()
    for ln in open("data/sports/run.log"):
        m = re.search(r"STAYED IN THEIR SLOTS.*?: (.+?) @ (.+?) \((\w+):(\d+)\) - was (.+?) (-?\d+) @ (.+?) (-?\d+), now", ln)
        if not m or m.group(4) in seen:
            continue
        seen.add(m.group(4))
        lg, gid = m.group(3), f"{m.group(3)}:{m.group(4)}"
        games = sd.load_games(lg)
        games = games if isinstance(games, dict) else {g["id"]: g for g in games}
        g = games.get(gid) or {}
        E = elo(games, lg)
        was_away, pa, was_home, ph = m.group(5), int(m.group(6)), m.group(7), int(m.group(8))
        first_home_p = nv(ph, pa)                             # the FIRST listing: was_home held the home slot's price
        e = E.get(gid)                                        # the rating's chance for TODAY's home team (= was_away)
        if e is None:                                         # not played yet: rate it off the games so far
            r = {}
            for x in sorted((x for x in games.values() if x.get("status") == "final"), key=lambda x: x["start"]):
                pass
        say = "no rating"
        if e is not None:
            first_says_now_home = 1 - first_home_p            # the first pairing's chance for the team that is home now
            now_says_now_home = first_home_p                  # the slot price stayed: today's home team holds it
            say = ("the FIRST pairing fits the rating" if abs(first_says_now_home - e) < abs(now_says_now_home - e)
                   else "the pairing in the file NOW fits the rating")
        print(f"  {gid} {m.group(1)} @ {m.group(2)}: first {was_home} {ph} / {was_away} {pa}; the file now gives {was_away} {ph} | "
              f"rating has {g.get('home_name')} {e if e is None else round(e, 2)} | {say} | final {g.get('away_score')}-{g.get('home_score')}")


if __name__ == "__main__":
    logged()
