# 12/18 daily studies

The owner's daily routine - the board check, yesterday's pick, the lead tracker and the day's NEW reads - run under
the standing bar (a new weight only if it survives counted against EVERYTHING read today, plus both halves and the
five checks).

**In one line:** **ONE WEIGHT WIRED (a half weight, hockey), FIVE TRACKER TAGS, ONE CARD FIX (words only), ONE SIZE
OPTION FOR THE MONDAY REVIEW.** Today's board asked what the engine had never read: on a back-to-back, WHAT HAPPENED
THE FIRST NIGHT. A hockey dog on its second night that won the night before by 3+ goals, against a rested favorite,
won **56 of 223 where the close expected 87.7 (-39.3%, 9 of 9 seasons under its price)** - twice as bad as the tired
dog the engine already takes 3 off. From the 12/19 games it reads 1 more off. The board's three plays are inside every
rule; two of the cards argued both ways about covering the spread ("their 6 of 10 can't last" above "we covered 5 of
8") - fixed at the root for the cards written from tomorrow. Yesterday went **1-0, +0.46u** (Oklahoma -26.5 won by
42). **No posted pick, price or size changed. No standing rule changed.**

Tests (three, in `sports_test.py`):
`test_daily_1218_board_check_a_card_whose_reason_is_their_covers_cooling_off_never_sells_our_covers`,
`test_daily_1218_the_hockey_dog_on_its_second_night_off_a_three_goal_win_reads_one_less_from_the_12_19_games`,
`test_daily_1218_the_first_night_leads_log_and_move_nothing`.

## 1. The board check (12/18)

64 games on the Pacific day; `slate_check.json`: 64 games / 53 looked at / no problems. `board.py` -> `board_out.txt`;
`shown.py` -> `shown_out.txt` (each card as the page shows it); `team_games.py` -> `team_games_out.txt` (every posted
team's games, scores and closing spreads - the card numbers checked by hand); `card_rebuild.py` ->
`card_rebuild_out.txt` (the two hoops cards written again under today's fix).

**What posted at 16:00 UTC (three plays - one changed from the 13:38 preview):**

| pick | size | check |
|---|---|---|
| ⭐ Avalanche +100 vs Hurricanes - the hockey Dog of the Day through the best-hockey-dog FALLBACK (dog score 3.74 against the fallback's 3; its own read 50.7% against a no-vig 47.8% - 2.9 points over, the fallback needs 2; the Hurricanes inside the back-to-back clock, lost 1-0 in Utah the night before) | 2u | the hockey Dog at +100..+150 is 2u, thin or not (10/30). Not a 💎 (the score is under 8). The ⭐ is right: a Dog of the Day at +150 or shorter (12/1), its read beats its price, nothing bigger on the board; between the two 2u plays the bigger edge on its read takes it. Action Network -102 - confirmed. The score already carries two fades (a top ice-time man sat the last game -1, gives the puck away on the road -1). Three Avalanche men on ESPN's report at the post (O'Connor, Blackwood, Miner) - none a top ice-time man, a top scorer or the #1 goalie, so the 12/15 weighed hold let it post, as built; the Hurricanes' list was empty |
| 💎 Niagara -142 vs Binghamton - **the college hoops MAX PLAY on the moneyline** (the preview had Niagara -1.5 as a ½u stack play: at the post the favorite passed the Lock's own test on its weighed read - 58.9% against the 58.7% the price needs and a no-vig 56.1% - and the max play goes first, one pick a game) | 2u | both teams 10+ games in (11 and 12), so 2u not 1u. Its own spread side carries the stack (+0.05, four weights) - the 11/16 study's better half (31-10). The run log: "no thin-edge Lock: Niagara -142" then "💎 max play ... its record 1-0 (judge at 25)" - the label never says Lock, as the rule wants. Action Network -142 - the same number. The price is -158 by 17:59 UTC |
| Drake +3.5 (-105) vs Davidson, in Kansas City - the college hoops spread stack at +0.05 on two weights (across the hot-ATS side; Davidson a time zone from home) | ½u | never worse than -127; **no second source lists the game - flagged loud in the run log and the pick check, never a hold (the 11/23 rule)**. The number is +4.5 by 17:59 UTC. Its record 19-12 going in (judge at 100) |

One pick a game, nothing past -150 / +350, no lean, every pick with units. **🐶 The 12/17 hoops dog sizes: no slot dog
and no 🔍 gap play posted today, so their first board is still to come** - the code was read again
(`ncaab_slot_2u_read("2026-12-18")` = 99, a slot dog / gap play dated 12/18 at a read of 7 = 1u). The NBA floor had no
play again (every dog under a score of 0, past +199 or waiting on a key man) and stays 6-12 at 18 of 20.

**Every card number re-checked against the game files - all true** (`team_games_out.txt`): the Avalanche 11-5 at
home, the two Canadiens games, the Hurricanes' third road game in six days, 3 wins in 6 as the dog; Niagara's three
straight D1 wins and 80-73 over its last three D1 games (the Mansfield tune-up left out, as the rule wants), 5 covers
in 8, Binghamton 6-4 against the spread, the two road beatings; Drake's last three (77-73), 5 covers in 8, Davidson
8-4 against the spread and the SC Upstate night (-21.5, won by 7); Davidson a time zone from home in Kansas City and
Drake in its own. The page's check cut one line by itself (the non-D1 "Fresh off" line on the Niagara card) and
updated the Hurricanes' goalie (Kochetkov projected, Bussi was in net last night).

### The fix - 🎟️ A CARD NEVER ARGUES BOTH WAYS ABOUT COVERS (words only)

`sports_card_sell.COVERS_FROM` / `ATS_HOT_SURE` / `covers_on` / `ats_fade`; `sports_breakdown_v24._covers_fade`;
`sports_card_check.covers_fight` / `Q_COVERS`.

The Niagara card, under the pick: "🧭 Give me Niagara: Binghamton beat the spread in 6 of their 10 games this year.
Nobody keeps that up." Two lines down: "🎟️ Niagara beat the spread 5 times in their last 8." The Drake card the same:
Davidson's 8 of 12 "nobody keeps that up", Drake's 5 of 8 "they been better than the book thinks". Every number is
true - and the card says covering the spread is luck when they do it and skill when we do. (Yesterday's Oklahoma card
led with the same "6 of their 10 ... Nobody keeps that up".) And 6 of 10 is no run at all: plenty of teams keep that
up.

- **The pool:** a card whose leg carries the hot-ATS reason (the side across has beaten its spreads by 3+ more a game
  - the stack's biggest weight) never gets a 🎟️ line about OUR covers (the deep pool's count and the spread card's
  "straight covers" line). The card refills from its other facts, as always.
- **"Nobody keeps that up" is said only of a real run** - 7 of 10 or better. Under that the line says the count with
  the plain tails ("Runs like that cool off." / "That kind of run comes back down.").
- **The page's check (every render):** a 🎟️ line selling our covers on such a card is cut ("sells our covers on a
  card whose reason is that covers come back down"); THEIR missed covers stand.
- **Dated:** for a game that starts on / after 12/19 10:00 UTC - the 12/19 Pacific games. **The three cards up today
  stay exactly as they posted** (no VERSION bump - a re-write would have left the Niagara card a line under its
  floor an hour before its tip; `card_rebuild_out.txt` shows what each would read like). `COVERS_FROM = None` = off.

## 2. Yesterday's pick (12/17) - 1-0, +0.46u

`yday.py` -> `yday_out.txt`; `yday_box.py` -> `yday_box_out.txt`.

| pick | result | why | the close |
|---|---|---|---|
| Oklahoma -26.5 (-108) ½u vs Jackson St (the stack +0.05: across the hot-ATS side, the glass) | **WON 100-58** - covered by 15.5 | up 51-30 at the half; 16 of 23 from three, 28 of 32 at the line, the glass 35-14 (the stack's second weight, true on the night); Jackson St's covering run stopped, as the first weight said | closed **-24.5 (-114)** - the close was 2 points BETTER than ours (the money came for Jackson St and we laid two more than the close) |

The pick audit: no flags; one closing-line note (the 2 points). No missed injury, no stale number. The card's 🥊 line
was yesterday's fix. After the day: the spread stack **19-12** (judge at 100), the college max play 1-0 (judge at 25).

## 3. The lead tracker

`lt_crossed.py 2026-12-17` -> `lt_crossed_out.txt`; `lt_judges.sh` -> `lt_judges_out.txt`; `lead_tracker.py` ->
`lead_tracker_out.txt`.

**No built weight and no lead reached a stated judge today.** Crossed a round mark, read against its rule, nothing to
do: "college hoops spread side the big-favorite dial alone leans" 111-89 (55.5%) at 200 (its judge was 100 and it is
past it at 53%+ - the cut it judged is the 11/13 lean rule, and leans are gone since 11/16, so nothing posts either
way; said again for the record), "NHL dog vs a slumping goalie (fade)" 25-51, -21.7% at 76 and "NBA dog, dog score -4
or less (fade)" 23-52, -14.4% at 75 (fades working, no judge attached), "NHL dog, 4th game in 6 nights (fade)" 9-17 at
26, the NHL home / road split's two leads 15-11 and 11-14 at 25-26 (judge at 60). **In sight, unchanged:** the rust
weight's two tags still 47 and 48 of their 50 (the faded home side 22-25 - on today's count it stays); **the NBA floor
6-12 at 18 of 20** (no floor play for two days).

## 4. The day's reads

**Why five and not ten:** the conventional well is dry (the 12/11-12/17 lists). Checked today before running and
dropped as answered: the stack side's moneyline (11/11 - +10.6% as a favorite), the max play by its own spread side's
stack (11/16 - 31-10 against 11-7), the max play by the weighed margin (11/16), the stack play at a neutral site /
by the size of its number / by how many weights (12/17 - the last one is Monday's, not re-read), the team after a
shutout, the back-to-back by when its first game was played (12/15) / by who sat (12/1-12/2) / by the clock, the first
home game after a trip, the Christmas break, the NBA Cup, bowls and opt-outs (12/16), late-season NFL spots, the ML
against its own spread, the second meeting, the man who sat by how long he has been out (12/2). What was left is what
TODAY'S BOARD asks and nobody had: the Dog's path, and the first night of a back-to-back - plus two mirrors of the
12/5 reads on the same rig.

Rigs: S1 on the 12/17 board replay (`dogs_1217/xlib.py` - the board today's code builds, 2023-10 -> 12/15/2026, the
close); S2-S4 on the 12/5 rig (`daily_1205/s_today.py` - every finished game, the player boxes, ESPN's close at its
own juice with the open beside it, regular season, nothing from after the game; 2018-19 -> 12/4/2026, the box reads
2021 on). **About 400 cells read - the family bar is |z| 3.9.**

| # | read | verdict | numbers |
|---|---|---|---|
| S1 | **THE HOCKEY DOG OF THE DAY BY THE PATH IT TOOK** (today's Avalanche: the fallback - score 3..6 with the own read 2+ over the market - posts at the gated Dog's 2u) `s1_nhl_dog_path.py`, `s1b_live.py` | **a SIZE question for the Monday review / the owner's option - not wired** | the GATED Dog / runner-up at +100..+150 (score 6+): **138-117, +18.7%, 10.4 points over the close** (train +13.1% / held +21.3% / this season 18-11, 4 of 4 seasons) - the 2u is earned there. The FALLBACK Dog: posted 11 times in 3.2 replay years, **4-7**; its POOL (every hockey dog +100..+150 at a score of 3..6 with the own read 2+ over the market) **52-63, +0.2%, 1.7 points over the close** (train -5.1% / held +16.4% / this season 5-8, 1 of 4 seasons up) - an ordinary dog; a random 115 of the gated Dogs as low **14 of 2,000**. Live since 10/31: gated 10-8, the fallback 1-0 (Jets +124) + today. At 2u the 11 replay ones cost 4.0u, at ½u 1.0u - about 1u a year either way |
| S2 | **THE LONG NIGHT** (NBA / hockey / college hoops: all three top-minutes men played the last game and one played 120%+ of his minutes - the mirror of the 12/5 short night) | **dead** | NBA the dog off one 176 of 491 against 174.9, the dog facing one 182 of 499 against 179.8; on a second night too 31 of 104 against 37.0 (z -1.2). Hockey 76 of 208 against 80.1. College 1,154 of 3,329 against 1,180.2. No cell past |z| 1.3 on the moneyline; the spread lines sit on the base |
| S3 | **THE MAN WHO WENT OFF** (NBA / college hoops: the top scorer, 12+ a game, scored 175%+ of his average the last game - the mirror of the 12/5 quiet night) | **dead** | NBA: the team as a favorite -151..-400 28 of 54 against 35.9 (z -2.3, held -6.6% on 20), the dog facing one 40 of 89 against 31.7 (z +1.9) - small and under the bar; college 150 of 422 against 150.3 as a dog, 80 of 159 against 85.1 as a small favorite. Nothing |
| **S4** | **THE BACK-TO-BACK BY WHAT HAPPENED THE FIRST NIGHT** (one team on its second night, the other rested: won / lost / by 3+ goals or 15+ points / shut out / a one-goal game) `s_today.py s4`, `s_follow.py` | **ONE WEIGHT (hockey, half) + FOUR LEADS** | below |
| S5 | **THE SECOND LOOK AS A READ** (new data: every posted price since 11/23 carries a second source's number; today's Drake had none) `s5_second_look.py` | **a count, nothing** | graded since 11/23 - moneylines: the same number 15-18, ours better by 3c+ 5-6, theirs better 3-1, no second source 3-3; spreads: the same 11-5, no second source 2-3. 82 plays in eight cells |

### S4 - the first night of a back-to-back

The engine reads a back-to-back as one fact (the last game started inside 29 hours): a tired hockey dog against a
rested favorite reads 3 less, the rested dog against a tired favorite 3 more. The 12/15 read split it by WHEN the
first game was played (no difference in hockey). Nobody had read the RESULT of the first night.

**Hockey, 2018-19 -> 12/4/2026, one team on its second night and the other rested (`f4_..._out.txt`):**

| the tired team | as a dog +100..+350 | every price -400..+350 |
|---|---|---|
| every one (the control - the built -3) | 374 of 1,167 against 442.8, **-18.7%** | 806 of 1,918 against 868.0, -12.0% |
| **won the first night by 3+ goals** | **56 of 223 against 87.7 (z -4.4), -39.3%** | **150 of 395 against 185.4 (z -3.7), -25.3%** |
| won it by less | won by 1: 71 of 229 (-17.3%); by 2: 41 of 98 (+1.6%) | 270 of 580 against 268.2 |
| lost it by 1-2 | 122 of 357 against 135.9, -14.8% | 217 of 546 against 242.4 |
| lost it by 3+ | 84 of 260 against 95.4, -15.1% | 169 of 397 against 172.0 |

The cell - **the tired dog off a 3+ goal win**:
- both halves: 2018-22 **-36.6% on 120** / 2023-26 **-42.4% on 103**; ESPN's open **-46.1% on 103** (the early number
  is worse, not better); **9 of 9 seasons under its price** (this season 15 games, -33%);
- a price-matched random set as bad **0 of 2,000**; a random 223 of the TIRED DOGS THEMSELVES as bad **3 of 2,000**
  (it is not the built -3 again); z against its own control -2.8;
- a step at 3, not a slope: won by 3 **38 of 147 against 58.0 (-35.9%, 9 of 9 seasons)**, by 4+ 18 of 76 against 29.7;
- in the 2u band +100..+150: **38 of 137 against 59.8** (9 of 9 seasons); at home 9 of 38, on the road 47 of 185;
- not the built hot dog (-2 on a 3+ game win streak): NOT on a streak **40 of 165 against 63.9**;
- the same team as a small favorite is at its price (56 of 105 against 54.7), as a favorite -151..-400 38 of 67
  against 43.0; **the puck line across it +16.4% on 397** (4 of 4 train seasons, held +13.6%).

The five checks: fair (the close, the open beside it, the first night's score is known before the puck) YES; blind
(a count, nothing fit) YES; seasons 9 of 9 YES; this season -33% on 15 YES (thin); a second check - the open, the
puck line across, every price pooled, the rested favorite across (below) - YES. Counted against everything read today
(|z| 3.9) it clears against the price (4.4); against its own control it is 2.8 - which is why it is a HALF weight.

**The rested side across (what the engine actually bets more often):**
- the rested SMALL FAVORITE -150..-101 across a team off a 3+ goal win: **95 of 153 against 81.6 (z +2.2), +10.7%**
  (+8.4% / +13.4%, the open +17.8%; 34 of 2,000 against its control) - under the bar on the band: a lead;
- the rested DOG against a tired FAVORITE (the hockey Dog's and the 💎's own spot) is +3.0% on 544 as a whole; when
  the favorite won the first night by 3+ **53 of 118 against 47.2 (+9.0%)**; when it LOST by 3+ **33 of 93 against 38.4
  (-16.8%, both halves down; 92 of 2,000 against its control)** - the one cell of the Dog's spot that runs under. A
  lead. (Tonight's Hurricanes lost by ONE - 46 of 94 against 38.5 for the dog across, an ordinary to good spot.)

**The NBA (15+ points) runs the other way on the loss:** a team on its second night that LOST the first by 15+ won
**136 of 269 against 115.4 (z +2.7), +13.7%** (both halves, 3 of 2,000 against every tired team) - as a dog 70 of 176
against 59.4; the rested side across it: the dog 21 of 78 against 28.4, the small favorite 18 of 49 against 26.1. The
NBA team off a 15+ WIN is 149 of 333 against 163.7 (z -1.7) - the hockey direction, weaker. Under the bar: two leads.

## 5. What is wired

| | where | what it does |
|---|---|---|
| 🌙 the hockey dog on its second night off a 3+ goal win reads 1 less | `sports.NHL_B2B_WIN_FROM` "2026-12-19" / `NHL_B2B_WIN_GOALS` 3 / `NHL_B2B_WIN_PTS` 1 / `nhl_b2b_win_pts` in `dog_spots`; `sports_sched.first_night`; stamped by `sports.mark_sched` (`first_night_m` / `opp_first_night_m`) | a WEIGHT on top of the built -3, inside the cap; never a gate, a hold or a size; no favorite read, spread or total moves; unread (no final first game on file, both teams on a second night) = 0; `None` = off. HALF the usual hockey weight on purpose |
| its judge + four LEADS, from the 12/19 games | `sports_leads.DAILY_1218_FROM` / `daily_1218_tags` | "NHL dog on its second night off a 3+ goal win, the favorite rested (the -1's judge)" - at 30 graded: over +5% = off, -25% or worse = the five checks for the full 2; "NHL rested small fav -150..-101 vs a team on its second night off a 3+ goal win (lead)" (40); "NHL rested dog vs a favorite on its second night off a 3+ goal loss (fade) (lead)" (30); "NBA dog on its second night off a 15+ point loss, the favorite rested (lead)" (40); "NBA rested dog / small fav vs a team on its second night off a 15+ point loss (fade) (lead)" (40). Never read by the board |
| 🎟️ a card never argues both ways about covers | `sports_card_sell.COVERS_FROM` / `ATS_HOT_SURE` / `covers_on` / `ats_fade`; `sports_breakdown_v24._covers_fade`; `sports_card_check.covers_fight` | words only, cards for the games from 12/19 |

**What the weight does to the board:** little, by design. A tired hockey dog already reads 3 less and seldom reaches
the Dog's gate of 6; the extra point matters for the ½u floor (a second floor play needs a score of 0) and the
runner-up. About 25 such dogs a season; the tracker logs every one, posted or not. **No pick, price, size or standing
rule changed.**

## 6. The owner's calls

**One, with numbers - the hockey Dog through the FALLBACK at ½u, not 2u** (today's Avalanche; a posted pick keeps its
units whatever is decided). The 2u was sized on the Dog as a whole; split by path, the gated Dog (score 6+) is
138-117 at +18.7% and the fallback's pool (score 3..6, the own read 2+ over the market) is 52-63 at +0.2% - an
ordinary dog (a random 115 of the gated Dogs as low 14 of 2,000). Against wiring it today: the pool's held-out half
is 18-16, +16.4%, the fallback posts about 4 times a year (11 in the replay, twice live since 10/31 - the first one
won), so it is about 1u a year either way, and it was one of ~400 cells. **Recommended: the Monday sizing review
reads it with the week's rows; his yes wires it sooner (a dated constant, ½u like the Dog past +150).**

Carried, unchanged: the stack play at 1u when 3+ weights agree (12/17 - Monday's, not re-read today); the altitude
over's size, the 🔍 hoops gap play, the suspension hold's off switch, the NBA second-night hold, the college football
spread play, the 12/17 dog options, the Odds API key (still 401).

Standing judges in sight: the NBA floor at 20 (6-12 at 18), the rust weight's two tags at 50 (47 and 48), the college
max play at 25 (1-0 + tonight's Niagara), the altitude over at 50, the hoops read-5+ judge at 40.

## 7. The CLAUDE.md bullet (WRITTEN OUT HERE, NOT ADDED - paste above "ONLY PRODUCTIVE STUDIES")

- 🌙 THE SECOND NIGHT AFTER A COMFORTABLE WIN, AND 🎟️ A CARD NEVER ARGUES BOTH WAYS ABOUT COVERS (12/18 daily studies - one half weight, five tracker tags, one card fix; results/studies/daily_1218/README.md; tests test_daily_1218_* (three)): (1) 🌙 THE BACK-TO-BACK BY WHAT HAPPENED THE FIRST NIGHT (S4 -> f4; the 12/18 board - the Avalanche +100 Dog against the Hurricanes, 1-0 losers the night before): the engine read a back-to-back as one fact and had never read the first night's result. Every hockey game 2018-19 -> 12/4/2026 with one team on its second night and the other rested, ESPN's close: the tired DOG +100..+350 is -18.7% on 1,167 (the built -3); the one that WON THE FIRST NIGHT BY 3+ GOALS won 56 of 223 where the close expected 87.7 (z -4.4), -39.3% (2018-22 -36.6% / 2023-26 -42.4%, the open -46.1%, 9 of 9 seasons under its price, a price-matched placebo 0 of 2,000, 3 of 2,000 against the tired dogs themselves; a step at 3 - won by 2 is +1.6% on 98; not the built hot dog - not on a 3+ game win streak 40 of 165 against 63.9; +100..+150 38 of 137 against 59.8; the puck line across it +16.4% on 397). About 400 cells were read that day (the family bar |z| 3.9) - it clears against the price. FROM THE 12/19 GAMES a hockey moneyline DOG on its second night against a rested favorite that won the night before by 3+ goals reads -1 on its dog score, on top of the -3 (sports.NHL_B2B_WIN_FROM / NHL_B2B_WIN_GOALS / NHL_B2B_WIN_PTS / nhl_b2b_win_pts in dog_spots, sports_sched.first_night, stamped by mark_sched; None = off) - a WEIGHT inside STUDY_CAP, never a gate, a hold or a size; no favorite read, spread or total moves; unread (no final first game on file, both teams on a second night) = 0. HALF the usual hockey weight on purpose (against its own control z -2.8, not replayed on the board): tracker tag "NHL dog on its second night off a 3+ goal win, the favorite rested (the -1's judge)" judges it at 30 graded - over +5% = off, -25% or worse = the five checks for the full 2. FOUR TRACKER LEADS off the same stamps, never read by the board (sports.DAILY_1218_LEADS_FROM, sports_leads.daily_1218_tags): the rested hockey small favorite -150..-101 across such a team (95 of 153 against 81.6 - judge at 40), the rested hockey dog against a favorite on its second night that LOST the first by 3+ goals (33 of 93 against 38.4 - the Dog's / the 💎's own spot, the one cell of it that runs under - at 30), the NBA dog on its second night off a 15+ point LOSS (70 of 176 against 59.4; every price 136 of 269 against 115.4 - at 40) and the rested NBA dog / small favorite across one (39 of 127 against 54.5 - at 40). DEAD the same day, not re-studied: the long night (a top-3 minutes man at 120%+ of his minutes the last game - NBA, hockey, college) and the man who went off (the top scorer at 175%+ of his average). (2) THE HOCKEY DOG BY ITS PATH (S1): the gated Dog / runner-up at +100..+150 (score 6+) 138-117, +18.7% on the board today's code builds - the 2u is earned there; the FALLBACK Dog's pool (score 3..6, the own read 2+ over the market) 52-63, +0.2% - an ordinary dog at 2u about 4 times a year. THE OWNER'S OPTION / the Monday sizing review, not wired: the fallback Dog at ½u (about 1u a year either way; the pool's held-out half is 18-16). (3) 🎟️ THE CARD (the 12/18 board check - the 💎 Niagara -142 card: "Binghamton beat the spread in 6 of their 10 games this year. Nobody keeps that up." under the pick and "🎟️ Niagara beat the spread 5 times in their last 8." two lines down; the Drake +3.5 card the same): from the 12/19 games a card whose leg carries the hot-ATS reason never sells OUR covers - the pool (sports_breakdown_v24._covers_fade) and the page's check on every render (sports_card_check.covers_fight, Q_COVERS; THEIR missed covers stand) - and "Nobody keeps that up" is said only of a real run, 7 of 10 or better (sports_card_sell.COVERS_FROM / ATS_HOT_SURE / covers_on / ats_fade; None = off). The cards already up stay as they posted. A card never says the same thing is luck for them and skill for us.

## Limits

S4 is ESPN's close with the open beside it from 2023; the paid morning look was not joined (the open is the early
number here and it is worse for the dog, not better). The rig's cache holds games through 12/4. The weight was not
replayed on the board - the -3 already keeps most of these dogs off it, so the replay would have a handful of posted
plays; the tracker's tag is the live check. The NBA cells are leads because they sit under the day's bar and the NBA
dog's second night already carries a built -1 at the 8 AM price. S1's fallback pool is the candidates, not the posted
plays (11) - a size read on 115 dogs with a held-out half that disagrees. About 400 cells were read: one clears a
bar that counts them all.
