# 11/28 daily studies

The owner's daily routine: yesterday's picks, the lead tracker and ten NEW studies (the board check was done by the
operating manager: 💎⭐ Flames +154 2u, Louisville -142 1u, LMU +110 2u, Portland St +235 ½u, three ½u stack spreads).

**In one line:** yesterday went 5-0, +5.36u (four of the five for the reason on the card, one in overtime); THREE
report / card bugs fixed at the root (the audit and the close record gave two different closes on the Heat, a
tune-up said twice on the Colgate card, the automated runner calling a coin-flip fit "proven"); of the ten studies
NOTHING clears the five checks - no new weight; ONE real finding that cannot be bet when the board posts (a college
hoops dog the book's FIRST-HALF moneyline likes more than its full-game price says - the first-half price is not up
at 8 AM), so the line tape keeps that price from 11/29; four watches, the rest dead. **No posted pick, price or
size changed.**

Prices: ESPN's close at its own juice, regular season, what a team did THIS season before tonight (no look-ahead).
Box studies 2021-26 (train 2021-23 / held 2024-26), the college dog by the total 2018-26 (train 2018-22 / held
2023-26); each held season shown apart in the `*_out.txt` files. Placebo = 2,000 random same-size sets from the cell's
own pool; the follow-ups are PRICE-MATCHED (the same number of sides out of each 25-cent price bin). Second price:
ESPN's open. **About 1,400 cells were cut - about 65 clear |z| 2 by luck, and a placebo of 7 in 2,000 turns up by
luck about five times on a day like this.** The paid football history was not pulled or re-cut (11/27: its files hold
nothing new). `python results/studies/daily_1128/digest.py <file>` prints the cells 5+ points off their base;
`view.py <file>` one short line a cell; `seen.py "<regex>"` checks SPORTS_FINDINGS.md for an idea before it is run.

**Not re-run (checked first with seen.py):** everything in the 11/27 and earlier lists. Dropped today because they
were answered before: bowl eligibility, rivalry week, senior day, the interim coach, the NBA Cup, matinees, the swing
team (11/24), college football tempo on the total (11/12), NFL / college third downs / red zone / possession /
penalties, the running quarterback (11/23), defensive touchdowns (11/21, 11/24), the NHL home-and-home, the NHL game
after 6+ goals (11/20), the neutral floor near home (11/x), the star's 40-point game (the NBA lead), the mini-bye
(11/12), the first-half SPREAD's share of the full spread (10/29), one game's turnovers (11/26), rushing yards / sacks
/ threes / rebounds (11/27). **New reads today:** the game file's first-half MONEYLINE (h1_ml_*), a skater's hat
trick / 4-point night, a college man's 30-point night, one game's total yards / power-play goals / free-throw
attempts as a spot, the NFL's plays a game and seconds a play (totalOffensivePlays / possessionTime), the completion
rate for and allowed, the college hoops dog by the game's total.

## 1. Yesterday (11/27): 5-0, +5.36u

| pick | result | how it was decided | the reason on the card | the close |
|---|---|---|---|---|
| ⭐ Senators +120 2u (hockey Dog of the Day, dog score 6.45, gate 6) | WON 6-2 at the Lightning | 2-0 / 4-0 / 6-2 by period on 21 shots to 20 - six goals on 21 shots, a short-handed one in it; the Lightning started their backup (Hildeby) | the score's parts, no single reason; the card's lines were true (Lightning on a 2-game skid, a leaking penalty kill - which was never tested: the Senators' power play went 0 for 3). The side was right; the margin was shooting | opened +115, posted +120, closed +120 - the same |
| Liberty +100 1u (college hoops dog slot, read 4, neutral floor) | WON 76-67 vs St Thomas | led 41-26 at the half, in front 89% of the game; shot 53% to 33% | the read's weight was the glass - and Liberty LOST the boards 30-33. The card's line under the pick was the paint (38 a game against 32 allowed): 30-18 in the paint. Right side, the card's reason, not the weight's | opened about pick'em, posted +100, closed -120 - beat it by 4.5 points of win chance |
| Colgate +2.5 (-108) ½u (the spread stack, +0.06: the glass, the tune-up, the money) | WON outright 75-49 at Hofstra | 41-23 at the half, in front 97% of the game; Hofstra shot 31% | the glass 37-33 and the paint 36-14 went the card's way; the line under the pick (Hofstra's 17 turnovers a game) did not - 11 each | closed +1.5 (-113) - beat it by a full point |
| Heat +130 ½u (the NBA floor, dog score 1.69) | WON 108-105 at the Knicks | up 60-44 at the half, the Knicks won the third 35-26, the Heat held on | the card's free-throw line did NOT happen (27 attempts to the Knicks' 30); it was won on the ball - Knicks 16 turnovers to 9, steals 13-7 - and Antetokounmpo's 22 and 23. Anunoby and McBride out, as the card said; Towns (questionable) played | posted +130, the last look before the tip +131 - the close a cent better |
| Wichita St +170 ½u (college hoops road dog at a read of 3) | WON 73-71 in OVERTIME at Kentucky | down 31-25 at the half and by 14 at the worst, 65-65 after regulation, 8-6 in overtime | exactly the reason: the glass - 55 rebounds to 36, 23 of them offensive - on a night it shot 34% and gave it away 18 times. The read was right and the result was a coin flip in overtime | posted +170, closed +170 - the same |

**The audit:** no pick flags. Beat the close on 2 of 5, matched it on 2, a cent worse on 1; the spread record:
4 of 4 moved numbers beaten since 11/20. (The task sheet has Colgate at +3.5; the pick file, the card and the audit
all hold +2.5 at -108 - graded as +2.5.) One card-check catch (the Heat card's "🔄 Update: Miles McBride is out for
the Knicks too." - the page moves that name into the 🚑 header, as built). **Three bugs, all fixed with tests:**

1. **Two files, two closes on one pick.** The pick audit said "Heat +130 posted, closed +125 - beat the close" off
   the game file's stored price (saved 23:29Z); the close record said +131, the line history's last look before the
   tip (23:41Z). Now `sports_audit.ml_close` / `spread_clv_line(…, hist)`: the audit's close IS the record's
   (`sports_clv.close_for` / `spread_close` - the line history's last pre-game look, the stored price only when it
   was saved before the start, never an in-game line). Test
   `test_daily_1128_the_audit_and_the_close_record_say_one_close`.
2. **The tune-up said twice.** The Colgate card carried "an 87-55 win over PSU Behrend" in two 📅 lines - any line
   with the non-D1 note skipped the nothing-twice rule. Now the note is still never lost, the second say goes and a
   two-game line keeps the half that is news (`sports_breakdown_v24.no_repeats` - the write-up and the page's check
   are the same function). Test `test_daily_1128_the_tune_up_is_said_once_on_a_card`.
3. **The automated runner's "proven" on a coin flip** - section 4.

## 2. The lead tracker (lead_tracker.py)

Nothing raised, nothing cut. No tag at 100+ graded is clear and steady: money 10+ over tickets -0.4% on 575, reverse
line move -2.2% on 343, 70%+ of tickets -2.5% on 312, lucky from three (fade) 138-78 +5.7% on 216, the spread side
across a lucky team (the stack weight's own record) 92-97 -7.1% on 189 (z -1.0), the small college favorite away from
home -2.5% on 180, the favorite weighed 2+ under the market -3.5% on 165, the out-rebounded spread side 72-81 -10.2%
on 153 (z -1.3 - the fade doing its job), the NBA spread favorite games 1-20 -3.3% on 148, hockey favorite weighed up
-0.6% on 131 / down -1.7% on 104, the big-favorite dial +4.0% on 112. Loud and small, left alone: the 4-5 nights'
rest spread side 23-33 on 56, the NBA dog at a score of -4 or less 13-37 on 50, the college dog off a win over a
winning team 8-27 on 35, the tune-up spread side 24-11 on 35 (z +1.9 - the built weight; judged at 40), the college
hoops road dog games 1-3 fade 28-45 +15.3% on 73 (the wrong way, z +0.9 - at 100).

## 3. The ten studies

| # | study | verdict | the number |
|---|---|---|---|
| S1 | THE FIRST-HALF MONEYLINE'S LEAN (the book's first-half price on a side against what its own full-game price says; college hoops / college football / NFL) | **REAL, NOT BETTABLE AT 8 AM** (college hoops) - the line tape keeps the price from 11/29 | the college dog the first half likes MORE (top two fifths inside its price bin and floor) **-1.7% on 5,403**, the rest **-11.1% on 6,904** (train -3.7% / -13.0%, held +0.8% / -7.8%; price-matched placebo 0 of 2,000 each way; ESPN's open -5.3% / -11.1%); football: nothing |
| S2 | NHL: THE GAME AFTER A HAT TRICK (a skater's 3+ goals / 4+ points) | DEAD | off a hat trick the dog -3.6% on 171; off a 4-point night -17.4% on 222 - the scoreboard, not the man: among dogs that scored 5+ a price-matched placebo 284 of 2,000 |
| S3 | FOOTBALL: THE GAME AFTER AN OFFENSIVE EXPLOSION / GETTING SHUT DOWN (one game's total yards) | WATCH (the NFL total) | NFL, either side held to 225 yards last game: the over +7.4% on 258 / the under -16.2% (train -5.2% / held -27.3%; placebo 10); off 450+ yards ATS -11.2% on 235 (train -0.5% / held -25.6%); college the team that gained 550+ on the road ATS -13.6% on 338 (placebo 79) |
| S4 | COLLEGE HOOPS: THE DOG BY THE GAME'S TOTAL | DEAD | under 130 -7.1% on 1,634, 130s -6.4%, 140s -5.3%, 150s -10.0%, 160+ -6.3% - no slope (every dog -6.7% on 19,150) |
| S5 | FOOTBALL: THE FAST-SNAPPING OFFENSE (plays a game, seconds a play) | DEAD (a watch: the NFL's slowest fifth) | the slowest NFL fifth's dog -30.4% on 155 (price-matched placebo 18), ATS -12.6% on 454 - and the fifth next to it +21.4% on 149, the fastest -19.4%: no slope; college nothing |
| S6 | FOOTBALL: COMPLETION PERCENTAGE, FOR AND ALLOWED | WATCH | NFL bottom-fifth completion % ATS -12.4% on 477 (train -17.0% / held -6.6%; placebo 32); college: the dog with the stickiest coverage +11.7% on 332 (both halves; placebo 64), top-fifth net completion dog +11.0% on 260 |
| S7 | NHL: THE GAME AFTER A SPECIAL-TEAMS NIGHT (2+ power-play goals for / against, a short-handed goal) | DEAD | scored 2+ on the power play: dog -8.0% on 620 against -6.9%; gave up 2+: -3.6% on 729; scored short-handed ATS +1.8% on 1,039 (the puck line, not played) |
| S8 | NBA: THE GAME AFTER A FREE-THROW PARADE | WATCH | the dog ACROSS a team that won the whistle by 15+ last game -20.7% on 242 (both halves -20.7%; placebo 60); the dog that put them on the line 35+ times +7.9% on 284 (placebo 82) |
| S9 | COLLEGE HOOPS: THE GAME AFTER A FREE-THROW PARADE (D1) | DEAD | lived at the line (30+): dog -5.8% on 1,032 against -7.7%; lost the whistle by 12+: ATS -7.2% on 3,643 against -4.8% - 2 points, the vig's size |
| S10 | COLLEGE HOOPS: THE GAME AFTER ONE MAN'S 30-POINT NIGHT (D1) | WATCH | his team as a small favorite -13.6% on 253 against -4.2% (train -13.1% / held -14.2%; placebo 98 - at the line); its dog -6.7% on 625 (the base) |

## S1 - the first-half moneyline's lean (s_today.py s1ncaab -> s_follow.py s1)

The read: the game file's `h1_ml_home` / `h1_ml_away` (never read) against the full-game moneyline. No-vig both, in
log-odds; one slope fit on the train seasons (first-half log-odds = 0.678 x the full game's in college hoops); the
LEAN is what is left - plus = the book's first half likes this side more than its full-game price says. The first cut
(the lean's raw fifths) was mostly the price and the floor - the bottom fifth is long road dogs - so the fifths were
re-cut INSIDE each 25-cent price bin and floor, the cut points taken on the train seasons only.

| the college dog +100..+350 by its lean's fifth (inside its price bin AND floor) | n | ROI | train | held (2024 / 2025 / 2026) |
|---|---|---|---|---|
| 0 - the first half likes it least | 2,273 | -10.6% | -12.4% | -7.3% (-3.8 / -11.5 / -8.1) |
| 1 | 2,277 | -10.1% | -12.1% | -6.6% (-12.8 / -3.6 / +16.2 on 69) |
| 2 | 2,354 | -12.5% | -14.6% | -9.3% (-12.7 / -8.3 / +13.2 on 43) |
| 3 | 2,594 | -0.1% | -2.5% | +2.9% (+4.2 / +4.1 / -15.8 on 71) |
| 4 - the first half likes it most | 2,809 | -3.1% | -5.0% | -1.1% (-8.9 / +3.6 / +36.4 on 47) |
| **top two fifths** | 5,403 | **-1.7%** | -3.7% | +0.8% (-2.8 / +3.8 / +5.0 on 118) |
| **bottom three fifths** | 6,904 | **-11.1%** | -13.0% | -7.8% (-9.9 / -7.7 / +5.0 on 198) |
| every dog with a first-half price | 12,515 | -6.8% | -8.9% | -3.7% |

| the same split | top two fifths | bottom three fifths |
|---|---|---|
| at home | -1.2% on 1,686 | -10.3% on 2,067 |
| on the road | -3.1% on 3,116 | -11.3% on 4,047 |
| on a neutral floor | +4.5% on 601 | -12.3% on 790 |
| +100..+150 | +1.0% on 2,192 | -6.6% on 2,990 |
| +151..+250 | -2.8% on 2,154 | -12.6% on 2,853 |
| +251..+350 | -5.0% on 1,057 | -19.9% on 1,061 |
| at ESPN's open | -5.3% on 3,113 | -11.1% on 3,442 |
| the full-game price came to the dog 1.5+ since the open | -7.3% on 661 | -9.9% on 1,072 |
| ... sat still | -2.0% on 940 | -11.7% on 1,128 |
| ... left the dog 1.5+ | +0.5% on 1,512 | -11.5% on 1,242 |

Price-matched placebo: the top two fifths as good 0 of 2,000, the bottom three as bad 0 of 2,000. The gap is 9.4
points, about 4 standard errors - the one cell of the day that a 1,400-cell day does not produce by luck. It is not the
line move (the lean against the full-game price's move since the open: corr -0.16, and the split holds in all three
move groups).

**Why it is not a weight.**
- **It cannot be read when the board posts.** At 10 AM today 2 of the 46 priced college games not yet started held a
  first-half moneyline, 0 of tomorrow's 11; the book hangs it near the tip (this season's finished games: 755 of
  1,154). The dog slot posts at 8 AM. The five checks' first one - no game-day fact unless the bet waits for it.
- **A step, found after the run.** The fifths go -10.6 / -10.1 / -12.5 / -0.1 / -3.1 - two levels, not a slope, and
  the top-two-against-bottom-three split was drawn after seeing them (the cells fixed before the run were the raw
  top / bottom fifth: the bottom-fifth dog -12.0% on 3,923 against -6.8%, which the price explains most of).
- **No second sport.** College football: top two fifths -6.7% on 677, bottom three -3.5% on 1,122 - nothing. NFL: 387
  dogs, nothing.
- **This season: no gap** (+5.0% on 118 / +5.0% on 198).
- The slot's own replay rows are not on this machine, so "does it split the read-4+ dogs" is unanswered.

**What was done:** the line tape (`sports_data.record_lines`) keeps the first-half moneyline from the run it first
shows (`"h1": [home, away]`), so in a few weeks the files say WHEN the price is up and what it was then. Data only;
test `test_daily_1128_the_line_tape_keeps_the_first_half_moneyline`. **Next:** at 12/19 read the tape - if the price
is up 35+ minutes before the tip on most games, replay the split on the dog slot's rows at that price; a mid-day
weight then, never an 8 AM one. `s1b_ncaab_cuts.json` holds the cut points.

## 4. The automated runner's flag: "spread vs moneyline" marked the NBA proven (runner_flag.py)

**Noise, and a checker bug - fixed.** The cell: fit one number on the older half of the games (which side covers when
the moneyline's implied margin and the spread sit 1+ point apart), grade that side on the newer half, 52.4%+ =
"proven". In the NBA the older half's fit is **b = -0.00002** - a coin's sign. Eleven more games moved the split, the
sign flipped, and the newer half read 53.7% on 776 where the run before read 46.0% on 771: the same games, the other
side. The older half's own games cover 49.1% for that side; the newer half's 53.7% is one season (2025-26: 58.4% on
368; this season 45.7% on 94). The question itself is not new (10/1, 10/8, 11/11). While "proven" the flag nudged the
NBA cover read by up to 1.5 points - no NBA spread is played, so no pick moved. **Fix:** `sports_ats.study` calls a
league proven only when the side the older half's fit points to covered 52.4%+ on the older half's OWN games too
(`own_hit` / `PROVEN_HIT`): the NBA is off on the next run, the NFL (55.5% on its own half) is judged as before. Test
`test_daily_1128_spread_vs_moneyline_is_not_proven_on_a_coin_flip_fit`. Not counted among the ten.

## The watches, in one place

- **S3, the NFL total after a shut-down** (either side held to 225 yards last game): the under -16.2% on 258, the
  over +7.4% (2024 +14 / 2025 +22 / 2026 +18; train -3.6%). No football total is played; for the Monday review.
- **S6, the NFL passing game that can't complete it** (bottom fifth): ATS -12.4% on 477, fading (held -6.6%); the
  college sticky-coverage dog +11.7% on 332 - the regular season ends today, 7 bowl weeks left.
- **S8, the NBA dog across a team that won the whistle** by 15+ last game: -20.7% on 242, both halves the same; a
  placebo of 60 in 2,000 on a 1,400-cell day is luck's size. At 400.
- **S10, the college small favorite off one man's 30-point night**: -13.6% on 253 - the college twin of the NBA
  star-40 lead; placebo 98, at the line.

## Files

`s_today.py` (S1-S10), `s_follow.py` (the controls: s1 / s2 / s5), `runner_flag.py` (section 4), `peek_h1.py` (is
the first-half price in the file before the game), `core.py` / `lib.py` / `h.py` (the cell machinery, copied from
daily_1127), `digest.py`, `view.py`, `seen.py` (the repeat check), `cols.py` / `peek.py` / `peek2.py` (what the files
hold), `yday.py` - `yday3.py` (yesterday's picks, the boxes, the cards as the page shows them), `lead_tracker.py`,
`*_out.txt`, `s1b_ncaab_cuts.json`. Tests: `test_daily_1128_the_audit_and_the_close_record_say_one_close`,
`test_daily_1128_the_tune_up_is_said_once_on_a_card`,
`test_daily_1128_spread_vs_moneyline_is_not_proven_on_a_coin_flip_fit`,
`test_daily_1128_the_line_tape_keeps_the_first_half_moneyline`.
