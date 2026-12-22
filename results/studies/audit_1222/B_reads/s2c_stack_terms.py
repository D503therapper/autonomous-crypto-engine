"""the stack's terms re-derived from a row's flags (shared by s2c_stack.py / s8_checks.py - the same function)"""


def terms(r):
    x = r.get("x") or {}
    t = {}
    if x.get("top_out"):
        t["top scorer sat (own, -0.03)"] = -0.03
    if x.get("opp_top_out") and not x.get("top_out"):
        t["across a top scorer who sat (+0.03)"] = 0.03
    lucky = x.get("tp_net") is not None and x["tp_net"] >= 0.05 - 1e-9
    if lucky:
        t["lucky from three (own, -0.02)"] = -0.02
    if x.get("opp_tp_net") is not None and x["opp_tp_net"] >= 0.05 - 1e-9 and not lucky:
        t["across a lucky-three team (+0.02)"] = 0.02
    if x.get("ranked_road"):
        t["top-25 road team Nov-Dec (-0.03)"] = -0.03
    elif x.get("vs_ranked_road"):
        t["across a top-25 road team (+0.03)"] = 0.03
    g = x.get("ats_gap")
    if g is not None and g >= 3:
        t["hot-ATS side (own, -0.03)"] = -0.03
    elif g is not None and g <= -3:
        t["across the hot-ATS side (+0.03)"] = 0.03
    rg = x.get("reb_gap")
    if rg is not None and rg >= 6:
        t["the glass (+0.02)"] = 0.02
    elif rg is not None and rg <= -6:
        t["out-rebounded (-0.02)"] = -0.02
    for nm, lab in (("tuneup", "tune-up"), ("deep", "deep 2nd day")):
        v = (r.get("rank_w") or {}).get(nm)
        if v:
            t[f"{lab} ({v:+.2f})"] = v
    return t
