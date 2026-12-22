# 12/22 daily studies

The owner's daily routine - the board check, yesterday's picks, the lead tracker and the day's NEW reads - run under
the standing bar (a new weight only if it survives counted against EVERYTHING read today, plus both halves and the
five checks). The Monday sizing + edges review ran yesterday and owns every SIZE question - none was studied or wired
here.

**In one line:** **NO NEW WEIGHT, NO LEAD. THE FIRST BOARD UNDER THE 12/21 SIZES BEHAVED (the 1u stack play, the cap of
6; the ½u fallback hockey Dog did not come up). TWO CARD BUGS FIXED AT THE ROOT (words only): the Northeastern card
had ONE fact line because a weight that moved the pick had no line; the Norfolk St card sold a second half run up on
two non-D1 tune-ups. THE DUCKS DID NOT POST - THE PRICE (+102 -> -102 at 13:40 UTC), and the day's first read says
that cost nothing.** The board is seven plays, every one inside its sizing and price rule. Yesterday went **3-1,
-0.68u**. **No posted pick, price or size changed. No standing rule changed.**

Tests (three, in `sports_test.py`):
`test_daily_1222_board_check_the_three_point_luck_weight_says_its_line_on_the_games_it_read`,
`test_daily_1222_board_check_the_close_of_games_reads_division_i_games_only`,
`test_daily_1222_the_dog_starts_at_plus_100_and_the_pick_em_side_is_no_play`.

## 1. The board check (12/22)

104 games on the Pacific day; `slate_check.json`: 104 games / 87 looked at / no problems. `board.py` ->
`board_out.txt`; `shown.py` -> `shown_out.txt` (each card as the page shows it); `team_games.py` ->
`team_games_out.txt` (every posted team's games - the card numbers checked by hand); `stack_parts.py` ->
`stack_parts_out.txt` (the stack play's pool at the 8 AM board, each weight); `ducks.py` -> `ducks_out.txt`.

**What posted (seven at 16:00 UTC):**

| pick | size | check |
|---|---|---|
| Portland +104 at Long Beach St - the college hoops dog slot, a dog read of 4 (the glass: +2.1 a game to their -6.3) | 1u | the 12/17 slot size; no own-read rule on the slot; Action Network +104 |
| Buffalo +6.5 (-109) at Rhode Island - the spread stack **+0.08 on THREE weights** (across the hot-ATS side, across a team lucky from three, their top scorer sat their last game) | **1u** | **the 12/21 size, stamped `stack_1u`** (`stack_play` n = 3). Jonah Hinton (15.6 a game) did sit Rhode Island's last game, a D1 game (at Northeastern, 12/19) - true off the player boxes. Action Network +6.5 (-110) |
| Miami OH -4.5 (-102) vs Wright St - stack +0.05 on two | ½u | the preview had -3.5; the line moved a point before the post |
| Louisiana +27.5 (-112) at LSU - stack +0.05 on two | ½u | Action Network +27.5 (-114) |
| Northeastern +16.5 (-105) at California - stack +0.05 on two | ½u | the card: Bug 1 |
| Norfolk St +6.5 (-105) at Drexel - stack +0.05 on two (the tune-up, the hot-ATS side) | ½u | the card: Bug 2 |
| ETSU -1.5 (-108) vs Furman - stack +0.05 on two | ½u | no second source lists the game - flagged loud ("single-sourced"), never a hold |

One pick a game, nothing past -150 / +350, no lean, every pick with units.

**The three 12/21 sizes on their first board:**

1. **🏀 The 1u stack play (3+ weights) - LIVE AND RIGHT.** Buffalo is the only posted side with three weights; it
   carries `stack_1u`, the pick check and the run log say 1u, the other five say 0.5u. The one other three-weight side
   in the pool (Clemson -14.5, +0.08) did not post - the injury hold (three men out), as built.
2. **🏀 The cap of 6 - LIVE AND IT BOUND.** The pool held 11 sides at +0.05 or more (`stack_parts_out.txt`). In the
   stack's own order: Buffalo, (Clemson - held), Miami OH, Louisiana, Northeastern, Norfolk St, ETSU = six posted;
   Brown +5.5, Liberty -25.5, Hawai'i -22.5 and Missouri -29.5 (held) stayed off. Under the old cap of 3 the board
   would have been Buffalo, Miami OH, Louisiana.
3. **🏒 The fallback hockey Dog at ½u - DID NOT COME UP.** No hockey Dog posted (below). Still unseen live.

**⭐ None today - by the rules.** Portland's read (45.6%) is under what +104 needs, so it can't carry the ⭐; a
spread never carries it. The weekly's note (a 1u stack play counts as a bigger play for "the ⭐ is never the smaller
bet") was not tested - no ⭐ candidate at all.

**No NBA play.** The NBA floor: Pistons +103 at a dog score of -3.91 (the floor needs 0), Mavericks +125 waiting on
Curry / Green (key men, either side). The floor stays **6-12 at 18 of 20**.

### The Ducks (+102 2u in the 13:38 UTC preview) did not post - the price, and it is no 💎 hole

The tape (`line_history`): Ducks +102 / Golden Knights -122 from 12/21 19:24 UTC, **-102 / -118 from 13:40 UTC** -
two minutes after the preview. Re-built at both prices (`ducks_out.txt`): the row is the same either way - the Ducks
last played 50.5 hours before, the Golden Knights 23.5 (inside the 29-hour clock), dog score 12.04, the read 54.7%.

* **At +102 it was the 💎 MAX PLAY** (`max_play_leg` True: a hockey dog, rested against a back-to-back, score 8+,
  not a day game yesterday) - 2u, the Dog of the Day, the ⭐. The preview's "2u hockey Dog" was that; the label would
  have shown at the post.
* **At -102 it is nothing:** not a Dog (a Dog is plus money - `DOG_MIN` 100), not a Lock (54.7% is under 56%, and no
  Lock at -119..-101), not a value play (a favorite's price needs the Lock's 56% - `leg_tier` "lean"; leans are off).

Two cents of price took a 2u max play to no play. That reads like a hole, so it was the day's first study (S1) - and
it is not one: the rested hockey side priced -119..-101 against a team on a back-to-back **won 81 of 193 where the
close expected 96.6**. Nothing was missed, **no gate moves**. Pinned in a test so the Dog's floor only ever moves on
purpose.

### Bug 1 - 👌 A WEIGHT THAT MOVED THE PICK HAD NO LINE: THE "LUCKY FROM THREE" WEIGHT SAYS ITS COUNT ON THE GAMES IT READ (words only)

`sports_card_sell.NET_ALL` / `net_all_line` / `NET_ALL_SAID`, in `sell_facts`; `numbers_wrong(all_t=)`;
`sports_card_check.sell_numbers`. `card_rebuild.py Northeastern` -> `card_rebuild_northeastern_out.txt`.

The Northeastern +16.5 card posted with ONE fact line (their top scorer) and the audit said both SHORT and NO WHY.
Not honest-short - a pool miss. The stack stood on two weights:

* across the hot-ATS side (+0.03): California beat its spreads by 3.3 more a game - but on **7 covers in 12** (58%),
  under the 60% the count line asks ("beat the spread in 8 of 11 ... nobody keeps that up") - no line, correctly;
* across a team lucky from three (+0.02): the WEIGHT reads every boxed game on purpose (the 11/23 daily) -
  California **120 for 327 (36.7%) against 102 for 326 (31.3%), a net of 5.4 points**. The CARD reads Division I
  games only: without the Adams St game it is 109 for 304 against 89 for 288 - **4.96**, a hair under the 5 the 12/12
  NET line asks. So the weight fired and the card could not say it.

The fix: when no D1 three-point line was written and the leg carries the weight (`opp_tp_net` 5+ points), the same
two counts are said **on the games the weight read, and the line says so**: "👌 California are 120 for 327 from three
in all 13 games this year (37%) while the teams across from 'em are 102 for 326 (31%). A gap like that from deep
closes up." Only when the team has a non-D1 game on file (else the D1 lines already read the same games) and the
every-game net is 5+. Reason-backed (it leads the card - the line under the pick). Every render re-derives it off
EVERY game of theirs (a wrong count, or a game count the files don't hold, cuts it).

The card after (breakdown VERSION 100 - an unstarted card is written again, the pick never): the 👌 line under the
pick, the first-half line (179-163 over the last five, all D1 - true) and the scorer. Three lines, and now honest:
the files hold nothing more for a 5-8 team getting 16.5 (no best win over California's level, no cover run - they
missed their last number, no glass, no matchup edge that clears a bar).

### Bug 2 - ⏱️ THE CLOSE OF GAMES READS DIVISION I GAMES ONLY (words only)

`sports_breakdown_v24` - the close-of-games pool (section 3). `card_rebuild.py "Norfolk St"` ->
`card_rebuild_norfolk_st_out.txt`.

The Norfolk St +6.5 card: "⏱️ The second half, last 5 games: 235 points for Norfolk St, 198 against." True on every
game - and **115 of the 235 came in two non-D1 tune-ups** (Apprentice 52-27, VA Lynchburg 63-34). On Division I games
the last five second halves are **178 to 221** - they get outscored late, there is no line. The 11/24 rule ("a
college hoops team's big nights and halves read Division I games only") reached the START of games and not the CLOSE:
the close pool called `late_score` / `early_score` on every game. Both now read `_form` (D1 games in college hoops,
every other league as it was). The card after: the ⏱️ line is gone; the other five lines stand.

### Everything else on the cards - checked, true

`team_games_out.txt`. Buffalo's 75-72 over Miami OH and 73 / 70 over the last three; Miami OH 9-2, 5-0 at home, 6 of
7 as the favorite (the two -102 games against a -118 side are not "the favorite" - right), 86-77 at James Madison,
85-54 over Ball State, Wright St's 85-78 loss at Temple and 82 / 82 over its last three D1 games; LSU 8 of 11
against the spread (73% - "nobody keeps that up" is allowed at 70%+), 96 for 255 from three; Louisiana's 75-69 over
Marshall and 157-142 first halves; Drexel's three wins by 5 or less (66-64 Maine, 74-69 UAlbany), 71 allowed / 67
scored, no cover in 5 of its last 8; ETSU 8-1 at home, 7 of 9 as the favorite, 7 of its last 10 D1 games, 76 / 69
over the last three, 189-156 first halves; Long Beach St 79 allowed / 71 scored, the 78-54 loss at Illinois St;
Portland's 77-74 at Colorado. The pre-post card check took three head-to-head "history" lines off (Portland, Miami
OH, ETSU - the rule).

## 2. Yesterday's picks (12/21): 3-1, -0.68u

`yday.py` -> `yday_out.txt`.

| pick | result | the read | how it was decided | the close |
|---|---|---|---|---|
| ⭐ Knicks +105 2u (the NBA Dog of the Day; the ⭐ made the ½u Dog 2u) | **lost 100-107** | dog score 6.16 (gate 4), the Cavaliers on a back-to-back, the read 52.9% | the Cavaliers led 31-22 after one, 53-47 at the half and 75-66 after three; Brunson, McBride, Shamet, Diawara and Clarkson all sat | +114 - the close was 2.1 points BETTER (the money went against the Knicks as the outs piled up; +102 at 17:57 UTC, +114 at the tip) |
| Jax State +15.5 (-118) ½u (stack +0.08 on five weights) | **won 80-79 outright** | Wichita St's top scorer sat their last, the tune-up, the hot-ATS side | down 34-30 at the half, 49-46 after it | +15.5 (-118) - the same |
| West Georgia +6.5 (-114) ½u (stack +0.07 on three) | **won 98-92 outright** | the tune-up, the hot-ATS side, the glass | down 52-35 at the half, **63-40 in the second** | +6.5 (-108) - the same number, the close had the better juice |
| North Florida +32.5 (-110) ½u (stack +0.05 on two) | **won (73-95, covered by 10.5)** | Texas A&M's top scorer (Haggerty) sat | 33-33 at the half | +31.5 - beat the close by a point |

**Why the day lost money on a 3-1:** one bet was four times the size of the others and it lost. The Knicks' 2u is
the ⭐ on an NBA Dog whose own size is ½u - the Monday review looked at exactly that raise yesterday and left it (10-4
in the replay, at the 5% line, "the thinnest 2u on the board", the owner's option). Now 0-1 live since. **No wrong
input:** the engine saw every man who was out at the post (in the NBA a man out is weighed, never a block; the price
already has him); the one thing that changed after the post was Clarkson, and the card said so (🔄). The card's "the
better team is on our side" was yesterday's fix.

**Audit flags:** none ("flags": []). Two card-check catches, both words (North Florida's "Easy money" on a ½u; the
Knicks' 💪 line). **Beat the close:** 1 of 4 better, 2 the same, 1 worse (the Knicks).

**The spread stack live: 23-18 (56.1%)** as plays, was 20-18. All three of the day's were ½u - the last day before
the 1u / cap-of-6 rules.

## 3. The lead tracker

`lead_tracker.py` -> `lead_tracker_out.txt`; `lt_crossed.py 2026-12-21` -> `lt_crossed_out.txt`; `lt_judges.sh` ->
`lt_judges_out.txt`.

**Nothing reached a stated judge today.** Crossed a round mark since yesterday, none of them its judge size: the
stack pool as a tag 35-24 at 59 (judge 100); "college hoops spread side the card's threes edge would sell (fade)"
28-27 at 55 (judge 100: under 47% = the stack's replay; 51%+ = dropped - on course to be dropped); the league game
before New Year - the home spread side 22-21 at 43 (judge 60), the road dog 12-23, -14.9% at 35 (judge 40: +10% = the
five checks - running the wrong way); the weak building - the visitor getting points 20-10 at 30 (the rank weight's
judge, at 100), the home side laying them 10-21; "college hoops dog on a 5+ game skid (fade)" 5-26 at 31 (judge 50 -
the built weight is being proved right); "NBA dog vs a team that shuts the paint (fade)" 8-22 at 30 (judge 60);
"NBA / NHL dog, the market faded its last 3 games (fade)" 35-65, -4.1% at 100 (no stated judge at 100; the NBA half
is the built -2). The ten built weights past their 50 (`lt_judges_out.txt`): no verdict changed.
**The NBA floor 6-12 at 18 of 20** (no floor play today - at 20 it is off under 35% won: 6-14 = off, 7-13 or better
stays). The NBA dog whose top-3 minutes man sat its last game (the built -1's judge, at 60): 11-27, -11.3% at 38.

## 4. The day's reads (two, about 110 cells - the well is dry, so both came off today's board)

### S1 - 🏒 THE BACK-TO-BACK SPOT A NOTCH UNDER EVEN MONEY: DEAD, AND THE DUCKS COST NOTHING (`s1_pickem.py`)

`s1_pickem_nhl_out.txt`, `s1_pickem_nba_out.txt`. THE QUESTION (never asked of the price): the rested side against a
team inside the 29-hour clock when the book prices it -119..-101 - the band where the Dog (plus money), the Lock
(never at -119..-101) and the value play (56%+) all say no. Is a max-play spot being dropped for two cents?

Our own game files, regular season, 2018-19 -> today; ESPN's close at its own juice and, apart, ESPN's open (banded
and graded at the open); rested = 36+ hours since the last game; train 2018-22 / held 2023-26; a random same-size
draw of the band as the placebo. Four price bands x the spot / the control / the mirror x two prices x two leagues.

**Hockey, at the close:**

| the rested side against a back-to-back, priced | won | the close expected | ROI |
|---|---|---|---|
| a dog +100..+150 (the Dog's 2u band) | 176 of 381 | 165.9 (z +1.0) | +2.7% (the band without the spot -4.6%; the built +3 - "small and real") |
| **-119..-101, the book's less-favored side (today's Ducks)** | **30 of 80** | **39.1 (z -2.0)** | **-26.8%** (train 15 of 50, held 15 of 30) |
| **-119..-101, the book's favored / level side** | **51 of 113** | **57.5 (z -1.2)** | **-15.5%** (both halves down) |
| a small favorite -150..-120 | 222 of 362 | 199.1 (z +2.4) | +6.9% (both halves; the open +10.3% on 173) - known: the 10/29 "only edge", the 12/18 lead |

The whole -119..-101 band on the spot: **81 of 193 against 96.6 (z -2.2)**; at the open 43 of 99 against 49.6. The
spot pays on both sides of the pick'em band and not inside it - 193 games, so that is "no edge here", not a fade.
**NO GATE MOVES: the Dog starts at +100, nothing is added at -119..-101.**

Read on the way and dead: the MIRROR in the same band (a side on its second night the book still favors at
-119..-101 against a rested team) 63 of 92 against 46.7 (z +3.4) - all of it 2018-22 (46 of 59); 2023-26 is 17 of 33
against 16.7. One of ~110 cells with a flat clean half - nothing.

**NBA:** nothing in any band - the rested side at -119..-101: the less-favored side 26 of 56 against 27.4, the
favored side 37 of 68 against 34.7; the small favorite 110 of 214 against 117.2 (the 10/30 finding again: the books
over-move for rest).

### S2 - 🎟️ THE HOT-ATS WEIGHT BY HOW THE GAP WAS MADE: DEAD - THE AVERAGE IS THE BET, THE COUNT ADDS NOTHING (`s2_ats_how.py`)

`s2_ats_how_out.txt`. THE QUESTION (Northeastern again): the stack's biggest weight reads an AVERAGE - the other side
beat its spreads by 3+ more a game. California got there on 7 covers in 12 with three blowout covers. Does the fade
hold when the hot side covered UNDER 60% of its games (a few big covers) as it does on a run of covers (60%+)? If
not, the weight should read the count.

The 12/17 rows (the stack play's own replay: every college hoops spread side today's code would have seen, 2021-22
-> 12/16/2026, the closing number at its own juice; nothing re-built); the hot side's covers counted off the game
files before the tip. A = 2021-22 .. 2024-25, B = 2025-26 + this season.

| the stack play pool (+0.05 or more) with the hot-ATS weight for it | covered | A | B | a random draw of the pool as good |
|---|---|---|---|---|
| all | 565-426 (57.0%), +8.9% | | | |
| the hot side covered under 60% (a few big covers) | 264-204 (56.4%), +7.7% | 57.6% | 51-47 (52.0%) | 1,378 of 2,000 |
| the hot side covered 60%+ (a run of covers) | 301-222 (57.6%), +10.0% | 57.2% | 63-44 (58.9%) | 768 of 2,000 |

By finer bands (under 50% 58-47, 50-59% 206-157, 60-69% 212-153, 70%+ 89-69) nothing separates; on every spread
side across a hot-ATS team (4,528, the weight alone) the order even runs the other way (under 60% 52.9%, 60%+ 50.7%).
**The weight stays on the average.** A watch, nothing more: the two-weight plays with the hot side under 60% are
43-43 in the clean half (86 plays).

**Not run (checked first):** the three-point NET on D1 games only (11/23 - settled, "not re-studied"); the stack by
the number / the month / the cap / how many weights (12/17, 12/20, the weekly); the rested hockey favorite (10/29,
12/18); the back-to-back by where / by the clock / by who sat / by who plays (11/29, 12/15, 12/18, 12/21); the last
game before the Christmas break (12/1 - a lead on file, waiting on a longer schedule). **Two reads, not ten.**

## 5. What got wired

* **Nothing on the board.** No weight, no gate, no size, no lead tag.
* **Bug 1** - `sports_card_sell.NET_ALL` / `net_all_line` / `NET_ALL_SAID`, `numbers_wrong(all_t=)`,
  `sports_card_check.sell_numbers` passes the full season. Words only.
* **Bug 2** - `sports_breakdown_v24` section 3 reads `_form`. Words only.
* `sports_breakdown.VERSION` 99 -> 100 (unstarted posted cards are written again - the pick, price and units never).
* Three tests (above).

## 6. For the owner

* **Nothing needs a call today.**
* **The Ducks**: they were lined up as the 2u 💎 max play at +102; the book moved them to -102 two hours before the
  board and the engine passed. The same spot at that price is a loser since 2018 (81 of 193 where the price
  expected 97) - passing was right, and nothing was loosened to catch it.
* **Still open from the Monday review (his option, not re-asked):** the ⭐'s 2u on the NBA Dog - it lost last night
  (Knicks +105 2u), 0-1 since the review left it.
* **Not seen live yet:** the ½u fallback hockey Dog (no hockey Dog today).

## The CLAUDE.md bullet (NOT added - paste above "ONLY PRODUCTIVE STUDIES")

- 👌 A WEIGHT'S CARD LINE COUNTS THE GAMES THE WEIGHT READ, AND ⏱️ THE CLOSE OF GAMES IS D1 TOO (12/22 daily studies - the board check; results/studies/daily_1222/README.md; tests test_daily_1222_* (three); breakdown VERSION 100): (1) the Northeastern +16.5 card posted with ONE fact line and no line that said why - its stack stood on "across the hot-ATS side" (California 7 of 12 against the spread, under the 60% the count line asks) and "across a team lucky from three", a weight that reads EVERY boxed game on purpose (120 for 327 against 102 for 326, a net of 5.4) while the card reads Division I games only (4.96 without the Adams St game - a hair under the 5 the NET line asks). When no D1 three-point line was written and the leg carries the weight, the same two counts are said on the games the weight read and the line says so ("in all 13 games this year") - sports_card_sell.NET_ALL / net_all_line, re-derived on every render off every game (numbers_wrong all_t). (2) The Norfolk St +6.5 card said "The second half, last 5 games: 235 points for Norfolk St, 198 against" - 115 of the 235 in two non-D1 tune-ups; on D1 games 178 to 221: the 11/24 halves rule reached the start of games and not the close - the close pool reads sports_breakdown_v24._form now. (3) 🏒 THE DOG STARTS AT +100 AND THE PICK'EM SIDE IS NO PLAY (S1): the Ducks were the 💎 max-play spot at +102 and went to -102 before the 8 AM board - no Dog, no Lock (never at -119..-101), no value play; the rested hockey side at -119..-101 against a team on a back-to-back won 81 of 193 where the close expected 96.6 (the less-favored side 30 of 80 against 39.1) - nothing is added in that band and no gate is loosened for it; not re-studied. (4) The hot-ATS weight reads the AVERAGE on purpose (S2: the stack pool with the hot side covering under 60% of its games 264-204, 60%+ 301-222 - one bet); not re-studied.
