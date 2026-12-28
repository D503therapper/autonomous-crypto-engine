# 12/28 - THE DEEP REBUILD

The owner, 12/28: "Our engine is just so bad now. It makes these mistakes on the breakdowns of who's out. We can't even
win units anymore. Like our engine's gone complete to shit. Like Fable needs to figure this out. I don't care how long
it takes. So run it and fix it. The engine is terrible now." Fable's call (CLAUDE.md, Roles). Nothing here is a question.

Two jobs: **A - winning units** (is each kind the core board bets an honest edge against the close, and where is the
read too small or too big) and **B - never wrong about who plays** (a second source behind every pro injury claim).

- **No posted pick, price or size was touched.** Every change is a dated switch for a game on / after the **12/29
  Pacific day** (`None` = off); the one new size is STAMPED on the pick when it posts.
- Data on disk only for the studies (the game files, the box files, the paid odds history already here). No paid odds
  pulled. No request could leave this session (every sports host is blocked) - job B's reader is written for GitHub
  Actions and tested on fixtures; what that leaves unverified is listed at the bottom.
- Tests: `test_rebuild_1228_*` (four) in `sports_test.py`; the suite: exit 0.
- What landed in the last 48 hours was NOT redone (the core board, the rest gap, the truth sweep, the Evans fix, the
  12/22 audit). This reads what those could not: **the replay rig, which was not on the machine.**

## What was really wrong, plain

1. **Nobody could check the engine against its own history.** The replay rig lived in one machine's cache; the 12/22
   audit and the 12/27 overhaul had to quote old outputs. It is rebuilt here (`rig.py`, one league at a time, today's
   code): **21,220 hockey sides over NINE seasons** (five of them, 2018-23, never replayed by anyone), 21,322 NBA sides
   (nine seasons), 19,614 college hoops moneyline sides (three seasons).
2. **The read is not broken - hockey's is real on every season, and the core board is the right board.** December is
   the bounce plus the kinds the overhaul already cut. The rebuild finds ONE size that was too small and nothing that
   has to come off.
3. **The who's-out mistakes had one root left:** before game day every pro injury claim stood on ESPN's feed alone.
   The cards had ten fixes on 12/27; the source had none. Job B gives every pro league a second witness.

## A. THE READ, KIND BY KIND

### A1. Hockey - nine seasons at the close (`h1_hockey` .. `h7_fav`, `h5_board`)

`old` = 2018-19 .. 2022-23 (no rig ever ran them), `mid` = 2023-25, `held` = 2025-26, `now` = this season.

| | all | old | mid | held | now |
|---|---|---|---|---|---|
| **a point of dog score is worth** (slope of won - close on the score) | **+0.85 (z +8.0)** | +0.86 | +0.86 | +0.80 | +0.86 |
| **a point of the weighed favorite read is worth** | **+1.49 (z +7.4)** | +1.37 | +1.55 | +1.60 | +1.72 |
| every dog at the gate (6+) | **299-299, +15.5%** | +7.6% on 271 | +16.4% | +31.1% | +22.6% |
| ... a random 598 dogs as good | 0 of 2,000 | 85 of 2,000 | 10 | 7 | 72 |
| every dog +100..+350 (the base) | -5.0% on 9,211 | -5.4% | -6.5% | +1.8% | -9.9% |

- **Every season the score points the right way** (by season +1.08, +1.16, +0.42, +0.82, +0.83, +0.95, +0.77, +0.80,
  +0.86). 7 of 9 seasons the gated dogs made money at the close; a point worse than the close they are still +12.8%.
- **The dose is a straight line**: score under -6 -21.8% (0 of 9 seasons up), -6..-3 -10.3%, -3..0 -7.7%, 0..3 +0.9%,
  3..6 +5.6%, 6..8 +13.6%, 8..10 +13.7%, 10+ 15-4.
- **Honest about the early seasons:** the board the rig makes went +5u, +2u, -1u in 2018-21 and +5u in 2021-22 - the
  box-score weights (shots, giveaways, ice time) have no files before 2021 - then +44u, +24u, +16u, +49u and +12u so
  far this season. Live since 10/25 hockey is +12.5u; the rig says +12u for the same weeks. **The replay and the live
  record agree to half a unit** - the opposite of the NBA-dog / football drift the overhaul cut on.
- **The price (the paid 8 AM look of 2021-23, no line-move weight in the score - the clean row):** by the close the
  market has moved TO our gated dogs by +0.58 points (t +3.5) while every dog drifted -0.18 the other way. 8 AM is
  the right time; nothing moved.
- **Every part of the score** (`h3_parts`): the direction holds for the shots gap (z +3.5), tired vs rested (+4.2),
  the second night after a 3+ goal win (+4.4), the top ice-time man who sat (+2.9), giveaways on the road (+2.8), the
  slumping goalie across (+2.8), out-shot (+2.8), puck luck (+2.9 / +2.0), both lost their last (+2.4). Noise, as the
  12/22 audit said: the hot goalie / stars, the rested-dog-vs-back-to-back +3 by itself (+1.3), out-hitting (+0.9).

**What was tested and what happened:**

| # | question | verdict | the numbers |
|---|---|---|---|
| 1 | **Is the hockey favorite value play (½u) the right size?** | **WIRED - 1u, stamped** | The favorite -150..-101 the board posts (a real play, its weighed read a point over the REAL price): **93-47, +14.2% at the close** - old +14.3% on 29, mid +12.3% on 55, held +18.6% on 36, now +11.1% on 20; 7 of 8 seasons; a random 140 favorites of the band as good 20 of 2,000; a point worse than the close +12.3%; **live 15-2**. A quarter of Kelly a standard error and a half under the estimate is 1.1u. The 11/17 plan kept it ½u on the 2023-26 board alone ("never size these up without new evidence") - five more seasons and the live record are the evidence |
| 2 | Should MORE favorites post (the ones the same read likes that the board turns away - 53-56%, no named reason)? | **NOT WIRED** | 96-67, +5.3%, a random set as good 245 of 2,000; the 53-56% ones +3.9%. The gates are in the right place |
| 3 | **The dose STUDY_CAP hides** (the 12/22 lead: the uncapped stack at 9+) - a 3u tier, or 1u under 9? | **NOT WIRED - both stay 2u** | Every gated dog: 9+ 104-78, +30.9% against +8.7%. But on the plays the BOARD makes (the Dog / the runner-up at +100..+150) 9+ is 80-61, +24.2% against 142-143, +9.6% - **a random 141 of them as good 213 of 2,000**; on the five seasons nothing was fit on +13.2% against +8.5% (785 of 2,000); the under-9 dogs did better in 4 seasons of 9, this one included (14-10 against 6-6). 3u at 9+ would have made +3.7u a season more with a worst stretch x1.31 - more money by betting more on a dose that is only there in the seasons the weights were fit on. The 12/22 tracker tags keep judging it |
| 4 | Re-fit every part's SIZE walk-forward (`h4_refit`) | **NOT WIRED** | Fit on the seasons before, scored on the next: +20.2% against the hand score's +19.4% on the same number of dogs, better in 2 seasons of 6, worse this season (+14.4% against +22.6%). The hand weights stay |
| 5 | A hockey floor play needs a dog score of 3+ (the read's own slope says a dog needs ~2.6 to pay the vig) | **NOT WIRED - a switch left OFF** | The floor's dogs at 0..3: 97-125, +2.5% (a point worse +0.1%) - thin, not losing; at 3+ 104-129, +5.3%. The board without them makes 0.2u a season LESS. `sports.FLOOR_MIN_SCORE_FROM = None` |
| 6 | The gate (6) | **STAYS** | 3..6 +5.6% at the close, +3.0% at the early price, a point worse +0.6% - no play under it |
| 7 | The gated Dog at home | **the record only** | 23-29, +1.0% on 52 against 207-212, +13.4% on the road - 52 bets |

**The hockey board, today against the rebuild** (`h5_board.out` - the Dog, the runner-up, the floor, the favorite
value play as the live board posts it, sized as on 12/28):

| at the close, nine seasons | record | units | a full season | worst stretch |
|---|---|---|---|---|
| today | 608-623 | +155.6u on 1,205u (+12.9%) | +20.1u on 146u | -18.0u |
| **the rebuild (the favorite value play 1u)** | 608-623 | **+163.9u on 1,270u (+12.9%)** | **+21.3u on 154u** | **-17.8u** |
| not wired: 2u / 3u at 9+ | | +181.9u | +23.8u | -23.6u |
| not wired: the floor at 3+ | | +152.8u | +19.9u | -22.9u |

At the early price (2021 on; from 2023 the rig's line-move weight has seen the close, so this column flatters us):
+33.2u -> +35.9u a season.

### A2. College hoops (`c1_cbb.out`, three seasons on today's code)

- **The dog slot is a real edge at the close, this season too:** the slot's dogs 54-51, **+21.6%** (2024-25 +19.4%,
  2025-26 +20.0%, this season +25.3% on 37; a random set of dogs as good 41 of 2,000; a point worse +18.8%). The
  overhaul kept it as "wins, no close" - the replay on today's code says the close backs it. Live 18-14. **1u stays**:
  the 12/17 review took the 2u tiers off two weeks ago and nothing here says one cell beats its siblings (the read at
  4..5 +29.3%, at 6+ +16.5%, at 5..6 7-9).
- The favorite side (the max play / the favorite slot: the weighed read 56%+ and over the real price) 53-26, +16.4%
  (+20.1% / +17.9%, this season 1-2). Stays.
- **The spread stack play and the altitude over were NOT re-run** - they are not moneylines, their own replays are
  days old (56.9% on 1,379 / 9 of 9 seasons) and nothing new exists that those could not see. No repeats.

### A3. The NBA (`n1_nba.out`, nine seasons)

- **The NBA favorite play: 134-75, +10.8% at the close** (z +2.5; 6 of 9 seasons; a random set of band favorites as
  good 6 of 2,000; a point worse +9.0%). 2018-23 +2.8% on 138, 2023-25 +12.4%, 2025-26 22-4. **1u stays** - the
  seasons its weights were found on are the flat ones, so it does not earn 2u (the answer the 11/17 and 12/1 studies
  gave on thinner rows).
- **The dogs the overhaul turned off stay off.** The NBA floor 217-286, +3.3% (a point worse +0.9% - a coin), the
  general floor's second NBA dog -2.0%. The gated NBA Dog of the Day is 79-85, +14.7% over nine seasons - and **1-6
  this season** with the dog score's slope at +0.35 (z 0.5): it comes back the way the overhaul said, on new games.

### A4. The board, now against the rebuild - a season

| | staked | if the replays are right | what to count on (half; the slot dog a third) | worst stretch |
|---|---|---|---|---|
| hockey, today | ~146u | +20.1u | +10u | -18.0u (nine seasons) |
| **hockey, the rebuild** | ~154u | **+21.3u** | **+10.6u** | **-17.8u** |
| the spread stack | ~146u | +14.6u | +7u | |
| the altitude over | ~94u | +12u | +6u | |
| the college hoops slot dog | ~100u | +16u (the rig: +21.6%) | +5u | |
| the NBA favorite play, NBA / hoops favorites, the NBA over | ~30u | +3u (the rig: +10.8% on 23 a season) | +1u | |
| **THE CORE, today** | ~516u | +65.7u | **+29u** | -15u to -20u |
| **THE CORE, the rebuild** | ~524u | **+66.9u** | **+29.6u** | -15u to -20u |

The honest sentence: **the rebuild adds about a unit a season.** What it changes is how sure the number is - the
engine's biggest piece (hockey) is now measured on nine seasons instead of three, its board made money in 8 of them
at the close, and the rig and the live record match. The fix for "we can't win units" was the 12/27 cut (football and NBA
dogs were -10u of the season's flat line); this says the cut kept the right things.

## B. NEVER WRONG ABOUT WHO PLAYS - A SECOND SOURCE FOR THE PROS

**The hole.** The 11/23 rule's last open line: "still single-sourced: the pros' injury statuses before game day (ESPN's
feed alone)". The 12/26 daily: on our NFL cards the men that feed alone had OUT for the other team played 6 of 15.

**The source (`sports_data.PRO_PAGE` / `pro_page_injuries` / `second_source`).** The public pro injury pages of the
site the college reads already use every run (`covers_ncaab` / `covers_ncaaf` answer a plain request - 365 and 138
teams on the last read): one page a league - NBA, NHL, NFL. Read as itself (`sports_http.HDR`), parsed by the college
reader (a pro block is keyed city + nickname - two teams share Los Angeles and New York), the pros' own words read
("IR" / "PUP" / "NFI" = Injured Reserve, "Game Time Decision" = questionable). One request a league every 25 minutes
at most (a small file memory, `data/sports/second_src.json` - the live watcher reads injuries every few minutes); a
failed read leans on a copy under 90 minutes old, then goes QUIET. Fewer than 20 teams placed = a broken read = quiet,
never "nobody hurt".

**It is a WITNESS, never a list.** Its rows go in `sd.INJ_SRC` under "covers" beside ESPN's and are NOT merged into
the rows the read weighs. So it can only make a claim more careful:

| what the two sources say about a man on the OTHER team | the read | the card |
|---|---|---|
| both have him out (or a long list / the official report) | counts him | may argue on him |
| **one has him out, the other doesn't list him** (NBA / hockey) | the POINTS stay - the feed's outs were 21 of 23 right in the NBA and 11 of 11 in hockey against the box scores, and hockey's read is the one that wins: a page a few hours behind must not strip it - but he is **no named reason** of the team across (a play still needs another reason to post) | **no line argues on him** (`opp_out_single` -> `sports_card_check.unsure_out`) until both carry him or game day confirms; the 🚑 header still lists him |
| **they DISAGREE** (one out, one questionable / day-to-day) | **he lifts nobody** - the absence points, the depth weight and the reason come back off (`opp_out_soft`, the 12/27 machinery, now in the NBA and hockey too) | questionable - the ❓ line, the cautious word (the 11/23 rule, now with a second source to disagree) |
| the NFL: the feed alone | lifts nobody (12/27, unchanged) - and two sources now make it SURE before game day | no argument |

And on our own cards:
- **"Off the injury report" is never said of a man the second source still lists** - the board's watch, the card's 🔄
  lines, the early box's watch and the 🏀 NBA over's "he is back" (`sports.second_still_lists` / `second_listed`,
  `sports_early._second_lists`). The Avdija case (dropped off ESPN's feed for one run, out at the tip) had a
  two-runs rule; now it also has a second list.
- **A man the card NAMES whom only the second source lists** (the feed is silent) **reads questionable** - never
  praised, never "in the lineup", a 🔄 Update when it is news (`sports.second_only` -> `card_report_status`; a short
  spelling is matched to the name as the card writes it, two names it could be = no guess).
- **A posted card catches up:** an unsure man both sources later carry comes off the unsure lists (`fresh_card_facts`).
- **The bug check** (`sports_verify.quiet_second` -> `health_lines`): a pro league with a live card whose second
  source did not answer = `double check: SECOND INJURY SOURCE QUIET - nba: ...` every hour until it answers. A quiet
  page changes nothing on the board (the leagues read as they did on 12/28) - it is said, not worked around. The
  hourly "N confirmed by a second source / N single-sourced" line now counts the pros' claims for real.

**What it deliberately does NOT do:** add a man to the read, hold a pick, or change a posted pick. A hold on OUR key
man off the second source alone is the next step once the page has been seen live (a stale row there would hold
plays for nothing - the college reader's stale-row rule is applied, but unproven on the pro pages).

**Hosts the workflows need:** `www.covers.com` - already reached every run by the college reads. Nothing new.

**Other sources looked at:** the NBA's official injury report is a PDF on a static host with a file name that
changes with the hour (no PDF reader in the repo, the host unreachable from here - not written blind); the NHL has
no league injury report (its starting goalies already come from the goalie page); Rotowire's tables answer a plain
request with 5 rows (source_status: "under 20 rows, not used") - quiet, not worked around.

## Switches (None = off)

| switch | value | what |
|---|---|---|
| `sports.REBUILD_1228_FROM` -> `NHL_FAV_1U_FROM` / `NHL_FAV_1U_UNITS` | "2026-12-29" / 1.0 | the hockey favorite value play, stamp `pk["nhl_fav_1u"]` (`mark_rebuild_1228` in `post_board`; `nhl_fav_1u` in `units_for`, the sizing check and the audit) |
| `sports.FLOOR_MIN_SCORE_FROM` / `FLOOR_MIN_SCORE` | None / {"nhl": 3.0} | NOT wired - a league's own floor bar |
| `sports_data.PRO_PAGE_FROM` / `PRO_PAGE` / `PRO_MIN_TEAMS` / `PRO_PAGE_EVERY_MIN` / `PRO_PAGE_KEEP_MIN` | "2026-12-29" | the pros' second injury source |
| `sports.SECOND_SRC_FROM` / `SECOND_SRC_LEAGUES` | "2026-12-29" / ("nba", "nhl") | what the read and the cards do with it |

## Not verified live

- **The pro pages' shape.** The reader is the college one (the block marker, city then nickname, the row layout) and
  the fixtures are built on that shape; no pro page could be fetched here. The first run prints
  `nba second injury source: N teams (M men)` or the reason it went quiet, and the bug check names a quiet league.
  `results/pages/urls.txt` holds the three URLs - the `fetch_pages` workflow captures them whole on the push, so the
  next session can read the real pages against the parser.
- How often the two sources disagree, and how far behind the page runs (the health line's "single-sourced" count is
  the read).
- The 1u stamp on a real hockey favorite value play in a live `post_board` run (the dry run offline holds the board
  on stale prices; the tests drive the stamp, the size, the sizing check and the audit).

## Scripts

`rig.py` (the one-league replay - `dogs_1117/funnel6.py`'s board on today's code; rows -> `~/.cache/d503_rebuild1228`,
never the repo) · `hlib.py` (the loader, the early price) · `h1_hockey` (calibration, the dose, the kinds) ·
`h2_cells` (every cell at the close and the early price) · `h3_parts` (every part of the score) · `h4_refit` (the
walk-forward re-fit) · `h5_board` (today against the rebuild) · `h6_misc` · `h7_fav` (the favorite value play, the
dose on the board's plays, the floor, the price) · `n1_nba` · `c1_cbb`. To rebuild the rows:
`python results/studies/rebuild_1228/rig.py nhl 2018-10-01 2020-09-30 ~/.cache/d503_rebuild1228/rows/nhlA.jsonl` (four
chunks cover hockey in about an hour on four cores; `nba`, `ncaab` the same way).

## THE PROPOSED CLAUDE.md BULLET (written here, NOT added - paste it above "ONLY PRODUCTIVE STUDIES")

- 🏗️ THE 12/28 DEEP REBUILD - THE RIG IS BACK, HOCKEY IS REAL ON NINE SEASONS, AND EVERY PRO INJURY CLAIM HAS A SECOND WITNESS (the owner, 12/28: "Our engine is just so bad now. It makes these mistakes on the breakdowns of who's out. We can't even win units anymore ... I don't care how long it takes. So run it and fix it"; results/studies/rebuild_1228/README.md; tests test_rebuild_1228_* (four)). THE RIG (rig.py - one league at a time on today's code, rows in the machine's cache): 21,220 hockey sides 2018-19 -> 12/27/2026 at the close, five seasons no rig had replayed. A point of hockey dog score is worth 0.85 of a point of win chance (z +8.0, every era +0.80..+0.86), a point of the weighed favorite read 1.49 (z +7.4); the gated dogs 299-299, +15.5% (7 of 9 seasons, a random 598 dogs as good 0 of 2,000); the paid 8 AM look says the market then moves TO our gated dogs (+0.58 points); the rig's board made +12u this season where live made +12.5u. FROM THE 12/29 GAMES (dated switches, None = off; no posted pick touched): (1) 🏒 THE HOCKEY FAVORITE VALUE PLAY IS 1u, was ½u (sports.NHL_FAV_1U_FROM / NHL_FAV_1U_UNITS / mark_rebuild_1228 / nhl_fav_1u, stamp nhl_fav_1u at the post - a posted play keeps its ½u): 93-47, +14.2% at the close, every era up, 7 of 8 seasons, a random 140 band favorites as good 20 of 2,000, a point worse +12.3%, live 15-2. NOT WIRED, with the numbers - never re-propose without new games: the dose STUDY_CAP hides (on the plays the board makes the uncapped stack at 9+ is +24.2% against +9.6%, a random set as good 213 of 2,000, +13.2% against +8.5% on the seasons nothing was fit on - no 3u tier, no cut to 1u), a walk-forward re-fit of the weights' sizes (better in 2 seasons of 6), more favorite plays (the ones the board turns away +5.3%, placebo 245), a floor bar of 3 (the floor's dogs at 0..3 +2.5% - sports.FLOOR_MIN_SCORE_FROM None), 2u on the NBA favorite play (134-75, +10.8% over nine seasons but +2.8% on 2018-23), the NBA Dog back (79-85, +14.7% over nine seasons, 1-6 this season). The college hoops dog slot is +21.6% at the close on three seasons of today's code, this season +25.3% - it stays 1u. (2) 🔁 THE PROS' SECOND INJURY SOURCE (sports_data.PRO_PAGE / pro_page_injuries / second_source / PRO_PAGE_FROM; sports.SECOND_SRC_FROM / SECOND_SRC_LEAGUES): the public NBA / NHL / NFL injury pages of the site the college reads use, a plain request a league every 25 minutes at most, kept in sd.INJ_SRC under "covers" beside ESPN's rows and NEVER merged into the rows the read weighs - a WITNESS that can only make a claim more careful. A man on the OTHER team: both sources out = sure; ONE source out and the other silent (NBA / hockey) = the read keeps his points (the feed's outs were 32 of 34 right there) but he is NO named reason of the team across and NO card line argues on him until both carry him or game day confirms (sports.opp_out_single -> sports_card_check.unsure_out); the two DISAGREE = he lifts nobody (opp_out_soft - the 12/27 NFL machinery in the NBA and hockey) and reads questionable on the card; the NFL's feed-alone rule is unchanged and two sources now make an out SURE before game day. "Off the injury report" is never said of a man the second source still lists (second_still_lists - the board's watch, the 🔄 lines, the early box, the NBA over); a man the card names whom ONLY the second source lists reads questionable (second_only -> card_report_status). A page that doesn't answer or places under 20 teams goes QUIET, the board reads as before, and the bug check says "SECOND INJURY SOURCE QUIET - <league>" every hour (sports_verify.quiet_second). Never a pick held or a posted pick changed off it. Hosts: www.covers.com (already read every run). NOT VERIFIED LIVE: the pro pages' shape - the first "second injury source: N teams" line is the check.
