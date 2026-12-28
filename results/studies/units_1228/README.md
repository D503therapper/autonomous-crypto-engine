# 12/28 - 1u AND 2u PLAYS ON A REAL EDGE, AND THE 3u MAX PLAY

The owner, 12/28: "We should still have 1 and 2 unit plays but need to have an edge on good angle" / "Run fable and
figure this out" - and, the same day, a direct order: **"Max play is 3 units."**

Everything here is the board **today's code builds** (the 12/28 wiring in), every board day the rigs hold, graded at
the **close** (the early price beside it where the files have one): hockey nine seasons (rebuild_1228/rig.py), the
NBA nine, the NFL and college football nine (winners_1228/rig.py, the rows after the 12/28 rules), college hoops
three. `ulib.py` sizes every row the way the live board sizes it on 12/28 (`now_u`) and from 12/29 (`after_u`).
Halves: football 2018-21 / 2022-26, the NBA and hockey 2018-22 / 2023-26, college hoops 2024-25 / 2025-27. A placebo
is a random same-size draw from the cell's own siblings, 2,000 times.

Files: `u1_map` (the board by kind and size), `u2_angles` (does "several angles agreeing" carry a dose),
`u3_hockey` / `u4_max_hockey` (the hockey 💎 and its candidates at 3u), `u5_tiers` (every 1u / 2u question, sport by
sport), `u6_board` (today against 12/29, the tiers after). Each `.out` is the run.

## What "an edge on a good angle" means here

A bigger size goes only on a **kind** of play that (1) rests on named, studied angles - never on the raw own read
alone, (2) wins more against its price than the plays one size below it in **both** halves and most seasons,
(3) is not matched by a random same-size draw of its siblings more than 5% of the time, (4) is still up a point
worse than the close, and (5) keeps the worst stretch inside today's x1.5.

Two things the map says before any tier:

- **Counting angles is not a ladder.** In the NBA, the NFL and college hoops "2+ angles for, none against" wins no
  more than the gate already does (u2, u5). The gates work; a count on top of them does not sort winners.
- **The raw own read far over the price is the opposite of an edge.** Every sport's "the read loves it" rows are
  the 12/22 caps' rows (live 4-22 and 1-19). No size here stands on them, and no 💎 sits on them.

## The map: every size today sits on something

| size | what is in it | record at the close | held out |
|---|---|---|---|
| **3u** (from 12/29) | 💎 hockey max play (rested Dog, the favorite on a back-to-back, dog score 8+) | 23-18, +23.6% | 16-12, +22.9% |
| | 💎 college hoops max play (56%+ favorite -150..-101 on the weighed read, 10+ games) | 27-12, +19.1% | 14-9, +3.8% |
| **2u** | hockey Dog of the Day, gated, +100..+150 | 152-145, +13.1% | 93-88, +13.2% |
| | hockey runner-up dog, +100..+150 | 31-24, +22.6% | 27-19, +27.2% |
| | college football Dog, +100..+150 | 37-21, +40.1% | 24-15, +34.7% |
| **1u** | NBA favorite play | 134-74, +11.4% | 52-18, +28.3% |
| | hockey favorite value play | 85-44, +12.9% | 73-36, +14.6% |
| | college hoops slot dog | 50-41, +27.0% | 31-24, +32.1% |
| | college football thin Lock / Lock / Dog past +150 | 30-20 | 23-12 |
| **½u** | the floors, the long dogs, the NFL, the thin NBA Dog, the capped plays | 1,134-1,499, +3.7% | +4.1% |

The tiers as a whole: **½u +3.7%, 1u +15.1%, 2u +18.2%, 3u +21.4%** - each step up wins more, and each of the 1u /
2u tiers is up in both halves (1u +4.5% / +23.4%, 2u +17.0% / +18.8%). No 1u or 2u group is on nothing.

## 1u and 2u: what was asked, and the answer (u5)

| the question | the numbers | the call |
|---|---|---|
| hockey favorite value play to 2u | no cell: "3+ over the price, 2+ reasons" 5-6; 3+ reasons 10-2 on 12 | stays 1u |
| hockey floor to 1u on 3+ angles, none against | 20-21, +17.2%, placebo 556 of 2,000 | stays ½u |
| hockey gated dog +151..+199 to 1u / 2u | 49-70, +11.5%; the stack 8.5+ is 18-12 on 30 | stays ½u (30 bets) |
| hockey fallback Dog back to 1u+ | 34-34, +18.0% but held out 8-9, placebo 141 | stays ½u |
| NBA favorite play to 2u | first half 82-56, +2.8% - flat | stays 1u |
| NBA Dog (the gate of 3) from ½u to 1u | 132-133, +18.4% on the rig, placebo 3 - **this season 3-10**, and the gate moved today | stays ½u until it has graded bets under the new gate |
| college hoops slot dog to 2u | read 4..5 32-24, 6+ 14-18 - the read is a gate, not a ladder; "ratings + a weight" placebo 1,037 | stays 1u |
| NFL runner-up / long road dog off ½u | 21-19, +73.9% on the rig - every one is a +200 dog, the 12/22 cap's cell, **live 1-19** | stays ½u; the cap's own judge (40 live bets) decides |
| college football Dog / runner-up on a clean stack to 2u+ | 42-26, +42.6% but placebo 324 against the other Dogs; the season is over | no change |
| the 12/22 caps (own read 6c+ over, +200 or longer, no second price) | hockey capped Dogs 16-17, +4.1%; nothing they hold clears both halves + this season | the caps stand |

**Nothing new earned a 1u or a 2u.** The answer to "we should still have 1 and 2 unit plays" is that the board
has them, on these cells, and they are the cells that pay: a normal hockey night with a gated short Dog is a 2u
night, an NBA favorite play or a hoops slot dog is 1u. The slide toward ½u is the caps and the NFL - both sit on
cells that are losing live.

## The 3u max play (the owner's rule) and where the label sits

Wired as his order, not as a study's verdict - the 11/23 review's finding that the hockey spot is no better than the
2u Dogs beside it still stands on these rows (placebo 817 of 2,000 against the other gated dogs).

- **Hockey 💎** - the spot as built: 26-18, +35.1% at every price (the 2020-23 paid-odds rig 34-24 at the morning
  price); **where the label may sit (under +200, the own read not 6c+ over): 23-18, +23.6%**, both halves
  (+25.2% / +22.9%), 4 of 5 seasons, +20.9% a point worse. At 3u: **+29.0u on 123u in nine seasons** (+19.3u at
  today's sizes), **worst stretch -9.5u, three losses in a row**. About 10 a season in the seasons it fires (41 in the rows). Live: **0-2**.
- **College hoops 💎** - one a night, both teams 10+ games: **27-12, +19.1%** (every passing side 35-13, +26.6%;
  placebo 111 of 2,000 against the small favorites), first half 13-3, second 14-9 +3.8%. At 3u: **+22.3u on 117u in
  three seasons** (+14.9u at 2u), **worst stretch -10.8u**. Live: **1-1**.
- **Both together at 3u: 50-30, +51.3u on 240u, worst stretch -16.8u.** The hockey board's worst stretch does not
  move (-20.6u); college hoops' goes -6.6u -> -9.6u (x1.45).
- **Never on a capped play.** A hockey Dog that is the spot at +200 or longer, or with the raw own read 6c+ over
  the price, posts as the Dog at its capped size with no label (3-0 on the rig; a label that means 3u can't sit on
  a ½u bet). A college favorite with a team under 10 games keeps its 1u and shows no 💎. A max play the
  no-second-source cap holds to 1u shows no label.
- **No other spot earns the label.** The nearest is the gated hockey Dog / runner-up whose study angles add to 10+
  before the cap with the line-move points left out: 31-18, +47.5%, placebo 55 of 2,000 (u4). It is NOT wired: the
  angles in that sum were fit on these same seasons, the 10 was read off the table, its first half is 9-9 and the
  Dog alone loses there, and it is the 12/22 audit's tracker lead ("gated hockey dog, uncapped study stack 9+",
  judge at 40, "never a size"). The live tracker decides it. College football's short Dog (37-21) is the only
  other cell with the numbers, and football's replay has not held live; the NBA and the NFL have nothing.

## The board, today against 12/29 (u6)

| | units a full season | worst stretch |
|---|---|---|
| hockey | +20.0u -> +21.0u | -20.6u -> -20.6u |
| college hoops (moneylines) | +14.9u -> +18.8u | -6.6u -> -9.6u |
| college football, the NBA, the NFL | unchanged | unchanged |
| every rig together | +304.9u -> +322.1u over the rows | -34.3u -> -34.3u |

## Wired (sports.py, from the 12/29 Pacific games)

- `MAX_3U_FROM = "2026-12-29"` (None = the 11/25 sizes and the 5u cap again), `MAX_3U_UNITS = 3.0`,
  `TOP_UNITS_1229 = 3.0`.
- The stamp `pk["max_3u"]` - `mark_max` (hockey) and `mark_max_3u` (college hoops, both post paths); `max_3u_pick`
  reads it in `_units_uncapped`; a pick without the stamp keeps the size it had.
- `mark_max` skips a Dog a 12/22 cap holds (`audit_cap_why`) and says so in the run log ("💎 no max play: ...").
- `units_for` never returns more than 3u for a pick dated from 12/29 (the owner's own post and a graded pick keep
  theirs); `sizing_check` knows both.
- `max_label(pk)` - the page's 💎 label, note and "💎 Max plays" record line read it (sports_dashboard).
- Test `test_units_1228_every_max_play_is_3u_the_top_size_from_the_12_29_games_and_the_label_sits_only_where_the_3u_does`;
  the suite's `__main__` sets `MAX_3U_FROM = None` for the older tests.

## Not verified live

- No max play has posted under the rule - the first "💎 MAX PLAY: ... - 3u" line in a run log (or "💎 no max play:
  ... posts as the Dog at its own size") is the check. The first college hoops one is the check on `mark_max_3u`.
- The rigs carry no ⭐ raise and no injury reports; the live max play score drops the favorite's absence points.
- Both max plays are small samples live (0-2 and 1-1); their quit rules stand (hockey 25 graded under 44%,
  college hoops 25 under 60%) and at 3u a cold run costs half again what it did.

## Proposed CLAUDE.md bullet (NOT added - paste it in)

- **💎 EVERY MAX PLAY IS 3u, AND 3u IS THE TOP SIZE (the owner, 12/28: "Max play is 3 units" + "We should still have 1 and 2 unit plays but need to have an edge on good angle"; results/studies/units_1228/README.md, SPORTS_FINDINGS "12/28 - 1u AND 2u PLAYS ON A REAL EDGE"; sports.MAX_3U_FROM "2026-12-29" / MAX_3U_UNITS / TOP_UNITS_1229, None = off; test test_units_1228_*).** From the 12/29 Pacific games ANY play labeled 💎 MAX PLAY is 3u - the hockey max play (2u since 11/25) and the college hoops max play (2u) - stamped at the post (pk["max_3u"]: mark_max / mark_max_3u), a posted pick keeps its units. 3u replaces the 5u cap: nothing dated from 12/29 sizes past it (units_for; the owner's own post and a graded pick keep theirs). The tiers are ½u / 1u / 2u / 3u = the max play. THE LABEL SITS ONLY WHERE THE 3u DOES (sports.max_label): never on a hockey Dog a 12/22 cap holds (+200 or longer, the raw own read 6c+ over the price - it posts as the Dog at its own size), never on a college hoops favorite with a team under 10 games (its 1u, no 💎), never shown on a max play the no-second-source cap holds to 1u. This replaces "2u FROM THE 11/25 GAMES" in the two hockey 💎 bullets, "2u ... NOT 3-4u" in the college hoops 💎 bullet and every "the 5u cap". The records on today's code at the close: hockey 23-18 +23.6% where the label may sit (+29.0u on 123u at 3u in nine seasons, worst stretch -9.5u; live 0-2), college hoops 27-12 +19.1% (+22.3u on 117u in three seasons, worst stretch -10.8u; live 1-1); the quit rules stand (25 graded under 44% / under 60%). NO OTHER SPOT EARNS THE LABEL: the gated hockey dog with a study stack of 10+ (31-18 +47.5%) is in sample and stays the 12/22 tracker lead - never re-cut it without live rows. THE 1u AND 2u TIERS STAND WHERE THEY ARE, each on a cell that pays in both halves (2u: the gated hockey Dog / runner-up and the college football Dog at +100..+150; 1u: the hockey favorite value play, the NBA favorite play, the college hoops slot dog, the college football Lock / long Dog; the tiers at the close ½u +3.7% / 1u +15.1% / 2u +18.2% / 3u +21.4%); asked and NOT earned, never re-propose without new games: 2u on the hockey favorite value play, the NBA favorite play or the hoops slot dog, 1u on the hockey floor / fallback Dog / gated dog past +150, the NBA Dog at 1u (the rig says +18.4%, this season 3-10 - read it at the Monday review once the gate of 3 has graded bets), anything off the 12/22 caps (the NFL long road dog: +74% on the rig, live 1-19 - the cap's own judge decides).
