# 12/9 daily studies

The owner's daily routine - the board check, yesterday's picks, the lead tracker and the day's NEW reads - run under
the bar the 12/6 skeptic's audit asks for (`results/studies/skeptic_1206/README.md`): a new weight only if it survives
counted against EVERYTHING read today, plus both halves and the five checks.

**In one line:** **NO NEW WEIGHT, NO NEW LEAD.** The board's three ½u plays are inside every sizing and price rule and
every card line is true. **THE REAL FIND IS IN THE GRADING: the live watcher's checkout FREEZES itself** - on the
night of 12/8 it settled the Flyers and South Dakota within minutes of their finals and neither grade reached the page
from that watch (36 graders started, 2 commits landed in two and a half hours). Found, reproduced on two throwaway
repos, fixed, tested. Last night's two fixes held (the Sharks: final 05:50 UTC, on the page 05:57 by "grades first";
no tied final at the feed all night). Two smaller fixes ride along (a re-check pass that grades nothing no longer
holds the grader for nine minutes; a reason said outside its own study). Yesterday went **3-1, +0.86u**. The
tracker: nothing at a stated judge. **The well of new money questions is dry** - about seventy candidate questions
were looked up in SPORTS_FINDINGS and every one is answered; the day's two reads are on data no earlier study could
see (this season's injury counts, the second look at the price). **No posted pick, price or size changed. No
standing rule changed.**

Tests: `test_daily_1209_*` (four) in `sports_test.py`.

## 1. The board check (12/9)

A thin Wednesday: 54 college hoops games and 3 hockey games, no NBA, no football.

| pick | size | check |
|---|---|---|
| E Michigan +130 at Toledo (the college hoops dog slot, a TRUE ROAD dog at a dog read of 3: the glass + "the favorite lost its last", a defense-first team against a bottom-third offense) | ½u | the 11/17 road gate: a true road dog at a read of 3 is ½u (home / neutral dogs need 4); +130 is inside +100..+350; both teams 9 games in; Toledo's 56 against Kent State IS its season low but it has 8 Division I games behind it - the 11/30 take-back needs 10, so the +2 stands; the resume weight moves nothing before January; the second source does not list the game - flagged, never a hold (the rule) |
| Maryland +4.5 (-110) vs Michigan St (the ½u spread stack: +0.05 = the top-25 road team in Nov-Dec 0.03 + across a three-lucky team 0.02) | ½u | the stack is +0.05 on the dot; -110 is inside -127; Action Network has +4.5 (-110) too; the number is +3.5 now - a point our way |
| BYU -5.5 (-108) vs Utah State (the ½u spread stack: the same two weights - Utah State's opponents are 68 for 241 from three) | ½u | +0.05; Action Network -5.5 (-107); two stack plays tonight, the cap is 3 |

One pick a game, nothing past -150 / +350, units on every pick, no puck line. No Lock (nothing met the test), no
hockey play: the Red Wings +164 and the Maple Leafs +154 are both held by the owner's "2+ men out" rule (Rasmussen,
Appleton; McKenna, Tanev, Ekman-Larsson - held on every run of the day), the Sharks +180 at the Kings were not held and cleared no play (opened +155 - the
price has run 25 cents against them). No altitude over: BYU's floor is 1,387 m, under the rule's 1,400. No open
early play. `slate_check.json`: 57 games / 38 looked at / no problems; `pick_check.json`: three passes;
`card_audit.json`: 3 cards, 26 lines, nothing false / outdated / senseless, quality 100, all three cards say why.

**Every card line was read against the game files** (`card_facts.py` -> `card_facts_out.txt`) - **all true:**

- **E Michigan:** Toledo out-rebounded by 6 a game against D1 teams not counting the Michigan St game (301 to 348
  over 8), E Michigan's 60-56 over Kennesaw St, Toledo's four D1 wins, Toledo putting teams on the line 19 times a
  game (149 in 8) against E Michigan's 26 a night, 2 wins in 4 as the underdog (the close made them the dog at
  Coastal, Xavier, Kennesaw St, UTEP), the second half of the last five D1 games 198-182 (overtime left out), 6-3,
  Toledo's 72-56 loss to Kent State.
- **Maryland:** Michigan St 0-1 on a true road floor (at Tennessee), 78 for 199 from three, 21 free throws a game
  handed out against Maryland's 27, 4-1 at home, 80 a game scored and 72 allowed, the 66-65 win at Ohio State.
- **BYU:** Utah State 0-1 on a true road floor (at New Mexico), 68 for 241 from three against them, 4-0 at home, 80+
  in 4 of the last 5, 8-1 with the 91-57 over Northwestern, two straight covers (laying 15.5 and winning by 34), all
  8 as the favorite, the second half of the last five 214-175.

**ONE BUG, fixed for the next play (`cold_reason.py`; test
`test_daily_1209_board_check_the_cold_shooting_reason_is_said_only_inside_its_study`).** The Maryland leg's second
named reason reads "they're shooting 4 points under their season clip over the last five (51% effective) - a
cold-shooting dog lost -15% in Jan-Mar". It is about Michigan St - the FAVORITE - on December 9th. The 11/4 study's
cell is a DOG in January-March (a tracker lead); the reason was written on the side across any cold-shooting team in
any month. Any reason counts as a side's "named reason" (the floor and the value plays ask for one), so a claim
outside its own study could stand a play up. It never did: two posted legs ever carried it (Texas St 11/25, Maryland
today), neither as its only reason, and it is not what the stack play stands on. From the 12/10 games the reason is
written only inside the cell (`sports.NCAAB_COLD_REASON_FROM` / `cold_reason_ok`; None = as before). The stamp, the
tracker lead and every weight are untouched.

## 2. The grading - last night's two fixes, and the root they did not reach

**(a) GRADES FIRST held (`grade_time.py`).** The Sharks game went final at 05:50 UTC; "results 05:55: grades first"
landed at 05:57:36 and the full pass at 06:02. Seven minutes from the horn to the page.

**(b) THE TIED-FINAL SOURCE FIX had nothing to do and did not misfire.** Ten hockey games, none stored tied, one past
regulation (Kraken 4 @ Sharks 5 - line scores 3,0,1,0 / 1,0,3,1, read right the first time). No "TIED FINAL AT THE
FEED" line in any of the night's 85 run logs.

**(c) WHY THE SHARKS STILL TOOK SEVEN MINUTES - fixed (`sports.RECHECK_GRADE_ONLY`; test
`test_daily_1209_a_re_check_pass_that_grades_nothing_frees_the_grader`).** The watcher's "a pick's game should be
over" look had started a pass at 05:46 while the game was in overtime. It graded nothing and still ran the whole
slow pass - every card, the board, the reads: nine minutes on the runner - and the grade of the game that ended at
05:50 waited behind it until 05:55. A re-check pass (the every-2-minutes look after a final, the overdue-pick look)
exists only to grade: when it grades nothing it now stops there. The pass a final starts, a pass that grades
something and the hourly run are unchanged; the hourly run still posts.

**(d) THE ROOT: THE WATCHER'S CHECKOUT FREEZES ITSELF - found, reproduced, fixed (`watch_log.py` ->
`watch_log_out.txt`, `stall_repro.sh` -> `stall_repro_out.txt`; test
`test_daily_1209_a_pull_that_cannot_put_a_dirty_file_back_never_freezes_the_watchers_checkout`).**

What the watcher's own job logs say about the night (GitHub Actions, three jobs, 02:23-04:50 UTC):

| | |
|---|---|
| The Flyers game ends | about 02:35 |
| The watcher prints "settled 2026-12-08 dog: lost" | **02:38:33** |
| That grade reaches main | never from the watcher - the hourly run ships its own at **02:56** |
| The South Dakota game ends | about 03:57 |
| The watcher prints "settled 2026-12-08 play: won" | **04:00:02** |
| That grade reaches main | never from that job - the NEXT job's fresh checkout settles it again at 04:07 and it lands at **04:20** |
| Graders started 02:23-04:50 | **36** |
| Commits they landed on main | **2** (both at 04:20:51) |

So the grader was doing its job inside three minutes of each final; the grade then never left the machine. From
02:46 on a new grader starts every 2 minutes 15 seconds and ends without a word - no "settled", no error, no commit.

The mechanism, shown on two throwaway repos (`stall_repro.sh`):

1. The grader writes files it never commits (the card audit, the pick / slate checks, the goalie page, the source
   status ...). `_ship` adds only its own paths.
2. The hourly run commits its own copies of those same files to main (every 15-20 minutes at night).
3. The watcher's next `git pull --rebase --autostash -X theirs` rebases fine, then cannot put its dirty copy back.
   **git exits 0** ("Applying autostash resulted in conflicts. Your changes are safe in the stash") and leaves the
   file full of `<<<<<<<` markers and UNMERGED in the index.
4. From then on git refuses **every commit** ("Committing is not possible because you have unmerged files") and
   **every pull** - until the job ends, up to 45 minutes later. `unstick()` looks for a stopped rebase / merge and
   sees neither. `_ship` never printed a refused commit or push. A data file with conflict markers also stops
   loading as JSON, which is why the frozen passes run so fast.

Honest limit: `_git` captures git's own error text, so last night's logs do not show the words "unmerged files" -
the mechanism is the one that reproduces and it fits every fact on the page (the first commit of a job lands, then
nothing; the 2-minute silent graders). The new log lines below will say it outright the first night it happens.

**THE FIX (`sports_live.UNMERGED_FIX`, False = as before):**

- `clear_unmerged()` - any file a pull leaves unmerged is put back to main's copy (main's is the newer hourly copy;
  the watcher's was a side file it never ships), the index is clean again, the leftover autostash is dropped, and the
  log says so ("the checkout was stuck on N unmerged files after a pull ... commits and pulls work again"). It runs
  before every pull, right after every pull and before every commit.
- `_ship` SAYS a grade that did not reach main: "SHIP FAILED (results HH:MM): the commit was refused - ..." /
  "4 pushes were refused - ..." in the job log and the health list. Never silent again.
- **A grader left by the watch before is killed at the limit, never just ignored** (`sports_live.ORPHAN_KILL`; test
  `test_daily_1209_a_grader_left_by_the_watch_before_is_killed_at_the_limit_never_ignored`): the watchdog restarted
  the watch at 02:37, 12 minutes after it had started a grader (a full pass ran 9-15 minutes that night); past the
  8-minute limit the new watch reads such a grader as gone whether it is or not, and a second one started on the same
  checkout at 02:38. Only a pid that is still a grader is touched.

**SAID, NOT CHANGED:** `run_live.py` (the crypto paper engine) and `paper-trade.yml` pull with the same
`--rebase --autostash` - the same trap is possible there. Not looked at today (a different engine, its own review).

## 3. Yesterday's picks (12/8) - 3-1, +0.86u

| pick | result | why | the close |
|---|---|---|---|
| ⭐ Flyers +114 2u (the hockey Dog of the Day, score 6.49) | LOST 4-3 at the Jets | out-shot the Jets **40 to 19** and lost: 2-2 after one, the Jets scored on 4 of 19 shots (one on the power play; the Flyers 0 for 2) with Vladar on injured reserve; the Jets' five-game skid ended | opened +125, posted +114, closed +105 - **2.1 points better** |
| South Dakota +160 1u (the hoops dog slot, read 4) | WON 65-58 at Montana | down 28-27 at the half, won the second half 38-30; the box is not on file yet | opened +164, closed +180 - 2.7 points worse (the number ran against it all day and it won) |
| Sharks -142 ½u (a thin-edge favorite as a value play) | WON 5-4 in overtime | down 3-1 after one, three goals in the third, the winner in overtime | -142 at our last look before the puck - the same number |
| EARLY: ⛰️ Over 163.5 1u, Queens @ Colorado St | WON 88-85 (173) | 81 points in the first half; over by 9.5 | closed 166.5 - **3 points better** |

The board 2-1, -0.05u; the early box 1-0, +0.91u. Beat the close on 2 of 4, the same on 1, worse on 1. Pick audit:
no flags. The ⭐ lost a game it out-shot two to one - nothing in the read was false. The altitude over is 9-11,
-2.9u at 20 of its 50.

## 4. The lead tracker

**No built weight's tag reached its stated judge.** Crossed a round mark since yesterday, no rule attached: "NHL dog
vs a slumping goalie (fade)" 19-41, -22.8% on 60 (the way the built favorite lift says); "college hoops visitor in
rhythm at a home team off 7+ days" 17-9 at 26 (its judge is 50); "NHL dog, 4th game in 6 nights (fade)" 6-14 at 20;
"NBA dog off an upset win, still +180 or longer" 9-16 at 25. The tune-up spread side is 60-41 at 101 (judged
yesterday - it stays). Highlights, not acted on: money 10+ over tickets -4.5% on 729, reverse line move -1.7% on 445
(hockey 35-19, the NBA 24-52), 70%+ of tickets -3.6% on 392; the paint dog 7-5 / the dog facing one 4-11; the
hockey dog against a backup 4-12; the spread stack 11-6; the road giveaway dog 2-6.

## 5. The day's reads (103 cells - the family bar is |z| 3.49; the best cell in a band the engine bets is 2.12 on 25 games)

**Not re-run (looked up first):** everything in the 12/8 and earlier lists, and today's candidates, every one
answered before - free-throw luck (11/10), matinees and tip hours, shutouts, the exam break (11/29), over / under
streaks, rematches and third meetings, look-ahead / sandwich / letdown spots, comebacks and blown leads, the halves
and quarters, the Christmas break in hockey, holidays, the day of the week, referees, pace, every team-box and
player-box column, hockey totals with the goalies, the college point-guard team and the one-man glass, the top
man's return, the coach's own ATS profile, last season's carry-overs, hoops line moves, the dog across a
weak-building favorite (12/5), pairs of built weights (the dog read's own study). **About seventy candidate
questions, none unread.** What is left are reads on data that did not exist before this season.

| # | read | verdict | numbers |
|---|---|---|---|
| S1 | **THE INJURY HOLD AGAINST THE PRICE** (CLAUDE.md: "Hockey / baseball (not studied yet) keep the 2+ out no-units rule"; the injury count stamped on a game row before its start exists for this season only - 488 hockey games, 2,055 college hoops, 342 NBA) | **THE HOLD STAYS - nothing argues against the owner's rule** | HOCKEY: the dog +100..+350 with 2+ counted out - at ESPN's open **21 of 68 against 27.5** (-27.8%) against 121 of 304 against 125.7 for the dog with 0-1 out; with 2+ out and the favorite's bench clean 9 of 35 against 14.4. At the close 30 of 86 against 34.0 - the news is in the price by then (the board bets the morning number). Hockey dogs as a whole are 149 of 416 against 167.4 this season. COLLEGE HOOPS: 148 of 4,110 sides carry 2+ - the dog 11 of 27 against 9.6, the spread side 69 of 143: too few to say. THE NBA (weighed, not held - the control): the dog with 2+ out 62 of 167 against 58.6 at the close, 54 of 162 against 58.1 at the open - at its price, as the 10/28 rule says. No cell past |z| 2 in a band the engine bets. |
| S2 | **THE SECOND LOOK AT THE PRICE** (price_2nd, stamped on every leg from 11/23) | **nothing to change** | confirmed by the second source: 24-20, +0.97u on 42u, the close 22 beat / 8 same / 10 worse (+0.76 points a bet); the second source did not list the game: 4-4, +0.32u on 6u, 1 / 4 / 2; a different number: 1-1. An unconfirmed price has not been a worse bet - the rule (flag it, never hold for it) stands. |
| S3 | minutes from the final to the grade (the three days of final stamps on file) | a list, no cell | the watcher's "final seen" stamp trails the hourly run's grade by 10-130 minutes on 8 of 12 picks - the frozen checkout of section 2 from the other side |

## 6. What is wired

**No weight, no lead, no size.** Code fixes only:

- `sports_live.UNMERGED_FIX` / `clear_unmerged` / `_ship_failed` - the frozen checkout, and a failed ship said out loud.
- `sports_live.ORPHAN_KILL` / `_kill_old_grader` - the orphan grader past the limit.
- `sports.RECHECK_GRADE_ONLY` / `quick(recheck=)` - a re-check pass that grades nothing ends there.
- `sports.NCAAB_COLD_REASON_FROM` "2026-12-10" / `cold_reason_ok` - the cold-shooting reason only inside its study.

## 7. The owner's calls (not wired)

None new. Still open: the altitude over's size (9-11 at 1u, 20 of its 50), the 🔍 hoops gap play, the suspension
hold's off switch, an NBA second-night dog held for its report (12/1), a college football spread play off a win
that didn't cover (12/4), the audit's eight options, the Odds API key (401 again today - Bovada is covering).

## 8. The CLAUDE.md bullet (WRITTEN OUT HERE, NOT ADDED - paste above "ONLY PRODUCTIVE STUDIES")

- 🧊 THE WATCHER'S CHECKOUT NEVER FREEZES, AND A GRADE THAT DOES NOT SHIP SAYS SO (12/9 daily studies - the board review; results/studies/daily_1209/README.md; tests test_daily_1209_* (four)): on the night of 12/8 the live watcher settled the Flyers at 02:38 UTC and South Dakota at 04:00 UTC, minutes after each final, and neither grade reached main from that watch - 36 graders started 02:23-04:50, 2 commits landed. The grader leaves files dirty that it never commits (the card audit, the pick / slate checks, the goalie page); the hourly run commits its own copies; the watcher's next "pull --rebase --autostash" exits 0, leaves the file UNMERGED with conflict markers, and git then refuses every commit and every pull until the job ends. (1) Any file a pull leaves unmerged is put back to main's copy at once, the leftover autostash dropped, the log says so (sports_live.UNMERGED_FIX / clear_unmerged - before every pull, after every pull, before every commit; False = off). (2) A refused commit or four refused pushes print "SHIP FAILED" in the job log and the health list (sports_live._ship_failed) - a grade that does not reach main is never silent. (3) A grader left by the watch before, alive past the 8-minute limit, is killed, never ignored - only a pid that is still a grader (sports_live.ORPHAN_KILL). (4) A RE-CHECK PASS THAT GRADES NOTHING ENDS THERE (sports.RECHECK_GRADE_ONLY - the watcher's 2-minute look after a final and its overdue-pick look; the Sharks' grade waited five minutes behind a nine-minute pass that graded nothing); the pass a final starts, a pass that grades something and the hourly run are unchanged. A new watcher bug = read the job's own log (gh api .../actions/jobs/<id>/logs) before the code. 🥶 A REASON IS SAID ONLY INSIDE ITS OWN STUDY: "a cold-shooting dog lost -15% in Jan-Mar" was written on the side across any cold-shooting team in any month (the Maryland +4.5 leg: Michigan St, the favorite, in December) - from the 12/10 games only when the cold team is the dog in January-March (sports.NCAAB_COLD_REASON_FROM / cold_reason_ok; None = as before); the stamp, the tracker lead and every weight untouched. 🩹 THE HOCKEY HOLD WAS READ AGAINST THE PRICE AND STAYS (S1 - this season's stamped injury counts): the hockey dog with 2+ counted out 21 of 68 against 27.5 at the open, 30 of 86 against 34.0 at the close - never a reason to lift the owner's rule; re-read when a second season of counts is on file, not before.
