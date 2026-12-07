# 12/7 daily studies

The owner's daily routine - the board check, yesterday's picks, the lead tracker and the day's NEW studies - run
under the bar the 12/6 skeptic's audit asks for (`results/studies/skeptic_1206/README.md`): a new weight only if it
survives counted against EVERYTHING read today, plus both halves and the five checks. (The weekly sizing + edges
review ran separately today - no sizing work here.)

**In one line:** **NO NEW WEIGHT, NO NEW LEAD.** The board's four plays are inside every sizing and price rule and
the posted Cowboys card no longer says the Seahawks are without their quarterback. The check found **two more
readers of the same fill-in bug** (fixed, with a test) and **one card line that knocked our own side** ("Blue
Jackets (12-15) won 3 in a row" - fixed at the pool, with a test). Yesterday went **3-3, -1.28u** (the board 2-3,
-2.19u; the early box 1-0, +0.91u) - Fairfield +230 2u lost by 7 without its top scorer and three more men, the
suspensions the 12/6 hold now catches. The tracker: no built weight at its judge. Four studies (260 cells; the
family bar is |z| 3.73, the best bettable cell is 2.5): the regular quarterback's return is priced, and two more
of the facts our cards sell a pick with - the record as the favorite / the underdog, big nights on the scoreboard -
say **nothing against the price**. **No posted pick, price or size changed. No standing rule changed.**

Prices: ESPN's close at its own juice, regular season, what a team did before tonight (no look-ahead; who starts at
quarterback is known by the close - the price S1 / S2 use), 2018-26 (train 2018-21 / held 2022-26), every cell fixed
before the run. Sides are read as WINS AGAINST THE NO-VIG PRICE with a PRICE-MATCHED placebo (2,000 random sets, the
same count out of each 25-cent price bin) wherever a cell clears |z| 2, and ESPN's open as the second price. College
hoops is D1-vs-D1. **Nothing pulled, no paid call** (the paid football history was not needed: S1 / S2 are a
game-day fact, so the close is their honest price). **260 cells were cut (S1 36, S2 47, S3 78, S4 99) - about 12
clear |z| 2 by luck. Counted against all of them a cell needs |z| 3.73.** (`family_out.txt`.)

**Not re-run (checked first with `seen.py`):** everything in the 12/6 and earlier lists. Dropped today because
answered before: the backup's 2nd start (10/8), facing a known backup (10/18), the fresh quarterback change (10/30),
the college change (10/14, 11/7), the two-quarterback game (11/26) - they are printed in S1 / S2 only as the CONTROL
beside the return; the 🥊 / 🚪 / 🧹 / 🧳 / 🏆 card facts (12/3), the 🧭 schedule lines (12/4), the case edges (12/6),
the record against winning teams (11/24), close games, ATS form, the third period / the 4th quarter (11/20), the
first time as a dog / a favorite, bowls (11/29), the NBA Cup, matinees, homestands and trips, the interim coach.
**Could not be run:** suspensions against the price (the news file only goes back to October), rank changes (the
game files carry no poll rank), the stack play's replay with the building flag (the 11/16 rows are not on this
machine).

## 1. The board check (12/7)

| pick | size | check |
|---|---|---|
| ⭐ Cowboys +225 at the Seahawks, Monday night (the NFL Dog of the Day: dog score 10.5 against the gate of 8; "better QB play lately", the Seahawks four regulars short to our one) | ½u | an NFL Dog past +150 is ½u; the read 32.4% against the 30.8% the price needs, so it can carry the ⭐ at its own size (every play on the board is ½u - the ⭐ is not the smaller bet); Dak Prescott / Sam Darnold both called by the depth chart + the box; Action Network +225 |
| Blue Jackets +124 at the Lightning (the daily floor: dog score 0.47; the line had come 8 points their way from the open; Kucherov and Cirelli were ruled out after the post - the card says so) | ½u | a floor play needs a named reason and a score of 0+ - both there; Action Network +119 |
| Pelicans +130 vs the Warriors (the 🏀 NBA floor: dog score 1.55; Curry, Butler, Porzingis, Moody out) | ½u | an NBA ½u dog inside +100..+199; posted 8:07 AM, before the first NBA tip; the Pelicans are 7-16 (.304 - not the cold dog's .300); Action Network +128 |
| Avalanche -148 at the Islanders (a value play: "the stronger team" + the line) | ½u | Lock-grade on a thin edge = never the Lock (the 10/28 rule), it rides at ½u; hockey's weighed read 62.3% against 59.7% needed - 2.6 points, over the 1-point floor; inside -150; posted 62 minutes before the puck; Action Network -147 |

One pick a game, nothing past -150 / +350, units on every pick, no puck line. `slate_check.json`: 29 games / 23
looked at / no problems; `pick_check.json`: four passes (one card line rewritten on the Avalanche card - "said twice",
the rule working); `card_audit.json`: 4 cards, 36 lines, nothing false / outdated / senseless; `health.json`: no
problems. No early play is open (the Navy @ Air Force over graded yesterday). (The task sheet expected Cowboys +236
and Blue Jackets +130; the file on main holds +225 and +124, plus the Pelicans and the Avalanche added after 8 AM -
nothing was changed here.)

Every card line was read against the game files (`card_facts.py`): the Cowboys 31 a game to the Seahawks' 22, the
20-17 loss to the 49ers, the Bears' 34-17, the 3 more days off; the Lightning's two 6-2 home losses, the Hurricanes
as the common opponent, the Blue Jackets' three straight on the road; the Warriors 2-8 on the road and outscored
111-103 over their last 3, the Jazz as the common opponent; the Avalanche's seven straight, the Islanders 6-9 at home
and their two one-goal wins over the Flyers - all true.

**THE QUARTERBACK (`qb_paths.py`).** The posted Cowboys card says "🎯 Dak Prescott has 11 TDs, 2 picks and 959 yards
in his last 3 games. Sam Darnold has 5 TDs, 4 picks and 656 yards in his last 3 games" (Darnold's three: 211 + 188 +
257 = 656 - right) and carries no "without QB" line or reason. The key-player edge the "better QB play lately" reason
stands on reads Prescott against **Darnold** (1.47 the Cowboys' way; `qb_calls.json`: 'chart + last start'). So the
morning's two fixes hold. Every other reader of "who is the quarterback" was then walked:

| reader | what it read for the Seahawks | verdict |
|---|---|---|
| `sports_players.qb_for` (the card's 🎯 line, `key_edges`, the stale-QB-line check) | Darnold - the chart's call | right |
| `sports_players._starter_of` (is the man on the out list the STARTING QB) | Darnold only (the morning's fix) | right |
| `sports_absences.penalty` (the absence weight) | Darnold (the morning's fix) | right |
| **`sports_absences.key_players`** (the card check's `man_weight` - "the quarterback" weighs 4) | **Drew Lock** - 45 passes in the last 3 boxes to Darnold's 27 | **FIXED** |
| **`sports_absences.regulars`** (who counts in the banged-up count, who matters on a card) | **Lock a regular, Darnold not** | **FIXED** |
| `sports_qb.role` (the injury report's KEY tag) | Lock = backup (2 of the last 5), Darnold = starter | right |
| `sports_absences.qb_changed` (the early box's "QB changed in its last 2" hold, the paused gap play) | changed - Lock, Lock, Darnold | right as built: it asks whether the job is settled, not who has it |
| `sports_early` key men (the ⚠️ alert) | the QB through `_starter_of`; the back and catchers from the boxes | right |

**THE FIX (`sports_absences.QB_CHART_REG_FROM` "2026-12-08", None = off; `chart_qb`).** For a game starting on / after
that date `key_players` and `regulars` read the engine's own chart-confirmed call for that game (`qb_calls.json`, how
'chart ...') as the quarterback; no confirmed call, a call for another team or another game = the box scores as
before. Nothing on today's board moves: Lock is not on the Seahawks' report, so the "4 regulars out to 1" count is
the same four men either way. What it stops: an out fill-in weighing 4 on a card as "the quarterback" and counting as
a regular out, while the real starter out would have weighed nothing. Test
`test_daily_1207_board_check_the_chart_confirmed_qb_is_the_quarterback_for_every_reader_of_the_box_scores`.
**Said, not changed:** when the chart-confirmed starter is himself ruled out, the call goes to "unknown" and the
absence weight falls back to the most-passes man - the board then goes by the market for the game (the "starting QB
out" rule, which reads the season's regular), so no read stands on it; a proper "who would have started" for the -8
is a next step, not a bug on a card.

**THE CARD LINE (`sports_breakdown_v24.HOT_REC_WIN`, `hot_rec`, `hot_lines`; breakdown VERSION 93).** The Blue Jackets
card: "🔥 Blue Jackets (12-15) won 3 in a row and they ain't done." - against a 17-11 Lightning team. The 11/18 rule
("our losing record is no body line") never reached the heater line, which carried our record whatever it was, in
the body pool and in the pool for the line under the pick. The streak is the fact; from here the 🔥 line says the
record only when it is a winning one. Words only; the version bump rewrites the open cards. Test
`test_daily_1207_board_check_a_losing_record_never_rides_on_the_heater_line`.

## 2. Yesterday's picks (12/6): 3-3, -1.28u

| pick | result | the close | why |
|---|---|---|---|
| Panthers +263 ½u (NFL Dog) | LOST 30-17 at the Vikings | +239 - we had 2.0 points the better of it | down 20-0 at the half, 14 of the 17 came in the fourth quarter. A long dog at its price; the "better QB play" read did not show up |
| Ducks -148 ½u | WON 4-3 vs the Jets | -155 (1.1 better) | down 3-1 after two, three goals in the third - against a team on a back-to-back, the reason on the card |
| Fairfield +230 2u (the hoops dog slot, read 6) | LOST 67-60 at Merrimack | +210 (2.0 better) | **played without its top scorer Declan Wucherpfennig (16.8 a game, 33 minutes) and three more rotation men** (Edelen, Brown, Munkadi) - the brawl's suspensions (`fairfield.py`). Down 36-22 at the half, won the second half 38-31. The 12/6 hold (a suspension in the news since the last game = unknown = no pick) would have kept this one off the board |
| Tulsa -11.5 ½u (the stack) | WON 75-50 at Missouri St | -11.5 (the same) | covered by 13.5 |
| SE Missouri +22.5 ½u (the stack) | LOST 98-73 at Saint Louis | +22.5 (the same) | missed by 2.5: down 7 at the half, lost the second half 50-32 |
| ⛰️ Navy @ Air Force over 148.5 1u | WON 88-74 (162) | 151.5 - 3 points better | 16 threes and 42 free throws; the altitude over is 8-11, -3.8u live |

Beat the close on 4 of 6, 2 on the same number, none worse. No data bug in a graded pick; the one process miss
(Fairfield) was found and fixed on 12/6.

## 3. The lead tracker

No built weight reached a stated judge today (`lt_crossed.py 2026-12-06`). Tags that crossed a round number with no
rule that moves anything: "NBA dog, 10/21 dog score -4 or less (fade)" 17-43, -16.6% at its 60 (the study's way);
"football dog, the money left it 2+" 27-48, -3.5% at 75 (at its price). **Next to read:** the tune-up spread side
(the 11/20 weight) is 59-38 at 97 - three from its judge at 100 ("under 50% covered = the weight comes off"; it will
stay). The judged-small tags: the spread stack play 11-6, the paint dog 7-5, the dog facing a paint team 4-10, the
deep team's two sides 7-7 / 6-7.

## 4. The studies

### S1 / S2 - THE REGULAR QUARTERBACK'S FIRST GAME BACK: DEAD (priced)

Today's bug was the week a regular came back from a fill-in stretch. REGULAR = the man with the most starts this
season before tonight, 3+ of them (the QB file's top passer, one a team-game). The return is the one state the
earlier quarterback work never cut.

| | the NFL | college football |
|---|---|---|
| the team in his FIRST GAME BACK, as a dog +100..+350 | 15 of 46 against 16.0 expected | 41 of 108 against 36.9 (z +0.8) |
| ... as a small favorite | 14 games | 24 of 47 against 24.9 |
| ... against the spread | 49 of 97 | 171 of 336 (50.9%) |
| the team in his SECOND game back, against the spread | 52 of 90 (train -6.6% / held +27.6% - flips) | 183 of 336 (54.5%, z +1.6; train +8.1% / held +1.2%) |
| the dog FACING his first game back | 15 of 36 against 13.3 | 34 of 83 against 29.8 |

By how long he was out (one game / 2+) and home / road: nothing past |z| 1.8 on 23 games. **The books have the
return.** The control beside it (the first game WITHOUT the regular: college ATS 346 of 832, the dog 76 of 306
against 103.7) is the 10/14 look-ahead, not a find - who throws the most passes tonight is partly decided by the game
itself (a starter hurt or benched in a loss); the pregame-known version was read on 10/30 and 11/7 and is priced.

### S3 - THE RECORD AS THE FAVORITE / AS THE UNDERDOG THIS SEASON (the card's 🐶 / 🏦 / 💸 lines): THEY SELL NOTHING

The card's own rules (`sports_breakdown_v24.deep_facts`, 4+ games in the role): 🐶 we won as many as we lost as the
dog; 🏦 we won twice as many as we lost as the favorite; 💸 the favorite across lost 45%+ of its games as the
favorite; 💸 the dog across lost twice as many as it won.

| the line, in the band it is said on | NBA | hockey | college hoops | the NFL | college football |
|---|---|---|---|---|---|
| 🐶 ours as the dog (dog +100..+350) | 321 of 832 / 310.0 | 673 of 1,633 / 684.4 | 588 of 1,652 / 598.0 | 73 of 220 / 79.1 | 58 of 165 / 58.5 |
| 💸 "a favorite that loses" across (dog) | 380 of 998 / 369.8 | 867 of 2,184 / 885.5 | 478 of 1,349 / 495.7 | 72 of 187 / 68.4 | 27 of 80 / 29.0 |
| 🏦 ours as the favorite (small fav -150..-101) | 638 of 1,195 / 636.5 | 733 of 1,393 / 738.8 | 1,800 of 3,347 / 1,787.8 | 77 of 127 / 67.9 | 157 of 293 / 156.0 |
| 💸 "a dog that loses" across (small fav) | 558 of 1,072 / 571.9 | 649 of 1,226 / 650.5 | 1,827 of 3,443 / 1,833.8 | 78 of 141 / 76.0 | 122 of 230 / 121.4 |

(won / the wins the no-vig close expected.) Every cell is inside one standard error of its price except the NFL 🏦
(z +1.6 on 127, train -2.1% / held +16.6% - flips). Against the spread the same: 49-51% everywhere. The mirrors
(a dog that has not won as a dog in 4+ tries: hockey 21 of 83 against 31.8, z -2.5, placebo 12 of 2,000; the NFL the
other way, 32 of 74 against 24.8) are under the family bar and point opposite ways in two leagues - nothing. **The
lines stay card facts - true, and never a reason; no weight, no tag.**

### S4 - BIG NIGHTS ON THE SCOREBOARD LATELY (the card's 💣 line): IT SELLS NOTHING

The league's big number (120 / 4 goals / 80 / 28 / 31) in 3+ of our last 5 this season, D1 games in college hoops.

| | NBA | hockey | college hoops | the NFL | college football |
|---|---|---|---|---|---|
| 💣 ours, as a dog | 412 of 1,099 / 406.8 | 727 of 1,855 / 755.6 | 767 of 2,197 / 797.9 | 54 of 143 / 53.0 | 251 of 688 / 247.1 |
| 💣 ours, as a small favorite | 264 of 512 / 273.4 | 935 of 1,763 / 933.0 | 537 of 1,028 / 548.3 | 44 of 79 / 42.5 | 155 of 298 / 158.2 |
| 💣 ours, against the spread | 49.1% of 3,555 | - | **48.7% of 8,611 (z -2.5; -7.0% against the base -4.5%)** | 51.5% of 672 | 50.1% of 2,882 |

The side the 💣 line would sell is at its price or a hair under it - in college hoops it fails its number a little
(the scoring side is the public side), the same direction as the 12/6 "threes" finding and well under the family
bar. The total: with BOTH NBA teams at 120+ in 3 of their last 5 the UNDER won 222 of 395 (56.2%, z +2.5; train
+14.0% / held +5.3%) - a **WATCH**, no tag (z 2.5 against a bar of 3.7; college hoops leans the same way, 52.8% on
1,009; hockey and football say nothing). **The 💣 line stays a card fact, never a reason.**

## 5. What was wired

**Nothing from the studies - no weight, no lead.** Off the board check, facts and words only:

- `sports_absences.QB_CHART_REG_FROM` / `chart_qb` - the chart-confirmed quarterback in `key_players` and `regulars`
  (games from 12/8; None = off).
- `sports_breakdown_v24.HOT_REC_WIN` / `hot_rec` / `hot_lines` - no losing record on the 🔥 heater line (False = the
  old words); breakdown VERSION 93.
- Two regression tests (`test_daily_1207_*`), above the `__main__` block.

## 6. The owner's calls (not wired)

- None new today. Still open: the altitude over's size (8-11, -3.8u at 1u; ½u would be -1.9u), the 🔍 hoops gap play
  (0-2, -3u - to its judge at 50, or 1u flat until then), the suspension hold's off switch (it would have kept
  yesterday's -2u Fairfield play off the board), hold an NBA second-night dog for its report (12/1), a college
  football spread play off a win that didn't cover (12/4), the skeptic's audit's eight options.

## 7. The CLAUDE.md bullet (NOT added - edits to the rulebook were left to the main session / the owner; paste above "ONLY PRODUCTIVE STUDIES")

- 🏈 THE CHART-CONFIRMED QUARTERBACK IS THE QUARTERBACK FOR EVERY READER, AND 🔥 A LOSING RECORD NEVER RIDES ON THE HEATER LINE (12/7 daily studies - no new weight, no new lead; results/studies/daily_1207/README.md; tests test_daily_1207_* (two) + the morning's test_board_1207_* (two)): (1) THE FILL-IN CLASS, ALL OF IT (the Cowboys +225 card, the Seahawks' Drew Lock - two fill-in starts in the last three - read as their quarterback the week Sam Darnold came back): when ESPN's depth chart confirms the starter (sports_qb.call 'chart ...', logged per game in qb_calls.json) that man is the quarterback for EVERY reader - "is the man on the out list the starting QB" (sports_players.CHART_OVER_REG_FROM), the absence weight (sports_absences.QB_CALL_KEY_FROM), and from the 12/8 games the box-score readers too: key_players (the card check's man_weight) and regulars (the banged-up count, who matters on a card) - sports_absences.QB_CHART_REG_FROM / chart_qb, None = off. "The man with the most passes in the last 3 box scores" is the quarterback only when no chart call is on file. A new reader of "who is the quarterback" asks the call first. qb_changed (the early box's hold) still reads the box scores on purpose - it asks whether the job is settled, not who has it. (2) THE HEATER LINE (the Blue Jackets +124 card: "🔥 Blue Jackets (12-15) won 3 in a row" against a 17-11 team): the 🔥 line, in the body and under the pick, says our record only when it is a WINNING one (sports_breakdown_v24.HOT_REC_WIN / hot_rec / hot_lines; breakdown VERSION 93) - the 11/18 "our losing record is no body line" rule, in the one pool it never reached. (3) STUDIED AND SETTLED, never re-run without new games: the regular quarterback's first / second game back (priced - NFL 49 of 97 against the spread, college 171 of 336); the card's 🐶 / 🏦 / 💸 "record as the favorite / the underdog" lines and the 💣 "big nights" line sell nothing against the price in any league - card facts, never raised to a reason. A WATCH, no tag: the NBA under with both teams at 120+ in 3 of their last 5 (222 of 395, z +2.5 against a family bar of 3.7).

## Files

`board.py` / `board_out.txt`, `card_facts.py` / `card_facts_out.txt`, `qb_paths.py` / `qb_paths_out.txt`,
`early_rows.py`, `fields.py` (the board check); `yday.py`, `yday_facts.py` / `yday_facts_out.txt`, `fairfield.py` /
`fairfield_out.txt` (yesterday); `lead_tracker.py`, `lt_small.py`, `lt_crossed.py`, `*_out.txt` (the tracker);
`s_today.py` (S1-S4), `s1_*` / `s2_*` / `s3_*` / `s4_*_out.txt`, `family_out.txt` (the studies); `core.py`,
`lib.py`, `h.py`, `sf.py`, `st.py`, `seen.py` (the shared machinery, copied from 12/6).
