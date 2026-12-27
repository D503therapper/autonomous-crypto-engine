# 12/27 - THE PROFIT OVERHAUL

The owner, 12/27: "The engine is starting to not be profitable, not be good ... run as many studies as it needs to, run
through and fix the engine to where it can be profitable and maximize profit in units. Don't need to tell me anything.
You don't need to ask me anything. Just wire it in." Fable's call (CLAUDE.md, Roles). Nothing here is a question.

- Data on disk only (picks.json, early.json, pick_journal.json, the line tape, the game files, the 12/21-12/26 study
  outputs). No paid odds pulled, nothing fetched. The replay rig is not on this machine - every replay number below is
  quoted from the study that ran it (weekly_1221 `s2_tiers.out` / `s5_stack.out`, audit_1222 B_reads).
- **No posted pick, price or size was touched.** Three dated switches for a game on / after the **12/28 Pacific day**
  (`sports.OVERHAUL_1227_FROM`; `None` in a switch = off). No size was raised, so nothing new is stamped at the post.
- Tests: `test_overhaul_1227_*` (three) in `sports_test.py`. The suite runs its older tests with the three switches
  off (they build boards with football moneylines / NBA dogs / the fallback on whatever day they run - the LEANS_GONE
  pattern); the three new tests switch them on to the shipped date.
- Scripts: `o1_live.py` -> `o1_live.out` (the live picture through 12/26), `o2_portfolio.py` -> `o2_portfolio.out`
  (today's engine against the core on the same bets), `o3_out_played.py` -> `o3_out_played.out` (every man a card
  listed out against the box score), `o4_dry.py` -> `o4_dry.out` (the 12/28 candidate rows with the cut applied).

## 1. The honest live picture, 10/25 -> 12/26 (`o1_live.out`)

267 graded unit / early plays: **131-135-1, +1.3u on 227.5u (+0.6%)**. December: 57-58-1, **-7.7u**.

| | record | units | the prices expected | the close |
|---|---|---|---|---|
| everything | 131-135-1 | +1.3u on 227.5u | 119.4 wins (z +1.5) | beat by +0.45 pts (t +2.4); **the average bet is worth -2.9% at the no-vig close** |
| **hockey** | **35-20** | **+12.5u on 59.5u** | 25.8 (z +2.5) | +0.43 pts; worth -3.0% |
| college hoops | 64-49 | +5.0u on 99.5u | 53.6 (z +2.0) | +0.55 pts (t +2.3) |
| ... the spread stack | 28-19 | +2.8u on 24u | 23.5 | **+0.66 pts (t +2.0)** - the one kind that beats its close |
| ... the altitude over | 15-12 | +1.4u on 27u | 13.5 | +0.72 |
| ... the slot dog (both) | 18-14 | +5.2u on 38.5u | 13.3 | +0.04 |
| ... the 🔍 gap play (paused 12/23) | 0-3 | -5.0u | 1.3 | |
| NBA | 17-26 | -2.0u on 28u | 18.3 | +0.44 |
| ... NBA moneyline dogs | **10-22** | -3.8u on 21.5u | 12.7 | +0.93; worth -1.6% |
| ... the NBA floor | 6-13 | -2.1u | 7.5 | |
| college football | **6-28** | **-13.2u on 26.5u** | 12.5 (z -2.4) | +0.34; worth -3.2% |
| NFL | 9-12-1 | -1.0u on 14u | 9.2 | +0.17; worth -3.1% |
| ... football moneylines, both leagues | **11-40-1** | -16.1u on 38.5u | 19.7 (z -2.6) | |

**What is a real edge and what is paying the vig.** No kind beats the close by the two points the vig costs - by the
close alone every kind is a -1.6% to -4% bet. So the close cannot pick the winners; what can:

- **Hockey** - its weighed read is the one read whose gap to the close is true out of sample: slope +0.98 train /
  +1.01 held / +1.39 on this season's sides (z +4.0, no weight was fit on them - audit_1222 B_reads), and live it is
  35-20 where its prices expected 25.8.
- **The spread stack play** - 784-595 (56.9%) on its own replay, both halves, 6 of 6 seasons, placebo 0 of 2,000; the
  market moves to its side every season (+1.44 points open -> close, t +9.3); live 28-19 and +0.66 points on its close.
- **The altitude over** - 9 of 9 seasons at the close, live 15-12 and ahead of its close.
- **The college hoops slot dog** - wins live (18-14, z +1.4) and on eight replay seasons (+16.5% on 600); its close
  says nothing (+0.04 points). Kept at its size, watched - it is the thinnest thing the core keeps.
- **NBA moneyline dogs, football** - win LESS than their prices say, with reads that show nothing against the close
  this season (the weighed read's slope NOW: NBA +0.37 z 0.7, NFL -0.47, college football -0.20; the own read -1.1 /
  0.0 / -0.4 over three seasons). The replay that sized them is 2-3 standard errors from what happened (drift z: NBA
  -1.5, NFL -1.8, college football -2.4) and makes a board only half the same as the one we post. They are a coin
  bought at a price.

## 2. The portfolio decision (`o2_portfolio.out`) - WIRED

| # | change | switch | the numbers |
|---|---|---|---|
| 1 | **THE CORE BOARD: no football side (moneyline or spread, NFL + college), no NBA moneyline dog** - on the board and in the early box | `sports.CORE_FROM` / `CORE_ML_OFF` / `CORE_DOG_OFF` / `core_off` / `core_board` (in `post_board`, after the tracker logs every side and after the holds); `sports_early.core_off` (in `post`) | football sides live 8-21-1, -7.3u on 21u among the kinds still on (football moneylines 11-40-1 with the paused ones in); NBA dogs 10-22, -3.8u. Together 20-43-1, -10.0u on 43.5u where the prices expected 25.6 |
| 2 | **The floor never forces a play**: a dog the floor's own rules turn away, or a dog score under 0, no longer goes up "so the day has one unit play" | `sports.FLOOR_FALLBACK_OFF_FROM` / `floor_fallback_off` (in `post_board`) | its replay pool 52-63, +0.2% (weekly_1221 s6); the 11/20 thin-day study: the next side in line on a thin day is a coin or a loser in every cut; live 2-1 (three bets - the decision is the replay's). The 12/26 Minnesota +150 (dog score -6.0, its QB out, one false reason) was this play |
| 3 | **The other side's unsure "out" lifts nobody** (section 3) | `sports.OPP_OUT_SURE_FROM` / `OPP_OUT_SURE_LEAGUES` / `out_is_sure` / `opp_out_soft` / `sure_injuries` (in `candidates`) | |

**What changes from the 12/28 board, said plainly:**
- OFF: the NBA floor, the NBA Dog of the Day, every NFL / college football Dog, Lock, value play, floor play and
  Monday / Thursday night pick, the NFL early spots (the bye dog, the Monday night dog, East-West) and the NBA
  opening-line DOG, and the forced fallback play.
- STAYS, at today's sizes: every hockey play (the gated Dog 2u at +150 or shorter, the runner-up 2u, the 💎 2u, the
  favorite value play ½u, the floor's hockey dogs ½u, the Lock), the 🏀 spread stack (½u, 1u on 3+ weights, the night
  before, no cap), the ⛰️ altitude over 1u, the college hoops slot dog 1u (road read-3 ½u), the college hoops max play
  2u and favorite slot ½u, the NBA favorite play 1u and NBA favorite value play, the 🏀 NBA over when the main guys sit
  ½u, the 🌍 Europe under.
- **"PLAYS EVERY DAY" (the owner, 11/4) IS CHANGED - Fable's call:** a day with no real play posts none (the page
  already says "No plays on today's board yet"). On the same live days the core had a play on 55 of 62.

**No size was raised - and why.** The brief was "bigger only where the edge is real and measured against the close".
(a) Hockey's ½u plays (the favorite value play 15-2, the floor's dogs 9-6) are running 2.5 standard errors ABOVE their
own replay (+1.9% on 158 and +2.0% on 80 at the close) - that is the bounce, not a size. (b) The stack's whole pool at
1u clears a quarter of Kelly only at one standard error; a point worse than the close it is +1.9%, its Januaries are
249-220 (the top-three 2-weight plays 110-122), and December's close gave it +0.14 points - doubling it into January
is the wrong month to find out. (c) The stack's 3+ weights play (1u) is 0-1 live; its judge reads at 30. Every size
question keeps its judge; the Monday review reads them.

### Today's engine against the new one

**On the same live bets (in sample - the cut was chosen after seeing them; the reads and the close above are what
stand behind it):**

| | record | units | ROI | worst stretch | plays a day | days with a play |
|---|---|---|---|---|---|---|
| everything that posted | 131-135-1 | +1.3u on 227.5u | +0.6% | -20.2u | 4.3 | 62 of 62 |
| today's engine (the kinds already paused left out) | 127-112-1 | +15.7u on 203.5u | +7.7% | -17.2u | 3.9 | 62 of 62 |
| **THE CORE** | **107-69** | **+25.6u on 160u** | **+16.0%** | **-13.1u** | **2.8** | 55 of 62 |
| what it turns off | 20-43-1 | -10.0u on 43.5u | -22.9% | -14.5u | 1.0 | |

**A season (about 180 days, October to April), three ways - none of them a promise:**

| | units staked | if the replays are right | what to count on (the replay edge cut in half, the slot dog to a third) | at the live rate |
|---|---|---|---|---|
| hockey | ~170u | +21u (+12%) | +10u | +39u |
| the spread stack (no cap, 1u on 3+ weights) | ~146u | +14.6u (+10%) | +7u | +8u |
| the altitude over | ~94u | +12u (+13%) | +6u | +4u |
| the college hoops slot dog | ~100u | +16u (+16%) | +5u | +15u |
| the rest of the core (NBA favorites, hoops favorites, the NBA over) | ~30u | 0 | 0 | +5u |
| **THE CORE** | **~540u** | **+64u (+12%)** | **+28u (+5%)** | +74u |
| the kinds turned off | ~126u | +15u to +20u (the replay's NBA +20.9% / football +5.6% / +12.3%) | **-4u to -13u** (the vig, to what the reads say) | -29u |
| **today's engine** | ~666u | +80u | **+15u to +24u** | +45u |

Said plainly: IF the old replay is right about NBA dogs and football, the cut gives up 15-20u a season. Live says it
is not (those kinds are 2-3 standard errors under it, on a board the rig only half makes), the reads say it is not, and
the close says they are worth -2%. On the number to count on the core makes about **+28u a season at +5% with a worst
stretch around -15u to -20u**, against +15u to +24u for today's engine with a worst stretch of -17u to -24u - more
units, on four fifths of the bets, with a smaller hole. 2.8 plays a day against 3.9.

**Honest about the sample:** 62 days. Five sports were looked at and two and a half were cut after seeing how they did
- hockey's z +2.5 and football's z -2.6 are not corrected for that, and either could be the bounce. What does not
depend on these 267 bets: the replay calibration of each read on this season's sides (thousands, no weight fit on
them), and the close. Where the live record, the reads and the close agree - football, NBA dogs - the play is off;
where they disagree (the slot dog: wins, no close) nothing was cut and nothing was sized up.

**How a cut kind comes back:** the five checks on NEW games at a Monday review, wired without asking. The tracker
still logs every side before the board drops it (its NBA dog-score / floor tags, the football tags), so each kind's
record runs on with nothing bet.

## 3. The injury leak (`o3_out_played.out`; the 12/26 daily's S2) - WIRED

- On our NFL cards with a game-day word on file, the men ESPN's feed alone had OUT for the **other** team **played 6
  of 15**; the men it had out for **us** sat 10 of 10 (the 12/26 daily). Each one was a named reason for the pick.
- Against the box scores since 10/25 (`o3`): NBA theirs 2 of 23 played (Stephen Curry on the Pelicans card, Duncan
  Robinson on the Nuggets card), college 1 of 42, hockey 0 of 11. (An NFL box score cannot show a guard or a corner
  who played without a stat - the inactives list is the NFL's truth.)
- **The picks whose named reason was the other side's injuries: 13-18-1, -1.8u; hockey 8-5, everything else 5-13-1,
  -3.4u; the NFL 2-7-1.** We pick the side whose opponent looks short - so a wrong "out" across is exactly the bet we
  end up on.

**The rule (from the 12/28 games, the NFL - where it was measured):** a man on the OTHER team whose short-term "out" /
"doubtful" is the feed's word alone gives our side **nothing**: the absence points, the depth weight (both ways) and
the thin-line weight he put on our own read come back off (`soft_lift` on the row), and "opponent missing key players:
..." / "opponent the more banged-up side" / "offensive line is short" are no reason of ours (the reasons are built off
the report without him; the row keeps his name in `opp_out_soft`). An out is **sure** on a long list (injured reserve,
suspended, out for the season), on the official report, or on two sources. Our own men out count in full, the other
team's own read still counts him out, the card's 🚑 header still lists him (the FULL injury data rule), and the
game-day check still settles him on the card. A weight taken back - never a hold, a pick or a size.

Limits, said plainly: with football off the board from 12/28 this protects the football reads the early spots / the
tracker / a returning football board use, not a play that posts next week. The NFL has one source for a short-term
out, so before game day an "out" across is almost never sure; the game-day inactives are read for the CARD
(`sports_gameday`) and do not feed back into the read yet - that is the next step if football comes back. The
12/26 stamp (`leg["inj_said"]`) keeps the feed's own row and date; when one is read against the team's last game the
rule can be narrowed to stale rows only.

## 4. What else was checked

| item | verdict |
|---|---|
| **The price we take** | NOT MOVED. The best US book over the feed book is worth +2.4% to +4.4% a bet on dogs (audit_1222 C_market c4) - but the engine can see ONE more real book (BetRivers, and only when Action Network is quiet) and a consensus number nobody can bet. Posting a price the readers' books don't show would make the record better than their bets. The 💵 "shop the number" line (12/23) stays; a real multi-book read needs a source we don't have without a paid plan |
| **8 AM timing** | SETTLED 12/22-12/23 - 8 AM is the bottom of the U for every moneyline; the stack posts the night before; the NBA second-night dog waited for its report (moot now - NBA dogs are off) |
| **The 12/22 caps** (own read 6c+ over = ½u, +200 or longer = ½u, a lone price 1u) | STAY. Own read 6c+ over is 4-22-1, -16.2u (hockey 0-1, the rest 4-21-1) - most of that pile is the football / 🔍 plays now off |
| **Hockey's fallback Dog** (3 bets, every one closed worse than we paid, -1.34 points) | ½u since 12/22 - stays, a watch |
| **The gates** | no change (12/22: no band under a gate clears) |
| **Sizes** | none raised, none lowered (section 2) |

## 5. Not verified live

- The first 8 AM board under the core (12/28): the run log's "🎯 the core board: ..." line, and that the page reads
  right on a day the core posts nothing (the empty-board note exists since 11/17).
- The first Monday / Thursday NFL night with no 🏈 NIGHT FOOTBALL pick (12/28 is a Monday: Lions / Giants - the 12/24
  fix already made "a night game with no unit play" no rule-check alarm).
- The sure-out rule on a live injury read (its test drives `candidates` on a made-up game; `o4_dry` runs with no
  injury report offline).
- An early NFL spot / NBA opening-line dog being turned away in a live `sports_early.post` run.

## THE PROPOSED CLAUDE.md BULLET (written here, NOT added - paste it above "ONLY PRODUCTIVE STUDIES")

- 💰 THE 12/27 PROFIT OVERHAUL - THE CORE BOARD (the owner, 12/27: "The engine is starting to not be profitable ... fix the engine to where it can be profitable and maximize profit in units ... Just wire it in"; results/studies/overhaul_1227/README.md; tests test_overhaul_1227_* (three)): through 12/26 the engine is 131-135, +1.3u on 227.5u since 10/25 (December -7.7u) and its average bet is worth -2.9% at the no-vig close - no kind beats the close by the vig, so a kind is kept on what it WINS against its price with a read the replay backs at the close: hockey (35-20, +12.5u; the weighed read's slope against the close +0.98 / +1.01 / +1.39 train / held / this season), the college hoops spread stack (28-19, +0.66 points on its close), the altitude over (15-12), the college hoops slot dog (18-14 - wins, no close: kept at its size, watched), NBA favorites. FROM THE 12/28 PACIFIC GAMES, three dated switches (sports.OVERHAUL_1227_FROM; None = off), no posted pick touched, NO SIZE RAISED: (1) 🎯 THE CORE BOARD (sports.CORE_FROM / CORE_ML_OFF / CORE_DOG_OFF / core_off / core_board in post_board after the tracker's log; sports_early.core_off): NO FOOTBALL SIDE - NFL or college, moneyline or spread, the board, the Monday / Thursday night pick and the early box (football moneylines 11-40-1 where the prices expected 19.7; the reads' slope this season -0.47 / -0.20) - and NO NBA MONEYLINE DOG (10-22 where the prices expected 12.7; the NBA floor 6-13; the read's slope +0.37, z 0.7): the NBA floor, the NBA Dog of the Day and the NBA opening-line dog are off; NBA favorites, every total, hockey and college hoops are untouched. (2) 💰 THE FLOOR NEVER FORCES A PLAY (sports.FLOOR_FALLBACK_OFF_FROM / floor_fallback_off): a dog the floor's own rules turn away, or a dog score under 0, no longer goes up so the day has one unit play (its replay pool 52-63, +0.2%; the Minnesota +150 of 12/26) - THIS CHANGES THE 11/4 "PLAYS EVERY DAY" RULE: a day with no real play posts none (the core had a play on 55 of the 62 live days). (3) 🩹 THE OTHER SIDE'S UNSURE "OUT" LIFTS NOBODY (sports.OPP_OUT_SURE_FROM / OPP_OUT_SURE_LEAGUES ("nfl") / out_is_sure / opp_out_soft / sure_injuries in candidates): on our NFL cards the men the feed alone had out for the OTHER team played 6 of 15 (ours sat 10 of 10) and the picks whose named reason was the other side's injuries went 5-13-1 outside hockey - a man across whose short-term "out" is the feed's word alone puts no points on our own read (the absence points, the depth weight both ways, the thin line - row stamp soft_lift) and is no named reason (opp_out_soft); an out is SURE on a long list (injured reserve / suspended / the season), on the official report, or on two sources; our own men out count in full, the card's 🚑 header still lists him, a weight taken back - never a hold. On the same 62 live days: today's engine 127-112, +15.7u on 203.5u, worst stretch -17.2u, 3.9 plays a day; THE CORE 107-69, +25.6u on 160u, worst stretch -13.1u, 2.8 plays a day (in sample - what stands behind it is the reads and the close). A season to count on: about +28u at +5% on ~540u against +15u to +24u; IF the old replay is right about NBA dogs and football the cut gives up 15-20u a season - live (2-3 standard errors under it), the reads and the close all say it is not. A CUT KIND COMES BACK ONLY THROUGH THE FIVE CHECKS ON NEW GAMES AT A MONDAY REVIEW (the tracker logs every side before the board drops it). STAYS, not re-asked without new games: every size (hockey's ½u plays run 2.5 standard errors over their own replay - the bounce; the stack at 1u clears a quarter of Kelly only at one standard error and its Januaries are 249-220), the 12/22 caps, 8 AM, the price we post (the engine sees one more real book - never a number the readers' books don't show). This REPLACES, for games from 12/28: "PLAYS EVERY DAY" / the daily floor's fallback, the 🏀 NBA floor, the NBA Dog of the Day, "Monday and Thursday football: every NFL game gets its own pick", the football Lock / Dog / runner-up / floor rules and sizes, the 12/23 second-night hold (nothing left to hold).
