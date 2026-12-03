"""12/3 daily studies - the EARLY-price printer (the 12/1 / 12/2 printer, copied from daily_1202/s_today.py): a cell
bet at the paid 8 AM look / ESPN's open against the same side at the close, the two sources apart, every season, and
a price-matched placebo."""
import math
import os
import random
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402,F401


def early_print(O, C, bands, placebo=(), pool="EVERY side"):
    for lo, hi, word in bands:
        O.p(f"\n== {word} (the paid 8 AM look where we hold it / ESPN's open 2023-26) - bet at the early price vs the same side at the close")
        for nm in sorted(C):
            rs = [r for r in C[nm] if lo <= r["eo"] <= hi]
            if len(rs) < 25:
                continue
            n = len(rs)
            w = sum(r["won"] for r in rs)
            ex = sum(r["ep"] for r in rs)
            var = sum(r["ep"] * (1 - r["ep"]) for r in rs)
            pe = lambda r: lib.profit(r["won"], lib.dec(r["eo"]))   # noqa: E731
            er = sum(pe(r) for r in rs) / n
            cr = sum(lib.profit(r["won"], lib.dec(r["co"])) for r in rs) / n
            mv = sum(r["cp"] - r["ep"] for r in rs) / n * 100
            sdm = (sum((r["cp"] - r["ep"] - mv / 100) ** 2 for r in rs) / n) ** 0.5
            mvt = (mv / 100) / (sdm / math.sqrt(n)) if sdm else 0.0
            a, b = [pe(r) for r in rs if r["src"] == "morning"], [pe(r) for r in rs if r["src"] == "open"]
            O.p(f"{nm[:70]:70s} n {n:5d} won {w:4d} vs {ex:6.1f} (z {(w - ex) / math.sqrt(var):+.2f}) early {er * 100:+6.1f}% close {cr * 100:+6.1f}%"
                f" | the close moved {mv:+.2f} pts (t {mvt:+.1f}) | 8 AM {sum(a) / max(1, len(a)) * 100:+.1f}%/{len(a)}"
                f" open {sum(b) / max(1, len(b)) * 100:+.1f}%/{len(b)}")
            seas = " ".join(f"{s % 100}:{sum(pe(r) for r in rs if r['s'] == s) / max(1, sum(1 for r in rs if r['s'] == s)) * 100:+.0f}/{sum(1 for r in rs if r['s'] == s)}"
                            for s in sorted({r["s"] for r in rs}))
            O.p(f"      seasons {seas}")
        bins = defaultdict(list)
        for r in C[pool]:
            if lo <= r["eo"] <= hi:
                bins[int(r["eo"] // 25)].append(lib.profit(r["won"], lib.dec(r["eo"])))
        for nm, fade in placebo:
            rs = [r for r in C[nm] if lo <= r["eo"] <= hi]
            if len(rs) < 40:
                continue
            got = sum(lib.profit(r["won"], lib.dec(r["eo"])) for r in rs) / len(rs)
            need = defaultdict(int)
            for r in rs:
                need[int(r["eo"] // 25)] += 1
            rnd, hit = random.Random(11), 0
            for _ in range(2000):
                v = sum(sum(rnd.sample(bins[b_], min(k, len(bins[b_])))) for b_, k in need.items()) / len(rs)
                hit += (v <= got) if fade else (v >= got)
            O.p(f"   price-matched placebo, {nm}: {hit} of 2000 random same-price sets did as {'badly' if fade else 'well'}")


