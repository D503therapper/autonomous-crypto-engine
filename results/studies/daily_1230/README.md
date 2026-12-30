# 12/30 daily studies

The daily routine - the board check, yesterday's picks, the lead tracker, the day's ten reads and the test-suite
time-bomb scan - under the standing bar. Every open call is decided here and wired; nothing in this file is a question.

**In one line:** **TODAY: ⭐ CAPITALS -142 1u (THE HOCKEY FAVORITE VALUE PLAY), LINDENWOOD +206 ½u (THE COLLEGE HOOPS
ROAD DOG AT A READ OF 3) AND TEN SPREAD STACK PLAYS POSTED THE NIGHT BEFORE (FOUR AT 1u, SIX AT ½u) - ALL BY TODAY'S
RULES. THREE FIXES: (1) 👯 AKRON @ UMASS SAT IN THE GAME FILE TWICE (A SECOND ESPN ID, NO PRICE) - A GAME LISTED TWICE
IS NOW READ AS ONE; (2) 🔁 THE SECOND INJURY SOURCE NEVER READ "DAY TO DAY" (34 NBA MEN, 14 HOCKEY MEN A DAY) - IT
DOES NOW; (3) 🧨 THE TEST SUITE CAN NO LONGER REACH A REAL SITE, THE LIVE BOX SCORES OR THE REAL CLOCK THROUGH THE
STALE-NOTE CHECK - THE CLASS THAT TOOK THE HOURLY RUN DOWN THIS MORNING. THE UNDATED-PRICE RULE HELD NOTHING AND HAD
NOTHING TO HOLD (43 PRICED COLLEGE HOOPS GAMES, 43 DATED). YESTERDAY 5-5, +1.52u (THE BOARD 3-0 +4.11u, THE EARLY BOX
2-5 -2.59u). THE TRACKER: ONE LEAD AT ITS JUDGE - THE COLLEGE HOOPS HOME SIDE IN A LEAGUE GAME BEFORE NEW YEAR, 30-30
AT 60: NOT DEAD, NOT A WEIGHT. TEN READS (53 CELLS): NO NEW WEIGHT, NO SIZE; ONE LEAD - THE 1u HOCKEY FAVORITE PLAY
WHOSE ONLY REASON IS "THE STRONGER TEAM" (15-14 ON THE RIG; TODAY'S CAPITALS).** No posted pick, price or size changed.

Files: `board.py` / `board_out.txt`, `shown.py`, `early_shown.py` (the cards as the page shows them), `yday.py`,
`yday_box.py` (+ `_out.txt`), `lead_tracker.py`, `lt_crossed.py`, `lt_judges.sh` (+ `_out.txt`), `s_today.py` /
`s_today_out.txt` (the ten reads), `clock_scan.py` (the suite on a clock N hours ahead), `net_scan.py` (the suite
with every socket refused and each request named).

## 1. The board check (games of 12/30 Pacific)

Pick check: 2 checked, 0 held. Slate check: 66 games, 56 looked at, no problems. Card audit: 12 cards, 66 lines, 0
bad, no short card, no card without a why.

| pick | by the rules? | what the engine read |
|---|---|---|
| ⭐ Capitals -142 1u (hockey favorite value play, at the Islanders) | yes | weighed read 60.8% against 58.7% needed (a point over - the 12/28 rebuild's 1u bar), win % 57.9%, one named reason "the stronger team", stamped `nhl_fav_1u`; the ⭐ at its own 1u (the biggest play up at 8 AM); second source -144 |
| Lindenwood +206 ½u (college hoops dog slot, at SIUE) | yes | a true road dog at a dog read of 3.0 (the glass + "the favorite lost its last") = the 11/17 road-3 ½u; the 12/22 cap would hold it at ½u too; no second source lists the game (said in the log) |
| N Kentucky, Duquesne, Georgia Tech, George Mason 1u | yes | the spread stack at 3+ weights (0.08 / 0.07 / 0.06 / 0.06) - the 12/17 1u |
| Wofford, Oakland, Providence, New Haven, Stanford, DePaul ½u | yes | the stack at +0.05 on two weights, posted 8:18 PM PT on 12/29 (the night-before post, 12/24) |

The second look on the ten stack numbers: five confirmed, one not listed, four a half / full point off (Georgia Tech
+20.5 against +19.5 - ours better; Wofford +9.5 against +10.5, Oakland -3.5 against -3, DePaul -5.5 against -4.5 -
ours worse). ESPN hangs those markets between two numbers at -102 / -118 juice; a flag in the log, never a hold.

**THE 12/29 RULE (an undated price never posts, `sports.PRICE_DATED_FROM "2026-12-30"`):** its first day. It held
nothing and nothing needed holding: 52 college hoops games, 43 priced, all 43 with a time on the price; 9 unpriced
(never a pick). No "no time on it" line in the run log.

**FIXED - 👯 A GAME ESPN LISTS TWICE (`sports_data.TWIN_FROM "2026-12-30"` / `drop_twins` / `TWINS`).** Akron @ UMass
(23:00Z) was in `games/ncaab/2026-12.csv` twice: `ncaab:401911067` (priced UMass +143 / Akron -174, our line history
and tracker rows) and `ncaab:401955576` (a second id first seen 12/28, no price). The slate check called the copy "a
small-school game the books skip". With both rows final, both teams' records, streaks, last games and box averages
would have counted the night twice - a false-information bug waiting for the final. From the games of the 12/30 UTC
day the same league + home + road team + start minute is ONE game: the final row, else the priced one, else the one
with a time on its price, else the older id. The copy is dropped on load, after the sync and in the live grader's
pass (the hourly file keeps both rows, the live grader's save writes the one); the slate check says "listed twice by ESPN ... read as one game". A doubleheader (two
start times) and the teams the other way round (the NHL's split-squad nights) are two games. No other twin this
season. `None` = every row as before.

**FIXED - 🔁 "DAY TO DAY" (`sports_data.DTD_SPACED`).** The second injury source's log: NBA "THE PAGE COUNTS 97 MEN,
63 READ ... 'Day To Day' x34", hockey 'Day To Day' x14. The reader knew "Day-To-Day" only. Read as the report's own
word (unsure - the ❓ class, never out). The NFL page's 'Injured' x69 stays unread on purpose: it is not a status a
bettor can use ("Injured" says neither out nor questionable) - the source stays QUIET there.

## 2. 🧨 The time-bomb scan (the coordinator's ask)

Four full runs of the suite: as it is; on a clock 9 days ahead; on a clock 100 days ahead (`clock_scan.py` - the
`datetime` every engine module sees is shifted); with every socket refused (`net_scan.py`); and on the data files as
they stood on 12/26 (an older `data/sports` under today's code).

- **The clock and the data:** 1,007 of 1,007 pass at +9 days, at +100 days and on the 12/26 data files. No test
  fails on a later date or on other data today - the two bombs below are the ones still armed.
- **The network:** three tests reached for real sites and passed only because each read swallows a refusal:
  `test_full_cycle_offline` (Action Network's splits, twice, then Yahoo's page), `test_tennis_bovada_score`
  (Bovada's score address), `test_tennis_watch_reads_yesterdays_scoreboard` (Kambi's tennis list). On a machine
  that can reach them a test would have run on what the site said that hour. On the clock 9 days ahead a fourth showed
  up (`test_nba_on_and_injured_list_only_counts_players_who_play` -> MLB's stats address) - date-dependent reach,
  refused by the same guard.
- **The live box scores:** `test_daily_1229_a_pro_injury_page_with_every_team_and_not_one_man_read_is_quiet` is the
  12/28 bomb's twin - the same fixture ("Sun, Dec 27" notes), no fixed `now`, straight through `sd.stale_rows`.

**The fix is at the class, not test by test (`sports_test._suite_guards`, on before the first test):** (1) every
urllib open to a host that is not this machine is refused before a socket and remembered - the run ends with
"NETWORK (refused, not a fail) - a test reached for a real site: [...]" naming test and host; (2) the stale-note
check answers "nothing is stale" unless the test hands it a fixed `now` (the rule's own test does). New dated
switches (`TWIN_FROM`, `DAILY_1230_FROM`) are nulled for the older tests like the ones before them.
`test_daily_1230_a_test_never_reads_the_network_the_live_box_scores_or_the_real_clock` names the class: it builds
the bomb (a fixture man with a "Dec 27" note and a real game on Dec 29), checks the guard, and re-runs both pro-page
tests under it.

## 3. Yesterday's picks (12/29): 5-5, +1.52u

| pick | result | the read | what happened | the close |
|---|---|---|---|---|
| ⭐ Predators +120 2u (hockey Dog) | WON 5-4 in a shootout at the Lightning | dog score 6.01 at the gate of 6; 44.2% against a market 43.7% | down 2-1 after one and 4-2 after two, two in the third, a scoreless overtime, the shootout; shots 36-29; Guentzel, O'Reilly, Gourde, Hagel out for Tampa | +100 - beat it by 4.5 points |
| Flames -125 1u (favorite value play) | WON 5-1 over the Sharks | "opponent on a back-to-back" | 2-0 after one, 5-1 after two; the Sharks' second night | -130 - beat it by 1.0 |
| Baylor -37.5 1u (stack, 3 weights) | WON 112-49 | stack +0.07 | 58-18 at the half; the glass 60-27 | -36.5 - a point worse |
| ⛰️ Denver @ Colorado over 145.5 1u | LOST (73-66 = 139) | the altitude over; both teams' scoring a point under the number | 8 of 32 from three between them | 147.5 - beat it by 2 |
| Maryland -20.5 ½u | LOST (70-53, won by 17) | stack +0.05 | 13 of 24 at the line - 3.5 short | -21.5 - beat it by 1 |
| UTSA +21.5 1u (4 weights) | LOST 91-56 | stack +0.05 | 5 of 29 from three; Minnesota 36 of 56 | +22.5 - a point worse |
| Dartmouth -7.5 ½u | LOST 55-47 outright | stack +0.05 | 17 of 62 from the floor, 5 of 30 from three | -7.5 - the same |
| Mount St Marys +1.5 ½u | WON 71-66 outright | stack +0.05 | down 39-26 at the half, won the second 45-27 | +2.5 - a point worse |
| Cincinnati -24.5 ½u | WON 94-59 | stack +0.05 | 20 Bethune turnovers | -22.5 - 2 points worse |
| Drake -4.5 ½u | LOST 74-66 at Indiana St | stack +0.05 | out-rebounded them 39-31 (16 on the offensive glass) and shot 23 of 62 | -3.5 - a point worse |

Right by their rules: all ten. Pick audit: no flags. The card check's catches were the checker working (Saros's
numbers before he was confirmed, a line said twice, the 🔄 update lines about our own men cut from the write-up by
design, a Cornell turnover count that moved). No bug in a pick. The night-before stack's own judge (its number
against 8 AM, read at 40 rows): 19 rows, -0.21 points (4 better / 6 worse) - not at its size.

## 4. The lead tracker

`lt_crossed_out.txt`: 20 tags crossed a round size since 12/29. **At a stated judge: one.**

- **The college hoops home spread side in a league game before Jan 1 (a LEAD, 12/5; judge at 60: "52%+ covered =
  dead"): the first 60 graded 30-30, 50.0% (all 63: 33-30).** Not dead by its own line, and not the 45% the study
  found - no weight. Its window shuts on New Year's Day; it reads again next December.
- Round marks, none a judge: the tune-up spread side 117-88 at 205 (its 100 was read - the weight stays); the stack
  47-30 at 77 (judge 100); the weak-building visitor getting points 31-14 at 45 (judge 100); the threes-edge fade
  37-40 at 77 (judge 100); the NBA dog in the East's building 9-21 at 30 (judge 40); the first-half-moneyline pair
  at 45 (judge 100).

## 5. The ten reads (`s_today.py`, 53 cells; the rebuilt rigs on today's code, the close)

Each starts from a play on today's board. Novelty checked against SPORTS_FINDINGS first (the month / league-play /
bowl / late-season NFL splits were 12/28; the stack by number / month / weights 12/17-12/20; the favorite play by
site, by reason and by rest: never asked).

| # | question | the numbers | verdict |
|---|---|---|---|
| S1 | the 1u hockey favorite play, home against road (the Capitals are a road favorite) | home 31-15 +15.8%, road 62-32 +13.4% (the band: home -5.1%, road -1.4%) | nothing - no site rule |
| S2 | the play when the RAW own read sits 2+ points under the price (the Capitals: 54.5% against 58.7%) | 54-25, +16.6% | nothing - the weighed read is the right check |
| S3 | **the play by its named reason** | "the stronger team" the ONLY reason **15-14, -9.8%** (2018-22 12-8 / 2023-26 3-6, placebo 587 of 2,000); a rest reason on it **36-12, +29.6%** (6 of 6 seasons, placebo 6); any other set 42-21 +13.5%; the band with it as the only reason 1,010-866, -5.4% (2023-26 -10.9%) | **a LEAD + control** - 29 plays, not a size |
| S4 | the play by who had more time off | 20+ hours more 38-15 +23.7% (placebo 23); within 20 38-23 +6.2%; 20+ less 14-8 +10.6% | the rest reason again (S3) - no second weight |
| S5 | the hoops road dog at a read of 3 by its price (Lindenwood +206) | +100..+199 18-26 -7.1% (2 halves split); +200..+350 3-1 | too thin both ways - the road-3 ½u stays, its live judge (40) decides |
| S6 | the slot's dog inside a "trap" price band (off for the slot since 11/16) | trap on 16-18 +44.1%, off 65-63 +13.3% | the 11/16 call holds |
| S7 | the slot's dog on its own skid | lost its last 2+ 19-11 +43.9% (A 10-2 / B 9-9); every read dog on a skid -3.0% on 1,552 | nothing - the built cold dog is the read |
| S8 | the NFL study dog (5+) in the last three weeks (Week 18 is Sunday) | 8-5 (all road) against 46-62 +18.4% before; the final week alone 1-2; every dog late -7.4% | nothing to cut - the gate stands in Week 18 |
| S9 | the college football study dog (4+) in the bowls / the playoff | 6-5 (A 4-1 / B 2-4) against 100-115 +19.2%; every postseason dog -7.2% | nothing - 11 plays |
| S10 | the night-before stack: our number against 8 AM by the price we took | posted at -106 or shorter (a between-numbers price) -0.80 points on 5 (0 better / 3 worse); at -107 or longer 0.00 on 14 | a note for the rule's own judge at 40 - no rule off 5 rows |

**What was wired:** one tracker lead and its control from the 12/31 games (`sports_leads.DAILY_1230_FROM
"2026-12-31"`, None = off; never read by the board): "NHL favorite value play, 'the stronger team' its only named
reason (a LEAD)" and "... another named reason on it (the lead's control)". Judge the pair at 30 graded on the first
line: under 0 with the control 10+ points of ROI over it = a Fable sizing read for that play at ½u; at or over the
control = closed. **No weight, no size, no gate moved.** The size tiers are untouched (½u / 1u / 2u / 3u as the 12/28
units study left them).

## 6. Switches

| switch | value | off |
|---|---|---|
| `sports_data.TWIN_FROM` | "2026-12-30" | None |
| `sports_data.DTD_SPACED` | True | False |
| `sports_leads.DAILY_1230_FROM` | "2026-12-31" | None |
| `sports_test._suite_guards()` | on in the runner | - |

Tests: `test_daily_1230_*` (four), above the runner block.

## 7. NOT VERIFIED LIVE

- The twin drop against a live ESPN payload: built on the one pair in the file. Check the next run's log for
  "listed twice by ESPN" on Akron @ UMass and that the game grades once.
- "Day To Day" on the live pro pages (sports sites are blocked from this machine): the next run's line should read
  about 97 of 97 NBA men, with no 'Day To Day' in the unread words.
- The lead's tags log from the 12/31 games - nothing graded yet.

## 8. Proposed CLAUDE.md bullet (NOT added - paste above "ONLY PRODUCTIVE STUDIES")

- 👯 A GAME LISTED TWICE IS ONE GAME, AND 🧨 A TEST NEVER READS THE WORLD (12/30 daily studies - the board check and the suite scan; results/studies/daily_1230/README.md; tests test_daily_1230_* (four)): (1) 👯 ESPN hung a second id on Akron @ UMass (12/30) with no price; both rows sat in the game file, the slate check called the copy "a small-school game the books skip", and two finals would have counted the night twice in every record and box average. From the 12/30 games the same league, home team, road team and start minute is ONE game - the final row, else the priced one, else the older id (sports_data.TWIN_FROM / drop_twins / TWINS, None = off); the file keeps both rows, the slate check says "listed twice". A doubleheader and the teams the other way round are two games. Facts only - never a pick, a price or a size. (2) 🔁 The pros' second injury source reads "Day To Day" with spaces (sports_data.DTD_SPACED - 34 NBA and 14 hockey men a day went unread) as the report's own word, unsure, never out; the NFL page's "Injured" stays unread and that source stays quiet. (3) 🧨 THE TEST SUITE: the hourly run went red for five hours on 12/30 because a test read the live box scores and the real clock. The runner now refuses every real request before a socket and names the test that tried (sports_test._suite_guards; three tests had been reaching Action Network, Yahoo, Bovada and Kambi), and the stale-note check never drops a fixture's row without a fixed `now`. A new test hands the engine its own `now`, its own games and its own boxes; a new dated switch is nulled in the runner for the older tests. (4) STUDIED 12/30, never re-run without new games: the 1u hockey favorite value play needs no home / road rule (31-15 / 62-32) and no raw-own-read rule (54-25 with the own read 2+ points under the price); the college hoops slot's trap band, its dog on a skid, the NFL study dog in the last three weeks (8-5) and the college football study dog in the bowls (6-5) are nothing to cut. ONE TRACKER LEAD + ITS CONTROL from the 12/31 games, never read by the board (sports_leads.DAILY_1230_FROM): the hockey favorite value play whose ONLY named reason is "the stronger team" (15-14, -9.8% on the nine-season rig; with a rest reason on it 36-12, +29.6%) - judge the pair at 30 graded: under 0 with the control 10+ points over it = a Fable sizing read for that play at ½u; at or over the control = closed.
