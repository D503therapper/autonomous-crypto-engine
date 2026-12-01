# 12/1 daily studies

The owner's daily routine: the board check, yesterday's picks, the lead tracker and ten NEW studies.

**In one line:** the board passes (⭐ UNC Greensboro +130 at 1u under the new ⭐ rule; no Air Force play was ever
posted - the price ran past -150 before 8 AM); yesterday went 1-2, -2.15u with no pick bug - but the Nuggets +105 was
bet at 8:07 AM, three Nuggets starters sat an hour before the tip and it closed +154, and THAT is today's one wired
thing: **from the 12/2 games an NBA dog on the second night of a back-to-back reads 1 less on its dog score** (the
morning price is where that dog loses; at the close it is a fair bet). One card bug fixed (the thin air said twice on
the Colorado card). Four leads (two with tracker tags), three watches, the rest dead. **No posted pick, price or size
changed.**

Prices: ESPN's close at its own juice, regular season, what a team did before tonight (no look-ahead; the schedule
ahead of a game is known before it), every cell fixed before the run. Schedule studies 2018-26 (train 2018-21 / held
2022-26), box studies 2021-26 (train 2021-23 / held 2024-26), each season apart in the `*_out.txt` files; college
hoops D1-vs-D1 only. Every side cell is read as WINS AGAINST THE NO-VIG CLOSE with a PRICE-MATCHED placebo (2,000
random sets, the same count out of each 25-cent price bin) and ESPN's open (2023-26) as the second price. S1 is
priced at the EARLY number - the paid 8 AM look (15:00Z on game day, 2020-22, `lib.nba_morning`) and ESPN's open
(2023-26) - because the question is the hour the board bets. **About 450 cells were cut - about 20 clear |z| 2 by
luck.** The paid football history was not pulled or re-cut. nflverse's games file (the 2006-17 second check S8
wants) is not on this machine and the download was refused - not worked around.

**Not re-run (checked first with `seen.py`):** everything in the 11/30 and earlier lists. Dropped today because
answered before: the front end of a back-to-back (10/12), a back-to-back by travel miles (11/14), a team's rest habit
(10/31), the look-ahead / sandwich / letdown, homestands and trips, the 3rd straight road game (10/18), rematches /
home-and-homes, the NBA Cup, matinees and the body clock by tip hour, the swing team (11/24), key numbers, the first
time as a dog / a favorite, the opponents' free-throw luck (11/10), the hitting team itself (a watch), the city a
visitor spends its night off in, conference bias in non-league play (11/11 A4 - a watch), buy games, close-game luck,
bowls (two watches after 1/20). **New reads today:** the second night at the MORNING price, what the LAST OPPONENT
took out of a team (altitude, pace, hits), and the LAST GAME BEFORE time off (3+ days in the pros, the NFL bye, a
week off in college) - none had a line in SPORTS_FINDINGS.md.

## 1. The board check (12/1)

| pick | size | check |
|---|---|---|
| ⭐ UNC Greensboro +130 (the college hoops dog slot, read 4) | 1u | the ⭐ at the play's own size - no `best_2u` stamp (12/1 FABLE: 2u is for a Lock / a Dog of the Day); Action Network +126 |
| Iowa +110 at Purdue (the road dog at a read of 3) | ½u | Action Network +110 |
| Florida St +5.5 (-114) (spread stack +0.06) | ½u | the same number and juice at Action Network |
| Colorado -8.5 (-106) (stack +0.05) | ½u | the same |
| New Haven -1.5 (+104) (stack +0.05) | ½u | Action Network -110 on the number - inside the 4-point juice band |

Five plays on five games, nothing past -150 / +350, no puck or run line, three stack plays (the cap), units on every
pick, `slate_check.json` 82 games / 68 looked at / no problems, `pick_check.json` all passes (one card line
rewritten on UNC Greensboro). The early box holds Over 143.5 on UTEP @ Colorado (the altitude over, 1u) beside the
Colorado side - a total and a side on one game, both allowed. Health names one SHORT CARD (UNC Greensboro, 5 fact
lines - the files hold no more).

**Air Force -142 (the run's brief): it is NOT on the board and never was.** Air Force hosts Denver tonight. ESPN's
number: -125 at 00:28Z, **-142 from 02:38Z**, -192 by 14:48Z and at the 16:00Z board, -185 now (the line tape,
`data/sports/line_history/2026-12.jsonl`). A pre-board dry run saw ESPN's -142 while Action Network's consensus
already had -182: a real move ESPN's feed carried hours late, not a mapping bug (`sports_verify._match` needs the
same home AND away names inside 3 hours - it cannot put a price on the wrong side or game; a re-listed game reads
"no second source", never a wrong one). At 8 AM the price was past -150, so the college max play did not post. The
second look did its job; what it shows is the owner's open call (3) from 11/30 in another shape - a posted price the
second source misses by 40 cents is flagged, never held.

**One card bug, fixed with a test.** The Colorado -8.5 card said the thin air under the pick ("UTEP gotta breathe
5,300 feet up") and again in the body ("🏔️ Altitude game. UTEP ain't used to breathing up there.") - the repeat rule
only knew numbers, and the body line has none. Now a 🏔️ line goes when the line under the pick already says the
altitude (`sports_breakdown_v24.no_repeats` / `ALT_SAID` - the write-up and every render); the card refills from its
spares. Test `test_daily_1201_board_check_the_thin_air_is_said_once_on_a_card`.

## 2. Yesterday (11/30): 1-2, -2.15u

| pick | result | how it was decided | the read | the close |
|---|---|---|---|---|
| ⭐ Flyers +114 2u (the hockey Dog of the Day, dog score 6.5) | LOST 3-2 at the Maple Leafs | 1-0 Flyers after one, 2-1 Leafs after two, a goal each in the third with the Flyers' net empty the last two minutes; shots 31-21 Leafs (a power-play goal among their three), Stolarz 19 of 21 | the own read half a point over the no-vig number, the Leafs off an overtime loss in which they gave up 40+ shots, the books overpaying for the other goalie - all true as posted; a one-goal loss | posted +114, closed +114 on our tape (the hockey feed went quiet at 19:49Z the day before) |
| Senators -142 ½u (a favorite value play, weighed read 61.4% against the 58.7% the price needs) | WON 3-2 at the Predators | down 1-0 after one, 2-2 after two, the winner in the third; shots 30-28, Ullmark 26 of 28 | the card's facts held (the 10/10 win, the Predators out-shot on the year); both goalies confirmed before the puck | posted -142, the tape's last look -142 (ESPN's file says -162 six minutes after the puck dropped - not a close) |
| Nuggets +105 ½u (the NBA floor, dog score +0.04) | LOST 112-99 at the Pistons | down 57-47 at the half (27-29, 20-28, 26-26, 26-29); the Pistons 18 of 45 from three, John Collins 33; Jokic 28 and 18 | posted 8:07 AM on a card that led with the Pistons missing Cade Cunningham - and BOTH teams had played the night before. The Nuggets' report came after the board: Jamal Murray, Aaron Gordon and Christian Braun sat | opened +101, posted +105, +105 again at 22:17Z, **closed +154** at 23:23Z - 9.4 points of win chance worse than we paid |

**The audit:** no pick flags. The Nuggets card kept up - ⚠️ alerts and 🔄 lines for all three, the "No Cade
Cunningham" lead, "7 guys play real minutes", "Pistons are short-handed" and "Jamal Murray is in the lineup tonight"
all cut on render (the whole-card check). No false line stayed up; no rule was broken at the post (nobody on the
Nuggets was listed at 8:07 AM, and a key-man hold needs a listed man).

**Why 1-2:** two fair bets split by a goal each, and one bet made on the morning number before the news. That one
is not bad luck - it is a pattern, and S1 measures it.

## 3. The lead tracker (lead_tracker.py, lt_small.py)

Nothing raised, nothing cut. No tag at 100+ graded is clear and steady: money 10+ over tickets -2.5% on 633,
reverse line move -2.6% on 375, 70%+ of tickets +0.6% on 340, the new-look dog in games 6-10 46-56 +19.5% on 102
(z +1.4), the short dog 3+ over the efficiency read -4.7% on 101. Loud and small, left alone: the tune-up spread
side 36-17 +29.7% on 53 (z +2.3 - the built weight, judged at 100), the football dog the re-based check drops 12-41
(the rule working), the college payback side 16-27 on 43, the 4-5 nights' rest spread side 26-34 on 60, the NBA dog
at a 10/21 score of -4 or less 15-41 on 56. Judged-small tags: the paint dog 5-4, the dog facing a paint team 2-6,
the deep team's two spread records 7-6 / 5-7, the spread stack play 7-3.

## 4. The ten studies

| # | study | verdict | the number |
|---|---|---|---|
| S1 | NBA: THE SECOND NIGHT AT THE MORNING PRICE | **BUILT - a -1 on the NBA dog score, from 12/2** | the dog on its second night at the early price: 351 of 1,076 where that price expected 378.2 (z -1.8), -12.2% against -6.0% (the 8 AM look -12.7% / the open -11.6%; placebo 69 of 2,000); a fair dog at the close (356 of 1,012 against 354.7) |
| S2 | NBA / NHL: THE ALTITUDE HANGOVER | NHL: LEAD (tracker tag); NBA: dead | the hockey dog in its first game after a road game in Denver / Salt Lake City: 36 of 121 against 47.4 (z -2.2), -31.2% (both halves, placebo 14); the NBA dog 71 of 204 against 72.0 |
| S3 | COLLEGE HOOPS: THE ALTITUDE HANGOVER | DEAD | the dog 23 of 76 against 26.5 (placebo 383), ATS -1.3% on 254 |
| S4 | NBA: THE PACE HANGOVER | DEAD | the game after a top-fifth pace team: the dog 147 of 409 against 146.8; the total over -6.6% / under -2.5% on 1,278 |
| S5 | NHL: THE HIT HANGOVER | DEAD | the game after a top-fifth hitting team: the dog 209 of 520 against 203.6; the small favorite -10.3% on 293 (placebo 146) |
| S6 | NBA: THE LAST GAME BEFORE 3+ DAYS OFF | WATCH (the dog across) | its own dog 86 of 255 against 90.9; the dog FACING it 59 of 136 against 48.1 (z +2.0), +22.3% - but ATS +0.5% on 369 and the hockey and NFL twins run the other way |
| S7 | NHL: THE LAST GAME BEFORE 3+ DAYS OFF | LEAD (tracker tag) | its dog 168 of 493 against 194.9 (z -2.5), -17.8% (train -14.7% / held -20.8%; the open -20.1%; placebo 28) |
| S8 | NFL: THE GAME BEFORE THE BYE | LEAD (no tag yet) | the side going into its bye ATS +10.5% on 221 (train +3.4% / held +16.0%); the dog FACING it 26 of 100 against 36.1 (z -2.1), -35.1%, ATS -19.7% on 221 (placebo 17) |
| S9 | COLLEGE HOOPS: THE LAST GAME BEFORE A WEEK OFF | LEAD (no tag yet) | the small favorite -150..-101: 292 of 609 against 324.5 (z -2.7), -13.8% (train -9.1% / held -18.5%; the open -20.9%; placebo 7) - the dog and the bigger favorite nothing |
| S10 | COLLEGE HOOPS: THE PACE HANGOVER | DEAD | inside 3 days of a top-fifth tempo team: ATS -8.7% on 1,503 against -4.5%, no bet across it (-0.2%); the dog 198 of 578 against 206.2 |

## S1 - the second night at the morning price (s_today.py s1, s1b)

**The cell, fixed before the run.** An NBA team whose last game started inside 29 hours (the engine's back-to-back
clock), priced at the EARLY number; the same side again at the close.

| NBA dog +100..+350 at the early price, 2020-26 | n | won | the early price expected | z | at the early price | the same side at the close | the close moved | 8 AM look 2020-22 | ESPN's open 2023-26 |
|---|---|---|---|---|---|---|---|---|---|
| every dog | 5,713 | 1,993 | 2,044.6 | -1.4 | -6.0% | -6.5% | -0.08 pts | -4.8% on 2,840 | -7.3% on 2,873 |
| neither team on a second night | 4,058 | 1,418 | 1,454.3 | -1.2 | -5.6% | -5.8% | -0.11 | -3.5% | -7.6% |
| **on its second night (whoever it plays)** | **1,076** | **351** | **378.2** | **-1.8** | **-12.2%** | -11.2% | **-0.79 (t -3.7)** | -12.7% on 566 | -11.6% on 510 |
| ... the favorite rested | 817 | 266 | 285.9 | -1.5 | -12.7% | -10.5% | -1.26 (t -5.6) | -12.8% on 447 | -12.6% on 370 |
| ... both on a second night | 259 | 85 | 92.3 | -1.0 | -10.4% | -13.6% | +0.69 | -12.2% on 119 | -8.9% on 140 |
| ... at home / on the road | 433 / 643 | 143 / 208 | 157.1 / 221.0 | -1.4 / -1.1 | -13.8% / -11.1% | | -0.89 / -0.72 | | |

By season the cell ran -8 / -5 / -24 / -36 / -6 / +7 / -20 (2020-26) against +1 / -7 / -8 / -14 / -4 / -3 / -10 for
every dog - under the pool 5 times in 7 (6 of 7 when the favorite is rested). A price-matched random set did as badly 69 of 2,000 times.

**At the close it is a fair bet (s1b, 2018-26):** the second-night dog against a rested favorite won 356 of 1,012
where the close expected 354.7, -4.7% against -4.0% for every dog. The close knows; the morning number does not.

**Why - who sits.** A top-3 minutes man who played the team's last game sits 29.9% of second nights against 18.5% of
other nights (two or more: 6.2% against 2.4%).

| the second-night dog at the early price | n | won | expected | z | flat | the close moved |
|---|---|---|---|---|---|---|
| a top-3 minutes man sat | 295 | 78 | 101.1 | -2.9 | -27.4% | -4.70 pts, 2+ points against us 70% of the time |
| two or more sat | 66 | 14 | 21.1 | -1.9 | -36.6% | -7.71 |
| all three played | 688 | 240 | 243.6 | -0.3 | -6.5% | +0.90 |

Yesterday was the two-or-more row. The small favorite on its second night: 216 of 414 against 219.0 at the early
price (-5.6%; the close moves 1.2 points against it) - not weighed.

**The five checks, said plainly.**
1. Fair prices - the paid 8 AM look and ESPN's open, each on its own seasons: both say it (-12.7% / -11.6%).
2. Blind - the cell (29 hours, whoever it plays) was fixed before the run; the sitting split is the named reason, not
   a bet (nobody knows it at 8 AM).
3. Most seasons - under the dog pool 5 of 7 (6 of 7 against a rested favorite).
4. This season - 28 games, -20%.
5. A second check - the placebo is 69 of 2,000 (3.5%); the hockey twin is already built (the dog that played last
   night against a rested favorite, -3). NOT checked: the board's own replay rows (not on this machine).

**So: 1 point, not 2.** For an NBA moneyline dog on / after the 12/2 Pacific day its own second night takes 1 point
off the dog score (`sports.NBA_SECOND_NIGHT_FROM` / `NBA_SECOND_NIGHT_PTS` / `mark_sched` / `nba_second_night_pts`,
inside STUDY_CAP; `sports_sched.second_night`). Half the usual weight on purpose: z 1.8 on wins, about 450 cells
today. A weight, never a gate or a hold - no favorite read, spread, total or size moves, a posted pick is
untouched; `None` in the constant = off. Under it yesterday's Nuggets read -0.96 and the NBA floor (0 or more) would
not have taken them.

**The judge.** Tracker tag "NBA dog on the second night of a back-to-back, the 8 AM price (the -1's judge)" at 60
graded: over +5% = the weight comes off; -15% or worse = the five checks for the full 2.

**The owner's option, not wired (it holds a play against the schedule):** post an NBA dog on its second night only
once its report is in. On these games: betting every such dog early loses 12.8u per 100; betting only the ones whose
top three all play, at the close, loses 6.9u per 100 on 70 bets - about 6u per 100 saved on dogs nobody chose. The
engine's own dogs are better than the pool, so the saving on the board is smaller than that and unmeasured.

## S2 - the altitude hangover (s_today.py s2 -> s_follow.py f2)

A team's first game after a ROAD game in a mile-high building (inside 80 hours), tonight under 3,300 ft, the team
not a mountain team itself.

| hockey dog +100..+350 | n | won | expected | z | flat | train / held | ESPN's open | price-matched placebo |
|---|---|---|---|---|---|---|---|---|
| every dog | 8,484 | 3,293 | 3,345.5 | -1.2 | -5.7% | -7.0% / -4.6% | -4.5% | |
| the second straight road game inside 3 days, no altitude (the control) | 2,611 | 997 | 1,009.4 | -0.5 | -6.1% | -6.1% / -6.2% | -5.7% | 886 |
| **first game after a road game at altitude** | **121** | **36** | **47.4** | **-2.2** | **-31.2%** | -34.0% on 44 / -29.7% on 77 | -19.9% on 53 | 14 of 2,000 |
| ... still on the road | 77 | 19 | 29.2 | -2.4 | -41.5% | -51.5% / -35.8% | -28.1% on 34 | 8 |
| ... back home | 44 | 17 | 18.2 | -0.4 | -13.3% | | | |
| ... it LOST up there / it WON up there | 77 / 44 | 17 / 19 | 29.5 / 17.9 | -3.0 / +0.3 | -47.9% / -2.0% | | | 0 / - |

By season -8 / -77 / +9 on 4 / -43 / -32 / -12 / -47 / -32 / -26. The small favorite 35 of 73 against 37.9; the puck
line -15.5% on 256; the total over -10.7% / under +2.0% on 266. **The NBA twin is nothing** - the dog 71 of 204
against 72.0 (the night after: 10 of 39 against 13.4, thin), ATS -7.0% on 491 - and the college one is nothing (S3).
121 games with no twin: a LEAD, `sports_leads.NHL_ALT_HANGOVER_TAG`, judge at 30 graded (under 32% won = the five
checks for a -1 on the hockey dog score). In the NBA the dog FACING a team just down from altitude lost (52 of 178
against 62.4, -20.8%, the open -2.2% on 58) - the opposite of a hangover; a watch, no tag.

## S7 / S6 - the last game before time off (s_today.py s6 s7 -> s_follow.py f7 f6)

The team's NEXT regular-season game starts 96+ hours after tonight's (the schedule is known before the game).

| hockey dog +100..+350 | n | won | expected | z | flat | train / held | ESPN's open | placebo |
|---|---|---|---|---|---|---|---|---|
| last game before 2 full days off (the control) | 1,135 | 456 | 447.6 | +0.5 | -2.8% | -9.2% / +1.8% | +3.3% | 1,619 |
| **last game before 3+ days off (whoever it plays)** | **493** | **168** | **194.9** | **-2.5** | **-17.8%** | -14.7% / -20.8% | -20.1% on 169 | 28 of 2,000 |
| ... exactly 3 days / 4+ days (the breaks) | 260 / 233 | 90 / 78 | 102.9 / 92.0 | -1.7 / -1.9 | -13.9% / -22.2% | | | 247 / 52 |
| ... on a back-to-back that night | 153 | 41 | 59.5 | -3.1 | -33.6% | -37.4% / -30.0% | -43.5% on 53 | 6 |
| ... not a back-to-back | 340 | 127 | 135.4 | -0.9 | -10.8% | -4.8% / -16.5% | | 449 |

Under the dog pool 7 of 9 seasons. Most of it is the dog that is ALSO on a back-to-back that night - the built
tired-dog weight's ground, and worse than it. The favorite before its break is at its price (the small favorite 183
of 346 against 182.9). The NBA: its own dog 86 of 255 against 90.9 (-8.0%, z -0.7) - the same way, not clear. A
LEAD: `sports_leads.NHL_BEFORE_BREAK_TAG`, judge at 40 graded; it logs only when the team's next game is on file
(the game files hold the schedule about four days out).

**S6, the NBA dog FACING a team with 3+ days off coming:** 59 of 136 against 48.1 (z +2.0), +22.3% (train +16.8% /
held +27.5%; a price-matched set as good 22 of 2,000) - and ATS +0.5% on 369, with the hockey twin at -9.5% on 358
and the NFL one below pointing the other way. A WATCH, no tag. The total with one side going into a break: over
+2.5% / under -11.5% on 374.

## S8 - the NFL game before the bye (s_today.py s8 -> s_follow.py f8)

A team whose next game is 12+ days away, against a team that plays next week (221 games 2018-26).

| | n | result |
|---|---|---|
| the side going into its bye, against the spread | 221 | +10.5% (train +3.4% on 96 / held +16.0% on 125), at home +19.2% on 120 |
| ... as a favorite past -150 | 76 | won 60 against 51.6 expected (z +2.1), +11.1% (a price-matched set as good 37 of 2,000) |
| ... as a dog +100..+350 | 88 | won 38 against 31.6 (z +1.4), +15.7% |
| the side FACING it, against the spread | 221 | -19.7% (train -12.6% / held -25.2%, z -3.1) |
| ... as a dog +100..+350 | 100 | won 26 against 36.1 (z -2.1), -35.1% (train -15.0% / held -49.7%; 8 of 9 seasons down; the open -42.2% on 30; placebo 17 of 2,000) |
| ... that dog on the road | 57 | won 12 against 19.4 |

Every cut of the same 221 games says one thing: a team plays its best the week before its week off. 221 games, one
source, and the 2006-17 second check (nflverse's file) could not be run here. A LEAD with no tag yet - the game
files hold one week of NFL schedule, and the tag needs two. This season's byes are nearly over; the data job (pull
the schedule 14 days out once a day) is the next step before September.

## S9 - the college small favorite before a week off (s_today.py s9 -> s_follow.py f9)

A D1 team (3+ games in) whose next regular-season game is 7+ days after tonight's - mostly the exam break.

| | n | won | expected | z | flat | train / held | ESPN's open | placebo |
|---|---|---|---|---|---|---|---|---|
| every small favorite -150..-101 | 7,255 | 3,858 | 3,862.8 | -0.1 | -4.4% | -4.8% / -4.1% | -4.1% | |
| last game before 5-6 days off (the control) | 1,191 | 623 | 634.2 | -0.7 | -6.0% | -5.6% / -6.3% | -3.4% | |
| **last game before 7+ days off (whoever it plays)** | **609** | **292** | **324.5** | **-2.7** | **-13.8%** | -9.1% / -18.5% | -20.9% on 195 | 7 of 2,000 |
| ... 7-9 days / 10+ days | 505 / 104 | 238 / 54 | 269.2 / 55.4 | -2.8 / -0.3 | -15.2% / -6.6% | | | 4 / - |
| ... in December / any other month | 249 / 360 | 119 / 173 | 132.6 / 192.0 | -1.7 / -2.0 | -14.2% / -13.4% | | | |
| ... at home / away or neutral | 290 / 319 | 142 / 150 | 155.1 / 169.5 | -1.5 / -2.2 | -12.1% / -15.3% | | | |

By season -1 / -19 / -1 / -11 / -19 / -12 / -24 / -15 - down 8 of 8, under the pool 6 of 8. Against the spread the
same sides are -13.5% on 603. **And that is all of it:** the favorite -151..-250 in the same spot is 450 of 726
against 458.1, -251..-400 313 of 431 against 312.4, the dog +100..+350 613 of 1,677 against 593.7 (the +100..+130
dog 226 of 462 against 206.7 - the other way), every side ATS -4.1% against -4.5%, no dose past 9 days. One price
band out of three, no reason why that band, on a day of 450 cells: a LEAD, not a weight. It matters because it is
the band the college hoops favorite slot (-120..-150) and the 💎 college max play (-150..-101) live in, and the exam
break is two weeks out. No tag yet - the game files do not hold the schedule a week out (the same data job as S8).

## The dead ones

- **S3, college, the altitude hangover:** the dog 23 of 76 against 26.5 (-20.8%, placebo 383 of 2,000), ATS -1.3% on
  254, the total over -8.6% / under -0.9% on 261.
- **S4, the NBA pace hangover** (the game inside 54 hours of facing a top-fifth pace team, ESPN's team box 2021-26):
  the dog 147 of 409 against 146.8, ATS -4.7% on 1,149, the control (after a bottom-fifth pace team) -10.6% on 443;
  the total over -6.6% / under -2.5% on 1,278 against -3.5% / -5.4%.
- **S5, the NHL hit hangover** (after a top-fifth hitting team): the dog 209 of 520 against 203.6; the small
  favorite 145 of 293 against 154.6 (-10.3%, train -13.7% / held -6.7%, placebo 146); the puck line at the base.
- **S10, the college pace hangover** (inside 80 hours of a top-fifth tempo team): ATS -8.7% on 1,503 against -4.5%
  (train -5.8% / held -12.8%) with nothing to bet across it (-0.2%), the dog 198 of 578 against 206.2, the total over
  -6.9% / under -2.2% on 1,707. Four points under the base and no side that wins.
- **S1b, both teams on a second night at the close:** the dog 101 of 328 against 116.3 (z -1.8), -14.1% (train -7.6%
  / held -19.0%, placebo 156) - a watch; yesterday's game was one.

## The leads and watches, in one place

- **S1's own tag** (the built -1): judge at 60 graded at the 8 AM price.
- **S2, the hockey dog just down from Denver / Salt Lake City:** 36 of 121 against 47.4. Tag, judge at 30.
- **S7, the hockey dog in its last game before 3+ days off:** 168 of 493 against 194.9. Tag, judge at 40.
- **S8, the NFL game before the bye:** the side going into it ATS +10.5% on 221, the dog facing it 26 of 100. No tag
  until the schedule on file reaches two weeks.
- **S9, the college small favorite before a week off:** 292 of 609 against 324.5. No tag until the schedule on file
  reaches a week.
- **S6, the NBA dog facing a team with 3+ days off coming:** 59 of 136 against 48.1. Watch.
- **S1b, both NBA teams on a second night:** the dog 101 of 328 against 116.3 at the close. Watch.
- **S2, the NBA dog facing a team just down from altitude:** 52 of 178 against 62.4. Watch.

## Files

`s_today.py` (S1-S10, s1b), `s_follow.py` (f9 / f7 / f8 / f2 / f6 - the controls), `st.py` / `sf.py` (the 11/30
helpers and row printer, copied), `core.py` / `lib.py` / `h.py`, `view.py`, `digest.py`, `seen.py` (the repeat
check), `cols.py`, `yday.py` - `yday3.py` (yesterday's picks, the boxes, the cards as the page shows them),
`lead_tracker.py`, `lt_small.py`, `*_out.txt`. Code: `sports_sched.py`, `sports.NBA_SECOND_NIGHT_FROM` /
`mark_sched` / `nba_second_night_pts` / `SCHED_LEADS_FROM`, `sports_leads.daily_1201_tags`,
`sports_breakdown_v24.ALT_SAID`. Tests:
`test_daily_1201_the_nba_dog_on_its_second_night_reads_one_less_from_the_12_2_games`,
`test_daily_1201_the_altitude_hangover_and_the_last_game_before_time_off_are_hockey_leads_and_move_nothing`,
`test_daily_1201_board_check_the_thin_air_is_said_once_on_a_card`.
