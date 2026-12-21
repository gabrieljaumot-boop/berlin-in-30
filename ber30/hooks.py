"""Hook checker: rate a hook line in a second, before writing the whole story.

Usage:
    python -m ber30.hooks "Tourists pay eighteen fifty for the Wall. Locals pay zero."
    python -m ber30.hooks stories/<dir>/story.json        # checks scene 1's say
    python -m ber30.hooks --test                         # how well the rules ranked the past hooks

Rules come from 87 reels (3-19 Dec 2026) matched to their 3-second hold and breakout in Metricool (rounds 1-15 of the
growth analysis, see CLAUDE.md). The score is a guide for choosing between hook drafts, not a promise.
"""
import json, re, sys

SEASON = r"(?i)christmas|new year|silvester|weihnacht|xmas|advent"
# round 400 (21 Dec 2026): NYE club reels broke out 4 of 5 (82 h party 11.2k views, 384 shares) even with the season in sentence 1
NIGHT = r"(?i)\b(club|clubs|party|parties|rave|techno|klubnacht|dj|dance floor|berghain|tresor|kater|renate)\b"


def first_sentence(say):
    return re.split(r"(?<=[.?!…])\s", say.strip())[0]


def rate(say):
    """Return (score 0-100, list of (sign, note))."""
    say = say.strip(); first = first_sentence(say); fw = len(re.findall(r"[\w€'-]+", first))
    notes, s = [], 50
    def add(d, msg): nonlocal s; s += d; notes.append(("+" if d > 0 else "-", msg))
    if re.match(r"(?i)^tourists pay", say):
        add(12, "'Tourists pay X. Locals pay Y.' broke out 60% (n=10), held 52-61% with a named place")
    elif re.match(r"(?i)^(never|warning|don't)\b", first):
        add(10, "warning / 'never' statements broke out 50-60%")
    if first.endswith("?"):
        if re.search(r"(?i)euro|€|\d|zero|free", first): add(-10, "price question: held 28-45% vs 52-61% as a statement. Say it as a fact")
        else: add(-18, "audience question: broke out 19% (n=16), held 43%. Say the surprising fact instead")
    if re.match(r"(?i)^(berlin's\s+)?(the\s+)?(top\s+)?(two|three|four|five|six|seven|eight|nine|ten|\d+)\s+", first):
        add(-18, "count first: broke out 14% (n=7), held 39%. Lead with the single best item")
    if re.search(SEASON, first) and re.search(NIGHT, first):
        add(-3, "season in sentence 1, but the party IS the season: NYE club hooks broke out 2 of 3 (65% / 61% hold). Lead with the venue or the hours")
    elif re.search(SEASON, first):
        add(-12, "season in sentence 1: held 40% vs 47.5%, broke out 25% vs 46%. Put Christmas / New Year in sentence 2")
    if re.search(r"(?i)\b(is|are|isn't|aren't|costs?|pays?|runs?|lasts?|banned|closes?|shut)\b", first) and not first.endswith("?"):
        add(5, "plain statement of fact")
    if re.search(r"(?i)isn't|not|never|same|still|banned|only|zero|free|but", say):
        add(6, "contrast / surprise word (isn't, same, still, zero, banned...): the best holds had a twist")
    named = re.findall(r"\b(?!Berlin\b|Berlin's\b|Tourists\b|Locals\b|Germany\b|Germans\b|In\b|The\b|This\b|It's\b|Your\b|Never\b|Warning\b)[A-ZÄÖÜ][\wäöüß-]{2,}", first)
    concrete = re.search(r"(?i)\b(hill|wall|dome|dish|dosa|taco|bin|ticket|card|train|u-bahn|s-bahn|tower|palace|museum|lake|rink|doughnut|döner|party|club|beach|bakery|ferry|bus|flat|rent|shops?|library|concert|view)\b", say)
    if named or concrete: add(8, "names a concrete thing (place, dish, object): recognisable subjects held 57-67%")
    else: add(-6, "no concrete thing named: generic hooks held 38-45%. Name the place, dish or object")
    if fw > 10: add(-8, f"first sentence has {fw} words: keep it to ~9 (the beat should land by ~2 s)")
    elif fw <= 7: add(3, f"short first sentence ({fw} words)")
    if not re.search(r"[.?!…:]\s+\S", say): add(-6, "one sentence only: two sentences give the hook its beat (cut + second text)")
    if re.search(r"\d", say): add(-4, "digits in say: spell numbers out (the voice reads them better)")
    return max(0, min(100, s)), notes


def _test():
    import statistics as st
    try: R = json.load(open("/mnt/project-files/analytics/2026-12-19-reels-with-story-features.json"))
    except OSError: print("no analytics file"); return
    rows = []
    for x in R:
        try: say = json.load(open(f"stories/{x['name']}/story.json"))["scenes"][0]["say"]
        except Exception: continue
        rows.append((rate(say)[0], x["h"], x["v"] >= 700, say))
    rows.sort()
    q = len(rows) // 3
    for name, part in (("bottom third", rows[:q]), ("middle third", rows[q:-q]), ("top third", rows[-q:])):
        print(f"{name:13} score {part[0][0]:3}-{part[-1][0]:3}  hold {st.median([r[1] for r in part]):4.1f}%  "
              f"breakout {100 * sum(r[2] for r in part) / len(part):3.0f}%  (n={len(part)})")


def main():
    a = sys.argv[1:]
    if not a: print(__doc__); return
    if a[0] == "--test": _test(); return
    say = a[0]
    if say.endswith(".json"): say = json.load(open(say))["scenes"][0]["say"]
    score, notes = rate(say)
    print(f"HOOK {score}/100  \"{say}\"")
    for sign, n in notes: print(f"   {sign} {n}")


if __name__ == "__main__":
    main()
