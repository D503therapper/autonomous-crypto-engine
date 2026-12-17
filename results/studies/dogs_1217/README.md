# 12/17 - THE 2u DOGS: "our 2-unit plays are getting killed and the 1-unit plays hit"

The owner, 12/17: *"I feel like our 2-unit plays are just fucking getting killed ... it grades these best picks or
great picks with 2 units, and then we get smoked on the 2-unit plays, and then like the 1-unit fucking plays hit ...
Fable needs to figure out what we're doing wrong and how we can improve these reads on these underdogs. I want Fable
to run 20 studies."*

## The answer, plain

1. **The 2u plays as a whole are NOT getting killed. One half of them is.** Since 10/25 every play at 2u or more is
   **16-14, +11.5u on 61u (+18.9%)** - the best tier on the board. Hockey's 2u plays are **11-7, +12.0u**. College
   hoops' 2u plays are **3-7, -5.2u**. That is the whole leak.
2. **He is right about what he sees in college hoops.** The hoops dogs the engine posted at 1u (a dog read of 4) went
   **10-5, +7.8u**; the ones it called its best and posted at 2u (a read of 5+) went **2-7, -7.2u**. If the two were
   the same bet, the 2u ones landing this far behind happens 2.3% of the time.
3. **What was wrong: the hoops dog read is a good GATE and a bad LADDER.** A read of 4 or better picks winning dogs
   (replay 105-102, +21.6%, every season). But a read of 5, 6 or 7 does not win more than a read of 4 - on the board
   today's code builds, read 4 is 43-39 (+12.6 points of win chance over the close) and read 5+ is 33-34 (+9.1). The
   2u size was put on a "bigger read wins more" that was found on 45 plays in November and is not there now.
4. **Fixed, from the 12/18 games:** every college hoops slot dog at a read of 4+ is **1u** (the road dog at a read of
   3 stays ½u) and the 🔍 hoops gap play is **1u flat**. No hoops dog is 2u off its read any more. A pick already
   posted keeps its units.
5. **The last two weeks (12/3 -> 12/16) at 2u: 1-5, -7.5u.** The prices expected 2.5 wins; a run this bad or worse
   happens 22% of the time; we beat the closing price on 3 of the 6 and were worse on 1. The two hockey losses (Flyers
   3-4, Flames 3-4 in overtime) are fair bets that lost - hockey's 2u is 142-124, +17.1% on the replay and 19-12 this
   season. The three hoops losses (C Michigan, Fairfield, Pacific) are the leak in point 2.
6. **Nothing else moved.** Hockey's 2u Dog and runner-up, the 💎 max plays, the football Dog, the ⭐'s 2u on a Lock /
   a Dog: all checked against the new rows, all earning. 20 studies, about 330 cells read; three things came out as
   watches / options (below), none wired.

## The rigs

- **Live** (`a_live.py`): every graded unit play since 10/25, `picks.json` + `early.json` through
  `sports.units_ledger`, the close off the game files. 220 plays.
- **R3 + NEW ROWS** (`xlib.py`): the board today's code builds, every board day at the closing price, every moneyline
  side with its dog score, the score's parts and the college hoops dog read and its parts. The 11/30 rows (2023-10-01
  -> 2026-11-29) **plus a new chunk built for this study: 11/30 -> 12/15, 1,634 sides** (`dogs_1117/funnel6.py`, rows
  in `~/.cache/d503_dogs1217`). 51,792 sides. Train = to 6/30/2025, held = 7/1/2025 -> 10/12/2026, **NOW = this season
  (10/13 -> 12/15) - the only stretch nothing was fit on.**
- **The raw hockey rig** (`s12b_b2b_clock.py`): every NHL regular-season game on file 2018-26 at the close, nothing fit.
- **THE BAR**: both halves, most seasons, a price-matched placebo under 5% (100 of 2,000), the worst stretch within
  x1.5, a point worse than the close. About 330 cells were read - a single cell at z 2 is what that many looks produce.
- **Said once:** the dog score's weights and the read's points were set with train + held seen. "This season" is the
  only clean look and it is 2 months.

## PART A - the truth first (`a_live.out`)

| since 10/25, board + early box | record | units | flat ROI | the close expected | beat the close (worse) |
|---|---|---|---|---|---|
| **2u+** | **16-14** | **+11.5u on 61u** | +20.9% | 12.9 wins (z +1.2) | 9 of 30 (8), +0.19 pts |
| 1u-1.5u | 29-36 | -3.9u on 65.5u | -5.3% | 29.3 (z -0.1) | 29 of 65 (20), +0.65 pts |
| ½u | 66-59 | +4.5u on 62.5u | +7.3% | 57.1 (z +1.6) | 57 of 125 (31), +0.69 pts |
| all | 111-109 | +12.1u on 189u | +5.4% | 99.3 (z +1.6) | 95 of 220 (59), +0.61 pts |

| the 2u tier by stretch | record | units | this bad or worse if the prices are right |
|---|---|---|---|
| 10/25 -> 11/8 | 3-0 | +6.7u | |
| 11/9 -> 11/23 | 8-4 | +12.1u | |
| 11/24 -> 12/2 | 4-5 | +0.3u | 65% |
| **12/3 -> 12/16** | **1-5** | **-7.5u** | **22%** |
| since 11/17 (the max-profit sizes) | 11-13 | +2.0u | 70% |

In the same two weeks the 1u plays went 12-7, +5.6u (the altitude over 8-6, the hoops slot at a read of 4 4-0). That
is exactly what he saw.

| the 2u tier by kind, since 10/25 | record | units |
|---|---|---|
| hockey Dog of the Day | 8-5 | +9.0u |
| hockey runner-up dog | 3-0 | +8.0u |
| NBA Dog (the ⭐'s 2u) | 1-0 | +2.4u |
| the exam-scan early dog (Minnesota) | 1-0 | +2.3u |
| **college hoops dog slot at a read of 5+** | **3-6** | **-3.2u** |
| **🔍 hoops gap play at a read of 6+** | **0-1** | **-2.0u** |
| 💎 hockey max play | 0-2 | -5.0u |
| the ⭐ at 2u+ | 8-8 | +3.4u |

**Hockey 2u: 11-7, +12.0u. College hoops 2u: 3-7, -5.2u.** Nobody is fading our 2u dogs after the post: the close
was shorter than our price 9 times, longer 8, the same 13.

All 30 plays, with the read, the dog score, the close and the result: `a_live.out`.

## PART B - the 20 studies (`s_studies.out`, `s1b_dose.out`, `s12b_b2b_clock.out`, `s16b_disagree.out`)

(pts) = points of win chance over the no-vig close. Train / held / NOW in that order.

### College hoops - where the 2u is losing

| # | the question | what the rows say | verdict |
|---|---|---|---|
| **1** | Does the read that earns 2u (5+) win more than the 1u band (4)? The slot built as live. **New rows: today's code + this season.** | read 4: 43-39, +12.6 pts (+8.6 / +5.5 / **10-2**). read 5+: 33-34, +9.1 pts (+11.8 / +19.4 on 10 / **5-10**). 5+ better than 4 in 2 of 4 seasons. A random draw of read-4 plays is as good as the 5+ ones **1,681 of 2,000**. | **THE FINDING. Wired: no 2u off the read.** |
| 1b | The dose by itself, the test a size stands on | before this season 5+ ran +5.7 pts over read 4 (z +0.6, placebo 105 of 2,000 - at the line). **This season -47 pts (z -2.5).** Everything -3.5 (z -0.4). A quarter of Kelly on the low end of the 5+ win rate: 1.0u at one standard error, 0 at 1.5 (read 4: 2.7u / 1.6u). Live: read under 5 14-6, read 5+ 2-7 (Fisher 2.3%). | the size is not earned |
| **2** | Calibration: a read of N says N points over the close - delivered? (every dog, both teams 4+ games) | read -6 or worse **-5.0 pts**, -5..-3 -1.8, -2..-1 -1.5, 0..1 +0.9, **2 +8.8** (229-280, z +4.2), 3 +8.9, **4 +12.3**, then it stops: **5 +8.6, 6 -0.3 (10-15), 7+ +24 on 14**. | the read sorts dogs right up to the gate and not past it - a gate, not a ladder |
| **3** | What is the read made of at 4+? Which part is over-weighted? | the STUDY WEIGHTS carry it: read 3+ with 2+ points of weights **113-97, +13.4 pts** (z +4.0; +14.7 / +12.4 / +10.5 - every stretch). Read 3+ carried by the ratings / the facts (weights under 2): **37-50, +1.4 pts** (-2.4 / +1.3 / 9-8). The "+2 more at a 15-point efficiency gap" buys nothing: ratings +4 dogs 28-33, +7.7 pts against 32-24, +12.7 for ratings +2. | **a LEAD** - the efficiency gap's extra 2 points is what makes most reads of 6 and it is the band that loses; this season's ratings-carried dogs went 9-8, so no weight comes off yet. Judge below. |
| 4 | Should the 2u stop at +150 like hockey's? | read 5+ at +100..+150 24-22 (+8.5 pts), past +150 9-13 (+8.4 pts). The same. | dead - no price split |
| 5 | Home / true road / neutral for the 2u band | read 5+: home 9-5, road 17-20 (+5.1 pts), neutral 7-10 (+2.6; this season 2-6). Read 3-4: road 77-71 (+11.5), neutral 23-22 (+12.2). | nothing clears (14-37 plays a cell) |
| 6 | Thin data: a read of 5+ on 4-7 games | 5+ on 4-7 games **13-17, +3.4 pts** (this season 3-7); on 12+ games 12-9, +17.1. By month: Nov-Dec 21-27, Jan-Mar 12-7. Read 3-4 does not care (4-7 games 39-34, +13.6). | **a LEAD** - the big read is at its worst on thin data; 19 plays say it works in league play. The judge at 40 will see January. |
| 7 | The dog that opened as the favorite (the line flipped - Pacific) | hoops: 452-494, +3.6 pts (z +2.2; both halves; not at a neutral site +2.9, placebo 156 of 2,000); posted ones 35-25. Hockey the other way (-1.3; this season 30-52). | hoops: under the bar, not a fade - a flipped hoops dog is no worse a bet. Nothing. |
| 8 | Does the market fade our 2u dogs? | hoops read 5+ the money LEFT: 26-23, +13.8 pts; came to it: 0-4. Hockey 2u: money to it +9.8, flat +9.0. Live 2u: beat the close 9, worse 8. | dead - the move does not sort them |

### Hockey - where the 2u is winning

| # | the question | what the rows say | verdict |
|---|---|---|---|
| **9** | Calibration of the hockey dog score (+100..+150) | under -3 **-3.8 pts**, -3..0 -0.4, 0..3 +6.6, 3..6 +2.5, **6..7 +12.3 (132-104, z +3.8, 4 of 4 seasons, this season 19-9)**, 8+ 16-13 (+10.6). Posted at 2u: **142-124, +17.1%** (+13.2% / +17.0% / 19-12), placebo **2 of 2,000**. | hockey's 2u is earned. Stays. |
| 10 | Stacking: angles far past the cap of 6 - double counting? | no: 6..8 +7.7 pts, 8..10 +13.7, 10..12 +12.9, 12+ 9-3. Nothing against the dog 82-63 (+13.0) vs an angle against it too 60-61 (+5.7). NBA posted dogs with 0-1 angles for them 32-58, -17% against 72-57 with 2+. | the cap is right. The NBA thin-reason dog is the NBA floor - its own judge is at 18 of 20 (6-12). |
| 11 | The Dog (best score) vs the runner-up (second) | the best 123-129, +11.4%; the second **45-23, +48.6%** (placebo 4 of 2,000); on a two-dog day the best is 31-37. The own-read term that orders them sorts nothing. | both are already 2u - right. The engine's ORDER between two gated hockey dogs is worth nothing, so no size or ⭐ rule rides on it. |
| 12 | The favorite's back-to-back when its first game was a DAY game (the 12/15 Flames spot) | R3: 26-29 hours 6-14 (posted 3-7). **Every hockey game 2018-26**: a rested dog vs a favorite inside 24.5 hours **167-194, +10.0% (z +2.1)**; 24.5-26 hours 52-80, -6.5%; 26-29 hours 13-23, -11.5% (placebo 368 of 2,000). | **a WATCH** - the b2b edge lives in the true night-to-night spot; 36 afternoon-first games in eight seasons can't carry a rule. The 💎 on the replay: 17-11. |
| 13 | The repeat Dog (the Flyers five times) | a team that was ours inside 10 days 42-44, +14.5%; a fresh team 128-116, +18.1% (placebo 731). | dead |
| 14 | Inside the 2u price band; home / road | +100..+115 72-48, +116..+130 41-48, +131..+150 29-28; road 127-110, home 15-14. | dead - no order |
| 15 | Time of season | Oct 16-10, Nov 28-25, Dec 30-24, Jan 22-24, Feb 9-8, Mar-Apr 32-27. | dead |
| 16 | The read cells on the hockey Dog (12/14's watch, the new rows) | the Dog, weighed under / own over 14-21 (placebo 68 of 2,000); the two disagreeing cells together **21-37** against 82-67 when the reads agree (placebo 0). **But it fails every robustness check**: the runner-up goes the other way (8-2), against the no-vig price the sign flips (54-48 vs 49-56), every hockey dog shows no gap, live 2-2. | **the owner's option, not a rule** (numbers below) |
| 17 | The hockey dog under the gate as a ½u floor play | +100..+150 **20-41, -28.0%** (-24% / -20% / 0-4, 0 of 4 seasons, placebo 11 of 2,000); +151..+350 16-9. **Live the short ones are 7-4.** | **a WATCH / option** - found among ~330 cells and live says the opposite |

### NBA / football / the tier

| # | the question | what the rows say | verdict |
|---|---|---|---|
| 18 | The NBA dog score by band | 2..4 47-49 (+8.9 pts), 4..6 24-20 (+13.7; this season 0-5), the NBA Dog at +150 or shorter 12-4. The NBA floor this season **9-20**. | the ⭐'s NBA Dog cell holds; the NBA floor's judge decides it at 20 |
| 19 | Football: the Dog at +100..+150 and past it | college Dog short 10-6, long 4-5; college score 8+ 18-18 (+12 pts); NFL three posted. | nothing to size |
| 20 | The whole 2u tier, each kind, with the new rows | **201-170, +21.3%** (+18.6% / +23.9% / 27-22 +25.6%, 4 of 4). Without college hoops **168-136, +21.8%, this season 22-12.** College hoops 33-34, this season **5-10**. | the tier is right; its hoops half is the one that stopped earning |

## PART C - what is wired (from the 12/18 games)

**`sports.DOGS_1217_FROM = "2026-12-18"`, `NCAAB_NO_2U_READ`, `dogs_1217()`, `ncaab_slot_2u_read()`, `gap_units()`** -
test `test_dogs_1217_the_college_hoops_dog_read_earns_no_2u_from_the_12_18_games_and_a_posted_pick_keeps_its_units`.

- A college hoops **dog slot** play at a dog read of 5+ is **1u** (was 2u since 11/17). The stamp the pick posts with
  (`ncaab_play.two_at`) is 99 = "no read earns 2u"; a pick stamped 5 or 6 before keeps its 2u.
- The **🔍 hoops gap play** at a read of 6+ is **1u** (was 2u since 11/4) for a pick dated 12/18 on; a pick dated
  before keeps its 2u (Bowling Green +110 of 12/16).
- Untouched: the gate (4), the road gate (3, ½u), the read and every weight in it, which dogs post, hockey's 2u Dog and
  runner-up, the 💎s, the football Dog, the ⭐'s 2u on a Lock / a Dog of the Day, the favorite slot, the spread stack.
- `DOGS_1217_FROM = None` puts the 11/17 / 11/4 sizes back - the owner's call.

**What it does to the money** (`s1b_dose.out`, the slot on the replay, 3.2 years):

| the slot's sizes | units | a year | worst stretch | this season |
|---|---|---|---|---|
| before: ½u / 1u / 2u at 5+ | +52.9u on 245u | +16.5u | -12.8u | +8.0u on 43.5u |
| **now: ½u / 1u flat at 4+** | **+39.9u on 178u** | **+12.5u** | **-9.8u** | **+9.6u on 28.5u** |

About 4u a year less IF the replay's read-5+ dogs are as good as the read-4 ones - those 4u are 67 more units bet at
the same edge, not a better bet. Live it would have saved 3.6u in five weeks. The gap play: +6.0u on 50u -> +3.4u on
37u.

**The judge.** The live read-5+ slot / gap plays from 11/17 on (2-7 so far), read at 40 graded off `picks.json`
(`ncaab_play.dog_read`): if they have won more against their closing prices than the read-4 plays over the same
stretch, the five checks are run for 2u again. The Monday review reads it.

## The owner's options (not wired)

| option | what it does | the numbers | recommended? |
|---|---|---|---|
| every hoops slot dog at a read of 4+ at **2u** | the read is one bet - bet all of it bigger | replay +74.8u on 327u, **+23.4u a year**, worst stretch -17.6u (x1.38), both halves up, 4 of 4 seasons; Kelly's low end 2.7u at one standard error, 0.9u at two | **no, not yet** - its later half was 10-12 before this season's 10-2; sizing up off a hot five weeks is how the 5+ got its 2u. Read it again when the slot reaches its 50 (about 28 graded now). |
| the 11/17 sizes back (`DOGS_1217_FROM = None`) | 2u at 5+ again | +4u a year on the replay if the 5+ edge is real; live 2-7 | no |
| the hockey Dog at 1u when its two reads disagree about the price | half size on the Dog's soft cell | replay +50.7u on 356u against +38.8u on 414u, worst stretch -25.0u -> -15.4u; but the cell fails every robustness check and live is 2-2 | no - a watch for the Monday review |
| the hockey floor skips a dog at +100..+150 (fallback only) | drops the floor's losing half | replay 20-41, about +2.7u a year at ½u; live those dogs are 7-4 | no - live says the opposite |
| the hoops read without the "+2 more at a 15-point gap" | takes the over-weighted part off the read | the dogs it would drop from the slot 16-24 on the replay (-34% train / +4% held), 5-2 this season | no - a lead; judged on the live slot dogs whose study weights are under 2, at 30 graded |

## Watches for the Monday review

the read-5+ band's judge at 40 (2-7) · the slot dogs carried by the ratings (study weights under 2) at 30 · the
hockey Dog when its reads disagree (21-37 on the replay, 2-2 live) · the hockey floor's short dog (20-41 / live 7-4) ·
the b2b favorite off an afternoon game (13-23 at the close 2018-26) · the hoops read on 4-7 games · the NBA floor at
20 (6-12).

## The CLAUDE.md bullet (NOT added - the rulebook is the main session's / the owner's to edit)

> - **🐶 THE COLLEGE HOOPS DOG READ EARNS NO 2u - EVERY SLOT DOG AT 4+ IS 1u, THE 🔍 HOOPS GAP PLAY 1u FLAT, FROM THE
>   12/18 GAMES (12/17 FABLE - THE 2u DOGS; the owner, 12/17: "our 2-unit plays are just fucking getting killed ...
>   and then like the 1-unit fucking plays hit ... figure out what we're doing wrong and how we can improve these reads
>   on these underdogs ... run 20 studies"; results/studies/dogs_1217/, sports.DOGS_1217_FROM / NCAAB_NO_2U_READ /
>   dogs_1217 / ncaab_slot_2u_read / gap_units; test test_dogs_1217_*).** The 2u tier is NOT the leak - live since
>   10/25 16-14, +11.5u on 61u, hockey's 2u 11-7 +12.0u, the replay's 2u tier without college hoops 168-136 +21.8%
>   (both halves, this season 22-12) - its college hoops half is: live the slot / gap dogs at a read of 5+ 2-7, -7.2u
>   while the read-3 / read-4 ones went 14-6, +10.4u (Fisher 2.3%). The 11/17 size stood on a DOSE (a read of 5+ wins
>   more against its price than a read of 4) found on 45 plays; on the board today's code builds (2023-10 -> 12/15)
>   read 4 is 43-39 at +12.6 points over the close and read 5+ 33-34 at +9.1 - before this season +5.7 points the
>   right way (z +0.6, placebo 105 of 2,000), THIS SEASON -47 (read 4 10-2, read 5+ 5-10), together -3.5, a random draw
>   of read-4 plays as good 1,681 of 2,000, 5+ better in 2 of 4 seasons, Kelly's low end 1.0u. THE READ IS A GATE, NOT
>   A LADDER (calibration: it sorts dogs from -5 points at a read of -6 to +12 at a read of 4 and no further). The slot
>   at 1u flat: +12.5u a year, worst stretch -9.8u, against +16.5u / -12.8u - the 4u a year is more units bet, not a
>   better bet. A posted pick keeps its units (the stamp ncaab_play.two_at; the gap play by its date); None = the old
>   sizes. THE JUDGE: the live read-5+ plays from 11/17 at 40 graded (2-7) - winning more against their closes than the
>   read-4 plays = the five checks for 2u again. HOCKEY'S 2u IS EARNED AND STAYS (142-124 +17.1%, placebo 2 of 2,000,
>   this season 19-12; the score's gate band +12.3 points, z 3.8). NOT WIRED, THE OWNER'S OPTIONS: every slot dog at
>   4+ at 2u (+23.4u a year on the replay, worst stretch x1.38 - its later half 10-12 before this season's 10-2; never
>   off a hot five weeks, read again at the slot's 50), the hockey Dog at 1u when its two reads disagree about the
>   price (21-37 on the replay but the runner-up, the no-vig price and live all say no), the hockey floor skipping a
>   dog at +100..+150 (20-41 on the replay, 7-4 live). LEADS, never weights without new games: a hoops read carried by
>   the ratings / the facts with under 2 points of study weights is a fair dog (37-50, +1.4 points, against 113-97,
>   +13.4 with the weights - the "+2 more at a 15-point efficiency gap" buys nothing); the read of 5+ on 4-7 games
>   (13-17); the hockey b2b spot when the favorite's first game was an afternoon game (13-23 at the close 2018-26 - the
>   edge is night-to-night, 167-194 +10.0%). DEAD, not re-studied: a price split inside the hoops 2u, the flipped
>   favorite, the line move on the read's dogs, stacking past the cap (more angles is not worse), the repeat Dog, the
>   price / month / venue inside hockey's 2u.

## Limits

The board replays at the closing price with no injury report; live posts at 8 AM with one. The hoops slot here is
rebuilt from the read on every row (the best two a night, the road gate of 3) - 207 plays in 3.2 years; the 11/17
study's 2018-22 rows are not on this machine, so "before this season" here is 2023-26 only. The 5+ band is 67 replay
plays and 9 live ones: a size was taken off because its reason is not there, not because the band is proved a loser -
it still made +19% on the replay. This season is two months. The hockey findings ride on 266 posted 2u plays.

## Files

`a_live.py / .out` Part A, every 2u play listed · `a_live_rows.json` the ledger rows · `xlib.py` the rig ·
`s_studies.py / .out` the 20 studies · `s1b_dose.py / .out` the dose test, Kelly, the live read bands, the size rules
· `s12b_b2b_clock.py / .out` the favorite's back-to-back by the clock on every hockey game 2018-26 ·
`s16b_disagree.py / .out` the hockey Dog's two reads, the robustness checks, the live list.
