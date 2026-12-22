"""S7 - DEAD WEIGHT, TESTED OUT OF SAMPLE. For each league: on TRAIN only (2023-25 seasons) mark every part of the dog
score whose direction test is not positive (dir z <= 0.5: the dogs it lifts do not win more / the dogs it cuts do not
lose more) - then re-build the score WITHOUT those parts and compare the two scores on the seasons the cut never saw
(held 2025-26 + NOW): the slope of the score against the close (b: 1 = every point of score is a point of win chance),
and the dogs over the gate under each score. Also the reverse control: the score with ONLY the dropped parts."""
import math
from collections import defaultdict
import alib as A

R = [r for r in A.load() if r.get("parts") and r.get("dog_score") is not None and 100 <= r["odds"] <= 350 and r.get("p_market")]
GATE = {"nhl": 6.0, "nba": 4.0, "nfl": 8.0, "ncaaf": 4.0}
JOINT = {"ctx.opp_won": "ctx.won", "more.opp_rest": "more.rest", "more.games_in": "more.last_year_wp"}   # one fact listed twice by the ablation


def dz(rs, key):
    v = sum((1 if r["parts"][key] > 0 else -1) * (r["y"] - r["p_market"]) for r in rs)
    sd = math.sqrt(sum(r["p_market"] * (1 - r["p_market"]) for r in rs))
    return v / sd if sd else 0.0


def slope(rs, f):
    sxx = sum(f(r) ** 2 for r in rs)
    if not sxx:
        return 0, 0
    b = sum(f(r) * (r["y"] - r["p_market"]) for r in rs) / sxx
    res = sum((r["y"] - r["p_market"] - b * f(r)) ** 2 for r in rs) / max(1, len(rs) - 1)
    return b, b / math.sqrt(res / sxx)


def score(r, drop=(), only=None):
    """the capped study points re-summed from the parts (a joint fact counted once) + the base"""
    sp = 0.0
    for k, v in r["parts"].items():
        if k == "_uncapped" or k in JOINT:
            continue
        if k in drop or (only is not None and k not in only):
            continue
        sp += v
    return r["dog_base"] + max(-6, min(6, sp)), sp


for lg in ("nhl", "nba", "nfl", "ncaaf"):
    rs = [r for r in R if r["league"] == lg]
    tr, te = [r for r in rs if r["half"] == "train"], [r for r in rs if r["half"] != "train"]
    keys = defaultdict(int)
    for r in tr:
        for k in r["parts"]:
            if k != "_uncapped" and k not in JOINT:
                keys[k] += 1
    drop = sorted(k for k, n in keys.items() if n >= 25 and dz([r for r in tr if k in r["parts"]], k) <= 0.5)
    keep = sorted(k for k, n in keys.items() if n >= 25 and k not in drop)
    # how well does the re-sum match the row's own score (parts are one-at-a-time ablations: interactions make it approximate)
    close = sum(1 for r in rs if abs(score(r)[0] - r["dog_score"]) < 0.51) / len(rs)
    print(f"\n==================== {lg}: train {len(tr)} dogs, unseen (held + NOW) {len(te)}; the parts re-sum to the row's score (within half a point) on {100 * close:.0f}% of dogs")
    print(f"  DROPPED on train (dir z <= 0.5): {', '.join(drop) or '-'}")
    print(f"  KEPT: {', '.join(keep)}")
    print("  -- how the dropped parts then did on the UNSEEN seasons (dir z; + = the weight was right after all)")
    for k in drop:
        fs = [r for r in te if k in r["parts"]]
        if len(fs) >= 15:
            print(f"     {k:24s} unseen fires {len(fs):4d}  dir z {dz(fs, k):+5.2f}   (train {dz([r for r in tr if k in r['parts']], k):+5.2f})")
    print("  -- how the kept parts then did on the UNSEEN seasons")
    for k in keep:
        fs = [r for r in te if k in r["parts"]]
        if len(fs) >= 15:
            print(f"     {k:24s} unseen fires {len(fs):4d}  dir z {dz(fs, k):+5.2f}   (train {dz([r for r in tr if k in r['parts']], k):+5.2f})")
    for nm, sub in (("UNSEEN (held + NOW)", te), ("held", [r for r in te if r["half"] == "held"]), ("NOW", [r for r in te if r["half"] == "now"])):
        bf, zf = slope(sub, lambda r: (score(r)[0] - r["dog_base"]) / 100)
        bt, zt = slope(sub, lambda r: (score(r, drop)[0] - r["dog_base"]) / 100)
        bo, zo = slope(sub, lambda r: (score(r, only=set(drop))[0] - r["dog_base"]) / 100)
        print(f"  {nm:20s} slope of the STUDY points: full {bf:+.2f} (z {zf:+.1f}) | trimmed {bt:+.2f} (z {zt:+.1f}) | the dropped parts alone {bo:+.2f} (z {zo:+.1f})")
    g = GATE[lg]
    base = [r for r in te if not r.get("trap") and not r.get("fighting") and r.get("dog_own_ok")]
    full = [r for r in base if score(r)[0] >= g]
    trim = [r for r in base if score(r, drop)[0] >= g]
    print(f"  -- over the gate ({g}) on the unseen seasons")
    A.line("the full score", full)
    A.line("the trimmed score", trim)
    A.line("  only the full score takes", [r for r in full if r not in trim])
    A.line("  only the trimmed score takes", [r for r in trim if r not in full])
