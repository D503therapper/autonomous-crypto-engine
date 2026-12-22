"""PART A / 4 - THE EXECUTION LEAKS, counted and costed (board unit plays + early plays since 10/25; December apart).
   python a4_exec.py > a4_exec.out"""
import re
from collections import defaultdict
import arec as lib

rows = [r for r in lib.load() if r["date"] >= lib.FROM]
board = [r for r in rows if r["src"] == "board"]
early = [r for r in rows if r["src"] == "early"]


def show(t, rs, pad=58):
    x = lib.fmt(t, rs, pad)
    print(x if x else f"  {t:{pad}s} none")


def names(rs, extra=lambda r: ""):
    for r in sorted(rs, key=lambda r: r["date"]):
        print(f"      {r['date']} {str(r['team'])[:20]:20s} {r['odds']:+5d} {r['market']:6s} {r['u']:g}u {r['res']:4s} {r['kind']}{extra(r)}")


print("=" * 120 + "\n1. THE GRADES - every graded pick re-derived off the final score in the game files\n" + "=" * 120)
bad = [r for r in lib.load() if r["regrade"] and r["regrade"] != r["res"]]
none = [r for r in lib.load() if not r["regrade"]]
print(f"  {len(lib.load())} graded picks on file (9/27 on): {len(bad)} graded differently from the score in the file, {len(none)} with no final score to check.")
names(bad)
st = [r for r in rows if r["res"] == "push"]
print("  pushes:")
names(st)
print("  (Steelers -144, 12/20: the game file is final 13-13 with FIVE periods on the line score - 0,10,0,3,0 / 0,7,0,6,0 - a played, "
      "scoreless overtime.\n   A tie on a two-way moneyline is a refund; the grade matches the file. ESPN could not be reached from this sandbox to "
      "re-read the box.)")

print("\n" + "=" * 120 + "\n2. A SECOND SOURCE ON THE PRICE (price_2nd - stamped from 11/23)\n" + "=" * 120)
has = [r for r in rows if r["p2"] is not None]
print(f"  {len(has)} of {len(rows)} graded plays carry a second look ({len([r for r in board if r['p2'] is None and r['date'] >= '2026-11-24'])} board plays posted from 11/24 carry none).")
show("second source agreed (ok)", [r for r in has if r["p2"].get("ok")])
show("second source did NOT show our price (not ok)", [r for r in has if not r["p2"].get("ok")])
names([r for r in has if not r["p2"].get("ok")], lambda r: f" | 2nd: {r['p2'].get('src')} {r['p2'].get('odds')} line {r['p2'].get('line')} {r['p2'].get('why') or r['p2'].get('note') or ''}")
d = []
for r in has:
    o2 = r["p2"].get("odds")
    if isinstance(o2, (int, float)) and abs(o2) >= 100 and r["market"] == "ml":
        d.append((100 * (lib.imp(o2) - lib.imp(r["odds"])), lib.cents(r["odds"], o2), r))
if d:
    print(f"  moneylines with the second source's own number ({len(d)}): our posted price is {sum(x[0] for x in d) / len(d):+.2f} points of win chance / "
          f"{sum(x[1] for x in d) / len(d):+.1f} cents BETTER than the second source's on average; better on {sum(x[1] > 0 for x in d)}, the same {sum(x[1] == 0 for x in d)}, worse {sum(x[1] < 0 for x in d)}.")
    big = [x for x in d if x[1] >= 8]
    print(f"  posted 8+ cents better than the second source showed ({len(big)}) - a number a bettor may not have found:")
    names([x[2] for x in big], lambda r: f" | 2nd {r['p2'].get('odds')}")
    show("   those plays", [x[2] for x in big])
ds = [(r["line"] - r["p2"]["line"], r) for r in has if r["market"] == "spread" and isinstance(r["p2"].get("line"), (int, float)) and r["line"] is not None]
if ds:
    print(f"  spreads with the second source's number ({len(ds)}): the same number on {sum(abs(x[0]) < 0.01 for x in ds)}, ours better by a half point+ on {sum(x[0] >= 0.5 for x in ds)}, worse on {sum(x[0] <= -0.5 for x in ds)}.")

print("\n" + "=" * 120 + "\n3. RE-LISTED GAMES (ESPN turned the teams round; the prices in the other slot at our post)\n" + "=" * 120)
rl = [r for r in rows if r.get("relist")]
show("picks on a game whose prices sat in the other slot", rl)
names(rl)
print("  the grades followed the team (all three re-derive right); the cost is the CLOSE - none of the three has one we can trust -\n"
      "  and the risk that a price read off the wrong team picks the side. Illinois St and Liberty were posted at +100 on games\n"
      "  the tape had at +100 / -120: the dog price may have been the OTHER team's.")

print("\n" + "=" * 120 + "\n4. THE HOUR AFTER THE POST (our own line tape, the last look inside 75 minutes of the post)\n" + "=" * 120)
h = [r for r in rows if r["h1_pts"] is not None]
print(f"  {len(h)} plays with a tape look inside the hour.")
m = sum(r["h1_pts"] for r in h) / len(h)
print(f"  the average move in the first hour: {m:+.2f} points of win chance (+ = the market came TO our side - we got the better number)")
show("moved to us 1+ pt inside the hour", [r for r in h if r["h1_pts"] >= 1])
show("about flat (under 1 pt either way)", [r for r in h if abs(r["h1_pts"]) < 1])
show("moved AGAINST us 1+ pt inside the hour", [r for r in h if r["h1_pts"] <= -1])
names([r for r in h if r["h1_pts"] <= -1], lambda r: f" | {r['h1_pts']:+.1f} pts in the hour, close {r['clv_pts'] if r['clv_pts'] is None else round(r['clv_pts'], 1)}")
print("  -- the whole day: the cards' own 'the money's running away' alerts")
la = [r for r in board if r["line_alerts"]]
show("board plays with a line alert on the card", la)

print("\n" + "=" * 120 + "\n5. LATE POSTS AND STALE LOOKS\n" + "=" * 120)
show("posted under 60 minutes before the start", [r for r in rows if r["lead_h"] is not None and r["lead_h"] < 1])
names([r for r in rows if r["lead_h"] is not None and r["lead_h"] < 1], lambda r: f" | {60 * r['lead_h']:.0f} min before the start")
show("posted under 35 minutes before the start", [r for r in rows if r["lead_h"] is not None and r["lead_h"] < 35 / 60])
ml = [r for r in board if r["market"] == "ml" and r.get("post_o")]
off = [r for r in ml if abs(lib.imp(r["post_o"]) - lib.imp(r["odds"])) > 0.015 and not r.get("relist")]
print(f"  the posted price against the tape's last look before the post: {len(ml)} board moneylines with a look, {len(off)} posted at a price 1.5+ points from it:")
names(off, lambda r: f" | tape {r['post_o']:+d} {r['post_gap_min']:.0f} min before the post")
print("  (a tape look is taken about hourly - a gap here is the tape's age, not proof of a stale post; all were mid-day adds.)")
cg = [r for r in rows if r.get("cl_gap_min") is not None]
print(f"  the 'close' is the tape's last look before the start: median {sorted(r['cl_gap_min'] for r in cg)[len(cg) // 2]:.0f} min before the start; "
      f"{sum(r['cl_gap_min'] > 90 for r in cg)} of {len(cg)} are 90+ min old (a soft close - the real close moved after it).")

print("\n" + "=" * 120 + "\n6. INJURY NEWS AFTER THE POST (the cards' own alerts - board; key_news - early)\n" + "=" * 120)


def ours_hit(r):
    out = []
    for a in r["inj_alerts"]:
        mm = re.match(r"(.+?) \((.+?) (\S+)\) is now (out|day-to-day|questionable|doubtful)", a)
        if mm and mm.group(2) == r["team"]:
            out.append((mm.group(1), mm.group(4)))
    return out


def theirs_hit(r):
    out = []
    for a in r["inj_alerts"]:
        mm = re.match(r"(.+?) \((.+?) (\S+)\) is now (out|day-to-day|questionable|doubtful)", a)
        if mm and mm.group(2) != r["team"]:
            out.append((mm.group(1), mm.group(4)))
    return out


oh = [r for r in board if ours_hit(r)]
th = [r for r in board if theirs_hit(r) and not ours_hit(r)]
anya = [r for r in board if r["inj_alerts"]]
show("board plays with any injury alert after the post", anya)
show("OUR man went out / day-to-day after the post", oh)
names(oh, lambda r: f" | {ours_hit(r)} | close {None if r['clv_pts'] is None else round(r['clv_pts'], 1)} pts")
show("THEIR man went out after the post (news for us)", th)
names(th, lambda r: f" | {theirs_hit(r)} | close {None if r['clv_pts'] is None else round(r['clv_pts'], 1)} pts")
ek = [r for r in early if r.get("key_news")]
show("early plays with key-man news after the post", ek)
names(ek, lambda r: f" | {str(r.get('key_news'))[:120]}")
print("  -- the NBA: every NBA moneyline dog posted, by what the close did (the 12/1 second-night finding - news after the board)")
nb = [r for r in board if r["lg"] == "nba" and r["market"] == "ml" and r["odds"] > 0]
show("NBA dogs, all", nb)
show("NBA dogs the close moved AGAINST 2+ pts", [r for r in nb if r["clv_pts"] is not None and r["clv_pts"] <= -2])
show("NBA dogs the close moved TO 2+ pts", [r for r in nb if r["clv_pts"] is not None and r["clv_pts"] >= 2])

print("\n" + "=" * 120 + "\n7. DATA GAPS\n" + "=" * 120)
print(f"  no close we can use: {sum(r['clv_pts'] is None for r in rows)} of {len(rows)} ({sum(r['clv_pts'] is None for r in board)} board, {sum(r['clv_pts'] is None for r in early)} early)")
names([r for r in rows if r["clv_pts"] is None])
print(f"  board plays not in the pick journal: {sum(not r['in_journal'] for r in board)}")
names([r for r in board if not r["in_journal"]])
print(f"  games with no line tape at all: {sum(r['tp_n'] == 0 for r in rows if r['market'] != 'total')}")
print(f"  board closes read off the journal only (no tape look after the post): {sum(r['clv_src'] == 'journal' for r in board)} - for these 'what the bet was worth at the no-vig close' is unknown")

print("\n" + "=" * 120 + "\n8. THE SAME BET TWICE\n" + "=" * 120)
by = defaultdict(list)
for r in rows:
    by[(r["g"], r["team"], r["market"])].append(r)
dup = {k: v for k, v in by.items() if len(v) > 1}
print(f"  {len(dup)} game-sides carry more than one graded play (board twins + an early play and a board play on the same side):")
tot = 0.0
for k, v in sorted(dup.items(), key=lambda kv: kv[1][0]["date"]):
    net = sum(r["pnl"] for r in v)
    tot += net
    print(f"      {v[0]['date']} {str(v[0]['team'])[:20]:20s} " + " + ".join(f"{r['kind']} {r['odds']:+d} {r['u']:g}u" for r in v) + f" -> {v[0]['res']} {net:+.2f}u")
print(f"  the doubled sides together: {tot:+.2f}u on {sum(r['u'] for v in dup.values() for r in v):.1f}u")
