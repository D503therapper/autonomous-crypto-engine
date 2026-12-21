# 12/21 daily studies

The owner's daily routine - the board check, yesterday's picks, the lead tracker and the day's NEW reads - run under
the standing bar (a new weight only if it survives counted against EVERYTHING read today, plus both halves and the
five checks). The Monday sizing + edges review runs apart and owns every SIZE question - none was studied or wired
here.

**In one line:** **NO NEW WEIGHT. TWO BUGS FIXED AT THE ROOT (none of them a pick): the ⭐ Knicks card said "the
better team is on our side" with their top scorer and four more men out; the close record called FAU +187 "beat the
close by 33.8 points" off the OTHER team's price on a game ESPN turned round. TWO TRACKER LEADS. ONE OPTION FOR THE
OWNER (a game ESPN turns round with the prices left in their slots).** The board is four plays, every one inside its
sizing and price rule. Yesterday went **1-7 and a push, -6.06u** (the board 1-6 and a push, -5.06u; the altitude over
lost its 1u). **No posted pick, price or size changed. No standing rule changed.**

Tests (three, in `sports_test.py`):
`test_daily_1221_board_check_the_better_team_is_never_said_while_our_men_who_matter_sit`,
`test_daily_1221_a_pick_on_a_relisted_game_takes_no_close_off_the_other_teams_slot`,
`test_daily_1221_the_back_to_back_spot_by_the_dogs_own_top_scorers_is_two_leads_and_moves_nothing`.

## 1. The board check (12/21)

82 games on the Pacific day; `slate_check.json`: 82 games / 60 looked at / no problems. `board.py` -> `board_out.txt`;
`shown.py` -> `shown_out.txt` (each card as the page shows it, after today's fix); `team_games.py` ->
`team_games_out.txt` (every posted team's games - the card numbers checked by hand).

**What posted (four at 16:00 UTC) - two changes from the 13:38 preview:**

| pick | size | check |
|---|---|---|
| ⭐ Knicks +105 at the Cavaliers - the NBA Dog of the Day (dog score 6.16 against the gate of 4; the Cavaliers played the Jazz last night, the Knicks last played 12/19) | **2u** | The Dog's own size is ½u (the own read 46.9% is under the 48.8% the price needs - "thin"); the 2u is the ⭐ on a Dog of the Day at +150 or shorter (the 12/1 rule; `best_2u`). The read its units ride on (52.9%) beats the price, the own read is not fighting it, Action Network +105. **Jalen Brunson (their top scorer, 25.4 a game, played all 28), Miles McBride, Landry Shamet, Mohamed Diawara were OUT at the post and Jordan Clarkson since** - the engine saw them (`absent: Jalen Brunson`); in the NBA a man out is weighed, never a block (10/28), and only the ratings' share of the read takes him (11/13: the price already has him) - 0.18 of a point here. As built. The size is the Monday review's question, not today's - see S2 for what the spot has done with the dog's top scorer sitting |
| Jax State +15.5 (-118) at Wichita St - the spread stack +0.08 on five weights | ½u | never worse than -127. No second source lists the game - flagged loud, never a hold. William Berg (17.7 a game over 10) sat Wichita St's last game, a D1 game (SC State, 12/19) - true off the player boxes |
| West Georgia +6.5 (-114) vs Queens - the stack +0.07 on three weights | ½u | Action Network +6.5 (-114) |
| North Florida +32.5 (-110) at Texas A&M - the stack +0.05 on two weights | ½u | Action Network +32.5 (-110). PJ Haggerty (20.1 a game over 10) sat Texas A&M's last game (Holy Cross, 12/18) and is listed out today |

One pick a game, nothing past -150 / +350, no lean, every pick with units, three stack plays (the cap). No NBA floor
play (the Knicks are the NBA unit play) - the floor stays **6-12 at 18 of 20**.

**The Canucks (the preview's +225 hockey Dog, dog score 6.0 - exactly the gate) did not post - the price.** The tape:
+225 at 02:29 UTC, **+235 from 14:16**; re-built now the dog score is 3.5 with no named reason and the own read is 0.04
of a point over the no-vig market (the fallback Dog needs 2). As built. With no hockey Dog the Knicks kept the Dog of
the Day spot (the preview had them as the ½u runner-up), and the ⭐'s 2u came with it.

**Jax State posted at +15.5 (-118)**, the preview's number was +16.5 (-115) - the line moved a point before the post.

**Every card number re-checked against the game files - all true** (`team_games_out.txt`): the Knicks 15-13 and the
Cavaliers 12-17 (the regular season from 10/20), the 121-102 on 11/25, both Pacers games, plus 3 / minus 2 a game, two
wins in four as the spread dog; Wichita St 7 of 11 against the spread, Queens 9 of 15, four of Queens' eight wins by 5
or less, 87 allowed / 82 scored; North Florida 9-5, 4-2 on the road, three straight wins and covers, 93-82 over the
last three. The schedule guard ran on the Queens scoreboard line and passed it (their schedule inside 50 rating points
of West Georgia's). The two short cards (Jax State and West Georgia, 5 fact lines each) are honest - the audit says so.
The pre-post card check took "Easy money" off the North Florida ½u card before it posted.

### Bug 1 - 💪 "THE BETTER TEAM IS ON OUR SIDE" IS NEVER SAID WHILE OUR MEN WHO MATTER SIT (words only)

`sports_card_check.BETTER_FIGHTS` / `BETTER_SAID`, in `fights()`.

The ⭐ Knicks card: "💪 Knicks (15-13) vs Cavaliers (12-17) — the better team is on our side." under a header that
says Brunson and Shamet are out. The whole-card rule (11/19, rule 5: nothing fights its own card - no "deep squad" /
"full strength" while our men who matter sit) caught only the depth words. "The better team / squad" is a claim about
the team that plays tonight: with our men who matter out (the same yardstick, `ours_w >= HURT_CLEAR` - here 4.0: the
top scorer 3 + a regular 1) the 💪 line comes off and the card refills from its spare facts (today: "💸 When the book
makes Cavaliers the favorite, they lost 9 of 17 this year." - true, 9 of 17). A plain record line with no claim
("Records say it: Knicks 15-13, Cavaliers 12-17.") stands; with nobody who matters out the line stands. The write-up's
last step (`whole_card`) and every render run the same rule, so it is fixed at the root and on today's page. The
season scoreboard line ("plus 3 a game") is a plain count and stays. The pick, price and units did not move.

## 2. Yesterday's picks (12/20): 1-7 and a push, -6.06u

`yday.py` -> `yday_out.txt`; `yday_box.py` -> `yday_box_out.txt`.

| pick | result | the read | how it was decided | the close |
|---|---|---|---|---|
| Steelers -144 ½u (the Lock) | **PUSH 13-13** | the weighed read 58.9% against 59.0% needed at the price; the stronger team, the Ravens the more banged-up side | a real tie: the line scores are 0-10-0-3-0 and 0-7-0-6-0 - five periods, a scoreless overtime. A tied moneyline is money back (0u) - graded right | -142 (ours 0.3 worse) |
| Cowboys +181 ½u (the NFL Dog) | lost 23-30 | dog score 8.61 (gate 8); 12.8 days' rest to 7 | up 13-7 at the half, the Rams won the third quarter 16-0 | +188 (0.9 worse) |
| ⭐ Ducks +120 2u (the hockey runner-up, the Oilers on a back-to-back) | lost 2-3 | dog score 7.75 (gate 6), the read 47.4% against 45.5% | 1-1 after two, the Oilers scored twice in the third; the Ducks out-shot them 36-23 and went 0 for 6 on the power play | +114 (beat it by 1.3) |
| FAU +187 1u (the hoops dog slot, read 4) | lost 74-96 | the glass + the favorite lost its last | Colorado St hit 18 of 34 from three (FAU 5 of 20); FAU won the glass 34-29 | **no close we can trust** - ESPN turned the game round at 22:41 UTC with the prices left in their slots (Bug 2) |
| Utah Tech +324 1u (the slot's second dog, posted 20:20 UTC) | lost 74-96 | read 4 (the glass, the favorite lost its last) | 21 turnovers to 9, 48-34 in the paint | +324 (the same) |
| North Texas -10.5 ½u (stack) | lost 62-66 outright | stack +0.05 | 25 of 64 from the floor, 5 of 23 from three; Bethune 18 of 19 at the line | -9.5 (a point better than ours) |
| Army +21.5 ½u (stack) | lost 54-85 | stack +0.05 | 37-21 at the half; 3 of 8 at the line, out-rebounded 44-31 | +20.5 (ours a point better) |
| Bryant +2.5 ½u (stack) | **won 99-94** | stack +0.05 | two overtimes (71-71, 77-77), Bryant 22-17 in the second | +3.5 (a point better than ours) |
| Over 150.5 1u, North Dakota @ Montana St (the altitude over, posted 12/19) | lost, 137 | 4,800 ft, the scoring read 152.8 | North Dakota scored 17 in the first half | 149.5 (a point better than ours) |

**The Utah Tech late post was by the rules.** The tape: +342 at 13:06 UTC, +353 at 15:25 and at the 16:00 board (past
+350 - no play), **+324 at 20:20**: the hourly run (the whole board in hand, not the live watcher's copy) posted it 100
minutes before the tip - inside +350, the slot's second dog of the night (two a night), a read of 4 at the 12/17 size
(1u), Action Network +322, pinged as a mid-day add. Nothing wrong; it closed at the same +324.

**Audit flags:** none on the day's picks ("flags": []). The card check's catches were words (the Steelers ½u card's
"Lock it in", a man who doesn't matter named, a line said twice, yesterday's North Texas trash line, a 🔄 line).

### Bug 2 - 🔀 A PICK ON A RE-LISTED GAME TAKES NO CLOSE OFF THE OTHER TEAM'S SLOT (the record only)

`sports_clv.RELIST_TRUST` / `relist_ok`, in `close_for` and `spread_close`.

The pick audit said "FAU +187 posted, closed -219 - beat the close" and the journal "beat_close_pts 33.8". ESPN turned
the neutral-site game round after the post ("🔀 RE-LISTED by ESPN, THE PRICES STAYED IN THEIR SLOTS ... was Colorado
St -219 @ FAU 179, now FAU -219 @ Colorado St 179"); `sync_sides` moved the leg to follow FAU (the grade was right -
FAU 74, Colorado St 96) and the close record then read the price in FAU's NEW slot - Colorado St's. The standing rule
(11/30) already says the close of a pick on a re-listed game is not to be trusted until the prices went with their
teams; the record never asked. Now a leg whose side moved takes a close only when the price in its new slot is still
the same bet - a moneyline within 15 points of win chance of the price we took, a spread within 6 points of our number
- else there is no close (never a guess at which listing was right). The two pick'em re-listings (Illinois St +100
closed -108, Liberty +100 closed -120) keep theirs. Re-built: unit plays 85 of 222 better than the close, **+0.42
points on average** (it read +0.6 with the false 33.8 in). A record fix - no pick, read or weight moves.

### Four bad days - a bug or the bounce?

| stretch | unit plays | units | wins the prices expected | z |
|---|---|---|---|---|
| 12/17-12/20, the board | 4-14 and a push | -10.74u | 8.3 | -2.1 |
| 12/11 on | 12-24 | -13.96u | 16.9 | -1.6 |
| December | 33-42 | -11.74u | 34.6 | -0.4 |

December as a whole is at its prices (33 wins where the prices said 34.6); the hole is the last four days, 4 wins where
the prices said 8. What they share: (1) the big bets lost by a goal - the three 2u plays of 12/18-12/20 went 0-3 (the
Avalanche 3-4, Niagara, the Ducks 2-3 after out-shooting the Oilers 36-23); (2) the spread stack went 2-6 (20-18 live,
52.6% - over its 52.4% break-even, judged at 100); (3) the hoops dog slot at its new 1u went 1-3 (Coastal won;
Lindenwood lost in overtime). **No wrong input in any of the 19** - no stale injury, no false fact that picked a play
(the day's card bugs were words), the closes beaten or level on 11 of the 18 with a close. The one thing found is data,
not a pick: FAU's game was re-listed and its close is unknown. Four days at z -2.1 is a stretch a board this size hits
a couple of times a season; nothing here says a rule is broken. What the stretch does ask - the ⭐'s 2u on a thin Dog,
the slot dog at 1u, the stack's cap - is the Monday review's, with these rows.

## 3. The lead tracker

`lead_tracker.py` -> `lead_tracker_out.txt`; `lt_crossed.py 2026-12-20` -> `lt_crossed_out.txt`; `lt_judges.sh` ->
`lt_judges_out.txt`.

**Nothing reached a stated judge today.** Crossed a round mark since yesterday, none of them its judge size: the NBA
dog whose top-3 minutes man sat its last game (the built -1's judge, at 60) 9-24, -18.6% at 33 - running the way the
weight says; "college hoops small fav off 7+ days vs a team in rhythm (fade)" 11-19 at 30 of 50; the hockey dog whose
favorite's goalie is NOT its #1 (lead) 10-22 at 32 of 100; the NBA small favorite whose top three all played (lead)
18-12 at 30 of 60; the glass dog 26-25, +28.7% at 51 (its judge was read 12/11 - the owner's open call).
**The NBA floor 6-12 at 18 of 20** (no floor play today - at 20 it is off under 35% won: 6-14 = off, 7-13 or better
stays). **The spread stack 20-18 (52.6%)** live as plays; the altitude over 14-12 at 26 of 50.

## 4. The day's reads (two, about 90 cells - the well is dry, so both came off today's board and yesterday's look-back)

### S1 - 🔀 THE PRICE ON THE WRONG TEAM (`s1_relist.py`, `s1b_picks_on_jumps.py`)

Not a bet - a read of our own files, asked by Bug 2. The 11/30 rule was "written without a live ESPN payload - the
first RE-LISTED ... STAYED line is the check". The log now holds three.

- **The three "STAYED" re-listings the run log holds (12/20-12/21): the FIRST pairing fits a plain walk-forward rating
  in all three** - Senators -305 at the Blackhawks (the rating has the Blackhawks at 27%; the file now gives the
  Blackhawks the -305; Senators won 5-2), Kent State -536 at Omaha (Omaha 25%; ESPN's own odds block says KENT -9.5;
  the file now gives Omaha the -536), FAU +179 against Colorado St (Colorado St 69%; the file now gives Colorado St the
  +179). **So FAU really was the dog we posted** - and all three FINAL files carry the close on the wrong team.
- **The tape (the home slot's price jumping from one team to the other between two looks, this season):** college
  hoops 24 of 1,950 finished games - **23 of them on a neutral floor (348 neutral games: 1 in 15)**; the NBA 2 (both
  preseason), hockey 0, the NFL 7 and college football 4 (look-ahead numbers re-hung, mostly). Where the rating can say
  (21 hoops games) the LAST look fits it 17 times and the FIRST 4 - **VCU @ FAU, 12/12** is one: the home slot read
  +419 / +452 all morning and -596 from 15:27 UTC; the rating has FAU at 17%, the final file says FAU -573 lost by 11
  "as a 10.5-point favorite". They were the dog.
- **Our own picks (`s1b`):** 4 of 372 board picks / early plays sat on such a game - the two pick'ems (Illinois St,
  Liberty), FAU, and one altitude total (no side). **No pick of ours was posted at the other team's price.**

What it means: about 1 college hoops neutral-site game in 15 shows the price on the wrong team for part of the day,
and a handful of final files a season keep it there - a wrong close feeds every read that asks "who was the favorite"
(the favorite lost its last, the upset, the covers) for that one game. **Nothing wired past Bug 2** - the standing rule
says a block that names no teams is never guessed at. THE OWNER'S OPTION below.

### S2 - 🗓️ THE BACK-TO-BACK SPOT BY WHO PLAYS FOR THE DOG TONIGHT (`s_today.py` on the 12/5 rig)

The ⭐ Knicks: a rested dog against a favorite on its second night - with the dog's own top scorer out. The missing top
scorer was read at the close once (11/13, the side across him) and the man who sat the LAST game at the early price
(12/2); never the spot by who plays for the dog TONIGHT. 2018-26, ESPN's close, the dog +100..+350; tonight's box is
known at the tip, so the close has it (the open column is a look-ahead cell - news the open may not have had).

| NBA dog +100..+350, the close | n | won | the price expected | flat | halves | the open |
|---|---|---|---|---|---|---|
| every dog | 7,365 | 2,622 | 2,617.8 | -3.9% | -2.7 / -5.1 | -6.3% |
| our top scorer sits tonight | 1,723 | 588 | 588.5 | -4.5% | -2.7 / -5.8 | -13.1% on 595 |
| THE SPOT: we rested, they on the second night | 663 | 252 | 241.5 | +1.1% | +4.4 / -1.9 | +4.1% |
| the spot, all three of our top-minutes men play | 292 | 116 | 109.6 | +3.8% | -5.2 / +11.8 | +21.7% on 106 |
| the spot, one or more of the three sit | 371 | 136 | 131.9 | -0.9% | +11.8 / -12.9 | -10.2% on 130 |
| the spot, our top scorer sits | 193 | 70 | 68.2 | -1.6% | +4.0 / -5.8 | +0.4% on 75 |

**NOTHING HERE IS PAST |z| 1.** At the close a dog missing its top scorer is priced right to the win (588 against
588.5) - the 11/13 answer again, on the dog's side this time - and the spot with him sitting is a fair bet, no better
and no worse (70 of 193 against 68.2). The spot's whole edge at the open sits with the dogs at full strength (+21.7%
on 106 against -10.2% on 130) - a split, not a finding: both halves disagree with each other. **No weight, no size.**
TWO TRACKER LEADS from the 12/22 games (below).

Hockey, the same cut (2021-26 boxes): the spot 146 of 346 against 139.8; **the dog with two or more of its top-3
ice-time skaters sitting 86 of 283 against 103.8 (z -2.2), -20.6% (train -22.0% / held -18.7%, the open -27.0% on 107,
a price-matched set as bad 43 of 2,000; 2025 and 2026 up)** - about 90 cells were read today, so not a finding; it is
the side the 12/15 weighed hold already keeps units off (2+ out with a top ice-time man among them), and its tracker
tag (12/14) is the judge. Nothing added.

**NOT RUN (checked first):** the conventional list is dry (the 12/11-12/20 entries). Today's own candidates already
answered: the consolation game (11/1, 11/21), the season series / the game these two already played, common
opponents, the Christmas break (12/2) and the last game before time off (12/1), the hoops second day (11/1, 11/24),
the closers (11/20), the dome team, interim coaches, the clinched / eliminated team (10/31), mid-day adds against the
8 AM board (the weekly reviews). The preview against the post (plays the price took off the board in the last two
hours) COULD NOT BE RUN - this machine holds 18 preview commits. Every size question (the ⭐'s 2u on a thin Dog, the
slot dog's 1u, the stack's cap) is Monday's.

## 5. What got wired

- **No weight, no size, no gate.**
- **Bug 1** (the card): `sports_card_check.BETTER_FIGHTS` / `BETTER_SAID` in `fights()`.
- **Bug 2** (the record): `sports_clv.RELIST_TRUST` / `relist_ok` in `close_for` / `spread_close`.
- **Two tracker LEADS from the 12/22 games** (`sports_leads.DAILY_1221_FROM` / `daily_1221_tags`, off stamps the
  board already carries - `rested_vs_b2b`, `absent` - never read by it): "NBA dog rested against a second-night
  favorite, a top-3 scorer of its own out at the post (lead)" and "... no top-3 scorer of its own out at the post (the
  lead's control)". Judge at 40 graded on the first: -10% or worse while the control is above 0 = the five checks for
  taking the back-to-back spot's points back from a dog whose own top-3 scorer sits; above 0 = dead.

## 6. For the owner

1. **⭐ Knicks +105 2u is up with Brunson, McBride, Shamet, Diawara and Clarkson out.** By the rules as written (an
   NBA man out is weighed, never a block; the ⭐ on a Dog of the Day at +150 or shorter is 2u) - and a posted play
   stays. History (S2): that spot with the dog's top scorer sitting is a fair bet at the close, 70 wins in 193 where
   the price said 68 - not a bad bet, not a 2u bet on its own. Whether the ⭐'s 2u should sit on a THIN ½u Dog is a
   size question - handed to the Monday review with these numbers.
2. **THE OWNER'S OPTION - a game ESPN turns round with the prices left in their slots** (S1). Today the engine says it
   loud and guesses nothing. In the three the log holds the FIRST pairing was the right one every time, so the file
   ended with the close on the wrong team. Option (a): **the price follows the team** - on a "STAYED" re-listing whose
   odds block names no teams the engine keeps each price with the team it first saw it on (3 of 3 this week; one
   counter-case on 11/26 where the block itself named the teams, which the by-team read already handles). Option (b):
   **no NEW play on such a game until a second source confirms the price** (a hold against the schedule - his call;
   about 1 neutral-site hoops game in 15 is touched for part of a day). Neither is wired.
3. Still open from before: the stack play's nightly cap, the altitude over's size (14-12 at 26 of 50), the 🔍 hoops
   gap play, the suspension hold's off switch, the NBA second-night hold, the college football spread play, the
   audit's eight options, the 12/17 dog options, the Odds API key (still 401).

## The CLAUDE.md bullet (NOT added - paste above "ONLY PRODUCTIVE STUDIES")

- 💪 THE BETTER TEAM IS NEVER SAID WHILE OUR MEN WHO MATTER SIT, AND 🔀 A RE-LISTED PICK TAKES NO CLOSE OFF THE OTHER TEAM'S SLOT (12/21 daily studies - no new weight; results/studies/daily_1221/README.md; tests test_daily_1221_* (three)): (1) 💪 THE WHOLE-CARD RULE, ONE MORE CLAIM (the 12/21 board check, the ⭐ Knicks +105 card - "Knicks (15-13) vs Cavaliers (12-17) — the better team is on our side" with Jalen Brunson, their top scorer, and four more men out; test test_daily_1221_board_check_the_better_team_is_never_said_while_our_men_who_matter_sit): "the better team / squad" said of OUR side fights its own card the way "deep squad" / "full strength" does while our men who matter sit (the same yardstick, ours_w >= HURT_CLEAR) - the 💪 line comes off and the card refills from its spares; a plain record line with no claim stands (sports_card_check.BETTER_FIGHTS / BETTER_SAID in fights). (2) 🔀 THE CLOSE OF A PICK ON A RE-LISTED GAME (the 12/20 look-back - FAU +187: ESPN turned the neutral-site game round after the post with the prices left in their slots and the record read Colorado St's -219 as FAU's close, "beat the close by 33.8 points"; test test_daily_1221_a_pick_on_a_relisted_game_takes_no_close_off_the_other_teams_slot): a leg whose side moved to follow its team (sync_sides -> side_moved) takes a close only when the price in its new slot is still the same bet - a moneyline within 15 points of win chance of the price we took, a spread within 6 points of our number - else no close, never a guess (sports_clv.RELIST_TRUST / relist_ok in close_for / spread_close). THE READ BEHIND IT (S1): the three "STAYED" re-listings in the log (Senators @ Blackhawks, Kent State @ Omaha, FAU @ Colorado St) all fit a plain rating on the FIRST pairing - the final file holds the close on the wrong team; on the tape 23 of 348 college hoops neutral-site games this season show the price jumping from one team to the other, the last look right 17 of 21 times and the first 4 (VCU @ FAU 12/12 - the file says FAU -573, they were the +450 dog); 4 of our 372 picks sat on such a game, none posted at the other team's price. THE OWNER'S OPTIONS, not wired: the price follows the team on a STAYED re-listing whose block names nobody; no new play on such a game until a second source confirms. (3) 🗓️ THE BACK-TO-BACK SPOT BY WHO PLAYS FOR THE DOG (S2 - the ⭐ Knicks, rested against a second-night favorite with their own top scorer out): at the close the NBA dog whose top scorer sits is at its price (588 of 1,723 against 588.5) and the spot with him sitting is a fair bet (70 of 193 against 68.2; all three top-minutes men playing 116 of 292 against 109.6, one or more sitting 136 of 371 against 131.9) - NO WEIGHT, NO SIZE; two tracker LEADS from the 12/22 games, never read by the board (sports_leads.DAILY_1221_FROM / daily_1221_tags: the NBA dog on the spot with / without a top-3 scorer of its own out at the post - judge at 40; test test_daily_1221_the_back_to_back_spot_by_the_dogs_own_top_scorers_is_two_leads_and_moves_nothing). The hockey dog with 2+ of its top-3 ice-time skaters sitting (86 of 283 against 103.8) is the side the 12/15 weighed hold already keeps units off - not re-studied.
