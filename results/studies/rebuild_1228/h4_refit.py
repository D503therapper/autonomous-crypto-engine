"""H4 - HOCKEY: THE DOSE. Do the hand-set points of the dog score carry the right size? A WALK-FORWARD refit: for each
season from 2021-22, every part's multiplier is fit on the seasons BEFORE it only (weighted least squares of won - close
on the parts' points, pulled toward 1.0 = the hand weight), then that season's dogs are scored with it. Never a season
scoring itself. Compared, same number of dogs taken a season: the hand score (capped), the hand stack uncapped, the
refit. Honest limit: the PARTS exist because studies found them on these same closes - that is true of the hand score
and the refit alike; the refit only asks whether the sizes are right."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hlib import *
import numpy as np

LAM = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
R = load("nhl")
dogs = [r for r in R if 100 <= r["odds"] <= 350 and r.get("dog_score") is not None and r.get("parts")]
for r in dogs:
    r["early"] = early_dec(r)
    r["unc"] = r["parts"].get("_uncapped", r["dog_score"])
    r["base"] = r.get("dog_base") or 0.0
cnt = defaultdict(int)
for r in dogs:
    for k, v in r["parts"].items():
        if k != "_uncapped" and v:
            cnt[k] += 1
DROP = {"ctx.opp_won"}                     # (the same fact as ctx.won - "both lost their last" - seen from both keys)
KEYS = sorted(k for k, n in cnt.items() if n >= 150 and k not in DROP)
print("parts refit:", ", ".join(KEYS))


def X(rs):
    """columns: the own-read base, each fitted part, the REST of the stack (the parts too rare to fit, at their hand size)"""
    m = np.zeros((len(rs), len(KEYS) + 2))
    for i, r in enumerate(rs):
        m[i, 0] = r["base"]
        s_ = 0.0
        for j, k in enumerate(KEYS):
            v = r["parts"].get(k) or 0.0
            m[i, j + 1] = v
            s_ += v
        m[i, -1] = r["unc"] - r["base"] - s_ - (r["parts"].get("ctx.opp_won") or 0.0) * 0   # the rest (keeps both-lost once: ctx.won carries it)
    return m / 100.0


def fit(rs, lam=LAM):
    x = X(rs)
    e = np.array([r["y"] - pm(r) for r in rs])
    w = np.array([1 / (pm(r) * (1 - pm(r))) for r in rs])
    xtx = (x * w[:, None]).T @ x
    pen = lam * np.diag(np.diag(xtx)) + 1e-9 * np.eye(x.shape[1])     # pull each multiplier toward 1 with the weight of lam x its own data
    return np.linalg.solve(xtx + pen, (x * w[:, None]).T @ e + pen @ np.ones(x.shape[1]))


seasons = sorted({r["sea"] for r in dogs})
print(f"seasons {seasons}, lam {LAM}")
tot = {"hand": [], "unc": [], "refit": []}
allb = None
for S in seasons:
    tr = [r for r in dogs if r["sea"] < S]
    te = [r for r in dogs if r["sea"] == S]
    if len({r["sea"] for r in tr}) < 3 or not te:
        continue
    b = fit(tr)
    sc = X(te) @ b * 100
    for r, v in zip(te, sc):
        r["refit"] = float(v)
    n_gate = sum(1 for r in te if r["dog_score"] >= 6)
    row = [f"{S}: {len(te)} dogs, the gate takes {n_gate}"]
    for nm, f in (("hand", lambda r: r["dog_score"]), ("unc", lambda r: r["unc"]), ("refit", lambda r: r["refit"])):
        top = sorted(te, key=f, reverse=True)[:n_gate]
        tot[nm] += top
        o = st(top)
        bsl, z, _ = slope(te, lambda r: f(r) / 100)
        row.append(f"{nm} {o['w']}-{o['n'] - o['w']} {o['roi']:+6.1f}% (slope {bsl:+.2f})")
    print("  " + " | ".join(row))
print("\nALL WALK-FORWARD SEASONS, the same number of dogs a season:")
for nm in tot:
    line(f"top by {nm}", tot[nm])
    e = [r for r in tot[nm] if r["early"]]
    o = st(e, key="early")
    print(f"      at the EARLY price: {o['w']}-{o['n'] - o['w']} {o['roi']:+.1f}% on {o['n']}")
both_ = [r for r in tot["hand"] if r in tot["refit"]]
only_h = [r for r in tot["hand"] if r not in tot["refit"]]
only_r = [r for r in tot["refit"] if r not in tot["hand"]]
line("both take it", both_)
line("the hand score only", only_h)
line("the refit only", only_r)
wf = [r for r in dogs if "refit" in r]
print("\nthe refit score's own dose (walk-forward seasons):")
for lo, hi in ((-99, -6), (-6, -3), (-3, 0), (0, 3), (3, 6), (6, 9), (9, 12), (12, 99)):
    line(f"refit {lo:+d}..{hi:+d}", [r for r in wf if lo <= r["refit"] < hi])
b, z, n = slope(wf, lambda r: r["refit"] / 100)
print(f"  slope of the refit on its test seasons {b:+.2f} (z{z:+.1f}, n{n}); the hand score there "
      f"{slope(wf, lambda r: r['dog_score'] / 100)[0]:+.2f}, uncapped {slope(wf, lambda r: r['unc'] / 100)[0]:+.2f}")
ll = lambda f: sum(-(r["y"] * math.log(min(.99, max(.01, pm(r) + f(r) / 100))) + (1 - r["y"]) * math.log(min(.99, max(.01, 1 - pm(r) - f(r) / 100)))) for r in wf)
print(f"  log-loss vs the close (x10,000 a dog; minus = better): hand {1e4 * (ll(lambda r: r['dog_score']) - ll(lambda r: 0)) / len(wf):+.1f}, "
      f"uncapped {1e4 * (ll(lambda r: r['unc']) - ll(lambda r: 0)) / len(wf):+.1f}, refit {1e4 * (ll(lambda r: r['refit']) - ll(lambda r: 0)) / len(wf):+.1f}")
b = fit(dogs)
print("\nTHE MULTIPLIERS on every season (what would be wired):")
for k, v in zip(["own-read base"] + KEYS + ["the rest"], b):
    print(f"   {k:22s} x{v:5.2f}   (fires {cnt.get(k, len(dogs))})")
