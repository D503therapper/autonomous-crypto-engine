# Research log

Daily deep-study notes. Newest first. Open questions at the top get studied next.

## Open questions

### #1 PRIORITY (owner 2026-10-05: "take us to the moon") - a better crypto approach while the DEX scam pause holds
DEX season 2: $1,000 -> ~$289 (2 scams latched the breaker 10-05; I can't lift it - the owner would add a permission).
Study for the 10-22 review: momentum on ESTABLISHED coins that can't rug (exchange-listed / pools >= $5M / age >= 30d):
breakouts and runners on Crypto.com top movers and big DEX pools, replayed on the scanner log + exchange candles at
realistic fees; compare with the meme-coin rules on the same days. Deliver ONE recommendation for the crypto money.

> WARNING: never push to branch "pending/crypto-into-dex" - its copy of paper-trade.yml has no branch filter, so a
> push there starts a live engine on that branch and cancels main's (happened 2026-09-27 02:47-03:20 UTC; that
> run's trades - a 3rd HOLDOWEEN - and its crypto->DEX move exist only on that branch and were discarded). To apply
> it, cherry-pick commit 8d347f9 onto main when the owner says yes.


### DONE 2026-09-28 - Smart-money wallets: free to track LIVE, not free to backfill; history test inconclusive (tiny) - NO CHANGE
Q (owner): can we follow "smart money" - wallets that keep buying meme coins early before big runs - with free, keyless data,
and would "N known-good wallets bought in the last hour" at our +10% entry separate runners from duds?
METHOD: tools/probe_smartmoney.py on GitHub Actions (4 runs; workflow probe_smartmoney.yml, log results/probe_smartmoney.txt +
git history, raw buyers results/smartmoney_raw.json.gz). Events = the consolidated study's 366 pool-sequential live-entry trades
(205 pools, 07-07..09-27, live exit outcome; tools/smartmoney_sample.json). Buyers = wallets with a net token inflow in a tx where
the pool (or the Uniswap v4 PoolManager) paid out tokens (EVM) / the tx signer's token balance rose (Solana). smartmoney_study.py
(offline, tests smartmoney_study_test.py): reputation only from OTHER pools of the same chain whose outcome (>= 2x peak = runner,
exit <= 0 = dud) was known before the entry; wallets in >= 20% of prior lists dropped as bots; known-good = >= 1 runner and more
runners than duds. Results in results/smartmoney_study.txt.
SOURCES (keyless, from a GitHub runner):
  GeckoTerminal /pools/{pool}/trades   WORKS on solana/base/eth: tx_from_address, kind buy/sell, volume_usd, block time. Only the
                                       last 300 trades (~7h on WOJAK; before_timestamp ignored) -> live only. 12-call burst: 6 x 429
                                       (keep >= 2 s between calls, ~30/min).
  Solana public RPC (mainnet-beta,     getSignaturesForAddress 1000/call ok, ~10 calls then 429; getTransaction needs
   publicnode; drpc failed)            maxSupportedTransactionVersion 1 now. Pools run ~1,000 tx/hour (median, max 600k/h): 40 pages
                                       reach back only ~25 h (median) -> 105 of 114 Solana entry hours unreachable; ~100k calls for
                                       Jul-Sep. NOT feasible for history.
  Blockscout base/eth (etherscan api)  works but keyless limit ~10 calls per ~20 min window: 359/400 calls 429 (run 2).
  Public EVM RPC eth_getLogs           mainnet.base.org + base-rpc.publicnode.com (20k-result cap, ~50-300 blocks/call) worked for
                                       Base: 58 entry hours + 30 launch hours in 93 min. Ethereum (publicnode) timed out / failed for
                                       every window (37 tried); llamarpc / cloudflare-eth refused.
  DexScreener (no trader API; io log empty), pump.fun (v3 needs chainId, old host dead), Birdeye / Helius / Solscan pro / Moralis
  (401 without key), Solscan web (403 Cloudflare), Solscan public v1 (404), SolanaFM (502): none usable.
RESULT (67 entries with buyers: 58 Base 07-08..08-21 + 9 Solana from the last day; runner = peak >= 2x):
  Overlap: 4,687 wallets in 70 pools; 307 in >= 2 pools, 86 in >= 3; 5 bot-like (in 15-26 pools, runner:dud ~ base rate).
  Non-bot wallets early in >= 2 runner pools: 104 vs 73 with shuffled labels (95th pct 113, p = 0.13) - not significant.
  Walk-forward: known-good wallet(s) in the hour before entry fired on only 3 of 67 entries (all in the newer half, Aug 13-21;
  1 runner = BASECAT +3650%, 2 mids); 0 fired in the older half. Known-good wallet among the launch buyers: 8 entries, 38% runners
  vs 19% baseline (3 of 8, incl. BASECAT; 4 duds). Wallets are mostly "bad" (32 entries had more known-bad than known-good) because
  duds outnumber runners 3:1. Far too few firings to trust either way; no half-split test possible.
DECISION: nothing to change in dex.py. Smart money cannot be backfilled for free on Solana (our main runner chain), so the only
honest test is forward. Probe/collector left as a tool; the 95-min workflow re-runs only on edits to its two files.

### DONE 2026-10-01 04:30 - Tighten the DEX (owner: "we're losing our ass") -> EXPERIMENT 6 (entry needs 6h >= +50%), 3b undone
Q: what separates the live losers from winners? METHOD: (1) dex_tighten_study.py on the consolidated 205 cached pools (same
account as dex_consolidated_study, 10 slots, halves + 300 resampled accounts); (2) NEW dex_live_replay_study.py on the engine's
own scanner log data/dex/scan/*.csv.gz (09-27..09-30, 13,969 pairs, 111 live-entry trades; dead coins included, so NO
survivorship bias - the earlier studies only saw pools >= 8 days old; scam screen not replayable; ~2 days of follow-up).
RESULTS: entry by the 6h move before the +10% hour - live replay: 6h < +50% n 73, sum per $1 -6.0 (2x) / -9.8 (no sell), both
halves negative under all 7 exits; 6h >= +50% n 38, +6.8 / +13.4. Backtest per trade: 6h 0..+50% n 360 mean +11% median -7%;
+50..200% mean +113% median +9%; > +200% mean +145% median +45%. Account "need 6h >= +50%": older/newer +626% / +507% with
3x stake back vs live +392% / +364% (2x), resampled medians higher in both halves, maxDD -18% vs -26%. Exit: 3x stake back beat
2x in both data sets (backtest both halves; live replay +9.3 vs +6.8 on the 6h >= +50% trades) -> 3b undone, stake back at 3x.
CAVEAT: the backtest's monthly numbers are far too rosy (survivorship); the live replay is only 4 days. Judge on live results.

## Hourly check fixes
- 2026-09-30 09:40 UTC: the engine's 09:05 hourly save never reached GitHub (one pull + push attempt; other sessions push
  every minute; a dirty tracked file also blocks a plain rebase). The end-of-run save of the run my fix push replaced
  failed the same way, so ~1.5 h of DEX paper trades were lost (08:05 -> 09:44: ASTEROID sold, BOTIFY and SI bought;
  that run showed $974.14, the restored 08:05 state $1,004.22). Fix (e973fb9): git_sync and the end-of-run commit retry
  5x with --autostash and abort failed rebases; tested against a racing bare remote.
- 2026-09-30 22:30 UTC: moon alerts never reached the phone - the rocket emoji in the title isn't allowed in an HTTP
  header ('latin-1' error at the AIRPAD 2.1x alert, 19:06). Fix: non-latin-1 titles go RFC 2047-encoded (ntfy decodes
  them); regression test in moon_alerts_test.py. AIRPAD itself faded back to 0.26x - no alert missed now.

- 2026-10-01 05:30 UTC: AIRPAD sold at 8e-06 (2026-09-30 22:34) on bad DexScreener-profile readings for its real pool
  (1/50th of the price, $5.7k liquidity, on and off for hours). A 20x+ drop between readings now needs 15 min of
  readings before a stop / rug sale (dex.py _confirmed; test_far_off_tick_needs_15_minutes). Cost: ~$33 vs a real-price sale.

- 2026-10-01 08:30 UTC: the engine froze at 08:06 (run still 'in progress', no output or commits for 20+ min). Every git call
  (hourly save, minute dashboard push) ran without a time limit in the single-threaded loop, so one hung network call
  stops trading. Fix: git calls time out after 90 s, and a watchdog thread exits the engine when the main loop is silent
  25 min (the workflow restarts it in 30 s). Tests: run_live_watchdog_test.py. This push restarts the frozen run.

- 2026-10-01 14:00 UTC: no hourly save from 13:06 (loop alive, dashboard fine). Likely my 08:28 fix: a git pull over the
  90 s limit is killed (sh -c execs git, SIGKILL) and leaves .git/index.lock / a half-done rebase, so every later save
  fails. Fix: git_unjam() clears a stale lock / rebase before each sync and after a timeout; limit 300 s; the workflow's
  end-of-run step clears them too. Test: run_live_watchdog_test.py. No DEX trades since 08:41, so little or nothing lost.
  ROOT CAUSE (run.log, after the end-of-run save at 13:59): not a lock - 'local changes to data/run.log would be
  overwritten': the log is tracked AND written every second, so the autostashed pull raced it 5 times. Fix: the engine's
  output goes to an untracked data/run.live.log; git_sync (and the end-of-run step) copy the new part into data/run.log
  right before committing. Nothing was lost: the 13:06 commit and the end-of-run save reached GitHub at 13:59.

- 2026-10-06 00:00 UTC (owner, after switching the chat to approve edits): scam breaker turned OFF (scam_pause max None)
  and the DEX restarted as season 3 at $1,000 (season 2 archived in data/dex/archive/2026-09-29/: $1,000 -> ~$289).
  Owner: "no pause - this is play money, we are learning to not get scammed and go to the moon; refresh the money".
  All scam checks still run; scams are still counted. Rules in force: experiments 6-9 (entry needs +50% in 6h, no buy
  after a +100% hour, swap stale losers, 20 coins x ~5%).

### 2026-10-06 - Are established coins a better crypto approach? (scanner log 09-26..10-05, no survivorship) -> NO
Same momentum buy, 3x stake back, per $1:      n   mean   median lost-half  sum older/newer  growth/trade @5%
  current meme rule (liq>=100k, age>=6h)      101 +15.4%  -44.8%   47%     +3.85 / +11.67    +0.39%
  liq>=1M any age                               4  -6.8%  -13.5%   25%     -0.00 / -0.27     -0.36%
  liq>=1M & age>=30d (softer 1h>=5%/6h>=15%)   17  +0.4%   -6.9%    6%     -0.05 / +0.13     +0.01%
  liq>=500k & age>=7d (softer trigger)         38 -13.2%  -15.1%   13%     -4.80 / -0.21     -0.68%
  liq>=300k & age>=3d (current trigger)        18 -40.8%  -35.6%   33%     -5.22 / -2.13     -2.07%
Bigger, older coins lose less per coin but make nothing - no runners. The only group with a positive edge in this data is
the meme rule, and only through rare big winners. Live results (season 2 -71%) were far worse than this replay of the
same rule: the gap (scam-check sales, rugs the replay can't see, timing) is the next study - grade it at every review.

- 2026-10-06 05:40 UTC: the new season re-bought CLAUS 7h after it was booked a honeypot (scam history lived only in the
  season's files). Fix: every token booked as a scam in any season (outcomes.csv + archives) is never bought again
  (dex._scam_book; test_scam_coin_never_rebought). The current CLAUS holding stays under the normal re-screen.

### 2026-10-07 - Require proof of real sellers before a buy? (scanner replay, current entry rule) -> NO
sells in the last hour >= 0: n 110, mean +18.0%, growth@5% +0.38%/trade | >= 10: -3.5%, -0.51% | >= 25: -17.1% | >= 100: -20.1%
| >= 200: -29.6%. Requiring sellers removes the early coins that make the big runs and does NOT lower the share that die
(12% -> 13-18%). Not applied. (Owner asked: CLAUS 10-06 21:25 showed 50 sells in the hour, ~1,500 in 24h.)

## EXPERIMENTS LOG (owner 2026-09-28: experiment directly in the main paper account; log what works, keep winners)
| # | Started (UTC) | Change | Judge at | Baseline | Result |
|---|---|---|---|---|---|
| 1 | 2026-09-28 12:40 | DEX: 10 coins x ~10% (tiers A 10% / B,C 12.5%) instead of 5 x 20-25% | ~2026-10-12 | DEX -39% after 13 closed trades on 5 slots | pending |
| 2 | 2026-09-28 19:00 (first trades 09-29: AMZN, IWM, COIN) | Stocks rsi2: buy at RSI(2) < 25 (was < 15), 3 x 33%, hold 10d, no parking (stock_rsi2_loosen_study) | ~2026-11-28 | backtest 24y: +17.0% / +21.6% CAGR per half, DD 25% / 23%, 60-66% invested; live: 0 trades on day 1 | pending |
| 3 | 2026-09-28 20:50 | DEX: at 3x sell the stake (~1/3) once; the rest rides the current rule | ~2026-10-28 | BABYCALI 2026-09-28: 4.3x peak (+$346 paper) then -95% within ~40 min, sold at -$101 | pending |
| 4 | 2026-09-29 05:40 | DEX: max hold 7 days instead of 14 (runner rule at day 7) | ~2026-10-20 | DEX frozen: $8 cash, 4 coins locked up to 12 more days; consolidated study resampled 7d > 14d both halves | pending |
| - | 2026-09-29 ~14:00 | DEX SEASON 2: account restarted at $1,000 (season 1: -$700, archived in data/dex/archive/season1/). Experiments 1, 3, 4 are measured from here | - | season 1 | - |
| 5 | 2026-09-30 21:40 | DEX: no price stop inside the hold (95% trail removed); rug check + 7-day limit + stake-back remain | ~2026-10-14 | 95% trail sold SS at the wick bottom (-$93; +417% after), BABYCALI +30% after | pending |
| 3b | 2026-09-30 23:30 | DEX: take the stake back at 2x (sells ~half) instead of 3x; the rest rides free, no stop | ~2026-10-28 | live: 3 of 3 coins that doubled went on to lose 79-99% (BABYCALI 4.3x -> -$101, SS 2.1x -> -$93, AIRPAD 2.05x -> -$93); with this rule each ends about break-even or better (~+$290 on the DEX). Cost: a legend keeps about half its multiple (PNUT 30x -> ~16x); the floor study's half-at-2x variant was mixed by half | UNDONE 2026-10-01: 3x kept more than 2x in both studies below |
| 6 | 2026-10-01 04:30 | DEX entry: buy a +10% hour only if the coin is already up >= +50% over 6h (was: any 6h) | ~2026-10-22 | live season 2: 6 of 6 buys with 6h < +50% are down (TIBBIR, ASTEROID, FARTCOIN, ZCAT, SHARTCOIN, MORI); replay of the live scanner log (111 trades, no survivorship): 6h < +50% lost under every exit in both halves (-$6 per $73 bet), 6h >= +50% +$7 per $38; 205-pool backtest: wins both halves and resampled, maxDD -25% -> -18% | pending |
| 7 | 2026-10-01 21:45 | DEX: a coin that passes every check but finds no cash / slot replaces the weakest holding that is >= 24h old and below its buy price (one swap at a time; never a runner) | ~2026-10-22 | DEX fully invested since 08:41 ($2 cash): KURUMI / ELON passed and could not be bought while 5 old-rule coins sat at 0.74-0.98x; live replay: old-rule coins flat/down after 24h went on -11% mean (n 64), fresh 6h >= +50% entries +24..44% | pending |
| 8 | 2026-10-02 05:45 | DEX entry: no buy after a single hour of +100% or more | ~2026-10-23 | night of 10-01: SACC (1h +266%) 0.09x, AGENCY (1h +1265%) 0.46x, BANDIT -92% in 90 min; live replay 1h >= +100% (n 18): 72% lost half+, sum -5.8 per $1; backtest: even older half, better newer | pending |
| 9 | 2026-10-03 21:45 | DEX: 20 coins x ~5% (was 10 x 10%) | ~2026-10-24 | DEX $340 (-66% season 2); live: 10 of 10 buys in $100-135k pools lost (5 rugged, -$508). Replay (80 current-rule trades): profit = top 4 trades only; 5% keeps ~85% of the growth, halves the loss when no runner comes | pending |
| 10 | 2026-10-06 00:30 | DEX: data-only re-screen flags (holders / LP data unknown, LP locked %) no longer sell a held coin; contract flags, honeypots and the liquidity-pull check still do | ~2026-10-20 | season 2 (27 sales): holding every sold coin 7 days beat the actual sales by +$22 per $1 bet (live -11.95 vs hold +10.13); AGENTCAT sold 1.84x -> 19.9x, AGENCY 0.59x -> 16.2x; without those two holding still +3.5 better; the rugged ones were already -70..-90% when flagged | live 10-07: -$46 vs the old rule (HIGGS: 9 flags in a row, rugged from 1.4x; old rule sold ~even at flag #2); 6 other flagged coins no difference; pending; 11-27: XTO -$25 (142 LP-0% flags, then pulled) -> EXPERIMENT 20 carves "LP locked 0%" x2 under 1.5x out of this rule; the rest of experiment 10 stays |
| 11 | 2026-10-06 14:00 | DEX: a coin at 3x of its first buy price (confirmed on 2 readings) gets ONE add-on of 10% of the account; the 3x 'sell a third' is off | ~2026-10-27 | owner: "20x off 500 bucks". Scanner replay (current entry rule): 16 coins that hit 3x went on +112% mean / +95% median after it, 10 of 16 doubled again (after 2x: median -49%; after 5x: +39% median, 2 of 12 doubled). Earlier studies: never selling early beat the 3x sell in both data sets | STOPPED 10-12 (before its judge date): 3 live add-ons (SWORDINU 3.0x, CLAUS 3.1x, CLAUDIA 3.2x) all bought near the top and went to ~0: -$306 |
| 12 | 2026-10-11 | DEX: buy SURVIVORS instead of fresh pumps - pools 2-6 days old, $250k+ liquidity grown 20%+ in 24h, price up on the day and within 30% of its high (dex.survivor_trigger) | ~2026-10-31 | 10-10 post-mortem: 67 live momentum buys -41%, a third lost 80%+; replay of the survivor rule: n 19, median +23%, 53% winners, 3 dumped; no 5x seen yet | 11-01: survivor buys live n 4 (DOPE, DACITY re-buy, DOAS, DESSA) -45% of cost, one 3.25x (DESSA) - too few to judge; it stays the only entry (judge again ~12-01). **12-01: FAILED - buying STOPPED.** Live n 9 (all seasons): 2 winners (DESSA 3.25x +$17, RAMBO +$6), 6 losers (SI276 -$35, DOPE -$50, COGE -$17, XTO rug -$25, DACITY re-buy -96%, DOAS rug), PUMPCHAN open at ~0.5x; replay n 100 -23% per $1 (-21 / -25), 4 doubled, 31 lost 80%+. DEX is WATCH-ONLY from 12-01 (config entry "shadow": True): would-be buys logged to data/dex/shadow_buys.csv, no money spent. Judge the log ~2027-01-15. |
| 13 | 2026-10-14 ~08:30 | STOCKS: second official account "breakout52" next to rsi2 (official stocks = the average of the two, each a $500-size account; breakout52 started at the official balance of the day, $509.63, so the official number and its chart did not jump): 52-week-high breakouts, top 5, on the 84 high-beta names (config.STOCK_HIBETA): buy a close at a new 252-day high while SPY is above its 200-day average, best 6-month return first, 1/5 of the account each; sell a close below the 50-day average or 20% below the highest close since the buy. Owner OK 10-14. | ~2027-01-14 (vs rsi2 and hold QQQ / SPY) | moonshot2_study (results/moonshot2_study.txt, 2011-2026, fixed rules, signals at the close / fills next open, 0.10%/side): +44.8%/yr, both halves (+34.9% / +58.4%), max DD 48%, 46% winners, ~24 trades/yr; without the 10 hindsight winners +38.2% (+18.0% / +59.9%); 3x costs +42.3%; never lost half in any 6-month window (worst $546 of $1,000; median $1,207). rsi2 live: +1.9% since 09-28. | pending |
| 14 | 2026-10-18 | DEX: entry mode "both" - buy a coin if EITHER the survivor rule OR the old momentum rule fires (warm-up allowed); bets cut to 2.5% (tier A) / 3% (B, C) of the account, up to 40 coins at once (was 5% / 6.25%, 20). Owner 10-18: "we're not doing shit ... play money ... go to the moon" - more, smaller lottery tickets instead of ~$950 sitting idle. | ~2026-11-01 (vs season-5 start and vs survivor-only) | survivor-only: ~1 buy in 6 days; momentum alone lost 41% over 67 buys (10-10 post-mortem) - this is a deliberate risk-on test at small size; every scam check still runs | STOPPED 11-01: 29 fresh-pump buys -45% (Ethereum -27%, Solana -70%); same as the 10-10 post-mortem (-41%). Entry back to survivor-only. |
| 15 | 2026-10-19 | DEX exit: at 5x sell 80%, the last 20% rides with no clock (config exit tp1 (4.0, 0.8); was: no take-profit, 7-day hold, 2x+ rides a 40% trail) | ~2026-11-01 (with exp 14) | dex_lottery_study (156 scanner pools meeting the fresh-pump entry, 3 weeks): 13% touched 5x in 7d, 4% 10x, none 25x; hold 7d -44.7%/\$1 (halves -56 / -33), 80% at 5x -9.9% (-14.9 / -4.8), all at 5x -1.1% (-4.6 / +2.4). 20% kept for the moon goal. | KEPT 11-01: banked DACITY +$67 (5.1x) and its moonbag +$7; no case where it hurt. |
| 16 | 2026-10-19 | DEX: the fresh-pump (momentum) rule skips pump.fun launches (Solana addresses ending "pump"; config entry skip_pump). Survivor rule unchanged. | ~2026-11-01 (with 14 / 15) | dex_lottery_study entry splits (n 157, live exit): pump.fun n 47, 60% rugged, -49.6% per $1 (-53.5 / -45.8); not pump.fun n 110, 25% rugged, +6.1% (+1.2 / +11.0). Live seasons 1-5: Solana pump.fun 39 trades -54% of cost (the worst bucket). Also seen, not acted on yet: Solana non-pump -42.6% (n 45, both halves negative) vs Base +118% (n 24) / Ethereum -6% (n 41). | MOOT 11-01 (fresh-pump entry off); pump.fun skip stays in config for any future fresh-pump rule. |
| 17 | 2026-10-20 | DEX exit: once a coin has reached 3x, sell all on a 40% drop from its high (config exit trail_steps [(3.0, 0.40)]); 80% at 5x stays | ~2026-11-01 (with 14-16) | STARTUPSI 3.15x -> 0.09x. dex_lottery_study re-run (3.5 weeks; fills at the lower of 2 snapshots): non-pump.fun fresh pumps n 110 +12.6% vs +6.4% per $1 (halves +0.9 / +24.2 vs +1.2 / +11.7); all 157 -0.9% vs -10.8% (-11.9 / +10.0 vs -14.9 / -6.8). The 10-08 study (10 days) failed the older half; now even/better in both. | KEPT 11-01: JPMD +$25 (4.4x -> 2.3x), ZERO +$16 (3.2x -> 1.9x). Re-test 11-01 on 243 pools: arm 2x -14.4% vs 3x -14.5% per $1 (halves -1.4/-27.2 vs -3.3/-25.6) - no reason to move it to 2x. |
| 18 | 2026-10-20 | DEX: the fresh-pump rule skips ALL Solana coins (config entry fresh_skip_chains); fresh pumps only on Base / Ethereum; survivors on every chain | ~2026-11-01 (with 14-17) | dex_lottery_study with the live exit (80% at 5x, 3x/40% trail): Solana non-pump.fun n 45 -32.0% per $1 (-43.4 / -16.4), Base n 24 +118.7% (+150 / +100), Ethereum n 41 -1.1% (-8.6 / +6.0). Live seasons 1-5 Solana non-pump 10 trades -17%; exp 14 Solana buys YOKAI 0.64x, NPC 0.87x, DARK 0.83x. Buy rate will drop - watch it. | MOOT 11-01: Base/Ethereum-only fresh pumps -43% live (n 18); the 243-pool re-run shows Eth/Base turning negative in the newer half (-8%). Fresh-pump entry off. |
| 19 | 2026-11-17 | STOCKS: the proposal "replace rsi2 in the official account with TQQQ-above-its-200-day-average" was STUDIED AND NOT ADOPTED - the official account stays rsi2 + breakout52. The rule runs as a TEST account only, "tqqq200" (stock_strategies.TrendHold, config.TREND_HOLD: once a trading day on completed closes - TQQQ closing above its own 200-day average = all in, not above = all cash; no stops; a data gap never trades). DEX season 6: no rule change (survivor entry only + the sell rules; nothing in the 11-17 entry grid survives live evidence). | ~2027-02-17 (tqqq200 vs rsi2, breakout52, hold QQQ / SPY since 11-17; with exp 13 on 2027-01-14) | stock_tqqq_study (results/stock_tqqq_study.txt; signal at the close, fill next open, 0.05%/side): real TQQQ 2011-2026 +30.8%/yr (halves +24.7 / +37.1, max DD 48%) - but its 150 / 250-day neighbours +17.1% / +27.5% (DD 62%), and on a 3x Nasdaq fund rebuilt from QQQ back to 2000 (rebuild matches the real TQQQ: +39.7 vs +39.4%/yr) the rule made -8.1%/yr with an 80% drawdown in 2000-2010 (-68% in 2000), full 2000-2026 +15.7%/yr (neighbours +7.8 / +9.7, QQQ-signal +7.9, 2x +12.7; hold QQQ +7.6). Bar written before the run (2000-2010: no loss, beat QQQ, DD under 65%, neighbours agree): 2 of 3 FAIL, neighbours FAIL. rsi2 for comparison: 2002-2026 +22.3% / +25.2% per half, DD 25% (+13.0 / +8.6 without the hindsight names), 2008 included. Live 11-17: rsi2 $456 (-8.7% since 09-28), breakout52 $468 (-8.1% since 10-14), official $462, hold SPY $483; TQQQ is BELOW its 200-day average today (the test account starts in cash). | pending |
| 20 | 2026-11-27 | DEX: the one exception to experiment 10 - RugCheck "LP locked 0%" on 2 re-screens in a row sells a held Solana coin that is under 1.5x its buy price; a coin at 1.5x+ keeps riding and is sold when a later flag finds it back under 1.5x (config lp0_flag_exit {"flags": 2, "below_x": 1.5}; None = off). Other data-only flags still never sell (experiment 10); contract flags, honeypots, the liquidity-pull check unchanged. Scam protection tightened, nothing loosened. | ~2026-12-25 (every sale by this rule vs the coin's price 7 days later; with experiments 10 / 12) | XTO 11-23: 142 "LP locked 0%" flags from the day it was bought, 1.45x -> 0.49x -> pool pulled, -$25 (-100%). dex_lpflag_study (results/dex_lpflag_study.txt; 48 coins of all seasons that carried the flag while held, prices from the wallet-trade log + snapshots, later paths walked with today's sell rules): never selling -$1,790; this rule -$1,034 = +$755 (older half +$622, newer +$133; per $1 bet +0.19 / +0.09). Cost: MEMEAGENCY -$54, ANTFUN -$22, OMNI -$19, RAMBO -$11, HELL -$10 (they recovered after the flag); AGENTCAT (flagged at 1.85x) is kept. Plain "sell at flag #2" +$824 but sells AGENTCAT (-$77) and is only +0.01 per $1 in the older half. | pending |
Queue (one or two per area at a time): entry filters (younger coins at small size, LP-lock 50-95%, buy/sell ratio),
exits (7-day hold, half off at 2x), stocks dip rules, smart-money signal (after ~4 weeks of wallet_trades).

### NEXT - live wallet tracker (smart money, forward test; no engine change)
IN PROGRESS: tracker live since 2026-09-28 (first data commit 09:27 UTC); re-run smartmoney_study.py on wallet_trades after
~4 weeks; adopt only if known-good wallets raise the runner rate in both halves with >= 20 firings each.
HOW: tools/wallet_tracker.py (tests wallet_tracker_test.py), own workflow wallet_tracker.yml at :17/:47 every hour, 8-min
budget, commits ONLY data/dex/wallet_trades*.csv.gz + data/dex/wallet_tracker_state.json (engine never restarted). Each run
polls <= 25 pools screened (any verdict) in the last 48h or held (held x4, PASS < 12h x2, stalest first), GeckoTerminal
/pools/{pool}/trades, >= 3 s between calls (x1.5 after each 429, max 8 s; 20/40/60 s backoff; stop after 12 x 429).
Columns time, chain, pool, token, sym, side, wallet (tx_from_address), usd, price, tx (20-char prefix; first run full).
Trades < $10 not logged (from run 2). One gzip member appended per run; file renamed wallet_trades_<date>.csv.gz at
40 MB -> read data/dex/wallet_trades*.csv.gz. Dedupe: per-pool high-water mark + capped seen-id hashes.
First run (09:25 UTC, 2.1 s gap): 25 selected, 15 polled, 23 calls, 8 x 429 (run stopped at the 429 cap), 4,500 trades
(300 = GT cap on every pool, back to 09-27 13:55), 1,767 wallets, 366 KB. Busy pools (BABYCALI ~2,100/30 min, CATE, ANTFUN)
exceed 300 trades per poll interval, so their log has gaps - fine for "who bought early", note it in the study.
Run 2 (09:31 UTC, new pacing): 25/25 polled, 30 calls, 5 x 429 (all retried ok; gap widened to 8 s), 7,113 new trades,
4,656 logged >= $10 (~42 B/row gz, ~4-9 MB/day expected).
For the study: label pools from snapshots / outcomes (>= 2x within 14 days vs <= 0); walk-forward reputation, bot filter,
older/newer halves. Optional: Base history via mainnet.base.org getLogs; free Blockscout / Helius keys - owner decision.

### DONE 2026-09-27 - "goplus unreachable" on 0xb2000... Base tokens (BASECAT, NVDAc, AAPLc, METAC, BLUECHIP)
Probe (results/probe_goplus.txt + git history): GoPlus DID answer - HTTP 200, code 3, message "OK", a result with only
14-15 fields (name, supply, holders, lp_holders, dex, is_open_source, "" taxes, "" owner) and NO is_honeypot / mint /
owner / proxy fields. dex.py required code == "1", so it read "unreachable" forever. These tokens have runtime code
"0xef" (eth_getCode; not a normal CREATE-deployed contract), no creator on Blockscout, and their creation tx names
system address 0xb20f000000000000000000000000000000000000 (a chain-level token factory); NVDAc is "NVIDIA (Coinbase
Tokenized Stock)" minted by an issuer create(token,to,amount,mintId), with RoleGranted events. honeypot.is: isHoneypot
true, "execution reverted: STF", sellTax 100, 96% of holders' simulated sells fail (BASECAT 1287/1334) - its simulator
can't sell them (DexScreener shows real sells), but nothing confirms they are safe either.
FIX: code 1/2/3 accepted; a missing GoPlus field is "unknown", never "0": sell-simulation fields defer to honeypot.is,
missing mint / owner / pause / blacklist / proxy fields reject (screen still runs honeypot.is for the full reason list).
Open: a source for contract powers of 0xef native tokens (none free found yet); watch rejected_followup for them.

### DONE 2026-09-27 13:30 - Rug exit fired on a price dump (GENO), fixed (02a2935)
$ liquidity of a constant-product pool ~ sqrt(price): a -77.5% dump reads as -53% liquidity. GENO was sold as a rug at the
wick bottom (-$167); the pool was back at $100k near entry 34 min later. Rug now = liquidity <= 50% of liq0*sqrt(min(1,p/p0)).
Same flaw remains in the rejected-coin follow-up rug metric (and a missing pair = $0) - fix before using its rug rates.

### QUEUED - LP lock < 95% rejects on Solana (missed AQUA +86%, CALI +71%, JACK +66%, FONE +52% on 2026-09-27)
Interim: 24 coins rejected only on LP-lock/holder data; PAID +290%, FONE +130%. Wait for 7-day follow-ups (from ~10-03),
with the fixed rug metric, then compare ran-up vs rugged by lock % and liquidity.

### DONE 2026-09-27 16:30 - Profit floor below 2x (TEXTIT: +104% in 2h -> +6%, -24% low): NO CHANGE, keep the live exit
Q: should a coin up big early get a floor, so a TEXTIT round trip can't happen? METHOD: dex_floor_study.py (890211d,
results adcefb8, results/dex_floor_study.txt; hourly dump results/dex_floor_hourly.json.gz, re-run with --from-dump):
dex_runner_study's pool selection (349 pools, 2026-07-07..09-27, hourly GeckoTerminal) through the engine's entry (1h
>= +10%, age >= 6h, liq/vol24 >= $100k; 1 trade per pool at a time, 1-day cooldown), 0.3% fee + 1% slip + impact per
side, rugs -95%, 5-slot compounding account, halves split at the median entry (Sep 1); + dex_legends_study's coins
(PNUT/AKITA hourly, others cached daily bars) with the live entry and a "caught early" entry (first +10% bar).
RESULT (monthly full / older / newer, maxDD, 2x-rate, avg winner; legends lost = < 80% of the live multiple where live >= 5x):
  current (14d hold, no stop, >=2x at day 14 -> 40% trail)  +44.0% / -2.9% / +275.8%  -46%  12%  +179%  -
  a) peak +50% -> floor break-even                          +24.0% / -12.2% / -37.6%  -38%   8%  +121%  none
  b) peak +75% -> floor +25%                                +10.4% / -15.4% / +60.9%  -37%   7%   +76%  none
  c) peak +100% -> 40% trail from peak                      +58.0% / -14.4% / +464.9% -40%   9%   +81%  PEPE 110x->31x, POPCAT, BRETT, PNUT 30x->1.9x
  d) peak +100% -> floor +50%, 3x -> 50% trail              +44.5% / +15.9% / +194.0% -37%   7%   +75%  PEPE, BONK, POPCAT, BRETT, PNUT 30x->1.6x
  e) half at +100%, rest current rule (moon bag)            +28.7% / -4.7% / +173.8%  -47%  12%  +110%  all big ones halved (PNUT 15.9x)
  e') same via dex.py tp1 (no clock, break-even stop)       -2.1% / -19.3% / +73.7%   -52%  10%   +92%  BONK, BRETT, FARTCOIN, PNUT
Floors a/b catch the TEXTIT shape (a: most trades that peak +50% then exit at break-even; b: 25/206 still lose vs
52/163 live) but cut the big winners' tails: avg winner +179% -> +76..121% and 2x-rate 12% -> 7-8%, so they lose in
both halves. c/d each win one half but lose the other and cut PNUT/PEPE-style runners early (the runner trail needs
the 14-day clock to let the early +100% shakeouts pass). An offline cross-check on dex_filter_study's pools (199,
dex_filter_pools.json.gz) gave the same ranking. DECISION: no variant beats the current rule in BOTH halves while
keeping the legends -> config.DEX["exit"] unchanged. TEXTIT-style give-backs are the price of riding the 30-90x runners.

### QUEUED (owner, 2026-09-27) - bigger bets on proven runners, account brake, big-win playbook
1. Pyramiding: add to a held coin once proven (>=14d old, >=2x, big liquidity/holders, or listed on a major
   exchange) with a trail protecting it; does it beat no-add without Luna-style wipeouts?
2. Account-level brake: stop new buys / tighten exits after a 20-25% drawdown from the account high - test levels.
3. Big-win playbook: take the stake back at 2x, moon bag on the 40% trail, bank chunks at milestones; tax set-aside.

### DONE 2026-09-28 05:40 - REVERTED the "data flags never sell a held coin" change (8a6b3cb, 2026-09-27 19:20)
It was decided on 6 exits (5 of 6 worth more after the sale). 10 hours later the after-sale prices flipped:
HOLDOWEEN qYCU -100% after we sold (holding: -$148), ARENA ("missing metadata") -99% (-$101), 7 -59% (-$62);
winners missed: SDOG +$49, ANTFUN +$30, HOLDOWEEN Bxft +$4. Data-flag exits saved about $230 net. Lesson: re-screen
data flags DO carry rug information on Solana pump pools; and after-sale grades need days, not hours - never change a
scam rule on < 24h of after-sale data. Back to: contract flags / "missing metadata" exit at once, data flags on 2 strikes.

### (older) Re-screen "safety data" exits: are they selling good coins? (2026-09-27)
All 4 DEX sales so far were emergency exits on re-screen DATA flags (holders/LP holders unknown, RugCheck
"lp locked 0%"), none on a real rug. tools/sold_followup.py after them: ANTFUN -1% (good sell), SDOG +37%
(high +71%, too early, ~$32 missed), HOLDOWEEN qYCU +2%, HOLDOWEEN Bxft -6% (good sell). Net: holding would
have been +$30. Coins that PASSED the entry screen later fail the same data checks - likely flaky Solana
LP/holder data on pump.fun pools, not new danger. 4 trades is too few to loosen scam protection: keep
collecting; test = replay every re-screen data-flag exit in outcomes.csv vs later snapshots; if data-flag
exits keep losing vs holding while zero turn into rugs, require a real change (liquidity drop, mint/freeze,
owner) before an emergency exit instead of "data unknown".

### DONE 2026-09-27 22:30 - Is the live DEX strategy profitable at all? Reconciled: yes in simulation, but thin and lumpy - NO CHANGE
Q: the SAME live entry/exit gave runner +101%/mo, floor +44% (-3% / +276%), filter +16.6% (-14.9% / -0.6%), age -26.3% / -0.1%.
Which is right? METHOD: dex_consolidated_study.py (offline, results/dex_consolidated_study.txt): union of the cached hourly grids
(floor dump 183 + filter dump 205 -> 205 pools; the floor pools are a subset with identical grids; the runner study keeps no price
paths, only labels, so it can't be replayed), window 2026-07-07..09-27, 3,464 signal hours. Live rules: 1h >= +10%, age >= 6h,
liq >= max($100k, 50 x tier-A stake), vol24 >= $100k (buys > 1.2 x sells NOT replayable); config.DEX["exit"] via
dex_floor_study.simulate (14d, no stop, >= 2x at day 14 -> 40% trail, rugs -95%, 0.3% + 1% + impact per side). Account like
dex.py: $1,000, 5 slots, 20% (25% for age >= 7d / liq >= $1M / vol24 >= $1M), <= 0.5% of pool liquidity, one per pool and symbol,
1-day cooldown; a skipped signal does NOT lock the pool. Halves split at the median entry (Sep 3; older 1.9 months, newer 0.8).
300 resampled accounts dropping 30% of signals by coin-day (a pump's hours together) and by single hour.
RESULT (monthly; resampled = median [p10..p90], coin-day unit):
  variant          actual older / newer   maxDD | resampled older          | resampled newer
  14d, 5 slots LIVE   +56.2% / +577.7%    -49%  | +42.6% [-10.4..+128.3]   | +372.5% [+102.3..+1024.0]
  7d,  5 slots       +516.2% /  +53.1%    -43%  | +301.8% [+57.2..+561.5]  | +1106.1% [+60.7..+2517.9]
  10d, 5 slots         -4.4% /  +65.8%    -54%  | +60.3% [-4.4..+188.6]    | +188.6% [+27.6..+1069.5]
  14d, 8 slots        +32.3% / +612.7%    -33%  | +57.8% [+13.1..+118.9]   | +428.3% [+146.6..+689.0]
  14d, 10 slots       +81.1% / +522.3%    -20%  | +66.1% [+30.7..+153.1]   | +332.1% [+119.2..+515.5]
Per trade (14d, pool-sequential, n 366): mean +57.9%, median -7.4%, 2x-rate 13%, <= -70% 5%, rug 2% (older +84.6% / newer +31.2%
mean). 7d: mean +50.5%, 2x 9%; 10d: +58.1%, 2x 10%. The edge is a fat tail: the typical trade loses ~7-11%, 1 in 8 doubles.
WHY THE STUDIES DISAGREED: (1) account model - the earlier studies pre-lock each pool for 14 days at its first signal even when the
account skipped it; the live bot doesn't. On the same 205 pools the pool-locked list gives -14.8% / -5.8% (5 slots; resampled
median +3.4% / +72.8%) vs +56.2% / +577.7% event-driven; 15 of 24 older and 9 of 10 newer live-account trades are re-entries the
pool-locked list never has (re-entry signals have the same mean, +58%, so it is luck of timing, not a bias). (2) slots: filter and
runner used 4 slots (dex_exit_study default), floor/age 5: same list -6.1%/+58.9% at 4 vs -13.5%/+37.2% at 5. (3) pool sets and
windows: runner's +101% was its 09-26 run (346 pools, older exit); its 09-27 re-run said -3.6%. (4) one trade decides a half: with
~30 trades in 2.7 months, SEND +1,231% is $3,189 of the newer half's $3,618 gain (without it +122%/mo); moving the split by +3 days
turns the newer half from +578% to -36%. Even the studies themselves don't reproduce: dex_floor_study --from-dump now gives
+25.7% / -13.5% / +37.2% (was +44% / -2.9% / +276% on the live fetch), dex_filter_study --offline +18.5% / -22.1% / -33.8%.
DECISION: the median resampled month of the live rules IS positive in both halves (+42.6% older, +372.5% newer; hour-unit +55.5% /
+694.7%), so no rethink is forced - but it is thin in the older half (p10 -10%, pool-locked median +3%), rests on 1-2 big winners
per month, survivorship inflates it (early rugs missing, rug rate 2% is a floor), and the newer half is only 0.8 months. No hold /
slot variant is better in both halves AND in the actual account (7d wins the medians but loses the actual newer half, 10d is worse
than both 7d and 14d = path noise; 8/10 slots cut drawdown -49% -> -33%/-20% but lose the newer-half median) -> config unchanged.
Re-run when the snapshot logs (buys/sells) and ~2 more months exist; watch 10 slots (lower drawdown) and 7d (more turnover).

### NEXT - Second DEX entry: "dip + bounce" (owner asked 2026-09-27: buy the drop points?)
Quick label check on results/dex_runner_points.csv.gz (liq >= $100k, age >= 6h): current entry (1h >= +10%) n=251:
2x/7d 53%, 5x 24%, rug 2.0%, median worst-drop after entry -54%. "Dip + bounce" (>= 30% below 7d high AND 1h >= +5%)
n=170: 2x 52%, 5x 26%, rug 3.5%, median worst-drop -41% (older/newer halves 57%/51%). Pure dips without a bounce:
2x ~30% (worse). TODO: run both entries (alone and combined, 5 slots) through the live exit with costs in
dex_runner_study.py's trading section (walk-forward, both halves); add "dip + bounce" as a SECOND trigger in
dex._try_entry only if the combined account beats the current one. Also check live: typical coin drops 45-66%
within 7 days of our entry (bigger 1h jump = deeper drop, more 5x, more rugs).


### NEXT - Listings on the DEX, then drop the crypto category (owner, 2026-09-26)
Owner: "the DEX has all the coins - eliminate the crypto category." The only proven Crypto.com edge is the listing
hunter ($200). Test: when Binance / Upbit / Coinbase / Crypto.com / OKX announce a listing (data/listing_events.csv
+ listings_study.py history), was the token already trading on a DEX (GeckoTerminal / DexScreener), and what did
buying it THERE at the announcement (DEX costs 0.3% + 1% + impact) make vs buying on Crypto.com at listing? If the
DEX version is as good or better: move the listing reactor's buys to dex.py (same scam screen), fold the crypto $200
into the DEX account (config.ACCOUNT_BASE, one-time move like rebalance_accounts), and drop the crypto card - owner
wants DEX + Stocks only.


### #1 PRIORITY - How to find the DEX coins that run 100%-1000%+ every day (owner, 2026-09-26)
"If we master finding these coins on the DEX, that is the jackpot." Build a study (GitHub workflow, like
dex_exit_study.py) on thousands of Solana / Base / Ethereum pools from GeckoTerminal + DexScreener:
- Label every pool by what it did next: ran 2x / 5x / 10x+ within 1-7 days, went nowhere, or rugged.
- Features visible BEFORE the run, at 5m / 15m / 1h resolution: pool age, pump.fun graduation (address
  ends in "pump", LP auto-burned), liquidity and its growth, volume / liquidity, buys vs sells and unique
  buyers growth, holder count growth, price trend (1h / 6h / 24h), market cap, DexScreener boosts and
  trending rank, GeckoTerminal trending, CoinGecko trending, social mentions (dex_watch), time of day.
- Find which features separate the runners from the duds and the rugs; build a simple score, check it
  walk-forward (fit on older months, test on newer), and measure trades/day, win rate, profit/month
  after costs with the live exit (14-day hold, runner rules).
- Wire the winning score into dex.py discovery / entry (more candidates, earlier, fewer duds) and report
  to the owner in plain words: how many runners/day it would have caught and what it would have made.
Real misses to learn from: PAID (solana, +247% after a data-gap rejection), ELON (+68%).
Follow-up: SMART-MONEY WALLETS - find wallets that repeatedly bought early into pools that later ran 5x+
(from on-chain trade history of past runners), then test "buy when N smart wallets buy" walk-forward.
Check free data sources reachable from the GitHub runner (GeckoTerminal trades endpoint, Solana RPC,
DexScreener) before building it.


### Runner exits (asked by the owner 2026-09-26)
Goal: never lose a big gain, and never sell a coin that is on its way to 100x. These pull in
opposite directions, so settle it with data (listings_study.py histories, plus dex_exit_study for DEX):

1. **Break-even floor.** Once a coin is up 50% (config.MOON "ride"), never sell below entry.
   Does it beat the current rule (50% trail from the high only)?
2. **Wider trail for the biggest winners.** For example 50% until 5x, then 60% (a 100x coin often
   has 50-70% pullbacks on the way up). Does it catch more of the giant runs without losing more elsewhere?
3. Score each option on: average profit per trade, the share of the top-3 trades we captured,
   and how many runners that went on to 10x+ were sold before 3x.

Switch config.MOON or EARLY_MOVER only if the walk-forward (unseen months) result is better.
Report the answer to the owner in plain words.

### Meme coins in the rotation (asked by the owner 2026-09-26)
The official rotation (breakout10) only picks from config.UNIVERSE (16 large coins). Test adding the
Crypto.com meme coins (PEPE, BONK, WIF, FLOKI, SHIB, DOGE already in, etc.) to its universe with the lab's
walk-forward: more profit on unseen months with an acceptable drawdown? Also compare a separate
meme-only rotation. Switch only if it wins out-of-sample; report in plain words.

### Anatomy of the top gainers (asked by the owner 2026-09-26) - HIGH PRIORITY
Goal: get in BEFORE the spikes (meme coins, top daily gainers). Take the biggest one-day gainers on
Crypto.com (and top DEX meme runs from GeckoTerminal) over the last ~18 months. For each, measure what
was visible 1h / 6h / 24h / 72h BEFORE the move: volume vs normal (quiet accumulation), price drift,
open interest, listing notices on other exchanges, CoinGecko trending, DEX pool age / buyers / liquidity.
Then check the same signals on random non-pumping coins (false alarms). Output: which early signs
actually came first, how often they fired without a pump, and whether trading them makes money after
costs (walk-forward). Wire the winners into the scanner / footprint / social signals. Report in plain words.
Note: X/Twitter (Elon) needs a paid API and bots react in seconds - study how long tweet-driven pumps
lasted historically before deciding it's worth paying for.

### One coin vs two in the rotation (asked by the owner 2026-09-26)
Owner wants bigger gains: test the breakout10 rotation (and the ens_donchian family) with top_n=1 vs 2
(tournament only tried 2 and 5). Walk-forward, after costs: profit per month, max drawdown, worst month.
Switch to 1 only if it wins on unseen months with a drawdown the owner can live with; report plainly.
Do NOT concentrate the listing hunter (lumpy edge: top 3 of 91 listings = 94% of profit).

## 2026-11-28 - DEX survivor entry: cap the entry hour's jump / require buyers >= sellers? (results/dex_survivor_cap_study.txt, dex_survivor_cap_study.py) -> NO CHANGE
Q (after COGE 1h +84% -> -$17 and PUMPCHAN 1h +83%, buys/sells 216/395, 0.58x 23 minutes after the buy): should the
survivor rule refuse a buy when the entry hour has jumped too much and / or sellers outnumber buyers?
LIVE: 7 survivor buys with a known entry hour - the two +83/84% hours both fell at once, but the calm hours lost too
(SI276 +1% -$35, DOPE -9% / -6% -$50, XTO +3% -$25 rug; RAMBO +1% +$6). Too few to act on.
DATA: scanner log 09-26..11-28 (13,258 pools), the survivor rule as in config, first hour a pool meets it, 3+ days of
follow-up: 100 entries. Exit and glitch fixes from the 11-17 grid (80% at 5x, 3x then -40%, 7 days, liquidity pull =
lost, 1e6x prints dropped, a pool the scanner dropped = lost). No scam screen and no LP-flag exit in the replay (no
RugCheck data in the log) - same for every variant. A variant buys the first hour that meets the rule AND the filter
(a blocked coin can still be bought a later hour, as the engine would). Halves split 10-24 (50 / 50).
RESULT per $1 (older / newer half); CURRENT -0.231 (-0.214 / -0.248), 31 of 100 lost 80%+, 4 doubled:
- 1h cap +25% -0.235 (-0.233 / -0.237); +40% -0.248 (-0.257 / -0.239); +60% -0.255 (-0.269 / -0.240); +100% -0.255.
  Every cap is worse in the older half. The coins it blocks mostly get bought an hour or more later at a worse price
  (PRIME +3.18 -> 0.00), and the 1h > +60% bucket itself is not the bad one: n 6, -0.105 (+0.52 / -0.74).
- 6h cap +50% -0.192 (-0.222 / -0.162); +100% -0.209 (-0.256 / -0.159); +200% -0.217: better in the newer half only;
  costs PRIME (+3.18, skipped). Buckets are not ordered (6h +50..100% -0.61, 6h > +100% -0.12).
- buys >= sells -0.224 (-0.221 / -0.227): fails the older half. buys >= 0.8x sells: worse. 24h buys >= sells: worse.
- buys >= 1.2x sells -0.213 (-0.188 / -0.240), n 91: the only variant ahead in both halves - by 0.02 per $1, 9 coins
  never bought and 19 bought later, every winner bought at a worse price (FLOAT +4.49 -> +4.36, DESSA +1.02 -> +0.53,
  CLAUS, CRAWLER). Its neighbours (1.0x, 0.8x) fail and the buckets run the wrong way (buys >= 1.5x sells is the WORST
  bucket: n 57, -0.261, -0.104 / -0.360; 1-1.5x -0.119). Chance level for 17 variants - not a clear win.
- combos (1h cap + ratio, 1h cap + 6h cap): none beats current in both halves. "Block only 1h > +60% with sellers
  ahead" (the PUMPCHAN shape) touches 1 entry of 100.
DECISION: no engine change, no experiment row. Hot entry hours and seller-heavy hours are not where the survivor rule
loses in the replay (the worst buckets are 1h <= 0: -0.45 and 6h <= 0: -0.52, n 22 / 15 - not tested as a filter here,
a candidate for the ~12-01 judge of experiment 12 with more data). This agrees with 10-13 (lopsided buys are not a rug
sign). The replay of the rule as a whole is -23% per $1 with no scam screen; the live screen and the experiment-20
exit are the protection. Nothing loosened. Re-run when the log has ~150+ survivor entries or live big-spike buys reach
n 8+.

## 2026-11-27 - DEX LP-flag study (results/dex_lpflag_study.txt, dex_lpflag_study.py) -> APPLIED: experiment 20
Q (after XTO, -100%): should a held coin be sold when its re-screen keeps saying "rugcheck lp locked 0% < 95%"?
(Experiment 10 has ignored that flag since 10-06.) Second Q: should the survivor entry skip pump.fun coins?
DATA: all 84 closed DEX positions (seasons 1-6); 48 carried the flag while held and have a price path. Flag times =
run logs (each line stamped with the last "[.. UTC]" header); price at a flag = the coin's own trades from the wallet
tracker + snapshots (median within 30 min, lower of two looks). Two groups: HELD (flag ignored - compare what happened
with selling at the flag) and SOLD (seasons 1-2, the old two-strike rule sold - compare with holding on, the later path
walked with today's sell rules: 80% at 5x, 3x then -40%, 7 days). Halves by buy time (24 / 24, split 10-05).
RESULT (rule minus "never sell on the flag", $; per $1 bet in brackets, older / newer half):
- never sell (current): -$1,790 on $2,840 staked. 38 of 48 lost money, 30 lost 80%+.
- sell at flag #2 (two in a row): +$824 (older +$545 / newer +$279; per $1 +0.01 / +0.27). Sells AGENTCAT at 1.85x (-$77).
- flag #2 only if below the buy price: +$485 (+$368 / +$117; +0.10 / +0.07).
- flag #2 only if below 1.5x: +$766 (+$622 / +$143; +0.19 / +0.11).
- from flag #2 on, sell at the first flag that finds the coin under 1.5x (the live rule): +$755 (+$622 / +$133;
  +0.19 / +0.09). Under 1.0x instead: +$475 (+0.10 / +0.05). Both bars pass, so the result does not hang on 1.5.
- flag #3 variants: weaker, and "#3 only if below entry" fails the newer half per $1.
- cost on the winners (live rule): MEMEAGENCY -$54, ANTFUN -$22, OMNI -$19, RAMBO -$11, HELL -$10; biggest saves
  TEXTIT +$172, HOLDOWEEN +$148, AROS +$108, SDOG +$80, SAAR +$74.
- big runners with this flag: AGENTCAT (flag at 1.85x -> kept by the 1.5x bar; 10x+ after), MEMEAGENCY (flag at 0.96x,
  later 2.4x+ -> sold, the rule's biggest miss). AGENCY's flag was "LP locked 66%", not 0% -> not touched. DACITY, JPMD,
  ZERO (the best live trades) never had the flag.
WHY IT IS SCAM PROTECTION, NOT A STOP: the buy screen already rejects "LP locked 0%"; these coins got in on one flaky
pass (XTO was rejected for it before and after the buy). The rule undoes a buy the screen would refuse today.
LIMITS: season-1 stakes were $100-180, so the older half carries most dollars (per-$1 columns correct for it); HELD-group
prices are estimates from trade prints; the SOLD group's "hold" side is a simulation. Only Solana / RugCheck coins are
in the sample, so the rule is RugCheck-only (EVM "lp locked" flags stay under experiment 10).
PUMP.FUN SURVIVORS -> NO CHANGE: live survivor buys are 6 pump.fun (-$72 of $129: SI276, DOAS, COGE, XTO lost; DESSA,
RAMBO won) and 1 other (DACITY re-buy -$19) - nothing to compare. Scanner replay of the survivor rule (98 pools, no scam
screen, live exit, per $1): pump.fun -0.31 (n 18) older / +0.20 (n 12) newer; Solana not pump.fun -0.28 (7) / +1.74 (3);
Base / Ethereum -0.11 (24) / -0.54 (34). Pump.fun is not worse than the rest in both halves, and skipping it would leave
almost no buys. The new sell rule covers the XTO case instead.

## 2026-09-28 - rsi2 loosen study (results/stock_rsi2_loosen_study.txt) -> APPLIED: rsi2 buys at RSI(2) < 25 (was < 15)
Question (owner: the stocks account made no trade on its first day, wants the money working, "all in"): rsi2 only
buys names with RSI(2) < 15 above their 200-day average. Does a looser entry (20/25/30/35), parking idle cash in SPY
while SPY > its 200-day average, or a 5-day hold (vs 10) beat the live setup?
Method: stock_rsi2_loosen_study.py (workflow stock_rsi2_loosen_study.yml, commit acfdef8, results 94dca1d) on
stock_park_study's machinery (simulate now takes rsi_max / hold; defaults = live, re-run b3f1ba04 unchanged apart from
one more day): 38-name live universe, Yahoo daily 2002-08 .. 2026-09, 0.05%/side, signal at close / fill next open,
3 slots x 1/3, no reserve, exits unchanged; 20 variants fixed in advance; halves 2002-14 / 2014-26 from a flat $500,
each also without the hindsight names (NVDA TSLA PLTR COIN MSTR AMD AVGO META NFLX UBER) and at 3x cost. Rule
(pre-registered): CAGR better than live in all 6 runs and max DD at most 5 points deeper in each; best minimum margin wins.
Result (CAGR / max DD / % invested / trades per yr; older | newer half; full universe):
  rsi<15 hold10 (live)      +17.0% / 25% / 60% / 125 | +21.6% / 23% / 66% / 138
  rsi<20 hold10             +18.8% / 26% / 68% / 143 | +24.7% / 26% / 74% / 156   PASS
  rsi<25 hold10             +22.3% / 25% / 73% / 158 | +25.2% / 25% / 79% / 170   PASS (winner, min margin +0.9%)
  rsi<30 hold10             +24.1% / 25% / 77% / 171 | +24.4% / 28% / 84% / 182   fail: 3x cost newer +10.2% vs +10.8%, DD 41%
  rsi<35 hold10             +23.4% / 24% / 81% / 183 | +22.5% / 27% / 87% / 191   fail: 3x cost newer +7.9%, DD 45%
  rsi<15 hold5              +14.3% / 21% / 58% / 143 | +19.0% / 27% / 64% / 161   fail (worse everywhere; loosened hold5 also fail)
  rsi<15 hold10 +SPY>200d   +15.6% / 29% / 86% / 125 | +20.5% / 29% / 91% / 138   fail (worse in both halves)
  rsi<25 hold10 +SPY>200d   +22.1% / 25% / 89% / 158 | +23.2% / 28% / 93% / 170   fail (-hindsight newer, all 3x cost)
  hold SPY                  +9.0% / 55%                | +13.6% / 34%
rsi<25 in the checks: -hindsight +13.0% vs +10.0% | +8.6% vs +7.3% (DD 17% / 19% vs 17% / 24%); 3x cost +10.0% vs
+7.7% | +11.8% vs +10.8% (DD 33% / 32% vs 33% / 30%). Days holding >= 1 rsi2 name: 88% / 92% vs 79% / 83%.
Parking in SPY raises "invested" to ~90% but costs return in every half once costs or the hindsight names are
taken out (the SPY leg drags when rsi2 is sold out of it at dips). A 5-day hold cuts winners short.
Decision: APPLIED config.RSI2["rsi_max"] = 25 (strategy.RSI2MeanReversion reads it; run_live's "closest to a buy"
line shows the live threshold; test stock_strategies_test.test_rsi2_entry_threshold). No parking, hold stays 10 days.
It will not make the account "all in" (~75-80% invested on average; cash still waits on calm days) but the extra
dips it buys earned more in every test. rsi<20 also passed; 25..30 form a plateau, so 25 is not a lone spike.
Caveat: universe is today's list (hindsight) - absolute returns are a ceiling. Experiments log #2.

## 2026-09-27 - stock parking study (results/stock_park_study.txt) -> parking NOT applied; rsi2 now 3 x 33%, no reserve
Question (owner: "whole base invested at all times"): the official stocks account (rsi2, $500) was ~48% invested. Does
parking the idle cash in SPY or QQQ (sold just enough to fund each rsi2 buy) beat plain rsi2? vs just holding SPY/QQQ?
And does rsi2 with more slots / bigger positions (less idle cash, no parking) do better?
Method: stock_park_study.py (workflow stock_park_study.yml, commits e2cdc41 + 0aa0b67, results 6f59cfb + 8620866):
Yahoo daily bars 2002-08 .. 2026-09 (24 years) for the live universe (38 names), live rsi2 rules (RSI2 < 15 above the
200-day avg, lowest first; exit close > 5-day avg / RSI2 > 70 / 10 calendar days), signal at the close, fill next open,
0.05%/side on every rsi2 AND parking order, $10 min order. Parking: rsi2 exits/entries first (parked ETF sold for the
shortfall), spare cash > 2% parked. No tuned parameters, so the walk-forward is the two halves, each from a flat $500.
Result (CAGR / max drawdown / % invested; older half 2002-14 | newer half 2014-26):
  rsi2 live 5x18% + 10% reserve  +12.2% / 19% / 44%   | +14.9% / 21% / 52%
  rsi2 + park SPY                +10.7% / 52% / 100%  | +17.3% / 31% / 100%   (loses the older half)
  rsi2 + park QQQ                +13.9% / 52% / 100%  | +18.2% / 38% / 100%   (DD > SPY's 34% in the newer half)
  rsi2 + park only if >200d avg  SPY +11.3%/24%, QQQ +12.1%/26% | SPY +14.9%/28%, QQQ +17.0%/31%  (not better both)
  rsi2 10x10% / 8x12.5%          +9.0% / +10.2%       | +12.0% / +13.6%       (more slots = more idle cash, worse)
  rsi2 5x20% no reserve          +13.5% / 21% / 49%   | +16.5% / 23% / 57%    PASS
  rsi2 3x33% no reserve          +17.2% / 25% / 60%   | +21.4% / 23% / 66%    PASS  (Sharpe 1.06 / 1.09 vs 1.04 / 0.98)
  rsi2 2x50% no reserve          +22.3% / 28% / 67%   | +20.5% / 30% / 72%    PASS  (worst month -19%)
  hold SPY                       +9.0% / 55%          | +13.7% / 34%
  hold QQQ                       +13.7% / 53%         | +19.0% / 35%
rsi2 + QQQ parking ~= holding QQQ (same return, same drawdown): the parking leg dominates and rsi2 adds nothing on top.
Parking is also cost-fragile: ~300 parking orders/yr; at 3x costs (0.15%/side) park SPY drops to -1.8% | +2.7%/yr while
rsi2 3x33% stays ahead of live (+7.8% vs +5.4% | +10.7% vs +7.0%). Without the hindsight names (NVDA TSLA PLTR COIN MSTR
AMD AVGO META NFLX UBER) 3x33% still beats live in both halves (+10.0% vs +7.7% | +7.6% vs +6.0%, DD 17% / 24% vs 14% / 18%).
Decision: parking in SPY/QQQ NOT applied (fails the rule: better return in BOTH halves with a drawdown no worse than
holding SPY). APPLIED instead: rsi2 3 slots x 33% with no cash reserve (config.RSI2; engine.step honours a strategy's own
cash_reserve, other strategies keep the 10% reserve). It passed every check; 2x50% is stronger in the older half but
weaker newer and deeper (-19% worst month, 43% DD at 3x costs), so 3 slots is the middle choice. Invested time rises to
~63%; the rest is cash only because no dip qualifies. Existing positions exit normally; new buys wait for < 3 open.
Caveat: today's universe (hindsight); absolute returns are a ceiling. Test stock_strategies_test.test_rsi2_sizing.

## 2026-09-26 - DEX exit study applied
results/dex_exit_study.txt (47-67 real meme pools, Mar-Sep 2026): the old DEX exit (30% trail + take-profit
ladder) lost -6.4%/trade and sold 3/3 later-10x coins early. Robust winner: hold 14 days, no stop
(+85%/trade mean, median -7%, walk-forward rank 1 of 68; paired vs old +91%/trade CI [+6%, +233%]).
Portfolio (4 slots, fast 1h >= +10% entry): +55%/month, both halves positive, max drawdown -37%.
Applied: entry 1h >= +10% with buys > sells; hold 14 days; owner rules added on top (untested, watch them):
a coin >= 2x at day 14 keeps riding on a 50% trail; once a coin hits 3x, a 60% trail from its high.
Rug exits (liquidity pull, failed re-screen) unchanged. Caveats: small sample, profit comes from few big
winners (median trade loses), so expect many small red trades between big ones. Re-run the study monthly.
TODO (owner asked): test the untested owner-rule add-ons on the same dex_exit_study data - protection trail
after 3x at 50% / 60% / 70% / none, trigger at 3x vs 5x, and the day-14 runner trail 40/50/60%. Pick the
most profitable robust one (walk-forward) and update config.DEX["exit"]; report in plain words.
Include a LEGENDS replay (owner): run SHIB 2021, PEPE 2023, BONK, WIF, POPCAT, MOG, FLOKI and famous rugs /
dead memes through the exact live DEX rules (entry at the first 1h +10% day after launch, 14-day hold,
runner trail, protection trail 50/60/70/none). Show where each rule would have sold vs the peak and the later
second leg, and pick by total profit across legends AND duds together, not legends alone.
Also test a CONCENTRATION CAP (owner: "never hit a Luna Classic"): when one position grows past 20/25/33%
of total equity, sell back down to the cap and bank the rest; keep the remainder on the runner rules. Add
LUNA (May 2022), FTT and other collapses to the replay. Recommend a cap level (or none) with the numbers.
LEGENDS SCREEN CHECK (owner: "that checkbox needs to say YES"): for each legend, reconstruct what our screen
would have seen in its first days (holders, LP burn/lock, owner/blacklist functions, taxes, liquidity, age)
from on-chain history / explorers, and say PASS or which rule blocked it and for how long. Known: SHIB's
first run would fail the top-10 <= 40% rule (50% sent to Vitalik's wallet until his May 2021 burn); PEPE
likely passes after ownership renounce. Two checkboxes per legend (owner): (1) WOULD WE HAVE CAUGHT IT?
(2) WOULD WE HAVE MAXIMIZED PROFIT? - share of the achievable gain our exit kept (our sell vs the peak and
vs the best simple rule in hindsight). Also test TAKE-PROFITS AT BIG MULTIPLES only (owner: not too early, not
too late, bank profits): e.g. sell 10-25% at 10x / 50x / 100x vs none, combined with the concentration cap
(the 2x half-sell already lost in dex_exit_study). For every wrongful block, propose a narrow fix (e.g. treat burn /
famous-dev / CEX wallets separately) and check it against the rugged coins so real scams still fail.

### Social AI hype-reader (owner: "trending on social media is everything to us") - after the home box
Plan once the owner's box (Xeon 14c, 62 GB RAM, RTX A4500 20 GB, no sudo) is a self-hosted runner:
collect Reddit (home IP or free OAuth app) + public Telegram meme channels (free Telegram API with the
owner's account) + existing CoinGecko/DexScreener/GeckoTerminal trending; a local LLM (GPU when free,
CPU fallback while the owner renders video) scores each coin: mention growth, organic vs bot/shill, scam
talk. Feed the score into the DEX hunter's discovery (screen rising coins first) and log it so the runner
study can measure whether buzz came before the runs. X/Twitter is paid (~$200/mo) - revisit once profitable.

## 2026-09-26 - DEX runner study (results/dex_runner_study.txt)
346 pools, 13,704 decision points (Jul-Sep 2026). Before 10x runs coins were young (~22h), small (liq ~$82k,
mcap ~$340k), heavily traded (vol24/liq ~3.7), often 50% off their 7-day high, mostly Solana / pump.fun.
Points score and logistic model separated runners well (logit AUC 0.89 out-of-sample) but did NOT trade better
than the engine's current entry. Current entry (1h +10%, age >= 6h, $100k floors) + live exit: ~5-7 trades/day,
mean +29%/trade (median -6.6%), 12% of trades >= 2x, 4-slot account +101%/month (older +62%, newer +73%),
max drawdown -54% - kept as is. Survivorship bias: absolute returns are a ceiling. Added dex snapshot logging
(data/dex/snapshots.csv: buys/sells, boosts, vol1/6/24, source) so the re-run in 2-4 weeks can test live-only signs.

## 2026-09-26 - crypto_studies.py results (results/crypto_studies.txt)
A. breakout10 rotation over 5 years (2021-07 .. 2026-09, engine replay, 0.5%/side): +0.21%/month, max drawdown 76%
   - WORSE than holding BTC (+1.57%/mo, DD 77%). Earlier tournament's +85% OOS was a favourable window. Top1 worse
   (-3.1%/mo), top3/daily not reliably better. Memes on Crypto.com: every one too thin (SHIB median $171k/day, PEPE
   $100k, BONK $33k) - the exchange's order books are shallow, so meme exposure belongs on DEX. OPEN DECISION for
   the owner: the rotation half of official crypto doesn't earn its keep.
B. Crypto.com top gainers: 57 one-day +30% gainers in 548 days; no early signal traded profitably walk-forward
   (-0.99%/trade, CI -2.2..+0.2); chasing -1.6%. Keep movers off.
C. Listing exits: 40% trail beat 50% (+5.6% vs +3.3%/trade, both halves positive, walk-forward picked it 69/89).
   APPLIED: config.MOON trail 0.40, EARLY_MOVER trail 0.40.

## 2026-09-26 - DEX legends study (results/dex_legends_study.txt)
Price data from launch was missing for most legends (CMC/Yahoo start after the DEX launch), so "caught?" could
only be judged for PNUT (caught: peak 54.8x, live exit kept 26.7x = +$2,571 on $100). Exit ranking over 420
variants x 72 trades (3 legends + 69 real pools): ROBUST winner = no protection trail inside the 14 days and a
40% runner trail after day 14 (+$82.7k vs live +$54.5k, without best trade +$25.7k vs +$7.0k, growth 20.1 vs
11.7, both halves better). The 60%-after-3x trail, concentration caps and take-profits at 10x/50x/100x all cost
money. APPLIED to config.DEX["exit"]. Screen check: PEPE failed on transfer_pausable + is_blacklisted although
its owner is renounced (0x0) -> FIX APPLIED: owner-only flags ignored when ownership is provably renounced (no
hidden owner, no take-back, not a proxy). SHIB/BRETT/SPX/KISHU "fails" were GoPlus tax-unknown, which the live
engine defers to honeypot.is (study didn't call it). Solana legends' launch-day holders can't be rebuilt with free
data. Re-run with a paid/archival data source later for a proper caught-checkbox on every legend.

### DONE 2026-09-27 (see the dated entry "stock parking study") - Stocks: park idle cash in SPY between RSI2 trades (owner: "whole base invested at all times")
Test in lab.py walk-forward: RSI2 mean-reversion as today vs RSI2 with idle cash parked in SPY (sold to fund
dips). Compare return, max drawdown, worst month, older/newer halves. If it wins, add a stocks park like
run_live.park_idle (crypto) does. Also re-check crypto: listing hunter idle cash rides breakout10 picks, which
crypto_studies A found weaker than hold BTC (+0.2% vs +1.6%/mo) - owner once rejected BTC parking; show him the numbers.

## 2026-09-26 - crypto swing study (results/crypto_swing_study.txt) -> rebalance
Only 9 Crypto.com coins trade >= $1M/day. ~1,400 dip/bounce + momentum variants (1-72h holds), 18 months,
walk-forward: nothing profitable on unseen data at 0.5%/side (best account +0.57%/mo). At 0.2%/side (maker fees,
e.g. Kraken Pro) daily "drop 8% -> sell above 5-day avg or 3d" made +0.84%/mo (+3.4%/trade CI +0.4..+6.6) - revisit
when choosing the live exchange. Hold BTC over the window: -0.02%/mo. APPLIED: official Crypto $200 (listing hunter,
2 slots ~$90 each), DEX $800 (5 x 20%), Stocks $500; $300 moved once (run_live.rebalance_accounts, equity.csv
history shifted so no fake gain/loss). Parking off (PARK_IDLE False).

## 2026-09-27 - DEX entry-filter study after GENO (results/dex_filter_study.txt) -> NO CHANGE
Question: GENO (solana pump.fun) lost -$167 of $213 (-78%) within ~1h of entry; at entry it was 6.9h old, liq $104k,
6h +258%, 24h +1830%. Would an extra entry filter have skipped such coins without costing the runners?
Method: dex_filter_study.py (workflow dex_filter_study.yml): 379 GeckoTerminal pools from the dex_runner_study registry
(incl. pools only >= 2 days old), 2026-07-07..09-26, live entry (1h >= +10%, age >= 6h, liq/vol24 >= $100k) + live exit
+ costs, 4-slot account, halves split 2026-09-03. A filtered coin can still be bought later when it passes. Variants:
6h run caps +100/200/300%, 24h caps +500/1000%, min age 12h/24h, young-and-pumped combos, liq floor $150k/$250k.
Also PNUT (only legend with hourly data) and the live screen passes (GENO: afterwards min -89%, last -88%).
Result (base: 373 trades, mean +54.8%/trade, <=-70% 6%, account +16.6%/mo, older -14.9%, newer -0.6%, maxDD -40%):
  6h > +200% skip:          <=-70% 5%, +10.5%/mo, older -34.4%, newer -0.6%, DD -71%, big winners 15/15
  24h > +1000% skip:        <=-70% 6%, +16.6%/mo (same), DD -40%, loses CONDO (+1244% -> +70%)
  min age 12h / 24h:        -33.9% / -16.8%/mo, DD -76% / -66% (24h loses ALLINU)
  age<24h & 6h>+150% skip:  <=-70% 5%, per-trade mean +57.1% (older +83.8%, newer +30.2% vs +81.7%/+28.1%) but
                            account -3.9%/mo, DD -71% (5 slots: +11.3% vs +23.9%, DD -56% vs -33%)
  liq $150k / $250k:        lose 3 / 8 of the 15 big winners (BASECAT, CALI, CODEFORMER, CONDO ...)
The GENO-type group (age < 24h and 6h > +150%) was 14 base trades with median +100%, 50% >= 2x, 21% <= -70%
(OTC +779%, 🎒 +224%, SI +230% alongside CYS -95%, SWARM -83%, BATON -82%). The filters mostly moved those entries a few
hours later (CYS still lost -95% later). Only 1-3 trades change per filter, so the account results mostly reflect which
trades happened to get a slot. PNUT was caught by every variant.
Decision: NO filter passed (fewer -70% losers AND no deeper drawdown AND about equal or better monthly in both halves
AND no big winner / legend lost). config.DEX / dex.py unchanged. GENO is the stake-sized risk the strategy accepts (20%
stake = the loss limit). Re-run with --offline on results/dex_filter_pools.json.gz or re-trigger the workflow as the
registry grows. Caveats: no buys/sells history, survivorship (rug rates are floors), liquidity estimated.

## 2026-09-27 - DEX minimum-age study (results/dex_age_study.txt) -> NO CHANGE (min age stays 6h)
Question: every big DEX mover missed on 2026-09-27 afternoon was younger than the 6h minimum age (NEARPAD +195% at
1-3h, liq $65-120k; METAMUSE +186% at 1-2h; VAULT +86% < 1h; GTA 6 COIN +64% at 2h). Raising the age hurt
(dex_filter_study); does LOWERING it to 1h / 2h / 3h / 4h help?
Method: dex_age_study.py, offline on results/dex_filter_pools.json.gz (205 pools, 2026-07-07..09-26; 61 of the 71
pools launched inside the window have hourly bars from their first 2 hours, so < 6h entries are visible; the first bar
counts, 1h change = its close / open). Live entry (1h >= +10%, liq / vol24 >= $100k) + live exit, 0.3% fee + 1%
slippage + impact per side, rugs -95%, 5-slot compounding account, halves split 2026-09-03. Variants: min age
1/2/3/4h; young (< 6h) entries only at liq >= $150k / $250k; young entries at half size. Rug stress: young rug rate
doubled (worst young losers -> -95%), and a harsh one doubling the young <= -70% rate. Because the 5-slot account
takes only ~32 of ~380 signals (14-day holds keep slots full), a resampled account was added too (300 runs, each
drops a random 30% of signals, same drop in every variant).
Result:
  6h (live):          381 trades, account +7.5%/mo (older -26.3%, newer -0.1%), maxDD -53%; resampled median -14.2% / +6.2%
  1h / 2h / 3h:       +28 young entries (mean +597% / +440% / +259%, >=2x 43/32/32%, <=-70% 25%, rug 4%);
                      account +7.5%/mo, older -26.3% (same), newer -28.5% (WORSE: young SOLCAT -93% took the slot
                      KITTY +115% had), maxDD -53%; resampled -11.3% / ~0% (newer worse)
  4h:                 16 young entries, account identical to 6h; resampled -10.3% / +3.6% (newer worse)
  young liq $150k/$250k: fewer young losers (<=-70% 21% / 8%) but account = 6h exactly; resampled newer ~equal-worse
  young half size (1-3h): account older same, newer -19.4% (worse); resampled -11.3% / +8.2..9.0% (better, also
                      under both stresses) - the only near-miss
Young entries are the lottery tail: CATE (+6024% at 1.5h), STONKEX, BASECAT, OTC, GTR carry the mean, but 25% of
them lost >= 70% (6% for >= 6h entries: SOLCAT, FAMILIARS, ETN, MOONKEY, STOCKER, VOSF). And these rates are FLOORS: the
dump only holds pools the 6h rule also traded, so pools that pumped at 2h and died before 6h are missing.
Decision: NO variant improved the monthly return in BOTH halves of the actual account; config.DEX / dex.py unchanged,
scam checks unchanged. The account barely changes because the slots are almost always full when a young pool pumps.
Watch: "young at half size" won the resampled account in both halves and both stress tests - re-test when the live
snapshots (data/dex/snapshots.csv) hold enough real < 6h pools, incl. the ones that died young (no survivorship).

### 2026-10-08 protect-gains trail after a big run (SWORDINU 9.78x -> 0.18x)
Question: after a coin is 3x / 5x up, does selling on a 50-70% drop from its high beat holding? Method: live entry
replayed on data/dex/scan (321 trades, ~10 days, 32 reached 3x), 1.3% cost per side. Result: arm 3x / trail 50% sum
+7.06 vs hold -5.53 per $1 bet, but older half -29.7 vs -26.2 (loses), newer +36.8 vs +20.7 (wins); 2x/5x arms and
60-70% trails split the same way. Decision: not adopted (fails both halves); re-run when the scanner log is ~4 weeks.

### 2026-10-09 wait for a dip after the signal (owner: "we keep buying the top")
Method: scanner-log replay, 355 live-entry signals, hold up to 7 days with the live rug rule. Buy at the signal: +12.38
per $1 bet (+16.48 / -4.09 by half). Buy only after a 15% / 25% / 35% / 50% dip from the signal price within 6-24h:
-33.1 / -26.7 / -28.4 / -32.8, worse in BOTH halves (medians -44% to -54%). Dead end: a dip after the jump is mostly
the start of the dump. Not adopted.

### 2026-10-10 DEX POST-MORTEM (all live trades, seasons 1-4) - dex_postmortem_study.py
67 live trades, -$2,065 on $5,049 (-41%); 16% winners, 34% lost >= 80%. Exits replayed on the scanner paths of the same
trades: every one negative (best: 40% trail after 1.5x -11.1 per $1, sell all at 3x -16.6, hold -35.3). Entry splits
disagree between live (big-6h coins worst) and the scanner replay (big-6h coins carry the few huge winners). Verdict:
the momentum-meme strategy has no live edge; recommended to the owner to stop using it as a money maker (lottery
tracker or pivot).

### 2026-10-11 EXPERIMENT 12 - survivors instead of fresh pumps (owner: "new strategy, whatever you got to do")
Scanner-log replay (first time each pool met the rule, held up to 7 days, live rug rule): any pool 3d+ / $100k: n 66,
mean -6.5%, 12 dumped >= 80%. Pools 2-6 days old, $250k+, liquidity +20% in 24h, price up on the day, within 30% of its
high: n 19, mean +3.8%, MEDIAN +22.9%, 53% winners, 3 dumped (halves -0.44 / +1.16). 3d+ / $250k / liquidity up /
within 50%: n 35, mean +2.2%, 2 dumped. None reached 5x in ~2 weeks of data - survivors dodge the dumps but the moonshot
odds are unproven. Live from 10-11 (config entry mode "survivor"); judge ~10-31 vs the momentum rule's -41%.

### 2026-10-13 lopsided buys vs sells as a rug sign (SI276: 3,717 / 33, dumped in 8h)
Scanner log, first reading per pool ($100k+, 20+ buys, ratio >= 2), n 925: rug rate 16% / 10% / 6% / 6% for ratios
2-5 / 5-10 / 10-30 / 30+; <=-80% outcomes 6% / 2% / 0% / 0%. Not a rug sign. No filter.

### 2026-10-14 rsi2 turbo study (owner: "figure out how to profit") - results/stock_rsi2_turbo_study.txt
16 years, RSI(2) < 25 hold 10d, two halves, 1x / 3x costs. live: +21.0% / +36.2% per half (DD 24%); +3x ETFs +20.2% /
+37.7%; +crypto stocks +27.1% / +27.0% (DD 43%); +both +25.8% / +25.8% (DD 45%); 3x ETFs only +13.5% / +18.8%; 2 slots
+20.2% / +40.1% (DD 33%). Nothing beats live in both halves -> live rsi2 stays (the steady engine is already the best
version tested). Caveat: today's names (hindsight).

### 2026-10-14 ALTCOIN strategy study (owner: "more alt coins than just meme coins") - results/alt_lab_study.txt
59 Crypto.com coins (large + mid-cap alts, AI / gaming / L2 / DeFi / memes), 5 years daily, every lab family
walk-forward (params re-picked on 18 months, scored on the unseen next 6), out-of-sample 2023-04 .. 2026-10.
At 0.5%/side: best rsi2_meanrev +11.2%/yr (DD 25%); trend_ensemble +1.4%, ens_donchian +5.6%, rotation -10.2%, rest
negative. At 0.2%/side: rsi2 +17.5%, ens_donchian +16.0%, trend_ensemble +14.3%. HOLD BTC over the same span: +35%/yr
(DD 53%). No altcoin trading strategy beat simply holding Bitcoin, at either fee level.

### 2026-10-14 MOONSHOT study (owner: "$1k to $10k in a few months, maybe even stocks") - results/moonshot_study.txt, results/moonshot2_study.txt
Q: which concentrated, fast stock strategies have real evidence of very large gains, and how often does each wipe out?
METHOD: moonshot_study.py + moonshot2_study.py (workflows moonshot_study.yml / moonshot2_study.yml), Yahoo daily bars
2010-10 .. 2026-10 (span after warm-up 2011-10 .. 2026-10, halves split 2019-04-22), signals at the close, fills next
open, 0.10%/side stocks, 0.05%/side ETFs (and 3x costs). Everything fixed in advance, no tuning. Universes: LEV3 = 39
leveraged ETFs (winners and losers: TQQQ SOXL TNA UPRO LABU NUGT YINN MSTU NVDL ...), 10 inverse 3x ETFs, HIBETA = 81
high-beta stocks (the famous winners MSTR COIN PLTR SMCI NVDA ... AND the busts GME AMC PTON PLUG LCID BYND SPCE TLRY
NIO ...; NKLA / SAVA / BITF unavailable), HIBETA-x = HIBETA minus its 10 best full-span names (NVDA 880x TSLA AVGO MU SHOP
AMD CELH SMCI NFLX MELI). Strategies: weekly top-K rotation by 3-month / 1-month return (SPY > 200d, asset > 50d, 20%
trail), the same with 35% / no trail, monthly 12-1 and 6-month momentum without stops, 52-week-high breakouts (K = 1 /
2 / 3 / 5; exit below the 50-day avg, 20% trail or 20-day avg), gap-ups (+8% open on 3x volume, 20-day hold / 15% stop),
3x ETFs held only above their 200-day avg, top-1 of TQQQ/SOXL/TNA/UPRO monthly, plus "YOLO" (all-in on the hottest
name of the month, no filter, no stop). Each scored over the full span, both halves, 3x costs, per quarter / year, and
ROLLING 3- and 6-month windows (start any day with $1,000): share that reached 2x / 5x / 10x, share that lost 50%+.
RESULT (CAGR full, older | newer half, maxDD; 6-month windows: median / p10 / p90, 2x, lost half+; 10x = 0% unless said):
  every TOP-1 rotation with a 20% trail (LEV3, HIBETA, HIBETA-x, ALL, 1-month, no filter, +inverse): -22% .. -47%/yr,
    BOTH halves, maxDD 96-100%, $1,000 -> $0-25 over 15 years (trade mean -1..+1.5%, 43-45% winners: the stop + weekly
    churn + variance drag eat it). Top-1 without a stop: +3..+7%/yr, DD 97-100%. Top-1 monthly 6-mo no stop: +44% | -27%.
  the only 10x ever seen: "HIBETA mom top1 no filter" - 1% of 6-month windows (2% in the newer half; best $19,589),
    5x 3% (6%), but 27% (33%) of windows LOST HALF, median $788, CAGR -28% (-30% | -26%), $1,000 -> $7 over 15 years.
    YOLO HIBETA (hottest name of the month, no stop): -39%/yr, 24-35% of 6-month windows lost half, 10x 0%.
  52-week-high breakouts in 3-5 slots (SPY > 200d; exit below 50-day avg or 20% off the high) = the only robust fast
    strategy: top3 +37.5% (+37.9% | +34.9%, DD 62%), top5 +44.8% (+34.9% | +58.4%, DD 48%); HIBETA-x top5 +38.2%
    (+18.0% | +59.9%, DD 54%), HIBETA-x top3 50d-only +20.0% (+18.6% | +20.9%); 3x costs -2 points. 6-month windows
    top5: median $1,207, bad $940, good $1,629, 2x 3% (6% newer), lost half 0% (worst $546); top3: $1,147 / $881 /
    $1,658, 2x 3%, worst $515. Years: +300% 2024, +165..223% 2020, +104..124% 2013; -16..-19% 2022, -11..-37% 2025.
  monthly top3 momentum without stops (12-1: +42.6%, +37.4% | +46.2%, DD 75%; 6-mo: +44.2%, +51.1% | +35.4%, DD 75%;
    HIBETA-x 12-1 +26.0%, +11.2% | +40.5%): 6-month median $1,225-1,233, bad $721, 2x 6-9%, lost half 2-3%, worst $277.
  TQQQ above its 200-day avg else cash: +37.5% (+33.7% | +41.2%), DD 48%, 6-month median $1,186, bad $879, good $1,574,
    2x 0%, lost half 0% (worst $693). SOXL the same: +25.1%, DD 77%. CORE4 top1 monthly +24..29%, DD 71-73%.
  gap-ups: +1.1% (+18.7% | -13.6%), DD 83% - dead. LEV3 breakouts / 12-1: -4..+11%, DD 59-88% - dead.
  walk-forward re-pick among run 1's fast strategies (prior 18 months by Sharpe, unseen next 6): +37.7%/yr OOS, DD 74%,
    6-month median $1,146, 2x 9%, lost half 0% (mostly picked the 52w-high top3).
  for reference: hold QQQ +19.6% DD 35%; hold TQQQ +42.6% DD 82%; hold SOXL +44.4% DD 90% (6-mo: 2x 15%, lost half 5%).
DECISION / ANSWER: no stock strategy turns $1,000 into $10,000 in 3-6 months with any real chance - 10x inside 6 months
happened in 0 of ~3,600 windows for every strategy except an all-in top-1 chase that loses half the money in a third of
its starts and goes to zero over the years. The honest fast lane is 52-week-high breakouts in 5 slots on high-beta
names (+35-45%/yr in both halves, also without the 10 hindsight winners, ~+20% per 6 months median, 2x in ~5% of starts,
never lost half in 15 years but drawdowns of ~50%): $1k -> $10k takes ~6-7 years at that pace. Recommended next for
the paper engine: run "52w-high top5" as a second stocks experiment next to
rsi2 (same $500-size account, judge after ~3 months vs rsi2 and QQQ), and keep every top-1 / all-in idea off the table.
-> APPLIED 2026-10-14 (owner "Ok") as EXPERIMENT 13: stock_strategies.Breakout52 ("breakout52"), official next to rsi2
(markets.py "main": ("rsi2", "breakout52")); universe config.STOCK_HIBETA (= moonshot_study.HIBETA, test-asserted);
parity with moonshot2_study.breakout2 checked day by day on synthetic data (stock_strategies_test.py). The join:
run_live.join_official starts a strategy new to an official account at the official balance of that moment (the
average of the running accounts), and the dashboard line is the average of the accounts that have started
(dashboard._average) - the official stocks number, its daily P/L and its chart stay continuous; the new account's own
return is measured from its first equity row (LAB.md). The high-beta names are a separate Yahoo bulk download
(data_source.YahooClient.groups) so a failure there never touches rsi2's bars. State across the engine's 6-hourly
restarts: the daily gate (Portfolio.last_rebalance_week) and the buy time (`opened`) are in portfolio.json; the
highest close since the buy is recomputed every cycle from the daily closes on/after the buy day and saved as pos["hc"].
Caveats: today's ticker lists (hindsight - HIBETA-x is the honest floor), delisted names missing, daily bars, no
margin / options; rolling windows overlap (n is not independent trials).

### 2026-10-14 52-week-high breakout on ALT COINS (owner: "what about alt coins") - results/alt_breakout_study.txt
The stock winner (+44.8%/yr) on ~60 Crypto.com alts, BTC > 200d filter, 2022-2026. At 0.2%/side: 52w top5 +5.0%/yr
(+5.4 / +4.6 per half, DD 48%), top3 +2.0%, 50d-exit-only +8.2% (+19.0 / -1.6), 90-day-high versions -8% / -22%;
5x in 6 months: 0% for every version. Hold BTC same span +40.7%/yr. The breakout edge does NOT carry over to alts.


### 2026-10-19 DEX LOTTERY ODDS of the fresh-pump entry - dex_lottery_study.py, results/dex_lottery_study.txt
Q (experiment 14): how often does a fresh-pump buy become a moonshot, and which exit keeps the most of it?
METHOD: every scanner pool's first snapshot meeting the live momentum entry + prefilter floors (data/dex/scan, 09-26..10-19),
price path 7 days; a peak counts only if it held 2 snapshots in a row with 30%+ of the entry liquidity (the feeds glitch
to 1e6x); rug = liquidity pulled (below 50% of the sqrt-price level) or -98%; 0.3%/side. Halves by entry time.
RESULT: n 156. Peaked 1.5x 41%, 2x 27%, 3x 21%, 5x 13%, 10x 3.8%, 25x 0; 56 rugged/dumped. Hold 7d -44.7% per $1
(-56.2 / -33.3). Sell all at 2x -20.0, 3x -8.1, 5x -1.1 (-4.6 / +2.4), 10x -11.9. Sell 80% at 5x -9.9 (-14.9 / -4.8),
75% -12.0, 50% -22.9. Top peaks AGENTCAT 16.8x, STREAM 16.2x, CLAUS 14.6x.
DECISION: EXPERIMENT 15 - 80% at 5x, 20% rides (owner's moon goal). Still negative: the fresh-pump entry has no edge;
the take-profit only stops giving back the 1-in-8 coins that do run. Next: entry filters on the 156 (liq, age, 6h).
ENTRY SPLITS (10-19 21:30, same 157 pools, live exit 80% at 5x): chain Solana -46% (both halves) vs other +40% (+48 / +34;
+25% without the top 3); pump.fun -50% / not +6%; age < 24h +12% (57% rug) vs 24h+ -37%; 6h >= +150% +24% vs < -39%;
liq >= $250k -56% (no 5x). Many splits = overfit risk; only pump.fun (biggest, both halves, live -54%) acted on (EXPERIMENT 16).

### 2026-10-21 REGROUP (owner: "never seen anything good from it - regroup and do better")
Scoreboard: DEX seasons 1-5 all lost (55 closed trades -$1,790 on $3,985; season 5 $761 of $1,000). Stocks official
~$498 since 09-28 = exactly hold SPY ($499.77): no edge yet, no loss. Five DEX rule changes in 3 days (exp 14-18) =
chasing; none can be judged. DECISION: DEX rules FROZEN until the 11-01 judge (bug fixes only); reviews report, they
don't tweak. At 11-01: keep only what beat season-5's start; if the DEX is still losing, recommend to the owner moving
its money to the stocks side (breakout52 - the only strategy with long-history evidence of big gains, +45%/yr 2011-2026).

### 2026-10-28 hourly saves lost for 6 hours (bug fix, allowed under the DEX freeze)
The 15:16 run kept trading and pushing the dashboard every minute, but no hourly "paper-trade" commit reached GitHub
from 15:22 to the run's end at 21:13 (its end-of-run push failed too). The next run restarted from the 15:22 data, so
the hourly equity rows for 15:22-21:13 are missing. The DEX had no trades in that window, and the stock trades of the
day were in by 13:30. The job log can't be fetched from here (blob storage 403), so the exact git error is unknown.
FIX: run_live.force_sync - when pull --rebase fails all 5 tries, publish the paths our unpushed commits changed on top
of origin/main with plumbing (no merge, nothing can conflict), then reset the local branch to it. Test:
run_live_watchdog_test.test_force_sync_publishes_our_paths_without_a_merge.
ROOT CAUSE (10-29, from docs/engine_sync.txt): "File data/run.log is 100.34 MB; this exceeds GitHub's file size limit"
(pre-receive hook declined) - every push carrying the log was refused. 290k of its lines were yfinance/pandas
deprecation warnings. FIX: run_live.rotate_log gzips data/run.log into data/run_logs/ past 40 MB (history kept; the
104 MB log -> 377 KB gz, all 69 DEX outcome lines intact), flush_log drops the warning lines, and the warning is
silenced at the source. Test: test_run_log_rotates_under_the_github_limit.

### 2026-11-01 JUDGE of experiments 12, 14-18 (results/dex_experiment_tally_2026-10-31.txt, tools/dex_experiment_tally.py)
Season 5: $1,000 (10-14) -> $684.30 (11-01 05:00). 32 buys since 10-18: -41% ($651.69 -> $386.64); fresh pumps n 29 -45%
(Ethereum n 18 -27% with all three 2x+ coins, Solana n 11 -70%); survivors n 3 +4% (DESSA 3.25x, DACITY re-buy -96%,
DOAS rugged). Sell rules (15, 17) earned ~$115 on the coins that ran. Fresh-pump entry OFF (config entry mode
"survivor"); sell rules kept. Stocks since 09-28: official ~$479.65 vs hold SPY $490.10. Recommendation to the owner:
move the DEX money to the stock side (his call - account sizes); DEX stays survivor-only meanwhile.

### 2026-11-17 DEX ENTRY GRID (owner: "refresh the money ... run studies and figure it out") - dex_entry_grid_study.py, results/dex_entry_grid_study.txt
Q: is there ANY DEX entry with an edge? 10,947 scanner pools 09-26..11-17, $100k+ liquidity, 174 cells (chain / age /
liquidity / 24h / 1h and pairs), first hour a pool meets a cell, live exit simulated 7 days, train 09-26..10-27 vs test
10-27..11-17. Fixes on the way: feed glitches (1e6x) dropped; a pool the scanner stopped tracking counts as lost (it was
being held at its last price - inflated every cell). RESULT: baseline -2.5% per $1; 25 of 174 cells positive in both
halves (chance level for this many cells); best Ethereum 24h>+200% (+52% / +133%, n 93/73), Base 24h>+200% (+42% / +31%).
DECISION: not adopted. Live Ethereum/Base fresh pumps (exp 18, n 18) lost 43%; the simulation can't see honeypots (a
coin nobody can sell shows a rising price), intrahour dumps or contract switches (GROKLET, ZGAP, SXSI) - exactly the
coins in the best cells. Season 6 keeps survivor-only + the sell rules. Stocks: the most robust big-gain line on file is
moonshot2's "TQQQ above its 200-day average, else cash": +37.5%/yr 2011-2026, both halves (+33.7 / +41.2), max DD 48%,
3 trades/yr, one ETF (no hindsight stock list) - proposed to the owner in place of rsi2 (live -8.7% since 09-28 vs SPY -3.3%).

### 2026-11-17 TQQQ ABOVE ITS 200-DAY AVERAGE, BACK TO 2000 (owner: "do whatever Fable thinks is the best idea") - stock_tqqq_study.py, results/stock_tqqq_study.txt
Q: should the official stocks account swap rsi2 for "TQQQ only while it closes above its 200-day average, else cash"
(moonshot2: +37.5%/yr 2011-2026)? TQQQ was born in 2010 - every number on file sits inside one Nasdaq bull market.
METHOD: Yahoo daily QQQ 1999-2026 + ^IRX; a 3x daily-reset fund rebuilt from QQQ (3x the day's move minus the 0.95% fee
and borrowing 2x at the T-bill rate + 0.4%; check: rebuilt +39.7%/yr vs the real TQQQ +39.4% over 2010-2026, QLD +24.0
vs +23.7). Signal at the close, trade at the next open, 0.05%/side, cash earns 0. Rules fixed in advance: own 200-day
average (the candidate), 100 / 150 / 250-day neighbours, QQQ's 200-day as the switch, a 2x fund, one day late, 3x
costs. Eras 2000-2010 (never seen by any earlier study) | 2010-2018 | 2018-2026. THE BAR, written before the run:
on 2000-2010 no loss, beat hold QQQ, max drawdown under 65%, and the 150 / 250-day neighbours agree.
RESULT (CAGR / max DD per era; full 2000-2026):
  3x own200 (candidate)   -8.1% / 80% | +29.7% / 55% | +35.8% / 48%   full +15.7%, DD 80%, 6.5 trades/yr, $1,000 -> $48,011
  3x own150               -9.2% / 84% | +20.8% / 52% | +18.0% / 62%   full  +7.8%
  3x own250              -14.9% / 90% | +24.5% / 57% | +30.9% / 63%   full  +9.7%
  3x own100               -8.8% / 89% | +19.1% / 46% |  +9.7% / 56%   full  +5.0%
  3x, QQQ's 200-day      -15.2% / 94% | +23.3% / 63% | +26.1% / 58%   full  +7.9%
  3x own200 one day late -11.6% / 87% | +30.3% / 53% | +31.0% / 48%   full +13.3%;  3x costs: full +14.9%
  2x own200               -4.8% / 76% | +22.4% / 38% | +26.9% / 44%   full +12.7%
  QQQ own200, no leverage -1.6% / 54% | +10.1% / 26% | +13.6% / 23%   full  +6.6%
  hold QQQ                -8.9% / 83% | +19.3% / 16% | +18.4% / 35%   full  +7.6%;  hold 3x: -50% / 100% first era
  real TQQQ 2011-2026: 200-day +30.8% (halves +24.7 / +37.1, DD 48%), 150-day +17.1% (DD 62%), 250-day +27.5% (DD 62%),
  buy and hold +36.2% (DD 82%). Real QLD 200-day +21.1% (DD 46%), UPRO 200-day +19.3% (halves +27.1 / +11.9).
  Years of the candidate: 2000 -68%, 2001-02 0% (in cash), 2003 +93%, 2004 -16%, 2005 -31%, 2008 -21%, 2011 -29%,
  2022 -19%; 2013 / 2017 +118%, 2020 +91%. Today (11-16): TQQQ 53.03 vs its 200-day 65.52 = BELOW, the rule is in cash.
VERDICT against the bar: no loss FAIL (-57% over the decade), beat QQQ PASS (by 0.8 a year), drawdown FAIL (80%),
neighbours FAIL. The average does not save a 3x fund from the start of a crash (it falls 3x a day before the average
turns: -68% in 2000) or from choppy years (2004-05, 2011, 2015-16), and "200" is a lucky spot - the same rule at 150 or
250 days earns about half. The +37.5% was a bull market plus a lucky parameter.
DECISION: NOT adopted for the official account. rsi2 stays (2002-2026 incl. 2008: +22.3% / +25.2% per half, DD 25%;
+13.0 / +8.6 without the hindsight names - better than the candidate's honest long-run +8..16% at a quarter of the
drawdown; its live -8.7% in 7 falling weeks is inside its tested 25% drawdown). breakout52 stays to its 2027-01-14
judge (one month live is no evidence either way; its SPY filter stops new buys in a falling market). The rule runs as
the TEST account "tqqq200" (EXPERIMENT 19: stock_strategies.TrendHold, parity with moonshot2_study.trend_hold and the
study's simulator in stock_strategies_test.py) so the judge has live numbers; TQQQ rides in the core Yahoo download.
DEX season 6: unchanged (survivor entry only, 80% at 5x, after 3x a 40% drop sells, 7-day limit) - the 11-17 grid's
best cells are the ones live trading already lost on; no evidence to loosen anything.
Honest bottom line for the owner: no stock rule on file has evidence of "way more money" outside the 2010-2026 bull
market. The two official stock strategies are the best-tested ones we have; the market has been falling since
September and both are down less than their tested worst case.

### 2026-12-01 JUDGE of experiment 12 (DEX survivor rule) -> FAILED; DEX goes WATCH-ONLY (config entry "shadow": True)
Season 6: $1,000 (11-17) -> $963.07 (12-01 05:00), $950.62 cash, 1 coin open (PUMPCHAN, bought 11-28, ~0.5x).
LIVE survivor buys, all seasons, n 9: 2 winners (DESSA 3.25x +$17, RAMBO +$6); 6 losers (SI276 -$35, DOPE -$50,
COGE -$17, XTO rug -$25, DACITY re-buy -96%, DOAS rug); PUMPCHAN open at about half. Season 6: XTO and PUMPCHAN only.
REPLAY (results/dex_survivor_cap_study.txt, 100 entries 09-26..11-28, live sell rules): -23.1% per $1, older half
-21.4%, newer -24.8%; 4 of 100 doubled, 31 lost 80%+. No filter fixed it (17 variants 11-28); dropping the worst
bucket named then (entry hour flat or down, n 22, -45%) still leaves the other 78 at -17% per $1. The 11-17 grid found
no DEX entry that beats chance (174 cells). Live (with the scam screen) is no better than the replay (without it).
VERDICT: the rule loses in the live account and in both halves of the replay - two judges (11-01, 12-01), no edge.
Paying ~$25 a time for it adds losses, not evidence. So:
- BUYING STOPS. config DEX entry "shadow": True = watch-only. The scanner, the scam screen and every buy check run
  exactly as before; a coin the rule would buy is written to data/dex/shadow_buys.csv (time, coin, price, pool size,
  would-be dollars; once per coin per 7 days) and no money moves. Nothing is sold to make room. Not a side account -
  a log. PUMPCHAN and any held coin keep every sell rule (5x / 3x-then-40% / 7 days / LP-flag / liquidity pull).
- Scam protection: nothing loosened. Moon alerts unchanged. History untouched. The $950 stays cash (no BTC hold).
- The hunt goes on in the data: the scanner log grows ~200 pools a day, and the shadow log is the first record of
  what the rule picks AFTER the live scam screen (the replay never had that).
BAR to turn buying back on (written now): a rule - this one or a new one - above 0 per $1 in BOTH halves on the
scanner replay with the fixes of 11-17, AND the shadow log (n 20+) not below 0 with the live sell rules. One line to
flip: "shadow": False. Judge the shadow log ~2027-01-15 (with experiment 13); experiment 20 (LP-flag exit) still ~12-25.
Stocks since 09-28: official ~$448 vs hold SPY ~$480 - no change today (experiment 13 judge 2027-01-14, 19 on 02-17).
Open recommendation to the owner (his call, unchanged from 11-01): the idle DEX cash would do more on the stock side.
Tests: dex_test.py test_shadow_mode_logs_and_never_buys (also pins the live config).
