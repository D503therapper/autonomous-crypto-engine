"""12/19 daily studies - S4: THE COLLEGE HOOPS DOG BY ITS OWN SPREAD SIDE'S STACK (today's two slot dogs both carry one:
Lindenwood +206 a stack of +0.04, Coastal +102 +0.05 - the ½u spread play's own bar - on their spread sides). The 11/11
read took the stack side's MONEYLINE as a favorite (+10.6%); the 11/16 max play was read by its spread side's stack
(31-10 against 11-7). Nobody had put the DOG's stack beside the dog read.
The rig: the 12/17 dog rows (dogs_1217/xlib.py - the board today's code builds, 2023-10 -> 12/16/2026, the close;
~/.cache/d503_dogs1117 + d503_dogs1217), every college hoops dog +100..+350 with a dog read and both teams 4+ games.
Cells fixed before the run: the stack +0.03+ / +0.05+ / at zero / -0.02 or worse, on every dog, on the dogs the read
likes (4+) and on the slot as live. A price-matched placebo against the pool named.
python results/studies/daily_1219/s4_slot_dog_by_stack.py > results/studies/daily_1219/s4_slot_dog_by_stack_out.txt"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "dogs_1217"))
import xlib as X  # noqa: E402

R = X.load()
cell = X.cell
CB = [r for r in R if 100 <= r["odds"] <= 350 and r["league"] == "ncaab" and r.get("dog_read") is not None
      and (r.get("read_parts") or {}).get("games_ok") and r.get("spread_stack") is not None]
SLOT = [r for r in X.slot(R) if r.get("spread_stack") is not None]


def pl(rs, pool, lo=False):
    v = X.placebo(rs, pool, lo=lo)
    return "pl -" if v is None else f"pl {v} of 2,000 {'as bad' if lo else 'as good'}"


def block(name, pool):
    print(f"\n== {name}: {len(pool)} dogs with a stack on the row")
    cell("every one", pool)
    hi3 = [r for r in pool if r["spread_stack"] >= 0.03]
    hi5 = [r for r in pool if r["spread_stack"] >= 0.05]
    lo2 = [r for r in pool if r["spread_stack"] <= -0.02]
    cell("the dog's own spread stack +0.03 or more", hi3)
    cell("   +0.05 or more (the spread play's bar)", hi5)
    cell("the stack at +0.01..+0.02", [r for r in pool if 0.01 <= r["spread_stack"] <= 0.02])
    cell("the stack at zero", [r for r in pool if abs(r["spread_stack"]) < 0.005])
    cell("the stack -0.02 or worse", lo2)
    if len(hi3) >= 20:
        print("    +0.03+ against the pool:", pl(hi3, pool))
    if len(lo2) >= 20:
        print("    -0.02 or worse against the pool:", pl(lo2, pool, lo=True))


block("EVERY COLLEGE HOOPS DOG +100..+350 (a dog read, both teams 4+ games)", CB)
block("THE DOGS THE READ LIKES (a dog read of 4+)", [r for r in CB if r["dog_read"] >= 4])
block("A DOG READ UNDER 4", [r for r in CB if r["dog_read"] < 4])
block("THE SLOT AS LIVE (the best two reads a night)", SLOT)
