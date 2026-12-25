"""12/25 daily studies - the lean sweep: every posted straight pick from 11/17 on (the day after leans went out of
existence) that carries a lean flag, a lean-tier leg or the word "lean" on its card - with its units.
python results/studies/daily_1225/lean_scan.py"""
import json
import re
import sys

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports  # noqa: E402


def main():
    rows = json.load(open("data/sports/picks.json"))
    n = seen = 0
    for r in rows:
        if r.get("date", "") < "2026-11-17" or r.get("kind") in sports.PARLAY_KINDS or not r.get("legs"):
            continue
        seen += 1
        legs = r["legs"]
        card = " ".join(" ".join(x.get("breakdown") or []) + " " + str(x.get("why_line") or "") for x in legs)
        flags = [w for w, on in (("flagged a lean", r.get("lean")), ("pick tier lean", r.get("tier") == "lean"),
                                 ("leg tier lean", any(x.get("tier") == "lean" for x in legs)),
                                 ("the word on the card", re.search(r"\blean\b", card, re.I))) if on]
        if flags:
            n += 1
            x = legs[0]
            print(r["date"], r["kind"], x.get("team"), x.get("market"), x.get("line"), x.get("odds"),
                  f"{sports.units_for(r):g}u", r.get("status"), "| read", round(x.get("p") or 0, 3), "needs",
                  round(1 / x["dec"], 3), "|", ", ".join(flags), "| midday" if r.get("midday") else "")
    print(f"{n} of {seen} straight picks posted from 11/17 on")


if __name__ == "__main__":
    main()
