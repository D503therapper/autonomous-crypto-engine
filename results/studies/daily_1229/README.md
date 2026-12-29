# 12/29 daily studies

The daily routine - the board check, yesterday's picks, the lead tracker and the day's ten reads - under the standing
bar. Every open call is decided here and wired; nothing in this file is a question.

**In one line:** **TODAY: ⭐ PREDATORS +120 2u (THE HOCKEY DOG OF THE DAY), FLAMES -125 1u (THE FIRST LIVE 1u HOCKEY
FAVORITE VALUE PLAY), BAYLOR -37.5 1u (THE SPREAD STACK) AND SEVEN EARLY-BOX PLAYS; NO MAX PLAY, NO LEAN - ALL BY
TODAY'S RULES. FOUR BUGS FIXED: (1) BAYLOR POSTED ON A PRICE WITH NO TIME ON IT - ACTION NETWORK'S FILL WROTE IT THE
DAY BEFORE AND NEVER RE-READ IT, SO THE PRICE-AGE CHECK HAD NOTHING TO READ (THE SECOND SOURCE HAD -36.5); (2) THE NEW
SECOND INJURY SOURCE READ "NFL: 32 TEAMS (0 MEN)" ALL DAY AND WAS MARKED OK - NOW QUIET, WITH WHAT THE PAGE COUNTS;
(3) "(NOT COUNTING THE X GAME)" SHOWED TWICE ON AN EARLY ROW; (4) THE NAME MATCH TOOK OREGON'S WR DAKORIEN MOORE FOR
THE QB DANTE MOORE ON THE OUT LIST. YESTERDAY 3-2, +0.50u. THE TRACKER: NOTHING REACHED A STATED JUDGE. TEN READS
(57 CELLS): NO NEW WEIGHT; ONE LEAD - THE HOCKEY SMALL FAVORITE ACROSS A SECOND-NIGHT TEAM THAT WON BIG THE NIGHT
BEFORE (THE FLAMES' SPOT).** No posted pick, price or size changed.

Tests (five new, in `sports_test.py`, beside the pre-board `test_daily_1229_board_check_a_power_play_line_*`):
`test_daily_1229_a_price_only_action_network_gives_is_re_read_and_dated_and_an_undated_price_is_never_a_pick`,
`test_daily_1229_a_pro_injury_page_with_every_team_and_not_one_man_read_is_quiet`,
`test_daily_1229_board_check_the_games_left_out_note_shows_once_on_an_early_row`,
`test_daily_1229_two_men_the_box_scores_both_hold_are_never_one_man`,
`test_daily_1229_the_hockey_small_favorite_across_a_second_night_team_off_a_big_win_is_a_lead_and_moves_nothing`.

Data on disk only. No paid odds pulled. This machine cannot reach the injury feeds or the sports sites. The task
asked for parallel Fable subagents for the ten reads; this session had no tool to start one, so all ten ran here.

## 1. The board check (12/29)

100 games on the Pacific day. `board.py` -> `board_out.txt`; `shown.py 2026-12-29` -> `shown_out.txt`;
`early_shown.py` -> `early_shown_out.txt`; `pred_parts.py` / `pred_hits.py` -> the Predators' score, part by part.

| what | check |
|---|---|
| ⭐ Predators +120 **2u**, the Dog of the Day | posted at the 8:00 AM board (16:00Z), not later. Dog score **6.01** against the gate of 6: out-hitting team +2, the shot-share gap +3, the goalie-form edge +1, own read +0.51 over the no-vig, -0.5 (lost in overtime last), -0.5 (out-shot). 2u = the hockey Dog's size at +100..+150; the ⭐ sits on a 2u Dog at +150 or shorter (best_2u). **No 💎 and no 3u: right** - both teams played 12/28, so it is not the rested-dog-against-a-back-to-back spot. The second source +118 |
| why it was 4.0 on the 5:38 AM preview | the Predators sit EXACTLY on the top-quarter line for hits (8th of 32). At 5:38 AM only some of the 12/28 box scores were in: the line was 3.1 a game and they were under it (score 4.01). With every box in, the line is 2.7 and they are on it (+2 -> 6.01). By the rules as built - the board read the complete boxes; the preview did not |
| the Predators' goalie +1 | it stands on the Lightning's Dennis Hildeby reading .909 over "5 starts" - the fifth is his 18-of-19 night in RELIEF on 12/28 (Vasilevskiy was pulled). Our box keeps one goalie a night (the one who faced the most shots). Without that night the edge flips and the score is about 3. **Study S1 below asked whether a relief night spoils the weight: it does not** - so the weight was measured the way it ran today, and the play is by its rules |
| Flames -125 **1u**, the hockey favorite value play | the first live 1u under `NHL_FAV_1U_FROM` (the log: "the 12/28 size - was ½u; weighed read 0.566 vs 0.556 needed"); reason "opponent on a back-to-back" - true, the Sharks won 5-0 at the Jets on 12/28 |
| Baylor -37.5 (-110) **1u**, the spread stack | stack +0.07 on three weights, stamp stack_1u. Card facts true (Miss Valley St lost 93-55 at Texas Tech on 12/28). **The second source did NOT confirm: Action Network -36.5 (-115) - and the game's price carried no time stamp** (BUG 1) |
| the early box | over 145.5 1u (altitude), UTSA +21.5 1u (stack +0.05 on four weights, stack_1u), Maryland -20.5 / Mount St Marys +1.5 / Drake -4.5 / Dartmouth -7.5 / Cincinnati -24.5 at ½u (two weights each). Night-before against the 8 AM number: -0.22 points on 9 (its judge reads at 40) |
| the max play is 3u | no max play today (no hockey Dog on the rested-vs-back-to-back spot, no college hoops max-play favorite) - nothing to stamp; the label is nowhere on the board. Right |
| the NFL study gate | no NFL game today. The bowls: Houston +160 (score -2.5), Oklahoma St +130 (-6.0), East Carolina +440 (past +350) - nothing clears, by the rules |
| the NBA Dog gate of 3 | no NBA dog at 3+ today; the floor: no play (the dogs wait on questionable key men, sit under 0 or past +199). Right |
| a lean anywhere | none |
| pick check / slate check | 3 checked, 0 held; 100 games, 71 looked at, no problems |
| the second injury source | NBA 30 teams (74 men), NHL 32 teams (93-94 men), **NFL 32 teams (0 men), marked OK** (BUG 2). The NBA page gave only "Out" rows all day - no questionable man - which may be the same reader gap in a milder form (not verified here) |

### BUG 1 - Baylor posted on a price nobody had dated (fixed; the pick stays)

ESPN never priced Baylor / Mississippi Valley St. Action Network's fill (`sd.attach_an`) writes a blank game ONCE and
never reads it again before the game, and it writes no `odds_time`. The pick check's price-age rule reads `odds_time`,
found none and said nothing; the play posted at 8 AM on the number of the day before (-37.5) while the consensus was
-36.5 (-115). 114 of this season's 2,231 priced college hoops games are filled this way (the buy games - Auburn,
Tennessee, Kentucky, Texas Tech today). Fix: (a) a PRE-game price only that fill gives is re-read on every run and
stamped with the time (`sd.AN_PRE_REFRESH`; ESPN's own price is never overwritten - the fill keeps a mark of its own
stamps in the sync state); (b) from the 12/30 Pacific games a pick on a price with no time on it fails the price
check like a stale one (`sports.PRICE_DATED_FROM` / `price_undated`). A check before the post - Baylor -37.5 1u
rides as posted.

### BUG 2 - "nfl second injury source: 32 teams (0 men)" marked OK (fixed)

The pro pages' first live day. The NFL page placed all 32 teams and read not one man - in Week 17 - and the source
was counted as having answered, so the 12/28 rules (one source = no card argument, two that disagree = no lift) read
the feed as "the second source has nobody". A whole league with nobody listed is a page we cannot read. Fix
(`sd.PRO_EMPTY_QUIET`): every team placed and no man read = QUIET (the feed's word stands alone and the health line
says so), and the run log now prints how many men the page itself counts ("(N)" in each team's header) against how
many we read, and the status words on player rows the reader does not know - so the next run's log shows what the
NFL page says. The words were NOT guessed into the reader from here.

### BUG 3 - the games-left-out note twice on an early row (fixed)

Dartmouth -7.5 (the night-before stack): "(not counting the Texas Tech and Notre Dame games)" under the why line and
again under the next fact line. The board cards say it once (11/24); the early row's lines went straight to the page.
`sports_early._note_once` (switch `EARLY_NOTE_ONCE`) runs the same once-a-card rule over the why line + the fact lines.

### BUG 4 - two men, one name match (fixed - STATUS's open "name-match bug")

Oregon's QB Dante Moore on the out list matched WR Dakorien Moore (same last name, both first names start "Da") - the
fuzzy match is meant for spellings. `sports_absences.match(..., known=)` (switch `SAME_MAN_KNOWN`): two names the
team's own box scores both hold are two men. On the real Alamo Bowl rows the penalty names nobody falsely now.

A note, not a bug fixed today: the graded 12/28 Lightning card's check says "Dennis Hildeby started" - Vasilevskiy
started and was pulled. The one-goalie-a-night box says the man with the most shots against. S1 says the WEIGHT does
not suffer from it; the card word on a graded game is the box's.

## 2. Yesterday's picks (12/28): 3-2, +0.50u

`yday.py` -> `yday_out.txt`, `yday_box.py` -> `yday_box_out.txt`.

| pick | what the engine read | what happened | the close |
|---|---|---|---|
| Lightning +180 ½u, the daily floor | dog score 2.42, 34.7% against a market 34.3%; one reason - "sharp money moving this way" | LOST 6-2 at the Hurricanes - out-shot 31-17, 18 giveaways; O'Reilly, Hagel and Guentzel were ruled out after the post | closed +195: 1.8 points better than we paid |
| Red Wings +120 ½u, the floor's second play (8:21 AM) | dog score 2.49; one reason - "opponent missing key players" off a Sabres goalie who is not the #1 (the 12/28 KEY_TRUE fix) | WON 6-2 at the Sabres | closed +105: we beat it by 3.3 points |
| Mississippi St -18.5 (-111) ½u, the spread stack | stack +0.05 on two weights, posted the night before | WON - 89-67 over Campbell (by 22) | closed -18.5: level |
| Washington -14.5 (-110) ½u, the spread stack | stack +0.05 on two | WON - 85-64 over Cornell (by 21) | closed -16.5: 2 points better |
| Washington St +20.5 (-107) ½u, the spread stack | stack +0.05 on two | LOST - 86-63 at LSU (by 23) | closed +19.5: a point better |

By their rules all five were right to post. The Lightning lost three forwards between the post and the puck - news,
not a read; the card said so with 🔄 lines. The Red Wings won on a reason the engine no longer accepts (fixed
yesterday for the next play). Pick audit flags: none. No new bug off the five.

## 3. The lead tracker

`lead_tracker.py`, `lt_crossed.py 2026-12-28`, `lt_judges.sh` -> `*_out.txt`. **Nothing reached a stated judge since
12/28.** Round marks short of one:

- the hockey goalie lead (the favorite's goalie NOT its #1) 13-28, -27.5% at 41 against its control 44-60, +2.7% at
  104 - running the opposite way from the study; its judge reads both at 100.
- the NBA second-night -1's judge 9-24, -14.4% at 33 (judge 60); the NBA dog facing a team that shuts the paint
  12-28 at 40 and the paint dog 12-19 at 31 (60 each); the hockey top-fifth special-teams dog (fade) 6-14 at 20 (60).
- "football dog, key player out (fade)" 13-27 at 40 - no stated judge; it logs.
- the NBA top-minutes-man-sat -1: 19-44 at 63 - judged 12/28, it stays.
- the spread stack live: 44-26 on 70 (its judge at 100).

## 4. The day's ten reads (`s_today.py` -> `s_today_out.txt`)

What is new: the 12/28 rigs (hockey / the NBA / football, nine seasons on today's code) joined for the first time to
the PLAYER boxes that hold BOTH goalies of a night (2021-26), the team boxes (hits) and the schedule - each read
comes off something on today's board. None is in the 12/28 tables or in SPORTS_FINDINGS. The close, flat 1u, wins
against the no-vig close, halves, seasons, a point worse, a price-matched placebo of 2,000. **57 cells fixed before
the run - about 3 clear |z| 2 by luck.**

| # | the read | the answer | what it does |
|---|---|---|---|
| S1 | the hockey goalie-form edge when a split / relief night sits in the goalie's window (the Predators' +1) | the +1 (the favorite's goalie is the hot one): 920-1,391, -0.9% against -6.4% for every dog (placebo 14); with a split night in his window 233-343, +1.7%; clean 687-1,048, -1.8% - no worse. When counting EVERY appearance takes the edge away: 246-388, -4.6%, the halves flipping (-19.2% / +5.1%). The board's Dog / runner-up carrying the +1: 147-134, +22.6%; with a split night in it 42-34, +33.0% | nothing - the one-goalie-a-night box does not spoil the weight; no rebuild of the goalie form |
| S2 | the out-hitting +2 by how far inside the top quarter (the Predators were 8th of 32) | rank 1-4 -5.1% on 796, rank 5-8 +1.4% on 769, 9-12 -13.1%, 13-24 -5.5%, 25-32 -12.5%; the last two inside the line -5.9%, the first two outside -13.5% - no slope, and the top four are at the base | nothing - the line stays where it is; no "deeper in = more" |
| S3 | the gated hockey Dog on its OWN second night (both teams played 12/28) | rested 291-294, +15.2% (both halves, 8 of 9 seasons); on a second night 23-28, +2.9%; both on a second night 11-8; the favorite rested 12-20, -12.6% (30 of the 32 in the first half) | nothing - 51 bets; a watch: the gated Dog on a second night against a rested favorite |
| S4 | the dog facing a favorite on a losing streak (the Lightning had lost 4 straight) | lost 1-2: -3.2% on 2,940; lost 3: +4.2% on 447; lost 4+: 138-202, -4.5% (the halves flip); the gated Dog against a favorite off a WIN 130-103, +27.2% | nothing - the favorite's skid is in the price |
| S5 | LIVE: our posted price the second source did not confirm (Baylor) | board plays not confirmed 11-10, -0.4u on 13.5u; confirmed 46-54, -13.5u on 86.5u; early 1-1 / 17-13 | nothing - the flag is not a fade; it stays a flag (BUG 1 is about the price's AGE) |
| S6 | the NBA Dog of the Day by month (the gate of 3 is live from today) | Oct-Dec 51-56, +14.1%; Jan-Feb 26-22, +30.5% (7 of 8 seasons); Mar-Apr 27-33, +4.8% | nothing - no month to sit out |
| S7 | the NBA favorite play by month | Oct-Dec 34-19, +11.1%; Jan-Feb 69-43, +6.2% (first half -5.9%); Mar-Apr 30-9, +33.5% (both halves, 7 of 7, placebo 4) | nothing - 1u stays; 39 bets is no size |
| S8 | the NFL dog on its studies (5+) in a DIVISION game (Week 18 is all division games) | division 12-11, +41.5% (3-6 / 9-5); not 42-57, +22.3% (both halves) | nothing - the study gate needs no division rule for Week 18 |
| S9 | the hockey favorite value play by what the team across did last night (Flames: the Sharks won 5-0) | the dog across rested 55-33, +7.1%; **on a second night 38-14, +26.2% (placebo 16; its first half is 7 plays)**; that team WON last night 29-9. **Every favorite -150..-101 across a second-night team that won by 3+: 122-79, +8.8% (z +2.2, +9.6% / +7.8%, 6 of 9 seasons, a point worse +6.8%, placebo 48)** | a tracker LEAD (below); no weight, no size |
| S10 | the dog facing a favorite that used two goalies its last game (the Lightning pulled Vasilevskiy) | 104-156, -3.8% on 260 (-19.8% / +5.6%) - nothing; inside 29 hours 12-11 | nothing |

**The lead (S9).** The market marks a tired team up when it just won big. A hockey favorite -150..-101 whose opponent
played inside the 29-hour clock and won that game by 3+: 122-79 where the close expected 106.8. NOT a weight: 57
cells today, the cell is a second cut of the built "opponent on a back-to-back" reason, and the value play's own
half of it is 52 plays. From the 12/30 games `sports_leads.DAILY_1229_FROM` / `NHL_FAV_VS_B2B_WINNER_TAG` logs it:
at 60 graded, +8% or better = the five checks for a +1 on that favorite's read; under 0 = closed. Never read by the
board.

**The size tiers** (no size moved today; the held-out records are the 12/28 review's): ½u +3.7%, 1u +15.1%,
2u +18.2%, 3u +21.4% at the close. Today's board holds one of each of ½u (five early stacks), 1u (Flames, Baylor,
UTSA, the altitude over) and 2u (Predators), each on its own cell.

## 5. What got wired

| switch | what | off |
|---|---|---|
| `sports_data.AN_PRE_REFRESH = True` | a pre-game price only Action Network gives is re-read every run and time-stamped | False |
| `sports.PRICE_DATED_FROM = "2026-12-30"` | a pick on a price with no time on it fails the price check | None |
| `sports_data.PRO_EMPTY_QUIET = True` | a pro injury page with every team and not one man read is quiet; the log says what the page counts and the words it did not know | False |
| `sports_early.EARLY_NOTE_ONCE = True` | the games-left-out note shows once on an early row | False |
| `sports_absences.SAME_MAN_KNOWN = True` | two names the team's box scores both hold are never matched as one man | False |
| `sports_leads.DAILY_1229_FROM = "2026-12-30"` | the lead's tag (the hockey small favorite across a second-night team off a 3+ goal win) | None |

No weight, no size, no gate moved. No posted pick, price or size changed.

## 6. Not verified live

- The real NFL injury page's layout and status words - this machine cannot reach it. The next run's log line
  ("nfl second injury source: ... THE PAGE COUNTS X MEN, Y READ" / "status words the reader does not know") says what
  to teach the reader. The same line will show whether the NBA page's missing questionable rows are the same gap.
- `AN_PRE_REFRESH` on a live Action Network answer (tested on built rows only): the first run's games file should
  show `odds_time` on the buy games ESPN does not price.
- The early row's note on the live page (checked on the stored Dartmouth row through `_cc_lines`).
- The injury feeds: every hold / second-source check here read the files on disk.

## 7. The CLAUDE.md bullet (NOT added - paste it above "ONLY PRODUCTIVE STUDIES")

- 💲 A PRICE NOBODY DATED IS NEVER A PICK, AND 🔁 A PAGE WITH NOBODY ON IT IS A PAGE WE CAN'T READ (12/29 daily studies - the board check; results/studies/daily_1229/README.md; tests test_daily_1229_* (five)): (1) 💲 Baylor -37.5 1u (the spread stack) posted at 8 AM on a number Action Network's fill wrote the day before with no time on it - ESPN never priced the game, the fill wrote a blank game once and never re-read it, and the pick check's price-age rule had no odds_time to read (the second source had -36.5 (-115)). A pre-game price only that fill gives is re-read every run and stamped (sports_data.AN_PRE_REFRESH - ESPN's own price is never overwritten), and from the 12/30 games a pick on a price with no time on it fails the price check like a stale one (sports.PRICE_DATED_FROM / price_undated, None = off). A check before the post, never a posted pick. (2) 🔁 The pro second injury source read "nfl: 32 teams (0 men)" all its first day and was marked OK: every team placed and not one man read = QUIET (sports_data.PRO_EMPTY_QUIET), the log says how many men the page counts against how many were read and the status words the reader does not know - never guessed into the reader. (3) The games-left-out note shows once on an early row (sports_early.EARLY_NOTE_ONCE); two names a team's own box scores both hold are never one man (sports_absences.SAME_MAN_KNOWN - Dante Moore / Dakorien Moore). (4) STUDIED 12/29, never re-run without new games: the one-goalie-a-night box does NOT spoil the hockey goalie-form weight (the dog carrying the +1 with a relief night in the window +1.7% on 576 against -1.8% clean; the gated Dog 42-34); the out-hitting +2 has no slope inside the top quarter; the favorite's losing streak, the favorite that used two goalies its last game, the NBA Dog / favorite play by month, the NFL study dog in a division game and a price the second source did not confirm (live 11-10) are nothing. ONE TRACKER LEAD from the 12/30 games, never read by the board (sports_leads.DAILY_1229_FROM, NHL_FAV_VS_B2B_WINNER_TAG): the hockey favorite -150..-101 across a team on its second night that won by 3+ the night before (122-79, +8.8%, both halves, placebo 48 of 2,000; the favorite value play across any second-night team 38-14) - judge at 60: +8% or better = the five checks for a +1, under 0 = closed.
