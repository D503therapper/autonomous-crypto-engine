"""All tunable settings in one place. Nothing here touches real money."""

STARTING_CASH_USD = 500.00

# --- Market data -----------------------------------------------------------
# Public Crypto.com Exchange API (no API key needed for prices).
# NOTE: the Crypto.com *App* and *Exchange* list slightly different coins.
# Before going live, confirm every coin in UNIVERSE is buyable in your App.
API_BASE = "https://api.crypto.com/exchange/v1"
QUOTE = "USD"
TIMEFRAME = "1h"          # candle size the strategy reads
CANDLES_NEEDED = 600      # history pulled per coin on each tick (weekly momentum needs ~21 days)

# Coins to trade. Kept to large, liquid coins on purpose: small caps on the
# App have wide spreads that eat a $500 account alive.
UNIVERSE = [
    "BTC", "ETH", "SOL", "XRP", "ADA", "DOGE", "AVAX", "LINK",
    "DOT", "LTC", "BCH", "ATOM", "NEAR", "UNI", "AAVE", "SUI",
]

# --- Costs per side (pessimistic) -------------------------------------------
# Crypto: exchange taker fee (Kraken Pro 0.40%, Crypto.com Exchange ~0.50%);
# the Crypto.com App's spread is worse (0.5-2%) and can't be automated anyway.
FEE_RATE = 0.004
SLIPPAGE_RATE = 0.001
STOCK_FEE_RATE = 0.0      # US brokers: $0 commission
STOCK_SLIPPAGE_RATE = 0.0005

# --- Stocks (paper only; prices from Yahoo Finance, fractional shares assumed) --
# Liquid large caps + index ETFs. Held for hours-to-weeks (swing trading), which
# also avoids the pattern-day-trader limits on small accounts.
STOCK_UNIVERSE = [
    "SPY", "QQQ", "IWM", "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA",
    "AMD", "AVGO", "NFLX", "JPM", "LLY", "COST", "PLTR", "COIN", "MSTR", "UBER",
]

STOCK_ETFS = ["SPY", "QQQ", "IWM", "DIA", "TLT", "IEF", "GLD", "XLK", "XLF", "XLE", "XLV", "XLY",
              "XLP", "XLI", "XLU", "XLB", "XLRE", "XLC", "SMH", "EFA", "EEM"]

# High-beta names of the moonshot studies (moonshot_study.HIBETA, copied so the engine does not import the research
# script; stock_strategies_test.py asserts the two lists stay equal): the famous winners AND the famous busts. Universe
# of the official "breakout52" stocks account (EXPERIMENT 13, 2026-10-14). Delisted names (NKLA, SAVA, BITF) just skip.
STOCK_HIBETA = ["MSTR", "COIN", "PLTR", "SMCI", "TSLA", "NVDA", "AMD", "MARA", "RIOT", "HOOD", "APP", "IONQ", "RGTI", "QBTS",
                "CVNA", "UPST", "AFRM", "SOFI", "GME", "AMC", "ROKU", "SHOP", "XYZ", "NET", "CRWD", "SNOW", "DDOG", "TTD",
                "ENPH", "PLUG", "FCEL", "LCID", "RIVN", "BYND", "SPCE", "TLRY", "NIO", "CLSK", "HUT", "BITF", "CIFR", "IREN",
                "OKLO", "SMR", "VST", "CEG", "RKLB", "ASTS", "LUNR", "ARM", "NBIS", "HIMS", "CELH", "ELF", "DKNG", "NFLX",
                "META", "UBER", "AVGO", "MU", "PTON", "ZM", "DOCU", "SNAP", "PINS", "LYFT", "WOLF", "RUN", "SEDG", "NKLA",
                "CHPT", "QS", "BB", "CLOV", "SAVA", "NVAX", "MRNA", "BNTX", "SE", "MELI", "BABA", "JD", "PDD", "BIDU"]
# 52-week-high breakouts, top 5 (stock_strategies.Breakout52) = moonshot2_study.breakout2(HIBETA, K=5, trail=0.20,
# exit_sma=50): results/moonshot2_study.txt 2011-2026 +44.8%/yr (+34.9% older half | +58.4% newer, max DD 48%; without
# the 10 hindsight winners +38.2%, +18.0% | +59.9%; 3x costs +42.3%). Every rule here is the study's, nothing tuned.
BREAKOUT52 = {"slots": 5,            # up to 5 names, each 1/5 of the account, no cash reserve (as simulated)
              "high_days": 252,      # buy a close at or above the highest close of the previous 252 trading days
              "rank_days": 126,      # ...best 6-month return first
              "regime_days": 200,    # only while SPY closes above its 200-day average
              "exit_sma": 50,        # sell a close below the 50-day average...
              "trail": 0.20}         # ...or 20% below the highest close since the buy

# "tqqq200" TEST account (EXPERIMENT 19, 2026-11-17; stock_strategies.TrendHold): hold the 3x Nasdaq fund only while it
# closes above its own 200-day average, else cash. NOT official: results/stock_tqqq_study.txt - 2010-2026 +30.8%/yr, but
# on a 3x fund rebuilt back to 2000 it lost 8%/yr with an 80% drawdown in 2000-2010, and the 150 / 250-day neighbours
# earn about half. Its symbol rides in the core Yahoo download (data_source.YahooClient.groups).
TREND_HOLD = {"symbol": "TQQQ", "days": 200}

# --- Early mover hunter (all Crypto.com coins) -----------------------------
EARLY_MOVER = {
    "k": 3, "x": 0.10, "v": 3,        # up >= 10% in 3h on >= 3x normal volume
    "trail": 0.40, "h": 24,           # trailing stop 40% below peak (crypto_studies.py C, was 50%); max 24h hold. listings_study.py
                                      # (91 listings, 17 months): most robust cell, +12.9%/trade
                                      # (CI -0.2%..+30%), walk-forward's consistent last pick; edge lumpy.
    "movers": False,                  # official account: new listings only (take-off buying lost
                                      # out-of-sample in pumps.py; it runs in the "mover" test account)
    "min_daily_usd": 50_000,          # skip coins too thin to trade
    "buy_listings": True, "listing_hours": 3,
    "slots": 2,                       # $200 account: 2 x 45% = ~$90 per listing (was 5 x 18% of $500)
}
# Minute-level scanner feeding the same early_mover account (scanner.py): one
# public/get-tickers call per minute across every USD coin. Any tier fires.
EARLY_MOVER_SCANNER = {
    "tiers": [(15, 0.05), (30, 0.08), (60, 0.12)],   # (window minutes, min rise)
    "vol_ratio": 3.0,           # window volume >= 3x the coin's normal rate
    "min_daily_usd": 100_000,   # skip coins with < $100k traded in 24h
    "max_spread": 0.015,        # skip coins with bid/ask spread > 1.5%
}

# Early-detection signals feeding the same early_mover account (signals.py; specs in
# research_notes/Early mover detection/early_detection.md). Keys override signals.DEFAULTS.
EARLY_SIGNALS = {
    "listing": {                     # 1. exchange listing notices -> buy if NOT yet moved
        "loop_s": 10,                # main loop asks the reactor to poll this often
        "timeout_s": 4,              # per request; never stalls the 1-second stop checks for long
        "max_age_min": 45,           # a notice older than this is old news
        "max_move_since": 0.08,      # price now vs price at the notice (fallback: first detection)
        "max_move_by_source": {"upbit": 0.08, "cryptocom": 0.08, "binance": 0.04, "coinbase": 0.04,
                               "kraken": 0.04, "upbit_markets": 0.08, "coinbase_products": 0.05,
                               "kraken_pairs": 0.05, "binanceus_symbols": 0.05, "gemini_symbols": 0.05,
                               "okx_symbols": 0.05},
        "max_24h_change": 0.30,      # never chase a coin already up 30% in a day
        "min_daily_usd": 500_000, "max_spread": 0.01,
        "seen_file": "data/seen_announcements.json",
        "events_file": "data/listing_events.csv",   # t0 / detection / gate verdict per notice
        # URLs from the research notes, none verified from the sandbox; "" disables a source.
        "sources": {
            # verified from the GitHub runner 2026-09-25 (tools/probe.py -> results/probe.txt)
            "cryptocom": {"url": "https://api.crypto.com/v1/public/get-announcements?category=list&product_type=Spot",
                          "every_s": 10},
            "binance": {"url": "https://www.binance.com/bapi/composite/v1/public/cms/article/list/query"
                               "?type=1&catalogId=48&pageNo=1&pageSize=20", "every_s": 15},
            "coinbase": {"url": "https://status.exchange.coinbase.com/history.atom", "every_s": 30},
            "upbit": {"url": "", "every_s": 5},          # announcements API: 403 from GitHub runners
            "coinbase_blog": {"url": "", "every_s": 60},
            "kraken": {"url": "", "every_s": 30},        # blog feed: 403 from GitHub runners
            # coin-list watchers (new coin in the exchange's public market list = listing)
            "upbit_markets": {"url": "https://api.upbit.com/v1/market/all", "every_s": 30},
            "coinbase_products": {"url": "https://api.exchange.coinbase.com/products", "every_s": 30},
            "kraken_pairs": {"url": "https://api.kraken.com/0/public/AssetPairs", "every_s": 60},
            "binanceus_symbols": {"url": "https://api.binance.us/api/v3/exchangeInfo", "every_s": 120},
            "gemini_symbols": {"url": "https://api.gemini.com/v1/symbols", "every_s": 60},
            "okx_symbols": {"url": "https://www.okx.com/api/v5/public/instruments?instType=SPOT", "every_s": 60},
        },
    },
    "footprint": {                   # 2. pre-pump / pre-listing accumulation footprint (hourly)
        "drift": (0.05, 0.25),       # 48h return band
        "max_1h_move": 0.06,         # a single hourly move above this is a spike, not accumulation
        "quiet_frac": 0.60,          # share of the last 48 hours below the median hourly volume
        "hike_mult": 3.0, "hikes": (2, 6),   # 2-6 hours at >= 3x median volume
        "oi_creep": 0.20,            # optional: perp open interest +20% in 24h (from get-tickers `oi`)
        "daily_usd": (300_000, 30_000_000),  # universe: listable elsewhere, still tradable
        "max_24h_change": 0.30, "min_score": 3, "top_n": 3,
    },
    "guard": {                       # 4. pump guard before ANY early_mover entry
        "max_24h_change": 0.30,
        "spike": 0.15, "fade": 0.40, # last 60 min: +15% then gave back 40% of it = exit liquidity
        "block_min": 30,
    },
}

# --- Weekly momentum (the strategy with the strongest research support) -----
MOMENTUM = {
    "lookback_days": 21,       # own return over ~3 weeks must be positive...
    "confirm_days": 7,         # ...and over the last week too
    "trail_stop": {"crypto": 0.15, "stocks": 0.08},  # wide trailing stop between rebalances
}
REGIME_DAYS = 50              # only buy when BTC / SPY is above its 50-day average

# --- Strategy --------------------------------------------------------------
EMA_FAST = 20
EMA_SLOW = 50
EMA_TREND = 200           # only buy coins above their 200-candle average
RSI_PERIOD = 14
RSI_MAX_ENTRY = 70        # don't chase overbought coins
ATR_PERIOD = 14
STOP_ATR_MULT = 2.5       # initial stop = entry - 2.5 * ATR
TRAIL_ATR_MULT = 3.0      # trailing stop follows the highest price since entry
TAKE_PROFIT_ATR_MULT = 6.0  # sell half at +6 ATR to lock in gains
MOMENTUM_LOOKBACK = 72    # rank candidates by 72h return

# --- Breakout hunter ("catch the pump early") ------------------------------
# Wider coin list: pumps happen more in mid/small caps. Confirm each is on your App.
BREAKOUT_UNIVERSE = UNIVERSE + [
    "SHIB", "PEPE", "BONK", "WIF", "FLOKI", "FET", "RENDER", "INJ", "ARB", "OP",
    "APT", "SEI", "TIA", "HBAR", "XLM", "ALGO", "FIL", "ICP", "IMX", "SAND",
    "MANA", "GRT", "CRO", "ONDO", "JUP", "TAO", "HYPE", "ENA", "POL",
]
BREAKOUT = {
    "vol_lookback": 72,        # "normal" volume = average of the last 72h
    "vol_window": 2,           # compare the last 2h against it...
    "vol_surge": 3.0,          # ...and require 3x normal
    "breakout_lookback": 48,   # price must beat its 48h high
    "max_24h_gain": 0.08,      # skip coins already up >8% (we want to be early)
    "min_daily_usd_volume": 2_000_000,  # skip thin coins: spreads + slippage kill profits
    "take_profit": 0.10,       # sell half at +10%
    "trail": 0.06,             # trail the rest 6% below its peak
    "stop_loss": 0.05,         # cut losers at -5%
    "max_hold_hours": 36,      # no move in 36h -> free the money
}

# --- Risk ------------------------------------------------------------------
MAX_POSITIONS = 4
RISK_PER_TRADE = 0.01     # lose at most ~1% of equity if the stop hits (research: 0.5-2%)
MAX_POSITION_PCT = 0.30   # never put more than 30% of equity in one coin
MIN_CASH_RESERVE_PCT = 0.10
# Official stocks account (strategy.RSI2MeanReversion). stock_park_study.py (2026-09-27, 24 years of daily bars,
# halves 2002-14 / 2014-26, results/stock_park_study.txt): 3 slots x 33% with no cash reserve beat the old
# 5 x 18% + 10% reserve in both halves (CAGR +17.2% / +21.4% vs +12.2% / +14.9%, max DD 25% / 23% vs 19% / 21%,
# SPY 55% / 34%), also without the hindsight names and at 3x costs. Parking idle cash in SPY / QQQ did not pass.
# stock_rsi2_loosen_study.py (2026-09-28, owner: no trade on day one): entry RSI(2) < 25 instead of < 15 beat it in
# both halves with the full universe, without the hindsight names and at 3x costs (CAGR +22.3% / +25.2% vs +17.0% /
# +21.6%, max DD 25% / 25% vs 25% / 23%, invested 73% / 79% vs 60% / 66%). SPY parking and a 5-day hold did not pass.
RSI2 = {"slots": 3, "cash_reserve": 0.0, "rsi_max": 25}
MIN_ORDER_USD = 10.00
MAX_DRAWDOWN_HALT = None  # owner's choice: no account-level pause (set e.g. 0.20 to pause at -20%)
HALT_HOURS = 168          # ...for 7 days, then resume
# Listing hunter's idle cash: owner 2026-09-26 - no long holds; crypto_studies A showed the rotation it rode
# (NEAR/SUI) made +0.2%/month over 5 years. False = parked coins are sold and the cash waits for listings.
PARK_IDLE = False

# Official account sizes (owner 2026-09-26, after crypto_swing_study.py: no short-term strategy pays Crypto.com's
# fees on unseen data). A listing trade uses ~$90 and listings rarely overlap, so $200 covers the listing hunter;
# the other $300 moved to the DEX strategy. Test accounts keep STARTING_CASH_USD.
# 2026-09-27 (owner: "be all in at all times"): the crypto account's cash waited for listings, so it moved into the
# DEX too and the crypto card is gone; the listing hunter keeps running on its test accounts (LAB.md) until a
# "listings on the DEX" test decides whether it joins the DEX hunter.
OFFICIAL_MARKETS = ("stocks",)                # + the DEX account (dex.py); the order is the dashboard's
ACCOUNT_BASE = {"stocks": 500.0, "dex": 1000.0}
REBALANCES = [                                # one-time cash moves between official accounts (history shifted too)
    {"id": "2026-09-26", "from": ("crypto", "early_mover"), "usd": 300.0},     # crypto $500 -> $200, DEX -> $800
    {"id": "2026-09-27", "from": ("crypto", "early_mover"), "usd": "all"},     # crypto -> $0, DEX -> $1,000 base
]

# --- Runners: never sell a coin while it's flying ------------------------------
# Once a position has been up >= "ride" (peak vs entry), the engine blocks every exit except a
# trailing stop: no time limits, no rotation / rebalance sales, no take-profits, no unparking.
# It only sells after the price gives back "trail" from its peak (same 50% as the listing hunter).
# Live crypto accounts only. Dashboard badge: up >= "hot" (50%) vs entry right now -> 🔥 ON FIRE 🚀.
# crypto_studies.py section C (89 listings, bar-by-bar, walk-forward): 40% trail +5.6%/trade vs 50% +3.3%, both
# halves positive, chosen by the expanding walk-forward 69 of 89 times -> 40% (was 50%).
MOON = {"ride": 0.50, "trail": 0.40, "hot": 0.50}

COOLDOWN_CANDLES = 12     # after a stop-out, leave that coin alone for 12h

# --- Files -----------------------------------------------------------------
LISTINGS_FILE = "data/known_listings.json"

# --- Social heat tracker (social.py) + "social_heat" test account ----------
# Attention is recorded for every Crypto.com USD coin (data/social/); the account buys
# the hottest coins. Sources are keyless and optional; CMC stays off until a keyless
# trending endpoint is verified live (set cmc_url and cmc=True).
SOCIAL = {
    "coingecko": True, "cmc": False, "cmc_url": "", "reddit": True, "dex": True,
    "subreddits": ["CryptoMoonShots", "SatoshiStreetBets", "CryptoCurrency", "memecoins"],
    "poll_min": {"coingecko": 15, "cmc": 15, "reddit": 15, "dexscreener": 5, "geckoterminal": 10},
    "timeout": 8,                     # seconds per HTTP call (never blocks the 1s stop checks for long)
    "enter": 50, "floor": 20, "floor_hours": 12,   # buy at heat >= 50; sell after 12h below 20
    "trail": 0.25, "max_hold_days": 10,            # trailing stop 25% below peak; 10-day max hold
    "min_24h_change": -0.10,          # skip spike-and-fade (down >10% in 24h); no upper cap on purpose
    "slots": 5,
}

# --- DEX (on-chain) paper trader (dex.py) + "dex_hunter" $500 account ----------
# Keys override dex.DEFAULTS (nested keys merge). Paper only: no wallet, no keys, no transactions.
# Owner priorities: big wins on DEX coins, avoid scams above all -> STRICT screen, tiered sizing.
DEX = {
    "chains": ["solana", "base", "ethereum"],
    "urls": {   # GoPlus EVM, honeypot.is, RugCheck summary, DexScreener, GeckoTerminal verified from the
                # GitHub runner (results/probe.txt); the GoPlus Solana path is NOT verified yet
        "goplus_evm": "https://api.gopluslabs.io/api/v1/token_security/{chain_id}?contract_addresses={addr}",
        "goplus_sol": "https://api.gopluslabs.io/api/v1/solana/token_security?contract_addresses={addr}",
        "honeypot": "https://api.honeypot.is/v2/IsHoneypot?address={addr}&chainID={chain_id}",
        "rugcheck": "https://api.rugcheck.xyz/v1/tokens/{addr}/report/summary",
        "ds_tokens": "https://api.dexscreener.com/tokens/v1/{chain}/{addrs}",
        "ds_search": "https://api.dexscreener.com/latest/dex/search?q={q}",
        "ds_boosts": "https://api.dexscreener.com/token-boosts/top/v1",
        "gt_trending": "https://api.geckoterminal.com/api/v2/networks/{network}/trending_pools?duration=1h",
    },
    "timeout": 6,                                  # seconds per request (hard cap 8: never stalls the 1s loop)
    "every_s": {"discover": 300, "watch": 600, "prices": 60, "rescreen": 1800, "followup": 3600},
    "screen": {                                    # every check must pass; unreachable source = not tradable
        "max_tax": 0.03, "max_creator_pct": 0.05, "max_top10_pct": 0.40, "min_lp_locked": 0.95,
        # owner 2026-09-26: trade the DEX all day. Floors lowered from $250k / 24h / $300k so fresh meme pools
        # reach the scam checks; every contract / LP-lock / holder / honeypot check still applies, tier A stays 3%
        "min_liq": 100_000, "liq_x_size": 50, "min_age_h": 6, "min_vol24": 100_000,
        "max_24h_change": None,                    # no cap on prior gains (owner)
        "mature": {"age_h": 720, "liq": 1_000_000},   # 30+ days with $1M+: LP lock not required (v3/CLMM can't lock)
        "age_unknown_liq": 1_000_000,                 # source gave no pool age: fine on a $1M+ pool
        "rules": "2026-09-26b",
        "ttl_h": 12,                                  # a passed coin stays on the buy watch-list 12h (was 6h)
        "unreach_ttl_h": 0.2,                         # safety API didn't answer: retry in ~12 min (was 1h; 13 of 62
                                                      # screens 2026-09-26/27, incl. BASECAT, a past +867% runner)                       # bump when the screen changes: past rejections are re-screened
    },
    # dex_exit_study.py (results/dex_exit_study.txt, 2026-09-26): the "fast10" entry (1h >= +10%) beat the old
    # 1h +5% / 6h +10% entry; buys must still outnumber sells
    # dex_tighten_study + dex_live_replay_study (2026-10-01): a +10% hour only pays when the coin is already in a run.
    # 6h < +50%: 73 survivorship-free live-scanner trades lost under every exit, both halves (bounces in a fall:
    # SHARTCOIN 6h -45%, MORI -57%); 6h >= +50% won in the 205-pool backtest in both halves, maxDD -25% -> -18%.
    # EXPERIMENT 8 (10-02): no buy after a single hour of +100% or more (SACC 1h +266% -> 0.09x, AGENCY +1265% -> 0.46x
    # within hours). Live scanner replay: 1h >= +100% n 18, 72% lost half or more, sum -5.8 per $1 bet; backtest:
    # the cap is even in the older half, better in the newer (+551% vs +507%/month).
    "entry": {"h1": 0.10, "h6": 0.50, "buy_ratio": 1.2, "h1_max": 1.0,
              # EXPERIMENT 12 (owner 2026-10-10 "new strategy"): buy SURVIVORS, not fresh pumps - pools 2-6 days old,
              # $250k+ liquidity grown 20%+ in 24h, price up on the day and within 30% of its high (dex.survivor_trigger).
              # The momentum rule above lost 41% over 67 live trades (10-10 post-mortem). Judge ~2026-10-31.
              # Owner 2026-10-18 ("we're not doing shit ... play money, go to the moon"): survivor alone bought ~1 coin
              # in 6 days and left $950 idle. "both" = survivor OR the momentum rule, with smaller bets (tiers below) so
              # there are many more lottery tickets on runners; moon alerts still ping at 2x .. 100x.
              "mode": "survivor",          # 11-01 judge: the fresh-pump half lost 45% live (n 29) - off again
              # 12-01 JUDGE of EXPERIMENT 12: the survivor rule FAILED (live n 9: DESSA 3.25x, RAMBO +$6, six losers
              # incl. 2 rugs and a -96%, PUMPCHAN open at ~0.5x; scanner replay n 100 -23% per $1, both halves; 11-17 grid: no entry beats chance). shadow True =
              # WATCH-ONLY: the scanner, the scam screen and every buy check still run, but a would-be buy is logged
              # to data/dex/shadow_buys.csv and no money is spent; held coins keep their sell rules. Back to False
              # only when the shadow log + replay show a rule above 0 per $1 in both halves (judge ~2027-01-15).
              "shadow": True,
              "skip_pump": True,           # EXPERIMENT 16: the fresh-pump rule skips pump.fun launches (dex._trig)
              "fresh_skip_chains": ("solana",),   # EXPERIMENT 18: ... and all Solana coins (survivors still buy)
              "survivor": {"age_h": 48, "max_age_h": 144, "liq": 250_000, "liq_grow": 1.2, "from_high": 0.7}},
    "tiers": {                                     # share of equity; all capped at 0.5% of pool liquidity + cash
        # dex_exit_study's +55%/month used 1/4 of equity per trade (4 slots); 3% tier-A bets ($15) left ~90%
        # idle. Owner 2026-09-26: size like the tested portfolio. Still capped at 0.5% of pool liquidity.
        # EXPERIMENT 1 (2026-09-28, owner: experiment in the main account): 10 coins x ~10% instead of 5 x 20-25%.
        # More shots at the ~1 in 8 coins that double, half the damage per rug (consolidated study: max drawdown
        # -49% -> -20%, returns mixed). Judge vs the 5-slot history at the review ~2026-10-12.
        "A": {"pct": 0.025},                                                                  # "new" (10-18: was 5%)
        "B": {"pct": 0.03, "age_d": 7, "liq": 1_000_000, "vol24": 1_000_000, "clean": 2},   # "proven"
        "C": {"pct": 0.03, "age_d": 30, "liq": 5_000_000, "clean": 0, "cex": True},          # "blue"
    },
    "cex_list": [],                                # extra CEX-listed symbols (Crypto.com tickers are used live)
    "size": {"liq_pct": 0.005, "max_exposure": 1.0},     # 4 slots x 20-25% = fully invested
    "cost": {"fee": 0.003, "slip": 0.01},          # + price impact usd / liquidity, per side
    # dex_exit_study.py: the old exit (30% trail + take-profit ladder) lost -6.4%/trade and sold 3 of 3 later
    # 10x coins early; "hold 14 days, no stop" was the robust winner (+85%/trade, walk-forward rank 1;
    # 4-slot portfolio with the fast entry +55%/month, both halves positive, max drawdown -37%). Meme coins
    # swing 30-50% on the way up, so any tight stop shakes us out. Rug protection stays: liquidity pull /
    # failed re-screen still sell at once. Owner rule: a coin up >= 2x at day 14 keeps riding on a 50% trail.
    # dex_legends_study.py (420 exit variants x 72 trades incl. PNUT 55x; robust = beats the old rule in total,
    # without its best trade, on growth and in BOTH halves): no protection trail inside the 14 days and a 40%
    # runner trail after day 14 won (+$82.7k vs +$54.5k; growth 20.1 vs 11.7). The 60%-after-3x trail, a
    # concentration cap and take-profits at 10x/50x/100x all cost money. The stake (20-25%) is the loss limit.
    # EXPERIMENT 5 (2026-09-30): no price stop inside the hold (was a 95% trail). That trail only ever fired at the very
    # bottom of a crash wick: SS sold at -95% then bounced +417%, BABYCALI +30% after, XPAD (bad tick). A real rug
    # still exits through the liquidity-pull check; runners past the limit keep their 40% trail.
    # EXPERIMENT 15 (10-19): at 5x sell 80%, the last 20% rides with no clock (the moon ticket). dex_lottery_study,
    # 156 scanner pools that met the fresh-pump entry: 13% touched 5x within 7 days but holding lost 45% per $1;
    # 80% at 5x -9.9% (halves -14.9 / -4.8), sell all at 5x -1.1% - better than holding in both halves.
    # EXPERIMENT 17 (10-20, STARTUPSI 3.15x -> 0.09x): once a coin has reached 3x, sell it all on a 40% drop from its
    # high. dex_lottery_study re-run (3.5 weeks, the 110 non-pump.fun fresh pumps, with 80% at 5x): +12.6% vs +6.4%
    # per $1 (halves +0.9 / +24.2 vs +1.2 / +11.7); all 157: -0.9% vs -10.8% (-11.9 / +10.0 vs -14.9 / -6.8).
    "exit": {"trail": 1.0, "tp1": (4.0, 0.8), "ladder": [], "trail_steps": [(3.0, 0.40)],
             # EXPERIMENT 4 (2026-09-29): 7-day hold (was 14). The account sat frozen with $8 cash and 4 coins
             # locked for up to 12 more days; dex_consolidated_study resampled: 7d beat 14d in both halves.
             "max_hold_days": 7, "runner_at_limit": (1.0, 0.40),    # >= +100% at the limit: 40% trail, no clock
             "liq_pull": 0.50, "rug_tax": 0.50,
             # EXPERIMENT 11 (10-06): at 3x no longer sell a third - ADD 10% of the account instead (a proven runner)
             "stake_back": None, "pyramid": None,   # EXPERIMENT 11 stopped 10-12: 3 add-ons, 3 near the top, all ~0 (-$306)
             # EXPERIMENT 7 (10-01): a coin that passed every check but finds no cash / slot replaces the weakest
             # holding that is >= 24h old and below its buy price (dex_live_replay: those went on -11% on average)
             "recycle": {"min_hold_h": 24, "max_x": 1.0}},                    # EXPERIMENT 3: at 3x sell the stake (~1/3); 2x (3b, 09-30) undone 10-01:
                                                    # 3x beat 2x in both studies (dex_tighten / dex_live_replay)
    # WIDE SCANNER (owner #1 priority: catch runners earlier and more often): up to 3,000 live pools refreshed in
    # bulk from DexScreener (30 tokens per call, <= 60 calls/min on its own budget); movers go to the front of the
    # screening queue. Every scam check still applies. Other knobs: dex.DEFAULTS["scan"].
    "scan": {"enabled": True, "max_pools": 3000, "hot_s": 30, "cold_s": 120, "warm_h1": 0.05},
    # EXPERIMENT 9 (10-03): 20 x ~5% (was 10 x 10%). Live replay (80 current-rule trades): all the profit comes from the
    # top 4 (4-8x); without them every stake size loses. 5% keeps most of the growth (+0.71% vs +0.85%/trade at 10%)
    # and halves the damage of a dry run (-0.81% vs -1.85%/trade); twice the coins = twice the shots at a runner.
    # Live season 2: 10 of 10 buys in $100-135k pools lost (5 rugged), -$508.
    "slots": 40,          # 10-18: 40 x ~2.5% with the "both" entry mode (more, smaller lottery tickets)
    # Owner 2026-09-29: restart the DEX paper account at $1,000 (season 1 archived in data/dex/archive/season1/).
    # Owner 2026-10-05: season 3 at $1,000 ("play money - we're learning; refresh the money"); season 2 archived in
    # data/dex/archive/2026-09-29/
    # Owner 2026-10-09: season 4 at $1,000 ("lost our ass again - refresh the money"); season 3 archived in
    # data/dex/archive/2026-10-06/ (it ran $1,000 -> ~$417: 5 of 15 coins dumped to ~0, CLAUS 3.7x then 0.8x).
    # Owner 2026-10-14: season 5 at $1,000 ("we lost everything, refresh"); season 4 archived in
    # data/dex/archive/2026-10-09/ ($1,000 -> ~$587: every momentum-rule coin dumped to ~0 after peaks up to 6x).
    "season": "2026-11-17-s6", "season_cash": 1000.0,   # owner 11-17: "refresh the money and try again"
    # EXPERIMENT 10 (10-06): data-only re-screen flags (holders / LP data unknown, "LP locked 0%") no longer sell a held
    # coin - season 2 sold AGENTCAT at 1.84x (went 19.9x) and AGENCY at 0.59x (went 16.2x) on them.
    "data_flag_exit": False,
    # EXPERIMENT 20 (11-27, after XTO -100%): the one exception to experiment 10 - RugCheck "LP locked 0%" on 2
    # re-screens in a row sells a held Solana coin that is under 1.5x its buy price (1.5x+ keeps riding until a later
    # flag finds it back under 1.5x). dex_lpflag_study (48 flagged coins, all seasons): +$755 vs never selling, better
    # in both halves ($ and per $1); keeps AGENTCAT (flagged at 1.85x). None = off (experiment 10 alone).
    "lp0_flag_exit": {"flags": 2, "below_x": 1.5},
    # (10-07 repair - the outage's fake sales - was applied once via "void"; see archive/voided_2026-10-07-feed-outage.csv)
    # Owner 2026-10-05: "no pause - this is play money, we are learning not to get scammed": the scam circuit breaker
    # is OFF (max None). Scams are still counted and every scam check before a buy and on held coins still runs.
    "scam_pause": {"max": None, "days": 30, "reset_after": "2026-10-05 23:00"},   # max N scams / 30 days -> pause; to
                                                   # re-enable set reset_after "YYYY-MM-DD HH:MM" (UTC) > pause time
}
