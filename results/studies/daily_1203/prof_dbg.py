"""12/3 daily studies - the board check: a college team's D1 box profile as the sell pool reads it (what it shoots,
what it allows, points for / against, the glass) and its defense / offense identity.
python results/studies/daily_1203/prof_dbg.py "UC Davis" "N Dakota St" [before]"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports_breakdown_v24 as bd  # noqa: E402
import sports_card_sell as cs  # noqa: E402


def main():
    before = sys.argv[3] if len(sys.argv) > 3 else "2026-12-04T01:00Z"
    games = sd.load_games("ncaab")
    ids = {}
    for g in games.values():
        if (g.get("start") or "") >= "2026-10-01":
            ids.setdefault(g["home_name"], g["home"])
            ids.setdefault(g["away_name"], g["away"])
    for nm in sys.argv[1:3]:
        tid = ids[nm]
        gs = sorted((g for g in games.values() if tid in (g["home"], g["away"]) and g.get("status") == "final"
                     and "2026-10-01" <= g["start"] < before), key=lambda g: g["start"])
        d1 = bd._real(gs, tid, "ncaab")
        p = cs.profile("ncaab", d1, tid)
        if not p:
            print(nm, "no profile")
            continue
        pct = lambda a, b: round(100.0 * p[a] / p[b], 1) if p.get(b) else None   # noqa: E731
        print(f"{nm}: {p['n']} D1 box games | shoot {pct('fgm', 'fga')}% | allow {pct('o_fgm', 'o_fga')}% | "
              f"points {p['pf'] / p['n']:.1f} for, {p['pa'] / p['n']:.1f} against | glass {(p['reb'] - p['o_reb']) / p['n']:+.1f} | "
              f"turnovers {p['to'] / p['n']:.1f}, forced {p['o_to'] / p['n']:.1f}")
        try:
            import sports_ncaab_box as nb
            print("   identity:", nb.identity(tid, before) if hasattr(nb, "identity") else "-")
        except Exception as e:  # noqa: BLE001
            print("   identity failed:", repr(e)[:120])


if __name__ == "__main__":
    main()
