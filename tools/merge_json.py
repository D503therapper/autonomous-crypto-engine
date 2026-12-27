"""Git merge driver for the sports data files that more than one job writes at the same time
(data/sports/picks.json, data/sports/live_log.json, data/sports/tennis/picks.json and data/sports/early.json).

A line-by-line merge of two versions of these files once stitched two different 8-legs into one broken pick (9 legs,
the same game twice). This merges them record by record instead:
  picks.json    - one entry per (date, kind, round, games); a graded version beats an open one beats a waiting one
  live_log.json - one entry per live play id; a graded version beats an ungraded one, the longest best price is kept
  tennis/picks.json - one slate per date, one leg per pick id; a graded leg beats an ungraded one
Usage (set up in the workflows):  git config merge.sportsjson.driver "python tools/merge_json.py %O %A %B"
Writes the merged result to %A (ours) and exits 0 (no conflict)."""
import json
import sys

RANK = {"waiting": 0, "open": 1, "won": 2, "lost": 2, "push": 2, "void": 2}


def _load(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


NEVER_PULL_FROM = "2026-11-16"          # 📌 ONCE A PLAY IS POSTED, IT STAYS (the owner, 11/16: "we're not pulling plays
NEVER_PULL_AT = "2026-11-16T22:45"      # anymore. Once a play is posted, it stays. Otherwise, we look like some clowns."):
#   a merge never drops a POSTED board pick dated from NEVER_PULL_FROM because one job's copy no longer has it, and an
#   early play is never dropped for a pull stamped at / after NEVER_PULL_AT (the hour he said it, UTC) - the pulls made
#   before it stay pulled (nothing comes back). The one thing a merge still removes is a second copy of a bet we still
#   hold (the same day + game: two jobs posting at once, the Dog upgrade's stale copy).


def _pkey(p):
    if p.get("status") == "waiting":
        return (p.get("date"), p.get("kind"), "waiting")
    games = tuple(sorted(str(l.get("game_id")) + "|" + str(l.get("side")) for l in p.get("legs") or []))
    if p.get("kind") == "play" and (p.get("ncaab_play") or {}).get("slot") == "dog":   # (11/16: the 🔍 college hoops gap play
        return (p.get("date"), p.get("kind"), p.get("round") or 1, games, "slot")       #  and the dog slot on the SAME dog are
    #                                                                                      two picks - one key kept only one)
    return (p.get("date"), p.get("kind"), p.get("round") or 1, games)


def _twin(a, b):
    """The 🔍 college hoops gap play and the college hoops dog slot play on the SAME dog (sports.ncaab_twin): both count."""
    la, lb = (a.get("legs") or [{}])[0], (b.get("legs") or [{}])[0]
    if la.get("league") != "ncaab" or lb.get("league") != "ncaab" or la.get("game_id") != lb.get("game_id") \
            or la.get("side") != lb.get("side"):
        return False
    tag = lambda p: "gap" if p.get("gap") is not None else "dog" if (p.get("ncaab_play") or {}).get("slot") == "dog" else None  # noqa: E731
    return {tag(a), tag(b)} == {"gap", "dog"}


def _is_posted(p):
    return bool(isinstance(p, dict) and p.get("status") != "waiting" and p.get("legs") and (p.get("date") or "") >= NEVER_PULL_FROM)


def _held(p, rows):
    """Is this posted pick's bet still in `rows`? A straight pick: any pick that day on the same game (the same pick,
    its re-labelled copy after a Dog upgrade, the copy a double post left) - a twin needs its own copy. A parlay: the
    same day + kind + round."""
    legs = p.get("legs") or []
    if len(legs) == 1:
        tw = (p.get("ncaab_play") or {}).get("slot") == "dog" or p.get("gap") is not None
        for q in rows:
            if q.get("status") == "waiting" or q.get("date") != p.get("date"):
                continue
            if any(l.get("game_id") == legs[0].get("game_id") for l in q.get("legs") or []):
                if not tw or not _twin(p, q):
                    return True
        if p.get("kind") in ("lock", "dog"):                 # (one Lock / Dog a round - one_per_game's own second key)
            return any(q.get("status") != "waiting" and q.get("date") == p.get("date") and q.get("kind") == p.get("kind")
                       and (q.get("round") or 1) == (p.get("round") or 1) for q in rows)
        return False
    return any(q.get("status") != "waiting" and q.get("date") == p.get("date") and q.get("kind") == p.get("kind")
               and (q.get("round") or 1) == (p.get("round") or 1) for q in rows)


def keep_posted(rows, before):
    """📌 The 11/16 rule's net: every POSTED pick in `before` (the copy both jobs started from) whose bet `rows` no
    longer holds goes back in, as it was. -> (rows, the picks put back)."""
    back = []
    for p in before or []:
        if _is_posted(p) and not _held(p, rows) and not _held(p, back):
            back.append(p)
    return (rows + back if back else rows), back   # (10/2: two runs posted the same board 8
    #   minutes apart - with the post time in the key both copies stayed: the dashboard showed every pick twice) (10/1: two leans
    #   posted the same minute shared one key - the merge kept the Steelers and dropped the Kraken; the game is in it)


NEWS_KEYS = ("stale", "fresh", "gameday", "rep_status", "confirmed", "inj_now", "on_report", "rep_off_wait", "added_outs",
             "added_side", "stale_lines", "men_side", "src_notes", "facts_at")   # sports.fresh_card_facts' fields on a leg


def _newest_card_news(out, news):
    """🧾 12/27 THE BREAKDOWN TRUTH SWEEP: two jobs write picks.json (the hourly run, the live watcher's card news) and
    the copy that was "ours" won the whole pick - so a job that loaded the file BEFORE the other one wrote "Mike Evans
    is inactive" put its older words back over the newer ones until the next run found them again (the early plays got
    this fix on 11/19 - _newest_watch). The card-news fields of an UNGRADED leg come from the copy that was re-read
    last (leg["facts_at"], stamped by every fresh_card_facts pass). The pick, its side, price, units and grade are
    never touched - the words only."""
    for k, p in out.items():
        for leg in p.get("legs") or []:
            src = news.get((k, leg.get("game_id")))
            if not src or src is leg or leg.get("result") or str(src.get("facts_at") or "") <= str(leg.get("facts_at") or ""):
                continue
            for f in NEWS_KEYS:
                if f in src:
                    leg[f] = src[f]
                else:
                    leg.pop(f, None)


def merge_picks(ours, theirs, base=None):
    # (10/1 audit) three-way: a pick that was in the base and one side deleted stays deleted - unless the other side
    # changed it since (graded it, say): then it's kept. Without the base, a pulled pick came back on the next merge.
    gone = set()
    if base:
        b_ = {_pkey(p): p for p in base}
        o_, t_ = {_pkey(p): p for p in ours or []}, {_pkey(p): p for p in theirs or []}
        for k, p in b_.items():
            if (k not in o_ and t_.get(k, p) == p) or (k not in t_ and o_.get(k, p) == p):
                gone.add(k)
    out = {}
    late = set()                                             # (date, posted) of a run that re-posted a pick already up
    news = {}                                                # 🧾 12/27: (pick, game) -> the copy of the leg re-read last
    for p in (ours or []) + (theirs or []):
        k = _pkey(p)
        if k in gone:
            continue
        for leg in p.get("legs") or []:
            at = str(leg.get("facts_at") or "")
            if at and at > str((news.get((k, leg.get("game_id"))) or {}).get("facts_at") or ""):
                news[(k, leg.get("game_id"))] = leg
        old = out.get(k)
        if old is not None and _straight(p) and _straight(old) and (p.get("date") or "") >= STALE_FROM \
                and p.get("posted") and old.get("posted") and p["posted"] != old["posted"]:
            late.add((p.get("date"), max(p["posted"], old["posted"])))
        if old is not None and RANK.get(p.get("status"), 0) == RANK.get(old.get("status"), 0) \
                and (p.get("posted") or "9") < (old.get("posted") or "9") and not p.get("legs", [{}])[0].get("result"):
            out[k] = p                                       # (the same pick twice: the first one posted stays)
            continue
        if old is None or RANK.get(p.get("status"), 0) > RANK.get(old.get("status"), 0) or \
                (RANK.get(p.get("status"), 0) == RANK.get(old.get("status"), 0)
                 and sum(bool(l.get("result")) for l in p.get("legs") or []) > sum(bool(l.get("result")) for l in old.get("legs") or [])):
            out[k] = p
    _newest_card_news(out, news)
    for p in out.values():                                   # a parlay never carries the same game twice (a merge once
        seen, legs = set(), []                               # stitched the Marlins into an 8-leg twice)
        for leg in p.get("legs") or []:
            if leg.get("game_id") not in seen:
                seen.add(leg.get("game_id"))
                legs.append(leg)
        if legs:
            p["legs"] = legs
    # a waiting card never sits next to a posted play of the same kind that day
    posted = {(p.get("date"), p.get("kind")) for p in out.values() if p.get("status") != "waiting"}
    rows = [p for p in out.values() if p.get("status") != "waiting" or (p.get("date"), p.get("kind")) not in posted]
    demoted = {(p.get("date"), l.get("game_id"), l.get("side")) for p in rows   # (10/13) a Dog upgrade_dog turned into a
               if p.get("kind") == "play" and p.get("was_dog") for l in (p.get("legs") or [])[:1]}   # value play: the old
    rows = [p for p in rows if not (p.get("kind") == "dog" and not p.get("upgraded") and p.get("legs")   # Dog copy goes
                                    and (p.get("date"), p["legs"][0].get("game_id"), p["legs"][0].get("side")) in demoted)]
    rows = one_per_game(rows)
    if late:                                                 # 11/23: a stale run's OTHER picks never merge in (STALE_FROM)
        was = {_pkey(p) for p in base or []}
        for p in rows:
            if _straight(p) and (p.get("date"), p.get("posted")) in late and _pkey(p) not in was:
                print(f"merge: dropped {(p.get('legs') or [{}])[0].get('team')} of {p.get('date')} ({p.get('posted')}) - "
                      "posted by a run that never saw the board that was already up", file=sys.stderr)
        rows = [p for p in rows if not (_straight(p) and (p.get("date"), p.get("posted")) in late and _pkey(p) not in was)]
    rows, back = keep_posted(rows, base)                     # 📌 11/16: a posted pick is never dropped by a merge
    for p in back:
        print(f"merge: kept the posted {p.get('kind')} {(p.get('legs') or [{}])[0].get('team')} of {p.get('date')} - "
              "once a play is posted, it stays", file=sys.stderr)
    return sorted(rows, key=lambda p: (p.get("date") or "", p.get("posted") or "", p.get("kind") or ""))


RACE_FROM = "2026-10-17"
STALE_FROM = "2026-11-24"   # 11/23 board check: "results 16:20: 0 graded, 5 new" - the live watcher's grader ran on a copy
#   without the 8 AM board and posted its own: the Kings Dog, Indiana St and Washington again, plus San José St +105 and
#   a SECOND 🏀 NBA floor play (Pacers +160 - its copy held the Trail Blazers on the Embiid news; the NBA floor is one a
#   day). The 11/2 rule only spots a second board by a Lock / Dog that LOST to an earlier one - here the stale Dog was the
#   same Kings pick, the copies folded into one key and the two new picks merged in. From this date (picks dated on /
#   after it; the 11/23 picks are posted and stay): a run that re-posts a pick already up with a LATER posted stamp never
#   saw the board - none of its other new picks merge in (a pick both jobs already held - in the base - always stays; the
#   next run, seeing the whole board, posts whatever still clears the rules).


def _straight(p):
    legs = p.get("legs") or []
    return not (p.get("status") == "waiting" or len(legs) != 1 or (p.get("date") or "") < RACE_FROM
                or p.get("upgraded") or p.get("was_dog") or legs[0].get("result"))


def one_per_game(rows):
    """10/17: two jobs posted the board a minute apart and both copies stayed (two Locks, Wisconsin twice). One
    straight pick per game a day and one Lock / Dog per round: the first one posted stays (same as sports.one_per_game)."""
    def keys(p):
        ks = [(p.get("date"), "game", p["legs"][0].get("game_id")) +
              (("slot",) if p.get("kind") == "play" and (p.get("ncaab_play") or {}).get("slot") == "dog" else ())]   # (11/16: the
        #                                                  college hoops dog slot's twin of a 🔍 gap play is its own pick)
        if p.get("kind") in ("lock", "dog"):
            ks.append((p.get("date"), p.get("kind"), p.get("round") or 1))
        return ks
    first = {}
    for p in sorted(rows, key=lambda p: p.get("posted") or "9"):
        if _straight(p):
            for k in keys(p):
                first.setdefault(k, id(p))
    # 11/2: a run that never saw the 8 AM board (a stale copy - "results 16:33: 0 graded, 5 new") posted a WHOLE second
    # board; the rule above dropped its copies of the games we were on, and its lean on a new game (Troy -148) stayed as
    # a 6th pick. A run whose Lock / Dog lost to an earlier one of the same round is a second board: none of its picks stay.
    second = {(p.get("date"), p.get("posted")) for p in rows
              if _straight(p) and (p.get("date") or "") >= BOARD_FROM and p.get("kind") in ("lock", "dog")
              and first.get((p.get("date"), p.get("kind"), p.get("round") or 1)) not in (None, id(p))}
    rows = [p for p in rows if not _straight(p) or all(first.get(k) == id(p) for k in keys(p))]
    rows = [p for p in rows if not (_straight(p) and (p.get("date"), p.get("posted")) in second)]
    return lean_cap(rows)


BOARD_FROM = "2026-11-03"   # (posted picks before it stay as they are - Troy -148 on 11/2 is a posted pick)
BOARD_TARGET = 5            # sports.BOARD_TARGET - the leans fill the board to 5 picks, never past it
STRAIGHT_KINDS = ("lock", "dog", "solo", "night", "play", "lean")   # sports.STRAIGHT_KINDS


def lean_cap(rows):
    """The viewer leans only fill the board to BOARD_TARGET straight picks (sports.post_board): a lean that merged in
    with BOARD_TARGET straight picks already posted at or before it is a second run's copy - it never stays."""
    drop, by_day = set(), {}
    for p in rows:
        if p.get("status") != "waiting" and len(p.get("legs") or []) == 1 and p.get("kind") in STRAIGHT_KINDS:
            by_day.setdefault(p.get("date"), []).append(p)   # (graded ones count too - only an open lean is ever dropped)
    for day, ps in by_day.items():
        if (day or "") < BOARD_FROM:
            continue
        kept = []
        first_post = min((q.get("posted") or "9") for q in ps)   # (11/5: the opening board's own picks all share one
        #   posted minute - a 6th pick from the SAME run (the forced ⭐ side on top of 5) is the board, not a second run's
        #   copy; only a lean posted LATER than the opening board is ever capped. The 11/5 board - 3 plays, 3 leans incl.
        #   the Thursday NFL pick - lost its Bruins lean on a self-merge.)
        for p in sorted(ps, key=lambda p: (p.get("posted") or "9", p.get("kind") == "lean")):
            if p.get("kind") == "lean" and _straight(p) and (p.get("posted") or "9") > first_post and \
                    sum((q.get("posted") or "9") <= (p.get("posted") or "9") and not q.get("forced")
                        for q in kept) >= BOARD_TARGET:   # (11/5: the forced ⭐ pick is posted on top of the
                #                                           5-pick board - it never pushes a posted lean off it)
                drop.add(id(p))
                continue
            kept.append(p)
    return [p for p in rows if id(p) not in drop]


def merge_log(ours, theirs):
    plays = dict((ours or {}).get("plays") or {})
    for pid, e in ((theirs or {}).get("plays") or {}).items():
        old = plays.get(pid)
        if old is None:
            plays[pid] = e
            continue
        best = dict(e if (e.get("result") == "void" and old.get("result") != "void")   # a void (the owner's call) always
                    or (e.get("result") and not old.get("result")) else old)              # wins (10/2 audit)
        b = max(old.get("best_odds") or old.get("odds") or 0, e.get("best_odds") or e.get("odds") or 0)
        if b:
            best["best_odds"] = b
        plays[pid] = best
    return {**(ours or {}), "plays": plays}


def _is_tennis(rows):
    return isinstance(rows, list) and any(isinstance(r, dict) and "picks" in r and "legs" not in r for r in rows)


def merge_tennis(ours, theirs):
    """data/sports/tennis/picks.json: one slate per date, one leg per pick id; a graded leg beats an ungraded one.
    (10/3 audit: the engine's save rebased with -X theirs over a slate the live watcher had just graded - with no merge
    driver the engine's older copy won and the grade was lost till the next re-grade.)"""
    slates = {}
    for s_ in (ours or []) + (theirs or []):
        if not isinstance(s_, dict) or not s_.get("date"):
            continue
        cur = slates.get(s_["date"])
        if cur is None:
            slates[s_["date"]] = {**s_, "picks": [dict(l) for l in s_.get("picks") or []]}
            continue
        legs = {l.get("id"): l for l in cur["picks"]}
        for l in s_.get("picks") or []:
            old = legs.get(l.get("id"))
            if old is None or (l.get("result") is not None and old.get("result") is None):
                legs[l.get("id")] = dict(l)
        cur["picks"] = list(legs.values())
        for k, v in s_.items():                          # anything only the other side has (a parlay, a note)
            if k != "picks" and cur.get(k) is None:
                cur[k] = v
    return [slates[d] for d in sorted(slates)][-120:]


def _is_early(x):
    return isinstance(x, dict) and isinstance(x.get("picks"), list)


def _ekey(p):
    return (str(p.get("game_id")), p.get("market") or "ml", str(p.get("side")))


WATCH_KEYS = ("key_news", "key_out", "key_q", "key_back", "key_wait")   # sports_early.watch's fields on a row


def _newest_watch(merged, a, b):
    """🚑 11/19 sweep: two jobs write early.json. The copy that was "ours" won every field - so a job that loaded the
    file BEFORE the other one stamped "Deni Avdija ruled out" wrote its empty key_news back over the alert, and the
    card lost the ⚠️ line until the next hourly run found it again. The watch's fields come from the copy whose injury
    log (key_log) has the newest entry; the log itself is the union, in time order."""
    la, lb = list(a.get("key_log") or []), list(b.get("key_log") or [])
    if not la and not lb:
        return
    last = lambda l: max((str(e.get("t") or "") for e in l), default="")   # noqa: E731
    src = b if last(lb) > last(la) else a
    for k in WATCH_KEYS:
        if k in src:
            merged[k] = src[k]
    seen, log = set(), []
    for e in sorted(la + lb, key=lambda e: str(e.get("t") or "")):
        key = (e.get("t"), e.get("who"), e.get("st"))
        if key not in seen:
            seen.add(key)
            log.append(e)
    merged["key_log"] = log


def merge_early(ours, theirs, base=None):
    """data/sports/early.json (10/9 sweep): the hourly engine posts early plays and the live watcher's quick pass grades
    them - two jobs writing one file. Without a driver a conflicting hunk went to whichever job rebased (-X theirs):
    a just-posted early play vanished off the board, or a grade was lost. One pick per (game, market, side): a graded
    copy beats an ungraded one, a play one side pulled stays pulled (11/12: also when the other side touched its row),
    the pulled list and the first-seen prices are the union."""
    ours, theirs, base = ours or {}, theirs or {}, base or {}
    o_, t_ = {_ekey(p): p for p in ours.get("picks") or []}, {_ekey(p): p for p in theirs.get("picks") or []}
    gone = set()
    pulled = {str(x.get("game_id")): x for x in list(theirs.get("pulled") or []) + list(ours.get("pulled") or [])
              if isinstance(x, dict)}
    old_pulls = {(_ekey(x), x.get("posted")) for x in pulled.values()
                 if x.get("posted") and str(x.get("pulled_at") or x.get("pulled") or "")[:16] < NEVER_PULL_AT}
    #   📌 11/16, the owner: "Once a play is posted, it stays." Only a pull made BEFORE he said it still counts; a row a
    #   job's copy lost since then (or a pull stamped later) never takes a posted early play off the board.
    for k, p in {_ekey(p): p for p in base.get("picks") or []}.items():
        if (k not in o_ and t_.get(k, p) == p) or (k not in t_ and o_.get(k, p) == p):
            if not p.get("posted") or (k, p.get("posted")) in old_pulls:
                gone.add(k)
            else:
                print(f"merge: kept the posted early play {p.get('team')} {p.get('odds')} - once a play is posted, it stays",
                      file=sys.stderr)
    out = {}
    for k in list(o_) + [k for k in t_ if k not in o_]:
        if k in gone:
            continue
        a, b = o_.get(k), t_.get(k)
        if a is None or b is None:
            out[k] = dict(a or b)
            continue
        win, other = (b, a) if b.get("result") and not a.get("result") else (a, b)
        merged = dict(other)
        merged.update(win)                                   # (the graded copy wins; anything only the other had stays)
        _newest_watch(merged, a, b)                          # 🚑 11/19: the newest injury word wins, whichever copy has it
        out[k] = merged
    for k, p in {_ekey(p): p for p in base.get("picks") or []}.items():   # (a posted base row neither copy carries: back)
        if k not in out and k not in gone and p.get("posted"):
            out[k] = dict(p)
    rows = sorted(out.values(), key=lambda p: (p.get("posted") or "", str(p.get("game_id"))))
    rows = [p for p in rows if p.get("result") or (_ekey(p), p.get("posted")) not in old_pulls]
    #   (11/12 sweep: a PULLED play stays pulled even when the other job touched its row in between - the watch
    #    stamping a key player, a new field - which made the two copies differ, so the base check above kept it and the
    #    play sat on the board AND in the pulled list. The very post that was pulled (same game, side and post time)
    #    never comes back through a merge; a fresh re-post carries a new post time, and a graded row is never dropped.)
    first = dict(theirs.get("first_seen") or {})
    first.update(ours.get("first_seen") or {})
    merged = {**theirs, **ours, "picks": rows}
    if pulled or "pulled" in ours or "pulled" in theirs:
        merged["pulled"] = list(pulled.values())
    if first or "first_seen" in ours or "first_seen" in theirs:
        merged["first_seen"] = first
    if ours.get("launched") or theirs.get("launched"):
        merged["launched"] = ours.get("launched") or theirs.get("launched")
    seen = {}                                                # 🏀 11/15 audit: the main-guys-sit over's 50-minute clock
    for src in (theirs, ours):                               # ("nba_out_seen" {game: [first seen, the men]}) went to
        for gid, v in (src.get("nba_out_seen") or {}).items():   # whichever copy was "ours" - the grader's copy, loaded
            try:                                             # before the engine stamped the clock, wiped it and the
                if gid not in seen or str(v[0]) < str(seen[gid][0]):   # wait started over an hour later (a play that
                    seen[gid] = v                            # should post an hour before the tip posted minutes before
            except (TypeError, IndexError, KeyError):        # it, or not at all). The union, the earliest stamp a game.
                continue
    if seen or "nba_out_seen" in ours or "nba_out_seen" in theirs:
        merged["nba_out_seen"] = seen
    return merged


PARLAYS = ("two", "three", "four", "eight")
OWNER_REMOVED = (("2026-11-18", "ncaab:401911377", "gap"),)   # sports.OWNER_REMOVED's twin (this merge runs without the engine)


def _owner_removed(p):
    if not isinstance(p, dict) or not p.get("legs"):
        return False
    k = "gap" if p.get("gap") is not None else "slot" if (p.get("ncaab_play") or {}).get("slot") == "dog" else p.get("kind")
    return any(p.get("date") == d and ((p["legs"][0] or {}).get("game_id")) == g and k == kd for d, g, kd in OWNER_REMOVED)


def _lean_row(p):
    """🚫 11/16 (the owner: leans out of existence): a posted no-units lean - sports.is_lean_pick's light twin (this
    merge runs without the engine): flagged a lean, or every leg lean-tier, with no units on it."""
    if not isinstance(p, dict) or p.get("status") == "waiting" or not p.get("legs") or p.get("kind") in PARLAYS:
        return False
    legs = p.get("legs") or []
    flagged = bool(p.get("lean")) or p.get("kind") == "lean" or all(isinstance(l, dict) and l.get("tier") == "lean" for l in legs)
    return flagged and not (p.get("units") or p.get("units_posted"))


def main(base, ours_path, theirs_path):
    ours, theirs = _load(ours_path), _load(theirs_path)
    if _is_early(ours) or _is_early(theirs):
        b_ = _load(base) if base else None
        merged = merge_early(ours if _is_early(ours) else {}, theirs if _is_early(theirs) else {},
                             b_ if _is_early(b_) else None)
    elif _is_tennis(ours) or _is_tennis(theirs):
        merged = merge_tennis(ours if isinstance(ours, list) else [], theirs if isinstance(theirs, list) else [])
    elif isinstance(ours, list) or isinstance(theirs, list):
        b_ = _load(base) if base else None
        merged = merge_picks(ours if isinstance(ours, list) else [], theirs if isinstance(theirs, list) else [],
                             b_ if isinstance(b_, list) else None)
        merged = [p for p in merged if not _lean_row(p) and not _owner_removed(p)]    # 🚫 11/16: no leans, ever (sports.LEANS_GONE) - an older
        #                                                    run's copy never brings one back
    else:
        merged = merge_log(ours, theirs)
    with open(ours_path, "w") as f:
        json.dump(merged, f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
