"""H6 - HOCKEY: the cells the standing rules sit on, nine seasons at the close (the gated Dog home / road and by price,
the max play's spot, the fallback Dog, the runner-up, the hot dog, the months) - the record, no rule."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hlib import *

R = load("nhl")
D = [r for r in R if r.get("kind") == "dog" and r.get("dog_gate")]
b2b = lambda r: (r.get("x") or {}).get("rested_vs_b2b")      # noqa: E731
line("the gated Dog of the Day", D)
line("  home", [r for r in D if r["home"]])
line("  road", [r for r in D if not r["home"]])
line("the max play's spot (rested vs b2b, score 8+)", [r for r in D if b2b(r) and r["dog_score"] >= 8])
line("  gated Dog on the b2b spot, any score", [r for r in D if b2b(r)])
line("  gated Dog NOT on the b2b spot", [r for r in D if not b2b(r)])
line("the fallback Dog (under the gate)", [r for r in R if r.get("kind") == "dog" and not r.get("dog_gate")])
line("the runner-up +100..+150", [r for r in R if r.get("kind") == "dogplay" and r["odds"] <= 150])
line("the runner-up +151..+350", [r for r in R if r.get("kind") == "dogplay" and r["odds"] > 150])
line("gated Dog +100..+150", [r for r in D if r["odds"] <= 150])
line("gated Dog +151..+199", [r for r in D if 150 < r["odds"] < 200])
line("gated Dog +200..+350", [r for r in D if r["odds"] >= 200])
dogs = [r for r in R if 100 <= r["odds"] <= 350 and r.get("dog_score") is not None]
line("every dog, hot (3+ wins) flag", [r for r in dogs if r.get("hot_dog")])
line("every dog +100..+350", dogs)
line("every favorite -150..-101", [r for r in R if -150 <= r["odds"] <= -101])
print("\nmonths (every dog at a score of 6+):")
G = [r for r in dogs if r["dog_score"] >= 6]
for m in ("10", "11", "12", "01", "02", "03", "04", "05", "06"):
    line(f"  month {m}", [r for r in G if r["date"][5:7] == m])
