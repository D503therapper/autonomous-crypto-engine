"""11/28 daily studies S1-S10 - ten questions SPORTS_FINDINGS.md has never answered (checked first with seen.py).
Two months of daily runs have read every team-box column as a SEASON rate and (11/26-11/27) a handful as ONE game's
spot. What was never read: the book's FIRST-HALF MONEYLINE against its own full-game price (h1_ml_* - 0 mentions), a
player's hat trick / 30-point night in college, one game's total yards / power-play goals / free-throw attempts as a
spot, the NFL's plays-a-game and seconds-a-play (totalOffensivePlays / possessionTime), completion % for and allowed,
and the college dog by the game's TOTAL (10/14 did football and hockey only).
What a team did THIS season before tonight (no look-ahead), ESPN's close at its own juice, regular season.
Cells fixed before the run.
  S1  THE FIRST-HALF MONEYLINE'S LEAN (NFL / college football / college hoops: the book's first-half price on a side
      against what its full-game price says the first half should be)
  S2  NHL: THE GAME AFTER A HAT TRICK (a skater's 3+ goals / 4+ points in the team's last game)
  S3  FOOTBALL: THE GAME AFTER AN OFFENSIVE EXPLOSION / GETTING SHUT DOWN (the last game's total yards)
  S4  COLLEGE HOOPS: THE DOG BY THE GAME'S TOTAL (D1 games)
  S5  FOOTBALL: THE FAST-SNAPPING OFFENSE (plays a game; the NFL's seconds a play) - sides, and the NFL total
  S6  FOOTBALL: COMPLETION PERCENTAGE, FOR AND ALLOWED (the accurate passing game / the defense that lets it be caught)
  S7  NHL: THE GAME AFTER A SPECIAL-TEAMS NIGHT (2+ power-play goals for / against, a short-handed goal)
  S8  NBA: THE GAME AFTER A FREE-THROW PARADE (35+ attempts for / against in the last game)
  S9  COLLEGE HOOPS: THE GAME AFTER A FREE-THROW PARADE (30+ attempts, D1 games)
  S10 COLLEGE HOOPS: THE GAME AFTER ONE MAN'S 30-POINT NIGHT (D1 games)
python results/studies/daily_1128/s_today.py [s1nfl s1ncaaf s1ncaab s2 s3nfl s3ncaaf s4 s5nfl s5ncaaf s6nfl s6ncaaf s7 s8 s9 s10]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
import h  # noqa: E402
from core import teambox, cells, ranked, hi, lo, BT, BH  # noqa: E402
import sports_data as sd  # noqa: E402


def last_games(allf):
    """{(gid, team): (the team's previous game this season, days since it)}."""
    prev, out = {}, {}
    for g in allf:
        for t in (g["home"], g["away"]):
            p = prev.get((g["season"], t))
            if p:
                out[(g["id"], t)] = (p, lib.days_between(p["start"], g["start"]))
            prev[(g["season"], t)] = g
    return out


def where(g, side):
    return "neutral" if g["neutral"] else "home" if side == "home" else "road"


def opp_of(g, t):
    return g["away"] if g["home"] == t else g["home"]


def pair(v, sep="-"):
    """'12-37' -> (12.0, 37.0) (None when unreadable)."""
    try:
        a, b = str(v).split(sep)[:2]
        return float(a), float(b)
    except (ValueError, AttributeError):
        return None


def sets(lg, since=2021):
    fin = [g for g in lib.finals(lg) if g["stype"] == "2" and g["season"] >= since]
    allf = [g for g in lib.all_finals(lg) if g["season"] >= since]
    return fin, allf, last_games(allf)


def spot(lg, feat, maxdays, d1_only=False):
    """(fin, {(gid, team): feat(the team's last game, team, its opponent there)}) - ONE game as a spot."""
    fin, allf, lastg = sets(lg)
    d1 = set()
    if d1_only:
        import sports_ncaab_roster as nr
        d1 = nr.d1_set(sd.load_games(lg)) or set()
    rk = {}
    for g in fin:
        if d1 and (str(g["home"]) not in d1 or str(g["away"]) not in d1):
            continue
        for t in (g["home"], g["away"]):
            x = lastg.get((g["id"], t))
            if not x or x[1] > maxdays:
                continue
            p = x[0]
            o = opp_of(p, t)
            if d1 and (str(t) not in d1 or str(o) not in d1):
                continue
            f = feat(p, t, o)
            if f:
                f["won"], f["days"] = lib.won_g(p, t), x[1]
                rk[(g["id"], t)] = f
    return fin, rk


def std_flags(name, test, mirror=None, mname=None):
    """flags() for a one-game spot: the cell, by floor, by the last game's result, back inside 2 days, the side across."""
    def flags(me, th, side, g):
        t = []
        if not me:
            return t
        t.append("BASE with a last-game box")
        if test(me):
            t += [name, f"{name}, {where(g, side)}", f"{name} and {'won' if me['won'] else 'lost'} it"]
            if me["days"] <= 2.5:
                t.append(f"{name}, back within 2 days")
        if mirror and mirror(me):
            t += [mname, f"{mname}, {where(g, side)}", f"{mname} and {'won' if me['won'] else 'lost'} it"]
        if th and test(th) and not test(me):
            t.append(f"ACROSS a team: {name}")
        if th and mirror and mirror(th) and not mirror(me):
            t.append(f"ACROSS a team: {mname}")
        return t
    return flags


# ------------------------------------------------------------------ S1 the first-half moneyline's lean
def logit(p):
    p = min(0.999, max(0.001, p))
    return math.log(p / (1 - p))


def s1(lg):
    G = sd.load_games(lg)
    fin = [g for g in lib.finals(lg) if g["stype"] == "2" and g["season"] >= 2021]
    rows = []
    for g in fin:
        x = G.get(g["id"]) or {}
        a, b = lib.num(x.get("h1_ml_home")), lib.num(x.get("h1_ml_away"))
        if not a or not b or abs(a) < 100 or abs(b) < 100:
            continue
        rows.append((g, logit(lib.nv(g["mlh"], g["mla"])), logit(lib.nv(a, b))))
    tr = [(f, hf) for g, f, hf in rows if BT[0] <= g["season"] <= BT[1]]
    k = sum(f * hf for f, hf in tr) / sum(f * f for f, _ in tr) if tr else 0.6   # (one number, the train seasons only)
    res = sorted(hf - k * f for f, hf in tr)
    q = lambda p: res[int(p * (len(res) - 1))] if res else 0.0     # noqa: E731
    lo_, hi_, lo10, hi10 = q(0.2), q(0.8), q(0.1), q(0.9)
    rk = {}
    for g, f, hf in rows:
        r = hf - k * f                                              # + = the first half likes the HOME side more
        rk[(g["id"], g["home"])] = {"r": r}
        rk[(g["id"], g["away"])] = {"r": -r}
    O = h.Out(f"s1_{lg}_first_half_moneyline_lean", BT, BH)
    O.p(f"S1 - {lg.upper()}: THE FIRST-HALF MONEYLINE'S LEAN (the game file's h1_ml_home / h1_ml_away, never read: the book's")
    O.p("  no-vig first-half price on a side against what its own full-game price says the first half should be - one slope")
    O.p(f"  fit on the train seasons, k = {k:.3f}; the lean's cut points are the train seasons' fifths / tenths, fixed: "
        f"{lo_:+.3f} / {hi_:+.3f} / {lo10:+.3f} / {hi10:+.3f}; {len(rows)} games with both prices; 2021-26, train 2021-23 / held 2024-26)")
    by = {}
    for g, _, _ in rows:
        by[g["season"]] = by.get(g["season"], 0) + 1
    O.p("  games with a first-half moneyline by season: " + "  ".join(f"{s} {n}" for s, n in sorted(by.items())))

    def flags(me, th, side, g):
        t = []
        if me["r"] >= hi_:
            t += ["FIRST HALF LIKES IT MORE (top fifth lean)", "FIRST HALF LIKES IT MORE, " + where(g, side)]
        if me["r"] >= hi10:
            t.append("FIRST HALF LIKES IT MORE (top tenth)")
        if me["r"] <= lo_:
            t += ["FIRST HALF LIKES IT LESS (bottom fifth lean)", "FIRST HALF LIKES IT LESS, " + where(g, side)]
        if me["r"] <= lo10:
            t.append("FIRST HALF LIKES IT LESS (bottom tenth)")
        return t
    cells(O, fin, rk, flags)


# ------------------------------------------------------------------ S2 the game after a hat trick
def s2():
    lg = "nhl"
    bx = lib.box_rows(lg)

    def feat(p, t, o):
        rows = (bx.get(p["id"]) or {}).get(str(t))
        if not rows:
            return None
        best_g, best_p = 0, 0
        for r in rows:
            if r["group"] not in ("forwards", "defenses"):
                continue
            gl, a = lib.num(r["st"].get("goals")) or 0, lib.num(r["st"].get("assists")) or 0
            best_g, best_p = max(best_g, gl), max(best_p, gl + a)
        return {"g": best_g, "p": best_p}
    fin, rk = spot(lg, feat, 5)
    O = h.Out("s2_nhl_after_a_hat_trick", BT, BH)
    O.p("S2 - NHL: THE GAME AFTER A HAT TRICK (the skater box: a man with 3+ goals in the team's LAST game, within 5 days;")
    O.p("  the mirror: a man with 4+ points; 2021-26, train 2021-23 / held 2024-26). The NBA star's 40-point game is a tracker")
    O.p("  lead (11/x); a hat trick had never been read.")
    cells(O, fin, rk, std_flags("OFF A HAT TRICK", lambda m: m["g"] >= 3, lambda m: m["p"] >= 4, "OFF A 4-POINT NIGHT"), need_both=False)


# ------------------------------------------------------------------ football team box
def fbox(lg):
    """{gid: {team: {yards, plays, secs, cmp, att}}} from the team box."""
    out = {}
    for gid, teams in teambox(lg).items():
        for t, b in teams.items():
            ca = pair(b.get("completionAttempts"), "/") or pair(b.get("completionAttempts"))
            pt = pair(b.get("possessionTime"), ":")
            ra = lib.num(b.get("rushingAttempts"))
            plays = lib.num(b.get("totalOffensivePlays"))
            if plays is None and ca and ra is not None:
                plays = ca[1] + ra                                  # (college: no play count in the box - passes + runs)
            out.setdefault(gid, {})[str(t)] = {"yards": lib.num(b.get("totalYards")), "plays": plays,
                                               "secs": pt[0] * 60 + pt[1] if pt else None,
                                               "cmp": ca[0] if ca else None, "att": ca[1] if ca else None}
    return out


def s3(lg):
    bx = fbox(lg)
    big, top, low = (450, 500, 225) if lg == "nfl" else (550, 625, 250)

    def feat(p, t, o):
        b = bx.get(p["id"]) or {}
        me, op = b.get(str(t)), b.get(str(o))
        if not me or not op or me["yards"] is None or op["yards"] is None:
            return None
        return {"y": me["yards"], "a": op["yards"]}
    fin, rk = spot(lg, feat, 16)
    O = h.Out(f"s3_{lg}_after_an_explosion", BT, BH)
    O.p(f"S3 - {lg.upper()}: THE GAME AFTER AN OFFENSIVE EXPLOSION / GETTING SHUT DOWN (the team box's totalYards in the team's")
    O.p(f"  LAST game, within 16 days: {big}+ gained = an explosion ({top}+ = a huge one), {low} or fewer = shut down; the")
    O.p(f"  mirror: the defense that gave up {big}+; 2021-26, train 2021-23 / held 2024-26). The season's yards are in the")
    O.p("  number (the 11/11 B1 model); one game as a spot had never been read.")

    def flags(me, th, side, g):
        t = []
        if not me:
            return t
        t.append("BASE with a last-game box")
        for name, ok in ((f"EXPLODED last game ({big}+ yards)", me["y"] >= big), (f"SHUT DOWN last game ({low} or fewer yards)", me["y"] <= low),
                         (f"GASHED last game ({big}+ allowed)", me["a"] >= big)):
            if ok:
                t += [name, f"{name}, {where(g, side)}", f"{name} and {'won' if me['won'] else 'lost'} it"]
        if me["y"] >= top:
            t.append(f"EXPLODED last game ({top}+ yards)")
        if th and th["y"] >= big and me["y"] < big:
            t.append("ACROSS a team that exploded last game")
        if th and th["y"] <= low and me["y"] > low:
            t.append("ACROSS a team shut down last game")
        if th and th["a"] >= big and me["y"] >= big:
            t.append("EXPLODED last game, facing a defense just gashed")
        return t
    cells(O, fin, rk, flags, need_both=False,
          totals=[("either side off an explosion", lambda a, b: bool((a and a["y"] >= big) or (b and b["y"] >= big))),
                  ("both sides off an explosion", lambda a, b: bool(a and b and a["y"] >= big and b["y"] >= big)),
                  ("either side shut down last game", lambda a, b: bool((a and a["y"] <= low) or (b and b["y"] <= low)))])


# ------------------------------------------------------------------ S4 the college dog by the game's total
def s4():
    import sports_ncaab_roster as nr
    lg = "ncaab"
    fin = [g for g in lib.finals(lg) if g["stype"] == "2" and g["season"] >= 2018 and g["total"]]
    d1 = nr.d1_set(sd.load_games(lg)) or set()
    rk = {}
    for g in fin:
        if d1 and (str(g["home"]) not in d1 or str(g["away"]) not in d1):
            continue
        rk[(g["id"], g["home"])] = rk[(g["id"], g["away"])] = {"t": g["total"]}
    O = h.Out("s4_ncaab_dog_by_the_total", (2018, 2022), [2023, 2024, 2025, 2026])
    O.p("S4 - COLLEGE HOOPS: THE DOG BY THE GAME'S TOTAL (D1 games with a closing total; the bands fixed before the run:")
    O.p("  under 130 / 130-139.5 / 140-149.5 / 150-159.5 / 160+; 2018-26, train 2018-22 / held 2023-26). Fewer trips = fewer")
    O.p("  chances for the better team to show it - does the dog in a low-total game beat its moneyline? 10/14 cut football")
    O.p("  and hockey dogs by the total; college hoops never.")

    def band(t):
        return "under 130" if t < 130 else "130-139.5" if t < 140 else "140-149.5" if t < 150 else "150-159.5" if t < 160 else "160+"

    def flags(me, th, side, g):
        b = band(me["t"])
        t = [f"TOTAL {b}", f"TOTAL {b}, {where(g, side)}"]
        if me["t"] < 135:
            t.append("TOTAL under 135 (the grinders)")
        if me["t"] >= 155:
            t.append("TOTAL 155+ (the track meets)")
        return t
    cells(O, fin, rk, flags)


# ------------------------------------------------------------------ S5 the fast-snapping offense
def s5(lg):
    fin, allf, _ = sets(lg)
    bx = fbox(lg)

    def counters(g, t, o):
        b = bx.get(g["id"]) or {}
        me, op = b.get(str(t)), b.get(str(o))
        if not me or not op or not me["plays"] or not op["plays"]:
            return None
        c = {"plays": me["plays"], "opl": op["plays"], "n": 1.0}
        if me["secs"] and op["secs"]:
            c["secs"], c["sn"] = me["secs"], 1.0
        return c

    def feats(s, n):
        f = {"plays": s["plays"] / n, "both": (s["plays"] + s["opl"]) / n}
        f["spp"] = -(s["secs"] / s["plays"]) if s.get("sn", 0) >= n else -(1800.0 / (s["plays"] / n))   # + = FAST
        return f
    rk = ranked(allf, counters, feats, 4, minteams=20)
    O = h.Out(f"s5_{lg}_fast_snapping_offense", BT, BH)
    O.p(f"S5 - {lg.upper()}: THE FAST-SNAPPING OFFENSE (the team box, season to date, 4+ boxed games, ranked in the league that")
    O.p("  night: PLAYS a game" + (" (totalOffensivePlays)" if lg == "nfl" else " (passes + runs)") + ", SECONDS A PLAY"
        + (" (possessionTime over plays)" if lg == "nfl" else " (possessionTime over plays where the box has it)") + ", and the")
    O.p("  plays in a team's games both ways; top / bottom fifth; 2021-26, train 2021-23 / held 2024-26). The 11/12 totals work")
    O.p("  read college plays-a-game on the TOTAL only; the side and the NFL had never been read.")

    def flags(me, th, side, g):
        t = []
        if hi(me, "spp"):
            t += ["FAST (top fifth, fewest seconds a play)", "FAST, " + where(g, side)]
            if lo(th, "spp"):
                t.append("FAST against a slow team")
        if lo(me, "spp"):
            t += ["SLOW (bottom fifth, most seconds a play)", "SLOW, " + where(g, side)]
        if hi(me, "plays"):
            t.append("RUNS THE MOST PLAYS (top fifth)")
        if lo(me, "plays"):
            t.append("RUNS THE FEWEST PLAYS (bottom fifth)")
        return t
    cells(O, fin, rk, flags,
          totals=[("both fast (top two fifths each)", lambda a, b: a["spp"][1] >= 0.6 and b["spp"][1] >= 0.6),
                  ("both slow (bottom two fifths each)", lambda a, b: a["spp"][1] <= 0.4 and b["spp"][1] <= 0.4),
                  ("a top-fifth fast team in it", lambda a, b: hi(a, "spp") or hi(b, "spp")),
                  ("games with the most plays (both top two fifths)", lambda a, b: a["both"][1] >= 0.6 and b["both"][1] >= 0.6),
                  ("games with the fewest plays (both bottom two fifths)", lambda a, b: a["both"][1] <= 0.4 and b["both"][1] <= 0.4)])


# ------------------------------------------------------------------ S6 completion percentage, for and allowed
def s6(lg):
    fin, allf, _ = sets(lg)
    bx = fbox(lg)

    def counters(g, t, o):
        b = bx.get(g["id"]) or {}
        me, op = b.get(str(t)), b.get(str(o))
        if not me or not op or not me["att"] or not op["att"] or me["cmp"] is None or op["cmp"] is None:
            return None
        return {"c": me["cmp"], "a": me["att"], "oc": op["cmp"], "oa": op["att"]}

    def feats(s, n):
        if s["a"] < 60 or s["oa"] < 60:
            return None
        return {"cmp": s["c"] / s["a"], "alw": s["oc"] / s["oa"], "net": s["c"] / s["a"] - s["oc"] / s["oa"]}
    rk = ranked(allf, counters, feats, 4, minteams=20)
    O = h.Out(f"s6_{lg}_completion_percentage", BT, BH)
    O.p(f"S6 - {lg.upper()}: COMPLETION PERCENTAGE, FOR AND ALLOWED (the team box's completionAttempts, season to date, 4+ boxed")
    O.p("  games and 60+ throws each way, ranked in the league that night; ACCURATE = top fifth completed, SOFT = top fifth")
    O.p("  allowed, STICKY = bottom fifth allowed; 2021-26, train 2021-23 / held 2024-26). Yards per pass / per completion were")
    O.p("  read (11/11 B1, 11/22 S8); the completion rate itself never.")

    def flags(me, th, side, g):
        t = []
        if hi(me, "cmp"):
            t += ["ACCURATE passing game (top fifth completion %)", "ACCURATE, " + where(g, side)]
            if hi(th, "alw"):
                t.append("ACCURATE against a SOFT coverage")
            if lo(th, "alw"):
                t.append("ACCURATE against a STICKY coverage")
        if lo(me, "cmp"):
            t += ["SCATTERSHOT passing game (bottom fifth completion %)", "SCATTERSHOT, " + where(g, side)]
        if hi(me, "alw"):
            t += ["SOFT coverage (top fifth completion % allowed)", "SOFT coverage, " + where(g, side)]
        if lo(me, "alw"):
            t += ["STICKY coverage (bottom fifth completion % allowed)", "STICKY coverage, " + where(g, side)]
            if lo(th, "cmp"):
                t.append("STICKY coverage against a scattershot passer")
        if hi(me, "net"):
            t.append("TOP FIFTH net completion %")
        if lo(me, "net"):
            t.append("BOTTOM FIFTH net completion %")
        return t
    cells(O, fin, rk, flags)


# ------------------------------------------------------------------ S7 the game after a special-teams night
def s7():
    lg = "nhl"
    tb = teambox(lg)

    def feat(p, t, o):
        b = tb.get(p["id"]) or {}
        me, op = b.get(str(t)), b.get(str(o))
        if not me or not op:
            return None
        pp, opp, sh, osh = (lib.num(me.get("powerPlayGoals")), lib.num(op.get("powerPlayGoals")),
                            lib.num(me.get("shortHandedGoals")), lib.num(op.get("shortHandedGoals")))
        if pp is None or opp is None:
            return None
        return {"pp": pp, "pa": opp, "sh": sh or 0, "sha": osh or 0}
    fin, rk = spot(lg, feat, 5)
    O = h.Out("s7_nhl_after_a_special_teams_night", BT, BH)
    O.p("S7 - NHL: THE GAME AFTER A SPECIAL-TEAMS NIGHT (the team box in the team's LAST game, within 5 days: 2+ power-play")
    O.p("  goals scored / 2+ given up / a short-handed goal scored or given up; 2021-26, train 2021-23 / held 2024-26). The")
    O.p("  season's special teams are a tracker lead (11/26); one night as a spot had never been read.")

    def flags(me, th, side, g):
        t = []
        if not me:
            return t
        t.append("BASE with a last-game box")
        for name, ok in (("SCORED 2+ on the power play last game", me["pp"] >= 2), ("GAVE UP 2+ power-play goals last game", me["pa"] >= 2),
                         ("SCORED short-handed last game", me["sh"] >= 1), ("GAVE UP a short-handed goal last game", me["sha"] >= 1)):
            if ok:
                t += [name, f"{name}, {where(g, side)}", f"{name} and {'won' if me['won'] else 'lost'} it"]
        if me["pp"] >= 3:
            t.append("SCORED 3+ on the power play last game")
        if me["pa"] >= 3:
            t.append("GAVE UP 3+ power-play goals last game")
        if th and th["pp"] >= 2 and me["pp"] < 2:
            t.append("ACROSS a team that scored 2+ on the power play last game")
        if th and th["pa"] >= 2 and me["pa"] < 2:
            t.append("ACROSS a team that gave up 2+ power-play goals last game")
        return t
    cells(O, fin, rk, flags, need_both=False)


# ------------------------------------------------------------------ S8 / S9 the game after a free-throw parade
def parade(lg, tag, title, big, gap, days, d1_only=False):
    tb = teambox(lg)

    def feat(p, t, o):
        b = tb.get(p["id"]) or {}
        me = pair((b.get(str(t)) or {}).get("freeThrowsMade-freeThrowsAttempted"))
        op = pair((b.get(str(o)) or {}).get("freeThrowsMade-freeThrowsAttempted"))
        if not me or not op:
            return None
        return {"fta": me[1], "ofta": op[1], "ftm": me[0]}
    fin, rk = spot(lg, feat, days, d1_only)
    O = h.Out(tag, BT, BH)
    for ln in title.split("\n"):
        O.p(ln)

    def flags(me, th, side, g):
        t = []
        if not me:
            return t
        t.append("BASE with a last-game box")
        for name, ok in ((f"LIVED AT THE LINE last game ({big}+ attempts)", me["fta"] >= big),
                         (f"PUT THEM ON THE LINE last game ({big}+ attempts against)", me["ofta"] >= big),
                         (f"WON THE WHISTLE last game (+{gap} attempts or more)", me["fta"] - me["ofta"] >= gap),
                         (f"LOST THE WHISTLE last game (-{gap} attempts or worse)", me["fta"] - me["ofta"] <= -gap)):
            if ok:
                t += [name, f"{name}, {where(g, side)}", f"{name} and {'won' if me['won'] else 'lost'} it"]
        if me["fta"] >= big and me["fta"] and me["ftm"] / me["fta"] >= 0.85:
            t.append(f"LIVED AT THE LINE last game and made 85%+ of them")
        if th and th["fta"] - th["ofta"] >= gap and not me["fta"] - me["ofta"] >= gap:
            t.append("ACROSS a team that won the whistle last game")
        if th and th["fta"] - th["ofta"] <= -gap and not me["fta"] - me["ofta"] <= -gap:
            t.append("ACROSS a team that lost the whistle last game")
        return t
    cells(O, fin, rk, flags, need_both=False,
          totals=[("either side off a parade (for or against)",
                   lambda a, b: bool((a and max(a["fta"], a["ofta"]) >= big) or (b and max(b["fta"], b["ofta"]) >= big))),
                  ("both sides off a parade", lambda a, b: bool(a and b and max(a["fta"], a["ofta"]) >= big and max(b["fta"], b["ofta"]) >= big)),
                  ("neither side shot 15 last game", lambda a, b: bool(a and b and a["fta"] <= 15 and b["fta"] <= 15))])


# ------------------------------------------------------------------ S10 the game after one man's 30-point night
def s10():
    lg = "ncaab"
    bx = lib.box_rows(lg)

    def feat(p, t, o):
        rows = (bx.get(p["id"]) or {}).get(str(t))
        if not rows:
            return None
        pts = sorted((lib.num(r["st"].get("points")) or 0 for r in rows), reverse=True)
        tot = sum(pts)
        if not pts or tot < 30:
            return None
        return {"top": pts[0], "share": pts[0] / tot}
    fin, rk = spot(lg, feat, 8, d1_only=True)
    O = h.Out("s10_ncaab_after_a_30_point_night", BT, BH)
    O.p("S10 - COLLEGE HOOPS: THE GAME AFTER ONE MAN'S 30-POINT NIGHT (the player box's points in the team's LAST game, a D1")
    O.p("  game inside 8 days: a man with 30+ / 35+; the mirror: nobody over 12 - a balanced night; 2021-26, train 2021-23 /")
    O.p("  held 2024-26). The NBA star's 40-point game is a tracker lead; the season's points by man were read 11/25 - one")
    O.p("  man's big night as a spot never.")
    f0 = std_flags("OFF A 30-POINT NIGHT from one man", lambda m: m["top"] >= 30, lambda m: m["top"] <= 12, "OFF A BALANCED NIGHT (nobody over 12)")

    def flags(me, th, side, g):
        t = f0(me, th, side, g)
        if me and me["top"] >= 35:
            t.append("OFF A 35-POINT NIGHT from one man")
        if me and me["top"] >= 30 and me["share"] >= 0.4:
            t.append("OFF A 30-POINT NIGHT that was 40%+ of the team's points")
        return t
    cells(O, fin, rk, flags, need_both=False)


if __name__ == "__main__":
    TP = ("{} - {}: THE GAME AFTER A FREE-THROW PARADE (the team box's free-throw attempts in the team's LAST game, within {} days{}:\n"
          "  {}+ attempts for / against, the whistle won or lost by {}+; 2021-26, train 2021-23 / held 2024-26). The season's whistle\n"
          "  was read (10/23, 11/4, 11/23 S8); one night as a spot never.")
    RUN = {
        "s1nfl": lambda: s1("nfl"), "s1ncaaf": lambda: s1("ncaaf"), "s1ncaab": lambda: s1("ncaab"),
        "s2": s2,
        "s3nfl": lambda: s3("nfl"), "s3ncaaf": lambda: s3("ncaaf"),
        "s4": s4,
        "s5nfl": lambda: s5("nfl"), "s5ncaaf": lambda: s5("ncaaf"),
        "s6nfl": lambda: s6("nfl"), "s6ncaaf": lambda: s6("ncaaf"),
        "s7": s7,
        "s8": lambda: parade("nba", "s8_nba_free_throw_parade", TP.format("S8", "NBA", 4, "", 35, 15), 35, 15, 4),
        "s9": lambda: parade("ncaab", "s9_ncaab_free_throw_parade", TP.format("S9", "COLLEGE HOOPS", 8, ", both teams Division I", 30, 12), 30, 12, 8, d1_only=True),
        "s10": s10}
    for a in sys.argv[1:] or list(RUN):
        RUN[a]()
