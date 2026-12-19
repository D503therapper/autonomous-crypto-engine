# 12/19 daily studies

The owner's daily routine - the board check, yesterday's picks, the lead tracker and the day's NEW reads - run under
the standing bar (a new weight only if it survives counted against EVERYTHING read today, plus both halves and the
five checks).

**In one line:** **NO NEW WEIGHT. THREE BUGS FIXED AT THE ROOT (none of them a pick). FOUR TRACKER TAGS. THE RUST
WEIGHT REACHED ITS JUDGE AND STAYS.** The board is seven plays, every one inside its sizing and price rule; the first
two hoops slot dogs under the 12/17 sizes posted at 1u, as built. The check found (1) a play that went up 41 minutes
after an injury hold "cleared" on two quick reads of a quiet feed - the Lightning -148 ½u, whose #1 goalie and two
skaters were back on the report 76 minutes later; (2) the page silently cutting every "📅 Last outing: we won · they
lost" line for a month; (3) a short card that had one more real fact in the files. Yesterday went **0-3, -4.5u** - three
fair bets, the close beaten on two of three, no bad input. **No posted pick, price or size changed. No standing rule
changed.**

Tests (four, in `sports_test.py`):
`test_daily_1219_board_check_a_last_game_line_said_in_words_is_never_cut_by_the_page`,
`test_daily_1219_the_two_clean_reads_of_an_injury_hold_must_be_90_minutes_apart`,
`test_daily_1219_board_check_the_refill_says_our_last_division_i_win_when_the_last_game_was_a_tune_up`,
`test_daily_1219_the_first_half_moneylines_lean_and_the_stack_against_a_dog_are_leads_and_move_nothing`.

## 1. The board check (12/19)

109 games on the Pacific day; `slate_check.json`: 109 games / 101 looked at / no problems. `board.py` ->
`board_out.txt`; `shown.py` -> `shown_out.txt` (each card as the page shows it, after today's fix); `team_games.py` ->
`team_games_out.txt` (every posted team's games - the card numbers checked by hand); `card_rebuild.py` ->
`card_rebuild_out.txt` (the Lindenwood card written again); `cut_why.py` -> `cut_why_out.txt`.

**What posted (six at 16:00 UTC, one at 16:41) - two changes from the 13:38 preview:**

| pick | size | check |
|---|---|---|
| Stars -142 at the Jets - a hockey favorite value play (the weighed read 58.0% against a no-vig 56.3%; "no thin-edge Lock" said in the log, as the 10/28 rule wants) | ½u | inside -150; Action Network -142, the same number. Tyler Myers and Radek Faksa on the report at the post, neither a top ice-time man, a top scorer or the #1 goalie - the 12/15 weighed hold, as built; Tyler Seguin added at 18:01 (the card's 🔄 line says so) |
| ⭐ Coastal +102 at Troy - the college hoops dog slot, a read of 4 (the glass; Troy's top scorer Donovan Oday, 18.6 a game, sat their last game; the favorite lost its last) | **1u** | the 12/17 size (`ncaab_slot_2u_read("2026-12-19")` = 99 - no read earns 2u; the pick carries the stamp `two_at: 99`). The ⭐ is right: the two 1u plays are the board's biggest; Lindenwood's weighed read sits 3+ points under its price (the engine's own read fights it - never the ⭐), Coastal's read 51.3% beats the 49.5% its price needs; a hoops slot ⭐ carries its own size (12/1) - 1u. Action Network +104 |
| Lindenwood +206 at Kansas City - the dog slot, a read of 8 (the efficiency ratings 4, the glass + the favorite lost its last 4) | **1u** | a read of 8 was 2u until 12/17; 1u now, stamped `two_at: 99`. Inside +350. Action Network +200 (ours 6 cents better). The trap / "the weighed read fights it" rules are off for the dog slot since 11/16, as built |
| Southern Miss +3.5 (-116) vs James Madison - the spread stack +0.07 on three weights (across the hot-ATS side, off a tune-up against a team off a real game, the body clock) | ½u | never worse than -127; Action Network +3.5 (-115). The number is +2.5 by 17:57 |
| Xavier +6.5 (-108) at Marquette - the stack +0.05 (across the hot-ATS side, across a team lucky from three) | ½u | Action Network +6.5 (-110) |
| Ohio State +6.5 (-110) vs Kansas, in New York - the stack +0.05 (across the hot-ATS side, across a team lucky from three) | ½u | Action Network +6.5 (-114); +5.5 by 16:51. A neutral floor, read as one (no tune-up or building weight on it) |
| Lightning -148 at the Maple Leafs - a hockey favorite value play, **added 16:41 UTC** | ½u | inside -150; Action Network -145. **See the hold bug below** |

One pick a game, nothing past -150 / +350, no lean, every pick with units, three stack plays (the cap). No Lock ("a thin
edge is never a Lock"), no Dog of the Day, no early play open. The NBA floor posted nothing and said why (three dogs
waiting on a questionable key man, the Bulls at a score of -2.88) - **6-12 at 18 of 20**.

**Maryland (the preview's third stack play) did not post - and that is the cap, not a bug.** The line tape
(`line_history/2026-12.jsonl`, game `ncaab:401916301`): -5.5 from 22:15 UTC 12/18 through 12:59 UTC, **-4.5 (-113) from
14:04 on** - one move, no flipping; the 13:38 preview read the 12:59 row (-5.5 at -107), Action Network's -4.5 (-113)
was the number ESPN showed 26 minutes later. At the post Maryland -4.5 still carried the stack (+0.05 - the tracker
logged it under "🏀 college hoops spread stack") and lost the three-a-night cap to Southern Miss (+0.07) and the two
+0.05 sides ahead of it in the order (the stack, then how many weights, then the spread rank). Posting and grading
read the game file's current number at each run - no stale line.

**Every card number re-checked against the game files - all true** (`team_games_out.txt`): Coastal's three straight
(7-6), the two road wins (59-53 at East Carolina, 90-77 at GA Southern), Troy's 80-62 at Chattanooga, 77 allowed / 71
scored against D1 teams; Lindenwood's last three D1 games (74 scored, 69 allowed), Kansas City's 67-66 loss, the
tune-up named for what it is; Southern Miss' 80+ in three of its last five D1 games, James Madison's 81-79 loss to
Longwood as a 9.5-point favorite and 5 missed covers in 8; Xavier 9-3, 85 a game to Marquette's 79, the two Texas A&M
games; Ohio State's 84 / 74, three 10+ wins and four 80+ nights in five, Kansas' 84-77 loss to UConn; the Stars 20-13
and the Jets 17-19, both 5-1 home beatings, the two Golden Knights games; the Lightning 19-15 and the Maple Leafs 12-24
(6-14 at home), the two Wild games, the four home beatings. (The 12/18 covers fix held: no card sells our covers
against a hot-ATS reason.)

### Bug 1 - ⏳ THE TWO CLEAN READS OF AN INJURY HOLD MUST BE 90 MINUTES APART (a hold kept longer, never a pick)

`sports.HOLD_CLEAN_SPAN_FROM` ("2026-12-20") / `HOLD_CLEAN_SPAN_MIN` (90) / `hold_clean_short`, inside `hold_memory`.

The 12/3 rule: a side held inside the last 72 hours stays held on its FIRST clean read; the second clean read in a row
clears it. Today (`run.log`, `model.json`'s `hold_seen` at each commit):

- 12/17 22:55 UTC: "no units on Lightning: missing 2 players out".
- **12/19 16:00 (the board): the Lightning's read is clean** - kept held, as the rule wants ("a hold needs two clean
  reads in a row"). Eight sides came off the report in that one read (the Lightning, the Capitals, the Canucks, five
  college teams).
- **16:41: the live watcher's grader reads the same feed 41 minutes later - clean again - and the Lightning -148 ½u
  posts.**
- **17:57: "no units on Lightning: missing Yanni Gourde, Emil Lilleberg"; 18:01: the card's own update lines name
  Andrei Vasilevskiy (the #1 goalie) and Gourde as out.** Lilleberg has not been in a Lightning box score since before
  12/8 - he was never back; the feed had simply dropped him for two reads.

Two reads 41 minutes apart by two different jobs are one look at a quiet feed, not two. **From the 12/20 games the
second clean read clears a hold only when it comes 90 minutes or more after the first clean one** (the memory keeps
`clean_at`); sooner = still held, the same men named in the log. A man in a box score since still clears it at once; a
side that really got its men back posts on the first run 90 minutes on. `None` = any second read clears again. Replayed
on today: clean 16:00, 16:41 (41 min - held), 16:53 (53 - held), 17:57 the men are back - **no post**.

**The Lightning play stays as posted (once a play is posted, it stays).** What it is worth, said honestly: the engine's
own hockey study (11/19) says our own goalie is not a leak against the price, and a ½u favorite play is the board's
smallest bet - but it is a play the engine's own hold would have kept off the board.

### Bug 2 - 📅 THE PAGE CUT EVERY "LAST OUTING: WE WON · THEY LOST" LINE (words only)

`sports_dashboard.latest_ok` / `LATEST_WORDS_OK`.

The Coastal card in the file has seven fact lines; the page showed six. The missing one: "📅 Last outing: Coastal got
a 90-77 win over GA Southern · Troy took a 73-70 loss to Louisiana Tech." The page still runs a 9/30 rule for the OLD
format of that line ("📅 Latest: Kings W 4-1 vs Avalanche · ...": keep it only when we won and they lost). The 11/19
sweep put the pool in words; the old rule finds no "W 4-1 vs" token in words, reads that as "not a win" and cuts the
line - on every render, with no log line. **24 true lines for our side on posted cards, 20 of them since 11/22** (the Niagara card
yesterday - the 12/18 README put that cut down to the page's check; it was this). The file counted the line toward the
floor; the page showed a line fewer; on the Coastal card it was the only line that said the favorite lost its last
game - a reason its read carries.

Now `latest_ok` judges only a line in the old format; a line in words goes on to the card check (knocks, repeats,
facts) like any other. Today's Coastal card shows the line again. `LATEST_WORDS_OK = False` = the old cut.

### Bug 3 - 📅 THE LINDENWOOD CARD: SHORT, HONEST, AND ONE FACT SHORT OF WHAT THE FILES HELD

`sports_breakdown_v24.D1_LAST`, `fill_d1last` in `fill_facts`.

Four fact lines against a floor of six; the audit said "the engine holds no more facts for this side". Traced
(`card_rebuild_out.txt`): the matchup pools gave nothing because the schedule guard could not level the two schedules
(Lindenwood has four non-D1 games in thirteen), the 🧭 schedule lines found no soft wins / tough losses that clear
their bars, the best-win line needs a win over a team rated above Kansas City, the head-to-head line was last
season's (cut, as the rule wants). **So the short card is honest - with one miss:** the card said the last game as the
tune-up ("a 104-48 win over Westminster MO (a no-name non-D1 school)") and **Lindenwood's last REAL game - a 67-61 win
over N Illinois as a 6.5-point dog - was in no pool.** The refill now says our last game against a Division I team when
the last game was a tune-up and we WON the D1 game ("📅 Lindenwood's last game against a D1 team was a 67-61 win over N
Illinois."); never a loss; the page's check re-reads the score against the files (a wrong score is cut - tried). The
Lindenwood card would be five lines. No VERSION bump - today's cards stay as they posted.

**Said plainly, no change made:** half of Lindenwood's read of 8 is the glass ("+10.4 a game to their +1.2") and four
of its thirteen games are non-D1 blowouts. The 11/21 study settled that question (the glass dog with 2+ non-D1 games
is no worse than the rest; no D1-only rebuild) - not re-studied. The card's own rebound line reads real games only
(36 a night over the last four D1 games against Kansas City's 27).

## 2. Yesterday's picks (12/18) - 0-3, -4.5u

`yday.py` -> `yday_out.txt`; `yday_box.py` -> `yday_box_out.txt`.

| pick | result | how it was decided | the close | bad input? |
|---|---|---|---|---|
| ⭐ Avalanche +100 2u vs the Hurricanes (the hockey Dog through the best-hockey-dog fallback - score 3.74, the own read 2.9 points over the market; the Hurricanes on the second night) | **LOST 4-3 in overtime** | 0-0 after one, the Avalanche up 2-1 after two, 3-3 after three, the Hurricanes won it in overtime; shots 35-34 Avalanche, **1 for 6 on the power play**, 15 giveaways | closed **+105** - the close was 1.2 points better than ours | none: Scott Wedgewood in net (Blackwood was listed out on the card), Kochetkov for the Hurricanes as the card said; nobody new ruled out |
| 💎 Niagara -142 2u vs Binghamton (the college hoops max play - the weighed read 58.9% against 58.7% needed) | **LOST 91-82 at home** | down 53-50 at the half, 38-32 after it; Binghamton shot 49%, 10 of 19 from three, **17 of 20 at the line to Niagara's 4 of 9**, the glass 36-27 | closed **-177** - we beat the close by 5.2 points (the whole market came to our side) | none; nobody on either report |
| Drake +3.5 (-105) ½u vs Davidson, in Kansas City (the stack +0.05) | **LOST 56-45** | up 25-21 at the half, outscored 35-20 after it; **Drake 2 of 24 from three**, 17 of 59 overall | closed +3.5 (-114) - the same number, better juice | none |

The pick audit: no flags; three closing-line notes. Three fair bets on one night: an overtime loss, a favorite the
market liked 35 cents more than we paid, a 2-for-24 night.

**The Niagara question - is the max play meant to post 2u on an edge of 0.2 points?** Yes, and its own study already
read that band - no new study was needed. The rule (`sports.ncaab_max_play_ok`) asks for the weighed read OVER the
price, not over it by a margin, and the 11/16 hunt's table of the weighed edge (`maxcol_1116/h6_weighed_edge.out`, H46
/ H47) says the thinnest band is as good as any:

| the weighed read's edge over the price | the replay's Locks | every clean 56%+ favorite -150..-101 |
|---|---|---|
| under the price by 3c+ | - | 534-437, **-6.5%** |
| under by 0-1c | - | 43-24, +9.5% |
| **over by 0-1c (Niagara's band)** | **30-11, +25.2%** (the first half +20.1%, the second 11-3) | **40-16, +22.1%** |
| over by 1-2c | 17-9, +11.3% | 21-11, +12.2% |
| over by 2-3c | 18-7, +22.9% | 21-7, +27.9% |
| over by 3c+ | 14-5, +27.9% | 18-6, +30.9% |

The step is at the price itself (under it the favorite loses, over it it wins), not in how far over. Niagara was a
max play by the rule's design. Its record: **1-1** (judge at 25 graded: under 60% won = off).

## 3. The lead tracker

`lt_crossed.py 2026-12-18` -> `lt_crossed_out.txt`; `lt_judges.sh` -> `lt_judges_out.txt`; `lead_tracker.py` ->
`lead_tracker_out.txt`.

**ONE BUILT WEIGHT REACHED ITS JUDGE - THE RUST WEIGHT - AND IT STAYS.** The 11/12 weight (a college hoops home side
off 7+ days against a team in rhythm, -0.03 on the spread rank; the visitor +0.02) carries "judge at 50: the faded
side covering 52%+ = the weight comes off". Read AT its size (`daily_1205/lt_first.py`): **the faded home side's first
50 graded covered 23-27 (46.0%)** - under 52%, so the weight stays; all 51 to date 24-27. The visitor's line at its 50:
29-21 (58.0%). Nothing to change; the stamps keep logging.

Crossed a round mark, read against its rule, nothing to do: "hockey fav weighed UP" 131-69 at 200 (+2.4%, no judge
attached), "college hoops small fav, 42%+ of its shots threes (fade)" 78-74, -6.1% at 152 (a lead past its 50 - never
made a weight), "college hoops short dog the efficiency read is 3+ over" 69-81 at 150 (its first 100 were 42-58,
-5.8% - a dead lead), "hockey dog score 0-6" 47-54, +8.2% at 101 (no judge), the hot-ATS side's cover record 24-24 at 48 (judge at 100), "NBA home dog on a 12+ game slate" 8-23 at 31,
the paint fade 7-18 at 25 and the NBA top-minutes-man-sat dog 8-17 at 25 (both judged at 60).

**The NBA floor: 6-12 at 18 of 20** - no floor play again today. The college max play 1-1 (judge at 25). The spread
stack **19-13** (judge at 100).

## 4. The day's reads

**Why four and not ten:** the conventional well is dry (the 12/11-12/18 lists stand). Checked against
SPORTS_FINDINGS.md before running and dropped as answered: the favorite's last loss by how badly (12/5 S8), mid-day
adds against the 8 AM board (the weekly reviews), the glass with the tune-ups in (11/21), the trap / fighting dogs in
the slot (11/15), the second look (12/18), common opponents, close-game luck, the third period, special teams, big
nights, division games, the first loss / the unbeaten start, the interim coach, home-and-homes. What was left: **the
two re-reads earlier studies dated for today**, and two questions today's board asked.

About 125 cells read - the family bar is about |z| 3.5.

| # | read | verdict | numbers |
|---|---|---|---|
| **S1** | **THE FIRST-HALF MONEYLINE'S LEAN, ON A PRICE A BETTOR COULD GET** (11/28: "real, not bettable at 8 AM - read the tape 12/19") `s1_h1_ml.py` | **the price IS up at 8 AM; the split reads the same way and proves nothing yet - TWO TRACKER TAGS** | below |
| S2 | **THE 1ST-HALF TOTAL A POINT HIGH FOR THE FULL TOTAL** (12/13 S4: "read again at 300 such games") `s1_h1_ml.py` | **a count - 135 of 300; a market we don't post** | college hoops the 1H under 84-51 (62.2%), z +2.8; the 11 games since 12/13 went 9-2; a point LOW the over 95-94; the NBA under 26-17. Read again at 300 |
| S3 | **DOES A SHORT CARD LOSE MORE?** (the Lindenwood card: "little going for it but the price") `s3_short_cards.py` - a live count, the cards are not replayable | **no** | graded unit plays 11/22 -> 12/18 with a stored card: 5 fact lines or fewer **10-7 where the prices expected 7.7** (+4.6u); 6 or more 42-37 against 38.3 (-2.9u). A short card is a card problem, not a pick problem |
| **S4** | **THE COLLEGE HOOPS DOG BY ITS OWN SPREAD SIDE'S STACK** (both of today's slot dogs carry one: +0.04 and +0.05) `s4_slot_dog_by_stack.py` - the 12/17 dog rows | **the stack AGAINST the dog is a real-looking fade that fails the halves - TWO TRACKER TAGS, no weight** | below |

### S1 - the first-half moneyline's lean (the 11/28 read, on the hourly log)

11/28: take the book's first-half moneyline and its full-game moneyline on the same game, no-vig both, in log-odds; the
first half runs at 0.678 x the full game; what is left is the LEAN. The college dog +100..+350 the first half likes
MORE (the top two fifths of the lean inside its price bin and floor) **-1.7% on 5,403; the rest -11.1% on 6,904** (both
halves, a price-matched placebo 0 of 2,000 each way). It could not be a weight: ESPN's game file only shows the
first-half price near the tip. The note said: read the tape on 12/19.

The better tape is the hourly pre-tip log (`data/sports/h1_lines.jsonl.gz` - Action Network's consensus, every college
hoops and NBA game by the hour since 11/3; it has carried the 1H moneyline all along). 1,485 finished college games.

**(a) When the price is up:**

| the logged row | college hoops games with a first-half moneyline on it |
|---|---|
| at the 8 AM PT board | **1,167 of 1,341 (87%)** |
| 6 hours before the tip | 1,057 of 1,353 (78%) |
| 3 hours before | 1,262 of 1,393 (91%) |
| 35 minutes before | 1,328 of 1,439 (92%) |

(The NBA: every game, every hour.) **The 11/28 objection is gone - the board can read it at 8 AM.**

**(b) The split on this season's dogs, the lean and the price off the SAME logged row, the 11/28 slope and cut
table unchanged (blind):**

| the row | the first half likes it MORE | the rest |
|---|---|---|
| the 8 AM board row | 50 of 138 against 46.6 expected, **+4.2%** | 155 of 406 against 147.8, **-1.0%** |
| the last row 3+ hours before the tip | 60 of 157 against 53.3, **+9.0%** | 157 of 432 against 157.1, **-5.6%** |
| the last row 35+ minutes before | 63 of 174 against 59.2, **+3.3%** | 160 of 439 against 159.4, **-4.3%** |

The same direction in all three looks, a gap of 5 to 15 points - and none of it past z 1.2; a price-matched set does as
well 328 to 703 times in 2,000; the halves of the log wobble (the board row's "more" cell: +0.2% / +6.9%). With a slope
re-fit on this log (0.749) the gap is the same size. This season's dogs as a whole are at their price (-1.5% on 618),
so there is less to split. **Not a weight - six weeks cannot carry it and the 11/28 cut was drawn after the fact.** But
the read is now a number the board has at 8 AM, so it goes on the tracker at the board's own hour:

- `sports_h1_lean.py` (new): `lean` / `likes` (the 11/28 slope and cut table) and `latest` (each game's newest pre-tip
  row off the log, nothing older than 3 hours against the log's newest row - a quiet source says nothing).
- `sports.mark_h1_lean` stamps `h1_likes` on a college hoops moneyline dog +100..+350 from the 12/20 games
  (`H1_LEAN_LEADS_FROM`); **nothing reads it.**
- `sports_leads.daily_1219_tags`: "college hoops dog the first-half moneyline likes more than its price, the 8 AM look
  (lead)" and "... likes less ... (the lead's control)". **Judge at 100 graded on the "more" line: 8+ points of ROI
  over the control = the five checks for a +1 on the college dog read (the slot's own rows first); level or under =
  dead.**

### S4 - the dog whose own spread stack is against it

The ½u spread play's stack is the sum of the built spread weights on a side (and the fades on the side across). Every
moneyline candidate carries its own side's stack; nobody had put a DOG's stack beside its dog read. The 12/17 dog rows
(the board today's code builds, 2023-10 -> 12/16/2026, the close): 4,954 college dogs +100..+350 with a dog read, both
teams 4+ games.

| the dog's own spread stack | every dog | a dog read of 4+ | the slot as live |
|---|---|---|---|
| +0.03 or more | 417 of 1,147 against 398.9, +0.2% | 12-9, +50.1% | 14-11, +50.6% |
| +0.01..+0.02 | 419 of 1,138 against 404.0, -1.2% | 31-22, +43.1% | 35-25, +42.1% |
| zero | 146 of 395 against 137.0, -0.5% | 7-4 | 6-6 |
| **-0.02 or worse** | **674 of 2,119 against 748.2 (z -3.4), -14.2%** | **3-18, -67.8%** | **10-25, -36.1%** |
| every one | 1,722 of 4,954 against 1,744.5, -6.0% | 56-53, +25.7% | 69-69, +20.9% |

The fade side is the day's biggest cell - a price-matched set as bad 0 of 2,000 - **and it fails the halves: to
6/30/25 -20.6%, 7/1/25 -> 10/12/26 -4.1% (the base is -3.8%), this season -5.3%.** The slot's own cell is 6-21 in the
first stretch and 2-2 / 2-2 after it. Twenty-one read-4+ dogs cannot move a rule, and the stack's weights were built
with the first stretch seen. **No weight.** Two tags off stamps the board already carries (never read by it):

- "college hoops dog whose own spread stack is -0.02 or worse (fade) (lead)" - judge at 150 graded: -12% or worse =
  the five checks for a -1 on the college dog read.
- "college hoops dog at a read of 4+ whose own spread stack is -0.02 or worse (fade) (lead)" - judge at 20 graded:
  under 30% won = the five checks for keeping such a dog out of the slot's 1u; 40%+ = dead.

Today's two slot dogs sit on the other side of it (+0.04, +0.05).

## 5. What was wired

| what | where | from |
|---|---|---|
| the two clean reads of an injury hold 90 minutes apart | `sports.HOLD_CLEAN_SPAN_FROM` / `HOLD_CLEAN_SPAN_MIN` / `hold_clean_short` / `hold_memory` | the 12/20 games |
| the page keeps a last-game line said in words | `sports_dashboard.latest_ok` / `LATEST_WORDS_OK` | now (every render) |
| the refill says our last Division I win after a tune-up | `sports_breakdown_v24.D1_LAST` / `fill_facts` (`fill_d1last`) | cards written from now (no VERSION bump) |
| the first-half moneyline's lean - two tracker tags | `sports_h1_lean.py`, `sports.mark_h1_lean` / `H1_LEAN_LEADS_FROM`, `sports_leads.daily_1219_tags` | the 12/20 games |
| the stack against a dog - two tracker tags | `sports_leads.STACK_AGAINST_DOG_TAG` / `STACK_AGAINST_READ_DOG_TAG` | the 12/20 games |

No weight, no size, no gate, no posted pick. `SPORTS_FINDINGS.md` ("12/19 - DAILY STUDIES" + the 12/18 line under
"Yesterday's picks") and `STATUS.md` are updated.

## 6. For the owner

- **Nothing new to decide today.** The two size questions wait for Monday's review (the stack play at 1u on 3+
  weights; the fallback hockey Dog at ½u) - not re-studied.
- **One thing to know:** the Lightning -148 ½u went up on a feed that had dropped three of their men for two reads; the
  hold is tighter from tomorrow. The play stays - once posted, it stays.
- Still open from before: the altitude over's size, the 🔍 hoops gap play, the suspension hold's off switch, the NBA
  second-night hold, the college football spread play, the audit's eight options, the 12/17 dog options, the Odds API
  key (still 401).

## 7. The CLAUDE.md bullet (NOT added - paste it above "ONLY PRODUCTIVE STUDIES")

- ⏳ THE TWO CLEAN READS OF A HOLD ARE 90 MINUTES APART, AND 📅 THE PAGE NEVER CUTS A TRUE LINE IT CAN'T PARSE (12/19 daily studies - no new weight; results/studies/daily_1219/README.md; tests test_daily_1219_* (four)): (1) ⏳ THE HOLD (the board check; test test_daily_1219_the_two_clean_reads_of_an_injury_hold_must_be_90_minutes_apart): the Lightning -148 ½u posted at 16:41 UTC - held 12/17, clean at the 16:00 board (kept one read, the 12/3 rule), clean again 41 minutes later on the live watcher's grader - and at 17:57 the feed listed Gourde, Lilleberg (not in a box score since before 12/8) and the #1 goalie Vasilevskiy. Two reads 41 minutes apart by two jobs are one look at a quiet feed. FROM THE 12/20 GAMES the second clean read clears a hold only 90+ minutes after the first clean one (sports.HOLD_CLEAN_SPAN_FROM / HOLD_CLEAN_SPAN_MIN / hold_clean_short; the memory keeps clean_at; None = off); a man in a box score since still clears it at once. A hold kept longer, never a pick changed - the Lightning play stays. (2) 📅 A LAST-GAME LINE SAID IN WORDS STAYS ON THE PAGE (test test_daily_1219_board_check_a_last_game_line_said_in_words_is_never_cut_by_the_page): the page's 9/30 rule for the old "📅 Latest: X W 4-1 vs Y" line read any 📅 line with a colon, found no "W n-n vs" token in the 11/19 wording and cut it on every render with no log line - 24 true "we won · they lost" lines on posted cards, 20 since 11/22 (the Coastal card's only line that said the favorite lost its last). sports_dashboard.latest_ok judges only the old format (LATEST_WORDS_OK); A PAGE RULE THAT CAN'T PARSE A LINE LEAVES IT TO THE CARD CHECK - it never cuts on a miss. (3) 📅 OUR LAST REAL GAME AFTER A TUNE-UP (test test_daily_1219_board_check_the_refill_says_our_last_division_i_win_when_the_last_game_was_a_tune_up): a college hoops card under its floor whose last game was a non-D1 tune-up says our last game against a Division I team when we WON it (sports_breakdown_v24.D1_LAST - the Lindenwood +206 card, 4 lines: the 67-61 win over N Illinois was in no pool); never a loss, the page re-reads the score. (4) THE TRACKER: the 11/12 rust weight reached its judge - the faded home side's first 50 covered 23-27 (46%), under the 52% that takes it off - IT STAYS. (5) FOUR TRACKER LEADS from the 12/20 games, never read by the board (sports.H1_LEAN_LEADS_FROM / mark_h1_lean, sports_h1_lean, sports_leads.daily_1219_tags; test test_daily_1219_the_first_half_moneylines_lean_and_the_stack_against_a_dog_are_leads_and_move_nothing): the college hoops dog the book's first-half moneyline likes more than its full-game price says, at the 8 AM look, and its control (the 11/28 read's dated re-read: the price is up at the board on 87% of college games on the hourly log; this season 50 of 138 against 46.6 / 155 of 406 against 147.8 - judge at 100 on the "more" line, 8+ points of ROI over the control = the five checks for a +1 on the college dog read); the college hoops dog whose own spread stack is -0.02 or worse (674 of 2,119 against 748.2, the first half of the rows alone - judge at 150) and that dog at a read of 4+ (3 of 21 against 8.7 - judge at 20). (6) THE COLLEGE MAX PLAY POSTS ON A THIN EDGE BY DESIGN (the 12/18 Niagara -142 2u, the weighed read 0.2 points over its price, lost 91-82 after closing -177): the 11/16 hunt's own table - the weighed read over the price by 0-1 cent 30-11, +25.2% (40-16 on every clean 56%+ favorite), under it by 3c+ -6.5% on 971 - the step is at the price, not past it; not re-studied. (7) A SHORT CARD DOES NOT LOSE MORE (live, 11/22 -> 12/18: 5 fact lines or fewer 10-7 where the prices expected 7.7) - a card problem, never a reason to hold a pick. (8) The 1st-half total a point high: the 1H under 84-51 at 135 of the 300 it is read again at - a market we don't post.
