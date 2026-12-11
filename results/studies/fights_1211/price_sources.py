"""12/11 fights study - what answered a plain request with CURRENT fight prices (pages/ = the fetch_pages runs of
12/11, read ~22:35 UTC). python price_sources.py > price_sources.out"""
import re, statistics, datetime
D = "pages/"
body = lambda n: open(D + n, encoding="utf-8").read().split("\n\n", 1)[1]
am = lambda s: (1 + int(s) / 100) if int(s) > 0 else (1 + 100 / -int(s))
def bov(n, t):
    x = body(n); rows = []
    for m in re.finditer(r'"description":"([^"]+)","type":"GAMEEVENT"[^{}]*?"startTime":(\d+)', x):
        seg = x[m.end():m.end() + 2500]
        k = seg.find('"type":"GAMEEVENT"'); seg = seg[:k] if k > 0 else seg
        ml = re.search(r'"description":"(?:To Win the Bout|Fight Winner|Moneyline)".*?"outcomes":\[(.*?)\]\}', seg)
        pr = re.findall(r'"american":"([+-]?\d+|EVEN)"', ml.group(1)) if ml else []
        pr = [("+100" if p == "EVEN" else p) for p in pr]
        mk = re.search(r'"numMarkets":(\d+)', seg)
        if len(pr) == 2:
            rows.append((m.group(1), datetime.datetime.fromtimestamp(int(m.group(2)) / 1000, datetime.timezone.utc), pr, sum(1 / am(p) for p in pr) - 1, mk and int(mk.group(1))))
    print("BOVADA %s (first 30,000 chars of the feed): %d fights with a two-way price; the book's cut: median %.1f%%, lowest %.1f%%, highest %.1f%%" % (
        t, len(rows), 100 * statistics.median(r[3] for r in rows), 100 * min(r[3] for r in rows), 100 * max(r[3] for r in rows)))
    for r in rows[:30]:
        print("   %-48s %s UTC  %s / %s  cut %.1f%%  markets %s" % (r[0][:48], r[1].strftime("%m/%d %H:%M"), r[2][0], r[2][1], 100 * r[3], r[4]))
def kam(n, t):
    x = body(n); rows = []
    for e in re.split(r'(?=\{"event":\{"id":\d+)', x)[1:]:
        nm = re.search(r'"name":"([^"]+)"', e).group(1); st = re.search(r'"start":"([^"]+)"', e).group(1)
        lab = re.search(r'"criterion":\{"id":\d+,"label":"([^"]+)"', e)
        o = re.findall(r'"label":"([^"]+)"[^{}]*?"changedDate":"([^"]+)"[^{}]*?"oddsAmerican":"([^"]+)"', e)
        if o:
            rows.append((nm, st, lab.group(1) if lab else "", [(a, c) for a, b, c in o], sum(1 / am(c) for a, b, c in o) - 1, max(b for a, b, c in o)))
    print("BETRIVERS (Kambi listView) %s: %d fights priced; the cut on the listed market: median %.1f%%" % (t, len(rows), 100 * statistics.median(r[4] for r in rows)))
    for r in rows[:30]:
        print("   %-44s %s  %-24s %s  cut %.1f%%  last moved %s" % (r[0][:44], r[1][5:16], r[2][:24], " / ".join("%s %s" % q for q in r[3]), 100 * r[4], r[5][5:16]))
bov("run1_000.txt", "boxing"); kam("run1_001.txt", "boxing"); bov("run1_008.txt", "UFC / MMA"); kam("run1_009.txt", "UFC / MMA")
x = body("run3_009.txt")
i = x.find('"slug":"boxing-tysofur-anthjos-2026-12-11"')
print("POLYMARKET US (gateway search 'joshua'): 'Tyson Fury vs. Anthony Joshua' listed 11/27; quotes", re.findall(r'outcomePrices":"\[\\"([0-9.]+)\\",\\"([0-9.]+)\\"\]', x[i:])[:1], "(bid / ask in dollars per $1 - first = the fight's main market)")
