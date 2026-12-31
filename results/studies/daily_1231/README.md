# 12/31 daily studies

The daily routine - the board check, yesterday's picks, the lead tracker, the day's ten reads - under the standing
bar. Every open call is decided here and wired; nothing in this file is a question.

**In one line:** **TODAY: ⭐ MISSOURI -142 2u (THE THIN COLLEGE FOOTBALL LOCK, 1u BY ITS OWN SIZE, 2u UNDER THE ⭐),
RANGERS +136 ½u (THE HOCKEY FALLBACK DOG), NUGGETS -130 1u (THE NBA FAVORITE PLAY), MARQUETTE +118 ½u (THE HOOPS ROAD
DOG AT A READ OF 3), TWO ALTITUDE OVERS AND FIVE NIGHT-BEFORE STACK PLAYS - ALL BY TODAY'S RULES. ONE FIX: THE PRO
INJURY PAGES' LOG COUNTED EACH TEAM'S HEADER AS A MAN WITH AN UNKNOWN STATUS, EVERY RUN. YESTERDAY 7-5, +0.87u (THE
BOARD 1-1 +0.20u, THE EARLY BOX 6-4 +0.67u); AKRON @ UMASS GRADED ONCE. THE TRACKER: ONE LEAD AT ITS JUDGE - THE HOOPS
DOG OFF A TUNE-UP, +4.1% AT 60 (THE BAR WAS +10%): NO WEIGHT. TEN READS (72 CELLS): NO NEW WEIGHT, NO SIZE; TWO LEADS -
THE NBA FAVORITE PLAY WITH "SHARP MONEY" ON IT (30-6 AGAINST 22-12 WITHOUT) AND THE ROAD-3 HOOPS DOG BY WHETHER THE
RATINGS BACK IT (11-7 AGAINST 10-20 ON THE STUDIES ALONE). THE NFL'S FINAL WEEK, 27 SEASONS: NOTHING TO BET.** No posted
pick, price or size changed.

Files: `board.py` / `board_out.txt`, `yday.py`, `yday_box.py`, `yday_early.py` (+ `_out.txt`), `lt_crossed.py`,
`lt_judges.sh` (+ `_out.txt`), `s_today.py` / `s_today_out.txt` (the ten reads).

## 1. The board check (games of 12/31 Pacific)

Pick check: 4 checked, 0 held. Slate check: 69 games, 62 looked at, no problems.

| pick | by the rules? | what the engine read |
|---|---|---|
| ⭐ Missouri -142 2u (the Lock, vs Baylor, the Texas Bowl) | yes | Lock-grade on a THIN edge: win % 56.6%, the weighed read 59.9% against the 58.7% the price needs (1.2 points over - under the 3 a not-thin Lock needs) = football's thin Lock (11/16, ½u) -> stamped `thin_lock_1u` (the 11/17 college size) -> the ⭐ on a Lock at +150 or shorter that is 1u by its own size = 2u (`best_2u_ok`: the 12/1 "a Lock or a Dog of the Day only" and the 12/23 "never on a play ½u by its own size" both pass - the stamp is the play's own size). The own read is the market (56.3%) because Missouri's QB is out ("starting QB out -> go by the market"); both QBs sit. No 12/22 cap (the own read is not 6c over). Second source -142. |
| Rangers +136 ½u (the Dog, at the Stars) | yes | the hockey FALLBACK Dog: dog score 3.47 (3+, under the gate of 6), the own read 48.8% against a no-vig market of 40.7% (2+ over) -> ½u (12/21), and the 12/22 own-read cap would hold it there too. Jason Robertson (injured reserve) is on both sources. Second source +130. The goalie line updated itself (DeSmith for Oettinger). |
| Nuggets -130 1u (the NBA favorite play, at the Timberwolves) | yes | a road favorite at a home dog in its games 31-60 (the weight +0.02), 54.3% (53%+), one named reason ("sharp money"), not fighting. The play's rule never asked the read to beat the price (weighed 56.3% against 56.5%). Anthony Edwards was ruled out after the post - said on the card. Second source -131. |
| Marquette +118 ½u (the hoops dog slot, at Creighton) | yes | a true road dog at a dog read of 3.0 (the ratings 2 + the studies 2 - one knowledge fact) = the 11/17 road-3 ½u. THE PRICE: the preview's +103 was the last look of the night before (15:15 PT); the book re-hung it at +118 by 6:10 AM PT and it was +118 at the post - a real move (Marquette opened -129 the day before), not a re-listing; the second source +116. |
| ⛰️ Portland St @ Montana St over 149.5, Bakersfield @ Utah Valley over 155, 1u each | yes | home floors 4,600 ft+; the scoring reads 154.0 and 152.2 (2.8 under the number - inside the limit of 3); -112 / -110. |
| North Texas +9.5, FAU +2.5, Sam Houston -15.5, Troy +9.5 1u; Austin Peay +6.5 ½u | yes | the spread stack, posted 8:15 PM PT on 12/30: 3+ weights = 1u (0.08 / 0.07 / 0.07 / 0.05), two weights = ½u. By 8 AM Troy was +7.5 (we hold 2 points more) and Austin Peay +8.5 (2 fewer). |

Card audit: the Missouri card is SHORT (5 fact lines, the floor is 6 - "the engine holds no more facts for this
side"): named hourly, by design never padded.

**FIXED - THE NEXT TEAM'S HEADER COUNTED AS A MAN (`sports_data.UNREAD_WORDS_ONLY`).** Every pro run's log:
"status words the reader does not know: '\`">' x27" (hockey; x17 the NBA, x29 the NFL). Not a status - a note that
opens on two capital words, then the next team's code, then the page's marker has the shape of a player row. The
reader never took those rows; the log's count was wrong every run (the 11/19 rule: a catch that fires every run is a
bug). An unknown status word has a letter in it. `False` = the old count.

**Yesterday's two "watch on the next run" items, both seen:** Akron @ UMass is in the December file ONCE
(`ncaab:401911067`, final 81-70) and graded once; the NBA's second source read 103 men with no "Day To Day" among the
unread words.

## 2. Yesterday's picks (12/30): 7-5, +0.87u

| pick | result | the read | what happened | the close |
|---|---|---|---|---|
| ⭐ Capitals -142 1u (favorite value play) | WON 4-2 at the Islanders | weighed 60.8% against 58.7%; "the stronger team" | 1-2 after two, three in the third; shots 39-20 | -148 - beat it by 1.0 |
| Lindenwood +206 ½u (road dog, read 3 - the studies alone) | LOST 74-62 at SIUE | the glass + "the favorite lost its last" | down 42-31 at the half; 18 of 57, 4 of 20 from three; out-rebounded 41-37 | +206 - the same |
| Georgia Tech +20.5 1u (4 weights) | WON by half a point (Duke 80-60) | stack +0.06 | Duke 25 offensive rebounds, 13 of 38 from three | +21.5 - a point worse |
| George Mason -8.5 1u | WON 87-74 | stack +0.06 | 30 of 37 at the line | -8.5 |
| N Kentucky -2.5 1u | LOST 79-78 outright | stack +0.08 | 22 turnovers | -2.5 |
| Duquesne +3.5 1u | LOST 85-57 | stack +0.07 | 4 of 20 from three; Davidson 12 of 25 | +3.5 |
| Wofford +9.5 ½u | WON (lost 81-79) | stack +0.06 | covered by 7.5 | +10.5 - a point worse |
| Oakland -3.5 ½u | WON 72-57 | stack +0.06 | Green Bay 3 of 8 at the line, 23 of 68 | -3.5 |
| DePaul -5.5 ½u | WON 73-64 | stack +0.05 | 14 offensive rebounds | -5.5 |
| Providence +3.5 ½u | WON 79-58 outright | stack +0.06 | St John's 3 of 32 from three | +2.5 - beat it by 1 |
| Stanford +5.5 ½u | LOST 60-49 | stack +0.05 | 4 of 10 at the line, 5 of 22 from three | +6.5 - a point worse |
| New Haven +38.5 ½u | LOST 93-53 | stack +0.05 | Nebraska 16 of 40 from three - 1.5 short | +37.5 - beat it by 1 |

Right by their rules: all twelve. Pick audit: no flags. No bug in a pick. The stack 6-4 (the night-before post's graded
rows 10-9; its own judge - our number against 8 AM - is -0.17 points on 24 rows, 5 better / 7 worse, read at 40).

## 3. The lead tracker

`lt_crossed_out.txt` (since 12/30): 14 tags crossed a round size. **At a stated judge: one.**

- **The college hoops dog off a non-D1 tune-up against a team off a D1 game (a LEAD, 11/20; "judge at 60: +10% or
  better = the five checks as +1 on the dog read"): the first 60 graded 24-36, +4.1% (all 61: 25-36, +7.7%).** Under
  its bar - no +1, the lead is closed (the tag keeps logging; never a weight without new games). The spread weight it
  sits beside (the tune-up side, 120-93 at 213) stays.
- Round marks, none a judge: the home spread side getting points across a second-half road team 16-24 at 40 (judge
  60); the NBA spread side that lost a 20+ minute man 19-21 at 40 (judge 50); the league game before Jan 1 50-46 at 96
  (read at 60 on 12/30; its window shuts tonight); the road-3 hoops dog 2-5 at 7 (judge 40).
- `lt_judges_out.txt`: the ten built weights past a stated 50 - read on earlier days, nothing new.

## 4. The ten reads (`s_today.py`, 72 cells; the 12/28 rigs on today's code at the close; nflverse 1999-2026)

Novelty checked against SPORTS_FINDINGS first. Dropped as answered: the NBA favorite play by its two weights / by
month (12/28), the altitude over's visitor (11/11), the flipped favorite (12/17), the slot's dog with the money
against it (11/15), the stack by number / month / weights (12/17-12/20), every bowl cut of a DOG (11/29, 12/16), the
hockey dog across a slumping goalie / a missing scorer (tracker tags), the NFL final week's sides on 8 seasons (10/31)
- the final week is re-read here ONLY where there is new data (the TOTAL, never read; 27 seasons of nflverse where
the 10/31 read had 8).

| # | question | the numbers | verdict |
|---|---|---|---|
| S1 | **the NBA favorite play by its named reason** (the Nuggets: "sharp money" only) | "sharp money" on it **30-6** (alone 7-2; beside another reason 23-4, +47.4%, placebo 0 of 2,000); without it 104-68, +4.5% - but the reason exists only in 2023-26 (ESPN's open), where the play without it is 22-12, +11.7%; "the stronger team" alone 41-27, +3.8%; every favorite in the band with sharp money as the only reason 87-71, -0.1% | **a LEAD + control** - 36 plays in one half, and the rig's move runs to the close (live to 8 AM) |
| S2 | the play by its raw own read (the Nuggets: 18 points under the price) | 10+ under 23-11 +16.3%; 3-10 under 35-14 +23.0%; within 3 / over 76-49 +5.5% | nothing - the weighed read is the right check (12/30 S2 said the same in hockey) |
| S3 | the play at home / on the road | road 104-60 +9.7%; home 30-14 +17.6%; the band: road -3.0%, home -8.3% (0 of 9 seasons up - the vig plus the built home-dog weight's other side) | nothing - no site rule |
| S4 | the hockey fallback Dog by reason and site (the Rangers) | every one 34-34 +18.0% (A +21.1% / B 8-9); "sharp money" on it 1-5; on the road 26-25 +21.2%, at home 8-9; the gated Dog with sharp money 63-64 +10.9% against 167-177 +12.4% without | nothing - 6 plays; ½u stays |
| S5 | the college football Lock in the postseason / at a neutral site (⭐ Missouri) | the Lock in the postseason 3-0, at a neutral site 5-0; every favorite -150..-101 in the postseason 43-27, +10.9% (A +27.4% / B +2.3%, placebo 76 of 2,000); the thin Lock in the regular season 19-12, +4.2% | nothing against the ⭐'s 2u in a bowl - and far too few to add to it |
| S6 | **the hoops slot dog by what its read is made of** (Marquette: the ratings 2; Lindenwood: the studies alone) | the ROAD dog at a read of 3: the ratings back it **11-7, +29.9%** (2-5 / 9-2); the studies alone **10-20, -9.3%** (5-8 / 5-12, placebo 446 of 2,000). The whole slot: ratings-backed 53-45 +23.5% (A 14-18 / B 39-27), studies alone 28-36 +14.0% (A 16-15 / B 12-21) - the halves flip | **a LEAD + its other half** - 48 plays; it splits the road-3 play's own judge at 40 |
| S7 | the slot's dog on its own win streak (Marquette: 6 straight) | 0-1 55-51 +22.5%; 2-3 16-14 +33.2%; 4+ 10-16, -7.0% (3-8 / 7-8); every read dog on 4+ straight 169 of 476 against 173.0 expected | nothing - at the price; no hot-dog fade in college |
| S8 | the NFL's final week, the TOTAL (never read) | the under 208-216 (49.1%) against 50.6% in the weeks before; a spread of 7+ 85-90 (A 55.2% / B 42.0% - flips); outdoors 155-155; **a total under 40: the OVER 79-60, 56.8%** (56-42 / 23-18; z 1.6, one of eight cells) | a WATCH (written here, no tag - the engine has no NFL total) |
| S9 | the final week is a rematch: the team that lost the first meeting, 27 seasons | ATS 174-155 (A 56.0% / B 51.0%); as a dog 46 of 138 against 47.1; the HOME dog that week 28 of 91 against 31.9, -15.8% (the 10/31 read's -13.0% on 46 - the same sign, z -0.9); the road dog 42 of 126 against 42.5 | nothing new - the NFL home dog already sits out the floor |
| S10 | the market's re-rating between two meetings (the second game's line against the first, the site turned round) | marked UP 4+ points 256-246 ATS; marked DOWN 4+ 246-256; down 4+ at home 116-140 (A 41.8% / B 49.6%); down 4+ after WINNING the first 88-109 (A 41.5% / B 47.6%); down 4+ as a dog 70 of 224 against 74.4; in the final week (the resting team's number) 82-77 | dead - the second line is right, the final week's too |

**NFL WEEK 18 IN ONE LINE:** SPORTS_FINDINGS had the final week's sides (10/31, 11/4, 12/28 S10, 12/30 S8); today
adds the total, the rematch and the re-rated number on 27 seasons - nothing to bet, nothing to cut: the NFL study dog's
gate (5+) and the floor's rules stand, the home dog still sits out the floor.

**What was wired:** two tracker leads, each with its other half, from the 1/1 games (`sports_leads.DAILY_1231_FROM
"2027-01-01"`, None = off; never read by the board):
- "NBA favorite play's pool, 'sharp money' a named reason (a LEAD)" / "... no 'sharp money' reason (the lead's
  control)" - judge the pair at 30 graded on the first line: 10+ points of ROI over the control = a Fable sizing read
  of the play; at or under = closed.
- "college hoops true road dog at a read of 3, the ratings back it (a LEAD)" / "... the studies alone (the lead's
  other half)" - read both when the road-3 play's own tag reaches its 40: the studies-alone line under -5% with the
  ratings line over 0 = the five checks for a road gate of 3 that asks the ratings part; anything else = closed.

**No weight, no size, no gate moved** - 72 cells, the two best are one-half or 48-play cells: a weight would be a
guess. The size tiers are untouched (½u / 1u / 2u / 3u as the 12/28 units study left them).

## 5. Switches

| switch | value | off |
|---|---|---|
| `sports_leads.DAILY_1231_FROM` | "2027-01-01" | None |
| `sports_data.UNREAD_WORDS_ONLY` | True | False |

Tests: `test_daily_1231_*` (two), above the runner block; the runner nulls `DAILY_1231_FROM` for the older tests.

## 6. NOT VERIFIED LIVE

- The four new tags log from the 1/1 games - nothing graded. On today's real legs (the date moved back by hand) they
  read: Nuggets -> the sharp-money lead, Marquette -> the ratings line, Lindenwood (12/30) -> the studies-alone line.
- The unknown-word count on the live pro pages (sports sites are blocked from this machine): the next run's lines
  should carry no '\`">' (the NFL page keeps 'Injured' - not a status a bettor can use).

## 7. Proposed CLAUDE.md bullet (NOT added - paste above "ONLY PRODUCTIVE STUDIES")

- 🏁 THE NFL'S FINAL WEEK IS PRICED, AND TWO LEADS FROM THE 1/1 GAMES (12/31 daily studies; results/studies/daily_1231/README.md; tests test_daily_1231_* (two)): (1) nflverse's 27 final weeks (1999-2025): the TOTAL (under 49.1% - a total under 40 went OVER 79-60, a watch, no play), the rematch (the team that lost the first meeting ATS 174-155, as a dog 46 of 138 against 47.1) and the number the market moved 4+ points between two meetings (246-256 ATS; in the final week 82-77) are all at the price - no Week 18 rule, weight or play; the home dog that week 28 of 91 against 31.9 is the built NFL home-dog floor rule's cell. Never re-run without new games. (2) TWO TRACKER LEADS, EACH WITH ITS OTHER HALF, never read by the board (sports_leads.DAILY_1231_FROM "2027-01-01", None = off): the NBA favorite play's pool with "sharp money" a named reason (30-6 on the rig against 22-12 without it in the same seasons - one half, and the rig's move runs to the close) - judge the pair at 30; the college hoops true road dog at a read of 3 by whether the read's ratings part backs it (11-7 against 10-20 on the studies alone, 48 plays, the halves of the whole slot flip) - read with the road-3 play's own judge at 40. (3) THE LEAD THAT CLOSED: the college hoops dog off a non-D1 tune-up, +4.1% at its 60 (the bar was +10%) - no +1 on the dog read, not re-studied. (4) A LOG COUNT IS A CLAIM TOO: the pro injury pages' "status words the reader does not know" counted each team's header as a man every run (sports_data.UNREAD_WORDS_ONLY - an unknown status has a letter in it).
