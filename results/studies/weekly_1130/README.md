# 11/30 - THE WEEKLY FABLE SIZING + EDGES REVIEW (the week 11/23 -> 11/29)

**The answer, plain.**

1. **No size moved.** Every tier holds on the replay and the live record is inside it. Nothing earned a bigger size,
   nothing lost one. No posted pick, price or units changed.
2. **A good week:** board 17-10, +7.2u on 24.5u; with the early box 19-13, **+5.6u on 29u**. Since 10/25 the board is
   57-51, +15.2u on 98.5u (+15.4%).
3. **One real bug found and fixed - a price on the wrong team.** ESPN turns a neutral-site game's two teams round
   (home <-> away) hours after it first lists it - 14 college hoops games in the four days of Thanksgiving week - and
   in all six with a price in both looks **the price stayed in its slot**: at the 8:51 AM run on 11/26 the engine read
   "Maryland -192 / San Diego St +160"; the final file says San Diego St -218 / Maryland +180. Two of our posted picks
   (Illinois St +100, Liberty +100) sat on re-listed games. Fixed at the root, facts only (section 6).
4. **A correction to the open question:** a ⭐ on a college hoops read-4 slot dog does NOT stay 1u today - at +150 or
   shorter the 11/17 rule makes it **2u** (Illinois St +100 on 11/24: 1u -> 2u, won). The numbers say 1u is the honest
   size; it is the owner's call (section 5).

## 1. The week (`s0_days.out`, `s1_live.out` - picks.json + early.json)

The day counts in the brief are right **for the board**; they leave out 11/23 and the early box.

| Pacific day | board | early box | the day |
|---|---|---|---|
| 11/23 | 6-0, +6.83u | - | 6-0, +6.83u |
| 11/24 | 2-1, +2.01u | - | 2-1, +2.01u |
| 11/25 | 1-2, -2.04u | ⛰️ Over 150.5 won, +0.91u | 2-2, -1.13u |
| 11/26 | 0-1, -0.50u | - | 0-1, -0.50u |
| 11/27 | 5-0, +5.36u | - | 5-0, +5.36u |
| 11/28 | 2-5, -4.35u | ⛰️ two overs lost, 🏀 NBA over won: -1.57u | 3-7, -5.91u |
| 11/29 | 1-1, -0.09u | ⛰️ Over 161.5 lost, -1.00u | 1-2, -1.09u |
| **the week** | **17-10, +7.22u on 24.5u** | 2-3, -1.65u on 4.5u | **19-13, +5.58u on 29u (+19%)** |

By size (board): ½u 11-6 +3.9u, 1u 3-1 +2.3u, 2u 3-3 +1.0u. By kind: the college hoops slot 7-2 +3.8u, the spread stack
5-3 +0.8u, the NBA floor 3-2 +1.1u, the hockey Dog 2-0 +5.0u, the 💎 0-1 -2.0u, the Lock 0-1 -1.0u, the floor 0-1 -0.5u.

## 2. Every size tier - live against the replay (`s2_tiers.out`)

The replay board was **re-built this week on today's code** (2023-10 -> 2026-11-29, the close; last week's rows were
not on this machine): 1,214 unit plays, **576-508, +14.0% flat (train +10.6% / held +19.7%), 4 of 4 seasons, a point
worse than the close still +11.5%**. On today's sizes: +63.9u a year, ROI +17.4%, worst stretch -18.4u.

| size today | what is in it | the replay (flat; train / held; a point worse) | the week | live since 10/25 | live vs the replay |
|---|---|---|---|---|---|
| ½u | the floor, the NBA floor, favorite value plays, long Dogs, the NFL Lock, the road read-3 hoops dog | 302-295 +9.0% (+5.2% / +16.3%; +6.6%) | 11-6 +3.9u | 34-25, +6.1u on 29.5u | inside (z +0.8) |
| 1u | the hoops slot at read 4, the NBA favorite play, the 🔍 play, college football Locks / long Dog | 93-65 +18.1% (+16.5% / +21.2%; +15.7%) | 3-1 +2.3u | 11-19, -5.8u on 30u | under, inside two (z -1.8; was -2.6) |
| 2u | the hockey / football Dog at +100..+150, the short hockey runner-up, the hoops slot at read 5+, the 💎, the ⭐'s raise | 181-148 +21.0% (+18.5% / +24.4%; +18.3%) | 3-3 +1.0u | 12-6, +17.9u on 36u | inside (z +1.1) |
| all | | 576-508 +14.0% | 17-10 +7.2u | 57-51, +15.2u on 98.5u | inside (z -0.1) |

The sizes step the right way: the bigger the size, the better the bet, in both halves.

**The drift** (about 30 lines read). Outside two standard errors: college football z -2.2 (3-13: eight of them the 🔍 gap
plays, paused 11/13) and hockey ½u z +2.1 (15-5 - running HOT against a replay edge of about +5%; no size on it).
Watches inside two: the 1u tier (-1.8), dogs +200..+350 (1-6, z -1.9), the hoops slot at read 5+ (1-3, z -1.5), NBA ½u
(5-11, z -1.3). Nothing new to cut - every losing line is a group a dated rule already cut.

Live since 10/25 by sport: hockey 24-11 +16.1u, college hoops 18-9 +6.3u, NBA 9-13 +2.3u, NFL 3-5 -1.6u, college
football 3-13 -8.0u. By price: favorites 12-5 +0.6u, +100..+150 28-27 +12.7u, +151..+199 9-10 +3.6u, +200..+350 1-6
-3.3u, spreads 7-3 +1.7u. Early box since 10/25: 16-24, -4.0u on 28.5u.

**By kind on the replay** (today's code) - the ones that carry a size:

| kind | size | the replay | train / held |
|---|---|---|---|
| the hockey runner-up dog, short | 2u | 39-25 +39.1% | +43.3% / +32.6%, 4 of 4 |
| the hoops slot, read 5+ | 2u | 18-15 +34.2% | +32.8% / +41.6% |
| the 💎 cell | 2u | 14-9 +35.8% | 5-4 / 9-5 |
| the hockey Dog +100..+150 | 2u | 81-87 +6.4% | +2.4% / +12.5% - the thinnest 2u (known since 11/17) |
| the NBA favorite play | 1u | 49-19 +24.2% | +13.9% / +43.0% |
| the hoops slot, read 4 | 1u | 32-32 +21.8% | +27.4% / +7.7% |
| the 🔍 hoops gap play | 1u | 8-13 -16.6% | -22.0% / -5.9% - 21 plays; the 8-season rig has the pool up (+25% on 87 at a read under 4); live 0 graded; a watch |
| the NBA floor | ½u | 79-80 +18.9% | +22.0% / +12.1%; the rig's own last seven weeks 8-14 |
| hockey favorite value play | ½u | 94-64 +1.9% | -0.4% / +5.7% |
| the floor's hockey dog | ½u | 34-46 +2.0% | -11.6% / +35.6% |

The 💎 on this week's rebuild reads 14-9 (last week 17-14): the 11/24 "gives the puck away on the road" weight - fit on
these same seasons - moved eight games (3-5) under the 8. A random draw of the short hockey Dogs does as well 212 of
2,000. That is not a clean test and not a reason to re-open the size: 2u stands.

## 3. Every edge against the price and the close (`s1_live.out`, clv_record.json)

Since 10/25 the board beat the close on 39 of 100, worse on 24, the same on 37 - **+0.55 points a pick**.

| kind | W-L | units | beat the close (worse) | points a pick |
|---|---|---|---|---|
| the Dog of the Day | 9-6 | +12.9u | 2 of 15 (4) | -0.24 |
| the college hoops slot | 10-6 | +4.1u | 9 of 16 (5) | +0.7 |
| the floor | 8-7 | +1.5u | 6 of 15 (5) | +0.19 |
| favorite value plays | 10-4 | +1.3u | 5 of 14 (2) | +0.36 |
| the NBA floor | 5-8 | -0.2u | **8 of 13 (3)** | **+1.98** |
| the runner-up dog | 3-5 | +4.1u | 3 of 8 (1) | +0.60 |
| the 🔍 gap play | 1-7 | -5.1u | 1 of 8 (2) | -0.15 |
| the Lock | 2-3 | -1.5u | 4 of 5 (1) | +1.58 |
| the spread stack | 7-3 | +1.7u | spreads: 3 moved, all our way | - |
| ⛰️ altitude over (early) | 2-5 | -3.2u | **6 of 7 (1)** | +1.07 on the number |
| 🏀 NBA over (early) | 3-1 | +0.8u | 0 of 4 (1) | - |
| the ⭐ (11/4 on) | 8-12 | -1.4u on 32u | 8 of 20 (3) | +0.47 |

- **The NBA floor is losing while beating the close by two points a pick** - bad luck so far, not a bad number. Its
  judge reads at 20 graded (13 now).
- **The ⛰️ altitude over** is 2-5, -3.2u and took a better number than the close on 6 of 7. Judged at 50 (7 now). Not
  re-studied.
- **The hockey "close" is soft** (`peek_tape.out`): on our November line tape a hockey moneyline moved inside the last
  6 hours in 39% of games (NBA 85%, NFL 79%), and 19 of our 35 hockey picks "closed" at the price we posted. The feed we
  tape hockey from goes quiet early - hockey's beat-the-close numbers say less than the other sports'. Not a pick
  problem; said so the hockey rows above are read with it.
- Since 11/22 the ⭐ is 3-3, +2.0u on 11u.

## 4. The quit rules (`s4_judges.out`)

| play | graded / judged at | record | rule |
|---|---|---|---|
| 💎 hockey max play | 2 / 25 | 0-2, -5.0u | off under 44% won |
| the runner-up dog | 10 / 20 | 3-7, +3.1u (30% won) | off under 35% won - **under the line now**; the two 2u winners carry the units |
| the NBA floor | 13 / 20 | 5-8, -0.2u (38%) | off under 35% won |
| the hoops spread stack | 10 / 100 | 7-3, +1.7u | off under 52.4% covered |
| the hoops dog slot | 16 / 50 | 10-6, +4.1u | off under -5% |
| 🏀 NBA opening line | 8 / 20 | 3-5, -1.5u | off under 40% won |
| ⛰️ altitude over | 7 / 50 | 2-5, -3.2u | off under -5% |
| 🏀 NBA over | 4 / 40 | 3-1, +0.8u | off under -5% |
| 🌍 Europe under | 3 / 15 | 3-0, +1.4u | off under 50% |

None has reached its sample. Each reads at its own number, never before.

## 5. The ⭐ on a college hoops read-4 slot dog (`s3_star.out`, `peek_slot.out`)

**What the engine does today.** A read-4 slot dog is 1u by its own size. When it carries the ⭐ and its price is +150
or shorter, `sports.best_2u_ok` ("a play that is 1u+ by its own size") stamps it **2u**. It happened once: Illinois St
+100 on 11/24 (read 4.0, posted 2u, won). Past +150 it stays 1u (Nicholls +195, 11/22).

**What the replay says.**

- The raise was never sized on this. On three seasons of today's-code boards the ⭐'s 2u landed on a read-4 hoops dog
  **zero times** - a hockey Dog or a read-5 dog was always the bigger play. It is a live-only case, on days with no 2u
  play on the board (Thanksgiving week's light hockey slates).
- The cell a 2u would have to be earned on - the read-4 slot dog at +100..+150: **24-18 +26.3% (train 19-13 +32.5% /
  held 5-5 +6.3%)**. A random same-size draw of the board's 1u plays does as well **609 of 2,000**; of its 2u plays, 639
  of 2,000. On the 8-season hoops rig (11/17) the read-4 band is 140-166 **+3.9% (train -1.6% / held +16.6%)** and a
  quarter of Kelly on its low end is 0.7u. The two rigs' halves point opposite ways. Nothing shows it wins more than
  the 1u plays beside it.
- The ⭐ adds nothing to it (11/22: no way of choosing the ⭐ finds a better bet than the rest of the board).
- The whole 1u -> 2u raise under today's "biggest bet first" ⭐: 10 plays in three seasons, the added units +36.6%
  (train 4-2 +14.7% / held 4-0), a random 1u play at +150 or shorter as good **671 of 2,000**. The ½u Lock / Dog -> 2u
  half of the raise is 14 NBA Dogs, 10-4.

**The options** (the board's money, units a year; today +63.9u, worst stretch -18.4u):

| option | units a year | worst stretch | note |
|---|---|---|---|
| today (2u on the ⭐'d read-4 dog at +150 or shorter) | +63.9u | -18.4u | on the replay it never fires; live 1-0, +1u more than at 1u |
| **the ⭐'d read-4 dog keeps its 1u** (recommended) | +63.9u | -18.4u | no replay money either way; the size then says what the read says |
| the ⭐ never raises any 1u play (Lock / Dog raise stays) | +62.7u | -18.4u | -1.2u a year |
| every read-4 dog at +150 or shorter 2u | +67.5u | -21.9u (x1.19) | the added units +32.5% train / +6.3% held, placebo 609 - **not earned** |

A size is a confidence signal: by everything on file a read-4 dog is a 1u bet, and the ⭐ does not make it a better
one. The change is one line in `sports.best_2u_ok`. Not wired - it changes a standing rule (the 11/17 ⭐ raise the owner
OK'd), so it is his call.

## 6. Broken, found on the way - fixed

### A price on the wrong team: the re-listed neutral-site game (`relist.out`, `peek_miss.out`)

How it was found: the rig's board for 11/26 held two 2u hoops dogs (Maryland +180, read 7; Arizona St +164, read 6)
that the live board never made. The repo's own 8:51 AM snapshot of that morning explains it: **the engine read
Maryland as a -192 favorite and Arizona St as a -192 favorite** - the same games, the teams the other way round.

- ESPN re-listed **14 college hoops games** between 11/26 8:51 AM and 11/30 (all neutral-site). In the 6 with a price
  in both snapshots, **0 followed the team, 6 stayed in the slot** - the favorite's price ended up on the other team.
- Which listing is right? The evidence is mixed, and the files alone cannot settle it. For the six Thanksgiving games
  the final listing looks right (its favorites went 5-1; our own ratings side with its favorite in 5 of 6) - so the
  morning board was reading the prices crossed. For our two posted picks the second source at the post (Action
  Network, matched on the same home / away) had Liberty -100 and Illinois St -105 - nearer the +100 we posted than
  the -120 in the other slot.
- What it touches: a board run before the re-listing can read a favorite as a dog (and a dog slot play needs a dog);
  the "close" on a re-listed pick (Liberty "+100, closed -120, beat the close by 4.5 points" is the other slot's
  price, not a move); the first price we saw (a made-up line move when the prices do turn with the teams).

**Fixed at the root (`sports_data`, facts only - never a pick, a posted price or a size):**

1. `ODDS_BY_TEAM` / `_odds_turned`: when ESPN's odds block NAMES its own home and away teams and they are the game's
   teams the other way round, the prices are read by TEAM. A block that names no teams, or names them the same way
   round, reads exactly as before - nothing is guessed. The run log says when it fires ("🔀 ODDS BY TEAM").
2. `merge` / `relist_prices` / `RELISTED`: a re-listing is said in the run log, with what the prices did - went with
   their teams (the first price we saw goes with them, so no made-up line move), stayed in their slots (LOUD: one
   listing has them on the wrong teams), or too close to tell - and with the odds block's own word on who the favorite
   is (`_odds_says`), so the next one settles which listing is true.
3. Test `test_weekly_1130_a_relisted_game_reads_its_prices_by_team_and_says_so`.

**Not verified here:** this machine cannot reach ESPN, so rule 1 was written against the block's documented shape,
not a live payload. It is a no-op if ESPN's block names no teams. **The first "RE-LISTED ... STAYED IN THEIR SLOTS"
line in the run log is the check** - it prints the block's own word; if rule 1 is working that line should stop
appearing for games with odds.

### The replay does not build the board we post (`s2_tiers.out`, the week side by side)

On the week's seven days the rig made 25 moneyline plays and the board posted 19; **11 are the same side** (9 at the
same size). The gap, play by play: the price at 8:35 AM against the close (the NBA floor differed on four of the
seven nights), the hockey injury hold (the rig's 11/27 Dog was the Penguins +110, barred live with three men out - it won),
the re-listed games above, and two hoops gap plays (UMass Lowell +105, Vermont +110 on 11/27) the live board did not
make - both on games ESPN re-listed that week. This is the replay's known limit (the close, no
injury report), now measured: about half the plays match.

### The college hoops slot is fishing a bigger pool than its replay (`peek_rate.out`)

This November the files hold 589 priced college hoops dogs in the slot's band; the last three Novembers held 333-364.
The slot posted 16 in November on the rig (and 16 live); the replay's Novembers posted 5-8. The read-4+ rate per dog is
the same (7.5% against 5.8-7.9%) - the rule did not drift, the feed carries about 1.7x the games (more small-school
games with a price). The slot's replay record was built on the smaller pool. Live it is 10-6. Its judge reads at 50.

## 7. For the owner

| option | what it does | the numbers |
|---|---|---|
| the ⭐ on a read-4 hoops dog keeps 1u (recommended) | the ⭐'s 2u never lands on a 1u hoops dog | section 5: never fired in three replay seasons; the cell is +26.3% with a placebo of 609 of 2,000; 8 seasons +3.9% |
| hockey weighed, not blocked (open since 11/14) | hockey sides with 2+ regulars out can carry units | 15 of 32 hockey teams were barred on the 11/26 morning run; the 11/14 study: the block neither saves nor costs money (the dog with 2+ out -10.4% on 385 against -7.2% for every dog) |
| hold a neutral-site pick the second source prices the other way | a crossed listing can't post | today the second look only flags (the 11/23 rule); 14 re-listed games in 4 days, 2 of our picks on them |

**Watches:** the runner-up dog at 20 graded (3-7 now, under its 35% line), the NBA floor at 20, the 💎 at 25, the
altitude over at 50, the hoops slot at 50 on its bigger pool, the 🔍 hoops gap play (8-13 on today's-code board, no
live grade yet).

## Limits

The board replays at the closing price with no injury report; "held out" is its later half (the dog score's weights
were fit with these seasons seen). The rows were re-built this week on today's code, so they are not last week's rows:
the tier records moved a little (the 💎 cell most). The live sample is 108 board plays. The re-listing count is four
days of one week - the busiest neutral-site week of the season.

## Files

`s0_days` the week day by day · `s1_live` the week and the live record, the close by kind · `s2_tiers` every tier on the
replay, the drift, the same days, the week side by side · `s3_star` the ⭐'s raise and the read-4 dog · `s4_judges` every
quit rule · `relist` / `relist2` / `relist3` the re-listed games · `peek_miss`, `peek_rate`, `peek_slot`, `peek_tape`,
`peek_tape2` the looks behind sections 3, 5 and 6 · `tlib` the rig · `run_board.sh` the rebuild (rows under `~/.cache`,
never the repo; about 80 minutes on four cores).
