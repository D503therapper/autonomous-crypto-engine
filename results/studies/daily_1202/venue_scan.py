"""12/2 daily studies - the venue scan the morning's fix left open: every key in venues.json against its own state.
A city whose point sits farther from its state's middle than the state is wide is misplaced (the geocoder took another
town of the same name); a key whose 'state' is not a 2-letter code ("Rome|Italy|") is listed apart; a time zone that
does not match the state's is listed too.  python results/studies/daily_1202/venue_scan.py"""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_data as sd  # noqa: E402

# state: (lat, lon of the middle, the farthest a town can be from it in km - generous)
ST = {
    "AL": (32.8, -86.8, 330), "AK": (64.0, -152.0, 1800), "AZ": (34.2, -111.7, 420), "AR": (34.9, -92.4, 300),
    "CA": (37.2, -119.5, 750), "CO": (39.0, -105.5, 400), "CT": (41.6, -72.7, 110), "DE": (39.0, -75.5, 100),
    "DC": (38.9, -77.0, 30), "FL": (28.6, -82.4, 620), "GA": (32.7, -83.4, 330), "HI": (20.8, -157.0, 420),
    "ID": (44.4, -114.6, 520), "IL": (40.0, -89.2, 350), "IN": (39.9, -86.3, 270), "IA": (42.1, -93.5, 300),
    "KS": (38.5, -98.4, 380), "KY": (37.5, -85.3, 390), "LA": (31.1, -92.0, 330), "ME": (45.4, -69.2, 300),
    "MD": (39.0, -76.8, 250), "MA": (42.3, -71.8, 180), "MI": (44.3, -85.4, 480), "MN": (46.3, -94.3, 430),
    "MS": (32.7, -89.7, 310), "MO": (38.4, -92.5, 380), "MT": (47.0, -109.6, 520), "NE": (41.5, -99.8, 420),
    "NV": (39.3, -116.6, 480), "NH": (43.7, -71.6, 180), "NJ": (40.2, -74.7, 140), "NM": (34.4, -106.1, 380),
    "NY": (42.9, -75.5, 400), "NC": (35.6, -79.4, 430), "ND": (47.5, -100.5, 330), "OH": (40.3, -82.8, 260),
    "OK": (35.6, -97.5, 480), "OR": (44.0, -120.5, 400), "PA": (40.9, -77.8, 280), "RI": (41.7, -71.5, 60),
    "SC": (33.9, -80.9, 240), "SD": (44.4, -100.2, 370), "TN": (35.9, -86.4, 420), "TX": (31.5, -99.3, 800),
    "UT": (39.3, -111.7, 350), "VT": (44.0, -72.7, 160), "VA": (37.5, -78.9, 420), "WA": (47.4, -120.5, 350),
    "WV": (38.6, -80.6, 250), "WI": (44.6, -89.9, 330), "WY": (43.0, -107.5, 380), "PR": (18.2, -66.4, 120),
    "BC": (53.0, -124.0, 900), "AB": (54.0, -114.5, 700), "SK": (53.0, -106.0, 700), "MB": (53.0, -97.5, 700),
    "ON": (48.0, -83.0, 1100), "QC": (50.0, -72.0, 1100), "PQ": (50.0, -72.0, 1100), "NB": (46.5, -66.3, 220),
    "NS": (45.0, -63.0, 330), "PE": (46.3, -63.2, 120), "NL": (51.0, -58.0, 900),
}
TZ = {  # the zones a state can be in (the first word after America/ is enough for most)
    "Eastern": "CT DE DC FL GA IN KY ME MD MA MI NH NJ NY NC OH PA RI SC TN VT VA WV ON QC PQ",
    "Central": "AL AR FL IL IN IA KS KY LA MI MN MS MO NE ND OK SD TN TX WI MB SK ON",
    "Mountain": "AZ CO ID KS MT NE NM ND OR SD TX UT WY AB BC NV",
    "Pacific": "CA ID NV OR WA BC",
}


def km(a, b, c, d):
    p1, p2 = math.radians(a), math.radians(c)
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(d - b) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


def zone_of(tz, when="2026-01-15T18:00"):
    off = sd.fix_tzo((0, 0, 0, tz), when)
    return {-5.0: "Eastern", -6.0: "Central", -7.0: "Mountain", -8.0: "Pacific"}.get(off, str(off))


def main():
    v = json.load(open("data/sports/venues.json"))
    far, odd, zone, dupe = [], [], [], {}
    for k, row in sorted(v.items()):
        city, st, country = (k.split("|") + ["", ""])[:3]
        fx = sd.VENUE_FIX.get(k)
        if not (fx or row) or len(fx or row) < 4:
            continue
        lat, lon, elev, tz = (fx or row)[:4]
        dupe.setdefault((city, st), set()).add((round(lat, 1), round(lon, 1)))
        if st and st not in ST:
            odd.append((k, round(lat, 2), round(lon, 2), tz))
            continue
        if not st:
            continue
        a, b, r = ST[st]
        d = km(lat, lon, a, b)
        if d > r:
            far.append((k, round(lat, 2), round(lon, 2), round(d), tz, "FIXED" if fx else ""))
        z = zone_of(tz)
        if not any(st in TZ[n].split() for n in TZ if n == z):
            zone.append((k, tz, z, "FIXED" if fx else ""))
    print("== outside its own state (%d)" % len(far))
    for x in far:
        print("  ", x)
    print("== the clock is not one its state keeps (%d)" % len(zone))
    for x in zone:
        print("  ", x)
    print("== a 'state' that is not a 2-letter code (%d)" % len(odd))
    for x in odd:
        print("  ", x)
    print("== the same city and state at two different points")
    for k, s in sorted(dupe.items()):
        if len(s) > 1:
            print("  ", k, sorted(s))


if __name__ == "__main__":
    main()
