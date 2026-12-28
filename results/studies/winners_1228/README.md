# 12/28 - PICK WINNERS IN EVERY SPORT

The owner, 12/27 night: "You can't just take out sports, though. That's the thing. We're betting all these sports
that I said. We're not removing these sports because we've been losing. That's not okay. We need to pick winners."

So the 12/27 core board is OFF (`sports.CORE_FROM = None`): football (NFL + college, the night pick, the early
football spots) and the NBA dog post again. A whole sport or a whole kind of play is never cut again. This study is
about picking the winners INSIDE each one.

## How it was measured

- `rig.py` - the one-league replay rig (rebuild_1228's, on dogs_1117/funnel6) pointed at football: every board day
  2018-08 -> 2026-12-27 rebuilt the way the 8 AM post builds it, at the CLOSING price, on today's code, every dated
  2026 gate open, no injury reports. NFL 9,672 rows, college football 21,914. NBA: rebuild_1228's nine-season rows.
  Rows live in `~/.cache/d503_winners1228/rows` (never the repo); the rig run AGAIN on the wired code is in
  `rows_after` (`f4_after.py` reads both).
- The standing bar: both halves (football 2018-21 / 2022-26, the NBA 2018-22 / 2023-26), most seasons, a
  price-matched placebo under 5% (2,000 draws), a point worse than the close, the worst stretch within x1.5.
- nflverse's `games.csv` (1999-2026: head coaches by game, closing moneylines and spreads from 2006) for the coach /
  building / head-to-head questions - a plain anonymous `git clone` of github.com/nflverse/nfldata.

Scripts and outputs: `f1_football` (calibration, dose, every kind), `d1_drift` (the live picks beside their replay
rows), `f2_study_part` (the study part against the own-read term), `f3_nfl_rules` (the rules simulated),
`n2_nba_dogs` (the NBA dog), `c1_coach` (coaches, buildings, head-to-head), `f4_after` (the board after the wiring).

## What was found

### 1. Football dogs: the studies pick winners, the old own read does not

The dog score is two things added together: the engine's OWN read over the close, and the STUDY part (every dog
study, capped at +-6).

| | a point of the STUDY part is worth | a point of the OWN-READ term is worth |
|---|---|---|
| NFL (1,964 dogs) | +1.03 pts of win chance (z +3.1; halves +1.19 / +0.93) | -0.35 (noise) |
| College (3,072 dogs) | +0.91 (z +3.2; halves +0.63 / +1.05) | -0.06 (noise) |

Live, the three NFL Dogs since 11/1 posted at scores of 9.4 / 10.5 / 8.6 - their study parts were 4.0 / 3.3 / 5.1
and the rest (+5.4 / +6.5 / +2.6) was the own-read term. In the replay that term is ~0 (it is capped, then zeroed
past 12). The gate of 8 was being cleared by the part that knows nothing.

**NFL** (dogs +100..+350, never a trap, never fighting):

| | record | ROI at the close | halves | seasons | placebo | a point worse |
|---|---|---|---|---|---|---|
| today's gate (score 8+, own read over the price) | 15-25 | -8.8% | -5.0% / -20.1% | 3 of 6 | 822 | -11.0% |
| study part 5+ | 46-62 | +23.0% | +14.6% / +30.0% | 8 of 9 | 34 | +19.4% |
| ... the old own read likes it | 12-26 | -16.4% | | | | |
| ... the old own read does not | 43-42 | +46.3% | | | | |
| study 5+ with a named reason / with none | 23-28 / 23-34 | +24.3% / +21.9% | | | | |

The own-read rule kept the losing half. WIRED: the NFL Dog gate is the study part at 5+, the own-read rule and the
score gate are off in the NFL, the studies a dog carries are its named reason.

Where the edge sits (study 5+, by price and floor - `f4_after`, the board the wired code builds):

| | record | ROI |
|---|---|---|
| road, +100..+199 | 21-26 | +8.1% (halves +16.6% / +2.9%) |
| road, +200..+350 | 19-22 | +63.8% (halves +53.3% / +72.0%, 7 of 9 seasons) |
| home, any price | 6-13 | about -30% |
| the board's Dog of the Day (takes a dog under +200 first) | 24-41 | -7.0% |
| the runner-up dog it posts beside it | 21-19 | +73.9% (both halves, placebo 0 of 2,000) |

So NO cell of it earns the Dog's 2u: the short dog is ordinary, the long road dog is the winner and is ½u by the
12/22 cap anyway. WIRED: the NFL Dog through the study gate is ½u (stamped), the runner-up stays ½u - together they
are the pool's +23% (+12.5u on 52.5u, halves +3.7u / +8.8u, worst stretch -4.5u). The 2u would have sat on the
weakest cell (the Dog at the 10/30 price split: +1.2u on 79u, worst stretch -14.6u).

The NFL board after the wiring, every unit play: 164-244, +6.2u on 219u (halves +9.3u / -3.1u, worst stretch -9.4u)
-> 176-235, +16.1u on 205.5u (halves +12.4u / +3.6u, worst stretch -10.8u). The plays the wiring dropped went
25-60, -26.6% (both halves); the ones it added 37-51, +18.2% (both halves).

**College football** - today's gate works and stays (99-120, +18.9%, both halves, placebo 21). The dogs it turns
away whose study part is 4+: 53-43, +38.5% (halves +26.8% / +42.6%, placebo 5 of 2,000). WIRED: either gate posts.
The board after: the college Dog 41-40 +27.6% -> 66-59 +27.9% (road 27-16 +48.3%, 8 of 9 seasons), its money
+22.7u -> +49.9u, worst stretch -11.8u -> -13.3u; every college unit play +18.4u on 257.5u -> +40.6u on 313u
(halves +0.7u / +17.7u -> +3.6u / +37.0u, worst stretch -13.2u -> -16.1u).

### 2. The daily floor's NFL dog

By study part: under 2 50-107, -13.4% (both halves down); 2+ 70-91, +13.8% (+21.6% / +10.5%). WIRED: an NFL floor
dog needs a study part of 2+ (under it = a fallback, never posted while the forced play is off).

### 3. The NFL Lock

Lock-grade NFL favorites by how far the read sits over the no-vig close: under 5 points 56-37, +2.8%; 5+ points
4-10, -49.3%. Every NFL favorite at any price with a read 5+ over: 64 of 106 where the close expected 72.3
(-17.4%, both halves). College runs the other way (28-16 at 5+). WIRED: an NFL favorite 5+ over is not Lock-grade.
The NFL Lock stays ½u and never the star; after the wiring it is 32-28, -8.1% (was 32-30, -11.0%) - still the
weakest kind in football, kept at its smallest size, not cut.

### 4. The NBA dog

A point of dog score is worth +0.65 (z +4.7, both halves); it is all the study part (+0.61); the own-read term is
noise. The day's best NBA dog at +100..+199, by the bar on its score:

| bar | record | ROI | halves | seasons | placebo | a point worse | ESPN's open (2023 on) |
|---|---|---|---|---|---|---|---|
| 0+ (the NBA floor's bar) | 356-431 | +8.2% | +5.0% / +15.2% | 6 of 9 | 5 | +5.6% | +22.6% |
| 3+ | 132-133 | +18.4% | +12.5% / +33.6% | 7 of 9 | 3 | +15.7% | +41.3% on 74 |
| 4+ (today's Dog gate) | 79-86 | +14.0% | +4.3% / +37.6% | 5 of 9 | 50 | +11.3% | +44.8% on 48 |

The 3..4 band rode the ½u NBA floor at 46-42, +23.1%; the floor's 0..3 dogs are 171-243, about -1% (a coin).
WIRED: the NBA Dog gate is 3. The sizes are the NBA Dog's own (1u own read over the price, else ½u); the NBA floor
keeps posting at ½u (a kind is never cut).

The NBA board after the wiring (the rig run again, NBA only): the Dog of the Day 79-85, +14.7% (placebo 32) ->
132-133, +18.4% (halves +13.1% / +31.9%, 7 of 9 seasons, placebo 3 of 2,000), its money +12.1u -> +24.4u, worst
stretch -4.5u -> -6.3u. The NBA floor without those dogs is 171-244, -0.8% - a coin at ½u, the price of an NBA play
on a day with no better one. Every NBA unit play: +30.5u -> +31.2u - the gate moves the right dogs under the Dog's
label and size, it does not find new money by itself. On a real board the Dog of the Day is ONE pick across every
sport, so an NBA dog at 3..4 behind a gated hockey dog still rides the NBA floor.

### 5. This season is below the replay in every one of these cells

NFL study 5+ 5-4; college study 4+ 8-13 (+1.5%); the NBA Dog at 3+ 3-10; the NBA floor 8-12. The replay says these are
the cells that win over nine seasons; it does not say this season has turned. The Monday review reads each against
its replay.

## The 49ers -149 Lock (12/27, lost 9-20 at the Chiefs) - the three things the owner's friend raised

**(1) Mike Evans.** The read DID take him off. The posted leg carries `absent: ["WR Mike Evans"]`,
`absent_lift: -0.95`, the outs list (Puni, Lenoir, Evans, Guerendo), `depth_gap 3`, `depth_pts 3.0` - the full NFL
depth weight. The read still sat at 64.9% / 65.4% weighed against a no-vig close of 57.5%: 7.9 points over. That
is the bug - not a missed injury, the old football fit being far over the price - and rule (4) above is the fix:
from 12/29 that favorite is not Lock-grade. It closed -123 after we posted -149.

**(2) Coach against coach** (nflverse 2006-26, 11,034 priced sides; every pair pooled; histories from 1999):
the coach who "owns" the other one does NOT beat his price the next time. He is, if anything, over-priced.

| the coach who owns the matchup | wins | the close expected | ROI |
|---|---|---|---|
| N-0 or N-1 (N 3+), all meetings | 254 of 446 | 262.9 | -9.0% |
| 5-0 over the last 5 meetings (Reid over Shanahan) | 31 of 60 | 37.7 | -24.0% (both halves down) |
| won the last 3+ against this coach | 230 of 420 | 250.7 | -13.1% (z -2.2, placebo 24 of 2,000) |
| the OWNED coach (0-N or 1-N), all meetings | 192 of 446 | 183.1 | -0.9% |
| coach against the other FRANCHISE, owns it N-0/N-1 | 467 of 814 | 470.8 | -5.3% |

Everybody knows Reid owns Shanahan, so it is in the number, and a little more than it should be. NO WEIGHT: a
weight FOR the coach who owns the matchup would have lost; a weight against him does not clear (train -20% / held
-7.5%, most cells flat held out).

**(3) The building.** "45 years" cannot be read - the file starts in 1999. What can: a visitor that lost its last
6+ trips to a building is 41 of 169 where the close expected 56.6 (z -2.7); as a DOG +100..+350 14 of 90 against
29.1 (train 8 of 32 against 10.0 - flat; held 6 of 58 against 19.1). As a FAVORITE (the 49ers' case) it is flat
(7 of 13 against 7.0 in the Lock band). Head-to-head streaks: nothing (won the last 5+: 263 of 461 against 277.8).
NO WEIGHT: about 90 cells were read, the first half is flat, and the engine's own game files hold the NFL only from
2016 (six trips to one building is only countable for division rivals). A LEAD worth a tracker tag once a longer
schedule file is in: "NFL road dog that lost its last 6+ trips to this building (fade)".

College: the game files hold no coach-by-game history (data/sports/coach_history.json is team-season lists) - not
tested.

## Every other sport

Hockey, college hoops, NBA favorites and the totals were rebuilt on nine seasons yesterday (rebuild_1228) - not
repeated. Nothing new cleared there today. The NBA dog's facts table (`n2_nba_dogs.out`) agrees with what is built
(the 12+ game slate, the spread gap, the paint) and adds no new weight.

## What is wired (all from the 12/29 Pacific games; `sports.WINNERS_1228_FROM`, None = all five off)

| switch | what it does |
|---|---|
| `CORE_FROM = None` | the core board is off - football and the NBA dog post |
| `WINNERS_STUDY_GATE = {"nfl": 5, "ncaaf": 4}`, `WINNERS_STUDY_ONLY = ("nfl",)` | a football dog on its study part (`study_gate_ok`, `dog_gate`, `dog_own_ok`, `score_reason`, `dog_rank`) |
| `NFL_DOG_UNITS_1229 = 0.5` | the NFL Dog through the study gate, stamped `pk["nfl_dog_units"]` (`mark_winners_1228`, `dog_units`) |
| `NFL_FLOOR_STUDY_MIN_1229 = 2` | the floor's NFL dog (`nfl_floor_study_off` in `floor_skip`) |
| `NFL_LOCK_OVER_MAX_1229 = 5` | no NFL Lock at a read 5+ over the close (`nfl_lock_over` in `lock_ok`) |
| `NBA_DOG_GATE_1229 = 3` | the NBA Dog gate (`nba_dog_gate`) |

Test: `test_winners_1228_the_core_board_is_off_and_every_sport_picks_on_what_wins_from_the_12_29_games`
(the suite runs the older tests with the switch off, like the 12/27 ones).

## Not verified live

- No board has been built with these rules on a live slate (ESPN is blocked from this machine): the first NFL
  board (the 12/31 Thursday game / the 1/3 Sunday slate) and the first NBA board of 12/29 are the check - the run
  log's "🏆 NFL Dog ... on its studies" line, and an NBA Dog at a score of 3..4.
- The replay has no injury reports; live, the absence points ride in the study part. A dog lifted over 5 only by a
  favorite's injuries is not what the replay measured.
- The rig sizes every pick as of 11/17; the after-board's units in `f4_after.out` use those sizes with the NFL Dog
  at ½u. The 12/22 caps are not in it.
- The early football spots and the Monday / Thursday night pick are back with the core board off and were not
  re-studied here (their own studies stand).

## The CLAUDE.md bullet (NOT added - paste it in place of the "🎯 THE CORE BOARD" bullet)

- **🏆 EVERY SPORT STAYS ON THE BOARD - WE PICK WINNERS INSIDE IT (the owner, 12/27 night: "You can't just take out sports ... We're not removing these sports because we've been losing. That's not okay. We need to pick winners."; results/studies/winners_1228/README.md, SPORTS_FINDINGS "12/28 - PICK WINNERS IN EVERY SPORT"; test test_winners_1228_*).** The 12/27 core board is OFF (sports.CORE_FROM None): football and the NBA dog post. A whole sport or kind is NEVER cut - a kind whose cells lose goes to ½u at its best-cell gates. From the 12/29 games (sports.WINNERS_1228_FROM, None = off): (1) A FOOTBALL DOG IS PICKED ON ITS STUDIES - the dog score's study part (the score minus the old own read's term) at 5+ in the NFL, where the old own-read rule and the score gate of 8 are gone (the study part is worth a point of win chance a point, z +3.1; the own-read term is noise; study 5+ 46-62 +23.0%, both halves, 8 of 9 seasons, against 15-25 for the old gate), and 4+ in college BESIDE today's gate (the dogs it added 53-43 +38.5%); the studies are the named reason. (2) THE NFL DOG THROUGH THAT GATE IS ½u, stamped - its edge is the long road dog (19-22, +63.8%), not the short one (+5%) or the home one (6-13); the runner-up stays ½u. (3) THE FLOOR'S NFL DOG NEEDS A STUDY PART OF 2+ (under it 50-107). (4) AN NFL FAVORITE WHOSE READ SITS 5+ POINTS OVER THE NO-VIG CLOSE IS NOT LOCK-GRADE (4-10 as the Lock; the 12/27 49ers -149 sat 7.9 over with Mike Evans already off the read). (5) THE NBA DOG GATE IS 3 (the day's best NBA dog at 3+ 132-133 +18.4%, both halves, 7 of 9 seasons, against 79-86 at 4+). NOT WEIGHTS, tested 12/28 on nflverse 2006-26: the coach who "owns" the other coach (5-0 over the last five: 31 of 60 where the close expected 37.7 - over-priced, never a reason FOR him), a coach against a franchise, head-to-head streaks; the visiting dog that lost its last 6+ trips to a building (14 of 90 against 29.1, flat in its first half) is a lead waiting on a longer schedule file. Never re-run without new games.
