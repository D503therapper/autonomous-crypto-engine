"""12/28 - THE WEEKLY SIZING + EDGES REVIEW - S2: LIVE AGAINST THE REPLAY, cell by cell (picks.json, read only).
For each cell the replay's flat ROI at the close (units_1228/u6_board.out "THE TIERS AFTER" - the board the 12/29 sizes
build, every rig; the stack from weekly_1221/s5) turns each live price into the win chance the replay says that play has:
p = (1 + ROI) / decimal price. z_price = live wins against the prices' own break-even; z_replay = against the replay's
rate. LUCK = inside two standard errors of the replay; a REAL GAP = outside two AND under the price.
Usage: python results/studies/weekly_1228/s2_drift.py > results/studies/weekly_1228/s2_drift.out"""
import json, math, os
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
P = [p for p in json.load(open(os.path.join(REPO, "data", "sports", "picks.json")))
     if not p.get("lean") and p.get("status") in ("won", "lost") and p.get("units") and len(p.get("legs") or []) == 1 and p["date"] >= "2026-10-25"]


def L(p):
    return p["legs"][0]


def lg(p):
    return L(p).get("league")


def o(p):
    return L(p).get("odds") or 0


def ml(p):
    return (L(p).get("market") or "ml") == "ml"


def is_floor(p):
    return bool(p.get("floor"))


def hk_dog(p):       # the hockey Dog of the Day / the 💎, not through the fallback
    return lg(p) == "nhl" and p.get("kind") == "dog" and not p.get("dog_play") and not is_floor(p)


CELLS = [
    # name, test, the replay's flat ROI (%), where it is from
    ("½u tier (the size posted)", lambda p: p["units"] < 0.75 and ml(p), 3.7, "u6 tier 0.5u"),
    ("1u tier (the size posted)", lambda p: 0.75 <= p["units"] < 1.75 and ml(p), 15.1, "u6 tier 1u"),
    ("2u tier (the size posted)", lambda p: 1.75 <= p["units"] < 2.75, 18.2, "u6 tier 2u"),
    ("hockey Dog of the Day +100..+150", lambda p: hk_dog(p) and o(p) <= 150, 13.1, "nhl Dog +100..+150"),
    ("hockey Dog of the Day +151..+350", lambda p: hk_dog(p) and o(p) > 150, 6.7, "nhl Dog +151..+350"),
    ("hockey runner-up +100..+150", lambda p: lg(p) == "nhl" and p.get("dog_play") and o(p) <= 150, 22.6, "nhl runner-up"),
    ("hockey favorite value play", lambda p: lg(p) == "nhl" and p.get("kind") == "play" and o(p) < 0 and not is_floor(p), 12.9, "nhl fav value play"),
    ("hockey floor", lambda p: lg(p) == "nhl" and is_floor(p), 1.3, "nhl floor"),
    ("💎 hockey max play", lambda p: bool(p.get("max_play")), 23.6, "nhl 💎"),
    ("💎 college hoops max play", lambda p: bool(p.get("ncaab_max")), 19.1, "cbb 💎"),
    ("college hoops dog slot", lambda p: bool(p.get("ncaab_play")) and o(p) > 0, 27.0, "cbb slot dog"),
    ("NBA floor", lambda p: bool((p.get("floor") or {}).get("nba")), 3.3, "rebuild: the NBA floor, the 3..4 dogs in"),
    ("NBA dogs, every kind", lambda p: lg(p) == "nba" and o(p) > 0 and ml(p), 8.2, "winners: the day's best NBA dog 0+"),
    ("NBA favorite play", lambda p: bool(p.get("nba_fav")), 11.4, "nba favorite play"),
    ("NFL, every moneyline unit play", lambda p: lg(p) == "nfl" and ml(p), 7.8, "u6 the NFL board"),
    ("NFL Lock", lambda p: lg(p) == "nfl" and p.get("kind") in ("lock", "solo") and ml(p), -8.1, "nfl Lock"),
    ("college football, every moneyline unit play", lambda p: lg(p) == "ncaaf" and ml(p), 16.4, "u6 the college football board"),
    ("dogs +200..+350, every sport", lambda p: ml(p) and o(p) >= 200, 3.7, "the ½u tier (the 12/22 cap's size)"),
    ("college hoops spread stack (cover %)", lambda p: bool(p.get("stack_play")), 8.6, "weekly_1221 s5: 56.9% at its juice"),
    ("the ⭐ (11/4 on)", lambda p: bool(p.get("best")), 13.0, "best_1122: +13% flat"),
]
print(f"{'cell':46s} {'live':>8s} {'units':>18s} {'flat':>7s} | {'price expects':>13s} {'z':>6s} | {'replay':>7s} {'expects':>8s} {'z':>6s} | read")
for nm, fn, roi, src in CELLS:
    rs = [p for p in P if fn(p)]
    if not rs:
        continue
    n = len(rs); w = sum(p["status"] == "won" for p in rs)
    net = sum(p["units"] * (p["dec"] - 1) if p["status"] == "won" else -p["units"] for p in rs); risk = sum(p["units"] for p in rs)
    fl = 100 * sum((p["dec"] - 1) if p["status"] == "won" else -1 for p in rs) / n
    q = [1 / p["dec"] for p in rs]
    zp = (w - sum(q)) / math.sqrt(sum(x * (1 - x) for x in q))
    qr = [min(0.95, (1 + roi / 100) / p["dec"]) for p in rs]
    zr = (w - sum(qr)) / math.sqrt(sum(x * (1 - x) for x in qr))
    read = "LUCK (inside two)" if abs(zr) < 2 else ("A REAL GAP - under the replay AND the price" if zr < 0 and zp < -1 else "under the replay, at the price" if zr < 0 else "over the replay")
    print(f"{nm:46s} {w:3d}-{n - w:<4d} {net:+6.1f}u on {risk:5.1f}u {fl:+6.1f}% | {sum(q):13.1f} {zp:+6.2f} | {roi:+6.1f}% {sum(qr):8.1f} {zr:+6.2f} | {read}   [{src}]")
