# 12/1 - FABLE: WHICH ⭐s EARN 2u

The owner, 12/1: "Run Fable. We need whatever's going to make me and the engine the most money."

**The answer, plain.**

1. **The ⭐'s 2u is earned by two kinds: the NBA Dog of the Day and the college football Lock.** Those two are 21 of
   the raise's 24 plays in three replay seasons and nearly all of its money.
2. **The third clause of the 11/17 rule - "a play that is 1u+ by its own size" - was never earned.** It was 3 plays of
   the 24. The plays it covers (the college hoops dog slot at a read of 4, the NBA favorite play, the 🔍 hoops gap
   play), on the days the ⭐ can land on one, are an ordinary 1u bet: 43-32, +9.7%, and a random draw of the board's
   smaller plays does as well 1,176 times in 2,000.
3. **Wired, from the 12/1 Pacific games:** the ⭐ is 2u only on a Lock or a Dog of the Day at +150 or shorter. Every
   other play keeps its own size under the ⭐. Today's ⭐ **UNC Greensboro +120 posts at 1u**, not 2u.
4. **The money:** +63.9u a year -> +63.7u a year on the replay, the same worst stretch (-18.4u), the same ROI
   (+17.4%). The 0.2u a year is three NBA favorite plays. No other rule on the table makes more and clears the bar.
5. **No other size moved.** The one option with real money in it - every NBA favorite play at 2u, +5.4u a year - still
   fails the placebo (section 5).

No posted pick, price or units changed. A pick already stamped 2u keeps its 2u.

The rig is yesterday's (`weekly_1130/tlib.py`): the board today's code builds, every board day 2023-10 -> 2026-11-29 at
the closing price, the rows under `~/.cache/d503_dogs1117/rows` - nothing was re-built. Train = to 2025-06-30, held out
= the later half. What is NEW against yesterday's review: yesterday answered one cell (the read-4 slot dog); this
splits the whole raise by kind, measures the "1u+ play" clause on the days it can fire, and runs the rules.

## 1. What the raise is made of (`s1_cells.out` 1 / 1b)

The ⭐ goes on the board's biggest play (11/22), so its 2u raise only fires on a day nothing on the board is 2u by
itself.

| the ⭐'s raise to 2u, by the kind it sits on | plays | the added units | train | held | placebo |
|---|---|---|---|---|---|
| **the whole raise today** | 24, 18-6 | +16.2u on 31u (+52.2%) | 11-6 +36.1% | 7-0 +94.9% | 71-90 of 2,000 |
| the NBA Dog of the Day (½u -> 2u) | 14, 10-4 | +12.5u on 21u (+59.6%) | 7-4 +43.8% | 3-0 | 92-126 |
| the college football thin Lock (1u -> 2u) | 6, 5-1 | +2.4u on 6u | 3-1 | 2-0 | 568 |
| the college football Lock, not thin | 1, 1-0 | +0.7u | - | 1-0 | - |
| the NBA favorite play (1u -> 2u) | 3, 2-1 | +0.6u on 3u | 1-1 -8.7% | 1-0 | 905 |
| the college hoops dog slot, the 🔍 gap play, the hoops max play at 1u | **0** | - | - | - | - |

The 11/17 raise the way it was first sized (the ⭐ on the Lock first, then the Dog): 30 plays, 24-6 - the same NBA
Dogs (14), college football Locks (14) and 2 NBA favorite plays. **The cell that earned the raise (17-6 on the 11/22
rows, 18-6 on today's) is NBA Dogs and college football Locks.** Nothing else was ever in it.

Live, the raise has fired twice: the Nuggets +120 (the NBA Dog, 11/18, won) and Illinois St +100 (a read-4 hoops slot
dog, 11/24, won). Today's UNC Greensboro +120 would have been the third.

## 2. Every kind the raise can land on (`s1_cells.out` 2 / 3)

11/22 found the ⭐ picks no better play than the rest of its kind, so a 2u under the ⭐ stands on the kind's own
record. Each kind at +150 or shorter, ⭐ or not, flat:

| kind (its own size) | every play | on a day nothing is 2u | train / held | seasons | placebo vs the smaller plays |
|---|---|---|---|---|---|
| **the NBA Dog of the Day** (½u / 1u) | 11-4 +65.1% | 10-4 +61.9% | +52.0% / 3-0 | 3 of 3 | 89 of 2,000 |
| **the college football thin Lock** (1u) | 8-1 +49.7% | 5-1 +40.3% | +40.6% / 3-0 | 4 of 4 | 320 |
| the college football Lock, not thin (1u) | 4-1 +37.8% | 1-0 | - / 4-1 | 1 of 1 | 630 |
| the NBA favorite play (1u) | 49-19 +24.2% | 26-14 +12.2% | +13.9% / +43.0% (no-2u days: **-2.2%** / +55.3%) | 3 of 3 | 339 |
| the college hoops dog slot, read 4 (1u) | 24-18 +26.3% | 13-12 +14.4% | +32.5% / +6.3% (no-2u days: +21.6% / **-14.2%**) | 3 of 3 | 385 |
| the 🔍 college hoops gap play (1u) | 8-10 -2.7% | 4-6 -12.0% | **-0.7% / -5.9%** | 1 of 3 | 1,393 |
| the plays 2u by their own size (the yardstick) | 154-134 +16.5% | | +15.2% / +18.2% | 4 of 4 | |

The Lock / Dog side together: **32-12, +37.2%** (train 18-7 +40.8% / held 14-5 +32.5%, 4 of 4 seasons, a point worse
than the close +34.6%; on the no-2u days 24-9 +40.4%).

Support from outside this board: the NBA Dog gate 27-24 +46.9% on the 2020-23 paid-odds funnel (11/15); the college
football thin Lock 20-5 +35.9% on the nine-season football board (11/17). Both are small samples - about seven raised
⭐s a year.

## 3. The "1u+ play" clause as a cell (`s2_rules.out` 2)

The replay's ⭐ almost never lands on a 1u play - a Lock or a Dog is nearly always the bigger edge. Live it has, twice
in eight days: this season's feed carries about 1.7x the college hoops games (11/30), so thin hockey days now put the
⭐ on a hoops slot dog. The cell the clause really stands on is every 1u play it covers, on a day nothing is 2u:

- **43-32, +9.7%** (train 31-26 +5.8% / held 12-6 +22.0%, 2 of 3 seasons, z +0.9).
- A random same-size draw of the plays under 2u does as well **1,176 of 2,000**.
- Each kind in it has a losing half (the table above).
- At 2u its worst stretch is -12.2u.
- The stress run - one of them at 2u on every day no Lock / Dog can take the raise, 65 plays: the added unit earns
  +8.5% (train +6.1%), placebo 1,195 of 2,000. That is +1.8u a year for betting more, not a better bet.

## 4. The rules (`s2_rules.out` 1)

| rule | units a year | ROI | train / held | worst stretch | the raise |
|---|---|---|---|---|---|
| today: 2u on a ⭐'d Lock / Dog / any 1u+ play | +63.9u | +17.4% | +98.0u / +95.5u | -18.4u | 24 plays, +52.2%, placebo 71-90 |
| **A. 2u only on a ⭐'d Lock / Dog of the Day (wired)** | **+63.7u** | **+17.4%** | +98.2u / +94.8u | **-18.4u** | 21 plays 16-5, +15.6u on 28u (+55.7%), train +40.4% / held 6-0, 4 of 4 seasons, a point worse +52.5%, placebo 67-90 |
| B. 2u only on a ⭐'d NBA Dog | +62.7u | +17.2% | +97.1u / +92.7u | -18.4u | 14 plays, placebo 92-126 |
| C. 2u only on a ⭐'d college football Lock | +59.6u | +16.5% | +91.0u / +89.5u | -19.7u | 7 plays, placebo 433-458 |
| D. the ⭐ a label, no raise | +58.5u | +16.4% | +89.9u / +87.4u | -19.7u | - |

Rule A against the standing bar: both halves up, 4 of 4 seasons, placebo under 5% (3.4% - 4.5% on three seeds), the
worst stretch unchanged, a point worse than the close still +52.5%. It keeps the raise's money and drops the clause
nothing stands under.

**Honest limits.** The raise is about seven plays a year. Split in two, neither half clears the placebo by itself
(B 4.6% - 6.3%, C a third of the time) - it clears as one cell, the one the owner OK'd on 11/17. This study did not
re-open it; it only stopped the rule reaching kinds that were never in it.

The size tiers under rule A (the size each play carries): ½u 302-295 +9.0% (held +16.3%), 1u 95-66 +18.1% (train
+16.0% / held +22.2%), 2u 179-147 +21.0% (train +18.8% / held +24.0%).

## 5. Other sizes, the same pass (`s2_rules.out` 3)

| option | units a year vs rule A | the added units | the bar |
|---|---|---|---|
| every NBA favorite play 2u | **+5.4u**, worst stretch x0.96 | +16.4u on 68u: train +13.9% / held +43.0%, 3 of 3 seasons | placebo 373 of 2,000 - **fails**; +1.8% on the seasons nothing saw (11/17) |
| every read-4 hoops slot dog at +150 or shorter 2u | +3.6u, worst stretch x1.19 | +11.0u on 42u: train +32.5% / held +6.3% | placebo 411 - fails; 8 seasons +3.9%, train -1.6% (11/30) |
| every college football Lock 2u | +1.1u | +3.3u on 7u | 7 plays the ⭐ doesn't already raise - nothing to read |
| every NBA Dog at +150 or shorter 2u, ⭐ or not | +0.7u | one play | the ⭐ already takes 14 of the 15 |
| the 🔍 hoops gap play at 1u -> ½u | +0.6u | - | 8-13 on this board, both halves down; the 8-season rig has its pool up; no live grade yet - its judge reads at 50 |

Nothing here clears. The NBA favorite play at 2u is the biggest number on the table and the owner's option: more
units a year with a smaller worst stretch, both halves up - but a random set of smaller plays matches it about one
time in five, and its record on seasons nothing saw is flat.

## 6. What changed in the engine

- `sports.BEST_2U_KINDS_FROM = "2026-12-01"` / `best_2u_kinds` / `best_2u_ok`: for a pick dated 12/1 or later the ⭐'s
  2u stamp goes only on a Lock (never the backup Lock) or a Dog of the Day at +150 or shorter. `None` = the 11/17 rule.
- The stamp is still made once, at the post (`mark_best`). A pick stamped before keeps its 2u.
- "The ⭐ is never the smaller bet" still holds: a 1u ⭐ beside a 2u play it can't sit on = no ⭐ that day.
- Test `test_star_1201_the_stars_2u_is_for_a_lock_or_a_dog_of_the_day_and_a_1u_play_keeps_its_size_from_the_12_1_games`.

## For the owner

| option | what it does | the numbers |
|---|---|---|
| wired: the ⭐ 2u on a Lock / Dog only | UNC Greensboro +120 is 1u today | -0.2u a year on the replay, same worst stretch |
| the old rule back (`BEST_2U_KINDS_FROM = None`) | any 1u play under the ⭐ at +150 or shorter is 2u | the plays it adds: 43-32 +9.7%, train +5.8%, placebo 1,176 of 2,000; about +1.8u a year if it fired every chance |
| every NBA favorite play 2u | 1u -> 2u, about 22 plays a year | +5.4u a year, worst stretch x0.96, train +13.9% / held +43.0%; placebo 373 of 2,000 |

## Limits

The board replays at the closing price with no injury report; "held out" is its later half. About half the replay's
plays match the live board's (11/30). The raise is 21-24 plays in three seasons. The live ⭐ record since 11/4 is 8-13.

## Files

`s1_cells` the raise by kind, every kind it can land on, the hoops slot by read · `s2_rules` the rules on the whole
board, the clause as a cell, the other sizes · the rig is `weekly_1130/tlib.py`.
