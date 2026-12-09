"""12/9 daily studies - the board check: the "cold-shooting dog lost -15% in Jan-Mar" reason. The study's cell is a DOG
in January-March (the 11/4 expert study - a tracker lead); the reason is written on the side across ANY cold-shooting
team in any month. Every posted leg that carries it: the month, whether the cold team was the dog, and whether it was
the leg's only named reason.
python results/studies/daily_1209/cold_reason.py"""
import json

TAIL = "cold-shooting dog lost"


def main():
    n = only = in_cell = 0
    for r in json.load(open("data/sports/picks.json")):
        for leg in r.get("legs", []):
            rs = leg.get("reasons") or []
            hit = [x for x in rs if TAIL in x]
            if not hit:
                continue
            n += 1
            month = str(leg.get("start", ""))[5:7]
            mkt = leg.get("market")
            # the cold team is the side ACROSS the leg: a dog when our moneyline is minus money / we lay points
            opp_dog = (leg.get("odds", 0) < 0) if mkt == "ml" else ((leg.get("line") or 0) < 0)
            cell = month in ("01", "02", "03") and opp_dog
            in_cell += cell
            only += len(rs) == 1
            print(r.get("date"), leg.get("team"), mkt, leg.get("odds"), leg.get("line"), "units", r.get("units"),
                  "| cold team the dog:", opp_dog, "| Jan-Mar:", month in ("01", "02", "03"), "| reasons:", len(rs),
                  "| kind", r.get("kind"), r.get("tier"), "lean" if r.get("lean") else "")
    print(f"\nposted legs carrying the reason: {n}; inside the study's cell (a dog, Jan-Mar): {in_cell}; "
          f"the leg's ONLY named reason: {only}")


if __name__ == "__main__":
    main()
