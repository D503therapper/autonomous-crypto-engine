"""12/30 daily studies - THE TIME-BOMB SCAN: run the whole suite with the clock moved (the 12/30 outage's class - a
test that reads the real clock, alone or with the live data files, and passes only today). Every module gets a
datetime / date whose now() / today() is SHIFT hours ahead, time.time() too; KEEP_GOING lists every failure.
    KEEP_GOING=1 python results/studies/daily_1230/clock_scan.py <hours> > out.txt
A test that fails here and passes on the real clock reads the clock (or the clock against data/sports files)."""
import datetime as _dt
import os
import runpy
import sys
import time as _time

SHIFT = float(sys.argv[1]) if len(sys.argv) > 1 else 24 * 9
_D = _dt.timedelta(hours=SHIFT)
_real = _dt.datetime
_real_time = _time.time


class FakeDT(_real):
    @classmethod
    def now(cls, tz=None):
        r = _real.now(tz) + _D
        return cls(r.year, r.month, r.day, r.hour, r.minute, r.second, r.microsecond, r.tzinfo)

    @classmethod
    def utcnow(cls):
        r = _real.utcnow() + _D
        return cls(r.year, r.month, r.day, r.hour, r.minute, r.second, r.microsecond)

    @classmethod
    def today(cls):
        return cls.now()


class FakeDate(_dt.date):
    @classmethod
    def today(cls):
        r = (_real.now() + _D).date()
        return cls(r.year, r.month, r.day)


_dt.datetime = FakeDT
_dt.date = FakeDate
_time.time = lambda: _real_time() + SHIFT * 3600
sys.argv = ["sports_test.py"]
sys.path.insert(0, os.getcwd())
os.environ["KEEP_GOING"] = "1"
runpy.run_path("sports_test.py", run_name="__main__")
