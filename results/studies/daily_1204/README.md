# 12/4 daily studies

The owner's daily routine: the board check, yesterday's picks, the lead tracker and ten NEW studies.

**In one line:** the board's one play is inside every sizing and price rule (FDU +100 ½u, the floor's college hoops
fallback on a thin Friday) - and the check found **one real card bug**: the FDU card held "0-4 on the road for
Lafayette" against them when all four were at teams rated above FDU (the Oakland card once more), fixed at the root
with a test. Yesterday went **1-1, +1.2u** on the board and **3-0, +2.71u** in the early box. The tracker judged one
built weight at its own stated rule: **the -2 on the turnover-prone college hoops small favorite comes off from the
12/5 games** (33-27 live, the faded favorites are not losing). Today's ten studies finished yesterday's theme (the
card's 🧭 schedule lines against the price) and asked the price about the last game against the NUMBER: **nothing
clears the five checks in a band the engine bets - no new weight.** The day's real finding is in football - a
college team that **won and did not cover** is under-priced the next week, a team that **lost and covered** is
over-priced - and it goes on the tracker as leads with the pros' upset victim. **No posted pick, price or size
changed.**

Prices: ESPN's close at its own juice, regular season, what a team did before tonight (no look-ahead), every cell
fixed before the run (the follow-up cuts are marked as follow-ups). 2018-26 (train 2018-21 / held 2022-26); every
side cell is read as WINS AGAINST THE NO-VIG PRICE with a PRICE-MATCHED placebo (2,000 random sets, the same count
out of each 25-cent price bin) and ESPN's open (2023-26) as the second price. S6 reads the paid football history's
FIRST FAIR number (`tools/early_football_study.py` ready_at / fair, 2020-26) - read off the files on disk, **nothing
pulled or re-pulled**. College hoops is D1-vs-D1. **About 900 cells were cut (759 in the ten + the two control
tables) - about 40 clear |z| 2 by luck, and a placebo of 1 in 2,000 turns up by luck about once every other day.**

**Not re-run (checked first with `seen.py`, the box columns with `fields.py`):** everything in the 12/3 and earlier
lists. Dropped today because answered before: a skater's hat trick / a man's 30- or 40-point night (11/28), the
pulled goalie, the special-teams night (11/26), the conference title game and its rematch (11/27 - a watch), every
bowl question incl. the bowl line move (11/29), the NBA Cup, the consolation game (11/1, 11/21), division games,
slate size (11/4), common opponents, the record against winning teams in the pros (11/24), ATS form as a streak,
the season series, blown leads, the mini-bye (11/12), the dome team in the cold. **Could not be run:** the FCS
playoffs (eight second-round games are on Saturday's slate - the files hold no priced FCS playoff game before this
season); college hoops games AT Hawaii (unpriced in the files - only the first game back could be read).

## 1. The board check (12/4)

| pick | size | check |
|---|---|---|
| ⭐ FDU +100 vs Lafayette (the daily floor's college hoops FALLBACK, dog score 2.46) | ½u | college hoops sits out the floor and is taken only when the board would otherwise carry no unit play - at 8:00 it carried none (2 NBA games, 4 hockey games with four sides held by the "2+ men out" rule, college football sits out the floor); a named reason; the weighed read 50.3% against 50.0% needed - the ⭐ is the board's biggest play at its own size (11/24), ½u stays ½u; no second source lists the game (flagged, never held) |
| Buffalo +185 (an early play, posted 11/27 for Saturday's MAC title game) | ½u | open, not today's game |

One pick a game, nothing past -150 / +350, units on every pick, no Friday NFL, `slate_check.json` 32 games / 29
looked at / no problems, `pick_check.json` all passes, the card audit clean. The 12/3 hold fix is live and working:
`model.json` "hold_seen" carries the four held hockey sides; nobody blinked today, so the first "a hold needs two
clean reads in a row" log line is still to come.

**What the check found - one bug, fixed with a test. It touches no pick, price or size.**

**THE OAKLAND CLASS, THE ROAD RECORD** (`card_dbg.py`). The FDU card as posted: "🧳 0-4 on the road for Lafayette."
True - and the four were at Butler (rated 1,583), Saint Joseph's (1,670), St Bonaventure (1,649) and Syracuse
(1,611); FDU are rated 1,402. The 11/16 rule ("a record with a loss to a team rated above us in it is never held
against that team") covered the overall record, the skid, the last loss, the last 3 / 10 and the season scoreboard;
THEIR home / road record still went on the card and into the pool for the line under the pick. Now
(`sports_breakdown_v24.SITE_FAIR` / `site_unfair`): in college a bad home / road record of theirs with a loss to a
team rated above us in it is no line - the body line and the why-map both. A record made against teams rated below
us, a pro league and a neutral floor read as before. The card rebuilt: the 🧳 line is gone and the spare "💯 FDU's
top scorer Bol Agu is putting up 16 a night lately" takes its place - seven fact lines. Breakdown VERSION 91: the
open cards are written again on the next run; the pick, price and units never move.
Test `test_daily_1204_board_check_a_road_record_run_up_at_better_teams_is_never_held_against_them`.

**Said plainly, no change made:** "🏟️ FDU takes care of home: 4-0" and "won 4 in a row (6-3)" each count two wins
over non-D1 schools (City College, VTSU Randolph). Both are the team's true record and the card check re-reads a
record whole; the D1-only reads (the last 3, the box lines, the 🧭 line) are D1-only already. The card's lead - "the
D1 teams Lafayette beat won 9 of 26" - is S1 below: against the price that line says nothing either way.

## 2. Yesterday (12/3): the board 1-1, +1.2u; the early box 3-0, +2.71u

| pick | result | how it was decided | the read | the close |
|---|---|---|---|---|
| UC Davis +170 1u (the dog slot, read 4, a true road dog, posted 8:37 AM) | WON 98-95 at N Dakota St | down 51-42 at the half, 56-44 after it | the read stood on "the favorite lost its last" + a defense-first team - and it won a 98-95 game: the defense reason did not decide it | posted +170, closed +180 - the close was 1.3 points better |
| Red Wings +124 ½u (the daily floor, dog score -0.02) | LOST 4-0 at home to the Avalanche | 0-1, 0-3, 0-0 - shut out by Scott Wedgewood | the weighed read 41.8% against 44.6% needed (inside the floor's 3 points); **the play posted in the one run its injury hold was missing** (12/3's bug 1 - fixed from the 12/4 games) | posted +124, closed +114 - beat it by 2.1 points |
| ⛰️ Over 147.5 (-107) 1u Idaho @ N Colorado | WON 76-74 = 150 | 2.5 over | Greeley, 4,675 ft | closed 149.5 - beat it by 2 |
| ⛰️ Over 141.5 (-110) 1u Montana @ N Arizona | WON 80-62 = 142 | by half a point | Flagstaff | closed 137.5 - 4 points the wrong way |
| ⛰️ Over 153.5 (-115) 1u Idaho St @ Southern Utah | WON 86-70 = 156 | 2.5 over | Cedar City | closed 149.5 - 4 points the wrong way |

**The audit:** no pick flags, no live bets. Beat the close on 2 of 5 (the Red Wings, one over). Nothing new to fix:
the one thing that was wrong is how the Red Wings got on the board, and the 12/3 fix covers the next one. The two
overs whose number fell 4 points are not a pattern - all 12 altitude overs so far beat the close 8 times, sit on it
on average (+0.04 points) and are 7-5, +1.3u at 1u (judged at 50).

## 3. The lead tracker (lead_tracker.py, lt_small.py, lt_crossed.py, lt_tag.py)

**One built weight judged at its own rule - it comes off.** "college hoops small fav, turnover-prone (fade)" is the
record of the 11/3 weight (-2 points on the weighed read of a turnover-prone -150..-101 favorite), and the weight
carried its judge from the day it was built: *at 50 graded, the faded favorites at or above -4.2% = the weight comes
off.* It passed 50 unread: **the first 50 graded 29-21, +6.2%** (the prices expected 27.3 wins), all 60 to 12/3
33-27, +1.0% (4-10 in December after a 29-17 November). The faded favorites are not losing to their price. From the
12/5 Pacific games the -2 and its reason line are off (`sports.NCAAB_TO_FAV_OFF_FROM`, None = as built); the stamp
and the tag keep logging so the record runs on. It only ever lowered a favorite's read: off, the favorite slot / the
college max play read those favorites 2 points higher again. Back on = the five checks on new games.
Test `test_daily_1204_the_turnover_prone_favorites_weight_comes_off_at_its_judge_from_the_12_5_games`.

Nothing else raised or cut. No tag at 100+ graded is clear and steady: money 10+ over tickets -3.1% on 675, reverse
line move -4.2% on 406, 70%+ of tickets -1.0% on 362, the side lucky from three +5.1% on 328, the new-look dog in
games 6-10 57-68 +22.3% on 125 (z +1.7), hockey favorites weighed up 95-55 +0.1% on 150. Loud and small, left
alone: the tune-up spread side 48-26 +23.8% on 74 (the built weight, judged at 100), the football dog the re-based
check drops 12-41 (the rule working), the college payback side 16-27 on 43. Crossed 30 with no judge of its own:
the slow-starting NBA / NHL dog 12-19 +6.8% on 31. **Still one to read at its judge:** "college hoops road dog,
first game back from a neutral site (fade)" - the built 11/5 -2's own tag - 15-20, +17.1% on 35 (fifteen to its
50). Judged-small tags: the paint dog 7-4, the dog facing a paint team 3-9, the spread stack play 8-5, the deep
team's two spread records 7-6 / 5-7.

## 4. The ten studies

| # | study | verdict | the number |
|---|---|---|---|
| S1 | College hoops, 🧭 THE SOFT WINS: a team whose D1 wins came over teams that win 40% or less (the FDU card's lead) | DEAD against the price (a watch against the spread) | the dog facing one 642 of 1,726 where the close expected 634.3; the spread side facing one (1-4 teams beaten) -6.8% on 7,420 against -4.5% |
| S2 | College hoops, 🧭 THE TOUGH LOSSES: a team whose every D1 loss came to a winning team | WATCH | the dog facing a team with 3+ such losses 1,008 of 3,115 against 1,076.7 (z -2.6), -10.8% (placebo 53 of 2,000) - the first half sits on the dog base |
| S3 | College hoops, 🧭 THE FLOP NIGHT: a 7+ favorite earlier this season that came up 10+ short | DEAD - the line sells nothing | the dog facing one 2,719 of 8,065 against 2,820.6, -8.4% (worse than the average dog, not better) |
| S4 | NBA / college hoops / NFL / college football, WON AND DIDN'T COVER - LOST AND COVERED (the last game) | **LEADS (six tags) - football** | college football: the team that won without covering won 822 of 1,350 against 783.1 (z +2.5) and covered 53.9% (placebo 1 of 2,000); the NFL team that lost and covered 129 of 351 against 146.8 (z -2.1), covered 44.7% |
| S5 | NBA / NHL / college hoops, THE SCHEDULE THAT AGED: what the teams we played have done since | DEAD | the dog whose schedule aged well: NBA 71 of 172 against 61.3 (the halves +21.5% / +2.8%), hockey 54 of 135 against 53.5, college 929 of 2,600 against 931.9 |
| S6 | NFL / college football, THE FIRST FAIR NUMBER (the paid history): does the early line over-react to last week? | No - the early number carries S4's lead, the close does not correct it | the college dog off a win that didn't cover 100 of 238 against 82.6 at the first fair number (+16.6%), +14.2% for the same sides at the close |
| S7 | College hoops / football, THE ISLAND: the trip to Hawaii | DEAD (thin) | Hawaii on the mainland ATS -24.1% on 48; the college hoops team in its first game back from Honolulu ATS -19.4% on 64 |
| S8 | NBA / NHL / college / NFL, THE UPSET VICTIM: lost its last game outright as a big favorite | **LEADS (three tags) - the pros** | hockey: the victim won 416 of 694 against 392.1 the next time out (z +1.9, 8 of 9 seasons); NBA: the small favorite facing one 57 of 131 against 69.5 (z -2.2). College football runs the OTHER way (77 of 175 against 94.3 - a watch) |
| S9 | NBA / NHL, THE STANDALONE NIGHT: one or two games on the whole card | DEAD | NBA dogs 31 of 86 against 32.0, hockey dogs 93 of 218 against 85.5; the over -8.1% on 104 / -9.5% on 251 |
| S10 | NHL, THE GOALIE AGAINST THIS ONE TEAM: tonight's starter's save % in his earlier starts against them | DEAD | the dog whose goalie "owns" them (.930+ in 3+ starts) 352 of 833 against 334.4; the dog whose goalie gets lit up 347 of 899 against 355.2 |

## S4 / S6 - the last game against the number (s_today.py s4 s6 -> s_follow.py f4)

**What was asked.** The engine reads the last game by its score (won / lost, by how much) and its cards never say
the spread. The market grades a team on whether it covered. Nobody had asked what the two together say: a team
that WON and did NOT cover, a team that LOST and COVERED. Four cells a league, fixed before the run.

**College football, one row a team-game, every price (f4 - the follow-up table):**

| what the team did in its last game | n | won | the close expected | z | covered next | flat ATS | placebo (ATS) |
|---|---|---|---|---|---|---|---|
| won and covered | 3,955 | 2,229 | 2,238.8 | -0.4 | 49.0% | -6.6% | |
| **WON and DID NOT COVER** | **1,350** | **822** | **783.1** | **+2.5** | **53.9%** | **+3.0%** | **as good 1 of 2,000** |
| ... FBS against FBS only | 1,194 | 711 | 682.0 | +2.0 | 54.2% | +3.5% | 2 of 2,000 |
| lost and covered | 1,180 | 465 | 487.2 | -1.6 | 48.5% | -7.5% | |
| lost and did not cover | 3,707 | 1,665 | 1,664.9 | 0.0 | 50.4% | -3.8% | |

Both halves (288 against 280.5 in 2018-21, 534 against 502.6 in 2022-26; ATS +3.3% / +2.9%), 6 of 9 seasons over
the price. It is the win that came close to the number (missed it by under 7: 447 of 705 against 411.3, z +3.2),
stronger at home (covered 55.6%) and from November on (55.8%). The market marks a team down for the cover it
missed; the scoreboard knew better.

**In the engine's bands:**

| college football, the close | n | won | expected | z | flat | 2018-21 / 2022-26 |
|---|---|---|---|---|---|---|
| every dog +100..+350 | 3,554 | 1,252 | 1,219.7 | +1.2 | -2.0% | |
| the team itself as a dog | 351 | 136 | 121.7 | +1.6 | +7.7% | 55 v 46.9 / 81 v 74.8 - a price-matched set as good 158 of 2,000 |
| the dog FACING one | 441 | 130 | 148.7 | -1.9 | -16.5% | 47 v 48.5 / 83 v 100.2 - placebo 21 of 2,000, the first half flat |
| the control: the dog facing a team that won AND covered | 1,259 | 446 | 427.9 | +1.1 | +0.1% | |
| the team itself as a small favorite -150..-101 | 127 | 76 | 68.2 | +1.4 | +6.9% | |
| the small favorite that LOST and COVERED | 107 | 44 | 56.4 | -2.4 | -25.3% | both halves, placebo 21 of 2,000 |

At the FIRST FAIR number (S6, the paid history 2020-26) the dog off a win that didn't cover won 100 of 238 where
that price expected 82.6 (z +2.4), +16.6% (2020-22 +11.7% / 2023-26 +21.3%), and +14.2% for the same sides at the
close - the close moves 0.6 points toward it, the same as every dog (0.7): the early line does not over-react and
the close does not fix it.

**The NFL:** the win that didn't cover is nothing (208 of 349 against 200.7). **The loss that covered** is: the team
won 129 of 351 where the close expected 146.8 (z -2.1; 59 against 67.4 / 70 against 79.4; 7 of 9 seasons down) and
covered 44.7% the next time (-14.4%, a random set as bad 41 of 2,000); its dog 52 of 176 against 59.5 (-19.1%, both
halves; placebo 193 of 2,000). **The NBA runs the other way against the spread** (the team off a win that didn't
cover: ATS -8.7% on 1,630, 2018-21 -4.9% / 2022-26 -11.7% - a watch). **College hoops** is the built weight's
ground: the dog facing a team off any win loses (-8.5% / -11.3%), the dog facing a team off a loss is the built
"+2, the favorite lost its last".

**The five checks, said plainly.**
1. Fair prices - the close; ESPN's open on its own seasons (the dog +11.0% on 141); the paid first fair number.
2. Blind - the four cells were fixed before the run; **the every-price table and the cuts are follow-ups.**
3. Both halves - the every-price cell and the cover rate, yes; **the dog facing one is flat in the first half.**
4. Placebo - the cover rate 1 in 2,000; **the dog itself 158 in 2,000 - not under 5%.**
5. Sample / multiple testing - about 900 cells today; a z of 2.5 turns up by luck a few times a day.
**So: no weight.** The finding is real against the spread - where the board has no football unit play - and not
proven in either moneyline band. Six tracker tags from the 12/5 games (`sports.DAILY_1204_LEADS_FROM` /
`mark_last`, `sports_sched.last_result`, `sports_leads.daily_1204_tags`; a regular-season game only, a push or no
closing spread = unread):

| tag | the study | judge |
|---|---|---|
| college football dog that won and did not cover its last game (lead) | 136 of 351 against 121.7, +7.7% | 40: under -5% = dead; +10% or better = the five checks for a +1 |
| college football dog facing a team that won and did not cover its last game (fade) (lead) | 130 of 441 against 148.7, -16.5% | 40 |
| college football spread side off a win that did not cover (lead) | covered 53.9% on 1,318 | 60: under 50% = dead |
| NFL dog that lost and covered its last game (fade) (lead) | 52 of 176 against 59.5, -19.1% | 40 |
| football spread side off a loss that covered (fade) (lead) | the NFL 44.7% on 342, college 48.5% on 1,167 | 60: 52%+ covered = dead |
| college football small fav -150..-101 that lost and covered its last game (fade) (lead) | 44 of 107 against 56.4 | 30 |

Tomorrow's slate (`live_check.py`): Utah, Boise St, Toledo, Tarleton St, Texas and N Dakota St, among others, are
off a win that didn't cover. The season has a weekend of title games left, so these tags mostly start next September.

## S8 - the upset victim (s_today.py s8 -> s_follow.py f8)

A team that lost its last game outright as a big favorite (NBA -250 or shorter, hockey -200, college -400).

| one row a team-game, every price | n | won | expected | z | notes |
|---|---|---|---|---|---|
| hockey, the victim the next time out | 694 | 416 | 392.1 | +1.9 | 8 of 9 seasons over the price; the control (WON as that big a favorite) 937 of 1,601 against 930.9 |
| ... the dog FACING it | 470 | 168 | 180.4 | -1.2 | -10.1% (both halves, the open -21.9% on 170) |
| NBA, the victim the next time out | 950 | 573 | 556.8 | +1.2 | the victim that was -400 or shorter 264 of 394 against 242.6 (z +2.4) |
| ... the SMALL FAVORITE facing it | 131 | 57 | 69.5 | -2.2 | -21.5% (2018-21 -16.6% / 2022-26 -27.4%, placebo 40 of 2,000) - the NBA favorite play's band |
| ... the dog facing it | 426 | 142 | 144.9 | -0.3 | nothing |
| college football, the victim (-400) the next time out (the three price bands) | 175 | 77 | 94.3 | -2.8 | the OTHER way - it keeps losing; about 20 a season, a watch |
| college hoops (-400), the three price bands | 652 | 355 | 343.2 | +0.7 | nothing |

The pros bounce back and the price does not have all of it; nothing here is big enough or long enough for a
weight (the NBA cell is 15 games a season). Three tracker tags from the 12/5 games: "NHL side that lost its last
game as a -200 or shorter favorite (the upset victim) (lead)" (judge at 60), "NHL dog facing a team that lost its
last game as a -200 or shorter favorite (fade) (lead)" (40), "NBA small fav -150..-101 facing a team that lost its
last game as a -250 or shorter favorite (fade) (lead)" (30). Test
`test_daily_1204_the_win_that_did_not_cover_the_loss_that_covered_and_the_upset_victim_are_leads_and_move_nothing`.

## The dead ones and the watches

- **S1 - the soft wins.** The 🧭 line "the D1 teams they beat won 9 of 26" is on today's FDU card as the reason.
  Against the price the dog facing such a team is an ordinary dog (642 of 1,726 against 634.3; -3.9% against -6.8%
  for every dog), the small favorite facing one 468 of 926 against 492.5. The control re-finds 12/3's resume dog:
  the dog whose OWN wins came over teams that win half or more won 785 of 2,370 against 853.9 (z -3.0) - the built
  weight's ground, not counted again. **The watch:** against the spread the side FACING a soft-win team (1-4 teams
  beaten) is -6.8% on 7,420 against -4.5% for every side (both halves, 4 of 5 held seasons under the base), and the soft-win team
  itself -2.1% - the market marks the soft schedule down a little too far. The card line stays a card fact; it is
  never raised to a reason without new evidence.
- **S2 - the tough losses.** The dog facing a team with 3+ D1 losses, every one to a winning team: 1,008 of 3,115
  against 1,076.7 (z -2.6), -10.8% (the open -10.4%, placebo 53 of 2,000) - but 2018-21 is -7.3%, the dog base
  (-7.0%); it is the second half alone (-13.7%). That team as a favorite -151..-400 won 1,594 of 2,295 against
  1,539.6. A watch.
- **S3 - the flop night.** The side facing a team that came up 10+ short as a 7+ favorite: the dog -8.4% on 8,065,
  the small favorite at its price. The line sells nothing. The dog that itself LOST outright as a 7+ favorite
  earlier this season is 1,712 of 5,042 against 1,805.8 (z -2.8, -9.9%, placebo 24) - three points under the
  average dog on a third of all dogs: a watch, too wide and too thin for a weight.
- **S5 - the schedule that aged.** Nothing in any league; the one cell with a z (the NBA dog whose past opponents
  win 10+ points more since, 71 of 172 against 61.3) is +21.5% then +2.8%.
- **S7 - the island.** Football: Hawaii on the mainland ATS -24.1% on 48, the visitor in Honolulu ATS -17.9% on 56,
  the under there +18.0% on 55 - one team, 6 games a year. College hoops games in Honolulu are not priced in the
  files.
- **S9 - the standalone night.** No side, no total.
- **S10 - the goalie against this one team.** "He owns them" is no edge on the moneyline (352 of 833 against 334.4);
  the dog whose goalie shut this team out the last time he faced them 68 of 186 against 77.0. The puck line is not
  played.

## The leads and watches, in one place

- **LEADS (tags, from the 12/5 games):** the six football tags and the three pro tags above.
- **WATCHES (no tag):** the college hoops spread side facing a soft-win team (ATS -6.8% on 7,420); the college
  hoops dog facing a team whose 3+ losses all came to winning teams (-10.8% on 3,115, the second half only); the
  college hoops dog that lost outright as a 7+ favorite this season (-9.9% on 5,042); the NBA team off a win that
  didn't cover against the spread (-8.7% on 1,630); the college football upset victim (77 of 175 against 94.3).
- **THE OWNER'S OPTION, not wired (a new kind of play):** a college football SPREAD unit play on the team off a
  win that didn't cover - 53.9% covered, +3.0% at the close's juice on 1,318 (both halves, FBS-only 54.2%, at home
  55.6%). It clears the break-even (52.4%) by a point and a half; the board has no football spread unit play, and
  the live tag reads it first.

## Files

`s_today.py` (S1-S10), `s_follow.py` (f4, f8 - the controls), `digest.py` (the short read of the `*_out.txt`),
`sf.py` / `st.py` / `y.py` / `core.py` / `lib.py` / `h.py` (the 12/1-12/3 machinery, copied), `seen.py` / `fields.py`
(the repeat checks), `board.py` / `legs.py` / `card_dbg.py` / `early_rows.py` (the board check), `yday.py`
(yesterday), `lead_tracker.py` / `lt_small.py` / `lt_crossed.py` (which tags crossed a judge size) / `lt_tag.py`
(one tag at its judge size), `live_check.py` (the wired stamps on the real files), `*_out.txt`.
