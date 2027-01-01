"""Quality gate for a reel (Gabriel, 8 Dec 2026: quality over quantity).

    python -m ber30.qa stories/<dir>/story.json        # after a build (uses work/timing.json if present)

Prints a scored report: BLOCKERS (fix before delivering), WARNINGS (fix unless there's a reason), and a 0-100 score.
A reel is ready to deliver at >= 85 with no blockers. build.py runs it automatically at the end.
"""
import glob, json, os, re, sys, datetime
from PIL import Image
from .common import ROOT

WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
BAIT = ["comment yes", "tag 3", "tag three", "tag a friend", "send this to", "share this", "smash", "like if", "drop a"]
DE_CHARS = re.compile(r"[äöüÄÖÜß]|straße|platz\b|bahnhof|markt\b|amt\b", re.I)

WHO_WITH = ("TOURIST VS LOCAL", "FREE BERLIN", "BEST OF BERLIN", "ONE STOP AWAY", "WEEKEND IN 30")

def _photo_meta(title):
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", title)[:120]
    for ext in (".jpg", ".jpeg", ".png", ".JPG", ".PNG"):
        p = os.path.join(ROOT, "assets", "photos", safe + ext)
        if os.path.exists(p): return p
    hits = glob.glob(os.path.join(ROOT, "assets", "photos", safe + ".*"))
    hits = [h for h in hits if not h.endswith(".json")]
    return hits[0] if hits else None

def recent_photos(story_path, days=14):
    base = os.path.dirname(os.path.abspath(story_path)); me = os.path.basename(base)
    try: d0 = datetime.date.fromisoformat(me[:10])
    except ValueError: d0 = datetime.date.today()
    used = {}
    for p in glob.glob(os.path.join(os.path.dirname(base), "*", "story.json")):
        name = os.path.basename(os.path.dirname(p))
        if name == me: continue
        try: d = datetime.date.fromisoformat(name[:10])
        except ValueError: continue
        if 0 <= (d0 - d).days <= days:
            try: st = json.load(open(p))
            except Exception: continue
            for sc in st.get("scenes", []):
                for k in ("photo", "video", "photo_b", "photo2"):
                    if sc.get(k): used.setdefault(sc[k], name)
    return used

def _drawings(st):
    """The drawn sets of a story; the club door counts per place, because the place changes with the story seed."""
    out = {}
    for k, sc in enumerate(st.get("scenes", [])):
        v = sc.get("toon")
        if not v: continue
        n = v.get("set")
        if n == "porta": n += ":" + (v.get("lloc") or ("mao" if v.get("wall") else ["mao", "contenidor", "formigo", "pati", "soterrani"][(int(st.get("seed", 0)) % 97 + int(v.get("var", 0))) % 5]))
        out.setdefault(n, k + 1)
    return out
def repeated_drawings(story_path, st, days=7):
    """31 Dec 2026 (Gabriel: "no sempre pillar coses tan semblants quan parles de festa"): the same drawn set in another reel of the 7 days before."""
    base = os.path.dirname(os.path.abspath(story_path)); me = os.path.basename(base); mine = _drawings(st); hit = {}
    try: d0 = datetime.date.fromisoformat(me[:10])
    except ValueError: return []
    for p in glob.glob(os.path.join(os.path.dirname(base), "*", "story.json")) if mine else []:
        n = os.path.basename(os.path.dirname(p))
        try:
            if n == me or not 0 <= (d0 - datetime.date.fromisoformat(n[:10])).days <= days: continue
            for q in _drawings(json.load(open(p))): hit.setdefault(q, []).append(n)
        except Exception: continue
    return [f"scene {k}: drawn set '{q}' was already in {len(hit[q])} reel(s) of the last {days} days ({', '.join(sorted(hit[q])[-2:])}). Pick another set, or another `lloc` for the club door" for q, k in mine.items() if q in hit]
def check(story_path):
    st = json.load(open(story_path)); sc = st["scenes"]; B, Wn, G = [], [], []   # blockers, warnings, good
    if st.get("date", os.path.basename(os.path.dirname(os.path.abspath(story_path)))[:10]) >= "2026-12-15":   # same defaults as build.py
        st.setdefault("hook_style", "full"); st.setdefault("scene_style", "full"); st.setdefault("loop", True)
        # Gabriel, 15 Dec 2026: no sudden zooms (no jump cuts, no hook snap-in, no punch-ins on beats); scene transitions stay
        st.setdefault("jumps", False); st.setdefault("snap", False); st.setdefault("punches", False)
    work = os.path.join(os.path.dirname(os.path.abspath(story_path)), "work", "timing.json")
    timing = json.load(open(work)) if os.path.exists(work) else None
    try:
        from .german import WORDS
    except Exception: WORDS = []
    known = {t.lower() for w in list(WORDS) + st.get("german", []) for t in re.split(r"[\s-]+", w) if t}

    # ---- structure
    new = st.get("one_shot") or st.get("board")                       # continuous-map and display reels (ber30/oneshot.py) have no hook / cta template
    if not new and sc[0]["visual"]["type"] != "hook": B.append("scene 1 is not a hook")
    if not new and sc[-1]["visual"]["type"] != "cta": B.append("last scene is not the cta ending")
    if not 6 <= len(sc) <= 9: Wn.append(f"{len(sc)} scenes (6-9 keeps a new visual every 2-4 s)")
    hk = sc[0]["visual"]; hw = sum(len(l.split()) for l in (sc[0].get("title") or {}).get("lines", [" ".join(map(str, r)) for b in (sc[0].get("board") or [])[:1] for r in b["rows"]])) if new else sum(len(l.split()) for l in hk.get("lines", []))
    # round 50 (87 reels): cover text of <= 4 words broke out 52% (21/40), 5-6 words 33%, 7+ words 18% (2/11, hold 40.5%)
    if hw > 6: Wn.append(f"cover text has {hw} words: 4 or fewer broke out 52%, 7+ only 18%. Keep the named thing + the price/twist")
    elif hw <= 4: G.append(f"short cover text ({hw} words)")
    if not st.get("teaser") and not new: Wn.append("no teaser (open loop)")
    # round 5 (19 Dec 2026, 87 reels matched to their stories): reels with 70-80 spoken words broke out 67% (n=6), 80-90 40%, 90+ 36%
    tw = sum(len(re.findall(r"\w+", s_.get("say", ""))) for s_ in sc)
    if tw > 88: Wn.append(f"{tw} spoken words: reels with 70-80 words broke out 67% vs 36% at 90+. Cut to ~80 (one fact per scene)")
    # round 440 (25 Dec 2026, 24 reels 19-24 Dec): the average viewer leaves at ~10 s (29% of a ~35 s reel), i.e. during scene 2.
    # Scene 2 as background (what the name means, a year, "classic", history) went with 4-7 s watch (Cinderella, Turkish breakfast,
    # Boxing Day, khachapuri); scene 2 with the news itself (the name + the fact/price/rule) with 9-18 s. Give the news in scene 2.
    if len(sc) > 1:
        s2_ = sc[1].get("say", "")
        if re.search(r"(?i)\bmeans\b|\bclassic\b|\bhistory\b|\bthe name\b|\btradition|\b(in|from|since) (eighteen|nineteen)|\bwas (built|founded|planned|invented)\b", s2_):
            Wn.append("scene 2 is background (meaning / history / 'classic'): viewers leave at ~10 s, and background scene 2s held 4-7 s "
                      "vs 9-18 s for the news. Put the name + the fact/price/rule in scene 2, background later or cut")
    # round 441: watch share fell with length: 37-42 s reels kept 10-24% of the reel (Berghain tickets the exception), 32-36 s 28-43%
    if tw > 84: G.append(f"{tw} words ≈ {round(tw / 2.3 + 5)} s: 32-36 s reels kept 28-43% of viewers' watch, 37-42 s mostly 10-24%. ~75-80 words is the sweet spot")
    # round 5: quiz scenes didn't help (49 reels with a guess broke out 33% vs 50% without; within 3-7 Dec 30% vs 39%)
    if sum(s_["visual"]["type"] == "guess" for s_ in sc):
        G.append("guess quiz: no lift in the data so far (33% vs 50% breakout): keep it only if the answer is a real surprise")
    if not new and len(sc) > 1 and sc[1]["visual"]["type"] == "headline":   # round 5: scene 2 as versus/split broke out 60-67%, as a headline 33%
        Wn.append("scene 2 is a plain headline: scene 2 as 'versus' or 'split' broke out 60-67% vs 33% for a headline. Show the comparison or the new fact")
    if "?" not in sc[-1].get("say", "") and not new: Wn.append("ending has no question tied to the hook")
    emos = [s.get("emotion") for s in sc]
    for k in range(1, len(sc)):
        if emos[k] and emos[k] == emos[k - 1]: Wn.append(f"scenes {k}+{k + 1}: same Bärli emotion '{emos[k]}' twice in a row")
    types = [s["visual"]["type"] for s in sc]
    for k in range(2, len(sc)):
        if not new and types[k] == types[k - 1] == types[k - 2] and not all(s.get("toon") for s in sc[k - 2:k + 1]): Wn.append(f"scenes {k - 1}-{k + 1}: three '{types[k]}' layouts in a row look repetitive")

    # ---- timing / pace
    if timing and len(timing) != len(sc):
        Wn.append(f"work/timing.json has {len(timing)} scenes, story has {len(sc)}: stale timing, run a --preview build"); timing = None
    if timing:
        T = timing[-1]["end"]
        if T > 38: Wn.append(f"voice runs {T:.1f}s: tighten to ~30-35 s")
        for k, seg in enumerate(timing):
            d = seg["end"] - seg["start"]; words = len(sc[k].get("say", "").split())
            if d > 0 and words / d > 3.9: Wn.append(f"scene {k + 1} speaks {words / d:.1f} words/s: too fast to follow")
        # v7 (19 Dec 2026): average watch is ~10 s of ~30 s and zooms are off (Gabriel), so a long scene needs a second picture
        still = [k + 1 for k, seg in enumerate(timing) if k > 0 and seg["end"] - seg["start"] > 3.6 and not sc[k].get("video") and not sc[k].get("toon") and not sc[k].get("map")
                 and not sc[k].get("photo_b") and sc[k]["visual"]["type"] not in ("map", "citymap", "guess", "split", "cta")]
        if still: Wn.append(f"scene(s) {', '.join(map(str, still))} hold one still for over 3.6 s: add a \"photo_b\" (second shot, soft cut mid-scene) or a \"video\"")
        nb = sum(1 for s_ in sc if s_.get("photo_b"))
        if nb: G.append(f"{nb} scene(s) with photo B")
        # round 443 (25 Dec 2026): 5.0-5.4 s hooks broke out (82 h party 14.8k, Renate, Dong Xuan, Tresor) while 3.8-4.5 s hooks flopped
        # as often: hook length is not the problem below ~5.6 s, the beat by ~2 s is what counts
        if timing[0]["end"] - timing[0]["start"] > (5.6 if st.get("hook_style") == "full" else 3.4): Wn.append("hook line takes too long to say (over ~5.6 s; keep the beat by ~2 s)")

    # ---- script rules
    for k, s in enumerate(sc):
        say = s.get("say", "")
        if re.search(r"\d", re.sub(r"\b[SU]\d{1,2}\b", "", say)): Wn.append(f"scene {k + 1}: digits in 'say' (spell numbers out)")
        low = say.lower()
        for wd in WEEKDAYS:
            if wd in low:
                MONTHS = r"(january|february|march|april|may|june|july|august|september|october|november|december)"
                sents = [x for x in re.split(r"(?<=[.?!:])\s", low) if wd in x]
                prev = low                                   # a date in the same sentence (or the scene) counts: "Monday, the eighth of March", "May Day is a Saturday"
                if not any(re.search(MONTHS, x) or re.search(r"\b(day|christmas|easter|eve)\b", x.replace(wd, "")) for x in sents):
                    Wn.append(f"scene {k + 1}: '{wd.title()}' without its date")
        for w in re.findall(r"[A-Za-zÄÖÜäöüß-]{4,}", say):
            if DE_CHARS.search(w) and w.lower() not in known and not any(w.lower().startswith(x) for x in known if len(x) > 5):
                Wn.append(f"scene {k + 1}: German word '{w}' not in german.WORDS: add it so it's pronounced in real German"); break
    txt = " ".join(s.get("say", "") + " " + s.get("show", "") for s in sc).lower() + " " + st.get("caption", {}).get("text", "").lower()
    for p in BAIT:
        if p in txt: B.append(f"engagement bait: '{p}'")

    # ---- images (Gabriel's rule + freshness + sharpness)
    used = recent_photos(story_path); seen = set()
    from . import dibuixos          # 1 Jan 2027 (Gabriel: every drawing must say "this is Berlin" at a glance)
    for k, s_ in enumerate(sc):
        if (s_.get("toon") or {}).get("set") in dibuixos.GENERIC: z = [q[0] for q in dibuixos.suggest(s_.get("say", "") + " " + s_.get("show", ""), 3)]; Wn.append(f"scene {k + 1}: the drawing '{s_['toon']['set']}' could be any city. " + (f"Try {', '.join(z)}" if z else "Use one that shows Berlin (python -m ber30.dibuixos)"))
    if any(s.get("toon") for s in sc) and not any(s.get("photo") for s in sc): B.append("illustrated reel without any real photo (Gabriel: about 20% real pictures)")
    for k, s in enumerate(sc):
        ph = s.get("photo")
        if not ph:
            if not s.get("toon") and not s.get("map") and s["visual"]["type"] != "citymap": B.append(f"scene {k + 1} has no real photo")   # drawn scenes (26 Dec 2026) only need photos somewhere in the reel, checked below
            continue
        loop_end = k == len(sc) - 1 and k > 0 and st.get("loop") and ph == sc[0].get("photo")   # loop: the ending shows the hook photo again on purpose
        if loop_end: G.append("loop: the ending returns to the hook photo"); continue
        if ph in seen: Wn.append(f"scene {k + 1}: same photo as an earlier scene")
        seen.add(ph)
        pb = s.get("photo_b")
        if pb:
            if pb in seen: Wn.append(f"scene {k + 1}: photo_b repeats a photo already shown")
            if pb in used: Wn.append(f"scene {k + 1}: photo_b already used in {used[pb]} (last 14 days)")
            seen.add(pb)
        if ph in used: Wn.append(f"scene {k + 1}: photo already used in {used[ph]} (last 14 days)")
        p = _photo_meta(ph)
        if not p: Wn.append(f"scene {k + 1}: photo not in assets/photos yet (bot must download it)")
        else:
            w, h = Image.open(p).size
            if min(w, h) < 700: Wn.append(f"scene {k + 1}: photo only {w}x{h}: will look soft full-screen")
        # 'where' labels are off by default (Gabriel, 8 Dec 2026: a wrong place label is worse than none)
    # round 4 (19 Dec 2026, 34 hooks matched to Metricool): video hooks held 46% at 3 s (median, n=13), still hooks 45% (n=21).
    # Motion alone doesn't stop the scroll; the subject does. So no warning for a still hook, only a note for a video one.
    if sc[0].get("video"): G.append("video hook")

    # ---- hook v4 (analytics pass, 13 Dec 2026: 63 reels in Metricool)
    say0 = sc[0].get("say", ""); first = re.split(r"(?<=[.?!…])\s", say0.strip())[0]
    if first.endswith("?") and not re.search(r"euro|€|\d", first, re.I):   # "Who is this for?" questions
        Wn.append(f"hook opens with an audience question ('{first}'): question-first hooks got median 169 views / 42% 3-s hold vs 382 / 47% "
                  "for a surprising statement. Say the surprising fact first (\"Locals pay €0 for this.\")")
    elif first.endswith("?"):   # round 4: price questions held 28-45% ("Twenty euros for this view?" 39.8%) vs 52-61% for the statement
        Wn.append(f"hook opens with a price question ('{first}'): the statement form held better (\"Tourists pay eighteen fifty for the Wall. "
                  "Locals pay zero.\" 60.1% vs price questions 28-45%). Say it as a fact")
    # listicle openers (14 Dec 2026 data): "Berlin's ten best Christmas markets" 23.5% hold / 3.7 s watch, "Three Christmas markets,
    # one train" 29.7%, vs one concrete surprise ("Berlin to Paris. No change of train." 64.7%, "€15 to get in here? Locals pay €0" 44.6%)
    if re.match(r"(?i)^(berlin's\s+)?(the\s+)?(top\s+)?(two|three|four|five|six|seven|eight|nine|ten|\d+)\s+(best\s+)?\w+", first.strip()):
        Wn.append(f"hook opens with a count ('{first}'): list openers held 24-30% at 3 s vs 45-65% for one concrete surprise. "
                  "Lead with the single most surprising item, then reveal the list (\"Berlin's best market costs €0.\")")
    if st.get("scene_style") == "full": G.append("look v5: full-bleed photos" + (" + jump cuts" if st.get("jumps") else ""))
    if len(sc) >= 8:   # 71 reels, 3-14 Dec 2026: <=7 scenes broke out 40% of the time, 8 scenes 12%, 9+ 0%
        Wn.append(f"{len(sc)} scenes: reels with 8+ scenes broke out 0-12% of the time vs ~40% at 6-7. Merge or cut scenes")
    # round 15 (87 reels): hooks whose first sentence names the season (Christmas, New Year's Eve, Silvester) held 40% vs 47.5% and broke
    # out 25% vs 46%: every account posts the season, so the word reads as "seen it". Lead with the concrete thing, the date comes second.
    if re.search(r"(?i)christmas|new year|silvester|weihnacht|xmas", first) and not re.search(__import__("ber30.hooks", fromlist=["NIGHT"]).NIGHT, first):
        Wn.append(f"hook's first sentence names the season ('{first}'): seasonal openers held 40% vs 47.5% and broke out 25% vs 46%. "
                  "Lead with the concrete thing (\"Berlin's shops close for four days.\"), put Christmas / New Year in sentence two")
    if re.search(r"(?i)christmas market|weihnachtsmarkt", say0):
        Wn.append("Christmas-market hook: 0 of 4 market reels broke out (saturated topic). Only with a truly new angle")
    Wn.extend(repeated_drawings(story_path, st))
    # v7 (19 Dec 2026): series fatigue guard. TOURIST vs LOCAL ran 12 episodes in ~10 days (still breaking out, but one remake flopped)
    ser = (st.get("series") or "").upper()
    if ser:
        base_ = os.path.dirname(os.path.abspath(story_path)); me_ = os.path.basename(base_)
        try:
            d0_ = datetime.date.fromisoformat(me_[:10]); same = 0
            for p_ in glob.glob(os.path.join(os.path.dirname(base_), "*", "story.json")):
                n_ = os.path.basename(os.path.dirname(p_))
                if n_ == me_ or n_[:10] == me_[:10] and n_ > me_: continue
                try: dd = datetime.date.fromisoformat(n_[:10])
                except ValueError: continue
                if 0 <= (d0_ - dd).days < 7:
                    try:
                        if (json.load(open(p_)).get("series") or "").upper() == ser: same += 1
                    except Exception: pass
            if same >= 3: G.append(f"series {ser}: {same} other episodes in the last 7 days. Rotate formats (~2-3 a week) so the format stays a surprise")
        except ValueError: pass
    # round 22: repeat guard. CLAUDE.md: never repeat a story or angle from the last 14 days. Compare the names in this hook with the
    # hooks + scene 2 of every story dated in the 14 days before (drafts included, like the photo check)
    try:
        base_ = os.path.dirname(os.path.abspath(story_path)); me_ = os.path.basename(base_); d0_ = datetime.date.fromisoformat(me_[:10])
        STOP_ = {"Berlin", "Berlin's", "Tourists", "Locals", "Germany", "Germans", "German", "Never", "Warning", "Every", "This", "That",
                 "There", "These", "Your", "Here's", "It's", "And", "But", "The", "From", "With", "Monday", "Tuesday", "Wednesday",
                 "Thursday", "Friday", "Saturday", "Sunday", "December", "January", "Christmas", "Part"}
        STOP_ |= {"Year", "Years", "Eve", "Germanys", "Berlins", "Locals"}
        def names_(t):   # capitalised words that don't start a sentence, possessive 's dropped
            t = re.sub(r"(^|[.?!…:]\s+)\S+", " ", t)
            return {re.sub(r"['’]s$", "", w.strip(".,?!:'’")) for w in re.findall(r"\b[A-ZÄÖÜ][\wäöüß'’-]{3,}", t)} - STOP_
        mine_ = names_(say0)
        hits_ = []
        for p_ in glob.glob(os.path.join(os.path.dirname(base_), "*", "story.json")):
            n_ = os.path.basename(os.path.dirname(p_))
            if n_ == me_: continue
            try: dd = datetime.date.fromisoformat(n_[:10])
            except ValueError: continue
            if not 0 <= (d0_ - dd).days <= 14: continue
            try: o_ = json.load(open(p_))["scenes"]
            except Exception: continue
            common = mine_ & names_(" ".join(x.get("say", "") for x in o_[:2]))
            if common: hits_.append(f"{n_} ({', '.join(sorted(common))})")
        if hits_: Wn.append("hook names something used in the last 14 days: " + "; ".join(hits_[:3]) + ". Check it's a new angle")
        # round 425 (25 Dec 2026): formula fatigue. "Berlin's best X isn't Y" opened 6 reels in 3 days and "...isn't Berghain" 3:
        # followers see the same sentence shape again and scroll on. Warn when this hook's template ran 2+ times in the 7 days around it.
        tpl_ = [(r"(?i)\bbest\b[^.]*\b(isn't|is not|aren't)\b", "Berlin's best X isn't Y"),
                (r"(?i)(isn't|not) berghain", "...isn't Berghain"), (r"(?i)^tourists pay", "Tourists pay X. Locals pay Y"),
                (r"(?i)^this berlin (club|party)", "This Berlin club/party..."), (r"(?i)^never\b", "Never...")]
        for rx_, lab_ in tpl_:
            if not re.search(rx_, say0): continue
            same_ = []
            for p_ in glob.glob(os.path.join(os.path.dirname(base_), "*", "story.json")):
                n_ = os.path.basename(os.path.dirname(p_))
                if n_ == me_: continue
                try: dd = datetime.date.fromisoformat(n_[:10])
                except ValueError: continue
                if abs((d0_ - dd).days) > 7: continue
                try: h_ = json.load(open(p_))["scenes"][0].get("say", "")
                except Exception: continue
                if re.search(rx_, h_): same_.append(n_)
            if len(same_) >= 2:
                Wn.append(f"hook formula '{lab_}' already opens {len(same_)} reels within 7 days ({', '.join(sorted(same_)[:3])}): "
                          "vary the sentence shape (a number, a 'never', an odd fact) so followers don't scroll past a pattern")
    except (ValueError, OSError): pass
    # round 34: cover variety. The last 14 hooks were all shock/euro + shake in the same corner: on the grid every cover looks alike
    try:
        sib_ = sorted(n for n in os.listdir(os.path.dirname(os.path.dirname(os.path.abspath(story_path))))
                      if n < os.path.basename(os.path.dirname(os.path.abspath(story_path))) and n[:4].isdigit())
        if sib_:
            prev_ = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(story_path))), sib_[-1], "story.json")))["scenes"][0]
            if (prev_.get("emotion"), prev_.get("move")) == (sc[0].get("emotion"), sc[0].get("move")):
                Wn.append(f"hook pose = previous reel ({sc[0].get('emotion')} + {sc[0].get('move')}): vary it so covers differ on the grid "
                          "(star, laugh, cool, wink, think · hop, dance, peek, bounce)")
    except (OSError, ValueError, KeyError, IndexError): pass
    hp_ = (sc[0].get("photo") or "").lower()
    # round 4: generic hook pictures held worst (shop interior 38.3%, escalator 44.5%, barista 44.9%, gift boxes 29.5%, home office 33.0%)
    if re.search(r"einkaufszentrum|shopping cent|\bmall\b|playce|rolltreppe|escalator|barista|espresso|coffee|gifts|home office|stock phot", hp_):
        # round 9: a note, not a warning. These hooks held less (29-45% at 3 s) but broke out 6 of 8 times on broad topics
        G.append("hook photo looks generic (shop interior, coffee, gift boxes, office): the named thing itself holds better at 3 s "
                 "(57-67% vs 29-45%), worth trying if one exists")
    if "logo" in hp_: Wn.append("hook photo looks like a logo: show the thing itself (the hill, the dish, the Wall), logos as main subject held worst")
    if st.get("hook_style") != "full": Wn.append("hook_style is not 'full' (real footage full-bleed + beat cut on the hook)")
    else:
        if not re.search(r"[.?!…:]\s+\S", say0.strip()) and not sc[0].get("beat"):
            Wn.append("hook has one sentence, so no beat: split the hook line in two (shot 1 → cut → shot 2 by ~2 s)")
        if not sc[0].get("cut") and not sc[0].get("toon"): Wn.append("hook has no 'cut' shot: the beat falls back to a punch-in of the same shot")
        if sc[0].get("visual", {}).get("lines2"): G.append("hook beat with second text")
    if timing and timing[0]["end"] - timing[0]["start"] > 3.0 and st.get("hook_style") != "full":
        Wn.append("hook shows one static picture for over 3 s: half the viewers decide in that window")
    nv = sum(1 for s in sc if s.get("video"))
    if nv: G.append(f"{nv} video scene(s)")

    # round 150: known fact traps (ber30/facts.py): out-of-date "facts" found during research
    try:
        from . import facts
        for msg, when in facts.traps(" ".join(s.get("say", "") + " " + s.get("show", "") for s in sc) + " " + st.get("caption", {}).get("text", "")):
            Wn.append(f"FACT TRAP (checked {when}): {msg}")
    except Exception: pass

    # round 300: multi-part reels (food Part 2 = the record): Part 1 must end by promising Part 2
    _p = st.get("part")
    if _p:
        pn, ptot = (_p, max(2, _p)) if isinstance(_p, int) else (int(_p[0]), int(_p[1]))
        if pn < ptot and "part" not in (sc[-1].get("say", "") + " " + sc[-2].get("say", "")).lower():
            Wn.append(f"Part {pn} of {ptot}: say what Part {pn + 1} brings in the last two scenes (\"Part two: the hidden ones.\")")
        elif pn < ptot: G.append(f"Part {pn} teases Part {pn + 1}")

    # ---- packaging (sends, saves, search)
    cap = st.get("caption", {})
    # round 104 (88 reels): send_to was never filled, so it only cost 3 points everywhere. What moves sends is a
    # "who with" line on a plan (friends / visitors / who are you taking): 1.0% sends vs 0.4% without.
    _all = " ".join(s.get("say", "") for s in sc) + " " + cap.get("text", "")
    if (st.get("topic") == "plans" or (st.get("series") or "").upper() in WHO_WITH) and not re.search(
            r"(?i)friend|together|mates|date night|your (crew|flatmates|family|partner)|visitors?|who are you taking", _all):
        Wn.append("no 'who with' line (friends / visitors / 'who are you taking?'): sends 1.0% with vs 0.4% without")
    elif st.get("topic") == "plans" or (st.get("series") or "").upper() in WHO_WITH: G.append("'who with' line (sends)")
    if not st.get("pinned_comment"): Wn.append("no pinned_comment")
    if not st.get("story_poll"): Wn.append("no story_poll")
    if "berlin" not in cap.get("text", "").split("\n")[0].lower(): Wn.append("caption line 1 lacks 'Berlin' (search)")
    if len(cap.get("hashtags", [])) > 5: Wn.append("more than 5 hashtags")
    # round 24: Gabriel (19 Dec 2026): tag the verified @accounts of places/venues/organisers in every caption
    ctext_ = cap.get("text", "")
    if (st.get("topic") in ("plans", "money") or (st.get("series") or "").upper() in ("BEST OF BERLIN", "TOURIST VS LOCAL", "FREE BERLIN")) \
            and not re.search(r"@(?!berlinin30)\w", ctext_):
        Wn.append("caption tags no @account: tag the verified Instagram handles of the places/venues named (Gabriel, 19 Dec 2026)")
    # round 24: Instagram search reads captions: line 2 should be the phrase people type ("Free things to do in Berlin")
    lines_ = [l for l in ctext_.split("\n") if l.strip()]
    if len(lines_) > 1 and "berlin" not in lines_[1].lower():
        Wn.append("caption line 2 has no search phrase: write what people would type, as a sentence (\"Free things to do in Berlin.\")")
    if not cap.get("alt_text"): Wn.append("no alt_text")
    if not st.get("sources"): B.append("no sources listed")

    # round 9 (87 reels): the QA score measures craft; the topic decides most of the rest. QA >= 90 broke out 79%, below 90 ~30%
    # whatever the score. Show the topic's track record so a weak topic is a conscious choice.
    try:   # round 19: the hook checker's score (ber30.hooks). In-sample: bottom third broke out 17%, top third 55-59%
        from . import hooks as _hooks
        hs_, hn_ = _hooks.rate(say0)
        G.append(f"hook checker {hs_}/100")
        if hs_ < 46: Wn.append(f"hook checker {hs_}/100 (bottom third broke out 17%): try `python -m ber30.hooks \"...\"` on 2-3 drafts")
    except Exception: pass
    # round 80 (Gabriel, 20 Dec 2026: "Bärli dresses for each video; adapt it to the particular video"): suggest a look that fits
    if not any(st.get(k) or any(x.get(k) for x in sc) for k in ("outfit", "prop")):
        ser_l = (st.get("series") or "").upper(); top_l = st.get("topic") or ""; txt_l = " ".join(x.get("say", "") for x in sc).lower()
        tip_ = ("chef + yum (food)" if ser_l == "BEST OF BERLIN" or re.search(r"restaurant|food|dish|eat|döner|curry", txt_l) else
                "detective + magnifier" if ser_l == "LOCALS DON'T TELL YOU" else
                "office + phone/book" if ser_l == "BUREAUCRACY HACKS" or top_l == "rules" else
                "nye/party + sparkler" if re.search(r"new year|silvester|party|club", txt_l) else
                "conductor + ticket (uniform + peaked cap)" if top_l == "transport" or re.search(r"u-bahn|s-bahn|train", txt_l) else
                "puffer + coffee" if re.search(r"winter|snow", txt_l) else
                "tourist look on the Selfie-Stick side, ticket/money prop" if ser_l == "TOURIST VS LOCAL" else
                "money / ticket / bag prop" if top_l == "money" else "an outfit or prop that fits the topic")
        try:
            from . import wardrobe; more_ = wardrobe.suggest(txt_l)
            if more_: tip_ = " / ".join(more_) + f" (or {tip_})"
        except Exception: pass
        Wn.append(f"Bärli wears nothing for this video: Gabriel wants him dressed for each reel (\"outfit\" / \"prop\"). Idea: {tip_}")
    else:
        G.append("Bärli dressed for the topic")
    # round 45 (16 full-style hooks): covers with a dark centre band (luminance < ~93) held 44.7% vs 58.8% and broke out 3/8 vs 8/8.
    # The build lifts dark hook shots from 21 Dec 2026 ("hook_lift"); this checks the cover.jpg that came out.
    try:
        cov_ = os.path.join(os.path.dirname(os.path.abspath(story_path)), "cover.jpg")
        if os.path.exists(cov_):
            from PIL import Image as _I
            import numpy as _np
            a_ = _np.asarray(_I.open(cov_).convert("L").resize((270, 480)), dtype=_np.float32)
            mid_ = float(a_[120:360].mean())
            if mid_ < 80: Wn.append(f"cover is dark (centre {mid_:.0f}/255; dark covers held ~45% vs ~59%): pick a brighter hook shot or set \"hook_lift\": 0.45")
            elif mid_ >= 93: G.append("bright cover")
    except Exception: pass
    ser_ = (st.get("series") or "").upper(); top_ = st.get("topic") or ""
    odds = SERIES_ODDS.get(ser_) or TOPIC_ODDS.get(top_)
    if odds: G.append(f"track record for {ser_ or top_}: {odds}")
    if ser_ in WEAK_SERIES or (not ser_ and top_ in WEAK_TOPICS):
        Wn.append(f"{ser_ or top_} reels rarely broke out ({odds}): only with a strong money or plan angle and a price/date on the hook")
    score = max(0, 100 - 15 * len(B) - 3 * len(Wn))
    return score, B, Wn, G

# round 6/9 data (87 reels, 3-19 Dec 2026): breakout rate (700+ views), sends and saves per view. Refresh with `python -m ber30.insights`.
SERIES_ODDS = {"FREE BERLIN": "83% broke out, sends 1.0%", "TOURIST VS LOCAL": "62% broke out, saves 1.2%",
               "BEST OF BERLIN": "food: 3 of 4 broke out (all 3 since the v4 look, 1,300-2,500 views), sends 1.4%, saves 1.6%", "BUREAUCRACY HACKS": "33% broke out, sends 0.2%",
               "LOCALS DON'T TELL YOU": "25% broke out, but the most follows", "WTF GERMANY": "38% broke out, sends 0.1%",
               "SURVIVAL GERMAN": "20% broke out, 0 sends", "ONE STOP AWAY": "1 of 3 broke out", "RENT WATCH": "0 of 1 broke out"}
TOPIC_ODDS = {"plans": "62% broke out", "money": "48% broke out", "city": "38% broke out", "wtf": "33% broke out",
              "transport": "27% broke out", "rules": "25% broke out, ~0 sends", "housing": "20% broke out, ~0 sends"}
WEAK_SERIES = {"SURVIVAL GERMAN", "RENT WATCH"}
WEAK_TOPICS = {"rules", "housing"}

def report(story_path):
    score, B, Wn, G = check(story_path)
    print(f"QUALITY {score}/100 " + ("✔ ready" if score >= 85 and not B else "✘ not ready"))
    for x in B: print("   BLOCKER " + x)
    for x in Wn: print("   ! " + x)
    if G: print("   + " + ", ".join(G))
    return score, B

if __name__ == "__main__":
    report(sys.argv[1])
