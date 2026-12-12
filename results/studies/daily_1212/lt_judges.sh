#!/bin/bash
# 12/10 daily studies - the lead tracker: every BUILT weight whose tag carries a stated "judge at 50" and is past it,
# read AT its judge size (the first 50 graded by game start) and on all rows - the 12/5 reader (lt_first.py).
#   bash results/studies/daily_1212/lt_judges.sh > results/studies/daily_1212/lt_judges_out.txt
for t in "college hoops road favorite outside its league" \
         "college hoops home dog vs a non-league road favorite" \
         "NBA spread fav 3.5-12.5, games 1-20" \
         "college hoops small fav away from home, Nov-Dec" \
         "college hoops slight fav the efficiency read is 3+ under" \
         "college hoops spread side, top scorer missed its last game" \
         "college hoops spread side on 4-5 nights rest" \
         "college hoops spread side losing the turnover matchup" \
         "college football spread side, scoreboard 6+ a game over its yards" \
         "college hoops spread dog getting 25+"; do
  echo "== $t"
  python results/studies/daily_1205/lt_first.py "$t" 50 2>&1 | tail -4
done
