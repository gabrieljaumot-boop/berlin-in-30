"""Known fact traps: things that sound true about Berlin but were wrong or unverified when we checked.

Used by `ber30.ideas` (warns on an idea) and `ber30.qa` (warns on a story's say/caption). Add a line whenever research
finds a popular "fact" that is out of date, so no later reel repeats it. Each entry: (regex, what we found, when).
"""
import re

TRAPS = [
    (r"museum\s*s?sonntag|free museum sunday|first sunday.{0,30}free|free.{0,30}first sunday",
     "Berlin's Museumssonntag (free first Sunday) ended: last one 1 Dec 2024, no relaunch planned (checked 20 Dec 2026). "
     "Still free: Jewish Museum core exhibition, Topographie des Terrors, under-18s at the Staatliche Museen", "2026-12-20"),
    (r"hamburger bahnhof.{0,40}(free|thursday)", "Hamburger Bahnhof's free first-Thursday evening is gone (checked 20 Dec 2026)", "2026-12-20"),
    (r"sanssouci.{0,60}(free|zero|€0)|(free|zero|€0).{0,60}sanssouci",
     "Park Sanssouci entry fee: a 3-year pilot was proposed (annual pass €20), not confirmed when checked 20 Dec 2026: verify before saying the park is free or paid", "2026-12-20"),
    (r"berghain.{0,40}door only|door only.{0,40}berghain", "Berghain 'door only' is not verified (resale tickets exist): don't claim it", "2026-12-19"),
    (r"single ticket (now )?(costs more|goes up|rises|gets (more )?expensive)", "VBB 2027: the AB single ticket stays €4.00; the 4-trip ticket (€13.20), monthly AB (€84.30) and Deutschlandticket (€66.80) go up", "2026-12-20"),
    (r"ber runway|book.{0,20}security slot|security.{0,20}(slot|booking)", "BER Runway (free booked security slot) ended 26 May 2026 (checked 1 Jan 2027)", "2027-01-01"),
    (r"kulturpass", "KulturPass (EUR100 for 18-year-olds) was being wound down in 2025 (access only until 30 Nov per reports): check it exists before mentioning it", "2026-12-21"),
    (r"classic ?card", "ClassicCard (checked 21 Dec 2026, komische-oper-berlin.de): under 30, EUR28/year, advance EUR18 opera/ballet, EUR16 concerts; "
     "last minute (from 2 h before) EUR13 / EUR11; 11 Berlin houses incl. Staatsoper. Fine to use, re-check prices", "2026-12-21"),
    (r"(rathaus|town hall).{0,40}kreuzberg.{0,60}(canteen|kantine)|(canteen|kantine).{0,60}(rathaus|town hall).{0,20}kreuzberg",
     "Rathaus Kreuzberg's 10th-floor canteen is listed as permanently closed (checked 25 Dec 2026)", "2026-12-25"),
    (r"letzten instanz.{0,120}(beleidigungsklage|zeugen-?aussage|legal names)",
     "Zur letzten Instanz: the dishes with court names are not on the current menu extract (checked 25 Dec 2026)", "2026-12-25"),
]


def traps(text):
    """List of (what we found, checked date) for every trap the text touches."""
    t = text.lower()
    return [(msg, when) for rx, msg, when in TRAPS if re.search(rx, t)]
