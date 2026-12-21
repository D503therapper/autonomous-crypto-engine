"""12/21 daily studies S1b - did WE ever post on a game whose price later jumped from one team to the other on the
tape (s1_relist.py), or whose side moved (sports.sync_sides -> side_moved)? Every board pick and early play.
python results/studies/daily_1221/s1b_picks_on_jumps.py > results/studies/daily_1221/s1b_picks_on_jumps_out.txt"""
import json
import sys

sys.path.insert(0, "results/studies/daily_1221")
sys.path.insert(0, ".")
import s1_relist as R  # noqa: E402


def main():
    T = R.tape()
    jumps = {}
    for gid, rows in T.items():
        j = [(a, b) for a, b in zip(rows, rows[1:]) if abs(a[1] - b[1]) >= R.FLIP and (a[1] - 0.5) * (b[1] - 0.5) < 0]
        if j:
            jumps[gid] = j[-1]
    print(f"{len(jumps)} games on the tape with a jump (every league, finished or not)")
    legs = []
    for pk in json.load(open("data/sports/picks.json")):
        for leg in pk.get("legs") or []:
            legs.append((pk.get("date"), pk.get("kind"), pk.get("posted"), pk.get("status"), leg))
    for p in json.load(open("data/sports/early.json")).get("picks", []):
        legs.append((str(p.get("start"))[:10], "early:" + str(p.get("spot")), p.get("posted"), p.get("result"), p))
    n = 0
    for day, kind, posted, status, leg in legs:
        gid = leg.get("game_id")
        if gid in jumps or leg.get("side_moved"):
            n += 1
            a, b = jumps.get(gid, ((None, None, None, None),) * 2)
            when = "BEFORE the jump" if (b[0] and posted and posted < b[0]) else "after the jump" if b[0] else "no jump on the tape (the teams turned, the prices stayed)"
            print(f"  {day} {kind} {leg.get('team')} {leg.get('odds')} {leg.get('line') or ''} posted {posted} {status} | "
                  f"side_moved {leg.get('side_moved')} | home slot {a[2]} -> {b[2]} at {b[0]} | posted {when}")
    print(f"{n} of {len(legs)} picks / early plays sit on such a game")


if __name__ == "__main__":
    main()
