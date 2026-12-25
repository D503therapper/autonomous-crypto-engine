# 12/25 daily studies

The daily routine - the board check, THE LEAN SWEEP (the owner, 12/24: "We are not doing leans I told you that"),
yesterday's picks, the lead tracker and the day's reads - under the standing bar. Every open call is decided here and
wired; nothing in this file is a question.

**In one line:** **ONE PLAY (Rams +166 ½u, the daily floor - by its rules; no ⭐, no NBA play, the second-night hold
had nobody to hold). THE LEAN SWEEP FOUND FIVE MORE DOORS BESIDE THE TWO SHUT ON 12/24 AND SHUT THEM ALL AT THE ROOT -
none had posted a lean since 11/16 except the Eagles +6. ONE CARD BUG FIXED (the 4th-down line said counts that argued
for the other coach). YESTERDAY 1-0, +0.47u - THE EAGLES +6 COVERED, AND IT WAS THE LEAN BUG, NOT AN EDGE (half a
point worse than the close). THE NBA FLOOR IS STILL 6-13 AT 19 OF 20 - NO 20TH PLAY ON CHRISTMAS. NOTHING ON THE
TRACKER IS AT A STATED JUDGE. NO NEW STUDY CLEARED THE "NEVER ANSWERED" BAR - ONE LIVE READ, NOTHING WIRED FROM IT.**
No posted pick, price or size changed. No new weight.

Tests (two, in `sports_test.py`):
`test_daily_1225_lean_sweep_no_path_posts_a_lean_in_disguise_from_the_12_25_games`,
`test_daily_1225_board_check_the_fourth_down_line_is_said_only_when_its_counts_argue_for_us`.

## 1. The board check (12/25, Christmas)

Eight games on the Pacific day (five NBA, three NFL). `board.py 2026-12-25` -> `board_out.txt`;
`shown.py 2026-12-25` -> `shown_out.txt` (the card as the page shows it).

| what | check |
|---|---|
| picks.json for 12/25 | ONE play: **Rams +166 ½u** at the Seahawks, posted 16:00 UTC (8:00 AM PT) - the daily floor. The preview's +169 was +166 at the post; the second source had +165 (confirmed) |
| why it is on the board | the board had no other unit play, so the floor's one-a-day play may be a dog under a score of 0 (dog score -2.57 - FLOOR_SECOND_SCORE: the SECOND floor play needs 0+, the day's one play does not). An NFL ROAD dog (the home ones are off the floor), +100..+350, three named reasons (the Seahawks without RB Zach Charbonnet; the Seahawks the more banged-up side, 2 regulars to 1; the line move), the own read not fighting. The weighed read 34.1% against 37.6% the price needs - a floor play is a thin edge by design and says so (½u) |
| the quarterbacks | Stafford / Darnold, each called by chart + box - no QB line on the card, none needed |
| the ⭐ | none - "no unit play whose read beats its price (we don't force one)". Right: the ⭐ never goes on a play whose read is under its price |
| the pick check / slate check | 1 checked, 0 held; 8 games / 8 looked at / no problems |
| the NBA (five Christmas games) | **no NBA play.** The floor's own log line: Knicks +164 (score +0.58) and Heat +191 (+5.09) carry no named reason - the own read fights both; Thunder +155 waits on a questionable key man, Warriors +160 on Stephen Curry (questionable). No Dog, no favorite play |
| the 🗓️ second-night hold (first live night) | nobody to hold - no NBA game on 12/24, no team on a second night. No "🗓️ second night" line in the log, as the 12/24 dry run said |
| the NBA floor's judge | **did not act - there was no 20th play.** Still 6-13 at 19 of 20 (NBA_FLOOR_QUIT: 20 graded under 35% = no more posts) |
| the early box | nothing open for today |
| the card audit | 1 card, 0 problems, quality 100; four men "only ESPN says so" (the standing single-source note) |
| tennis | **the Odds API key still answers 401** (the standing open item) - no new tennis prices, the last ones stay |

### The card, line by line (`shown_out.txt`)

Under the pick: "🚑 Plus money on Rams, we'll take our shot — the Seahawks gotta play without RB Zach Charbonnet." -
allowed: by the engine's own count the Seahawks are clearly the more short-handed side (2 regulars of theirs out
to 1 of ours; the page's whole-card check keeps the line). Six of the seven body lines are true and for our side (the Seahawks 2-4 in one-score
games, the Rams 4-2 on the road, 23 scored / 19 allowed, 6 of the last 10, the 30-23 win over the Cowboys, 4 of the
last 6 against the spread). Bottom line "Rams at +166. Half a unit." - the size, plain.

### Bug - 🎲 the 4th-down line said counts that argued for the OTHER coach

"🎲 4th and short between their own 40 and the other 30 this season: Rams went for it 4 of 7 times, Seahawks 3 of 5
(last season 8 of 9 vs 3 of 8)." - 4 of 7 is LESS than 3 of 5. The weight behind the line reads a smoothed rate with
last season in it (the Rams' coach does go for it more over the two years); the line SAID this season's plays first,
and those were the Seahawks' edge. A count is said only when it argues for us.

**Fixed at the root and on the page:** `sports_go4.card_line` writes the line only when this season's own counts argue
for our side, and adds last season's only when they argue too (`sports_go4.ARGUES`, False = as before); the page's
check cuts a 🎲 line whose counts do not argue for us on a card already up (`sports_card_check.go4_nothing`, in
`for_us` -> "a line that says nothing for our side"). Today's card shows six fact lines now (its floor). The weight,
the pick, the price and the units are untouched.

## 2. 🚫 THE LEAN SWEEP

The owner, 12/24: "We are not doing leans I told you that." The Eagles +6 (-106) went up 12/24 at 23:43 UTC at ½u as
the "one-game pick" on a 49% read, labeled SLIGHT LEAN, bottom line "Lean it" - with units on it. Two fixes were live
from the 12/25 games (`sports.SOLO_LEAN_OFF_FROM` / `solo_lean_gone` - the one-game fallback; `sports.lean_gone_pick`
- the pre-post backstop). The sweep read every path that can post a pick - `make_board`, `post_board` (the ladder, the
tagged plays, the night games), `rule_check`, `units_for`, `night_pick`, `plays`, the floor / NBA floor, the Dog and
its hockey fallback, the ⭐ (no forced one), the early box (`sports_early`), the live watcher's grader and mid-day
posts (they all go through `post_board` + `rule_check`), `keep_posted`, the merge drivers (`tools/merge_json`).

**What every posted pick since 11/17 says** (`lean_scan.py` -> `lean_scan_out.txt`; 138 straight picks):
exactly TWO carry a lean-grade leg with units - the Eagles +6 (the leak) and the Avalanche +100 2u of 12/18 (a real
unit play, the hockey fallback Dog, with the wrong LABEL on its leg). No other lean reached the board.

| # | the door | was it open | fix (all from the 12/25 games, `sports.lean_off`) |
|---|---|---|---|
| 1 | the one-game day's fallback "side likeliest to win" | YES - the Eagles | shut 12/24 (`solo_lean_gone`) |
| 2 | **the one-game pool itself**: `good()` lets a 53-56% favorite in and `leg_tier` calls it "lean" (a strong lean); the one-game path picked by win %, so that side could go up AHEAD of a real value side - sized like a unit play | YES (the backstop would pull it, and then the day posts nothing even when a real play was there) | `sports.solo_real`: the one-game pool holds only lock / value grade sides |
| 3 | **the one-game pick was exempt from the money check** ("a one-game day always carries units") - units on a price its read does not beat | YES | `rule_check`: a one-game pick is under "units on a price its read doesn't beat" like every unit play |
| 4 | **the night-game waiting flip**: a Monday / Thursday pick still waiting on news at its deadline was flipped to `lean: True` inside `rule_check` | open in code; the 12/24 backstop pulls it (confirmed) | shut at the root: no flip - the pick is HELD as a failed pick check |
| 5 | **a one-game pick FLAGGED a lean still got ½u** in `units_for` (the 10/1 "always units" branch ran before the lean branch) - so it was never a "no-units lean" and `strip_leans` / the merge never took it out | open in code (nothing sets that flag today) | `units_for`: a one-game pick flagged a lean carries none - it is a lean, stripped on load / save |
| 6 | the backstop read only kinds solo / night | narrow | `sports.LEAN_BACKSTOP_KINDS`: solo, night, play, lock |
| 7 | **the hockey fallback Dog's leg labeled "lean"** (it is a studied unit play that does not pass `good()`, so `leg_tier` said "lean" and the pick's tier read "lean" at 2u - the Avalanche) | a wrong label, not a lean | `sports.dog_leg_tier`: a Dog's leg is never labeled a lean |

**Checked and shut already (nothing to fix):** `night_pick`'s lean fallback (returns none - LEANS_GONE); the ladder's
replacement leans and the lean day (skipped); `viewer_leans` (none); the lean rows of the plays loop and the night
loop (dropped before they post - `is_lean_pick`); the forced ⭐ (off since 11/12); the forced / near Lock (off since
10/2); the backup Lock (its own read 56%+ over the price - a unit play); the tagged plays (floor, NBA floor, runner-up
dog, NBA favorite, hoops slot, stack, max play - each a value play by its own studied rule); the early box (no
minimum-a-week play: `SPOT_MIN_WEEK` 0, every moneyline play through one voice); `keep_posted` and the merge drivers
(they never bring back a no-units lean; a posted pick stays). **The daily floor is not a lean:** it is the owner's
"plays every day" rule with its own replay and a named reason on every play.

**The posted Eagles pick stays as posted and graded** (once a play is posted, it stays).

Test: `test_daily_1225_lean_sweep_no_path_posts_a_lean_in_disguise_from_the_12_25_games` (each door, the date gate,
the off switch, a 12/24 pick untouched).

## 3. Yesterday (12/24): 1-0, +0.47u

`yday.py 2026-12-24` -> `yday_out.txt`.

| play | result | the close |
|---|---|---|
| Eagles +6 (-106) ½u (the "one-game pick", posted 23:43 UTC, 92 minutes before the kick) | WON - the Eagles lost 17-13 to the Texans and covered by 2 (down 10-7 at the half, 10-10 after three, outscored 7-3 in the fourth) | closed +6.5 - **half a point WORSE than the close**; the second source already had +6.5 (-108) at the post and flagged it |

**Was the pick right by its rules: NO.** It was a lean - a 49.1% cover read against 51.5% the price needs, tier
"lean", the fallback "side likeliest to win", sized ½u by the old "a one-game day always carries units" rule. The win
is the bounce, not an edge; nothing is learned from it but the bug, which is shut (section 2). It stays in the record
as graded.

## 4. The lead tracker

`lead_tracker.py` -> `lead_tracker_out.txt`; `lt_crossed.py 2026-12-24` -> `lt_crossed_out.txt`; `lt_judges.sh` ->
`lt_judges_out.txt` (no change from 12/24).

* **Nothing at a stated judge.** One tag crossed a round mark with no rule attached: "small fav, weighed read 2+
  under the market (fade) - ncaaf" 12-13, -15.1% at 25 (football is the half the 11/11 rule left out).
* **The NBA floor: 6-13 at 19 of 20** - no 20th play on Christmas; the judge acts by itself when it comes (a win =
  7-13 = 35.0% stays; a loss = 6-14 = no more posts).

## 5. The day's reads

**No new study.** Every candidate was checked against SPORTS_FINDINGS first and each was already answered: the
Christmas games (10/31), the game after Christmas (12/24), division games and rematches, short weeks and Thursdays
(11/12), the NFL's last weeks, the floor's dogs under a score of 0 and the floor live (11/17 Q2, 12/24), the play
that stands on the line move (12/10), the second look at the price (12/9). A repeat is a waste of usage.

**One live read (S1, `s1_one_game_live.py` -> `s1_one_game_live_out.txt`):** every graded one-game / night pick on
file - four rows. A real one (Bears +3.5, 9/28, lock grade, read over the price) 1-0; the Eagles (lean grade, with
units) 1-0; two no-units night leans (stripped 11/16) 0-2. Four rows prove nothing either way - **no weight, no tag**;
it only confirms the Eagles is the one lean-grade one-game pick that ever carried units.

## 6. Wired

* 🚫 the lean sweep's five root fixes (`sports.solo_real`, `lean_off`, `dog_leg_tier`, `LEAN_BACKSTOP_KINDS`; the
  one-game money check, the night flip and the flagged one-game pick's units in `rule_check` / `units_for`).
* 🎲 the 4th-down line (`sports_go4.ARGUES`, `sports_card_check.go4_nothing`).
* No weight, read, gate on a real unit play, posted pick, price or size moved.

## 7. The CLAUDE.md bullet (written here, NOT added - paste it above "ONLY PRODUCTIVE STUDIES")

- 🚫 NO LEAN IN DISGUISE - EVERY DOOR SHUT (12/25 daily studies, the lean sweep; the owner, 12/24, on the Eagles +6 ½u "one-game pick" at a 49% read: "We are not doing leans I told you that"; results/studies/daily_1225/README.md; tests test_board_1224_* (two), test_daily_1225_lean_sweep_no_path_posts_a_lean_in_disguise_from_the_12_25_games): from the 12/25 games (sports.SOLO_LEAN_OFF_FROM / lean_off; None = the old paths) (1) a one-game day posts a pick ONLY when a side is a real play - no fallback "side likeliest to win" (solo_lean_gone), the pool holds only lock / value grade sides (solo_real - a 53-56% "strong lean" favorite is never the pick), and the pick is under the money check like every unit play (the 10/1 "a one-game day always carries units" is GONE - no real play = no pick, the empty-board note); (2) a Monday / Thursday pick still waiting on news at its deadline is HELD, never flipped to a lean; (3) a pick flagged a lean never carries units, one-game picks included; (4) the pre-post backstop pulls any lean-grade solo / night / play / lock (lean_gone_pick / LEAN_BACKSTOP_KINDS); (5) a Dog of the Day's leg is never labeled "lean" - the hockey fallback Dog is a studied unit play (dog_leg_tier). The daily floor is NOT a lean (the owner's "plays every day" rule, a named reason on every play). The posted Eagles +6 stays as graded. A new way a lean reaches the board = a door in this list + a test. 🎲 A COUNT IS SAID ONLY WHEN IT ARGUES FOR US: the 4th-down card line is written only when this season's own counts favor our coach, last season's only when they do too (sports_go4.ARGUES; the page cuts an older one - sports_card_check.go4_nothing; test test_daily_1225_board_check_the_fourth_down_line_is_said_only_when_its_counts_argue_for_us - the 12/25 Rams card said "Rams went for it 4 of 7 times, Seahawks 3 of 5").

## Next

The NBA floor's 20th play and its judge; the first second-night NBA dog the hold takes (12/26-12/27 - the log line
"🗓️ second night: ... waits for its report"); the first 🌙 night post (the evening before the first priced D1 college
hoops slate); Monday's weekly sizing + edges review; the Odds API key (401).
