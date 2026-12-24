"""12/24 daily studies - the NBA floor's 19 live plays against the close (the pick journal): the number we paid, where
it closed, home / road, the result. A live table for its judge at 20 - not a study.
python results/studies/daily_1224/floor_live.py"""
import json


def imp(o):
    return 100 / (o + 100) if o > 0 else -o / (-o + 100)


def main():
    picks = json.load(open("data/sports/picks.json"))
    j = {(r.get("date"), r.get("team")): r for r in json.load(open("data/sports/pick_journal.json"))}
    w = n = longer = shorter = 0
    exp = 0.0
    hw = hl = rw = rl = 0
    for p in picks:
        if not (isinstance(p.get("floor"), dict) and p["floor"].get("nba")) or p.get("status") not in ("won", "lost"):
            continue
        leg = p["legs"][0]
        r = j.get((p["date"], leg["team"]), {})
        cl = r.get("close")
        n += 1
        won = p["status"] == "won"
        w += won
        if leg.get("home"):
            hw, hl = hw + won, hl + (not won)
        else:
            rw, rl = rw + won, rl + (not won)
        if cl is not None:
            longer += cl > leg["odds"]
            shorter += cl < leg["odds"]
            exp += imp(cl) / 1.045
        print(f"{p['date']} {leg['team']:14s} {'home' if leg.get('home') else 'road'} paid {leg['odds']:+4d} closed "
              f"{('%+d' % cl) if cl is not None else '   ?'} score {p['floor'].get('dog_score')} {p['status']}")
    print(f"\n{w}-{n - w} | the close LONGER than we paid (the price ran from us) {longer}, shorter {shorter} | "
          f"the closes expected about {exp:.1f} wins | at home {hw}-{hl}, on the road {rw}-{rl}")


if __name__ == "__main__":
    main()
