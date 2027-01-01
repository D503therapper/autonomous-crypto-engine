"""💰 Mid-day value plays (the owner, 10/1: "yes"): the board drops at 8 AM PT, the engine keeps checking the lines all
day, and a UNIT play it adds after the board is up gets ONE phone ping - sent only once the live dashboard shows it
(tools/early_ping.py). Leans never ping. The queue is written by the hourly run: every unit play marked `midday` that
went up since the last run's queue, so nothing rings twice and nothing gets missed between runs."""
import json
import os
from datetime import datetime, timedelta, timezone

import sports_data as sd

PATH = os.path.join(sd.DATA, "play_pings.json")
FRESH_MIN = 50                       # a queue older than this is a past run's: never re-sent
LOOKBACK = timedelta(hours=3)        # never a ping for a play that went up long ago (a first run / a missed push)


def _t(s):
    return datetime.strptime(s[:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)


def _load(path):
    try:
        with open(path or PATH) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def text(pk):
    """The push: the play, its price, its units, when it starts. Plain words."""
    import sports
    leg = pk["legs"][0]
    u = sports.units_for(pk)
    n = f"{int(u)}½" if u % 1 else f"{int(u)}"
    size = "½ unit" if u == 0.5 else f"{n} unit" + ("" if u == 1 else "s")      # (the cards' way: 1½ units, not 1.5u)
    t = _t(leg["start"]).astimezone(sports.PT)
    when = t.strftime("%-I:%M %p").replace(":00 ", " ")
    label = f"{sports.leg_label(leg)} {sports.fmt_american(leg['odds'])}"
    return (f"💰 NEW VALUE PLAY: {label}",
            f"{label} vs {'the ' if leg.get('league') in ('nfl', 'nba', 'mlb', 'nhl') else ''}{leg['opp']}, {size}. "
            f"Starts at {when} PT. It's on the dashboard now.")   # (10/2 audit: "vs the Pitt" for a college team)


def queue(picks, now, path=None):
    """-> this run's pings: the `midday` unit plays posted since the last queue (at most LOOKBACK ago), written for
    tools/early_ping.py. Written every run, empty when there's nothing."""
    import sports
    last = _load(path).get("at")
    since = max(_t(last), now - LOOKBACK) if last else now - LOOKBACK
    out = []
    for pk in picks:
        if not pk.get("midday") or pk.get("lean") or pk.get("status") != "open" or len(pk.get("legs") or []) != 1:
            continue
        if not since < _t(pk["posted"]) <= now or sports.units_for(pk) <= 0:
            continue
        leg = pk["legs"][0]
        title, body = text(pk)
        out.append({"gid": leg["game_id"], "side": leg["side"], "title": title, "body": body,
                    "ref": f"play:{pk['date']}:{leg['game_id']}"})
    with open(path or PATH, "w") as f:
        json.dump({"at": now.strftime("%Y-%m-%dT%H:%MZ"), "pings": out}, f)
    return out


def pending(now, path=None):
    q = _load(path)
    return (q.get("pings") or []) if q.get("at") and now - _t(q["at"]) <= timedelta(minutes=FRESH_MIN) else []


def send_queued(page, now=None, path=None, send_fn=None):
    """-> the pings sent: a fresh queue only, and only once the live `page` shows every one of them (its card)."""
    now = now or datetime.now(timezone.utc)
    q = pending(now, path)
    if not q or not all(f'data-gid="{p["gid"]}" data-side="{p["side"]}"' in page for p in q):
        return []                    # not live yet: wait (the caller checks again)
    send_fn = send_fn or (lambda p: sd.web_push(None, p["title"], p["body"], ref=p["ref"]))
    for p in q:
        send_fn(p)
    return q


# 💰 1/1 THE GRADER'S POSTS RING TOO (the 1/1 board check): the hourly run found nothing at 8:00 AM PT, the live watcher's
#   grader posted the Blackhawks +120 at 8:03 and the Panthers -142 at 8:49 - and the queue above is written by the
#   HOURLY run only, which next ran at 10:07 (the 9 AM one never started): the first phone rang two hours after the play
#   went up and 53 minutes before the Panthers' puck. From 1/2 the grader that posts a mid-day unit play hands it to a
#   small side process (sports_live.ping_posted -> wait_and_send below) that rings once the live page shows the card.
#   The hourly queue still names the play - the Worker rings a phone once per bet (the ref), so nothing rings twice. No
#   git, no queue file touched: a failure here only means the hourly run's ping is the one that lands. False = hourly only.
GRADER_PINGS = True
PAGE_URL = "https://d503therapper.github.io/autonomous-crypto-engine/sports/"


def for_picks(posted):
    """-> the pings for the picks a grader just posted: the `midday` unit plays among them (queue's own rules - one
    leg, open, never a lean, units on it). Writes nothing."""
    import sports
    out = []
    for pk in posted or []:
        if not pk.get("midday") or pk.get("lean") or pk.get("status") != "open" or len(pk.get("legs") or []) != 1:
            continue
        if sports.units_for(pk) <= 0:
            continue
        leg = pk["legs"][0]
        title, body = text(pk)
        out.append({"gid": leg["game_id"], "side": leg["side"], "title": title, "body": body,
                    "ref": f"play:{pk['date']}:{leg['game_id']}"})
    return out


def _page():
    import time
    import urllib.request
    try:
        import sports_http
        ua = sports_http.UA
    except Exception:                                        # noqa: BLE001
        ua = "D503-sports-engine/1.0 (personal picks dashboard)"
    req = urllib.request.Request(f"{PAGE_URL}?t={int(time.time())}", headers={"User-Agent": ua, "Cache-Control": "no-cache"})
    return urllib.request.urlopen(req, timeout=15).read().decode("utf-8", "replace")


def wait_and_send(pings, tries=24, wait_s=20, page_fn=None, send_fn=None, sleep_fn=None):
    """Ring each ping once the live page shows its card (never a ping for a play that is not on the dashboard): looks
    every wait_s seconds, tries times, and sends each one the first look it is up. -> the pings sent."""
    import time
    page_fn = page_fn or _page
    sleep_fn = sleep_fn or time.sleep
    send_fn = send_fn or (lambda p: sd.web_push(None, p["title"], p["body"], ref=p["ref"]))
    left, sent = list(pings or []), []
    for i in range(tries):
        if not left:
            break
        try:
            page = page_fn() or ""
        except Exception as e:                               # noqa: BLE001 - the next look tries again
            print(f"dashboard check failed: {str(e)[:60]}", flush=True)
            page = ""
        for p in list(left):
            if f'data-gid="{p["gid"]}" data-side="{p["side"]}"' in page:
                send_fn(p)
                sent.append(p)
                left.remove(p)
        if left and i < tries - 1:
            sleep_fn(wait_s)
    if sent:
        print(f"sent {len(sent)} mid-day value play ping(s) - the dashboard shows them", flush=True)
    if left:
        print(f"{len(left)} ping(s) left to the hourly run: the dashboard never showed the play", flush=True)
    return sent


if __name__ == "__main__":                                   # python sports_pings.py '<json list of pings>'
    import sys
    import time
    wait_and_send(json.loads(sys.argv[1]) if len(sys.argv) > 1 else [])
    time.sleep(6)                                            # (the pushes run in threads: let them finish)
