"""🧪 THE LEAD TRACKER (the owner, 10/1: "you said the dog rule isn't proven - keep a tracker to see if we can prove
your theory. This tracker is for you, not the dashboard"). Every board run logs, for EVERY side on the day's slate
(picked or not), which of the unproven leads fired and its price at that moment. After the games, each lead is graded
at 1 unit at that price - won-lost, units, ROI - so a lead earns full weight once it proves itself, or gets cut.
Files: data/sports/lead_tracker.json (rows) and data/sports/lead_record.json (the grades)."""
import json
import os

import sports_data as sd

PATH = os.path.join(sd.DATA, "lead_tracker.json")
RECORD = os.path.join(sd.DATA, "lead_record.json")


def tags(c, sports):
    """The leads firing on one candidate side (moneylines; a spread side only for its own spread leads)."""
    if c.get("market") == "spread":
        return spread_tags(c, sports)
    if c.get("market") != "ml":
        return []
    try:                                                     # the sharp-money signals, any side (the owner, 10/1: "the
        import sports_breakdown                              # smart money looks to be on the Browns - track it")
        sp_ = sports_breakdown.public_split(c)
    except Exception:                                        # noqa: BLE001
        sp_ = None
    sharp = []
    if sp_ and sp_[0] is not None and sp_[1] is not None:
        if sp_[1] - sp_[0] >= 10:
            sharp.append("money 10+ over tickets")
        if sp_[0] >= 70:
            sharp.append("70%+ of tickets")
        if sp_[0] < 50 and (c.get("drift") or 0) <= -0.02:
            sharp.append("reverse line move to it")
    t, lg, mo = [], c.get("league"), c.get("dog_more") or {}
    if c.get("outshot_me"):                                  # 10/8 study (built as a weight): its own live record
        t.append("NHL side outshot 40+ last game (fade)")
    if c.get("outshot_opp"):
        t.append("NHL side vs a team outshot 40+")
    if c.get("fav_off_loss"):                                # 10/14 study (built as a weight): its own live record
        t.append("college favorite off a loss (fade)")
    if c.get("fav_form_spot"):                               # 10/17 college lock hunt "rule A" (a weight): its live record
        t.append("college fav off a win vs a team off a loss")
    dog = c.get("odds", 0) >= 100
    if dog and c.get("dec") and not sports.own_beats(c) and sports.beats_price(c) and sports.good(c):
        t.append("dog: own read under the price, weighed read over it")   # (the owner, 10/19 - the Sharks Dog: "let's
        #   track it" - the Dogs that post only on the stacked weights; the 10/17 sweep had them -7..-12% blind)
    if lg == "nba" and c.get("home") and c.get("season_games") is not None \
            and sports.NBA_HOME_DOG_GAMES[0] <= c["season_games"] + 1 <= sports.NBA_HOME_DOG_GAMES[1] \
            and sports.NBA_HOME_DOG_BAND[0] <= c.get("odds", 0) <= sports.NBA_HOME_DOG_BAND[1]:
        t.append("NBA home dog, games 6-20")                 # 10/20 study (a weight)
    if lg == "nba" and c.get("nba_fav_w"):                   # 10/22 NBA favorite study (weights)
        for k in c["nba_fav_w"]:
            t.append({"star_back": "NBA fav, top-5 man back (fade)", "last_ot": "NBA fav off an OT game (fade)",
                      "own_top2_out": "NBA fav missing a top-2 man (fade)", "opp_top2_out": "NBA fav vs a team missing a top-2 man (fade)",
                      "more_rest": "NBA fav 2+ more days rest (fade)", "off_blowout": "NBA fav off a 20+ win",
                      "home_dog_mid": "NBA fav at a home dog, games 31-60",
                      "faster": "NBA fav 4+ possessions faster than the dog (fade)",          # 11/3 FABLE NBA deep
                      "home_after_trip": "NBA fav, first home game after a 4+ trip (fade)"}[k])   # dive (weights)
    if lg == "nba" and dog and nba_fast_dog(c):             # 11/3 FABLE NBA deep dive (a LEAD, never a weight)
        t.append("NBA dog 4+ possessions faster than the favorite (fade)")
    if lg == "nba" and not dog and -150 <= c.get("odds", 0) <= -101 and mo.get("rest") is not None \
            and mo.get("opp_rest") is not None and mo["rest"] <= 1 and mo["opp_rest"] <= 1:
        t.append("NBA fav -101..-150, both teams on a b2b")   # 10/30 NBA favorite rest / travel study: the ONE cell of 36
        #                                                     up in both halves (train 55-33 +12.6% on 88, 3 of 6 seasons;
        #                                                     held out 20-11 +14.2%, 2 of 2; now 3-4) - a LEAD (3 of 6 =
        #                                                     not a weight); every rested-favorite spot LOST (the books
        #                                                     over-move for rest)
    if lg == "nhl" and NHL_FEB_HOME_ODDS[0] <= c.get("odds", 0) <= NHL_FEB_HOME_ODDS[1] and nhl_feb_home(c):
        t.append("NHL home side in February (fade)")   # 11/2 daily study 5 (NHL home ice by month): the home side in
        #   February -12.1% on 705 train (2018-21, 0 of 4 up) / -7.2% on 496 held out (2022-25; 2024 +0.7%) at the close,
        #   the paid 2021-23 MORNING price -13.5% on 458, vs -2..-5% for the other months; but the neighbors flip
        #   (December -7.2%, January / March near the base), ~50 month cells looked at, no mechanism and no live
        #   February yet - a LEAD, tracked only (fires from February), never a weight
    if lg == "ncaab" and HOOPS_BLOWOUT_ODDS[0] <= c.get("odds", 0) <= HOOPS_BLOWOUT_ODDS[1] and hoops_blowout_b2b(c):
        t.append("college hoops side the day after a 15+ loss (fade)")   # 11/1 daily study 9 (college hoops prep, the
        #   Nov-Dec tournament back-to-back - the consolation game): ATS -13.1% on 75 train (2018-21) / -21.3% on 68 held
        #   out (2022-25, 4 of 4 down) at a neutral site, -32.8% on 40 at home / road; the moneyline -10.4% / -16.8%
        #   (neutral, -400..+350) - but the dose is ragged (lost by 10-14 ATS +3.1%, 15-19 -27.2%, 20+ -13.2%) and ~60
        #   cells looked at: a LEAD, tracked only, never a weight (the season opens 11/3 - no live games yet)
    if dog and lg == "ncaab" and c.get("rubber_dog") and c.get("odds", 0) <= 350:
        t.append("college hoops rubber-match dog (fade)")   # 11/3 college hoops (B) study 2 (BUILT as a -2 dog_spots
        #   weight): the 3rd meeting after a 1-1 split, the dog -22.1% on 457 (0 of 5 train, 0 of 3 held out) - its live record
    if dog and lg == "ncaab" and (c.get("ncaab_skid") or 0) >= sports.NCAAB_SKID and c.get("odds", 0) <= 350:
        t.append("college hoops dog on a 5+ game skid (fade)")   # 11/3 college hoops (B) study 4 (BUILT as a -2 dog_spots
        #   weight): -20.0% on 1,127, Jan-Mar 0 of 5 train / 0 of 3 held out up - its live record
    if dog and lg == "ncaab" and c.get("top_out") and c.get("odds", 0) <= 350:
        t.append("college hoops dog, top scorer missed its last game (fade)")   # 11/3 DEEP (BUILT as a -2 dog_spots
        #   weight, sports.mark_ncaab_top_out): -20.5% on 617 vs -5.7% at the close 2022-25 (0 of 4 seasons at the
        #   base), the open -20.7% - its live record; judge at 50: running at or above -6% = the weight comes off
    if lg == "ncaab" and c.get("ncaab_top_out_fav"):
        t.append("college hoops fav -101..-250, top scorer missed its last game (fade)")   # 11/3 DEEP (BUILT as a -2
        #   weight on the favorite's read, sports.weigh_ncaab_top_out): -7.8% on 344 vs -4.0% - its live record
    # 11/3 FABLE - COLLEGE HOOPS SECOND OPINION (results/studies/fable_cbb_1103/; BUILT as weights in sports.py -
    # dog_spots / ncaab_fable_spread_w): the live records of the moneyline sides. Judge each at 50.
    if dog and lg == "ncaab" and c.get("odds", 0) <= 350 and c.get("ranked_road"):
        t.append("college hoops top-25 team as a road dog, Nov-Dec (fade)")   # -31.1% on 104 (0 of 5 train, 1 of 3 held)
    if dog and lg == "ncaab" and c.get("odds", 0) <= 350 and c.get("vs_ranked_road"):
        t.append("college hoops home dog vs a top-25 road team, Nov-Dec")   # +14.0% on 146 (3 of 5 / 3 of 3 held, open +30.9%)
    if dog and lg == "ncaab" and c.get("odds", 0) <= 350 and (c.get("ats_gap") or 0) >= sports.NCAAB_ATS_GAP:
        t.append("college hoops hot-ATS dog, gap 3+ (fade)")   # the hot side as a dog -9.4% on 1,656 (1 of 5 / 0 of 3)
    if not dog and lg == "ncaab" and -150 <= c.get("odds", 0) <= -101 and c.get("ats_gap") is not None \
            and c["ats_gap"] <= -sports.NCAAB_ATS_GAP:
        t.append("college hoops cold-ATS fav -101..-150, gap -3")   # +1.1% on 811 (3 of 5 / 2 of 3, the open +7.5%) vs -4%
        #   for the band - a LEAD on the moneyline (only the spread side is a weight); the owner's 'slight favorites'
    if dog and lg == "ncaab" and c.get("odds", 0) <= 350 and (c.get("reb_gap") or 0) >= sports.NCAAB_REB_GAP_BIG:
        t.append("college hoops dog out-rebounding by 8+ a game")   # +10.0% on 397 (4 of 5 seasons up, the open +8.4%)
    if not dog and lg == "ncaab" and -200 <= c.get("odds", 0) <= -101 and c.get("reb_gap") is not None \
            and c["reb_gap"] <= -sports.NCAAB_REB_GAP:
        t.append("college hoops fav -101..-200 out-rebounded by 6+ a game (fade)")   # -17.9% on 368 at 8+ (0 of 5 up)
    # 11/3 FABLE - COLLEGE HOOPS KNOWLEDGE (A) (results/studies/cbb_knowledge_a/; the weights live in sports.py):
    if dog and lg == "ncaab" and c.get("odds", 0) <= 350 and c.get("long_out"):
        t.append("college hoops dog, a regular out 4+ games (fade)")   # BUILT as a -2 dog_spots weight
        #   (sports.mark_ncaab_long_out): -15.0% on 847 vs -8.2% (0 of 2 train / 0 of 3 held out up, the open -21.8%)
    if dog and lg == "ncaab" and c.get("odds", 0) <= 350 and c.get("race_dog"):
        t.append("college hoops dog 5+ games back vs a contender, Feb-Mar (fade)")   # BUILT as a -3 dog_spots weight
        #   (sports.mark_ncaab_race): -31.2% on 664, 8 of 8 seasons down, the open -29.3% - its live record
    if dog and lg == "ncaab" and c.get("odds", 0) <= 350 and c.get("ncaab_new_coach") and _month(c) in sports.NCAAB_NEW_COACH_MONTHS:
        t.append("college hoops dog, first-year coach, Jan-Mar (fade)")   # a LEAD (the favorite is the weight):
        #   -10.6% on 2,208 vs -6.6% (0 of 5 train up, 1 of 3 held, the open -10.8%) - the new coach's team fades late
    if dog and lg == "ncaab" and c.get("odds", 0) <= 350 and c.get("def_first") and c.get("opp_off_low"):
        t.append("college hoops defense-first dog vs a bottom-third offense")   # a LEAD (the s7 dog view): +14.0% on 313
        #   (train 1 of 2 up, held out 3 of 3, the open +13.3%) vs -7.3% for every dog - z 1.9, tracked only; judge at 50
    if dog and lg == "ncaab" and c.get("odds", 0) <= 350 and c.get("off_first") and _month(c) in ("01", "02", "03"):
        t.append("college hoops offense-first dog, Jan-Mar (fade)")   # a LEAD (sports_ncaab_box.identity - a top-third
        #   offense without a best-third defense): -15.1% on 1,283 vs -8.9% (0 of 2 / 0 of 3, the open -17.6%) - but the
        #   dose is odd (the worst defenses -9.0%) and Nov-Dec flips (+4.7%): tracked only, never a weight
    # 11/4 FABLE - COLLEGE HOOPS EXPERT KNOWLEDGE (results/studies/cbb_expert_1104/): the two weights' live records,
    # the dose, and five LEADS (tracked only, never a weight) - judge each at 50
    if dog and lg == "ncaab" and c.get("odds", 0) <= 350 and c.get("star_back"):
        t.append("college hoops dog, top scorer's 2nd game back (fade)")   # BUILT as a -3 dog_spots weight: -51.1% on
        #   87 (0 of 5 seasons up, the open -40.6%); the side ATS -25.0% on 240
    if not dog and lg == "ncaab" and sports.NCAAB_STAR_BACK_FAV_BAND[0] <= c.get("odds", 0) <= sports.NCAAB_STAR_BACK_FAV_BAND[1] and c.get("star_back"):
        t.append("college hoops fav -101..-250, top scorer's 2nd game back (fade)")   # BUILT as -0.03 on its read: -17.7% on 62
    if lg == "ncaab" and c.get("opp_star_back") and (dog or -250 <= c.get("odds", 0) <= -101) and c.get("odds", 0) <= 350:
        t.append("college hoops side vs a top scorer's 2nd game back")   # the mirror: the favorite across -151..-250
        #   +20.8% on 40 (3 of 3 held), the dog across +10.8% on 72; the side ATS +15.9% on 240 (5 of 5 up)
    if dog and lg == "ncaab" and c.get("odds", 0) <= 350 and c.get("ncaab_road_cold"):
        t.append("college hoops road dog 6+ short of its number on the road (fade)")   # BUILT as a -2 dog_spots weight:
        #   -15.9% on 735 (8 of 8 seasons down, the open -16.1%) vs -6.8%
    if dog and lg == "ncaab" and c.get("odds", 0) <= 350 and c.get("top_out") and (c.get("top_out_run") or 0) >= sports.NCAAB_TOP_OUT_LONG:
        t.append("college hoops dog, top scorer out 5+ games (fade)")   # the built -2's dose (+1): -24.7% on 250 (0 of 5 up)
    if dog and lg == "ncaab" and c.get("odds", 0) <= 350 and c.get("cold_shoot") and _month(c) in ("01", "02", "03") \
            and (c.get("ncaab_skid") or 0) < sports.NCAAB_SKID:
        t.append("college hoops cold-shooting dog, Jan-Mar (fade)")   # a LEAD: eFG% last 5 at least 4 under its season
        #   -15.5% on 818 with no skid (4 of 5 seasons down, 2025 +5%, the open -12.7%) vs -8.4% - never a weight
    if dog and lg == "ncaab" and c.get("odds", 0) <= 350 and c.get("hot_deep") and not c.get("home") and not c.get("neutral"):
        t.append("college hoops 3P-hot road dog (fade)")   # a LEAD: 3P% last 5 +6 over its season, 2P% not up (3P luck)
        #   -25.0% on 318 (4 of 5 down, 2025 +16%, the open -26.0%) vs the 2P-hot road dog +3.4%
    if dog and lg == "ncaab" and c.get("odds", 0) <= 350 and (c.get("opp_turmoil") or 0) >= 2:
        t.append("college hoops dog vs a team that lost 2+ rotation men in 3 weeks")   # a LEAD: 87 sides in five seasons,
        #   the dog across +4.8% on 29 (the vig) - the owner's 'team in shambles', tracked live
    if dog and lg == "ncaab" and c.get("odds", 0) <= 350 and c.get("opp_top_out") and _month(c) in ("11", "12"):
        t.append("college hoops dog vs a top scorer out, Nov-Dec")   # a WATCH: +20.8% on 83 (Jan-Mar -6.8%, all -2.2%)
    if dog and lg == "ncaab" and 100 <= c.get("odds", 0) <= 200 and c.get("upset_winner"):
        t.append("college hoops upset winner (beat a top-25 team as a +150 dog), a dog again +100..+200")   # a LEAD:
        #   +26.7% on 117 (3 of 5 train, 3 of 3 held, the open +22.1%, z 2.4); +201..+350 +0.6% - the owner's confidence spot
    if dog and lg == "ncaab" and c.get("odds", 0) <= 350 and c.get("dog_good") is not None:
        if c["dog_good"] and not c["dog_bad"]:
            t.append("college hoops dog, 1+ good fact and no bad fact")   # the 11/3 (A) dog view's STACK: +14.5% on 337
        elif len(c["dog_bad"]) >= 2:
            t.append("college hoops dog, 2+ bad facts (fade)")   # -16.0% on 1,801 - the facts add up (sports.ncaab_dog_good_bad)
    if dog and lg == "ncaab" and c.get("odds", 0) <= 350 and ncaab_newlook_dog(c):
        t.append("college hoops new-look dog (transfer-heavy), games 6-10")   # 11/3 DEEP study 5 (a LEAD, tracked
        #   only): a dog whose roster leans on strong D1 transfers (sports_ncaab_roster.tin_m 0.03+, the top third) in
        #   its games 6-10 +9.8% on 380 (train 2022-23 +2.3%, held out +29.0% / +4.1%; the open +5.4%) vs -5.6% for the
        #   other dogs; the study's Elo version +13.8% on 401 (4 of 4 up) - but a narrow window found by looking
        #   (games 1-5 -15%, 11-15 +2%), ~160 cells, z 1.4-2.0, and the same teams as favorites LOSE (-10%): never a weight
    if dog and lg == "ncaab":                                # 🔍🏀 11/4 DOG EXPERT: the college hoops gap play's bands
        t.extend(gap_band(c))                                #   (its 50-play judge by gap) and the dog read's gate
        try:
            if road_dog_read_3(c, sports):                   # 🐶 11/17: the slot's road gate of 3 (its own forward record -
                t.append(ROAD_DOG_READ_3_TAG)                #   never the "read 4+" tag, whose cell is every 4+ dog)
                t.append(DOG_READ_3_4_TAG)                   #   (the 11/15 lead's row keeps logging the whole 3-4 band)
            elif sports.ncaab_dog_read_ok(c):
                t.append("college hoops dog read 4+")        # +16.5% on 600 at the close (5/5 train, 3/3 held, open +11.5%)
                if dog_read_left_out(c, sports):
                    t.append(DOG_READ_LEFT_OUT_TAG)
            elif home_dog_cut(c, sports):
                t.append(HOME_DOG_CUT_TAG)
            elif dog_read_3_4(c, sports):
                t.append(DOG_READ_3_4_TAG)
        except Exception:                                    # noqa: BLE001
            pass
    # 11/3 FABLE - COLLEGE HOOPS KNOWLEDGE (B) (results/studies/cbb_knowledge_b/ s3 / s6): the owner's 'good slight
    # favorites' - two LEADS, tracked only, never a weight (looked-for cells among ~250; each a single idea)
    if lg == "ncaab" and not dog and HOOPS_SLIGHT_BAND[0] <= c.get("odds", 0) <= HOOPS_SLIGHT_BAND[1]:
        if hoops_march_home_fav(c):
            t.append("college hoops home slight fav -101..-150 in March")   # s6 (a): +9.4% on 255 at the close (train
            #   2018-22 +11.1%, 5 of 5 up; held out 2023-25 +7.0%, 2 of 3; the open +6.7%) vs -4.3% for every slight
            #   favorite and -2.5% for the February home favorite; the whole March favorite pool sits at the vig
        if hoops_glass_eff_fav(c):
            t.append("college hoops home slight fav out-rebounding by 4+, efficiency read 3+ over")   # s3 B: +13.2% on
            #   151 (box seasons 2021-22 +20.5%, 2 of 2; held out 2023-25 +8.7%, 3 of 3; the open +8.3%) vs +4.8% on 314
            #   for the glass alone and -2.9% for the efficiency agreement alone at home; fires once both teams have
            #   5 box games (~mid-November)
    if dog and lg == "nba" and c.get("odds", 0) <= 350 and nba_rest_stack(c):
        t.append("NBA dog on 2+ days off vs a team on a back-to-back")   # 11/2 daily study 3 (rest stacking): the dog
        #   with 2+ nights off vs a b2b team +6.2% on 104 train (2016-22, 3 of 5 up) / +13.4% on 65 held out vs -0.1% /
        #   -6.3% for the 1-day-off dog vs a b2b; the 2020-23 morning price +12.3% on 56 vs -7.7%; the same side as a
        #   -151..-300 favorite +6.2% vs -5.9%, ATS +0.6% vs -5.5% - one sign everywhere, but z 0.8 on 169: a dose of the
        #   BUILT +3 rested_vs_b2b, tracked only, never a second weight
    if dog and lg == "nba" and mo.get("last_upset") and c.get("odds", 0) >= sports.NBA_UPSET_DOG_MIN:
        t.append("NBA dog off an upset win, still +180 or longer")   # 10/24 dog-eye study: a LEAD (train +7.2% on 538,
        #                                                             4 of 7 seasons; holdout +1.1% on 73) - tracked, never a weight
    if dog and lg == "nba" and (mo.get("slate") or 0) >= sports.NBA_SLATE_BIG:   # 10/28 studies (a weight): its own record
        t.append("NBA dog on a 12+ game slate")
        if c.get("home"):                                     # 10/28 big-slate studies: a LEAD (tracker only, no extra
            t.append("NBA home dog on a 12+ game slate")      # weight) - the home dog carried the slate edge a little
            #                                                   better in every slice (lift +1.4 / +7.6 / +7.2 over the
            #                                                   big-slate base; z under 1.5) - one of 2 traits of 22 that did
    if dog and lg == "nba" and mo.get("opp_next_soft"):       # 10/28 (a weight, a fade): the favorite's next game is soft
        t.append("NBA dog, favorite's next game is soft (fade)")
        if WEEKLY_1228_FROM and (sports.pt_day(c) or "") >= WEEKLY_1228_FROM:   # 12/28 weekly: the -2's judge, fresh rows
            t.append(NBA_SOFT_NEXT_JUDGE_TAG)
    if dog and lg == "nba" and mo.get("opp_heavy_last"):      # 10/28 LEAD (tracker only): the favorite's top 3 men went
        t.append("NBA dog vs a favorite whose top 3 played 38+ last game")   # 38+ minutes last game, no overtime
    if lg == "nfl" and not dog and NFL_LOCK_MIN_FAV <= c.get("odds", 0) <= NFL_LOCK_MAX_FAV and lock_grade(c) \
            and nfl_month(c) in NFL_LOCK_COLD_MONTHS:         # 10/30 NFL unit-play studies: a LEAD, tracked only
        t.append("NFL Lock-grade small favorite in September / December+ (fade)")   # the -101..-150 favorite the engine
        #   calls Lock grade: September -30.5% on 25 (2 of 7 seasons up), Dec+ -33.9% on 26 (1 of 6 up), Oct-Nov +13.0% on
        #   62 (5 of 7) - every -101..-150 favorite leans the same way (Sep -13.2% on 122, Dec+ -10.0% on 137, Oct-Nov
        #   -1.1% on 260); three cells of one cut on small counts - never a weight, never a sizing rule till it's tracked
    if lg == "nba":                                           # 10/21 underdog studies' score (weights)
        nw = sports.nba_dog_weights(c)
        if nw >= 2 * sports.NBA_DOG_W:
            t.append("NBA dog, 10/21 dog score +4 or more")
        elif nw <= -2 * sports.NBA_DOG_W:
            t.append("NBA dog, 10/21 dog score -4 or less (fade)")
    if lg == "nhl" and c.get("ot_last") in ("ot_win", "ot_loss", "so_win"):   # 10/18 study (a weight)
        t.append({"ot_win": "NHL side off an OT win", "ot_loss": "NHL side off an OT loss (fade)",
                  "so_win": "NHL side off a shootout win (fade)"}[c["ot_last"]])
    if dog and lg == "nhl" and (c.get("pyth_luck") or 0) <= sports.PYTH_UNLUCKY:   # 10/17 study (a weight)
        t.append("NHL dog, record 10+ under its goals")
    if lg == "nhl" and c.get("odds", 0) >= sports.NHL_LONG_DOG:   # 10/17 study (built as a weight): its live record
        t.append("NHL dog +220 or longer (fade)")
    if dog and lg == "nhl" and c.get("odds", 0) <= 350 and (c.get("drift") or 0) >= 0.02:   # the BUILT drift -4 (the money ran
        t.append("NHL dog, the money left it 2+ since the open (fade)")   # away since the open) - re-confirmed on the 11/2
        #   paid 2021-23 history at the 8 AM price: -19.2% on 579 vs -10.8% for every dog, 0 of 3 seasons up, z -3.9 - its live record
    if dog and lg == "nhl" and sports.sports_goalies.n1_sat_points(c):   # 11/6 daily s10 (BUILT as a -1 weight): its live
        t.append("NHL rested dog, its #1 goalie sat the last 2+ (fade)")  # record (-10.1% on 669 sides 2016-26, train 4/5
        #   down, held 3/4 down, the open agrees) - judge at 50; the flagged dogs beating their price = the weight comes off
    if dog and lg == "nhl" and sports.hot_dog(c):            # 10/29 ten hockey studies (built as a -2 weight): its live record
        t.append("NHL dog on a 3+ game win streak (fade)")   # (-10.5% train / -13.3% held out vs the band's -6.9% / -3.8%)
    if dog and lg == "ncaaf" and c.get("raw_own") is not None and c.get("p_market") is not None \
            and c["raw_own"] - c["p_market"] >= 0.10:            # (10/17: the RAW ratings read - the college board's
        #                                                      edge_own IS the market, so the old test never fired)
        t.append("college dog, engine 10+ over the books")   # the owner, 10/16 (Tulane): "lay off" - but keep its live
        #                                                      score (the posted / pulled ones went 0-6 through 10/16)
    if dog and lg == "ncaab" and c.get("odds", 0) <= 150 and c.get("eff_p") is not None \
            and c.get("p_market") is not None and c["eff_p"] - c["p_market"] >= 0.03:
        t.append("college hoops short dog the efficiency read is 3+ over")   # 11/3 DEEP s_short_dog.py: +3.9% on 2,687
        #   at the close 2018-25 (train +2.6%, 4 of 5 up; held out +6.0%, 3 of 3) vs -2.8% for every short dog and -5.2%
        #   when the read is against it - but z 1.8, no dose (edge 3-6 +6.9%, 6-10 +2.5%, 10+ +1.3%), the open +0.5%,
        #   one of 110 hunt cells: a LEAD, tracked only (judge at 100)
    if dog:
        try:
            sc = round(sports.dog_score(c), 2)
        except Exception:                                    # noqa: BLE001
            sc = None
        if sc is not None:
            if lg == "nfl" and sc >= sports.DOG_GATE:
                t.append("dog score NFL 8+")
            if lg == "nhl" and sc >= sports.NHL_DOG_GATE:
                t.append("dog score NHL 6+")
            if lg == "nhl" and 0 < sc < sports.NHL_DOG_GATE:
                t.append("hockey dog score 0-6")
            if lg == "ncaaf" and sc >= sports.NCAAF_DOG_GATE:
                t.append("dog score college 4+")
        for k, name in (("bye", "off a bye"), ("mnf", "Monday night dog"), ("neutral", "neutral-site dog")):
            if mo.get(k):
                t.append(name)
        if (mo.get("win_pct") or 0) >= 0.70 and lg == "ncaaf":
            t.append(".700 college dog")
        if lg == "ncaaf" and c.get("big_cover"):
            t.append("college dog off a 21+ cover (fade)")
        if lg == "ncaaf" and c.get("odds", 0) <= sports.DAILY_DOG_MAX:   # 10/28 college weeknight dog studies (LEADS,
            if c.get("home") and weeknight(c):                #  tracked only, never a weight): the Tue-Fri HOME dog lost in
                t.append("college weeknight home dog (fade)")   # every slice (-25.2% on 83 train, -16.4% / -18.0% / -34.5%
                #                                                held out, 138 games); weeknight dogs as a group carry
                #                                                nothing (-17.2% train, +0.4% / +7.2% / 4-11 held out)
            if beat_good_last(c):
                t.append("college dog off a win over a winning team (fade)")   # the owner's NM St story runs the wrong
                #                                                way: -26.7% on 147 train (0 of 4 up), -11.5% / -11.1% / 5-5
            if bowl_need1(c):
                t.append("college dog needing its 6th win (fade)")   # 10/31 daily study 3 (the bowl chase), FBS vs
                #   FBS 10/20-11/30: +6.5% on 68 train (2018-22) then -21.4% / -17.9% / -26.0% held out (2023-25) and
                #   ATS -13.9% held (base -4.7%) - the market now pays up for 'they need it'; train never agreed - a LEAD
            t.extend(gap_band(c))                             # 10/30 college unit-play studies: the 🔍 gap play's bands
            #                                                   split for its 50-play judge (tracker only, no weight)
        if lg == "nfl" and tuple(mo.get("record") or ()) == (0, 2):
            t.append("NFL 0-2 dog")
        if (mo.get("win_streak") or 0) >= 3 and lg == "nfl":
            t.append("NFL dog 3+ win streak")
        try:
            if sports.sharp_dog(c):
                t.append("sharp dog: line to it + money over tickets")
        except Exception:                                    # noqa: BLE001
            pass
        try:                                             # the owner, 10/1 (the Jaguars): "if the engine's right,
            own = (c["edge_own"] + 1) / c["dec"]         # it beat the line - it should believe in itself." Track every
            if own - (c.get("p_market") or 1) >= 0.12:   # dog the engine's own read likes 12+ pts over the line
                t.append("engine read 12+ over the line (believe it?)")
        except (KeyError, TypeError, ZeroDivisionError):
            pass
        if c.get("dh_game2"):
            t.append("MLB doubleheader game-2 dog")
        if lg == "nba" and not c.get("home") and c.get("odds", 0) <= 350 and nba_early_west(c):
            t.append("NBA West road dog, early tip in the East (fade)")   # 10/26 daily study: 10-36 -40.9% train
            #   (1 of 7 seasons up), 0-8 in 2025, ATS 16-28 / 1-7 - a LEAD on 54 games, tracked only, never a weight
        if lg == "nfl" and mo.get("last_pts") is not None and mo["last_pts"] <= 10:
            t.append("NFL dog scored 10 or fewer last game")
        if lg in ("nba", "nhl") and c.get("odds", 0) <= 350 and slow_starts(c):
            t.append("NBA / NHL dog, lost the 1st quarter / period 3 straight (fade)")   # 10/28 daily study: NBA dogs
            #   -9.7% on 861 train / -17.1% on 99 held out (the dog base -3.7% / -6.7%), NHL dogs -16.1% on 347 / -12.6%
            #   on 29 (base -6.6% / +1.9%), worse than teams with the same last-3 results in train; but z only -1.2 / -1.6,
            #   2026 NHL +27% on 9, NBA none yet, NHL favorites the other way - tracked only, never a weight
        if lg in sports.MKT_TREND_LEAGUES and c.get("odds", 0) <= 350:   # 10/30 daily study 2 (the market's last-3-games
            if sports.market_fade_spot(c):                                #  move on this team): the fade is BUILT as a -2
                t.append("NBA / NHL dog, the market faded its last 3 games (fade)")   # weight in the NBA (the NHL weight came
                #   off 11/2 - the 2021-23 odds history said nothing; the NHL side keeps its live record here)
            elif (c.get("mkt_trend") or 0) >= sports.MKT_FADE_SUM and lg in MKT_BACKED_LEAGUES:
                t.append("NBA / NHL dog, the market backed its last 3 games")   # the mirror: a LEAD, tracked only (NBA
                #   +9.9% / NHL +11.9% at the open on 501 / 392, at the close +7.8% / +7.2%, 2023 train small) - no weight
        if lg == "nhl" and c.get("odds", 0) <= 350 and nhl_four_in_six(c):
            t.append("NHL dog, 4th game in 6 nights (fade)")   # 10/30 daily study 5: -8.4% on 716 train (2018-22, 2 of 5
            #   up) / -9.5% on 476 held out (2023 -8.3, 2024 -11.9, 2025 -10.1) vs -1.7% / -2.1% for the rested base; but
            #   the rested team across it is NOT up (-4.6% / -2.7%) and z -1.7 held - tracked only, never a weight
        if lg == "nfl" and c.get("odds", 0) <= 350:          # 10/29 daily studies: LEADS, tracked only, never a weight
            sh = h1_share(c)
            if sh is not None:
                t.append("NFL dog, 1st-half spread 60%+ of the full" if sh >= H1_SHARE_BIG
                         else "NFL dog, 1st-half spread under 60% of the full (fade)")
            #   the book's 1st-half spread / the full spread (2.5+): NFL dogs at 0.60+ +7.2% on 537 train / +21.7% on 99
            #   (2025) / -5.5% on 41 (2026); under 0.60 -20.9% / -12.9% / -17.8% (685 in all) - inside every spread size,
            #   total, home / road and season; but college runs the OTHER way (0.60+ -7.5% on 1,308), the NBA only a
            #   hair the same way, ATS mixed, no known reason - and the 1st-half line is often not up at 8 AM
            if dog_run(c, 4):
                t.append("NFL dog, a dog in each of its last 4 (fade)")   # -18.3% on 232 train (1 of 7 up), -13.3% on 34
                #   (2025), 2026 -4.2% on 9; the dose 3 / 4 / 5 / 6 straight -9.6 / -17.2 / -19.2 / -20.1%; college flat
            if across_engine_lock(c):                         # 10/30 NFL unit-play studies: a LEAD, tracked only
                t.append("NFL dog across the engine's Lock-grade small favorite")   # the favorite -101..-150 the engine
                #   calls Lock grade (blend 56%+, own read over the price) lost -10.4% on 76 train / -1.3% on 37 held out
                #   at the close and -15.5% / -16.0% at the first fair early number; the dog across it +6.6% / +8.7% at the
                #   close (5 of 7 seasons up, z under 1) - never a weight (the engine never fights its own read; the 10/17
                #   NFL lock hunt had the own-read gap as noise)
        if c.get("opp_sv_slump"):
            t.append("NHL dog vs a slumping goalie (fade)")
        if c.get("west_trip_dog"):
            t.append("East home dog vs West favorite (fade)")
        if c.get("key_out_me") and lg in ("nfl", "ncaaf"):
            t.append("football dog, key player out (fade)")
        if lg == "nfl" and mo.get("vs_bye"):                  # 11/15 FABLE 10 STUDIES S1 (nflverse closes 2006-26): the NFL
            t.append(NFL_VS_BYE_TAG)                          # dog on a normal week facing a team off its bye -18.8% on 234
            #   (train -15.1% / held -23.5%, 15 of 21 seasons down, won 29.9% vs 35.6% priced) - the -3 weight's forward
            #   record (sports.NFL_VS_BYE_PTS, from the 11/16 games)
        if lg == "nfl" and (c.get("depth_gap") or 0) >= 2:    # 11/11 THE BOOK, study 8 (nflverse reports x snaps,
            t.append("NFL dog, 2+ more regulars out than the favorite (fade)")   # 2016-26): the dog missing 2+ starters'
            #   worth more than the favorite won 28.9% vs the close's 33.5% on 415, 9 of 11 seasons down - the depth
            #   weight went to 1 point a regular (sports.DEPTH_PTS_1113); this is its forward record
        if lg == "nfl" and (c.get("ol_gap") or 0) >= 2:       # 11/19 FABLE - THE OFFENSIVE LINE (results/studies/oline_1119):
            t.append("NFL dog, 2+ more starting linemen out than the favorite (fade)")   # that dog -29.8% on 96 at the
            #   close 2016-26 (train -20.1% / held -39.6%, 9 of 11 seasons down, won 25.3% vs 34.3% priced) - the thin-line
            #   weight's forward record (sports.OL_GAP_PTS, from the 11/20 games)
        g4 = mo.get("go4_gap")
        if g4 is not None:
            import sports_go4
            if g4 <= sports_go4.GAP_LO:
                t.append("timid 4th-down dog (fade)")
            elif g4 >= sports_go4.GAP_HI:
                t.append("bold 4th-down dog")
    else:
        if lg == "nhl" and c.get("w_p") is not None:
            t.append("hockey fav weighed UP" if c["w_p"] > (c.get("p_market") or 0) else "hockey fav weighed DOWN (fade)")
        if -150 <= c.get("odds", 0) <= -101 and c.get("w_p") is not None and c.get("p_market") is not None \
                and c["w_p"] <= c["p_market"] - sports.LEAN_WEIGHED_UNDER + 1e-9:
            t.append(f"small fav, weighed read 2+ under the market (fade) - {lg}")   # 11/11 THE BOOK, studies 5 / 6: every
            #   sport's -150..-101 favorite the engine's own weights are against (-16.1% on 1,111 in the replay, 0 of 4
            #   seasons up) - by sport, football included, so the lean rule (sports.lean_weighed_under: hockey / NBA /
            #   college hoops / baseball) has a forward record and football's opposite sign gets judged too
        if any("West Coast favorite" in r for r in c.get("reasons") or []):
            t.append("West Coast road fav in the East")
        if c.get("hoops_inside"):
            t.append("hoops fav wins inside")
        if any("12+ innings" in r for r in c.get("reasons") or []):
            t.append("MLB scoring-drought fav")
        if lg == "ncaaf" and -150 <= c.get("odds", 0) <= -101 and (pyth_luck(c) or 0) <= UNLUCKY_FAV:
            t.append("college small fav, record 0.15+ under its points (fade)")   # 10/27 daily study: -101..-150
            #   favorites whose record sits 0.15+ under its points-for / against: -22.2% on 112 (train 2 of 7 up,
            #   2023+ -27.9%, holdout -38% on 14, 2026 -13% on 24, early price -30%; dose 0.10 -6% / 0.20 -30% /
            #   0.25 -42%), but the NFL cell is flat (-3.9% on 47) - tracked only, never a weight
        if lg == "ncaaf" and -150 <= c.get("odds", 0) <= -101 and c.get("dec") and c.get("w_p") is not None \
                and c["w_p"] * c["dec"] > 1 and not sports.own_beats(c):
            t.append("college small fav: weighed read over the price, own read under")   # 10/31 college sweep: the
            #   favorite the weights (rule A, off-a-loss, depth) carry over the price but the 10/18 own-read rule keeps off
            #   the board - the funnel replay 24-13 +17.3% train / 10-5 +21.7% held out (4 of 4 seasons), but the 10/30
            #   study's same cell over the odds history 79-54 +6.9% with train 2020-23 -7.4%, and ~60 cells looked at -
            #   a LEAD, tracked for its own record (judge at 30), never a play
        if lg == "ncaaf" and -150 <= c.get("odds", 0) <= -101 and shredded_loss(c):
            t.append("college small fav off a loss allowing 40+ (fade)")   # 10/28 daily study: -28.3% on 142 vs -15.6%
            #   for every band favorite off a loss (train 0 of 7 up, 2023+ -22.6%, holdout -35% on 17, early price -26%,
            #   ATS -32%; the dog across +35.8% on 89) - but 2026 +2% on 18, no clean dose (0-20 allowed -25%, 30-39 -4.5%)
            #   and the NFL flat; it sits inside the BUILT off-a-loss fade (-3) - tracked only, never a weight
        if lg == "ncaab" and -150 <= c.get("odds", 0) <= -101 and hoops_early_away(c):
            t.append("college hoops small fav away from home, games 1-3 (fade)")   # 10/30 daily study 10 (college
            #   hoops prep): -101..-150 favorites on the road / at a neutral site in their first 3 games -18.1% on 95 train
            #   (2018-21, 1 of 4 up) / -12.1% on 84 held out (2022-25, 0 of 4 up) vs -4.1% for road favorites later; at
            #   home +2.1% - the open 10/16 'college hoops Locks small the first 2 weeks' question; tracked only
        if c.get("ncaab_away_fav"):                          # 11/3 college hoops (B) study 4b (BUILT as a -3 weight,
            t.append("college hoops small fav away from home, Nov-Dec (fade)")   # sports.weigh_ncaab_away_fav): its live
            #   record - -11.6% on 1,097 at the close 2018-25 (0 of 5 train, 0 of 3 held out up); judge at 50: the fade
            #   side winning 55%+ against a -125 average price = the weight comes off
        if c.get("ncaab_eff_fav"):                           # 11/3 DEEP college hoops efficiency model (BUILT as a -3
            t.append("college hoops slight fav the efficiency read is 3+ under (fade)")   # weight, sports.weigh_ncaab_eff_fav):
            #   its live record - -9.6% on 2,338 at the close 2018-25 (0 of 5 train, 0 of 3 held out up); judge at 50: the
            #   faded favorites running at or above -4.5% (every slight favorite's base) = the weight comes off
        if c.get("ncaab_new_coach_fav"):                     # 11/3 KNOWLEDGE (A) study 1 (BUILT as a -3 weight,
            t.append("college hoops small fav, first-year coach, Jan-Mar (fade)")   # sports.weigh_ncaab_new_coach_fav):
            #   -11.4% on 762 at the close 2018-25 (7 of 8 seasons down, the open -9.1%) vs -3.5%; judge at 50: the faded
            #   favorites at or above -3.5% = the weight comes off
        if c.get("ncaab_to_fav"):                            # 11/3 KNOWLEDGE (A) study 4 (BUILT as a -2 weight,
            t.append("college hoops small fav, turnover-prone (fade)")   # sports.weigh_ncaab_to_fav): -9.7% on 1,314
            #   2021-25 (0 of 2 train / 0 of 3 held out up, the open -7.2%) vs -4.2%; judge at 50 the same way
        if lg == "ncaab" and -150 <= c.get("odds", 0) <= -101 and hoops_rust(c):
            t.append("college hoops small fav off 7+ days vs a team in rhythm (fade)")   # 10/31 daily study 10: -17.9%
            #   on 167 train (2018-21, 1 of 4 up) / -12.3% on 243 held out (2022-25, 3 of 4 down) outside December vs
            #   -3.8% for every band favorite; ATS the same side -7.2% / -7.5% (Dec) vs -4.5%; but the December exam
            #   window itself +5.1% train, 10+ days no worse than 7+ - a LEAD, tracked only
        if lg == "nhl" and -150 <= c.get("odds", 0) <= -101 and c.get("absent"):
            t.append("NHL small fav, a top scorer out (fade)")   # 10/31 daily study 8: a -101..-150 favorite whose
            #   top-2 scorer (this season's points a game) missed the last game and is out again: -11.4% on 446 vs
            #   -3.2% for the band (train 2021-22 -3.7% vs -0.8%, held out 2023-25 -15.6%, 3 of 3 down) - the BUILT
            #   hockey absence penalty (top scorer -6 / top-2 -4 off the own read) is the right size; this is its live
            #   record, never a second weight
        if lg == "nba" and -150 <= c.get("odds", 0) <= -101 and nba_star40(c):
            t.append("NBA small fav, its top scorer just had 40+ (fade)")   # 11/2 daily study 4: the -101..-150
            #   favorite the game after its top scorer put up 40+: -15.5% on 104 train (2016-22, 1 of 5 up) / -12.0% on 64
            #   held out (2024 +15.5%), the 2020-23 morning price -17.3% on 70, vs -4.5% for the band; ATS -7.1% vs -4.2%;
            #   the -151..-300 favorite and the dogs at their base, z -2.0 - a LEAD, tracked only, never a weight
        if lg == "nba" and -150 <= c.get("odds", 0) <= -100 and halftime_comeback(c):
            t.append("NBA small fav off a 10+ halftime comeback win")   # 10/27 daily study: train +31.8% on 68
            #   (6 of 7 up, 8+ / 12+ the same sign) but holdout 2025 3-6 -42% and the NHL version flat - tracked only
        if lg == "nfl" and c.get("odds", 0) <= -151 and shootout_win(mo):
            t.append("NFL big fav off a 30-30 shootout win")         # 10/26 daily study: -151..-400 favorites that
            #   won a game both teams scored 30+ in: +20.2% on 62 (train 7 of 7 up, 2025 -11% on 8, early price +17%);
            #   college 35+ the same sign (+8.8% on 78) but not at 31+ / 42+; the bettable -101..-150 band doesn't
            #   hold - tracked only, never a weight
    if lg == "nhl" and c.get("nhl_fast_start_fav"):
        t.append("NHL fav -101..-250, a fast starter (1st-period excess +0.25+) (fade)")   # 11/9 daily s5 - BUILT as a -1
        #   weight on the favorite's read (-9.2% on 695, held 3 of 3 down, the open -8.8%); judge at 50
    gi = c.get("games_in") if lg == "ncaab" else None    # 🏀 11/3 college hoops (A) - results/studies/cbb_1103_a/
    if gi is not None:
        if sports.ncaab_early_road_dog(c):
            t.append("college hoops road dog, games 1-3 (fade)")   # s7 - BUILT as a -2 dog-score weight; its live
            #   record (ML -20.0% on 581, open -26.1%, ATS -16.4%, held 3 of 3 down). The weight came OFF 11/9 (its
            #   judge at 50 tripped: +23.5% on 53 - results/studies/daily_1109/s1); the tag keeps logging the raw cell
        if sports.ncaab_stack_side(c) and -250 <= (c.get("odds") or 0) <= -101:
            t.append("college hoops fav -101..-250, spread stack +0.05+")   # 11/11 FABLE b5 (a LEAD, no weight): the
            #   stack side's MONEYLINE as a favorite +10.6% on 358 at the close (held 3 of 3 up), ESPN's open +13.0% on 465
        if sports.ncaab_tp_lucky(c):
            t.append("college hoops side lucky from three, NET +5+ (fade)")   # 11/9 daily s2 - BUILT as weights (the
            #   favorite's read -2, the dog -1, the spread rank -0.02): ATS -10.1% on 5,668, held 3 of 3 down; judge at 50
        if sports.ncaab_neutral_back_dog(c):
            t.append("college hoops road dog, first game back from a neutral site (fade)")   # 11/5 daily s10 - BUILT
            #   as a -2 dog-score weight (-21.9% on 306, train 4/5 down, held 3/3 down, the open -26.9%); judge at 50
        if 100 <= c.get("odds", 0) <= 150 and gi + 1 <= 2:
            t.append("college hoops short dog +100..+150, games 1-2")   # s0 / s0b: opening week +14.6% on 273 (train
            #   +12.2% 3/5 up, held +21.0% 3/3 up) - but the sides that OPENED there +0.4% (the second check fails),
            #   +151..+200 next door -19.4%, ~50 cells (2-3 at |z| 2 by luck). A LEAD - games 1-2 stand in for the week
        if -150 <= c.get("odds", 0) <= -120 and gi + 1 <= 2:
            t.append("college hoops Lock-band fav -120..-150, games 1-2 (fade)")   # s6: days 0-7 -12.9% on 156
            #   (train 1/5 up, held -20.2% 3/3 down), days 8-14 +5.7% - the open 10/16 Lock question; tracked only
        if (c.get("drift") or 0) <= -0.08 and gi + 1 <= 6:
            t.append("college hoops side the line jumped 8+ to, games 1-6 (fade)")   # s2: following an 8+ point
            #   open->close move in the first 3 weeks -23.3% at the close on 104 (2023 / 2024 down, 2025 +3.8%) vs
            #   -8.1% later; fading it +17.6% - 3 seasons of opens only, a LEAD
    # 11/3 DAILY STUDIES (results/studies/daily_1103/): one WEIGHT's live record + four moneyline LEADS (tracked only)
    if dog and lg == "nba" and c.get("odds", 0) <= 350 and c.get("lost_man"):
        t.append("NBA dog that lost a 20+ minute man in its last 10 games (fade)")   # s7 / s7b - BUILT as a -2 dog-score
        #   weight (sports.NBA_LOST_MAN_PTS): the dog in games 4-10 after a rotation man left -19.7% on 284 (0 of 5 train
        #   up, 3 of 3 held down, the morning -16.5%); judge at 50 - the flagged dogs winning at the price = it comes off
    if dog and lg == "nba" and c.get("odds", 0) <= 350 and nba_lucky(c):
        t.append("NBA lucky dog (record 15+ pts over its margin), games 6-20 (fade)")   # s8: the early-season sample-size
        #   trap - a dog whose win % sits 0.15+ over its Pythagorean (exponent 14) in games 6-20 -31.9% on 77 (train
        #   -20.8%, 1 of 5 up; held out -100% / -69% / -38% / 2026 +19% on 4; the paid morning -44.0% on 28, 0 of 3), the
        #   same team as a favorite -17.5% on 50, ATS -22.3% held; but 77 bets and ~45 cells looked at - a LEAD only
    if dog and lg == "nba" and c.get("odds", 0) <= 350 and nba_beat_here(c):
        t.append("NBA dog that already beat this team on this floor this season (fade)")   # s9: the 2nd meeting 4+ days
        #   on, the dog that won the 1st meeting at the same venue -21.8% on 144 (train -29.1%, 0 of 5 up; held out
        #   -3.4% / -11.2% / -13.0%; the morning -48.0% on 40, 0 of 3) - "they already beat them here" is in the price
        #   and then some; 144 bets, ~45 cells - a LEAD only
    if lg == "nhl" and nhl_top_missed(c):                     # s6 / s6b: the NHL top scorer (points over the team's last
        if dog and c.get("odds", 0) <= 350:                   #   10 before its last game) MISSED THE LAST GAME - the side
            t.append("NHL dog, top scorer missed its last game (fade)")   #   -17.8% on 337 (train -21.4% 0 of 3 up, held
        elif -200 <= c.get("odds", 0) <= -101:                #   -18.1% / -6.4%), the dog -32.2% on 163 (morning -63%),
            t.append("NHL fav -101..-200, top scorer missed its last game (fade)")   #   and BACK tonight still -20.9%
        #   on 110 (fav -20.1% on 49) - the part the built report penalty (sports_absences, -6 when he's OUT) can't see;
        #   out again tonight = that penalty's cell (dog -34.7%). Tracked next to it, never a second weight yet
    # 11/4 DAILY STUDIES (results/studies/daily_1104/): one WEIGHT's live record + two moneyline LEADS (tracked only)
    if dog and lg == "ncaaf" and c.get("odds", 0) <= 350 and c.get("int_unlucky"):
        t.append("college football dog, interception-unlucky (-0.5 a game or worse)")   # s1 / s1b - BUILT as a +2
        #   dog-score weight (sports.NCAAF_INT_LUCK_PTS): the college dog whose season INT margin runs -0.5 a game or
        #   worse +20.4% on 277 (3 of 3 train up, held 2024 / 2025 / 2026 up, the first fair +25.1%); judge at 50 -
        #   the flagged dogs losing at the price = the weight comes off
    # 11/10 DAILY STUDIES 4 / 8 (results/studies/daily_1110/): the scoreboard over the yards (sports.mark_football_yard_luck)
    if dog and c.get("odds", 0) <= 350 and c.get("yard_lucky") and lg in ("ncaaf", "nfl"):
        t.append("college football dog, scoreboard 6+ a game over its yards (fade)" if lg == "ncaaf" else
                 "NFL dog, scoreboard 4+ a game over its yards (fade)")   # college BUILT as a -1 dog-score weight
        #   (sports.NCAAF_YARD_LUCK_PTS; -12.7% on 328, 6 of 6 seasons down, the first fair -17.0%) - judge at 50: the
        #   flagged dogs beating their price = it comes off. The NFL is a LEAD only (-17.6% on 146, train flat)
    if lg == "ncaaf" and c.get("qb_carousel") and -250 <= c.get("odds", 0) <= -101:
        t.append("college football fav -101..-250 on its 3rd+ QB this season (fade)")   # 11/7 daily (s1b) - BUILT as
        #   a -2 weight on the favorite's read (sports.NCAAF_FAV_QB3_W): -27.4% on 73 (held 3 of 3 down, the first fair
        #   -24.2%); judge at 50 - these favorites winning at their price = the weight comes off
    if dog and lg == "nhl" and c.get("odds", 0) <= 350 and nhl_vs_new_city_b2b(c):
        t.append("NHL dog vs a favorite on a road-road back-to-back in a new city")   # s6: the shape of the b2b - the
        #   rested dog across a favorite that played on the road last night and flew to a NEW city for tonight +12.5%
        #   on 182 (train +6.9% 3 of 4 up, held 2022-25 4 of 4 up) vs +3.4% for every rested dog vs a b2b; the b2b
        #   side itself -20.9% as a dog (0 of 4 up). A dose of the built rested_vs_b2b +3 - a LEAD, judge at 50
    # 11/8 DAILY STUDIES (results/studies/daily_1108/): one WEIGHT's live record + one LEAD (tracked only)
    if lg == "nba" and c.get("opp_star_dud") and -250 <= c.get("odds", 0) <= -101:
        t.append("NBA fav -101..-250 vs a team whose star shot under 35% last game (fade)")   # s7 / s7b - BUILT as a -1
        #   weight on the favorite's read (sports.NBA_FAV_STAR_DUD_W): -11.9% on 350 (train 0 of 5 up, held 3 of 3 down,
        #   ESPN's open -6.9%); Oct-Dec only -1.8% - judge at 50: these favorites winning at their price = it comes off
    if lg == "nhl" and -250 <= c.get("odds", 0) <= -101 and c.get("g_role_me") is False and not c.get("b2b_me"):
        t.append("NHL fav -101..-250 on its backup, rested night (fade)")   # s6: the favorite starting a goalie who isn't
        #   its #1 on a night it ISN'T on a back-to-back -9.1% held 2023-25 on 989 (3 of 3 down; ESPN's open -10.1% on
        #   1,035) vs -3.4% with its #1 - but the train half (2021-22) +2.1% and 2026 +5.9% on 56: a LEAD, judge at 50
    if dog and lg == "nba" and c.get("odds", 0) <= 350 and nba_star_third_back(c):
        t.append("NBA dog, top scorer's 3rd game back (fade)")   # s8: the NBA top scorer (season points a game) who
        #   missed 2+ straight and has played 2 since - the dog in his 3rd game back -35.8% on 107 (train -35.6%, 4 of
        #   5 down; held +6.3% / -56.3% / -43.1%; the paid morning -12.3% on 49), the side ML any -17.0% on 334; his
        #   2nd game back (the college hoops weight's cell) is nothing here (+4.8%). ~100 cells looked at - a LEAD only
    # 11/11 DAILY STUDIES 9 (results/studies/daily_1111/s9_football_flip.py + s9b_flip_placebo.py): THE LINE FLIP - a LEAD,
    #   tracked only (never read by the board), from the 11/12 Pacific game day
    flip = football_flip(c) if sports.pt_day(c) >= FLIP_FROM else None
    if flip == "fav":
        t.append("football fav -101..-150, the dog at the first fair number (fade)")   # -13.6% on 309 at the close
        #   (NFL -12.5% / college -14.2%; train 2020-22 -4.0%, held 2023-25 3 of 3 down -21.4%) vs -4.9% for the favorites
        #   all week - but the move SIZE carries most of it (all-week favorites matched on the move: 109 of 500 draws as
        #   bad), so a LEAD: judge at 50
    elif flip == "dog":
        t.append("football dog +100..+150, the favorite at the first fair number")   # the mirror: +18.4% on 109 (train
        #   3 of 3 up, held +11.1%) vs -2.0% for the dogs all week in the same band - same games, a LEAD
    # 11/11 FABLE: BEATING THE LINE ON THE EARLY PLAYS (results/studies/early_1111/) - three LEADS, tracked only (never
    #   read by the board), from the 11/12 Pacific game day
    if sports.pt_day(c) >= EARLY_LINE_FROM:
        t += early_line_tags(c)
    t += cbb10_tags(c, sports)                               # 11/12 FABLE: 10 college hoops studies (one built weight's
    #   record + four moneyline LEADS, from the 11/13 Pacific game day)
    t += fifteen_tags(c, sports)                             # 11/12 FABLE: 15 studies - two NHL big-favorite LEADS
    t += deep_tags(c, sports)                                # 11/12 FABLE DEEP PROGRAM: two moneyline LEADS
    t += money_check_tags(c, sports)                         # 11/12 DAILY: football's re-based money check, both halves
    t += fourth_down_tags(c, sports)                         # 11/12 DAILY Q6: the college 4th-down coach (LEADS)
    t += daily_1113_tags(c, sports)                          # 11/13 DAILY: the bad NBA home favorite's moneyline (LEAD)
    t += sizing_1115_tags(c, sports)                         # 11/15 FABLE: sizing + best picks - the funnel's two LEADS
    t += ncaab_max_play_tags(c, sports)                            # 💎 11/16 FABLE: the college hoops max play + its next band
    t += forensics_1116_tags(c, sports)                      # 11/16 FABLE: why we lose - the football Lock, thin / not thin
    t += max_1116_tags(c, sports)                            # 11/16 FABLE: the max play hunt - the 💎 spot + its control
    t += dogs_1117_tags(c, sports)                           # 11/17 FABLE: the underdog edge - the long college Dog's cell + the NFL road-dog lead
    t += daily_1117_tags(c, sports)                          # 11/17 daily studies: the NHL bad-record dog on a tough schedule (a lead)
    t += daily_1118_tags(c, sports)                          # 11/18 daily studies: the NHL cheap-win dog + the college hoops
    #                                                          dog vs a favorite off a 1-2 point win (two LEADS)
    t += goalie_1119_tags(c, sports)                         # 11/19 FABLE - HOCKEY GOALIES: the dog across a net that
    #                                                          isn't the favorite's #1, and its control (a LEAD)
    t += daily_1120_tags(c, sports)                          # 11/20 daily studies: the non-D1 tune-up, the late-quarter closer
    t += daily_1121_tags(c, sports)                          # 11/21 daily studies: the dog under its prices vs a team over them
    t += daily_1122_tags(c, sports)                          # 11/22 daily studies: the NBA paint weight's two forward records
    t += daily_1123_tags(c, sports)                          # 11/23 daily studies: the hockey dog that gives the puck away / got shelled
    t += daily_1124_tags(c, sports)                          # 11/24 daily studies: the deep hoops team on its second day, the pros' home / road split
    t += daily_1125_tags(c, sports)                          # 11/25 daily studies: the college hoops second-half road team (LEADS)
    t += daily_1126_tags(c, sports)                          # 11/26 daily studies: the hockey dog with top-fifth special teams (a LEAD)
    t += daily_1127_tags(c, sports)                          # 11/27 daily studies: beat up on the glass last game, neutral floor (two LEADS)
    t += daily_1129_tags(c, sports)                          # 11/29 daily studies: the hockey side that played a day game yesterday (two LEADS)
    t += daily_1130_tags(c, sports)                          # 11/30 daily studies: the favorite's season-low night (the built correction's record) + three LEADS
    t += daily_1201_tags(c, sports)                          # 12/1 daily studies: the NBA dog's second night (the built -1's record) + two hockey LEADS
    t += daily_1202_tags(c, sports)                          # 12/2 daily studies: a top-minutes man sat the last game (the built -1's two records) + four leads
    t += daily_1203_tags(c, sports)                          # 12/3 daily studies: the college hoops resume dog (the built -1's record) + one NBA lead
    t += daily_1204_tags(c, sports)                          # 12/4 daily studies: the win that didn't cover / the loss that covered (football), the upset victim (the pros) - LEADS
    t += daily_1205_tags(c, sports)                          # 12/5 daily studies: the weak building (the built weights' two records) + the early league game, the short night, AFC-NFC, the game after the best - LEADS
    t += daily_1206_tags(c, sports)                          # 12/6 daily studies: the side the card's threes edge would sell - two LEADS
    t += daily_1214_tags(c, sports)                          # 12/14 daily studies: the top scorer who sat, by the result without him + the hockey hold's judge - LEADS
    t += daily_1215_tags(c, sports)                          # 12/15 daily studies: the NBA back-to-back that opened with a day game (a LEAD)
    t += daily_1218_tags(c, sports)                          # 12/18 daily studies: the back-to-back by the first night (the built hockey -1's record) + four LEADS
    t += daily_1219_tags(c, sports)                          # 12/19 daily studies: the first-half moneyline's lean on a college hoops dog (two LEADS)
    t += daily_1221_tags(c, sports)                          # 12/21 DAILY: the NBA back-to-back spot by the dog's own top-3 scorers (LEADS)
    t += audit_1222_tags(c, sports)                          # 12/22 FULL AUDIT: the cut weights' records, the NBA -1's judge + five LEADS
    t += daily_1227_tags(c, sports)                          # 12/27 DAILY: the hot hockey dog's -2 gets a judge on fresh rows
    t += daily_1228_tags(c, sports)                          # 12/28 DAILY: the hockey dog just under the gate, by the day (a LEAD + its control)
    t += daily_1229_tags(c, sports)                          # 12/29 DAILY: the hockey small favorite vs a second-night team off a big win (a LEAD)
    t += daily_1230_tags(c, sports)                          # 12/30 DAILY: the 1u hockey favorite play whose only reason is "the stronger team" (a LEAD + its control)
    t += daily_1231_tags(c, sports)                          # 12/31 DAILY: the NBA favorite play by "sharp money", the road dog at a read of 3 by its ratings part (two LEADS + their other halves)
    t += daily_0101_tags(c, sports)                          # 1/1 DAILY: the college hoops dog priced short / long for its own spread (a LEAD + its other half)
    t += daily_0102_tags(c, sports)                          # 1/2 DAILY: the college hoops dog far behind the favorite in the league, no 5+ skid (a LEAD)
    t += daily_1119_tags(c, sports)                          # 11/19 daily studies: the NHL dog off a wire-to-wire win vs
    #                                                          a team that never led, the hoops two-scorer dog (two LEADS)
    return t + sharp


DOGS_1117_LEADS_FROM = "2026-11-17"   # 11/17 FABLE - THE UNDERDOG EDGE (results/studies/dogs_1117/): from the 11/17 games
NCAAF_LONG_DOG_TAG = "college football gated dog at +151..+350 (the 1u long Dog's cell)"   # s7_sizing: every college dog
#   the Dog gate passes (a real play - the score, the own-read rule, the 11/14 weighed check, a named reason) at
#   +151..+350, the Dog of the Day or not: 41-50, +40.8% on the 2018-26 football board (2018-21 +43.2% / 2022-26
#   +38.5%, 6 of 7 seasons); the Dog itself there 18-17 +64.3% - 1u from the 11/17 games (sports.NCAAF_DOG_LONG_UNITS_1117,
#   was ½u). Judge at 30: under -5% against its prices = the long college Dog goes back to ½u (sports.DOGS_1117_FROM).
NFL_ROAD_DOG_LEAD_TAG = "NFL road dog, dog score 4+, the studies beat the price (the gate is 8 - a lead)"   # s4_held: a
#   LEAD, tracked only, never a play. On the 2018-26 football board an NFL ROAD dog at a dog score of 4+ whose studies
#   beat the price went 88-101, +28.3% on 189 (2018-21 +38.2% / 2022-26 +19.6%, 7 of 9 seasons; the 130 that never
#   posted +30.1% in both halves) while the gate of 8 posted 27 Dogs at +2.1% - but the score's NFL weights were fit
#   with those seasons seen (a score-picked cell is not a clean test), the same angles hand-counted on nflverse's
#   2006-26 closes are +11.0% at z 1.45, and the live NFL floor's road dogs are 0-2. Judge at 40 live: +10% or better
#   against its prices = lower the NFL Dog gate / add the road dog as a ½u play (the owner's "more dogs").


def dogs_1117_tags(c, sports):
    """11/17 FABLE - THE UNDERDOG EDGE: the college football gated dog at +151..+350 (the 1u long Dog's forward record)
    and the NFL road dog at a score of 4+ whose studies beat the price (a LEAD). Tracked only."""
    try:
        if c.get("market") != "ml" or c.get("league") not in ("ncaaf", "nfl") or sports.pt_day(c) < DOGS_1117_LEADS_FROM:
            return []
        odds = c.get("odds") or 0
        if not 100 <= odds <= sports.DAILY_DOG_MAX or c.get("trap"):
            return []
        if c["league"] == "ncaaf":
            return [NCAAF_LONG_DOG_TAG] if odds > sports.DOG_SHORT_MAX and sports.good(dict(c)) else []
        if c.get("home") or c.get("side") == "home" or c.get("neutral") or sports.fighting(c):
            return []
        return [NFL_ROAD_DOG_LEAD_TAG] if sports.dog_score(dict(c)) >= 4 and sports.weighed_dog_beats(dict(c)) else []
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


DAILY_1117_FROM = "2026-11-18"   # 11/17 daily studies (results/studies/daily_1117/ s5 / s5b): logs from the 11/18 games
NHL_TOUGH_BAD_DOG_TAG = "NHL dog, .400- record on a tough schedule (opponents .550+), games 5-30 (lead)"   # a LEAD,
#   tracked only, never a weight: an NHL dog +100..+350 whose record is .400 or worse after 5-30 games while its
#   opponents so far carry a .550+ record (their records before tonight) - the record undersells it. At the close
#   2018-26: +13.0% on 256 (train 2018-21 +7.2%, 2 of 4 seasons up / held 2022-26 +18.2% on 134, 4 of 5 up), a point
#   worse than the close +10.0%, a random 256 hockey dogs as good 4 of 2,000; the hockey read is the line + b2b / rest,
#   no schedule. NOT built: the second check fails (the same cut in the NBA -3.2% on 297, college hoops -11.6% on 1,148)
#   and train is 2 of 4. Judge at 60 graded: +10% or better against its prices = take it to the five checks again.
NHL_TOUGH_GAMES = (5, 30)
NHL_TOUGH_REC = 0.40
NHL_TOUGH_OPPS = 0.55


def nhl_tough_schedule_bad(c):
    """The NHL side's record (games 5-30) is .400 or worse while its opponents so far are over .550 - from the games
    file, finals of this regular season before tonight's start only. None when it can't be read."""
    team, rows = _season_before(c)
    if not team or not NHL_TOUGH_GAMES[0] <= len(rows) <= NHL_TOUGH_GAMES[1]:
        return None
    G = _GAMES.get(c.get("league")) or {}
    now = (G.get(c.get("game_id")) or {}).get("start") or c.get("start") or ""
    y, m = int(now[:4]), int(now[5:7])
    since = f"{y if m >= 9 else y - 1}-09-01"                # (the same season window as _season_before)
    rec = {}
    for x in G.values():                                     # every team's record this season, before tonight
        if x.get("status") != "final" or str(x.get("stype") or "2") != "2" or not (since <= (x.get("start") or "") < now):
            continue
        try:
            hs, as_ = float(x["home_score"]), float(x["away_score"])
        except (KeyError, TypeError, ValueError):
            continue
        if hs == as_:
            continue
        for t_, won in ((x["home"], hs > as_), (x["away"], as_ > hs)):
            r = rec.setdefault(t_, [0, 0])
            r[0 if won else 1] += 1
    me = rec.get(team)
    if not me or sum(me) < NHL_TOUGH_GAMES[0]:
        return None
    opps = [x["away"] if x["home"] == team else x["home"] for x in rows]
    ow = [rec[o][0] / sum(rec[o]) for o in opps if sum(rec.get(o, [0, 0]))]
    if len(ow) < NHL_TOUGH_GAMES[0]:
        return None
    return me[0] / sum(me) <= NHL_TOUGH_REC and sum(ow) / len(ow) > NHL_TOUGH_OPPS


def daily_1117_tags(c, sports):
    """11/17 daily studies: the NHL dog with a bad record built on a tough schedule (a LEAD - tracked only)."""
    try:
        if c.get("market") != "ml" or c.get("league") != "nhl" or sports.pt_day(c) < DAILY_1117_FROM:
            return []
        if not 100 <= (c.get("odds") or 0) <= 350:
            return []
        return [NHL_TOUGH_BAD_DOG_TAG] if nhl_tough_schedule_bad(c) else []
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


DAILY_1118_FROM = "2026-11-19"   # 11/18 daily studies (results/studies/daily_1118/): two LEADS, logs from the 11/19 games
NHL_CHEAP_WIN_DOG_TAG = "NHL dog off a win over a sub-.450 team, rested, no 3+ streak, under +220 (lead)"   # a LEAD,
#   tracked only, never a weight (s9 -> fB -> fB2): an NHL dog whose last game was a WIN over a team under .450 (8+
#   games, its record before that game) went -15.3% on 1,262 at the close 2018-26 (train -15.3% / held -15.2%, 8 of 9
#   seasons down, a price-matched placebo 7 of 2,000) with a clean dose (wins over .650+ -1.1%, .550-.650 -1.3%,
#   .450-.550 -2.8%, .350-.450 -14.7%, .350- -17.3%) - but the engine's built weights carry it: with the hot dog (3+
#   streak, -2), the back-to-back dog and the long dog (+220, -3) taken out it is -6.8% on 723 (z -1.6; ESPN's open
#   -4.7% on 254) against +0.1% on 1,150 for the same dogs off a win over a .450+ team; the NBA (-2.5%) and college
#   hoops (-7.8% vs -7.4% off any win) twins say nothing. This line is the residual. Judge at 60 graded: -10% or worse
#   against its prices = take it to the five checks as a -1 / -2 weight.
NCAAB_CLOSE_WIN_FAV_TAG = "college hoops dog vs a favorite off a 1-2 point win (lead)"   # a LEAD, tracked only (s3 ->
#   fC): a college hoops dog +100..+350 whose opponent won its last game by 1-2 points went -18.0% on 992 at the close
#   2018-26 (train -10.8%, 3 of 4 down / held -24.9%, 4 of 4 down; ESPN's open -27.9% on 330; ATS -6.6% vs -3.9%; a
#   price-matched placebo 4 of 2,000) - but NO dose (off a 3-5 win -4.1%, 6-10 -10.2%, 11+ -8.8%; any win -9.2% vs any
#   loss -2.5%, which the dog slot already reads as "the favorite lost its last"), November +2.2% on 71 (it lives in
#   December-March), and the NBA twin is +2.3%. Judge at 60 graded (conference play): -10% or worse = the five checks.
NHL_CHEAP_WIN_OPP = 0.45
NHL_CHEAP_WIN_MIN_GAMES = 8
NHL_CHEAP_WIN_MAX_ODDS = 219


def _record_before(G, team, before, since):
    """(wins, losses) for `team` in this season's regular-season finals that started before `before`."""
    w = l_ = 0
    for x in G.values():
        if x.get("status") != "final" or str(x.get("stype") or "2") != "2" or team not in (x.get("home"), x.get("away")):
            continue
        if not (since <= (x.get("start") or "") < before):
            continue
        try:
            hs, as_ = float(x["home_score"]), float(x["away_score"])
        except (KeyError, TypeError, ValueError):
            continue
        if hs == as_:
            continue
        if (hs > as_) == (x["home"] == team):
            w += 1
        else:
            l_ += 1
    return w, l_


def _margin(x, team):
    try:
        hs, as_ = float(x["home_score"]), float(x["away_score"])
    except (KeyError, TypeError, ValueError):
        return None
    return (hs - as_) if x["home"] == team else (as_ - hs)


def _utc(s):
    from datetime import datetime
    return datetime.strptime(s[:16], "%Y-%m-%dT%H:%M")


AUDIT_1222_LEADS_FROM = "2026-12-23"   # 12/22 - THE FULL ENGINE AUDIT (results/studies/audit_1222/ B_reads, C_market): the tags
#   below log from the 12/23 Pacific games. None of them is read by the board.
NBA_DRIFT_JUDGE_TAG = "NBA dog the money left 2+ since the open, the 8 AM price (the -1's judge)"   # the -4 is -1 from 12/23:
#   noise at the close on the replay (494-929 against 494.6), but live it reads open -> 8 AM, which no rig sees. At 60
#   graded: over +5% = the -1 comes off, -15% or worse = the five checks for more.
NBA_OFF15_TAG = "NBA dog off a 15+ win (the -2 taken off 12/23)"   # 179-250 against 158.0 expected - the wrong way; its record
#   from here says whether the cut stands (judge at 40: -10% or worse = the five checks to put it back).
NHL_UNCAPPED_HI_TAG = "gated hockey dog, uncapped study stack 9+ (lead)"   # B s6: 63-41, +36.8% against 116-121, +11.6% under 9
NHL_UNCAPPED_LO_TAG = "gated hockey dog, uncapped study stack under 9 (the lead's control)"   # in sample; this season 5-7
#   against 19-11 - a LEAD, judge at 40 each: the 9+ dogs winning more against their prices than the control = the five
#   checks for a tie-break between two gated dogs. Never a size.
NHL_UNCAPPED_CUT = 9
NHL_ROAD_LOCK_TAG = "NHL road favorite -150..-120, 56%+ (the road hockey Lock's cell - lead)"   # B s3: the replay's hockey Locks
#   on the road 50-48, -12.7%, down in train, held and this season (at home 35-17) - no placebo behind it. Judge at 30.
NFL_DOG_AT_TOP_TAG = "NFL dog facing a team at 65%+ wins, both 5+ games in (lead)"   # B s4: 58-164 where the close expected 76.8
#   (z -2.7; train / held / now all down) - three seasons, one of ~1,380 cells. Judge at 30.
BAD_AT_GOOD_TAG = "dog under 40% wins facing a 65%+ team, 10+ games in (lead)"   # B s4: NBA 30-93 against 36.1, NFL 14-49
#   against 19.9, college hoops 60-157 against 66.4, college football 13-34 against 14.5 (hockey the other way - left
#   out). Judge at 60.
FB_LOCK_DRIFT_TAG = "football favorite -150..-120, 56%+, the money left it 3+ since the fair open (lead)"   # C: live 0-3
#   (Minnesota, 49ers, Packers), the paid history flat - sports.money_against leaves football out (STALE_OPEN). At 20.
TOP_REC, BAD_REC = 0.65, 0.40
RECORD_LEADS_OFF_FROM = None   # ⚖️ 12/23 daily studies S1 / S2 (results/studies/daily_1223/s1_top_team.py): THE TWO RECORD
#   LEADS ON THE SEASONS THE AUDIT NEVER SAW - NOTHING THERE. The audit read three replay seasons (2023-26). On
#   nflverse's closing moneylines 2006-22 the NFL dog +100..+350 facing a 65%+ team, both 5+ games in, won 280 of 837
#   where the close expected 281.2 (z -0.1; at home 140 of 406 against 140.1, on the road 140 of 422 against 138.4; a
#   random set of dogs as far under 728 of 2,000) against 60 of 222 where it expected 75.8 in 2023-26. The dog under 40%
#   facing a 65%+ team, both 10+ in, on the unseen seasons: NFL 31 of 124 against 36.8, NBA 56 of 166 against 50.4 (the
#   other way), college hoops 89 of 336 against 103.0 (every other dog there -8.0% too; a random set as bad 290 of
#   2,000), college football 4 of 12 against 3.2 - together 180 of 638 against 193.4 (z -1.2). THE LEADS STAY ON THE
#   TRACKER (the owner's 10/1 rule: older seasons are a tiebreaker, never a reason to kill a lead by themselves - the
#   last three seasons are the ones that count) AND THE TIEBREAK IS AGAINST THEM: at their judges (30 / 60) a losing live
#   record sends them to the five checks, where check (3) reads this - neither is ever a weight off the live record
#   alone. A date here = the two tags stop logging from that Pacific day (the switch, not used).
NCAAB_LEAGUE_ROAD_DOG_DEAD_FROM = "2026-12-24"   # ⚖️ 12/23 (the tracker): the 12/5 lead "college hoops road dog in a league
#   game before Jan 1" reached its judge - "at 40: +10% or better = the five checks" - at 13-27, -19.7% (the prices
#   expected 14.9 wins). Not +10%: the lead is closed, never a weight; it stops logging (None = it logs again).


WEEKLY_1228_FROM = "2026-12-30"   # ⚖️ 12/28 THE WEEKLY SIZING + EDGES REVIEW (results/studies/weekly_1228/s6_soft_next.py):
#   THE NBA "FAVORITE'S NEXT GAME IS SOFT" -2 (10/28, sports.NBA_SOFT_NEXT - a fade on the dog) HAD NO JUDGE, and its tag
#   reached 78 graded with the faded dogs AT THEIR PRICE: 30-48, +8.6% flat (the prices' break-even 28.7 wins, z +0.3;
#   November 16-30, December 14-18) where the study had them at -11% (train) / -25% / -18% (held). Against the study's
#   own rate that is z +1.3 - inside two, so the weight is not overturned - but the rig cannot replay it (the next game
#   is not on its rows) and a judge that counts the 78 rows already seen is a decision made in advance (the 12/27 rule
#   on the hot hockey dog). So the judge reads FRESH rows only:
NBA_SOFT_NEXT_JUDGE_TAG = "NBA dog, favorite's next game is soft, games from 12/30 (the -2's judge)"   # At 60 graded: over
#   +5% = the -2 comes off (a dated 0); -10% or worse = it stays and the judge is closed; between = it stays and reads
#   again at 120. The old tag keeps logging. Never read by the board.
DAILY_1227_FROM = "2026-12-28"   # ⚖️ 12/27 daily studies S1 (results/studies/daily_1227/s1_hot_hockey_dog.py): THE HOT HOCKEY
#   DOG'S -2 (10/29, sports.NHL_HOT_DOG_W) HAD NO JUDGE, and its tag "NHL dog on a 3+ game win streak (fade)" reached 30
#   graded with the faded dogs WINNING (19-11, +42.9%). Every close 2018-26: the dog on a 3+ streak 271-451, -12.2% on
#   722 against -4.8% for every other dog (z -2.0 on wins; 7 of 8 seasons under the other dogs, three of them by a real
#   margin - 2020-21, 2021-22, 2024-25). The season the study never saw: 27-29, +12.3% on 56 against -14.7% for the
#   other dogs - a random 56 of the old hot dogs do as well 87 of 2,000 times, and 2025-26 was level too (+0.7% on 116).
#   Not enough to take a built weight off, too much to leave it unjudged - and a judge that counts the 30 rows already
#   seen is a decision made in advance. So the judge reads FRESH rows only:
NHL_HOT_DOG_JUDGE_TAG = "NHL dog on a 3+ game win streak, games from 12/28 (the -2's judge)"   # At 40 graded: over +5% = the
#   -2 comes off (sports.NHL_HOT_DOG_W -> a dated 0); -10% or worse = it stays and the judge is closed; between = it
#   stays and reads again at 80. The old tag keeps logging. Never read by the board.


def daily_1227_tags(c, sports):
    """12/27 daily studies: the hot hockey dog's own judge, on the rows from the 12/28 games - a log, never a rule."""
    try:
        if not DAILY_1227_FROM or (sports.pt_day(c) or "") < DAILY_1227_FROM or c.get("market", "ml") != "ml":
            return []
        if c.get("league") == "nhl" and 100 <= (c.get("odds") or 0) <= 350 and sports.hot_dog(c):
            return [NHL_HOT_DOG_JUDGE_TAG]
    except Exception:                                        # noqa: BLE001 - a tag never breaks the tracker
        pass
    return []


DAILY_1228_FROM = "2026-12-29"   # 🏒 12/28 daily studies S3 (results/studies/daily_1228/s_today.py / s_follow.py - the nine-season
#   hockey rig on today's code, the close): THE HOCKEY DOG JUST UNDER THE GATE ON A DAY ANOTHER HOCKEY DOG CLEARED IT.
#   Every dog +100..+350 at a dog score of 3..6 that did not clear the Dog gate: with another game's dog through the
#   gate that day 186-196, +14.8% on 382 (the prices expected 157.3, z +3.0; 2018-22 +13.3% / 2023-26 +16.4%, 8 of 9
#   seasons up, a point worse +12.1%, the early price +15.7% on 308, a price-matched placebo 5 of 2,000) against
#   388-502, +1.7% on 890 with none; the floor's own play on those days 60-53, +22.3% against 208-310, -3.3% alone.
#   A LEAD, NOT A WEIGHT: the cut was made AFTER the day's 91 first cells showed the floor split (a second look), the
#   middle slates (12-19 sides) are flat, and nothing says WHY the day matters. None = the two tags stop logging.
NHL_NEAR_GATE_DAY_TAG = "NHL dog at a score of 3..6 under the gate, another hockey dog cleared it that day (a LEAD)"
NHL_NEAR_GATE_ALONE_TAG = "NHL dog at a score of 3..6 under the gate, no hockey dog cleared it that day (the lead's control)"
#   At 60 graded each: the lead at +10% or better AND 10+ points over its control = the five checks for the floor's
#   hockey play on such a day at 1u; the lead under 0 = closed. Never read by the board.


def daily_1228_stamp(cands, sports):
    """12/28 daily studies: stamp every hockey moneyline dog with its dog score, whether it clears the Dog gate and
    whether ANOTHER game's hockey dog does today (c["gate_day"]) - read by daily_1228_tags only, never by the board.
    The gate is asked on a COPY (dog_gate stamps the leg it reads)."""
    try:
        if not DAILY_1228_FROM:
            return
        dogs = [c for c in cands if c.get("league") == "nhl" and c.get("market", "ml") == "ml"
                and 100 <= (c.get("odds") or 0) <= 350 and (sports.pt_day(c) or "") >= DAILY_1228_FROM]
        for c in dogs:
            cc = dict(c)
            ok = bool(sports.dog_gate(cc))
            sc = cc.get("dog_score") if ok else sports.dog_score(dict(c))
            c["gate_day"] = {"gate": ok, "score": round(float(sc), 2)}
        for c in dogs:
            c["gate_day"]["other"] = any(d["gate_day"]["gate"] and d.get("game_id") != c.get("game_id")
                                         and sports.pt_day(d) == sports.pt_day(c) for d in dogs)
    except Exception:                                        # noqa: BLE001 - a stamp never breaks the tracker
        pass


def daily_1228_tags(c, sports):
    """12/28 daily studies: the hockey dog just under the gate, by whether another dog cleared it that day - two logs."""
    try:
        gd = c.get("gate_day")
        if (not DAILY_1228_FROM or not gd or (sports.pt_day(c) or "") < DAILY_1228_FROM or c.get("league") != "nhl"
                or c.get("market", "ml") != "ml" or not 100 <= (c.get("odds") or 0) <= 350):
            return []
        if not gd.get("gate") and 3 <= (gd.get("score") or -99) < 6:
            return [NHL_NEAR_GATE_DAY_TAG if gd.get("other") else NHL_NEAR_GATE_ALONE_TAG]
    except Exception:                                        # noqa: BLE001 - a tag never breaks the tracker
        pass
    return []


DAILY_1229_FROM = "2026-12-30"   # 🏒 12/29 daily studies S9 (results/studies/daily_1229/s_today.py - the nine-season hockey
#   rig on today's code, the close; the first live 1u favorite value play, Flames -125, sat across a Sharks team that
#   won 5-0 the night before): THE HOCKEY SMALL FAVORITE ACROSS A TEAM ON ITS SECOND NIGHT THAT WON BIG THE NIGHT
#   BEFORE. Every favorite -150..-101 whose opponent's last game started inside the 29-hour back-to-back clock and was
#   a win by 3+ goals: 122-79, +8.8% on 201 (the prices expected 106.8, z +2.2; 2018-22 +9.6% / 2023-26 +7.8%, 6 of 9
#   seasons up, a point worse +6.8%, a price-matched placebo 48 of 2,000); the engine's own favorite value play across
#   any second-night team 38-14, +26.2% (placebo 16 of 2,000 - its first half is 7 plays), 15-5 across the big winner.
#   A LEAD, NOT A WEIGHT AND NOT A SIZE: 57 cells were read that day, the cell is a second cut of the built "opponent
#   on a back-to-back" reason, and the value play's half of it is 52 plays. None = the tag stops logging.
NHL_FAV_VS_B2B_WINNER_TAG = "NHL small fav -150..-101 vs a second-night team off a 3+ goal win (a LEAD)"
#   At 60 graded: +8% or better = the five checks for a +1 on that favorite's read; under 0 = closed. Never read by
#   the board.
B2B_CLOCK_H = 29


def daily_1229_tags(c, sports):
    """12/29 daily studies: the hockey small favorite across a second-night team that won by 3+ the night before."""
    try:
        if (not DAILY_1229_FROM or (sports.pt_day(c) or "") < DAILY_1229_FROM or c.get("league") != "nhl"
                or c.get("market", "ml") != "ml" or not -150 <= (c.get("odds") or 0) <= -101
                or c.get("side") not in ("home", "away")):
            return []
        import sports_sched as ss
        _season_before(c)                                    # (loads the league's games file once a run)
        G = _GAMES.get("nhl") or {}
        g = G.get(c.get("game_id")) or {}
        start = g.get("start") or c.get("start") or ""
        opp = g.get("away" if c["side"] == "home" else "home")
        last = ss.last_game(G, "nhl", opp, start) if opp else None
        if not last or last.get("status") != "final":
            return []
        h = ss.hours(last.get("start"), start)
        hs, as_ = float(last["home_score"]), float(last["away_score"])
        mg = hs - as_ if str(last.get("home")) == str(opp) else as_ - hs
        if h is not None and 0 < h <= B2B_CLOCK_H and mg >= 3:
            return [NHL_FAV_VS_B2B_WINNER_TAG]
    except Exception:                                        # noqa: BLE001 - a tag never breaks the tracker
        pass
    return []


DAILY_1230_FROM = "2026-12-31"   # 🏒 12/30 daily studies S3 (results/studies/daily_1230/s_today.py - the nine-season hockey
#   rig on today's code, the close; the day's board: Capitals -142 1u, the favorite value play, its one named reason
#   "the stronger team"): THE 1u HOCKEY FAVORITE VALUE PLAY BY THE REASON IT STANDS ON. The play whose ONLY named
#   reason is "the stronger team" - the ratings' word, the thing the price already holds - 15-14, -9.8% on 29 (2018-22
#   12-8 +5.0% / 2023-26 3-6; 4 of 8 seasons; a price-matched set as bad 587 of 2,000), where the play with a
#   back-to-back / rest reason on it is 36-12, +29.6% (6 of 6 seasons, a set as good 6 of 2,000) and every other reason
#   set 42-21, +13.5%. Across the band a favorite with "the stronger team" its only reason is 1,010-866, -5.4% (2023-26
#   -10.9%, 1 season of 9 up); with another reason beside it 298-206, +3.1%. A LEAD, NOT A SIZE AND NOT A GATE: 29
#   plays, one half of them 9, 53 cells read that day - the 1u stays on every favorite value play until live rows say
#   otherwise. None = the tags stop logging.
NHL_FAV_PLAY_STRONGER_ONLY_TAG = "NHL favorite value play, 'the stronger team' its only named reason (a LEAD)"
NHL_FAV_PLAY_OTHER_TAG = "NHL favorite value play, another named reason on it (the lead's control)"
#   Judge the pair at 30 graded on the first line: under 0 with the control 10+ points of ROI over it = a Fable sizing
#   read for that play at ½u; at or over the control = closed. Never read by the board.
STRONGER = "the stronger team"


def daily_1230_tags(c, sports):
    """12/30 daily studies: the hockey favorite value play (the 12/28 rebuild's 1u bar: a real play, its weighed read
    a point over the real price) by whether "the stronger team" is the only reason it names - a lead + its control."""
    try:
        if (not DAILY_1230_FROM or (sports.pt_day(c) or "") < DAILY_1230_FROM or c.get("league") != "nhl"
                or c.get("market", "ml") != "ml" or not -150 <= (c.get("odds") or 0) <= -101):
            return []
        rs = [str(r) for r in c.get("reasons") or []]
        if not rs or c.get("w_p") is None or c.get("trap") or not sports.value_edge_ok(c) or not sports.good(dict(c)):
            return []
        return [NHL_FAV_PLAY_STRONGER_ONLY_TAG if rs == [STRONGER] else NHL_FAV_PLAY_OTHER_TAG]
    except Exception:                                        # noqa: BLE001 - a tag never breaks the tracker
        pass
    return []


DAILY_1231_FROM = "2027-01-01"   # 🏀 12/31 daily studies S1 / S6 (results/studies/daily_1231/s_today.py - the 12/28 rigs on
#   today's code, the close; the day's board: Nuggets -130 1u, the NBA favorite play, "sharp money moving this way" its
#   one named reason; Marquette +118 ½u, the college hoops road dog at a read of 3 - the ratings 2, the studies 2, a
#   knowledge fact -1; the day before, Lindenwood +206 ½u at a read of 3 made of the studies alone, lost). TWO LEADS,
#   EACH WITH ITS OTHER HALF, NEVER READ BY THE BOARD. (S1) THE NBA FAVORITE PLAY BY "SHARP MONEY": the play with that
#   reason on it 30-6 (7-2 alone, 23-4 beside another reason - a price-matched set as good 0 of 2,000), without it
#   104-68, +4.5% - but the reason exists on the rig only from 2023 (ESPN's open), where the play without it is 22-12,
#   and the rig's line move runs open -> CLOSE while the live one stops at 8 AM: 36 plays in one half, a lead. (S6) THE
#   ROAD DOG AT A READ OF 3 BY WHAT THE READ IS MADE OF: the ratings back the dog (the read's ratings part 1+) 11-7,
#   +29.9% (2024-25 2-5 / 2025-27 9-2); the studies alone (ratings part 0) 10-20, -9.3% (5-8 / 5-12, a price-matched
#   set as bad 446 of 2,000) - 48 plays, the halves of the whole slot flip on the same cut (the ratings-backed 14-18
#   then 39-27, the studies-alone 16-15 then 12-21): a lead that splits the ½u road-3 play's own judge (40 graded,
#   under -5% = the road gate back to 4; live 2-5 at 7). 72 cells were read that day. None = the tags stop logging.
NBA_FAV_PLAY_SHARP_TAG = "NBA favorite play's pool, 'sharp money' a named reason (a LEAD)"
NBA_FAV_PLAY_NO_SHARP_TAG = "NBA favorite play's pool, no 'sharp money' reason (the lead's control)"
#   Judge the pair at 30 graded on the first line: 10+ points of ROI over the control = a Fable sizing read of the play;
#   at or under the control = closed.
NCAAB_ROAD3_RATINGS_TAG = "college hoops true road dog at a read of 3, the ratings back it (a LEAD)"
NCAAB_ROAD3_STUDIES_TAG = "college hoops true road dog at a read of 3, the studies alone (the lead's other half)"
#   Read both lines when the road-3 play's own tag reaches its 40: the studies-alone line under -5% with the ratings
#   line over 0 = the five checks for a road gate of 3 that asks the ratings part; anything else = closed.
SHARP_SAID = "sharp money"


def daily_1231_tags(c, sports):
    """12/31 daily studies: two leads, each with its other half - the NBA favorite play's pool (a favorite -150..-101
    a favorite-study weight backs, a real play) by whether "sharp money" is a named reason, and the college hoops true
    road dog at a read of 3 (the ½u road-3 play's cell) by whether the read's ratings part is behind it."""
    try:
        if not DAILY_1231_FROM or (sports.pt_day(c) or "") < DAILY_1231_FROM or c.get("market", "ml") != "ml":
            return []
        lg, o = c.get("league"), c.get("odds") or 0
        if lg == "nba" and -150 <= o <= -101:
            w = c.get("nba_fav_w") or {}
            rs = [str(r) for r in c.get("reasons") or []]
            if (not w or sum(w.values()) <= 0 or not rs or c.get("trap") or sports.fighting(c) or sports.nba_week_one(c)
                    or not sports.good(dict(c))):
                return []
            return [NBA_FAV_PLAY_SHARP_TAG if any(SHARP_SAID in r for r in rs) else NBA_FAV_PLAY_NO_SHARP_TAG]
        if lg == "ncaab" and road_dog_read_3(c, sports):
            rt = (c.get("dog_read_parts") or {}).get("ratings") or 0
            return [NCAAB_ROAD3_RATINGS_TAG if rt > 0 else NCAAB_ROAD3_STUDIES_TAG]
    except Exception:                                        # noqa: BLE001 - a tag never breaks the tracker
        pass
    return []


DAILY_0101_FROM = "2027-01-02"   # 🏀 1/1 daily studies S6 (results/studies/daily_0101/s_today.py s6 - ESPN's close
#   2018-26, Division I games). THE MONEYLINE AGAINST ITS OWN SPREAD: a game's two prices are two opinions on one
#   thing. For every spread number the median no-vig win chance of the sides getting those points is the table below;
#   a college hoops DOG +100..+350 whose own moneyline gives it 0.8+ points MORE chance than that (it is paid LESS
#   than its spread says) won 1,292 of 4,063 where its price expected 1,415.4 (z -4.1), -12.8% against -6.4% for every
#   dog (2018-22 -8.6% / 2023-26 -16.5%, a price-matched set as bad 0 of 2,000; on each season's own table -14.1% on
#   3,985, -10.3% / -17.7%; 6 of 9 seasons down - 2018, 2019, 2022 flat, THIS SEASON +3.5% on 420); the dog paid MORE
#   than its spread says (0.8+ under) won 1,490 of 3,990 against 1,394.7 (z +3.2), +1.1% (-5.4% / +7.3%, placebo 0 of
#   2,000). The small favorite the same way (-11.7% on 1,501, placebo 1), the NBA dog leaning the same (-10.7% on
#   1,502, placebo 66), football nothing. A LEAD AND ITS OTHER HALF, NEVER READ BY THE BOARD: the first half is thin,
#   this season runs the other way, nobody knows whether ESPN's two closing numbers were read at the same minute, and
#   the board bets the 8 AM number where the gap has never been measured - the tracker measures it there. About 260
#   cells were read that day. None = the tags stop logging.
NCAAB_ML_SHORT_TAG = "college hoops dog paid less than its own spread says, the 8 AM numbers (a fade LEAD)"
NCAAB_ML_LONG_TAG = "college hoops dog paid more than its own spread says, the 8 AM numbers (the lead's other half)"
#   Judge the pair at 60 graded each: the first at -12% or worse with the second over it by 10+ points = the five
#   checks for a -1 on the dog read; the two within 10 points of each other = closed.
NCAAB_ML_GAP = 0.008
NCAAB_ML_BY_SPREAD = {0.5: 0.5, 1.0: 0.4862, 1.5: 0.4687, 2.0: 0.4505, 2.5: 0.4324, 3.0: 0.4118, 3.5: 0.3942, 4.0: 0.3766,
                      4.5: 0.3596, 5.0: 0.3419, 5.5: 0.3231, 6.0: 0.3063, 6.5: 0.2905, 7.0: 0.2742, 7.5: 0.2585, 8.0: 0.242,
                      8.5: 0.2285, 9.0: 0.2136, 9.5: 0.201, 10.0: 0.1864, 10.5: 0.1749, 11.0: 0.1622, 11.5: 0.1535,
                      12.0: 0.1421}                       # points the side is GETTING -> the median no-vig win chance


def ml_vs_spread(c, g=None):
    """The candidate's no-vig moneyline chance minus the median for sides getting its points (college hoops dogs) -
    None when the game carries no spread, the number is off the table or the row has no no-vig price."""
    try:
        if g is None:
            lg = c.get("league")
            if lg not in _GAMES:
                try:
                    _GAMES[lg] = sd.load_games(lg)
                except Exception:                            # noqa: BLE001
                    _GAMES[lg] = {}
            g = _GAMES[lg].get(c.get("game_id")) or {}
        sp = g.get("spread_home")
        if sp in ("", None) or c.get("p_market") is None or c.get("side") not in ("home", "away"):
            return None
        pts = float(sp) if c["side"] == "home" else -float(sp)
        base = NCAAB_ML_BY_SPREAD.get(round(pts * 2) / 2)
        return None if base is None else float(c["p_market"]) - base
    except (TypeError, ValueError):
        return None


DAILY_0102_FROM = "2027-01-03"   # 🏀 1/2 daily studies S9 -> f9 (results/studies/daily_0102/s_today.py - ESPN's close
#   2018-26, Division I games, league mates = last season's Jan 10 - Mar 8 schedule). THE LEAGUE RECORD: a college
#   hoops dog +100..+350 whose league win % is .400+ under the favorite's (4+ league games and 10+ games each) won 315
#   of 1,115 where its price expected 353.4 (z -2.5), -15.6% (train -20.4% / held -11.6%, placebo 66 of 2,000). A third
#   of it is the built 5+ skid (11/3): WITHOUT the skid 250 of 856 against 273.4 (z -1.7), -13.0% (train -11.8% / held
#   -13.9%, the open -15.4%, a price-matched set as bad 278 of 2,000) - not past the placebo, so a LEAD: never a
#   weight, a gate or a size. Judge at 60 graded: -10% or worse = the five checks for a -1; over 0% = closed. None = off.
NCAAB_LEAGUE_BEHIND_TAG = "college hoops dog far behind the favorite in the league, no 5+ skid (a fade LEAD)"


def daily_0102_tags(c, sports):
    """1/2 daily studies: the college hoops dog +100..+350 whose league win % is .400+ under the favorite's and that
    is not on the built 5+ skid (sports.mark_building's league_behind stamp) - a lead, never read by the board."""
    try:
        if not DAILY_0102_FROM or (sports.pt_day(c) or "") < DAILY_0102_FROM or c.get("market", "ml") != "ml":
            return []
        if c.get("league") != "ncaab" or not 100 <= (c.get("odds") or 0) <= 350:
            return []
        if c.get("league_behind") is True and (c.get("ncaab_skid") or 0) < getattr(sports, "NCAAB_SKID", 5):
            return [NCAAB_LEAGUE_BEHIND_TAG]
        return []
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


def daily_0101_tags(c, sports, g=None):
    """1/1 daily studies: the college hoops dog +100..+350 whose moneyline pays less / more than its own spread says -
    a lead and its other half, logged at the numbers the board saw; never read by the board."""
    try:
        if not DAILY_0101_FROM or (sports.pt_day(c) or "") < DAILY_0101_FROM or c.get("market", "ml") != "ml":
            return []
        if c.get("league") != "ncaab" or not 100 <= (c.get("odds") or 0) <= 350:
            return []
        d = ml_vs_spread(c, g)
        if d is None:
            return []
        if d >= NCAAB_ML_GAP:
            return [NCAAB_ML_SHORT_TAG]
        if d <= -NCAAB_ML_GAP:
            return [NCAAB_ML_LONG_TAG]
    except Exception:                                        # noqa: BLE001 - a tag never breaks the tracker
        pass
    return []


def _rec_now(c, side_team):
    """(wins, losses) this season before tonight for one team id of the candidate's game - None unread."""
    _season_before(c)                                        # (loads the league's games file once a run)
    G = _GAMES.get(c.get("league")) or {}
    g = G.get(c.get("game_id")) or {}
    now = g.get("start") or c.get("start") or ""
    if not side_team or len(now) < 7:
        return None
    try:
        y, mo = int(now[:4]), int(now[5:7])
    except ValueError:
        return None
    return _record_before(G, side_team, now, f"{y if mo >= 7 else y - 1}-07-01")


def audit_1222_tags(c, sports):
    """12/22 FULL AUDIT: the cut weights' own records, the NBA -1's judge and five LEADS - never read by the board."""
    try:
        if (sports.pt_day(c) or "") < AUDIT_1222_LEADS_FROM or c.get("market", "ml") != "ml":
            return []
        lg, o, t = c.get("league"), c.get("odds") or 0, []
        dog = 100 <= o <= 350
        mo = c.get("dog_more") or {}
        if dog and lg == "nba" and (c.get("drift") or 0) >= 0.02:
            t.append(NBA_DRIFT_JUDGE_TAG)
        if dog and lg == "nba" and (mo.get("last_margin") or 0) >= 15:
            t.append(NBA_OFF15_TAG)
        if dog and lg == "nhl" and round(sports.dog_score(c), 2) >= sports.NHL_DOG_GATE:
            raw = sports.dog_stack_raw(c)
            if raw is not None:
                t.append(NHL_UNCAPPED_HI_TAG if raw >= NHL_UNCAPPED_CUT else NHL_UNCAPPED_LO_TAG)
        if lg == "nhl" and -150 <= o <= -120 and (c.get("p") or 0) >= 0.56 and c.get("home") is False and not c.get("neutral"):
            t.append(NHL_ROAD_LOCK_TAG)
        if lg in ("nfl", "ncaaf") and -150 <= o <= -120 and (c.get("p") or 0) >= 0.56 and (c.get("drift") or 0) >= 0.03:
            t.append(FB_LOCK_DRIFT_TAG)
        if dog and lg in ("nfl", "nba", "ncaab", "ncaaf") \
                and not (RECORD_LEADS_OFF_FROM and (sports.pt_day(c) or "") >= RECORD_LEADS_OFF_FROM):   # (the switch - not set)
            _season_before(c)
            G = _GAMES.get(lg) or {}
            g = G.get(c.get("game_id")) or {}
            me = g.get(c.get("side"))
            th = g.get("away" if c.get("side") == "home" else "home")
            rm, rt = _rec_now(c, me), _rec_now(c, th)
            if rm and rt:
                nm, nt = sum(rm), sum(rt)
                if lg == "nfl" and nm >= 5 and nt >= 5 and rt[0] / nt >= TOP_REC:
                    t.append(NFL_DOG_AT_TOP_TAG)
                if nm >= 10 and nt >= 10 and rt[0] / nt >= TOP_REC and rm[0] / nm < BAD_REC:
                    t.append(BAD_AT_GOOD_TAG)
        return t
    except Exception:                                        # noqa: BLE001 - a tracker read never breaks the board
        return []


def nhl_cheap_win_dog(c):
    """The NHL side's last game this season was a WIN over a team under .450 (8+ decisions before that game), it is NOT
    on a back-to-back and NOT on a 3+ game win streak - from the games file, finals before tonight only. None unread."""
    team, rows = _season_before(c)
    if not team or not rows:
        return None
    G = _GAMES.get(c.get("league")) or {}
    now = (G.get(c.get("game_id")) or {}).get("start") or c.get("start") or ""
    last = rows[-1]
    m = _margin(last, team)
    if m is None or m <= 0:
        return False
    try:
        if (_utc(now) - _utc(last["start"])).total_seconds() < 1.6 * 86400:
            return False                                     # a back-to-back: the built rest weights read it
    except (TypeError, ValueError):
        return None
    streak = 0
    for x in reversed(rows):
        mm = _margin(x, team)
        if mm is None or mm <= 0:
            break
        streak += 1
    if streak >= 3:
        return False                                         # the hot dog: the built -2 reads it
    y, mo = int(now[:4]), int(now[5:7])
    since = f"{y if mo >= 9 else y - 1}-09-01"
    opp = last["away"] if last["home"] == team else last["home"]
    w, l_ = _record_before(G, opp, last["start"], since)
    if w + l_ < NHL_CHEAP_WIN_MIN_GAMES:
        return None
    return w / (w + l_) < NHL_CHEAP_WIN_OPP


def fav_off_close_win(c):
    """The OTHER side's (the favorite's) last game this season was a 1-2 point WIN - None unread."""
    other = {"home": "away", "away": "home"}.get(c.get("side") or "")
    if not other:
        return None
    team, rows = _season_before({**c, "side": other})
    if not team or not rows:
        return None
    m = _margin(rows[-1], team)
    return None if m is None else 1 <= m <= 2


def daily_1118_tags(c, sports):
    """11/18 daily studies: the NHL dog off a cheap win (the residual the built weights leave) and the college hoops
    dog vs a favorite off a 1-2 point win - two LEADS, tracked only, never read by the board."""
    try:
        if c.get("market") != "ml" or sports.pt_day(c) < DAILY_1118_FROM:
            return []
        odds = c.get("odds") or 0
        if c.get("league") == "nhl" and 100 <= odds <= NHL_CHEAP_WIN_MAX_ODDS:
            return [NHL_CHEAP_WIN_DOG_TAG] if nhl_cheap_win_dog(c) else []
        if c.get("league") == "ncaab" and 100 <= odds <= 350:
            return [NCAAB_CLOSE_WIN_FAV_TAG] if fav_off_close_win(c) else []
        return []
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


GOALIE_1119_FROM = "2026-11-20"   # 11/19 FABLE - HOCKEY GOALIES x WHEN THE PRICE IS BEST (results/studies/goalie_timing_1119/):
#   a LEAD and its control, tracked only, never read by the board, from the 11/20 Pacific games. None = off.
NHL_VS_BACKUP_TAG = "NHL dog, the favorite's goalie tonight is NOT its #1 (lead)"   # the one goalie cell that moved: on
#   the R3 board 2023-26 the engine's posted hockey dogs went 51-44 +24.2% when the favorite started somebody other
#   than its #1 and 52-74 -5.1% when it started the #1 (the pulled-starter trap out - 24+ shots on the man on file;
#   train +17.0% / -5.9%, held +24.4% / +0.5%; with the trap in, a random same-size set of posted dogs as good 57 of 2,000), every hockey
#   dog 2023-26 +1.0% on 658 vs -14.7% on 1,249. NOT wired: every dog 2018-23 says nothing (-9.3% vs -10.6% - the gap
#   is about 0 in four of five seasons and +22 / +18 in 2023-25), the same split on the 2020-23 paid-odds rig's engine
#   dogs runs the OTHER way under the gate (score 0-6: their backup -16.3% on 172 vs their #1 +1.7% on 258) and is
#   small at it (+14.9% on 59 vs +7.2% on 67), and read off what 8 AM knows (the projection) the posted dogs don't
#   split at all (+11.7% on 73 vs +12.5% on 238). The tag reads the goalie the engine reads at its first look (the
#   known starter, else the goalie page's 8 AM name, else our projection - sports_players.starter_for) against the
#   team's clear #1 (sports_goalies.number_one). Judge both lines at 100 graded: the backup line 10+ points of ROI over
#   the #1 line = take it to the five checks as a weight on the hockey dog score at the confirmation.
NHL_VS_N1_TAG = "NHL dog, the favorite's goalie tonight IS its #1 (the lead's control)"


def nhl_other_net(c):
    """'bk' / 'n1' / None for an NHL side: is the goalie the engine reads for the OTHER team tonight (the known
    starter, else the goalie page's 8 AM name, else our own projection) that team's clear #1? None = no clear #1 /
    nobody to read / no box scores loaded."""
    import sports_goalies as sg
    import sports_players as sp
    g = _game(c)
    rows = sp.CACHE.get("nhl") or []
    side = c.get("side")
    if not g or not rows or side not in ("home", "away"):
        return None
    other = "away" if side == "home" else "home"
    n1 = sg.number_one(rows, g.get(other), g.get("start") or "9")
    who = sp.starter_for(rows, {**g, "league": "nhl"}, other)
    if not n1 or not who:
        return None
    return "n1" if sg._nm(who) == sg._nm(n1[0]) else "bk"


def goalie_1119_tags(c, sports):
    """11/19 FABLE - HOCKEY GOALIES: every NHL moneyline dog +100..+350 by the other net at the first look - the
    favorite's goalie is not its #1 (the LEAD) / is its #1 (the control). Tracked only - the board never reads it."""
    try:
        if not GOALIE_1119_FROM or c.get("market") != "ml" or c.get("league") != "nhl" \
                or sports.pt_day(c) < GOALIE_1119_FROM:
            return []
        if not 100 <= (c.get("odds") or 0) <= sports.DAILY_DOG_MAX:
            return []
        net = nhl_other_net(c)
        return [NHL_VS_BACKUP_TAG] if net == "bk" else [NHL_VS_N1_TAG] if net == "n1" else []
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


DAILY_1119_FROM = "2026-11-20"   # 11/19 daily studies (results/studies/daily_1119/): two LEADS, logs from the 11/20 games
NHL_WIRE_DOG_TAG = "NHL dog off a wire-to-wire win vs a team that never led and lost, rested, no 3+ streak, under +220 (lead)"
#   a LEAD, tracked only, never a weight (s9 -> fA): an NHL dog whose last game was a win it LED after the 1st and the
#   2nd period, against a team whose last game was a loss it TRAILED after both - -19.4% on 314 at the close 2016-26
#   (train -25.3% / held -12.3%, 0 of 9 seasons up, a price-matched placebo 25 of 2,000). The built weights carry most
#   of it: with the hot dog (3+ streak, -2), the back-to-back dog and the long dog (+220) taken out it is -13.0% on 187
#   (train -19.5% / held -5.9%, z -1.6, price-matched placebo 200 of 2,000) against -1.8% for every such dog; either
#   half of the pair alone is the base (-5.5% / -0.7%); ESPN's open -7.7% on 98, the paid morning -35.9% on 43. The NBA
#   twin flips (train +0.2% / held -24.4%). This line is the residual. Judge at 60 graded: -10% or worse against its
#   prices = the five checks as a -1 / -2 weight.
HOOPS_TWO_MAN_DOG_TAG = "hoops dog riding its top 2 scorers vs a balanced team (lead)"   # a LEAD, tracked only (s10): a
#   dog +100..+350 whose top 2 scorers have a top-fifth share of its points this season, against a team in the
#   bottom fifth - the NBA -25.1% on 111 (train -31.3% / held -19.9%, placebo 90 of 2,000; 10+ boxed games, shares
#   .374+ vs .298-), college hoops -15.2% on 378 (train -14.9% / held -15.6%, placebo 251; 5+ games, .437+ vs
#   .350-); the balanced favorite across +10.2% on 63 / +7.9% on 147. The same sign in two leagues and both halves,
#   but small and inside ~70 cells - neither league clears the placebo bar. A two-scorer dog by itself is the base.
#   Judge at 60 graded: -10% or worse = the five checks as a weight on the dog score / the dog read.
NHL_WIRE_MAX_ODDS = 219
TWO_MAN = {"nba": (10, 0.374, 0.298), "ncaab": (5, 0.437, 0.350)}   # league: (boxed games, top-heavy share, balanced share)
_BOX_PTS = {}


def _periods(x, side):
    try:
        return [int(v) for v in str(x.get("ls_" + side) or "").split(",")]
    except ValueError:
        return None


def wire_state(x, team):
    """'W' = `team` led after the 1st AND the 2nd period of this NHL final and won; 'L' = it trailed after both and
    lost; '' otherwise; None when the line score is unread."""
    ph, pa = _periods(x, "home"), _periods(x, "away")
    m = _margin(x, team)
    if not ph or not pa or len(ph) < 3 or len(pa) < 3 or m is None or m == 0:
        return None
    sign = 1 if x["home"] == team else -1
    l1, l2 = sign * (ph[0] - pa[0]), sign * (ph[0] + ph[1] - pa[0] - pa[1])
    return "W" if (l1 > 0 and l2 > 0 and m > 0) else "L" if (l1 < 0 and l2 < 0 and m < 0) else ""


def nhl_wire_dog(c):
    """The NHL side's last game (inside 10 days) was a wire-to-wire WIN, the other side's a never-led LOSS, and the
    side is rested and not on a 3+ game win streak - from the games file, finals before tonight only. None unread."""
    other = {"home": "away", "away": "home"}.get(c.get("side") or "")
    if not other:
        return None
    team, rows = _season_before(c)
    opp, orows = _season_before({**c, "side": other})
    if not team or not rows or not opp or not orows:
        return None
    G = _GAMES.get(c.get("league")) or {}
    now = (G.get(c.get("game_id")) or {}).get("start") or c.get("start") or ""
    try:
        d_me = (_utc(now) - _utc(rows[-1]["start"])).total_seconds() / 86400
        d_op = (_utc(now) - _utc(orows[-1]["start"])).total_seconds() / 86400
    except (TypeError, ValueError):
        return None
    if d_me > 10 or d_op > 10:
        return False
    a, b = wire_state(rows[-1], team), wire_state(orows[-1], opp)
    if a is None or b is None:
        return None
    if a != "W" or b != "L" or d_me < 1.6:
        return False                                         # (a back-to-back: the built rest weights read it)
    streak = 0
    for x in reversed(rows):
        mm = _margin(x, team)
        if mm is None or mm <= 0:
            break
        streak += 1
    return streak < 3                                        # (the hot dog: the built -2 reads it)


def _box_points(lg, season):
    """{team id: [(start, {player id: points})] oldest first} off the saved box scores of one hoops season (cached on
    the file's mtime)."""
    import csv
    import gzip
    import json
    import os
    path = os.path.join(sd.DATA, "roster", f"{lg}_{season}.csv.gz")
    try:
        mt = os.path.getmtime(path)
    except OSError:
        return {}
    hit = _BOX_PTS.get((lg, season))
    if hit and hit[0] == mt:
        return hit[1]
    by = {}
    with gzip.open(path, "rt", newline="") as f:
        for r in csv.DictReader(f):
            try:
                pts = float(json.loads(r.get("stats") or "{}").get("points") or 0)
            except (ValueError, TypeError):
                continue
            by.setdefault(r["team"], {}).setdefault((r["start"], r["gid"]), {})[r["pid"]] = pts
    out = {t: [(k[0], v) for k, v in sorted(d.items())] for t, d in by.items()}
    _BOX_PTS[(lg, season)] = (mt, out)
    return out


def top2_share(lg, team, start):
    """The share of `team`'s points this season (boxed games before `start`) scored by its top 2 scorers, or None
    under the league's games floor (TWO_MAN)."""
    if lg not in TWO_MAN or len(start or "") < 7:
        return None
    y, m = int(start[:4]), int(start[5:7])
    box = _box_points(lg, y if m >= 7 else y - 1).get(str(team)) or []
    tot, n = {}, 0
    for st, pl in box:
        if st >= start:
            break
        n += 1
        for pid, v in pl.items():
            tot[pid] = tot.get(pid, 0.0) + v
    allp = sum(tot.values())
    if n < TWO_MAN[lg][0] or allp <= 0:
        return None
    return sum(sorted(tot.values(), reverse=True)[:2]) / allp


def hoops_two_man_dog(c):
    """A hoops side whose top 2 scorers carry a top-fifth share of its points against a team in the bottom fifth
    (TWO_MAN) - None unread."""
    lg = c.get("league")
    g = _game(c)
    side = c.get("side")
    if lg not in TWO_MAN or not g or side not in ("home", "away"):
        return None
    other = "away" if side == "home" else "home"
    mine, his = top2_share(lg, g.get(side), g.get("start") or ""), top2_share(lg, g.get(other), g.get("start") or "")
    if mine is None or his is None:
        return None
    return mine >= TWO_MAN[lg][1] and his <= TWO_MAN[lg][2]


def daily_1119_tags(c, sports):
    """11/19 daily studies: the NHL dog off a wire-to-wire win against a team that never led (the residual the built
    weights leave) and the hoops dog riding two scorers against a balanced team - two LEADS, tracked only, never read
    by the board."""
    try:
        if not DAILY_1119_FROM or c.get("market") != "ml" or sports.pt_day(c) < DAILY_1119_FROM:
            return []
        odds = c.get("odds") or 0
        if c.get("league") == "nhl" and 100 <= odds <= NHL_WIRE_MAX_ODDS:
            return [NHL_WIRE_DOG_TAG] if nhl_wire_dog(c) else []
        if c.get("league") in TWO_MAN and 100 <= odds <= 350:
            return [HOOPS_TWO_MAN_DOG_TAG] if hoops_two_man_dog(c) else []
        return []
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


DAILY_1120_FROM = "2026-11-21"   # 11/20 daily studies (results/studies/daily_1120/): logs from the 11/21 games
NCAAB_TUNEUP_ATS_TAG = "college hoops spread side off a non-D1 tune-up vs a team off a D1 game"   # the BUILT rank weight's
#   line (sports.NCAAB_TUNEUP_W): ATS +5.4% on 1,944 at the close 2018-26 (train +3.9% / held +6.4%, 5 of 5 held seasons
#   up, placebo 0 of 2,000). Judge at 100 graded: under 50% covered = the weight comes off.
NCAAB_TUNEUP_DOG_TAG = "college hoops dog off a non-D1 tune-up vs a team off a D1 game (lead)"   # a LEAD, tracked only:
#   +15.0% on 570 at the close (train +19.1% / held +12.4%, month-and-price placebo 0 of 2,000) but +4.1% on 233 at
#   ESPN's open 2023-26 (2023 and 2026 down). Judge at 60: +10% or better = the five checks as +1 on the dog read.
LATE_CLOSER_TAG = "spread side winning the late quarters vs a team losing them (fade)"   # a LEAD, tracked only (S3): the
#   NBA side +25 or more in the 4th quarter over its last 10 against a team -25 or worse ATS -15.0% on 522 (train
#   -21.3% / held -9.6%, every held season down, placebo 9 of 2,000); college football (2nd half, last 4, +28 / -28)
#   -24.2% on 161 (train -27.6% / held -21.9%, placebo 8); the NFL the same sign on 80 (placebo 171); college hoops
#   nothing. The late-game scoreboard is the bench's minutes - the number over-reads it. Judge at 60: under 45%
#   covered = the five checks as a -0.02 spread-rank weight.
LATE_CLOSER = {"nba": (10, 25, 3, 4), "ncaaf": (4, 28, 2, 4), "nfl": (4, 21, 2, 4)}   # league: (games, margin, the late periods)


def late_margin(c):
    """The side's scoring margin in the late periods (the NBA's 4th quarter, football's 2nd half) over its last N
    games this season - from the games file, finals before tonight; None unless all N line scores are on file."""
    cfg = LATE_CLOSER.get(c.get("league"))
    if not cfg:
        return None
    n, _, lo, hi = cfg
    team, rows = _season_before(c)
    if not team or len(rows) < n:
        return None
    tot = 0
    for x in rows[-n:]:
        ph, pa = _periods(x, "home"), _periods(x, "away")
        if not ph or not pa or len(ph) < hi or len(pa) < hi:
            return None
        d = sum(ph[lo:hi]) - sum(pa[lo:hi])
        tot += d if x.get("home") == team else -d
    return tot


def late_closer_vs_fader(c):
    """True when this side has been winning the late periods by the league's margin and the other side losing them."""
    cfg = LATE_CLOSER.get(c.get("league"))
    other = {"home": "away", "away": "home"}.get(c.get("side") or "")
    if not cfg or not other:
        return None
    me, op = late_margin(c), late_margin({**c, "side": other})
    if me is None or op is None:
        return None
    return me >= cfg[1] and op <= -cfg[1]


def daily_1120_tags(c, sports):
    """11/20 daily studies: the college hoops side off a non-D1 tune-up (the spread rank weight's line + the dog, a
    lead) and the spread side that has been winning the late quarters against a team losing them (a lead). The tune-up
    flags are the board's (sports.mark_ncaab_tuneup); the leads are never read by the board."""
    try:
        if not DAILY_1120_FROM or sports.pt_day(c) < DAILY_1120_FROM:
            return []
        t = []
        if c.get("league") == "ncaab" and c.get("tuneup"):
            if c.get("market") == "spread":
                t.append(NCAAB_TUNEUP_ATS_TAG)
            elif c.get("market") == "ml" and 100 <= (c.get("odds") or 0) <= 350:
                t.append(NCAAB_TUNEUP_DOG_TAG)
        if c.get("market") == "spread" and c.get("league") in LATE_CLOSER and late_closer_vs_fader(c):
            t.append(LATE_CLOSER_TAG)
        return t
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


DAILY_1121_FROM = "2026-11-22"   # 11/21 daily studies (results/studies/daily_1121/): logs from the 11/22 games
UNDER_PRICES_DOG_TAG = "dog under its prices vs a team over its prices, last 10 (lead)"   # a LEAD, tracked only (S9): wins
#   minus what the closing no-vig prices expected over the last 10 priced games this season - a dog +100..+350 at -2.0
#   or worse against a team at +2.0 or better: the NBA +40.6% on 54 (train +49.4% 4 of 4 / held +33.0%), the NHL +7.8%
#   on 96 (+13.3% / +3.9%), college hoops +11.0% on 84 (+5.4% / +14.6%) against dog bases of -4.7% / -5.5% / -8.5% -
#   three leagues one way, every cell under 100 and z 2.2 at best. The market leans on the last ten results after the
#   prices already had them. Judge at 60 graded: +10% or better = the five checks as a +1 dog weight.
UNDER_PRICES = {"nba": (10, 2.0), "nhl": (10, 2.0), "ncaab": (10, 2.0)}   # league: (priced games back, the surplus)


def price_surplus(c):
    """The side's wins minus the closing no-vig chances over its last N priced games this season (finals before
    tonight, from the games file) - None under N priced games."""
    cfg = UNDER_PRICES.get(c.get("league"))
    if not cfg:
        return None
    key = (c.get("league"), c.get("game_id"), c.get("side"), id(_GAMES.get(c.get("league"))))
    if key in _SURPLUS:
        return _SURPLUS[key]
    if len(_SURPLUS) > 4000:
        _SURPLUS.clear()
    _SURPLUS[key] = v = _price_surplus(c, cfg)
    return v


_SURPLUS = {}                # (league, game, side, the games file in memory) -> the surplus, one pass a run


def _price_surplus(c, cfg):
    team, rows = _season_before(c)
    if not team:
        return None
    got = []
    for x in rows:
        try:
            h_, a_ = float(x.get("ml_home")), float(x.get("ml_away"))
            hs, as_ = float(x["home_score"]), float(x["away_score"])
        except (TypeError, ValueError, KeyError):
            continue
        if not h_ or not a_ or hs == as_:
            continue
        ph, pa = 1 / (1 + (h_ / 100 if h_ > 0 else 100 / -h_)), 1 / (1 + (a_ / 100 if a_ > 0 else 100 / -a_))
        p = ph / (ph + pa)
        home = x.get("home") == team
        got.append((1.0 if (hs > as_) == home else 0.0) - (p if home else 1 - p))
    if len(got) < cfg[0]:
        return None
    return round(sum(got[-cfg[0]:]), 3)


def under_prices_dog(c):
    """True when this side sits UNDER_PRICES' surplus or worse under its prices and the other side as far over them."""
    cfg = UNDER_PRICES.get(c.get("league"))
    other = {"home": "away", "away": "home"}.get(c.get("side") or "")
    if not cfg or not other:
        return None
    me, op = price_surplus(c), price_surplus({**c, "side": other})
    if me is None or op is None:
        return None
    return me <= -cfg[1] and op >= cfg[1]


NBA_PAINT_DOG_TAG = "NBA dog that shuts the paint"                       # 11/22 daily S1: the built +1 weight's forward record
NBA_VS_PAINT_DOG_TAG = "NBA dog vs a team that shuts the paint (fade)"    # ... and the built -1's (judge each at 60)


NHL_SLOPPY_DOG_TAG = "NHL dog that gives the puck away on the road (fade)"          # 11/23 daily S4: the built -1's judge (at 60)
NHL_SHELLED_DOG_TAG = "NHL dog that gave up 40+ shots last game, within 2 days (fade)"   # 11/23 daily S6: a LEAD (judge at 40)


def daily_1123_tags(c, sports):
    """11/23 daily studies S4 / S6: the hockey dog +100..+350 in the league's bottom fifth of takeaways minus giveaways
    on the road (the built half weight's forward record, games from sports.NHL_SLOPPY_FROM) and the one that gave up
    40+ shots in its last game and plays again within 2 days (a lead, no weight) - sports.mark_nhl_puck's stamps."""
    try:
        if c.get("market") != "ml" or c.get("league") != "nhl" or not 100 <= (c.get("odds") or 0) <= 350:
            return []
        t = [NHL_SLOPPY_DOG_TAG] if sports.nhl_sloppy_pts(c) < 0 else []
        if c.get("shelled") is True and sports.pt_day(c) >= sports.NHL_SLOPPY_FROM:
            t.append(NHL_SHELLED_DOG_TAG)
        return t
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


NCAAB_DEEP_ACROSS_TAG = "college hoops spread side across a deep team on its second day"      # 11/24 daily S9: the BUILT stack
NCAAB_DEEP_FADE_TAG = "college hoops spread side, the deep team on its second day (fade)"     # weight's two judges (at 40 each)
NCAAB_DEEP_DOG_TAG = "college hoops dog, the deep team on its second day (fade) (lead)"       # a LEAD, tracked only
NHL_SPLIT_HOME_TAG = "NHL home side whose home margin lags its road margin (fade) (lead)"     # 11/24 daily S2: a LEAD (judge at 60)
NHL_SPLIT_ROAD_TAG = "NHL road side at a team whose home margin lags its road margin (lead)"  # ... its mirror
NBA_HOME_HEAVY_DOG_TAG = "NBA road dog, home-heavy team with a winning margin (fade) (lead)"  # 11/24 daily S1: a LEAD (judge at 40)


def daily_1124_tags(c, sports):
    """11/24 daily studies: the deep college hoops team on its second day (the built spread-stack weight's two cover
    records + its dog, a lead) and the pros' home / road split (two leads) - sports.mark_ncaab_deep / mark_split's
    stamps; the leads are never read by the board."""
    try:
        t = []
        lg, mk, o = c.get("league"), c.get("market"), c.get("odds") or 0
        if lg == "ncaab" and sports.pt_day(c) >= sports.NCAAB_DEEP_FROM:
            if mk == "spread" and c.get("vs_deep_b2b"):
                t.append(NCAAB_DEEP_ACROSS_TAG)
            if mk == "spread" and c.get("deep_b2b"):
                t.append(NCAAB_DEEP_FADE_TAG)
            if mk == "ml" and c.get("deep_b2b") and 100 <= o <= 350:
                t.append(NCAAB_DEEP_DOG_TAG)
        if mk == "ml" and -200 <= o <= 350:
            if lg == "nhl" and c.get("split_lags"):
                t.append(NHL_SPLIT_HOME_TAG)
            if lg == "nhl" and c.get("vs_split_lags"):
                t.append(NHL_SPLIT_ROAD_TAG)
            if lg == "nba" and c.get("home_heavy_road") and 100 <= o <= 350:
                t.append(NBA_HOME_HEAVY_DOG_TAG)
        return t
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


NCAAB_2H_HOME_PTS_TAG = "college hoops home spread side getting points across a second-half road team (lead)"   # 11/25 daily S9:
NCAAB_2H_HOME_DOG_TAG = "college hoops home dog across a second-half road favorite (lead)"                        # LEADS, judge at 60 each
NCAAB_2H_ROAD_FAV_TAG = "college hoops second-half road team laying points (fade) (lead)"                         # ... the mirror


NCAAB_GLASS_NIGHT_TAG = "college hoops neutral-floor spread side beat up on the glass last game (fade) (lead)"   # 11/27 daily S2:
NCAAB_VS_GLASS_NIGHT_TAG = "college hoops neutral-floor spread side across a team beat up on the glass last game (lead)"   # LEADS, judge at 40 each


DAILY_1205_FROM = "2026-12-06"   # 12/5 daily studies (results/studies/daily_1205/; sports_building.py, sports_sched.short_night / nfl_cross / faced_best): logs from the 12/6 games
NCAAB_BUILDING_FAV_TAG = "college hoops home small fav -150..-101 in a weak building (the -1's judge)"   # the BUILT weight's own
#   record (sports.NCAAB_BUILDING_FROM / weigh_ncaab_building_fav): 357 of 723 where the close expected 386.4 (z -2.2),
#   -11.6% (train -14.0% / held -10.0%, 9 of 9 seasons down, placebo 23 of 2,000). Judge at 50 graded: the faded
#   favorites at -4% or better = the weight comes off; -12% or worse = the five checks for the full -0.02.
NCAAB_BUILDING_SPREAD_TAG = "college hoops spread side getting points in a weak building (the rank weight's judge)"   # the visitor
#   +1.5% on 3,440 (the home side laying them -10.5%, a random set as bad 0 of 2,000). Judge at 100 graded: under 50%
#   covered = the rank weight comes off; 54%+ = the stack play's replay for a place in the stack.
NCAAB_BUILDING_HOME_SPREAD_TAG = "college hoops home spread side laying points in a weak building (fade)"   # the other bench of the same games
NCAAB_LEAGUE_HOME_SPREAD_TAG = "college hoops home spread side in a league game before Jan 1 (fade) (lead)"   # S1: ATS -9.2% on 972
#   (train -7.3% / held -10.4%, 9 of 9 seasons down; against the non-league home side a random set as bad 46 of 2,000;
#   laying points -11.7%). Judge at 60: 52%+ covered = dead.
NCAAB_LEAGUE_ROAD_DOG_TAG = "college hoops road dog in a league game before Jan 1 (lead)"   # 160 of 412 against 147.1 (z +1.4), +4.4%
#   (train +1.0% / held +6.5%) against -6.7% for the non-league road dog. Judge at 40: +10% or better = the five checks.
NBA_SHORT_NIGHT_SPREAD_TAG = "NBA spread side whose top-3 minutes man had a short night last game, no blowout (lead)"   # S2: ATS +11.8%
#   on 296 (train +20.5%, 4 of 4 / held +4.3%); about 33 a season. Judge at 30: under 50% covered = dead.
NBA_VS_SHORT_NIGHT_DOG_TAG = "NBA dog facing a team whose top-3 minutes man had a short night last game (fade) (lead)"   # 25 of 97
#   against 34.8 (z -2.1), -36.8% (train -53.6% / held -19.7%, placebo 12 of 2,000). Judge at 30.
NFL_CROSS_HOME_DOG_TAG = "NFL home dog in a cross-conference game (fade) (lead)"   # S6: 64 of 211 against 77.8 (z -2.0), -20.8% (train
#   -30.6% / held -13.2%, placebo 54 of 2,000); the first fair number 52 of 175 against 64.4; the same-conference home
#   dog -3.5% early. Judge at 30.
NFL_FACED_BEST_DOG_TAG = "NFL dog whose last game was against a top-tenth team (fade) (lead)"   # S7: 37 of 133 against 47.0 (z -1.8),
#   -29.3% (train -19.2% / held -37.8%; on the road in that game 13 of 64; the first fair number 32 of 103 against 37.5,
#   college football's 39 of 134 against 46.7). Judge at 30.


DAILY_1215_FROM = "2026-12-16"   # 12/15 daily studies (results/studies/daily_1215/ S2 / S3 / f1): logs from the 12/16 games.
#   LEADS only - sports.mark_1215's stamps (b2b_first / opp_b2b_first), never read by the board. An NBA back-to-back that
#   opened with a DAY game (the first game started before 5 PM on its own building's clock) does not play like one:
NBA_DAY_SECOND_DOG_TAG = "NBA dog on the second night of a back-to-back that opened with a day game, the 8 AM price (lead - the -1's weak half)"
#   31 of 74 where the early price expected 25.4, +19.3% (the paid 8 AM look +27.9% on 32, ESPN's open +12.9% on 42)
#   against 323 of 1,012 where it expected 356.2 after a night game (-14.4%, a price-matched set as bad 29 of 2,000);
#   every price 71 of 132 against 60.6. The built -1 (sports.NBA_SECOND_NIGHT_PTS) sits on both. Judge at 30 graded:
#   +10% or better = the five checks for taking the -1 off after a day game; -10% or worse = dropped.
NBA_ACROSS_DAY_SECOND_SPREAD_TAG = "NBA spread side across a team on a back-to-back that opened with a day game (fade) (lead)"
#   the rested side across one covered -14.3% on 185 at the close (train -6.5% / held 2022-26 every season down, z
#   -2.0); across a night-first back-to-back -3.1% on 2,176 (the base). Judge at 40 graded: under 45% covered = the
#   five checks for a spread rank weight; 52%+ = dropped.


def daily_1215_tags(c, sports):
    """12/15 daily studies: two NBA LEADS off sports.mark_1215's stamps - never read by the board. A spread side gets
    the spread tag only (spread_tags calls this - the 12/14 lesson), a moneyline dog the dog tag only."""
    try:
        if (sports.pt_day(c) or "") < DAILY_1215_FROM or c.get("league") != "nba":
            return []
        mk, o = c.get("market", "ml"), c.get("odds") or 0
        if mk == "spread":
            return [NBA_ACROSS_DAY_SECOND_SPREAD_TAG] if c.get("opp_b2b_first") == "day" and not c.get("b2b_first") else []
        if mk == "ml" and 100 <= o <= 350 and c.get("b2b_first") == "day":
            return [NBA_DAY_SECOND_DOG_TAG]
        return []
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


H1_LIKES_DOG_TAG = "college hoops dog the first-half moneyline likes more than its price, the 8 AM look (lead)"
#   12/19 daily studies S1 (sports_h1_lean; sports.mark_h1_lean's h1_likes stamp; results/studies/daily_1219/): the
#   11/28 read - -1.7% on 5,403 against -11.1% on 6,904 for the rest - on a price that is up when the board posts (87%
#   of college games on the hourly log). This season on the board row: 50 of 138 against 46.6 expected (+4.2%).
H1_LIKES_LESS_DOG_TAG = "college hoops dog the first-half moneyline likes less than its price, the 8 AM look (the lead's control)"
#   155 of 406 against 147.8 (-1.0%) on the same rows. Judge the pair at 100 graded on the "more" line: 8+ points of
#   ROI over this line = the five checks for a +1 on the college dog read (the slot's own rows first); level or under
#   = dead. Never read by the board.


STACK_AGAINST_DOG = -0.02
STACK_AGAINST_DOG_TAG = "college hoops dog whose own spread stack is -0.02 or worse (fade) (lead)"
#   12/19 daily studies S4 (results/studies/daily_1219/s4_slot_dog_by_stack.py - the 12/17 dog rows, the board today's
#   code builds, 2023-10 -> 12/16/2026, the close): the built spread fades sitting on the DOG's own side. 674 of 2,119
#   where the close expected 748.2 (z -3.4), -14.2% against -6.0% for every dog; a price-matched set as bad 0 of 2,000 -
#   but it is the first half alone (to 6/30/25 -20.6%; 7/25 -> 10/26 -4.1%, this season -5.3% - the base). Not a weight.
#   Judge at 150 graded: -12% or worse = the five checks for a -1 on the college dog read.
STACK_AGAINST_READ_DOG_TAG = "college hoops dog at a read of 4+ whose own spread stack is -0.02 or worse (fade) (lead)"
#   the dogs the slot takes: 3 of 21 where the close expected 8.7 (the slot as live 10-25, -36.1%: 6-21 / 2-2 / 2-2)
#   against 56-53, +25.7% for every read-4+ dog with a stack on the row. 21 bets. Judge at 20 graded: under 30% won =
#   the five checks for keeping such a dog out of the slot's 1u (a -1 on its read); 40%+ = dead.


def daily_1219_tags(c, sports):
    """12/19 daily studies S1: the first-half moneyline's lean on a college hoops moneyline dog +100..+350 - both sides
    of the 11/28 cut (sports.mark_h1_lean's h1_likes stamp) - and S4, the dog whose own spread stack is against it (the
    spread_stack / dog_read stamps the board already carries). LEADS: logged, never read by the board."""
    try:
        if not sports.H1_LEAN_LEADS_FROM or (sports.pt_day(c) or "") < sports.H1_LEAN_LEADS_FROM:
            return []
        if c.get("league") != "ncaab" or c.get("market", "ml") != "ml" or not 100 <= (c.get("odds") or 0) <= 350:
            return []
        x = c.get("h1_likes")
        t = [H1_LIKES_DOG_TAG] if x is True else [H1_LIKES_LESS_DOG_TAG] if x is False else []
        stk = c.get("spread_stack")
        if isinstance(stk, (int, float)) and not isinstance(stk, bool) and stk <= STACK_AGAINST_DOG:
            t.append(STACK_AGAINST_DOG_TAG)
            rd = c.get("dog_read")
            if isinstance(rd, (int, float)) and not isinstance(rd, bool) and rd >= 4:
                t.append(STACK_AGAINST_READ_DOG_TAG)
        return t
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


DAILY_1218_FROM = "2026-12-19"   # 12/18 daily studies (results/studies/daily_1218/ S4 / f4 - the back-to-back by what happened
#   the first night; sports_sched.first_night -> first_night_m / opp_first_night_m, stamped by sports.mark_sched): logs from
#   the 12/19 games. One BUILT weight's judge + four LEADS the board never reads. Every hockey / NBA game 2018-19 ->
#   12/4/2026 with one team on its second night and the other rested, ESPN's close.
NHL_B2B_WIN_DOG_TAG = "NHL dog on its second night off a 3+ goal win, the favorite rested (the -1's judge)"
#   the BUILT weight's record (sports.NHL_B2B_WIN_FROM / nhl_b2b_win_pts): 56 of 223 where the close expected 87.7
#   (z -4.4), -39.3% (2018-22 -36.6% / 2023-26 -42.4%, the open -46.1%, 9 of 9 seasons under, placebo 0 of 2,000; 3 of
#   2,000 against the tired dogs themselves). Judge at 30 graded: over +5% = the weight comes off; -25% or worse = the
#   five checks for the full 2.
NHL_VS_B2B_WIN_FAV_TAG = "NHL rested small fav -150..-101 vs a team on its second night off a 3+ goal win (lead)"
#   95 of 153 against 81.6 (z +2.2), +10.7% (+8.4% / +13.4%, the open +17.8%; 34 of 2,000 against every rested small
#   favorite across a tired team). Judge at 40: +8% or better = the five checks for a +1 point on the favorite's read.
NHL_VS_B2B_LOSS_DOG_TAG = "NHL rested dog vs a favorite on its second night off a 3+ goal loss (fade) (lead)"
#   the hockey Dog's / the 💎's own spot, the one cell of it that runs under: 33 of 93 against 38.4, -16.8% (-18.9% /
#   -13.7%; 92 of 2,000 against every rested dog across a tired favorite, which is +3.0% on 544). Judge at 30: -10% or
#   worse = the five checks for a -1 (the max play's read first).
NBA_B2B_LOSS_DOG_TAG = "NBA dog on its second night off a 15+ point loss, the favorite rested (lead)"
#   70 of 176 against 59.4 (z +1.7), +13.9% (+13.5% / +14.7%); every price the team on its second night off a 15+ loss
#   136 of 269 against 115.4 (z +2.7; 3 of 2,000 against every tired team). The built -1 on an NBA dog's second night
#   (12/1, the 8 AM price) still reads on it. Judge at 40: +10% or better = the five checks for taking the -1 back there.
NBA_VS_B2B_LOSS_TAG = "NBA rested dog / small fav vs a team on its second night off a 15+ point loss (fade) (lead)"
#   the dog 21 of 78 against 28.4 (-29.7%), the small favorite -150..-101 18 of 49 against 26.1 (-33.7%) - both halves
#   down. Judge at 40: -12% or worse = the five checks for a -1 on the dog / a point on the favorite.


def daily_1218_tags(c, sports):
    """12/18 daily studies: the back-to-back by what happened the first night - the built hockey weight's own record +
    four LEADS (sports.mark_sched's first_night_m / opp_first_night_m stamps); the leads are never read by the board."""
    try:
        if (sports.pt_day(c) or "") < DAILY_1218_FROM or c.get("market", "ml") != "ml":
            return []
        lg, o = c.get("league"), c.get("odds") or 0
        me, th = c.get("first_night_m"), c.get("opp_first_night_m")
        me = me if isinstance(me, int) and not isinstance(me, bool) else None
        th = th if isinstance(th, int) and not isinstance(th, bool) else None
        t = []
        if lg == "nhl":
            if 100 <= o <= 350 and me is not None and me >= sports.NHL_B2B_WIN_GOALS:
                t.append(NHL_B2B_WIN_DOG_TAG)
            if -150 <= o <= -101 and th is not None and th >= sports.NHL_B2B_WIN_GOALS:
                t.append(NHL_VS_B2B_WIN_FAV_TAG)
            if 100 <= o <= 350 and th is not None and th <= -sports.NHL_B2B_WIN_GOALS:
                t.append(NHL_VS_B2B_LOSS_DOG_TAG)
        elif lg == "nba":
            big = sports.B2B_LOSS_POINTS
            if 100 <= o <= 350 and me is not None and me <= -big:
                t.append(NBA_B2B_LOSS_DOG_TAG)
            if (100 <= o <= 350 or -150 <= o <= -101) and th is not None and th <= -big:
                t.append(NBA_VS_B2B_LOSS_TAG)
        return t
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


DAILY_1221_FROM = "2026-12-22"   # 12/21 daily studies (results/studies/daily_1221/ S2 - the back-to-back spot by who plays for
#   the dog tonight; the 12/5 rig, 2018-26, ESPN's close): logs from the 12/22 games. TWO LEADS off stamps the board
#   already carries (rested_vs_b2b, absent), never read by it. The 12/21 ⭐ was the Knicks +105, rested against the
#   Cavaliers on their second night, with Jalen Brunson (their top scorer) and three more guards out. AT THE CLOSE the
#   NBA dog whose top scorer sits is at its price (588 of 1,723 against 588.5 expected) and so is the spot: the rested
#   dog against a second-night favorite 252 of 663 against 241.5 - with all three of its top-minutes men playing 116 of
#   292 against 109.6 (held +11.8%, the open +21.7% on 106), with one or more sitting 136 of 371 against 131.9 (held
#   -12.9%, the open -10.2% on 130). Nothing past |z| 1 - no weight, no size; the split is the tracker's to read.
NBA_SPOT_SHORT_TAG = "NBA dog rested against a second-night favorite, a top-3 scorer of its own out at the post (lead)"
NBA_SPOT_FULL_TAG = "NBA dog rested against a second-night favorite, no top-3 scorer of its own out at the post (the lead's control)"
#   Judge at 40 graded on the first line: -10% or worse while the control is above 0 = the five checks for taking the
#   back-to-back spot's points back from a dog whose own top-3 scorer sits; above 0 = dead, the spot is the spot.


def daily_1221_tags(c, sports):
    """12/21 daily studies S2: the NBA dog on the back-to-back spot (rested, the favorite on its second night) by
    whether one of its own top-3 scorers is out at the post (the leg's `absent`). LEADS: logged, never read by the board."""
    try:
        if (sports.pt_day(c) or "") < DAILY_1221_FROM or c.get("league") != "nba" or c.get("market") != "ml":
            return []
        if not (100 <= (c.get("odds") or 0) <= 350) or not c.get("rested_vs_b2b"):
            return []
        return [NBA_SPOT_SHORT_TAG if c.get("absent") else NBA_SPOT_FULL_TAG]
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


DAILY_1220_FROM = "2026-12-21"   # 12/20 daily studies (results/studies/daily_1220/ S1 - the ½u spread stack play by what its
#   stack is made of; the 12/17 rows, 2021-22 -> 12/16/2026, the close): logs from the 12/21 games. A LEAD - off stamps
#   the board already carries (ats_gap, opp_tp_net, spread_stack), never read by it. The 12/19 board lost three stack
#   plays, two of them - and two of the 12/20 board's - the same two weights and nothing else: across the hot-ATS side
#   (+0.03) + across a team lucky from three (+0.02) = exactly the +0.05 a play needs; both say "they have been running
#   hot" about the same opponent. THE PAIR ALONE IS NOT ONE FACT COUNTED TWICE: 313-251 (55.5%), +6.0% (2021-25 55.0% /
#   2025-27 57.4%, 5 of 6 seasons up, inside a random draw of the pool 409 of 2,000) against 56.9% for the pool - but it
#   is the thinnest make-up (a point worse than the close 52.2%) and the 12/17 January watch lives in it: January
#   116-120 (49.2%) - Jan 1-15 54-42, JAN 16-31 62-78 (44.3%; 44.0% / 45.2% in the halves, 4 of 5 seasons down, a
#   random draw of the pool as bad 1 of 2,000) - against 133-100 for the rest of the pool that month and 192-127
#   (60.2%) for the pair in February-March. A cut of a cut drawn after the table (50 cells), so nothing moves.
STACK_PAIR_TAG = "college hoops stack side made of the regression pair alone: across hot-ATS + across lucky-from-three (lead)"
#   Judge at 40 graded: under 50% covered = the five checks for asking the pair a third weight (a play at +0.06 when the
#   stack is only these two); 55%+ = dead, the pair is the pool. Read its Jan 16-31 rows apart on 2/1 (lt_first prints
#   the months): under 45% on 15+ = the same five checks for that stretch alone.


def daily_1220_tags(c, sports):
    """12/20 daily studies S1: the college hoops spread side whose study stack is +0.05 on the regression pair alone
    (sports.ncaab_stack_pair). A LEAD: logged, never read by the board."""
    try:
        if (sports.pt_day(c) or "") < DAILY_1220_FROM or c.get("league") != "ncaab" or c.get("market") != "spread":
            return []
        return [STACK_PAIR_TAG] if sports.ncaab_stack_pair(c) else []
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


DAILY_1217_FROM = "2026-12-18"   # 12/17 daily studies (results/studies/daily_1217/ S3 / S3b - the ½u spread stack play on its
#   own replay, funnel7.py: every college hoops spread side the board today's code would have seen, 2021-22 -> 12/16):
#   logs from the 12/18 games. LEADS - stamps the board already carries (opp_star_back / spread_stack), never read by it.
#   THE STAR'S 2ND GAME BACK (built 11/4 as a -3 dog weight, -0.03 on the favorite and +/-0.03 on the spread RANK - never
#   in the ½u stack: "add it when b5 is re-run", 11/11). The side ACROSS it covered 145-94 (60.7%), +15.5% (2021-25
#   102-71 / the two seasons the 11/4 study never saw 43-23, 6 of 6 seasons up, a point worse than the close 57.8%, a
#   random set as good 1 of 2,000) - the built weight holds. IN THE STACK at +/-0.03 it would add 30-16 (stack
#   +0.02..+0.04) and drop 6-9: the change 39-22, but 10-9 in the clean half (2025-26 + this season) and the pool
#   +8.6% -> +9.5% (the clean half +9.1% -> +9.0%) - under the bar, NOT in the stack.
NCAAB_STAR_BACK_SPREAD_TAG = "college hoops spread side across a top scorer's 2nd game back (the rank weight's cover record)"
#   Judge at 50 graded: 57%+ covered = it goes in the ½u stack at +0.03 / -0.03 (the replay is in hand); under 50% = the
#   five checks for taking the rank weight off.
NCAAB_STAR_BACK_STACK_TAG = "college hoops spread side across a top scorer's 2nd game back, stack +0.02..+0.04 (a stack play with the weight in)"
#   the plays the weight would add (about 9 a season) - their own record, read with the tag above.


def daily_1217_tags(c, sports):
    """12/17 daily studies: two spread LEADS off stamps the board already carries - never read by the board."""
    try:
        if (sports.pt_day(c) or "") < DAILY_1217_FROM or c.get("league") != "ncaab" or c.get("market") != "spread":
            return []
        if not c.get("opp_star_back") or c.get("star_back"):
            return []
        t = [NCAAB_STAR_BACK_SPREAD_TAG]
        if 0.02 - 1e-9 <= (c.get("spread_stack") or 0) < 0.05 - 1e-9:
            t.append(NCAAB_STAR_BACK_STACK_TAG)
        return t
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


SPREAD_REACH = True              # 📒 12/14: spread_tags calls the 12/4 / 12/5 / 12/6 / 12/14 tag functions (False = as before)
DAILY_1214_FROM = "2026-12-15"   # 12/14 daily studies (results/studies/daily_1214/ S1 / S2): logs from the 12/15 games.
#   LEADS only - stamps the board already carries (opp_top_out, dog_ctx, hurt, top_sat_last), never read by the board.
#   S2 - THE COLLEGE HOOPS TOP SCORER WHO SAT THE LAST GAME, BY WHAT HIS TEAM DID WITHOUT HIM (box scores 2021-26, the
#   live read sports_ncaab_roster.top_out, a D1 game missed; ESPN's close): the side ACROSS covers +3.2% on 1,159 when
#   his team LOST that game (train +2.9% / held +3.6%, 6 of 2,000 against its own control) and -2.8% on 812 when it WON
#   (train -5.2% / held +0.4%, 525 of 2,000 - the base). Under the day's bar (114 cells, |z| 3.5), so nothing moves:
NCAAB_TOPOUT_WON_SPREAD_TAG = "college hoops spread side across a top scorer who sat a game his team WON (the stack fact's weak half)"
#   the half of the built +0.03 stack fact with nothing behind it in the replay. Judge at 60 graded: under 50% covered =
#   the owner's call on taking the +0.03 off this half (the stack play's replay first); 54%+ = it stands.
NCAAB_TOPOUT_LOST_DOG_TAG = "college hoops dog across a team that LOST its last game without its top scorer (lead)"
#   116 of 246 at the close, +18.5% against -2.8% for the dogs across a team that lost with its man in (train +13.7%,
#   3 of 3 / held +25.0%; a price-matched set as good 16 of 2,000; z +2.1). Judge at 40: +10% or better = the five
#   checks for a +1 on the dog read.
NCAAB_TOPOUT_WON_DOG_TAG = "college hoops dog across a team that WON its last game without its top scorer (fade) (lead)"
#   -23.3% on 238 against -9.9% (train -28.5% / held -16.1%; 95 of 2,000; won it as the favorite -31.8% on 148).
#   Judge at 40: -15% or worse = the five checks for a -1.
#   S1 - THE HOCKEY HOLD (sports.hurt: 2+ men out = no units; "not studied yet" in hockey): by the box 2021-26 the dog
#   with 2+ everyday skaters who sat its last game won 453 of 1,171 where the early price expected 454.6 (-4.5%
#   against -4.6% for every dog); with all three top ice-time men in its last game 278 of 660 against 261.4 (+2.8%),
#   with one of them among the missing 175 of 511 against 193.2 (-13.9% - the 12/2 weight's ground). The study is the
#   box score, the hold is the injury report - so the hold's own sides are logged, never moved:
NHL_HELD_DOG_TAG = "NHL dog the 2+ men out hold keeps off the board, its top ice-time men all played its last game (the hold's judge)"
#   Judge at 60 graded: -5% or better against its prices = the owner's call on weighing instead of holding (the NBA's
#   10/28 rule - the top men are already weighed); -15% or worse = the hold stands and the question is closed.
NHL_HELD_TOP_DOG_TAG = "NHL dog the 2+ men out hold keeps off the board, a top ice-time man sat its last game"   # its control


def daily_1214_tags(c, sports):
    """12/14 daily studies: five LEADS off stamps the board already carries - never read by the board."""
    try:
        if (sports.pt_day(c) or "") < DAILY_1214_FROM:
            return []
        lg, mk, o = c.get("league"), c.get("market", "ml"), c.get("odds") or 0
        won = (c.get("dog_ctx") or {}).get("opp_won")
        if lg == "ncaab" and c.get("opp_top_out") is True and not c.get("top_out") and won in (True, False):
            if mk == "spread":
                return [NCAAB_TOPOUT_WON_SPREAD_TAG] if won else []
            if mk == "ml" and 100 <= o <= 350:
                return [NCAAB_TOPOUT_WON_DOG_TAG if won else NCAAB_TOPOUT_LOST_DOG_TAG]
            return []
        if lg == "nhl" and mk == "ml" and 100 <= o <= 350:
            men = [x for x in (c.get("hurt") or c.get("hurt_weighed") or []) if "suspension" not in str(x)]   # (12/15: the
            #   hold is off when no key man is missing - sports.NHL_HOLD_KEY_FROM; the side it let through carries
            #   hurt_weighed and this tag is its judge: at 60 graded, -15% or worse = the hold comes back)
            n = c.get("top_sat_last")
            if men and isinstance(n, int) and not isinstance(n, bool):
                return [NHL_HELD_DOG_TAG if n == 0 else NHL_HELD_TOP_DOG_TAG]
        return []
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


DAILY_1206_FROM = "2026-12-07"   # 12/6 daily studies (results/studies/daily_1206/ S2; sports_card_sell.threes_edge): logs from the 12/7 games
NCAAB_THREES_FAV_TAG = "college hoops small fav -150..-101 the card's threes edge would sell (fade)"   # 213 of 463 against 246.3
#   (z -3.1), -17.3%, train -17.1% / held -17.5%, the open -18.9%, a price-matched set as bad 0 of 2,000 - but ~130 cells
#   were read that day (counted against all of them it does not clear) and it is the built three-point-luck read's
#   cousin: a LEAD. Judge at 50 graded: -10% or worse = the five checks for a -1 on the favorite's weighed read;
#   -2% or better = dropped.
NCAAB_THREES_SPREAD_TAG = "college hoops spread side the card's threes edge would sell (fade)"   # ATS -9.5% on 3,418
#   (train -12.0% / held -6.2%; 2025-26 -2.4%). Judge at 100 graded: under 47% covered = the stack play's replay for
#   a -0.02 in the stack; 51%+ = dropped.


def daily_1206_tags(c, sports):
    """12/6 daily studies: two LEADS off sports.mark_1206's stamp (case_threes) - never read by the board."""
    try:
        if sports.pt_day(c) < DAILY_1206_FROM or c.get("league") != "ncaab" or c.get("case_threes") is not True:
            return []
        if c.get("market") == "spread":
            return [NCAAB_THREES_SPREAD_TAG]
        if c.get("market", "ml") == "ml" and -150 <= (c.get("odds") or 0) <= -101:
            return [NCAAB_THREES_FAV_TAG]
        return []
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


def daily_1205_tags(c, sports):
    """12/5 daily studies: the built weak-building weights' records + six LEADS (sports.mark_building / mark_1205's
    stamps) - the leads are never read by the board."""
    try:
        if sports.pt_day(c) < DAILY_1205_FROM:
            return []
        t, lg, o, side = [], c.get("league"), c.get("odds") or 0, c.get("side")
        dog, small = 100 <= o <= 350, -150 <= o <= -101
        if c.get("market") == "spread":
            try:
                line = float(c.get("line"))
            except (TypeError, ValueError):
                line = None
            if lg == "ncaab" and c.get("weak_building") is True and line is not None:
                if side == "away" and line > 0:
                    t.append(NCAAB_BUILDING_SPREAD_TAG)
                if side == "home" and line < 0:
                    t.append(NCAAB_BUILDING_HOME_SPREAD_TAG)
            if lg == "ncaab" and c.get("league_early") is True and side == "home":
                t.append(NCAAB_LEAGUE_HOME_SPREAD_TAG)
            if lg == "nba" and c.get("short_night") is True:
                t.append(NBA_SHORT_NIGHT_SPREAD_TAG)
            return t
        if c.get("market", "ml") != "ml":
            return []
        if lg == "ncaab":
            if small and side == "home" and c.get("weak_building") is True:
                t.append(NCAAB_BUILDING_FAV_TAG)
            if dog and side == "away" and c.get("league_early") is True \
                    and not (NCAAB_LEAGUE_ROAD_DOG_DEAD_FROM and (sports.pt_day(c) or "") >= NCAAB_LEAGUE_ROAD_DOG_DEAD_FROM):
                t.append(NCAAB_LEAGUE_ROAD_DOG_TAG)              # (⚖️ 12/23: judged at 40 - closed)
        if lg == "nba" and dog and c.get("vs_short_night") is True:
            t.append(NBA_VS_SHORT_NIGHT_DOG_TAG)
        if lg == "nfl" and dog:
            if side == "home" and c.get("cross_conf") is True:
                t.append(NFL_CROSS_HOME_DOG_TAG)
            if c.get("faced_best") is True:
                t.append(NFL_FACED_BEST_DOG_TAG)
        return t
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


DAILY_1204_FROM = "2026-12-05"   # 12/4 daily studies (results/studies/daily_1204/ S4 -> f4, S8 -> f8; sports_sched.last_result): logs from the 12/5 games
#   LEADS only - sports.mark_last's stamps, never read by the board. Football, a regular-season game:
CFB_WNC_DOG_TAG = "college football dog that won and did not cover its last game (lead)"   # the team at every price won 822 of
#   1,350 where the close expected 783.1 (z +2.5) and covered 53.9%; as a dog +100..+350 136 of 351 against 121.7,
#   +7.7% (both halves; the first fair number 100 of 238 against 82.6) - a price-matched set as good 158 of 2,000, so
#   no weight. Judge at 40 graded: under -5% = dead; +10% or better = the five checks for a +1 on the dog score.
CFB_VS_WNC_DOG_TAG = "college football dog facing a team that won and did not cover its last game (fade) (lead)"   # 130 of 441
#   against 148.7 (z -1.9), -16.5% (placebo 21 of 2,000; 2018-21 flat, 2022-26 83 against 100.2). Judge at 40.
CFB_WNC_SPREAD_TAG = "college football spread side off a win that did not cover (lead)"   # covered 53.9% on 1,318, +3.0% against
#   -4.6% (2018-21 +3.3% / 2022-26 +2.9%, a random set as good 1 of 2,000; FBS against FBS 54.2%). Judge at 60: under 50% = dead.
NFL_LC_DOG_TAG = "NFL dog that lost and covered its last game (fade) (lead)"   # the team at every price 129 of 351 against 146.8
#   (z -2.1, both halves, 7 of 9 seasons down); the dog 52 of 176 against 59.5, -19.1%. Judge at 40.
FB_LC_SPREAD_TAG = "football spread side off a loss that covered (fade) (lead)"   # the NFL covered 44.7% on 342 (-14.4%, placebo
#   41 of 2,000), college 48.5% on 1,167 (-7.5%; getting 7+ that day 47.2%). Judge at 60: 52%+ covered = dead.
CFB_LC_FAV_TAG = "college football small fav -150..-101 that lost and covered its last game (fade) (lead)"   # 44 of 107 against
#   56.4 (z -2.4), -25.3% (both halves, placebo 21 of 2,000) - the Lock's own band. Judge at 30.
NHL_VICTIM_TAG = "NHL side that lost its last game as a -200 or shorter favorite (the upset victim) (lead)"   # 416 of 694 against
#   392.1 the next time out (z +1.9, 8 of 9 seasons up; the dog 67 of 144 against 60.5). Judge at 60.
NHL_VS_VICTIM_DOG_TAG = "NHL dog facing a team that lost its last game as a -200 or shorter favorite (fade) (lead)"   # 168 of 470
#   against 180.4, -10.1% (both halves, the open -21.9% on 170). Judge at 40.
NBA_VS_VICTIM_FAV_TAG = "NBA small fav -150..-101 facing a team that lost its last game as a -250 or shorter favorite (fade) (lead)"
#   57 of 131 against 69.5 (z -2.2), -21.5% (train -16.6% / held -27.4%, placebo 40 of 2,000) - the NBA favorite play's band. Judge at 30.


def daily_1204_tags(c, sports):
    """12/4 daily studies: nine LEADS off sports.mark_last's stamps (what a team did in its last game against the
    number) - never read by the board."""
    try:
        if sports.pt_day(c) < DAILY_1204_FROM:
            return []
        t, lg, o = [], c.get("league"), c.get("odds") or 0
        if c.get("market") == "spread":
            if lg == "ncaaf" and c.get("last_wnc") is True:
                t.append(CFB_WNC_SPREAD_TAG)
            if lg in ("nfl", "ncaaf") and c.get("last_lc") is True:
                t.append(FB_LC_SPREAD_TAG)
            return t
        if c.get("market", "ml") != "ml":
            return []
        dog, small = 100 <= o <= 350, -150 <= o <= -101
        if lg == "ncaaf":
            if dog and c.get("last_wnc") is True:
                t.append(CFB_WNC_DOG_TAG)
            if dog and c.get("vs_wnc") is True:
                t.append(CFB_VS_WNC_DOG_TAG)
            if small and c.get("last_lc") is True:
                t.append(CFB_LC_FAV_TAG)
        if lg == "nfl" and dog and c.get("last_lc") is True:
            t.append(NFL_LC_DOG_TAG)
        if lg == "nhl":
            if c.get("upset_victim") is True and -400 <= o <= 350:
                t.append(NHL_VICTIM_TAG)
            if dog and c.get("vs_upset_victim") is True:
                t.append(NHL_VS_VICTIM_DOG_TAG)
        if lg == "nba" and small and c.get("vs_upset_victim") is True:
            t.append(NBA_VS_VICTIM_FAV_TAG)
        return t
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


DAILY_1203_FROM = "2026-12-04"   # 12/3 daily studies (results/studies/daily_1203/ S1 / S7; sports_resume.py): logs from the 12/4 games
NCAAB_RESUME_TAG = "college hoops road / neutral dog with the resume, Jan-Mar (the -1's judge)"
#   the BUILT weight's own record (sports.NCAAB_RESUME_FROM / ncaab_resume_pts): a dog +100..+350 rated below the favorite
#   that beat a team rated above it while the favorite lost to a team rated below the dog - January-March away from home
#   833 of 2,748 where the close expected 939.4 (z -4.3), -15.6% against -5.0% without the resume (train -18.3% / held
#   -13.6%, the open -12.8%, placebo 0 of 2,000; the cut to the months and the floor came out of the control table).
#   Judge at 60 graded: over +5% = the weight comes off; -15% or worse = the five checks for the full 2.
NBA_VS_HOME_L3_TAG = "NBA road dog vs a home team that lost its last 3 home games (lead)"   # S7 -> f7n: 135 of 299 where the
#   close expected 111.7 (z +2.8), +16.4% (train +20.4% / held +12.0%, 7 of 8 seasons up, the open +6.0% on 102, a
#   price-matched set as good 7 of 2,000); not the cold-team skid (+13.8% on 230 without a 5+ losing streak); no college
#   or hockey twin. A LEAD, judge at 40 graded (under 40% won = dead; 45%+ = the five checks for a +1 on the NBA dog score).


def daily_1203_tags(c, sports):
    """12/3 daily studies: the built resume weight's own record + one LEAD (the NBA road dog facing a home team that
    lost its last 3 at home) - sports.mark_resume's stamps; the lead is never read by the board."""
    try:
        if sports.pt_day(c) < DAILY_1203_FROM:
            return []
        t = []
        if c.get("market", "ml") != "ml" or not 100 <= (c.get("odds") or 0) <= 350:
            return []
        if c.get("league") == "ncaab" and sports.ncaab_resume_pts(c) < 0:
            t.append(NCAAB_RESUME_TAG)
        if c.get("league") == "nba" and c.get("side") == "away" and c.get("vs_home_l3") is True:
            t.append(NBA_VS_HOME_L3_TAG)
        return t
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


DAILY_1202_FROM = "2026-12-03"   # 12/2 daily studies (results/studies/daily_1202/ S1 / S8 / S4 / S10; sports_sched.py): logs from the 12/3 games
NBA_TOP_SAT_TAG = "NBA dog whose top-3 minutes man sat its last game, the 8 AM price (the -1's judge)"
#   the BUILT weight's own record (sports.TOP_SAT_FROM / top_sat_pts): at the early price 897 of 2,754 where it expected
#   970.1 (z -2.95), -11.1% against -6.8% for every dog, 2020-26 (the paid 8 AM look / ESPN's open, placebo 4 of 2,000).
#   Judge at 60 graded: over +5% = the weight comes off; -15% or worse = the five checks for the full 2.
NHL_TOP_SAT_TAG = "NHL dog whose top-3 ice-time skater sat its last game, the 8 AM price (the -1's judge)"
#   the hockey half: 414 of 1,189 against 453.9 (z -2.4), -13.4% against -3.5%, 2021-26 (placebo 2 of 2,000). The same judge.
NBA_WHOLE_FAV_TAG = "NBA small fav -150..-101, its top three all played its last game, not a second night, the 8 AM price (lead)"
#   S1's other side: 555 of 965 where the early price expected 513.3 (z +2.7), +3.7% (the 8 AM look +3.9% / the open
#   +3.4%); the close moves 0.8 points its way. A LEAD, judge at 60 graded - never read by the board.
NHL_WAS_FAV_DOG_TAG = "NHL dog that was the favorite the last time these two met this season (lead)"   # S4: 686 of 1,552 where the
#   close expected 661.2 (z +1.3), -0.4% against -5.7% for every dog (train -6.0% / held +4.5%, the open +9.8% on 470). A LEAD, judge at 60.
NHL_FLIP_FAV_TAG = "NHL small fav -150..-101 that was the dog the last time these two met this season (fade) (lead)"   # S4, the same
#   games from the other side: 573 of 1,140 against 597.8 (z -1.5), -8.4% (train -6.9% / held -9.8%, placebo 24 of 2,000);
#   255 of 532 against 278.6 when it won that meeting. A LEAD, judge at 60 graded.
NHL_LONGEST_PRICE_TAG = "NHL dog at the longest price of its season, 15+ priced games in (fade) (lead)"   # S10: 155 of 517 against
#   171.0 (z -1.5), -13.6% (train -12.6% / held -14.5%, the open -21.9% on 193); the NBA twin 42 of 182 against 51.8. A LEAD, judge at 40.


def daily_1202_tags(c, sports):
    """12/2 daily studies: the built top-minutes-man weight's two records + four LEADS (the NBA small favorite at full
    strength, the hockey price flip both ways, the hockey dog at its longest price) - sports.mark_sched's stamps; the
    leads are never read by the board."""
    try:
        if sports.pt_day(c) < DAILY_1202_FROM:
            return []
        t = []
        lg, mk, o = c.get("league"), c.get("market", "ml"), c.get("odds") or 0
        if mk != "ml":
            return []
        n = c.get("top_sat_last")
        sat = isinstance(n, int) and not isinstance(n, bool) and n >= 1
        if 100 <= o <= 350:
            if lg == "nba" and sat:
                t.append(NBA_TOP_SAT_TAG)
            if lg == "nhl" and sat:
                t.append(NHL_TOP_SAT_TAG)
            if lg == "nhl" and c.get("was_fav_last") is True:
                t.append(NHL_WAS_FAV_DOG_TAG)
            if lg == "nhl" and c.get("longest_price") is True:
                t.append(NHL_LONGEST_PRICE_TAG)
        if -150 <= o <= -101:
            if lg == "nba" and n == 0 and n is not False and c.get("second_night") is False:
                t.append(NBA_WHOLE_FAV_TAG)
            if lg == "nhl" and c.get("was_fav_last") is False:
                t.append(NHL_FLIP_FAV_TAG)
        return t
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


DAILY_1201_FROM = "2026-12-02"   # 12/1 daily studies (results/studies/daily_1201/ S1 / S2 / S7; sports_sched.py): logs from the 12/2 games
NBA_SECOND_NIGHT_TAG = "NBA dog on the second night of a back-to-back, the 8 AM price (the -1's judge)"
#   the BUILT weight's own record (sports.NBA_SECOND_NIGHT_FROM / nba_second_night_pts): at the early price 351 of 1,076
#   where it expected 378.2 (z -1.8), -12.2% against -6.0% for every dog, 2020-26 (the paid 8 AM look / ESPN's open,
#   placebo 69 of 2,000); a fair dog at the close. Judge at 60 graded: over +5% = the weight comes off; -15% or worse =
#   the five checks for the full 2.
NHL_ALT_HANGOVER_TAG = "NHL dog in its first game after a road game in Denver / Salt Lake City (fade) (lead)"   # S2: 36 of 121
#   where the close expected 47.4 (z -2.2), -31.2% (train -34.0% / held -29.7%, 8 of 9 seasons down, the open -19.9% on
#   53, a price-matched placebo 14 of 2,000); the NBA twin is nothing. A LEAD, judge at 30 graded (under 32% won = the
#   five checks for a -1 on the hockey dog score).
NHL_BEFORE_BREAK_TAG = "NHL dog in its last game before 3+ days off (fade) (lead)"   # S7: 168 of 493 against 194.9 (z -2.5),
#   -17.8% (train -14.7% / held -20.8%, the open -20.1% on 169, placebo 28 of 2,000); most of it is the dog that is also
#   on a back-to-back that night (41 of 153 against 59.5), the NBA twin is not clear. A LEAD, judge at 40 graded - it
#   logs only when the team's next game is on file.


def daily_1201_tags(c, sports):
    """12/1 daily studies: the built second-night weight's own record + two hockey LEADS (the altitude hangover, the
    last game before time off) - sports.mark_sched's stamps; the leads are never read by the board."""
    try:
        if sports.pt_day(c) < DAILY_1201_FROM:
            return []
        t = []
        lg, mk, o = c.get("league"), c.get("market", "ml"), c.get("odds") or 0
        if mk != "ml" or not 100 <= o <= 350:
            return []
        if lg == "nba" and c.get("second_night") is True:
            t.append(NBA_SECOND_NIGHT_TAG)
        if lg == "nhl" and c.get("alt_hangover") is True:
            t.append(NHL_ALT_HANGOVER_TAG)
        if lg == "nhl" and c.get("before_break") is True:
            t.append(NHL_BEFORE_BREAK_TAG)
        return t
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


DAILY_1130_FROM = "2026-12-01"   # 11/30 daily studies (results/studies/daily_1130/ S4 / S5 / S6 / S8): logs from the 12/1 games
NCAAB_LOW_NIGHT_TAG = "college hoops dog vs a favorite that lost on its season-low night, 10+ games in (the +2 taken back)"
#   the BUILT correction's own record (sports.NCAAB_LOW_NIGHT_FROM / ncaab_low_night_pts): 129 of 447 where the close
#   expected 158.9 (z -3.0), -24.1% at the close 2018-26, 8 of 8 seasons down. Judge at 60 graded: over +5% = the +2
#   comes back (NCAAB_LOW_NIGHT_FROM None); -15% or worse = the five checks for the full fade.
NCAAB_LOW_NIGHT_WON_TAG = "college hoops dog vs a team that won on its season-low night, 10+ games in (fade) (lead)"
#   the other fifth of the cell (it scored its fewest and still won): -30% on 98 - a LEAD, judge at 30, no weight.
NBA_HIGH_NIGHT_TAG = "NBA dog off its season-high night (fade) (lead)"   # S4: an NBA dog whose last game (inside 4 days,
#   10+ games in) was its most points of the season - 53 of 187 where the close expected 66.1 (z -2.0), -25.1% (train
#   -38.4% / held -13.9%, the open -19.5% on 67, a price-matched placebo 28 of 2,000); the college twin is nothing
#   (-9.0% on 773). A LEAD, judge at 40 graded (under 30% won = the five checks for a -1 on the NBA dog score).
NBA_EAST_BUILDING_TAG = "NBA dog in an East-West game in the East's building (fade) (lead)"   # S6: either dog when an Eastern
#   team hosts a Western one - the home dog 209 of 647 against 232.6 expected (z -2.0; -14.3%, both halves, placebo
#   33), the road dog 240 of 729 against 256.7 (-10.5%); in the West's buildings both dogs are at their price (+2.3% /
#   -0.7%). No reason behind it and two dogs that can't both be the story: a LEAD, judge at 100 graded.
NCAAB_HIGH_VISITOR_TAG = "college hoops spread side, a 4,600 ft+ team visiting a 4,600 ft+ floor (lead)"   # S8: ATS +15.8% on
#   231 (train +19.7%, 4 of 4 / held +12.0%, 4 of 4 full seasons; a random set of road sides as good 7 of 2,000) - the
#   thin air is priced as the home team's edge and this visitor lives in it. A LEAD, judge at 40 graded (56%+ covered
#   = the five checks for a +0.02 in the spread stack).
NBA_EAST = frozenset(("Hawks", "Celtics", "Nets", "Hornets", "Bulls", "Cavaliers", "Pistons", "Pacers", "Heat", "Bucks",
                      "Knicks", "Magic", "76ers", "Raptors", "Wizards"))
NBA_WEST = frozenset(("Mavericks", "Nuggets", "Warriors", "Rockets", "Clippers", "Lakers", "Grizzlies", "Timberwolves",
                      "Pelicans", "Thunder", "Suns", "Trail Blazers", "Kings", "Spurs", "Jazz"))


def daily_1130_tags(c, sports):
    """11/30 daily studies: the built season-low correction's own record + four LEADS (the dog across a team that WON
    on its season-low night, the NBA dog off its season-high night, the NBA dog in an East-West game in the East's
    building, the mountain team visiting a mountain floor) - sports.mark_low_night's stamps; the leads are never read
    by the board."""
    try:
        if sports.pt_day(c) < DAILY_1130_FROM:
            return []
        t = []
        lg, mk, o = c.get("league"), c.get("market", "ml"), c.get("odds") or 0
        if lg == "ncaab" and mk == "ml" and 100 <= o <= 350 and isinstance(c.get("opp_low_night"), dict):
            import sports_low_night
            x = c["opp_low_night"]
            if (x.get("n") or 0) >= sports_low_night.LOW_GAMES:
                t.append(NCAAB_LOW_NIGHT_TAG if x.get("won") is False else NCAAB_LOW_NIGHT_WON_TAG)
        if lg == "nba" and mk == "ml" and 100 <= o <= 350:
            if c.get("high_night") is True:
                t.append(NBA_HIGH_NIGHT_TAG)
            home, away = (c.get("team"), c.get("opp")) if c.get("home") else (c.get("opp"), c.get("team"))
            if home in NBA_EAST and away in NBA_WEST and not c.get("neutral"):
                t.append(NBA_EAST_BUILDING_TAG)
        if lg == "ncaab" and mk == "spread" and c.get("high_visitor") is True:
            t.append(NCAAB_HIGH_VISITOR_TAG)
        return t
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


DAILY_1129_FROM = "2026-11-30"   # 11/29 daily studies (results/studies/daily_1129/ S1 / S2): logs from the 11/30 games
NHL_DAY_GAME_FADE_TAG = "NHL side off a day game yesterday (29-36h) vs a team with a full day off (fade)"   # a LEAD, tracked
#   only: at every price 2018-26 that side won 22 of 65 where the no-vig close expected 30.0 (z -2.05; 9 of 27 against
#   11.9 in 2018-21, 13 of 38 against 18.1 in 2022-26), flat -27.3% - a real back-to-back side there is 788 of 1,891
#   against 848.8 (z -2.9). About 8 a season. Judge at 30 graded: under 40% won = the five checks as "a day game
#   yesterday reads as a back-to-back" in hockey's tired-vs-rested weight; 50%+ = dropped.
NHL_DAY_GAME_DOG_TAG = "NHL dog off a day game yesterday vs a favorite on a back-to-back (not the max play)"   # the 💎 rule's
#   own record (sports.MAX_PLAY_RESTED_FROM): 8-16, -16.9% on 24 at the close 2018-26, 2026-27 0-4. About 3 a season -
#   read with the max play at the Monday review, never by the board.


def daily_1129_tags(c, sports):
    """11/29 daily studies S1 / S2: a hockey moneyline side whose last game started 29-36 hours ago (a day game
    yesterday - the row's hrs_me / hrs_opp, sports_form.hours_since) against a team with a full day off, and the dog in
    that spot against a favorite on a back-to-back (the max play's left-out dog). Two LEADS, never read by the board."""
    try:
        if c.get("league") != "nhl" or c.get("market", "ml") != "ml" or sports.pt_day(c) < DAILY_1129_FROM:
            return []
        import sports_form
        me, th, o = c.get("hrs_me"), c.get("hrs_opp"), c.get("odds") or 0
        if me is None or th is None or not (sports_form.B2B_HOURS < me < sports_form.DAY_GAME_HOURS):
            return []
        t = []
        if th >= sports_form.DAY_GAME_HOURS and -200 <= o <= 350:
            t.append(NHL_DAY_GAME_FADE_TAG)
        if th <= sports_form.B2B_HOURS and 100 <= o <= 350:
            t.append(NHL_DAY_GAME_DOG_TAG)
        return t
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


def daily_1127_tags(c, sports):
    """11/27 daily studies S2: a college hoops SPREAD side on a neutral floor whose team was out-rebounded by 12+ in
    its last game (sports.mark_glass_night's stamps, games from sports.GLASS_NIGHT_FROM), and the side across it -
    two LEADS, never read by the board."""
    try:
        if c.get("league") != "ncaab" or c.get("market") != "spread":
            return []
        if not sports.GLASS_NIGHT_FROM or sports.pt_day(c) < sports.GLASS_NIGHT_FROM:
            return []
        if c.get("glass_beat_up") is True:
            return [NCAAB_GLASS_NIGHT_TAG]
        return [NCAAB_VS_GLASS_NIGHT_TAG] if c.get("vs_glass_beat_up") is True else []
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


NHL_SPECIAL_DOG_TAG = "NHL dog with top-fifth special teams (fade) (lead)"   # 11/26 daily S5: a LEAD (judge at 60), no weight


def daily_1126_tags(c, sports):
    """11/26 daily studies S5: the hockey dog +100..+350 whose team is in the league's top fifth of power-play rate
    plus penalty-kill rate (sports.mark_nhl_puck's special_top stamp, games from sports.NHL_SPECIAL_FROM) - a LEAD,
    tracked only: nothing on the board reads it."""
    try:
        if c.get("market") != "ml" or c.get("league") != "nhl" or not 100 <= (c.get("odds") or 0) <= 350:
            return []
        if not sports.NHL_SPECIAL_FROM or sports.pt_day(c) < sports.NHL_SPECIAL_FROM:
            return []
        return [NHL_SPECIAL_DOG_TAG] if c.get("special_top") is True else []
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


def daily_1125_tags(c, sports):
    """11/25 daily studies S9: the college hoops second-half team (second-half margin minus first-half margin a game,
    the league's top fifth) as a road favorite - sports.mark_halves' stamps; three LEADS (the home side getting points
    across it, the home dog +100..+350 across it, the road team laying points), never read by the board."""
    try:
        if c.get("league") != "ncaab" or sports.pt_day(c) < sports.HALVES_FROM:
            return []
        t = []
        mk, o = c.get("market"), c.get("odds") or 0
        try:
            line = float(c.get("line"))
        except (TypeError, ValueError):
            line = None
        if mk == "spread" and line is not None:
            if c.get("vs_second_half_road") and line > 0:
                t.append(NCAAB_2H_HOME_PTS_TAG)
            if c.get("second_half_road") and line < 0:
                t.append(NCAAB_2H_ROAD_FAV_TAG)
        if mk == "ml" and c.get("vs_second_half_road") and 100 <= o <= 350:
            t.append(NCAAB_2H_HOME_DOG_TAG)
        return t
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


def daily_1122_tags(c, sports):
    """11/22 daily studies S1: the NBA paint weight's judge - the dog +100..+350 the weight lifts / the one it drops,
    from the same flags the board reads (sports.nba_paint_pts), games from sports.NBA_PAINT_FROM."""
    try:
        if c.get("market") != "ml" or c.get("league") != "nba" or not 100 <= (c.get("odds") or 0) <= 350:
            return []
        p = sports.nba_paint_pts(c)
        return [NBA_PAINT_DOG_TAG] if p > 0 else [NBA_VS_PAINT_DOG_TAG] if p < 0 else []
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


def daily_1121_tags(c, sports):
    """11/21 daily studies: the dog that has won less than its closing prices said against a team that has won more
    (S9) - a lead, logged from the 11/22 games, never read by the board."""
    try:
        if not DAILY_1121_FROM or sports.pt_day(c) < DAILY_1121_FROM:
            return []
        if c.get("market") == "ml" and c.get("league") in UNDER_PRICES and 100 <= (c.get("odds") or 0) <= 350 \
                and under_prices_dog(c):
            return [UNDER_PRICES_DOG_TAG]
        return []
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


MAX_1116_FROM = "2026-11-16"   # 11/16 FABLE - THE MAX PLAY HUNT (PROS) (results/studies/max_pro_1116/): from the 11/17 games
MAX_1116_TAG = "hockey dog, rested vs a b2b favorite, dog score 8+ (the 💎 max play's spot)"   # every hockey dog +100..+350
#   on the spot the 💎 MAX PLAY sizes 3u (sports.max_play_leg), posted or not: 34-24 +39.1% on the 2020-23 paid-odds rig
#   at the morning price (3 of 3 seasons - the cut was never chosen there), 50-34 +38.4% with the 2023-26 board rows. The
#   max play's own quit rule (sports.MAX_PLAY_QUIT, 25 graded under 44%) reads the posted picks; this line is the spot.
MAX_1116_UNDER_TAG = "hockey dog, rested vs a b2b favorite, dog score under 8 (the max play's control)"   # the same b2b
#   spot WITHOUT the other angles: 18-31 -6.6% as the Dog on the 2020-23 rig (the boards' b2b dogs under the cap -16% /
#   -12%). If this line wins as much as the 8+ one, the "8+" is not what's doing the work. Judge both at 40.


def max_1116_tags(c, sports):
    """11/16 FABLE - THE MAX PLAY HUNT: the hockey dog on the b2b spot at a dog score of 8+ (the 💎 spot) and under it
    (its control). Tracked only - the board reads sports.max_play_leg, never this."""
    try:
        if c.get("market") != "ml" or c.get("league") != "nhl" or sports.pt_day(c) < MAX_1116_FROM:
            return []
        if not 100 <= (c.get("odds") or 0) <= sports.DAILY_DOG_MAX or not c.get("rested_vs_b2b") or c.get("trap") \
                or sports.fighting(c):
            return []
        return [MAX_1116_TAG if sports.dog_score(c) >= sports.MAX_PLAY_SCORE else MAX_1116_UNDER_TAG]
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


FORENSICS_1116_FROM = "2026-11-16"   # 11/16 FABLE - WHY WE LOSE (results/studies/forensics_1116/fb_lock.py): the football
# (11/16, THE OWNER'S CALL: in football the thin Lock-grade favorite IS the Lock at ½u from the 11/16 games -
#  sports.FB_THIN_LOCK_FROM; the "thin edge" tag below is now that Lock's own forward record, judge at 40.)
FORENSICS_1116_NFL_TAG = "NFL Lock-grade favorite, not thin (the ½u Lock's judge)"   # Lock by its edge, tracked from the
FORENSICS_1116_THIN_TAG = "football Lock-grade favorite, thin edge (the Lock rule turns it away)"   # 11/17 Pacific games.
#   (1) the NFL favorite the board can make the Lock (56%+, the own read agrees, a real play, NOT a thin edge): 6-10
#   -32.1% on the 11/14 football replay board at 1u (train -29.3% / held -44.1%) - ½u and never the ⭐ from the 11/17
#   games (sports.LOCK_NFL_HALF_FROM); this tag is that size's judge at 30: winning 56%+ = the 1u question re-opens.
#   (2) the same favorite in the NFL / college football with a THIN edge (the 10/29 rule: never the Lock - a ½u value
#   play when the play bar clears): 54-24 +20.1% as Locks on the same board (train +12.7% / held +35.7%, 7 of 9
#   seasons) - a LEAD for the owner's 10/28 thin-Lock rule in football, his call; judge at 40.
FORENSICS_1116_NBA_TAG = "NBA favorite -150..-130 (the lean band's lead)"   # (3) lean_cells / nba_lean_band: the board's
#   NBA moneyline favorite leans at -150..-130 went 170-157 -10.7% on today's dials 2023-26 (train -7.6% / held -16.3%)
#   against +5.0% at -129..-101, and EVERY NBA favorite in the band at ESPN's close 2018-26 is -6.6% on 1,227 (1 of 9
#   seasons up) - the band college football (10/10) and hockey (10/28) leans already skip. THIS season runs the other
#   way (+8% on the pool, the live NBA favorite leans 10-6), so it fails the current-season check: a LEAD, not a rule;
#   every NBA favorite in the band is logged, judge at 100.


def forensics_1116_tags(c, sports):
    """11/16 FABLE - WHY WE LOSE: the football Lock-grade favorite, thin and not thin; the NBA favorite in the lean band
    (tracked only)."""
    try:
        if c.get("market") == "ml" and c.get("league") == "nba" and sports.pt_day(c) >= FORENSICS_1116_FROM \
                and -150 <= (c.get("odds") or 0) <= -130:
            return [FORENSICS_1116_NBA_TAG]
        if c.get("market") != "ml" or c.get("league") not in ("nfl", "ncaaf") or sports.pt_day(c) < FORENSICS_1116_FROM:
            return []
        o = c.get("odds") or 0
        if not sports.MAX_FAV <= o < 0 or sports.S6_LOCK_SKIP[0] <= o <= sports.S6_LOCK_SKIP[1]:
            return []
        if c.get("trap") or not c.get("reasons") or not sports.lock_ok(c) or not sports.own_agrees(c) or not sports.good(dict(c)):
            return []
        if sports.thin_edge(c):
            return [f"{FORENSICS_1116_THIN_TAG} - {c['league']}"]
        return [FORENSICS_1116_NFL_TAG] if c["league"] == "nfl" else []
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


SIZING_1115_FROM = "2026-11-16"   # 11/15 FABLE - SIZING + BEST PICKS (results/studies/sizing_1115/): the funnel's two
#   kept-off cells that were up in both halves on both replay boards log from the 11/16 Pacific game day. LEADS ONLY -
#   never read by the board:
SIZING_1115_FAV_TAG = "small fav, own read under the price, weighed read over it (lead)"   # + " - <sport>": a -150..-101
#   favorite the own-read rule (the owner, 10/18) keeps off while the weighed read beats the price - 76-43 +11.0% on the
#   10/30 rows (train +11.2% / held +10.3%), 51-26 +14.8% on today's code (+13.8% / +17.2%), a random draw of the
#   own-read-under favorites as good 39 / 28 of 2,000; the weights were fit on those seasons. Judge at 60 a sport.
SIZING_1115_NHL_NEXT_TAG = "hockey dog, named reason, thin, score 4-6 (the next hockey dog - lead)"   # the floor's kind of
#   dog one notch under the Dog gate: +24.3% on 83 / +59.0% on 66 kept off on the 2023-26 boards, but the floor's own
#   posted ones flat (18-24 / 27-34) and 65-93 -1.0% on the 2020-23 seasons no weight saw (-7.2% under the gate) - the
#   forward record settles it. Judge at 60.


NCAAB_MAX_PLAY_TAG = "💎 college hoops max play (a 56%+ favorite, the weighed read over the price)"   # 11/16 FABLE - THE MAX
#   PLAY HUNT (COLLEGE) (results/studies/maxcol_1116/): every side sports.ncaab_max_play_ok passes, posted or not (a night's
#   2nd one, a game we're already on) - the replay 100-39 +23.4% on 139 (train +20.9% / held +27.1%, 7 of 8 seasons).
#   The play's own judge is sports.ncaab_max_play_quit (25 graded, under 60% won = off); this line is the whole pool's record.
NCAAB_MAX_PLAY_NEXT_TAG = "college hoops small fav under 56%, the weighed read over the price (the max play's next band - lead)"
#   the same test without the Lock's 56% bar: 37-20 +16.5% on 57 in the replay (train +26.2% on 37 / held 11-9, -1.3%;
#   the two replays agree on it, 2023-25: 53-24 / 52-24 with the 56%+ ones in) - tracked only. Judge at 40: +5% or
#   better = the max play's bar could come down to "the weighed read over the price".


def ncaab_max_play_tags(c, sports):
    """💎 11/16 MAX PLAY: the play's whole pool and its next band (tracked only; the board posts the best one a night)."""
    try:
        if c.get("market") != "ml" or c.get("league") != "ncaab" or sports.pt_day(c) < sports.NCAAB_MAX_PLAY_FROM:
            return []
        if sports.ncaab_max_play_ok(c):
            return [NCAAB_MAX_PLAY_TAG]
        o = c.get("odds") or 0
        dec = c.get("dec") or sports._dec(o)
        if -150 <= o <= -101 and c.get("w_p") is not None and c["w_p"] * dec > 1 and (c.get("p") or 0) < sports.LOCK_P \
                and not c.get("trap") and not sports.fighting(c) and not sports.nba_week_one(c):
            return [NCAAB_MAX_PLAY_NEXT_TAG]
        return []
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


def sizing_1115_tags(c, sports):
    """11/15 SIZING + BEST PICKS: the funnel's two moneyline LEADS (tracked only, from SIZING_1115_FROM)."""
    try:
        if c.get("market") != "ml" or sports.pt_day(c) < SIZING_1115_FROM:
            return []
        o, lg, t = c.get("odds") or 0, c.get("league"), []
        dec = c.get("dec") or sports._dec(o)
        if -150 <= o <= -101 and c.get("w_p") is not None and c.get("edge_own") is not None \
                and c["edge_own"] <= 0 and c["w_p"] * dec > 1:
            t.append(f"{SIZING_1115_FAV_TAG} - {lg}")
        if lg == "nhl" and 100 <= o <= 350 and c.get("reasons") and not c.get("trap") and not sports.fighting(c) \
                and sports.thin_edge(c) and 4.0 <= sports.dog_score(c) < sports.NHL_DOG_GATE:
            t.append(SIZING_1115_NHL_NEXT_TAG)
        return t
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


EARLY_LINE_FROM = "2026-11-12"   # 11/11 early-line studies: the three lead tags log from the 11/12 Pacific game day
EARLY_LINE_DOG = (100, 350)      # the early spots' own dog band
EARLY_LINE_BLOWOUT = 17          # sports_early.BLOWOUT: won its last game by 17+
EARLY_LINE_LEFT = 0.02           # the money ran 2+ points away since the first fair number (drift, + = it left)
EARLY_LINE_NHL_FAV = (-150, -101)


def early_line_tags(c):
    """11/11 FABLE early-line studies - LEADS, tracked only (the board never reads them):
    (1) "football dog off a 17+ win (the blowout chase)": the blowout early spot and the board's +2 'off a 17+ win'
        weight were found on 2020-25 as one block. Split: the college dog off a 17+ win is +21.6% at the first fair
        number in 2020-22 and -3.2% on 298 in 2023-26 (-6.2% at the close; NFL +25.2% -> -5.4% on 92); under the live
        bar 2022..2026 by season -7% / +12% / -14% / -1% / -42%. The money DOES come to it (+1.0 points by the close, 7
        of 7 seasons; +2.8 this season, 68% of the time) - that's the public chasing last week's score, not a winner:
        this season's 25 on our tape went 5-20. Its record at the game-day price says if the weight / the spot stays.
    (2) "football dog, the money left it 2+ since the first fair number (fade)": the paid history's second early look
        -11.0% on 290 (train -13.0%, held -9.2%, 6 of 7 seasons down) vs -1.5% for the dogs inside a point; a random
        290 did as badly 314 of 2,000 times - a lead (the board's dog score already takes 4 off for it, NFL / college).
    (3) "NHL road favorite -101..-150": the one early-line fact in hockey - the day-before number on it shortens 1.1
        points by game morning (t +9.8 on 466, 2021-23 paid history: train +0.97, held +2.34; our tape this season the
        same way), and the day-before price paid +6.1% (z 1.5) vs +4.2% at the morning number. Logged at the board's
        price: if it holds, the hockey road favorite is the one side worth posting the night before (the owner's call)."""
    if c.get("market") != "ml":
        return []
    lg, o, out = c.get("league"), c.get("odds") or 0, []
    if lg in ("nfl", "ncaaf") and EARLY_LINE_DOG[0] <= o <= EARLY_LINE_DOG[1]:
        if ((c.get("dog_more") or {}).get("last_margin") or 0) >= EARLY_LINE_BLOWOUT:
            out.append("football dog off a 17+ win (the blowout chase)")
        if (c.get("drift") or 0) >= EARLY_LINE_LEFT:
            out.append("football dog, the money left it 2+ since the first fair number (fade)")
    if lg == "nhl" and EARLY_LINE_NHL_FAV[0] <= o <= EARLY_LINE_NHL_FAV[1] and c.get("side") == "away" \
            and not c.get("neutral"):
        out.append("NHL road favorite -101..-150")
    return out


FLIP_FROM = "2026-11-12"   # 11/11 daily study 9: the line-flip lead tags log from the 11/12 Pacific game day


def football_flip(c):
    """11/11 daily study 9 (a LEAD, tracked only): a football moneyline side that crossed pick'em between the first FAIR
    number of the week (sports.fair_open - the first price after both teams' last games) and now. "fav" = a -101..-150
    favorite now that was the dog (under 50% no-vig) at the first fair number; "dog" = a +100..+150 dog now that was the
    favorite there. None otherwise - and None with no first fair number (sports.py stores drift 0.0 then: no flip read)."""
    if c.get("league") not in ("nfl", "ncaaf") or c.get("market") != "ml":
        return None
    pm, dr, o = c.get("p_market"), c.get("drift"), c.get("odds") or 0
    if pm is None or not dr:
        return None
    p0 = pm + dr                                             # drift = the side's first-fair no-vig minus now
    if -150 <= o <= -101 and p0 < 0.5:
        return "fav"
    if 100 <= o <= 150 and p0 > 0.5:
        return "dog"
    return None


NBA_WEST = {"Lakers", "Clippers", "Warriors", "Kings", "Suns", "Trail Blazers", "Jazz", "Nuggets", "Thunder",
            "Timberwolves", "Mavericks", "Rockets", "Spurs", "Grizzlies", "Pelicans"}


def nba_early_west(c):
    """A West team on the road in the East with a tip before 5 PM ET (the 10/26 body-clock study)."""
    from datetime import datetime, timezone
    from zoneinfo import ZoneInfo
    try:
        et = datetime.strptime(c["start"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc).astimezone(ZoneInfo("America/New_York"))
    except (KeyError, TypeError, ValueError):
        return False
    return et.hour < 17 and c.get("team") in NBA_WEST and c.get("opp") not in NBA_WEST and bool(c.get("opp"))


def shootout_win(mo):
    """Won its last game with both teams scoring 30+ (dog_more's last_pts / last_margin - the 10/26 study)."""
    pts, mar = (mo or {}).get("last_pts"), (mo or {}).get("last_margin")
    return pts is not None and mar is not None and mar > 0 and pts >= 30 and pts - mar >= 30


UNLUCKY_FAV = -0.15      # (the 10/27 study's cutoff: this season's win % minus its points expectation, 4+ games)
PYTH_EXP = 2.37         # the football Pythagorean exponent
_GAMES = {}             # league -> the games file (loaded once per run)


def _season_before(c):
    """(team id, [this season's earlier final regular-season games, oldest first]) for the candidate's side - from the
    games file, results only (nothing about today's game)."""
    lg, gid = c.get("league"), c.get("game_id")
    if lg not in _GAMES:
        try:
            _GAMES[lg] = sd.load_games(lg)
        except Exception:                                    # noqa: BLE001
            _GAMES[lg] = {}
    G = _GAMES[lg]
    g = G.get(gid) or {}
    team, start = g.get(c.get("side") or ""), g.get("start") or c.get("start") or ""
    if not team or len(start) < 7:
        return None, []
    y, m = int(start[:4]), int(start[5:7])
    cut = 7 if lg in ("nfl", "ncaaf") else 9
    since = f"{y if m >= cut else y - 1}-{cut:02d}-01"
    rows = [x for x in G.values() if x.get("status") == "final" and str(x.get("stype") or "2") == "2"
            and since <= (x.get("start") or "") < start and team in (x.get("home"), x.get("away"))
            and x.get("home_score") not in ("", None) and x.get("away_score") not in ("", None)]
    return team, sorted(rows, key=lambda x: x["start"])


def pyth_luck(c):
    """This season's win % minus its points-for / points-against expectation (football, 4+ games) - None otherwise."""
    team, rows = _season_before(c)
    if len(rows) < 4:
        return None
    w = l = pf = pa = 0
    for x in rows:
        me, op = ("home", "away") if x["home"] == team else ("away", "home")
        a, b = float(x[me + "_score"]), float(x[op + "_score"])
        pf += a
        pa += b
        w += a > b
        l += a < b
    if pf + pa <= 0 or w + l == 0:
        return None
    return w / (w + l) - pf ** PYTH_EXP / (pf ** PYTH_EXP + pa ** PYTH_EXP)


def beat_good_last(c):
    """10/28 college weeknight dog studies - a LEAD, tracked only: the dog WON its last game this season (3+ games
    in) and that opponent carried a WINNING record (3+ games) into it - the owner's New Mexico St story ("they just
    smacked Western Kentucky, a good team"). It ran the WRONG way: -26.7% on 147 train (0 of 4 seasons up, z -1.7),
    -11.5% on 60 (2024), -11.1% on 52 (2025), 5-5 in 2026 - the market pays up for the dog that just beat somebody
    good (the built hangover fade's cousin). From the games file, results before kickoff only."""
    team, rows = _season_before(c)
    if len(rows) < 3:
        return False
    x = rows[-1]
    me, op = ("home", "away") if x["home"] == team else ("away", "home")
    try:
        if not float(x[me + "_score"]) > float(x[op + "_score"]):
            return False
    except (TypeError, ValueError):
        return False
    opp = x[op]
    G = _GAMES.get(c.get("league")) or {}
    yr, mo = int(x["start"][:4]), int(x["start"][5:7])
    since = f"{yr if mo >= 7 else yr - 1}-07-01"                 # that opponent's games THIS season, before that game
    w = n = 0
    for y in G.values():
        if y.get("status") != "final" or str(y.get("stype") or "2") != "2" or not (since <= (y.get("start") or "") < x["start"]) \
                or opp not in (y.get("home"), y.get("away")) or y.get("home_score") in ("", None) or y.get("away_score") in ("", None):
            continue
        a, b = ("home", "away") if y["home"] == opp else ("away", "home")
        try:
            w += float(y[a + "_score"]) > float(y[b + "_score"])
        except (TypeError, ValueError):
            continue
        n += 1
    return n >= 3 and w / n > 0.5


H1_SHARE_BIG = 0.60     # the 10/29 study's cut: the dog's 1st-half spread at 60%+ of its full-game spread


def ncaab_newlook_dog(c):
    """11/3 DEEP study 5 (a LEAD, tracked only): a college hoops side in its games 6-10 whose transfer strength
    (sports_ncaab_roster.tin_m - last season's points by its D1 transfers x their old teams' margins) is 0.03+."""
    if c.get("league") != "ncaab":
        return False
    n = c.get("games_in")
    if n is None:
        n = c.get("season_games")
    if n is None or not 6 <= n + 1 <= 10:
        return False
    g = _game(c)
    team = g.get(c.get("side") or "")
    if not team or len(str(g.get("start") or "")) < 10:
        return False
    try:
        import sports_ncaab_roster as nr
        v = nr.tin_m(_GAMES.get("ncaab") or {}, team, g["start"])
    except Exception:                                        # noqa: BLE001
        return False
    return v is not None and v >= nr.TIN_M_CUT


def _game(c):
    lg = c.get("league")
    if lg not in _GAMES:
        try:
            _GAMES[lg] = sd.load_games(lg)
        except Exception:                                    # noqa: BLE001
            _GAMES[lg] = {}
    return _GAMES[lg].get(c.get("game_id")) or {}


def h1_share(c):
    """The book's 1st-half spread as a share of the full-game spread, for THIS side, from tonight's game row - only when
    the side gets 2.5+ points for the game and the 1st-half line is up (None otherwise). 10/29 daily study."""
    g = _game(c)
    try:
        sp, h1 = float(g["spread_home"]), float(g["h1_spread_home"])
    except (KeyError, TypeError, ValueError):
        return None
    if c.get("side") == "away":
        sp, h1 = -sp, -h1
    elif c.get("side") != "home":
        return None
    return h1 / sp if sp >= 2.5 else None


def dog_run(c, k=4):
    """A dog (closing moneyline +100 or longer) in EACH of its last k games this season - the 10/29 NFL study. A game
    with no closing moneyline breaks the run (False)."""
    team, rows = _last_rows(c, k)
    if not rows:
        return False
    for x in rows:
        me = "home" if x["home"] == team else "away"
        try:
            if float(x["ml_" + me]) < 100:
                return False
        except (KeyError, TypeError, ValueError):
            return False
    return True


GAP_WATCH = (0.15, 0.20)   # 10/30 college unit-play studies (results/studies/ncaaf_units_1030/): the rating-backed 🔍
GAP_LONG = 251             # gap dog split by band for its 50-play judge - gap 15-20 red in train AND every held-out
#                            season (22-36 -7.1% / -23.7% / -3.8% / -21.0%), gap 20+ +11.0% train / -5.3% / +23.1% /
#                            -29.7%; the +251..+350 one 10-34 -12.6% (train -29.4%, then 2-4 / 3-4 / 0-4). LEADS only
#                            (126 cells looked at, none passed the five checks) - never a weight, GAP_MIN stays 0.15.


def gap_band(c):
    """The tracker tags for a rating-backed college gap dog (raw own read 15+ over the no-vig market, Elo for the dog).
    College hoops (11/4 DOG EXPERT): the efficiency read 15+ over, the ratings backing the dog, no study fade, both
    teams 4+ games - the 🔍 play's own bands for its 50-play judge."""
    if c.get("league") == "ncaab":
        if not 100 <= (c.get("odds") or 0) <= 350 or c.get("eff_p") is None or c.get("p_market") is None:
            return []
        if c["eff_p"] <= 0.5 or min(c.get("games_in") or 0, c.get("opp_games_in") or 0) < 4:
            return []
        gap = c["eff_p"] - c["p_market"]
        if gap < GAP_WATCH[0]:
            return []
        try:
            import sports
            if round(sports.dog_spots(c), 2) < 0:
                return []
        except Exception:                                    # noqa: BLE001
            return []
        return ["college hoops gap dog 15-20" if gap < GAP_WATCH[1] else "college hoops gap dog 20+"]
    if c.get("league") != "ncaaf" or c.get("raw_own") is None or c.get("p_market") is None:
        return []
    if not 100 <= (c.get("odds") or 0) <= 350 or (c.get("elo_edge") or 0) <= 0:
        return []
    gap = c["raw_own"] - c["p_market"]
    if gap < GAP_WATCH[0]:
        return []
    t = ["college gap dog 15-20 (watch)" if gap < GAP_WATCH[1] else "college gap dog 20+"]
    if c["odds"] >= GAP_LONG:
        t.append("college gap dog +251..+350 (fade)")
    return t


WEEKNIGHTS = ("Tue", "Wed", "Thu", "Fri")


def weeknight(c):
    """A Tue/Wed/Thu/Fri kickoff, Eastern time (the MACtion / CUSA / Sun Belt weeknight slate) - from the start time."""
    try:
        from datetime import datetime, timedelta
        t = datetime.fromisoformat(str(c.get("start") or "").replace("Z", "+00:00")) - timedelta(hours=5)
        return t.strftime("%a") in WEEKNIGHTS
    except (TypeError, ValueError):
        return False


def halftime_comeback(c, down=10):
    """Won its last game (this season, 3+ games in) after trailing by `down`+ at the half (the line score's first two
    quarters) - the 10/27 NBA study."""
    team, rows = _season_before(c)
    if len(rows) < 3:
        return False
    x = rows[-1]
    me, op = ("home", "away") if x["home"] == team else ("away", "home")
    try:
        a = [int(float(v)) for v in str(x.get("ls_" + me) or "").split(",")][:2]
        b = [int(float(v)) for v in str(x.get("ls_" + op) or "").split(",")][:2]
        won = float(x[me + "_score"]) > float(x[op + "_score"])
    except (ValueError, TypeError):
        return False
    return len(a) == 2 and len(b) == 2 and won and sum(a) - sum(b) <= -down


def _month(c):
    """The game's month in the US evening clock ('01'..'12'), '' when the start is missing."""
    try:
        from datetime import datetime, timedelta
        return (datetime.fromisoformat(str(c.get("start") or "").replace("Z", "+00:00")) - timedelta(hours=5)).strftime("%m")
    except ValueError:
        return ""


def _night(start):
    """A US 'night' index for a start time (UTC - 5h, whole days) - the study's day count."""
    from datetime import datetime
    t = datetime.fromisoformat(str(start).replace("Z", "+00:00"))
    return int((t.timestamp() - 5 * 3600) // 86400)


def nhl_four_in_six(c):
    """Tonight is this team's 4th game in 6 nights and NOT the 2nd night of a back-to-back (the b2b has its own weight) -
    the 10/30 hockey schedule-density study. Finals this season only."""
    team, rows = _season_before(c)
    if not team or not rows:
        return False
    try:
        now = _night(c.get("start") or _game(c).get("start"))
        prev = [now - _night(x["start"]) for x in rows]
    except (TypeError, ValueError):
        return False
    return 1 + sum(1 for d in prev if 1 <= d <= 5) >= 4 and 1 not in prev


def hoops_early_away(c):
    """A college hoops side away from home (road or neutral site) in its first 3 games this season - 10/30 study 10."""
    team, rows = _season_before(c)
    if not team:
        return False
    g = _game(c)
    home_court = c.get("side") == "home" and str(g.get("neutral")) != "1"
    return not home_court and len(rows) <= 2


def _last_rows(c, k):
    """(team, the last k games this season) or (None, []) when there are fewer than k."""
    team, rows = _season_before(c)
    return (team, rows[-k:]) if len(rows) >= k else (None, [])


def slow_starts(c, k=3):
    """Outscored in the 1st quarter (NBA) / 1st period (NHL) - the line score's first number - in EACH of its last k
    games this season (the 10/28 study). A game with no line score = not counted as slow (False)."""
    team, rows = _last_rows(c, k)
    if not rows:
        return False
    for x in rows:
        me, op = ("home", "away") if x["home"] == team else ("away", "home")
        try:
            a = int(float(str(x.get("ls_" + me) or "").split(",")[0]))
            b = int(float(str(x.get("ls_" + op) or "").split(",")[0]))
        except (ValueError, TypeError):
            return False
        if a >= b:
            return False
    return True


NFL_LOCK_MIN_FAV, NFL_LOCK_MAX_FAV = -150, -101   # 10/30 NFL unit-play studies (tracker LEADS, never weights): the Lock band
NFL_LOCK_COLD_MONTHS = (9, 12, 1, 2)              # the months the NFL Lock-grade small favorite lost (Sep -30.5%, Dec+ -33.9%)
NFL_ACROSS_DOG_MAX = 150                          # the dog across a -101..-150 favorite sits at +100..+150


def nfl_month(c):
    """The month of the candidate's kickoff (UTC) - None without a start."""
    try:
        return int(str(c.get("start") or "")[5:7])
    except ValueError:
        return None


def _own_read(c):
    """The engine's own win read on this side (edge_own is value per $1: own x dec - 1), or None."""
    if c.get("edge_own") is None or not c.get("dec"):
        return None
    return (c["edge_own"] + 1) / c["dec"]


def lock_grade(c):
    """The board's Lock test on a favorite: the blended win % 56%+ (sports.LOCK_P) and the own read at or over the no-vig
    price (sports.own_agrees) - from the candidate's fields, no line move."""
    own = _own_read(c)
    return (c.get("p") or 0) >= 0.56 and own is not None and c.get("p_market") is not None and own >= c["p_market"]


def across_engine_lock(c):
    """An NFL dog +100..+150 whose favorite the engine calls Lock grade: the favorite's blend 56%+ (so this side's under
    44%) and this side's own read UNDER the no-vig market (the favorite's own read over it)."""
    own = _own_read(c)
    return (c.get("league") == "nfl" and 100 <= c.get("odds", 0) <= NFL_ACROSS_DOG_MAX and (c.get("p") or 1) <= 0.44
            and own is not None and c.get("p_market") is not None and own < c["p_market"])


def shredded_loss(c, cut=40):
    """LOST its last game this season while allowing `cut`+ points (the 10/28 college study)."""
    team, rows = _last_rows(c, 1)
    if not rows:
        return False
    x = rows[-1]
    me, op = ("home", "away") if x["home"] == team else ("away", "home")
    try:
        a, b = float(x[me + "_score"]), float(x[op + "_score"])
    except (TypeError, ValueError):
        return False
    return a < b and b >= cut


BOWL_WINDOW = ("10-20", "11-30")   # the 10/31 bowl-chase study's late-season window (month-day, the start's date)


def bowl_need1(c):
    """10/31 daily study 3 (a LEAD, tracked only): a college team sitting on exactly 5 wins - one short of bowl
    eligibility - late in the season, both teams FBS. Wins = every finished game this season on file (FCS wins count
    toward 6, as they do for eligibility)."""
    if c.get("league") != "ncaaf" or c.get("fbs_game") is not True:
        return False
    start = str(c.get("start") or _game(c).get("start") or "")
    if len(start) < 10 or not (BOWL_WINDOW[0] <= start[5:10] <= BOWL_WINDOW[1]):
        return False
    team, rows = _season_before(c)
    if not team or not rows:
        return False
    w = 0
    for x in rows:
        me, op = ("home", "away") if x["home"] == team else ("away", "home")
        try:
            w += float(x[me + "_score"]) > float(x[op + "_score"])
        except (TypeError, ValueError):
            return False
    return w == 5


HOOPS_RUST_DAYS, HOOPS_RHYTHM_DAYS = 7, 4   # the 10/31 layoff study's cuts


def hoops_rust(c):
    """10/31 daily study 10 (college hoops prep; a LEAD, tracked only): this side's last game was 7+ nights ago and
    the opponent played within the last 4 nights - both teams 3+ games into the season."""
    if c.get("league") != "ncaab":
        return False
    team, rows = _season_before(c)
    other = "away" if c.get("side") == "home" else "home"
    oteam, orows = _season_before(dict(c, side=other))
    if not team or not oteam or len(rows) < 3 or len(orows) < 3:
        return False
    try:
        now = _night(c.get("start") or _game(c).get("start"))
        gap, ogap = now - _night(rows[-1]["start"]), now - _night(orows[-1]["start"])
    except (TypeError, ValueError):
        return False
    return gap >= HOOPS_RUST_DAYS and ogap <= HOOPS_RHYTHM_DAYS


MKT_BACKED_LEAGUES = ("nhl",)       # 11/2 NBA odds-history study 2 (results/studies/nba_odds_1102/s2): the market-BACKED mirror
#   lead is CUT for the NBA - on 2020-22 (the paid odds history, morning -> close moves) NBA dogs the market backed 8+ in
#   their last 3 went 108-207 -10.5% at the close (0 of 3 seasons up; 2023-25 had +5.1%) - noise. NHL keeps tracking it
#   (the tag's name stays the same so its record carries on).


HOOPS_BLOWOUT_LOSS = 15             # the 11/1 study's cut: lost yesterday by 15+
HOOPS_BLOWOUT_ODDS = (-400, 350)    # the moneyline range the study graded
HOOPS_BLOWOUT_MONTHS = ("11", "12")  # the study's window: the November / December tournament back-to-backs


def hoops_blowout_b2b(c):
    """11/1 daily study 9 (college hoops prep; a LEAD, tracked only): this side played LAST NIGHT (the night before
    tonight's game - the early-season tournament back-to-back) and lost that game by 15+. Finals this season only."""
    if c.get("league") != "ncaab":
        return False
    start = str(c.get("start") or _game(c).get("start") or "")
    if start[5:7] not in HOOPS_BLOWOUT_MONTHS:
        return False
    team, rows = _season_before(c)
    if not team or not rows:
        return False
    x = rows[-1]
    try:
        if _night(c.get("start") or _game(c).get("start")) - _night(x["start"]) != 1:
            return False
        me, op = ("home", "away") if x["home"] == team else ("away", "home")
        return float(x[op + "_score"]) - float(x[me + "_score"]) >= HOOPS_BLOWOUT_LOSS
    except (TypeError, ValueError, KeyError):
        return False


def _key(day, gid, side, market):
    """One tracker row per game side per day - a spread side keeps its own row next to the moneyline one."""
    return (day, gid, side) + (("spread",) if market == "spread" else ())


def spread_tags(c, sports):
    """The spread leads (graded against the line): 11/2 daily study 1 - the NBA early-season spread favorite, BUILT as a
    -0.03 rank weight (sports.early_spread_w); its live cover record here (judge at 50: covering 52%+ = it comes off)."""
    t = []
    if sports.nba_early_spread_fav(c):
        t.append("NBA spread fav 3.5-12.5, games 1-20 (fade)")
    # 11/3 FABLE - COLLEGE HOOPS KNOWLEDGE (A): the Feb-Mar roster weights' cover records (sports.ncaab_roster_spread_w)
    # and the first-year coach's late-season spread side (a LEAD: ATS -8.4% on 3,509 from game 21, 1 of 5 / 0 of 3 up)
    if c.get("league") == "ncaab" and _month(c) in sports.NCAAB_ROSTER_MONTHS:
        w = sports.ncaab_roster_spread_w(c)
        if w < 0:
            t.append("college hoops transfer-heavy spread side, Feb-Mar (fade)")
        elif w > 0:
            t.append("college hoops freshman-heavy side vs an experienced team, Feb-Mar")
    if c.get("league") == "ncaab" and c.get("ncaab_new_coach") and (c.get("games_in") or 0) >= 21:
        t.append("college hoops spread side, first-year coach, games 21+ (fade)")
    if c.get("league") == "ncaab" and c.get("top_out"):
        t.append("college hoops spread side, top scorer missed its last game (fade)")   # 11/3 DEEP (BUILT as a -0.03
        #   rank weight, sports.ncaab_top_out_spread_w): ATS -10.8% on 1,521 vs -4.4% (0 of 4 seasons at the base)
    # 11/3 FABLE - COLLEGE HOOPS SECOND OPINION (BUILT as rank weights, sports.ncaab_fable_spread_w): the live cover
    # records of the three spread weights (judge at 50 each: the faded side covering 52%+ = its weight comes off), plus
    # one tracker-only LEAD (the public name on Saturday - a hand-picked list, never a weight)
    if c.get("league") == "ncaab" and c.get("ranked_road"):
        t.append("college hoops top-25 team on the road, Nov-Dec (fade)")   # ATS -19.4% on 329 (7 of 8 seasons down)
    if c.get("league") == "ncaab" and c.get("vs_ranked_road"):
        t.append("college hoops home side vs a top-25 road team, Nov-Dec")   # ATS +10.3% on 329 (3 of 5 / 2 of 3)
    if c.get("league") == "ncaab" and (c.get("ats_gap") or 0) >= sports.NCAAB_ATS_GAP:
        t.append("college hoops hot-ATS side, gap 3+ (fade)")   # ATS -7.4% on 7,258 (0 of 5 / 0 of 3 up, z -6.6)
    if c.get("league") == "ncaab" and c.get("reb_gap") is not None and c["reb_gap"] <= -sports.NCAAB_REB_GAP:
        t.append("college hoops spread side out-rebounded by 6+ a game (fade)")   # the favorite ATS -10.8% on 1,009 (5 of 5)
    # 11/11 FABLE (results/studies/fable_1111/b5): the college hoops SPREAD STACK - the built ATS fades added up, this
    # side's plus the ones on the side across (sports.ncaab_spread_stack): +0.05 or more ATS +7.3% on 1,282 (held out
    # 2023-25 +11.0%, 3 of 3 up), +0.06 or more +17.7% on 227 - the live cover record the owner judges a college hoops
    # spread play on (judge at 100: under 52.4% covered = no spread play); the across half alone is BUILT as a rank weight
    if sports.ncaab_stack_side(c):
        t.append("college hoops spread side, study stack +0.05+")
    if sports.ncaab_stack_side(c, sports.NCAAB_STACK_BIG):
        t.append("college hoops spread side, study stack +0.06+")
    if sports.ncaab_stack_play_ok(c):                        # 11/11 WIRED (the owner's OK): every side the ½u spread play
        t.append("🏀 college hoops spread stack")            # could post (the stack +0.05+, the juice beaten, from 11/12) -
        #   the play's own tracker line; its posted record is sports.ncaab_stack_play_record (judge at 100, off under 52.4%)
    if c.get("league") == "ncaab" and sum(sports._ncaab_across(c)) > 0:
        t.append("college hoops spread side across a 3P-lucky team / a top scorer out")
    if c.get("league") == "ncaab" and public_saturday(c):
        t.append("college hoops public name on a Saturday (fade)")   # ATS -7.6% on 2,046 (0 of 5 / 0 of 3; at home
        #   -9.6%), the side across +0.2% - a hand-picked list of 30 names, a LEAD only (never a weight)
    if hoops_rested_vs_two(c):
        t.append("college hoops spread side on 4-5 nights rest vs a team on 2 (fade)")   # 11/3 college hoops (B) study 1
        #   (s6_followups.py c): home / road games, the side rested 4-5 nights vs a team that played 2 nights ago (the
        #   Thursday-Saturday team) ATS -14.5% on 717 (train -13.5%, 0 of 5 up; held out -16.6%, 0 of 3) - but the dose is
        #   ragged (rested 3 -7.7%, 6+ -3.8%), the moneyline doesn't carry it (the rested favorite -9.6% then +3.0% held
        #   out) and there are no spread opens for a 2nd check: a LEAD, tracked only, never a weight
    # 11/3 DAILY STUDIES (results/studies/daily_1103/): one spread WEIGHT's live record + two spread LEADS (tracked only)
    if c.get("league") == "nba" and c.get("lost_man"):
        t.append("NBA spread side that lost a 20+ minute man in its last 10 games (fade)")   # s7 - BUILT as a -0.03
        #   rank weight (sports.nba_lost_man_spread_w): ATS -12.3% on 556 (games 1-3) / -11.4% on 721 (4-10) vs -4.4%
    if c.get("yard_lucky") and c.get("league") in ("ncaaf", "nfl"):   # 11/10 daily studies 4 / 8: college BUILT as a
        t.append("college football spread side, scoreboard 6+ a game over its yards (fade)" if c["league"] == "ncaaf"
                 else "NFL spread side, scoreboard 4+ a game over its yards (fade)")   # -0.02 rank weight (ATS -8.6% on
        #   1,192, z -3.1; the NFL +7 -16.7% on 167 - a LEAD); judge at 50: the flagged side covering 52%+ = it comes off
    if nfl_first_cold(c):
        t.append("NFL side in its first sub-40F game vs a team that already had one (fade)")   # s3: ATS -36.4% on 69
        #   (train -36.3% on 48, 1 of 5 up; held out 0-5 / -36.6% on 9 / +8.4% on 7), the side across +27.3% (4 of 5 train
        #   up) - the game file's temperature (a forecast before kickoff), 69 games in ten seasons, ~45 cells: a LEAD only
    if hoops_host_home_from_neutral(c):
        t.append("college hoops host in its first game back from 3+ neutral games (fade)")   # s10: the home team just
        #   back (within 10 days) from 3+ straight neutral-site games (the November / December tournament trip) ATS
        #   -11.2% on 256 (train -20.5%, 0 of 4 up; held out -11.5% / -2.3% / -16.0% / +15.8%), the road side across
        #   +2.2% (train +11.2%, 4 of 4 up) - the dog across isn't up on the moneyline; a LEAD only
    t += cbb10_spread_tags(c, sports)                        # 11/12 FABLE: 10 college hoops studies - the two built
    #   spread-rank weights' cover records + one spread LEAD (results/studies/cbb10_1112)
    t += spreads2_tags(c, sports)                            # 11/11 FABLE spreads part 2: the Wong teaser legs, the
    #   visitor on a 5,900 ft+ floor, the NFL lookahead dog - LEADS (results/studies/spreads2_1111)
    t += deep_spread_tags(c, sports)                         # 11/12 FABLE DEEP PROGRAM: the two built rank weights' cover
    #   records (both sides) + the college football 7-loss LEAD (results/studies/deep_1112)
    t += leans_1113_spread_tags(c, sports)                   # 11/13 FABLE: the college hoops leans - the cut's record + two LEADS
    t += daily_1113_spread_tags(c, sports)                   # 11/13 DAILY: one built weight's record + three spread LEADS
    t += daily_1120_tags(c, sports)                          # 11/20 DAILY: the non-D1 tune-up weight's record + the late-quarter closer (a LEAD)
    t += daily_1124_tags(c, sports)                          # 11/24 DAILY: the deep team on its second day - the built stack weight's two cover records
    t += daily_1125_tags(c, sports)                          # 11/25 DAILY: the second-half road team laying points / the home side getting them (LEADS)
    t += daily_1127_tags(c, sports)                          # 11/27 DAILY: beat up on the glass last game on a neutral floor / the side across (LEADS)
    t += daily_1130_tags(c, sports)                          # 11/30 DAILY: the mountain team visiting a mountain floor (a LEAD)
    if SPREAD_REACH:                                         # 📒 12/14 (the tracker read): the 12/4 / 12/5 / 12/6 SPREAD tags were written
        #   inside daily_120x_tags and those were only ever called from the MONEYLINE path - a spread side never reached
        #   them, so seven spread tags (the BUILT weak-building rank weight's own judge among them) had not logged one
        #   row in nine days. Each function answers a spread side with its spread tags only.
        t += daily_1204_tags(c, sports)                      # 12/4 DAILY: the spread side off a win that didn't cover / a loss that covered (LEADS)
        t += daily_1205_tags(c, sports)                      # 12/5 DAILY: the weak building (the rank weight's judge) + the early league game, the short night
        t += daily_1206_tags(c, sports)                      # 12/6 DAILY: the spread side the card's threes edge would sell (a LEAD)
        t += daily_1214_tags(c, sports)                      # 12/14 DAILY: the spread side across a top scorer who sat a game his team WON (the stack fact's weak half)
        t += daily_1215_tags(c, sports)                      # 12/15 DAILY: the spread side across an NBA back-to-back that opened with a day game (a LEAD)
    t += daily_1217_tags(c, sports)                          # 12/17 DAILY: the spread side across a top scorer's 2nd game back (the stack's judge)
    t += daily_1220_tags(c, sports)                          # 12/20 DAILY: the stack side made of the regression pair alone (a LEAD)
    return t


# ---------------- 11/14 COLLEGE HOOPS PROFIT STUDIES (results/studies/cbb_profit_1114) ----------------
HOME_DOG_CUT_TAG = "college hoops home dog the 11/14 home-dog weight took under the dog read gate (the cut's record)"
#   sports.ncaab_home_dog_short: a home dog without the 15-point efficiency gap reads 1 less - the slot's home dogs at a
#   read of 4-5 ran -7.3% on 91 (train -6.8% / held -10.4%). This line is the cut's own record (judge at 50: the dropped
#   dogs running +5% or better = re-check the cut).


def home_dog_cut(c, sports):
    """A college hoops moneyline dog the 11/14 home-dog weight took under the dog read's gate (it would have cleared
    without it, both teams NCAAB_DOG_READ_GAMES+ games in)."""
    r, parts = c.get("dog_read"), c.get("dog_read_parts") or {}
    return bool(r is not None and parts.get("home") and parts.get("games_ok") and r < sports.NCAAB_DOG_READ_GATE
                and r - parts["home"] >= sports.NCAAB_DOG_READ_GATE - 1e-9)


# ---------------- 11/15 FABLE: 10 STUDIES (NFL / COLLEGE HOOPS / NBA) (results/studies/ten_1115) ----------------
NFL_VS_BYE_TAG = "NFL dog vs a team off its bye (fade)"   # S1: the built -3 weight's forward record (judge at 40: these
#   dogs at +0% or better against their prices = the weight comes off)
DOG_READ_3_4_TAG = "college hoops dog read 3-4 (the slot's next band)"   # S5 - a LEAD, tracked only, never a play: a college
#   hoops dog +100..+350 whose dog read is 3-4 (under the slot's gate of 4), both teams 4+ games: +19.1% on 273 on the
#   11/13 replay rows 2018-26 (train +20.4% on 151 / held +17.4% on 122) and +17% on 334 in the 11/3 dog expert's own
#   build - as good as the slot's 4+ - but the slot-shaped ones (not a trap / fighting, the read clearing the price) held
#   out +0.6% on 36 (2024 -9%, 2025 -20%), the dose is ragged (4-5 +6.1%, under 3-4) and the read's weights were set on
#   these seasons. Judge at 60 live: +5% or better = lower the slot's gate to 3 (the owner's "more dogs" ask)


ROAD_DOG_READ_3_TAG = "college hoops TRUE ROAD dog at a dog read of 3 (the slot takes it at ½u from 11/17)"   # 11/17 FABLE -
#   THE UNDERDOG EDGE (results/studies/dogs_1117/s5_cbb.py): the forward record of sports.NCAAB_ROAD_DOG_GATE_1117 - every
#   true road college hoops dog +100..+350 whose dog read is 3 to under 4, both teams 4+ games (85-82, +21.1% on the
#   2018-26 rows, train +17.9% / held +24.9%, 6 of 8 seasons). Judge at 40: under -5% against its prices = the road gate
#   goes back to 4 (sports.DOGS_1117_FROM / NCAAB_ROAD_DOG_GATE_1117).


def road_dog_read_3(c, sports):
    """A college hoops moneyline dog +100..+350 on a true road floor whose dog read sits at the 11/17 road gate (3) but
    under the slot's gate of 4, both teams NCAAB_DOG_READ_GAMES+ games in, a game on / after sports.DOGS_1117_FROM."""
    r, parts = c.get("dog_read"), c.get("dog_read_parts") or {}
    try:
        road = sports.ncaab_road_dog(c)
    except Exception:                                        # noqa: BLE001
        return False
    return bool(road and r is not None and parts.get("games_ok") and sports.NCAAB_ROAD_DOG_GATE_1117 <= r < sports.NCAAB_DOG_READ_GATE
                and 100 <= (c.get("odds") or 0) <= 350)


DOG_READ_LEFT_OUT_TAG = "college hoops dog read 4+ the slot leaves out (a trap / the own read or the money against it)"
#   11/16, THE OWNER'S CALL: "Yes, add all that" - from the 11/16 games the dog slot TAKES these dogs (sports.NCAAB_DOG_SLOT_OPEN_FROM);
#   the tag keeps logging them as the forward record of that call (judge at 50 with the slot: under -5% = the two rules back on).
#   S5c - THE OWNER'S OPEN CALL (11/15), tracked only: the dog slot takes a read of 4+ only when the side is not a 'trap'
#   (sports_dogs' price-band verdict) and not one the engine is 'fighting' (the own read 3+ points under the price, or
#   the money ran from it since the open) - two rules the 11/3 dog expert's cell (every read-4+ dog, +16.5% on 600) never
#   had. On the 11/13 replay rows 2018-26 the dogs those two rules LEAVE OUT went 103-116, +21.1% on 219 (train +22.8% /
#   held +19.7%, 7 of 8 seasons up, a random 219 dogs did as well 2 of 2,000 times) against +8.9% on 326 for the ones the
#   slot keeps; the slot without the two rules (the best two a night, 1u / 2u at 6+) +100.4u on 574u (+17.5%, 7 of 8
#   seasons) vs +44.3u on 347u today - and in the held-out seasons the two rules block about two of every three
#   read-4+ dogs (44 slot plays in three seasons, 151 without them). Judge at 40 live: +5% or better and the owner's OK
#   = the slot takes them


def dog_read_left_out(c, sports):
    """A college hoops dog at the dog read's gate (both teams 4+ games) that the slot's 'never a trap / fighting' rules
    leave out (the 11/15 S5c lead's row)."""
    try:
        return bool(c.get("trap") or sports.fighting(c))
    except (KeyError, TypeError):
        return False


def dog_read_3_4(c, sports):
    """A college hoops moneyline dog +100..+350 whose dog read sits 3 to under the slot's gate, both teams
    NCAAB_DOG_READ_GAMES+ games in (the 11/15 S5 lead's row)."""
    r, parts = c.get("dog_read"), c.get("dog_read_parts") or {}
    return bool(r is not None and parts.get("games_ok") and 3 <= r < sports.NCAAB_DOG_READ_GATE
                and 100 <= (c.get("odds") or 0) <= 350 and c.get("market", "ml") == "ml")


# ---------------- 11/13 FABLE: SHOULD THE COLLEGE HOOPS LEANS CARRY UNITS (results/studies/leans_1113) ----------------
LEANS_FROM = "2026-11-14"        # the tags log from the 11/14 Pacific game day
LEANS_DIAL_TAG = "college hoops spread side the big-favorite dial alone leans (no studied weight)"   # the lean rule's side
#   on a number with no studied weight: 50.1%, -4.2% on 7,067 in the board replay 2018-26 (1 of 9 seasons up) - a coin, CUT
#   from the leans 11/14 (sports.lean_spread_bare). Judge at 100: covering 53%+ = the cut comes off
LEANS_BIG_DOG_TAG = "college hoops spread dog getting 25+ (fade)"   # every one 2018-26: 349-377, 48.1%, -8.1% on 726 (0 of
#   9 seasons up, train -7.7% / held -8.4%, z -2.3) - what the live leans were 11/3-11/12 (4-3). A LEAD, no weight: the
#   favorite laying 25+ covers 51.9% and still pays the vig
LEANS_WEIGHTS_TAG = "college hoops spread side, studied weights +0.05+ outside the stack"   # every spread-rank weight on the
#   side (sports.spread_weights) +0.05 or more while the ½u stack play's own stack is under +0.05: 56.6%, +8.1% on 1,236
#   (train +7.0% / held +9.7%, 8 of 9 seasons, z 3.0) - but the weights were set on these seasons and the non-Feb-Mar
#   half is -1.1% in train: a LEAD. Judge at 50: covering 55%+ = the owner's call on widening the ½u spread play to it
LEANS_BIG_DOG = 25.0
LEANS_WEIGHTS_MIN = 0.05
LEANS_DIAL_MIN = 0.505           # the lean rule's own floor for a spread with no read (viewer_leans: half a point off 50%)


# ---------------- 11/13 DAILY STUDIES (results/studies/daily_1113) ----------------
DAILY_1113_FROM = "2026-11-14"   # the tags log from the 11/14 Pacific game day
NBA_BAD_HOME_FAV_TAG = "NBA home spread favorite, .400 or worse after 10+ (fade)"   # S10 - BUILT as a -0.02 spread-rank
#   weight (sports.nba_bad_home_fav): ATS -13.1% on 546 (train 0 of 4 up, held 3 of 4 down, placebo 18 of 2,000). Judge
#   at 50: the flagged favorite covering 52%+ = the weight comes off.
NBA_BAD_HOME_FAV_ML_TAG = "NBA home favorite -101..-150, .400 or worse after 10+ (fade)"   # S10 - a LEAD: -14.0% on 263
#   (train -17.2%, held -9.5%) but every home favorite in the band is -8.7% (placebo 264 of 2,000) - judge at 50.
NCAAF_MEET_WON_TAG = "college football spread side that won last season's meeting by 17+ (fade)"   # S4 - a LEAD: ATS
#   -8.9% on 1,286 (train 2018-21 -4.1% = the vig; held 2022-26 -13.5%, 5 of 5 seasons down; placebo 74 of 2,000) - the
#   transfer-portal years only; won it by 1+ -8.2% on 3,103 (placebo 7 of 2,000), the NFL doesn't confirm. Judge at 50.
NCAAF_PAYBACK_TAG = "college football payback side (lost last season's meeting by 17+)"   # S4's other side: ATS -0.3%
#   (train -5.0%, held +4.2%, placebo 55 of 2,000) - a LEAD, judge at 50.
NBA_B2B_OFF_BEATDOWN_TAG = "NBA spread side on a back-to-back, lost by 20+ last night"   # S6 - a LEAD: ATS +6.9% on
#   301 (train +3.7%, 2 of 4 up; held +9.8%: 2022 +15.9 / 2023 -6.9 / 2024 +0.8 / 2025 +23.6; placebo 26 of 2,000);
#   the side across -15.7% - judge at 50.
NCAAF_MEET_BIG = 17
NBA_BEATDOWN = 20


def _last_season_meet(c):
    """This side's margin in the LAST meeting of the two teams in the PREVIOUS season (regular season, the games file -
    results only), or None (they didn't meet)."""
    lg, gid = c.get("league"), c.get("game_id")
    if lg not in _GAMES:
        try:
            _GAMES[lg] = sd.load_games(lg)
        except Exception:                                    # noqa: BLE001
            _GAMES[lg] = {}
    G = _GAMES[lg]
    g = G.get(gid) or {}
    side = c.get("side")
    if side not in ("home", "away") or not g.get("start"):
        return None
    team, opp = g.get(side), g.get("away" if side == "home" else "home")
    y, m = int(g["start"][:4]), int(g["start"][5:7])
    season = y if m >= 7 else y - 1
    lo, hi = f"{season - 1}-07-01", f"{season}-07-01"
    rows = [x for x in G.values() if x.get("status") == "final" and str(x.get("stype") or "2") == "2"
            and lo <= (x.get("start") or "") < hi and {x.get("home"), x.get("away")} == {team, opp}
            and x.get("home_score") not in ("", None) and x.get("away_score") not in ("", None)]
    if not rows:
        return None
    x = max(rows, key=lambda r: r["start"])
    try:
        mg = float(x["home_score"]) - float(x["away_score"])
    except (TypeError, ValueError):
        return None
    return mg if x["home"] == team else -mg


def daily_1113_tags(c, sports):
    """11/13 DAILY: the moneyline LEAD (tracked only): the bad NBA home favorite -101..-150."""
    try:
        if c.get("league") != "nba" or c.get("market") != "ml" or sports.pt_day(c) < DAILY_1113_FROM:
            return []
        o = c.get("odds")
        if o is None or not -150 <= o <= -101 or not c.get("home") or c.get("neutral"):
            return []
        w, l_ = (c.get("dog_more") or {}).get("record") or (None, None)
        if w is not None and w + l_ >= sports.NBA_BAD_HOME_FAV_GAMES and w / (w + l_) <= sports.NBA_BAD_HOME_FAV_PCT + 1e-9:
            return [NBA_BAD_HOME_FAV_ML_TAG]
        return []
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


def daily_1113_spread_tags(c, sports):
    """11/13 DAILY: the spread lines (from DAILY_1113_FROM) - the bad NBA home favorite (the built weight's record),
    college football's last-season meeting (both sides, LEADS), the NBA back-to-back side off a 20+ loss (LEAD)."""
    try:
        if c.get("market") != "spread" or sports.pt_day(c) < DAILY_1113_FROM or c.get("side") not in ("home", "away"):
            return []
        t, lg = [], c.get("league")
        if sports.nba_bad_home_fav(c):
            t.append(NBA_BAD_HOME_FAV_TAG)
        if lg == "ncaaf":
            m = _last_season_meet(c)
            if m is not None and m >= NCAAF_MEET_BIG:
                t.append(NCAAF_MEET_WON_TAG)
            elif m is not None and m <= -NCAAF_MEET_BIG:
                t.append(NCAAF_PAYBACK_TAG)
        if lg == "nba" and _played_last_night(c, c["side"]):
            team, rows = _season_before(c)
            if rows:
                x = rows[-1]
                me, op = ("home", "away") if x["home"] == team else ("away", "home")
                if float(x[op + "_score"]) - float(x[me + "_score"]) >= NBA_BEATDOWN:
                    t.append(NBA_B2B_OFF_BEATDOWN_TAG)
        return t
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


def leans_1113_spread_tags(c, sports):
    """11/13 FABLE: the college hoops SPREAD lines of the lean study (tracked only, from LEANS_FROM)."""
    try:
        if c.get("league") != "ncaab" or c.get("market") != "spread" or sports.pt_day(c) < LEANS_FROM \
                or c.get("line") is None:
            return []
        t, w = [], sports.spread_weights(c)
        if abs(w) <= 1e-9 and (c.get("p") or 0) >= LEANS_DIAL_MIN - 1e-9:
            t.append(LEANS_DIAL_TAG)
        if float(c["line"]) >= LEANS_BIG_DOG:
            t.append(LEANS_BIG_DOG_TAG)
        if w >= LEANS_WEIGHTS_MIN - 1e-9 and not sports.ncaab_stack_side(c):
            t.append(LEANS_WEIGHTS_TAG)
        return t
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


PUBLIC_NAMES = {"Duke", "Kentucky", "Kansas", "North Carolina", "UCLA", "Michigan St", "Indiana", "Syracuse", "Gonzaga",
                "Arizona", "Louisville", "Villanova", "UConn", "Michigan", "Ohio St", "Purdue", "Alabama", "Auburn",
                "Tennessee", "Houston", "Baylor", "Texas", "Florida", "LSU", "Memphis", "Georgetown", "Marquette",
                "Illinois", "Iowa St", "Creighton"}   # 11/3 FABLE study 5: the 30 public names (a hand-picked list)


def public_saturday(c):
    """A college hoops spread side that is one of PUBLIC_NAMES playing on a Saturday (ET night) - a LEAD, tracked only."""
    if c.get("league") != "ncaab":
        return False
    g = _game(c)
    name = g.get(f"{c.get('side')}_name") or c.get("team") or ""
    if name not in PUBLIC_NAMES:
        return False
    try:
        return (_night(c.get("start") or g.get("start")) + 3) % 7 == 5
    except (TypeError, ValueError):
        return False


HOOPS_SLIGHT_BAND = (-150, -101)   # 11/3 FABLE college hoops knowledge (B): the owner's 'slight favorite' band
HOOPS_GLASS_FAV = 4.0              # s3: the home slight favorite out-rebounding the dog by 4+ a game (sports.mark_ncaab_reb)
HOOPS_EFF_AGREE = 0.03             # ...with the efficiency read (sports_cbb_eff, c['eff_p']) 3+ points OVER the no-vig price


def hoops_march_home_fav(c):
    """A college hoops moneyline favorite on its own floor (not neutral) in March, by the US night - a LEAD, tracked only."""
    if c.get("league") != "ncaab" or c.get("market", "ml") != "ml" or c.get("side") != "home":
        return False
    g = _game(c)
    if str(g.get("neutral")) == "1":
        return False
    start = str(g.get("start") or c.get("start") or "")
    try:
        from datetime import datetime, timedelta
        return (datetime.fromisoformat(start.replace("Z", "+00:00")) - timedelta(hours=5)).strftime("%m") == "03"
    except ValueError:
        return False


def hoops_glass_eff_fav(c):
    """A college hoops home (not neutral) moneyline favorite whose season rebound margin beats the dog's by
    HOOPS_GLASS_FAV+ a game (c['reb_gap'], both teams 5+ box games) with the efficiency read HOOPS_EFF_AGREE+ over the
    no-vig price (c['eff_p'] - c['p_market']) - a LEAD, tracked only."""
    if c.get("league") != "ncaab" or c.get("market", "ml") != "ml" or c.get("side") != "home":
        return False
    if str(_game(c).get("neutral")) == "1":
        return False
    rg, ep, pm = c.get("reb_gap"), c.get("eff_p"), c.get("p_market")
    return rg is not None and ep is not None and pm is not None and rg >= HOOPS_GLASS_FAV and ep - pm >= HOOPS_EFF_AGREE


HOOPS_RESTED = (4, 5)        # 11/3 college hoops (B) study 1: this side's nights since its last game
HOOPS_TIRED_NIGHTS = 2       # ...vs an opponent that played exactly 2 nights ago


def hoops_rested_vs_two(c):
    """A college hoops side at home / on the road (not a neutral site) whose last game was 4-5 nights ago, vs an opponent
    whose last game was exactly 2 nights ago - this season's finals only."""
    if c.get("league") != "ncaab":
        return False
    g = _game(c)
    if str(g.get("neutral")) == "1":
        return False
    team, rows = _season_before(c)
    oteam, orows = _season_before(dict(c, side="away" if c.get("side") == "home" else "home"))
    if not team or not oteam or not rows or not orows:
        return False
    try:
        now = _night(c.get("start") or g.get("start"))
        return HOOPS_RESTED[0] <= now - _night(rows[-1]["start"]) <= HOOPS_RESTED[1] \
            and now - _night(orows[-1]["start"]) == HOOPS_TIRED_NIGHTS
    except (TypeError, ValueError):
        return False


NHL_FEB_HOME_ODDS = (-250, 350)     # 11/2 daily study 5: the bands graded (home favorites to -250, home dogs to +350)
NBA_STAR_PTS = 40                   # 11/2 daily study 4: the top scorer's points last game
NBA_REST_STACK_NIGHTS = 3           # 11/2 daily study 3: last game 3+ nights ago = 2+ days off


def nhl_feb_home(c):
    """11/2 daily study 5 (a LEAD, tracked only): the home side (not a neutral site) of an NHL game in February."""
    if c.get("league") != "nhl" or c.get("side") != "home":
        return False
    g = _game(c)
    start = str(c.get("start") or g.get("start") or "")
    return start[5:7] == "02" and str(g.get("neutral")) != "1"


def nba_rest_stack(c):
    """11/2 daily study 3 (a LEAD, tracked only): this NBA side's last game was 3+ nights ago (2+ days off) and the
    opponent played LAST NIGHT (the 2nd night of its back-to-back) - this season's finals only."""
    if c.get("league") != "nba":
        return False
    team, rows = _season_before(c)
    oteam, orows = _season_before(dict(c, side="away" if c.get("side") == "home" else "home"))
    if not team or not oteam or not rows or not orows:
        return False
    try:
        now = _night(c.get("start") or _game(c).get("start"))
        return now - _night(rows[-1]["start"]) >= NBA_REST_STACK_NIGHTS and now - _night(orows[-1]["start"]) == 1
    except (TypeError, ValueError):
        return False


def nba_fast_dog(c):
    """11/3 FABLE NBA deep dive (a LEAD, tracked only - never a weight): an NBA moneyline dog +100..+350 that plays
    sports.NBA_PACE_GAP+ possessions a game faster than the favorite over the last 10 (dog_more pace / opp_pace from
    sports_nba_roster.pace_last). -9.0% at the close on 970 but flat in train (2 of 5 up) - the favorite's side is the
    weight; this one is judged live."""
    import sports
    mo = c.get("dog_more") or {}
    if c.get("league") != "nba" or c.get("market") != "ml" or not (100 <= c.get("odds", 0) <= 350):
        return False
    return mo.get("pace") is not None and mo.get("opp_pace") is not None and mo["pace"] - mo["opp_pace"] >= sports.NBA_PACE_GAP


def nba_star40(c):
    """11/2 daily study 4 (a LEAD, tracked only): this NBA side's top scorer had 40+ points in its last game (this
    season, within the last 4 nights) - from the saved box scores (sports_absences._games)."""
    if c.get("league") != "nba":
        return False
    team, rows = _season_before(c)
    if not team or not rows:
        return False
    x = rows[-1]
    try:
        if _night(c.get("start") or _game(c).get("start")) - _night(x["start"]) > 4:
            return False
        import sports_absences
        box = next((rs for s_, gid, rs in sports_absences._games("nba").get(str(team), []) if gid == x["id"]), None)
    except Exception:                                        # noqa: BLE001
        return False
    if not box:
        return False
    best = 0.0
    for r in box:
        try:
            best = max(best, float(json.loads(r.get("stats") or "{}").get("points") or 0))
        except (TypeError, ValueError):
            continue
    return best >= NBA_STAR_PTS


# ---------------- 11/3 daily studies: the lead helpers ----------------
NBA_LUCK_EXP = 14.0          # s8: the NBA Pythagorean exponent
NBA_LUCK_GAP = 0.15          # s8: win % 0.15+ over the margin-implied win %...
NBA_LUCK_GAMES = (6, 20)     # s8: ...in the team's games 6-20 (5-19 finals before tonight)
NBA_BEAT_HERE_DAYS = 4       # s9: the 2nd meeting 4+ days after the first (the quick rematch died twice, 10/28)
NHL_TOP_WINDOW = 10          # s6: the top scorer = points over the team's 10 games before its last game...
NHL_TOP_MIN_GAMES = 6        # s6: ...the team 6+ box games in, and he played 3 of the 4 before the one he missed
NFL_COLD_F = 40              # s3: a sub-40F outdoor game (the game file's wx_temp - a forecast before kickoff)
HOOPS_NEUTRAL_RUN = 3        # s10: 3+ straight neutral-site games, the first game back within 10 days
HOOPS_HOME_WITHIN = 10
_NHL_BOX = {}                # season -> {team: [(start, gid, {pid: points})]} from this season's NHL box scores


def nba_lucky(c):
    """11/3 daily study 8 (a LEAD, tracked only): this NBA side's win % this season sits NBA_LUCK_GAP+ over its
    Pythagorean expectation in its games 6-20 - the early-season record the margin doesn't back."""
    if c.get("league") != "nba":
        return False
    team, rows = _season_before(c)
    n = len(rows)
    if not team or not (NBA_LUCK_GAMES[0] <= n + 1 <= NBA_LUCK_GAMES[1]):
        return False
    try:
        pf = sum(float(x["home_score"] if x["home"] == team else x["away_score"]) for x in rows)
        pa = sum(float(x["away_score"] if x["home"] == team else x["home_score"]) for x in rows)
        w = sum(1 for x in rows if (float(x["home_score"]) > float(x["away_score"])) == (x["home"] == team)) / n
    except (TypeError, ValueError, KeyError):
        return False
    if not pf or not pa:
        return False
    exp = pf ** NBA_LUCK_EXP / (pf ** NBA_LUCK_EXP + pa ** NBA_LUCK_EXP)
    return w - exp >= NBA_LUCK_GAP


def nba_beat_here(c):
    """11/3 daily study 9 (a LEAD, tracked only): tonight is the 2nd meeting of the season (4+ days after the 1st) and
    this side WON the 1st at the same venue (home then and now, or away then and now) - this season's finals only."""
    if c.get("league") != "nba":
        return False
    g = _game(c)
    team, rows = _season_before(c)
    opp = g.get("away" if c.get("side") == "home" else "home")
    if not team or not opp:
        return False
    met = [x for x in rows if opp in (x["home"], x["away"])]
    if len(met) != 1:
        return False
    first = met[0]
    try:
        if _night(c.get("start") or g.get("start")) - _night(first["start"]) < NBA_BEAT_HERE_DAYS:
            return False
        won = (float(first["home_score"]) > float(first["away_score"])) == (first["home"] == team)
    except (TypeError, ValueError, KeyError):
        return False
    return won and (first["home"] == team) == (c.get("side") == "home")


def _nhl_box(season):
    """{team id: [(start, gid, {pid: points})]} for this NHL season's saved box scores (skaters only), oldest first."""
    if season not in _NHL_BOX:
        _NHL_BOX.clear()
        by = {}
        try:
            import sports_roster as sr
            rows = sr.load("nhl", seasons=[season])
        except Exception:                                    # noqa: BLE001
            rows = []
        for r in rows:
            if r.get("group") == "goalies":
                continue
            try:
                st = json.loads(r.get("stats") or "{}")
                pts = float(st.get("goals") or 0) + float(st.get("assists") or 0)
            except (ValueError, TypeError):
                pts = 0.0
            by.setdefault(r["team"], {}).setdefault(r["gid"], (r["start"], {}))[1][r["pid"]] = pts
        _NHL_BOX[season] = {t: sorted((s, gid, p) for gid, (s, p) in d.items()) for t, d in by.items()}
    return _NHL_BOX[season]


def nhl_top_missed(c, box=None):
    """11/3 daily study 6 / 6b (a LEAD, tracked only): this NHL side's top scorer (points over its NHL_TOP_WINDOW games
    before its last game, the team NHL_TOP_MIN_GAMES+ box games in) was NOT in the box of the team's last game after
    playing 3 of the 4 before it. No box scores = False, never a guess."""
    if c.get("league") != "nhl":
        return False
    g = _game(c)
    team, start = g.get(c.get("side") or ""), str(c.get("start") or g.get("start") or "")
    if not team or len(start) < 7:
        return False
    y, m = int(start[:4]), int(start[5:7])
    season = y if m >= 7 else y - 1
    rows = [x for x in (box if box is not None else _nhl_box(season)).get(str(team), []) if x[0] < start]
    if len(rows) < NHL_TOP_MIN_GAMES:
        return False
    last, window = rows[-1], rows[-(NHL_TOP_WINDOW + 1):-1]
    pts = {}
    for _, _, p in window:
        for pid, v in p.items():
            pts[pid] = pts.get(pid, 0.0) + v
    if not pts or not last[2]:
        return False
    top = max(pts, key=pts.get)
    played_before = sum(1 for _, _, p in window[-4:] if top in p)
    return top not in last[2] and played_before >= 3


NBA_STAR_MIN_GP = 5          # 11/4 s8: the top scorer = this season's points a game over 5+ games played
NBA_STAR_MISSED = 2          # ...who missed 2+ straight team games
NBA_STAR_NTH = 3             # ...and tonight is his 3rd game back (he played the team's last 2)
NHL_SAME_CITY_MI = 40        # 11/4 s6: a road-road back-to-back counts as a NEW city when last night's venue sits 40+ miles away
_NBA_BOX = {}                # season -> {team: [(start, gid, {pid: points})]} from this season's NBA box scores


def _nba_box(season):
    """{team id: [(start, gid, {pid: points})]} for this NBA season's saved box scores (men who played), oldest first."""
    if season not in _NBA_BOX:
        _NBA_BOX.clear()
        by = {}
        try:
            import sports_roster as sr
            rows = sr.load("nba", seasons=[season])
        except Exception:                                    # noqa: BLE001
            rows = []
        for r in rows:
            try:
                st = json.loads(r.get("stats") or "{}")
                mins, pts = float(st.get("minutes") or 0), float(st.get("points") or 0)
            except (ValueError, TypeError):
                continue
            if mins <= 0:
                continue
            by.setdefault(r["team"], {}).setdefault(r["gid"], (r["start"], {}))[1][r["pid"]] = pts
        _NBA_BOX[season] = {t: sorted((s, gid, p) for gid, (s, p) in d.items()) for t, d in by.items()}
    return _NBA_BOX[season]


def nba_star_third_back(c, box=None):
    """11/4 daily study 8 (a LEAD, tracked only): this NBA side's top scorer (this season's points a game, NBA_STAR_MIN_GP+
    played) missed NBA_STAR_MISSED+ straight team games and has played exactly NBA_STAR_NTH - 1 since - tonight is his
    NBA_STAR_NTH-th game back, known from the last box before tip. No box scores = False, never a guess."""
    if c.get("league") != "nba":
        return False
    g = _game(c)
    team, start = g.get(c.get("side") or ""), str(c.get("start") or g.get("start") or "")
    if not team or len(start) < 7:
        return False
    y, m = int(start[:4]), int(start[5:7])
    season = y if m >= 7 else y - 1
    rows = [x for x in (box if box is not None else _nba_box(season)).get(str(team), []) if x[0] < start]
    if len(rows) < NBA_STAR_MIN_GP + NBA_STAR_MISSED:
        return False
    tot, gp = {}, {}
    for _, _, p in rows:
        for pid, v in p.items():
            tot[pid] = tot.get(pid, 0.0) + v
            gp[pid] = gp.get(pid, 0) + 1
    cands = [(tot[p] / gp[p], p) for p in tot if gp[p] >= NBA_STAR_MIN_GP]
    if not cands:
        return False
    star = max(cands)[1]
    played = [star in p for _, _, p in rows]
    i, n = len(played) - 1, 0
    while i >= 0 and played[i]:
        n += 1
        i -= 1
    missed = 0
    while i >= 0 and not played[i]:
        missed += 1
        i -= 1
    return n == NBA_STAR_NTH - 1 and missed >= NBA_STAR_MISSED


def nhl_vs_new_city_b2b(c):
    """11/4 daily study 6 (a LEAD, tracked only): this NHL side is at HOME and did not play last night, while the opponent
    played last night ON THE ROAD somewhere else (its last final was away, one night ago, NHL_SAME_CITY_MI+ miles from
    tonight's rink by the game file's city) - the road-road back-to-back in a new city."""
    if c.get("league") != "nhl" or c.get("side") != "home":
        return False
    g = _game(c)
    if str(g.get("neutral")) == "1":
        return False
    other = "away"
    _, mine = _season_before(c)
    opp, rows = _season_before(dict(c, side=other))
    if not opp or not rows:
        return False
    last = rows[-1]
    try:
        tonight = _night(c.get("start") or g.get("start"))
        if mine and tonight - _night(mine[-1]["start"]) < 2:
            return False                                     # we played last night too: not the rested side
        if tonight - _night(last["start"]) != 1 or last.get("away") != opp:
            return False
    except (TypeError, ValueError):
        return False
    try:
        import sports_context as sc
        ven = sc.venues()
        a, b = sc._where(last, ven), sc._where(g, ven)
        if a and b:
            return sc.miles(a, b) >= NHL_SAME_CITY_MI
    except Exception:                                        # noqa: BLE001
        pass
    return (last.get("city") or "") != (g.get("city") or "")


def nfl_first_cold(c):
    """11/3 daily study 3 (a spread LEAD, tracked only): an outdoor NFL game under NFL_COLD_F (the game file's wx_temp)
    that is this side's FIRST sub-40F game of the season while the opponent has already played one. Finals this season
    only; a dome game counts as warm; no temperature on file = False."""
    if c.get("league") != "nfl" or c.get("market") != "spread":
        return False
    g = _game(c)
    try:
        if str(g.get("indoor")) == "1" or float(g.get("wx_temp")) >= NFL_COLD_F:
            return False
    except (TypeError, ValueError):
        return False

    def had_cold(side):
        _, rows = _season_before(dict(c, side=side))
        for x in rows:
            try:
                if str(x.get("indoor")) != "1" and float(x.get("wx_temp")) < NFL_COLD_F:
                    return True
            except (TypeError, ValueError):
                continue
        return False
    other = "away" if c.get("side") == "home" else "home"
    return (not had_cold(c.get("side"))) and had_cold(other)


def hoops_host_home_from_neutral(c):
    """11/3 daily study 10 (a spread LEAD, tracked only): the college hoops HOME side (not a neutral site) whose last
    HOOPS_NEUTRAL_RUN+ games were all at neutral sites, the last of them within HOOPS_HOME_WITHIN nights."""
    if c.get("league") != "ncaab" or c.get("market") != "spread" or c.get("side") != "home":
        return False
    g = _game(c)
    if str(g.get("neutral")) == "1":
        return False
    team, rows = _season_before(c)
    if not team or len(rows) < HOOPS_NEUTRAL_RUN:
        return False
    run = rows[-HOOPS_NEUTRAL_RUN:]
    if not all(str(x.get("neutral")) == "1" for x in run):
        return False
    try:
        return _night(c.get("start") or g.get("start")) - _night(run[-1]["start"]) <= HOOPS_HOME_WITHIN
    except (TypeError, ValueError):
        return False


# 11/11 FABLE - SPREADS LIKE THE PROS, part 2 (results/studies/spreads2_1111): ten studies of the number, the timing and
# the market found NO new spread play that clears the five checks - four LEADS, tracked only (the board never reads them):
SPREADS2_FROM = "2026-11-12"     # the tags log from the 11/12 Pacific game day
WONG_DOG = (1.5, 2.5)            # s3: the Wong teaser legs - a dog +1.5..+2.5 teased 6 up through the 3 and the 7 ...
WONG_FAV = (-8.5, -7.5)          # ... and a favorite -7.5..-8.5 teased 6 down through them
WONG_TEASE = 6.0
WONG_TOTAL = 49.0                # the lore's filter: a total under 49 (legs 77.1% vs 72.2% at 49+, 2015-26)
WONG_LEG_NET = 0.354             # a leg graded as its share of a -120 two-team ticket (sqrt(1.8333) - 1): the tag's ROI
#                                  is over zero exactly when the leg rate beats the 73.85% a -120 ticket needs
WONG_DOG_TAG = "NFL Wong teaser leg, dog +1.5..+2.5 up to +7.5..+8.5"
WONG_FAV_TAG = "NFL Wong teaser leg, favorite -7.5..-8.5 down to -1.5..-2.5"
WONG_TOTAL_TAG = "NFL Wong teaser leg, total under 49"
WONG_TAGS = (WONG_DOG_TAG, WONG_FAV_TAG, WONG_TOTAL_TAG)
HOOPS_HIGH_FLOOR_M = 1800.0      # s7b: a 5,900 ft+ floor (the game file's elev, meters: Air Force / Wyoming / N Arizona)
HOOPS_HIGH_FLOOR_TAG = "college hoops visitor on a 5,900 ft+ floor"
NFL_LOOKAHEAD_LAY = 6.0          # s5b: a dog getting 6+ ...
NFL_LOOKAHEAD_PCT = 0.7          # ... from a favorite whose NEXT game is against a .700+ team ...
NFL_LOOKAHEAD_GAMES = 4          # ... that has played 4+ games
NFL_LOOKAHEAD_DAYS = 16          # the next game inside 16 days (a bye between still counts)
NFL_LOOKAHEAD_TAG = "NFL dog getting 6+, the favorite has a .700+ team next"


def _spreads2_on(c, sports):
    try:
        return sports.pt_day(c) >= SPREADS2_FROM
    except Exception:                                        # noqa: BLE001
        return False


def wong_leg(c):
    """'dog' / 'fav' when an NFL spread side is a Wong teaser leg (WONG_DOG / WONG_FAV at the board's line), else None.
    11/11 s3 (nflverse's closes 1999-2026, 1,433 legs): the legs won 74.7% (train 1999-2014 73.0%, 2015-26 76.2% - every
    other six-point tease 70.1%, a random set never matched it in 2,000 draws), a two-team ticket needs 73.85% a leg at
    -120 and 75.2% at -130. At -120: +3.8% on 341 tickets 2015-26 (z 0.8, 8 of 12 seasons up), 1999-2014 -1.4%; at -130
    +0.2%. The dog legs alone 77.7% since 2015 (two-dog tickets +18.2% at -120, 11 of 12 seasons) but 73.1% before, and
    the favorite legs 63% since 2023 - a real edge on the key numbers, too thin over the price a book charges now to be
    a play. A LEAD: the leg rate is its record (a teaser is a parlay - the owner's no-posted-parlays rule stands)."""
    if c.get("league") != "nfl" or c.get("market") != "spread":
        return None
    try:
        ln = float(c.get("line"))
    except (TypeError, ValueError):
        return None
    if WONG_DOG[0] <= ln <= WONG_DOG[1]:
        return "dog"
    if WONG_FAV[0] <= ln <= WONG_FAV[1]:
        return "fav"
    return None


def hoops_high_floor_visitor(c):
    """11/11 s7 / s7b (a spread LEAD): the VISITOR in a true road game on a 5,900 ft+ floor (the game file's elevation).
    The totals study found altitude games score more; against the spread the HOME team up there fails its number - the
    visitor covered 59.0% (+12.6% on 300, 2018-25: train +8.5%, held +16.2%, 7 of 8 seasons at or over even; Jan-Mar
    +19.8% on 199; a random three home teams did as well 13 of 5,000 times). Why it is NOT a play: it is three floors
    (Air Force +21%, N Arizona +13%, Wyoming +4%), there is no dose (4,600-5,900 ft the visitor is -6%), and the
    moneyline only half agrees (+4.7%). Its live cover record says if it's altitude or three teams."""
    if c.get("league") != "ncaab" or c.get("market") != "spread" or c.get("side") != "away":
        return False
    g = _game(c)
    try:
        return str(g.get("neutral") or "0") != "1" and float(g.get("elev")) >= HOOPS_HIGH_FLOOR_M
    except (TypeError, ValueError):
        return False


def _plus_days(start, days):
    from datetime import date, timedelta
    try:
        return (date.fromisoformat(start[:10]) + timedelta(days=days)).isoformat()
    except ValueError:
        return start[:10]


def nfl_lookahead_dog(c):
    """11/11 s5 / s5b (a spread LEAD): an NFL dog getting NFL_LOOKAHEAD_LAY+ from a favorite whose NEXT game is against
    a team at NFL_LOOKAHEAD_PCT or better (NFL_LOOKAHEAD_GAMES+ games played - the standings before this game, the
    schedule; nothing from after kickoff). The one situational cell of 34 that held in both halves on nflverse's closes
    1999-2026: the dog covered 56.4% (+7.4% on 451; 1999-2014 +5.6%, 2015-26 +10.5%; a random set of 6+ dogs did as
    well in both halves 19 of 5,000 times). Why it is NOT a play: only 14 of 28 seasons up, 2023-26 -13.6% on 52, the
    dose is ragged (.700-.800 +13.8%, .800+ -0.2%), the Tuesday number on the same games 2020-25 was flat (-0.3% on 96)
    and the general form (any spread) is zero."""
    if c.get("league") != "nfl" or c.get("market") != "spread":
        return False
    try:
        if float(c.get("line")) < NFL_LOOKAHEAD_LAY:
            return False
    except (TypeError, ValueError):
        return False
    g = _game(c)
    start = g.get("start") or ""
    fav = g.get("away" if c.get("side") == "home" else "home")
    if not fav or len(start) < 10:
        return False
    G = _GAMES.get("nfl") or {}
    last_day = _plus_days(start, NFL_LOOKAHEAD_DAYS)
    later = [x for x in G.values() if start < (x.get("start") or "") and (x.get("start") or "")[:10] <= last_day
             and str(x.get("stype") or "2") == "2" and fav in (x.get("home"), x.get("away"))]
    if not later:
        return False
    nx = min(later, key=lambda x: x["start"])
    opp = nx.get("away") if nx.get("home") == fav else nx.get("home")
    if not opp:
        return False
    y, m = int(start[:4]), int(start[5:7])
    since = f"{y if m >= 7 else y - 1}-07-01"
    w = n = 0
    for x in G.values():
        if x.get("status") != "final" or str(x.get("stype") or "2") != "2" or not (since <= (x.get("start") or "") < start) \
                or opp not in (x.get("home"), x.get("away")):
            continue
        try:
            hs, as_ = float(x["home_score"]), float(x["away_score"])
        except (KeyError, TypeError, ValueError):
            continue
        n += 1
        if hs != as_ and (hs > as_) == (x.get("home") == opp):
            w += 1
    return n >= NFL_LOOKAHEAD_GAMES and w / n >= NFL_LOOKAHEAD_PCT


def spreads2_tags(c, sports):
    """The 11/11 'spreads like the pros, part 2' LEADS on a spread side (from SPREADS2_FROM)."""
    if c.get("market") != "spread" or not _spreads2_on(c, sports):
        return []
    t = []
    leg = wong_leg(c)
    if leg:
        t.append(WONG_DOG_TAG if leg == "dog" else WONG_FAV_TAG)
        try:
            if float(_game(c).get("total")) < WONG_TOTAL:
                t.append(WONG_TOTAL_TAG)
        except (TypeError, ValueError):
            pass
    if hoops_high_floor_visitor(c):
        t.append(HOOPS_HIGH_FLOOR_TAG)
    if nfl_lookahead_dog(c):
        t.append(NFL_LOOKAHEAD_TAG)
    return t


# ---------------- 11/12 FABLE: 10 COLLEGE HOOPS STUDIES (results/studies/cbb10_1112) ----------------
CBB10_TO_DOG_TAG = "college hoops dog losing the turnover matchup by .05+ a possession (fade)"   # BUILT (-2): -17.1% on
#   1,802 (5 of 5 seasons, the open -18.5%, z -5.5) vs -7.3%; judge at 50: at or above -7.3% = the weight comes off
CBB10_THREE_HEAVY_TAG = "college hoops small fav, 42%+ of its shots threes (fade)"   # LEAD: -7.4% on 1,177 (5 of 5
#   seasons down, the open -7.1%, not the turnover weight - without it -7.5%), the dose under 33% +4.1% / 33-40% -4.4% /
#   40-45% -6.5% / 45%+ -8.9% - z -2.8, the 11/3 WATCH with a dose; never a weight until 50 live
CBB10_THREE_LIGHT_TAG = "college hoops small fav, under 33% of its shots threes"   # LEAD: +4.1% on 678 (held +8.0%, 3 of
#   3; the open +10.1%), the dog across it -13.8% (0 of 5 seasons up)
CBB10_HOME_LOSS_SMALL_TAG = "college hoops dog off a home loss as a small favorite (fade)"   # LEAD: -20.2% on 504
#   (train -23.0%, held -18.5% 0 of 4 up, z -3.6; on the road -25.5% on 339, +201..+350 -40.8% on 185); the controls
#   sit at the base (lost on the ROAD as a small favorite -2.6%, lost at home as a DOG -5.7%)
CBB10_HOME_LOSS_BIG_TAG = "college hoops dog off a home loss as a -300+ favorite"   # LEAD (the other end of the same
#   dose): +12.4% on 332 (train +21.5% 3 of 4, held +5.4% 3 of 4, z 1.6) - the bigger the home upset, the better the
#   next-game dog (-101..-150 -20% / -151..-200 -13% / -201..-299 -3% / -300..-499 +12% / -500+ +13%)
CBB10_RUST_HOME_TAG = "college hoops home side off 7+ days vs a team in rhythm (fade)"   # BUILT (rank -0.03): ATS
#   -13.6% on 1,027 (8 of 8 seasons down, z -4.6); judge at 50: the faded side covering 52%+ = the weight comes off
CBB10_RUST_VISITOR_TAG = "college hoops visitor in rhythm at a home team off 7+ days"   # BUILT (rank +0.02): +4.8% on 1,027
CBB10_LEADER_TAG = "college hoops league leader with a cushion on the road, Feb-Mar (fade)"   # BUILT (rank -0.03): ATS
#   -20.4% on 470 (8 of 8 seasons down, z -4.7, a random 470 road sides 0 of 2,000)
CBB10_VS_LEADER_TAG = "college hoops home side vs a league leader with a cushion, Feb-Mar"   # BUILT (rank +0.03): ATS
#   +11.4% on 470, covered 58.3% (8 of 8 seasons up) - the line a ½u spread play would be judged on (50 live rows:
#   55%+ covered = take the play to the board, under 52.4% = the weight comes off)
CBB10_TO_SPREAD_TAG = "college hoops spread side losing the turnover matchup by .07+ a possession (fade)"   # LEAD: ATS
#   -8.5% on 2,197 (0 of 2 / 0 of 3 seasons up, z -4.2) vs -4.5% - 4 points under the base, not in the ½u stack
CBB10_TO_SPREAD = 0.07
CBB10_THREE_HEAVY, CBB10_THREE_LIGHT = 0.42, 0.33
CBB10_HOME_LOSS_DAYS = 10


def hoops_home_loss_fav(c):
    """11/12 study 7 (LEADS, tracked only): this college hoops side's last game (within CBB10_HOME_LOSS_DAYS nights) was
    a loss on its own floor as the closing favorite -> "small" (-101..-150), "big" (-300 or shorter), else None. The
    last game's result and closing moneyline, from the games file - nothing about tonight."""
    if c.get("league") != "ncaab":
        return None
    team, rows = _season_before(c)
    if not team or not rows:
        return None
    x = rows[-1]
    try:
        if x.get("home") != team or str(x.get("neutral") or "0") == "1":
            return None
        if _night(c.get("start") or _game(c).get("start")) - _night(x["start"]) > CBB10_HOME_LOSS_DAYS:
            return None
        if float(x["home_score"]) >= float(x["away_score"]):
            return None
        ml = float(x.get("ml_home"))
    except (TypeError, ValueError, KeyError):
        return None
    if -150 <= ml <= -101:
        return "small"
    if ml <= -300:
        return "big"
    return None


def _cbb10_on(c, sports):
    try:
        return c.get("league") == "ncaab" and sports.pt_day(c) >= sports.CBB10_FROM
    except Exception:                                        # noqa: BLE001
        return False


def cbb10_tags(c, sports):
    """The 11/12 college hoops studies' MONEYLINE lines (from sports.CBB10_FROM): the turnover-matchup dog (the built
    -2's live record) and four LEADS the board never reads."""
    if c.get("market") != "ml" or not _cbb10_on(c, sports):
        return []
    t, o = [], c.get("odds") or 0
    if sports.ncaab_to_match_dog(c):
        t.append(CBB10_TO_DOG_TAG)
    if -150 <= o <= -101 and c.get("tp_share") is not None:
        if c["tp_share"] >= CBB10_THREE_HEAVY:
            t.append(CBB10_THREE_HEAVY_TAG)
        elif c["tp_share"] < CBB10_THREE_LIGHT:
            t.append(CBB10_THREE_LIGHT_TAG)
    if 100 <= o <= 350:
        k = hoops_home_loss_fav(c)
        if k:
            t.append(CBB10_HOME_LOSS_SMALL_TAG if k == "small" else CBB10_HOME_LOSS_BIG_TAG)
    return t


def cbb10_spread_tags(c, sports):
    """The 11/12 college hoops studies' SPREAD lines (from sports.CBB10_FROM): the two built rank weights' cover records
    (both benches) and the turnover-matchup spread LEAD."""
    if c.get("market") != "spread" or not _cbb10_on(c, sports):
        return []
    t = []
    if c.get("rust_home"):
        t.append(CBB10_RUST_HOME_TAG)
    elif c.get("vs_rust_home"):
        t.append(CBB10_RUST_VISITOR_TAG)
    if c.get("leader_road"):
        t.append(CBB10_LEADER_TAG)
    elif c.get("vs_leader_road"):
        t.append(CBB10_VS_LEADER_TAG)
    if c.get("to_net") is not None and c["to_net"] <= -CBB10_TO_SPREAD + 1e-9:
        t.append(CBB10_TO_SPREAD_TAG)
    return t


# ---------------- 11/12 FABLE: 15 STUDIES - BIG FAVORITES, SPREADS, TOTALS (results/studies/fifteen_1112) ----------------
FIFTEEN_FROM = "2026-11-13"      # the tags log from the 11/13 Pacific game day
BIG_FAV = (-199, -151)           # the band past the -150 rule the owner asked about
NHL_BIG_FAV_B2B_TAG = "NHL favorite -151..-199, rested, the dog on a back-to-back"   # s1: +6.4% on 387 (train +7.5%,
#   blind +5.8%, 6 of 9 seasons up; a random 387 favorites in the band did as well 3 of 2,000 times) against -4.3% for
#   every favorite in the band - the ONE pocket past -150 that is up in both halves, and still not a play: z 1.7 (1.2
#   blind), the last three seasons +2% / -1% / +11% on 10, the engine-liked ones -1.5% held out, and the dose across
#   the price is ragged (-130..-101 -1.1%, -150..-131 +10.0%, -250..-200 -2.1%). Judge at 60: +5% or better with the
#   2026-27 season in = take a ½u exception to the -150 rule to the owner.
NHL_BIG_FAV_ON_B2B_TAG = "NHL favorite -151..-199 on a back-to-back, the dog rested (fade)"   # s1: -18.9% on 169 (train
#   -8.6%, blind -27.5%, 0 of 5 blind seasons up; z -3.1) - the mirror; the built hockey read already leans this way


def _played_last_night(c, side):
    """Did this side of the candidate's game play the night before (finals this season, any venue)?"""
    g = _game(c)
    _, rows = _season_before(dict(c, side=side))
    if not rows:
        return False
    try:
        return _night(c.get("start") or g.get("start")) - _night(rows[-1]["start"]) == 1
    except (TypeError, ValueError):
        return False


def fifteen_tags(c, sports):
    """11/12 - 15 studies: the NHL big-favorite LEADS on a moneyline side (tracked only - the board never reads them and
    the -150 rule stands; from FIFTEEN_FROM)."""
    try:
        if c.get("league") != "nhl" or c.get("market") != "ml" or sports.pt_day(c) < FIFTEEN_FROM:
            return []
        o = c.get("odds")
        if o is None or not BIG_FAV[0] <= o <= BIG_FAV[1] or c.get("side") not in ("home", "away"):
            return []
    except Exception:                                        # noqa: BLE001
        return []
    other = "away" if c["side"] == "home" else "home"
    me, opp = _played_last_night(c, c["side"]), _played_last_night(c, other)
    if opp and not me:
        return [NHL_BIG_FAV_B2B_TAG]
    if me and not opp:
        return [NHL_BIG_FAV_ON_B2B_TAG]
    return []


# ---------------- 11/12 FABLE DEEP PROGRAM: SPREADS, COLLEGE HOOPS, NBA, FOOTBALL (results/studies/deep_1112) ----------------
DEEP_FROM = "2026-11-13"         # the tags log from the 11/13 Pacific game day
DEEP_NL_ROAD_FAV_TAG = "college hoops road favorite outside its league, Nov-Dec (fade)"   # c1b: ATS -13.4% on 1,374, 9 of
#   9 seasons down, z -5.2, placebo 0 of 2,000 - the BUILT -0.03 spread-rank weight's record. Judge at 50: covering 50%+
#   = the weight comes off.
DEEP_NL_HOME_DOG_TAG = "college hoops home dog vs a non-league road favorite, Nov-Dec"   # the side across: 54.7%, +4.4% on
#   1,374 (train +4.5%, held +3.7%, z 1.7) - the +0.02; at 50 rows covering 54%+: re-test the spread stack with it in
DEEP_NFL_FAV_7_9_TAG = "NFL favorite laying 7.5-9.5 (fade)"   # 11/11 S5: -9.8% on 775 (27 seasons, z -2.9); b5 2018-26:
DEEP_NFL_DOG_7_9_TAG = "NFL dog getting 7.5-9.5"              # -11.0% on 361, 0 of 9 seasons up; the dog 53.7% - the +/-0.02
DEEP_CFB_7_LOSS_TAG = "college football team with 7+ losses in November vs a team with 6 or fewer (fade)"   # b4b: the team
#   that can't reach six wins ATS -14.9% on 462 by the real schedule (z -3.4, 8 of 8 seasons, placebo 8 of 2,000) but
#   -11.9% on 370 (blind z -1.4) by the 7-loss rule the live feed can see, its moneyline nothing: a LEAD, no weight
DEEP_THU_ROAD_DOG_TAG = "NFL road dog +100..+199 on a short Thursday (fade)"   # b1: 31-63, -20.9% on 94 (1999-2014 -5.8%,
#   2015-26 -26.7%, 3 of 12 seasons up; z -1.8; 112 cells) - a LEAD, the board never reads it
DEEP_NHL_DOG_ABSENT_TAG = "hockey dog whose read is lifted by the favorite's missing scorers"   # a9: the dog across a
#   hockey team missing its top point men won 37.3% against a close of 39.9% (the engine's read 45.0%) - -10.6% on 284
#   (train -4.9%, blind -12.6%), while the FAVORITE across one is +10.7% on 281; hockey's absence points were left alone
#   11/12 - judge at 30: under -5% = the points stop counting for a hockey dog
DEEP_CFB_LOSSES = 7


def _rest_days(c, side):
    """Days since this side's last final this season (None when it has none)."""
    _, rows = _season_before(dict(c, side=side))
    if not rows:
        return None
    try:
        return _night(c.get("start") or _game(c).get("start")) - _night(rows[-1]["start"])
    except (TypeError, ValueError):
        return None


def _losses(c, side):
    """(wins, losses) this season for this side of the candidate's game - finals only."""
    team, rows = _season_before(dict(c, side=side))
    w = l = 0
    for x in rows:
        try:
            hs, as_ = float(x["home_score"]), float(x["away_score"])
        except (TypeError, ValueError):
            continue
        won = (hs > as_) == (x.get("home") == team)
        w += won
        l += not won
    return w, l


def deep_tags(c, sports):
    """11/12 DEEP PROGRAM: the MONEYLINE leads (tracked only, from DEEP_FROM)."""
    try:
        if c.get("market") != "ml" or sports.pt_day(c) < DEEP_FROM or c.get("side") not in ("home", "away"):
            return []
        o, lg, t = c.get("odds") or 0, c.get("league"), []
        if lg == "nfl" and c["side"] == "away" and 100 <= o <= 199:
            from datetime import datetime
            start = c.get("start") or _game(c).get("start") or ""
            wd = datetime.fromisoformat(sports.pt_day(c)).weekday() if len(start) >= 10 else None
            ra, rh = _rest_days(c, "away"), _rest_days(c, "home")
            if wd == 3 and ra is not None and rh is not None and ra <= 4 and rh <= 4:
                t.append(DEEP_THU_ROAD_DOG_TAG)
        if lg == "nhl" and 100 <= o <= 350 and any(str(r).startswith("opponent missing key players:") for r in c.get("reasons") or []):
            t.append(DEEP_NHL_DOG_ABSENT_TAG)
        return t
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


def deep_spread_tags(c, sports):
    """11/12 DEEP PROGRAM: the SPREAD lines (from DEEP_FROM) - the two built rank weights' cover records, both sides, and
    the college football 7-loss lead."""
    try:
        if c.get("market") != "spread" or sports.pt_day(c) < DEEP_FROM or c.get("side") not in ("home", "away"):
            return []
        t, lg = [], c.get("league")
        if c.get("nl_road_fav"):
            t.append(DEEP_NL_ROAD_FAV_TAG)
        elif c.get("vs_nl_road_fav"):
            t.append(DEEP_NL_HOME_DOG_TAG)
        if lg == "nfl" and c.get("line") is not None:
            line = float(c["line"])
            if 7.5 <= -line <= 9.5:
                t.append(DEEP_NFL_FAV_7_9_TAG)
            elif 7.5 <= line <= 9.5:
                t.append(DEEP_NFL_DOG_7_9_TAG)
        if lg == "ncaaf" and sports.pt_day(c)[5:7] in ("11", "12") and str(c.get("stype") or "2") == "2":
            other = "away" if c["side"] == "home" else "home"
            if _losses(c, c["side"])[1] >= DEEP_CFB_LOSSES and _losses(c, other)[1] < DEEP_CFB_LOSSES:
                t.append(DEEP_CFB_7_LOSS_TAG)
        return t
    except Exception:                                        # noqa: BLE001
        return []


# ---------------- 11/12 DAILY STUDIES: FOOTBALL'S MONEY CHECK (results/studies/daily_1112/mc*) ----------------
MC_DOG_KEEP_TAG = "football dog the re-based check keeps (own read + its studies over the price)"   # mc4: of the football
#   dogs +100..+350 today's own-read rule passes, the ones whose close + dog-score STUDY part also beats the real price
#   (sports.weighed_dog_beats) 59-84 +13.0% on 143 (train +10.5% / held +14.5%, 4 of 4 seasons) - the board's football
#   Dog now has to be one of these (sports.FOOTBALL_CHECK_FROM). Judge at 50: under -5% = re-check the re-base
MC_DOG_DROP_TAG = "football dog the re-based check drops (own read over, studies under the price) (fade)"   # the rest:
#   91-182 -11.8% on 273 (train -8.7% / held -13.2%, 0 of 4 up) - the dogs the old own read waved through


def money_check_tags(c, sports):
    """11/12 DAILY: the re-based football dog check's two halves (tracked; from sports.FOOTBALL_CHECK_FROM)."""
    try:
        if c.get("market") != "ml" or c.get("league") not in ("nfl", "ncaaf") or not c.get("dec") \
                or sports.pt_day(c) < sports.FOOTBALL_CHECK_FROM or c.get("trap") or c.get("edge_own") is None \
                or not 100 <= (c.get("odds") or 0) <= 350 or c["edge_own"] <= 0:
            return []
        return [MC_DOG_KEEP_TAG if sports.weighed_dog_beats(dict(c)) else MC_DOG_DROP_TAG]
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


CF4_FROM = "2026-11-13"     # 11/12 DAILY Q6 (results/studies/daily_1112/qs_box2.py): the tags log from the 11/13 game day
CF4_DOG_TAG = "college dog +100..+350 whose coach goes for it on 4th down 2+ a game"   # the team box 2021-26, 4th-down
#   tries a game this season (4+ games): the top third as a dog +9.7% on 647 vs every college dog -2.0% (train +3.8% 2 of
#   3 up vs -4.6%; held +14.9% on 342, 3 of 3 up - 2026 +20.0% on 116; z 1.7 / ~2.3 vs the base); the matchup version (1+
#   more a game than the opponent) +12.7% on 259. A LEAD - the board never reads it; judge at 50
CF4_FAV_TAG = "college favorite -150..-101 whose coach goes for it under 1.45 a game (fade)"   # the bottom third as a
#   favorite -16.7% on 142 (train -12.3% / held -22.5%, 0 of 3 train up), ATS -8.6% on 1,355 vs -4.7% - the mirror
CF4_HI, CF4_LO, CF4_MIN_GAMES = 2.0, 1.45, 4
_TEAMBOX = {}


def _fourth_tries(c, side):
    """4th-down tries a game this season for a college side (team box, finals before tonight; None under 4 games)."""
    team, rows = _season_before(dict(c, side=side))
    if not team or not rows:
        return None
    if "ncaaf" not in _TEAMBOX:
        import sports_roster as sr
        _TEAMBOX["ncaaf"] = {r["gid"]: r["teams"] for r in sr.team_rows("ncaaf") if r.get("teams")}
    box, tries, n = _TEAMBOX["ncaaf"], 0.0, 0
    for g in rows:
        st = (box.get(g.get("id")) or {}).get(team) or {}
        try:
            tries += float(str(st["fourthDownEff"]).split("-")[1])
            n += 1
        except (KeyError, IndexError, ValueError):
            continue
    return tries / n if n >= CF4_MIN_GAMES else None


def fourth_down_tags(c, sports):
    """11/12 DAILY Q6: the college 4th-down coach LEADS (tracked only, from CF4_FROM)."""
    try:
        if c.get("market") != "ml" or c.get("league") != "ncaaf" or sports.pt_day(c) < CF4_FROM \
                or c.get("side") not in ("home", "away"):
            return []
        o = c.get("odds") or 0
        if 100 <= o <= 350:
            x = _fourth_tries(c, c["side"])
            return [CF4_DOG_TAG] if x is not None and x >= CF4_HI else []
        if -150 <= o <= -101:
            x = _fourth_tries(c, c["side"])
            return [CF4_FAV_TAG] if x is not None and x <= CF4_LO else []
        return []
    except Exception:                                        # noqa: BLE001 - a lead never breaks the board
        return []


def load():
    try:
        return json.load(open(PATH))
    except (OSError, ValueError):
        return []


DOG_MAX = 350               # 11/3 daily check: a lead row only COUNTS at a price the engine could ever play - a dog to
FAV_MIN = -150              # +350 (sports.DAILY_DOG_MAX, every dog study's band) and, on the three sharp-money tags (any
SHARP_TAGS = ("money 10+ over tickets", "70%+ of tickets", "reverse line move to it")   # side, no study band of their
#   own), a favorite no shorter than -150 (sports.MAX_FAV). Before this the tracker logged every side on the slate: East
#   Texas A&M +5000 won on opening night 11/2 and put +50u on "money 10+ over tickets" in one game (+1.6% on 269 ->
#   +17.8% on 311 - inside the band it is 115-142 +3.8%), and the +1000..+5000 opening-night road dogs made "college hoops
#   road dog, games 1-3 (fade)" 4-58 -45u on a study whose cell was +100..+350 (inside the band: 3-5). A record the owner
#   judges at 50 / 100 has to be the study's band, so log and grade skip the rest (the rows stay - never deleted).


def counts(tag, odds):
    """Does a lead row at this price count toward the tag's record (the engine's playable band)?"""
    o = odds if odds is not None else 100
    if o > DOG_MAX:
        return False
    return not (tag in SHARP_TAGS and o < FAV_MIN)


def log(day_iso, cands, sports):
    """Add today's firing leads (once per game side per day - the first look the board run took)."""
    rows = load()
    have = {_key(r["day"], r["game_id"], r["side"], r.get("market")) for r in rows}
    added = 0
    daily_1228_stamp(cands, sports)                          # (12/28: which hockey dogs clear the gate today - the lead's stamp)
    for c in cands:
        key = _key(day_iso, c.get("game_id"), c.get("side"), c.get("market"))
        if key in have:
            continue
        tg = [t for t in tags(c, sports) if counts(t, c.get("odds"))]   # (11/3: only at a price the engine could play)
        if not tg:
            continue
        row = {"day": day_iso, "game_id": c["game_id"], "league": c.get("league"), "side": c.get("side"),
               "team": c.get("team"), "odds": c.get("odds"), "tags": tg}
        if c.get("market") == "spread":                      # (11/2: a spread lead grades against its line)
            row.update(market="spread", line=c.get("line"))
            if any(t in WONG_TAGS for t in tg):              # (11/11: a Wong teaser leg grades at its TEASED number)
                row["tease"] = WONG_TEASE
        rows.append(row)
        have.add(key)
        added += 1
    if added:
        with open(PATH + ".tmp", "w") as f:
            json.dump(rows, f)
        os.replace(PATH + ".tmp", PATH)
    return added


def grade(games):
    """Grade every logged row with a final score: per lead, W-L, units at 1u, ROI. Writes lead_record.json."""
    rec = {}
    for r in load():
        g = games.get(r["game_id"]) or {}
        if g.get("status") != "final":
            continue
        try:
            hs, as_ = float(g["home_score"]), float(g["away_score"])
        except (KeyError, ValueError, TypeError):
            continue
        m = None
        if r.get("market") == "spread":
            try:
                m = (hs - as_ if r["side"] == "home" else as_ - hs) + float(r["line"])
            except (KeyError, TypeError, ValueError):
                continue
            won = m > 0                                      # (a push grades nothing - skipped per tag below)
        elif hs == as_:
            continue
        else:
            won = (hs > as_) == (r["side"] == "home")
        o = r.get("odds") or 100
        net = (o / 100 if o > 0 else 100 / -o) if won else -1.0
        for t in r["tags"]:
            if not counts(t, o):                             # (11/3: a +5000 row never counts - the study's band)
                continue
            if t in WONG_TAGS and r.get("tease") and m is not None:   # 11/11: a Wong teaser LEG - graded at the teased
                mt = m + float(r["tease"])                   # number, paid as its share of a -120 two-team ticket (ROI
                if mt == 0:                                  # over zero = the leg rate beats what -120 needs)
                    continue
                x = rec.setdefault(t, {"w": 0, "l": 0, "units": 0.0})
                x["w" if mt > 0 else "l"] += 1
                x["units"] = round(x["units"] + (WONG_LEG_NET if mt > 0 else -1.0), 3)
                continue
            if m == 0:
                continue                                     # a push grades nothing
            x = rec.setdefault(t, {"w": 0, "l": 0, "units": 0.0})
            x["w" if won else "l"] += 1
            x["units"] = round(x["units"] + net, 3)
    for x in rec.values():
        n = x["w"] + x["l"]
        x["roi"] = round(x["units"] / n, 3) if n else 0.0
    with open(RECORD + ".tmp", "w") as f:
        json.dump(rec, f, indent=1, sort_keys=True)
    os.replace(RECORD + ".tmp", RECORD)
    return rec
