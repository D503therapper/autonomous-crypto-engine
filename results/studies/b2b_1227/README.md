# 12/27 - THE DAY-GAME BACK-TO-BACK

The owner, 12/27, on the Trail Blazers +105 Dog of the Day (posted 19:03 UTC, reasons "sharp money moving this way",
"opponent on a back-to-back"): "Yo, the Blazers played yesterday too. Look at the engine saying that the Pistons are on
a back-to-back when the Blazers are too. What the fuck? That ain't no edge."

## What was wrong

| | last game started | hours before the tip (12/28 00:00Z) | the engine read |
|---|---|---|---|
| Pistons | 12/27 01:00Z | 23 | on a back-to-back (true) |
| Trail Blazers | 12/26 18:00Z (1 PM ET in Washington) | 30 | RESTED (false - they played yesterday) |

The back-to-back clock is 29 hours (sports_form.B2B_HOURS). One hour past it the Blazers were "rested", so:
the leg carried `rested_vs_b2b`, the dog score took +3 (6.01 against the NBA gate of 4; **3.01 without it - not the
Dog**), the model's b2b feature fired for the Blazers (it reads 1.2 days), the reason said "opponent on a back-to-back"
and the card's bottom line said "Pistons played last night".

The 11/29 daily study (results/studies/daily_1129, the 💎 Flames +154) had already found that a side whose last game
started 29-36 hours ago played a DAY GAME YESTERDAY and is not rested - and wired it into the 💎 max play's "rested"
check only. The +3, the reason, the read and the cards kept the 29-hour clock alone.

## The evidence (no new pull - daily_1129/s_follow_out.txt, 2018-26 at ESPN's close)

| the spot | hockey | NBA |
|---|---|---|
| dog off a day game yesterday vs a favorite on a back-to-back | 8-16, -16.9% on 24 (full-day-off dog there +4.1% on 519) | side at every price 11 of 21 vs 10.6 expected |
| day-game side vs a team with a full day off | 22 of 65 vs 30.0 expected (z -2.05) - the tracker lead, judge at 30 | 39 of 84 vs 39.7 |
| day-game side vs a back-to-back side, every price | 23 of 43 vs 20.3 | 11 of 21 vs 10.6 |

No edge to claim when both played yesterday. Not a fade either: the gap is ZEROED, not flipped - the day-game side is
not read as "tired" against a rested team (that is the lead the tracker is judging), and the real back-to-back side
keeps its own -3 (tired_vs_rested).

## What changed

From the games of the **12/28 Pacific day** (`sports_form.REST_GAP_FROM`, None = off):

1. `rested_vs_b2b` (sports_form.rested_vs_b2b / rest_gap) - true only when OUR last game started 36+ hours back
   (sports_form.DAY_GAME_HOURS) or we have none on file. Reads it: the dog score's +3 (the Dog gate in every sport,
   the hockey floor, the runner-up dog, the fallback hockey dog), the 💎 max play, hockey_dog_facts, the leads.
2. The read's b2b feature is 0 when both last games started inside 36 hours (`sports_model._b2b_gap`).
3. "opponent on a back-to-back" is a named reason only with the gap (`sports.rest_gap_ok` in `_reasons`).

From the games of the **12/27 Pacific day** (`sports_form.REST_GAP_CARD_FROM`, None = off) - words only:

4. No pool writes a "they played last night / on a back-to-back" line when we played inside 36 hours too
   (`sports_breakdown_v24.no_rest_gap`), and the card check cuts one on every render
   (`sports_card_check.no_rest_gap`, `Q_NO_GAP`). Replaces the 11/28 "their half only" rule from that day.

The Trail Blazers +105 ½u stays as posted and is graded.

## How many posted picks leaned on it (phantom.py / phantom.out)

Every posted NBA / hockey moneyline pick and early play since 10/25 with our last game 29-36 hours back and theirs
inside 29: **two**.

- 11/28 💎 Flames +154 2u (30h vs 26h, dog score 9.41) - **lost, -2.0u**
- 12/27 Trail Blazers +105 ½u (30h vs 23h, dog score 6.01) - open

0-1, -2.0u on 2u graded.

## Test

`test_b2b_1227_both_played_yesterday_is_no_back_to_back_edge_from_the_12_28_games`

## Proposed CLAUDE.md bullet (NOT added - paste above "ONLY PRODUCTIVE STUDIES")

- 😮‍💨 THE BACK-TO-BACK EDGE IS A REST GAP - BOTH PLAYED YESTERDAY IS NO EDGE (the owner, 12/27, on the Trail Blazers +105 Dog: "Yo, the Blazers played yesterday too ... That ain't no edge."; results/studies/b2b_1227/README.md, SPORTS_FINDINGS "12/27 - THE DAY-GAME BACK-TO-BACK"; test test_b2b_1227_*). The Pistons played 23 hours before the tip, the Blazers 30 (a 1 PM game) - one hour past the 29-hour clock, so the reason, the dog score's +3 (6.01 against the gate of 4, 3.01 without it), the read's b2b weight and the card took the Blazers as rested; the 11/29 day-game study had been wired into the 💎 label only. FROM THE 12/28 GAMES (sports_form.REST_GAP_FROM, None = off) the back-to-back edge counts for a side only when its OWN last game started 36 hours or more before this one (sports_form.DAY_GAME_HOURS): the rested_vs_b2b flag (the +3 on every dog path, the 💎 max play), the model's b2b feature (sports_model._b2b_gap - 0 when both played inside 36 hours) and the named reason "opponent on a back-to-back" (sports.rest_gap_ok). FROM THE 12/27 GAMES (REST_GAP_CARD_FROM) no card line calls the other team the tired side when ours played yesterday too - at the pools and on every render (sports_card_check.Q_NO_GAP; this replaces the 11/28 "their half only" rule). ZEROED, NOT FLIPPED: a day-game side is not read as tired (the tracker lead judges that at 30), the real back-to-back side keeps its -3. Hockey 2018-26: the dog off a day game against a back-to-back favorite 8-16, -16.9% on 24; live two posted picks leaned on it - the 💎 Flames +154 2u (lost) and the Blazers +105 ½u (stays as posted).
