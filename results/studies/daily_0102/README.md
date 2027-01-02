# 1/2 - DAILY STUDIES (2027-01-02)

NO NEW WEIGHT, NO SIZE MOVED. The board is by the rules - the Sabres and Coppin St left the board on PRICE MOVES, not
a bug. One card bug fixed (a garbled count line). The night-before stack post reached its own judge and goes back to
the 8 AM board by its own code. One tracker lead wired (the college hoops dog far behind the favorite in the league).
No posted pick, price or size changed.

Files: board.py / board_out.txt; yday.py, yday_box.py, yday_early.py + their _out.txt; lt_crossed.py / lt_judges.sh +
their _out.txt; s_nfl_playoffs.py -> s1_s7_nfl_playoffs_out.txt; s_today.py (s8 s9 s10 f9) -> one _out.txt a read.
Tests: test_daily_0102_* (two).

## 1. THE BOARD CHECK (games of 1/2 Pacific, posted 16:00 UTC)

The 13:38 UTC preview and the 16:00 post were both re-built offline from the repo's own snapshots (the game files
and line tape at each commit); both came out exactly as they ran.

| play | what it is | verdict |
|---|---|---|
| Sabres +100 (the preview's Dog, score 9.1) - NOT POSTED | the price moved +100 -> -105 at 14:09 UTC (the Lightning -120 -> -115). A Dog needs +100..+350; at -105 it is a pick'em favorite at a 49.5% read, and a favorite play needs 56% | RIGHT. The -119..-101 side was studied 12/22 and is no play (81 of 193 against 96.6). Not a bug |
| 💎 Coppin St -134 3u (the preview's college hoops max play) - NOT POSTED | the price moved -134 -> -124 between 15:11 and 15:58 UTC (Delaware St +111 -> +103). The read starts from the price: the win chance fell 56.6% -> 54.7%, under the 56% the Lock test needs. Every other part of the max play test still passed | RIGHT. A price move - not a hold, not the pick check, not the second source, not a bug. No max play was lost to a bug |
| Blues +130 ½u, Dog of the Day | the preview's runner-up (2u by its price band); with the Sabres gone it is the Dog; the raw own read sits 6+ points over the price, so the 12/22 cap holds it to ½u | by the rules |
| Maple Leafs -148 ½u | the hockey favorite value play, 1u, held to ½u by the same 12/22 cap | by the rules |
| ⭐ Blue Jackets -142 1u | the hockey favorite value play at its 1u; the ⭐ at its own size (not a Lock or a Dog, so no 2u) | by the rules |
| Towson +124 1u | the college hoops dog slot: a true road dog at a dog read of 4.0 (the glass + the favorite lost its last), 1u (no read earns 2u since 12/17). It was not in the preview only because the preview builds as of 8:35 AM PT and Towson tipped at 9:00 - inside the 35-minute window. Second source +123 | by the rules, sized right |
| West Georgia +2.5 (-107) ½u | the 22nd spread stack play of the day. Posted by the live watcher's grader on ESPN's fresh +2.5; the hourly run built +3.5 (-109) off data 20 minutes older and lost the merge, so pick_check.json still shows -109. The second source has +3.5: "PRICE NOT CONFIRMED" on the health line - a flag, never a hold (11/23 rule 3). Its card is short (5 lines) and says so | by the rules; the flag is honest |
| the early box: 3 altitude overs at 1u + 21 night-before stack plays (19 at ½u, 2 at 1u) | the count is 21, not 23. No cap since 12/23 (NCAAB_STACK_NO_CAP; the deep-stack judge is 3-2 of its 40). Pepperdine -4.5 and Alabama St -3.5 each stand on 4 weights - 3+ earns the 1u | by the rules |

slate_check.json: 175 games, 168 looked at, no problem, no missing factor.

🌙 THE NIGHT-BEFORE STACK POST REACHED ITS JUDGE: 47 stamped rows averaging 0.11 points WORSE than the 8 AM number
(better 7, worse 12; the judge: 40 rows, +0.3 or better). sports_early.stack_night_quit is true from tonight - the
night post is off by its own code and the stack plays go back to the 8 AM board. The night rows went 14-12.

## 2. YESTERDAY'S PICKS (1/1): 4-2, +0.46u (the board 1-1 -0.40u, the early box 3-1 +0.86u)

| play | the read | what happened | the close |
|---|---|---|---|
| Blackhawks +120 ½u (the daily floor) | floor score 5.1, the money coming its way | WON 3-2 over the Bruins | +105 - 3.3 points better than the close |
| Panthers -142 1u (the hockey favorite value play) | weighed read 59.8% | LOST 4-3 in a shootout at the Predators after out-shooting them 38-26 and going 0 for 4 on the power play | -148 - 1.0 better |
| Winthrop -5.5 ½u (stack) | stack +0.05 on 2 weights | WON 90-72 | -5.5 |
| Presbyterian +1.5 ½u (stack) | stack +0.05 on 2 weights | LOST 77-69 at Radford | +1.5 |
| Over 216.5 ½u (the NBA over, main guys out) | three top-minutes men out | WON, 221 (Spurs 120-101) | 216.5 |
| Over 223.5 ½u (the same) | the same | WON, 228 (Celtics 121-107) | 224.5 - a point better |

All six by their rules; no audit flag. ONE CARD BUG, FIXED: the Blackhawks card said "Bruins lost by 3 or more goals
in 3 of every one of their last 5 games." The pool wrote "in 3 of 5 of their last 5" and the all-N tidy-up read the
tail as a sweep. The pool says the count once (sports_breakdown_v24 romp_t / _ALL_RX) and the card check drops the
garbled line off a saved card on every render (sports_card_check.COUNT_GARBLE).

THE GRADER'S PING (yesterday's fix): no play was posted after the board today as of 18:37 UTC (all five went up at
16:00 with the board; play_pings.json is empty), so the fix has not fired live yet.

## 3. THE LEAD TRACKER

No tag crossed a stated judge since 1/1. Where the watched ones sit: the NBA top-minutes-man-sat -1's judge 24-51,
-9.5% at 75 (between +5% and -15%: the weight stays); the hot-ATS gap fade 97-103 at 200; the hoops dog whose own
spread stack is against it 11-31 at 42 (judge 150); the second-half road team laying points 25-16 at 41 and the home
dog across it 6-25 at 31 (judge 60 each - both running against the lead); the hoops favorite whose top scorer missed
the last game 19-12 at 31 (judge 50); the college football dog, scoreboard over yards 7-13 at 20.

## 4. THE TEN READS

S1-S7 are the first read of THE NFL PLAYOFFS (nflverse: 309 games 1999-2025, a closing spread on all, closing
moneylines 2006-25; halves 1999-2012 / 2013-25; 89 cells, so four or five at z 2 are expected from luck alone).
S8-S10 are on the 12/5 rig (ESPN's close 2018-26, the open beside it, a price-matched placebo of 2,000).

| # | the question | what came out | verdict |
|---|---|---|---|
| S1 | NFL playoffs, the base by round | the favorite covers 45.4% (137-165); the game lined under a field goal is where it lives: the dog 36-18 against the spread, won 29 of 49 where the close expected 22.0 (both halves). The road favorite 13-27 | WATCH - 2 games a year, no tracker can judge it |
| S2 | the bye team in the divisional round | 45-49 against the spread, 47 of 67 against 47.8: the week off is in the price | DEAD |
| S3 | the quarterback's first playoff start | 27-42 against the spread against a QB who has started one, but 9-21 before 2013 and 18-21 since; as a favorite 8-20 | WATCH - the halves disagree |
| S4 | the playoff rematch of a regular-season game | the team that lost the last meeting 94-79, all of it before 2013 (52-35, then 42-44); swept 0-2 teams 5-8 | DEAD |
| S5 | how they came in | the team that LOST its final regular-season game against one that won: 29-49 against the spread (z -2.3), 26 of 59 against 31.4, both halves. A hot streak coming in is nothing | WATCH - the best cell of the 89, which is what luck alone gives |
| S6 | the regular quarterback rested the final week | 29-34 against the spread, 24 of 46 against 28.1; off the bye too 9-15 | DEAD (thin) |
| S7 | playoff totals | the wild-card round went under 72-48 (both halves); outdoors in 15+ mph wind under 23-9; the cold alone is nothing (40-37) | WATCH - the engine has no NFL total play |
| S8 | the NBA's two mile-high floors (Denver, Salt Lake City) against the total | the over -1.1% on 650 (the under -8.0%): the college altitude over does NOT carry to the NBA. The visitor's dog -12.6% on 311 with the halves apart; the game after altitude nothing | DEAD |
| S9 | college hoops: the league record to date | the dog whose league win % is .400+ under the favorite's won 315 of 1,115 against 353.4 (-15.6%, both halves, placebo 66). A quarter of it is the built 5+ skid; without the skid 250 of 856 against 273.4 (-13.0%, train -11.8% / held -13.9%, placebo 278). Unbeaten in the league: at its price. The league record against the whole record: nothing | LEAD - wired as a tracker tag |
| S10 | the league opener's home favorite, with this season's openers in (the 11/14 watch) | laying points at home in its first league game: -6.0% against the spread on 707 against -5.5% for every later league game; this season 81 games at -10.0% (one season's noise) | DEAD - the watch is closed |

## 5. SWITCHES

- sports.DAILY_0102_LEADS_FROM = "2027-01-03" (None = no stamp): stamps league_behind on a college hoops moneyline
  side (sports_building.league_behind). Never read by the board.
- sports_leads.DAILY_0102_FROM = "2027-01-03" (None = off): the tag "college hoops dog far behind the favorite in the
  league, no 5+ skid (a fade LEAD)". Judge at 60 graded: -10% or worse = the five checks for a -1; over 0% = closed.
- sports_card_check.COUNT_GARBLE = True (False = off): the garbled-count line comes off a saved card.
- No weight, size, gate or pick moved.

## 6. NOT VERIFIED LIVE

- The grader's ping (1/1 fix): no mid-day post today, so it has not rung a phone yet.
- The night-before stack judge: the code says the night post is off from tonight; tonight's 6 PM run is the check.
- league_behind on live data: read on today's files (6 of 172 games readable this early in league play, 3 stamped);
  the first tracker rows come with the 1/3 board.
- The board replay ran offline with no injury feed (the Lightning's three men patched in), so it checks the price
  and gate paths, not the injury holds.

## 7. PROPOSED CLAUDE.md BULLET (not added - paste above "ONLY PRODUCTIVE STUDIES")

- 🏀 THE LEAGUE RECORD IS A LEAD, THE NFL PLAYOFFS ARE A WATCH, AND A COUNT IS SAID ONCE (1/2 daily studies - no new weight, no size moved; results/studies/daily_0102/README.md; tests test_daily_0102_* (two)): (1) THE LEAGUE RECORD (S9 -> f9): a college hoops dog +100..+350 whose league win % this season is .400+ under the favorite's (league mates = last season's Jan 10 - Mar 8 schedule, 4+ league games and 10+ games each, a true home floor) won 315 of 1,115 where the close expected 353.4 (-15.6%, both halves); a quarter of it is the built 5+ skid, and WITHOUT the skid it is 250 of 856 against 273.4 (-13.0%, train -11.8% / held -13.9%, a price-matched set as bad 278 of 2,000) - not past the placebo, so a TRACKER LEAD from the 1/3 games, never read by the board (sports.DAILY_0102_LEADS_FROM / mark_building's league_behind stamp, sports_building.league_behind, sports_leads.DAILY_0102_FROM / NCAAB_LEAGUE_BEHIND_TAG; None = off): judge at 60 graded - -10% or worse = the five checks for a -1, over 0% = closed. Unbeaten in the league, the league record against the whole record and the league margin against the non-league margin are at the price - not re-studied. (2) THE NFL PLAYOFFS, a first read (S1-S7, nflverse 1999-2025, 309 games, 89 cells): the bye, the rematch, the rested quarterback and a hot streak coming in are in the price; the game lined under a field goal (the dog 36-18 against the spread), the team that lost its final regular-season game against one that won (29-49) and the wild-card under (72-48) are WATCHES - 11-13 games a year is too few for a tracker, never a weight without new games. (3) THE NBA'S MILE-HIGH FLOORS DO NOT CARRY THE COLLEGE OVER (S8: over -1.1% on 650) and THE LEAGUE OPENER'S HOME FAVORITE IS AT ITS PRICE (S10, the 11/14 watch closed) - not re-studied. (4) A COUNT IS SAID ONCE: "lost by 3 or more goals in 3 of every one of their last 5 games" (the 1/1 Blackhawks card) is fixed at the pool and cut on every render (sports_breakdown_v24 romp_t / _ALL_RX, sports_card_check.COUNT_GARBLE). (5) 🌙 THE NIGHT-BEFORE STACK POST IS OFF BY ITS OWN JUDGE from the 1/2 night run: 47 stamped rows averaged 0.11 points WORSE than the 8 AM number against the +0.3 it needed (sports_early.stack_night_quit) - the stack plays post with the 8 AM board again; back on = new evidence that the night number is better.
