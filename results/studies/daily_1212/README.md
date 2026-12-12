# 12/12 daily studies

The owner's daily routine - the board check, yesterday's picks, the lead tracker and the day's NEW reads - run under
the bar the 12/6 skeptic's audit asks for (`results/studies/skeptic_1206/README.md`): a new weight only if it survives
counted against EVERYTHING read today, plus both halves and the five checks.

**In one line:** **NO NEW WEIGHT, NO NEW LEAD, NOTHING AT A JUDGE. THREE CARD FIXES OFF THE BOARD CHECK, ALL ONE
FAMILY - A TUNE-UP DRESSED AS FORM, AND A WEIGHT THAT MOVED A PICK WITH NO LINE ON ITS CARD.** The board's five plays
and the open early play are inside every sizing / price rule. Yesterday went **2-0, +1.30u**. Seven reads on data no
earlier study could see (the futures board, 72 days on file now; what is stored on our own posted legs) - 212 cells,
the bar |z| 3.68, the best cell 2.63. **No posted pick, price or size changed. No standing rule changed.**

Tests (three, in `sports_test.py`):
`test_daily_1212_board_check_a_college_hoops_streak_counts_division_i_games_and_the_page_check_takes_either_count`,
`test_daily_1212_board_check_a_record_run_up_on_non_d1_schools_is_never_our_selling_point`,
`test_daily_1212_board_check_the_across_three_point_luck_weight_says_its_net_on_the_card`.
One older test's source pin moved with the code (`test_audit_batch_10_1`: "heat = _streak(s_ours, tid)" ->
"heat = _streak_d1(s_ours, tid, lg)" - the same thing it pinned, the streak reads the season's games).

## 1. The board check (12/12)

128 games on the Pacific day (a college hoops Saturday, Army - Navy, 8 NBA, a full hockey card).
`board.py` -> `board_out.txt`; `shown.py` -> `shown_out.txt` (every card as the page shows it).

**What actually posted at 16:00 UTC (two numbers moved between the 13:38 preview and the post):**

| pick | size | check |
|---|---|---|
| ⭐ Penguins +124 at the Lightning (the hockey Dog of the Day, dog score 6.47 against the gate of 6) | 2u | +100..+150 is the hockey Dog's 2u; the own read 47.7% against the 44.6% a +124 needs - 3.1 points over, not thin; the ⭐ on a Dog at +150 or shorter is 2u (12/1) and it is the board's biggest bet; not the max play (the Lightning did not play last night); nobody of ours out, Kucherov and Cirelli out for them; Action Network +123 |
| Tarleton St -6.5 (-108) vs Missouri St (the spread stack +0.07 on three weights: across a team whose top scorer sat its last game 0.03, off a tune-up while they played a D1 game 0.02, across a team lucky from three 0.02) - previewed at -7.5, posted a point better | ½u | the stack needs +0.05; -108 is inside -127; Action Network -6.5 (-109); a true home floor |
| San Francisco +1.5 (-104) at Fresno St (the stack +0.07: across the hot-ATS side 0.03, the tune-up 0.02, across a team lucky from three 0.02) - previewed at +2.5, posted a point worse | ½u | inside every rule; **the second look does not agree - Action Network has +2 (-109)**: flagged on the leg, the pick check and the health line, never a hold (11/23) |
| SC Upstate +21.5 (-110) at Davidson (the stack +0.05: across the hot-ATS side 0.03, across a team lucky from three 0.02) | ½u | exactly the +0.05; Action Network the same number and price |
| Magic +120 at the 76ers (the 🏀 NBA floor, dog score 1.94 - the paint weight in it) | ½u | the NBA floor's ½u, +100..+199, a score of 0+; four of ours listed out (Banchero, Isaac, Penda, Nelson) - weighed, not held (the NBA rule); by the card check's own yardstick none of the four weighs on the card today (not a current top-3 scorer / starter by the box scores, or out long enough that the results already hold it - `card_state` ours 0.0), which is why the card's "8 guys play real minutes" stands |
| ⛰️ Over 157.5 (-115) Saint Mary's @ New Mexico (the early box - the altitude over, posted 12/11 3:20 PM Pacific) | 1u | Albuquerque is over the 1,400 m the rule asks; both teams' scoring reads 160.4 - not under the number; -115 inside -130; Action Network the same |

Three stack plays - the cap is 3 a night. One pick a game, nothing past -150 / +350, units on every pick, no puck
line, no lean, no Lock (nothing cleared), the Dog a real-value dog at its price split. `slate_check.json`: 128 games /
115 looked at / no problems. `pick_check.json`: five picks, every check passes but San Francisco's second look
(a warning). The card audit: 6 cards, 44 lines, nothing false / outdated / senseless; two SHORT cards (San Francisco
and SC Upstate, 5 fact lines each - the floor is 6); quality 98.

### The three card fixes (words only - breakdown VERSION 95 writes the open cards again; no pick, price or size)

`sched.py` -> `sched_out.txt` (each team's season with the non-D1 schools marked), `card_rebuild.py` (the card written again offline).

**(a) 🔥 A STREAK COUNTS DIVISION I GAMES (`sports_breakdown_v24.STREAK_D1` / `_streak_d1` / `_cold_run`).** The SC
Upstate card: "🔥 4 straight W's for SC Upstate." The four: S Wesleyan (not Division I) 87-78, West Georgia, GA
Southern, NC Central. Against D1 teams it is 3. The 11/22 rule (a tune-up is never form) reached the scoreboard
lines (11/22), the big nights and halves (11/24), the last 3 at home (11/29), the comfortable wins and the last 10
(12/8) - never the streak. Now a college hoops streak - a heater, a skid, ours or theirs - counts the D1 games in the
team's CURRENT run. The run itself is still read on every game: a tune-up win after two D1 losses is one win, no
streak - never "lost 2 straight" of a team that won its last game. So every streak a card says is one the whole
schedule holds. Under 2 D1 games in the run = no streak line. **The page's own check agrees:** `sports_card_check`
(`team_facts` "streak_d1", `facts`) takes either count for a college hoops team - the run on every game (the cards
written before) or its D1 games - so a true line is never cut. Rebuilt: "🔥 3 straight W's for SC Upstate."

**(b) 📋 A RECORD RUN UP ON NON-D1 SCHOOLS IS NEVER OUR SELLING POINT (`REC_D1` / `site_puffed` / `_d1_share`).**
Found while checking (a) - the same family, and bigger. The Tarleton St card: "🏟️ 5-0 in their own building - Tarleton
St wins more than it loses there." and "📋 Tarleton St sits 7-4 so far." **Four of the five home wins and four of the
seven wins were over non-D1 schools** (Cameron, UT Dallas, Randall, UNT Dallas). Against D1 teams Tarleton St is 1-0
at home and **3-4**. Now, in college hoops, OUR home / road record (the body line, the refill's, the line under the
pick) is said only when the D1 games there are a good record by themselves (60%+, up by 2+), and the 📋 record line
only when the D1 record is a winning one (60%+ for the plain line); the line under the pick never sells a record its
D1 games don't hold. **A gate on whether the line is said** - a record a card does say is still the whole one, so the
page's check reads it as before. Our losing record as a knock and THEIR records are untouched. Rebuilt, the Tarleton
St card loses both lines and still has seven facts (the turnovers, the line, the break, assists, Lindenwood 84-61,
both last games with the tune-up named).

**(c) 👌 THE "ACROSS A TEAM LUCKY FROM THREE" WEIGHT SAYS ITS NET ON THE CARD (`sports_card_sell.NET_LUCK`).** SC
Upstate posted because of two weights and its card said one. Davidson are 96 for 254 from three against D1 teams
(37.8%) and D1 teams are 73 for 243 against them (30.0%) - a net of 7.8 points, over the 5 the weight asks. But the
card's three wordings need one half to be loud: their own threes at 38%+ (37.8 - missed by two tenths) or teams under
29% against them (30). So the weight moved the pick (without its 0.02 the stack is 0.03 - no play) and had no line
(11/23: every reason on the card; a weight that moves a pick has a card line that says so). A fourth wording says
both halves as counts, as a gap that closes: "👌 From three against D1 teams: 96 for 254 for Davidson (38%), 73 for
243 for the other bench (30%). Luck like that from deep don't hold all year." It passes the page's own number check
(`sell_numbers`). **Rebuilt, the SC Upstate card has 6 fact lines - at its floor, no longer SHORT.** San Francisco
stays at 5: the files hold no more for that side.

Read and left alone: the Penguins' 🥅 line names Vasilevskiy with his save % - the page shows it only once the goalie
page confirms him (11/17), and the card audit raises nothing; the Penguins card's 🥊 "blown out in their own building"
line is cut on the page as a repeat of the line under the pick (the check doing its job).

## 2. Yesterday's picks (12/11) - 2-0, +1.30u

| pick | result | why | the close |
|---|---|---|---|
| Purdue +2.5 (-115) ½u (the spread stack +0.08: Tennessee a top-25 team on its first true road game, across the hot-ATS side, across a team lucky from three) | WON 90-63 outright | 39-30 at the half, 51-33 after it - a 27-point win over a team laying points; the box is not on file yet, so which reason showed cannot be said | closed +3.5 (-115) - **the close was a point better than ours** (the market moved toward Tennessee all day and was wrong) |
| ⛰️ Over 147.5 (-115) 1u Wyoming @ Colorado St (posted 12/10) | WON 88-84 (172) | cleared by 24.5 | closed 147.5 - the same number |

The board 1-0, +0.43u; the early box 1-0, +0.87u. Beat the close on 0 of 2 (one the same, one a point worse). Pick
audit: no flags. **The spread stack is 14-8 live (63.6% covered, +2.4u on 11u)** - judged at 100, off under 52.4%.
**The altitude over is 10-11 (-2.0u at its posted sizes), 21 of its 50.** Nothing false in either read; nothing to fix.

## 3. The lead tracker - nothing at a judge

`lt_crossed.py 2026-12-11` -> `lt_crossed_out.txt`; `lt_judges.sh`, `lt_old_judges.sh` (every judge written in the
code or in SPORTS_FINDINGS, read at its size) -> `*_out.txt`; `lead_tracker.py` -> `lead_tracker_out.txt`.

**Crossed a round mark since yesterday (two tags, neither at its judge):**

- "college hoops road dog, first game back from a neutral site (fade)" - **17-23, +13.1% on 40** (13.8 wins expected).
  Its judge is 50. It is running AGAINST its fade - read it at 50, not before.
- "college hoops home side vs a top-25 road team, Nov-Dec" - 9-11 at 20 of its 50 (the top-25 road side itself 9-8
  covering at 17). Yesterday's Purdue win is in it.

**Moved, not at their size:** the glass's spread fade 178-191 on 369 (48.2% - still working, kept 12/11); the hot-ATS
side 2-5 covering at 7 of 50 (all three of today's stack plays lean on the side across it - the fade is paying); the
paint dog 8-7 at 15 of 60 (today's Magic); the hockey money-left dog 24-56, -22.5% at 80; the top-minutes-sat hockey
dog 2-4; the weak-building small favorite 3-4 at 7 of 50. No built weight reached a stated judge today.

## 4. The day's reads (212 cells - the family bar is |z| 3.68; the best cell is 2.63 on 59 plays)

**Looked up first and dropped because answered before** (about forty candidates; `SPORTS_FINDINGS.md`): bowls and
the interim coach (11/29), the service academies' totals (11/14), the NBA Cup, matinees and tip hours, shootouts and
overtime, shutouts, the exam break, rematches / look-ahead / letdown spots, the day of the week, referees, pace,
fouls and the whistle (11/10), offensive rebounding, every team-box and player-box column (11/20-11/28), line-move
shape / steam / reversal / the line that sat still (10/8-11/17), key numbers, low and high totals, late-season NFL and
clinch / eliminated, winless / unbeaten starts, senior night, the double-digit dog, close-game luck, time zones and
the body clock, homestands and trips, our own men out (12/11), the thin day (12/11), the short card and the line
move as the only reason (12/10), the hold and the second look (12/9). **Could not be run:** the total's move (our
line tape holds moneylines and spreads, no totals; the paid history none), the first round of the 12-team playoff on
campus (eight games ever), homecoming / trap-game / award talk (no data).

**What is left is data that did not exist before.** Two stores were never read: the futures board (11/14: "could not
be run - on file from 10/2 only"; 72 days now) and several stamps on our own posted legs.

| # | read | verdict | numbers |
|---|---|---|---|
| S1 | **THE FUTURES BOARD'S MOVE** (`s_futures.py`): a team whose conference-winner price shortened / lengthened the most over 7 days (the top / bottom fifth of its league that day) - the market marking it up or down - against its next game's price. NBA 356, hockey 495, NFL 144 priced games since 10/3; wins against the no-vig close, ESPN's open the second price | **nothing - the game price already has it** | NBA: the faller as a dog 38 of 94 against 31.6 (z +1.41; the open 35 of 86 against 29.2), the riser as a dog 16 of 44 against 16.5. Hockey: the riser as a dog 20 of 62 against 25.1 (z -1.32), the faller as a dog 17 of 55 against 21.0. NFL: the riser as a dog 3 of 18 against 6.8 (z -1.86), the dog facing a riser 7 of 29 against 10.5. The signs disagree across the three leagues and no cell reaches |z| 2. One season - read it again when a second season is on file, not before |
| S2 | **THE FUTURES BOARD'S LEVEL**: the dog the futures board rates ABOVE tonight's favorite (the higher no-vig share of its conference market; by 1.5x+) | **nothing** | NBA 14 of 42 against 16.5 (the open 8 of 30 against 11.9, z -1.47); hockey 35 of 75 against 33.0; NFL 7 of 16 against 6.6. The hockey favorite the board rates higher 154 of 216 against 139.0 (z +2.14) - this season's hockey favorites are running hot as a whole (165 of 237 against 151.7), the same thing |
| S3 | **THE SAME TEAM AGAIN** (`s_today.py`; today's Penguins are a unit play for the third time in eleven days): a board play on a team we bet inside the last 7 days | **nothing to change - going back to a team has not been a worse bet** | the same team again 16-8 against 11.0 (z +2.06; hockey 13-4 against 8.1); after the earlier one WON 10-3 against 6.1, after it LOST 6-5 against 4.9; a first play in 7 days 94-92 against 83.1. 24 plays - under the bar, and nothing argues for sitting out a team because we were just on it |
| S4 | **THE PUBLIC STAMP ON OUR OWN PLAYS** (four of today's five legs carry "fade" - the tickets on the other side) | **nothing to change** | the public on the other side 67-76 against 59.0 (z +1.37, +25.1u on 135.5u); on our side 25-10 against 19.6 (z +1.85 - nearly all favorites: 24-8 against 18.1; hockey 14-2 against 9.1); no split read 18-14 against 15.6. Our dogs are almost always against the public (131 of 150) - the stamp says the kind of play, not a different bet |
| S5 | **THE WEIGHED READ UNDER THE PRICE** (today's ⭐ Penguins: the weighed read 43.3% against the 44.6% the price needs, the own read 47.7% over it) - moneyline board plays by which stored read clears the posted price | **nothing to change; a note for the Monday review** | neither read clears the price (floor plays, thin favorites, gated hockey dogs) **37-22 against 27.0 (z +2.63, +20.4u on 51.5u)** - the best cell of the day, and what the 11/17 sizing study already said: the plays the raw read does NOT love are the ones that pay. Weighed under / own over (today's Penguins' cell) 18-31 against 20.4 (z -0.71, -7.8u on 48u; the hockey Dog of the Day in it 1-4); both over 15-21 against 14.9. Under the bar of 3.68; 49 plays say nothing about a 2u hockey Dog whose rule (the score gate + the own read not under the market) was set on 153 replay dogs |
| S6 | **HOURS FROM THE POST TO THE START** (a play that sits all day takes the day's news; today's Tarleton St posted two hours before its tip) | **nothing** | under 3 hours 21-27 against 21.7; 3-6 hours 18-18 against 15.6; 6-9 hours 42-36 against 34.7; 9+ hours 29-19 against 22.1 (z +2.03). The long-sitting plays have done BETTER, not worse - no case for a later post (the 11/19 timing study said the same on the price) |
| S7 | **OUR OWN PLAYS AT HOME AND ON THE ROAD** (live, by league) | **nothing** | home dog 21-32 against 20.9; road dog 41-47 against 36.8; road favorite 17-6 against 12.9; home favorite 11-3 against 8.0. College hoops road dog 10-5 against 6.1 (z +2.06 - the 11/17 road gate); the NFL road dog 1-6 against 2.6 and college football's road dog 4-8 against 5.3 - football, nearly done, and both already cut (the gap play's pause, the 11/14 honest check) |

**Not ten.** The owner's rule is no repeats: about forty candidates were answered before, and seven reads were all the
new data on this machine would carry. Nothing wired from them.

## 5. What is wired

| | switch | what it does |
|---|---|---|
| 🔥 a college hoops streak counts D1 games | `sports_breakdown_v24.STREAK_D1` (False = every game) | words only; the page's check takes either count |
| 📋 our record run up on non-D1 schools is no line | `sports_breakdown_v24.REC_D1` (False = as before) | words only; a gate on whether the home / road / record line is said |
| 👌 the across-three-point-luck weight says its net | `sports_card_sell.NET_LUCK` (False = no such line) | words only; a reason line for a weight that had none |
| the cards are written again | breakdown `VERSION` 95 | open cards only - never a pick |

**No new weight. No new lead. No tracker tag. No pick, price, size or standing rule changed.**

## 6. The owner's calls (not wired)

None new. Still open from before: the glass's spread weight by the letter of its judge (12/11), the top-scorer term
in the ½u stack (12/11), the altitude over's size (10-11 at 21 of its 50; one open tonight), the 🔍 hoops gap play,
the suspension hold's off switch, an NBA second-night dog held for its report (12/1), a college football spread play
off a win that didn't cover (12/4), the audit's eight options, the Odds API key (still 401 - Bovada is covering
tennis), and for the crypto side the paper engine's pulls that name no branch (12/10).

## 7. The CLAUDE.md bullet (WRITTEN OUT HERE, NOT ADDED - paste above "ONLY PRODUCTIVE STUDIES")

- 🔥 A TUNE-UP IS NEVER FORM - THE STREAK AND OUR OWN RECORD TOO, AND 👌 A WEIGHT THAT MOVES A PICK SAYS SO (12/12 daily studies - no new weight, no new lead, nothing at a judge; results/studies/daily_1212/README.md; tests test_daily_1212_* (three); breakdown VERSION 95): (1) A COLLEGE HOOPS STREAK COUNTS DIVISION I GAMES (the SC Upstate +21.5 card: "🔥 4 straight W's" - one of the four over S Wesleyan, a non-D1 school): a heater or a skid, ours or theirs, counts the D1 games of the team's CURRENT run (sports_breakdown_v24.STREAK_D1 / _streak_d1; False = every game) - the run is still read on every game, so "lost 3 straight" is never said of a team that won its last one; under 2 D1 games in the run = no line. The page's check takes either count for a college hoops team (sports_card_check team_facts "streak_d1"), so a true line is never cut. (2) OUR RECORD RUN UP ON NON-D1 SCHOOLS IS NEVER THE SELLING POINT (the Tarleton St -6.5 card: "🏟️ 5-0 in their own building" and "📋 sits 7-4" - four of the five and four of the seven over non-D1 schools; against D1 teams 1-0 at home and 3-4): in college hoops our home / road record is a line only when the D1 games there are a good record by themselves, the 📋 record line only when the D1 record is a winning one, and the line under the pick never sells a record its D1 games don't hold (REC_D1 / site_puffed / _d1_share) - a gate on whether the line is said, the record a card says is still the whole one; a knock and THEIR records untouched. (3) THE "ACROSS A TEAM LUCKY FROM THREE" STACK WEIGHT SAYS ITS NET (sports_card_sell.NET_LUCK): when neither half is loud by itself (their threes under 38%, teams over 29% against them) the 👌 line says both as counts, as a gap that closes - SC Upstate posted on that 0.02 and its card had no line for it. (4) NOT RULES, READ ONCE (212 cells, the bar |z| 3.68, the best 2.63): the futures board's 7-day move and its level say nothing the game price doesn't (one season - read again with a second); a play on a team we bet inside 7 days is 16-8 against 11.0; the public's side, the hours from the post to the start and the floor change nothing; the board plays neither stored read loves are 37-22 against 27.0 - the 11/17 sizing study's point, for the Monday review.
