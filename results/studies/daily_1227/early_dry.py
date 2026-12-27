"""12/27 daily studies - the board check: THE EARLY BOX under the core board. A dry run of sports_early.post offline on
a COPY of early.json (nothing real is written), no injury feed (every team reads "nobody listed"), at a given UTC time:
what the early box would post, and every football / NBA-dog spot candidate the scan finds with what the core rule
says about it.   python results/studies/daily_1227/early_dry.py 2026-12-28T04:00 [more times]"""
import copy
import json
import os
import shutil
import sys
import tempfile
from datetime import datetime, timezone

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports  # noqa: E402
import sports_data as sd  # noqa: E402
import sports_early as se  # noqa: E402
import sports_verify  # noqa: E402
sports_verify.ON[0] = False

games = sd.load_games()
inj = {}
for g in games.values():
    if g["start"] > "2026-12-01":
        inj.setdefault(g["league"], {}).update({g["home"]: [], g["away"]: []})
sd.fetch_injuries = lambda lg: inj.get(lg)
sports.load_states(games)
for when in sys.argv[1:]:
    now = datetime.strptime(when, "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
    model = copy.deepcopy(sports._load("model.json", {"params": {}}))
    tmp = os.path.join(tempfile.mkdtemp(), "early.json")
    shutil.copy(os.path.join(sd.DATA, "early.json"), tmp)
    st = se.load(tmp)
    print(f"\n== {when} UTC")
    ok0 = se.early_ok

    def ok(c, *a, _ok0=ok0, **k):                # every side that gets as far as the pre-post check, by name
        if c.get("market") != "total" and c.get("league") in ("nfl", "ncaaf", "nba"):
            print(f"   REACHED THE PRE-POST CHECK: {c.get('spot')} {c.get('league')} {c.get('team')} {c.get('odds')} "
                  f"start {c.get('start')} | the core rule: {se.core_off(c) or 'NOT OFF'}")
        return _ok0(c, *a, **k)
    se.early_ok = ok
    new = se.post(games, model, now, inj, path=tmp)
    se.early_ok = ok0
    print(f"   POSTED {len(new)}:", [(c.get("spot"), c.get("league"), c.get("team"), c.get("odds"), c.get("units"), c.get("start")) for c in new])
