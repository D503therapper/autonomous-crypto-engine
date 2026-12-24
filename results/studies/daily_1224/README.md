# 12/24 daily studies

The daily routine - the board check (with the DRY RUN of tomorrow's first live night of the NBA second-night hold),
yesterday's picks, the lead tracker and the day's new reads - under the standing bar. Every open call is decided here
and wired; nothing in this file is a question.

**In one line:** **THE BOARD IS EMPTY BY THE RULES (Christmas Eve: two bowls and Texans @ Eagles, no unit play). ONE
FALSE ALARM FIXED (the "Monday/Thursday game has no pick yet" rule-check line fired every run of an empty Thursday -
words in the run log only). THE SECOND-NIGHT HOLD IS CLEAN FOR CHRISTMAS - NO TEAM IS ON A SECOND NIGHT, IT HOLDS
NOTHING. YESTERDAY 0-1, -0.5u (76ers +181 ½u, the NBA floor - by its rules). THE NBA FLOOR IS 6-13 AT 19 OF 20 AND ITS
JUDGE ACTS BY ITSELF ON THE 20TH. NOTHING ON THE TRACKER IS AT A STATED JUDGE. ONE READ (S1): THE NBA TEAM AFTER ITS
CHRISTMAS GAME IS AT ITS PRICE.** No posted pick, price or size changed. No new weight.

Test (one, in `sports_test.py`):
`test_daily_1224_board_check_an_empty_thursday_is_no_rule_break_and_the_nba_floors_judge_acts_at_its_20th`.

## 1. The board check (12/24)

Three games on the Pacific day: Wyoming @ Tulane and San Diego St @ UNLV (the bowls), Texans @ Eagles (Thursday NFL).
`slate_check.json`: 3 games / 3 looked at / no problems. `board.py 2026-12-24` -> `board_out.txt`; `board_dry.py` ->
`board_dry_out.txt`.

| what | check |
|---|---|
| picks.json for 12/24 | nothing - the board ran (model.json `board_ran` 16:00 UTC) and posted no play |
| the page | the empty-board note is up: "🚫 Today's board is empty so far. ... Every hour the engine runs the slate again - the second a play clears, it's on this board." - never "picks drop at 8 AM" |
| the early box | nothing open |
| the card audit | 0 cards, 0 problems |
| Texans @ Eagles (the Thursday-night rule) | the Texans are past -150; the Eagles (+272 at the board, +248 now) are a long home dog the night-pick rule does not take - not a real play (tier "lean") and there are no leans. No pick - by the rules |
| the bowls | both favorites under their price (UNLV past -150); San Diego St +170 a hair over its price on the weighed read (37.2% against 37.0%) with the raw own read 5 points under the market - no Dog; Wyoming / Tulane a pick'em with neither side over |

The re-build has no injury lists (the morning's report is not kept) - the live run's own word is in the run log:
"2026-12-24: nothing clears the value bar - no leans either" and "⭐ no best pick today".

### Bug - 🚫 "RULE CHECK: Monday/Thursday NFL game ... has no pick yet" fired every run (a false alarm)

The line dates from the days a Monday / Thursday game was owed a lean. Since 11/16 (no leans) a night game gets a pick
ONLY when it is a unit play - a night game with no pick breaks no rule, and the check printed its alarm on every run
of an empty Thursday (three times in today's log). A catch that fires every run is a bug. **Fixed:** the check is
quiet while `sports.LEANS_GONE` is on (`sports.rule_check`). Its result was never read by anything but the log - no
pick, price or size.

## 2. 🗓️ The second-night hold - DRY RUN for its first live night (12/25)

`board_dry.py` (the 12/25 slate at tomorrow's 8 AM board with today's files; then the 12/23 slate as the control,
its games put back to "not started" and the switch moved back).

* **Christmas (five games: Spurs @ Knicks, Heat @ Celtics, 76ers @ Lakers, Thunder @ Timberwolves, Nuggets @
  Warriors):** there was no NBA game on 12/24, so **no team is on a second night - the hold takes nothing off the
  rows, the memory stays empty.** Right.
* **The control (12/23, 15 games):** the Pistons +116, the Wizards +343 and the Raptors +190 (the three second-night
  dogs) come off the 8 AM rows with "🗓️ second night: ... waits for its report - not a board play until 12:00 PM PT (4
  hours before the tip)"; each is back on the rows 3h55 before ITS OWN tip and not 4h05 before, carrying its morning
  price; the three second-night FAVORITES (Thunder -140, Mavericks -279, Warriors -217) are never touched; nothing
  but an NBA moneyline dog on a second night is ever taken (asserts in the script).
* **The first real hold** is the first NBA dog on a second night after Christmas (12/26-12/27).

**The Christmas NBA floor, as the files stand** (`xmas_floor.py` -> `xmas_floor_out.txt`; no injury lists): no dog
clears the floor today - the Knicks, 76ers, Thunder and Warriors score under 0; the Heat +191 score +5.09 but the own
read fights the side, so it carries no named reason. The floor's 20th play may not come on Christmas.

**🌙 The night-before stack post** (`night_dry.py 2026-12-27` / `2026-12-28` -> `night_dry_1227_out.txt`,
`night_dry_1228_out.txt`): the only college hoops games on file after today are four non-D1 tune-ups on 12/27 with no
price (Cleary @ Duquesne, Missouri Bapt @ Saint Louis, Lady of the Lake @ Sam Houston, McDaniel @ George Mason).
Nothing posts, a second run adds nothing, no error. **It still has not run live** - the first real night is the
evening before the first priced D1 slate (12/28 or 12/29; not on file yet).

## 3. Yesterday (12/23): 0-1, -0.5u

`yday.py 2026-12-23` -> `yday_out.txt`; `yday_close_out.txt`.

| play | result | the close |
|---|---|---|
| 76ers +181 ½u (the 🏀 NBA floor, its 19th play; dog score +2.54) | LOST 124-97 to the Rockets - 27-20 after one, 65-47 at the half, outscored in each of the first three quarters | opened +164, posted +181, closed +205 - 2.8 points better than we paid |

**Was the pick right by its rules:** yes. The floor takes the best NBA dog by score at 0 or better, +100..+199, a
named reason, not fighting - the 76ers were the best of three (the 12/23 re-build: 76ers +2.54, Pacers +1.96,
Nuggets +1.89; the preview's Nuggets were third at the board). James, Embiid and Hukporti out on our side were in the
read (weighed, never a block). The pick audit: no flags; its one card-check catch is the bottom line fixed on 12/23.
**Why it lost:** a floor dog short its two top scorers against a top team - no wrong input; the price kept running
from it after the post.

**The NBA floor: 6-13 at 19 of 20** (`floor_live.py` -> `floor_live_out.txt`): at home 3-6, on the road 3-7; 10 of
the 19 closed SHORTER than we paid, 5 longer - it has been getting a fair number; the closes expected about 7.7 wins.
**The judge acts by itself on the 20th** (`sports.nba_floor_quit` in the board's own loop - checked in the script and
the test): a win is 7-13 = 35.0%, not under 35% - it stays; a loss is 6-14 - no more posts.

## 4. The tracker

`lead_tracker.py` -> `lead_tracker_out.txt`; `lt_crossed.py 2026-12-23` -> `lt_crossed_out.txt`; `lt_judges.sh` ->
`lt_judges_out.txt`.

**Nothing is at a stated judge.** Crossed a round mark, none its judge:

* the weak building's home side laying points 13-27 against the number at 40 (the fade's other bench - no judge of
  its own); the visitor getting the points 26-13 at 39 (its judge is 100: under 50% = off, 54%+ = the stack play's
  replay);
* the NBA dog on a 12+ game slate 37-45, +26.2% at 82 (the built +2, holding); its home half 9-27, the road half
  carries it live - the 10/28 big-slate study found no home / road split; a note for the Monday review, not
  re-studied;
* the college dog the engine has 10+ over the books 21-41 at 62 (judge 100); the first-half-line control 12-20 at 32
  (the pair's judge is 100); the top-25 road team's home side 12-13 at 25 and the NBA side that lost a rotation man
  12-13 at 25 (judges at 50).

## 5. The study - one

The well is dry (the 12/11-12/23 "not run" lists); a quiet holiday day. One read on a question the file never
answered, `s1_after_christmas.py` -> `s1_after_christmas_out.txt`. Every cell fixed before the run; 12 cells.

**(S1) 🎄 THE NBA TEAM IN ITS FIRST GAME AFTER PLAYING ON CHRISTMAS DAY - NOTHING.** Ten teams play the showcase,
then meet teams that had three days off. Our game files, ESPN's close at its own juice, the Christmases of 2018-25
(2016-17 carry no prices): 80 team-games.

| cell | wins against the close | ATS |
|---|---|---|
| every Christmas team, its next game | 48 of 80 against 48.9 (z -0.2) | 40-39 |
| against a team that did NOT play on Christmas | **37 of 58 against 38.3 (z -0.4)** | 29-28 |
| ... 2018-20 / 2021-25 | 12 of 18 against 12.2 / 25 of 40 against 26.0 | 9-8 / 20-20 |
| ... as the favorite / the dog | 32 of 48 against 34.3 / 5 of 10 against 4.0 | 23-24 / 6-4 |
| ... on the road / at home | 20 of 33 against 20.3 / 17 of 25 against 17.9 | 17-16 / 12-12 |
| ... won on Christmas / lost on Christmas | 18 of 30 against 20.3 / 19 of 28 against 18.0 | 13-17 / 16-11 |
| the same days, neither team played on Christmas | 136 of 272 against 136.0 | 135-135 |

A random same-size set from the same days as bad against the number 1,249 of 2,000; as far under its wins 694 of
2,000. No Christmas team's next game has been the very next day. **VERDICT: at its price - no weight, no tag** (about
8 games a year; a tracker tag would never reach a judge). Not to be re-studied.

**NOT RUN (checked first):** the Christmas games themselves and the single holidays (10/31 s6); the Christmas break
in hockey and college hoops (12/2); the bowls and the opt-outs (11/29, 12/16-12/17); the NFL's last weeks - the team
with nothing to play for and the final-week resting teams (11/4 s2), the clinched / eliminated team (10/31);
Thursday / short weeks (the 11/12 deep program B1); the league opener (11/14 - a watch); tip hours (12/9); schedule
density on both benches (10/30, 11/2, 11/13, 11/23); the NBA dog's price running from the open (the 12/22 audit);
the big slate's home / road split (10/28). COULD NOT BE RUN: a dog's own top scorers ruled out by the 8 AM report
against the morning price - the morning's injury report is not kept; the box-score version is the 12/2 "sat its last
game" weight.

## 6. Wired

| what | where | test |
|---|---|---|
| 🚫 an empty Monday / Thursday is no rule break - the "has no pick yet" rule-check line is quiet while there are no leans (the run log only) | `sports.rule_check` | `test_daily_1224_board_check_an_empty_thursday_is_no_rule_break_and_the_nba_floors_judge_acts_at_its_20th` |

No weight, read, gate, pick, price or size moved.

## 7. CLAUDE.md bullet to add (NOT added here - paste above "ONLY PRODUCTIVE STUDIES")

- 🚫 AN EMPTY NIGHT GAME IS NO RULE BREAK, AND 🎄 THE GAME AFTER CHRISTMAS IS AT ITS PRICE (12/24 daily studies; results/studies/daily_1224/README.md; test test_daily_1224_board_check_an_empty_thursday_is_no_rule_break_and_the_nba_floors_judge_acts_at_its_20th): (1) Christmas Eve's board was empty by the rules (two bowls, Texans @ Eagles - no unit play) and every run printed "RULE CHECK: Monday/Thursday NFL game ... has no pick yet" - a line from the days a night game was owed a lean. With no leans a Monday / Thursday game gets a pick only when it is a unit play; the check is quiet while sports.LEANS_GONE is on (sports.rule_check). The run log only. (2) THE NBA FLOOR'S JUDGE ACTS BY ITSELF: 6-13 at 19 of 20 (the closes expected about 7.7 wins; 10 of 19 closed shorter than we paid) - a win on the 20th is 7-13 = 35.0%, not under 35%, it stays; a loss is 6-14, no more posts (sports.nba_floor_quit). (3) 🗓️ THE SECOND-NIGHT HOLD dry-run clean for its first live night: no NBA team is on a second night on Christmas, it holds nothing; on the 12/23 slate it takes the three second-night dogs, gives each back inside four hours of its own tip at its morning price and never touches a favorite (results/studies/daily_1224/board_dry.py). (4) S1 - the NBA team in its first game after playing on Christmas Day: 37 of 58 against 38.3 at the close against a team that did not play on Christmas, ATS 29-28 (2018-25) - at its price, no weight, no tag, not re-studied.
