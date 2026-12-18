"""Regression tests (2026-10-01): the engine froze at 08:06 UTC with no output; git calls had no time limit and
nothing restarted a hung loop."""
import time

import run_live


def test_watchdog_fires_when_loop_stalls():
    fired = []
    run_live._tick[0] = time.time() - 10
    t = run_live.watchdog(limit=5, exit_fn=lambda: fired.append(1), every=0.05)
    t.join(timeout=2)
    assert fired == [1]


def test_watchdog_quiet_while_ticking():
    fired = []
    run_live._tick[0] = time.time()
    run_live.watchdog(limit=5, exit_fn=lambda: fired.append(1), every=0.05)
    time.sleep(0.3)
    assert not fired


def test_hung_git_is_bounded():
    old = run_live.GIT_TIMEOUT
    run_live.GIT_TIMEOUT = 1
    try:
        t0 = time.time()
        assert run_live.sh("sleep 5") == 124 and time.time() - t0 < 3
        assert run_live.sh("true") == 0
    finally:
        run_live.GIT_TIMEOUT = old


def test_git_unjam_clears_stale_lock_and_rebase():
    # 13:06 2026-10-01: no hourly save after a time-limited git was killed mid-pull (lock + rebase left behind)
    import os, subprocess, tempfile
    d = tempfile.mkdtemp()
    cwd = os.getcwd()
    try:
        os.chdir(d)
        subprocess.run("git init -q && git -c user.name=t -c user.email=t@t commit -q --allow-empty -m x", shell=True, check=True)
        open(".git/index.lock", "w").close()
        os.utime(".git/index.lock", (time.time() - 600, time.time() - 600))
        os.makedirs(".git/rebase-merge")
        open("f", "w").write("1")
        assert subprocess.run("git add f", shell=True, stderr=subprocess.DEVNULL).returncode != 0   # jammed
        run_live.git_unjam()
        assert not os.path.exists(".git/index.lock") and not os.path.isdir(".git/rebase-merge")
        assert subprocess.run("git add f", shell=True).returncode == 0
        open(".git/index.lock", "w").close()                       # a fresh lock (a git still running) stays
        run_live.git_unjam()
        assert os.path.exists(".git/index.lock")
    finally:
        os.chdir(cwd)


def test_flush_log_copies_only_new_lines():
    # 13:06 2026-10-01: a tracked run.log written every second broke the hourly pull; the live log is untracked now
    import os, tempfile
    d = tempfile.mkdtemp()
    live, out, off = (os.path.join(d, n) for n in ("live", "out", "off"))
    open(out, "w").write("old\n")
    open(live, "w").write("a\nb\n")
    run_live.flush_log(live, out, off)
    open(live, "a").write("c\n")
    run_live.flush_log(live, out, off)
    run_live.flush_log(live, out, off)                      # nothing new: nothing added
    assert open(out).read() == "old\na\nb\nc\n"
    open(live, "w").write("x\n")                            # a new run's fresh live log
    run_live.flush_log(live, out, off)
    assert open(out).read().endswith("c\nx\n")


def test_force_sync_publishes_our_paths_without_a_merge():
    # 10-28 15:22-21:13: every hourly pull --rebase failed for six hours; the fallback publishes our changed paths
    # on top of the remote branch with plumbing (no merge), our version on our paths, theirs everywhere else
    import os, subprocess, tempfile
    r = tempfile.mkdtemp()
    cwd = os.getcwd()

    def sh(c, d):
        subprocess.run(c, shell=True, check=True, cwd=d, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def put(path, data):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "wb").write(data)
    try:
        sh("git init -q --bare -b main remote.git && git clone -q remote.git a", r)
        a, b = os.path.join(r, "a"), os.path.join(r, "b")
        sh("git config user.email t@t && git config user.name t", a)
        for p, v in (("data/dex/eq.csv", b"1\n"), ("data/blob.bin", b"\x00\x01"), ("data/sports/s.json", b"{}"),
                     ("data/gone.txt", b"x")):
            put(os.path.join(a, p), v)
        sh("git add -A && git commit -qm init && git push -q origin main && cd .. && git clone -q remote.git b", a)
        sh("git config user.email t@t && git config user.name t", b)
        put(os.path.join(b, "data/blob.bin"), b"\x00\x02")                # another session pushes first
        put(os.path.join(b, "data/sports/s.json"), b'{"a":1}')
        sh("git commit -qam other && git push -q origin main", b)
        put(os.path.join(a, "data/blob.bin"), b"\x00\x03")                # the engine's unpushed hour
        put(os.path.join(a, "data/dex/eq.csv"), b"1\n2\n")
        os.remove(os.path.join(a, "data/gone.txt"))
        sh("git add -A && git commit -qm engine", a)
        os.chdir(a)
        assert run_live.force_sync()
        sh("git fetch -q && git reset -q --hard origin/main", b)
        rd = lambda p: open(os.path.join(b, p), "rb").read()
        assert rd("data/dex/eq.csv") == b"1\n2\n" and rd("data/blob.bin") == b"\x00\x03"   # ours on our paths
        assert rd("data/sports/s.json") == b'{"a":1}'                                     # theirs elsewhere
        assert not os.path.exists(os.path.join(b, "data/gone.txt"))
        head = subprocess.run("git rev-parse HEAD origin/main", shell=True, capture_output=True, text=True).stdout.split()
        assert head[0] == head[1]                                       # local branch now matches the remote
        assert run_live.force_sync()                                    # nothing left to publish
    finally:
        os.chdir(cwd)


def test_sync_error_published_with_the_dashboard():
    # 10-29: hourly saves failed for hours with no way to read why; the error rides the minute dashboard push
    import os, subprocess, tempfile
    err = {}
    assert run_live.sh("echo boom >&2; exit 3", capture_output=True, text=True, err=err, tag="push") == 3
    assert "rc 3" in err["push"] and "boom" in err["push"]
    r, cwd = tempfile.mkdtemp(), os.getcwd()
    try:
        subprocess.run("git init -q --bare -b main remote.git && git clone -q remote.git a && cd a && "
                       "git config user.email t@t && git config user.name t && mkdir docs && echo x > docs/index.html && "
                       "git add -A && git commit -qm i && git push -q origin main", shell=True, check=True, cwd=r,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.chdir(os.path.join(r, "a"))
        run_live.SYNC_ERR.clear()
        run_live.SYNC_ERR["push"] = err["push"]
        open("docs/index.html", "w").write("y\n")
        gap, run_live.PAGES_GAP_S = run_live.PAGES_GAP_S, 0           # (the fresh repo's commit is seconds old)
        try:
            run_live.push_docs()
        finally:
            run_live.PAGES_GAP_S = gap
        shown = subprocess.run("git fetch -q && git show origin/main:docs/engine_sync.txt", shell=True,
                               capture_output=True, text=True).stdout
        assert "[push]" in shown and "boom" in shown, shown
    finally:
        run_live.SYNC_ERR.clear()
        os.chdir(cwd)


def test_run_log_rotates_under_the_github_limit():
    # 10-29: data/run.log hit 100 MB and GitHub refused every hourly save; it rotates into data/run_logs/ now
    import gzip, os, tempfile
    d = tempfile.mkdtemp()
    live, out, off = (os.path.join(d, n) for n in ("live", "run.log", "off"))
    noise = (b"/x/yfinance/utils.py:568: Pandas4Warning: The inplace keyword in DataFrame.sort_index is deprecated\n"
             b"See https://pandas.pydata.org/docs/dev/whatsnew/v3.1.0.html#deprecation-inplace for more details.\n"
             b"  quotes.sort_index(inplace=True)\n")
    open(live, "wb").write(b"keep 1\n" + noise + b"keep 2\n")
    run_live.flush_log(live, out, off)
    assert open(out, "rb").read() == b"keep 1\nkeep 2\n"                      # the warning spam never lands
    open(out, "ab").write(b"y" * 2000 + b"\n")
    dest = run_live.rotate_log(out, limit=1000)
    assert dest and os.path.dirname(dest).endswith("run_logs")
    assert gzip.open(dest).read().startswith(b"keep 1\nkeep 2\n")                 # history kept, zipped
    assert os.path.getsize(out) < 200 and b"log rotated" in open(out, "rb").read()
    assert run_live.rotate_log(out, limit=1000) is None                         # small again: left alone


def test_minute_push_never_cancels_a_site_rebuild():
    # 12-12: the minute push cancelled GitHub Pages' rebuild every time (56 of 75 pushes an hour) - the sports page
    # showed a graded pick half an hour late. It waits while main got a push in the last PAGES_GAP_S seconds.
    import os, subprocess, tempfile
    r, cwd = tempfile.mkdtemp(), os.getcwd()
    sh = lambda c, d: subprocess.run(c, shell=True, check=True, cwd=d, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    head = lambda: subprocess.run("git fetch -q && git rev-parse origin/main", shell=True, capture_output=True,
                                  text=True).stdout.strip()
    try:
        sh("git init -q --bare -b main remote.git && git clone -q remote.git a && cd a && "
           "git config user.email t@t && git config user.name t && mkdir docs && echo x > docs/index.html && "
           "git add -A && git commit -qm i && git push -q origin main", r)
        os.chdir(os.path.join(r, "a"))
        run_live.SYNC_ERR.clear()
        before = head()
        open("docs/index.html", "w").write("y\n")
        assert run_live.PAGES_GAP_S >= 80                               # longer than a rebuild (~70 s)
        run_live.push_docs()
        assert head() == before                                         # main was pushed seconds ago: wait
        sh("git commit -q --amend --no-edit --date='2026-01-01T00:00:00' && "
           "GIT_COMMITTER_DATE='2026-01-01T00:00:00' git commit -q --amend --no-edit && git push -q -f origin main",
           os.path.join(r, "a"))
        before = head()
        open("docs/index.html", "w").write("z\n")
        run_live.push_docs()
        assert head() != before                                         # quiet for a while: it goes out
        shown = subprocess.run("git show origin/main:docs/index.html", shell=True, capture_output=True, text=True).stdout
        assert shown == "z\n", shown
    finally:
        os.chdir(cwd)


def test_dead_stock_holding_is_closed_at_its_last_price():
    """ROKU (2026-12-18): taken over, bars stopped 11-09, held at its last price for six weeks."""
    from engine import Portfolio
    day = 86_400_000
    pf = Portfolio(500.0, fee=0.0, slippage=0.0)
    pf.buy(0, "ROKU", 80.0, 160.0, 0.0)
    pf.buy(0, "AAPL", 80.0, 100.0, 0.0)
    t0 = 1_800_000_000_000
    data = {"SPY": [{"t": t0 + 30 * day, "c": 700.0}],
            "ROKU": [{"t": t0, "c": 162.0}],                 # last bar 30 days before SPY's
            "AAPL": [{"t": t0 + 29 * day, "c": 110.0}]}      # a day behind: still trading
    assert run_live.close_dead_holdings(pf, data, "SPY") == ["ROKU"]
    assert "ROKU" not in pf.positions and "AAPL" in pf.positions
    t = pf.trades[-1]
    assert t["side"] == "SELL" and abs(t["price"] - 162.0) < 1e-6 and "stopped trading" in t["reason"]
    assert run_live.close_dead_holdings(pf, {"SPY": data["SPY"]}, "SPY") == []   # no bars at all: a feed miss, kept
    assert run_live.close_dead_holdings(pf, {"AAPL": data["AAPL"]}, "SPY") == []  # no benchmark: never guess


if __name__ == "__main__":
    for f in (test_watchdog_fires_when_loop_stalls, test_watchdog_quiet_while_ticking, test_hung_git_is_bounded,
              test_git_unjam_clears_stale_lock_and_rebase, test_flush_log_copies_only_new_lines,
              test_force_sync_publishes_our_paths_without_a_merge, test_sync_error_published_with_the_dashboard,
              test_run_log_rotates_under_the_github_limit, test_minute_push_never_cancels_a_site_rebuild,
              test_dead_stock_holding_is_closed_at_its_last_price):
        f()
        print("ok", f.__name__)
