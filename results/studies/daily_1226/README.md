# 12/26 daily studies

The daily routine - the board check, yesterday's picks, the lead tracker and the day's reads - under the standing bar.
Every open call is decided here and wired; nothing in this file is a question.

**In one line:** **TWO PLAYS, BOTH THE DAILY FLOOR AT ½u - MINNESOTA +150 (THE FLOOR'S FALLBACK, UP ON ONE NAMED REASON:
"BODY CLOCK") AND RED WINGS +114. THE LIGHTNING DOG THE 13:38 PREVIEW HAD AT +105 2u NEVER POSTED - THE MONEY TOOK THEM
TO -105 BY THE 8 AM PULL, NOT A DOG ANY MORE (BY THE RULES). NO ⭐, NO NBA PLAY, NO LEAN ANYWHERE. ONE RULE FIXED: THE
BODY CLOCK IS A NAMED REASON ONLY ON A TRUE HOME FLOOR WITH THE VISITOR TWO+ ZONES FROM HOME (FROM THE 12/27 GAMES) - AT
A NEUTRAL SITE BOTH TEAMS TRAVEL, AND S1 SAYS THE CLAIM IS AT ITS PRICE THERE. YESTERDAY 0-1, -0.5u - THE RAMS +166 LOST
20-13, AND THE CARD'S REASON WAS FALSE BY THE KICK: CHARBONNET AND JOBE PLAYED. S2: ON OUR NFL CARDS THE MEN LISTED OUT
FOR THE OTHER TEAM PLAYED 6 OF 15 - THE FEED'S ROW IS NOW KEPT ON EVERY POSTED LEG SO THE NEXT ONE CAN BE READ. NOTHING ON
THE TRACKER IS AT A STATED JUDGE; THE NBA FLOOR IS STILL 6-13 AT 19 OF 20; THE SECOND-NIGHT HOLD'S FIRST REAL NIGHT IS
TOMORROW (12/27 - ELEVEN TEAMS ON A SECOND NIGHT).** No posted pick, price or size changed. No new weight.

Tests (two, in `sports_test.py`):
`test_daily_1226_board_check_the_body_clock_is_a_named_reason_only_on_a_home_floor_at_two_zones_from_the_12_27_games`,
`test_daily_1226_a_posted_leg_keeps_the_injury_feeds_own_row_on_every_man_it_lists_out`.

## 1. The board check (12/26)

26 games on the Pacific day (eight NBA, eleven hockey, five bowls, two NFL). `board.py 2026-12-26` -> `board_out.txt`;
`shown.py 2026-12-26` -> `shown_out.txt`; `board_dry.py` / `lightning.py` (the board built again offline);
`second_night.py` -> `second_night_out.txt`; `floor_live.py` -> `floor_live_out.txt`.

| what | check |
|---|---|
| picks.json for 12/26 | **TWO plays, both ½u, both the daily floor:** Minnesota +150 vs UCF (posted 16:00 UTC, the 8 AM board; the second source +155, confirmed) and Red Wings +114 at the Predators (posted 16:08 UTC, the next run; the second source +116, confirmed) |
| the Lightning +105 2u the 13:38 UTC preview had | **never posted - by the rules.** The line tape: +105 (12/24) -> +100 at 15:24 UTC -> **-105 at the 8 AM pull** (Panthers -115). At -105 the Lightning are no dog - the Dog of the Day is +100..+350 - and a 49% read at -105 is no Lock and no value play. `lightning.py` rebuilds the row at each price: a Dog at +105 (score 6.46, over the gate of 6), no dog at -105. The money came in on our side before we could bet it; nothing to fix |
| Minnesota +150 ½u | **the floor's FALLBACK** ("college football sits out the floor, but the board has no unit play" - the owner's "at least one unit play a day"). Dog score -6.0, the read 38.7% against 40.0% the price needs, ONE named reason: "opponent's body clock is off". Its QB Drake Lindsey is out (two more QBs with him) - weighed in the read (the score sits at the cap), said in the 🚑 header, never a block. **By the rules as they stood - and the reason it stood on is the bug below** |
| Red Wings +114 ½u | a regular floor play: dog score 4.52, the named reason the line move (+136 -> +114). At the 8 AM pull it was +120 with no named reason; eight minutes later the move crossed the reason's bar and it went up as the floor's second play (a score of 0+ - FLOOR_SECOND_SCORE) |
| the ⭐ | none - "no unit play whose read beats its price (we don't force one)". Right: both plays sit under their price |
| a lean anywhere | **none.** Both picks are tier "value", lean False, ½u; the page holds no lean card, no lean record; no open early play |
| the NBA (eight games) | **no NBA play.** The floor's own log line: Wizards / Hornets / Jazz wait on a questionable key man; Pelicans, Raptors, Bulls, Suns score under 0; Clippers +286 are past +199. No Dog, no favorite play (Pacers -148: a thin edge is never a Lock) |
| the NBA floor's judge | **did not act - no 20th play.** Still 6-13 at 19 of 20 |
| the 🗓️ second-night hold | nobody to hold again: none of today's 16 NBA teams played on Christmas. **Tomorrow (12/27) is its first real night** - eleven teams are on a second night (Wizards, Hornets, Nets, Magic, Jazz, Trail Blazers, Pistons, Hawks, Pacers, Clippers, Grizzlies); no prices on file yet |
| the 8 AM goalie page | answered 403 on the 8 AM run (the board never waits on it - the last saved page stood, 0 confirmed); back at 16:08 (3 confirmed), 9 confirmed by 18:03 |
| the pick check / slate check | 2 checked, 0 held; 26 games / 26 looked at / no problems. One note: a home line dropped from the Minnesota card at a neutral site (right) |
| the card audit | 2 cards, quality 100; ONE standing problem - **SHORT CARD, Minnesota: 4 fact lines** ("little going for it but the price" - true, see below) |
| tennis | the Odds API key still answers 401 (the standing open item) |

### The cards, line by line (`shown_out.txt`)

* **Red Wings +114** - under the pick "Red Wings outshoot teams by 4 a night this year. Predators get outshot by 1." Nine
  body lines, every one a count or a score for our side. The two goalie lines with a save % (Postava, Saros) are held
  off the page until the goalie page confirms each man (the render check's two catches in the run log - as built).
  Bottom line: "Half a unit on Red Wings. Thin edge, tread lightly." - the size, in the owner's own words.
* **Minnesota +150** - under the pick "last time out UCF took a 47-28 L to Colorado" (the page's better-team check passed it). Four body lines: the scoreboard (24 allowed to UCF's 27), third down, 4 of 5 one-score games won -
  and **"🕐 Body-clock problems for UCF — they're off their home time zone."**

### Bug - 🕐 "body clock" was a named reason at a neutral site, on a one-hour gap

The game is a bowl in Tempe. UCF are two time zones from home, **Minnesota one**. The factor behind the reason is the
zones THEY crossed minus the zones WE crossed; the reason fired on any gap at all (0.05 of a factor that moves in thirds)
and never asked whether the game is on anybody's home floor. So "one hour more than us" read as jet lag, the card said
"they're off their home time zone" about a game we flew to as well - and it was the ONE named reason the floor's
fallback needs. (The 11/11 check fixed the same claim on a card - Milwaukee to Ann Arbor, one hour. The thin-air and
cold reasons got the same "a claim needs a real gap" fix on 11/19 and 11/12.) It is the first unit play that ever stood
on the body clock alone; nine posted legs carry the reason, all college, 2-6 with Minnesota open.

**Fixed, with S1 behind it (section 5):** for a game on / after the 12/27 Pacific day "opponent's body clock is off" is
a named reason - and so a card line, and a reason a floor play can stand on - **only on a true home floor, and only when
the visitor crossed two or more time zones more than we did** (`sports.TRAVEL_REASON_FROM` / `TRAVEL_REASON_MIN` /
`travel_no_reason`, in `_reasons`; None = as before). The weight in the read is untouched. **The posted Minnesota pick
stays as posted and graded**, its card as written (the line is true as far as it goes).

### The daily floor live (`floor_live_out.txt`) - a read, not a study

12-9, +2.83u on 21 graded (two open today). The regular floor play 10-9; the fallbacks 2-0 (UMBC, FDU); a dog score
under 0 5-2; the line move as the only named reason 2-2. Nothing in it says the floor leaks. Sized on Monday.

## 2. Yesterday (12/25): 0-1, -0.5u

`yday.py 2026-12-25` -> `yday_out.txt`; `yday_box.py` -> `yday_box_out.txt`.

| play | result | the close |
|---|---|---|
| Rams +166 ½u (the daily floor; posted 16:00 UTC) | LOST - Seahawks 20, Rams 13. 7-3 Rams after one, 10-10 at the half and after three, outscored 10-3 in the fourth; the Rams gave it away twice, the Seahawks never | closed +170 - **0.6 points worse than the close** |

**What the engine read:** the weighed read 34.1% against 37.6% the price needs (a floor play is a thin edge by design),
dog score -2.57 (the day's one play may sit under 0), three named reasons - the line move, "opponent missing key
players: RB Zach Charbonnet", "the Seahawks the more banged-up side, 2 regulars out to 1".

**Two of the three reasons were false by the kick.** The 8 AM feed (ESPN alone) had Charbonnet and CB Josh Jobe OUT.
Both were **active** - the game-day check caught it and the card said so ("🔄 Update: Zach Charbonnet is active for the
Seahawks - he's not out."), and the price ran from +164 to +178 that afternoon. The line under the
pick - "the Seahawks gotta play without RB Zach Charbonnet" - stood wrong until the game-day check. **Was the pick right by its
rules: yes** - the line move alone is a named reason, so the play goes up either way; the read loses about a point.
**Was the input right: no.** That is S2 (section 5).

Pick audit: no flags; the card check's two catches were the 4th-down line (fixed 12/25) and a line said twice.

## 3. The lead tracker

`lead_tracker.py` -> `lead_tracker_out.txt`; `lt_crossed.py 2026-12-25` -> `lt_crossed_out.txt`; `lt_judges.sh` ->
`lt_judges_out.txt` (no change from 12/25).

* **Nothing at a stated judge.** Crossed a round mark, none its judge: the bold 4th-down dog 16-24 (+6.6%) and the
  timid 4th-down dog 12-28 (-13.1%) at 40 (no judge stated - the direction the weight reads); the NBA dog in an
  East-West game in the East's building 8-17 at 25 (its judge is 100); the NBA small favorite with both teams on a
  back-to-back 10-11 at 21 and the NBA dog against a favorite whose top three went 38+ minutes 8-12 at 20 (leads, no
  judge size).
* **The NBA floor: 6-13 at 19 of 20** - no 20th play today either; the judge acts by itself when it comes.

## 4. The 🗓️ second-night hold

Nothing to hold on 12/25 or 12/26 (`second_night_out.txt`). **12/27 is the first real night**: eleven teams play the
second night of a back-to-back. The check tomorrow: a "🗓️ second night: ... waits for its report" line for every one of
them that is a dog at the 8 AM board, each back on the rows inside four hours of its own tip at its morning price.

## 5. The day's reads

Two, both off what the board and yesterday's loss showed. Every other candidate was checked against SPORTS_FINDINGS
first and is answered (the flipped favorite 12/17, the dog a notch under even money 12/22, the Christmas break
12/2, the bowls and the opt-outs 11/29 / 12/16-12/17, the floor's dogs under 0 and the play that stands on the line
move 11/17 / 12/10, the game after Christmas 12/24).

### S1 - the body-clock reason by the size of its gap, as the engine fires it (`s1_body_clock_gap.py`)

Never read: the 10/9 hockey, 10/10 college, 10/27 NBA and 11/19 NFL time-zone studies each read a named spot (a start
time, a direction); none read the engine's own factor by dose, and none at a neutral site. Every moneyline dog
+100..+350 at ESPN's close, 2018-26, five leagues, by how many more zones the other team crossed than the dog did.
About 70 cells, fixed before the run.

| the dog, the other team crossed ... more zones | all five leagues | college football | college hoops |
|---|---|---|---|
| none (the base) | 13,275 of 37,170 against 13,394.5, -5.3% | 1,071 of 3,099 against 1,063.4, -3.9% | 6,213 of 18,012 against 6,360.2, -7.1% |
| ONE | 1,807 of 4,787 against 1,779.7 (z +0.8), -2.7% (halves -6.5% / +0.2%) | 192 of 516 against 177.9 (z +1.3), +2.1% | 761 of 2,009 against 736.0 (z +1.2), -0.9% |
| TWO or more | 977 of 2,580 against 983.7 (z -0.3), -5.2% | 66 of 158 against 55.7 (z +1.7), +16.9% | 113 of 311 against 114.2, -6.8% |
| **at a NEUTRAL site, one** | 212 of 539 against 194.5 (z +1.6), +3.0% (halves -3.3% / +7.3%) | 20 of 56 against 19.0, -4.1% (halves -45.8% / +29.5%) | 182 of 462 against 167.6, +2.8% |
| **at a NEUTRAL site, two or more** | **66 of 211 against 77.3 (z -1.6), -21.3%** (halves -7.6% / -31.9%) | 4 of 19 against 7.3 | 57 of 170 against 62.0, -14.8% |
| a HOME dog, the visitor two or more | 911 of 2,369 against 906.4, -3.8% | **62 of 139 against 48.3 (z +2.5), +25.9%** (halves +41.4% / +21.6%) | 56 of 141 against 52.2, +2.7% (halves -26.1% / +15.0%) |

* **The body clock is in the price.** Across five leagues a gap of any size is the base. The reason only fires in the
  two college leagues (the fit's travel weight is 0.17 / 0.22 there; negative in the NFL, about zero in the NBA and
  hockey) - and there a gap of ONE zone is at its price, with the halves flipping.
* **At a neutral site it is no reason at all**: one zone is a coin, two or more runs UNDER its price in every league
  that has the games.
* **The one place the claim holds:** a college football home dog whose visitor crossed two or more zones (both halves
  up, z +2.5 among ~70 cells - the fit already carries it as its travel weight; no new weight, no tag).
* **The NFL runs the other way** (the home dog hosting a team two or more zones from home 59 of 202 against 75.0, both
  halves down) - that is the built 10/1 "the market over-penalizes the traveler" weight and the fit's negative travel
  weight, seen again. Nothing new.

**The call: the named reason is cut back to where it holds** - a true home floor, two or more zones (section 1's fix).
No weight, no size, no tag.

### S2 - a man the 8 AM report had "out" who played (`s2_out_then_played.py`) - a read of our own cards, not a bet

What is new: the 11/23 accuracy audit (134 of 138 "out" right) was before the game-day check existed; every posted
leg since carries the game-day word (`leg["gameday"]`). All the rows are NFL, all single-sourced (ESPN's feed alone).

| the men a posted NFL card had OUT at the post | sat | PLAYED |
|---|---|---|
| on OUR side | 10 | 0 |
| on THEIR side (the ones that argue for the pick) | 9 | **6** |

The six: Seahawks G Anthony Bradford and RB Jadarian Price (the Cowboys +225, 12/7), Ravens CBs Nate Wiggins and Keyon
Martin (the Steelers -144, 12/20), Seahawks CB Josh Jobe and RB Zach Charbonnet (the Rams +166, 12/25). Each time the
man was part of a named reason on the card ("the more banged-up side", "opponent missing key players"); each time the
play had another named reason and would have gone up anyway; the game-day check put the 🔄 line on the card. Jobe and
Wiggins were starters back from games missed (the snap counts: starters in 2 of their team's last 4).

**What it says:** the official word "out" plays 0 times in 100 (the 10/30 study), so the feed's row on these six was
not this week's official word. The side the error lands on is no accident - a pick is likelier on a team whose
opponent the feed has short-handed, so a wrong "out" across the way selects itself onto our cards. **What it cannot
say:** which rows are wrong (last week's word left standing, a man coming off injured reserve, a "doubtful" read as
out) - the raw status and the row's date were never kept, and no feed payload is on disk.

**The call: no rule on a guess about the feed - keep the row.** From now the injury parse keeps each row's own date
and every posted leg keeps the feed's raw status and date for each man it lists out (`leg["inj_said"]` -
`sports.inj_said` / `INJ_SAID`, `sd.INJ_NOTES` "date"). The next NFL card with an "out" who plays is read against the
team's last game the day it happens, and the rule is written on what it shows. The owner's rule already covers the
card ("a claim is said no stronger than its sources"; the pros' pre-game-day statuses are single-sourced and the
health line says so every hour); the game-day check stays the backstop.

## 6. Wired

* 🕐 the body clock as a named reason: a true home floor, the visitor two or more zones from home, from the 12/27 games
  (`sports.TRAVEL_REASON_FROM` / `TRAVEL_REASON_MIN` / `travel_no_reason`).
* 🩹 the feed's own row on every man a posted leg lists out (`sports.INJ_SAID` / `inj_said`, the parse's "date") - a
  stamp, nothing reads it yet.
* No weight, read, posted pick, price or size moved.

## 7. Next

The NBA floor's 20th play and its judge; the second-night hold's first real night (12/27); the first `inj_said` row on
an NFL card whose "out" plays; the first 🌙 night post; Monday's weekly review (the floor by fallback / score is on its
table); the Odds API key (401).

## 8. The CLAUDE.md bullet (written here, NOT added - paste it above "ONLY PRODUCTIVE STUDIES")

- 🕐 THE BODY CLOCK IS A NAMED REASON ONLY ON A TRUE HOME FLOOR, TWO ZONES OUT - AND 🩹 THE FEED'S ROW IS KEPT (12/26 daily studies; results/studies/daily_1226/README.md; tests test_daily_1226_* (two)): (1) Minnesota +150 ½u, the daily floor's fallback play of 12/26, went up on ONE named reason - "opponent's body clock is off" - at a bowl in Tempe: UCF two time zones from home, Minnesota one. The reason fired on any gap at all, a neutral site included. S1 (every dog +100..+350 at the close 2018-26 by how many more zones the other team crossed): the gap is in the price - one zone is the base in the two college leagues where the reason fires (192 of 516 against 177.9, 761 of 2,009 against 736.0, the halves flipping), at a NEUTRAL site two or more runs UNDER its price (66 of 211 against 77.3), and the one place the claim holds is a college football home dog whose visitor crossed two or more (62 of 139 against 48.3, both halves). FROM THE 12/27 GAMES "opponent's body clock is off" is a named reason - a card line, a reason a floor play can stand on - only on a true home floor and only when the other team crossed TWO OR MORE time zones more than we did (sports.TRAVEL_REASON_FROM / TRAVEL_REASON_MIN / travel_no_reason; None = as before). The weight in the read is untouched; the posted Minnesota pick stays. A claim needs a real gap - like the cold (11/12) and the thin air (11/19). (2) 🩹 The Rams +166 card of 12/25 said "the Seahawks gotta play without RB Zach Charbonnet" - the feed alone had him and CB Josh Jobe out at 8 AM, both were active at the kick. On every posted NFL leg with a game-day word the men listed out for OUR side sat 10 of 10, the men listed out for THEIR side PLAYED 6 of 15 (S2 - Seahawks 12/7 and 12/25, Ravens 12/20; a wrong "out" across the way selects itself onto our cards). The raw status and the row's date were never kept, so no rule is written on a guess: the parse keeps each row's date and every posted leg keeps the feed's row on each man it lists out (sports.INJ_SAID / inj_said, leg["inj_said"]) - the next one that plays is read against the team's last game and the rule is written on what it shows. (3) The Lightning +105 2u the 13:38 UTC preview had never posted - the price was -105 at the 8 AM pull, no dog any more; a preview is a dry run at that hour's price, never a promise.
