# 12/27 - THE BREAKDOWN TRUTH SWEEP

The owner, 12/27, after two card bugs in one afternoon: "Need to fix all the fucking breakdowns and get the correct
information. This is bullshit." (Before it: "My buddy says that Mike Evans is out. The engine says he's in. This is a
bug that we need to fix that makes us look like clowns." and "the Blazers played yesterday too ... That ain't no edge."
- both already fixed on main: the inactives list speaks only once filed, the day-game back-to-back.)

This is the read of EVERY card since 12/1 against what happened, the root cause of every wrong word, and the fix for
each cause. Facts on the cards only: no pick, price or size logic moved; no posted pick was touched.

## What was read (no request went out)

96 board cards (59 college hoops, 18 hockey, 9 NFL, 8 NBA, 2 college football) and 22 early plays, 12/1-12/27.

| script | what it reads | output |
|---|---|---|
| `who.py` | every man a card named out / questionable / active / in net, at the post and in every update line, against the box score, the starters and the game-day word the leg kept | `who.out` |
| `results/studies/accuracy_1123/measure.py --since 2026-12-01 --list` | the 11/23 audit's own count, on December | `measure_1201.out` |
| `rest.py` | every "played last night" / back-to-back / rest line against the clock in the game files | `rest.out` |
| `python tools/card_audit.py --since 2026-12-01` (and `--raw`) | every number on every card re-derived as of its own game (records, streaks, last scores, points a game, the trip, the last meeting, the box-score stats) | `card_audit_1201.out` |
| `live.py` | today's three live cards as the page shows them, before and after one pass of the fixed watch (a dry run on a copy) | `live.out` |

## The count

**Numbers: clean.** 904 lines as the page shows them (884 as written) - records, streaks, last scores, scoring, the
trip, the meeting, every box-score stat: 0 false on a card anyone could bet off. One graded review carries a score the
feed corrected after the grade (Youngstown St "won 69-59", the file says 69-57; 2 of the 294 graded score lines ever -
the other is the Canadiens of 10/14; neither grade moves).

**Rest words: 9 cards, 1 wrong** - the Trail Blazers "Pistons played last night" with the Blazers 30 hours back (fixed
today, the day-game back-to-back). The other eight are right by the clock.

**The 🪑 "their top scorer sat their last game" reason: 14 of 14 true** against the box score of that last D1 game.

**Who plays is where the cards were wrong.** Every wrong word, by root cause:

| # | root cause | wrong words | the cards | did the card ever fix it |
|---|---|---|---|---|
| 1 | **A source read as stronger than it is** - ESPN's feed alone had a man on the OTHER team "out" (NFL) | 6 men of 19 (ours: 13 of 13 sat) | Seahawks 12/7 (Bradford, Price), Ravens 12/20 (Martin, Wiggins), Seahawks 12/25 (Jobe, Charbonnet) - a body line, a line under the pick, three headers, five named reasons | yes - the inactives list, about 85 minutes before kickoff, after 8+ hours wrong |
| 2 | **A source read too early** - the game-day list read before it was filed | 7 men said "active" who were inactive | 49ers and Titans 12/27 (Mike Evans, Puni, Anudike-Uzomah, Franklin-Myers, Tate, Chinn, Mayer) | yes, after the owner's buddy caught it (fixed on main today) |
| 3 | **A word that stuck - a man on no watch list**: the men a card ADDED after posting ("X is out for the Magic too") were never re-read | 1 (Franz Wagner 12/12 - he played) | Magic 12/12 | never |
| 4 | **A word that stuck - the report dropped him and nothing looked again**: "off the injury report now" was final | 2 (LT Overton, T.J. Bass 12/7 - neither was on the game-day list, both sat) | Cowboys 12/7 | never |
| 5 | **A matcher that can't see the man** - the game-day list names a man "Walker"; the full name came only off box-score files, where a lineman never is | 2 questionable linemen never settled (Rasheed Walker, Monroe Freeling 12/6) | Panthers 12/6 | never |
| 6 | **A true line that went stale** - the 🪑 man played that night and the card kept selling his absence | 4 of 14 | Colorado 12/1, NC A&T and Southern Miss 12/5, Charleston 12/14 | never |
| 7 | **The watch stopped at the start** - once a game was on, a card with no questionable man was only re-read by the hourly run | (how #3 survived; a man listed out who plays waited up to an hour) | - | - |
| 8 | **Two jobs, one file** - the hourly run and the live watcher both write the board; the merge kept one copy whole, so older words could overwrite newer ones for a run | not countable from the files (the early plays had this exact bug on 11/19) | - | - |
| 9 | **Two word systems that never talk** - the ⚠️ INJURY ALERT and the 🔄 update line | 1 alert never settled (Mackenzie Blackwood "day-to-day", 12/3 - he did not dress) | Red Wings 12/3 | never |
| 10 | **A grade's score the feed corrected later** (not a who-plays word) | 1 in December; 2 of the 294 graded score lines ever | Youngstown St 12/5 (Canadiens 10/14) | never |
| - | no source to settle him (college, a defender with no stat line) | 1 questionable never settled (Anthony Smith, Minnesota 12/26) | Minnesota 12/26 | still no source - he stays on the ❓ line, said so |

Handled right, for the record: 2 men listed out who played and the card said so before the start (Stephen Curry
12/7, Isaiah Nixon 12/26), 3 goalies the morning projection had wrong (the card never showed their numbers and named
the real starter before the puck dropped), every quarterback (5 of 5), every "in the lineup" star (5 of 5), 24 of 25
"is out too" lines, 13 of 13 goalie updates, the one early-play alert (Toledo's QB - he sat).

**In one line: 24 wrong who-plays words on 13 cards in 27 days; 11 of them were never corrected on the card. Zero wrong
numbers on a live card (one graded score line the feed corrected later).**

## What was fixed (each with a regression test - `test_truth_1227_*`, seven)

| root cause | the fix | where |
|---|---|---|
| 3 | the men a card added are watched like every other man it has out; their side is kept on the leg | `sports.fresh_card_facts`, `added_sides`, `leg["added_side"]` |
| 4 | a man the report dropped is still looked up on game day; "off the injury report now" is replaced by what the list shows | `sports.fresh_card_facts` (the watch's `off` men; `todo` no longer skips a stale name) |
| 4, 5 | THE WHOLE LIST: on a real, filed game-day list a bare last name is the card's man when it is the only entry with that name (two men = no word, never a guess); a man NO entry could be is "not dressed" - said as "is not on the game-day roster for the Cowboys - he's out." Never on a side we don't know is his; an answer that isn't an inactives list still says nothing | `sports_gameday.word` / `ROSTER_WHOLE` / `NOT_DRESSED` |
| 2 (the rest of it) | a man the list confirmed OUT after a wrong "active" is no "stale" name any more - the card's own lines about him stand again | `sports.fresh_card_facts` |
| 6 | once the box score shows the 🪑 man, "🔄 Update: Cam McDaniels is playing for UTEP tonight." and the 🪑 line comes off | `sports.fresh_card_facts` (the watch's `sat` man) |
| 7 | after the start the live watcher keeps re-reading a card for 75 minutes while a man it has out has no game-day word | `sports_live.out_unsettled` / `GAMEDAY_OUT_MIN` / `card_news_due` |
| 8 | the merge takes an ungraded leg's card-news fields from the copy re-read LAST (every pass stamps `leg["facts_at"]`); the pick, price, units and a graded leg are never touched | `tools/merge_json._newest_card_news` |
| 9 | the game-day word retires an older ⚠️ alert about the same man - in the file and on the page | `sports.fresh_card_facts`, `sports_dashboard.alerts_shown` |
| 1 | the read stopped leaning on such a man on 12/27 (the profit overhaul); the CARD stops too - no body line and no line under the pick says he is gone, and he weighs nothing in "they are the more short-handed side", until the game-day list confirms him. The 🚑 header still lists him (that is what the report says) | `sports_card_check.unsure_arg` / `unsure_out` / `Q_UNSURE` / `UNSURE_ARG` |
| 10 | a graded moneyline leg takes the file's final when the same team still won (the grade never moves; a correction that flips the winner is left alone and said loud) | `sports.sync_final_scores` (inside `grade`) |

## What catches it from now on (every hour, and every page build)

`sports_verify.wrong_words` - run by the card audit on every live card, **before AND during the game** (the old audit
stopped at the start and never read the header's who's-out lists): every who-plays word the card shows - its out
lists, the men it added, each 🔄 line, each ⚠️ alert - against the newest source the engine holds (the game-day word
first, then this run's injury report). Each of these is a PROBLEM on the hourly bug check
(`double check: WRONG WORD ON A LIVE CARD - <team> card: <man>: ...`) and a `CARD AUDIT:` line in the run log:

* the card says out / inactive - the game-day read has him active / playing (and the reverse: the Mike Evans card);
* the card says "off the injury report" - the report still lists him;
* the card says active - the report has him out, with no game-day word yet;
* two different words on one man (an alert and an update line);
* THE WATCH IS BEHIND: a card with men on it, inside 3 hours of its game or with the game on, whose injury words were
  last re-read more than 130 minutes ago (`leg["facts_at"]`).

Run on today's three live cards (`live.out`): nothing wrong; one pass of the fixed watch puts Mike Evans, Puni,
Anudike-Uzomah and the four Titans / Raiders men back as plain OUT (they were still "stale" names from the early
"active" read).

## Switches

`sports.TRUTH_1227` (the watch, the alert, the score re-read, the watcher's 75 minutes), `sports_gameday.ROSTER_WHOLE`
(the whole list), `sports_card_check.UNSURE_ARG` (the unsure "out" as a card argument), `sports_verify.TRUTH` (the
hourly who-plays check). Each False = as before.

## Not verified live / still open

* **No ESPN request could be made from the session** (the host is not allowed here), so the game-day list's real
  short names were not re-read: the whole-list read is written to the shape recorded on 11/26 ("Walker III",
  "T. Smith", `didNotPlay`) and tested on fixtures. The first NFL game-day pass is the check - there are no NFL CARDS
  from 12/28 (the core board), so it will first run when a football card is up again; the NBA / hockey / college box
  score paths (Wagner, the 🪑 man) run tonight.
* The live cards are corrected by the next engine pass (the hourly run or the live watcher), not by this commit -
  picks.json and the page are not in it.
* Still no source: a college defender's game-day status (Anthony Smith); the pros' statuses before game day are still
  ESPN's feed alone (said every hour on the double-check line).
* Not re-derived on a card, as before: the trip's miles, the weather line, a quoted headline, puck luck.

## The CLAUDE.md bullet (written out here - NOT added to CLAUDE.md)

- **🧾 THE CARD'S WHO-PLAYS WORD IS THE NEWEST SOURCE'S WORD - EVERY MAN, UNTIL THE GAME ENDS (the owner, 12/27: "Need to fix all the fucking breakdowns and get the correct information"; "My buddy says that Mike Evans is out. The engine says he's in. This is a bug ... that makes us look like clowns"; results/studies/truth_1227/README.md - the 96 cards of 12/1-12/27: 0 wrong numbers, 24 wrong who-plays words on 13 cards, 11 never corrected; tests test_truth_1227_* (seven)).** The rules, facts only - never a pick, a price or a size: (1) EVERY MAN A CARD HAS OUT IS WATCHED - the ones it posted with, the ones it added after ("X is out too" - Franz Wagner played 12/12 and the card never said so), a man the report dropped ("off the injury report" is never the last word - LT Overton and T.J. Bass, 12/7, were not dressed) and their top scorer the 🪑 line says sat the last game (4 of 14 played that night) - sports.fresh_card_facts / added_sides, switch TRUTH_1227. (2) THE WHOLE GAME-DAY LIST: on a real, filed NFL list a bare last name is the card's man when it is the only entry with that name (two men = no word), and a man no entry could be is "not on the game-day roster - he's out"; never on a side we don't know is his (sports_gameday.word / ROSTER_WHOLE / NOT_DRESSED). (3) AFTER THE START the live watcher re-reads a card for 75 minutes while a man it has out has no game-day word (sports_live.out_unsettled / GAMEDAY_OUT_MIN). (4) ONE WORD A MAN: the game-day word retires an older ⚠️ alert about him (sports_dashboard.alerts_shown), and a merge between two jobs keeps the words re-read LAST (leg["facts_at"], tools/merge_json._newest_card_news). (5) AN UNSURE "OUT" ACROSS IS NO CARD ARGUMENT (NFL - the feed's lone word: theirs played 6 of 19, ours sat 13 of 13): no body line and no line under the pick says he is gone until the game-day list confirms him; the 🚑 header still lists him (sports_card_check.unsure_arg / UNSURE_ARG, leg["opp_out_soft"]). (6) A GRADED CARD'S SCORE FOLLOWS A FINAL THE FEED CORRECTED when the same team still won - the grade never moves (sports.sync_final_scores). (7) THE STANDING CHECK: every hour, before and DURING the game, every who-plays word on a live card against the newest source - a word the game-day read or the report contradicts, two words on one man, or a card whose words were not re-read for 130 minutes inside 3 hours of its game = "double check: WRONG WORD ON A LIVE CARD", the card and the man named (sports_verify.wrong_words -> card_audit.json "double_check" -> tools/health.py). A new who-plays bug = a root cause on this list + a rule there, never a one-line patch.
