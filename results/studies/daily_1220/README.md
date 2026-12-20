# 12/20 daily studies

The owner's daily routine - the board check, yesterday's picks, the lead tracker and the day's NEW reads - run under
the standing bar (a new weight only if it survives counted against EVERYTHING read today, plus both halves and the
five checks).

**In one line:** **NO NEW WEIGHT. THREE CARD / AUDIT BUGS FIXED AT THE ROOT (none of them a pick). ONE TRACKER TAG. ONE
OPTION FOR THE OWNER (the stack play's nightly cap).** The board is seven plays, every one inside its sizing and price
rule. The check found (1) the North Texas card's trash line counting a win over a non-D1 school, (2) the standing
audit calling a TRUE line on the Steelers Lock false every hour, (3) the ⭐ Ducks card saying "Levi is the goalie now,
not Jarry" when the card had said Levi all along - and losing its goalie line for it. Yesterday went **2-5, -1.64u** -
all three ½u spread stack plays lost; no bad input in any of the seven. **No posted pick, price or size changed. No
standing rule changed.**

Tests (four, in `sports_test.py`):
`test_daily_1220_board_check_a_trash_record_never_counts_a_non_d1_tune_up`,
`test_daily_1220_board_check_the_fact_check_reads_a_line_without_the_pick_head`,
`test_daily_1220_board_check_a_goalie_named_as_yesterdays_man_is_no_change_of_goalie`,
`test_daily_1220_the_regression_pair_is_a_stack_lead_and_moves_nothing`.

## 1. The board check (12/20)

67 games on the Pacific day; `slate_check.json`: 67 games / 62 looked at / no problems. `board.py` -> `board_out.txt`;
`shown.py` -> `shown_out.txt` (each card as the page shows it, after today's fixes); `team_games.py` ->
`team_games_out.txt` (every posted team's games - the card numbers checked by hand); `card_rebuild.py` ->
`card_rebuild_out.txt` (the North Texas and FAU cards written again, every pool traced).

**What posted (seven at 16:00 UTC) - two changes from the 13:38 preview:**

| pick | size | check |
|---|---|---|
| Steelers -144 vs the Ravens - the Lock of the Day (the weighed read 58.9% against a no-vig 56.6%) | ½u | the NFL Lock is ½u and never the ⭐ (11/16); inside -150, not in -119..-101; Action Network -145. The Ravens' 8 straight losses, 2-4 on the road, 27 a game allowed, 33-10 to the Jaguars inside their last 5, three of four wins by one score - all true off the game files. Keyon Martin and Nate Wiggins (listed out at the post) were active at the inactives list - the card's 🔄 lines say so, the game-day rule working |
| Cowboys +181 at the Rams - the Dog of the Day (dog score 8.61 against the NFL gate of 8) | ½u | past +150 an NFL Dog is ½u; inside +350; Action Network +172 (ours 9 cents better). "6 extra days of rest" is right by the clock: the Cowboys last played 12/7 (Monday night), the Rams 12/13 - 12.8 days against 7.0 |
| ⭐ Ducks +120 at the Oilers - the hockey runner-up dog (dog score 7.75 against the gate of 6; the Oilers on a back-to-back off a 1:30 PM game) | **2u** | the 11/17 size for a hockey runner-up at +100..+150, stamped `dog_play_2u`. The ⭐ is right: the board's biggest play, its read (47.4%) beats the 45.5% its price needs, and on a runner-up the ⭐ carries the play's OWN size (12/1) - 2u. Not a max play (that is the Dog of the Day at 8+; this is the runner-up at 7.75). The Ducks' last game started 47 hours before the puck - rested by the 36-hour rule; the Oilers' 27.5 - a back-to-back by the clock, said as "yesterday afternoon" (the 12/15 rule). Action Network +120 |
| FAU +187 vs Colorado St - the college hoops dog slot, a read of 4 (the glass; the favorite lost its last) | **1u** | the 12/17 size (`two_at: 99`). Inside +350. No second source lists the game - flagged loud, never a hold |
| North Texas -10.5 (-111) vs Bethune - the spread stack +0.05 (their top scorer sat their last game, a D1 game at Iowa; the glass) | ½u | never worse than -127; Action Network -10.5 (-110) |
| Army +21.5 (-112) at Rutgers - the stack +0.05 (across the hot-ATS side, across a team lucky from three) | ½u | Action Network +21 (-110) - a half point under ours, flagged loud ("NOT confirmed by a second source"), never a hold. The number went -25 -> -21.5 between 23:33 UTC and the post |
| Bryant +2.5 (-113) vs Delaware - the stack +0.05 (the same two weights) | ½u | Action Network +2.5 (-110) |

One pick a game, nothing past -150 / +350, no lean, every pick with units, three stack plays (the cap). The NBA floor
posted nothing and said why (five dogs waiting on a questionable key man, three past the price caps) - **6-12
at 18 of 20**.

**Utah Tech (the preview's +342 1u slot dog) did not post - the price.** The line tape: +342 at 13:06 UTC, **+353 at
15:25 and at the 16:00 post** - past +350, "never no damn +400". As built.

**Arizona St -13.5 (the preview's third stack play) did not post - the cap.** It still carried the stack (+0.05 on two
weights - the tracker logged it) and lost the three-a-night cap on the order (the stack, then how many weights, then
the spread rank) to Army, whose number only showed fresh at the post. Today's S3 read asks what that order is worth:
nothing - see below.

**Every card number re-checked against the game files - all true** (`team_games_out.txt`), with the three bugs below.
The three short cards (FAU 2 fact lines, Army 3, Bryant 3) are honest - traced pool by pool for FAU: a 7-5 team that
lost three of its last four D1 games, the schedule guard and the loss rules leave the glass and the scorer.

### Bug 1 - 🗑️ A TRASH RECORD NEVER COUNTS A NON-D1 TUNE-UP (words only)

`sports_breakdown_v24.TRASH_D1` / `trash_games`; `sports_card_check.trash_count` / `TRASH_D1_CHECK` / `Q_TRASH_D1`.

The North Texas card: "🗑️ Bethune is 1-2 against teams that ain't rated above North Texas. Trash right now." Bethune
are 1-10; **the 1 is an 88-64 win over Stillman, a non-D1 school.** Against D1 teams not rated above North Texas they
are 0-2 (Furman, Marshall). How it got there: the 11/15 Oakland rule counts THEIR record on the "fair" games (never a
team rated above us); the 12/5 fix (RATED_ONLY) stopped a school the ratings don't hold reading as "above" us - right
for the loss rules, and it put every tune-up INTO the fair games.

- **The pool:** the trash talk's record counts Division I games only in college hoops (`trash_games` = the fair games
  through `_real`), and when a tune-up was left out the line says so ("... 0-3 against D1 teams that ain't rated above
  North Texas"). Under 3 such games there is no line, as before - the North Texas card written again has no 🗑️ line and
  the refill says the true thing instead: "📋 Bethune's only win this year is a 88-64 game with Stillman, a school that
  ain't even Division I." (`card_rebuild_out.txt`).
- **The page:** a 🗑️ "rated above" line whose record holds more wins / losses than they have against D1 teams in all
  counts a tune-up - it is cut on every render and logged. **Today's posted card shows without the line** (six fact
  lines left - at its floor); a D1 count stands; can't tell = it stands.

The plain records on the card ("8-4 on the year", "6-1 at home") are the team's real records with one non-D1 win in
each; the 12/12 rule (REC_D1) allows a plain record when the D1 games alone are a winning one (7-4, 5-1) - left alone.

### Bug 2 - 🥊 THE AUDIT CALLED A TRUE LINE FALSE (the Steelers Lock; the checker, not the card)

`sports_card_check.HEAD_OFF` / `no_head`, inside `facts`.

`CARD AUDIT: FALSE on the Steelers card: a 33-10 score for Steelers that isn't in their last 6 games - "🥊 Give me
Steelers: 33-10. That's what the Jaguars did to the Ravens inside their last 5."` The line is true (Jaguars 33, Ravens
10, on 11/6 - the first of the Ravens' last five). The body line has no name before the score, so the fact check reads
it off the Ravens; when the line became the one under the pick, the side-first rule (11/19) put "Give me Steelers:" in
front, the Steelers became the nearest name before the score, and the standing audit printed a FALSE - a PROBLEM on the
hourly bug check - on a true line. The pick's own head ("Give me X:", "X the side:", "We on X:", "Riding X:") names
our side and states no fact: the fact check now reads the line without it. A head that states a fact ("Steelers at
home: ...") is no pick head and stays; a wrong score is still caught, on the right team (tested).

### Bug 3 - 🥅 A GOALIE NAMED AS YESTERDAY'S MAN IS NO "GOALIE CHANGE" (the ⭐ Ducks card; words only)

`sports.GOALIE_YDAY_OK` / `goalie_said_yday`, inside `fresh_card_facts`; `sports_dashboard._confirmed_now` / `fresh_lines`.

The card posted with "🥅 Oilers used Tristan Jarry yesterday afternoon - Devon Levi (projected, not confirmed) gets
this one." The goalie page then confirmed Levi - and the card showed "✅ Update: Devon Levi is confirmed in net for the
Oilers." **and** "🔄 Update: Devon Levi is the Oilers goalie now, not Tristan Jarry.", and the 🥅 line was gone. The
watch treats every goalie a 🥅 line names as the man the card said starts; Jarry was only ever named as the man who
played the first game of the back-to-back. So a confirmed projection read as a change, and the line that made our
case (their second goalie on a back-to-back) came off as "stale". From here a goalie the card names ONLY as
yesterday's man (one mention, in the 11/19 line's three shapes) is no claim about tonight: no "now, not" update, the
line stays, and the page says the other man "(confirmed in net)" - once, not beside a second ✅ line. A goalie named
anywhere else on the card (his save %, "in net last time out") is still checked. Today's Ducks card keeps the two
update lines it already stored (the file is the engine's; the game is tonight) - the fix is for every card from the
next run.

**Seen, not changed:** the Steelers card says the Ravens' 4-9 twice ("🗑️ 4-9 lately" and "💪 Steelers 8-5 against
Ravens' 4-9") - one record in two lines, inside the letter of the repeat rule (two different lines), noted for the
next card pass. "Ravens are short-handed" in its bottom line stands by the yardstick (nobody who matters out for us;
Trey Hendrickson out for them) even after the two corners turned up active.

## 2. Yesterday's picks (12/19) - 2-5, -1.64u

`yday.py` -> `yday_out.txt`; `yday_box.py` -> `yday_box_out.txt`.

| pick | result | how it was decided | the close | bad input? |
|---|---|---|---|---|
| ⭐ Coastal +102 1u at Troy (the dog slot, a read of 4: the glass, Troy's top scorer sat their last game, the favorite lost its last) | **WON 86-71** | down 40-33 at the half, **53-31 after it**; the glass 42-28 (16 offensive), 14 of 35 from three | closed +102 - the same | none |
| Lightning -148 ½u at the Maple Leafs (a favorite value play, the 16:41 add - the play that posted on a quiet injury feed) | **WON 5-1** | 2-0 after one; 2 for 5 on the power play; out-shot 34-32 with Vasilevskiy out | closed **-135** - the close was 2.2 points better (the market moved once the report caught up) | the hold bug, fixed 12/19 (two clean reads 90 minutes apart); the bet won anyway |
| Stars -142 ½u at the Jets (a favorite value play) | **LOST 4-2** | 1-1 after one, the Jets 2-0 in the second; the Stars 2 for 3 on the power play and out-shot them 32-28 | closed -148 - beat the close by 1.0 | none; Seguin and Myers on the report after the post (the card's 🔄 lines said so), neither a top ice-time man |
| Lindenwood +206 1u at Kansas City (the dog slot, a read of 8) | **LOST 80-75 in OVERTIME** | down 43-32 at the half, 35-24 in the second to tie it at 67, 13-8 in overtime; the glass 45-38 Lindenwood (17 offensive) - the read's weight showed up; **6 of 12 at the line to Kansas City's 21 of 26** | closed **+191** - beat the close by 1.7 points | none |
| Southern Miss +3.5 (-116) ½u vs James Madison (the stack +0.07, three weights) | **LOST 83-55** | down 41-24 at the half; **4 of 21 from three to James Madison's 15 of 38** | closed +3.5 (-114) - the same number | none |
| Xavier +6.5 (-108) ½u at Marquette (the stack +0.05 - the regression pair) | **LOST 75-53** | **down 40-19 at the half**; 19 of 61 from the floor, 7 of 30 from three | closed +6.5 (-114) - the same number, our juice better | none |
| Ohio State +6.5 (-110) ½u vs Kansas, in New York (the stack +0.05 - the regression pair) | **LOST 90-82** | down 40-34 at the half, 50-48 after it; Kansas 30 of 59 and 19 of 26 at the line - **lost the number by a point and a half** | closed **+5.5** - beat the close by a full point | none (Kansas had three men listed out; none came back) |

The pick audit: no flags. Beat the close on 3 of 7, the same number on 3, worse on 1 (the Lightning).

**The spread stack, said straight:** it was 19-13; it is **19-16 (54.3%)** - still over the 52.4% it needs, under the
56.9% the 12/17 replay says: 7-3 in November, 12-13 in December, 3-8 over its last eleven. Three losses on one night is ordinary on the
replay (S2 below: an 0-3 night is 13 of 197 three-play nights - 7%; a 35-play stretch at 19 wins or fewer happens 46%
of the time at the replay's rate, and 266 of the replay's own 707 windows are that bad or worse). Its judge reads at
100. All three stood on "across the hot-ATS side", and live that side has covered 43 of 80 so far (19 of 32 on 12/19
alone) - the fade is behind this month; the replay's December is 54-26 the other way. Nothing here moves a rule.

## 3. The lead tracker

`lt_crossed.py 2026-12-19` -> `lt_crossed_out.txt`; `lt_judges.sh` -> `lt_judges_out.txt`; `lead_tracker.py` ->
`lead_tracker_out.txt`. Saturday's 109 games moved a lot of counts.

**ONE TAG REACHED ITS STATED JUDGE - AND ITS JUDGE SAYS LEAVE IT.** "college hoops spread side, studied weights +0.05+
outside the stack" (11/13: "judge at 50: covering 55%+ = the owner's call on widening the ½u spread play to it"). Read
AT its size (`daily_1205/lt_first.py`): **the first 50 graded covered 26-24 (52.0%)**, all 54 to date 29-25 - under
55%, so no call goes to the owner; it stays a lead.

Crossed a round mark, read against its rule, nothing to do: the hot-ATS side's own cover record 43-37 on 80 (the
stack play's judge is at 100 plays - not this tag), the stack pool 23-22 on 45, "college hoops dog off a non-D1
tune-up vs a team off a D1 game" 20-30, +2.2% at 50 (judge at 60), "college hoops dog, 2+ bad facts (fade)" 15-38,
-16.6% at 53 (the fade working, no judge attached), "college hoops public name on a Saturday (fade)" 25-26 at 51 (no
judge), "NHL road favorite -101..-150" 28-22 at 50 (no judge), the early league game's home side 15-18 at 33 (judge
at 60), the weak building's visitor getting points 16-7 at 23 (judge at 100), "college hoops dog on a 5+ game skid
(fade)" 5-24 at 29 (judge at 50 - the fade working), the second-half road team's three leads at 30 / 31 / 20 (judged
at 60 each).

**The NBA floor: 6-12 at 18 of 20** - no floor play again today (every dog was waiting on a key man or past +199).
The college max play 1-1 (judge at 25). The spread stack **19-16** (judge at 100).

## 4. The day's reads

**Why four and not ten:** the conventional well is dry (the 12/11-12/19 lists stand), and the two size questions wait
for Monday. Checked against SPORTS_FINDINGS.md before running and dropped as answered: the hot-ATS fade by games in
(11/3: 16-22 games -9.6%, 23+ -9.3%), the back-to-back by when the first game was played (12/15) and by what happened
in it (12/18), the Christmas break (11/x S6), late byes and the dog off its bye (11/15), losing streaks, the second
look (12/18), a short card (12/19), the pool by the number / the month / the floor / how many weights / each term
taken out (12/17). What was left is what the last two boards asked that the 12/17 replay never cut: **what the stack
is MADE of, the night, and the order the cap uses.** All on the 12/17 rows (no new pull, no rebuild).

60 cells read - a cell needs about |z| 3.2 against its own control.

| # | read | verdict | numbers |
|---|---|---|---|
| **S1** | **THE STACK PLAY BY WHAT ITS STACK IS MADE OF** - is "across the hot-ATS side + across a team lucky from three" one fact counted twice? `s1_stack_pairs.py` | **no - the pair holds like the pool; it is the thinnest make-up. ONE TRACKER TAG** | below |
| S1b | **JANUARY, BY MAKE-UP** (the 12/17 S4 watch: the pool 249-220 there) - drawn after S1's table | **the January watch lives in the pair's second half of the month - a cut of a cut, no rule** | below |
| S2 | **THE NIGHT** - do a night's stack plays win and lose together? `s1_stack_pairs.py` | **no - independent** | below |
| **S3** | **WHICH PLAYS THE CAP KEEPS** - does the order (the stack, the count, the spread rank) pick the better three? `s3_stack_order.py` | **no - the order is a coin, and the plays the cap leaves out are as good as the ones it keeps. AN OPTION FOR THE OWNER** | below |

### S1 - the regression pair (across hot-ATS + across lucky-from-three, nothing else)

Two of yesterday's three losers and two of today's three plays are the same two weights and nothing else: +0.03 +
+0.02 = exactly the +0.05 a play needs. Both say the other team has been running hot. If they were one fact, the pair
would cover like a one-weight side (51.8% for every side across a hot-ATS team) and not like the pool.

| the pool by make-up (the close) | covered | 2021-25 / 2025-27 | against a random draw of the pool |
|---|---|---|---|
| the play pool (stack +0.05 or more) | 784-595 (56.9%), +8.6% | 56.8% / 57.0% | - |
| **the pair alone** | **313-251 (55.5%), +6.0%** | 55.0% / 57.4%, 5 of 6 seasons up | as bad 409 of 2,000 - **the pool** |
| ... a point worse than the close | 291-266 (52.2%), -0.2% | 51.9% / 53.5% | the thinnest cushion in the pool |
| at least one "state" weight for it (the man who sat, the glass, the top-25 road team, the tune-up, the deep team) | 471-344 (57.8%), +10.4% | 58.1% / 56.7% | as good 392 of 2,000 |
| hot-ATS + the glass | 116-78 (59.8%) | 62.3% / 20-20 | 384 |
| the man who sat + the glass | 99-90 (52.4%) | 51.3% / 57.6% | as bad 183 |
| the man who sat + hot-ATS | 52-52 | 52.4% / 8-12 | as bad 177 |

And the two halves DO add: every side across a hot-ATS team covers 51.8% (4,528); with a lucky-from-three team across
too 54.4% (999; as good 90 of 2,000 against the others); with the three-point weight AGAINST it 46.3% (294). **The
pair is two facts.** No make-up is outside a random draw of the pool - the stack is a sum, as built.

### S1b - January (drawn after the table above; said as such)

| January (the close) | covered |
|---|---|
| the pool | 249-220 (53.1%) - the 12/17 watch |
| **the pair alone** | **116-120 (49.2%)** - 2021-25 48.1% / 2025-27 29-26; as bad 7 of 2,000 |
| every other play in the pool | 133-100 (57.1%) |
| the pair, Jan 1-15 | 54-42 (56.2%) |
| **the pair, Jan 16-31** | **62-78 (44.3%)** - 44.0% / 45.2% in the halves, 4 of 5 seasons under, as bad 1 of 2,000 |
| the pair, February-March | 192-127 (60.2%) - 60.1% / 60.7% |

Every side across a hot-ATS team covers 50.7% in January in both halves (0 of 5 seasons up) against 52.5% in February -
the fade itself goes quiet in January. A story can be told (a cover record built on buy games in November-December
meets league play) and it would explain Jan 1-15 as badly as it explains Jan 16-31. **A cut of a cut of a cut, about
z -3.0 against the pool with 50 cells read, drawn after the first table - no rule.** But it is the stack play's own
weakest stretch on the replay and it starts in eleven days, so it gets a live record:

- `sports.ncaab_stack_pair(c)` - the side's stack is +0.05 on these two weights alone (nothing on the board reads it).
- `sports_leads.STACK_PAIR_TAG` / `daily_1220_tags`, from the 12/21 games: "college hoops stack side made of the
  regression pair alone: across hot-ATS + across lucky-from-three (lead)". **Judge at 40 graded: under 50% covered =
  the five checks for asking the pair a third weight (a play at +0.06 when the stack is only these two); 55%+ = dead,
  the pair is the pool. Read its Jan 16-31 rows apart on 2/1: under 45% on 15+ = the same five checks for that stretch
  alone.** Live so far (from the reasons on the posted plays): the pair 2-3, with Army and Bryant open tonight.

### S2 - the night

The replay's cap was two a night: 286 two-play nights went 2-0 84 times (independent plays: 84.5), 1-1 143 (141.9),
0-2 59 (59.5). When BOTH plays stood on the hot-ATS weight (182 nights): 57 / 85 / 40 against 54.4 / 90.2 / 37.4 - a
hair of clustering, nothing. The pool's top three a night (the live cap, 197 nights): 3-0 30 (34.6), 2-1 87 (81.6),
1-2 67 (64.1), **0-3 13 (16.8)**. A night's plays are separate bets; an 0-3 is one night in fourteen. At ½u flat the
replay's posted plays made +29.5u on 370u with a worst stretch of -8.6u; live 19-16 sits in the middle of the replay's
own 35-play windows (worst 10-25).

### S3 - the order the cap uses, and what the cap leaves out

| nights with 4+ sides in the pool (131) | covered |
|---|---|
| the live order's top three | 228-165 (58.0%), +10.9% - 58.0% / 58.1% |
| the ones left out | **249-179 (58.2%), +11.2%** - 56.5% / 65.1%, 6 of 6 seasons up |
| the last one IN when only the spread rank decided | 69-49 |
| the first one OUT when only the spread rank decided | 69-49 |
| three picked at random on the same nights | as good as the live order 877 of 2,000 times |

The spread rank does order the pool a little by thirds (56.0% / 54.7% / 59.8%, the top third as good as a random draw
96 of 2,000) but not at the cap's edge. **The order is not costing anything and is not earning anything: Arizona St
and Army were a coin.** What the table does say is that the cap is leaving money out:

| the pool at ½u flat, by the nightly cap (the live order) | record | units | worst stretch | by season (2022..2027) |
|---|---|---|---|---|
| 2 a night (to 11/14) | 426-328 (56.5%) | +29.7u on 377u | -9.2u | +4.8 -1.1 +12.2 +11.1 +1.0 +1.8 |
| **3 a night (today's rule)** | 535-416 (56.3%) | **+35.3u on 476u** | -10.0u | +3.4 +1.9 +13.8 +12.6 +1.5 +2.2 |
| 4 a night | 611-471 (56.5%) | +42.5u on 541u | -10.3u | +4.2 +0.9 +17.2 +13.0 +4.7 +2.6 |
| **no cap** | 784-595 (56.9%) | **+59.3u on 690u** | **-10.3u** | +6.7 +2.2 +17.7 +18.7 +11.5 +2.5 |

The 4th-and-later side a night: 249-179 (58.2%), both halves, 6 of 6 seasons, a point worse than the close 227-194
(53.9%, +3.1%); the worst stretch x1.03 of today's. That clears the standing bar as a bet. **It is not wired: the cap
is the owner's own number** (11/14: "If 3 is going to make money ... I don't see any negative to 3") and it changes
how many plays a board posts - his call, and Monday's sizing review should read it beside the 1u-on-3+-weights
question (they pull on the same plays). What he should know before he says yes: the pool has run as deep as 17 sides
on one night (57 nights of 457 had 6 or more, 19 had 10 or more) - no cap is up to 8.5u of ½u plays on a big Saturday, on separate bets
(S2). Live this season the sides the cap left out are 4-5.

## 5. What was wired

| what | where | from |
|---|---|---|
| the trash talk's record counts D1 games only in college hoops, and says so | `sports_breakdown_v24.TRASH_D1` / `trash_games` | cards written from now (no VERSION bump) |
| the page cuts a 🗑️ record that counts a tune-up | `sports_card_check.trash_count` / `TRASH_D1_CHECK` | now (every render - today's North Texas card) |
| the fact check reads a line without the pick's own head | `sports_card_check.HEAD_OFF` / `no_head` | now (every render, the standing audit) |
| a goalie named as yesterday's man is no goalie change; the page says "confirmed in net" | `sports.GOALIE_YDAY_OK` / `goalie_said_yday`, `sports_dashboard._confirmed_now` / `fresh_lines` | the next run |
| the regression pair - one tracker tag | `sports.ncaab_stack_pair`, `sports_leads.STACK_PAIR_TAG` / `DAILY_1220_FROM` / `daily_1220_tags` | the 12/21 games |

No weight, no size, no gate, no posted pick. `SPORTS_FINDINGS.md` ("12/20 - DAILY STUDIES" + the 12/19 line under
"Yesterday's picks") and `STATUS.md` are updated.

## 6. For the owner

- **One new option - the stack play's nightly cap.** Today: 3 a night. On the replay the plays the cap leaves out
  cover 58.2% (249-179), the same as the ones it keeps. No cap = about +4.6u a season more at ½u (+59.3u against
  +35.3u over five seasons and a bit), 6 of 6 seasons up, the worst stretch -10.3u against -10.0u. A cap of 4 = about
  +1.4u a season more. The catch: a big Saturday can carry 10+ of them. Recommended: let Monday's review read it with
  the 1u-on-3+-weights question, then his call.
- **One thing to know:** the spread stack lost all three yesterday and is 19-16. That is an ordinary stretch on its
  own replay (an 0-3 night is one in fourteen); its judge reads at 100 plays. Its soft spot on the replay is the back
  half of January on the hot-ATS + three-point-luck pair - on the tracker from tomorrow.
- Still open from before: the stack play at 1u on 3+ weights and the fallback hockey Dog at ½u (Monday), the altitude
  over's size, the 🔍 hoops gap play, the suspension hold's off switch, the NBA second-night hold, the college football
  spread play, the audit's eight options, the 12/17 dog options, the Odds API key (still 401).

## 7. The CLAUDE.md bullet (NOT added - paste it above "ONLY PRODUCTIVE STUDIES")

- 🗑️ A TRASH RECORD NEVER COUNTS A TUNE-UP, 🥊 THE FACT CHECK READS A LINE WITHOUT THE PICK'S HEAD, AND 🥅 YESTERDAY'S GOALIE IS NO GOALIE CHANGE (12/20 daily studies - no new weight; results/studies/daily_1220/README.md; tests test_daily_1220_* (four)): (1) 🗑️ THE OAKLAND CLASS, THE TUNE-UP (the board check, the North Texas -10.5 card: "🗑️ Bethune is 1-2 against teams that ain't rated above North Texas. Trash right now." - the 1 was an 88-64 win over Stillman, a non-D1 school; test test_daily_1220_board_check_a_trash_record_never_counts_a_non_d1_tune_up): the 12/5 RATED_ONLY fix stopped an unrated school reading as "above" us and so put every tune-up INTO the fair games; in college hoops the trash talk's record counts Division I games only and the line says "D1 teams" when a tune-up was left out (sports_breakdown_v24.TRASH_D1 / trash_games - under 3 such games no line), and the page cuts an older 🗑️ "rated above" line whose record holds more wins / losses than they have against D1 teams (sports_card_check.trash_count). A CONSTRUCTED RECORD SAYS WHICH GAMES IT COUNTS; the team's plain record stays under the 12/12 rule. (2) 🥊 THE CHECKER READS THE FACT, NOT THE HEAD (the Steelers -144 Lock: the standing audit called "🥊 Give me Steelers: 33-10. That's what the Jaguars did to the Ravens inside their last 5." FALSE every hour - the side-first head made the Steelers the nearest name before the score; test test_daily_1220_board_check_the_fact_check_reads_a_line_without_the_pick_head): sports_card_check.no_head / HEAD_OFF - the fact check reads a line without the pick's own head ("Give me X:", "X the side:", "We on X:", "Riding X:"); a head that states a fact stays; a wrong score is still caught, on the right team. A FALSE THE AUDIT PRINTS ON A TRUE LINE IS A BUG IN THE AUDIT - fixed there, the line never cut to quiet it. (3) 🥅 A GOALIE NAMED AS YESTERDAY'S MAN IS NO CLAIM ABOUT TONIGHT (the ⭐ Ducks +120 2u card: "Oilers used Tristan Jarry yesterday afternoon - Devon Levi (projected, not confirmed) gets this one." became "🔄 Update: Devon Levi is the Oilers goalie now, not Tristan Jarry." and lost its 🥅 line when the page confirmed Levi; test test_daily_1220_board_check_a_goalie_named_as_yesterdays_man_is_no_change_of_goalie): sports.goalie_said_yday / GOALIE_YDAY_OK inside fresh_card_facts - one mention, in the 11/19 back-to-back line's shapes = no "now, not" update, the line stays and the page says the other man "(confirmed in net)" once (sports_dashboard._confirmed_now); a goalie named anywhere else is still checked. (4) THE TRACKER: "college hoops spread side, studied weights +0.05+ outside the stack" reached its judge - the first 50 covered 26-24 (52%), under the 55% that would put widening the stack play to the owner - it stays a lead. (5) 🏀 THE STACK PLAY BY WHAT IT IS MADE OF (S1, the 12/17 rows): the regression pair alone - across the hot-ATS side + across a team lucky from three, exactly +0.05 - covered 313-251 (55.5%; 55.0% / 57.4%; inside a random draw of the pool 409 of 2,000; a point worse than the close 52.2%): two facts, not one counted twice (across a hot-ATS side 51.8%, with the three-point weight too 54.4%, with it against 46.3%). The 12/17 January watch lives in it: the pair in January 116-120, Jan 16-31 62-78 (44.0% / 45.2%, as bad 1 of 2,000) against 192-127 in February-March - a cut of a cut drawn after the table, NO RULE; a tracker LEAD from the 12/21 games (sports.ncaab_stack_pair, sports_leads.STACK_PAIR_TAG / daily_1220_tags; test test_daily_1220_the_regression_pair_is_a_stack_lead_and_moves_nothing; judge at 40: under 50% covered = the five checks for asking the pair a third weight, 55%+ = dead; its Jan 16-31 rows read apart on 2/1). (6) A NIGHT'S STACK PLAYS ARE SEPARATE BETS (S2: the pool's top three a night went 0-3 13 times in 197 against 16.8 for independent plays; live 19-16 is the middle of the replay's own 35-play windows) - an 0-3 night is no reason to touch the play; not re-studied. (7) THE CAP'S ORDER IS A COIN AND THE CAP LEAVES OUT PLAYS AS GOOD AS IT KEEPS (S3: on 131 nights with 4+ in the pool the top three 228-165, the ones left out 249-179 (58.2%; 56.5% / 65.1%, 6 of 6 seasons, a point worse 53.9%); at ½u flat 3 a night +35.3u on 476u with a worst stretch of -10.0u, no cap +59.3u on 690u at -10.3u) - THE OWNER'S OPTION, not wired (the cap is his 11/14 number; the pool has run to 17 sides on one night); the Monday review reads it beside the 1u-on-3+-weights question.
