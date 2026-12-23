# 12/23 - FABLE DECIDES (II): every call that was still listed as the owner's

The owner: 12/15 "Fable makes the call on what makes us the most money"; 12/22 "Wire in whatever Fable finds, don't
ask me"; 12/23 "I told you don't ask me shit its fables call". So every open call is decided here, on the money, and
wired. Nothing in this file is a question.

- Data on disk only (picks.json, early.json, pick_journal.json, lead_tracker.json, the game files, the 12/1 / 12/17 /
  12/21 / 12/22 study outputs). No paid odds re-pulled, nothing fetched.
- No posted pick, price or size was touched. Every change is a dated switch for a game on / after the **12/24 Pacific
  day** (`sports.DECIDE_1223_FROM`; `None` in a switch = off) and every size is stamped at the post.
- Tests: `test_decisions_1223_*` (four) in `sports_test.py`; one assert of the 12/21 cap test moved to a date before
  the change.
- Scripts: `d_live.py` -> `d_live_out.txt` (the live record behind each call), `d_second_night.py` ->
  `d_second_night_out.txt` (every NBA dog we bet: second night or not, what the close did).

## The verdicts in one table

| # | the call | verdict | what changes on the board |
|---|---|---|---|
| 1 | the ⭐'s 2u on a Dog of the Day that is ½u by its own size | **OFF** | from 12/24 the ⭐ on a ½u Dog / Lock stays ½u (in practice: the NBA Dog of the Day) |
| 2 | an NBA dog on its second night: 8 AM or after its report | **IT WAITS** | from 12/24 that dog is no board play until 4 hours before its tip |
| 3 | a game ESPN re-lists with the prices left in their slots | **(b) - no new play until a second source has the same price on the same team**; (a) not wired | from 12/24 such a game is closed to new plays until confirmed by team |
| 4 | the stack play's nightly cap | **NO CAP**, with a judge on the deep plays | from 12/24 every stack play that clears posts (night-before and 8 AM) |
| 5 | everything else on the list | each closed below | nothing new on the board |

## Call 1 - the ⭐'s 2u on a Dog of the Day whose own size is ½u -> OFF

What the play is: an NBA dog's own read is the close, so every NBA Dog of the Day is "thin" (½u) by its own size and
the ⭐'s 12/1 raise is the only thing that makes one 2u - a 4x step. The hockey / football Dog at +150 or shorter is
2u by itself and is not touched.

| the evidence | number |
|---|---|
| the raise on the replay (weekly_1221 s8) | 10-4 on 14 plays in three seasons, +12.5u on the added 21u (about +4u a year) |
| its placebo | a random same-size draw as good 112-123 of 2,000 - **about 6 in 100, over the 5% bar** |
| its low end | 10 of 14 is 71% with a standard error of 12 points; two standard errors down it is a +6% bet - a ½u bet |
| the kind, wider (every NBA dog +100..+150 at the Dog's gate) | 21-14; **this season 1-5** |
| live: the NBA Dog of the Day | 3-3, +1.2u on 8u; the raise itself 1-1 (Nuggets won, Knicks lost) |
| live: every NBA moneyline dog we bet | **9-18, -1.9u on 18.5u** - the prices expected 11.4 wins |
| live: the 2u tier outside hockey | **5-10, -7.4u on 30u** (hockey's 2u 11-8, +11.0u) |
| the 12/22 audit | outside hockey the reads show nothing this season; two NBA dog fades came off / down on 12/23, so the NBA Dog that posts from here is not the dog the 10-4 was counted on; a size is read against the LIVE record first |

**Decision: the ⭐'s 2u needs a Lock or a Dog of the Day that is 1u or more by its own size. A ½u one carries the ⭐
at ½u** (`sports.STAR_OWN_1U_FROM` / `STAR_OWN_1U_MIN` / `star_own_1u`, in `best_2u_ok`). A pick stamped before keeps
its 2u. The 11/22 rule already says the ⭐ earns no size of its own; this is the last place it was quadrupling one.

Said plainly: IF the replay's 10-4 is the truth this costs about 4u a year. If the NBA Dog is an ordinary dog - which
is what every live number and this season's replay rows say - it costs nothing and takes the day's biggest bet off a
coin. Thin evidence -> the conservative side, with a judge: **the NBA Dog of the Day at +150 or shorter from 12/24, at
its own size: at 20 graded, 60%+ won = the five checks for the raise again** (`sports.star_half_dog_record`). This
also closes "the ⭐'s 2u never on a Dog missing its top scorer" (12/21) - the play it was about no longer gets the 2u.

Side effect, by the 11/22 rule: on a day the ⭐ could only sit on a ½u NBA Dog and a 1u play is up that it can't sit
on, there is no ⭐.

## Call 2 - the NBA dog on the second night of a back-to-back -> IT WAITS FOR ITS REPORT

| the evidence | number |
|---|---|
| the 12/1 study, the morning price (paid 8 AM look 2020-22 / ESPN's open 2023-26) | 351 of 1,076 where the price expected 378.2: **-12.2% against -6.0% for every dog**, both sources (-12.7% / -11.6%), placebo 69 of 2,000 |
| the same dog at the close | 356 of 1,012 against 354.7 - a fair dog |
| what the close does | moves 0.8 points AGAINST it (1.3 against a rested favorite) |
| why | a top-3 minutes man who played last night sits 29.9% of second nights (18.5% other nights) - word that comes after 8 AM; with one sitting the early dog is -27.4% |
| what the audit added (`d_second_night_out.txt`) | the five NBA dogs we bet on their own second night closed **2.7 points against us** on average - the Trail Blazers +110 -> +150 (11/17) and the Nuggets +105 -> +154 (11/30) are the two biggest moves against any NBA dog we posted, and two of the audit's four "the close moved 2+ points against: 0-4". The 22 other NBA dogs we bet closed **1.8 points our way** |
| the tracker's 8 AM-price tag, live | 7-13 on 20 where the prices expected 6.7 - nothing yet either way (judge at 60) |

The 12/15 verdict was "no hold - the board's price is best at the post". That is true of every other moneyline (the
audit's part C: 8 AM is the bottom of the U) and false for this one dog: its price gets BETTER after 8 AM and the news
that matters comes after 8 AM. Waiting is the better number and the lineup. **The 12/15 verdict is changed.**

**Decision: an NBA moneyline DOG whose own last game started inside the 29-hour clock is not a board candidate until
4 hours before its tip** (`sports.NBA_2ND_NIGHT_HOLD_FROM` / `NBA_2ND_NIGHT_HOLD_H` / `second_night_opens` /
`second_night_hold`, asked in `post_board` after the tracker has logged every side). From then it posts like any
mid-day add if it still clears every rule at the price then (the Dog upgrade, the NBA floor until the first NBA tip).
Nothing else waits: favorites, spreads, totals, rested dogs, every other league post at 8 AM as before. The -1 (12/1)
stays. At 8 AM the board simply takes the next play in line - no "waiting" card, no empty Dog spot held for it.

How big: 5 of our 27 NBA dog bets since 10/25 (all ½u floor plays), none since the -1 went in on 12/2 - about a dozen
plays a season, worth about half a unit a year by the study's gap. Small money; what it buys is that the board never
again bets a dog whose three best men get scratched an hour later (the Nuggets, 11/30).

The judges: the leg of a dog that posts after the hold carries the morning price (`leg["held_2nd"]`) -
`sports.second_night_record(picks)` gives the W-L and the average points the wait was worth. The tracker's "8 AM
price" tag still logs every one of these dogs: **over +5% at 60 graded takes the hold off with the -1.**

Not covered: the 🏀 NBA opening-line early play (it has not posted since 11/11 under the one-voice rule; if it comes
back it gets the same hold).

## Call 3 - a game ESPN re-lists with the teams swapped and the prices left behind -> (b)

| the evidence (daily_1221 S1) | number |
|---|---|
| the three "RE-LISTED ... STAYED" lines the log held (12/20-12/21) | the FIRST pairing fit a plain rating 3 of 3 (FAU was the dog we posted) |
| the tape - the home slot's price jumping from one team to the other | 24 of 1,950 college hoops games, 23 on a neutral floor (1 neutral game in 15); where a rating can say, the LAST look was right 17 times and the first 4 |
| our own picks on such a game | 4 of 372; none posted at the other team's price |

Two small samples that point opposite ways. **(a) "the price follows the team first seen" is a guess, and a wrong
guess puts a false price on a posted card - not wired.** A second source that names its teams settles it with no
guess.

**Decision (b): a game seen re-listed with the prices left in their slots takes no NEW play - board or early - until
a second source has the same price on the same team** (`sports.RELIST_HOLD_FROM` / `relist_note` / `relist_check` /
`relist_hold`; `sports_verify.by_team` - Action Network's consensus line, then BetRivers, matched by team NAME
whichever way round they list the game; plain requests, the same read the posted-price second look already makes).

- Both teams' prices inside 4 points of win chance of ours and clearly not the other way round -> the game is open.
- The other way round -> "ESPN HAS THE PRICES ON THE WRONG TEAMS", loud in the log, no play.
- Fits neither / the source is quiet -> no play. A quiet source is never worked around.
- The memory is `data/sports/relist.json` (written by the run that sees the re-listing - the hourly run and the live
  watcher's pass - kept 8 days). Asked on the board's rows (both pools), on every early play's main read and on the
  night-before stack post. Totals are not held (no side). A posted pick is never touched.

Cost: about one neutral-site college hoops game in 15 is closed for part of a day; a small school no second source
lists stays closed. The gain is not units - it is never posting a price that belongs to the other team.

Limit, said plainly: written without a live "STAYED" payload on this machine; the first held game in the run log
("🔀 re-listed game held ...") is the check. A re-listing that two jobs see in the same minute can lose its memory row
to the push race (one run later it is a normal game again - the loud log line still prints).

## Call 4 - the stack play's nightly cap -> NO CAP

The 12/21 review took the cap from 3 to 6 and left "no cap" as an option. The numbers it left it with
(weekly_1221 `s5_stack.out`, the stack play's own replay, 5.3 seasons at the close):

| | covered | halves A / B | seasons | worst stretch |
|---|---|---|---|---|
| the pool (every stack play) | 784-595 (56.9%) | 56.8% / 57.0% | 6 of 6 | |
| 1st a night | 59.1% | | | |
| 2nd | 52.5% | | | |
| 4th | 58.0% | | | |
| 6th-8th | 53.4% | 49.1% / 70.4% | | |
| 9th and later | 67.4% | | | |
| everything a cap of 6 leaves out (7th and later) | 98-67 (59.4%) | | | |
| **cap 6, 1u on 3+ weights (today)** | +66.3u on 690u | +48.7u / +17.6u | 6 of 6 | -8.8u |
| **no cap, 1u on 3+ weights** | **+77.4u on 772u (+14.6u a season against +12.5u)** | +56.4u / +21.0u | 6 of 6 | **-8.2u** |

- The place in the night's order says nothing - the POOL is the bet. A cap only takes out more of the same bet.
- Three quarters of the 4th-and-later plays are in January and February (215-148 of 249-179). "Let the cap of 6 run a
  January first" gives half of the gain away to learn about 40 plays; the replay holds 428.
- Live: the stack play 28-19, +2.8u; the stack sides we did NOT post 14-6 (`d_live_out.txt`); the first night under
  the cap of 6 went 5-1.
- The 12/22 audit: a night's plays are separate bets (1.03x) - a deep night is not one big correlated bet. The
  replay's worst no-cap night is -2.1u.
- It clears the standing bar: both halves, 6 of 6 seasons, the left-out sides against every spread side 0 of 2,000,
  the worst stretch smaller, a point worse than the close still up (thin: +3.1% on the 4th and later - the same
  thinness as the plays the cap keeps).

**Decision: no nightly cap** (`sports.NCAAB_STACK_NO_CAP_FROM` / `NCAAB_STACK_NO_CAP`, `ncaab_stack_play_cap`), the
night-before post and the 8 AM board alike. A deep Saturday can carry 15+ stack plays (the replay's deepest: 17,
9.5u). Every play carries its place in the night (`stack_play["nth"]`, the night row's `nth`).

**The judge: the plays posted 7th or later in a night - at 40 graded under 52.4% covered the cap of 6 comes back by
itself** (`NCAAB_STACK_DEEP_NTH` / `NCAAB_STACK_DEEP_QUIT` / `ncaab_stack_deep_quit`; it reads the board's picks and
the night-before rows). The play's own judge (100 graded under 52.4%; it is at 47) still reads every stack play, and
the 1u's judge (30 graded) is unchanged.

## Call 5 - everything else still on the list

Decisions made 12/15 or later stand unless the 12/22 audit changed the evidence; where it did, it says so.

| item | verdict | the number |
|---|---|---|
| the altitude over at ½u until its judge | **NO - stays 1u** (12/15 stands) | live 15-12, +1.4u at 27 of 50; the rule 512-351 +13.1%; the audit found nothing on it. Its judge at 50 decides |
| the 🔍 hoops gap play's sizes | **closed - the play is PAUSED (12/22) and stays paused** | live 0-3, -5.0u; its own replay 14-17 +0.4%. It returns only through the five checks on games the pause never saw, at a Monday review |
| the suspension hold's off switch | **the hold stays on** (12/15 stands) | who plays is unknown - never false information |
| a college football spread play off a win that didn't cover | **not built** (12/15 stands) | 53.9% on 1,318 - a point and a half over break-even; its spread tag (60) reads next fall |
| boxing / UFC paper test and price tape; table tennis | **NO** (12/15 stands) | the UFC close beats every model; table tennis -4.1% on 4,422 |
| the hockey Dog +100..+150 at 2u (to 1u / ½u when its reads disagree) | **stays 2u** | hockey's 2u live 11-8, +11.0u; replay 142-124 +17.1%, placebo 2 of 2,000; the audit: hockey is the one sharp read. The "reads disagree" cell fails every robustness check (live 2-2) - a watch |
| the 12/17 dog options: every hoops slot dog at 2u · the 11/17 sizes back · the hockey floor skips the short dog · the read without the "+2 at a 15-point gap" | **NO to all four** | the slot live: posted at 1u 11-7 +5.8u, posted at 2u 3-6 -3.2u; the floor's short hockey dog 7-4 live; the last is a tracker lead (30 graded) |
| the weekly's undo options (1u stack back to ½u, the cap back to 3, the fallback hockey Dog back to 2u) | **NO** | the stack 28-19 live; the fallback's pool 52-63 +0.2% |
| the ⭐'s 2u never on a Dog missing its top scorer | **closed by call 1** | |
| the audit's leads (the road hockey Lock, the uncapped hockey stack, the NFL dog at a 65%+ team, the bad team at a good one, the football favorite the money left) | **tracker only** - each wired or killed by the Monday review at its judge (30 / 40 / 30 / 60 / 20), no asking | |
| the audit's #18 - "the rig would have posted N, we posted M" daily line | **YES - BUILD IT**; the 12/28 Monday review's first job | it needs a replay off the 8 AM tape with the day's own injury file |
| the audit's #19 - hockey's rested-dog-vs-back-to-back +3 | **stays** | the 💎's own judge (25 graded) decides |
| the skeptic's eight options (12/6) | **as decided 12/15** | |
| the February league-leader spread play | **YES, a January build** (12/15 stands) | ATS +11.4% on 470, 8 of 8 seasons; due before the 2/1 games |
| every paused spot ("back on = the owner's call": the blowout, hammered and engine early spots, the 🔍 college football play, the exam scan) | **stay paused**; from here a pause ends only by the five checks on new games at a Monday review | |
| 12/16: a headline-named QB read as "questionable" · record lines saying the D1 record | **NO to both** | a headline is not a report - never a guess; the D1 gate stays as built |
| the first-half line as a new market · a paid Odds API plan for live | **NO** | data only; no paid plan |
| the two bogus Dr. Bob rows (Bengals -2.5, Chiefs -4.5, 10/4) in `capper_drbob.json` | **DROP THEM** - on main (a study branch does not commit data files) | they are in no record of ours |
| older "owner's option" lines in CLAUDE.md / SPORTS_FINDINGS (the 💎 at 3u, every ½u at 1u, the NBA favorite play at 2u, the read-4 slot dog at 2u, the ⭐'s lift back, a "best time to bet" note) | **closed at their last verdict - NO** | none has new games behind it |
| the Odds API key (tennis answers 401) | not a decision - tennis runs on Bovada's plain request until a working key is in the repo's secrets | |

## The size tiers (live since 10/25, `d_live_out.txt`)

| tier | hockey | everything else |
|---|---|---|
| ½u | 24-8, +7.0u on 16u | 43-44, +0.7u on 43.5u |
| 1u | 0-2, -2.0u | 17-24, -3.3u on 41u |
| 2u | 11-8, +11.0u on 38u | 5-10, -7.4u on 30u |
| 3u | 0-1, -3.0u | - |

The board since 10/25: 100-97, +3.0u on 173.5u. Nothing in this file raises a size. Call 1 takes the last 2u off a
non-hockey play its own sizing calls thin; after it the 2u tier holds hockey's gated Dog / runner-up, the 💎s, the
football Dog and a 1u+ Lock / Dog under the ⭐. Call 4 adds ½u (1u on 3+ weights) plays of the one kind that is
winning live and beating its close.

## What was wired

| what | where | from |
|---|---|---|
| the ⭐'s 2u never on a Lock / Dog that is ½u by its own size | `sports.STAR_OWN_1U_FROM` / `STAR_OWN_1U_MIN` / `star_own_1u` in `best_2u_ok`; `star_half_dog_record` | 12/24 |
| the NBA dog on its second night waits until 4 hours before its tip | `sports.NBA_2ND_NIGHT_HOLD_FROM` / `NBA_2ND_NIGHT_HOLD_H` / `second_night_opens` / `second_night_hold` (in `post_board`) / `second_night_record`; `model["second_night_seen"]`, `leg["held_2nd"]` | 12/24 |
| a re-listed game with the prices left behind takes no new play until a second source confirms by team | `sports.RELIST_HOLD_FROM` / `RELIST_TOL` / `RELIST_CLEAR` / `RELIST_KEEP_D` / `relist_note` (in `run`, `quick`) / `relist_check` / `relist_hold` (in `post_board`, `sports_early.main_row`, `sports_early.stack_night`); `sports_verify.by_team` / `_RAW` | 12/24 |
| the stack play has no nightly cap; its deep plays' judge | `sports.NCAAB_STACK_NO_CAP_FROM` / `NCAAB_STACK_NO_CAP` / `NCAAB_STACK_DEEP_NTH` / `NCAAB_STACK_DEEP_QUIT` / `ncaab_stack_play_cap(iso, picks, early)` / `ncaab_stack_deep_record` / `ncaab_stack_deep_quit`; `stack_play["nth"]`, the night row's `nth` | 12/24 |

## Read at the Monday review (no asking - wire or kill at the judge)

- `sports.star_half_dog_record(picks)` - the NBA Dog at its own size (20 graded, 60%+ = the five checks for the raise).
- `sports.second_night_record(picks)` + the tracker's second-night 8 AM tag (60 graded, over +5% = the hold and the -1 off).
- `sports.ncaab_stack_deep_record(picks, early rows)` - the 7th-and-later stack plays (40 graded under 52.4% = the cap of 6, by itself).
- the first "🔀 re-listed game held / open again" line in the run log.
- everything the 12/22 audit listed (the caps, the night post, its tags, the NBA floor at 20).

## CLAUDE.md bullets to add

Paste above "ONLY PRODUCTIVE STUDIES". CLAUDE.md was not edited here.

- 🧠 FABLE DECIDED EVERY OPEN CALL - NOTHING IS "THE OWNER'S OPTION" ANY MORE (12/23 FABLE DECIDES (II); the owner, 12/15: "Fable makes the call on what makes us the most money"; 12/22: "Wire in whatever Fable finds, don't ask me"; 12/23: "I told you don't ask me shit its fables call"; results/studies/decisions_1223/README.md; tests test_decisions_1223_* (four)). Every "the owner's option / the owner's call" line in the bullets above and in SPORTS_FINDINGS is closed at the verdict in STATUS.md "Decided by Fable" - never put one to him as a question; the only thing that is his is changing a posted pick. A paused spot or a size comes back only through the five checks on NEW games at a Monday review, wired without asking. STANDING, not re-opened without new games: the altitude over 1u (judge at 50), the hockey Dog +100..+150 2u, the suspension hold on, no college football spread play, no boxing / UFC / table tennis, the hoops slot dog 1u, the 🔍 plays and the exam scan paused, the 💎 2u, no 3u tier, the February league-leader spread play a January build.
- ⭐ THE ⭐'s 2u NEVER SITS ON A PLAY THAT IS ½u BY ITS OWN SIZE (12/23 FABLE DECIDES (II), call 1 - the ⭐ Knicks +105 2u of 12/21, a thin NBA Dog with its top scorer out; sports.STAR_OWN_1U_FROM / STAR_OWN_1U_MIN / star_own_1u in best_2u_ok; test test_decisions_1223_the_stars_2u_*): from the 12/24 Pacific games the 12/1 raise (a Lock / a Dog of the Day at +150 or shorter = 2u under the ⭐) needs the play to be 1u or more by its OWN size; a ½u Lock / Dog - in practice every NBA Dog of the Day, whose own read is the close - carries the ⭐ at ½u. The raise on that play was 14 replay games (10-4, +12.5u on the added 21u; a random same-size draw as good about 6 times in 100 - over the bar; two standard errors under its win rate a +6% bet), the kind 1-5 this season, NBA dogs we bet 9-18 against 11.4 expected, the 2u tier outside hockey 5-10 -7.4u, and the 12/22 audit changed which NBA dogs clear the gate. About -4u a year IF the replay is the truth, nothing if the NBA Dog is an ordinary dog. A pick stamped before keeps its 2u; the hockey / football Dog at +150 or shorter is 2u by itself. THE JUDGE: the NBA Dog of the Day at +150 or shorter from 12/24 at its own size - 20 graded at 60%+ won = the five checks for the raise again (sports.star_half_dog_record). This narrows every "the ⭐ is 2u on a Lock / a Dog of the Day" above for picks dated 12/24 on.
- 🗓️ AN NBA DOG ON ITS SECOND NIGHT IS NO BOARD PLAY UNTIL 4 HOURS BEFORE ITS TIP (12/23 FABLE DECIDES (II), call 2 - this CHANGES the 12/15 "no hold" and wires the 12/1 option; sports.NBA_2ND_NIGHT_HOLD_FROM / NBA_2ND_NIGHT_HOLD_H / second_night_opens / second_night_hold; test test_decisions_1223_an_nba_dog_on_its_second_night_*): 8 AM is the best post for every other moneyline (the 12/22 audit) and the wrong one for this dog - at the morning price it is 351 of 1,076 against 378.2 (-12.2% against -6.0% for every dog), the close moves 0.8 points AGAINST it, at the close it is fair, and a top-3 minutes man sits 29.9% of second nights on word that comes after the board; the five we bet since 10/25 closed 2.7 points against us (the Trail Blazers +110 -> +150, the Nuggets +105 -> +154) while every other NBA dog we bet closed 1.8 points our way. From the 12/24 games an NBA moneyline DOG whose own last game started inside the 29-hour clock is not a candidate until 4 hours before its tip; then it posts like any mid-day add if it still clears every rule at the price then. At 8 AM the board takes the next play in line - no waiting card. Nothing else waits (favorites, spreads, totals, rested dogs, other leagues). The -1 stays. The leg carries the morning price (held_2nd; sports.second_night_record); the tracker's 8 AM-price tag still logs every such dog - over +5% at 60 graded = the hold and the -1 both off. About a dozen plays a season.
- 🔀 A GAME RE-LISTED WITH THE PRICES LEFT IN THEIR SLOTS TAKES NO NEW PLAY UNTIL A SECOND SOURCE HAS THE SAME PRICE ON THE SAME TEAM (12/23 FABLE DECIDES (II), call 3 - the 12/21 daily's option (b); sports.RELIST_HOLD_FROM / relist_note / relist_check / relist_hold, sports_verify.by_team; test test_decisions_1223_a_game_relisted_*): the first pairing was right in the three "STAYED" lines the log held and the LAST look in 17 of 21 tape jumps - "the price follows the team first seen" is a guess and is NOT wired. From the 12/24 games a game the feed re-listed that way (remembered in data/sports/relist.json for 8 days by the run that saw it) is closed to every new board pick and early play until Action Network's consensus line or BetRivers, matched by team NAME whichever way round they list the game, shows both teams' prices inside 4 points of win chance of ours and clearly not the other way round; the other way round = "ESPN HAS THE PRICES ON THE WRONG TEAMS" (loud, no play); a misfit or a quiet source = no play, never worked around. Totals are not held; a posted pick is never touched. About 1 neutral-site college hoops game in 15, for part of a day.
- 🏀 THE SPREAD STACK PLAY HAS NO NIGHTLY CAP (12/23 FABLE DECIDES (II), call 4 - this REPLACES the cap of 6 of 12/21 and its "never re-propose no cap before a January"; sports.NCAAB_STACK_NO_CAP_FROM / NCAAB_STACK_NO_CAP / ncaab_stack_play_cap(iso, picks, early); test test_decisions_1223_the_spread_stack_play_has_no_nightly_cap_*): the place in the night's order says nothing (2nd 52.5%, 4th 58.0%, 9th and later 67.4%) - the pool is the bet (784-595, 56.8% / 57.0%, 6 of 6 seasons); what a cap of 6 leaves out is the same bet (98-67), no cap is +14.6u a season against +12.5u with both halves up, 6 of 6 seasons and the worst stretch SMALLER (-8.2u against -8.8u), three quarters of the left-out plays are January and February, live the stack is 28-19 and the sides we did not post 14-6, and a night's plays are separate bets (the audit, 1.03x). From the 12/24 games every stack play that clears posts, the night before and at 8 AM (a deep Saturday can carry 15+; the replay's deepest 17, 9.5u); each carries its place in the night (stack_play["nth"] / the night row's nth). THE JUDGE: the plays posted 7th or later - 40 graded under 52.4% covered = the cap of 6 again, by itself (NCAAB_STACK_DEEP_NTH / NCAAB_STACK_DEEP_QUIT / ncaab_stack_deep_quit). The play's own judge (100 graded) and the 1u's (30) are unchanged.

**Amendments to bullets still waiting in other READMEs (paste those with these edits):**

- `audit_1222/README.md` bullet: "back on = the owner's call" (the 🔍 hoops gap play, the exam scan) -> "back on only through the five checks on new games at a Monday review"; in "STAYS, never re-ask without new games" strike "the stack play's ... cap" (call 4 took it off) and add "8 AM for every moneyline except the NBA dog on its second night (12/23)"; "(3) ... the ⭐ never raises past one" stands.
- `weekly_1221/README.md` bullet: "(2) THE STACK PLAY'S NIGHTLY CAP IS 6 ... NO CAP is THE OWNER'S OPTION ... never re-propose it before the cap of 6 has run a January" -> add "REPLACED 12/23: no nightly cap from the 12/24 games (the bullet above)"; "NOT MOVED ... THE ⭐'s 2u ON THE NBA DOG OF THE DAY ... the owner's options ..." -> "MOVED 12/23: from the 12/24 games the ⭐ on a ½u Dog stays ½u (the bullet above)".
- `daily_1221/README.md` bullet: "THE OWNER'S OPTIONS, not wired: the price follows the team ...; no new play ... until a second source confirms" -> "DECIDED 12/23: no new play until a second source confirms by team; the price-follows-the-team guess is not wired".
- `daily_1220/README.md` bullet: "THE OWNER'S OPTION, not wired (the cap is his 11/14 number ...)" -> "DECIDED 12/23: no nightly cap from the 12/24 games".
- `daily_1218/README.md` bullet: "THE OWNER'S OPTION / the Monday sizing review, not wired: the fallback Dog at ½u" -> "WIRED 12/21 (the weekly review)".

## Limits

The replay behind calls 1 and 4 runs at the closing price with no injury report; live posts at 8 AM (or the night
before) with one. Call 1 is decided against a replay that says the opposite, on 14 plays - its judge is 20 live
plays, months away. Call 2 rests on one study (z 1.8 on wins) plus five live bets; the hold itself has never run.
Call 3 was written without a live re-listing in hand. Call 4's clean half holds 15-7 on the 7th-and-later plays -
the case is that the order is noise and the pool is 1,379 plays, not that deep plays are special. None of this can
promise next week.

## Files

`d_live.py` / `d_live_out.txt` · `d_second_night.py` / `d_second_night_out.txt`
