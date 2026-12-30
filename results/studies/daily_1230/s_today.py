"""12/30 daily studies - TEN READS off today's board and this week's slate (the 12/28 rigs on today's code: hockey /
the NBA nine seasons, college hoops three, football nine - the AFTER rows the 12/28 wiring builds; the early file's
night-before stack rows). None of these cuts is in the 12/28 / 12/29 tables or in SPORTS_FINDINGS (seen.py first).
The close, flat 1u, wins against the no-vig close, halves A / B (wlib.SPLIT), each season, a point worse, a
price-matched placebo of 2,000. Every cell fixed before the run.
    python results/studies/daily_1230/s_today.py > results/studies/daily_1230/s_today_out.txt"""
import json
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ST = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(ST))
sys.path.insert(0, os.path.join(ST, "units_1228"))
sys.path.insert(0, os.path.join(ST, "winners_1228"))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_http                            # noqa: E402
sports_http.ON[0] = False
import ulib                                   # noqa: E402
from ulib import line                         # noqa: E402

say = print
CELLS = [0]


def cut(name, rs, pool=None):
    CELLS[0] += 1
    return line(name, rs, say, 70, pool)


def main():
    H = ulib.rows("nhl")
    band = [r for r in H if -150 <= r["odds"] <= -101]
    play = [r for r in band if ulib.nhl_fav_play(r)]
    say(f"hockey rows {len(H)} | favorites -150..-101 {len(band)} | the favorite value play's pool (the 1u play) {len(play)}")

    say("\n== S1. THE HOCKEY FAVORITE VALUE PLAY AT HOME / ON THE ROAD (Capitals -142 at the Islanders - a ROAD favorite) ==")
    cut("every favorite -150..-101, home", [r for r in band if r["home"]], band)
    cut("every favorite -150..-101, road", [r for r in band if not r["home"]], band)
    cut("THE PLAY, home", [r for r in play if r["home"]], band)
    cut("THE PLAY, road", [r for r in play if not r["home"]], band)

    say("\n== S2. THE PLAY BY ITS RAW OWN READ AGAINST THE REAL PRICE (the Capitals: own 54.5% UNDER the 58.7% the price")
    say("   needs, the weighed read 60.8% over it) ==")
    cut("THE PLAY, the own read beats the price", [r for r in play if r.get("own_beats")], band)
    cut("THE PLAY, the own read does NOT beat the price", [r for r in play if not r.get("own_beats")], band)
    cut("THE PLAY, own read 2+ points UNDER the price needed", [r for r in play if (r.get("edge_own") or 0) <= -0.02], band)

    say("\n== S3. THE PLAY BY ITS NAMED REASON (the Capitals' one reason: 'the stronger team') ==")
    def rz(r):
        return " | ".join(r.get("reasons") or [])
    seen = defaultdict(int)
    for r in play:
        for x in r.get("reasons") or []:
            seen[x[:40]] += 1
    say("   reasons on the pool:", dict(sorted(seen.items(), key=lambda kv: -kv[1])[:8]))
    cut("THE PLAY, 'the stronger team' the ONLY reason", [r for r in play if (r.get("reasons") or []) == ["the stronger team"]], band)
    cut("THE PLAY, a back-to-back / rest reason on it", [r for r in play if "back-to-back" in rz(r) or "rest" in rz(r)], band)
    cut("THE PLAY, any other reason set", [r for r in play if (r.get("reasons") or []) != ["the stronger team"]
                                             and not ("back-to-back" in rz(r) or "rest" in rz(r))], band)

    only = lambda r: (r.get("reasons") or []) == ["the stronger team"]
    cut("every favorite -150..-101, 'the stronger team' its ONLY reason", [r for r in band if only(r)], band)
    cut("  ... and a real play by the engine (good, not fighting)", [r for r in band if only(r) and r.get("good") and not r.get("fighting")], band)
    cut("  ... and the weighed read under a point over the price", [r for r in band if only(r) and r.get("good") and not r.get("fighting")
                                                                    and not ulib.nhl_fav_play(r)], band)
    cut("every favorite -150..-101, 'the stronger team' AND another reason", [r for r in band if "the stronger team" in (r.get("reasons") or []) and not only(r)], band)
    cut("every favorite -150..-101, reasons but NOT 'the stronger team'", [r for r in band if (r.get("reasons") or []) and "the stronger team" not in r["reasons"]], band)
    cut("every favorite -150..-101, no named reason", [r for r in band if not (r.get("reasons") or [])], band)
    cut("THE PLAY, 'the stronger team' + another reason", [r for r in play if "the stronger team" in (r.get("reasons") or []) and not only(r)], band)
    cut("THE PLAY, 'sharp money' on it, no rest reason", [r for r in play if "sharp money" in rz(r) and not ("back-to-back" in rz(r) or "rest" in rz(r))], band)
    for nm, rs in (("the ONLY-reason play", [r for r in play if only(r)]), ("the play with a rest reason", [r for r in play if "back-to-back" in rz(r) or "rest" in rz(r)])):
        by = defaultdict(lambda: [0, 0])
        for r in rs:
            by[r["sea"]][0 if r["y"] else 1] += 1
        say(f"   {nm} by season: " + "  ".join(f"{s_}: {w}-{l_}" for s_, (w, l_) in sorted(by.items())))

    import sports_data as sd0
    G = sd0.load_games("nhl")
    prev = defaultdict(list)
    for g in G.values():
        if g.get("status") == "final":
            prev[str(g["home"])].append(g["start"])
            prev[str(g["away"])].append(g["start"])
    for v in prev.values():
        v.sort()
    from datetime import datetime as _d
    import bisect
    def hrs(tid, start):
        v = prev.get(str(tid)) or []
        i = bisect.bisect_left(v, start)
        if i == 0:
            return None
        h = (_d.strptime(start[:16], "%Y-%m-%dT%H:%M") - _d.strptime(v[i - 1][:16], "%Y-%m-%dT%H:%M")).total_seconds() / 3600
        return h if h < 24 * 12 else None
    for r in band:
        g = G.get(r["gid"]) or {}
        me, op = (g.get("home"), g.get("away")) if r["side"] == "home" else (g.get("away"), g.get("home"))
        a_, b_ = hrs(me, r["start"]), hrs(op, r["start"])
        r["x"]["hrs_me"], r["x"]["hrs_opp"] = a_, b_
    say("\n== S4. THE PLAY BY WHO HAD MORE TIME OFF (the Capitals 45 hours since their last game, the Islanders 69) ==")
    def gap(r):
        a, b = r["x"].get("hrs_me"), r["x"].get("hrs_opp")
        return None if a is None or b is None else a - b
    cut("THE PLAY, we had 20+ hours LESS off than them", [r for r in play if gap(r) is not None and gap(r) <= -20], band)
    cut("THE PLAY, within 20 hours either way", [r for r in play if gap(r) is not None and -20 < gap(r) < 20], band)
    cut("THE PLAY, we had 20+ hours MORE off", [r for r in play if gap(r) is not None and gap(r) >= 20], band)
    cut("every favorite -150..-101 with 20+ hours less off", [r for r in band if gap(r) is not None and gap(r) <= -20], band)

    C = ulib.rows("ncaab")
    dogs = [r for r in C if 100 <= r["odds"] <= 350]
    rd = [r for r in dogs if r.get("dog_read") is not None]
    true_road = lambda r: (not r["home"]) and not r.get("neutral") and str(r.get("neutral_g") or "0") in ("0", "", "None")
    slot = [r for r in rd if r.get("dog_read_ok") or (true_road(r) and 3 <= r["dog_read"] < 4
                                                      and (r.get("read_parts") or {}).get("games_ok"))]
    say(f"\ncollege hoops rows {len(C)} | dogs +100..+350 {len(dogs)} | with a dog read {len(rd)} | the slot's pool (read 4+, road 3+) {len(slot)}")

    say("\n== S5. THE ROAD DOG AT A READ OF 3 BY ITS PRICE (Lindenwood +206 at SIUE - the ½u road-3 play, past +200) ==")
    r3 = [r for r in slot if r["dog_read"] < 4]
    cut("road dog, read 3..4, every price", r3, dogs)
    cut("road dog, read 3..4, +100..+199", [r for r in r3 if r["odds"] < 200], dogs)
    cut("road dog, read 3..4, +200..+350", [r for r in r3 if r["odds"] >= 200], dogs)
    cut("the slot's pool (any read), +200..+350", [r for r in slot if r["odds"] >= 200], dogs)
    cut("the slot's pool (any read), +100..+199", [r for r in slot if r["odds"] < 200], dogs)

    say("\n== S6. THE SLOT'S DOG INSIDE A 'TRAP' PRICE BAND (Lindenwood: trap True - the rule is off for the slot since 11/16) ==")
    cut("the slot's pool, trap flag ON", [r for r in slot if r.get("trap")], dogs)
    cut("the slot's pool, trap flag off", [r for r in slot if not r.get("trap")], dogs)

    say("\n== S7. THE SLOT'S DOG ON ITS OWN SKID (Lindenwood lost its last 2) ==")
    sk = lambda r: r["x"].get("ncaab_skid") or 0
    cut("the slot's pool, won its last game (skid 0)", [r for r in slot if sk(r) == 0], dogs)
    cut("the slot's pool, lost its last 1", [r for r in slot if sk(r) == 1], dogs)
    cut("the slot's pool, lost its last 2+", [r for r in slot if sk(r) >= 2], dogs)
    cut("every dog with a read, lost its last 2+", [r for r in rd if sk(r) >= 2], dogs)

    N = ulib.rows("nfl")
    nd = [r for r in N if 100 <= r["odds"] <= 350 and r.get("study") is not None and str(r.get("stype") or "2") == "2"]
    last = {}
    for r in N:
        if str(r.get("stype") or "2") == "2":
            last[r["sea"]] = max(last.get(r["sea"], ""), r["date"])
    def late(r, days=15):
        from datetime import date
        a, b = date.fromisoformat(r["date"]), date.fromisoformat(last[r["sea"]])
        return (b - a).days <= days and r["sea"] != 2026
    say(f"\nNFL rows {len(N)} | regular-season dogs +100..+350 {len(nd)} | the last regular-season date a season: {dict(sorted(last.items()))}")
    say("\n== S8. THE NFL STUDY DOG (the 12/29 gate: a study part of 5+) IN THE SEASON'S LAST THREE WEEKS (Week 18 is Sunday;")
    say("   the 12/28 read was the FLOOR there: 7-24) - 2026 left out of 'late' (its last week is not played) ==")
    s5 = [r for r in nd if r["study"] >= 5]
    cut("study 5+, the last three weeks", [r for r in s5 if late(r)], nd)
    cut("study 5+, before them", [r for r in s5 if not late(r)], nd)
    cut("study 5+, the FINAL week alone", [r for r in s5 if late(r, 1)], nd)
    cut("every dog +100..+350, the last three weeks", [r for r in nd if late(r)], nd)
    cut("every dog +100..+350, the FINAL week alone", [r for r in nd if late(r, 1)], nd)
    cut("study 5+ ROAD dog, the last three weeks", [r for r in s5 if late(r) and not r["home"]], nd)

    F = ulib.rows("ncaaf")
    fd = [r for r in F if 100 <= r["odds"] <= 350 and r.get("study") is not None]
    say(f"\ncollege football rows {len(F)} | dogs +100..+350 with a study part {len(fd)}")
    say("\n== S9. THE COLLEGE FOOTBALL STUDY DOG (4+, beside the gate - the 12/29 rule) IN THE BOWLS / THE PLAYOFF ==")
    bowl = lambda r: str(r.get("stype") or "2") != "2"
    s4 = [r for r in fd if r["study"] >= 4]
    cut("study 4+, the regular season", [r for r in s4 if not bowl(r)], fd)
    cut("study 4+, the postseason", [r for r in s4 if bowl(r)], fd)
    cut("every dog +100..+350, the postseason", [r for r in fd if bowl(r)], fd)
    cut("study under 2, the postseason", [r for r in fd if bowl(r) and r["study"] < 2], fd)

    say("\n== S10. THE NIGHT-BEFORE STACK: OUR NUMBER AGAINST 8 AM AND THE CLOSE, BY WHAT THE SECOND SOURCE SHOWED AT THE POST")
    say("   (points; + = we hold the better number; the rule's own judge reads the 8 AM gain at 40 rows) ==")
    import sports_data as sd
    import sports_early as se
    games = sd.load_games("ncaab")
    rows = [p for p in json.load(open("data/sports/early.json"))["picks"] if p.get("spot") == "stack_night"]
    def tab(name, rs):
        CELLS[0] += 1
        g8 = [se.stack_night_gain(p) for p in rs if se.stack_night_gain(p) is not None]
        gc = []
        for p in rs:
            g = games.get(p["game_id"]) or {}
            cl = se.side_line(g, p["side"]) if g.get("status") == "final" else None
            if cl is not None:
                gc.append(float(p["line"]) - cl)
        w = sum(1 for p in rs if p.get("result") == "won")
        l_ = sum(1 for p in rs if p.get("result") == "lost")
        a = lambda v: f"{sum(v) / len(v):+.2f} on {len(v)} ({sum(x > 0 for x in v)} better / {sum(x < 0 for x in v)} worse)" if v else "-"
        say(f"  {name:58s} rows {len(rs):3d} | vs 8 AM {a(g8)} | vs the close {a(gc)} | graded {w}-{l_}")
    def second(p):
        s = p.get("price_2nd") or {}
        if s.get("ok") is True:
            return "same"
        if s.get("ok") is False and s.get("line") is not None:
            d = float(p["line"]) - float(s["line"])          # + = our number holds more points than the consensus
            return "ours better" if d > 0 else "ours worse" if d < 0 else "juice"
        return "none"
    tab("every night-before stack play", rows)
    for k in ("same", "ours better", "ours worse", "juice", "none"):
        tab(f"the second source at the post: {k}", [p for p in rows if second(p) == k])
    tab("1u (3+ weights)", [p for p in rows if p.get("stack_1u")])
    tab("½u", [p for p in rows if not p.get("stack_1u")])
    def flip(p):
        """the book hung the same market at the next number at a short price (-104 / -102): our juice -106 or shorter"""
        return (p.get("odds") or -110) >= -106
    tab("posted at -106 or shorter (a between-numbers price)", [p for p in rows if flip(p)])
    tab("posted at -107 or longer", [p for p in rows if not flip(p)])
    say(f"\ncells read: {CELLS[0]}")


if __name__ == "__main__":
    main()
