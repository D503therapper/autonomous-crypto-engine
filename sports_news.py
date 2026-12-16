"""Team drama from the news: coach fired, suspensions, arrests, personal/family leave, deaths in the family,
trade requests, holdouts. ESPN's league news is scanned every run; each hit tags the team for DRAMA_DAYS.
There is no free news archive to learn these from, so they're used as rules: drama on the other side is a
reason for our pick; drama on our side means the engine wants twice the usual value.

PREGAME TALK (TALK_KINDS: contract-year / incentive talk, a publicly unhappy player or coach, guarantees and trash
talk, "must-win" quotes, rivalry-week talk, a coach on the hot seat) is tagged too, FORWARD ONLY: stored with
"talk": 1, never counted as drama, never a pick's reason and never a number. Posted legs carry the tags so the
self-check can grade them once enough picks have them (report only until then)."""
import json
import os
import re
import time
import urllib.request
from datetime import datetime, timedelta, timezone

import sports_data as sd

NEWS = "https://site.api.espn.com/apis/site/v2/sports/{path}/news?limit=100"
PATH = os.path.join(sd.DATA, "news.json")
DRAMA_DAYS = 10
KINDS = [   # (kind, pattern) - checked on the headline + description
    ("coach fired", r"\b(fire[sd]?|firing|dismiss(ed|es)?|part(s|ed)? ways with)\b.*\b(coach|manager|coordinator|oc|dc|hc)\b|\binterim (head )?coach\b"),
    ("suspension", r"\bsuspen(d|ded|ds|sion|sions)\b"),   # (11/11: 'suspend(ed|s|sion)?' never matched the word "suspension")
    ("legal trouble", r"\barrest(ed)?\b|\bcharged\b|\bindict(ed|ment)\b|\bdomestic\b"),
    ("family/personal", r"\bpersonal (reasons|matter)\b|\bleave of absence\b|\bbereavement\b|\bfamily (matter|emergency)\b|"
                        r"\b(passed away|died|death of)\b"),
    ("illness", r"\billness\b|\bflu\b|\bhospitali[sz]ed\b|\bvirus\b"),
    ("relationship drama", r"\bdivorc(e|ed|ing)\b|\bsplit (from|with)\b|\bbr(eak|oke) ?up\b|\bseparat(ed|ion) from\b|"
                           r"\bcustody\b|\bex-(wife|girlfriend|fiancee?)\b"),
    ("new baby", r"\bbirth of (his|their)\b|\bwelcome[sd]? (a |their )?(baby|son|daughter)\b|\bpaternity\b"),
    ("trade drama", r"\btrade request\b|\brequest(s|ed)? (a )?trade\b|\bhold ?out\b|\bdemand(s|ed)? (a )?trade\b"),
]
TALK_KINDS = [   # forward-only pregame talk - display + self-check grading only, never the numbers until proven
    ("contract year", r"\bcontract year\b|\bincentives?\b|\bextension talks?\b|\bplaying for (a|his|her|their) "
                      r"(next )?(contract|deal)\b|\bpay ?day\b"),
    ("unhappy", r"\bunhappy\b|\bfrustrat(ed|ion)\b|\bdisgruntled\b|\bupset (with|about)\b|\bwants? out\b|"
                r"\bcall(s|ed)? out\b|\bblast(s|ed)\b|\bvent(s|ed)\b|\bdisappointed in\b"),
    ("trash talk", r"\bguarantee[sd]?\b|\btrash[- ]talk(ing)?\b|\bbulletin[- ]board\b|\bfire[sd]? back\b|"
                   r"\btroll(s|ed)\b|\bwar of words\b|\bjab(s|bed)? at\b"),
    ("must-win", r"\bmust[- ]win\b|\bwin[- ]or[- ]go[- ]home\b|\bseason on the line\b|\bbacks? (are )?against the wall\b|"
                 r"\bdo[- ]or[- ]die\b"),
    ("rivalry week", r"\brivalry (week|game)\b|\bbad blood\b|\bhate each other\b|\bbragging rights\b"),
    ("hot seat", r"\bhot seat\b|\bjob security\b|\bjob (is )?(in jeopardy|on the line)\b|\bon thin ice\b"),
]


# 🎓 12/16 DAILY STUDIES - THE BOWL OPT-OUT (the owner, 12/16, on the South Alabama +154 Dog in the bowl in San Juan:
# players who sit a bowl for the draft / the transfer portal are on no injury report, so the engine can't see them).
# The study (results/studies/daily_1216/s_bowl.py - the box scores we hold, nearly all the 2023-25 bowls): a team's QB sits a bowl 20.8% of the time
# against 12.1% of ordinary weeks, its lead back 18.4% against 7.3%, a top-2 catcher 19.7% against 11.2% - and the
# bowl side missing clearly MORE of its regulars won 14 of 47 where THE CLOSE expected 20.3 (ATS 19 of 47) while the
# same read on 431 ordinary-week sides is at its price (179 against 175.4): a bowl sit-out is NOT all in the closing
# number. So the news is worth reading. FACTS AND FLAGS ONLY: a college football headline that says a man opts out /
# enters the portal / declares for the draft / will miss the bowl is kept under its team ("bowl:<team id>" - its own
# key, so the drama / talk / totals readers never see it) for BOWL_DAYS days, and the pre-post check NAMES it on a
# bowl pick (sports.pick_checks "bowl_news" - a note in the run log and pick_check.json: never a pick held, a price,
# a size, a read or a card line). ESPN's news feed, the plain request the engine already makes. Written without a live
# payload (the sandbox can't reach ESPN) - the first "bowl_news" note in run.log is the check. False = off.
BOWL_NEWS = True
BOWL_DAYS = 30
_OPT_OUT = re.compile(
    r"\bopt(?:s|ed|ing)?[ -]out\b|\bopt-outs?\b|"
    r"\b(?:enter(?:s|ed|ing)?|into|hits?|headed to|in) (?:the )?(?:ncaa )?(?:transfer )?portal\b|\bto transfer\b|"
    r"\bdeclar(?:es|ed|ing) for (?:the )?(?:\d{4} )?(?:nfl )?draft\b|\b(?:enter(?:s|ed|ing)?|headed to) (?:the )?(?:\d{4} )?nfl draft\b|"
    r"\b(?:skip(?:s|ping)?|sit(?:s|ting)? out|miss(?:es|ing)?|won'?t play in|will not play in|out for|ruled out (?:of|for))\b"
    r"[^.]{0,40}\b(?:bowl|playoff)\b", re.I)
_OPT_NOT = re.compile(   # a league round-up, or a man ARRIVING (next season's roster) - never this bowl's sit-out
    r"\btracker\b|\brank(?:s|ed|ing|ings)\b|\btop \d+\b|\bbest available\b|\bwindow\b|\bwinners\b|\bwhat to know\b|"
    r"\bbiggest\b|\bcommit(?:s|ted|ment)? to\b|\btransfer(?:s|red|ring)? to\b|\blands?\b|\bsigns? with\b|\bpledges?\b|"
    r"\bwill play in\b|\bto play in\b|\bwon'?t opt\b|\bnot opt(?:ing)?\b|\bwithdraw(?:s|n)? from (?:the )?portal\b|"
    r"\breturn(?:s|ing)? (?:to|for)\b", re.I)


def opt_out(headline):
    """🎓 Does this college football HEADLINE say a man is sitting the bowl / leaving ("opts out", "enters the transfer
    portal", "declares for the NFL draft", "will miss the ... Bowl")? -> "opt-out" | "portal" | "draft" | "out" | None.
    Off the headline alone (the line a note shows); a round-up, a ranking or a man arriving = None."""
    h = str(headline or "")
    m = _OPT_OUT.search(h)
    if not m or _OPT_NOT.search(h):
        return None
    w = m.group(0).lower()
    return "opt-out" if "opt" in w else "portal" if ("portal" in w or "transfer" in w) else "draft" if "draft" in w else "out"


def bowl_news(news, team_id, name=None, others=(), today=None, days=BOWL_DAYS):
    """🎓 The opt-out / portal / draft headlines on file for a college football team from the last `days` days, newest
    first, one per headline. With the team's `name` only a headline that is ABOUT this team (about). A flag for the
    pre-post check - never drama, never a card line."""
    if not BOWL_NEWS:
        return []
    today = today or datetime.now(timezone.utc).date()
    cut = (today - timedelta(days=days)).isoformat()
    out, seen = [], set()
    for e in sorted((news or {}).get(f"bowl:{team_id}", []), key=lambda e: e.get("date") or "", reverse=True):
        h = str(e.get("headline") or "")
        if not e.get("opt") or (e.get("date") or "") < cut or h in seen or not opt_out(h):
            continue
        if name is not None and not about(h, name, others):
            continue
        seen.add(h)
        out.append(e)
    return out


def talk_kinds(text):
    """The pregame-talk tags a headline + description carries (forward only)."""
    t = text.lower()
    return [k for k, pat in TALK_KINDS if re.search(pat, t)]


def _teams(article):
    ids = set()
    for c in article.get("categories") or []:
        if c.get("type") == "team" or c.get("teamId") or c.get("team"):
            tid = c.get("teamId") or (c.get("team") or {}).get("id")
            if tid:
                ids.add(str(tid))
    return ids


# A death only counts as a team's drama when it's in a current player's / coach's family or a teammate (10/5, the owner:
# "🧯 The Stars dealing with some personal stuff" was Lyle Odelein, a retired defenseman, dying at 58 - and "Former
# Falcons C Jeff Van Note dies at 80" counted against the Falcons). An old player's obituary is nothing in today's room.
_DEATH = re.compile(r"\b(passed away|died|dies|death of)\b", re.I)
_FAMILY = re.compile(r"\b(mother|father|mom|dad|wife|husband|son|daughter|brother|sister|grand\w+|uncle|aunt|cousin|"
                     r"fianc[eé]e?|girlfriend|boyfriend|child|children|baby|family|teammate)\b", re.I)
_PERSONAL = re.compile(r"\bpersonal (reasons|matter)\b|\bleave of absence\b|\bbereavement\b|\bfamily (matter|emergency)\b",
                       re.I)


def obituary(text):
    """A death in the news that isn't in a current team member's family (a former player's obituary) - not drama."""
    t = str(text or "")
    return bool(_DEATH.search(t)) and not _FAMILY.search(t) and not _PERSONAL.search(t)


def classify(text):
    t = text.lower()
    return [k for k, pat in KINDS if re.search(pat, t) and not (k == "family/personal" and obituary(t))]


# 🔎 11/11 SWEEP - A DRAMA TAG HAS TO BE TRUE (the owner, 10/1: "never false information"). ESPN tags an article with
# EVERY team it touches and the kind was read off the headline + the description, so on 11/10 the Predators +114 floor
# play's only named reason was "opponent drama: suspension" on the KINGS - the headline: "Ottawa Senators F Hayden
# Hodgson suspended by NHL's Department of Player Safety" (the Kings were the other team in that game) - and the Celtics
# card carried "opponent drama: legal trouble" on the 76ers off "Man arrested on stalking charges at LeBron James' home";
# a 23-7 game recap was "coach fired" on both teams, a Hall of Famer in the hospital an "illness" on his old team, "back
# from suspension" a suspension. A floor play needs a named reason, so a false tag CHOSE a pick. Now: the kind has to
# read off the HEADLINE (the line the card can show), the story can't be one that's over (back from / reinstated /
# overturned), and - when the caller hands in the team's name - the headline has to NAME that team, first among the
# league's teams it names (the subject: "Hawks' Flemings suspended for elbowing Pelicans' McGowens" is the Hawks').
# Can't tell = no drama (unknown is never a reason).
_OVER = re.compile(r"\bback from\b|\breturn(s|ed|ing)?\b|\breinstat\w*|\boverturn\w*|\brescind\w*|\blifted\b|"
                   r"\bcleared\b|\bacquitt\w*|\bcharges dropped\b|\bwon'?t be suspended\b|\bavoids? suspension\b|"
                   r"\b(have|has|had) not\b|\b(haven|hasn|hadn|didn|isn|wasn)'?t\b|\bden(y|ies|ied)\b|\bno (trade|formal) request\b", re.I)
_ONE_GAME = re.compile(r"\b(1|one)[- ]game\b|\bfor (the |its |their |season )*opener\b|\bfor (the )?first half\b|"
                       r"\bfor (sunday|monday|tuesday|wednesday|thursday|friday|saturday)\b|\bfor (game|week) \d+\b", re.I)


def headline_kinds(headline):
    """The drama kinds the HEADLINE itself states (never the description - a passing mention there tagged game recaps),
    none when the story is over ("back from suspension", "reinstated")."""
    h = str(headline or "")
    return [] if _OVER.search(h) else classify(h)


# (12/11: the Rams' read carried "opponent drama: family/personal" a week on, off "Brock Purdy's ankle better as 49ers
#  list QB as questionable for personal reasons" (12/5) - Purdy started the Giants game the next day. A man LISTED for a
#  game for personal reasons is game news like an illness: stale once the team has played since. A death, a leave of
#  absence, a bereavement keep their DRAMA_DAYS.)
PERSONAL_ONE_GAME = True
_LISTED = re.compile(r"\b(questionable|doubtful|probable|game[- ]time|ruled out|inactive|won'?t play|will(?: not|n'?t) play|"
                     r"not travel(?:ing|s)?|miss(?:es|ing)?|sit(?:s|ting)? out|out (?:sunday|monday|thursday|saturday|"
                     r"friday|tonight|vs\.?|against|for (?:the |his |their )?game))\b", re.I)


def one_game(e):
    """A suspension for ONE game ("suspends X 1 game", "for opener") - game news: stale once the team has played since
    (sports.fresh_drama), like an illness. So is a man LISTED for a game for personal reasons (PERSONAL_ONE_GAME)."""
    h = str(e.get("headline") or "")
    if PERSONAL_ONE_GAME and e.get("kind") == "family/personal" and re.search(r"\bpersonal (reasons|matter)\b", h, re.I) \
            and _LISTED.search(h) and not re.search(r"\b(passed away|died|death of|bereavement|leave of absence)\b", h, re.I):
        return True
    return e.get("kind") == "suspension" and bool(_ONE_GAME.search(h))


def _alts(name):
    n = " ".join(str(name or "").split())
    out = [n] if len(n) >= 3 else []
    if n.endswith(" St"):
        out.append(n + "ate")                                # 'Florida St' - the headline says 'Florida State'
    return out


def _find(headline, name):
    """(position, end) of the team's name in the headline as its own word(s), case kept ('Wild', 'Stars', 'Kings' are
    words too; 'Kings' never matches 'Vikings', 'Stars' never 'All-Stars'), or None."""
    best = None
    for n in _alts(name):
        m = re.search(r"(?<![A-Za-z-])" + re.escape(n) + r"(?![A-Za-z])", str(headline or ""))
        if m and (best is None or (m.start(), -m.end()) < (best[0], -best[1])):
            best = (m.start(), m.end())
    return best


def about(headline, name, others=()):
    """Is this headline about THIS team? It names the team, the name isn't a piece of a longer team name sitting on the
    same words ('Texas' in 'Texas Tech'), and no other team of the league is named before it."""
    me = _find(headline, name)
    if me is None:
        return False
    mine = set(_alts(name))
    for o in others or ():
        if not o or o in mine:
            continue
        ot = _find(headline, o)
        if ot is None:
            continue
        if ot[0] <= me[0] and ot[1] >= me[1] and (ot[1] - ot[0]) > (me[1] - me[0]):
            return False                                     # our name is inside a longer team's name
        if me[0] <= ot[0] and me[1] >= ot[1]:
            continue                                         # theirs is inside ours ('Texas' in our 'Texas Tech')
        if ot[0] < me[0]:
            return False                                     # another team is the subject
    return True


def sync(budget_s=60):
    """Pull every league's news, tag teams with drama. Returns number of new tags."""
    now = datetime.now(timezone.utc)
    data = {}
    if os.path.exists(PATH):
        with open(PATH) as f:
            data = json.load(f)
    seen = {e["id"].split("|")[0] for evs in data.values() for e in evs}
    new = 0
    deadline = time.time() + budget_s
    for lg, (path, *_rest) in sd.LEAGUES.items():
        if time.time() > deadline:
            break
        try:
            with urllib.request.urlopen(NEWS.format(path=path), timeout=20) as r:
                arts = json.load(r).get("articles") or []
        except Exception as e:                              # noqa: BLE001
            sd.ERRORS.append(f"news {lg}: {str(e)[:100]}")
            continue
        for a in arts:
            aid = str(a.get("id") or a.get("headline"))
            if aid in seen:
                continue
            text = f'{a.get("headline", "")} {a.get("description", "")}'
            kinds, talk_ = headline_kinds(a.get("headline", "")), talk_kinds(text)   # (11/11: drama off the headline only)
            opt_ = opt_out(a.get("headline", "")) if (BOWL_NEWS and lg == "ncaaf") else None   # (🎓 12/16: its own key)
            if opt_:
                for tid in _teams(a):
                    data.setdefault(f"bowl:{tid}", []).append({
                        "id": f"{aid}|bowl", "kind": opt_, "opt": 1, "headline": (a.get("headline") or "")[:140],
                        "date": (a.get("published") or now.isoformat())[:10]})
                    new += 1
                seen.add(aid)
            if not kinds and not talk_:
                continue
            day = (a.get("published") or now.isoformat())[:10]
            for tid in _teams(a):
                if kinds:
                    data.setdefault(f"{lg}:{tid}", []).append({"id": aid, "kind": kinds[0], "date": day,
                                                              "headline": (a.get("headline") or "")[:140]})
                    new += 1
                for k in talk_:                                  # forward-only talk: its own entries, never drama
                    data.setdefault(f"{lg}:{tid}", []).append({"id": f"{aid}|{k}", "kind": k, "date": day, "talk": 1,
                                                              "headline": (a.get("headline") or "")[:140]})
                    new += 1
            seen.add(aid)
    cutoff = (now - timedelta(days=DRAMA_DAYS)).strftime("%Y-%m-%d")
    cut_b = (now - timedelta(days=BOWL_DAYS)).strftime("%Y-%m-%d")     # (🎓 a bowl sit-out is news for weeks, not days)
    data = {k: [e for e in v if e["date"] >= (cut_b if k.startswith("bowl:") else cutoff)] for k, v in data.items()}
    data = {k: v for k, v in data.items() if v}
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    with open(PATH, "w") as f:
        json.dump(data, f, indent=1, sort_keys=True)
    return new


def load():
    if os.path.exists(PATH):
        with open(PATH) as f:
            return json.load(f)
    return {}


def drama(news, league, team_id, name=None, others=()):
    """The team's recent drama events (newest first) - pregame talk is not drama. 11/11: only an event whose HEADLINE
    states its kind (headline_kinds); with the team's `name` (and the league's other team names in `others`) only a
    headline that is ABOUT this team (about) - ESPN tags every team an article touches."""
    return sorted((e for e in news.get(f"{league}:{team_id}", []) if not e.get("talk")
                   and not (e.get("kind") == "family/personal" and obituary(e.get("headline")))
                   and e.get("kind") in headline_kinds(e.get("headline"))
                   and (name is None or about(e.get("headline"), name, others))),
                  key=lambda e: e["date"], reverse=True)


# 📣 11/22 BOARD CHECK - CAMP TALK IS THE CAMP TALKING ABOUT THE GAME (the owner, 10/1: "never vague" / "never false
# information"). The 11/22 Panthers -145 Lock card carried '📣 Out of the Ravens' camp this week: "Carmelo Anthony calls
# out Ravens' Humphrey over Baltimore 'criminals' remark"' - a retired NBA player's comment about a Raven's off-field
# remark: not out of the Ravens' camp and nothing about the matchup. The file held more of it: "Raiders' Mark Davis
# unhappy with 'unfair' image of his father in 'Madden' movie", "Georgia AG asks SEC to take action against LSU's
# 'contempt for the rules'" (tagged "unhappy" off the DESCRIPTION, on 14 teams), "Nebraska ends 31-game losing streak ..."
# (the same), the weekly "... tops college football Week 11 trolls" round-ups. A talk line now stands only when:
# the kind reads off the HEADLINE itself (the line the card shows - the 11/11 drama rule), the headline names the team,
# the team is not the TARGET of somebody else's words ("X calls out Ravens' Y", "jab at SMU"), the story isn't
# off the field (a movie, politics, a city's crime) and it isn't a league round-up. Can't tell = no line.
_TALK_AT = (r"(?:calls? out|called out|blasts?|blasted|rips?|ripped|slams?|slammed|jabs? at|jabbed at|trolls?|trolled|"
            r"pokes? fun at|poked fun at|fires? back at|fired back at|takes? (?:a )?(?:shot|aim|jab) at|goes after|"
            r"went after|criticiz\w+|mocks?|mocked)")
_OFF_FIELD = re.compile(r"\b(movie|film|documentary|tv show|podcast|commercial|video game|album|rapper|politic\w*|"
                        r"election|mayor|governor|attorney general|senator|congress\w*|lawmakers?|white house|"
                        r"criminals?|crime|city council|waiver approved)\b|\bAG\b|'Madden'", re.I)
_ROUND_UP = re.compile(r"\btrolls\b|\bto headline\b|\banger index\b|\bblock party\b|\bpower rankings\b|"
                       r"\btakeaways\b|\bwinners and losers\b|\bthings (we|to)\b|\bweek \d+ \w+s\b", re.I)


def camp_talk(headline, kind, name, others=(), need_name=True):
    """Is this pregame-talk headline really talk out of THIS team's camp about football / the game? (see above)"""
    h = str(headline or "")
    if not h or kind not in talk_kinds(h):
        return False                                         # the kind was only in the description: the card can't show it
    me = _find(h, name)
    if (me is None and need_name) or (others and not about(h, name, others)):
        return False                                         # never names the team / another team is the subject
    if _OFF_FIELD.search(h) or _ROUND_UP.search(h):
        return False
    for n in _alts(name):                                    # the team is who the words are aimed AT, not who's talking
        if re.search(_TALK_AT + r"\s+(?:the\s+)?" + re.escape(n) + r"(?![A-Za-z])", h, re.I):
            return False
    return True


def talk(news, league, team_id, days=4, today=None, name=None, others=()):
    """The team's pregame talk from the last few days (newest first, one per kind) - display / self-check only. With
    the team's `name` only real camp talk counts (camp_talk, 11/22) - a filtered headline never hides an older true one."""
    today = today or datetime.now(timezone.utc).date()
    cut = (today - timedelta(days=days)).isoformat()
    out, kinds = [], set()
    for e in sorted(news.get(f"{league}:{team_id}", []), key=lambda e: e["date"], reverse=True):
        if name is not None and e.get("talk") and not camp_talk(e.get("headline"), e.get("kind"), name, others):
            continue
        if e.get("talk") and e["date"] >= cut and e["kind"] not in kinds:
            kinds.add(e["kind"])
            out.append(e)
    return out
