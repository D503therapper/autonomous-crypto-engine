# 12/15 - FABLE DECIDES THE OWNER'S OPEN DECISIONS

The owner, 12/15: **"What you need to do is you need to run Fable, and Fable makes the call on what makes us the most
money."** Every item on STATUS.md's "Open decisions" list and every "the owner's option" in the newest study READMEs
got one call, by one test: **what makes him the most money without betting losers, under his standing rules** (a
posted pick keeps its units, the -150 cap, the 5u max, no leans, one play a side, every finding a weight never a
trigger, and everything he already said NO to stays no).

No new study was run and no paid odds were pulled - every number below is from the study that left the item open
(named in the last column). Where an option earns nothing or is a coin flip the call is **leave it**.

**In one line: ONE THING WIRED - the hockey "2+ men out = no units" hold stays only when a key man is missing, from
the 12/16 games. ONE THING APPROVED FOR A JANUARY BUILD - the February league-leader spread play. EVERYTHING ELSE:
LEAVE IT, with the number that says so. No posted pick, price or units changed.**

Tests (two, in `sports_test.py`):
`test_decisions_1215_the_hockey_hold_stays_only_when_a_key_man_is_missing_from_the_12_16_games`,
`test_decisions_1215_what_fable_left_as_it_is_stays_as_it_is`.

## 1. Every call

| # | the open item | THE CALL | the money behind it | from |
|---|---|---|---|---|
| 1 | **The hockey "2+ men out = no units" hold** - weigh instead of hold | **CHANGED - WIRED from the 12/16 games.** The hold (and the "more banged-up team" hold) stays only when a top-3 ice-time skater, a top-3 point man or the #1 goalie is out / doubtful / questionable. Everyone else is weighed | the held dog wins exactly what its price says - 453 of 1,171 against 454.6 expected (-4.5% against -4.6% for every dog): the hold buys nothing. With its top ice-time men all in: 278 of 660 against 261.4, **+2.8%** where every dog is -4.6%. With a top ice-time man missing: 175 of 511 against 193.2, **-13.9%** - the half the hold KEEPS. Small favorites with 2+ out: 357 of 684 against 360.2. Every hockey replay the sizes stand on ran with no injury report, so the hold was taking out plays the replays count as winners - in the engine's best sport (34-15, +19.2u live since 10/25). It held 3 sides on 12/14, 2 on 12/11. Not replayed on the board - so it has a judge (section 2) | daily_1214 S1 |
| 2 | The altitude over at ½u until its judge | **LEAVE IT 1u.** | the rule 512-351, +13.1% (9 of 9 seasons, a point worse +8.0%); this season's rule games 17-10 at the close; our 11-11 is a 1-in-4 result if the study is right. Over the next 28 bets 1u makes +3.7u and ½u +1.9u if it is right; -1.3u against -0.6u if it is a coin. ½u gives up 1.8u to save 0.7u. Its judge at 50 (off under -5%) decides | weekly_1214 4(1) |
| 3 | The hockey Dog +100..+150 at ½u when its weighed read is under the price | **LEAVE IT 2u.** | 13-20, -12.3% on 33 replay plays; a random draw of hockey Dogs is as bad 16% of the time (the bar is 5%); live 2-4. If real it is about +2u a year; if noise it cuts the engine's best kind (the short hockey Dog 68-67 +10.9% outside the cell, 8-5 +9.0u live) to a quarter. Read again at the next Monday review with more rows | weekly_1214 4(2) |
| 4 | Football's "sharp money" off as a reason when the game week didn't move the price | **LEAVE IT.** NFL-only: leave it too | the replay board +0.9u a year on five plays in three seasons; in college the re-priced half does BETTER (+6.8% against -6.2%); the live picks it touches are 7-5; NFL-only is about one play a year. It is on no card. The NFL dog carrying it (45-103) is a lead for a daily run to tag | weekly_1214 4(4) |
| 5 | The hockey Dog +100..+150 at 1u | **NO - stays 2u.** | -3.5u a year on the replay, the same worst stretch | weekly_1207 7 / weekly_1214 5 |
| 6 | The ⭐ a pure label (no 2u raise) - the audit's option 6 | **NO - the 2u raise stays** (a Lock / Dog of the Day at +150 or shorter) | -5.1u a year; the raise's added units +15.6u on 28u, placebo 65 of 2,000; 9-2 where it fired in the "weak cell" | weekly_1214 5, star_1201 |
| 7 | The 🔍 hoops gap play 1u flat until its judge | **NO - 2u at a dog read of 6+ stays.** | -1.2u a year; 35 replay plays and 2 live ones can call it neither real nor dead (the 6+ band 7-5 +30.5%). Its judge at 50 (cut under -5%) decides | weekly_1207 6 |
| 8 | The suspension hold's off switch | **THE HOLD STAYS ON.** | it holds a side whose lineup is UNKNOWN (the owner's never-false-information rule); the play that built it was Fairfield +230 2u, lost without its top scorer and three more men. Nothing says the held sides win | daily_1206 |
| 9 | An NBA dog on its second night held until its report is in | **NO HOLD - the built -1 stays.** | at the close that dog is fair (356 of 1,012 against 354.7); the "only the ones whose top three play, at the close" version is +6.9u per 100 on 70 bets, unmeasured on the board's own dogs; the board's price is best at the post (+4.1% a bet at the post against +3.4% later - the 11/19 timing study) and the NBA needs its plays every day. The -1's tag judges it at 60 | daily_1201 S1 |
| 10 | A college football SPREAD unit play on the team off a win that didn't cover | **NOT BUILT.** | 53.9% covered on 1,318 against the 52.4% a -110 bet needs - +3.0%, a point and a half over break-even; a half point of line worse and it is gone, and a quarter of Kelly on it is under ½u. The season is over (bowls only). Its spread tag (judge at 60) reads it next fall | daily_1204 S4 |
| 11 | The skeptic's audit, option 1 - freeze new weights | **NO FREEZE on the daily run** (its board check finds real bugs every day) - but see 12 | the weights added since 11/19 have no live evidence either way; freezing costs nothing measurable and earns nothing measurable | skeptic_1206 |
| 12 | Option 2 - the higher bar | **YES - IT IS THE STANDING BAR** (the daily runs have used it since 12/6): a new weight must survive counted against EVERYTHING read that day; under it, a finding is a tracker lead and becomes a weight only at its judge | since 12/6: nine daily runs, 0-1 new weights a day instead of 1-3; the audit's count was 33 tags running their stated way against 29 the other - a coin | skeptic_1206 |
| 13 | Option 3 - beat-the-close in every quit rule | **NO as an automatic off; YES as a column** the Monday review already prints | kinds beat the close and lose (the blowout spot) and lose to it and win (the football Dog, 3-0; the exam-scan dogs 6-2 with the worst close record). On 276 bets it would have cut winners | skeptic_1206 |
| 14 | Option 4 - the altitude over to ½u | **NO** - call 2 | | |
| 15 | Option 5 - never size up the exam-scan dogs | **YES - they stay ½u flat** (already the 11/16 rule) | the same Kelly sizes dealt at random did as well 311 / 1,587 of 2,000 times | sizing_1115 |
| 16 | Option 6 - drop the ⭐'s raise | **NO** - call 6 | | |
| 17 | Option 7 - no replay records on cards as reasons | **LEAVE IT** - no money in it either way. The sell lines already carry no study win rate (11/22); the ⛰️ card's "499-342 since 2018" is a true count and the reason for the bet | | skeptic_1206 |
| 18 | Option 8 - leave the Lock, the spread stack, the dog slot and the hockey Dog alone to 50 graded | **YES.** | the stack 17-9, the slot 16-10, the hockey Dog 8-5 +9.0u at 2u - none at its sample | weekly_1214 |
| 19 | Table tennis - a 6-8 week paper test | **NO - not built.** | the model's sides beat their price on wins and still LOST -4.1% on 4,422 after the book's cut (~9.8c); the one lead is +6.3% on 372 from 2021, seven weeks, ~100 cuts read, and gone three points worse; books limit table tennis winners fast and the leagues have had fixed matches. A build and a daily scrape for a bet we could not get down | table_tennis_1205 |
| 20 | Boxing + UFC - paper-track the UFC age spot / save a daily price tape | **NO to both - not built.** | the UFC close beats every model on 6,580 fights; the age spot inside the -150 cap is +6.8% on 424 over fourteen years - about 30 bets a year, +1u a year at ½u if it is real. Boxing has no price history; a tape needs years before it can be studied | fights_1211 |
| 21 | The glass's spread weight "by the letter of its judge" (26-24 at its first 50 = off) | **IT STAYS.** | 174-190 on the 364 since (47.8% covered, -8.7%) - the fade is working on seven times the judge's sample | daily_1211 |
| 22 | The top-scorer term in the ½u spread stack | **IT STAYS (+0.03, both halves).** | the stack is judged whole - 17-9 live (65%) against a replay of 56%; the two halves (his team lost / won without him: +3.2% on 1,159 / -2.8% on 812) are 6 points apart at z 1.4 - not a proven split; taking the term out only adds plays on a side the study fades. The 12/14 tag reads the weak half at 60 | daily_1211, daily_1214 S2 |
| 23 | The NFL Lock ½u / the spread stack ½u / the 💎 at 2u | **STAY.** | the NFL Lock 9-6 on the replay - no Lock or 1u is 0.0u a year either way; a quarter of Kelly on the stack's 56% is ½u-0.7u; the 💎 at 3u is +2.7u a year for a worst stretch half again as deep (the 11/23 call) | weekly_1214 |
| 24 | The February league-leader play (11/12, "his call before February"): the HOME side across a league leader with a cushion on the road, a ½u spread play | **YES - APPROVED, A JANUARY BUILD** (section 3). Not wired today: it cannot fire before February (no team has 8 league games) and its card line has to pass the card check | ATS +11.4% on 470, covered 58.3% (train +10.4% 4 of 4 / held +12.2% 4 of 4, 8 of 8 seasons up, the leader's side z -4.7, a random set 0 of 2,000; the live code replayed two seasons +3.5% / +9.1% on 70 each). About 59 a season at ½u = **about +3.4u a season** | cbb10_1112 s10-s13 |
| 25 | Card labels with the edge size in words ("BIG EDGE - 3 UNITS" / "SMALL EDGE - ½ UNIT") - open since 10/16 | **NO.** | his own later rules closed it: a card never runs its own pick down (11/19, "Small swing" / "thin edge" words off), a 1u+ card never says a small bet's words (11/17), and no size is set by the edge any more (10/30) | CLAUDE.md |
| 26 | The other 10/16 leftovers (the Dog only with its own read over the price; the hockey fallback Dog under 6; MLB exam plays flat) and "no forced Locks" | **ANSWERED LONG AGO - off the list.** | the 10/23 plan / the 10/27 funnel (the own-read rule per sport), the 10/28-10/29 hockey audit (the fallback needs a score of 3+ and its own read 2+ over the market), the 11/16 exam-scan ½u flat, FORCE_LOCK False (10/2) | CLAUDE.md |
| - | The Odds API key (tennis, 401) | **NOT FABLE'S TO DECIDE** - it needs the owner's own key in the repo's secrets; Bovada's plain request is covering | | |
| - | The paper engine's pulls that name no branch (the crypto side) | **NOT A SPORTS DECISION** - left for the 8-hour crypto review | | |

Already his NO, not re-opened: the -150 raise (11/12), every ½u at 1u (11/17), the paid API card writer (11/24), the
3u 💎 (11/23 - his option stays his), flat Locks and dropping leans (10/16), buy-and-hold anything.

## 2. What is wired - 🏒 the hockey hold

`sports.NHL_HOLD_KEY_FROM = "2026-12-16"` (None = the old hold) · `nhl_key_men` · `nhl_hold_weighed` ·
`hurt(..., weigh=True)` · the candidate stamp `hurt_weighed`.

- **The rule.** For a hockey game on / after the 12/16 Pacific day, a side with 2+ regulars out (or 4+ questionable),
  or with 2+ more men out than the other team, loses its units ONLY when one of its **key men** is on the report as
  out / doubtful / questionable / day-to-day / on injured reserve. A key man = one of the three skaters with the most
  ice time a game (in 30%+ of the team's last 10 box scores), one of the three top point men over those games (the
  men the absence points already weigh), or the #1 goalie (the most starts).
- **Unknown = the old rule.** A team with no box scores on file keeps the hold exactly as it was. Baseball keeps it
  (never studied).
- **What does not move.** No read, weight, price or size. The side simply reaches the same Dog / runner-up / floor /
  favorite-value-play checks every other side does - the dog-score gates, the own-read rules, the named reason, the
  goalie rules, the 12/2 "-1, a top ice-time man sat the last game". A posted pick is untouched. The card's 🚑 header
  still names who is out.
- **The two-clean-reads memory (12/3)** lets a side go at once when the hold came off because of this rule (the men
  are still on the report - it is not "a clean read"); a real hold (a key man) keeps its memory as built.
- **The run log says it:** "🏒 units stay on <team>: missing <men> - none of them a top ice-time man, a top scorer or
  the #1 goalie (weighed, never a block - 12/15)".
- **THE JUDGE.** The 12/14 tracker tag "NHL dog the 2+ men out hold keeps off the board, its top ice-time men all
  played its last game (the hold's judge)" now logs the dogs the old hold would have kept off (it could not before -
  the tracker only ever saw the sides that were NOT held). **At 60 graded: -15% or worse against its prices = the hold
  comes back (`NHL_HOLD_KEY_FROM = None`); anything better = it stays and the question is closed.** The Monday review
  also reads the hockey plays that carry `hurt_weighed` against the ones that don't.
- **Why this one and not a study first:** the study exists (12/14 S1, 1,171 dogs, the held dog at its price, a
  price-matched set as bad 1,139 of 2,000 - i.e. nothing there), it is the rule football and the NBA already run, and
  it adds no kind of play, no weight and no size - it stops throwing away sides the engine's own checks would take.
  The honest limit: the study reads who sat the last game off the box, the hold reads the injury report, and it was
  not replayed on the board - which is what the judge is for.

## 3. Approved for a January build - the league-leader spread play

Not wired today (it cannot fire until February; nothing on the board changes before then). The plan:

1. In `sports.ncaab_spread_stack`, from the games of **2027-02-01**: `vs_leader_road` **+0.05**, `leader_road`
   **-0.05** (today they are ±0.03 on the spread RANK only, `ncaab_cbb10_spread_w`, and not in the stack). At +0.05 the
   home side is a ½u stack play on its own unless the stack's own fades on that side take it under - so it is still a
   sum of weights, it rides the stack play's cap (3 a night), its price limit (never worse than about -127), its
   pre-post checks and its record; no new plumbing.
2. A card line for the reason (the leg already carries "X are N games clear in first and on the road") in
   `sports_card_sell.sell_facts`, tagged reason-backed, re-derived on render from `leader_cushion` - written so it
   never praises the other side.
3. Its own judge on the tag that already logs it ("college hoops home side vs a league leader with a cushion,
   Feb-Mar"): at 60 graded, under 52.4% covered = the term goes back to the rank weight.
4. A regression test with the dated constant; the pin test that says the stack equals the rank weights gets the new
   term.

## 4. What the owner should expect to see

- **More hockey plays on nights when a team is missing depth guys.** A side that used to read "no units: missing two
  fourth-liners" now goes through the normal checks. A side missing its top defenseman, a top scorer or its #1 goalie
  along with another man is still held, exactly as before.
- **Nothing else moves.** The altitude over stays 1u, the hockey Dog stays 2u, the ⭐ keeps its 2u on a Lock or a Dog,
  the gap play keeps its sizes, no table tennis, no UFC.
- **In February:** a new ½u college hoops spread play on the home team hosting a league leader with a cushion, once
  the January build is in.

## 5. The proposed CLAUDE.md bullet (WRITTEN OUT HERE, NOT ADDED - paste above "ONLY PRODUCTIVE STUDIES")

> - 🏒 THE HOCKEY HOLD STAYS ONLY WHEN A KEY MAN IS MISSING, AND FABLE DECIDED THE OPEN LIST (12/15 - the owner: "you
>   need to run Fable, and Fable makes the call on what makes us the most money"; results/studies/decisions_1215/README.md;
>   tests test_decisions_1215_* (two)): (1) FROM THE 12/16 GAMES hockey's "2+ men out / 4+ questionable = no units"
>   hold and its "more banged-up team" hold apply only when one of the side's KEY men is on the report (out / doubtful /
>   questionable / day-to-day / injured reserve) - a top-3 ice-time skater, a top-3 point man or the #1 goalie
>   (sports.NHL_HOLD_KEY_FROM / nhl_key_men / nhl_hold_weighed, hurt(weigh=); None = the old hold); everyone else is
>   WEIGHED, never a block - football's 10/4 rule and the NBA's 10/28 rule. The 12/14 study: the held dog won 453 of
>   1,171 where its price expected 454.6; with its top ice-time men all in +2.8% on 660; with one missing -13.9% on 511
>   (the half the hold keeps). No box scores = the old rule; baseball keeps it. No read, price or size moves; a posted
>   pick is untouched. THE JUDGE: the tracker's "hold's judge" tag (the sides carry hurt_weighed) at 60 graded - -15%
>   or worse = the hold comes back. This replaces "Hockey / baseball (not studied yet) keep the 2+ out / 4+
>   questionable no-units rule" for hockey. (2) DECIDED "LEAVE IT", never re-opened without new games: the altitude
>   over 1u to its judge at 50; the hockey Dog +100..+150 2u (not 1u, not ½u under the weighed read); the ⭐'s 2u raise;
>   the 🔍 hoops gap play's 2u at a read of 6+; the suspension hold on; no hold on an NBA second-night dog; no college
>   football spread play off a win that didn't cover; football's "sharp money" reason as built; the glass and the
>   top-scorer term in the spread stack; no table tennis, no boxing / UFC paper test or tape; the skeptic's bar (a new
>   weight must survive counted against everything read that day) is the standing bar, beat-the-close is a column in
>   the Monday review and never an automatic off. (3) APPROVED, A JANUARY BUILD: from the 2/1 games the college hoops
>   home side across a league leader with a cushion on the road reads +0.05 in the ½u spread stack and the leader
>   -0.05 (ATS +11.4% on 470, 8 of 8 seasons), with its card line and a judge at 60 on its own tag.

## Limits

No new numbers were made today - every figure is the earlier study's and carries that study's limits (the board
replays at the closing price with no injury report; the hockey hold study reads box scores, not injury reports; the
leader play's cut was widened after its first look). The hockey change was not replayed on the board; its judge is
live. A call of "leave it" is a call on today's evidence - the tags and judges named above re-open one only at their
sample size.
