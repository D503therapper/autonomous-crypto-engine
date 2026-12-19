"""12/19 daily studies - S3: DOES A SHORT CARD LOSE MORE? (today's Lindenwood +206 card: 4 fact lines, "the engine
holds no more facts for this side ... or a side with little going for it but the price"). A live count - every graded
unit play since 11/22 (the floor era: 6 fact lines on a unit play) by the fact lines its stored card holds; wins
against what the posted price expected (the vig in). Not a replay - the cards are not replayable.
python results/studies/daily_1219/s3_short_cards.py > results/studies/daily_1219/s3_short_cards_out.txt"""
import json
import math


def dec(o):
    return 1 + (o / 100 if o > 0 else 100 / -o)


def main():
    rows = []
    for pk in json.load(open("data/sports/picks.json")):
        if pk.get("date", "") < "2026-11-22" or pk.get("status") not in ("won", "lost") or pk.get("lean") or len(pk.get("legs") or []) != 1:
            continue
        leg = pk["legs"][0]
        bd = [x for x in leg.get("breakdown") or [] if isinstance(x, str)]
        facts = [x for x in bd if not x.startswith(("✅", "🔄", "⚠️", "🚑"))]
        o = leg.get("odds")
        if not o or not bd:
            continue
        rows.append({"n": len(facts), "won": pk["status"] == "won", "p": 1 / dec(o), "o": o, "u": pk.get("units") or 0.5,
                     "ml": leg.get("market") == "ml", "lg": leg.get("league")})

    def line(name, rs):
        if not rs:
            print(f"  {name:<44} -")
            return
        w, ex = sum(r["won"] for r in rs), sum(r["p"] for r in rs)
        var = sum(r["p"] * (1 - r["p"]) for r in rs)
        pu = sum(r["u"] * ((dec(r["o"]) - 1) if r["won"] else -1) for r in rs)
        print(f"  {name:<44} {w}-{len(rs) - w}  the prices expected {ex:.1f} wins (z {(w - ex) / math.sqrt(var):+.2f})  {pu:+.1f}u")
    print(f"graded unit plays 11/22 -> 12/18 with a stored card: {len(rows)}")
    line("every one", rows)
    line("5 fact lines or fewer (under the floor)", [r for r in rows if r["n"] <= 5])
    line("  4 or fewer", [r for r in rows if r["n"] <= 4])
    line("6 or more (at the floor)", [r for r in rows if r["n"] >= 6])
    line("  8 or more", [r for r in rows if r["n"] >= 8])
    for lg in ("ncaab", "nhl", "nba", "nfl", "ncaaf"):
        line(f"{lg}: under the floor", [r for r in rows if r["lg"] == lg and r["n"] <= 5])
        line(f"{lg}: at the floor", [r for r in rows if r["lg"] == lg and r["n"] >= 6])
    line("moneyline dogs, under the floor", [r for r in rows if r["ml"] and r["o"] >= 100 and r["n"] <= 5])
    line("moneyline dogs, at the floor", [r for r in rows if r["ml"] and r["o"] >= 100 and r["n"] >= 6])


if __name__ == "__main__":
    main()
