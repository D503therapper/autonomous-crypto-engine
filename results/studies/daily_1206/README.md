# 12/6 daily studies

The owner's daily routine - the board check, yesterday's picks, the lead tracker and the day's NEW studies - run
under the stricter bar the 12/6 skeptic's audit asks for (`results/studies/skeptic_1206/README.md`): a new weight
only if it survives counted against EVERYTHING read today, plus both halves and the five checks.

**In one line:** **NO NEW WEIGHT.** The board's five plays are inside every sizing and price rule; the check found
**one real hole** - the biggest play on the board (Fairfield +230 2u) went up the morning after a brawl with
suspensions that our own news file held and nothing read - fixed for the next play with a test (a pre-post hold; the
posted pick stays). Yesterday went **4-9, -6.45u** (the board 4-2, +0.05u; the early box 0-7, -6.5u - six altitude
overs at 1u all lost). The overs: no data bug - the facts are below, the size is the owner's call. The tracker: no
built weight at its judge. Two studies (about 130 cells): the efficiency read is NOT broken by non-D1 blowouts, and
the matchup lines our cards lead with say **nothing against the price** - two of them (hot / cold shooting from
three) mark the side that fails its number, so no card sells with them any more (words only) and that side is a
tracker lead. **No posted pick, price or size changed. No standing rule changed.**

Prices: ESPN's close at its own juice, regular season, what a team did before tonight (no look-ahead), every cell
fixed before the run. Sides are read as WINS AGAINST THE NO-VIG PRICE with a PRICE-MATCHED placebo (2,000 random
sets, the same count out of each 25-cent price bin) and ESPN's open as the second price. College hoops is D1-vs-D1.
The box studies train 2021-23 / held 2024-26; the efficiency walk 2018-21 / 2022-26. **Nothing pulled, no paid
call.** **About 130 cells were cut (S1 21, S1b 21, S2 86) - 6 or 7 clear |z| 2 by luck. Counted against all of them
a cell needs about |z| 3.4; the best cell today is 3.1.**

**Not re-run (checked first with `seen.py`):** everything in the 12/5 and earlier lists. Dropped today because
answered before: the altitude over in every cut (11/11, 11/12, 11/15 - judged live at 50), the gap play's dose
(11/4, 11/17), the dog slot by its count of non-D1 games (11/21 S2), every single-team box column (11/20-11/28),
rematches / home-and-homes, the one-score-game share, common opponents, line moves of every kind. **Could not be
run:** suspensions against the price (the news file only goes back to October - no history).

## 1. The board check (12/6)

| pick | size | check |
|---|---|---|
| Panthers +263 at the Vikings (the NFL Dog of the Day: dog score 9.4 against the gate of 8; "better QB play lately", the Vikings one regular more short) | ½u | an NFL Dog past +150 is ½u; the read 29.9% against the 27.5% the price needs, the honest weighed check passed; Bryce Young / Kirk Cousins both called by the depth chart + the box; Action Network +252 |
| Ducks -148 vs the Jets (a value play: the Jets on a back-to-back, 25 hours since their last puck drop; the Ducks 46) | ½u | Lock-grade on a thin edge = never the Lock (the 10/28 rule), it rides at ½u; the weighed read 62.7% against 59.7% needed - 3 points, over the 1-point floor; Action Network -150 |
| Fairfield +230 at Merrimack (the college hoops dog slot, read 6: the glass, the favorite lost its last, defense-first against a bottom-third offense) | 2u | a road dog at a read of 5+ is 2u; inside +350; Action Network +230. **See the hole below.** |
| Tulsa -11.5 (-105) at Missouri St (the spread stack +0.09: their top scorer sat, the tune-up, the glass) | ½u | -105 is inside the -127 the stack's 56% can pay; Action Network -11.5 (-102) |
| SE Missouri +22.5 (-108) at Saint Louis (the stack +0.06: the tune-up, the glass) | ½u | no second source lists the game (flagged, never held); the card is SHORT (4 fact lines - the audit says so every hour) |
| ⛰️ Navy @ Air Force over 148.5 (-110), posted 12/5 3:53 PM PT | 1u | a true home floor 1,832 m up, the price inside -130, both teams' scoring 150.2 against the number |

No ⭐ today and that is the rule working: the biggest play (Fairfield 2u) reads 26.3% against the 30.3% its price
needs, so it can't carry the ⭐, and the ⭐ is never the smaller bet. One pick a game, nothing past -150 / +350, units
on every pick, no puck line. `slate_check.json`: 66 games / 58 looked at / no problems; `pick_check.json`: five
passes. Four hockey sides and four college sides sat out on the "men out" hold, as built. (The task sheet expected a
Thunder +110 NBA floor play and slightly different numbers on two picks; the file on main at 18:04 UTC holds the
five above at the prices above - nothing was changed here.)

Every card line was read against the game files (`role_dbg.py`, `leg.py`): the records, streaks, last scores,
"0-2 at home for Merrimack" (UMass Lowell and Boston U - neither rated above Fairfield, so it stands), the Vikings'
quarterback, the Jets' back-to-back all check out. Said plainly, not changed: the SE Missouri card's 💯 scorer line
counts a non-D1 tune-up in "his last 5" (15 a night either way - 15.2 on D1 games, 14.8 with it), and the tennis
odds key is still refused (HTTP 401 every run - the owner's key).

**THE HOLE - A SUSPENSION IN THE NEWS, AND THE BIGGEST PLAY ON THE BOARD.** Fairfield beat Manhattan 81-70 on 12/5.
Our news file (`data/sports/news.json`) held, dated 12/5 and tagged to Fairfield: *"9 ejected, 6 suspended as
benches clear in wild Manhattan-Fairfield brawl"* and *"Suspensions added to 5 players involved in
Fairfield-Manhattan brawl"*. The engine stamped both on the leg (`turmoil_news` - "fields and a tracker") and posted
Fairfield at 2u at 8:00 AM with "ours out: J. Brown". College injury feeds carry no suspensions, and the box scores
can't say who sits until the team has played again - so who plays for Fairfield today was UNKNOWN, and the owner's
rule is that an unknown team gets no pick (10/2). **The posted pick stays** (once posted, it stays). **Fixed for the
next one:** from the 12/7 games a college hoops side with a suspension headline ABOUT ITS OWN TEAM dated on / after
the day of its last game is held before the post like a side the injury rules hold; the run log names the headline;
once the team has played a game after the headline the box scores show who sat and the hold is gone
(`sports.SUSP_HOLD_FROM` / `susp_fresh` / `susp_hold`, None = off; test
`test_daily_1206_board_check_a_suspension_in_the_news_since_the_last_game_holds_the_side_before_the_post`). The
other team's suspension stays the reason it was; no read, price or size moves. (The price did not run from
Fairfield - it opened +260, we posted +230, it was +210 at 17:56 UTC - so the market may know something we can't
see either way.)

## 2. Yesterday's picks (12/5): 4-9, -6.45u

`yday.py 2026-12-05`, `yday_facts.py`.

**The board 4-2, +0.05u.**

| pick | what the engine read | what happened | the close |
|---|---|---|---|
| 🔍 C Michigan +136 2u (gap play) | the efficiency read 57.7% against a no-vig 40.7%; dog read 6 | LOST 91-77 at home to Ohio - down 42-33 at the half, lost both halves | opened +100, posted +136, closed +136 (the same number; the move against them came before the post) |
| Nebraska +110 1u (dog slot, read 4) | "the favorite lost its last" + the ratings | WON 78-73 at Creighton - down 37-36 at the half, 42-36 after it | opened -112, posted +110, closed +110 (the same) |
| Youngstown St +102 1u (dog slot, read 4) | the same two + Robert Morris' top scorer sat | WON 69-59 - led 38-19 at the half | closed -108: 2.4 points better |
| NC A&T -5.5 ½u (stack +0.07) | their top scorer sat, the tune-up, the glass | WON 72-41 | closed -5.5 (the same) |
| Southern Miss +16.5 ½u (stack +0.05) | Oregon St's top scorer sat | COVERED, lost 99-85 - led 49-38 at the half | closed +17.5: a point worse (said at the post - the second source had +17.5) |
| 🔍 Lindenwood +100 1u (gap play, 8:18 AM) | the efficiency read 74.9% against 47.8% | LOST 84-71 at home to Omaha - down 45-34 at the half | opened -135, posted +100, closed -108: 1.9 points better |

**The early box 0-7, -6.5u.** Buffalo +185 ½u (posted 11/27 for the MAC title game) LOST 17-16 to Toledo - led
14-10 after three, Toledo scored the only touchdown of the fourth; its quarterback Elijah Holmes was ruled OUT on the
game-day report and it closed +245 (6 points worse). Six ⛰️ altitude overs at 1u, all lost.

Beat the close: the board 2 better / 3 the same / 1 worse; the early box 3 better / 1 the same / 3 worse.

**Right:** the dog slot (2-0 on "the favorite lost its last"), the stack (2-0; both "top scorer sat" reads were
true). **Wrong:** both 🔍 gap plays lost at home by 13 and 14 - the college hoops gap play's first two graded bets: **0-2, -3u live**. Both stood on
the efficiency read being far over the price; Lindenwood's season held a 120-46 and a 115-44 over non-D1 schools,
so S1 below asked whether those blowouts break the read. They do not (half a point), and the gap play's shape is
+15.7% on 321 on a plain rebuild with both halves up - two home losses are inside what a 46% bet does. Its judge is
at 50 graded (under -5% = off). Nothing fixed here.

### The six altitude overs - facts, no change (`alt6.py`, `alt_missed.py`)

- **No data bug.** All six are real home floors at the height the file says (New Mexico 1,511 m, Utah Valley 1,455,
  Wyoming 2,184, Colorado 1,624, N Arizona 2,104, Southern Utah 1,782), none neutral, every price -106..-115, every
  read inside the rule (both teams' season scoring 149.6-164.8 against numbers 143.5-162.5 - none more than 3 under).
- **Not close.** They missed our numbers by 13.5, 9.5, 16.5, 14.5, 2.5 and 7.5 points.
- **Shooting, not pace.** The twelve teams went 73 of 256 from three (28.5% - a D1 team hits about 34%) with
  ordinary possessions (60 to 78 a team). New Mexico St scored 15 in a half; Sacramento St went 1 for 18 from three
  with 25 turnovers; Colorado St shot 16 of 50.
- **The number we took:** better than the close on 3, the same on 1, worse on 2 (N Arizona 143.5 -> 139.5, Southern
  Utah 162.5 -> 160.5). Over all 18 live bets: a lower number than the close 11 times, a higher one 6 - and 5 of
  those 6 are in the eleven bets since 12/2, four of them Big Sky floors (N Arizona twice, Southern Utah twice) where the
  number fell 2 to 4 points after we posted. That is the one thing that looks systematic: the first number on a Big
  Sky game has been running high. Eleven bets - a note, not a rule.
- **The rule's whole universe this season** (every game the rule describes that closed with a total): the over is
  **18-12 at the close** - 9-1 in the eleven days before our rule started (11/12) and **9-11 since**. We bet 18 of
  the 20 since; at the close those 18 are 8-10, at our numbers 7-11 (one loss is a game that went over the close and
  under our number). The same weeks of the eight seasons before: 116-70. So the engine is not picking the wrong
  games - it bets nearly all of them - and the universe itself has been ordinary for three weeks.
- **Live: 7-11, -4.7u at 1u.** If the study's 59% is true, 7 or fewer of 18 happens about 1 time in 15 (and six
  losses in six about 1 time in 220); if the over is a coin, about 1 time in 4. Its own judge is at 50 graded (under -5% on the units = off). **The size is the
  owner's call (the audit's option 4: 1u -> ½u until the judge) - not changed.**

## 3. The lead tracker (`lead_tracker.py`, `lt_crossed.py 2026-12-05`, `lt_first.py`)

**No built weight is at a stated judge today.** Two tags crossed 50 and neither has a rule that moves anything:

- "college hoops spread side, top scorer missed its last game (fade)" (the 11/3 -0.03 spread weight - the main
  reason on most stack plays): the faded side covered 26 of its first 50 and 27 of 53 (50.9%). The weight was built
  with no judge of its own. Said plainly: the faded side is not failing live (the study said about 47%). The stack
  PLAY that leans on it is 10-5 with yesterday's two (judge at 100).
- "college hoops fav -101..-200 out-rebounded by 6+ a game (fade)": 24-26 at its first 50, -14.2% (the prices
  expected 28.1 wins) - running the study's way; it stays.

Also crossed a round number, no rule attached: the transfer-heavy dog 64-86, +15.3% on 150; the spread side losing
the turnover matchup 70-80 on 150; the hockey dog against the favorite's #1 goalie 12-28 on 40 (its pair reads at
100). The oldest market tags are still level with the close (money over tickets 293-413, -3.9% on 706; reverse line
move 170-256, -4.7% on 426). Full read: `lead_tracker_out.txt`, `lt_small_out.txt`.

## 4. The studies (`s_today.py`)

### S1 / S1b - college hoops: the efficiency read with a non-D1 blowout in it - DEAD (no rebuild)

Why: both lost gap plays stood on the efficiency read, and Lindenwood's read (74.9% at home against Omaha, a team
that had beaten it by 11 three weeks before) had two 70-point wins over non-D1 schools in it. The 11/8 note says the
model "already handled it" (a small-school prior, the margin capped at 30 a hundred) - never measured. The walk:
every D1-vs-D1 game 2018-26 read from the games finished on earlier nights only (44,885 reads, the engine's own
chain of priors).

- **The read's own miss** (the real margin minus the read's, from the side of a team with a 40+ win over a non-D1
  school behind it and none behind the other): **-0.24 points on 13,340** (z -2.4); -0.56 in the team's games 5-12
  (z -3.0); -0.53 with two or more such wins (z -2.8); held -0.16. The read is half a point too high on such a team
  early. Half a point is about 1.7 points of win chance - nothing a 15-point gap turns on.
- **Leaving the non-D1 games out of the fit (S1b) over-corrects:** the same teams then read +0.29 too LOW (z +2.9),
  and a team that struggled with a non-D1 school -0.78 too high. Mean miss 8.94 / 8.94 points and log loss
  0.5433 / 0.5436 on 20,725 held-out games - the same model. **No D1-only rebuild.**
- **Against the price:** the gap play's shape (the read 50%+ and 15+ over the no-vig) won 149 of 321 where the close
  expected 127.2 (z +2.5), +15.7% (train +16.5% / held +14.6%); with a 40+ non-D1 win behind the dog +16.3% on 102
  (train +31.1% / held -0.3%), without +15.5% on 219 (+10.6% / +22.9%) - no separation. A gap of 25+ (Lindenwood's)
  27 of 54 against 18.2. The dog FACING a team with such a win behind it: 1,007 of 3,018 against 1,065.5 (z -2.3,
  both halves, a price-matched set as bad 130 of 2,000) - does not clear even the old bar; no tag.

### S2 - college hoops / the NBA: the card's case edge against the price - A CARD RULE + ONE LEAD, NO WEIGHT

Since 11/24 the card leads with a matchup edge (`sports_card_sell.case_edges` - our strength against their weakness
on the same thing). Rebuilt walk-forward off the team boxes exactly as the card builds it (D1 games in college, 5+
boxed games each), 2021-26: does a side WITH one beat its price?

- **As a group: no.** College: a dog with one or more edges won 1,588 of 4,258 where the close expected 1,556.1
  (z +1.0, held +0.5% flat); the small favorite 1,155 of 2,219 against 1,180.0; against the spread -4.5% on 16,715 -
  the base to the decimal (-4.5% on 33,406). "An edge for this side and none for the other": -6.7% as a dog, ATS
  -4.5%. The NBA the same (a dog with one 766 of 2,082 against 760.6; ATS -5.0% against -4.4%). **The matchup lines
  describe the game; they are not an edge.** (The audit's option 7 from the other side.)
- **One by one:** the line, the paint, the break, turnovers, the defense, shooting - nothing in both halves. The
  glass edge as a college dog 186 of 524 against 201.5 (-11.9%, both halves, placebo 267 of 2,000) - not the built
  glass weight's cell (that one reads every boxed game) and not past the bar; said, not acted on.
- **Two edges point the WRONG way:** 👌 "threes" (we shoot it well from three, they let teams shoot it well) - the
  side ATS **-9.5% on 3,418** in college (train -12.0% / held -6.2%; z -3.1 against the base) and -8.1% on 1,042 in
  the NBA; the college small favorite -150..-101 **213 of 463 where the close expected 246.3** (z -3.1, -17.3%,
  train -17.1% / held -17.5%, the open -18.9%, a price-matched set as bad 0 of 2,000). 👌 "arc" (they miss from
  three, teams miss against us): ATS -8.0% on 3,191 / -7.6% on 1,842. Hot and cold shooting from three comes back -
  the built three-point-luck read's cousin, not a new idea.
- **Against the family bar:** about 130 cells today; z 3.4 clears, this is 3.1. **No weight.**
- **What was done:** (1) a card rule - no card sells our side with either line any more
  (`sports_card_sell.THREES_SELL = False`: the case builder leaves both out, the pool's own "threes" line is not
  written; "their threes come back down" stays - that one argues the right way; words only; yesterday's Lindenwood
  card led with the arc line). (2) Two tracker LEADS from the 12/7 games, never read by the board
  (`sports.DAILY_1206_LEADS_FROM` / `mark_1206`, `sports_card_sell.threes_edge`, `sports_leads.daily_1206_tags`):
  the small favorite the threes edge would sell (judge at 50: -10% or worse = the five checks for a -1; -2% or
  better = dropped) and the spread side (judge at 100: under 47% covered = the stack play's replay; 51%+ =
  dropped).

## 5. What was wired

- **No weight. No size. No standing rule.**
- A pre-post hold on a side with a suspension in the news since its last game (the board check's hole).
- A card rule: no "threes" / "arc" matchup line (words only).
- Two tracker leads (logs only).
- Tests: `test_daily_1206_*` (three). `run_tests.py` runs them alone.

## The CLAUDE.md bullet - written out here, NOT added

This run did not edit CLAUDE.md (the rulebook is the owner's; a study run does not change it on its own). The bullet for the main session to add above "ONLY PRODUCTIVE STUDIES - NO REPEATS":

> 🚫 A SUSPENSION IN THE NEWS SINCE THE TEAM LAST PLAYED = WHO PLAYS IS UNKNOWN, AND 👌 NO CARD SELLS OUR SIDE WITH HOT / COLD SHOOTING FROM THREE (12/6 daily studies, run under the 12/6 skeptic's audit's bar - NO NEW WEIGHT; results/studies/daily_1206/README.md; tests test_daily_1206_* (three)): (1) 🚫 THE HOLD (the board check): Fairfield +230 went up 2u - the biggest play on the 12/6 board - the morning after "9 ejected, 6 suspended as benches clear in wild Manhattan-Fairfield brawl" and "Suspensions added to 5 players involved in Fairfield-Manhattan brawl"; both headlines were in our own news file and stamped on the leg, the college injury feed carries no suspensions, and a box score can't say who sits until the team plays again. FROM THE 12/7 GAMES a college hoops side with a suspension headline ABOUT ITS OWN TEAM dated on / after the day of its last game is held before the post like a side the injury rules hold - the run log names the headline; a game played after the headline clears it; the other team's suspension stays the reason it was (sports.SUSP_HOLD_FROM / susp_fresh / susp_hold; None = off - the owner's call if he would rather post and flag). A pre-post hold only: a posted pick stays, no read / price / size moves. (2) 👌 THE CARD (S2 - the case builder's matchup edges rebuilt walk-forward off the team boxes 2021-26 and put against the close): as a group the edges say NOTHING against the price (a college dog with one 1,588 of 4,258 where the close expected 1,556.1; ATS -4.5%, the base to the decimal; the NBA the same) - they describe the game, they are never quoted as a study or raised to a reason; and two mark the side that FAILS its number - "threes" (we shoot it well from three, they let teams shoot it well: ATS -9.5% on 3,418 in college, both halves; -8.1% on 1,042 in the NBA) and "arc" (they miss from three, teams miss against us: ATS -8.0% on 3,191 / -7.6% on 1,842). No card sells our side with either (sports_card_sell.THREES_SELL False: case_edges leaves both out, the pool's own "threes" line is not written; "their threes come back down" stays). Words only. TWO TRACKER LEADS from the 12/7 games, never read by the board (sports.DAILY_1206_LEADS_FROM / mark_1206, sports_card_sell.threes_edge, sports_leads.daily_1206_tags): the college hoops small favorite -150..-101 the threes edge would sell (213 of 463 against 246.3, a price-matched placebo 0 of 2,000 - but about 130 cells were read that day and counted against all of them it does not clear: judge at 50) and the spread side (judge at 100). (3) THE EFFICIENCY READ IS NOT BROKEN BY NON-D1 BLOWOUTS (S1 / S1b, after both 12/5 gap plays lost): half a point too high on a team with a 40+ win over a non-D1 school behind it; leaving those games out of the fit over-corrects and is the same model against results - no D1-only rebuild, not re-studied.

## The owner's calls (none wired)

1. **The altitude over's size** (the audit's option 4): 7-11, -4.7u at 1u; ½u would have cost -2.3u on the same
   bets. Its judge is at 50 graded.
2. **The 🔍 college hoops gap play:** 0-2, -3u live (its first two graded - a 2u and a 1u, both home dogs, both
   lost by double digits); the replay shape is +15.7% on 321. Options: leave it to its judge at 50 (as built), or 1u
   flat until then.
3. **The suspension hold** is wired as a who-plays fix (an unknown team gets no pick). If he would rather post and
   flag, `sports.SUSP_HOLD_FROM = None` turns it off.
4. Still open from 12/4 and 12/1: hold an NBA second-night dog for its report; a college football spread play off
   a win that didn't cover.

## Files

`today.py` / `board.py` / `leg.py` (the board), `role_dbg.py` / `card_dbg.py` / `eff_dbg.py` (a card's facts, the
efficiency read on one game), `yday.py` / `yday_facts.py` (yesterday), `alt6.py` / `alt_missed.py` (the overs),
`lead_tracker.py` / `lt_crossed.py` / `lt_first.py` / `lt_small.py` (the tracker), `s_today.py` (S1, S1b, S2) with
`lib.py` / `core.py` / `h.py` / `st.py` / `sf.py` (the shared cell machinery, copied from 12/5),
`seen.py` (has the findings file answered this?), `*_out.txt` (the tables).
