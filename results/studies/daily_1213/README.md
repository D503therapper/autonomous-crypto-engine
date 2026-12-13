# 12/13 daily studies

The owner's daily routine - the board check, yesterday's picks, the lead tracker and the day's NEW reads - run under
the bar the 12/6 skeptic's audit asks for (`results/studies/skeptic_1206/README.md`): a new weight only if it survives
counted against EVERYTHING read today, plus both halves and the five checks.

**In one line:** **NO NEW WEIGHT, NO NEW LEAD, NOTHING NEW AT A JUDGE. ONE REAL BUG FIXED - YESTERDAY'S OWN FIX WAS
BEING UNDONE BY THE PAGE** (the true line "3 straight W's for SC Upstate" was cut on every render, the card went SHORT
and the pick audit flagged it), plus one false audit flag. The board's two plays are inside every rule. Yesterday went
**6-0, +5.35u**. Six reads on a store read at its size for the first time (the pre-tip log: 1,356 college hoops games
and 271 NBA games since 11/3 - the 11/11 study's own "re-test at 1,000 games", and the total's move, which every earlier
run wrote down as "could not be run") - 42 cells, the bar |z| 3.24, the best cell 2.37. **No posted pick, price or
size changed. No standing rule changed.**

Test (one, in `sports_test.py`):
`test_daily_1213_board_check_the_page_reads_its_own_d1_set_so_a_true_d1_streak_is_never_cut`.

## 1. The board check (12/13)

59 games on the Pacific day (NFL Week 14, a light college hoops Sunday). `board.py` -> `board_out.txt`;
`shown.py` -> `shown_out.txt` (each card as the page shows it).

**What posted at 16:00 UTC - and nothing was added through 18:06 UTC (the last look):**

| pick | size | check |
|---|---|---|
| Chiefs -139 at the Bengals (the Lock of the Day - football's thin Lock-grade favorite, `fb_thin_lock`; previewed at -143) | ½u | the 11/16 football rule: a Lock-grade favorite on a thin edge IS the Lock at ½u; the NFL Lock is ½u thin or not and never the ⭐ (no ⭐ today - right); inside -150, not plus money, not in -119..-101; the weighed read 57.0% against a no-vig 55.9%; one Chief on the report (DT Omarr Norman-Lott, inactive - said by the game-day list); Action Network -140 |
| Vermont -3.5 (-110) vs Northeastern (the spread stack +0.05 on two weights: across the hot-ATS side 0.03, the glass 0.02) | ½u | exactly the +0.05 a play needs; -110 inside -127; a true home floor; Action Network the same number and price |

One pick a game, nothing past -150 / +350, units on both, no lean, no Dog (nothing cleared - the board says so), no
early play open. `slate_check.json`: 59 games / 48 looked at / no problems. `pick_check.json`: both pass every check
(Vermont's card had one line rewritten or dropped before the post - the check doing its job). The card audit: 2 cards,
17 lines, nothing false / outdated / senseless, 6.5 fact lines a card, both say why, quality 100, no SHORT card.

Read line by line and left alone: the Chiefs' line under the pick is the rest edge (football - rest talk is only barred
outside a back-to-back in the every-other-night leagues); "sharp money moving this way" is a reason on the leg and is
on no card line (11/21); the page cuts "📅 Last time out ... Bengals took a 27-10 loss to the Browns" as it should.

## 2. Yesterday's picks (12/12) - 6-0, +5.35u

`yday.py` -> `yday_out.txt`; `yday_box.py` -> `yday_box_out.txt`.

| pick | result | why | the close |
|---|---|---|---|
| ⭐ Penguins +124 2u (the hockey Dog of the Day) | WON 2-1 at the Lightning | a power-play goal (1 for 4), 1-1 through overtime, won in the shootout; shots 22-23 - a one-goal road win against a team without Kucherov and Cirelli, the card's first line | closed +124 - the same |
| Tarleton St -6.5 (-108) ½u (the stack +0.07) | WON 66-58 | down 32-24 at the half, 42-26 after it; Missouri St shot 20 of 62 and 3 of 18 from three and still took the glass 44-29 | closed -6.5 (-108) - the same |
| San Francisco +1.5 (-104) ½u (the stack +0.07) | WON 64-52 outright | 41-35 in the second half - the card's "they close" line; the glass 41-34 | closed +1.5 (-104) - the same (the second look's +2 was the better number and it did not matter) |
| SC Upstate +21.5 (-110) ½u (the stack +0.05) | WON - lost 69-62, covered by 14.5 | Davidson went 5 of 20 from three - the "lucky from three" weight the card got its line for yesterday | closed +21.5 (-110) - the same |
| Magic +120 ½u (the NBA floor) | WON 118-100 at the 76ers | 37-25 after one quarter; the glass 49-38 (the card's 🧲 line); 16 threes | closed +105 - **beat the close by 15 cents** |
| ⛰️ Over 157.5 (-115) 1u Saint Mary's @ New Mexico (posted 12/11) | WON 92-91 in overtime | 80-80 at the end of regulation - already over the number without the extra five minutes | closed 155 - **the close was 2.5 better than ours** |

The board 5-0, +4.48u; the early box 1-0, +0.87u. Beat the close on 1 of 6, the same number on 4, worse on 1. **The
spread stack is 17-8 live (68%); the altitude over is 11-11, 22 of its 50.** One good Saturday is one Saturday - six
bets, four of them coin-priced; nothing here is a reason to size anything.

**Card lines against what happened:** nothing false. The Magic card's "deep squad · 8 guys play real minutes" line
was cut by the page once Franz Wagner was ruled out after the post (the whole-card rule working live); the 🔄 updates
named Wagner, Morales and van Riemsdyk. **Two things were wrong, both ours, both fixed today:**

### The fix - the page undid yesterday's fix (words and flags only - no pick, price or size)

**(a) 🔥 THE PAGE READS ITS OWN DIVISION I SET (`sports_card_check.team_facts`).** Yesterday's rule: a college hoops
streak counts the D1 games of the team's current run, and "the page's check takes either count, so a true line is
never cut". The rebuilt SC Upstate card said "🔥 3 straight W's for SC Upstate." (four wins, one over S Wesleyan) - and
**the page cut it on every render**, the card showed 5 fact lines (SHORT again) and the pick audit logged "says SC
Upstate won 3 straight - the games say won 4". Why: the check asked the breakdown's D1 set
(`sports_breakdown_v24.non_d1`), and that set is only loaded while a card is being WRITTEN. On a render it is empty,
every school reads as Division I and the "D1 count" came out 4 - the same as the whole run. Yesterday's test set the
breakdown's set by hand, so it never saw this. Now the check reads its own D1 set off the games file
(`sports_card_check.d1_set` - the one its other D1 reads already use), the breakdown's only as the fallback. The 12/12
card as the page shows it now has the line back and 6 facts (`shown.py 2026-12-12`).

**(b) THE PICK AUDIT TAKES EITHER COUNT TOO, AND THE 🪑 LINE IS NOT AN INJURY CLAIM (`sports_audit.card_facts` /
`_streak_d1`).** The audit's own streak check (a third reader the 12/12 fix never reached) flagged "the card says 3
straight wins, the games say 4" - it now takes the run or the run's D1 games for a college hoops team. And it flagged
"the card names Trey Williams Jr. as out - he's not on the injury report it was posted with" on the Tarleton St card:
that is the 🪑 line "Missouri St played their last game without Trey Williams Jr., their top scorer" - the box score's
fact and the leg's own stack reason, never a claim about the report. A name the leg's own "missed their last game"
reason carries is no longer flagged; any other man named out and not on the report still is.

Ops note, not re-studied: last night's fix outside the engine (the crypto dashboard's every-minute push was cancelling
almost every Pages rebuild, so a graded pick could reach the page up to 30 minutes late; `run_live.push_docs` now waits
100 seconds after any push to main) - today's first grades are the first full test of it.

## 3. The lead tracker - nothing new at a judge

`lt_crossed.py 2026-12-12` -> `lt_crossed_out.txt`; `lt_all_out.txt` (every tag); `lt_judges.sh`, `lt_old_judges.sh`
-> `*_out.txt`; `lead_tracker.py` -> `lead_tracker_out.txt`. A 128-game Saturday moved a lot of college hoops tags.

- **Yesterday's watch - "college hoops road dog, first game back from a neutral site (fade)": still 17-23, +13.1% at
  40.** No new graded row. Its judge is 50; it is running against its fade - read it there, not before.
- **Past a round mark, read against its stated rule, nothing to do:** the tune-up spread weight 78-52 covered on 130
  (60-40 at its 100 - read 12/8, it stays); the turnover-matchup dog 27-80, -27% on 107 (the fade is working); the
  25+ point spread dog 54-52 on 106 (27-23 at its 50, read before); the scoreboard-over-yards spread side 29-28 on 57
  (24-26 at its 50 - read 12/5, it stays); the two weights already off (the turnover-prone small favorite 52-51, the
  top-scorer-sat spread side 34-32) are still not losing - both calls hold.
- **Moving, not at their size:** the home side off 7+ days against a team in rhythm 17-20 at 37 of 50 (the visitor
  22-16); the hot-ATS side 6-10 covering at 16 of 50 (today's Vermont sits across one - the fade is paying); the paint
  dog 9-8 at 17 of 60, the dog facing one 6-13 at 19; the weak-building small favorite 6-4 at 10 of 50; the
  top-minutes-sat dogs 4-7 (NBA) and 3-4 (hockey) of 60 each; the top-25 road team 10-8 covering at 18 of 50; the
  tune-up dog lead 16-21, +10.9% at 37 of 60; the hockey money-left dog 25-58, -22.7% on 83.

No built weight reached a stated judge today.

## 4. The day's reads (42 cells - the family bar is |z| 3.24; the best cell is 2.37 on 111)

**Checked first and dropped because answered before** (`SPORTS_FINDINGS.md`): everything on the 12/12 list (about
forty), and today's own first list ran into three more - the 1st-half SPREAD's share of the full spread as a read on
the full game (10/29, `sports_leads.h1_share` - a first pass was run before the check caught it and is not kept), the
moneyline against its own spread (10/21 NBA, football), the 1st-half moneyline's lean (11/28 - its own re-read is
12/19, on the line tape). NFL Week 14 and the bowls hold no question the file has not answered (late-season NFL,
clinched / eliminated, weather, the bowls and the interim coach, the layoff).

**What is left is one store nobody had read at its size.** `sports_h1log` has logged Action Network's consensus
full-game spread / moneyline / total and 1st-half spread / total every hour since 11/3 for every NBA and college
hoops game inside a day of its tip, with our own ESPN spread beside it. The 11/11 study read 252 games of it and
wrote "keep logging (re-test at 1,000 games)". It holds 1,356 finished college hoops games and 271 NBA games now -
and it holds TOTALS by the hour, which our line tape and the paid history do not. `s_h1.py` -> `s_h1_out.txt`. Every
bet is a number logged 10+ minutes before the tip, graded on the game file's final / 1st-half score. One season, six
weeks: the halves are 11/3-11/22 and 11/23-12/12.

| # | read | verdict | numbers |
|---|---|---|---|
| S1 | **THE 1ST-HALF SPREAD AGAINST ITS SHARE OF THE FULL SPREAD, ON REAL PRE-TIP NUMBERS** (the 11/3 lead: +5.5% on 2,140 on after-the-game numbers; the 11/11 read of the log: -12.6% on 50) - the side the 1H line leaves cheap against 0.549 x the full line, at the 1H's own juice | **DEAD as a bet - the lead does not show at 1,356 games** | college hoops: 0.5+ cheap 200-178 (52.9%), -2.1%; 0.75+ 93-78 (54.4%), **+0.5%** (z +1.15; the halves +0.4% / +0.7%); 1+ 41-42, -8.6%. The cheap side covers a little more than half and the 1H juice (-112 to -115: every 1H side -6.1%) eats it. NBA (0.57 x): 0.75+ 15-10 - 25 bets. The 11/3 number was Action Network's after-the-game snapshot, not a price a bettor could get. The log keeps running (it costs nothing and feeds S3-S6); the 1H spread is closed as a play |
| S2 | **THE 1ST-HALF NUMBER THAT DID NOT FOLLOW THE FULL GAME'S MOVE** (the full line moved a point or more from its first logged number, the 1H half a point short of following) | **it does not happen** | 6 college hoops games of 1,356 and 10 NBA games (3-3, 6-4). The book moves the two together - the "lag" the 11/3 note hoped for is not there |
| S3 | **THE TOTAL'S MOVE** (never run - "the paid history holds no totals", "our line tape holds no totals"): the first logged total to the last pre-tip one, betting WITH the move at the last pre-tip number, -110 | **nothing - with it or against it** | college hoops: up 1.5-3 the over 71-88 (44.7%, z -1.35), up 3+ 75-68; down 1.5-3 the under 92-77 (54.4%; the halves 47.8% / 59.0%), down 3+ 105-103. NBA: up 3+ the over 18-10, down 1.5-3 the under 24-17, down 3+ 21-23. No cell at \|z\| 2, the halves disagree, and following a move at the number it moved TO is a coin - the move is in the price. For the record: every college hoops over at the last pre-tip total is 645-706 (47.7%) - the under 52.3%, right at its break-even |
| S4 | **THE 1ST-HALF TOTAL AGAINST ITS USUAL SHARE OF THE FULL TOTAL** (the median share 11/3-11/22: 0.473 college, 0.512 NBA), the 1H over / under at -115 | **the day's best cell, under the bar; a market we don't post** | college hoops, the 1H total 1+ point HIGH for the full total -> the 1H under **68-43 (61.3%), +14.5%, z +2.37** (the halves 63.2% / 58.1%; the share was fit on the first half, so only the second is clean: 25-18); 1+ LOW -> the 1H over 91-97. NBA high -> under 16-12 (the halves 10-5 / 6-7). 2.37 against a bar of 3.24 on 42 cells; a 1st-half total is a new kind of play (the owner's call) - read it again at 300 such games, not before |
| S5 | **WHAT THE 1ST-HALF TOTAL'S SHARE SAYS ABOUT THE FULL-GAME TOTAL** (the top / bottom fifth of the share) | **nothing** | college hoops: the front-loaded fifth's full-game over 112-142 (44.1%, z -1.88; both halves 44%) against 47.7% for every over - a point and a half of z over the base; the back-loaded fifth 127-126. NBA 27-28 / 28-26 |
| S6 | **OUR OWN ESPN SPREAD AGAINST THE CONSENSUS AT THE SAME HOUR** (the number the engine posts on against Action Network's - the 11/23 "second look"): the side OUR number is kind to, at our number, -110 | **nothing - a number off the consensus is neither an edge nor a trap; flag, never hold, is right** | college hoops: the two differ in 248 of 1,338 games (18.5%: half a point 69, a point 135, 1.5+ 44). The side our number is kind to 123-125 (49.6%, both halves 49.6%); a point or more 92-87; 1.5+ 26-18 (the halves 9-13 / 17-5 - noise). NBA 35 of 271 differ: 16-19. A "free" half point or point at ESPN's number has covered like a coin - so it is not free, the consensus is not the truer number either, and a stack play is neither better nor worse for its second look disagreeing (yesterday's San Francisco) |

**Not ten.** The owner's rule is no repeats; six reads were all the new data on this machine would carry. Nothing
wired from them. **Closed today:** the 1st-half spread as a play (S1 / S2 - the 11/3 lead, at the size its own
re-test asked for).

## 5. What is wired

| | where | what it does |
|---|---|---|
| 🔥 the page's streak check reads its own D1 set | `sports_card_check.team_facts` (`d1_set(games)`) | words only - a true "N straight" line on a college hoops card is no longer cut on a render |
| the pick audit takes the run or its D1 games | `sports_audit._streak_d1` / `card_facts` | a flag only |
| the 🪑 top-scorer-sat line is no injury-report claim | `sports_audit.card_facts` | a flag only |

**No new weight. No new lead. No tracker tag. No pick, price, size or standing rule changed.** The breakdown VERSION
stays 95 - nothing is written differently; the page stops cutting a true line.

## 6. The owner's calls (not wired)

None new. Still open from before: the glass's spread weight by the letter of its judge and the top-scorer term in the
½u stack (12/11), the altitude over's size (11-11 at 22 of its 50), the 🔍 hoops gap play, the suspension hold's off
switch, an NBA second-night dog held for its report (12/1), a college football spread play off a win that didn't
cover (12/4), the audit's eight options, the Odds API key, and for the crypto side the paper engine's pulls that name
no branch (12/10).

## 7. The CLAUDE.md bullet (WRITTEN OUT HERE, NOT ADDED - paste above "ONLY PRODUCTIVE STUDIES")

- 🔥 A CHECK THAT RUNS ON THE PAGE READS THE PAGE'S OWN DATA, AND THE PRE-TIP LOG AT ITS SIZE (12/13 daily studies - no new weight, no new lead, nothing new at a judge; results/studies/daily_1213/README.md; test test_daily_1213_board_check_the_page_reads_its_own_d1_set_so_a_true_d1_streak_is_never_cut): (1) THE 12/12 STREAK FIX WAS BEING UNDONE ON EVERY RENDER - the rebuilt SC Upstate card's true "🔥 3 straight W's" (the run's Division I games) was cut by the page, the card went SHORT and the pick audit flagged it, because the page's streak check asked the breakdown's D1 set, which is only loaded while a card is being WRITTEN; it reads its own D1 set off the games file now (sports_card_check.team_facts -> d1_set), and the pick audit's streak check takes the run or its D1 games too (sports_audit._streak_d1). A RULE THE WRITER FOLLOWS HAS TO BE ONE EVERY READER OF THE CARD CAN CHECK WITH ITS OWN DATA - the page, the card audit and the pick audit; a test of a page check never hand-loads the writer's state. (2) THE 🪑 "PLAYED THEIR LAST GAME WITHOUT <THEIR TOP SCORER>" LINE IS THE BOX SCORE'S FACT AND THE LEG'S REASON - the pick audit no longer flags it as a man "not on the injury report" (sports_audit.card_facts). (3) THE PRE-TIP LOG READ AT ITS SIZE (sports_h1log, 1,356 college hoops and 271 NBA games since 11/3; 42 cells, the bar |z| 3.24, the best 2.37): THE 1ST-HALF SPREAD IS CLOSED AS A PLAY - the side the 1H line leaves 0.75+ cheap against 0.549 x the full line covered 93-78 and made +0.5% at the 1H's juice (the 11/3 "+5.5%" was an after-the-game snapshot), and the 1H number does not lag the full game's move (6 games of 1,356); THE TOTAL'S MOVE (first run - this log is the only store with totals by the hour) says nothing with it or against it; OUR ESPN SPREAD AGAINST THE CONSENSUS differs in 18.5% of college hoops games and the side our number is kind to covers 123-125 - a second look that disagrees is neither an edge nor a trap (flag, never hold, stands); the 1st-half UNDER when the 1H total is a point high for the full total is 68-43 - under the bar, a market we don't post, read again at 300.
