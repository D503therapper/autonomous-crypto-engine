# 12/6 - THE SKEPTIC'S AUDIT

The owner's ask (12/6), after Victor said "it literally thinks it's on to something that doesn't even exist ... many of
the 'edges' it points out don't exist": take every kind of play the engine bets live, put it against its own results
and the closing line, and say plainly what is holding up and what looks like noise. No spin either way.

**Nothing was wired. No pick, price, size or rule changed. No data bug was found that needed a fix** (so no code and no
test changed). Everything under "The owner's options" is his call.

Scripts (repo root, read-only, no network): `audit.py` -> `audit.out` (the plays), `tracker.py` -> `tracker.out` (the
weights / tracker tags), `kinds.json` (the numbers behind the tables).

## How it was measured

- **The plays**: the dashboard's own ledger (`sports.units_ledger`) - every graded unit play once, 9/27-12/5: **276 plays**
  (196 board, 80 early), leans out.
- **The price test**: for each bet, the closing line's no-vig chance of it winning (both sides' closing prices from
  `data/sports/games`, the juice taken out). Sum = the wins the market expected. "z" = how far the real wins are from that;
  "luck" = how often 20,000 random runs with NO edge on the market (and the juice paid) make at least the units we made.
- **The closing-line test**: did the price move our way after we bet (beat / same / worse), and "close-EV" - what the
  closing line says the average bet was worth at the price we took. **About -4.5% = a bet with no edge** (that is just
  the juice); 0% or better = the close agrees we had an edge.
- **Is the file's close a real close?** Yes: the last price read is a median 6 minutes before the start, and across all
  3,454 tracked moneyline rows the close expected 1,711.6 wins and got 1,708 - it is honest. (764 games had the last read
  1-28 minutes after the start, 12 of them over 15 minutes - small.) The engine's own `clv_record.json` says the same thing
  as this audit (beat 61 / same 70 / worse 44, +0.34 points).
- Rough parts, said plainly: a spread point is counted as 3 points of cover chance and a totals point as 2.5; the tags'
  "which way did the study say" is read off the tag's name (fade = loses).

## 1. The whole board

| | Record | Units | Flat ROI | Close expected | z | Luck alone | Beat / same / worse the close | Close-EV |
|---|---|---|---|---|---|---|---|---|
| **All unit plays** | 139-137 | **+43.5u on 241.5u** | +9.7% (95% range -4%..+23%) | 122.1 wins | +2.07 | 0.4% | 107 / 80 / 89 | -3.2% |
| Board plays | 105-91 | +38.2u on 181u | +15.8% | 88.2 | +2.44 | 0.5% | 74 / 70 / 52 | -3.2% |
| Early plays | 34-46 | +5.3u on 60.5u | **-5.5%** | 33.9 | +0.02 | 20% | 33 / 10 / 37 | -3.1% |
| Before 10/25 | 49-47 | +30.1u on 83.5u | +16.2% | 42.0 | +1.45 | 0.4% | 30 / 28 / 38 | -3.4% |
| Since 10/25 | 90-90 | +13.3u on 158u | +6.2% | 80.1 | +1.51 | 11.5% | 77 / 52 / 51 | -3.1% |
| Since 11/17 (today's sizes) | 50-41 | +13.8u on 90u | +18.0% | 41.1 | +1.89 | 7.8% | 42 / 23 / 26 | -3.9% |

What that says, both ways:

- **The engine is NOT losing.** It has won 17 more bets than the closing line expected (139 against 122). On 276 bets
  that happens by luck about 1 time in 50. That is a real lead, not proof.
- **The closing line does not see an edge.** On average the price moved our way by about half a point of win chance
  (+0.6). A real edge that pays the juice needs about 2+. The close says the average bet was worth -3.2% - a bet with no
  edge is -4.5%. So by the market's own measure these were close to ordinary bets that then won more than expected.
- **Most of the profit is old and came from big bets.** +30u of the +43u was made before 10/25 (the 5u Vikings Lock, two
  3u Brewers plays, three 2u college football long dogs). Take out the 5 biggest wins and the total is +21u. Since 10/25
  it is 90-90, +13.3u - luck alone does that 1 time in 9.
- **The bigger sizes did win more** (2u+ plays 23-11, +45u; 1u plays 35-53, -9.6u; ½u plays 81-73, +7.6u) - but the 2u
  plays did NOT beat the close (6 beat, 12 worse). 34 bets. The size picked winners so far; nothing yet says it will keep
  doing it.
- **Replay vs live**: the replays promise +15% to +17% on units. Live is +18% all-time, +8% since 10/25, +15% since
  11/17 - inside the range. Live is not "clearly below" the promise; it is also not enough bets to confirm it.

## 2. Every kind of play

Verdict rules: **HOLDING UP** = beats its price AND the close on 50+ graded; **LOOKS LIKE NOISE** = losing to its price and
not beating the close on 50+; **TOO EARLY** = under 50 graded. **No single kind has 50 graded bets.** The biggest is the
hockey Dog at 25. At 25 bets the luck is +/-45% on the ROI either way - nothing can be called dead or alive, so each
"too early" carries only a lean.

| Kind | Record | Units | Flat ROI | Close expected | Beat / same / worse | Close-EV | What its study promised | Verdict |
|---|---|---|---|---|---|---|---|---|
| Dog of the Day - hockey | 11-14 | +4.7u on 35u | -2.4% | 10.5 | 4 / 12 / 9 | -4.6% | +13.6% to +22% | TOO EARLY - at its price, loses to the close, under its promise |
| Hockey max play | 0-2 | -5.0u | - | 0.9 | 1 / 1 / 0 | - | 58% won, +31% | TOO EARLY (2 bets) |
| Dog of the Day - football | 4-4 | +10.9u on 11u | +50.6% | 2.7 | **0 / 2 / 6** | -6.1% | +13% | TOO EARLY - three long-dog wins; never beat the close |
| Dog of the Day - NBA | 2-1 | +2.8u | - | 1.3 | 2 / 1 / 0 | - | +16.5% | TOO EARLY (3 bets) |
| Lock of the Day | 12-8 | +7.1u on 21u | +5.9% | 11.1 | **11 / 4 / 5** (+1.0 pt) | -2.4% | +3% to +6% | TOO EARLY - the best closing-line record on the board, right on its promise |
| College hoops dog slot | 15-8 | +9.0u on 28u | +51.0% | 10.0 | 11 / 5 / 7 (+0.5 pt) | -3.3% | +16.5% | TOO EARLY - running hot (luck does 15+ of 23 about 1 time in 30); the close sees little |
| College hoops spread stack | 10-5 | +2.1u on 7.5u | +27.3% | 7.8 | **8 / 6 / 1** (+0.6 line pts) | -1.2% | 56% covered, +7.3% | TOO EARLY - the one kind that reliably gets a better number than the close |
| College hoops gap play | 0-2 | -3.0u | - | 0.9 | 1 / 1 / 0 | - | new | TOO EARLY (2 bets) |
| College hoops max play | 0-0 | - | - | - | - | - | 71% won | NOT STARTED |
| College football gap play (paused 11/13) | 4-13 | -5.9u on 17u | -34.5% | 6.5 | 4 / 8 / 5 | -4.0% | started at "+"; cut | Already paused - right call, nothing in its favor |
| Daily floor | 11-8 | +2.7u on 9.5u | +28.6% | 8.1 | 7 / 5 / 7 | -3.9% | -5.5% to +10% | TOO EARLY - above its promise, flat against the close |
| NBA floor | 5-9 | -0.7u on 7u | -10.1% | 5.7 | 9 / 2 / 3 (+1.5 pts) | -0.3% | +16.5% | TOO EARLY - losing, but beats the close; its judge is at 20 |
| Runner-up dog | 4-7 | +5.4u on 11u | -14.4% | 4.5 | 3 / 6 / 2 | -3.4% | +36.9% (hockey short) | TOO EARLY - the units are up only because two 2u ones hit |
| NBA favorite play | 1-0 | +0.8u | - | 0.5 | 0 / 1 / 0 | - | +23.1% | TOO EARLY (1 bet in six weeks) |
| Other value plays, favorites | 11-2 | +1.9u on 7.5u | +44.8% | 7.3 | 5 / 6 / 2 | -3.3% | about flat | TOO EARLY - hot |
| Other value plays, dogs | 9-6 | +3.3u on 9.5u | +39.3% | 6.6 | 5 / 7 / 3 | -3.1% | - | TOO EARLY |
| ⭐ Engine's best pick (a label on plays above) | 10-14 | -0.3u on 37.5u | -7.3% | 10.6 | 9 / 10 / 5 | -3.5% | +13% | TOO EARLY - at its price; the 2u ⭐ is 4-4, +0.4u. The label has picked nothing so far |
| **EARLY: altitude over** | 7-10 | **-3.7u on 17u** | -21.7% | 8.4 | 10 / 1 / 6 (-0.15 pts) | -5.8% | 59.3% won, +13.1% | TOO EARLY - clearly under its promise (7 or fewer of 17 happens 1 time in 10 if the 59% is true); the close gives it nothing; it bets 1u, up to 5 a day |
| EARLY: NBA over, main guys out | 3-1 | +0.8u | - | 1.7 | 0 / 3 / 1 | - | +11.0% | TOO EARLY (4 bets) |
| EARLY: bye-week dog | 3-4 | +1.9u on 6.5u | +19.3% | 2.6 | 5 / 0 / 2 (+4.8 pts) | +9.9% | "an ordinary dog" (11/15) | TOO EARLY - beats the close, but the engine's own study says no edge |
| EARLY: NBA opening-line play | 3-5 | -1.5u on 4.5u | -24.7% | 3.7 | 5 / 0 / 3 (+1.8 pts) | -0.6% | +19% | TOO EARLY - its judge is at 20 |
| EARLY: exam scan / best early dog | 6-2 | +11.7u on 12.5u | +74.9% | 3.0 | **0 / 1 / 7** (-2.1 pts) | -8.9% | -0.4% to +10% | TOO EARLY - the worst closing-line record of any kind; +7.7u of it is two 3u Brewers wins in October. Do not read this as an edge |
| EARLY: Europe morning NFL under | 4-1 | +1.3u | - | 2.5 | 0 / 4 / 1 | - | 17-9 | TOO EARLY (5 bets; season over) |
| EARLY: blew-somebody-out (paused 11/11) | 3-11 | -3.5u | -49.6% | 6.0 | 9 / 1 / 4 (+4.9 pts) | +7.8% | - | Paused. Beat the close and lost anyway - a reminder that 14 bets prove nothing |
| EARLY: college engine spot (paused 10/24) | 3-6 | -1.2u | - | 3.6 | 2 / 0 / 7 | -8.7% | - | Paused - right call |
| EARLY: hammered (paused 11/22) | 2-6 | -0.5u | - | 2.4 | 2 / 0 / 6 | -8.8% | - | Paused - right call |

The groups big enough to judge:

| Group | Record | Units | Flat ROI | Close expected | z | Beat / same / worse | Verdict |
|---|---|---|---|---|---|---|---|
| Whole board | 139-137 | +43.5u | +9.7% | 122.1 | +2.07 | 107 / 80 / 89 | **AHEAD OF ITS PRICE, NOT CONFIRMED BY THE CLOSE** |
| Hockey (all kinds) | 36-25 | +13.7u on 63u | +23.5% | 27.8 | +2.14 | 20 / 23 / 18 | Ahead of its price; the close is flat. Not proven |
| College hoops (all kinds) | 34-25 | +5.5u on 56.5u | +20.9% | 28.0 | +1.58 | 30 / 15 / 14 | Ahead, and the one sport that beats the close 2 to 1. The best case on the board |
| College football (all kinds) | 29-52 | +7.9u on 66u | **-9.6%** | 31.9 | -0.67 | 25 / 22 / 34 | **LOOKS LIKE NOISE** - under its price, loses to the close; the plus units are a handful of 2u long dogs |
| NBA (all kinds) | 15-20 | +1.2u on 22u | -5.3% | 14.9 | +0.03 | 19 / 9 / 7 | Exactly its price - no edge shown yet (35 bets) |
| All early plays | 34-46 | +5.3u on 60.5u | -5.5% | 33.9 | +0.02 | 33 / 10 / 37 | **LOOKS LIKE NOISE** - won exactly what the close expected; the plus units are two October baseball bets |
| Moneyline dogs | 85-107 | +31.9u | +6.1% | 78.1 | +1.03 | 69 / 53 / 70 | Ahead on units, a coin on the close |
| Moneyline favorites | 29-13 | +10.6u | +21.9% | 23.2 | +1.81 | 20 / 12 / 10 | Ahead (42 bets) |

## 3. The weights and "edges" - the tracker

The tracker logs every candidate a tag fires on, bet or not - 5,030 rows, the biggest live sample there is.

- **239 tags** have been logged (131 before 11/15, 108 since). The engine carries **93 dated rule switches** in
  `sports.py` and 13 in `sports_early.py`. There are 42 daily-study folders in 44 days and 127 study folders in all.
- Only **68 of the 239 tags have 30+ graded games; 45 have 50+**. 171 can't be judged yet.
- Of the 62 with 30+ games and a stated direction: **33 are running the way their study said, 29 the other way (53%)**.
  A coin flip gives 31. Clearly right (past the 1-in-20 mark): 4. Clearly wrong: 4. Chance alone gives about 3 of each.
- The spread of all the tags' results is **exactly what pure noise looks like** (the z scores' standard deviation is 0.98;
  noise = 1.00). Put all the studies' directions together and the pooled result is z +0.86 - nothing.
- Fair to the newer work: the 14 tags first logged since 11/15 with 30+ games are 10 right / 4 wrong. That is better than
  a coin, but they are nearly all college hoops tags firing on the same games, in three weeks. Too early.
- The ones that look real so far: the college hoops spread side off a non-D1 tune-up (58 covered of 95), the college
  hoops dog losing the turnover matchup as a fade (21 of 83 against 29.5 expected), the new-look transfer dog (64 of 148
  against 56.1). The ones clearly running backwards: the college favorite off a loss "fade" (33 of 50 against 26.8), the
  college football payback side (16 of 45), the NBA faster-dog fade (15 of 30 against 10).
- The oldest market tags the cards used to lean on - 70%+ of tickets (534 of 823 against 536.1 expected), money over
  tickets (302 of 764 against 303.1), reverse line move (172 of 441 against 175.2), "sharp dog" (41 of 113 against 43.0)
  - are dead level with the close. **There is nothing in them.**

**Why most daily "findings" are probably noise - the plain arithmetic.** The studies' own notes say they read about 450
to 1,400 cells a day (554, ~450, ~600, ~730, ~1,400). Over 42 days that is 20,000+ looks. The bar a finding has to clear
is "a random set does as well fewer than 100 times in 2,000". Read 500 things a day and **25 of them clear that bar by
luck alone, every day**. The findings that got wired cleared it at 2 to 69 in 2,000 - with 500 looks, luck hands you
between half a finding and 17 findings that good a day. The both-halves check trims that, it does not remove it. So the
placebo number on a daily finding means much less than it reads, and the honest expectation is that **well over half of
the weights added by the daily studies are noise** - nobody can say which ones. The live tracker so far agrees: a coin.
(The studies half-know this: most new weights went in "at HALF the usual weight on purpose".)

**So is Victor right?** Mostly yes on the reasons, no on the result. The specific "edges" the cards point to - this
angle, that fade - do not show up as real when you check them live; as a group they are a coin flip. But the board
itself has won more than its prices said it should. The honest read: the engine picks reasonable bets near fair prices
and has run well; the long list of named edges is not what is doing it.

## 4. The process - is "ten studies a day" adding edge?

No evidence that it is, and good reason to think it is mostly adding noise and moving parts:

- 42 days of studies produced about a dozen wired weights and 100+ tracker tags. Not one of the weights has reached its
  own judge size live. New ones are being added faster than old ones can be checked.
- Almost every weight is plus or minus 1 on a score with a gate of 4 to 8. They rarely change a pick - so they cost
  little money, but they also can't be making much, and each one is another switch, another test, another card line.
- The rulebook is 184,000 characters, `sports.py` 850,000, 880 tests. A lot of the recent bugs (re-listed games, stale
  runs, card lines) are the cost of that size.
- The one thing that worked exactly as designed is the **judge / quit rules**: the paused spots (blowout, engine,
  hammered, the college football gap play) were all losers and were all caught. That habit is worth more than the studies.

## 5. The owner's options (none wired - his call)

1. **Stop adding weights until the existing ones prove out.** Daily studies -> one a week (the Monday review), and no
   new weight goes in until a tag has reached its judge size live. Cost: nothing measurable - the weights added since
   11/19 have no live evidence either way.
2. **Raise the bar for a "finding".** Count the placebo against everything read that day: with 500 cells read, a finding
   needs "0 of 2,000" plus a live tracker record (100+ graded, clearly the study's way) before it is a weight. Until
   then it is a lead only.
3. **Make beat-the-close part of every judge.** A kind at 50 graded that is under its price AND not beating the close
   comes off. Today that test would flag: early plays as a group (34-46, flat -5.5%, 33 beat / 37 worse) and college
   football as a group (29-52, flat -9.6%, 25 beat / 34 worse).
4. **The altitude over: 1u -> ½u until its judge at 50.** It is 7-10, -3.7u, betting 1u up to five times a day (0-5 on
   12/5), and the close gives it no edge (close-EV -5.8%). Its study said 59%; 7 of 17 is a 1-in-10 result if that is
   true. At ½u the same 17 bets cost -1.8u.
5. **The exam-scan / early dogs: do not size up.** 6-2 looks great and has the worst closing-line record on the board
   (0 beat, 7 worse). It is ½u now - keep it there.
6. **The ⭐:** 10-14, -0.3u on 37.5u; at 2u it is 4-4. The 11/22 study already said the ⭐ picks no better than any other
   play. Option: keep the label, drop the 2u raise (the play keeps its own size). 8 bets is no proof either way.
7. **Stop quoting study records on the cards as reasons** ("dogs reading 4+ beat their price every season", "499-342
   since 2018"). They are replay numbers, the live check does not back most of them, and they are what Victor is reading.
8. **Leave alone:** the Lock (best closing-line record), the college hoops spread stack (beats the close 8 to 1), the
   college hoops dog slot (hot, modest support from the close), the hockey Dog at its current size. Each needs 50 graded
   before anything is said about it.

## What this audit can't say

- 276 bets is small. The flat ROI's honest range is -4% to +23%. "Ahead, not proven" is the most the data supports.
- The rules changed almost daily, so no kind has a clean sample under one rule.
- The closing line is the best yardstick there is, not a perfect one. Kinds can beat it and lose (the blowout spot) or
  lose to it and win (the football Dog) for a long time on small samples.
