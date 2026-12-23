# 12/23 daily studies

The daily routine - the board check (with the DRY RUN of tonight's first 🌙 night-before stack post), yesterday's
picks, the lead tracker and the day's new reads - under the standing bar. From 12/23 every open call is decided here
and wired; nothing in this file is a question.

**In one line:** **ONE PLAY TODAY (76ers +181 ½u, the NBA floor) AND IT IS BY THE RULES; ONE CARD BUG FIXED AT THE ROOT
(the bottom line said "Rockets been squeaking by" off a line about OUR close wins - words only). TONIGHT'S NIGHT POST
WILL POST NOTHING - THERE IS NO COLLEGE HOOPS GAME ON 12/24 - AND THE DRY RUN ON A FULL SLATE (12/22) POSTS THE RIGHT
SIX, ONCE, AT THE RIGHT SIZES. YESTERDAY 7-2, +2.75u WITH THE EARLY BOX (the board 6-1, +2.39u). ONE TRACKER LEAD
CLOSED AT ITS JUDGE. THE AUDIT'S TWO RECORD LEADS ARE NOTHING ON THE SEASONS THE AUDIT NEVER SAW - THEY STAY ON THE
TRACKER, NEVER A WEIGHT OFF THE LIVE RECORD ALONE.** No posted pick, price or size changed. No new weight.

Tests (two, in `sports_test.py`):
`test_daily_1223_board_check_the_bottom_lines_reason_is_about_the_team_the_line_under_the_pick_is_about`,
`test_daily_1223_the_early_league_road_dog_is_closed_at_its_judge_and_the_two_record_leads_stay_tracker_only`.

## 1. The board check (12/23)

29 games on the Pacific day (15 NBA, 10 college hoops, 4 bowls; no hockey - the Christmas break).
`slate_check.json`: 29 games / 28 looked at / no problems (WVU Tech @ Marshall has no price). `board.py` ->
`board_out.txt`; `shown.py` -> `shown_out.txt`; `team_games.py` -> `team_games_out.txt`; `nba_floor.py` ->
`nba_floor_out.txt`.

**What posted (one play, 16:00 UTC):** **76ers +181 vs the Rockets, ½u - the 🏀 NBA floor** (dog score +2.54; the
pick check: 0.5u, every check passed; Action Network +183).

| rule | check |
|---|---|
| the NBA floor: the best NBA dog by score at 0 or better, +100..+199, a named reason, not fighting | +2.54, +181, "the NBA dog score backs it", not fighting - right |
| why not the Nuggets (the 13:38 UTC preview's play) | re-built at the 8 AM board (`nba_floor_out.txt`): three dogs clear the floor - **76ers +2.54**, Pacers +1.96, Nuggets +1.89 (now +139). The floor takes the best score - by the rule. Why the preview had the Nuggets cannot be read back (the morning's injury report is not kept; the prices also moved - the Nuggets +155 -> +145 at the board) |
| our own men out are WEIGHED, never a block (NBA_HURT_WEIGHED) | James, Embiid and Hukporti out on our side: the raw own read is 27.7% against a market 34.2% - the outs are in the read; the weighed read 33.9% |
| the ⭐ | none - the read (33.9%) is under what +181 needs; by the rules |
| size caps (the 12/22 audit) | ½u already; under +200 |
| one play a side, nothing in the early box | the early box is empty |
| no college hoops play | the stack pool is EMPTY on the ten games (no side at +0.05 - the dry run below agrees); no slot dog at a read of 4 |

**The card, line by line against the game files (`team_games_out.txt`):** 11-5 at home - right; won all 6 games
decided by 5 or less - right (114-109, 98-93, 109-104, 121-116, 132-129, 111-108); 6 of 10 as the underdog - right; the
Rockets on their 3rd road game in 6 days - right; the Raptors line (123-112 on 11/12, 108-106 on 12/20) - right; the
Rockets did not cover 6 of their last 10 - right. Our men who are out are in the 🚑 header and nowhere in the write-up.

### Bug - 🎬 THE BOTTOM LINE'S REASON WAS READ OFF THE EMOJI, NOT THE LINE (words only, fixed at the root)

The card's bottom line: **"76ers (+181). Rockets been squeaking by. Small edge, small bet - half a unit."** The
Rockets' last four wins were by 27, 11, 14 and 11 - false. The line under the pick was "🎬 In games decided by 5 or
less this year 76ers won all 6" - a line about OUR close wins. `sports_breakdown_v24.BOTTOM_WHY` picked the bottom
line's reason by the line's EMOJI alone, and two emojis carry lines about either team: 🎬 is how THEY win thin
("squeaking by"), how WE close the tight ones, or how THEY lose them; 🧹 is OUR comfortable wins or THEIR blowout
losses ("been getting run").

**The fix:** the reason reads which team the line is about (`bottom_whose`, switch `BOTTOM_WHOSE`): "76ers win the
close ones." / "Rockets keep losing the close ones." / "Rockets been squeaking by." (only under the thin-wins line);
"76ers been winning comfortable." / "Rockets been getting run." And the page's check re-reads a posted card's bottom
line against the line under the pick on every render (`bottom_fix` in `sports_card_check.check`), so today's card
now shows **"76ers (+181). 76ers win the close ones. Small edge, small bet - half a unit."** (`shown_out.txt`). The
pick, its price and its units are untouched.

## 2. 🌙 The night-before stack post - DRY RUN (first live night tonight)

`night_dry.py <game day> [force]` runs `sports_early.stack_night` offline at 8:23 PM PT the night before the game
day, on a temp early file, with the games of the game day put back to "not started"; `force` moves the switch date
back so a past slate can be run. Outputs: `night_dry_1224_out.txt`, `night_dry_1223_out.txt`, `night_dry_1222_out.txt`.

1. **Tonight for 12/24 - NOTHING POSTS, AND THAT IS RIGHT.** There is **no college hoops game on 12/24** (Christmas
   Eve; none on file through 12/28 - the game files hold about four days). The run builds 12 candidates, 0 college
   hoops spread sides, 0 rows, no error; a second run the same night adds nothing. **The first real night post is the
   evening before college hoops comes back** - the watch list in STATUS.md moves to that night.
2. **The 12/23 slate (today's ten games), as of last night - nothing posts:** 18 spread sides, none passes the stack
   play's own check. The same answer the 8 AM board gave. No doubling to test.
3. **The 12/22 slate (87 games - a full night), the switch moved back:** the pool is the same 11 sides the 8 AM board
   saw. **Six rows post: Buffalo +6.5 1u (three weights, `stack_1u`), Miami OH -4.5, Louisiana +27.5, Northeastern
   +16.5, Norfolk St +6.5, ETSU -1.5 at ½u - the same six the 8 AM board posted**, each stamped with its place in the
   night (`nth` 1-6), its stack, its weights, its why line and up to four facts. Checked in the script (asserts): no
   row on a team that played the night before, the size is ½u or 1u and 1u only with the stamp, no game twice, **a
   second run the same night adds 0**, **the 8 AM board's stack plays with the night rows' games taken never include
   one of them** (it lists only Clemson, Brown, Liberty, Hawai'i, Missouri), and the 8 AM stamp lands on all six
   ("+0 pts" - the files hold one number a game, so the dry run cannot show a move). The early box row reads
   "Buffalo +6.5 -106 · vs Rhode Island · NCAAB · the why line · the facts · Tomorrow · game starts at 3 PM PT ·
   📈 Got it at +6.5 (-106)"; on game day it sits in 🎯 WE GOT IN EARLY with "+6.5 (-106) ➜ +6.5". The units line is
   the page's (`show_units` from the dashboard) - the dry run calls the box without it.
   *Not the board's:* Clemson -14.5 (three weights) is not posted in the dry run - the board's hold memory still has
   Clemson from that morning's injury hold, and the night post reads it ("never on a held side's first clean read").
   It leaves without a log line; on the first real night a pool side missing with no "waits for 8 AM" / "held by the
   pick check" line is this.
4. **The other 12/24 switches** - no NBA game on 12/24, five on 12/25, none of them a second night. Dry-run on
   TODAY's slate with the date moved back (`nba_floor_out.txt`): the second-night hold takes the Pistons +114, the
   Wizards +270 and the Raptors +217 off the 8 AM rows ("🗓️ second night: ... waits for its report - not a board play
   until 12:00 PM PT"), gives all three back inside four hours of the tip carrying their morning price - as built.
   The re-listed-game hold and the ⭐ at a ½u Dog's own size did not come up on any slate on file.

## 3. Yesterday (12/22): 7-2, +2.75u (the board 6-1, +2.39u; the early box 1-1, +0.36u)

`yday.py` / `yday_box.py` -> `yday_out.txt`.

| play | result | the close |
|---|---|---|
| Portland +104 1u (the hoops dog slot, a read of 4 - the glass) | WON 83-75 at Long Beach St - 28-21 at the half; the glass 33-22, 13 of 25 from three | +100 - beat it by a point |
| Buffalo +6.5 (-109) **1u** (the stack on three weights - the first 1u stack play) | LOST 67-59 in OVERTIME at Rhode Island - 53-53 after regulation (the +6.5 was 6.5 clear), outscored 14-6 in the extra five; 5 of 24 from three | +6.5 (-113) - the same number |
| Miami OH -4.5 (-102) ½u | WON 70-61 - down 32-28 at the half, 42-29 after it | the same |
| Louisiana +27.5 (-112) ½u | WON - lost 83-66 at LSU, covered by 10.5; 38-38 at the half | the same |
| Northeastern +16.5 (-105) ½u | WON - lost 73-57 at California, covered by HALF A POINT | the same |
| Norfolk St +6.5 (-105) ½u | WON - lost 77-73 at Drexel, covered by 2.5 | +7.5 - the close was a point better |
| ETSU -1.5 (-108) ½u | WON 86-84 over Furman - covered by HALF A POINT | the same |
| early box: Over 148.5 (-116) 1u, the ⛰️ altitude over (North Dakota @ Colorado) | WON 106-58 (164) | 150.5 - beat it by 2 |
| early box: Toledo +235 ½u (an exam-scan early play posted 12/14, before the 12/23 pause) | LOST 21-13 to GA Southern in the bowl - QB John Alan Richter ruled out 12/21 (the card's ⚠️ alert said so) | +380 - 8.6 points worse than we paid |

Pick audit: no flags. **Why:** the stack went 5-1 and two of the five covers were by half a point - a good day, not
a new edge; the one loser was the 1u play, lost in overtime after covering through regulation - no wrong input
(Rhode Island's top scorer did sit their last game). Toledo is the bowl sit-out the 12/17 study described, on the
side we held, eight days after the post - the exam scan is paused from 12/23 (the audit), nothing more to wire.
**The spread stack live as plays: 28-19 (59.6%), +2.84u; the 1u stack play 0-1; the altitude over 15-12.**

**A correction to the 12/21 line:** it said "no early play graded" - the 🏀 main-guys-sit over (Bucks @ Spurs over
223.5, ½u, posted 2:15 PM PT on 12/21) LOST 118-103 (221) that night. 12/21 with the early box: 3-2, -1.18u.

## 4. The tracker

`lead_tracker.py` -> `lead_tracker_out.txt`; `lt_crossed.py 2026-12-22` -> `lt_crossed_out.txt`; `lt_judges.sh` ->
`lt_judges_out.txt`.

* **AT ITS JUDGE - CLOSED: "college hoops road dog in a league game before Jan 1" (the 12/5 lead; judge at 40: +10%
  or better = the five checks).** The first 40 graded: **13-27, -19.7%** (the prices expected 14.9 wins). Not +10%:
  the lead is closed, never a weight, and stops logging from the 12/24 games
  (`sports_leads.NCAAB_LEAGUE_ROAD_DOG_DEAD_FROM`). Its twin (the home spread side in the same games, judge at 60) is
  26-24 at 50 and runs on.
* **The NBA floor: 6-12 at 18 of 20.** Tonight's 76ers are the 19th. Its judge acts by itself at 20 (under 35% won =
  no more posts): a loss tonight makes it 6-13, and then the 20th decides it (7-13 = 35.0% stays, 6-14 = off).
* Crossed a round mark, none its judge: the hockey dog the money left 33-70 at 103 (the fade holds, -18.1%); the
  hot-ATS spread side 65-62 at 127 and the top-scorer-sat spread side 52-54 at 106 (the faded sides near a coin - the
  stack that reads them is 42-25); the stack itself 42-25 at 67 of 100; the NBA dog whose favorite has a soft next
  game 30-45, +13.0% at 75 (a fade that is not fading - no stated judge; the Monday review's); the college dog with
  2+ bad facts 18-42 at 60; the college dog off a win over a winning team 14-36 at 50; the NBA top-minutes-man-sat
  dog 13-27, -5.0% at 40 of 60.

## 5. The studies - two, both on seasons the 12/22 audit never saw

The well is dry (the 12/11-12/22 "not run" lists); two honest reads beat ten repeats. Both are the audit's own
leads, which it read on three replay seasons (2023-26) and called "one of ~1,380 cells". What is new is the data:
nflverse's public schedule file (closing moneylines 2006-26; a plain download to `~/.cache/d503_daily1223/games.csv`,
never the paid history) and the game files' 2018-22 seasons. `s1_top_team.py` -> `s1_top_team_out.txt`. Every cell
fixed before the run; about 60 cells read.

**(S1) THE NFL DOG FACING A 65%+ TEAM, BOTH 5+ GAMES IN - NOTHING ON 17 UNSEEN SEASONS.**

| seasons | the cell | every other dog |
|---|---|---|
| 2006-22 (unseen) | **280 of 837 against 281.2 (z -0.1), -4.5%** | 575 of 1,549 against 566.3 |
| 2006-14 / 2015-22 | 145 of 412 against 140.3 / 135 of 425 against 140.9 | |
| at home / on the road | 140 of 406 against 140.1 / 140 of 422 against 138.4 | |
| 2023-26 (the audit's) | 60 of 222 against 75.8 (z -2.3), 4 of 4 seasons under | 126 of 350 against 127.2 |

A random same-size set of dogs as far under its wins on the unseen seasons: 728 of 2,000. The price halves point
opposite ways (+100..+199 184 of 430 against 170.2; +200..+350 96 of 407 against 111.0) - noise, and the long half is
already ½u (the audit's cap).

**(S2) A DOG UNDER 40% FACING A 65%+ TEAM, BOTH 10+ GAMES IN - NOTHING, AND THE NBA RUNS THE OTHER WAY.**

| league | unseen seasons | the audit's 2023-26 |
|---|---|---|
| NFL (2006-22) | 31 of 124 against 36.8 (z -1.2) | 6 of 24 against 7.2 |
| NBA (2018-22) | **56 of 166 against 50.4 (z +1.0)** | 32 of 130 against 38.0 |
| college hoops (2018-22) | 89 of 336 against 103.0 (z -1.7) - every other dog there ran -8.0% too; a random set as bad 290 of 2,000 | 60 of 198 against 60.9 |
| college football (2018-22) | 4 of 12 against 3.2 | 3 of 22 against 6.8 |
| the four together, unseen | **180 of 638 against 193.4 (z -1.2)** | |
| hockey (left out by the audit) | 72 of 199 against 63.6 | 41 of 100 against 34.1 |

**VERDICT (decided here):** no weight, no size, no gate. **The two leads STAY ON THE TRACKER** - the owner's 10/1
rule: older seasons are a tiebreaker, never a reason to kill a lead by themselves, the last three seasons are the
ones that count - **and the tiebreak is recorded against them**: at their judges (30 / 60 graded) a losing live
record sends them to the five checks, where check (3) reads these tables; neither is ever a weight off the live
record alone. `sports_leads.RECORD_LEADS_OFF_FROM` is the switch (None - not set). Not re-studied without new seasons.

**NOT RUN (checked first):** the uncapped hockey stack as a tie-break (the audit's third lead) - the only rows that
hold it are the 2023-26 replay rows the weights were fit on; no earlier replay exists on this machine and building
one is the Monday review's rig job; it is judged by its two tracker tags at 40. Dropped as answered before: the
Christmas break (12/2, 10/31), the bowls (11/29, 12/17), the NBA floor's second dog (10/29), the second night (12/1,
12/15, 12/23), the preview against the post (cannot be read), closers / close games (11/20), the holidays as single
days (10/31), NFL late-season records (12/2 S7), the day of the week.

## 6. Wired

| what | where | test |
|---|---|---|
| 🎬 the bottom line's reason is about the team the line under the pick is about; the page's check fixes a posted card's bottom line (words only) | `sports_breakdown_v24.BOTTOM_WHOSE / bottom_whose / bottom_fix`, `sports_card_check.check` | `..._the_bottom_lines_reason_is_about_the_team_...` |
| ⚖️ the early-league road dog lead closed at its judge (13-27 at 40) - stops logging from the 12/24 games | `sports_leads.NCAAB_LEAGUE_ROAD_DOG_DEAD_FROM` | `..._the_early_league_road_dog_is_closed_at_its_judge_...` |
| the two record leads stay tracker-only with the older seasons' verdict written beside them and a switch | `sports_leads.RECORD_LEADS_OFF_FROM` (None) | the same test |

No weight, read, gate, pick, price or size moved.

## 7. CLAUDE.md bullet to add (NOT added here - paste above "ONLY PRODUCTIVE STUDIES")

- 🎬 THE BOTTOM LINE'S REASON IS ABOUT THE TEAM THE LINE UNDER THE PICK IS ABOUT, AND ⚖️ A LEAD CLOSES AT ITS JUDGE (12/23 daily studies; results/studies/daily_1223/README.md; tests test_daily_1223_* (two)): (1) the 76ers +181 ½u NBA floor card said "Rockets been squeaking by." under a line about OUR close wins ("76ers won all 6 decided by 5 or less") - the Rockets' last four wins were by 27, 11, 14 and 11. The bottom line's reason was read off the line's EMOJI, and 🎬 / 🧹 carry lines about either team; it now reads which team the line is about (sports_breakdown_v24.BOTTOM_WHOSE / bottom_whose - "76ers win the close ones.", "Rockets keep losing the close ones.", "Rockets been squeaking by." only under the thin-wins line; "been winning comfortable." / "been getting run.") and the page's check puts a posted card's bottom line right on every render (bottom_fix in sports_card_check.check). Words only. (2) The 12/5 lead "college hoops road dog in a league game before Jan 1" reached its judge (at 40: +10% or better = the five checks) at 13-27, -19.7% - closed, never a weight, it stops logging from the 12/24 games (sports_leads.NCAAB_LEAGUE_ROAD_DOG_DEAD_FROM). (3) The 12/22 audit's two record leads on the seasons it never saw (S1 / S2 - nflverse's closes 2006-22, the game files 2018-22): the NFL dog facing a 65%+ team 280 of 837 against 281.2, the dog under 40% facing a 65%+ team 180 of 638 against 193.4 across four leagues (the NBA the other way) - nothing; they STAY tracker leads (older seasons are a tiebreaker, never a kill) and are never a weight off the live record alone (sports_leads.RECORD_LEADS_OFF_FROM, None). (4) 🌙 THE NIGHT-BEFORE STACK POST HAS NOT RUN LIVE YET: no college hoops game on 12/24; the dry run (results/studies/daily_1223/night_dry.py) posts the 8 AM board's own six on the 12/22 slate, once, at the right sizes, never doubled - the first real night is the evening before college hoops comes back.
