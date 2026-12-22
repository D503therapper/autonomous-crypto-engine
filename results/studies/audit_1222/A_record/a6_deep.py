"""PART A / 6 - THE BIGGEST CELLS TAKEN APART: the plays the raw own read loved (6c+ over the price), the long dogs
(+200..+350), the home dogs, college football, the NBA, and the close by kind (the sharpness table, 10+ closes).
   python a6_deep.py > a6_deep.out"""
from collections import defaultdict
import arec as lib

rows = [r for r in lib.load() if r["date"] >= lib.FROM]
board = [r for r in rows if r["src"] == "board"]


def tab(title, rs, key, minn=1, pad=50):
    print(f" -- {title}")
    by = defaultdict(list)
    for r in rs:
        by[key(r)].append(r)
    for k, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
        if len(v) >= minn and k is not None:
            print(lib.fmt(str(k), v, pad))


def names(rs):
    for r in sorted(rs, key=lambda r: r["date"]):
        c = "" if r["clv_pts"] is None else f" close {r['clv_pts']:+.1f}"
        e = "" if r["edge_own"] is None else f" own {100 * r['edge_own']:+.0f}c"
        print(f"      {r['date']} {str(r['team'])[:20]:20s} {r['odds']:+5d} {r['u']:g}u {r['res']:4s} {'home' if r['home'] else 'road'}{' (n)' if r['neutral'] else ''} {r['kind']}{e}{c}")


ml = [r for r in board if r["market"] == "ml" and r["edge_own"] is not None]
print("=" * 120 + "\n1. THE RAW OWN READ: board moneylines by how far the engine's OWN read sat over the price\n" + "=" * 120)
big = [r for r in ml if r["edge_own"] >= 0.06]
print(lib.fmt("own read 6c+ over the price", big, 50))
tab("by kind", big, lambda r: r["kind"])
tab("by sport", big, lambda r: r["lg"])
tab("home / road", big, lambda r: "neutral" if r["neutral"] else "home" if r["home"] else "road")
tab("before / from 11/13 (the football gap play paused, the honest dials in)", big, lambda r: "to 11/12" if r["date"] < "2026-11-13" else "11/13 on")
tab("December", [r for r in big if r["date"] >= lib.DEC], lambda r: r["kind"])
names(big)
print(" -- the same cut on EVERYTHING else")
tab("own read under 6c, by sport", [r for r in ml if r["edge_own"] < 0.06], lambda r: r["lg"])
print(" -- the own read as a dose (dogs only)")
for lo, hi, nm in ((-9, 0, "under the price"), (0, 0.03, "0-3c"), (0.03, 0.06, "3-6c"), (0.06, 0.10, "6-10c"), (0.10, 9, "10c+")):
    x = lib.fmt(f"dogs, own read {nm}", [r for r in ml if r["odds"] > 0 and lo <= r["edge_own"] < hi], 50)
    if x:
        print(x)

print("\n" + "=" * 120 + "\n2. THE LONG DOGS (+200..+350), board + early\n" + "=" * 120)
lg_ = [r for r in rows if r["market"] == "ml" and r["odds"] >= 200]
print(lib.fmt("every play at +200..+350", lg_, 50))
tab("by kind", lg_, lambda r: r["kind"])
tab("still posting today vs cut by a dated rule", lg_, lambda r: "cut since (football gap / NBA +200 / hammered / blowout / exam at Kelly)" if (
    r["kind"] in ("🔍 gap play (college football)", "early: hammered", "early: blowout", "early: bye", "early: exam scan") or r["lg"] == "nba") else "still posts")
names(lg_)
print(lib.fmt("for scale: every play at +151..+199", [r for r in rows if r["market"] == "ml" and 150 < r["odds"] < 200], 50))

print("\n" + "=" * 120 + "\n3. THE HOME DOG (moneylines, true home floors), board + early\n" + "=" * 120)
hd = [r for r in rows if r["market"] == "ml" and r["odds"] > 0 and r["home"] and not r["neutral"]]
rd = [r for r in rows if r["market"] == "ml" and r["odds"] > 0 and not r["home"] and not r["neutral"]]
print(lib.fmt("home dogs", hd, 50))
print(lib.fmt("road dogs", rd, 50))
tab("home dogs by sport", hd, lambda r: r["lg"])
tab("road dogs by sport", rd, lambda r: r["lg"])
tab("home dogs by kind", hd, lambda r: r["kind"], 2)
tab("home dogs by month", hd, lambda r: r["date"][:7])
tab("home dogs, the own read", [r for r in hd if r["edge_own"] is not None], lambda r: "own 6c+ over" if r["edge_own"] >= 0.06 else "own under 6c")
tab("road dogs, the own read", [r for r in rd if r["edge_own"] is not None], lambda r: "own 6c+ over" if r["edge_own"] >= 0.06 else "own under 6c")

print("\n" + "=" * 120 + "\n4. COLLEGE FOOTBALL AND THE NFL (board + early)\n" + "=" * 120)
for l in ("ncaaf", "nfl"):
    fb = [r for r in rows if r["lg"] == l]
    print(lib.fmt(l, fb, 50))
    tab("by kind", fb, lambda r: r["kind"])
    tab("by month", fb, lambda r: r["date"][:7])

print("\n" + "=" * 120 + "\n5. THE NBA (board + early)\n" + "=" * 120)
nb = [r for r in rows if r["lg"] == "nba"]
print(lib.fmt("nba", nb, 50))
tab("by kind", nb, lambda r: r["kind"])
tab("dogs by price", [r for r in nb if r["market"] == "ml" and r["odds"] > 0], lambda r: lib.band(r["odds"], "ml"))
tab("by month", nb, lambda r: r["date"][:7])

print("\n" + "=" * 120 + "\n6. HOCKEY (board)\n" + "=" * 120)
nh = [r for r in rows if r["lg"] == "nhl"]
tab("by kind", nh, lambda r: r["kind"])
tab("by month", nh, lambda r: r["date"][:7])

print("\n" + "=" * 120 + "\n7. COLLEGE HOOPS (board + early)\n" + "=" * 120)
cb = [r for r in rows if r["lg"] == "ncaab"]
tab("by kind", cb, lambda r: r["kind"])
tab("by month", cb, lambda r: r["date"][:7])
tab("the slot dog by price", [r for r in cb if r["kind"].startswith("college hoops slot")], lambda r: lib.band(r["odds"], "ml"))
tab("the slot dog, home / road / neutral", [r for r in cb if r["kind"].startswith("college hoops slot")], lambda r: "neutral" if r["neutral"] else "home" if r["home"] else "road")
tab("the stack by week", [r for r in cb if r["kind"] == "college hoops spread stack"], lambda r: r["date"][:7] + ("a" if r["date"][8:] < "16" else "b"))
tab("the stack: laying / getting", [r for r in cb if r["kind"] == "college hoops spread stack"], lambda r: "laying points" if r["line"] < 0 else "getting points")
tab("the stack by the size of the number", [r for r in cb if r["kind"] == "college hoops spread stack"], lambda r: "inside 6" if abs(r["line"]) < 6 else "6-14" if abs(r["line"]) < 14 else "14+")

print("\n" + "=" * 120 + "\n8. THE CLOSE AS THE SHARPNESS TEST - every kind with 10+ closes, the worst first\n" + "=" * 120)
by = defaultdict(list)
for r in rows:
    by[r["kind"]].append(r)
ks = [(lib.stat(v), k) for k, v in by.items()]
print(f"  {'kind':44s} {'closes':>6s} {'beat':>5s} {'worse':>5s} {'avg pts':>8s} {'t':>6s} {'cents':>7s} {'worth at the no-vig close':>26s}   W-L, units")
for s, k in sorted([x for x in ks if x[0]["cn"] >= 10], key=lambda x: x[0]["cavg"]):
    print(f"  {k:44s} {s['cn']:6d} {s['beat']:5d} {s['worse']:5d} {s['cavg']:+8.2f} {s['ct'] if s['ct'] is not None else 0:+6.1f} {s['cents'] if s['cents'] is not None else 0:+7.1f} "
          f"{(str(round(s['ev'], 1)) + '% [' + str(s['evn']) + ']') if s['ev'] is not None else '-':>26s}   {s['w']}-{s['l']} {s['net']:+.1f}u")
print("  -- under 10 closes (too few to judge; listed so nothing hides)")
for s, k in sorted([x for x in ks if 0 < x[0]["cn"] < 10], key=lambda x: x[0]["cavg"]):
    print(f"  {k:44s} {s['cn']:6d} {s['beat']:5d} {s['worse']:5d} {s['cavg']:+8.2f}   {s['w']}-{s['l']} {s['net']:+.1f}u")
print("  -- by sport and market")
tab("sport x market", rows, lambda r: f"{r['lg']} {r['market']}", 5)
print("\n  what the vig costs: the average two-way moneyline here carries "
      f"{100 * sum((lib.imp(r['post_o']) + lib.imp(r['post_x']) - 1) for r in rows if r['market'] == 'ml' and r.get('post_o') and r.get('post_x')) / max(1, sum(1 for r in rows if r['market'] == 'ml' and r.get('post_o') and r.get('post_x'))):.1f} "
      "points of hold; half of it is on our side. To be worth 0% at the no-vig close a bet has to beat the close by about that half.")
n = [r for r in rows if r.get("clv_ev") is not None]
print(f"  bets worth MORE than 0% at the no-vig close: {sum(r['clv_ev'] > 0 for r in n)} of {len(n)}")
print(lib.fmt("  those (worth > 0% at the no-vig close)", [r for r in n if r["clv_ev"] > 0], 50))
print(lib.fmt("  the rest (worth <= 0%)", [r for r in n if r["clv_ev"] <= 0], 50))
