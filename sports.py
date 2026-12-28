"""THE D503 SPORTS ENGINE - daily picks board (PAPER only: pretend $100 per pick, no real bets).

Every hour (GitHub Actions, .github/workflows/sports.yml):
  1. sync games, scores and odds for NFL, NBA, MLB, NHL from ESPN;
  2. grade finished picks;
  3. retrain on new results, pull injuries, and post the board (2-leg, 3-leg, lock, dog of the day): from 6pm
     Pacific the night before, each play goes up once its games' key news is known (3h before at the latest);
  4. rebuild the phone dashboard (docs/sports/index.html).

    python sports.py            # one cycle
    python sports.py --repick   # redo today's board (e.g. after a rules change)
    SPORTS_POST_NOW=1 python sports.py   # post every play right now
"""
import itertools
import copy
import json
import os
import re
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import sports_breakdown
import sports_data as sd
import sports_model as sm
import sports_players as sp
import sports_form
import sports_goalies
import sports_news
import sports_weather

DATA = sd.DATA
PT = ZoneInfo("America/Los_Angeles")
START_BANKROLL = 100000.0     # the owner, 10/22: a sharp's roll - $100,000, 1 unit = $1,000 (was $1,000)
STAKE = 100.0
HOLD_DAYS = set()                   # boards on hold (none): used 9/28 while the new lock/lean rules (tools/tier_study.py) shipped - never
                               # post under rules the study showed are weak (the owner, 9/28)
FORCE_LOCK = False             # the owner, 10/2 ("there doesn't always have to be a lock ... you make the call"): a Lock
#                                only when the engine's read really beats the price (the full Lock test or backup_lock);
#                                the forced backup (near_lock - its read under the price) lost 17% flat over 78 replay
#                                days. No Lock = the board says so; the Dog and the leans still go up.
BOARD_EARLY_MIN = 40          # a run that starts 7:40+ PT pulls everything, then waits and posts at 8:00 sharp
POST_FROM_HOUR_PT = 8          # a day's plays go up from 8am Pacific ON GAME DAY (the owner, 9/28, after the line study:
                               # closing lines pick more winners - NFL 68% vs 61% early - so the engine watches the lines
                               # and the news overnight and posts off the sharpest numbers; tennis posts at 8am too, since 9/29)...
DEADLINE_MIN = 180             # ...as soon as everything that matters is known; if it never is, at the latest
                               # 3 hours before the play's first game (then only from games that are settled).
                               # A posted play is final: it never changes.
MIN_LEAD_MIN = 35              # only games starting at least this long after the pick is made (11/18, the owner on the
#                                Hornets / Lakers over: "It didn't post before the game" - decided 7:34 PM PT, on the page
#                                7:46, tip 8:00: a run takes ~12 minutes to reach the page, and people need time to bet)
MIN_KNOWN = 5                  # both teams need this many rated games
MAX_FAV = -150                 # never a huge favorite: no moneyline leg shorter than this
LOCK_MAX_FAV = -120            # lock of the day: a moneyline no shorter than -120
LOTD_MAX_ML = MAX_FAV            # the Lock of the Day: the engine's most confident pick on the whole board, same -150 cap
                               # as every other pick (the owner, 9/28: -150s hit more often than -135s, so it has to match)
PLUS_LOCK_MAX = 125            # a lock is never plus money past +125 (over that = VALUE)


LOTD_P = 0.60                  # a one-game day's lone pick is only called the Lock of the Day at 60%+ to win
DOG_MIN = 100                  # dog of the day: a plus-money underdog...
BIG_DOG = 200                  # ...a big dog (+200 and up) is never declined when it triggers: a real shot and major value:
BIG_DOG_MIN_P = 0.22           #    at least a 22% win chance on our numbers,
BIG_DOG_EXTRA_EDGE = 0.05      #    and value at least 5 points better than the best regular dog on the slate
MIN_EDGE = 0.01                # NEVER a filler: every leg, lock and dog must be real value on our numbers (1%+)...
                               # ...and have at least one reason; not enough of them on the slate = no play today
MAX_EXTRA_OUT = 1              # never back the more banged-up team: at most 1 more player out than the opponent
KINDS = [("lock", "Lock of the Day"), ("dog", "Dog of the Day"),     # posted in this order (then the unit plays
         ("solo", "One-Game Pick")]                                      # and the leans - post_board); one-game days: solo
# THE OWNER, 10/1: "post straight bets with our units - the viewer builds his own parlay." No more 2-/3-/4-leg parlays
# (the ladder went 1 for 8 - its legs shared, one loss sank them all; the same legs straight went 11-6). Every real
# value play goes up STRAIGHT with its units (kind "play", MAX_PLAYS a day), and leans for the viewers (kind "lean", no
# units, in the record as 🟡). The parlays already posted stay in the history. (the 8-leg retired 2026-09-28)
MAX_PLAYS = 10 ** 6            # unit plays a day besides the Lock and the Dog: NO CAP (the owner, 10/4: "if the engine
#                                finds more picks, however many is fine") - every one still has to beat its price, never a filler
BOARD_TARGET = 5               # the owner, 10/1: "we need five picks" - the unit plays first, then leans fill the board
MAX_LEANS = BOARD_TARGET       #   to 5 (no units, in the record), the engine's best side in the biggest games
LEAN_PICK_P = 0.50             # a viewer lean: the side the engine leans to (never one its own read is fighting)
LEAN_PER_SPORT = 2             #   - at most 2 leans from one sport ("not five hockey games")
NHL_FAV_BAND = (-150, -130)    # the owner, 10/1 (the Red Wings at -142, after the Astros / Flyers): a hockey favorite
NHL_FAV_EDGE = 0.03            #   -130..-150 needs the engine's own read 3%+ over the price to be the Lock or a lean
# 8-leg: moneylines and spreads, every day across all sports (no big favorite: a favorite shorter than -150 only gets
# in on the spread). Value legs first; on a slate short on value the likeliest legs fill it. Over/unders stay out
# until the engine has studied totals.


# ---------------------------------------------------------------- state files
def _load(name, default):
    p = os.path.join(DATA, name)
    if not os.path.exists(p):
        return default
    with open(p) as f:
        data = json.load(f)
    if name == "picks.json":                                 # a parlay never carries the same game twice
        for pk in data:
            seen, legs = set(), []
            for leg in pk.get("legs") or []:
                if leg.get("game_id") not in seen:
                    seen.add(leg.get("game_id"))
                    legs.append(leg)
            pk["legs"] = legs
        strip_leans(data)                                    # 🚫 11/16: no leans, ever (LEANS_GONE)
    return data


NEVER_PULL_FROM = "2026-11-16"   # 📌 ONCE A PLAY IS POSTED, IT STAYS - NEVER PULLED (the owner, 11/16: "don't pull Minnesota
#   because we're not pulling plays anymore. Once a play is posted, it stays. Otherwise, we look like some clowns.").
#   A pre-post check may still stop a play BEFORE it posts (rule_check / pick_checks / the card check - that is how the
#   board stays honest) and a posted card's words may update (🔄 Update lines, card fixes) - the play itself, its side,
#   price and units, stays on the board and in the record, and it is graded. For board picks dated from this day:
#   --repick never clears a posted pick, rule_check only flags a pick that was already up, and the save itself puts
#   back any posted pick the list lost (keep_posted). The one thing still removed is a second COPY of a bet we still
#   hold (dedupe_picks - two jobs posting at once, the Dog upgrade's stale copy). Early plays: sports_early.NEVER_PULL_AT.


LEANS_GONE = True   # 🚫 NO LEANS - TAKEN OUT OF EXISTENCE (the owner, 11/16: "Let's remove the leans in the leans record ...
#   basically taking the leans out of existence"). The engine posts no lean (no viewer leans, no lean fallback in a
#   Lock / Dog / play slot, no lean on a Monday / Thursday football game - a night game gets a pick only when it's a
#   unit play), the 🟡 Leans record is gone, and every lean already in picks.json comes off the board and out of the
#   results (kept only in data/sports/leans_removed.json, out of sight). A pick with units is never a lean here.
LEANS_ARCHIVE = "leans_removed.json"


def is_lean_pick(p):
    """A posted NO-UNITS lean: flagged a lean (or every leg lean-tier) and carrying no units. Parlays (no units by rule)
    and waiting slots are never leans; a ½u 'confident lean' of 10/1-10/2 carries units, so it is a unit play."""
    if not isinstance(p, dict) or p.get("status") == "waiting" or not p.get("legs") or p.get("kind") in PARLAY_KINDS:
        return False
    legs = p.get("legs") or []
    flagged = bool(p.get("lean")) or p.get("kind") == "lean" or all(l.get("tier") == "lean" for l in legs)
    if not flagged:
        return False
    try:
        return not units_for(p)
    except Exception:                                        # (an odd old row: no units known = treat as a lean)
        return True


OWNER_REMOVED = (("2026-11-18", "ncaab:401911377", "gap"),)   # ✋ posted picks the OWNER said to take down (his explicit OK -
#   CLAUDE.md "never change a posted pick without the owner's explicit OK"): 11/18, Charleston So +114 posted twice, the 🔍
#   gap play 2u and the dog slot 2u on the same dog - the owner: "There's a duplicate play" / "Fix it". The gap play copy
#   comes off (the dog slot play stays, 2u, counted once). (date, game, kind) - kind: gap / slot / the pick's kind.


def owner_removed(p):
    """Is this one of the posted picks the owner said to take down (OWNER_REMOVED)?"""
    if not isinstance(p, dict) or not p.get("legs"):
        return False
    k = "gap" if p.get("gap") is not None else "slot" if (p.get("ncaab_play") or {}).get("slot") == "dog" else p.get("kind")
    return any(p.get("date") == d and (p["legs"][0] or {}).get("game_id") == gid and k == kind for d, gid, kind in OWNER_REMOVED)


def strip_leans(rows):
    """🚫 11/16: take every no-units lean out of `rows` IN PLACE (callers hold the list) -> the leans taken out, which
    go to data/sports/leans_removed.json (out of sight, never on the page or in a record)."""
    if not isinstance(rows, list):
        return []
    gone = [p for p in rows if (LEANS_GONE and is_lean_pick(p)) or owner_removed(p)]
    if gone:
        rows[:] = [p for p in rows if p not in gone]
        try:
            p_ = os.path.join(DATA, LEANS_ARCHIVE)
            old = json.load(open(p_)) if os.path.exists(p_) else []
            key = lambda q: (q.get("date"), q.get("kind"), q.get("round"), tuple(l.get("game_id") for l in q.get("legs") or []))
            have = {key(q) for q in old}
            old += [q for q in gone if key(q) not in have]
            with open(p_ + ".tmp", "w") as f:
                json.dump(old, f, indent=1, sort_keys=True)
            os.replace(p_ + ".tmp", p_)
        except (OSError, ValueError, TypeError) as e:
            print(f"lean archive failed: {str(e)[:80]}")
    return gone


BOARD_RAN_KEEP = 4             # days of "the board ran" stamps kept in model.json


def board_ran(model, iso):
    """🚫 11/17 sweep: when today's board was first BUILT ('YYYY-MM-DDTHH:MMZ', None = not yet) - model["board_ran"].
    With no leans a board can go up with nothing on it, and nothing in picks.json says it ran: the page kept saying
    "picks drop at 8 AM" all day, the bug check kept re-starting the engine ("main board not up") and the day's first
    play, found later, was treated as the 8 AM board (no phone ping)."""
    try:
        return ((model or {}).get("board_ran") or {}).get(iso)
    except AttributeError:
        return None


HOLD_TWO_READS_FROM = "2026-12-04"   # 🩹 12/3 daily studies (the board check): AN INJURY HOLD NEEDS TWO CLEAN READS IN A ROW.
HOLD_MEMORY_H = 72                   # The hockey "2+ out" no-units hold (hurt) reads THIS run's injury feed and nothing
#   else. Two days running a held hockey dog posted in the ONE run its men were missing from the read: 12/2 the
#   Penguins +114 2u (held at four runs in a row from 8:00 - "missing Egor Chinakhov, Nick Robertson" - clean at 11:15,
#   it posted, and held again from the next run on); 12/3 the Red Wings +124 half a unit (held 12/1 "missing Mason
#   Appleton, William Wallinder", clean at the 8:00 board, it posted, and the same two men back on the report at 8:37 -
#   the card's own 🔄 lines say so). The 11/18 rule ("off the injury report needs two runs in a row" - Avdija) lived on
#   the posted CARD only; the hold before the post took one read's word. From the games of this Pacific day a side that
#   was held inside the last HOLD_MEMORY_H hours stays held on its FIRST clean read (the same men named, flagged
#   hurt_kept) unless one of them has played a game since; the second clean read in a row clears it. A hold kept one
#   read longer, never a pick changed: a posted pick is untouched (once posted, it stays), no read / price / size
#   moves, and a side that really got its men back posts one run later. The memory rides in model.json ("hold_seen" -
#   the board_ran pattern: a test or a preview that does not save the model writes nothing). None = off.


HOLD_CLEAN_SPAN_FROM = "2026-12-20"   # ⏳ 12/19 daily studies (the board check): THE TWO CLEAN READS MUST BE 90 MINUTES APART.
HOLD_CLEAN_SPAN_MIN = 90              # The 12/19 Lightning -148 half a unit: held 12/17 ("2 players out"), clean at the 16:00
#   UTC board (kept one read, as the 12/3 rule wants), clean again at 16:41 - the live watcher's grader, 41 minutes on, a
#   second job reading the same feed - and it posted; at 17:57 the feed listed Yanni Gourde and Emil Lilleberg (a man who
#   has not played since before 12/8 - he was never back) and the card's own update line named the #1 goalie Andrei
#   Vasilevskiy: the hold was back 76 minutes after the post. Eight sides came "off the report" in that one 16:00 read.
#   Two reads 41 minutes apart by two jobs are one look at a quiet feed, not two. From the games of this Pacific day the
#   second clean read clears a hold only when it comes HOLD_CLEAN_SPAN_MIN minutes or more after the first clean one
#   (the memory keeps "clean_at"); sooner = still held, the same men named. A hold kept a little longer, never a pick
#   changed: a posted pick is untouched, no read / price / size moves, a man in a box score since still clears it at
#   once, and a side that really got its men back posts on the first run 90 minutes on. None = any second read clears.


def hold_clean_short(rec, now, iso):
    """⏳ 12/19: is this second clean read too soon after the first one (under HOLD_CLEAN_SPAN_MIN minutes) to clear the
    hold? A memory with no "clean_at" (written before the rule) = no."""
    if not HOLD_CLEAN_SPAN_FROM or (iso or "") < HOLD_CLEAN_SPAN_FROM or not rec.get("clean_at"):
        return False
    try:
        first = datetime.strptime(rec["clean_at"][:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return False
    return (now - first).total_seconds() < HOLD_CLEAN_SPAN_MIN * 60


def hold_played_since(league, team_id, men, since):
    """Has one of `men` been in a box score of this team's that started after `since` ("YYYY-MM-DDTHH:MMZ")? Then he
    is back and the remembered hold is old news. Can't read the boxes = no."""
    try:
        for start, _, rows in sports_absences._games(league).get(str(team_id), []):
            if start > since and any(sports_absences.match(m, {sports_absences._nm(r["player"]) for r in rows})
                                     for m in men):
                return True
    except Exception:                                        # noqa: BLE001 - unknown is not "he played"
        pass
    return False


def hold_memory(cands, model, now, iso):
    """🩹 12/3: an injury hold needs two clean reads in a row (HOLD_TWO_READS_FROM). `cands` are this run's candidates
    with their "hurt" lists; the memory is model["hold_seen"] = {"<league>|<team id>": {"men", "at", "clean"}}. A side
    held inside HOLD_MEMORY_H hours whose list is empty on THIS read keeps the remembered list for this one read (its
    candidates get it back in "hurt", flagged hurt_kept) unless one of the men played since. Returns the kept keys."""
    if not HOLD_TWO_READS_FROM or (iso or "") < HOLD_TWO_READS_FROM or not isinstance(model, dict):
        return []
    seen = model.setdefault("hold_seen", {})
    stamp = now.strftime("%Y-%m-%dT%H:%MZ")
    by = {}
    for c in cands or []:
        if c.get("league") and c.get("team_id") is not None:
            by.setdefault(f"{c['league']}|{c['team_id']}", []).append(c)
    kept = []
    for key, cs in by.items():
        men = next((list(c["hurt"]) for c in cs if c.get("hurt")), None)
        if men:
            seen[key] = {"men": men, "at": stamp, "clean": 0}
            continue
        rec = seen.get(key)
        if not rec:
            continue
        if any(c.get("hurt_weighed") for c in cs):           # 🏒 12/15: not a clean read - the men are still on the report,
            seen.pop(key, None)                              # the hockey hold just no longer reads them (NHL_HOLD_KEY_FROM)
            continue
        try:
            then = datetime.strptime(rec["at"][:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
            age = (now - then).total_seconds() / 3600
        except (KeyError, TypeError, ValueError):
            age = 1e9
        lg, tid = key.split("|", 1)
        played = hold_played_since(lg, tid, rec.get("men") or [], rec.get("at") or "")
        if rec.get("clean") and not played and age <= HOLD_MEMORY_H and hold_clean_short(rec, now, iso):
            kept.append(key)                                 # ⏳ 12/19: the second clean read came too soon after the
            for c in cs:                                     # first - two reads of the same quiet feed are one read
                c["hurt"] = list(rec["men"])
                c["hurt_kept"] = True
            continue
        if age > HOLD_MEMORY_H or rec.get("clean") or played:
            seen.pop(key, None)                              # two clean reads in a row / old news / he played: cleared
            continue
        rec["clean"] = 1
        rec["clean_at"] = stamp
        kept.append(key)
        for c in cs:
            c["hurt"] = list(rec["men"])
            c["hurt_kept"] = True
    old = (now - timedelta(hours=HOLD_MEMORY_H)).strftime("%Y-%m-%dT%H:%MZ")
    for key in [k for k, v in seen.items() if (v.get("at") or "") < old]:
        seen.pop(key, None)
    return kept


def note_board_ran(model, iso, now):
    if not isinstance(model, dict):
        return
    ran = model.setdefault("board_ran", {})
    ran.setdefault(iso, now.strftime("%Y-%m-%dT%H:%MZ"))
    for k in sorted(ran)[:-BOARD_RAN_KEEP]:
        ran.pop(k, None)


def _posted_pick(p):
    return bool(isinstance(p, dict) and not (LEANS_GONE and is_lean_pick(p)) and not owner_removed(p) and p.get("status") != "waiting" and p.get("legs") and (p.get("date") or "") >= NEVER_PULL_FROM)


def _bet_held(p, rows):
    """Is this posted pick's bet still in `rows`? A straight pick: any pick that day on the same game (itself, its
    re-labelled copy after a Dog upgrade, the copy a double post left; the college hoops gap / dog-slot twin needs its
    own copy). A parlay: the same day + kind + round."""
    legs = p.get("legs") or []
    if len(legs) != 1:
        return any(q.get("status") != "waiting" and q.get("date") == p.get("date") and q.get("kind") == p.get("kind")
                   and (q.get("round") or 1) == (p.get("round") or 1) for q in rows)
    tw = (p.get("ncaab_play") or {}).get("slot") == "dog" or p.get("gap") is not None
    for q in rows:
        if q.get("status") == "waiting" or q.get("date") != p.get("date"):
            continue
        if any(l.get("game_id") == legs[0].get("game_id") for l in q.get("legs") or []):
            if not (tw and len(q.get("legs") or []) == 1 and ncaab_twin(p, q)):
                return True
    if p.get("kind") in ("lock", "dog"):                     # (one Lock / Dog a round - one_per_game's own second key: the
        return any(q.get("status") != "waiting" and q.get("date") == p.get("date") and q.get("kind") == p.get("kind")   # copy
                   and (q.get("round") or 1) == (p.get("round") or 1) for q in rows)   # a double post left is that bet's)
    return False


def keep_posted(picks, before):
    """📌 The 11/16 rule's net: every POSTED pick in `before` (the file as it stands) whose bet `picks` no longer holds
    goes back in, as it was (in place: `picks` is the list about to be saved). -> the picks put back."""
    back = []
    for p in before or []:
        if _posted_pick(p) and not _bet_held(p, picks) and not _bet_held(p, back):
            back.append(p)
    for p in back:
        picks.append(p)
        print(f"📌 PICK KEPT: the posted {p.get('kind')} {(p.get('legs') or [{}])[0].get('team')} "
              f"{(p.get('legs') or [{}])[0].get('odds')} of {p.get('date')} was missing from the save - once a play is "
              "posted, it stays (the owner, 11/16)", flush=True)
    return back


def _save(name, obj):
    p = os.path.join(DATA, name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if name == "picks.json" and isinstance(obj, list):
        strip_leans(obj)                                     # 🚫 11/16: no leans, ever (LEANS_GONE)
    if name == "picks.json" and isinstance(obj, list) and os.path.exists(p):   # 📌 11/16: never saved off the board
        try:
            with open(p) as f:
                keep_posted(obj, json.load(f))
        except (OSError, ValueError, TypeError, AttributeError) as e:
            print(f"keep_posted failed: {str(e)[:80]}")
    with open(p + ".tmp", "w") as f:
        json.dump(obj, f, indent=1, sort_keys=True)
    os.replace(p + ".tmp", p)


def american(dec):
    return round((dec - 1) * 100) if dec >= 2 else round(-100 / (dec - 1))


ANNOUNCE_PINGS = False     # the owner, 9/30: "the only notifications should be the live plus money. That's it."


def announce_pick(pk):
    """🔔 A pick added after the day's board is already up (a replacement, a late add): a push to everyone with the
    dashboard's alerts on (the owner, 9/29). The 8 AM board itself doesn't ping anybody."""
    try:
        name = dict(KINDS).get(pk["kind"], "Pick")
        legs = pk.get("legs") or []
        what = f"{leg_label(legs[0])} ({fmt_american(legs[0]['odds'])})" if len(legs) == 1 else \
            f"{len(legs)}-leg parlay ({fmt_american(pk['american'])})"
        title = f"🆕 NEW PICK: {what}"
        body = f"{name} just went up on the board. Tap in." if len(legs) == 1 else \
            f"{name}: " + ", ".join(leg_label(l) for l in legs)[:180]
        if ANNOUNCE_PINGS:
            sd.web_push(None, title, body)
        print(f"   announced: {title}" + ("" if ANNOUNCE_PINGS else " (no ping: only live plus money pings)"))
    except Exception as e:                                           # noqa: BLE001 - an alert never breaks the board
        print(f"   announce failed: {str(e)[:80]}")


def fmt_american(a):
    return f"+{a}" if a > 0 else str(a)


def leg_label(leg):
    return f"{leg['team']} " + ("ML" if leg["market"] == "ml" else f"{leg['line']:+g}")


# ---------------------------------------------------------------- candidates
SHARP_ON, SHARP_KEEP = 0.08, 0.04   # 💸 the "sharp money moving this way" reason: on at a 0.08 move from the open, and once
#                                     on it stays on until the move drops under 0.04 (10/23, the owner on Wyoming: +190 open
#                                     -> +170 had it, a +170 -> +180 wobble killed it and the 2u Dog with it - "that doesn't
#                                     make sense"). The replay (2023-26) kept the named-reason rule: gated dogs with NO
#                                     reason went 84-132, -7.9% - only the knife-edge goes. The 0.04-0.08 band ran flat.
SHARP_FIRED_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "sports", "sharp_fired.json")
_SHARP = {"fired": None, "dirty": False}


def sharp_fired(gid, side, mark=False):
    """Has this game's side had the sharp-money reason on an earlier run? mark=True records that it has."""
    if _SHARP["fired"] is None:
        try:
            with open(SHARP_FIRED_PATH) as f:
                _SHARP["fired"] = set(json.load(f))
        except (OSError, ValueError):
            _SHARP["fired"] = set()
    key = f"{gid}|{side}"
    if mark and gid and key not in _SHARP["fired"]:
        _SHARP["fired"].add(key)
        _SHARP["dirty"] = True
    return key in _SHARP["fired"]


def save_sharp_fired():
    """Write the fired list (real runs only - the engine's run and the live job's quick pass; never a test / preview)."""
    if not _SHARP["dirty"]:
        return
    try:
        with open(SHARP_FIRED_PATH, "w") as f:
            json.dump(sorted(_SHARP["fired"])[-3000:], f)
        _SHARP["dirty"] = False
    except OSError as e:
        print(f"sharp list not saved: {e}")


STRONG_PTS = 15      # "the stronger team": the ratings' edge on this floor (Elo points, home edge in) at least this...
STRONG_RAW = 0       # ...AND the team itself rated over the other side (no home edge) by more than this (11/4)


def stronger_team(f, s, p_side=None):
    """🏀 11/4 (the owner on South Dakota +124 at home to N Kentucky, "the stronger team" on the card: "why would South
    Dakota be +124 underdogs if they're the better team? We're not smarter than the books"): the label fired off
    f["elo_pts"] alone - South Dakota's Elo sat 64 points UNDER N Kentucky's (1526 vs 1590) and the 100-point home
    edge turned that into +36 'stronger'. A home edge never makes the weaker team "the stronger team": the team itself
    has to be rated higher (elo_raw, STRONG_RAW), the floor edge has to hold (STRONG_PTS, as before), and when the
    engine's current read on the side is at hand (p_side - the board read, pulled to the market in college hoops' first
    10 games), that read has to have the team the likelier winner too: a side the engine reads under 50% is never
    "the stronger team" (South Dakota's read 43%, its efficiency read 40% - every read said N Kentucky)."""
    if f["elo_pts"] * s < STRONG_PTS or f.get("elo_raw", f["elo_pts"]) * s <= STRONG_RAW:
        return False
    return p_side is None or p_side >= 0.5


REST_REASON_FROM = "2026-11-16"   # 🛌 11/15 FABLE FULL ENGINE AUDIT: the owner's 11/15 card rule (sports_breakdown_v24.
#   REST_B2B_ONLY - in the NBA / college hoops / hockey / baseball rest is talked about ONLY on a back-to-back) took the
#   "better rested" LINE off the card, but the pick's named-reason gate still counted a 2-day rest gap as a reason in
#   those leagues - a pick could post on a reason its own card is no longer allowed to say (and hockey's read weighs
#   rest 0.011 a week - nothing; its real edge, the back-to-back, has its own reason). For games from this Pacific day
#   "better rested" is no named reason in those leagues; football keeps it. No unit pick since 10/20 stood on it alone.


TRAVEL_REASON_FROM = "2026-12-27"   # 🕐 12/26 daily studies (the board check + S1 - Minnesota +150 ½u, the daily floor's
TRAVEL_REASON_MIN = 0.6             #   fallback play, went up on ONE named reason, "opponent's body clock is off": a bowl in
#   Tempe, UCF two time zones from home and Minnesota one. The factor is the zones THEY crossed minus the zones WE
#   crossed, a third a zone, and the reason fired at 0.05 - any gap at all, a neutral site included - so one hour more
#   than us read as jet lag and the card said "Body-clock problems for UCF - they're off their home time zone" about
#   a game we flew to as well. The 11/11 check fixed the same claim on a card (Milwaukee -> Ann Arbor, one hour). S1
#   (results/studies/daily_1226/s1_body_clock_gap.py - every dog +100..+350 at the close 2018-26 by the gap, the
#   two college leagues being the ones whose fitted travel weight lets the reason fire): a gap of ONE zone is at its
#   price (college football 192 of 516 against 177.9, college hoops 761 of 2,009 against 736.0, the halves flipping);
#   at a NEUTRAL SITE a gap of two or more runs UNDER its price (66 of 211 against 77.3 in the five leagues, both
#   halves down; college football 4 of 19); the one place the claim holds is a college football HOME dog whose
#   visitor crossed two or more (62 of 139 against 48.3, both halves up). For a game on / after this Pacific day
#   "opponent's body clock is off" is a NAMED reason (and so a line on the card, and a reason a floor play can
#   stand on) only on a true home floor - never at a neutral site, where both teams travel - and only when the other
#   team crossed TWO OR MORE time zones more than we did (0.6 of the factor's thirds). The weight in the read is
#   untouched (the fit's business) - only the claim needs a real gap, like the cold (COLD_NAME_MIN) and the thin air
#   (ALT_REASON_MIN). A posted pick stays. None in TRAVEL_REASON_FROM = as before.


def travel_no_reason(gap, g):
    """🕐 12/26: True when "opponent's body clock is off" may not be SAID for game g - a neutral site, or a gap `gap`
    (the zones they crossed minus the zones we crossed, in thirds) under TRAVEL_REASON_MIN - for a game on / after
    TRAVEL_REASON_FROM. A game we can't date reads as before."""
    if not TRAVEL_REASON_FROM or not g:
        return False
    try:
        day = pt_day(g)
    except Exception:                                        # noqa: BLE001 - can't date it = the old rule
        return False
    if not day or day < TRAVEL_REASON_FROM:
        return False
    return str(g.get("neutral")) == "1" or gap < TRAVEL_REASON_MIN


ALT_REASON_MIN = 0.3   # 🏔️ 11/19 sweep: "altitude edge" is a NAMED reason (and a line on the card) only when the other
#   team really climbs - 300+ meters (about 1,000 feet) above its own home - and never at a neutral site, where both
#   teams climb. It fired at 50 meters: "UTEP gotta breathe 3,900 feet up" at New Mexico St (El Paso sits 3,700 feet
#   up), and in Mexico City it read "Mile-high problems for the 49ers" on a Vikings card because Minneapolis is 750
#   feet higher than San Francisco. The small weight in the own read is untouched (the fit's business); the WORDS and
#   the named-reason count are what this gates.


def rest_no_reason(league, g):
    """🛌 Is a plain rest gap NOT a named reason for this game (an every-other-night league, from REST_REASON_FROM)?"""
    try:
        import sports_breakdown_v24 as _v24
        return league in _v24.REST_B2B_ONLY and pt_day(g) >= REST_REASON_FROM
    except Exception:                                    # noqa: BLE001 - never blocks a read
        return False


BYE_REAL_FROM = "2026-11-16"     # 🛌 11/16 FABLE - EVERY FACT TRUE: the model's 'bye' input is "10+ days since the last
BYE_REAL_WEEKS = (2, 4)          # game", so a Thursday-to-Monday week (11 days) read "coming off a bye" - the 11/2 Bears
#   card: "A bye week for the Bears last week" (they beat the Patriots 30-24 on Thursday 10/22 and played Monday 11/2 -
#   no bye), and a team in its season opener against one that played week 0 read the same. From games on this date the
#   NAMED reason "coming off a bye" (and so every bye line on a card) stands only when a whole football week (Tuesday to
#   Monday) passed with no game: the side's last game sits 2-4 football weeks back (a Sunday then a Thursday 11 days
#   later IS a bye; a Thursday then a Monday 11 days later is not). The learned weight still counts what it was fit on.
#   "9999" = off.


def real_bye(f, s, g):
    """Is the side (s = +1 home / -1 away) really off a bye - a whole football week with no game before this one? Before
    BYE_REAL_FROM, or with no day count on the features: the old reading (True). A season opener: never."""
    if pt_day(g) < BYE_REAL_FROM:
        return True
    d = f.get("days_home" if s > 0 else "days_away", "none")
    if d == "none":
        return True
    if d is None:
        return False
    try:
        import sports_breakdown_v24 as _v24
        start = datetime.strptime(g["start"][:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
        wk = _v24._week(start) - _v24._week(start - timedelta(days=d))
    except Exception:                                    # noqa: BLE001 - can't tell = no bye talk
        return False
    return BYE_REAL_WEEKS[0] <= wk <= BYE_REAL_WEEKS[1]


REASON_TRUTH_FROM = "2026-11-16"   # 🧾 11/16 FABLE - WHY WE LOSE (results/studies/forensics_1116/): A REASON THE CARD'S OWN
#   TRUTH RULE DELETES NEVER PICKS A PLAY. The 10/15 truth audit takes "revenge game" off a card when the two teams' last
#   meeting is over a season back (sports_breakdown_v24.REVENGE_DAYS - "never a 2023 game") - but it ran in the card
#   writer, AFTER the board had chosen the pick: the floor's "a named reason" gate, good() and the Lock pool all read the
#   label first. The 11/16 Monday board, re-built with the Ravens' fill-in QB read as unknown: the Chargers +185 floor
#   play's one named reason became "revenge game" (their last meeting: 11/25/2024), the card then dropped it, and a ½u
#   play would have posted with NO named reason - "no floor play without a named reason, ever". For a game on / after this
#   Pacific day the label is dropped where the reasons are built (candidates), and the pre-post check holds a floor play
#   left with no named reason (pick_checks "reasons"). The model's weight on the last meeting is untouched (a weight,
#   never a named reason by itself). "9999" = the card writer alone.


def stale_revenge(games, g):
    """🧾 True = "revenge game" is no named reason for this game: the two teams' last finished meeting is over
    REVENGE_DAYS back, or not on file (the card's own 10/15 truth rule, read where the reasons are built)."""
    try:
        import sports_breakdown_v24 as _v24
        pair, lg, start = {g["home"], g["away"]}, g.get("league"), g.get("start") or ""
        last = max((x["start"] for x in games.values() if x.get("league") == lg and x.get("status") == "final"
                    and {x.get("home"), x.get("away")} == pair and (x.get("start") or "") < start), default=None)
        if last is None:
            return True
        return (_v24._t(start) - _v24._t(last)).days > _v24.REVENGE_DAYS
    except Exception:                                    # noqa: BLE001 - can't tell = the card writer's check still runs
        return False


def true_reasons(reasons, games, g):
    """🧾 11/16: the named reasons a side keeps where they are built - never "revenge game" off a meeting the card's
    truth rule won't name (stale_revenge), for a game on / after REASON_TRUTH_FROM."""
    if "revenge game" in reasons and games is not None and pt_day(g) >= REASON_TRUTH_FROM and stale_revenge(games, g):
        return [r for r in reasons if r != "revenge game"]
    return reasons


def _reasons(side, f, g, league, params, p_side=None):
    """Short plain-English reasons the engine likes this side, strongest first. p_side = the engine's current read
    on the side when known (the stronger-team label needs it on its side - 11/4)."""
    s = 1 if side == "home" else -1
    out = []
    # (10/15 truth audit) a factor is a REASON only when the engine really counts it FOR the side: the learned weight
    # on 'form' is negative in the NFL / NHL / hoops (a hot team is over-priced) and on 'key' in the NHL - yet cards said
    # "hotter recent form" / "they're the hotter team" (a 0-4 Titans side) and "hotter goalie" while the read subtracted
    # for it. A factor the model weighs against the side, or not at all, is never its reason.
    w = (params or {}).get("weights", {})

    def counts(name):
        return w.get(name, POS_BY_DEFAULT.get(name, 0.0)) > 0
    if stronger_team(f, s, p_side):                 # (11/4: rated higher itself, the floor edge, the read on its side)
        out.append((f["elo_pts"] * s / 40, "the stronger team"))
    if f["form"] * s >= 0.08 and counts("form"):
        out.append((f["form"] * s * 4, "hotter recent form"))
    if f["rest"] * 7 * s >= 2 and counts("rest") and not rest_no_reason(league, g):   # a real rest gap only (one extra
        #   day means nothing; 11/15 audit: in the every-other-night leagues never a reason at all - REST_REASON_FROM)
        out.append((f["rest"] * 7 * s / 3, "better rested"))
    if f["b2b"] * s > 0 and counts("b2b") and rest_gap_ok(league, g, side):   # 😮‍💨 12/27: both played yesterday = no edge
        out.append((0.8, "opponent on a back-to-back"))
    if f["inj"] * 5 * s >= 1 and counts("inj"):
        out.append((f["inj"] * 5 * s / 3, "opponent missing key players"))
    mv = sm.line_move(g) * s
    if mv >= SHARP_ON or (mv >= SHARP_KEEP and sharp_fired(g.get("id"), side)):   # (10/23: a buffer, never a knife-edge)
        out.append((mv * 5, "sharp money moving this way"))
        if mv >= SHARP_ON:
            sharp_fired(g.get("id"), side, mark=True)
    # situational patterns: only when 10 seasons of results say the pattern helps this side
    for name, label in (("revenge", "revenge game"), ("letdown", "letdown spot for the opponent"),
                        ("bye", "coming off a bye"), ("short", "opponent on a short week")):
        if f.get(name, 0) * s > 0 and w.get(name, 0) >= 0.1:
            if name == "bye" and not real_bye(f, s, g):      # (11/16: a Thursday-to-Monday week is no bye)
                continue
            out.append((0.4 + w[name], label))
    for name, label in (("alt", "altitude edge"), ("cold", "cold-weather edge"), ("weather", "nasty weather helps us"),
                        ("travel", "opponent's body clock is off")):
        if f.get(name, 0) * s > (COLD_NAME_MIN if name == "cold" else 0.05) and w.get(name, 0) >= 0.1:
            if name == "alt" and (str((g or {}).get("neutral")) == "1" or f.get(name, 0) * s < ALT_REASON_MIN):
                continue                                     # 🏔️ 11/19 sweep: see ALT_REASON_MIN
            if name == "travel" and travel_no_reason(f.get(name, 0) * s, g):
                continue                                     # 🕐 12/26 board check: see TRAVEL_REASON_MIN
            out.append((0.4 + w[name] * abs(f[name]), label))
    if w.get("letdown", 0) <= -0.1 and f.get("letdown", 0) * s < 0:      # blowout winners keep rolling (NFL/NBA)
        out.append((0.4 - w["letdown"], "rolling off a blowout win"))
    if f.get("key", 0) * s >= 0.4 and counts("key"):
        out.append((f["key"] * s, {"mlb": "better starting pitcher", "nhl": "hotter goalie"}.get(league, "better QB play lately")))
    out.sort(key=lambda r: -r[0])
    return [r[1] for r in out[:3]]


COLD_NAME_MIN = 10 / 30   # 11/12: the 'cold-weather edge' is NAMED (card: "a warm-weather team in a freezer") only when
#   the other side's home games run 10°F+ warmer than ours - it fired on a ~1.5°F gap and called the Commanders (Landover,
#   MD) a warm-weather team at the Giants. The weight in the read is unchanged; only the claim needs a real gap.


def absence_reasons(lg, absent_opp, depth_opp, n_out_me, n_out_opp, opp_name, ol=None):
    """🚑 10/28 (THE NAMED REASON - New Mexico St +130 passed every Dog check and sat on "no named reason"): the facts the
    engine's OWN read really counts for a side that _reasons could never see. _reasons reads the model's factor dict, and
    the "opponent missing key players" line there is ESPN's raw injury COUNT behind the learned 'inj' weight - negative
    in college (-0.12) and tiny everywhere, so it almost never fires. The absences that actually move the own read are
    sports_absences.penalty (the opponent's QB -8 / RB -3 / WR -3 in the NFL, QB -3 in college, the top scorer -9 in
    the NBA, -6 in the NHL) and the football depth weight (sports.depth_penalty) - both moved the read and neither was
    ever a named reason. A fact the read counts FOR the side is its reason; the card names who's out."""
    out = []
    pts, who = absent_opp if absent_opp else (0.0, [])
    if round(pts * 100) >= 1 and who:                 # (11/12: a fact that no longer moves the read is not its reason)
        out.append(f"opponent missing key players: {', '.join(str(w) for w in who[:3])} (their read -{round(pts * 100):g})")
    if depth_opp and n_out_opp > n_out_me:
        out.append(f"opponent the more banged-up side: {n_out_opp} regulars out to {n_out_me} for us")
    if ol and depth_opp:                              # 🧱 11/19: `ol` = (their starting linemen out, ours) - the thin line
        out.append(f"opponent's offensive line is short: {ol[0]} starting linemen out to {ol[1]} for us")
    return out


INJ_KEY_FROM = "2026-11-16"   # 🚑 11/15 FABLE FULL ENGINE AUDIT: "opponent missing key players" WAS A HEAD COUNT. The plain
#   label in _reasons fires when ESPN lists one more body Out / Doubtful across the way than on our side (f["inj"] - the
#   raw count sports.post_board stamps on the game): the 11/15 Steelers read called the Bengals short "key players" on one
#   safety plus four men on injured reserve since September - nobody the engine itself weighs. And it is a NAMED REASON:
#   it was the ONLY named reason on three ½u floor plays in a week (Sharks +120 11/9 won, Red Wings +142 11/12 lost, Heat
#   +160 11/14 won) - a floor play "never posts without a named reason", and no replay ever
#   saw this one (the replays run without injury reports), so the floor's record was earned without it. For games from
#   this Pacific day: (1) the plain label stands only when the opponent's STARTING QB / goalie is out (sd.team_key_out)
#   and the read names nobody - when sports_absences names who's out ("opponent missing key players: WR X (their read
#   -3)") that line IS the reason and the plain one beside it (the 11/12 Giants card carried both) is dropped; a head
#   count alone is no reason. (2) the count stamped on the game (the learned 'inj' weight's input) is out_count's - men
#   who actually play (the last 3 box scores), never a season-long absence - not every name on the list. "9999" = before.


def inj_count(g, side, injuries, day):
    """🚑 The count of a side's men out that post_board stamps on the game (the 'inj' factor's input): from INJ_KEY_FROM
    the men who actually play and are out (out_count - regulars by the box scores, no season-long absence), before it
    every Out / Doubtful name on the list."""
    if (day or "") >= INJ_KEY_FROM:
        return out_count(g, side, injuries)
    return len(sd.team_injuries((injuries or {}).get(g["league"]), g[side], g[f"{side}_name"]))


def key_label(reasons, opp_key_out, day):
    """🚑 11/15: the reasons with the plain "opponent missing key players" kept only when it's TRUE - the opponent's
    starting QB / goalie is out and no named-absence line already says who. Before INJ_KEY_FROM: as they were."""
    plain = "opponent missing key players"
    if (day or "") < INJ_KEY_FROM or plain not in reasons:
        return reasons
    if opp_key_out and not any(str(r).startswith(plain + ":") for r in reasons):
        return reasons
    return [r for r in reasons if r != plain]


def rest_gap_ok(league, g, side):
    """😮‍💨 12/27 (the Trail Blazers +105 Dog - "the Blazers played yesterday too ... That ain't no edge"): may this side
    claim "opponent on a back-to-back" - from sports_form.REST_GAP_FROM only when its OWN last game started
    sports_form.DAY_GAME_HOURS (36) or more before this one. No game row / no last game on file = the old answer."""
    try:
        return sports_form.rest_gap(g["start"], sports_form.hours_since(LAST_STARTS, league, g[side], g["start"]))
    except (KeyError, TypeError):
        return True


POS_BY_DEFAULT = {"form": 1.0, "rest": 1.0, "b2b": 1.0, "inj": 1.0, "key": 1.0}   # no learned weights at hand (a bare
#   call) = the old reading: the raw factor speaks for itself; with the model's weights, only a positive one does


def home_opener(games, g):
    """The home team's first regular-season home game of the season."""
    if (g.get("stype") or "") != "2":
        return False
    y, m = int(g["start"][:4]), int(g["start"][5:7])
    season0 = f"{y if m >= 7 else y - 1}-07-01"
    return not any(x.get("league") == g.get("league") and x.get("home") == g["home"] and x.get("stype") == "2"
                   and season0 <= x.get("start", "") < g["start"] for x in games.values())


def lost_last_in_series(games, g, side):
    """Playoffs: did this side lose the last game of this series (same two teams, the week before)?"""
    if (g.get("stype") or "") != "3":
        return False
    pair = {g["home"], g["away"]}
    prev = [x for x in games.values() if x.get("league") == g.get("league") and x.get("status") == "final"
            and {x.get("home"), x.get("away")} == pair and x.get("start", "") < g["start"]
            and x["start"][:10] >= (datetime.strptime(g["start"][:10], "%Y-%m-%d") - timedelta(days=7)).strftime("%Y-%m-%d")]
    if not prev:
        return False
    last = max(prev, key=lambda x: x["start"])
    try:
        hs, as_ = float(last["home_score"]), float(last["away_score"])
    except (KeyError, ValueError):
        return False
    winner = last["home"] if hs > as_ else last["away"]
    return winner != g[side]


HURT_OUT, HURT_UNSURE = 2, 4   # unweighed absences that take the money off a side (until every position is weighed)
NBA_HURT_WEIGHED = True        # 🏀 10/28 (the owner, a 12-game slate with ZERO NBA unit plays - the Clippers +154 sat "hurt:
#                                Rui Hachimura, Jordan Miller"): the NBA's absences are WEIGHED like football's (10/3-10/4),
#                                never a block - sports_absences.penalty already takes -9 off the own read for the top scorer,
#                                -11 for two of the top 3, so the 2+ out / 4+ questionable rule double-counted them. Hockey /
#                                baseball keep the rule (not studied). A team with no box scores keeps it too.
NBA_KEY_WAIT = True            # 🏀 10/28 (the owner: "Lendeborg is ass. He's not a factor"): an NBA pick waits only on a
#                                questionable / game-time KEY man - a top-3 scorer by the box scores or a verified starter
#                                (3+ of the last 10) - on either side. A rookie or the 12th man never holds the board.
NBA_PLAYS_THROUGH = True       # 🏀 10/30 (the owner / Ricky: "some guys are always questionable ... there's data on that"):
#                                a key man who PLAYS THROUGH a questionable tag (sports_questionable - 10+ times
#                                questionable on the official report, 85%+ played: 4 in 5 going forward, held out) or one
#                                ESPN's note calls probable is treated as PLAYING - no hold; his 1-in-5 chance to sit is
#                                weighed in the read (sports_absences.penalty). Every other key questionable (a coin flip:
#                                54.5% of 6,380 key men played) keeps the hold - betting before the news cost 8.4% when he sat.
# 🚑 FOOTBALL: BANGED UP IS A WEIGHT, NOT A BLOCK (the owner, 10/3: "just because a QB or a star is out or a team is too
# banged up doesn't necessarily mean no units. It all just depends."). The 10/4 study (our box scores 2021-26, a
# 'regular' by sports_absences.regulars on the team's prior games, missing = not in the game's box): a football side
# with 2+ regulars missing does NOT lose against its price (NFL -0.4 pts on 2,035, college +0.1 on 4,900 - the market
# has it), and the engine's own read isn't fooled by the non-key bodies (NFL +2.6, college +0.5 - the QB / RB / WR
# effect is already sports_absences.penalty). The one thing left: the NFL side with 2+ MORE regulars missing than its
# opponent ran -2.5 pts vs the price (667, 4 of 6 seasons - a lead, under 2 SE). So in football, with box scores to say
# who plays, the 2+ out / 4+ questionable block is OFF; the depth gap is a small, capped weight on the OWN read
# (never one factor decides): NFL ½ a point of win chance per regular more missing than the opponent, capped at 3;
# college 0 (nothing there). The card still names who's out (injury_line). No box scores = the old block (can't tell
# who plays). Hockey / hoops / baseball keep the block until their own study.
DEPTH_PTS = {"nfl": 0.005, "ncaaf": 0.0}    # win chance off the own read per regular more missing than the opponent
DEPTH_CAP = 0.03                             # ...at most 3 points, like the study angles' caps (STUDY_CAP / FAV_CAP)
# 📒 11/11 FABLE: THE BOOK (the owner, 11/11: "look at what our book does and how we make money ... run 10 studies and
# improve the engine"; SPORTS_FINDINGS "11/11 - FABLE: THE BOOK"; results/studies/book_1111/). Everything it wired
# starts with the 11/13 games (a game's Pacific day - pt_day), so no posted pick or graded record changes.
BOOK_1111_FROM = "2026-11-13"
DEPTH_PTS_1113 = {"nfl": 0.01, "ncaaf": 0.0}   # 🚑 THE NFL DEPTH WEIGHT IS 1 POINT A REGULAR (was ½); the 3-point cap
#   stays. Study 8 (s8_nfl_inj.py / s8b_nfl_dog.py - nflverse's public injury reports x snap counts x closing
#   moneylines, 2,421 games 2016-26, weeks 3+): a team's MISSING SNAPS = the snap share of its players listed Out /
#   Doubtful plus the regulars already on injured reserve (1.0 = one every-down starter). On top of a ratings-only
#   read one starter's worth is 1.1 points of win chance (held-out log loss 0.6376 -> 0.6315); on top of the CLOSING
#   line it still runs +0.6 / +1.6 a starter (train z +0.8 / held +2.0) - the market under-prices attrition a little.
#   The NFL dog +100..+350 missing 1+ starters' worth MORE than the favorite: -10.0% on 416 (2016-21) / -20.2% on 358
#   (2022-26), 8 of 11 seasons down, 2026 -14.8u; at 2+ it won 28.9% where the no-vig close said 33.5% (415), 9 of 11
#   seasons down. The 10/4 lead ("2+ more regulars out ran -2.5 pts vs the price, under 2 SE") measured a second way,
#   now past 3 SE. A WEIGHT on the own read, never a block - QB / RB / WR keep their own points (penalty).


def depth_weighed(g, side):
    """Is this side's depth WEIGHED (football, box scores say who plays; 10/28 the NBA too - NBA_HURT_WEIGHED, its top
    scorers weighed by sports_absences.penalty, the depth weight 0) rather than blocked (every other case)?"""
    if g["league"] not in DEPTH_PTS and not (g["league"] == "nba" and NBA_HURT_WEIGHED):
        return False
    import sports_absences
    return bool(sports_absences.regulars(None, g["league"], g[side], g.get("start") or "9"))


def depth_penalty(lg, n_me, n_opp, day=""):
    """Points of win chance off a football side's OWN read for being the more banged-up team (regulars out beyond the
    opponent's): DEPTH_PTS a head (DEPTH_PTS_1113 for a game on / after BOOK_1111_FROM - `day` is the game's Pacific
    day), capped at DEPTH_CAP; 0 in any other sport or when the opponent is just as thin."""
    if lg not in DEPTH_PTS:
        return 0.0
    pts = DEPTH_PTS_1113 if (day or "") >= BOOK_1111_FROM else DEPTH_PTS
    return min(DEPTH_CAP, round(pts[lg] * max(0, (n_me or 0) - (n_opp or 0)), 6))


# 🧱 11/19 FABLE - THE OFFENSIVE LINE (the owner on the Colts +525 at the Texans, both starting tackles + a starting corner
# + a defensive tackle out, and the count read the Colts as the HEALTHIER side - 2 regulars out to 1: "The starting
# fucking edges are key because then there's no pass protection ... Fable needs to run studies on this as well and get
# this all sorted out. This is not okay that we're not looking at this."). results/studies/oline_1119/ - nflverse's snap
# counts x injury reports x closing moneylines / spreads, 4,870 team-games 2016-26, 74 cells, run under two rules for
# who starts (they agree):
#   * ONE starting lineman out is in the price (that side won 49.7% vs the close's 49.4% on 1,578); so is a starting
#     corner (45.7% vs 46.8% on 1,106), 2+ of the secondary (44.3% vs 45.7% on 352), a man up front on defense (47.4% vs
#     47.0% on 860), a tackle out against a top-third pass rush (46.7% vs 46.1% on 302) and "our tackle out, their edge
#     rushers all in" (46.7% vs 46.1% on 270). BOTH tackles out is nothing special by itself (37.7% vs 41.0% on 69):
#     what counts is how many linemen MORE than the other side. Nothing past the close in any of these.
#   * THE DOG WITH TWO OR MORE STARTING LINEMEN MORE OUT THAN THE FAVORITE is not priced: it won 21.5% where the close
#     said 34.2% (135, z -3.2) - the bet on it -40.9% on 136 (train 2016-21 -23.8% / held out 2022-26 -56.5%, 10 of
#     11 seasons down, 4 of 2,000 random sets of dogs as bad), -44.7% at the first fair price (the market moves a point
#     against it by the close, not far enough); the favorite across +15.9% on the moneyline, +14.2% a point worse than
#     the close (both halves up, 8 of 11 seasons). Under the first rule for who starts: 25.3% vs 34.3% on 95, -29.8%,
#     both halves. A gap of ONE lineman is nothing (48.3% vs 47.5% on 1,035); a FAVORITE with the thin line is nothing
#     (66.3% vs 63.7% on 83).
# WIRED, games from OLINE_FROM (the Pacific day; None = off):
#   (1) THE COUNT SEES THEM: the banged-up count (out_count -> the depth weight, the stamped injury count, the tracker's
#       depth gap) counts the starting offensive linemen and corners / safeties the snap counts name (COUNT_GROUPS)
#       beside the box score's regulars (sports_absences.unseen). One man, one count.
#   (2) THE THIN LINE: an NFL DOG with OL_GAP_MIN+ MORE starting offensive linemen out than the favorite reads
#       OL_GAP_PTS less on its OWN read, on top of the depth weight, the two together capped at DEPTH_OL_CAP (4 points -
#       inside FAV_CAP / STUDY_CAP; the study's gap is 9-13, taken at well under half). A WEIGHT, never a block, never a
#       trigger: the favorite across still has to clear every check. Tracker tag "NFL dog, 2+ more starting linemen
#       out than the favorite (fade)".
# The cards name these men from the first run on (no date - a view, not a weight): sports.who_matters / injury_line /
# card_outs / side_holes, sports_breakdown_v24.who_plays_only.
OLINE_FROM = "2026-11-20"
COUNT_GROUPS = ("OL", "DB")   # the unseen starters the banged-up COUNT takes: on top of the closing line a lineman out
#   runs +1.0 / +1.9 points a man (train / held) and a corner / safety +0.7 / +1.1 - the size of the depth weight; a
#   defensive lineman's number flips (-2.7 / +2.7) and the side missing two of them covered MORE often (the bet against
#   it -22.5% against the spread on 95), so the front is named on the card and left out of the weight.
OL_GAP_MIN = 2
OL_GAP_PTS = 0.02
DEPTH_OL_CAP = 0.04


def oline_on(day):
    return bool(OLINE_FROM) and (day or "") >= OLINE_FROM


def starters_out(g, side, injuries):
    """[(name, position, group, the report's name for him, the report's position)] - this side's starters the box score
    can't show (sports_absences.unseen: the snap counts / the depth chart) that the report rules out (out / doubtful /
    injured reserve / suspended). [] when we can't see them."""
    if g.get("league") not in ("nfl", "ncaaf"):
        return []
    import sports_absences
    st = sports_absences.unseen(g["league"], g[side], g.get("start") or "9")
    if not st:
        return []
    import sports_starters
    out, seen = [], set()
    for r in sd._team_rows((injuries or {}).get(g["league"]), g[side], g[side + "_name"]):
        if not any(x in r[2].lower() for x in sd.SHORT_TERM + sd.LONG_OUT):
            continue
        m = sports_starters.find(st, r[0])
        if m and m[0] not in seen:
            seen.add(m[0])
            out.append((m[0], m[1], m[2], r[0], r[1]))
    return out


def side_holes(g, side, injuries):
    """🧱 The plain-words line for a side whose lineup is more than one starter short at one spot ("both starting
    tackles out - backups protecting the QB"; sports_starters.holes), and the report names of the men behind it.
    ("", []) when there is no such hole or we can't see who starts."""
    try:
        import sports_starters
        so = starters_out(g, side, injuries)
        words = sports_starters.holes(so)
    except Exception:                                        # noqa: BLE001 - the card never fails on it
        return "", []
    if not words:
        return "", []
    n = {}
    for m in so:
        n[m[2]] = n.get(m[2], 0) + 1
    return words, [m for m in so if m[2] in ("OL", "DB", "DL") and n[m[2]] >= 2]


def ol_out(g, side, injuries):
    """How many of this side's STARTING offensive linemen are out."""
    return sum(1 for m in starters_out(g, side, injuries) if m[2] == "OL")


def ol_gap_penalty(lg, n_me, n_opp, day="", dog=True):
    """🧱 Points of win chance off an NFL DOG's OWN read for having OL_GAP_MIN+ more starting offensive linemen out than
    the favorite (OL_GAP_PTS, games from OLINE_FROM); 0 otherwise - a favorite with the thin line is in the price."""
    if lg != "nfl" or not oline_on(day) or not dog:
        return 0.0
    return OL_GAP_PTS if (n_me or 0) - (n_opp or 0) >= OL_GAP_MIN else 0.0


NHL_HOLD_KEY_FROM = "2026-12-16"   # 🏒 12/15 FABLE - THE OWNER'S OPEN DECISIONS (the owner, 12/15: "you need to run Fable, and
NHL_HOLD_TOP_TOI = 3               # Fable makes the call on what makes us the most money"; results/studies/decisions_1215/,
NHL_HOLD_TOP_PTS = 3               # the 12/14 daily study S1 - the hold's first study): IN HOCKEY THE "2+ MEN OUT = NO UNITS"
#   HOLD (and the "more banged-up team" hold) STAYS ONLY WHEN A KEY MAN IS AMONG THE MISSING - one of the team's three
#   top ice-time skaters, its three top point men (the men sports_absences.penalty weighs) or its #1 goalie, out /
#   doubtful / questionable / day-to-day on the report. Everyone else is WEIGHED, never a block - football's 10/4 rule
#   and the NBA's 10/28 rule, in the last sport that still blocked. By the box 2021-26 at the early price the dog with
#   2+ everyday skaters who sat its last game won 453 of 1,171 where the price expected 454.6 (-4.5% against -4.6% for
#   every dog - the hold buys nothing); with its three top ice-time men all in 278 of 660 against 261.4 (+2.8%); with one
#   of them missing 175 of 511 against 193.2 (-13.9% - the half the hold keeps, and the 12/2 -1 reads). The small
#   favorite with 2+ sat 357 of 684 against 360.2. Every hockey number the sizes stand on (the Dog, the runner-up, the
#   floor's hockey dogs +15.5%, the favorite value play) was replayed with NO injury report - the hold was taking plays
#   out of the engine's best sport (live 34-15, +19.2u since 10/25) that its own replays count as winners; on 12/14 it
#   held three sides, on 12/11 two. For a game on / after this Pacific day; a side with no box scores keeps the old
#   rule (who plays is unknown); baseball keeps it (not studied). No read, price or size moves - the side simply reaches
#   the same Dog / runner-up / floor / value-play checks every other side does; a posted pick is untouched. THE JUDGE:
#   the tracker's 12/14 "hold's judge" tag (sports_leads) logs every hockey dog the old hold would have kept off (stamp hurt_weighed) at the
#   8 AM price - at 60 graded, -15% or worse against its prices = the hold comes back (None here). None = the old hold.


def nhl_key_men(g, side):
    """🏒 12/15: the normalized names of a hockey side's KEY men - its NHL_HOLD_TOP_TOI skaters with the most ice time a
    game they dressed for (in 30%+ of the team's last 10 box scores), its NHL_HOLD_TOP_PTS point men over those games
    and its #1 goalie (the most starts). None = no box scores on file - nothing is claimed, the old hold stands."""
    import json as _json
    import sports_absences as sa
    try:
        last = sa._real(None, "nhl", str(g[side]), g.get("start") or "9")[-sa.MATTERS_WINDOW["nhl"]:]
    except Exception:                                        # noqa: BLE001 - can't read the boxes: unknown
        return None
    tot, pos_of, starts = {}, {}, {}
    for _, _, rs in last:
        for r in rs:
            try:
                st = _json.loads(r.get("stats") or "{}")
            except ValueError:
                continue
            p = sa._nm(r["player"])
            pos_of[p] = str(r.get("pos") or "").upper()
            t = tot.setdefault(p, {"toi": 0.0, "gp": 0, "pts": 0.0})
            toi = sa._toi(st.get("timeOnIce"))
            t["toi"] += toi
            t["gp"] += 1 if toi > 0 else 0
            t["pts"] += sa._num(st.get("goals")) + sa._num(st.get("assists"))
            if str(r.get("starter")) == "1":
                starts[p] = starts.get(p, 0) + 1
    sk = [p for p in tot if pos_of.get(p) != "G" and tot[p]["gp"] >= max(1, round(0.3 * len(last)))]
    if len(sk) < NHL_HOLD_TOP_TOI:
        return None
    toi = sorted(sk, key=lambda p: -tot[p]["toi"] / tot[p]["gp"])[:NHL_HOLD_TOP_TOI]
    pts = [p for p in sorted(sk, key=lambda p: -tot[p]["pts"]) if tot[p]["pts"] > 0][:NHL_HOLD_TOP_PTS]
    g1 = sorted((p for p in tot if pos_of.get(p) == "G"), key=lambda p: (-starts.get(p, 0), -tot[p]["toi"]))[:1]
    return set(toi) | set(pts) | set(g1)


def nhl_hold_weighed(g, side, injuries):
    """🏒 12/15: is this hockey side's "2+ men out" hold OFF - a game from NHL_HOLD_KEY_FROM, box scores that say who its
    key men are (nhl_key_men), and none of them on the report as out / doubtful / questionable / day-to-day / on
    injured reserve? Then its other absences are weighed, never a block. Unknown = False (the old hold)."""
    if not NHL_HOLD_KEY_FROM or g.get("league") != "nhl" or (pt_day(g) or "") < NHL_HOLD_KEY_FROM:
        return False
    key = nhl_key_men(g, side)
    if not key:
        return False
    import sports_absences as sa
    rows = sd._team_rows((injuries or {}).get("nhl"), g[side], g[side + "_name"])
    bad = sd.SHORT_TERM + sd.UNSURE + sd.LONG_OUT
    return not any(any(x in str(r[2]).lower() for x in bad) and sa.match(r[0], key) for r in rows)


def hurt(g, side, injuries, weigh=True):
    """Players out / doubtful (2+) or questionable (4+) the engine doesn't weigh yet (10/2, the owner: "if the running
    backs are out and the wide receivers are out and they got a bunch of backups, that changes everything"): a side like
    that never carries units - a lean at most, and its card names who's out. Season-long absences are already in the
    team's results, so they don't count. FOOTBALL (10/4): with box scores to say who plays, this is no block at all -
    the depth gap is weighed (depth_penalty), the key players by sports_absences.penalty - so it returns []."""
    inj = (injuries or {}).get(g["league"])
    rows = sd._team_rows(inj, g[side], g[side + "_name"])
    if g["league"] != "nba":                                 # (key players are weighed already - hoops has no key
        rows = [r for r in rows if not sd._is_key(r, g["league"], g[side + "_name"])]   # position: the 10/3 sweep found
    #   _is_key read EVERY NBA player as key, so an NBA side with 3 out and 4 day-to-day never lost its units)
    import sports_absences
    reg = sports_absences.regulars(None, g["league"], g[side], g.get("start") or "9")
    if reg and g["league"] in DEPTH_PTS:                     # football, who plays known: weighed, never a block (10/4)
        return []
    if reg and g["league"] == "nba" and NBA_HURT_WEIGHED:    # 🏀 10/28: hoops with box scores - WEIGHED (the top scorers
        return []                                            # by sports_absences.penalty, -9 / -11), never a block
    if reg and weigh and nhl_hold_weighed(g, side, injuries):   # 🏒 12/15: hockey - no key man among the missing:
        return []                                            # WEIGHED, never a block (weigh=False = what the old hold read)
    if reg:                                                  # football / hoops: only players who actually play count
        rows = [r for r in rows if sports_absences.match(r[0], reg)]   # (10/3 - a college report lists walk-ons and
        #   redshirts); a regular ruled out long-term (injured reserve, out for the season) just PLAYED - a fresh hole
        gone = [r[0] for r in rows if any(x in r[2].lower() for x in sd.SHORT_TERM + sd.LONG_OUT)]
    else:
        gone = [r[0] for r in rows if any(x in r[2].lower() for x in sd.SHORT_TERM) and "season" not in r[2].lower()]
    unsure = [r[0] for r in rows if any(x in r[2].lower() for x in sd.UNSURE)]
    return gone + unsure if len(gone) >= HURT_OUT or len(unsure) >= HURT_UNSURE else []


def counted_men(g, side, reg):
    """🧱 11/19: the men the banged-up count reads - the box score's regulars plus, in the NFL from OLINE_FROM, the
    starters a box score can't show at the spots the count takes (COUNT_GROUPS: the offensive line, the corners /
    safeties - the Colts' two tackles were nobody). The men up front on defense are NAMED on the card, not counted."""
    if not reg or g["league"] != "nfl" or not oline_on(pt_day(g)):
        return reg
    import sports_absences
    return set(reg) | {k for k, v in sports_absences.unseen("nfl", g[side], g.get("start") or "9").items()
                       if v[2] in COUNT_GROUPS}


def out_count(g, side, injuries):
    """How many players out / doubtful count against a side in the banged-up test (MAX_EXTRA_OUT): the same list hurt()
    reads - football only players who actually play (sports_absences.regulars), never a season-long absence (already in
    the team's results). (10/3 sweep: the raw count still read every walk-on and redshirt on a college availability
    report - 13 college sides on one Saturday lost their units as 'the more banged-up team' right after the regulars
    rule had cleared them.)"""
    inj = (injuries or {}).get(g["league"])
    rows = [r for r in sd.team_injuries(inj, g[side], g[side + "_name"]) if "season" not in r[2].lower()]
    import sports_absences
    reg = sports_absences.regulars(None, g["league"], g[side], g.get("start") or "9")
    reg = counted_men(g, side, reg)   # (11/19)
    if reg:                                                  # who plays is known: a regular who just PLAYED and is now
        rows = [r for r in sd._team_rows(inj, g[side], g[side + "_name"])   # on injured reserve is a fresh hole too
                if any(x in r[2].lower() for x in sd.SHORT_TERM + sd.LONG_OUT) and sports_absences.match(r[0], reg)]
    return len(rows)


ABSENCE_SHARE_FROM = {"nba": "2026-11-13", "nfl": "2026-11-13", "ncaaf": "2026-11-14"}   # 🚑 11/12 FABLE DEEP PROGRAM (A8 / A9):
#   THE ABSENCE POINTS WERE COMING OFF TWICE. sports_absences.penalty's numbers (NBA top scorer -9 / two of the top three
#   -11, NFL QB -8 / RB -3 / WR -3 / two+ -10, college QB -3 / two+ -5) were measured 10/2 against a RATINGS read that did
#   not know who was out. The own read has since become the books' price (the blend's trust is ~0 in every league but
#   hockey, whose read is the line + rest), and the price KNOWS - so a team missing its top scorer read 9 points under a
#   close that already had it, and the side ACROSS read 'own read over the price' for free. At the close, every game
#   where the live rule would take the points (the same key men, walk-forward from the box scores, none of them in
#   tonight's box): the NBA side across - the close said 60.0%, the engine's own read 69.7%, it won 60.1% on 2,210
#   (z -9.2 against the engine; as a dog +100..+350 the close 36.6%, the engine 46.2%, won 38.4% on 544; the fresh ones
#   -5.8% at the close, blind -15.7%); the NFL 57.0% / 62.7% / won 57.7% on 633 (z -2.6); college football 58.2% / 62.0%
#   / won 58.8% on 893. Live the NBA dogs that rode "their read -9 / -11" went 1-5. From these days the points come off
#   only the SHARE of the own read that is our ratings (the blend's trust - ~0.02 now); "opponent missing key players"
#   stops being a named reason when it no longer moves the read (the 🚑 line on the card still names who's out).
#   HOCKEY IS LEFT AS IT IS: its side across won 56.1% against a close of 53.6% and an engine read of 58.7% on 909 -
#   between the two (z +1.5 / -1.6), the favorite across +10.7% at the close, the dog across -10.6% - a tracker watch.


def absence_share(lg, params, day=""):
    """🚑 The share of sports_absences.penalty's points this league's OWN read takes on `day` (the game's Pacific day): all
    of them before ABSENCE_SHARE_FROM, in hockey, and in a league not listed; after it the blend's trust in the ratings
    (the only part of the own read that doesn't already hold the injury)."""
    start = ABSENCE_SHARE_FROM.get(lg)
    if not start or (day or "") < start or (params or {}).get("hockey") is not None:
        return 1.0
    return min(1.0, max(0.0, float((params or {}).get("trust") or 0.0)))


def raw_absences(games, g, injuries, key_out, absent):
    """🔍 10/31 college sweep: the absence points the RAW ratings read takes. With a starting QB out the OWN read is the
    market (it prices the backup), so `absent` skipped the QB points; the raw read never sees the market, so it takes
    them (college QB -3) - a 🔍 gap built on a starting QB the ratings think is playing is the books knowing what we
    don't. No QB out: the same points as the own read."""
    if not injuries or not (key_out.get("home") or key_out.get("away")):
        return absent
    return {s_: sports_absences.penalty(games, g, s_, injuries) for s_ in ("home", "away")}


def goalie_known(g, side):
    """Hockey: tonight's starting goalie for this side is confirmed / likely on Daily Faceoff (sports_goalies) - then a
    questionable goalie on the injury report no longer leaves the game unknown: we know who's in net."""
    try:
        import sports_goalies
        st = sports_goalies.starter(g["id"], side)
        return bool(st and st.get("status") in ("confirmed", "likely"))
    except Exception:                                    # noqa: BLE001 - unknown stays unknown
        return False


def waiting_on(g, injuries, maybe=True):
    """What still isn't known for a game (empty when it's safe to post): a starting pitcher, a key player's status.
    maybe=False (a lean - no money on it; the owner, 10/2: "it's not a starting goalie ... it doesn't change the
    game"): only a VERIFIED starter's status holds it, never a player our box scores don't show starting."""
    out = []
    if g["league"] == "mlb":
        out += [f"{g[side + '_name']} starting pitcher" for side in ("away", "home") if not g.get("sp_" + side)]
    if injuries is not None and g["league"] in injuries and injuries[g["league"]] is None \
            and g["league"] in sd.INJ_LEAGUES:           # the injury report didn't load: we don't know who's playing,
        out.append("the injury report")                  # so the game waits (never a pick made blind)
    inj = (injuries or {}).get(g["league"])
    if injuries is not None and g["league"] in injuries and inj is not None:
        for side in ("away", "home"):                    # (10/2: never a pick made blind - a team the injury data
            if not sd.covered(inj, g["league"], g[side], g[side + "_name"]):   # doesn't cover is UNKNOWN)
                out.append(f"{g[side + '_name']} injury report (not in our data)")
    for side in ("away", "home"):
        unsure = sd.team_unsure(inj, g[side], g[side + "_name"], g["league"], maybe=maybe)
        if g["league"] == "nhl" and goalie_known(g, side):   # (10/22, the owner: the Sharks sat all day on "Ullmark
            unsure = [u for u in unsure if (u[1] or "").upper() != "G"]   # (G) questionable" while Daily Faceoff
            #                                                   already had Ottawa's starter - a known starter settles it)
        if g["league"] == "nba" and NBA_KEY_WAIT:             # 🏀 10/28: only a KEY man's status holds an NBA pick
            unsure = [u for u in unsure if nba_key_man(g, side, u[0]) and not nba_plays_through(u[0])]
        out += [f"{n} ({pos}) questionable" if pos else f"{n} questionable" for n, pos, _ in unsure[:2]]
    if g["league"] == "nba" and inj is not None and maybe:   # 🏀 (10/20) a rotation man still a game-time decision in
        try:                                                 # the roster read: the unit play waits for news
            cur = sports_nba_roster.cached()
            for side in ("away", "home"):
                for name in ((cur or {}).get("flags") or {}).get(str(g[side]), {}).get("game_time") or []:
                    if NBA_KEY_WAIT and not nba_key_man(g, side, name):   # (10/28: a key man only)
                        continue
                    if nba_plays_through(name):                  # (10/30: he plays through it - no hold)
                        continue
                    if not any(name in x for x in out):
                        out.append(f"{name} game-time decision")
        except Exception:                                    # noqa: BLE001
            pass
    return out


def nba_plays_through(name):
    """🏀 10/30: a questionable / day-to-day NBA man the board treats as PLAYING (sports_questionable.plays_through - his
    history says he plays through it, or ESPN's note says probable). Off with NBA_PLAYS_THROUGH."""
    if not NBA_PLAYS_THROUGH:
        return False
    try:
        import sports_questionable
        return sports_questionable.plays_through(name)
    except Exception:                                        # noqa: BLE001 - no table = the hold stays
        return False


def nba_through(g, injuries):
    """11/25 (the Magic +114 ½u: Cade Cunningham, the Pistons' top scorer, was day-to-day at the post and nothing in the
    run log said why the pick did not wait on him): {man: why} for every KEY questionable / day-to-day NBA man the hold
    let through - "the report's note says he plays: '<the note>'" or "plays through it (N of M)". Stamped on the leg
    ("through") and said in the post's 'injuries seen' line, so the next audit reads the reason instead of guessing."""
    out = {}
    if g.get("league") != "nba" or not NBA_KEY_WAIT:
        return out
    inj = (injuries or {}).get("nba")
    if not inj:
        return out
    try:
        import sports_questionable as sq
    except Exception:                                        # noqa: BLE001
        return out
    for side in ("away", "home"):
        for u in sd.team_unsure(inj, g[side], g.get(side + "_name") or "", "nba", maybe=True):
            name = u[0]
            if not nba_key_man(g, side, name) or not nba_plays_through(name):
                continue
            if sq.probable_note(name):
                note = (((getattr(sd, "INJ_NOTES", {}) or {}).get("nba") or {}).get(sd._plain(name)) or {}).get("note") or ""
                out[name] = "the report's note says he plays: '" + " ".join(str(note).split())[:140] + "'"
            else:
                n, p = sq.history(name)
                out[name] = f"plays through it ({p} of {n} times questionable)"
    return out


def nba_key_man(g, side, name):
    """🏀 10/28 (the owner, on the Warriors +142 Dog held all day by "Yaxel Lendeborg (F) questionable" - a Timberwolves
    rookie: "Lendeborg is ass. He's not a factor"): is this NBA player a KEY man for this side - one of the team's top 3
    scorers over its last 10 box scores (sports_absences.key_players, the men the absence penalty weighs) or a verified
    starter (3+ of the last 10, sports_players.nba_starters)? Unknown is never key: a man the box scores don't put in
    the top 3 or the starting five never holds a pick. A team with NO box scores keeps every man key (the old rule)."""
    import sports_absences
    try:
        top = (sports_absences.key_players({}, "nba", g[side], g.get("start") or "9") or {}).get("top") or []
    except Exception:                                        # noqa: BLE001 - no box scores: everyone stays key
        top = []
    if not top:
        return True
    if sports_absences.match(name, {sports_absences._nm(p) for p in top}):
        return True
    try:
        if sd.STARTER_OF is None:
            import sports_players                            # noqa: F401 - installs STARTER_OF
        return sd.STARTER_OF is not None and sd.STARTER_OF("nba", g[side], name) is True
    except Exception:                                        # noqa: BLE001
        return False


import sports_absences  # noqa: E402
import sports_nba_roster  # noqa: E402   (🏀 the roster-aware NBA prior - the owner, 10/20)
import sports_nba_stars  # noqa: E402    (🌟 star power on the card - the owner, 10/23; a fact line, never a weight)
import sports_lines  # noqa: E402

LINES_ST = sports_lines.load()               # the puck line / run line study (how often teams really win by 2+)
import sports_totals  # noqa: E402
import sports_ats  # noqa: E402

import sports_dogs  # noqa: E402

DOGS_ST = sports_dogs.load()                 # the big underdog + favorite study (price check + dog spots/traps)
import sports_trends  # noqa: E402
import sports_selfcheck  # noqa: E402

TRENDS_ST = sports_trends.load()             # in-season trends (Thursday-night unders...): bet only if history proves them
SELF_ST = sports_selfcheck.load()            # the self-check on our own graded picks (extra edge where we keep missing)
ATS_ST = sports_ats.load()                   # the spread-vs-moneyline study (who covers when the two disagree)

TOTALS_ST = sports_totals.load()             # the over/under study: a sport only gets over/unders once it's PROVEN
OU_STRONG = 0.58                             # ...and then only a game with a strong read (58%+ over or under)
_TOT_STATE = {}

import sports_context  # noqa: E402
import sports_explorer  # noqa: E402
import sports_spots  # noqa: E402

CONTEXT_ST = sports_context.load()           # rivalries, travel, domes, stakes, refs: PROVEN factors move numbers
SPOTS_ST = sports_spots.load()               # situational spots (revenge, blowouts, road trips...): PROVEN ones only
EXPLORER_ST = sports_explorer.load()         # the explorer's forward-confirmed angles
_IDX = {}


def _index(games, kind):
    """The context / spots / explorer indexes for this games dict (built once, only when needed)."""
    key = (id(games), len(games), kind)
    if key not in _IDX or _IDX[key][0] is not games:     # (10/16 sweep: keyed by id() + len alone, a new games dict at
        for k in [k for k in _IDX if k[2] == kind]:      #  a freed address with the same game count - the live watcher
            del _IDX[k]                                  #  reloads games every quick pass - read the OLD index; hold the
        _IDX[key] = (games, {"context": sports_context.Index, "spots": sports_spots.index,   # dict itself, like _sched)
                             "explorer": sports_explorer.index}[kind](games))
    return _IDX[key][1]


def study_shift(games, g, market, facts=None):
    """(logit shift, name) for the HOME side's win/cover chance (market 'ml'/'spread') or the OVER's (market 'total'):
    the single strongest PROVEN angle across the context study, the situational spots and the explorer. Angles
    overlap (a road trip is also travel miles), so they never add up - only the strongest one counts."""
    lg = g["league"]
    cands = []
    if facts:
        s, k = (sports_context.total_shift(CONTEXT_ST, lg, facts) if market == "total" else
                sports_context.home_shift(CONTEXT_ST, lg, facts, market, sm.market_p(g)))
        if k:
            cands.append((s, "context:" + k))
    sh = (((SPOTS_ST or {}).get(lg) or {}).get("shifts") or {}).get(market) or {}
    if sh:
        idx = _index(games, "spots")
        fh, fa = sports_spots.flags(idx, g, "home"), sports_spots.flags(idx, g, "away")
        cands += [(sh[s], "spot:" + s) for s in fh if s in sh] + [(-sh[s], "spot:" + s) for s in fa if s in sh]
    if any(e.get("league") == lg for e in (EXPLORER_ST.get("proven") or {}).values()):
        idx = _index(games, "explorer")
        if market == "total":
            atoms = sports_explorer.game_atoms_for(games, g, idx)
            cands += [(sports_explorer._best(EXPLORER_ST, lg, "over", atoms), "explorer:over"),
                      (-sports_explorer._best(EXPLORER_ST, lg, "under", atoms), "explorer:under")]
        else:
            cands += [(sports_explorer._best(EXPLORER_ST, lg, market, sports_explorer.atoms_for(games, g, "home", idx)),
                       "explorer:home"),
                      (-sports_explorer._best(EXPLORER_ST, lg, market, sports_explorer.atoms_for(games, g, "away", idx)),
                       "explorer:away")]
    s, name = sports_context.best([c for c in cands if c[0]])
    return (s, name) if name else (0.0, None)


def _shifted(p, s):
    return p if not s or p is None else sm.sigmoid(sm.logit(p) + s)


def _proven_reason(name, side_home_shift):
    """A pick reason for the proven angle that moved this side's number (only when it moved it UP)."""
    if not name or side_home_shift <= 0:
        return []
    src, key = name.split(":", 1)
    if src == "context":
        return [f"proven spot: {sports_context.LABELS.get(key.split('|')[0], key.split('|')[0])}"]
    if src == "spot":
        return [f"proven spot: {sports_spots.SPOTS.get(key, key)}"]
    return ["a proven angle the explorer confirmed"]


import sports_strength  # noqa: E402

PARLAY_LEG_MIN_P = 0.56        # a parlay only when EVERY leg is lock grade, 56%+ (the owner, 9/29: don't look like clowns;
                               # 9/30: 57% left a 3-lock slate at 56.1-56.5% with no parlays at all - "we want parlays").
                               # 3+ seasons replayed: 55% vs 57% legs hit parlays at the same rate for the same payout
                               # (2-leg 34%, +190); the engine's % holds up (it said 55-57%, those won 55%; 57-60%, 57%).
                               # Nights nothing clears it: the Lock (+ Dog), no filler.
SEASON_START = {}              # {league: first regular-season day this season} - early-season hockey (season_w)
FIRED = {}                     # {(league, team): date of a mid-season coaching change} - sports_coach_changes
FIRST_TIMER = set()            # {(league, team)}: a first-time head coach's first season (sports_coach_changes)
DOG_ST = {}                    # {(league, team): {won, rs, ss}} - the 10/1 dog studies (sports_form.dog_states)
COACH = {}                     # {(league, team): (coach's years, new with the team)} - sports_coaches.states
ATS = ({}, {})                 # (cover streaks, last meetings) - sports_form.ats_states
PDO = {}                       # {nhl team: PDO last 10} - puck luck (sports_form)
LAST_STARTS = {}               # {(league, team): [starts]} - the back-to-back check (sports_form)
GAME_NEWS_KINDS = ("illness",)   # news about ONE game (who's sick for it) - stale once the team has played since


_TEAM_NAMES = {}


def league_team_names(games):
    """{league: every team name our files use lately} - what a news headline is checked against (sports_news.about).
    Built once per games file."""
    key = (id(games), len(games))
    if _TEAM_NAMES.get("key") != key:
        out, cut = {}, (datetime.now(timezone.utc) - timedelta(days=400)).strftime("%Y-%m-%d")
        for g in games.values():
            if str(g.get("start") or "") >= cut:
                s_ = out.setdefault(g.get("league"), set())
                s_.add(g.get("home_name") or "")
                s_.add(g.get("away_name") or "")
        _TEAM_NAMES.clear()
        _TEAM_NAMES.update(key=key, names={k: frozenset(n for n in v if n) for k, v in out.items()})
    return _TEAM_NAMES["names"]


def fresh_drama(events, lg, team, start):
    """Drama still true for THIS game (10/17: the Packers card said "sickness going around the Cowboys" off a 10/8
    headline - "sick Joey Porter Jr. won't face Bucs on TNF" - a game the Cowboys already played): a sickness story
    dated before the team's last game is dropped; suspensions, holdouts and the rest stay their DRAMA_DAYS."""
    prev = [s for k in ((lg, team), (lg, str(team))) for s in LAST_STARTS.get(k, []) if s < start]
    last = max(prev)[:10] if prev else None
    return [e for e in events if not ((e.get("kind") in GAME_NEWS_KINDS or sports_news.one_game(e))   # (11/11: a ONE-game
                                      and last and e.get("date", "") < last)]   # suspension is served once they've played)
TEAM_STATE = {}                # {(league, team): (last margin, streak)} - the overreaction angle (sports_form)
HOT_KEY = {}                   # {game id: 'home'/'away'} - that side's goalie (NHL) / stars (NBA) are much hotter
HOT_W = 0.03                   # (sports_form: the books over-rate a hot key player - NHL 5 of 5 seasons, NBA 3 of 4):
                               # a pick riding a hot goalie / hot stars goes toward the back of the Lock / parlay line
SERIES_LOST_W = 0.05           # 9/30: Wild Card Game 1 losers won Game 2 in 7 of 24; playoff favorites that just lost
                               # won 50% (-14%) - weighed in when parlay legs fill (the owner: "the Astros are the
                               # only one going opposite yesterday's result")
PARLAY_FILL_MIN_P = 0.52       # the owner, 9/30: a 2-, 3- and 4-leg every day - short of 56%+ legs, the surest plays
                               # 52%+ fill it (the 56% legs always go first)
NO_PUCK_RUN_LINES = True       # hockey + baseball: moneylines only on the board (football / basketball spreads stay)


def candidates(games, model, now=None, day=None, injuries=None):
    """Every bettable side on the day's (Pacific) slate: moneylines, plus spreads in NFL/NCAAF/NBA."""
    now = now or datetime.now(timezone.utc)
    day = day or now.astimezone(PT).date()
    _FAIR_SCHED.clear()                              # (11/4 audit: fair_open's schedule, built once a call)
    elo = sm.ratings(games, model)
    out = []
    team_names = league_team_names(games)            # (11/11: a drama headline has to be ABOUT the team - sports_news.about)
    for g in games.values():
        if g["status"] != "pre" or g.get("ml_home", "") == "" or g["league"] not in sd.LEAGUES \
                or (g.get("stype") or "?") not in sd.REAL or g.get("tbd") == "1" or sd.exhibition(g):   # (no time set:
            continue                                                                # date is a placeholder - 10/1 audit)
        start = datetime.strptime(g["start"][:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
        if start.astimezone(PT).date() != day or start < now + timedelta(minutes=MIN_LEAD_MIN):
            continue
        lg = g["league"]
        params = model["params"].get(lg) or sm.default_params(lg)
        f = elo[lg].features(g)
        if f["known"] < MIN_KNOWN:
            continue
        roster_read = False
        if lg == "nba":                              # 🏀 the roster prior (10/20): tonight's men at last season's value,
            try:                                     # blended into the carried Elo over the first 10 games
                cur = sports_nba_roster.current(games, (injuries or {}).get("nba"), now)
                f, roster_read = sports_nba_roster.adjust(f, g, elo[lg], cur, season_games(games, g, "home"),
                                                          season_games(games, g, "away"))
            except Exception as e:                   # noqa: BLE001 - never blocks the board: the Elo + the market pull
                print(f"nba roster read failed: {str(e)[:80]}")
        mkt = sm.market_p(g)
        mkt_open = sm.market_p(g, open_line=True)
        if lg in STALE_OPEN:                         # (10/1 audit) a football "open" is the summer look-ahead line, so
            mkt_open = fair_open(games, g)           # the drift runs from our own first fair price (after both
            #                                          teams' last games) - none yet = no drift, never a false one
        inj = (injuries or {}).get(lg)
        key_out = {side: sd.team_key_out(inj, g[side], g[side + "_name"], lg) for side in ("home", "away")}
        n_out = {side: out_count(g, side, injuries) for side in ("home", "away")}   # (who really plays - out_count)
        # a missing starting QB / goalie is news the ratings can't see. The line prices the backup (a solid
        # one barely moves it, a bad one moves it a lot), so on this game go by the market + where sharp money goes
        ph = sm.sigmoid(sm.logit(mkt) + params.get("move_w", 0) * sm.line_move(g)) \
            if key_out["home"] or key_out["away"] else sm.final_p(params, f, g)
        # the engine's own read without the line move: sharp money alone can never carry a pick
        ph_own = mkt if key_out["home"] or key_out["away"] else sm.final_p({**params, "move_w": 0.0}, f, g)
        # the big study's price check: in a sport where favorites/dogs really win more/less than their price says
        # (proven on games it never saw), every read is shifted by it
        ph, ph_own = sports_dogs.adjust(DOGS_ST, lg, ph), sports_dogs.adjust(DOGS_ST, lg, ph_own)
        ew = early_trust(games, g, roster_read)       # 🏀 opening weeks: last season's ratings know nothing of the summer
        if ew < 1 and mkt is not None:                # (10/20 - the 76ers with LeBron read 26% off last year's team)
            ph, ph_own = early_shrink(ph, mkt, ew), early_shrink(ph_own, mkt, ew)
        # 🚑 a missing key player moves the engine's OWN read (the 10/2 absence studies - sports_absences: NFL QB -8 /
        # RB -3 / WR -3 / two+ -10, college QB -3 / two+ -5, NHL top scorer -6, NBA top scorer -9; MLB none)
        absent = {s_: sports_absences.penalty(games, g, s_, injuries, skip_qb=bool(key_out[s_])) if injuries else (0.0, [])
                  for s_ in ("home", "away")}
        absent_raw = raw_absences(games, g, injuries, key_out, absent)   # (10/31: the raw read takes the QB points)
        ab_share = absence_share(lg, params, pt_day(g))   # 🚑 11/12: the price already has the injury - the points come
        if ab_share != 1.0:                               # off only the ratings' share of the own read (the raw read above
            absent = {s_: (v[0] * ab_share, v[1]) for s_, v in absent.items()}   # keeps them all: it IS the ratings)
        if absent["home"][0] or absent["away"][0]:
            ph_own = min(0.99, max(0.01, ph_own - absent["home"][0] + absent["away"][0]))
        try:                                         # 🔍 the RAW ratings read (no market blend - in college the board's
            raw_h = sm.own_p(params, f)               # own read IS the market, trust 0), absences in - what the 🔍 gap
            raw_h = min(0.99, max(0.01, raw_h - absent_raw["home"][0] + absent_raw["away"][0]))   # plays ride on (10/17)
            if ew < 1 and mkt is not None:
                raw_h = early_shrink(raw_h, mkt, ew)
        except Exception:                            # noqa: BLE001
            raw_h = None
        # 🚑 the more banged-up football side (regulars out beyond the opponent's): a small, capped weight on the OWN
        # read (10/4 - DEPTH_PTS), never a block; only when box scores say who plays (depth_weighed)
        weighed = {s_: depth_weighed(g, s_) for s_ in ("home", "away")}
        depth = {s_: depth_penalty(lg, n_out[s_], n_out["away" if s_ == "home" else "home"], pt_day(g)) if weighed[s_] else 0.0
                 for s_ in ("home", "away")}   # (11/11 THE BOOK: 1 point a regular in the NFL from the 11/13 games)
        n_ol = {s_: ol_out(g, s_, injuries) if lg == "nfl" and oline_on(pt_day(g)) and weighed[s_] else 0
                for s_ in ("home", "away")}    # 🧱 11/19: the thin offensive line (2+ more starting linemen out than the
        ol_pts = {s_: ol_gap_penalty(lg, n_ol[s_], n_ol["away" if s_ == "home" else "home"], pt_day(g),   # favorite) -
                                     dog=mkt is not None and (mkt if s_ == "home" else 1 - mkt) < 0.5)
                  for s_ in ("home", "away")}  # the DOG reads OL_GAP_PTS less, with the depth weight capped at 4
        if ol_pts["home"] or ol_pts["away"]:
            depth = {s_: min(DEPTH_OL_CAP, round(depth[s_] + ol_pts[s_], 6)) for s_ in ("home", "away")}
        if depth["home"] or depth["away"]:
            ph_own = min(0.99, max(0.01, ph_own - depth["home"] + depth["away"]))
        # 🩹 12/27 THE PROFIT OVERHAUL: the OTHER side's unsure "out" (the feed's lone word - opp_out_soft) lifts nobody.
        # For each side: what its own read and its named reasons got from the men across who are not SURE to sit - the
        # absence points, the depth weight both ways, the thin line - comes back off THAT side's read (soft_lift), and
        # its reasons read the report without them (sure_view). Our own men out still count in full.
        soft = {s_: opp_out_soft(g, s_, injuries) if injuries else [] for s_ in ("home", "away")}
        try:                                          # 🔁 12/28 THE DEEP REBUILD: the NBA / hockey men ONE source has out
            single = {s_: opp_out_single(g, s_, injuries) if injuries else [] for s_ in ("home", "away")}   # (the other
        except Exception:                             # noqa: BLE001  silent): the READ keeps them - no lift comes off -
            single = {"home": [], "away": []}         # but they are no named REASON of the team across and no card line
        soft_lift, sure_view, lift_view = {"home": 0.0, "away": 0.0}, {}, {}

        def _view(s_, o_, names):
            """the other side (o_) read without `names`: (absence, their depth, their count, their line, the line gap, our depth)"""
            inj_s = sure_injuries(injuries, g, o_, names)
            a_s = sports_absences.penalty(games, g, o_, inj_s, skip_qb=bool(key_out[o_]))
            a_s = (a_s[0] * ab_share, a_s[1])
            n_s = out_count(g, o_, inj_s)
            nol_s = ol_out(g, o_, inj_s) if lg == "nfl" and oline_on(pt_day(g)) and weighed[o_] else 0
            is_dog = lambda sd_: mkt is not None and (mkt if sd_ == "home" else 1 - mkt) < 0.5   # noqa: E731
            d_o = depth_penalty(lg, n_s, n_out[s_], pt_day(g)) if weighed[o_] else 0.0       # theirs, sure men only
            olp = ol_gap_penalty(lg, nol_s, n_ol[s_], pt_day(g), dog=is_dog(o_))
            d_o = min(DEPTH_OL_CAP, round(d_o + olp, 6)) if olp else d_o
            d_me = depth_penalty(lg, n_out[s_], n_s, pt_day(g)) if weighed[s_] else 0.0      # ours, against their sure count
            olm = ol_gap_penalty(lg, n_ol[s_], nol_s, pt_day(g), dog=is_dog(s_))
            d_me = min(DEPTH_OL_CAP, round(d_me + olm, 6)) if olm else d_me
            return a_s, d_o, n_s, nol_s, olp, d_me
        for s_ in ("home", "away"):
            o_ = "away" if s_ == "home" else "home"
            if not soft[o_] and not single[o_]:
                continue
            try:
                if soft[o_]:                          # (what comes back off the read: the men the sources are split on)
                    v_ = _view(s_, o_, soft[o_])
                    soft_lift[s_] = round(max(0.0, absent[o_][0] - v_[0][0]) + max(0.0, depth[o_] - v_[1]) + max(0.0, v_[5] - depth[s_]), 6)
                    lift_view[o_] = v_[:5]
                sure_view[o_] = _view(s_, o_, list(soft[o_]) + [n_ for n_ in single[o_] if n_ not in soft[o_]])[:5] \
                    if single[o_] else lift_view[o_]  # (what the REASONS read: without the one-source men too)
            except Exception as e:                    # noqa: BLE001 - never blocks the board: the read as it was
                print(f"sure-out read failed ({g.get(o_ + '_name')}): {str(e)[:80]}")
        # the studies' PROVEN angles (context factors, situational spots, the explorer): the single strongest one
        try:
            cx = _index(games, "context").facts(g)
        except Exception as e:                        # noqa: BLE001 - context is extra: never block the board
            print(f"context facts failed: {e}")
            cx = {}
        s_ml, n_ml = study_shift(games, g, "ml", cx)
        ph, ph_own = _shifted(ph, s_ml), _shifted(ph_own, s_ml)
        waiting = waiting_on(g, injuries)
        hurt_ = {sd_: hurt(g, sd_, injuries) for sd_ in ("home", "away")}
        nhl_w = {sd_: lg == "nhl" and nhl_hold_weighed(g, sd_, injuries) for sd_ in ("home", "away")}   # 🏒 12/15
        was_held = {sd_: hurt(g, sd_, injuries, weigh=False) if nhl_w[sd_] else [] for sd_ in ("home", "away")}
        news = sports_news.load()
        drama = {side: fresh_drama(sports_news.drama(news, lg, g[side], name=g.get(side + "_name") or "?",
                                                     others=team_names.get(lg, ())), lg, g[side], g["start"])
                 for side in ("home", "away")}       # (11/11: ESPN tags every team an article touches - the Kings got
        #                                              "opponent drama: suspension" off a Senators headline and it was
        #                                              the Predators +114 floor play's only named reason)
        talk = {side: sports_news.talk(news, lg, g[side], name=g.get(side + "_name") or "?", others=team_names.get(lg, ()))
                for side in ("home", "away")}         # (11/22: only real camp talk - sports_news.camp_talk)
        try:                                          # 🥅 hockey: is each side's known (confirmed / likely) starter
            g_roles = sports_goalies.roles(sp.CACHE.get("nhl") or [], g, now) if lg == "nhl" else {}   # its #1?
        except Exception as e:                        # noqa: BLE001 - unknown = no weight, never a blocked board
            print(f"goalie roles failed: {str(e)[:60]}")
            g_roles = {}
        fbs_game = None                               # 🔍 10/31: both college teams FBS? (the gap play's proof is FBS-only)
        if lg == "ncaaf":
            try:
                fbs_ = sp.fbs_set(games, g["start"])
                fbs_game = None if fbs_ is None else (g["home"] in fbs_ and g["away"] in fbs_)
            except Exception:                         # noqa: BLE001 - the files can't say: no filter
                fbs_game = None
        for side in ("home", "away"):
            other = "away" if side == "home" else "home"
            if n_out[side] - n_out[other] > MAX_EXTRA_OUT and not hurt_[side] and not weighed[side] and nhl_w[side] \
                    and not was_held[side]:                   # 🏒 12/15: hockey, no key man missing - weighed; the tag's stamp
                was_held[side] = [f"{n_out[side]} players out ({n_out[other]} for {g[other + '_name']})"]
            if n_out[side] - n_out[other] > MAX_EXTRA_OUT and not hurt_[side] and not weighed[side] and not nhl_w[side]:   # the more banged-up team: never
                hurt_[side] = [f"{n_out[side]} players out ({n_out[other]} for {g[other + '_name']})"]   # units (10/2:
                #                                    a lean still fills the board - its card names who's out)
            team, opp = (g["home_name"], g["away_name"]) if side == "home" else (g["away_name"], g["home_name"])
            base = {"game_id": g["id"], "league": lg, "side": side, "team": team, "opp": opp, "stype": g.get("stype") or "",
                    "team_id": g[side], "elo_edge": round(f["elo_pts"] * (1 if side == "home" else -1), 1),
                    "elo_raw": round(f.get("elo_raw", f["elo_pts"]) * (1 if side == "home" else -1), 1),   # (11/4 audit:
                    #                                  the rule check re-reads "the stronger team" against it - no home edge)
                    "fbs_game": fbs_game,
                    "raw_own": None if raw_h is None else round(raw_h if side == "home" else 1 - raw_h, 4),
                    "home": side == "home", "neutral": str(g.get("neutral")) == "1",   # (11/3: ncaab_big_home_fav)
                    "start": g["start"], "reasons": true_reasons(_reasons(side, f, g, lg, params,
                                                                          p_side=None if ph is None else (ph if side == "home" else 1 - ph)),
                                                                 games, g),   # (11/16: never a stale "revenge game")
                    "waiting": waiting, "hurt": hurt_[side], "hurt_weighed": was_held[side], "intl": str(g.get("intl")) == "1", "country": g.get("country", ""),
                    "lost_last": lost_last_in_series(games, g, side),
                    "opp_lost_last": lost_last_in_series(games, g, "away" if side == "home" else "home"),
                    "road_opener": side == "away" and home_opener(games, g),
                    "key_edge": (sm.KEY_EDGE[g["id"]] * (1 if side == "home" else -1)) if g["id"] in sm.KEY_EDGE else None,
                    "key_out_me": bool(key_out[side]),
                    "hot_key": HOT_KEY.get(g["id"]) == side,
                    "form_state": TEAM_STATE.get((lg, g[side])),     # (last margin, streak) - the overreaction angle
                    "pdo": PDO.get(g[side]) if lg == "nhl" else None,
                    "pdo_parts": sports_form.PDO_PARTS.get(g[side]) if lg == "nhl" else None,   # (11/17: plain-words card)
                    "pyth_luck": pyth_luck(games, g, side) if lg == "nhl" else None,
                    "ot_last": ot_last(games, g, side) if lg == "nhl" else None,
                    "season_games": season_games(games, g, side) if lg == "nba" else None,
                    "games_in": season_games(games, g, side) if lg == "ncaab" else None,   # (11/3: ncaab_early_road_dog)
                    "neutral_back": ncaab_neutral_back(games, g, side) if lg == "ncaab" else None,   # (11/5 daily s10)
                    "opp_games_in": season_games(games, g, other) if lg == "ncaab" else None,   # (11/3: ncaab_early_lock)
                    "mkt_trend": market_trend(games, g, side) if lg in MKT_TREND_LEAGUES else None,
                    "opp_ot_last": ot_last(games, g, other) if lg == "nhl" else None,
                    "g_role_me": g_roles.get(side), "g_role_opp": g_roles.get(other),   # (sports_goalies.roles)
                    "n1_sat": g_roles.get("sat", {}).get(side),       # (11/6 daily s10: games in a row its #1 sat)
                    "b2b_me": lg == "nhl" and sports_form.played_yesterday(LAST_STARTS, lg, g[side], g["start"]),
                    "coach": COACH.get((lg, str(g[side]))),
                    "fired_on": FIRED.get((lg, str(g[side]))),
                    "first_timer": (lg, str(g[side])) in FIRST_TIMER,
                    "ats_run": ATS[0].get((lg, g[side]), 0),
                    "big_cover": sports_form.big_cover(lg, g[side], g["start"]),
                    "revenge": lg in sports_form.REVENGE and ATS[1].get((lg, g[side], g[other]), 0) <= -sports_form.REVENGE[lg],
                    "outshot_me": outshot(lg, g[side], g["start"]), "outshot_opp": outshot(lg, g[other], g["start"]),
                    "hrs_me": sports_form.hours_since(LAST_STARTS, lg, g[side], g["start"]) if lg in sports_form.B2B_LEAGUES else None,
                    "hrs_opp": sports_form.hours_since(LAST_STARTS, lg, g[other], g["start"]) if lg in sports_form.B2B_LEAGUES else None,
                    "day_game_me": lg in sports_form.B2B_LEAGUES and sports_form.off_day_game(LAST_STARTS, lg, g[side], g["start"]),   # ☀️ 11/29
                    "rested_vs_b2b": lg in sports_form.B2B_LEAGUES   # 😮‍💨 12/27: a REST GAP - never when we played a day
                    and sports_form.rested_vs_b2b(LAST_STARTS, lg, g[side], g[other], g["start"]),   # game yesterday too
                    "tired_vs_rested": lg in sports_form.B2B_LEAGUES and sports_form.played_yesterday(LAST_STARTS, lg, g[side], g["start"])
                    and not sports_form.played_yesterday(LAST_STARTS, lg, g[other], g["start"]),
                    "dog_ctx": _dog_ctx(lg, g[side], g[other]),
                    "dog_more": _dog_more(games, g, side, other, lg),
                    "our_drama": drama[side][:1], "their_drama": drama["away" if side == "home" else "home"][:1],
                    # display only (the breakdown + the self-check's report-only groups): context facts, pregame talk
                    "ctx": sports_context.display(cx, side), "ctx_tags": sports_context.tags(cx, side),
                    "talk_ours": [{"kind": e["kind"], "headline": e.get("headline", "")} for e in talk[side][:2]],
                    "talk_theirs": [{"kind": e["kind"], "headline": e.get("headline", "")} for e in talk[other][:2]]}
            if base["their_drama"]:
                base["reasons"] = base["reasons"] + [f"opponent drama: {base['their_drama'][0]['kind']}"]
            if other in sure_view:                        # 🩹 12/27: their unsure men are no reason of ours
                sv = sure_view[other]
                base["reasons"] = base["reasons"] + absence_reasons(lg, sv[0], sv[1], n_out[side], sv[2], g[other + "_name"],
                                                                    ol=(sv[3], n_ol[side]) if sv[4] else None)
                if soft[other]:
                    base["opp_out_soft"] = list(soft[other])
                if soft_lift[side]:
                    base["soft_lift"] = round(soft_lift[side] * 100, 2)   # (points of win chance taken back off the own read)
            else:
                base["reasons"] = base["reasons"] + absence_reasons(lg, absent[other], depth[other], n_out[side], n_out[other],
                                                                    g[other + "_name"],   # (10/28: a fact the own read counts)
                                                                    ol=(n_ol[other], n_ol[side]) if ol_pts[other] else None)
            if single[other]:                             # 🔁 12/28: their men ONE source has out - no reason (above),
                base["opp_out_single"] = list(single[other])   # no card argument (sports_card_check.unsure_out)
            base["reasons"] = key_label(base["reasons"], key_out[other], pt_day(g))   # (11/15: never off a raw count)
            # how far the money has run AWAY from this side since the open (no-vig points; + = against it)
            if absent[side][1]:                           # (who's missing, for the card / the journal)
                base["absent"] = absent[side][1]
            if absent[other][0] or absent[side][0]:       # 💎 11/23: what the absence points put on (+) / took off (-)
                base["absent_lift"] = round((absent[other][0] - absent[side][0]) * 100, 2)   # this side's own read
                if other in lift_view:                    # 🩹 12/27: their unsure men put nothing on it (🔁 12/28: the
                    base["absent_lift"] = round((lift_view[other][0][0] - absent[side][0]) * 100, 2)   # read's own view)
            if depth[side]:                               # (the depth weight that moved the read, for the journal)
                base["depth_pts"] = round(depth[side] * 100, 1)
            if weighed[side] and weighed[other]:          # (11/11 THE BOOK: regulars out beyond the opponent's - the
                base["depth_gap"] = n_out[side] - n_out[other]   # tracker's "NFL dog, 2+ more regulars out" tag)
                if n_ol[side] or n_ol[other]:             # (11/19: starting offensive linemen out beyond the opponent's)
                    base["ol_gap"] = n_ol[side] - n_ol[other]
            base["drift"] = round(((mkt_open - mkt) if side == "home" else (mkt - mkt_open)), 4) \
                if mkt is not None and mkt_open is not None else 0.0
            odds = int(g[f"ml_{side}"])
            p = ph if side == "home" else 1 - ph
            if not (key_out["home"] or key_out["away"]):  # honest: the engine's own read, corrected by its record in
                p = sports_strength.calibrate(lg, p)      # this sport (a starter-out game goes by the market as is)
                if mkt is not None:                       # 10/1: the correction only takes back what the engine said
                    m_side = mkt if side == "home" else 1 - mkt   # OVER the line - never below the line's own number
                    if p < m_side <= (ph if side == "home" else 1 - ph):   # (college football's -6 put every favorite
                        p = m_side                        # 6-8 points under the line: "overpriced" across the board)
            p_own = ph_own if side == "home" else 1 - ph_own
            if soft_lift[side]:                           # 🩹 12/27: the lift from their unsure "out" comes back off
                p_own = min(0.99, max(0.01, p_own - soft_lift[side]))
            vd = VALUE_DOG.get(lg)                        # 🐶 a proven value dog: our own read 10-15 pts over the price
            p_mk = mkt if side == "home" else 1 - mkt
            value_dog = bool(vd and mkt is not None and 100 <= odds <= VALUE_DOG_MAX and vd[0] <= p_own - p_mk < vd[1])
            if value_dog:
                p = max(p, p_mk + vd[2])                  # credited only the lift it really won (the smaller half)
            trap = odds > 0 and sports_dogs.verdict(DOGS_ST, lg, odds, side == "home") == "trap"
            out.append({**base, "market": "ml", "line": None, "odds": odds, "dec": sd.decimal(odds), "p": p, "trap": trap,
                        "p_market": mkt if side == "home" else 1 - mkt, "edge": p * sd.decimal(odds) - 1,
                        "edge_own": p_own * sd.decimal(odds) - 1,
                        "reasons": base["reasons"] + _proven_reason(n_ml, s_ml if side == "home" else -s_ml)
                        + (["proven value dog: our read 10+ pts over the price - these won more than the book said, "
                            "3+ seasons"] if value_dog else [])})
            if lg in ("nhl", "mlb") and NO_PUCK_RUN_LINES:
                pass                                      # the owner, 9/29: no puck lines, no run lines on our board
            elif lg in ("nhl", "mlb") and g.get("spread_home", "") != "" and LINES_ST:   # puck line / run line: the chance
                line = float(g["spread_home"]) * (1 if side == "home" else -1)          # of winning by 2+, from the study
                sodds = sm._int(g.get(f"spread_{side}_odds"))
                pc = sports_lines.cover(LINES_ST, lg, ph, side, line)
                if pc is not None and sodds:
                    out.append({**base, "market": "spread", "line": line, "odds": sodds, "dec": sd.decimal(sodds),
                                "p": pc, "p_market": 1 / sd.decimal(sodds), "edge": pc * sd.decimal(sodds) - 1})
            if side == "home" and (TOTALS_ST.get(lg) or {}).get("proven") and g.get("total", "") != "":   # over/unders:
                key_ = (id(games), lg)                                                    # only in proven sports
                if key_ not in _TOT_STATE:
                    _TOT_STATE[key_] = sports_totals.state(games, lg)
                po = sports_totals.p_over(TOTALS_ST[lg], _TOT_STATE[key_], g)
                s_t, n_t = study_shift(games, g, "total", cx) if po is not None else (0.0, None)
                po = _shifted(po, s_t)                      # the strongest proven over/under angle (if any)
                if po is not None and max(po, 1 - po) >= OU_STRONG:   # only a strong, lock-level read ever makes it
                    for ou, pp in (("over", po), ("under", 1 - po)):
                        oo = sm._int(g.get(f"{ou}_odds")) or -110
                        out.append({**base, "side": ou, "team": ou.capitalize(), "opp": f"{g['away_name']} @ {g['home_name']}",
                                    "market": "total", "line": float(g["total"]), "odds": oo, "dec": sd.decimal(oo), "p": pp,
                                    "p_market": 1 / sd.decimal(oo), "edge": pp * sd.decimal(oo) - 1,
                                    "reasons": ["the engine's scoring read"] + _proven_reason(n_t, s_t if ou == "over" else -s_t),
                                    "ctx": sports_context.display(cx, ou, "total"),
                                    "ctx_tags": sports_context.tags(cx, ou, "total")})
            if lg in sm.SPREAD_LEAGUES and g.get("spread_home", "") != "":
                line = float(g["spread_home"]) * (1 if side == "home" else -1)
                sodds = sm._int(g.get(f"spread_{side}_odds")) or -110
                pc = sm.cover_p(params, f, g, side)
                if key_out["home"] or key_out["away"]:    # a starting QB out: our ratings still think the starter plays,
                    ho = sm._int(g.get("spread_home_odds")) or -110   # the book already moved for the backup - so the
                    ao = sm._int(g.get("spread_away_odds")) or -110   # spread read is the book's own line + the proven
                    pc = sd.no_vig(ho, ao) if side == "home" else 1 - sd.no_vig(ho, ao)   # spread/moneyline study only
                if pc is not None and ATS_ST:                 # moneyline vs spread disagreement (proven sports only)
                    ph_c = pc if side == "home" else 1 - pc
                    ph_c = sports_ats.adjust(ATS_ST, lg, g, ph_c)
                    pc = ph_c if side == "home" else 1 - ph_c
                s_sp, n_sp = study_shift(games, g, "spread", cx) if pc is not None else (0.0, None)
                if pc is not None:                            # the strongest proven cover angle (if any)
                    pc = _shifted(pc, s_sp if side == "home" else -s_sp)
                    out.append({**base, "market": "spread", "line": line, "odds": sodds, "dec": sd.decimal(sodds),
                                "p": pc, "p_market": 1 / sd.decimal(sodds), "edge": pc * sd.decimal(sodds) - 1,
                                "reasons": base["reasons"] + _proven_reason(n_sp, s_sp if side == "home" else -s_sp)})
    mark_hockey_favorites(out)
    weigh_mlb_drought(out)
    weigh_west_coast_road_fav(games, out)
    weigh_hoops_inside(games, out, now)
    mark_nba_paint(games, out, now)                   # 🏀 11/22 daily S1: the NBA team that shuts the paint (+1 / -1 on the dog)
    mark_nhl_puck(games, out, now)                    # 🏒 11/23 daily S4 / S6: sloppy on the road (-1 on the dog) / shelled (a lead)
    mark_doubleheader_game2(games, out)
    mark_nba_favorites(out)                           # 🏀 10/22: the NBA favorite reads off the books' price + its studies
    mark_nba_lost_man(games, out)                     # 🏀 11/3 daily: the NBA team that lost a rotation man (-2 / -0.03)
    mark_ncaaf_int_luck(games, out)                   # 🏈 11/4 daily: the interception-unlucky college dog (+2)
    mark_football_yard_luck(games, out)               # 🏈 11/10 daily: the scoreboard over the yards (college -1 / -0.02)
    mark_ncaab_rubber(games, out)                     # 🏀 11/3: the college hoops rubber-match dog (-2 in dog_spots)
    mark_ncaab_top_out(games, out)                    # 🏀 11/3 DEEP: the college hoops top scorer who missed the last game
    mark_ncaab_tuneup(games, out)                     # 🏀 11/20 daily: off a non-D1 tune-up vs a team off a D1 game (spread rank)
    mark_ncaab_deep(games, out)                       # 🏀 11/24 daily S9: the deep team on its second day (spread stack -/+0.02)
    mark_split(games, out)                            # 🏠 11/24 daily S1 / S2: the pros' home / road split (two tracker leads)
    mark_halves(games, out)                           # ⏱️ 11/25 daily S9: the college hoops second-half road team (a tracker lead)
    mark_glass_night(games, out)                      # 🏀 11/27 daily S2: beat up on the glass last game, neutral floor (a tracker lead)
    mark_low_night(games, out)                        # 📉 11/30 daily S4 / S5 / S8: the favorite's season-low night (the +2 taken back) + two leads
    mark_sched(games, out)                            # 🗓️ 12/1 daily S1 / S2 / S7: the NBA dog's second night (-1) + two hockey leads
    mark_resume(games, out)                           # 🏆 12/3 daily S1 / S7: the college hoops resume dog (-1, Jan-Mar, away) + an NBA lead
    mark_last(games, out)                             # 🏈 12/4 daily S4 / S8: the win that didn't cover, the loss that covered, the upset victim (tracker leads)
    mark_building(games, out)                         # 🏟️ 12/5 daily S4 / S1: the college hoops weak building (a fav weight + a spread rank weight) + the early league game (leads)
    mark_1205(games, out, elo)                        # 🪫 12/5 daily S2 / S6 / S7: the NBA short night, the NFL cross-conference game, the game after the best (tracker leads)
    mark_h1_lean(games, out)                          # 🕐 12/19 daily S1: the first-half moneyline's lean on a college hoops dog (a tracker lead)
    mark_1206(games, out)                             # 👌 12/6 daily S2: the side the card's threes edge would sell (a tracker lead)
    mark_1215(games, out)                             # ☀️ 12/15 daily S2 / S3: the NBA back-to-back that opened with a day game (tracker leads)
    mark_ncaab_ranked_road(games, out, elo.get("ncaab"))   # 🏀 11/3 FABLE: the top-25 team on the road in Nov-Dec (fade)
    mark_ncaab_ats_gap(games, out)                    # 🏀 11/3 FABLE: the hot-ATS side (fade) / the cold one
    mark_ncaab_reb(games, out)                        # 🏀 11/3 FABLE: the glass - season rebound margin, both teams
    mark_ncaab_coach(games, out)                      # 🏀 11/3 KNOWLEDGE (A): the coach on every side (new this season?)
    mark_ncaab_long_out(games, out)                   # 🏀 11/3 KNOWLEDGE (A): a regular out 4+ games running (-2 dog)
    mark_ncaab_race(games, out)                       # 🏀 11/3 KNOWLEDGE (A): Feb-Mar, 5+ back vs a contender (-3 dog)
    mark_ncaab_identity(games, out)                   # 🏀 11/3 KNOWLEDGE (A): turnover margin / offense-first from the box
    mark_ncaab_cbb10(games, out)                      # 🏀 11/12 FABLE: the rusty home side, the league leader on the road
    mark_deep_1112(games, out)                        # 🧪 11/12 DEEP: the college hoops non-league road favorite (spread rank)
    mark_ncaab_roster_mix(games, out)                 # 🏀 11/3 KNOWLEDGE (A): transfer / freshman minute shares (Feb-Mar rank)
    mark_ncaab_star_back(games, out)                  # 🏀 11/4 EXPERT: the top scorer's 2nd game back (-3 dog / -0.03 / rank)
    mark_ncaab_road_cold(games, out)                  # 🏀 11/4 EXPERT: the road dog 6+ short of its number on the road (-2)
    mark_ncaab_turmoil(games, out)                    # 🏀 11/4 EXPERT: the team in shambles (box + news) - fields, a tracker
    mark_ncaab_shooting(games, out)                   # 🏀 11/4 EXPERT: shooting form (cold / 3P-hot) - fields, two trackers
    mark_ncaab_spread_stack(out)                      # 🏀 11/11 FABLE: the college hoops spread fades added up (a tracker read)
    mark_ncaab_upset_winner(games, out, elo.get("ncaab"))   # 🏀 11/4 EXPERT: won last as a +150 dog over a top-25 team (a lead)
    mark_ncaab_facts(out)                             # 🏀 11/4 EXPERT: the good / bad fact lists on every college hoops dog
    weigh_favorites(out)                              # every sport's favorite weighed by the dog across from it (10/2)
    weigh_ncaab_away_fav(games, out)                  # 🏀 11/3: the Nov-Dec college hoops small favorite away from home
    weigh_ncaab_top_out(out)                          # 🏀 11/3 DEEP: ...and the favorite whose own top scorer missed it
    weigh_ncaab_eff_fav(games, out)                   # 🏀 11/3 DEEP: the slight favorite our efficiency ratings don't buy
    weigh_ncaab_new_coach_fav(games, out)             # 🏀 11/3 KNOWLEDGE (A): a first-year coach's small favorite, Jan-Mar
    weigh_ncaab_to_fav(out)                           # 🏀 11/3 KNOWLEDGE (A): the turnover-prone small favorite
    weigh_ncaab_building_fav(out)                     # 🏟️ 12/5 daily S4: the small home favorite in a weak building (-1 point)
    weigh_ncaab_star_back_fav(out)                    # 🏀 11/4 EXPERT: the favorite in its star's 2nd game back
    weigh_ncaab_tp_net_fav(out)                       # 🏀 11/9 daily: the favorite lucky from three this season (-2)
    mark_ncaab_dog_read(out)                          # 🐶🏀 11/4 DOG EXPERT: the dog read (weights + ratings + knowledge)
    weigh_ncaaf_fav_off_loss(out)
    weigh_ncaaf_fav_form_spot(out)
    mark_ncaaf_qb_change(games, out)                  # 🏈 11/11 wired: the college dog whose QB changed in its last 2 (🔍 skip)
    weigh_ncaaf_fav_qb_carousel(games, out)           # 🏈 11/7 daily: the college favorite on its 3rd+ QB this season (-2)
    weigh_nba_fav_vs_star_dud(games, out)             # 🏀 11/8 daily: the NBA favorite across from a star off a dud (-1)
    weigh_nhl_fast_starter_fav(games, out)            # 🏒 11/9 daily: the NHL favorite that wins 1st periods past its record (-1)
    for c in out:                                     # a PROVEN in-season trend backing this side: one more reason
        for market, side_, note, vd in sports_trends.lean(TRENDS_ST, c["league"], games.get(c["game_id"], {})):
            if vd in ("ride", "fade") and market == c["market"] and side_ == c["side"]:
                c["reasons"] = c["reasons"] + [f"trend: {note}"]
    return out


INTL_MIN_EDGE = 0.02           # overseas games are weird: they need twice the usual value


PLAY_MIN_P = 0.53              # THE LABEL STUDY (tools/tier_study.py, ~21k games the engine never saw, 9/28): the engine's
LOCK_P = 0.56                  # WIN % is honest (it hits what it says) but its disagreement with Vegas isn't (picks chosen
FIGHT_MAX = 0.03               # for "edge" hit 48% when it said 56%). So a play is picked by how likely it WINS:
                               #   53%+ = a real play (STRONG LEAN), 56%+ = a LOCK, the day's likeliest lock = Lock of the Day;
                               #   an underdog only as VALUE when a PROVEN angle backs it - never just the engine vs Vegas;
                               #   and never a side our own read says Vegas is overrating by 3+ points (fighting the line).


VALUE_DOG = {}                 # 🐶 proven value dogs: (lo, hi, lift) per league - a +100..+280 dog our OWN read has lo..hi
#                                points over the price. EMPTY on purpose (9/30 night): the engine retrained on seasons
#                                before 7/2024 and graded on the two since shows its dog edge exists only at the MORNING
#                                price (NFL own +8 dogs +20% there, -8% at game time; NHL +10% vs -12%) - the money follows
#                                its read and takes the value by game time. The board posts at 8 AM game day, at prices
#                                near the close, so no league qualifies there. (The earlier NHL / NCAAB 10-15 pt rule came
#                                from an engine tuned on all seasons - it flattered itself; the honest exam failed it.)
VALUE_DOG_MAX = 280            # (lo, hi, lift). Never longer than +280 (the owner: "+400 is crazy")


def proven(c):
    """A study-proven angle (it passed the out-of-sample proof bar) is behind this side."""
    return any(str(r).startswith(("proven", "trend:")) for r in c.get("reasons") or [])


DRIFT_MAX = 0.03               # the money has run 3+ no-vig points away from a side since the open: never the Lock,
                               # the Dog or a leg (9/29, the Astros: opened -143, the money ran to the White Sox all day,
                               # they lost. 10 seasons: a favorite the money runs from wins what the CLOSE says - 49-54%
                               # where the open said 56-64%, every league, old and new seasons). Our engine may go
                               # against the move only where the study proves it beats the pros (sports_sharps).


STALE_OPEN = ("nfl", "ncaaf")   # (10/1 bug hunt) a football "open" is the summer look-ahead line: 75-80% of NFL games
#                                 move 3+ points from it by kickoff - that's the season happening, not money running away


_FAIR_SCHED = []   # [games, its schedule] - one build per candidates() call (11/4 audit: fair_open rebuilt the whole
#                    230k-game schedule for EVERY football game - 50 calls x 0.9s = 50 of the 92 seconds of candidates()
#                    on the 11/7 slate; candidates() clears it, so a new slate never reads an old one)


def fair_open(games, g):
    """Football's real open: the first price our line history holds after both teams' last games (sports_early.ready /
    first_fair), as the home side's no-vig chance - or None."""
    try:
        import sports_early as se
        if not _FAIR_SCHED or _FAIR_SCHED[0] is not games or _FAIR_SCHED[2] != len(games):
            _FAIR_SCHED[:] = [games, se._schedule(games), len(games)]
        ff = se.first_fair(g["id"], se.ready(_FAIR_SCHED[1], g))
    except Exception:                                        # noqa: BLE001
        return None
    if not ff:
        return None
    ih, ia = (100 / (ff[0] + 100) if ff[0] > 0 else -ff[0] / (-ff[0] + 100)), \
        (100 / (ff[1] + 100) if ff[1] > 0 else -ff[1] / (-ff[1] + 100))
    return ih / (ih + ia)


def money_against(c):
    """The money's running away from this side - and our engine hasn't proven it knows better in this sport."""
    if c.get("drift", 0.0) < DRIFT_MAX or c.get("league") in STALE_OPEN:
        return False
    try:
        import sports_sharps
        return not sports_sharps.beats_the_move(c.get("league"))
    except Exception:                                    # noqa: BLE001 - no study yet: respect the move
        return True


def fighting(c):
    """Our own read (no line move) has this side 3+ points under what the price says: the engine is fighting Vegas.
    Or the money's running away from it (money_against): the pros already said no. Or the sport's proven weak for the
    engine (sports_strength: its picks below the price and losing, old and new games) - no Lock / Dog / leg there."""
    own = (c.get("edge_own", c["edge"]) + 1) / c["dec"]
    return own < 1 / c["dec"] - FIGHT_MAX or money_against(c) or sports_strength.weak(c.get("league"))


DOG_GATE = 8.0                 # the owner, 10/1 ("the engine should use everything we learned about dogs"): a football
#                                dog qualifies when its DOG SCORE - the engine's read over the price + every spot and
#                                fade (dog_spots / dog_more) - is 8+ points. Backtest (game-day prices, 2020-26): the
#                                spots added ROI at every level; NFL 8+ +10.0% on 212, last 3 + now +2.2% (2024 -24%,
#                                2025 +45%). College football didn't hold the last 3 seasons (-9.7%) - NFL only
DOG_SCORE_MAX_U = 2.0          # the owner, 10/1: "4 units on a +215 seems like a lot" - a dog picked by the dog score
#                                (dog_p) carries 2u at most until the score proves itself live
NHL_DOG_GATE = 6.0             # hockey (10/1 per-sport backtest, every dog +100..+220, 2018-26, the live read + every
#                                spot and fade): score 6+ won 48.7%, +12.8% on 542 (7 of 7 seasons up; 2023+ +18%,
#                                this season +11%) - the own read alone LOST; it's the weighed factors (a LEAD: the
#                                spots came from these seasons - graded live from here)
NBA_DOG_GATE = 4.0             # the owner, 10/9 ("nba gets a dog"): the 10/9 NBA replay - no NBA dog could ever be the
#                                Dog (dog_gate had no NBA branch); a dog score 4+ (chosen on 2023-24) went 15-12, +11.5u
#                                on 27 blind 2024-26 - a LEAD, so the NBA Dog is ½u (DOG_UNITS_BY) with its own record
DOG_UNITS_BY = {"nba": 0.5, "ncaab": 0.5, "nhl": 1.0}   # the Dog of the Day's FLOOR by sport (everything else DOG_UNITS).
#   nhl 1.0 was the owner's 10/10 flat size ("the engine's been ass with hockey dogs"); he lifted it 10/16 ("hockey dogs
#   don't have to be specifically one unit ... two units or even three") and the 10/23 plan sizes every hockey Dog whose
#   OWN read beats the price at S6_DOG_UNITS (2u) like football - the hockey own-over Dog is the replay's best cell
#   (88-81, +19.9% on 169, blind +30.5%, 3 of 4 seasons up). So 1.0 here is only the pre-10/23 floor (dog_units).
#   (ncaab: the owner 10/10, the ½u lead treatment; nba: 10/9, ½u.)
NCAAF_DOG_GATE = 4.0           # college football (the same 10/1 per-sport backtest, the live read + every spot and fade):
#                                4+ won 48.7%, +18.9% on 228 (7 of 8 seasons up, 2023+ +17%) - but this season's first
#                                9 went -46% and a narrower game-day test was -9.7% since 2023: a LEAD, graded live
#                                (the owner, 10/1: "only one way to prove it - you do it"; UConn +210)
NHL_BEST_DOG_MIN = 3.0         # ...and the best hockey dog of the day (score over NHL_BEST_DOG_MIN). Was 0 (2023+ +11.7% on the
#                                replay whose hockey read the 10/25 sweep voided). THE 10/28 HOCKEY AUDIT (the owner: "our hockey
#                                picks are ass ... tighten up on hockey"; the 10/27 funnel dump re-read, the FIXED hockey read,
#                                1,097 board days 2023-26 + live): the best fallback dog a day at score 0-3 went 30-44, -10.1%;
#                                at score 3-6 63-62, +17.8% (3 of 4 seasons up); own read over or under the price, the same split
#                                (own-over 0-3: 6-9). Live, 11 of the first 12 hockey Dogs were this fallback (4-8). A score 0-3
#                                dog can still be a ½u floor play (the floor's hockey plays at 0-3: 19-12) - never the Dog of the Day.
NHL_FALLBACK_OWN_GAP = 2.0     # 🏒 10/29 (afternoon sweep, the owner: "we need to win more hockey"; the Blue Jackets +205 Dog sat
#                                over the no-vig market by 0.45): the FALLBACK hockey Dog (best_hockey_dog) needs its own read
#                                this many points OVER the no-vig market - not just "not under" it. The 10/29 ten-study table
#                                (9,533 NHL finals 2018-27, the live read fit on train 2018-23, held out 2023-27, dogs +100..+350
#                                not on a b2b, own read not under the market): today's rule 957-1521 -5.6% train / -2.2% held
#                                (1 of 4 up); "never past +199" instead 858-1263 -5.4% / -1.1% (2 of 4); own read 2+ over
#                                135-174 +5.0% (4 of 5 up) / 99-132 +0.5% (2 of 4) - the only version up in both halves;
#                                both rules together +3.1% / -2.3% (the +200..+350 2+-over dogs went 8-12 held, +30%, and the
#                                cap threw them out). The dog over by UNDER 2 at +200..+350 (the Jackets' cell) 88-240 -9.5% /
#                                56-162 -13.2%. Inside the 2+ rule the one cell up both halves is +100..+150 (+2.9% / +2.9%,
#                                3 of 4 up); +151..+199 2+-over 14-33 held - the WATCH stands. In the live read "2+ over the
#                                market" IS the rested dog vs a favorite on a back-to-back (540 of 540) - the fallback Dog is
#                                now that spot plus the 3+ score. Live hockey Dogs 9/30-10/29: 14 of 16 sat under 2 (3-10,
#                                one open); the 2 over went 0-2 (Flyers +110, Sharks +145) - too few to say anything.
NCAAB_DOG_EDGE = 0.04         # college hoops dogs the engine's own read likes over the price: +4% to +8% across the
#                                cutoffs, up every one of the last 3 seasons (the 10/1 confidence backtest)
NCAAB_DOG_RULE = "off"         # 💰 10/30 SIZING: OFF - every college hoops Dog replay lost (10/10 flat, 10/24 -9.2% 1 of 4, 10/30 13-20 -25.5% / -8.6% 0 of 3); was "score" from the owner, 10/10: "we need college basketball dogs" -> the NBA-style gate (the best of the three blind); was "own". The owner's call (10/10 blind replay, every ncaab dog +100..+220 on 560 board days 2022-26,
#                                closing prices, params re-tuned each July): "own" = today's NCAAB_DOG_EDGE gate (2022-24
#                                -4.7% on 471; blind 2024-26 14-22, -15.8% on 36); "score" = a dog-score gate like the
#                                NBA's at NCAAB_DOG_GATE (4+: -1.2% on 459; blind 38-44, -0.1% on 82 - flat, 1 of 2
#                                seasons up); "off" = college hoops dogs carry no units (no college hoops Dog of the Day).
#                                Nothing cleared the five checks - the default stays "own" until the owner decides
NCAAB_DOG_GATE = 4.0


DOG_OWN_RULE = {"nhl": "market", "nba": None}   # 🏒🏀 THE 10/27 FABLE FUNNEL (the owner: "we need unit plays, especially
#   basketball ... figure this out"): the own-read rule is read per sport. Hockey: the live hockey read is the LINE plus
#   b2b / rest, so a gated dog's own read sits between the no-vig market and the juice almost always (replay 2023-26, the
#   fixed hockey read: 153 of 153 score-6+ dogs the rule killed sat there - 78-75, +15.6% flat, 2 of 3 seasons; "under the
#   no-vig market" 0 of 153) - the rule became "beat the vig", which that read can't; the score gate (6+, 7 of 7 seasons on
#   542 when built) decides, the own read only has to NOT sit under the no-vig market. NBA: no own-read rule - the gate
#   (score 4+) alone: own-under dogs 14-13 +30.6% on 27, own-over 4-5 +52.8% on 9 (2 of 3 seasons each; the 10/9 lead
#   15-12 +11.5u); the own-under NBA Dog stays ½u (thin), own-over 1u. Football / college hoops keep the 10/23 plan's rule
#   (college "between" 1-4; college hoops own-over -19.6% is the owner's ½u lead, untouched). results/audit_1027.md.


FOOTBALL_CHECK_FROM = "2026-11-14"     # 🏈 11/12 DAILY STUDIES - FOOTBALL'S MONEY CHECK RE-BASED (results/studies/daily_1112/
FOOTBALL_CHECK_PARTS = ("dog",)        # mc1-mc3; the deep program's open item (c)). From this Pacific game day a FOOTBALL DOG
NFL_DOG_GATE_WEIGHED = None            # - the Dog of the Day, the one-game-day Dog, the runner-up dog play, every path
#   dog_own_ok guards - needs, on top of today's own-read rule, its HONEST weighed read over the real price: the books'
#   no-vig close + its dog score's STUDY part (weighed_dog_beats - the score minus its own-read term). Why: the football
#   own read stands on the old-fit dials, which know nothing the close doesn't (b ~0) and read a home dog 7-10 points over
#   a close that was right - "own read over the price" let dogs through on that tilt. THE THREE ARMS on the replay board
#   (funnel3.py: every football board day 2023-10 -> 2026-11-10, the whole board competing, closes, re-tuned each July,
#   the 11/14 rules), football unit plays: TODAY (old fit + own read) 52-36 +15.1% flat, +8.4u on 81.5u - its favorites
#   37-16 +6.1u (held out 28-11 +5.9u, this season 21-9 +4.5u), its DOGS 15-20 +2.3u on 49u (held out -0.0u on 41u, this
#   season 5-9 -3.7u); THE HONEST DIALS (BLEND_STABLE_SKIP = ()) 11-2 - the Locks only, the favorites they drop went 28-13
#   +5.1u; THE HONEST DIALS + the weighed check 25-12 +14.9u on 39.5u (favorites 15-4 +3.2u; dogs 10-8 +11.7u but held
#   out 6-6 -0.1u, this season 1-2 -3.7u). So football keeps its dials (sports_model.BLEND_STABLE_SKIP) and its favorite
#   check, and the DOG half is re-based. Among the dogs today's check passes (old own read over the price, 416 football
#   dogs +100..+350 on the replay days), the study part over the price KEEPS 59-84 +13.0% (train +10.5% / held +14.5%,
#   4 of 4 seasons up) and DROPS 91-182 -11.8% (train -8.7% / held -13.2%, 0 of 4 up); on the board, the old arm's Dogs
#   it keeps 3-2 +5.9u, drops 12-18 -3.5u; LIVE (blind, 9/27-11/8, joined to the replay rows) the football dogs it keeps
#   7-10 +5.7u, drops 5-17 -2.8u. No size changes; the NFL Dog gate stays 8. FOOTBALL_CHECK_PARTS "fav" (a favorite's
#   weighed read, w_p, in own_beats / own_margin / thin_edge) is the studied favorite half - NOT wired (it only means
#   something on honest dials, and those drop the winning favorites).


def football_weighed(c, part):
    """🏈 Football's money check reads the weighed read for this side (part "dog" / "fav") - FOOTBALL_CHECK_FROM on."""
    return part in FOOTBALL_CHECK_PARTS and c.get("league") in ("nfl", "ncaaf") and pt_day(c) >= FOOTBALL_CHECK_FROM


def weighed_dog_beats(c):
    """A dog's HONEST weighed read - the books' no-vig number plus its dog score's STUDY part (the whole score minus its
    own-read term, dog_score_base) - over the REAL price we pay, juice in. (On honest dials the own-read term is ~0 and
    this is the close + the whole score.)"""
    if not c.get("dec"):
        return False
    try:
        study = dog_score(c) - dog_score_base(c)
    except (KeyError, TypeError, ZeroDivisionError):
        return False
    return ((c.get("p_market") or 1 / c["dec"]) + study / 100) * c["dec"] > 1


def dog_own_ok(c):
    """The 10/23 plan's own-read rule for EVERY path to the Dog of the Day (and a dog_play): a dog whose OWN ratings read
    sits under the price is never the Dog (own over +12% / +8.7% blind on 254; under -8% / -11.6% on 133). 10/24 audit: the
    rule lived inside dog_gate only - a dog carried by a PROVEN angle (good() through proven(c)) walked past it.
    10/27: per sport (DOG_OWN_RULE) - hockey against the no-vig market, the NBA none, the rest against the real price."""
    if DOG_NEEDS_OWN and football_weighed(c, "dog") and not weighed_dog_beats(c):
        return False                                         # (🏈 11/12 daily: a football dog's studies have to beat the
        #                                                      price on the close too - FOOTBALL_CHECK_FROM)
    if not DOG_NEEDS_OWN or c.get("edge_own") is None:
        return True
    rule = DOG_OWN_RULE.get(c.get("league"), "price")
    if rule is None:
        return True
    if rule == "market":
        if c.get("p_market") is None or not c.get("dec"):
            return c["edge_own"] > 0
        return (c["edge_own"] + 1) / c["dec"] >= c["p_market"]
    return c["edge_own"] > 0


def dog_gate(c):
    """A dog the engine's WEIGHED read says is underpriced (never one factor alone - the whole dog score). 10/23 plan: and
    its OWN ratings read beats the price too (own over +12% / +8.7% blind, under -8% / -11.6%)."""
    if c.get("market") != "ml" or not 100 <= c.get("odds", 0) <= DAILY_DOG_MAX or c.get("trap") or fighting(c):
        return False
    if not dog_own_ok(c):
        return False
    lg = c.get("league")
    if lg in ("nfl", "nhl", "ncaaf", "nba"):
        sc = round(dog_score(c), 2)
        gate = {"nfl": DOG_GATE, "nhl": NHL_DOG_GATE, "ncaaf": NCAAF_DOG_GATE, "nba": NBA_DOG_GATE}[lg]
        if lg == "nfl" and NFL_DOG_GATE_WEIGHED is not None and football_weighed(c, "dog"):
            gate = NFL_DOG_GATE_WEIGHED
        if sc >= gate:
            c["dog_p"] = round(min(0.95, (c.get("p_market") or 1 / c["dec"]) + sc / 100), 4)   # (its units: the weighed read)
            c["dog_score"] = sc                              # (10/16: the posted leg keeps the score its units rode on -
            return True                                      #  the sizing audit had to back it out of dog_p)
        return False
    if lg == "ncaab" and NCAAB_DOG_RULE == "score":          # (10/10: the NBA-style gate, the owner's option)
        sc = round(dog_score(c), 2)
        if sc >= NCAAB_DOG_GATE:
            c["dog_p"] = round(min(0.95, (c.get("p_market") or 1 / c["dec"]) + sc / 100), 4)
            c["dog_score"] = sc
            return True
        return False
    if lg == "ncaab" and NCAAB_DOG_RULE == "own" and c.get("edge_own") is not None:
        own = (c["edge_own"] + 1) / c["dec"]
        if own - (c.get("p_market") or 1 / c["dec"]) >= NCAAB_DOG_EDGE:
            c["dog_p"] = round(own, 4)
            return True
    return False


def hockey_own_gap(c):
    """How many win-% points the side's OWN read sits over the books' no-vig number (None when either is missing)."""
    if c.get("edge_own") is None or not c.get("dec") or c.get("p_market") is None:
        return None
    return round(((c["edge_own"] + 1) / c["dec"] - c["p_market"]) * 100, 2)


def hockey_own_gap_ok(c):
    """🏒 10/29: the fallback hockey Dog's own read sits NHL_FALLBACK_OWN_GAP+ points over the no-vig market (the Blue
    Jackets +205 were over by 0.45 - the losing cell). No read / no market = not the fallback Dog."""
    if not DOG_NEEDS_OWN:                                    # (the 10/23 plan's own-read rule off = no own-read rule at all)
        return True
    gap = hockey_own_gap(c)
    return gap is None or gap >= NHL_FALLBACK_OWN_GAP        # (no read / no market to judge = dog_own_ok's call, as before)


def best_hockey_dog(cands, taken=()):
    """The owner, 10/1: "every day there's dogs that smack - the engine has to find the one with the most value." No
    real-value dog anywhere = the hockey dog the whole dog score likes best (over 0, +100..+220, never a trap, never one
    its own read fights), only when that weighed read still beats its price (backtest: the best one a day, 2023+ +11.7%,
    this season +17%)."""
    best = None
    for c in cands:
        if c.get("league") != "nhl" or c.get("market") != "ml" or not 100 <= c.get("odds", 0) <= DAILY_DOG_MAX \
                or c["game_id"] in taken or c.get("trap") or c.get("waiting") or fighting(c):
            continue
        if not dog_own_ok(c) or not hockey_own_gap_ok(c):
            continue                                         # (10/27: the hockey own read against the no-vig market - DOG_OWN_RULE;
            #                                                   10/29: and 2+ points over it - NHL_FALLBACK_OWN_GAP)
        sc = round(dog_score(c), 2)
        dp = min(0.95, (c.get("p_market") or 1 / c["dec"]) + sc / 100)
        if sc > NHL_BEST_DOG_MIN and dp * c["dec"] - 1 >= MIN_EDGE and (best is None or sc > best[0]):   # (10/3 sweep:
            #   the Jets +105 went up as the Dog, 1u, on a weighed read 0.04 points over the price - MIN_EDGE holds for
            #   the Dog like every other unit play: real value, 1%+)
            best = (sc, c, dp)
    if best:
        best[1]["dog_p"] = round(best[2], 4)
        best[1]["dog_score"] = best[0]                       # (10/16: the posted leg keeps the score - the 10/16 sizing
        return best[1]                                       #  audit found 8 of 10 live hockey Dogs were this fallback)
    return None


def score_reason(c):
    """🏀 10/28 (the owner, a 12-game slate with no NBA unit play - the Bucks +270, dog score +4.7 over the gate of 4, sat
    "kept off: no named reason"): the dog score IS the engine's whole read on an NBA dog - the own read vs the price plus
    every weighed NBA dog study (the 12+ game slate, rested vs a back-to-back, off a blowout loss, the home dog in games
    6-10, the 10/21 twenty studies). A model-factor reason (_reasons: the stronger team, rest...) rarely fires on a dog, so
    a gated dog had no "named reason" and good() / the floor threw it out - the 10/9 and 10/27 replays never asked for one.
    An NBA moneyline dog +100..+350 the score likes (NBA_FLOOR_SCORE+, the floor's bar) gets the score as its named reason.
    Adds to c["reasons"] in place (once); never a trap, never one the own read is fighting.
    🏈 10/28 (THE NAMED REASON - the owner: "there's always a reason ... the engine has a bug"): the same hole in football.
    New Mexico St +130 (home vs Jax State) passed every college Dog check - own read 47.7% vs a 41.7% price, dog score
    +6.0 over the gate of 4 - and the whole score WAS that own read: the home-dog edge plus the big dog study's price
    correction (sports_dogs.adjust), the one thing the college own read counts in (trust 0 - the model's factors never
    move it, so "the stronger team" / rest / travel can't name a college dog). A college dog's named reason is the fact
    the read stands on: how far its own read sits over the price, plus every dog study that added points (off a bye, off
    a 17+ win, the favorite lost its last, a .700 team, revenge, the market's overreaction). Words, no model names.
    SCORE_REASON_LEAGUES says where the score is a reason that unlocks units (the owner's 10/23 "KEEP A" replay: gated
    college dogs with no named reason went 84-132, -7.9% - the 10/28 replay re-judges that group as the newly-named one;
    see SPORTS_FINDINGS 10/28). Off that list it is still a card fact (c["score_fact"]), never a reason."""
    if c.get("market") != "ml" or c.get("reasons") or c.get("trap") or not DOG_MIN <= c.get("odds", 0) <= DAILY_DOG_MAX:
        return
    lg = c.get("league")
    if lg not in ("nba", "nfl", "ncaaf", "nhl"):
        return
    try:
        if fighting(c):
            return
        sc = round(dog_score(c), 1)
    except Exception:                                        # noqa: BLE001 - no score = no reason
        return
    if lg == "nhl":                                          # 🏒 11/4 FABLE - PLAYS EVERY DAY (the owner: "we don't have anything
        #                                                      for hockey, which is ridiculous"): the Senators +110 at Buffalo
        #                                                      cleared the hockey Dog gate (score +6.39, own read over the no-vig
        #                                                      number) and never went up - a hockey dog almost never carries a
        #                                                      model-factor reason, and the 10/28 fix named the score for the
        #                                                      NBA / football only. The 10/30 funnel rows: gated hockey dogs with
        #                                                      no named reason 59-52 +23.7% on 111 (train +21.2% / held +29.9%,
        #                                                      4 of 4 seasons) - better than the named ones (+13.7%); 80 of 244
        #                                                      gated-dog days had no hockey Dog for it. Live 10/15-10/24: the
        #                                                      Sharks +110, Islanders +110, Ducks +102 all skipped, all won.
        #                                                      Only a dog that CLEARS the gate (6+) with its own read not under
        #                                                      the no-vig market - the floor's no-reason hockey dogs under 6 lose
        #                                                      (-4.8% on 341), so they keep needing a real reason.
        if round(dog_score(c), 2) < NHL_DOG_GATE or not dog_own_ok(c):
            return
        own = (c["edge_own"] + 1) / c["dec"] if c.get("edge_own") is not None else None
        over = (f"our read {round((own - c['p_market']) * 100, 1):+g} points on the no-vig number" if own is not None
                and c.get("p_market") is not None else "our read against the no-vig number")
        why = hockey_dog_facts(c)
        c["reasons"] = [f"the hockey dog score backs it: +{sc:g} ({over}" + (", " + ", ".join(why) if why else "")
                        + " - every hockey dog angle weighed)"]
        return
    if lg == "nba":
        if sc >= NBA_FLOOR_SCORE:
            mo = c.get("dog_more") or {}
            n_sl = mo.get("slate") or 0                      # (10/29 sweep: the score is NOT "points over the price" - it
            why = f" on a {n_sl:g}-game slate" if n_sl >= NBA_SLATE_BIG else ""   # is the read vs the price PLUS the
            own = (c["edge_own"] + 1) / c["dec"] if c.get("edge_own") is not None else None   # studies; and a 13-game
            over = (f"our read {round((own - c['p_market']) * 100, 1):+g} points on the price" if own is not None   # night
                    and c.get("p_market") is not None else "our read against the price")       # said "12-game slate")
            c["reasons"] = [f"the NBA dog score backs it: +{sc:g} ({over}, every NBA dog study weighed{why})"]
        return
    gate = {"nfl": DOG_GATE, "ncaaf": NCAAF_DOG_GATE}[lg]
    if sc < gate or not dog_own_ok(c) or c.get("edge_own") is None or c.get("p_market") is None:
        return
    own = (c["edge_own"] + 1) / c["dec"]
    over = round((own - c["p_market"]) * 100, 1)
    if over <= 0:
        return
    why = [f"our own read has them {over:g} points better than the price says" + (" (a home dog the books overprice)"
                                                                                  if c.get("home") else "")]
    why += dog_study_facts(c)
    fact = "; ".join(why) + f" - dog score +{sc:g} over the gate of {gate:g}"
    c["score_fact"] = fact
    if lg in SCORE_REASON_LEAGUES:
        c["reasons"] = [fact]


SCORE_REASON_LEAGUES = {"nba", "nhl"}   # where the dog score (the own read + the studies) is a named reason that unlocks
#   units: the NBA (10/28 AM - the 10/27 NBA replay never asked for a reason) and, from 11/4, hockey at the Dog gate (6+ with
#   the own read not under the no-vig market - PLAYS EVERY DAY, results/studies/plays_every_day_1104/). NOT football: the 10/28 replay of every
#   board day 2023-10..2026-10 (results/studies/named_reason_1028/) - college dogs +100..+350 passing every own-read check
#   with NO named reason went 27-55, -8.1% on 82; the ones whose own read alone cleared the gate (the New Mexico St shape)
#   1-4, -46% (all five home dogs, all 2026); the 10/23 study's 84-132, -7.9% again. A fact the card names (score_fact),
#   never the reason that puts units on it. Turning football on = the owner's call, with a replay that says otherwise.


def hockey_dog_facts(c):
    """🏒 The hockey dog angles that ADDED points to this dog's score (dog_score's NHL lines), in words - the facts inside
    the gated hockey dog's named reason (11/4). Only what fired; nothing = an empty list."""
    out = []
    if c.get("rested_vs_b2b"):
        out.append("rested against a team that played last night")
    pdo = c.get("pdo")
    if pdo is not None and pdo <= sports_form.PDO_BAD:
        out.append(f"the puck luck's been against them (PDO {pdo:.0f})")
    if (c.get("pyth_luck") or 0) <= PYTH_UNLUCKY and c.get("pyth_luck") is not None:
        out.append("their goals say they're better than their record")
    if c.get("opp_ot_last") == "ot_loss":
        out.append("the favorite's coming off an overtime loss")
    if c.get("ot_last") == "ot_win":
        out.append("off an overtime win")
    if (c.get("drift") or 0.0) <= -0.02:
        out.append("the money's come in on them since the open")
    k = c.get("key_edge")
    if k is not None and k <= -0.4 and not c.get("hot_key"):
        out.append("the books overpay for the other goalie's hot run")
    if c.get("opp_lost_last"):
        out.append("the favorite lost the last one")
    return out


def dog_study_facts(c):
    """The dog studies that ADDED points to this football dog's score, in words (the card's facts, the score's reason)."""
    lg, mo, x = c.get("league"), c.get("dog_more") or {}, c.get("dog_ctx") or {}
    out = []
    if mo.get("bye") and (lg != "nfl" or nfl_bye_dog_pts(c)):   # (11/15: the NFL bye adds nothing from the 11/16 games)
        out.append("off a bye against a team that played last week")
    if (mo.get("last_margin") or 0) >= 17:
        out.append(f"off a {mo['last_margin']:g}-point win")
    if x.get("opp_won") is False or c.get("opp_lost_last"):
        out.append("the favorite lost its last game")
    if lg == "ncaaf" and (mo.get("win_pct") or 0) >= 0.70:
        out.append(f"a {mo['win_pct']:.3f} team getting plus money")
    if lg == "nfl" and tuple(mo.get("record") or ()) == (0, 2):
        out.append("the 0-2 team as a dog")
    if lg == "nfl" and mo.get("east_west"):
        out.append("an East Coast team out West")
    if c.get("revenge"):
        out.append("got blown out by this team last meeting")
    try:
        if overreact(c):
            out.append("off a blowout loss the market overreacts to")
    except Exception:                                        # noqa: BLE001
        pass
    return out


def good(c):
    """A real play: likely to win by the engine's (honest) win %, a real reason behind it, and no red flags.
    Over/unders keep their own value rule (their study proves them separately). Anything else is filler."""
    score_reason(c)                                    # (🏀 10/28: an NBA dog the dog score likes names the score)
    if c.get("trap") or not c.get("reasons"):          # a dog the big study proved books overprice / no reason: never
        return False
    if c.get("market") == "total":
        need = MIN_EDGE + sports_selfcheck.extra_edge(SELF_ST, c)
        return c["edge"] >= need and c.get("edge_own", c["edge"]) >= need
    if fighting(c) or hockey_fav_bad(c):
        return False
    if c["odds"] >= 100:                               # an underdog: VALUE only when a proven angle says it's underpriced
        if c["odds"] > DOG_DAY_MAX:                    # (10/3 sweep: the owner's "no dog past +280" only lived on the
            return False                               #  Dog of the Day - a +400 with a proven trend was a ½u value play)
        return (proven(c) and c["edge"] >= MIN_EDGE) or dog_gate(c)   # ...or the whole dog score does (10/1)
    need = PLAY_MIN_P + (0.02 if c.get("intl") or c.get("our_drama") else 0.0)   # overseas / our own drama: a higher bar
    need += sports_selfcheck.extra_edge(SELF_ST, c)     # the self-check (every graded pick, leans too): where a kind of
    return c["p"] >= need                               # pick hits below what we said, it needs a higher win % to go up


def _parlay(cands, n, top=40):
    """Best n-leg parlay: good legs only, one leg per game, no huge favorites; the highest chance to hit
    (no payout chasing - a proven engine over big tickets)."""
    pool = sorted((c for c in cands if good(c) and c["odds"] >= MAX_FAV), key=lambda c: -c["edge"])[:top]
    if n > 3:                                     # big parlays: the likeliest good leg per game, then the likeliest games
        per_game = {}
        fill = sorted((c for c in cands if c["odds"] >= MAX_FAV and not good(c) and c["market"] == "ml"),   # spreads: value only
                      key=lambda c: (not c.get("reasons"), -c["p"]))            # the 8-leg always goes up: if the
        for c in pool + fill:                                                   # slate's short on value, the likeliest
            if c["game_id"] in per_game and good(per_game[c["game_id"]]) and not good(c):   # legs fill it
                continue
            if c["game_id"] not in per_game or (c["p"], c["edge"]) > (per_game[c["game_id"]]["p"], per_game[c["game_id"]]["edge"]):
                per_game[c["game_id"]] = c
        legs = sorted(per_game.values(), key=lambda c: (not good(c), -c["p"], -c["edge"]))[:n]   # value legs first
        if len(legs) < n:
            return None
        dec, p = 1.0, 1.0
        for c in legs:
            dec *= c["dec"]
            p *= c["p"]
        return {"legs": legs, "dec": dec, "p_hit": p}
    best = None
    for combo in itertools.combinations(pool, n):
        if len({c["game_id"] for c in combo}) < n:
            continue
        dec, p = 1.0, 1.0
        for c in combo:
            dec *= c["dec"]
            p *= c["p"]
        key = (p, p * dec)
        if best is None or key > best[0]:
            best = (key, combo, dec, p)
    if not best:
        return None
    _, combo, dec, p = best
    return {"legs": list(combo), "dec": dec, "p_hit": p}


def one_side(cands):
    """One side per game - never both teams. Value wins, unless the other side is a lock or a strong lean."""
    side, ou = {}, {}
    def rank(c):                     # value first - a popular favorite with no value never blocks the other side;
        g_ = good(c) and c["odds"] >= MAX_FAV   # (10/1 bug hunt: a -162 we can't post hid the +136 dog)
        #                              among real value plays: a lock / strong lean first; otherwise the bigger edge
        u_ = g_ and real_value(c)   # (10/16 NBA readiness replay: the 76ers -123 - a 54% favorite whose OWN read was
        #                              under its price, a lean at most - hid the gated Grizzlies +103 (dog score 4.3),
        #                              so the Dog of the Day slot sat empty and the dog went up as a ½u play. A side
        #                              that's a real UNIT play (its read beats the price) outranks one that can't carry units)
        return (c["odds"] >= MAX_FAV, g_, u_, g_ and leg_tier(c) == "lock", g_ and c["p"] >= STRONG_LEAN_P, c["edge"])
    for c in sorted(cands, key=rank, reverse=True):
        (ou if c.get("market") == "total" else side).setdefault(c["game_id"], c["side"])   # one side / one total each
    return [c for c in cands if c["side"] == (ou if c.get("market") == "total" else side).get(c["game_id"])]


DOG_IN_PARLAY_P = 0.50       # the Dog only rides in the parlays when the engine's confident in it: it thinks the
                             # underdog actually wins (50%+)


def _combo(legs, lean=False):
    dec, p = 1.0, 1.0
    for c in legs:
        dec *= c["dec"]
        p *= c["p"]
    return {"legs": list(legs), "dec": dec, "p_hit": p}


def make_board(cands, lock_game=None, allow_lean=False, avoid=(), core=None, fixed=None):
    """{kind: pick or None} - the owner's ladder (option A, accuracy first):
      Lock   = the engine's surest call
      2-leg  = the Lock + the next surest call
      3-leg  = the 2-leg + one more
      Dog    = its own pick, never in the parlays, on a game none of them use
      8-leg  = every call above + the next surest real plays to make 8 (locks and value only - every leg counts);
               not 8 real plays = no 8-leg that day.
    fixed: {kind: [legs]} already posted today (a pick posted earlier is built on, never rebuilt)."""
    cands = one_side(cands)
    fixed = fixed or {}
    slate_games = {c["game_id"] for c in cands}               # (10/2 audit: decided on the WHOLE slate - after `avoid`,
    if avoid:                                                # (10/1 bug check: a later Lock / Dog landed on a game
        cands = [c for c in cands if c["game_id"] not in avoid]   # that was already a unit play - double units)
    if len(slate_games) == 1 and len({c["game_id"] for c in cands}) == 1:   # a one-game day: one PICK OF THE DAY
    #                                                   the last unpicked game of a 3-game day read as a "one-game day")
        solo = max((c for c in cands if good(c) and c["odds"] >= MAX_FAV and solo_real(c, cands)),
                   key=lambda c: (round(c["p"] * 50), c["edge"]), default=None)   # (🚫 12/25: never a lean-grade side)
        if solo is None and not solo_lean_gone(cands):        # a one-game day (Monday/Thursday night) ALWAYS gets a pick:
            solo = max((c for c in cands if c["odds"] >= MAX_FAV and not c.get("trap") and not fighting(c)
                        and not (c["market"] == "spread" and c.get("edge_own") is None and abs(c["p"] - 0.5) < 0.005)),
                       key=lambda c: (c["p"], c["edge"]), default=None)   # the side likeliest to win (a lean)
        if fixed.get("lock") or fixed.get("dog") or fixed.get("solo"):   # already posted today: build on it
            return {"lock": fixed.get("lock") and _combo(fixed["lock"]), "dog": fixed.get("dog") and _combo(fixed["dog"]),
                    "two": None, "three": None, "four": None, "solo": fixed.get("solo") and _combo(fixed["solo"])}
        # the owner: that one pick is only the LOCK OF THE DAY when it's as strong as one - a real-value moneyline in the
        # lock range the engine gives 60%+. A plus-money real-value dog is the Dog of the Day. Anything else (a coin
        # flip) is just that game's pick: a LOCK or VALUE call by its price, never titled Lock/Dog of the Day.
        one = _combo([solo]) if solo else None
        kind = "solo"
        if solo and solo["market"] in ("ml", "spread") and good(solo) and lock_ok(solo) and \
                (solo["market"] != "ml" or solo["odds"] >= LOTD_MAX_ML) and own_agrees(solo) and real_value(solo) \
                and not lock_no_dog(solo) \
                and not (solo["market"] == "ml" and S6_LOCK_SKIP[0] <= solo["odds"] <= S6_LOCK_SKIP[1]):   # (10/25 sweep:
            kind = "lock"                                    #  the 10/23 plan's "no Lock of the Day at -119..-101" held on
            #                                                  the board's Lock pool and the backup, not the one-game day's
            #                                                  title - it stays the game's pick, with units, never a Lock)
        elif solo and solo["market"] == "ml" and good(solo) and DOG_MIN <= solo["odds"] <= DAILY_DOG_MAX and \
                not solo.get("trap") and dog_score(solo) > 0 and beats_price(solo) and dog_own_ok(solo) \
                and not nba_half_dog_capped(solo, "dog") \
                and solo.get("league") not in DOG_LEAGUES_OFF:   # (10/30 sizing: no college hoops Dog) (10/1 audit: a Dog that fails
            kind = "dog"                                     # the money check got 0u, was pulled, and left a Monday /
            #                                                  Thursday game with no pick - it stays the game's pick)
        return {"lock": None, "dog": None, "two": None, "three": None, "four": None, "solo": None, kind: one}
    # every leg is a real value play: the likeliest first (accuracy always comes first); when two are about as likely
    # (within 2%), the one with the most value
    good_ = sorted((c for c in cands if good(c) and c["odds"] >= MAX_FAV),        # accuracy first, then the most value
                   key=lambda c: (-round(c["p"] * 50), -c["edge"]))
    board = {}
    if fixed.get("lock"):
        lock = fixed["lock"][0]
    else:
        # the owner's rule: the Lock of the Day is the ONE pick the engine is most confident in, across the whole board -
        # every sport, moneyline or spread, favorite or dog - as long as a moneyline is no shorter than -135
        # ...and it has to be a LOCK: 52%+, no longer than +125 (the owner, 9/28: a +156 at 40% is no lock of anything)
        locks = [c for c in cands if good(c) and c["market"] in ("ml", "spread") and c["odds"] >= MAX_FAV
                 and (c["market"] != "ml" or c["odds"] >= LOTD_MAX_ML) and lock_ok(c) and not lock_no_dog(c)
                 and not (c["market"] == "ml" and S6_LOCK_SKIP[0] <= c["odds"] <= S6_LOCK_SKIP[1])]   # (10/23 plan: the
    #                                                   Lock of the Day never at -119..-101 - those went 46% in the replay)
        # the owner, 9/30: "any moron could take the biggest favorite closest to -150." The Lock has to be a pick the
        # engine's OWN read (its ratings, not the line) says is worth its price; among those, the one whose win % holds
        # up best (p is already corrected by the engine's real record in that sport). 1,808 days, 2020-25, one Lock a
        # day, each season's engine trained on the 3 before it: 58.1% hit, +0.4% vs the old rule's 56.8%, -2.5%
        # (last 3 seasons 55.6% vs 54.7%). A day nothing agrees: the best lock-grade pick, as before.
        agree = [c for c in locks if own_agrees(c) and real_value(c) and not nhl_pricey(c)]   # (10/1 bug check: it
        #   fell back to a lock its own read disagreed with - the Flyers again)
        # 10/1, the owner (the Astros, then the Red Wings at -142): ranked by the highest WIN % the Lock was always the
        # priciest favorite allowed, right at -150. Now it's the most VALUE - the engine's own read over the price -
        # among the likely winners (lock_ok: 56%+), the win % (with the proven nudges) breaking ties. None = no Lock
        # today, and the board says so - never a fake one.
        lock = max(agree, key=lambda c: (round(rank_p(c), 3), lock_value(c))) if agree else None   # (the owner, 10/1:
        #   "the Lock should be the most confident win" - among the picks worth their price, the likeliest winner)
        if DOG_LOCK:                                         # 🐺🔒 the owner, 10/16: "an underdog could be a lock" - a
            dl = dog_lock(cands)                             # real-value dog the engine reads 45%+ whose value beats the
            if dl is not None and (lock is None or dog_lock_value(dl) > lock_value(lock)):   # favorite Lock's is the Lock
                lock = dl
        if lock is None:
            lock = backup_lock(cands)
        if lock is None and FORCE_LOCK:
            lock = near_lock(cands)                          # (off since 10/2 - FORCE_LOCK)
    board["lock"] = _combo([lock]) if lock else None
    if fixed.get("dog"):
        dog = fixed["dog"][0]
    else:
        taken = {lock["game_id"]} if lock else set()
        taken |= {l["game_id"] for k in ("two", "three") for l in fixed.get(k) or []}
        # the owner, 10/1: "if it's the Dog of the Day we're confident in it - it's a UNIT play, like the Lock. We don't
        # force a dog: a forced one takes our ROI down." Only a REAL-value dog (good(): the price really beats it, a
        # proven reason behind it), the one the dog analysis (dog_score: the studies' spots and fades) likes best - and
        # never one the analysis flags as a trap (score under 0). None = no Dog of the Day, and the board says so.
        dogs = [c for c in cands if c["market"] == "ml" and good(c) and beats_price(c) and DOG_MIN <= c["odds"] <= DAILY_DOG_MAX
                and c["game_id"] not in taken and not c.get("trap") and dog_score(c) > 0 and dog_own_ok(c)
                and not nba_half_dog_capped(c, "dog")        # (11/11: a ½u NBA Dog only at +100..+199)
                and c.get("league") not in DOG_LEAGUES_OFF]   # (10/30 sizing: no college hoops Dog) (10/24 audit:
        #                                                  the own-read rule holds for a proven-angle dog too - it only lived in dog_gate)
        regular = [c for c in dogs if c["odds"] < BIG_DOG]
        dog = max(regular, key=lambda c: (dog_score(c), c["edge"])) if regular else None
        big = [c for c in dogs if c["odds"] >= BIG_DOG and c["p"] >= BIG_DOG_MIN_P
               and c["edge"] >= (dog["edge"] if dog else 0) + BIG_DOG_EXTRA_EDGE]
        if big:
            dog = max(big, key=lambda c: (dog_score(c), c["edge"]))
        if dog is not None:
            dog.pop("dog_fallback", None)                    # (12/21: the gated Dog - never the fallback's size)
        if dog is None:
            dog = best_hockey_dog(cands, taken)
            if dog is not None:
                dog["dog_fallback"] = True                   # 🏒 12/21 WEEKLY REVIEW: the path rides on the leg - a Dog
                #                                              through the fallback is ½u, never 2u (mark_fallback_1221)
    board["dog"] = _combo([dog]) if dog else None

    def ladder(start, n):
        legs = [l for l in start if l["p"] >= PARLAY_FILL_MIN_P]     # every leg earns it (9/30: a posted 3-leg's 52%+
        #                                   leg can't be dropped - the 4-leg builds on the 3-leg as posted)
        for c in good_:
            if len(legs) >= n:
                break
            if c["p"] < PARLAY_LEG_MIN_P:
                continue
            if c["game_id"] not in {l["game_id"] for l in legs} and \
                    (not dog or c["game_id"] != dog["game_id"] or dog["p"] >= DOG_IN_PARLAY_P):
                legs.append(c)
        # the owner, 9/30: "we need a two leg, a three leg and a four leg" - every day. Short of 56%+ legs, the next
        # surest plays fill it (never past -150, never one the engine's own read is fighting, never a trap)
        fill = sorted((c for c in cands if c["market"] in ("ml", "spread") and c["odds"] >= MAX_FAV
                       and c["p"] >= PARLAY_FILL_MIN_P and not c.get("trap") and not c.get("waiting")
                       and not fighting(c) and (not dog or c["game_id"] != dog["game_id"])),
                      key=lambda c: (-(c["p"] - (SERIES_LOST_W if c.get("lost_last") and c["odds"] < 0 else 0)
                                       - (HOT_W if c.get("hot_key") else 0) + (HOT_W if overreact(c) else 0)
                                       + cover_run_w(c) + coach_w(c) + season_w(c)),
                                     -c["edge"]))                 # a playoff favorite that just lost the last game goes
        for c in fill:                                             # to the back (weighed, never banned - the owner)
            if len(legs) >= n:
                break
            if c["game_id"] not in {l["game_id"] for l in legs}:
                legs.append(c)
        return legs if len(legs) >= n else None
    two = fixed.get("two") or ladder([lock] if lock else [], 2)
    board["two"] = _combo(two) if two else None
    three = fixed.get("three") or ladder(two or ([lock] if lock else []), 3)
    board["three"] = _combo(three) if three else None
    if core is None:
        core = [c for k in ("lock", "two", "three", "dog") for c in ((board.get(k) or {}).get("legs") or [])]
    four = fixed.get("four") or ladder(three or [], 4) if three else None
    board["four"] = _combo(four) if four else None             # the 4-leg: the 3-leg + one more (never the Dog)
    board["solo"] = None
    return board


TIERS = ("lean", "value", "lock")
STRONG_LEAN_P = PLAY_MIN_P                    # 53%+ = STRONG LEAN, under that = SLIGHT LEAN (a lean on the board = 🟡)


DOG_DAY_MAX = 350            # the owner: no dog past +350 (10/17, BYU +320 vs Notre Dame: "I'm changing the rule to +350" - was +300 from 10/10, +280 before)
DAILY_DOG_MAX = 350          # (10/17: +350) ...and the every-day Dog (and the dog gate) +100..+350 (the owner, 10/10: "I want the new limit to be +300" - was +220; 10/1: "never no +400")


LAST_RAW = []


def dog_score_base(c):
    """The dog score's first term: the engine's OWN read over the books' no-vig number, in points (capped at OWN_CAP; none
    past it in OWN_TRAP leagues) - the rest of the score is the studies (dog_spots / dog_more / ...)."""
    own = (c.get("edge_own", c["edge"]) + 1) / c["dec"]
    sc = (own - (c.get("p_market") or own)) * 100
    if sc > OWN_CAP:
        sc = 0.0 if c.get("league") in OWN_TRAP else OWN_CAP
    return sc


def dog_score(c):
    """dog_score_parts with the study angles' sum capped at ±STUDY_CAP (the owner, 10/2: "I don't want the engine to
    overweight these" - the angles overlap; their sum is capped)."""
    base, sc = dog_score_parts(c)
    return base + max(-STUDY_CAP, min(STUDY_CAP, sc - base))


def dog_score_parts(c):
    """-> (the engine's own read's part, the whole uncapped score). How much the analysis likes a dog (points of win chance over its price, give or take what 9/30's studies found):
    the engine's own read vs the price, then - playoffs: facing a favorite that just lost the last game of the series
    (baseball 50% / -14%; NBA / NHL desperate favorites -15% / -19%), or we just lost it; hockey: the money ran away
    from the dog (lost every season since 2023, -6%) or came in on it (+6% / +15% 2 of 3); the books overprice a
    better goalie (the dog WITH the better goalie -9% to -12%, the dog facing it +2%)."""
    sc = dog_score_base(c)
    base = sc                                            # the engine's own read - everything below is the studies
    sc += dog_spots(c)
    if c.get("opp_lost_last"):
        sc += 3
    if c.get("lost_last"):                               # lost the last game of the series: baseball, Game 2 is the
        sc += 3 if c.get("league") in ("nba", "nhl") else -3   # pitcher (-); hoops / hockey bounce back as a dog
                                                         # (NBA +28.2%, NHL +28.7%)
    # (an NHL road dog in the other team's home opener was +1.5 - the 10/2 point-system study, walk-forward on 41,497
    #  dogs: -7.3 points vs its price inside own-read buckets, the wrong sign. Off.)
    d = c.get("drift") or 0.0                            # + = the money ran away from this side since the open:
    if c.get("league") in ("nhl", "nfl", "ncaaf", "nba") and d >= 0.02:   # those dogs lost - NFL -40%, college
        sc -= nba_drift_pts(c) if c.get("league") == "nba" else 4   # football -9%, NBA -8%, hockey -6% every season
        #                                                  (baseball: even; 🧾 12/22 audit: the NBA's -4 is -1 from 12/23)
    pdo = c.get("pdo")                                   # hockey puck luck (last 10): the books over-rate a lucky
    if pdo is not None:                                  # team - an unlucky dog -0.9% vs a lucky one -10.3% (sports_form)
        sc += 2 if pdo <= sports_form.PDO_BAD else -3 if pdo >= sports_form.PDO_GOOD else 0
    if c.get("rested_vs_b2b"):                           # rested, and they played last night: NBA dogs +6.5%, NHL
        sc += 3                                          # +1.9% (4 of 5 seasons each) vs -6% for every dog
    if c.get("fired_on"):                                # the firing study: a dog that just fired its coach keeps
        import sports_coach_changes as scc               # losing in football / hoops (-10% to -30%); hockey teams
        lg_ = c.get("league")                            # beat their price after a change
        sc += -3 if lg_ in scc.FADE_AFTER and c.get("odds", 0) >= 100 else 2 if lg_ in scc.BUMP_AFTER else 0
    if c.get("first_timer") and c.get("odds", 0) >= sports_coach_changes_dog(c.get("league")):
        sc -= 4                                          # a first-time head coach's first year, a +200 dog: -40% / -72%
    k = c.get("coach")                                   # the coaching study: an NFL dog with a 10+ year head coach
    if k and c.get("league") in sports_coaches_vet() and (k[0] or 0) >= sports_coaches_vet()[c["league"]]:
        sc += 3
    if c.get("revenge") and c.get("market") == "ml":     # college football: a dog facing the team that blew it out
        sc += 3                                          # last meeting - +15.7% (6 of 7 seasons)
    if hangover(c):                                      # a dog again after its big upset win: the hangover
        sc -= 3
    if overreact(c):                                     # a football dog off a blowout loss: the market overreacts
        sc += 5 if c.get("league") == "nba" else 3       # (10/2 study: NBA +11 pts, 7 of 7 seasons, passes the
        #                                                   false-discovery check - +5)
        #                                           (college +11.6%, NFL +7.9% vs -3.6% for every dog)
    if c.get("hot_key"):                                 # its goalie / stars are much hotter: the books already
        sc -= 3                                          # over-rate that (NHL 5 of 5 seasons, NBA 3 of 4 - sports_form)
    if c.get("league") == "nba" and c.get("home") and c.get("season_games") is not None \
            and NBA_HOME_DOG_GAMES[0] <= c["season_games"] + 1 <= NBA_HOME_DOG_GAMES[1] \
            and NBA_HOME_DOG_BAND[0] <= c.get("odds", 0) <= NBA_HOME_DOG_BAND[1]:
        sc += NBA_HOME_DOG_W_EARLY if c["season_games"] + 1 <= NBA_HOME_DOG_EARLY_TO else NBA_HOME_DOG_W   # (10/21: games
        #                                                  6-10 carry it - +14.6% blind on 51, 3 of 3; the owner: "wire it in")
        #                                                  (10/20 study: an NBA HOME dog +100..+200 in a team's games 6-20
        #                                                  +13.6% train (5 of 5 seasons), +10.1% blind (3 of 3); fades by
        #                                                  game 20 - the early-season market under-rates home dogs)
    sc += nba_dog_weights(c)                             # 🏀 10/21: the 20 NBA underdog studies' score (weights)
    if market_faded(c):                                  # 10/30 daily study 2: the market moved AWAY from this team in its
        sc -= MKT_FADE_W                                 # last 3 games (open -> close, 8+ no-vig points in all) - the NBA
        #                                                  (the NHL off 11/2: no signal on the 2021-23 odds history)
        #                                                  dogs keep losing at the close (sports.market_trend)
    if c.get("league") == "nhl":
        sc += 2 if d <= -0.02 else 0                     # hockey: the money came IN on the dog
        sc += OT_W.get(c.get("ot_last"), 0)              # 10/18: how its last game ended in OT / a shootout
        sc += 2 if c.get("opp_ot_last") == "ot_loss" else 0   # (the favorite off an OT loss: -9% / -16% blind)
        if (c.get("pyth_luck") or 0) <= PYTH_UNLUCKY:   # unlucky record: its goals say it's better than its W-L
            sc += PYTH_W
        if c.get("odds", 0) >= NHL_LONG_DOG:             # (10/17 study: NHL dogs +220..+260 -25.7% on 494, 0 of 9
            sc -= NHL_LONG_DOG_W                         # seasons up; +300..+350 blind 4-52 - the long hockey dog is
            #                                              the money pit; college / NFL long dogs = just the vig)
        if hot_dog(c) and not nhl_hot_dog_off(c):        # (10/29 ten hockey studies: a hockey dog on a 3+ game win streak
            sc -= NHL_HOT_DOG_W                          #  -10.5% train / -13.3% held out, 1 of 4 seasons up - the public
            #                                              pays up for the hot team; sports_form.HOT_DOG_FADE)
        k = c.get("key_edge")
        if k is not None and not c.get("hot_key"):       # (10/2 study: 93% of hot_key dogs got this too - -5 stacked,
            #                                              the data says ~-2 in all: one or the other, never both)
            sc += -2 if k >= 0.4 else 1 if k <= -0.4 else 0
    return base, sc                                      # (dog_score caps the studies' sum - STUDY_CAP)


NHL_LONG_DOG, NHL_LONG_DOG_W = 220, 3   # hockey dogs +220 and longer: -3 on the dog score (a weight, 10/17)
NHL_HOT_DOG_W = 2                       # 🏒 the HOT hockey dog (10/29 - ten hockey studies): a dog on a 3+ game win streak is a
#                                         -2 weight on the dog score (sports.hot_dog): -10.5% on 405 train (2018-23) / -13.3% on
#                                         299 held out (2023-27, 1 of 4 seasons up) vs -6.9% / -3.8% for every hockey dog. Live
#                                         before the weight: the Flames +160 (4 straight wins) lost 10/28. Hockey only.
MKT_TREND_LEAGUES = ("nba", "nhl")      # where the candidate carries mkt_trend (the weight below + the tracker tags read it)
MKT_FADE_LEAGUES = ("nba",)             # 🏒 11/2 NHL ODDS HISTORY STUDIES (results/studies/nhl_odds_1102/s2): the -2 is OFF for
#                                         hockey - on the paid 2021-23 history (the first seasons with an open -> close move
#                                         before 2023; held out) the NHL dogs the market faded 8+ over their last 3 games went
#                                         -5.7% at the morning price vs -10.9% for every dog (better, not worse; at the close
#                                         -6.7% vs -11.4%; as the engine reads it -10.8% vs -11.0% - no signal), and the mirror
#                                         (backed 8+) -37.8%, the opposite of its +11.9% lead. Six NHL seasons split 3 / 3: the
#                                         weight stays NBA only; the NHL side keeps its tracker line (market_fade_spot).
#                                         Was ("nba", "nhl") from 10/30:
# 📉 THE TEAM THE MARKET KEEPS FADING (10/30 daily study 2, results/studies/daily_1030/
MKT_TREND_N = 3                         # s2 / s2b): the books' move on a team in its last 3 priced regular-season games this
MKT_FADE_SUM = 0.08                     # season (each game's close no-vig minus its open, for that team) summed 8+ points
MKT_FADE_W = 2                          # AGAINST it -> -2 on its dog score (a weight inside STUDY_CAP, never a gate). At the
#                                         close: NBA dogs -21.0% / -16.2% / -8.3% (2023 / 2024 / 2025, 0 of 3 up; the dog base
#                                         -13.8 / -2.9 / -1.1 at the open), NHL dogs -21.9% / -10.3% / -9.8% / 2026 -11.7% on 29
#                                         (base -6.7 / -5.6 / +4.5 / -8.0); NBA z -3.4 / NHL -3.0 at the open on ~85 cells;
#                                         dose clean in the NBA (0.02-0.05 -3%, 0.05-0.08 -6%, 0.08+ -17%), the mirror up in
#                                         both (TO 0.08+ NBA +9.9% / NHL +11.9% - a tracker LEAD, no weight). Opens exist
#                                         2023-26 only (3 seasons) - judge the tag at 50 live, under -5% for the FADE side
#                                         holding = keep; the fade side winning = off. NFL / college not wired (train flat).
#                                         11/2 RE-VALIDATED on 2020-22 (the paid odds history, game-day morning -> close moves -
#                                         results/studies/nba_odds_1102/s2): NBA dogs faded 8+ went 123-227 -6.9% at the close vs
#                                         the -3.2% dog base, worse than the base in all 3 seasons (2020 -3 vs -1, 2021 -6 vs -3,
#                                         2022 -12 vs -6); at the morning price -12.8% vs -4.9%; the share-matched cut -5.1% /
#                                         -11.8% - the -2 STAYS (smaller than 2023-25's -13.3%, so no bigger weight). The NBA
#                                         mirror flipped (-10.5%, 0 of 3) - its tracker tag is NHL only now (sports_leads).
STUDY_CAP = 6   # all the study angles on one dog together count at most ±6 points (6 points of win chance): a stack of
#                   overlapping spots (a rested bye-week dog off a blowout on Monday night...) never outweighs the read


_SCHED = {}


def _sched(games):
    """The schedule + each team's home time zone, built once per games dict (sports_early's helpers)."""
    if _SCHED.get("ref") is not games:                   # (10/1: keyed by id() alone, a new dict at a freed
        import sports_early                              # address read the old schedule - hold the dict itself)
        _SCHED.update(ref=games, k=id(games), s=sports_early._schedule(games), tz=sports_early._home_tz(games),
                      tz_std=sports_early.home_tz_std(games))
    return _SCHED["s"], _SCHED["tz"]


def _htz_std(games):
    """Each team's home clock on STANDARD time (🕐 11/19 daily S1 - sports_early.EW_STD_FROM), built with _sched."""
    _sched(games)
    return _SCHED.get("tz_std") or {}


CFB_CONSERVATIVE_4TH = 1.3      # 4th-down tries a game - the bottom quarter of college teams (10/1 round 3)
CFB_FAST_PLAYS = 71.6           # plays a game - the top quarter
_STYLE = {}


def _cfb_style():
    """{team id: (4th-down tries / game, plays / game)} this college season (3+ games), from the box scores."""
    if "v" in _STYLE:
        return _STYLE["v"]
    out, acc = {}, {}
    now = datetime.now(timezone.utc)
    season = now.year if now.month >= 7 else now.year - 1
    try:
        with open(os.path.join(DATA, "teamstats", "ncaaf.jsonl")) as f:
            for x in f:
                try:
                    r = json.loads(x)
                except ValueError:
                    continue
                if (r.get("start") or "") < f"{season}-07-01":
                    continue
                for tid, st in (r.get("teams") or {}).items():
                    try:
                        fourth = float(str(st.get("fourthDownEff", "")).split("-")[1])
                        plays = float(str(st.get("completionAttempts", "")).split("/")[1]) + float(st.get("rushingAttempts"))
                    except (IndexError, ValueError, TypeError):
                        continue
                    a = acc.setdefault(tid, [0, 0.0, 0.0])
                    a[0] += 1
                    a[1] += fourth
                    a[2] += plays
    except OSError:
        pass
    for tid, (n, fo, pl) in acc.items():
        if n >= 3:
            out[tid] = (fo / n, pl / n)
    _STYLE["v"] = out
    return out


PYTH_GAMES, PYTH_UNLUCKY, PYTH_W = (5, 20), -0.10, 2
OT_DAYS = 7                     # the 10/18 study: the team's previous game, within a week
OT_W = {"ot_win": 1, "ot_loss": -2, "so_win": -2}   # its own last game -> dog score (NHL); the opponent's OT loss +2


NBA_HOME_DOG_GAMES, NBA_HOME_DOG_BAND, NBA_HOME_DOG_W = (6, 20), (100, 200), 2
NBA_HOME_DOG_EARLY_TO, NBA_HOME_DOG_W_EARLY = 10, 4   # 10/21 five NBA studies (#3, the owner: "wire it in, use for picks"):
#                          the home dog's edge lives in games 6-10 (+14.5% train / +14.6% blind), 11-20 thinner
NBA_NO_LOCK_GAMES = 5      # 10/21 study #3: NBA favorites in a team's games 1-5 -4.5% train / -12.1% blind, the engine's
#                          Lock-type read -31% on 39 - no NBA Lock in week one (leans still fine)


def nba_week_one(c):
    """An NBA side in its team's games 1-5 (no Lock then - the 10/21 study); a college hoops game before both teams have
    played NCAAB_NO_LOCK_GAMES (11/3, ncaab_early_lock)."""
    if c.get("league") == "ncaab":
        return ncaab_early_lock(c) == "none"
    return c.get("league") == "nba" and c.get("season_games") is not None and c["season_games"] + 1 <= NBA_NO_LOCK_GAMES


NCAAB_NO_LOCK_GAMES = 3     # 11/3 COLLEGE HOOPS (A) - the owner's open 10/16 question ("college hoops Locks small the first
NCAAB_HALF_LOCK_GAMES = 10  # 2 weeks"), answered by the data and wired under his 10/30 rule (Fable's findings go in): -120..-150
#                             favorites in opening week -12.9% on 156 (held out -20.2%, 3 of 3 down), and before 10 games the
#                             read IS the market (early_trust) - no college hoops Lock until both teams have played 3 games,
#                             then ½u through game 10


def ncaab_early_lock(c):
    """'none' (no college hoops Lock yet), 'half' (½u) or None (normal) - by the fewer games either team has played."""
    if c.get("league") != "ncaab":
        return None
    n = [c.get("games_in"), c.get("opp_games_in")]
    if any(x is None for x in n):                            # (no count on file: not a live board candidate - live ones
        return None                                          #  always carry it, 0 on opening night)
    m = min(n)
    return "none" if m < NCAAB_NO_LOCK_GAMES else "half" if m < NCAAB_HALF_LOCK_GAMES else None
EARLY_TRUST_LEAGUES, EARLY_TRUST_GAMES = ("nba", "ncaab"), 10
EARLY_TRUST_ROSTER = 0.5       # with the roster prior in the read (NBA, 10/20) the pull is softer: half the own read
#                                at game 0 (the prior read games 1-5 at 0.638 log loss vs the market's 0.630 - close,
#                                not there), all of it by 10 games


def early_trust(games, g, roster=False):
    """How much of the engine's own read to trust in a hoops season's opening weeks: 0 before either team has played,
    1 once both have EARLY_TRUST_GAMES regular-season games. (10/20, NBA opening night: the ratings are last season's
    results regressed 1/3 - no rosters - so the engine read the 76ers with LeBron at 26% vs the market's 38%, called
    itself 'fighting' the line and passed on every team that got better over the summer. The 10/20 study: Elo never
    beats the close in games 1-20.) roster=True (the NBA roster prior is in the read, sports_nba_roster): the pull
    starts at EARLY_TRUST_ROSTER instead of 0. Other sports: 1."""
    if g.get("league") not in EARLY_TRUST_LEAGUES:
        return 1.0
    n = [season_games(games, g, s_) for s_ in ("home", "away")]
    if any(x is None for x in n):
        return 1.0
    w = min(1.0, min(n) / EARLY_TRUST_GAMES)
    return EARLY_TRUST_ROSTER + (1 - EARLY_TRUST_ROSTER) * w if roster else w


def early_shrink(p, mkt, w):
    """The read pulled toward the market: w = 0 -> the market, 1 -> the read as is (logit space)."""
    if p is None or mkt is None or not 0 < mkt < 1 or not 0 < p < 1:
        return p
    return sm.sigmoid(sm.logit(mkt) + w * (sm.logit(p) - sm.logit(mkt)))


def season_games(games, g, side):
    """How many regular-season games this team has played this season before this one (None on a read error)."""
    try:
        sched, _ = _sched(games)
        season0 = f"{int(g['start'][:4]) if int(g['start'][5:7]) >= 7 else int(g['start'][:4]) - 1}-07-01"
        return sum(1 for st_, x in sched.get((g.get("league"), g[side]), [])
                   if season0 <= st_ < g["start"] and x.get("status") == "final" and str(x.get("stype")) == "2")
    except (TypeError, ValueError, KeyError):
        return None


def ncaab_neutral_back(games, g, side):
    """11/5 daily study 10: days since this team's LAST regular-season game when that game was at a NEUTRAL site (a
    multi-team event) within NCAAB_NEUTRAL_BACK_DAYS - tonight is its first game back - else None (also on a read
    error). Only the schedule (known before tip)."""
    try:
        sched, _ = _sched(games)
        prev = None
        for st_, x in sched.get((g.get("league"), g[side]), []):
            if st_ >= g["start"]:
                break
            if x.get("status") == "final" and str(x.get("stype")) == "2":
                prev = x
        if not prev or str(prev.get("neutral")) != "1":
            return None
        d = (datetime.fromisoformat(g["start"].replace("Z", "+00:00"))
             - datetime.fromisoformat(prev["start"].replace("Z", "+00:00"))).total_seconds() / 86400
        return round(d, 2) if 0 < d <= NCAAB_NEUTRAL_BACK_DAYS else None
    except (TypeError, ValueError, KeyError):
        return None


def ot_last(games, g, side):
    """10/18 study (NHL 2018-26, line scores - 4 periods = overtime, 5 = a shootout): how this team's LAST game ended,
    'ot_win' / 'ot_loss' / 'so_win' / 'so_loss', or None (regulation, none within OT_DAYS, no line score). Next game:
    the OT loser -10.2% train / -12.6% blind (7 of 8 seasons red), the OT winner +6.2% blind, a shootout winner as a
    dog -18.9% / -13.6%."""
    try:
        sched, _ = _sched(games)
        prev = None
        for st_, x in sched.get((g.get("league"), g[side]), []):
            if st_ >= g["start"]:
                break
            if x.get("status") == "final":
                prev = x
        if not prev or (datetime.strptime(g["start"][:10], "%Y-%m-%d")
                        - datetime.strptime(prev["start"][:10], "%Y-%m-%d")).days > OT_DAYS:
            return None
        n = len([p for p in str(prev.get("ls_home") or "").split(",") if p.strip() != ""])
        if n < 4:
            return None
        me, op = ("home", "away") if prev["home"] == g[side] else ("away", "home")
        won = float(prev[f"{me}_score"]) > float(prev[f"{op}_score"])
    except (TypeError, ValueError, KeyError):
        return None
    return ("so_" if n >= 5 else "ot_") + ("win" if won else "loss")


def pyth_luck(games, g, side):
    """10/17 study (NHL, 2018-26): a team 5-20 games into the regular season whose win % sits 10+ points UNDER what its
    goals say (goals for² / (for² + against²)) - as a dog it beat its price +20% train, +34.5% blind (4 of 4 seasons).
    This season's regular-season games before this one only. None when outside 5-20 games."""
    try:
        sched, _ = _sched(games)
        season0 = f"{int(g['start'][:4]) if int(g['start'][5:7]) >= 8 else int(g['start'][:4]) - 1}-08-01"
        w = gf = ga = n = 0
        for st_, x in sched.get((g.get("league"), g[side]), []):
            if st_ >= g["start"]:
                break
            if st_ < season0 or x.get("status") != "final" or str(x.get("stype")) != "2":
                continue
            me, op = ("home", "away") if x["home"] == g[side] else ("away", "home")
            a, b = float(x[f"{me}_score"]), float(x[f"{op}_score"])
            n, gf, ga, w = n + 1, gf + a, ga + b, w + (a > b)
    except (TypeError, ValueError, KeyError):
        return None
    if not PYTH_GAMES[0] <= n <= PYTH_GAMES[1] or gf + ga <= 0:
        return None
    return round(w / n - gf ** 2 / (gf ** 2 + ga ** 2), 3)


def _dog_more(games, g, side, other, lg):
    """The 10/1 dog findings the owner OK'd to WEIGH (never to pick off alone - "the engine weighs every factor"),
    each held at game-day prices and at the early number: football fades (ice cold, an NFL coach's first season, a
    college losing streak), an NFL East Coast team out West, a college team off a 17+ win, college
    coaching style (conservative 4th downs, fast pace), and the MLB playoff dog that just got blown out by this team."""
    if lg not in ("nfl", "ncaaf", "mlb", "nba"):
        return {}
    import sports_early as se
    try:
        sched, htz = _sched(games)
        start = se._t(g["start"])
        out = {}
        prev = se._prev(sched, lg, g[side], g["start"])
        margin = last_pts = None
        if prev and prev.get("status") == "final" and (start - se._t(prev["start"])).days <= 21:
            m = float(prev["home_score"]) - float(prev["away_score"])
            margin = m if prev["home"] == g[side] else -m
            try:
                last_pts = float(prev["home_score"] if prev["home"] == g[side] else prev["away_score"])
            except (TypeError, ValueError, KeyError):
                last_pts = None
        if lg in ("nfl", "ncaaf"):
            out["fades"] = se._fades(sched, g, side, lg, start.astimezone(ZoneInfo("America/New_York")))
            op_prev = se._prev(sched, lg, g[other], g["start"])  # (10/1 wiring audit: the early studies' game-day spots)
            if prev and op_prev and se.REST_BYE <= (start - se._t(prev["start"])).days <= 30 \
                    and (start - se._t(op_prev["start"])).days <= se.REST_NORMAL:
                out["bye"] = True                               # off a bye vs a team that played
            if lg == "nfl" and prev and op_prev and se.REST_BYE <= (start - se._t(op_prev["start"])).days <= 30 \
                    and (start - se._t(prev["start"])).days <= se.REST_NORMAL:
                out["vs_bye"] = True                            # 11/15: a normal week, FACING a team off its bye
            if lg == "nfl" and start.astimezone(ZoneInfo("America/New_York")).weekday() == 0:
                out["mnf"] = True                               # Monday night
            mine = [x for st_, x in sched.get((lg, g[side]), []) if st_ < g["start"] and x.get("status") == "final"]
            season0 = f"{int(g['start'][:4]) if int(g['start'][5:7]) >= 7 else int(g['start'][:4]) - 1}-07-01"
            res = []
            for x in mine:
                if x["start"] >= season0:
                    try:
                        m_ = float(x["home_score"]) - float(x["away_score"])
                    except (TypeError, ValueError):
                        continue
                    res.append((m_ if x["home"] == g[side] else -m_) > 0)
            if len(res) >= 4:
                out["win_pct"] = round(sum(res) / len(res), 3)    # this season's record (the .700+ dog)
            streak = 0
            for w in reversed(res):
                if not w:
                    break
                streak += 1
            out["win_streak"] = streak
            out["record"] = (sum(res), len(res) - sum(res))      # this season's W-L (the 0-2 NFL dog, 10/17)
            out["neutral"] = str(g.get("neutral")) == "1"
            if lg == "nfl":
                import sports_go4
                out["go4_gap"] = sports_go4.gap(g.get(side + "_name"), g.get(other + "_name"))   # 4th-down nerve
            if lg == "nfl" and "coach's first season" in out["fades"]:
                season = int(g["start"][:4]) if int(g["start"][5:7]) >= 7 else int(g["start"][:4]) - 1
                if se._first_season_coach(lg, g.get(other + "_name"), season):   # (10/1, the owner: Monken AND
                    out["fades"] = [f for f in out["fades"] if f != "coach's first season"]   # McCarthy are both new -
                    #                                     the same spot on both sides cancels, never just the dog's)
            out["last_margin"] = margin
            out["last_pts"] = last_pts if margin is not None else None
            if lg == "nfl" and side == "away" and str(g.get("neutral")) != "1":
                out["east_west"] = se.east_to_west({**g, "league": lg}, g[side], htz, _htz_std(games))   # (🕐 11/19 daily S1: the real
                #                                                 clock from sports_early.EW_STD_FROM - an Eastern team
                #                                                 3 hours west, never a Central team / Denver)
            if lg == "ncaaf":
                stl = _cfb_style().get(str(g[side]))
                if stl:
                    out["conservative"] = stl[0] <= CFB_CONSERVATIVE_4TH
                    out["fast"] = stl[1] >= CFB_FAST_PLAYS
        elif lg == "nba":                               # the 10/2 momentum study (checked twice, from scratch): a team
            op_prev = se._prev(sched, lg, g[other], g["start"])   # off a COMEBACK win is overpriced next game
            fresh = lambda x: x and x.get("status") == "final" and (start - se._t(x["start"])).days <= 7   # noqa: E731
            out["comeback"] = bool(fresh(prev) and comeback_win(prev, g[side]))
            out["opp_comeback"] = bool(fresh(op_prev) and comeback_win(op_prev, g[other]))
            out.update(_nba_dog_facts(sched, g, side, other, lg, start, margin, op_prev, games))
        else:
            if str(g.get("stype")) == "3" and prev and margin is not None and margin <= -5 and \
                    g[other] in (prev.get("home"), prev.get("away")):
                out["series_blowout"] = True            # MLB playoffs: lost to THIS team by 5+ last game
            if prev and prev.get("status") == "final" and margin is not None and margin < 0 and \
                    (start - se._t(prev["start"])).days <= 3:
                out["late_rally"] = late_rally(prev, g[side])   # lost, but won the last 3 innings by 4+
        return out
    except Exception:                                   # noqa: BLE001 - extra facts never block the board
        return {}


NBA_DOG_W = 2                   # 10/21 - 20 NBA underdog studies (the owner: "wire it in as weights"): each angle 2 points
NBA_DOG_TOTAL_LO = -8           # a total 8+ under the league's recent median: dogs -7.2% train / -10.5% blind (NBA scoring
#                                 drifts up season to season - 221 in 2018, 230 in 2025 - so it's RELATIVE; the high-total
#                                 side didn't hold relative, +4.6% / -1.4% - not weighed)
NBA_DOG_HOME_FADE = (31, 60)    # a home dog in its team's games 31-60: -11.8% / -11.1% (0 of 5, 0 of 3 seasons)
NBA_DOG_SPREAD_FIT = (9.947e-05, -3.403e-02, 5.2264e-01)   # the ML a dog's spread implies (quadratic, 2018-22 dogs)
NBA_DOG_SPREAD_GAP = -0.015     # the ML 1.5+ points LONGER than its spread says (vs the league's recent gap - it drifts):
#                                 +14.3% train / +25.9% blind (2 of 3); the short side was flat in train - not weighed
NBA_NORM_GAMES = 300            # the league's recent games the medians come from
NBA_UPSET_DOG_MIN = 180         # 10/24 dog-eye study: a dog off an UPSET win (won last game as a dog), still +180 or
#                                 longer - train +7.2% on 538 (4 of 7 seasons), holdout +1.1% on 73: one cell of 49
#                                 (~2.5 chance hits), a LEAD for the tracker (sports_leads), NEVER a weight. Every other
#                                 'line looks way off' eye (roster talent, stars, beat a good team, last season's record,
#                                 the Elo gap, rest, a combined fair line) is priced at the close - and at the open
NBA_SLATE_BIG = 12              # 10/28 NBA dog studies (a WEIGHT, +2 on the dog score): a dog on a 12+ game night - the books
#                                 and the sharps spread thin. Train 2018-24 +1.0% on 584 (5 of 6 seasons up, vs the band's
#                                 -4.4%), holdout 2024-25 +16.8% on 146 / 2025-26 +17.9% on 106; the +150..+250 band carries
#                                 it (+12.7% / +14.4% / +18.3%). Slates of 9-11 games: -5.1% / -11.1% / -14.4%.
NBA_SOFT_NEXT = (0.40, 10, 2)   # 10/28 (a WEIGHT, -2 on the dog score - a FADE): the FAVORITE's next game, within 2 days, is
#                                 a soft one (vs a team under .400 after 10+ games) - no look-ahead to distract it, the dog
#                                 loses more than its price: train -11.1% on 935 (0 of 6 seasons up, z -1.9), holdout 2024-25
#                                 -24.9% on 174 (z -2.1) / 2025-26 -18.4% on 174; by Elo (next opponent under 1450) red in
#                                 8 of 8 seasons. The marquee look-ahead (next game vs a .600+ team) is PRICED (-1.0% / -3.7%
#                                 / -13.9%). Caveat: the dog's OWN soft next game runs red too (-8.7% / -12.7% / -20.4%).
NBA_PACE_GAP = 4.0              # 🏀 11/3 FABLE NBA DEEP DIVE (results/studies/fable_nba_1103/s3 / s7 / s7b): the team that
#                                 plays 4+ possessions a game FASTER than its opponent (both over their last 10 games -
#                                 sports_nba_roster.pace_last) loses to its number: every side -10.5% at the close on
#                                 2,369 (train 2018-22 -7.5%, 0 of 5 seasons up; held out 2023 -19.4 / 2024 +0.1 / 2025
#                                 -26.5%), ATS -8.4% (0 of 5; held 3 of 3 down), the open -14.6%, the paid morning -9.2%
#                                 (0 of 3); the last-20 and season-to-date windows agree. As a FAVORITE -150..-101 it is
#                                 -12.7% (4 of 5 train seasons down, held 3 of 3: -2.6 / -4.7 / -19.5; last 20 -15.9%,
#                                 season to date -18.7%) -> a -2 WEIGHT on the favorite's read (NBA_FAV_W "faster"). The
#                                 fast DOG is -9.0% but flat in train (2 of 5 up, -3.3%): a tracker LEAD, never a weight.
#                                 The slower side sits at the vig (+3.3% / -0.4%): the fade is one-way.
NBA_HEAVY_MIN = 38.0            # 10/28 LEAD (tracker only, never a weight): the favorite's top 3 men by minutes averaged 38+
#                                 last game and it was NOT overtime (the built OT weight carried half the raw +6.9%): train
#                                 +3.2% on 517 (3 of 6), holdout +16.3% on 87 / +7.9% on 53 - up in every slice, z under 1.6,
#                                 no dose-response (39+ / 40+ red in 2025-26). Judge it on the live tracker.
_NORMS = {}


def _nba_norms(games, start):
    """The league's median total and median ML-vs-spread gap over its NBA_NORM_GAMES most recent games before `start`
    (cached a day at a time). (None, None) when there's nothing to go on."""
    key = (id(games), start[:10])
    if key not in _NORMS:
        if len(_NORMS) > 50:
            _NORMS.clear()
        rec = sorted((x for x in games.values() if x.get("league") == "nba" and x.get("start", "") < start[:10]
                      and str(x.get("stype") or "2") == "2"), key=lambda x: x["start"])[-NBA_NORM_GAMES:]
        tots, gaps = [], []
        a, b, c0 = NBA_DOG_SPREAD_FIT
        for x in rec:
            try:
                tots.append(float(x.get("total")))
            except (TypeError, ValueError):
                pass
            try:
                sp, mh, ma = float(x["spread_home"]), int(x["ml_home"]), int(x["ml_away"])
                mp = sd.no_vig(mh, ma)
                if mh > 0:                                       # the dog's side: home
                    gaps.append(mp - (a * sp * sp + b * sp + c0))
                elif ma > 0:
                    gaps.append((1 - mp) - (a * sp * sp - b * sp + c0))
            except (TypeError, ValueError, KeyError):
                pass
        med = lambda v: sorted(v)[len(v) // 2] if len(v) >= 30 else None   # noqa: E731
        _NORMS[key] = (med(tots), med(gaps))
    return _NORMS[key]


def _nba_dog_facts(sched, g, side, other, lg, start, margin, op_prev, games=None):
    """The 10/21 underdog study's facts for one NBA side: its last margin, the opponent's, this season's last meeting,
    the opponent's road-trip game, a home game right after our own long trip, the total, the ML vs the spread."""
    import sports_early as se
    out = {"last_margin": margin}
    if op_prev and op_prev.get("status") == "final" and (start - se._t(op_prev["start"])).days <= 21:
        try:
            m = float(op_prev["home_score"]) - float(op_prev["away_score"])
            out["opp_last_margin"] = m if op_prev["home"] == g[other] else -m
        except (TypeError, ValueError, KeyError):
            pass
    y = int(g["start"][:4]) if int(g["start"][5:7]) >= 9 else int(g["start"][:4]) - 1
    s0 = f"{y}-09-01"

    def season(team):
        return [x for st_, x in sched.get((lg, team), []) if s0 <= st_ < g["start"] and x.get("status") == "final"
                and str(x.get("stype") or "2") == "2"]

    def away_run(team, lst):
        n = 0
        for x in reversed(lst):
            if x.get("away") != team:
                break
            n += 1
        return n
    mine, theirs = season(g[side]), season(g[other])
    res_ = []                                                  # this season's W-L and losing streak (the 10/25 night
    for x in mine:                                             # sweep's cold-dog weight - sports.cold_dog)
        try:
            m_ = float(x["home_score"]) - float(x["away_score"])
        except (TypeError, ValueError, KeyError):
            continue
        res_.append((m_ if x["home"] == g[side] else -m_) > 0)
    out["record"] = (sum(res_), len(res_) - sum(res_))
    out["lose_streak"] = next((i for i, w in enumerate(reversed(res_)) if w), len(res_))
    for x in reversed(mine):
        if g[other] in (x.get("home"), x.get("away")):
            try:
                m = float(x["home_score"]) - float(x["away_score"])
                out["meet_margin"] = m if x["home"] == g[side] else -m
            except (TypeError, ValueError, KeyError):
                pass
            break
    # (10/21 second batch) how each side's last game went, its streak, rest, last season
    def last_facts(x, team, pre):
        if not x or x.get("status") != "final" or (start - se._t(x["start"])).days > 7:
            return
        h, a = _ls(x, team)
        try:
            pts = float(x["home_score"] if x["home"] == team else x["away_score"])
        except (TypeError, ValueError, KeyError):
            return
        out[pre + "last_pts"] = pts
        if h:
            out[pre + "last_ot"] = len(h) > 4
            out[pre + "blew_lead"] = sum(h[:2]) - sum(a[:2]) >= 10 and sum(h) < sum(a)
        out[pre + "rest"] = (start - se._t(x["start"])).days
        try:                                             # (10/24 dog-eye study, a LEAD for the tracker only - never a
            ml_ = int(x["ml_home"] if x["home"] == team else x["ml_away"])   # weight): it won its last game as a dog
            opp_pts = float(x["away_score"] if x["home"] == team else x["home_score"])
            out[pre + "last_upset"] = ml_ > 0 and pts > opp_pts
        except (TypeError, ValueError, KeyError):
            pass
    last_facts(mine[-1] if mine else None, g[side], "")
    last_facts(theirs[-1] if theirs else None, g[other], "opp_")
    k = 0
    for x in reversed(mine):
        try:
            m = float(x["home_score"]) - float(x["away_score"])
        except (TypeError, ValueError, KeyError):
            break
        if (m if x["home"] == g[side] else -m) <= 0:
            break
        k += 1
    out["win_streak"] = k
    ls0 = f"{y - 1}-09-01"
    prior = [x for st_, x in sched.get((lg, g[side]), []) if ls0 <= st_ < s0 and x.get("status") == "final"
             and str(x.get("stype") or "2") == "2"]
    if len(prior) >= 40:
        w_ = 0
        for x in prior:
            try:
                m = float(x["home_score"]) - float(x["away_score"])
            except (TypeError, ValueError, KeyError):
                continue
            w_ += (m if x["home"] == g[side] else -m) > 0
        out["last_year_wp"] = round(w_ / len(prior), 3)
    out["games_in"] = len(mine)
    # (10/28 NBA dog studies) the night's slate size and the favorite's NEXT game: a soft one within 2 days (vs a team
    # under .400 after 10+ games) - the schedule is known in advance, nothing from after tip-off
    if games is not None:
        day = start.astimezone(PT).strftime("%Y-%m-%d")
        out["slate"] = sum(1 for x in games.values() if x.get("league") == lg and str(x.get("stype") or "2") == "2"
                           and x.get("start") and se._t(x["start"]).astimezone(PT).strftime("%Y-%m-%d") == day
                           and x.get("status") not in ("postponed", "canceled", "cancelled"))
    wp_lo, g_min, days_max = NBA_SOFT_NEXT
    nxt = next((x for st_, x in sched.get((lg, g[other]), []) if st_ > g["start"]
                and str(x.get("stype") or "2") == "2"), None)
    if nxt is not None and 0 <= (se._t(nxt["start"]) - start).days <= days_max:
        no = nxt["away"] if nxt["home"] == g[other] else nxt["home"]
        res_n = []
        for x in season(no):
            try:
                m_ = float(x["home_score"]) - float(x["away_score"])
            except (TypeError, ValueError, KeyError):
                continue
            res_n.append((m_ if x["home"] == no else -m_) > 0)
        out["opp_next_days"] = (se._t(nxt["start"]) - start).days
        out["opp_next_wp"] = round(sum(res_n) / len(res_n), 3) if res_n else None
        out["opp_next_soft"] = len(res_n) >= g_min and sum(res_n) / len(res_n) < wp_lo
    try:                                                     # the 10/28 heavy-minutes LEAD (tracker only)
        out["opp_heavy_last"] = sports_nba_roster.heavy_last(g[other], g["start"], NBA_HEAVY_MIN)
    except Exception:                                        # noqa: BLE001 - a tracker fact never blocks the board
        pass
    try:                                                     # (11/3 FABLE NBA deep dive) both teams' pace over their
        out["pace"] = sports_nba_roster.pace_last(g[side], g["start"])            # last 10 games this season - the
        out["opp_pace"] = sports_nba_roster.pace_last(g[other], g["start"])       # fast favorite's -2 (NBA_PACE_GAP)
    except Exception:                                        # noqa: BLE001 - no box scores = no pace fact, never a block
        pass
    if side == "home":
        out["opp_trip_game"] = away_run(g[other], theirs) + 1      # tonight is their Nth straight road game
        out["home_after_trip"] = away_run(g[side], mine)           # we just got home from N road games
    med_tot, med_gap = _nba_norms(games, g["start"]) if games is not None else (None, None)
    try:
        out["total"] = float(g.get("total"))
        if med_tot is not None:
            out["total_vs_league"] = round(out["total"] - med_tot, 1)
    except (TypeError, ValueError):
        pass
    try:
        sp = float(g["spread_home"]) * (1 if side == "home" else -1)
        mh, ma = int(g["ml_home"]), int(g["ml_away"])
        mp = sd.no_vig(mh, ma) if side == "home" else 1 - sd.no_vig(mh, ma)
        a, b, c0 = NBA_DOG_SPREAD_FIT
        gap = mp - (a * sp * sp + b * sp + c0)
        if med_gap is not None:
            out["spread_gap"] = round(gap - med_gap, 4)
    except (TypeError, ValueError, KeyError):
        pass
    return out


def nba_dog_weights(c):
    """The 10/21 NBA underdog score (weights, never a trigger - the whole dog read decides): +2 a dog that lost this
    season's last meeting by 15+, +2 a moneyline longer than its spread says (vs the league's recent gap); -2 each: a
    home dog in games 31-60, a dog off a 15+ win, a total 8+ under the league's recent median, the favorite on its 4th+
    straight road game, our first home game after a 4+ trip, the favorite off a 20+ win. Blind 2023-26: score 2+ dogs 38.9% vs 35.2% (+5.6%), -2 or less 31.7% vs
    36.7% (-21.0%, 0 of 3 seasons; train -21.5%)."""
    if c.get("league") != "nba" or c.get("market") != "ml" or c.get("odds", 0) < 100:
        return 0
    mo = c.get("dog_more") or {}
    w, sc = NBA_DOG_W, 0
    if mo.get("total_vs_league") is not None and mo["total_vs_league"] <= NBA_DOG_TOTAL_LO:
        sc -= w
    if (mo.get("meet_margin") if mo.get("meet_margin") is not None else 0) <= -15:
        sc += w
    n = c.get("season_games")
    if c.get("home") and n is not None and NBA_DOG_HOME_FADE[0] <= n + 1 <= NBA_DOG_HOME_FADE[1]:
        sc -= w
    if (mo.get("last_margin") or 0) >= 15 and not nba_off15_off(c):   # (🧾 12/22 audit: off from the 12/23 games -
        sc -= w                                                        #  the dog off a 15+ win beat its price)
    if (mo.get("opp_trip_game") or 0) >= 4:
        sc -= w
    if c.get("home") and (mo.get("home_after_trip") or 0) >= 4:
        sc -= w
    if (mo.get("opp_last_margin") or 0) >= 20:
        sc -= w
    if mo.get("spread_gap") is not None and mo["spread_gap"] <= NBA_DOG_SPREAD_GAP:
        sc += w
    # the second batch (10/21): the favorite played OT last game +22.6% / +18.4% blind; fades, red train AND blind -
    # the dog blew a 10+ halftime lead last game, played OT last game, scored 130+ last game, won 3+ straight; the
    # favorite scored 95 or less last game; the Elo says near even but the price is +200+; the favorite 2+ more days
    # rested; the opening weeks (team games 1-15) a dog that was .550+ last season
    if mo.get("opp_last_ot"):
        sc += w
    if mo.get("blew_lead"):
        sc -= w
    if mo.get("last_ot"):
        sc -= w
    if (mo.get("last_pts") or 0) >= 130:
        sc -= w
    if mo.get("opp_last_pts") is not None and mo["opp_last_pts"] <= 95:
        sc -= w
    if (mo.get("win_streak") or 0) >= 3:
        sc -= w
    if c.get("elo_edge") is not None and c["elo_edge"] >= -30 and c.get("odds", 0) >= 200:
        sc -= w
    if mo.get("rest") is not None and mo.get("opp_rest") is not None and mo["opp_rest"] - mo["rest"] >= 2:
        sc -= w
    if (mo.get("games_in") if mo.get("games_in") is not None else 99) < 15 and (mo.get("last_year_wp") or 0) >= 0.55:
        sc -= w
    # the 10/28 NBA dog studies (weights, inside the same cap): a dog on a 12+ game slate +2 (holdout +16.8% / +17.9%);
    # the favorite's next game is a soft one within 2 days -2 (train 0 of 6 up, holdout -24.9% / -18.4%)
    if (mo.get("slate") or 0) >= NBA_SLATE_BIG:
        sc += w
    if mo.get("opp_next_soft"):
        sc -= w
    return sc


def _ls(x, team):
    """(our line score, theirs) for a final as lists of numbers, or (None, None) when it's missing / broken."""
    try:
        h = [float(v) for v in str(x.get("ls_home") or "").split(",") if v.strip() != ""]
        a = [float(v) for v in str(x.get("ls_away") or "").split(",") if v.strip() != ""]
        if h and len(h) == len(a) - 1 and sum(h) > sum(a):   # (10/2 audit: the home team won without batting in
            h = h + [0.0]                                    #  the bottom of the last inning - ESPN lists one fewer)
        if not h or len(h) != len(a) or sum(h) != float(x["home_score"]) or sum(a) != float(x["away_score"]):
            return None, None
    except (TypeError, ValueError, KeyError):
        return None, None
    return (h, a) if x.get("home") == team else (a, h)


def comeback_win(x, team):
    """NBA: trailed going into the 4th, won by 3 or less (overtime counts) - the 10/2 momentum study: fading that team
    next game covered 58.3% (+11.2% ATS, +8.5% ML on 574, up 6 of 8 seasons, 2023-25 all up; it fades smoothly as the
    win gets less close and grows with the deficit - a LEAD: one sport, the NBA season not started)."""
    me, them = _ls(x, team)
    if not me or len(me) < 4:
        return False
    return sum(me[:3]) < sum(them[:3]) and 0 < sum(me) - sum(them) <= 3


def late_rally(x, team):
    """MLB: lost, but won the last 3 innings by 4+ - the 10/2 momentum study: next game as a +100..+220 dog +12.0% vs
    -4.7% for the same prices (411, z 2.6), 3+ / 4+ / 5+ runs all +14..16% (it held in baseball only - a LEAD)."""
    me, them = _ls(x, team)
    if not me or len(me) < 3 or sum(me) >= sum(them):
        return False
    return sum(me[-3:]) - sum(them[-3:]) >= 4


def _dog_ctx(lg, me, them):
    """The 10/1 dog studies' facts for one side: our / their last result, run share gap (MLB), shot share gap (NHL)."""
    a, b = DOG_ST.get((lg, me)) or {}, DOG_ST.get((lg, them)) or {}
    out = {"won": a.get("won"), "opp_won": b.get("won")}
    for k in ("rs", "ss", "luck"):
        if a.get(k) is not None and b.get(k) is not None:
            out[k + "_gap"] = round(a[k] - b[k], 4)
    out["cw5"], out["hits_top"] = a.get("cw5") or 0, bool(a.get("hits_top"))
    return out


def sharp_dog(c):
    """The pros-not-joes dog: the line moved to it 2+ no-vig points since the open while it has under half the tickets,
    and its share of the money is 10+ points over its share of the tickets (the real splits)."""
    if c.get("market") != "ml" or (c.get("drift") or 0.0) > -0.02 or not c.get("game_id"):
        return False
    try:
        import sports_breakdown
        sp_ = sports_breakdown.public_split(c)
    except Exception:                                        # noqa: BLE001
        return False
    if not sp_ or sp_[0] is None or sp_[1] is None:
        return False
    return sp_[0] < 50 and sp_[1] - sp_[0] >= 10


def outshot(lg, team, start):
    """The 10/8 study: this hockey team allowed 40+ shots in its last game and plays again within 2 days."""
    if lg != "nhl" or str(team) not in OUTSHOT:
        return False
    import sports_form
    try:
        gap = (datetime.strptime(start[:10], "%Y-%m-%d") - datetime.strptime(OUTSHOT[str(team)][:10], "%Y-%m-%d")).days
    except (TypeError, ValueError):
        return False
    if not 0 < gap <= sports_form.OUTSHOT_DAYS:
        return False
    ids = {team, str(team)} | ({int(team)} if str(team).isdigit() else set())   # (the schedule's key: the raw id)
    for key in ((lg, t_) for t_ in ids):                     # (10/9 sweep: the 40+ game has to be the team's LAST game
        prev = [s for s in LAST_STARTS.get(key, []) if s < start]   # on the schedule - the box scores come from their own
        if prev and prev[-1][:16] > OUTSHOT[str(team)][:16]:       # job and can lag a night; a game played since (no
            return False                                     # box score yet) means the state is stale: no weight)
    return True


def dog_spots(c):
    """Points the 10/1 dog studies add to the Dog's score (every one vs all dogs at the same price, steady season to
    season and again on 2024-26). See sports_form.dog_states."""
    lg, odds, x = c.get("league"), c.get("odds", 0), c.get("dog_ctx") or {}
    sc = 0.0
    if lg == "nhl" and c.get("tired_vs_rested"):
        sc -= 3                    # NHL: the dog played last night, the favorite didn't - -17.4% vs -4.8%, worse 7 of 8
    if lg == "nhl" and c.get("outshot_me"):
        sc -= 2                    # 10/8: allowed 40+ shots last game, plays again within 2 days - -13.7% on 909, -30.2% on
    if lg == "nhl" and c.get("outshot_opp"):   # 167 blind (0 of 3 seasons up); a weight, never a trigger
        sc += 1                    # ...and the side facing that team: +3.3% on 905, +19.9% on 165 blind
    won, opp_won = x.get("won"), x.get("opp_won")
    if lg in ("nfl", "ncaaf", "ncaab"):
        if opp_won is False:
            sc += 2                # the favorite lost its last: -1.0% vs -5.5% (7 of 9)
            sc += ncaab_low_night_pts(c)   # 📉 11/30: ...not when that loss was its season-low night 10+ games in (-2)
        elif won is False and opp_won is True and not overreact(c):
            sc -= 3                # we lost ours, they won theirs: -11.3% vs -6.2% (worse 7 of 8)
    elif lg == "nhl" and won is False and opp_won is False:
        sc += 3.5                  # (10/2 study: +4.3 pts, 6 of 7 seasons, passes the false-discovery check)
        #                     both lost their last: +1.6% vs -4.7% (7 of 8)
    elif lg == "nba" and won is True and opp_won is False:
        sc -= 2                    # we won, they lost: -10.0% vs -4.4% (worse 7 of 8)
    if (lg == "mlb" and 200 <= odds <= 249) or (lg == "nhl" and odds >= 200):
        sc -= 4 if lg == "mlb" else 2   # (10/2 study: MLB -5.3 pts, passes the false-discovery check - -4)
        #                     the price: MLB +200..+249 -14.9% (1 of 9 seasons up), NHL +200 and up -11..-14%
    if lg == "mlb" and (x.get("rs_gap") or 0) >= 0.02:
        sc += 1.5                  # out-scoring the favorite lately (small - 5 of 9 seasons at +130..+199)
    if lg == "nba" and (x.get("cw5") or 0) >= 2:
        sc -= 3                    # won 2+ close games lately: -20.0% vs -3.4% (worse 7 of 8) - over-rated
    elif lg == "ncaab" and (x.get("cw5") or 0) >= 2:
        sc -= 1                    # (college hoops: the same, weaker - worse 5 of 8)
    if lg == "ncaab" and c.get("rubber_dog"):
        sc -= NCAAB_RUBBER_W       # 11/3: the rubber-match dog (3rd meeting after a 1-1 split) -22.1% on 457, 8 of 8 down
    if lg == "ncaab" and (c.get("ncaab_skid") or 0) >= NCAAB_SKID:
        sc -= COLD_DOG_PTS         # 11/3: the college hoops dog on a 5+ game losing streak -20.0% on 1,127 (Jan-Mar 8 of 8 down)
    if lg == "ncaab":
        sc += ncaab_resume_pts(c)  # 🏆 12/3: the road / neutral dog with the resume, January-March (-1): -15.6% on 2,748 vs -5.0%
    if lg == "ncaab" and c.get("top_out"):
        sc -= NCAAB_TOP_OUT_PTS    # 11/3 DEEP: the college hoops dog whose top scorer missed its last game -20.5% on 617 vs
        #                            -5.7% (train / held out 0 of 4 seasons at the base; the open -20.7% vs -7.9%)
    if lg == "ncaab" and c.get("long_out"):
        sc -= NCAAB_LONG_OUT_PTS   # 11/3 KNOWLEDGE (A): a regular (not the top scorer) out 4+ games running - the dog
        #                            -15.0% on 847 vs -8.2% (0 of 2 train / 0 of 3 held out up, the open -21.8%)
    if lg == "ncaab" and c.get("top_out") and (c.get("top_out_run") or 0) >= NCAAB_TOP_OUT_LONG:
        sc -= NCAAB_TOP_OUT_LONG_PTS   # 11/4 EXPERT: the top scorer out 5+ games running - that dog -24.7% on 250 (0 of
        #                            5 seasons up, the open -31.6%) vs -12.9% for a 1-4 game miss: one more point
    if lg == "ncaab" and c.get("star_back"):
        sc -= NCAAB_STAR_BACK_PTS  # 11/4 EXPERT: the top scorer's 2ND GAME BACK after missing 2+ - that dog -51.1% on 87
        #                            (0 of 5 seasons up, the open -40.6%), the side ATS -25.0% on 240 (0 of 5), the side
        #                            across +15.9% ATS (5 of 5): the books price him all the way back after one game
    if lg == "ncaab" and c.get("ncaab_road_cold"):
        sc -= NCAAB_ROAD_COLD_PTS  # 11/4 EXPERT: the road dog that has come up 6+ points a game short of its number on
        #                            the road this season (3+ road games) -15.9% on 735 (8 of 8 seasons down, the open
        #                            -16.1%) vs -6.8% - these dogs don't win; the hot road dog is priced
    if lg == "ncaab" and c.get("race_dog"):
        sc -= NCAAB_RACE_PTS       # 11/3 KNOWLEDGE (A): Feb-Mar conference play, 5+ games out of first vs a team within a
        #                            game of it -31.2% on 664 (8 of 8 seasons down, the open -29.3%) vs -8.6%
    if lg == "nba" and c.get("lost_man"):
        sc -= NBA_LOST_MAN_PTS     # 11/3 daily study 7: the NBA dog that lost a 20+ minute man in its last 10 games -19.7%
        #                            on 284 in games 4-10 (0 of 5 train seasons up, 3 of 3 held down, the morning -16.5%)
    if lg == "ncaaf" and c.get("int_unlucky"):
        sc += NCAAF_INT_LUCK_PTS   # 11/4 daily study 1: the college dog whose season INT margin runs -0.5 a game or worse
        #                            +20.4% on 277 (3 of 3 train up, held 2024 / 2025 / 2026 up, the first fair +25.1%)
    if lg == "ncaaf" and c.get("yard_lucky"):
        sc -= NCAAF_YARD_LUCK_PTS  # 11/10 daily studies 4 / 8: the college dog whose scoreboard runs 6+ a game over its
        #                            yards -12.7% on 328 (6 of 6 seasons down, the first fair -17.0%) vs +3.1%
    if lg == "ncaab" and c.get("ranked_road"):
        sc -= NCAAB_RANKED_ROAD_DOG   # 11/3 FABLE: a top-25 team as a road dog in Nov-Dec -31.1% on 104 (0 of 5 train)
    elif lg == "ncaab" and c.get("vs_ranked_road"):
        sc += NCAAB_RANKED_ROAD_DOG   # 11/3 FABLE: the home dog across a top-25 road team in Nov-Dec +14.0% on 146 (held
        #                               out 3 of 3 up, the open +30.9%) - the ranking is in the price and then some
    if lg == "ncaab" and c.get("reb_gap") is not None:
        rg = c["reb_gap"]              # 11/3 FABLE: the dog that out-rebounds its opponent by 8+ a game +10.0% on 397 (4 of
        sc += NCAAB_REB_DOG[1] if rg >= NCAAB_REB_GAP_BIG else NCAAB_REB_DOG[0] if rg >= NCAAB_REB_GAP \
            else -NCAAB_REB_DOG[0] if rg <= -NCAAB_REB_GAP else 0   # 5 seasons up); out-rebounded by 6+ -9.5..-12.9%
    if lg == "nhl" and x.get("hits_top"):
        sc += 2                    # out-hitting people (top quarter, last 10): +2.2% vs -6.1% (5 of 5)
    if lg == "mlb" and (x.get("luck_gap") or 0) <= -0.10:
        sc += 1                    # much unluckier than the favorite this season: +2.7% vs -3.5% (6 of 9) - watch
    ss = x.get("ss_gap")
    if lg == "nhl" and ss is not None:
        sc += 3 if ss > 0 else -3 if ss <= -0.03 else 0   # out-shooting them: +1.0% vs -5.7% (5 of 5); out-shot -10.5%
    # 10/1, the owner: "wire in what you believe in - the engine WEIGHS it with everything else, never picks off it"
    # (each held at game-day prices AND the early number, dogs +100..+220, 2020-26):
    mo = c.get("dog_more") or {}
    if lg == "nfl" and mo.get("east_west"):
        sc += 3                    # an East Coast team as a road dog out West: +20% game day (5 of 6), +17% early
    if lg in ("ncaaf", "nfl") and (mo.get("last_margin") or 0) >= 17:
        sc += 2                    # a college dog off a 17+ win: +9% on 327 (all college dogs ~even), +9% early; an NFL
        #                            dog that blew someone out: +7.9%, the engine agreeing +13%, 5 of 6 (10/1 audit)
    if mo.get("bye"):
        sc += nfl_bye_dog_pts(c) if lg == "nfl" else 2   # off a bye vs a team that played: NFL +26.7% on 49 (5 of 6),
        #                            college +7.5% on 242 (4 of 6) at fair prices - discounted: the line moves to them
        #                            60-65% by kickoff (the NFL +3 is OFF from the 11/16 games - NFL_BYE_DOG_OFF_FROM)
    sc += nba_paint_pts(c)         # 🏀 11/22 daily S1: the NBA dog that shuts the paint +1 / the dog facing one -1 (NBA_PAINT_FROM)
    sc += nhl_sloppy_pts(c)        # 🏒 11/23 daily S4: the hockey dog that gives the puck away on the road -1 (NHL_SLOPPY_FROM)
    sc += nba_second_night_pts(c)  # 🗓️ 12/1 daily S1: the NBA dog on its own second night, the 8 AM price -1 (NBA_SECOND_NIGHT_FROM)
    sc += top_sat_pts(c)           # 🪑 12/2 daily S1 / S8: the NBA / hockey dog whose top-minutes man sat its last game -1 (TOP_SAT_FROM)
    sc += nhl_b2b_win_pts(c)       # 🌙 12/18 daily S4: the hockey dog on its second night off a 3+ goal win, the favorite rested -1 (NHL_B2B_WIN_FROM)
    if nfl_vs_bye(c):
        sc -= NFL_VS_BYE_PTS       # 11/15 TEN STUDIES S1: the NFL dog on a normal week FACING a team off its bye -18.8% on
        #                            234 at the close 2006-26 (train -15.1% / held -23.5%, 15 of 21 seasons down)
    if mo.get("mnf"):
        sc += 1                    # a Monday night NFL dog: +21.4% on 119 overall, but only +3.3% on 80 inside the
        #                            +100..+220 band at the first fair price (10/1 daily study) - halved
    if lg == "mlb" and c.get("dh_game2"):
        sc += 1                    # the doubleheader game-2 dog: +9.5% on 327, 2026 +31% on 25 (10/1 - a watch lead)
    if lg == "nfl" and mo.get("last_pts") is not None and mo["last_pts"] <= 10:
        sc += 1                    # an NFL dog whose offense scored 10 or fewer last game: +7%, 2023+ +21% (a lead)
    if lg == "nhl" and c.get("opp_sv_slump"):
        sc -= 2                    # the dog facing a favorite whose goalie is slumping: -8.0 pts, 0 of 5 seasons (10/1)
    if lg == "nhl":
        sc += sports_goalies.role_points(c)   # 🥅 the dog's confirmed / likely starter is its #1 and the favorite's isn't:
        #                            +1.5% vs -4.0% for every dog, better 7 of 8 seasons, 2023-26 +10% (the 10/6 re-check
        #                            of the 10/1 'goalie roles' finding) +2; the reverse was noise - 0 (sports_goalies)
        sc += sports_goalies.n1_sat_points(c)   # 🥅 11/6 daily s10: a rested dog whose #1 sat its last 2+ games -1
        #                            (-10.1% on 669 sides 2016-26, train 4/5 down, held 3/4 down, the open agrees)
    if lg == "nhl" and sharp_dog(c):
        sc += 1                    # an NHL dog the line moved TO (2+ pts) against the tickets, with 10+ pts more of the
        #                            money than the tickets: +14.3% on 190, beat the close by 8 pts, 2 of 2 seasons (10/1
        #                            sharp-money study - a LEAD; every other "sharp" cut was dead across 24,301 games)
    if c.get("west_trip_dog"):
        sc -= 2                    # the Eastern home dog vs a West Coast favorite: -23.5% (10/1 study)
    if lg in ("nfl", "ncaaf") and c.get("key_out_me"):
        sc -= 3                    # a football dog playing without its key player (QB): QB-out-again dogs -54% on 57,
        #                            covered 33% (10/1 injury timing study); a QB-out-last-week dog -17.5% (early studies)
    # the believed-but-unproven early-round leads (the owner, 10/1: "the engine needs all the good things we found,
    # weighed against the numbers") - small weights, smaller samples:
    if lg == "ncaaf" and (mo.get("win_pct") or 0) >= 0.70:
        sc += 1.5                  # a .700+ college team as the dog: +11% (4 of 6)
    if lg == "ncaaf" and c.get("big_cover"):
        sc -= 2                    # a college dog that beat the closing spread by 21+ last game is OVERPRICED: won 27.6%
        #                            vs 34.8% implied train (-22.6%, n 87), 22.9% vs 35.3% blind (-40.6%, n 70), 0 of 8
        #                            seasons even, ATS 45.7% (10/16 study - a fade weight, never a trigger)
    if lg in ("nfl", "ncaaf") and mo.get("neutral"):
        own = (c.get("edge_own", c.get("edge", 0)) + 1) / c["dec"] if c.get("dec") else None
        if own is not None and own > (c.get("p_market") or 1):
            sc += 1.5              # a neutral-site dog the engine likes: +15.7% on 106 (5 of 6)
    if lg == "nfl" and (mo.get("win_streak") or 0) >= 3:
        sc += 1                    # an NFL dog on a 3+ game win streak: +6.7% (4 of 6)
    if lg == "nfl" and tuple(mo.get("record") or ()) == (0, 2):
        sc += 3                    # the 0-2 NFL team as a dog (+100..+350): train 14-14 +28%, blind 11-9 +76%, 2026 3-2;
        #                            all winless 0-2+ 47-58 +28%, 8 of 9 seasons up, ATS 68% / 59% (10/17 NFL lock hunt -
        #                            the owner: yes, a weight). 0-3+ mixed (2026 0-5) - 0-2 only.
    if lg == "nfl" and mo.get("go4_gap") is not None:
        import sports_go4          # the NFL style study's one lead (sports_go4): a dog whose coach goes for it on 4th
        if mo["go4_gap"] <= sports_go4.GAP_LO:   # down clearly less than the other coach - covered 48.4%, 0 of 9
            sc -= 1                # seasons; the most aggressive quarter covered 53.9% (6 of 9). A weight, a lead.
        elif mo["go4_gap"] >= sports_go4.GAP_HI:
            sc += 1
    fd = mo.get("fades") or []
    if lg == "ncaaf" and "ice cold" in fd and "losing streak" in fd:
        sc += 2                    # (10/2 study: 61% overlap, -6 stacked - the pair counts -4 together)
    for f in fd:
        sc -= {"ice cold": 3,                # last 3 games 7+ worse than its season: NFL -15%, college -13% (1 of 6)
               "coach's first season": 3,    # an NFL dog in its coach's first season with the team: -16% (-26% last 3)
               "losing streak": 3,           # a college dog on a 3+ game losing streak: -15% (-21% early)
               }.get(f, 0)    # (Thursday night: no fade - the owner, 10/1; a small, noisy sample)
    if lg == "ncaaf" and (mo.get("conservative") or mo.get("fast")) and not ncaaf_style_off(c):
        sc -= 2                    # college coaching style: conservative 4th downs / fast pace dogs -11%, 0 of 5
    if lg == "mlb" and mo.get("series_blowout"):
        sc += 3                    # MLB playoffs: lost to THIS team by 5+ last game: +27.5% on 37 (6 of 8) - thin
    if lg == "nba" and mo.get("opp_comeback"):
        sc += 2                    # the favorite is off a comeback win (down after 3, won by 3 or less): fading it +11%
    if lg == "nba" and mo.get("comeback"):
        sc -= 2                    # ...and the dog off one is overpriced the same way (10/2 momentum study - a lead)
    if lg == "mlb" and mo.get("late_rally") and 100 <= odds <= 220:
        sc += 1.5                  # lost, but won the last 3 innings by 4+: +12% vs -4.7% (10/2 - a lead, baseball only)
    if ncaab_early_road_fade(c):
        sc -= NCAAB_EARLY_ROAD_DOG_PTS   # 🏀 11/3 college hoops (A) s7: a true ROAD dog in its first 3 games loses ~12
        #                            points past the vig in BOTH markets - ML -20.0% on 581 (train -17.8% 4/5 down, held
        #                            -23.1% 3/3 down), at ESPN's open -26.1% (3/3), ATS -16.4% (train 0/5 up, held 3/3 down)
        #                            vs -7.4% / -4.1% for road dogs later. The home dog in the same games +-0. A weight.
        #                            OFF from 11/9 (NCAAB_EARLY_ROAD_DOG_PTS 0 - its own judge-at-50 rule tripped).
    if ncaab_tp_lucky(c) and c.get("market", "ml") == "ml" and (c.get("odds") or 0) >= 100:
        sc -= NCAAB_TP_NET_DOG_PTS       # 🏀 11/9 daily study 2: a college hoops dog that's been lucky from three this
        #                            season (NET +5+, games 6+) -12.5% on 1,412 (held 2023-25 -15.1%, 3 of 3 down). A weight.
    if ncaab_to_match_dog(c):
        sc -= NCAAB_TO_MATCH_PTS         # 🏀 11/12 FABLE study 8 (results/studies/cbb10_1112/s8 + s11a): a college hoops
        #                            dog that LOSES THE TURNOVER MATCHUP by .05+ a possession (what it forces minus what
        #                            it gives away, against the same for the favorite; both 5+ box games) -17.1% on 1,802
        #                            (2021-25: -19 / -20 / -14 / -21 / -11, 5 of 5 down; the open -18.5%; z -5.5; a random
        #                            1,802 dogs did it 3 of 2,000 times) vs -7.3% for every dog. A weight, never a gate.
    if ncaab_neutral_back_dog(c):
        sc -= NCAAB_NEUTRAL_BACK_PTS     # 🏀 11/5 daily study 10 (results/studies/daily_1105/s2_s10_ncaab.py + s10b):
        #                            a college hoops ROAD dog in its first game back from a neutral-site event (Nov-Dec)
        #                            -21.9% on 306 at the close (train 2018-22 -22.1%, 4 of 5 down; held 2023-25 -21.6%,
        #                            3 of 3 down; ESPN's open -26.9% on 125) vs -4.6% for the other road dogs; outside the
        #                            early road dog's games 1-3 -20.8% on 284. A weight, never a gate (not stacked on
        #                            the early road dog - one road-dog fade at a time).
    if cold_dog(lg, mo):
        sc -= COLD_DOG_PTS         # 10/25 night sweep: a dog the engine likes that is COLD this season loses against its
        #                            price in football and the NBA (college under .300 after 4+: 3-10 / 5-13 the two seasons
        #                            with reads, a 3+ skid 2-15 / 1-7; NBA under .300 after 8+ or a 5+ skid 9-43, -31%,
        #                            3 of 4 seasons down). A weight, never a gate. NOT hockey: cold NHL dogs the live read
        #                            likes WON (+8% / +10% on 38 / 67, hold +18% / +88%) - the Canucks pull was the owner's.
    return sc


NCAAB_EARLY_ROAD_DOG_PTS = 0       # 🏀 11/3 college hoops (A): the early true-road dog fade (a weight inside STUDY_CAP) -
#                                    2 from 11/3, OFF (0) from 11/9: its own judge-at-50 rule ('if those dogs run at or above
#                                    -7% the weight comes off') tripped - the tracker 21-32 +12.5u +23.5% on 53; every such
#                                    dog on file in 2026-27 27-36 +18.7u +29.7% on 63 (ATS 41-22); the newest completed
#                                    season 2025-26 -12.9% on 76 at the close (z -0.9), -5.6% at the open - and the whole
#                                    2018-25 cell sits in ONE price band (+151..+250 -34.7% on 264; +100..+150 -1.7%,
#                                    +251..+350 -1.2%). results/studies/daily_1109/s1_early_road_dog.py + s1b_context.py.
#                                    The tracker tag keeps logging the cell (sports.ncaab_early_road_dog) for a re-read.
NCAAB_EARLY_ROAD_DOG_GAMES = 3     #   - the dog's own games 1-3 (game 4-6 -6.5% = the base; the calendar cut agrees:
#                                    days 0-7 -19.4%, 8-14 -16.3%, 15+ -7.2%)


def ncaab_early_road_dog(c):
    """A college hoops moneyline dog on a true road floor (not neutral) in its first NCAAB_EARLY_ROAD_DOG_GAMES games."""
    if c.get("league") != "ncaab" or c.get("home") or c.get("neutral") or c.get("market", "ml") != "ml":
        return False
    n = c.get("games_in")
    return n is not None and (c.get("odds") or 0) >= 100 and n + 1 <= NCAAB_EARLY_ROAD_DOG_GAMES


def ncaab_early_road_fade(c):
    """The early road dog fade IN FORCE (a weight > 0): the dog score's -NCAAB_EARLY_ROAD_DOG_PTS, the dog view's bad
    fact, the dog slot's fade name and the neutral-back fade's no-stacking all read this; the tracker tag reads the raw
    cell (ncaab_early_road_dog). Off from 11/9 (NCAAB_EARLY_ROAD_DOG_PTS 0)."""
    return NCAAB_EARLY_ROAD_DOG_PTS > 0 and ncaab_early_road_dog(c)


NCAAB_NEUTRAL_BACK_PTS = 2         # 🏀 11/5 daily s10: the road dog back from a neutral-site event (a weight inside STUDY_CAP)
NCAAB_NEUTRAL_BACK_DAYS = 10       #   - its last game neutral within 10 days (1-3 days -27.1%, 4-10 days -18.2%)


def ncaab_neutral_back_dog(c):
    """A college hoops moneyline dog on a true road floor in November-December whose last game was at a neutral site
    (c['neutral_back'] - sports.ncaab_neutral_back), not already carrying the early road dog fade."""
    if c.get("league") != "ncaab" or c.get("home") or c.get("neutral") or c.get("market", "ml") != "ml":
        return False
    if not c.get("neutral_back") or (c.get("odds") or 0) < 100 or ncaab_early_road_fade(c):
        return False
    try:
        mo_ = (datetime.fromisoformat(str(c.get("start") or "").replace("Z", "+00:00")) - timedelta(hours=5)).month
    except ValueError:
        return False
    return mo_ in (11, 12)


COLD_DOG_PTS = 2                   # the cold-dog weight (10/25 night sweep): NBA / college football only
COLD_DOG = {"nba": (8, 0.30, 5), "ncaaf": (4, 0.30, None)}   # league -> (games in, under this win %, or a skid this long)


def cold_dog(lg, mo):
    """A dog that is cold this season: under .300 after enough games, or (NBA) on a 5+ game losing streak. From the
    dog facts (record / lose_streak in sports._dog_more / _nba_dog_facts). Hockey is never cold here - the market
    prices the bad hockey team and the engine's cold NHL dogs won (the 10/25 night sweep)."""
    rule = COLD_DOG.get(lg)
    if not rule or not mo:
        return False
    games_in, under, skid = rule
    rec = mo.get("record") or ()
    n = sum(rec) if len(rec) == 2 else 0
    if n >= games_in and rec[0] / n < under:
        return True
    return bool(skid and (mo.get("lose_streak") or 0) >= skid)


OWN_CAP = 12                       # 10/1 study 11 (walk-forward, 43k dogs): big own reads are traps - the score counts
OWN_TRAP = ("nfl", "nba")          # at most +12 points of it, and none at all past +12 in the NFL / NBA (2 of 8 seasons)


def sports_coaches_vet():
    """{league: years} for the vet-coach dog bump - OFF until it's re-tested on real coach history (sports_coaches)."""
    import sports_coaches
    return sports_coaches.VET_DOG


def sports_coach_changes_dog(league):
    """The price a first-time head coach's team has to be a dog at for the fade (sports_coach_changes)."""
    import sports_coach_changes
    return sports_coach_changes.FIRST_TIMER_DOG.get(league, 10 ** 6)


def overreact(c):
    """The market overreacts against this side (sports_form: a football dog off a blowout loss, a college hoops
    favorite on a long losing streak, a baseball favorite that hasn't scored in 12+ innings) - moneyline only."""
    import sports_form
    st = c.get("form_state")
    if not st or c.get("market") != "ml":
        return False
    return sports_form.overreaction(c.get("league"), None, c["odds"], {(c.get("league"), None): tuple(st)}) > 0


def hot_dog(c):
    """🏒 10/29 (ten hockey studies): a hockey dog +100..+350 riding a 3+ game WIN streak - the public pays up for the hot team
    (-10.5% train / -13.3% held out vs -6.9% / -3.8% for every hockey dog). From the team form (sports_form.team_states:
    (last margin, win(+)/loss(-) streak, ...), real games in the last 3 weeks). A -2 WEIGHT (NHL_HOT_DOG_W), never a gate.
    Only the leagues in sports_form.HOT_DOG_FADE (hockey) - an NFL dog on a streak is the other way (+1 in dog_more)."""
    cut = sports_form.HOT_DOG_FADE.get(c.get("league"))
    st = c.get("form_state")
    if not cut or not st or c.get("odds", 0) < 100 or c.get("market", "ml") != "ml":
        return False
    try:
        return (st[1] or 0) >= cut
    except (IndexError, TypeError):
        return False


def market_trend(games, g, side, n=None):
    """📉 10/30: the market's move on this team over its last n (MKT_TREND_N) priced regular-season finals THIS season -
    each game's closing no-vig win % minus its opening one, from this team's side, summed (- = the books kept moving
    AWAY from it). Results / prices of games already over only; None with fewer than n priced games or a read error."""
    n = n or MKT_TREND_N
    try:
        sched, _ = _sched(games)
        lg, team = g.get("league"), g[side]
        season0 = f"{int(g['start'][:4]) if int(g['start'][5:7]) >= 7 else int(g['start'][:4]) - 1}-07-01"

        def nv(a, b):
            pa = 1 / (1 + (a / 100 if a > 0 else 100 / -a))
            pb = 1 / (1 + (b / 100 if b > 0 else 100 / -b))
            return pa / (pa + pb)
        moves = []
        for st_, x in reversed(sched.get((lg, team), [])):
            if st_ >= g["start"]:
                continue
            if st_ < season0 or len(moves) >= n:
                break
            if x.get("status") != "final" or str(x.get("stype")) != "2":
                continue
            try:
                oh, oa, ch, ca = (float(x[k]) for k in ("ml_home_open", "ml_away_open", "ml_home", "ml_away"))
            except (KeyError, TypeError, ValueError):
                continue
            if min(abs(oh), abs(oa), abs(ch), abs(ca)) < 100:
                continue
            mv = nv(ch, ca) - nv(oh, oa)
            moves.append(mv if x.get("home") == team else -mv)
        return round(sum(moves), 4) if len(moves) >= n else None
    except (TypeError, ValueError, KeyError, ZeroDivisionError):
        return None


def market_fade_spot(c):
    """A moneyline dog in MKT_TREND_LEAGUES whose last 3 games' market moves summed MKT_FADE_SUM+ against it - the spot
    itself (the tracker line reads it in the NBA and the NHL); market_faded is the WEIGHT (MKT_FADE_LEAGUES only)."""
    t = c.get("mkt_trend")
    return (c.get("league") in MKT_TREND_LEAGUES and c.get("market", "ml") == "ml" and (c.get("odds") or 0) >= 100
            and t is not None and t <= -MKT_FADE_SUM)


def market_faded(c):
    """A moneyline dog in MKT_FADE_LEAGUES (the NBA since the 11/2 NHL odds-history studies) whose last 3 games' market
    moves summed MKT_FADE_SUM+ against it (-2 weight)."""
    return c.get("league") in MKT_FADE_LEAGUES and market_fade_spot(c)


def hangover(c):
    """A dog again right after its big upset win - the market's too high on it (sports_form: NFL -30%, college -28%,
    MLB -14% vs about -3% for every dog)."""
    import sports_form
    st = c.get("form_state")
    if not st or c.get("market") != "ml":
        return False
    return sports_form.overreaction(c.get("league"), None, c["odds"], {(c.get("league"), None): tuple(st)}) < 0


def cover_run_w(c):
    """Spread picks: the public chases a cover streak (sports_form) - a team that failed to cover 4+ straight moves up
    the line (+HOT_W), one that covered 4+ straight moves back."""
    import sports_form
    if c.get("market") != "spread" or c.get("league") not in sports_form.ATS_LEAGUES:
        return 0.0
    k = c.get("ats_run") or 0
    return HOT_W if k <= -sports_form.ATS_RUN else -HOT_W if k >= sports_form.ATS_RUN else 0.0


EARLY_NHL_D = 14               # 9/30 (the owner: "we gotta tighten up hockey"): NHL favorites in the FIRST 2 WEEKS of a
                               # season won 55%, -4.3% (3 of 7 seasons up) - last year's ratings are stale; weeks 3-4: 65%,
                               # +11.7% (6 of 7). So early on, a hockey favorite moves back the Lock / parlay line.


def season_w(c):
    """Early-season hockey favorites move back the line (EARLY_NHL_D)."""
    st = SEASON_START.get(c.get("league"))
    if c.get("league") != "nhl" or not st or c.get("odds", 0) >= 0 or not c.get("start"):
        return 0.0
    try:
        days = (datetime.strptime(c["start"][:10], "%Y-%m-%d") - datetime.strptime(st, "%Y-%m-%d")).days
    except ValueError:
        return 0.0
    return -HOT_W if 0 <= days < EARLY_NHL_D else 0.0


NBA_EARLY_SPREAD_FAV = (3.5, 12.5)   # 11/2 daily study 1 (results/studies/daily_1102/s1 + s1b): an NBA favorite laying
NBA_EARLY_SPREAD_GAMES = 20          # 3.5-12.5 in its team's first 20 games covered 46.8% - ATS -11.5% on 1,021 train
NBA_EARLY_SPREAD_W = HOT_W           # (2016-22, 0 of 5 seasons up) / -8.7% / -10.0% held out (2023-25, 3 of 3 down) vs
#                                      -1.9% from game 21 on; the paid 2020-23 MORNING spread -9.6% on 380; inside every
#                                      size (3.5-6.5 / 7-9.5 / 10-12.5) and both halves (games 1-10, 11-20); 2026 +0.5% on 57.
#                                      ~3 points of cover chance = a -0.03 WEIGHT on the favorite's spread rank (the lean /
#                                      Lock line), never a block; the dog side is the vig (+1.8%) - no dog bump, no play.


def nba_early_spread_fav(c):
    """An NBA SPREAD favorite laying 3.5-12.5 in its team's first 20 games (season_games = games before tonight)."""
    if c.get("league") != "nba" or c.get("market") != "spread" or c.get("line") is None:
        return False
    n = c.get("season_games")
    lo, hi = NBA_EARLY_SPREAD_FAV
    return n is not None and n + 1 <= NBA_EARLY_SPREAD_GAMES and lo <= -float(c["line"]) <= hi


NBA_EARLY_SPREAD_OFF_FROM = "2026-11-14"   # ⏹️ 11/13 DAILY STUDIES (the lead tracker): the weight's OWN judge fired - set
#   11/2 as "judge at 50: covering 52%+ = the weight comes off", the faded favorites covered 38 of 66 (57.6%, +9.9% at
#   -110) on the live tracker (32-23 at the 11/11 read). Off from the 11/14 Pacific games; the tracker tag keeps
#   logging (sports_leads "NBA spread fav 3.5-12.5, games 1-20 (fade)"). "9999" = the weight back on.


def early_spread_w(c):
    """The 11/2 NBA early-season spread-favorite weight (a fade on the rank, never a gate) - OFF from
    NBA_EARLY_SPREAD_OFF_FROM by its own judge (11/13)."""
    if pt_day(c) >= NBA_EARLY_SPREAD_OFF_FROM:
        return 0.0
    return -NBA_EARLY_SPREAD_W if nba_early_spread_fav(c) else 0.0


DAILY_1113_FROM = "2026-11-14"     # 🏀 11/13 DAILY STUDIES S10 (results/studies/daily_1113/s3_s10.py s10 + s_placebos.py):
NBA_BAD_HOME_FAV_PCT = 0.400       # an NBA HOME spread favorite whose record is .400 or worse after 10+ games covered
NBA_BAD_HOME_FAV_GAMES = 10        # 45.6% - ATS -13.1% on 546 at the close 2018-26 vs -4.4% for every home spread
NBA_BAD_HOME_FAV_W = 0.02          # favorite (train 2018-21 -16.5%, 0 of 4 seasons up; held 2022 / 23 / 24 -16.9 / -22.5 /
#   -17.0%, 2025 +19.0%; placebo: 18 of 2,000 random same-size sets of home spread favorites did as badly); the dose steps
#   at .400 (.000-.300 -12.3%, .300-.400 -14.5%, .400-.500 -1.7%). The same team favored on the ROAD covers (+8.5% on
#   236) and its moneyline (-14.0% vs -8.7% for every home favorite, placebo 264 of 2,000) doesn't clear - so ONE small
#   WEIGHT on the spread rank (the lean line), -0.02, never a gate, no dog bump across (the road dog +2.2%), no
#   moneyline weight; its moneyline side is a tracker LEAD (sports_leads.daily_1113_tags). From the 11/14 Pacific games.


def nba_bad_home_fav(c):
    """An NBA SPREAD favorite at home whose record (this season, regular season, before tonight) is .400 or worse after
    NBA_BAD_HOME_FAV_GAMES+ games - from its own dog_more['record'] (no record = unknown = no)."""
    if c.get("league") != "nba" or c.get("market") != "spread" or not c.get("home") or c.get("neutral"):
        return False
    try:
        if float(c.get("line")) >= 0:
            return False
        w, l_ = (c.get("dog_more") or {}).get("record") or (None, None)
        return w is not None and w + l_ >= NBA_BAD_HOME_FAV_GAMES and w / (w + l_) <= NBA_BAD_HOME_FAV_PCT + 1e-9
    except (TypeError, ValueError, ZeroDivisionError):
        return False


def daily_1113_spread_w(c):
    """The 11/13 daily studies' spread-rank weight (0 before DAILY_1113_FROM): the bad NBA home favorite -0.02."""
    if c.get("market") != "spread" or pt_day(c) < DAILY_1113_FROM:
        return 0.0
    return -NBA_BAD_HOME_FAV_W if nba_bad_home_fav(c) else 0.0


def season_starts(games, now):
    """{league: first regular-season game day of the season going on now} - the first game after the offseason (the
    last 30+ day gap), never last season's games (9/30: a 200-day look-back picked last March)."""
    days = {}
    today = now.strftime("%Y-%m-%d")
    for g in games.values():
        if (g.get("stype") or "") == "2" and g.get("start") and g["start"][:10] <= today:
            days.setdefault(g.get("league"), set()).add(g["start"][:10])
    out = {}
    for lg, ds in days.items():
        ds = sorted(ds)
        start = ds[0]
        for a_, b_ in zip(ds, ds[1:]):
            if (datetime.strptime(b_, "%Y-%m-%d") - datetime.strptime(a_, "%Y-%m-%d")).days > 30:
                start = b_
        out[lg] = start
    return out


def coach_w(c):
    """The coaching study (sports_coaches): a NEW coach's team as a favorite (NBA / college hoops) moves back the Lock /
    parlay line - the market over-rates the new-coach bump."""
    import sports_coaches
    k = c.get("coach")
    if not k or c.get("league") not in sports_coaches.NEW_FAV or c.get("odds", 0) >= 0:
        return 0.0
    return -HOT_W if k[1] else 0.0


def own_agrees(c):
    """The engine's own read (its ratings - no line, no sharp money) says this side is worth at least its price."""
    if c.get("edge_own") is None or not c.get("dec") or c.get("p_market") is None:
        return False
    if c.get("w_p") is not None:
        return c["w_p"] >= c["p_market"]                     # (hockey: the weighed read)
    return (c["edge_own"] + 1) / c["dec"] >= c["p_market"]


LOCK_FAV_FROM = "2026-11-16"   # 🔒 11/15 FABLE FULL ENGINE AUDIT: THE LOCK IS FAVORITES ONLY - BY THE PRICE TOO. The owner
#   turned the underdog Lock off 10/18 (DOG_LOCK False: "the Lock is favorites only"), and the 10/23 plan bars a Lock at
#   -119..-101 (46% in the replay) - but lock_ok still let a PLUS-money side through to +125 (PLUS_LOCK_MAX, from 9/28)
#   whenever the read had it 56%+: a -105 favorite could not be the Lock and the +105 dog across it could. On the 11/14
#   football replay board (958 board days on today's code) 9 of 116 Locks were plus-money sides (+100..+110, all 2019-20,
#   5-4: Giants +102, Army +110, Navy +100 ...). Today's dials make it rare (a read 56%+ on a plus price needs the old
#   football fit), not impossible. For games from this Pacific day a plus-money moneyline is never the Lock of the Day,
#   the backup Lock or a one-game day's Lock - it can still be the Dog or a play by their own rules. "9999" = before.


def lock_no_dog(c):
    """🔒 True = this side may NOT be a Lock: a plus-money moneyline while the underdog Lock is off (LOCK_FAV_FROM on)."""
    return (not DOG_LOCK and c.get("market") == "ml" and (c.get("odds") or 0) >= 100
            and pt_day(c) >= LOCK_FAV_FROM)


def lock_ok(c):
    """A LOCK: a real play the engine gives 56%+ to win (the study: those hit ~56-60%), never plus money past +125."""
    return c["odds"] <= PLUS_LOCK_MAX and (c.get("p") or 0) >= LOCK_P and not nba_week_one(c)


def leg_tier(c):
    """lock / value / lean for one leg (a lean shows STRONG at 53%+, SLIGHT under)."""
    if c.get("market") == "total":
        return "ou" if good(c) else "lean"                   # over/unders: no lock/value label - their own thing
    if not good(c):
        return "lean"
    if c["odds"] >= 100 and not lock_ok(c):
        return "value"                                       # a proven underdog
    read = c.get("edge_own") is not None and c.get("dec") and c.get("p_market") is not None
    if lock_ok(c) and read and not own_agrees(c):
        return "lean"                                        # 10/1, the owner: the Flyers said 🔒 LOCK (56% - the
        #                                                      price's own number) while the engine's own read was
        #                                                      against the price, and got blown out. The Lock rule
        #                                                      holds for the label too: no own read, no LOCK.
    return "lock" if lock_ok(c) else "lean"                  # 53-56% = a strong lean (a real play, counts)


UNIT_PLAY_KINDS = ("gap", "dogplay", "nbafav", "nbafloor", "floor", "ncaabplay", "stackplay", "ncaabmax")   # post_board's
#   tagged unit plays (saved as kind "play"): each is a VALUE PLAY from the moment its card is written (11/23)


def play_tier(c):
    """A straight unit play's label (the 10/29 sweep): a VALUE PLAY is never labeled LOCK - the 🔒 chip and the "Lock it
    in" closer belong to the Lock of the Day alone. The favorite the no-thin-Lock rule drops (NO_THIN_LOCK_FROM) lands
    here through plays() as a ½u value play and said LOCK on a VALUE PLAY card (the owner, 10/28, relabeling the
    Avalanche by hand: "it's obviously not a lock, so we would label it as value"). A lean-grade leg stays a lean."""
    t = leg_tier(c)
    return "value" if t == "lock" else t


LEANS_COUNT_FROM = "2026-09-29"   # the owner, 9/28: leans hit about like value - from this board on they count in OUR record


def in_record(p):
    """Does this pick count in our record? Everything we post - leans too, from 9/29 on (the owner, 10/1: "we put
    leans in our daily picks - leans have to go in our record"; they still carry no units, so never in the bankroll).
    Leans also keep their own record line."""
    return not p.get("lean") or (p.get("date") or "") >= LEANS_COUNT_FROM


def pick_tier(pk):
    """A play is only as sure as its weakest leg: all locks = LOCK; any value leg = VALUE; otherwise a LEAN."""
    if pk.get("kind") == "lock" and not pk.get("lean"):       # the Lock of the Day is a LOCK
        return "lock"
    if pk.get("lean"):
        return "lean"
    if pk.get("tier"):
        return "value" if pk["tier"] == "lock" and pk.get("kind") == "play" else pk["tier"]
    tiers = [l.get("tier") or leg_tier({**l, "edge_own": l.get("edge_own", l.get("edge", 0))}) for l in pk.get("legs") or []]
    if tiers == ["ou"]:
        return "ou"
    if tiers and all(t == "lock" for t in tiers):
        return "value" if pk.get("kind") == "play" else "lock"   # (11/13 card audit: the Browns -130 ½u PLAY of 10/25 still
        #                                                         wore the 🔒 LOCK chip - a value play is never a Lock, the
        #                                                         owner 10/28; play_tier fixed new plays, this every posted one)
    return "value" if "value" in tiers else "lean"


# THE ENGINE SIZES EVERY PLAY (the owner, 9/30 - "however the engine makes the most money"; the sizing study, replayed
# on 2,034 Lock days and 2,385 Dog days it never saw): a quarter of the Kelly stake, 1u = 1% of the bankroll, ½u-10u.
#   Lock / a lock: by the engine's OWN read vs the price (+141u vs -2u flat, 5 of 7 seasons up)
#   Dog of the Day / a value play: by the engine's final read vs the price (+121u, +5.6%, 6 of 7 seasons up)
#   Early value plays: by the engine's own read vs the price we got (sports_early.units) - the real money-maker
#   Leans, parlays, live plus money, tennis: no units (no proof they make money - "just a lean")
UNIT_MAX = 5                   # 5u max play (the owner, 10/16: "5 unit would be a max play" - was 10u; nothing ever sized past 5u)
PARLAY_KINDS = ("two", "three", "four", "eight")   # the owner, 9/30: a parlay is for fun - no units on it; each PICK in it
                                                   # carries its own units, as a straight bet
BANKROLL_START = 100000.0      # the owner, 10/22: a sharp's bankroll - $100,000 (was $1,000, 9/30); a unit is 1% of it (grows with it)
UNIT_PCT = 0.01
UNIT_USD = 1000.0              # the owner, 10/22: "a unit should just be $1,000" - flat, never 1% of a moving bankroll;
UNIT_STEP = 50000.0            # "at 150,000 we raise a unit to 1,500 ... and so on, every 50,000": +$500 per full $50,000


def unit_usd(bank):
    """The unit in dollars for a bankroll: 1% of the last full $50,000 step, $1,000 at least ($149,999 -> $1,000,
    $150,000 -> $1,500, $200,000 -> $2,000). A half unit is half of it ($750 at $150,000)."""
    return max(UNIT_USD, UNIT_STEP * int(bank // UNIT_STEP) * UNIT_PCT)


def _dec(odds):
    return 1 + (odds / 100 if odds > 0 else 100 / -odds)


def day_pending(picks, early, day):
    """Is anything with units still to be graded on this (PT) day? Our straight picks and parlay legs, and the early
    value plays playing that day - the day's recap only goes up once it's all in (the owner, 10/1)."""
    for p in picks:
        if p.get("date") != day or not in_record(p):
            continue
        for n, l in enumerate(p.get("legs") or []):
            res = l.get("result") or (p.get("status") if len(p["legs"]) == 1 else None)
            if res not in ("won", "lost", "push", "void", "canceled") and leg_units(p, l):
                return True
    for e in early or ():
        if e.get("result") is None and e.get("start"):
            when = datetime.strptime(e["start"][:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc).astimezone(PT)
            if when.strftime("%Y-%m-%d") == day:
                return True
    return False


def units_ledger(picks, early=()):
    """The open bankroll (the owner, 9/30: 'everything completely transparent'): every graded STRAIGHT pick in our
    record, once each, in the order it settled, at its units and real price. A parlay itself carries no units (the
    owner, 9/30: 'parlays are just for entertainment') - each pick in it counts as its own straight bet, and a pick
    that's both the Lock and a parlay leg counts once (as the Lock). Each day's unit = 1% of that morning's bankroll.
    -> {"bankroll", "unit_today", "by_date": {date: unit $}, "rows": [(pick, units, net_units, net_$)]}"""
    calls = {}
    for p in sorted((p for p in picks if in_record(p) and p.get("legs")),
                    key=lambda p: (p["date"], p.get("settled") or p.get("posted") or "")):
        parlay = p.get("kind") in PARLAY_KINDS
        for n, l in enumerate(p["legs"]):
            res = l.get("result") or (p.get("status") if len(p["legs"]) == 1 else None)
            if res not in ("won", "lost", "push"):
                continue
            key = (p["date"], l.get("game_id") or id(p), l.get("side") or n) + (("twin",) if p.get("ncaab_play") and not parlay else ())
            #   (11/4 audit: the 🏀 dog slot on the SAME dog as the 🔍 college hoops gap play - "both count, each with
            #    its units" - shared the key and the ledger kept only the first; the slot play keeps its own row)
            if key in calls and (parlay or not calls[key][0]):
                continue                                     # a straight pick wins over the same pick in a parlay
            dec = _dec(l["odds"]) if l.get("odds") else p.get("dec") or 2.0
            if not leg_units(p, l):
                continue                                     # a lean: no units, not in the bankroll
            calls[key] = (parlay, {**p, "kind": "pick" if parlay else p.get("kind"), "units_tier": units_tier(p, l),
                                   **({"legs": [l], "american": l.get("odds")} if parlay else {})},   # (a parlay leg's row
                          leg_units(p, l), res, dec,                                  # is THAT pick: its team, its price)
                          p.get("settled") or p.get("posted") or "")
    import sports_early                                  # ⏰ early value plays: the price we got in at, sized by the engine's
    for e in early or ():                                # edge - its OWN bet: when the board takes the same side on game
        if e.get("result") not in ("won", "lost", "push") or not e.get("odds"):   # day, both count, each with its units
            continue                                     # (the owner, 10/4: "Jaguars can be both" - ½u early + 1u Dog;
        day = datetime.strptime(e["start"][:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc).astimezone(PT).strftime("%Y-%m-%d")
        calls[(day, e["game_id"], e["side"], "early")] = (False, {"date": day, "kind": "early", "units_tier": "early",   # the 10/4 audit: the
        #                                                  early row overwrote the Dog's and the unit record lost its 1u)
                                                         "league": e.get("league"),   # (10/9 sweep: by sport = unit plays - the early
                                                         "legs": [{"team": e["team"], "odds": e["odds"], "league": e.get("league")}]},   # (10/5 sweep: the
        #                                   brain's green-day line read the leg's price - an early play came out "(None)")
                                                 sports_early.units(e), e["result"], _dec(e["odds"]), e.get("graded_at") or "")
    rows_in = sorted(calls.values(), key=lambda c: (c[1]["date"], c[5]))
    bank, rows, by_date = BANKROLL_START, [], {}
    for day in sorted({c[1]["date"] for c in rows_in}):
        unit = unit_usd(bank)                                # (the owner, 10/22: $1,000, a step up per $100,000 - was 1%)
        by_date[day] = unit
        for _, p, u, res, dec, _s in (c for c in rows_in if c[1]["date"] == day):
            net_u = u * (dec - 1) if res == "won" else -u if res == "lost" else 0.0
            rows.append((p, u, net_u, net_u * unit))
            bank += net_u * unit
    return {"bankroll": round(bank, 2), "unit_today": unit_usd(bank), "by_date": by_date, "rows": rows}


def kelly_units(p, odds, legacy=False):
    """A quarter of the Kelly stake in units (1u = 1% of the bankroll), rounded to ½u, ½u-10u (½u when the edge is thin).
    legacy: a pick posted before MONEY_CHECK_FROM keeps the rule it was posted under (no edge = ½u) - a posted, graded
    pick's units never change after the fact (10/1 audit: the 'no edge = 0u' change re-sized 9 graded rows)."""
    d = _dec(odds)
    k = ((p or 0) * d - 1) / (d - 1)
    if k <= 0 and not legacy:
        return 0.0                                                                   # no edge = no units (10/1)
    return min(UNIT_MAX, max(0.5, round(0.25 * k / 0.01 * 2) / 2))


def lock_units(leg):
    """The 10/23 plan's Lock: 2u when its WEIGHED read (the ratings + every study weight - w_p) beats the price (those Locks
    won 61% / 64% blind), else 1u (the read alone: -0.3% / -4.2%). Kelly on the read lost - its biggest edges were its
    worst."""
    dec = leg.get("dec") or _dec(leg.get("odds") or -110)
    if leg.get("w_p") is None or leg["w_p"] * dec <= 1:
        return 1.0
    if leg.get("edge_own") is not None and leg["edge_own"] > 0:
        return LOCK_MAX_UNITS                                # 🔥 the MAX PLAY (the owner: "I still want 3-5u max plays"):
    return 2.0                                               # both reads over the price - 315 Locks 61.3%, +5.4%, blind
    #                                                          63% +8.0%, up 4 of 5 seasons; 3u keeps the worst stretch
    #                                                          -24u (4u -31, 5u -37 - past the line)


def _sized(t, leg, legacy=False):
    """Units for one pick of tier t - the engine's call (see the sizing notes up top)."""
    if t == "lock":
        dec = leg.get("dec") or _dec(leg.get("odds") or -110)
        if (leg.get("odds") or 0) >= 100 and read_of(leg) is not None:   # (10/17: an underdog Lock sizes on its read)
            return kelly_units(read_of(leg), leg["odds"], legacy)
        own = leg.get("w_p") or ((leg["edge_own"] + 1) / dec if leg.get("edge_own") is not None else leg.get("p"))   # edge_own is value per
        #                                         $1 (own x dec - 1), the same read own_agrees() uses - not a win % gap
        return kelly_units(own, leg.get("odds") or -110, legacy)
    if t == "value":
        u = kelly_units(leg.get("dog_p") or leg.get("p"), leg.get("odds") or 100, legacy)   # (a gated dog: the weighed read)
        if leg.get("dog_p") is not None:
            u = min(u, DOG_SCORE_MAX_U)                    # the dog score's points rank dogs - they aren't proven win
        return u                                           # % - so a score-picked dog is a lead-sized bet (10/1, UConn)
    return 0                                                 # a lean is just a lean: no units


def read_of(c):
    """The read a pick's units ride on: a gated dog's weighed read, a hockey favorite's weighed read, else the engine's
    own read (no line move), else its win %."""
    if c.get("dog_p") is not None and c.get("odds", 0) >= 100:
        return c["dog_p"]
    if c.get("w_p") is not None:
        return c["w_p"]
    if c.get("edge_own") is not None and c.get("dec"):
        return (c["edge_own"] + 1) / c["dec"]
    return c.get("p")


SOLO_UNITS_FROM = "2026-10-02"   # one-game days: the pick always carries units (the owner, 10/1) - from tomorrow on

TRUTH_1227 = True   # 🧾 12/27 THE BREAKDOWN TRUTH SWEEP (the owner: "Need to fix all the fucking breakdowns and get the correct
#   information"; results/studies/truth_1227/README.md - the 96 cards of 12/1-12/27, every who-plays word against the box
#   scores and the game-day lists). The words that were wrong came from six holes in the watch, each closed here (False =
#   as before): (1) a man the card ADDED after posting ("X is out for the Magic too" - Franz Wagner, 12/12: he played and
#   the card never said so) was on no watch list - he is watched like every other man the card has out; (2) a man the
#   report DROPPED ("off the injury report now" - LT Overton and T.J. Bass on the 12/7 Cowboys card: neither was dressed)
#   was never looked up on the game-day list - he is, and a man not on it is said "not on the game-day roster - he's
#   out"; (3) the game-day list could not match a lineman's short name, so a questionable lineman was never settled
#   (sports_gameday.ROSTER_WHOLE); (4) their top scorer who "sat out their last game" (the 🪑 reason) and is PLAYING
#   tonight (4 of 14 since 12/1) gets a 🔄 line; (5) an older ⚠️ INJURY ALERT about a man the game-day read has since
#   spoken for stayed beside the new word - the game-day word retires it; (6) every pass stamps the leg (facts_at) so
#   the standing audit can say when a live card's words were last re-read and a merge between two jobs keeps the NEWEST
#   words (tools/merge_json._newest_card_news). Facts on the card only - never a pick, a price or a size.
GAMEDAY_REREAD_FROM = True   # 🔁 12/27 (the 49ers Lock: "Mike Evans is active ... he's not out" - he was inactive): a
#   game-day word stuck the first time it was read; now every man not yet confirmed inactive is read again on each run
#   inside the game-day window and the newest word replaces the old (False = as before).
SOLO_LEAN_OFF_FROM = "2026-12-25"   # 🚫 12/24 board check: the Eagles +6 (-106) went up at 23:43 UTC as the "one-game
#   pick" at ½u on a 49% cover read - the bowls had started, Texans @ Eagles was the last game left, and the one-game-day
#   path still fell back to "the side likeliest to win (a lean)" and sized it like a unit play. Leans are out of
#   existence (11/16, LEANS_GONE): from the 12/25 games a one-game day posts a pick only when a side passes good() -
#   a real value play - never the fallback lean. None = the old fallback.


def lean_gone_pick(pk):
    """🚫 THE LEAN BACKSTOP (the owner, 12/24: "We are not doing leans I told you that"): from SOLO_LEAN_OFF_FROM no
    lean ever posts - a pick flagged a lean, or a one-game / night pick whose tier is lean (the fallback "side likeliest
    to win" that never passed good()), is pulled before it posts. The owner's own posts and parlays are never touched;
    a posted pick stays (rule_check only sees picks about to go up)."""
    if not (LEANS_GONE and SOLO_LEAN_OFF_FROM) or not isinstance(pk, dict) or pk.get("owner_post"):
        return False
    if pk.get("kind") in PARLAY_KINDS or (pk.get("date") or "") < SOLO_LEAN_OFF_FROM:
        return False
    legs = pk.get("legs") or [{}]
    if pk.get("lean") or pk.get("kind") == "lean":
        return True
    return pk.get("kind") in LEAN_BACKSTOP_KINDS and (pk.get("tier") == "lean" or all(x.get("tier") == "lean" for x in legs))


LEAN_BACKSTOP_KINDS = ("solo", "night", "play", "lock")   # 🚫 12/25 lean sweep: the backstop reads every straight kind a
#   lean-grade leg could ride in on (the Dog of the Day is left out: the hockey fallback Dog is a studied unit play that
#   does not pass good() - its leg is labeled a value play from 12/25, dog_leg_tier). Was ("solo", "night").


def lean_off(day):
    """🚫 Is `day` (a Pacific game day, ISO) on / after the day the last lean paths were shut (SOLO_LEAN_OFF_FROM)?"""
    return bool(LEANS_GONE and SOLO_LEAN_OFF_FROM and (day or "") >= SOLO_LEAN_OFF_FROM)


def solo_real(c, cands=None):
    """🚫 12/25 lean sweep: a one-game day's pick is a REAL play or nothing. good() lets a 53-56% favorite through and
    leg_tier calls that side "lean" (a strong lean) - the one-game path picked it by win % ahead of a real value side,
    sized it like a unit play, and (from 12/25) the backstop then pulled it and the day posted nothing. From the
    12/25 games the one-game pool holds only lock / value grade sides. Before that date: every good() side, as it was."""
    if cands is not None and not solo_lean_gone(cands):
        return True
    return leg_tier(c) in ("lock", "value")


def dog_leg_tier(leg, iso):
    """🚫 12/25 lean sweep: the label on a Dog of the Day's leg. The hockey fallback Dog (best_hockey_dog - a studied
    unit play, score 3+ and its own read 2+ over the market) does not pass good(), so leg_tier called its leg "lean"
    and the pick's tier read "lean" on a play carrying units (the Avalanche +100, 12/18). A Dog always carries units -
    from the 12/25 games its leg is never labeled a lean. The pick, price and units are untouched."""
    t = leg_tier(leg)
    return "value" if t == "lean" and lean_off(iso) else t


def solo_lean_gone(cands):
    """True = the one-game day's fallback lean is OFF (LEANS_GONE and the game's day is on / after SOLO_LEAN_OFF_FROM)."""
    if not (LEANS_GONE and SOLO_LEAN_OFF_FROM):
        return False
    days = {pt_day(c) or "" for c in cands if isinstance(c, dict)}
    return bool(days) and min(days) >= SOLO_LEAN_OFF_FROM
MONEY_CHECK_FROM = "2026-10-01"   # picks posted from here on (a posted, graded pick's units never change after the fact)


OWNER_POSTS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "sports", "owner_posts.json")


def owner_posts(iso, path=None):
    """The owner's OK'd calls for a day: [{"date", "game_id", "side", "kind", "units", "note"}] (a bad file = none)."""
    try:
        with open(path or OWNER_POSTS_PATH) as f:
            rows = json.load(f)
    except (OSError, ValueError):
        return []
    return [r for r in rows if isinstance(r, dict) and r.get("date") == iso and r.get("game_id") and r.get("side")
            in ("home", "away") and r.get("kind") in ("dog", "play", "lock") and r.get("units") and r.get("note")]


def beats_price(c):
    """💰 THE MONEY CHECK (the owner, 10/1 - after the Steelers ½u at -148): a pick only carries units when its read
    beats the REAL price we pay (the juice in). Every unit pick - Lock, Dog, plays, leans - passes it or goes 0."""
    r, dec = read_of(c), c.get("dec") or (_dec(c["odds"]) if c.get("odds") else None)
    return r is not None and dec is not None and r * dec > 1   # (no price on it = nothing to check = no units)


BEST_FROM = "2026-11-04"      # ⭐ THE ENGINE'S BEST PICK (the owner, 11/4: "Today I see three plays and they're all thin
BEST_MIN_UNITS = 1.0          # edge, half unit plays ... I wanted to do a decent bet on one game and I can't figure out which
#                               game ... every day we have, like, a PICK OF THE DAY ... this is the best play the engine has for
#                               today, and it will always be sized at least one full unit. So then we know what the best pick is
#                               for the day." / later: "a LABEL on ONE of the day's existing unit plays, not a separate extra
#                               play ... raised to at least 1u ... the Dog of the Day, the Lock of the Day and the value plays
#                               keep their own labels and units ... it counts once in the records, at its raised units ... when
#                               there's no unit play at all that day, the forced 1u best side applies"). THE RANK (chosen on the
#                               10/30 funnel rows' train half, results/studies/plays_every_day_1104/bestpick.py): the kind the
#                               replay trusts most first - the Lock, then the Dog of the Day, the NBA favorite play, the 🔍 /
#                               runner-up dog, the college hoops slot / NBA floor, a night / one-game pick, the floor, a value
#                               play, the backup Lock last - then the bigger size, then the bigger edge on the read its units
#                               ride on (BEST_KIND_RANK / best_rank). Raised to 1u at least: train 310-303 +107.6u on 764u
#                               (+14.1%), held out 214-228 +55.3u on 524u (+10.5%), 4 of 4 seasons; the raise's extra ½u alone
#                               +10.5% / +3.8%, 4 of 4. (The biggest-edge rank +7.7% / +12.6%; the surest +9.8% / +13.2%; the
#                               train-ROI ladder with the Lock near last +15.0% / +8.2%, 3 of 4 - within noise of this one on
#                               train and worse held out.) THE FORCED PICK on a day with no unit play at all (44 of 1,114 board
#                               days): the surest moneyline side by the whole read (rank_p) that its own read isn't fighting,
#                               -150..+350, 1u - 28-13 +8.5u on 41 flat (train +6.3u on 22 / held +2.1u on 19, 3 of 4 seasons;
#                               live 0-2 on the two such days of 10/13-10/29) - the owner's call ("every day"), reported apart.
BEST_OVER_FROM = "2026-11-05"  # ⭐ 11/5 (the owner, on the 11/5 preview's ⭐ Magic +102 at 1u - a ½u NBA floor play whose read
#                                sat UNDER its price, 47% vs the 49.5% it needed, with Banchero / Suggs / Isaac / Penda out:
#                                "I don't like that at all. I don't like putting a full unit" on it): the ⭐ goes only on a
#                                play whose read beats its price (beats_price - the read its units ride on, the juice in),
#                                the forced pick too. Nothing clears it = no ⭐ that day - never a full unit forced onto a
#                                price the engine says is too high.
BEST_KIND_RANK = {"lock": 0, "ncaabmax": 0, "dog": 1, "nbafav": 2, "gap": 3, "dogplay": 3, "ncaabplay": 4, "nbafloor": 4, "solo": 5,
                  "night": 5, "floor": 6, "play": 7, "backup": 8}


def best_rank(pk):
    """⭐ Where a unit play sits for the ENGINE'S BEST PICK: (the kind the replay trusts, the bigger size first, the bigger
    edge on the read its units ride on first) - the smallest wins."""
    leg = (pk.get("legs") or [{}])[0]
    k = posted_kind(pk)
    if k == "lock" and (leg.get("backup_lock") or leg.get("near_price")):
        k = "backup"
    u = _units_base(pk) or 0
    v = dog_value(pk)
    if pk.get("max_play") and (pk.get("date") or "") >= MAX_PLAY_FROM:   # 💎 11/16: the max play IS the engine's best pick
        return (-1, -u, -(v if v is not None else -9))
    if BEST_SIZE_FIRST_FROM and (pk.get("date") or "") >= BEST_SIZE_FIRST_FROM:
        return (0, -u, -(v if v is not None else -9), BEST_KIND_RANK.get(k, 9))   # (the biggest, then the most confident)
    return (BEST_KIND_RANK.get(k, 9), -u, -(v if v is not None else -9))


BEST_SIZE_FIRST_FROM = "2026-11-22"   # ⭐ 11/21, the owner on the board's ⭐ Southern Miss +164 at 1u next to two 2u plays (the
#   Flyers +136, UT Rio Grande +160): "this makes 0 sense that we got 2 units on these other value plays, but the engine's
#   best pick, the engine's #1 value play, we have 1 unit on it." From this Pacific day the ⭐ goes on the BIGGEST unit
#   play its pool holds (the max play still first); between two plays the same size, the most CONFIDENT one - the bigger
#   edge on the read its units ride on (the owner: "if we have multiple ... 2-unit plays, the engine's best pick will be
#   the most confident one") - then the kind the replay trusts. The ⭐'s own
#   rules (its read over its price, -150..+350, never the stack play) and its 2u raise are unchanged. None = the old
#   kind-first order. The Monday Fable sizing review checks the ⭐ record under it.
BEST_HONEST_FROM = "2026-11-24"   # ⭐ 11/22 FABLE - WHY THE ⭐ HAS LOST (the owner, 11/22: "I'm trying to figure out why the
#   engine's best picks are so bad ... Run fable this needs fixed"; results/studies/best_1122/, SPORTS_FINDINGS "11/22 -
#   FABLE: WHY THE ⭐ HAS LOST"). Live 5-10, -4.4u on 22u: the prices expected 6.9 wins (z -1.0) - mostly bad luck on the
#   board's biggest bets (three hockey Dogs at 2-3u) - but the replay (389 ⭐ days 2023-26, the board today's code builds,
#   the close) found the one real flaw: NO way of choosing the ⭐ picks a better bet than the board's other plays (kind-first
#   +12.0%, the biggest-then-the-edge +13.2%, the most confident read, the own read, both reads over the price, the surest,
#   the shortest price: every one inside what a random play of the day's pool does - +13.3%, 2,000 deals), so the ⭐ earns
#   no size of its own - and the lift of a ½u play to a full unit doubled the group the 11/17 sizing plan itself refused
#   to size up (the hockey favorite value play, the floor, the long dog): the ½u ⭐ on a thin day 56-43 flat, train 35-37
#   -1.9%, the lift's added half units +2.2% in train (a random ½u play does as well 659 of 2,000 times), live 1-4. FROM THE
#   11/24 PACIFIC GAMES:
#     (1) THE ⭐ IS THE BIGGEST BET, AT ITS HONEST SIZE - a ½u play that carries the ⭐ STAYS ½u (no lift to 1u; the size is
#         the engine's confidence, the ⭐ only says which play it is);
#     (2) the ⭐'s 2u (11/17: a Lock / a Dog of the Day / a play 1u+ by its own size, at +150 or shorter - best_2u_ok) STAYS:
#         the one cell of the raise up in both halves (17-6, the added units +25% train / +95% held, 4 of 4 seasons);
#     (3) THE ⭐ IS NEVER SMALLER THAN ANOTHER PLAY ON THE BOARD (the owner, 11/21): when a bigger unit play is up that the
#         ⭐ can't sit on (its read doesn't beat its price, the engine's own read fights it, the NFL Lock), there is NO ⭐
#         that day - never a star on the smaller bet (kind-first's 20 such ⭐s 8-12 -12.8%, both halves down);
#     (4) between plays the same size the bigger edge on its read still decides (on the 60 tie days no other measure - the
#         weighed read over the no-vig price, the own read, the surest, the price - beat it in both halves).
#   The board: +69.9u a year at the 11/22 rule -> +67.2u a year, the ROI +17.0% -> +17.3%, the worst stretch -23.8u ->
#   -22.1u; the 2.7u a year given up is the ½u lift's, all of it in the later half. A posted pick keeps its units (the
#   date on the pick decides). None = the 11/22 rule (1u at least, a ⭐ beside a bigger play) - the owner's switch.


def best_honest(day):
    """⭐ 11/22 FABLE: is the honest-size ⭐ on for a pick dated `day` (its Pacific game day)?"""
    return bool(BEST_HONEST_FROM and (day or "") >= BEST_HONEST_FROM)


# ═══ 12/23 - FABLE DECIDES (II) (the owner, 12/15: "Fable makes the call on what makes us the most money"; 12/22: "Wire
#   in whatever Fable finds, don't ask me"; 12/23: "its fables call"; results/studies/decisions_1223/README.md; tests
#   test_decisions_1223_*). Every call that was still listed as his, decided on the money and wired from the 12/24
#   Pacific games - each a dated switch (None = off), each size STAMPED at the post, no posted pick touched.
DECIDE_1223_FROM = "2026-12-24"
#
#   CALL 1 - ⭐ THE ⭐'s 2u NEVER SITS ON A PLAY THAT IS ½u BY ITS OWN SIZE:
STAR_OWN_1U_FROM = DECIDE_1223_FROM   # the 12/1 raise (a Lock / a Dog of the Day at +150 or shorter = 2u under the ⭐) stays
STAR_OWN_1U_MIN = 1.0                 # for a play its own sizing made 1u or more. A Dog / Lock that is ½u by its own size
#     (the thin NBA Dog of the Day - every NBA Dog is thin, its own read is the close; a play under a 12/22 size cap)
#     carries the ⭐ at its OWN size. Why: the raise on that play is 14 replay games (10-4, +12.5u on the added 21u; a
#     random same-size draw as good about 6 times in 100 - over the 5% bar; two standard errors under its win rate it
#     is a +6% bet - a ½u bet), a 4x step, in the league where the 12/22 audit found the reads show nothing this season (NBA dogs we
#     bet 9-18 where the prices expected 11.4; the kind at the Dog's gate 1-5 this season) - and the audit took two NBA
#     dog fades off / down on 12/23, so the NBA Dog that posts from here is not the dog the 10-4 was counted on. Live the
#     raise is 1-1 (Nuggets, Knicks). IF the replay is the truth this costs about 4u a year; if the NBA Dog is an
#     ordinary dog it costs nothing and takes the biggest bet of the day off a coin. THE JUDGE: the NBA Dog of the Day
#     at +150 or shorter posted from 12/24, at its own size - at 20 graded, 60%+ won = the five checks for the raise
#     again (star_half_dog_record). The hockey / football Dog at +150 or shorter is 2u by itself; nothing else moves.
#
#   CALL 2 - 🗓️ AN NBA DOG ON ITS SECOND NIGHT POSTS ONLY INSIDE 4 HOURS OF THE TIP:
NBA_2ND_NIGHT_HOLD_FROM = DECIDE_1223_FROM   # the 12/1 study: at the morning price that dog is 351 of 1,076 against 378.2
NBA_2ND_NIGHT_HOLD_H = 4                     # (-12.2% against -6.0% for every dog, two sources, placebo 69 of 2,000), the
#     close moves 0.8 points AGAINST it and at the close it is a fair dog - a top-3 minutes man sits 29.9% of second
#     nights and the word comes after 8 AM. So for this one dog waiting is the better price AND the news; 8 AM stays the
#     best post for every other moneyline (the audit's part C). What the audit added: the five second-night NBA dogs we
#     bet since 10/25 closed 2.7 points against us on average (the Trail Blazers +110 -> +150, the Nuggets +105 -> +154 -
#     the two biggest moves against any NBA dog we posted; the 22 others closed 1.8 points OUR way). The 12/15 "no hold"
#     is changed here. The rule: an NBA moneyline DOG whose own last game started inside the 29-hour clock is not a
#     board candidate until NBA_2ND_NIGHT_HOLD_H hours before its tip (the 🏀 NBA over's own window - the report is in);
#     from then it posts like any mid-day add if it still clears every rule at the price then. Nothing else waits. The
#     -1 (12/1) stays. The leg carries what the morning price was (leg["held_2nd"]) so the Monday review reads the hold
#     against it (second_night_record); the tracker's "8 AM price" tag still logs every one of these dogs - over +5% at
#     60 graded takes the hold off with the -1.
#
#   CALL 3 - 🔀 A GAME ESPN RE-LISTED WITH THE PRICES LEFT IN THEIR SLOTS TAKES NO NEW PLAY UNTIL A SECOND SOURCE HAS
#   THE SAME PRICE ON THE SAME TEAM:
RELIST_HOLD_FROM = DECIDE_1223_FROM   # option (b). Option (a), "the price follows the team first seen", is NOT wired: the
RELIST_FILE = "relist.json"           # first pairing was right in the three "STAYED" lines the log held (12/20-12/21), and
RELIST_KEEP_D = 8                     # the LAST look was right in 17 of the 21 tape jumps a rating could call - two small
RELIST_TOL = 0.04                     # samples that disagree; a guess either way puts a false price on a card. A second
RELIST_CLEAR = 0.02                   # source that names its teams settles it without a guess (sports_verify.by_team -
#     Action Network's consensus line, then BetRivers, matched by NAME whichever way round they list the game): both
#     teams' prices inside RELIST_TOL of ours and clearly not the other way round (RELIST_CLEAR) = the game is open;
#     the other way round = "ESPN has the prices on the wrong teams", loud, no play; quiet / can't tell = no play. It
#     touches about 1 neutral-site college hoops game in 15 for part of a day (4 of our 372 picks sat on one). The
#     memory is data/sports/relist.json {game id: {"at", "words"}}, written by the run that sees the re-listing
#     (relist_note - the hourly run and the live watcher's pass), kept RELIST_KEEP_D days. Never a posted pick.
#
#   CALL 4 - 🏀 THE SPREAD STACK PLAY HAS NO NIGHTLY CAP:
NCAAB_STACK_NO_CAP_FROM = DECIDE_1223_FROM   # (the 12/21 weekly's s5_stack) the place in the night's order says nothing -
NCAAB_STACK_NO_CAP = 99                      # 2nd a night 52.5%, 4th 58.0%, 9th and later 67.4% - the POOL is the bet:
NCAAB_STACK_DEEP_NTH = 7                     # 784-595 (56.9%), 56.8% / 57.0% in the halves, 6 of 6 seasons. What a cap of
NCAAB_STACK_DEEP_QUIT = (40, 0.524)          # 6 leaves out is the same bet (the 7th and later 98-67, 59.4%), and no cap is
#     +14.6u a season against +12.5u, both halves up, 6 of 6 seasons, the worst stretch SMALLER (-8.2u against -8.8u),
#     the worst night -2.1u; three quarters of the 4th-and-later plays are January and February (215-148) - waiting for
#     February gives half of it away. Live the stack is 28-19 and the stack sides we did NOT post are 14-6. The 12/22
#     audit: a night's plays are separate bets (1.03x). A deep Saturday can carry 15+ plays (the replay's deepest: 17,
#     9.5u). Every play carries its place in the night (stack_play["nth"] / the night row's "nth"). THE JUDGE: the plays
#     posted 7th or later in a night - at 40 graded under 52.4% covered the cap of 6 comes back by itself
#     (ncaab_stack_deep_quit); the play's own judge (100 graded) reads every stack play.


def star_own_1u(day):
    """⭐ (12/23) does the ⭐'s 2u need a play that is 1u+ by its own size, for a pick dated `day`?"""
    return bool(STAR_OWN_1U_FROM and (day or "") >= STAR_OWN_1U_FROM)


def star_half_dog_record(picks):
    """⭐ (12/23, call 1's judge) the NBA Dog of the Day at +150 or shorter posted for a game on / after
    STAR_OWN_1U_FROM -> (won, lost, units net). 20 graded at 60%+ won = the five checks for the ⭐'s raise again."""
    w = l_ = 0
    net = 0.0
    for p in picks or []:
        legs = p.get("legs") or []
        if p.get("kind") != "dog" or len(legs) != 1 or p.get("status") not in ("won", "lost") or not STAR_OWN_1U_FROM \
                or (p.get("date") or "") < STAR_OWN_1U_FROM or legs[0].get("league") != "nba" \
                or not DOG_MIN <= (legs[0].get("odds") or 0) <= BEST_2U_MAX_ODDS:
            continue
        u = units_for(p) or 0
        if p["status"] == "won":
            w += 1
            net += u * (_dec(legs[0]["odds"]) - 1)
        else:
            l_ += 1
            net -= u
    return w, l_, round(net, 2)


# ======================================================================================================================
# 💰 12/27 - THE PROFIT OVERHAUL (results/studies/overhaul_1227/README.md; the owner, 12/27: "The engine is starting to
# not be profitable ... run as many studies as it needs to, run through and fix the engine to where it can be profitable
# and maximize profit in units ... Just wire it in"). The live record through 12/26 (o1_live / o2_portfolio): 131-135,
# +1.3u on 227.5u since 10/25; our average bet is worth -2.9% at the no-vig close - no kind beats the close by the vig,
# so a kind is kept on what it WINS against its price with a read the replay backs at the close, and cut when it loses
# to its price with a read that shows nothing:
#   KEEPS  hockey (35-20, +12.5u, z +2.5 - its weighed read is the one read that beats the close in train, held and
#          this season), the college hoops spread stack (28-19, the one kind that also beats its close, t +2.0), the
#          altitude over (15-12; 9 of 9 seasons), the college hoops slot dog (18-14, +5.2u), NBA favorites (4-2).
#   OFF    (1) THE CORE BOARD: every FOOTBALL board side, moneyline or spread (NFL + college moneylines: 11-40-1 live, -16.1u where
#          the prices expected 19.7 wins, z -2.6; the weighed read's slope against the close this season -0.47 NFL /
#          -0.20 college, the own read 0.0 / -0.4 over three seasons) and every NBA moneyline DOG (10-22 live where the
#          prices expected 12.7; the NBA floor 6-13; the NBA dog score 4+ is 4-12 on the tracker; the weighed read's slope
#          +0.37, z 0.7). They beat the close by under a point and pay two points of vig - a coin at a price.
#          (2) THE FLOOR'S FALLBACK: a dog the floor's own rules turn away (or a dog score under 0) no longer goes up
#          "so the day has one unit play" - its replay pool is 52-63, +0.2% (a coin that pays the vig), and the thin-day
#          study (11/20) found the next side in line on a thin day a coin or a loser in every cut. THIS CHANGES THE
#          OWNER'S 11/4 "PLAYS EVERY DAY" RULE: a day with no real play posts none (the page already says so).
#   Every switch is dated from the 12/28 Pacific games (None = off); nothing posted is touched; no size was raised (no
#   kind's bigger size is backed against the close - hockey's ½u plays run 2.5 standard errors ABOVE their own replay).
#   A cut kind comes back only through the five checks on new games at a Monday review; the tracker logs every side
#   before the board drops it, so the record of each cut kind runs on.
# ======================================================================================================================
OVERHAUL_1227_FROM = "2026-12-28"
CORE_FROM = None                             # 🎯 the core board - OFF FROM THE 12/28 BOARD, before it ever ran (the owner,
#   12/27 night: "You can't just take out sports ... We're betting all these sports that I said. We're not removing
#   these sports because we've been losing. That's not okay. We need to pick winners."): football sides and NBA dogs
#   are back on the board and the early box; the fix is picking winners inside each sport, never dropping one.
#   (OVERHAUL_1227_FROM here = the core board again; CORE_ML_OFF / CORE_DOG_OFF kept for the tests and the record.)
CORE_ML_OFF = ("nfl", "ncaaf")               #    no board / early SIDE play - moneyline or spread, either side (the
#                                                 Monday / Thursday night pick was a football side too); totals stay
CORE_DOG_OFF = ("nba",)                      #    no board / early moneyline DOG (+100 or longer); favorites stay
FLOOR_FALLBACK_OFF_FROM = OVERHAUL_1227_FROM   # 💰 no forced floor play on a day with no unit play (None = the 10/29 fallback)
OPP_OUT_SURE_FROM = OVERHAUL_1227_FROM       # 🩹 the OTHER side's "out" lifts our read only when it is SURE (None = off)
OPP_OUT_SURE_LEAGUES = ("nfl",)              #    where the feed's lone "out" was measured wrong: theirs played 6 of 15
SECOND_SRC_FROM = "2026-12-29"               # 🔁 12/28 THE DEEP REBUILD: the pros have a second injury source
#   (sports_data.PRO_PAGE - a witness beside ESPN's feed). From this Pacific day, in the NBA and hockey, on a read
#   where the second source ANSWERED for the league (sd.second_source_ok), a man on the OTHER team listed out:
#     - the two sources DISAGREE (one out, the other questionable / day-to-day): he lifts nobody - the read's points
#       for him come back off and he is no reason (opp_out_soft, the 12/27 machinery);
#     - ONE source has him out and the other doesn't list him: the READ keeps his points (the feed's outs were 21 of
#       23 right in the NBA and 11 of 11 in hockey against the box scores, and hockey's read is the one that wins - a
#       page a few hours behind must not strip it), but he is no named REASON of the team across (a play still needs
#       another reason to post) and the CARD does not argue on him (opp_out_single -> the card check's unsure_out)
#       until both sources carry him or the game-day word confirms it;
#     - both have him out (or a long list / the official report): sure - as before.
#   A quiet second source changes nothing and is a named PROBLEM on the bug check (sports_verify.quiet_second).
#   The NFL keeps the stricter 12/27 rule: the feed alone is never sure. None = the NFL only, the cards as before.
SECOND_SRC_LEAGUES = ("nba", "nhl")


def core_off(c):
    """🎯 (12/27) '' or why this side is off the board from CORE_FROM: a football side (moneyline or spread, either
    side), an NBA moneyline dog. Totals, hockey, college hoops (the spread stack play too) and NBA favorites are never
    touched; a game before the date or a side with no start reads '' (the old board)."""
    mk = c.get("market", "ml")
    if not CORE_FROM or mk not in ("ml", "spread") or (pt_day(c) or "") < CORE_FROM:
        return ""
    lg = c.get("league")
    if lg in CORE_ML_OFF:
        return "football sides are off the board (12/27)"
    if mk != "ml":
        return ""
    if lg in CORE_DOG_OFF and (c.get("odds") or 0) >= 100:
        return "NBA moneyline dogs are off the board (12/27)"
    return ""


def core_board(cands, say=print):
    """🎯 (12/27) the board's rows without the sides THE CORE BOARD turns off (core_off). One log line a call."""
    out, n = [], {}
    for c in cands or []:
        why = core_off(c)
        if why:
            n[why] = n.get(why, 0) + 1
            continue
        out.append(c)
    if n and say:
        say("   🎯 the core board: " + "; ".join(f"{k} - {v} side{'s' if v != 1 else ''}" for k, v in sorted(n.items())))
    return out


def floor_fallback_off(iso):
    """💰 (12/27) is the floor's forced play - a dog the floor turns away, or a dog score under 0, posted only so the
    day has one unit play - OFF for the board of `iso`?"""
    return bool(FLOOR_FALLBACK_OFF_FROM and (iso or "") >= FLOOR_FALLBACK_OFF_FROM)


def out_is_sure(lg, g, side, row):
    """🩹 (12/27) is this man's "out" a word the read may lean on when he is on the OTHER team? Yes when he is on a
    long list (injured reserve / suspended / out for the season), when the official report has him out, or when two
    sources do. The injury feed's lone short-term "out" / "doubtful" is NOT: on our NFL cards those men played 6 of 15
    (12/26 daily S2) - each one a named reason for the pick."""
    st = str(row[2] if len(row) > 2 else "").lower()
    if any(x in st for x in sd.LONG_OUT):
        return True
    try:
        src = sd.sources_of(lg, g[side], g.get(side + "_name"), row[0])
    except Exception:                                        # noqa: BLE001 - no source book = the feed's word alone
        src = {}
    outs = [k for k, v in (src or {}).items() if sd.status_class(v) == "out"]
    return "official" in outs or len(outs) >= 2


def opp_out_soft(g, side, injuries):
    """🩹 (12/27) the men on `side`'s injury list whose short-term "out" is NOT sure (out_is_sure) - the ones the team
    across may not lean on. [] outside OPP_OUT_SURE_LEAGUES, before OPP_OUT_SURE_FROM, or with no report."""
    lg = g.get("league")
    day = pt_day(g) or ""
    strict = bool(OPP_OUT_SURE_FROM and lg in OPP_OUT_SURE_LEAGUES and day >= OPP_OUT_SURE_FROM)
    if not strict and not (SECOND_SRC_FROM and OPP_OUT_SURE_FROM and lg in SECOND_SRC_LEAGUES and day >= SECOND_SRC_FROM
                           and sd.second_source_ok(lg)):    # 🔁 12/28: the NBA / hockey, when the second source answered
        return []
    inj = (injuries or {}).get(lg)
    if not inj:
        return []
    rows = [r for r in sd.team_injuries(inj, g[side], g.get(side + "_name")) if not out_is_sure(lg, g, side, r)]
    if not strict:                                           # 🔁 12/28: the NBA / hockey - only a man the sources
        rows = [r for r in rows if _src_split(lg, g, side, r)]   # DISAGREE on comes off the read
    return [r[0] for r in rows]


def _src_split(lg, g, side, row):
    """Do two sources disagree on this man (one out, one questionable / day-to-day)?"""
    try:
        return bool(sd.said_as(lg, g[side], g.get(side + "_name"), row[0], row[2])["conflict"])
    except Exception:                                        # noqa: BLE001 - can't tell = no
        return False


def opp_out_single(g, side, injuries):
    """🔁 (12/28) the men on `side`'s list - NBA / hockey, the second source answered - whose short-term "out" ONE
    source carries and the other does not list: the read keeps them, the CARD of the team across does not argue on
    them until both sources do (or game day confirms). [] elsewhere / before SECOND_SRC_FROM / a quiet second source."""
    lg = g.get("league")
    if not (SECOND_SRC_FROM and lg in SECOND_SRC_LEAGUES and (pt_day(g) or "") >= SECOND_SRC_FROM and sd.second_source_ok(lg)):
        return []
    inj = (injuries or {}).get(lg)
    if not inj:
        return []
    return [r[0] for r in sd.team_injuries(inj, g[side], g.get(side + "_name"))
            if not out_is_sure(lg, g, side, r) and not _src_split(lg, g, side, r)]


def sure_injuries(injuries, g, side, soft):
    """🩹 (12/27) the injury report with `side`'s unsure men (names in `soft`) taken off - what the team ACROSS may
    read. A copy: the report itself is never changed."""
    lg = g.get("league")
    inj = (injuries or {}).get(lg)
    if not inj or not soft:
        return injuries
    rows = sd._team_rows(inj, g[side], g.get(side + "_name"))
    drop = {sd._plain(n_) for n_ in soft}
    new = dict(inj)
    for k, v in inj.items():
        if v is rows:
            new[k] = [r for r in rows if sd._plain(r[0]) not in drop]
    return {**injuries, lg: new}


def second_night_opens(c):
    """🗓️ (12/23, call 2) when an NBA moneyline DOG on its second night becomes a board candidate (its tip minus
    NBA_2ND_NIGHT_HOLD_H hours) - None for every other side (a favorite, a spread, another league, a rested / unread
    team, a game before NBA_2ND_NIGHT_HOLD_FROM)."""
    if not NBA_2ND_NIGHT_HOLD_FROM or c.get("league") != "nba" or c.get("market", "ml") != "ml" \
            or (c.get("odds") or 0) < 100 or c.get("second_night") is not True:
        return None
    if (pt_day(c) or "") < NBA_2ND_NIGHT_HOLD_FROM:
        return None
    try:
        return _start(c) - timedelta(hours=NBA_2ND_NIGHT_HOLD_H)
    except (KeyError, TypeError, ValueError):
        return None


def second_night_hold(cands, now, model=None, say=print):
    """🗓️ (12/23, call 2) the board's rows without the NBA dogs still waiting for their second-night report. A held
    dog's morning price is remembered (model["second_night_seen"] = {"<game>|<side>": {"odds", "at"}}, first sight
    only) and rides on the row once it opens (c["held_2nd"]) - a fact for the review, never read by a rule."""
    seen = model.setdefault("second_night_seen", {}) if isinstance(model, dict) else {}
    out = []
    for c in cands or []:
        t = None if core_off(c) else second_night_opens(c)   # 🎯 12/27 daily: a dog THE CORE BOARD drops on the next line
        #   is not "waiting for its report" - no "not a board play until 11:00 AM" line about a side that never will be
        #   one, no morning price remembered (the hold reads NBA dogs only, so under the core it has nobody to hold)
        key = f"{c.get('game_id')}|{c.get('side')}"
        if t is None:
            out.append(c)
            continue
        if now < t:
            if key not in seen:
                seen[key] = {"odds": c.get("odds"), "at": now.strftime("%Y-%m-%dT%H:%MZ")}
                if say:
                    say(f"   🗓️ second night: {c.get('team')} {c.get('odds'):+d} waits for its report - not a board play until "
                        f"{t.astimezone(PT).strftime('%-I:%M %p')} PT ({NBA_2ND_NIGHT_HOLD_H} hours before the tip)")
            continue
        if key in seen and not c.get("held_2nd"):
            c["held_2nd"] = dict(seen[key])
        out.append(c)
    if isinstance(model, dict) and seen:                     # (kept a week - a game long gone is no memory)
        old = (now - timedelta(days=7)).strftime("%Y-%m-%dT%H:%MZ")
        for k in [k for k, v in seen.items() if str((v or {}).get("at") or "") < old]:
            del seen[k]
    return out


def second_night_record(picks):
    """🗓️ (12/23, call 2's read) the NBA dogs that posted AFTER the hold -> (won, lost, units net, the average points
    of win chance the post price sat UNDER the morning price - plus = waiting got the better number)."""
    w = l_ = 0
    net, gain, n = 0.0, 0.0, 0
    for p in picks or []:
        leg = (p.get("legs") or [{}])[0]
        h = leg.get("held_2nd")
        if not h or len(p.get("legs") or []) != 1:
            continue
        try:
            gain += 100 * (1 / _dec(h["odds"]) - 1 / _dec(leg["odds"]))
            n += 1
        except (KeyError, TypeError, ValueError, ZeroDivisionError):
            pass
        if p.get("status") in ("won", "lost"):
            u = units_for(p) or 0
            w += p["status"] == "won"
            l_ += p["status"] == "lost"
            net += u * (_dec(leg["odds"]) - 1) if p["status"] == "won" else -u
    return w, l_, round(net, 2), round(gain / n, 2) if n else 0.0


def relist_note(now, store=None, say=print):
    """🔀 (12/23, call 3) remember every game THIS run saw ESPN re-list with the prices left in their slots
    (sd.RELISTED "stayed") -> the memory ({game id: {"at", "words"}}; data/sports/relist.json unless a dict is passed).
    Old entries (RELIST_KEEP_D days) are dropped. Never raises."""
    try:
        mem = store if store is not None else _load(RELIST_FILE, {})
        if not isinstance(mem, dict):
            mem = {}
        stamp = now.strftime("%Y-%m-%dT%H:%MZ")
        old = (now - timedelta(days=RELIST_KEEP_D)).strftime("%Y-%m-%dT%H:%MZ")
        changed = False
        for gid, how, words in list(getattr(sd, "RELISTED", []) or []):
            if how == "stayed" and gid and (mem.get(gid) or {}).get("words") != str(words)[:300]:
                mem[gid] = {"at": stamp, "words": str(words)[:300]}
                changed = True
        for k in [k for k, v in mem.items() if str((v or {}).get("at") or "") < old]:
            del mem[k]
            changed = True
        if changed and store is None:
            _save(RELIST_FILE, mem)
        return mem
    except Exception as e:                                   # noqa: BLE001 - the memory never stops a run
        if say:
            say(f"re-listed games: the memory could not be written ({str(e)[:80]})")
        return store if store is not None else {}


def relist_check(g, games=None, now=None, lookup=None):
    """🔀 (12/23, call 3) does a second source have OUR prices on OUR teams for this game? -> (how, words): "ok" (both
    teams inside RELIST_TOL of ours, and clearly not the other way round), "wrong" (the second source has them the
    other way round - ESPN's listing has the prices on the wrong teams), "differs" (neither fits), "quiet" (no second
    source lists the two teams / no price to compare). lookup(g) -> {"home", "away", "src"} (tests); else
    sports_verify.by_team."""
    try:
        if lookup is not None:
            sec = lookup(g)
        else:
            import sports_verify
            sec = sports_verify.by_team(g.get("league"), g, games, now)
    except Exception:                                        # noqa: BLE001 - quiet = nothing confirmed
        sec = None
    if not sec:
        return "quiet", "no second source lists these two teams"
    am = [sd.parse_american(x) for x in (g.get("ml_home"), g.get("ml_away"), sec.get("home"), sec.get("away"))]
    if None in am:
        return "quiet", "no price to compare"
    ph, pa, sh_, sa_ = (sd.implied(x) for x in am)
    straight, cross = abs(ph - sh_) + abs(pa - sa_), abs(ph - sa_) + abs(pa - sh_)
    src = sec.get("src") or "the second source"
    said = f"{g.get('home_name')} {am[0]:+d} / {g.get('away_name')} {am[1]:+d} here, {am[2]:+d} / {am[3]:+d} at {src}"
    if abs(ph - sh_) <= RELIST_TOL and abs(pa - sa_) <= RELIST_TOL and straight + RELIST_CLEAR < cross:
        return "ok", said
    if abs(ph - sa_) <= RELIST_TOL and abs(pa - sh_) <= RELIST_TOL and cross + RELIST_CLEAR < straight:
        return "wrong", said
    return "differs", said


def relist_hold(cands, games, now, store=None, lookup=None, seen=None, say=print):
    """🔀 (12/23, call 3) the rows without the games ESPN re-listed with the prices left in their slots - unless a
    second source has the same prices on the same teams (relist_check "ok": the row stays and carries relist_ok). Both
    sides, every market of the game. store = the memory (None = data/sports/relist.json); seen = this run's answers
    ({game id: (how, words)}), shared between calls so one game is looked up and said once."""
    if not RELIST_HOLD_FROM or not cands:
        return list(cands or [])
    try:
        mem = store if store is not None else _load(RELIST_FILE, {})
    except Exception:                                        # noqa: BLE001
        mem = {}
    if not mem:
        return list(cands)
    seen = seen if seen is not None else {}
    out = []
    for c in cands:
        gid = c.get("game_id")
        if gid not in mem or (pt_day(c) or "") < RELIST_HOLD_FROM:
            out.append(c)
            continue
        if gid not in seen:
            seen[gid] = relist_check((games or {}).get(gid) or {}, games, now, lookup)
            how, words = seen[gid]
            if say:
                say("   🔀 re-listed game " + {
                    "ok": f"is open again - a second source has the same prices on the same teams ({words})",
                    "wrong": f"HELD - ESPN HAS THE PRICES ON THE WRONG TEAMS ({words}); no new play on it",
                    "differs": f"held - the second source's prices fit neither way round ({words}); no new play on it",
                    "quiet": f"held - {words}; no new play until one confirms the price by team"}[how]
                    + f" [{gid}: {str((mem.get(gid) or {}).get('words') or '')[:160]}]")
        if seen[gid][0] == "ok":
            c["relist_ok"] = True
            out.append(c)
    return out


def ncaab_stack_deep_record(picks, early=None):
    """🏀 (12/23, call 4's judge) the stack plays posted NCAAB_STACK_DEEP_NTH-th or later in their night - the board's
    (stack_play["nth"]) and the night-before rows' ("nth") -> (covered, lost)."""
    w = l_ = 0
    for p in picks or []:
        if (p.get("stack_play") or {}).get("nth", 0) >= NCAAB_STACK_DEEP_NTH and p.get("status") in ("won", "lost"):
            w += p["status"] == "won"
            l_ += p["status"] == "lost"
    for r in early or []:
        if r.get("spot") == "stack_night" and (r.get("nth") or 0) >= NCAAB_STACK_DEEP_NTH and r.get("result") in ("won", "lost"):
            w += r["result"] == "won"
            l_ += r["result"] == "lost"
    return w, l_


def ncaab_stack_deep_quit(picks, early=None):
    """Call 4's judge: NCAAB_STACK_DEEP_QUIT[0]+ graded plays posted 7th or later in a night and under
    NCAAB_STACK_DEEP_QUIT[1] covered = the cap of 6 again."""
    w, l_ = ncaab_stack_deep_record(picks, early)
    return w + l_ >= NCAAB_STACK_DEEP_QUIT[0] and w / (w + l_) < NCAAB_STACK_DEEP_QUIT[1]


def best_bigger(picks, iso, best):
    """⭐ (11/22 FABLE - the owner, 11/21: the best pick is never the smaller bet) the open unit play on today's board that
    carries MORE units than the ⭐ would on `best` (its 2u stamp in), or None."""
    u = units_for(best)
    big = None
    for p in picks:
        if p is best or p.get("date") != iso or p.get("status") != "open" or p.get("lean") \
                or p.get("kind") not in ("lock", "dog", "solo", "night", "play") or len(p.get("legs") or []) != 1:
            continue
        pu = units_for(p) or 0
        if pu > u + 1e-9 and (big is None or pu > (units_for(big) or 0)):
            big = p
    return big


def best_pool(picks, iso):
    """Today's unit plays that can carry the ⭐: open, one leg, units on it, -150..+350, never a lean, never a side the
    engine's own read is fighting."""
    out = []
    for p in picks:
        if p.get("date") != iso or p.get("status") != "open" or p.get("lean") or p.get("kind") not in ("lock", "dog", "solo", "night", "play"):
            continue
        legs = p.get("legs") or []
        if len(legs) != 1 or not (_units_base(p) or 0) > 0:
            continue
        l = legs[0]
        if not MAX_FAV <= (l.get("odds") or 0) <= DAILY_DOG_MAX or fighting(l):
            continue
        if iso >= BEST_OVER_FROM and not beats_price(l):     # (11/5: never a full unit on a price its read doesn't beat)
            continue
        if p.get("stack_play"):                              # (11/11: the ½u college hoops spread play rides the stack,
            continue                                         #  never a read over its price - it never carries the ⭐)
        if p.get("kind") == "lock" and nfl_lock_half(l):     # (🏈 11/16: the NFL Lock is the replay's losing Lock at 1u -
            continue                                         #  ½u, never the ⭐'s full unit - LOCK_NFL_HALF_FROM)
        out.append(p)
    return out


def mark_best(picks, iso):
    """⭐ ENGINE'S BEST PICK (the owner, 11/4): the day's best unit play by best_rank gets pk["best"] = True (units_for
    raises it to BEST_MIN_UNITS at least). Once a day - a pick already carrying the star keeps it. Returns the pick or
    None (no unit play today - post_board's forced best side then)."""
    if iso < BEST_FROM:
        return None
    have = next((p for p in picks if p.get("date") == iso and p.get("best")), None)
    if have:
        return have
    pool = best_pool(picks, iso)
    if not pool:
        return None
    best = min(pool, key=best_rank)
    best["best"] = True
    if best_2u_ok(best):                                     # 💰 11/17 MAX PROFIT: the ⭐ on a Lock / a Dog of the Day / a play
        best["best_2u"] = True                               # 1u+ by its own size, at +150 or shorter, is 2u - stamped
    if best_honest(iso):                                     # ⭐ 11/22 FABLE: never the smaller bet - a bigger unit play
        big = best_bigger(picks, iso, best)                  # on the board the ⭐ can't sit on = no ⭐ today
        if big is not None:
            best.pop("best", None)
            best.pop("best_2u", None)
            print(f"   ⭐ no best pick today - the board's biggest play ({big['legs'][0].get('team')} {big['legs'][0].get('odds')}, "
                  f"{units_for(big):g}u) can't carry the ⭐ and the ⭐ is never the smaller bet")
            return None
    best_closer(best)
    return best


BEST_SAYS = ["⭐ The engine's best pick today - a full unit on it.", "⭐ Our best pick on the whole slate, so it gets a full unit.",
             "⭐ Best play on the board today - full unit on it, tap in.", "⭐ Out of everything today, this is the one - a full unit."]
_HALF_SAID = ("half a unit", "half-unit", "half unit")


def best_closer(pk):
    """⭐ 11/4 AUDIT: the card is written before the star goes on, so a ½u floor / value play raised to 1u kept a bottom
    line that said "Half a unit, no more" (the 11/5 dry run: the Ducks +154 ⭐ at 1u). The sentence that names the half
    unit comes off and the ⭐ line takes its place - the rest of the bottom line (the facts) stays."""
    import re
    u = units_for(pk)
    for leg in (pk.get("legs") or [])[:1]:
        bd = leg.get("breakdown")
        if not bd or u < 1:
            continue
        for i in range(len(bd) - 1, -1, -1):
            line = str(bd[i])
            if "Bottom line" not in line:
                continue
            parts = re.split(r"(?<=[.!])\s+", line)
            keep = [s for s in parts if not any(h in s.lower() for h in _HALF_SAID)]
            if len(keep) != len(parts):
                say = BEST_SAYS[sum(map(ord, str(leg.get("team") or ""))) % len(BEST_SAYS)]
                bd[i] = " ".join(keep + [say if u < 2 else say.replace("a full unit", f"{u:g} units").replace("full unit", f"{u:g} units")])
            break


def forced_best(cands, used, iso=None):
    """⭐ The forced best pick on a day with NO unit play (the owner, 11/4: "every day"): the surest moneyline side by the
    whole read (rank_p) the engine's own read isn't fighting - -150..+350, never a trap, never waiting on news, never a
    game we're already on. None = nothing to post."""
    pool = [c for c in cands if c.get("market") == "ml" and MAX_FAV <= c.get("odds", 0) <= DAILY_DOG_MAX
            and not c.get("trap") and not c.get("waiting") and not c.get("hurt") and c["game_id"] not in used and not fighting(c)
            and not ((iso or "") >= BEST_OVER_FROM and not beats_price(c))]   # (11/5: the read beats the price, or no ⭐)
    if not pool:
        return None
    return max(pool, key=lambda c: (round(rank_p(c), 3), c["edge"]))


AUDIT_1222_FROM = "2026-12-23"   # 🧾 12/22 - THE FULL ENGINE AUDIT (the owner, 12/22: "Engine been getting killed and draining
#   units. We need Fable to do a full audit, run as many studies and analysis on all angles, and we have to do better and
#   be more sharp" / "Wire in whatever Fable finds, don't ask me"; results/studies/audit_1222/ README + A_record / B_reads /
#   C_market; SPORTS_FINDINGS "12/22 - FULL AUDIT"). WHAT WAS WRONG: since 10/25 the engine is 123-129, +0.2u on 219u
#   (December -8.8u); hockey is +13.0u and its weighed read is the one sharp read on the board (slope 1.0 in train, held
#   and this season); everything else won exactly what its prices said (88 wins against 87.8 expected) and paid the vig.
#   The board beat the close by half a point - under the 2 points of vig a bet pays. Every switch below is dated (a game
#   on / after its Pacific day), None = off (the rule before), each size STAMPED at the post - a posted pick keeps its
#   units, nothing posted is touched.
#
#   THE SIZE CAPS (pk["cap_1222"] = {"u", "why"}, stamped by mark_audit_1222 / mark_solo_price; units_for reads it):
OWN_GAP_CAP_FROM = AUDIT_1222_FROM   # (1) A PLAY THE RAW OWN READ LOVES IS ½u. A board moneyline whose OWN read sits
OWN_GAP_CAP = 0.06                   #     6c+ on the dollar over its price (leg edge_own) went 4-22-1, -16.2u on 27u live
OWN_GAP_CAP_UNITS = 0.5              #     (the prices expected 10.0 wins, z -2.45; from 11/13: 0-7-1) while the plays whose
#     own read sat UNDER the price went 58-47, +17.5u. Not found here - the fourth look at one fact: the 11/12 calibration
#     ("the ratings read's gap to the close knows nothing"), the 11/17 sizing study (the ½u plays the raw read loves held
#     out -5.8%), the Lock's big-gap rule (10/30), and part B's s1 (the raw read's slope against the close is 0.00 in
#     every league; live picks 8+ points over 3-14). The home dog leak is the same bets (home dogs with the own read 6c+
#     over 2-13, -10.5u; the other home dogs 11-12, +4.3u). A CAP, not a block: the play still posts on its own gate.
#     Its record: audit_cap_record(picks, "own") - read at 40 graded; the capped plays at or over their prices' expected
#     wins = the five checks for the size back.
LONG_DOG_CAP_FROM = AUDIT_1222_FROM  # (2) NOTHING AT +200 OR LONGER ABOVE ½u. Live 1-19, -13.3u on 15u (expected 5.6,
LONG_DOG_CAP_ODDS = 200              #     z -2.3). It BEAT the close (+1.40 points) - so by the test it is luck, and it is
LONG_DOG_CAP_UNITS = 0.5             #     NOT cut: but the replay's "+60.8%" for the band is 2.8 standard errors from what
LONG_DOG_CAP_JUDGE = 40              #     happened and no size may stand on it. 13 of the 20 were kinds since paused; what
#     still posts past +200 above ½u is the college hoops slot dog at 1u (1-3), the college football Dog past +150 (1u)
#     and a 2u 💎 max play at any dog price. ½u until LONG_DOG_CAP_JUDGE live bets at +200..+350 are graded
#     (audit_cap_record(picks, "long")); the Monday review reads it.
SOLO_PRICE_CAP_FROM = AUDIT_1222_FROM   # (3) A PRICE NO SECOND SOURCE LISTS IS 1u AT MOST. The second look (sports_verify)
SOLO_PRICE_CAP_UNITS = 1.0              #     found no listing for the game on 15 of 131 posts (C Michigan +136 went up 2u on
#     one book's number, 12/5); with the 6 a second source priced differently they went 10-11, -1.0u. Stamped in
#     rule_check right after the second look, only when that source ANSWERED for the league (a quiet source caps nothing).
#
#   THE PAUSE:
NCAAB_GAP_OFF_FROM = AUDIT_1222_FROM    # ⏸️ THE 🔍 COLLEGE HOOPS GAP PLAY IS PAUSED (its football twin has been since 11/13).
#     Live 0-3, -5.0u, all home dogs; its own replay on the board today's code builds is 14-17, +0.4% (the +22.6% it was
#     wired on was the 2018-25 close with walk-forward ratings); it is the purest "own read far over the price" bet on the
#     board (leak 1) and the efficiency read's gap to the close has not shown up this season (college hoops own read's
#     slope +0.76 train / +0.13 held / -0.17 now). A dog it would have posted still goes up through the dog slot when the
#     dog READ likes it (the ratings are +2 / +4 of that read - a weight in a sum). None = on again; its judge-at-50
#     record stands where it is.
#
#   THE WEIGHTS THAT COME OFF (part B - every dog-score part against the close on 51,792 replay sides, train / held /
#   this season; each only ever LOWERED a dog's read, so taking it off lets no fade go):
NBA_OFF15_OFF_FROM = AUDIT_1222_FROM    # 🏀 THE NBA DOG "OFF A 15+ WIN" -2 IS OFF: 179-250 where the close expected 158.0
#     (z +2.1 THE WRONG WAY); judged noise on train alone, then z -3.6 on the seasons it never saw; this season 22-14.
NBA_DRIFT_SOFT_FROM = AUDIT_1222_FROM   # 🏀 THE NBA "MONEY RAN AWAY" -4 IS -1: the biggest weight on the NBA board fires on
NBA_DRIFT_PTS_1222 = 1                  #     45% of NBA dogs and is noise at the close (494-929 where the close expected
#     494.6; train / held / now z -0.2 / +0.6 / -0.5); with two -2s it kept 79-100 (+23.9%, 4 of 4 seasons) under the NBA
#     floor's gate and the cap bound DOWN on 31% of NBA dogs. NOT off: live it reads the open -> 8 AM move, the replay
#     the open -> close - a rig that cannot see what the weight sees does not clear a cut. -1 with a judge: tracker tag
#     "NBA dog the money left 2+ since the open, the 8 AM price (the -1's judge)" at 60 graded - over +5% = off,
#     -15% or worse = the five checks for more. Hockey, the NFL and college football keep the -4 (hockey's holds live:
#     31-68).
NHL_HOT_DOG_OFF_FROM = AUDIT_1222_FROM  # 🏒 THE HOT HOCKEY DOG -2 IS OFF: 148-215 where the close expected 149.3 on the
#     replay (dir z +0.1; held -0.7, now -0.6) and its own live tracker tag is 15-10, +31.6% - a fade that is winning.
#     Three sources agree it is not a fade. The tag keeps logging (sports_leads).
NCAAF_STYLE_OFF_FROM = AUDIT_1222_FROM  # 🏈 COLLEGE FOOTBALL'S "CONSERVATIVE / FAST COACH" -2 IS OFF: 53-55 where the close
#     expected 39.7 (z -2.7 the wrong way; train -2.4, unseen -1.5). The season is over - it is off for the bowls left
#     and next season's file.
#
#   ONE PLAY A SIDE READS THE EARLY BOX:
EARLY_ONE_SIDE_FROM = AUDIT_1222_FROM   # the 11/18 rule ("never the same bet twice") stopped at the board: a Lock / Dog /
#     value play could still double a side we already held as an early play (four doubled game-sides, -3.2u on 6u). From
#     this day a game we are in early takes no board pick of any kind (the Monday / Thursday night football pick keeps
#     its own rule - every game those nights gets its pick). This also keeps the 8 AM board off a stack play posted the
#     night before (sports_early.stack_night).
#
#   STAYS, ON PURPOSE (the audit asked and the answer was no): every gate (no band just under one clears both halves, a
#   placebo and this season); hockey's sizes; the stack play's gate, cap and sizes (the one kind with 40+ bets that wins
#   AND beats the close - its change is WHEN it posts, sports_early.stack_night); 8 AM for every moneyline (dogs lengthen
#   overnight and shorten after 8 AM - the board bets the bottom of the U); no "the market moved against it" filter
#   (live 20-37, the replay's 1,120 picks run the other way). TRACKER ONLY (sports_leads.audit_1222_tags): the hockey
#   Lock-grade ROAD favorite (-12.7% on 98, down in all three periods - no placebo behind it), the gated hockey dog by its
#   UNCAPPED study stack (9+ 63-41 against 116-121 under it - in sample, this season 5-7), the NFL dog facing a 65%+ team
#   (58-164 against 76.8), the sub-.400 dog at a 65%+ team, the football favorite the money left 3+ points.


def _on_1222(frm, c):
    """Is this side / leg's Pacific game day on / after a 12/22 audit switch (None = off; no start = the old rule)?"""
    return bool(frm and (pt_day(c) or "") >= frm)


def nba_off15_off(c):
    """🏀 (12/22 audit) the NBA dog's "off a 15+ win" -2 is off for this game?"""
    return _on_1222(NBA_OFF15_OFF_FROM, c)


def nba_drift_pts(c):
    """🏀 The points an NBA dog loses when the money ran 2+ points away since the open: NBA_DRIFT_PTS_1222 from
    NBA_DRIFT_SOFT_FROM (the 12/22 audit), 4 before."""
    return NBA_DRIFT_PTS_1222 if _on_1222(NBA_DRIFT_SOFT_FROM, c) else 4


def nhl_hot_dog_off(c):
    """🏒 (12/22 audit) the hot hockey dog's -2 is off for this game?"""
    return _on_1222(NHL_HOT_DOG_OFF_FROM, c)


def ncaaf_style_off(c):
    """🏈 (12/22 audit) the college coaching-style -2 is off for this game?"""
    return _on_1222(NCAAF_STYLE_OFF_FROM, c)


def early_one_side(iso):
    """🧾 (12/22 audit) does the one-play-a-side rule read the early box on this Pacific day?"""
    return bool(EARLY_ONE_SIDE_FROM and (iso or "") >= EARLY_ONE_SIDE_FROM)


def audit_cap(pk):
    """🧾 The 12/22 audit's size cap STAMPED on a pick when it posted (pk["cap_1222"]["u"]) - None without one. A stamp
    on a lean, a parlay or the owner's own post is ignored."""
    c = pk.get("cap_1222")
    if not isinstance(c, dict) or pk.get("lean") or pk.get("kind") in PARLAY_KINDS or pk.get("owner_post"):
        return None
    try:
        u = float(c.get("u"))
    except (TypeError, ValueError):
        return None
    return u if u > 0 else None


def audit_cap_why(leg, iso):
    """Every cap the 12/22 audit puts on a NEW moneyline leg for this Pacific day -> [(cap units, tag, words)]: "own"
    (the raw own read OWN_GAP_CAP+ over the price), "long" (a dog at +LONG_DOG_CAP_ODDS or longer). [] = none."""
    if leg.get("market", "ml") != "ml":
        return []
    out = []
    if OWN_GAP_CAP_FROM and (iso or "") >= OWN_GAP_CAP_FROM and (leg.get("edge_own") or 0) >= OWN_GAP_CAP - 1e-9:
        out.append((OWN_GAP_CAP_UNITS, "own", f"the raw own read {OWN_GAP_CAP:.0%}+ over the price - never above "
                                               f"{OWN_GAP_CAP_UNITS:g}u"))
    if LONG_DOG_CAP_FROM and (iso or "") >= LONG_DOG_CAP_FROM and (leg.get("odds") or 0) >= LONG_DOG_CAP_ODDS:
        out.append((LONG_DOG_CAP_UNITS, "long", f"a dog at +{LONG_DOG_CAP_ODDS} or longer - never above "
                                                 f"{LONG_DOG_CAP_UNITS:g}u"))
    return out


def mark_audit_1222(new, iso):
    """🧾 (12/22 audit) stamp the size caps on the unit picks posted in THIS run (single-leg, open, never a lean, never
    the owner's own post, never a pick already up). Returns the picks whose size the stamp really lowered."""
    out = []
    for pk in new or []:
        legs = pk.get("legs") or []
        if pk.get("lean") or pk.get("status") != "open" or len(legs) != 1 or pk.get("owner_post") \
                or pk.get("units_posted") is not None or pk.get("kind") in PARLAY_KINDS or pk.get("cap_1222"):
            continue
        hits = audit_cap_why(legs[0], pk.get("date") or iso)
        if not hits:
            continue
        before = units_for(pk)
        low = min(hits, key=lambda x: x[0])
        pk["cap_1222"] = {"u": low[0], "why": low[2], "tags": sorted(t for _, t, _ in hits), "was": before}
        if before and before > low[0]:
            out.append(pk)
    return out


def mark_solo_price(pk, leg, res, rows=None):
    """🧾 (12/22 audit) a pick posted THIS run whose game NO second source lists is 1u at most: stamps cap_1222 (keeps a
    smaller cap already on it). Only when the second source answered for the league (`rows`: this run's reads - a quiet
    source caps nothing) and the answer was "no second source lists this game". True when the stamp lowered the size."""
    if not SOLO_PRICE_CAP_FROM or (pk.get("date") or "") < SOLO_PRICE_CAP_FROM or not isinstance(res, dict) \
            or res.get("ok") is not None or not str(res.get("why") or "").startswith("no second source lists this game"):
        return False
    if pk.get("lean") or pk.get("owner_post") or pk.get("units_posted") is not None or pk.get("kind") in PARLAY_KINDS:
        return False
    if rows is not None and not rows.get(leg.get("league")):
        return False
    before = units_for(pk)
    cur = pk.get("cap_1222") if isinstance(pk.get("cap_1222"), dict) else None
    if cur and (cur.get("u") or 99) <= SOLO_PRICE_CAP_UNITS:
        cur["tags"] = sorted(set(cur.get("tags") or []) | {"solo"})
        return False
    pk["cap_1222"] = {"u": SOLO_PRICE_CAP_UNITS, "why": "no second source lists this game - never above "
                                                        f"{SOLO_PRICE_CAP_UNITS:g}u", "tags": ["solo"], "was": before}
    return bool(before and before > SOLO_PRICE_CAP_UNITS)


def audit_cap_record(picks, tag):
    """The capped plays' own record (graded, pushes out) -> {"won", "lost", "units"} for one cap tag ("own" / "long" /
    "solo") - the judge the Monday review reads (LONG_DOG_CAP_JUDGE graded for "long")."""
    w = l_ = 0
    net = 0.0
    for p in picks or []:
        c = p.get("cap_1222")
        if not isinstance(c, dict) or tag not in (c.get("tags") or []) or p.get("status") not in ("won", "lost") or not p.get("legs"):
            continue
        u = units_for(p) or 0
        if p["status"] == "won":
            w, net = w + 1, net + u * (_dec(p["legs"][0]["odds"]) - 1)
        else:
            l_, net = l_ + 1, net - u
    return {"won": w, "lost": l_, "units": round(net, 2)}


def dog_stack_raw(c):
    """The study angles' sum on a dog BEFORE STUDY_CAP (dog_score = the own read + this, capped at ±STUDY_CAP) - for the
    tracker only (12/22 audit, part B s6: the cap hides a dose among the gated hockey dogs - a LEAD). None unread."""
    try:
        base, sc = dog_score_parts(c)
        return round(sc - base, 2)
    except Exception:                                        # noqa: BLE001 - a tracker read never breaks the board
        return None


def units_for(pk):
    """How many units a pick gets - the ENGINE decides, by its edge (the sizing study). A lean or a parlay: 0 (the
    picks in a parlay carry their own - leg_units). ⭐ The engine's best pick (11/4) carries BEST_MIN_UNITS at least - till
    BEST_HONEST_FROM (11/24): from there its own size, 2u when stamped best_2u (best_min_units)."""
    u = _units_base(pk)
    m = best_min_units(pk)                                   # (💰 11/17: 2u on a ⭐ stamped best_2u at the post, else 1u)
    graded = pk.get("units") is not None and pk.get("status") in ("won", "lost", "push", "void")
    if pk.get("best") and not pk.get("lean") and (pk.get("date") or "") >= BEST_FROM and u and u < m and not graded:
        u = m                                                # (a graded pick keeps the units it was graded at)
    cap = audit_cap(pk)                                      # 🧾 12/22 FULL AUDIT: a size cap STAMPED at the post (the raw
    if cap is not None and u and u > cap and not graded \
            and not (pk.get("units_posted") is not None and (pk.get("date") or "") >= KEEP_UNITS_FROM):   # own read 6c+ over
        return cap                                           #    the price / a dog at +200 or longer: ½u; a price no second
    return u                                                 #    source lists: 1u) - the ⭐ never raises past it


def _units_base(pk):
    """units_for without the ⭐ raise - the unit system's own size, under the 12/22 audit's cap when one was stamped at
    the post (so the ⭐'s size rules read the size the play really carries)."""
    u = _units_uncapped(pk)
    cap = audit_cap(pk)
    if cap is not None and u and u > cap and not (pk.get("units") is not None and pk.get("status") in ("won", "lost", "push", "void")) \
            and not (pk.get("units_posted") is not None and (pk.get("date") or "") >= KEEP_UNITS_FROM):
        return cap
    return u


def _units_uncapped(pk):
    """The unit system's own size before any stamped cap."""
    kind, legs = pk.get("kind"), pk.get("legs") or []
    if kind in PARLAY_KINDS or not legs:
        return 0
    if pk.get("units") is not None and pk.get("status") in ("won", "lost", "push", "void"):
        return pk["units"]                                   # graded: the units it was graded at, forever (10/1 audit)
    if pk.get("owner_post") and pk.get("units") is not None:
        return pk["units"]                                   # (10/22: a pick the owner posted by hand keeps HIS units -
        #                                                      the Sharks at his 1u came out 3.5u once it became the Dog)
    if pk.get("units_posted") is not None and (pk.get("date") or "") >= KEEP_UNITS_FROM:
        return pk["units_posted"]                            # (11/11: the Dog upgrade - both picks keep the units they
        #                                                      were posted at, never re-sized hours after people bet them)
    if kind in ("solo", "night") and (pk.get("date") or "") >= SIZING_1031_FROM and not pk.get("lean"):
        return solo_units_1031(pk)                           # 💰 10/30 SIZING: a one-game day's / a night game's unit
        #                                                      pick - never Kelly on the read again (it put 3-5u on the
        #                                                      big-edge reads, the worst ones)
    if kind == "solo" and (pk.get("date") or "") >= SOLO_UNITS_FROM and not (pk.get("lean") and lean_off(pk.get("date"))):   # (🚫 12/25
        #   lean sweep: a one-game pick FLAGGED a lean got ½u here whatever its flag said - so it was never a "no-units
        #   lean" and nothing stripped it; from the 12/25 games it carries none) (the owner, 10/1: "on a one-game day we always
        t_ = pick_tier({**pk, "lean": False})                #  put units on" - a Lock or a value play, never a lean)
        u_ = _sized("lock" if t_ == "lock" else "value", legs[0]) or 0.5
        return 0.5 if (pk.get("date") or "") >= THIN_FROM and thin_edge(legs[0]) else u_   # (10/2 audit: a small edge
        #                                                                                   is a small bet here too)
    if pk.get("lean") and (pk.get("date") or "") >= THIN_FROM:
        return 0                                             # (the owner, 10/1 later: "the only thing that doesn't get
        #                                                      units is leans" - a lean we like is still just a lean)
    if pk.get("lean"):
        u = pk.get("lean_units") or 0                        # a lean: none - or ½u on a lean we like (the owner, 10/1)
        return u if u and ((pk.get("date") or "9999") < MONEY_CHECK_FROM or beats_price(legs[0])) else 0   # (the money check)
    t = "value" if kind == "dog" else pick_tier(pk)
    if kind == "lock" and legs[0].get("near_price"):        # the always-a-Lock backup (the owner, 10/1): ½u floor
        if (pk.get("date") or "") >= SIZING_FROM:            # (the unit system, 10/2: the backup Lock ½u - it lost -17%
            return 0.5                                       #  flat in the replay; the sizing check caught it at more)
        return _sized("lock", legs[0]) or 0.5
    u = _sized(t, legs[0], legacy=(pk.get("date") or "9999") < MONEY_CHECK_FROM)
    if kind == "lock" and legs[0].get("backup_lock") and (pk.get("date") or "") >= BACKUP_HALF_FROM:
        return 0.5                                           # (10/24 audit: the backup Lock - the own read 56%+ beating the
        #                                                      price while the blended win % sits under 56% - is ½u, the
        #                                                      rule the owner has had since 10/2; it never carried the plan's
        #                                                      2u / 3u: 16 of them in the 2023-26 replay, 9-7, flat)
    if kind == "dog" and (pk.get("date") or "") >= SIZING_1031_FROM and legs[0].get("league") != "nba":
        return dog_units(pk)                                 # 💰 10/30 SIZING: the Dog sizes on its PRICE, thin or not
        #                                                      (the replay: the thin short Dog wins as much as the
        #                                                      real-edge one; the long Dog is the loser) - dog_units
    if kind == "lock" and legs[0].get("fb_thin_lock"):
        if thin_lock_1u(pk):
            return NCAAF_THIN_LOCK_UNITS_1117                # 💰 (11/17 max profit: the college football thin Lock, 1u - stamped at the post)
        return FB_THIN_LOCK_UNITS                            # 🏈 (11/16, the owner: football's thin Lock-grade favorite = the Lock, ½u)
    if kind == "lock" and pk.get("ncaab_max") and (pk.get("date") or "") >= NCAAB_MAX_PLAY_FROM:
        return ncaab_max_play_units(legs[0])                       # 💎 (11/16: a Lock of the Day that is the college hoops max play)
    if kind in ("lock", "dog") and (pk.get("date") or "") >= THIN_HALF_FROM and thin_edge(legs[0]):
        return 0.5                                           # (10/23, the owner: "the whole thin edge thing is sketchy -
        #                                                      those seem to lose a lot ... you need to fix this": live,
        #                                                      thin-edge unit plays 16-18 -4.4u vs real edges 11-6 +18.6u;
        #                                                      the 10/23 plan had a thin Lock at the 3u max - a small edge
        #                                                      is a small bet again, Lock and Dog)
    if kind == "lock" and (pk.get("date") or "") >= SIZING_1031_FROM:
        return lock_units_1031(legs[0])                      # 💰 10/30 SIZING: 2u / 1u, football 1u - no 3u Lock
    if kind == "lock" and (pk.get("date") or "") >= S6_FROM:
        return lock_units(legs[0])                           # (the 10/23 plan - never Kelly on the read again)
    if (pk.get("date") or "") >= SIZING_FROM:              # 💰 THE UNIT SYSTEM (the 10/2 sizing replay - 712 board days,
        if kind == "dog":                                    # walk-forward): the Dog flat 1u (+8.9% flat, up 3 of 5),
            return dog_units(pk)                                 # every value play ½u (they lose at any size - sizing up on
        if kind == "play":                                   # edge lost more), the Lock by its own read (below). Since
            if pk.get("ncaab_max"):
                return ncaab_max_play_units(legs[0])               # 💎 (11/16: the college hoops max play, 2u; 1u before game 10)
            if pk.get("stack_play"):
                return stack_play_units(pk)                  # 🏀 (11/11: the college hoops spread stack play, ½u; 12/21: 1u
                #                                              when stamped stack_1u - 3+ weights firing)
            if pk.get("ncaab_play"):
                return ncaab_play_units(pk)                  # 🏀 (11/4: the favorite slot ½u, the dog slot 1u / 2u at a read of 6+; 5+ from 11/17)
            if pk.get("nba_fav") and (pk.get("date") or "") >= NBA_FAV_FROM:
                return NBA_FAV_UNITS                         # 🏀 (10/27: the NBA favorite play, 1u)
            if pk.get("floor") and (pk.get("date") or "") >= FLOOR_FROM:
                return FLOOR_UNITS                           # 💰 (10/27: a floor play, ½u - the thin edge)
            if nhl_fav_1u(pk):
                return NHL_FAV_1U_UNITS                      # 🏒 (12/28 the deep rebuild: the hockey favorite value play, 1u - stamped at the post)
            if dog_play_2u(pk):
                return DOG_PLAY_SHORT_UNITS_1117             # 💰 (11/17 max profit: the hockey runner-up dog at +100..+150, 2u - stamped at the post)
            if dog_play_1u(pk):
                return DOG_PLAY_SHORT_UNITS_1118             # 💰 (11/18: the hockey runner-up dog at +100..+150, 1u - stamped at the post)
            return gap_units(pk) if pk.get("gap") else PLAY_UNITS                           # 7/2023 +10.5u vs today's sizing -57u overall
    if (pk.get("date") or "") >= THIN_FROM:                 # (the owner, 10/1: "we do need units on value plays - the
        if not u or thin_edge(legs[0]):                      # only thing that doesn't get units is leans") - ½u
            return 0.5                                       # floor; a small edge is a small bet
        return u
    if u and (pk.get("date") or "9999") >= MONEY_CHECK_FROM and not beats_price(legs[0]):
        print(f"   money check: {legs[0].get('team')} {legs[0].get('odds')} - its read doesn't beat the real price, 0 units")
        return 0                                             # (the owner, 10/1: "build the money check")
    if u > 0.5 and (pk.get("date") or "") >= THIN_FROM and thin_edge(legs[0]):
        return 0.5                                           # a small edge is a small bet (the owner, 10/1: Western KY)
    return u


THIN_HALF_FROM = "2026-10-24"  # a thin-edge Lock / Dog (own read under THIN_EDGE over the price) is ½u - never the 3u max
BACKUP_HALF_FROM = "2026-10-25"   # the backup Lock (sports.backup_lock) is ½u (the 10/24 audit - the owner: "don't even ask
#                                   me, just fix everything accordingly"; CLAUDE.md had said ½u since 10/2, the code sized it
#                                   like a full Lock). Posted picks keep their units.
SIZING_FROM = "2026-10-02"     # the unit system below, from the 10/2 board on (posted picks keep their units)
DOG_MAX_UNITS = 2.0            # the owner, 10/10: "if there's major value it should be more units" - the Dog of the Day
DOG_BIG_FROM = "2026-10-16"     # the owner, 10/16: "Hockey dogs don't have to be specifically one unit ... it can be two
#                                 units or even three units. It just depends how confident the engine is." / "That goes for
#                                 all sports ... Locks too ... 5 unit would be a max play." - every sport's Dog sizes by the
#                                 read (quarter-Kelly) from its floor (DOG_UNITS_BY: hoops ½u, hockey 1u; else 1u) up to
#                                 UNIT_MAX 5u. Posted picks keep their units.
DOG_SIZED_FROM = "2026-10-10"  # sizes by its edge (quarter-Kelly on the read its units ride on), 1u floor, 2u max (his
#                                pick of the options; the 10/2 replay had flat 1u best - judge it live). NBA / college
#                                hoops Dogs stay ½u (DOG_UNITS_BY - leads). Posted picks keep their units.


def dog_units(pk):
    """The Dog of the Day's units: the sport's flat size (DOG_UNITS_BY) or, from DOG_SIZED_FROM, its edge - 1u-2u."""
    leg = (pk.get("legs") or [{}])[0]
    lg = leg.get("league")
    day = pk.get("date") or ""
    k = lambda: kelly_units(read_of(leg), leg.get("odds") or pk.get("american") or 100)
    if pk.get("max_play") and day >= MAX_PLAY_FROM:          # 💎 11/16: the max-play spot (mark_max) - any Dog price: 3u,
        return max_play_units(day)                           #    2u from MAX_PLAY_2U_FROM (the 11/23 weekly review)
    if day >= SIZING_1031_FROM and lg != "nba":              # 💰 10/30 SIZING: by the price - 2u at +100..+150, ½u longer
        if lg in DOG_LEAGUES_OFF:                            # (never posted - no college hoops Dog; its old ½u if one is)
            return DOG_UNITS_BY.get(lg, DOG_UNITS)
        if dog_fallback_half(pk):                            # 🏒 12/21 WEEKLY REVIEW: the hockey Dog through the fallback
            return NHL_FALLBACK_UNITS_1221                   #    at +100..+150 is ½u (stamped at the post)
        if pk.get("long_1u") and lg in NCAAF_DOG_LONG_LEAGUES and (leg.get("odds") or 0) > DOG_SHORT_MAX:
            return NCAAF_DOG_LONG_UNITS_1117                 # 🐶 11/17: the college football Dog past +150 is 1u (stamped
            #                                                  at the post - mark_dogs_1117; the 8-season football board)
        return DOG_SHORT_UNITS if (leg.get("odds") or 999) <= DOG_SHORT_MAX else DOG_LONG_UNITS
    if day >= DOG_BIG_FROM:                                 # (the owner, 10/16: every sport's Dog sizes by the read, its
        u = min(UNIT_MAX, max(DOG_UNITS_BY.get(lg, DOG_UNITS), k()))   # floor up to the 5u max play)
        if day >= S6_FROM:                                  # (the 10/23 plan: 2u - only an own-read-over Dog gets posted)
            if lg == "nba" and day >= FLOOR_FROM:            # 🏀 10/27: the NBA Dog 1u with its own read over the price
                return NBA_DOG_OWN_UNITS if (leg.get("edge_own") or 0) > 0 else DOG_UNITS_BY["nba"]   # (½u thin otherwise)
            return DOG_UNITS_BY[lg] if lg in ("nba", "ncaab") else (S6_DOG_UNITS if (leg.get("edge_own") or 0) > 0
                                                                     else DOG_UNITS_BY.get(lg, DOG_UNITS))
        if day >= DOG_OWN_CAP_FROM and leg.get("edge_own") is not None and leg["edge_own"] <= 0:
            u = min(u, DOG_UNITS_BY.get(lg, DOG_UNITS))     # (10/22, the owner: "do what you recommend" - a Dog whose OWN
        return u                                            #  ratings read sits under the price stays at its floor, 1u)
    if lg in DOG_UNITS_BY or day < DOG_SIZED_FROM:
        return DOG_UNITS_BY.get(lg, DOG_UNITS)
    return min(DOG_MAX_UNITS, max(DOG_UNITS, k()))


S6_FROM = "2026-10-23"       # 💰 THE 10/23 PLAN (the owner: "yes" - the best-mix replay 2023-26: +137u vs +87u today,
#                              58% won, 58% winning days, worst stretch -20u vs -63u): Lock 2u when its weighed read beats
#                              the price, else 1u, none at -119..-101; Dog 2u only with the OWN read over the price (no
#                              Dog otherwise; hoops ½u); value plays ½u favorites only
LOCK_MAX_UNITS = 3.0         # the Max Play Lock
S6_LOCK_SKIP = (-119, -101)  # Locks in this band went 46% in the replay
PLAYS_FAV_ONLY = True        # value plays: favorites only (59% won, +3.8% / +4.9%)
DOG_NEEDS_OWN = True         # (the 10/23 plan: no own-read-under Dog - "no Dog" beats the leak)
S6_DOG_UNITS = 2.0           # the own-read-over Dog: 49% won at +100..+150, +27.8u / +11.7u blind
SIZING_1031_FROM = "2026-10-31"   # 💰 10/30 SIZING (the owner, 10/30: "run Fable on sizing and whatever is recommended for
#   the best profits is what we need to do ... when I see a bigger sizing, the engine's more confident, I do bigger bets
#   myself" / "you don't have to ask me anything"). results/studies/sizing_1030/ - the 10/30 funnel rows (1,097 board days
#   2023-26 on today's code + live, closing prices) re-built with today's board rules, every unit play kind, train 2023-25 /
#   held out 2025-27. A size is the owner's CONFIDENCE signal: a bigger size only on a cell that won MORE vs the price in
#   BOTH halves. From this date's board (posted picks keep their units):
#   - THE LOCK: 2u (LOCK_UNITS_1031) when its own read sits under LOCK_BIG_GAP points over the no-vig market, 1u at the gap
#     or more (59-33 +10.8% / +7.4% vs 35-27 -9.7% / +1.3% - the big-gap Locks are the worst, the 10/2, 10/16 and 10/30
#     studies all say it; the cut holds at 5 / 6 / 7); NFL / college football Locks 1u (LOCK_FOOTBALL_UNITS - the 10/30
#     football studies: -10.4% / -1.3% NFL, -5.4% college at the close). NO 3u Lock: the 10/23 plan's 3u cell won 62-41
#     +3.1% (-0.4% train) - no better than the 1u Locks (+8.2%); the max play sized UP the average Lock.
#   - THE DOG OF THE DAY (hockey / football): 2u at +100..+DOG_SHORT_MAX, ½u past it, THIN OR NOT (the short Dog 85-68
#     +22.1% / +22.7%, 4 of 4 seasons; the long Dog 15-33 -29.6% / +3.4%; the thin short Dog 64-49 +17.9% / +36.9% vs the
#     real-edge short Dog 21-19 +63.9% / +4.5% - the price separates, the edge size never did). NBA Dog unchanged (1u own
#     over / ½u, n 23). No college hoops Dog (DOG_LEAGUES_OFF + NCAAB_DOG_RULE "off": 13-20 -25.5% / -8.6%, 0 of 3 seasons -
#     the 10/10 and 10/24 replays said the same).
#   - Night / one-game-day unit picks: a Lock-grade one = the Lock's size, else ½u (was Kelly on the read, up to 5u).
#   The whole board: +180.8u on 1,651u (+11.0%) vs today's +126.3u on 1,644u (+7.7%), worst stretch -23.1u vs -23.2u,
#   train +92.6u vs +59.7u, held out +88.2u vs +66.5u, 4 of 4 seasons. NOT backed (left as is): any 3u+ board play (the short
#   Dog at 3u adds money only by betting more - its 8+ score sub-cell flips at 7 / 9), value plays (½u, +1.2%), the floor /
#   NBA floor / runner-up dog (½u - their rules were picked on these same rows), the NBA favorite play (1u), the 🔍 gap play
#   (1u - the 10/30 college study), the backup Lock (½u), the early spots (their own studies; NBA open 1u from 10/31).
LOCK_UNITS_1031 = 2.0
LOCK_BIG_GAP = 7.0               # points the Lock's own read sits over the no-vig market - at or past it, 1u
LOCK_BIG_GAP_UNITS = 1.0
LOCK_FOOTBALL = ("nfl", "ncaaf")
LOCK_FOOTBALL_UNITS = 1.0        # the owner's 10/30 question ("cap the NFL Lock at 1u or keep the 3u max?"): 1u
DOG_SHORT_MAX = 150              # the short Dog: +100..+150
DOG_SHORT_UNITS = 2.0
DOG_LONG_UNITS = 0.5             # +151..+350
DOG_LEAGUES_OFF = ("ncaab",)     # no Dog of the Day in these (make_board's dog pool)


DOGS_1117_FROM = "2026-11-17"       # 🐶 11/17 FABLE - THE UNDERDOG EDGE (the owner, 11/16: "run Fable, do a full sweep ...
NCAAF_DOG_LONG_UNITS_1117 = 1.0     # make the engine better on these picks, especially our edge that we do on our
NCAAF_DOG_LONG_LEAGUES = ("ncaaf",)  # underdog, since that's the way we profit ... on plus money"; results/studies/
#   dogs_1117/, SPORTS_FINDINGS "11/17 - THE UNDERDOG EDGE"). None = both rules below off (a posted pick keeps its units).
#   (1) THE COLLEGE FOOTBALL DOG OF THE DAY AT +151..+350 IS 1u (was ½u) for a Dog posted NEW for a game on / after this
#   Pacific day. The 10/30 price split (2u short / ½u long) was set on a board that was nearly all hockey (12 college
#   Dogs past +150 on it). On the football replay board (football_1114 rows: every college board day 2018-26 on the
#   11/14 code, the re-based dog check in; s7_sizing.py) the long college Dog went 18-17, 51.4% against 32.0% needed,
#   +64.3% (2018-21 +65.7% / 2022-26 +62.8%, 6 of 7 seasons, a point worse than the close +59.1%; a random 35 college
#   dogs at +151..+350 did as well 16 of 2,000 times) against +24.9% for the short one (+12.8% / +37.7%). Against its
#   OWN kind (a random 35 of the 74 college Dogs) it is as good 230 of 2,000 times - not provably better than the short
#   Dog, so NOT 2u; 1u is the size the 2022-26 half proves at its 5% end (a quarter of Kelly: 0.8u). The college Dog's
#   money +30.7u on 95.5u -> +41.9u on 113u, the worst stretch -5.6u -> -6.0u. The NFL long Dog (4-12, -29.3%) and the
#   hockey long Dog stay ½u. The size is STAMPED on the pick when it posts (pk["long_1u"], mark_dogs_1117) - a Dog
#   already up keeps its units.
#   (2) THE COLLEGE HOOPS DOG SLOT TAKES A TRUE ROAD DOG AT A READ OF 3, ½u - NCAAB_ROAD_DOG_* below (ncaab_dog_read_gate).


def ncaaf_dog_long_1u(leg, day):
    """🐶 (11/17) is this the college football Dog of the Day's long price under the 11/17 size: a college football
    moneyline dog past +DOG_SHORT_MAX, a game on / after DOGS_1117_FROM?"""
    return bool(DOGS_1117_FROM and (day or "") >= DOGS_1117_FROM and leg.get("league") in NCAAF_DOG_LONG_LEAGUES
                and leg.get("market", "ml") == "ml" and DOG_SHORT_MAX < (leg.get("odds") or 0) <= DAILY_DOG_MAX)


def mark_dogs_1117(new, iso):
    """🐶 (11/17) stamp the 11/17 size on a Dog of the Day posted in THIS run: a college football Dog at +151..+350
    gets pk["long_1u"] = True (dog_units -> NCAAF_DOG_LONG_UNITS_1117). Never a pick already up (a posted pick keeps
    its units), never the owner's own post, never a lean. Returns the picks it stamped."""
    out = []
    for pk in new or []:
        legs = pk.get("legs") or []
        if pk.get("kind") != "dog" or pk.get("lean") or pk.get("status") != "open" or len(legs) != 1 \
                or pk.get("owner_post") or pk.get("units_posted") is not None or pk.get("max_play"):
            continue
        if ncaaf_dog_long_1u(legs[0], iso):
            pk["long_1u"] = True
            out.append(pk)
    return out


NHL_FALLBACK_HALF_FROM = "2026-12-22"   # 🏒 12/21 - THE WEEKLY FABLE SIZING + EDGES REVIEW (results/studies/weekly_1221/ s6_fallback,
NHL_FALLBACK_UNITS_1221 = 0.5           # s8_star_thin; the 12/18 daily's S1 left it to this review; the owner, 12/17: "our 2-unit
#   plays are just fucking getting killed"). THE HOCKEY DOG OF THE DAY THROUGH THE FALLBACK IS ½u, NEVER 2u, AND THE ⭐ NEVER
#   RAISES IT. The 10/30 sizing put 2u on the hockey Dog at +100..+150 as ONE cell. Split by the path it took (the board
#   today's code builds, 2023-10 -> 12/15/2026, the close): the GATED Dog / runner-up (a dog score of 6+) is 138-117,
#   +18.7% - train +13.1% / held +21.3% / this season 18-11, 4 of 4 seasons, a point worse than the close +16.1% - the 2u
#   is earned there. The FALLBACK (best_hockey_dog: no gated dog anywhere, the best hockey dog at a score over 3 with its
#   own read 2+ points over the no-vig market) posted 11 times and went 4-7; its whole POOL is 52-63, +0.2% (train -5.1% /
#   held +16.4% / this season 5-8), 1 of 4 seasons up, a point worse -2.0% - an ordinary dog (a random 115 of every hockey
#   dog +100..+150 does as well 902 times in 2,000; a random 115 of the gated Dogs runs as low 17 times in 2,000). A size
#   is bigger only where the bigger-size cell won MORE in both halves (10/30) - this one never did. And every fallback Dog
#   on the board rig carried the ⭐ (a thin day's only "2u"): it is the 2u a thin hockey day manufactured. The board with
#   it at ½u: +58.8u a year -> +60.0u, the same worst stretch (-17.2u). FROM THE 12/22 PACIFIC GAMES a hockey Dog of the
#   Day posted NEW through the fallback at a score under the Dog's gate, at +100..+150, is ½u (stamped pk["dog_fallback_half"]
#   at the post - a posted pick keeps its units; past +150 it was ½u already), and the ⭐ on it carries that ½u (best_2u_ok).
#   The fallback still posts on its own rules - a play every day. None = the 10/30 size again (the owner's call).


def dog_fallback_half(pk):
    """🏒 a hockey Dog of the Day carrying the 12/21 size: STAMPED dog_fallback_half when it posted, still a hockey
    moneyline Dog at +100..+DOG_SHORT_MAX and not the 💎 max play - a stamp on anything else is ignored."""
    leg = (pk.get("legs") or [{}])[0]
    return bool(pk.get("kind") == "dog" and pk.get("dog_fallback_half") and not pk.get("max_play") and leg.get("league") == "nhl"
                and leg.get("market", "ml") == "ml" and DOG_MIN <= (leg.get("odds") or 0) <= DOG_SHORT_MAX)


def mark_fallback_1221(new, iso):
    """🏒 (12/21) stamp the ½u on a hockey Dog of the Day posted in THIS run through the fallback (make_board marks the
    leg dog_fallback) at a dog score under the Dog's gate, at +100..+150, a game on / after NHL_FALLBACK_HALF_FROM. Never
    a pick already up, never the owner's own post, never a lean, never the 💎 max play. Returns the picks it stamped."""
    out = []
    if not (NHL_FALLBACK_HALF_FROM and (iso or "") >= NHL_FALLBACK_HALF_FROM):
        return out
    for pk in new or []:
        legs = pk.get("legs") or []
        if pk.get("kind") != "dog" or pk.get("lean") or pk.get("status") != "open" or len(legs) != 1 \
                or pk.get("owner_post") or pk.get("units_posted") is not None or pk.get("max_play"):
            continue
        l = legs[0]
        if l.get("league") == "nhl" and l.get("market", "ml") == "ml" and l.get("dog_fallback") \
                and DOG_MIN <= (l.get("odds") or 0) <= DOG_SHORT_MAX and (l.get("dog_score") or 0) < NHL_DOG_GATE:
            pk["dog_fallback_half"] = True
            out.append(pk)
    return out


REBUILD_1228_FROM = "2026-12-29"    # 🏒 12/28 THE DEEP REBUILD (the owner: "We can't even win units anymore ... Fable needs
#   to figure this out. I don't care how long it takes"; results/studies/rebuild_1228/README.md, SPORTS_FINDINGS "12/28 -
#   THE DEEP REBUILD"). The replay rig was rebuilt on this machine, hockey alone, on today's code: 21,220 hockey sides,
#   NINE seasons 2018-19 -> 12/27/2026 at the close - five of them (2018-23) no rig had ever replayed. The hockey read is
#   real on every one of them: a point of dog score is worth 0.85 of a point of win chance (z +8.0; 2018-23 +0.86, 2023-25
#   +0.86, 2025-26 +0.80, this season +0.86), a point of the weighed favorite read 1.49 (z +7.4); the gated dogs 299-299,
#   +15.5% (7 of 9 seasons, a random 598 dogs as good 0 of 2,000; 2018-23 +7.6%); the paid 8 AM look of 2021-23 says the
#   market then moves TO our gated dogs (+0.58 points by the close; every dog -0.18). ONE size did not fit:
NHL_FAV_1U_FROM = REBUILD_1228_FROM  # (1) THE HOCKEY FAVORITE VALUE PLAY IS 1u (was ½u). The favorite -150..-101 the board
NHL_FAV_1U_UNITS = 1.0              #   posts today - a real play (56%+ / a named reason / never fighting), its weighed read a
#   full point over the REAL price - 93-47 at the close, +14.2% (2018-23 +14.3% on 29, 2023-25 +12.3% on 55, 2025-26 +18.6%
#   on 36, this season +11.1% on 20; 7 of 8 seasons; a random 140 favorites of the band as good 20 of 2,000; a point worse
#   than the close +12.3%); live 15-2. A quarter of Kelly a standard error and a half under that is 1.1u. The 11/17 plan
#   kept it ½u on the 2023-26 board alone ("never size these up without new evidence") - the five older seasons and the
#   live record are the evidence. STAMPED at the post (pk["nhl_fav_1u"]); a posted play keeps its ½u. NOT loosened: the
#   favorites the same read likes that the board turns away (53-56%, no named reason) are 96-67, +5.3%, a random set as
#   good 245 of 2,000 - the gates stay. None = ½u.
FLOOR_MIN_SCORE_FROM = None         # (2) NOT WIRED - a switch left OFF with its numbers: "a hockey floor play needs a dog
FLOOR_MIN_SCORE = {"nhl": 3.0}      #   score of 3+". By the read's own slope a dog has to score about 2.6 to pay the vig, and
#   every hockey dog at 0..3 is +0.9% at the close (-1.4% at the early price) - but the dogs the FLOOR takes there are
#   97-125, +2.5% (2018-23 +3.7%, 2023-25 +3.8%; 5 of 9 seasons; a point worse +0.1%) against 104-129, +5.3% at 3+: thin,
#   not losing, and the board without them makes 0.2u a season LESS with a deeper worst stretch (h5_board.out). The cut
#   bar is "wrong way and out of sample" - not met. A date here turns it on (floor_min_score in post_board).
#   NOT WIRED, said with the numbers: THE DOSE STUDY_CAP HIDES (the 12/22 lead - the uncapped stack at 9+). Every gated
#   dog: 9+ 104-78, +30.9% against +8.7% under 9 - but on the plays the BOARD makes (the Dog and the runner-up at
#   +100..+150) 9+ is 80-61, +24.2% against 142-143, +9.6%, a random 141 of them as good 213 of 2,000, and on the five
#   seasons no weight was fit on +13.2% against +8.5% (a random set as good 785 of 2,000; four seasons of nine the under-9
#   dogs did better). Not a 3u tier and not a cut to 1u - both sizes stay 2u; the 12/22 tracker tags keep judging it. A
#   walk-forward re-fit of every part's size (h4_refit) beat the hand score in 2 seasons of 6 - the hand weights stay.


def nhl_fav_1u(pk):
    """🏒 (12/28) a hockey favorite value play carrying the rebuild's size: a plain value play (never the floor, the
    runner-up, a tagged play), STAMPED nhl_fav_1u when it posted, still a hockey moneyline favorite - a stamp on
    anything else is ignored."""
    leg = (pk.get("legs") or [{}])[0]
    return bool(pk.get("kind") == "play" and pk.get("nhl_fav_1u") and leg.get("league") == "nhl"
                and leg.get("market", "ml") == "ml" and (leg.get("odds") or 0) < 0
                and not (pk.get("floor") or pk.get("dog_play") or pk.get("gap") is not None or pk.get("stack_play")
                         or pk.get("ncaab_play") or pk.get("nba_fav") or pk.get("ncaab_max")))


def mark_rebuild_1228(new, iso):
    """🏒 (12/28) stamp the 1u on a hockey favorite value play posted in THIS run for a game on / after NHL_FAV_1U_FROM:
    a plain value play on a hockey moneyline favorite whose weighed read beats its real price by VALUE_EDGE_MIN (the
    play bar it posted through). Never a pick already up, never the owner's own post, never a lean, never a tagged
    play. Returns the picks it stamped."""
    out = []
    if not (NHL_FAV_1U_FROM and (iso or "") >= NHL_FAV_1U_FROM):
        return out
    for pk in new or []:
        legs = pk.get("legs") or []
        if pk.get("kind") != "play" or pk.get("lean") or pk.get("status") != "open" or len(legs) != 1 \
                or pk.get("owner_post") or pk.get("units_posted") is not None \
                or pk.get("floor") or pk.get("dog_play") or pk.get("gap") is not None or pk.get("stack_play") \
                or pk.get("ncaab_play") or pk.get("nba_fav") or pk.get("ncaab_max") or pk.get("forced"):
            continue
        l = legs[0]
        if l.get("league") == "nhl" and l.get("market", "ml") == "ml" and (l.get("odds") or 0) < 0 \
                and l.get("w_p") is not None and value_edge_ok(l):
            pk["nhl_fav_1u"] = True
            out.append(pk)
    return out


def floor_min_score(c, iso):
    """💰 (12/28) the dog score a floor play of this league needs for the board of `iso` - FLOOR_MIN_SCORE[league] from
    FLOOR_MIN_SCORE_FROM, else None (the 11/11 bar, FLOOR_SECOND_SCORE, alone)."""
    if not FLOOR_MIN_SCORE_FROM or (iso or "") < FLOOR_MIN_SCORE_FROM:
        return None
    return (FLOOR_MIN_SCORE or {}).get(c.get("league"))


MONEY_1118_FROM = "2026-11-18"      # 💰 11/17 FABLE - THE MOST-MONEY STUDY (the owner, 11/17: "I want what's going to make
DOG_PLAY_SHORT_UNITS_1118 = 1.0     # us the most money and not lose units ... We need bigger size units on the winners"
DOG_PLAY_SHORT_LEAGUES_1118 = ("nhl",)   # + "when I see a play that has more units on it, that means I'll put more money on
#   it"; results/studies/money_1117/, SPORTS_FINDINGS "11/17 - THE MOST-MONEY STUDY"). None = off (a posted pick keeps its
#   units). ONE size cleared the bar: THE HOCKEY RUNNER-UP DOG AT +100..+150 IS 1u (was ½u) for one posted NEW for a game
#   on / after this Pacific day. The runner-up dog (dog_plays) is a Dog-of-the-Day-grade hockey dog - the same gate (a dog
#   score of 6+), the same checks - that lost the Dog spot to another one; the Dog carries 2u at that price and its twin
#   carried a quarter of it. On the board today's code builds (R3L, 2023-26, the close): the short runner-up 34-20, 63.0%
#   against 45.8% needed, +36.9% (train +37.5% / held 17-10 +36.2%); on the two older boards 28-23 +20.7% (+11.7% /
#   +33.6%) and 29-22 +24.4% (+18.1% / +32.0%) - six half-cells of six up; on the three seasons no weight ever saw (the
#   paid 2020-23 morning prices) every runner-up 12-13 +15.9%, 3 of 3 seasons, the short ones 9-6 - the gated hockey dog's
#   own +14.4% there, the kind the Dog's 2u stands on. The extra ½u dealt to a random 54 of the board's ½u plays wins as
#   much 3.9% of the time (its own kind, the gated hockey dogs: 5.1% - AT the line, said plainly; the older boards show no
#   separation from its siblings, only that it wins). The board: +169.1u -> +179.0u over three replay years (+3.3u a
#   year), ROI +14.7% -> +15.2%, THE WORST STRETCH SMALLER (-22.3u -> -21.7u). Past +150 it stays ½u (the Dog's own price
#   split: 2-6 on the oldest board, 3-7 on the unseen seasons); the NFL runner-up stays ½u (no sample). NOT 2u: it is
#   not provably better than the Dog, only provably not a ½u play. Its judge is the runner-up dog's own (DOG_PLAY_QUIT).
#   The size is STAMPED on the pick when it posts (pk["dog_play_1u"], post_board) - a play already up keeps its units.


def dog_play_short_1u(leg, day):
    """💰 (11/17 most-money study) is this the runner-up dog play's 1u cell: a HOCKEY moneyline dog at +100..+DOG_SHORT_MAX,
    a board on / after MONEY_1118_FROM?"""
    return bool(MONEY_1118_FROM and (day or "") >= MONEY_1118_FROM and leg.get("league") in DOG_PLAY_SHORT_LEAGUES_1118
                and leg.get("market", "ml") == "ml" and DOG_MIN <= (leg.get("odds") or 0) <= DOG_SHORT_MAX)


def dog_play_1u(pk):
    """💰 a runner-up dog play carrying the 11/18 size: tagged dog_play, STAMPED dog_play_1u when it posted, and still the
    cell (hockey, +100..+150) - a stamp on anything else is ignored."""
    leg = (pk.get("legs") or [{}])[0]
    return bool(pk.get("dog_play") and pk.get("dog_play_1u") and leg.get("league") in DOG_PLAY_SHORT_LEAGUES_1118
                and leg.get("market", "ml") == "ml" and DOG_MIN <= (leg.get("odds") or 0) <= DOG_SHORT_MAX)


PROFIT_1117_FROM = "2026-11-17"     # 💰 11/17 FABLE - THE MAX-PROFIT SIZING PLAN (the owner, 11/17, his OK on the options the
DOG_PLAY_SHORT_UNITS_1117 = 2.0     # most-money study left as his: "whatever Fable recommends for the biggest returns on the
NCAAF_THIN_LOCK_UNITS_1117 = 1.0    # best bets, the largest sizes, whatever. We're going to wire that into the engine ... to
BEST_UNITS_1117 = 2.0               # make the engine better and maximize profits. And tomorrow's board or today's board will
BEST_2U_MAX_ODDS = 150              # reflect this. Go now." + "when I see a play that has more units on it, that means I'll put
#   more money on it. And none of these picks can be costing me or my friends money."; results/studies/profit_1117/,
#   SPORTS_FINDINGS "11/17 - THE MAX-PROFIT SIZING PLAN"). None = all three off (a posted pick keeps its units). The options
#   were run TOGETHER on the board today's code builds (2023-26, the close - they interact through the ⭐) and the bundle
#   with the most units was kept, every piece up in BOTH halves, no bigger size on a group that loses held out:
#   (1) THE HOCKEY RUNNER-UP DOG AT +100..+150 IS 2u (1u from the 11/18 rule, ½u before) - the Dog of the Day's twin at the
#       Dog's own size: 34-20, +36.9% (train +37.5% / held 17-10 +36.2%); the added unit +19.9u in three years, the worst
#       stretch x1.03. Past +150 it stays ½u; the NFL runner-up stays ½u.
#   (2) THE COLLEGE FOOTBALL THIN LOCK IS 1u (was ½u): 11-2 +42.6% on this board (train +31.3% / held 4-0), 20-5 +35.9% on
#       the 9-season football board, 8 of 9 seasons. The NFL Lock stays ½u (held out -4.0% - never a bigger number on it).
#   (3) THE ⭐ IS 2u (was 1u at least) WHEN IT SITS ON A LOCK, A DOG OF THE DAY OR A PLAY THAT IS 1u+ BY ITS OWN SIZE, AT
#       +150 OR SHORTER (best_2u_ok): those ⭐s' added unit +14.3u on 29u, +49.2% (train +35.7% / held +68.3%), and a
#       random 29 of the ⭐s does as well about 3% of the time. The ⭐ on a ½u value play / a floor play / a dog past
#       +150 STAYS 1u: that group lost in the first half (52-57, -1.3% on 109; a 2u ⭐ on every play is +4.4u a year
#       more for a worst stretch x1.36 instead of x1.12).
#   The board: +59.1u a year (+15.2%) -> +70.5u a year (+16.9%), train +92.3u / held +121.2u, 4 of 4 seasons up, the worst
#   stretch -21.7u -> -24.3u (x1.12). LEFT ½u, on purpose: the floor (the price of a play every day, never sized up), the NBA
#   floor (held out + the live weeks 25-39, -6.4%), the hockey favorite value play (its added ½u loses held out), the NFL
#   Lock, the hockey Dog past +150. Each size is STAMPED on the pick when it posts (dog_play_2u / thin_lock_1u / best_2u)
#   - a pick already up has no stamp and keeps its units.


def profit_1117(day):
    """💰 is the 11/17 max-profit sizing on for a pick dated `day` (its Pacific game day)?"""
    return bool(PROFIT_1117_FROM and (day or "") >= PROFIT_1117_FROM)


def dog_play_short_2u(leg, day):
    """💰 (11/17 max profit) the runner-up dog play's 2u cell: a HOCKEY moneyline dog at +100..+DOG_SHORT_MAX, a board on /
    after PROFIT_1117_FROM."""
    return bool(profit_1117(day) and leg.get("league") in DOG_PLAY_SHORT_LEAGUES_1118
                and leg.get("market", "ml") == "ml" and DOG_MIN <= (leg.get("odds") or 0) <= DOG_SHORT_MAX)


def dog_play_2u(pk):
    """💰 a runner-up dog play carrying the 11/17 size: tagged dog_play, STAMPED dog_play_2u when it posted, and still the
    cell (hockey, +100..+150) - a stamp on anything else is ignored."""
    leg = (pk.get("legs") or [{}])[0]
    return bool(pk.get("dog_play") and pk.get("dog_play_2u") and leg.get("league") in DOG_PLAY_SHORT_LEAGUES_1118
                and leg.get("market", "ml") == "ml" and DOG_MIN <= (leg.get("odds") or 0) <= DOG_SHORT_MAX)


def thin_lock_1u(pk):
    """💰 a college football thin Lock carrying the 11/17 size: the Lock, STAMPED thin_lock_1u when it posted, its leg the
    football thin-Lock leg (fb_thin_lock) of a COLLEGE game - a stamp on anything else (the NFL Lock) is ignored."""
    leg = (pk.get("legs") or [{}])[0]
    return bool(pk.get("kind") == "lock" and pk.get("thin_lock_1u") and leg.get("fb_thin_lock") and leg.get("league") == "ncaaf")


def mark_profit_1117(new, iso):
    """💰 (11/17 max profit) stamp the 1u on a college football thin Lock posted in THIS run (pk["thin_lock_1u"]). Never a
    pick already up, never the owner's own post, never a lean, never the NFL Lock. Returns the picks it stamped."""
    out = []
    if not profit_1117(iso):
        return out
    for pk in new or []:
        legs = pk.get("legs") or []
        if pk.get("kind") != "lock" or pk.get("lean") or pk.get("status") != "open" or len(legs) != 1 \
                or pk.get("owner_post") or pk.get("units_posted") is not None:
            continue
        if legs[0].get("fb_thin_lock") and legs[0].get("league") == "ncaaf":
            pk["thin_lock_1u"] = True
            out.append(pk)
    return out


BEST_2U_KINDS_FROM = "2026-12-01"   # ⭐ 12/1 FABLE - WHICH ⭐s EARN 2u (the owner, 12/1: "Run Fable. We need whatever's going to
#   make me and the engine the most money."; results/studies/star_1201/, SPORTS_FINDINGS "12/1 - FABLE: WHICH ⭐s EARN
#   2u"). The 11/17 raise split by the kind it sits on (the board today's code builds, 2023-26, the close): it is MADE OF
#   the NBA Dog of the Day (14 of its 24 plays, 10-4) and the college football Lock (7, 6-1) - the Lock / Dog side at +150
#   or shorter is 32-12 +37.2% (train +40.8% / held +32.5%, 4 of 4 seasons, a point worse +34.6%), and the raise on it
#   +15.6u on 28u (train +40.4% / held 6-0, a random same-size set of the plays under 2u as good 67-90 of 2,000). The
#   third clause - "a play that is 1u+ by its own size" (the college hoops dog slot at a read of 4, the NBA favorite play,
#   the 🔍 hoops gap play, the 1u college hoops max play, a Lock-grade night pick) - was never sized on anything: 3 of
#   the 24. The cell it stands on, every such play on a day nothing on the board is 2u (the days the ⭐ can land on one):
#   43-32 +9.7% flat, train +5.8%, each kind with a losing half (the NBA favorite play train -2.2%, the read-4 slot dog
#   held 2-3 -14.2%, the gap play 4-6 down in both), a random same-size draw of the plays under 2u as good 1,176 of
#   2,000 - an ordinary 1u bet; its worst stretch at 2u -12.2u. Live it fired on the read-4 Illinois St +100 (11/24) and
#   would have on UNC Greensboro +120 (12/1). FROM THE 12/1 PACIFIC GAMES THE ⭐ IS 2u ONLY ON A LOCK (never the backup
#   Lock) OR A DOG OF THE DAY, AT +150 OR SHORTER; on every other play it carries the play's own size. The board: +63.9u
#   a year -> +63.7u, the worst stretch -18.4u both, ROI +17.4% both. A pick already stamped best_2u keeps its 2u (the
#   stamp decides). None = the 11/17 rule (any 1u+ play) - the owner's switch.


def best_2u_kinds(day):
    """⭐ 12/1 FABLE: is the ⭐'s 2u for a Lock / a Dog of the Day only, for a pick dated `day` (its Pacific game day)?"""
    return bool(BEST_2U_KINDS_FROM and (day or "") >= BEST_2U_KINDS_FROM)


def best_2u_ok(pk):
    """💰 (11/17 max profit) may this ⭐ carry 2u? A Lock (never the backup Lock) or a Dog of the Day, at +150 or shorter -
    and, for a pick dated before BEST_2U_KINDS_FROM (12/1), a play that is 1u or more by its OWN size (the NBA favorite
    play, the college hoops dog slot, the 🔍 play, a Lock-grade night / one-game pick). From 12/1 those keep their own
    size under the ⭐ (best_2u_kinds - the cell is an ordinary 1u bet). Never a ½u value play, a floor play or a dog past
    +150."""
    legs = pk.get("legs") or []
    if not profit_1117(pk.get("date")) or pk.get("lean") or pk.get("forced") or len(legs) != 1:
        return False
    l = legs[0]
    if (l.get("odds") or 0) > BEST_2U_MAX_ODDS or pk.get("floor"):
        return False
    if pk.get("kind") in ("lock", "dog") and star_own_1u(pk.get("date")) and (_units_base(pk) or 0) < STAR_OWN_1U_MIN:
        return False                                         # ⭐ 12/23 FABLE DECIDES: never on a play ½u by its own size
    if pk.get("kind") == "lock":                             #    (the thin NBA Dog of the Day - the Knicks +105 of 12/21)
        return not (l.get("backup_lock") or l.get("near_price"))
    if pk.get("kind") == "dog":
        return not dog_fallback_half(pk)                     # 🏒 12/21: never on the hockey Dog through the fallback (½u)
    if best_2u_kinds(pk.get("date")):                        # ⭐ 12/1 FABLE: a 1u play under the ⭐ is still a 1u bet
        return False
    return (_units_base(pk) or 0) >= 1.0


def best_min_units(pk):
    """⭐ the least the engine's best pick carries: BEST_UNITS_1117 when it was stamped best_2u at the post (11/17 max
    profit) and its price is still +150 or shorter, else BEST_MIN_UNITS (1u) - and from BEST_HONEST_FROM (11/24) nothing:
    the ⭐ without the 2u stamp carries the play's own size."""
    if pk.get("best_2u") and (((pk.get("legs") or [{}])[0].get("odds")) or 0) <= BEST_2U_MAX_ODDS:   # (the stamp decides - the switch only stops NEW stamps)
        return BEST_UNITS_1117
    if best_honest(pk.get("date")):                          # ⭐ 11/22 FABLE: no lift to 1u - a ½u ⭐ stays ½u (the play's
        return 0.0                                           #  own size is the engine's confidence; BEST_HONEST_FROM)
    return BEST_MIN_UNITS


LOCK_NFL_HALF_FROM = "2026-11-16"   # 🏈 11/16 FABLE - WHY WE LOSE (results/studies/forensics_1116/fb_lock.py on the 11/14
LOCK_NFL_UNITS = 0.5                # football replay board, today's code, 2018-26 at the close): THE NFL LOCK IS ½u AND NEVER
#   THE ⭐. The Lock the board really posts in football is the NOT-thin one (a thin edge is never the Lock - 10/29), and at
#   1u it is the replay's losing Lock: NFL 6-10, -32.1% flat (train 5-8 -29.3% / held 1-2 -44.1%, 1 of 5 seasons up; a
#   random 16 of the board's NFL Locks did as badly 62 of 2,000 times) while the thin / backup ones at ½u went 29-14
#   +16.9% (+16.1% / +18.5%, 7 of 9 seasons). The dose runs the wrong way - the further football's old-fit own read
#   sits over the price, the worse: under 3c 25-12 +15.7%, 3-6c 8-8 -11.5%, 6-10c 0-3 (the 11/15 Packers -142: +8c, the
#   Lock, the ⭐ at 1u, lost 30-10). The 10/30 rows said the same at the close (NFL Locks -10.4% / -1.3%), and the 11/14
#   and 11/15 studies left it as an open call twice. A size is bigger only where the bigger-size cell won MORE in both
#   halves - the 1u NFL Lock won less in both, so it is ½u for a game on / after this Pacific day (a posted pick keeps
#   its units), and the ⭐ - a full unit on the engine's best - never goes on it (best_pool). College football Locks
#   stay 1u (12-9 -0.8%, held +14.5%, 6-3 this season - no both-halves case; a random set did as badly 288 of 2,000).
#   "9999" = 1u and ⭐ again.


def nfl_lock_half(leg):
    """🏈 Is this an NFL Lock under the 11/16 size (a game on / after LOCK_NFL_HALF_FROM, its Pacific day)?"""
    return leg.get("league") == "nfl" and pt_day(leg) >= LOCK_NFL_HALF_FROM


MAX_PLAY_FROM = "2026-11-16"   # 💎 THE MAX PLAY (11/16 FABLE - THE MAX PLAY HUNT, PROS; the owner, 11/16: "one pick with like
MAX_PLAY_UNITS = 3.0           # 3-4 units on it ... like the sharp professional bettors do. They pick their spots" + "We need
MAX_PLAY_SCORE = 8.0           # units every day"; results/studies/max_pro_1116/). A LABEL and a size on the day's HOCKEY DOG OF
MAX_PLAY_LEAGUES = ("nhl",)    # THE DAY - never an extra pick, the day's other unit plays post as always - when the dog is
MAX_PLAY_QUIT = (25, 0.44)     # RESTED, THE FAVORITE PLAYED LAST NIGHT, and the dog score is 8+ (the b2b spot + the own read +
#   the other study angles at their cap - several things agreeing, never one factor): 3u. The 8+ Dog was a tracker LEAD
#   three times (10/30, 11/12, 11/14: 20-11 on the 2023-26 board rows, too few to tell from luck). The new evidence is the
#   11/2 paid-odds rig - 2020-23, the MORNING price, three seasons the cut never saw: 34-24, 58.6% against 43.2% needed,
#   +39.1%, 3 of 3 seasons (the same picks +36.4% at the close; picked at the open 30-16) while the other Dogs there went
#   +2.2% and the b2b-spot Dogs UNDER 8 18-31. With the boards: 50-34, 59.5% at about +128 on 84 (+38.4%, z +2.9; today's
#   code 51-36), every season it fired up (5 of 5; 2024-25 had none - that season's hockey read carried no b2b weight);
#   a random same-size draw of the other Dogs as good 28 of 2,000 (1 of 2,000 against every hockey dog); 15 cents worse
#   still +30.8%; live 2-1. THE SIZE: a quarter of Kelly on the low end of the held-out win rate - 3.9u one standard
#   error under, 2.5u at 1.5, 1.1u at two (pooled 4.6 / 3.4 / 2.2) - 3u, not 4: the dose is a step, not a slope (the
#   7-8 band is 5-19 on 24), so the middle of the range. About 17 a hockey season - a spot, not a daily play. It takes the ⭐
#   (best_rank). THE QUIT RULE: at 25 graded under 44% won (its break-even at +128) = off, the Dog back to its own
#   size (max_play_quit). A posted pick keeps its units - only a Dog posted NEW on / after this Pacific game day is
#   marked (mark_max); an upgraded Dog (upgrade_dog) keeps the units it was posted at. "9999" = off.


MAX_PLAY_2U_FROM = "2026-11-25"   # 💎 11/23 WEEKLY FABLE SIZING + EDGES REVIEW (results/studies/weekly_1123/; the owner, 11/20,
MAX_PLAY_UNITS_1125 = 2.0         # after the Ducks +110 3u lost 4-0: "Ducks got blown out terrible max play" - STATUS: "if it
#   does not clearly earn 3u it goes back to 2u"). THE MAX PLAY IS 2u, ANY DOG PRICE, for a game on / after this Pacific
#   day. The cell is a real bet - 53-40, +31% on 93 with the 2020-23 paid-odds rig, the board TODAY's code builds and
#   the four live ones (z +2.5; a random draw of every hockey dog as good 1 of 2,000) - but the STEP from 2u to 3u is
#   not earned: against the 2u short Dogs it sits beside, a random same-size draw does as well 22 of 2,000 on the
#   2020-23 rig and 264 / 226 / 554 of 2,000 on the three 2023-26 boards (288 of 2,000 pooled - the 11/16 study's own
#   "inside the short Dogs" line read 249); on today's-code board the cell is 17-14 +19.7%, 7-9 in the first half
#   (2023-24), 10-5 in the second - the 15 games the 3u stood on; a quarter of Kelly on that board alone is 0.2u, on
#   everything but the rows the cut was found on 3.6u / 2.5u / 1.3u at 1 / 1.5 / 2 standard errors; at 3u the cell's
#   worst stretch is -20.7u against -13.8u at 2u. A size is a confidence signal people bet real money on: 2u - the
#   short hockey Dog's own size, and a real raise for the long one (+151..+350: ½u -> 2u; 10-4 on the unseen seasons).
#   The label, the ⭐, the record line, the quit rule and the spot are unchanged; a max play posted before this day
#   keeps its 3u (the pick's date decides). None = 3u again (the owner's option: about +5u a year IF the replay's edge
#   is the true one, for a worst stretch half again as deep).
MAX_PLAY_NO_ABSENCE_FROM = "2026-11-25"   # ...and from the same day THE 8+ IS THE REPLAY'S 8+: the dog score WITHOUT the
#   points the favorite's missing men put on the dog's own read (max_play_score). Every game the cell was measured on
#   was replayed with NO injury report - its 8+ is the b2b spot + the line + the study angles. Live, hockey still adds
#   the absence points on top of a price that already has them (top point man -6, two of the top three -7: the Ducks
#   11/19 read 16.7 with 7 of them), so a b2b dog could reach 8 on a missing scorer alone - the b2b-spot Dogs UNDER the
#   replay's 8 went 18-31. Only ever lowers the score the max play is judged on; the Dog, its gate and its read are
#   untouched (the hockey dog lifted by the favorite's missing scorers is its own tracker lead - sports_leads
#   DEEP_NHL_DOG_ABSENT_TAG). The Ducks would still have been a max play (9.7 without the 7). None = off.
#   NOT built (the same study): the dog's OWN load - on its 4th game in 6 nights the b2b-spot dog is -3.1% on 91 at
#   the close 2018-26 with the halves flipping (-22.8% / +13.9%), and inside the max-play cell 2-5 on the 2020-23 rig
#   but 5-2 / 7-3 on the boards - nothing to cut on; it stays the tracker lead it is.


MAX_PLAY_RESTED_FROM = "2026-11-30"   # ☀️ 11/29 daily studies S1 (the open question from the 11/28 sweep): THE 💎 SPOT'S "RESTED"
#   DOG IS A DOG THAT HAD THE NIGHT OFF. The 11/28 Flames +154 were the max play at 2u thirty hours after a 1 PM game
#   in New Jersey: the 29-hour clock (sports_form.B2B_HOURS) read no back-to-back, so the leg carried rested_vs_b2b, the
#   +3 and the 💎 (without the 3 the score was 6.4 - a ½u Dog past +150). Hockey 2018-26 at ESPN's close
#   (results/studies/daily_1129/): the dog that played a day game yesterday (29-36 hours) against a favorite on a
#   back-to-back 8-16, -16.9% on 24 (2026-27: 0-4; the close moved 3.5 points of win chance AWAY from it since the open
#   on 14, toward the dog with a full day off +0.7 on 221), the dog with a full day off +4.1% on 519; at every price a
#   day-game side against a rested team won 22 of 65 where the close expected 30.0 (z -2.05, both halves). Twenty-four
#   bets is no edge and no fade - the +3 for the favorite's back-to-back STAYS (that half of the fact is true; at every
#   price the day-game side against a back-to-back side won 23 of 43 where the close expected 20.3) - but a bigger size
#   is a confidence signal and its named fact has to be true: from the games of this Pacific day a dog whose last game
#   started inside sports_form.DAY_GAME_HOURS (36) is NOT the max-play spot. Only ever takes the 💎 off (about 3 such
#   dogs a season, the 8+ ones about 1): the Dog of the Day still posts on its own gate at its own size, a posted pick
#   keeps its units (the Flames' 2u stays). None = as before (the owner's option).


def max_play_rested(leg):
    """☀️ Is the max play's "rested" true: from MAX_PLAY_RESTED_FROM a dog that played a day game yesterday (its last
    game started inside sports_form.DAY_GAME_HOURS - leg["day_game_me"] / leg["hrs_me"]) is not rested."""
    if not MAX_PLAY_RESTED_FROM or pt_day(leg) < MAX_PLAY_RESTED_FROM:
        return True
    hrs = leg.get("hrs_me")
    return not (leg.get("day_game_me") or (hrs is not None and hrs < sports_form.DAY_GAME_HOURS))


def max_play_units(day=""):
    """💎 the max play's units for a pick dated `day`: MAX_PLAY_UNITS (3u) before MAX_PLAY_2U_FROM, MAX_PLAY_UNITS_1125 (2u)
    from it (None = 3u always). The pick's date decides - a posted pick keeps its units."""
    return MAX_PLAY_UNITS_1125 if MAX_PLAY_2U_FROM and (day or "") >= MAX_PLAY_2U_FROM else MAX_PLAY_UNITS


def max_play_score(leg):
    """💎 The dog score the max play is judged on: from MAX_PLAY_NO_ABSENCE_FROM (the game's Pacific day) the score with
    the favorite's absence points taken back out of the own-read term (leg["absent_lift"], points - what the missing men
    added to this side's own read; the replay the cell was measured on had none). Never raises a score."""
    sc = leg.get("dog_score") or 0
    lift = leg.get("absent_lift") or 0
    if not MAX_PLAY_NO_ABSENCE_FROM or pt_day(leg) < MAX_PLAY_NO_ABSENCE_FROM or lift <= 0:
        return sc
    try:
        own = (leg.get("edge_own", leg["edge"]) + 1) / leg["dec"]
        return round(sc - max(0.0, dog_score_base(leg) - dog_score_base({**leg, "edge_own": (own - lift / 100) * leg["dec"] - 1})), 2)
    except (KeyError, TypeError, ZeroDivisionError):
        return sc - lift


def max_play_leg(leg):
    """💎 Is this side the max-play spot: a hockey dog +100..+350, rested against a favorite that played last night, a
    dog score of MAX_PLAY_SCORE+ (max_play_score - from 11/25 without the favorite's absence points), a game on / after
    MAX_PLAY_FROM (its Pacific day)?"""
    return bool(leg.get("league") in MAX_PLAY_LEAGUES and leg.get("market", "ml") == "ml"
                and DOG_MIN <= (leg.get("odds") or 0) <= DAILY_DOG_MAX and leg.get("rested_vs_b2b")
                and max_play_rested(leg)                 # ☀️ 11/29: never a dog that played a day game yesterday
                and max_play_score(leg) >= MAX_PLAY_SCORE and pt_day(leg) >= MAX_PLAY_FROM)


def max_play_record(picks):
    """💎 the max play's own record (picks tagged max_play) -> (won, lost)."""
    w = l_ = 0
    for p in picks or []:
        if p.get("max_play") and p.get("status") in ("won", "lost"):
            w, l_ = (w + 1, l_) if p["status"] == "won" else (w, l_ + 1)
    return w, l_


def max_play_quit(picks):
    """The max play's judge: MAX_PLAY_QUIT[0]+ graded and under MAX_PLAY_QUIT[1] won = no more max plays (the Dog keeps
    posting at its own size)."""
    w, l_ = max_play_record(picks)
    return w + l_ >= MAX_PLAY_QUIT[0] and w / (w + l_) < MAX_PLAY_QUIT[1]


def mark_max(new, picks, iso):
    """💎 THE MAX PLAY: a Dog of the Day posted in THIS run that is the max-play spot (max_play_leg) gets
    pk["max_play"] = True - dog_units then sizes it MAX_PLAY_UNITS. Never a pick already up (a posted pick keeps its
    units), never the owner's own post, never a lean, never after the quit rule. Returns the pick or None."""
    if iso < MAX_PLAY_FROM or max_play_quit(picks):
        return None
    for pk in new or []:
        legs = pk.get("legs") or []
        if pk.get("kind") != "dog" or pk.get("lean") or pk.get("status") != "open" or len(legs) != 1 \
                or pk.get("owner_post") or pk.get("units_posted") is not None:
            continue
        if max_play_leg(legs[0]) and not fighting(legs[0]):
            pk["max_play"] = True
            return pk
    return None


def lock_units_1031(leg):
    """💰 10/30 SIZING: the Lock's units from SIZING_1031_FROM - football 1u; else 2u when its own read sits under
    LOCK_BIG_GAP points over the no-vig market, 1u at it or past it (or with no read / market to judge)."""
    if leg.get("league") in LOCK_FOOTBALL:
        if nfl_lock_half(leg):                               # (🏈 11/16: the NFL Lock ½u from the 11/17 games)
            return LOCK_NFL_UNITS
        return LOCK_FOOTBALL_UNITS
    if ncaab_early_lock(leg) == "half":                      # (11/3: a college hoops Lock before game 10 = ½u)
        return 0.5
    g = hockey_own_gap(leg)                                  # (the own read over the no-vig market, any sport)
    return LOCK_UNITS_1031 if g is not None and g < LOCK_BIG_GAP else LOCK_BIG_GAP_UNITS


def solo_units_1031(pk):
    """💰 10/30 SIZING: a one-game day's / a night game's unit pick - thin ½u; Lock-grade (favorite) the Lock's size; else ½u."""
    leg = (pk.get("legs") or [{}])[0]
    if thin_edge(leg):
        return 0.5
    if pick_tier({**pk, "lean": False}) == "lock" and (leg.get("odds") or 0) < 100:
        return lock_units_1031(leg)
    return PLAY_UNITS


DOG_OWN_CAP_FROM = "2026-10-23"   # the Dog whose own read is under the price (the Sharks 10/19 1.5u, the Predators 10/22
#                                  2u - that kind is 4-7 as the Dog; the 10/17 sweep: -7.4% / -11.6% blind): no size-up,
#                                  the sport's floor (1u), tracked - looked at again at 30 graded (the owner, 10/22)
DOG_UNITS = 1.0                # the Dog of the Day: flat 1u (the replay: sizing it by edge lost; flat +8.9%)
PLAY_UNITS = 0.5               # a value play: ½u (they lost at every size: -6.7% flat, -10.5% sized up)
THIN_FROM = "2026-10-02"         # the owner, 10/1 (Western KY +110 at 1u, its own read ~1 point over the price): "a small
THIN_EDGE = 0.03                 # value like that - probably should've been a half a unit." The engine's OWN read under 3%
#                                  over the price (per dollar) = ½u, whatever the sizing read says. Posted picks keep theirs.
#   THE EDGE STUDY (10/2, 11,941 bets, each season graded blind by a model trained on the 3 before it, closing prices):
#   the bare own read loses under 8% at every cut (<3% -3.3%, 3-8% -3.8%); dogs 8%+ +6.7% on 1,506 (8-12% up 7 of 8,
#   last 3 +5.3%, 3 of 3); FAVORITES 8%+ -4.3% (last 3 -9.7%, 0 of 3) - so a favorite never sizes up on its edge.
#   Sizing sim (units won): today's rule -125u / last 3 -139u / 2026 -4.5u; ½u under 8% -9u / -105u / +16.8u; plus
#   favorites ½u +73u / -59u / +6.2u. A lead (bare read, no dog gates). NOT built that far (the owner, 10/2: "we can't
#   be having half units all across the board" - 8% put ~80% of plays at ½u and every favorite Lock at ½u forever):
#   3% stays the line, the Lock sizes by its own read. Re-check on a full-board replay.


NO_THIN_LOCK_FROM = "2026-10-29"   # 🔒 the owner, 10/28: "how can we possibly say it's a very thin edge here, but it's a
#                                    lock? That don't make no sense." A thin-edge Lock (own read under THIN_EDGE over the
#                                    price) is no Lock at all - the Lock spot says no Lock today. Live: ½u thin Locks 6-5
#                                    -0.3u vs 1u+ Locks 3-1 +8.0u; thin unit plays 16-18 -4.4u (10/23).


def thin_lock(b):
    """A Lock candidate whose single leg is a thin edge - never titled the Lock (NO_THIN_LOCK_FROM)."""
    legs = (b or {}).get("legs") or []
    return len(legs) == 1 and thin_edge(legs[0])


FB_THIN_LOCK_FROM = "2026-11-16"   # 🏈 IN FOOTBALL EVERY LOCK-GRADE FAVORITE IS THE LOCK - A THIN EDGE AT ½u (the owner, 11/16:
FB_THIN_LOCK_UNITS = 0.5           # "Yes, add all that" + "if any plays need to be added for today, then add them" - option
#   (a) of the 11/16 forensics): the no-thin-Lock rule (10/29) is right where the own read is honest, but football's own
#   read is still the old fit - there the rule kept the Lock cell that loses and turned away the one that wins. On the
#   11/14 football replay board (today's code, 2018-26, the close; results/studies/owner_1116/fb_thin_lock.py re-check):
#   the thin / backup Lock-grade football favorites 54-24 +20.1% (train +12.7% / held +35.7%, 7 of 9 seasons; NFL 29-14,
#   college 25-10) against 18-19 -14.3% for the not-thin ones; 52 of those 78 never reached the live board at all (35-17
#   +16.3%) - only the ones clearing the value-play bar rode, as ½u value plays. From the 11/16 Pacific games an NFL /
#   college football moneyline FAVORITE that passes the Lock test on a thin edge IS the Lock of the Day at ½u - never past
#   -150, never plus money (LOCK_FAV_FROM), never at -119..-101 (S6_LOCK_SKIP), one Lock a day (the best by the Lock's own
#   order; when that one is a thin favorite of another sport - no Lock there, the 10/29 rule stands - football's best
#   thin Lock-grade favorite takes the spot). The NFL Lock is ½u thin or not and never the ⭐ (LOCK_NFL_HALF_FROM); a
#   not-thin college football Lock keeps its 1u. Every other sport: a thin edge is never the Lock. None = the 10/29 rule
#   in football again (the owner's call).


def fb_thin_lock(b):
    """🏈 A thin-edge Lock candidate that is still the Lock (½u): an NFL / college football moneyline favorite in a game
    on / after FB_THIN_LOCK_FROM (its Pacific day)."""
    legs = (b or {}).get("legs") or []
    if not FB_THIN_LOCK_FROM or len(legs) != 1:
        return False
    l = legs[0]
    return bool(l.get("league") in LOCK_FOOTBALL and l.get("market", "ml") == "ml" and MAX_FAV <= (l.get("odds") or 0) < 0
                and (pt_day(l) or "") >= FB_THIN_LOCK_FROM and thin_edge(l))


def thin_edge(leg):
    """The engine's own read beats the price by under THIN_EDGE per dollar (the smaller of its own read and the read
    the units ride on - a small edge is a small bet)."""
    dec = leg.get("dec") or _dec(leg.get("odds") or 100)
    eds = [leg["edge_own"]] if leg.get("edge_own") is not None else []
    if leg.get("w_p") is not None and football_weighed(leg, "fav"):
        eds = []                                             # (🏈 11/12 daily, the studied favorite half - FOOTBALL_CHECK_PARTS
        #                                                      "fav", not wired: on honest dials the own read is the close)
    r = read_of(leg)
    if r is not None:
        eds.append(r * dec - 1)
    return bool(eds) and min(eds) < THIN_EDGE


def units_tier(pk, leg):
    """lock / value / strong / slight for one pick - the bankroll's rows (the owner, 9/30: the Dog of the Day is a value
    play; leans split strong and slight)."""
    if pk.get("gap"):
        return "value"                                       # 🔍 a value play in the bankroll (the owner, 10/18: "we don't
        #                                                      need that - it's value or lock or early play")
    if pk.get("kind") in PARLAY_KINDS:
        t = leg.get("tier") or leg_tier({**leg, "edge_own": leg.get("edge_own", leg.get("edge", 0))})
    else:
        t = {"dog": "value", "play": "value", "lock": "lock"}.get(pk.get("kind")) or pick_tier(pk)
        #   (10/18, the owner: "wtf is this - leans have no units": the Flames +102 VALUE PLAY of 10/10 re-read its
        #    leg's win % and landed in "🟡 Slight leans" in the bankroll. A play is a value play, a Lock a Lock - by kind.)
    if t in ("lock", "value"):
        return t
    return "strong" if (leg.get("p") or 0) >= STRONG_LEAN_P else "slight"


def leg_units(pk, leg):
    """Units on one pick: a straight pick's own, or a parlay leg sized as the straight bet it is (its own tier)."""
    if pk.get("kind") not in PARLAY_KINDS:
        return units_for(pk)
    if leg.get("units") is not None and leg.get("result") in ("won", "lost", "push", "void"):
        return leg["units"]                                  # graded: frozen (10/1 audit)
    t = leg.get("tier") or leg_tier({**leg, "edge_own": leg.get("edge_own", leg.get("edge", 0))})
    return _sized(t, leg, legacy=(pk.get("date") or "9999") < MONEY_CHECK_FROM)


LEAN_MIN_P = {"two": 0.58, "three": 0.58, "four": 0.58, "lock": 0.62, "dog": 0.42}   # a replacement lean (after a pick's graded): a sure side only
LEAN_DAY_MIN_P = 0.50          # the opening board on a leans-only day (nothing 53%+): the likeliest sides, still favored
MAX_REPLACEMENTS = 10         # 🟡 LEANS through the day: when a daily pick is graded, a fresh LEAN of the same kind goes
                              # up from the games that haven't started (keeps picks flowing till night). Leans keep their
                              # own record - never ours. Our record stays the start-of-day board.


PRO = ("nfl", "nba", "nhl", "mlb")


def importance(c):
    """How big a game is, for LEANS (the engine has no strong play, so the games people care about go first):
    playoffs (wild card on up) > NFL prime time (Thursday / Sunday / Monday night) > the pros > college."""
    if str(c.get("stype")) == "3":
        return 3
    if c["league"] == "nfl":
        et = datetime.strptime(c["start"][:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc).astimezone(ZoneInfo("America/New_York"))
        if et.weekday() in (0, 3) or (et.weekday() == 6 and et.hour * 60 + et.minute >= 19 * 60 + 30):
            return 2
    return 1 if c["league"] in PRO else 0


def rank_p(c):
    """The win % every straight pick is ranked by - the engine's honest %, with the proven nudges: a hot key player
    (over-rated), an overreaction (under-rated), cover runs, coaches, the season phase, and a playoff FAVORITE that just
    lost the last game of the series (10/1 bug check: the Astros Lock - SERIES_LOST_W only lived in the old parlay
    ladder, so the Lock and the unit plays never saw it)."""
    return (c["p"] - (HOT_W if c.get("hot_key") else 0) + (HOT_W if overreact(c) and not c.get("drought_w") else 0)
            + cover_run_w(c) + coach_w(c) + season_w(c)        # (10/1 audit: the MLB drought was in p AND here - twice)
            + early_spread_w(c)                                # (11/2: the NBA early-season spread favorite)
            + ncaab_top_out_rank_w(c)                          # (11/3 DEEP: the college hoops top scorer missed the last game
            #                                                     - ⚖️ off at its own judge from the 12/12 games)
            + nba_lost_man_spread_w(c)                         # (11/3 daily: the NBA side that lost a rotation man)
            - (NCAAB_BIG_HOME_FAV_W if ncaab_big_home_fav(c) else 0)   # (11/3: the 12+ college hoops home favorite
            #                                                     on the spread, -8% ATS - a WEIGHT on its rank, never a block:
            #                                                     the owner, 11/3: "not one thing decides a pick")
            + ncaab_fable_spread_w(c)                          # (11/3 FABLE: the ranked road team Nov-Dec, the hot-ATS side,
            #                                                     the glass - each ±0.02-0.03, a weight never a gate)
            + ncaab_roster_spread_w(c)                         # (11/3 KNOWLEDGE (A): Feb-Mar, the transfer-heavy side -0.02,
            #                                                     the freshman-heavy side vs an experienced team +0.02)
            + ncaab_star_back_spread_w(c)                      # (11/4 EXPERT: the star's 2nd game back -0.03 / +0.03 across)
            + ncaab_tuneup_spread_w(c)                         # (11/20 daily: off a non-D1 tune-up vs a team off a D1 game ±0.02)
            + ncaab_deep_spread_w(c)                           # (11/24 daily: the deep team on its second day -0.02 / +0.02 across)
            + ncaab_building_spread_w(c)                       # (12/5 daily: the home team laying points in a weak building -0.02 / +0.02 across)
            + ncaab_across_spread_w(c)                         # (11/11 FABLE: ACROSS a lucky-from-three team +0.02 / a
            #                                                     top scorer out +0.03 - the built fades' other bench)
            + ncaaf_yard_luck_spread_w(c)                      # (11/10 daily: the college side 6+ a game over its yards -0.02)
            + ncaab_cbb10_spread_w(c)                          # (11/12 FABLE: the rusty home side -0.03 / its visitor +0.02,
            #                                                     the league leader with a cushion on the road -0.03 / +0.03)
            + deep_1112_spread_w(c)                            # (11/12 DEEP: the hoops non-league road favorite -0.03 /
            #                                                     the home dog across +0.02; the NFL favorite laying 7.5-9.5 -/+0.02)
            + daily_1113_spread_w(c)                           # (11/13 daily S10: the .400-or-worse NBA home spread favorite -0.02)
            - (SERIES_LOST_W if c.get("lost_last") and c.get("odds", 0) < 0 else 0))


def real_value(c):
    """A UNIT play has to beat its real price by the engine's OWN read (10/1 bug check: a -150 the engine's own read
    gives 58.5% went up with ½u - the bet loses money by the engine's own numbers)."""
    if c.get("dog_p") is not None and c.get("odds", 0) >= 100:
        return c["dog_p"] * c["dec"] > 1                     # (a gated dog: everything weighed beats its real price)
    if c.get("w_p") is not None:
        return c["w_p"] * c["dec"] > 1                       # (a hockey favorite facing a bad dog: the weighed read)
    return (c.get("edge_own") if c.get("edge_own") is not None else c.get("edge", -1)) > 0   # (units are sized by
    #                                                          the engine's own read - it has to beat the real price)


LOCK_BACKUP_OWN = 0.56
NEAR_LOCK_GAP = 0.01     # the owner, 10/1 ("yes" - there's always a Lock): a day nothing clears the Lock test, the best
#                          own read (56%+) within 1 point of its price - ½u floor, marked near_price (the audit: 30 of 65
#                          days had none, mostly -135..-150 baseball favorites 1 point short)


def near_lock(cands, raw=False):
    """The last-resort Lock: the engine's own read 56%+ and within NEAR_LOCK_GAP of what the price needs - never past
    +125 / -150, never a trap, never the engine fighting it, never the pricey hockey favorite. The likeliest first."""
    pool = []
    for c in cands:
        if c.get("market") != "ml" or not MAX_FAV <= c.get("odds", 0) <= PLUS_LOCK_MAX or c.get("edge_own") is None \
                or not c.get("reasons") or c.get("trap") or c.get("waiting") or nhl_pricey(c) or hockey_fav_bad(c):
            continue
        own = read_of(c) if not raw else (c["edge_own"] + 1) / c["dec"]
        if own is None or own < LOCK_BACKUP_OWN or own < 1 / c["dec"] - NEAR_LOCK_GAP:
            continue
        if own < 1 / c["dec"] - FIGHT_MAX or money_against(c) or sports_strength.weak(c.get("league")):
            continue                                         # (fighting() minus its own-read test, which is this one)
        pool.append((round(own, 3), c))
    if not pool:                                             # (10/2: the favorites' weighed read can leave no one;
        return near_lock(cands, raw=True) if not raw else None   # the owner, 10/2: "how many times I gotta tell you,
    best = max(pool, key=lambda x: x[0])[1]                  #  yes, there's ALWAYS a Lock of the Day" - permanent)
    best["near_price"] = True                                # (sized ½u+, never pulled by the money check)
    return best


LOCK_MISS_PATH = os.path.join(sd.DATA, "lock_miss.json")


def lock_miss(cands, all_cands=None, thin=None):
    """(the owner, 10/2: "can someone ask the question box what it would have been ... Virginia Tech, but it didn't quite
    meet the criteria") A day with no Lock: the pick that came closest (the old forced-Lock pick, near_lock) and why it
    fell short - for the question box only. Never a pick, never units, never in the record.
    thin: the Lock the no-thin-Lock rule took down (10/29 sweep) - it IS the answer, with the real reason: the edge was
    under 3 cents on the dollar, and a thin edge is never the Lock (it rides as a ½u value play when the play bar clears)."""
    if thin is not None and thin.get("dec") and read_of(thin) is not None:
        own, need = read_of(thin), 1 / thin["dec"]
        return {"team": thin.get("team"), "opp": thin.get("opp"), "league": thin.get("league"), "odds": thin.get("odds"),
                "game_id": thin.get("game_id"), "start": thin.get("start"), "engine's own read %": round(own * 100),
                "the price needs %": round(need * 100, 1),
                "why it's not the Lock": (f"the edge on it is only {round((own - need) * 100, 1)} points - a thin "
                                          "edge (under 3 cents on the dollar) is never the Lock; it's a half-unit value "
                                          "play at most (the owner, 10/28)")}
    c = near_lock([dict(x) for x in cands])                  # the same pick the forced Lock made (10/2: Virginia
    if not c:                                                 # Tech all morning) - the healthy pool first, then any
        b = last_lock([dict(x) for x in (all_cands or cands)])   # side the board could still post
        c = b["legs"][0] if b else None
    if not c or not c.get("dec") or read_of(c) is None:
        return None
    own, need = read_of(c), 1 / c["dec"]
    gap = round((own - need) * 100, 1)
    return {"team": c.get("team"), "opp": c.get("opp"), "league": c.get("league"), "odds": c.get("odds"),
            "game_id": c.get("game_id"), "start": c.get("start"), "engine's own read %": round(own * 100),
            "the price needs %": round(need * 100, 1),
            "why it's not the Lock": (f"the edge on it is only {gap} points - not enough for the Lock" if gap > 0
                                      else f"it sits {abs(gap)} points short of what the price needs - no value at that price")}


def save_lock_miss(iso, miss, path=None):
    """Keeps the last 7 days' near-misses (data/sports/lock_miss.json) - the opening board's, never overwritten later
    in the day by whatever games are left."""
    path = path or LOCK_MISS_PATH
    try:
        st = json.load(open(path))
    except (OSError, ValueError):
        st = {}
    if iso in st:
        return
    st[iso] = miss
    st = {k: st[k] for k in sorted(st)[-7:]}
    with open(path, "w") as f:
        json.dump(st, f, indent=1, sort_keys=True)


def backup_lock(cands):
    """The owner (CLAUDE.md, again 10/1): "There's always a Lock." When nothing clears the full Lock test, the pick the
    engine's OWN read has winning 56%+ that still beats its price - the most value first - never past -150, never the
    pricey hockey favorite, never a trap, never one the engine is fighting. A unit play (sized by that read).
    10/16 sweep: the read its units ride on (read_of - a weighed favorite's w_p) has to beat the price too (real_value):
    a -130 favorite with its own read 60% but the dog across it carrying study points (weighed read 55%) went up as the
    backup Lock at ½u, failed the money check and was pulled by rule_check - no Lock that day while the next favorite
    down (own read 58%, nothing weighing on it) qualified."""
    pool = [c for c in cands if c["market"] == "ml" and MAX_FAV <= c["odds"] <= PLUS_LOCK_MAX and c.get("edge_own") is not None
            and c.get("reasons") and not c.get("trap") and not c.get("waiting") and not fighting(c) and not nhl_pricey(c)
            and not hockey_fav_bad(c) and not nba_week_one(c) and (c["edge_own"] + 1) / c["dec"] >= LOCK_BACKUP_OWN and c["edge_own"] > 0
            and real_value(c) and not lock_no_dog(c)
            and not (S6_LOCK_SKIP[0] <= c["odds"] <= S6_LOCK_SKIP[1])]   # (10/24 audit: the 10/23 plan's "no Lock at
    #                                                                      -119..-101" skipped the backup path - 46% in the replay)
    if not pool:
        return None
    best = max(pool, key=lambda c: (round((c["edge_own"] + 1) / c["dec"], 3), c["edge_own"]))
    best["backup_lock"] = True                               # (10/24 audit: the backup Lock is ½u - CLAUDE.md's rule since
    return best                                              #  10/2; the code had it sized like a full Lock, UNLV 10/3 went 2.5u)


DOG_LOCK = False         # OFF (the owner, 10/18: "2" - after Wisconsin +114 at a 50% read was the Lock and lost 17-7; the Lock
#                          is favorites only again, value dogs go up as the Dog / value plays). Was: the owner, 10/16-17 (Tulane +215 won 31-17): the Lock of the Day can be an underdog - the
DOG_LOCK_MIN_P = LOCK_P  # engine's single best play. (10/18, the owner: "the engine labeled a 50% win chance as a lock"
#                          - Wisconsin +114 at 50%, lost 17-7. A Lock is a Lock: an underdog needs the same 56%+ as a
#                          favorite - an underdog the engine has as the likelier winner - was 45%.) A dog qualifies when it's a real-value dog (good(): the dog score / a
#                          proven angle), its read beats the price, it's +100..+300, and the read gives it 45%+ outright.


def dog_lock_value(c):
    """A dog's value on the read its units ride on (read_of), per $1."""
    return (read_of(c) or 0) * c["dec"] - 1


def own_beats(c):
    """The engine's OWN read (its ratings - the weighed read for hockey) beats the REAL price we pay, juice in. (The 10/17
    sweep: value plays / a dog Lock that got on the board only through the weighed dog read, the own read under the
    price - FAU, Troy, Wisconsin, all lost - ran -7.4% / -11.6% blind; with the own read over the price +11.7%. The
    owner, 10/18: "fix what Fable suggests".)"""
    if not c.get("dec"):
        return False
    if c.get("w_p") is not None and c.get("league") in ("nhl", "nba"):   # (NBA: its favorite read starts from the books - 10/22)
        return c["w_p"] * c["dec"] > 1
    if c.get("w_p") is not None and football_weighed(c, "fav"):   # (🏈 football: the weighed read - FOOTBALL_CHECK_FROM)
        return c["w_p"] * c["dec"] > 1
    if c.get("edge_own") is None:                            # (no own read at all: the weighed read is all there is)
        return c.get("w_p") is not None and c["w_p"] * c["dec"] > 1
    return c["edge_own"] > 0
    #   (10/25 sweep: the Bengals -148 value play went up on the weighed read (w_p) with its OWN read 1.2% under the
    #    price - the weighed read stood in for every sport, the owner's rule: hockey (and the NBA favorite read off the books) only)


def dog_lock(cands):
    """The best underdog Lock candidate (dog_value), or None. Like the favorite Lock (own_agrees), the engine's own
    read has to beat the price too (own_beats - 10/18)."""
    pool = [c for c in cands if c.get("market") == "ml" and DOG_MIN <= c.get("odds", 0) <= DAILY_DOG_MAX
            and not c.get("trap") and good(c) and beats_price(c) and (read_of(c) or 0) >= DOG_LOCK_MIN_P
            and own_beats(c)]
    return max(pool, key=dog_lock_value) if pool else None


def lock_value(c):
    """The Lock's value with every proven nudge in (rank_p's): the engine's own read, moved as rank_p moves the win %,
    over the price (10/1: ranked by raw value, the Astros - a playoff favorite that just lost the last game - got back
    in)."""
    if c.get("w_p") is not None:                             # (10/1 audit) a hockey favorite's weighed read already
        return (c["w_p"] + rank_p(c) - c["p"] - season_w(c)) * c["dec"] - 1   # holds the early-season weight - once
    own = (c["edge_own"] + 1) / c["dec"]
    return (own + rank_p(c) - c["p"]) * c["dec"] - 1


NHL_FAV_PER_PT = 0.005   # the hockey favorite study (10/1, 2019-26, -150 or better): the dog across from it, scored with
NHL_FAV_CAP = 0.04       # every spot and fade, WEIGHS the favorite's read - half a point of win % per point of the dog's
#                          score the other way (dog -4 or lower: the favorite won 58.9%, +2.6% on 671, 2023+ +1.9%;
#                          dog 0 or higher: 53.5%, -6.2%, 2023+ -11..-12%). The 1-8 hockey run (the owner, 10/1).
NHL_EARLY_FAV = -0.03    # ...and the season's first 2 weeks weigh every hockey favorite down (55% won, -4.3%; the owner:
#                          "opening week the dogs are winning") - weights, never a rule (the owner, 10/1)


def mark_hockey_favorites(cands):
    """Every hockey moneyline favorite gets its WEIGHED read (w_p): the no-vig line, moved by the dog score of the team
    across from it (opp_dog) and the early-season weight. It's a pick only if that whole read beats its price."""
    ml = {}
    for c in cands:
        if c.get("league") == "nhl" and c.get("market") == "ml":
            ml.setdefault(c["game_id"], []).append(c)
    for pair in ml.values():
        if len(pair) != 2:
            continue
        fav, dog = sorted(pair, key=lambda c: c["odds"])
        if fav["odds"] >= 0 or not 100 <= dog["odds"] <= DAILY_DOG_MAX:
            continue
        fav["opp_dog"] = round(dog_score(dog), 2)
        if fav.get("p_market") is not None:
            lift = max(-NHL_FAV_CAP, min(NHL_FAV_CAP, -NHL_FAV_PER_PT * fav["opp_dog"]))
            early = NHL_EARLY_FAV if season_w(fav) < 0 else 0.0
            tired = NHL_3IN4_FAV if third_in_four(fav, dog) and not dog.get("tired_vs_rested") else 0.0   # (10/1
            #         audit: a dog that played last night is already -3 in its score, which lifts the favorite - once)
            slump = NHL_SV_SLUMP_FAV if str(fav.get("team_id")) in SV_SLUMP else 0.0
            if slump:                                        # (10/9 sweep: set on the SLUMP alone - the outshot weight
                dog["opp_sv_slump"] = True                   #  below shared this flag and gave the dog a false -2 'vs a
            #                                                  slumping goalie' fade: the opposite of the 40+ study's +1)
            slump += NHL_OUTSHOT_FAV if fav.get("outshot_me") else 0.0   # (the dog's +1 for facing it lifts it -½ more)
            fav["w_p"] = round(min(0.95, max(0.05, fav["p_market"] + lift + early + tired + slump)), 4)


FAV_PER_PT = 0.005       # the owner, 10/2: "make sure the engine weighs everything making its picks." Hockey already
FAV_CAP = 0.04           # weighed the favorite by the dog across from it; every other sport's favorite only had its own
#                          read - the studies (dog_spots: fades, spots, momentum, injuries, prices) moved the DOG's score
#                          and never the favorite's. Now each favorite's read moves the other way, half a point per point
#                          of the dog's study score (capped 4) - hockey's tested size, a weight, never a trigger.


def weigh_favorites(cands):
    """Every non-hockey moneyline favorite gets its WEIGHED read (w_p): its own read, moved the other way by the study
    points on the dog across from it (dog_spots - not the dog's own-read gap, that's the same ratings counted twice)."""
    ml = {}
    for c in cands:
        if c.get("league") != "nhl" and c.get("market") == "ml":
            ml.setdefault(c["game_id"], []).append(c)
    for pair in ml.values():
        if len(pair) != 2:
            continue
        fav, dog = sorted(pair, key=lambda c: c["odds"])
        if fav["odds"] >= 0 or dog["odds"] < 100 or fav.get("w_p") is not None or fav.get("edge_own") is None:
            continue
        pts = dog_spots({**dog, "west_trip_dog": False})   # (10/11 bug sweep: the West Coast road favorite already
        #   carries its +2 on its own read (weigh_west_coast_road_fav), and the home dog's -2 for the same fact came
        #   back here as +1 more on the favorite - the one study counted twice, +3 instead of +2. One factor, once.)
        if not pts:
            continue
        lift = max(-FAV_CAP, min(FAV_CAP, -FAV_PER_PT * pts))
        fav["opp_dog_pts"] = round(pts, 2)
        fav["w_p"] = round(min(0.95, max(0.05, (fav["edge_own"] + 1) / fav["dec"] + lift)), 4)


NBA_FAV_W = {             # 10/22 NBA favorite study (-150..-100 at the close, train 2018-22 / blind 2023-26; the band
    "star_back": -0.03,   # itself -5.7% / -6.5%): its top-5 man back after 2+ missed -29.9% / -21.4% (0 of 3); played
    "last_ot": -0.03,     # OT last game -18.7% / -35.5%; missing its own top-2 man -11.7% / -17.0% (0 of 3); the
    "own_top2_out": -0.02,   # opponent missing ITS top-2 man -7.1% / -14.4% (0 of 3 - the books over-move); 2+ more days
    "opp_top2_out": -0.02,   # rest -6.8% / -16.1%; off a 20+ win +7.5% / +14.4%; at a home dog in its games 31-60
    "more_rest": -0.02,      # +2.8% / +5.7% (3 of 3). The study 10/21 #5: the NBA own read loses to the close every
    "off_blowout": 0.02,     # season - so the NBA favorite's read starts from the books' no-vig price, these weights
    "home_dog_mid": 0.02,    # move it (inside FAV_CAP). Weights, never a trigger (the owner: "wire everything as weights").
    "faster": -0.02,         # 🏀 11/3 FABLE NBA deep dive (NBA_PACE_GAP): the favorite 4+ possessions a game faster than
    #                          the dog over the last 10 - -12.7% in the band (train 4 of 5 down, held 3 of 3), the same at
    #                          the last-20 / season-to-date windows, every side -10.5% (0 of 5 train up, z -4.2).
    "home_after_trip": -0.02,   # 🏀 11/3 FABLE NBA deep dive (s2 / s7 b): the favorite in its FIRST HOME GAME after a 4+ game
    #                          trip - -22.4% in the band on 117 (train -20.8%, 0 of 5 up; held -15.5 / -11.9 / -43.9%; the
    #                          open -24.2%), every favorite -10.8% after a 4-game trip vs -3.3% mid-homestand; the home DOG
    #                          after a 4+ trip is the built 10/21 -2 (the same fact's other side; the 10/30 favorite study
    #                          had -20.3% / -28.3% on 83 / 37 and called it n-short - 117 now, 8 of 8 seasons down).
}


NBA_OPP_TOP2_OFF_FROM = "2026-11-16"   # 🏀 11/15 FABLE FULL ENGINE AUDIT (results/studies/audit_1115/s5): THE "OPPONENT MISSING
#   A TOP-2 MAN" FADE (-2 on an NBA favorite's weighed read, the 10/22 study: -7.1% / -14.4%, "the books over-move") IS
#   OFF for games from this Pacific day. Three reads against it: (1) its live tag - "NBA fav vs a team missing a top-2
#   man (fade)" - has the faded favorites 39-13 +4.3% on 52: past 50 with the fade's side WINNING (the judge that took
#   the college hoops early road dog fade off 11/9 and the NBA early spread fade off 11/13); (2) re-read on every NBA
#   close 2018-26 from the box scores (top-2 by minutes, 10+ games in): the -150..-101 favorite across a team missing
#   one -5.9% on 493 against -5.2% for every favorite in the band (a random 493 as bad 854 times in 2,000; train -2.6% /
#   held -11.6% - it flips; missing BOTH the favorite went +14.5% on 52; any price -4.6% on 2,671 vs -3.8%); (3) the
#   11/12 deep program: the close has a missing top scorer exactly (the side across won 60.1% vs a close of 60.0% on
#   2,210). And with the 11/13 weighed-under lean rule the -2 was a BLOCK: every NBA favorite across a short-handed
#   team read 2 under the market and could not even be a lean. The fact still rides on the read at weight 0, so the
#   tracker's tag keeps logging it. "own_top2_out" (the favorite missing its OWN man) stays: live 21-12 -9.8% on 33,
#   the right way - judge at 50. "9999" = the -2 back.


def nba_fav_facts(fav, dog):
    """Which of the 10/22 NBA favorite weights apply: {key: weight}."""
    mo = fav.get("dog_more") or {}
    w = {}
    if mo.get("last_ot"):
        w["last_ot"] = NBA_FAV_W["last_ot"]
    if mo.get("rest") is not None and mo.get("opp_rest") is not None and mo["rest"] - mo["opp_rest"] >= 2:
        w["more_rest"] = NBA_FAV_W["more_rest"]
    if (mo.get("last_margin") or 0) >= 20:
        w["off_blowout"] = NBA_FAV_W["off_blowout"]
    n = dog.get("season_games")
    if dog.get("home") and n is not None and NBA_DOG_HOME_FADE[0] <= n + 1 <= NBA_DOG_HOME_FADE[1]:
        w["home_dog_mid"] = NBA_FAV_W["home_dog_mid"]
    for k in ("star_back", "own_top2_out", "opp_top2_out"):
        if fav.get(k):
            w[k] = 0.0 if k == "opp_top2_out" and pt_day(fav) >= NBA_OPP_TOP2_OFF_FROM else NBA_FAV_W[k]
            #   (11/15 audit: the fact stays on the read for the tracker's tag; its weight is 0 from that day)
    if mo.get("pace") is not None and mo.get("opp_pace") is not None and mo["pace"] - mo["opp_pace"] >= NBA_PACE_GAP:
        w["faster"] = NBA_FAV_W["faster"]                    # (11/3 FABLE NBA deep dive - the fast favorite)
    if fav.get("home") and (mo.get("home_after_trip") or 0) >= 4:
        w["home_after_trip"] = NBA_FAV_W["home_after_trip"]  # (11/3 - the favorite's first home game after a 4+ trip)
    return w


def mark_nba_favorites(cands):
    """🏀 Every NBA moneyline favorite gets its WEIGHED read (w_p): the books' no-vig price (the 10/21 study: the NBA
    own read loses to the close every season, worst in a team's first 10 games) moved by the 10/22 favorite weights
    (NBA_FAV_W, capped FAV_CAP). Leans read it too (read_of), so an NBA lean follows the books plus the studies."""
    ml = {}
    for c in cands:
        if c.get("league") == "nba" and c.get("market") == "ml":
            ml.setdefault(c["game_id"], []).append(c)
    try:
        cur = sports_nba_roster.cached()
    except Exception:                                        # noqa: BLE001
        cur = None
    for pair in ml.values():
        if len(pair) != 2:
            continue
        fav, dog = sorted(pair, key=lambda c: c["odds"])
        if fav["odds"] >= 0 or dog["odds"] < 100 or fav.get("p_market") is None:
            continue
        if cur:
            try:
                fav["own_top2_out"] = sports_nba_roster.top_out(cur, fav.get("team_id"), 2)
                fav["opp_top2_out"] = sports_nba_roster.top_out(cur, dog.get("team_id"), 2)
                fav["star_back"] = sports_nba_roster.returning(cur, fav.get("team_id"), fav.get("start") or "")
            except Exception as e:                           # noqa: BLE001 - facts are extra, never block the board
                print(f"nba favorite facts failed: {str(e)[:60]}")
        w = nba_fav_facts(fav, dog)
        lift = max(-FAV_CAP, min(FAV_CAP, sum(w.values())))
        fav["nba_fav_w"] = w
        fav["w_p"] = round(min(0.95, max(0.05, fav["p_market"] + lift)), 4)


NCAAF_FAV_OFF_LOSS = -0.03   # 10/14 study: a college moneyline favorite -101..-150 coming off a LOSS won 44.4% blind
#                              where its price said 53.1% - -14.2% train (232) / -19.5% blind (223), down 8 of 9 seasons;
#                              home ones 9 of 9. The dog's "favorite lost its last" +2 already moves this read -1; this
#                              adds 3 more (the read's total lift stays inside FAV_CAP). A weight, never a trigger.


def weigh_ncaaf_fav_off_loss(cands):
    """A college favorite (-101..-150) whose last game was a loss: its weighed read goes down by NCAAF_FAV_OFF_LOSS,
    on top of what weigh_favorites already took, the whole lift capped at FAV_CAP."""
    for c in cands:
        if c.get("league") != "ncaaf" or c.get("market") != "ml" or not (-150 <= c.get("odds", 0) <= -101):
            continue
        if (c.get("dog_ctx") or {}).get("won") is not False or c.get("edge_own") is None or not c.get("dec"):
            continue
        own = (c["edge_own"] + 1) / c["dec"]
        base = c["w_p"] if c.get("w_p") is not None else own
        c["w_p"] = round(min(0.95, max(0.05, max(own - FAV_CAP, base + NCAAF_FAV_OFF_LOSS))), 4)
        c["fav_off_loss"] = True
        c["reasons"] = c["reasons"] + ["college favorite off a loss - those lose to their price (8 of 9 seasons)"]


NCAAF_FAV_SPOT_W = 0.03   # 10/17 college lock hunt ("rule A"): an FBS favorite -101..-150 off a WIN, its opponent off a
#                           LOSS, and our ratings (Elo + home edge) have the favorite as the better team - 176 picks,
#                           64.2% vs 53.2%, +15.7%, up 9 of 9 seasons, blind 60-29 +21.7%, 2026 10-3. The best of ~12k
#                           mined cells, so a WEIGHT, never a trigger (the owner, 10/17: "put units on it - but a dog off
#                           a loss doesn't always mean they're going to lose, I don't want an automatic rule"): it lifts
#                           the favorite's weighed read 3 points, the whole lift capped at FAV_CAP; it only carries units
#                           when the engine's FULL read then beats the price.


def weigh_ncaaf_fav_form_spot(cands):
    """Rule A as a weight: the favorite's weighed read goes UP by NCAAF_FAV_SPOT_W (capped at own + FAV_CAP)."""
    for c in cands:
        if c.get("league") != "ncaaf" or c.get("market") != "ml" or not (-150 <= c.get("odds", 0) <= -101):
            continue
        x = c.get("dog_ctx") or {}
        if x.get("won") is not True or x.get("opp_won") is not False or (c.get("elo_edge") or 0) <= 0:
            continue
        if c.get("edge_own") is None or not c.get("dec"):
            continue
        own = (c["edge_own"] + 1) / c["dec"]
        base = c["w_p"] if c.get("w_p") is not None else own
        c["w_p"] = round(min(0.95, max(0.05, min(own + FAV_CAP, base + NCAAF_FAV_SPOT_W))), 4)
        c["fav_form_spot"] = True
        c["reasons"] = c["reasons"] + ["off a win vs a team off a loss, and the better-rated team (9 of 9 seasons)"]


NCAAF_FAV_QB3_W = -0.02   # 🏈 11/7 DAILY STUDIES (results/studies/daily_1107/s1_s2_s3_gap.py + s1b_followups.py; SPORTS_
NCAAF_FAV_QB3_N = 3       # FINDINGS "11/7 - DAILY STUDIES"): a college football favorite -101..-250 that has already used 3+
NCAAF_FAV_QB3_BAND = (-250, -101)   # quarterbacks this season (its top passer, 8+ attempts, in the box scores) lost to
#                           its close -27.4% on 73 (2021-26; train 2021-22 -20.0%, 0 of 2 up; held 2023 -19.0 / 2024 -35.7 /
#                           2025 -71.8 = 3 of 3 down, 2026 +8.7% on 3), won 42.7% where the no-vig said 56.5% and our read
#                           56.1%; the paid history's FIRST FAIR number -24.2% on 57, ATS -30.1% on 71; the dose: 1 QB -3.9%,
#                           2 QBs -1.4%, 3 -27.4%; -101..-150 -43.1% on 48. The NFL doesn't agree (-0.2% on 49), and it
#                           was picked from a ~60-cell QB table (z -2.8), so a SMALL weight: -2 points on the favorite's
#                           weighed read (floor own - FAV_CAP), never a trigger; unknown (under 2 box games) = 0; FBS v
#                           FBS only (fbs_game not False - the study's rows; 11/7 the FCS slate has ~20 3-QB sides).
#                           (The same study: a QB change in itself is NOT overrated by the ratings - read 42.8% / won
#                           42.6% on 817 sides; the dog after a change +7.9% on 292 - so nothing else moves.)


def weigh_ncaaf_fav_qb_carousel(games, cands):
    """🏈 11/7: a college favorite -101..-250 on its 3rd+ quarterback this season (sports_absences.qbs_used): its weighed
    read goes down NCAAF_FAV_QB3_W (floor own - FAV_CAP) and the side carries qb_carousel = {n, names}."""
    fav = [c for c in cands if c.get("league") == "ncaaf" and c.get("market") == "ml"
           and NCAAF_FAV_QB3_BAND[0] <= c.get("odds", 0) <= NCAAF_FAV_QB3_BAND[1]]
    if not fav:
        return
    import sports_absences
    for c in fav:
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        team = g.get(c.get("side") or "")
        try:
            q = sports_absences.qbs_used(games, "ncaaf", team, start) if team and start else None
        except Exception:                                    # noqa: BLE001 - unknown = no weight, never a blocked board
            q = None
        if not q or q["n"] < NCAAF_FAV_QB3_N or c.get("edge_own") is None or not c.get("dec"):
            continue
        if c.get("fbs_game") is False:
            continue                                         # (the proof is FBS v FBS - FCS rosters churn QBs all year)
        own = (c["edge_own"] + 1) / c["dec"]
        base = c["w_p"] if c.get("w_p") is not None else own
        c["w_p"] = round(min(0.95, max(0.05, max(own - FAV_CAP, base + NCAAF_FAV_QB3_W))), 4)
        c["qb_carousel"] = {"n": q["n"], "names": q["names"]}


NBA_FAV_STAR_DUD_W = -0.01   # 🏀 11/8 DAILY STUDIES (results/studies/daily_1108/s4_s7_pros_hoops.py S7 / S7x + s7b_star_
NBA_FAV_STAR_DUD_BAND = (-250, -101)   # dud_robust.py; SPORTS_FINDINGS "11/8 - DAILY STUDIES"): an NBA favorite -101..-250
#                           facing a team whose top scorer (18+ a game this season) shot under 35% on 15+ shots in its last
#                           game lost to its close -11.9% on 350 (2016-26; train 2016-22 -10.8%, 0 of 5 seasons up; held
#                           2023 -12.4 / 2024 -13.2 / 2025 -17.7 = 3 of 3 down) vs -4.2% for every such favorite; the same
#                           games ATS: the dud team covers 55% (+5.7% on 1,159, train 5 of 5 up). ESPN's open -6.9% on 131
#                           (2 of 3 down). The cuts hold at a 15 / 18 / 22 ppg star, home and road, -101..-150 -20.3%;
#                           it lives after a dud the team LOST (-15.5% vs -4.5% after a win) and in Jan-Apr (-18.6%) -
#                           Oct-Dec is only -1.8% (train +3.6%), and the <30% dose is no deeper (-8.8%). ~190 cells looked
#                           at (z -2.7) - a SMALL weight: -1 point on the favorite's weighed read (floor own - FAV_CAP),
#                           never a trigger; no box scores / the dud box isn't the team's last game = unknown = 0.


def weigh_nba_fav_vs_star_dud(games, cands):
    """🏀 11/8: an NBA moneyline favorite -101..-250 across from a team whose top scorer just shot under 35% on 15+
    (sports_nba_roster.star_dud): its weighed read goes down NBA_FAV_STAR_DUD_W (floor own - FAV_CAP) and the side carries
    opp_star_dud = {name, ppg, fgm, fga}. The dud box must be the opponent's LAST finished game (a stale box = unknown)."""
    fav = [c for c in cands if c.get("league") == "nba" and c.get("market") == "ml"
           and NBA_FAV_STAR_DUD_BAND[0] <= c.get("odds", 0) <= NBA_FAV_STAR_DUD_BAND[1]]
    if not fav:
        return
    import sports_nba_roster
    for c in fav:
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        opp = g.get("away" if c.get("side") == "home" else "home")
        if not opp or not start or c.get("edge_own") is None or not c.get("dec"):
            continue
        try:
            d = sports_nba_roster.star_dud(opp, start)
        except Exception:                                    # noqa: BLE001 - unknown = no weight, never a blocked board
            d = None
        if not d:
            continue
        later = [x for k, x in (games or {}).items() if (str(k).startswith("nba:") or x.get("league") == "nba")
                 and x.get("status") == "final" and str(opp) in (str(x.get("home")), str(x.get("away")))
                 and d["start"] < str(x.get("start") or "") < start]
        if later:
            continue                                         # (the box we hold isn't their last game - never a guess)
        own = (c["edge_own"] + 1) / c["dec"]
        base = c["w_p"] if c.get("w_p") is not None else own
        c["w_p"] = round(min(0.95, max(0.05, max(own - FAV_CAP, base + NBA_FAV_STAR_DUD_W))), 4)
        c["opp_star_dud"] = {k: d[k] for k in ("name", "ppg", "fgm", "fga")}


NHL_FAST_START_FAV_W = -0.01      # 🏒 11/9 daily study 5 (results/studies/daily_1109/s5_s6_s8_periods.py + s5b): the NHL
NHL_FAST_START_EXCESS = 0.25      # favorite -101..-250 that wins FIRST PERIODS more than its whole goal differential says
NHL_FAST_START_GAMES = 10         # (1st-period goal diff a game minus a third of its goal diff a game, +0.25+, 10+ line-
NHL_FAST_START_BAND = (-250, -101)   # scored games this season) lost -9.2% on 695 at the close (train 1 of 5 up, held
#                                   2023-25 -9.7%, 3 of 3 down; 2026 -16.7% on 17; ESPN's open -8.8%, 3 of 3 down) vs -3.1%
#                                   for the favorites near 0; the dose +0.15 -6.3% / +0.25 -9.2% / +0.35 -14.5%. Picked from
#                                   ~55 cells at z -2.8, so SMALL: -1 point on the favorite's weighed read (floor own -
#                                   FAV_CAP), never a trigger; under 10 line-scored games = unknown = 0. The slow-starter
#                                   dog, the extra-time record and the NBA quarters were DEAD in the same study.


def nhl_first_period_excess(games, team, start):
    """The team's 1st-period goal differential a game minus a third of its whole goal differential a game, over this
    season's line-scored regular-season finals before `start` (NHL_FAST_START_GAMES+), or None."""
    try:
        sched, _ = _sched(games)
        start = str(start or "")
        season0 = f"{int(start[:4]) if int(start[5:7]) >= 7 else int(start[:4]) - 1}-07-01"
        n = p1 = tot = 0
        for st_, x in sched.get(("nhl", team), []):
            if st_ >= start:
                break
            if st_ < season0 or x.get("status") != "final" or str(x.get("stype") or "2") != "2":
                continue
            try:
                lh = [int(v) for v in str(x.get("ls_home") or "").split(",") if v != ""]
                la = [int(v) for v in str(x.get("ls_away") or "").split(",") if v != ""]
                hs, as_ = float(x["home_score"]), float(x["away_score"])
            except (KeyError, TypeError, ValueError):
                continue
            if len(lh) < 3 or len(la) < 3:
                continue
            sg = 1 if str(x.get("home")) == str(team) else -1
            n += 1
            p1 += sg * (lh[0] - la[0])
            tot += sg * (hs - as_)
        if n < NHL_FAST_START_GAMES:
            return None
        return round(p1 / n - tot / n / 3, 3)
    except (TypeError, ValueError, KeyError):
        return None


def weigh_nhl_fast_starter_fav(games, cands):
    """🏒 11/9: an NHL moneyline favorite -101..-250 whose 1st-period excess (nhl_first_period_excess) is
    NHL_FAST_START_EXCESS+: its weighed read goes down NHL_FAST_START_FAV_W (floor own - FAV_CAP); c['p1_excess']."""
    for c in cands:
        if c.get("league") != "nhl" or c.get("market") != "ml":
            continue
        if not NHL_FAST_START_BAND[0] <= c.get("odds", 0) <= NHL_FAST_START_BAND[1]:
            continue
        g = (games or {}).get(c.get("game_id")) or {}
        team, start = g.get(c.get("side")), str(g.get("start") or c.get("start") or "")
        if not team or not start or c.get("edge_own") is None or not c.get("dec"):
            continue
        ex = nhl_first_period_excess(games, team, start)
        if ex is None:
            continue
        c["p1_excess"] = ex
        if ex < NHL_FAST_START_EXCESS:
            continue
        own = (c["edge_own"] + 1) / c["dec"]
        base = c["w_p"] if c.get("w_p") is not None else own
        c["w_p"] = round(min(0.95, max(0.05, max(own - FAV_CAP, base + NHL_FAST_START_FAV_W))), 4)
        c["nhl_fast_start_fav"] = True


NCAAB_AWAY_FAV_W = -0.03          # 🏀 11/3 COLLEGE HOOPS (B), study 4/5 (results/studies/cbb_1103_b/s4b_away_fav_novdec.py):
NCAAB_AWAY_FAV_BAND = (-150, -101)  # a college hoops moneyline favorite -101..-150 AWAY FROM HOME (true road or a neutral
NCAAB_AWAY_FAV_MONTHS = ("11", "12")  # site) in November-December lost to its close -11.6% on 1,097 (train 2018-22 -10.9%,
#                                   0 of 5 seasons up; held out 2023-25 -12.8%, 0 of 3; every season 2018-25 down; the OPEN
#                                   2023-25 -11.4%) vs -3.0% for the same favorites Jan-Mar and +0.6% at home Nov-Dec; ATS
#                                   the same side -11.1%. Non-conference games carry it (-13.0% on 963, 8 of 8 down). The
#                                   10/30 November study's games-1-3 lead was the front of this. A WEIGHT on the favorite's
#                                   read (-3 points - about half the gap), never a trigger; the whole lift stays in FAV_CAP.


def ncaab_away_fav(games, c):
    """A college hoops moneyline favorite -101..-150 playing away from home (road or a neutral site) in Nov-Dec."""
    if c.get("league") != "ncaab" or c.get("market") != "ml":
        return False
    if not (NCAAB_AWAY_FAV_BAND[0] <= c.get("odds", 0) <= NCAAB_AWAY_FAV_BAND[1]):
        return False
    g = (games or {}).get(c.get("game_id")) or {}
    start = str(g.get("start") or c.get("start") or "")
    try:
        month = (datetime.fromisoformat(start.replace("Z", "+00:00")) - timedelta(hours=5)).strftime("%m")
    except ValueError:
        return False
    away = c.get("side") == "away" or str(g.get("neutral")) == "1"
    return month in NCAAB_AWAY_FAV_MONTHS and away


def weigh_ncaab_away_fav(games, cands):
    """The Nov-Dec college hoops favorite away from home: its weighed read goes down NCAAB_AWAY_FAV_W (floor own - FAV_CAP)."""
    for c in cands:
        if not ncaab_away_fav(games, c) or c.get("edge_own") is None or not c.get("dec"):
            continue
        own = (c["edge_own"] + 1) / c["dec"]
        base = c["w_p"] if c.get("w_p") is not None else own
        c["w_p"] = round(min(0.95, max(0.05, max(own - FAV_CAP, base + NCAAB_AWAY_FAV_W))), 4)
        c["ncaab_away_fav"] = True
        c["reasons"] = c["reasons"] + ["a small favorite away from home in Nov-Dec - those lose to their price (8 of 8 seasons)"]


NCAAB_EFF_FAV_W = -0.03           # 🏀 11/3 DEEP: COLLEGE HOOPS EFFICIENCY MODEL (results/studies/deep_cbb_model/s_slight_fav.py,
NCAAB_EFF_FAV_GAP = 0.03          # sports_cbb_eff): a college hoops -101..-150 moneyline favorite whose efficiency read (tempo-
NCAAB_EFF_FAV_BAND = (-150, -101)  # free, opponent / venue adjusted, our own box scores) sits 3+ points UNDER the price's no-vig
#                                   lost -9.6% on 2,338 at the close 2018-25 (train -9.5%, 0 of 5 seasons up; held out -9.7%,
#                                   0 of 3; EVERY season down; the open -5.1%, 0 of 3; ratings 2 nights stale -8.3%, 0 of 8;
#                                   the old Elo read in the same seat -7.5%, 0 of 8) vs -0.6% when the read agrees within 3
#                                   and -4.5% for every slight favorite; outside the Nov-Dec away weight -8.0% too. A WEIGHT on
#                                   the favorite's read (-3 points, about the gap), never a trigger; stacks with the away
#                                   weight inside FAV_CAP. The model itself does NOT beat the close - it is a filter, not a read.


def weigh_ncaab_eff_fav(games, cands):
    """The college hoops slight favorite the efficiency ratings read 3+ points under its price: weighed read -3 (floor
    own - FAV_CAP). Sets c['eff_p'] (the ratings' chance for the side) on every college hoops moneyline side it reads."""
    picks = [c for c in cands if c.get("league") == "ncaab" and c.get("market") == "ml"
             and c.get("p_market") is not None and c.get("edge_own") is not None and c.get("dec")]
    if not picks:
        return
    try:
        import sports_cbb_eff
        reads = sports_cbb_eff.read_many(games, {c["game_id"] for c in picks})
    except Exception as e:                                   # noqa: BLE001 - no read = no weight, never a blocked board
        print(f"cbb efficiency weight skipped: {str(e)[:80]}")
        return
    for c in picks:
        r = reads.get(c["game_id"])
        if not r:
            continue
        p = r["p_home"] if c.get("side") == "home" else 1 - r["p_home"]
        c["eff_p"] = round(p, 4)
        if p < 0.5 and "the stronger team" in (c.get("reasons") or []):   # 🏀 11/4: the efficiency read (the honest
            c["reasons"] = [x for x in c["reasons"] if x != "the stronger team"]   # college hoops ratings) has the other
            #                                              side better on this floor - never "the stronger team" (South
            #                                              Dakota: eff 40% at home, the Elo's stale +36 said 'stronger')
        if not (NCAAB_EFF_FAV_BAND[0] <= c.get("odds", 0) <= NCAAB_EFF_FAV_BAND[1]) or p - c["p_market"] > -NCAAB_EFF_FAV_GAP:
            continue
        own = (c["edge_own"] + 1) / c["dec"]
        base = c["w_p"] if c.get("w_p") is not None else own
        c["w_p"] = round(min(0.95, max(0.05, max(own - FAV_CAP, base + NCAAB_EFF_FAV_W))), 4)
        c["ncaab_eff_fav"] = True
        c["reasons"] = c["reasons"] + ["our efficiency ratings have this one a lot closer than the price - favorites "
                                       "like that lost to their price 8 of 8 seasons"]


NCAAB_RUBBER_W = 2       # 🏀 11/3 COLLEGE HOOPS (B), study 2 (s2_revenge.py / s6_followups.py): the DOG in a RUBBER MATCH -
#                          the third meeting of a season after the teams split the first two (regular season, nearly all
#                          conference tournaments) - lost to its close -22.1% on 457 (train -25.1%, 0 of 5 up; held out
#                          -17.6%, 0 of 3; the OPEN -22.5%) vs -9.6% for every March neutral-site dog; +150..+220 -35.1%,
#                          neutral -20.0%, home / road -31.8%. -2 on the dog's study points (dog_spots) - so the favorite
#                          across reads +1 (weigh_favorites) - a weight, never a trigger. The college hoops Dog is off.


NCAAB_SKID = 5           # 🏀 11/3 COLLEGE HOOPS (B), study 4 (s4_form_vs_rating.py / s4c_cold_dog.py): a college hoops DOG on a
#                          5+ game losing streak this season lost to its close -20.0% on 1,127 (Jan-Mar -22.6% on 970: train
#                          -24.8% 0 of 5 up, held out -19.3% 0 of 3; the OPEN -20.9%) vs -8.4% for every Jan-Mar dog - in every
#                          price band (+100..+159 -19.4% vs -4.6%, +160..+249 -20.2% vs -9.0%, +250..+350 -29.8% vs -9.8%);
#                          at home -25.8% (0 of 5 / 0 of 3). The dose is ragged (a 4-game skid +8.0%, 6-7 held out flat) and
#                          November-December is flat (-3.8% on 157) - so the NBA's size, -2 (COLD_DOG_PTS), a weight inside
#                          STUDY_CAP, never a gate. (The 10/25 sweep read college hoops cold dogs 'mixed' on 27 gated dogs.)


def mark_ncaab_rubber(games, cands):
    """College hoops dog facts from this season's finals (one pass): rubber_dog - the two teams met exactly twice before
    (regular season) and split 1-1; ncaab_skid - this side's current losing streak."""
    hoops = [c for c in cands if c.get("league") == "ncaab" and c.get("market") == "ml" and c.get("odds", 0) >= 100]
    if not hoops:
        return
    meet, team_games = {}, {}
    for x in (games or {}).values():
        if x.get("league", "ncaab") != "ncaab" or x.get("status") != "final" or str(x.get("stype") or "2") != "2":
            continue
        try:
            hs, as_ = float(x["home_score"]), float(x["away_score"])
        except (KeyError, TypeError, ValueError):
            continue
        st_, h, a = x.get("start") or "", x.get("home"), x.get("away")
        meet.setdefault(frozenset((h, a)), []).append((st_, h if hs > as_ else a))
        team_games.setdefault(h, []).append((st_, hs > as_))
        team_games.setdefault(a, []).append((st_, as_ > hs))
    for c in hoops:
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        if len(start) < 7:
            continue
        y = int(start[:4]) if int(start[5:7]) >= 7 else int(start[:4]) - 1
        lo = f"{y}-07-01"
        prior = [w for s, w in sorted(meet.get(frozenset((g.get("home"), g.get("away"))), [])) if lo <= s < start]
        if len(prior) == 2 and prior[0] != prior[1]:
            c["rubber_dog"] = True
        mine = [w for s, w in sorted(team_games.get(g.get(c.get("side")), [])) if lo <= s < start]
        c["ncaab_skid"] = next((i for i, w in enumerate(reversed(mine)) if w), len(mine))


NCAAB_TOP_OUT_PTS = 2    # 🏀 11/3 DEEP - COLLEGE HOOPS ROSTERS (results/studies/deep_cbb_roster/s3*.py, s6_combos.py,
NCAAB_TOP_OUT_FAV_W = -0.02   # s7_final.py; sports_ncaab_roster.top_out): the team's TOP SCORER (its leader in points a
NCAAB_TOP_OUT_SPREAD_W = 0.03  # game this season, 3+ games, 20+ minutes a game) MISSED ITS LAST GAME (not in that box -
NCAAB_TOP_OUT_FAV_BAND = (-250, -101)   # known before tip). The close under-prices it: the team falls short by 0.94
#                          points (z -3.35) / 4.3 win-% points (z -4.04), every season 2022-25 (-1.03 / -0.88 / -1.11 /
#                          -0.76); the flagged dog -20.5% on 617 vs -5.7% (0 of 4 seasons at the base; ESPN's open -20.7% vs
#                          -7.9%), the flagged favorite -101..-250 -7.8% vs -4.0%, the flagged side ATS -10.8% on 1,521 vs
#                          -4.4% (0 of 4); the favorite ACROSS a flagged dog +5.0% on 474 (not a play by itself). It holds
#                          INSIDE every existing college hoops flag (skid, 'lost / won', the favorite lost its last) - new
#                          information. Only the top scorer (the 2nd scorer missing: nothing). Weights, never triggers, all
#                          under the gap: -2 on the dog's study points (so the favorite across reads +1, weigh_favorites),
#                          -2 on a flagged favorite's weighed read (floor own - FAV_CAP), -0.03 on a flagged spread side's
#                          rank (~3 points of cover chance; the study gap is ~6). No box for the last game = unknown = 0.


def mark_ncaab_top_out(games, cands):
    """College hoops sides whose top scorer missed the team's last game (sports_ncaab_roster.top_out, from this
    season's box scores): top_out on that side, opp_top_out on the other; the side across gets the fact as a reason."""
    hoops = [c for c in cands if c.get("league") == "ncaab" and c.get("market") in ("ml", "spread")]
    if not hoops:
        return
    import sports_ncaab_roster
    seen = {}
    for c in hoops:
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        for side in ("home", "away"):
            key = (c.get("game_id"), side)
            if key not in seen:
                try:
                    seen[key] = sports_ncaab_roster.top_out(games, g.get(side), start) if g.get(side) else None
                except Exception:                                    # noqa: BLE001
                    seen[key] = None
        me = seen.get((c.get("game_id"), c.get("side")))
        op = seen.get((c.get("game_id"), "away" if c.get("side") == "home" else "home"))
        if me and me["out"]:
            c["top_out"] = True
            c["top_out_who"] = (me["name"], me["ppg"])
            c["top_out_run"] = me.get("run") or 1                # (11/4 EXPERT: games missed running - 5+ = one more point)
        if op and op["out"]:
            c["opp_top_out"] = True
            c["opp_top_out_who"] = (op["name"], op["ppg"])     # (11/23: the card says who - sports_card_sell.sell_facts)
            c["reasons"] = c.get("reasons", []) + [f"their top scorer {op['name']} ({op['ppg']} a game) missed their "
                                                    "last game - the books under-price that (4 of 4 seasons)"]


def weigh_ncaab_top_out(cands):
    """A college hoops moneyline favorite -101..-250 whose OWN top scorer missed its last game: its weighed read goes
    down NCAAB_TOP_OUT_FAV_W (floor own - FAV_CAP). (The favorite ACROSS a flagged dog already reads +1 through the
    dog's -2 in weigh_favorites - one factor, once.)"""
    for c in cands:
        if c.get("league") != "ncaab" or c.get("market") != "ml" or not c.get("top_out"):
            continue
        if not (NCAAB_TOP_OUT_FAV_BAND[0] <= c.get("odds", 0) <= NCAAB_TOP_OUT_FAV_BAND[1]):
            continue
        if c.get("edge_own") is None or not c.get("dec"):
            continue
        own = (c["edge_own"] + 1) / c["dec"]
        base = c["w_p"] if c.get("w_p") is not None else own
        c["w_p"] = round(min(0.95, max(0.05, max(own - FAV_CAP, base + NCAAB_TOP_OUT_FAV_W))), 4)
        c["ncaab_top_out_fav"] = True


def ncaab_top_out_spread_w(c):
    """The 11/3 DEEP rank weight: a college hoops SPREAD side whose top scorer missed its last game (a fade, never a gate)."""
    if c.get("league") == "ncaab" and c.get("market") == "spread" and c.get("top_out"):
        return -NCAAB_TOP_OUT_SPREAD_W
    return 0.0


NCAAB_TOP_OUT_RANK_OFF_FROM = "2026-12-12"   # ⚖️ 12/11 - THE TRACKER'S JUDGE (the weight's own rule, written 11/3 in its
#   SPORTS_FINDINGS entry: "judge at 50: the flagged dogs at or above -6% (or the spread side covering 50%+) = the
#   weights come off" - the 12/6 read called it "built with no judge of its own"; the rule sat in the findings file, not
#   in a code comment). The tag "college hoops spread side, top scorer missed its last game (fade)": the first 50
#   graded flagged sides COVERED 26-24 (52.0%), all 58 to 12/10 31-27 (53.4% - November 15-17, December 16-10). The
#   faded side is not failing its number live. For a game on / after this Pacific day the -0.03 on the flagged side's
#   SPREAD RANK is off (ncaab_top_out_rank_w); the stamp and the tag keep logging. NOT TOUCHED: the ½u spread stack
#   keeps reading the fact both ways (ncaab_spread_stack - the stack play was replayed as a whole and is judged on
#   its own record at 100 graded; a term comes out of it on that replay, never on a rank weight's judge), and the
#   dog's -2 / the favorite's -2 (their tags are at 18 and 16 graded of their 50). With leans gone the rank picks
#   no play, so no play changes. Back on = the five checks on new games. None = the weight as it was built.


def ncaab_top_out_rank_w(c):
    """The flagged spread side's weight as rank_p reads it: ncaab_top_out_spread_w until NCAAB_TOP_OUT_RANK_OFF_FROM,
    0 for a game on / after that Pacific day (⚖️ 12/11, the weight's own judge). The stack never asks this."""
    if NCAAB_TOP_OUT_RANK_OFF_FROM and (pt_day(c) or "") >= NCAAB_TOP_OUT_RANK_OFF_FROM:
        return 0.0
    return ncaab_top_out_spread_w(c)


# 🏀 11/3 DAILY STUDIES, study 7 / 7b (results/studies/daily_1103/s7_nba_after_trade.py, s7b_trade_robust.py;
# SPORTS_FINDINGS "11/3 - DAILY STUDIES"): THE NBA TEAM THAT LOST A ROTATION MAN. A man at 20+ minutes a game over
# his last 10 with the team (5+ played) who turns up in another team's box the same season (a trade, a waiver and a
# signing - the box scores 2016-26 see it, no transaction feed needed): the team that lost him falls short of its
# number for its next 10 games. ATS -12.3% on 556 (games 1-3) / -11.4% on 721 (games 4-10) vs -4.4% for every NBA
# side (train 2016-22 1 of 5 seasons up, held out 2023 / 2024 / 2025 all down); the DOG +100..+350 in games 4-10
# -19.7% on 284 (train 0 of 5 up; held -40.2% / -8.8% / -21.8%; the paid 2020-23 MORNING price -16.5% on 104; games
# 1-10 together -14%), the favorite that lost a man at the band (-5..-9%). It is not the tanking team again: the
# .300-.499 teams carry it (dog -18.3% on 372, ATS 0 of 5 train up), a starter (28+) and a bench man (20-28) both,
# a trade (a new team within 8 days) and a cut both, Nov-Jan and Feb-Apr both. ~85 cells (4 by luck). WEIGHTS inside
# STUDY_CAP / the rank nudge, never a gate: -2 on a flagged NBA dog's study points (so the favorite across reads +1
# through weigh_favorites), -0.03 on a flagged NBA spread side's rank. No box scores this season = unknown = 0.
NBA_LOST_MAN_PTS = 2
NBA_LOST_MAN_SPREAD_W = HOT_W


def mark_nba_lost_man(games, cands):
    """NBA sides that lost a rotation man within their last 10 games (sports_nba_roster.lost_man, this season's box
    scores): lost_man = {name, mpg, games_since} on that side, opp_lost_man on the other (with a fact line)."""
    hoops = [c for c in cands if c.get("league") == "nba" and c.get("market") in ("ml", "spread")]
    if not hoops:
        return
    import sports_nba_roster
    seen = {}
    for c in hoops:
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        for side in ("home", "away"):
            key = (c.get("game_id"), side)
            if key not in seen:
                try:
                    seen[key] = sports_nba_roster.lost_man(g.get(side), start) if g.get(side) and start else None
                except Exception:                                    # noqa: BLE001
                    seen[key] = None
        me = seen.get((c.get("game_id"), c.get("side")))
        op = seen.get((c.get("game_id"), "away" if c.get("side") == "home" else "home"))
        if me:
            c["lost_man"] = dict(me)
        if op:
            c["opp_lost_man"] = dict(op)
            c["reasons"] = c.get("reasons", []) + [f"they just lost {op['name']} ({op['mpg']} minutes a night) to another "
                                                    "team - a team short a rotation man falls short of its number for about "
                                                    "10 games"]


def nba_lost_man_spread_w(c):
    """The 11/3 rank weight: an NBA SPREAD side that lost a rotation man in its last 10 games (a fade, never a gate)."""
    if c.get("league") == "nba" and c.get("market") == "spread" and c.get("lost_man"):
        return -NBA_LOST_MAN_SPREAD_W
    return 0.0


# 🏈 11/4 DAILY STUDY 1 - THE INTERCEPTION-UNLUCKY COLLEGE DOG (results/studies/daily_1104/s1_nfl_int_luck.py + s1b;
# SPORTS_FINDINGS "11/4 - DAILY STUDIES"): a college football dog +100..+350 whose season interception margin (made
# minus thrown a game, from its box scores, 5+ games) runs -0.5 or worse wins MORE than its price says - +20.4% on 277
# at the close 2021-26 (train 2021-23 +16.1%, 3 of 3 seasons up; held out 2024 +42.4% / 2025 +1.9% / 2026 +22.5% on
# 21), +25.1% on 240 at the paid history's FIRST FAIR number, the last-6-game margin +16.3% on 330 / +21.1% first fair;
# home +23.7% / road +17.3%, FBS vs FBS +20.8%, every price band and record band up, the dose steps (-1.0 or worse
# +34.1% on 52); the lucky dog (+0.5 or better) -3.1% = the base, the mid dog -8.8%. The picks are in the record the
# market prices off and not in the team. NOT the NFL (lucky / unlucky NFL dogs sit at the base). A WEIGHT inside
# STUDY_CAP, never a gate: +2 on the flagged college dog's study points; no box scores = unknown = 0.
NCAAF_INT_LUCK_PTS = 2
NCAAF_INT_LUCK_M = -0.5                  # the season INT margin a game at which the dog is 'unlucky'


def mark_ncaaf_int_luck(games, cands):
    """College football moneyline sides: int_unlucky = {margin, games} on a side whose season interception margin runs
    NCAAF_INT_LUCK_M or worse (sports_absences.int_margin - the box scores, 5+ games), with a fact line; int_margin on
    every side the box scores cover (for the card)."""
    fb = [c for c in cands if c.get("league") == "ncaaf" and c.get("market") == "ml"]
    if not fb:
        return
    import sports_absences
    seen = {}
    for c in fb:
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        side = c.get("side")
        key = (c.get("game_id"), side)
        if key not in seen:
            try:
                seen[key] = sports_absences.int_margin(games, "ncaaf", g.get(side), start) if g.get(side) and start else None
            except Exception:                                    # noqa: BLE001
                seen[key] = None
        im = seen[key]
        if not im:
            continue
        c["int_margin"] = im["margin"]
        if im["margin"] <= NCAAF_INT_LUCK_M:
            c["int_unlucky"] = dict(im)
            if c.get("odds", 0) > 0:
                c["reasons"] = c.get("reasons", []) + [
                    f"the picks have gone against them all year ({im['margin']:+.1f} a game over {im['games']} games) - "
                    "that's in the record the price comes off, and these dogs win more than the number says"]


# 🏈 11/10 DAILY STUDIES 4 / 8 (results/studies/daily_1110/s4_s8_yards_luck.py + s4b_yards_luck_dog.py; SPORTS_FINDINGS
# "11/10 - DAILY STUDIES"): THE SCOREBOARD OVER THE YARDS. A team's point margin a game this season minus what its yard
# margin a game says (passing + rushing, both teams' box scores; the slope fit on 2021-22 only - sports_absences.
# yard_luck, 3+ boxed games). A college side 6+ points a game OVER its yards fails its number: ATS -8.6% on 1,192 (train
# 2021-22 0 of 2 up, held out 2023 -8.4 / 2024 -9.9 / 2025 +0.9, 2026 -12.6% on 264; z -3.1), +10 or more -15.1% on 366
# (3 of 3 held out down, 2026 -17.2%) vs -2.4% for the sides within 2; as a dog +100..+350 -12.7% on 328 (6 of 6 seasons
# down, the first fair number -17.0% on 240) vs +3.1%. The NFL says the same ATS (+7 -16.7% on 167, the dog +4 -17.6%
# on 146) on a flat train half - tracked there, not weighed. WEIGHTS, never gates: a college dog flagged -1 on its study
# points (inside STUDY_CAP), a college spread side flagged -0.02 on its rank; unknown (under 3 boxed games) = 0.
YARD_LUCK_CUT = {"ncaaf": 6.0, "nfl": 4.0}   # points a game over the yards = 'lucky' (the NFL cut only feeds the tracker)
NCAAF_YARD_LUCK_PTS = 1
NCAAF_YARD_LUCK_SPREAD_W = 0.02


def mark_football_yard_luck(games, cands):
    """Football moneyline / spread sides: yard_luck = the season's points-over-yards a game (sports_absences.yard_luck)
    and yard_lucky = True at YARD_LUCK_CUT or more - the weights read it in college only (dog_spots / rank_p)."""
    fb = [c for c in cands if c.get("league") in YARD_LUCK_CUT and c.get("market") in ("ml", "spread")]
    if not fb:
        return
    import sports_absences
    seen = {}
    for c in fb:
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        side, lg = c.get("side"), c.get("league")
        key = (c.get("game_id"), side)
        if key not in seen:
            try:
                seen[key] = sports_absences.yard_luck(games, lg, g.get(side), start) if g.get(side) and start else None
            except Exception:                                    # noqa: BLE001
                seen[key] = None
        yl = seen[key]
        if not yl:
            continue
        c["yard_luck"] = yl["luck"]
        if yl["luck"] >= YARD_LUCK_CUT[lg]:
            c["yard_lucky"] = True


def ncaaf_yard_luck_spread_w(c):
    """The 11/10 rank weight: a college football SPREAD side whose scoreboard runs 6+ a game over its yards (a fade)."""
    if c.get("league") == "ncaaf" and c.get("market") == "spread" and c.get("yard_lucky"):
        return -NCAAF_YARD_LUCK_SPREAD_W
    return 0.0


# 🏀 11/3 FABLE - COLLEGE HOOPS SECOND OPINION (results/studies/fable_cbb_1103/, SPORTS_FINDINGS "11/3 - FABLE: COLLEGE
# HOOPS SECOND OPINION"): three market misses the earlier studies never cut, each a WEIGHT inside STUDY_CAP / FAV_CAP /
# the rank nudge, never a trigger. Regular season 2018-26 at ESPN's close, train 2018-22, held out 2023 / 2024 / 2025.
NCAAB_RANKED_TOP = 25         # (1) THE RANKED ROAD TEAM IN NOVEMBER-DECEMBER: a team in the engine's top 25 (its own Elo
NCAAB_RANKED_MIN_GAMES = 3    # among D1 teams with 3+ games this season, the night of the game) on a TRUE road floor in
NCAAB_RANKED_ROAD_MONTHS = ("11", "12")   # Nov-Dec lost to its spread -19.4% on 329 (7 of 8 seasons down, 0 of 3 held
NCAAB_RANKED_ROAD_W = 0.03    # out up; the study's own Elo cut -19.7% on 549, z -4.9; non-conference -21%) vs -4.4%
NCAAB_RANKED_ROAD_DOG = 2     # for every spread side and -9% for an UNRANKED road favorite in the same months - the
#                               ranking is in the price and then some. The home side across covered +10.3% on 329 (3
#                               of 5 train / 2 of 3 held), the home DOG +100..+350 across +14.0% on 146 (3 of 3 held,
#                               the OPEN +30.9%); the ranked road DOG itself -31.1% on 104 (0 of 5 train). January on:
#                               -6.8% (the vig). Weights: the ranked road side's spread rank -0.03 and the home side's
#                               +0.03 (ncaab_fable_spread_w); dog_spots -2 on a ranked road dog / +2 on the home dog
#                               across a ranked road team (so weigh_favorites moves the favorite across the other way).
NCAAB_ATS_GAP = 3.0           # (2) THE HOT-ATS TEAM: both teams 10+ priced finals this season; the side whose average
NCAAB_ATS_GAP_GAMES = 10      # cover margin (margin + its spread) beats the opponent's by 3+ lost ATS -7.4% on 7,258
NCAAB_ATS_GAP_W = 0.03        # (0 of 5 train / 0 of 3 held out up, z -6.6; 16+ games in -9.6%; 8+ gap -11.7%) vs -4.4%,
#                               and -7.6% with NO 4+ cover run (new next to cover_run_w); the side across -1.3%. The
#                               market chases a team's ATS record ~0.6 points too far. Spread rank -0.03 hot / +0.03 cold.
NCAAB_REB_GAP = 6.0           # (3) REBOUNDING (the box scores 2021-26): the side whose season rebound margin trails the
NCAAB_REB_GAP_BIG = 8.0       # opponent's by 6+ a game (both 5+ box games) - the favorite ATS -10.8% on 1,009 (5 of 5
NCAAB_REB_W = 0.02            # seasons down), the -101..-200 favorite ML -17.9% on 368 at 8+ (0 of 2 / 0 of 3, the OPEN
NCAAB_REB_DOG = (1, 2)        # -18.9%); the side that out-rebounds by 8+ as a DOG +10.0% on 397 (4 of 5 up, the open
#                               +8.4%); the cover margin runs with the gap in every bucket (-0.76 .. +0.80 pts). Spread
#                               rank -0.02 (gap -6) / +0.02 (gap +6); dog_spots +1 at +6, +2 at +8, -1 at -6.


def ncaab_ranked_set(games, elo, start):
    """The engine's top-NCAAB_RANKED_TOP college hoops teams before `start`: ratings among D1 teams with
    NCAAB_RANKED_MIN_GAMES+ regular-season finals this season (the games file), or an empty set when it can't tell."""
    if elo is None or not start:
        return set()
    try:
        sched, _ = _sched(games)
        y = int(start[:4]) if int(start[5:7]) >= 7 else int(start[:4]) - 1
        lo = f"{y}-07-01"
        n = {}
        for (lg, t), rows in sched.items():
            if lg != "ncaab":
                continue
            n[t] = sum(1 for st_, x in rows if lo <= st_ < start and x.get("status") == "final" and str(x.get("stype")) == "2")
        pool = sorted(((elo.r.get(t, 1500.0), t) for t, k in n.items() if k >= NCAAB_RANKED_MIN_GAMES), reverse=True)
    except (TypeError, ValueError, KeyError, AttributeError):
        return set()
    if len(pool) < NCAAB_RANKED_TOP:
        return set()
    return {t for _, t in pool[:NCAAB_RANKED_TOP]}


def mark_ncaab_ranked_road(games, cands, elo):
    """Nov-Dec college hoops, a true road game (not neutral): the away team in the engine's top 25 -> ranked_road on
    its sides (ml / spread), vs_ranked_road on the home side's. One ranking per night (cached by the first start)."""
    hoops = [c for c in cands if c.get("league") == "ncaab" and c.get("market") in ("ml", "spread")]
    if not hoops or elo is None:
        return
    top = {}
    for c in hoops:
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        if len(start) < 10 or str(g.get("neutral")) == "1":
            continue
        try:
            month = (datetime.fromisoformat(start.replace("Z", "+00:00")) - timedelta(hours=5)).strftime("%m")
        except ValueError:
            continue
        if month not in NCAAB_RANKED_ROAD_MONTHS:
            continue
        day = start[:10]
        if day not in top:
            top[day] = ncaab_ranked_set(games, elo, start)
        if g.get("away") in top[day]:
            if c.get("side") == "away":
                c["ranked_road"] = True
            elif c.get("side") == "home":
                c["vs_ranked_road"] = True
                c["reasons"] = c["reasons"] + [f"{g.get('away_name') or 'a ranked team'} is a top-25 team on the road in "
                                               "Nov-Dec - those lost to the number 7 of 8 seasons (-19%)"]


def mark_ncaab_ats_gap(games, cands):
    """Both teams NCAAB_ATS_GAP_GAMES+ priced regular-season finals this season (the games file's closing spread):
    ats_gap = this side's average cover margin minus the opponent's."""
    hoops = [c for c in cands if c.get("league") == "ncaab" and c.get("market") in ("ml", "spread")]
    if not hoops:
        return
    try:
        sched, _ = _sched(games)
    except (TypeError, ValueError, KeyError):
        return
    memo = {}

    def mean_cover(team, start):
        key = (team, start[:10])
        if key in memo:
            return memo[key]
        y = int(start[:4]) if int(start[5:7]) >= 7 else int(start[:4]) - 1
        lo = f"{y}-07-01"
        v = []
        for st_, x in sched.get(("ncaab", team), []):
            if not (lo <= st_ < start) or x.get("status") != "final" or str(x.get("stype") or "2") != "2":
                continue
            try:
                sp = float(x["spread_home"])
                m = float(x["home_score"]) - float(x["away_score"])
            except (KeyError, TypeError, ValueError):
                continue
            v.append(m + sp if x.get("home") == team else -m - sp)
        memo[key] = (sum(v) / len(v)) if len(v) >= NCAAB_ATS_GAP_GAMES else None
        return memo[key]
    for c in hoops:
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        side = c.get("side")
        if len(start) < 10 or side not in ("home", "away"):
            continue
        try:
            mine = mean_cover(g[side], start)
            theirs = mean_cover(g["away" if side == "home" else "home"], start)
        except (KeyError, ValueError):
            continue
        if mine is None or theirs is None:
            continue
        c["ats_gap"] = round(mine - theirs, 2)
        if c["ats_gap"] <= -NCAAB_ATS_GAP:
            c["reasons"] = c["reasons"] + [f"the other side has beaten its spreads by {theirs - mine:.1f} more a game this "
                                           "season - the market chases that too far (8 of 8 seasons)"]


def mark_ncaab_reb(games, cands):
    """reb_gap = this side's season rebound margin minus the opponent's (sports_ncaab_roster.reb_margin, both 5+ box games)."""
    hoops = [c for c in cands if c.get("league") == "ncaab" and c.get("market") in ("ml", "spread")]
    if not hoops:
        return
    try:
        import sports_ncaab_roster as nr
    except Exception:                                        # noqa: BLE001
        return
    for c in hoops:
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        side = c.get("side")
        if len(start) < 10 or side not in ("home", "away"):
            continue
        try:
            mine = nr.reb_margin(g[side], start)
            theirs = nr.reb_margin(g["away" if side == "home" else "home"], start)
        except Exception:                                    # noqa: BLE001
            continue
        if mine is None or theirs is None:
            continue
        c["reb_gap"] = round(mine - theirs, 2)
        if c["reb_gap"] >= NCAAB_REB_GAP:
            c["reasons"] = c["reasons"] + [f"out-rebounding people by {mine:+.1f} a game to their {theirs:+.1f} - the books "
                                           "don't price the glass (5 of 5 seasons)"]


def ncaab_fable_spread_w(c):
    """The 11/3 FABLE rank weights on a college hoops SPREAD side: the ranked road team in Nov-Dec (-), the home side
    across it (+), the hot-ATS side (-) / the cold one (+), the out-rebounded side (-) / the glass team (+)."""
    if c.get("league") != "ncaab" or c.get("market") != "spread":
        return 0.0
    w = 0.0
    if c.get("ranked_road"):
        w -= NCAAB_RANKED_ROAD_W
    elif c.get("vs_ranked_road"):
        w += NCAAB_RANKED_ROAD_W
    gap = c.get("ats_gap")
    if gap is not None:
        w += -NCAAB_ATS_GAP_W if gap >= NCAAB_ATS_GAP else NCAAB_ATS_GAP_W if gap <= -NCAAB_ATS_GAP else 0.0
    rg = c.get("reb_gap")
    if rg is not None:
        w += NCAAB_REB_W if rg >= NCAAB_REB_GAP else -NCAAB_REB_W if rg <= -NCAAB_REB_GAP else 0.0
    if ncaab_tp_lucky(c):
        w -= NCAAB_TP_NET_SPREAD_W                # 🏀 11/9 daily s2: lucky from three this season - ATS -10.1% on 5,668
    return w


# 🏀 11/3 FABLE: COLLEGE HOOPS KNOWLEDGE (A) (the owner: "If the engine is knowledgeable on the teams, the injuries, the
# players, the new players, the coaches ... there's no reason why we should be complete losers") - results/studies/
# cbb_knowledge_a/, SPORTS_FINDINGS "11/3 - FABLE: COLLEGE HOOPS KNOWLEDGE (A)". Five kinds of knowledge the engine
# never had, each tested against ESPN's close 2018-26 (train 2018-22, held out 2023 / 2024 / 2025, the open as the
# second check) and wired as WEIGHTS inside STUDY_CAP / FAV_CAP / the rank nudge - never a trigger:
NCAAB_NEW_COACH_FAV_W = -0.03     # (1) COACHES (sports_ncaab_coaches - the coach table rebuilt from Wikipedia's change
NCAAB_NEW_COACH_FAV_BAND = (-150, -101)   # tables + ESPN's current list): a FIRST-YEAR coach's -101..-150 favorite in
NCAAB_NEW_COACH_DOG_MAX = 160     # (the dog across a -101..-150 favorite sits at +100..+160 - it gets the fact as a reason)
NCAAB_POWER_ANCHORS = {"Duke", "Kansas", "Kentucky", "Michigan", "Villanova", "Arizona"}   # a league holding one = power
NCAAB_NEW_COACH_MONTHS = ("01", "02", "03")   # Jan-Mar lost -11.4% on 762 (7 of 8 seasons, the open -9.1%; the team's
#                                   dog -10.6% / its spread sides -6.8% the same way; December -1.7%, -151..-250 -3.6%
#                                   = the base) vs -3.5% for every Jan-Mar small favorite - the market keeps believing in
#                                   the new coach's team as year one wears on. -3 on the favorite's weighed read.
NCAAB_LONG_OUT_PTS = 2            # (2) AVAILABILITY (sports_ncaab_roster.long_out): a REGULAR (top 7 by minutes, not
#                                   the top scorer) missing the last 4+ games running - the dog -15.0% on 847 vs -8.2%
#                                   (0 of 2 train / 0 of 3 held out up, the open -21.8%; the 2-3 game absence = the
#                                   base: the books price the fresh news, then stop moving). -2 on the dog's points.
NCAAB_RACE_PTS = 3                # (5) CONFERENCE (sports.ncaab_standings): in Feb-Mar conference play the dog 5+
NCAAB_RACE_GB = 5.0               # games out of first vs a team within a game of it lost -31.2% on 664 (8 of 8
NCAAB_RACE_CONTEND = 1.0          # seasons down, train -31.9% / held -29.9%, the open -29.3%; not the 5+ skid - without
NCAAB_RACE_MIN_GAMES = 8          # it -31.1%; vs a fellow also-ran -0.5% = even) vs -8.6% for every Feb-Mar conference
NCAAB_RACE_MONTHS = ("02", "03")  # dog. Power leagues sit at the base (-8.3%) - skipped. -3 on the dog's points.
NCAAB_TO_FAV_W = -0.02            # (4) IDENTITY (sports_ncaab_box.identity): the TURNOVER-PRONE team (margin -0.5 a
NCAAB_TO_FAV_BAND = (-150, -101)  # game or worse, the bottom third) as a -101..-150 favorite -9.7% on 1,314 (0 of 2 /
#                                   0 of 3, the open -7.2%; the bottom sixth -13.2%; home / away / both halves of the
#                                   season / both price halves all down) vs -4.2%. -2 on the favorite's weighed read.
NCAAB_TO_FAV_OFF_FROM = "2026-12-05"   # ⚖️ 12/4 - THE TRACKER'S JUDGE (the weight's own rule, written 11/3: "judge at 50:
#   the faded favorites at or above -4.2% = the weight comes off"). Its tag "college hoops small fav, turnover-prone
#   (fade)" at its judge size: the first 50 graded 29-21, +6.2% (the prices expected 27.3 wins); all 60 to 12/3 33-27,
#   +1.0% - the faded favorites are NOT losing to their price live. For a game on / after this Pacific day the -2
#   comes off the favorite's weighed read (no reason line either); the stamp and the tag keep logging so the record
#   runs on. Back on = the five checks on new games. None = the weight as it was built.
NCAAB_ROSTER_W = 0.02             # (3) NEW PLAYERS (sports_ncaab_roster.roster_mix): Feb-Mar spread rank -0.02 on the
NCAAB_ROSTER_MONTHS = ("02", "03")   # TRANSFER-heavy side (28%+ of the minutes by D1 transfers: ATS -7% vs -4.4%, the
#                                   60%+-new roster -8.8% on 3,519, 0 of 4 seasons up - new rosters fade late), +0.02 on
#                                   the FRESHMAN-heavy side (26%+ by newcomers) vs a team that isn't (+2.6% on 1,236,
#                                   the experienced side across -11.4%, 0 of 4 up - the young team is still improving).


def mark_ncaab_coach(games, cands):
    """Every college hoops side gets its coach (sports_ncaab_coaches.state - name, seasons with the team, new this
    season); ncaab_new_coach on a first-year coach's sides, opp_new_coach across."""
    hoops = [c for c in cands if c.get("league") == "ncaab" and c.get("market") in ("ml", "spread")]
    if not hoops:
        return
    try:
        import sports_ncaab_coaches as nc
        table = nc.load()
    except Exception:                                        # noqa: BLE001
        return
    if not table:
        return
    for c in hoops:
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        side = c.get("side")
        if side not in ("home", "away") or not g.get(side):
            continue
        me = nc.state(g[side], start, table)
        op = nc.state(g["away" if side == "home" else "home"], start, table)
        if me:
            c["coach_name"], c["coach_tenure"] = me["coach"], me.get("tenure")
            if me.get("new"):
                c["ncaab_new_coach"] = True
        if op and op.get("new"):
            c["opp_new_coach"] = True
            c["opp_coach_name"] = op["coach"]


def weigh_ncaab_new_coach_fav(games, cands):
    """A first-year coach's -101..-150 college hoops favorite in Jan-Mar: its weighed read goes down
    NCAAB_NEW_COACH_FAV_W (floor own - FAV_CAP); the dog across gets the fact as a reason."""
    for c in cands:
        if c.get("league") != "ncaab" or c.get("market") != "ml":
            continue
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        try:
            month = (datetime.fromisoformat(start.replace("Z", "+00:00")) - timedelta(hours=5)).strftime("%m")
        except ValueError:
            continue
        if month not in NCAAB_NEW_COACH_MONTHS:
            continue
        if c.get("ncaab_new_coach") and NCAAB_NEW_COACH_FAV_BAND[0] <= c.get("odds", 0) <= NCAAB_NEW_COACH_FAV_BAND[1] \
                and c.get("edge_own") is not None and c.get("dec"):
            own = (c["edge_own"] + 1) / c["dec"]
            base = c["w_p"] if c.get("w_p") is not None else own
            c["w_p"] = round(min(0.95, max(0.05, max(own - FAV_CAP, base + NCAAB_NEW_COACH_FAV_W))), 4)
            c["ncaab_new_coach_fav"] = True
        elif c.get("opp_new_coach") and 100 <= c.get("odds", 0) <= NCAAB_NEW_COACH_DOG_MAX:   # the dog across it
            c["reasons"] = c["reasons"] + [f"{c.get('opp_coach_name') or 'their coach'} is in his first season there - a "
                                           "first-year coach's small favorite in Jan-Mar lost -11% (7 of 8 seasons)"]


def mark_ncaab_long_out(games, cands):
    """A regular (not the top scorer) out 4+ games running: long_out (how many) on that side, opp_long_out across
    with the fact as a reason (sports_ncaab_roster.long_out - no box for the last game = unknown = nothing)."""
    hoops = [c for c in cands if c.get("league") == "ncaab" and c.get("market") in ("ml", "spread")]
    if not hoops:
        return
    import sports_ncaab_roster as nr
    seen = {}
    for c in hoops:
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        for side in ("home", "away"):
            key = (c.get("game_id"), side)
            if key not in seen:
                try:
                    seen[key] = nr.long_out(games, g.get(side), start) if g.get(side) else None
                except Exception:                            # noqa: BLE001
                    seen[key] = None
        me = seen.get((c.get("game_id"), c.get("side")))
        op = seen.get((c.get("game_id"), "away" if c.get("side") == "home" else "home"))
        if me and me["n"]:
            c["long_out"] = me["n"]
            c["long_out_who"] = me["who"]
        if op and op["n"]:
            c["opp_long_out"] = op["n"]
            name, mpg, run = op["who"][0]
            c["reasons"] = c["reasons"] + [f"their {name} ({mpg:.0f} minutes a game) has missed {run} straight - the books "
                                           "stop adjusting for a long absence (0 of 5 seasons at the base)"]


def ncaab_conferences(games, season):
    """{team id: (conference key, power)} - sports_ncaab_knowledge.conferences (the schedule-inferred leagues)."""
    import sports_ncaab_knowledge as nk
    return nk.conferences(games, season)


def ncaab_standings(games, season, conf):
    """{team id: [conference wins, losses]} - sports_ncaab_knowledge.standings."""
    import sports_ncaab_knowledge as nk
    return nk.standings(games, season, conf)


def mark_ncaab_race(games, cands):
    """Feb-Mar conference play (sports_ncaab_knowledge.race): race_dog on the dog NCAAB_RACE_GB+ games out of first
    facing a team within NCAAB_RACE_CONTEND of it (never a power league); the favorite across gets the fact as a
    reason; conf_gb / opp_conf_gb on every side that has standings."""
    hoops = [c for c in cands if c.get("league") == "ncaab" and c.get("market") == "ml"]
    if not hoops:
        return
    import sports_ncaab_knowledge as nk
    nk.RACE_GB, nk.RACE_CONTEND, nk.RACE_MIN_GAMES, nk.RACE_MONTHS = NCAAB_RACE_GB, NCAAB_RACE_CONTEND, NCAAB_RACE_MIN_GAMES, NCAAB_RACE_MONTHS
    nk.POWER_ANCHORS = NCAAB_POWER_ANCHORS
    for c in hoops:
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        if len(start) < 10 or str(g.get("neutral")) == "1" or nk.month_of(start) not in NCAAB_RACE_MONTHS:
            continue
        side = c.get("side")
        if side not in ("home", "away") or not g.get("home") or not g.get("away"):
            continue
        me, op = (g["home"], g["away"]) if side == "home" else (g["away"], g["home"])
        try:
            r = nk.race(games, me, op, start)
        except Exception:                                    # noqa: BLE001
            continue
        if r["conf_gb"] is None:
            continue
        c["conf_gb"], c["opp_conf_gb"] = r["conf_gb"], r["opp_conf_gb"]
        if c.get("odds", 0) >= 100 and r["race_dog_side"]:
            c["race_dog"] = True
        elif c.get("odds", 0) < 0 and not r["conf_power"] and r["opp_conf_gb"] >= NCAAB_RACE_GB and r["conf_gb"] <= NCAAB_RACE_CONTEND:
            c["vs_race_dog"] = True
            where = "in first" if r["conf_gb"] == 0 else f"{r['conf_gb']:g} back"
            c["reasons"] = c["reasons"] + [f"{g.get(('away' if side == 'home' else 'home') + '_name') or 'they'} "
                                           f"sit {r['opp_conf_gb']:g} games out of first with nothing to play for, we're "
                                           f"{where} - that dog lost -31% in Feb-Mar (8 of 8 seasons)"]


def mark_ncaab_identity(games, cands):
    """The team box identity (sports_ncaab_box.identity, 5+ box games): to_margin / off_first on every college hoops
    side (the opponent's on opp_*)."""
    hoops = [c for c in cands if c.get("league") == "ncaab" and c.get("market") in ("ml", "spread")]
    if not hoops:
        return
    try:
        import sports_ncaab_box as nb
    except Exception:                                        # noqa: BLE001
        return
    seen = {}
    for c in hoops:
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        for side in ("home", "away"):
            key = (c.get("game_id"), side)
            if key not in seen:
                try:
                    seen[key] = nb.identity(games, g.get(side), start) if g.get(side) else None
                except Exception:                            # noqa: BLE001
                    seen[key] = None
        me = seen.get((c.get("game_id"), c.get("side")))
        op = seen.get((c.get("game_id"), "away" if c.get("side") == "home" else "home"))
        if me:
            c["to_margin"] = me["tom"]
            c["off_first"] = nb.off_first(me)                # (11/23: from sports_ncaab_box.D1_FROM the offense / defense
            c["def_first"] = nb.def_first(me)                #  numbers read Division I games only - a tune-up is no identity)
            if me.get("tp_share") is not None:
                c["tp_share"] = me["tp_share"]               # 11/12 FABLE study 1: threes as a share of its shots (a lead)
        if op:
            c["opp_off_low"] = nb.off_low(op)
        if me and op and me.get("tor") is not None and op.get("tor") is not None:
            # 11/12 FABLE study 8: THE TURNOVER MATCHUP per possession - my (forced - given away) minus theirs
            c["to_net"] = round((me["ftor"] - me["tor"]) - (op["ftor"] - op["tor"]), 4)
            if (c.get("market") == "ml" and c.get("odds", 0) < 0 and c["to_net"] >= NCAAB_TO_MATCH - 1e-9
                    and pt_day(c) >= CBB10_FROM):
                c["reasons"] = c["reasons"] + [f"the turnover matchup is ours by {100 * c['to_net']:.1f} a 100 possessions "
                                               "(what each team forces against what it gives away) - the dog on the "
                                               "wrong end of that lost -17% to its price (5 of 5 seasons)"]


NCAAB_TP_NET_FAV_W = -0.02    # 🏀 11/9 daily study 2 (results/studies/daily_1109/s2b / s2c; sports_ncaab_box.three_net):
NCAAB_TP_NET_FAV_BAND = (-250, -101)   # the college hoops side shooting NET +5+ points better from three than its
NCAAB_TP_NET_DOG_PTS = 1      # opponents shot against it (5+ box games, 60+ attempts each way) - the market takes the
NCAAB_TP_NET_SPREAD_W = 0.02  # three-point luck at face value: ATS -10.1% on 5,668 (0 of 2 train / 3 of 3 held down,
#                               z -8.0) vs -2.7% for NET within 2; the -101..-250 favorite -7.7% on 1,570 (held 3 of 3
#                               down, the open -6.5%) vs -3.8%; the dog -12.5% on 1,412 (held 3 of 3 down). NOT the built
#                               hot-ATS fade (flag OFF -10.0% on 4,589). Weights only: the favorite's weighed read -2
#                               points (floor own - FAV_CAP), the dog -1 on its dog score, the spread side's rank -0.02.


def ncaab_tp_lucky(c):
    """A college hoops side whose season three-point NET (own 3P% minus its opponents') is +5 points or better."""
    try:
        import sports_ncaab_box as nb
        lucky = nb.TP_NET_LUCKY
    except Exception:                                        # noqa: BLE001
        lucky = 0.05
    return c.get("league") == "ncaab" and c.get("tp_net") is not None and c["tp_net"] >= lucky - 1e-9


def weigh_ncaab_tp_net_fav(cands):
    """The college hoops -101..-250 moneyline favorite that's been lucky from three (ncaab_tp_lucky): its weighed read
    goes down NCAAB_TP_NET_FAV_W (floor own - FAV_CAP) - a weight, never a trigger."""
    for c in cands:
        if c.get("market") != "ml" or not ncaab_tp_lucky(c):
            continue
        if not (NCAAB_TP_NET_FAV_BAND[0] <= c.get("odds", 0) <= NCAAB_TP_NET_FAV_BAND[1]):
            continue
        if c.get("edge_own") is None or not c.get("dec"):
            continue
        own = (c["edge_own"] + 1) / c["dec"]
        base = c["w_p"] if c.get("w_p") is not None else own
        c["w_p"] = round(min(0.95, max(0.05, max(own - FAV_CAP, base + NCAAB_TP_NET_FAV_W))), 4)
        c["ncaab_tp_net_fav"] = True


# 🏀 11/11 FABLE - COLLEGE HOOPS PROFIT + SPREADS LIKE THE PROS (the owner: "how we can be profitable with college
# basketball" + "check if there's any way we could be more profitable using spreads like the pros do";
# results/studies/fable_1111/b5_hoops_spread_stack.py; SPORTS_FINDINGS "11/11 - FABLE"). THE COLLEGE HOOPS SPREAD
# STACK: the built college hoops ATS fades (lucky from three, the hot-ATS side, the glass, the top-25 road team in
# Nov-Dec, the top scorer out) each move a spread rank 2-3 points; ADDED UP on one game - this side's weights plus the
# fades sitting on the side ACROSS it - a stack of +0.05 or more covered 56% : ATS +7.3% on 1,282 (2021-25; train
# 2021-22 +1.3% 2 of 2 up, held out 2023 +12.7 / 2024 +13.7 / 2025 +6.4 = 3 of 3 up, z 2.8 vs zero, 4.5 vs the -4.5%
# base), +0.06 or more +17.7% on 227 (2 of 2 / 3 of 3), the mirror (-0.05 or worse) -16.2%; dogs +7.0% / favorites
# +7.7%, home +5.8% / road +8.7%, Nov-Dec +14.3% / Jan-Mar +6.4%; the same side's MONEYLINE at ESPN's open +13.0% on
# 465 (3 of 3), the -101..-250 favorite at the close +10.6% on 358; a walk-forward ridge on the same inputs: the
# predicted edge +1 pt or more ATS +13.8% on 575 (2023 +1.7 / 2024 +19.2 / 2025 +15.6).
# TWO THINGS BUILT, both WEIGHTS on the spread rank, never a trigger, never units (sports.PLAY_MARKETS is the owner's):
#   1. THE ACROSS HALF - until now the three-point luck and the top scorer out only knocked the flagged side's rank;
#      the side ACROSS a lucky-from-three team (me not lucky) covered +2.6% on 4,492 (2 of 2 / held +2.2%) and across
#      a top scorer out +1.2% on 1,902 vs the -4.5% base - the same finding read from the other bench:
#      ncaab_across_spread_w, +0.02 / +0.03 (the rows the across half lifts to +0.05: +4.9% on 1,059, held +8.2% 3 of 3).
#   2. THE STACK - c["spread_stack"] (+ spread_stack_n, the weights firing) on every college hoops side
#      (mark_ncaab_spread_stack), the tracker's "college hoops spread side, study stack +0.05+" / "+0.06+" lines
#      and the moneyline favorite's lead - the record the owner judges a college hoops SPREAD play on (judge at 100).
NCAAB_ACROSS_TP_W = 0.02          # the spread side across a team lucky from three (NET +5+), itself not lucky
NCAAB_ACROSS_TOP_OUT_W = 0.03     # the spread side across a team whose top scorer missed its last game (its own played)
NCAAB_STACK_MIN = 0.05            # the stack the tracker follows (2+ weights, or 3 small ones) - the study's cut
NCAAB_STACK_BIG = 0.06


def _ncaab_across(c):
    """(three-point across, top-scorer across) - the two one-sided college hoops fades as seen from the other bench."""
    if c.get("league") != "ncaab":
        return 0.0, 0.0
    try:
        import sports_ncaab_box as nb
        lucky = nb.TP_NET_LUCKY
    except Exception:                                        # noqa: BLE001
        lucky = 0.05
    tp = NCAAB_ACROSS_TP_W if (c.get("opp_tp_net") is not None and c["opp_tp_net"] >= lucky - 1e-9
                               and not ncaab_tp_lucky(c)) else 0.0
    to = NCAAB_ACROSS_TOP_OUT_W if c.get("opp_top_out") and not c.get("top_out") else 0.0
    return tp, to


def ncaab_across_spread_w(c):
    """The 11/11 FABLE rank weight on a college hoops SPREAD side: + across a lucky-from-three team, + across a team
    whose top scorer missed its last game - a weight, never a trigger (unknown = 0)."""
    if c.get("league") != "ncaab" or c.get("market") != "spread":
        return 0.0
    return sum(_ncaab_across(c))


def ncaab_spread_stack(c):
    """(stack, weights firing) for a college hoops side - the study's sum, whatever the side's market: the top scorer
    out (-/+0.03), lucky from three (-/+0.02), the hot-ATS gap (-/+0.03), the glass (+/-0.02), the top-25 road team
    in Nov-Dec (-/+0.03) - and, from NCAAB_STACK_TUNEUP_FROM, the non-D1 tune-up (+/-0.02, the 11/21 daily S3). On a
    spread side it equals ncaab_top_out_spread_w + ncaab_fable_spread_w + ncaab_across_spread_w (+
    ncaab_tuneup_spread_w from that day, + ncaab_deep_spread_w - the deep team on its second day -/+0.02, the 11/24
    daily S9 - from NCAAB_DEEP_FROM) (pinned by the regression tests)."""
    if c.get("league") != "ncaab":
        return 0.0, 0
    sp = dict(c, market="spread")
    parts = [ncaab_top_out_spread_w(sp), *_ncaab_across(sp),
             -NCAAB_TP_NET_SPREAD_W if ncaab_tp_lucky(sp) else 0.0]
    if sp.get("ranked_road"):
        parts.append(-NCAAB_RANKED_ROAD_W)
    elif sp.get("vs_ranked_road"):
        parts.append(NCAAB_RANKED_ROAD_W)
    gap = sp.get("ats_gap")
    if gap is not None:
        parts.append(-NCAAB_ATS_GAP_W if gap >= NCAAB_ATS_GAP else NCAAB_ATS_GAP_W if gap <= -NCAAB_ATS_GAP else 0.0)
    rg = sp.get("reb_gap")
    if rg is not None:
        parts.append(NCAAB_REB_W if rg >= NCAAB_REB_GAP else -NCAAB_REB_W if rg <= -NCAAB_REB_GAP else 0.0)
    if pt_day(sp) >= NCAAB_STACK_TUNEUP_FROM:                # 🏀 11/21 daily S3: the non-D1 tune-up weight is IN the stack
        parts.append(ncaab_tuneup_spread_w(sp))              # (the stack play's replay with it added - see the constant)
    parts.append(ncaab_deep_spread_w(sp))                    # 🏀 11/24 daily S9: the deep team on its second day (dated inside)
    return round(sum(parts), 3), sum(1 for x in parts if x)


def ncaab_stack_pair(c):
    """🏀 12/20 daily studies S1 (a tracker lead's read - nothing on the board uses it): is this college hoops side's
    study stack +0.05 on THE REGRESSION PAIR ALONE - across the hot-ATS side (+0.03) and across a team lucky from three
    (+0.02), no other weight for or against? Both halves say the other team has been running hot."""
    if c.get("league") != "ncaab":
        return False
    sp = dict(c, market="spread")
    w, n = ncaab_spread_stack(sp)
    gap = sp.get("ats_gap")
    return bool(n == 2 and abs(w - (NCAAB_ATS_GAP_W + NCAAB_ACROSS_TP_W)) < 1e-9 and gap is not None
                and gap <= -NCAAB_ATS_GAP and _ncaab_across(sp)[0] > 0)


def mark_ncaab_spread_stack(cands):
    """spread_stack / spread_stack_n on every college hoops moneyline / spread side (after every college hoops mark)."""
    for c in cands:
        if c.get("league") == "ncaab" and c.get("market") in ("ml", "spread"):
            w, n = ncaab_spread_stack(c)
            if n:
                c["spread_stack"], c["spread_stack_n"] = w, n


def ncaab_stack_side(c, cut=None):
    """A college hoops side whose study stack is +NCAAB_STACK_MIN or more (the tracker's line)."""
    cut = NCAAB_STACK_MIN if cut is None else cut
    return c.get("league") == "ncaab" and (c.get("spread_stack") or 0) >= cut - 1e-9


def weigh_ncaab_to_fav(cands):
    """The turnover-prone college hoops -101..-150 favorite: its weighed read goes down NCAAB_TO_FAV_W (floor own -
    FAV_CAP) - a weight, never a trigger."""
    try:
        import sports_ncaab_box as nb
    except Exception:                                        # noqa: BLE001
        return
    for c in cands:
        if c.get("league") != "ncaab" or c.get("market") != "ml" or c.get("to_margin") is None:
            continue
        if not (NCAAB_TO_FAV_BAND[0] <= c.get("odds", 0) <= NCAAB_TO_FAV_BAND[1]) or c["to_margin"] > nb.TOM_PRONE:
            continue
        if c.get("edge_own") is None or not c.get("dec"):
            continue
        if NCAAB_TO_FAV_OFF_FROM and (pt_day(c) or "") >= NCAAB_TO_FAV_OFF_FROM:
            c["ncaab_to_fav"] = True                         # ⚖️ 12/4 judge: the weight is off - the tracker's tag keeps logging
            continue
        own = (c["edge_own"] + 1) / c["dec"]
        base = c["w_p"] if c.get("w_p") is not None else own
        c["w_p"] = round(min(0.95, max(0.05, max(own - FAV_CAP, base + NCAAB_TO_FAV_W))), 4)
        c["ncaab_to_fav"] = True
        c["reasons"] = c["reasons"] + [f"coughing it up {-c['to_margin']:.1f} more a game than it forces - the turnover-"
                                       "prone small favorite loses to its price (5 of 5 seasons)"]


def mark_ncaab_roster_mix(games, cands):
    """roster_tin / roster_new (this season's minute shares by D1 transfers / newcomers - sports_ncaab_roster.
    roster_mix) on every college hoops side, the opponent's under opp_roster_new."""
    hoops = [c for c in cands if c.get("league") == "ncaab" and c.get("market") in ("ml", "spread")]
    if not hoops:
        return
    import sports_ncaab_roster as nr
    seen = {}
    for c in hoops:
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        for side in ("home", "away"):
            key = (c.get("game_id"), side)
            if key not in seen:
                try:
                    seen[key] = nr.roster_mix(games, g.get(side), start) if g.get(side) else None
                except Exception:                            # noqa: BLE001
                    seen[key] = None
        me = seen.get((c.get("game_id"), c.get("side")))
        op = seen.get((c.get("game_id"), "away" if c.get("side") == "home" else "home"))
        if me:
            c["roster_tin"], c["roster_new"] = me["tin"], me["new"]
            cut = nr.roster_cuts(games, start)                 # (the season's own top-third cuts, cached per day)
            c["roster_cut"] = (cut[0], cut[1])
        if op:
            c["opp_roster_new"] = op["new"]


def ncaab_roster_spread_w(c):
    """The Feb-Mar roster rank weights on a college hoops SPREAD side: the transfer-heavy side -NCAAB_ROSTER_W, the
    freshman-heavy side vs a team that isn't +NCAAB_ROSTER_W (never both on one side)."""
    if c.get("league") != "ncaab" or c.get("market") != "spread" or c.get("roster_tin") is None:
        return 0.0
    start = str(c.get("start") or "")
    try:
        month = (datetime.fromisoformat(start.replace("Z", "+00:00")) - timedelta(hours=5)).strftime("%m")
    except ValueError:
        return 0.0
    if month not in NCAAB_ROSTER_MONTHS:
        return 0.0
    import sports_ncaab_roster as nr
    tin_cut, new_cut = c.get("roster_cut") or (nr.TIN_HEAVY, nr.NEW_HEAVY)
    if c["roster_tin"] >= tin_cut:
        return -NCAAB_ROSTER_W
    if c.get("roster_new", 0) >= new_cut and c.get("opp_roster_new") is not None and c["opp_roster_new"] < new_cut:
        return NCAAB_ROSTER_W
    return 0.0


# 🏀 11/4 FABLE: COLLEGE HOOPS EXPERT KNOWLEDGE (the owner: "build an expert knowledge engine on these basketball teams
# ... teams in shambles ... home court advantage, away teams that come in and upset ... shooting with really good
# percentage, star players and injuries ... so we can get more dogs and more units"; results/studies/cbb_expert_1104/,
# SPORTS_FINDINGS "11/4 - FABLE: COLLEGE HOOPS EXPERT KNOWLEDGE"). Five knowledge areas tested on dogs +100..+350
# first, then favorites and spreads (train 2018-22 / the box years 2021-22, held out 2023-25, the open as the second
# check, ~650 cells). TWO WEIGHTS and one dose, the rest fields / leads / dead - every one inside STUDY_CAP / FAV_CAP /
# the rank nudge, never a gate:
NCAAB_STAR_BACK_PTS = 3           # (1) THE STAR'S 2ND GAME BACK (sports_ncaab_roster.star_back): the top scorer missed
NCAAB_STAR_BACK_W = 0.03          #     2+ games, played the last one - the books price him as all the way back and the
NCAAB_STAR_BACK_FAV_BAND = (-250, -101)   # team falls short: that side ATS -25.0% on 240 (2021-25 0 of 5 up, z -4.1),
#                                   its dog -51.1% on 87 (0 of 5, the open -40.6%), its -101..-250 favorite -17.7% on 62;
#                                   the side across ATS +15.9% on 240 (5 of 5 up), the favorite across -151..-250 +20.8%
#                                   on 40. The 3rd game back -11.7% ATS (fading out), the 1st -8.4% (ex post). dog_spots
#                                   -3 on the dog, the favorite's weighed read -0.03, the spread rank -0.03 / +0.03 across.
NCAAB_ROAD_COLD_CM = -6.0         # (2) THE ROAD-COLD DOG (the games file's closing spreads): a road dog whose average
NCAAB_ROAD_COLD_GAMES = 3         #     cover margin on true road floors this season is -6 or worse (3+ road games) -
NCAAB_ROAD_COLD_PTS = 2           #     -15.9% on 735 with no 5+ skid, past game 3 (2018-25 -17 / -21 / -8 / -19 / -14 /
#                                   -27 / -10 / -11, 0 of 5 train / 0 of 3 held up, the open -16.1%; z -3.3) vs -6.8% for
#                                   every dog; the dose -10 or worse -31%, -8..-6 -8%, -6..-4 +5% (the step is at -6);
#                                   Nov-Dec -21.5% / Jan-Mar -14.5%, every price band, both tiers; the road record under
#                                   .250 half -21.5%; ATS -5.1% (the vig - these dogs don't WIN, like the race dog); the
#                                   home favorite across at the vig (+2.2% / +0.3%). The HOT road dog (road cover
#                                   margin +6) is priced (-9.4%, held -25%). dog_spots -2 on a true-road dog.
NCAAB_TOP_OUT_LONG = 5            # (3) the top scorer out 5+ GAMES RUNNING (a dose of the built 11/3 DEEP -2): that dog
NCAAB_TOP_OUT_LONG_PTS = 1        #     -24.7% on 250 (2021-25 -10 / -18 / -24 / -35 / -25, 0 of 5 up, the open -31.6%)
#                                   vs -12.9% for a miss of 1-4; the side ATS -11.3% on 590 (0 of 5 up). One more point.
NCAAB_TURMOIL_KINDS = ("suspension", "coach fired", "legal trouble", "family/personal", "trade drama", "illness")
#                                   (4) TEAMS IN SHAMBLES: the news feed (sports_news - 2 college hoops items on file, no
#                                   archive to test) + the box read (sports_ncaab_roster.turmoil - regulars lost within
#                                   3 weeks: 2+ is 87 sides in five seasons, the side across at the vig) are FIELDS on the
#                                   card and a tracker lead, never a weight.


def ncaab_road_cover(games, team, start):
    """(average cover margin on true road floors this season before `start`, road games with a closing spread) from
    the games file - (None, 0) when there is nothing to read."""
    try:
        sched, _ = _sched(games)
    except (TypeError, ValueError, KeyError):
        return None, 0
    y = int(start[:4]) if int(start[5:7]) >= 7 else int(start[:4]) - 1
    lo = f"{y}-07-01"
    v = []
    for st_, x in sched.get(("ncaab", team), []):
        if not (lo <= st_ < start) or x.get("status") != "final" or str(x.get("stype") or "2") != "2":
            continue
        if x.get("away") != team or str(x.get("neutral")) == "1":
            continue
        try:
            sp = float(x["spread_home"])
            m = float(x["home_score"]) - float(x["away_score"])
        except (KeyError, TypeError, ValueError):
            continue
        v.append(-m - sp)
    return ((sum(v) / len(v)) if v else None), len(v)


ROAD_COLD_DOG_ONLY = True         # 12/2 daily studies (the board check): the ⭐ New Hampshire +180 leg carried the named reason
#   "Harvard have come up 6.8 points a game short of their number on the road ... that road dog lost 8 of 8 seasons" -
#   Harvard were the -218 FAVORITE. The 11/4 study is a road DOG (it is the -2 on that dog's score); the home side across
#   was handed the reason whoever was favored. A reason the study doesn't cover is never a named reason (it can pick a
#   floor play). False = as before. No read, weight or size moves - the home side never had a weight from it.


def _away_is_dog(g, c=None):
    """Is the road team tonight's dog? The game's own price, else the home candidate's; no price on file = True (as
    before - nothing known against the reason)."""
    try:
        v = float(g.get("ml_away") or 0)
    except (TypeError, ValueError):
        v = 0.0
    if v:
        return v >= 100
    if c and c.get("market") == "ml" and c.get("odds"):
        return c["odds"] < 0
    return True


def mark_ncaab_road_cold(games, cands):
    """road_cm / road_games on every college hoops AWAY side (true road); ncaab_road_cold on a road dog whose road cover
    margin is NCAAB_ROAD_COLD_CM or worse on NCAAB_ROAD_COLD_GAMES+ road games; the home side across gets the fact."""
    hoops = [c for c in cands if c.get("league") == "ncaab" and c.get("market") in ("ml", "spread")]
    if not hoops:
        return
    memo = {}
    for c in hoops:
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        if len(start) < 10 or str(g.get("neutral")) == "1" or not g.get("away"):
            continue
        key = (g["away"], start[:10])
        if key not in memo:
            try:
                memo[key] = ncaab_road_cover(games, g["away"], start)
            except (TypeError, ValueError, KeyError):
                memo[key] = (None, 0)
        cm, n = memo[key]
        if cm is None or n < NCAAB_ROAD_COLD_GAMES:
            continue
        cold = cm <= NCAAB_ROAD_COLD_CM
        if c.get("side") == "away":
            c["road_cm"], c["road_games"] = round(cm, 2), n
            if cold and c.get("market") == "ml" and c.get("odds", 0) >= 100:
                c["ncaab_road_cold"] = True
        elif c.get("side") == "home":
            c["opp_road_cm"] = round(cm, 2)
            if cold and ROAD_COLD_DOG_ONLY and not _away_is_dog(g, c):
                continue          # 12/2 board check: the study is the road DOG - a road FAVORITE short of its number
                #                   (Harvard -218 at New Hampshire) is not "that road dog", and the reason is not said
            if cold:
                c["vs_road_cold"] = True
                c["reasons"] = c["reasons"] + [f"{g.get('away_name') or 'they'} have come up {-cm:.1f} points a game short "
                                               f"of their number on the road this year ({n} road games) - that road dog "
                                               "lost 8 of 8 seasons"]


NCAAB_TUNEUP_FROM = "2026-11-21"   # 🏀 11/20 DAILY STUDIES - S9 (results/studies/daily_1120/s_game.py / fA_tuneup.py; SPORTS_FINDINGS
NCAAB_TUNEUP_W = 0.02              # "11/20 - DAILY STUDIES"): THE GAME AFTER A NON-D1 TUNE-UP. A Division I team whose last game
#   was against a non-D1 school (no price on it, the ratings never see it - sm.ncaab_d1), tonight on a true home / road
#   floor against a D1 team whose last game was a D1 game: ATS +5.4% on 1,944 at ESPN's close 2018-26 (train 2018-21
#   +3.9%, 3 of 4 seasons / held out 2022-26 +6.4%, 5 of 5 seasons up: +9.5 / +0.6 / +2.4 / +6.3 / +17.3; z 2.5; a random
#   same-size set of November spread sides as good 0 of 2,000); the side across it -14.5% (the same games). Its moneyline
#   dog +100..+350 +15.0% on 570 (train +19.1% 4 of 4 / held +12.4%; a month-and-price matched placebo 0 of 2,000) but
#   +4.1% on 233 at ESPN's open 2023-26 with 2023 and 2026 down, and past +350 it loses like every long dog - the DOG is
#   a tracker LEAD, not a weight. At a neutral site the sign flips (-11.7% on 110) - never there. A WEIGHT on the spread
#   RANK only (rank_p: +NCAAB_TUNEUP_W on that side, - on the side across) - so a college hoops spread LEAN has a studied
#   reason; it was NOT in the stack (ncaab_spread_stack) until the stack play's own replay saw it - IN from NCAAB_STACK_TUNEUP_FROM (11/21 daily S3), nothing is picked
#   off it alone. With leans off (LEANS_GONE, 11/16) it changes no pick today: it orders equal stacks on a night with
#   more stack plays than the cap (ncaab_stack_plays' third key) and runs on the tracker. From the games of this Pacific day ("9999" = off). Tracker tags
#   sports_leads.NCAAB_TUNEUP_ATS_TAG / NCAAB_TUNEUP_DOG_TAG.
NCAAB_STACK_TUNEUP_FROM = "2026-11-22"   # 🏀 11/21 DAILY STUDIES - S3 (results/studies/daily_1121/s_cbb.py s3; SPORTS_FINDINGS
#   "11/21 - DAILY STUDIES"): THE TUNE-UP WEIGHT GOES INTO THE STACK - the 11/20 run's "next money step", the ½u spread
#   stack play's own replay with the flag added (the 11/16 replay rows: every college hoops spread side and its stack at
#   ESPN's close, train 2018-22 / held 2023-26). A side at a stack of +0.03..+0.04 that is ALSO off a non-D1 tune-up
#   against a team off a D1 game (the weight lifts it to +0.05, the play's bar): ATS +45.4% on 42 (train +48.7% on 18,
#   4 of 4 seasons / held +42.9% on 24; a random same-size set of +0.03..+0.04 sides as good 1 of 2,000); the mirror -
#   a +0.03..+0.04 side ACROSS a tune-up team - -27.0% on 68 (train -45.4% / held -14.1%). The play pool with the weight
#   in: +7.9% on 1,401 (train +2.5% / held +11.4%) against +6.6% on 1,373 (train +0.6% / held +10.4%) without; the best
#   three a night +5.5% on 945 (train -0.2% / held +9.0%) against +4.6% on 924 (-2.5% / +9.1%). Small (about 7 plays a
#   season added, 2 dropped - the 14 dropped rows -10.0%, too few to read alone) and judged by the play's own quit rule
#   (100 graded, under 52.4% covered = off). From the games of this Pacific day ("9999" = out of the stack again): the
#   stack reads +/-NCAAB_TUNEUP_W (ncaab_spread_stack) and the spread side off the tune-up gets its named reason
#   (mark_ncaab_tuneup). A WEIGHT in a sum - a tune-up alone is +0.02, never the +0.05 a play needs. The 11/21 board
#   and every posted play are untouched.


def mark_ncaab_tuneup(games, cands):
    """🏀 11/20: tuneup on a college hoops side whose last game was a non-D1 tune-up while the other team's was a D1
    game (a true home / road floor), vs_tuneup on the side across. Unknown (no D1 set, a team with no game yet) =
    nothing. From NCAAB_TUNEUP_FROM."""
    hoops = [c for c in cands if c.get("league") == "ncaab" and c.get("market") in ("ml", "spread")
             and c.get("side") in ("home", "away") and pt_day(c) >= NCAAB_TUNEUP_FROM]
    if not hoops:
        return
    try:
        import sports_ncaab_roster as nr
    except Exception:                                        # noqa: BLE001
        return
    seen = {}
    for c in hoops:
        gid = c.get("game_id")
        if gid not in seen:
            g = (games or {}).get(gid) or {}
            start = str(g.get("start") or c.get("start") or "")
            seen[gid] = None
            if len(start) < 10 or str(g.get("neutral") or "0") == "1" or not g.get("home") or not g.get("away"):
                continue
            try:
                seen[gid] = {s_: nr.last_tuneup(games, g[s_], start) for s_ in ("home", "away")}
            except Exception:                                # noqa: BLE001 - a weight never breaks the board
                seen[gid] = None
        t = seen.get(gid)
        if not t:
            continue
        me, op = t.get(c["side"]), t.get("away" if c["side"] == "home" else "home")
        if me is True and op is False:
            c["tuneup"] = True
            if c.get("market") == "spread" and pt_day(c) >= NCAAB_STACK_TUNEUP_FROM:   # in the stack = a named reason
                c["reasons"] = c.get("reasons", []) + [
                    f"off a tune-up against a school that isn't Division I while {c.get('opp') or 'the other team'} just "
                    "played a real game - teams in that spot beat the spread in 8 of 9 seasons"]
        elif me is False and op is True:
            c["vs_tuneup"] = True


def ncaab_tuneup_spread_w(c):
    """The 11/20 rank weight on a college hoops SPREAD side: + off a non-D1 tune-up against a team off a D1 game, - on
    the side across - a weight, never a trigger (unknown = 0)."""
    if c.get("league") != "ncaab" or c.get("market") != "spread":
        return 0.0
    return NCAAB_TUNEUP_W if c.get("tuneup") else -NCAAB_TUNEUP_W if c.get("vs_tuneup") else 0.0


NCAAB_DEEP_FROM = "2026-11-25"     # 🏀 11/24 DAILY STUDIES - S9 (results/studies/daily_1124/s_today.py s9 -> s_follow.py s9 ->
NCAAB_DEEP_W = 0.02                # s9c_replay.py / s9d_check.py / s9e_engine_read.py; SPORTS_FINDINGS "11/24 - DAILY STUDIES"):
#   THE DEEP TEAM ON ITS SECOND DAY. A college hoops team that spreads its minutes (the league's bottom fifth on the share
#   of its minutes its top 5 men play, 4+ boxed games - sports_ncaab_roster.deep_second_day) playing the day after a game
#   (the November events' back-to-backs, the league tournaments): ATS -27.4% on 276 at ESPN's close 2021-26 (train
#   2021-23 -25.7%, 0 of 3 seasons up / held 2024-26 -29.6%: -41.2 / -19.1 / -26.8; 38% covered, 2.1 points a game
#   under its number; a random same-size set of second-day sides as bad 0 of 2,000), the side ACROSS it +18.4% on 276
#   (train +16.4% 3 of 3 / held +20.9%). The other four fifths on a second day: +2.4 / -7.8 / +4.2 / -10.4% - only the
#   deep fifth. A second way to count depth (10+ men at 10+ minutes a team game) -32.4% on 147. The same teams with one
#   day off +1.0% on 1,094, on a neutral floor NOT on a second day -1.9% on 187 - it is the second day, not the team.
#   No twin game rows behind it (s9d: 0 of 1,639 second-day sides). The engine's own read (every boxed game before the
#   tip, the cut that morning) finds the same cell: -26.2% on 259, across +17.5%. THE STACK PLAY'S REPLAY (the 11/16
#   rows, s9c): a +0.02..+0.04 stack across a deep second-day team +20.7% on 38 (train +33.2% / held +6.8%), a +0.05+
#   stack ON the deep team -51.9% on 12; the play pool +6.6% on 1,373 -> +7.4% on 1,400; the best three a night +4.6% on
#   924 -> +6.3% on 943 (train +2.1% -> +4.9%, held +8.2% -> +8.4%). HONEST: the direction is the opposite of the old
#   saying (depth is supposed to help on short rest) and nobody predicted it - the price seems to pay for the saying;
#   ~600 cells were read today; about 8 plays a season move. So it goes in at the TUNE-UP's size (+/-0.02), not the
#   0.03 the cover rate would buy, until its tracker tag judges it at 40 graded (the side across under 50% covered =
#   out; 56%+ = 0.03). A WEIGHT in the spread stack and the spread rank, never a trigger: alone it is +0.02, never the
#   +0.05 a play needs; when BOTH teams are deep on a second day it is nothing. Its moneyline dog (-31.7% on 116,
#   same-price placebo 31 of 2,000) is a tracker LEAD - no dog weight, no moneyline read, no size moves. From the games
#   of this Pacific day ("9999" = off); every posted play is untouched.


def mark_ncaab_deep(games, cands):
    """🏀 11/24: deep_b2b on a college hoops side whose team is deep (bottom fifth top-5 minutes share) and playing the
    day after a game, vs_deep_b2b on the side across - nothing when both are, nothing when we can't tell. From
    NCAAB_DEEP_FROM. The spread side across carries its named reason."""
    hoops = [c for c in cands if c.get("league") == "ncaab" and c.get("market") in ("ml", "spread")
             and c.get("side") in ("home", "away") and pt_day(c) >= NCAAB_DEEP_FROM]
    if not hoops:
        return
    try:
        import sports_ncaab_roster as nr
    except Exception:                                        # noqa: BLE001
        return
    seen = {}
    for c in hoops:
        gid = c.get("game_id")
        if gid not in seen:
            g = (games or {}).get(gid) or {}
            start = str(g.get("start") or c.get("start") or "")
            seen[gid] = None
            if len(start) < 10 or not g.get("home") or not g.get("away"):
                continue
            try:
                seen[gid] = {s_: nr.deep_second_day(games, g[s_], start) for s_ in ("home", "away")}
            except Exception:                                # noqa: BLE001 - a weight never breaks the board
                seen[gid] = None
        t = seen.get(gid)
        if not t:
            continue
        me, op = t.get(c["side"]), t.get("away" if c["side"] == "home" else "home")
        if me is True and op is not True:
            c["deep_b2b"] = True
        elif op is True and me is not True:
            c["vs_deep_b2b"] = True
            if c.get("market") == "spread":                  # in the stack = a named reason
                c["reasons"] = c.get("reasons", []) + [
                    f"{c.get('opp') or 'the other team'} spread their minutes across the whole bench and they played "
                    "yesterday - teams like that on a second day missed their number 5 seasons running"]


def ncaab_deep_spread_w(c):
    """The 11/24 weight on a college hoops SPREAD side: - on the deep team on its second day, + on the side across - a
    weight, never a trigger (unknown = 0; a game before NCAAB_DEEP_FROM = 0 whatever the leg carries)."""
    if c.get("league") != "ncaab" or c.get("market") != "spread" or pt_day(c) < NCAAB_DEEP_FROM:
        return 0.0
    return -NCAAB_DEEP_W if c.get("deep_b2b") else NCAAB_DEEP_W if c.get("vs_deep_b2b") else 0.0


SPLIT_FROM = "2026-11-25"          # 🏠 11/24 DAILY STUDIES - S1 / S2 (sports_split.py): the pros' home / road split - TWO
#   TRACKER LEADS, no weight: the NHL home side whose home margin lags its road margin, the NBA home-heavy road dog with
#   a winning margin. Stamps only (split_lags / vs_split_lags / home_heavy_road) - nothing on the board reads them.


def mark_split(games, cands):
    """🏠 11/24: the two home / road split stamps the tracker reads (sports_leads.daily_1124_tags) - never a weight."""
    try:
        import sports_split
    except Exception:                                        # noqa: BLE001
        return
    for c in cands:
        if c.get("market") != "ml" or c.get("league") not in ("nhl", "nba") or c.get("side") not in ("home", "away") \
                or pt_day(c) < SPLIT_FROM:
            continue
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        if len(start) < 10 or str(g.get("neutral") or "0") == "1" or not g.get("home") or not g.get("away"):
            continue
        try:
            if c["league"] == "nhl":
                lag = sports_split.lags_at_home(games, g["home"], start)
                if lag is True:
                    c["split_lags" if c["side"] == "home" else "vs_split_lags"] = True
            elif c["side"] == "away" and sports_split.home_heavy_winner(games, g["away"], start) is True:
                c["home_heavy_road"] = True
        except Exception:                                    # noqa: BLE001 - a lead never breaks the board
            continue


GLASS_NIGHT_FROM = "2026-11-28"    # 🏀 11/27 DAILY STUDIES - S2 (sports_glass_night.py; results/studies/daily_1127/): a college hoops
#   team out-rebounded by 12+ in its LAST game (a D1 game inside 8 days) on a NEUTRAL floor tonight - ATS -17.7% on 318
#   (train -11.8% / held -23.3%, 6 of 6 seasons down; a random set of neutral sides as bad 6 of 2,000), the side across
#   +11.7% on 281. A TRACKER LEAD, no weight: nothing on a home / road floor, no slope in the dose (-18 or worse is
#   +10.5% on 64), ~750 cells read that day. Stamps only (glass_beat_up / vs_glass_beat_up) from the games of this
#   Pacific day - nothing on the board reads them. "9999" = off.


def mark_glass_night(games, cands):
    """🏀 11/27: the two stamps the tracker reads (sports_leads.daily_1127_tags) - never a weight: glass_beat_up on a
    college hoops SPREAD side on a neutral floor whose team was out-rebounded by 12+ in its last game, vs_glass_beat_up
    on the side across it (itself not one); unknown = nothing; games before GLASS_NIGHT_FROM untouched."""
    try:
        import sports_glass_night
    except Exception:                                        # noqa: BLE001
        return
    seen = {}
    for c in cands:
        if c.get("league") != "ncaab" or c.get("market") != "spread" or c.get("side") not in ("home", "away") \
                or not GLASS_NIGHT_FROM or pt_day(c) < GLASS_NIGHT_FROM:
            continue
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        if len(start) < 10 or str(g.get("neutral") or "0") != "1" or not g.get("home") or not g.get("away"):
            continue
        try:
            for side in ("home", "away"):
                if (c["game_id"], side) not in seen:
                    seen[(c["game_id"], side)] = sports_glass_night.beat_up(games, g[side], start)
            me = seen[(c["game_id"], c["side"])]
            op = seen[(c["game_id"], "away" if c["side"] == "home" else "home")]
            if me is True:
                c["glass_beat_up"] = True
            elif me is False and op is True:
                c["vs_glass_beat_up"] = True
        except Exception:                                    # noqa: BLE001 - a lead never breaks the board
            continue


NCAAB_LOW_NIGHT_FROM = "2026-12-01"   # 📉 11/30 DAILY STUDIES - S5 (sports_low_night.py; results/studies/daily_1130/ s_today.py s5 ->
NCAAB_LOW_NIGHT_PTS = 2               # s_follow.py f5 -> s_follow2.py): THE FAVORITE'S SEASON-LOW NIGHT. dog_spots gives a college
NIGHT_LEADS_FROM = "2026-12-01"       # dog +2 when "the favorite lost its last game" (college hoops D1 2018-26: -2.9% on 6,997
#   against -6.5% for every dog). When that loss was the favorite's FEWEST POINTS OF THE SEASON with 10+ D1 games before
#   it (inside 6 days), the dog won 129 of 447 where the no-vig close expected 158.9 (z -3.0), -24.1% flat (train
#   2018-21 -25.0% / held 2022-26 -23.2%, 8 of 8 seasons down, ESPN's open -26.6% on 157, a price-matched random set as
#   bad 5 of 2,000) while every other "favorite lost its last" dog is -1.3% on 6,312: the worst night of a team's year
#   is marked down too far and the dog across it pays. The whole cell (lost or won that night): 154 of 545 against
#   193.1 (z -3.5), and the dose is the season's depth (5-7 games in -6.0%, 8-10 -15.9%, 11-15 -22.6%, 16-22 -28.9%).
#   A WEIGHT, never a gate: for a college hoops dog on / after this Pacific day the +2 is TAKEN BACK there
#   (ncaab_low_night_pts: -NCAAB_LOW_NIGHT_PTS in dog_spots, inside STUDY_CAP) - the dog reads what every other dog
#   reads; nothing is added to any side, no favorite read, spread or size moves, a posted pick is untouched. Not the
#   full fade the cell would carry, on purpose: about 600 cells were read that day, this season has no game in it yet
#   (10+ games in starts mid-December), the NBA twin is nothing and "any bad night" (12+ under its average, not a low)
#   is -9.1% on 1,243 with a placebo of 764. Tracker tag sports_leads.NCAAB_LOW_NIGHT_TAG judges it at 60 graded:
#   over +5% = the +2 comes back (None here); -15% or worse = the five checks for the full fade. None = off.
#   NIGHT_LEADS_FROM: the two stamps the tracker alone reads - high_night (an NBA team off its season-HIGH night, 10+
#   games in: its dog 53 of 187 against 66.1, -25.1%) and high_visitor (a college team whose own floor is 4,600 ft+
#   visiting another 4,600 ft+ floor: ATS +15.8% on 231). "9999" = off.


def mark_low_night(games, cands):
    """📉 11/30: opp_low_night on a college hoops moneyline side whose opponent's last game was its season-low night
    ({"n": games before it, "won"}), high_night on an NBA moneyline side off its season-high night, high_visitor on
    a college hoops road SPREAD side whose team lives at 4,600 ft+ and visits another 4,600 ft+ floor. Unknown =
    nothing; the first is read by ncaab_low_night_pts, the other two by the tracker only."""
    try:
        import sports_low_night as ln
    except Exception:                                        # noqa: BLE001
        return
    seen = {}

    def night(lg, g, side, start):
        k = (g.get("id"), side)
        if k not in seen:
            try:
                seen[k] = ln.night(games, lg, g[side], start)
            except Exception:                                # noqa: BLE001 - a weight never breaks the board
                seen[k] = None
        return seen[k]
    for c in cands:
        lg, mk, side = c.get("league"), c.get("market"), c.get("side")
        if lg not in ("ncaab", "nba") or side not in ("home", "away"):
            continue
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        if len(start) < 10 or not g.get("home") or not g.get("away"):
            continue
        day = pt_day(c)
        other = "away" if side == "home" else "home"
        try:
            if lg == "ncaab" and mk == "ml" and NCAAB_LOW_NIGHT_FROM and day >= NCAAB_LOW_NIGHT_FROM:
                x = night(lg, g, other, start)
                if x and x["low"]:
                    c["opp_low_night"] = {"n": x["n"], "won": x["won"]}
            if not NIGHT_LEADS_FROM or day < NIGHT_LEADS_FROM:
                continue
            if lg == "nba" and mk == "ml":
                x = night(lg, g, side, start)
                if x and x["high"]:
                    c["high_night"] = True
            if lg == "ncaab" and mk == "spread" and side == "away":
                k = (g.get("id"), "hv")
                if k not in seen:
                    seen[k] = ln.high_visitor(games, g)
                if seen[k] is True:
                    c["high_visitor"] = True
        except Exception:                                    # noqa: BLE001 - a weight never breaks the board
            continue


NBA_SECOND_NIGHT_FROM = "2026-12-02"  # 🗓️ 12/1 DAILY STUDIES - S1 (sports_sched.py; results/studies/daily_1201/ s_today.py s1 / s1b):
NBA_SECOND_NIGHT_PTS = 1              # THE NBA DOG ON THE SECOND NIGHT OF A BACK-TO-BACK AT THE MORNING PRICE. The board bets the 8 AM
SCHED_LEADS_FROM = "2026-12-02"       # number; the 11/30 Nuggets +105 posted at 8:07 AM, sat three starters an hour before the tip and
#   closed +154. NBA 2020-26, the dog +100..+350 at the EARLY price (the paid 8 AM look 2020-22 / ESPN's open 2023-26)
#   on its second night, whoever it plays: won 351 of 1,076 where that price expected 378.2 (z -1.8), -12.2% against
#   -6.0% for every dog (the 8 AM look -12.7% on 566 / the open -11.6% on 510; under the pool 5 of 7 seasons; a
#   price-matched random set as bad 69 of 2,000). The close moves 0.8 points against it (t -3.7; 1.3 when the favorite
#   is rested) and AT THE CLOSE it is a fair dog (356 of 1,012 against 354.7, 2018-26): the leak is the hour we bet.
#   Why - a top-3 minutes man who played last night sits 29.9% of second nights against 18.5% of other nights, word
#   that comes after the board: with one sitting the early dog won 78 of 295 against 101.1 (-27.4%), with all three
#   playing it is an ordinary dog (-6.5%). A WEIGHT, never a gate or a hold: an NBA moneyline dog on / after this
#   Pacific day reads NBA_SECOND_NIGHT_PTS less on its dog score on its own second night (nba_second_night_pts in
#   dog_spots, inside STUDY_CAP) - HALF the usual weight on purpose (z 1.8 on wins, the placebo 3.5%, ~500 cells read
#   that day, not replayed on the board). No favorite read, spread, total or size moves; a posted pick is untouched;
#   unread = 0. Tracker tag sports_leads.NBA_SECOND_NIGHT_TAG judges it at 60 graded (the 8 AM price): over +5% = off
#   (None here), -15% or worse = the five checks for the full 2. THE OWNER'S OPTION, not wired (it holds a play
#   against the schedule): post an NBA dog on its second night only once its report is in.
#   SCHED_LEADS_FROM: two stamps the tracker alone reads (sports_sched) - alt_hangover (a hockey team's first game
#   after a road game in Denver / Salt Lake City: its dog 36 of 121 against 47.4, -31.2%) and before_break (a hockey
#   team's last game before 3+ days off: its dog 168 of 493 against 194.9, -17.8%). "9999" = off.


TOP_SAT_FROM = "2026-12-03"           # 🪑 12/2 DAILY STUDIES - S1 / S8 (sports_sched.top_sat_last; results/studies/daily_1202/ s_today.py
TOP_SAT_PTS = {"nba": 1, "nhl": 1}    # s1 s8, s_follow.py f1 f1b): A TOP-MINUTES MAN SAT THE TEAM'S LAST GAME. The second night's
DAILY_1202_LEADS_FROM = "2026-12-03"  # question one step earlier - what the 8 AM number does not know yet. A team's three men with
#   the most minutes a game this season (NBA 8+ box games, hockey the three skaters with the most ice time, 10+ games;
#   each in half of them or more): when one was NOT in the box of the team's last game, the DOG +100..+350 at the EARLY
#   price (the paid 8 AM look / ESPN's open) - NBA 2020-26 won 897 of 2,754 where that price expected 970.1 (z -2.95),
#   -11.1% against -6.8% for every dog and -1.8% for the dogs whose three all played (the 8 AM look -10.4% on 1,413 /
#   the open -11.8% on 1,341; under those dogs 5 of 7 seasons; a price-matched random set as bad 4 of 2,000; not on a
#   second night -9.7% on 2,239); hockey 2021-26 won 414 of 1,189 against 453.9 (z -2.4), -13.4% against -3.5% (the
#   8 AM look -21.8% on 233 / the open -11.3% on 956; 5 of 6 seasons down; placebo 2 of 2,000) - the top SCORER by
#   points is nothing there (159 of 407 against 157.7). Why: the man stays out about 3 times in 4 and the early price
#   reads as if he might play (those dogs 638 of 2,013 against 703.4); at the close, in the close's own band, the NBA
#   cell is near the base (1,138 of 3,308 against 1,160.4) - it is the morning number that is off, the one the board
#   bets. Favorites in the same spot are at their price. A WEIGHT, never a gate or a hold: an NBA / hockey moneyline
#   dog on / after this Pacific day reads TOP_SAT_PTS less on its dog score (top_sat_pts in dog_spots, inside
#   STUDY_CAP) - HALF the usual weight on purpose (~450 cells read that day, not replayed on the board). No favorite
#   read, spread, total or size moves; a posted pick is untouched; unread (no box of the team's LAST game on file, a
#   short season) = 0. Tracker tags sports_leads.NBA_TOP_SAT_TAG / NHL_TOP_SAT_TAG judge each at 60 graded: over +5% =
#   that league comes off (0 in TOP_SAT_PTS), -15% or worse = the five checks for the full 2. None in TOP_SAT_FROM =
#   off. DAILY_1202_LEADS_FROM: stamps the tracker alone reads - was_fav_last (a hockey side that was the favorite
#   the last time these two met this season: the dog tonight 686 of 1,552 against 661.2; flipped to a small favorite
#   573 of 1,140 against 597.8) and longest_price (a hockey dog at the longest price of its season: 155 of 517 against
#   171.0). "9999" = off.


NHL_B2B_WIN_FROM = "2026-12-19"       # 🌙 12/18 DAILY STUDIES - S4 / f4 (sports_sched.first_night; results/studies/daily_1218/ s_today.py
NHL_B2B_WIN_GOALS = 3                 # s4, s_follow.py): THE SECOND NIGHT AFTER A COMFORTABLE WIN. Asked by the 12/18 board (the
NHL_B2B_WIN_PTS = 1                   # Avalanche +100 Dog against the Hurricanes, shut out 1-0 the night before): the engine reads a
DAILY_1218_LEADS_FROM = "2026-12-19"  # back-to-back as one fact and had never read WHAT HAPPENED the first night. Every hockey game
B2B_LOSS_POINTS = 15                  # 2018-19 -> 12/4/2026 with one team on its second night and the other rested, ESPN's close: the
#   tired DOG +100..+350 as a whole won 374 of 1,167 where the close expected 442.8 (-18.7% - the built -3); the one that
#   WON THE FIRST NIGHT BY 3+ GOALS won 56 of 223 where the close expected 87.7 (z -4.4), -39.3% (2018-22 -36.6% / 2023-26
#   -42.4%, ESPN's open -46.1% on 103, 9 of 9 seasons under its price, a price-matched random set as bad 0 of 2,000, a
#   random 223 of the tired dogs themselves as bad 3 of 2,000; in the 2u band +100..+150 38 of 137 against 59.8). A step
#   at 3 (won by 1 -17.3%, by 2 +1.6% on 98, by 3 -35.9% on 147, by 4+ -45.7% on 76); not the built hot dog (NOT on a 3+
#   game win streak 40 of 165 against 63.9); home and road alike. Every price pooled the team on its second night off a
#   3+ goal win won 150 of 395 against 185.4 (z -3.7) and the puck line across it +16.4% on 397. About 400 cells were
#   read that day (the family bar |z| 3.9) - this one clears it. A WEIGHT, never a gate, a hold or a size: a hockey
#   moneyline DOG on / after this Pacific day, on its second night against a rested favorite, that won the night before
#   by NHL_B2B_WIN_GOALS+ reads NHL_B2B_WIN_PTS less on its dog score (nhl_b2b_win_pts in dog_spots, on top of the
#   built -3, inside STUDY_CAP) - HALF the usual hockey weight on purpose (against its own control it is z -2.8, not
#   replayed on the board, and the -3 already keeps most of these dogs off it). No favorite read, spread, total or size
#   moves; a posted pick is untouched; unread (no final first game on file, both teams on a second night) = 0. Tracker
#   tag sports_leads.NHL_B2B_WIN_DOG_TAG judges it at 30 graded: over +5% = off (None here), -25% or worse = the five
#   checks for the full 2. DAILY_1218_LEADS_FROM: four LEADS off the same stamps, never read by the board - the rested
#   hockey small favorite -150..-101 across such a team (95 of 153 against 81.6), the rested hockey dog against a
#   favorite on its second night that LOST the first by 3+ (33 of 93 against 38.4 - the Dog's / the 💎's own spot), the
#   NBA dog on its second night off a 15+ point LOSS (70 of 176 against 59.4) and the rested NBA side in the bet bands
#   across a team on its second night off a 15+ loss (39 of 127 against 54.5). None = no stamp / no read.


def nhl_b2b_win_pts(c):
    """🌙 (12/18) what a 3+ goal win the night before takes off a hockey moneyline DOG on its second night against a
    rested favorite: -NHL_B2B_WIN_PTS; 0 for a favorite, a spread, another league, a smaller win / a loss, an unread
    game or a game before NHL_B2B_WIN_FROM."""
    if c.get("league") != "nhl" or c.get("market", "ml") != "ml" or (c.get("odds") or 0) < 100:
        return 0
    if not NHL_B2B_WIN_FROM or (pt_day(c) or "") < NHL_B2B_WIN_FROM:
        return 0
    m = c.get("first_night_m")
    return -NHL_B2B_WIN_PTS if isinstance(m, int) and not isinstance(m, bool) and m >= NHL_B2B_WIN_GOALS else 0


def top_sat_pts(c):
    """🪑 (12/2) what a top-minutes man who sat its last game takes off an NBA / hockey moneyline DOG's score:
    -TOP_SAT_PTS[league]; 0 for a favorite, a spread, a team whose three all played, an unread team or a game before
    TOP_SAT_FROM."""
    lg = c.get("league")
    if lg not in TOP_SAT_PTS or c.get("market", "ml") != "ml" or (c.get("odds") or 0) < 100:
        return 0
    if not TOP_SAT_FROM or (pt_day(c) or "") < TOP_SAT_FROM:
        return 0
    n = c.get("top_sat_last")
    return -TOP_SAT_PTS[lg] if isinstance(n, int) and not isinstance(n, bool) and n >= 1 else 0


def mark_sched(games, cands):
    """🗓️ 12/1: second_night on an NBA moneyline side whose team played inside the back-to-back clock (read by
    nba_second_night_pts), alt_hangover / before_break on a hockey moneyline side (the tracker only). Unknown =
    nothing."""
    try:
        import sports_sched as ss
    except Exception:                                        # noqa: BLE001
        return
    for c in cands:
        lg, side = c.get("league"), c.get("side")
        if lg not in ("nba", "nhl") or c.get("market") != "ml" or side not in ("home", "away"):
            continue
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        if len(start) < 16 or not g.get(side):
            continue
        day = pt_day(c)
        try:
            if lg == "nba" and NBA_SECOND_NIGHT_FROM and day >= NBA_SECOND_NIGHT_FROM:
                x = ss.second_night(games, lg, g[side], start)
                if x is not None:
                    c["second_night"] = x
            if lg == "nhl" and SCHED_LEADS_FROM and day >= SCHED_LEADS_FROM:
                x = ss.altitude_hangover(games, lg, g, side)
                if x is True:
                    c["alt_hangover"] = True
                x = ss.before_break(games, lg, g[side], start)
                if x is True:
                    c["before_break"] = True
            if TOP_SAT_FROM and day >= TOP_SAT_FROM:               # 🪑 12/2: a top-minutes man sat the last game
                x = ss.top_sat_last(games, lg, g[side], start)
                if x is not None:
                    c["top_sat_last"] = x
            if (NHL_B2B_WIN_FROM and day >= NHL_B2B_WIN_FROM) or (DAILY_1218_LEADS_FROM and day >= DAILY_1218_LEADS_FROM):
                x = ss.first_night(games, lg, g, side)            # 🌙 12/18: the first night's margin on a back-to-back
                if x:
                    c.update(x)
            if lg == "nhl" and DAILY_1202_LEADS_FROM and day >= DAILY_1202_LEADS_FROM:   # (the tracker only)
                x = ss.was_fav_last(games, lg, g, side)
                if x is not None:
                    c["was_fav_last"], c["won_last_meeting"] = x
                x = ss.longest_price(games, lg, g, side)
                if x is True:
                    c["longest_price"] = True
        except Exception:                                    # noqa: BLE001 - a weight never breaks the board
            continue


H1_LEAN_LEADS_FROM = "2026-12-20"     # 🕐 12/19 DAILY STUDIES - S1 (sports_h1_lean; results/studies/daily_1219/s1_h1_ml.py): THE
#   FIRST-HALF MONEYLINE'S LEAN, the re-read the 11/28 study dated for 12/19. 11/28: the college hoops dog +100..+350
#   the book's first-half moneyline likes MORE than its own full-game price says (the top two fifths of the lean inside
#   its price bin and floor) -1.7% on 5,403, the rest -11.1% on 6,904 (both halves, a price-matched placebo 0 of 2,000
#   each way) - "real, not bettable at 8 AM": ESPN's file shows the first-half price near the tip. The hourly pre-tip log
#   (Action Network's consensus, 11/3 on) says the price IS up at the 8 AM board on 87% of college games (1,167 of
#   1,341), and on this season's dogs the 11/28 cut reads the same way without proving anything: likes it more 50 of
#   138 against 46.6 expected (+4.2%), the rest 155 of 406 against 147.8 (-1.0%); three hours before the tip 60 of 157
#   against 53.3 / 157 of 432 against 157.1; a price-matched set as good 328-703 of 2,000. NO WEIGHT - a TRACKER LEAD
#   from the games of this Pacific day: mark_h1_lean stamps h1_likes (True / False) on a college hoops moneyline dog
#   off the log's newest row; sports_leads.daily_1219_tags logs both sides of the cut; the board never reads it.
#   Judge at 100 graded on the "more" line: 8+ points of ROI over the "less" line = the five checks for a +1 on the
#   college dog read (the slot's own rows first). None = no stamp.


def mark_h1_lean(games, cands):
    """🕐 12/19 (the tracker only): h1_likes on a college hoops moneyline dog +100..+350 - does the book's first-half
    moneyline like it more than its full-game price says (sports_h1_lean.likes, the hourly log's newest row)? Unread
    (no row, no first-half price, a quiet log) = no stamp. Never read by the board."""
    if not H1_LEAN_LEADS_FROM:
        return
    try:
        import sports_h1_lean as hl
        rows = hl.latest()
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return
    for c in cands:
        try:
            if c.get("league") != "ncaab" or c.get("market") != "ml" or not 100 <= (c.get("odds") or 0) <= 350 \
                    or c.get("side") not in ("home", "away") or (pt_day(c) or "") < H1_LEAN_LEADS_FROM:
                continue
            row = rows.get(c.get("game_id"))
            if not row:
                continue
            g = (games or {}).get(c.get("game_id")) or {}
            x = hl.likes(row, c["side"], bool(c.get("neutral")) or str(g.get("neutral")) == "1")
            if x is not None:
                c["h1_likes"] = bool(x)
        except Exception:                                    # noqa: BLE001
            continue


DAILY_1215_LEADS_FROM = "2026-12-16"  # ☀️ 12/15 DAILY STUDIES - S1 / S2 / S3 (results/studies/daily_1215/): THE BACK-TO-BACK BY WHEN
#   ITS FIRST GAME WAS PLAYED - asked by the 12/15 board (the Flames +136 2u Dog: the Sabres' back-to-back opened with a
#   2 PM game, 29 hours before the puck). The engine reads a back-to-back as one fact (the last game started inside 29
#   hours) and had never read whether the first game was a night game (22-24 hours, a flight overnight) or a day game
#   (26-29 hours and a night in bed). HOCKEY: NO DIFFERENCE - the rested dog against a back-to-back +11.8% on 272 at
#   the early price when the first game was at night, +17.3% on 48 when it was a day game (the close moves 2.3 / 1.7
#   points to the dog either way); the dog ON one -24.7% on 477 / -28.6% on 87. The 29-hour clock is right, the +3
#   stands, the Flames' spot was the spot. THE NBA: a team on its second night after a DAY game does not play like a
#   team on a back-to-back - at every early price 71 of 132 where the price expected 60.6 (z +1.9, 6 of 7 seasons up)
#   against 882 of 1,954 where it expected 927.5 after a night game (z -2.2); as a dog 31 of 74 against 25.4 (+19.3%)
#   against 323 of 1,012 against 356.2 (-14.4%); the spread side ACROSS one covered -14.3% on 185 (held seasons 5 of
#   5 down). Under the day's bar (about 200 cells, |z| 3.7; the best new cell 2.1 on 84) and with no mechanism (the
#   top-minutes men sit as often after a day game - 14.9% against 12.0%): LEADS, the built -1 (NBA_SECOND_NIGHT_PTS)
#   stays on every second night. mark_1215 stamps an NBA side's b2b_first / opp_b2b_first ("day" / "night") for the
#   tracker only (sports_leads.daily_1215_tags) - the board never reads them. None = no stamp.


def mark_1215(games, cands):
    """☀️ 12/15 (the tracker only): b2b_first on an NBA side on the second leg of a back-to-back - "day" when the first
    game started before 5 PM on its own building's clock, else "night" - and opp_b2b_first for the team across.
    Unknown = nothing. Never read by the board."""
    if not DAILY_1215_LEADS_FROM:
        return
    try:
        import sports_sched as ss
    except Exception:                                        # noqa: BLE001
        return
    for c in cands:
        side = c.get("side")
        if c.get("league") != "nba" or side not in ("home", "away") or (pt_day(c) or "") < DAILY_1215_LEADS_FROM:
            continue
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        other = "away" if side == "home" else "home"
        if len(start) < 16 or not g.get(side) or not g.get(other):
            continue
        try:
            for key, tm in (("b2b_first", g[side]), ("opp_b2b_first", g[other])):
                x = ss.first_game_when(games, "nba", tm, start)
                if x:
                    c[key] = x
        except Exception:                                    # noqa: BLE001 - a lead never breaks the board
            continue


def nba_second_night_pts(c):
    """🗓️ (12/1) what its own second night takes off an NBA moneyline DOG's score: -NBA_SECOND_NIGHT_PTS; 0 for a
    favorite, a spread, a rested / unread team or a game before NBA_SECOND_NIGHT_FROM."""
    if c.get("league") != "nba" or c.get("market", "ml") != "ml" or (c.get("odds") or 0) < 100:
        return 0
    if not NBA_SECOND_NIGHT_FROM or (pt_day(c) or "") < NBA_SECOND_NIGHT_FROM:
        return 0
    return -NBA_SECOND_NIGHT_PTS if c.get("second_night") is True else 0


def ncaab_low_night_pts(c):
    """📉 (11/30) what the favorite's season-low night takes off a college hoops dog's score: -NCAAB_LOW_NIGHT_PTS (the
    built "+2, the favorite lost its last game" taken back) when that loss was the favorite's fewest points of the
    season with sports_low_night.LOW_GAMES+ games before it; 0 otherwise / unread / before NCAAB_LOW_NIGHT_FROM."""
    x = c.get("opp_low_night")
    if not NCAAB_LOW_NIGHT_FROM or c.get("league") != "ncaab" or not isinstance(x, dict):
        return 0.0
    if (pt_day(c) or "") < NCAAB_LOW_NIGHT_FROM or x.get("won") is not False:
        return 0.0
    import sports_low_night as ln
    return -float(NCAAB_LOW_NIGHT_PTS) if (x.get("n") or 0) >= ln.LOW_GAMES else 0.0


NCAAB_RESUME_FROM = "2026-12-04"      # 🏆 12/3 DAILY STUDIES - S1 -> f1 (sports_resume.py; results/studies/daily_1203/): THE RESUME
NCAAB_RESUME_PTS = 1                  # DOG. The cards sell a dog with its best win; put against the price, the dog with the resume a
NCAAB_RESUME_MONTHS = ("01", "02", "03")   # tout quotes loses. A college hoops dog +100..+350 rated below tonight's favorite
DAILY_1203_LEADS_FROM = "2026-12-04"  # (a walk-forward rating, D1 games) that already BEAT a team rated above that favorite while
#   the favorite already LOST to a team rated below the dog, both 5+ D1 games in: 1,288 of 3,844 where the no-vig close
#   expected 1,377.2 (z -3.0), -11.2% against -5.9% for the other dogs rated below their favorite (train -15.1% / held
#   -8.3%, ESPN's open -9.4%, a price-matched set as bad 10 of 2,000). Not the cold dog and not the upset hangover (the
#   controls); it is league play away from home - January-March on the road or a neutral floor 833 of 2,748 against
#   939.4 (z -4.3), -15.6% (train -18.3% / held -13.6%, the open -12.8%, placebo 0 of 2,000, 7 of 8 seasons down, the
#   last one +1%) against -5.0% on 3,364 without the resume; at home -3.5% on 848, November-December +11.9% on 248.
#   The NFL twin runs the same way (154 of 493 against 173.7); college football says nothing. For a game on / after
#   NCAAB_RESUME_FROM in NCAAB_RESUME_MONTHS, a road / neutral dog with the resume reads NCAAB_RESUME_PTS less on its
#   dog score (dog_spots, inside STUDY_CAP) - a WEIGHT, never a gate, a pick or a size: no favorite read, spread or
#   total moves; unread (no D1 set, under 5 D1 games) = 0. HALF the usual weight on purpose (the month / floor cut came
#   out of the control table, the last full season is flat, ~730 cells that day, not replayed on the board): tracker
#   tag sports_leads.NCAAB_RESUME_TAG judges it at 60 graded - over +5% = off, -15% or worse = the five checks for the
#   full 2. None in the constant = off. DAILY_1203_LEADS_FROM: one stamp the tracker alone reads - vs_home_l3 (an NBA
#   road side facing a home team that lost its last 3 home games: the dog 135 of 299 against 111.7, +16.4%).


def mark_resume(games, cands):
    """🏆 12/3: resume_dog on a college hoops moneyline side (sports_resume.read - True / False; unread = nothing; read
    by ncaab_resume_pts) and vs_home_l3 on an NBA road moneyline side (the tracker only)."""
    try:
        import sports_resume as sr
    except Exception:                                        # noqa: BLE001
        return
    seen = {}
    for c in cands:
        lg, side = c.get("league"), c.get("side")
        if c.get("market") != "ml" or lg not in ("ncaab", "nba") or side not in ("home", "away"):
            continue
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        if len(start) < 10 or not g.get("home") or not g.get("away"):
            continue
        day = pt_day(c) or ""
        other = "away" if side == "home" else "home"
        try:
            if lg == "ncaab" and NCAAB_RESUME_FROM and day >= NCAAB_RESUME_FROM:
                x = sr.read(games, g[side], g[other], start)
                if x is not None:
                    c["resume_dog"] = bool(x["resume"])
            if lg == "nba" and side == "away" and DAILY_1203_LEADS_FROM and day >= DAILY_1203_LEADS_FROM:
                k = g.get("id") or c.get("game_id")
                if k not in seen:
                    seen[k] = sr.home_lost3(games, "nba", g)
                if seen[k] is not None:
                    c["vs_home_l3"] = bool(seen[k])
        except Exception:                                    # noqa: BLE001 - a weight never breaks the board
            continue


NCAAB_BUILDING_FROM = "2026-12-06"    # 🏟️ 12/5 DAILY STUDIES - S4 -> f4 (sports_building.py; results/studies/daily_1205/s_today.py s4,
NCAAB_BUILDING_FAV_W = -0.01          # s_follow.py f4; SPORTS_FINDINGS "12/5 - DAILY STUDIES"): THE BUILDING. The books price home
NCAAB_BUILDING_FAV_BAND = (-150, -101)   # court about flat; a team's own home edge is not flat and it carries over. HOME EDGE =
NCAAB_BUILDING_SPREAD_W = 0.02        # (margin a game at home - margin a game on the road) / 2 over the TWO SEASONS BEFORE this one,
#   Division I games on true home floors, 12+ of each, ranked among the teams that have one; the bottom fifth = a WEAK
#   building (mostly good road teams - Toledo, Belmont, Charleston, UC Irvine this season). At ESPN's close 2018-26 the
#   home team in one fails its number: ATS -8.4% on 5,066 (train 2018-21 -10.6% / held 2022-26 -6.6%, 8 of 9 seasons
#   down, a random set of home sides as bad 2 of 2,000), LAYING POINTS -10.5% on 3,440 (train -11.9%, every held season
#   down, 0 of 2,000; the visitor getting them +1.5% - about 53 covers in 100), and as a SMALL FAVORITE -150..-101 it
#   won 357 of 723 where the close expected 386.4 (z -2.2), -11.6% (train -14.0% / held -10.0%, 9 of 9 seasons down,
#   the open -9.7%, a price-matched set as bad 23 of 2,000) - the favorite slot's and the college max play's band.
#   HONEST: a STEP, not a slope (the other four fifths of buildings sit on the base, -0.1% to -2.3% for the small
#   favorite); the same read off ONE season back says it more quietly (ATS -6.2% on 4,910, the small favorite -8.7% on
#   696); the home DOG in a weak building is at its price (477 of 1,253 against 463.4); the NBA and hockey twins lean
#   the same way against the number (the NBA home team in a bottom-tenth building ATS -7.2% on 965, the hockey visitor
#   as a favorite in a weak building 255 of 360 against 229.5) and are not built; ~1,400 cells were read that day; the
#   stack play's own replay rows are not on this machine. SO, from the games of NCAAB_BUILDING_FROM (Pacific), true
#   home floors only, WEIGHTS, never a gate, a pick or a size: (1) a college hoops HOME moneyline favorite in
#   NCAAB_BUILDING_FAV_BAND in a weak building reads NCAAB_BUILDING_FAV_W on its weighed read (floor own - FAV_CAP) -
#   HALF the usual favorite fade on purpose; it only ever lowers a favorite's read; (2) the SPREAD RANK reads
#   -NCAAB_BUILDING_SPREAD_W on a home side laying points there and + on the visitor getting them (rank_p) - NOT in the
#   1/2u stack play's stack until the stack play's own replay sees it (the 11/20 tune-up's path), so with leans off it
#   changes no pick. Unread (no D1 set, a building without two seasons on file, a neutral floor) = nothing. No dog
#   read, total or size moves. The tracker judges both (sports_leads.NCAAB_BUILDING_FAV_TAG at 50 graded: the faded
#   favorites at -4% or better = the weight comes off, -12% or worse = the five checks for the full -0.02;
#   NCAAB_BUILDING_SPREAD_TAG at 100: the visitor under 50% covered = off). None = off.
DAILY_1205_LEADS_FROM = "2026-12-06"  # 🪫 12/5 DAILY STUDIES - S1 / S2 / S6 / S7 (results/studies/daily_1205/): stamps the TRACKER
#   alone reads, never the board (nothing here cleared the five checks in a band the engine bets): league_early on a
#   college hoops side (last season's league mates meeting before Jan 1 on a true home floor - the home side ATS -9.2%
#   on 972, 9 of 9 seasons down; the road dog 160 of 412 against 147.1); short_night / vs_short_night on an NBA side (a
#   top-3 minutes man played 60% or less of his minutes last game, no blowout: that team ATS +11.8% on 296, the dog
#   facing it 25 of 97 against 34.8); cross_conf on an NFL side (the home dog in an AFC-NFC game 64 of 211 against
#   77.8, the first fair number 52 of 175 against 64.4); faced_best on an NFL moneyline side (its last game was
#   against a top-tenth team: the dog 37 of 133 against 47.0). Unread = no stamp. None = off.


def mark_building(games, cands):
    """🏟️ 12/5: weak_building on a college hoops side (ml / spread) of a true home game whose HOME team's building is
    in the bottom fifth of home edges (sports_building.weak) - True / False, unread = no stamp; from
    NCAAB_BUILDING_FROM. league_early on the same sides from DAILY_1205_LEADS_FROM (sports_building.league_early)."""
    if not NCAAB_BUILDING_FROM and not DAILY_1205_LEADS_FROM:
        return
    hoops = [c for c in cands if c.get("league") == "ncaab" and c.get("market") in ("ml", "spread")
             and c.get("side") in ("home", "away")]
    if not hoops:
        return
    try:
        import sports_building as sb_
    except Exception:                                        # noqa: BLE001
        return
    seen = {}
    for c in hoops:
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        if len(start) < 10 or not g.get("home") or not g.get("away") or str(g.get("stype") or "2") != "2":
            continue
        gid, day = g.get("id") or c.get("game_id"), pt_day(c) or ""
        try:
            if gid not in seen:
                neutral = str(g.get("neutral") or "0") == "1"
                seen[gid] = (None if neutral else sb_.weak(games, g["home"], start), sb_.league_early(games, g))
            wk, le = seen[gid]
            if NCAAB_BUILDING_FROM and day >= NCAAB_BUILDING_FROM and wk is not None:
                c["weak_building"] = bool(wk)
            if DAILY_1205_LEADS_FROM and day >= DAILY_1205_LEADS_FROM and le is not None:
                c["league_early"] = bool(le)
        except Exception:                                    # noqa: BLE001 - a weight never breaks the board
            continue


def weigh_ncaab_building_fav(cands):
    """🏟️ 12/5: the college hoops HOME moneyline favorite in NCAAB_BUILDING_FAV_BAND in a weak building - its weighed
    read goes down NCAAB_BUILDING_FAV_W (floor own - FAV_CAP). A weight, never a trigger; it only lowers a read."""
    if not NCAAB_BUILDING_FROM:
        return
    for c in cands:
        if c.get("league") != "ncaab" or c.get("market") != "ml" or c.get("side") != "home" or c.get("weak_building") is not True:
            continue
        if not (NCAAB_BUILDING_FAV_BAND[0] <= (c.get("odds") or 0) <= NCAAB_BUILDING_FAV_BAND[1]):
            continue
        if c.get("edge_own") is None or not c.get("dec") or (pt_day(c) or "") < NCAAB_BUILDING_FROM:
            continue
        own = (c["edge_own"] + 1) / c["dec"]
        base = c["w_p"] if c.get("w_p") is not None else own
        c["w_p"] = round(min(0.95, max(0.05, max(own - FAV_CAP, base + NCAAB_BUILDING_FAV_W))), 4)
        c["building_fav"] = True


def ncaab_building_spread_w(c):
    """🏟️ 12/5: the rank weight on a college hoops SPREAD side of a true home game in a weak building: the home side
    laying points -NCAAB_BUILDING_SPREAD_W, the visitor getting them +; anything else / unread = 0."""
    if not NCAAB_BUILDING_FROM or c.get("league") != "ncaab" or c.get("market") != "spread" or c.get("weak_building") is not True:
        return 0.0
    if (pt_day(c) or "") < NCAAB_BUILDING_FROM:
        return 0.0
    try:
        line = float(c.get("line"))
    except (TypeError, ValueError):
        return 0.0
    if c.get("side") == "home" and line < 0:
        return -NCAAB_BUILDING_SPREAD_W
    if c.get("side") == "away" and line > 0:
        return NCAAB_BUILDING_SPREAD_W
    return 0.0


DAILY_1206_LEADS_FROM = "2026-12-07"  # 👌 12/6 DAILY STUDIES - S2 (results/studies/daily_1206/): a stamp the TRACKER alone
#   reads, never the board. case_threes on a college hoops side (ml / spread): the card's own "threes" matchup edge
#   would fire for it (sports_card_sell.threes_edge - we shoot it well from three, they let teams shoot it well, both
#   teams' D1 boxes before the game). That side ATS -9.5% on 3,418 at the close 2021-26 (train -12.0% / held -6.2%)
#   and as a small favorite -150..-101 213 of 463 where the close expected 246.3 (z -3.1, both halves, the open
#   -18.9%, a price-matched set as bad 0 of 2,000). About 130 cells were read that day - counted against all of them
#   it does not clear (z 3.4 would), and it is the built three-point-luck read's cousin, so NO WEIGHT: a lead.
#   Unread = no stamp. None = off.


def mark_1206(games, cands):
    """👌 12/6 (the tracker's lead): case_threes on a college hoops moneyline / spread side - True / False, unread = no
    stamp (sports_card_sell.threes_edge). Never read by the board."""
    if not DAILY_1206_LEADS_FROM:
        return
    hoops = [c for c in cands if c.get("league") == "ncaab" and c.get("market") in ("ml", "spread")
             and c.get("side") in ("home", "away") and (pt_day(c) or "") >= DAILY_1206_LEADS_FROM]
    if not hoops:
        return
    try:
        import sports_card_sell as cs_
    except Exception:                                        # noqa: BLE001
        return
    seen = {}
    for c in hoops:
        g = (games or {}).get(c.get("game_id")) or {}
        if not g.get("home") or not g.get("away") or str(g.get("stype") or "2") != "2":
            continue
        key = (c.get("game_id"), c["side"])
        try:
            if key not in seen:
                seen[key] = cs_.threes_edge(games, g, c["side"])
            if seen[key] is not None:
                c["case_threes"] = bool(seen[key])
        except Exception:                                    # noqa: BLE001 - a lead never breaks the board
            continue


def mark_1205(games, cands, elo=None):
    """🪫 12/5 (the tracker's leads): short_night / vs_short_night on an NBA side (sports_sched.short_night), cross_conf
    on an NFL side (sports_sched.nfl_cross), faced_best on an NFL moneyline side (sports_sched.faced_best off the
    engine's ratings). Never read by the board; unread = no stamp."""
    if not DAILY_1205_LEADS_FROM:
        return
    try:
        import sports_sched as ss
    except Exception:                                        # noqa: BLE001
        return
    seen = {}
    for c in cands:
        lg, side = c.get("league"), c.get("side")
        if lg not in ("nba", "nfl") or side not in ("home", "away") or c.get("market", "ml") not in ("ml", "spread"):
            continue
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        if len(start) < 16 or not g.get("home") or not g.get("away") or str(g.get("stype") or "2") != "2":
            continue
        if (pt_day(c) or "") < DAILY_1205_LEADS_FROM:
            continue
        other = "away" if side == "home" else "home"
        gid = g.get("id") or c.get("game_id")
        try:
            if lg == "nba":
                for who in (side, other):
                    if (gid, who) not in seen:
                        seen[(gid, who)] = ss.short_night(games, lg, g[who], start)
                me, th = seen[(gid, side)], seen[(gid, other)]
                if me is not None:
                    c["short_night"] = bool(me)
                if th is not None:
                    c["vs_short_night"] = bool(th)
            else:
                if (gid, "x") not in seen:
                    seen[(gid, "x")] = None if str(g.get("neutral") or "0") == "1" else ss.nfl_cross(g)
                if seen[(gid, "x")] is not None:
                    c["cross_conf"] = bool(seen[(gid, "x")])
                r = getattr((elo or {}).get("nfl"), "r", None)
                if c.get("market", "ml") == "ml" and r:
                    if (gid, side) not in seen:
                        seen[(gid, side)] = ss.faced_best(games, lg, g[side], start, g[other], r)
                    if seen[(gid, side)] is not None:
                        c["faced_best"] = bool(seen[(gid, side)])
        except Exception:                                    # noqa: BLE001 - a lead never breaks the board
            continue


DAILY_1204_LEADS_FROM = "2026-12-05"  # 🏈 12/4 DAILY STUDIES - S4 -> f4, S8 -> f8 (sports_sched.last_result; results/studies/
#   daily_1204/): WHAT THE TEAM DID IN ITS LAST GAME AGAINST THE NUMBER - stamps the TRACKER alone reads, never the
#   board (no weight cleared the five checks on its own band): on a football side (moneyline or spread, a regular-
#   season game) last_wnc (it WON its last game and did NOT cover: college 822 of 1,350 against 783.1 at every price,
#   53.9% covered the next time, a random set as good 1 of 2,000) / vs_wnc (the side across one) / last_lc (it LOST and
#   COVERED: the NFL 129 of 351 against 146.8, 44.7% covered the next time) / vs_lc; on an NBA / hockey moneyline side
#   upset_victim (it lost its last game outright as a sports_sched.UPSET_CUT or shorter favorite: hockey 416 of 694
#   against 392.1 the next time out) / vs_upset_victim (the NBA small favorite facing one 57 of 131 against 69.5).
#   Unread (no earlier game, that game has no closing number) = no stamp. None = off.


def mark_last(games, cands):
    """🏈 12/4: last_wnc / last_lc / vs_wnc / vs_lc on a football side and upset_victim / vs_upset_victim on an NBA /
    hockey moneyline side - what each team did in its last regular-season game against the number
    (sports_sched.last_result). The tracker only; unread = nothing."""
    if not DAILY_1204_LEADS_FROM:
        return
    try:
        import sports_sched as ss
    except Exception:                                        # noqa: BLE001
        return
    seen = {}
    for c in cands:
        lg, side = c.get("league"), c.get("side")
        if lg not in ("nfl", "ncaaf", "nba", "nhl") or side not in ("home", "away"):
            continue
        if c.get("market", "ml") not in (("ml", "spread") if lg in ("nfl", "ncaaf") else ("ml",)):
            continue
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        if len(start) < 16 or not g.get("home") or not g.get("away") or str(g.get("stype") or "2") != "2":
            continue
        if (pt_day(c) or "") < DAILY_1204_LEADS_FROM:
            continue
        other = "away" if side == "home" else "home"
        gid = g.get("id") or c.get("game_id")
        try:
            for who in (side, other):
                if (gid, who) not in seen:
                    seen[(gid, who)] = ss.last_result(games, lg, g[who], start)
            me, th = seen[(gid, side)], seen[(gid, other)]
            if lg in ("nfl", "ncaaf"):
                for x, wnc, lc in ((me, "last_wnc", "last_lc"), (th, "vs_wnc", "vs_lc")):
                    if x is not None and x["cov"] is not None:
                        c[wnc] = bool(x["won"] and not x["cov"])
                        c[lc] = bool(not x["won"] and x["cov"])
            else:
                cut = ss.UPSET_CUT[lg]
                for x, key in ((me, "upset_victim"), (th, "vs_upset_victim")):
                    if x is not None and x["ml"] is not None:
                        c[key] = bool(not x["won"] and x["ml"] <= cut)
        except Exception:                                    # noqa: BLE001 - a lead never breaks the board
            continue


def ncaab_resume_pts(c):
    """🏆 (12/3) what the resume takes off a college hoops dog's score: -NCAAB_RESUME_PTS for a moneyline dog
    +100..+350 on the road or a neutral floor, in a NCAAB_RESUME_MONTHS game on / after NCAAB_RESUME_FROM, that
    mark_resume stamped resume_dog True; 0 otherwise / unread."""
    if not NCAAB_RESUME_FROM or c.get("league") != "ncaab" or c.get("market", "ml") != "ml" or c.get("resume_dog") is not True:
        return 0.0
    day = pt_day(c) or ""
    if day < NCAAB_RESUME_FROM or day[5:7] not in NCAAB_RESUME_MONTHS:
        return 0.0
    if not DOG_MIN <= (c.get("odds") or 0) <= DAILY_DOG_MAX:
        return 0.0
    if c.get("home") and not c.get("neutral"):
        return 0.0
    return -float(NCAAB_RESUME_PTS)


HALVES_FROM = "2026-11-26"         # ⏱️ 11/25 DAILY STUDIES - S9 (sports_second_half.py): the college hoops SECOND-HALF team (second-
#   half margin minus first-half margin a game, the league's top fifth) as a ROAD favorite - a TRACKER LEAD, no weight:
#   the home side getting points across it ATS +6.8% on 1,122 (placebo 0 of 2,000), the home dog +4.7% on 915 against
#   -5.9% - but only the top fifth shows it and a last-10-games read is flat. Stamps only (second_half_road /
#   vs_second_half_road) - nothing on the board reads them. "9999" = off.


def mark_halves(games, cands):
    """⏱️ 11/25: the second-half road team's two stamps the tracker reads (sports_leads.daily_1125_tags) - never a
    weight: second_half_road on the ROAD side whose team is a second-half team (true road floor), vs_second_half_road
    on the home side across it; unknown = nothing; games before HALVES_FROM untouched."""
    try:
        import sports_second_half
    except Exception:                                        # noqa: BLE001
        return
    for c in cands:
        if c.get("league") != "ncaab" or c.get("market") not in ("ml", "spread") or c.get("side") not in ("home", "away") \
                or pt_day(c) < HALVES_FROM:
            continue
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        if len(start) < 10 or str(g.get("neutral") or "0") == "1" or not g.get("home") or not g.get("away"):
            continue
        try:
            if sports_second_half.second_half_team(games, g["away"], start) is True:
                c["second_half_road" if c["side"] == "away" else "vs_second_half_road"] = True
        except Exception:                                    # noqa: BLE001 - a lead never breaks the board
            continue


def mark_ncaab_star_back(games, cands):
    """star_back (the top scorer's 2nd game back - sports_ncaab_roster.star_back) on that side, opp_star_back across
    with the fact as a reason; star_back_who = (name, points a game, games he missed)."""
    hoops = [c for c in cands if c.get("league") == "ncaab" and c.get("market") in ("ml", "spread")]
    if not hoops:
        return
    import sports_ncaab_roster as nr
    seen = {}
    for c in hoops:
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        for side in ("home", "away"):
            key = (c.get("game_id"), side)
            if key not in seen:
                try:
                    seen[key] = nr.star_back(games, g.get(side), start) if g.get(side) else None
                except Exception:                            # noqa: BLE001
                    seen[key] = None
        me = seen.get((c.get("game_id"), c.get("side")))
        op = seen.get((c.get("game_id"), "away" if c.get("side") == "home" else "home"))
        if me and me["back2"]:
            c["star_back"] = True
            c["star_back_who"] = (me["name"], me["ppg"], me["missed"])
        if op and op["back2"]:
            c["opp_star_back"] = True
            c["reasons"] = c["reasons"] + [f"their top scorer {op['name']} ({op['ppg']} a game) is in his second game back "
                                           f"after sitting {op['missed']} - the books price him all the way back and that "
                                           "side came up short 5 of 5 seasons (-25% against the number)"]


def weigh_ncaab_star_back_fav(cands):
    """A college hoops -101..-250 moneyline favorite in its top scorer's 2nd game back: its weighed read goes down
    NCAAB_STAR_BACK_W (floor own - FAV_CAP) - a weight, never a trigger."""
    for c in cands:
        if c.get("league") != "ncaab" or c.get("market") != "ml" or not c.get("star_back"):
            continue
        if not (NCAAB_STAR_BACK_FAV_BAND[0] <= c.get("odds", 0) <= NCAAB_STAR_BACK_FAV_BAND[1]):
            continue
        if c.get("edge_own") is None or not c.get("dec"):
            continue
        own = (c["edge_own"] + 1) / c["dec"]
        base = c["w_p"] if c.get("w_p") is not None else own
        c["w_p"] = round(min(0.95, max(0.05, max(own - FAV_CAP, base - NCAAB_STAR_BACK_W))), 4)
        c["ncaab_star_back_fav"] = True


def ncaab_star_back_spread_w(c):
    """The spread rank nudge: -NCAAB_STAR_BACK_W on the side in its star's 2nd game back, +NCAAB_STAR_BACK_W across."""
    if c.get("league") != "ncaab" or c.get("market") != "spread":
        return 0.0
    if c.get("star_back"):
        return -NCAAB_STAR_BACK_W
    if c.get("opp_star_back"):
        return NCAAB_STAR_BACK_W
    return 0.0


SUSP_HOLD_FROM = "2026-12-07"   # 🚫 12/6 daily studies (the board check): A SUSPENSION IN THE NEWS SINCE THE TEAM LAST
#   PLAYED = WHO PLAYS IS UNKNOWN. Fairfield +230 went up 2u on 12/6 - the biggest play on the board - the morning after
#   "9 ejected, 6 suspended as benches clear in wild Manhattan-Fairfield brawl" and "Suspensions added to 5 players
#   involved in Fairfield-Manhattan brawl". Both headlines were in our own news file and stamped on the leg
#   (turmoil_news - "fields and a tracker"); the injury feed listed one Fairfield man out, college feeds carry no
#   suspensions, and the box scores can't say who sits until the team has played again. The owner's rule (10/1 / 10/2:
#   "never false information"; a team whose availability we can't see is UNKNOWN, never healthy - it gets no pick).
#   For a game on / after this Pacific day a college hoops side with a suspension headline ABOUT ITS OWN TEAM dated on
#   / after the day of its last finished game (US Eastern day; no game on file this season = every headline inside the
#   news window) is held before the post like a side the injury rules hold (the run log names the headline). Once the
#   team has played a game after the headline the box scores show who sat (the roster reads take it from there) and
#   the hold is gone. A pre-post hold only: a posted pick stays (once posted, it stays), no read / price / size moves,
#   their suspension stays the reason it was. None = off.


SUSP_COACH = re.compile(r"suspended (?:(?:head|assistant|interim|associate head) )?coach\b|\b[Cc]oach(?:'s|’s)? suspension\b|"
                        r"suspension (?:of|for) (?:(?:head|assistant|interim) )?coach\b|"
                        r"\b[Cc]oach [A-Z][\w.'-]+(?: [A-Z][\w.'-]+)? (?:(?:is|was|has been|gets) suspended\b|"
                        r"(?:serves|serving|begins|starts) (?:a |his )?suspension\b|"
                        r"suspended (?:by|for|indefinitely|(?:\d+|one|two|three|four|five) games?)\b)")
#   🚫 12/27 daily (the 12/28 dry run): "no units on LSU: a suspension in the news since their last game - who plays is
#   unknown" stood on "No. 4 LSU plays without suspended coach Will Wade in 83-66 victory over Louisiana-Lafayette". A
#   COACH who sits is no man missing from the floor: who plays is known. The headline stays the turmoil fact it was;
#   it is no pre-post hold. ("Coach Smith suspends guard X" is still a player's suspension.)


def susp_fresh(c, events, start):
    """🚫 12/6: the newest suspension headline about this side's own team that its box scores can't have seen yet -
    dated on / after the US Eastern day of the team's last game before `start` (events: [(date, headline)]). None when
    there is none, the switch is off or the game is before SUSP_HOLD_FROM."""
    if not SUSP_HOLD_FROM or not events or pt_day(c) < SUSP_HOLD_FROM:
        return None
    team = c.get("team_id")
    prev = [s for k in (("ncaab", team), ("ncaab", str(team))) for s in LAST_STARTS.get(k, []) if s < start]
    last = ""
    if prev:
        try:
            last = (datetime.strptime(max(prev)[:16], "%Y-%m-%dT%H:%M") - timedelta(hours=5)).date().isoformat()
        except ValueError:
            last = max(prev)[:10]
    coach = susp_coach_name(c, start)
    fresh = sorted((d, h) for d, h in events if d >= last and not susp_is_coach(h, coach))   # (12/27: a coach's is no hold)
    return fresh[-1][1] if fresh else None


def susp_coach_name(c, start):
    """The side's head coach by the coach table ('' = not on file) - for susp_is_coach."""
    if c.get("coach_name"):
        return str(c["coach_name"])
    try:
        import sports_ncaab_coaches as nc
        return str((nc.state(c.get("team_id"), start) or {}).get("coach") or "")
    except Exception:                                        # noqa: BLE001 - unknown is "no coach on file"
        return ""


def susp_is_coach(headline, coach=""):
    """🚫 12/27: does this suspension headline say the suspended one is the COACH - by the word (SUSP_COACH), or by the
    head coach's own name where the table holds it ("in first game without suspended Will Wade")? A headline where the
    coach is the one doing the suspending ("Wade suspends two starters") is a player's."""
    h = str(headline or "")
    if SUSP_COACH.search(h):
        return True
    last = (coach or "").split()[-1] if (coach or "").split() else ""
    if len(last) < 3 or last not in h:
        return False
    n = re.escape(last)
    return bool(re.search(rf"suspended (?:[A-Z][\w.'-]+ )?{n}\b|\b{n}(?:'s|’s)? suspension\b|"
                          rf"\b{n} (?:is|was|has been|gets) suspended\b|without (?:[A-Z][\w.'-]+ )?{n}\b", h))


def susp_hold(cands):
    """🚫 12/6: every side stamped susp_hold (susp_fresh) is held like a side the injury rules hold - its "hurt" list
    names the headline. Returns the held sides (the board prints them)."""
    out = []
    for c in cands or []:
        if c.get("susp_hold") and not c.get("hurt"):
            c["hurt"] = [f'a suspension in the news since their last game - who plays is unknown ("{c["susp_hold"]}")']
            c["hurt_susp"] = True
            out.append(c)
    return out


def mark_ncaab_turmoil(games, cands):
    """The team-in-shambles read: turmoil (regulars lost within 3 weeks, from the box - sports_ncaab_roster.turmoil)
    and turmoil_news (this team's recent news of NCAAB_TURMOIL_KINDS, sports_news) on every college hoops side,
    opp_turmoil / opp_turmoil_news across with the facts as reasons. Fields and a tracker, never a weight."""
    hoops = [c for c in cands if c.get("league") == "ncaab" and c.get("market") in ("ml", "spread")]
    if not hoops:
        return
    import sports_ncaab_roster as nr
    try:
        import sports_news
        news = sports_news.load()
    except Exception:                                        # noqa: BLE001
        news = {}
    seen, nseen, sus = {}, {}, {}
    for c in hoops:
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        for side in ("home", "away"):
            key = (c.get("game_id"), side)
            if key not in seen:
                try:
                    seen[key] = nr.turmoil(games, g.get(side), start) if g.get(side) else None
                except Exception:                            # noqa: BLE001
                    seen[key] = None
            t = g.get(side)
            if t and t not in nseen:
                try:
                    cut = _days_back(start, sports_news.DRAMA_DAYS)
                    evs = [e for e in sports_news.drama(
                        news, "ncaab", t, name=g.get(side + "_name") or "?",   # (11/11: a headline ABOUT this team only)
                        others=league_team_names(games or {}).get("ncaab", ()))
                        if e.get("kind") in NCAAB_TURMOIL_KINDS and str(e.get("date", "")) >= cut]
                    nseen[t] = [(e["kind"], e["headline"]) for e in evs]
                    sus[t] = [(str(e.get("date", "")), e["headline"]) for e in evs if e.get("kind") == "suspension"]
                except Exception:                            # noqa: BLE001
                    nseen[t] = []
        me = seen.get((c.get("game_id"), c.get("side")))
        op = seen.get((c.get("game_id"), "away" if c.get("side") == "home" else "home"))
        mine_news = nseen.get(g.get(c.get("side")) or "", [])
        opp_news = nseen.get(g.get("away" if c.get("side") == "home" else "home") or "", [])
        if me:
            c["turmoil"] = me["lost"]
            c["turmoil_who"] = me["who"]
        if mine_news:
            c["turmoil_news"] = mine_news
        sh = susp_fresh(c, sus.get(g.get(c.get("side")) or "", []), start)
        if sh:
            c["susp_hold"] = sh                              # 🚫 12/6: who plays is UNKNOWN (susp_hold in the board)
        if op and op["lost"]:
            c["opp_turmoil"] = op["lost"]
            names = ", ".join(f"{n} ({m:.0f} minutes a game)" for n, m, _ in op["who"][:3])
            c["reasons"] = c["reasons"] + [f"they've lost {op['lost']} rotation {'man' if op['lost'] == 1 else 'men'} in the "
                                           f"last three weeks - {names}"]
        if opp_news:
            c["opp_turmoil_news"] = opp_news
            kind, head = opp_news[0]
            c["reasons"] = c["reasons"] + [f"{kind} on their side this week: {head}"]


def _days_back(start, days):
    """The ISO date `days` before `start` (a day string)."""
    try:
        return (datetime.fromisoformat(str(start).replace("Z", "+00:00")) - timedelta(days=days)).strftime("%Y-%m-%d")
    except ValueError:
        return "0000-00-00"


NCAAB_COLD_REASON_FROM = "2026-12-10"   # 🥶 12/9 board check (the Maryland +4.5 stack play's second named reason: "they're
#   shooting 4 points under their season clip over the last five - a cold-shooting dog lost -15% in Jan-Mar" - about
#   Michigan St, the FAVORITE, on December 9th): the 11/4 study's cell is a DOG in January-March (a tracker lead), and
#   the reason was written on the side across ANY cold-shooting team in any month. Any reason counts as a side's "named
#   reason" (the floor, the value plays), so a claim outside its own study could stand a play up. For a game on / after
#   this Pacific day the reason is written only inside the cell - the cold team is the dog (we are the minus-money
#   moneyline side / the side laying points) and the game is in January-March. The opp_cold_shoot stamp, the tracker
#   lead and every weight are untouched; no posted pick stood on it alone (2 posted legs ever carried it, neither as
#   its only reason). None = the reason on every cold team again.


def cold_reason_ok(c, start=None):
    """May the 'cold-shooting dog lost -15% in Jan-Mar' reason be written on this side (the side ACROSS the cold
    team)? From NCAAB_COLD_REASON_FROM only inside the study's cell: the cold team is the dog, January-March."""
    if not NCAAB_COLD_REASON_FROM or (pt_day(c) or "") < NCAAB_COLD_REASON_FROM:
        return True
    try:
        month = (datetime.fromisoformat(str(start or c.get("start") or "").replace("Z", "+00:00"))
                 - timedelta(hours=5)).strftime("%m")
    except ValueError:
        return False
    if c.get("market") == "ml":
        opp_dog = (c.get("odds") or 0) < 0
    else:
        try:
            opp_dog = float(c.get("line") or 0) < 0
        except (TypeError, ValueError):
            opp_dog = False
    return opp_dog and month in ("01", "02", "03")


def mark_ncaab_shooting(games, cands):
    """Shooting form from the team box (sports_ncaab_box.shooting): efg_gap / tp_gap / cold_shoot / hot_deep on every
    college hoops side (5+ box games), the opponent's under opp_*. The 11/4 EXPERT study found HOT shooting priced;
    the cold-shooting dog (Jan-Mar) and the 3P-hot road dog are tracker leads (sports_leads), the card gets the fact."""
    hoops = [c for c in cands if c.get("league") == "ncaab" and c.get("market") in ("ml", "spread")]
    if not hoops:
        return
    try:
        import sports_ncaab_box as nb
    except Exception:                                        # noqa: BLE001
        return
    seen = {}
    for c in hoops:
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        for side in ("home", "away"):
            key = (c.get("game_id"), side)
            if key not in seen:
                try:
                    seen[key] = nb.shooting(games, g.get(side), start) if g.get(side) else None
                except Exception:                            # noqa: BLE001
                    seen[key] = None
                try:                                         # 🏀 11/9 daily s2: the season three-point NET
                    seen[key + ("net",)] = nb.three_net(games, g.get(side), start) if g.get(side) else None
                except Exception:                            # noqa: BLE001
                    seen[key + ("net",)] = None
        net = seen.get((c.get("game_id"), c.get("side"), "net"))
        if net:
            c["tp_net"] = net["net"]
            c["tp_net_line"] = (net["own3"], net["opp3"])
        onet = seen.get((c.get("game_id"), "away" if c.get("side") == "home" else "home", "net"))
        if onet:
            c["opp_tp_net"] = onet["net"]            # 🏀 11/11 FABLE b5: the side ACROSS a lucky-from-three team
        me = seen.get((c.get("game_id"), c.get("side")))
        op = seen.get((c.get("game_id"), "away" if c.get("side") == "home" else "home"))
        if me:
            c["efg_gap"], c["tp_gap"] = me["efg_gap"], me["tp_gap"]
            c["cold_shoot"], c["hot_deep"] = me["cold"], me["hot_deep"]
            month = ""                                       # the gated names the dog read's NCAAB_DOG_FACTS table reads
            try:
                month = (datetime.fromisoformat(start.replace("Z", "+00:00")) - timedelta(hours=5)).strftime("%m")
            except ValueError:
                pass
            if me["cold"] and month in ("01", "02", "03"):
                c["cold_shoot_late"] = True
            if me["hot_deep"] and c.get("side") == "away" and str(g.get("neutral")) != "1":
                c["hot_deep_road"] = True
        if op:
            c["opp_efg_gap"], c["opp_cold_shoot"], c["opp_hot_deep"] = op["efg_gap"], op["cold"], op["hot_deep"]
            if op["cold"] and cold_reason_ok(c, start):
                c["reasons"] = c["reasons"] + [f"they're shooting {-op['efg_gap'] * 100:.0f} points under their season "
                                               f"clip over the last five ({op['efg5'] * 100:.0f}% effective) - a cold-"
                                               "shooting dog lost -15% in Jan-Mar"]


def mark_ncaab_upset_winner(games, cands, elo):
    """upset_winner: this side WON its last game as a +150 or longer dog over a team in the engine's top 25 (the games
    file's close + ncaab_ranked_set) - the 11/4 EXPERT study's one confidence spot, +26.7% on 117 as a +100..+200 dog
    again (3 of 5 train, 3 of 3 held, the open +22.1%; z 2.4): a tracker LEAD (sports_leads), never a weight."""
    hoops = [c for c in cands if c.get("league") == "ncaab" and c.get("market") == "ml"]
    if not hoops or elo is None:
        return
    import sports_early as se
    try:
        sched, _ = _sched(games)
    except (TypeError, ValueError, KeyError):
        return
    top = {}
    for c in hoops:
        g = (games or {}).get(c.get("game_id")) or {}
        start = str(g.get("start") or c.get("start") or "")
        side = c.get("side")
        if len(start) < 10 or side not in ("home", "away") or not g.get(side):
            continue
        prev = se._prev(sched, "ncaab", g[side], start)
        if not prev or prev.get("status") != "final":
            continue
        try:
            was_home = prev.get("home") == g[side]
            ml = float(prev["ml_home"] if was_home else prev["ml_away"])
            won = (float(prev["home_score"]) > float(prev["away_score"])) == was_home
        except (KeyError, TypeError, ValueError):
            continue
        if not won or ml < 150:
            continue
        day = start[:10]
        if day not in top:
            top[day] = ncaab_ranked_set(games, elo, start)
        opp_prev = prev.get("away") if was_home else prev.get("home")
        if opp_prev in top[day]:
            c["upset_winner"] = True
            c["upset_winner_over"] = prev.get("away_name" if was_home else "home_name")


NCAAB_GOOD_FACTS = ("vs_ranked_road", "glass", "def_first_vs_bad_offense", "opp_star_back", "opp_turmoil", "upset_winner")
NCAAB_BAD_FACTS = ("top_out", "long_out", "race_dog", "rubber_dog", "skid", "ranked_road", "star_back", "road_cold",
                   "early_road", "out_rebounded", "cold_shoot", "hot_deep_road", "new_coach_late", "transfer_heavy_late",
                   "to_matchup")


def ncaab_dog_good_bad(c):
    """The 11/3 KNOWLEDGE (A) dog view, kept on every college hoops moneyline DOG: {"good": [...], "bad": [...]} - the
    facts the studies found pay (good) or lose (bad) on a dog. A dog with 1+ good fact and no bad fact +14.5% on 337,
    2+ bad facts -16.0% on 1,801 - the facts ADD UP (that sum is what dog_spots carries inside STUDY_CAP); this is the
    bookkeeping for the card and the tracker (sports_leads), never a gate."""
    good, bad = [], []
    mo = c.get("dog_more") or {}
    if c.get("vs_ranked_road"):
        good.append("vs_ranked_road")
    if (c.get("reb_gap") or 0) >= NCAAB_REB_GAP_BIG:
        good.append("glass")
    if c.get("def_first") and c.get("opp_off_low"):
        good.append("def_first_vs_bad_offense")
    if c.get("opp_star_back"):
        good.append("opp_star_back")
    if (c.get("opp_turmoil") or 0) >= 2:
        good.append("opp_turmoil")
    if c.get("upset_winner"):
        good.append("upset_winner")
    if c.get("top_out"):
        bad.append("top_out")
    if c.get("long_out"):
        bad.append("long_out")
    if c.get("race_dog"):
        bad.append("race_dog")
    if c.get("rubber_dog"):
        bad.append("rubber_dog")
    if (c.get("ncaab_skid") or 0) >= NCAAB_SKID:
        bad.append("skid")
    if c.get("ranked_road"):
        bad.append("ranked_road")
    if c.get("star_back"):
        bad.append("star_back")
    if c.get("ncaab_road_cold"):
        bad.append("road_cold")
    if ncaab_early_road_fade(c):
        bad.append("early_road")
    if c.get("reb_gap") is not None and c["reb_gap"] <= -NCAAB_REB_GAP:
        bad.append("out_rebounded")
    month = ""
    try:
        month = (datetime.fromisoformat(str(c.get("start") or "").replace("Z", "+00:00")) - timedelta(hours=5)).strftime("%m")
    except ValueError:
        pass
    if c.get("cold_shoot") and month in ("01", "02", "03"):
        bad.append("cold_shoot")
    if c.get("hot_deep") and not c.get("home") and not c.get("neutral"):
        bad.append("hot_deep_road")
    if c.get("ncaab_new_coach") and month in NCAAB_NEW_COACH_MONTHS:
        bad.append("new_coach_late")
    if c.get("roster_tin") is not None and month in NCAAB_ROSTER_MONTHS and c["roster_tin"] >= (c.get("roster_cut") or (0.28, 0.26))[0]:
        bad.append("transfer_heavy_late")
    if ncaab_to_match_dog(c):
        bad.append("to_matchup")                             # 11/12 FABLE study 8: loses the turnover matchup by .05+
    return {"good": good, "bad": bad}


def mark_ncaab_facts(cands):
    """dog_good / dog_bad (the lists) on every college hoops moneyline dog, plus one card line when they add up."""
    for c in cands:
        if c.get("league") != "ncaab" or c.get("market") != "ml" or c.get("odds", 0) < 100:
            continue
        f = ncaab_dog_good_bad(c)
        c["dog_good"], c["dog_bad"] = f["good"], f["bad"]
        if f["good"] and not f["bad"]:
            c["reasons"] = c["reasons"] + [f"{len(f['good'])} thing{'s' if len(f['good']) > 1 else ''} the studies like on this dog "
                                           "and nothing against it - that kind of dog paid +14.5% on 337"]
        elif len(f["bad"]) >= 2:
            c["reasons"] = c["reasons"] + [f"{len(f['bad'])} things the studies hold against this dog - two or more lost "
                                           "-16% on 1,801 (the facts add up)"]


MLB_DROUGHT_W = 0.03     # a baseball favorite that hasn't scored in 12+ innings: +10.2% on 217 at -150..-101, 7 of 9
#                          seasons (sports_form) - the books overreact. Was a ranking nudge only; now it moves the read
#                          (the 10/1 wiring audit; the owner: "everything we studied has to be wired in")


def weigh_mlb_drought(cands):
    """The scoring-drought favorite's read moves up by MLB_DROUGHT_W (its win %, and its own read with it)."""
    for c in cands:
        if c.get("league") == "mlb" and c.get("market") == "ml" and -150 <= c.get("odds", 0) < 0 and overreact(c):
            c["p"] = min(0.95, c["p"] + MLB_DROUGHT_W)
            c["edge"] = c["p"] * c["dec"] - 1
            if c.get("edge_own") is not None:
                c["edge_own"] = min(0.95, (c["edge_own"] + 1) / c["dec"] + MLB_DROUGHT_W) * c["dec"] - 1
            c["reasons"] = c["reasons"] + ["hasn't scored in 12+ innings - the books overreact (+10.2%, 7 of 9 seasons)"]
            c["drought_w"] = True                            # (already in its read: rank_p never adds it twice)


NHL_SV_SLUMP_FAV = 0.015   # 10/1 study: a favorite whose goalie is slumping (last-10 save % bottom quarter) beat its
#                            price 5 of 5 seasons by ~8 pts - half of it on the favorite's weighed read (a lead)
OUTSHOT = {}               # {nhl team id: last game's start} - allowed 40+ shots in it (sports_form.outshot_states)
SV_SLUMP = set()           # {nhl team id} with a slumping goalie (sports_form.sv_slump, refreshed each run)
NHL_OUTSHOT_FAV = -0.01  # 10/8 study: a hockey favorite that allowed 40+ shots last game, playing within 2 days (with the
#                          dog's +1 for facing it, -1½ points on the favorite's weighed read in all)
NHL_3IN4_FAV = 0.015     # 10/1 study: a rested hockey favorite vs a team on its 3rd game in 4 nights (the favorite not on a
#                          back-to-back) beat its price 8 of 8 seasons (+5.2 pts vs the same price, 2023+ 3 of 3) - half of
#                          that as a weight on the favorite's read (a lead: it doesn't clear the multiple-testing bar)


def third_in_four(fav, dog):
    """The dog side is on its 3rd game in 4 nights and the favorite didn't play yesterday."""
    import sports_form
    st = fav.get("start")
    if not st:
        return False
    try:
        t0 = datetime.strptime(st[:10], "%Y-%m-%d")
    except ValueError:
        return False
    def n_recent(team):
        out = 0
        for s_ in LAST_STARTS.get(("nhl", team), []):
            try:
                d = (t0 - datetime.strptime(s_[:10], "%Y-%m-%d")).days
            except ValueError:
                continue
            out += 1 <= d <= 3
        return out
    tid_fav, tid_dog = fav.get("team_id"), dog.get("team_id")
    if tid_fav is None or tid_dog is None:
        return False
    return n_recent(tid_dog) >= 2 and not sports_form.played_yesterday(LAST_STARTS, "nhl", tid_fav, st)


NFL_WEST_FAV_W = 0.02   # 10/1 study: a West Coast NFL team FAVORED on the road in an Eastern-time city won 76%, +20.6% at
#                         the close (+12.8% at the early fair number), 7 of 8 seasons, 3 of 3 recent; the Eastern home
#                         dog in those games -23.5% - the market over-penalizes the traveler (same as the East->West dog).
#                         A lead (no 2026 games yet): +2 win-% points on the favorite's read, -2 on that home dog's score


def weigh_west_coast_road_fav(games, cands):
    """The West Coast road favorite in an Eastern city: its read moves up NFL_WEST_FAV_W; the home dog gets marked."""
    try:
        _, htz = _sched(games)
    except Exception:                                        # noqa: BLE001 - extra facts never block the board
        return
    for c in cands:
        if c.get("league") != "nfl" or c.get("market") != "ml" or c.get("home") or not -150 <= c.get("odds", 0) < 0:
            continue
        g = games.get(c["game_id"]) or {}
        import sports_early as se
        if str(g.get("neutral")) == "1" or not se.west_to_east(dict(g, league="nfl"), g.get("away"), htz):
            continue                                         # (🕐 11/19 daily S1: an EASTERN venue on standard time
            #                                                  from sports_early.EW_STD_FROM - never a Central one)
        c["p"] = min(0.95, c["p"] + NFL_WEST_FAV_W)
        c["edge"] = c["p"] * c["dec"] - 1
        if c.get("edge_own") is not None:
            c["edge_own"] = min(0.95, (c["edge_own"] + 1) / c["dec"] + NFL_WEST_FAV_W) * c["dec"] - 1
        c["reasons"] = c["reasons"] + ["a West Coast favorite in the East - the market over-penalizes the trip (7 of 8 seasons)"]
        for d in cands:
            if d["game_id"] == c["game_id"] and d is not c and d.get("market") == "ml":
                d["west_trip_dog"] = True


HOOPS_INSIDE_W = 0.01


def weigh_hoops_inside(games, cands, now):
    """🏀 A hoops favorite that wins inside: +1 win-% point on its read (sports_hoops_style - a lead)."""
    hoops = [c for c in cands if c.get("league") in ("nba", "ncaab") and c.get("market") == "ml" and -300 <= c.get("odds", 0) < 0]
    if not hoops:
        return
    try:
        import sports_hoops_style as hs
        sts = {lg: hs.states(lg, now.strftime("%Y-%m-%dT%H:%MZ")) for lg in {c["league"] for c in hoops}}
    except Exception as e:                                   # noqa: BLE001 - extra facts never block the board
        print(f"hoops style failed: {str(e)[:60]}")
        return
    for c in hoops:
        g = games.get(c["game_id"]) or {}
        other = "away" if c["side"] == "home" else "home"
        if hs.inside(sts[c["league"]], c["league"], g.get(c["side"]), g.get(other)):
            c["p"] = min(0.95, c["p"] + HOOPS_INSIDE_W)
            c["edge"] = c["p"] * c["dec"] - 1
            if c.get("edge_own") is not None:
                c["edge_own"] = min(0.95, (c["edge_own"] + 1) / c["dec"] + HOOPS_INSIDE_W) * c["dec"] - 1
            c["hoops_inside"] = True
            c["reasons"] = c["reasons"] + ["wins inside - the glass / few 3s (beat its price 3 of 3 seasons)"]


NBA_PAINT_FROM = "2026-11-23"   # 🏀 11/22 DAILY STUDIES S1 (results/studies/daily_1122/s_hoops.py -> s1b_nba_paint.py ->
NBA_PAINT_PTS = 1               # s1c_nba_paint_controls.py; ESPN's team box 2021-26, the close, train 2021-23 / held 2024-26):
#   THE NBA TEAM THAT SHUTS THE PAINT IS UNDERPRICED. The share of the points a team gives up that come in the paint
#   (season to date, 10+ box games), ranked among the league that night - the best fifth: as a DOG +100..+350 +8.5% on
#   707 against -5.3% for every dog (train +4.5%, 3 of 3 seasons up / held +16.7%: 2024 +20.5, 2025 +8.8; a random
#   same-size set of dogs as good 2 of 2,000 times; ESPN's open 2023-26 +7.3% on 385 vs -8.0%, the paid morning look
#   2021-22 +3.3% on 322 vs -7.9%) and the dog ACROSS one -15.5% on 747 (train -19.0%, 0 of 3 up / held -10.5%; as badly
#   by luck 20 of 2,000). It is not "a good defense" by another name (the dog in the best fifth of points allowed
#   -9.4% on 511; the paint dog whose team is NOT a best-fifth defense +7.9% on 593, placebo 12) and not three-point
#   luck (opponents coldest fifth from three: ATS -3.7%, the base). HONEST: 554 cells were read that day (the dog's
#   placebo of 2 in 2,000 is about one false alarm in two such days), its z against zero is 1.6, its home dogs carry
#   it (+20.3% on 259 at home, +1.7% on 448 on the road) and 2026 is 6 bets. So HALF the usual NBA dog weight (1, not
#   2 - like the halved Monday night dog) until the tracker has judged it, never a gate or a pick: +NBA_PAINT_PTS on the dog score's study points (dog_spots, inside STUDY_CAP) for
#   an NBA moneyline dog whose own team shuts the paint, -NBA_PAINT_PTS for one facing a team that does (and doesn't
#   itself), games on / after NBA_PAINT_FROM (the Pacific day; "9999" = off). No favorite read, spread or size moves.
#   Unknown (under 10 box games, under 20 teams read, no box file) = 0. Tracker tags "NBA dog that shuts the paint" /
#   "NBA dog vs a team that shuts the paint (fade)" are the judge - at 60 graded: the first under -5% or the second
#   over +5% = that half comes off; both holding (+5% or better / -5% or worse) = the full 2.


NHL_SLOPPY_FROM = "2026-11-24"   # 🏒 11/23 DAILY STUDIES S4 (results/studies/daily_1123/s_today.py -> s_follow.py ->
NHL_SLOPPY_PTS = 1                # s4c_board_replay.py; ESPN's NHL team box 2021-26, the close, train 2021-23 / held 2024-26):
#   THE HOCKEY DOG THAT GIVES THE PUCK AWAY ON THE ROAD. Takeaways minus giveaways a game in a team's ROAD games (no home
#   scorer's count), season to date (10+ box games, 4+ on the road), ranked among the league that night - the bottom
#   fifth (sports_puck.sloppy). That dog +100..+350: -18.5% on 884 (train -19.9%, 0 of 3 seasons up / held -17.2%:
#   2024 -21.8, 2025 -7.9, 2026 -46.2 on 28; a same-price random 884 as bad 1 of 2,000) against -6.7% for every dog;
#   ESPN's open -18.2% on 454 (placebo 10), the paid morning -16.2% on 112; with the built out-shot read OFF -16.0% on
#   656 (placebo 25), off no back-to-back -13.4% on 702; home -13.0% / road -21.2%; +100..+150 -16.7% / +151..+350
#   -22.0%; a step at the bottom fifth (league place 20-40 -4.0%); the favorite across +4.0% on 776 (both halves).
#   A WEIGHT, never a gate, a pick or a size - and HALF the usual hockey dog weight on purpose: the 11/17 replay board's
#   own posted hockey dogs that carried it went +9.0% on 64 against +10.8% on 320 without it (the dog score's other
#   weights had already left the bad ones off), about 400 cells were read that day. -NHL_SLOPPY_PTS on the dog score's
#   study points (dog_spots, inside STUDY_CAP) for a hockey moneyline dog on / after NHL_SLOPPY_FROM (the Pacific day;
#   "9999" = off). No favorite read moves. Tracker tag "NHL dog that gives the puck away on the road (fade)" is the
#   judge at 60 graded: -5% or worse = the full 2, over +5% = off. THE SHELLED DOG (40+ shots against last game,
#   playing again within 2 days: -23.6% on 426, both halves, same-price placebo 4 of 2,000) is a tracker LEAD only -
#   "NHL dog that gave up 40+ shots last game, within 2 days (fade)", judge at 40 - no weight.


NHL_SPECIAL_FROM = "2026-11-27"  # 🏒 11/26 DAILY STUDIES S5 (results/studies/daily_1126/s_today.py s5 -> s_follow.py s5; ESPN's NHL
#   team box 2021-26 - powerPlayGoals / powerPlayOpportunities, read for the first time): THE HOCKEY DOG WITH TOP-FIFTH
#   SPECIAL TEAMS (power-play rate + penalty-kill rate, season to date, 10+ box games, 20+ chances each way, ranked in
#   the league that night - sports_puck.special). That dog +100..+350: -13.7% on 687 against -7.0% for every dog (train
#   -16.2%, 0 of 3 up / held -11.6%: -18.1 / -9.5 / +0.1; same-price placebo 63 of 2,000) - but a step at the top fifth
#   only, half the gap at ESPN's open (-6.5% on 370 against -2.8%), the favorite across +1.9% on 974, 735 cells read
#   that day. A STAMP ONLY (special_top) from the games of this Pacific day ("9999" / None = off): NOTHING on the board
#   reads it - no dog score, read, gate or size. Tracker tag "NHL dog with top-fifth special teams (fade) (lead)",
#   judge at 60 graded: -5% or worse = bring a -1 on the hockey dog score to the daily review; over +5% = dead.


def mark_nhl_puck(games, cands, now):
    """🏒 11/23 daily S4 / S6: stamp every hockey moneyline side with puck_sloppy (its team is in the league's bottom
    fifth of takeaways minus giveaways on the road) and shelled (40+ shots against last game, within 2 days) -
    sports_puck.states. Unread = no stamp."""
    nhl = [c for c in cands if c.get("league") == "nhl" and c.get("market") == "ml"]
    if not nhl:
        return
    try:
        import sports_puck
        st = sports_puck.states(now.strftime("%Y-%m-%dT%H:%MZ"), games)
    except Exception as e:                                   # noqa: BLE001 - extra facts never block the board
        print(f"nhl puck read failed: {str(e)[:60]}")
        return
    for c in nhl:
        g = games.get(c["game_id"]) or {}
        me = sports_puck.sloppy(st, g.get(c["side"]))
        if me is not None:
            c["puck_sloppy"] = me
        sh = sports_puck.shelled(st, g.get(c["side"]), g.get("start") or c.get("start"))
        if sh is not None:
            c["shelled"] = sh
        if NHL_SPECIAL_FROM and pt_day(c) >= NHL_SPECIAL_FROM:
            sp_ = sports_puck.special(st, g.get(c["side"]))  # 🏒 11/26 daily S5: top-fifth special teams (a LEAD's stamp)
            if sp_ is not None:
                c["special_top"] = sp_


def nhl_sloppy_pts(c):
    """🏒 11/23 daily S4: -NHL_SLOPPY_PTS on a hockey moneyline DOG whose team gives the puck away on the road; 0 for a
    favorite, an unread team or a game before NHL_SLOPPY_FROM."""
    if c.get("league") != "nhl" or c.get("market", "ml") != "ml" or (c.get("odds") or 0) < 100:
        return 0
    if not NHL_SLOPPY_FROM or pt_day(c) < NHL_SLOPPY_FROM:
        return 0
    return -NHL_SLOPPY_PTS if c.get("puck_sloppy") is True else 0


def mark_nba_paint(games, cands, now):
    """🏀 11/22 daily S1: stamp every NBA moneyline side with paint_shut (its own team is in the league's best fifth at
    keeping points out of the paint) / vs_paint_shut (the other team is) - sports_hoops_style.paint_states."""
    nba = [c for c in cands if c.get("league") == "nba" and c.get("market") == "ml"]
    if not nba:
        return
    try:
        import sports_hoops_style as hs
        st = hs.paint_states(now.strftime("%Y-%m-%dT%H:%MZ"), games=games)
    except Exception as e:                                   # noqa: BLE001 - extra facts never block the board
        print(f"nba paint failed: {str(e)[:60]}")
        return
    for c in nba:
        g = games.get(c["game_id"]) or {}
        other = "away" if c["side"] == "home" else "home"
        me, th = hs.paint_shut(st, g.get(c["side"])), hs.paint_shut(st, g.get(other))
        if me is not None:
            c["paint_shut"] = me
        if th is not None:
            c["vs_paint_shut"] = th


def nba_paint_pts(c):
    """🏀 11/22 daily S1: the points the paint read puts on an NBA moneyline DOG's study score - +NBA_PAINT_PTS when its
    own team shuts the paint, -NBA_PAINT_PTS when only the other team does; 0 for a favorite, a spread, an unread team
    or a game before NBA_PAINT_FROM."""
    if c.get("league") != "nba" or c.get("market", "ml") != "ml" or (c.get("odds") or 0) < 100:
        return 0
    if not NBA_PAINT_FROM or pt_day(c) < NBA_PAINT_FROM:
        return 0
    if c.get("paint_shut") is True:
        return NBA_PAINT_PTS
    if c.get("vs_paint_shut") is True and c.get("paint_shut") is False:
        return -NBA_PAINT_PTS
    return 0


def mark_doubleheader_game2(games, cands):
    """⚾ The second game of a doubleheader (the same two teams already played / play earlier the same day)."""
    for c in cands:
        if c.get("league") != "mlb" or c.get("market") != "ml":
            continue
        g = games.get(c["game_id"]) or {}
        day = (g.get("start") or "")[:10]
        for x in games.values():
            if x is g or x.get("league") != "mlb" or (x.get("start") or "")[:10] != day:
                continue
            if {x.get("home"), x.get("away")} == {g.get("home"), g.get("away")} and x.get("start", "") < g.get("start", ""):
                c["dh_game2"] = True
                break


def hockey_fav_bad(c):
    """A hockey favorite whose WEIGHED read (w_p) doesn't beat its price - everything weighed says no."""
    return c.get("league") == "nhl" and c.get("w_p") is not None and c.get("odds", 0) < 0 and c["w_p"] * c["dec"] <= 1


def nhl_pricey(c):
    """A hockey moneyline favorite at -130..-150 the engine's own read doesn't beat by NHL_FAV_EDGE (the owner, 10/1:
    "the biggest hockey favorite close to -150 - they keep losing")."""
    if c.get("w_p") is not None:
        return False                                         # (the weighed read backs it - the dog across is a bad one)
    return (c.get("league") == "nhl" and c.get("market") == "ml" and NHL_FAV_BAND[0] <= c.get("odds", 0) <= NHL_FAV_BAND[1]
            and (c.get("edge_own") if c.get("edge_own") is not None else c.get("edge", -1)) < NHL_FAV_EDGE)


PLAY_MARKETS = ("ml",)           # the markets a VALUE PLAY (½u) can come from (the owner, 10/9: moneyline only). THE 10/9 VALUE-PLAY REPLAY (tools/
#                                  value_play_replay.py, 795 board days 2023-26, closing prices, blind params): spread value
#                                  plays lost in every season - 2023-24 -21.3% on 131, blind 2025-26 -15.1% on 9 (0 of 4
#                                  seasons up) - they carry no own read (strust = 0: the engine's margin model is worse
#                                  than the closing spread, the 10/3 sweep), so the units ride on a study shift alone.
#                                  Moneyline plays +2.7% / +3.1%. ("ml",) = spreads become leans only (no units) - the
#                                  OWNER's call - flipped 10/9 with his OK. Leans / the Lock are untouched.


def plays(cands, avoid):
    """💰 Every real UNIT play on the slate (the owner, 10/1: straight bets with units - the viewer builds his own
    parlay): real value (good()), a LOCK or VALUE grade (a strong lean carries no units - it's a lean), never past -150,
    never one the engine's own read is fighting, never a trap; one per game, never a game in `avoid`; surest first
    (the order the parlay legs used: win % with the proven nudges, then value). PLAY_MARKETS says which markets qualify."""
    pool = sorted((c for c in cands if c["market"] in PLAY_MARKETS and good(c) and c["odds"] >= MAX_FAV
                   and leg_tier(c) in ("lock", "value") and not fighting(c) and not c.get("trap") and real_value(c)
                   and (c["market"] != "ml" or own_beats(c))   # (10/18: a moneyline's own read over the price too)
                   and (c["market"] != "ml" or value_edge_ok(c))   # (11/11: ...by a real point, never by a hair)
                   and (not PLAYS_FAV_ONLY or c["odds"] < 100)),   # (10/23 plan: dog value plays lost -5% / -17.6%)
                  key=lambda c: (-rank_p(c), -c["edge"]))
    out, seen = [], set(avoid)
    for c in pool:
        if c["game_id"] not in seen:
            seen.add(c["game_id"])
            out.append(c)
    return out


DOG_PLAY_FROM = "2026-10-24"   # 🐶 the owner, 10/24 (Mississippi St +114 passed every Dog check, the Dog spot went to
#                                Illinois +310, and it sat off the board): "if it's the best dog, then it should at least be
#                                a value play." A dog that clears the FULL Dog of the Day check (the dog gate - its
#                                score and its own read over the price - real value, the money check, not a trap) but isn't
#                                the Dog goes up as a ½u value play (PLAY_UNITS), one per game. Tracked on its own tag.
DOG_PLAY_MAX = 1               # ...the ONE best runner-up a day (the 10/24 audit - the owner: "don't even ask me, just fix
#                                everything accordingly"): EVERY gated runner-up lost in the 2023-26 replay (69-118, -9.7%
#                                flat, 2 of 5 seasons up; +100..+150 -14.9% on 136) and went 0-2 live on 10/24. The one
#                                best runner-up a day by dog score ran flat (33-48, -1.6%) - and +20.6% on 43 (blind
#                                +30.2% on 28) without college hoops. "The best dog" is the one he asked for.
DOG_PLAY_LEAGUES = ("nfl", "ncaaf", "nhl", "nba")   # no college hoops dog_plays: 36-64, -20.6% on 100, 0 of 3 seasons up
#                                (their Dog of the Day runs -9.2% on 97 in the same replay - the owner's ½u lead, untouched)


DOG_PLAY_QUIT = (20, 0.35)     # 🐶 11/11 (the Fable book study, under the owner's 11/11 "wire anything you and Fable
#                                recommend"): the runner-up dog play was 0-6 live where its replay expects ~3 (z -2.5) -
#                                judged at 20 graded: under 35% won = no more posts (the owner can turn it back on).


def dog_play_record(picks, leagues=None):
    """🐶 the runner-up dog play's own record (picks tagged dog_play) -> (won, lost); `leagues`: only those sports."""
    w = l_ = 0
    for p in picks or []:
        if leagues is not None and ((p.get("legs") or [{}])[0].get("league") not in leagues):
            continue
        if p.get("dog_play") and p.get("status") in ("won", "lost"):
            w, l_ = (w + 1, l_) if p["status"] == "won" else (w, l_ + 1)
    return w, l_


def dog_play_quit(picks):
    """The runner-up dog play's judge: DOG_PLAY_QUIT[0]+ graded and under DOG_PLAY_QUIT[1] won = no more posts."""
    w, l_ = dog_play_record(picks, DOG_PLAY_LEAGUES_1113)    # (11/17: judged on the sports it still posts in - the 1-7
    return w + l_ >= DOG_PLAY_QUIT[0] and w / (w + l_) < DOG_PLAY_QUIT[1]   #  it started at was NBA / college runner-ups cut 11/13)


def posted_kind(p):
    """The rule a posted pick came from, for the per-day caps: a 🔍 gap play and a dog_play are saved as kind "play" with
    their tag (the record reads them as value plays), so the cap counts them by the tag."""
    if p.get("kind") == "play" and p.get("gap") is not None:
        return "gap"
    if p.get("kind") == "play" and p.get("ncaab_play"):
        return "ncaabplay"                                     # 🏀 11/3: the college hoops slot plays - their own cap a day
    if p.get("kind") == "play" and p.get("stack_play"):
        return "stackplay"                                     # 🏀 11/11: the ½u college hoops spread play - 2 a night
    if p.get("kind") == "play" and p.get("ncaab_max"):
        return "ncaabmax"                                       # 💎 11/16: the college hoops max play - one a night
    if p.get("kind") == "play" and p.get("dog_play"):
        return "dogplay"
    if p.get("kind") == "play" and p.get("nba_fav"):
        return "nbafav"
    if p.get("kind") == "play" and p.get("floor"):
        return "nbafloor" if isinstance(p["floor"], dict) and p["floor"].get("nba") else "floor"
    return p.get("kind")


def dog_play_leagues(c):
    """The leagues the runner-up dog play posts in for this side's Pacific game day: DOG_PLAY_LEAGUES, and from
    SWEEP_1112_FROM hockey / the NFL only (DOG_PLAY_LEAGUES_1113 - the 11/12 sweep)."""
    return DOG_PLAY_LEAGUES_1113 if pt_day(c) >= SWEEP_1112_FROM else DOG_PLAY_LEAGUES


def nba_floor_record(picks):
    """🏀 the NBA floor's own record (picks tagged floor with nba) -> (won, lost)."""
    w = l_ = 0
    for p in picks or []:
        if isinstance(p.get("floor"), dict) and p["floor"].get("nba") and p.get("status") in ("won", "lost"):
            w, l_ = (w + 1, l_) if p["status"] == "won" else (w, l_ + 1)
    return w, l_


def nba_floor_quit(picks):
    """The NBA floor's judge: NBA_FLOOR_QUIT[0]+ graded and under NBA_FLOOR_QUIT[1] won = no more posts."""
    w, l_ = nba_floor_record(picks)
    return w + l_ >= NBA_FLOOR_QUIT[0] and w / (w + l_) < NBA_FLOOR_QUIT[1]


def dog_plays(cands, avoid):
    """The best dog that would qualify as the Dog of the Day (make_board's own Dog pool + the dog gate) but isn't it -
    at most DOG_PLAY_MAX a day (post_board counts the day's), DOG_PLAY_LEAGUES only (dog_play_leagues: hockey / the NFL
    from the 11/13 games), best dog score first, one per game, never a game in `avoid`."""
    pool = [c for c in cands if c.get("market") == "ml" and DOG_MIN <= c.get("odds", 0) <= DAILY_DOG_MAX
            and c.get("league") in dog_play_leagues(c) and not nba_half_dog_capped(c)   # (11/11: NBA ½u dogs to +199)
            and not c.get("trap") and good(c) and beats_price(c) and dog_score(c) > 0 and dog_gate(dict(c))]
    out, seen = [], set(avoid)
    for c in sorted(pool, key=lambda c: (-dog_score(c), -c["edge"])):
        if c["game_id"] not in seen:
            seen.add(c["game_id"])
            out.append(c)
    return out[:DOG_PLAY_MAX]


def nba_fav_plays(cands, avoid):
    """🏀 The NBA favorite play (10/27): an NBA moneyline favorite -150..-101 whose 10/22 study weights net POSITIVE
    (nba_fav_w: off a 20+ win / at a home dog in its games 31-60), a real play (good), never a team's games 1-5, never a
    trap, never one the own read fights; the likeliest first, one per game, never a game in `avoid`."""
    pool = [c for c in cands if c.get("league") == "nba" and c.get("market") == "ml" and MAX_FAV <= c.get("odds", 0) < 100
            and c.get("nba_fav_w") and sum(c["nba_fav_w"].values()) > 0 and not nba_week_one(c)
            and not c.get("trap") and not fighting(c) and good(c)]
    out, seen = [], set(avoid)
    for c in sorted(pool, key=lambda c: (-rank_p(c), -sum(c["nba_fav_w"].values()))):
        if c["game_id"] not in seen:
            seen.add(c["game_id"])
            out.append(c)
    return out


def floor_skip(c):
    """💰 10/29 (night) THIN EDGES: why a dog sits out the daily floor (None = a floor dog). The general floor takes no NBA
    dog (the 🏀 NBA floor is the NBA's one a day - a SECOND NBA dog a night 12-29 / 4-15 in the replay, the "#2 side a
    night" that loses everywhere) and no college football dog (7-12 / 6-11 - the college dog the full read doesn't gate
    is the 10/23 / 10/28 loser), and never a dog whose raw own read beats the price by THIN_EDGE+ while the full weighed
    read failed the Dog gate (70-99 -4.6% / 10-20 -12.9%): the raw read is the thing that's wrong there."""
    if c.get("league") in FLOOR_LEAGUES_OFF:
        return ("the NBA has its own floor" if c.get("league") == "nba"
                else "college hoops sits out the floor (its dogs run the dog slot)" if c.get("league") == "ncaab"
                else "college football sits out the floor")
    if nfl_home_floor_off(c):                                # (🏈 11/14 football studies R6: the NFL HOME dog)
        return "an NFL home dog sits out the floor (the books' home dogs lose to their price)"
    if FLOOR_THIN_ONLY and not thin_edge(c):
        return "our raw read likes it more than the full read does"
    return None


def floor_plays(cands, avoid, filtered=True):
    """💰 The daily floor's candidates (10/27): the dogs +100..+350 the dog score likes best - never a trap, a named reason,
    never one the own read is fighting, moneyline only (no puck / run lines), one per game, never a game in `avoid`.
    post_board posts as many as the board is short of FLOOR_MIN unit plays, ½u each, tagged floor. 10/29 (night): the
    dogs floor_skip names come LAST, flagged floor_fallback - post_board takes one of those only when the board would
    otherwise carry no unit play at all (FLOOR_FALLBACK_MIN - the owner's "at least ONE unit play per day")."""
    pool = []
    for c in cands:
        score_reason(c)                                      # (🏀 10/28: the NBA dog score names itself)
        if c.get("market") != "ml" or not DOG_MIN <= c.get("odds", 0) <= DAILY_DOG_MAX or c.get("trap") \
                or not c.get("reasons") or fighting(c) or c.get("waiting"):
            continue
        if nba_half_dog_capped(c):                           # (11/11: an NBA ½u dog only at +100..+199)
            continue
        try:
            sc = round(dog_score(c), 2)
        except Exception:                                    # noqa: BLE001 - no score = not a floor play
            continue
        pool.append((sc, c))
    out, seen = [], set(avoid)
    for sc, c in sorted(pool, key=lambda x: (-x[0], -x[1]["edge"])):
        if c["game_id"] not in seen:
            seen.add(c["game_id"])
            c["floor_score"] = sc
            c.pop("floor_fallback", None)
            out.append(c)
    if not filtered:
        return out
    kept, back = [], []
    for c in out:
        why = floor_skip(c)
        if why:
            c["floor_fallback"] = why
            back.append(c)
        else:
            kept.append(c)
    return kept + back


def nba_floor_plays(cands, avoid):
    """🏀 The NBA floor (10/27, the owner: "especially with NBA, we need to start doing NBA plays and put units on them"):
    the best NBA dog by dog score on the slate, score 0 or better (floor_plays' rules: never a trap, a named reason, never
    fighting the own read, +100..+350) - one a day, posted when the board has no NBA unit play. The 10/27 funnel: the best
    clean NBA dog by score each NBA day at score 0+ went 84-110, +16.5% flat on 194 (3 of 3 seasons up: +13.5 / +5.4 /
    +13.1u), at score 2+ alone flat (+0.4% on 101), every NBA dog by score -10.6%. ½u, tagged floor (nba), judge at 50."""
    return [c for c in floor_plays(cands, avoid, filtered=False)   # (10/29 night: the general floor skips the NBA - not this one)
            if c.get("league") == "nba" and (c.get("floor_score") or -99) >= NBA_FLOOR_SCORE][:1]


NBA_FLOOR_SAYS = True          # 🏀 12/10 daily studies (the board check - a 13-game NBA night with five dogs inside the
#   floor's +100..+199 band and no NBA play; the run log said nothing about any of them, and the board cannot be built
#   again after the fact because the morning's injury report is not kept): when the NBA floor has room and posts
#   nothing, the run log names every NBA dog on the slate and the FIRST rule that kept it off. A log line only - no
#   pick, price, size or rule moves. False = quiet, as before.


def nba_floor_why(cands, avoid=()):
    """🏀 Why the NBA floor took none of tonight's NBA dogs: [(team, odds, why)] for every NBA moneyline dog among the
    candidates, in nba_floor_plays' own checks (floor_plays' rules, then the score of 0+). A dog the floor WOULD take
    reads "clears the floor". Reads only - copies of the rows, nothing stamped."""
    out, avoid = [], set(avoid or ())
    for c0 in cands or []:
        if c0.get("league") != "nba" or c0.get("market") != "ml" or (c0.get("odds") or 0) < DOG_MIN:
            continue
        c = dict(c0)
        c["reasons"] = list(c0.get("reasons") or [])
        score_reason(c)
        if c.get("odds", 0) > DAILY_DOG_MAX:
            why = f"past +{DAILY_DOG_MAX}"
        elif c.get("game_id") in avoid:
            why = "a game we already have a play on"
        elif c.get("trap"):
            why = "a trap price"
        elif c.get("waiting"):
            why = "waiting on " + ", ".join(str(x) for x in list(c.get("waiting") or [])[:3])
        elif nba_half_dog_capped(c):
            why = f"past +{NBA_HALF_DOG_MAX} (a ½u NBA dog stops there)"
        else:
            try:
                sc = round(dog_score(c), 2)
            except Exception:                                # noqa: BLE001 - no score = not a floor play
                sc = None
            if sc is None:
                why = "no dog score"
            elif sc < NBA_FLOOR_SCORE:
                why = f"dog score {sc:+g} (the floor needs {NBA_FLOOR_SCORE:g} or better)"
            elif not c.get("reasons"):
                why = f"dog score {sc:+g} but no named reason"
            elif fighting(c):
                why = f"dog score {sc:+g} but the own read is fighting it or the money is running away"
            else:
                why = f"clears the floor (dog score {sc:+g})"
        out.append((c.get("team"), c.get("odds"), why))
    return out


def unit_plays_today(picks, iso, league=None):
    """How many straight UNIT plays (not leans) the board carries today - what the daily floor counts (one sport's with
    `league`)."""
    return sum(1 for p in picks if p["date"] == iso and p["status"] != "waiting" and not p.get("lean")
               and p.get("kind") in ("lock", "dog", "solo", "night", "play") and (units_for(p) or 0) > 0
               and (league is None or any(l.get("league") == league for l in p.get("legs") or [])))


FLOOR_OFF_FROM = None          # 💰 THE DAILY FLOOR IS ON (11/4 FABLE - PLAYS EVERY DAY). The owner first said, after the
#                                 South Dakota +124 floor play (a bug-driven pick, fixed), "We don't need a daily minimum on
#                                 any sport" (the floor was set to stop from 11/5), then cleared it up the same day: "We need
#                                 plays every day. We need unit plays, like how we have everything sized to be profitable. We
#                                 don't want days with big college basketball slates, big NBA slates, a lot of hockey going on,
#                                 and we have no plays ... remember, we did a study with Fable to figure out the sizing, how
#                                 we could be profitable having plays every day." The 10/30 funnel rows re-run under today's
#                                 sizing (results/studies/plays_every_day_1104/sim_volume.py): the floor OFF = 1.05 plays a
#                                 day, a unit play on 46% of days, +115u on 1,007u (+11.4%); the floor ON (this v2 + the NBA
#                                 floor) = 2.23 a day, 98% of days, +179u on 1,657u (+10.8%), train +9.5% / held out +12.6%,
#                                 4 of 4 seasons - +64u more at the same ROI. With the hockey named-reason fix (score_reason)
#                                 and college hoops out of the general floor: 2.22 a day, 96% of days, +190u on 1,720u
#                                 (+11.0%), worst stretch -16.0u (was -23.4u). A date here turns the floor off from that board.
FLOOR_FROM = "2026-10-27"      # 💰 THE DAILY FLOOR (the owner, 10/27, after two all-lean boards: "I don't care why the boards are
FLOOR_MIN = 2                  # leans. We need to fix this ... at least ONE unit play per day. Preferably more units"): a board
FLOOR_UNITS = PLAY_UNITS       # day short of FLOOR_MIN unit plays fills up to it with ½u FLOOR PLAYS - the dogs the dog score
#                                likes best (floor_plays). The 10/27 funnel replay (1,097 board days 2023-26, 634 with no unit
#                                play) tried 12 ways to fill the empty days: every ranking by the own read, the weighed read,
#                                the win %, or the lean the board posted LOST (-1% to -7%); the dog score alone made money -
#                                fill to 1: 276-337 +3.8% flat, 3 of 4 seasons; fill to 2: 635-757 +6.4% (+44.6u at ½u, worst
#                                stretch -18.7u, 3 of 4, every sport flat or up - NHL +30u, MLB +40u, NBA +5u, NFL +5u); fill to
#                                3: +4.8% with a -34.6u stretch. The floor play is a thin edge and says so (½u - the owner:
#                                "if it says a half unit, obviously it's a thin edge and I'll tread lightly").
NBA_FAV_UNITS = 1.0            # 🏀 THE NBA FAVORITE PLAY (the owner, 10/27: "especially with NBA, we need to start doing NBA plays
NBA_FAV_FROM = FLOOR_FROM      # and put units on them"): an NBA moneyline favorite -150..-101 that one of the 10/22 favorite
#                                study's VALUE weights backs (nba_fav_w net positive: off a 20+ win, or at a home dog in its
#                                games 31-60), a real play (good: 53%+, named reason, not fighting), never in a team's games
#                                1-5. The weights were wired 10/22 "as weights" on a read that starts AT the books' price, so a
#                                +2-point weight could never clear the vig and the owner's wired value never produced a pick
#                                (the funnel: NBA favorites passed the price test 6 times in 1,027). The cell: 62-25, +23.1%
#                                on 87 (3 of 3 seasons: +5.3 / +2.5 / +12.4u flat), 80 of them new to the board (56-24, +20.9%);
#                                NBA favorites with NO weight -7.2% on 426, with a net negative weight -14.4% on 41. 1u (the
#                                owner, 10/27: "more units where the replay holds up"). Own tag (nba_fav), judge at 50 live.
NBA_DOG_OWN_UNITS = 1.0        # the NBA Dog with its own read over the price (10/27; ½u otherwise - the thin edge)
NBA_FLOOR_SCORE = 0.0          # 🏀 the NBA floor (nba_floor_plays): the best NBA dog by score, score 0+, one a day, ½u
FLOOR_V2_FROM = "2026-10-30"   # 💰 10/29 (night) THIN EDGES (the owner, after 10/29's two ½u thin losers: "Run Fable and fix the
FLOOR_LEAGUES_OFF = ("nba", "ncaaf", "ncaab")   # thin edge plays"): the 10/30 funnel re-run (1,097 board days 2023-26 on TODAY's code -
#   ("ncaab" from 11/4 - PLAYS EVERY DAY: the floor's college hoops dogs ran 26-31, +0.0u on 28u in the same replay, -1.1u
#    train / +1.1u held - the vig, and the South Dakota +124 of 11/4 was one; the college hoops dog slot (NCAAB_PLAY_*) is
#    that sport's dog path now. Without them the floor's cells are the ones up in BOTH halves: MLB +13.7u / +13.4u,
#    NFL +2.1u / +4.9u, NHL +3.4u / +5.3u.)
NFL_VS_BYE_FROM = "2026-11-16"   # 🏈 11/15 FABLE: 10 STUDIES, S1 (results/studies/ten_1115/s1_s2_nfl.py / s1b_vs_bye.py /
NFL_VS_BYE_PTS = 3               # s1c_vs_bye_espn.py - nflverse's closing moneylines 2006-26, 21 seasons): THE NFL DOG ON A
NFL_BYE_DOG_PTS = 3              # NORMAL WEEK FACING A TEAM OFF ITS BYE (the favorite 13+ days since its last game, the dog 8
NFL_BYE_DOG_OFF_FROM = "2026-11-16"   # or fewer) -18.8% on 234 in +100..+350 (z -2.2; train 2006-16 -15.1%, 4 of 11 seasons
#   up / held out 2017-26 -23.5%, 2 of 10 up), any plus price -26.0% on 283 (z -3.2; -25.7% / -26.3%, 3 of 21 seasons up);
#   it won 29.9% against a no-vig close of 35.6% (31.3 vs 36.4 / 28.2 vs 34.6 - the same 5-6 points in both halves); a
#   random 234 dogs did as badly 41 of 2,000 times; the step is the bye itself (facing a team on 9-12 days -2.2%); on our
#   own files (ESPN's close 2018-26) -24.4% on 94; 2026 0-11. The other side of it: the bye team as a FAVORITE +5.6% on
#   301 (both halves up). A WEIGHT, never a gate: -NFL_VS_BYE_PTS on that dog's study points (dog_spots, inside
#   STUDY_CAP) for a game on / after NFL_VS_BYE_FROM (its Pacific day); "9999" = off. Tracker tag "NFL dog vs a team off
#   its bye (fade)". AND THE NFL BYE DOG'S OWN +3 COMES OFF THE BOARD'S DOG SCORE (NFL_BYE_DOG_OFF_FROM; "9999" = +3
#   again): the dog OFF its bye at the close -7.7% on 184 over the same 21 seasons (train -3.4% / held -12.9%, 10 of 21
#   seasons up; a random 184 dogs did as well 1,452 of 2,000 times) - an ordinary dog; the +26.7% on 49 it was built on
#   was 2020-26, whose closes went 20-29 +12% (2023's 7-4 carries it) while 2006-19 went -20u on 135. College keeps its
#   +2 (not re-read here); the ⏰ early bye spot (its price is the first fair number, its own record, 1u) is NOT touched
#   - its size is the owner's call (SPORTS_FINDINGS 11/15).


def nfl_vs_bye(c):
    """🏈 11/15 S1: an NFL moneyline dog on a normal week facing a team off its bye (dog_more 'vs_bye', set by
    _dog_more from the schedule), in a game on / after NFL_VS_BYE_FROM - the -NFL_VS_BYE_PTS weight's flag."""
    return (c.get("league") == "nfl" and (c.get("odds") or 0) >= 100 and bool((c.get("dog_more") or {}).get("vs_bye"))
            and pt_day(c) >= NFL_VS_BYE_FROM)


def nfl_bye_dog_pts(c):
    """The board's points for an NFL dog off its bye: NFL_BYE_DOG_PTS before NFL_BYE_DOG_OFF_FROM (and for a side with no
    start - the old rule holds), 0 from it (11/15 S1: 21 seasons of closes say it is an ordinary dog)."""
    return 0 if pt_day(c) >= NFL_BYE_DOG_OFF_FROM else NFL_BYE_DOG_PTS


NFL_HOME_FLOOR_OFF_FROM = "2026-11-15"   # 🏈 11/14 FOOTBALL PROFIT STUDIES R6 (results/studies/football_1114/r6_nfl_home_dog.py,
#   the football replay board on today's code, every football day 2018-26): THE GENERAL FLOOR TAKES NO NFL HOME DOG from
#   the 11/15 games (it goes to the floor's fallback list - up only when the board would carry no unit play at all, like
#   the college football dog). The board's NFL HOME floor dogs went 6-20, -46.2% flat, -6.0u on 13u (train 2018-22 1-11,
#   held 2023-26 5-9 -16.6%; 2 of 7 seasons up; z -2.3) while its NFL ROAD floor dogs went 51-54 +26.5% (8 of 9 seasons up).
#   The market says why: every NFL home dog +100..+350 at the close 2018-26 -10.3% on 726 (every held season down), the
#   road dog -1.0%; the old-fit raw read sits 4.6 points over the close on a home dog (2.7 on a road dog), and the floor
#   reads that pool with no Dog gate - the floor-shaped home dogs (a named reason, not fighting, a thin own edge) -14.0% on
#   221 (held -24.1%), the road ones +3.1%. Without the home floor dog the board's NFL dog unit plays run +21.1% vs +10.9%
#   (+6.0u over nine seasons), 7 of 9 seasons up. "9999" = the old floor. The road NFL floor dog, the NFL Dog of the Day
#   (home or road - 5-10 at home, +0.0u at its sizes, not cut) and every other path are untouched; live has posted no
#   NFL home floor dog yet (the two live NFL floor dogs were road teams).


def nfl_home_floor_off(c):
    """🏈 11/14 R6: an NFL HOME (not neutral-site) moneyline dog, on / after NFL_HOME_FLOOR_OFF_FROM (its Pacific day) -
    the daily floor skips it (floor_skip)."""
    return (c.get("league") == "nfl" and c.get("market", "ml") == "ml" and bool(c.get("home")) and not c.get("neutral")
            and (c.get("odds") or 0) >= 100 and pt_day(c) >= NFL_HOME_FLOOR_OFF_FROM)


FLOOR_THIN_ONLY = True         # the hot hockey dog weight, the 2-point fallback hockey Dog, the no-thin-Lock rule; train 2023-25,
FLOOR_FALLBACK_MIN = 1         # held out 2025-27; ~45 versions tried) says the floor's losers are (1) a SECOND NBA dog a night
#                                (the 🏀 NBA floor already takes the best one: 12-29 train / 4-15 held, -5% / -41%), (2) the college
#                                football dog (7-12 / 6-11, -15% both halves - the college dog the full read doesn't gate, the 10/23
#                                and 10/28 loser), (3) a dog whose RAW own read beats the price by 3c+ while the weighed read failed
#                                the Dog gate (70-99 -4.6% / 10-20 -12.9%) - the thin floor dogs are the ones that pay (198-244
#                                +6.0% / 236-267 +6.8%). Without those three the floor runs 257-292 +7.6% train / 247-259 +10.6%
#                                held (today's 268-343 +3.1% / 246-287 +5.7%); the whole board +6.5% / +9.3% vs +4.7% / +7.7%,
#                                4 of 4 seasons up, +126u vs +100u on 1,650u, worst stretch -23.2u vs -19.4u. The owner's floor
#                                holds: when the kept pool is empty the best skipped dog by score still goes up so the day has ONE
#                                unit play (FLOOR_FALLBACK_MIN; 10-10 +29.6% on 20 in the replay) - ≥1 unit play on 98.2% of days,
#                                the same as before. Every piece is a thin cut on a few hundred plays; judged live at 50 floor
#                                plays like every tag. Posted picks keep their units.
GAP_FROM = "2026-10-17"   # 🔍 THE ENGINE SEES SOMETHING (the owner, 10/16 - Tulane +215, the engine's read 49% vs the books
GAP_MIN = 0.15            # 30%, won 31-17 after we pulled it): a college dog +100..+350 whose OWN read is 15+ points over
GAP_UNITS = 1.0           # the books goes on the board as a unit play, 1u to start, with its own record - never pulled.
GAP_LEAGUES = ("ncaaf", "ncaab")   # (History says these lose - 1-6 live through 10/16 - the owner's call, 10/17.)
#                           🏀 college hoops from 11/4 (the DOG EXPERT study below) - the same play on the efficiency read.
#   GAP_MIN was 0.10 from 10/17; 0.15 from the 10/24 audit (the owner: "don't even ask me, just fix everything
#   accordingly"): the 10/17 college gap study (walk-forward 2018-26, 2,944 college dogs +100..+300) has the 10-15 point
#   gap LOSING everywhere - train -8.8% (169), blind -13.0% (132), 2026 -16.8% (30) at the close; -11.7 / -17.4 / -23.1% at
#   the first fair price - while 15+ runs +7.0% train (377) / -0.5% blind (280) / +7.2% 2026 (53), and every robust cell
#   that passed (fav not hot, dog not cold, rating-backed) sat on the 15+ band. Live through 10/24: 3-6, -0.8u (the 10-15
#   plays 1-1). Judge at 50 plays, cut under -5% (the owner's 10/17 bar).
GAP_FBS_ONLY = True       # 🔍 10/31 college sweep: both teams FBS (sports_players.fbs_set, walk-forward). Every proof the gap
#                           play stands on - the 10/17 study, the 10/24 audit's 15+ band, the 10/30 unit-play study - is
#                           the paid odds history = FBS games; our feed only started pricing FCS-vs-FCS games in 2026, and
#                           there the rule ran 10-19 -4.9% (2026) on ratings built from thin FCS schedules. Every live 🔍
#                           play so far was FBS v FBS. An FCS game never carries a 🔍 unit play; its dogs still get read.


# ── 11/11 WIRED (the owner, 11/11: "I want you to wire anything into the engine that you recommend and Fable recommends
# to be profitable and have good picks and a good engine") - the seven open decisions of 11/6 / 11/7 / 11/11, each from
# the 11/12 board on (a pick's Pacific game day - pt_day; posted picks and history are never re-sized or re-graded).
WIRE_1111_FROM = "2026-11-12"
NO_FORCED_BEST_FROM = WIRE_1111_FROM   # 1. ⭐ NO FORCED ⭐: the star goes only on one of the day's unit plays whose read
#                           beats its price (mark_best / best_pool, 11/5); a day with none = no ⭐, never an extra forced
#                           side. The 11/6 study: the forced ⭐ under the 11/5 rule 10-13 +2.3% (train 8-6 / held 2-7
#                           -39.1%, 1 of 4 seasons up; forced favorites 5-7 -21.5%; live 0-2) vs the ⭐ on a play whose
#                           read beats its price 377-314 +13.3% (4 of 4 seasons).
NBA_HALF_DOG_CAP_FROM = WIRE_1111_FROM   # 2. 🏀 NBA ½u DOGS ONLY AT +100..+NBA_HALF_DOG_MAX: the NBA floor, the runner-up
NBA_HALF_DOG_MAX = 199    # dog play, the floor's fallback and a ½u NBA Dog of the Day. The 11/6 study (the replay's NBA
#                           ½u dogs 113-154 +15.9%): +100..+129 +24.9%, +130..+159 +18.3%, +160..+199 +44.5%, +200..+350
#                           -3.3% on 107 (0 of 3 seasons up) - the one losing band (live: the Bucks +270, Clippers +215).
GAP_1111_FROM = WIRE_1111_FROM   # 3. 🔍 THE COLLEGE FOOTBALL GAP PLAY, three more bars (1u and its judge-at-50 unchanged):
GAP_ROAD_ONLY = True      # (a) ROAD dogs only - the raw read gives two equal teams 63.9% at home where FBS v FBS teams
#                           rated within 30 really win 58.5%: the 15+ gap HOME dog read 60.1%, priced 35.1%, won 33.6% on
#                           217 (under its price); the ROAD dog read 56.2%, priced 33.9%, won 44.3% on 61 (2023-26; live
#                           home 3-9, road 1-4). A neutral site is not a road game.
GAP_MAX = 0.35            # (b) never a raw gap of 35+ points: 35+ -35.7% on 33 held out, 2023 / 2024 / 2025 / 2026 all
#                           down (read 73.9%, won 35.1% vs 32.6% priced) - a huge gap is the ratings missing something.
GAP_QB_CHANGE_GAMES = 2   # (c) never a dog whose quarterback changed in its last 2 games (sports_absences.qb_changed -
#                           the top passer of the box scores): inside the 🔍 rule 35.6% won vs 37.6% priced, -12.0% on
#                           73 (the first fair number -27.6% on 54) vs +9.2% on 202 without a change. Unknown (under 3
#                           box games) = no skip. College hoops' 🔍 twin (the efficiency read) is untouched.
NCAAB_STACK_PLAY_FROM = WIRE_1111_FROM   # 4. 🏀 THE ½u COLLEGE HOOPS SPREAD PLAY ("🏀 college hoops spread stack"): a
NCAAB_STACK_PLAY_ON = True               # college hoops SPREAD side whose study stack (ncaab_spread_stack) is
NCAAB_STACK_PLAY_MIN = 0.05              # +0.05 or more - ATS +7.3% on 1,282, covered 56% (held out 2023-25 +11.0% on
NCAAB_STACK_PLAY_UNITS = 0.5             # 798, 3 of 3 seasons up; 11/11 FABLE b5) - ½u, at most 2 a night, the biggest
NCAAB_STACK_PLAY_MAX_DAY = 2             # stack first, its own record. The ONE spread unit play: PLAY_MARKETS stays
NCAAB_STACK_PLAY_COVER = 0.56            # ("ml",) for every other path. A spread carries no own read (strust = 0), so
NCAAB_STACK_PLAY_QUIT = (100, 0.524)     # its money check is the stack's cover rate against the juice (56% x the
#                           price > 1 = never worse than about -127). THE QUIT RULE: judged at 100 graded plays - under
#                           52.4% covered (the -110 break-even) = it's off (ncaab_stack_play_quit).
VALUE_EDGE_FROM = WIRE_1111_FROM   # 5. A VALUE PLAY NEEDS A REAL EDGE: the read own_beats() checks has to sit
VALUE_EDGE_MIN = 0.01     # VALUE_EDGE_MIN (1 point of win chance) or more over what the price needs (own_margin) - the
#                           Bruins -142 of 11/8 went up ½u at 58.75% vs 58.68% needed, a play on nothing.
KEEP_UNITS_FROM = WIRE_1111_FROM   # 6. upgrade_dog KEEPS POSTED UNITS: the old Dog and the new Dog keep the units they
#                           were posted at (pk["units_posted"]) - under the 10/30 price sizing a posted ½u +120 play
#                           became a 2u Dog and a posted 2u Dog fell to ½u, hours after people bet them.
FLOOR_SCORE_FROM = WIRE_1111_FROM   # 7. THE FLOOR'S SECOND PLAY needs a dog score of FLOOR_SECOND_SCORE or more (the NBA
FLOOR_SECOND_SCORE = 0.0  # floor already does): a floor play goes up under it only when the board has no unit play at
#                           all (the owner's "at least ONE unit play per day"). The 11/10 Predators +114 were the day's
#                           second floor play at a dog score of -3.57 - the angles AGAINST it.

# 🧹 11/12 FABLE FULL SWEEP: STOP THE BLEEDING (the owner, 11/12: "We've been bleeding units this past week. We really
# need to tighten up ... by any means necessary ... run a full sweep" + "we definitely don't want another big losing
# Saturday"; SPORTS_FINDINGS "11/12 - FABLE FULL SWEEP: STOP THE BLEEDING"; results/studies/sweep_1112/). The two weeks
# 10/29-11/10: 24-36, -5.0u on 45u - college football dogs 3-17 -8.5u (the 🔍 play 1-7 -5.1u), NBA dogs 2-9 -4.0u,
# everything else 19-10 +7.5u. Each rule below starts with the 11/13 games (a game's Pacific day - pt_day): no posted
# pick, size or graded record changes; nothing is loosened; no size goes up (no max-play tier cleared the checks).
SWEEP_1112_FROM = "2026-11-13"
GAP_NCAAF_OFF_FROM = SWEEP_1112_FROM   # ⏸️ THE 🔍 COLLEGE FOOTBALL GAP PLAY IS PAUSED (college hoops' twin - the
#   efficiency read - is untouched). Live 4-13, -5.9u (-34.5% flat; home 3-9, road 1-4). The 11/11 cut kept the ROAD
#   dog on a lead from one table (won 44.3% vs 33.9% priced on 61); the board's own funnel rows say the opposite
#   (s4_gap_one_voice: road dogs with a raw gap of 15+ 28-61, -14.0% on 89 - train +1.8%, held out -25.3%; road 15-35
#   -9.2% on 82, held -17.4%; the home dog flips by half, -11.6% / +33.5%) - no version of the rule holds in both
#   halves on a second source, the raw college read holds nothing the market lacks (10/15-16: fitted shrink 0.000 on
#   6,009 games) and is tilted 11 points to the home team (11/11). Its early twin (the engine spot) has been paused
#   since 10/24. None = on again - the owner's call (his 10/17 judge-at-50 is not thrown out: its record stands at 17).
DOG_PLAY_LEAGUES_1113 = ("nfl", "nhl")   # 🐶 THE RUNNER-UP DOG PLAY: hockey / NFL only (no college football, no NBA).
#   Live 0-6 (z -2.5 against its replay's +18.3%) - and every one of the six was a league the replay barely holds:
#   college football 0-4 (all four HOME dogs - the raw read's home tilt is what clears their "own read over the price"
#   check; replay 20 rows, 5 of them in train), the NBA 0-2 (10 replay rows). 59 of the replay's 90 are hockey
#   (+10.6% train / +16.9% held) and hockey has not posted one live. The quit rule (DOG_PLAY_QUIT) keeps counting.
NBA_FLOOR_QUIT = (20, 0.35)    # 🏀 THE NBA FLOOR gets the judge the runner-up dog and the blowout spot have: under 35%
#   won at 20 graded = no more posts (the owner can turn it back on). It is 0-3 live (z -1.8 against a replay of +24.7%
#   whose rule was chosen on those same rows); NBA dogs of every board kind are 2-8 (z -2.1 against their replay,
#   -1.4 against the price) - too few to pause on, enough for a judge.


def pt_day(c):
    """The Pacific game day (YYYY-MM-DD) of a side / leg, from its start - "" when it has none (a date gate then holds
    the old rule). A 7 PM Pacific game is the next day in UTC: the day a rule starts is the board's, never UTC's."""
    try:
        return _start(c).astimezone(PT).date().isoformat()
    except (KeyError, TypeError, ValueError):
        return ""


def own_margin(c):
    """Points of win chance the read own_beats() checks sits over what the price needs (None = no read / no price)."""
    dec = c.get("dec")
    if not dec:
        return None
    if c.get("w_p") is not None and (c.get("league") in ("nhl", "nba") or c.get("edge_own") is None
                                     or football_weighed(c, "fav")):   # (🏈 11/12 daily: football's weighed check too)
        return c["w_p"] - 1 / dec
    if c.get("edge_own") is None:
        return None
    return c["edge_own"] / dec


def value_edge_ok(c):
    """5. (11/11) a value play's read beats its price by VALUE_EDGE_MIN or more, from VALUE_EDGE_FROM (before it, or with
    no start on the side: own_beats' "over by anything")."""
    if pt_day(c) < VALUE_EDGE_FROM:
        return True
    m = own_margin(c)
    return m is not None and m >= VALUE_EDGE_MIN - 1e-9


def nba_half_dog_capped(c, kind="play"):
    """2. (11/11) an NBA moneyline dog past +NBA_HALF_DOG_MAX that would go up at ½u, from NBA_HALF_DOG_CAP_FROM: a floor /
    runner-up / fallback play always (½u by rule); the Dog of the Day (kind "dog") when the unit system sizes it ½u."""
    if c.get("league") != "nba" or c.get("market", "ml") != "ml" or (c.get("odds") or 0) <= NBA_HALF_DOG_MAX \
            or pt_day(c) < NBA_HALF_DOG_CAP_FROM:
        return False
    if kind != "dog":
        return True
    return (_units_base({"kind": "dog", "date": pt_day(c), "status": "open", "legs": [c]}) or 0) <= 0.5


def mark_ncaaf_qb_change(games, cands):
    """3c. (11/11) qb_changed = {"changed", "names"} on every college football moneyline dog +100..+350 the box scores can
    read (sports_absences.qb_changed over its last GAP_QB_CHANGE_GAMES games); unknown = no mark."""
    dogs = [c for c in cands if c.get("league") == "ncaaf" and c.get("market") == "ml"
            and DOG_MIN <= c.get("odds", 0) <= DAILY_DOG_MAX]
    for c in dogs:
        g = (games or {}).get(c.get("game_id")) or {}
        start, team = str(g.get("start") or c.get("start") or ""), g.get(c.get("side") or "")
        try:
            q = sports_absences.qb_changed(games, "ncaaf", team, start, last=GAP_QB_CHANGE_GAMES) if team and start else None
        except Exception:                                    # noqa: BLE001 - unknown = no mark, never a blocked board
            q = None
        if q:
            c["qb_changed"] = q


def gap_1111_skip(c):
    """3. (11/11) why a college FOOTBALL dog sits out the 🔍 play from GAP_1111_FROM (None = it can post): a home dog or a
    neutral site, or its quarterback changed in the last 2 games. (The 35-point cap reads the gap - gap_plays.)"""
    if pt_day(c) < GAP_1111_FROM:
        return None
    if GAP_ROAD_ONLY and (c.get("home") or c.get("side") == "home" or c.get("neutral")):
        return "a neutral site" if c.get("neutral") else "a home dog (the raw read overrates the home team)"
    if (c.get("qb_changed") or {}).get("changed"):
        return "its quarterback changed in the last 2 games"
    return None


def ncaab_stack_play_record(picks):
    """🏀 college hoops spread stack - the ½u spread play's own record -> {"won", "lost", "push", "units" (net), "risked"}."""
    w = l_ = ps = 0
    net = risked = 0.0
    for p in picks or []:
        if not p.get("stack_play") or p.get("status") not in ("won", "lost", "push") or not p.get("legs"):
            continue
        if p["status"] == "push":
            ps += 1
            continue
        u = units_for(p) or 0
        risked += u
        if p["status"] == "won":
            w += 1
            net += u * (_dec(p["legs"][0]["odds"]) - 1)
        else:
            l_ += 1
            net -= u
    return {"won": w, "lost": l_, "push": ps, "units": round(net, 2), "risked": round(risked, 2)}


NCAAB_STACK_PLAY_MAX_3_FROM = "2026-11-15"   # 🏀 THE OWNER, 11/14 ("If 3 is going to make money ... I don't see any
NCAAB_STACK_PLAY_MAX_3 = 3                  # negative to 3"; his open 11/13 call (a)): from the 11/15 Pacific games the
#   ½u college hoops spread stack play goes up to 3 a night, the biggest stack first (the 11/14 college hoops profit
#   studies s5: the 3rd+ side a night on the held-out 2023-25 re-run 224-166 +9.9% on 390, 3 of 3 seasons up; train
#   +2.7% on 67). The quit rule (100 graded, under 52.4% covered) still judges the whole play. "9999" = 2 a night again.


NCAAB_STACK_PLAY_MAX_6_FROM = "2026-12-22"   # 🏀 12/21 - THE WEEKLY FABLE SIZING + EDGES REVIEW (results/studies/weekly_1221/
NCAAB_STACK_PLAY_MAX_6 = 6                  # s5_stack; the 12/17 and 12/20 dailies left both questions to this review, read
NCAAB_STACK_1U_FROM = "2026-12-22"          # TOGETHER - they pull on the same plays). The stack play's own replay (daily_1217/
NCAAB_STACK_1U_N = 3                        # funnel7.py: every college hoops spread side today's code would have seen, 2021-22
NCAAB_STACK_1U_UNITS = 1.0                  # -> 12/16/2026 at the close; A = to 2024-25, B = 2025-26 + this season, the half
NCAAB_STACK_1U_QUIT = (30, 0.524)           # nothing was fit on): the pool 784-595, 56.9%, B 57.0%, 6 of 6 seasons.
#   (1) A STACK PLAY WITH 3+ WEIGHTS FIRING IS 1u (was ½u): 106-60 (63.9%), +21.8% - A 73-44 (62.4%) / B 33-16 (67.3%), 5 of
#   6 seasons up, a point worse than the close still +17.2%, a random same-size draw of pool plays as good 56-62 of 2,000
#   - against 678-535 (55.9%; 56.1% / 55.0%) with two. It is the COUNT, not the stack's size: stack +0.06 or more on two
#   weights is 53-52. Every 3+ play is already in the night's top three (the order takes the stack, then the count).
#   The board: +35.3u on 476u -> +53.9u on 558u over five seasons and a bit, both halves up, 6 of 6 seasons, the worst
#   stretch SMALLER (-10.0u -> -9.4u). The size is STAMPED on the pick when it posts (pk["stack_1u"]) - a posted pick keeps
#   its units. ITS JUDGE: at 30 graded 1u stack plays under 52.4% covered = no new 1u stamp (ncaab_stack_1u_quit; the
#   play's own judge - 100 graded under 52.4% - still reads every stack play). Said plainly: it was one of ~25 cuts the
#   12/17 daily read; it clears the standing bar on each named check, not a bar that counts all 25 - the judge is why.
#   (2) THE NIGHT'S CAP IS 6 (was 3 - the owner's 11/14 number; a SIZE decision made here under his 10/30 / 11/19 orders):
#   the sides the cap of 3 left out covered 249-179 (58.2%), +11.2% - A 56.5% / B 65.1%, 6 of 6 seasons, a point worse
#   +3.1%, a random 428 spread sides as good 0 of 2,000 - the same bet as the ones it kept (the two-weight plays in the
#   top three: 429-357, 54.6%). The 4th-6th a night: 151-112 (57.4%), A +5.9% / B +22.7%, 5 of 6 seasons. Cap 6 at ½u
#   flat: +48.1u on 607u against +35.3u on 476u, the worst stretch -11.0u against -10.0u (x1.10), a night never carries
#   more than 3u of two-weight plays. NO CAP (the replay's best: +59.3u on 690u, up to 17 plays on one Saturday) is THE
#   OWNER'S OPTION - most of its extra is the 9th-and-later side (60-29), a cell too good to size on.
#   Both together: +66.3u on 690u, +12.5u a season against +6.7u, both halves up, 6 of 6 seasons, the worst stretch
#   -8.8u (x0.88). None in a FROM constant = that half off (3 a night / ½u flat again - the owner's call).


def ncaab_stack_play_cap(iso, picks=None, early=None):
    """How many college hoops spread stack plays a night: NO cap (NCAAB_STACK_NO_CAP) from NCAAB_STACK_NO_CAP_FROM (12/23
    FABLE DECIDES - unless the deep plays' judge has tripped: picks / early = the board's picks and the early rows it
    reads), NCAAB_STACK_PLAY_MAX_6 from NCAAB_STACK_PLAY_MAX_6_FROM (the 12/21 weekly review), NCAAB_STACK_PLAY_MAX_3
    from NCAAB_STACK_PLAY_MAX_3_FROM (the owner, 11/14), NCAAB_STACK_PLAY_MAX_DAY before."""
    if NCAAB_STACK_NO_CAP_FROM and iso >= NCAAB_STACK_NO_CAP_FROM and NCAAB_STACK_PLAY_MAX_6_FROM \
            and iso >= NCAAB_STACK_PLAY_MAX_6_FROM and not ncaab_stack_deep_quit(picks, early):
        return NCAAB_STACK_NO_CAP
    if NCAAB_STACK_PLAY_MAX_6_FROM and iso >= NCAAB_STACK_PLAY_MAX_6_FROM and iso >= NCAAB_STACK_PLAY_MAX_3_FROM:
        return NCAAB_STACK_PLAY_MAX_6
    return NCAAB_STACK_PLAY_MAX_3 if iso >= NCAAB_STACK_PLAY_MAX_3_FROM else NCAAB_STACK_PLAY_MAX_DAY


def stack_play_1u(pk):
    """🏀 a college hoops spread stack play carrying the 12/21 size: STAMPED stack_1u when it posted and still a stack
    play with NCAAB_STACK_1U_N or more weights on its stamp - a stamp on anything else is ignored."""
    sp = pk.get("stack_play")
    return bool(pk.get("stack_1u") and isinstance(sp, dict) and (sp.get("n") or 0) >= NCAAB_STACK_1U_N)


def stack_play_units(pk):
    """The spread stack play's units: NCAAB_STACK_1U_UNITS when stamped stack_1u at the post, else NCAAB_STACK_PLAY_UNITS."""
    return NCAAB_STACK_1U_UNITS if stack_play_1u(pk) else NCAAB_STACK_PLAY_UNITS


def ncaab_stack_1u_record(picks):
    """The 1u stack plays' own record (graded, pushes out) -> (won, lost)."""
    w = l_ = 0
    for p in picks or []:
        if stack_play_1u(p) and p.get("status") in ("won", "lost"):
            w, l_ = w + (p["status"] == "won"), l_ + (p["status"] == "lost")
    return w, l_


def ncaab_stack_1u_quit(picks):
    """The 1u's judge: NCAAB_STACK_1U_QUIT[0]+ graded 1u stack plays and under NCAAB_STACK_1U_QUIT[1] covered = no new
    1u stamp (the play goes up at ½u again)."""
    w, l_ = ncaab_stack_1u_record(picks)
    return w + l_ >= NCAAB_STACK_1U_QUIT[0] and w / (w + l_) < NCAAB_STACK_1U_QUIT[1]


def ncaab_stack_1u_ok(leg, iso, picks=None):
    """🏀 (12/21) does a stack play posted NEW for this Pacific day take the 1u stamp: NCAAB_STACK_1U_N or more weights
    firing in its stack (spread_stack_n), a game on / after NCAAB_STACK_1U_FROM, its judge not tripped?"""
    return bool(NCAAB_STACK_1U_FROM and (iso or "") >= NCAAB_STACK_1U_FROM and (leg.get("spread_stack_n") or 0) >= NCAAB_STACK_1U_N
                and not ncaab_stack_1u_quit(picks))


def ncaab_stack_play_quit(picks):
    """The spread play's judge: NCAAB_STACK_PLAY_QUIT[0]+ graded (pushes out) and under NCAAB_STACK_PLAY_QUIT[1] covered
    = no more posts."""
    r = ncaab_stack_play_record(picks)
    n = r["won"] + r["lost"]
    return n >= NCAAB_STACK_PLAY_QUIT[0] and r["won"] / n < NCAAB_STACK_PLAY_QUIT[1]


def ncaab_stack_play_ok(c):
    """A college hoops SPREAD side that can be the ½u stack play: the stack +NCAAB_STACK_PLAY_MIN or more, a spread with a
    line and a price never past -150 that the stack's cover rate beats (NCAAB_STACK_PLAY_COVER x the price > 1), from
    NCAAB_STACK_PLAY_FROM."""
    return bool(NCAAB_STACK_PLAY_ON and c.get("league") == "ncaab" and c.get("market") == "spread"
                and c.get("line") is not None and pt_day(c) >= NCAAB_STACK_PLAY_FROM
                and (ncaab_spread_stack(c)[0] if c.get("spread_stack") is None else c["spread_stack"]) >= NCAAB_STACK_PLAY_MIN - 1e-9
                and c.get("dec") and (c.get("odds") or -999) >= MAX_FAV and NCAAB_STACK_PLAY_COVER * c["dec"] > 1)


def ncaab_stack_plays(cands, avoid):
    """4. 🏀 (11/11) THE ½u COLLEGE HOOPS SPREAD PLAY's candidates: every side ncaab_stack_play_ok passes - never a trap,
    never a side missing players the engine doesn't weigh - the biggest stack first (then the most weights firing, then
    the spread rank), one per game, never a game in `avoid`. post_board caps the night at ncaab_stack_play_cap (2; 3 from 11/15;
    6 from 12/22 - the 12/21 weekly review)."""
    pool = [c for c in cands if ncaab_stack_play_ok(c) and not c.get("trap") and not c.get("hurt")]
    out, seen = [], set(avoid)
    for c in sorted(pool, key=lambda c: (-(c.get("spread_stack") or 0), -(c.get("spread_stack_n") or 0), -rank_p(c))):
        if c["game_id"] not in seen:
            seen.add(c["game_id"])
            out.append(c)
    return out


# 💎 11/16 FABLE - THE MAX PLAY HUNT (COLLEGE) (the owner, 11/16: "improve the engine ... more units, more wins ... one
# pick with like 3-4 units on it ... like the sharp professional bettors do. They pick their spots" + "I don't want Fable
# to stop until we find a solid edge"; results/studies/maxcol_1116/, SPORTS_FINDINGS "11/16 - FABLE: THE MAX PLAY HUNT
# (COLLEGE)"). 51 named cells in college hoops and college football. THE ONE THAT CLEARS: the engine's best cell on file
# - "the college hoops Lock", 86-32 +26.0% in the 11/14 replay - HAS NEVER BEEN ABLE TO POST. With the honest dials
# (11/13) a college hoops favorite's OWN read is the close, so its edge is always "thin" (under 3c) and post_board's
# no-thin-Lock rule drops it (110 of the replay's 118 Locks; live it is not a value play either - the own read is not a
# point over the price). What wins is the WEIGHED read: the own read moved by the studies on the dog across (and the
# favorite's own fades). THE RULE (ncaab_max_play_ok - the Lock's own test, nothing new picked): a college hoops MONEYLINE
# favorite -150..-101 the engine gives 56%+ (lock_ok: both teams 3+ games), a real play (good: a named reason, never a
# trap, never a side the own read is fighting), its weighed read over the no-vig market (own_agrees) AND over the real
# price (real_value) - the best one a night (the bigger weighed edge). ON THE REPLAY ROWS (the board at ESPN's close
# 2018-26, h7_as_wired.out): 91-37 (71.1% against 58.4% needed), +21.9% flat, z 3.2 - train 2018-22 +20.0% on 74, held
# out 2023-26 39-15 +24.5%, 7 of 8 seasons up (the 8th -0%), a random same-size set of -150..-101 favorites as good 2
# of 2,000; a dime worse +18.5%, 20 cents worse +15.5%; the SECOND replay (the 11/14 code's own run, 2023-26) 35-15
# +20.1%, 3 of 3 seasons, 50 of the 54 plays the same. League games 86-32 +25.0% (8 of 8); January 37-10. The dose is
# the weighed read against the price (56%+ favorites: 3c+ under -6.5% on 971, 0-1c under +9.5%, over it +23.4% on 139);
# "the studies lift it 2+ points" read 17-4 on one replay and 11-6 on the other - a knife-edge, NOT used.
# THE SIZE: a quarter of Kelly on the 5% low end of the HELD-OUT win rate (39-15 = 72.2%, low end 62.2% at -139) = 2.4u
# (Wilson 1.9u; the second replay's 35-15 gives 0.6u, all eight seasons 3.5u) -> NCAAB_MAX_PLAY_UNITS 2u (under the 3u
# hockey Dog max play - MAX_PLAY_UNITS), NOT 3-4u: no college cell earns 3u+ by that rule (a fourth "no 3u tier" - 10/30, 11/11, 11/12). 1u while either
# team has played under 10 games (the early-Lock rule, NCAAB_HALF_LOCK_GAMES). At its units the replay is +51.5u on 240u,
# the worst losing stretch -8u, 16 a season (December on - the fades it rides are league-play facts).
# THE LEAK, said plainly: the study weights on the dog across were fit with these seasons seen (only the read's params
# are blind) - the train / held split is not a clean out-of-sample test, the reason for the low-end size and the judge.
# HOW IT POSTS: its own unit play ("💎 MAX PLAY", kind "play", pk["ncaab_max"]) from the 11/17 Pacific games, at most
# one a night, before the value plays take their games; a day whose Lock of the Day IS a qualifying college hoops
# favorite (not thin - 8 of 118) carries the label and the size on the Lock itself. Never an extra forced pick: no
# qualifying favorite = no max play. Never past -150, never against a posted side, its own record line (ncaab_max_play_record)
# and tracker tag (sports_leads.NCAAB_MAX_PLAY_TAG). TWO MAX PLAYS, SIDE BY SIDE (the merge with the 11/16 PROS hunt): the
# hockey Dog max play keeps MAX_PLAY_* / max_play_leg / mark_max / pk["max_play"] (3u, 25 graded under 44% = off, takes
# the ⭐); this one is NCAAB_MAX_PLAY_* / pk["ncaab_max"] / posted_kind "ncaabmax" (2u, its own judge). ONE "💎 max
# plays" record line counts both. The ⭐: a hockey max play always takes it; the college max play ranks with the Lock
# (BEST_KIND_RANK 0) - it can carry the ⭐ on a day with no hockey max play, never raised by it (it is already 2u). THE QUIT RULE: judged at 25 graded - under 60% won = off (ncaab_max_play_quit;
# the price needs ~58.4%: a true 73% trips it 1 time in 20, a no-edge 58% half the time). "A thin edge is never the
# Lock" (the owner, 10/28) stands - this is never titled the Lock of the Day and the Lock spot still says so.
NCAAB_MAX_PLAY_FROM = "2026-11-16"       # games from this Pacific day ("9999" = off)
NCAAB_MAX_PLAY_ON = True                 # the switch
NCAAB_MAX_PLAY_LEAGUES = ("ncaab",)      # college hoops only (the college football twin: 34 Lock-grade plays in nine seasons)
NCAAB_MAX_PLAY_UNITS = 2.0               # a quarter of Kelly on the low end of the held-out win rate (2.4u), rounded down
NCAAB_MAX_PLAY_EARLY_UNITS = 1.0         # ...half of it while either team has played under NCAAB_HALF_LOCK_GAMES games
NCAAB_MAX_PLAY_MAX_DAY = 1               # one a night - "they pick their spots"
NCAAB_MAX_PLAY_QUIT = (25, 0.60)         # judged at 25 graded: under 60% won = off


def ncaab_max_play_ok(c):
    """💎 11/16 MAX PLAY: a college hoops moneyline favorite -150..-101 that passes the Lock's own test on its WEIGHED read
    - 56%+ (lock_ok), a real play (good), the weighed read over the no-vig market (own_agrees) and over the real price
    (real_value) - from NCAAB_MAX_PLAY_FROM. The no-thin-Lock rule never let these post (the own read is the close)."""
    try:
        return bool(NCAAB_MAX_PLAY_ON and c.get("league") in NCAAB_MAX_PLAY_LEAGUES and c.get("market") == "ml"
                    and MAX_FAV <= (c.get("odds") or 0) <= -101 and pt_day(c) >= NCAAB_MAX_PLAY_FROM
                    and c.get("w_p") is not None and c.get("edge_own") is not None and c.get("p_market") is not None
                    and c.get("dec") and lock_ok(c) and good(c) and own_agrees(c) and real_value(c))
    except (KeyError, TypeError):
        return False


def ncaab_max_play_units(leg):
    """💎 The max play's units: NCAAB_MAX_PLAY_UNITS; NCAAB_MAX_PLAY_EARLY_UNITS while either team has played under 10 games."""
    return NCAAB_MAX_PLAY_EARLY_UNITS if ncaab_early_lock(leg) == "half" else NCAAB_MAX_PLAY_UNITS


def ncaab_max_plays(cands, avoid):
    """💎 The night's max play candidates: every side ncaab_max_play_ok passes that isn't missing players the engine doesn't
    weigh - the bigger weighed edge over the price first (then the surer read), one per game, never a game in `avoid`.
    post_board posts NCAAB_MAX_PLAY_MAX_DAY (1) a night."""
    pool = [c for c in cands if ncaab_max_play_ok(c) and not c.get("hurt") and c["game_id"] not in avoid]
    out, seen = [], set()
    for c in sorted(pool, key=lambda c: (-round(c["w_p"] * c["dec"], 4), -rank_p(c))):
        if c["game_id"] not in seen:
            seen.add(c["game_id"])
            out.append(c)
    return out


def ncaab_max_play_record(picks):
    """💎 The max play's own record -> {"won", "lost", "push", "units" (net), "risked"}."""
    w = l_ = ps = 0
    net = risked = 0.0
    for p in picks or []:
        if not p.get("ncaab_max") or p.get("lean") or p.get("status") not in ("won", "lost", "push") or not p.get("legs"):
            continue
        if p["status"] == "push":
            ps += 1
            continue
        u = units_for(p) or 0
        risked += u
        if p["status"] == "won":
            w += 1
            net += u * (_dec(p["legs"][0]["odds"]) - 1)
        else:
            l_ += 1
            net -= u
    return {"won": w, "lost": l_, "push": ps, "units": round(net, 2), "risked": round(risked, 2)}


def ncaab_max_play_quit(picks):
    """The max play's judge: NCAAB_MAX_PLAY_QUIT[0]+ graded (pushes out) and under NCAAB_MAX_PLAY_QUIT[1] won = no more posts."""
    r = ncaab_max_play_record(picks)
    n = r["won"] + r["lost"]
    return n >= NCAAB_MAX_PLAY_QUIT[0] and r["won"] / n < NCAAB_MAX_PLAY_QUIT[1]


NCAAB_MAX_SAYS = ["💎 Max play - {u} on it.", "💎 This is a max play - {u} on {t}.",
                  "💎 Max play tonight: {u} on {t}.", "💎 We pick our spots - this is one. {u} on {t}."]
_SMALL_SAID = ("half a unit", "half-unit", "half unit", "small bet", "thin edge", "keep it light", "tread light")
_NUM_SAID = ("we make", "fair on", "we'd play", "our number", "we price", "on our sheet", "to us")   # the bottom line's
NCAAB_MAX_NUM_GAP = 0.01               # "our number vs the book's" sentence - off a max play's card when the two sit within a cent
#                                  on the dollar ("Fair on Houston is -150 to us and the book's hanging -149" under a 2u
#                                  max play reads like the thin edge it isn't: the weighed read moves 4 points at most
#                                  (FAV_CAP) while these favorites won 13 points over their price)


def ncaab_max_closer(pk):
    """💎 The card is written before the max play's size goes on (best_closer's reason): a sentence that names a small
    bet comes off the bottom line and the 💎 line - the units, in words - takes its place. The facts stay."""
    import re
    if not pk.get("ncaab_max") or pk.get("lean"):
        return
    u = units_for(pk)
    if not u:
        return
    ut = "1 unit" if u == 1 else f"{u:g} units"
    for leg in (pk.get("legs") or [])[:1]:
        bd = leg.get("breakdown")
        if not bd:
            continue
        say = NCAAB_MAX_SAYS[sum(map(ord, str(leg.get("team") or ""))) % len(NCAAB_MAX_SAYS)].format(u=ut, t=leg.get("team") or "it")
        for i in range(len(bd) - 1, -1, -1):
            line = str(bd[i])
            if "Bottom line" not in line:
                continue
            if "💎" in line:
                return
            parts = re.split(r"(?<=[.!])\s+", line)
            close = leg.get("w_p") is not None and leg.get("dec") and leg["w_p"] * leg["dec"] - 1 < NCAAB_MAX_NUM_GAP
            keep = [x for j, x in enumerate(parts) if not any(h in x.lower() for h in _SMALL_SAID)
                    and not (j and close and any(h in x.lower() for h in _NUM_SAID))]
            bd[i] = " ".join(keep + [say])
            return


# 🏀 11/12 FABLE: 10 COLLEGE HOOPS STUDIES (the owner, 11/12: "Have Fable run 10 studies across college basketball";
# results/studies/cbb10_1112/, SPORTS_FINDINGS "11/12 - FABLE: 10 COLLEGE HOOPS STUDIES"; ~620 cells at ESPN's close,
# every input known before tip). THREE findings cleared the five checks and are WEIGHTS - never triggers, inside
# STUDY_CAP / the rank nudge, no units - on games from the 11/13 Pacific day:
CBB10_FROM = "2026-11-13"
NCAAB_TO_MATCH = 0.05         # (1) THE TURNOVER MATCHUP (study 8; the team box 2021-26): per possession, what a team forces
NCAAB_TO_MATCH_PTS = 2        # minus what it gives away, set against the same for the other bench (sports_ncaab_box
#                               identity tor / ftor, both 5+ box games). The DOG that loses it by .05+ (about 3.5
#                               turnovers a game) -17.1% on 1,802 (train 2021-22 -19.4% 0 of 2 up, held 2023-25 -15.6%
#                               0 of 3; the OPEN -18.5%; z -5.5; +100..+200 -13.6% / +201..+350 -21.9%; home -18.8% /
#                               road -16.5%; with no 5+ skid -15.8%; "theirs is good, mine ordinary" -17.1% - it is the
#                               MATCHUP, not the built turnover-prone weight: the turnover-prone dog NOT losing the
#                               matchup -7.3% = the base; the dose - .04-.05 -7.8%, .05-.07 -16.1%, .07+ -18.2%; a
#                               random 1,802 dogs landed there 3 of 2,000 times) vs -7.3% for every dog; the favorite
#                               across +2.2% on 1,802. -2 on the dog's points (so the favorite across reads +1).
NCAAB_RUST_DAYS = 7           # (2) THE RUSTY HOME SIDE (study 5 - the 10/31 layoff lead, deeper; 2018-26): a HOME team
NCAAB_RHYTHM_DAYS = 4         # (not a neutral floor) whose last game was 7+ days ago hosting a team that played within
NCAAB_RUST_GAMES = 4          # 4, both 4+ games in: ATS -13.6% on 1,027, covered 45.2% (2018-25: -20 / -14 / -26 / -13 /
NCAAB_RUST_HOME_W = 0.03      # -9 / -14 / -5 / -8, 8 of 8 down; train -17.9%, held -9.2%; z -4.6; a random 1,027 sides
NCAAB_RUST_VISITOR_W = 0.02   # 3 of 2,000) - as a favorite -13.1%, as a dog -14.7%, the exam window -14.1%, the rest
#                               -13.5%; the rusty ROAD side -2.6% (nothing - rust is a home-floor mispricing); the
#                               visitor across +4.8% on 1,027 (train +8.9% 4 of 4, held +0.6%). Spread rank -0.03 on the
#                               rusty home side, +0.02 on its visitor. (The rusty small favorite's moneyline -19.9% on
#                               254 stays the 10/31 tracker LEAD - its train half sat at the base.)
NCAAB_LEADER_CUSHION = 1.0    # (3) THE LEAGUE LEADER WITH A CUSHION, ON THE ROAD (study 10; 2018-26, the standings from
NCAAB_LEADER_W = 0.03         # sports_ncaab_knowledge.leader_cushion = games clear of second place): alone in first
NCAAB_LEADER_MONTHS = ("02", "03")   # by a game or more, a true road game in Feb-Mar league play, both teams 8+ league
#                               games: ATS -20.4% on 470, covered 41.7% (2018-25: -20 / -18 / -28 / -15 / -30 / -22 /
#                               -15 / -19, 8 of 8 down; train -19.3%, held -21.4%; z -4.7; a random 470 road sides 0 of
#                               2,000) vs -4.5% for every other road team in those games; NOT the hot-ATS fade (without
#                               it -19.5% on 294); the dose - first by under a game -8.8%, 1+ -20.4%, 2+ after Feb 15
#                               -28.8%; at HOME the same leader -2.8% (nothing). THE HOME SIDE ACROSS covered 58.3%:
#                               +11.4% on 470 (2018-25: +11 / +10 / +20 / +6 / +21 / +13 / +6 / +10, 8 of 8 up; train
#                               +10.4%, held +12.2%). Spread rank -0.03 on the leader / +0.03 on the home side; the
#                               home side's tracker line is the record a ½u spread play would be judged on.


def ncaab_to_match_dog(c):
    """A college hoops moneyline dog that loses the turnover matchup by NCAAB_TO_MATCH+ a possession (to_net from
    mark_ncaab_identity; unknown = no), from CBB10_FROM."""
    return bool(c.get("league") == "ncaab" and c.get("market", "ml") == "ml" and (c.get("odds") or 0) >= 100
                and c.get("to_net") is not None and c["to_net"] <= -NCAAB_TO_MATCH + 1e-9 and pt_day(c) >= CBB10_FROM)


def _ncaab_nights(games, season):
    """{team id: [(start, the US night) of every final of that season]} - one pass over the games file."""
    lo, hi = f"{season}-07-01", f"{season + 1}-07-01"
    out = {}
    for g in (games or {}).values():
        st = str(g.get("start") or "")
        if g.get("league", "ncaab") != "ncaab" or g.get("status") != "final" or not (lo <= st < hi):
            continue
        if g.get("home_score") in ("", None) or g.get("away_score") in ("", None):
            continue
        try:
            n = int((datetime.fromisoformat(st.replace("Z", "+00:00")).timestamp() - 5 * 3600) // 86400)
        except ValueError:
            continue
        for t in (g.get("home"), g.get("away")):
            if t:
                out.setdefault(str(t), []).append((st, n))
    return out


def mark_ncaab_cbb10(games, cands):
    """🏀 11/12 FABLE (studies 5 / 10): rust_home on a college hoops HOME side off NCAAB_RUST_DAYS+ days hosting a team
    that played within NCAAB_RHYTHM_DAYS (vs_rust_home on the visitor), and leader_road on a league leader
    NCAAB_LEADER_CUSHION+ games clear of second on the road in Feb-Mar league play (vs_leader_road on the home side);
    the side the fade favors gets the fact as a reason on its spread card. From CBB10_FROM; unknown = nothing."""
    hoops = [c for c in cands if c.get("league") == "ncaab" and c.get("market") in ("ml", "spread")
             and c.get("side") in ("home", "away") and pt_day(c) >= CBB10_FROM]
    if not hoops:
        return
    try:
        import sports_ncaab_knowledge as nk
    except Exception:                                        # noqa: BLE001
        return
    seen, nights = {}, {}
    for c in hoops:
        gid = c.get("game_id")
        g = (games or {}).get(gid) or {}
        start = str(g.get("start") or c.get("start") or "")
        if len(start) < 10 or not g.get("home") or not g.get("away") or str(g.get("neutral") or "0") == "1":
            continue
        if gid not in seen:
            f = {}
            try:
                now = int((datetime.fromisoformat(start.replace("Z", "+00:00")).timestamp() - 5 * 3600) // 86400)
                season = nk.season_of(start)
                if season not in nights:
                    nights[season] = _ncaab_nights(games, season)
                hn = [n for st, n in nights[season].get(str(g["home"])) or [] if st < start]
                an = [n for st, n in nights[season].get(str(g["away"])) or [] if st < start]
                if len(hn) >= NCAAB_RUST_GAMES and len(an) >= NCAAB_RUST_GAMES:
                    gap, ogap = now - max(hn), now - max(an)
                    if gap >= NCAAB_RUST_DAYS and ogap <= NCAAB_RHYTHM_DAYS:
                        f["rust"] = (gap, ogap)
            except (TypeError, ValueError):
                pass
            if nk.month_of(start) in NCAAB_LEADER_MONTHS:
                try:
                    nk.RACE_MIN_GAMES = NCAAB_RACE_MIN_GAMES
                    cu = nk.leader_cushion(games, g["away"], g["home"], start)
                    if cu is not None and cu >= NCAAB_LEADER_CUSHION:
                        f["leader"] = cu
                except Exception:                            # noqa: BLE001
                    pass
            seen[gid] = f
        f = seen[gid]
        home = c["side"] == "home"
        if f.get("rust"):
            gap, ogap = f["rust"]
            c["rust_home" if home else "vs_rust_home"] = True
            if not home and c.get("market") == "spread":
                c["reasons"] = c["reasons"] + [f"{g.get('home_name') or 'the home team'} haven't played in {gap} days, we "
                                               f"played {ogap} day{'s' if ogap != 1 else ''} ago - a home team off a week-"
                                               "plus hosting a team in rhythm lost -14% against the number (8 of 8 seasons)"]
        if f.get("leader"):
            c["vs_leader_road" if home else "leader_road"] = True
            c["leader_cushion"] = f["leader"]
            if home and c.get("market") == "spread":
                c["reasons"] = c["reasons"] + [f"{g.get('away_name') or 'they'} are {f['leader']:g} game"
                                               f"{'s' if f['leader'] != 1 else ''} clear in first and on the road - a league "
                                               "leader with a cushion lost -20% against the number on the road in Feb-Mar "
                                               "(8 of 8 seasons)"]


def ncaab_cbb10_spread_w(c):
    """The 11/12 FABLE rank weights on a college hoops SPREAD side: the rusty home side (-) / its visitor (+), the
    league leader with a cushion on the road (-) / the home side across (+). Weights, never triggers (unknown = 0);
    NOT part of ncaab_spread_stack (the ½u stack play keeps the weights it was tested on)."""
    if c.get("league") != "ncaab" or c.get("market") != "spread" or pt_day(c) < CBB10_FROM:
        return 0.0
    w = 0.0
    if c.get("rust_home"):
        w -= NCAAB_RUST_HOME_W
    elif c.get("vs_rust_home"):
        w += NCAAB_RUST_VISITOR_W
    if c.get("leader_road"):
        w -= NCAAB_LEADER_W
    elif c.get("vs_leader_road"):
        w += NCAAB_LEADER_W
    return w


DEEP_1112_FROM = "2026-11-13"      # 🧪 11/12 FABLE DEEP PROGRAM (results/studies/deep_1112): two SPREAD-RANK weights - they
NCAAB_NONLEAGUE_ROAD_FAV_W = 0.03   # move which side a no-units spread lean takes, never a unit play, never a gate.
NCAAB_NONLEAGUE_HOME_DOG_W = 0.02   # (1) 🏀 THE NON-LEAGUE ROAD FAVORITE (c1 / c1b): a college hoops team laying points on
NCAAB_NONLEAGUE_MONTHS = ("11", "12")   # the ROAD outside its league in Nov-Dec covered 45.3% - ATS -13.4% on 1,374 (2018-26:
#   -18 / -14 / -17 / -8 / -12 / -20 / -14 / -5 / -23, 9 of 9 down; train -13.5% 0 of 4 up, held -12.7% 0 of 4; z -5.2; a
#   random 1,374 Nov-Dec road sides 0 of 2,000) - laying 0.5-4 -15.2%, 4.5-9.5 -8.0%, 10+ -22.1%, November -11.9%,
#   December -14.6%, both teams 4+ games in -15.9%, past the built 11/3 small-favorite moneyline fade (laying 4.5+)
#   -11.3% on 637; the CONTROL - the same road favorite INSIDE its league - is the base (-3.7% Nov-Dec, -4.6% Jan-Mar).
#   The HOME DOG across covered 54.7%: +4.4% on 1,374 (train +4.5% 3 of 4, held +3.7% 3 of 4, z 1.7) - a nudge, not a
#   bet. Not in ncaab_spread_stack (the stack keeps the weights it was tested on - re-test with this in at 50 rows).
NCAAB_NONLEAGUE_OFF_FROM = "2026-12-11"   # ⚖️ 12/10 - THE TRACKER'S JUDGE (the weight's own rule, written 11/12 beside its
#   tag: "Judge at 50: covering 50%+ = the weight comes off"). The tag "college hoops road favorite outside its league,
#   Nov-Dec (fade)" passed 50 unread: the first 50 graded road favorites COVERED 29-21 (58.0%), all 150 to 12/9 77-73
#   (51.3% - November 48-44, December 29-29); the home dog across 22-28 at its 50 and 75-74 on 149 (its own line asked
#   for 54%+). The faded side is not failing its number live. For a game on / after this Pacific day the -0.03 / +0.02
#   and the home dog's reason line are off; the stamps and both tags keep logging so the record runs on. It was a
#   spread-RANK weight only (never in the ½u stack, never on a unit play), so no play changes. Back on = the five
#   checks on new games. None = the weight as it was built.
NFL_FAV_7_9_W = 0.02                # (2) 🏈 THE NFL FAVORITE LAYING 7.5-9.5 (11/1 WATCH -> 11/11 S5 on 27 seasons: ATS -9.8% on
NFL_FAV_7_9 = (7.5, 9.5)            # 775, z -2.9, train -8.7% / blind -11.5%, 2 of 12 blind seasons up; b5 on our closes
#   2018-26: -11.0% on 361, 0 of 9 seasons up; the dog getting them 53.7%). With the cover read's big-favorite dial pulled
#   to zero (sports_model 11/12) a 7.5-9.5 NFL spread has no read at all - this is the one long-run fact on that number.


def mark_deep_1112(games, cands):
    """🧪 11/12: nl_road_fav on a college hoops ROAD side laying points outside its league in Nov-Dec (never a neutral
    floor), vs_nl_road_fav on the home dog across - whose spread card gets the fact as a reason. Leagues are the
    schedule-inferred ones (ncaab_conferences); a team in no league we can see = nothing. From DEEP_1112_FROM."""
    hoops = [c for c in cands if c.get("league") == "ncaab" and c.get("market") in ("ml", "spread")
             and c.get("side") in ("home", "away") and pt_day(c) >= DEEP_1112_FROM]
    if not hoops:
        return
    try:
        import sports_ncaab_knowledge as nk
    except Exception:                                        # noqa: BLE001
        return
    conf, seen = {}, {}
    for c in hoops:
        gid = c.get("game_id")
        if gid not in seen:
            g = (games or {}).get(gid) or {}
            start = str(g.get("start") or c.get("start") or "")
            seen[gid] = None
            try:
                line = float(g.get("spread_home"))
            except (TypeError, ValueError):
                line = None
            if line is None or line <= 0 or len(start) < 10 or str(g.get("neutral") or "0") == "1" \
                    or nk.month_of(start) not in NCAAB_NONLEAGUE_MONTHS or not g.get("home") or not g.get("away"):
                continue                                     # (the ROAD team lays the points: the home line is +)
            try:
                season = nk.season_of(start)
                if season not in conf:
                    conf[season] = ncaab_conferences(games, season) or {}
                ch, ca = conf[season].get(str(g["home"])), conf[season].get(str(g["away"]))
            except Exception:                                # noqa: BLE001 - unknown leagues = nothing
                continue
            if ch and ca and ch[0] != ca[0]:
                seen[gid] = (g.get("away_name") or "the road team", line)
        f = seen[gid]
        if not f:
            continue
        if c["side"] == "away":
            c["nl_road_fav"] = True
        else:
            c["vs_nl_road_fav"] = True
            if c.get("market") == "spread" and not nonleague_off(c):   # (⚖️ 12/10 judge: off = no reason line)
                c["reasons"] = c["reasons"] + [f"{f[0]} are laying {f[1]:g} on the road outside their league - road favorites "
                                               "in a non-league game covered 45% in Nov-Dec, down 9 seasons of 9"]


def nonleague_off(c):
    """⚖️ 12/10: is the non-league road favorite's rank weight off for this side's Pacific game day (its judge)?"""
    return bool(NCAAB_NONLEAGUE_OFF_FROM) and (pt_day(c) or "") >= NCAAB_NONLEAGUE_OFF_FROM


def deep_1112_spread_w(c):
    """🧪 The 11/12 DEEP PROGRAM rank weights on a SPREAD side (0 on a moneyline / before DEEP_1112_FROM): the college
    hoops non-league road favorite (-) / the home dog across (+); the NFL favorite laying 7.5-9.5 (-) / its dog (+)."""
    if c.get("market") != "spread" or pt_day(c) < DEEP_1112_FROM:
        return 0.0
    w = 0.0
    if c.get("league") == "ncaab":
        if nonleague_off(c):
            pass                                             # ⚖️ 12/10 judge: the weight is off - the tags keep logging
        elif c.get("nl_road_fav"):
            w -= NCAAB_NONLEAGUE_ROAD_FAV_W
        elif c.get("vs_nl_road_fav"):
            w += NCAAB_NONLEAGUE_HOME_DOG_W
    elif c.get("league") == "nfl":
        try:
            line = float(c.get("line"))
        except (TypeError, ValueError):
            return w
        if NFL_FAV_7_9[0] <= -line <= NFL_FAV_7_9[1]:
            w -= NFL_FAV_7_9_W
        elif NFL_FAV_7_9[0] <= line <= NFL_FAV_7_9[1]:
            w += NFL_FAV_7_9_W
    return w


NCAAB_GAP_FROM = "2026-11-04"   # 🔍🏀 THE COLLEGE HOOPS GAP PLAY (11/3-4 FABLE: COLLEGE HOOPS DOG EXPERT, results/studies/
NCAAB_GAP_MIN = 0.15            # cbb_dog_expert/): the college football play's exact twin on the EFFICIENCY read
NCAAB_GAP_GAMES = 4             # (sports_cbb_eff - the 11/3 DEEP verdict: the raw Elo is far worse in hoops, use the
#                                 efficiency ratings for a gap-play twin). A college hoops dog +100..+350 whose efficiency
#                                 read sits 15+ points over the no-vig price, the ratings backing the dog on this floor
#                                 (eff_p over 50% - the CFB 'Elo + home edge back the dog' rule), no study fade on it
#                                 (dog_spots 0+ - the CFB 'never a trap'), both teams NCAAB_GAP_GAMES+ games (the ratings'
#                                 worst stretch is games 0-3: -4.7%, train -19.9%). 2018-25 at ESPN's close, walk-forward
#                                 ratings: 102-103 +22.6% on 205 (train +24.1%, 5 of 5 up; held out +18.7%, 2 of 3 - 2023
#                                 +36 / 2024 +29 / 2025 -16), won 49.8% vs 39.2% priced (the read SAID 61% - it is over-
#                                 confident on dogs, the gap is real at about a third of its size); ESPN's open on the same
#                                 56 held-out dogs -0.2% (the line moves AWAY from these dogs by the close - bet them on game
#                                 day, as the board does). The controls: not backed +14.3% on 51 (train 4/5, held -14.1%);
#                                 the gap 10-15 -0.5% on 271 (the CFB shape again: 10-15 loses, 15+ pays); without the
#                                 no-fade rule +15.8% (3/5 train); games 1-3 in -4.7% train. No dose (15-20 +28% train /
#                                 -13% held, 20+ +18% / +69%) = flat 1u like the CFB play. ~25 a season. Judge at 50, cut
#                                 under -5% (the 🔍 rule). The raw Elo twin (the literal CFB rule) is DEAD in hoops:
#                                 Elo-backed 15+ +0.7% on 1,495. NOT the 10/15 '12+ college gap trap' - that was the
#                                 football own read in the EARLY spots; this is the game-day efficiency read.


def ncaab_gap_read(c):
    """(the ratings read, backed) for a college hoops dog: the efficiency read's chance and whether the ratings have
    the dog the better side on this floor (None = no read)."""
    p = c.get("eff_p")
    if p is None:
        return None, False
    return p, p > 0.5


def gap_plays(cands, avoid):
    """🔍 Every college dog +100..+350 the engine's RATINGS read has 15+ points over the books (biggest gap first), one
    per game, never a game in `avoid`, never a trap. College football: the raw Elo read, Elo + home edge for the dog.
    College hoops (11/4): the efficiency read backing the dog, no study fade (dog_spots 0+), both teams 4+ games."""
    pool = []
    for c in cands:
        if c.get("market") != "ml" or c.get("league") not in GAP_LEAGUES or not DOG_MIN <= c.get("odds", 0) <= DAILY_DOG_MAX:
            continue
        if c.get("trap") or c.get("p_market") is None or not c.get("dec"):
            continue
        if c.get("league") == "ncaab":
            if str(c.get("start") or "")[:10] < NCAAB_GAP_FROM:
                continue
            if NCAAB_GAP_OFF_FROM and pt_day(c) >= NCAAB_GAP_OFF_FROM:
                continue                                     # ⏸️ (12/22 full audit: the college HOOPS 🔍 play is paused)
            read, backed = ncaab_gap_read(c)
            if read is None or not backed:
                continue                                     # (the ratings have the favorite better: +14% train, -14% held)
            if round(dog_spots(c), 2) < 0:
                continue                                     # (a study fade on it - the whole picture says no: 3/5 train)
            if min(c.get("games_in") or 0, c.get("opp_games_in") or 0) < NCAAB_GAP_GAMES:
                continue                                     # (games 1-3: the ratings' worst stretch, -19.9% train)
            gap = read - c["p_market"]
            if gap >= NCAAB_GAP_MIN:
                pool.append((gap, c, read))
            continue
        if GAP_NCAAF_OFF_FROM and pt_day(c) >= GAP_NCAAF_OFF_FROM:
            continue                                         # ⏸️ (11/12 sweep: the college FOOTBALL 🔍 play is paused)
        if c.get("raw_own") is None:
            continue
        if GAP_FBS_ONLY and c.get("fbs_game") is False:
            continue                                         # (10/31: an FCS game - the 15+ rule was never proven there)
        if c.get("elo_edge") is None or c["elo_edge"] < 0:
            continue                                         # (the owner, 10/17 "A": only a gap the RATINGS back - when
            #                                                  Elo + home edge side with the favorite and the gap is all
            #                                                  form / travel / rest weights: -15.7% blind, 8 of 9 seasons red)
        gap = c["raw_own"] - c["p_market"]
        if gap >= GAP_MIN:
            if pt_day(c) >= GAP_1111_FROM and gap >= GAP_MAX - 1e-9:
                continue                                     # (11/11: a 35+ point gap is the ratings missing something)
            if gap_1111_skip(c):
                continue                                     # (11/11: road dogs only, never off a QB change)
            pool.append((gap, c, c["raw_own"]))
    out, seen = [], set(avoid)
    for gap, c, read in sorted(pool, key=lambda x: -x[0]):
        if c["game_id"] not in seen:
            seen.add(c["game_id"])
            g_ = {k: v for k, v in c.items() if k not in ("dog_p", "w_p")}   # (its units ride on its OWN read -
            out.append({**g_, "gap": round(gap, 4), "edge_own": round(read * c["dec"] - 1, 4)})   # the raw one)
    return out


# ---------------------------------------------------------------- 🏀 THE COLLEGE HOOPS UNIT PLAYS (the owner, 11/3 - his call on
# units: "We might need to just experiment with some units on college basketball and see how we can do ... scared money
# don't make no money, and we never know till we've really tried it ... we should have unit plays pretty much every day"
# + "I want the engine to be very knowledgeable in these teams and be able to predict these upsets and find these dogs
# that the engine likes. We've won a ton of units on college football dogs, and we need to do the same with college
# basketball ... we had 3 units on BYU to upset Notre Dame and won 6 units" + 11/4: "this will not be test or anything, and will not be its own bankroll. This is part of our engine and our dashboard"
# + 11/4: "more dogs and more units on college basketball ... just wire it into the engine"). Part of the engine: TWO
# SLOTS a day - the favorite slot (one, NCAAB_PLAY_UNITS ½u) and the dog slot (up to NCAAB_PLAY_SLOT_MAX["dog"] = two a
# night, NCAAB_PLAY_DOG_UNITS 1u, NCAAB_PLAY_DOG_UNITS_2U 2u at a dog read of NCAAB_DOG_READ_2U+, never 3u) - each slot with
# its own quit rule (NCAAB_PLAY_QUIT, like EURO_QUIT / ALT_OVER_QUIT - protection, never a label, nothing of it on the
# dashboard; the plays are normal value plays in every record - the 💰 unit plays, the value plays box, the sport's chip,
# the bankroll), NCAAB_PLAY_ON the switch.
#   (1) THE FAVORITE SLOT - the sister study's one paying cell (college hoops knowledge (B), 11/3): a -120..-150
#       moneyline favorite whose WEIGHED read (w_p - its own read moved by the dog's angles across it and the 11/3
#       favorite weights) is NCAAB_PLAY_FAV_MIN_P+ AND over the price, its OWN read over the price too (the engine's Lock
#       rule), carrying none of the three favorite fades (the Nov-Dec away favorite, the efficiency filter, its own top
#       scorer out), the edge NCAAB_PLAY_FAV_PTS points over the price (the sister: 1-5 points +8.5..+11.7%, under 1
#       point -3%), once both teams have played 3 (the early Lock rule). The best edge a day.
#   (2) THE DOG SLOT - the DOG EXPERT's read (11/3-4 FABLE: COLLEGE HOOPS DOG EXPERT, sports.ncaab_dog_read - the study
#       weights + the efficiency ratings + the knowledge facts, ONE score; the owner 11/4: "more dogs and more units on
#       college basketball ... just wire it into the engine"): every dog +100..+350 whose dog read clears
#       NCAAB_DOG_READ_GATE (4+) with both teams NCAAB_DOG_READ_GAMES+ games in (ncaab_dog_read_ok), the best read a
#       night first (a tie: the bigger efficiency gap), up to two a night, never a side carrying a dog fade (a true road
#       dog in its first 3 games, a rubber-match dog, the top scorer out, a top-25 road dog, a 5+ skid), never a trap /
#       a side the own read fights, NO own-read rule on top. 1u, 2u at a read of 6+. The replay (2018-25 at the close):
#       read 4+ 298-302 +16.5% on 600 (train +13.7% 5/5 up, held +22.5% 3/3 up, the open +11.5%); 6+ beat 4-6 in both
#       halves. The 🔍 college hoops gap play and the dog slot may land on the SAME dog - both count, each with its
#       units (the owner's 10/4 rule: "Jaguars can be both").
# NEVER ONE FACTOR (both reads are the whole weighed read), never forced (no side clears = nothing posts), the -150
# rule, one pick a game, never the other side of a posted pick (post_board's `ours`). THE REPLAYS (results/studies/
# ncaab_play_1103/ for the favorite slot - every college hoops board day 2018-25 re-built with TODAY's code at the close,
# train 2018-22, held out 2023-25; results/studies/cbb_dog_expert/ s6-s7 for the dog read; SPORTS_FINDINGS "11/3 - THE
# COLLEGE HOOPS TEST" / "11/3 - FABLE: COLLEGE HOOPS DOG EXPERT") grade each slot on its own. Judged at NCAAB_PLAY_QUIT[0]
# graded plays A SLOT: ROI under NCAAB_PLAY_QUIT[1] = that slot turns itself off (the owner can turn it back on).
NCAAB_PLAY_ON = True
NCAAB_PLAY_FROM = "2026-11-04"      # the first board it can post on
NCAAB_PLAY_UNITS = 0.5              # the favorite slot: half a unit (the owner, 11/3)
NCAAB_PLAY_DOG_UNITS = 1.0          # the dog slot: 1u (the owner, 11/4: "more dogs and more units on college basketball")...
NCAAB_PLAY_DOG_UNITS_2U = 2.0       # ...and 2u at a dog read of NCAAB_DOG_READ_2U+ (6+ beat 4-6 in both halves) - never 3u;
#                                     FROM THE 11/17 GAMES 2u at a read of 5+ (the 11/17 sizing study - ncaab_slot_2u_read)
NCAAB_PLAY_SLOTS = ("fav", "dog")
NCAAB_PLAY_SLOT_MAX = {"fav": 1, "dog": 2}   # a day: one favorite, up to two dogs (the owner, 11/4: "more dogs")
NCAAB_PLAY_MAX_DAY = sum(NCAAB_PLAY_SLOT_MAX.values())
NCAAB_PLAY_FAV_BAND = (-150, -120)  # the favorite slot's price band (the -150 rule; -119..-101 was never the cell)
NCAAB_PLAY_FAV_MIN_P = 0.56         # the weighed read has to be a Lock-type read (56%+)...
NCAAB_PLAY_FAV_PTS = (0.01, 0.05)   # ...and sit 1-5 points over the real price (under 1 lost; the sister's dose)
NCAAB_PLAY_DOG_BAND = (100, 350)    # the dog slot's price band (the owner, 10/17: dogs +100..+350)
NCAAB_PLAY_DOG_GATE = 4.0           # "strict": the dog score the dog slot needs (NCAAB_DOG_GATE - the NBA-style gate, the owner 10/10)
NCAAB_PLAY_DOG_RULE = "dog_read"    # 🐶 11/4, the owner: "more dogs and more units on college basketball ... just wire it
#                                   into the engine" - the dog slot runs on the DOG EXPERT's read: "dog_read" = the dog
#                                   read (ncaab_dog_read - weights + ratings + knowledge) NCAAB_DOG_READ_GATE+ with both
#                                   teams NCAAB_DOG_READ_GAMES+ games in (ncaab_dog_read_ok), NO own-read rule - 298-302
#                                   +16.5% on 600 at the close 2018-25 (train +13.7% 5/5, held +22.5% 3/3, open +11.5%),
#                                   ~75 a season. Selectable: "weights2" = the WEIGHTS-ONLY score (the study angles on top
#                                   of the no-vig price, the ratings' own lean counted at 0, capped ±STUDY_CAP)
#                                   NCAAB_PLAY_DOG_GATE_W+ with NO own-read rule - +13.4% on 345 train (5/5) / +2.3% on 93
#                                   held (1/3); "strict" = the full dog score NCAAB_PLAY_DOG_GATE+ AND the own read over
#                                   the price - +9.2% on 171 train / -9.4% on 33 held. All three: the fades, the band,
#                                   never a trap / fighting, the slot's own judge.
NCAAB_PLAY_DOG_GATE_W = 2.0         # "weights2": the weights-only score the dog slot needs
NCAAB_PLAY_QUIT = (50, -0.05)       # judged at 50 graded A SLOT: ROI under -5% on the units risked = that slot's off
NCAAB_FAV_FADES = ("ncaab_away_fav", "ncaab_eff_fav", "ncaab_top_out_fav")   # the 11/3 favorite fades (a weighed read down)
NCAAB_DOG_FADES = ("rubber_dog", "top_out", "ranked_road")                   # the 11/3 dog fades (+ the early road dog, the skid)


def _own_of(c):
    """The side's own read as a win chance (None without one)."""
    if c.get("edge_own") is None or not c.get("dec"):
        return None
    return (c["edge_own"] + 1) / c["dec"]


def ncaab_play_fired(c):
    """The built college hoops edges that moved THIS side's read up (the card's named reasons; never a gate)."""
    out, odds = [], c.get("odds", 0)
    reb = c.get("reb_gap")
    if odds >= 100:
        if c.get("vs_ranked_road"):
            out.append("home dog vs a top-25 road team in Nov-Dec")
        if reb is not None and reb >= NCAAB_REB_GAP:
            out.append("the glass")
        if (c.get("dog_ctx") or {}).get("opp_won") is False:
            out.append("the favorite lost its last")
    else:
        if c.get("opp_top_out"):
            out.append("their top scorer missed the last game")
        if reb is not None and reb >= NCAAB_REB_GAP:
            out.append("the glass")
        if (c.get("opp_dog_pts") or 0) < 0:
            out.append("the dog's angles run against it")
    return out


def ncaab_dog_fade(c):
    """A college hoops dog carrying one of the 11/3 dog fades (the side's own weighed read says no): the name, or None."""
    if ncaab_early_road_fade(c):
        return "a true road dog in its first 3 games"
    if (c.get("ncaab_skid") or 0) >= NCAAB_SKID:
        return f"a {c['ncaab_skid']}-game skid"
    for k, name in zip(NCAAB_DOG_FADES, ("a rubber-match dog", "its top scorer missed the last game", "a top-25 team as a road dog")):
        if c.get(k):
            return name
    return None


def ncaab_fav_fade(c):
    """A college hoops favorite carrying one of the 11/3 favorite fades: the name, or None."""
    for k, name in zip(NCAAB_FAV_FADES, ("a small favorite away from home in Nov-Dec", "the efficiency read is against it",
                                       "its top scorer missed the last game")):
        if c.get(k):
            return name
    return None


NCAAB_DOG_SLOT_OPEN_FROM = "2026-11-16"   # 🐶 THE DOG SLOT TAKES THE DOGS ITS READ LIKES (the owner, 11/16: "Yes, add all
#   that" + "if any plays need to be added for today, then add them" - the 11/15 ten studies' S5b / S5c open call): from
#   the 11/16 Pacific games the college hoops DOG slot no longer leaves out a read-4+ dog as a 'trap' (sports_dogs'
#   price-band verdict) or as one the engine is 'fighting' (the own read 3+ under the price / the money ran from it) -
#   two rules the dog expert's cell (every read-4+ dog, +16.5% on 600) never had. The left-out dogs on the 11/13 replay
#   rows 2018-26: 103-116, +21.1% on 219 (train +22.8% / held +19.7%, 7 of 8 seasons, placebo 2 of 2,000) vs +8.9% on
#   326 for the kept ones; the slot without the two rules +100.4u on 574u vs +44.3u on 347u. Everything else stays: the
#   read 4+, both teams 4+ games, two a night, 1u / 2u at 6+, never a dog fade, one pick a game, +100..+350, the 11/14
#   home-dog -1, a named reason. The FAVORITE slot keeps both rules. None = the two rules back on (the owner's call).


def ncaab_dog_slot_open(c):
    """True when this side is a college hoops dog from the day the dog slot dropped its trap / fighting rules
    (NCAAB_DOG_SLOT_OPEN_FROM, by the Pacific game day)."""
    return bool(NCAAB_DOG_SLOT_OPEN_FROM and c.get("league") == "ncaab" and (c.get("odds") or 0) >= 100
                and (pt_day(c) or "") >= NCAAB_DOG_SLOT_OPEN_FROM)


def _ncaab_side_ok(c, dog=False):
    """What both slots need: college hoops, the moneyline, not waiting on news, never a trap, never one the own read
    is fighting, a named reason (a built college hoops edge firing counts as one). `dog` = the DOG slot's check: from
    NCAAB_DOG_SLOT_OPEN_FROM the trap / fighting rules don't apply to it (the dog read decides)."""
    open_ = dog and ncaab_dog_slot_open(c)
    if c.get("league") != "ncaab" or c.get("market") != "ml" or (c.get("trap") and not open_) or c.get("waiting"):
        return False
    if c.get("p_market") is None or not c.get("dec"):
        return False
    if not open_:
        try:
            if fighting(c):
                return False
        except (KeyError, TypeError):
            return False
    return bool(c.get("reasons")) or bool(ncaab_play_fired(c))


def ncaab_play_fav(c):
    """(1) THE FAVORITE SLOT's read -> (read, edge per dollar), or None when the side isn't it."""
    if not _ncaab_side_ok(c) or not NCAAB_PLAY_FAV_BAND[0] <= c.get("odds", 0) <= NCAAB_PLAY_FAV_BAND[1]:
        return None
    if ncaab_early_lock(c) == "none" or ncaab_fav_fade(c):
        return None
    own = _own_of(c)
    if own is None or c["edge_own"] <= 0:                    # the own read over the price (the Lock rule, own_beats)
        return None
    wp = c["w_p"] if c.get("w_p") is not None else own
    pts = wp - 1 / c["dec"]
    if wp < NCAAB_PLAY_FAV_MIN_P or not NCAAB_PLAY_FAV_PTS[0] <= pts <= NCAAB_PLAY_FAV_PTS[1]:
        return None
    return round(wp, 4), round(wp * c["dec"] - 1, 4)


def ncaab_play_dog(c):
    """(2) THE DOG SLOT's read -> (read, edge per dollar, dog score), or None when the side isn't it."""
    if not _ncaab_side_ok(c, dog=True) or not NCAAB_PLAY_DOG_BAND[0] <= c.get("odds", 0) <= NCAAB_PLAY_DOG_BAND[1]:
        return None
    if ncaab_dog_fade(c):
        return None
    if NCAAB_PLAY_DOG_RULE == "dog_read":                    # 🐶 the dog expert's read (11/4): weights + ratings +
        try:                                                 # knowledge at the gate, both teams 4+ games, no own-read rule
            if min(c.get("games_in") or 0, c.get("opp_games_in") or 0) < NCAAB_DOG_READ_GAMES or not ncaab_dog_read_ok(c):
                return None
        except Exception:                                    # noqa: BLE001 - no read = not the dog
            return None
        sc = c["dog_read"]
        read = min(0.95, c["p_market"] + sc / 100)
        edge = read * c["dec"] - 1
        if edge <= 0:
            return None
        return round(read, 4), round(edge, 4), sc
    if NCAAB_PLAY_DOG_RULE == "strict" and (c.get("edge_own") is None or c["edge_own"] <= 0):
        return None                                          # (the own read over the price - the 10/23 plan's dog rule)
    try:
        sc = round(dog_score(c), 2)
    except Exception:                                        # noqa: BLE001 - no score = not the dog
        return None
    if NCAAB_PLAY_DOG_RULE == "weights2":                      # the weights-only score: the angles alone, the own lean at 0
        own = _own_of(c)
        base = ((own if own is not None else c["p_market"]) - c["p_market"]) * 100
        if base > OWN_CAP:
            base = 0.0 if c.get("league") in OWN_TRAP else OWN_CAP
        sc = round(max(-STUDY_CAP, min(STUDY_CAP, sc - base)), 2)
        if sc < NCAAB_PLAY_DOG_GATE_W:
            return None
    elif sc < NCAAB_PLAY_DOG_GATE:
        return None
    read = min(0.95, c["p_market"] + sc / 100)
    edge = read * c["dec"] - 1
    if edge <= 0:
        return None
    return round(read, 4), round(edge, 4), sc


def _ncaab_eff_gap(c):
    """The efficiency read's gap over the no-vig price (the dog slot's tie-break - the bigger gap first); 0 without one."""
    read, _ = ncaab_gap_read(c)
    if read is None or c.get("p_market") is None:
        return 0.0
    return round(read - c["p_market"], 4)


def ncaab_play_plays(cands, avoid, slots=NCAAB_PLAY_SLOTS, room=None):
    """🏀 The college hoops unit plays: the favorite slot's best edge (one), then the dog slot's best dog reads - the
    highest read first, a tie to the bigger efficiency gap, up to `room["dog"]` (NCAAB_PLAY_SLOT_MAX: two a night) -
    one per game, never a game in `avoid`, the favorite first (post_board passes each slot's room left today and
    checks each slot's quit rule). The chosen leg carries its read (ncaab_read / ncaab_edge / ncaab_score / ncaab_slot
    / ncaab_fired)."""
    room = dict(NCAAB_PLAY_SLOT_MAX) if room is None else room
    out, seen = [], set(avoid)
    if "fav" in slots and room.get("fav", 0) > 0:
        pool = []
        for c in cands:
            x = ncaab_play_fav(c)
            if x is not None and c["game_id"] not in seen:
                pool.append((x[1], x[0], c))
        if pool:
            edge, read, c = max(pool, key=lambda t: t[0])
            c.update(ncaab_read=read, ncaab_edge=edge, ncaab_score=None, ncaab_slot="fav", ncaab_fired=ncaab_play_fired(c))
            seen.add(c["game_id"])
            out.append(c)
    if "dog" in slots and room.get("dog", 0) > 0:
        pool = []
        for c in cands:
            x = ncaab_play_dog(c)
            if x is not None and c["game_id"] not in seen:
                pool.append((x[2], _ncaab_eff_gap(c), x[1], x[0], c))
        n = 0
        for sc, _gap, edge, read, c in sorted(pool, key=lambda t: (-t[0], -t[1], -t[2])):
            if n >= room["dog"]:
                break
            if c["game_id"] in seen:
                continue                                     # (one pick a game - the best read in it)
            c.update(ncaab_read=read, ncaab_edge=edge, ncaab_score=sc, ncaab_slot="dog", ncaab_fired=ncaab_play_fired(c))
            seen.add(c["game_id"])
            out.append(c)
            n += 1
    return out


TWIN_OFF_FROM = "2026-11-19"   # 🚫 11/18, the owner on Charleston So +114 posted twice (the 🔍 gap play 2u + the dog slot
#   2u, same dog): "There's a duplicate play." From the 11/19 games one side of a game gets ONE play - the gap play and the
#   dog slot never both post the same dog (the first to post keeps it; the slot moves on to its next dog). None = twins back.


def ncaab_twin(a, b):
    """True when `a` and `b` are the 🔍 college hoops gap play and the college hoops dog slot play on the SAME dog (the
    same game, the same side): the one game a day may carry both - each with its units (the owner, 10/4: "Jaguars can
    be both"; 11/4). Anything else on a game we're already on is a second pick."""
    if TWIN_OFF_FROM and max(a.get("date") or "", b.get("date") or "") >= TWIN_OFF_FROM:
        return False                                      # (11/18: one play a side - never the same bet twice)
    la, lb = (a.get("legs") or [{}])[0], (b.get("legs") or [{}])[0]
    if la.get("league") != "ncaab" or lb.get("league") != "ncaab":
        return False
    if la.get("game_id") != lb.get("game_id") or la.get("side") != lb.get("side"):
        return False
    tags = {("gap" if p.get("gap") is not None else "dog" if (p.get("ncaab_play") or {}).get("slot") == "dog" else None)
            for p in (a, b)}
    return tags == {"gap", "dog"}


def ncaab_play_units(pk):
    """A college hoops slot play's units: the favorite slot NCAAB_PLAY_UNITS (½u); the dog slot NCAAB_PLAY_DOG_UNITS (1u),
    NCAAB_PLAY_DOG_UNITS_2U (2u) at a dog read of NCAAB_DOG_READ_2U+ (the owner, 11/4: "more units on college
    basketball" - the s7 ladder, never 3u). The read is the one the pick posted with (ncaab_play.dog_read, else the leg's)."""
    t = pk.get("ncaab_play") or {}
    if t.get("slot") != "dog":
        return NCAAB_PLAY_UNITS
    leg = (pk.get("legs") or [{}])[0]
    r = t.get("dog_read") if t.get("dog_read") is not None else leg.get("dog_read")
    if t.get("road3"):
        return NCAAB_ROAD_DOG_UNITS_1117                     # 🐶 (11/17: a true road dog in the slot at a read of 3 - ½u,
        #                                                      STAMPED on the pick when it posts - post_board)
    two_at = t.get("two_at") or NCAAB_DOG_READ_2U           # (11/17 sizing: the read that earns 2u is STAMPED on the pick
    #                                                         when it posts - a play posted before the stamp keeps 6+)
    return NCAAB_PLAY_DOG_UNITS_2U if (r or 0) >= two_at else NCAAB_PLAY_DOG_UNITS


SIZE_1117_FROM = "2026-11-17"       # 💰 THE 11/17 SIZING STUDY (the owner, 11/16: "The half a units is just retarded ... that
NCAAB_SLOT_2U_READ_1117 = 5         # basketball today pick was a lock. We should have had 3 units on that ... I feel like we
#                                     could do better with the sizing"; results/studies/sizing_1117/, SPORTS_FINDINGS "11/17
#                                     - SIZING"): ONE size earned it - THE COLLEGE HOOPS DOG SLOT IS 2u AT A DOG READ OF 5+
#                                     (was 6+) for a slot dog posted for a game on / after SIZE_1117_FROM (None = 6+ again).
#                                     The slot as live (the 11/16 open slot + the 11/14 home-dog -1) on the 2018-26 rows: the
#                                     read-5 dogs 26-19, 57.8% against 42.8% needed, +35.6% (train +35.3% / held 14-11
#                                     +35.9%, 7 of 8 seasons) - the 6+ band's twin (+32.9%; a random 45 of the 6+ plays did
#                                     as badly 1,159 of 2,000 times), not the read-4 band's (+10.3%, train +3.8%; a random
#                                     45 of the read-4 plays did as well 106 of 2,000). Read 5+ together 85-68 +33.7% (train
#                                     +36.9% / held +28.2%, 8 of 8 seasons, a random 153 slot plays as good 71 of 2,000).
#                                     The slot: +109.7u on 482u (worst stretch -9.2u) -> +125.8u on 527u (-9.4u), every
#                                     season up or level but 2019 (-1.0u). NOT earned: the read-4 band at 2u (train +3.8%),
#                                     3u at 6+ (the held-out low end sizes it 1.1u), the gap play at 5+ (no dose by the
#                                     read in the gap's pool). A posted play keeps its units - the read that earns 2u is
#                                     stamped on the pick at the post (ncaab_play.two_at).


DOGS_1217_FROM = "2026-12-18"       # 🐶 12/17 FABLE - THE 2u DOGS (the owner, 12/17: "our 2-unit plays are just fucking getting
NCAAB_NO_2U_READ = 99               # killed ... it grades these best picks or great picks with 2 units, and then we get smoked
#                                     on the 2-unit plays, and then like the 1-unit fucking plays hit ... figure out what we're
#                                     doing wrong and how we can improve these reads on these underdogs"; results/studies/
#                                     dogs_1217/, SPORTS_FINDINGS "12/17 - THE 2u DOGS"): THE COLLEGE HOOPS DOG READ EARNS NO
#                                     2u - A SLOT DOG AT A READ OF 5+ AND A 🔍 HOOPS GAP PLAY AT 6+ ARE 1u for a game on /
#                                     after DOGS_1217_FROM (None = the 11/17 / 11/4 sizes again - the owner's call). The 2u
#                                     tier as a whole is NOT the leak (live since 10/25 16-14, +11.5u on 61u; hockey's 2u
#                                     11-7, +12.0u; the replay's 2u tier without college hoops 168-136, +21.8%, both halves
#                                     and this season) - the hoops half of it is: live the slot / gap plays at a read of 5+
#                                     2-7, -7.2u while the read-3 / read-4 ones went 14-6, +10.4u (Fisher 2.3%). The size
#                                     stood on a DOSE - "a read of 5+ wins more against its price than a read of 4" - found
#                                     on 45 plays (26-19). On the board today's code builds (R3, 2023-10 -> 12/15, the slot
#                                     as live): read 4 43-39, +12.6 points of win chance over the no-vig close; read 5+
#                                     33-34, +9.1 - the dose before this season +5.7 points (z +0.6, a random draw of read-4
#                                     plays as good 105 of 2,000 - at the line), THIS SEASON, the only stretch nothing was
#                                     fit on, -47 points (read 4 10-2, read 5+ 5-10, z -2.5), everything together -3.5
#                                     (z -0.4, a random draw of read-4 plays as good as the 5+ ones 1,681 of 2,000), 5+
#                                     better than 4 in 2 of 4 seasons; a quarter of Kelly on the low end of the 5+ band's win
#                                     rate is 1.0u at one standard error and 0 at 1.5 (read 4: 2.7u / 1.6u). The read is a
#                                     GATE that works (every slot play 105-102, +21.6%, 4 of 4 seasons), not a ladder: one
#                                     bet, one size. The slot at 1u flat: +12.5u a year for a worst stretch of -9.8u against
#                                     today's +16.5u / -12.8u - the 4u a year is 67 more units bet at the same edge (more
#                                     money by betting more, not a better bet - the owner's 11/17 rule for a size). A posted
#                                     pick keeps its units (the slot's stamp ncaab_play.two_at; the gap play by its date).
#                                     THE JUDGE: the live read-5+ slot / gap plays from 11/17 on, read at 40 graded - winning
#                                     more against their closing prices than the read-4 plays over the same stretch = the
#                                     five checks for 2u again; the Monday review reads it off picks.json. NOT WIRED, THE
#                                     OWNER'S OPTION: every slot dog at a read of 4+ at 2u (+23.4u a year on the replay,
#                                     worst stretch -17.6u, x1.38 - but its later half is 10-12 before this season's 10-2).


def dogs_1217(day):
    """🐶 (12/17) is this Pacific game day on / after DOGS_1217_FROM - the college hoops dog read earns no 2u from it?"""
    return bool(DOGS_1217_FROM and (day or "") >= DOGS_1217_FROM)


def ncaab_slot_2u_read(day):
    """The dog read at which a college hoops DOG SLOT play is 2u, by the pick's Pacific game day: NCAAB_NO_2U_READ (99 -
    no read earns 2u, every slot dog at 4+ is 1u) from DOGS_1217_FROM (12/17 FABLE - THE 2u DOGS), NCAAB_SLOT_2U_READ_1117
    (5) from SIZE_1117_FROM, NCAAB_DOG_READ_2U (6) before / with the switches off. STAMPED on the pick at the post
    (ncaab_play.two_at), so a posted play keeps its units."""
    if dogs_1217(day):
        return NCAAB_NO_2U_READ
    return NCAAB_SLOT_2U_READ_1117 if SIZE_1117_FROM and (day or "") >= SIZE_1117_FROM else NCAAB_DOG_READ_2U


def ncaab_play_record(picks, slot=None):
    """A slot's (or both slots') record -> {"won", "lost", "units" (net), "risked"} over its graded plays."""
    w = l_ = 0
    net = risked = 0.0
    for p in picks:
        t = p.get("ncaab_play")
        if not t or p.get("status") not in ("won", "lost") or not p.get("legs"):
            continue
        if slot and t.get("slot") != slot:
            continue
        u = units_for(p) or 0
        if not u:
            continue
        risked += u
        if p["status"] == "won":
            w += 1
            net += u * (_dec(p["legs"][0]["odds"]) - 1)
        else:
            l_ += 1
            net -= u
    return {"won": w, "lost": l_, "units": round(net, 2), "risked": round(risked, 2)}


def ncaab_play_quit(picks, slot):
    """A slot's judge: NCAAB_PLAY_QUIT[0]+ graded and the ROI on the units risked under NCAAB_PLAY_QUIT[1] = no more posts."""
    r = ncaab_play_record(picks, slot)
    n = r["won"] + r["lost"]
    return n >= NCAAB_PLAY_QUIT[0] and r["risked"] > 0 and r["units"] / r["risked"] < NCAAB_PLAY_QUIT[1]


def ncaab_play_room(picks, iso):
    """{slot: how many more may post today} - the switch on, the slot's judge not tripped, its cap (NCAAB_PLAY_SLOT_MAX:
    one favorite, two dogs) not reached by today's posts. A slot with no room is left out."""
    if not NCAAB_PLAY_ON or iso < NCAAB_PLAY_FROM:
        return {}
    up = [(p.get("ncaab_play") or {}).get("slot") for p in picks if p["date"] == iso and p["status"] != "waiting" and p.get("ncaab_play")]
    out = {}
    for s in NCAAB_PLAY_SLOTS:
        left = NCAAB_PLAY_SLOT_MAX.get(s, 1) - up.count(s)
        if left > 0 and not ncaab_play_quit(picks, s):
            out[s] = left
    return out


def ncaab_play_slots_open(picks, iso):
    """The slots that may still post today (ncaab_play_room with room left), in NCAAB_PLAY_SLOTS order."""
    return tuple(ncaab_play_room(picks, iso))


NCAAB_DOG_RATING_PTS = (2, 2, -2)   # 🐶🏀 THE COLLEGE HOOPS DOG READ (11/4 DOG EXPERT s6 - the owner: "more dogs ... more
NCAAB_DOG_RATING_GAP = 0.15         # units on college basketball"): ONE score that adds up everything the engine knows
NCAAB_DOG_RATING_AGAINST = 0.05     # about a college hoops dog - its study WEIGHTS (dog_spots, capped STUDY_CAP), the
NCAAB_DOG_FACTS = {                 # RATINGS (the efficiency read backing the dog +2, +2 more at a 15-point gap, the
    "def_first_vs_bad_off": 2,      # ratings 5+ points against it -2) and the KNOWLEDGE (A) facts not already in the
    "whole_vs_2out": 1,             # weights (a defense-first dog vs a bottom-third offense +2 - +14% on 313, held 3/3;
    "offense_first_late": -1,       # a whole team vs 2+ regulars out across +1; the Jan-Mar offense-first / transfer-
    "transfer_heavy_late": -1,      # heavy / first-year-coach dog -1 each - the (A) s7 dog view's bad facts). Points set
    "new_coach_late": -1,           # by hand from the studies, never fit; the gate chosen on train. ANY name in this
    # 11/4 FABLE EXPERT KNOWLEDGE (results/studies/cbb_expert_1104/ - the facts NOT already in dog_spots; the star's 2nd
    # game back / the road-cold dog / the top scorer out 5+ ARE weights there, never rows here - one factor, once):
    "opp_star_back": 1,             # the opponent's top scorer in his 2nd game back: the side across ATS +15.9% on 240
    #                                 (5 of 5 seasons up), the dog across +10.8% on 72, the favorite across +20.8% on 40
    "upset_winner": 1,              # won its last game as a +150 dog over a top-25 team, a dog again: +26.7% on 117 at
    #                                 +100..+200 (3 of 5 train, 3 of 3 held, the open +22.1%); the controls say it's the upset
    "cold_shoot_late": -1,          # eFG% last 5 at least 4 under its season, Jan-Mar: -15.5% on 818 (4 of 5 down, open -12.7%)
    "hot_deep_road": -1,            # 3P-hot (2P not up = 3P luck) on the road: -25.0% on 318 (4 of 5 down, the open -26.0%)
}                                   # table that a knowledge read (sports_ncaab_knowledge.read, or a mark on the side)
NCAAB_DOG_READ_GATE = 4             # sets true counts - a sister session adds a fact by adding a row here.
NCAAB_DOG_READ_GAMES = 4            # 2018-25 at the close: read 4+ with both teams 4+ games 298-302 +16.5% on 600 (train
#                                     +13.7% 5/5 up, held +22.5% 3/3 up, the OPEN +11.5%, z 3.4; EVERY season 2018-25
#                                     up), ~75 a season; 3+ +16.7% on 934 (5/5, 3/3, open +13.2%); 5+ +23.7% on 194;
#                                     the best read a night +15.5% on 376 (held +25.8% 3/3), the top two +16.3% on 520.
#                                     vs the weights-only score 2+ (the unit test's dog slot replay) +3.2% on 4,207 /
#                                     the strict own-read version +8.7% on 1,209: the ratings and the knowledge are what
#                                     separate (weights 2+ AND backed +12.1% on 466; weights 2+ NOT backed +2.1%). By
#                                     band +100..+150 +14.4% / +151..+250 +26.9% / +251..+350 +3.0% on 25; home +12.5% /
#                                     road +18.6%; 8 of 8 seasons. No 2u tier (read 4-6 +14.3%, 6+ +24.4% on 132, the
#                                     open shrinks it to +10.8%) - 1u flat. Caveat: the ratings points were set after
#                                     the S1/S3 cuts on all seasons; the weights and the (A) facts came from the sister
#                                     studies' train-chosen builds; the open and 8-of-8 are the honest checks.


NCAAB_DOG_READ_2U = 6               # 💰 THE LADDER (11/4 s7 - the owner: "3 units on college football and it smacked ... we
NCAAB_GAP_UNITS_2U = 2.0            # need to be doing this with college basketball"): sized by the DOG READ, not the gap.
#                                     The gap dose FLIPS: 15-20 +28.2% train / -13.5% held, 20+ +18.3% / +68.6%, 20+
#                                     better than 15-20 in 1 of 5 train seasons (3 of 8 in all) - no honest ladder on the
#                                     gap. The READ's dose holds in both halves: read 6+ +24.3% train / +25.2% held vs 4-6
#                                     +10.9% / +21.4% (6+ better in 4 of 8 seasons - a weak dose, so 2u, never 3u: 8+ is
#                                     14 rows). A 🔍 college hoops play whose dog read is 6+ is 2u (train +24.4% vs +24.1%
#                                     flat, held +22.0% vs +18.8%, the open +2.0% vs -0.2% - never worse), else 1u; the
#                                     dog slot the same way (1u / 2u at 6+: +15.4% / +23.3% vs +13.7% / +22.5% flat).


def gap_units(pk):
    """🔍 the gap play's units: college football flat GAP_UNITS; college hoops GAP_UNITS, NCAAB_GAP_UNITS_2U when the
    leg's dog read is NCAAB_DOG_READ_2U+ (the s7 ladder - sized by the whole read, never by the gap alone) - for a pick
    dated before DOGS_1217_FROM; from it the hoops gap play is GAP_UNITS flat (12/17 FABLE: the read's dose is not there)."""
    leg = (pk.get("legs") or [{}])[0]
    if leg.get("league") == "ncaab" and (leg.get("dog_read") or 0) >= NCAAB_DOG_READ_2U:
        if dogs_1217(pk.get("date")):                        # 🐶 12/17 FABLE - THE 2u DOGS: the hoops dog read earns no 2u
            return GAP_UNITS                                 # for a pick dated 12/18 on (a pick dated before keeps its 2u)
        return NCAAB_GAP_UNITS_2U
    return GAP_UNITS


def ncaab_dog_facts(c, facts=None):
    """{name: True} - the NCAAB_DOG_FACTS names that hold for this college hoops dog: from the marks on the side
    (def_first / opp_off_low / off_first / roster_tin + roster_cut / ncaab_new_coach, sports.mark_ncaab_*) and, generically,
    any NCAAB_DOG_FACTS name a knowledge read (`facts`, e.g. sports_ncaab_knowledge.read's dict) sets true."""
    import sports_ncaab_knowledge as nk
    late = nk.month_of(str(c.get("start") or "")) in ("01", "02", "03")
    out = {}
    if c.get("def_first") and c.get("opp_off_low"):
        out["def_first_vs_bad_off"] = True
    if c.get("off_first") and late:
        out["offense_first_late"] = True
    cut = c.get("roster_cut")
    if late and c.get("roster_tin") is not None and cut and c["roster_tin"] >= cut[0]:
        out["transfer_heavy_late"] = True
    if c.get("ncaab_new_coach") and late:
        out["new_coach_late"] = True
    for name in NCAAB_DOG_FACTS:
        if (facts or {}).get(name) or c.get(name):
            out[name] = True
    return out


def ncaab_dog_read(c, facts=None):
    """The college hoops dog read: the study weights (dog_spots, capped) + the ratings points + the knowledge facts'
    points. Sets c['dog_read'] and c['dog_read_parts']; None when the side is not a college hoops dog."""
    if c.get("league") != "ncaab" or c.get("market") != "ml" or not DOG_MIN <= c.get("odds", 0) <= DAILY_DOG_MAX:
        return None
    w = max(-STUDY_CAP, min(STUDY_CAP, round(dog_spots(c), 2)))
    r = 0
    read, backed = ncaab_gap_read(c)
    if read is not None and c.get("p_market") is not None:
        gap = read - c["p_market"]
        if backed:
            r += NCAAB_DOG_RATING_PTS[0] + (NCAAB_DOG_RATING_PTS[1] if gap >= NCAAB_DOG_RATING_GAP else 0)
        elif gap <= -NCAAB_DOG_RATING_AGAINST:
            r += NCAAB_DOG_RATING_PTS[2]
    held = ncaab_dog_facts(c, facts)
    k = sum(NCAAB_DOG_FACTS[n] for n in held)
    h = NCAAB_HOME_DOG_READ_PTS if ncaab_home_dog_short(c, read) else 0
    c["dog_read"] = round(w + r + k + h, 2)
    c["dog_read_parts"] = {"weights": w, "ratings": r, "knowledge": k, "facts": sorted(held),
                           "games_ok": min(c.get("games_in") or 0, c.get("opp_games_in") or 0) >= NCAAB_DOG_READ_GAMES}
    if h:
        c["dog_read_parts"]["home"] = h                      # (11/14: the home dog without the 15-point gap)
    return c["dog_read"]


NCAAB_HOME_DOG_FROM = "2026-11-14"   # 🏠 11/14 COLLEGE HOOPS PROFIT STUDIES (results/studies/cbb_profit_1114/ s1 / s1b /
NCAAB_HOME_DOG_READ_PTS = -1         # s1c; SPORTS_FINDINGS "11/14 - COLLEGE HOOPS PROFIT STUDIES"): THE HOME DOG IN THE
#                                      DOG SLOT. The slot on today's code, replayed 2018-26 at the close (the slot rebuilt
#                                      on the 11/13 funnel rows - 192 of its 195 real picks + 97 gap-play twins): 146-145,
#                                      +9.3% flat / +12.8% on its units (train +6.7%, held +23.5%). Its one leak that holds
#                                      in both halves: a HOME dog (a true home floor) WITHOUT the gap play's 15-point
#                                      efficiency gap - posted 43-53, -5.7% (train -6.3% / held -2.7%; at a read of 4-5
#                                      40-51, -7.3%: -6.8% / -10.4%); it won 46.2% against 44.7% priced while its read said
#                                      48.7% - the efficiency read's home edge (the 11/12 deep program: a college home dog
#                                      reads ~9 points over a close that is right) carries it over the gate. Everything
#                                      else the slot posts: 103-92, +16.6% (train +13.1% / held +37.0%, 7 of 8 seasons up);
#                                      a random cut of the same size did as badly 109 of 2,000 times. A WEIGHT on the dog
#                                      read, never a block: -1 on a home dog the ratings don't back by 15+ points, so a
#                                      read of 4-5 falls under the gate and a 5+ read still posts (1u - 2u at 6+ needs 7);
#                                      a home dog with the 15-point gap (the gap play's twin, +17.8%) and road / neutral
#                                      dogs are untouched. From the 11/14 Pacific game day (a cut of a losing cell).


def ncaab_home_dog_short(c, read=None):
    """🏠 (11/14) a college hoops moneyline dog on its own floor (not neutral) whose efficiency read is NOT NCAAB_GAP_MIN+
    points over the no-vig price, from NCAAB_HOME_DOG_FROM - its dog read takes NCAAB_HOME_DOG_READ_PTS."""
    if not NCAAB_HOME_DOG_FROM or c.get("league") != "ncaab" or not c.get("home") or c.get("neutral"):
        return False
    if (pt_day(c) or "") < NCAAB_HOME_DOG_FROM:
        return False
    if read is None:
        read, _ = ncaab_gap_read(c)
    return not (read is not None and c.get("p_market") is not None and read - c["p_market"] >= NCAAB_GAP_MIN - 1e-9)


NCAAB_ROAD_DOG_GATE_1117 = 3         # 🐶 11/17 FABLE - THE UNDERDOG EDGE (results/studies/dogs_1117/s5_cbb.py): THE COLLEGE
NCAAB_ROAD_DOG_UNITS_1117 = 0.5      # HOOPS DOG SLOT TAKES A TRUE ROAD DOG AT A DOG READ OF 3 (home / neutral stay 4), ½u,
#                                      for a game on / after DOGS_1117_FROM (None = the gate is 4 everywhere again). The
#                                      read is the whole weighed read (weights + ratings + knowledge) - this moves where
#                                      its bar sits for one venue, never a new trigger: the 11/14 study found the read
#                                      runs HIGH on a home floor (the home dog reads 1 less since); this is the other
#                                      side of the same finding - on the road the read is honest a point sooner. The
#                                      2018-26 rows (the slot as live: the 11/16 open slot, the home-dog -1 in), every
#                                      true road dog at a read of 3, both teams 4+ games, the read clears the price:
#                                      85-82, 50.9% against 41.9% needed, +21.1% (train 2018-22 +17.9% / held 2023-26
#                                      +24.9%, 6 of 8 seasons, a point worse than the close +18.2%; a random 167 road
#                                      dogs did as well 4 of 2,000 times) - the home dog at a read of 3 -0.6%, neutral
#                                      +4.8% (train -13.3%). In the slot (two a night, the read-4+ dogs first): 122
#                                      added plays, 63-59 +23.0% (train +19.5% / held +27.4%, 6 of 8 seasons; placebo 8
#                                      of 2,000 against road dogs), about 15 a season; the slot +125.8u on 527u ->
#                                      +139.8u on 588u at ½u, the worst stretch -9.4u -> -10.5u. HALF A UNIT: the added
#                                      plays are no better than the slot's others (a random set of slot plays is as good
#                                      738 of 2,000 times), the read's weights were fit with these seasons seen, and the
#                                      held half proves 0.4u at its 5% end. HONEST: 2018 was 3-5 / -49% (8 plays) and
#                                      2024 -1%; the non-conference ones 8-16 (24 plays - a watch, not a cut). Tracker:
#                                      sports_leads.ROAD_DOG_READ_3_TAG, judged at 40 - under -5% = the gate goes back.


def ncaab_road_dog(c):
    """🐶 (11/17) a college hoops moneyline dog on a TRUE road floor (not home, not a neutral site) for a game on / after
    DOGS_1117_FROM - the dog slot's gate for it is NCAAB_ROAD_DOG_GATE_1117."""
    if not DOGS_1117_FROM or c.get("league") != "ncaab" or c.get("market", "ml") != "ml" or (c.get("odds") or 0) < DOG_MIN:
        return False
    if c.get("home") or c.get("side") == "home" or c.get("neutral"):
        return False
    if not (c.get("home") is False or c.get("side") == "away"):
        return False                                         # (no venue on the side = not known to be a road dog)
    return (pt_day(c) or "") >= DOGS_1117_FROM


def ncaab_road3(c):
    """🐶 (11/17) a college hoops dog that is in the slot ONLY on the road gate: a true road dog (ncaab_road_dog) whose
    dog read sits at NCAAB_ROAD_DOG_GATE_1117 but under NCAAB_DOG_READ_GATE - the slot's ½u play."""
    r = c.get("dog_read")
    return bool(r is not None and NCAAB_ROAD_DOG_GATE_1117 <= r < NCAAB_DOG_READ_GATE and ncaab_road_dog(c))


def ncaab_dog_read_gate(c):
    """The dog read a college hoops dog needs for the dog slot: NCAAB_DOG_READ_GATE (4); a true road dog from the 11/17
    games NCAAB_ROAD_DOG_GATE_1117 (3)."""
    return NCAAB_ROAD_DOG_GATE_1117 if ncaab_road_dog(c) else NCAAB_DOG_READ_GATE


def ncaab_dog_read_ok(c):
    """The dog read clears its gate (ncaab_dog_read_gate: NCAAB_DOG_READ_GATE, 3 for a true road dog from 11/17) with both
    teams NCAAB_DOG_READ_GAMES+ games in - the college hoops dog slot's gate (NCAAB_PLAY_DOG_RULE "dog_read", the best
    read on the night first, up to two a night)."""
    r = c.get("dog_read") if c.get("dog_read") is not None else ncaab_dog_read(c)
    return r is not None and r >= ncaab_dog_read_gate(c) and bool((c.get("dog_read_parts") or {}).get("games_ok"))


def mark_ncaab_dog_read(cands):
    """The dog read on every college hoops dog side (after the marks and the efficiency read are on the sides); a read
    at the gate puts the fact on the card as a reason."""
    for c in cands:
        try:
            r = ncaab_dog_read(c)
        except Exception as e:                               # noqa: BLE001 - no read = no score, never a blocked board
            print(f"cbb dog read failed: {str(e)[:80]}")
            continue
        if r is None or not ncaab_dog_read_ok(c):
            continue
        parts = c["dog_read_parts"]
        bits = []
        if parts["ratings"] >= NCAAB_DOG_RATING_PTS[0]:
            bits.append("our efficiency ratings have them the better team on this floor")
        if parts["weights"] >= 2:
            bits.append(f"the study angles add {parts['weights']:g} points")
        if "def_first_vs_bad_off" in parts["facts"]:
            bits.append("a defense-first team against a bottom-third offense")
        tail = "dogs reading 4+ beat their price every season 2018-25" if r >= NCAAB_DOG_READ_GATE else \
            "road dogs reading 3 beat their price in 6 of 8 seasons 2018-25"   # (🐶 11/17: the road dog's gate of 3)
        c["reasons"] = c["reasons"] + [f"the dog read is {r:g} ({', '.join(bits) or 'the whole picture'}) - {tail}"]


LEAN_WINNER_OWN = 0.55
CONF_LEAN_P = 0.55       # the owner, 10/1: "we can put money on leans we're confident about - it might not be a lock, but
CONF_LEAN_UNITS = 0.5    # we're comfortable enough to put money on it" (both leans won today). ½u on a lean the engine has
#                          winning 55%+ (its weighed read for hockey favorites), its own read beating the real price,
#                          never past -150, never one its read is fighting. Graded in the bankroll like any unit play.


def lean_units(c):
    """A lean we like is sized like every other pick - by how far its read beats the price (quarter-Kelly, ½u up;
    the owner, 10/1: "why does a lean have to be a half a unit? It depends on the lean")."""
    return max(CONF_LEAN_UNITS, kelly_units(read_of(c), c.get("odds") or -110))


def confident_lean(c):
    """A lean we like enough for ½ unit."""
    if c.get("market") not in ("ml", "spread") or c.get("odds", -999) < MAX_FAV or c.get("trap") or fighting(c) \
            or hockey_fav_bad(c) or nhl_pricey(c):
        return False
    p = min(c["p"], c["w_p"]) if c.get("w_p") is not None else c["p"]
    if p < CONF_LEAN_P:
        return False
    if c.get("edge_own") is None or c.get("p_market") is None:
        return False
    own = c["w_p"] if c.get("w_p") is not None else (c["edge_own"] + 1) / c["dec"]
    return own * c["dec"] > 1                                # (the owner, 10/1: "Steelers -148 at ½u - don't we lose
    #                                                          money in the long run?" Units only when the read beats
    #                                                          the REAL price we pay, never just the no-vig line)


# 📌 A LEAN STAYS PUT (the owner, 10/5: the Falcons +1.5 lean the night before turned into the Saints -1.5 lean at 8 AM
# because the Falcons moved +105 -> even on a game the engine called a coin flip all day - "the engine looks stupid").
# The first time the engine names a lean side on a game (the night-before preview, the pre-board check, the board), it's
# remembered; later it only switches sides if the engine's OWN read of that side drops LEAN_FLIP or more (a real change -
# a QB ruled out), never on a price tick.
LEAN_SIDES_PATH = os.path.join(sd.DATA, "lean_sides.json")
LEAN_FLIP = 0.03


def _lean_mem():
    try:
        with open(LEAN_SIDES_PATH) as f:
            return json.load(f)
    except Exception:                                        # noqa: BLE001
        return {}


def stick(c, pool):
    """The lean for c's game: the side remembered from earlier unless the engine's own read of it fell LEAN_FLIP+ (then
    the new side, remembered from here). pool = the game's other eligible candidates."""
    if not c.get("game_id") or not c.get("side"):
        return c
    mem = _lean_mem()
    gid, was = c["game_id"], mem.get(c["game_id"])
    out = c
    if was and was.get("side") != c["side"]:
        same = [x for x in pool if x.get("game_id") == gid and x.get("side") == was["side"]]
        same.sort(key=lambda x: (x.get("market") != was.get("market"), -(read_of(x) or 0)))
        if same and (read_of(same[0]) or 0) >= (was.get("own") or 0) - LEAN_FLIP:
            out = same[0]                                    # held: the read didn't really move
    if not was or was.get("side") != out["side"]:
        mem[gid] = {"side": out["side"], "market": out.get("market"), "team": out.get("team"),
                    "own": round(read_of(out) or 0, 4), "start": out.get("start") or ""}
        cut = (datetime.now(timezone.utc) - timedelta(days=4)).strftime("%Y-%m-%d")
        mem = {k: v for k, v in mem.items() if (v.get("start") or "9") >= cut}
        try:
            os.makedirs(os.path.dirname(LEAN_SIDES_PATH), exist_ok=True)
            with open(LEAN_SIDES_PATH, "w") as f:
                json.dump(mem, f, indent=1, sort_keys=True)
        except Exception as e:                               # noqa: BLE001 - never blocks the board
            print(f"lean memory not saved: {str(e)[:80]}")
    return out


LEAN_NCAAF_FAV_BAND = (-150, -130)   # the owner, 10/10 (Arkansas St -142 lost 56-49 to the dog): no college favorite
#                                      lean at -150..-130 - the 10/10 study: those leans -6.6% (2023-24) / -24.1% (2025-26),
#                                      red both halves; -129..-101 favorite leans and 2%+ own-read dogs stand. A lead (29
#                                      blind leans), no units involved.


LEAN_NHL_FAV_BAND = (-150, -130)   # 🏒 THE 10/28 HOCKEY AUDIT (the owner: "our hockey picks are ass - below 50%"): no hockey
#                                    favorite lean at -150..-130 either. The 10/27 funnel dump re-read with the fixed hockey read
#                                    (every lean the board posted, 1,097 board days 2023-26 + live): hockey leans at -150..-130
#                                    191-185, -12.5% at the close, down 4 of 4 seasons (z -2.8) - the worst cell in the whole hockey
#                                    replay; -129..-101 hockey favorite leans 288-234 +2.1% (3 of 4 up) stand. Live: 5-8 vs 9-8.
#                                    The 10/16 checkup had the same cell (-12.5% on 226) as a proposal; it's a rule now. No units
#                                    were ever on them - it's the 🟡 record and the viewers' trust.
LEAN_FAV_BANDS = {"ncaaf": LEAN_NCAAF_FAV_BAND, "nhl": LEAN_NHL_FAV_BAND}


LEAN_WEIGHED_UNDER = 0.02      # 📒 11/11 FABLE: THE BOOK, studies 5 / 6 (s5_nhl_fav.py, s6_leans.py, s6b_weighed_under.py):
LEAN_WEIGHED_UNDER_LEAGUES = ("nhl", "nba", "ncaab", "mlb")   # NO FAVORITE LEAN THE ENGINE'S OWN WEIGHTS ARE AGAINST. A
#   moneyline favorite whose WEIGHED read (w_p - the market number plus every study weight on that side) sits 2+ points
#   UNDER the no-vig market is never the who-wins lean, from the 11/13 games (BOOK_1111_FROM). The funnel rows (every
#   favorite -150..-101 with a weighed read, 2023-26 at the close): weighed 2+ under -16.1% on 1,111 (z -6.2; train
#   -15.4% / held -17.3%, 0 of 4 seasons up) vs weighed 2+ over +2.6% on 1,240; hockey -20.7% on 332 (0 of 4), the NBA
#   -47.5% on 40, college hoops -13.0% on 135, baseball -11.8% on 396. The leans the replay board actually posted from
#   that cell: 38-47 -21.9% (hockey 7-16, the NBA 8-14). FORWARD (the weights were fit on those seasons - the replay
#   alone is not proof): the live tracker's 'hockey fav weighed DOWN' at -150..-101 is 21-22 -14.3% since 10/1 against
#   'weighed UP' 21-11 +15.8%; the live hockey leans with the weighed read under the market 3-7 (2+ under 2-4) vs 6-4
#   over it. Football is left out - the NFL cell runs the other way on 30, college football's live rows too. No units
#   were ever on these (a value play / Lock already needs the weighed read over the price) - it is the 🟡 record and the
#   viewers' money. The dog across from one (+10.8% on 1,127, hockey +15.6% 4 of 4 seasons) is the dog score's job.


def lean_weighed_under(c):
    """A favorite the engine's own weights are against: a moneyline favorite in LEAN_WEIGHED_UNDER_LEAGUES whose
    weighed read is LEAN_WEIGHED_UNDER or more under the no-vig market, in a game on / after BOOK_1111_FROM (its
    Pacific day; a game with no start keeps the old rule). No weighed read = no call."""
    if c.get("market") != "ml" or (c.get("odds") or 0) >= 0 or c.get("league") not in LEAN_WEIGHED_UNDER_LEAGUES:
        return False
    if c.get("w_p") is None or c.get("p_market") is None or pt_day(c) < BOOK_1111_FROM:
        return False
    return c["w_p"] <= c["p_market"] - LEAN_WEIGHED_UNDER + 1e-9


NCAAB_BIG_HOME_FAV_W = 0.03    # its weight on the spread rank (was a hard block on the lean until the owner, 11/3)
NCAAB_BIG_HOME_FAV = 12.0      # 🏀 11/3 readiness (the 11/2 buy-game study's pricing fact): a college hoops HOME favorite
#   laying 12+ covers at ~-8% ATS every way it was cut (2,632 games, train -8.7%, held -7.5%; the same in conference play)
#   - never a spread lean on that side. Today the spread read (strust 0 + the learned big-favorite offset, cover 49.1%)
#   already leans the dog; this keeps it so if the spread model ever trusts the ratings again.


def ncaab_big_home_fav(c):
    """A college hoops spread side that is the HOME team (not a neutral floor) laying NCAAB_BIG_HOME_FAV or more."""
    if c.get("league") != "ncaab" or c.get("market") != "spread" or not c.get("home") or c.get("line") is None:
        return False
    if c.get("neutral"):
        return False
    try:
        return float(c["line"]) <= -NCAAB_BIG_HOME_FAV
    except (TypeError, ValueError):
        return False


def pricey_college_fav(c):
    """A favorite lean in a band its sport's leans lose: college -150..-130 (10/10), hockey -150..-130 (10/28)."""
    band = LEAN_FAV_BANDS.get(c.get("league"))
    return bool(band) and c.get("market") == "ml" and band[0] <= (c.get("odds") or 0) <= band[1]


def lean_rank(c):
    """What a lean is ranked by (the owner, 10/16: "weigh them right, not just go with the bigger number"): the engine's
    OWN weighed read (read_of - a gated dog's weighed read, a favorite's weighed read, else its own read), with the
    proven nudges (rank_p's), never the bare market-heavy win % - so a -140 favorite the engine only has at 52% ranks
    under a -110 side it has at 58%."""
    r = read_of(c)
    return (r if r is not None else c["p"]) + rank_p(c) - c["p"]


def lean_read(c):
    """🧪 11/12 DEEP (B5): the read a lean is judged on. A moneyline: the win % as before. A SPREAD from DEEP_1112_FROM:
    the cover read WITH its studied rank weights (rank_p) - with the big-favorite dial pulled to zero the bare cover read
    is 50% on most numbers, and the weights (the hoops fades and the sides across them, the NFL 7.5-9.5 favorite) are the
    only thing the engine knows about a spread; before, a noise dial picked the side and the weights could only reorder
    games, never choose one."""
    if c.get("market") == "spread" and pt_day(c) >= DEEP_1112_FROM:
        return rank_p(c)
    return c["p"]


LEANS_1113_FROM = "2026-11-14"     # 🟡 11/13 FABLE: SHOULD THE COLLEGE HOOPS LEANS CARRY UNITS (results/studies/leans_1113/ -
LEAN_SPREAD_WEIGHT_LEAGUES = ("ncaab",)   # the board replay on today's code, every college hoops day 2018-26, 119,696
#   sides at the close; SPORTS_FINDINGS "11/13 - FABLE: SHOULD THE COLLEGE HOOPS LEANS CARRY UNITS"). NO - and the leans
#   the owner watched go 4-1 (college dogs getting 25-35 points) are the lean rule's worst cell: a college hoops SPREAD
#   side with NO studied weight for it is picked by the cover read's big-favorite dial alone (-0.03 a touchdown past 7:
#   every big number leans the dog), and that side is a coin that pays the vig - the lean pool's dial-only sides covered
#   50.1%, -4.2% on 7,067 (1 of 9 seasons up, train -4.0% / held -4.9%), the dogs getting 25+ 48.2%, -7.8% on 641 (0 of
#   9), every college dog getting 25+ 48.1% on 726 (0 of 9), the board's own spread leans in a season's first two weeks 54-71.
#   The 11/12 rule ("a spread with no studied weight on it is a coin and gets no lean") only caught numbers inside ~12 -
#   past that the pulled dial still reads 50.5%+. From the 11/14 games a college hoops spread lean needs a studied weight
#   FOR the side (rank_p over the bare cover read); the who-wins moneyline leans and the fill are untouched, night
#   football (night_pick) is untouched, no unit play reads this. Other leagues: the dial's side loses there too (11/12
#   B5: NFL 47.2%, college football 49.4%, the NBA 50.0% on every 7.5+ spread) but their slates are small and the board
#   fills to five - left alone, the owner's call.


def spread_weights(c):
    """The studied weights on a spread side: what rank_p adds to (or takes off) the bare cover read. 0 = the cover read
    alone - the close plus the big-favorite dial - picked nothing."""
    try:
        return round(rank_p(c) - c["p"], 6)
    except (KeyError, TypeError):
        return 0.0


def lean_spread_bare(c):
    """🟡 11/13: a college hoops SPREAD side with no studied weight FOR it, in a game on / after LEANS_1113_FROM (its
    Pacific day) - a coin (the dial alone), never the lean."""
    return (c.get("market") == "spread" and c.get("league") in LEAN_SPREAD_WEIGHT_LEAGUES
            and pt_day(c) >= LEANS_1113_FROM and spread_weights(c) <= 1e-9)


def viewer_leans(cands, avoid):
    """🟡 The viewers' leans (no units, in the record): the side the engine has winning, or a dog its own read says is
    underpriced - never past -150, never fighting its own read, never a trap, never a spread it has no read on, never
    the pricey hockey favorite - on games we're not playing; the big games first, 2 a sport."""
    if LEANS_GONE:                                           # 🚫 11/16: no leans (the owner)
        return []
    def ok(c):
        if c["market"] not in ("ml", "spread") or c["odds"] < MAX_FAV or c.get("trap") or nhl_pricey(c) \
                or hockey_fav_bad(c) or c["game_id"] in avoid:
            return False
        if fighting(c) and not (c["market"] == "ml" and c.get("edge_own") is not None
                                and (c["edge_own"] + 1) / c["dec"] >= LEAN_WINNER_OWN):
            return False                                     # a lean is a WHO-WINS call (no units): a favorite the
            #                                                  engine's own read still has winning 55%+ is a lean even
            #                                                  when the price is a bit high (10/1: two picks on 9 games)
        pr = lean_read(c)                                    # (11/12: a spread = the cover read with its weights)
        if c["market"] == "spread" and c.get("edge_own") is None and abs(pr - 0.5) < 0.005:
            return False                                     # (10/1: no read of its own on that spread - a coin flip)
        if lean_spread_bare(c):
            return False                                     # (11/13: a college hoops spread the dial alone picked - a coin)
        if pr >= LEAN_PICK_P:
            return True                                      # the side the engine has winning
        return 100 <= c["odds"] <= DAILY_DOG_MAX and (c.get("edge_own") or -1) >= 0.02   # or a dog its own read says is
        #                                                      underpriced (the owner, 10/1: "we need value plays")
    best = {}
    okc = [c for c in cands if ok(c) and not pricey_college_fav(c) and not lean_weighed_under(c)]   # (11/11 THE BOOK:
    #                                                          never a favorite the engine's own weights are against)
    for c in sorted(okc, key=lambda c: -lean_rank(c)):       # (10/10: value-picked leans were tried - six versions all
        best.setdefault(c["game_id"], c)                     #  lost blind vs who-wins; the owner kept who-wins)
    best = {g: stick(c, okc) for g, c in best.items()}       # 📌 (10/5: a lean never flips on a price tick)
    out, per = [], {}
    for c in sorted(best.values(), key=lambda c: (-importance(c), -lean_rank(c))):
        if per.get(c["league"], 0) < LEAN_PER_SPORT:        # (spread across the sports - "not five hockey games")
            per[c["league"]] = per.get(c["league"], 0) + 1
            out.append(c)
    # 🟡 THE FILL (the owner, 10/2: "we need five picks so we can have two more leans"): a lean is a WHO-WINS call with
    # no units, so a side the engine has winning whose PRICE isn't value (a hockey favorite) can still be a lean - after
    # the regular leans, the likeliest winners. Never past -150, never fighting its own read, never a trap, never a
    # read-less spread, never a game we're on.
    def fill_ok(c):
        return (c["market"] == "ml" and c["odds"] >= MAX_FAV and not c.get("trap") and c["game_id"] not in avoid
                and c["game_id"] not in best and not fighting(c) and c["p"] >= LEAN_PICK_P
                and (c.get("w_p") is None or c["w_p"] >= LEAN_PICK_P))   # (10/6: a hockey favorite whose WEIGHED read
        #                                                  has it losing - Panthers 48% - is never the who-wins lean)
    extra = {}
    fillc = [c for c in cands if fill_ok(c) and not pricey_college_fav(c) and not lean_weighed_under(c)]
    for c in sorted(fillc, key=lambda c: -lean_rank(c)):     # (10/16: the engine's weighed read, not the bigger
        extra.setdefault(c["game_id"], c)                    #  favorite)
    extra = {g: stick(c, fillc) for g, c in extra.items()}
    for c in sorted(extra.values(), key=lambda c: -lean_rank(c)):
        if per.get(c["league"], 0) < LEAN_PER_SPORT:
            per[c["league"]] = per.get(c["league"], 0) + 1
            out.append({**c, "fill": True})
    return out


def last_lock(cands, avoid=()):
    """The Lock when nothing else is left (10/2: Virginia Tech moved -135 -> -130, fell under the backup Lock's floor,
    and the board went up with NO Lock - "there's ALWAYS a Lock"): the engine's likeliest winner on a moneyline - never
    past -150, never a side its own read is fighting, never a trap, never a game we can't see (blind / a key player
    unknown). Posted as the backup Lock (½u, under the 'nothing met the standard' box)."""
    pool = [c for c in cands if c.get("market") == "ml" and c["odds"] >= MAX_FAV and not c.get("trap")
            and not fighting(c) and c["game_id"] not in avoid and c.get("p", 0) >= 0.5
            and not any("injury report" in w for w in c.get("waiting") or [])]
    if not pool:
        return None
    c = max(pool, key=lambda c: (c["p"], c.get("edge") or 0))
    return {"legs": [{**c, "near_price": True}], "dec": c["dec"], "p_hit": c["p"]}


def who_plays_first(g, side, rows):
    """A side's injury rows with the players who actually PLAY first (sports_absences.regulars - the team's own box
    scores), its key position (QB / goalie) ahead of them, backups / walk-ons / redshirts last; ties keep the report's
    order. (10/16 injury audit: the card named the first four rows the report listed - the 10/10 Minnesota Lock led its
    🚑 line with a backup QB, and a college report runs 10-16 names, so a starting back ruled out could sit in '+5
    more' behind four linemen who never play.) Nothing is dropped - only the order changes."""
    import sports_absences
    reg = sports_absences.plays(None, g["league"], g[side], g.get("start") or "9") or set()   # (11/19: plays() -
    keys = sd.KEY_POS.get(g["league"])                    #  the starting linemen / corners the box score can't show too)
    keys = keys if isinstance(keys, set) else set()

    def rank(r):
        plays = bool(reg) and sports_absences.match(r[0], reg)
        key = (r[1] or "") in keys
        return 0 if plays and key else 1 if plays else 2 if key else 3
    return sorted(rows, key=rank)


MATTERS_MPG = 20       # a hoops man who played 20+ minutes a night last season is one who matters on the 🚑 line


def who_matters(g, side, rows):
    """{player: ' (tag)'} for the injured players the DATA says matter (10/21, the owner: the 🚑 line is a list - say
    who matters, never call a man a star the data doesn't back): hoops - his minutes a night last season from the box
    scores (sports_nba_roster values, 20+); football - a regular (the QB, the top ball carriers / catchers / tacklers
    in the last 3 box scores, sports_absences.regulars). Nothing for anyone else."""
    import sports_absences
    out = {}
    lg = g["league"]
    if lg == "nba":
        try:
            import sports_nba_roster
            cur = sports_nba_roster.cached()
            vals = (cur or {}).get("values")
            for r in rows:
                v = sports_nba_roster._lookup(vals, {"name": r[0]}) if vals else None
                if v and (v.get("mpg") or 0) >= MATTERS_MPG:
                    out[r[0]] = f" ({int(round(v['mpg']))} min a night last year)"
        except Exception:                                 # noqa: BLE001 - the plain list stands
            return out
    elif lg in ("nfl", "ncaaf"):
        reg = sports_absences.regulars(None, lg, g[side], g.get("start") or "9") or set()
        for r in rows:
            m = sports_absences.snap_starter(lg, g[side], r[0], g.get("start") or "9")   # 🧱 11/19: a starter the box
            if m:                                           # score can't show is named by what he is, in plain words -
                import sports_starters                      # "OT Bernhard Raimann (starting tackle)"
                out[r[0]] = f" ({sports_starters.word(m[1]) or 'starter'})"
            elif reg and sports_absences.match(r[0], reg):
                out[r[0]] = " (starter)"
    return out


def card_extras(leg, g, injuries):
    """The lines the card gets on top of the write-up (10/21: a rewrite dropped them - add_breakdowns only wrote the
    breakdown): 🚑 who's out, 🏀 the roster read and last season's facts, 🥅 who's confirmed in net."""
    try:
        line = injury_line(g, leg["side"], injuries)        # (10/2: a banged-up side on the board says who's out)
    except Exception:                                       # noqa: BLE001 - the extras never block a card
        line = ""
    try:                                                    # 🧩 11/19 EVERY CARD MAKES SENSE AS A WHOLE (the owner
        import sports_card_check as _cc                     #  on the Warriors card: "🚑 Warriors out: Draymond Green,
        whole = _cc.coherent_on(leg, str(g.get("start") or "")[:10])   # Stephen Curry" in the write-up of a Warriors
    except Exception:                                       # noqa: BLE001      pick - "I don't want bad shit in the
        whole = False                                       #  breakdowns"): our own men out are said ONCE, plain, in
    if whole:                                               #  the card's 🚑 header (sports_card_check.out_chips - both
        leg.pop("our_q", None)                              #  teams), never as a write-up line; the header keeps our
        if line and "questionable:" in line:                #  game-time men too
            leg["our_q"] = line.split("questionable:", 1)[1].strip().rstrip(".")
        line = ""
    if line and not any(str(x).startswith("🚑") for x in leg.get("breakdown") or []):
        leg["breakdown"] = [line] + list(leg.get("breakdown") or [])
    gone_now = set()                                        # (every man the report has OUT for either side, right now)
    if whole:
        try:
            inj_ = (injuries or {}).get(leg["league"])
            gone_now = {r[0] for s_ in ("home", "away") for r in sd._team_rows(inj_, g[s_], g[s_ + "_name"])
                        if r[0] and _rep_class(r[2]) == "out"}
        except Exception:                                   # noqa: BLE001
            gone_now = set()
    if leg["league"] == "nba":                              # 🏀 the roster read's facts (bench, depth, form,
        try:                                                # a minutes limit) - the owner, 10/20
            rl = sports_nba_roster.card_line(g, leg["side"], sports_nba_roster.cached())
        except Exception:                                   # noqa: BLE001
            rl = ""
        mark = f"🏀 {g[leg['side'] + '_name']}:"             # (the "🏀 Last season ..." fact line is a different line)
        body = " ".join(str(x) for x in leg.get("breakdown") or [])
        if rl and "bench" in body.lower():                  # (10/21: the card already said the bench numbers - once)
            parts = [p for p in rl[len(mark):].strip(" .").split(" · ") if "bench" not in p]
            rl = f"{mark} {' · '.join(parts)}." if parts else ""
        if rl:                                              # (10/28, the owner on the Bucks card: "sounds like favoring
            parts = [p for p in rl[len(mark):].strip(" .").split(" · ")   # the Rockets way too much" - OUR man in a
                     if "in a slump" not in p and "thin squad" not in p]   # slump / our thin bench is never a body line)
            if whole:                                       # 🧩 11/19 (the Warriors card: "Stephen Curry is cooking - with
                #   him on the floor lately the team's up 14.9" the night he was OUT; "Moses Moody on a minutes limit"
                #   - out too; "deep squad · 9 guys play real minutes" with three of our best men sitting): a man who is
                #   out is never praised or cited, our man on a minutes limit / a game-time call is the header's
                #   business, and the bench isn't "deep" while our own men who matter are out
                try:
                    st_ = _cc.card_state(leg, {leg["game_id"]: g})
                    men_ = set(st_["men"]) | gone_now
                    parts = [p for p in parts if not _cc._has(men_, p) and "minutes limit" not in p and "game-time call" not in p
                             and not (st_["ours_w"] >= _cc.HURT_CLEAR and _cc.DEEP_SAID.search(p))]
                except Exception:                           # noqa: BLE001
                    pass
            rl = f"{mark} {' · '.join(parts)}." if parts else ""
        if rl and not any(str(x).startswith(mark) for x in leg.get("breakdown") or []):
            bd = list(leg.get("breakdown") or [])
            at = next((i for i in range(len(bd) - 1, -1, -1) if str(bd[i]).startswith(("✅", "🟡", "🔒", "⚠️"))), len(bd))
            while at > 0 and str(bd[at - 1]).startswith("⚠️"):
                at -= 1                                     # (and it sits in the body - never after the bottom line)
            leg["breakdown"] = bd[:at] + [rl] + bd[at:]
        try:                                                # 🌟 10/23: the stars on the floor (verified honors only;
            sl = sports_nba_stars.card_line(g, leg["side"], sports_nba_roster.cached())   # a fact, never a weight)
        except Exception:                                   # noqa: BLE001
            sl = ""
        if sl and whole:                                    # 🧩 11/19 ("🌟 Warriors: Stephen Curry is out." closed the
            try:                                            #  Warriors card): the 🌟 line says who's ON the floor -
                head_, rest_ = sl.split(": ", 1)            #  never our own man out, never a man the report has out
                keep_ = [p for p in rest_.rstrip(".").split(" · ")
                         if not __import__("re").search(r"\b(?:is|are) out\b", p) and not _cc._has(gone_now | set(_cc.card_state(leg, {leg["game_id"]: g})["men"]), p)]
                sl = f"{head_}: {' · '.join(keep_)}." if keep_ else ""
            except Exception:                               # noqa: BLE001
                pass
        if sl and not any(str(x).startswith("🌟") for x in leg.get("breakdown") or []):
            leg["breakdown"] = list(leg.get("breakdown") or []) + [sl]
    try:                                                # 🥅 hockey: who's CONFIRMED in net (never a guess)
        net = sports_goalies.card_line(g, leg["side"], sp.CACHE.get("nhl") or []) if GOALIE_CARD else ""
    except Exception:                                   # noqa: BLE001
        net = ""
    if net and not any(str(x).startswith("🥅 In net") for x in leg.get("breakdown") or []):   # (10/6 sweep: the
        leg["breakdown"] = list(leg.get("breakdown") or []) + [net]   # slumping-goalie line starts with 🥅 too)


def _sat_lately(g, side, name):
    """A football player absent from the team's last 2 box scores (sports_absences.missed_lately) - old news."""
    if g.get("league") not in ("nfl", "ncaaf"):
        return False
    try:
        import sports_absences
        return sports_absences.missed_lately({}, g["league"], g[side], name, g["start"])
    except Exception:                                        # noqa: BLE001
        return False


def src_conflict(g, side, name):
    """True when two injury sources disagree on this man right now (one out, one questionable) - sd.said_as."""
    try:
        return bool(sd.said_as(g["league"], g[side], g[side + "_name"], name)["conflict"])
    except Exception:                                        # noqa: BLE001 - can't tell = no conflict claimed
        return False


def source_check(leg, g, injuries):
    """🔁 11/23 DOUBLE-CHECKED, EVERY SOURCE (the owner: "always getting the accurate information ... double checking
    sources always"): what the card's injury claims stand on, stamped as it posts.
      leg["inj_src"]   {man the card lists out: [the sources that say so]} - one source = single-sourced, and the
                       health line names it;
      leg["src_notes"] the men two sources DISAGREE on (one out, one questionable) - they come off the OUT lists
                       (card_outs) and go on the ❓ game-time line (our_q / opp_q): the more cautious word, never the
                       stronger one; a health-check PROBLEM names each.
    Wording only - the read the pick was built on keeps the merged report rows."""
    lg = leg.get("league")
    inj = (injuries or {}).get(lg)
    other = "away" if leg.get("side") == "home" else "home"
    if inj is None or leg.get("side") not in ("home", "away"):
        return
    notes, srcs = [], {}
    for side, key, qkey in ((leg["side"], "outs", "our_q"), (other, "opp_outs", "opp_q")):
        tn = g[side + "_name"]
        raw = who_plays_first(g, side, sd.team_injuries(inj, g[side], tn))[:6]
        for r in raw:
            s_ = sd.said_as(lg, g[side], tn, r[0], r[2])
            if not s_["conflict"]:
                continue
            said = ", ".join(f"{sd.SRC_WORD.get(k, k)} {str(v).lower()}" for k, v in sorted(s_["src"].items()))
            notes.append(f"{r[0]}: {tn} - {said} - the card says questionable")
            leg[key] = [x for x in leg.get(key) or [] if not _on_list(_named(x), [r[0]])]
            cur = str(leg.get(qkey) or "")
            if r[0] not in cur:
                leg[qkey] = (cur + ", " if cur else "") + f"{r[1]} {r[0]}".strip()
        for x in leg.get(key) or []:
            nm = _named(x)
            if nm:
                srcs[nm] = sorted(sd.sources_of(lg, g[side], tn, nm))
    leg["inj_src"] = srcs
    leg.pop("src_notes", None)
    if notes:
        leg["src_notes"] = notes
        for n_ in notes:
            print(f"🔁 sources disagree ({leg.get('team')} card): {n_}")


INJ_SAID = True         # 🩹 12/26 daily studies (S2 - the Rams +166 card of 12/25 said "the Seahawks gotta play without RB
#   Zach Charbonnet"; he and CB Josh Jobe were active at the kick). Every posted NFL leg with a game-day word on file:
#   the men a card had OUT for OUR side sat 10 of 10; the men it had out for THEIR side - the ones that argue for the
#   pick - PLAYED 6 of 15 (Seahawks 12/7 and 12/25, Ravens 12/20; ESPN's feed alone each time, each a named reason on
#   the card, two of them men back from weeks out). The official word "out" plays 0 times in 100 (10/30), so the feed's
#   row was not this week's word - and nothing on disk says what it was: the raw status and the row's date were never
#   kept. From now a posted leg keeps them for every man it lists out (leg["inj_said"] {man: {"status", "date"}} - ESPN's
#   own row at the post), so the next one that plays can be read against the team's last game. A stamp only - no
#   pick, read, card line, price or size moves; no rule is written on a guess about the feed. False = no stamp.


def inj_said(leg):
    """🩹 12/26: {man the card lists out: {"status", "date"}} - the injury feed's own row on him at the post (its raw
    status word and the row's date), off sd.INJ_NOTES. A man the feed's notes don't hold is left out; {} = nothing."""
    notes = (getattr(sd, "INJ_NOTES", {}) or {}).get(leg.get("league")) or {}
    out = {}
    for key in ("outs", "opp_outs"):
        for x in leg.get(key) or []:
            nm = _named(x)
            row = notes.get(sd._plain(nm)) if nm else None
            if row:
                out[nm] = {"status": str(row.get("status") or ""), "date": str(row.get("date") or "")}
    return out


def men_sides(leg, g, injuries):
    """{man the card's report-status names: 'home' / 'away'} - kept on the leg so the game-day read knows whose list to
    look him up on even after the report drops him."""
    inj = (injuries or {}).get(leg.get("league"))
    out = dict(leg.get("men_side") or {})
    if inj is None:
        return out
    for s_ in ("home", "away"):
        for r in sd._team_rows(inj, g[s_], g[s_ + "_name"]):
            if r[0] in (leg.get("rep_status") or {}):
                out[r[0]] = s_
    return out


def card_outs(games, g, side, name, injuries, n=4):
    """The card's who's-out list for a side: the report's Out / Doubtful men, the ones who play first, AND a key man the
    absence penalty weighs from a long-term status (10/27 daily run: Jalen Hurts went on injured reserve before the 10/26
    Monday night game - sports_absences.penalty took the QB points off the Eagles' read, but the card's 🚑 list read
    Out / Doubtful only (sd.team_injuries), so the most important fact on the card never showed). A key man who sat the
    team's last 2 box scores is old news and stays off (_sat_lately)."""
    rows = who_plays_first(g, side, sd.team_injuries((injuries or {}).get(g["league"]), g[side], name))
    rows = [r for r in rows if not src_conflict(g, side, r[0])]   # (🔁 11/23 DOUBLE-CHECKED: a man one source has out
    #   and another questionable is never on the OUT list; source_check puts him on the card's ❓ game-time line)
    named = [f"{r[0]} ({r[1]})" if r[1] else r[0] for r in rows]
    try:
        import sports_absences
        gone = sports_absences.penalty(games, g, side, injuries)[1]
    except Exception:                                        # noqa: BLE001
        gone = []
    have = {x.split(" (")[0].lower() for x in named}
    extra = []
    for x in gone:
        role, nm = (x.split(" ", 1) if g["league"] in ("nfl", "ncaaf") and " " in x else ("", x))
        if nm.lower() not in have and not _sat_lately(g, side, nm) and not src_conflict(g, side, nm):
            extra.append(f"{nm} ({role})" if role else nm)
            have.add(nm.lower())
    # 🧱 11/19 (the owner, the Colts' two tackles): a starter the box score can't show who went on injured reserve this
    # week is on the list too, and the men behind a hole the card SAYS ("both starting tackles out") always lead it -
    # never cut off behind four tacklers
    lead = []
    try:
        hole_men = side_holes(g, side, injuries)[1]
        for m in starters_out(g, side, injuries):
            if m[3].lower() not in have:
                named.append(f"{m[3]} ({m[4]})" if m[4] else m[3])
                have.add(m[3].lower())
        lead = [x for x in extra + named if any(x.split(" (")[0].lower() == m[3].lower() for m in hole_men)]
    except Exception:                                        # noqa: BLE001
        lead = []
    rest = [x for x in extra + named if x not in lead]
    return (lead + rest)[:max(n, min(len(lead), 6))]


def injury_line(g, side, injuries):
    """🚑 The card's injury line for a side that's missing players (10/2, the owner: "a lock, a dog and three leans, no
    matter what" - a banged-up side can still be on the board, and the card says who's missing): names, positions -
    the players who play first (who_plays_first)."""
    inj = (injuries or {}).get(g["league"])
    rows = who_plays_first(g, side, sd.cautious_rows(g["league"], g[side], g[side + "_name"],
                                                     sd._team_rows(inj, g[side], g[side + "_name"])))   # (🔁 11/23: a
    #   man two sources disagree on reads questionable - never the stronger word)
    try:                                                  # 🚑 11/18 (cards_1118 - the owner on the Nuggets card: "Strawther
        import sports_absences                            #  is not a key player"): the card's list names only men who
        rows = [r for r in rows if "suspen" in r[2].lower() or sports_absences.matters(   # MATTER by the box scores
            None, g["league"], g[side], r[0], g.get("start") or "9") is not False]        # (sports_absences.who_matters
    except Exception:                                     # noqa: BLE001                    - every league), never a man
        pass                                              #  out so long the team's results already hold it
    tag = who_matters(g, side, rows)                      # (10/21, the owner: say who MATTERS, when the data says so)
    gone = [f"{r[1]} {r[0]}{tag.get(r[0], '')}".strip() for r in rows if any(x in r[2].lower() for x in sd.SHORT_TERM)
            and "season" not in r[2].lower() and not _sat_lately(g, side, r[0])]
    #   (10/23, the owner: "this breakdown is ass and doesn't even sound good for Wyoming" - it led with "Wyoming out:
    #    QB T. Hasselbeck"; Tyler Hughes has started their last 4. A football player who sat the last 2 isn't news)
    unsure = [f"{r[1]} {r[0]}{tag.get(r[0], '')}".strip() for r in rows if any(x in r[2].lower() for x in sd.UNSURE)]
    if len(gone) + len(unsure) < 2 and not any("suspen" in r[2].lower() for r in rows):
        return ""
    gone += [f"{r[1]} {r[0]} (suspended)".strip() for r in rows if "suspen" in r[2].lower()]
    parts = []
    if gone:
        parts.append(f"out: {', '.join(gone[:4])}" + (f" +{len(gone) - 4} more" if len(gone) > 4 else ""))
    if unsure:
        parts.append(f"questionable: {', '.join(unsure[:3])}" + (f" +{len(unsure) - 3} more" if len(unsure) > 3 else ""))
    return f"🚑 {g[side + '_name']} {' · '.join(parts)}."


def fill_hurt(g, side, injuries):
    """A fill lean's team missing somebody the engine doesn't weigh (10/2: the Red Wings lean with Dylan Larkin OUT,
    the Jets lean with Connor Hellebuyck suspended): anyone ruled out / doubtful, or a key player (goalie / QB) on a
    suspension. The fill leans are the engine's thinnest calls - one of those and it isn't a lean."""
    inj = (injuries or {}).get(g["league"])
    rows = sd._team_rows(inj, g[side], g[side + "_name"])
    return [r[0] for r in rows if any(x in r[2].lower() for x in sd.SHORT_TERM)
            or ("suspen" in r[2].lower() and sd._is_key(r, g["league"], g[side + "_name"]))]


def lean(cands, kind, taken=None, floor=None):
    """The best available play when nothing clears the value bar: the closest thing to value on the slate, same rules
    (no big favorites, no games underway, never the banged-up side - candidates already filter those). Tagged LEAN."""
    ml = [c for c in cands if c["market"] == "ml" and c.get("reasons") and not fighting(c) and not c.get("trap")]
    if kind == "lock":
        pool = [c for c in ml if c["odds"] >= (MAX_FAV if floor else LOCK_MAX_FAV) and c["p"] >= (floor or LEAN_MIN_P["lock"])]
    elif kind == "dog":
        pool = [c for c in ml if c["odds"] >= DOG_MIN and c["p"] >= LEAN_MIN_P["dog"] and c["game_id"] != taken]
    elif kind in ("two", "three", "four"):
        n = {"two": 2, "three": 3, "four": 4}[kind]
        best = {}
        for c in sorted((c for c in cands if c["odds"] >= MAX_FAV and c["p"] >= max(floor or LEAN_MIN_P[kind], PARLAY_LEG_MIN_P) and not fighting(c)
                         and not c.get("trap")), key=lambda c: -c["p"]):
            best.setdefault(c["game_id"], c)
        legs = sorted(best.values(), key=lambda c: (-importance(c), -c["p"]))[:n]   # the big games first, then the likeliest
        if len(legs) < n:
            return None
        dec, p = 1.0, 1.0
        for c in legs:
            dec *= c["dec"]
            p *= c["p"]
        return {"legs": legs, "dec": dec, "p_hit": p, "lean": True}
    else:
        return None
    if not pool:
        return None
    c = stick(max(pool, key=lambda c: (importance(c), rank_p(c), c["edge"])), pool)   # the big games first, then the
    return {"legs": [c], "dec": c["dec"], "p_hit": c["p"], "lean": True}                 # likeliest (📌 10/6: never flips on a tick)


# ---------------------------------------------------------------- grading
def sync_sides(legs, games, where="board"):
    """🔀 11/24 (the ⭐ Illinois St +100 2u card): ESPN re-listed the neutral-floor game with the two teams the other way
    round AFTER the pick posted - the leg still said side "home" (Illinois St's team id 2287) while the game file's home
    team was now Tulsa. Everything that reads g[leg["side"]] then read the WRONG TEAM: the grade (an Illinois St win
    would have graded a loss), the card check, a rewrite. The pick is the TEAM, never the label: when the game file holds
    our team on the other side, the leg's side follows it. Team id first, the names when a play keeps no id; totals
    untouched; a game where neither side is ours is left alone and said. -> the legs it moved."""
    moved = []
    for leg in legs or []:
        if leg.get("result") or leg.get("market") not in ("ml", "spread") or leg.get("side") not in ("home", "away"):
            continue
        g = (games or {}).get(leg.get("game_id"))
        if not g:
            continue
        side = leg["side"]
        other = "away" if side == "home" else "home"
        tid = str(leg.get("team_id") or "")
        if tid:
            here, there = str(g.get(side)) == tid, str(g.get(other)) == tid
        else:
            nm, opp = str(leg.get("team") or ""), str(leg.get("opp") or "")
            here = g.get(side + "_name") == nm or g.get(other + "_name") == opp
            there = bool(nm) and g.get(other + "_name") == nm and g.get(side + "_name") == opp
        if here or not there:
            if tid and not here:
                print(f"🔀 SIDE CHECK ({where}): {leg.get('team')} is on neither side of {leg.get('game_id')} in the game file - left alone")
            continue
        leg["side"] = other
        if isinstance(leg.get("home"), bool):
            leg["home"] = other == "home"
        if isinstance(leg.get("men_side"), dict):
            leg["men_side"] = {k: ("away" if v == "home" else "home" if v == "away" else v) for k, v in leg["men_side"].items()}
        leg["side_moved"] = f"{side}->{other}"
        moved.append(leg)
        print(f"🔀 SIDE CHECK ({where}): the game file re-listed {leg.get('game_id')} - {leg.get('team')} is the "
              f"{other} team now; the pick stays on {leg.get('team')}")
    return moved


TIE_WAIT_FROM = "2026-12-07"   # 🏒 12/7 (the owner: "It says one of our hockey games pushed, which is impossible and
#   fucking stupid, and this needs to be fixed immediately and never happen again"): the Blue Jackets +124 ½u graded a
#   PUSH at 2-2 - a feed marked the game final at the end of regulation and the 3-2 overtime winner came in minutes
#   later. A tied final in a league that can't end tied (sports_data.NO_TIE) is no final - the grader waits for the real
#   one; a leg already graded on such a tie (from this date's picks) is reopened and graded again on the true final
#   (reopen_ties) - a grading correction: the pick, its price and its units never change. None = off.


def reopen_ties(picks, games):
    """Reopen every graded leg (and its pick) that was graded on a tied score in a league that can't end tied, once the
    game file holds a final that isn't tied - the next lines of grade() grade it again. Returns how many reopened."""
    if TIE_WAIT_FROM is None:
        return 0
    n = 0
    for pk in picks:
        if (pk.get("date") or "") < TIE_WAIT_FROM or pk.get("status") not in ("won", "lost", "push"):
            continue
        bad = [l for l in pk["legs"] if l.get("result") in ("won", "lost", "push") and sd.tied_score(l.get("score"))
               and str(l.get("league") or str(l.get("game_id") or "").split(":")[0]) in sd.NO_TIE]
        bad = [l for l in bad if (games.get(l.get("game_id")) or {}).get("status") == "final"
               and not sd.tie_not_final(games.get(l.get("game_id")))]
        if not bad:
            continue
        for l in bad:
            print(f"🏒 REGRADE: {l.get('team')} was graded {l['result']} on a tied score ({l.get('score')}) that was "
                  f"never final - grading it again on the real final")
            for k in ("result", "score", "settled"):
                l.pop(k, None) if k != "result" else l.__setitem__("result", None)
        pk["status"], pk["pnl"] = "open", 0.0
        pk.pop("settled", None)
        n += 1
    return n


def grade_leg(leg, g, now):
    """won / lost / push / void, or None while the game isn't over."""
    def stale():                                             # 4 days past the start and still no final: void
        if not leg.get("start"):
            return None
        start = datetime.strptime(leg["start"][:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
        return "void" if now - start > timedelta(days=4) else None
    if g is None:                                            # the game's gone from our data (an id change, a wiped file):
        return stale()                                       # 4 days, then void - never open forever (10/3 sweep: it kept
        #                                                      TODAY'S RESULTS and the board day stuck on it)
    if g["status"] == "void":
        return "void"
    if g["status"] != "final" or g["home_score"] == "":
        return stale()
    if TIE_WAIT_FROM is not None and sd.tie_not_final(g):     # 🏒 12/7: a tied "final" where no game ends tied - wait
        return stale()
    hs, as_ = int(g["home_score"]), int(g["away_score"])
    if leg["market"] == "total":                              # over/under: total points vs the line
        d = (hs + as_ - leg["line"]) * (1 if leg["side"] == "over" else -1)
        return "won" if d > 0 else "lost" if d < 0 else "push"
    margin = (hs - as_) if leg["side"] == "home" else (as_ - hs)
    if leg["market"] == "spread":
        margin += leg["line"]
    return "won" if margin > 0 else "lost" if margin < 0 else "push"


def deciders(picks, budget_s=45):
    """🎯 How each newly graded game was decided (a last-second kick, overtime, a pick-six...) - for its review. One
    ESPN summary per game, kept; never blocks grading (sports_decider)."""
    try:
        import sports_decider
        sports_decider.fill(picks, budget_s=budget_s)
    except Exception as e:                                   # noqa: BLE001
        print(f"deciders failed: {str(e)[:80]}")


def _final_at():
    """When the live watcher saw each game go final ({game id: 'YYYY-MM-DDTHH:MMZ'})."""
    try:
        return json.load(open(os.path.join(sd.DATA, "final_at.json")))
    except (OSError, ValueError):
        return {}


SCORE_SYNC_DAYS = 45       # 🧾 12/27: how far back a graded card's final score is re-read against the game file


def sync_final_scores(picks, games, say=print):
    """🧾 12/27 THE BREAKDOWN TRUTH SWEEP: a graded card keeps the score it was graded on, and the feed sometimes
    corrects a final minutes later - the 12/5 Youngstown St card says "won 69-59", the game file says 69-57 (2 of the
    294 graded cards; neither grade moves). A graded MONEYLINE leg whose score line no longer matches the file's final
    takes the file's score - ONLY when the same team still won (the grade, the units and the record are never touched;
    a correction that would change who won is said loud and left for a person). -> the legs it re-read."""
    if not TRUTH_1227:
        return []
    import re
    out = []
    floor = (datetime.now(timezone.utc) - timedelta(days=SCORE_SYNC_DAYS)).strftime("%Y-%m-%d")
    for pk in picks or []:
        if (pk.get("date") or "") < floor:
            continue
        for leg in pk.get("legs") or []:
            g = (games or {}).get(leg.get("game_id"))
            sc = str(leg.get("score") or "")
            if not g or not sc or leg.get("result") not in ("won", "lost") or leg.get("market") != "ml" \
                    or g.get("status") != "final" or sd.tie_not_final(g):
                continue
            m = re.search(r" (\d+) @ .+ (\d+)$", sc)
            try:
                fa, fh = int(float(g["away_score"])), int(float(g["home_score"]))
            except (KeyError, TypeError, ValueError):
                continue
            if not m or (int(m.group(1)), int(m.group(2))) == (fa, fh):
                continue
            a, h = int(m.group(1)), int(m.group(2))
            if (a > h) != (fa > fh) or fa == fh or a == h:
                if say:
                    say(f"🧾 SCORE CHECK: {leg.get('team')} ({pk.get('date')}) was graded on {sc} - the game file now says "
                        f"{fa}-{fh}, a different winner: LEFT ALONE, look at it")
                continue
            leg["score"] = f'{g["away_name"]} {fa} @ {g["home_name"]} {fh}'
            out.append(leg)
            if say:
                say(f"🧾 score re-read: {leg.get('team')} ({pk.get('date')}) {sc} -> {leg['score']} (the grade stays)")
    return out


def grade(picks, games, now=None):
    now = now or datetime.now(timezone.utc)
    sync_sides([l for pk in picks for l in pk["legs"]], games)   # 🔀 11/24: the pick is the team, never the label
    try:
        sync_final_scores(picks, games)                      # 🧾 12/27: a final the feed corrected after the grade
    except Exception as e:                                   # noqa: BLE001 - never blocks a grade
        print(f"score re-read failed: {str(e)[:80]}")
    settled = []
    stamp = now.strftime("%Y-%m-%dT%H:%MZ")
    ended = _final_at()
    reopen_ties(picks, games)                                # 🏒 12/7: a grade made on a tie that was never final

    def leg_done(leg):                                       # a graded leg: when its game ended (the grader can lag)
        leg["settled"] = min(ended.get(leg.get("game_id")) or stamp, stamp)
    for pk in picks[-40:]:                                   # graded legs from before the flow was kept: fill it in
        for leg in pk["legs"]:
            g = games.get(leg.get("game_id"))
            if leg.get("result") and not (leg.get("flow") or {}).get("h") and g and g.get("ls_home"):
                leg["flow"] = {"a": g.get("ls_away", ""), "h": g.get("ls_home", "")}
    for pk in picks:
        if pk["status"] == "lost" and any(leg.get("result") is None for leg in pk["legs"]):
            for leg in pk["legs"]:                           # a busted parlay's other legs still get graded (show every
                if leg.get("result") is None:                # hit and miss - full transparency)
                    leg["result"] = grade_leg(leg, games.get(leg["game_id"]), now)
                    g = games.get(leg["game_id"])
                    if leg["result"]:
                        leg_done(leg)
                    if leg["result"] and g:
                        leg["score"] = f'{g["away_name"]} {g["away_score"]} @ {g["home_name"]} {g["home_score"]}'
                        leg["flow"] = {"a": g.get("ls_away", ""), "h": g.get("ls_home", "")}   # period by period: the review tells how it went
            continue
        if pk["status"] != "open":
            continue
        for leg in pk["legs"]:
            if leg.get("result") is None:
                leg["result"] = grade_leg(leg, games.get(leg["game_id"]), now)
                g = games.get(leg["game_id"])
                if leg["result"]:
                    leg_done(leg)
                if leg["result"] and g:
                    leg["score"] = f'{g["away_name"]} {g["away_score"]} @ {g["home_name"]} {g["home_score"]}'
                    leg["flow"] = {"a": g.get("ls_away", ""), "h": g.get("ls_home", "")}   # period by period: the review tells how it went
        res = [leg.get("result") for leg in pk["legs"]]
        if "lost" in res:
            pk["status"], pk["pnl"] = "lost", -pk["stake"]
        elif all(res):
            dec = 1.0
            for leg in pk["legs"]:
                if leg["result"] == "won":
                    dec *= leg["dec"]
            pk["status"] = "won" if "won" in res else "push"
            pk["pnl"] = round(pk["stake"] * (dec - 1), 2)
            if all(r == "void" for r in res):
                pk["void"] = True                            # (10/2 audit: a called-off game read PUSH - it's a VOID)
        else:
            continue
        # settled = when it was decided: a lost one the moment its first leg lost (its 3 hours on the board count from
        # there - the owner, 9/29), a won / pushed one when its last game ended
        lost_t = [l.get("settled") or stamp for l in pk["legs"] if l.get("result") == "lost"]
        pk["settled"] = min(lost_t) if lost_t else max(l.get("settled") or stamp for l in pk["legs"])
        try:                                                 # (10/1 audit) the units it was graded at, frozen on the pick:
            if pk.get("kind") in PARLAY_KINDS:               # a later code change never re-sizes a graded pick
                for l in pk["legs"]:
                    if l.get("result") and l.get("units") is None:
                        l["units"] = leg_units(pk, l)
            elif pk.get("units") is None:
                pk["units"] = units_for(pk)
        except Exception as e:                               # noqa: BLE001 - grading never fails over the freeze
            print(f"units freeze failed: {str(e)[:80]}")
        settled.append(pk)
    freeze_units(picks)
    return settled


def freeze_units(picks):
    """Every graded pick (and every graded leg of a parlay) carries the units it was graded at, forever - whether it was
    graded before the freeze existed (9/27-9/30) or on a busted parlay's other legs (graded after the ticket lost, which
    the freeze above never reached). 10/3 sweep: those rows were still re-sized by every code change (the 10/1 audit had
    already seen 9 graded rows move once). Silent on any failure - grading never waits on it."""
    for pk in picks:
        try:
            if pk.get("kind") in PARLAY_KINDS:
                for l in pk.get("legs") or []:
                    if l.get("result") in ("won", "lost", "push", "void") and l.get("units") is None:
                        l["units"] = leg_units(pk, l)
            elif pk.get("status") in ("won", "lost", "push", "void") and pk.get("units") is None and pk.get("legs"):
                pk["units"] = units_for(pk)
        except Exception as e:                               # noqa: BLE001
            print(f"units freeze failed: {str(e)[:80]}")


# ---------------------------------------------------------------- the cycle
def _start(leg):
    return datetime.strptime(leg["start"][:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)


def first_start(games, day):
    """When the day's (Pacific) first real game starts, or None."""
    starts = [datetime.strptime(g["start"][:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
              for g in games.values() if g.get("start") and g["status"] != "void" and (g.get("stype") or "?") in sd.REAL
              and g["league"] in sd.LEAGUES]
    starts = [t for t in starts if t.astimezone(PT).date() == day]
    return min(starts) if starts else None


def nba_started(games, day, now):
    """🏀 10/28: has the day's first NBA game tipped? (The NBA floor play posts until it has - the board's `started` reads
    the day's first game of ANY sport, so a 4 PM PT hockey or college tip closed the NBA floor on a 12-game night.)"""
    starts = [datetime.strptime(g["start"][:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
              for g in games.values() if g.get("league") == "nba" and g.get("start") and g.get("status") != "void"
              and (g.get("stype") or "?") in sd.REAL]
    starts = [t for t in starts if t.astimezone(PT).date() == day]
    return bool(starts) and now >= min(starts)


SLATE_PATH = os.path.join(sd.DATA, "slate_check.json")
SLATE_LAST_TRY = (8, 30)       # the 8 AM post holds while the slate check finds a problem (the engine re-pulls at
                               # 8:12 and 8:32); from 8:30 PT it posts what checks out and flags the rest loudly


_ELO = {}


def skipped_why(g, now, games, model):
    """Why candidates() left a priced game out ON PURPOSE ('' = it shouldn't have: a real miss that holds the board):
    it starts too soon to post, or the model knows too little about a team (an FCS / Ivy school with few games)."""
    st = datetime.strptime(g["start"][:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
    if st < now + timedelta(minutes=MIN_LEAD_MIN):
        return "starts too soon to post"
    if sd.exhibition(g):                                     # (an all-star / Pro Bowl side: candidates() skips it)
        return "an all-star / exhibition game - skipped on purpose"
    if model is None:
        return ""
    if _ELO.get("ref") is not games:
        _ELO.update(ref=games, elo=sm.ratings(games, model))
    try:
        if _ELO["elo"][g["league"]].features(g)["known"] < MIN_KNOWN:
            return "the engine knows too little about a team (few games in our data) - skipped on purpose"
    except Exception:                                        # noqa: BLE001 - unknown = a real miss, it holds
        return ""
    return ""


def slate_check(games, cands, day, now, errors=None, model=None):
    """🔎 Before the board goes up (the owner, 9/30: "it can't be missing no games and no bugs"): every real game on
    the day's slate has both teams named (9/29: a 'TBD' playoff placeholder hid White Sox @ Astros), a price, and was
    looked at by the engine; and the run's data pulls didn't fail. Writes data/sports/slate_check.json.
    Returns the problems (plain words)."""
    todays = [g for g in games.values() if g.get("league") in sd.LEAGUES and (g.get("stype") or "?") in sd.REAL
              and g.get("status") == "pre" and g.get("start") and g.get("tbd") != "1"
              and datetime.strptime(g["start"][:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc).astimezone(PT).date() == day]
    seen = {c["game_id"] for c in cands}
    probs = []
    for g in sorted(todays, key=lambda g: g["start"]):
        name = f'{g.get("away_name") or "?"} @ {g.get("home_name") or "?"} ({g["league"].upper()})'
        if any(not n or "TBD" in str(n).upper() or str(n).strip() in ("?", "-") for n in (g.get("away_name"), g.get("home_name"))):
            probs.append(f"{name}: a team isn't named yet")
        elif sm._int(g.get("ml_home")) is None or sm._int(g.get("ml_away")) is None:
            if str(g.get("stype")) == "3":           # (10/1 audit: three "if necessary" playoff games that were never
                print(f"SLATE CHECK (not held): {name}: no price - an 'if necessary' playoff game?", flush=True)
                continue                             # played held the 8 AM board till 8:38)
            if g.get("league") in ("ncaaf", "ncaab"):    # (10/2 audit: ~25 unpriced small-school games held every
                print(f"SLATE CHECK (not held): {name}: no price - a small-school game the books skip", flush=True)
                continue                                 # college Saturday's 8 AM board till 8:30)
            probs.append(f"{name}: no price from the books")
        elif g["id"] not in seen:
            why = skipped_why(g, now, games, model)      # (10/3: ten FCS / Ivy games the model barely knows - skipped on
            if why:                                      # purpose - held Saturday's 8 AM board till 8:47)
                print(f"SLATE CHECK (not held): {name}: {why}", flush=True)
                continue
            probs.append(f"{name}: priced but the engine never looked at it")
    days = (day.isoformat(), (day - timedelta(days=1)).isoformat())   # (10/1 audit: the real messages are "nfl
    bad = [e for e in (errors if errors is not None else sd.ERRORS)   # 2026-10-01: HTTP Error 500" - the old word
           if any(d in str(e) for d in days)                         # filter never matched one: today's / last
           or any(k in str(e).lower() for k in ("odds", "scoreboard", "schedule", "action network", "espn"))]   # night's
    probs += [f"data pull failed: {str(e)[:80]}" for e in bad[:5]]
    out = {"at": now.strftime("%Y-%m-%dT%H:%MZ"), "day": day.isoformat(), "games": len(todays),
           "looked_at": len([g for g in todays if g["id"] in seen]), "problems": probs}
    try:
        with open(SLATE_PATH + ".tmp", "w") as f:
            json.dump(out, f, indent=1)
        os.replace(SLATE_PATH + ".tmp", SLATE_PATH)
    except OSError:
        pass
    for x in probs:
        print(f"SLATE CHECK: {x}", flush=True)
    return probs


def data_gaps(games, cands, now):
    """🔎 NEVER FALSE INFO (the owner, 10/1: "North Texas is not 0-1, they're 2-2 ... we always have to have updated
    data"): every team on the slate, every sport - a college team we don't hold every game for this season, or a game of
    theirs from the last 10 days whose result never came in. {(league, team id): what's missing}. A team with a gap holds
    the board (the engine re-pulls) and never gets a pick: its read would run on half the picture."""
    import sports_breakdown_v24 as v24
    _t = v24._t
    fin, out = {}, {}
    stuck = {}                                               # (league, team) -> a priced real game of theirs from the last
    lo, hi = now - timedelta(days=10), now - timedelta(hours=8)   # 10 days still 'pre' - found in ONE pass over the games
    for x in games.values():                                 # (10/16 hoops readiness: one pass per SIDE over 200k games
        if x.get("status") == "pre" and (x.get("stype") or "?") in sd.REAL and x.get("ml_home") not in ("", None) \
                and lo < _t(x["start"]) < hi:                # was minutes on a 150-game college hoops day)
            for s_ in ("home", "away"):                      # (10/1: an "if necessary" playoff game that never got played
                stuck.setdefault((x.get("league"), x.get(s_)), x["start"][:10])   # never had a price - not a missing
    #   result; 10/9: a preseason game the feed never finalized is never a gap - it never moves a read, never holds a board)
    for c in cands:
        g = games.get(c["game_id"]) or {}
        lg = c["league"]
        for side in ("home", "away"):
            tid = g.get(side)
            if not tid or (lg, tid) in out:
                continue
            if lg in ("ncaaf", "ncaab"):
                if lg not in fin:
                    fin[lg] = [x for x in sm.finals(games, lg) if _t(x["start"]) < now]
                if not v24.seen_all(fin[lg], tid, _t(g["start"]), lg):
                    out[(lg, tid)] = f"{g.get(side + '_name')}: we don't hold all their games this season"
                    continue
            if (lg, tid) in stuck:
                out[(lg, tid)] = f"{g.get(side + '_name')}: no result for their {stuck[(lg, tid)]} game"
    return out


STATE_FAILS = []   # (10/1 audit) the inputs that failed to load this run - each loads on its own and the double
#                    check reports them (one failure used to leave every input after it empty, silently)


STALE_OPEN_PTS = 0.04   # the stored open vs the first price we saw that week: 4+ points of win % apart = a stale open
OPEN_FIXED = []         # this run's corrected opens (the factor check reports them)


def fix_opens(games, hist=None):
    """📈 THE REAL OPEN (10/2, the owner caught it: "how could Penn State open at -278?"). ESPN's college "open" can be
    a lookahead line from the summer (Penn State -278, now -142 - but -142 since the first price we saw 10/1, it never
    moved). Every upcoming game our line history tracked from at least 12 hours out gets its open set to the first
    price we saw that week when the stored one is 4+ points of win % off it - so no card, reason, dog angle or early
    play reads a summer line as 'sharp money moving'. Past games (the model's training) are never touched."""
    import sports_clv
    hist = sports_clv._hist() if hist is None else hist
    del OPEN_FIXED[:]
    for gid, rows in hist.items():
        g = games.get(gid)
        if not g or g.get("status") != "pre" or not rows:
            continue
        t0, h, a = rows[0][0], sm._int(rows[0][1]), sm._int(rows[0][2])
        if h is None or a is None:
            continue
        try:
            lead = (datetime.strptime(g["start"][:16], "%Y-%m-%dT%H:%M") - datetime.strptime(t0[:16], "%Y-%m-%dT%H:%M"))
        except (KeyError, ValueError):
            continue
        if lead < timedelta(hours=12):
            continue                                         # we only saw it late: the stored open may be the better one
        first = sm.market_p({"ml_home": h, "ml_away": a})
        cur = sm.market_p(g, open_line=True)
        if first is not None and (cur is None or abs(cur - first) >= STALE_OPEN_PTS):
            OPEN_FIXED.append(f"{g.get('away_name')} @ {g.get('home_name')}: open {g.get('ml_home_open') or '-'} -> {h}")
            g["ml_home_open"], g["ml_away_open"] = str(h), str(a)
    return OPEN_FIXED


def load_states(games):
    """Load every state the engine weighs, each on its own (a failure never blanks the rest); STATE_FAILS lists them."""
    try:
        fix_opens(games)                                     # (10/2: the real open before anything reads a line move)
    except Exception as e:                                   # noqa: BLE001
        print(f"open fix failed: {str(e)[:80]}")
    import sports_form
    import sports_coaches
    import sports_coach_changes
    iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    del STATE_FAILS[:]

    def ats():
        a_, m_ = sports_form.ats_states(games)
        ATS[0].clear(), ATS[0].update(a_), ATS[1].clear(), ATS[1].update(m_)
    steps = [("hot players", HOT_KEY, lambda: sports_form.hot_sides(games, sp.CACHE, iso)),
             ("team form", TEAM_STATE, lambda: sports_form.team_states(games, iso)),
             ("rest / back-to-backs", LAST_STARTS, lambda: sports_form.last_starts(games)),
             ("cover streaks", None, ats),
             ("season starts", SEASON_START, lambda: season_starts(games, datetime.now(timezone.utc))),
             ("coaches", COACH, lambda: sports_coaches.states(iso)),
             ("coach firings", FIRED, lambda: sports_coach_changes.recent(iso)),
             ("first-time coaches", FIRST_TIMER, lambda: sports_coach_changes.first_timers(games, iso)),
             ("dog studies' form", DOG_ST, lambda: sports_form.dog_states(games, iso)),
             ("hockey puck luck", PDO, lambda: sports_form.pdo_states(games, iso)),
             ("goalie save % slumps", SV_SLUMP, lambda: (str(t) for t in sports_form.sv_slump())),
             ("hockey 40+ shots against", OUTSHOT, lambda: sports_form.outshot_states(sp.CACHE.get("nhl") or [], iso))]
    for name, box, fn in steps:                          # (same order as before: PDO fills LAST_SV before sv_slump)
        try:
            if box is None:
                fn()
                continue
            box.clear()
            box.update(fn())
        except Exception as e:                               # noqa: BLE001 - one input failing never blanks the rest
            STATE_FAILS.append(name)
            print(f"{name} failed to load: {str(e)[:80]}", flush=True)


def _ts(x):
    try:
        return datetime.strptime(str(x)[:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
    except ValueError:
        return datetime(1970, 1, 1, tzinfo=timezone.utc)


def factor_check(games, cands, injuries, day, now, model=None):
    """🔎 THE DOUBLE CHECK, part 1 (the owner, 10/1: "every day before the engine posts there needs to be a check - make
    sure it's weighing every factor, every study"): every study's data actually loaded for the sports on today's slate.
    A missing piece holds the board (the engine re-pulls) until SLATE_LAST_TRY, then it posts and the log says what
    was missing. Adds the result to slate_check.json."""
    lgs = {c["league"] for c in cands}
    probs = [f"the {x} data failed to load" for x in STATE_FAILS]
    for lg in sorted(lgs):
        if lg in ("nfl", "ncaaf", "ncaab", "nba", "nhl", "mlb") and not any(k[0] == lg for k in DOG_ST):
            probs.append(f"{lg.upper()}: the last-result / form data (dog studies) didn't load")
        if lg in sports_form.B2B_LEAGUES and not any(k[0] == lg for k in LAST_STARTS):   # (rest data: hockey / hoops)
            probs.append(f"{lg.upper()}: the rest / back-to-back data didn't load")
        inj_lg = (injuries or {}).get(lg)
        if inj_lg is None or (not inj_lg and lg in sd.PRO):   # None = the pull failed; an EMPTY pro feed is one too (ESPN's
            probs.append(f"{lg.upper()}: the injury report didn't load")   # pro feeds always list somebody). An empty
        #                                                  college feed is real (ESPN carries ~3 college football teams and
        #                                                  no college hoops): those teams are UNKNOWN and get no pick anyway -
        #                                                  never a 30-minute hold on every college day (10/3 sweep)
    fb = [c for c in cands if c["league"] in ("nfl", "ncaaf") and c.get("market") == "ml"]
    if fb and not any("win_streak" in (c.get("dog_more") or {}) for c in fb):
        probs.append("football: the dog findings (bye, Monday night, streaks, coaches) didn't load")
    if any(c["league"] == "nfl" for c in cands):
        import sports_go4
        up = sports_go4.load().get("updated")
        try:
            stale = (now - datetime.strptime(up, "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)).days > 3
        except (TypeError, ValueError):
            stale = True
        if stale:
            probs.append("NFL: the 4th-down rates are missing or 3+ days old")
    # (the owner, 10/2: "did the engine have all the accurate, updated daily data across every aspect?")
    gids = {c["game_id"] for c in cands}
    stale = []
    for gid in gids & set(games):                           # the prices: every game priced by the books lately
        g = games[gid]
        try:
            t = datetime.strptime(str(g.get("odds_time"))[:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
            if now - t > timedelta(hours=12):
                stale.append(g.get("home_name") or gid)
        except ValueError:
            stale.append(g.get("home_name") or gid)
    if stale and len(stale) * 2 > len(gids & set(games)):                 # most of the slate unpriced = the odds pull failed: hold
        probs.append(f"{len(stale)} of {len(gids)} games without a fresh price (12h+): {', '.join(sorted(stale)[:4])}")
    elif stale:                                              # a few the books stopped listing: say so, never hold
        print(f"FACTOR NOTE: {len(stale)} game(s) priced 12h+ ago: {', '.join(sorted(stale)[:4])}", flush=True)
    late = [g for g in games.values() if g.get("league") in lgs and g.get("status") not in ("final", "void", "post")
            and g.get("ml_home") not in ("", None) and g.get("tbd") != "1"   # (10/3: three MLB "if necessary" Game 3s -
            and timedelta(hours=8) < now - _ts(g.get("start")) < timedelta(days=3)]   # never played, never priced - held
    #                                                      Saturday's board as 'recent games with no final score')
    if len(late) > 2:                                        # the scores: recent games still without a final
        probs.append(f"{len(late)} recent games have no final score yet (the form / rest / streak data is behind)")
    for lg in sorted(lgs & set(sp.ROLE)):                     # the players: QB / pitcher / goalie numbers loaded
        if not sp.CACHE.get(lg):
            probs.append(f"{lg.upper()}: the player stats (QB / pitcher / goalie) didn't load")
    out_ = [games[g] for g in gids if (games.get(g) or {}).get("league") in ("nfl", "ncaaf", "mlb")
            and str(games[g].get("indoor")) != "1"]
    if out_ and sum(str(g.get("wx_temp", "")) == "" for g in out_) > len(out_) / 2:   # the weather: outdoor games
        probs.append(f"the weather is missing for {sum(str(g.get('wx_temp', '')) == '' for g in out_)} of "
                     f"{len(out_)} outdoor games")
    priced = [games[g] for g in gids if g in games and games[g].get("ml_home")]
    if priced and sum(1 for g in priced if not g.get("ml_home_open")) * 2 > len(priced):
        probs.append(f"the opening lines are missing for {sum(1 for g in priced if not g.get('ml_home_open'))} of "
                     f"{len(priced)} games (the line movement can't be weighed)")
    if model is not None:                                    # the engine's own read: every sport's model loaded
        for lg in sorted(lgs):
            if not (model.get("params") or {}).get(lg):
                probs.append(f"{lg.upper()}: the engine's model for this sport didn't load")
    try:                                                     # the public splits: card lines only (nothing proven, so
        import sports_public                                 # they don't move a pick) - a note when they're old
        live = sports_public._load(sports_public.LIVE)
        have = [g for g in gids if g in live and sports_public.fresh(live[g], now)]
        if gids and games and len(have) * 2 < len(gids & set(games)):
            print(f"FACTOR NOTE: public splits fresh for only {len(have)} of {len(gids)} games - the cards skip the "
                  f"old ones", flush=True)
    except Exception:                                        # noqa: BLE001
        pass
    blind = sorted({g_.get(s_ + "_name") or g_[s_] for g_ in (games.get(x) for x in gids) if g_ for s_ in ("home", "away")
                    if g_.get(s_) and (injuries or {}).get(g_.get("league")) is not None
                    and not sd.covered(injuries[g_["league"]], g_["league"], g_[s_], g_.get(s_ + "_name", ""))})
    if blind:                                                # (10/2: ESPN's college feed listed 3 teams - the engine
        print(f"FACTOR NOTE: no injury report for {len(blind)} team(s) - no pick on their games: "   # never picks blind)
              f"{', '.join(blind[:8])}", flush=True)
    if OPEN_FIXED:                                           # (10/2: stale summer opens, fixed before the read)
        print(f"FACTOR NOTE: {len(OPEN_FIXED)} stale opening line(s) replaced by the first price we saw that week: "
              f"{'; '.join(OPEN_FIXED[:3])}", flush=True)
    nhl_ml = {}
    for c in cands:
        if c["league"] == "nhl" and c.get("market") == "ml":
            nhl_ml.setdefault(c["game_id"], []).append(c)
    hk = [min(pair, key=lambda c: c["odds"]) for pair in nhl_ml.values() if len(pair) == 2   # the favorites the weighing
          and min(c["odds"] for c in pair) < 0 and 100 <= max(c["odds"] for c in pair) <= DAILY_DOG_MAX]   # covers: a dog
    if hk and not any(c.get("w_p") is not None for c in hk):   # +100..+220 across (10/3 sweep: a lone -280 favorite had
        #                                                       no w_p by design and would have held the board)
        probs.append("NHL: the hockey favorites weren't weighed against the dog across the ice")
    try:
        cur = json.load(open(SLATE_PATH)) if os.path.exists(SLATE_PATH) else {}
        cur["factors"] = probs
        with open(SLATE_PATH + ".tmp", "w") as f:
            json.dump(cur, f, indent=1)
        os.replace(SLATE_PATH + ".tmp", SLATE_PATH)
    except (OSError, ValueError):
        pass
    for x in probs:
        print(f"FACTOR CHECK: {x}", flush=True)
    return probs


PICK_CHECK_PATH = os.path.join(sd.DATA, "pick_check.json")
PRICE_CLOCK = None      # (11/5: the board preview runs at a future 8:35 AM with TONIGHT's prices - it sets this to the real
#                         clock so the price-age check reads the age the prices really have; the live run leaves it None)
PRICE_FRESH_H = 6          # 🔎 11/4 AUDIT: a book price older than this on a game we post = the books stopped listing it
#                            (often for news) and the old number stayed in our file - never a pick off it
LAST_PICK_CHECK = []       # the last rule_check's per-pick report (tools/board_preview prints it)
_BLOWOUT_PTS = {"nfl": 17, "ncaaf": 21, "nba": 15, "ncaab": 15, "nhl": 3, "mlb": 5}


def _qb_same(a, b):
    """Two QB names the same man? (the checker's own lenient match - 'J. Knuth' = 'Jacob Knuth': the same last name and
    the same first initial; it does NOT lean on sports_players._starter_of, the matcher that missed Kansas St 10/31)."""
    def parts(x):
        x = sp._nm(x).split()
        return (x[0][:1], x[-1]) if x else ("", "")
    fa, la = parts(a)
    fb, lb = parts(b)
    return bool(la) and la == lb and fa == fb


def _last_final(games, lg, tid, before):
    best = None
    for x in games.values():
        if x.get("league") == lg and x.get("status") == "final" and tid in (x.get("home"), x.get("away")) \
                and str(x.get("start") or "") < before and (best is None or x["start"] > best["start"]):
            best = x
    return best


def pick_checks(pk, games=None, injuries=None, now=None, ctx=None, unit=None):
    """🔎 THE PRE-POST CHECK (11/4 AUDIT - the owner: "the engine posts picks on a mistake and it's actually a bug ... it
    wasn't looking at injuries or it wasn't looking at something right ... we lost money on a pick the engine should have
    never posted" + "a checker that checks over every pick ... not posted on a bug"). rule_check's old checks only read
    the RULES (price caps, one a game, units); none of them re-read the INPUTS a pick stands on, so South Dakota 11/4 (a
    floor play whose only two named reasons were bugs - "the stronger team" off the home edge at a 43% read, "rolling off
    a blowout win" over a non-D1 school) and Kansas St 10/31 (a 🔍 play with its starting QB questionable on Covers' page
    as "J. Knuth" - the starter matcher missed him, so the pick never waited) both passed. This re-reads each input on
    its own, independently of the code that built the pick: -> [(check, "pass" | "fail" | "warn", why)]. A "fail"
    pulls the pick (rule_check); a "warn" is a card note, logged. Unknown is never 'fine': a team the injury data doesn't
    cover, a price the books stopped listing, a college team we don't hold every game for -> fail."""
    ctx = ctx if ctx is not None else {}
    out = []
    leg = (pk.get("legs") or [{}])[0]
    lg, gid = leg.get("league"), leg.get("game_id")
    unit = (bool(units_for(pk)) and not pk.get("lean")) if unit is None else unit
    games = games or None                                    # (no slate handed in = only the leg's own checks)
    g = games.get(gid) if games is not None else None
    now = now or datetime.now(timezone.utc)

    def add(name, ok, why=""):
        out.append((name, "pass" if ok is True else ("warn" if ok == "warn" else "fail"), why))
    if games is not None:                                    # 1. the game is real, not started, not over
        if g is None:
            add("game", False, "the game isn't in our files")
            return out
        st = _ts(g.get("start"))
        add("game", g.get("status") == "pre" and st > now,
            "" if g.get("status") == "pre" and st > now else f"the game is {g.get('status')} / started {g.get('start')}")
    if pk.get("owner_post"):                                 # (the owner's own call - only the game check)
        return out
    dec, p = leg.get("dec"), leg.get("p")                    # 2. a read and a price at all
    sane = dec is not None and dec > 1 and p is not None and 0 < p < 1 and leg.get("odds") is not None \
        and not (games is not None and leg.get("market") == "ml" and leg.get("p_market") is None)
    add("read", sane, "" if sane else "no price / no read / no market number on the leg - every key input missing is never a pick")
    if g is not None:                                        # 3. the price is the books' current one
        t = str(g.get("odds_time") or "")
        if t:
            try:
                age = ((PRICE_CLOCK or now) - datetime.strptime(t[:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)).total_seconds() / 3600
            except ValueError:
                age = None
            add("price_fresh", age is not None and age <= PRICE_FRESH_H,
                "" if age is not None and age <= PRICE_FRESH_H else
                f"the book price is {'unreadable' if age is None else f'{age:.0f}h old'} - the books stopped listing it")
        if leg.get("market") == "ml" and g.get(f"ml_{leg.get('side')}") not in ("", None):
            try:
                cur = int(float(g[f"ml_{leg['side']}"]))
            except (TypeError, ValueError):
                cur = None
            if cur is not None and cur != leg.get("odds"):
                add("price_same", "warn", f"the pick says {leg.get('odds')}, the books now {cur}")
    if g is not None and injuries is not None and leg.get("market") != "total":   # 4. the injury data covers BOTH teams
        inj = injuries.get(lg)
        blind = [g.get(s_ + "_name") or g.get(s_) for s_ in ("home", "away")
                 if inj is None or not sd.covered(inj, lg, g.get(s_), g.get(s_ + "_name", ""))]
        add("injuries", not blind, "" if not blind else f"no injury data for {', '.join(map(str, blind))} - UNKNOWN, never healthy")
        if unit and inj and lg in ("nfl", "ncaaf"):          # 5. the starting QB (the last game's starter) on OUR side
            tid = g.get(leg.get("side"))
            st_ = sp.recent_starters(lg, tid, n=1) or set()
            try:                                             # (🏈 11/16: ...and the season's REGULAR, whoever threw last -
                reg_ = sp._regular_now(lg, tid)              #  Kansas St +200 went up 1u on 11/7 with Avery Johnson, 6
                if reg_:                                     #  starts, on the out list read as a backup)
                    st_ = set(st_) | {sp._nm(reg_)}
            except Exception:                                # noqa: BLE001 - the last starter alone, as before
                pass
            for r in sd._team_rows(inj, tid, leg.get("team") or "") or []:
                if str(r[1]).upper() != "QB" or not any(_qb_same(r[0], s_) for s_ in st_):
                    continue
                stt = str(r[2]).lower()
                if any(x in stt for x in sd.UNSURE) and not leg.get("waiting"):
                    add("qb", False, f"our starting QB {r[0]} is {r[2]} and the pick didn't wait on him")
                elif any(x in stt for x in ("out", "doubtful", "injured reserve", "suspended")) and not leg.get("key_out_me"):
                    add("qb", False, f"our starting QB {r[0]} is {r[2]} and the read never saw it")
    if unit and leg.get("waiting"):                          # 6. a unit play never posts while it waits on news
        add("waiting", False, "still waiting on: " + "; ".join(map(str, leg["waiting"]))[:120])
    if unit and lg == "nhl" and (leg.get("g_role_me") or leg.get("g_role_opp")):   # 7. the goalie page is today's
        try:
            fresh = bool(sports_goalies.load(now))
        except Exception:                                    # noqa: BLE001
            fresh = False
        add("goalies", fresh, "" if fresh else "the read used a goalie the starting-goalies page no longer backs (stale)")
    if g is not None and lg in ("ncaaf", "ncaab"):           # 8. college: we hold every game of both teams
        import sports_breakdown_v24 as v24
        fin = ctx.get(("fin", lg))
        if fin is None:
            fin = ctx[("fin", lg)] = [x for x in sm.finals(games, lg) if v24._t(x["start"]) < now]
        miss = [g.get(s_ + "_name") for s_ in ("home", "away") if not v24.seen_all(fin, g.get(s_), v24._t(g["start"]), lg)]
        add("college_games", not miss, "" if not miss else f"we don't hold all of {', '.join(map(str, miss))}'s games")
        if lg == "ncaab":                                    # 9. never a game against a non-D1 school
            d1 = ctx.get("d1", 0)
            if d1 == 0:
                d1 = ctx["d1"] = sm.ncaab_d1(fin)
            nd = [g.get(s_ + "_name") for s_ in ("home", "away") if d1 is not None and g.get(s_) not in d1]
            add("d1", not nd, "" if not nd else f"{', '.join(map(str, nd))} is not a D1 school")
    if pk.get("stack_play"):                                 # 9b. 🏀 the spread play's stack, added up again from the
        st_, n_ = ncaab_spread_stack(leg)                    # marks on the leg (never the number the pick was built on)
        ok_ = leg.get("market") == "spread" and lg == "ncaab" and st_ >= NCAAB_STACK_PLAY_MIN - 1e-9
        add("stack", ok_, "" if ok_ else f"the spread stack re-adds to {st_:+.2f} on {n_} weight(s) - under +{NCAAB_STACK_PLAY_MIN:.2f}")
    reasons = [str(r) for r in leg.get("reasons") or []]     # 10. every named reason is TRUE
    false = []
    if "the stronger team" in reasons:
        rd = max(p or 0, read_of(leg) or 0)
        if rd < 0.5 or (leg.get("elo_raw") is not None and leg["elo_raw"] <= STRONG_RAW):
            false.append(f"'the stronger team' with the read at {rd:.0%}" + (f", rated {leg['elo_raw']:+g} raw"
                                                                              if leg.get("elo_raw") is not None else ""))
    if "rolling off a blowout win" in reasons and g is not None:
        tid = g.get(leg.get("side"))
        lf = _last_final(games, lg, tid, g["start"])
        if lf is None:
            false.append("'rolling off a blowout win' with no last game on file")
        else:
            me = "home" if lf["home"] == tid else "away"
            try:
                mg = float(lf[f"{me}_score"]) - float(lf[f"{'away' if me == 'home' else 'home'}_score"])
            except (TypeError, ValueError):
                mg = None
            opp = lf["away" if me == "home" else "home"]
            d1 = ctx.get("d1") if lg == "ncaab" else None
            if mg is None or mg < _BLOWOUT_PTS.get(lg, 10):
                false.append(f"'rolling off a blowout win' - the last game was {'unread' if mg is None else f'{mg:+g}'}")
            elif lg == "ncaab" and d1 is not None and opp not in d1:
                false.append(f"'rolling off a blowout win' - over {lf.get(('away' if me == 'home' else 'home') + '_name')}, a non-D1 school")
    for rs in reasons:                                       # "opponent missing key players: QB X, RB X, WR Y" (11/4 -
        if not rs.startswith("opponent missing key players:") or g is None:   # E Michigan +110: C Michigan's QB Angel
            continue                                         # Flores had ALREADY MISSED their last game, and was listed
        who = [w.strip() for w in rs.split(":", 1)[1].split("(")[0].split(",") if w.strip()]   # twice, QB and RB)
        names = [w.split(" ", 1)[1] if lg in ("nfl", "ncaaf") and " " in w and w.split(" ", 1)[0].isupper() else w for w in who]
        oside = "away" if leg.get("side") == "home" else "home"
        why_ = []
        if len({sp._nm(n) for n in names}) < len(names):
            why_.append("one man counted twice")
        if lg == "ncaaf":
            import sports_absences as _sa
            old_ = [n for n in names if _sa.missed_lately(games, lg, g.get(oside), n, g.get("start") or "9", n=1)]
            if old_:
                why_.append(f"{', '.join(old_)} already missed their last game (no fresh hole in college)")
        if injuries is not None and injuries.get(lg) is not None:
            import sports_absences as _sa
            rows_ = sd._team_rows(injuries[lg], g.get(oside), g.get(oside + "_name") or "")
            gone_ = {_sa._nm(r[0]) for r in rows_ if _sa._gone(r[2])}
            off_ = [n for n in names if not _sa.match(n, gone_)]
            if off_:
                why_.append(f"{', '.join(off_)} not ruled out on today's report")
        if why_:
            false.append(f"'{rs}' - " + "; ".join(why_))
    for rs in reasons:                                       # "opponent drama: suspension" (11/11 - the Predators +114
        if not rs.startswith("opponent drama:"):             # floor play of 11/10: its ONLY named reason, on the Kings,
            continue                                         # off "Ottawa Senators F Hayden Hodgson suspended ...")
        ev = (leg.get("their_drama") or [{}])[0] or {}
        head, kind = str(ev.get("headline") or ""), rs.split(":", 1)[1].strip()
        names_ = ctx.get(("names", lg))
        if names_ is None:
            names_ = ctx[("names", lg)] = (league_team_names(games).get(lg, ()) if games is not None else ())
        why_ = None
        if not head:
            why_ = "no headline behind it"
        elif kind not in sports_news.headline_kinds(head):
            why_ = f"the headline doesn't say it: {head[:70]}"
        elif not sports_news.about(head, leg.get("opp") or "?", set(names_) | {leg.get("team") or ""}):
            why_ = f"the headline isn't about {leg.get('opp')}: {head[:70]}"
        if why_:
            false.append(f"'{rs}' - {why_}")
            leg["their_drama"] = []
    if false:
        leg["reasons"] = [r for r in (leg.get("reasons") or []) if not any(f"'{str(r)}'" in x for x in false)]
        left = [r for r in leg["reasons"]]
        rides = pk.get("gap") is not None or pk.get("ncaab_play") or pk.get("nba_fav") or pk.get("forced") or pk.get("stack_play") or pk.get("ncaab_max")   # (these ride
        #                                                  on their own read / gate, never on a named reason: the label
        #                                                  just comes off)
        named = pk.get("kind") == "dog" or (pk.get("kind") == "play" and (pk.get("floor") or pk.get("dog_play")))
        held = unit and ((named and not pk.get("forced")) or (not left and not rides))   # (a floor play / Dog / runner-up
        #                                                  dog is CHOSEN for its named reasons: one false = the choice
        #                                                  was made on a bug - South Dakota 11/4)
        add("reasons", not held, "; ".join(false) + ((" - the pick was chosen on it" if left else
                                                      " - and nothing true is left to stand on") if held else " (taken off)"))
    elif unit and pk.get("kind") == "play" and pk.get("floor") and not (leg.get("reasons") or []) \
            and (pk.get("date") or "") >= REASON_TRUTH_FROM:
        add("reasons", False, "a floor play with no named reason left on it (the card's truth rules took its last one "
                              "off) - no floor play without a named reason, ever")   # (11/16: the Chargers +185 shape)
    txt = " ".join([str(x) for x in leg.get("breakdown") or []] + [str(leg.get("why_line") or "")])   # 11. the card
    if g is not None and str(g.get("neutral")) in ("1", "True", "true"):   # (11/4: E Michigan "2-2 at home" at Ford Field)
        import re as _re
        hit = [str(x) for x in leg.get("breakdown") or [] if _re.search(r"\bat home\b|own building|home cooking|in their building", str(x), _re.I)
               and (leg.get("team") or "@@") in str(x)]
        if hit:   # (11/25: Texas St -108 sat HELD all morning over "already beat McNeese, 95-69 at home" - the owner's
            #          rule: a bad card line is rewritten or dropped, NEVER a pick held. The line comes off; the pick stands.)
            leg["breakdown"] = [x for x in leg.get("breakdown") or [] if str(x) not in hit]
            add("neutral_site", "warn", f"dropped a home line at a neutral site: {hit[0][:80]}")
    if g is not None and lg == "ncaaf" and str(g.get("stype")) == "3" and BOWL_NEWS_FROM \
            and (pk.get("date") or "") >= BOWL_NEWS_FROM:   # 🎓 12/16: a bowl sit-out is on no injury report - the news
        try:                                                 #    feed's opt-out / portal / draft headlines, NAMED (a note)
            bn = bowl_news_note(g, leg, games, ctx, now)
            if bn:
                add("bowl_news", "warn", bn)
        except Exception:                                    # noqa: BLE001 - a note, never a reason to stop a check
            pass
    try:
        import sports_owner_lingo as _ol
        bad = [w for w in _ol.NEVER if w in txt.lower()]
        if bad:
            add("card_words", "warn", f"words the owner never says: {', '.join(bad)}")
    except Exception:                                        # noqa: BLE001
        pass
    try:
        import sports_breakdown_v24 as _v
        if leg.get("why_line") and _v.LINE_MOVE.search(str(leg["why_line"])):
            add("one_liner", "warn", "the line under the pick talks line movement")
    except Exception:                                        # noqa: BLE001
        pass
    return out


BOWL_NEWS_FROM = "2026-12-17"   # 🎓 12/16 DAILY STUDIES S1-S3 (the owner's question on the South Alabama +154 bowl Dog; results/
#   studies/daily_1216/s_bowl.py): players who sit a bowl for the draft / the portal are on no injury report. Off the
#   box scores we hold (nearly all the 2023-25 bowls, each season down) a team's QB sits a bowl 20.8% of the time (12.1% of ordinary weeks), the lead back 18.4% (7.3%),
#   a top-2 catcher 19.7% (11.2%); the bowl side missing clearly MORE of its regulars (weight gap 3+, known only after
#   the game) won 14 of 47 where THE CLOSE expected 20.3 (z -2.0; ATS 19 of 47), the side whose QB sat while the other
#   one played 12 of 42 against 17.6 - where the same read on ordinary weeks is at its price (179 of 431 against 175.4;
#   120 of 313 against 119.7). The bowl price moves twice as far as an ordinary week's (the first fair look to the
#   close 4.5 points against 2.0; the day before to the close 2.2 against 1.2) and still does not have all of it. BUT A
#   BLIND BOWL DOG IS NOT A LOSER: every bowl dog +100..+350 is 59 of 153 against 53.5 at the day-before price, 73 of
#   174 against 62.1 at the first look, 75 of 212 against 75.0 at the close 2016-25 - so NO HOLD, no weight, no size:
#   nothing here says to stop betting bowls, it says who sits is worth knowing. From this Pacific day the pre-post
#   check NAMES the opt-out / portal / draft headlines ESPN's news feed holds on either side of a college football
#   POSTSEASON pick (sports_news.opt_out / bowl_news - kept 30 days under their own key) - a "bowl_news" NOTE in the
#   run log and pick_check.json. Facts and flags only: never a pick held, a price, a size, a read or a card line.
#   None = off. The next step is the owner's / a later study's: once real headlines are on file, a named regular (the
#   QB first) who a headline says sits may be read as "questionable" by the injury machinery - not built today.


def bowl_news_note(g, leg, games, ctx=None, now=None):
    """🎓 The opt-out / portal / draft headlines on file for the two sides of a bowl pick -> one line ("ours: ... ·
    theirs: ...") or "" (none on file - which is NOT 'nobody sits': the feed names only the stars)."""
    ctx = ctx if ctx is not None else {}
    news = ctx.get("bowl_news_file")
    if news is None:
        news = ctx["bowl_news_file"] = sports_news.load() or {}
    names_ = ctx.get(("names", "ncaaf"))
    if names_ is None:
        names_ = ctx[("names", "ncaaf")] = (league_team_names(games).get("ncaaf", ()) if games else ())
    side = leg.get("side")
    oside = "away" if side == "home" else "home"
    parts = []
    for word, sd_ in (("ours", side), ("theirs", oside)):
        evs = sports_news.bowl_news(news, g.get(sd_), name=g.get(sd_ + "_name") or "?", others=names_,
                                    today=(now.date() if now is not None else None))
        if evs:
            parts.append(f"{word} ({g.get(sd_ + '_name')}): " + " | ".join(
                f"{e['headline'][:90]} ({e['date'][5:]})" for e in evs[:3]))
    return ("🎓 bowl sit-out news - " + " · ".join(parts)) if parts else ""


def save_pick_check(iso, now, report, path=None):
    """data/sports/pick_check.json - the day's pre-post check: every pick that reached the check, each check pass /
    fail / warn, and why any was held (the owner's daily pre-board review reads it). Held picks also go into
    slate_check.json's problems (the hourly bug check reads that)."""
    path = path or PICK_CHECK_PATH
    try:
        cur = json.load(open(path)) if os.path.exists(path) else {}
    except (OSError, ValueError):
        cur = {}
    if cur.get("day") != iso:
        cur = {"day": iso, "picks": {}}
    for r in report:
        cur["picks"][r["key"]] = r
    cur["updated"] = now.strftime("%Y-%m-%dT%H:%MZ")
    cur["held"] = [f"{r['kind']} {r['team']} {r['odds']}: {r['why']}" for r in cur["picks"].values() if r["held"]]
    try:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path + ".tmp", "w") as f:
            json.dump(cur, f, indent=1)
        os.replace(path + ".tmp", path)
    except OSError:
        pass
    held = [r for r in report if r["held"]]
    if held:
        try:
            sc = json.load(open(SLATE_PATH)) if os.path.exists(SLATE_PATH) else {}
        except (OSError, ValueError):
            sc = {}
        probs = list(sc.get("problems") or [])
        for r in held:
            x = f"pick check held {r['kind']} {r['team']} {r['odds']}: {r['why']}"
            if x not in probs:
                probs.append(x)
        sc["problems"] = probs
        try:
            with open(SLATE_PATH + ".tmp", "w") as f:
                json.dump(sc, f, indent=1)
            os.replace(SLATE_PATH + ".tmp", SLATE_PATH)
        except OSError:
            pass
    return cur


def rule_check(picks, new, iso, games=None, day=None, now=None, injuries=None, report=None):
    """🔎 THE DOUBLE CHECK, part 2: every pick about to go up obeys the owner's rules - never past -150, no puck / run
    lines, one pick per game, a Lock / Dog always carries units, the Dog never past its cap, units only when the read
    beats the real price. A pick that breaks one is pulled before it posts (and the log says why). Also flags a
    Monday / Thursday NFL game left without its pick. Returns the problems."""
    probs, seen, n_on = [], {}, {}                          # (n_on: picks a game already carries - a twin is a pair)
    for p in picks:
        if p["date"] == iso and p["status"] != "waiting" and p not in new and p.get("kind") not in PARLAY_KINDS:
            for l in p["legs"]:
                seen[l["game_id"]] = p
                n_on[l["game_id"]] = n_on.get(l["game_id"], 0) + 1
    ctx, rep = {}, []
    price_rows = {}                                          # (🔁 11/23: one second-source price read per league a run)
    LAST_PICK_CHECK[:] = []
    for pk in list(new):
        l = (pk.get("legs") or [{}])[0]
        why = None
        try:                                                 # 🔎 11/4 AUDIT: the INPUTS first (pick_checks) - a pick
            chk = pick_checks(pk, games, injuries, now, ctx) if pk.get("kind") not in PARLAY_KINDS else []   # on missing /
        except Exception as e:                               # noqa: BLE001 - stale / false data never posts
            chk = [("checker", "fail", f"the check itself failed: {str(e)[:80]}")]
        fails = [(n, w) for n, r, w in chk if r == "fail"]
        if fails and pk.get("kind") == "night" and not pk.get("lean") and all(n == "waiting" for n, _ in fails) \
                and not lean_off(pk.get("date")):            # (🚫 12/25 lean sweep: no flip to a lean - the pick is held)
            pk["lean"] = True                                # (🏈 Monday / Thursday: the game still gets its pick - a
            pk.pop("lean_units", None)                       #  lean, no units, while it waits on news)
            l["tier"] = pk["tier"] = "lean"
            chk = [(n, "warn" if r == "fail" else r, w + (" - posted as a lean" if r == "fail" else "")) for n, r, w in chk]
            fails = []
        if fails:
            why = "pick check: " + "; ".join(f"{n} - {w}" for n, w in fails)
        rep.append({"key": f"{pk.get('kind')}|{l.get('game_id')}|{l.get('side')}|{l.get('market')}", "kind": posted_kind(pk),
                    "team": l.get("team"), "odds": l.get("odds"), "league": l.get("league"), "units": units_for(pk),
                    "lean": bool(pk.get("lean")), "held": bool(fails), "why": why or "",
                    "checks": {n: (r if not w else f"{r}: {w}") for n, r, w in chk}})
        if why:
            pass
        elif lean_gone_pick(pk):
            why = "a lean - leans are out of existence (the owner, 11/16 / 12/24)"   # (🚫 the backstop: the Eagles +6 of
            #                                                  12/24 went up as a one-game "pick" on a 49% read)
        elif l.get("market") == "ml" and (l.get("odds") or 0) < MAX_FAV:
            why = "past -150"
        elif l.get("league") in ("nhl", "mlb") and l.get("market") not in ("ml", "total"):
            why = "a puck line / run line"
        elif l.get("game_id") in seen and (not ncaab_twin(pk, seen[l["game_id"]]) or n_on.get(l["game_id"], 0) >= 2):
            why = "a second pick on a game we're already on"   # (11/4: the 🔍 college hoops gap play and the dog slot
            #                                                  may land on the SAME dog - both count, the owner's 10/4 rule)
        elif pk.get("kind") in ("lock", "dog") and not pk.get("lean") and not units_for(pk):
            why = f"a {pk['kind']} with no units"
        elif pk.get("kind") == "dog" and (l.get("odds") or 0) > DAILY_DOG_MAX:   # (10/2 audit: +220, the owner's 10/1
            why = "a Dog past its cap"
        elif pk.get("kind") == "lock" and not pk.get("lean") and not pk.get("owner_post") and l.get("market") == "ml" \
                and S6_LOCK_SKIP[0] <= (l.get("odds") or 0) <= S6_LOCK_SKIP[1] and (pk.get("date") or "") >= S6_FROM:
            why = "a Lock of the Day at -119..-101"          # (10/25 sweep: the 10/23 plan's band, checked at the gate too)
        elif pk.get("stack_play") and not ncaab_stack_play_ok(l):
            why = "a college hoops spread play under its stack / past its price"   # (🏀 11/11: +0.05+, 56% x the price > 1)
        elif pk.get("ncaab_max") and pk.get("kind") == "play" and not ncaab_max_play_ok(l):
            why = "a max play that doesn't pass the Lock test on its weighed read"   # (💎 11/16: 56%+, weighed over the price)
        elif pk.get("kind") == "play" and not pk.get("lean") and l.get("market") not in PLAY_MARKETS \
                and not pk.get("stack_play"):               # (11/11, the owner's OK: the ONE spread unit play)
            why = "a value play off the moneyline"          # (the owner, 10/9: value plays are MONEYLINE only)
        elif pk.get("kind") in ("play", "dog") and not pk.get("lean") and not pk.get("owner_post") \
                and (_units_base(pk) or 0) <= 0.5 and nba_half_dog_capped(l):
            why = f"an NBA ½u dog past +{NBA_HALF_DOG_MAX}"   # (11/11: +200..+350 lost 0 of 3 seasons in the replay)
        elif pk.get("kind") == "play" and not pk.get("lean") and l.get("market") == "ml" and not pk.get("owner_post") \
                and not (pk.get("gap") is not None or pk.get("dog_play") or pk.get("nba_fav") or pk.get("floor")
                         or pk.get("ncaab_play") or pk.get("forced") or pk.get("was_dog") or pk.get("ncaab_max")) \
                and l.get("odds", 0) < 100 and not value_edge_ok(l):
            why = f"a value play under {VALUE_EDGE_MIN:.0%} over its price"   # (11/11: the Bruins -142, 58.75% vs 58.68%)
        elif pk.get("kind") in ("play", "dog", "solo", "night") and not pk.get("lean") \
                and (l.get("odds") or 0) > DOG_DAY_MAX:
            why = f"a unit play on a dog past +{DOG_DAY_MAX}"   # (the owner, 10/10: dogs +100..+300, never past)
        elif pk.get("lean") and pricey_college_fav(l):
            why = (f"a {'hockey' if l.get('league') == 'nhl' else 'college'} favorite lean at -150..-130")   # (the owner,
            #                                                  10/10 - LEAN_NCAAF_FAV_BAND; the 10/28 hockey audit - LEAN_NHL_FAV_BAND)
        elif pk.get("ncaab_play") and not ((l.get("ncaab_read") or 0) * (l.get("dec") or 0) > 1):
            why = "a college hoops play whose whole read doesn't beat the price"   # (🏀 11/3: its read is ncaab_read)
        elif units_for(pk) and not beats_price(l) and (pk.get("date") or "") >= MONEY_CHECK_FROM \
                and (pk.get("kind") != "solo" or lean_off(pk.get("date"))) and not l.get("near_price") and not pk.get("ncaab_play") \
                and not pk.get("forced") and not pk.get("stack_play") \
                and not (pk.get("kind") == "play" and (pk.get("floor") or pk.get("nba_fav"))):   # (a one-game day's pick /
            #                                                  the always-a-Lock backup always carry units - the owner; 10/27:
            #                                                  a floor play is a thin edge by design and the NBA favorite play
            #                                                  rides the study weights on a read that starts AT the price)
            why = "units on a price its read doesn't beat"
        if why and now is not None and (pk.get("date") or "") >= NEVER_PULL_FROM and pk.get("posted") \
                and str(pk["posted"])[:16] < now.strftime("%Y-%m-%dT%H:%M"):
            #   📌 11/16, the owner: "Once a play is posted, it stays." A pick that was ALREADY UP before this run is
            #   never taken down by the check - it is flagged in the log and the pick-check file, and it stays.
            probs.append(f"flagged (posted - it stays) {pk.get('kind')} {l.get('team')} {l.get('odds')}: {why}")
            if rep:
                rep[-1].update(held=False, why="", flagged=why)
            seen[l.get("game_id")] = pk
            n_on[l.get("game_id")] = n_on.get(l.get("game_id"), 0) + 1
        elif why:
            probs.append(f"pulled {pk.get('kind')} {l.get('team')} {l.get('odds')}: {why}")
            new.remove(pk)
            if pk in picks:
                picks.remove(pk)
            if rep and not rep[-1]["held"]:
                rep[-1].update(held=True, why=why)
        else:
            seen[l.get("game_id")] = pk
            n_on[l.get("game_id")] = n_on.get(l.get("game_id"), 0) + 1   # (11/18: never a THIRD pick through the twin door)
        for n, r, w in chk:
            if r == "warn":
                print(f"PICK CHECK note: {l.get('team')} {l.get('odds')}: {n} - {w}", flush=True)
        if pk in new and games is not None and pk.get("kind") not in PARLAY_KINDS and not l.get("price_2nd"):
            # 🔁 11/23 DOUBLE-CHECKED, EVERY SOURCE: the price a pick posts at, looked up on a second plain source
            # (sports_verify - Action Network's consensus line, then BetRivers) and stamped on the leg. A price the
            # second source doesn't show is flagged loud (the run log, the pick check, the hourly health line) -
            # never a pick held for it.
            try:
                import sports_verify
                r2 = sports_verify.stamp(l, games, now, price_rows)
                if mark_solo_price(pk, l, r2, price_rows):   # 🧾 12/22 audit: no second source lists the game - 1u at most
                    print(f"   🧾 size cap: {l.get('team')} {l.get('odds')} - {units_for(pk):g}u (no second source lists "
                          f"this game - never above {SOLO_PRICE_CAP_UNITS:g}u)", flush=True)
                if r2 is not None and rep:
                    rep[-1]["checks"]["price_2nd"] = ("pass" if r2.get("ok") is True else
                                                      f"warn: {r2.get('why') or 'no second source'}")
                    say = sports_verify.words(l)
                    if say:
                        print(say, flush=True)
            except Exception as e:                           # noqa: BLE001 - the second look never blocks a pick
                print(f"price check failed: {str(e)[:60]}")
    LAST_PICK_CHECK[:] = rep
    if report is not None:
        report.extend(rep)
    probs += sizing_check(new)
    if games is not None and day is not None and day.weekday() in (0, 3) and not LEANS_GONE:   # 🚫 12/24 board check: with
        #   no leans (the owner, 11/16) a Monday / Thursday game gets a pick ONLY when it is a unit play, so a night game
        #   with no pick breaks no rule - the line fired every run of an empty Thursday (Texans @ Eagles, 12/24), a false alarm
        for gid in night_games(games, day, picks, now or datetime.now(timezone.utc)):
            if gid not in _straight_games(picks, iso):
                probs.append(f"Monday/Thursday NFL game {gid} has no pick yet")
    for x in probs:
        print(f"RULE CHECK: {x}", flush=True)
    return probs


def card_check(new, rep, games):
    """🧾 11/13 THE CARD CHECK (the owner: "These are bugs - this information and breakdowns, [we] cannot keep this crap
    up"): every new card's words vs its bet, its facts vs the game files, the lingo - rewritten before it posts
    (sports_card_check.pre_post). Never holds a pick; the pick check's report says what it fixed ("card")."""
    try:
        import sports_card_check
        fixed = sports_card_check.pre_post(new, games)
        for r in rep:
            r.setdefault("checks", {})["card"] = "pass"
        for k, n in (fixed or {}).items():
            for r in rep:
                if r.get("key") == k and n:
                    r["checks"]["card"] = f"fixed: {n} line(s) rewritten or dropped"
    except Exception as e:                                   # noqa: BLE001 - the words never block a post
        print(f"card check failed: {e}", flush=True)


def sizing_check(new):
    """🔎 THE SIZING CHECK (the owner, 10/2: "is our sizing system checked properly?"): every pick about to post carries
    the units the unit system says - a lean 0, a value play ½u, the Dog 1u, the backup Lock ½u, a Lock ½u-10u (½u on a
    thin edge), a one-game day's pick ½u+. Reports only (a Lock is never pulled - there's always a Lock)."""
    out = []
    for pk in new:
        if (pk.get("date") or "") < SIZING_FROM or pk.get("kind") in PARLAY_KINDS or not pk.get("legs"):
            continue
        l, u, k = pk["legs"][0], units_for(pk), pk.get("kind")
        want = None
        if pk.get("owner_post") and pk.get("units") is not None:
            want = (pk["units"], pk["units"])                # (10/29 sweep: the owner's post keeps HIS units - the
            #                                                   check flagged his 2u Wyoming against the Dog's 1u floor)
        elif pk.get("lean"):
            want = (0, 0) if k != "solo" else (0.5, UNIT_MAX)
        elif pk.get("units_posted") is not None and (pk.get("date") or "") >= KEEP_UNITS_FROM:
            want = (pk["units_posted"],) * 2                 # (11/11: a Dog upgrade keeps the units both were posted at)
        elif k in ("play", "lock") and pk.get("ncaab_max") and (pk.get("date") or "") >= NCAAB_MAX_PLAY_FROM:
            want = (ncaab_max_play_units(l),) * 2                  # 💎 (11/16: the college hoops max play, 2u; 1u before game 10)
        elif k == "play" and pk.get("stack_play"):
            want = (stack_play_units(pk),) * 2               # 🏀 (11/11: the college hoops spread stack play, ½u; 1u stamped stack_1u - 12/21)
        elif k == "play":
            want = (ncaab_play_units(pk),) * 2 if pk.get("ncaab_play") else (gap_units(pk), gap_units(pk)) if pk.get("gap") \
                else (NBA_FAV_UNITS, NBA_FAV_UNITS) if pk.get("nba_fav") \
                else (FLOOR_UNITS, FLOOR_UNITS) if pk.get("floor") \
                else (NHL_FAV_1U_UNITS,) * 2 if nhl_fav_1u(pk) \
                else (DOG_PLAY_SHORT_UNITS_1117,) * 2 if dog_play_2u(pk) \
                else (DOG_PLAY_SHORT_UNITS_1118,) * 2 if dog_play_1u(pk) else (PLAY_UNITS, PLAY_UNITS)   # (💰 11/17: the short hockey runner-up 2u; 11/18's 1u)
        elif k == "dog" and (pk.get("date") or "") >= SIZING_1031_FROM and l.get("league") != "nba":
            want = (dog_units(pk),) * 2                      # (10/30 sizing: the Dog by its price, thin or not)
        elif k == "dog":
            want = ((0.5, 0.5) if (pk.get("date") or "") >= THIN_HALF_FROM and thin_edge(l) and not pk.get("owner_post")
                    else (dog_units(pk),) * 2)             # (10/29 sweep: the thin-edge Dog IS ½u - units_for's rule since
            #                                                 10/24; the check still asked for the sport's 1u floor and
            #                                                 flagged every own-under hockey Dog, the Blue Jackets 10/29)
        elif k == "lock" and l.get("near_price"):
            want = (0.5, 0.5)
        elif k == "lock" and (pk.get("date") or "") >= SIZING_1031_FROM:
            want = (NCAAF_THIN_LOCK_UNITS_1117,) * 2 if thin_lock_1u(pk) \
                else (0.5, 0.5) if thin_edge(l) or l.get("backup_lock") else (lock_units_1031(l),) * 2   # (10/30 sizing; 💰 11/17: the college football thin Lock 1u)
        elif k == "lock":
            want = (0.5, 0.5) if thin_edge(l) else (0.5, LOCK_MAX_UNITS if (pk.get("date") or "") >= S6_FROM else UNIT_MAX)
        elif k in ("solo", "night") and (pk.get("date") or "") >= SIZING_1031_FROM and not pk.get("lean"):
            want = (solo_units_1031(pk),) * 2                # (10/30 sizing: never Kelly on the read)
        elif k in ("solo", "night"):
            want = (0.5, UNIT_MAX) if not pk.get("lean") else (0, 0)   # (10/25 sweep: the 5u max play, was 10)
        if want and pk.get("best") and (pk.get("date") or "") >= BEST_FROM and not pk.get("lean"):
            want = (max(want[0], best_min_units(pk)), max(want[1], best_min_units(pk)))   # ⭐ the engine's best pick: 1u at least (💰 11/17: 2u stamped)
        cap_ = audit_cap(pk)                                 # 🧾 12/22 audit: a size cap stamped at the post
        if want and cap_ is not None and not (pk.get("owner_post") and pk.get("units") is not None):
            want = (min(want[0], cap_), min(want[1], cap_))
        if want and not want[0] <= u <= want[1]:
            out.append(f"sizing: {k} {l.get('team')} {l.get('odds')} at {u:g}u - the unit system says "
                       f"{want[0]:g}u" + (f"-{want[1]:g}u" if want[1] != want[0] else ""))
    return out


def checker_selftest():
    """🧪 THE CHECKER CHECKS ITSELF (the owner, 10/2: "make sure our checker is working properly"): before every
    opening board it feeds the factor check and the sizing check made-up broken data, one problem at a time, and makes
    sure each one gets caught. A check that misses its problem is reported (and holds the board like any other).
    Never touches a real pick or a real file."""
    from datetime import date as _date
    now = datetime(2026, 10, 2, 15, tzinfo=timezone.utc)
    d = _date(2026, 10, 2)
    keep = (dict(DOG_ST), dict(LAST_STARTS), list(STATE_FAILS), sp.CACHE, SLATE_PATH)
    import tempfile
    globals()["SLATE_PATH"] = os.path.join(tempfile.mkdtemp(), "selftest.json")
    missed = []
    try:
        DOG_ST.clear(); LAST_STARTS.clear(); del STATE_FAILS[:]
        DOG_ST[("nba", "1")] = {"won": True}; LAST_STARTS[("nba", "1")] = ["x"]
        sp.CACHE = {"mlb": [{"player": "x"}]}
        G = {f"t{i}": {"league": "nba", "status": "pre", "start": "2026-10-02T23:00Z", "home_name": f"T{i}",
                       "odds_time": "2026-10-02T14:30Z", "ml_home": "-120", "ml_home_open": "-120"} for i in range(3)}
        cs = [{"league": "nba", "game_id": f"t{i}", "market": "ml", "odds": -120} for i in range(3)]
        inj = {"nba": {"1": []}, "mlb": {"1": []}}
        M = {"params": {"nba": {"trust": 1}, "mlb": {"trust": 1}}}
        quiet = lambda *a, **k: None                                       # noqa: E731
        import builtins
        pr, builtins.print = builtins.print, quiet
        try:
            if factor_check(G, cs, inj, d, now, model=M):
                missed.append("it flagged good data")
            cases = {
                ("a stale price", "fresh price"): lambda g, c, i, m: [x.update(odds_time="2026-10-01T10:00Z") for x in g.values()],
                ("a missing final score", "final score"): lambda g, c, i, m: g.update({f"y{k}": {"league": "nba", "status": "pre",
                                                                     "start": "2026-10-02T01:00Z", "ml_home": "-120"} for k in range(3)}),
                ("a missing injury report", "injury report"): lambda g, c, i, m: i.pop("nba"),
                ("missing form data", "dog studies"): lambda g, c, i, m: DOG_ST.clear(),
                ("missing rest data", "back-to-back"): lambda g, c, i, m: LAST_STARTS.clear(),
                ("a data load failure", "failed to load"): lambda g, c, i, m: STATE_FAILS.append("coaches"),
                ("no opening line (line movement)", "opening lines"): lambda g, c, i, m: [x.pop("ml_home_open") for x in g.values()],
                ("a sport's model missing", "model for this sport"): lambda g, c, i, m: m["params"].pop("nba"),
                ("missing player stats", "player stats"): lambda g, c, i, m: (c.append({"league": "mlb", "game_id": "m1", "market": "ml",
                                                                      "odds": -110}), DOG_ST.update({("mlb", "1"): 1}),
                                                            sp.CACHE.clear()),
            }
            for (name, word), breakit in cases.items():
                g2, c2, i2, m2 = copy.deepcopy(G), copy.deepcopy(cs), copy.deepcopy(inj), copy.deepcopy(M)
                DOG_ST.clear(); DOG_ST[("nba", "1")] = {"won": True}
                LAST_STARTS.clear(); LAST_STARTS[("nba", "1")] = ["x"]; del STATE_FAILS[:]
                sp.CACHE = {"mlb": [{"player": "x"}]}
                breakit(g2, c2, i2, m2)
                if not any(word in x for x in factor_check(g2, c2, i2, d, now, model=m2)):
                    missed.append(f"it missed {name}")
            leg = {"league": "nba", "game_id": "s", "market": "ml", "odds": 120, "team": "X", "p": 0.5, "own_p": 0.5}
            bad = [{"date": "2026-10-02", "kind": "play", "status": "open", "units": 3, "legs": [leg]}]
            real_units = globals()["units_for"]
            globals()["units_for"] = lambda pk: pk.get("units", 0)
            try:
                if not sizing_check(bad):
                    missed.append("it missed a value play at 3u")
                bad[0].update(kind="lean", lean=True, units=1)
                if not sizing_check(bad):
                    missed.append("it missed a lean with units")
            finally:
                globals()["units_for"] = real_units
        finally:
            builtins.print = pr
    except Exception as e:                                   # noqa: BLE001 - the self-test breaking is itself a problem
        missed.append(f"the self-test crashed: {str(e)[:80]}")
    finally:
        DOG_ST.clear(); DOG_ST.update(keep[0]); LAST_STARTS.clear(); LAST_STARTS.update(keep[1])
        STATE_FAILS[:] = keep[2]; sp.CACHE = keep[3]; globals()["SLATE_PATH"] = keep[4]
    out = [f"the checker is broken: {m}" for m in missed]
    for x in out:
        print(f"CHECKER SELF-TEST: {x}", flush=True)
    if not out:
        print(f"CHECKER SELF-TEST: all {len(cases) + 3} checks caught their problem", flush=True)
    return out


def note_board_crash(iso, err, now, path=None):
    """The board builder crashed: say so in slate_check.json (the hourly bug check reads it) - never silently."""
    path = path or SLATE_PATH
    print(f"BOARD CRASHED for {iso}: {type(err).__name__}: {str(err)[:160]} - the rest of the run still saves", flush=True)
    try:
        cur = json.load(open(path)) if os.path.exists(path) else {}
    except (OSError, ValueError):
        cur = {}
    cur["crash"] = {"day": iso, "at": now.strftime("%Y-%m-%dT%H:%MZ"), "error": f"{type(err).__name__}: {str(err)[:160]}"}
    try:
        with open(path + ".tmp", "w") as f:
            json.dump(cur, f, indent=1)
        os.replace(path + ".tmp", path)
    except OSError:
        pass


def preflight(games, model, now):
    """The 7 AM PT run: the same slate check an hour before the board, so a problem gets caught (and the hourly bug
    check flags it) before 8."""
    day = now.astimezone(PT).date()
    try:
        return slate_check(games, candidates(games, model, now, day, {}), day, now, model=model)
    except Exception as e:                                   # noqa: BLE001 - the check itself breaking is a problem
        return [f"the slate check crashed: {str(e)[:80]}"]


def post_board(games, model, picks, now, day, force=False):
    """Post the day's plays. A play goes up as soon as none of its games is waiting on news (a starting
    pitcher, a questionable QB/goalie...); otherwise its card says what it's waiting on, and at the latest
    DEADLINE_MIN before its first game it is posted from settled games only. force (SPORTS_POST_NOW) posts NOW even
    after the day's first game - it never skips a check: the slate / factor check, the injury hold, rule_check and the
    pre-post pick check all run the same (11/4 audit).
    A posted play is final. Returns the plays posted by this call."""
    iso = day.isoformat()
    local = now.astimezone(PT)
    if day != local.date() or local.hour < POST_FROM_HOUR_PT or iso in HOLD_DAYS:
        return []                    # game day only, from 8am PT - whoever calls (9/29: the quick grader posted the
    #                                  day's board at 12:21 AM when a game ended; the rule lives here now, for everyone)
    if not DOGS_ST:                  # no picks until the big underdog + favorite study has run
        print("holding the board: the big study hasn't run yet")
        return []
    upgrade_dog(picks, iso, now)     # 🐶 a better-value dog found after the board takes the Dog's spot (the owner, 10/8)
    pending = {p["kind"] for p in picks if p["status"] == "waiting" and p["date"] == iso}
    picks[:] = [p for p in picks if not (p["status"] == "waiting" and p["date"] <= iso)]   # rebuilt every run
    posted = {}
    for p in picks:                  # the latest play of each kind today (a graded one gets replaced below)
        if p["date"] == iso:
            posted[p["kind"]] = p
    first = first_start(games, day)
    started = first is not None and now >= first and not force and \
        any(p["date"] == iso and p["status"] != "waiting" for p in picks)   # (10/1 bug hunt: a 6:30 AM London NFL game
    #                                     or an 8:05 first pitch wiped out the whole opening board - Lock, Dog, leans)
    # the opening board goes up before the day's first game. After that, whenever a play is graded (it moves to the
    # results), a fresh one of the same kind goes up from the games that haven't started yet - picks all day long.
    todo = [k for k, _ in KINDS if (k not in posted and (not started or k in pending or k == "lock")) or   # (10/3, the
            #   owner: "if there's a Lock with games that haven't started yet, the 8 AM logic is irrelevant" - no Lock up
            #   yet = the engine keeps looking all day, games not started only; never forced. 10/1 bug check: a Lock
            (k in posted and posted[k]["status"] in ("won", "lost", "push"))]   # waiting on news vanished once the
    #                                                                             day's first game started)
    nights = night_games(games, day, picks, now)             # 🏈 Monday / Thursday football: a pick on every game
    full = all(sum(p["date"] == iso and p["kind"] == k and p["status"] != "waiting" for p in picks) >= cap
               for k, cap in (("play", MAX_PLAYS), ("lean", MAX_LEANS)))
    if not todo and not nights and full:
        return []
    injuries = {lg: sd.fetch_injuries(lg) for lg in sd.LEAGUES}
    qb_refresh(games, injuries, now)                         # 🏈 11/16: the QB call reads this run's injury report
    for g in games.values():
        if g["status"] != "pre" or not injuries.get(g["league"]):
            continue
        start = datetime.strptime(g["start"][:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
        if start.astimezone(PT).date() != day:
            continue
        inj = injuries[g["league"]]
        for side in ("home", "away"):
            g[f"inj_{side}"] = inj_count(g, side, injuries, day.isoformat())
    raw_cands = candidates(games, model, now, day, injuries)   # (the checks read every side the engine looked at)
    global LAST_RAW
    LAST_RAW = raw_cands                                     # (the dry-run preview's every-dog list - 10/5)
    all_cands = [c for c in raw_cands                        # (10/2: a game we have no injury report for
                 if not any("(not in our data)" in w for w in c.get("waiting") or [])]   # is off the table - never a
    #                                                  blind pick, and never a Lock / Dog left 'waiting' on a report that
    #                                                  never comes (Cal @ UNLV: Cal doesn't publish for non-conference)
    hold_memory(all_cands, model, now, iso)                  # (🩹 12/3: one clean read never clears an injury hold)
    susp_hold(all_cands)                                     # (🚫 12/6: a suspension since the last game = unknown)
    cands = [c for c in all_cands if not c.get("hurt")]      # (10/2: a side missing players the engine doesn't weigh
    for c in all_cands:                                      #  never carries units - a lean at most)
        if c.get("hurt_susp") and c.get("market") == "ml":
            print(f"   no units on {c['team']}: {c['hurt'][0]}")
        elif c.get("hurt") and c.get("market") == "ml":
            print(f"   no units on {c['team']}: missing {', '.join(c['hurt'][:4])}"
                  + (" (on the report last read, off it this one - a hold needs two clean reads in a row)"
                     if c.get("hurt_kept") else ""))
        elif c.get("hurt_weighed") and c.get("market") == "ml":
            print(f"   🏒 units stay on {c['team']}: missing {', '.join(c['hurt_weighed'][:4])} - none of them a top "
                  "ice-time man, a top scorer or the #1 goalie (weighed, never a block - 12/15)")
    try:                                                     # 🧪 the lead tracker (for Claude, not the dashboard)
        import sports_leads
        sports_leads.log(iso, cands, sys.modules[__name__])
        sports_leads.grade(games)
    except Exception as e:                                   # noqa: BLE001 - the tracker never blocks the board
        print(f"lead tracker failed: {str(e)[:80]}")
    opening = not any(p["date"] == iso and p["status"] != "waiting" for p in picks)
    ran_before = board_ran(model, iso)                       # 🚫 11/17 sweep: an earlier run already built today's board
    #                                                          (with no leans, a board can go up with NOTHING on it)
    if opening:                                              # 🔎 the opening board: nothing missed, nothing broken
        #                                                      (11/4 audit: SPORTS_POST_NOW's force skipped this whole
        #                                                       check - force means "post now", never "skip the checks")
        gaps = data_gaps(games, all_cands, now)               # (10/2: the checks read every side we looked at -
        probs = slate_check(games, raw_cands, day, now, model=model) + factor_check(games, raw_cands, injuries, day, now, model) + \
            checker_selftest() + \
            [f"data gap - {x}" for x in gaps.values() if "no result" in x]   # (a re-pull fixes a missing result;
                                                                                 # a small school's gap just gets no pick)
        if probs and (local.hour, local.minute) < SLATE_LAST_TRY:
            print(f"holding the board: the slate check found {len(probs)} problem(s) - the engine re-pulls and tries "
                  f"again (last try 8:30 PT)")
            return []
    note_board_ran(model, iso, now)                          # (past the slate check: this run builds the board)
    gaps = data_gaps(games, all_cands, now)                  # never a pick off half the picture (the owner, 10/1)
    if gaps:
        for x in gaps.values():
            print(f"DATA GAP (no pick on this game): {x}", flush=True)
        no_gap = lambda c: not any((c["league"], (games.get(c["game_id"]) or {}).get(s_)) in gaps   # noqa: E731
                                   for s_ in ("home", "away"))
        cands = [c for c in cands if no_gap(c)]
        all_cands = [c for c in all_cands if no_gap(c)]      # (10/2: the leans / backup Lock pool gets every filter too)
    ours = {}                                                # games we're already on today (any pick, graded or not):
    for p in picks:                                          # a new pick never takes the other team in them
        if p["date"] == iso and p["status"] != "waiting":
            for l in p["legs"]:
                ours.setdefault(l["game_id"], l["side"])
    try:                                                     # ⏰ ...or in a game we got in EARLY on (the owner, 9/30:
        import sports_early                                  # an early play can be a daily pick too - never against it)
        early_gids = set()
        early_stack_n = 0
        e_rows = sports_early.load().get("picks") or []
        for gid, side in early_sides(e_rows).items():
            ours.setdefault(gid, side)
            early_gids.add(gid)
        early_stack_n = sports_early.stack_night_count(e_rows, iso)   # 🌙 12/22: the night-before stack plays count
        #                                                               toward the night's cap
    except Exception as e:                                   # noqa: BLE001
        early_gids = set()
        early_stack_n = 0
        e_rows = []
        print(f"early plays (board side check) failed: {e}")
    cands = [c for c in cands if ours.get(c["game_id"], c["side"]) == c["side"]]
    all_cands = [c for c in all_cands if ours.get(c["game_id"], c["side"]) == c["side"]]
    relist_seen_ = {}                                        # 🗓️🔀 12/23 FABLE DECIDES: an NBA dog on its second night
    cands = relist_hold(second_night_hold(cands, now, model), games, now, seen=relist_seen_)   # waits for its report;
    all_cands = relist_hold(second_night_hold(all_cands, now, model, say=None), games, now, seen=relist_seen_)   # a game
    #                                                          ESPN re-listed with the prices left in their slots takes
    #                                                          no new play until a second source confirms them by team
    cands = core_board(cands)                                # 🎯 12/27 THE PROFIT OVERHAUL: football moneylines and NBA
    all_cands = core_board(all_cands, say=None)              # moneyline dogs are off the board (the tracker logged them above)
    settled = [c for c in cands if not c["waiting"]]
    elo = None
    used = {t for p in picks if p["date"] == iso for l in p["legs"] for t in l.get("bd_tags", [])}   # the board's memory
    used |= sports_breakdown.memory(picks, since=(day - timedelta(days=1)).isoformat())   # no phrase repeats on the
    #                                                     dashboard, and no 4-word run from today's or yesterday's write-ups
    new = []

    def dress(b):                                            # the posted legs: who's out, the write-up, the read
        nonlocal elo
        for leg in b["legs"]:
            g = games[leg["game_id"]]
            other = "away" if leg["side"] == "home" else "home"
            for key, side, name in (("outs", leg["side"], leg["team"]), ("opp_outs", other, leg["opp"])):
                leg[key] = card_outs(games, g, side, name, injuries)   # (10/16: the ones who play first)
                hw = side_holes(g, side, injuries)[0]    # 🧱 11/19: "both starting tackles out - backups protecting
                leg.pop("holes" if key == "outs" else "opp_holes", None)   # the QB" - said with the names (v24)
                if hw:
                    leg["holes" if key == "outs" else "opp_holes"] = hw
            elo = elo or sm.ratings(games, model)
            same = next((l for p in picks + new if p["date"] == iso for l in p["legs"]
                         if l.get("bv") == sports_breakdown.VERSION and _same_leg(l, leg) and l is not leg), None)
            if same:                                  # the same pick reads the same everywhere it shows up
                leg["breakdown"], leg["bd_tags"], leg["reasons"] = same["breakdown"], same.get("bd_tags", []), same.get("reasons", leg.get("reasons"))
                leg["why_line"] = same.get("why_line", "")
                leg["sold"], leg["why_key"] = list(same.get("sold") or []), same.get("why_key", "")   # (11/22: the sell tags too)
            else:
                leg["is_lean"] = bool(b.get("lean"))     # (10/23: a lean's one-liner keeps its no-units tone)
                leg["breakdown"] = sports_breakdown.breakdown(leg, games, elo, injuries, used)
            leg["public"] = sports_breakdown.public_side(leg, g)
            leg["bv"] = sports_breakdown.VERSION
            leg["key_seen"] = key_status(injuries.get(leg["league"]), g)       # who's in/out when we posted it
            try:
                leg["on_report"] = on_report(leg, g, injuries)               # (11/12: who the report had at posting)
            except Exception:                                                # noqa: BLE001
                pass
            card_extras(leg, g, injuries)                       # 🚑 who's out · 🏀 the roster read · 🥅 who's in net
            try:                                                # (🔁 11/23: what each injury claim stands on)
                source_check(leg, g, injuries)
            except Exception as e:                              # noqa: BLE001 - never blocks a card
                print(f"source check failed: {str(e)[:60]}")
            try:                                                # (🩹 12/26: the feed's own row on each man listed out)
                if INJ_SAID:
                    said_ = inj_said(leg)
                    if said_:
                        leg["inj_said"] = said_
            except Exception:                                   # noqa: BLE001 - a stamp never blocks a card
                pass
            try:                                                # (11/17: the report's word on every man the card names)
                leg["rep_status"] = card_report_status(leg, g, injuries)
                leg["men_side"] = men_sides(leg, g, injuries)
            except Exception:                                   # noqa: BLE001
                pass
            thru = {}
            try:                                                # (11/25: WHY a day-to-day key man did not hold the pick)
                thru = nba_through(g, injuries)
                if thru:
                    leg["through"] = thru
            except Exception:                                   # noqa: BLE001 - a log line, never a block
                pass
            print(f"   injuries seen for {leg['team']} vs {leg['opp']}: {leg['key_seen'] or 'no key players listed'}"
                  f" · ours out: {leg['outs'] or '-'} · theirs out: {leg['opp_outs'] or '-'}"
                  + (f" · did not wait on: {thru}" if thru else ""))

    # the owner: a day where NOTHING on the slate clears the value bar gets LEANS ONLY (own record, never ours) with a
    # note up top - we don't force picks just to have picks. Decided on the opening board, before anything's posted.
    lean_day = not any(p["date"] == iso and p["status"] != "waiting" for p in picks) and bool(cands) and \
        not any(make_board(all_cands).get(k) for k in ("lock", "dog", "solo")) and not plays(cands, ())
    if lean_day:
        print(f"{iso}: nothing clears the value bar - " + ("no leans either (LEANS_GONE)" if LEANS_GONE else "leans only today"))
    thin_dropped = None                                       # the Lock the no-thin-Lock rule took down today, if any
    for kind in todo:
        lock_game = posted["lock"]["legs"][0]["game_id"] if "lock" in posted and posted["lock"]["status"] == "open" else None
        replacing = kind in posted or lean_day                # the opening board is value only; replacements may lean
        if replacing and LEANS_GONE:                          # 🚫 11/17 sweep: a replacement is ALWAYS a lean - with no
            continue                                          # leans there is none (it wrote a card, used up the day's
        #                                                       wording and could leave a 'waiting on news' slot for a
        #                                                       pick that can never post)
        if kind in ("dog", "lock") and replacing:
            continue                                          # never a lean / replacement Lock or Dog of the Day (the
            #                                                   owner, 10/1: "if it's a lean, it's just a lean") - the
            #                                                   leans fill the board to BOARD_TARGET instead
        if replacing and sum(p["date"] == iso and (p.get("round") or 1) > 1 for p in picks) >= MAX_REPLACEMENTS:
            continue                                          # enough for today - accuracy over volume
        avoid = {l["game_id"] for p in picks if p["date"] == iso and p["status"] != "waiting" and p["kind"] not in ("eight", "four")
                 for l in p["legs"]}
        if early_one_side(iso):                               # 🧾 12/22 audit: ONE PLAY A SIDE reads the early box too -
            avoid |= early_gids                               #    a Lock / Dog never doubles a bet we already hold early
        fixed = {k: posted[k]["legs"] for k in ("lock", "dog", "two", "three")          # build on what's still up
                 if k in posted and posted[k].get("status") == "open" and posted[k].get("legs")}   # (never a graded one)
        best = make_board(cands, lock_game, allow_lean=replacing, avoid=avoid, fixed=fixed).get(kind)
        if not best and kind == "lock" and not replacing and FORCE_LOCK:   # (off since 10/2 - FORCE_LOCK) when
            best = make_board(all_cands, lock_game, avoid=avoid, fixed=fixed).get(kind) or last_lock(all_cands, avoid)   # every healthy side falls
            #                                                  short, the backup Lock can be a banged-up side - ½u,
            #                                                  its card names who's out (never a blind one)
        if kind == "lock" and best and iso >= NO_THIN_LOCK_FROM and thin_lock(best):
            if fb_thin_lock(best):                            # 🏈 11/16, the owner: in football a thin Lock-grade favorite
                print(f"   🏈 thin-edge football Lock: {best['legs'][0].get('team')} {best['legs'][0].get('odds')} - "   # IS the Lock, ½u
                      f"the Lock at {FB_THIN_LOCK_UNITS:g}u (the owner, 11/16)")
            else:
                print(f"   no thin-edge Lock: {best['legs'][0].get('team')} {best['legs'][0].get('odds')} - "
                      "a thin edge is never a Lock (the owner, 10/28)")
                thin_dropped = best["legs"][0]                # (10/29: the question box names THIS pick, not near_lock's)
                best = None
                if FB_THIN_LOCK_FROM and not replacing:       # 🏈 (the best by the Lock's order was another sport's thin
                    fb = make_board([c for c in cands if c.get("league") in LOCK_FOOTBALL], lock_game,   # favorite: football's
                                    avoid=avoid, fixed=fixed).get("lock")                               # best thin one is the Lock)
                    if fb and fb_thin_lock(fb):
                        print(f"   🏈 thin-edge football Lock: {fb['legs'][0].get('team')} {fb['legs'][0].get('odds')} - "
                              f"the Lock at {FB_THIN_LOCK_UNITS:g}u (the owner, 11/16)")
                        best = fb
            if best:
                best["legs"][0]["fb_thin_lock"] = True        # (the size rides on the leg: ½u, whatever the read does later)
        if replacing:                                         # a lean never repeats a game we're already on today
            if best and any(l["game_id"] in avoid for l in best["legs"]):
                best = None
            if not best and kind != "dog":                    # nothing clears the value bar: the likeliest LEAN instead
                best = lean([c for c in cands if c["game_id"] not in avoid], kind, taken=lock_game,   # (never a lean
                            floor=LEAN_DAY_MIN_P if lean_day and kind not in posted else None)        #  Dog - 10/1)
        if not best:
            continue
        deadline = min(_start(l) for l in best["legs"]) - timedelta(minutes=DEADLINE_MIN)
        if all(not l["waiting"] for l in best["legs"]):     # (11/4 audit: force no longer posts a pick waiting on news)
            b = best
        elif now >= deadline:
            b = make_board(settled, lock_game, allow_lean=replacing, avoid=avoid, fixed=fixed).get(kind)   # out of time: settled
            if not b:
                continue
        else:
            wait = sorted({w for l in best["legs"] for w in l["waiting"]})
            picks.append({"date": iso, "kind": kind, "status": "waiting", "legs": [], "waiting": wait[:3],
                          "deadline": deadline.strftime("%Y-%m-%dT%H:%MZ")})
            continue
        for leg in b["legs"]:                                 # (10/29 sweep: the label BEFORE the write-up - the card's
            leg["tier"] = ("lean" if (bool(b.get("lean")) or replacing) else "lock" if kind == "lock"   # bottom line
                           else dog_leg_tier(leg, iso) if kind == "dog" else leg_tier(leg))                #  reads it; it was set after dress(), so a Lock's first
        dress(b)                                              #  card had a value play's closer until the next rewrite)
        pk = {"date": iso, "kind": kind, "posted": now.strftime("%Y-%m-%dT%H:%MZ"),
              "round": sum(p["date"] == iso and p["kind"] == kind and p["status"] != "waiting" for p in picks) + 1,
              "legs": b["legs"], "dec": round(b["dec"], 4), "american": american(b["dec"]),
              "p_hit": round(b["p_hit"], 4), "stake": STAKE, "status": "open", "pnl": 0.0,
              "lean": bool(b.get("lean")) or replacing}     # a replacement (after a play's graded) is always a LEAN:
                                                            # the lock/value grades are the opening board's calls only
        for leg in pk["legs"]:
            leg["tier"] = ("lean" if pk["lean"] else "lock" if kind == "lock" else dog_leg_tier(leg, iso) if kind == "dog"
                           else leg_tier(leg))
            if pk["lean"]:                                    # no edge = no hype: an honest lean read
                leg["breakdown"] = sports_breakdown.lean_tone(leg.get("breakdown"), leg, f"{iso}{kind}")
        pk["tier"] = pick_tier({**pk, "tier": None})
        if kind == "lock" and not pk["lean"] and len(pk["legs"]) == 1 and iso >= NCAAB_MAX_PLAY_FROM and ncaab_max_play_ok(pk["legs"][0]) \
                and not ncaab_max_play_quit(picks) and not any(p["date"] == iso and p.get("ncaab_max") for p in picks):
            l_ = pk["legs"][0]                               # 💎 11/16: today's Lock IS the college hoops max play - the
            pk["ncaab_max"] = {"read": l_.get("w_p"), "p": l_.get("p"), "lock": True}   # label and its size ride on the Lock
            l_["ncaab_max"] = True
            ncaab_max_closer(pk)
            print(f"   💎 max play: the Lock of the Day {l_.get('team')} {l_.get('odds')} - {units_for(pk):g}u")
        if LEANS_GONE and is_lean_pick(pk):                  # 🚫 11/16: a slot with no unit play stays empty - never a lean
            continue
        picks.append(pk)
        posted[kind] = pk
        new.append(pk)
    if "lock" in todo and not started and not any(p["date"] == iso and p["kind"] == "lock" and p["status"] != "waiting" for p in picks):
        try:                                                  # no Lock today: what it would have been, and why not
            miss = lock_miss(cands, all_cands, thin=thin_dropped)   # (the question box answers "what would the Lock have been")
            if miss:
                save_lock_miss(iso, miss)
        except Exception as e:                               # noqa: BLE001 - never blocks the board
            print(f"lock miss not saved: {str(e)[:80]}")
    # 👑 THE OWNER'S CALLS (data/sports/owner_posts.json - 10/23, the owner: "post it 2 units" on Wyoming, kept off the
    # Dog spot by a 10-cent wobble): a pick he OK'd in chat, by game + side + kind + units, built and dressed like any
    # board pick (its read, its card, who's out) - once, only before its game starts, never against a side we're on.
    for req in owner_posts(iso):
        if any(p["date"] == iso and p.get("owner_post") == req["note"] for p in picks):
            continue
        c = next((c for c in raw_cands if c["game_id"] == req["game_id"] and c["side"] == req["side"]
                  and c.get("market") == req.get("market", "ml")), None)
        if c is None or _start(c) <= now or ours.get(c["game_id"], c["side"]) != c["side"]:
            continue
        if req["kind"] == "dog":
            dog_gate(c)                                      # (its dog read + score ride on the leg, like a gated Dog)
        b = {"legs": [c], "dec": c["dec"], "p_hit": c.get("dog_p") or c["p"]}
        dress(b)
        pk = {"date": iso, "kind": req["kind"], "posted": now.strftime("%Y-%m-%dT%H:%MZ"), "round": 1, "legs": b["legs"],
              "dec": round(b["dec"], 4), "american": american(b["dec"]), "p_hit": round(b["p_hit"], 4),
              "stake": STAKE, "status": "open", "pnl": 0.0, "lean": False, "midday": started,
              "owner_post": req["note"], "units": float(req["units"])}
        c["tier"] = "lock" if req["kind"] == "lock" else play_tier(c)   # (10/29: his play is VALUE, never LOCK-chipped)
        if c["tier"] in ("lean", "strong"):                  # (10/28, the owner: New Mexico St 1u said "slight lean" -
            c["tier"] = "value"                              #  a play with units is never labeled a lean)
        pk["tier"] = pick_tier({**pk, "tier": None})
        if pk["tier"] in ("lean", "strong"):
            pk["tier"] = "value"
        picks.append(pk)
        posted[req["kind"]] = pk
        new.append(pk)
    # 💰 THE UNIT PLAYS, STRAIGHT (the owner, 10/1) - then 🟡 the viewer leans. Each its own pick, one per game, never a
    # game we're already on today; a play waiting on news (a starter, a QB) goes up on a later run once it's settled.
    for kind, pool, cap in (("ncaabmax", ncaab_max_plays, NCAAB_MAX_PLAY_MAX_DAY),   # 💎 11/16: the college hoops max play - first,
                            #                                              so a ½u value play never takes its game
                            ("play", plays, MAX_PLAYS), ("gap", gap_plays, MAX_PLAYS), ("dogplay", dog_plays, DOG_PLAY_MAX),
                            ("ncaabplay", ncaab_play_plays, NCAAB_PLAY_MAX_DAY),   # 🏀 11/3-4: the college hoops slot plays -
                            #                                                       BEFORE the floor (11/4 daily check: the
                            #                                                       floor ranks dogs by score, so the ½u floor
                            #                                                       took the dog slot's best dog first and
                            #                                                       the 1u / 2u slot play was blocked by
                            #                                                       the one-pick-a-game rule; the floor is the
                            #                                                       board's fallback and fills AFTER the real
                            #                                                       plays - the slot plays count toward its 2)
                            ("stackplay", ncaab_stack_plays, ncaab_stack_play_cap(iso)),   # 🏀 11/11: the ½u college hoops
                            #                                                       SPREAD play (the stack +0.05+), 2 a night (3 from 11/15, 6 from 12/22)
                            ("nbafav", nba_fav_plays, MAX_PLAYS), ("nbafloor", nba_floor_plays, 1),
                            ("floor", floor_plays, FLOOR_MIN),
                            ("lean", viewer_leans, MAX_LEANS)):   # (10/24 audit: one dog_play a day, counted over the day's runs)
        if kind == "gap" and iso < GAP_FROM or kind == "dogplay" and (iso < DOG_PLAY_FROM or dog_play_quit(picks)) \
                or kind in ("nbafav", "nbafloor", "floor") and iso < FLOOR_FROM \
                or kind in ("nbafloor", "floor") and FLOOR_OFF_FROM and iso >= FLOOR_OFF_FROM \
                or kind == "nbafloor" and nba_floor_quit(picks) \
                or kind == "stackplay" and (iso < NCAAB_STACK_PLAY_FROM or not NCAAB_STACK_PLAY_ON or ncaab_stack_play_quit(picks)) \
                or kind == "ncaabmax" and (iso < NCAAB_MAX_PLAY_FROM or not NCAAB_MAX_PLAY_ON or ncaab_max_play_quit(picks)):
            continue                                         # (11/4, the owner: no daily minimum on any sport)
        today_ = [p for p in picks if p["date"] == iso and p["status"] != "waiting"]
        cap = ncaab_stack_play_cap(iso, picks, e_rows) if kind == "stackplay" else cap   # 🏀 12/23 FABLE DECIDES: no nightly
        #                                                      cap (its deep plays' judge reads the board + the night-before rows)
        twin = {}                                            # 🔍🐶 11/4: today's college hoops gap plays {game: side} -
        if kind == "ncaabplay":                                 # 🏀 a SLOT's room a day (one favorite, two dogs), each slot
            room_ = ncaab_play_room(picks, iso)                 # off on its own judge; the switch off = none
            if not room_:
                continue
            slot_on = {l["game_id"] for p in today_ if (p.get("ncaab_play") or {}).get("slot") == "dog" for l in p["legs"]}
            twin = {} if (TWIN_OFF_FROM and iso >= TWIN_OFF_FROM) else \
                {l["game_id"]: l["side"] for p in today_ if p.get("gap") is not None   # the dog slot may take the
                    for l in p["legs"] if l.get("league") == "ncaab"                        # SAME dog (never the other side)
                    and l["game_id"] not in slot_on}         # (11/18 daily check: ONCE - a game whose twin is already up
            #                                                  stays closed; re-opened every hourly run, the slot re-proposed
            #                                                  Charleston So +105 each hour, the rule check held it as a
            #                                                  second pick, and the slot's second dog of the night never posted)
            pool = (lambda cands_, used_, r_=room_, t_=twin: ncaab_play_plays(
                [c for c in cands_ if c["game_id"] not in t_ or c["side"] == t_[c["game_id"]]], used_, tuple(r_), r_))
        room = cap - sum(posted_kind(p) == kind for p in today_) - (early_stack_n if kind == "stackplay" else 0)   # (10/24 audit: a 🔍 / dog_play is saved as kind "play"
        #                                                        with its tag - counted by the tag, or the cap never bit)
        if kind == "ncaabmax":                                 # 💎 (a Lock of the Day carrying the label is the night's one)
            room = cap - sum(bool(p.get("ncaab_max")) for p in today_)
        if kind == "nbafloor":                                # 🏀 10/27, the owner: NBA unit plays - an NBA day with no NBA
            room = 1 - unit_plays_today(picks, iso, "nba")    # unit play gets the best NBA dog by score (score 0+), ½u
            if started and nba_started(games, day, now):      # (10/28: an early hockey / college tip never closes the NBA
                room = 0                                      #  floor - it posts till the first NBA game of the day tips)
        if kind == "floor":                                   # 💰 10/27, the owner: "at least ONE unit play per day" - the
            room = FLOOR_MIN - unit_plays_today(picks, iso)   # floor fills the board up to FLOOR_MIN unit plays (early plays
            if started:                                       # on today's games don't count: the BOARD carries the units)
                room = 0                                      # (the opening board's call, like the leans)
        if kind == "lean":                                    # leans only fill the board up to BOARD_TARGET picks
            room = min(room, BOARD_TARGET - sum(p["kind"] in STRAIGHT_KINDS for p in today_))
        if kind == "lean" and started:
            room = 0                                          # (10/1: leans go up with the opening board only - the
        #                                                       record is the start-of-day board, never topped up later)
        used = {l["game_id"] for p in today_ for l in p["legs"]}
        if twin:
            used -= set(twin)                                # (the gap play's game stays open to the dog slot - same side only)
        if early_one_side(iso):                               # 🧾 12/22 audit: ONE PLAY A SIDE reads the early box - no
            used |= early_gids                                #    board pick of any kind on a game we already hold early
        if kind in ("lean", "floor", "nbafloor"):             # (10/20, the owner: "Marshall is a lean and we also have
            used |= early_gids                                #  units on Marshall in an early play - this can't be": a
            #                                                   game we're already in early never gets a no-units lean;
            #                                                   10/27: nor a floor play - the early play is the bet there)
        if kind == "nbafloor" and NBA_FLOOR_SAYS and room > 0:   # 🏀 12/10: an NBA night with no NBA play says why
            try:
                why_ = nba_floor_why(cands, used)
                if why_ and not any(w.startswith("clears the floor") for _, _, w in why_):
                    print("   🏀 NBA floor: no play - " + "; ".join(f"{t} {o:+g}: {w}" for t, o, w in why_))
            except Exception:                                # noqa: BLE001 - a log line never stops the board
                pass
        for c in pool(all_cands if kind == "lean" else cands, used):
            if room <= 0:
                break
            if c["waiting"] and not (kind == "lean" and not waiting_on(games[c["game_id"]], injuries, maybe=False)):
                continue                                     # (a lean waits only on a verified starter - 10/2)
            if kind == "floor" and floor_fallback_off(iso) and (c.get("floor_fallback") or (
                    c.get("floor_score") if c.get("floor_score") is not None else -99) < FLOOR_SECOND_SCORE):
                print(f"   floor: {c.get('team')} {c.get('odds')} sits out - "     # 💰 12/27: no forced play on a thin day
                      f"{c.get('floor_fallback') or 'a dog score under ' + format(FLOOR_SECOND_SCORE, 'g')} (no fallback play from 12/28)")
                continue
            ms_ = floor_min_score(c, iso) if kind == "floor" else None   # 💰 12/28 the deep rebuild: a league's own floor
            if ms_ is not None and (c.get("floor_score") if c.get("floor_score") is not None else -99) < ms_:   # bar (OFF)
                print(f"   floor: {c.get('team')} {c.get('odds')} sits out - a dog score of {c.get('floor_score')} "
                      f"(a floor play here needs {ms_:g} or better - under it the dog only pays the vig)")
                continue
            if kind == "floor" and c.get("floor_fallback") and iso >= FLOOR_V2_FROM:   # 💰 10/29 (night): a dog that sits
                if unit_plays_today(picks, iso) >= FLOOR_FALLBACK_MIN:   # out the floor goes up only so the day has ONE
                    print(f"   floor: {c.get('team')} {c.get('odds')} sits out - {c['floor_fallback']}")   # unit play
                    continue
                print(f"   floor fallback: {c.get('team')} {c.get('odds')} - {c['floor_fallback']}, but the board has no unit play")
            if kind == "floor" and iso >= FLOOR_SCORE_FROM and (c.get("floor_score") if c.get("floor_score") is not None else -99) < FLOOR_SECOND_SCORE \
                    and unit_plays_today(picks, iso) >= FLOOR_FALLBACK_MIN:   # 💰 11/11: the floor's SECOND play needs a dog
                print(f"   floor: {c.get('team')} {c.get('odds')} sits out - a dog score of {c.get('floor_score')} "   # score of 0+
                      f"(under {FLOOR_SECOND_SCORE:g}) only goes up when the board has no unit play")
                continue
            if c.get("fill") and fill_hurt(games[c["game_id"]], c["side"], injuries):   # (10/2, the owner: "a lock,
                print(f"   fill lean on {c['team']} - missing {', '.join(fill_hurt(games[c['game_id']], c['side'], injuries)[:3])}")
                #                                      a dog and three leans, no matter what" - it goes up, named)
            b = {"legs": [c], "dec": c["dec"], "p_hit": c["p"], "lean": kind == "lean"}
            c["tier"] = "lean" if kind == "lean" else play_tier(c)   # (10/29 sweep: the card is written with its label -
            if kind in UNIT_PLAY_KINDS:                              #  (🏀 11/11: the spread play rides the stack - a
                c["tier"] = "value"                                  #   unit play's card never closes "a lean, no units";
                #   11/23: EVERY tagged unit play - the college hoops slot cards of 11/22-11/23 (Robert Morris, Nicholls,
                #   Indiana St) were written "Lean only" / "A lean" three days running and the card check had to rewrite
                #   each to a bare bottom line: the card was written before the play got its VALUE label)
            dress(b)                                                #  a VALUE PLAY never reads "Lock it in")
            pk = {"date": iso, "kind": "play" if kind in UNIT_PLAY_KINDS else kind, "posted": now.strftime("%Y-%m-%dT%H:%MZ"),
                  "round": 1, "legs": b["legs"],
                  "dec": round(b["dec"], 4), "american": american(b["dec"]), "p_hit": round(b["p_hit"], 4),
                  "stake": STAKE, "status": "open", "pnl": 0.0, "lean": kind == "lean"}
            if kind == "lean" and confident_lean(c):
                pk["lean_units"] = lean_units(c)
            leg = pk["legs"][0]
            leg["tier"] = "lean" if pk["lean"] else play_tier(leg)   # (10/29: a unit play is VALUE, never LOCK)
            if pk["lean"]:
                leg["breakdown"] = sports_breakdown.lean_tone(leg.get("breakdown"), leg, f"{iso}lean{c['game_id']}")
            pk["tier"] = pick_tier({**pk, "tier": None})
            if kind == "gap":                                # 🔍 its own kind of unit play, its own record
                pk["gap"], leg["tier"], pk["tier"] = leg.get("gap"), "value", "value"
            if kind == "stackplay":                          # 🏀 the college hoops spread stack (11/11): ½u, its own record
                pk["stack_play"] = {"stack": leg.get("spread_stack"), "n": leg.get("spread_stack_n"), "line": leg.get("line")}
                leg["tier"], pk["tier"] = "value", "value"
                if ncaab_stack_1u_ok(leg, iso, picks):       # 🏀 12/21 WEEKLY REVIEW: 3+ weights firing = 1u, stamped
                    pk["stack_1u"] = True                    #    at the post (a posted pick keeps its units)
                r_ = ncaab_stack_play_record(picks)
                print(f"   🏀 college hoops spread stack: {leg.get('team')} {leg.get('line'):+g} ({leg.get('odds')}) - stack "
                      f"{leg.get('spread_stack') or 0:+.2f} on {leg.get('spread_stack_n') or 0} weights, {units_for(pk):g}u; its record {r_['won']}-{r_['lost']} (judge at {NCAAB_STACK_PLAY_QUIT[0]})")
                pk["stack_play"]["nth"] = int(cap - room + 1)   # 🏀 12/23 FABLE DECIDES: its place in the night (the no-cap judge)
            if kind == "ncaabmax":                            # 💎 the college hoops max play (11/16): 2u, its own record
                pk["ncaab_max"] = {"read": leg.get("w_p"), "p": leg.get("p"), "own": round((leg["edge_own"] + 1) / leg["dec"], 4),
                                  "need": round(1 / leg["dec"], 4)}
                leg["tier"], pk["tier"], leg["ncaab_max"] = "value", "value", True
                ncaab_max_closer(pk)
                r_ = ncaab_max_play_record(picks)
                print(f"   💎 max play: {leg.get('team')} {leg.get('odds')} - the weighed read {leg.get('w_p'):.3f} vs {1 / leg['dec']:.3f} "
                      f"needed, {units_for(pk):g}u; its record {r_['won']}-{r_['lost']} (judge at {NCAAB_MAX_PLAY_QUIT[0]})")
            if kind == "dogplay":                            # 🐶 a Dog-of-the-Day-grade dog that isn't the Dog: ½u value
                pk["dog_play"], leg["tier"], pk["tier"] = True, "value", "value"
                if dog_play_short_2u(leg, iso):              # 💰 11/17 (max profit): a hockey runner-up at +100..+150
                    pk["dog_play_2u"] = True                 # is 2u, the Dog's own size - stamped (a posted play keeps its units)
                    print(f"   🐶 hockey runner-up dog: {leg.get('team')} {leg.get('odds')} - {DOG_PLAY_SHORT_UNITS_1117:g}u "
                          f"(the 11/17 max-profit size; past +{DOG_SHORT_MAX} stays ½u)")
                elif dog_play_short_1u(leg, iso):            # 💰 11/18 (the most-money study): a hockey runner-up at
                    pk["dog_play_1u"] = True                 # +100..+150 is 1u - stamped, so a posted play keeps its units
                    print(f"   🐶 hockey runner-up dog: {leg.get('team')} {leg.get('odds')} - {DOG_PLAY_SHORT_UNITS_1118:g}u "
                          f"(the 11/18 size - was ½u; past +{DOG_SHORT_MAX} stays ½u)")
            if kind == "nbafav":                             # 🏀 the NBA favorite play (10/27): 1u on the study weights
                pk["nba_fav"], leg["tier"], pk["tier"] = dict(leg.get("nba_fav_w") or {}), "value", "value"
            if kind in ("floor", "nbafloor"):                # 💰 the daily floor (10/27): ½u, a thin edge that says so
                pk["floor"], leg["tier"], pk["tier"] = {"dog_score": leg.get("floor_score"), "nba": kind == "nbafloor"}, "value", "value"
                if kind == "floor" and leg.get("floor_fallback"):
                    pk["floor"]["fallback"] = leg["floor_fallback"]   # (10/29 night: the one-a-day fallback, tracked)
            if kind == "ncaabplay":                            # 🏀 the college hoops slot plays (11/3-4): the favorite ½u,
                pk["ncaab_play"] = {"slot": leg.get("ncaab_slot"), "read": leg.get("ncaab_read"), "edge": leg.get("ncaab_edge"),
                                  "score": leg.get("ncaab_score"), "fired": list(leg.get("ncaab_fired") or []),
                                  "dog_read": leg.get("dog_read")}   # a dog 1u / 2u at a read of 6+ (ncaab_play_units)
                if leg.get("ncaab_slot") == "dog":           # 💰 11/17 sizing: 2u at a read of 5+ (12/18 on: no 2u - 12/17 FABLE) -
                    pk["ncaab_play"]["two_at"] = ncaab_slot_2u_read(iso)   # stamped, so a posted play keeps its units
                    if ncaab_road3(leg):                     # 🐶 11/17: a true road dog in on the road gate of 3 - ½u, stamped
                        pk["ncaab_play"]["road3"] = True
                leg["tier"], pk["tier"] = "value", "value"
                if leg.get("odds", 0) >= 100 and leg.get("ncaab_read") is not None:   # (11/4: a normal value play - the
                    leg["dog_p"], leg["dog_score"] = leg["ncaab_read"], leg.get("ncaab_score")   # card's units line reads the
                    #                                                  whole read the play rides on, like a gated Dog's)
            if LEANS_GONE and is_lean_pick(pk):              # 🚫 11/16: no leans
                continue
            picks.append(pk)
            new.append(pk)
            room -= 1
    for gid in nights:                                       # 🏈 the owner, 9/30: Monday and Thursday football ALWAYS
        if gid in _straight_games(picks, iso):               # get a pick - every game (two games = two picks); the
            continue                                         # engine's call, a lean is fine
        b = night_pick([c for c in all_cands if c["game_id"] == gid])   # (every NFL night game gets its pick - a
        #                                                  banged-up side can be its lean; night_pick sizes it)
        if not b:
            continue
        deadline = _start(b["legs"][0]) - timedelta(minutes=DEADLINE_MIN)
        if b["legs"][0]["waiting"] and now < deadline:
            continue                                         # waiting on news (a QB...): the next run looks again
        dress(b)
        leg = b["legs"][0]
        pk = {"date": iso, "kind": "night", "posted": now.strftime("%Y-%m-%dT%H:%MZ"), "round": 1,
              "legs": b["legs"], "dec": round(b["dec"], 4), "american": american(b["dec"]), "p_hit": round(b["p_hit"], 4),
              "stake": STAKE, "status": "open", "pnl": 0.0, "lean": bool(b.get("lean"))}
        if pk["lean"] and confident_lean(leg):
            pk["lean_units"] = lean_units(leg)
        leg["tier"] = "lean" if pk["lean"] else leg_tier(leg)
        if pk["lean"]:
            leg["breakdown"] = sports_breakdown.lean_tone(leg.get("breakdown"), leg, f"{iso}night{gid}")
        pk["tier"] = pick_tier({**pk, "tier": None})
        if LEANS_GONE and is_lean_pick(pk):                  # 🚫 11/16: no lean on a night game either
            continue
        picks.append(pk)
        new.append(pk)
    for d17 in mark_dogs_1117(new, iso):                      # 🐶 11/17: a college football Dog past +150 posted this run - 1u
        print(f"   🐶 college football Dog at {d17['legs'][0].get('odds')}: {units_for(d17):g}u (the 11/17 size - was ½u past +{DOG_SHORT_MAX})")
    for p17 in mark_profit_1117(new, iso):                    # 💰 11/17 max profit: a college football thin Lock posted this run - 1u
        print(f"   🔒 college football thin Lock {p17['legs'][0].get('team')} {p17['legs'][0].get('odds')}: {units_for(p17):g}u (the 11/17 max-profit size - was ½u)")
    mx = mark_max(new, picks, iso)                            # 💎 THE MAX PLAY (11/16): a hockey Dog posted this run on the
    if mx is not None:                                       # b2b spot at a dog score of 8+ - 3u, a label on the Dog
        print(f"   💎 MAX PLAY: {mx['legs'][0].get('team')} {mx['legs'][0].get('odds')} - dog score "
              f"{mx['legs'][0].get('dog_score')}, rested vs a back-to-back favorite - {units_for(mx):g}u")
    for r28 in mark_rebuild_1228(new, iso):                   # 🏒 12/28 the deep rebuild: a hockey favorite value play - 1u
        print(f"   🏒 hockey favorite value play {r28['legs'][0].get('team')} {r28['legs'][0].get('odds')}: {units_for(r28):g}u "
              f"(the 12/28 size - was ½u; the weighed read {r28['legs'][0].get('w_p'):.3f} vs {1 / r28['legs'][0]['dec']:.3f} needed)")
    for f21 in mark_fallback_1221(new, iso):                  # 🏒 12/21: a hockey Dog through the fallback posted this run - ½u
        print(f"   🏒 hockey Dog through the fallback {f21['legs'][0].get('team')} {f21['legs'][0].get('odds')} (dog score "
              f"{f21['legs'][0].get('dog_score')}, under the gate of {NHL_DOG_GATE:g}): {units_for(f21):g}u (the 12/21 size - was 2u)")
    for a22 in mark_audit_1222(new, iso):                     # 🧾 12/22 FULL AUDIT: the size caps, stamped at the post
        print(f"   🧾 size cap: {a22['legs'][0].get('team')} {a22['legs'][0].get('odds')} - {units_for(a22):g}u "
              f"({a22['cap_1222']['why']})")
    if opening and iso >= BEST_FROM:                          # ⭐ THE ENGINE'S BEST PICK (the owner, 11/4): the opening
        best = mark_best(picks, iso)                         # board's best unit play gets the star (1u at least)...
        if best is None and cands and iso < NO_FORCED_BEST_FROM:   # ...and (till 11/11) a day with no unit play at all posted the surest
            c = forced_best(cands, {l["game_id"] for p in picks if p["date"] == iso and p["status"] != "waiting"   # side, 1u
                                    for l in p["legs"]} | early_gids, iso)
            if c is not None and not (c["waiting"] and now < _start(c) - timedelta(minutes=DEADLINE_MIN)):
                b = {"legs": [c], "dec": c["dec"], "p_hit": c["p"]}
                c["tier"] = play_tier(c)
                if c["tier"] in ("lean", "strong"):
                    c["tier"] = "value"                      # (a play with units is never labeled a lean)
                dress(b)
                pk = {"date": iso, "kind": "play", "posted": now.strftime("%Y-%m-%dT%H:%MZ"), "round": 1, "legs": b["legs"],
                      "dec": round(b["dec"], 4), "american": american(b["dec"]), "p_hit": round(b["p_hit"], 4),
                      "stake": STAKE, "status": "open", "pnl": 0.0, "lean": False, "best": True, "forced": True}
                pk["legs"][0]["tier"] = "value"
                pk["tier"] = "value"
                best_closer(pk)
                picks.append(pk)
                new.append(pk)
                print(f"   ⭐ no unit play today - the forced best pick: {c.get('team')} {c.get('odds')} (the surest side, 1u)")
        elif best is not None:
            print(f"   ⭐ the engine's best pick: {best['legs'][0].get('team')} {best['legs'][0].get('odds')} - {units_for(best):g}u")
        else:                                                # (11/11, the owner's OK: no forced ⭐ - NO_FORCED_BEST_FROM)
            print("   ⭐ no best pick today - no unit play whose read beats its price (we don't force one)")
    if not opening or (LEANS_GONE and ran_before):           # 💰 a unit play added after the board went up (the owner,
        #   (🚫 11/17 sweep: ...or after an 8 AM board that went up EMPTY - the leans used to make every later add
        #    'not the opening board'; with none, the day's first play found at 11 AM rang nobody's phone)
        for pk in new:                                       # 10/1: the engine keeps checking the lines all day) - ONE
            if not pk.get("lean") and pk["kind"] in MIDDAY_KINDS:   # ping, once the dashboard shows it (sports_pings);
                pk["midday"] = True                          # leans never ping
    upgrade_dog(picks, iso, now)
    rep = []
    rule_check(picks, new, iso, games, day, now, injuries=injuries, report=rep)
    if opening and iso >= BEST_FROM and not any(p.get("date") == iso and p.get("best") for p in picks):
        best = mark_best(picks, iso)                         # (11/4 audit: the check pulled the ⭐ - the next best
        if best is not None:                                 #  unit play that passed takes it)
            print(f"   ⭐ the engine's best pick (after the check): {best['legs'][0].get('team')} - {units_for(best):g}u")
    card_check(new, rep, games)                              # 🧾 11/13: every new card's words checked before it posts
    if rep:
        held = [r for r in rep if r["held"]]
        print(f"PICK CHECK: {len(rep)} pick(s) checked, {len(held)} held"
              + "".join(f"\n   HELD {r['kind']} {r['team']} {r['odds']}: {r['why']}" for r in held), flush=True)
        save_pick_check(iso, now, rep)
    return new


MIDDAY_KINDS = ("play", "lock", "dog", "solo", "night")      # the unit plays a mid-day ping can be for
DOG_UPGRADE_GAP = 0.03   # the owner, 10/8 (the Predators +140 found after the 8 AM Flames Dog): "the best value dog should
#                          be the Dog of the Day" - a later dog play beating the Dog's value by 3+ points takes its spot


def dog_value(pk):
    """How far a posted pick's read beats the price it was posted at (the read its units ride on - read_of)."""
    leg = (pk.get("legs") or [{}])[0]
    r = read_of(leg)
    return r * pk["dec"] - 1 if r is not None and pk.get("dec") else None


def upgrade_dog(picks, iso, now):
    """🐶 The owner, 10/8: a dog value play posted after the board (both games not started) that the engine rates
    DOG_UPGRADE_GAP more value than the posted Dog of the Day becomes the Dog (1u) and the old Dog a value play (½u) -
    both still unit plays, nothing pulled. Returns the new Dog or None."""
    open_ = lambda p: p.get("date") == iso and p.get("status") == "open" and not p.get("lean") \
        and len(p.get("legs") or []) == 1 and now < _start(p["legs"][0])
    dog = next((p for p in picks if p.get("kind") == "dog" and open_(p)), None)
    if dog is None or dog_value(dog) is None or dog.get("owner_post"):   # (10/23: the owner's Dog stays his Dog)
        return None
    best = max((p for p in picks if p.get("kind") == "play" and open_(p) and p["legs"][0].get("market") == "ml"
                and not p.get("gap")                         # (10/17: a 🔍 play rides the raw read - never the Dog)
                and not p.get("owner_post")                  # (10/22: the owner's hand-posted play stays as he posted it)
                and not p.get("floor")                       # (10/29 sweep: a floor / NBA floor play never passed the Dog
                #                                               gate or the own-read rule - it is up on the dog score alone,
                #                                               ½u by design; promoting it made a score-0 dog a 1u-2u Dog)
                and DOG_MIN <= (p["legs"][0].get("odds") or 0) <= DAILY_DOG_MAX and dog_value(p) is not None),
               key=dog_value, default=None)
    if best is None or dog_value(best) < dog_value(dog) + DOG_UPGRADE_GAP:
        return None
    stamp = now.strftime("%Y-%m-%dT%H:%MZ")
    if iso >= KEEP_UNITS_FROM:                               # (11/11, the owner's OK: both keep the units they were
        for p in (dog, best):                                #  posted at - never re-sized hours after people bet them)
            if p.get("units_posted") is None:
                p["units_posted"] = units_for(p)
    dog["kind"], dog["was_dog"] = "play", stamp
    best["kind"], best["upgraded"] = "dog", stamp
    print(f"🐶 Dog of the Day upgraded: {best['legs'][0]['team']} (+{best['legs'][0]['odds']}, value "
          f"{dog_value(best):+.1%}) over {dog['legs'][0]['team']} ({dog_value(dog):+.1%}) - now a value play")
    return best


NIGHT_DAYS = (0, 3)            # 🏈 Monday, Thursday (Pacific) - every NFL game those days gets a pick (the owner, 9/30)
STRAIGHT_KINDS = ("lock", "dog", "solo", "night", "play", "lean")


def _straight_games(picks, iso):
    """Games already carrying a straight pick today (the Lock, the Dog, a one-game pick, a night pick)."""
    return {l["game_id"] for p in picks if p["date"] == iso and p["kind"] in STRAIGHT_KINDS and p["status"] != "waiting"
            for l in p.get("legs") or []}


def early_sides(early):
    """{game id: side} of our OPEN early value plays - a daily pick never takes the other side of one (the owner, 9/30).
    The 🌍 Europe under (side "under") took no side, so it never locks a game: both teams stay open to the board
    (10/5 sweep: it read as a side, and every pick on the London game would have been dropped)."""
    return {e["game_id"]: e["side"] for e in early
            if e.get("result") is None and e.get("side") in ("home", "away") and e.get("game_id")}


def night_games(games, day, picks, now):
    """NFL games on a Monday / Thursday (Pacific) not started yet with no straight pick on them yet."""
    if day.weekday() not in NIGHT_DAYS:
        return []
    have = _straight_games(picks, day.isoformat())
    out = []
    for g in games.values():
        if g.get("league") != "nfl" or g.get("status") != "pre" or (g.get("stype") or "2") not in sd.REAL:
            continue
        t = datetime.strptime(g["start"][:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
        if t.astimezone(PT).date() == day and t > now and g["id"] not in have:
            out.append(g["id"])
    return sorted(out, key=lambda k: games[k]["start"])


def night_pick(pool):
    """The engine's pick for one Monday / Thursday game: its best real play (value, likeliest first); none clears the
    bar - the likeliest side it isn't fighting, as a LEAN. Moneyline or spread, never past -150, never a trap."""
    pool = [c for c in pool if c["market"] in ("ml", "spread") and c["odds"] >= MAX_FAV and not c.get("trap")]
    real = [c for c in pool if good(c) and real_value(c) and leg_tier(c) in ("lock", "value") and not c.get("hurt")
            and (c["market"] != "ml" or own_beats(c))]   # (10/25 sweep: a night UNIT pick is a value play - the owner's
    #   10/18 rule, its OWN read over the price; a favorite carried by the weighed read alone was a unit pick here) (10/2 audit: a strong
    #   lean posted as a ½u unit play labeled LEAN) (10/1 bug hunt: the Steelers at -148 - 0.4 short of the
    if real:                                                 # price - went up labeled LOCK with 0 units)
        c = max(real, key=lambda c: (round(c["p"] * 50), c["edge"]))
        return {"legs": [c], "dec": c["dec"], "p_hit": c["p"]}
    if LEANS_GONE:                                           # 🚫 11/16: no leans - a night game with no unit play gets
        return None                                          #  no pick (the owner: leans out of existence)
    pool = [c for c in pool if not fighting(c)] or pool
    if not pool:
        return None
    c = stick(max(pool, key=lambda c: (lean_read(c), c["edge"])), pool)   # 📌 (10/5: the Falcons -> Saints flip; 11/12:
    #                                                          a spread side by its cover read WITH its studied weights)
    return {"legs": [c], "dec": c["dec"], "p_hit": c["p"], "lean": True}


GOALIE_CARD = False   # the owner, 10/6: "we don't need the in-net confirmation on the hockey picks" - the engine still
#                       weighs the confirmed / likely starter (sports_goalies), the card and the watch just don't say it


def key_status(inj, g, lineups=None):
    """{player: status} for every key player (QB / goalie / NBA rotation / a team's best bats) listed out or
    questionable in this game - and, once baseball's confirmed lineups are out, a star who isn't in his (9/29: the
    engine never knew Aaron Judge wasn't playing)."""
    out = {}
    for side in ("home", "away"):
        for n, pos, st in sd.team_key_out(inj, g[side], g[side + "_name"], g["league"]) + \
                sd.team_unsure(inj, g[side], g[side + "_name"], g["league"]):
            out[f"{n} ({g[side + '_name']}{' ' + pos if pos else ''})"] = st
        if g["league"] == "mlb" and lineups:
            lu = sd.lineup_for(lineups, g, side)
            listed = {k.split(" (")[0] for k in out}
            for n in (sd.team_stars(g[side + "_name"]) if lu else []):
                if n not in lu and n not in listed:
                    out[f"{n} ({g[side + '_name']})"] = "Not in the lineup"
    try:                                                     # 🥅 hockey: a CONFIRMED starter counts as a status too -
        if GOALIE_CARD:
            out.update(sports_goalies.watch_status(g))       # confirmed after we posted = an alert on the card
    except Exception:                                        # noqa: BLE001 - unknown stays unknown
        pass
    return out


def goalie_role_words(g, who):
    """' — their #1, 9 of their last 10 starts' (or ' — not their usual #1...') for a confirmed goalie named the way
    key_status names him: 'Name (Team G)'. '' when our box scores can't say."""
    try:
        name, team = who.rsplit(" (", 1)
        side = next(s for s in ("home", "away") if f"{g[s + '_name']} G)" == team)
        n1 = sports_goalies.number_one(sp.CACHE.get("nhl") or [], g[side], g.get("start") or "9")
        return sports_goalies._role_words(name, n1)
    except Exception:                                        # noqa: BLE001 - no fact = no words
        return ""


NTFY_TOPIC = os.environ.get("NTFY_TOPIC", "d503-live-7b1123")
DASH_URL = "https://d503therapper.github.io/autonomous-crypto-engine/sports/"


def _push(title, body, tag="ambulance"):
    """📲 A heads-up to phones: the dashboard's own 🔔 alerts (straight to our Worker) + the ntfy channel. Never blocks."""
    raw = None
    try:
        req = urllib.request.Request(f"https://ntfy.sh/{NTFY_TOPIC}", data=body.encode(), method="POST", headers={
            "Title": title.encode("latin-1", "ignore").decode("latin-1"), "Tags": tag, "Click": DASH_URL,
            "Priority": "high"})
        raw = urllib.request.urlopen(req, timeout=5).read()
    except Exception as e:                                   # noqa: BLE001
        print(f"   ntfy push failed: {str(e)[:60]}")
    return sd.web_push(raw, title, body)                     # 🔔 the dashboard's alerts - even if ntfy is down


LINE_ALERT = 0.03             # the money ran 3+ no-vig points away from our side since we posted it


def early_log_line(c):
    """The run log's line for a new early play (11/3 deep study: the old f-string read c['own'] / c['mkt'] - a total
    (🌍 the Europe under, ⛰️ the altitude over) has neither, so the KeyError skipped queue_pings for every play that run)."""
    if c.get("market") == "total":
        return f"early value play: {c.get('team')} ({c.get('odds')}) ({c.get('league')}, {c.get('spot')}, {c.get('opp')})"
    own, mkt = c.get("own"), c.get("mkt")
    tail = f"own {own:.0%} vs price {mkt:.0%}" if own is not None and mkt is not None else str(c.get("spot") or "")
    return f"early value play: {c.get('team')} {c.get('odds')} ({c.get('league')}, {tail})"


def line_watch(games, picks):
    """After a pick is up, keep watching its line every run (the owner's rule: the engine watches the line all day).
    If the money runs away from our side (the Astros, 9/29: -143 at the open, -123 by first pitch - they lost), say
    it loud on the card: where it was, where it is. The pick itself never changes on its own - the owner decides."""
    out = []
    for p in picks:
        if p["status"] != "open":
            continue
        for leg in p["legs"]:
            g = games.get(leg["game_id"])
            if not g or g["status"] != "pre" or leg.get("market") != "ml" or leg.get("p_market") is None:
                continue
            now = sm.market_p(g)
            if now is None:
                continue
            now_side = now if leg["side"] == "home" else 1 - now
            odds_now = sm._int(g.get(f"ml_{leg['side']}"))
            if leg["p_market"] - now_side >= LINE_ALERT and odds_now is not None:
                msg = (f"The money's running away from {leg['team']}: {fmt_american(leg['odds'])} when we posted, "
                       f"{fmt_american(odds_now)} now. We still riding — your call.")
                if not any(a.startswith(f"The money's running away from {leg['team']}") for a in leg.get("line_alerts", [])):
                    leg.setdefault("line_alerts", []).append(msg)
                    out.append(msg)
                    print(f"💸 line alert: {msg}")
    return out


LAST_REPORT = sd.__dict__.setdefault("LAST_REPORT", {})   # this run's injury report by league (the card audit's)


def injury_watch(games, picks, push=True):
    """After a pick is up, keep checking its game's injury report every run. If a key player's status changes (a
    questionable QB ruled out, a star goalie scratched...), push an alert and put it on the card. The pick itself
    never changes on its own - the owner decides."""
    legs = [l for p in picks if p["status"] == "open" for l in p["legs"]
            if l["game_id"] in games and games[l["game_id"]]["status"] in WATCH_STATUS and l["league"] in sd.INJ_LEAGUES]
    if not legs:
        return []
    injuries = {lg: sd.fetch_injuries(lg) for lg in {l["league"] for l in legs}}
    LAST_REPORT.clear()                                      # (11/17: the card audit reads this run's report - no
    LAST_REPORT.update(injuries)                             #  second pull - tools/card_audit.py via sports_dashboard.write)
    days = {games[l["game_id"]]["start"][:10] for l in legs if l["league"] == "mlb"}
    lineups = {}                                             # baseball's confirmed lineups (hours before first pitch)
    for d in days:
        lineups.update(sd.mlb_lineups(d))
    alerts = []
    for leg in legs:
        inj = injuries.get(leg["league"])
        if inj is None:
            continue                                         # no report this run: check again next run
        now_ = key_status(inj, games[leg["game_id"]], lineups)
        if "key_seen" not in leg:                            # posted before the watch existed: start from here
            leg["key_seen"] = now_
            continue
        wait = leg.setdefault("off_wait", {})
        for who in list(wait):
            if who in now_:
                wait.pop(who, None)                          # (back on the list: the gap was a feed hiccup)
        for who, st in now_.items():
            if leg["key_seen"].get(who) != st:
                msg = f"{who} is now {st.lower()} — our pick: {leg_label(leg)}"
                if st == "Confirmed in net":                 # 🥅 a goalie confirmed after we posted: his role too
                    msg = f"{who} is now confirmed in net{goalie_role_words(games[leg['game_id']], who)} — our pick: {leg_label(leg)}"
                if msg not in leg.setdefault("injury_alerts", []):
                    leg["injury_alerts"] = [x for x in leg["injury_alerts"] if not x.startswith(f"{who} is ")] + [msg]   # (11/18:
                    #   the newest word on a man replaces the old - the Blazers card said day-to-day AND off the report)
                    alerts.append(msg)
                    if push:
                        pass   # (on the card; no phone alert - the only alerts are live plus money bets)
        for who in set(leg["key_seen"]) - set(now_):
            if leg["key_seen"].get(who) == "Confirmed in net":
                continue                                     # (the page went stale / changed its mind: unknown again is
            #                                                  never "off the injury report"; a new starter gets his own line)
            # 🔁 11/23 DOUBLE-CHECKED (the accuracy audit: 5 of the 11/23 NBA cards' alerts said "Joel Embiid / Shai
            # Gilgeous-Alexander / Pascal Siakam ... is off the injury report" - each had gone from day-to-day to OUT
            # and sat). The key list only carries an NBA man while he is QUESTIONABLE; ruled out, he left the list and
            # read as "off the report". The report itself is asked before anything is said: still on it = his real
            # status, never "off".
            st_now = _report_word(inj, games[leg["game_id"]], who) if leg["key_seen"].get(who) != "Not in the lineup" else ""
            if st_now:
                wait.pop(who, None)
                if _rep_class(st_now) == "out" and _rep_class(leg["key_seen"].get(who)) != "out":
                    msg = f"{who} is now {st_now.lower()} — our pick: {leg_label(leg)}"
                    if msg not in leg.setdefault("injury_alerts", []):
                        leg["injury_alerts"] = [x for x in leg["injury_alerts"] if not x.startswith(f"{who} is ")] + [msg]
                        alerts.append(msg)
                continue
            if games[leg["game_id"]]["status"] != "pre":     # 🚑 11/18: after the tip ESPN's feed flaps (Avdija OUT at
                wait[who] = 1                                #  5:43 and 6:40 PM, gone at 6:14 / 6:26) - a man missing
                continue                                     #  from it is never "off the report" once the game is on
            if not wait.get(who):                            # 🚑 11/18 (the owner: "Deni is out, card says he is in"):
                wait[who] = 1                                #  Avdija dropped off ESPN's feed for ONE run, then came back
                continue                                     #  OUT - "off the report" now needs two runs in a row
            if second_still_lists(games[leg["game_id"]], str(who).split(" (")[0]):
                continue                                     # 🔁 12/28: another source still lists him - never "off"
            msg = f"{who} is off the injury report — our pick: {leg_label(leg)}"
            if msg not in leg.setdefault("injury_alerts", []):
                leg["injury_alerts"] = [x for x in leg["injury_alerts"] if not x.startswith(f"{who} is ")] + [msg]
                alerts.append(msg)
                if push:
                    pass   # (on the card; no phone alert)
        leg["key_seen"] = {**{w: leg["key_seen"][w] for w in wait if w in leg["key_seen"] and w not in now_}, **now_}
        for w in [w for w in wait if w not in leg["key_seen"]]:
            wait.pop(w, None)
    for a in alerts:
        print(f"🚑 injury alert: {a}")
    try:
        fresh_card_facts(games, legs, injuries)
    except Exception as e:                                   # noqa: BLE001 - the write-up check never blocks the run
        print(f"fresh card facts failed: {e}")
    return alerts


FRESH_CARD = True     # 11/12 (Victor, then the owner: "outdated information") - see fresh_card_facts


def second_listed(g):
    """🔁 12/28: the names the second source (not ESPN's feed) lists - out, doubtful, questionable, day-to-day - for
    either team of this game, on the last injury read. [] before SECOND_SRC_FROM or with no second source."""
    if not SECOND_SRC_FROM or (pt_day(g) or "") < SECOND_SRC_FROM:
        return []
    out = []
    book = sd.INJ_SRC.get(g.get("league")) or {}
    for s_ in ("home", "away"):
        for nm, src in book.get(str(g.get(s_))) or []:
            if any(k != "espn" and sd.status_class(v) for k, v in (src or {}).items()):
                out.append(nm)
    return out


def second_still_lists(g, name):
    """🔁 12/28 THE DEEP REBUILD: is the man still on ANY source's injury list for either team of this game (the
    second source's too)? Then nothing says "off the injury report" about him, whatever the feed dropped."""
    if not SECOND_SRC_FROM or (pt_day(g) or "") < SECOND_SRC_FROM:
        return False
    try:
        return any(sd.still_listed(g.get("league"), g[s_], g.get(s_ + "_name"), name) for s_ in ("home", "away"))
    except Exception:                                        # noqa: BLE001 - can't tell = the old answer
        return False


def _report_word(inj, g, who):
    """The report's status RIGHT NOW on a key man the watch names 'Name (Team POS)' - '' when he isn't on it."""
    nm = str(who or "").split(" (")[0]
    for s_ in ("home", "away"):
        for r in sd._team_rows(inj, g[s_], g[s_ + "_name"]):
            if r[0] and _on_list(nm, [r[0]]):
                return str(r[2])
    return ""


def _nm_key(name):
    """('cam skattebo', 'c', 'skattebo') - a name matched the way the report and the box scores both spell it."""
    p = sd._plain(name).split()
    return (" ".join(p), p[0][:1] if p else "", p[-1] if p else "")


def _named(entry):
    """The player in a card's who's-out entry: 'Cam Skattebo (RB)', 'RB Cam Skattebo', 'J.J. McCarthy (QB) questionable'."""
    s = str(entry or "").split(" (")[0].replace(" questionable", "").strip()
    w = s.split()
    if len(w) > 2 and w[0].isupper() and len(w[0]) <= 3:      # 'RB Cam Skattebo' (the absence penalty's form)
        s = " ".join(w[1:])
    return s


def _on_list(name, names):
    full, ini, last = _nm_key(name)
    for n in names:
        f2, i2, l2 = _nm_key(n)
        if full == f2 or (last == l2 and ini == i2):
            return True
    return False


def report_names(leg):
    """Every man the card lists out / questionable (its who's-out lists, the waiting list, the absence penalty's)."""
    posted = [_named(x) for k in ("outs", "opp_outs", "waiting") for x in leg.get(k) or []]
    posted += [_named(x) for x in leg.get("absent") or []]
    return list(dict.fromkeys(n for n in posted if n))


def on_report(leg, g, injuries):
    """The card's names that ARE on the injury report right now - stamped when the card posts, so a later run can
    tell 'came off the report' from 'never was on it' (sports.fresh_card_facts)."""
    inj = (injuries or {}).get(leg.get("league"))
    if not inj:
        return []
    listed = [r[0] for s_ in ("home", "away") for r in sd._team_rows(inj, g[s_], g[s_ + "_name"])]
    return sorted(n for n in report_names(leg) if _on_list(n, listed))


def _rep_class(status):
    """'out' (out / doubtful / injured reserve / suspended), 'q' (questionable / game-time / day-to-day) or ''."""
    t = str(status or "").lower()
    if any(x in t for x in sd.SHORT_TERM + sd.LONG_OUT):
        return "out"
    return "q" if any(x in t for x in sd.UNSURE) else ""


def card_report_status(leg, g, injuries):
    """🔄 11/17 THE BREAKDOWN SWEEP: {player: 'out' / 'q'} - the report's word, right now, on every man the card NAMES
    (its who's-out lists AND any line - the 🚑 line's questionable men, a 🏀 'game-time call', a 🌟 star 'in the
    lineup', a risk line). None when the league's report didn't come back. Stamped at posting (leg['rep_status']) and
    re-read every run until the game starts (fresh_card_facts): a status that MOVED is news the card has to say."""
    inj = (injuries or {}).get(leg.get("league"))
    if inj is None:
        return None
    body = " ".join(str(x) for x in (leg.get("breakdown") or []) + [leg.get("why_line") or "", leg.get("our_q") or "",
                                                                   leg.get("opp_q") or ""])   # (🔁 11/23: the header's ❓
    #   men - Darren Waller sat on the 11/22 Panthers card's questionable line and was never re-read: he played)
    named = report_names(leg)
    out = {}
    for s_ in ("home", "away"):
        for r in sd._team_rows(inj, g[s_], g[s_ + "_name"]):
            c = _rep_class(r[2])
            if c and r[0] and (r[0] in body or _on_list(r[0], named)):
                out[r[0]] = c
    try:                                                     # 🔁 12/28 THE DEEP REBUILD: a man the card names whom
        for nm in second_only(g, inj):                       # ONLY the second source lists (the feed is silent) reads
            hit = nm if nm in body or _on_list(nm, named) else _as_written(nm, body)   # questionable - the cautious
            if hit and hit not in out and not any(sd._same_man(hit, k) for k in out):   # word: never praised, never
                out[hit] = "q"                               # "in the lineup", an 🔄 Update line when it is news
    except Exception as e:                                   # noqa: BLE001 - the second look never breaks a card
        print(f"second-source card status failed: {str(e)[:60]}")
    return out


def second_only(g, inj):
    """🔁 12/28: the men of either team the second source lists out / doubtful / questionable / day-to-day (never just
    'probable') while the injury feed's rows do not carry them at all. [] before SECOND_SRC_FROM."""
    if not SECOND_SRC_FROM or (pt_day(g) or "") < SECOND_SRC_FROM:
        return []
    out = []
    book = sd.INJ_SRC.get(g.get("league")) or {}
    for s_ in ("home", "away"):
        rows = [r[0] for r in sd._team_rows(inj, g[s_], g.get(s_ + "_name"))]
        for nm, src in book.get(str(g.get(s_))) or []:
            if "espn" in (src or {}) or any(sd._same_man(nm, x) for x in rows):
                continue
            if any(k != "espn" and _rep_class(v) for k, v in (src or {}).items()):
                out.append(nm)
    return out


def _as_written(name, body):
    """A report's short spelling ('T. Young') as the card writes the man ('Trae Young') - '' when the card doesn't name
    him or two names on it could be his."""
    parts = sd._plain(name).split()
    if len(parts) < 2 or len(parts[0]) != 1:
        return ""
    hits = {m.group(0) for m in re.finditer(r"\b[A-Z][\w'.-]+ (?:[A-Z][\w'.-]+ )?[A-Z][\w'-]+(?: (?:Jr\.?|Sr\.?|II|III|IV))?", body or "")
            if sd._same_man(name, m.group(0))}
    return hits.pop() if len(hits) == 1 else ""


def qb_refresh(games, injuries, now=None):
    """🏈 11/16 (EVERY FACT TRUE): once this run's injury report is in, the quarterback call (sports_qb.call - the depth
    chart + the box scores + who's ruled out) is re-read for every upcoming football game and the key-player edge with
    it: a QB ruled out, questionable or no longer the chart's man carries no edge. Logs the calls (qb_calls.json)."""
    try:
        import sports_qb
        sports_qb.note_injuries(injuries)
        fb = [k for k, g in games.items() if g["league"] in sports_qb.LEAGUES and g["status"] != "final"]
        fresh = sp.key_edges(games, sp.CACHE, only=sports_qb.LEAGUES)
        for k in fb:
            sm.KEY_EDGE.pop(k, None)
        sm.KEY_EDGE.update(fresh)
        sports_qb.record(games, sp.CACHE, now)
    except Exception as e:                                   # noqa: BLE001 - never blocks the board
        print(f"qb refresh failed: {str(e)[:80]}")


def qb_names_on(leg, g, rows):
    """The quarterbacks a card's lines give numbers for: {name: 'home' / 'away'} (this season's starters of the two teams
    whose name sits in a line with a TD / pick / yards count)."""
    import re
    body = " ".join(str(x) for x in (leg.get("breakdown") or []) + [leg.get("why_line") or ""]
                    if re.search(r"\d+ TDs?, \d+ picks?", str(x)))
    out = {}
    if not body:
        return out
    floor = (g.get("start") or "")[:4] + "-07-01" if (g.get("start") or "")[5:7] >= "07" else str(int((g.get("start") or "2026")[:4]) - 1) + "-07-01"
    for r in rows[-6000:]:
        if r["start"] >= floor and str(r["team"]) in (str(g["home"]), str(g["away"])) and r["player"] in body:
            out[r["player"]] = "home" if str(r["team"]) == str(g["home"]) else "away"
    return out


NEW_OUT_LEAGUES = ("nba", "nhl")   # 🔄 11/17: a man ruled out after posting gets his own Update line - the pro hoops /
#   hockey cards list everyone out; football cards list only the regulars (college reports carry walk-ons - 10/3)


WATCH_STATUS = ("pre", "live", "in")   # 🚑 11/18 (the owner: "Deni is out, card says he is in"): a posted card's names
#   are watched until the game ENDS - a man ruled out at the tip still makes the card while people watch it live


GOALIE_YDAY_OK = True   # 🥅 12/20 board check (the ⭐ Ducks +120 2u card: "🥅 Oilers used Tristan Jarry yesterday afternoon -
#   Devon Levi (projected, not confirmed) gets this one." - then the goalie page confirmed Levi and the card said
#   "🔄 Update: Devon Levi is the Oilers goalie now, not Tristan Jarry." and LOST the 🥅 line: the watch reads every
#   goalie a 🥅 line names as the man the card said starts, and Jarry was only ever named as the man who played the
#   first game of the back-to-back). A goalie the card names ONLY as yesterday's man is no claim about tonight - no
#   "now, not" update, his line stays, and the page says the other man "confirmed in net". False = as before.
_GOALIE_YDAY = r"(?:last night|yesterday(?: afternoon)?|earlier today)"


def goalie_said_yday(body, nm):
    """Is this goalie on the card ONLY as the man who was in net for the first game of a back-to-back (the 11/19 🥅
    line: "X was in net for T last night, so it's Y ...", "T used X last night - Y ... gets this one.", "X played last
    night for T; Y ... is the next man up.")? One mention, in that shape = yes."""
    if not GOALIE_YDAY_OK or not nm or str(body).count(nm) != 1:
        return False
    import re
    n = re.escape(nm)
    return bool(re.search(rf"{n} was in net for [^.;]*?{_GOALIE_YDAY}|used {n} {_GOALIE_YDAY}|{n} played {_GOALIE_YDAY}", str(body)))


def added_sides(leg, g):
    """🧾 12/27: {man: 'home' / 'away'} for the men a card ADDED after it posted ("🔄 Update: X is out for the Magic
    too.") - the side read off the update line's own team name, else off men_side. A man with no side is left out."""
    import re
    out = {}
    names = {g.get("home_name"): "home", g.get("away_name"): "away"}
    said = {}
    for x in leg.get("fresh") or []:
        m = re.match(r"^🔄 Update: (.+?) is out for (?:the )?(.+?) too\.$", str(x))
        if m:
            said[m.group(1)] = names.get(m.group(2))
    for nm in leg.get("added_outs") or []:
        s_ = said.get(nm) or (leg.get("added_side") or {}).get(nm) or (leg.get("men_side") or {}).get(nm)
        if s_ in ("home", "away"):
            out[nm] = s_
    return out


def fresh_card_facts(games, legs, injuries):
    """🔄 THE CARD KEEPS UP WITH THE NEWS (11/12 - Victor: "One of the write ups has bad information ... outdated
    information", the owner: "Skattebo is playing" / "JJ is playing as well"). A card is written when it posts and its
    names stayed frozen all day: the 2u Blackhawks Dog said Colten Ellis, 'projected to start for the Sabres', couldn't
    keep the puck out - Ellis started the night before and ESPN moved the Sabres to Alex Lyon at 3:44 PM PT; the Giants
    night card had RB Cam Skattebo out and QB J.J. McCarthy questionable - both came off the report and played.
    Every run until the game starts: a man the card lists out / questionable who WAS on the report (stamped at posting,
    leg['on_report'], and every run after) and is OFF it now, and a goalie a
    🥅 / 🧱 line names who is no longer either side's starter, go on leg['stale']; leg['fresh'] says what changed and
    leg['inj_now'] is the side's 🚑 line as the report reads now. The dashboard drops every line naming a stale man and
    shows the update (sports_dashboard._breakdown). The pick, its units and its record never change - only the facts.
    A league whose report didn't come back this run is left alone (unknown is never 'healthy')."""
    if not FRESH_CARD:
        return
    for leg in legs:
        g = games.get(leg["game_id"])
        inj = (injuries or {}).get(leg["league"])
        if not g or g.get("status") not in WATCH_STATUS:
            continue
        stale, fresh = list(leg.get("stale") or []), list(leg.get("fresh") or [])
        offw = leg.setdefault("rep_off_wait", {})            # (11/18: off the report needs two runs in a row)
        stale_lines = list(leg.get("stale_lines") or [])
        confirmed_ = list(leg.get("confirmed") or [])
        gday = dict(leg.get("gameday") or {})                # 🟢 11/23: the game-day word on a man outranks the report
        if leg.get("src_notes") and inj is not None and sd.INJ_SRC.get(leg["league"]):
            left_ = [n_ for n_ in leg["src_notes"] if any(src_conflict(g, s_, n_.split(":")[0]) for s_ in ("home", "away"))]
            if left_ != leg["src_notes"]:                    # (🔁 the sources agree again: the health line stops
                leg["src_notes"] = left_                     #  naming him - the card's word stays the cautious one)
        if (leg.get("opp_out_soft") or leg.get("opp_out_single")) and inj is not None and SECOND_SRC_FROM \
                and leg.get("side") in ("home", "away") and sd.second_source_ok(leg["league"]):
            o_ = "away" if leg["side"] == "home" else "home"  # 🔁 12/28: an unsure "out" across that BOTH sources now
            rows_ = {sd._plain(r[0]): r for r in sd.team_injuries(inj, g[o_], g.get(o_ + "_name"))}   # carry is sure -
            for key_ in ("opp_out_soft", "opp_out_single"):  # the card may say it from here on
                if not leg.get(key_):
                    continue
                keep_ = [n_ for n_ in leg[key_]
                         if not (sd._plain(n_) in rows_ and out_is_sure(leg["league"], g, o_, rows_[sd._plain(n_)]))]
                if keep_ != leg[key_]:
                    print(f"🔁 two sources now ({leg.get('team')} card): "
                          f"{', '.join(n_ for n_ in leg[key_] if n_ not in keep_)} - out on both")
                    leg[key_] = keep_
        if inj is not None and leg["league"] in sd.INJ_LEAGUES:
            listed = [r[0] for s_ in ("home", "away") for r in sd._team_rows(inj, g[s_], g[s_ + "_name"])]
            if listed:                                       # (a report with nobody on it for either side: a hiccup -
                seen = set(leg.get("on_report") or [])       #  never 'cleared')
                listed = listed + second_listed(g)           # 🔁 12/28: a man the second source still lists is ON a list
                for nm in report_names(leg):
                    if nm in gday:
                        continue                             # (🟢 the inactives list / the box score already spoke)
                    if _on_list(nm, listed):
                        seen.add(nm)
                        offw.pop(nm, None)
                    elif nm in seen and nm not in stale and (not offw.get(nm) or g.get("status") != "pre"):
                        offw[nm] = 1                         # (11/18: one run off the list is maybe a feed hiccup;
                        #                                      after the tip the feed flaps - never "expected to play")
                    elif nm in seen and nm not in stale:     # ONLY a man the report HAD and dropped: a name the card
                        stale.append(nm)                     # got from the box scores (Kane / Vilmanis sat the last
                        fresh = [x for x in fresh if f"Update: {nm} is " not in x] + \
                            [f"🔄 Update: {nm} is off the injury report now."]   # (🔁 11/23: what the source says,
                        #   never stronger - "expected to play" was said of Adem Bona on 11/23 and he sat; the game-day
                        #   read below says "is active" / "is playing" when a source really shows it)   # games, never
                leg["on_report"] = sorted(seen)              # on the report) is never called 'playing' - that'd be false
                # 🔄 11/17 THE BREAKDOWN SWEEP (the owner: "false, outdated information of injuries and stuff ... always
                # accurate and up to date"): the check above only read the card's who's-out LISTS. Every man the card
                # names anywhere is re-read now - questionable -> OUT, out -> questionable, a man the card has playing
                # (a 🌟 star 'in the lineup', a 🏀 line) who is on the report now, a man off it - and a "full squad"
                # line comes off the minute the report lists anyone for that side.
                try:
                    now_st = card_report_status(leg, g, injuries) or {}
                    was = leg.get("rep_status")
                    side_of = {r[0]: s_ for s_ in ("home", "away") for r in sd._team_rows(inj, g[s_], g[s_ + "_name"])}
                    the_ = "the " if leg["league"] in sd.PRO else ""
                    if was is None:                          # (a card posted before 11/17: start from here, no update)
                        was = dict(now_st)
                    else:
                        for nm, c in now_st.items():
                            offw.pop(nm, None)
                            old = was.get(nm)
                            if old == c or nm in gday:
                                continue
                            tn = g[side_of.get(nm, leg["side"]) + "_name"]
                            if old is None and _on_list(nm, report_names(leg)):
                                was[nm] = c                  # (the card already lists him - its lists said so at posting)
                                continue
                            msg = (f"🔄 Update: {nm} is OUT now for {the_}{tn}." if c == "out" else
                                   f"🔄 Update: {nm} is questionable now for {the_}{tn}"
                                   + (" - not ruled out anymore." if old == "out" else "."))
                            if nm not in stale:
                                stale.append(nm)
                            fresh = [x for x in fresh if f"Update: {nm} is " not in x] + [msg]
                            was[nm] = c
                        for nm in [n for n in was if n not in now_st and n not in gday]:
                            if not _on_list(nm, listed):     # (off the report)
                                if not offw.get(nm) or g.get("status") != "pre":   # (11/18: Avdija - one run off
                                    offw[nm] = 1             #  ESPN's list, then OUT: wait for a second run before
                                    continue                 #  saying he plays; after the tip, never)
                                if nm not in stale:
                                    stale.append(nm)
                                fresh = [x for x in fresh if f"Update: {nm} is " not in x] + \
                                    [f"🔄 Update: {nm} is off the injury report now."]
                                was.pop(nm, None)
                    leg["rep_status"] = was
                    leg["men_side"] = men_sides(leg, g, injuries)
                    import sports_card_check as _cc
                    mine = [r for r in sd._team_rows(inj, g[leg["side"]], g[leg["side"] + "_name"])
                            if any(x in str(r[2]).lower() for x in sd.SHORT_TERM + sd.UNSURE)]
                    for x in leg.get("breakdown") or []:
                        if mine and _cc.HEALTHY.search(str(x)) and x not in stale_lines:
                            r = who_plays_first(g, leg["side"], mine)[0]
                            stale_lines.append(x)
                            fresh.append(f"🔄 Update: no more full squad for {the_}{g[leg['side'] + '_name']} - {r[0]} is "
                                         f"{'out' if _rep_class(r[2]) == 'out' else 'questionable'} now.")
                    # 🔄 11/17 (the owner on the Trail Blazers card: "We got to make sure all the injuries and the
                    # information is all correct"): a man ruled OUT after the card posted who the card never names
                    # (Donte DiVincenzo for the Timberwolves) is news too - one 🔄 Update line, either side, same
                    # filters as the card's own 🚑 line (short-term out, not season-long, not a man who sat lately).
                    named = list(report_names(leg)) + list(leg.get("added_outs") or []) + list(now_st) + list(was)
                    added = list(leg.get("added_outs") or [])
                    for s_ in (("home", "away") if leg["league"] in NEW_OUT_LEAGUES else ()):
                        for r in sd._team_rows(inj, g[s_], g[s_ + "_name"]):
                            if any(x in str(r[2]).lower() for x in sd.SHORT_TERM) and "season" not in str(r[2]).lower() \
                                    and not _sat_lately(g, s_, r[0]) and not _on_list(r[0], named) \
                                    and not any(r[0] in str(x) for x in fresh + list(leg.get("breakdown") or [])):
                                fresh.append(f"🔄 Update: {r[0]} is out for {the_}{g[s_ + '_name']} too.")
                                added.append(r[0])
                                leg.setdefault("added_side", {})[r[0]] = s_   # (🧾 12/27: fresh keeps 5 lines - the side stays)
                                named.append(r[0])
                    if added:
                        leg["added_outs"] = added
                except Exception as e:                       # noqa: BLE001 - never blocks the board
                    print(f"card report check failed: {str(e)[:60]}")
        try:                                             # 🟢 11/23 DOUBLE-CHECKED - GAME DAY (Victor: "It said Darren
            #   Waller was out for Panthers and he was playing"): the report keeps "questionable" on a man straight
            #   through a game he plays in - of the 15 men the 11/2-11/23 cards called questionable the card never said
            #   how ONE ended. Inside the game-day window every man the card has questionable or out is looked up on
            #   the game-day read (sports_gameday: the NFL inactives list, the live box score) and the card says what
            #   it shows - "is active" / "is starting" / "is playing", or OUT for a man on the inactives list. No
            #   source says = no word: he stays on the ❓ game-time line, never "out", never "playing".
            import sports_gameday
            other_ = "away" if leg.get("side") == "home" else "home"
            sides_ = dict(leg.get("men_side") or {})
            watch = {}
            for nm in [_named(x) for x in list(leg.get("outs") or []) + list(leg.get("absent") or [])]:
                watch[nm] = (leg.get("side"), "out")
            for nm in [_named(x) for x in leg.get("opp_outs") or []]:
                watch[nm] = (other_, "out")
            for nm, c in (leg.get("rep_status") or {}).items():
                if c in ("q", "out") and (c == "q" or nm not in watch):
                    watch[nm] = (sides_.get(nm) or (watch.get(nm) or (None,))[0], c)
            if TRUTH_1227:                                   # 🧾 12/27: the men the card added after it posted, and
                for nm, s_ in added_sides(leg, g).items():   #  their top scorer the 🪑 reason says sat the last game
                    watch.setdefault(nm, (s_, "out"))
                for x in fresh:                              # ... and a man the report dropped (questionable, then
                    if x.startswith("🔄 Update: ") and x.endswith(" is off the injury report now."):   # "off the report")
                        nm = x[len("🔄 Update: "):-len(" is off the injury report now.")]
                        watch.setdefault(nm, (sides_.get(nm), "off"))
                who_ = leg.get("opp_top_out_who")
                who_ = who_[0] if isinstance(who_, (list, tuple)) and who_ else who_
                if isinstance(who_, str) and who_ and leg.get("league") in ("ncaab", "nba") \
                        and any(who_ in str(x) for x in list(leg.get("breakdown") or []) + [leg.get("why_line") or ""]):
                    watch.setdefault(who_, (other_, "sat"))
            if TRUTH_1227:                                   # 🧾 12/27: a man the card had out whom the game-day read
                card_out_ = {_named(x) for k_ in ("outs", "absent", "opp_outs") for x in leg.get(k_) or []}
                for nm in [n_ for n_ in stale if n_ in card_out_                       # confirmed OUT is no stale
                           and gday.get(n_) in ("inactive", sports_gameday.NOT_DRESSED)]:   # name - the card's lines
                    stale = [x_ for x_ in stale if x_ != nm]   # about him stand (Evans: "active", then inactive)
            todo = [nm for nm in watch if nm and (nm not in gday or (GAMEDAY_REREAD_FROM and gday.get(nm) != "inactive"))
                    and (TRUTH_1227 or nm not in stale or watch[nm][1] == "q" or nm in gday)]   # (🔁 12/27: a man the game-day read
            #   called active is read again while the window is open - the newest word wins; Mike Evans read "active"
            #   off a list filed early, then sat)
            if todo and leg.get("side") in ("home", "away") and sports_gameday.due(g):
                got = sports_gameday.read(g)
                the_ = "the " if leg["league"] in sd.PRO else ""
                rs_ = dict(leg.get("rep_status") or {})
                for nm in todo:
                    side_, was_ = watch[nm]
                    w_ = None
                    for s_ in ([side_] if side_ in ("home", "away") else ["home", "away"]):
                        w_ = sports_gameday.word(got, s_, nm)[0]
                        if w_ == sports_gameday.NOT_DRESSED and (not TRUTH_1227 or side_ not in ("home", "away")):
                            w_ = None                        # (🧾 "not on the list" is a word only on a side we KNOW is his)
                        if w_:
                            side_ = s_
                            break
                    if not w_:
                        continue
                    if gday.get(nm) == w_:
                        continue                             # (the same word again: nothing new)
                    flipped = nm in gday                     # (🔁 12/27: an earlier game-day word is being corrected)
                    if was_ == "sat":                        # 🧾 12/27: the 🪑 man - only "he is playing tonight" is news
                        if w_ not in ("starting", "playing"):
                            continue
                        gday[nm] = w_
                        if nm not in stale:
                            stale.append(nm)
                        fresh = [x for x in fresh if f"Update: {nm} is " not in x] + \
                            [f"🔄 Update: {nm} is {w_} for {the_}{g[side_ + '_name']} tonight."]
                        continue
                    gday[nm] = w_
                    tn = g[side_ + "_name"]
                    if TRUTH_1227 and leg.get("injury_alerts"):   # 🧾 12/27: the game-day word retires an older ⚠️
                        left_ = [a_ for a_ in leg["injury_alerts"] if not str(a_).startswith((f"{nm} (", f"{nm} is "))]
                        if left_ != leg["injury_alerts"]:    #  alert about the same man - never two words on one man
                            leg["injury_alerts"] = left_
                    if w_ == sports_gameday.NOT_DRESSED:     # 🧾 12/27: a real, filed list with no entry that could be
                        said_off = any(f"Update: {nm} is off the injury report" in x for x in fresh)   # him - he's out
                        rs_[nm] = "out"
                        if was_ == "out" and not flipped and not said_off:
                            continue                         # (listed out and not dressed: confirmed, nothing to say)
                        if nm in stale and was_ == "out":
                            stale = [x_ for x_ in stale if x_ != nm]   # (he is OUT: the card's lines about him stand again)
                        elif was_ != "out" and nm not in stale:
                            stale.append(nm)                 # (a game-time man settled: off the ❓ line, the update shows)
                        fresh = [x for x in fresh if f"Update: {nm} is " not in x] + \
                            [f"🔄 Update: {nm} is not on the game-day roster for {the_}{tn} - he's out."]
                        offw.pop(nm, None)
                        continue
                    if w_ == "inactive":
                        if was_ == "out" and not flipped:
                            continue                         # (listed out and on the inactives list: confirmed)
                        if was_ == "out" and (flipped or (TRUTH_1227 and any(
                                f"Update: {nm} is off the injury report" in x for x in fresh))):
                            # (the earlier "active" / "off the injury report" line was wrong: take it off,
                            fresh = [x for x in fresh if f"Update: {nm} is " not in x] + \
                                [f"🔄 Update: {nm} is inactive for {the_}{tn} - he's out."]
                            rs_[nm] = "out"
                            if TRUTH_1227 and nm in stale:
                                stale = [x_ for x_ in stale if x_ != nm]   # (🧾 he is OUT: his lines stand again)
                            continue
                        msg = f"🔄 Update: {nm} is OUT now for {the_}{tn}."
                        rs_[nm] = "out"
                    else:
                        msg = f"🔄 Update: {nm} is {w_} for {the_}{tn}" + (" - he's not out." if was_ == "out" else ".")
                        rs_[nm] = "in"
                    offw.pop(nm, None)
                    if nm not in stale:
                        stale.append(nm)
                    fresh = [x for x in fresh if f"Update: {nm} is " not in x] + [msg]
                if rs_ != (leg.get("rep_status") or {}):
                    leg["rep_status"] = rs_
            if gday != (leg.get("gameday") or {}):
                leg["gameday"] = gday
        except Exception as e:                               # noqa: BLE001 - never blocks the board
            print(f"game-day check failed: {str(e)[:60]}")
        if TRUTH_1227 and (inj is not None or leg.get("gameday")):   # 🧾 12/27: when this card's words were last re-read
            leg["facts_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")   # (the audit + the merge read it)
        pre = g.get("status") == "pre"                   # (11/18: after the tip only the injury report keeps watching -
        #                                                  the QB call / goalie projection are pre-game reads)
        if pre and leg["league"] in ("nfl", "ncaaf"):       # 🏈 11/16: a quarterback the card gives numbers for who is
            rows = sp.CACHE.get(leg["league"]) or []         # no longer the engine's call (ruled out, questionable, the
            try:                                             # chart moved on) comes off the card with an update line
                import sports_qb
                if rows and pt_day(g) >= sports_qb.QB_CHART_FROM:
                    sports_qb.note_injuries(injuries)
                    for nm, side_ in qb_names_on(leg, g, rows).items():
                        c = sports_qb.call(rows, leg["league"], g[side_], g["start"], team_name=g.get(side_ + "_name") or "")
                        if c["name"] and sports_qb.same(c["name"], nm):
                            continue
                        mine_ = [x for x in fresh if x.startswith((f"🔄 Update: {nm} is OUT now", f"🔄 Update: {nm} is questionable now"))]
                        if nm in stale and not mine_:
                            continue
                        fresh = [x for x in fresh if x not in mine_]   # (11/17: the report check's plain line gives way
                        if nm not in stale:                            #  to this one - it names who's the quarterback now)
                            stale.append(nm)
                        why_ = {"out": "is ruled out", "questionable": "is questionable"}.get(c["how"], "isn't confirmed as the starter")
                        fresh.append(f"🔄 Update: {nm} {why_} for the {g[side_ + '_name']}"
                                     + (f" - {c['name']} is the quarterback now." if c["name"] else "."))
            except Exception as e:                           # noqa: BLE001 - never blocks the board
                print(f"qb card check failed: {str(e)[:60]}")
        if pre and leg["league"] == "nhl":
            rows = sp.CACHE.get("nhl") or []
            if rows:
                now_ = {s_: sp.starter_for(rows, g, s_) for s_ in ("home", "away")}
                body = " ".join(str(x) for x in leg.get("breakdown") or [] if str(x).startswith(("🥅", "🧱"))
                                or "save %" in str(x))       # (11/17: a goalie in a risk line is re-checked too)
                goalies = {r["player"]: str(r["team"]) for r in rows[-4000:]
                           if str(r["team"]) in (str(g["home"]), str(g["away"])) and r.get("role", "G") == "G"}
                for nm, team in goalies.items():
                    side_ = "home" if team == str(g["home"]) else "away"
                    try:                                     # (11/13, the owner: "the goalie info on the Predators
                        import sports_goalies                #  card needs to update as soon as he's ruled to play")
                        conf = sports_goalies.confirmed(g.get("id"), side_)
                    except Exception:                        # noqa: BLE001
                        conf = None
                    if nm in body and conf and _nm_key(conf["name"])[0] == _nm_key(nm)[0] and nm not in confirmed_:
                        confirmed_.append(nm)
                        fresh.append(f"✅ Update: {nm} is confirmed in net for the {g[side_ + '_name']}.")
                    if nm in body and now_.get(side_) and _nm_key(now_[side_])[0] != _nm_key(nm)[0]:
                        if goalie_said_yday(body, nm):       # 🥅 12/20: the card named him as YESTERDAY's goalie - no change
                            continue
                        if nm not in stale:
                            stale.append(nm)
                        try:                                 # (11/13: a goalie nobody has confirmed yet - the page's
                            import sports_goalies            #  guess or our projection - is never said as fact)
                            st_ = sports_goalies.starter(g.get("id"), side_)
                            #   (11/28 sweep - the 💎 Flames card: "Joonas Korpisalo is the Rangers goalie now" off a
                            #    beat writer's "expected to start" - the page's LIKELY / EXPECTED is not CONFIRMED;
                            #    only a confirmed man is said as fact, a likely one as "expected ... (not confirmed yet)")
                            sure = bool(st_) and st_.get("status") == "confirmed"
                            word_ = "expected" if st_ else "projected"
                        except Exception:                    # noqa: BLE001
                            sure, word_ = False, "projected"
                        msg = (f"🔄 Update: {now_[side_]} is the {g[side_ + '_name']} goalie now, not {nm}."
                               if sure else f"🔄 Update: {now_[side_]} is {word_} in net for the "
                               f"{g[side_ + '_name']} now, not {nm} (not confirmed yet).")
                        # (11/13: the morning "Adin Hill is projected ... (not confirmed yet)" stayed after the page
                        #  confirmed him - the update line is rebuilt every check, never left stale itself)
                        fresh = [x for x in fresh if not (x.startswith("🔄 Update:") and x.endswith((f"not {nm}.",
                                 f"not {nm} (not confirmed yet).")))] + [msg]
        if pre and leg["league"] in ("nfl", "ncaaf"):        # 🏈 11/16 FABLE - WHY WE LOSE: a QB line the card posted with
            rows = sp.CACHE.get(leg["league"]) or []         # (🎯 / 🗑️ / 🧓) names a man the engine can no longer call
            if rows:                                         # the starter - a fill-in behind the season's regular, a
                body = " ".join(str(x) for x in leg.get("breakdown") or []   # change (sp.qb_for: unknown) - comes off
                                if str(x).startswith(("🎯", "🗑️", "🧓")))     # the card with an update (the Wentz class)
                if body:
                    for s_ in ("home", "away"):
                        try:
                            known_ = sp.qb_for(rows, g[s_], g["start"])
                        except Exception:                    # noqa: BLE001 - can't tell = the card stays as it is
                            continue
                        for nm in sorted({r["player"] for r in rows[-3000:] if r["team"] == g[s_] and r["player"] in body}):
                            if known_ != nm and nm not in stale:
                                stale.append(nm)
                                fresh.append(f"🔄 Update: who starts at quarterback for {'the ' if leg['league'] == 'nfl' else ''}"
                                             f"{g[s_ + '_name']} isn't settled - the {nm} line comes off.")
        if confirmed_ != list(leg.get("confirmed") or []):
            leg["confirmed"] = confirmed_
        if stale_lines != list(leg.get("stale_lines") or []):
            leg["stale_lines"] = stale_lines
        if stale != list(leg.get("stale") or []) or fresh != list(leg.get("fresh") or []):
            leg["stale"], leg["fresh"] = stale, fresh[-5:]
            try:
                leg["inj_now"] = {s_: injury_line(g, s_, injuries) for s_ in ("home", "away")}
            except Exception:                                # noqa: BLE001
                pass
            print(f"🔄 card facts changed ({leg.get('team')}): {', '.join(fresh)}")


def _same_leg(a, b):
    return (a["game_id"], a["side"], a["market"], a.get("line")) == (b["game_id"], b["side"], b["market"], b.get("line"))


def add_breakdowns(games, model, picks):
    """(Re)write the breakdown of posted plays whose games haven't started, when it's missing or was written by an
    older breakdown version. Only the explanation changes - the pick itself never does."""
    for l_ in sync_sides([l for p in picks if p["status"] == "open" for l in p["legs"]], games, "cards"):
        l_.pop("bv", None)                                   # 🔀 11/24: a card written off the wrong side is written again
    legs = [l for p in picks if p["status"] == "open" for l in p["legs"]
            if l.get("bv") != sports_breakdown.VERSION and l["game_id"] in games and games[l["game_id"]]["status"] == "pre"]
    if not legs:
        return
    leans = {id(l): f"{p['date']}{p['kind']}{l['game_id']}" for p in picks if p["status"] == "open" and p.get("lean")
             for l in p["legs"]}             # (10/1, the owner - the Kraken lean: a rewrite kept a lean in its lean voice;
    #                                          it came back with a unit play's "not at this price" bottom line)
    injuries = {lg: sd.fetch_injuries(lg) for lg in {l["league"] for l in legs}}
    redo = {id(l) for l in legs}
    used = {t for p in picks for l in p["legs"] if id(l) not in redo for t in l.get("bd_tags", [])}
    used |= sports_breakdown.memory(picks, skip={(l.get("game_id"), l.get("side"), l.get("market")) for l in legs})
    elo, done = sm.ratings(games, model), []
    if any(l["league"] == "nba" for l in legs) and sports_nba_roster.cached() is None:
        # 🏀 11/18 (the owner: the Nuggets card lost its bench line and its 🌟 Jamal Murray line in a rewrite - "short
        # and vague"): the roster read is built only when the NBA board is; a rewrite run that skipped it found no
        # roster and card_extras wrote neither line. A rewrite builds it.
        try:
            sports_nba_roster.current(games, (injuries or {}).get("nba"))
        except Exception:                                # noqa: BLE001 - the extras never block a card
            pass
    for leg in legs:
        same = next((l for l in done if _same_leg(l, leg)), None)
        if same:                                      # the same pick reads the same everywhere it shows up
            leg["breakdown"], leg["bd_tags"], leg["reasons"] = same["breakdown"], same.get("bd_tags", []), same.get("reasons", leg.get("reasons"))
            leg["why_line"] = same.get("why_line", "")
            leg["sold"], leg["why_key"] = list(same.get("sold") or []), same.get("why_key", "")   # (11/22: the sell tags too)
        else:
            leg["is_lean"] = id(leg) in leans            # (10/23: a lean's one-liner keeps its no-units tone)
            leg["breakdown"] = sports_breakdown.breakdown(leg, games, elo, injuries, used)
            if id(leg) in leans:
                leg["breakdown"] = sports_breakdown.lean_tone(leg["breakdown"], leg, leans[id(leg)])
            card_extras(leg, games[leg["game_id"]], injuries)   # (10/21: the rewrite kept 🚑 / 🏀 / 🥅 - it dropped them)
        try:                                              # (11/17: the rewritten card's names, stamped with the report's
            st_ = card_report_status(leg, games[leg["game_id"]], injuries)   # word as it reads now - never a made-up
            if st_ is not None:                                               # "update" off the old card's stamp)
                for nm_, w_ in (leg.get("gameday") or {}).items():           # (🔁 11/23: the game-day word stays the
                    if nm_ in st_ or w_ in ("inactive", "not dressed"):      #  word - never back to the report's)
                        st_[nm_] = "out" if w_ in ("inactive", "not dressed") else "in"
                leg["rep_status"] = st_
                leg["men_side"] = men_sides(leg, games[leg["game_id"]], injuries)
                leg.pop("stale_lines", None)
        except Exception:                                # noqa: BLE001
            pass
        leg["public"] = sports_breakdown.public_side(leg, games[leg["game_id"]])
        leg["bv"] = sports_breakdown.VERSION
        done.append(leg)
    for p in picks:                                          # 💎 (11/16: a rewritten max play card keeps its closer)
        if p.get("status") == "open" and p.get("ncaab_max"):
            ncaab_max_closer(p)


def bankroll_series(picks):
    pts, bank = [], START_BANKROLL
    for pk in sorted((p for p in picks if p["status"] in ("won", "lost", "push")), key=lambda p: p["settled"]):
        bank += pk["pnl"]
        t = datetime.strptime(pk["settled"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc).timestamp() * 1000
        pts.append((t, round(bank, 2)))
    return pts


ASK_STEEP = -300              # "ask the engine": never suggest a moneyline shorter than this - use the spread
ASK_PATH = "docs/sports/reads.json"
SEASON = {"1": "preseason", "2": "regular season", "3": "playoffs"}   # ESPN's season type - the question box says it
#                                                    from THIS, never guesses from records (9/29: 0-0-0 on opening night
#                                                    read as 'preseason')


def engine_reads(games, model, picks, now=None):
    """ASK THE ENGINE: our read on every game today (and tomorrow, once the evening board is up) that isn't on our
    board. People can still get a lean on any game - but it's NOT a pick and never counts toward our results."""
    now = now or datetime.now(timezone.utc)
    ours = {l["game_id"]: pk["kind"] for pk in picks if pk.get("status") in ("open", "waiting") for l in pk.get("legs") or []}
    local = now.astimezone(PT).date()
    out = []
    try:
        import sports_halves
        import sports_lines
        halves, lines_st = sports_halves.load(), sports_lines.load()
    except Exception:                                                  # noqa: BLE001
        halves, lines_st = {}, {}
    for day in (local, local + timedelta(days=1)):
        by_game = {}
        for c in candidates(games, model, now, day):
            by_game.setdefault(c["game_id"], []).append(c)
        for gid, cs in by_game.items():
            g = games[gid]
            if g["league"] in ("nhl", "mlb") and g.get("spread_home", "") != "" and lines_st \
                    and not any(c["market"] == "spread" for c in cs):          # puck line / run line (if not in already)
                ph_ = next((c["p"] for c in cs if c["market"] == "ml" and c["side"] == "home"), None)
                for c in [c for c in cs if c["market"] == "ml"]:
                    line = float(g["spread_home"]) * (1 if c["side"] == "home" else -1)
                    odds = sm._int(g.get(f"spread_{c['side']}_odds"))
                    pc = sports_lines.cover(lines_st, g["league"], ph_, c["side"], line) if ph_ is not None else None
                    if pc is not None and odds:
                        cs.append({**c, "market": "spread", "line": line, "odds": odds, "dec": sd.decimal(odds),
                                   "p": pc, "edge": pc * sd.decimal(odds) - 1})
            ok = [c for c in cs if (c["market"] == "spread" or c["odds"] >= ASK_STEEP) and c["odds"] >= ASK_STEEP]
            lean_ = max(ok or cs, key=lambda c: (c["p"], c["edge"]))          # accuracy first: the likelier side
            ml_p = {c["side"]: c["p"] for c in cs if c["market"] == "ml"}
            if gid in ours:
                why = "on_board"
            elif lean_["market"] == "ml" and lean_["odds"] < ASK_STEEP:
                why = "steep"
            elif lean_["p"] < 0.55:
                why = "coin_flip"
            elif good(lean_):
                why = "tight"
            else:
                why = "no_value"
            h1 = None
            hv = halves.get(g["league"]) or {}
            if "share_1h" in hv and "home" in ml_p:            # who leads at the half (first 5 innings in baseball)
                import sports_comeback as sc
                mu1 = hv["share_1h"] * sc.SIGMA[g["league"]] * sc.phi_inv(ml_p["home"])
                lead_h = sc.phi((mu1 - 0.5) / hv["sd_1h"])
                lead_a = sc.phi((-mu1 - 0.5) / hv["sd_1h"])
                home_ = lead_h >= lead_a
                h1 = {"team": g["home_name"] if home_ else g["away_name"], "p": round(max(lead_h, lead_a), 3),
                      "tie": round(max(0.0, 1 - lead_h - lead_a), 3), "name": sports_halves.NAME.get(g["league"], "1st half")}
            out.append({"id": gid, "league": g["league"], "emoji": sd.LEAGUES[g["league"]][3], "h1": h1,
                        "sport": sd.LEAGUES[g["league"]][2], "season": SEASON.get(str(g.get("stype") or ""), "regular season"), "start": g["start"],
                        "away": g["away_name"], "home": g["home_name"], "why": why, "board": ours.get(gid),
                        "lean": {"team": lean_["team"], "opp": lean_["opp"], "market": lean_["market"],
                                 "line": lean_["line"], "odds": lean_["odds"], "p": round(lean_["p"], 3),
                                 "win_p": round(ml_p.get(lean_["side"], lean_["p"]), 3),
                                 "reasons": (lean_.get("reasons") or [])[:3]}})
    # games already going (or on our board) still get an answer: our side if we're on it, else "already kicked off"
    have = {r["id"] for r in out}
    legs = {l["game_id"]: (pk, l) for pk in picks if pk.get("date") == local.isoformat() and pk.get("status") != "waiting"
            for l in pk.get("legs") or []}
    for gid, g in games.items():
        if gid in have or g.get("league") not in sd.LEAGUES or not g.get("start"):
            continue
        st = datetime.strptime(g["start"][:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
        if st.astimezone(PT).date() != local or (g.get("status") == "pre" and gid not in legs):
            continue
        pk, l = legs.get(gid, (None, None))
        out.append({"id": gid, "league": g["league"], "emoji": sd.LEAGUES[g["league"]][3], "sport": sd.LEAGUES[g["league"]][2], "season": SEASON.get(str(g.get("stype") or ""), "regular season"),
                    "start": g["start"], "away": g["away_name"], "home": g["home_name"], "h1": None,
                    "why": "on_board" if l else ("final" if g.get("status") == "final" else "started"),
                    "done": g.get("status") == "final",
                    "board": pk["kind"] if pk else None,
                    "lean": {"team": l["team"], "opp": l["opp"], "market": l["market"], "line": l.get("line"), "odds": l["odds"],
                             "p": round(l.get("p") or 0, 3), "win_p": round(l.get("p") or 0, 3), "reasons": (l.get("reasons") or [])[:3],
                             "result": l.get("result")}
                    if l else None})
    out.sort(key=lambda r: (r["start"], r["away"]))
    os.makedirs(os.path.dirname(ASK_PATH), exist_ok=True)
    with open(ASK_PATH, "w") as f:
        json.dump({"updated": now.strftime("%Y-%m-%dT%H:%MZ"), "games": out}, f, indent=1)
    return out


GRADES_FIRST = True   # 🏁 12/8 (the owner: "Not grading properly" - "Says down two units and the over not graded"):
#   South Dakota and the Queens @ Colorado St over ended about 3:55 UTC and the watcher graded them at 4:05, but the page
#   said "-2 units", the over ungraded, until 4:20 - quick() went on to rebuild every card, re-run the board and the reads
#   before it wrote the page, 15 minutes on the runner. From now the moment anything grades, the picks, the early plays,
#   the games and the page are saved and handed to QUICK_HOOK (the live watcher commits + pushes them) BEFORE the slow
#   pass; the full pass writes again after. False = the old single write.
QUICK_HOOK = [None]   # (set by sports_live.publish_results: a callable that ships what grades_first saved)


def grades_first(graded, early_done, picks, model, games):
    """Save the grades and rebuild the page right away, then hand off to QUICK_HOOK - only when something graded."""
    if not GRADES_FIRST or not (graded or early_done):
        return False
    try:
        sd.save_games(games)
        _save("picks.json", picks)
        import sports_dashboard
        sports_dashboard.write(picks, model, games, bankroll_series(picks), START_BANKROLL)
        if QUICK_HOOK[0]:
            QUICK_HOOK[0]()
        return True
    except Exception as e:                                   # noqa: BLE001 - the full pass still writes everything
        print(f"grades-first publish failed: {str(e)[:80]}", flush=True)
        return False


RECHECK_GRADE_ONLY = True   # 🏁 12/9 (the board review - the Sharks -142 went final at 05:50 UTC and reached the page at
#   05:57): the watcher's "a pick's game should be over" re-check had started a pass at 05:46, while the game was in
#   overtime - it graded nothing and still ran the whole slow pass (every card, the board, the reads: 9 minutes on the
#   runner), and the grade of the game that ended at 05:50 waited behind it until 05:55. A RE-CHECK PASS (the watcher's
#   every-2-minutes look after a final, its overdue-pick look) exists only to grade: when it grades nothing it stops
#   right there - nothing saved, nothing shipped, the grader free for the next final. A pass that grades something, the
#   pass a final starts and the hourly run are unchanged. False = every pass runs the whole way, as before.


def quick(now=None, recheck=False):
    """Fast pass right when games end (the live watcher calls it): today's + yesterday's final scores from ESPN,
    grade the picks, post any replacement picks, rebuild the dashboard. No history, no retraining (that's hourly).
    recheck = the watcher is only looking again for a grade (RECHECK_GRADE_ONLY): nothing graded = it ends there."""
    now = now or datetime.now(timezone.utc)
    model = _load("model.json", {"params": {}, "log": []})
    picks = _load("picks.json", [])
    games = sd.load_games()
    stamp = now.strftime("%Y-%m-%dT%H:%MZ")
    day = now.astimezone(PT).date()
    del sd.TIED_FINALS[:]
    del sd.RELISTED[:]                                       # (🔀 12/23: this pass's re-listings only)
    for lg in sd.LEAGUES:
        for d in (day - timedelta(days=1), day):
            for r in sd.fetch_day(lg, d) or []:
                games[r["id"]] = sd.merge(games.get(r["id"]), r, stamp)
    if sd.RELISTED:
        relist_note(now)                                     # 🔀 12/23: remembered for the hourly run too
    for gid_, how_, words_ in sd.TIED_FINALS[:8]:            # 🏒 12/8: a completed game the feed still had tied (sd.untie)
        print(f"🏒 TIED FINAL AT THE FEED: {gid_} - " + (f"read off the line scores: {words_}" if how_ == "line scores"
                                                        else "the score is not in yet - kept live, no final written"), flush=True)
    graded = grade(picks, games, now)
    for pk in graded:
        print(f"settled {pk['date']} {pk['kind']}: {pk['status']}")
    early_done = False
    try:                                                     # ⏰ the early plays graded here too (10/7, the owner: NMSU
        import sports_early                                  # lost 22-3 and sat ungraded - only the hourly run did it)
        est = sports_early.load()
        before = sum(1 for p in est["picks"] if p.get("result"))
        sports_early.grade(est, games, now)
        if sum(1 for p in est["picks"] if p.get("result")) != before:
            sports_early.save(est)
            early_done = True
    except Exception as e:                                   # noqa: BLE001 - never blocks the board
        print(f"early grade failed: {str(e)[:80]}")
    deciders(picks, budget_s=12)                             # (the live watcher calls this: keep it quick)
    grades_first(graded, early_done, picks, model, games)    # 🏁 12/8: the grades go out NOW, the full pass after
    if recheck and RECHECK_GRADE_ONLY and not graded and not early_done:
        return graded, []                                    # 🏁 12/9: a re-check that graded nothing frees the grader
    sp.CACHE = sp.load()
    sm.KEY_EDGE = sp.key_edges(games, sp.CACHE)
    load_states(games)                                       # 🔥 every input the engine weighs, each on its own
    add_breakdowns(games, model, picks)
    had = {p["kind"] for p in picks if p["date"] == day.isoformat()}
    posted = post_board(games, model, picks, now, day)          # replaces any graded play (this pass or earlier)
    save_sharp_fired()
    for pk in posted:
        print(f"posted {pk['kind']} (replacement) for {day}")
        if had:
            announce_pick(pk)                                   # added after the board was up: everybody gets a ping
    sd.save_games(games)
    _save("picks.json", picks)
    import sports_compound                                      # 🎯 the 6-compound challenge, tracked (the owner, 10/18)
    sports_compound.sync(picks, now)
    import sports_dashboard
    try:
        engine_reads(games, model, picks)
    except Exception as e:                                             # noqa: BLE001 - never block the dashboard
        print(f"engine reads failed: {e}")
    sports_dashboard.write(picks, model, games, bankroll_series(picks), START_BANKROLL)
    return graded, posted


def dedupe_picks(picks):
    """9/30: two engine runs at once both posted the Dog of the Day (the saves merged) - it would count twice. The same
    day + kind + round + legs is one pick: the first one posted stays."""
    seen, out = set(), []
    for p in picks:
        k = (p.get("date"), p.get("kind"), p.get("round") or 1,
             tuple((l.get("game_id"), l.get("side"), l.get("market"), l.get("line")) for l in p.get("legs") or [])) + _slot_twin(p)
        #   (11/16: the 🔍 college hoops gap play and the dog slot on the SAME dog are two picks - the same key read the
        #    second as a double post and dropped a posted pick on the next run)
        if p.get("legs") and k in seen:
            continue
        seen.add(k)
        out.append(p)
    return one_per_game(drop_stale_dogs(out))


RACE_FROM = "2026-10-17"       # (10/17: the owner - "this needs fixed", the double-posted board too)


def one_per_game(picks):
    """10/17: the 8 AM run and the live watcher's quick pass both posted the board a minute apart - the merge kept
    both: Wisconsin was the Lock AND a play, FAU a play AND a Lock (two Locks). One straight pick per game a day, and
    one Lock / Dog per round: the first one posted stays. (An upgrade_dog pair is drop_stale_dogs' job.)"""
    first, out = {}, []
    for p in sorted(picks, key=lambda p: p.get("posted") or "9"):
        legs = p.get("legs") or []
        if p.get("status") == "waiting" or len(legs) != 1 or (p.get("date") or "") < RACE_FROM \
                or p.get("upgraded") or p.get("was_dog") or legs[0].get("result"):
            continue
        for k in ((p.get("date"), "game", legs[0].get("game_id")) + _slot_twin(p),
                  (p.get("date"), p.get("kind"), p.get("round") or 1) if p.get("kind") in ("lock", "dog") else None):
            if k is not None:
                first.setdefault(k, id(p))
    drop = set()
    for p in picks:
        legs = p.get("legs") or []
        if p.get("status") == "waiting" or len(legs) != 1 or (p.get("date") or "") < RACE_FROM \
                or p.get("upgraded") or p.get("was_dog") or legs[0].get("result"):
            continue
        ks = [(p.get("date"), "game", legs[0].get("game_id")) + _slot_twin(p)]
        if p.get("kind") in ("lock", "dog"):
            ks.append((p.get("date"), p.get("kind"), p.get("round") or 1))
        if any(first.get(k, id(p)) != id(p) for k in ks):
            drop.add(id(p))
    return [p for p in picks if id(p) not in drop]


def _slot_twin(p):
    """(11/16) The college hoops dog slot play's own key part: it may share its game with the 🔍 gap play on the same
    dog (ncaab_twin - both count), so the one-pick-a-game dedupe never reads the pair as a double post."""
    return ("slot",) if p.get("kind") == "play" and (p.get("ncaab_play") or {}).get("slot") == "dog" else ()


def drop_stale_dogs(picks):
    """10/13: upgrade_dog turned the Kraken Dog into a ½u value play, but a save merged with a run that still held the
    old Dog - the board showed the Kraken twice (Dog 1u AND play ½u) next to the new Dog. A Dog whose day + game + side
    is now a play marked was_dog is the stale copy: it goes. 10/16 sweep - the mirror case: the merge kept the OLD copy of
    the play that upgrade_dog made the Dog (kind play, no was_dog) next to the upgraded Dog - the same team showed twice
    (play ½u AND Dog) and the unit record counted it at the play's ½u, not the Dog's units. A play (not was_dog) on the
    same day + game + side as a Dog marked upgraded is the stale copy: it goes too."""
    demoted = {(p.get("date"), l.get("game_id"), l.get("side")) for p in picks
               if p.get("kind") == "play" and p.get("was_dog") for l in (p.get("legs") or [])[:1]}
    promoted = {(p.get("date"), l.get("game_id"), l.get("side")) for p in picks
                if p.get("kind") == "dog" and p.get("upgraded") for l in (p.get("legs") or [])[:1]}
    key = lambda p: (p.get("date"), p["legs"][0].get("game_id"), p["legs"][0].get("side"))   # noqa: E731
    return [p for p in picks if not p.get("legs") or not (
        (p.get("kind") == "dog" and not p.get("upgraded") and key(p) in demoted)
        or (p.get("kind") == "play" and not p.get("was_dog") and key(p) in promoted))]


def run(repick=False, fetch=True):
    now = datetime.now(timezone.utc)
    state = _load("state.json", {})
    model = _load("model.json", {"params": {}, "log": []})
    picks = dedupe_picks(_load("picks.json", []))
    if fetch:
        t0 = time.time()
        games, calls, fails = sd.sync(state)
        print(f"sync: {len(games)} games stored, {calls} calls, {fails} failed, {time.time() - t0:.0f}s")
        relist_note(now)                                     # 🔀 12/23: a game re-listed with the prices left behind is remembered
        t0 = time.time()
        filled, calls, fails = sd.sync_odds_history(games, state)
        print(f"odds history: {filled} games got odds, {calls} calls, {fails} failed, {time.time() - t0:.0f}s")
        t0 = time.time()
        got, calls, fails = sp.sync(games, state)
        print(f"player stats: {got} box scores added, {calls} to fetch, {fails} failed, {time.time() - t0:.0f}s")
        # (every player, every sport: its own GitHub job - .github/workflows/rosters.yml)
        t0 = time.time()
        filled, venues = sports_weather.sync(games)
        print(f"weather: {filled} games got weather, {venues} new stadiums located, {time.time() - t0:.0f}s")
        try:
            import sports_go4
            print(f"4th-down rates: {len(sports_go4.refresh().get('teams') or {})} NFL teams")
        except Exception as e:                           # noqa: BLE001 - never blocks the board
            print(f"4th-down rates failed: {str(e)[:60]}")
        print(f"news: {sports_news.sync()} new drama tags")
        try:                                             # 🥅 tonight's confirmed / likely starting goalies (Daily
            sports_goalies.sync(games, now)              # Faceoff, a public page) - fails soft: unknown = no weight
        except Exception as e:                           # noqa: BLE001 - never blocks the board
            print(f"goalies failed: {str(e)[:60]}")
        try:                                             # 🏈 11/16: who starts at QB - ESPN's team depth charts (a
            import sports_qb                             # plain request); fails soft: no chart = the box-score rule
            t0 = time.time()
            print(f"qb depth charts: {sports_qb.sync(games, now)} read, {time.time() - t0:.0f}s")
        except Exception as e:                           # noqa: BLE001 - never blocks the board
            print(f"qb depth charts failed: {str(e)[:60]}")
        try:                                             # 🧱 11/19: who starts on the lines / in the secondary - the
            import sports_starters                       # season's snap counts (a plain download, twice a day at most);
            print(f"nfl starters (snap counts): {sports_starters.sync(now)} teams read")   # fails soft: the depth chart,
        except Exception as e:                           # noqa: BLE001                      then the box score alone
            print(f"nfl starters failed: {str(e)[:60]}")
        try:                                             # 🏀 every NBA roster, once a day (the owner, 10/20: "who's
            ro = sports_nba_roster.refresh(games, now)   # playing, who the teams traded and who they got") - fails soft
            mv = (ro or {}).get("moves") or []
            print(f"nba rosters: {len((ro or {}).get('teams') or {})} teams as of {(ro or {}).get('day')}, "
                  f"{(ro or {}).get('fails', 0)} failed, {len(mv)} moves" + (": " + "; ".join(
                      f"{m['player']} {m['from']}->{m['to']}" for m in mv[:6]) if mv else ""))
        except Exception as e:                           # noqa: BLE001 - never blocks the board
            print(f"nba rosters failed: {str(e)[:60]}")
    else:
        games = sd.load_games()
    sp.CACHE = sp.load()
    sm.KEY_EDGE = sp.key_edges(games, sp.CACHE)
    load_states(games)                                       # 🔥 every input the engine weighs, each on its own
    n_players = sum(len(rows) for rows in sp.CACHE.values())
    for pk in grade(picks, games, now):
        print(f"settled {pk['date']} {pk['kind']}: {pk['status']} {pk['pnl']:+.2f}")
    try:                                                     # 🔎 the daily pick audit (the owner, 10/2): did every
        import sports_audit                                  # graded pick use the right data and the right size?
        d0 = now.astimezone(PT).date()
        sports_audit.run(picks, games, [(d0 - timedelta(days=k)).isoformat() for k in (2, 1, 0)])
    except Exception as e:                                   # noqa: BLE001 - the audit never blocks the board
        print(f"pick audit failed: {str(e)[:80]}")
    try:                                                     # 📈📓 beat the close + the pick journal (the owner, 10/2:
        import sports_clv                                    # "a record of everything ... every week we go back")
        sports_clv.run(picks, games)
    except Exception as e:                                   # noqa: BLE001 - the record never blocks the board
        print(f"close record failed: {str(e)[:80]}")
    if fetch:
        try:                                                 # 🎓 the capper benchmark (the owner, 10/2): Dr. Bob's free
            import sports_capper                             # NFL leans logged + graded next to ours - never copied
            sports_capper.run(games, picks, now)
        except Exception as e:                               # noqa: BLE001 - never blocks the board
            print(f"capper record failed: {str(e)[:80]}")
        try:                                                 # 🏆 today's futures prices, once a day (the owner, 10/3) -
            import sports_futures                            # our own price history for the futures study
            sports_futures.run(now)
        except Exception as e:                               # noqa: BLE001 - never blocks the board
            print(f"futures log failed: {str(e)[:80]}")
        try:                                                 # 🔒 the question box out of API credit? (the owner, 10/5:
            import sports_dashboard                          # "when it's gone, that's it") - the page drops the box
            sports_dashboard.refresh_ask_status()
        except Exception as e:                               # noqa: BLE001 - never blocks the board
            print(f"question box status failed: {str(e)[:80]}")
        try:                                                 # 🌍 the Europe morning NFL under - tracked, no units
            import sports_intl                               # (the owner, 10/4: "track it and see")
            sports_intl.run(games, now)
        except Exception as e:                               # noqa: BLE001 - never blocks the board
            print(f"intl under log failed: {str(e)[:80]}")
    if fetch:
        deciders(picks)
    day = now.astimezone(PT).date()
    if now.astimezone(PT).hour == 7:                         # 🔎 an hour before the board: the slate check
        preflight(games, model, now)
    post_now = os.environ.get("SPORTS_POST_NOW") == "1"
    n_final = sum(len(sm.finals(games, lg)) for lg in sd.LEAGUES)          # real games only (no preseason)
    if (model.get("today") or {}).get("date") != day.isoformat():       # baseline for tonight's "in a nutshell"
        model["today"] = {"date": day.isoformat(), "finals": model.get("finals_seen", n_final),
                          "acc": {lg: p["accuracy"] for lg, p in model["params"].items()}}
    n_odds = sum(g["status"] == "final" and g.get("ml_home", "") != "" for g in games.values())
    calib = sm.calib_key()                                  # (🎚️ 11/12 daily: a dated calibration switch re-tunes the
    #                                                          morning it starts - no new final has to come in first)
    if (n_final, n_odds, n_players) != (model.get("finals_seen"), model.get("odds_seen"), model.get("players_seen")) \
            or not model["params"] or model.get("calib") != calib:     # retrain on new results / odds / player stats
        t0 = time.time()
        sm.tune_all(games, model)
        model["finals_seen"], model["odds_seen"], model["players_seen"] = n_final, n_odds, n_players
        model["calib"] = calib
        print(f"tuned in {time.time() - t0:.0f}s: " + ", ".join(
            f"{lg} trust {p['trust']:.0%} acc {p['accuracy']:.1%}" for lg, p in model["params"].items()))
        print("cover study: " + "; ".join(
            f"{lg} big favorites covered {p['big_fav_cover']:.0%} of {p['big_fav_games']} (adjust {p.get('bfav', 0):+.2f})"
            for lg, p in model["params"].items() if p.get("big_fav_cover") is not None))
    n_ls = sum(1 for g in games.values() if g.get("ls_home"))
    if n_ls != model.get("ls_seen") or not DOGS_ST:                                    # the comeback + halves studies learn on new games
        try:
            import sports_comeback as sc
            print(sc.summary(sc.study(games)))
            import sports_halves
            print(sports_halves.summary(sports_halves.study(games)))
            import sports_lines
            print(sports_lines.summary(sports_lines.study(games)))
            import sports_ats as _ats                                   # moneyline vs spread: who covers
            print("spread/moneyline study:", {k: (v.get("hit"), v.get("proven")) for k, v in _ats.study(games).items()})
            import sports_hockey                                        # hockey: the line + only what beats it
            hk = sports_hockey.study(games)
            print("hockey study:", hk.get("kept"), hk.get("ll_kept"), "vs line", hk.get("ll_market"))
            TRENDS_ST.clear()                                           # in-season trends + whether history says ride them
            TRENDS_ST.update(sports_trends.study(games))
            print("\n".join(sports_trends.summary(TRENDS_ST, top=8)))
            import sports_totals                                        # over/unders: only once they beat the book
            print("totals study:", {k: (v.get("hit_top"), v.get("proven")) for k, v in sports_totals.study(games).items()})
            model["ls_seen"] = n_ls
        except Exception as e:                                          # noqa: BLE001 - never block the board
            print(f"comeback study failed: {e}")
    if repick:                                               # 📌 11/16, the owner: "Once a play is posted, it stays" -
        #                                                      --repick re-runs the board; it only clears the cards still
        #                                                      WAITING on news, never a posted pick (it cleared every
        #                                                      open pick of the day)
        picks[:] = [p for p in picks if p["date"] != day.isoformat() or p["status"] != "waiting"
                    or day.isoformat() < NEVER_PULL_FROM]
    picks[:] = [p for p in picks if not (p["status"] == "waiting" and p["date"] < day.isoformat())]
    local = datetime.now(timezone.utc).astimezone(PT)        # ⏰ ON TIME (10/2, the owner's friend: "the board doesn't
    if (local.hour == POST_FROM_HOUR_PT - 1 and local.minute >= BOARD_EARLY_MIN and local.date() == day  # usually go up
            and not any(p["date"] == day.isoformat() and p["status"] != "waiting" for p in picks)):   # till 9"): the
        wait = (local.replace(hour=POST_FROM_HOUR_PT, minute=0, second=5, microsecond=0) - local).total_seconds()
        print(f"everything's pulled and checked - the board goes up at 8:00 sharp (waiting {wait:.0f}s)", flush=True)
        time.sleep(max(0.0, wait))                           # 7:45 run does the pulling, then posts right at 8:00
        now = datetime.now(timezone.utc)
    days = [day] if now.astimezone(PT).hour >= POST_FROM_HOUR_PT else []      # game day only, from 8am PT
    days = [d for d in days if d.isoformat() not in HOLD_DAYS]         # a board on hold never posts (owner's call)
    try:                                                                # 📊 who's betting who on today's games
        import sports_public
        n_pub = len(sports_public.refresh_today(games))
        print(f"public splits: {n_pub} upcoming games")
    except Exception as e:                                              # noqa: BLE001
        print(f"public splits failed: {e}")
    add_breakdowns(games, model, picks)
    n_graded = sum(1 for p in picks for l in p["legs"] if l.get("result") in ("won", "lost"))
    if n_graded != model.get("graded_seen"):                            # 🪞 the self-check: every graded pick (and the
        try:                                                            # live plus money) vs the chance we said
            SELF_ST.clear()
            SELF_ST.update(sports_selfcheck.study())
            print("\n".join(sports_selfcheck.summary(SELF_ST)))
            model["graded_seen"] = n_graded
        except Exception as e:                                          # noqa: BLE001
            print(f"self-check failed: {e}")
    try:
        injury_watch(games, picks)                                      # 🚑 posted picks: did anybody's status change?
    except Exception as e:                                              # noqa: BLE001
        print(f"injury watch failed: {e}")
    try:
        line_watch(games, picks)                                        # 💸 ...or is the money running away from us?
    except Exception as e:                                              # noqa: BLE001
        print(f"line watch failed: {e}")
    try:                                                                # 📈 every line, every run (line_history):
        sd.record_lines(games, now)                                     # the midweek price, kept for the early exam
    except Exception as e:                                              # noqa: BLE001
        print(f"line history failed: {e}")
    try:                                                                # ⏰ early value plays: posted the second the
        import sports_early                                             # engine finds one, before the line moves
        inj = {lg: sd.fetch_injuries(lg) for lg in (set(sports_early.passed()) | {"nfl", "ncaaf", "nba"}
                                                    | (sports_early.open_leagues() & set(sd.INJ_LEAGUES)))} \
            if sports_early.ON else None                 # (11/18: + every league with an open early play - its watch)                 # (10/1 audit: the spots are football - with injuries only
        #                                                  ("nba" 10/23: the 🏀 opening-line play reads the NBA report)
        #                                                  for the exam's leagues, a dog whose QB is out could post)
        queue = []                                                      # (pinged only once the dashboard shows them:
        for c in sports_early.post(games, model, now, inj, ping=queue.append if sports_early.PINGS else None,
                                   trap=lambda lg, o, h: sports_dogs.verdict(DOGS_ST, lg, o, h) == "trap"):
            print(early_log_line(c))
        sports_early.queue_pings(queue, now)
    except Exception as e:                                              # noqa: BLE001 - never blocks the board
        print(f"early value plays failed: {e}")
    for d in days:
        had = {p["kind"] for p in picks if p["date"] == d.isoformat()}
        try:
            new = post_board(games, model, picks, now, d, force=post_now and d == day)
            save_sharp_fired()
        except Exception as e:                                          # noqa: BLE001 - (10/3 sweep) a crash in the board
            import traceback                                            # builder never loses the hour's grades, saves,
            traceback.print_exc()                                       # tennis slate and dashboard: it's logged loudly,
            new = []                                                    # written where the bug check reads it (and flags
            note_board_crash(d.isoformat(), e, now)                     # it), and the next run tries again
        for pk in new:
            if had:
                announce_pick(pk)                                # added after the board was up: everybody gets a ping
            legs = " + ".join(f"{leg_label(l)} ({fmt_american(l['odds'])})" for l in pk["legs"])
            print(f"posted {pk['kind']} for {d}: {legs} -> {fmt_american(pk['american'])}, hit {pk['p_hit']:.0%}")
    try:                                                                # 💰 mid-day value plays: one ping each, sent
        import sports_pings                                             # once the dashboard shows it (tools/early_ping)
        for q in sports_pings.queue(picks, now):
            print(f"mid-day value play ping queued: {q['title']}")
    except Exception as e:                                              # noqa: BLE001 - never blocks the board
        print(f"mid-day pings failed: {e}")
    try:                                                                # 🎾 the tennis bonus (never blocks the main board)
        import sports_tennis
        sports_tennis.run(state, now, fetch=fetch)
    except Exception as e:                                              # noqa: BLE001
        print(f"tennis failed: {e}")
    if fetch:                                                           # 🕐 (11/3, data only) the pre-tip 1st-half
        try:                                                            # spread next to the full-game spread, NBA +
            import sports_h1log                                         # college hoops, next ~24h ->
            sports_h1log.log(games, now)                                # data/sports/h1_lines.jsonl.gz (the 1H lead's
        except Exception as e:                                          # noqa: BLE001 - re-test after 3-4 weeks)
            print(f"1H line log failed: {e}")
    if fetch:                                                           # 🔎 (11/2) does each source still answer a
        import sports_http                                              # PLAIN request on GitHub's servers? (the no-
        sports_http.run_check()                                         # disguise rule) -> source_status.json
    sd.save_games(games)
    _save("state.json", state)
    _save("model.json", model)
    _save("picks.json", picks)
    import sports_compound                                              # 🎯 the 6-compound challenge (tracking)
    sports_compound.sync(picks, now)
    import sports_dashboard
    try:
        engine_reads(games, model, picks)
    except Exception as e:                                             # noqa: BLE001 - never block the dashboard
        print(f"engine reads failed: {e}")
    sports_dashboard.write(picks, model, games, bankroll_series(picks), START_BANKROLL)
    return picks


if __name__ == "__main__":
    run(repick="--repick" in sys.argv, fetch="--offline" not in sys.argv)
