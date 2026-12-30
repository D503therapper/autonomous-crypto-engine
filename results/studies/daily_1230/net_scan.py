"""12/30 daily studies - THE TIME-BOMB SCAN, the network half: run the suite with every socket connect refused and
named (a test that reaches for a real site passes or fails on what the site says that hour). The line "NET-REACH
<host>" prints inside the test that tried; the next "ok <name>" / "FAIL <name>" line names it.
    python results/studies/daily_1230/net_scan.py > out.txt"""
import os
import runpy
import socket
import sys

_real = socket.socket.connect


def _connect(self, addr, *a, **k):
    print("NET-REACH", addr, flush=True)
    raise OSError("net_scan: no network in a test")


socket.socket.connect = _connect
_gai = socket.getaddrinfo


def _getaddrinfo(host, *a, **k):
    print("NET-REACH dns", host, flush=True)
    if os.environ.get("NET_TRACE"):
        import traceback
        print("".join(traceback.format_stack(limit=14)[:-1]), flush=True)
    raise socket.gaierror("net_scan: no network in a test")


socket.getaddrinfo = _getaddrinfo
import traceback          # noqa: E402
import urllib.request     # noqa: E402

_open = urllib.request.OpenerDirector.open


def _open_said(self, req, *a, **k):
    url = req if isinstance(req, str) else req.full_url
    mine = [f"{os.path.basename(f.filename)}:{f.lineno} {f.name}" for f in traceback.extract_stack()
            if "/lib/python" not in f.filename and "net_scan" not in f.filename and "runpy" not in f.filename]
    print("NET-URL", url[:120], "<-", " < ".join(mine[-5:]), flush=True)
    return _open(self, req, *a, **k)


urllib.request.OpenerDirector.open = _open_said
sys.argv = ["sports_test.py"]
sys.path.insert(0, os.getcwd())
os.environ["KEEP_GOING"] = "1"
runpy.run_path("sports_test.py", run_name="__main__")
