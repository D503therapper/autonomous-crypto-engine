"""12/6 daily studies - run today's regression tests alone (the whole suite is `timeout 900 python sports_test.py`).
python results/studies/daily_1206/run_tests.py"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_test as t  # noqa: E402


def main():
    for nm in sorted(n for n in dir(t) if n.startswith("test_daily_1206_")):
        getattr(t, nm)()
        print("ok", nm)


if __name__ == "__main__":
    main()
