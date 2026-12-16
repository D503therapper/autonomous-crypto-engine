# 12/16 daily studies

The owner's daily routine - the board check, yesterday's picks, the lead tracker and the day's NEW reads - run under
the standing bar (a new weight only if it survives counted against EVERYTHING read today, plus both halves and the
five checks).

**In one line:** **NO NEW WEIGHT. NO NEW LEAD. ONE CARD BUG FIXED AT THE ROOT (words only), ONE NEWS INPUT WIRED AS A
NOTE (facts and flags only), THE BOWL OPT-OUT QUESTION ANSWERED.** The 💎 Marshall -141 card said "Last 5 for
Marshall: 4-1" with a 115-70 win over KCU (a non-D1 school) in the five - against D1 teams the last 5 are 3-2, which
is no line; OUR last 5 now needs the D1 games to carry it. The board's five plays are inside every rule. Yesterday
went **0-3, -4.5u** with the close beaten on 1 of 3 - three fair bets that lost, no bad input. The bowl question:
**a bowl sit-out is real and it is NOT all in the closing price - but a blind bowl dog is not a loser, so nothing is
held and nothing is sized**; from the 12/17 games the pre-post check NAMES any opt-out / portal / draft headline the
news feed holds on either side of a bowl pick. **No posted pick, price or size changed. No standing rule changed.**

Tests (two, in `sports_test.py`):
`test_daily_1216_board_check_our_last_five_never_counts_a_tune_up_win`,
`test_daily_1216_a_bowl_sit_out_headline_is_named_on_a_bowl_pick_and_moves_nothing`.

## 1. The board check (12/16)

71 games on the Pacific day; `slate_check.json`: 71 games / 62 looked at / no problems. `board.py` -> `board_out.txt`;
`shown.py` -> `shown_out.txt` (each card as the page shows it); `card_rebuild.py` -> `card_rebuild_out.txt`.

**What posted at 16:00 UTC - and nothing else through 18:11 UTC (the last look):**

| pick | size | check |
|---|---|---|
| 💎 Marshall -141 vs Old Dominion - the college hoops max play (the weighed read 59.8% against the 58.5% the price needs, the own read 57.8%; a favorite -150..-101 that passes the Lock's test; "no thin-edge Lock" said in the log - right, it is never titled the Lock) | 2u | 2u with both teams 10+ games in; the first one of its kind, its record 0-0 (judge at 25); Action Network -141; nobody on the report for either side |
| ⭐ 🔍 Bowling Green +110 vs Miami OH - the college hoops gap play (the efficiency read 61.5% against a no-vig 45.5% - 16 points over; the dog read 6) | 2u | 2u needs a dog read of 6 and it is 6; both teams 9 games; Action Network +101 (it posted 9 cents better than the second source). **The ⭐ is right:** two 2u plays, the bigger edge on its read decides (0.29 against Marshall's 0.02); on a gap play the ⭐ carries the play's own 2u - no `best_2u` stamp (the 12/1 rule) |
| South Alabama +154 vs Fresno St - the college football Dog of the Day, the bowl in San Juan (a neutral site; the read 43.7% against the 39.4% the price needs) | 1u | a college football Dog past +150 is 1u (the 11/17 size, `long_1u`); the second price source doesn't list the game (said loud, never held - the rule); ours out Andrew Hines (DT), theirs Edward Fonua (OL) and Brandon Ramirez (RB); the noon official re-check added Fresno St's Josiah Freeman questionable. **The price came to us hard:** +185 at the open, +154 at the post, **+136 at 17:51 UTC**. The pick check dropped one line before it posted ("already beat Ohio ... at home" - a home line at a neutral site). See section 4 for the bowl question |
| Wright St -17.5 (-114) vs Stetson - the spread stack at +0.05 (Stetson's top scorer Collin Kuhl, 18.3 a game, sat their last game - a D1 game at Cincinnati they LOST 89-64, the half of that fact with something behind it; off a non-D1 tune-up against a team off a D1 game; the glass) | ½u | never worse than -127; Action Network -17.5 -110 |
| Penn State -8.5 (-113) vs UT Martin - the spread stack at +0.05 (the hot-ATS side across, the body clock) | ½u | the second source doesn't list it (said) |

**The preview's Raptors +100 ½u (the NBA floor) did not post, and that is the rules working:** by the board the
Raptors were -121 favorites (the Spurs' report moved the price) - not a dog, so not the floor. The floor's other
dogs were past +199, under a score of 0, or waiting on a questionable key man. **The floor stays 6-12 at 18 of 20.**

One pick a game, nothing past -150 / +350, units on every pick, no lean, no Lock (nothing met the standard).

**🏒 THE HOCKEY HOLD'S FIRST DAY (the 12/15 decision) - it behaved.** Every run since the 12/16 slate came up says
"🏒 units stay on Ducks: missing Troy Terry, Tim Washe - none of them a top ice-time man, a top scorer or the #1
goalie (weighed, never a block - 12/15)" and, one line down, "no units on Canucks: missing Jake DeBrusk, Zeev Buium".
Checked against the boxes: the Ducks' key six by the last 10 box scores are Gauthier, LaCombe, Dostal, Granlund,
Solberg and Luneau - Terry has not been in a box in that window, so he is weighed, not a hold; the Canucks' six
include Zeev Buium, so that hold stays. No hockey play came of it (the Ducks are -265). Right both ways.

### The fix - 🗓️ OUR LAST 5 NEVER COUNTS A TUNE-UP WIN (words only)

`sports_breakdown_v24.LAST5_D1` / `last5_puffed`; breakdown VERSION 98.

Marshall's last five: Prairie View W, East Texas A&M W, UNC Wilmington L, Bethune W, **KCU W 115-70 (non-D1)** = 4-1.
The last five D1 games: North Carolina L, Prairie View W, East Texas A&M W, UNC Wilmington L, Bethune W = **3-2** - a
record up by one, which is no line on any card. The 12/8 rule had OUR last 10 on D1 games and the 12/12 rule (REC_D1)
gated the home / road record and the season record; the last-5 line was the one count left.

- **The rule:** in college hoops OUR last-5 line is said only when the last 5 D1 games clear the same bar by
  themselves (up by 2+). A gate like REC_D1 - the record a line does say is still the whole one, so the page's check
  reads it as before. THEIR last 5 (said when they lost more) is untouched: a tune-up win only flatters them.
- **The card written again offline** (`card_rebuild_out.txt`): the 🗓️ line is gone and the next real fact took its
  place ("🏦 When the book makes Marshall the favorite they won 5 of 7 this year" - priced games, so no tune-up).
  VERSION 98 writes the open card again on the next run; the pick, its price and its 2u never move.
- **"6-2 at home" did NOT slip through - it is the 12/12 gate as built:** Marshall's D1 home record is 5-2, a good
  record by itself (60%+ and up by 2), so the line is allowed and says the whole record. Same for Wright St's "4-0
  in their own building" (2-0 against D1 teams at home - the Akron / Yale games were in Kissimmee) and "8-3 on the
  year" (6-3 against D1). If the owner wants those lines to SAY the D1 record ("5-2 at home against D1 teams")
  instead of only being gated on it, that is a wording change plus the page check's re-read - not done today.
- Checked and true: Penn State "6-1 in their building" (Pitt in Philadelphia and Memphis in Nassau were neutral),
  "7-4"; the "📊 Last 3" scoreboard lines read D1 games (the 11/22 rule).

## 2. Yesterday's picks (12/15) - 0-3, -4.5u, the close beaten on 1 of 3

`yday.py` -> `yday_out.txt`; `yday_box.py` -> `yday_box_out.txt`.

| pick | result | why | the close |
|---|---|---|---|
| ⭐ Flames +136 2u at the Sabres (the hockey Dog of the Day, the favorite on the back-to-back clock) | LOST 4-3 | down 2-0 after two, three goals in the third to get to overtime, lost it there; shots 31-30, no power-play goal either way. Luukkonen started for the Sabres, as the card said he would (confirmed on the page before the puck). A fair bet that lost | closed **+114** - 22 cents, **4.4 points better than the close** |
| Pacific +107 2u at New Mexico St (the hoops dog slot at a read of 7) | LOST 55-52 | **the read's main fact failed on the night: the glass.** Pacific came in out-rebounding people by 11 a game and got out-rebounded **51-25** (19 offensive boards for New Mexico St); 18 of 47 from the floor. Pacific's season margin has two non-D1 blowouts in it (+37, +33) - against D1 teams it is +6.1 to New Mexico St's -2.2, still a real gap; the 11/21 study settled that the non-D1 games do not spoil the glass weight (not re-studied). Nobody missing we did not know (G. Warren out for them, as posted) | closed **+123** - the price went AGAINST us, 3.5 points worse than the close |
| Cavaliers +158 ½u vs the Spurs (the NBA floor, posted 3:43 PM PT once the report cleared) | LOST 117-113 | a one-score game against a team missing Fox, Harper, Kornet, Keldon Johnson and Quaintance; the Cavaliers turned it over 16 times to 8. Mobley started, as the 🔄 line said. A fair ½u bet that lost | closed **+158** - the same number |

Beat the close on 1 of 3 (one level, one worse). **Three fair bets that lost** - no missed injury, no wrong starter,
no stale number, no false card line. The NBA floor is **6-12 at 18 of its 20** (under 35% at 20 = off: it needs one
win in its next two to stay).

## 3. The lead tracker

`lt_crossed.py 2026-12-15` -> `lt_crossed_out.txt`; `lt_judges.sh`, `lt_old_judges.sh` -> `*_out.txt`;
`lead_tracker.py` -> `lead_tracker_out.txt`.

**No built weight and no lead reached a stated judge today.** Crossed a round mark, read against its rule, nothing
to do: the college hoops rust-visitor rank weight 23-20 at 43 and its mirror 21-21 at 42 (the judge is 50 - the faded
side covering 52%+ takes it off; 50% so far); the college hoops dog off a tune-up 17-24, +5.6% at 41 (a lead, judge
at 60); the small favorite that shoots few threes 21-9, +27.8% at 30 (judge at 50); the small favorite off 7+ days
10-15 at 25 (judge at 50); the hot-ATS side with a gap of 3+ 11-14 at 25 (judge at 100); the NBA paint dog 10-11,
+31.7% at 21 (judge at 60); "hoops fav wins inside" 120-81 at 201 (no rule attached). **The NBA floor 6-12 at 18 of
20** - no floor play today. The spread stack 17-11 by its own record. The hockey hold's tag starts with today's
games.

## 4. The day's reads - THE BOWL OPT-OUT (the owner's question)

**Checked first and dropped because answered before** (`SPORTS_FINDINGS.md`): the bowl by how the team finished
(11/29 S7), by the trip (S8), the bowl total (S9), the bowl week's line move (S10 - "the close has it"); the
in-season coaching change (11/x S7) - and the coach who LEFT before the bowl cannot be read at all: the per-season
coach file is today's coach copied back (the 10/1 audit; 0 changes in 1,723 team-seasons); Power against Group of 5
(10/9, twice); the tune-up as a spread side and a dog (11/20, 11/21 - today's Marshall and Wright St); the glass on
D1 games only (11/21 - yesterday's Pacific); the price through pick'em (10/10); a dog the price drifts against
(the drift weight). What was left is the owner's own question, which the file had never read.

**THE QUESTION:** players who sit a bowl for the draft or the transfer portal are on no injury report. What does
the engine not seeing them cost, and where is it in the price?

**HOW WHO SAT WAS READ** (fixed before the run): off the box scores we hold (`data/sports/roster/ncaaf_*.csv.gz` -
266 bowl team-games, nearly all of them the 2023, 2024 and 2025 bowls) a team's REGULARS are set from its last 3
games before the bowl: the QB (most attempts), the top 2 ball carriers, the top 3 catchers, the top 5 tacklers. A
regular with no line in the bowl's box SAT. The same read on 3,521 ordinary-week team-games is the base (a catcher
with no catch reads "missing" there too). WEIGHT: the QB 4, the lead back 2, a top-2 catcher 2, the rest 1 (the card
check's own yardstick). This is known only AFTER the game - it measures what the news is worth, it is not a bet.

`s_bowl.py` -> `s1_s3_ncaaf_the_bowl_opt_out_who_sat_and_where_it_is_in_the_price_out.txt`; `s_bowl_f.py` ->
`f1_ncaaf_the_bowl_opt_out_halves_hard_spots_and_when_out.txt`.

| # | read | verdict | numbers |
|---|---|---|---|
| S1 | **How often does a regular sit a bowl?** | **About twice as often as an ordinary week at the spots that matter** | the QB **20.8%** of bowls against 12.1% of ordinary weeks; the lead back **18.4%** against 7.3%; a top-2 catcher **19.7%** against 11.2%; a top-5 tackler 26.7% against 24.2% (nothing); the weight missing a team 3.7 against 2.7, 5+ on 36% of bowl teams against 26% |
| S2 | **Is it in the CLOSING price?** (the side missing clearly more - a weight gap of 3+ - against the no-vig close) | **NOT ALL OF IT. In a bowl the side missing more loses to its closing price; on an ordinary week it does not** | BOWLS: missing 3+ MORE **14 of 47 where the close expected 20.3 (z -2.0)**, ATS 19 of 47; the side whose QB sat while the other QB played **12 of 42 against 17.6 (z -1.9)**, ATS 17 of 42; the dog missing 3+ more 2 of 17 against 6.2; the dog missing 0-1 itself 17 of 34 against 11.6. Every one of the three bowl seasons down (6 of 17 against 7.9 / 5 of 16 against 6.4 / 3 of 13 against 5.5). ORDINARY WEEKS, the same read: missing 3+ more **179 of 431 against 175.4 (z +0.4)**; our QB sat **120 of 313 against 119.7** - the close has an ordinary week's injuries cold |
| f1 | **Is that the catcher with no catch on a losing team?** (the hard spots only: the QB, the lead back, the tacklers) | **No - the same** | the hard spots missing 3+ more: 14 of 47 against 19.8 (z -1.8) |
| S3 | **How does the price move?** (the paid history: the first fair look inside 8 days, the last look the day before, the close) | **A bowl price moves twice as far as an ordinary week's, toward the side with its men - and a BLIND bowl dog is still fine** | the first look to the close: **4.5 points** of win chance on average in a bowl against 2.0 on an ordinary week (46% of bowls move 4+ against 14%); the day before to the close 2.2 against 1.2. The dog missing 3+ LESS than the favorite gains 5.1 points from the first look and 1.5 from the day before; the dog missing 3+ MORE loses 1.2. **Every bowl dog +100..+350, blind:** the first look **73 of 174 against 62.1 (z +1.8), +13.4%**; the day before **59 of 153 against 53.5, +7.6%**; the close 60 of 166 against 58.2; the game files' close 2016-25 **75 of 212 against 75.0** (at +100..+199 51 of 138 against 54.9, at +200..+350 24 of 74 against 20.1 - the halves flip by season, nothing) |

**The straight answer for the owner.**

1. **The hole is real.** One bowl team in five plays without its regular quarterback, and the closing number does
   not fully have it - the only place in football we have found where the close is missing who plays. Three bowl
   seasons, about 47 lopsided games: z -2.0, the same sign each season. That is a real mechanism on a small sample -
   a finding about what the news is WORTH, not a bet (who sat was read after the game).
2. **It does not say stop betting bowls.** The engine's bowl dog is a blind bowl dog, and blind bowl dogs are at or
   over their price at every look we hold (+7.6% the day before on 153; flat at the close on 212). The sit-outs cut
   both ways - they hit favorites as often as dogs (21 favorites and 17 dogs in the lopsided 47). **So: no hold, no
   "UNKNOWN unless an opt-out source is read" rule, no weight, no size.** A hold would have thrown away a fair
   bet to dodge a risk that is as likely to be on the other side. Today's own play is the picture: South Alabama went
   +185 -> +154 (our post) -> +136 - the news since the open has been on Fresno St's side of it.
3. **What is worth building is the news itself, and the first step is in:** from the 12/17 games the pre-post check
   names every opt-out / portal / draft / "will miss the bowl" headline ESPN's college football news feed holds on
   either side of a bowl pick (the plain request the engine already makes every run; the headlines are kept 30 days
   under their own key so no drama / talk / totals reader ever sees them). It is a NOTE - run log and
   `pick_check.json`, never a held pick, a price, a size, a read or a card line.
4. **Honest limits.** Written without a live payload (this sandbox cannot reach ESPN): the first "bowl_news" note in
   `run.log` is the check, and the feed's headlines name the stars, not every man. No headline on file is NOT
   "nobody sits". The step after this one - reading a named regular (the QB first) that a headline says sits as
   "questionable" in the injury machinery, so the QB rules and the card's ❓ line see him - waits for real headlines
   on file and is the owner's to ask for.

**Not ten.** The owner's rule is no repeats: one question the file had never read, cut the three ways that answer
it, plus the follow-up that could have explained it away. Bowl season is about 45 games a year - every further bowl
cut is a 30-80 game cell that could never clear the bar, and nothing else on today's board asked a question the
file had not answered.

## 5. What is wired

| | where | what it does |
|---|---|---|
| 🗓️ our last 5 never counts a tune-up win | `sports_breakdown_v24.LAST5_D1` / `last5_puffed`; `sports_breakdown.VERSION` 98 | words only - the college hoops last-5 line for OUR side needs the last 5 D1 games to clear the bar |
| 🎓 the bowl sit-out note, from the 12/17 games | `sports_news.BOWL_NEWS` / `BOWL_DAYS` / `opt_out` / `bowl_news` (and `sync` keeps the headlines under "bowl:<team id>"); `sports.BOWL_NEWS_FROM` / `bowl_news_note`; `pick_checks` "bowl_news" (a warn) | a note in the run log and `pick_check.json` on a college football postseason pick - the board never reads it |

**No new weight. No tracker tag (who sat is only known after the game - there is nothing to log before it). No pick,
price, size or standing rule changed.**

## 6. The owner's calls

**None that needs an answer.** For the record, two things he can ask for: (a) the bowl note's next step - a named
QB / lead back a headline says is sitting read as "questionable" by the injury machinery (needs real headlines on
file first); (b) the home / road and season record lines SAYING the D1 record instead of only being gated on it.
Standing judges in sight: the NBA floor at 20 (6-12 at 18 - one win in its next two keeps it), the hockey hold's tag
at 60, the altitude over at 50, the college max play at 25 (its first one is tonight).

## 7. The CLAUDE.md bullet (WRITTEN OUT HERE, NOT ADDED - paste above "ONLY PRODUCTIVE STUDIES")

- 🎓 A BOWL SIT-OUT IS NAMED, NEVER A HOLD, AND 🗓️ OUR LAST 5 NEVER COUNTS A TUNE-UP WIN (12/16 daily studies - no new weight, no new lead; results/studies/daily_1216/README.md; tests test_daily_1216_* (two); breakdown VERSION 98): (1) THE BOWL OPT-OUT (the owner's question on the South Alabama +154 1u Dog in the bowl in San Juan - players who sit a bowl for the draft / the portal are on no injury report; S1-S3 / f1, who sat read AFTER the game off the box scores - nearly all the 2023-25 bowls): a team's regular QB sits a bowl 20.8% of the time against 12.1% of ordinary weeks, the lead back 18.4% against 7.3%, a top-2 catcher 19.7% against 11.2%; the bowl side missing clearly MORE of its regulars (the QB 4, the lead back / a top-2 catcher 2, the rest 1 - a gap of 3+) won 14 of 47 where THE CLOSE expected 20.3 (ATS 19 of 47; each of the three seasons down; the side whose QB sat while the other played 12 of 42 against 17.6; the QB / lead back / tacklers alone the same) - while the same read on ordinary weeks is at its price (179 of 431 against 175.4). A bowl price moves twice as far as an ordinary week's (the first fair look to the close 4.5 points against 2.0) and still does not have all of it. BUT A BLIND BOWL DOG IS NO LOSER - every bowl dog +100..+350 is 73 of 174 against 62.1 at the first look, 59 of 153 against 53.5 the day before, 75 of 212 against 75.0 at the close 2016-25, and the sit-outs hit favorites as often as dogs - so NO HOLD ON A BOWL SIDE, NO "UNKNOWN UNTIL AN OPT-OUT SOURCE IS READ" RULE, NO WEIGHT, NO SIZE; never re-propose one without new games. FROM THE 12/17 GAMES the pre-post check NAMES the opt-out / portal / draft / "will miss the bowl" headlines ESPN's news feed holds on either side of a college football POSTSEASON pick (sports_news.opt_out / bowl_news - off the headline alone, never a round-up or a man arriving, the headline about THAT team, kept 30 days under their own "bowl:<team id>" key so the drama / talk / totals readers never see them; sports.BOWL_NEWS_FROM / bowl_news_note; pick_checks "bowl_news", a warn) - a NOTE in the run log and pick_check.json: facts and flags only, never a pick held, a price, a size, a read or a card line. No headline on file is NOT "nobody sits". Written without a live payload - the first "bowl_news" note in run.log is the check. The next step (a named QB a headline says sits read as "questionable" by the injury machinery) is the owner's to ask for. The coach who left before the bowl cannot be read: the per-season coach file is today's coach copied back. (2) THE CARD (the 12/16 board check - the 💎 Marshall -141 2u card: "Last 5 for Marshall: 4-1", one of the five a 115-70 win over KCU, a non-D1 school; the last 5 D1 games are 3-2): in college hoops OUR last-5 line is said only when the last 5 D1 games clear the bar by themselves (sports_breakdown_v24.LAST5_D1 / last5_puffed - a gate like REC_D1, the record a line does say is the whole one; THEIR last 5 untouched). The home / road and season record lines are gated the same way since 12/12 and still SAY the whole record ("6-2 at home" on a 5-2 D1 record) - as built. (3) 🏒 THE HOCKEY HOLD'S FIRST DAY (the 12/15 decision) BEHAVED: "units stay on Ducks: missing Troy Terry, Tim Washe" (neither in the key six by the last 10 boxes) beside "no units on Canucks: missing Jake DeBrusk, Zeev Buium" (Buium is).

## Limits

Who sat a bowl is read off the box score: a man who dressed and never touched the ball reads as "sat" (the base
rate on ordinary weeks carries the same noise, and the QB / lead back / tacklers alone give the same answer). The
box scores we hold make this three bowl seasons - 47 lopsided games, a z of 2.0; it is a finding with a mechanism,
not a proven rate. The paid history's looks start 8 days out, so news older than that is already in the "first
look". The bowl note was written without seeing ESPN's feed from this machine. Nothing was replayed on the board.
