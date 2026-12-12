#!/bin/bash
# 12/11 daily studies - the lead tracker: every judge rule WRITTEN IN SPORTS_FINDINGS.md beside a built weight (not
# only the ones in the code's comments - the 12/6 read called the 11/3 top-scorer spread weight "built with no judge of
# its own"; its judge is in the 11/3 DEEP entry), each tag read AT its judge size and on all rows (the 12/5 reader).
#   bash results/studies/daily_1212/lt_old_judges.sh > results/studies/daily_1212/lt_old_judges_out.txt
while IFS='|' read -r n t; do
  echo "== [judge at $n] $t"
  python results/studies/daily_1205/lt_first.py "$t" "$n" 2>&1 | tail -4 | head -2
done <<'T'
50|college hoops spread side, top scorer missed its last game
50|college hoops dog, top scorer missed its last game
50|college hoops fav -101..-250, top scorer missed its last game
50|college hoops spread side out-rebounded by 6+ a game
50|college hoops top-25 team on the road, Nov-Dec
50|college hoops hot-ATS side, gap 3+
50|college hoops home side off 7+ days vs a team in rhythm
50|college hoops visitor in rhythm at a home team off 7+ days
50|college football dog, scoreboard 6+ a game over its yards
50|NHL rested dog, its #1 goalie sat the last 2+
50|college hoops road dog, first game back from a neutral site
50|college football dog, interception-unlucky
50|NBA dog that lost a 20+ minute man
50|NBA spread side that lost a 20+ minute man
50|NBA / NHL dog, the market faded its last 3 games
40|NFL dog vs a team off its bye
50|NBA home spread favorite, .400 or worse after 10+
50|NHL dog, the money left it 2+ since the open
60|NBA dog that shuts the paint
60|NBA dog vs a team that shuts the paint
60|NHL dog that gives the puck away on the road
60|NBA dog on the second night of a back-to-back
60|NBA dog whose top-3 minutes man sat its last game
60|NHL dog whose top-3 ice-time skater sat its last game
50|college hoops home small fav -150..-101 in a weak building
100|college hoops spread side getting points in a weak building
40|college hoops deep team on its second day
60|NHL dog, 2+ more regulars out
30|NFL Lock-grade favorite, not thin
T
