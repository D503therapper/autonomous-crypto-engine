"""12/22 daily studies - the board check: every college hoops spread side on today's slate with a stack of +0.05 or more
(the stack play's pool), each with the weights in its sum - the day's candidate rows built again offline (no network,
nothing saved) at the 8 AM board (16:00 UTC). Says which six the cap of 6 took, which one is 1u, and what each weight is.
python results/studies/daily_1222/stack_parts.py"""
import json
import sys
from datetime import datetime, timezone, date

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports  # noqa: E402


def parts(c):
    sp = dict(c, market="spread")
    a = sports._ncaab_across(sp)
    out = {"top scorer out": sports.ncaab_top_out_spread_w(sp), "across top out / tp": list(a),
           "lucky from three (us)": -sports.NCAAB_TP_NET_SPREAD_W if sports.ncaab_tp_lucky(sp) else 0.0,
           "ranked road": -sports.NCAAB_RANKED_ROAD_W if sp.get("ranked_road") else sports.NCAAB_RANKED_ROAD_W if sp.get("vs_ranked_road") else 0.0,
           "ats_gap": sp.get("ats_gap"), "reb_gap": sp.get("reb_gap"), "tune-up": sports.ncaab_tuneup_spread_w(sp),
           "deep second day": sports.ncaab_deep_spread_w(sp)}
    return out


def main():
    games = sd.load_games()
    model = json.load(open("data/sports/model.json"))
    now = datetime(2026, 12, 22, 16, 0, tzinfo=timezone.utc)
    sports.load_states(games)
    cands = sports.candidates(games, model, now, date(2026, 12, 22), None)
    pool = [c for c in cands if c.get("league") == "ncaab" and c.get("market") == "spread" and (c.get("spread_stack") or 0) >= 0.05]
    pool.sort(key=lambda c: (-(c.get("spread_stack") or 0), -(c.get("spread_stack_n") or 0), -sports.rank_p(c)))
    print("the pool (stack +0.05 or more, spread sides):", len(pool), "| the cap:", sports.ncaab_stack_play_cap("2026-12-22"))
    for c in pool:
        print(f"{c['team']:16s} {c.get('line'):+g} ({c['odds']}) stack {c.get('spread_stack'):+.2f} on {c.get('spread_stack_n')} | hurt {c.get('hurt')} waiting {c.get('waiting')} trap {c.get('trap')}")
        print("      ", json.dumps(parts(c), ensure_ascii=False, default=str))
        print("       reasons:", c.get("reasons"))


if __name__ == "__main__":
    main()
