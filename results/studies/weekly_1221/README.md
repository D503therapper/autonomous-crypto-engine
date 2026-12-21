# 12/21 - THE WEEKLY SIZING + EDGES REVIEW (the week 12/14 -> 12/20)

**The answer, plain.**

1. **A bad week: the board 6-22 and a push, -17.9u on 27u; the early box 3-1, +1.7u (four altitude overs); together
   9-23, -16.2u on 31u.** The prices expected 13.5 board wins (z -2.9) and we beat the closing price on 11 of 20
   (worse on 5), so most of it is the bounce - but not all of it. **Three of the six 2u losers were sizes the replay
   does not back**: Pacific +107 and Bowling Green +110 (hoops dogs at 2u off the read - fixed 12/18) and the
   Avalanche +100 (a hockey Dog through the FALLBACK at the gated Dog's 2u - fixed today). On today's sizes the same
   week is about -12.7u, not -16.2u.
2. **Three sizes wired, from the 12/22 Pacific games** (a posted pick keeps its units; today's Knicks +105 2u stays):
   - **A spread stack play with 3+ weights firing is 1u** (was ½u). Replay 106-60 (63.9%) against 678-535 (55.9%)
     with two.
   - **The stack play's nightly cap is 6** (was 3 - the owner's 11/14 number; changed here as a size decision under
     his 10/30 / 11/19 orders). The sides the cap left out covered 249-179 (58.2%), the same bet as the ones it kept.
   - **The hockey Dog of the Day through the fallback is ½u, never 2u, and the ⭐ never raises it.** Its pool is 52-63,
     +0.2% - an ordinary dog; the gated Dog is 138-117, +18.7%.
3. **The ⭐'s 2u on a thin NBA Dog (today's Knicks) stays.** It is the cell the 12/1 study wired the raise on: 10-4 on
   14 replay plays, +12.5u on the added 21u. It is also the thinnest 2u on the board (a random draw matches it about
   6 times in 100) and the wider kind is 1-5 this season. Not overturned - the owner's option below.
4. **The college hoops slot dog at 1u (since 12/18) stands: 1-3, -2.0u** where its prices expected 1.4 wins. The slot is
   17-14, +4.2u live at 31 of its 50.
5. **Since 10/25 the board is 91-95, +1.3u on 165.5u** (the prices expected 87.2 wins); with the early box 119-127,
   +0.6u on 213.5u. Three weeks ago it was +19u. The whole drop is this week.

Tests (two new, one updated): `test_weekly_1221_a_stack_play_on_three_weights_is_1u_and_the_night_takes_six_from_the_12_22_games`,
`test_weekly_1221_the_hockey_dog_through_the_fallback_is_half_a_unit_and_the_star_never_raises_it`;
`test_owner_1114_...three_a_night...` now ends its 3-a-night window at 12/21.

The rigs (no new pull, nothing re-built, no paid odds touched):
- **the board** - `tlib.py`: the board today's code builds, every board day 2023-10 -> 2026-11-29 at the close (the
  11/30 rows under `~/.cache/d503_dogs1117/rows`), with today's sizes on it - **the 12/18 hoops sizes in** (every slot
  dog at a read of 4+ and the hoops gap play 1u). Train = to 2025-06-30, held = the later half.
- **this season's rows** - `dogs_1217/xlib.py`: the same board + the 12/17 chunk (to 12/15/2026). "NOW" = this
  season, the only stretch nothing was fit on.
- **the stack** - `daily_1217/funnel7.py`'s rows: every college hoops spread side today's code would have seen,
  2021-22 -> 12/16/2026, the closing number and its own juice. A = to 2024-25 (the stack's weights were fit with these
  seen), **B = 2025-26 + this season, the clean half.**
- **live** - `picks.json` + `early.json`, read only.

## 1. The week (`s0_days.out`, `s1_live.out`, `s7_live_tiers.out`)

| Pacific day | board + early | the day |
|---|---|---|
| 12/14 | ⛰️ over won; Charleston, Arizona St (stack) lost | 1-2, -0.1u |
| 12/15 | ⭐ Flames +136 2u, Pacific +107 2u, Cavaliers lost | 0-3, -4.5u |
| 12/16 | Marshall -141 2u (💎), Penn State won; ⭐ Bowling Green +110 2u, South Alabama +154 1u, Wright St lost | 2-3, -1.6u |
| 12/17 | Oklahoma -26.5 won | 1-0, +0.5u |
| 12/18 | ⛰️ over won; ⭐ Avalanche +100 2u, Niagara -142 2u (💎), Drake lost | 1-3, -3.6u |
| 12/19 | ⭐ Coastal +102 1u, Lightning, ⛰️ over won; Lindenwood, Stars, three stack plays lost | 3-5, -0.7u |
| 12/20 | Bryant won; ⭐ Ducks +120 2u, FAU, Utah Tech, Cowboys, two stack plays, ⛰️ over lost; Steelers -144 a push (13-13) | 1-7, -6.1u |
| **the week** | board 6-22, -17.9u on 27u · early 3-1, +1.7u | **9-23, -16.2u on 31u** |

By size (board + early): **½u 4-12, -4.3u · 1u 4-5, -1.3u (the board's 1u plays 1-4, the altitude over 3-1) · 2u 1-6,
-10.6u.** By kind: the spread stack 3-9 -3.2u, the hoops slot 1-4 -4.0u, the Dog of the Day 0-4 -5.5u, the college max
play 1-1 -0.6u, the 🔍 hoops gap play 0-1 -2.0u, the hockey runner-up 0-1 -2.0u, favorite value plays 1-1, the NBA
floor 0-1, the altitude over 3-1 +1.7u. By sport (board): college hoops 5-15 -9.7u, hockey 1-4 -6.2u, NFL 0-1, NBA
0-1, college football 0-1.

**The 2u plays, one by one** (1-6):

| play | what it was | its size today |
|---|---|---|
| Flames +136 (12/15) lost 3-4 in overtime | the gated hockey Dog (score 6+) | 2u - earned (138-117 on the replay) |
| Pacific +107 (12/15) lost | hoops slot dog at a read of 7 | **1u since 12/18** |
| Bowling Green +110 (12/16) lost | the 🔍 hoops gap play at a read of 6+ | **1u since 12/18** |
| Marshall -141 (12/16) won | the 💎 college hoops max play | 2u - 1-1 live, judge at 25 |
| Avalanche +100 (12/18) lost | the hockey Dog through the FALLBACK (score 3.74) | **½u from 12/22 (this review)** |
| Niagara -142 (12/18) lost | the 💎 college hoops max play | 2u |
| Ducks +120 (12/20) lost 2-3 | the gated hockey runner-up (score 7.75), out-shot them 36-23 | 2u - earned (39-20 on the replay) |

The owner's read is right about half of it: three of the six losers carried a 2u the replay never backed. The other
three (Flames, Niagara, Ducks) are the kinds that earn it and lost one-goal games and a 4-point favorite.

## 2. Every size tier - live against the replay (`s2_tiers.out`, `s7_live_tiers.out`)

| size today | what is in it | the replay (flat; train / held; a point worse) | the week | live since 10/25 (board) | with the early box | live vs the replay | verdict |
|---|---|---|---|---|---|---|---|
| ½u | the floor, the NBA floor, favorite value plays, long Dogs, the NFL Lock, the two-weight stack, **the fallback hockey Dog (new)** | 302-295 +9.0% (+5.2% / +16.3%; +6.6%) | 4-12 -4.3u | 59-52, +4.0u on 55.5u | 70-68, +1.7u | inside (z +0.5) | **stays** |
| 1u | the hoops slot at a read of 4+, the hoops gap play, the NBA favorite play, college football Locks / long Dog, the ⛰️ over, **the 3+-weight stack (new)** | 119-85 +21.6% (+19.2% / +26.8%; +19.0%) | 4-5 -1.3u | 16-25, -5.4u on 41u | 32-41, -6.1u | under, inside two (z -1.9) | **stays** |
| 2u | the gated hockey / football Dog at +100..+150, the short hockey runner-up, the 💎s, the ⭐'s raise on a Lock / a Dog | 155-128 +18.9% (+16.5% / +21.8%; +16.4%) | 1-6 -10.6u | 16-17, +5.7u on 66u (+ one 3u 💎 lost) | 17-18, +4.9u | inside (z -0.7) | **stays** |
| all | | 576-508 +14.0% (+10.6% / +19.7%; +11.5%), 4 of 4 seasons | 9-23 -16.2u | 91-95, +1.3u on 165.5u | 119-127, +0.6u | inside (z -1.0) | |

(The stack and the college max play have no rows on the board rig - the stack's own replay is section 4.)

On today's sizes the replay board makes **+58.8u a year, ROI +16.7%, worst stretch -17.2u** (the 12/18 hoops sizes
took it from +63.7u: the 2u hoops dogs were winners on these rows and losers on the newer ones - dogs_1217). The sizes
step the right way in both halves. Since 11/17 (the max-profit sizes) live: ½u 43-40 +2.3u, 1u 24-21 +3.3u, **2u
12-17, -4.6u**.

**The 2u+ tier live, by kind** (since 10/25): the hockey Dog 9-6 +9.4u, the short hockey runner-up 3-1 +6.0u, the
hoops slot at 2u 3-6 -3.2u (re-sized 12/18), the hoops gap play at 2u 0-2 -4.0u (re-sized 12/18), the college max play
1-1 -0.6u, the hockey max play 0-2 -5.0u. **Hockey's 2u plays are 11-8, +11.0u; every other 2u play is 5-9, -5.3u - and
8 of those 9 losses are the hoops sizes taken down on 12/18.**

**The 1u tier, taken apart** (every graded play on file at 1u-1.5u): the paused college football gap play 4-13;
kinds a dated rule re-sized 14-19; **still 1u: 26-27, -0.4u** - the altitude over 14-12 +0.6u, the hoops slot at 1u
10-7 +4.8u, the long college football Dog 0-4 (the season is over).

**The drift** (`s2_tiers.out`). Outside two standard errors of the replay: the hoops gap play (1-10 with the paused
football one; the hoops one is 0-3, -5.0u at 3 of its 50), the hoops slot at a read of 5+ (2-7 - re-sized 12/18),
college football (3-14, the season is over), dogs +200..+350 (1-11, z -2.8 against a replay cell of 41 plays) and
hockey ½u running HOT (24-8). Inside two: the 1u tier (-1.9), the Lock (2-4, -1.9), NBA ½u (6-15, -1.9), the NBA floor
(-1.4), the runner-up dog (-1.2).

**The long dogs** (1-11): seven of the twelve are kinds a dated rule already cut (three football gap plays, the NBA
dogs past +199, the hoops read-5+ at 2u). What still posts past +200 is the hoops slot dog (1-3 live) and the ½u NFL /
hockey Dog. On this season's rows the slot past +200 is 10-10, +71% (train / held / this season all up - `s9_slot.out`):
no price split, the same answer dogs_1217 gave. A watch, not a rule.

## 3. Every edge against the price and the close (`s1_live.out`, `s4_judges.out`)

Since 10/25 the board beat the close on 69 of 166 (worse 40), **+0.50 points a pick**; the early box 19 of 40 (worse
16), -0.38. (FAU +187's "close" is left out - ESPN turned the game round with the prices in their slots.)

| kind (since 10/25) | W-L | units | the prices expected | beat the close (worse) | judge |
|---|---|---|---|---|---|
| the college hoops spread stack | 20-18 | +0.2u | 19.9 | 9 of 19 moved our way (3) | 38 of 100 (off under 52.4%) |
| the college hoops dog slot | 17-14 | +4.2u | 13.3 | 14 of 31 (11) | 31 of 50 |
| favorite value plays | 17-5 | +3.3u | 12.4 | 9 of 22 (3) | - |
| the daily floor | 12-8 | +3.3u | 8.9 | 8 of 20 (6) | - |
| the Dog of the Day | 10-15 | +4.4u | 10.5 | 7 of 25 (7) | - |
| the NBA floor | 6-12 | -1.6u | 7.5 | **10 of 18 (4), +1.2 pts** | **18 of 20, 33% won (off UNDER 35%)** |
| the runner-up dog | 4-6 (4-8 on file) | +4.4u | 4.2 | 4 of 10 (2) | 12 of 20, 33% won (off under 35%) |
| the Lock | 2-4 | -2.0u | 3.5 | 4 of 6 (2) | the NFL Lock 2-3 |
| the 🔍 hoops gap play | 0-3 | -5.0u | 1.4 | 2 of 3 | 3 of 50 |
| the 💎 hockey max play | 0-2 | -5.0u | 0.9 | 1 of 2 | 2 of 25 |
| the 💎 college hoops max play | 1-1 | -0.6u | 1.2 | 1 of 2 | 2 of 25 (off under 60%) |
| ⛰️ the altitude over | 14-12 | +0.6u | 13.7 | **16 of 26 (8), +0.4 pts** | 26 of 50 |
| 🏀 NBA opening line | 3-5 | -1.5u | 3.7 | - | 8 of 20 |
| 🏀 NBA over, main guys out | 3-1 | +0.8u | - | 0 of 4 (1) | 4 of 40 |
| the ⭐ (11/4 on) | 12-21 | -7.8u on 51.5u | 14.9 | 14 of 33 (6) | read against +13% flat |

By sport since 10/25 (board): hockey 35-19 +13.0u, college hoops 40-36 -0.2u, NBA 10-17 +0.9u, NFL 3-9 -3.6u,
college football 3-14 -9.0u. By price: favorites 20-8 +1.4u, +100..+150 38-43 +1.0u, +151..+199 12-15 +7.0u,
+200..+350 1-11 -8.3u, spreads 20-18 +0.2u.

**No judge has reached its sample.** The NBA floor is 6-12 at 18 of 20: it needs **one win in its next two** or it
is off (7 of 20 = 35% stays). The runner-up dog needs 3 wins in its next 8. Every edge still beats its closing price
on balance; nothing here says a kind stopped beating the number - the week lost at prices it beat.

**The ⭐** is 12-21 where its prices expected 14.9 (z -1.0). Since 11/22 it is only a label on the board's biggest
bet, so its record is the 2u tier's record. This week it sat on five plays and went 1-4.

## 4. Questions 1 and 3 together - the spread stack: 1u on 3+ weights, and the nightly cap (`s5_stack.out`)

The pool (stack +0.05 or more at a price the play takes, never a trap, one a game): **784-595 (56.9%), +8.6%** - A
56.8% / **B 57.0%**, 6 of 6 seasons. Live the play is 20-18 (52.6%; z -0.5 against the replay) and it gets a better
number than the close more often than a worse one (9 to 3).

### (1) How many weights agree

| the pool | covered | A / B | seasons up | a point worse | a random same-size draw of pool plays as good |
|---|---|---|---|---|---|
| two weights | 678-535 (55.9%) +6.8% | 56.1% / 55.0% | 5 of 6 | -0.3% | (as bad: 55 of 2,000) |
| **three or more** | **106-60 (63.9%) +21.8%** | **62.4% / 67.3%** | 5 of 6 (2024-25: 10-13) | **+17.2%** | **56-62 of 2,000** |
| stack +0.05 | 632-487 (56.5%) | 56.6% / 55.9% | | | |
| stack +0.06 | 71-64 (52.6%) | | 3 of 6 | | |
| stack +0.07 or more | 81-44 (64.8%) | 63.0% / 69.7% | 5 of 6 | | 63 |
| stack +0.06 or more on TWO weights | 53-52 (50.5%) | 52.9% / 40.0% | | | |
| stack +0.06 or more on 3+ | 99-56 (63.9%) | 61.3% / 70.5% | | | |

It is the COUNT, not the stack's size: a big stack made of two weights is a coin; three weights agreeing cover 64%.
That is the engine's own rule (never one factor - several things agreeing). Every 3+ play is already in the night's
top three (the order takes the stack, then the count), so the 1u changes no pick - only the size.

### (2) The place in the night's order

| place in the night (the live order) | covered | A / B | seasons | a point worse |
|---|---|---|---|---|
| 1st-3rd (today's board) | 535-416 (56.3%) +7.4% | 57.0% / 54.0% | 6 of 6 | +1.3% |
| ... the two-weight plays in it | 429-357 (54.6%) +4.2% | 55.8% / 50.3% | 4 of 6 | -2.3% |
| 4th | 76-55 (58.0%) | 56.0% / 64.5% | 5 of 6 | +3.9% |
| 4th-6th (what a cap of 6 adds) | **151-112 (57.4%) +9.8%** | 55.4% / 63.9% | 5 of 6 | +1.5% |
| 6th-8th | 71-62 (53.4%) | **49.1%** / 70.4% | 4 of 6 | -5.2% |
| 9th and later | 60-29 (67.4%) | 67.5% / 66.7% | 5 of 5 | +19.4% |
| **4th and later (everything the cap of 3 left out)** | **249-179 (58.2%) +11.2%** | 56.5% / 65.1% | **6 of 6** | **+3.1%** |

A random 428 spread sides are as good as the left-out ones 0 times in 2,000. They are the same bet as the two-weight
plays the cap keeps - if those are worth ½u, so are these. January is still the pool's soft month for the top three
(144-141) and the 4th-and-later held up in it (105-79).

### (3) The board - the cap x the size (5.3 seasons, ½u a play unless said)

| rule | units | a season | A / B | seasons up | worst stretch | most on one night |
|---|---|---|---|---|---|---|
| **until today: cap 3, ½u flat** | +35.3u on 476u (+7.4%) | +6.7u | +31.6u / +3.7u | 6 of 6 | -10.0u | 1.5u |
| cap 3, 1u on 3+ weights | +53.9u on 558u (+9.7%) | +10.2u | +43.3u / +10.7u | 6 of 6 | -9.4u (x0.93) | 3.0u |
| cap 6, ½u flat | +48.1u on 607u (+7.9%) | +9.1u | +37.6u / +10.6u | 5 of 6 (2022-23: -0.5u) | -11.0u (x1.10) | 3.0u |
| **WIRED: cap 6, 1u on 3+ weights** | **+66.3u on 690u (+9.6%)** | **+12.5u** | +48.7u / +17.6u | **6 of 6** | **-8.8u (x0.88)** | 5.0u |
| no cap, ½u flat | +59.3u on 690u (+8.6%) | +11.2u | +45.3u / +14.0u | 6 of 6 | -10.3u | 8.5u |
| no cap, 1u on 3+ weights | +77.4u on 772u (+10.0%) | +14.6u | +56.4u / +21.0u | 6 of 6 | -8.2u (x0.82) | 9.5u |

**The standing bar, check by check:**

| | both halves | most seasons | placebo under 5% | worst stretch within x1.5 | a point worse than the close |
|---|---|---|---|---|---|
| 3+ weights at 1u (the extra ½u) | 62.4% / 67.3% - yes | 5 of 6 | 56-62 of 2,000 against the pool (27 against the posted plays) - yes | smaller (x0.93) | +17.2% - yes |
| the 4th-6th a night at ½u | +5.9% / +22.7% - yes | 5 of 6 | 0 of 2,000 against every spread side (the same bet as the pool - not a picked cell) | x1.10 | +1.5% - yes, thin |

**Both wired** (`sports.NCAAB_STACK_1U_*`, `NCAAB_STACK_PLAY_MAX_6*`), from the 12/22 Pacific games. Said plainly:

- **The 1u is one of about 25 cuts the 12/17 daily read.** It clears each named check of the standing bar, not a bar
  that counts all 25 (z +2.1 against the two-weight rate). What makes it more than a lucky cut: both halves and the
  clean half the stronger one, the original 11/11 study already found the stack's bigger end paid more (+0.06 or more:
  +17.7% on 227 on other rows), and if the dose is NOT there the 3+ plays are still stack plays - 57%, +8.6% - so the
  extra ½u is at worst more of a bet that pays. **It has its own judge: at 30 graded 1u stack plays under 52.4%
  covered, no new 1u is stamped** (the play's judge at 100 still reads everything). Live the 3+ plays are 7-5.
- **The cap was the owner's own number (11/14: "If 3 is going to make money ... I don't see any negative to 3").**
  It is changed here as a size decision under his 10/30 / 11/19 orders. It goes to **6, not off**: the replay's best
  line is no cap, but most of what no cap adds past 6 is one cell (the 9th-and-later side, 60-29) that is too good to
  size on, the 6th-8th has a losing half, and a big Saturday would carry up to 17 cards. No cap is his option below.
- The stack play's judge is by count (100 graded), so a bigger cap only reads it sooner.
- One side effect, by the 11/22 rule: on a day the ⭐ could only sit on a ½u play and a 1u stack play is up, there is
  no ⭐ (the ⭐ is never the smaller bet; a stack play never carries it).

## 5. Question 2 - the hockey Dog through the fallback at ½u (`s6_fallback.out`; the 12/18 daily's S1)

| hockey dogs at +100..+150, 2023-10 -> 12/15/2026, the close | record | train / held / this season | seasons | a point worse |
|---|---|---|---|---|
| **the gated Dog / runner-up (score 6+), posted** | **138-117, +18.7%** | +13.1% / +21.3% / 18-11 | 4 of 4 | +16.1% |
| the FALLBACK Dog, posted (the board rig: 10) | 3-6 (4-7 with the 12/17 chunk) | 1-1 / 2-5 | | -28.0% |
| **the fallback's POOL** (score 3..6, the own read 2+ over the market) | **52-63, +0.2%** | **-5.1%** / +16.4% / 5-8 | **1 of 4** | -2.0% |
| every hockey dog +100..+150 | 1,153-1,453, -1.8% | | | |

A random 115 of every hockey dog at that price does as well as the pool 902 times in 2,000 - it is an ordinary dog. A
random 115 of the gated Dogs runs as low 17 times in 2,000 - it is not the gated Dog. The 10/30 rule: a size is bigger
only where the bigger-size cell won more in both halves. This one never did; the 2u was sized on the Dog as a whole.

**Every fallback Dog on the board rig carried the ⭐** - it posts on a day with no gated dog anywhere, so it is the
board's only "2u" and the ⭐ lands on it. It is the 2u a thin hockey day manufactures (the Avalanche, 12/18).

The board: today +58.8u a year -> **+60.0u with the fallback at ½u**, the same worst stretch (-17.2u). About 4 plays
a year - small money, an honest size.

**Wired** (`sports.NHL_FALLBACK_HALF_FROM` / `NHL_FALLBACK_UNITS_1221` / `mark_fallback_1221` / `dog_fallback_half`):
from the 12/22 Pacific games a hockey Dog of the Day posted NEW through the fallback (`make_board` marks the leg), at a
dog score under the Dog's gate of 6, at +100..+150, is ½u - stamped at the post - and `best_2u_ok` refuses the ⭐'s 2u
on it (it can still carry the ⭐ label at ½u). Past +150 it was ½u already. The fallback still posts on its own rules
(a play every day). Live it is 1-1 (Jets +124 won, Avalanche +100 lost); both keep their 2u.

## 6. Question 4 - the ⭐'s 2u on a Dog of the Day whose own size is ½u (`s8_star_thin.out`; star_1201)

What that play is: with the honest dials (11/13) an NBA dog's own read is the close, so **every NBA Dog of the Day is
"thin" by its own size (½u)** - and the ⭐'s raise is the only thing that ever makes one 2u. A Dog past +150 never
gets the raise; the hockey / football Dog at +150 or shorter is 2u by itself; the fallback hockey Dog is out from
today (section 5). So the question is the NBA Dog, and nothing else.

| | record | train / held | seasons | placebo |
|---|---|---|---|---|
| the ⭐'s raise on the NBA Dog (½u -> 2u), the board rig | **10-4, +59.6%** - the added units +12.5u on 21u | 7-4 / 3-0 | 3 of 3 | a random same-size draw of the plays under 2u as good **112-123 of 2,000** (price-matched dogs: 70-86) |
| every NBA Dog of the Day at +150 or shorter | 11-4 (12-4 with this season) | 8-4 / 3-0 / 1-0 | 4 of 4 | |
| the KIND, wider: every NBA dog +100..+150 at the Dog's gate (score 4+) | **21-14, +34.3%** (z +2.0) | 15-9 / 5-0 / **this season 1-5** | 3 of 4 | price-matched NBA dogs as good 32 of 2,000 |
| ... at the gate but not the Dog that day | 9-10 | 7-5 / 2-0 / 0-5 | | |
| the board without the raise on a ½u Dog | -4.1u a year (worst stretch x1.04) | | | |
| the ⭐ on a ½u Dog at 1u | -3.1u a year | | | |

- **On the replay the raise is earned and this cell IS the raise** (12/1). It is also the thinnest 2u we carry: 14
  plays in three seasons, a placebo right at the 5% line (about 6 in 100), a 4x step on a play its own size calls thin.
- **What is new since 12/1:** this season's rows. The Dog itself is 1-0 on them, the gate's other NBA dogs 0-5; live
  the NBA Dog of the Day is 3-2 (the raise 1-0, the Nuggets +120) and NBA ½u plays are 6-15. That is a cold NBA
  stretch, not a result on this cell. dogs_1217 read the same cell four days ago and left it.
- **Not overturned. It stays 2u.** By the precedent that took the 💎 from 3u to 2u (a step whose placebo ran
  264-554 of 2,000), a cell at 112-123 with both halves up does not come down on six games.
- **Brunson.** The replay carries no injury report, so it cannot say whether the ⭐'s 2u holds on a Dog missing its top
  scorer. What is on disk (the 12/21 daily's S2): at the close, the rested NBA dog against a second-night favorite is
  70 of 193 where the close expected 68.2 with its top scorer sitting and 182 of 470 against 173.3 with him playing -
  a fair bet both ways, the price has the man. No rule clears. The owner's option below.

## 7. Question 5 - the college hoops slot dog at 1u since 12/18 (`s9_slot.out`) - a read only

Since 12/18: **1-3, -2.0u** (Coastal +102 won; Lindenwood +206, FAU +187, Utah Tech +324 lost) where the prices
expected 1.4 wins. The slot live: 17-14, +4.2u at 31 of 50 - posted at 1u 10-7 +4.8u, posted at 2u 3-6 -3.2u (the size
12/17 took off; Lindenwood at a read of 8 and Pacific at a read of 7 lost again this week - the high reads still do not
win more), the road dog at ½u 4-1. On this season's rows the slot is 105-102, +21.6% (train / held / this season all
up). **The 12/17 decision stands. Nothing re-studied.**

## 8. What was wired

| what | where | from |
|---|---|---|
| a spread stack play with 3+ weights firing is 1u (stamped `stack_1u` at the post); its judge at 30 graded under 52.4% | `sports.NCAAB_STACK_1U_FROM` / `NCAAB_STACK_1U_N` / `NCAAB_STACK_1U_UNITS` / `NCAAB_STACK_1U_QUIT`, `ncaab_stack_1u_ok` / `stack_play_1u` / `stack_play_units` / `ncaab_stack_1u_quit`; the sizing check and `sports_audit.audit_day` take the stamped size | the 12/22 Pacific games (None = ½u flat) |
| the stack play's nightly cap is 6 | `sports.NCAAB_STACK_PLAY_MAX_6_FROM` / `NCAAB_STACK_PLAY_MAX_6`, `ncaab_stack_play_cap` | the 12/22 Pacific games (None = 3 a night) |
| the hockey Dog through the fallback is ½u (stamped `dog_fallback_half`), and the ⭐ never raises it | `sports.NHL_FALLBACK_HALF_FROM` / `NHL_FALLBACK_UNITS_1221`, `mark_fallback_1221` / `dog_fallback_half`, `make_board` (the leg's `dog_fallback`), `dog_units`, `best_2u_ok` | the 12/22 Pacific games (None = 2u) |

No posted pick, price or units changed. Nothing holds or posts a board against the schedule. No weight, no gate.
`SPORTS_FINDINGS.md` ("12/21 - THE WEEKLY SIZING + EDGES REVIEW") and `STATUS.md` are updated. **CLAUDE.md is not
edited - the bullet is written out below.**

## 9. The owner's options (not wired)

| option | what it does | the numbers | my read |
|---|---|---|---|
| **the stack play with NO cap** | every stack side posts, not the best 6 | replay +77.4u on 772u against +66.3u on 690u (about +2u a season more), the worst stretch the same; a big Saturday carries up to 17 plays, 9.5u | wait - let the cap of 6 run January first |
| **the ⭐ on a thin NBA Dog at 1u, not 2u** | the Knicks spot at 1u | costs 3.1u a year IF the replay's 10-4 is the truth; nothing if the NBA dog read is only ordinary live (this season 1-5 at the gate, NBA ½u plays 6-15) | his call - "no losers carrying big sizes" says take it; the replay says leave it |
| **the ⭐'s 2u never on a Dog missing its top scorer** | Knicks-with-Brunson-out stays at its own ½u | cannot be measured (the replay has no injury report); at the close that dog is a fair bet, 70 of 193 against 68.2 | reasonable - it costs nothing we can count |
| the 1u stack play back to ½u / the cap back to 3 | undo today | `NCAAB_STACK_1U_FROM = None` / `NCAAB_STACK_PLAY_MAX_6_FROM = None` | |
| the fallback hockey Dog back to 2u | undo today | `NHL_FALLBACK_HALF_FROM = None`; about -1.2u a year on the replay | |
| carried, unchanged | the altitude over at ½u until its judge, the 🔍 hoops gap play (0-3), the hockey Dog at 1u when its two reads disagree, the suspension hold's switch, the NBA second-night hold, the college football spread play, a re-listed game's price | see 12/14, 12/17, 12/21 | |

Judges in sight: **the NBA floor at 20 (6-12 at 18 - one win in two keeps it)**, the runner-up dog at 20 (4-8 at 12),
the new 1u stack play at 30, the stack at 100 (38), the slot at 50 (31), the altitude over at 50 (26).

## 10. The CLAUDE.md bullet (WRITTEN OUT HERE, NOT ADDED - paste above "ONLY PRODUCTIVE STUDIES")

- 🏀 THE STACK PLAY WITH 3+ WEIGHTS IS 1u AND THE NIGHT TAKES 6, AND 🏒 THE HOCKEY DOG THROUGH THE FALLBACK IS ½u (12/21 - THE WEEKLY FABLE SIZING + EDGES REVIEW; the week 12/14-12/20 went 9-23, -16.2u - the board 6-22 where the prices expected 13.5 wins, the close beaten on 11 of 20; the owner, 12/17: "our 2-unit plays are just fucking getting killed"; results/studies/weekly_1221/README.md; tests test_weekly_1221_* (two)). Three of the week's six 2u losers carried a 2u the replay never backed: two hoops dogs off the read (fixed 12/18) and the Avalanche +100, a hockey Dog through the FALLBACK. THREE SIZES, FROM THE 12/22 PACIFIC GAMES, each STAMPED on the pick at the post (a posted pick keeps its units): (1) A COLLEGE HOOPS SPREAD STACK PLAY WITH 3+ WEIGHTS FIRING IS 1u, was ½u (sports.NCAAB_STACK_1U_FROM / NCAAB_STACK_1U_N / NCAAB_STACK_1U_UNITS / ncaab_stack_1u_ok / stack_play_1u, stamp stack_1u; None = ½u flat) - on the stack play's own replay (daily_1217/funnel7.py, 2021-22 -> 12/16/2026, the close; A = to 2024-25, B = 2025-26 + this season) 106-60 (63.9%), A 62.4% / B 67.3%, 5 of 6 seasons, a point worse +17.2%, a random same-size draw of pool plays as good 56-62 of 2,000, against 678-535 (55.9%) on two weights; it is the COUNT, never the stack's size (stack +0.06 or more on two weights 53-52); every 3+ play is already in the night's top three. ITS JUDGE: 30 graded 1u stack plays under 52.4% covered = no new 1u stamp (NCAAB_STACK_1U_QUIT / ncaab_stack_1u_quit) - it was one of ~25 cuts the 12/17 daily read and clears the named checks, not a bar that counts all 25. (2) THE STACK PLAY'S NIGHTLY CAP IS 6, was 3 - the owner's 11/14 number, changed as a size decision under his 10/30 / 11/19 orders (sports.NCAAB_STACK_PLAY_MAX_6_FROM / NCAAB_STACK_PLAY_MAX_6 / ncaab_stack_play_cap; None = 3): the sides the cap of 3 left out covered 249-179 (58.2%), A 56.5% / B 65.1%, 6 of 6 seasons, a point worse +3.1% - the same bet as the two-weight plays it kept (429-357); the 4th-6th a night 151-112 (57.4%). Both together +12.5u a season against +6.7u, both halves, 6 of 6 seasons, the worst stretch -8.8u against -10.0u. NO CAP is THE OWNER'S OPTION (about +2u a season more on the replay; up to 17 plays on one Saturday; most of its extra is one cell, the 9th-and-later side at 60-29) - never re-propose it before the cap of 6 has run a January. The stack play's judge (100 graded under 52.4%) reads every stack play at any size. A 1u stack play counts as a bigger play for "the ⭐ is never the smaller bet" (it never carries the ⭐). (3) THE HOCKEY DOG OF THE DAY THROUGH THE FALLBACK (best_hockey_dog - no gated dog anywhere) AT A SCORE UNDER THE GATE OF 6, AT +100..+150, IS ½u, was 2u, AND THE ⭐ NEVER RAISES IT (sports.NHL_FALLBACK_HALF_FROM / NHL_FALLBACK_UNITS_1221 / mark_fallback_1221 / dog_fallback_half, make_board marks the leg dog_fallback, best_2u_ok; None = 2u): the 10/30 sizing put 2u on the hockey Dog as one cell; by the path the GATED Dog / runner-up is 138-117 +18.7% (train +13.1% / held +21.3% / this season 18-11, 4 of 4 seasons) and the fallback's POOL is 52-63 +0.2% (train -5.1%, 1 of 4 seasons up, a random draw of every hockey dog at that price as good 902 of 2,000) - an ordinary dog; every fallback Dog on the board rig carried the ⭐ (a thin day's only "2u"). The fallback still posts on its own rules. NOT MOVED, never re-study without new games: THE ⭐'s 2u ON THE NBA DOG OF THE DAY (always "thin" by its own size - the own read is the close) is the cell the 12/1 raise was wired on - 10-4 on 14, +12.5u on the added 21u, train 7-4 / held 3-0, a random draw as good about 6 times in 100; the wider kind (every NBA dog +100..+150 at the gate) 21-14, this season 1-5 - the thinnest 2u on the board, the owner's options: the ⭐ on a thin NBA Dog at 1u (-3.1u a year IF the replay is right), the ⭐'s 2u never on a Dog missing its top scorer (not measurable - the replay has no injury report; at the close that dog is a fair bet). The college hoops slot dog at 1u (12/18) stands - 1-3 since, the slot 17-14 +4.2u at 31 of 50.

## Limits

The board replays at the closing price with no injury report; live posts at 8 AM with one. The board rig's rows end
11/29 (this season's weeks are read through the 12/17 chunk where a study needs them); the stack's weights were fit
with the seasons to 2024-25 seen, so its half A flatters anything that follows a weight and half B - 309 pool plays -
is the only clean look. The 3+-weight cut is one of about 25 read on 12/17 and the 4th-6th-a-night cell is thin a
point worse than the close (+1.5%); live the stack takes a number half a point better than the close on average,
which is the margin it leans on. The fallback Dog is about four plays a year - a size made honest, not money found.
A week at z -2.9 against prices we beat is mostly the bounce; nothing in this review says otherwise, and nothing in it
can promise the next one.

## Files

`tlib.py` the board rig with today's sizes · `s0_days.py` the week day by day · `s1_live.py` the week and the live
record by size / kind / sport / price · `s2_tiers.py` every size tier against the replay, the drift · `s4_judges.py`
every quit rule · `s7_live_tiers.py` the live tiers with the early box, the 1u and 2u tiers taken apart ·
`s5_stack.py` questions 1 + 3 · `s6_fallback.py` question 2 · `s8_star_thin.py` question 4 · `s9_slot.py` question 5 ·
each with its `.out`.
