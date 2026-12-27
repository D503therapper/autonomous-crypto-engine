"""12/27 daily studies - the board check: THE PAGE on the first core board's morning (12/28, 8:40 AM PT) when the core
posts NOTHING on the board - rendered offline off today's files with the clock moved and the 12/28 board stamped as
run. What it must show: the empty-board note (never "picks drop at 8 AM"), no 🏈 NIGHT FOOTBALL card, no lean, no
error. Then the same morning with one hockey play up (a copy of an old posted pick moved to 12/28) - the note is gone.
Nothing is written.  python results/studies/daily_1227/page_1228.py"""
import copy
import html
import re
import sys
import time
from datetime import datetime, timezone

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports  # noqa: E402
import sports_data as sd  # noqa: E402
import sports_dashboard as dash  # noqa: E402
import sports_lingo  # noqa: E402

AT = datetime(2026, 12, 28, 16, 40, tzinfo=timezone.utc)


class Clock(datetime):
    @classmethod
    def now(cls, tz=None):
        return AT.astimezone(tz) if tz else AT.replace(tzinfo=None)


dash.datetime = Clock
games = sd.load_games()
model = copy.deepcopy(sports._load("model.json", {"params": {}}))
model.setdefault("board_ran", {})["2026-12-28"] = "2026-12-28T16:00Z"
picks = sports.dedupe_picks(sports._load("picks.json", []))
for name, pk in (("EMPTY", picks), ("ONE HOCKEY PLAY", None)):
    if pk is None:
        old = next(p for p in reversed(picks) if p["legs"] and p["legs"][0].get("league") == "nhl" and p["status"] in ("won", "lost"))
        new = copy.deepcopy(old)
        new.update(date="2026-12-28", status="open", posted="2026-12-28T16:00Z", pnl=0.0)
        new["legs"][0].update(result=None, start="2026-12-29T03:00Z")
        pk = picks + [new]
    page = dash.render(copy.deepcopy(pk), model, games, [], 100000, int(time.time() * 1000))
    txt = html.unescape(re.sub(r"<[^>]+>", " ", page))
    note = html.unescape(re.sub(r"<[^>]+>", "", dash._noplay_note("2026-12-28")))
    print(f"== {name}: page {len(page):,} bytes")
    print("   the empty-board note on the page:", dash._noplay_note("2026-12-28") in page, "|", note)
    print("   'picks drop' / 8 AM note on the page:", dash._drop_note("2026-12-28") in page)
    print("   NIGHT FOOTBALL card:", "NIGHT FOOTBALL" in txt, "| a lean card / record:", "JUST A LEAN" in txt or "🟡" in txt,
          "| Traceback:", "Traceback" in page)
    i = page.find('class="drop')
    print("   the board area:", " ".join(txt[txt.find("QUESTION BOX") - 900: txt.find("QUESTION BOX")].split())[-500:])
# what the page still SAYS about the kinds the core board turned off (a standing claim on the page, outside the results)
body = txt[:txt.find("THE RESULTS")] if "THE RESULTS" in txt else txt
for w in ("every day", "Every day", "Monday", "Thursday", "night football", "Night Football", "NBA dog", "play a day", "at least one"):
    for m in re.finditer(w, body):
        print(f"   SAYS [{w}]:", " ".join(body[max(0, m.start() - 110): m.end() + 110].split()))
