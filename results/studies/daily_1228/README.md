# 12/28 daily studies

The daily routine - the board check, yesterday's picks, the lead tracker and the day's ten reads - under the standing
bar. Every open call is decided here and wired; nothing in this file is a question.

**In one line:** **TODAY: TWO HOCKEY FLOOR PLAYS AT ½u (LIGHTNING +180 AT 8 AM, RED WINGS +120 ADDED AT 8:21) AND THREE
COLLEGE HOOPS SPREAD STACKS FROM LAST NIGHT (MISSISSIPPI ST -18.5, WASHINGTON ST +20.5, WASHINGTON -14.5), NO ⭐, NO
LEAN. TWO BUGS FIXED: (1) THE WASHINGTON EARLY CARD SHOWED HALF A LINE ("🧤 Washington: 12.") - THE EARLY ROW'S RE-READ
TOOK "14 TIMES A GAME" FOR POINTS A GAME; (2) THE RED WINGS WENT UP ON ONE REASON - "OPPONENT MISSING KEY PLAYERS" - OFF
A SABRES GOALIE WHO IS NOT THEIR #1 AND WHOM OUR OWN CARD CHECK CUT AS A MAN WHO DOESN'T MATTER; FROM THE 12/29 GAMES
THE PLAIN LABEL NEVER STANDS ON HIM. YESTERDAY 1-3, -1.04u (49ers, Titans, Trail Blazers lost; the NBA over won); THE
49ers WERE BET 4.7 POINTS WORSE THAN THE CLOSE - THE 12/28 "5+ OVER THE CLOSE IS NOT LOCK-GRADE" RULE IS THE FIX. THE
TRACKER: THE NBA "TOP-MINUTES MAN SAT" -1 REACHED ITS JUDGE AT 19-41, -6.6% - IT STAYS. TEN READS ON THE REBUILT RIGS
(91 CELLS): NO NEW WEIGHT; ONE LEAD - THE HOCKEY DOG JUST UNDER THE GATE ON A DAY ANOTHER HOCKEY DOG CLEARS IT.**
No posted pick, price or size changed.

Tests (three, in `sports_test.py`):
`test_daily_1228_board_check_an_early_rows_box_score_line_is_checked_whole_never_as_points_a_game`,
`test_daily_1228_the_plain_key_label_never_stands_on_a_goalie_the_card_cuts`,
`test_daily_1228_the_hockey_dog_just_under_the_gate_by_the_day_is_a_lead_and_moves_nothing`.

Data on disk only. No paid odds pulled. This machine cannot reach the injury feeds or the sports sites. The task
asked for parallel Fable subagents for the ten reads; this session had no tool to start one, so all ten ran here.

## 1. The board check (12/28)

49 games on the Pacific day. `board.py` -> `board_out.txt`; `shown.py` -> `shown_out.txt` (after the fixes);
`early_shown.py` -> `early_shown_out.txt` (every open early row through the page's check).

| what | check |
|---|---|
| picks.json for 12/28 | **Lightning +180 ½u**, the daily floor, 8:00 AM (dog score 2.42, reason "sharp money moving this way", the second source +180) and **Red Wings +120 ½u**, a second floor play at 8:21 AM (dog score 2.49, the second source +115). A mid-day floor add is by the rules: the floor fills to 2 board plays until the first game starts and the early box does not count |
| the early box | three college hoops spread stacks posted 8:21 PM PT on 12/27, each ½u at a stack of +0.05 on two weights: Mississippi St -18.5 (-111), Washington St +20.5 (-107), Washington -14.5 (-110). The 8 AM numbers: -18.5 / +19.5 / -15.5 - two of three moved our way. The second source confirmed all three |
| the ⭐ | none - "no unit play whose read beats its price". By the rules |
| the Lock | none: "no thin-edge Lock: Wild -148" (hockey - a thin edge is never the Lock) |
| the NBA | no floor play (the best dog, the Pelicans, at -5.96); three second-night dogs held for their reports |
| a lean anywhere | none |
| 🔄 on the Lightning card | O'Reilly and Hagel out for the Lightning after the post - true news, said on the card; the pick stays |
| pick check / slate check | 2 checked, 0 held; 49 games, 25 looked at, no problems |
| card audit | 5 cards, ONE problem: SHORT CARD Lightning (4 fact lines against 6 - "the engine holds no more facts"; the goalie line waits for the confirmation, as built). Three injury claims on one source (Gourde, Luukkonen, Norris) |

### BUG 1 - half a line on the Washington early card (fixed)

The card's box-score line was "🧤 Cornell cough it up 14 times a game against D1 teams. Washington: 12." The early
row's re-read (11/17) takes a line sentence by sentence; it read "14 times a game" as POINTS a game, called it "a fact
that moved since it posted" and cut that sentence on every run - the page showed "🧤 Washington: 12." Both numbers
are true by the boxes. Fix (`sports_card_check.early_lines`, switch `EARLY_BOX_WHOLE`): a box-score line on an early
row is checked WHOLE against the two teams' boxes (`sell_numbers`, the board cards' own check) - true stays whole,
false goes whole; and giveaways a game are never points a game (`NOT_STATS`).

### BUG 2 - the Red Wings' one reason was a goalie who isn't the #1 (fixed for the next play; the pick stays)

Red Wings +120 cleared the floor on ONE named reason: "opponent missing key players", off Sabres G Ukko-Pekka
Luukkonen, listed out by one source at 8:04 AM. The Sabres split the net - Colten Ellis started 6 of the last 10 and
the last two; `sd.team_key_out` calls a goalie "the starter" off one start in the last three. Our own pre-post card
check cut the 🚑 line about Luukkonen as "a man out who doesn't matter" - and the play still stood on him, with
"the Sabres' starting goalie Ukko-Pekka Luukkonen isn't playing" under the pick (the who-matters check did not read
"isn't playing" as an out line). Fix, from the 12/29 games (`sports.KEY_TRUE_FROM` / `key_true`, None = off): the
plain label stands only on a man it may lean on - never a hockey goalie who is not the #1 by the box scores
(`sports_absences.matters` False), never a man the 12/27 sure-out rule or the 12/28 second-source rule calls unsure.
The read is untouched. `_OUT_LINE` now reads "isn't / not / ain't playing / going / in net". Under the rule the Red
Wings would have had no named reason and no floor play. The posted play rides at its ½u; its card now leads with
"5 times this year the Sabres got blown out in their own building".

## 2. Yesterday's picks (12/27): 1-3, -1.04u

`yday.py` -> `yday_out.txt`, `yday_box.py` -> `yday_box_out.txt`.

| pick | what the engine read | what happened | the close |
|---|---|---|---|
| 49ers -149 ½u, the NFL Lock | 64.9% against 57.5% at the price; "the stronger team", "better QB play lately", "better rested" | LOST 20-9 at the Chiefs - no touchdown, 3 giveaways to 1; Mike Evans inactive | posted -149, CLOSED -123: **4.7 points WORSE than the close** |
| ⭐ Titans +131 ½u, the daily floor | dog score 0.02, 43.4% against 43.3% needed; one reason - the Raiders the more banged-up side (Chinn, Mayer; both were inactive) | LOST 16-10 at the Raiders - 3 points in three quarters | closed +127: 0.8 better |
| Trail Blazers +105 ½u, the NBA Dog (a 11 AM add) | "sharp money moving this way" + "opponent on a back-to-back" | LOST 104-97 at the Pistons - down 34-14 after one, 22 turnovers, 13 of 43 from three | closed +101: better |
| 76ers @ Clippers over 219.5 ½u, the 🏀 NBA over | Garland, Jones Jr., James out | WON - 119-117, 236 | closed 220.5: a point better |

By their rules all four were right to post on 12/27. What each one says:
- **49ers:** the read sat 7.4 points over the no-vig price and the close moved hard against us. From the 12/29 games an
  NFL favorite whose read sits 5+ over the no-vig close is not Lock-grade (winners_1228) - this Lock would not post.
- **Titans:** a coin at its price with one injury-count reason; from 12/29 the floor's NFL dog needs a study part of 2+.
- **Trail Blazers:** "opponent on a back-to-back" while we played 30 hours before - the 12/27 day-game fix
  (`REST_GAP`) already takes that reason away. No new bug.
- **The over:** as built. Pick audit flags: none.

## 3. The lead tracker

`lead_tracker.py`, `lt_crossed.py`, `lt_judges.sh` -> `*_out.txt`.

- **AT ITS JUDGE:** "NBA dog whose top-3 minutes man sat its last game, the 8 AM price (the -1's judge)" - the first 60
  graded 19-41, -6.6% (19-43, -9.6% on all 62; the prices expected 21.5). The judge: over +5% = off, -15% or worse =
  the five checks for the full 2. Between - **the -1 stays as built.**
- The hockey goalie lead: the control reached 100 (42-58, +2.4%) but the lead itself is 13-26 at 39 and running the
  other way; its judge reads both at 100. No action.
- Round marks short of a judge: the NBA dog facing a team that shuts the paint 12-28, -19.0% at 40 (judge 60 - on its
  way to holding); the NBA dog that shuts the paint 12-18, +8.8% at 30; the NBA second-night -1's judge 8-22, -15.1%
  at 30; the hockey home side whose home margin lags 24-16 at 40. The spread stack live: 42-25 on 67.

## 4. The day's ten reads (`s_today.py` -> `s_today_out.txt`; `s_follow.py` -> `s_follow_out.txt`)

What is new: the replay rigs were rebuilt on 12/28 - hockey and the NBA on nine seasons on today's code, college hoops
on three, football on nine - and the three 12/28 studies cut them by score, size, angle count and study part. None of
the ten cuts below is in their tables or in SPORTS_FINDINGS. The close, flat 1u, wins against the no-vig close,
halves, seasons, a point worse, a price-matched placebo of 2,000. **91 cells fixed before the run - about 5 clear
|z| 2 by luck.**

| # | the read | the answer | what it does |
|---|---|---|---|
| S1 | the hockey floor by PRICE (Lightning +180) | +100..+125 -3.9% on 254, +126..+150 +7.7% on 181, +151..+199 +1.2% on 160, +200..+350 12-24 +6.8%; every hockey dog past +150 is -8.4% - the floor's long dogs beat their pool and no band loses in both halves | nothing - no price rule on the floor |
| S2 | the hockey floor at home / on the road | road 181-232, +4.0% (both halves up); home 87-131, -3.8% (-6.8% / +1.9%) - not the NFL's hole | nothing |
| S3 | the floor's first / second play of a day; with / without another hockey play up | the second play 21-35, -10.1% (the halves flip); **with a Dog / runner-up / favorite play up that day 60-53, +22.3% (z +2.5, placebo 8) against 208-310, -3.3% alone** | the follow-up below - a LEAD |
| S4 | the hockey board by slate size | the floor +11.4% on thin slates, -24.3% on 12-19 sides, +9.8% on 20+ - no order to it; the Dog / runner-up is up at every size (+19.4% / +10.5% / +12.2%) | nothing |
| S5 | the floor dog with a fade inside its score (Lightning: gives the puck away on the road) | 1+ part against -1.1% on 478; none against +9.0% on 153 (the later half -4.0%) | nothing - the score already nets it |
| S6 | the hockey board by month | the Dog / runner-up is up in EVERY month (+9.5% to +18.8%); the floor -8.0% Oct-Nov, +13.0% Mar-Apr, halves disagreeing in between; the favorite value play up in every month | nothing - no month to sit out |
| S7 | the college hoops dog slot by month | Nov-Dec 41-38, +23.8% (3 of 3 seasons); Jan-Mar 13-13, +15.1% on 26 - today's code has too few league-play rows to say more | nothing; the slot stays as it is into league play |
| S8 | the college hoops max-play favorite by month | Jan-Mar 30-11, +27.2% (both halves, placebo 23) against -4.6% for every favorite in the band; Nov-Dec 6-3 | nothing - its season is starting, the 3u stands |
| S9 | college football in bowl season | the Dog 5-5, the Lock 3-0, floor-shaped dogs 18-19 +22.9% against 31-74 -26.1% in the regular season - 37 bets | nothing; too thin, two weeks left |
| S10 | the NFL's last three weeks (12/21 on) | **the floor 7-24, -42.1% (both halves down; with a study part of 2+ still 3-14) against 76-107, +9.3% before**; the dog with a study part of 5+ 6-5; the Lock 4-4 | nothing wired on 31 bets with one week left - a note for next December |

**The follow-up to S3 (marked: made after seeing the table, never a first read).** The floor split is not the floor's
own doing. EVERY hockey dog +100..+350 at a dog score of 3..6 that did not clear the gate:

| | record | ROI | halves | seasons up | a point worse | the early price | placebo |
|---|---|---|---|---|---|---|---|
| another game's dog cleared the gate that day | 186-196 (expected 157.3, z +3.0) | +14.8% | +13.3% / +16.4% | 8 of 9 | +12.1% | +15.7% on 308 | 5 of 2,000 |
| no dog cleared the gate that day | 388-502 (expected 367.0) | +1.7% | +3.8% / -2.5% | 6 of 9 | -0.7% | -3.6% on 589 | 143 |

With a named reason and not fighting (the floor's shape) 61-50, +28.3% against 98-123, +4.4%. It is strongest on the
big slates (20+ sides 114-105, +22.5%) and flat on the middle ones (12-19 sides 40-56, -2.0%).

**NOT A WEIGHT, NOT A SIZE.** It clears the numbers, but it is a second look at one of 91 cells, the middle slates
are flat, and nothing says WHY a dog two points under the gate is a better bet on the day a different game's dog
clears it. **A tracker LEAD and its control from the 12/29 games** (`sports_leads.DAILY_1228_FROM`,
`NHL_NEAR_GATE_DAY_TAG` / `NHL_NEAR_GATE_ALONE_TAG`, the stamp `daily_1228_stamp` asks the gate on a copy): at 60
graded each, the lead at +10% or better AND 10+ points over its control = the five checks for the floor's hockey
play on such a day at 1u; the lead under 0 = closed. Never read by the board.

## 5. What got wired

| switch | what | off |
|---|---|---|
| `sports.KEY_TRUE_FROM = "2026-12-29"` | the plain "opponent missing key players" never stands on a hockey goalie who is not the #1 or on an unsure "out" | None |
| `sports_card_check.EARLY_BOX_WHOLE = True` | an early row's box-score line is checked whole against the boxes | False |
| `sports_leads.DAILY_1228_FROM = "2026-12-29"` | the hockey near-gate lead + its control (a log) | None |

No weight, no size, no posted pick changed. The suite's `__main__` sets `sports.KEY_TRUE_FROM = None` for the older tests.

## 6. Not verified live

- The injury feeds are unreachable here: `key_true` is tested on fixtures; the first live board where a non-#1 goalie
  is listed out is the check (the run log should show no "opponent missing key players" reason on that side).
- The Washington card on the live page: the next page build should show the 🧤 line whole.
- The near-gate lead's stamp calls the real `sports.dog_gate` on a copy of each hockey dog - tested with a stand-in
  engine; the first 12/29 board's lead_tracker rows are the check.

## 7. Next

- S10's NFL floor in the last three weeks: re-read next December with a tenth season, before the last three weeks.
- The near-gate lead at 60 graded each.

## Proposed CLAUDE.md bullet (NOT added - paste above "ONLY PRODUCTIVE STUDIES")

- 🥅 THE PLAIN KEY-PLAYER LABEL STANDS ONLY ON A MAN THE CARD WOULD NAME, AND 🧤 AN EARLY ROW'S BOX LINE IS CHECKED WHOLE (12/28 daily studies; results/studies/daily_1228/README.md; tests test_daily_1228_* (three)): (1) Red Wings +120 ½u (12/28) went up as the day's second floor play on ONE reason - "opponent missing key players" - off Sabres G Ukko-Pekka Luukkonen, listed out by one source, while the Sabres split the net (Colten Ellis started 6 of the last 10) and our own card check cut the 🚑 line about him as a man who doesn't matter. FROM THE 12/29 GAMES the plain label stands only on a man it may lean on - never a hockey goalie who is not the #1 by the box scores (sports_absences.matters), never a man the sure-out / second-source rules call unsure (sports.KEY_TRUE_FROM / key_true, None = off); the read is untouched, a posted pick stays; "isn't playing" is an out line to the who-matters check (sports_card_check._OUT_LINE). A REASON THE CARD'S OWN CHECK CUTS NEVER PICKS A PLAY (the 11/16 rule, one more hole). (2) An early row's box-score line is checked WHOLE against the two teams' boxes, never sentence by sentence, and giveaways a game are never points a game (sports_card_check.EARLY_BOX_WHOLE / NOT_STATS - the Washington -14.5 card showed "🧤 Washington: 12."). (3) ONE TRACKER LEAD, never read by the board (sports_leads.DAILY_1228_FROM): the hockey dog at a score of 3..6 under the gate on a day another game's hockey dog clears it (186-196, +14.8% on nine seasons, both halves, 8 of 9 seasons, placebo 5 of 2,000, against +1.7% on 890 with none - a second-look cut with no reason behind it) and its control - at 60 graded each: +10% or better AND 10+ points over the control = the five checks for the floor's hockey play on such a day at 1u; under 0 = closed. (4) THE NBA "TOP-MINUTES MAN SAT" -1 REACHED ITS JUDGE at 19-41, -6.6% on 60 - it stays as built. (5) Read 12/28 on the rebuilt rigs and NOT rules, never re-run without new games: the hockey floor by price, home / road, slate size, a fade inside its score and by month (the Dog / runner-up is up in every month); the college hoops dog slot and max play by month; college football's board in bowl season; the NFL floor in the season's last three weeks (7-24 on 31 - re-read next December with a tenth season).
