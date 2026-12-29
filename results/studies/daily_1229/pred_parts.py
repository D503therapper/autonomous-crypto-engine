"""12/29 board check - the Predators +120 Dog: which parts of its stored leg carry the dog score of 6.01 (the 5:38 AM
preview had 4.0). Each field is taken off a copy and the score re-asked.
python results/studies/daily_1229/pred_parts.py"""
import copy, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT); os.chdir(ROOT)
import sports  # noqa

leg = [r for r in json.load(open("data/sports/picks.json")) if r.get("date") == "2026-12-29" and r["legs"][0]["team"] == "Predators"][0]["legs"][0]
base = sports.dog_score(leg)
print("stored dog_score", leg.get("dog_score"), "re-asked", base)
for k in sorted(leg):
    if k in ("breakdown", "spare", "facts", "reasons", "team", "opp", "odds", "dec", "league", "market"):
        continue
    c = copy.deepcopy(leg)
    v = c.pop(k)
    try:
        s = sports.dog_score(c)
    except Exception as e:
        s = "err " + str(e)[:40]
    if s != base:
        print(f"  without {k} = {json.dumps(v)[:80]}: {s}")
print("inside dog_ctx:")
for k, alt in (("hits_top", False), ("ss_gap", 0.0), ("won", True), ("opp_won", True), ("cw5", 3)):
    c = copy.deepcopy(leg)
    c["dog_ctx"][k] = alt
    print(f"  {k} -> {alt}: {sports.dog_score(c):.2f}")
for k, alt in (("b2b_me", False), ("special_top", False), ("shelled", False), ("public", None), ("n1_sat", 0), ("won_last_meeting", False)):
    c = copy.deepcopy(leg)
    c[k] = alt
    print(f"  {k} -> {alt}: {sports.dog_score(c):.2f}")
