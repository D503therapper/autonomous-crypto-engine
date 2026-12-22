"""S6 - STUDY_CAP IN HOCKEY: the cap (±6) binds UP on 8% of hockey dogs and the dose keeps going past it.
What the stack is worth past the cap, inside the dogs the gate already takes (score 6+, the own-read rule, no trap,
not fighting), by season, against a placebo drawn from the gated dogs; and what the board did with them.
Also the NBA / football / hoops caps for scale. (The weights were fit with train + held seen; NOW is clean.)"""
import alib as A

R = [r for r in A.load() if r.get("parts") and r.get("dog_score") is not None and 100 <= r["odds"] <= 350]
for r in R:
    r["un"] = r["parts"]["_uncapped"] - r["dog_base"]
H = [r for r in R if r["league"] == "nhl"]
G = [r for r in H if r["dog_score"] >= 6 and not r.get("trap") and not r.get("fighting") and r.get("dog_own_ok")]
print(f"hockey dogs +100..+350: {len(H)}; the gate takes {len(G)}")
A.line("every gated hockey dog (score 6+)", G)
print("\n-- the gated dogs by the UNCAPPED study points (the capped score calls every one past +6 the same)")
for lo, hi in ((-99, 4), (4, 6), (6, 7.5), (7.5, 9), (9, 11), (11, 99)):
    A.line(f"uncapped {lo}..{hi}", [r for r in G if lo <= r["un"] < hi])
A.line("uncapped under 9 (all)", [r for r in G if r["un"] < 9])
top = [r for r in G if r["un"] >= 9]
A.line("uncapped 9+ (all)", top)
print(f"   placebo: a random {len(top)} of the gated dogs as good {A.placebo(top, G)} of 2,000")
for s in sorted({r['sea'] for r in G}):
    a, b = A.st([r for r in top if r["sea"] == s]), A.st([r for r in G if r["sea"] == s and r["un"] < 9])
    print(f"   season {s}: 9+ {A.s(a, 1)} | under 9 {A.s(b, 1)}")
print("\n-- every hockey dog (gate or not) by the uncapped points")
for lo, hi in ((6, 7.5), (7.5, 9), (9, 11), (11, 99)):
    A.line(f"uncapped {lo}..{hi}, any dog", [r for r in H if lo <= r["un"] < hi])
    A.line(f"   ...that the gate did NOT take", [r for r in H if lo <= r["un"] < hi and r not in G])
print("\n-- what the board did with the gated 9+ dogs")
for k in ("dog", "dogplay", "floor", None):
    A.line(f"kind {k}", [r for r in top if r.get("kind") == k])
A.line("the back-to-back spot on it (rested_vs_b2b)", [r for r in top if "rested_vs_b2b" in r["parts"]])
A.line("no back-to-back spot", [r for r in top if "rested_vs_b2b" not in r["parts"]])
print("\n-- the board's hockey Dog of the Day and runner-up, split at uncapped 9")
for k in ("dog", "dogplay"):
    ks = [r for r in H if r.get("kind") == k]
    A.line(f"{k}: uncapped 9+", [r for r in ks if r["un"] >= 9])
    A.line(f"{k}: uncapped under 9", [r for r in ks if r["un"] < 9])
print("\n-- price: the 9+ dogs by band")
for b in ("+100..150", "+151..199", "+200..350"):
    A.line(f"gated 9+ at {b}", [r for r in top if A.band(r["odds"]) == b])
print("\n-- the days with 2+ gated hockey dogs: did the board's Dog (the capped score's pick) beat the most-stacked one?")
from collections import defaultdict
days = defaultdict(list)
for r in G:
    days[r["date"]].append(r)
multi = {d: v for d, v in days.items() if len(v) >= 2}
bycap = [max(v, key=lambda r: (r["dog_score"], r["un"])) for v in multi.values()]
byun = [max(v, key=lambda r: (r["un"], r["dog_score"])) for v in multi.values()]
A.line(f"{len(multi)} days: the top capped score", bycap)
A.line("              the top uncapped stack", byun)
diff = [(a, b) for a, b in zip(bycap, byun) if a is not b]
A.line(f"  the {len(diff)} days they differ: capped pick", [a for a, b in diff])
A.line("                              uncapped pick", [b for a, b in diff])
print("\n-- the other leagues: capped UP dogs past the cap (few)")
for lg in ("nba", "nfl", "ncaaf"):
    L = [r for r in R if r["league"] == lg]
    A.line(f"{lg} uncapped 6..9", [r for r in L if 6 <= r["un"] < 9])
    A.line(f"{lg} uncapped 9+", [r for r in L if r["un"] >= 9])
    A.line(f"{lg} uncapped -9 or less", [r for r in L if r["un"] <= -9])
    A.line(f"{lg} uncapped -9..-6", [r for r in L if -9 < r["un"] <= -6])
