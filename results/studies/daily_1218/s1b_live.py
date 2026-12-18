"""12/18 daily studies S1b - the LIVE hockey Dogs of the Day since 10/31 (the 10/30 sizing) by the path: the dog score
on the leg against the gate of 6 (sports.NHL dog gate); + a placebo of the fallback's pool against the gated Dogs.
python results/studies/daily_1218/s1b_live.py"""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "dogs_1217"))
import xlib as X  # noqa: E402

out = []


def say(s=""):
    print(s)
    out.append(s)


def main():
    picks = json.load(open("data/sports/picks.json"))
    say("LIVE hockey Dogs of the Day / runner-ups, 10/31 on (score = the leg's dog_score; the gate is 6)")
    tot = {}
    for p in picks:
        if p.get("date", "") < "2026-10-31" or p.get("kind") not in ("dog", "play"):
            continue
        leg = p["legs"][0]
        if leg.get("league") != "nhl" or leg.get("market") != "ml" or (leg.get("odds") or 0) < 100:
            continue
        sc = leg.get("dog_score")
        if p["kind"] == "play" and not (p.get("dog_play") or p.get("dog_play_2u") or p.get("dog_play_1u")):
            continue
        path = "?" if sc is None else ("gated" if sc >= 6 else "fallback")
        u = p.get("units") or 0
        say(f"  {p['date']} {p['kind']:5s} {leg['team']:14s} {leg['odds']:+5d} {u}u score {sc} {path:9s} {p.get('status')} pnl {round((p.get('pnl') or 0) / 100 * (u or 0), 2) if p.get('status') in ('won', 'lost') else ''}")
        if p.get("status") in ("won", "lost"):
            k = (path, "short" if leg["odds"] <= 150 else "long")
            t = tot.setdefault(k, [0, 0, 0.0, 0.0])
            t[0] += p["status"] == "won"
            t[1] += p["status"] == "lost"
            t[2] += (p.get("pnl") or 0) / 100 * (u or 0)
            t[3] += u or 0
    for k, t in sorted(tot.items()):
        say(f"  {k}: {t[0]}-{t[1]}  {t[2]:+.2f}u on {t[3]:.1f}u")
    rows = [r for r in X.load() if r["league"] == "nhl" and r["market"] == "ml" and 100 <= r["odds"] <= 150]
    gated = [r for r in rows if r.get("kind") in ("dog", "dogplay") and r.get("dog_gate")]
    pool = [r for r in rows if not r.get("dog_gate") and 3 <= (r.get("dog_score") or -99) < 6
            and r.get("raw_own") is not None and r["raw_own"] - r["nv"] >= 0.02]
    a, b = X.st(pool), X.st(gated)
    rnd = random.Random(11)
    lo = sum(X.st(rnd.sample(gated, len(pool)))["over"] <= a["over"] for _ in range(2000))
    say(f"the fallback's pool {a['w']}-{a['n'] - a['w']} ({a['over']:+.1f} pts over the close) against the gated posted Dogs "
        f"{b['w']}-{b['n'] - b['w']} ({b['over']:+.1f}): a random {len(pool)} of the gated Dogs as low {lo} of 2,000")
    open(os.path.join(HERE, "s1b_live_out.txt"), "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
