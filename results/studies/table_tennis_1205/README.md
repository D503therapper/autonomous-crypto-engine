# 12/5 - TABLE TENNIS: IS THERE AN EDGE?

The owner, 12/5: "see if there's any edge to table tennis, because I figure there's got to be soft lines in table
tennis. They can't have that shit down to a fucking science like with NFL ... I want to see if the algorithm can
figure it out."

Never studied before (SPORTS_FINDINGS.md has no table tennis entry). Nothing here touches the board, a pick, a size or
the dashboard. No paid data, no Odds API credits, every request plain.

## THE NUTSHELL

1. **He's right that the lines are soft.** A plain ratings model built on results alone knows things the price doesn't:
   the sides it liked won 1,773 where the price expected 1,671 (2021, 4,422 bets; a random set as good 1 time in
   2,000).
2. **But the books charge about double what the softness is worth.** The toll on a table tennis moneyline is 9-10 cents
   on the dollar (NFL: about 4.5). Betting every side the model liked still LOST 4.1%. Blind betting loses 9%.
3. **One spot did win: a FAVORITE the model likes clearly more than its price does.** 2021: 242-130 where the price
   expected 208, **+6.3% on 372 bets** (first half +3.0% / second half +9.5%, 6 of 7 weeks up, a random same-price set
   as good 0 of 2,000, still +4.6% a point worse). The stronger the disagreement the better: +13.2% on 223, +19.3% on
   99. It held on four different rating speeds and through every leak check.
4. **It is NOT proven.** It is 7 weeks of 2021, one unnamed bookmaker's number, a cut found after looking at ~100
   cells, and the 2026 data that exists can't re-test it (no full results file for 2026 = no ratings). On the 2026
   prices we do have (3,145 Setka Cup matches) the simple facts - head-to-head, last 5 - beat nothing: every cell lost.
5. **Can we bet it?** The price is there for free: BetRivers (Czech Liga Pro, TT Elite Series) and Bovada (Setka Cup)
   both answered a plain request with live table tennis moneylines; BetRivers' pre-match numbers sat untouched for
   hours. But: the pre-match toll there is 9.3%, the matches are 20 minutes long with ~700 a day, and the one real
   bet log we found (a model on Czech Liga Pro, +4.1% on 539 bets, $106K wagered) ends with "the sportsbooks have
   rate-limited the accounts" after 7 weeks.
6. **Recommendation: no units, no board play.** If he wants to chase it: a 6-8 week PAPER test of the one spot (the
   favorite the ratings like 8+ cents more than the price) on BetRivers' posted numbers, judged at 150 graded - under
   +3% = dead. A free results feed exists for one league only - Czech Liga Pro's own site (section 8). His call.

## 1. THE DATA - every source tried

The sandbox reaches GitHub only; everything else went through the repo's fetch_pages workflow (two runs, plain
requests) or was not reachable. No source was worked around.

| Source | What happened |
|---|---|
| GitHub public repos (anonymous clone) | ANSWERED - the only place historical prices were found (below) |
| Kaggle | not reachable from the sandbox; downloads need a login anyway - not used |
| Hugging Face / Zenodo / OSF | not reachable from the sandbox - not tried further |
| oddsportal.com/table-tennis/results | answered a plain request with the page shell only (the results load by script) - QUIET |
| betexplorer.com/table-tennis | 404 - no table tennis there |
| api.sofascore.com | 403 - refused, QUIET |
| DraftKings' content API | 403 - refused, QUIET |
| Kalshi (public API, series guess KXTABLETENNIS) | answered, no table tennis events |
| Bovada coupon `table-tennis` | ANSWERED - current Setka Cup moneylines + 12-16 markets a match (section 5) |
| BetRivers (Kambi `listView/table_tennis`) | ANSWERED - current Czech Liga Pro + TT Elite Series moneylines (section 5) |
| Polymarket US (public gateway search) | ANSWERED - Setka Cup / Czech Liga Pro listed a day ahead; quotes 39 / 61 wide (section 5) |
| The Odds API | NOT CALLED (the tennis key's credits) |
| BetsAPI / OddsPapi / Sportradar / DataSportsAPI | paid or key-only - not used |

Historical prices, all from public GitHub repos (commit pinned in each build script):

| File | From | What it is | Price |
|---|---|---|---|
| tt_2021 | bikerlfh/probetsapp @4bdf4d1b | Setka Cup, TT Cup, Win Cup, Liga Pro (Russia), 12/23/2020 - 4/15/2021: **68,090 finished matches** with set scores, 47,004 with a start time | **12,392** with the one pre-match moneyline Flashscore showed (1/28 - 4/14/2021). No bookmaker name, no open / close. The row's first-saved stamp says the price was read a median 5.5 hours before the start |
| tt_2026 | JKM872/zapasowy1903138-2 @48cc7142 | mostly Setka Cup, 6/6 - 12/5/2026, a picks pipeline's daily files: head-to-head (last 10), last 5, final score | 4,483 with the pre-match moneyline SofaScore showed, each with a READ TIME; **3,145 kept** (read 3+ hours before the start - the rest are in-play prices, check_2026.py) |
| tt_wtt | ValentinMartine/table_tennis_predictions @5cccd072 | the international tour 2021-26, 16,394 matches | 1,432 (10/2025 - 4/2026), SofaScore display price, no read time |
| outside log | andydiaz122/cpr-table-tennis-website @5bd4618e | somebody's REAL bets on Czech Liga Pro at Hard Rock + BetOnline, 2/26 - 4/19/2026 | 539 settled bets with price, stake, result |

**The raw files are NOT stored in our repo** (`data/sports/table_tennis/` was not created): they were scraped by third
parties from Flashscore / SofaScore, three of the four repos carry no licence, and a fifth (ztee71638-bot/
Table_Tennis_Sim - three weeks of full 2026 results) says in its own notes its provider forbids republishing; it was
not used. `build_2021.py` / `build_2026.py` / `build_wtt.py` rebuild every table from the pinned commits in a minute.

What does NOT exist anywhere we could reach: an opening AND a closing price for the same match, a named sharp book
(Pinnacle), set / point handicap or total prices, and a full 2026 results file. So: no open-vs-close study, no totals /
handicap study - said plainly, not guessed.

## 2. THE PLAIN MARKET

| | 2021 daily leagues | 2026 daily leagues | WTT 2025-26 |
|---|---|---|---|
| Toll (both sides' chances - 100%) | **9.8%** (9.3 - 10.3 on nearly every match) | **7.5%** | 7.1% |
| Bet every side | -9.2% | -7.0% | -14.6% |
| Every favorite / every dog | -9.2% / -9.4% | -8.2% / -5.5% | short favorites ~0%, dogs 3.00+ -40% |

- 2021, by price band (11 bands): no band above water; the best was 1.85-2.00 at -5.0%, the worst 4.00+ at -25.7%
  (60 of 369 where the price expected 74) - a mild favorite-longshot lean, nowhere near the toll.
- 2021 by league: Liga Pro favorites -7.2% / dogs -11.9%; Win Cup the other way (favorites -13.2%, dogs -1.1%, 448
  where 416 expected); Setka and TT Cup flat at the toll.
- The first-listed player loses a little more than his price says in both years (2021: 6,111 where 6,234 expected,
  -11.2%; 2026: -10.3%) - true, tiny, and still a losing bet on the other side (-7%).
- Time of day (2021, 8 cells): nothing.
- WTT: the file's prices favor short favorites so strongly (1.00-1.25: 438 of 483 where the price expected 408) that
  with no read time we can't rule out in-play numbers in it. **Not used as evidence either way.**

## 3. THE MODEL

Walk-forward only (tt_lib.py): match Elo, set Elo, point-share Elo, last-10 form, head-to-head, each player's matches
so far that day. Two copies: **prior** (results through YESTERDAY only - fair whatever hour the price was read) and
**live** (plus today's finished matches - fair only against a price read minutes before the match, which no file can
show). The weights were fit on results BEFORE the first priced match (12/23 - 1/27) and frozen; every priced match is
out of sample for the model.

| 2021, 10,244 priced matches, both players 20+ earlier matches | log loss (lower = better) | picks the winner |
|---|---|---|
| the price | 0.6576 | 60.1% |
| the model, prior-day | 0.6688 | 58.3% |
| the model, live | 0.6662 | 58.9% |

The price is the better forecaster - but not by much, and blending helps: price + prior model, weights fit on the
first half, scored on the second: 0.6512 against 0.6527 for the price alone (the live copy 0.6502). In the NFL / NBA
that blend gains nothing. **That is the soft line he smelled.**

## 4. AGAINST THE PRICE - the cells (the standing bar)

About 150 cells were read in all (67 + 35 in 2021, 49 in 2026 / WTT). "exp" = wins the no-vig price expected.

**The model's value sides, prior-day (2021)** - win more than the price says, and still lose:

| Cell | Bets | W-L | exp | ROI | a point worse | halves | placebo |
|---|---|---|---|---|---|---|---|
| model value > 0% | 6,074 | 2,570-3,504 | 2,432.8 | -4.6% | -6.9% | -4.6% / -4.6% | 0 of 2,000 |
| > 5% | 4,422 | 1,773-2,649 | 1,671.2 | -4.1% | -6.5% | -3.7% / -4.5% | 1 |
| > 10% | 3,230 | 1,234-1,996 | 1,152.7 | -3.1% | -5.7% | -2.3% / -3.8% | 0 |
| > 20% | 1,861 | 645-1,216 | 600.7 | -2.3% | -5.2% | -1.5% / -3.2% | 1 |
| > 5%, dogs | 3,755 | 1,364-2,391 | 1,316.0 | -5.7% | -8.2% | -4.6% / -6.8% | 14 |
| **> 5%, favorites** | **372** | **242-130** | **207.7** | **+6.3%** | **+4.6%** | **+3.0% / +9.5%** | **0** |

**The favorite the model likes more than its price does** (study_2021b.py, check_2021.py):

| | Bets | W-L | exp | ROI | a point worse | halves | weeks up | placebo |
|---|---|---|---|---|---|---|---|---|
| value > 0% | 831 | 524-307 | 472.6 | +0.9% | -0.7% | -4.3% / +5.8% | 6 of 8 | 0 |
| > 3% | 515 | 335-180 | 289.8 | +5.3% | +3.6% | -0.6% / +11.1% | 6 of 7 | 0 |
| > 5% | 372 | 242-130 | 207.7 | +6.3% | +4.6% | +3.0% / +9.5% | 6 of 7 | 0 |
| **> 8%** | **223** | **153-70** | **123.3** | **+13.2%** | **+11.4%** | **+9.3% / +17.3%** | **6 of 6** | **0** |
| > 12% | 99 | 71-28 | 54.2 | +19.3% | +17.4% | +15.5% / +22.5% | 3 of 4 | 0 |
| control: favorites the model does NOT like (value < 0) | 8,315 | 5,088-3,227 | 5,172.2 | -10.7% | | -11.4% / -10.1% | 0 of 10 | 1,975 |
| control: every favorite 1.55 or shorter, no model | 6,810 | 4,537-2,273 | 4,494.6 | -8.2% | | | 0 of 10 | |

- What it is: the mean bet is a 1.64 favorite the price makes 55.8%, the model 67.6%, and he won 65.1%. The book's
  number is squeezed toward even when its own read on a player lags.
- Other rating speeds, same rule (> 5%): +9.6% (370), +6.4% (368), +4.6% (355), +3.2% (315) - all up, z +2.6 to +4.4.
  Both players 50+ matches: +4.8% on 253.
- By league (> 5%): Liga Pro +18.1% on 129, Setka Cup +10.5% on 74, TT Cup +0.4% on 93, Win Cup -10.6% on 76.
- Two / three / five points worse than the price: +2.9% / +1.3% / -1.8%. **A thin cushion - three points of price
  and it is gone.**
- Leak checks: timed rows only +4.6% on 289 (> 8%: +13.4% on 171); the 108 rows that look like a match saved twice
  thrown out of the ratings +5.5% / +13.3%; date-only results fed to the ratings a day LATE +8.7% / +13.2%. No leak
  found.
- By how early the row was saved (timed rows): 1-4 h before +3.1% (83), 4-9 h -4.1% (68), 9 h+ +4.6% (95) - no sign
  it lives on a stale morning number, and no sign it doesn't; the buckets are too small to say.

**The Win Cup's dogs (2021)**: the model's value sides there +8.2% on 585 (dogs +11.1% on 456, both halves, placebo
0) - on top of a league whose dogs were barely losing with no model at all (-1.1%). The Win Cup has since folded;
nothing to bet. Kept as a note: a new league's lines are the softest.

**Head to head / form / fatigue (2021)** - nothing:
- won 70%+ of 5+ meetings: -7.5% on 1,779; won 80%+ of 8+: -4.4% on 394.
- LIVE cells (same-day results; fair only against a last-minute price, NOT an edge claim): a player's 1st / 2nd / 3rd /
  4th+ match of the day -10.3% / -8.6% / -8.5% / -7.9% (no fatigue signal in the price's errors); played inside the last
  45 minutes -3.4% (halves +3.0% / -11.3%); won all 2+ today -2.7%; lost all 2+ today -15.2% (583 where 630 expected -
  a man having a bad day keeps having it, and it still isn't a bet on the other side: -2.7%); last match went 5 sets
  -7.1%; same-day rematch 53 bets. The live model's value sides: -2.8% / -1.5%.

**2026, the daily leagues (3,145 matches, price read 3+ hours ahead)** - no ratings possible, so the facts the source
saved before each match:

| Cell | Bets | W-L | exp | ROI | halves |
|---|---|---|---|---|---|
| every favorite | 2,929 | 1,761-1,168 | 1,783.0 | -8.2% | -7.1% / -9.3% |
| every dog | 2,929 | 1,168-1,761 | 1,146.0 | -5.5% | -6.7% / -4.2% |
| won 70%+ of 6+ meetings | 1,516 | 953-563 | 935.8 | -4.7% | -1.6% / -7.6% |
| that, as the favorite | 1,341 | 859-482 | 854.8 | -6.5% | -4.6% / -8.3% |
| that, as the dog | 115 | 63-52 | 51.0 | +17.2% | +32.2% / -3.0% |
| won 80%+ of 8+ meetings, favorite | 582 | 405-177 | 387.0 | -2.1% | -1.3% / -2.9% |
| last 5: 4+ wins vs 1 or fewer | 451 | 269-182 | 253.9 | +1.4% | +4.8% / -6.4% |
| favorite + 70% h2h + better last 5 | 731 | 481-250 | 472.9 | -5.3% | -4.7% / -5.9% |
| price + h2h + last 5, fit on half 1, bet on half 2 (value > 0 / 3 / 6%) | 625 / 366 / 191 | | | -3.7% / -5.2% / +1.9% | |

Adding head-to-head and form to the price made the second-half forecast WORSE (0.6635 against 0.6601). In 2026 the
price already holds the easy facts. Whether a ratings model still finds the squeezed favorite in 2026 is the open
question - this file can't answer it.

A bug the check caught: the first pass of the 2026 file showed dogs at 4.00+ winning 79 of 280 where the price
expected 52 (+70%). check_2026.py: prices read at or just before the start were IN-PLAY numbers (favorites 1.35 or
shorter read "after the start" won 41.5% where the price said 83.5%). With only the prices read 3+ hours ahead the
band is 30 of 144 against 27.9. Any table tennis "edge" built on a scores site's displayed odds needs that check.

**Not testable with public data**: opening vs closing price, set / point handicaps, totals.

## 5. CAN WE BET IT?

**A free current price - yes.** One plain request each, 12/5 09:01 UTC (price_sources.py, pages/):

- **BetRivers (Kambi)** `.../listView/table_tennis.json` - Czech Liga Pro and TT Elite Series. Pre-match and live
  moneylines for both players, the start time, when the price last changed. The engine already reads this feed for
  other sports (sports_books.KAMBI). **Pre-match toll 9.0-9.7%**, live 10.7-11.2%. The pre-match numbers for matches
  9-29 minutes out had last moved 45 minutes to 6 hours earlier (six of ten had not moved in 5+ hours) - the number
  is posted hours ahead and mostly sits.
- **Bovada** `.../description/table-tennis` - Setka Cup, moneyline plus 12-16 markets a match (point spread, total
  points, game spread, correct score, race to N). The same address family the engine already reads for tennis. The
  30,000-character cut held three matches, all live (toll 7.4% / 8.2%); the pre-match toll wasn't seen.
- **Polymarket US** (public gateway) - Setka Cup and Czech Liga Pro matches listed about a day ahead as contracts. The
  one quote read was 39 bid / 61 ask - nobody making a market yet. No account limits on an exchange, but at that
  spread there is nothing to buy. Worth one re-look in a few months, nothing now.
- DraftKings / SofaScore refused a plain request - QUIET. FanDuel, Hard Rock, BetOnline: not tried (no plain feed
  known).

**How fast / when to post.** ~700 matches a day across the leagues, each about 20 minutes, the same men 4-6 times a
day. The numbers are up hours ahead and, from the one snapshot, mostly still - a play could post 1-3 hours before a
match like the tennis board does. The board's 8 AM rhythm does not fit: these run around the clock, heaviest overnight
and in the US morning.

**The books' side, in plain words.** Table tennis is a low-limit market the books price by formula and protect by
account: a few hundred dollars a bet at most, and an account that wins on it gets cut down fast. The outside log is
the proof - a model on Czech Liga Pro, 539 bets in 7 weeks at Hard Rock and BetOnline, average bet $196, biggest
$1,200: 286-253 where the prices needed 267.0 to break even, +$4,308 on $105,859 (+4.1%; first half +0.0%, second
+7.0%; z +1.7 - not proven either) - and its last line is "HALTED - sportsbooks have rate-limited the accounts."
For a picks dashboard that matters twice: friends who follow would be betting the same small, watched market.

**Integrity.** These leagues (Setka Cup especially) have had match-fixing cases and regulators in some US states have
pulled them from the menu at times. A model can't see a thrown match. One more reason for paper first.

## 6. WHAT'S REAL, WHAT ISN'T

REAL (as far as 2021 goes): the lines carry less information than a simple ratings model + the price together - soft,
as he guessed. REAL: the toll is 9-10%, so "soft" is not "beatable" - the model's value sides lose 2-5%.
A LEAD, NOT AN EDGE: the favorite the model likes 5-8+ cents more than its price. It passes the five checks on the
2021 file (both halves, 6 of 7 weeks, placebo 0 of 2,000, a point worse, 372 / 223 bets, dose-response, four model
settings, no leak found) - and it fails the checks that file cannot run: one 7-week window five years old, one
unnamed book, no second year, found after ~100 cells, a cushion that three points of price erases, and a market that
limits whoever wins on it.
NOT REAL / NOTHING: head-to-head, last 5, fatigue, time of day, the first-listed player, any plain price band.
UNKNOWN (no data): totals, handicaps, open vs close, the 2026 toll at Bovada pre-match.

## 7. IF HE WANTS TO CHASE IT (his call - nothing is wired)

A paper test, no units, off the board, its own file:

1. A free daily results feed for Czech Liga Pro / TT Elite Series / Setka Cup (final + set scores) - the ratings need
   every match, about 5 weeks of them before the first paper bet. Section 8 lists what answered a plain request.
2. Every hour: BetRivers' pre-match moneylines (the feed the engine already reads), the ratings' chance for each
   player, and a paper bet on any FAVORITE the ratings make 8+ cents on the dollar better than its price, at the
   posted number, logged with the read time.
3. Judge at 150 graded (about 2-4 weeks once the ratings are warm): under +3% at the posted price = dead, say so and
   stop; +3% or better with both halves up = the owner decides whether table tennis ever gets a unit - with the
   limits and the integrity note above in front of him.

Scope: Czech Liga Pro only (the one league with both a free price and a free results feed). Note the league in the
2021 file where the spot was strongest (Liga Pro, +18.1% on 129) was the RUSSIAN Liga Pro - a different league from
the Czech one; the paper test is a fresh question, not a replay.

## 8. RESULTS FEEDS - what answered a plain request (the second fetch_pages run)

| Site | Plain request |
|---|---|
| **tt.league-pro.com** (Czech Liga Pro's own site) | ANSWERED - today's matches, live scores, finished tournaments with winners, and the league's OWN rating number beside every player ("(713) Heczko David - (702) Machander Dalimil") - the same matches BetRivers prices. The one feed a paper test could run on; the deeper results pages were not walked |
| flashscore.com/table-tennis | answered the page shell only (scores load by script) - QUIET |
| scores24.live/en/table-tennis | answered the page shell only - QUIET |
| setkacup.com/en | "Loading application..." - a script app, QUIET |
| aiscore.com/table-tennis | 403 - refused, QUIET |
| tt-cup.com | certificate error; ttelite.pl - no such host |
| datasportsapi.com | a key-only API (free tier by sign-up) - not used |

So a paper test is possible for **Czech Liga Pro only** (results from the league's site, prices from BetRivers) - the
league the outside bet log played. Setka Cup and TT Elite Series have a free price and no free results feed.

## FILES

- `build_2021.py`, `build_2026.py`, `build_wtt.py` - rebuild the three tables from the pinned public repos
- `tt_lib.py` - the walk-forward ratings (no look-ahead), the logistic fit, the cell report
- `study_2021.py` (.out) - the market, the model, 67 cells; `study_2021b.py` (.out) - the favorite cell and the Win
  Cup taken apart, when the price was read; `check_2021.py` (.out) - the leak checks
- `study_2026.py` (.out) - the 2026 re-check and the tour; `check_2026.py` (.out) - the in-play price bug
- `outside_log.py` (.out) - the real bet log
- `price_sources.py` (.out), `pages/` - what the free price feeds showed
- `probe_jkm.py`, `probe_probets.py` - first looks at two source repos
