# 12/11 - BOXING AND UFC: WHAT THE ENGINE CAN KNOW, AND TONIGHT'S FIGHT

The owner, 12/11: "I want to train the engine on boxing and ufc run as many studies as possible gain all the knowledge
for the engine then give me breakdown on tonight's boxing match and the engines side".

Never studied before (SPORTS_FINDINGS.md had no boxing / UFC entry). Nothing here touches the board, a pick, a size or
the dashboard. No paid data, no Odds API credits, every request plain.

## THE NUTSHELL

1. **Tonight is Tyson Fury vs Anthony Joshua** - Principality Stadium, Cardiff, the vacant WBA (Super) heavyweight
   title, 12 rounds, on Netflix. The ring walks are about 1 AM Saturday in Cardiff = **about 5 PM Pacific tonight
   (Friday 12/11)**. Fury -170 / Joshua +145 at Bovada, -165 / +140 at BetRivers, 60-61 cents on Polymarket.
2. **THE ENGINE'S SIDE: NO BET.** The books make Fury about 60%. The only boxing rating we could build (world title
   bouts only) has the two dead even - which would read as "Joshua at +145 is the value" by about 9 points. We do not
   trust that: in the UFC, where we could test the same kind of read against 6,580 priced fights, a dog the ratings
   liked more than the price LOST (-3% at 10-20 points over, -22% at 20+). No studied angle fires on this fight (the
   two are 14 months apart in age, both fought in July, neither is off a knockout loss). If he wants a lean for fun:
   the market's side is Fury; our unproven number leans Joshua at the price. No units either way.
3. **UFC lines are sharp.** The close beats the open, our ratings and a fitted model - nothing built from results beats
   the closing price. Betting every side blind loses 6%; every DOG loses 9.5% (13% since 2020), every favorite 2.6%.
4. **One thing the UFC price does not fully carry: AGE.** The man who is 5+ years OLDER won 827 fights where the close
   expected 923. Betting the **younger man by 5+ years when he is the favorite**: 1,219 wins against 1,138 expected,
   **+3.2% on 1,672 bets** at the middle of the books (+2.9% in 2013-19 / +3.4% in 2020-26, 13 of 14 years up, a
   price-matched random set as good 1 time in 2,000, +1.7% a point worse; +6.1% at the opening line). Real, small, and
   it needs a decent price - at the worst book it is +1.4%.
5. **Boxing has no public price history we could reach**, so nothing in boxing is proven against a price. What we have
   is results: 7,276 world title bouts. Heavyweight title fights end early 65% of the time (71% since 2015).
6. **Can we bet fights?** Yes - Bovada and BetRivers both answer a plain request with boxing and UFC moneylines (and
   BetRivers the round / method props), Polymarket lists the big fights. The cut: UFC about 4% at Bovada, boxing 4% on
   the big fight and 6-7% on the rest; method props 15%+.
7. **Recommendation: no units, nothing on the board.** Paper-track the age spot on the UFC from the next card
   (section 9). For boxing, start saving our own price tape - without prices nothing can ever be proven there.

## 1. THE DATA - every source tried

The sandbox reaches GitHub only; everything else went through the repo's fetch_pages workflow (five runs on 12/11,
plain requests, saved under pages/). No source was worked around.

| Source | What happened |
|---|---|
| GitHub public repos (anonymous clone) | ANSWERED - all the history used (below) |
| ESPN core API - UFC events | ANSWERED (the 12/12 UFC card's event file) |
| ESPN core API - boxing leagues | 400 - no boxing there |
| ESPN boxing schedule story | answered empty (the page loads by script) - QUIET |
| Wikipedia direct (`Tyson_Fury_vs._Anthony_Joshua`) and through the Wayback Machine | ANSWERED - the fight page (12/8 snapshot), both men's pages, Wilder and Bakole |
| BoxingScene schedule, The Guardian boxing, BBC boxing, Google News RSS | ANSWERED - headlines only (dates, the fight week) |
| box.live schedule | 403 - refused, QUIET |
| Bovada `boxing` and `ufc-mma` feeds | ANSWERED - current moneylines (section 8) |
| BetRivers (Kambi `listView/boxing`, `ufc_mma`, and the fight's own `betoffer/event`) | ANSWERED - moneylines, draw-no-bet, rounds, method, round groups |
| Polymarket US (gateway search) | ANSWERED - Fury vs Joshua listed, 60 / 61 cents |
| Action Network scoreboard (`boxing`, `ufc`) | 404 - no such endpoint, QUIET |
| Pro Boxing Odds (proboxingodds.com) | ANSWERED the front page, the archive list and a search - fight NAMES only; the prices are not in the page text and the fighter pages need ids the page tool does not return. The one public boxing price archive we found, not readable with what we have |
| BestFightOdds archive | ANSWERED the archive front page (recent MMA events); the UFC history we need is already in the GitHub file below |
| sportsoddshistory.com boxing / UFC pages | 404 - the site is a Covers front now, no fight pages |
| betexplorer boxing | 404. oddsportal boxing results: the page shell only - QUIET |
| The Odds API | NOT CALLED (the tennis key's credits) |

History, all from public GitHub repos (commit pinned in build_ufc.py):

| File | From | What it is | Price |
|---|---|---|---|
| UFC fights | nlbair/ufc-data @a9c65430 (CC BY 4.0) | every UFC fight 2/16/2013 - 10/10/2026 off ufcstats: 6,743 fights, ages, height, reach, stance, the weekly rank, how it ended, the fight stats | **6,705** with BestFightOdds' opening line and the closing range across books (low / high for each man); 6,580 of them with a winner |
| UFC props | shortlikeafox/ultimate_ufc_dataset @31d29415 | UFC fights 3/2010 - 3/2026 | one closing moneyline, and for 5,848 fights the price of "wins by decision / KO / submission" for each man. Also used to warm the ratings up on 2010-13 |
| Boxing | Mykeil-tzul/ringrank @a468eefb (Open Boxing's world-title-bout archive) | 7,276 finished world title bouts 1912 - 11/2026: who, the result, the method, the round, the division | **none** |
| (looked at, not used) | FuriouStyles/boxing-odds | one week of boxing prices from March 2021, 56 fights, no results | - |

A compact copy of the UFC file is saved at `data/sports/fights/ufc_fights.csv.gz` (650 KB, CC BY 4.0 - credit
nlbair/ufc-data; the odds columns are BestFightOdds' as that file carries them). The other two files are re-downloaded
by `build_ufc.py`, not stored.

WHAT THE DATA CANNOT SAY (so nobody claims it later): a fighter's home country, a short-notice replacement, a missed
weight, the judges' names against a price, and anything about boxing prices. Those angles were NOT tested.

## 2. HOW IT WAS TESTED

- A fighter's facts are only what was true BEFORE the fight (fl.py walks the fights in date order; same-day fights are
  updated together). Ratings = Elo, K 32, warmed up on the 2010-13 fights.
- "Expected" = the closing price with the book's cut taken out (the middle of the closing range). "ROI mid" = betting
  at the middle of the books' closing prices; "worst book" / "best" = the two ends of the range; "open" = the opening
  line (clean only when the cell is a fact known at the open).
- The five checks before anything is more than a lead: both halves by time (2013-19 / 2020-26), most years up, a
  price-matched random set as good under 5% of the time (2,000 draws), still positive a point worse, the sample size.
- **Cells read: 184 in study_ufc.py + 63 in check_ufc.py = 247 UFC cells, about 30 boxing lines.** With 247 looks,
  a dozen cells at "2 standard errors" are expected by luck alone. Only the age gap (4.4) is past that.

## 3. UFC - THE TOLL AND THE LONGSHOTS (study_ufc.out S1-S2)

- The book's cut on a UFC moneyline: 5.6% at the open, **4.1% at the close** in the middle of the books (3.3% in 2013,
  4.7% in 2026 - it has gone UP), 6.6% at the worst book, 1.6% if you always took the best price of each side.
- Blind: every side -6.0%. **Favorites -2.6%, dogs -9.5%** (2020-26: favorites -1.1%, dogs -13.2%).
- By the closing price (the side's fair win chance):

| Side at | Bets | Won | Expected | ROI |
|---|---|---|---|---|
| 15-25% (about +300 to +570) | 1,072 | 166 | 221 | **-29.3%** |
| 25-35% | 1,933 | 561 | 587 | -8.2% |
| 35-45% | 2,382 | 965 | 952 | -2.5% |
| 45-55% | 1,982 | 991 | 991 | -4.4% |
| 55-65% | 2,382 | 1,417 | 1,430 | -4.7% |
| 65-75% | 1,933 | 1,372 | 1,347 | -2.1% |
| 75-85% (about -300 to -570) | 1,072 | 906 | 851 | **+2.3%** |
| 85%+ | 202 | 182 | 177 | -1.0% |

  The long dog is the worst bet in the sport (both halves, 1 year of 14 up). The big favorite is the mirror: +2.3% at
  the middle of the books, 12 of 14 years up, +1.1% a point worse - too thin to bet (and all of it past -150, the
  owner's rule).

## 4. UFC - THE CLOSE BEATS EVERYTHING (S3-S4, check_ufc C4)

- The line moves a median 5.2 points of win chance from open to close; 10+ points on 19% of fights. The close is the
  better forecast by a wide margin (log loss 0.605 against 0.624 for the open; a coin is 0.693).
- Following the money at the close pays nothing: the side the money came to by 10+ points, bet at the close, -0.9% on
  1,224; the side the money left -11.0%. Opening dogs at the open -10.8%, opening favorites at the open -3.8%.
- **Ratings alone are far worse than the price** (0.683). A dog the ratings like 10-20 points more than the close:
  -3.1% on 1,143. 20+ points more: **-22.0% on 808**. A big gap between our rating and the price means the price
  knows something, not that the price is wrong. (Same lesson as the team sports.)
- A fitted read (the close + ratings + age + reach + last result + stance), refit every January on everything before
  it, bets from 2017: log loss 0.6022 against the close's 0.6027 - a tie. Its bets 4+ points over the price: -1.6% on
  340. **No model edge.**

## 5. UFC - THE ANGLES (S5, check_ufc C1-C3)

About 45 facts, each as "all / as the dog / as the favorite". What matters:

**AGE - the one that survives.**

| The younger man by | Bets | z (wins vs expected) | ROI as the favorite |
|---|---|---|---|
| 0-2 years | 1,935 | +1.9 | -1.1% |
| 2-4 | 1,663 | +2.4 | -0.1% |
| 4-6 | 1,274 | +0.9 | -2.1% |
| 6-8 | 834 | +2.0 | +2.4% |
| 8-10 | 490 | +2.4 | +4.5% |
| 10+ | 386 | +2.4 | +4.0% |

- The OLDER man by 5+ years: 827 wins against 922.6 expected (z -4.3), -16.2% on 2,290, both halves, 0 of 14 years up.
- **The younger man by 5+ as the favorite: 1,219 against 1,137.7 (z +4.4), +3.2% on 1,672** - 2013-19 +2.9% / 2020-26
  +3.4%, 13 of 14 years up, placebo 1 of 2,000, a point worse +1.7%, two points worse +0.3%; worst book +1.4%, best
  price +5.1%. At the OPENING line (the younger man by 5+, the opening favorite) +6.1% on 1,580, 13 of 14 years, and
  the line then moves to him by 3 points on average - the market itself corrects toward it.
- Where it lives: 3-round fights (+3.9% on 1,513); in 5-rounders it is nothing (-3.6% on 159). Favorites at -150 or
  shorter (the band the engine may bet): **+6.8% on 424**, +4.6% / +9.2% by half, 10 of 14 years, placebo 6 of 2,000,
  a point worse +5.0%. It does not need the older man to be 35+ (under 35: +3.0%).
- It passes the five checks on paper. It is still a LEAD: one data set, no season outside it, 247 cells read, and the
  whole edge is 3 cents - one bad book eats it.

**Leads (interesting, not past the multiple-looks bar):**
- A dog who out-lands his opponents by 1.5+ significant strikes a minute more than the other man does: +10.4% on 431
  (+12.9% / +8.0%, placebo 8 of 2,000, +7.4% a point worse; z only +2.0).
- A dog on 5+ straight UFC wins: +14.6% on 166 (z +2.4, placebo 32 of 2,000).
- The champion as the DOG in his own title defense: 26 wins where the price expected 15, +62% on 39. Tiny.
- Ranked man against an unranked one +3.3% on 763; a 13+ cm reach edge as the favorite +4.8% on 343; a southpaw
  favorite against an orthodox man +1.8% on 950.

**Nothing there (the price has it):** a layoff of a year or more (z -1.6, a random set as bad 363 of 2,000), 18+
months, back inside 45 days, the UFC debut either way, off a knockout loss (z -1.8, placebo 278), knocked out 2+ times,
losing or winning streaks of 2-3, moving up or down a weight class, title fights, main events, 5-rounders, the
finisher against the decision man, the wrestler, women's fights, heavyweights, fights outside the USA, Brazil, the
no-crowd year. Every "dog" version of these loses 9-16% - that is the dog toll, not the angle.

## 6. UFC - HOW FIGHTS END, AND THE PROPS (S6, C5)

- 49.7% go to the judges, 32.5% KO / TKO, 17.8% submission - the same in both halves. Heavyweights finish 62%
  (KO 50%); women's strawweight goes the distance 65.5%. 5-rounders finish MORE (60%) than 3-rounders (49%).
- The favorite wins 65.8% of decisions and 68.2% of finishes; a split decision is a coin (52.6% on 662).
- The method props, bet blind (one book's price): "wins by decision" -3% to -36% by band, "by KO" -19% to -26%,
  "by submission" -6% to -45%. The dog's method props lose 16-48%. The only flat one is the FAVORITE by decision
  (-1.1% on 6,079; -4.6% / +2.4% by half). One cell reads +28% (KO at 10-to-1 or longer) with halves of -15% / +60% -
  that is a data oddity in the file, not a bet. **Stay off the props.**

## 7. BOXING - WHAT RESULTS ALONE SAY (study_boxing.out)

No price = no edge claim. From 7,276 world title bouts:

- A rating built on title bouts only calls the winner 66.5% of the time (889 bouts since 2000 where both men had 2+
  title bouts before) and is UNDER-confident (when it says 60-65% the man wins 74%) - it misses every non-title fight.
- How title fights end since 2000: 49% stoppage / 50% decision overall. **Heavyweight 65% stoppage on 135 (71% on 51
  since 2015)**, cruiserweight 57%, lightweight 42%. Heavyweight stoppages are spread across the rounds (48% by the end
  of round 6). Draws: 3.0% of title bouts, 2.9% at heavyweight.
- Win rates in title bouts (NOT against a price): the man who lost his last title bout against one who did not wins
  23%; stopped in his last 20%; 2+ years since his last title bout 19%; first title bout against a man with 5+ 19%;
  in a rematch the man who won the last meeting wins 67%. Useful as card facts, not as bets.

## 8. CAN THE ENGINE BET FIGHTS? (price_sources.out - read 12/11, about 22:35 UTC)

- **Bovada** answered plain for both sports: 21 boxing fights with a two-way price (cut 3.8% on Fury-Joshua, 6-7% on
  the rest), the UFC card at 3.4-4.1%. 40 markets on the big fight.
- **BetRivers** (Kambi) answered plain: boxing as a three-way (with the draw) and a draw-no-bet two-way (cut 3.9% on
  the big fight, 6.5-7.2% on the rest); UFC at 5-5.5% on the UFC card and 7-8% on the small shows; the fight's own page
  carries the distance, the rounds totals, the method and the round groups. Prices on small boxing fights sat untouched
  for days ("last moved" 12/1 - 12/8).
- **Polymarket US**: Fury 60 bid / 61 ask - a 1-cent market on the big fight, the cheapest price of the three.
- The method market on Fury-Joshua adds up to 117% - a 17% cut.
- Limits: unknown from here. Boxing outside the big fights is a low-limit market at every US book.
- Results for grading: UFC off ESPN's event file (answered); boxing has no clean feed we reached (Wikipedia's fight
  pages carry the card results the next day).

## 9. TONIGHT - TYSON FURY vs ANTHONY JOSHUA

Every fact below is off Wikipedia's pages as saved 12/8/2026 (pages/run2_001, run2_002, run5_001) and the books' feeds.

- **The fight:** vacant WBA (Super) heavyweight title, 12 rounds, Principality Stadium, Cardiff, Netflix. Ring walks
  about 1:00 AM GMT Saturday, the fight about 1:30 AM = **about 5:30 PM Pacific on Friday 12/11**.
- **Fury:** 36-2-1, 25 KOs. Born 8/12/1988 (38). 6'9", 85-inch reach, orthodox. Both losses to Oleksandr Usyk in 2024
  (split decision 5/18, unanimous 12/21). Retired, came back: beat Arslanbek Makhmudov on points 4/11/2026 (120-108
  twice, 119-109), stopped 46-year-old Mariusz Wach after 7 rounds 7/24/2026 in Thailand (weighed 265). Was knocked
  down by Francis Ngannou in 2023 and won a split decision. Said in the build-up he plans to weigh about 280.
- **Joshua:** 30-4, 27 KOs. Born 10/15/1989 (37). 6'6", 82-inch reach, orthodox. Losses: Andy Ruiz (TKO 7, 2019),
  Usyk twice (2021, 2022), **Daniel Dubois by knockout in 5 (9/21/2024)**. Since: knocked out Jake Paul in 6
  (12/19/2025), then a car crash in Nigeria 12/29/2025 that killed two of his team; came back 7/25/2026 and **was
  knocked down twice in the first round by Kristian Prenga, a 19-to-1 underdog, before knocking him out in the
  second** (weighed 251). Ben Davison is back as his trainer.
- **Same opponents:** both went 0-2 against Usyk (each lost one split, one unanimous). Wladimir Klitschko: Fury on
  points 2015, Joshua TKO 11 in 2017. Dillian Whyte: Fury TKO 6 (2022), Joshua TKO 7 (2015). Otto Wallin: Fury on
  points (2019), Joshua in 5 (2023). Ngannou: Fury a split decision off the floor, Joshua KO 2.
- **Joshua has won in this building twice** (Carlos Takam 2017, Joseph Parker 2018).
- **Weigh-in:** it happened Thursday (the headlines say "heated"); the weights are NOT verified from anything we could
  read - none quoted.
- **The price (12/11, 22:35 UTC):** Bovada Fury -170 / Joshua +145. BetRivers three-way Fury -157 / draw +1700 /
  Joshua +143; draw-no-bet -165 / +140. Polymarket Fury 60-61 cents. With the cut out: **Fury about 60%, Joshua about
  40%.**
- **The props (BetRivers):** goes the distance +165 / does not -225. Fury by KO +133, Fury by decision +325, Joshua by
  KO +215, Joshua by decision +650, draw +1600.

**THE ENGINE'S READ**

- The rating (title bouts only, study_boxing B4): Fury 1568, Joshua 1563 -> Fury 49-53% depending on the speed. A
  coin. The price needs 63% for Fury at -170 and 41% for Joshua at +145.
- On paper that is Joshua +145 by about 9 points. **We do not bet it:** the rating is thin (it has never seen
  Makhmudov, Wach, Paul or Prenga - none were title fights), it is unproven against any boxing price, and the one place
  we could test "the rating likes the dog more than the price does" - the UFC - it lost.
- The studied angles: age gap 14 months (needs 5 years) - nothing. Layoff - both fought in July - nothing. Off a
  knockout loss - no (Joshua's was two fights ago; and that angle was nothing in the UFC anyway). Reach - Fury by 3
  inches, under what mattered. A favorite at about 60% is the most ordinary bet there is (-4.7% blind in the UFC).
- The distance: the books say about 65% it ends early; heavyweight title fights since 2000 ended early 65% (71% since
  2015). In line - no edge. The draw at +1700 pays less than the 3% history (fair is about +3300). The method market
  carries a 17% cut.
- **THE HONEST SIDE: NO BET.** Lean, no units: the market has Fury; our unproven number leans Joshua at +145.

**The other heavyweight fight on the card - Deontay Wilder vs Martin Bakole** (Bakole -210 Bovada / -235 BetRivers):
Wilder was born 10/22/1985 (41), Bakole 6/1/1993 (33) - Bakole is the favorite AND the younger man by 7+ years, the one
spot that held up in the UFC. That is a UFC finding, never tested in boxing, and -210 is past the owner's -150 rule.
No bet - said only because it is the one studied angle that fires anywhere on tonight's card.

## 10. WHAT TO DO NEXT (the owner's calls - nothing wired)

1. **Paper-track the UFC age spot** from the next card: every 3-round UFC fight where the favorite is 5+ years younger,
   at -150 or shorter, at the better of Bovada / BetRivers' posted price, a paper bet. Judge at 100 graded: under +2%
   = dead. About 30 a year at -150 or shorter, so the wider version (any favorite to -300, about 90 a year) runs
   beside it as the check. Second paper lead: the out-landing dog, judged at 60.
2. **Start a fight price tape**: once a day save Bovada's and BetRivers' boxing and UFC boards (two plain requests).
   In six months we own opening and closing boxing prices - the thing nobody publishes - and boxing can be studied
   for real.
3. **No boxing play of any kind** until that tape exists. A breakdown of a big fight with "no bet" is the honest
   product for now.
4. Do not re-study UFC or boxing without NEW data: a boxing price history, the fight tape, or a UFC season after
   10/2026.

PROPOSED CLAUDE.md BULLET (not added - the file is the owner's):

> 🥊 FIGHTS ARE BREAKDOWNS, NOT PLAYS (12/11 - boxing + UFC; results/studies/fights_1211/README.md): UFC closing
> lines beat every rating and model we built (6,580 priced fights 2013-26); the one thing the price under-reads is age
> - the favorite who is 5+ years younger +3.2% on 1,672 (both halves, 13 of 14 years, placebo 1 of 2,000) - a PAPER
> lead, judged at 100 graded. Boxing has no public price history: no boxing read is proven, a boxing card gets a
> facts breakdown and "no bet" until our own price tape says otherwise. Never a fight on the board, never units,
> without the owner's word.

## FILES

- `build_ufc.py` - clones the three public repos at their pinned commits (FIGHTS_CACHE).
- `fl.py` - the walk-forward features, the cell / line / placebo helpers.
- `study_ufc.py` / `.out` - the toll, the bands, open vs close, ratings vs the price, the angles, how fights end.
- `check_ufc.py` / `.out` - the five checks on the leads, the fitted read walk-forward, the method props.
- `study_boxing.py` / `.out` - the title-bout rating, how title fights end, tonight's two ratings.
- `price_sources.py` / `.out` - what Bovada / BetRivers / Polymarket showed on 12/11.
- `pages/` - the five fetch_pages runs (the books' feeds, the Wikipedia pages, the headlines).
- `data/sports/fights/ufc_fights.csv.gz` - the compact UFC file (CC BY 4.0, nlbair/ufc-data).
