"""12/4 daily studies - why a card came out without a line: rebuild one posted card off the files (no network, nothing
saved) and print what the sell pool made, what the profiles say, and the card.
python results/studies/daily_1206/card_dbg.py "Morehead St" [day]"""
import copy
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports_model as sm  # noqa: E402
import sports_breakdown_v24 as bd  # noqa: E402
import sports_card_sell as cs  # noqa: E402


def main():
    want = sys.argv[1]
    day = sys.argv[2] if len(sys.argv) > 2 else "2026-12-04"
    games = sd.load_games()
    model = json.load(open("data/sports/model.json"))
    elo = sm.ratings(games, model)
    real_sell, real_hoops, real_cmp, real_trim = cs.sell_facts, cs.hoops_lines, cs.fair_cmp, cs.fair_trim

    def hoops(lg, us, them, pu, pt, pt5, leg, d1="", cmp_ok=True, note=""):
        ru = (pu["reb"] - pu["o_reb"]) / pu["n"] if pu else None
        rt = (pt["reb"] - pt["o_reb"]) / pt["n"] if pt else None
        print("  DEF ours allow %s%%, the leg facts %s" % (pu and cs.pct(pu, "o_fgm", "o_fga"), (leg.get("dog_read_parts") or {}).get("facts")))
        print("  HOOPS cmp_ok=%s note=%r n=%s/%s glass ours %s theirs %s" % (
            cmp_ok, note, pu and pu["n"], pt and pt["n"], ru and round(ru, 1), rt and round(rt, 1)))
        try:
            out = real_hoops(lg, us, them, pu, pt, pt5, leg, d1, cmp_ok, note)
        except Exception:  # noqa: BLE001
            import traceback
            traceback.print_exc()
            raise
        for m in out:
            print("     made", m[0], m[2], round(m[3], 1), m[1][0][:110])
        return out

    def cmp_(gu, gt, tid, oid, e):
        r = real_cmp(gu, gt, tid, oid, e)
        print("  FAIR_CMP", r, "sched ours", cs.sched(gu, tid, e), "theirs", cs.sched(gt, oid, e), "games", len(gu), len(gt))
        return r

    def trim(lg, gu, gt, tid, oid, e):
        try:
            r = real_trim(lg, gu, gt, tid, oid, e)
        except Exception:  # noqa: BLE001
            import traceback
            traceback.print_exc()
            raise
        print("  FAIR_TRIM keep", r[0] and len(r[0]), "left", str(r[1])[:200])
        return r

    def sell(*a, **k):
        out = real_sell(*a, **k)
        for s in out:
            print("  SOLD", s[1], s[2], s[0][:150])
        return out
    cs.hoops_lines, cs.fair_cmp, cs.fair_trim, cs.sell_facts = hoops, cmp_, trim, sell
    for pk in json.load(open("data/sports/picks.json")):
        if pk.get("date") != day or want not in pk["legs"][0].get("team", ""):
            continue
        leg = copy.deepcopy(pk["legs"][0])
        print("###", leg["team"], "posted card:")
        for x in leg.get("breakdown") or []:
            print("   |", x)
        try:
            lines = bd.breakdown(leg, games, elo, {}, used=set())
        except Exception as e:  # noqa: BLE001
            import traceback
            traceback.print_exc()
            lines = None
        print("  REBUILT why:", leg.get("why_line"))
        for x in (lines if isinstance(lines, list) else leg.get("breakdown") or []):
            print("   >", x)
        print("  spare:", leg.get("spare"))
        import sports_card_check as cc
        n0 = len(cc.CAUGHT) if hasattr(cc, "CAUGHT") else 0
        page = cc.check(pk, leg, list(lines if isinstance(lines, list) else leg.get("breakdown") or []), games, leg.get("why_line") or "")
        print("  PAGE (after the card check):")
        for x in page:
            print("   =", x)
        for c in (list(cc.CAUGHT)[n0:] if hasattr(cc, "CAUGHT") else []):
            print("  CAUGHT", str(c)[:260])


if __name__ == "__main__":
    main()
