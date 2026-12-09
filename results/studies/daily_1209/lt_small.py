"""The tracker tags under 30 graded that carry a judge (paint, puck, deep, day game, road dog read 3 ...): one line each."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:1]
src = open(os.path.join(HERE, "lead_tracker.py")).read()
src = src.replace("if len(rs) >= 30:", "if 8 <= len(rs) < 30 and re.search(sys.modules['__main__'].PAT, t, re.I):").replace('"lead_tracker_out.txt"', '"lt_small_out.txt"').replace("if len(rs) < 75:", "if True:")
PAT = r"paint|puck|deep|day game|read of 3|road dog|max play|special|glass|second-half|shelled|40\+ shots|home margin|home-heavy|backup|#1|tune-up|stack|linemen|bye|regulars|second night|altitude|days off|season-low|season-high|mountain|East|top-3|sat its last|resume|lost its last 3|flip|longest price|favorite the last time"
exec(compile(src, "lt", "exec"))
