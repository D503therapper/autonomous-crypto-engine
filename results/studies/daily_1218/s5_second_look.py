"""12/18 daily studies S5 - THE SECOND LOOK AS A READ (new data: every posted price since 11/23 carries a second
source's number, sports_verify -> leg["price_2nd"]). Asked by today's Drake +3.5 (no second source lists the game):
does a play do worse when the second source had a WORSE number than ours (we took the best of two), a BETTER one, or
none at all? Graded unit plays only, moneylines by cents, flat a unit. A count on four weeks - said as one.
python results/studies/daily_1218/s5_second_look.py"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def dec(o):
    return 1 + (o / 100 if o > 0 else 100 / -o)


def main():
    out = []
    cells = {}
    for p in json.load(open("data/sports/picks.json")):
        if p.get("status") not in ("won", "lost"):
            continue
        leg = p["legs"][0]
        s = leg.get("price_2nd")
        if not s:
            continue
        o, o2 = leg.get("odds"), s.get("odds")
        if o2 is None:
            k = "no second source lists the game"
        else:
            d = dec(o) - dec(o2)
            k = "ours better by 3c+ on the dollar" if d >= 0.03 else "theirs better by 3c+" if d <= -0.03 else "the same number (inside 3c)"
        k = ("ML: " if leg.get("market") == "ml" else "spread / total: ") + k
        c = cells.setdefault(k, [0, 0, 0.0])
        c[0] += p["status"] == "won"
        c[1] += p["status"] == "lost"
        c[2] += (dec(o) - 1) if p["status"] == "won" else -1.0
    for k in sorted(cells):
        w, l, net = cells[k]
        out.append(f"{k:52s} {w:3d}-{l:<3d} {net:+6.2f} flat on {w + l}")
    print("\n".join(out))
    open(os.path.join(HERE, "s5_the_second_look_as_a_read_out.txt"), "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
