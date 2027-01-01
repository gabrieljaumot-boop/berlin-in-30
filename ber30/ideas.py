"""Idea check: score a reel idea BEFORE researching and writing it (round 58, 20 Dec 2026).

Usage:
    python -m ber30.ideas "Tourists pay ten euros for the Teufelsberg. Locals pay zero." --series "TOURIST vs LOCAL" --topic plans
    python -m ber30.ideas ideas.txt          # one idea per line:  hook | series | topic | kind   (the last three optional)

kind (1 Jan 2027, 78 reels of 18-31 Dec, confirmed on 43 of Bcnin30) is now the strongest signal. Pick the honest one:
    how      = the viewer can DO something after it: get in, get home, which ticket, which route, which hour, what to do when it goes wrong
    portrait = one venue / one party / one person described        food = one dish or restaurant
    price    = paid vs free sight       culture = history, tradition, trivia       list = several clubs or places in a row
A portrait idea is not lost: turn it into a how ("how to get into X after 4 am").

It combines what decided breakouts in 87 reels (3-19 Dec 2026): the topic/series track record (the biggest factor),
the hook checker (ber30.hooks), and a repeat check against the stories of the last 14 days. Output: a tier
(A = make it, B = make it if the picture is strong, C = only with a money/plan angle) and what to fix.
"""
import datetime, glob, json, os, re, sys

from . import hooks, facts
from .common import ROOT

# breakout rate (700+ views) per series / topic, rounds 6+9 (same data as qa.SERIES_ODDS)
SERIES_RATE = {"FREE BERLIN": 83, "TOURIST VS LOCAL": 62, "BEST OF BERLIN": 75, "WTF GERMANY": 38, "BUREAUCRACY HACKS": 33,
               "ONE STOP AWAY": 33, "LOCALS DON'T TELL YOU": 25, "SURVIVAL GERMAN": 20, "RENT WATCH": 0}
TOPIC_RATE = {"plans": 62, "money": 48, "city": 38, "wtf": 33, "news": 33, "transport": 27, "rules": 25, "housing": 20}
# round 400 (21 Dec 2026): Berlin nightlife (named club + hours / door / re-entry) broke out 4 of 5, sends up to 3.4%
NIGHT_RATE = 80
# share of reels above 2,000 reached accounts per kind (18-31 Dec 2026): how 12 of 21, portrait 1 of 18, food 3 of 16, price 0 of 4, culture 0 of 8, list 1 of 4. Small groups are pulled towards the average (22 %).
KIND_RATE = {"how": 52, "portrait": 11, "food": 19, "price": 15, "culture": 9, "list": 23}
FOLLOWS = {"LOCALS DON'T TELL YOU"}       # weaker reach but 7-8 follows per 1,000 views (vs ~2 for tourist sights)


def recent_names(days=14, today=None):
    today = today or datetime.date.today(); out = {}
    for p in glob.glob(os.path.join(ROOT, "stories", "*", "story.json")):
        n = os.path.basename(os.path.dirname(p))
        try: d = datetime.date.fromisoformat(n[:10])
        except ValueError: continue
        if abs((today - d).days) > days: continue
        try: sc = json.load(open(p))["scenes"]
        except Exception: continue
        for w in names(" ".join(x.get("say", "") for x in sc[:2])):
            out.setdefault(w, n)
    return out


STOP = {"Berlin", "Tourists", "Locals", "Germany", "Germans", "German", "Never", "Warning", "Every", "This", "That", "There",
        "These", "Your", "Here", "And", "But", "The", "From", "With", "Christmas", "Part", "Year", "Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday", "Saturday", "Sunday", "December", "January", "What", "When", "Free", "Only", "Berliner", "Berliners",
        "Kiez", "Your", "Tourist", "Local", "Eve", "Years", "Germany's", "Berlin's", "Since", "Here's", "It's", "One", "Twenty"}


def names(t):
    """Capitalised words that don't start a sentence (same rule as the QA repeat guard), possessive 's dropped."""
    t = re.sub(r"(^|[.?!…:]\s+)\S+", " ", t)
    return {re.sub(r"['’]s$", "", w.strip(".,?!:'’")) for w in re.findall(r"\b[A-ZÄÖÜ][\wäöüß'’-]{3,}", t)} - STOP


def check(hook, series="", topic="", today=None, kind=""):
    hs, notes = hooks.rate(hook)
    ser = series.upper().strip(); top = topic.lower().strip()
    rate = SERIES_RATE.get(ser, TOPIC_RATE.get(top, 35))
    night = bool(re.search(hooks.NIGHT, hook))
    if night: rate = max(rate, NIGHT_RATE)
    # topic decides most (round 9), the hook adds or takes away
    score = round(0.6 * rate + 0.4 * hs); kind = kind.lower().strip()
    if kind in KIND_RATE: score = round(0.25 * rate + 0.25 * hs + 0.5 * min(100, KIND_RATE[kind] * 1.6))      # kind decides most since 18 Dec
    rec = recent_names(today=today)
    # the hook's own first word counts too (it is often the named thing: "Bleigießen is banned.")
    mine = names(hook) | ({re.sub(r"['’]s$", "", hook.split()[0])} - STOP if hook.split() and hook[0].isupper() else set())
    reps = sorted({f"{w} ({rec[w]})" for w in mine if w in rec})
    fix = [m for s_, m in notes if s_ == "-"]
    if not kind: fix.append("no kind given: add how / portrait / food / price / culture / list (the strongest signal we have)")
    if kind in ("portrait", "culture"): fix.append("turn it into a HOW: what can the viewer do with it tonight? (how 12 of 21 above 2,000, portrait 1 of 18, culture 0 of 8)")
    if re.match(r"(?i)this berlin", hook): fix.append("'This Berlin ...' opening: 2 of 18 above 2,000, other openings 15 of 78. Start with the viewer's situation")
    if reps: fix.append("already used in the last 14 days: " + ", ".join(reps)); score -= 15 if not kind == "how" else 6
    for msg, when in facts.traps(hook): fix.append("FACT TRAP: " + msg)
    tier = "A" if score >= 60 else "B" if score >= 48 else "C"
    extra = " (but the best follows)" if ser in FOLLOWS else ""
    label = ("nightlife (named club)" if night else (ser or top or "no series/topic")) + (f" · kind {kind}" if kind else "")
    return dict(tier=tier, score=score, hook=hs, track=f"{label}: {rate}% broke out{extra}", fix=fix)


def main(argv):
    if not argv: print(__doc__); return
    if os.path.exists(argv[0]):
        items = [[x.strip() for x in l.split("|")] for l in open(argv[0]) if l.strip() and not l.startswith("#")]
    else:
        g = lambda k: argv[argv.index(k) + 1] if k in argv else ""
        items = [[argv[0], g("--series"), g("--topic"), g("--kind")]]
    res = []
    for it in items:
        it += [""] * (4 - len(it)); r = check(*it[:3], kind=it[3]); res.append((r["score"], it[0], r))
    for sc, h, r in sorted(res, key=lambda x: -x[0]):
        print(f"{r['tier']} {sc:3d}  {h}\n       {r['track']} · hook {r['hook']}/100")
        for f in r["fix"]: print(f"       - {f}")


if __name__ == "__main__":
    main(sys.argv[1:])
