"""One-off: print the last daily / hourly bars Yahoo gives for a few symbols (the 12-17 review: breakout52's ROKU
read the same price every hour since 12-15). Run by .github/workflows/stock_probe.yml; output in results/stock_probe.txt."""
import sys
import yfinance as yf

syms = sys.argv[1:] or ["ROKU", "SPY"]
for s in syms:
    for iv, per in (("1d", "10d"), ("1h", "3d")):
        try:
            d = yf.download(s, period=per, interval=iv, progress=False, auto_adjust=True)
            print(f"== {s} {iv} ({len(d)} bars)")
            print(d[["Close", "Volume"]].tail(8).to_string())
        except Exception as e:  # noqa: BLE001
            print(f"== {s} {iv} FAILED: {e}")
    try:
        t = yf.Ticker(s)
        print(f"   fast_info last_price={t.fast_info.get('last_price')}")
        info = t.info
        print(f"   quoteType={info.get('quoteType')} marketState={info.get('marketState')} "
              f"name={info.get('shortName')} tradeable={info.get('tradeable')}")
    except Exception as e:  # noqa: BLE001
        print(f"   info FAILED: {e}")
