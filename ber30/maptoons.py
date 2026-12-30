"""Drawn scenes for the "541 targets" map check (29 Dec 2026). The map on the phone is INVENTED on purpose: no real streets, names or places, so it can never point at anybody."""
import functools, math, random
from .common import W, H, clamp, ease_out, ease_back, prog
from .toonkit import *
from .toonparts import *
from . import decor

PIN = [(236, 62, 58), (255, 150, 50), (255, 206, 60), (150, 90, 240), (246, 244, 250)]
SW, SH = 450, 660
@functools.lru_cache(2)
def _streets(seed=4):
    """An invented city: a ring, a river and random streets."""
    def d(q):
        r = random.Random(seed); q.rr(0, 0, SW, SH, 0, grad(0, SH, (112, 128, 206), (78, 84, 164)), None)
        for _ in range(16): x, y = r.random() * SW, r.random() * SH; q.rr(x, y, x + 50 + 70 * r.random(), y + 40 + 60 * r.random(), 12, (104, 176, 150) if r.random() < .35 else (128, 138, 214), None)
        for k in range(15): a = r.random() * math.pi; x, y = r.random() * SW, r.random() * SH; q.line([(x - 700 * math.cos(a), y - 700 * math.sin(a)), (x + 700 * math.cos(a), y + 700 * math.sin(a))], (206, 214, 250), 4 if k % 3 else 9, .8)
        q.curve([(-20, 180), (120, 250), (230, 220), (340, 330), (430, 320), (550, 430)], None, (120, 200, 250), 28); q.ell(SW / 2, SH / 2, 190, 170, None, (230, 234, 255), 7, a=.8)
    return layer(SW, SH, d)
@functools.lru_cache(2)
def _spots(n=64, seed=11):
    r = random.Random(seed); out = []
    while len(out) < n:
        x, y = clamp(r.gauss(.5, .24), .06, .94) * SW, clamp(r.gauss(.52, .24), .1, .95) * SH
        if all(math.hypot(x - a, y - b) > 34 for a, b in out): out.append((x, y))
    return sorted(out, key=lambda q: q[1])
def pin(p, x, y, s, c):
    p.path(spline([(x, y), (x - 15 * s, y - 24 * s), (x - 13 * s, y - 42 * s), (x, y - 50 * s), (x + 13 * s, y - 42 * s), (x + 15 * s, y - 24 * s)], True), c, ol(c), 3); p.ell(x, y - 33 * s, 5.5 * s, None, (30, 24, 50), None)
def screen(p, lt, t, all_in=False):
    p.image(_streets())
    for k, (x, y) in enumerate(_spots()):
        u = 1 if all_in or k % 2 else ease_back(prog(lt, .05 + .016 * ((k * 37) % 64), .28)); (pin(p, x, y - 4 * abs(math.sin(t * 2 + k)), .95 * u, PIN[(k * 7) % 5]) if u > .02 else None)
def post(p, lt, at):
    """An anonymous post: blank avatar, grey unreadable lines and one readable word."""
    p.rr(0, 0, SW, SH, 0, grad(0, SH, (250, 248, 252), (226, 224, 240)), None); p.ell(74, 104, 40, None, (150, 146, 176), (96, 92, 124), 5); p.text(74, 104, "?", 54, WHITE); p.text(252, 104, "ANONYMOUS", 52, (60, 54, 90), max_w=250)
    for k in range(9):
        y = 190 + 32 * k + (150 if k > 2 else 0); w = (380, 350, 372, 366, 384, 330, 376, 352, 210)[k]; p.rr(34, y, 34 + w * ease_out(prog(lt, .1 + .07 * k, .35)), y + 15, 7, (176, 172, 198), None)
    k = ease_back(prog(lt, at, .3)) if lt >= at else 0
    if k > .01:
        with p.at(SW / 2, 352, k, rot=-3): p.rr(-196, -62, 196, 62, 12, (236, 52, 56), INK, 6); p.text(0, 0, '"CHAOS"', 96, WHITE, max_w=350)
def handset(p, lt, t, all_in=False, note=None):
    """A big phone, centre (0, 0), with the invented map on it."""
    p.rr(-SW / 2 - 26, -SH / 2 - 46, SW / 2 + 26, SH / 2 + 50, 52, (0, 0, 0), None, a=.5, blur=30); p.rr(-SW / 2 - 24, -SH / 2 - 50, SW / 2 + 24, SH / 2 + 46, 50, (28, 26, 40), INK, 8); p.rr(-SW / 2 - 14, -SH / 2 - 40, SW / 2 + 14, SH / 2 + 36, 42, None, (86, 82, 116), 4)
    with inside(p, soft([(-SW / 2, -SH / 2), (SW / 2, -SH / 2), (SW / 2, SH / 2), (-SW / 2, SH / 2)], 26)):
        with p.at(-SW / 2, -SH / 2): post(p, lt, note) if note is not None else screen(p, lt, t, all_in)
        p.poly([(-SW / 2, -SH / 2), (-40, -SH / 2), (-SW / 2, 120)], WHITE, None, a=.06)
    p.rr(-60, -SH / 2 - 32, 60, -SH / 2 - 12, 10, (10, 8, 18), None)
def stamp(p, x, y, txt, k, c=(236, 52, 56), rot=-9, size=104):
    if k <= .01: return
    with p.at(x, y, 1 + 1.1 * (1 - clamp(k)), rot=rot):
        w = p.text(0, 4000, txt, size) / 2 + 36; p.rr(-w, -size * .72, w, size * .72, 16, (255, 250, 240), c, 12); p.rr(-w + 15, -size * .72 + 15, w - 15, size * .72 - 15, 8, None, c, 4); p.text(0, 0, txt, size, c)
def lens(p, x, y, r, t):
    p.line([(x + r * .72, y + r * .72), (x + r * 1.75, y + r * 1.75)], INK, 50); p.line([(x + r * .74, y + r * .74), (x + r * 1.72, y + r * 1.72)], (150, 96, 60), 36)
    p.ell(x, y, r, None, (255, 252, 240), INK, 34, a=.96); p.ell(x, y, r, None, None, (240, 196, 80), 20); p.curve([(x - r * .62, y - r * .3), (x - r * .4, y - r * .6), (x - r * .1, y - r * .72)], None, WHITE, 12)

def mapafals(p, lt, dur, v, t, first):
    """mode "" (default): the phone with the pin map, a NO SOURCE stamp lands (`at`) · "lupa": a magnifier slides in and finds only a question mark (`at`) · "post": an anonymous post, the word CHAOS lands on it (`at`) · "amics": friends pass the phone on, one raises a hand and asks (`at`)."""
    m = v.get("mode", ""); at = v.get("at", 1.8); sky(p, 0); p.image(skyline(True, True), 0, 700, blur=(5, 5)); ground(p, 1236); decor.bokeh(p, t, 9)
    if m == "amics":
        q = pop(lt, at)
        for x, sd, fl in ((130, 4, False), (715, 13, True)): shadow(p, x, 1440, 80); person(p, x, 1440, 1.12, seed=sd, t=t, flip=fl, arms=(-50, 40), face="o" if lt > at else "smile", eyes_="open", look=(0, 0), hold=phone, cut="jacket" if fl else "knit")
        shadow(p, 425, 1450, 90); person(p, 425, 1450, 1.26, seed=22, t=t, arms=(-55, 78 if lt > at - .1 else -40), face="open" if lt > at else "flat", brow=.5, cut="stripes")
        bubble(p, 210, 935, "WHO?", q, 1.0, 1); bubble(p, 640, 935, "SOURCE?", pop(lt, at + .55), 1.0, -1); return
    p.glow(540, 1090, 620, (150, 160, 255), .6)
    with p.at(540, 1110 if m == "lupa" else 1090, .86, rot=1.6 * math.sin(t * 1.3)): handset(p, lt, t, first or lt < 0 or m == "lupa" or at <= 0, note=at if m == "post" else None)
    if m == "post": return
    if m == "lupa":
        u = ease_out(prog(lt, .15, max(.5, at - .3))); x, y = 960 - 420 * u + 14 * math.sin(t * 2), 900 + 190 * u + 10 * math.cos(t * 1.7); lens(p, x, y, 150, t); k = pop(lt, at)
        p.text(x, y, "541", 120, (60, 50, 90)) if lt < at else p.text(x, y, v.get("word", "?"), (200 if "word" not in v else 130) * max(.01, k), (236, 52, 56))
    else: stamp(p, 540, 1130, "NO SOURCE", (pop(lt, at, .25) if lt >= at else 0) if at > 0 else 1)

SETS = {"mapafals": mapafals}
EVENTS = {"mapafals": lambda v, d, f: [(v.get("at", 1.8), "clack")] if v.get("at", 1.8) > 0 else []}
