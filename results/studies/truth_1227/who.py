"""12/27 - THE BREAKDOWN TRUTH SWEEP, part 1: who plays. Every posted card since 12/1 (picks.json) - each man a card
named out / questionable / active / playing / in net / under center, at the post and in every update line, against what
happened: the box score (who played, who started), the NFL game-day word the card itself kept (leg["gameday"]), the
snap counts. No request goes out; nothing is written.     python results/studies/truth_1227/who.py [--since 2026-12-01]"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_data as sd                  # noqa: E402
import sports_card_check as cc            # noqa: E402
import sports_absences as sa              # noqa: E402

SINCE = sys.argv[sys.argv.index("--since") + 1] if "--since" in sys.argv else "2026-12-01"
WHO = re.compile(r"🚑|🔄|⚠️|🌟|🥅|🎯|🗑️|💯|🪑|📉|❓|out\b|questionable|in net|starter|active|lineup", re.I)


def main():
    picks = json.load(open("data/sports/picks.json"))
    games = sd.load_games()
    for pk in picks:
        if (pk.get("date") or "") < SINCE:
            continue
        for leg in pk.get("legs") or []:
            g = games.get(leg.get("game_id")) or {}
            lg = leg.get("league")
            side = leg.get("side")
            if side not in ("home", "away") or not g:
                continue
            other = "away" if side == "home" else "home"
            box = {s: cc.box_played(lg, g.get("id"), g.get(s)) for s in (side, other)}
            st = cc.started(lg, g.get("id"))
            print(f"\n=== {pk['date']} {lg} {leg.get('team')} ({pk.get('kind')}) vs {leg.get('opp')} | {g.get('status')} | "
                  f"posted {pk.get('posted')} start {g.get('start')} | box us {len(box[side] or [])} them {len(box[other] or [])}")
            for lab, key, s in (("OUT us", "outs", side), ("ABSENT us", "absent", side), ("OUT them", "opp_outs", other),
                                ("Q us", "our_q", side), ("Q them", "opp_q", other), ("WAIT", "waiting", None)):
                v = leg.get(key)
                if not v:
                    continue
                items = v if isinstance(v, list) else [v]
                for nm in cc._card_names(items):
                    tr = "?"
                    pools = [box[s]] if s else [box[side], box[other]]
                    if any(p for p in pools):
                        tr = "PLAYED" if any(p and sa.match(nm, p) for p in pools) else "not in box"
                    gd = (leg.get("gameday") or {}).get(nm)
                    print(f"   {lab:9s} {nm:26s} box: {tr:10s} gameday: {gd} src: {(leg.get('inj_src') or {}).get(nm)}")
            if st:
                print("   STARTED:", {("us" if str(k) == str(g.get(side)) else "them"): v for k, v in st.items()})
            for k in ("fresh", "injury_alerts", "stale", "rep_status", "gameday", "inj_now", "star_back_who"):
                if leg.get(k):
                    print(f"   {k}: {json.dumps(leg[k], ensure_ascii=False)}")
            for x in [leg.get("why_line") or ""] + [x for x in leg.get("breakdown") or [] if isinstance(x, str)]:
                if WHO.search(x):
                    print("   LINE:", x)


if __name__ == "__main__":
    main()
