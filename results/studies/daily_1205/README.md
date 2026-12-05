# 12/5 daily studies

The owner's daily routine: the board check, yesterday's picks, the lead tracker and ten NEW studies.

**In one line:** the board's six plays are inside every sizing and price rule; the check found **three card bugs of
one family** (the Oakland class, in the pools the earlier guards never reached - a season scoreboard set against a
schedule clearly tougher than ours, their record as the dog run up at teams rated above us, a trash tail hung on a
loss to a better team), fixed at the root with a test. Yesterday went **2-0, +1.15u**. The tracker judged one built
weight at its own rule and **it stays** (the college football scoreboard-over-yards spread weight, 24-26 at its 50).
Today's ten studies found **one thing worth a weight: THE BUILDING** - a college hoops team's own home edge carries
over from the two seasons before and the books price home court about flat, so the home team in a weak building is
over-priced. From the 12/6 games a small home favorite there reads 1 point less (half the usual fade) and the spread
rank reads it; six more tracker leads (the early league game, the NBA short night, the NFL cross-conference home dog,
the NFL dog a week after facing the best). **No posted pick, price or size changed.**

Prices: ESPN's close at its own juice, regular season, what a team did before tonight (no look-ahead), every cell
fixed before the run (the follow-ups in `s_follow.py` are marked as follow-ups). 2018-26 (train 2018-21 / held
2022-26; the box-score studies in college hoops and hockey train 2021-23 / held 2024-26); every side cell is read
as WINS AGAINST THE NO-VIG PRICE with a PRICE-MATCHED placebo (2,000 random sets, the same count out of each 25-cent
price bin) and ESPN's open (2023-26) as the second price. S6 / S7 also read the paid football history's FIRST FAIR
number (`tools/early_football_study.py` ready_at / fair, 2020-26) - off the files on disk, **nothing pulled or
re-pulled, no paid call**. College hoops is D1-vs-D1. **About 1,400 cells were cut - about 70 clear |z| 2 by luck
and a handful |z| 3.**

**Not re-run (checked first with `seen.py`):** everything in the 12/4 and earlier lists. Dropped today because
answered before: football in the rain (10/10, 10/15), the first-half line (10/29, 11/3, 11/28 - the tape is read on
12/19), the price through pick'em / a favorite that flipped (10/10), balanced scoring and the one-man team (11/25),
home openers and the first home game after a road stretch (12/3), the cosmetic margin and the back door (11/11,
11/19), the swing team (11/24), the returning skater in hockey (priced), the rematch total (11/11), the upset winner
(11/4), the home / road record as a card fact (12/3 - "the last 3 there"), the dog with the better record (12/3),
the goalie's workload / rust (10/8-10/20), key numbers, referees, national TV. **Could not be run:** kicking and
special-teams scores (no column in the box files), attendance, the stack play's replay with today's flag (the 11/16
replay rows are not on this machine).

## 1. The board check (12/5)

| pick | size | check |
|---|---|---|
| 🔍 C Michigan +136 vs Ohio (the college hoops gap play: the efficiency read 57.7% against a no-vig 40.7%, a gap of 17) | 2u | the gap play's 2u needs a dog read of 6 - it is 6 (the ratings 4, the study angles 2); a home dog whose gap IS 15+ takes no home point off; no second source lists the game (flagged, never held) |
| Nebraska +110 at Creighton (the dog slot, read 4: "the favorite lost its last" + the ratings) | 1u | a read of 4 is 1u (2u from 5); a true road dog; Creighton's loss was their 9th game - the season-low rule needs 10 |
| Youngstown St +102 at Robert Morris (the dog slot, read 4) | 1u | two a night, the best reads first; Action Network has -105 on the same side |
| NC A&T -5.5 (-113) at MD Eastern (the spread stack +0.07: their top scorer sat, the tune-up, the glass) | ½u | the one spread unit play; -113 is inside the -127 the stack's 56% can pay |
| Southern Miss +16.5 (-103) at Oregon St (the stack +0.05: their top scorer sat, lucky from three) | ½u | three stack plays a night at most; **the second source has +17.5 (-108)** - we posted a point short of the consensus number (flagged in the run log, the pick check and the health line; never held) |
| 🔍 Lindenwood +100 vs Omaha (the gap play, added 8:18 AM: the efficiency read 74.9% against 47.8%) | 1u | a read of 4 = 1u |
| Buffalo +185 (early, posted 11/27 for today's MAC title game) + six ⛰️ altitude overs at 1u | ½u / 1u | each over at -106..-115, inside -130; none on a game the board is on |

No ⭐ today and that is the rule working: the biggest play (C Michigan 2u) reads 41.9% against the 42.4% its price
needs, so it can't carry the ⭐, and the ⭐ is never the smaller bet. One pick a game, nothing past -150 / +350, units
on every pick, no puck line, no Saturday NFL; `slate_check.json` 149 games / 141 looked at / no problems;
`pick_check.json` all passes. The card audit names three SHORT cards (C Michigan 5 lines, Lindenwood 5, Southern
Miss 3 - "the engine holds no more facts for this side"): true as the files stand, said every hour.

**Said plainly, no change made:** the tennis odds key is refused (`THE ODDS API FAILED - HTTP 401`, every run today;
Bovada's fallback 404) - the last prices stay. That is the owner's key, not a code bug.

**What the check found - three card bugs, one family, fixed with one test. No pick, price or size is touched.**
(`card_dbg.py` rebuilds a posted card off the files; `role_dbg.py` prints a team's season with each opponent's
rating against ours.)

1. **THE SEASON SCOREBOARD AGAINST A TOUGHER SCHEDULE.** The Nebraska card: "🛡️ Nebraska gives up 67 points a game
   this year; Creighton gives up 76. Our D is the better one." Creighton's schedule ran 82 rating points tougher
   (Louisville, Gonzaga, Iowa, TCU, Michigan). The NC A&T card: "📊 NC A&T scores 80 points a game this year; MD
   Eastern manages 60" - ours counts 90 on Wash Adventist (not Division I), theirs were at Wake Forest, High Point,
   Boston College, Rhode Island, DePaul: a schedule 260 points tougher. The 11/24 and 12/3 guards covered the refill
   (`fill_facts`) and the sell lines; the first pool (`more_facts`: the 🛡️ / 📊 season scoring lines and the season
   margin line) never asked. Now (`sports_breakdown_v24.SEASON_FAIR`): in college those lines read Division I games
   only in hoops (and say "against D1 teams"), and are no line when their schedule ran SCHED_EDGE+ tougher than ours.
2. **THEIR RECORD AS THE DOG.** "💸 7 losses in 7 games as the underdog for MD Eastern this season" - six of the
   seven were at teams rated above NC A&T. The 11/16 rule ("a record with a loss to a team rated above us in it is
   never held against that team") now covers the deep refill's dog / favorite record of THEIRS.
3. **A TRASH TAIL ON A LOSS TO A BETTER TEAM.** Under the Nebraska pick: "Creighton ain't ready for this shit —
   Creighton dropped their last game 96-69 to Louisville." Louisville are rated above Nebraska; the 12/3 rule said
   the loss plain and still drew its tail from the everyday pool. A plain loss line now carries a tail about OUR side
   only, in one shape ("Creighton lost their last one, 96-69 to Louisville. We on Nebraska.") - `PLAIN_TAIL`.

On the way: a school the ratings don't hold (a non-D1 tune-up) read as 1,500 and so "rated above" every team under
it - `_tougher` now answers no for an unrated opponent (`RATED_ONLY`). The cards rebuilt: Nebraska keeps seven
lines (the 🛡️ comparison gives way to "📊 Nebraska this season: 87 points a game scored, 67 allowed" and the top
scorer), NC A&T keeps seven (the 💸 and the 80-60 lines give way to the glass and its own last 3). Breakdown
VERSION 92: open cards are written again on the next run (words only).
Test `test_daily_1205_board_check_a_season_scoreboard_run_up_on_a_softer_schedule_is_never_set_against_theirs`.

## 2. Yesterday (12/4): 2-0, +1.15u; neither beat the close

| pick | result | how it was decided | the read | the close |
|---|---|---|---|---|
| ⭐ FDU +100 ½u vs Lafayette (the daily floor's college hoops fallback, dog score 2.46) | WON 78-74 | 41-39 at the half, 37-35 after it - in front by a basket in both | "the stronger team" at home; the weighed read 50.3% against 50.0% needed - a coin at a fair price | opened +102, posted +100, closed +100 - the same number |
| Sharks +130 ½u at the Islanders (the daily floor's second play, dog score 4.5, added 10:47 AM) | WON 3-2 | 0-1 after one, three in the second, 1-0 Islanders in the third; Askarov over Varlamov | the dog score under the hockey Dog's gate of 6, so a ½u floor play; they had beaten the Islanders 3-2 on 11/9 (the card's lead) | opened +145, posted +130, closed +136 - the close was 1.1 points better |

No early play and no live bet graded that day. Pick audit: no flags; one card-check catch every render (Askarov's
numbers held off the card until the goalie page confirmed him - the 11/17 rule working, the line showed once he
was). **The lesson:** two ½u floor plays, two one-score wins - the floor did its job on a thin Friday (a unit play
on the board, both at a fair price) and neither number moved our way; nothing to fix.

## 3. The lead tracker (lead_tracker.py, lt_small.py, lt_crossed.py, lt_first.py)

**One built weight reached its judge - it stays.** "college football spread side, scoreboard 6+ a game over its
yards (fade)" is the record of the 11/10 rank weight (-0.02); its rule, written that day: *judge at 50: the flagged
side covering 52%+ = it comes off.* The first 50 graded covered **24-26 (48.0%)**, all 51 25-26 - under 52%, so the
weight stays as built (`lt_first.py` reads a spread tag at its judge size; `lt_tag.py` only read moneylines). Its
moneyline twin (the college dog 6+ over its yards, the built -1) is 2-8.

Nothing else raised or cut. Crossed a round number with no judge due: the tune-up spread side **48-29, +19.0% on
77** (its judge is 100; 34-17 in November, 14-12 in December), the college host back from 3+ neutral games 15-15 on
30 (a lead, nothing). No tag at 100+ graded is clear and steady: money 10+ over tickets -3.0% on 683, reverse line
move -4.0% on 412 (hockey 31-16, the NBA 21-51), 70%+ of tickets -1.9% on 369, the side lucky from three +5.3% on
331. Judged-small tags: the paint dog 7-4, the dog facing a paint team 3-9, the spread stack play 8-5 (today's two
ride on it), the deep team's two spread records 7-6 / 5-7. Yesterday's nine new stamps log on the real files
(`live_check.py`: 108 sides read for 12/5-12/7).

## 4. The ten studies

| # | study | verdict | the number |
|---|---|---|---|
| S1 | College hoops, THE DECEMBER LEAGUE GAME: last season's league mates meeting before Jan 1 on a true home floor (four of today's six plays) | **LEADS (two tags)** | the home side ATS -9.2% on 972 (train -7.3% / held -10.4%, 9 of 9 seasons down; against the non-league home side a random set as bad 46 of 2,000), the home favorite -151..-400 167 of 271 against 180.5; the road dog 160 of 412 against 147.1, +4.4% |
| S2 | NBA / NHL / college hoops, THE SHORT NIGHT: a top-3 minutes man PLAYED the last game at 60% or less of his minutes, no blowout | **LEADS (two tags) - the NBA** | the NBA team off one covers: ATS +11.8% on 296 (train +20.5%, 4 of 4 / held +4.3%), the dog facing it 25 of 97 against 34.8 (z -2.1, placebo 12 of 2,000); hockey thin (42 dogs), college the other way and inside the vig |
| S3 | NBA / college hoops, THE RETURN: a top-3 minutes man played the last game after missing 2+ straight | DEAD | NBA dog 132 of 374 against 132.3; college dog 81 of 237 against 82.6; the college favorite that LOST the game he came back in 31 of 61 against 40.3 - 61 games |
| S4 | NBA / NHL / college hoops, THE BUILDING: a team's own home edge over the two seasons before | **BUILT (college hoops): -1 point on the small home favorite, ±0.02 on the spread rank** | the home team in a bottom-fifth building: ATS -8.4% on 5,066 (placebo 2 of 2,000), laying points -10.5% on 3,440 (0 of 2,000), the small favorite 357 of 723 against 386.4 (z -2.2, 9 of 9 seasons down, placebo 23 of 2,000) |
| S5 | NHL, THE GOALIE OFF HIS OWN SHUTOUT / HIS OWN 5+ NIGHT (tonight's starter's last start) | DEAD on the moneyline | the dog whose goalie is off a shutout 139 of 322 against 131.5; off a 5+ night 419 of 1,103 against 426.1; the puck line (not played) -10.6% on 997 off a shutout |
| S6 | NFL, AFC AGAINST NFC (the close and the first fair number) | **LEAD (one tag)** | the home dog in a cross-conference game 64 of 211 against 77.8 (z -2.0), -20.8% (train -30.6% / held -13.2%, placebo 54 of 2,000); at the first fair number 52 of 175 against 64.4; the same-conference home dog -3.5% early |
| S7 | All five leagues, THE GAME AFTER FACING THE BEST: the last game was against a top-tenth team (football also at the first fair number) | **LEAD (one tag) - the NFL** | the NFL dog 37 of 133 against 47.0 (z -1.8), -29.3% (both halves; on the road in that game 13 of 64, ATS -25.8% on 183); the first fair number 32 of 103 against 37.5; college football early 39 of 134 against 46.7; the NBA ATS -9.2% on 811 after one on the road; college hoops and hockey nothing |
| S8 | College hoops / NBA / NHL, WHERE THE FAVORITE LOST ITS LAST (the built +2's ground: at home, on the road, a neutral floor, how long ago, by how much) | DEAD - the +2 needs no correction | the college dog facing a team that lost its last: at home -1.4% on 2,403, on the road -3.6% on 4,804, inside 3 days -1.9%, 4+ days -2.3%, by 10+ -2.3% - one number; on a neutral floor 222 of 543 against 195.7 (a watch) |
| S9 | NBA / college hoops, THE STAR'S QUIET NIGHT: the top scorer played his minutes and scored 40% or less of his average | WATCH (college, the quiet night in a WIN) | the college dog FACING a team that won with its star quiet 51 of 188 against 67.6 (z -2.6, 6 of 6 seasons down, placebo 20 of 2,000) - but the small favorite facing one won 38 of 57 against 30.3: the bands disagree; the NBA nothing |
| S10 | NBA / college hoops / NFL, THE NIGHT THE DEFENSE BROKE: the last game was the most points allowed of the season, 10+ games in | DEAD (a watch on the college total) | NBA dog 81 of 212 against 74.9 (halves -21.7% / +29.6%), college dog 180 of 525 against 185.3, NFL 24 of 62; the college UNDER after a team's worst defensive night -8.6% on 1,514 (the over -0.6% - no play) |

## S4 - THE BUILDING (s_today.py s4 -> s_follow.py f4; sports_building.py)

**What was asked.** The books price home court about flat - a few points for everybody, more for a mile of
altitude. Is a team's OWN home edge a thing that carries over, and does the price have it? A team's HOME EDGE =
(its margin a game at home - its margin a game on the road) / 2 over the **two seasons before** this one - Division
I games on true home floors, 12+ of each - ranked among the teams that have one. The cells, fixed before the run:
the top fifth / tenth ("a strong building") and the bottom fifth / tenth ("a weak building"), the home team and the
visitor.

**College hoops, the home team in a WEAK building (the bottom fifth):**

| cell | n | result | train / held | seasons | placebo |
|---|---|---|---|---|---|
| against the spread | 5,066 | -8.4% (the visitor -0.6%) | -10.6% / -6.6% | 8 of 9 down | 2 of 2,000 random home sides as bad |
| ... laying points (follow-up) | 3,440 | -10.5% (the visitor getting them +1.5% - about 53 covers in 100) | -11.9% / every held season down | 9 of 9 down | 0 of 2,000 |
| small favorite -150..-101 | 723 | 357 won, the close expected 386.4 (z -2.2), -11.6% | -14.0% / -10.0% | **9 of 9 down** | 23 of 2,000 same-price sets as bad; the open -9.7% |
| favorite -151..-400 | 1,635 | 1,085 against 1,095.1, -5.1% (the base -2.9%) | -5.4% / -4.9% | | 144 of 2,000 |
| dog +100..+350 | 1,253 | 477 against 463.4, -1.4% | -2.6% / -0.5% | | at its price |

**The honest part.** (1) It is a STEP, not a slope (f4): by fifth of building the small home favorite is -11.6% /
-0.1% / -1.5% / -2.0% / -2.3% and the home side against the spread -8.4% / -2.7% / -5.2% / -4.9% / -2.6% - only the
bottom fifth; a strong building is not under-priced. (2) The second definition says the same thing more quietly:
off ONE season back the home side is ATS -6.2% on 4,910 (placebo 186 of 2,000; laying points -7.9%, 34 of 2,000)
and the small favorite -8.7% on 696 (z -1.3) - a noisier measure of the same thing. (3) The home DOG in a weak
building is at its price: it is the home team the book likes that is over-liked. (4) Who they are: mostly good
road teams - this season Toledo, Belmont, Charleston, UC Irvine, Lamar, SF Austin, Coastal: a team as good away as
at home gets the same home points as everybody. (5) The NBA and hockey lean the same way against the number and are
not built: the NBA home team in a bottom-tenth building ATS -7.2% on 965 (both halves), the hockey home side in a
weak building -7.4% on the puck line (not played) with the visitor as a favorite -151..-400 255 of 360 against
229.5 (z +2.8, both halves; past the -150 rule). (6) ~1,400 cells today; the small favorite's z is -2.2 - it is the
nine seasons and the 5,066-game spread table behind it that make it more than a draw. (7) The stack play's own
replay rows are not on this machine, so the spread weight goes on the RANK only - the 11/20 tune-up's path.

**What is wired, from the games of the 12/6 Pacific day** (`sports.NCAAB_BUILDING_FROM`, None = off;
`sports_building.weak`; true home floors only; unread - no D1 set, a building without two seasons on file - =
nothing):

- a college hoops HOME moneyline favorite -150..-101 in a weak building reads **1 point less** on its weighed read
  (`NCAAB_BUILDING_FAV_W` -0.01, floor own - FAV_CAP; `weigh_ncaab_building_fav`) - HALF the usual favorite fade on
  purpose. It only ever lowers a favorite's read (the favorite slot's and the college max play's band); no card
  line (a fact against our own side never goes on a card).
- the SPREAD RANK reads -0.02 on a home side laying points there and +0.02 on the visitor getting them
  (`ncaab_building_spread_w` in `rank_p`) - NOT in the ½u stack play's stack. With leans off it changes no pick.
- the judges: `sports_leads.NCAAB_BUILDING_FAV_TAG` at 50 graded (the faded favorites at -4% or better = the weight
  comes off; -12% or worse = the five checks for the full -0.02); `NCAAB_BUILDING_SPREAD_TAG` at 100 graded (the
  visitor under 50% covered = the rank weight comes off; 54%+ = the stack play's replay for a place in the stack);
  the home bench of the same games logs beside it.

On the real files (`live_building.py`): 365 buildings ranked this season, 73 weak; today's slate 37 of 175 games in
one. Test `test_daily_1205_the_weak_building_takes_a_point_off_the_small_home_favorite_and_orders_the_spread_rank_from_the_12_6_games`.

## The leads (tracker tags from the 12/6 games; sports.DAILY_1205_LEADS_FROM / mark_building / mark_1205)

- **S1 - the December league game.** Two teams that met in last season's Jan 10 - Mar 8 schedule (league mates;
  `sports_building.league_early`) meeting before Jan 1 on a true home floor. The home side fails its number: ATS
  -9.2% on 972 (train -7.3% / held -10.4%; 9 of 9 seasons down; laying points -11.7%, a random set of non-league
  home sides as bad 17 of 2,000), and as a favorite -151..-400 167 of 271 against 180.5 (-12.3%, both halves the
  same, placebo 17 of 2,000 - past the -150 rule). The road dog 160 of 412 against 147.1 (z +1.4), +4.4% (train
  +1.0% / held +6.5%) against -6.7% for the non-league road dog; the under -7.6% (the over -1.3%). Too thin on the
  bet band for a weight. Tags: "college hoops home spread side in a league game before Jan 1 (fade) (lead)" (judge
  at 60: 52%+ covered = dead), "college hoops road dog in a league game before Jan 1 (lead)" (judge at 40: +10% or
  better = the five checks). Today's board had it on its side twice (Nebraska, Youngstown St on the road) and against
  it once (C Michigan at home).
- **S2 - the NBA short night** (`sports_sched.short_night`). All three top-minutes men played the last game and
  one of them at 60% or less of his usual minutes, in a game decided by under 20 (foul trouble, a knock, a benching -
  about 33 team-games a season). The market marks that team down and it covers: ATS +11.8% on 296 (train +20.5%, 4
  of 4 seasons / held +4.3%), as a favorite -151..-400 55 of 70 against 46.3; the dog FACING it 25 of 97 against
  34.8 (z -2.1), -36.8% (train -53.6% / held -19.7%, placebo 12 of 2,000). The opposite of the man who SAT (12/2):
  a man who played and left is back. Thin and train-heavy: two tags, judge at 30 each.
- **S6 - AFC against NFC.** The NFL home dog loses (11/14); it loses in cross-conference games: 64 of 211 against
  77.8 (z -2.0), -20.8% (train -30.6% / held -13.2%, placebo 54 of 2,000), at the first fair number 52 of 175
  against 64.4 (-23.2%), against the spread the home side -11.3% on 604 - and the same-conference home dog is -3.5%
  early. The road favorite there 106 of 143 against 94.7. One tag ("NFL home dog in a cross-conference game (fade)
  (lead)"), judge at 30; tomorrow's Titans +168 is the first.
- **S7 - the game after facing the best** (`sports_sched.faced_best`: the last game was against a team in the top
  tenth of the ratings, tonight's opponent is not one). The NFL dog: 37 of 133 against 47.0 (z -1.8), -29.3% (train
  -19.2% / held -37.8%, the open -37.6%); when that game was on the road 13 of 64 (z -2.6, placebo 2 of 2,000) and
  ATS -25.8% on 183 with the side across +17.0%; when it got run 10 of 51. At the first fair number 32 of 103
  against 37.5 (-25.4%; the same sides -28.9% at the close - the early number does not have it either); college
  football early 39 of 134 against 46.7, got run 19 of 73 against 24.8 (both halves). The NBA: ATS -9.2% on 811
  after facing one on the road (train -13.0% / held -6.2%) - a watch. College hoops ATS -5.4% on 4,674 (the base),
  hockey nothing. One tag ("NFL dog whose last game was against a top-tenth team (fade) (lead)"), judge at 30.

Test `test_daily_1205_the_short_night_the_cross_conference_home_dog_and_the_game_after_the_best_are_leads_and_move_nothing`.

## The dead ones and the watches

- **S3 - the return.** A top-3 man back last game after missing 2+ straight: NBA dog 132 of 374 against 132.3,
  small favorite 85 of 149 against 79.0; college dog 81 of 237 against 82.6. The college favorite -151..-400 that
  LOST the game he came back in 31 of 61 against 40.3 (z -2.5) - 61 games. Priced.
- **S5 - the goalie off his own shutout / 5+ night.** The moneyline has it: the dog whose goalie is off a shutout
  139 of 322 against 131.5, the dog facing one 207 of 538 against 209.2; off a 5+ night 419 of 1,103 against 426.1.
  The puck line off a shutout -10.6% on 997 (both halves) - not played.
- **S8 - where the favorite lost its last.** The built "+2, the favorite lost its last game" stands on one number
  wherever and whenever the loss was: the college dog facing a team that lost its last 2,864 of 7,750 against
  2,788.7 (-2.1%, against -9.4% on 10,644 facing a team that WON its last, z -3.9 - the weight's ground); at home
  -1.4%, on the road -3.6%, inside 3 days -1.9%, 4+ days -2.3%, by 10+ -2.3%, by under 10 -2.0%. No correction.
  **The watch:** the loss on a neutral floor - 222 of 543 against 195.7 (z +2.4), +7.3% (train +1.0% / held +11.2%;
  the open +12.9%) - the first half flat. Against the spread the side facing a ROAD team that lost its last game at
  home is -7.3% on 4,952 (both halves; the NBA twin -8.0% on 1,832) - a watch.
- **S9 - the star's quiet night.** NBA nothing (38 of 97 / 31 of 90). College: the quiet night in a LOSS is nothing;
  in a WIN the dog facing that team won 51 of 188 against 67.6 (z -2.6, train -26.9% / held -29.1%, 6 of 6 seasons,
  the open -36.2%, placebo 20 of 2,000) and the favorite -151..-400 facing it 37 of 74 against 48.8 - but the small
  favorite facing it won 38 of 57 against 30.3 and the team itself is only 183 against 164.2 over its three bands.
  Three bands that do not tell one story on six box seasons: a watch.
- **S10 - the night the defense broke.** No side in any league (the NBA dog off it 81 of 212 against 74.9 with the
  halves -21.7% / +29.6%). The college total leans over after it - the under -8.6% on 1,514, both halves - and the
  over is -0.6%: no play. The under after a team's BEST defensive night is the base (-1.7%), the over -7.4%.
- **S2, the other leagues.** Hockey: 42 dogs (12 of 42 against 16.3). College hoops: the team off a short night is
  ATS -6.3% on 1,478 (the other way from the NBA, inside the vig) and after one in a win -9.0% on 705 - nothing.
- **S4, the pros.** A watch (above).

## The leads and watches, in one place

- **BUILT (from the 12/6 games):** the college hoops weak building - the small home favorite -1 point, the spread
  rank ±0.02; two judge tags.
- **LEADS (tags, from the 12/6 games):** the early league game (two), the NBA short night (two), the NFL
  cross-conference home dog, the NFL dog a week after facing the best.
- **WATCHES (no tag):** the NBA / hockey building; the college dog facing a favorite that lost its last on a neutral
  floor; the spread side facing a road team that lost its last game at home; the college dog facing a team that won
  with its star quiet; the NBA spread side after facing a top-tenth team on the road; the college over after a
  team's worst defensive night.
- **NEXT:** the stack play's replay with the building flag (the 11/16 rows) before it goes in the stack; the two
  building tags at 50 / 100; the six leads at 30-60.

## Files

`s_today.py` (S1-S10), `s_follow.py` (f4, f1 - the follow-ups), `digest.py` (the short read of the `*_out.txt`),
`sf.py` / `st.py` / `y.py` / `core.py` / `lib.py` / `h.py` (the 12/1-12/4 machinery, copied), `seen.py` /
`fields.py` / `cols.py` (the repeat checks; which game-file columns are full enough to carry a study), `probe.py`
(what the box rows hold), `board.py` / `legs.py` / `card_dbg.py` / `role_dbg.py` / `early_rows.py` (the board
check), `yday.py` (yesterday), `lead_tracker.py` / `lt_small.py` / `lt_crossed.py` / `lt_tag.py` / `lt_first.py`
(the tracker; `lt_first.py` reads a spread tag at its judge size), `live_check.py` (yesterday's stamps),
`live_building.py` / `live_check2.py` (today's wired reads on the real files), `*_out.txt`.
