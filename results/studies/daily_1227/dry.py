"""12/27 daily studies - the board check: a DRY RUN of a day's 8 AM board through sports.post_board itself, offline off
the files as they stand (the tools/board_preview.py setup - nothing real is written), with THE CORE BOARD's three
switches ON from a given day or OFF. No injury feed offline: every team on the slate reads "nobody listed" (so the
injury holds and the sure-out rule are NOT exercised here - their tests are). The day's own posted picks are left out
of the copy so the board builds from nothing.
python results/studies/daily_1227/dry.py 2026-12-28 on|off [HH:MM PT] [noholds]"""
import copy
import json
import os
import sys
import tempfile
from datetime import datetime, timezone

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports  # noqa: E402
import sports_data as sd  # noqa: E402
import sports_players as sp  # noqa: E402
import sports_model as sm  # noqa: E402
import sports_verify, sports_gameday, sports_leads  # noqa: E402,E401
sports_verify.ON[0] = False
sports_gameday.ON[0] = False

day_iso, mode = sys.argv[1], sys.argv[2]
hh, mm = (int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else "8:00").split(":"))
day = datetime.strptime(day_iso, "%Y-%m-%d").date()
at = datetime(day.year, day.month, day.day, hh, mm, tzinfo=sports.PT).astimezone(timezone.utc)
for name in ("SLATE_PATH", "PICK_CHECK_PATH", "LEAN_SIDES_PATH", "LOCK_MISS_PATH"):
    setattr(sports, name, os.path.join(tempfile.mkdtemp(), name.lower() + ".json"))
sports_leads.log = lambda *a, **k: None
sports_leads.grade = lambda *a, **k: None
sports.announce_pick = lambda pk: None
sports.HOLD_DAYS = set()
frm = day_iso if mode == "on" else None
sports.CORE_FROM = sports.FLOOR_FALLBACK_OFF_FROM = sports.OPP_OUT_SURE_FROM = frm
games = sd.load_games()
sports.PRICE_CLOCK = max(datetime.strptime(g["odds_time"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)
                         for g in games.values() if g.get("odds_time"))       # the newest price on file = "now"
inj = {}
for g in games.values():
    if g["start"] > "2026-12-01":
        inj.setdefault(g["league"], {}).update({g["home"]: [], g["away"]: []})
sd.fetch_injuries = lambda lg: inj.get(lg)
model = copy.deepcopy(sports._load("model.json", {"params": {}, "log": []}))
(model.get("board_ran") or {}).pop(day_iso, None)
if len(sys.argv) > 4 and sys.argv[4] == "noholds":         # the injury holds' memory wiped too (nobody is listed offline,
    model["hold_seen"] = {}                                # so a remembered hold would sit on its first clean read)
    model["second_night_seen"] = {}
picks = [p for p in copy.deepcopy(sports.dedupe_picks(sports._load("picks.json", []))) if p.get("date") != day_iso]
sp.CACHE = sp.load()
sm.KEY_EDGE = sp.key_edges(games, sp.CACHE)
sports.load_states(games)
print(f"== DRY RUN {day_iso} at {hh}:{mm:02d} PT, the core board {mode.upper()} (switches {frm}); prices as of {sports.PRICE_CLOCK:%m-%d %H:%M} UTC")
new = sports.post_board(games, model, picks, at, day, force=False)
print(f"== POSTED: {len(new)}")
for pk in new:
    leg = pk["legs"][0]
    print(f"   {pk['kind']:5s} {leg['league']:6s} {sports.leg_label(leg)} ({leg['odds']:+d}) vs {leg.get('opp')} - {sports.units_for(pk):g}u"
          f"{' ⭐' if pk.get('best') else ''} lean={pk.get('lean')} tags={[k for k in ('floor', 'nba_fav', 'ncaab_play', 'stack_play', 'max_play', 'gap', 'dog_play') if pk.get(k)]}")
    for x in leg.get("breakdown") or []:
        print("        |", x)
    print("        why:", leg.get("why_line"))
for w in picks:
    if w["date"] == day_iso and w["status"] == "waiting":
        print("   WAITING", w["kind"], w.get("waiting"))
print("== pick check:", json.dumps([{k: r[k] for k in ("kind", "team", "odds", "held", "why")} for r in sports.LAST_PICK_CHECK or []], ensure_ascii=False))
print("== board_ran stamp:", sports.board_ran(model, day_iso))
