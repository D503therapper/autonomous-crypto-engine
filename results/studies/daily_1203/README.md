# 12/3 daily studies

The owner's daily routine: the board check, yesterday's picks, the lead tracker and ten NEW studies.

**In one line:** the board's two plays are inside every sizing and price rule (Red Wings +124 ½u, UC Davis +170 1u; the
Thursday game rightly has no pick) - and the check found **two real bugs**: for the second day running a hockey dog
that the "2+ men out" rule was holding **posted in the one run its men were missing from the injury read** (the
Penguins yesterday, the Red Wings today), and the UC Davis card **trash-talked N Dakota St for losing to Boise St**
(the 11/15 Oakland card again). Both fixed at the root with tests. Yesterday went **2-1, +3.88u** on the board and
1-0, +0.91u in the early box. Today's studies took what **our own cards sell a pick with** and put it against the
price for the first time: one of those facts is a loser - **from January a college hoops road / neutral dog with "the
resume" reads 1 less on its dog score** - one NBA lead goes on the tracker, the rest is dead.
**No posted pick, price or size changed.**

Prices: ESPN's close at its own juice, regular season, what a team did before tonight (no look-ahead), every cell
fixed before the run (the follow-up cuts are marked as follow-ups). Schedule / score studies 2018-26 (train 2018-21 /
held 2022-26); every side cell is read as WINS AGAINST THE NO-VIG PRICE with a PRICE-MATCHED placebo (2,000 random
sets, the same count out of each 25-cent price bin) and ESPN's open (2023-26) as the second price. S4 is priced at
the EARLY number (the paid 8 AM look: NBA 2020-22, hockey 2021-23; ESPN's open 2023-26). College hoops is D1-vs-D1
with a walk-forward rating (K 20 on the log of the margin, 60 points of home floor, a third of the gap to 1500 off
each new season). **734 cells were cut - about 35 clear |z| 2 by luck, and a placebo of 4 in 2,000 turns up by luck
once or twice on such a day.** The paid football history was not pulled or re-cut.

**Not re-run (checked first with `seen.py`, and `fields.py` for the box columns):** everything in the 12/2 and
earlier lists. Dropped today because answered before: every team-box and player-box column (blocks, blocked shots,
faceoffs, assists, fouls, yards per play / per pass / per rush - all read 11/20-11/28), the price flipped through
pick'em (10/10), the juice lean (11/12 - a data trap), common opponents, the dog with the better record (10/x), the
home WIN streak, the road opener, close-game luck, wins against what the prices expected (11/21), the upset hangover,
the market fading a team's last games (the built NBA weight). **The theme that was left:** the box columns and the
schedule spots are read out; what had never been put against the price is the fact pools the cards were given for
WORDS - the 🏆 best win, the 🥊 "where they got run", the 🚪 leaky defense, the 🧹 comfortable wins, the 🧳 last 3
there - and, the other way round, the one fact the owner took OFF the cards (the moral victory).

## 1. The board check (12/3)

| pick | size | check |
|---|---|---|
| Red Wings +124 vs the Avalanche (the daily floor, dog score -0.02) | ½u | the floor's first play may sit under 0 when the board has no unit play (it had none at 8:00); a named reason; the weighed read 41.8% against 44.6% needed - inside the 3 points the floor allows; Action Network +125 |
| UC Davis +170 at N Dakota St (the college hoops dog slot, dog read 4, a true road dog) | 1u | 1u is the slot's own size at a read of 4 (2u needs 5); posted 8:37 AM - a legit mid-day add; no second source lists the game (flagged, never held) |
| three altitude overs in the early box (posted 12/2) | 1u each | home floors 4,600 ft+, prices -107 / -110 / -115 |

One pick a game, nothing past -150 / +350, units on every pick, `slate_check.json` 45 games / 38 looked at / no
problems, `pick_check.json` all passes. No ⭐ today: at 8:00 the board's one play did not beat its price, and a 1u
slot dog added later carries no ⭐ of its own. **Thursday night, Chiefs @ Rams: no pick, rightly** - the night-game
rule posts only a unit play since leans went (11/16); the rule check's "has no pick yet" line is a note, not a held
pick. **The college hoops fallback floor play** (the last two overnight previews: Milwaukee +164, S Illinois +100) is
the documented path, not a bug: college hoops sits out the floor and is taken only when the board would otherwise
carry no unit play at all (`floor_skip` / `floor_fallback`) - at 8:00 today both sat out because a hockey dog
qualified.

**What the check found - two bugs, each fixed with a test. Neither touches a posted pick, a price or a size.**

1. **AN INJURY HOLD THAT ONE READ CAN LIFT** (`hold_gaps.py`, `played_dbg.py`). Hockey keeps the "2+ men out = no
   units" rule, and it reads this run's injury feed and nothing else. `run.log`, run by run:

   | | held ("no units on ...: missing ...") | the clean read | then |
   |---|---|---|---|
   | 12/2 Penguins +114 2u | 8:00, 8:30, 9:15, 10:20 - Egor Chinakhov, Nick Robertson | 11:15 - not on the list, **the play posted** | held again at the next run and the one after |
   | 12/3 Red Wings +124 ½u | 12/1 (four runs) - Mason Appleton, William Wallinder | the 8:00 board - "ours out: -", **the play posted** | 8:37: the same two men back, the card's own 🔄 lines say "is out for the Red Wings too" |

   Both men count by the rule's own yardstick (in 3+ of the team's last 10 box scores - `played_dbg.py`), so it is
   the READ that blinked, not the rule. The 11/18 fix ("off the injury report needs two runs in a row" - Avdija) lived
   on the posted card only. **From the 12/4 games (`sports.HOLD_TWO_READS_FROM` / `hold_memory`, None = off): a side
   held inside the last 72 hours stays held on its first clean read - the same men named, the log says "a hold needs
   two clean reads in a row" - unless one of them has played a game since; the second clean read in a row clears
   it.** The memory rides in `model.json` ("hold_seen"). The cost: a side that really got its men back posts one run
   later. The Penguins won and the Red Wings stay as posted - once a play is up, it stays.
   Test `test_daily_1203_an_injury_hold_needs_two_clean_reads_in_a_row`.

2. **THE OAKLAND CARD AGAIN** (`card_dbg.py`, `sched_dbg.py`, `prof_dbg.py`). The UC Davis card as posted:
   "🥊 UC Davis the side: N Dakota St is in shambles — N Dakota St is coming off a 97-73 beating from Boise St." /
   "📊 N Dakota St against D1 teams: 84 points a game allowed, 72 scored. They get outscored." / "🗓️ N Dakota St won
   only 2 of their last 10." Every line true - and six of N Dakota St's eight losses came to teams rated above UC
   Davis (Saint Mary's, San Francisco, Colorado St, North Texas, Drake, Boise St - Boise St by 280 rating points);
   their schedule ran 185 points tougher than ours. The 11/15 rule kept such losses out of the trash-talk record, the
   last-5 slide and the 🥊 body line; four pools were outside it. Now (`sports_breakdown_v24.LOSS_FAIR`): in college
   THEIR last loss to a team rated above us is no line under the pick - a leg whose read carries "the favorite lost
   its last" says it plain, no beating and no shambles (`PLAIN_LOSS`); their last 3 on the scoreboard and "won only N
   of their last 10" with such a loss inside are no lines; their season scoreboard is no line when their schedule
   ran clearly tougher (the SCHED_EDGE guard). And the leg's other reason - "a defense-first team against a
   bottom-third offense", 2 of its read of 4 - had no line because the schedule guard takes every comparison: the
   12/2 defense line is our half alone, so it stands (`sports_card_sell.DEF_ALONE`). The card rebuilt: "🛡️ UC Davis
   hold teams to 41% shooting against D1 teams. Give me UC Davis." over the scorer, the covers and "N Dakota St is
   fresh off a 97-73 loss to Boise St." - three fact lines and the lead, because the files hold no more honest ones.
   Breakdown VERSION 90: the open cards are written again on the next run; the pick, price and units never move.
   Test `test_daily_1203_board_check_a_loss_to_a_better_team_is_never_trash_talk_and_the_defense_reason_keeps_its_line`.

**Said plainly, no change made:** the Red Wings card leads with Martin Necas out and its bottom line says "Avalanche
is short-handed" while the card's 🔄 lines now carry two Red Wings out. The whole-card rule (theirs must outweigh
ours by the box scores) passes it on every render - Necas is their top scorer, ours are depth men - so the words
stand; the play is one the hold would have kept off the board (bug 1).

## 2. Yesterday (12/2): the board 2-1, +3.88u; the early box 1-0, +0.91u

| pick | result | how it was decided | the read | the close |
|---|---|---|---|---|
| ⭐ New Hampshire +180 2u (the dog slot, read 8) | WON 55-48 vs Harvard | 31-20 at the half, Harvard 28-24 after it and never level | the defense the read stood on: Harvard scored 48 | posted +180, closed +195 - the close was 1.8 points better |
| Morehead St +105 2u (the dog slot, read 5) | LOST 58-51 to Bellarmine | 17-24 at the half, 34-34 after it | 2 of the read's 5 were the glass off two non-D1 tune-ups (said 12/2; the 11/21 study left that weight on every game - not re-run); 51 points at home | +105 both ways |
| Penguins +114 2u (the hockey runner-up dog, score 6.4, posted 11:15 AM) | WON 3-2 at the Blues | 1-1, 2-2, then 1-0 Penguins in the third | 2u is that play's own size at +100..+150 (the 11/17 plan) - **but it posted in the one run its injury hold was missing** (bug 1 above) | posted +114, closed +120 - 1.3 points better at the close |
| ⛰️ Over 147.5 (-110) 1u Austin Peay @ Wyoming (the altitude over) | WON 93-67 = 160 | 12 over the number | Laramie | closed 148.5 - beat it by a point |

**The audit:** no pick flags. Beat the close on none of the three board plays (one matched) and on the over. The one
thing that was wrong is how the Penguins got on the board, and it is fixed for the next one; the play itself was at
its own size and stays graded as it posted.

## 3. The lead tracker (lead_tracker.py, lt_small.py)

Nothing raised, nothing cut. No tag at 100+ graded is clear and steady: money 10+ over tickets -2.6% on 663, reverse
line move -5.0% on 398 (7-21 since 11/29; the NBA alone 21-50, the NHL alone 31-15), 70%+ of tickets -0.3% on 354,
the side lucky from three +5.3% on 321, the new-look dog in games 6-10 55-68 +19.0% on 123 (z +1.5). Loud and small,
left alone: the tune-up spread side 46-26 +22.0% on 72 (the built weight, judged at 100), the football dog the
re-based check drops 12-41 (the rule working), the college payback side 16-27 on 43, the NBA dog at a 10/21 score of
-4 or less 16-42 on 58. **Still one to read at its judge:** "college hoops road dog, first game back from a neutral
site (fade)" - the built 11/5 -2 weight's own tag - went 0-3 and is 15-20, +17.1% on 35; fifteen to go to its 50.
Judged-small tags: the paint dog 7-4, the dog facing a paint team 3-7, the deep team's two spread records 7-6 / 5-7,
the spread stack play 8-5.

## 4. The ten studies

| # | study | verdict | the number |
|---|---|---|---|
| S1 | College hoops, 🏆 THE BEST WIN / THE BAD LOSS: the dog rated below the favorite that beat a team rated above it, while the favorite lost to a team rated below the dog | **BUILT - a -1 on the dog score for a road / neutral dog, January-March** | 1,288 of 3,844 where the close expected 1,377.2 (z -3.0), -11.2% against -5.9%; Jan-Mar away from home 833 of 2,748 against 939.4 (z -4.3), -15.6% against -5.0% (placebo 0 of 2,000) |
| S2 | Football, the same | NFL: the same way (the second check); college: nothing | the NFL dog that beat a team rated above tonight's favorite 154 of 493 against 173.7 (z -1.9), -17.7%; college 205 of 565 against 198.9 |
| S3 | NHL / NBA / college, 🥊 WHERE THEY GOT RUN: the home side facing a road team routed on the road 3+ times | DEAD | the home dog across one: NBA 419 of 1,210 against 445.3, college 338 of 905 against 349.9, hockey 629 of 1,629 against 658.7 - the line sells nothing |
| S4 | NBA / NHL, the EARLY price: the FRONT END of a back-to-back | NBA: dead; NHL: a watch | the NBA dog 346 of 1,018 against 366.8; the hockey dog 317 of 725 against 284.5 (z +2.5), +8.0% - but the 8 AM look -6.7% on 202 against the open +13.7% on 523 |
| S5 | NHL / NBA / college, 🚪 LEAKING LATELY (4+ goals / 120+ / 80+ allowed in 3 of the last 5) | DEAD (a watch on one NBA cell) | the dog across a leaky team: at its price in all three; the NBA small favorite across one 227 of 466 against 249.7 (z -2.1), -12.6% |
| S6 | NHL / NBA / college, 🧹 COMFORTABLE WINS LATELY (3 of the last 5 by 2+ goals / 10+ points) | DEAD (a watch in hockey) | the dog with them: NBA 247 of 620 against 234.2, college 524 of 1,514 against 557.8 (z -1.8), hockey 300 of 787 against 327.3 (z -2.0) |
| S7 | NHL / NBA / college, 🧳 THE LAST 3 THERE | NBA: **LEAD (a tag)**; college: the built cold dog's ground; hockey: nothing | the NBA road dog facing a home team that lost its last 3 at home 135 of 299 against 111.7 (z +2.8), +16.4% (placebo 7 of 2,000) |
| S8 | College hoops, THE SHORTER NIGHT: both played yesterday, 3+ fewer hours since the last tip | DEAD (thin) | the dog 15 of 49 against 17.6; the favorite 30 of 46 against 30.8 |
| S9 | College hoops, BACK HOME / OUT THE DOOR | DEAD (a watch) | the first home game after 3+ away: dog 242 of 623 against 231.6; the home dog facing a team on its first road game after 4+ at home 39 of 138 against 49.9 (z -2.0) |
| S10 | College hoops, THE MORAL VICTORY AS A WEIGHT: the last game a loss by 6 or fewer to a team rated above tonight's opponent | DEAD - the owner's card rule costs nothing | the dog 441 of 1,238 against 451.7, -7.7% (the base -6.6%); ATS -7.0% on 4,365 against -4.5% - if anything a small fade |

## S1 / S2 - the resume dog (s_today.py s1 s2 -> s_follow.py f1)

**What was asked.** Since 11/22 a card may sell a dog with its best win ("🏆 ... over a team rated above tonight's
opponent"). It is the argument every tout makes: they beat X, and the favorite lost to Y. Nobody had asked the price.

**The cell, fixed before the run.** D1 games, both teams 5+ D1 games in. Tonight's dog is rated BELOW the favorite;
it has a D1 win this season over a team rated above that favorite; the favorite has a D1 loss this season to a team
rated below the dog.

| college hoops dog +100..+350, 2018-26 at the close | n | won | expected | z | flat | train / held | ESPN's open | placebo |
|---|---|---|---|---|---|---|---|---|
| every dog | 19,454 | 6,774 | 6,899.8 | -1.9 | -6.5% | -6.9% / -6.1% | -7.8% | |
| rated below the favorite, not a resume dog | 8,999 | 2,961 | 2,990.1 | -0.7 | -5.9% | -5.5% / -6.2% | -6.9% | |
| ... we beat a team rated above them (alone) | 6,306 | 2,147 | 2,221.0 | -2.0 | -8.3% | -10.3% / -6.7% | -8.0% | 238 of 2,000 |
| ... they lost to a team rated below us (alone) | 6,757 | 2,266 | 2,365.5 | -2.6 | -8.8% | -10.2% / -7.7% | -8.5% | 115 |
| **THE RESUME DOG (both)** | **3,844** | **1,288** | **1,377.2** | **-3.0** | **-11.2%** | -15.1% / -8.3% | -9.4% on 1,453 | **10** |
| neither | 3,624 | 1,124 | 1,158.0 | -1.2 | -7.5% | -7.8% / -7.3% | -7.5% | 1,087 |

By season the resume dog ran -15 / -17 / -5 / -18 / -12 / -14 / -13 / +7 (2018-25) - down 7 of 8, the last one up.
Against the spread it is -5.7% on 6,380 against -4.5%: a moneyline thing.

**The controls (run AFTER the first table - said plainly).**

| the resume dog, split | n | won | expected | z | flat | train / held |
|---|---|---|---|---|---|---|
| not on a 5+ game losing streak (not the built cold dog) | 3,641 | 1,231 | 1,304.2 | -2.6 | -10.4% | -13.8% / -7.8% |
| that win older than the last game (not the built upset hangover) | 3,407 | 1,136 | 1,221.5 | -3.1 | -11.9% | -15.7% / -9.1% |
| November-December | 248 | 106 | 90.9 | +2.0 | +11.9% | -2.0% / +19.0% |
| January-March, at home | 848 | 349 | 346.9 | +0.2 | -3.5% | -7.3% / -0.7% |
| **January-March, on the road or a neutral floor** | **2,748** | **833** | **939.4** | **-4.3** | **-15.6%** | -18.3% / -13.6% |
| the control: no resume, January-March, away from home | 3,364 | 1,026 | 1,031.0 | -0.2 | -5.0% | -4.3% / -5.7% |

The last cell: the open -12.8% on 1,097; a price-matched random set as bad 0 of 2,000; by season -14 / -25 / -6 /
-22 / -21 / -14 / -18 / +1 (2018-25). The dose is flat (one such win -11.7%, two or more -10.8%; rated under 50
points below the favorite -13.1%).

**The football twin (S2).** NFL, both 4+ games in: the dog rated below the favorite that beat a team rated above it
won 154 of 493 against 173.7 (z -1.9), -17.7% (train -10.7% / held -23.1%, the open -18.2%); with the favorite's bad
loss too 73 of 236 against 84.1 (placebo 92 of 2,000); the NFL dog with neither is +6.2% on 383. College football:
205 of 565 against 198.9 - nothing (the bowl season adds no reason to look again).

**The five checks, said plainly.**
1. Fair prices - the close, and ESPN's open on its own seasons (-9.4% / -12.8%).
2. Blind - the first cell was fixed before the run; **the month and the floor came out of the control table.**
3. Most seasons - 7 of 8 down; of the last three, two down and one flat (+1% on 357).
4. This season - no game yet: it is a January cell.
5. A second check - the NFL runs the same way (z -1.9); college football says nothing. NOT checked: the board's own
   replay rows (not on this machine) - so it is not known how many of the dog slot's read-4+ dogs carry it.

**So: 1 point, not 2.** For a college hoops moneyline dog +100..+350 on the road or a neutral floor, in a
January-March game on / after the 12/4 Pacific day, the resume takes 1 point off the dog score
(`sports.NCAAB_RESUME_FROM` / `NCAAB_RESUME_PTS` / `NCAAB_RESUME_MONTHS` / `mark_resume` / `ncaab_resume_pts`, in
`dog_spots`, inside STUDY_CAP; `sports_resume.read` - the study's own rating walk, so the engine reads the cell the
table measured). A weight, never a gate or a hold - no favorite read, spread, total or size moves, a posted pick is
untouched; unread (no D1 set, under 5 D1 games) = 0; `None` in `NCAAB_RESUME_FROM` = off. **It moves nothing before
January.** Tracker tag "college hoops road / neutral dog with the resume, Jan-Mar (the -1's judge)", 60 graded: over
+5% = the weight comes off; -15% or worse = the five checks for the full 2.

**What it says about the card.** The 🏆 line is a true fact and stays a card fact; it was never a reason the engine
picked on. But it is now on record that the fact sells a kind of dog that loses to its price - it should never be
raised to a reason without new evidence.

## S7 - the home team that lost its last 3 at home (s_today.py s7 -> s_follow.py f7 f7n)

| at the close, 2018-26 | n | won | expected | z | flat | train / held | open | placebo |
|---|---|---|---|---|---|---|---|---|
| NBA road dog +100..+350 facing a home team that lost its last 3 at home | 299 | 135 | 111.7 | +2.8 | +16.4% | +20.4% / +12.0% | +6.0% on 102 | as good 7 of 2,000 |
| ... that home team NOT on a 5+ game losing streak | 230 | 99 | 84.8 | +2.0 | +13.8% | +13.9% / +13.8% | +11.1% | |
| NBA home favorite -151..-400 that lost its last 3 at home (the same games) | 190 | 108 | 124.6 | -2.6 | -17.2% | -18.7% / -15.4% | -10.4% | as bad 8 |
| college home dog that lost its last 3 at home | 748 | 223 | 261.1 | -3.0 | -19.8% | -25.3% / -14.9% | -27.5% | 4 |
| ... on a 5+ game losing streak (the built cold dog, -2) | 391 | 98 | 133.8 | -3.9 | -32.1% | -44.7% / -20.6% | | |
| ... NOT on one | 357 | 125 | 127.3 | -0.3 | -6.4% | -3.7% / -8.7% | | |
| hockey, either side | | | | | at the base | | | |

College is the built 11/3 cold dog and nothing more: take the 5+ skid out and the cell is the base. The NBA cell is
its own thing (the skid does not carry it), up 7 of 8 seasons, with no twin in college (the road dog there -7.9% on
425) or hockey: 299 bets, one league - **a LEAD**, `sports_leads.NBA_VS_HOME_L3_TAG`, judge at 40 graded (under 40%
won = dead; 45%+ = the five checks for a +1 on the NBA dog score). No weight.

## The dead ones and the watches

- **S3, 🥊 where they got run:** the fact the Red Wings card leads its body with today. The home dog facing a road
  team routed on the road 3+ times: NBA -10.5% on 1,210, college -9.3% on 905, hockey -7.9% on 1,629 - each a shade
  under its base, none clear (z -1.6 / -0.8 / -1.5); the home favorite across one is at its price. A card fact that
  is true and sells nothing; no change to the card (a fact need not be an edge), never a reason.
- **S4, the front end of a back-to-back at the early price:** the NBA dog 346 of 1,018 against 366.8 (placebo 566)
  and the dog across one 189 of 542 against 195.0 - men sit on the second night, not the first. Hockey: the dog 317
  of 725 against 284.5 (z +2.5), +8.0% early, at home +19.9% on 193 - with the paid 8 AM look at -6.7% on 202 and
  the open at +13.7% on 523. Two sources that disagree: a watch, no tag.
- **S5, leaking lately:** the dog facing a team that gave up 4+ / 120+ / 80+ in 3 of its last 5 is at its price in
  every league (NBA 338 of 927 against 335.3). The NBA small favorite across one 227 of 466 against 249.7 (z -2.1,
  both halves -12.6% / -12.5%, placebo 91) - a watch. The college DOG that leaked itself -12.7% on 2,243 (placebo
  20) was not separated from the built cold dog - no tag.
- **S6, comfortable wins lately:** never a reason to like a dog. The NBA dog with them is at its price (247 of 620
  against 234.2); the college dog 524 of 1,514 against 557.8 (z -1.8); the hockey dog with them 300 of 787 against 327.3 (z -2.0), -12.8% (train -14.8% / held -11.4%, the open -12.4%)
  - a watch, no tag (one league at z 2 on a day of 734 cells).
- **S8, the shorter night:** 49 dogs, 46 favorites - both at their price. The clock inside a second day is not it.
- **S9, back home / out the door:** nothing for the team itself. The home dog facing a team on its first road game
  after 4+ straight at home 39 of 138 against 49.9 (z -2.0, both halves) - 138 games, a watch.
- **S10, the moral victory:** the dog off a loss by 6 or fewer to a team rated above tonight's opponent 441 of 1,238
  against 451.7, -7.7% against -6.6% for every dog; against the spread -7.0% on 4,365 against -4.5%. Keeping it off
  the card costs the read nothing - there is no weight in it either.

## The leads and watches, in one place

- **The built weight's tag** (S1): judge at 60 graded, from January.
- **The NBA road dog facing a home team that lost its last 3 at home** (S7): 135 of 299 against 111.7. Tag, judge at 40.
- **Watches, no tag:** the hockey dog with 3 comfortable wins in its last 5 (S6), the hockey dog on the front end of a back-to-back at the early price (S4), the NBA small
  favorite facing a leaky team (S5), the college home dog facing a team just off a 4-game homestand (S9).
- **The built 11/5 road-dog-back-from-a-neutral-site weight:** its tag is 15-20 +17.1% on 35 against it; judged at 50.

## Files

`s_today.py` (S1-S10), `s_follow.py` (f1 / f7 / f7n), `s_early.py` (the early-price printer), `y.py` / `st.py` /
`sf.py` / `core.py` / `lib.py` / `h.py` (the 12/1-12/2 machinery, copied), `digest2.py`, `seen.py` and `fields.py`
(the repeat checks); the board check: `board.py`, `legs.py`, `hold_gaps.py`, `played_dbg.py`, `card_dbg.py`,
`sched_dbg.py`, `prof_dbg.py`, `live_check.py` (the wired read on tonight's files: a 0.4s walk, 46 college sides read); yesterday: `legs.py`, `early_rows.py`; `lead_tracker.py`, `lt_small.py`,
`*_out.txt`. Code: `sports_resume.py`, `sports.NCAAB_RESUME_FROM` / `NCAAB_RESUME_PTS` / `NCAAB_RESUME_MONTHS` /
`mark_resume` / `ncaab_resume_pts` / `DAILY_1203_LEADS_FROM`, `sports.HOLD_TWO_READS_FROM` / `HOLD_MEMORY_H` /
`hold_memory` / `hold_played_since`, `sports_leads.daily_1203_tags`, `sports_breakdown_v24.LOSS_FAIR` /
`PLAIN_LOSS`, `sports_card_sell.DEF_ALONE`, breakdown VERSION 90. Tests: `test_daily_1203_*` (three).
