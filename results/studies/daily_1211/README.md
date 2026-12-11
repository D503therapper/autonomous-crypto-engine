# 12/11 daily studies

The owner's daily routine - the board check, yesterday's picks, the lead tracker and the day's NEW reads - run under
the bar the 12/6 skeptic's audit asks for (`results/studies/skeptic_1206/README.md`): a new weight only if it survives
counted against EVERYTHING read today, plus both halves and the five checks.

**In one line:** **NO NEW WEIGHT, NO NEW LEAD; ONE BUILT WEIGHT COMES OFF AT ITS OWN JUDGE** (a judge the 12/6 read
missed - it was written in the findings file, not in the code). The board's one play and the one open early play are
inside every rule and every card line is true. **Yesterday's watcher fixes held: no "SHIP FAILED", no pick settled
twice, every grade on main inside half a minute of the watcher settling it.** Yesterday went **4-2, +0.69u**.
**No posted pick, price or size changed. No standing rule changed.**

Test: `test_daily_1211_the_top_scorer_sat_spread_rank_weight_comes_off_at_its_judge_from_the_12_12_games_and_the_stack_keeps_it`
in `sports_test.py`.

## 1. The board check (12/11)

23 games on the Pacific day: 17 college hoops, 4 hockey, 1 NBA (the Spurs and the Celtics on a neutral floor), 1
college football game. A thin Friday.

| pick | size | check |
|---|---|---|
| Purdue +2.5 (-115) vs Tennessee (the spread stack: +0.08 on three weights - Tennessee a top-25 team on the road in Nov-Dec 0.03, across the hot-ATS side 0.03, across a team lucky from three 0.02) | ½u | the stack needs +0.05; -115 is inside -127; one stack play, the cap is 3; Action Network +2.5 (-113) - the second look agrees; a true home floor |
| ⛰️ Over 147.5 (-115) Wyoming @ Colorado St (the early box - the altitude over, posted 12/10 1:41 PM Pacific) | 1u | Fort Collins is 1,525 m (the rule asks 1,400); both teams' scoring reads 149.2 - not under the number; -115 is inside -130; Action Network the same number and price; the total is 148.5 now - a point our way |

One pick a game, nothing past -150 / +350, units on every pick, no puck line, no lean. No Lock, no Dog, no ⭐ (a ½u
spread play never carries it). `slate_check.json`: 23 games / 20 looked at / no problems. `pick_check.json`: one
pick, every check passes. The card audit: 2 cards, 13 lines, nothing false / outdated / senseless, quality 100.

**Every line on the Purdue card was read against the game files** (`card_facts.py` -> `card_facts_out.txt`) - **all
true:** Tennessee have not played a true road game (6-0 at home, 2-2 on neutral floors); D1 teams are 76 for 275
from three against them (28%); Tennessee covered 6 of 10; Purdue win the glass by 6.5 a game against D1 teams (389
to 317 over 11 - "plus 7"), Tennessee by 3.4; Purdue are 4-2 at home; 71.9 scored and 67.5 allowed over 11; Tennessee
lost 79-78 to NC State; Purdue won 65-62 at Wisconsin. Seven fact lines - over the floor of 6. The season line does
not say "against D1 teams" because every Purdue game was one (the pool says it only when a game was left out).

**Yesterday's two switches, seen live on this pick:** the leg carries the stamp `vs_nl_road_fav` (Tennessee are a
road favorite outside their league) and neither the stack nor the reasons read it - the rank weight that came off at
its judge yesterday is off, and it was never in the stack. And the run log names the one NBA dog and why it is not a
play: "🏀 NBA floor: no play - Celtics +114: waiting on Victor Wembanyama (F) questionable, Dylan Harper (G)
questionable" (yesterday's `NBA_FLOOR_SAYS`).

**Why nothing else is up - and nothing should be** (the run log + a dry run of the board at 18:13 UTC,
`tools/board_preview.py`): the Rangers and the Red Wings are both held (two men out each); the Sharks +114 have a
dog score of +2.9 against the gate of 6, no named reason and an own read 3 points under the price; the Flames +170
score -8.5, the Islanders +310 -10.7; the Celtics wait on two Spurs who matter; no college hoops dog's read beats
its price (Purdue's moneyline +132 scores 4.9 with the money running the other way and the read a point under). The
floor's second play needs a named reason and a score of 0 or better - no dog has both, and the board has a unit play,
so no fallback. A thin day is the price of not betting losers (11/20).

Nothing to fix on the board.

## 2. The grading - last night's watcher (the 12/10 fixes, their first night)

`fetch_watch_logs.sh` (eight jobs created 00:36-05:29 UTC on 12/11), `watch_log.py` -> `watch_log_out.txt`. The fixes
(`sports_live.PULL_ONE_BRANCH` / `SHIP_LEFT` / `SHIP_MAX_S`) reached main at 19:06 UTC on 12/10 - every job last night
ran with them.

| | the night of 12/9 | **the night of 12/10** |
|---|---|---|
| "SHIP FAILED" lines | 5 | **0** |
| picks settled a second time by the next job | 2 | **0** (6 picks, 6 "settled" lines) |
| the watchdog restarting a hung check | 13 | **0** |
| a pull that timed out / a push refused | every job's first minutes | **none printed** |
| "the checkout was stuck on N unmerged files ... main's copy taken" | 12 | 13 - the 12/9 heal, working (card_audit.json nearly every time: the watcher and the hourly run both write it) |

| pick | the watcher sees a game end | settled | on main ("results ...: grades first") | settled -> main |
|---|---|---|---|---|
| Vermont, Fordham | 01:50:14 (a grader starts; the one that settles both starts 01:52:22) | 01:52:33 | **01:52:45** | 12 s |
| Oilers | 02:40:16 | 02:40:24 | **02:40:45** | 21 s |
| Penguins | 02:48:55 | 02:49:04 | **02:49:25** | 21 s |
| Trail Blazers | 03:39:55 | 03:40:04 | **03:40:20** | 16 s |
| Mammoth | (the game ended in the gap between two jobs - one watch stopped 04:42, the next started 04:43:03) | 04:45:38 | **04:45:59** | 21 s |

Every grade was on main inside half a minute of being settled, and four of the five finals were settled 8-9 seconds
after the watcher saw the game end. Said plainly, the two soft spots: (a) the job log does not name WHICH game ended,
so for Vermont / Fordham it cannot say whether the 01:50:14 grader was their final or another game's - at worst the
pair took 2 minutes 31 seconds from the first sight of a final to main; (b) the Mammoth final fell in the 46-second
gap between two jobs and was graded 2 minutes 35 seconds after the new watch started - the hourly run at 04:39 did
not have it yet, so the wait was at most about six minutes (the log cannot say closer). Both are inside the "minutes" the 11/21 rule asks for.
Nothing to fix.

## 3. Yesterday's picks (12/10) - 4-2, +0.69u

| pick | result | why | the close |
|---|---|---|---|
| ⭐ Penguins +154 ½u (the hockey Dog of the Day, dog score 6.35) | LOST 2-0 at the Panthers | 0-0 after two periods, both goals in the third; shots 25-28; 0 for 3 on the power play, 20 giveaways. A fair Dog that never scored - the card's "already beat 'em 4-0" was true and worth nothing on the night | closed +164 - 1.5 points worse |
| Mammoth -142 ½u (a thin-edge favorite value play) | WON 3-1 vs the Blues | 2-1 after one, an insurance goal in the third; the Blues out-shot them 26-24 - the card's "outshoot teams by 3" did not show, the lead did | closed -170 - **beat it by 4.3 points** |
| Oilers -130 ½u (a favorite value play, posted 12:34 PM) | WON 3-1 at the Sabres | a goal a period; **2 for 3 on the power play** against the kill the card called leaky (25 against in 94); shots 29-26 | closed -135 - beat it by 0.9 |
| Trail Blazers +106 ½u (the NBA floor, dog score 4.25, posted 3:18 PM) | LOST 129-95 at the Mavericks | 39-41 after one, then 16-28 in the second; 34 of 101 from the floor, 13 of 54 from three, 26 turnovers; the paint the read stood on gave up 58. Four Portland guards were listed out when it posted (Holiday, Lillard, Sharpe, Krejci) - weighed in the read, as the rule says; the card's header named them | closed +106 - the same |
| Vermont +4.5 (-106) ½u (the stack: the hot-ATS side across + the glass) | WON 84-74 outright at Merrimack | the glass reason showed in full - **36 rebounds to 18**; 33 of 52 from the floor, 10 of 16 from three; up 44-35 at the half | closed +4.5 (-107) - the same number |
| Fordham -13.5 (-102) ½u (the stack: the same two weights) | WON 77-60 vs Bryant | the glass again - **42 to 28**; up 41-25 at the half | closed -13.5 (-113) - the same number, 2.6 points better on the juice |

The board 4-2, +0.69u on 3u; no early play or live bet graded. Beat the close on 2 of 6, the same number on 3, worse
on 1. Pick audit: no flags. **The spread stack went 2-0 and is 13-8 live (61.9% covered, +2.0u on 10.5u)** - its
judge reads at 100 graded, off under 52.4%. Nothing false in any read; nothing to fix.

## 4. The lead tracker - one built weight at its judge, taken off

`lt_crossed.py 2026-12-10` -> `lt_crossed_out.txt` (what crossed a round mark since yesterday); `lt_judges.sh` ->
`lt_judges_out.txt` (yesterday's list again); **`lt_old_judges.sh` -> `lt_old_judges_out.txt` - NEW: every judge
rule written in SPORTS_FINDINGS.md beside a built weight, not only the ones in a code comment** (29 tags, each read at
its judge size with the 12/5 reader).

**⚖️ THE TOP-SCORER-SAT SPREAD-RANK WEIGHT IS OFF FROM THE 12/12 GAMES (`sports.NCAAB_TOP_OUT_RANK_OFF_FROM`, None =
as built; `ncaab_top_out_rank_w`).** Built 11/3 (a college hoops spread side whose top scorer missed its last game:
-0.03 on the spread rank), with its judge written in its SPORTS_FINDINGS entry: "judge at 50: the flagged dogs at or
above -6% (or the spread side covering 50%+) = the weights come off." The 12/6 read saw the tag at 50 and called it
"built with no judge of its own" - the rule was in the findings file, never in the code.

| "college hoops spread side, top scorer missed its last game (fade)" | the faded side |
|---|---|
| the first 50 graded | **26-24 covered (52.0%)** |
| all, to 12/10 | 31-27 (53.4%) on 58 |
| November / December | 15-17 / 16-10 |

The faded side is not failing its number live - at its judge size or since. For a game on / after the 12/12 Pacific
day the -0.03 on the flagged side's spread RANK is off; the stamp and the tag keep logging. **What is NOT touched,
and why:**

- **The ½u spread stack keeps reading the fact both ways** (-0.03 on a side whose own top scorer sat, +0.03 across
  one). The stack play was replayed as a whole and is judged on its own record at 100 graded (13-8 live); a term
  comes out of it on that replay, never on a rank weight's judge - and taking the minus term out would only ADD
  plays on a side the study says to fade. So with leans gone, **no play changes.** The owner's option is in section 7.
- **The dog's -2 and the favorite's -2** (the same fact on the moneyline): their tags are at 18 and 16 graded of
  their 50 - the flagged dogs 4-14, -35.8% (the fade working), the flagged favorites 13-3 (against it). Too early.

**Read at its judge, on the line, and LEFT ALONE - said plainly:** the glass's spread weight ("college hoops spread
side out-rebounded by 6+ a game (fade)", 11/3: "judge at 50: the faded side covering 52%+ = its weight comes off").
Its first 50 graded covered **26-24 - 52.0%, exactly on the line.** It was never read at its 50 (it crossed in
mid-November, before the 12/4 rule). Since then: **174-190 on 364 (47.8% covered, -8.7%)** - the fade is working on
seven times the sample. A judge is there to ask whether the faded side is failing its number; on 364 it is. Taking
the weight off on the first 50 against the next 314 would be reading the rule and not the record. It stays; the
other reading is the owner's option (section 7).

**Read at their judge and left alone (no change since yesterday):** the small favorite away from home in Nov-Dec
(23 of the first 50, 136-118 on 254); the slight favorite the efficiency read is 3+ under (25-25 at 50; 72-81,
-13.7% on 153 - working); the NBA market-fade dog (the built NBA half 10-21, -9.6% at 31 of its 50; the NHL half,
no weight since 11/2, 16-26); the college football scoreboard-over-yards side (24-26 at 50, read 12/5).

**Not at their size yet:** the top-25 road team in Nov-Dec 9-7 covering at 16 of 50 (the home side across 8-11 -
today's Purdue play leans on it); the hot-ATS side 1-3 at 4 (it needs 10 priced games a team - it only started
firing this week); the rusty home side 12-17 / its visitor 19-11 at 30 of 50; the paint dog 7-7 / the dog facing one
5-13 at 14 and 18 of 60; the road giveaway dog 3-7 at 10; the second-night NBA dog 2-2; the top-minutes-sat dogs 4-6
(NBA) and 2-3 (hockey); the weak-building small favorite 3-3 at 6 of 50; the neutral-site-return road dog 16-23,
+10.6% at 39 of 50 (running against its fade - read it at 50); the interception-unlucky college dog 11-20 at 31.

**Crossed a round mark, no rule attached:** "NHL dog, the money left it 2+ since the open (fade)" 23-54, -22.3% at
77 (19-31 at its 50 - the fade is working, 4-23 since); "NBA dog on a 12+ game slate" 23-30, +25.4% at 53 (the built
+2 - holding) with its home half 5-18, -37.6% at 23 (the study said the home dog carried the edge; live it is the
road dog - a note, 23 games); the 4-5 nights' rest spread side 34-41 at 75; "the favorite's goalie tonight IS its
#1" 16-37 at 53 (the control of a lead judged at 100); the stack +0.05+ 13-8 at 21. Highlights, not acted on: money
10+ over tickets -3.5% on 741; reverse line move -2.2% on 449 (hockey 35-20, +33.7% on 55; the NBA 24-53); 70%+ of
tickets -2.9% on 398.

## 5. The day's reads (41 cells - the family bar is |z| 3.23; the best cell is 2.58 on 26 plays)

**No genuinely new conventional money question was found** (12/8 - 12/10 said the same). Both reads come off the
last two boards and use data no replay could see - what was stored on the posted legs (`s_today.py`; wins against
the no-vig close, a spread side a coin).

- **S1 - OUR OWN MEN OUT AT THE POST** (`s1_our_own_men_out_at_the_post_out.txt`). Yesterday's Trail Blazers posted
  with four of their own guards listed out. The replay boards carry no injury report, so no study has read a posted
  play by the men its own leg lists out. Nobody of ours listed out 71-56 against 57.7 expected (z +2.40, +14.5u on
  116u); 1-2 of ours out 25-17 against 18.8; **3+ of ours out 12-27 against 16.7 (z -1.56, -1.2u on 30u, both halves
  under: 9 of 26 against 11.0, 3 of 13 against 5.7)** - and those 39 beat the close 15 times to 6. Where it lives:
  **football** - the NFL 1-6, college football 5-12 (long reports, and the paused 🔍 gap play is in there); the NBA
  5-8 against 5.5 expected - nothing; hockey has no such play (the hold). Under the bar, football-made, and football
  is nearly done. **Nothing to change, no tag** - the list is on every leg, so the record keeps itself; read the NBA
  cell again at 30 (13 now).
- **S2 - THE ONLY PLAY ON THE BOARD** (`s2_the_only_play_on_the_board_out.txt`). Today's board is one play. The
  11/20 study asked the replay whether the NEXT side in line on a thin day is worth adding (no). Not asked: are the
  plays that DO post on a thin day a different bet? The only play of its day 8-4 against 5.6; two that day 21-25
  against 20.8; 3-4 that day 35-33 against 30.8; 5+ 45-38 against 36.4 (z +1.94; since 11/17 29-16 against 20.8,
  z +2.49). A thin day (1-2) 29-29 against 26.4, a full day (3+) 80-71 against 67.2. The full days have run better,
  under the bar, and the thin-day plays are not losing to their price. **Nothing to change** - no reason to hold
  the one play a thin day finds, and (11/20) none to add a second.

## 6. What is wired

| | switch | what it does |
|---|---|---|
| ⚖️ the top-scorer-sat spread-rank weight is off | `sports.NCAAB_TOP_OUT_RANK_OFF_FROM` "2026-12-12" | its own judge (11/3); a spread-rank weight - the stack keeps the fact, no play changes |

**No new weight. No new lead. No pick, price, size or standing rule changed.**

## 7. The owner's calls (not wired)

1. **The glass's spread weight, by the letter of its judge.** At its 50 the faded side covered 26-24 - exactly the
   52% that takes it off. On all 364 it covers 47.8% (-8.7%) - the weight is right. Kept. To take it off anyway
   (rank and stack - yesterday's Vermont and Fordham plays stood on it, both won): say so.
2. **The top-scorer term in the ½u spread stack.** The rank weight is off at its judge; the stack keeps the term
   (13-8 live, judged at 100). Taking the minus half out of the stack would add a few plays a month on a side whose
   own top scorer sat - live that side covers 31-27. Not earned on 58; needs the stack play's replay.

Still open from before: the altitude over's size (9-11 at 1u, 20 of its 50; one open tonight), the 🔍 hoops gap play
(0-2), the suspension hold's off switch, an NBA second-night dog held for its report (12/1), a college football
spread play off a win that didn't cover (12/4), the audit's eight options, the Odds API key (still 401 on every run
- Bovada is covering tennis), and for the crypto side the paper engine's pulls that name no branch (12/10).

## 8. The CLAUDE.md bullet (WRITTEN OUT HERE, NOT ADDED - paste above "ONLY PRODUCTIVE STUDIES")

- ⚖️ A JUDGE WRITTEN IN THE FINDINGS FILE IS A JUDGE (12/11 daily studies - no new weight, no new lead; results/studies/daily_1211/README.md; test test_daily_1211_the_top_scorer_sat_spread_rank_weight_comes_off_at_its_judge_from_the_12_12_games_and_the_stack_keeps_it): (1) THE COLLEGE HOOPS TOP-SCORER-SAT SPREAD-RANK WEIGHT (11/3: -0.03 on a spread side whose top scorer missed its last game) IS OFF FROM THE 12/12 GAMES (sports.NCAAB_TOP_OUT_RANK_OFF_FROM, None = as built; ncaab_top_out_rank_w): its own judge - "at 50: ... the spread side covering 50%+ = the weights come off", written in its SPORTS_FINDINGS entry and never in the code, so the 12/6 read called it "built with no judge of its own" - the first 50 graded flagged sides covered 26-24, all 58 to 12/10 31-27. The stamp and the tag keep logging. THE ½u SPREAD STACK KEEPS THE FACT BOTH WAYS (ncaab_spread_stack - the stack play is judged on its own record at 100; a term comes out of it on the stack play's replay, never on a rank weight's judge), the dog's -2 and the favorite's -2 are at 18 and 16 of their 50; no play moves. (2) THE TRACKER READ ASKS THE FINDINGS FILE TOO (results/studies/daily_1211/lt_old_judges.sh - every judge rule written beside a built weight, read at its size). (3) A JUDGE ON THE LINE IS READ ON THE WHOLE RECORD: the glass's spread weight covered 26-24 at its 50 - exactly its 52% - and 174-190 on 364 since (47.8%, the fade working); it stays, the letter of the rule is the owner's option. (4) THE 12/10 WATCHER FIXES HELD ON THEIR FIRST NIGHT: no SHIP FAILED (5 the night before), no pick settled twice, every grade on main 12-21 seconds after the watcher settled it. (5) NOT A RULE, READ ONCE: a board play posted with 3+ of our own men listed out is 12-27 against 16.7 expected - made in football (the NFL 1-6, college 5-12), the NBA 5-8 against 5.5; the plays a thin day finds are not losing to their price (1-2 a day 29-29 against 26.4) - never a hold, never a second play added.
