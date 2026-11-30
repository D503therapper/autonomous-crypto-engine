"""11/30 weekly review - THE RE-LISTED GAME: ESPN turns a neutral-site game's teams round (home <-> away) after we first
store it. Two repo snapshots of the game files (an older one extracted to a folder, and today's) are compared: every
game whose home / away ids are swapped between them, with the moneyline each snapshot holds for each TEAM.
  "the price followed the team"  - the same team is the favorite in both snapshots (the feed turned the odds with the teams)
  "THE PRICE STAYED IN ITS SLOT" - the favorite's price now sits on the other TEAM: one of the two listings has the
                                   prices on the wrong teams (the file can't say which; the engine read the first one live
                                   and the replays / the close record read the last one).
Usage: python results/studies/weekly_1130/relist.py <older snapshot's repo dir> [<newer repo dir>] > relist.out
(the older snapshot: git archive <commit> data/sports | tar -x -C <dir>; never committed)"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))


def load(root):
    cwd = os.getcwd()
    os.chdir(root)
    for m in [k for k in sys.modules if k.startswith("sports")]:
        del sys.modules[m]
    sys.path.insert(0, root)
    try:
        import sports_data as sd
        g = sd.load_games()
        return {x["id"]: x for x in (g.values() if isinstance(g, dict) else g)}
    finally:
        sys.path.remove(root)
        os.chdir(cwd)


def ml(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return None


old = load(os.path.abspath(sys.argv[1]))
new = load(os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else REPO)
n = {"relisted": 0, "followed": 0, "stayed": 0, "no price": 0}
by_lg = {}
for gid, a in sorted(old.items(), key=lambda kv: kv[1].get("start") or ""):
    b = new.get(gid)
    if not b or str(a.get("home")) != str(b.get("away")) or str(a.get("away")) != str(b.get("home")):
        continue
    n["relisted"] += 1
    by_lg[a.get("league")] = by_lg.get(a.get("league"), 0) + 1
    ah, aa, bh, ba = ml(a.get("ml_home")), ml(a.get("ml_away")), ml(b.get("ml_home")), ml(b.get("ml_away"))
    if None in (ah, aa, bh, ba):
        n["no price"] += 1
        tag = "no price in one of them"
    else:
        # the team that was home in the old listing: its price then (ah) and now (ba)
        same_fav = (ah < aa) == (ba < bh)
        tag = "the price followed the team" if same_fav else "THE PRICE STAYED IN ITS SLOT"
        n["followed" if same_fav else "stayed"] += 1
    print(f"{(a.get('start') or '')[:16]} {gid:18s} neutral {a.get('neutral') or '-':1s} | then: {a.get('home_name')} {a.get('ml_home') or '-'} (home) / "
          f"{a.get('away_name')} {a.get('ml_away') or '-'} | now: {b.get('home_name')} {b.get('ml_home') or '-'} (home) / {b.get('away_name')} "
          f"{b.get('ml_away') or '-'} | open then {a.get('ml_home_open') or '-'}/{a.get('ml_away_open') or '-'} now {b.get('ml_home_open') or '-'}/"
          f"{b.get('ml_away_open') or '-'} | final {b.get('home_score')}-{b.get('away_score')} | {tag}")
print(f"\n{n['relisted']} games re-listed between the two snapshots ({by_lg}): the price followed the team {n['followed']}, "
      f"THE PRICE STAYED IN ITS SLOT {n['stayed']}, no price to compare {n['no price']}")
