# 12/10 daily studies

The owner's daily routine - the board check, yesterday's picks, the lead tracker and the day's NEW reads - run under
the bar the 12/6 skeptic's audit asks for (`results/studies/skeptic_1206/README.md`): a new weight only if it survives
counted against EVERYTHING read today, plus both halves and the five checks.

**In one line:** **NO NEW WEIGHT, NO NEW LEAD; ONE BUILT WEIGHT COMES OFF AT ITS OWN JUDGE.** The board's four ½u plays
are inside every sizing and price rule and every card line is true. **THE REAL FIND IS IN THE GRADING AGAIN: the
watcher's pull downloads the whole repository at the start of every job** - 353 to 376 seconds measured against its
own 60-second limit - which is why the night of 12/9 printed "SHIP FAILED" five times and BYU's grade took a quarter
of an hour to reach the page. The same pull naming its branch takes 8 seconds. Fixed, tested. Yesterday went **0-3,
-1.5u**. **No posted pick, price or size changed. No standing rule changed.**

Tests: `test_daily_1210_*` (four) in `sports_test.py`.

## 1. The board check (12/10)

44 games on the Pacific day: 13 NBA, 11 hockey, 19 college hoops, the Thursday NFL game.

| pick | size | check |
|---|---|---|
| ⭐ Penguins +154 at the Panthers (the hockey Dog of the Day: dog score 6.35 against the gate of 6; the own read 45.2% is over the no-vig market's 37.8% - hockey's rule) | ½u | past +150 a hockey Dog is ½u (the 10/30 price split) - +154 is 4 cents past the line; not a max play (the Panthers did not play last night); the ⭐ on a ½u play on a day with nothing bigger is the 11/22 rule - a label, no lift; Action Network +154; the Panthers are the held side (Eller, Hathaway out), not ours |
| Mammoth -142 vs the Blues (a favorite value play; Lock-grade on a thin edge is never the Lock - the log says so) | ½u | inside -150; hockey's weighed read 60.7% against the 58.7% the price needs - 2 points, over the 1-point floor; opened -125; Action Network -145 |
| Vermont +4.5 (-106) at Merrimack (the spread stack: +0.05 = across the hot-ATS side 0.03 + the glass 0.02) | ½u | the stack is +0.05 on the dot; -106 is inside -127; Action Network +4.5 (-105); the number is +5.5 now - a point against us |
| Fordham -13.5 (-102) vs Bryant (the spread stack: the same two weights) | ½u | +0.05; two stack plays, the cap is 3; **the second source has -12.5 (-118)** - the same bet at a different number / juice pair (our book has the other side at -119), flagged loud in the log, the pick check and the health line, never a hold (the rule) |

One pick a game, nothing past -150 / +350, units on every pick, no puck line, no lean. No Lock (the Mammoth are a
thin edge). No open early play. `slate_check.json`: 44 games / 39 looked at / no problems. `pick_check.json`: four
passes, one warn (Fordham's second price). The card audit: 4 cards, 29 lines, nothing false / outdated / senseless,
quality 100, all four say why - and one SHORT card (Vermont).

**Every card line was read against the game files** (`card_facts.py`, `nhl_facts.py`) - **all true:**

- **Penguins:** the 4-0 over the Panthers at home on 10/22; the Panthers' two home losses by three (4-1 Wild, 5-2
  Oilers); 294 shots to 258 over the last 10; the last three on the road (a loss at the Stars, 6-3 at the Sabres,
  3-2 at the Blues); 5-3 over the Blackhawks; the first period 13-9 over the last 10; two straight wins.
- **Mammoth:** 28.9 shots a night to 25.8 allowed (+3), the Blues 26.1 to 30.0 (-4); the Blues' 6-1 and 5-2 road
  losses; the power play 28 for 100, the Blues' kill 18 against in 81; the common opponent inside 45 days (4-3 over
  the Penguins, the Blues' 3-2 loss to them); 5-8 on the road; 8-5 at home; 8 losses in 12 as the longer price.
- **Vermont:** Merrimack 6 of 10 against the spread; Merrimack out-rebounded by 12 a game against D1 teams (274 to
  390 over 10), Vermont +2 (381 to 361 over 11); 69 a game against 63.
- **Fordham:** +6 on the glass against D1 teams, Bryant -4 without the Kentucky game (310 to 342 over 9); Bryant 6 of
  10 against the spread; five straight, 10-2, 7-0 at home; the 89-88 over FDU; Bryant's 75-42 at Kentucky.

**THE VERMONT CARD IS SHORT BECAUSE THE FILES HOLD NOTHING MORE FOR THAT SIDE - the refill missed nothing**
(`vermont_card.py` writes the card again offline with every pool traced; `vermont_more.py` -> `vermont_more_out.txt`
is every fact it did not say and the rule that kept it off). Vermont are 3-9, on six straight losses, 0-7 as the
longer price, 2 covers in their last 8, 0-5 in games inside five points, no man at 14 a night, and they lost to this
same Merrimack team 75-57 on a neutral floor two weeks ago. The matchup pool, the deep refill and the first refill
each offered nothing; the sell writer gave the two lines on the card. The facts about MERRIMACK that could have
argued for us are all kept off by standing rules, rightly: its 1-2 home record and its losses as the favorite came
against UMass Lowell (rated 1456) and Boston U (1499) - Vermont are rated 1349, so every one of Merrimack's losses
this year was to a team rated above us (the Oakland class, 11/15 - 12/5); as the favorite Merrimack are 3-2 (the
pool asks for a favorite that loses 45%+ on 4+ games with 3+ losses). **Nothing to fix. Said plainly: this is a
play the stack makes on a side with little going for it but the two weights** - the hot-ATS side across and the
glass. The audit already names the card as short with that reason, every hour.

**A 13-GAME NBA NIGHT AND NO NBA PLAY - AND THE LOG DID NOT SAY WHY (fixed: `sports.NBA_FLOOR_SAYS`; test
`test_daily_1210_board_check_an_nba_night_with_no_nba_play_says_why_in_the_run_log`).** Six NBA dogs sat inside the
NBA floor's +100..+199 band at the 8:00 board (`nba_8am.py` -> `nba_8am_out.txt`: the Hornets +165, the Wizards
+164, the Pistons +164, the Cavaliers +106, the Trail Blazers +101, the Suns +136). The floor takes the best of them
at a dog score of 0 or better. The run log names every hockey side the injury rule held and says not one word about
an NBA dog. The board cannot be built again to ask: the morning's injury report is not kept, and a dry run without
it (`tools/board_preview.py`) scores the Trail Blazers +2.2 - with two of their men counted out that morning the
real score was likely lower, but that is a guess, and the engine should not leave it to one. From the next
board, when the NBA floor has room and posts nothing the log names every NBA dog and the first rule that kept it off
(the shape of it: "🏀 NBA floor: no play - <team> +101: dog score -1.3 (the floor needs 0 or better); ..."). A log line only -
no pick, price, size or rule moves. No NFL pick on the Thursday game (Vikings -233): with leans gone a night game
gets a pick only when it is a unit play - the log says so.

## 2. The grading - what the night of 12/9 really was

**The night in the watcher's own job logs** (`fetch_watch_logs.sh`, `watch_log.py` -> `watch_log_out.txt`; nine jobs,
01:00-07:00 UTC):

| | |
|---|---|
| E Michigan: the watcher sees the final | 01:50:32 |
| ... settles it | 01:50:41 |
| ... on main | **01:50:56** (24 seconds) |
| Maryland: settled | 04:09:10 |
| ... on main | **04:09:20** (10 seconds) |
| BYU: settled by the watcher | 05:13:18 |
| ... "SHIP FAILED: 4 pushes were refused" | 05:19:24 |
| ... on main | **05:28:02 - from the hourly run**, 15 minutes after the watcher had it; the watcher's own commit landed at 05:44 |
| "SHIP FAILED" lines all night | **5** (02:07, 03:38, 04:23, 05:19, 05:31) |
| "the checkout was stuck on N unmerged files ... main's copy taken" | 12 - yesterday's fix healed it every time, never frozen |
| the watchdog restarting a hung check | 13 |
| graders started / picks settled | 62 / 6 (E Michigan and Maryland each settled a SECOND time by the next job) |

Two grades were on the page inside half a minute. The third waited a quarter of an hour.

**What the five failures have in common: every one is at the top of a job** - 7 to 10 minutes after its watch started (01:58, 03:28, 04:16, 05:23; the 05:19 one is in the job
that started at 05:01 and whose first grader ran nine minutes and was killed); a job starts 30-45 minutes after it was queued, on the commit it was queued at. And the four refused pushes were not
"3 seconds apart" - BYU settled at 05:13:18 and the fourth refusal printed at 05:19:24: **about 90 seconds a try.**
A pull that runs to the 60-second limit every git call has here, then a push refused "fetch first".

**THE ROOT (`shallow_pull_time.sh` -> `shallow_pull_time_out.txt`, measured on throwaway clones):** the job's
checkout is a depth-1 clone (actions/checkout). The watcher's pull named no branch - `git pull --rebase --autostash
-X theirs` - so git fetched EVERY branch of the repository (there are 30) and on a depth-1 checkout each comes down
with its whole history:

| the pull | 40 commits behind | 4 commits behind |
|---|---|---|
| as it was (no branch named) | **376 seconds**, 2.6 GB | **353 seconds**, 2.6 GB |
| naming its branch (`origin main`) | **8 seconds**, 1 branch | - |

So the first pull of every job is a six-minute download killed at one minute. Until it gets through, the new watch
is grading the copy it was born with - that is why E Michigan (on main at 01:50) was "settled" again at 02:02 by the
next job, and Maryland (04:09) again at 04:18 - and every push it makes is refused because its checkout is behind
main. It also fits the watchdog: a hung check restarts the watch at the top of most jobs. The hourly job never had
this - its pull has always named its branch.

**How long each watch went before a pull got through** (the first "the checkout was stuck ... main's copy taken"
line of a job is printed right after a pull that rebased - the first sign of one): the watch that started 01:08 -
01:33; 01:58 - 02:18; 02:43 - 02:55; 03:28 - 03:46; 04:16 - 04:36; 05:23 - 05:44; 05:49 - 06:28; 06:34 - 06:58.
**12 to 39 minutes into a 45-minute job.** For that stretch the watcher sees none of what the hourly run posts or
grades, and nothing it grades can reach main. A final that falls late in a job is on the page in seconds (E Michigan
42 minutes in, Maryland 40); one that falls early waits (BYU, 12 minutes into its job).

It is not the whole of yesterday's story (the frozen checkout was real and its fix fired 12 times last night), and
this morning's change (8 tries with a growing wait) could not have helped: 8 tries at 90 seconds is 12 minutes, past
the 8-minute limit the watch gives a grader.

**THE FIXES:**

- **`sports_live.PULL_ONE_BRANCH`** (False = as before; `pull_args()`): the watcher's pull names the branch its
  checkout is on. On no branch it pulls as before - never a guess. Test
  `test_daily_1210_the_watchers_pull_names_its_branch_and_never_fetches_every_branch_of_the_repository` (a throwaway
  origin with a second branch: the old pull drags it in, the new one brings main alone and still rebases the
  watcher's own commit and pushes it).
- **`sports_live.SHIP_LEFT`** (`_unpushed()`): a grade whose push was refused leaves its commit on the checkout. The
  next pass had nothing new staged and returned without a push, so the grade waited for the next pass that happened
  to change a file (BYU: 05:19 -> 05:44, riding with "results 05:35"). Now a pass with nothing to commit still pushes
  what an earlier refusal left, and says so.
- **`sports_live.SHIP_MAX_S` = 300**: the ship stops trying after five minutes - inside the grader's limit, so a
  grader is never killed in the middle of a pull - and the failure line says how long the tries took ("4 pushes were
  refused in 360s") beside what the pull said (this morning's addition). Test
  `test_daily_1210_a_grade_a_refused_push_left_behind_is_pushed_by_the_next_pass_and_the_ship_stops_inside_the_graders_limit`.
  This morning's `SHIP_TRIES = 8` and its test are untouched.

**WATCH TONIGHT'S JOB LOG** (`bash results/studies/daily_1210/fetch_watch_logs.sh <dir>` with the dates moved): no
"SHIP FAILED" in a job's first minutes, no pick settled twice, and fewer watchdog restarts at the top of a job. The
measurement was made on this machine, not on the runner - the size of the download is the repository's, the seconds
are this network's. Not observed: how the download finally completes inside a job after pulls killed at the limit
(most likely the fetch helper outlives the killed pull and finishes the download in the background); the job logs do
not print a timed-out pull - the new failure line does ("the pull said: timeout").

**SAID, NOT CHANGED:** `run_live.py` (the crypto paper engine, line 878) and `paper-trade.yml` pull the same way, with
no branch named - the same six-minute download is possible at the top of each of their jobs. Main takes a "dashboard
refresh" commit every minute, all night; every other job's push races it.

## 3. Yesterday's picks (12/9) - 0-3, -1.5u

| pick | result | why | the close |
|---|---|---|---|
| E Michigan +130 ½u (the hoops dog slot, a road dog at a read of 3) | LOST 80-67 at Toledo | the reason held - E Michigan won the glass 28-26 - and it did not matter: Toledo hit 11 of 23 threes, E Michigan gave it away 15 times to 10 and were down 44-32 at the half | closed +134 - 0.7 points worse |
| Maryland +4.5 (-110) ½u (the stack) | LOST 76-66 to Michigan St | Maryland made 19 of 49 shots and missed 13 free throws (23 of 36); they won the boards 36-32 with 12 on the offensive glass; down 5 at the half, lost the second half by 5 | closed +3.5 - a point better |
| BYU -5.5 (-108) ½u (the stack) | LOST 95-82 to Utah State, outright at -194 | Utah State shot 39 of 60, scored 56 in the paint and 55 in the second half (40-40 at the half); BYU were 12 of 37 from three. The stack's read was that teams' cold shooting against Utah State would even out - BYU shot 32% from deep | closed -4.5 - a point worse |

Beat the close on 1 of 3, worse on 2. No pick flag in the audit. Nothing false in any read; the "top-25 team on the
road in Nov-Dec" weight went 0-2 on the night (Michigan St and Utah State both covered). **The spread stack went 0-2
and is 11-8 live (57.9% covered, +1.03u on 9.5u)** - its judge reads at 100 graded, off under 52.4%; 19 bets say
nothing either way.

## 4. The lead tracker - one built weight at its judge, taken off

`lt_crossed.py 2026-12-09` (what crossed a round mark since yesterday), `lt_judges.sh` -> `lt_judges_out.txt` (every
built weight past a stated "judge at 50", read AT its judge size with the 12/5 reader).

**⚖️ THE NON-LEAGUE ROAD FAVORITE'S SPREAD-RANK WEIGHT IS OFF FROM THE 12/11 GAMES (`sports.NCAAB_NONLEAGUE_OFF_FROM`,
None = as built; test `test_daily_1210_the_non_league_road_favorites_rank_weight_comes_off_at_its_judge_from_the_12_11_games`).**
Built 11/12 (a college hoops team laying points on the road outside its league in Nov-Dec: -0.03 on the spread
rank, the home dog across +0.02), with its judge written beside its tag: "Judge at 50: covering 50%+ = the weight
comes off." The tag passed 50 unread and reached 150 yesterday:

| | the faded road favorite | the home dog across |
|---|---|---|
| the first 50 graded | **29-21 covered (58.0%)** | 22-28 (44.0%) |
| all, to 12/9 | 77-73 (51.3%) on 150 | 75-74 (50.3%) on 149 |
| November / December | 48-44 / 29-29 | 46-47 / 29-27 |

The faded side is not failing its number live - at its judge size or since. For a game on / after the 12/11 Pacific
day the -0.03 / +0.02 and the home dog's reason line are off; the stamps and both tags keep logging. It was a
spread-RANK weight only - never in the ½u stack, never on a unit play - so no play changes. Back on = the five
checks on new games. (The 12/4 rule: a tag that is a built weight's judge is read the day it reaches its size - this
one was missed because it crossed 50 in November, before that rule.)

**Read at their judge and left alone:** the small favorite away from home in Nov-Dec (the faded favorites won 23 of
the first 50, 134-115 on 249 - under the 55% that takes it off); the slight favorite the efficiency read is 3+ under
(25-25 at 50, -7.4%; 70-79, -13.9% on 149 - the fade is working); the NBA early spread favorite was judged and taken
off on 11/13; the college football scoreboard-over-yards weight was read 12/5 (stays).

**Crossed a round mark, no rule attached:** "college hoops spread dog getting 25+ (fade)" 53-48 at 101 (a lead; a
coin); "hoops fav wins inside" 95-56 at 151; "college hoops fav -101..-200 out-rebounded by 6+ (fade)" 30-31, -12.7%
at 61 (the way its study says). Highlights, not acted on: money 10+ over tickets -4.1% on 734; reverse line move
-1.7% on 445; 70%+ of tickets -3.7% on 394; the hockey dog against a slumping goalie 19-41 at 60; the dog losing the
turnover matchup 24-70, -25.0% at 94; the tune-up spread side 62-43 at 105 (judged 12/8, stays); the paint dog 7-5 /
the dog facing one 4-11; the hockey dog against a backup 4-12; the road giveaway dog 2-7.

## 5. The day's reads (35 cells - the family bar is |z| 3.19; the best cell is 2.40 on 20 plays)

The well of conventional questions is dry (12/8, 12/9). Both reads come off today's own board and use data no
earlier study could see - the cards and the named reasons stored on the posted legs (`s_today.py`; wins against the
no-vig close, a spread side a coin).

- **S1 - THE SHORT CARD IS NOT A WORSE BET** (`s1_the_short_card_out.txt`). Today's Vermont card has 2 fact lines.
  Every graded single-leg board unit play by the fact lines on its stored card: under the floor (5 or fewer) 41-46
  against 37.1 expected, +17.4u on 82u, flat +11.0%; at the floor (6+) 64-52 against 53.6, +15.0u on 106u, flat
  +12.5%; 3 lines or fewer 13-8 against 9.1. On the sell writer's cards (11/22 on): short 8-5 against 5.5, full 31-24
  against 25.4. No cell past |z| 2. **A short card is a card problem, not a pick problem** - nothing argues for
  holding a play because its card is thin.
- **S2 - THE PLAY THAT STANDS ON THE LINE MOVE ALONE HAS NOT BEEN A WORSE BET**
  (`s2_the_play_that_stands_on_the_line_move_alone_out.txt`). Today's two hockey legs carry one named reason each:
  "sharp money moving this way" (the price has come 8+ points of win chance from the open). A move is already the
  price, so a play whose only named reason is the move stands on its score alone. The record: the move the ONLY
  reason 14-6 against 8.8 expected (z +2.40, +7.7u on 18u; hockey 11-4 against 7.0); the move beside another reason
  33-27 against 27.5; named reasons and no move 56-57 against 50.3; **no named reason on the leg 2-8 against 4.1**
  (ten old legs, all before 11/10 - the rule that asks for a reason came after them). 20 plays, under the bar of
  3.19, and the close did not see it (7 beat / 10 same / 3 worse). **Nothing to change, no tag** - the reason is
  already on every leg, so the record keeps itself; read again at 50.

## 6. What is wired

| | switch | what it does |
|---|---|---|
| the watcher's pull names its branch | `sports_live.PULL_ONE_BRANCH` | the first pull of a job is seconds, not a six-minute download killed at one |
| a refused grade is pushed by the next pass | `sports_live.SHIP_LEFT` | a pass with nothing new still pushes a commit an earlier refusal left |
| the ship stops inside the grader's limit | `sports_live.SHIP_MAX_S` 300 | never a grader killed mid-pull; the failure line says the seconds |
| ⚖️ the non-league road favorite's rank weight is off | `sports.NCAAB_NONLEAGUE_OFF_FROM` "2026-12-11" | its own judge; a spread-rank weight - no play changes |
| an NBA night with no NBA play says why | `sports.NBA_FLOOR_SAYS` | a run-log line; nothing else |

**No new weight. No new lead. No pick, price, size or standing rule changed.**

## 7. The owner's calls (not wired)

None new. Still open: the altitude over's size (9-11 at 1u, 20 of its 50), the 🔍 hoops gap play (0-2), the
suspension hold's off switch, an NBA second-night dog held for its report (12/1), a college football spread play off
a win that didn't cover (12/4), the audit's eight options, the Odds API key (still 401 on every run - Bovada is
covering tennis). **One for the crypto side:** the paper engine's pulls name no branch either (section 2).

## 8. The CLAUDE.md bullet (WRITTEN OUT HERE, NOT ADDED - paste above "ONLY PRODUCTIVE STUDIES")

- 🏁 A PULL NAMES ITS BRANCH, AND ⚖️ THE NON-LEAGUE ROAD FAVORITE'S RANK WEIGHT IS OFF AT ITS JUDGE (12/10 daily studies - no new weight, no new lead; results/studies/daily_1210/README.md; tests test_daily_1210_* (four)): (1) 🏁 THE LIVE WATCHER'S PULL NAMES ITS BRANCH (sports_live.PULL_ONE_BRANCH / pull_args; False = as before): the job's checkout is a depth-1 clone and a pull that names no branch fetches every branch of the repository with its whole history - 353-376 seconds and 2.6 GB measured against the 60-second limit on a git call (the same pull naming origin main: 8 seconds). The first pull of every job was killed at the limit, the new watch graded the copy it was born with (a pick "settled" twice) and its pushes were refused - the night of 12/9 printed SHIP FAILED five times, every one in a job's first minutes, and BYU's grade reached main from the hourly run 15 minutes after the watcher had it. EVERY PULL IN A JOB NAMES ITS BRANCH (the hourly job always did; run_live.py and paper-trade.yml do not - said, not changed). A GRADE A REFUSED PUSH LEFT BEHIND IS PUSHED BY THE NEXT PASS even when that pass has nothing new to commit (sports_live.SHIP_LEFT / _unpushed), and the ship stops trying inside the grader's 8-minute limit and says how long the tries took (SHIP_MAX_S 300). (2) ⚖️ THE COLLEGE HOOPS NON-LEAGUE ROAD FAVORITE'S SPREAD-RANK WEIGHT (11/12: -0.03, the home dog across +0.02) IS OFF FROM THE 12/11 GAMES (sports.NCAAB_NONLEAGUE_OFF_FROM, None = as built): its own judge - "at 50: covering 50%+ = the weight comes off" - passed unread; the first 50 graded road favorites covered 29-21, all 150 to 12/9 77-73, the home dog across 75-74. The stamps and both tags keep logging; it was never in the ½u stack, so no play moves; back on = the five checks on new games. (3) 🏀 AN NBA NIGHT WITH NO NBA PLAY SAYS WHY (sports.NBA_FLOOR_SAYS / nba_floor_why): when the NBA floor has room and posts nothing the run log names every NBA dog and the first rule that kept it off - the morning's injury report is not kept, so the board cannot be asked afterwards. (4) NOT A RULE, READ ONCE: a short card is a card problem, not a pick problem (under the floor 41-46 against 37.1 expected, at it 64-52 against 53.6); a play whose only named reason is the line move has not been a worse bet (14-6 against 8.8 on 20) - read again at 50, never a hold.
