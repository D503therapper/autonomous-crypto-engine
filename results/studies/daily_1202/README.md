# 12/2 daily studies

The owner's daily routine: the board check, yesterday's picks, the lead tracker and ten NEW studies.

**In one line:** the board passes (⭐ New Hampshire +180 2u and Morehead St +105 2u, both the college hoops dog
slot; Kent State's price ran past -150 before 8 AM); yesterday went 2-3 on the board (-0.98u) and 1-0 in the early
box (+0.87u) with no pick bug; and today's one wired thing is yesterday's question asked one step earlier:
**from the 12/3 games an NBA or hockey dog whose top-minutes man sat its last game reads 1 less on its dog score** -
the morning price reads as if he might play, and he stays out three times in four. Four bugs fixed off the board
check (27 more misplaced venues and the geocoder rule that made them; a glass line on a team that loses the glass; a
"road dog" reason said about a road favorite; the defense reason with no card line). Four leads with tracker tags,
two watches, the rest dead. **No posted pick, price or size changed.**

Prices: ESPN's close at its own juice, regular season, what a team did before tonight (no look-ahead), every cell
fixed before the run. Schedule studies 2018-26 (train 2018-21 / held 2022-26); every side cell is read as WINS
AGAINST THE NO-VIG PRICE with a PRICE-MATCHED placebo (2,000 random sets, the same count out of each 25-cent price
bin) and ESPN's open (2023-26) as the second price. S1 / S2 / S3 / S8 are priced at the EARLY number - the paid 8 AM
look (15:00Z on game day: NBA 2020-22, hockey 2021-23) and ESPN's open (2023-26) - because the question is the hour
the board bets. **About 450 cells were cut - about 20 clear |z| 2 by luck.** The paid football history was not pulled
or re-cut.

**Not re-run (checked first with `seen.py`):** everything in the 12/1 and earlier lists. Dropped today because
answered before: blown leads / the box's largestLead and leadPercentage (11/13, 11/22 - no train half yet), the
fast break and points off turnovers (11/22), NBA technicals (11/13), NHL totals of every kind (10/14-10/29), very
high / low totals as a number (11/1, 11/3), strength of schedule in the pros (11/x S4-S6), the conference title game
(11/27 - a watch), the temperature shock (10/x), the over / under streak, the 3rd game in 4 nights AT THE CLOSE
(11/14, 11/17), the NBA rested dog against a second-night favorite at the close (11/17 #20) - and at the early price
it was already in yesterday's S1 file (below). **Caught after running, NOT counted:** the college hoops team in its
first game back from an island / overseas tournament (x8) - that is the built 11/5 weight's ground (the road dog back
from a neutral-site event, -2).

## 1. The board check (12/2)

| pick | size | check |
|---|---|---|
| ⭐ New Hampshire +180 vs Harvard (the college hoops dog slot, dog read 8) | 2u | 2u is the slot's OWN size at a read of 5+ - no `best_2u` stamp (the 12/1 rule: the ⭐'s raise is for a Lock / a Dog of the Day); the ⭐ sits on the bigger edge of two 2u plays; Action Network +180 |
| Morehead St +105 vs Bellarmine (the dog slot, read 5) | 2u | Action Network +100 - inside the band |
| Over 147.5 (-110) Austin Peay @ Wyoming (the altitude over, posted 12/1) | 1u | Laramie, 7,200 ft, a home floor; the number is 148.5 now |

Two board plays on two games, nothing past -150 / +350, one pick a game, units on every pick, `slate_check.json`
85 games / 74 looked at / no problems, `pick_check.json` all passes. Kent State -148 (the college max play) is not
on the board: the price was -162 at the post - the -150 rule.

**What the check found - four bugs, each fixed with a test. None touches a pick, a price or a size.**

1. **27 MORE MISPLACED VENUES, AND THE RULE THAT MADE THEM** (`venue_scan.py`, `venue_games.py`). The morning's
   fix found six cities by their clock. Reading every key in `venues.json` against its own state finds the rest:
   the geocoder asked for 10 answers and, when none was in the named state, took the biggest town of that name
   anywhere. "Riverdale|NY" (Manhattan - 138 home games, one tonight) is a street in Glendale, California **on Pacific
   time**; "Hamilton|NY" (Colgate, 162 games) sat in Ohio and "Clinton|SC" (Presbyterian, 153) in Maryland - the
   right clock, the trip 500 miles wrong; a country in the state slot read as an American town: "Nassau|Bahamas"
   (197 games - the Atlantis tournament) a beach in Delaware, "Saint Thomas|Virgin Islands" (97) in North Dakota,
   "George Town|Cayman Islands" (78) in South Carolina, "Montego Bay|Jamaica" (31) in Maryland, "Freeport|Bahamas"
   on Long Island, "Rome|Italy" in Georgia, "Paris||" in Texas, "Shanghai" in Alabama, "Tokyo" in Texas, "Madrid||"
   in Iowa, "Sydney|NS" in Australia. `sports_data.VENUE_FIX` carries all 27, and the root is fixed
   (`sports_weather.pick`): a named state - or a country in the state slot - that none of the answers is in means the
   town is UNKNOWN (no height, no clock), never a guess; the geocoder is asked for 100 answers, and the Canadian
   provinces it did not know are in the table. After the fix the scan finds no venue outside its state.
   Test `test_daily_1202_a_town_the_geocoder_cannot_place_in_its_state_is_unknown_and_27_more_venues_are_fixed`.
2. **A GLASS LINE ON A TEAM THAT LOSES THE GLASS** (`card_dbg.py`, `reb_dbg.py`). The ⭐ New Hampshire card says
   "🧲 Rebounds a night over the last 4: New Hampshire 33, Harvard 26. Second chances are ours." The counts are true -
   and against D1 teams New Hampshire get OUT-rebounded by 7 a game, worse than Harvard's 4. A team that misses a
   lot piles up rebounds and still loses the boards. Now the 🧲 box line is said only when our rebound MARGIN on the
   year (D1 games in college) is 0 or better and better than theirs (`sports_breakdown_v24.glass_ours` / `BOX_D1`),
   and a college team's "last 4" box games leave its non-D1 tune-ups out like every other "lately" line.
3. **THE DEFENSE REASON HAD NO CARD LINE.** The same leg's dog read is 8 - 2 of it "a defense-first team against a
   bottom-third offense" - and the card said nothing about the defense: the matchup line needs THEIR shooting to be
   poor too (Harvard shoot 46%). Now the leg's defense reason gets our half as a count ("🛡️ D1 teams shoot 37% on
   New Hampshire.") when the matchup line can't stand (`sports_card_sell.DEF_REASON`). Breakdown VERSION 89 - the
   open cards are written again on the next run; the pick, price and units never move. The card comes out at four
   fact lines: the files hold no more for this side.
   Test `test_daily_1202_board_check_the_glass_line_needs_the_glass_and_the_defense_reason_gets_its_line`.
4. **"THAT ROAD DOG" SAID ABOUT A ROAD FAVORITE.** The New Hampshire leg carries the named reason "Harvard have come
   up 6.8 points a game short of their number on the road this year ... that road dog lost 8 of 8 seasons." Harvard
   are the -218 favorite. The 11/4 study is the road DOG (the -2 on that dog's score); the home side across was
   handed the reason whoever was favored. It moved no read here (the home side never had a weight from it) - but a
   named reason can pick a floor play, so it is said only when the road team is the dog tonight
   (`sports.ROAD_COLD_DOG_ONLY`).
   Test `test_daily_1202_board_check_a_road_favorite_short_of_its_number_is_not_that_road_dog`.

**Said plainly, no change made (a settled study):** the Morehead St read is 5 - 2 of it the glass ("out-rebounding
people by +1.2 a game to their -7.1"). On D1 games both teams lose the glass (Morehead St -7.6, Bellarmine -8.4);
the +1.2 is two non-D1 tune-ups. Without the glass the read is 3 and a home dog needs 4. The 11/21 study (S1) read
exactly this - the glass dog with 2+ non-D1 games in its margin -2.8% on 353 against +4.0% on 254 with none, a
random set as bad 609 of 2,000 - and left the weight on every game. Not re-run. The card rightly says no glass line.

## 2. Yesterday (12/1): the board 2-3, -0.98u; the early box 1-0, +0.87u

| pick | result | how it was decided | the read | the close |
|---|---|---|---|---|
| ⭐ UNC Greensboro +130 1u (the dog slot, read 4) | LOST 83-80 in overtime at VMI | 35-36 at the half, 73-73 after regulation, 10-7 VMI in overtime | the efficiency read had them the better team on that floor; a coin that landed the other way | posted +130, closed +124 - beat it by 1.2 points |
| Iowa +110 ½u (the road dog at a read of 3) | WON 67-66 at Purdue | down 36-33 at the half, 34-30 Iowa after it | the first of the road-3 plays this week | posted +110, closed +120 - the close was 2.2 points better |
| Florida St +5.5 (-114) ½u (stack +0.06) | LOST 87-75 at Tennessee | 49-39 at the half and never inside the number again | the tune-up weight, the glass, the money - Tennessee shot it | the same number at the close, -109 |
| Colorado -8.5 (-106) ½u (stack +0.05) | WON 88-56 vs UTEP | 54-24 at the half | UTEP's top scorer Cam McDaniels CAME BACK (14 points in 19 minutes off the bench) and it did not matter; 29 of 48 from the field | the same number, -109 |
| New Haven -1.5 (+104) ½u (stack +0.05) | LOST 72-68 in overtime at Delaware St | 59-59 after regulation, 13-9 in overtime | Delaware St's top scorer Nehemiah Reedus sat AGAIN (the reason held); New Haven turned it over 20 times to 11 | posted +104 on the number, closed -109 - 3.1 points better than the close |
| ⛰️ Over 143.5 (-115) 1u UTEP @ Colorado (the altitude over) | WON 88-56 = 144 | by half a point | Colorado scored 54 in a half | closed 141.5 - the close was two points better, and it still got there |

**The audit:** no pick flags, no false line left up. Two of the three losses went to overtime. Beat the close on 2
of 5 board plays (2 matched the number); the one card bug of the day (the thin air said twice on the Colorado card)
was fixed 12/1.

## 3. The lead tracker (lead_tracker.py, lt_small.py)

Nothing raised, nothing cut. No tag at 100+ graded is clear and steady: money 10+ over tickets -2.3% on 645, reverse
line move -5.0% on 387 (3-14 since 11/29; the NBA alone 21-49, the NHL alone 31-15), 70%+ of tickets +0.6% on 349,
the side lucky from three +5.7% on 295, the new-look dog in games 6-10 52-61 +20.2% on 113 (z +1.6). Loud and small,
left alone: the tune-up spread side 40-24 +19.3% on 64 (the built weight, judged at 100), the football dog the
re-based check drops 12-41 (the rule working), the college payback side 16-27 on 43 (z -2.0), the NBA dog at a 10/21
score of -4 or less 16-42 on 58. **One to watch at its judge:** "college hoops road dog, first game back from a
neutral site (fade)" - the built 11/5 -2 weight's own tag - is 15-17, +28.1% on 32: running AGAINST the weight, and
its rule is "the flagged dogs beating their price at 50 = the weight comes off". Eighteen to go. Judged-small tags:
the paint dog 5-4, the dog facing a paint team 3-7, the deep team's two spread records 7-6 / 5-7, the spread stack
play 8-5.

## 4. The ten studies

| # | study | verdict | the number |
|---|---|---|---|
| S1 | NBA, the EARLY price: the dog whose own top-3 minutes man sat its LAST game | **BUILT - a -1 on the NBA dog score, from 12/3** | 897 of 2,754 where the early price expected 970.1 (z -2.95), -11.1% against -6.8% (the 8 AM look -10.4% / the open -11.8%; placebo 4 of 2,000) |
| S2 | NBA, the EARLY price: the dog FACING a team whose top-3 man sat its last game | DEAD (a watch on one corner) | 733 of 2,088 against 753.1, -6.9% - the pool; with our own three whole 339 of 861 against 317.9 |
| S3 | NBA, the EARLY price: the 3rd game in 4 nights / 4th in 6 that is not a second night | DEAD | the dog 483 of 1,366 against 487.7; the dog across 243 of 707 against 256.0 |
| S4 | NBA / NHL: the price flipped since the last meeting | NHL: LEAD (two tags); NBA: dead | the hockey dog that was the favorite last time 686 of 1,552 against 661.2; flipped to a small favorite 573 of 1,140 against 597.8 (placebo 24) |
| S5 | NBA / college: the book's biggest / smallest total of a team's season | DEAD | the college under at one team's biggest total -5.5% on 2,009 (train +2.6% / held -11.4% - it flips) |
| S6 | NHL: the first game back from the Christmas break (and the last before it) | DEAD (thin) | the dog back 36 of 80 against 31.6; the dog before 30 of 82 against 33.0 |
| S7 | NFL: from game 12, both teams .400 or worse / both .600 or better | DEAD | both bad: the dog 22 of 67 against 24.5, the over +12.7% on 73 (train +23.8% / held +1.3%) |
| S8 | NHL, the EARLY price: the dog whose own top ice-time skater sat its last game | **BUILT - a -1 on the hockey dog score, from 12/3** | 414 of 1,189 against 453.9 (z -2.4), -13.4% against -3.5% (the 8 AM look -21.8% / the open -11.3%; placebo 2 of 2,000) |
| S9 | NHL: the record past regulation (overtime and the shootout) | WATCH | the small favorite 3+ up there against a team 3+ down: 97 of 212 against 112.2 (z -2.1); shootouts alone nothing |
| S10 | NBA / NHL: the longest / shortest price of a team's season | NHL: LEAD (a tag); NBA: watch | the hockey dog at its longest price 155 of 517 against 171.0 (-13.6%, both halves); the NBA 42 of 182 against 51.8 |

## S1 / S8 - a top-minutes man sat the last game (s_today.py s1 s8 -> s_follow.py f1 f1b)

**Yesterday's question, one step earlier.** The 12/1 study found the 8 AM price wrong on a second night because
that is when men sit and the word comes late. The same thing happens whenever a top man is already out: the morning
price leaves room for him to play, and mostly he doesn't.

**The cell, fixed before the run.** A team's three men with the most minutes a game this season to date (NBA: 8+
box games, each man in half of them or more; hockey: the three skaters with the most ice time, 10+ games). One or
more of them was NOT in the box of the team's last game - a fact on file at 8 AM. The side is priced at the EARLY
number and again at the close.

| NBA dog +100..+350 at the early price, 2020-26 | n | won | the early price expected | z | at the early price | the same side at the close | 8 AM look 2020-22 | ESPN's open 2023-26 |
|---|---|---|---|---|---|---|---|---|
| every dog | 5,079 | 1,758 | 1,817.1 | -1.75 | -6.8% | -7.2% | -5.7% on 2,595 | -7.9% on 2,484 |
| all three played the last game | 2,325 | 861 | 847.1 | +0.6 | -1.8% | -2.4% | -0.2% | -3.4% |
| **a top-3 minutes man sat the last game** | **2,754** | **897** | **970.1** | **-2.95** | **-11.1%** | -11.3% | -10.4% on 1,413 | -11.8% on 1,341 |
| ... one man / two or more | 1,893 / 861 | 635 / 262 | 674.0 / 296.1 | -1.9 / -2.5 | -9.4% / -14.8% | | | |
| ... NOT on a second night / on one | 2,239 / 515 | 741 / 156 | 793.6 / 176.4 | -2.35 / -1.9 | -9.7% / -17.2% | | | |
| ... a new absence / missed 2+ straight | 571 / 2,183 | 199 / 698 | 206.1 / 763.9 | -0.6 / -3.0 | -8.5% / -11.8% | | | |
| (after the board) nobody back tonight / a man is back | 2,013 / 741 | 638 / 259 | 703.4 / 266.7 | -3.1 / -0.6 | -13.0% / -6.0% | | | |

By season the cell ran -12 / -3 / -17 / -12 / -17 / -6 / -18 (2020-26) against +12 / -11 / 0 / -20 / +9 / +1 / 0 for
the dogs whose three all played - under them 5 times in 7. A price-matched random set did as badly 4 of 2,000 times
(the one-man half 294, two or more 54, not on a second night 160).

| hockey dog +100..+350 at the early price, 2021-26 | n | won | expected | z | at the early price | at the close | 8 AM look 2021-23 | ESPN's open 2023-26 |
|---|---|---|---|---|---|---|---|---|
| every dog | 3,478 | 1,388 | 1,369.9 | +0.6 | -3.5% | -4.1% | -8.9% on 527 | -2.5% on 2,951 |
| all of our top men played the last game | 2,134 | 914 | 856.1 | +2.6 | +2.1% | +0.9% | +2.6% | +2.0% |
| **a top-3 ice-time skater sat the last game** | **1,189** | **414** | **453.9** | **-2.4** | **-13.4%** | -12.9% | -21.8% on 233 | -11.3% on 956 |
| ... not on a second night / on one | 984 / 205 | 354 / 60 | 376.9 / 77.1 | -1.5 / -2.5 | -11.0% / -24.8% | | | |
| the top SCORER (points a game) sat the last game | 407 | 159 | 157.7 | +0.1 | -3.3% | | | |

By season -23 / -20 / -20 / -13 / +2 / -21 - down 5 of 6. Placebo 2 of 2,000. In hockey the three are mostly the
top defensemen; the leading scorer missing is nothing by itself - which is the man the engine's hockey absence
points already read.

**Why.** The man who sat the last game stays out about 3 times in 4. The dogs whose man stayed out won 638 of 2,013
against 703.4; the ones who got him back are ordinary dogs. **At the close, in the close's own +100..+350 band,
the NBA cell is near the base** (f1: 1,138 of 3,308 against 1,160.4, 2018-26, -5.8% against -4.1%) - like the second
night, it is the morning number that is off, and the board bets the morning number. Favorites in the same spot are
at their price in both leagues (the NBA small favorite 516 of 960 against 505.9; -151..-400 961 of 1,443 against
960.2).

**The five checks, said plainly.**
1. Fair prices - two sources a league, each on its own seasons: all four say it (-10.4% / -11.8%; -21.8% / -11.3%).
2. Blind - the cell was fixed before each run; the "back tonight" split is the reason, not a bet.
3. Most seasons - the NBA under the whole dogs 5 of 7; hockey down 5 of 6.
4. This season - the NBA -18% on 51, hockey -21% on 48. Small, the right way.
5. A second check - the two leagues are each other's; the college twin is built (11/4: the top scorer missed the
   last game); the price-matched placebos are 4 and 2 of 2,000. NOT checked: the board's own replay rows (not on this
   machine).

**So: 1 point, not 2.** For an NBA or hockey moneyline dog on / after the 12/3 Pacific day, one of its three
top-minutes men sitting its last game takes 1 point off the dog score (`sports.TOP_SAT_FROM` / `TOP_SAT_PTS` /
`top_sat_pts` / `mark_sched`, inside STUDY_CAP; `sports_sched.top_sat_last`). Half the usual weight on purpose:
about 450 cells today. A weight, never a gate or a hold - no favorite read, spread, total or size moves, a posted
pick is untouched; unread (the box of the team's LAST game not on file yet, a short season) = 0; `None` in
`TOP_SAT_FROM` = off. On tonight's files it reads 12 of 28 NBA teams and 9 of 30 hockey teams (`live_check.py`).

**The judges.** Tracker tags "NBA dog whose top-3 minutes man sat its last game, the 8 AM price (the -1's judge)"
and the hockey twin, 60 graded each: over +5% = that league's weight comes off; -15% or worse = the five checks for
the full 2.

**The other side of the same table - a LEAD.** The NBA small favorite -150..-101 whose three all played its last
game and who is not on a second night won 555 of 965 where the early price expected 513.3 (z +2.7), +3.7% (the 8 AM
look +3.9% / the open +3.4%; the close moves 0.8 points its way). That is the NBA favorite play's own band. A tracker
tag, judge at 60 - no weight.

**From yesterday's S1 file, never written up:** the rested NBA dog against a favorite on its second night, at the
early price - 224 of 579 against 212.2 (z +1.0), +2.4% (the 8 AM look +2.7% / the open +2.1%) where the same dog at
the close is -2.7%; the close moves 1.5 points its way (t +5.4). The 11/17 read at the close called it dead and it
is - at the close. At 8 AM it is the vig or a hair better. Not re-run; the NBA floor's "favorite on a back-to-back"
lead already logs it.

## S4 - the price flipped since the last meeting (s_today.py s4)

Two teams that met earlier this season; tonight's dog was the favorite that night (or the other way round).

| hockey, 2018-26 at the close | n | won | expected | z | flat | train / held | ESPN's open | placebo |
|---|---|---|---|---|---|---|---|---|
| every dog +100..+350 | 8,498 | 3,297 | 3,351.1 | -1.2 | -5.7% | -7.0% / -4.7% | -4.6% | |
| **was the favorite last time, the dog tonight** | 1,552 | 686 | 661.2 | +1.3 | -0.4% | -6.0% / +4.5% | +9.8% on 470 | as good 76 of 2,000 |
| every small favorite -150..-101 | 5,781 | 3,105 | 3,059.4 | +1.2 | -2.9% | -1.7% / -3.7% | -4.8% | |
| **was the dog last time, the small favorite tonight** | 1,140 | 573 | 597.8 | -1.5 | -8.4% | -6.9% / -9.8% | -6.3% on 383 | 24 of 2,000 |
| ... and WON that meeting as the dog | 532 | 255 | 278.6 | -2.05 | -12.5% | -8.6% / -16.2% | -10.6% | 16 |
| the same flip, favorite -151..-400 | 271 | 155 | 165.4 | -1.3 | -9.9% | +0.3% / -18.0% | -12.4% | 299 |

The same games from both sides: the market moves too far for the team that has come on since the first meeting.
The dog side flips in train (-6.0%), the favorite side holds in both halves. **The NBA is nothing** (the flipped dog
548 of 1,478 against 561.1; the flipped small favorite 372 of 708 against 375.6). One league, z 1.3-2.0, a day of
450 cells: two LEADS - `sports_leads.NHL_WAS_FAV_DOG_TAG` and `NHL_FLIP_FAV_TAG`, judge at 60 each.

## S10 - the longest price of a team's season (s_today.py s10)

15+ priced games in; tonight's no-vig win chance is under every closing one the team has had.

| dog +100..+350 at its longest price of the season | n | won | expected | z | flat | train / held | ESPN's open | placebo |
|---|---|---|---|---|---|---|---|---|
| hockey | 517 | 155 | 171.0 | -1.5 | -13.6% | -12.6% / -14.5% | -21.9% on 193 | 235 of 2,000 |
| NBA | 182 | 42 | 51.8 | -1.6 | -21.3% | +0.3% / -38.5% | -34.8% on 54 | 132 |

The shortest price of a season is at its price everywhere (hockey favorites -151..-400: 305 of 434 against 297.4).
Two leagues the same way and neither clear: a LEAD for hockey (`NHL_LONGEST_PRICE_TAG`, judge at 40), a watch for
the NBA.

## The dead ones and the watches

- **S2, the NBA dog facing a team whose top-3 man sat its last game (early price):** 733 of 2,088 against 753.1,
  -6.9% - the pool. The market has the short favorite. One corner: when the dog's own three all played, 339 of 861
  against 317.9 (z +1.5), +2.4% (the 8 AM look +4.8% / the open -0.5%) - a watch, no tag.
- **S3, the thick of the schedule without a second night (early price):** the dog on its 3rd game in 4 nights or 4th
  in 6: 483 of 1,366 against 487.7; the fresh dog across one 243 of 707 against 256.0. The men sit on the second
  night, not in the thick of it.
- **S5, the book's biggest / smallest total of a team's season:** NBA - the dog at its biggest total 108 of 275
  against 97.5 (train +9.6% / held +0.6%), the total itself nothing (one team's biggest: over -4.0% / under -4.9% on
  557). College - the under at one team's biggest total -5.5% on 2,009 with train +2.6% / held -11.4%, the home
  team's only -9.5% on 1,000 (train -1.7% / held -15.1%): it flips, and there is no over to bet (+0.5%).
- **S6, the NHL Christmas break:** the dog in its first game back 36 of 80 against 31.6 (+9.9%), the total over
  +8.0% / under -16.0% on 95 with the seasons swinging -51 to +37; the dog in the last game before it 30 of 82
  against 33.0. Thirteen games a year.
- **S7, the NFL from game 12:** both .400 or worse - the dog 22 of 67 against 24.5, the over +12.7% on 73 (train
  +23.8% / held +1.3%); both .600 or better - the dog 24 of 68 against 25.0, the over +8.9% on 77 (held +1.4%).
- **S9, the hockey record past regulation - a WATCH:** a team 3+ wins up in overtime and shootouts as a dog 470 of
  1,252 against 495.6 (-10.4%, train -16.7% / held -6.8%, placebo 125); as a small favorite against a team that is
  not, 386 of 766 against 406.0 (placebo 50); against a team 3+ DOWN there, 97 of 212 against 112.2 (z -2.1, -17.5%,
  train -4.2% / held -24.4%, the open -24.6%, placebo 13); the mirror 117 of 204 against 107.8. Shootouts alone
  nothing (234 of 600 against 239.1). A direction (3-on-3 luck gets paid for) and no clear cell: no tag.
- **x8, college hoops back from an island tournament (NOT counted - the built 11/5 weight's ground):** ATS -13.2% on
  255 (train -21.0% / held -9.2%, 6 of 8 seasons down, this season +2.0% on 28, placebo 147 of 2,000) against -5.7%
  on 1,521 back from a mainland neutral site. The island adds something against the spread and not clearly. The
  fixed venues made the read possible (Nassau, the Caymans and St Thomas were in Delaware, South Carolina and North
  Dakota).

## The leads and watches, in one place

- **The built weight's two tags** (S1 / S8): judge at 60 graded each, the 8 AM price.
- **The NBA small favorite at full strength, not on a second night:** 555 of 965 against 513.3 early. Tag, judge at 60.
- **The hockey dog that was the favorite the last time these two met:** 686 of 1,552 against 661.2. Tag, judge at 60.
- **The hockey small favorite that was the dog last time:** 573 of 1,140 against 597.8. Tag, judge at 60.
- **The hockey dog at the longest price of its season:** 155 of 517 against 171.0. Tag, judge at 40.
- **The hockey record past regulation** (S9) and **the NBA dog facing a short team with its own three whole** (S2):
  watches.
- **The built 11/5 road-dog-back-from-a-neutral-site weight:** its tag is 15-17 +28.1% on 32 against it; judged at 50.

## Files

`s_today.py` (S1-S10, x8), `s_follow.py` (f1 / f1b / fx8), `y.py` (the 12/1 machinery, copied), `st.py` / `sf.py` /
`core.py` / `lib.py` / `h.py`, `view.py`, `digest.py`, `seen.py` (the repeat check), `cols.py`; the board check:
`board.py`, `venue_scan.py`, `venue_games.py`, `card_dbg.py`, `reb_dbg.py`, `live_check.py`; yesterday: `yday.py`,
`yday2.py` - `yday4.py`, `early_rows.py`; `lead_tracker.py`, `lt_small.py`, `*_out.txt`. Code:
`sports_sched.top_sat_last` / `was_fav_last` / `longest_price`, `sports.TOP_SAT_FROM` / `TOP_SAT_PTS` /
`top_sat_pts` / `DAILY_1202_LEADS_FROM` / `ROAD_COLD_DOG_ONLY`, `sports_leads.daily_1202_tags`,
`sports_data.VENUE_FIX`, `sports_weather.pick`, `sports_breakdown_v24.glass_ours` / `BOX_D1`,
`sports_card_sell.DEF_REASON`, breakdown VERSION 89. Tests: `test_daily_1202_*` (five).
