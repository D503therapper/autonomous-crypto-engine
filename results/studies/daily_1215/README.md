# 12/15 daily studies

The owner's daily routine - the board check, yesterday's picks, the lead tracker and the day's NEW reads - run under
the standing bar (the 12/6 skeptic's audit, made the standing bar by the 12/15 decisions): a new weight only if it
survives counted against EVERYTHING read today, plus both halves and the five checks.

**In one line:** **NO NEW WEIGHT. TWO NEW TRACKER LEADS. ONE CARD BUG FIXED AT THE ROOT, NOT A PICK:** the Flames
+136 2u Dog card said "Sabres played last night", "second night in a row for the Sabres" and "Colten Ellis was in
net for Sabres last night" - the Sabres' last game was a 2 PM Eastern start in Ottawa, 29 hours before tonight's
puck. A back-to-back by the clock, never "last night". A card now says WHEN the first game was played ("yesterday
afternoon"), at the write-up's last step and on every render (an older card is fixed on the page). The board's two
plays are inside every rule. Yesterday went **1-2, -0.09u** and **beat the close on all three**. The day's one new
question came off that same card: **does it matter WHEN the first game of a back-to-back was played?** Hockey: no -
the 29-hour clock is right and the Flames' spot is the spot. The NBA: maybe - a lead, two tags. 209 cells, the bar
|z| 3.7, the best NEW cell 2.1 on 84. **No posted pick, price or size changed. No standing rule changed.**

Tests (two, in `sports_test.py`):
`test_daily_1215_board_check_last_night_is_only_said_of_a_night_game`,
`test_daily_1215_the_back_to_back_that_opened_with_a_day_game_is_an_nba_lead_and_moves_nothing`.

## 1. The board check (12/15)

60 games on the Pacific day; `slate_check.json`: 60 games / 46 looked at / no problems. `board.py` -> `board_out.txt`;
`shown.py` -> `shown_out.txt` (each card as the page shows it); `flames_card.py` -> `flames_card_out.txt`.

**What posted - and nothing else through 18:11 UTC (the last look):**

| pick | size | check |
|---|---|---|
| ⭐ Flames +136 at the Sabres - the hockey Dog of the Day (dog score 6.63 against the gate of 6: the Flames 96 hours off, the Sabres inside the 29-hour back-to-back clock; the price came to us, +150 -> +136) - posted 16:00 UTC, the same play the 13:38 preview had | 2u | a hockey Dog at +100..+150 is 2u; the own read 41.8% is not under the no-vig market's 40.7% (hockey's own-read rule); the ⭐ sits on it at 2u - a Dog of the Day at +150 or shorter whose read (47.3%) beats what +136 needs (42.4%) - stamped `best` + `best_2u`; NOT a 💎 (the score is under 8); Action Network +135; nobody on the report for either side; the Sabres' goalie said only as "expected, not confirmed" and the page holds his line until the goalie page confirms him |
| Pacific +107 at New Mexico St - the college hoops dog slot at a dog read of 7 (the efficiency ratings have Pacific the better team on this floor 2, the study weights 3 - the glass, the favorite lost its last - a defense-first team against a bottom-third offense 2) - posted 16:38 UTC as a mid-day add | 2u | a read of 5+ is 2u (the 11/17 size, `two_at` 5 stamped on the pick); both teams 4+ games (12 and 10); a true road dog; one pick a game; Action Network +106; New Mexico St's G. Warren out (Covers alone - named single-sourced on the health line, as built). WHY IT WAS NOT ON THE 8 AM BOARD: Pacific was the FAVORITE all night (-117 at 01:25 UTC) and -101 at 13:04 UTC - not a dog, so not in the slot; the price crossed to +107 at 16:38 and the hourly run took it. Right by the rules |

No Lock (nothing met the standard), no early play open, no NBA play (the floor said why: the Cavaliers and the Trail
Blazers waiting on a questionable key man). One pick a game, nothing past -150 / +350, units on both, no lean.
The ⭐ stays on the Flames: it was given on the opening board and both plays are 2u; from 12/1 a 2u ⭐ is a Lock's
or a Dog of the Day's.

**The page cut one true-when-written line off the Flames card, and that is the check working:** "⚡ 27 goals against
on 98 kills for Sabres" was written with the morning preview; the box of the Sabres' Monday afternoon game landed at
15:40 UTC (103 kills now) and the render's box-number check took the line off and pulled a spare in. The version
bump below writes the open card again with today's count.

**Still named, not fixed:** Pacific went up in the live watcher's run ("results 16:38: 0 graded, 1 new"), so it has
no row in `pick_check.json` (Arizona St 12/14, UC Davis 12/3 the same way) - checked by hand above. On the NEXT list
with its merge driver.

**Looked at and left alone - Calgary / Edmonton / Vancouver / Winnipeg read an hour "off" since November.** The game
rows' clock (tzo) for those four buildings did not fall back on 11/1 (Calgary -6, Vancouver -7, Winnipeg -5). Not a
bug: the machine's time-zone file (2026e) has British Columbia, Alberta and Manitoba on daylight time all year from
2026, and the puck drops agree (01:00 UTC = 7 PM in Calgary). Nothing the engine bets reads a Canadian building's
zone (the East-West spots are the NFL's); the fitted models' zone count for a visitor there is one hour different in
winter than last winter - a note for the Monday review, not a fix.

### The fix - ☀️ "LAST NIGHT" IS ONLY SAID OF A NIGHT GAME (words only)

`sports_breakdown_v24.YDAY_SAID` / `NIGHT_FROM_H` / `game_when` / `said_when` / `b2b_whens` / `card_when`;
`sports_card_check.day_game_said` (`Q_DAY_GAME`); `sports_dashboard.max_note` / `WHY_TAG` / the page's `WHYL`;
breakdown VERSION 97.

The Sabres' last game: Monday 19:00 UTC at the Senators - 2 PM in Ottawa. Tonight's puck: 00:00 UTC. 29 hours - a
back-to-back by the engine's clock (and the study below says the clock is right), but the card said it three ways
that are false for an afternoon game:

| as posted | as it reads now |
|---|---|
| 😮‍💨 Live dog. We got Flames — **second night in a row** for the Sabres, a night off for the Flames. | ... — **second game in two days** for the Sabres, a night off for the Flames. |
| 🥅 Colten Ellis was in net for Sabres **last night**, so it's Ukko-Pekka Luukkonen (...) tonight. | 🥅 Colten Ellis was in net for Sabres **yesterday afternoon**, so it's ... |
| ✅ Bottom line: Flames (+136). Sabres played **last night**. Tell the homies. | ✅ Bottom line: Flames (+136). Sabres played **yesterday afternoon**. Tell the homies. |

- **The rule:** when the first game of a back-to-back started is read off the clock of the building it was played in
  (the game row's tzo): 5 PM or later = "last night"; noon to 5 PM = "yesterday afternoon"; before noon =
  "yesterday"; the same local day (a doubleheader) = "earlier today". "Second night in a row" / "second night of a
  back-to-back" are said only of two night games - otherwise "second game in two days" / "second game of a
  back-to-back". "On a back-to-back" and "played yesterday" are true either way and stay.
- **At the root:** every pool that says it (the 😴 / ⏳ rest lines, the 🥅 goalie line, the reason map under the
  pick, the named-absence tail, the bottom line's reason, the leg's ways-to-say lists and its spares) goes through
  ONE last step in `breakdown()` that knows the clock - the same place "tonight" becomes "today" on a day game - so
  a new pool cannot miss it. The leg carries `b2b_when`.
- **On the page:** `day_game_said` runs in the card check on every render (the body, the bottom line, the line under
  the pick, the early rows) and in the 💎 note, pinned to the team the line names; a line about a team that really
  played at night is left alone. So the posted Flames card is right on the next page build, before any rewrite.
- **The generic chips** (an old pick's fallback, the question box's reason) say "on a back-to-back — tired legs",
  true either way.
- **No clock on the row = the words as written** - never a guess. About 1 hockey back-to-back in 6 and 1 NBA one in
  10 opens with a day game (this season and last: 102 of 594 / 58 of 564).
- Words only: the 29-hour clock, the +3, the read, the pick, its price and its units never move.

## 2. Yesterday's picks (12/14) - 1-2, -0.09u, the close beaten on all three

`yday.py` -> `yday_out.txt`; `yday_box.py` -> `yday_box_out.txt`.

| pick | result | why | the close |
|---|---|---|---|
| ⛰️ Over 159.5 (-110) 1u Winthrop @ Wyoming (the early box, posted 12/13) | WON 88-79 (167) | 76 at the half (38-38), 91 after it; 39 free throws made between them on 58 tries, Wyoming 5 turnovers - a game played at the rule's pace, 7,165 feet up | closed 162.5 - **3 points better than the close** |
| Charleston -1.5 (+106) ½u at Belmont (the spread stack at exactly +0.05) | LOST 81-74 | 32-42 at the half and never back inside the number. **Belmont owned the glass 43-21** (14 offensive rebounds) and the paint 40-28; Belmont gave it away 20 times and still won by 7. The read's main fact was true and did not carry: **Jack Smiley, who sat their last game, was back - 25 minutes, 10 points, a starter** | closed -1.5 (+101) - the same number, **5 cents better than the close** |
| Arizona St +1.5 (-122) ½u at Oregon St (the stack +0.07) | LOST 83-81 | **by half a point.** Arizona St won the glass 39-32 with 15 offensive rebounds (the read's weight, true on the night) and missed - 30 of 72 from the floor; Oregon St went 22 of 23 at the line to 13 of 16 and hit 7 of 21 threes (the "hot from three" side did cool off) | closed Arizona St **-1.5** - **3 points better than the close**; the market came all the way to our side and the game landed between the two numbers |

Beat the close on 3 of 3. **Two fair ½u bets that lost and one that won** - no missed injury, no starter wrong, no
stale number, no false card line (the Charleston card's lines re-derive; the 12/14 scorer fix was on it). Two notes
for the record, neither a bug: (1) the Charleston play is the 12/14 S2 cell exactly - the side across a top scorer
who sat a game his team WON (as the dog) - the half of the stack fact with nothing behind it in the replay; its tag
logged the loss (judge at 60). (2) Arizona St at +1.5 losing by 2 after closing -1.5 is what beating the close by 3
points looks like on a bad night. The spread stack is 17-11 live (61%); the altitude over 12-11 at 23 of its 50.

## 3. The lead tracker

`lt_crossed.py 2026-12-14` -> `lt_crossed_out.txt`; `lt_judges.sh`, `lt_old_judges.sh` -> `*_out.txt`;
`lead_tracker.py` -> `lead_tracker_out.txt`.

**No built weight and no lead reached a stated judge today.** Crossed a round mark, read against its rule, nothing to
do: the NHL road favorite -150..-101 25-16, +12.5% at 41 (a lead with no judge - "the one side worth posting the
night before" is the owner's call and it has not asked for one); the NBA / NHL dog that lost the first quarter /
period 3 straight (a fade lead) 19-21, **+33.2%** at 40 - running the wrong way for a fade, no judge on it, never a
weight; the college hoops spread side with studied weights +0.05+ outside the stack 19-21 at 40 (its judge is 50).
Still short: **the NBA floor 6-11 at 17 of its 20** (no NBA floor play since 12/12 - under 35% at 20 = off; one win
in its next three keeps it); the neutral-site-return road dog 17-23, +13.1% at 40 of 50; the top-25 road team 11-8
at 19 of 50; the hot-ATS side 8-12 at 20 of 50; the weak-building small favorite 8-4 at 12 of 50; the paint dog 10-9
at 19 of 60 and the dog facing one 6-16 at 22; the second-night dog 3-4; the top-minutes-sat dogs 5-10 (NBA) and 4-4
(hockey). The seven spread tags that started logging 12/14 have no graded rows yet worth reading.

## 4. The day's reads (209 cells - the family bar is |z| 3.7; the best NEW cell is 2.1 on 84)

**Checked first and dropped because answered before** (`SPORTS_FINDINGS.md`): the back-to-back by WHERE the two
games were (11/4 - road-road in a new city), by the DOG's own clock (11/29 - the day game yesterday), by the second
night's morning price (12/1) and by who sat (12/2); matinees tonight (10/27, 11/x); the team after a shutout (10/16 -
the Flames were shut out 4-0 their last time out); after overtime on a back-to-back; the goalie on back-to-back
nights (10/8, 10/19, 11/19); the favorite's soft schedule / the soft wins (12/4 - the Pacific card's lead line); the
weak building's visitor (12/5); the price through pick'em (10/10 - Pacific crossed it this morning); "sharp money" on
a hockey dog (the drift weight, the reverse-move tag). What was left is ONE variable the file had never read, asked
by today's card.

**THE VARIABLE:** the engine reads a back-to-back as one fact - the last game started inside 29 hours. It had never
read WHEN the first game was played: a night game (a 22-24 hour turnaround and a flight overnight) or a day game
(26-29 hours and a night in bed). FIRST GAME = the team's last game, inside 29 hours; NIGHT = it started at 5 PM or
later on its own building's clock; DAY = before 5 PM. Fixed before the run.

`s_today.py s1 s2 s3`, `s_follow.py f1` -> the `s1_*`, `s2_*`, `s3_*`, `f1_*` `_out.txt` files. The close 2018-26
(train 2018-22 / held 2023-26); the early price = the paid 8 AM look where we hold it, ESPN's open 2023-26.

| # | read | verdict | numbers |
|---|---|---|---|
| S1 | **HOCKEY - the rested dog against a favorite on a back-to-back (the built +3, the 💎's spot, today's Flames), by when the first game was played; and the dog ON the back-to-back (the built -3)** - at the close | **ANSWERED: NO DIFFERENCE. The 29-hour clock is right; a day game then a night game is a back-to-back.** Nothing moves | the rested dog +100..+350: first game at NIGHT 205 of 470 where the close expected 192.2, +3.5% (train +3.9% / held +3.2%); first game a DAY game **26 of 58 against 23.3, +10.0%** (train -6.1% on 25 / held +22.2% on 33). The dog ON the back-to-back against a rested team: night 336 of 1,041 against 394.7 (z -3.8), -18.4%; day **42 of 137 against 51.7, -20.4%** (a price-matched set as bad 161 of 2,000). By the turnaround: 21-25 hours +5.9% on 479; over 25 hours -11.9% on 49 (18 of 49 against 19.9 - nothing). The small favorite the same story on both sides |
| S3-hockey | **the same cells at the EARLY price (the number the board bets)** | **the same answer, louder: the spot pays at the morning number either way** | the rested dog against a back-to-back: night **126 of 272 against 109.5 (z +2.1), +11.8%**, the close moves 2.3 points to the dog; day **23 of 48 against 19.1, +17.3%**, the close moves 1.7 points to the dog (the 8 AM look +20.0% on 17, the open +15.8% on 31). The dog ON one: night -24.7% on 477 (z -3.6), day -28.6% on 87 (24 of 87 against 33.4, z -2.1) |
| S2 | **THE NBA - the same two reads at the close** | **a LEAD: an NBA back-to-back that opened with a day game does not play like one** | the dog ON a back-to-back against a rested team: first game at NIGHT 316 of 924 against 324.3, -8.1% (train -6.7% / held -9.4%); first game a DAY game **38 of 84 against 29.0 (z +2.1), +30.4%** (train +35.8% on 48 / held +23.2% on 36; the open +26.2% on 27). Against the spread the rested side ACROSS a day-first back-to-back **-14.3% on 185 (z -2.0)** - train -6.5%, the held seasons 2022-26 every one down (-40 / -18 / -24 / -14 / -15) - where across a night-first one it is -3.1% on 2,176 (the base is -4.4%). The rested DOG across a day-first one: 19 of 56 against 20.0 (nothing; train +61.7% / held -35.8% - a coin) |
| S3-NBA | **the NBA dog on its OWN second night, whoever it plays (the built 12/1 -1), at the early price, by the first game** | **the same lead: the built -1's loss is the night-first half** | first game at NIGHT **323 of 1,012 against 356.2 (z -2.2), -14.4%** (the 8 AM look -15.1% on 534, the open -13.6% on 478; a price-matched set as bad 29 of 2,000; the close moves 0.9 points against it); first game a DAY game **31 of 74 against 25.4 (z +1.4), +19.3%** (the 8 AM look +27.9% on 32, the open +12.9% on 42; as good 145 of 2,000; the close does not move, +0.55). At EVERY early price -400..+350: day-first **71 of 132 against 60.6 (z +1.9), +14.5%** - 6 of 7 seasons up; night-first 882 of 1,954 against 927.5 (z -2.2), -10.4% |
| f1 | **WHY? The 12/1 mechanism was the rest night - does the top-minutes man sit less after a day game?** (the box 2016-26: the three top-minutes men who PLAYED the team's last game) | **NO - they sit as often. No mechanism, so no weight** | a top-3 man sits 7.6% of ordinary nights, **12.0% of second nights after a night game, 14.9% after a day game** (1+ of the three sitting: 27% / 31% of team-games). With all three playing the day-first dog is 21 of 48 against 16.7; with one sitting 17 of 31 against 14.2 at every price - the cell is not the lineup. Home / road and the first game's hour (before 2 PM / 2-5 PM) split nothing |

**The honest read of the NBA cell.** Two z-scores near 2 on 74-185 games, on a 209-cell day, with the one mechanism
anybody would name (the stars rest less) checked and false. The market does treat the two halves differently - the
close moves about a point against a night-first second night and not at all against a day-first one - and the
day-first side has beaten its number in 6 of 7 seasons. That is a lead and nothing more: the built -1 stays on every
NBA second night; the tracker judges the day-first half.

**Not ten.** The owner's rule is no repeats: one variable the file had never read, cut the four ways the engine
uses a back-to-back, plus the one follow-up that could have made it a weight. Nothing else on today's board asked a
question the file had not answered.

## 5. What is wired

| | where | what it does |
|---|---|---|
| ☀️ "last night" only of a night game | `sports_breakdown_v24.YDAY_SAID` / `game_when` / `said_when` / `b2b_whens` / `card_when` (the last step of `breakdown`); `sports_card_check.day_game_said`; `sports_dashboard.max_note` / `WHY_TAG` / `WHYL`; VERSION 97 | words only - every pool, the page's check on every render, the 💎 note, the generic chips |
| two tracker LEADS from the 12/16 games | `sports.DAILY_1215_LEADS_FROM` / `mark_1215` (stamps `b2b_first` / `opp_b2b_first` on an NBA side), `sports_sched.first_game_when`, `sports_leads.DAILY_1215_FROM` / `daily_1215_tags` (called from `tags` AND `spread_tags`) | a log only - the board never reads the stamps |

The two tags: "NBA dog on the second night of a back-to-back that opened with a day game, the 8 AM price (lead - the
-1's weak half)" - judge at 30 graded: +10% or better = the five checks for taking the built -1 off after a day game;
-10% or worse = dropped. "NBA spread side across a team on a back-to-back that opened with a day game (fade) (lead)" -
judge at 40: under 45% covered = the five checks for a spread rank weight; 52%+ = dropped. About 12 and 25 a season -
slow, on purpose.

**No new weight. No pick, price, size or standing rule changed.**

## 6. The owner's calls

**None new.** The 12/15 decisions closed the list this morning; nothing today re-opens one. Standing judges in
sight: the NBA floor at 20 (6-11 at 17), the hockey hold's tag at 60 (the rule starts with tomorrow's games), the
altitude over at 50 (12-11 at 23).

## 7. The CLAUDE.md bullet (WRITTEN OUT HERE, NOT ADDED - paste above "ONLY PRODUCTIVE STUDIES")

- ☀️ "LAST NIGHT" IS ONLY SAID OF A NIGHT GAME, AND THE BACK-TO-BACK IS READ BY WHEN ITS FIRST GAME WAS PLAYED (12/15 daily studies - no new weight, two tracker leads, one card fix that touches no pick; results/studies/daily_1215/README.md; tests test_daily_1215_* (two); breakdown VERSION 97): (1) THE CARD (the 12/15 board check - the Flames +136 2u Dog: "Sabres played last night", "second night in a row for the Sabres", "Colten Ellis was in net for Sabres last night" - the Sabres' last game was a 2 PM Eastern start in Ottawa, 29 hours before the puck): a back-to-back line says WHEN the first game was played by the clock of the building it was played in (the game row's tzo) - 5 PM on = "last night", noon to then "yesterday afternoon", before noon "yesterday", the same local day "earlier today"; "second night in a row" only of two night games, else "second game in two days" (sports_breakdown_v24.YDAY_SAID / NIGHT_FROM_H / game_when / said_when - ONE last step in breakdown() over every pool, the line under the pick, the ways-to-say lists and the spares; sports_card_check.day_game_said on every render, the bottom line, the early rows and the 💎 note too, so an older card is fixed on the page; the generic reason chips say "on a back-to-back"). No clock on the row = the words as written. Words only - the 29-hour clock, the read and the pick never move. A NEW POOL THAT TALKS ABOUT A BACK-TO-BACK WRITES "last night" AND LETS THE LAST STEP SAY WHEN. (2) HOCKEY, THE BACK-TO-BACK BY ITS FIRST GAME (S1 / S3, never read before): NO DIFFERENCE - the rested dog against a favorite on one is +11.8% on 272 at the early price after a night game and +17.3% on 48 after a day game (the close moves 2.3 / 1.7 points to the dog), the dog ON one -24.7% on 477 / -28.6% on 87; at the close +3.5% on 470 / +10.0% on 58. The 29-hour clock is right, the +3 and the 💎's spot stand - not re-studied. (3) THE NBA (S2 / S3 / f1): a team on its second night after a DAY game does not play like a back-to-back - at every early price 71 of 132 where the price expected 60.6 (6 of 7 seasons up) against 882 of 1,954 against 927.5 after a night game; as a dog 31 of 74 against 25.4 (+19.3%) against 323 of 1,012 against 356.2 (-14.4%); the spread side across one -14.3% on 185. Under the day's bar (209 cells, |z| 3.7) and with no mechanism (a top-minutes man sits 14.9% of second nights after a day game, 12.0% after a night game) - TWO TRACKER LEADS from the 12/16 games, never read by the board (sports.DAILY_1215_LEADS_FROM / mark_1215, sports_sched.first_game_when, sports_leads.daily_1215_tags): the NBA dog on its second night after a day game at the 8 AM price (judge at 30: +10% or better = the five checks for taking the built -1 off there) and the NBA spread side across one (judge at 40: under 45% covered = the five checks for a rank weight). The built -1 (NBA_SECOND_NIGHT_PTS) stays on every second night. (4) NOT A BUG, CHECKED: the game rows' clock for Calgary / Edmonton / Vancouver / Winnipeg did not fall back in November - the time-zone file has BC, Alberta and Manitoba on daylight time all year from 2026.

## Limits

The back-to-back cells are small where they are new (58 hockey dogs, 74-84 NBA dogs, 185 NBA spread sides); the
early prices are the paid 8 AM look for 2020-23 and ESPN's open after it - two sources, shown apart; nothing was
replayed on the board; the box scores behind f1 are the 12/1 cache (two weeks short - a rate, not a count that
matters). The "2 PM Monday" start is what ESPN's schedule row says for the Sabres at the Senators; the fix reads the
row's own clock and does nothing when a row has none.
