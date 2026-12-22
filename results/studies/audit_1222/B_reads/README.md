# 12/22 - THE FULL ENGINE AUDIT, PART B: THE READS AND THE WEIGHTS

Analysis only. No engine code, rule file, status file or findings file was touched; nothing was pulled (no paid odds,
no request left the machine). About **1,380 cells** were read across the eight scripts, so a single cell needs about
z 3.5 to stand by itself - everything below says its z, its halves and its placebo, and what is only a lead.

**The rigs (on disk, never the repo):**
- `alib.py` ROWS - the replay board's candidate rows (dogs_1117/funnel6.py + the dogs_1217 chunk): every MONEYLINE
  side of every board day 10/1/2023 -> 12/15/2026 as today's code reads it, at the CLOSING price, no injury reports,
  with the dog score, what each fact was worth in it (`parts`), the hoops dog read and its parts, the weighed favorite
  read, and the play the board made of it. 51,792 graded sides.
- `alib.py` STACK - the college hoops spread sides (daily_1217/funnel7.py), 2021-22 -> 12/16/2026, 41,558 sides.
- Live: `pick_journal.json`, `lead_tracker.json`, the game files (read only).
- train = the 2023-24 and 2024-25 seasons, held = 2025-26, **NOW = this season (7/1/2026 on) - the only games no
  weight was fit on.** The weights were built in October-December 2026 on studies that read train AND held, so
  "held" is not clean; NOW is, and it is small.
- Two things the replay cannot see: it bets the close (the board bets 8 AM), and a line-move weight ("the money left
  it since the open") reads open -> close there and open -> 8 AM live.

## THE ANSWER, PLAIN

1. **Only one read is sharp everywhere it is used: hockey's weighed read (the dog score / the weighed favorite).**
   Its gap to the close is worth a full point of win chance a point in train, held AND this season (slope +0.98 /
   +1.01 / +1.39, z +8.2 on 8,100 sides); the dogs over its gate are 179-162, +19.3% (4 of 4 seasons, this season
   24-18), a random 341 hockey dogs as good 0 of 2,000.
2. **The raw ratings read still knows nothing in any league** (slope -0.15 .. 0.00; log-loss 60-620 worse than the
   close). **The own / blended read adds nothing in the NBA, the NFL or college football** (slopes -1.1, 0.0, -0.4)
   and in college hoops it stopped: +0.76 on train, +0.13 held, -0.17 this season.
3. **Outside hockey the study weights have not shown up this season.** The weighed read's slope NOW: NBA +0.37
   (z 0.7), NFL -0.47, college football -0.20 on 1,838 sides (it was +0.62 / +1.10 before), college hoops +0.10
   (was +0.67 / +0.30). In football the read also got LOUDER this season - its average gap to the close is 4.8 points
   against 2.4-2.8 before - and the dogs it likes lost: college football dogs it reads 1-6 points over the close are
   33-84 this season, NFL ones 10-22.
4. **Dead weight, named** (section 2): the NBA "money ran away" -4 (fires on 45% of NBA dogs, 494-929 where the close
   expected 494.6), the NBA "off a 15+ win" -2 (the WRONG WAY: 179-250 against 158.0 expected), the hockey hot dog -2
   (noise on the replay, a fade that is WINNING live, 15-10), the hockey rested-dog-vs-back-to-back +3 at the close
   (103-139 against 99.4 - nothing), college football's conservative / fast coach -2 (wrong way), and the NFL dog
   score as a whole (no direction on the seasons it never saw).
5. **The gates are mostly in the right place; the scores under them are the issue.** Hockey 6: just over +20.5%
   (4 of 4), just under +2.7%. The value play's 1-point edge: 0-1 point -8.6% on 239, 1-2 points +11.2% on 173
   (4 of 4). The Lock's 56% on the blend sorts nothing by itself (56-57%: -8.8% on 332). The NFL gate (8) has let 5
   dogs through in three seasons.
6. **December is mostly the bounce, not a broken read:** live moneyline picks in December 20-28 where their prices
   needed 21.9 (z -0.6); the units (-12.3u) are the 2u plays losing. On the replay every hockey dog in December is
   33-68 where the close expected 39.7 - the whole hockey dog market ran cold, the board's were 6-9 against 7.2.

## 1. CALIBRATION (`s1_calibration.py/.out`, 314 cells)

Slope b of (won - close) on (read - close): 1 = the gap is all true, 0 = it knows nothing.

| league | read | all (z) | train | held | NOW | log-loss vs the close NOW |
|---|---|---|---|---|---|---|
| hockey | raw ratings | -0.15 (-1.6) | -0.05 | -0.25 | -0.35 | worse +98 |
| hockey | own | +0.83 (+2.5) | +0.64 | +0.53 | +2.51 | better -22 (gap is 1 pt) |
| hockey | **weighed** | **+1.05 (+8.2)** | +0.98 | +1.01 | **+1.39 (z +4.0)** | **better -77** |
| NBA | raw | -0.10 | -0.09 | -0.04 | -0.34 | worse +258 |
| NBA | own | -1.09 (-1.2) | -0.89 | -1.08 | -3.85 | worse +3 |
| NBA | weighed | +0.49 (+3.3) | +0.43 | +0.65 | +0.37 (z +0.7) | worse +11 |
| NFL | own | -0.01 | +0.21 | -1.33 | +1.30 | better -15 |
| NFL | weighed | +0.36 (+1.2) | +0.55 | +0.77 | **-0.47** | **worse +58** |
| college football | own | -0.37 (-2.0) | -0.56 | +1.15 | -0.45 (z -2.1) | worse +104 |
| college football | weighed | +0.11 | +0.62 | +1.10 | **-0.20 (z -1.2)** | **worse +172** |
| college hoops | raw | 0.00 | +0.03 | -0.05 | -0.01 | worse +148 |
| college hoops | own | +0.50 (+5.2) | +0.76 | +0.13 | -0.17 | better -2 |
| college hoops | weighed (dog score) | +0.51 (+8.2) | +0.67 | +0.30 | +0.10 | worse +21 |

(log-loss x 10,000; "weighed" = favorites' w_p, dogs' close + dog score.)

**Where it is over-confident** (the read's gap binned, dogs +100..+350):
- Hockey weighed: every bin lines up - read 6+ under the close 257-566 against 302 expected, read 6-10 over 180-163
  against 144.5 (+19.6%; NOW 24-19). **Not over-confident.**
- NBA weighed: read 1+ over the close 138-176 against 114.8 over the whole rig; **this season 11-23**.
- NFL weighed: read 3-6 over 39-69 against 39.1 expected (the read expected 43.9); this season 2-10.
- College football weighed: read 1+ over 158-259 against 152.3 expected - nothing in three seasons, and this season
  50-109 where the read expected about 64.
- College hoops own read: 3-6 UNDER the close 697-1,828 against 731 expected (the read expected 636 - too low);
  1-3 over 311-370 against 303.5 (the read expected 315) - flat. The own read's gap is not a bet either way.
- **Live** (`s5_live.out`): moneyline picks whose OWN read sat 8+ points over the price are **3-14, -10.1u** (the
  price needed 6.9 wins, the read claimed 9.3) - the 🔍 gap plays; own read 0-2 points over 25-12; 4-8 over 30-32.
  The read's claimed edge does not order the live picks.

## 2. EVERY WEIGHT (`s2_dog_parts`, `s2c_stack`, `s2d_favs`, `s7_trim`, `s8_checks`, `s5_live`)

**The direction test** - on the dogs a part LIFTS, do they win more than the close says; on the dogs it CUTS, fewer?
dir z over every dog +100..+350 it fires on; "unseen" = held + NOW for a part judged on train alone (`s7_trim`).

### Hockey (3,989 dogs) - the score is sharp; three parts are not

| part (points) | fires | lifted | cut | dir z all / train / held / NOW | verdict |
|---|---|---|---|---|---|
| shots gap (±3) | 2,875 | 468-539 exp 423.4 | 654-1,214 exp 709.2 | +3.8 / +2.5 / +2.2 / +2.1 | **KEEP - the best weight on the board** |
| the money left / came (−4 / +2) | 2,269 | 282-350 exp 265.3 | 605-1,032 exp 638.6 | +2.2 / +0.6 / +2.3 / +1.1 | KEEP (live tag 31-68, holding) |
| goalie form edge (key_edge) | 2,185 | 598-817 exp 553.2 | 298-472 exp 312.2 | +2.6 / +2.3 / +1.7 / -0.3 | keep |
| puck luck (pdo) | 2,220 | | | +2.2 / +2.3 / +0.4 / +0.7 | keep |
| both lost their last (+3.5) | 953 | 418-535 exp 376.0 | | +2.8 / +2.1 / +2.1 / +0.1 | keep |
| tired vs rested (−3) | 538 | | 172-366 exp 203.4 | +2.8 / +2.9 / +0.2 / +1.8 | keep |
| puck_sloppy (−1), vs slumping goalie (−2), out-shot 40+ (−2), out-hitting (+2), fav off an OT loss (+2) | 96-1,004 | | | +1.7 .. +2.1 | keep |
| **hot dog, 3+ wins (−2)** | 363 | | 148-215 exp 149.3 | +0.1 / +1.1 / -0.7 / -0.6 | **NOISE; live tag 15-10, +31.6% - a fade that is winning. CUT** |
| hot goalie / stars (−1..−3, hot_key) | 355 | | 137-218 exp 140.6 | +0.4 / +1.0 / -1.2 / +0.7 | noise |
| **rested dog vs a back-to-back favorite (+3)** | 242 | 103-139 exp 99.4 | | +0.5 / +0.3 / +1.0 / -0.8 | **NOISE at the close** (NOW 8-16) |

- Out of sample (`s7_trim`): the study points' slope on held + NOW is **+1.25 (z +4.5)**; NOW alone +1.33 (z +2.7).
- The back-to-back spot (`s8_checks` 5): gated hockey dogs WITHOUT it 145-126, +22.1% (4 of 4 seasons); with it
  34-36, +8.7%; the dogs over the gate ONLY because of the +3 are 16-18. The 💎 max play's cut (the spot + score 8+)
  is 18-12 on the rows it was found on - its strength is the 8+, not the spot.
- **STUDY_CAP hides a dose in hockey** (`s6_cap`): the cap binds UP on 8% of hockey dogs. Among the gated dogs the
  UNCAPPED stack at 9+ is **63-41, +36.8%** (train +42.6% / held +43.4%, 3 of 4 seasons, a point worse +33.7%, a
  random 104 gated dogs as good 54 of 2,000) against 116-121, +11.6% under 9 (train +1.9%). The Dog of the Day at
  9+ is 44-31, +32.6% (4 of 4); **under 9 it is 79-100, +0.9%.** On the 35 days two gated dogs differ on it, the
  bigger uncapped stack went 23-12 and the board's pick 16-19. **HONEST: the weights were fit on these seasons - a
  sum of fitted weights always shows a dose in sample - and this season the 9+ dogs are 5-7 while the under-9 are
  19-11.** A lead with a tie-break in it, not a size.
- The cap binding DOWN (24%): 288-688 against 362.6 - those dogs really are bad; the cap costs nothing there.

### NBA (3,145 dogs) - half the weights are noise and the biggest one is

| part (points) | fires | record | exp | dir z all / train / held / NOW | verdict |
|---|---|---|---|---|---|
| **the money ran away (−4)** | 1,423 (45%) | 494-929 | 494.6 | +0.0 / -0.2 / +0.6 / -0.5 | **NOISE at the close - the biggest weight on the NBA board** |
| **off a 15+ win (−2)** | 429 | 179-250 | 158.0 | **-2.1** / +0.3 / -2.6 / -2.8 | **WRONG WAY** (unseen z -3.6) |
| low total (−2) | 743 | 264-479 | 261.5 | -0.2 / +1.0 / -1.7 / -0.1 | noise, wrong on held |
| scored 130+ last (−2) | 288 | 107-181 | 104.8 | -0.3 / +1.1 / -1.1 / -1.3 | noise |
| 3+ win streak (−2), hot stars (−3), rest (−2), rested vs b2b (+3), we won / they lost (−2) | 196-577 | | | -0.4 .. +0.9 | noise |
| spread gap (+2) | 510 | 225-285 | 191.9 | **+3.1** / +1.6 / +3.0 / +0.3 | **KEEP** (unseen +2.6) |
| 12+ game slate (+2) | 508 | 203-305 | 179.6 | +2.2 / +1.1 / +1.7 / +1.5 | KEEP (live 31-43, +17.7%) |
| favorite off a comeback win (+2) | 84 | 42-42 | 29.2 | +3.0 / +1.6 / +2.5 / +1.2 | keep |
| off a blowout loss (+5) | 106 | 48-58 | 39.2 | +1.8 | keep |
| shuts the paint (+1) / faces one (−1) | 1,020 | | | +2.0 / +1.8 / +1.1 / -0.1 | keep (live 11-15 +16% / 8-22 -27%) |
| the market faded it (−2), close wins (−3), lost a man (−2) | 184-717 | | | +1.2 .. +1.9 | ok |

- **The pick test** (`s8_checks` 1-2): the three (money ran away, off a 15+ win, low total) keep 41 dogs under the
  Dog gate that went **25-16, +56.4%** (z +3.2, 4 of 4 seasons) and 179 dogs under the NBA floor's 0 that went
  **79-100 against 63.4 expected, +23.9%** (train +21.7% / held +22.1% / NOW 9-10, 4 of 4 seasons; a random 179 NBA
  dogs as good 141 of 2,000). Over the gate today 32-34, +18.8%; without the three 57-50, +33.2%.
- **Out of sample** (`s7_trim`): drop what was noise on TRAIN alone (the money ran away, off a 15+ win, rest, hot
  stars, last year's record, the favorite's trip, a losing streak, a rating edge) and the study points' slope on the
  seasons the cut never saw goes **+0.45 (z 1.5) -> +0.97 (z 2.5)**; the dropped parts by themselves -0.06.
- STUDY_CAP binds DOWN on **31%** of NBA dogs - the -4 stacking with -2s - and UP on 1%.
- Live: "NBA dog, 10/21 dog score +4 or more" **4-12**; "-4 or less (fade)" 28-53 (the base). The NBA score is not
  sorting dogs this season; the NBA floor is 9-20 on this season's replay and 6-12 live.
- The caveat on the -4: live it reads the open -> 8 AM move, the replay the open -> close. The NBA has no tracker
  tag for it (hockey's twin does and holds). Its own study was at the morning price.

### NFL (813 dogs) and college football (1,521)

- **NFL: no part shows direction.** The fades (−3.2 a dog, 263): 94-169 against 92.6. The 4th-down gap (479): flat.
  "We lost, they won" (−3): flat, and this season the wrong way. Study points' slope on the unseen seasons +0.14
  (z 0.2), NOW -1.19. Live NFL dogs 1-7. Three seasons is thin for the NFL - but nothing here says the score sorts.
- **College football: two parts are real** - interception-unlucky (+2: 97-124 against 77.7, z +2.8, unseen +1.7)
  and the blowout-loss overreaction (z +2.1). **One is the wrong way**: the conservative / fast coach −2 (53-55
  against 39.7 expected, z -2.7; train -2.4, unseen -1.5). The fades (497), the records, the bye (+2: unseen +0.1),
  off a 17+ win, the .700 dog: noise. The football check "the no-vig close + the score's study part" leans on these.

### College hoops

- **The dog read** (`s3_gates` 2; 7,409 dogs with a read): the weights part at +2 is 509-706 against 442.0, +11.3%
  (4 of 4 seasons); ratings backing (+2 / +4) +5.8% / +17.3%; every Jan-Mar "bad fact" runs -8% to -14% (direction
  right, none past z -2); defense-first +11.9% (NOW 7-15); the hot-from-three road dog was train only (held +11.5%).
- **The spread stack, term by term** (`s2c_stack`; cover %, break-even 52.4%):

| term (weight) | alone, all | A (2021-24) | B (2025) | NOW | verdict |
|---|---|---|---|---|---|
| off a tune-up vs a team off a D1 game (+0.02) | 515-402, 56.2% | 54.8% | 56.1% | **60.2% (115-76)** | the strongest term, getting stronger |
| across a team lucky from three (+0.02) | 1,068-890, 54.5% | 54.9% | 54.1% | 52.7% | real |
| the glass (+0.02) | 1,061-944, 52.9% | 53.8% | 49.8% | 53.6% | thin |
| across the hot-ATS side (**+0.03**) | 995-943, 51.3% | 51.6% | 49.8% | (11) | weak alone |
| across a top scorer who sat (**+0.03**) | 319-311, 50.6% | 52.0% | 47.4% | (24) | nothing alone |
| own side lucky from three (−0.02) | 1,206-1,384, 46.6% | 46.3% | 46.9% | 48.0% | holds |

  **The two biggest weights (0.03) are the two weakest terms by themselves; the two 0.02 terms are the strongest.**
  Inside the pool it washes out: the pool is 784-595, 56.9% (A 56.8% / B 56.6% / NOW 22-15), 3 weights 63.4%,
  sides in only because of the top-scorer term 238-205 (53.7%), the pool with that term at zero 588-437 (57.4%;
  A 57.7% / B 55.4%). 12/17 closed "the top-scorer term stays" on this same rig - this is the same answer seen from
  the sizes, not a new study: the term is the pool's weakest leg and still over break-even.
- Double-counting: across-lucky-three and across-hot-ATS fire together 1.86x chance (999 sides) - one fact said
  twice (the other team has been running hot) - and together cover 54.4%, the same as lucky-three alone (54.5%).
  They make +0.05 by themselves: 313-251 (55.5%), the biggest single group in the pool (the 12/20 "regression pair").
  Top-scorer + the glass fire together 1.63x chance and cover 52.4% (99-90).
- **The favorite's weighed read** (`s2d_favs`): the fade side works everywhere - hockey lift −3 or worse 97-113
  against 114.6; NBA −1 or worse 112-131 against 132.9; hoops at the −4 cap 487-540 against 543.2 (-14.0%, every
  period). FAV_CAP binds on 38% of college hoops small favorites, all of it DOWN, and those lose - the cap is not
  costing anything. Keep.

### The live tracker (`s5_live.out` b - 116 tags with 25+ graded, against the posted price)

Fades holding: the hoops slight favorite the efficiency read is 3+ under 84-103 against 102.4 (z -2.7); the small
favorite the weighed read is 2+ under 152-166 against 174.0 (z -2.5); the football dog the re-based check drops
12-51; the hoops dog on a 5+ skid 5-26; the NHL dog the money left 31-68; the NHL dog vs a slumping goalie 29-56.
**Fades that are WINNING: the NHL dog on a 3+ win streak 15-10 (+31.6%), the NBA dog 4+ possessions faster 17-21
(+32.9%), the college favorite off a loss 34-18, the NBA dog whose favorite has a soft next game 28-45 (+10.2%).**
The stack live 35-23.

## 3. THE GATES (`s3_gates.py/.out`, 278 cells; `s8_checks`)

| gate | just under | just over | verdict |
|---|---|---|---|
| hockey dog score 6 | 5-6: 39-50, +2.7% · 4-5: 47-49, +16.7% (4 of 4) | 6-7: 151-134, +20.5% (4 of 4; NOW 19-13) | right place. Gate 4 would be 265-261, +16.0% - more plays, same bet, not a case to move |
| NBA dog score 4 | 3-4: 19-35, -3.1% | 4-5: 15-7; all over 32-34, +18.8% (NOW 1-6; placebo 156 of 2,000) | 66 dogs in three seasons - the gate cannot be judged; the score under it is the problem (section 2) |
| NFL dog score 8 | 7-8: 0-5 | 8+: 1-4 | shut - 5 dogs in three seasons |
| college football 4 | 3-4: 4-8 | 4+: 36-36, +27.9% (placebo 86) | fine, small |
| hoops dog read 4 (road 3) | read 1-2: 261-360, +10.1% (4 of 4) · 2-3: 229-280, +20.0% (NOW 20-35) · 3-4: 67-66, +19.7% (4 of 4) | 4-5: 50-46, +27.0% · 5-6: 14-15 · 6-7: 10-15 · 7+: 9-5 | not too loose. No dose past 4 (12/18's answer again). The read is positive from 1 up in sample; this season's road dogs at 2-3 are 10-23 - not a case to loosen |
| stack +0.05 | +0.04 from two 0.02 weights: 268-221, 54.8%, +4.7% (a point worse +2.7%; 4 of 6 seasons over break-even; a random 489 sides as good 25 of 2,000); "the glass + tune-up" inside it 49-51 | +0.05: 632-487, 56.5% · +0.06: 71-64 · +0.07 up: 81-44 | right place; the +0.04 pairs are thin |
| the value play's 1-point edge | 0-1 pt: 125-114 against 130.9, -8.6% (train -8.7% / held -4.6% / NOW 13-16) | 1-2 pts: 110-63 against 94.5, +11.2% (4 of 4) | **right place** |
| the Lock's 56% (the blend) | 55-56%: 189-165, -6.7% | 56-57%: 175-157, **-8.8%** · 57-58%: -0.9% · 58-60%: +2.9% (4 of 4) · 60%+: +13.0% (4 of 4) | the blend's 56% sorts nothing until 58%; the Lock's OTHER checks do the work (the board's Locks 149-93, +5.3%) |

- **The hockey Lock** (150 of the replay's 242 Locks): 85-65 against 83.9 expected, **-3.2%** (train -6.6% / held
  +6.3% / NOW 4-5); on the road 50-48, -12.7% (down in all three periods), at home 35-17. With the weighed read
  under 1 point over the price 33-32, -13.1%; 1+ points 52-33, +4.5% (not a rule: z -0.8, and across every sport's
  Locks the under-1-point ones are as good as a random draw 570 of 2,000). What separates a hockey favorite is the
  weighed read over the price by 1+ at ANY blend: 159-94, +9.7% against 773-671, -6.0% under it - which is the hockey
  favorite value play (27-8 on the replay; live hockey favorite picks 16-3).
- The NBA floor (score 0+): 88-100, +11.7% before; **this season 9-20, -27.3%**, live 6-12 at 18 of its 20.
- The NBA favorite play: 50-19 on the replay but ONE play in this season's 2½ months - it has stopped firing.

## 4. WHAT THE READ DOES NOT LOOK AT (`s4_ignored.py/.out`, 94 cells - first reads, none in the findings file)

- **The NFL dog facing a team with a top record** (65%+ won, both teams 5+ games in): **58-164 where the close
  expected 76.8 (z -2.7)** - facing 75%+ 30-87, -31.4%; 65-75% 28-77, -25.3%; train / held / this season all down
  (31-81 / 18-50 / 9-33). Facing a team under 65% the NFL dog is 116-187 against 109.3. Three seasons, one of ~1,380
  cells - a LEAD, and the nflverse closes 2006-26 can settle it without a new pull.
- **The bad team at a good one** (a dog under 40% facing a 65%+ team, 10+ games in): NBA 30-93 against 36.1, NFL
  14-49 against 19.9, college hoops 60-157 against 66.4, college football 13-34 against 14.5 - together 117-333
  against 136.9 (z about -2.0); hockey the other way (41-61 against 34.9). A lead in four sports, not hockey.
- The hockey board's own dogs do NOT lose facing good teams (23-19, +37% facing 65%+).
- The college mismatch at a short price (a dog +100..+150 rated 100+ points under): at its price (376-488 against
  369.2). Nothing.
- **The close against us is not a signal**: board picks the money LEFT by 2+ points went 79-65, +25.4%; the ones it
  came to by 2+ 302-252, +11.2%. Live: beat the close by 1+ 31-36; the close beat us by 1+ 15-15.

## FOR THE WIRING - what the evidence supports (weights only; no pick, price or size touched here)

| # | what | evidence | bar |
|---|---|---|---|
| 1 | **NBA: take the "off a 15+ win" −2 off** | 179-250 against 158.0 (z +2.1 the wrong way); judged noise on train, then z -3.6 on the seasons it never saw; NOW 22-14 | clears as a CUT (it only ever lowered a read) |
| 2 | **NBA: the "money ran away" −4 -> off or −1, with a tracker judge** | 494-929 against 494.6 on 1,423; noise on train and on unseen; with #1 and the low total it keeps 79-100 (+23.9%, 4 of 4 seasons) under the floor and 25-16 under the gate; cap binds down on 31% | at the close yes; live it reads open -> 8 AM, which this rig cannot see - a judge tag is the honest step |
| 3 | **Hockey: the hot dog −2 off** | replay 148-215 against 149.3; unseen dir z -0.9; live 15-10, +31.6% | three sources agree it is not a fade |
| 4 | Hockey: the rested-dog-vs-b2b +3 is nothing at the close | 103-139 against 99.4; over the gate only because of it 16-18; gated without the spot 145-126 | a WATCH - the 💎 max play is defined on it; its judge (25 graded) decides, and the 8 AM price is not on this rig |
| 5 | College football: the conservative / fast coach −2 off | 53-55 against 39.7 (z -2.7 the wrong way), train and unseen | clears as a cut; the season is over - for next season's file |
| 6 | Hockey: between two gated dogs take the bigger UNCAPPED stack; a tracker tag "gated hockey dog, uncapped stack 9+" | 63-41, +36.8% against 116-121, +11.6%; placebo 54 of 2,000; the 35 days they differ 23-12 against 16-19 | **a lead** - in-sample dose, this season 5-7. A tie-break changes no size |
| 7 | NFL: the dog score sorts nothing; a tracker tag for "NFL dog facing a 65%+ team" | slope on unseen +0.14, NOW -1.19; live NFL dogs 1-7; the top-record dog 58-164 against 76.8 | lead; settle on the nflverse closes |
| 8 | The stack's two 0.03 weights are its weakest legs | alone 51.3% and 50.6% against 54.5% and 56.2% for the 0.02s | no change asked - the pool holds as a whole and 12/17 closed the term question; it is the reason "+0.05" is not "two weights" |

**Nothing here loosens a gate.** No band just under a gate clears both halves, a placebo and this season together.

## Files

`alib.py` (loader) · `s1_calibration` · `s2_dog_parts` · `s2c_stack` (+ `s2c_stack_terms.py`) · `s2d_favs` ·
`s3_gates` · `s4_ignored` · `s5_live` · `s6_cap` · `s7_trim` · `s8_checks` - each `.py` with its `.out`.
Run from this folder: `python3 s1_calibration.py > s1_calibration.out` (needs the cache rows above).
