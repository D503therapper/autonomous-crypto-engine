"""12/11 fights study - get the public UFC files at pinned commits (anonymous git clone from GitHub, nothing else).
  nlbair/ufc-data @a9c65430  (CC BY 4.0): every UFC fight 2/2013 - 10/2026 off ufcstats, BestFightOdds' opening line and
       closing range, ages / reach / stance, the weekly rank, judges' cards.
  shortlikeafox/ultimate_ufc_dataset @31d29415: UFC fights 3/2010 - 3/2026 with one closing moneyline and the
       method props' prices (wins by decision / KO / submission). Used for the pre-2013 warm-up and the prop cells.
Usage: FIGHTS_CACHE=/tmp/fights_cache python build_ufc.py   (then study_ufc.py)"""
import os, subprocess, sys
CACHE = os.environ.get("FIGHTS_CACHE", "/tmp/fights_cache")
PINS = {"ufc-data": ("https://github.com/nlbair/ufc-data", "a9c65430b3c5cb6e6351940f36e03b2adeb908d0"),
        "ultimate_ufc_dataset": ("https://github.com/shortlikeafox/ultimate_ufc_dataset", "31d2941509506c9f20e02a5f1de9c253c5289f9c"),
        "ringrank": ("https://github.com/Mykeil-tzul/ringrank", "a468eefb5b8da3fecc96d70d1f2f04001931c09b")}   # Open Boxing's world-title-bout archive (boxing, no prices)
os.makedirs(CACHE, exist_ok=True)
for name, (url, sha) in PINS.items():
    p = os.path.join(CACHE, name)
    if not os.path.isdir(p):
        subprocess.check_call(["git", "clone", "-q", url, p])
    subprocess.check_call(["git", "-C", p, "checkout", "-q", sha])
    print(name, "at", sha[:8])
