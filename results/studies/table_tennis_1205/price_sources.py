"""FEASIBILITY - what the free price sources showed on 12/5/2026 ~09:01 UTC (one plain request each through the repo's
fetch_pages workflow; the saved text is cut at 30,000 characters, so this is the first handful of matches of each
feed, not the whole board).

    python3 price_sources.py <dir with 000.txt (Bovada) 001.txt (BetRivers / Kambi) 002.txt (Polymarket US)>

For each: the leagues seen, matches read, live vs not started, the moneyline vig, how far ahead the not-started ones
are."""
import re
import sys
from datetime import datetime, timezone

D = sys.argv[1]
NOW = datetime(2026, 12, 5, 9, 1, tzinfo=timezone.utc)


def body(n):
    t = open("%s/%s.txt" % (D, n), encoding="utf-8").read()
    return t.split("\n\n", 1)[1] if "\n\n" in t else t


# ---- Bovada
t = body("000")
print("BOVADA (bovada.lv coupon 'table-tennis')")
print("   leagues:", sorted(set(re.findall(r'"description":"([^"]+)","type":"LEAGUE"', t))))
ev = re.split(r'(?=\{"id":"\d+","description":"[^"]+ vs [^"]+","type":"GAMEEVENT")', t)[1:]
rows = []
for e in ev:
    nm = re.search(r'"description":"([^"]+)"', e).group(1)
    st = int(re.search(r'"startTime":(\d+)', e).group(1)) / 1000
    live = '"live":true' in e[:400]
    ml = re.search(r'"description":"Moneyline".*?"outcomes":\[(.*?)\]\}', e)
    dec = re.findall(r'"decimal":"([\d.]+)"', ml.group(1)) if ml else []
    mk = re.search(r'"numMarkets":(\d+)', e)
    rows.append((nm, st, live, [float(x) for x in dec[:2]], int(mk.group(1)) if mk else None))
for nm, st, live, dec, mk in rows:
    vig = (sum(1 / x for x in dec) - 1) if len(dec) == 2 else None
    print("   %-44s %s  starts %+5.0f min  markets %s  moneyline %s  vig %s"
          % (nm[:44], "LIVE" if live else "pre ", (st - NOW.timestamp()) / 60, mk, dec, "-" if vig is None else "%.1f%%" % (100 * vig)))
print("   other markets named in the feed:", sorted(set(re.findall(r'"description":"([^"]+)","key":"[^"]+","marketTypeId"', t)))[:12])

# ---- BetRivers (Kambi)
t = body("001")
print("\nBETRIVERS (Kambi listView table_tennis)")
print("   leagues:", sorted(set(re.findall(r'"group":"([^"]+)"', t))))
ev = re.split(r'(?=\{"event":\{"id":\d+)', t)[1:]
for e in ev:
    nm = re.search(r'"name":"([^"]+)"', e).group(1)
    st = datetime.strptime(re.search(r'"start":"([^"]+)"', e).group(1), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    state = re.search(r'"state":"([^"]+)"', e)
    grp = re.search(r'"group":"([^"]+)"', e)
    odds = [int(x) / 1000 for x in re.findall(r'"odds":(\d+)', e)[:2]]
    ch = re.search(r'"changedDate":"([^"]+)"', e)
    vig = (sum(1 / x for x in odds) - 1) if len(odds) == 2 else None
    print("   %-40s %-16s %-11s starts %+5.0f min  moneyline %s  vig %s  last moved %s"
          % (nm[:40], grp.group(1)[:16] if grp else "", state.group(1) if state else "?", (st - NOW).total_seconds() / 60, odds,
             "-" if vig is None else "%.1f%%" % (100 * vig), ch.group(1)[11:19] if ch else "-"))

# ---- Polymarket US
t = body("002")
print("\nPOLYMARKET US (gateway.polymarket.us/v1/search?query=setka)")
print("   first 600 characters:", t[:600].replace("\n", " "))
print("   titles seen:", re.findall(r'"title":"([^"]+)"', t)[:8])
for k in ("bestBid", "bestAsk", "lastTradePrice", "liquidity", "volume", "outcomePrices", "price"):
    v = re.findall(r'"%s":"?([^",}\]]+)' % k, t)
    if v:
        print("   %-15s %d values, e.g. %s" % (k, len(v), v[:10]))
