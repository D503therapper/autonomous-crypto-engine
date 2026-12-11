"""12/11 fights study - shared helpers. Reads the public UFC files (build_ufc.py clones them at pinned commits),
builds walk-forward fighter features (nothing from the fight itself or after it), and the stat helpers every cell uses."""
import csv, math, os, random, re, sys, collections
from datetime import date

CACHE = os.environ.get("FIGHTS_CACHE", "/tmp/fights_cache")
NL = os.path.join(CACHE, "ufc-data/data/ufc_all_fights_wide.csv")          # nlbair/ufc-data (CC BY 4.0)
UM = os.path.join(CACHE, "ultimate_ufc_dataset/ufc-master.csv")            # shortlikeafox/ultimate_ufc_dataset
SPLIT = "2020-01-01"                                                       # first half 2013-19 / second half 2020-26
LBS = {"flyweight": 125, "bantamweight": 135, "featherweight": 145, "lightweight": 155, "welterweight": 170,
       "middleweight": 185, "lightheavyweight": 205, "heavyweight": 265, "womensstrawweight": 115,
       "womensflyweight": 125, "womensbantamweight": 135, "womensfeatherweight": 145}


def dec(am):
    am = float(am)
    return 1 + (am / 100 if am > 0 else 100 / -am)


def nm(s):
    return re.sub(r"[^a-z]", "", s.lower())


def d(s):
    y, m, dd = s.split("-")
    return date(int(y), int(m), int(dd))


def fl(x):
    try:
        return float(x)
    except Exception:
        return None


def load(K=32.0, HOME=0.0):
    """-> list of fights (dict), each with sides [a, b]; a side = dict of pre-fight facts + prices + won."""
    raw = sorted(csv.DictReader(open(NL, encoding="utf-8")), key=lambda r: (r["event_date"], -int(r["card_position"] or 0)))
    st = collections.defaultdict(lambda: dict(n=0, last=None, res=None, lossko=False, streak=0, w=0, fin=0, kol=0, div=None,
                                              elo=1500.0, dec_w=0, sigl=0, siga=0, tdl=0, secs=0, kd=0, absorbed=0))
    byname = {}
    # pre-2013 warm-up from the other file (names only): Elo, fight count, last date
    pre = [r for r in csv.DictReader(open(UM, encoding="utf-8")) if r["date"] < raw[0]["event_date"] and r["Winner"] in ("Red", "Blue")]
    pre.sort(key=lambda r: r["date"])
    pst = collections.defaultdict(lambda: dict(n=0, last=None, res=None, streak=0, w=0, elo=1500.0))
    for r in pre:
        a, b = pst[nm(r["R_fighter"])], pst[nm(r["B_fighter"])]
        ea = 1 / (1 + 10 ** ((b["elo"] - a["elo"]) / 400)); sa = 1.0 if r["Winner"] == "Red" else 0.0
        a["elo"] += K * (sa - ea); b["elo"] -= K * (sa - ea)
        for s, won in ((a, sa), (b, 1 - sa)):
            s["n"] += 1; s["last"] = r["date"]; s["res"] = "W" if won else "L"; s["w"] += int(won)
            s["streak"] = (max(s["streak"], 0) + 1) if won else (min(s["streak"], 0) - 1)
    out = []
    day = []                                           # same-day fights are updated together
    def flush():
        for (ids, upd) in day:
            for i, u in zip(ids, upd):
                st[i].update(u)
        day.clear()
    cur = None
    for r in raw:
        if r["event_date"] != cur:
            flush(); cur = r["event_date"]
        sides = []
        for k in ("f1", "f2"):
            i = r[k + "_id"]
            if i not in byname:
                byname[i] = 1
                p = pst.get(nm(r[k + "_name"]))
                if p:
                    st[i].update(n=p["n"], last=p["last"], res=p["res"], streak=p["streak"], w=p["w"], elo=p["elo"])
            s = st[i]
            sides.append(dict(id=i, name=r[k + "_name"], age=fl(r[k + "_age"]), reach=fl(r[k + "_reach_cm"]), height=fl(r[k + "_height_cm"]),
                              stance=r[k + "_stance"], rank=fl(r[k + "_rank"]), champ=r[k + "_is_champion"] == "True",
                              n=s["n"], lay=(d(r["event_date"]) - d(s["last"])).days if s["last"] else None, res=s["res"], lossko=s["lossko"],
                              streak=s["streak"], w=s["w"], fin=s["fin"], kol=s["kol"], pdiv=s["div"], elo=s["elo"], dec_w=s["dec_w"],
                              sigl=s["sigl"], siga=s["siga"], tdl=s["tdl"], secs=s["secs"], kd=s["kd"], absorbed=s["absorbed"]))
        a, b = sides
        w = r["winner"]
        won = {"1.0": (1, 0), "2.0": (0, 1)}.get(w)
        f = dict(date=r["event_date"], year=int(r["event_year"]), div=r["bout_division"], title=r["is_title_bout"] == "True",
                 rounds=int(r["scheduled_rounds"]), pos=int(r["card_position"] or 0), country=r["event_country"], state=r["event_state"],
                 city=r["event_city"], fin=r["finish_type"], end_round=r["end_round"], women=r["bout_division"].startswith("womens"),
                 won=won, sides=sides, split=r["is_split"] == "True", dur=fl(r["fight_duration_sec"]), event=r["event_name"])
        ok = r["has_odds"] == "True" and all(r[k] not in ("", None) for k in ("f1_open", "f2_open", "f1_close_low", "f1_close_high", "f2_close_low", "f2_close_high"))
        f["odds"] = ok
        if ok:
            for k, s in (("f1", a), ("f2", b)):
                s["o"] = dec(r[k + "_open"]); s["lo"] = dec(r[k + "_close_low"]); s["hi"] = dec(r[k + "_close_high"])
                if s["lo"] > s["hi"]:
                    s["lo"], s["hi"] = s["hi"], s["lo"]
                s["mid"] = 1 / ((1 / s["lo"] + 1 / s["hi"]) / 2)
            for s, t in ((a, b), (b, a)):
                s["pc"] = (1 / s["mid"]) / (1 / s["mid"] + 1 / t["mid"])       # no-vig close
                s["po"] = (1 / s["o"]) / (1 / s["o"] + 1 / t["o"])             # no-vig open
            f["vig_o"] = 1 / a["o"] + 1 / b["o"] - 1; f["vig_c"] = 1 / a["mid"] + 1 / b["mid"] - 1
            f["vig_best"] = 1 / a["hi"] + 1 / b["hi"] - 1; f["vig_worst"] = 1 / a["lo"] + 1 / b["lo"] - 1
        for s, t in ((a, b), (b, a)):
            s["pe"] = 1 / (1 + 10 ** ((t["elo"] - s["elo"]) / 400))
        if won:
            a["won"], b["won"] = won
        out.append(f)
        # ---- updates (applied after the day)
        upd = []
        for k, s, t, idx in (("f1", a, b, 0), ("f2", b, a, 1)):
            u = dict(n=s["n"] + 1, last=r["event_date"], div=r["bout_division"] or s["pdiv"],
                     sigl=s["sigl"] + (fl(r[k + "_tot_sig_str_landed"]) or 0), siga=s["siga"] + (fl(r[k + "_tot_sig_str_att"]) or 0),
                     tdl=s["tdl"] + (fl(r[k + "_tot_td_landed"]) or 0), secs=s["secs"] + (fl(r["fight_duration_sec"]) or 0),
                     kd=s["kd"] + (fl(r[k + "_tot_kd"]) or 0),
                     absorbed=s["absorbed"] + (fl(r[("f2" if k == "f1" else "f1") + "_tot_sig_str_landed"]) or 0))
            if won:
                me = won[idx]
                u.update(res="W" if me else "L", w=s["w"] + me, streak=(max(s["streak"], 0) + 1) if me else (min(s["streak"], 0) - 1),
                         fin=s["fin"] + (1 if me and r["finish_type"] in ("ko_tko", "submission") else 0),
                         dec_w=s["dec_w"] + (1 if me and r["finish_type"] == "decision" else 0),
                         lossko=(not me) and r["finish_type"] == "ko_tko", kol=s["kol"] + (1 if (not me) and r["finish_type"] == "ko_tko" else 0),
                         elo=s["elo"] + K * (me - s["pe"]))
            else:
                u.update(res="D", lossko=False)
            upd.append(u)
        day.append(((a["id"], b["id"]), upd))
    flush()
    return out


def sides(fights):
    """every priced, decided fighter-side as (fight, me, opp)."""
    for f in fights:
        if f["odds"] and f["won"]:
            a, b = f["sides"]
            yield f, a, b
            yield f, b, a


def cell(rows, price="mid", worse=0.0):
    """rows = [(f, me, opp)] -> n, wins, expected wins at the no-vig close, z, ROI at the price (decimal `price` key),
    `worse` = cents of implied probability taken off the price (0.01 = a point worse)."""
    n = len(rows)
    if not n:
        return None
    w = sum(s["won"] for _, s, _ in rows); e = sum(s["pc"] for _, s, _ in rows); v = sum(s["pc"] * (1 - s["pc"]) for _, s, _ in rows)
    def pay(s):
        dd = s[price]
        if worse:
            dd = 1 / (1 / dd + worse)
        return dd
    roi = sum((pay(s) - 1) if s["won"] else -1 for _, s, _ in rows) / n
    return dict(n=n, w=w, e=e, z=(w - e) / math.sqrt(v) if v else 0, roi=roi)


def line(tag, rows, all_rows=None, placebo=0, rng=None):
    c = cell(rows)
    if not c or c["n"] < 1:
        return "%-58s  n=0" % tag
    h1 = cell([x for x in rows if x[0]["date"] < SPLIT]); h2 = cell([x for x in rows if x[0]["date"] >= SPLIT])
    yrs = collections.defaultdict(list)
    for x in rows:
        yrs[x[0]["year"]].append(x)
    up = sum(1 for y in yrs.values() if cell(y)["roi"] > 0)
    s = "%-74s n=%5d  won %4d vs %6.1f exp (z %+4.1f)  ROI mid %+6.1f%%  worst book %+6.1f%%  best %+6.1f%%  open %+6.1f%%  | 13-19 %s  20-26 %s  yrs up %d/%d" % (
        tag[:74], c["n"], c["w"], c["e"], c["z"], 100 * c["roi"], 100 * cell(rows, "lo")["roi"], 100 * cell(rows, "hi")["roi"], 100 * cell(rows, "o")["roi"],
        ("%+6.1f%% (%d)" % (100 * h1["roi"], h1["n"])) if h1 else "   -   ", ("%+6.1f%% (%d)" % (100 * h2["roi"], h2["n"])) if h2 else "   -   ", up, len(yrs))
    if placebo and all_rows:
        s += "  placebo %d/%d" % (placebo_count(rows, all_rows, placebo, rng or random.Random(7)), placebo)
    return s


def placebo_count(rows, pool, N=2000, rng=None):
    """how many of N random price-matched sets (same count in each 5-point no-vig band) do as well (if ROI>0) or as
    badly (if ROI<0) as `rows` at the mid close."""
    rng = rng or random.Random(7)
    bins = collections.defaultdict(list)
    for x in pool:
        bins[int(x[1]["pc"] * 20)].append((x[1]["mid"] - 1) if x[1]["won"] else -1.0)
    need = collections.Counter(int(x[1]["pc"] * 20) for x in rows)
    mine = cell(rows)["roi"]; n = len(rows); hit = 0
    for _ in range(N):
        tot = 0.0
        for b, k in need.items():
            tot += sum(rng.choices(bins[b], k=k))
        r = tot / n
        if (mine >= 0 and r >= mine) or (mine < 0 and r <= mine):
            hit += 1
    return hit
