"""11/30 weekly review - every college hoops slot / gap pick on file with its dog read, the stamps that set its size and
the ⭐ (picks.json, read only). Usage: python results/studies/weekly_1130/peek_slot.py > results/studies/weekly_1130/peek_slot.out"""
import json
import os

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
for p in json.load(open(os.path.join(REPO, "data", "sports", "picks.json"))):
    if len(p.get("legs") or []) != 1 or not p.get("units"):
        continue
    l = p["legs"][0]
    if l.get("league") != "ncaab" or (l.get("market") or "ml") != "ml":
        continue
    np_ = p.get("ncaab_play") or {}
    print(f"{p['date']} {str(l.get('team'))[:16]:16s} {l.get('odds'):+5d} {p['units']:g}u {p.get('status'):5s} {'⭐' if p.get('best') else '  '} "
          f"best_2u={bool(p.get('best_2u'))} read={l.get('dog_read')} slot={np_ if isinstance(np_, dict) else np_} gap={p.get('gap')} "
          f"max={bool(p.get('ncaab_max'))} floor={bool(p.get('floor'))} home={l.get('home')} neutral={l.get('neutral')}")
