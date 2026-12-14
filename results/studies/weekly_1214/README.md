# 12/14 - THE WEEKLY SIZING + EDGES REVIEW (the week 12/7 -> 12/13)

**The answer, plain.**

1. **No size moved. Nothing was wired.** Every size and every flagged item was put on the replay with the standing bar
   (both halves, most seasons, placebo under 5%, worst stretch within x1.5, a point worse than the close). Nothing
   cleared it for a move UP or DOWN. No posted pick, price or units changed. No code changed, so no new test.
2. **A good week:** board 14-10, **+3.0u on 15.5u**; the early box 3-0, +2.6u on 3u (three altitude overs);
   **together 17-10, +5.7u on 18.5u (+30.6%)**. Since 10/25 the board is 85-73, **+19.1u on 138.5u (+13.8%)**; with
   the early box 110-104, +16.7u on 182.5u.
3. **The altitude over is 11-11 at 22 of its 50 and stays 1u to its judge.** This season's rule games are 17-10 at
   the close (the rule with this season in 512-351, +13.1%, held 5 of 5); our 22 at the close are 12-10. 11-11 is a
   1-in-4 result if the study is exactly right. Nothing to pre-judge.
4. **The ⭐'s "weak cell" is not weak on the replay** - weighed read under the price / own read over: 168-179,
   **+11.5%** (train +14.7% / held +5.2%). Live 18-31 is inside noise (z -0.7). No ⭐ rule changes.
5. **The NFL Lock at ½u (2-3 live) is the right size**: on the replay it is 9-6, +1.7% flat - dropping it or putting
   it at 1u moves the board by 0.0u a year either way.
6. **"Sharp money moving this way" in football IS reading last week's score as money** - 58% of its NFL firings and
   48% of college's had no game-week move behind them. But **no fix clears** (section 6): against the price the
   re-priced half is worse in the NFL and BETTER in college, the live picks it would have taken a reason from are
   7-5, and on our hourly tape "the first fair number" is not a settled thing (the Chiefs' move is real at a 15-hour
   wait and gone at 24). The reason is on no card. Not wired - the owner's option with numbers.
7. **The spread stack is 17-9 (65%)** against a replay of 56% - a 1-in-5 result if it is exactly as good as its
   study. ½u stands; its judge is at 100.

The rig is the 11/30 one (`tlib.py`: the board today's code builds, 2023-10 -> 2026-11-29 at the close, rows under
`~/.cache/d503_dogs1117/rows`) - **not re-built this week**: every weight added since is a half-weight of one point
on a dog score, the spread stack has no rows on this machine. Train = to 2025-06-30, held = the later half.

## 1. The week (`s0_days.out`, `s1_live.out`, `s7_live_tiers.out`)

| Pacific day | board + early | the day |
|---|---|---|
| 12/7 | Avalanche, Blue Jackets won; ⭐ Cowboys +225, Pelicans lost | 2-2, -0.04u |
| 12/8 | South Dakota +160 1u, Sharks, ⛰️ over won; ⭐ Flyers +114 2u lost | 3-1, +0.86u |
| 12/9 | E Michigan, Maryland, BYU lost | 0-3, -1.50u |
| 12/10 | Mammoth, Oilers, Vermont, Fordham won; ⭐ Penguins +154, Trail Blazers lost | 4-2, +0.70u |
| 12/11 | Purdue, ⛰️ over won | 2-0, +1.30u |
| 12/12 | ⭐ Penguins +124 2u, three stack plays, Magic, ⛰️ over - all won | 6-0, +5.35u |
| 12/13 | Chiefs -139 (the Lock), Vermont lost | 0-2, -1.00u |
| **the week** | board 14-10, +3.0u on 15.5u · early 3-0, +2.6u | **17-10, +5.67u on 18.5u** |

By size (board + early): **½u 12-9, +0.9u · 1u 4-0, +4.2u · 2u 1-1, +0.5u.** By kind: the spread stack 6-3 +1.3u,
hockey favorite value plays 4-0 +1.4u, the altitude over 3-0 +2.6u, the hoops dog slot 1-1 +1.1u, the Dog of the Day
1-3 -0.5u, the NBA floor 1-2 -0.4u, the floor 1-0, the Lock 0-1. By sport: hockey 6-2 +2.0u, college hoops 10-4
+5.0u, NBA 1-2, NFL 0-2 -1.0u. The board won 14 where its prices expected 11.8; it beat the close on 9 of 21 (worse
on 4), +0.55 points a pick.

## 2. Every size tier - live against the replay (`s2_tiers.out`, `s7_live_tiers.out`)

| size today | what is in it | the replay (flat; train / held; a point worse) | the week | live since 10/25 (board) | with the early box | live vs the replay | verdict |
|---|---|---|---|---|---|---|---|
| ½u | the floor, the NBA floor, favorite value plays, long Dogs, the NFL Lock, the spread stack | 302-295 +9.0% (+5.2% / +16.3%; +6.6%) | 12-9 +0.9u | 55-40, +8.3u on 47.5u | 66-56, +6.0u | inside (z +0.8) | **stays** |
| 1u | the hoops slot at read 4, the NBA favorite play, the 🔍 play, college football Locks / long Dog, the ⛰️ over | 95-66 +18.1% (+16.0% / +22.2%; +15.7%) | 4-0 +4.2u | 15-21, -2.4u on 36u | 28-36, -4.8u | under, inside two (z -1.4) | **stays** |
| 2u | the hockey / football Dog at +100..+150, the short hockey runner-up, the hoops slot at read 5+, the 💎, the ⭐'s raise | 179-147 +21.0% (+18.8% / +24.0%; +18.3%) | 1-1 +0.5u | 15-11, +16.2u on 52u (+ one 3u 💎 lost) | 16-12, +15.5u | inside (z +0.4) | **stays** |
| all | | 576-508 +14.0% (+10.6% / +19.7%; +11.5%), 4 of 4 seasons | 17-10 +5.7u | 85-73, +19.1u on 138.5u | 110-104, +16.7u | inside (z -0.1) | |

On today's sizes the replay board makes **+63.7u a year, ROI +17.4%, worst stretch -18.4u**. The sizes step the right
way in both halves. Since 11/17 (the max-profit sizes) live: ½u 39-28 +6.6u, 1u 20-16 +4.6u, 2u 11-11 +6.0u.

**The 1u tier, taken apart** (every graded play on file that posted at 1u-1.5u, 40-54): the paused college football
gap play 4-13 -5.9u; kinds a dated rule already re-sized 14-19 -0.4u; **still 1u: 22-22, +0.8u** - the altitude over
11-11 -1.1u, the board's 1u kinds 11-11 +2.0u (11-9, +4.0u since 10/25; the hoops slot at read 4 is 9-4, +6.8u).
Nothing left to cut.

**The 2u+ tier**: 24-13, +43.9u on 81.5u on file; 16-12, +15.5u since 10/25. The hockey Dog 8-5 +9.0u, the hoops slot
at read 5+ 3-5 -1.2u, the 💎 0-2 -5.0u, the short hockey runner-up 3-0, the college football Dog 3-0.

**The drift** (`s2_tiers.out`). Outside two standard errors of the replay: college football (3-13, z -2.2 - eight of
them the paused gap play; the season is over), dogs +200..+350 (1-9, z -2.5 against a replay cell of 41 plays - a
watch, the Cowboys +225 this week), and hockey ½u running HOT (23-7, z +2.7 against a replay edge of about +5% - no
size on a hot run; `s3_sizes.out`: the hockey favorite value play at 1u is matched by a random draw 1,723 times in
2,000). Inside two: the 1u tier (-1.4), the Lock (2-4, -1.9), the hoops slot at read 5+ (2-5, -1.5), NBA ½u (6-14,
-1.7), the NBA floor (-1.2).

## 3. Every edge against the price and the close (`s1_live.out`, `s4_judges.out`)

Since 10/25 the board beat the close on 58 of 146 (worse 35), **+0.45 points a pick**; the early box 16 of 36 (worse
15), -0.67.

| kind (since 10/25) | W-L | units | the prices expected | beat the close (worse) | judge |
|---|---|---|---|---|---|
| the college hoops spread stack | 17-9 | +3.3u | 13.6 | 5 of 14 moved our way (2) | 26 of 100 (off under 52%) |
| the college hoops dog slot | 16-10 | +8.1u | 11.4 | 12 of 26 (10) | 26 of 50 |
| favorite value plays | 16-4 | +3.4u | 11.2 | 8 of 20 (2) | - |
| the daily floor | 12-8 | +3.3u | 8.9 | 8 of 20 (6) | - |
| the Dog of the Day | 10-11 | +9.9u | 8.8 | 5 of 21 (5) | - |
| the NBA floor | 6-11 | -1.1u | 7.1 | **10 of 17 (4), +1.3 pts** | 17 of 20, 35% won (off UNDER 35%) |
| the runner-up dog | 4-5 (4-7 on file) | +6.4u | 3.8 | 3 of 9 (2) | 11 of 20, 36% won (off under 35%) |
| the Lock | 2-4 | -2.0u | 3.5 | 4 of 6 (2) | the NFL Lock 2-3 (section 5) |
| the 🔍 hoops gap play | 0-2 | -3.0u | 0.9 | 1 of 2 | 2 of 50 |
| the 💎 hockey max play | 0-2 | -5.0u | 0.9 | 1 of 2 | 2 of 25 |
| ⛰️ the altitude over | 11-11 | -1.1u | 11.6 | **13 of 22 (7), +0.09 pts** | 22 of 50 |
| 🏀 NBA opening line | 3-5 | -1.5u | 3.7 | - | 8 of 20 |
| 🏀 NBA over, main guys out | 3-1 | +0.8u | - | 0 of 4 (1) | 4 of 40 |
| the ⭐ (11/4 on) | 11-17 | -0.8u on 42.5u | 12.6 | 11 of 28 (5) | read against +13% flat |

By sport since 10/25 (board): hockey 34-15 +19.2u, college hoops 35-21 +9.6u, NBA 10-16 +1.4u, NFL 3-8 -3.1u, college
football 3-13 -8.0u. By price: favorites 18-6 +2.2u, +100..+150 37-38 +10.0u, +151..+199 12-11 +10.0u, +200..+350
1-9 -6.3u, spreads 17-9 +3.3u.

**No judge has reached its sample.** **The NBA floor is the one on its line this week: 6-11 at 17 of 20.** It is off
at 20 under 35% won - it needs 1 win in its next 3 to stay. It beats the close by 1.3 points a pick (10 of 17), and
on the replay a 6-11 or worse run of 17 happens 17% of the time at its own win rate. The judge decides, not this
review. The runner-up dog needs 3 wins in its next 9.

**The built weights on the tracker**: the daily runs read each tag the day it reaches its size (12/10 the
non-league road favorite's rank weight came off, 12/11 the top-scorer-sat rank weight came off, 12/8 the tune-up
weight stayed at 60-40). Nothing new at a stated judge this week (`daily_1214/lt_crossed_out.txt`).

## 4. The flagged items, one by one

### (1) ⛰️ The altitude over - 11-11 at 22 of 50 (`s5_alt.out`)

| | record | at the close |
|---|---|---|
| the rule, 2018 -> 12/13 (this season in) | **512-351, +13.1%** on 870 | train +10.4% (4 of 4) / held +15.4% (5 of 5); a point worse +8.0%; placebo 0 of 2,000 |
| this season, every rule game at the close | **17-10, +20.1%** | 12-9 since our first bet |
| our 22 bets at our number | **11-11, -1.1u** | the same 22 at the closing number: 12-10, +1.0u |

The close finished above our number 13 times, the same twice, below 7; +0.09 points our way on average. 11 or fewer
of 22 happens **25%** of the time if the rule is exactly as good as its study and 50% if it only breaks even - 22
bets cannot tell the two apart (x1.44). A quarter of Kelly on two standard errors low is still 1.8u-1.9u. From 11-11
the judge at 50 turns it off 12% of the time if the study is right and 43% if it is a coin. **Stays 1u to its judge
at 50.** ½u until the judge is the owner's option, unchanged from 12/7: +1.9u instead of +3.7u over the next 28 if the
study is right, -0.6u instead of -1.3u if it is not.

### (2) The ⭐'s "weak cell" - weighed read under the price, own read over (`s9_reads.out` a)

Live (12/12's read): 18-31 against 20.4 expected (z -0.7). On the replay board, every moneyline play by which read
clears the price it posts at:

| cell | the replay | train / held | seasons | a random draw of board plays as bad | live |
|---|---|---|---|---|---|
| both reads over the price | 83-54, +19.5% | +19.7% / +19.3% | 4 of 4 | 1,442 of 2,000 | 15-21 |
| **weighed UNDER / own OVER (the flagged cell)** | **168-179, +11.5%** | **+14.7% / +5.2%** | 3 of 4 | 598 of 2,000 | 18-31 |
| weighed over / own under | 25-31, -12.1% | -22.4% / -3.7% | 0 of 3 | **78 of 2,000** | 6-2 |
| neither over | 300-244, +16.9% | +9.1% / +34.7% | 4 of 4 | 1,605 of 2,000 | 37-22 |

- **The flagged cell makes money on the replay in both halves.** It is not a losing kind of play; the live 18-31 is
  49 bets inside noise.
- **The ⭐ inside it** is flat on the replay (29-31, +2.5%; a random draw of ⭐s as bad 432 of 2,000) - and the ⭐'s
  2u raise fired there 11 times and went 9-2. "The ⭐'s raise never in this cell" costs **-3.1u a year**; "the cell
  never bigger than ½u" costs **-10.9u a year**; "the cell not bet" **-17.4u a year**. None is earned.
- **Inside the cell, one kind is soft: the hockey Dog at +100..+150 (2u)** - 13-20, -12.3% in the cell (both halves
  down, 0 of 3 seasons) against 68-67, +10.9% outside it. A random same-size draw of hockey Dogs is as bad 318 times
  in 2,000 (16%) - not the 5% the bar asks, on 33 plays. Live the hockey Dog in the cell is 2-4 (the Flyers 12/8
  lost, the Penguins 12/12 won). **A watch, the owner's option below - not a rule.**
- **The cell the replay does not like is the other one** - weighed read over / own read under: 25-31, -12.1%, both
  halves, 0 of 3 seasons, a random draw as bad 78 of 2,000 (3.9%). It is 56 plays, z -0.9 against its prices, four
  cells were read, and live it is 6-2. It is hockey (the favorite value play 16-13, the hockey Dog 4-9, the 💎 cell
  5-7). Under the bar - named here so the next review reads it again with more rows.

### (3) The NFL Lock at ½u - 2-3 live (`s9_reads.out` c)

On the replay the NFL Lock is 9-6, +1.7% flat (train 5-2 / held 4-4 -16.0%; 3-1, 2-1, 3-2, 3-3 by season). **No NFL
Lock at all = 0.0u a year; the NFL Lock at 1u = 0.0u a year** - at ½u it cannot hurt and it has not earned more. The
11/16 study's nine-season football board is where its size came from (the thin ones 54-24, the 1u ones 6-10). 2-3 at
prices that expect 2.9 wins is nothing. **Stays ½u, never the ⭐.** The NFL season has three weeks left.

### (4) Football's "sharp money moving this way" - is it reading look-ahead opens as money? (`s8_sharp.out`, `s10_sharp_board.out`, `s11_settle.out`)

**Yes - about half the time.** The reason fires on a 0.08 move from the STORED OPEN, and a football open is hung
before the two teams' last games. Split on the paid looks (2023-26, 883 NFL / 2,253 college games with a stored open):

| | NFL | college |
|---|---|---|
| the stored open and the first fair look (after both teams' last games) sit 0.08+ apart | 82% of games | 70% |
| the reason's firings in -150..+350 | 271 | 620 |
| ... ALL RE-PRICING (under 0.04 moved in the game week) | **157 (58%)** | **296 (48%)** |
| ... the game week carried it (0.08+) | 83 (31%) | 225 (36%) |

So the 12/13 Chiefs were the rule, not the exception: the label "sharp money" is last week's score more often than it
is money. **But against the price no version of the move is worth anything, and the two leagues point opposite ways:**

| at the game-day price | NFL | college |
|---|---|---|
| every side in the band | 387-607, -6.5% | 692-1,079, -3.2% |
| the reason fires (as built) | 116-155, -11.2% | 240-380, -3.7% |
| ... all re-pricing | 66-91, **-13.4%** | 126-170, **+6.8%** |
| ... the game week carried it | 36-47, -10.5% | 88-137, -6.2% |
| "the fix": the first fair look -> game day 0.08+ | 85-131, -7.9% | 142-237, -8.3% |

- **On the board's own football plays** (the replay): 60 carried the reason; of the 43 with paid looks the re-priced
  ones went 9-15, -33.4% (both halves) and the game-week ones 9-10; only five had it as their ONLY named reason (1-4)
  - taking those off the board is **+0.9u a year**, the same worst stretch. Tiny.
- **On our own tape this season** the split depends on how long you wait for the number to settle. The paid looks'
  "first fair" is 40+ hours after the games (NFL) / 60+ (college); our hourly tape's first row after the final
  whistle is the look-ahead number still hanging. The Chiefs' game-week move is +0.13 at no wait, +0.08 at 15 hours,
  -0.01 at 24. The live football picks that carried the reason: 10-11; the ones a 36-hour wait calls re-priced are
  **7-5** (San Diego St +235 won on it as its only reason, UConn +240 lost).
- **This season's NFL firings on our tape**: re-priced 12-19 (-15%), game-week 9-9 - the NFL half agrees with the
  paid looks; college re-priced 32-36 (+10%), game-week 79-137 (-7%) - so does college, the other way.

**The verdict: a true finding, no fix that clears.** A definition fix would take a named reason off football sides -
and a floor play needs a named reason, so it changes which plays post. In the NFL that helps a little; in college it
drops the half that did BETTER; the wait that defines "fair" is not settled on an hourly tape; and 7-5 live says
nothing. The label is on no card line (11/21), so nobody reads a false "sharp money". The read's own line-move dial
was fit on these same opens. **Not wired. The owner's options are below.** One thing worth a daily read at its size:
**the NFL dog carrying the reason is 45-103, -23.5% at the game-day price (4 of 4 seasons down, z -2.0; the
re-priced ones 24-63, -29.9%)** - the public chasing last week's score, the paused blowout spot's story. Under the
bar today; a tracker lead is the next step, not a weight.

### (5) The spread stack - 17-9 live (`s4_judges.out`)

17-9, +3.3u on 13u (65% covered; this week 6-3). At its study's 56% a 17-9 or better run of 26 happens 22% of the
time; at the break-even 52.4%, 13%. The second look moved our way on 5 of 14, against us on 2. It is running a
little hot and inside its study. **½u stands; judged at 100, off under 52.4%.** A bigger size was not testable here
(the stack's replay rows are not on this machine) and a quarter of Kelly on the low end of 56% is about ½u-0.7u
anyway - nothing argues for 1u.

## 5. Should any size come down? Could any go up? (`s3_sizes.out`)

Unchanged from 12/7 - the same rows: every 2u play at 1u = **-22.6u a year**; every 1u play at ½u = -4.8u a year; the
hoops slot's read 5+ at 1u = -3.7u a year; the hockey Dog +100..+150 at 1u = -3.5u a year for the same worst stretch;
the ⭐ a pure label = -5.1u a year (the raise's added units +15.6u on 28u, placebo 65 of 2,000); the 💎 at 3u again =
+2.7u a year, at 1u -2.7u. Up: the NBA favorite play at 2u (its own tier as good 664 of 2,000), the read-4 hoops dog
at 2u (798), the hockey favorite value play at 1u (1,723), the floor's hockey dog at 1u (1,489). **No size comes
down and none goes up.** The 🔍 hoops gap play (0-2 live, 35 replay plays, halves opposite) stays to its judge at 50.

## 6. For the owner

| option | what it does | the numbers |
|---|---|---|
| the altitude over at ½u until its judge at 50 | halves the swing while it proves itself | +1.9u instead of +3.7u over the next 28 bets if the study is right; -0.6u instead of -1.3u if it is wrong. **Recommended: leave it 1u** (this season 17-10 at the close). |
| the hockey Dog at +100..+150 at ½u when its weighed read is under the price | the one soft kind inside the ⭐'s "weak cell" | 13-20, -12.3% on the replay (both halves), against 68-67 +10.9% for the other hockey Dogs; a random draw as bad 16% of the time - not earned; live 2-4. About +2u a year on the replay if it is real. |
| football: take "sharp money" off as a named reason when the game week did not move the price | the label would be true | the replay board +0.9u a year (five plays in three seasons, 1-4); in the NFL the re-priced sides lose (-13.4%), in college they do better than the rest (+6.8%); live the picks it touches are 7-5. **Recommended: leave it** - it is on no card. |
| football: NFL only | the half where the numbers agree | NFL re-priced 66-91 on the paid looks, 12-19 on our tape this season; on the board it is about one play a year. |
| the hockey Dog +100..+150 at 1u · the ⭐ a pure label · the 🔍 hoops gap play 1u flat | open from 12/7 | -3.5u a year · -5.1u a year · -1.2u a year on the replay |

**Watches:** the NBA floor at 20 graded (6-11 - one win in the next three keeps it), the runner-up dog at 20, the
altitude over at 50, the hoops slot at 50 (16-10), the spread stack at 100 (17-9), the 💎 at 25, dogs +200..+350
(1-9 since 10/25), the weighed-over / own-under cell (25-31 on the replay), the NFL dog carrying "sharp money"
(45-103 on the paid looks - a lead for a daily run to tag).

## The CLAUDE.md bullet (NOT added - the rulebook is the main session's / the owner's to edit)

> - **📏 12/14 - THE WEEKLY SIZING + EDGES REVIEW: NO SIZE MOVED, NOTHING WIRED (results/studies/weekly_1214/).** The
>   week 17-10, +5.7u; the board since 10/25 85-73, +19.1u on 138.5u; every tier inside its replay (½u 55-40, 1u
>   15-21, 2u 15-11). The ⛰️ altitude over stays 1u to its judge at 50 (11-11 at 22; this season's rule games 17-10 at
>   the close, the rule 512-351 +13.1%). THE ⭐'S "WEAK CELL" IS NOT WEAK: a board play whose weighed read is under
>   the price while its own read is over is 168-179, +11.5% on the replay in both halves - never a ⭐ rule, a size or
>   a skip off the live 18-31 (the hockey Dog at +100..+150 inside it, 13-20, is the owner's option; the replay's
>   soft cell is the other one - weighed over / own under, 25-31 - a watch). The NFL Lock stays ½u (the replay 9-6;
>   no Lock or 1u = 0.0u a year). 💸 FOOTBALL'S "SHARP MONEY MOVING THIS WAY" IS LAST WEEK'S SCORE ABOUT HALF THE TIME
>   (58% of its NFL firings, 48% of college's had no game-week move after the first fair number) AND IT STAYS AS
>   BUILT: the re-priced half loses in the NFL (-13.4%) and does better in college (+6.8%), the live picks it touches
>   are 7-5, the "first fair number" on an hourly tape is not settled (the Chiefs' move is there at 15 hours and gone
>   at 24), and it is on no card - never re-studied without a season's more tape; the NFL dog carrying it (45-103) is
>   a lead for the tracker. The spread stack (17-9) stays ½u to its judge at 100.

## Limits

The board replays at the closing price with no injury report; "held out" is its later half. The rows are the 11/30
build (not this week's code); the spread stack and the altitude over are not on it. The live sample is 158 board
plays and 56 early plays since 10/25. The stored-open study has four seasons (2023-26 - the game files hold no open
before that), so "both halves" there is two seasons each; the paid looks come every two days and end 9/29, our own
tape starts 10/1 - the two never overlap. The read cells use the two reads the row / the leg stores (`p`,
`raw_own`); the hockey Dog's own rule asks a third thing (the own read against the no-vig market).

## Files

`s0_days` the week day by day · `s1_live` the week and the live record by size / kind / sport / price, the close, the
⭐ · `s2_tiers` every tier on the replay, the drift · `s3_sizes` the ⭐'s raise, the hockey sizes, every size down / up
· `s4_judges` every quit rule · `s5_alt` the altitude over · `s6_gap` the hoops gap play · `s7_live_tiers` the ledger
by tier, the 1u tier taken apart · `s8_sharp` football's "sharp money" split into the re-pricing and the game week
on the paid looks · `s9_reads` the read cells, the ⭐ inside each, the reason on the board's plays, the NFL Lock ·
`s10_sharp_board` the fix on the board's own football plays and the live picks · `s11_settle` how long the first fair
number takes to settle, our tape at each wait · `tlib` the rig (the 11/30 rows, the 12/1 ⭐ rule).
