# 12/22 - THE FULL ENGINE AUDIT (the summary + what was wired)

The owner, 12/22: "Engine been getting killed and draining units. We need Fable to do a full audit, run as many
studies and analysis on all angles, and we have to do better and be more sharp." Then: "Wire in whatever Fable finds,
don't ask me." Four parts:

- **A - the live record forensics** -> [A_record/README.md](A_record/README.md) (253 bets since 10/25, ~290 cells)
- **B - the reads and the weights** -> [B_reads/README.md](B_reads/README.md) (51,792 replay sides, ~1,380 cells)
- **C - the market, the number, the timing** -> [C_market/README.md](C_market/README.md) (~420 cells)
- **D - the wiring** -> this file. Tests: `test_audit_1222_*` (six) in `sports_test.py`.

No posted pick, price or size was touched. Every change is a dated switch (a game on / after the 12/23 Pacific day
unless said; `None` = off), every size is STAMPED on the pick when it posts - a posted pick keeps its units.

## What was wrong, in a nutshell

1. **Since 10/25 the engine is 123-129, +0.2u on 219u. December is -8.8u.** The peak was +18.8u on 12/4.
2. **Hockey is +13.0u (35-19). Everything else won exactly what its prices said (88 wins, 87.8 expected) and paid the
   vig: -12.8u on 160u.** Hockey's weighed read is the one sharp read on the board (worth a full point of win chance a
   point in train, held and this season); outside hockey the reads have shown nothing this season.
3. **We beat the close by half a point. The vig is two.** No kind loses to the close; no kind beats it by enough.
4. **The one real leak: plays the raw OWN read loves.** A board moneyline whose own read sat 6c+ on the dollar over its
   price went **4-22-1, -16.2u** (the prices expected 10 wins). Plays whose own read sat UNDER the price went 58-47,
   +17.5u. The home dog (15-35), the 🔍 gap plays and college football (6-26) are the same pile of bets seen three ways.
5. **Sizes did not sort the plays.** December's whole loss is the 2u tier (4-11, -12.2u); through November that tier was
   13-7. The replay the sizes were earned on makes a board that is half different from the one we post (47 of 98 the
   same bet; those 47 went 30-17, the 51 the rig never makes went 20-31).
6. **The one thing that makes money by doing nothing new: the spread stack play's number is better the night before.**

## What was wired (WIRED / TRACKER-ONLY / NOT WIRED, with the numbers)

| # | item | verdict | the numbers | where |
|---|---|---|---|---|
| 1 | **A play the raw own read loves is ½u** - a board moneyline whose own read is 6c+ over the price | **WIRED - a size cap** | live 4-22-1, -16.2u on 27u (z -2.45); from 11/13 0-7-1; own read under the price 58-47, +17.5u. The fourth look at one fact (11/12 calibration, 11/17 sizing, the Lock's big-gap rule, part B: the raw read's slope against the close is 0.00 in every league; picks 8+ points over 3-14). A cap, not a block - 27 live bets do not earn a deletion | `sports.OWN_GAP_CAP_FROM / OWN_GAP_CAP / mark_audit_1222 / audit_cap`, stamp `cap_1222` |
| 2 | **Nothing at +200 or longer above ½u** | **WIRED - a size cap with a judge** | live 1-19, -13.3u on 15u (z -2.3) - but those bets BEAT the close by 1.4 points, so by the test it is luck: NOT cut. The replay's +60.8% for the band is 2.8 standard errors from what happened - no size may stand on it. What it changes today: the hoops slot dog at 1u past +200 (1-3), the college football Dog past +150, a 2u max play past +200. Judge: 40 live bets (`audit_cap_record(picks, "long")`) | `sports.LONG_DOG_CAP_*` |
| 3 | **A price no second source lists is 1u at most** | **WIRED - a size cap** | 15 of 131 posts had no listing on the second look (C Michigan +136 went up 2u on one book's number); with the 6 priced differently 10-11, -1.0u. Only when the second source answered for that league - a quiet source caps nothing | `sports.SOLO_PRICE_CAP_* / mark_solo_price` (in `rule_check`, right after the second look) |
| 4 | **The 🔍 college hoops gap play is PAUSED** | **WIRED - a pause** | live 0-3, -5.0u (all home dogs); its own replay on the board today's code builds 14-17, +0.4%; the purest "own read far over the price" bet on the board; college hoops' own read slope +0.76 train / +0.13 held / -0.17 now. A dog it liked still posts through the dog slot when the dog READ likes it | `sports.NCAAB_GAP_OFF_FROM` |
| 5 | **The exam-scan early play is PAUSED** | **WIRED - a pause** | every graded one with a close closed WORSE than we paid (3 of 3, -3.4 points, worth -12.8% at the no-vig close); it has never beaten a close; its replay at the open was -0.4% on 106 (11/15) | `sports_early.EXAM_OFF_FROM / exam_off` |
| 6 | **One play a side reads the early box** | **WIRED** | four game-sides were bet twice (a board play + an early play), -3.2u on 6u. A game we hold early takes no board pick of any kind (the Monday / Thursday night football pick keeps its own rule). Needed by #10 too | `sports.EARLY_ONE_SIDE_FROM / early_one_side` |
| 7 | **NBA: the "off a 15+ win" -2 is OFF** | **WIRED - a cut** | 179-250 where the close expected 158.0 (the WRONG way, z +2.1); noise on train, z -3.6 on the seasons it never saw; this season 22-14 | `sports.NBA_OFF15_OFF_FROM` |
| 8 | **NBA: the "money ran away" -4 is -1** | **WIRED - a smaller weight with a judge** | 494-929 where the close expected 494.6 on 1,423 (noise in train, held, now); it fires on 45% of NBA dogs and with two -2s kept 79-100 (+23.9%, 4 of 4 seasons) under the floor's gate. NOT off: live it reads open -> 8 AM and the rig reads open -> close. Judge: tracker tag at 60 graded - over +5% = off, -15% or worse = the five checks for more | `sports.NBA_DRIFT_SOFT_FROM / NBA_DRIFT_PTS_1222`, `sports_leads.NBA_DRIFT_JUDGE_TAG` |
| 9 | **Hockey: the hot-dog -2 is OFF** | **WIRED - a cut** | replay 148-215 against 149.3 (dir z +0.1; held -0.7, now -0.6); its live tracker tag 15-10, +31.6% - a fade that is winning | `sports.NHL_HOT_DOG_OFF_FROM` |
| 10 | **College football: the conservative / fast coach -2 is OFF** | **WIRED - a cut** (bowls + next season) | 53-55 where the close expected 39.7 (z -2.7 the wrong way; train -2.4, unseen -1.5). Off on the board and in the early spots' lead weights | `sports.NCAAF_STYLE_OFF_FROM`, `sports_early._style_off` |
| 11 | **🌙 The spread stack play posts the NIGHT BEFORE** | **WIRED - built, from the 12/24 games (first posts the evening of 12/23)** | below | `sports_early.STACK_NIGHT_* / stack_night / stack_night_8am` |
| 12 | **💵 "Shop the number" - one plain line on the page** | **WIRED** | the best US book over the feed book: +2.4% to +2.8% a bet on dogs +100..+199, +3.8% to +4.4% on +200..+350, +1.5% to +1.9% on small favorites; our posted price is within a cent of the consensus on 91 stamped posts | `sports_dashboard.SHOP_NOTE_FROM / shop_note` |
| 13 | **DATA BUG: a started game's spread juice** | **WIRED - fixed at the source** | the "cheap" spread side covered 63.3% / 59.4% (college hoops), 64.7% / 64.1% (NBA) in the 2024-25 / 2025-26 files against 47-53% in every other season. A started game's block is read for its CLOSE only (no close named = flat -110); the Action Network backfill stores a flat juice on a started game; `sd.juice_void / spread_juice` read the two backfilled seasons flat. The stack play's record is safe (+8.5% at a flat -110, +8.6% at the file's juice). The 11/11 watch "the stack play priced worse than -112" is DROPPED - it was read off this juice | `sports_data.JUICE_PREGAME_ONLY / _odds(started=) / attach_an / juice_void` |
| 14 | Hockey Lock on the ROAD | **TRACKER-ONLY** | 50-48, -12.7%, down in train, held and now (at home 35-17) - 98 bets, no placebo behind it, and part B did not put it in its own wiring table | `sports_leads.NHL_ROAD_LOCK_TAG`, judge at 30 |
| 15 | Gated hockey dog by its UNCAPPED study stack | **TRACKER-ONLY** | 9+ 63-41, +36.8% against 116-121, +11.6% under 9 - in sample (the weights were fit on these seasons), this season 5-7 against 19-11. Never a size; a tie-break only if the tag clears at 40 | `sports.dog_stack_raw`, `sports_leads.NHL_UNCAPPED_*` |
| 16 | NFL dog facing a 65%+ team; a sub-.400 dog at a 65%+ team | **TRACKER-ONLY** | 58-164 against 76.8 (z -2.7; three seasons, one of ~1,380 cells); four sports together 117-333 against 136.9 | `sports_leads.NFL_DOG_AT_TOP_TAG / BAD_AT_GOOD_TAG` |
| 17 | Football Lock-grade favorite the money left 3+ points | **TRACKER-ONLY** | live 0-3 (Minnesota, 49ers, Packers), the paid history flat (-2.8% on 579 against -3.2% for the band); `sports.money_against` still leaves football out | `sports_leads.FB_LOCK_DRIFT_TAG`, judge at 20 |
| 18 | "The rig would have posted N, we posted M, K the same" daily health line | **NOT WIRED - what is missing** | the replay rig lives in this machine's cache (`~/.cache/d503_dogs1117`), runs at the close with no injury report, and is not in the repo. It needs a replay that rebuilds each live day from the 8 AM tape (`data/sports/line_history`) with the day's own injury file - a build of its own (the next Monday review's first job), not a rule | - |
| 19 | Hockey rested-dog-vs-back-to-back +3 | **NOT WIRED - a watch** | 103-139 against 99.4 at the close - but the 💎 max play is defined on it, its 8 AM price is not on the rig, and its own judge (25 graded) decides | - |
| 20 | An NBA dog on a second night posts only once its report is in | **NOT WIRED - still the owner's option** | NBA dogs the close moved 2+ points against: 0-4, -3.5u. Four bets; it holds a play against the schedule | - |
| 21 | Any gate loosened; a "market moved against us" filter; waiting on a moneyline; the stack play as a moneyline; a cap on a night's plays | **NOT WIRED - the audit's answer was no** | no band just under a gate clears both halves, a placebo and this season; live 20-37 "against" but the replay's 1,120 picks run the other way; dogs lengthen overnight and shorten after 8 AM - 8 AM is the bottom of the U; a night's plays are separate bets (1.03x on the replay) | - |
| 22 | NBA low total -2, scored 130+ -2, 3+ streak -2, rest; the NFL dog score; the stack's two 0.03 weights | **NOT WIRED** | noise, not wrong-way (the cut bar is "wrong way and out of sample"); the NFL score sorts nothing on three seasons (a lead: settle on the nflverse closes); the stack pool holds as a whole (56.9%), 12/17 closed the term question | - |

**What the cuts change on the board, said plainly:** taking fades OFF lets a few more dogs through. Hockey: a dog on a
3+ win streak no longer loses 2 points. NBA: the dogs the two weights kept under the gates (79-100, +23.9% under the
floor; 25-16 under the Dog gate) can post again - the NBA is 16-25 live, so the NBA floor's own judge (20 graded under
35% = off; it is at 6-12) and the NBA drift tag are the brakes. Nothing was loosened by hand.

## 🌙 The night-before stack post - how it is built

**The evidence (C_market c3 / c3b).** The stack reads nothing about the line - all of it is known when the number first
goes up - and the market then moves to the stack's side: the pool's moneyline open -> close **+1.44 no-vig points on
758 (t +9.3)**, halves +1.12 / +2.01, 4 of 4 seasons; every other side -0.05 on 21,270; the mirror -1.36. On this
season's tape **8 PM PT the night before is +0.40 points better than 8 AM** (42 of 48 games had a number up; 16 better
/ 5 worse), the 41 posted plays +0.41 against the number we took, a control of 3,579 sides 0.00. A point on the pool
is worth about 3 points of ROI (+8.5% at the close, +10.7% half a point better, +1.7% a point worse).

**The rule (`sports_early.stack_night`).** For a game on / after the 12/24 Pacific day, from 8 PM PT the night before
until midnight:
- the SAME play the 8 AM board would post - `sports.ncaab_stack_plays` on the board's own rows for the game day
  (`sports.candidates`): the stack +0.05, the price check, never a trap, never a side the injury rules hold (the hold
  memory is read, never written), never a side still waiting on news, every pre-post pick check;
- the SAME size - ½u, 1u on 3+ weights (`sports.ncaab_stack_1u_ok`), frozen on the row;
- the SAME cap a night - the night rows, the board's stack plays and the room left count together
  (`sports.ncaab_stack_play_cap`; the 8 AM board subtracts `stack_night_count`), and the 8 AM board never doubles a
  night row (#6);
- **NEVER on a game where either team played (or plays) the night before** (`played_night_before`) - its last box is
  not in, the stack is not the 8 AM stack. Those wait for the 8 AM board exactly as today;
- it goes in the early box (⏰ EARLY VALUE PLAYS the night before, 🎯 WE GOT IN EARLY on game day) as a spread row:
  the team, the number, the price, the line under the pick and up to four fact lines off the board's own card writer,
  "📈 Got it at +6.5 (-113) ➜ now +5.5 · 🔥 we beat the number"; the injury watch runs on it like every early play;
  graded as a spread against the number we took;
- **the judge:** every row is stamped with the 8 AM number of its game day (`line_8am`, the first run from 8 AM PT
  while the game has not started). At 40 stamped rows the average must be +0.3 points or better than 8 AM, or the
  night post goes off by itself and the play goes back to the 8 AM board (`stack_night_quit`).

**The schedule.** No new job: `sports.yml` runs at :23 every hour, so the first night run is 8:23 PM PT and three more
follow before midnight. A dry run of the code on the 12/22 slate (the games file turned back to "not started") posted
the same six plays the real 8 AM board posted - Buffalo +6.5 1u, Miami OH, Louisiana, Northeastern, Norfolk St, ETSU -
and left Clemson to the hold.

**What is thin, said plainly.** The spread's own clock is ONE season of tape (48 games, 41 live plays); what holds in
both halves and four seasons is the moneyline's path on the same sides. The night number is a thinner market (fine at
our size). Its W-L runs on its own early-box line ("🌙 College hoops spread - got the number the night before"); the
spread stack play's 100-graded judge keeps reading the board's own plays. Not checked live: the page's layout check on
a real night row (the row uses the early box's existing markup, nothing new), and the first real 8 PM run.

## The size tiers (live since 10/25, part A)

| tier | record | units | the close |
|---|---|---|---|
| ½u | 73-69-1 | +2.5u on 71.5u | +0.60 pts |
| 1u | 33-40 | -3.7u on 73u | +0.47 |
| 2u | 17-18 | +5.9u on 70u | +0.30 |

A bigger size has not been a better bet live. The three caps above only ever make a play smaller; no size was raised.
The dated re-sizes already in the code (12/18 hoops, 12/21 fallback hockey Dog, the paused spots) would have turned
the season's +0.2u into +12.6u on the same plays.

## Read at the Monday review

- the capped plays: `sports.audit_cap_record(picks, "own" / "long" / "solo")` - "long" at 40 graded;
- the night post against 8 AM: `sports_early.stack_night_record(st)` (the run log prints it each morning);
- the tracker tags of 12/22 (`sports_leads.audit_1222_tags`): the NBA -1's judge at 60, the NBA "off a 15+ win" record
  at 40, the uncapped hockey stack at 40 each, the road hockey Lock at 30, the NFL dog at a 65%+ team at 30, the bad
  team at a good one at 60, the football favorite the money left at 20;
- the NBA floor's own judge (20 graded; it is at 6-12).

## THE PROPOSED CLAUDE.md BULLET (written here, NOT added - paste it above "ONLY PRODUCTIVE STUDIES")

- 🧾 THE 12/22 FULL AUDIT - WHERE THE MONEY WENT AND WHAT CHANGED (the owner, 12/22: "Engine been getting killed and draining units ... we have to do better and be more sharp" / "Wire in whatever Fable finds, don't ask me"; results/studies/audit_1222/README.md + A_record / B_reads / C_market; tests test_audit_1222_* (six)): since 10/25 the engine is 123-129, +0.2u on 219u (December -8.8u); hockey is +13.0u and its weighed read is the one sharp read on the board; everything else won what its prices said (88 against 87.8) and paid the vig; the board beat the close by half a point against two points of vig. FROM THE 12/23 GAMES, each a dated switch (None = off), each size STAMPED at the post (a posted pick keeps its units): (1) THE SIZE CAPS (pk cap_1222, sports.mark_audit_1222 / mark_solo_price / audit_cap): a board moneyline whose RAW OWN read is 6c+ over the price is ½u (live 4-22-1, -16.2u; own read under the price 58-47, +17.5u - the home dog, the 🔍 plays and college football are the same bets; sports.OWN_GAP_CAP_FROM); a dog at +200 or longer is ½u (live 1-19 but it beat the close - a cap with a judge at 40 live bets, never a cut; LONG_DOG_CAP_FROM); a price no second source lists is 1u at most (SOLO_PRICE_CAP_FROM - only when that source answered). Caps only ever lower a size; the ⭐ never raises past one. (2) PAUSED: the 🔍 college hoops gap play (0-3 live, 14-17 +0.4% on its own replay - sports.NCAAB_GAP_OFF_FROM) and the exam-scan early play (3 of 3 closed worse than we paid - sports_early.EXAM_OFF_FROM); back on = the owner's call. (3) ONE PLAY A SIDE READS THE EARLY BOX (sports.EARLY_ONE_SIDE_FROM - this REPLACES the 10/4 "the board can also take the same side as an early play, both count": a game we hold early takes no board pick; the Monday / Thursday night football pick keeps its rule). (4) WEIGHTS OFF (each only ever lowered a dog's read): the NBA dog "off a 15+ win" -2 (179-250 against 158.0 expected - the wrong way), the hot hockey dog -2 (148-215 against 149.3; live 15-10), college football's conservative / fast coach -2 (53-55 against 39.7); the NBA "money ran away" -4 is -1 with a tracker judge at 60 (noise at the close, but it reads open -> 8 AM live - not off). (5) 🌙 THE SPREAD STACK PLAY POSTS THE NIGHT BEFORE (sports_early.stack_night, games from 12/24): from 8 PM PT the night before, the SAME play the 8 AM board would post - same gate, cap and size - goes in the early box, NEVER on a game where a team played the night before (those wait for 8 AM); the market moves to the stack side every season (+1.44 points open -> close on 758, t +9.3) and 8 PM is +0.40 points better than 8 AM on this season's tape; each row is stamped with the 8 AM number and at 40 rows under +0.3 points better the night post goes off by itself. (6) 💵 ONE "shop the number" line on the page (sports_dashboard.SHOP_NOTE_FROM - the best book over ours is worth +2.4% to +4.4% a bet on dogs). (7) 🧾 A STARTED GAME'S SPREAD JUICE IS ITS CLOSE OR FLAT -110, NEVER A POST-START PRICE (sports_data.JUICE_PREGAME_ONLY; the 2024-25 / 2025-26 files' juice is void - sd.spread_juice; no study cuts "by the juice" there). STAYS, never re-ask without new games: every gate; 8 AM for every moneyline (the bottom of the U); no "the market moved against it" filter; the stack play's gate / cap / sizes; hockey's sizes. TRACKER ONLY (sports_leads.audit_1222_tags): the road hockey Lock, the gated hockey dog by its uncapped stack, the NFL dog at a 65%+ team, the bad team at a good one, the football favorite the money left. NOT BUILT: the daily "the rig would have posted N, we posted M" line - it needs a replay rebuilt from the 8 AM tape; until it exists a size is read against the LIVE record first.
