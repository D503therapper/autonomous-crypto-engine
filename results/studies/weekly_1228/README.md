# 12/28 - THE WEEKLY SIZING + EDGES REVIEW (the week 12/21 -> 12/27)

**The answer, plain.**

1. **A flat week: 13-11, -0.25u on 15.5u** (the board 11-9, -0.6u on 13u; the early box 2-2, +0.3u). The prices expected
   9.9 board wins and we won 11 (z +0.5). College hoops carried it - the spread stack 8-1, the slot dog and the altitude
   over 1-0 each; the dogs gave it back - the floors 0-5 at ½u, the ⭐ Knicks +105 at 2u, the 49ers -149 Lock.
2. **Since 10/25 the board is 102-104, +0.7u on 178.5u** (the prices expected 97.1 wins, z +0.7; a better number than
   the close on 75 of 183, a worse one on 46). With the early box 132-138, +0.3u on 229u. Break-even for nine weeks.
   Hockey +12.5u and college hoops +3.6u made it; football -14.1u and the NBA -1.3u spent it.
3. **No size moved.** Seven rules went in this morning for the 12/29 games (the three 12/28 studies) on rigs that already
   hold every game to 12/27 - there are no new games to re-ask them on. Every tier is inside two standard errors of
   its replay; the two real gaps (the NFL 3-12, college football 3-15) sit on kinds a dated rule already cut, capped
   or rebuilt.
4. **The queued question: the 🏀 NBA favorite play stays 1u.** 134-74, +11.4% on nine seasons, both halves up (+2.8% /
   +28.3%), 6 of 9 seasons, a random set of small NBA favorites as good 2 of 2,000, a point worse +9.5%. Not ½u (the
   extra half unit made money in both halves), not 2u (units_1228: the first half is flat).
5. **One rule wired, from the 12/30 Pacific games: at its judge the 🏀 NBA floor is not cut - it goes to the Dog's gate.**
   The floor is 6-13 at 19 of its 20 (a loss = "no more posts") the day after the owner's order that a kind is never
   cut. What is left on the floor under a dog score of 3 is a coin (171-244, -0.8%); the 3+ dog is +18%. So a fired
   judge narrows the floor to a 3+ dog at ½u instead of switching it off. A win on the 20th keeps the score of 0.
6. **One judge added (a log, nothing moves):** the NBA "favorite's next game is soft" -2 had no judge and its faded
   dogs are 30-48, +8.6% at 78 - at their price, not under it. It stays and is judged on fresh rows from 12/30 (at 60).

Test: `test_weekly_1228_at_its_judge_the_nba_floor_goes_to_the_dogs_gate_never_off_and_the_soft_next_fade_gets_a_fresh_judge`.

The rigs (nothing pulled, nothing re-built, no paid odds touched): `units_1228/ulib.py` over the rebuild's hockey /
college hoops rows and the winners study's AFTER rows for the NBA / the NFL / college football - the board the 12/29
rules build, every board day to 12/27 at the close. Halves: the NBA and hockey 2018-22 / 2023-26, football 2018-21 /
2022-26, college hoops 2024-25 / 2025-27. Live: `picks.json` + `early.json` + `clv_record.json`, read only.

| file | what it is |
|---|---|
| `s0_days` | the week day by day (Pacific game days) |
| `s1_live` | the week and the live record since 10/25 by size / kind / sport / price / the ⭐, with the close |
| `s7_live_tiers` | the dashboard's own ledger by tier, the 1u tier taken apart |
| `s2_drift` | live against the replay, cell by cell - luck or a real gap |
| `s9_season` | this season's rows ON the rigs against each cell's replay rate |
| `s3_nba`, `s3b_nba_home` | the NBA favorite play's size, the NBA floor after the gate of 3, the 12+ slate at home / on the road |
| `s4_judges`, `s5_tracker` | every quit rule and every tracker tag that crossed a round size this week |
| `s6_soft_next` | the two built NBA dog weights the dailies queued |
| `s8_cfb_floor` | the one kind on the rigs that loses in both halves - already off the board |

## 1. The week (`s0_days.out`, `s1_live.out`)

| Pacific day | the day |
|---|---|
| 12/21 | three stack plays won; ⭐ Knicks +105 2u and the NBA over lost - 3-2, -1.2u |
| 12/22 | five stack plays, Portland +104 1u, the ⛰️ over won; Buffalo -4.5 1u, Toledo +235 (early) lost - 7-2, +2.75u |
| 12/23 | 76ers +181 (the NBA floor) lost - 0-1, -0.5u |
| 12/24 | Eagles +6 won - 1-0, +0.5u |
| 12/25 | Rams +166 lost - 0-1, -0.5u |
| 12/26 | Pacers -134 1u won; Minnesota +150, Red Wings +114 lost - 1-2, -0.25u |
| 12/27 | the NBA over won; 49ers -149, Titans +131, Trail Blazers +105 lost - 1-3, -1.0u |
| **the week** | **13-11, -0.25u on 15.5u** |

By size: **½u 10-9, +0.1u · 1u 3-1, +1.6u · 2u 0-1, -2.0u.** By kind: the spread stack 8-1 +2.7u, the hoops slot 1-0
+1.0u, the NBA favorite play 1-0 +0.75u, the altitude over 1-0 +0.9u, the one-game pick 1-0, the NBA over 1-1; the
daily floor 0-4 -2.0u, the NBA floor 0-1, the Dog of the Day 0-2 -2.5u, the Lock 0-1, the exam scan 0-1. By sport
(board): college hoops 9-1 +3.7u, the NBA 1-3 -2.3u, the NFL 1-3 -1.0u, hockey 0-1, college football 0-1. Hockey -
the sport that pays - posted ONE play all week (the Christmas break and three days of floors only). The board got a
better number than the close on 6 of 17 and a worse one on 6 (the 49ers 4.7 points worse - the 12/28 Lock rule turns
that favorite away from 12/29).

## 2. Every size tier - live against the replay (`s2_drift.out`, `s7_live_tiers.out`, `s9_season.out`)

| size from 12/29 | what is in it | the replay at the close (flat; first half / held; a point worse) | the week | live since 10/25 (board) | against the price | against the replay | verdict |
|---|---|---|---|---|---|---|---|
| ½u | the floors, the long Dogs, every NFL play, the thin NBA Dog, the two-weight stack, the capped plays | 1,134-1,499, +3.7% (+3.5% / +4.1%; +1.2%) | 10-9, +0.1u | 68-59, +4.6u on 63.5u (its moneylines 39-41) | z +0.5 (moneylines) | z +0.1 | **stays** |
| 1u | the hockey favorite value play (new), the NBA favorite play, the hoops slot dog, college football Locks / long Dog, the 3+-weight stack, the ⛰️ over | 299-180, +15.1% (+4.5% / +23.4%; +13.0%) | 3-1, +1.6u | 18-26, -4.6u on 44u | z -0.3 | z -1.2 | **stays** |
| 2u | the gated hockey Dog / runner-up and the college football Dog at +100..+150 | 220-190, +18.2% (+17.0% / +18.8%; +15.6%) | 0-1, -2.0u | 16-18, +3.7u on 68u | z +0.2 | z -0.8 | **stays** |
| 3u | the 💎 max plays (new - the owner's order) | 50-30, +21.4% (+34.0% / +14.2%; +19.0%) | - | 0-1 at 3u; the two 💎s 1-3 at any size | hockey z -1.3, hoops -0.3 | hockey z -1.5, hoops -0.6 (four plays) | **stays - the quit rules read at 25** |

All four inside two standard errors of the replay: **luck, not a gap.** The 1u tier's 18-26 is mostly sizes that no
longer exist - the paused college football gap play 1-7 and re-sized kinds 5-9; the kinds that are 1u today are 29-26,
+3.2u since 10/25 (the board's own 14-14, +1.8u).

**Cell by cell** (since 10/25; z against the replay's rate for that cell):

| cell | live | the price expects | the replay | read |
|---|---|---|---|---|
| hockey Dog +100..+150 (2u) | 8-7, +4.0u | 6.9 | +13.1% | luck (z +0.1) |
| hockey runner-up +100..+150 (2u) | 3-1, +6.0u | 1.7 | +22.6% | luck (+0.9) |
| hockey favorite value play (1u from 12/29) | 15-3, +2.8u at ½u | 10.5 | +12.9% | over (+1.5) |
| hockey floor | 9-6, +2.7u | 6.6 | +1.3% | luck (+1.2) |
| college hoops dog slot | 18-14, +5.2u | 13.8 | +27.0% | luck (+0.2) |
| college hoops spread stack | 28-19, +2.8u | 24.6 | 56.9% covered | luck (+0.4) |
| NBA floor | 6-13, -2.1u | 7.9 | +3.3% | luck (-1.0) |
| NBA dogs, every kind | 9-20, -2.9u | 12.2 | +8.2% | luck (-1.6) |
| dogs +200..+350, every sport | 1-11, -8.3u | 3.6 | - | luck (-1.7); the 12/22 caps hold what is left at ½u |
| the 💎 hockey max play | 0-2, -5.0u | 0.9 | +23.6% | luck (-1.5) |
| **the NFL, every moneyline play** | **3-12, -5.1u on 8.5u** | 7.1 | +7.8% | **a real gap (z -2.5; -2.2 against the price)** |
| **college football, every moneyline play** | **3-15, -9.5u on 16u** | 7.3 | +16.4% | **a real gap (z -2.7; -2.1 against the price)** |
| the ⭐ (11/4 on) | 12-23, -10.3u on 54u | 15.9 | +13% flat | at the edge (z -2.0; -1.3 against the price) |

**The two real gaps are football, and both are already acted on.** College football's 15 losses: seven 🔍 gap plays
(paused 11/13), five home dogs the old read's home tilt waved through (the honest weighed check 11/14, the studies
gate 12/28), a Lock, a floor fallback (no fallback from 12/28), South Alabama. The NFL's 12: five ½u road floor dogs
(the floor's NFL dog needs a study part of 2+ from 12/29), four Locks (½u; no Lock 5+ over the close from 12/29),
three long dogs at +181..+263 (the 12/22 cap's ½u). Every football kind sits at ½u except the college Dog / Lock,
whose season is two bowls from done. Nothing left to size down; a sport is never cut. **The ⭐** has been only a label
on the day's biggest bet since 11/24 and never raises a play ½u by its own size since 12/23 (the Knicks +105 of 12/21
was the last of that raise) - its record is the 2u tier's record.

**This season on the rigs themselves** (`s9_season.out` - the rows the live board never posted are in here too): the
1u tier 39-19, the 2u tier 16-16 (+9.6%), the 3u tier 5-3 - at or over their replay. **The ½u tier is 71-120, -14.7%
(z -2.5 against its replay, -1.4 against the close)**, three cells: the NBA Dog at the new gate 3-10, the NFL floor
6-21, the hockey floor 11-20. The rigs are one-league boards (they post more floor plays than the live board does) and
live the board's ½u plays are +4.6u - but this is the tier to watch. It is the smallest size we have and it is where
this season's losses are; that is what a ½u is for.

## 3. Every edge against the price and the close (`s1_live.out`, `s4_judges.out`)

| kind (since 10/25) | W-L | units | the prices expected | beat the close (worse) | judge |
|---|---|---|---|---|---|
| the college hoops spread stack | 28-19 | +2.8u | 24.6 | 10 of 26 (5) | 47 of 100 (off under 52.4%); the 1u plays 0-1 of 30 |
| the college hoops dog slot | 18-14 | +5.2u | 13.8 | 14 of 31 (11) | 32 of 50 |
| favorite value plays (hockey 15-3) | 17-5 | +3.3u | 12.4 | 9 of 22 (3) | - |
| the daily floor | 12-12 | +1.3u | 10.5 | 11 of 24 (7) | - |
| the Dog of the Day | 10-17 | +1.9u | 11.5 | 8 of 27 (8) | - |
| the NBA floor | 6-13 | -2.1u | 7.9 | 10 of 19 (5), +1.0 pts | **19 of 20 - section 5** |
| the runner-up dog (hockey / NFL since 11/13: 3-1) | 4-6 | +4.4u | 4.2 | 4 of 10 (2) | 4 of 20 on the leagues it posts in |
| the Lock | 2-5 | -2.5u | 4.1 | 4 of 7 (3) | - |
| the 🔍 gap play (hoops 0-3) | 1-10 | -10.1u | 4.4 | 3 of 11 (2) | hoops 3 of 50; football paused |
| the 💎 hockey max play | 0-2 | -5.0u | 0.9 | 1 of 2 | 2 of 25 |
| the 💎 college hoops max play | 1-1 | -0.6u | 1.2 | 1 of 2 | 2 of 25 |
| the NBA favorite play | 2-0 | +1.6u | 1.1 | same number twice | - |
| ⛰️ the altitude over | 15-12 | +1.4u | 14.3 | 17 of 27 (8), +0.5 pts | 27 of 50 |
| 🏀 the NBA over, main guys out | 4-2 | +0.8u | 3.1 | 1 of 6 (1) | 6 of 40 |
| 🏀 NBA opening line | 3-5 | -1.5u | 3.7 | - | 8 of 20 |

By sport (board): hockey 35-20 +12.5u (z +2.2 against the prices), college hoops 49-37 +3.6u (+1.6), the NBA 11-20
-1.3u (-0.9; a better number than the close on 16 of 31), the NFL 4-12 -4.6u, college football 3-15 -9.5u. By price:
favorites 21-9 +1.7u, +100..+150 39-48 -1.9u, +151..+199 12-17 +6.0u, +200..+350 1-11 -8.3u, spreads 29-19 +3.3u.
The board still gets the better of the closing number (+0.43 points a pick); the early box does not (-0.47, 21 of 44) -
its dogs past +200 are 0-9 and its totals carry it (22-14).

## 4. The queued question - the 🏀 NBA favorite play at 1u (`s3_nba.out`; the 12/27 daily's S2)

units_1228 asked 2u and said no. The 12/27 daily read the play's POOL (+4.4%) and left the 1u to this review.

| | record | first half / held | seasons | placebo | a point worse |
|---|---|---|---|---|---|
| the favorite play as it posts | 134-74, +11.4% (z +2.6) | 82-56 +2.8% / 52-18 +28.3% | 6 of 9 | 2 of 2,000 | +9.5% |
| every NBA favorite -150..-101 (its pool) | 1,602-1,460, -5.7% | -5.6% / -6.0% | 0 of 9 | | |
| every NBA ½u play (the tier under it) | 469-607, +3.6% | +2.8% / +4.9% | 5 of 9 | | +1.2% |
| ESPN's open, 2023 on | +38.2% on 70 (the close +28.3%) | | | | |

| the NBA board with the play at | units | first half / held | worst stretch |
|---|---|---|---|
| ½u | +31.2u on 642u | +11.1u / +20.1u | -16.0u |
| **1u (today)** | **+43.0u on 746u** | +13.0u / +30.0u | **-18.1u (x1.13)** |
| 2u | +66.6u on 954u | +16.8u / +49.8u | -23.0u |

**1u stays.** The step from ½u clears the bar: the added half unit made +1.9u / +9.9u in the two halves, 6 of 9
seasons, a placebo of 2 in 2,000, still +9.5% a point worse, the worst stretch x1.13. Its first half only matches the
½u tier (+2.8% both), which is why 2u is not earned - one good half is a 1u, not a 2u. Home / road and the price
split nothing (placebos 500+). Live 2-0. Not re-asked without new games.

## 5. The NBA floor at its judge (`s3_nba.out`) - WIRED

The 11/12 judge: 20 graded under 35% won = no more posts. Live 6-13 at 19: the 20th decides (7-13 stays, 6-14 off).
The owner, 12/27: a kind is never cut - "a kind whose cells lose goes to ½u at its best-cell gates". The two rules
meet on the next NBA floor play, so the call is made now.

| the NBA floor on the rig (the gate of 3 in) | record | first half / held | seasons | placebo |
|---|---|---|---|---|
| every play (a dog score of 0..3) | 171-244, -0.8% (a point worse -3.2%) | -5.0% / +6.9% | 4 of 9 | 521 of 2,000 |
| score 0..1 | 67-93, +0.9% | +0.9% / +0.9% | 4 of 8 | |
| score 1..2 | 58-73, +4.6% | +5.2% / +3.5% | 5 of 9 | |
| score 2..3 | 46-77, -8.1% | -20.3% / +22.5% | 5 of 9 | |
| home / road | +3.9% / -3.8% | road -10.6% / +8.1% | | 750 / 1,204 |
| +100..+150 / +151..+199 | -1.0% / -0.6% | | | |
| **the day's best NBA dog at 3+ (the Dog's cell)** | **132-134, +18.0%** | **+12.5% / +31.9%** | **7 of 9** | **2 of 2,000** |
| the floor's money at ½u | -1.8u on 207.5u | -6.7u / +5.0u | 4 of 9 | worst stretch -24.2u |

- The floor under 3 is a coin: not a loser in both halves (so nothing here cuts it today), not a winner either, and
  no band inside it holds up or down in both halves. Its live 6-13 is luck against that coin (the prices expected
  7.9, z -0.9; a better number than the close 10 of 19, by a point on average).
- Its best cell is the one the 12/28 study found: a dog score of 3+. On the live board that dog is the Dog of the Day
  unless another sport's dog is - then it rides the NBA floor.
- **WIRED from the 12/30 Pacific games** (`sports.NBA_FLOOR_JUDGE_GATE_FROM` / `NBA_FLOOR_JUDGE_GATE` 3.0 /
  `nba_floor_judged`; None = the judge as written): once `nba_floor_quit` is true the floor is NOT off - it posts
  only a dog at a score of 3 or better, ½u, one a day, every other floor rule as built; the run log names a dog it
  turned away ("at its judge the NBA floor takes only a dog at 3 or better"). A floor that wins its 20th keeps the
  score of 0. The record keeps counting: back at 35% the score of 0 returns by itself.
- What it costs if the judge fires: about 46 coin-flip ½u plays a season. What it keeps: an NBA play on the days the
  engine has a real dog and another sport holds the Dog spot.

## 6. The tracker (`s5_tracker.out`, `s4_judges.out`, `s6_soft_next.out`)

64 tags crossed a round size this week. The daily runs read each on its day; this is the week's roll:

- **At a stated judge:** the NBA "top-minutes man sat" -1 (60: 19-41, -6.6% - between its two bars, **it stays**,
  the 12/28 daily); the college road dog in a league game before New Year (40: 13-27, -19.7% - the lead said the
  dog wins; **dead**, closed on 12/23); the hockey goalie lead's CONTROL reached 100 (42-58, +2.4%) while the lead
  itself is 13-26 at 39 - its judge reads both at 100, **no action**.
- **On their way, none at its size:** the NBA dog facing a team that shuts the paint 12-28, -19.0% at 40 of 60
  (holding); the NBA dog that shuts the paint 12-18, +8.8% at 30 of 60; the NBA second-night -1 8-22, -15.1% at 30 of
  60; the weak building's visitor getting points 26-13 at 39 of 100 (the home side laying them 13-27); the hot hockey
  dog's old tag 19-11 (its fresh-rows judge started 12/28); the hockey home side whose home margin lags 24-16 at 40
  of 60 (a fade that is not fading - a lead, no weight).
- **The board's judges:** the NBA floor 19 of 20 (section 5); the stack 47 of 100 at 59.6% covered; the hoops slot 32
  of 50 at +13%; the altitude over 27 of 50 at +5%; both 💎s 2 of 25; the runner-up dog 3-1 on the leagues it still
  posts in (its judge has counted hockey / the NFL only since 11/17).
- **A built weight with no judge - the NBA dog whose FAVORITE's next game is soft (the 10/28 -2):** 30-48, +8.6% at
  78 (the prices' break-even 28.7 wins, z +0.3) where the study had those dogs at -11% / -25% / -18%. Against the
  study's own rate that is z +1.3 - inside two, so it is not overturned; the rig cannot replay it (the next game is
  not on its rows). **It stays and gets a judge on fresh rows** (the 12/27 rule on the hot hockey dog):
  `sports_leads.NBA_SOFT_NEXT_JUDGE_TAG`, games from 12/30, at 60 graded - over +5% = the -2 comes off, -10% or worse
  = it stays for good, between = again at 120. A log; no read, pick or size moves.
- **The 12/24 note - the NBA dog on a 12+ game slate, home against road** (live 39-54, +17.9%; the home half 10-29,
  the road half 29-25): on nine seasons the home half is +3.8% (+5.5% / +2.4%) and the road half +9.0%; the ones the
  board posts 20-19 at home and 25-21 on the road. No split. It is this season's NBA home dogs as a whole - every
  one at the close 52-113, -13% against 83-123, +12% on the road (`s3b_nba_home.out`; the nine-season line is -4.1% /
  -3.0%). One season's bounce: **nothing moves.**

## 7. The one kind on the rigs that loses in both halves (`s8_cfb_floor.out`)

units_1228's tier table carries one kind down in both halves: the daily floor's college football dog, 49-93, -13.3%
(-20.1% / -10.1%, 2 of 9 seasons up, a point worse -15.5%). Every one of the 142 is a FALLBACK - a dog the floor
skips and posted only because the one-league board had nothing else (on a true home field 17-51, with a study part
under 2 30-69). **It is already off the live board: no forced fallback play since the 12/28 games**
(`FLOOR_FALLBACK_OFF_FROM`); the rig rows do not model that. Nothing to wire - this is the number behind that rule.
(The bowls are the one place it paid - neutral site 21-20, +28.8% - and they are not a reason to bring the fallback
back: 41 games.)

## 8. What was not re-asked, and why

The rigs hold every game to 12/27 and the three 12/28 studies read them this morning. Not re-run: the NFL Dog on its
studies at ½u, the NFL Lock 5+ over the close, the NBA Dog gate of 3 (this season 3-10 on the rig, z -2.3 against its
replay rate and -1.5 against the close - the gate was read off rows that include those 13; it is ½u and its graded
bets under the new gate are the next read), the 3u max plays (the owner's order), the hockey favorite value play at
1u, the eleven size-ups units_1228 refused. The spread stack's replay rows are not on this machine; live it is 28-19
and its judges are by count.

## Wired (from the 12/30 Pacific games)

| switch | what it does | None = |
|---|---|---|
| `sports.NBA_FLOOR_JUDGE_GATE_FROM = "2026-12-30"`, `NBA_FLOOR_JUDGE_GATE = 3.0` (`nba_floor_judged`, in `post_board`) | at its judge the NBA floor posts only a dog at a score of 3+, ½u - never off | the 11/12 judge as written (off) |
| `sports_leads.WEEKLY_1228_FROM = "2026-12-30"` (`NBA_SOFT_NEXT_JUDGE_TAG`) | the soft-next -2's judge on fresh rows - a log | no new tag |

The suite's `__main__` sets both to None for the older tests; the new test switches them on.

## Not verified live

- The NBA floor has not played its 20th: neither branch has run on a real board. The check is the run log - a
  "🏀 NBA floor: ... sits out - ... at its judge" line after a 6-14, or the floor posting as before after a 7-13.
- The new tag has no row yet (the first NBA board of 12/30 writes one when a favorite's next game is soft).
- Nothing in this review was read on a live ESPN payload; every number is the files' and the rigs'.

## Proposed CLAUDE.md bullet (NOT added - paste it above "ONLY PRODUCTIVE STUDIES")

- 🏀 AT ITS JUDGE THE NBA FLOOR GOES TO THE DOG'S GATE - A KIND IS NEVER CUT BY ITS QUIT RULE (12/28 - THE WEEKLY FABLE SIZING + EDGES REVIEW; results/studies/weekly_1228/README.md, SPORTS_FINDINGS "12/28 - THE WEEKLY SIZING + EDGES REVIEW"; test test_weekly_1228_*): the week 13-11, -0.25u on 15.5u; the board since 10/25 102-104, +0.7u on 178.5u; every size tier inside two standard errors of its replay, the two real gaps (the NFL 3-12, college football 3-15) on kinds a dated rule already cut, capped or rebuilt - NO SIZE MOVED. (1) THE 🏀 NBA FAVORITE PLAY STAYS 1u (the 12/27 queued question: 134-74 +11.4% on nine seasons, +2.8% / +28.3%, 6 of 9 seasons, placebo 2 of 2,000, a point worse +9.5%, the worst stretch x1.13 - not ½u, not 2u; never re-ask without new games). (2) FROM THE 12/30 GAMES (sports.NBA_FLOOR_JUDGE_GATE_FROM / NBA_FLOOR_JUDGE_GATE 3.0 / nba_floor_judged, None = the 11/12 judge as written): when the NBA floor's judge fires (20 graded under 35% won - it stood 6-13 at 19) the floor is NOT off - it posts only a dog at a score of 3 or better, ½u, one a day; a floor that stays at 35%+ keeps the score of 0. The rig: the floor under 3 is a coin (171-244, -0.8%, -5.0% / +6.9%, 4 of 9 seasons, no band inside it up or down in both halves), the day's best NBA dog at 3+ 132-134 +18.0% (+12.5% / +31.9%, 7 of 9 seasons, placebo 2 of 2,000). This replaces "under 35% won = no more posts" in the NBA floor's judge. (3) ⚖️ THE NBA "FAVORITE'S NEXT GAME IS SOFT" -2 STAYS AND HAS A JUDGE ON FRESH ROWS (its tag 30-48, +8.6% at 78 - the faded dogs at their price; sports_leads.WEEKLY_1228_FROM / NBA_SOFT_NEXT_JUDGE_TAG, games from 12/30): at 60 graded over +5% = the -2 comes off, -10% or worse = it stays for good, between = again at 120. NOT RULES, not re-studied: the NBA dog on a 12+ game slate has no home / road split on nine seasons (+3.8% / +9.0%; this season's NBA home dogs are 52-113 as a whole); the daily floor's college football fallback dog (49-93, -13.3%, both halves) is the number behind "no forced fallback play" - already off. THE WATCH: the ½u tier on this season's rig rows is 71-120 (the NBA Dog at the gate of 3 3-10, the NFL floor 6-21, the hockey floor 11-20) - read each at the next Monday review on graded bets, never re-cut on the same rows.
