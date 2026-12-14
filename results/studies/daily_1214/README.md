# 12/14 daily studies

The owner's daily routine - the board check, yesterday's picks, the lead tracker and the day's NEW reads - run under
the bar the 12/6 skeptic's audit asks for (`results/studies/skeptic_1206/README.md`): a new weight only if it survives
counted against EVERYTHING read today, plus both halves and the five checks.

**In one line:** **NO NEW WEIGHT. FIVE NEW TRACKER LEADS. THREE REAL BUGS FIXED, NONE OF THEM A PICK:** (1) the
college hoops scorer line counted a tune-up (the Charleston card's "Martin Kalu is putting up 20 a night" - 29 of
those points came against Voorhees, a non-D1 school; against D1 teams he is at 15 and another man leads the team);
(2) **seven spread tracker tags had never logged a row** - the built weak-building rank weight's own judge among them -
because the 12/4-12/6 tag functions were only ever called for moneylines; (3) a team's "last 10" said again as the
record the card had just said. The board's three plays are inside every rule. Yesterday went **0-2, -1.0u** - two
fair ½u bets that lost. Two reads on questions the file had never answered: **the hockey "2+ men out" hold** (never
studied in hockey - by the box the held dog is at its price) and **the top scorer who sat, by what his team did
without him** (asked by today's Charleston play). 114 cells, the bar |z| 3.5, the best cell 3.26 on 148.
**No posted pick, price or size changed. No standing rule changed.**

Tests (three, in `sports_test.py`):
`test_daily_1214_board_check_a_college_hoops_scorer_line_counts_division_i_games`,
`test_daily_1214_the_spread_tags_of_the_12_4_to_12_6_studies_reach_the_tracker`,
`test_daily_1214_the_top_scorer_who_sat_by_the_result_and_the_hockey_hold_are_leads_and_move_nothing`.

## 1. The board check (12/14)

33 games on the Pacific day (a light Monday: 16 college hoops, 11 NBA, 5 hockey, one NFL). `board.py` -> `board_out.txt`;
`shown.py` -> `shown_out.txt` (each card as the page shows it); `card_rebuild.py` -> `card_rebuild_out.txt`;
`charleston.py` -> `charleston_out.txt`.

**What posted - and nothing else through 18:09 UTC (the last look):**

| pick | size | check |
|---|---|---|
| Charleston -1.5 (+106) at Belmont (the spread stack +0.05 on two weights: Belmont's top scorer Jack Smiley sat their last game 0.03, Charleston off a non-D1 tune-up against a team off a D1 game 0.02) - posted 16:00 UTC, previewed at +102 | ½u | exactly the +0.05 a play needs; plus money, inside -127; a true road floor; the game Smiley missed was a D1 game (at UAB) - the 11/20 rule; Action Network -1.5 (+101); one Charleston man on the report (E. Ellis, out - Covers alone says so: named single-sourced on the health line, as built) |
| Arizona St +1.5 (-122) at Oregon St (the stack +0.07 on three weights: across the hot-ATS side 0.03, the glass 0.02, across a team lucky from three 0.02) - posted 16:22 UTC as a mid-day add, previewed at -119 | ½u | -122 inside -127; two stack plays, the cap is 3; Action Network +1.5 (-120); 7 fact lines, both reasons on the card |
| ⛰️ Over 159.5 (-110) Winthrop @ Wyoming (the early box, posted 12/13 22:28 UTC) | 1u | a home floor 7,165 feet up, never a neutral site; both teams' scoring reads 162.7 against the number (the limit is 3 under); -110 inside -130; posted the day before; Action Network the same number |

One pick a game, nothing past -150 / +350, units on all three, no lean, no Lock (nothing met the standard), no Dog
(nothing cleared), no ⭐ (no unit play whose read beats its price - a spread carries none). The NBA floor posted
nothing and said why side by side (the Nets past +199, the Magic and the Hornets under a score of 0, four sides
waiting on a questionable key man). `slate_check.json`: 33 games / 27 looked at / no problems.

**Monday night football (Steelers @ Jaguars, Jaguars -277 / Steelers +227): no pick - right.** Since 11/16 a
Monday / Thursday game gets a pick only when it is a unit play: the favorite is past -150, and the Steelers +233
were looked at by the floor and sat out ("our raw read likes it more than the full read does" - the 10/29 skip).
The run log's "RULE CHECK: Monday/Thursday NFL game has no pick yet" is the old note, not a held pick (read the same
way 12/3).

**The Charleston card is SHORT (4 fact lines, the floor is 6) - and it is a TRUE thin card.** Every pool was traced
(`card_rebuild_out.txt`) and both teams' files read (`charleston_out.txt`). Against D1 teams Charleston is 4-4,
scores 80 and gives up 80, is out-rebounded by 3 a game and shoots 27% from three; Belmont is rated 70 points higher.
What the pools looked at and rightly left alone: turnovers (Belmont 14.7 a game to our 12.5 - a gap of 2.2, the bar is
2.5), the free-throw line (25 a game to 19 - but teams get only 16 a game against Belmont, so the line's own guard
says no), the paint (41 to 34 - the bar is 8), the glass and the shooting (theirs are better), the schedule lines
(nothing soft in Belmont's wins). The card says its two reasons (🪑 Smiley, 📅 the tune-up), the scoreboard, the
favorite record and one scorer. Nothing to add that is true and argues for us - the hourly audit names it SHORT with
the same words. **No gap in fill_facts / deep_facts / sell_facts. But the trace found a wrong line ON the card:**

### Fix 1 - 💯 THE SCORER LINE COUNTS DIVISION I GAMES (words only - `sports_breakdown_v24.STAR_D1` / `top_scorer(tune=)` / `tune_ids`)

"💯 Charleston's top scorer Martin Kalu is putting up 20 a night lately (5 games)." Kalu's last five: 22, 22, 17, 9
and **29 against Voorhees** (126-65, a non-D1 school). Over his last five games against D1 teams it is 5, 22, 22, 17,
9 - **15 a night** - and the team's top scorer over that stretch is Tavari Johnson at 18. The 11/22 / 11/24 / 12/2 /
12/8 / 12/12 rules took the tune-up out of every other "lately" line (the points, the big nights, the box edges, the
last 10, the streak, the record); the scorer line was the one left. A college hoops scorer line now reads the team's
last five games against D1 teams; the man must still have played the team's LAST game, whatever it was. The page does
not re-derive a 💯 number (nothing to undo it on a render - yesterday's lesson, checked). The rebuilt card says
"Tavari Johnson is putting up 18 a night lately (5 games)". Breakdown VERSION 96 (an open card is re-written; the
pick, its price and its units never change).

### Fix 2 - 🗓️ THE LAST 10 IS NOT A SECOND FACT WHEN IT IS THE RECORD (words only - `L10_ONCE` / `l10_is_record`)

The Arizona St card: "🔥 Arizona St has won 3 straight (8-2)." and "🗓️ 8 wins in the last 10 for Arizona St." - ten
games played, so the last 10 IS the 8-2 the card had just said (the same record twice is one fact - 11/23). When a
team's last 10 is its whole season and the card already says that record next to its name, the last-10 line is not
written; the rebuilt card takes its next spare ("🏁 The first half, last 5 games: 182 points for Arizona St, 152
against") and still has 7 lines.

### Named, not fixed - the pick check has no row for a play the live watcher's run posts

`pick_check.json` lists Charleston only. Arizona St went up in the live watcher's own run ("results 16:22: 0 graded,
1 new") - the same builder, the same pre-post checks - but that job ships picks.json and the page, not
pick_check.json, so the check's record for a mid-day add made there never reaches main (UC Davis on 12/3 the same
way). The play was checked by hand above and is inside every rule. The clean fix is one line in the watcher's ship
list PLUS a merge driver for the file (two jobs would be writing it; a bare add risks the 12/9 "SHIP FAILED" nights
again) - a change to test on a live night, not in a study run. On the NEXT list.

## 2. Yesterday's picks (12/13) - 0-2, -1.0u

`yday.py` -> `yday_out.txt`; `yday_box.py` -> `yday_box_out.txt`.

| pick | result | why | the close |
|---|---|---|---|
| Chiefs -139 ½u at the Bengals (the Lock of the Day - football's thin Lock-grade favorite) | LOST 30-20 | 3-3, 13-6 Bengals at the half, 20-20 after three (14 Chiefs points in the third), then 10-0 Bengals in the fourth. The yards were even (319 to 330); the game was 3 Chiefs giveaways to 1 (Mahomes 19 of 34, 2 picks; a Bengals defensive touchdown) and **14 Chiefs penalties for 129 yards**. The card's "125 rushing yards a game ... we run it down their throat" did not happen: 85 on 24 carries, the Bengals 130 | closed -130 - **the close was 9 cents better than ours** |
| Vermont -3.5 (-110) ½u vs Northeastern (the stack +0.05) | LOST 76-69 at home | down 43-35 at the half; Northeastern hit 11 of 21 threes and gave the ball away 6 times. Both of the read's weights were TRUE on the night - Vermont took the glass 32-26 and the paint 34-28 - and the other side made its threes | closed -3.5 (-110) - the same |

Beat the close on 0 of 2 (the same number on one). **Fair bets that lost** - no missed injury (the one Chief on the
report, Norman-Lott, was said inactive by the game-day list), no starter wrong (Mahomes and Burrow both played), no
stale number, no false card line (every Chiefs and Vermont line re-derives against the files). The spread stack is
17-9 live (65%); the NFL Lock is 2-3 live at its ½u - the size the 11/16 study gave it for exactly this reason.

**One thing read closely and left alone - the Chiefs' "sharp money moving this way" reason.** The stored open was the
look-ahead number (Bengals -125 / Chiefs +105); the Bengals lost 27-10 to the Browns on 12/6, the Chiefs were -122
that night and -142 from Monday to Friday, -139 at our post, -130 at the close. So the "move" was the market
re-pricing off the Bengals' last game, not money on game week - and the open stood because the first price our tape
saw (a pick'em on 12/5, itself a look-ahead) was 3.4 points from it, inside the 4 the 10/2 stale-open rule allows.
Worth about 0.9 of a point on the Lock's read: without it the read is about 56.1% against a no-vig 55.9% - still
Lock-grade, by a hair, and still ½u. The reason is on no card line (11/21). Not a bug by the rule as written; the
football move dial was fit on the same opens. No change - but a football "move" off a look-ahead open is the 11/11
FRESH NUMBER question on the board's side, and it is written down here so the Monday review sees it.

## 3. The lead tracker

`lt_crossed.py 2026-12-13` -> `lt_crossed_out.txt`; `lt_judges.sh`, `lt_old_judges.sh` -> `*_out.txt`;
`lead_tracker.py` -> `lead_tracker_out.txt`.

**No built weight reached a stated judge today.** Past a round mark, read against its rule, nothing to do: the
turnover-matchup spread side 95-108 on 203 (the fade is working); the bookkeeping tag "college hoops dog, 1+ good
fact and no bad fact" 20-30, +0.7% at its first 50 (the 11/3 stack view said +14.5% - flat live; it is no weight and
has no judge, read it again at 100); the stack's own tag 19-11 at 30 (its judge is 100). Still short of their size:
the neutral-site-return road dog 17-23, +13.1% at 40 of 50; the top-25 road team 11-8 covering at 19 of 50; the
hot-ATS side 7-11 at 18; the weak-building small favorite 7-4 at 11; the paint dog 9-8 at 17 of 60 and the dog
facing one 6-15 at 21; the top-minutes-sat dogs 4-9 (NBA) and 3-4 (hockey).

### Fix 3 - 📒 SEVEN SPREAD TAGS HAD NEVER LOGGED A ROW (`sports_leads.spread_tags`, switch `SPREAD_REACH`)

The judge read printed "college hoops spread side getting points in a weak building (the rank weight's judge)" with
nothing under it - nine days after the weight went in. The 12/4, 12/5 and 12/6 tag functions each have a spread
branch, but `sports_leads.tags` sends a spread side to `spread_tags` and returns - and `spread_tags` never called
them (each day's test called its function directly, so nothing failed). Never logged: the weak building's two spread
tags (one of them a BUILT weight's judge), the league game before New Year's home side, the NBA short night's spread
side, the college football spread side off a win that didn't cover, the football spread side off a loss that
covered, the spread side the card's threes edge would sell. `spread_tags` calls the three functions now (and today's);
each answers a spread side with spread tags only. The rows of the last nine days cannot be put back (the tracker
logs the first look of each day) - the seven records start today, and **the weak-building rank weight's "judge at
100" starts from zero**.

## 4. The day's reads (114 cells - the family bar is |z| 3.5; the best cell is 3.26 on 148)

**Checked first and dropped because answered before** (`SPORTS_FINDINGS.md`): everything on the 12/12 and 12/13
lists, and today's own first list ran into these - referees, the whistle, free-throw luck, every team-box and
player-box column (blocks, hits, faceoffs, fouls, technicals, first downs, red zone, possession, penalties, points
off turnovers, defensive touchdowns), the largest lead / the share of the game led, wire-to-wire, the altitude
over's visitor (11/11), the top scorer who sat by HOW LONG AGO (11/26) and by a tune-up (11/20), the price through
pick'em (10/10), the mini-bye (11/12), the bowls, the leans file, the capper's file, the engine's own sim / trend /
explorer stores (each grades itself forward). Two questions were left that the file had never answered - one a rule
the standing rules themselves call "not studied yet", one asked by today's board.

`s_today.py s1` -> `s1_nhl_the_hold_2_or_more_everyday_skaters_out_out.txt`; `s2_topout.py` ->
`s2_cbb_top_scorer_sat_by_the_result_without_him_out.txt`.

| # | read | verdict | numbers |
|---|---|---|---|
| S1 | **THE HOCKEY HOLD - "2+ MEN OUT = NO UNITS"** (`sports.hurt`; football got its study 10/4 and the NBA 10/28 and both went from a block to a weight - CLAUDE.md: "Hockey / baseball (not studied yet) keep the 2+ out / 4+ questionable no-units rule"; today it held the Sabres, the Flyers and the Canucks). By the box 2021-26, the paid 8 AM look / ESPN's open: an EVERYDAY skater = in 8+ of the 10 games before the team's last one; how many of them sat the LAST game (on file at 8 AM - 70% of them are still out that night) | **the held dog is at its price - the whole loss is the top ice-time man the 12/2 weight already reads. NOT WIRED (it is a hold, the owner's call) - two tracker tags on the hold's own sides** | the DOG +100..+350 with 2+ everyday men who sat its last game: **453 of 1,171 where the early price expected 454.6, -4.5% against -4.6% for every dog** (a price-matched set as bad 1,139 of 2,000). Split by the built read: **all three top ice-time men played 278 of 660 against 261.4 (z +1.3), +2.8%** (2021 +1 / 22 -17 / 23 -1 / 24 +12 / 25 +8 / 26 -9); **a top-3 ice-time man among the missing 175 of 511 against 193.2 (z -1.7), -13.9%** (the 12/2 -1's ground). 3+ sat: 117 of 309 against 119.8. The small favorite -150..-101 with 2+ sat: 357 of 684 against 360.2 (the base). LOOK-AHEAD twins (the report's proxy - who is really out tonight): 2+ everyday men out 432 of 1,132 against 436.6, the rule's own regulars (3 of the last 10) 2+ out 1,266 of 3,217 against 1,262.9; 3+ everyday men out 107 of 303 against 115.9 (-13.3%, the close moves 1.3 points against it - late news, z -1.1). The one loud cell is outside anything we bet: the FAVORITE past -150 with 3+ sat 71 of 129 against 81.6 (z -1.95) |
| S2 | **THE COLLEGE HOOPS TOP SCORER WHO SAT THE LAST GAME, BY WHAT HIS TEAM DID WITHOUT HIM** (asked by today's Charleston play: Belmont WON at UAB as a +245 dog without Jack Smiley). The built read's own ground (`sports_ncaab_roster.top_out`, a D1 game missed, box scores 2021-26, ESPN's close), each half against its OWN control (every side across a team that won / lost its last D1 game with its man in it) | **the built stack fact stands; its edge sits where the team LOST without him. Under the bar - no cut, three tracker tags** | the spread side across: **they LOST without him +3.2% on 1,159** (train +2.9% / held +3.6%; 6 of 2,000 against its control's -4.9%); **they WON without him -2.8% on 812** (train -5.2% / held +0.4%; 525 of 2,000 - the base). The two halves are 6 points apart at z 1.4 - not a proven split, so the +0.03 stays on both. Today's exact cell - they won it AS THE DOG - is +5.1% on 217 (train -2.7% / held +14.0%); won it as the favorite -6.4% on 459. The moneyline DOG across: they lost without him **116 of 246, +18.5%** against -2.8% (train +13.7%, 3 of 3 / held +25.0%; a price-matched set as good 16 of 2,000; z +2.1); they won without him **-23.3% on 238** against -9.9% (train -28.5% / held -16.1%; 95 of 2,000), won it as the favorite -31.8% on 148 (z -3.26 - the day's best cell, train -43.3% / held -14.9%: train-made). The built "+2, the favorite lost its last game" already leans the dog read the same way |

**Not ten.** The owner's rule is no repeats; two honest questions were all the file had left open today, and both
came from the board (the hold that kept three hockey sides off it, the reason one of its plays stood on).

## 5. What is wired

| | where | what it does |
|---|---|---|
| 💯 the scorer line counts D1 games | `sports_breakdown_v24.STAR_D1` / `tune_ids` / `top_scorer(tune=)`; VERSION 96 | words only - a college hoops scorer line never counts a tune-up |
| 🗓️ the last 10 that is the record is said once | `sports_breakdown_v24.L10_ONCE` / `l10_is_record` | words only |
| 📒 the spread tags reach the tracker | `sports_leads.spread_tags` (`SPREAD_REACH`) | a log only - seven spread tags (one a built weight's judge) start logging |
| five tracker LEADS from the 12/15 games | `sports_leads.DAILY_1214_FROM` / `daily_1214_tags` | a log only - stamps the board already carries (`opp_top_out`, `dog_ctx`, `hurt`, `top_sat_last`); the board never reads them |

The five tags: "college hoops spread side across a top scorer who sat a game his team WON (the stack fact's weak
half)" - judge at 60: under 50% covered = the owner's call on the +0.03 there (the stack play's replay first), 54%+
= it stands; "college hoops dog across a team that LOST its last game without its top scorer (lead)" - at 40: +10%
or better = the five checks for a +1; "... that WON its last game without its top scorer (fade) (lead)" - at 40:
-15% or worse = the five checks for a -1; "NHL dog the 2+ men out hold keeps off the board, its top ice-time men all
played its last game (the hold's judge)" - at 60: -5% or better = the owner's call below, -15% or worse = the hold
stands and the question is closed; "... a top ice-time man sat its last game" - its control.

**No new weight. No pick, price, size or standing rule changed.**

## 6. The owner's calls (not wired)

**NEW - the hockey hold (S1).** Hockey still drops a side to no units when 2+ of its men are out, the rule football
left on 10/4 and the NBA on 10/28. By the box that dog wins what its price says (453 of 1,171 against 454.6), and
when its three top ice-time men all played its last game it is 278 of 660 against 261.4 (+2.8%); the men who DO cost
a dog - a top ice-time skater, the top scorer - are already weighed (the 12/2 -1, the absence points on the read).
THE OPTION: weigh, never block, in hockey too (the NBA's 10/28 rule: the hold stays only for a side whose top
ice-time man / top scorer / #1 goalie is the one missing or questionable). What it buys: more hockey dogs reaching
the Dog / runner-up / floor checks on nights like today (three sides held). Why it is not wired: it is a hold (your
call), the study reads box scores where the hold reads the injury report, and it was not replayed on the board. The
new tag logs the hold's own sides at the 8 AM price - 60 of them settles it either way.

Still open from before: the glass's spread weight by the letter of its judge and the top-scorer term in the ½u stack
(12/11 - S2 above is new evidence for the second: the term's edge is in the half where the team lost without him),
the altitude over's size (11-11 at 22 of its 50), the 🔍 hoops gap play, the suspension hold's off switch, an NBA
second-night dog held for its report (12/1), a college football spread play off a win that didn't cover (12/4), the
audit's eight options, the Odds API key, and for the crypto side the paper engine's pulls that name no branch (12/10).

## 7. The CLAUDE.md bullet (WRITTEN OUT HERE, NOT ADDED - paste above "ONLY PRODUCTIVE STUDIES")

- 💯 THE SCORER LINE READS DIVISION I GAMES, 📒 A SPREAD TAG HAS TO BE CALLED FROM THE SPREAD PATH, AND 🏒 THE HOCKEY HOLD IS STUDIED (12/14 daily studies - no new weight, five tracker leads, three fixes that touch no pick; results/studies/daily_1214/README.md; tests test_daily_1214_* (three); breakdown VERSION 96): (1) A COLLEGE HOOPS SCORER LINE COUNTS THE TEAM'S LAST FIVE GAMES AGAINST D1 TEAMS (the 12/14 Charleston card: "Martin Kalu is putting up 20 a night lately" - 29 of his 99 points came in a 126-65 win over Voorhees; against D1 teams he was at 15 and another man led the team; sports_breakdown_v24.STAR_D1 / tune_ids / top_scorer(tune=)) - the last "lately" line that still counted a tune-up; the man must still have played the team's LAST game. A team's LAST 10 that is its whole season is never said next to the same record ("(8-2)" + "8 wins in the last 10" - L10_ONCE / l10_is_record). (2) SEVEN SPREAD TRACKER TAGS HAD NEVER LOGGED A ROW - the built weak-building rank weight's own judge among them - because the 12/4 / 12/5 / 12/6 tag functions were only called on the moneyline path (sports_leads.tags sends a spread side to spread_tags and returns); spread_tags calls them now (SPREAD_REACH) and their records start 12/14. A NEW TAG IS TESTED THROUGH sports_leads.tags, NEVER BY CALLING ITS OWN FUNCTION, and a judge that prints no rows a week after its weight went in is a bug to read that day. (3) 🏒 THE HOCKEY "2+ MEN OUT = NO UNITS" HOLD, NEVER STUDIED BEFORE (S1, the box 2021-26, the 8 AM price): the dog with 2+ everyday skaters who sat its last game won 453 of 1,171 where the price expected 454.6; with its three top ice-time men all in that game 278 of 660 against 261.4 (+2.8%), with one of them missing 175 of 511 against 193.2 (the built 12/2 -1). The hold keeps off a dog that is at its price - weighing instead of holding (the NBA's 10/28 rule) is THE OWNER'S OPTION, not wired; tracker tag "NHL dog the 2+ men out hold keeps off the board, its top ice-time men all played its last game (the hold's judge)" judges it at 60 (-5% or better = his call, -15% or worse = the hold stands, closed). (4) THE COLLEGE HOOPS TOP SCORER WHO SAT, BY WHAT HIS TEAM DID WITHOUT HIM (S2 - asked by the Charleston play, Belmont won at UAB without Jack Smiley): the spread side across covers +3.2% on 1,159 when his team LOST that game and -2.8% on 812 when it WON it (the base); the dog across +18.5% on 246 / -23.3% on 238 - under the day's bar (114 cells, |z| 3.5), so the built +0.03 stays on both halves and three tags judge it (the spread side across a win without him at 60, the two dogs at 40 each). (5) NAMED, NOT FIXED: a play the live watcher's run posts has no row in pick_check.json (that job does not ship the file - Arizona St 12/14, UC Davis 12/3); the fix needs a merge driver for the file and a live night.
