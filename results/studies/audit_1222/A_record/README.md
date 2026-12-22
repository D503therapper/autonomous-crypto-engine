# 12/22 - THE FULL ENGINE AUDIT, PART A: THE LIVE RECORD FORENSICS

Where the money went, honestly. Analysis only - no engine code, rule, pick, price or size was touched. Read only:
`picks.json`, `early.json`, `pick_journal.json`, our own line tape (`data/sports/line_history`), the game files, and the
weekly review's replay rig (`weekly_1221/tlib.py`, rows under `~/.cache`, nothing re-built). No odds pull, no request
to any outside source but one plain ESPN read (refused by this sandbox's network - said below).

## The answer, plain

1. **Since 10/25 the engine is 123-129 and a push, +0.2u on 219u (board 94-96-1, +0.6u; early box 29-33, -0.4u).
   December is 49-52-1, -8.8u on 89u.** The peak was **+18.8u on 12/4**; the drop since is **-19.4u** (to +0.2u, to
   -0.6u at the low on 12/21). The owner is right about the last three weeks and the whole season is flat, not up.
2. **Take hockey out and the engine has won exactly what the prices say - 88 wins where the no-vig price expected
   87.8 - and paid the vig: -12.8u on 160u (-8%).** Hockey is 35-19, +13.0u (z +2.7 over its prices, hotter than its
   own replay). Everything profitable this season is one sport running hot.
3. **We are not on the wrong side of the market - and we are not beating it either.** 111 of 247 bets beat the
   close, 72 got a worse number, the average is +0.5 points of win chance (+2 cents). The vig on a two-way moneyline
   is 4.3 points, half of it ours. **At the no-vig close the average bet was worth -2.7%; only 45 of 186 bets were
   worth more than 0% at the close.** No kind with 10+ closes loses to the close. No kind beats it by enough to
   cover the vig. A bettor who gets the closing price and has no edge loses about 3% - we are at +0.9% flat.
4. **The live record cannot tell "no edge" from "half the replay's edge", but it is a poor fit to the replay.**
   Flat 1u on every play: a coin at the no-vig price expects -4.3% (we are z +1.3 over it); the replay's +14.0%
   expects 134.8 wins - we have 123 (z -1.5; a flat record this low or lower 3% of the time). The -19.4u drop
   happens somewhere in these 253 bets **66% of the time with no edge, 25% at half the replay's edge, 9% at the
   replay's edge**.
5. **The replay is not a replay of the board we post.** On the days both hold (10/25 -> 11/29) the rig makes 105
   moneyline plays and the live board posted 98; **only 47 are the same bet.** Those 47 went 30-17, +20.3u. The 51
   plays the live board posted that the rig never makes went **20-31, -6.8u** - the whole live shortfall. Every
   size and every "+X% both halves" in the rules is measured on a board that is half different from the one people
   bet.
6. **December's loss is the 2u plays: 4-11, -12.2u on 30u. Everything under 2u made +3.4u.** Through November the
   same tier was 13-7, +15.2u - the size is not a signal either way (a bet at ½u ran +5.9 points over its price,
   1u +0.9, 2u +4.8). Sizing as a whole cost -1.8u against the same money bet flat since 10/25; in December -5.0u.
   The dated re-sizes and pauses already in the code (12/18 hoops, 12/21 fallback hockey Dog, the paused spots)
   would have turned the season's +0.2u into +12.6u on the same plays.
7. **Grades: 312 of 312 graded picks re-derive right off the final scores.** The Steelers -144 Lock (12/20) is a
   push by the file: final 13-13 with five periods on the line score (0,10,0,3,0 / 0,7,0,6,0 - a played, scoreless
   overtime). A tie refunds a two-way moneyline. ESPN could not be reached from this sandbox to re-read the box; if
   the real game did not end 13-13 the file is wrong and it is half a unit either way.

## The ranked leaks

Cost = units since 10/25 (December in brackets). Label: **luck** = lost while at / over the price-expected count and
not losing to the close; **likely broken** = under its price AND a reason it should be (the close, the replay, or a
finding already in the rules); **clearly broken** = losing to the price and to the close. The piles overlap - a
football gap play is in 1, 3, 4 and 5. `a7_buckets.out` has the piles that do not overlap.

| # | the leak | the record | cost | the close | label | proposal |
|---|---|---|---|---|---|---|
| 1 | **Plays the raw own read loves** - a board moneyline whose OWN read sits 6c+ on the dollar over the price | 4-22-1 (prices expected 10.0, z -2.45); from 11/13: 0-7-1. Own read UNDER the price: 58-47, +17.5u (z +2.3) | **-16.2u on 27u** (Dec -6.0u) | +0.27 pts, worth -3.3% | **likely broken** - the same direction as the 11/12 calibration ("the ratings read's gap to the close knows nothing"), the 11/17 sizing study (½u plays the raw read loves: held out -5.8%, live 0-5) and the big-gap Lock rule | **Pause the 🔍 college hoops gap play** (0-3, -5.0u, all home dogs; its own replay on today's board is 14-17, +0.4%). **Needs a rule:** no play above ½u while the raw own read is 6c+ over the price; part B should take the own read's home tilt apart |
| 2 | **The home dog** (moneylines, true home floors) | 15-35 (expected 19.6, z -1.3); road dogs 37-46, +3.8u | **-9.4u on 51u** (Dec -6.9u) | +0.03 pts (road dogs +0.75), worth -4.3% | **likely broken - the same leak as 1**: home dogs with the own read 6c+ over are 2-13, -10.5u; the other home dogs 11-12, +4.3u | no new rule of its own - fix 1 |
| 3 | **College football** | 6-26 (expected 11.8, z -2.2); home dogs 4-16 | **-12.2u on 25.5u** | home dogs -1.07 pts (t -2.6), worth -7.3% | **clearly broken** on the home-dog paths (lost to the price and to the close); the season is over and the kinds are paused (gap play 1-7, hammered 1-5, blowout 1-4) | stays paused; nothing college-football posts a dog next season until it passes on the 8 AM price, not the close |
| 4 | **The 2u plays in December** | 4-11, -12.2u (the tier since 10/25: 17-19, +2.9u) | **Dec -12.2u; -9.2u more than the same plays at ½u** | +0.40 pts | **luck on sizes partly not earned**: hoops dogs at 2u 3-8, -7.2u (re-sized 12/18), the fallback hockey Dog at 2u (re-sized 12/21); the gated hockey Dog at 2u is 7-5, +6.6u | the re-sizes stand. The ⭐'s 2u on a ½u NBA Dog is 1-1; it is the thinnest 2u (weekly_1221) - the owner's option stays open |
| 5 | **Long dogs +200..+350** | 1-19 (expected 5.6, z -2.3) | **-13.3u on 15u** (Dec -5.0u) | +1.40 pts, worth +1.3% | **luck by the test** (beat the close) - but the replay says +60.8% for this band and live drifts z -2.8 from it: the replay's number here is not believable. 13 of the 20 were kinds since cut (0-13, -9.0u); still posting 1-6, -4.3u | **size down:** nothing past +200 above ½u (the hoops slot dog still posts at 1u there: 1-3) until 40 live bets say otherwise |
| 6 | **The NBA** | 16-25; the NBA floor 6-12 (its judge: 20 graded under 35% = off - it is at 33% of 18) | **-2.2u on 26.5u** (Dec -3.4u) | +0.53 pts; the floor +1.2 | **luck + an execution leak**: NBA dogs the close moved 2+ points AGAINST are 0-4, -3.5u (Nuggets, Trail Blazers - men ruled out after the 8 AM post) | let the floor's judge read at 20. The 12/1 option (an NBA dog on a second night posts only once its report is in) is the fix for the execution half - the owner's call |
| 7 | **Early spots**: hammered, blowout, the exam scan | 3-11 | **-2.7u on 9.5u** | hammered -1.34 pts (4 of 6 worse, worth -8.4%); exam scan 3 of 3 worse, -3.4 pts | hammered **clearly broken** (paused 11/22); the exam scan a red flag on 3 bets | hammered / blowout stay off. **Pause the exam scan** until it beats a close - it never has |
| 8 | **The Lock** | 2-4-1 | -2.0u on 5u | +0.84 pts | **luck** (7 bets) | none |
| 9 | **The same bet twice** | 4 doubled game-sides (three on 11/7, a board play and an early spot on one football dog) | -3.2u on 6u | - | execution | already inside the paused kinds; the one-play-a-side rule should read the early box too |
| 10 | **A price nobody else showed** | second source did not show our number on 21 of 131 (15 "no second source lists this game", 6 a half point / a few cents off): 10-11, -1.0u. Five moneylines posted 8+ cents better than the consensus: 1-4, -2.4u | about -2u | - | execution, small | keep flagging; a 2u play on a price with no second source (C Michigan +136, 12/5) should not happen - a size cap of 1u when the second look finds nothing |

Not leaks: **hockey** (35-19, +13.0u; favorite value plays 16-2 - z +2.4 OVER its replay, it will cool), **the spread
stack** (23-18, +1.5u, on its replay to the game, beats the close by +0.76 pts, t +2.1 - the one kind with 40+ bets
that both wins and beats the close), **the altitude over** (15-12, +1.4u; December 13-7), **the college hoops slot at
1u / ½u** (14-8, +7.4u - but 9 beat / 9 worse at the close, worth -4.1%: a winning record the close does not back).

## Multiple-testing honesty

- `a1_cells.out` prints 149 cells since 10/25 (100 of them with 10+ bets) and 105 for December (55); `a3_drift.out`
  reads 36 replay-drift cells. About 290 cells in all.
- Bonferroni at 5% needs |z| >= 3.48 (since 10/25), 3.32 (December), 3.20 (drift). **No losing cell survives.** The
  only cells past it are winners (hockey ½u 24-8, z +3.0, and ½u favorite value plays 16-1, z +3.2 - just short) and
  the tautological "split by the close" rows.
- Losing cells at z <= -2 since 10/25: four (own read 6c+ -2.45, +200..+350 -2.30, college football -2.17, the week
  of 12/14 -2.13). A hundred cells give 2.3 of those by chance. They overlap heavily - it is one pile of about 30
  bets seen four ways.
- Why leak 1 is still called likely broken: it was not found here. The rules already say it three times (11/12,
  11/17, the Lock's big-gap rule); the live record is the fourth look and the first one nothing was fit on.
- The week of 12/14 (9-23, z -2.1) is the worst of nine weeks; one week in nine at z -2.1 is ordinary.

## 1. The cells (`a1_cells.out`, `a6_deep.out`, `a7_buckets.out`)

Since 10/25, board + early. "exp" = wins the no-vig price at the post expected.

| cut | W-L | units | exp (z) | the close |
|---|---|---|---|---|
| ½u | 73-69-1 | +2.5u on 71.5u | 64.6 (+1.4) | +0.60 pts |
| 1u | 33-40 | -3.7u on 73u | 32.3 (+0.2) | +0.47 |
| 2u | 17-18 | +5.9u on 70u | 15.3 (+0.6) | +0.30 |
| moneyline dogs | 57-87 | -5.8u on 145u | 57.4 (-0.1) | +0.49 |
| moneyline favorites | 22-10-1 | +1.4u on 22.5u | 17.7 (+1.5) | +0.77 |
| spreads + totals | 44-32 | +4.6u on 51.5u | 38.0 (+1.4) | +0.43 |
| road | 63-59 | +7.8u | 53.6 (+1.7) | +0.77 |
| home | 32-47-1 | -9.9u | 34.8 (-0.6) | +0.21 |
| neutral floor | 7-9 | -0.8u | 7.2 | +1.14 |
| the 8 AM board | 75-78-1 | -0.5u on 142.5u | 69.3 (+0.9) | +0.62 (t +3.3) |
| added 8:30 - noon | 13-7 | +3.7u | 9.3 (+1.7) | +0.06 |
| added afternoon / night | 6-11 | -2.6u | 6.9 (-0.5) | -0.01 |
| the ⭐ (all) | 12-22 | -9.8u on 53.5u | 14.8 (-1.0) | +0.35 |
| not the ⭐ | 82-74-1 | +10.4u on 116u | 70.7 (+1.8) | +0.54 |
| Saturday | 28-45 | -10.6u on 64u | 31.6 (-0.9) | +0.55 |
| Sunday | 19-23-1 | -3.3u | 18.8 | +0.70 |
| Mon - Fri | 76-61 | +14.1u on 122u | 62.7 (+2.3) | +0.43 |
| hockey | 35-19 | +13.0u on 59u | 25.3 (+2.7) | +0.40 |
| college hoops | 58-48 | +2.6u on 95u | 50.2 (+1.5) | +0.57 |
| NBA | 16-25 | -2.2u on 26.5u | 17.4 (-0.5) | +0.53 |
| NFL | 8-11-1 | -1.0u on 13u | 8.3 | +0.23 |
| college football | 6-26 | -12.2u on 25.5u | 11.8 (-2.2) | +0.59 |

By kind (every kind, both windows, with the size and the price cuts) is in `a1_cells.out`. The ⭐: 12-22, -9.8u -
the prices expected 14.8 (z -1.0), the close +0.35 pts: the board's biggest bets losing at about chance, with the
size on them. Mid-day adds are small and split (morning adds won, night adds lost, neither beats the close).

**December by kind, the losers:** the hoops gap play 0-3 -5.0u; the gated hockey Dog 1-3 -2.0u (beat the close +1.2
pts - luck); the fallback hockey Dog 0-1 -2.0u; the NBA Dog 0-1 -2.0u (the ⭐ Knicks); the NFL Dog 0-3 -1.5u; the
college football Dog 0-1; the NBA floor 1-3 -0.9u. The winners: the altitude over 13-7 +4.6u, favorite value plays
6-1 +1.6u. The stack 16-15 -0.2u and the hoops slot 6-7 +0.0u were a wash. Home dogs in December: 2-9, -6.9u.

## 2. Live against the replay (`a2_same_days.out`, `a3_drift.out`)

**The same days.** 10/25 -> 11/29, moneyline unit plays:

| pile | record | |
|---|---|---|
| the rig, all 105 | 60-45, flat +25.5% | the rig's best five weeks of any season (2023 +25.9%, 2024 +16.4%, 2025 +12.7%) |
| plays BOTH made (47) | 30-17, live +20.3u on 54.5u | our post was the better number on 19, worse on 12 (+0.27 pts) |
| rig only (58) | 30-28, flat +12.6% | never posted |
| **live only (51)** | **20-31, -6.8u on 39u** | the football gap play 1-6, the runner-up dog 1-4, the NBA floor 2-5, the floor 7-5, the hoops slot 2-3 |

The rig runs at the close with no injury report and today's code on every day; the live board runs at 8 AM with
holds, floors that fill to two, kinds the rig has no rows for and code that changed weekly. Half the board is
different. **Proposal (needs a build, not a rule): a replay that rebuilds each live day from the 8 AM tape we now
hold (`line_history` has every look since October) and a daily line in the health check - "the rig would have
posted N, we posted M, K the same". A size should be earned on the plays both make.**

**Each kind against its own replay number** (`a3_drift.out`, 36 cells). Under 2: college football (-2.4), +200..+350
(-2.8). Over 2: favorite value plays (+2.4). Inside 2 but leaning under: the Lock (-1.9), the 1u tier (-1.9), the
NBA (-1.7), the slot at 2u (-1.6), the hoops gap play (-1.6), the NBA floor (-1.4), the runner-up dog (-1.2). On its
replay: the stack (0.0), the hoops slot (0.0), the gated hockey Dog (-0.5), the altitude over (-0.4). The 12/2-12/15
rig rows carry no board sizes, so the same-days test stops at 11/29.

## 3. The close as the sharpness test (`a6_deep.out` section 8)

How it is read: moneylines off the tape's last look before the start (the journal's close where the tape has no
later look); spreads as the half points moved (one point of spread counted as 3 points of cover chance - a
convention) plus the juice; "worth at the no-vig close" = the bet's value if the close with the vig taken out is the
true chance. The tape looks about hourly, so **the "close" is soft: the median is 40 minutes before the start and
56 of 189 are 90+ minutes old.** Three picks on re-listed games have no close we can trust.

| kind (10+ closes) | closes | beat | worse | avg pts | worth at the no-vig close | record |
|---|---|---|---|---|---|---|
| college hoops slot dog | 23 | 9 | 9 | +0.03 | -4.1% | 13-13, +1.6u |
| gated hockey Dog | 13 | 2 | 2 | +0.28 | -3.1% | 7-6, +6.1u |
| floor | 18 | 8 | 6 | +0.33 | -3.3% | 10-8, +2.2u |
| favorite value play | 18 | 8 | 3 | +0.45 | -3.2% | 16-2, +4.2u |
| runner-up dog | 10 | 4 | 2 | +0.47 | -2.6% | 4-6, +4.4u |
| altitude over | 27 | 17 | 8 | +0.72 | - | 15-12, +1.4u |
| spread stack | 41 | 23 | 10 | +0.76 (t +2.1) | -2.9% | 23-18, +1.5u |
| NBA floor | 18 | 10 | 4 | +1.20 | -0.6% | 6-12, -1.6u |

Under 10 closes and losing to the close: the NBA over (-3.45 on 5, one big miss), the exam scan (-3.38, 3 of 3),
hammered (-1.34, 4 of 6), the fallback hockey Dog (-1.34, 3 of 3), the hoops slot at +151..+199 (-1.53 on 6, 5
worse - and it went 5-2: a winning cell the market moved against). Beating the close and losing: blowout (+5.9 pts,
1-4), the NBA opening-line play (+1.75, 3-5), the NBA floor - **beating the close has not paid here: bets that beat
it by 2+ points are 31-27, -0.7u; bets that lost to it by 2+ are 17-17, +4.8u.** On 250 bets the close says nothing
about who won; it says only that the average bet was a fair-price bet with the vig on it.

## 4. Execution (`a4_exec.out`)

| leak | count | record / cost |
|---|---|---|
| grades wrong | 0 of 312 | - |
| second source did not show our price | 21 of 131 stamped (15 no listing, 6 a different number) | 10-11, -1.0u |
| moneylines posted 8+ cents better than the consensus | 5 of 59 | 1-4, -2.4u |
| picks on a re-listed game (the price in the other slot at the post) | 3 (Illinois St +100 2u, Liberty +100, FAU +187) | 2-1, +2.0u; no close; Illinois St and Liberty were posted at +100 on games the tape had +100 / -120 - the price may have been the other team's |
| posted under 60 min before the start | 4 (two NBA overs by design, Kansas St, NC State) | 2-2, -0.6u |
| the market moved 1+ pt against us inside the hour | 11 of 94 with a look | 7-4, +5.4u (no cost); the average first-hour move is +0.57 pts TO us |
| "the money's running away" cards | 7 | 2-5, -2.2u, closed -4.2 pts worse |
| OUR key man out after the post (board) | 3, all NBA floor | 1-2, -0.2u, closed -5 pts worse |
| early plays with key-man news after the post | 2 (Wyoming, Arizona St - hammered) | 0-2, -1.0u |
| the same bet twice | 4 game-sides | -3.2u on 6u |
| no close on file | 6 of 253 | - |
| closes read off the journal only (no later tape look) | 28 | no no-vig close for these |

Execution is real but small - about -6u if every row were pure cost, and most rows overlap the kinds already paused.
It is not where the season went.

## 5. Sizing (`a5_sizing.out`)

| window | as posted | every play ½u | flat, the same money | today's sizes on the same plays |
|---|---|---|---|---|
| since 10/25 | +0.2u on 219u | +1.2u on 126.5u | +2.0u (sizing cost -1.8u) | **+12.6u on 186u** |
| 10/25 -> 11/30 | +9.0u on 130u | +3.3u | +5.7u (sizing made +3.3u) | +16.7u |
| December | -8.8u on 89u | -2.2u | -3.8u (sizing cost -5.0u) | -4.1u |
| the week 12/14 | -16.2u on 31.5u | -7.6u | -14.5u (sizing cost -1.7u) | -12.7u |

The size tiers do not sort the plays: over the price, ½u bets ran +5.9 points a bet, 1u +0.9, 2u +4.8. In November
the 2u tier was the engine's best (13-7); in December its worst (4-11). The 1u tier is the weak one all season
(33-40, -3.7u) - the paused football gap play is 8 of those losses. **A bigger size has not been a better bet live;
it has been the same bet with more money on it.** That is what part 2's same-days result would predict: the sizes
were earned on a board that is half different.

## What I could not do

- ESPN is not reachable from this sandbox (the network refused it) - the Steelers box was not re-read.
- The replay rig's rows for 11/30 on carry no board sizes - the same-days test covers 10/25 -> 11/29 only.
- The close is our hourly tape, not a true closing line; a sharper close would move the "worth" column by tenths.
- Spreads are turned into win chance at 3 points a point of spread; totals at 1.5. A convention, not a fit.
- 253 bets. Every label above is a read of small numbers; the only thing this sample says firmly is that the season
  is flat, hockey carried it, and the board did not beat the close by the vig.

## Files

`arec.py` the loader · `a1_cells.py/.out` every cut + the correction · `a2_same_days.py/.out` the rig against the
posted board · `a3_drift.py/.out` each kind against its replay number + the three stories · `a4_exec.py/.out`
execution · `a5_sizing.py/.out` sizing + the bankroll's run · `a6_deep.py/.out` the big cells taken apart + the
close by kind · `a7_buckets.py/.out` the piles that do not overlap.
