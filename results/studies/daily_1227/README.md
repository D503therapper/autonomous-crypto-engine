# 12/27 daily studies

The daily routine - the board check, the first core board's dry run, yesterday's picks, the lead tracker and the
day's reads - under the standing bar. Every open call is decided here and wired; nothing in this file is a question.

**In one line:** **TODAY (THE LAST DAY BEFORE THE CORE BOARD): TWO PLAYS, BOTH NFL AT ½u - 49ers -149 (THE NFL LOCK)
AND ⭐ TITANS +131 (THE DAILY FLOOR); A TRAIL BLAZERS DOG CARD IS WAITING ON JOHN COLLINS; NO LEAN ANYWHERE. THE 12/28
DRY RUN FOUND A HOLE IN THE OVERHAUL: THE EARLY BOX'S SPOTS PATH NEVER ASKED THE CORE RULE - TEXANS +182 (THE MONDAY
NIGHT DOG, 1/4) WAS ONE FRESH PRICE AWAY FROM POSTING. FIXED. THREE MORE FIXES OFF THE DRY RUN AND YESTERDAY'S CARDS (A
SUSPENDED COACH IS NO "WHO PLAYS IS UNKNOWN" HOLD; THE SECOND-NIGHT HOLD SAYS NOTHING ABOUT A DOG THE CORE DROPS; A
RECORD THAT OPENS ITS OWN SENTENCE IS NEVER READ AS A SCORE). TOMORROW AS THE FILES STAND: THREE COLLEGE HOOPS STACK
PLAYS, NO FOOTBALL, NO NBA DOG, NO FORCED PLAY, NO NIGHT PICK, NO ERROR; AN EMPTY BOARD SAYS SO. YESTERDAY 1-2, -0.25u,
EVERY PLAY AT OR BETTER THAN ITS CLOSE. S1: THE HOT HOCKEY DOG'S -2 STAYS AND GETS A JUDGE ON FRESH ROWS. S2: THE NBA
FAVORITE PLAY'S POOL IS A +4% BET AT THE CLOSE, BOTH HALVES - 1u STAYS, ITS SIZE GOES TO MONDAY'S REVIEW. NOTHING ON THE TRACKER IS AT A STATED JUDGE.**
No posted pick, price or size changed. No new weight.

Tests (five, in `sports_test.py`):
`test_daily_1227_the_early_spots_own_path_asks_the_core_rule_before_a_football_spot_or_an_nba_opening_dog_posts`,
`test_daily_1227_the_second_night_hold_says_nothing_about_a_dog_the_core_board_drops`,
`test_daily_1227_board_check_a_record_that_opens_its_own_sentence_is_never_read_as_a_score`,
`test_daily_1227_the_hot_hockey_dogs_weight_has_a_judge_on_fresh_rows_and_moves_nothing`,
`test_daily_1227_board_check_a_suspended_coach_is_no_hold_on_who_plays`.

Data on disk only. No paid odds pulled. This machine cannot reach the injury feeds, so every dry run below reads
"nobody listed" for every team - the injury holds and the sure-out rule are NOT exercised by the dry runs (their tests
are); that is said again where it matters.

## 1. The board check (12/27)

32 games on the Pacific day. `board.py 2026-12-27` -> `board_out.txt`; `shown.py 2026-12-27` -> `shown_out.txt`.

| what | check |
|---|---|
| picks.json for 12/27 | **TWO plays, both NFL, both ½u, both posted 16:00 UTC (the 8 AM board):** 49ers -149 at the Chiefs - the Lock of the Day (the NFL Lock is ½u and never the ⭐; the second source -156, confirmed) - and ⭐ Titans +131 at the Raiders - the daily floor (dog score 0.02, the read 43.4% against 43.3% needed; the second source +130, confirmed). The 13:38 UTC preview's Titans +130 ½u is the play that posted |
| the ⭐ | on the Titans at ½u - a label on a thin day, at the play's own size; the NFL Lock can't carry it. By the rules |
| a waiting card | **the Dog of the Day spot is waiting on John Collins (questionable)** - Trail Blazers +113 at the Pistons, deadline 21:00 UTC. An NBA dog on the last day before the core; if it posts it is a 12/27 pick and stays |
| a lean anywhere | **none.** Both picks lean False with units; no lean card or record on the page; no open early play |
| the Titans' named reason | ONE: "opponent the more banged-up side: 2 regulars out to 1 for us" (Raiders S Jeremy Chinn and TE Michael Mayer - "only ESPN says so" on the hourly double-check line). By today's rules. **It is exactly the reason the sure-out rule takes away from the 12/28 games** - the feed's lone "out" across the way |
| the 49ers card | the pre-post card check took "Free money." off the bottom line (hype on a ½u play - as built). Every fact line re-read against the game files: 13-1 and seven straight, the Chiefs 9-5 off two losses, 6 days' rest for the Chiefs (Monday night) against 10 for the 49ers (Thursday night) |
| the Titans card | nine lines, each a count or a score: the Raiders' two straight losses (16-13 W, then 41-18 and 31-30), 1-6 at home, the last-3 scoreboards (24-22 Titans, 21-28 Raiders), Cam Ward's last three games. True against the files |
| the 🗓️ second-night hold - ITS FIRST REAL NIGHT | **worked.** Seven NBA dogs on a second night came off the 8 AM rows with a line each (Wizards, Hornets, Nets at 11:00 AM PT; Hawks 12:00; Pacers 1:00; Clippers, Grizzlies 2:00). The Trail Blazers (a 10 AM PT game yesterday, a 4 PM PT tip today - 30 hours) are past the 29-hour clock: not a second night, by the rule |
| the NBA floor | no play: every dog under +200 is waiting on a questionable key man, the rest are past +199 / +350. **Still 6-13 at 19 of 20** - and from tomorrow it does not post |
| pick check / slate check / card audit | 2 checked, 0 held; 32 games, 28 looked at, no problems; 2 cards, 0 bad lines, quality 100, 14 injury claims (12 on one source - the standing line) |

## 2. THE FIRST CORE BOARD (12/28) - the dry run

`dry.py` runs `sports.post_board` itself offline (the board preview's setup: nothing real is written), with the three
12/27 switches ON from a day or OFF, the day's own posted picks left out of the copy. `early_dry.py` does the same for
`sports_early.post` on a copy of early.json. `page_1228.py` renders the page with the clock at 8:40 AM PT on 12/28.

### 2a. Tomorrow's board off today's files (`dry_1228_on.txt` / `dry_1228_off.txt`, 8:35 AM PT)

| check | result |
|---|---|
| what posts | **three plays, all the 🏀 college hoops spread stack at ½u:** Washington St +20.5 (-113) vs LSU, Washington -13.5 (-116) vs Cornell, Mississippi St -16.5 (-110) vs Campbell (stack +0.05 on two weights each). In live they go up tonight at 8 PM PT in the early box (`early_dry_out.txt`, 04:00 UTC) and the 8 AM board counts them |
| football | **none.** "🎯 the core board: football sides are off the board (12/27) - 12 sides" - Lions / Giants (Monday night), Army / Virginia Tech, Duke / Arizona, moneyline and spread |
| Monday night (Lions / Giants) | **no night pick, no error, no rule-check alarm.** The night pick's pool is the same core-filtered rows; the page shows no 🏈 NIGHT FOOTBALL card |
| NBA | four games, no price on file yet. With prices the dogs come off the rows on the core's line; favorites stay |
| a forced play | none; no ⭐ ("no unit play whose read beats its price") |
| a short card | Washington St +20.5: two fact lines against a floor of six (a 20-point dog at LSU - the files hold little for its side). The card audit will name it as a SHORT CARD; nothing is padded |
| hockey | eight dogs read, none clears the gate (Lightning +154 the nearest: score 2.4, one named reason, the read 1.2 points under its price). The Sabres are held ("a hold needs two clean reads in a row") |
| the core ON against OFF on the same files | **the same three plays.** As the files stand the cut changes nothing on tomorrow's board except the log line - no football side cleared on its own |

### 2b. The cut itself, on a slate that has everything (today's slate with the switches moved to 12/27)

`dry_1227_off.txt` / `dry_1227_on.txt` (the injury holds' memory as it stands) and `*_noholds.txt` (the memory wiped -
offline nobody is listed, so a remembered hold would sit on its first clean read).

| | the core OFF | the core ON |
|---|---|---|
| football | 49ers -143 ½u, the Lock | **off** (36 sides) |
| NBA dog | Trail Blazers +113 ½u, the Dog of the Day | **off** (11 sides; 4 after the second-night hold) |
| hockey | Stars -118 ½u, a favorite value play (the Canadiens on a back-to-back) | **Stars -118 ½u - the same play, the same card, the ⭐** |
| the floor's forced play | - | "floor: Bruins 164 sits out - our raw read likes it more than the full read does (no fallback play from 12/28)" |
| with the holds as they stand | 49ers + Trail Blazers | **nothing posts** - "nothing clears the value bar", no ⭐, the board stamped as run |

So: hockey and the college hoops stack post under the core exactly as before; football, the NBA dog and the forced
play are gone; a day with nothing posts nothing and the engine says so.

### 2c. The page on a morning the core posts nothing (`page_1228_out.txt`)

The empty-board note is on the page ("🚫 Zero plays on the board so far today. The algorithm checked every game and
didn't find an edge on any of them. We don't force picks just to have picks. The engine checks the lines every hour -
a play that clears goes up right here."), never "picks drop at 8 AM"; no 🏈 NIGHT FOOTBALL card; no lean card or
record; no error. With one hockey play up the note is gone. The page makes no standing claim about a play every day
or a pick on every Monday / Thursday game.

### 2d. BUG - the early box's spots path never asked the core rule (FIXED)

The overhaul put `core_off` on the exam scan's loop of `sports_early.post`. The football spots (the bye dog, the
Monday night dog, East-West) and the 🏀 NBA opening-line play post on the SPOTS' OWN loop - "the only football path" -
which never asked. `early_dry.py` at 04:00 UTC on 12/28 had **Texans +182 at the Packers (the Monday night dog, 1/4)**
at the pre-post check, the core rule saying "football sides are off the board" and nobody asking; offline only a
stale-price check stopped it. Live, with a fresh price, it was a posted football play on the first night of the core.

**Fixed:** the spots' loop asks `core_off` too, with one log line a spot ("🎯 the core board: Texans 182 (mnf) -
football sides are off the board (12/27) - no early play"). After the fix (`early_dry_out.txt`): the three night-before
stack plays post, no football spot, no NBA opening-line dog; an NBA opening-line FAVORITE, a total (the Europe under,
the overs) and a game before 12/28 are untouched. Test
`test_daily_1227_the_early_spots_own_path_asks_the_core_rule_before_a_football_spot_or_an_nba_opening_dog_posts`.

### 2e. The 🗓️ second-night hold under the core (FIXED - a log line)

The hold reads NBA moneyline DOGS only - the sides the core takes off on the very next line - so from 12/28 it has
nobody to hold; an NBA favorite was never held and is not now. But it would still have printed "Wizards +313 waits for
its report - not a board play until 11:00 AM PT" every morning about sides that are never board plays again, and kept a
morning price nobody reads. A dog the core drops now passes through the hold unsaid. The core off = the hold exactly
as built. Test `test_daily_1227_the_second_night_hold_says_nothing_about_a_dog_the_core_board_drops`.

### 2f. BUG - a suspended COACH held a side as "who plays is unknown" (FIXED)

The dry run's first line: "no units on LSU: a suspension in the news since their last game - who plays is unknown
("No. 4 LSU plays without suspended coach Will Wade in 83-66 victory over Louisiana-Lafayette")". The 12/6 hold is for
a PLAYER the box scores can't have seen sit; a coach who sits is no man missing from the floor. A headline that says
the suspended one is the coach is no pre-post hold - by the word "coach" (`sports.SUSP_COACH`), or by the head coach's
own name off the coach table (`susp_coach_name` / `susp_is_coach`: a second headline, "LSU (12-0) beats
Louisiana-Lafayette in first game without suspended Will Wade", never says the word); a player's suspension - "Coach
Wade suspends two starters" too - still holds. After the fix the dry run holds nobody at LSU and builds the same board. The headline stays the turmoil fact it was. A hold narrowed,
never a pick. Test `test_daily_1227_board_check_a_suspended_coach_is_no_hold_on_who_plays`.

### 2g. Not verified live (the first real run is the check)

- The first 8 AM run log under the core: one "🎯 the core board: ..." line, no "🗓️ second night" line, no
  "floor fallback" line.
- The sure-out rule and the injury holds on a live read (offline every team reads "nobody listed").
- An NBA favorite play / the NBA over on a core day - neither had a candidate in the dry runs (the favorite play's
  "home dog in its games 31-60" weight is only now opening - S2).

## 3. Yesterday (12/26): 1-2, -0.25u

`yday.py 2026-12-26` -> `yday_out.txt`; `yday_box.py 2026-12-26` -> `yday_box_out.txt`.

| play | result | the close |
|---|---|---|
| Pacers -134 1u (the 🏀 NBA favorite play - off a 29-point win, at a home dog in its games 31-60; posted 1:22 PM PT) | **WON 118-114 at the Jazz** - up 97-83 after three, outscored 31-21 in the fourth and held on; 27 of 34 at the line to 16 of 20, the glass 48-39 | closed -134 - the same number |
| Minnesota +150 ½u (the floor's forced fallback - the play the overhaul cuts) | LOST 24-3 to UCF - a field goal in the first quarter and nothing after; three giveaways to none | closed +140 - 1.7 points better than the close |
| Red Wings +114 ½u (the daily floor; the line move its reason) | LOST 3-1 at the Predators - 0-0 after two, all four goals in the third, three of them the Predators'; **out-shot 39 to 18** on a card that sold "Red Wings outshoot teams by 4 a night"; 0 for 3 on the power play | closed +105 - 2.1 points better than the close |

- Every play at or better than its close; no audit flag; the second source confirmed all three prices.
- **Minnesota** is the forced play the overhaul turns off from tomorrow (dog score -6.0, its QB out, one named reason
  - "body clock" at a neutral site, fixed 12/26). UCF's Isaiah Nixon, listed out, played - the game-day check said so
  on the card. One more "theirs listed out, played".
- **The page's check cut a TRUE line off the Pacers card** - the bug below.

### BUG - a record read as a score (FIXED)

pick_audit 12/26: "Pacers -134: a fact the game files don't back: a 8-23 score for Jazz that isn't in their last 6
games: 🗑️ Jazz is about to get their cheeks clapped. 8-23 — they been complete ass." The Jazz WERE 8-23. "clapped"
made the record a score. One pool wording of 18 trips it (checked each). A record that opens its own sentence with a
dash and "they" after it is a record; a wrong record in that shape is still caught ("says Kings 4-9 - the games say
2-0"). Test `test_daily_1227_board_check_a_record_that_opens_its_own_sentence_is_never_read_as_a_score`.

## 4. The lead tracker

`lead_tracker.py` -> `lead_tracker_out.txt`; `lt_crossed.py 2026-12-26` -> `lt_crossed_out.txt`; `lt_judges.sh` ->
`lt_judges_out.txt`; `moot.py` -> `moot_out.txt`; `core_live.py` -> `core_live_out.txt`.

* **Nothing at a stated judge.** Round marks crossed since 12/26, none its judge: the NBA top-minutes-man-sat judge
  18-36 at 54 (its judge is 60); the NBA favorite -150..-130 band 16-15 at 31 (judge 100); the NHL road side at a team
  whose home margin lags 17-25 at 42 (its mirror's judge is 60); the late-quarters spread side 15-16 at 31 (100); the
  NHL cheap-win dog 8-17 at 25 (60). Three BUILT weights crossed a mark with no judge ever stated: the NBA favorite
  off a 20+ win 32-19, -16.1% at 51 (every price - S2 reads it in the play's own band), the NBA favorite across a team
  missing a top-2 man 97-53 at 150 (its -2 is off since 11/16), and **the hot hockey dog 19-11, +42.9% at 30 - S1**.
* **THE TAGS THE CORE BOARD MADE MOOT (`moot_out.txt`) - they keep logging, nothing is deleted.** 26 NBA-dog tags and
  55 football tags are on the tracker. The ones with a judge: the NBA floor (6-13 at 19 of 20 - it does not post any
  more, so its count is frozen and its judge can never act), the NBA second-night -1 (7-16 at 23 of 60), the NBA
  top-minutes-man-sat -1 (18-36 at 54 of 60), the NBA drift -1 (4-6 at 10 of 60), the two NBA paint tags (12-25 at 37
  of 60 across; its twin), the NFL / college football judges (the bye, the linemen, the 4th-down tags, the 12/4 "last
  game against the number" leads, the football Lock tags). From 12/28 none of them can change a play that posts: at
  its judge each is read for the kind's WAY BACK - the five checks on new games at a Monday review - never for a
  weight on a board that does not bet the kind. The tracker logs every side before the board drops it, so each record
  runs on with nothing bet.
* **The core's kinds live, 10/25 -> 12/26 (`core_live_out.txt` - a read, not a study):** the core 109-70, +25.7u on
  162u (the prices expected 89.1 wins); what is off 22-65, -24.4u on 65u (expected 35.7). Hockey favorite value play
  15-3, the floor's hockey dogs 9-6, the hockey Dog 8-8 (+6.0u), the hoops slot dog 18-14, the stack 28-19, the
  altitude over 15-12, the NBA favorite play 2-0. Sizes are Monday's.

## 5. The day's reads

Two, both on kinds the core keeps, both off something the tracker showed today. Checked against SPORTS_FINDINGS
first: the building in the stack (12/17 - no), the stack by month (12/17 - a watch), hockey special teams (11/26 - a
lead), the goalie (11/19), the hockey favorite value play's size (12/27 - not raised), the second-night dog (12/1,
12/21), the hockey day game (11/29) are all answered and were not run again.

### S1 - the hot hockey dog (the built -2, 10/29) on the season the study never saw (`s1_hot_hockey_dog.py`)

What is new: every 2026-27 game. The engine's own definition (a 3+ game win streak, the last game inside 3 weeks),
every NHL dog +100..+350 at the game file's closing price, flat 1u, wins against the no-vig close.

| | record | ROI | the close expected |
|---|---|---|---|
| the hot dog, 2018-19 .. 2025-26 (what the study read) | 271-451 | **-12.2% on 722** | 296.8 (z -2.0) |
| every other dog, the same years | 2,843-4,448 | -4.8% on 7,291 | 2,859.8 (z -0.4) |
| **the hot dog, 2026-27** | **27-29** | **+12.3% on 56** | 23.2 (z +1.0) |
| every other dog, 2026-27 | 163-294 | -14.7% on 457 | 182.0 (z -1.8) |

- By season the hot dog ran under the other dogs in 7 of the 8 seasons the study had - but by a real margin in three
  (2020-21 -28% against -11%, 2021-22 -36% against -15%, 2024-25 -28% against -4%); 2025-26 was level (+0.7% on 116
  against +1.7%), this season is the other way.
- A random 56 of the 2018-26 hot dogs do as well as this season's 87 times in 2,000. Each season's first 56: two of
  eight were up (+11%, +17%).
- The streak's length carries no dose (3: -14.9% on 400; 4: -6.9%; 5+: -4.4%); the short dog carries it (+100..+150
  -12.0% on 582).

**The call.** All nine seasons together the hot dog is 5 points worse than the other dogs (-10.4% on 778 against
-5.4%) - about one standard error. That is not enough to take a built weight off and too much to leave it unjudged.
A judge that counts the 30 rows already seen (19-11) would be a decision made in advance, so the judge reads FRESH
rows only. **WIRED - a log, no read moves:** a new tag from the 12/28 games, "NHL dog on a 3+ game win streak, games
from 12/28 (the -2's judge)" (`sports_leads.DAILY_1227_FROM` / `NHL_HOT_DOG_JUDGE_TAG` / `daily_1227_tags`). **At 40
graded: over +5% = the -2 comes off; -10% or worse = it stays and the judge is closed; between = it stays and reads
again at 80.** The weight is -2 as built; the old tag keeps logging. Test
`test_daily_1227_the_hot_hockey_dogs_weight_has_a_judge_on_fresh_rows_and_moves_nothing`.

### S2 - the two weights the 🏀 NBA favorite play stands on, at the close, with this season (`s2_nba_fav_weights.py`)

From 12/28 the NBA's only side play is the favorite -150..-101, and its 1u play fires on two 10/22 value weights. The
tracker's tag for the first is -16.1% on 51 this season. What is new: every 2026-27 game, and the read in the play's
own band (the tag counts every price). Every NBA regular-season favorite at the close, both teams 5+ games in.

| the band -150..-101 | record | ROI | the close expected |
|---|---|---|---|
| off a 20+ win | 107-64 | **+8.9% on 171** | 94.3 (z +2.0); 2018-22 +12.9% on 74, 2022-26 +7.5% on 89; this season 4-4 |
| at a home dog in its games 31-60 | 197-135 | **+3.6% on 332** | 182.4 (z +1.6); +1.6% on 176 / +5.0% on 154; 8 of 8 full seasons at or over the band; this season 2-0 |
| **the play's pool (either weight)** | **283-190** | **+4.4% on 473** | 260.0 (z +2.1); +3.7% on 238 / +5.4% on 226; a random 473 of the band as good 1 of 2,000 |
| the band with neither weight | 629-603 | -10.7% on 1,232 | 676.9 (z -2.7) |

- The tracker's -16.1% is every price: off a 20+ win at any price is -1.5% on 1,137 against -4.3% without it - mostly
  heavy favorites, not the play's bet. In the band this season it is 4-4. Nothing in it says the weight broke.
- The play's POOL is a **+4% bet at the close** (59.8% won at an average of about -134), not the +23% of its 87-play
  funnel replay - that replay carried the play's other filters (a 53%+ read, a named reason, not fighting), which this
  read cannot rebuild. Sized the house way: a quarter of Kelly on +4.4% is about 1.5u; one standard error under (57.6%
  won) the edge is +0.5% and a quarter of Kelly is under ¼u. **So the pool alone backs ½u to 1u, not more. 1u STAYS
  today - not raised, not cut:** the play is a filtered cut of this pool, its size question is the Monday review's
  (it runs tomorrow) with these numbers, and its own judge reads at 50 live (2-0). Never a bigger size off the
  funnel's +23%.
- The "home dog in its games 31-60" half is only now opening (teams reach game 31 this week), so the play fires more
  from here.

### Not run

Nothing else was new. No study was aimed at a kind the core turned off.

## 6. What got wired

| what | where | moves a pick? |
|---|---|---|
| the early box's spots path asks the core rule | `sports_early.post` / `CORE_SAID` | stops a football spot / an NBA opening-line dog BEFORE it posts (the overhaul's own rule, where it was missed) |
| the second-night hold is silent on a dog the core drops | `sports.second_night_hold` | no - a log line |
| a suspended coach is no "who plays" hold | `sports.SUSP_COACH` / `susp_is_coach` / `susp_coach_name` in `susp_fresh` | a pre-post hold narrowed |
| a record that opens its own sentence is a record | `sports_card_check.facts` | no - a true card line is no longer cut |
| the hot hockey dog's judge, fresh rows from 12/28 | `sports_leads.DAILY_1227_FROM` / `NHL_HOT_DOG_JUDGE_TAG` / `daily_1227_tags` | no - a tracker tag |

No weight, read, posted pick, price or size moved.

## 7. Next

- The first 8 AM run under the core (12/28): the "🎯 the core board" line, three stack plays from the night before,
  no football, no night pick, no "🗓️ second night" line.
- The first "🎯 the core board: ... - no early play" line in a live early run (the Texans, Monday night 1/4).
- The hot hockey dog's fresh judge at 40 (about eight weeks at this season's pace).
- The NBA favorite play as the games-31-60 window opens; its judge at 50.
- Monday's weekly review reads the core's sizes with the week's rows.
- Still open: the Odds API key (401).

## THE PROPOSED CLAUDE.md BULLET (written here, NOT added - paste it above "ONLY PRODUCTIVE STUDIES")

- 🎯 THE CORE RULE IS ASKED ON EVERY PATH THAT POSTS, AND ⚖️ A BUILT WEIGHT WITH NO JUDGE GETS ONE ON FRESH ROWS (12/27 daily studies - the first core board's dry run; results/studies/daily_1227/README.md; tests test_daily_1227_* (five)): (1) THE EARLY BOX'S SPOTS PATH ASKS THE CORE RULE (sports_early.post / CORE_SAID): the overhaul put core_off on the exam scan's loop only, and the football spots (the bye dog, the Monday night dog, East-West) and the 🏀 NBA opening-line play post on the spots' own loop - the 12/28 dry run had Texans +182 at the Packers (the Monday night dog, 1/4) at the pre-post check with nobody asking; both loops ask now, an NBA opening-line favorite / a total / a game before 12/28 untouched. A NEW "OFF THE BOARD" RULE IS CHECKED ON EVERY LOOP THAT POSTS, BY A DRY RUN THROUGH post_board AND sports_early.post (results/studies/daily_1227/dry.py / early_dry.py), never by reading one loop. (2) THE 🗓️ SECOND-NIGHT HOLD READS NBA DOGS ONLY, so under the core it has nobody to hold: a dog the core drops passes through it unsaid (no "waits for its report" line, no morning price kept); the core off = the hold as built. (3) 🚫 A SUSPENDED COACH IS NO "WHO PLAYS IS UNKNOWN" HOLD (sports.SUSP_COACH / susp_is_coach in susp_fresh - by the word "coach" or by the head coach's own name off the coach table; LSU was held on "plays without suspended coach Will Wade"); a player's suspension still holds. (4) A RECORD THAT OPENS ITS OWN SENTENCE IS NEVER A SCORE ("🗑️ Jazz is about to get their cheeks clapped. 8-23 — they been complete ass." was cut off the Pacers card as "a 8-23 score that isn't in their last 6 games" - the Jazz were 8-23; sports_card_check.facts). (5) ⚖️ THE HOT HOCKEY DOG'S -2 (10/29) STAYS AND HAS A JUDGE ON FRESH ROWS: every close 2018-26 271-451, -12.2% on 722 against -4.8% for the other dogs; the season the study never saw 27-29, +12.3% on 56 (a random 56 of the old ones as good 87 of 2,000), its old tag 19-11 at 30 - a judge that counts rows already seen is a decision made in advance, so a new tag logs from the 12/28 games (sports_leads.NHL_HOT_DOG_JUDGE_TAG): at 40 graded over +5% = the -2 comes off, -10% or worse = it stays for good, between = again at 80. (6) THE 🏀 NBA FAVORITE PLAY'S POOL IS A +4% BET AT THE CLOSE - ½u TO 1u, NEVER MORE; 1u STAYS UNTIL THE MONDAY REVIEW READS IT (S2: the band -150..-101 off a 20+ win or at a home dog in its games 31-60 283-190, +4.4% on 473, both halves, a random set as good 1 of 2,000, against -10.7% on 1,232 for the band with neither; the tracker's -16.1% on 51 is every price, not the play's band) - never re-studied without new games, never sized up off its funnel's +23%. THE TAGS THE CORE MADE MOOT (26 NBA-dog tags, 55 football tags - the NBA floor's judge frozen at 6-13, 19 of 20) KEEP LOGGING; at its judge each is read for the kind's way back at a Monday review, never for a weight on a board that does not bet the kind.
