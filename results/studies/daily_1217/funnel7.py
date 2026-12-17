"""12/17 daily studies - THE COLLEGE HOOPS SPREAD ROWS ON TODAY'S CODE (the stack play's own replay).
The 11/16 replay rows the ½u spread stack play was measured on (~/.cache/d503_maxcol1116/cbb_rows.pkl) are not on this
machine - the 12/5 building weight has been waiting on "the stack play's own replay" since. This is the 11/17 dog
funnel (results/studies/dogs_1117/funnel6.py - tools/value_play_replay.Replay: every board day re-built at the CLOSING
prices, nothing after the day known, the model re-tuned each July 1, no injury reports, every 2026 *_FROM gate open)
with two changes: only college hoops games make candidates, and the rows kept are the college hoops SPREAD sides - the
line, the juice, the study stack and how many weights fired, every plain flag on the candidate ("x"), the built rank
weights that are NOT in the stack (the weak building, the rust visitor ...) and whether the board made a stack play of
it. Rows -> ~/.cache/d503_daily1217/rows (never the repo).
Usage: python results/studies/daily_1217/funnel7.py 2023-11-01 2024-04-10 /path/out.jsonl"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
F6 = os.path.join(os.path.dirname(HERE), "dogs_1117", "funnel6.py")
src = open(F6).read()
A = 'real = {g["id"]: g for g in self.by_day.get(day, [])}'
B = 'if c.get("league") == "mlb" or c.get("market") != "ml":'
C = '''            if c["market"] == "spread":
                r["sw"] = safe(lambda: sports.spread_weights(d))'''
assert src.count(A) == 1 and src.count(B) == 1 and src.count(C) == 1
src = src.replace(A, 'real = {g["id"]: g for g in self.by_day.get(day, []) if str(g["id"]).startswith("ncaab:")}')
src = src.replace(B, 'if c.get("league") != "ncaab" or c.get("market") != "spread":')
src = src.replace(C, '''            if c["market"] == "spread":
                r["sw"] = safe(lambda: sports.spread_weights(d))
                r["stack_n"] = c.get("spread_stack_n")
                r["rank_w"] = {}
                for nm in dir(sports):
                    if nm.startswith("ncaab_") and nm.endswith("_spread_w"):
                        v = safe(lambda: getattr(sports, nm)(cp(c)))
                        if v:
                            r["rank_w"][nm[6:-9]] = round(v, 4)
                x = {}
                for kk, v in c.items():
                    if kk in r or kk in ("start", "team", "opp", "game_id", "league", "side", "market", "pick", "odds", "dec"):
                        continue
                    if isinstance(v, bool):
                        x[kk] = v
                    elif isinstance(v, (int, float)):
                        x[kk] = round(v, 4)
                    elif isinstance(v, str) and len(v) <= 24:
                        x[kk] = v
                r["x"] = x''')
src = src.replace('HERE = os.path.dirname(os.path.abspath(__file__))', f'HERE = {os.path.dirname(F6)!r}')
exec(compile(src, F6, "exec"))
