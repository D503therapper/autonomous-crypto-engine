# 1/1 daily studies

The daily routine - the board check, yesterday's picks, the lead tracker, the day's ten reads - under the standing
bar. Every open call is decided here and wired; nothing in this file is a question.

**In one line:** **TODAY: THE 8 AM BOARD WAS EMPTY; THE LIVE WATCHER'S GRADER POSTED BLACKHAWKS +120 ½u (THE DAILY FLOOR,
8:03 AM PT) AND PANTHERS -142 1u (THE HOCKEY FAVORITE VALUE PLAY, 8:49 AM PT) AFTER THE PRICES MOVED - BOTH BY TODAY'S
RULES, BOTH ON A WHOLE BOARD (NOT A STALE RUN). THREE FIXES: (1) A PLAY THE GRADER POSTS NOW RINGS THE PHONES ITSELF -
TODAY THEY RANG AT 10:07, 53 MINUTES BEFORE THE PANTHERS' PUCK; (2) THE CARD CHECK CUT A TRUE LINE OFF THE AVALANCHE
CARD (THE SECOND SCORE OF A LIST WAS GIVEN TO THE WRONG TEAM); (3) THAT LINE NAMED OUR OWN LOSS AS AN EXAMPLE - NEVER
AGAIN. YESTERDAY 7-5, +2.40u (THE BOARD 3-2 +1.36u, THE EARLY BOX 4-3 +1.04u). THE TRACKER: NO TAG AT A NEW JUDGE. TEN
READS (ABOUT 330 CELLS): NO NEW WEIGHT, NO SIZE; ONE LEAD AND ITS OTHER HALF - THE COLLEGE HOOPS DOG PAID LESS THAN ITS
OWN SPREAD SAYS (1,292 OF 4,063 AGAINST 1,415.4 EXPECTED) / PAID MORE (1,490 OF 3,990 AGAINST 1,394.7).** No posted
pick, price or size changed.

Files: `board.py` / `board_out.txt`, `yday.py`, `yday_box.py`, `yday_early.py` (+ `_out.txt`), `lt_crossed.py`,
`lt_judges.sh` (+ `_out.txt`), `s_today.py` and one `sN_*_out.txt` a read.

## 1. The board check (games of 1/1 Pacific)

Slate check: 27 games, 26 looked at, no problems. The 8:01 AM PT hourly run: "nothing clears the value bar", no ⭐.
`pick_check.json` still shows 12/31 - the grader's quick pass does not ship it (see 6).

| pick | who posted it | by the rules? | what the engine read |
|---|---|---|---|
| Blackhawks +120 ½u (home, vs Bruins, 12 PM PT) | the live watcher's grader, 8:03 AM PT ("results 16:03: 0 graded, 1 new") | yes | THE DAILY FLOOR. At 5:38 AM the price was +130 and the dog had no named reason (dog score 5.1, under the hockey gate of 6; own read 0.9 under the no-vig market, so never the fallback Dog). By 8:03 the book had gone +130 / -156 -> +120 / -142: the move crossed the "sharp money moving this way" line (0.082 against 0.08 - by a hair) and became the one named reason a floor play needs. Not fighting (weighed read 42.7% against 45.5% needed, inside 3). Second source +123. ½u. |
| Panthers -142 1u (road, at Predators, 11 AM PT) | the grader, 8:49 AM PT ("results 16:49: 0 graded, 1 new") | yes | THE HOCKEY FAVORITE VALUE PLAY (the 12/28 rebuild's 1u). Opened -116, -142 at the post. Win % 57.8% (56%+), the weighed read 59.8% against 58.7% needed (1.1 points over - the value bar is 1), "sharp money moving this way" its one reason, not fighting. Second source -140. 1u stamped at the post. |
| Winthrop -5.5 ½u, Presbyterian +1.5 ½u (the early box) | the night-before stack run | yes | the ½u college hoops spread stack; the 8 AM numbers were the same as the posted ones. |

**Not a stale run.** The grader pulls before it posts: the 8:03 pass held the whole (empty) board, and the 8:49 pass held
the Blackhawks. One pick a game, moneylines only, nothing past -150.

**FIXED - 📣 A PLAY THE GRADER POSTS RINGS THE PHONES ITSELF** (`sports_pings.GRADER_PINGS` / `for_picks` /
`wait_and_send`, `sports_live.ping_posted`; test `test_daily_0101_a_play_the_grader_posts_rings_once_the_page_shows_it`).
Only the HOURLY run wrote the mid-day ping queue. The 9 AM PT hourly run never started, so the two plays posted at 8:03
and 8:49 were queued at 10:07 AM PT - two hours late, 53 minutes before the Panthers' puck. Now the grader that posts
and SHIPS a mid-day unit play hands it to a small side process that looks at the live page every 20 seconds for 8
minutes and rings once the card is up. Same `ref` as the hourly queue, so the Worker rings each phone once. No git, no
queue file touched; a failure there just leaves the hourly run's ping.

## 2. Yesterday's picks (12/31): 7-5, +2.40u

The board 3-2, +1.36u. The early box 4-3, +1.04u. No pick-audit flag.

| pick | result | what happened | the close |
|---|---|---|---|
| ⭐ Missouri -142 2u (the thin football Lock) | WON 31-28 | the Texas Bowl, by a field goal | closed -175: beat the close by 5.0 points |
| Rangers +136 ½u (the hockey fallback Dog, 12/22 cap) | WON 5-4 at the Stars | out-shot 32-23, 2 for 4 on the power play; DeSmith was in net for the Stars, not Oettinger | closed +114: beat it |
| Nuggets -130 1u (the NBA favorite play) | WON 123-114 | Edwards and Shannon ruled out after the post | closed -125: the close was a point better |
| Marquette +118 ½u (the hoops road dog at a read of 3) | LOST 91-81 at Creighton | down 54-36 at the half; 26 for 67 from the floor, Creighton 25 of 35 at the line | closed +108: beat it by 2.2 |
| Avalanche -135 1u (hockey favorite value play, added 2:03 PM PT) | LOST 2-1 at the Mammoth | led 1-0 after two, gave up two in the third; shots 30-30 | closed -135 |
| ⛰️ over 149.5 1u | WON (153) | | closed 151.5 |
| ⛰️ over 155 1u | LOST (141) | | closed 153.5 - the number left us |
| Sam Houston -15.5 ½u | LOST 76-70 outright | | closed -13.5 |
| Troy +9.5 ½u | WON 85-75 outright | | 8 AM 7.5, closed 8.5 |
| Austin Peay +6.5 ½u | LOST 86-70 | | 8 AM 8.5, closed 7.5 |
| FAU +2.5 ½u | WON 82-77 | | |
| North Texas +9.5 ½u | WON (lost 80-78) | | |

Right / wrong: the three board winners were on the right side of the number twice (Missouri, Rangers); the Avalanche and
Marquette were fair bets that lost. The night-before stack went 4-3 with two of seven closing worse than we took.

**FIXED - 🎬 THE SECOND SCORE OF A LIST** (`sports_card_check.LIST_SCORES`; test
`test_daily_0101_the_second_score_of_a_list_belongs_to_the_same_team_as_the_first`). The Avalanche card's line "The
Mammoth keeps winning by one goal: 12 of their 21 wins this year, the last two 3-2 over the Avalanche and 1-0 over the
Hurricanes." was true. The fact check gave the second score to the nearest name before it - the Avalanche - found no
1-0 Avalanche game and cut the line as false. In a list every score is the first team's. A score that never happened
is still caught.

**FIXED - 🎬 THE CLOSE WINS A CARD NAMES ARE NEVER WINS OVER US** (`sports_breakdown_v24.THIN_NOT_US`; test
`test_daily_0101_the_close_wins_a_card_names_are_never_wins_over_us`). The same line named the Mammoth's win over the
Avalanche - our loss, on our card. The count stays; the examples skip games against us; none left = no line.

## 3. The lead tracker

`lt_crossed_out.txt`: no tag reached a stated judge since 12/31. `lt_judges_out.txt`: the built weights past their
sizes are unchanged. Round marks, for the record: the weak building's visitor getting points 36-18 at 54 (judge 100),
the home side laying points there 18-37; the rust visitor 44-37 at 81; the first-half moneyline lead 6-15 at 21 and its
control 29-49 at 78 (pair judged at 100); the NBA second-night dog 10-25 at 35 (judge 60); the sloppy hockey road dog
11-14 at 25 (judge 60); the stack at +0.06 or more 16-9.

## 4. The ten reads (`s_today.py`, about 330 cells; A / B = the two halves; placebo = price-matched sets of 2,000)

Checked against SPORTS_FINDINGS first - none of these had been read. With 330 cells, three or four will look like
1-in-100 shots by luck alone; only S6 stands clear of that.

| # | the question | what the files say | verdict |
|---|---|---|---|
| S1 | hockey: the team whose wins are mostly by one goal | the dog that is one 876 of 2,368 against 903.2; the dog facing one 575 of 1,423 against 577.6 | priced - nothing |
| S2 | hockey: a record padded in overtime / shootouts | the dog with a third of its wins past regulation 541 of 1,480 against 566.7 (placebo 300); facing one 322 of 795 against 328.0 | priced - nothing |
| S3 | the close-game record (5 points or less / overtime), NBA + college hoops | NBA dog that WON its close ones 111 of 365 against 130.2 (-18.1%, both halves, placebo 50); college both "won them" and "lost them" dogs run under | a watch - both directions losing in college says noise |
| S4 | fast / slow starters (first quarter, first period margin) | NBA dog FACING a fast starter 505 of 1,610 against 549.6 (-11.7% both halves, placebo 12; ESPN's open -5.8%); hockey nothing | a watch - it is mostly "the dog facing a good team", half as strong at the open |
| S5 | hockey: the puck line's price as a second opinion | small favorite whose -1.5 is priced shorter than its moneyline says 557 of 932 against 504.5 (+5.8%; A -1.4% / B +11.8%, placebo 3); dogs nothing | one half only - a watch |
| S6 | the moneyline against its own spread | **college hoops dog paid LESS than its spread says 1,292 of 4,063 against 1,415.4 (z -4.1), -12.8% (A -8.6% / B -16.5%, placebo 0); paid MORE 1,490 of 3,990 against 1,394.7 (z +3.2), +1.1% (placebo 0)**. Small favorite the same (-11.7% on 1,501). NBA leans the same (placebo 66). Football nothing | **LEAD + its other half (tags)** |
| S7 | the NFL: pace against the preseason win total, weeks 10+ (2003-20) | over pace 361-353 against the spread, under pace 424-418; dogs at their price | priced - nothing |
| S8 | the NFL: the standings going in (draft slot, soft record, 2002-25) | top-5 draft slot late 233-238 ATS, as a dog 69 of 226 against 74.3; the soft record 365-330 ATS (z 1.3) | priced - nothing |
| S9 | bowls: the gap between the two layoffs | the side that played a week later 47-45 ATS; longer off 45-47 | nothing (and under 100 games a cell) |
| S10 | hockey: the small favorite the money came to before 8 AM (today's Panthers) | paid history 2021-23 at the morning price: 57 of 102 against 55.3; no move 71 of 124 against 65.7; the close kept going only 0.1 point | at its price - "sharp money" on a hockey favorite is neither an edge nor a fade; 102 games |

**S6, why a lead and not a weight.** Two prices on one game are two opinions; where they disagree the spread has been
right. But: the first half is thin (z -1.4), six of nine seasons are down and THIS season is up 3.5% on 420, nobody
knows whether ESPN's two closing numbers were read at the same minute, and the board bets the 8 AM number where the gap
was never measured. On each season's own table the cell is -14.1% on 3,985 (-10.3% / -17.7%). The tracker measures it
at the numbers the board sees.

**Wired (logs only, from the 1/2 games):** `sports_leads.DAILY_0101_FROM = "2027-01-02"`; "college hoops dog paid less
than its own spread says, the 8 AM numbers (a fade LEAD)" and "... paid more ... (the lead's other half)"; the table
`NCAAB_ML_BY_SPREAD`, the gap `NCAAB_ML_GAP` 0.008. Judge the pair at 60 graded each: the first at -12% or worse with
the second 10+ points over it = the five checks for a -1 on the dog read; within 10 points of each other = closed.

**No weight, no size, no gate moved.** The size tiers are untouched (½u / 1u / 2u / 3u).

## 5. Switches

| switch | value | off |
|---|---|---|
| `sports_leads.DAILY_0101_FROM` | "2027-01-02" | None |
| `sports_pings.GRADER_PINGS` | True | False |
| `sports_card_check.LIST_SCORES` | True | False |
| `sports_breakdown_v24.THIN_NOT_US` | True | False |

Tests: `test_daily_0101_*` (four), above the runner block; the runner nulls `DAILY_0101_FROM` for the older tests.

## 6. NOT VERIFIED LIVE

- The grader's ping: the live watcher's job carries the push key (sports-live.yml) - what is unseen is the live page
  read and the push from inside that job. If either fails the side process prints one line
  and the hourly run's ping lands as before. The first mid-day grader post will show "mid-day ping handed to the page
  watcher" in the watcher's log.
- The two new tags log from the 1/2 games - nothing graded.
- `THIN_NOT_US` on a live card (tested on the Senators fixture only).
- Not fixed, named: the grader's quick pass ships the picks but not `pick_check.json` / `pick_audit.json` /
  `sharp_fired.json`, so a play the grader posts has no pre-post record on disk until the next hourly run. Adding
  those files to the grader's ship risks merge fights with the hourly job; left for a session that can watch it live.
- The Odds API answered 401 today (tennis ran on Bovada).

## 7. Proposed CLAUDE.md bullet (NOT added - paste above "ONLY PRODUCTIVE STUDIES")

- 📣 A PLAY THE GRADER POSTS RINGS THE PHONES ITSELF, AND 🏀 THE DOG PAID LESS THAN ITS OWN SPREAD SAYS IS A LEAD (1/1 daily studies; results/studies/daily_0101/README.md; tests test_daily_0101_* (four)): (1) the 1/1 board was empty at 8 AM; the live watcher's grader posted the Blackhawks +120 ½u (the floor) at 8:03 and the Panthers -142 1u (the hockey favorite value play) at 8:49 after the prices moved - both by the rules, on a whole board - and the phones rang at 10:07 because only the hourly run wrote the ping queue. From 1/2 the grader that posts and ships a mid-day unit play hands it to a side process that rings once the live page shows the card (sports_live.ping_posted, sports_pings.for_picks / wait_and_send, GRADER_PINGS - False = hourly only); the same ref as the hourly queue, so nothing rings twice. (2) IN A LIST OF SCORES EVERY SCORE IS THE FIRST TEAM'S ("the last two 3-2 over the Avalanche and 1-0 over the Hurricanes" - the page cut a true line as "a 1-0 score for Avalanche"; sports_card_check.LIST_SCORES), and THE CLOSE WINS A 🎬 LINE NAMES ARE NEVER WINS OVER US (sports_breakdown_v24.THIN_NOT_US). (3) THE MONEYLINE AGAINST ITS OWN SPREAD (S6, ESPN's close 2018-26): a college hoops dog +100..+350 whose moneyline gives it 0.8+ points more chance than the median for sides getting its points won 1,292 of 4,063 against 1,415.4 (-12.8%, both halves, placebo 0 of 2,000), the dog 0.8+ under 1,490 of 3,990 against 1,394.7 - a tracker LEAD and its other half from the 1/2 games, never read by the board (sports_leads.DAILY_0101_FROM / daily_0101_tags / NCAAB_ML_BY_SPREAD; judge the pair at 60 each: the first at -12% or worse with the second 10+ points over it = the five checks for a -1 on the dog read); this season runs the other way and the 8 AM numbers were never measured. PRICED, never re-run without new games: the hockey one-goal team and the record padded past regulation, the NFL's preseason win total pace and the standings going in (draft slot, soft record), the bowl layoff gap, "sharp money" on a hockey small favorite (57 of 102 against 55.3). WATCHES, no tag: the NBA dog that won its close ones, the NBA dog facing a fast starter, the hockey small favorite whose puck line is priced short.
