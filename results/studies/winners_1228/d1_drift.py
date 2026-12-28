"""12/28 PICK WINNERS - WHY LIVE FOOTBALL / NBA DOGS LOST WHERE THE REPLAY WINS: every graded live moneyline unit pick
in the NFL / college football / on an NBA dog (picks.json, 10/1 on) set beside the replay's row for the same
side (today's code, the close, NO injury report): did the replay board make that play, what did the live read carry
that the replay's doesn't (the named reasons, the dog score, the own read), and how did each group do."""
import json, os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wlib import *  # noqa
from collections import defaultdict, Counter
say = tee(__file__.replace(".py", ".out"))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
rig = {}
for pre, wh in (("nfl", W), ("cfb", W), ("nba", hlib.ROWS)):
    for r in load(pre, wh):
        rig[(r["gid"], r["side"])] = r
picks = json.load(open(os.path.join(REPO, "data/sports/picks.json")))
picks = picks if isinstance(picks, list) else picks.get("picks", [])
L = []
for pk in picks:
    if pk.get("status") not in ("won", "lost") or not pk.get("units") or (pk.get("date") or "") < "2026-10-01":
        continue
    for leg in pk.get("legs") or []:
        if leg.get("market") != "ml":
            continue
        lg = leg.get("league")
        if lg in ("nfl", "ncaaf") or (lg == "nba" and (leg.get("odds") or 0) >= 100):
            L.append((pk, leg))
say(f"{len(L)} graded live football moneyline / NBA dog unit picks since 10/1; with a replay row: {sum(1 for pk, l in L if (l['game_id'], l['side']) in rig)}")


def rec(xs):
    w = sum(1 for pk, l in xs if pk["status"] == "won")
    u = sum(pk["units"] * ((l["dec"] - 1) if pk["status"] == "won" else -1) for pk, l in xs)
    st_ = sum(pk["units"] for pk, l in xs)
    e = sum(l.get("p_market") or 1 / l["dec"] for pk, l in xs)
    return f"{w}-{len(xs) - w}, {u:+.1f}u on {st_:.1f}u, the prices expected {e:.1f}"


INJ = re.compile(r"opponent (missing|the more banged)|offensive line is short|banged-up|missing key", re.I)
for lg in ("nfl", "ncaaf", "nba"):
    X = [(pk, l) for pk, l in L if l["league"] == lg]
    say(f"\n######## {lg}: live {rec(X)}")
    by = defaultdict(list)
    for pk, l in X:
        by[pk.get("kind") + ("/floor" if pk.get("floor") else "") + ("/" + ",".join(k for k in ("nba_floor", "nba_fav", "dog_play", "gap", "best") if pk.get(k)) if any(pk.get(k) for k in ("nba_floor", "nba_fav", "dog_play", "gap", "best")) else "")].append((pk, l))
    for k, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
        say(f"  live kind {k:34s} {rec(v)}")
    say("  -- beside the replay")
    made = [(pk, l) for pk, l in X if rig.get((l["game_id"], l["side"]), {}).get("kind")]
    notm = [(pk, l) for pk, l in X if (l["game_id"], l["side"]) in rig and not rig[(l["game_id"], l["side"])].get("kind")]
    say(f"  the replay board ALSO made the play:      {rec(made)}")
    say(f"  the replay board did NOT make the play:   {rec(notm)}")
    inj = [(pk, l) for pk, l in X if any(INJ.search(x) for x in l.get("reasons") or [])]
    say(f"  a named reason was the other side's injuries: {rec(inj)}")
    say(f"  no injury reason:                             {rec([x for x in X if x not in inj])}")
    qb = [(pk, l) for pk, l in X if any("QB" in x for x in l.get("reasons") or [])]
    say(f"  a named reason was the QB:                    {rec(qb)}")
    rest = [(pk, l) for pk, l in X if any("rested" in x for x in l.get("reasons") or [])]
    say(f"  a named reason was rest:                      {rec(rest)}")
    cnt = Counter(); won = Counter()
    for pk, l in X:
        for x in l.get("reasons") or []:
            x = re.sub(r":.*", "", x); x = re.sub(r"\d+(\.\d+)?", "N", x)[:60]
            cnt[x] += 1; won[x] += pk["status"] == "won"
    for x, n in cnt.most_common(14):
        say(f"     reason {x:62s} {won[x]}-{n - won[x]}")
    say("  -- the live read against the replay's read of the same side (the replay has no injury report and sees the close)")
    for pk, l in X:
        r = rig.get((l["game_id"], l["side"]))
        if not r:
            continue
        ds_l, ds_r = l.get("dog_score"), r.get("dog_score")
        say(f"   {pk['date']} {l['team'][:16]:16s} {l['odds']:+5.0f} (close {r['odds']:+5.0f}) {pk['units']}u {pk['status']:4s} {pk.get('kind'):5s}| replay kind {str(r.get('kind')):8s}"
            f"| dog score live {ds_l if ds_l is not None else '-'} / replay {ds_r if ds_r is not None else '-'}"
            f"| own read live {l.get('raw_own')} / replay {r.get('raw_own')} | close no-vig {r.get('p_market')} | wdb {r.get('wdb')} | {'; '.join((l.get('reasons') or [])[:3])[:110]}")
    say("  -- live by what the REPLAY says of the side")
    for nm, f_ in (("replay wdb true (studies over the real price)", lambda r: r.get("wdb")), ("replay wdb false", lambda r: r.get("wdb") is False),
                   ("replay dog score 3+", lambda r: (r.get("dog_score") or -99) >= 3), ("replay dog score under 3", lambda r: r.get("dog_score") is not None and r["dog_score"] < 3),
                   ("closed SHORTER than we paid (the market came to us)", None), ("closed LONGER than we paid", None)):
        if f_:
            xs = [(pk, l) for pk, l in X if (l["game_id"], l["side"]) in rig and f_(rig[(l["game_id"], l["side"])])]
        else:
            sh = "SHORTER" in nm
            xs = [(pk, l) for pk, l in X if (l["game_id"], l["side"]) in rig and ((rig[(l["game_id"], l["side"])]["dec"] < l["dec"]) == sh) and rig[(l["game_id"], l["side"])]["dec"] != l["dec"]]
        say(f"   {nm:52s} {rec(xs)}")
