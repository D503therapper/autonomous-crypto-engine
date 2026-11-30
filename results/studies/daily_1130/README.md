# 11/30 daily studies

The owner's daily routine: yesterday's picks, the lead tracker and ten NEW studies (the board check was done by the
operating manager: ⭐ Flyers +114 2u, Senators -142 ½u, Nuggets +105 ½u - all passed).

**In one line:** yesterday went 1-1, -0.09u with both beating the close - no pick bug; ONE record gap fixed (the pick
journal had no close for a spread pick whose number moved); of the ten studies ONE thing is wired - a correction to a
built weight: from the 12/1 games a college hoops dog no longer gets the "+2, the favorite lost its last game" when
that loss was the favorite's worst scoring night of the season, 10+ games in (it only ever lowers a dog's read) -
plus four tracker leads, two watches, the rest dead. **No posted pick, price or size changed.**

Prices: ESPN's close at its own juice, regular season, what a team did before tonight (no look-ahead), every cell
fixed before the run. Schedule / line-score studies 2018-26 (train 2018-21 / held 2022-26), each held season apart in
the `*_out.txt` files; college hoops D1-vs-D1 only. Second price: ESPN's open (2023-26). The controls (`s_follow.py`,
`s_follow2.py`) read WINS AGAINST THE NO-VIG CLOSE - so a cell is never just "dogs lose" - and a PRICE-MATCHED
placebo: 2,000 random sets with the same count out of each 25-cent price bin. **About 600 cells were cut - about 30
clear |z| 2 by luck, and a placebo of 3 in 2,000 turns up about once on such a day.** The paid football history was
not pulled or re-cut (11/27: nothing new in its files). `view.py <file>` prints one short line a cell; `seen.py
"<regex>"` checks SPORTS_FINDINGS.md for an idea before it is run.

**Not re-run (checked first with seen.py):** everything in the 11/29 and earlier lists. Dropped today because they
were answered before: the title-game rematch and the conference title game (11/27 - a watch), referees (10/31), the
swing team (11/24), wins against what the prices expected (11/21), the NHL second period / the NBA third quarter
(11/23-11/26), NHL East against West (October), the in-state game (11/18), the NBA immediate rematch, after overtime
as a SIDE (every league, 10/16-11/23), the game after 6+ goals (11/20), the star's 40-point / a man's 30-point night
and the free-throw parade (11/28), any one game's box as a spot (11/26-11/28), the mountain team's TOTAL down low
(11/11), the holidays as single days (10/31), the exam break by rest (11/29). **New reads today:** the TOTAL after
overtime, a team's season-high / season-low scoring night, the NBA's two conferences, the NFL team playing out the
string, the mountain team as a road SIDE, the campus floor Dec 15 - Jan 5.

## 1. Yesterday (11/29): 1-1, -0.09u

| pick | result | how it was decided | the reason on the card | the close |
|---|---|---|---|---|
| New Mexico +1.5 (-121) ½u (the college hoops spread stack, +0.05 on two built weights) | WON - won outright 77-71 over Utah State | 43-35 at the half, the second half 36-34 Utah State; Jake Hall 40 on 13 of 19, New Mexico 9 of 21 from three, 10 steals, 8 blocks; Utah State 6 of 22 from three and 7 of 14 at the line, 19 offensive rebounds | both true and both showed up: Utah State a top-25 team on the road in Nov-Dec (its first true road game - the line under the pick) and lucky from three (D1 teams were 54 for 193 against them; New Mexico hit 43%) | opened New Mexico +4.5, posted +1.5 (-121), closed New Mexico -1.5 (-114) - beat the close by 3 points of spread (8 of 8 moved numbers beaten; this one by the most) |
| Celtics +164 ½u (the NBA floor, dog score 2.04: the own read even with the price, +1 for shutting the paint) | LOST 126-105 at the Spurs | up 28-24 after one, 88-94 after three, the fourth 32-17 Spurs; Wembanyama 40 (13 of 15 at the line), the Spurs 52% and 17 of 41 from three; the Celtics 18 turnovers for 22 points | the one named fact held as a share (46 of the Spurs' 126 in the paint, 37%) and did not matter - they scored from the arc and the line | opened +167, posted +164, closed +146 - beat it by 2.8 points of win chance |

**The audit:** no pick flags; 2 of 2 beat the close. One card-check catch - "Celtics are 6-5 on the road", cut as
filler on render (fixed at the root 11/29-11/30 by the operating manager: a home / road record needs 60%+ and up by
2+). The injury lines held: Harris and Quaintance out for the Spurs, Robinson for the Celtics.
**Why 1-1:** no bad input. A ½u floor dog at a fair price lost a fourth quarter to a 40-point night.

**One record gap, fixed with a test.** New Mexico's row in the pick journal (`data/sports/pick_journal.json`, the
file the weekly review reads) said `close: null, beat_close_pts: null` - the number moved, and the 11/26 fix put a
moved number on the close RECORD only. Now a spread pick's journal row carries `close_line` and
`beat_close_line_pts` (0 when the number never moved - then the juice says the rest; no win-% claim across two
different numbers). `sports_clv.journal_row`; test `test_daily_1130_the_pick_journal_keeps_a_spread_picks_closing_number`.

**The ⛰️ altitude over, for Victor (alt.py - the live file read, NOT a study):**
- Live: 2-5, -3.18u at 1u. It took a LOWER number than the closing total on 6 of 7 (1.1 points better on average);
  the five losses missed by 19.5, 2.5, 3.5, 8.5 and 13.5.
- Replay: 499-342 (59.3%), +13.1% at the close 2018-26, 9 of 9 seasons. A 59% bet goes 2-5 or worse about 1 time in
  10. It is judged at 50 graded by its own quit rule (under -5% = off) - not before, and not re-studied.

## 2. The lead tracker (lead_tracker.py, lt_small.py)

Nothing raised, nothing cut. No tag at 100+ graded is clear and steady: money 10+ over tickets -2.4% on 624, reverse
line move -3.3% on 370, 70%+ of tickets -0.0% on 337, lucky from three (fade) 168-92 +5.3% on 260, the spread side
across a lucky team 117-117 -4.5% on 234, the small college favorite away from home -2.3% on 204, the out-rebounded
spread side 99-102 -6.0% on 201, the favorite weighed 2+ under the market -2.4% on 191, the NBA spread favorite
games 1-20 -5.8% on 158, hockey favorite weighed up +0.8% on 135 / down -1.1% on 105, the big-favorite dial +5.2%
on 118, the slight favorite 3+ under the efficiency read -8.2% on 108, the short dog 3+ over it -4.7% on 101. New at
100: the new-look (transfer-heavy) dog in games 6-10, 46-56 +19.5% on 102 (z +1.4 - one month, not clear). Loud and
small, left alone: the tune-up spread side 34-17 +27.3% on 51 (z +2.0 - the built weight, judged at 100), the
football dog the re-based check drops 11-41 on 52 (the rule working), the college payback side 16-27 on 43, the
college dog off a win over a winning team 10-31 on 41, the 4-5 nights' rest spread side 25-34 on 59, the road dog
games 1-3 fade 28-45 +15.3% on 73 (the wrong way - at 100). Judged-small tags: the paint dog 4-4, the deep team's two
spread records 7-6 / 5-7, the spread stack play 7-3.

## 3. The ten studies

| # | study | verdict | the number |
|---|---|---|---|
| S1 | NBA: THE TOTAL THE GAME AFTER OVERTIME | WATCH | after a LOW overtime game (under 250 points) the under +7.0% on 511 (train +4.9% / held +9.2%; placebo 3) - but the cut moves (under 240 +6.6%, under 260 +2.4%); every after-overtime game: over -7.7% / under -1.1% on 911 |
| S2 | NHL: THE TOTAL AFTER OVERTIME / A SHOOTOUT | DEAD | over -4.7% / under -4.2% on 3,358 |
| S3 | COLLEGE HOOPS: THE TOTAL AFTER OVERTIME | DEAD | over -2.6% / under -6.6% on 2,187 |
| S4 | NBA: OFF ITS SEASON-HIGH / SEASON-LOW NIGHT | LEAD (tracker tag) | the dog off its season-HIGH night won 53 of 187 where the close expected 66.1 (z -2.0), -25.1% (train -38.4% / held -13.9%; price-matched placebo 28) |
| S5 | COLLEGE HOOPS: OFF ITS SEASON-HIGH / SEASON-LOW NIGHT | **BUILT - the built +2 taken back, from 12/1** | the dog FACING a team off its season-low night: 267 of 860 against 305.2 (z -2.8), -19.2%; 10+ games in 154 of 545 against 193.1 (z -3.5), -25.2%; the "+2, the favorite lost its last" dog there 129 of 447 against 158.9, -24.1% (8 of 8 seasons; placebo 5) |
| S6 | NBA: EAST AGAINST WEST | LEAD (tracker tag) | in the East's building both dogs lose: the home dog 209 of 647 against 232.6 (z -2.0), -14.3%; the road dog -10.5% on 729; in the West's buildings +2.3% / -0.7% |
| S7 | NFL: PLAYING OUT THE STRING | WATCH (the total) | a .333-or-worse team against a .500+ team from game 12: the over +10.5% on 178 (train -0.7% / held +19.1%; placebo 40); the sides nothing (the bad team ATS -8.7% on 174) |
| S8 | COLLEGE HOOPS: THE MOUNTAIN TEAM DOWN AT SEA LEVEL - THE SIDE | DEAD as asked; a LEAD turned up | down low ATS -6.1% on 484 against -4.3%; the 4,600 ft+ team visiting ANOTHER 4,600 ft+ floor ATS +15.8% on 231 (train +19.7% / held +12.0%, 8 of 8 full seasons; placebo 7) |
| S9 | COLLEGE HOOPS: THE CAMPUS FLOOR WHILE THE STUDENTS ARE GONE | DEAD | the home side Dec 15 - Jan 5 ATS -3.4% on 3,514 against -4.6% all season; the home dog +2.9% on 709 (train -1.2%) |
| S10 | NBA / NHL: THE MOUNTAIN TEAM ON THE ROAD - THE SIDE | DEAD | NBA ATS -4.0% on 617, the dog +1.3% on 210; NHL the dog +1.3% on 77 |

## S5 - the favorite's season-low night (s_today.py s5 -> s_follow.py f5 -> s_follow2.py)

**The cell, fixed before the run.** A D1 dog +100..+350 FACING a team whose last game (a D1 game, inside 6 days) was
its fewest points of the season, with 5+ D1 games before it.

| college hoops dog +100..+350 | n | won | the close expected | z | flat | train / held | ESPN's open | price-matched placebo |
|---|---|---|---|---|---|---|---|---|
| every D1 dog | 19,388 | 6,748 | 6,875.6 | -1.9 | -6.5% | -6.9% / -6.2% | -7.9% | |
| **facing a team off its season-low night** | **860** | **267** | **305.2** | **-2.8** | **-19.2%** | -22.2% / -16.3% | -17.8% on 304 | 3 of 2,000 |
| ... 5-7 games before that night | 230 | 85 | 81.6 | +0.5 | -6.0% | -22.0% / +9.4% | | |
| ... 8-10 | 116 | 38 | 40.8 | -0.6 | -15.9% | -17.3% / -14.2% | | |
| ... 11-15 | 192 | 55 | 68.3 | -2.0 | -22.6% | -19.9% / -25.6% | | |
| ... 16-22 | 193 | 52 | 68.5 | -2.5 | -28.9% | -24.8% / -33.2% | | |
| ... 23+ | 127 | 37 | 45.0 | -1.5 | -25.2% | -27.6% / -23.1% | | |
| **... 10+ games before that night** | **545** | **154** | **193.1** | **-3.5** | **-25.2%** | -23.3% / -27.2% | -29.0% on 194 | 1 of 2,000 |

By season the whole cell ran -25 / -11 / -28 / -25 / -16 / -30 / -14 / -11 (2018-25) against -7 / -7 / -3 / -10 / -9 /
-8 / -7 / -3 for every dog - under the pool 8 times in 8; this season +22% on 24 (all inside a team's first nine
games). On the road -23.5% on 564, at home -11.1% on 296; Jan-Mar -28.6% on 550, Nov-Dec -2.6% on 310. The small
favorite facing that team -10.0% on 296 (z -1.1); ATS -6.7% on 2,500 against -4.5%.

**Where it meets the engine.** `sports.dog_spots` gives a college dog +2 when "the favorite lost its last game".

| the dog whose favorite lost its last game | n | won | expected | z | flat | train / held |
|---|---|---|---|---|---|---|
| all of them (the built +2) | 6,997 | 2,565 | 2,515.5 | +1.3 | -2.9% | -4.9% / -1.2% |
| the loss was NOT its season low | 6,312 | 2,345 | 2,271.7 | +2.0 | -1.3% | -2.8% / -0.1% |
| **the loss WAS its season low, 10+ games in** | **447** | **129** | **158.9** | **-3.0** | **-24.1%** | -25.0% / -23.2% |

The last row by season: -17 / -14 / -19 / -54 / -8 / -41 / -29 / -10; ESPN's open -26.6% on 157; a price-matched
random set as bad 5 of 2,000. The +2 is right on the whole and wrong on exactly this slice: the engine has been
adding two points to the dogs of the one group that loses a quarter of its money. When the favorite WON on its
season-low night (10+ games in): 25 of 98 against 34.2, -30.5% - thin.

**The five checks, said plainly.**
1. Fair prices - the close and ESPN's open: yes.
2. Blind - the cell was fixed before the run; the season's depth and the meeting with the +2 were the named controls: yes.
3. Most seasons - 8 of 8.
4. This season - NOT shown, and it can't be yet: 10+ games in starts mid-December.
5. A second independent check - NOT passed. The NBA twin is nothing (55 of 165 against 58.4 expected). On DISJOINT
   games, "they scored 12+ under their own average last game, not a season low, 10+ games in" is -9.1% on 1,243 with a
   placebo of 764 of 2,000. It is the season LOW or it is nothing.

**So: the plus comes off, no minus goes on.** For a college hoops dog on / after the 12/1 Pacific day the +2 is taken
back when that loss was the favorite's season-low night with 10+ D1 games before it
(`sports.NCAAB_LOW_NIGHT_FROM` / `NCAAB_LOW_NIGHT_PTS` / `mark_low_night` / `ncaab_low_night_pts`, -2 in `dog_spots`,
inside STUDY_CAP; `sports_low_night.night`). It only ever lowers a dog's read - nothing is added to any side, no
favorite read, spread, stack or size moves, a posted pick is untouched. `None` in the constant = the +2 again.
Not replayed on the board: the dog slot's replay rows (the 11/16 funnel cache) are not on this machine, so how many
of the slot's own posted dogs carried it is unknown - one more reason for the smaller step.

**The judge.** Tracker tag "college hoops dog vs a favorite that lost on its season-low night, 10+ games in (the +2
taken back)" at 60 graded: over +5% = the +2 comes back; -15% or worse = the five checks for the full fade. The
won-on-its-low dog is its own lead (judge at 30). Test
`test_daily_1130_the_favorites_season_low_night_takes_back_the_plus_two_from_the_12_1_games`.

## S4 - the NBA season-high night (s_follow.py f4)

A team whose last game (inside 4 days, 10+ games in) was its most points of the season. Its dog +100..+350: 53 of
187 where the close expected 66.1 (z -2.0), -25.1% (train -38.4%, 0 of 4 seasons up / held -13.9%: -14 / -11 / -46 /
+30 on 16 / +1 on 8); ESPN's open -19.5% on 67; price-matched placebo 28 of 2,000; +200 and longer -41.1% on 66; ATS
-7.0% on 489. The college twin is nothing (264 of 773 against 274.4) and the last two seasons are up. A LEAD:
`sports_leads.NBA_HIGH_NIGHT_TAG`, judge at 40 graded. Off its season-LOW night in the NBA: nothing that holds (the
dog -16.1% on 170, +0.2% train / -29.2% held).

## S6 - the NBA, East against West (s_follow.py f6)

| NBA dog +100..+350 | n | won | expected | z | flat | train / held |
|---|---|---|---|---|---|---|
| the East side at home against the West | 647 | 209 | 232.6 | -2.0 | -14.3% | -12.5% / -16.2% |
| the West side on the road in the East | 729 | 240 | 256.7 | -1.3 | -10.5% | -5.2% / -15.4% |
| the West side at home against the East | 502 | 193 | 185.8 | +0.7 | -0.7% | -5.1% / +3.2% |
| the East side on the road in the West | 826 | 296 | 286.2 | +0.7 | +2.3% | +5.3% / -0.4% |
| an East home dog against the East / a West home dog against the West | 930 / 944 | 347 / 356 | 339.6 / 345.2 | +0.5 / +0.7 | -1.2% / -1.9% | |

Both dogs lose in the East's buildings and neither does in the West's. The home dog's price-matched placebo is 33 of
2,000 and ESPN's open says the same (-17.8% on 209), but there is no reason behind it and two dogs that can't both be
the story. A LEAD: `sports_leads.NBA_EAST_BUILDING_TAG` (either dog), judge at 100 graded. The cross-conference total:
over +0.4% on 3,572, under -9.3% - above the base, not a bet.

## S8 / S10 - the mountain team away from home (s_follow.py f8)

**As asked - down at sea level, the side:** dead. College: the 4,600 ft+ team on a true road floor under 2,000 ft ATS
-6.1% on 484 against -4.3% for every road side, the dog -5.5% on 215; first game off the mountain or later, Nov-Dec or
Jan-Mar, nothing. The pros: the Nuggets / Jazz ATS -4.0% on 617, the dog +1.3% on 210; the Avalanche / Utah dog +1.3%
on 77. The price has the trip.

**What turned up - the mountain team on another mountain floor.**

| college hoops road side, against the spread | n | ATS | train / held | placebo |
|---|---|---|---|---|
| every true road side | 26,910 | -4.3% | -4.2% / -4.5% | |
| **a 4,600 ft+ team on a 4,600 ft+ floor** | **231** | **+15.8%** | +19.7% (4 of 4) / +12.0% (+10.6 / +10.1 / +20.5 / +5.5) | 7 of 2,000 |
| a 4,600 ft+ team on a 3,300-4,600 ft floor | 159 | -1.6% | +2.5% / -5.6% | |
| a sea-level team on a 3,300 ft+ floor | 875 | -9.2% | -6.9% / -10.9% | 126 of 2,000 |
| ... its dog +100..+350 | 374 | -17.5% | -10.2% / -23.2% | |

The thin air is priced as the home team's edge, and this visitor lives in it; the sea-level visitor's rows are the
built altitude weight's own ground. 231 games and no moneyline cell (the dog +1.9% on 149, the favorite +8.2% on
119): a LEAD on the road spread side - `sports_leads.NCAAB_HIGH_VISITOR_TAG`, judge at 40 graded (56%+ covered = the
five checks for a +0.02 in the spread stack). Test
`test_daily_1130_season_high_east_building_and_mountain_visitor_are_tracker_leads_and_move_nothing`.

## S1-S3 - the total after overtime (s_follow.py f1)

Sides after overtime were read in every league; the total never was. Hockey and college hoops: nothing (S2: over
-4.7% / under -4.2% on 3,358, after a shootout -3.3% / -5.7%; S3: over -2.6% / under -6.6% on 2,187, off 2+ overtimes
the under +8.4% train / -24.4% held). The NBA: every game after an overtime game inside 3 days, over -7.7% / under
-1.1% on 911. Split by that game's own scoreboard, the under after a LOW overtime game (under 250 points) is +7.0% on
511 (train +4.9%, 2 of 4 seasons / held +9.2%: -7 / -1 / +13 / +24 / +79 on 15; placebo 3 of 2,000) - and the cut
moves: under 240 +6.6% on 353, under 260 +2.4% on 668, under 230 +3.6% on 201; "stayed under its own total" +9.0% on
128 with the train half down. A WATCH - no NBA total is played but the main-guys-sit over; re-read at the All-Star
break.

## S7 - the NFL team playing out the string

From a team's 12th game, a .333-or-worse team against a .500+ team (178 games 2018-25). The total: the over +10.5%
(train -0.7% / held +19.1%: +18 / +8 / +12 / +37; placebo 40 of 2,000), the under -19.4%. The sides: the bad team ATS
-8.7% on 174 (its dog +6.4%, placebo 264), the team with 10+ losses ATS -5.3% on 231, the bubble team laying it
against a bad team ATS -20.0% on 131 (placebo 50) while the .500+ team is ATS +0.1% on 174 - two cuts of the same
games pointing opposite ways. A WATCH on the total only; no football total is played. For the Monday review.

## S9 - the campus floor while the students are gone

Dead. True home games Dec 15 - Jan 5 (3,560): the home side ATS -3.4% against -4.6% all season (train -7.3% / held
-0.1%), the home dog +2.9% on 709 (train -1.2% / held +6.7%; placebo 69), Dec 20-31 the home dog +10.1% on 272
(placebo 37) - if anything the wrong way for the idea, and thin. The road small favorite over the break (-13.2% on
345) is the built Nov-Dec road-favorite fade's own ground (-12.5% on 564 with the students in).

## The leads and watches, in one place

- **S5's own tag** (the built correction): judge at 60 graded - it starts firing mid-December.
- **The dog across a team that WON on its season-low night**: -30.5% on 98. Judge at 30.
- **S4, the NBA dog off its season-high night**: 53 of 187 against 66.1. Judge at 40.
- **S6, the NBA dog in an East-West game in the East's building**: home 209 of 647 against 232.6. Judge at 100.
- **S8, the 4,600 ft+ team on a 4,600 ft+ floor**: ATS +15.8% on 231. Judge at 40.
- **S1, the NBA under after a low overtime game**: +7.0% on 511, the cut moves. Re-read at the All-Star break.
- **S7, the string over**: +10.5% on 178. Monday review, with the title-game under (11/27).

## Files

`s_today.py` (S1-S10), `s_follow.py` (f5 / f4 / f6 / f8 / f1 - the controls), `s_follow2.py` (S5's disjoint second
check and its meeting with the built +2), `alt.py` (the altitude over's live line), `core.py` / `lib.py` / `h.py`
(the cell machinery, copied from daily_1129), `view.py`, `digest.py`, `seen.py` (the repeat check), `cols.py`,
`yday.py` - `yday3.py` (yesterday's picks, the boxes, the cards as the page shows them), `lead_tracker.py`,
`lt_small.py`, `*_out.txt`. Tests: `test_daily_1130_the_favorites_season_low_night_takes_back_the_plus_two_from_the_12_1_games`,
`test_daily_1130_season_high_east_building_and_mountain_visitor_are_tracker_leads_and_move_nothing`,
`test_daily_1130_the_pick_journal_keeps_a_spread_picks_closing_number`.
