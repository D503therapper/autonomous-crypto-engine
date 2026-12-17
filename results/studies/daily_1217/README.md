# 12/17 daily studies

The owner's daily routine - the board check, yesterday's picks, the lead tracker and the day's NEW reads - run under
the standing bar (a new weight only if it survives counted against EVERYTHING read today, plus both halves and the
five checks).

**In one line:** **NO NEW WEIGHT. TWO TRACKER LEADS. ONE CARD BUG FIXED AT THE ROOT (words only), ONE FALSE AUDIT FLAG
FIXED, AND THE ½u SPREAD STACK PLAY REPLAYED ON TODAY'S CODE FOR THE FIRST TIME ON THIS MACHINE** - the rig four open
questions were waiting on. The Oklahoma -26.5 card said "3 times this year Jackson St got blown out on the road" -
Jackson St lost by 20+ on the road SEVEN times; the line now says what it counts. The board's one play is inside every
rule. Yesterday went **2-3, -1.64u** with the close beaten on 3 of 5 (level on the other two) - no bad input. The stack
play holds on the replay (**784-595, 56.9%, +8.6%; the clean half 57.0%**) and the replay answers: the weak building
does NOT go in the stack, the star's 2nd game back does NOT go in yet (a live judge now), the top-scorer term and the
glass STAY in it, and the size of the number does not matter (laying 20+ like tonight's: 13-5). **One thing for the
Monday sizing review / the owner: a stack play with 3+ weights agreeing covered 63.9% against 55.9% for two.**
**No posted pick, price or size changed. No standing rule changed.**

Tests (three, in `sports_test.py`):
`test_daily_1217_board_check_a_blowout_count_the_rating_filter_cut_says_what_it_counts`,
`test_daily_1217_the_day_audit_never_calls_the_college_max_play_a_thin_edge`,
`test_daily_1217_the_star_back_side_is_a_spread_lead_and_the_stack_does_not_read_it`.

## 1. The board check (12/17)

30 games on the Pacific day; `slate_check.json`: 30 games / 23 looked at / no problems. `board.py` -> `board_out.txt`;
`shown.py` -> `shown_out.txt` (the card as the page shows it, after today's fix); `card_rebuild.py` ->
`card_rebuild_out.txt`.

**What posted at 16:00 UTC - and nothing else through 18:11 UTC (the last look):**

| pick | size | check |
|---|---|---|
| Oklahoma -26.5 (-108) vs Jackson St - the college hoops spread stack at +0.05 on two weights (across the hot-ATS side: Jackson St have beaten their spreads by 6.3 more a game; the glass: +0.6 a game to their -14.2) | ½u | the preview had -26.5 (-115) with a second look at -27.5; at the post the number was the same and the juice 7 cents better, and Action Network agreed (-26.5, -106) - no flag. Never worse than -127; ours out D. Brennan (F), nobody listed for Jackson St; pick check all pass (one reason taken off before the post: "the stronger team" on a 48% cover read). Its record 18-12 going in (judge at 100) |

No Lock, no Dog, no ⭐ (a ½u spread play never carries it). One pick a game, nothing past -150 / +350, no lean.

**Why nothing else, and it is the rules working:**
- **The Thursday NFL game (49ers -620 at the Chargers +460)** has no pick: the favorite is past -150 and the dog past
  +350, and with leans gone a night game gets a pick only when it is a unit play. The run log's "RULE CHECK:
  Monday/Thursday NFL game has no pick yet" is the old notice - nothing to post.
- **The NBA floor: no play** - Pacers +113 waiting on Tyrese Haliburton (questionable, a key man), Mavericks +270
  waiting on Kyrie Irving, Hawks +149 at a dog score of -0.86 (the floor needs 0). **The floor stays 6-12 at 18
  of 20.**
- **The hockey hold (12/15) is still behaving:** "units stay on Penguins / Red Wings / Stars" (none of the missing a
  top ice-time man, a top scorer or the #1 goalie) beside "no units on Bruins (Pastrnak, Lindholm ...), Capitals,
  Devils, Lightning"; the Kraken's hold kept one more read ("on the report last read, off it this one - a hold needs
  two clean reads in a row") - the 12/3 rule doing its job.
- **🐶 Today's Fable size change (dogs_1217) - checked through the code, its first board is tomorrow:**
  `sports.ncaab_slot_2u_read("2026-12-18")` is 99 (no read earns 2u) against 5 for today; a slot dog at a read of 7 and
  a 🔍 gap play at a read of 7 dated 12/18 both come out **1u** through `units_for` (2u dated 12/17), with or without
  the ⭐; the stamp (`ncaab_play.two_at`) goes on at the post, so nothing posted moves. No hoops dog posted today to
  see it on.
- **The bowl note (12/16):** the feed is alive - `news.json` holds three bowl headlines (Clemson's Ashton Hampton to
  the draft, Purdue's Fame Ijeboi and Georgia Tech's Alberto Mendoza to the portal). No bowl pick is on today's board,
  so no "bowl_news" note has printed yet.
- Known and unchanged: the tennis Odds API key still answers 401 (Bovada covers) - only the owner's key fixes it.

### The fix - 🥊 A BLOWOUT COUNT SAYS WHAT IT COUNTS (words only)

`sports_breakdown_v24.ROUT_SAYS`; `sports_card_check.rout_count` / `ROUT_CHECK` / `Q_ROUT` / `Q_ROUT_BAD`; breakdown
VERSION 99.

The card: "🥊 3 times this year Jackson St got blown out on the road, the last two 83-57 by Memphis and 86-66 by
Tulsa." Jackson St are 2-8, every game on the road, and lost by 20+ **seven** times (Texas Tech 76-42, Mississippi St
98-57, Baylor 104-55, Oklahoma St 93-58, Memphis 83-57, Texas 83-41, Tulsa 86-66). The pool leaves out the beatings
by teams rated above Oklahoma (the Oakland rule - four of the seven) and then said the three left as the plain count.

- **The pool:** when the rating filter cut a game from the count, the line says so - "🥊 Forget the teams rated above
  Oklahoma - Jackson St still got blown out on the road 3 times this year, the last two 83-57 by Memphis and 86-66 by
  Tulsa." (two wordings). When nothing was cut the plain count IS the count and the old words stand. The dash keeps
  our name out of the clause with the beating in it, so the page's knock check never reads it as ours.
- **The page's check (every render, the line under the pick too):** a "got run / got blown out {in their own building
  | on the road} N times this year" line is counted against the game files. N UNDER the files' count on a line that
  does not say what it counts = the filtered count said bare - in college it is rewritten the same way (the card up
  now is fixed on the next render, `shown_out.txt`); N OVER the files' count = the line goes; a line that says what
  it counts stands while N is no more than the files hold; no games of theirs on file / a team we don't fully see =
  no call. The pick never changes.
- **Checked, the only one:** every use of the rating filter in the pools (`_tougher` / `_fair_games` /
  `unfair_losses` / `site_unfair`) - the rest are gates (a loss to a better team = no line) or single games; the 🗑️
  record line already says "against everybody not rated above Oklahoma" (2-4 of Jackson St's 2-8 - true, and it reads
  fine). The 🥊 line was the one filtered COUNT said bare.

### The second fix - the day audit's false flag on the college max play

`sports_audit.audit_day`. Every run since last night printed "PICK AUDIT FLAG 2026-12-16: play Marshall -141: 2.0u on a
thin edge (under 3%) - should be ½u". The 💎 college hoops max play is 2u BY ITS RULE (its own read is the close, so
its edge is always "thin") - the same false flag the NBA favorite play had on 11/11. A pick stamped `ncaab_max` is no
longer flagged; the check still fires on a play with no such rule behind its size.

## 2. Yesterday's picks (12/16) - 2-3, -1.64u, the close beaten on 3 of 5

`yday.py` -> `yday_out.txt`; `yday_box.py` -> `yday_box_out.txt`.

| pick | result | why | the close |
|---|---|---|---|
| 💎 Marshall -141 2u vs Old Dominion (the first college hoops max play) | WON 88-75 | up 42-27 at the half; 12 of 24 from three, the glass 38-30 (the card's glass line, true on the night) | closed -141 - the same |
| Penn State -8.5 (-113) ½u vs UT Martin (the stack +0.05) | WON 85-67 | up 41-28 at the half, 13 of 29 from three; the hot-ATS side across came back down | closed **-9.5** - a point better than the close |
| ⭐ 🔍 Bowling Green +110 2u vs Miami OH (the hoops gap play, the dog read 6) | LOST 86-83 | led 40-36 at the half, lost the second 50-43; **14 giveaways to 6** and 23 of 27 at the line for Miami OH against 17 of 22. A one-score loss at home - a fair bet; it is also the read-6 gap play today's Fable study took off 2u from tomorrow | closed +106 - beat it by 0.9 of a point |
| South Alabama +154 1u vs Fresno St (the college football Dog, the bowl in San Juan) | LOST 38-7 | never in it (0-7, 0-17, 7-31). **The bowl sit-out was on THEIR side and they still won by 31:** Fresno St's quarterback of the last three games, Jayden Mandal, did not play (Khristian Martin went the whole way, 23 passes); South Alabama's quarterback, backs and catchers all played. The price said it coming: +185 open, +154 our post, **+124 at the close** | beat the close by 30 cents (5.3 points) |
| Wright St -17.5 (-114) ½u vs Stetson (the stack +0.05) | LOST the number - won 94-79 | 2.5 points short. The reason HELD - Stetson's top scorer Collin Kuhl sat again - and the glass was ours 39-21; Stetson scored 36 in the paint and gave it away only 6 times | closed -17.5 (-115) - the same number |

Beat the close on 3 of 5, level on 2, worse on none. **No missed injury, no wrong starter, no stale number, no false
card line.** The bowl note did not apply (the pick was dated 12/16, the note starts with the 12/17 games) and would
have said nothing: the news file holds no headline on either team - "no headline on file is NOT nobody sits", in the
flesh. After the day: the spread stack **18-12** (+2.3u on 15u, judge at 100), the college max play **1-0** (judge at
25), the NBA floor 6-12 at 18 of 20.

## 3. The lead tracker

`lt_crossed.py 2026-12-16` -> `lt_crossed_out.txt`; `lt_judges.sh`, `lt_old_judges.sh` -> `*_out.txt`;
`lead_tracker.py` -> `lead_tracker_out.txt`.

**No built weight and no lead reached a stated judge today.** Crossed a round mark, read against its rule, nothing to
do: the tune-up spread side (the built stack weight's record) **90-66, 57.7% at 156** (its judge was 100: under 50% =
off - it stays, and well); "NBA fav missing a top-2 man (fade)" 61-39 at 100 (the faded favorites -11.9% at their
prices - the fade working; no judge attached); the NBA dog whose favorite's next game is soft 25-38, +13.4% at 63
and the NBA dog on a 12+ game slate 27-34, +24.5% at 61 (built weights with no stated judge); the hot-ATS side with a
gap of 3+ 15-21 at 36 (the fade working; judge at 100); the NBA dog whose top-minutes man sat 7-13, +4.6% at 20 (judge
at 60). **In sight:** the rust weight's two tags at 47 and 48 of their 50 (the home side off 7+ days covering 22-25 -
the faded side is under 52%, so on today's count it stays); **the NBA floor 6-12 at 18 of 20** - no floor play today.

## 4. The day's reads - THE ½u SPREAD STACK PLAY ON ITS OWN REPLAY

**Why this and not ten:** the conventional well is dry (the 12/11-12/16 lists; today's own checks - common opponents,
the swing team, the futures board, 1st-half lines, bowls, buy games, the size of a dog's number as a lean - all
answered). What the file has been WAITING on is a rig: the 11/16 replay rows the stack play was measured on are not
on this machine, and four questions were parked behind them - "the star's 2nd game back is not in the stack's replay -
add it when b5 is re-run" (11/11), "the building: not in the stack until the stack play's own replay sees it" (12/5),
"a term comes out of the stack on that replay, never on a rank weight's judge" (12/11 - the top-scorer term, the
owner's open option), and the glass by the letter of its judge. Today's board asked a fifth: the play was a favorite
laying 26.5 and yesterday's loser laid 17.5 - the stack play has never been cut by the size of its number.

**THE RIG** (`funnel7.py`): the 11/17 dog funnel (`dogs_1117/funnel6.py` - every board day re-built at the CLOSING
number, nothing after the day known, the model re-tuned each July 1, no injury reports, every 2026 date gate open =
today's code) with only college hoops games making candidates and the SPREAD sides kept: the line, the juice, the
stack, how many weights fired, every flag on the candidate, every built spread-rank weight and whether the board made
a stack play of it. **41,558 sides with a result, 2021-22 -> 12/16/2026**, rows in `~/.cache/d503_daily1217/rows`
(about 25 minutes a season on one core). A = 2021-22 .. 2024-25 (the stack's weights were fit with these seen),
**B = 2025-26 + this season - the clean half.** Sanity: 29 of this season's 31 live stack plays are in the replay's
pool. `s_stack.py` -> `s1_s5_cbb_the_spread_stack_play_on_its_own_replay_out.txt`. **120 cells read** - counted
against all of them a cell needs about z 3.4 against its own control.

| # | read | verdict | numbers |
|---|---|---|---|
| base | **Does the stack play hold on today's code?** | **Yes, in both halves** | the pool (stack +0.05 or more) **784-595 (56.9%), +8.6%** - A 56.8% / **B 176-133 (57.0%), +9.1%**, 6 of 6 seasons up, a random set of spread sides as good 0 of 2,000; the posted plays (3 a night) 419-322 (56.5%), +8.0% (B 98-82); the mirror (-0.05 or worse) 43.7%; +0.03..+0.04 51.7% (nothing - the bar is in the right place) |
| S1 | **The play by the size of its number** (tonight's -26.5) | **dead - the number does not sort it** | laying 0.5-7 228-171 (57.1%), 7.5-14.5 93-69, **15+ 31-25, 20+ 13-5**; getting 0.5-7 237-191 (55.4%), 7.5-14.5 155-112, 15+ 39-27; favorites 57.1% / dogs 56.6%. Every band inside what a random draw of the pool does (460-922 of 2,000) |
| S2 | **The 12/5 weak building IN the stack** (-0.02 on the home side laying points there, +0.02 on the visitor getting them) | **NO - it stays a rank weight** | the rank weight itself holds (the visitor 1,275-1,107, 53.5%; B 52.3%). In the stack it would ADD 128-104 (55.2%; **A +9.6% / B 21-24, -9.8%**) and DROP 34-34; the pool +8.6% -> +8.8%, the clean half +9.1% -> +7.5%. The 12/5 question is answered |
| S3 | **The other built rank weights outside the stack** (the roster mix, the 11/12 ten studies' two) | **no** | the roster weight's own sides cover (976-841) but it would ADD 112-103 and DROP 111-73 (60.3% - it drops winners): the pool +8.6% -> +6.3%. The ten studies' weights: ADD 84-77, the pool +8.1% |
| S3b | **THE STAR'S 2ND GAME BACK in the stack** (built 11/4 on the seasons to 2024-25; "add it when b5 is re-run") | **the built weight HOLDS - and it still does not clear for the stack. A LEAD with a live judge** | the side ACROSS a team in its top scorer's 2nd game back: **145-94 (60.7%), +15.5%** - A 102-71 / **the two seasons the 11/4 study never saw 43-23 (65.2%)**, 6 of 6 seasons, a point worse than the close 57.8%, a random set as good 1 of 2,000; laying points 82-55, getting them 63-39. IN THE STACK (+0.03 / -0.03): ADDS 30-16 (stack +0.02..+0.04), DROPS 6-9; the change 39-22 (a random set as good 55 of 2,000) - **but A 29-13 / B 10-9**, and the pool goes +8.6% -> +9.5% with the clean half flat (+9.1% -> +9.0%). About 9 plays a season; +1.4u a season at ½u if A is the truth, nothing if B is. Under the day's bar (z 2.2 against 3.4) |
| S4 | **The pool by month and floor** | **a WATCH: January** | November 26-14, December 103-69 (59.9%), **January 249-220 (53.1%), +1.5% - 2 of 5 seasons up, as bad as a random draw of the pool 55 of 2,000**, February 269-199, March-April 137-93; home 55.6% / road 57.7% / neutral 58.4% (nothing). One month of five, under the bar - read live when January is in |
| S5 | **The pool by how many weights fired** | **a size LEAD: 3+ weights agreeing** | two weights 678-535 (55.9%), +6.8%; **three or more 106-60 (63.9%), +21.8%** - A 62.4% / **B 33-16 (67.3%)**, 5 of 6 seasons, a point worse than the close 61.4%, a random draw of the pool as good 34 of 2,000; among the posted plays 99-57 against 320-265. The posted plays with 3+ at 1u: **+45.9u on 448u (+10.2%), worst stretch -7.9u** against +29.5u on 370u (+8.0%), -8.6u at ½u flat. Live this season: 3+ weights 7-4, two weights 11-8 |
| S6 | **Each term of the stack taken out** (the 12/11 open option: the top-scorer term; the glass) | **every term stays** | THE TOP SCORER WHO SAT: the plays it carries are the stack's weakest third - **238-205 (53.7%), +2.7%, the same in both halves** - and still over the juice; without the term the pool is 588-437 (57.4%), +9.5% on 354 fewer plays = about 2u a season LESS at ½u. THE GLASS: carries 233-179 (56.6%); without it the pool drops to +6.3%. The hot-ATS gap carries 534-412 (56.4%) - the stack's engine; the 88 plays it KEEPS OUT covered 54-34 (a watch, z 2.1). The tune-up carries 27-15, the top-25 road team 34-20, the deep team 12-9 (B 1-5 on 6 - nothing to act on) |

**What it means, plain.**

1. **The stack play is doing what it was built to do** - 57% on today's code, the same in the seasons nothing was fit
   on, at any size of number. Tonight's -26.5 is an ordinary stack play (favorites laying 20+ in the pool: 13-5).
2. **Nothing new goes into the stack.** The building fails its clean half. The star's 2nd game back is the real
   thing as a weight (43-23 on the seasons its study never saw) but the handful of plays it would add went 7-7 in the
   clean half - it gets a live judge instead of a place.
3. **Nothing comes out of it.** The top-scorer term is the stack's thinnest piece (53.7%) and it still pays; pulling it
   makes less money, not more. That closes the 12/11 option on the replay: leave it.
4. **The one money lead is a size:** a stack play where three or more weights agree covers 64% against 56% for two,
   in both halves. That is a SIZE question (½u -> 1u on about 30 plays a season), z 1.9 against the two-weight plays
   and one of ~25 cuts of the pool today - a lead for the Monday Fable sizing review, the owner's option below, not a
   thing to wire on the day a size came down.

## 5. What is wired

| | where | what it does |
|---|---|---|
| 🥊 a blowout count says what it counts | `sports_breakdown_v24.ROUT_SAYS`; `sports_card_check.rout_count`; `sports_breakdown.VERSION` 99 | words only - the pool and the page's check (every render) |
| the day audit knows the college max play's size | `sports_audit.audit_day` | no more false "should be ½u" flag on a pick stamped `ncaab_max` |
| two tracker LEADS, from the 12/18 games | `sports_leads.DAILY_1217_FROM` / `daily_1217_tags` / `NCAAB_STAR_BACK_SPREAD_TAG` / `NCAAB_STAR_BACK_STACK_TAG` | a log only, off stamps the board already carries - the spread side across a top scorer's 2nd game back (judge at 50 graded: 57%+ covered = it goes in the stack at +/-0.03, the replay is in hand; under 50% = the five checks for taking the rank weight off) and the ones the weight would make stack plays |

**No new weight. No pick, price, size or standing rule changed.**

## 6. The owner's calls

**One, with numbers - the stack play at 1u when three or more weights agree** (today every stack play is ½u). On the
replay: 3+ weights 106-60 (63.9%), the clean half 33-16; two weights 678-535 (55.9%). The posted plays with 3+ at 1u
make **+45.9u on 448u against +29.5u on 370u** over five seasons and a bit (about +3u a season more), the worst
stretch a little SMALLER (-7.9u against -8.6u). Against it: it is one of about 25 cuts of the pool read today (a
random draw matches it 34 times in 2,000), the stack play's own judge reads at 100 graded and it has 30 (live 3+
weights 7-4), and today a size that was put on a dose came down. **Recommended: the Monday sizing review reads it with
the week's rows; yes from the owner wires it sooner.**

For the record, not asked: the side across a star's 2nd game back as its OWN ½u spread play (60.7% on 239, about 45 a
season) - that is a pick off one factor, against his 10/1 rule; it stays a weight and a lead.

Standing judges in sight: the NBA floor at 20 (6-12 at 18 - one win in its next two keeps it), the rust weight's two
tags at 50 (47 and 48), the college max play at 25 (1-0), the hockey hold's tag at 60, the altitude over at 50.

## 7. The CLAUDE.md bullet (WRITTEN OUT HERE, NOT ADDED - paste above "ONLY PRODUCTIVE STUDIES")

- 🥊 A FILTERED COUNT SAYS WHAT IT COUNTS, AND 🏀 THE ½u SPREAD STACK ON ITS OWN REPLAY (12/17 daily studies - no new weight, two tracker leads; results/studies/daily_1217/README.md; tests test_daily_1217_* (three); breakdown VERSION 99): (1) THE CARD (the 12/17 board check - the Oklahoma -26.5 card: "🥊 3 times this year Jackson St got blown out on the road" - Jackson St lost by 20+ on the road SEVEN times, four of them to teams rated above Oklahoma, which the Oakland rule leaves out): a count the rating filter cut a game from is never said as the plain count - the pool says what it counts ("🥊 Forget the teams rated above Oklahoma - Jackson St still got blown out on the road 3 times this year, the last two ..." - sports_breakdown_v24.ROUT_SAYS) and the page's check re-counts every "got run / got blown out ... N times this year" line against the game files on every render (sports_card_check.rout_count: N under the files' count on a line that doesn't say what it counts = rewritten in college, cut in the pros; N over it = cut; no games on file / a team we don't fully see = no call). A new pool that filters by the rating and then states a count says the filter in the same sentence. (2) THE DAY AUDIT never calls the 💎 college hoops max play "2u on a thin edge - should be ½u" (2u by its rule; sports_audit.audit_day reads pk ncaab_max). (3) THE STACK PLAY'S REPLAY IS BACK ON THE MACHINE (results/studies/daily_1217/funnel7.py - every college hoops spread side today's code would have seen, 2021-22 -> 12/16, 41,558 sides, rows in ~/.cache/d503_daily1217/rows; A = to 2024-25, B = 2025-26 + this season, the clean half): the pool (stack +0.05 or more) 784-595, 56.9%, +8.6% - B 57.0% - 6 of 6 seasons; the posted plays 419-322. SETTLED ON IT, never re-study without new games: the SIZE OF THE NUMBER does not sort the play (laying 15+ 31-25, 20+ 13-5, favorites 57.1% / dogs 56.6%); THE 12/5 WEAK BUILDING DOES NOT GO IN THE STACK (it would add 128-104 - B 21-24 - and drop 34-34); the roster-mix and the 11/12 ten studies' rank weights do not either (they drop winners); EVERY TERM STAYS IN THE STACK - the top scorer who sat carries the weakest third (238-205, 53.7%, the same in both halves) and pulling it costs about 2u a season, the glass carries 233-179 (this closes the 12/11 option: leave it). THE STAR'S 2ND GAME BACK (the 11/4 weight) HOLDS - the side across 145-94 (60.7%), the two seasons its study never saw 43-23, a point worse than the close 57.8% - but in the stack the change is 39-22 with the clean half 10-9: NOT in the stack; tracker tags "college hoops spread side across a top scorer's 2nd game back (the rank weight's cover record)" (judge at 50 graded: 57%+ covered = in the stack at +0.03 / -0.03; under 50% = the five checks for taking the rank weight off) and "..., stack +0.02..+0.04 (a stack play with the weight in)" from the 12/18 games (sports_leads.DAILY_1217_FROM / daily_1217_tags - never read by the board). TWO WATCHES: January is the pool's soft month (249-220, 2 of 5 seasons up); a stack play with 3+ weights agreeing covered 106-60 (63.9%; B 33-16) against 678-535 for two - THE OWNER'S OPTION / the Monday sizing review, not wired: 3+ weights at 1u (+45.9u on 448u against +29.5u on 370u on the posted plays, the worst stretch -7.9u against -8.6u; live 7-4 against 11-8).

## Limits

The replay bets the CLOSING number with no injury report; the live play bets the 8 AM number (this season's 31 live
plays: 29 are in the replay's pool). The stack's weights were fit with seasons to 2024-25 seen, so half A flatters
every cut that follows a weight; half B (2025-26 and six weeks of this season) is the only clean look and it is 309
pool plays. The player box starts in 2021, so there is no replay before 2021-22. 120 cells were read: nothing here
clears a bar that counts them all, which is why nothing is wired. The 🥊 line's page check cannot see the ratings - it
checks the count against the files and trusts the write-time filter for which games; a line it cannot back is cut,
never guessed.
