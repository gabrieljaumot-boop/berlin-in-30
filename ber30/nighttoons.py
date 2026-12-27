"""Drawn nightlife scenes. Buildings follow real photos (Berghain's grey block, the Mitte power plant with its three chimneys, brick breweries); people, bouncers and signs are invented."""
import functools, math
import skia
from .common import W, H, clamp, ease_out, ease_back, prog
from .toonkit import *
from .toonparts import *
from . import decor
from .cartoon import _seed, _cloud, confetti

def bouncer(p, x, y, t, s=1.2, no=False, flip=False, **k):
    shadow(p, x, y, 84); person(p, x, y, s, seed=4, t=t * .5, flip=flip, arms=k.get("arms", (-70, 62 if no else -70)), face="flat", brow=1.0, cut="jacket", top=(34, 32, 46), legs_col=(28, 26, 38), style="bald", beard=True, glasses=False, extra=9, hold=k.get("hold"))
def crowd(p, xs, y, t, s=.9, walk=0.0, seed=0, flip=True, party=False, look=(.6, -.2)):
    for k, x in enumerate(xs):
        j = 22 * abs(math.sin(t * 6.4 + k)) if party else 0; shadow(p, x, y, 60 * s); person(p, x, y - j, s, seed=seed + k * 5 + 1, t=t + k * .7, walk=walk, flip=flip, arms=((66, 72) if k % 2 else (20, 70)) if party else ((-60, -50), (-58, -20), (-66, -62))[k % 3], face="open" if party or k % 3 == 1 else "smile", eyes_="happy" if party and k % 2 else "open", look=look)

@functools.lru_cache(6)
def facade(style, day):
    """Club buildings, 1080 x 900 (ground at y 900)."""
    def d(p):
        if style == "berghain":                                                    # huge grey-beige block, cornice, attic windows, tall narrow windows
            c = mix((88, 82, 108), (186, 178, 158), day); o = ol(c); p.rr(120, 60, 960, 900, 0, grad(60, 900, light(c, .1), dark(c, .15)), o, 6); p.rr(96, 40, 984, 78, 3, light(c, .22), o, 5)
            for k in range(9):
                x = 164 + k * 88; lit = lambda q: (255, 206, 110) if day < .5 and (k * 7 + q) % 4 == 0 else mix((34, 30, 56), (120, 132, 140), day)
                p.rr(x, 104, x + 34, 144, 2, lit(1), o, 3); p.rr(x - 9, 190, x + 43, 560, 0, light(c, .1), None, a=.6); p.rr(x, 200, x + 34, 540, 2, lit(2), o, 4); [p.line([(x, y), (x + 34, y)], o, 3) for y in range(250, 540, 48)]; p.line([(x + 17, 200), (x + 17, 540)], o, 3)
                p.rr(x, 610, x + 34, 690, 2, lit(3), o, 4)
            p.rr(120, 575, 960, 590, 0, light(c, .16), None); decor.weather(p, 124, 150, 956, 896, c, 1)
            for k in range(9): x = 164 + k * 88; p.poly([(x + 5, 206), (x + 24, 206), (x + 5, 330)], WHITE, None, a=.10); p.rr(x - 5, 540, x + 39, 548, 1, light(c, .3), o, 2.5); p.rr(x - 4, 690, x + 38, 697, 1, light(c, .3), o, 2.5)
        elif style == "kraftwerk":                                                 # power plant with three thin chimneys
            c = mix((92, 84, 112), (176, 160, 150), day); o = ol(c)
            for x, h in ((250, 0), (390, 20), (770, 120)):
                q = mix((120, 112, 140), (214, 204, 196), day); p.poly([(x - 26, 560), (x - 17, h), (x + 17, h), (x + 26, 560)], q, ol(q), 5); [p.line([(x - 18, h + 26 + 46 * j), (x + 18, h + 26 + 46 * j)], (206, 70, 60), 12) for j in range(2)]
            p.rr(90, 480, 560, 900, 0, grad(480, 900, light(c, .1), dark(c, .1)), o, 6); p.rr(560, 420, 860, 900, 0, dark(c, .1), o, 6); p.rr(860, 560, 1010, 900, 0, c, o, 6)
            for k in range(8): p.rr(118 + 54 * k, 520, 152 + 54 * k, 690, 2, (255, 206, 110) if day < .5 and k % 3 == 0 else mix((40, 36, 64), (130, 146, 156), day), o, 4)
            for j in range(6): p.line([(570, 460 + 44 * j), (850, 460 + 44 * j)], light(c, .12), 8)
            decor.weather(p, 94, 500, 1006, 896, c, 5); p.limb([(590, 896), (590, 740), (840, 740), (840, 600)], mix((120, 112, 140), c, .3), 20, o, 5); [p.rr(700 + 40 * k, 780, 726 + 40 * k, 850, 2, (255, 206, 110) if day < .5 else (130, 146, 156), o, 3) for k in range(3)]
        elif style == "brick":                                                     # old brewery: red/yellow brick, stepped gable, chimney
            c = mix((126, 70, 72), (206, 136, 84), day); o = ol(c); q = dark(c, .15); p.poly([(840, 560), (852, 60), (900, 60), (912, 560)], q, ol(q), 5); p.rr(844, 60, 908, 84, 3, light(q, .2), ol(q), 4)
            p.poly([(80, 330), (330, 200), (580, 330), (580, 900), (80, 900)], c, o, 6); p.rr(580, 430, 1010, 900, 0, dark(c, .08), o, 6); r = _seed(4)
            for k in range(150): x, y = 90 + 900 * r.random(), 440 + 440 * r.random(); p.rr(x, y, x + 34, y + 11, 2, mix(dark(c, .2), light(c, .2), r.random()), None, a=.7)
            for x in (130, 260, 390, 500, 620, 740, 860):
                y = 420 if x < 560 else 500; w = 66; g = spline([(x, y + 190), (x, y + 40), (x + w / 2, y), (x + w, y + 40), (x + w, y + 190)], True); g = soft([(x, y + 190), (x, y + 24), (x + 18, y), (x + w - 18, y), (x + w, y + 24), (x + w, y + 190)], 16); p.path(g, (255, 196, 96) if day < .5 and x % 4 == 0 else mix((44, 36, 60), (120, 140, 150), day), o, 6); p.line([(x + w / 2, y), (x + w / 2, y + 190)], o, 4); p.line([(x, y + 80), (x + w, y + 80)], o, 4)
            p.ell(330, 300, 34, None, mix((44, 36, 60), (230, 226, 210), day), o, 6)
        else:                                                                      # plain concrete hall covered in posters
            c = mix((74, 68, 98), (166, 164, 170), day); o = ol(c); p.rr(40, 380, 1040, 900, 0, grad(380, 900, light(c, .08), dark(c, .12)), o, 6); p.rr(26, 360, 1054, 396, 3, dark(c, .2), o, 5); r = _seed(8)
            for k in range(26): x, y, q = 60 + 920 * r.random(), 640 + 150 * r.random(), NEON[k % 5]; p.rr(x, y, x + 54, y + 74, 2, mix(q, c, .45), dark(c, .3), 3)
            decor.weather(p, 44, 400, 1036, 896, c, 7); decor.stickers(p, 380, 700, 700, 880, 16, 3, c)
            for k in range(5): p.rr(90 + 190 * k, 440, 220 + 190 * k, 500, 2, (255, 206, 110) if day < .5 and k == 3 else mix((40, 36, 64), (130, 146, 156), day), o, 4)
    return layer(W, 906, d)
def _door(p, x, y, open_, c=(150, 90, 255), t=0.0, w=92, h=230):
    """Heavy steel door; open_ 0..1 lets the club light out."""
    p.rr(x - w - 14, y - h - 14, x + w + 14, y, 4, (46, 42, 60), INK, 6); p.rr(x - w, y - h, x + w, y, 0, mix((20, 16, 36), light(c, .2), open_), None)
    if open_ > .2: decor.club_inside(p, x - w, y - h, x + w, y, t, c)
    if open_ > 0:
        p.glow(x, y - h * .4, 420, c, .45 * open_ * (.75 + .25 * abs(math.sin(t * 6.4)))); p.c.drawPath(poly([(x - w, y), (x + w, y), (x + w + 190, y + 190), (x - w - 190, y + 190)]), p.paint(grad(y, y + 190, (*c, 150), (*c, 0)), .8 * open_, blur=8, mode="Screen"))
    for sd in (-1, 1): q = w * (1 - .82 * open_); p.rr(min(x + sd * w, x + sd * (w - q)), y - h, max(x + sd * w, x + sd * (w - q)), y, 0, (98, 94, 116), INK, 5); p.ell(x + sd * (w - q + 14), y - h * .46, 7, None, (210, 206, 220), None) if open_ < .5 else None

def club_ext(p, lt, dur, v, t, first):
    """Outside a club. style: berghain | kraftwerk | brick | plain. from_/to: hours on the clock (runs until `at`); obre: second the door opens; dia: second the night turns to day (the long queue melts away);
    queue: people waiting; focs: fireworks; boom: the building shakes to the bass; sign: neon."""
    d0 = v.get("dia"); day = ease_out(prog(lt, d0, .9)) if d0 is not None else float(v.get("day", 0)); boom = v.get("boom"); op = ease_out(prog(lt, v["obre"], .35)) if v.get("obre") is not None else float(v.get("open", 0))
    sky(p, day); moon(p, 880, 330 + 300 * day, 1 - day) if day < 1 else None
    if day > 0: sun(p, 880, 700 - 370 * day, 1, t)
    if v.get("focs"): fireworks(p, lt, 5, 160, 470)
    sh = 5 * math.sin(t * 40) * math.exp(-8 * ((t * 2.1) % 1)) if boom else 0; st = v.get("style", "berghain"); p.c.save(); p.c.translate(sh, 336); p.image(facade(st, 0.0), a=1); (p.image(facade(st, 1.0), a=day) if day > 0 else None); p.c.restore()
    if boom:
        for k in range(3): z = (t * 1.05 + k / 3) % 1; p.ell(540, 1010, 160 + 520 * z, 90 + 330 * z, None, NEON[k], 9, a=.55 * (1 - z))
    if st == "berghain": [tree(p, x, 1260, s, mix((36, 52, 66), (96, 130, 74), day)) for x, s in ((40, 1.1), (1050, 1.15))]
    ground(p, 1236, day); _door(p, 540, 1240, op, NEON[int(t * 1.5) % 3] if op else NEON[2], t)
    if v.get("sign"): neon(p, 540, 930, v["sign"], NEON[0], 76, t)
    if v.get("clock", True):
        h0, h1 = v.get("from_", 0), v.get("to", 1); clock(p, 170, 1010, 84, h0 + (h1 - h0) * ease_out(prog(lt, .15, max(.3, v.get("at", 1.6) - .15))))
    if v.get("bouncer", True): bouncer(p, 745, 1390, t, 1.12, no=op < .5 and day < .5 and v.get("focs", False))
    n = v.get("queue", 5)
    if d0 is None: crowd(p, [470 - 118 * k for k in range(n)], 1410, t, .84, look=(.6, -.3), flip=False, party=op > .5)
    else:
        for k in range(n):
            u = ease_out(prog(lt, d0 + .06 * k, .7)) if k else 0; x = 520 - 104 * k - 760 * u
            if x > -90: shadow(p, x, 1410, 52); person(p, x, 1410, .82, seed=k * 5 + 1, t=t + k, walk=1 if 0 < u < 1 else 0, flip=bool(u), arms=(-60, -50), face=("smile" if day > .5 else "flat"), eyes_="happy" if k == 0 and day > .5 else "open", brow=-.5 if day < .5 else 0, hold=(lambda q, a, b: _coffee(q, a, b)) if k == 0 and v.get("cafe") else None)
        if day > .5: pigeon(p, 260, 1440, .6, t); pigeon(p, 140, 1470, .55, t + 1, flip=True)
def _coffee(q, x, y): q.poly([(x - 18, y - 54), (x + 18, y - 54), (x + 13, y + 2), (x - 13, y + 2)], WHITE, INK, 4); q.rr(x - 21, y - 64, x + 21, y - 52, 4, (120, 76, 54), INK, 3); q.rr(x - 17, y - 40, x + 17, y - 18, 0, (190, 130, 80), None)

def _hall(p, name, c, open_=.55, t=0.0, wall=(58, 50, 84)):
    """Entrance from close by: brick wall, door, rope, lamp."""
    p.image(decor.brick_wall(tuple(wall)), 0, 0); p.glow(320, 760, 620, c, .45); p.image(decor.cobbles(0.0), 0, 1236); _door(p, 320, 1240, open_, c, t, 130, 330); decor.lamp(p, 320, 846, c, t) if not name else None
    if name: neon(p, 320, 850, name, c, 66, t, 420)
    p.line([(560, 1240), (560, 1330)], (200, 170, 90), 14)
def _rope(p, t):
    for x in (600, 1020): p.rr(x - 22, 1424, x + 22, 1440, 6, (170, 140, 60), INK, 4); p.line([(x, 1428), (x, 1250)], INK, 20); p.line([(x, 1428), (x, 1250)], (230, 194, 90), 12); p.ell(x, 1244, 18, None, (240, 206, 110), INK, 4)
    d = [(600, 1270), (700, 1340 + 5 * math.sin(t * 2)), (810, 1362 + 6 * math.sin(t * 2)), (920, 1340 + 5 * math.sin(t * 2)), (1020, 1270)]; p.limb(d, (190, 34, 56), 18, INK, 5)
def porta(p, lt, dur, v, t, first):
    """At the club door. mode:
    "cash": a card is refused (no), cash gets in (ok) · "no": the bouncer says no (no), the money flies back (ok) · "surt": someone steps out for air, the door slams (no) · "preu": the price board flips a -> b at `flip`
    "tard": someone runs in too late (at) · "segell": stamp on the hand, price tag a / b (at, at2) · "gratis": the till shows EUR 0, a jar for donations · "ple": early birds are in, latecomers wait (at) · "adhesiu": sticker on the phone camera (at)
    "roba": jeans and sneakers are out (no), a 1920s look is in (ok; `look`: "leather" = black leather and a cap) · "edat": age sign `a`."""
    m = v.get("mode", "cash"); c = NEON[v.get("c", 2)]; no, ok = v.get("no", 1.2), v.get("ok", 2.2); wall = tuple(v["wall"]) if v.get("wall") else (58, 50, 84); n1, k1 = pop(lt, no), pop(lt, ok); beat = abs(math.sin(t * 6.4))
    shut = m == "surt" and lt > no; _hall(p, v.get("name"), c, (0 if shut else .9) if m == "surt" else (.0 if m == "tard" else .75), t, wall)
    if m == "cash":
        bouncer(p, 560, 1410, t, 1.16, no=no < lt < ok); q = lt > ok
        def h(z, a, b): (wallet if q else lambda z, a, b: (z.rr(a - 40, b - 46, a + 34, b + 2, 6, (90, 150, 230), INK, 4), z.rr(a - 34, b - 38, a + 28, b - 28, 0, INK, None)))(z, a, b)
        shadow(p, 885, 1424, 70); person(p, 885, 1424 - (18 * beat if q else 0), 1.08, seed=1, t=t, flip=True, arms=(-60, 24), hold=h, face="open" if q else ("flat" if lt > no else "smile"), brow=-1 if no < lt < ok else 0, eyes_="happy" if q else "open")
        cross(p, 745, 1190, 52, n1 if not q else 0); tick(p, 745, 1180, 56, k1)
        if q: [coin(p, 640 + 90 * k + 10 * math.sin(t * 5 + k), 1040 - 26 * abs(math.sin(t * 6 + k)), 34, sq=math.cos(t * 6 + k)) for k in range(4)]
    elif m == "no":
        bouncer(p, 500, 1410, t, 1.2, no=lt > no); back = lt > ok
        shadow(p, 885, 1424, 70); person(p, 885, 1424, 1.06, seed=9, t=t, flip=True, arms=(-60, 50 if back else -40), face="open" if back else ("sad" if lt > no else "smile"), brow=0 if back or lt < no else -1.2, eyes_="happy" if back else "open")
        cross(p, 690, 1130, 58, n1)
        if back:
            for k in range(5): u = clamp((lt - ok) / .7 - .12 * k); z = ease_out(u); bill(p, 560 + (300 + 26 * k) * z, 1180 - 260 * math.sin(math.pi * z) * (1 - .12 * k) - 40 * z, .8, 20 * math.sin(t * 5 + k), "€") if u > 0 else None
    elif m == "surt":
        if not shut: p.c.save(); person(p, 320 + 330 * ease_out(prog(lt, .1, no - .3)), 1400, 1.1, seed=14, t=t, walk=1 if lt < no - .3 else 0, arms=(-50, -30), face="smile"); p.c.restore()
        else: sk = 8 * math.sin(lt * 60) * math.exp(-9 * (lt - no)); p.rr(190 + sk, 1080, 450 + sk, 1160, 10, (214, 40, 50), INK, 6); p.text(320 + sk, 1121, "NO RE-ENTRY", 50, WHITE, max_w=230); shadow(p, 660, 1410, 70); person(p, 660, 1400, 1.1, seed=14, t=t, flip=True, arms=(70, 74), face="open", brow=-1.4, eyes_="shock"); sweat(p, 660, 1000, t); p.glow(320, 1240, 300, WHITE, .5 * (1 - prog(lt, no, .3)))
        crowd(p, [900, 1010], 1440, t, .8, seed=3)
    elif m == "preu":
        fl = v.get("flip", 2.2); q = prog(lt, fl, .3); hi = q > .5; sq = max(.06, abs(math.cos(math.pi * q)))
        with p.at(320, 905, .95, sy=sq): p.rr(-150, -72, 150, 72, 16, (24, 22, 32), (214, 180, 90), 8); p.text(0, 2, v["b"] if hi else v["a"], 110, (255, 100, 80) if hi else (110, 240, 150), max_w=260)
        bouncer(p, 520, 1410, t, 1.1)
        for k, x in enumerate((690, 825, 960)): punk(p, x, 1430, .9, k, t, happy=not hi)
    elif m == "tard":
        a = v.get("at", 1.6); q = ease_out(prog(lt, .1, a)); x = 1180 - 520 * q; digits(p, 320, 900, v.get("a", "21:00") if lt < a else v.get("b", "21:01"), 1.05); board(p, 320, 1080, "SORRY", 1.0, (214, 40, 50), WHITE, pop(lt, a)); bouncer(p, 500, 1410, t, 1.16, no=lt > a)
        shadow(p, x, 1424, 70); person(p, x, 1424, 1.04, seed=16, t=t, walk=1 if lt < a else 0, flip=True, arms=(20, 40) if lt < a else (70, 74), face="open", brow=-1.3, eyes_="open" if lt < a else "shock", hold=lambda z, a_, b_: paper(z, a_, b_)); sweat(p, x, 1010, t)
    elif m == "segell":
        a, b = pop(lt, v.get("at", 1.2)), pop(lt, v.get("at2", 2.2)); bouncer(p, 500, 1410, t, 1.14); shadow(p, 760, 1424, 70); person(p, 760, 1424 - 14 * beat, 1.06, seed=11, t=t, flip=True, arms=(-60, 66), face="open", eyes_="happy")
        with p.at(900, 1010): p.path(spline([(-90, 120), (-96, 0), (-70, -70), (0, -96), (70, -74), (92, 10), (84, 120)], True), (236, 180, 140), ol((210, 140, 100)), 6); p.ell(0, 20, 54, None, None, (90, 60, 200), 9, a=clamp(a)); p.star(0, 20, 34, (90, 60, 200)) if a > .3 else None
        board(p, 320, 960, v.get("a", ""), .8, (255, 206, 60), INK, a) if v.get("a") else None; board(p, 320, 1085, v.get("b", ""), .8, (110, 230, 150), INK, b) if v.get("b") else None
    elif m == "gratis":
        p.rr(480, 1230, 760, 1430, 8, (120, 78, 60), INK, 6); p.rr(470, 1210, 770, 1240, 6, (160, 110, 80), INK, 5); shadow(p, 640, 1440, 160); board(p, 620, 1330, "€0", .9, (110, 230, 150), INK, pop(lt, v.get("at", .8)))
        person(p, 560, 1210 + 112, 1.0, seed=8, t=t, legs=False, arms=(-30, 40), face="smile"); p.rr(684, 1130, 750, 1212, 12, (200, 226, 240), (110, 130, 150), 5, a=.8); [coin(p, 700 + 17 * (k % 3), 1196 - 13 * (k // 3), 13, sq=.9) for k in range(5)]; z = (t * .8) % 1; coin(p, 717, 1050 + 90 * z, 17, sq=math.cos(t * 9)); crowd(p, [860, 985], 1440, t, .96, seed=6, party=True)
    elif m == "ple":
        a = v.get("at", 1.6); q = lt > a; bouncer(p, 540, 1410, t, 1.16, no=q)
        if not q: crowd(p, [320 - 40 + 130 * (1 - prog(lt, 0, a)), 660, 780], 1430, t, .94, walk=1, seed=2)
        else: board(p, 320, 1080, "FULL", 1.1, (214, 40, 50), WHITE, pop(lt, a)); crowd(p, [700, 820, 940], 1440, t, .94, seed=12); sweat(p, 820, 1080, t)
    elif m == "adhesiu":
        a = v.get("at", 1.8); bouncer(p, 520, 1410, t, 1.16, arms=(-70, 30)); shadow(p, 930, 1424, 60); person(p, 930, 1424, 1.0, seed=6, t=t, flip=True, arms=(-60, 10), face="open" if lt > a else "smile", eyes_="shock" if a < lt < a + .8 else "open")
        with p.at(735, 1130, 1.5, rot=-7 + 3 * math.sin(t * 2)): p.rr(-60, -118, 60, 118, 18, (32, 30, 46), INK, 6); p.rr(-44, -102, -4, -38, 12, (56, 54, 72), None); [p.ell(-24, y, 12, None, (120, 160, 200), INK, 4) for y in (-86, -56)]; k = pop(lt, a); (p.ell(-24, -71, 36 * k, None, (255, 80, 150), WHITE, 6 * k), p.star(-24, -71, 18 * k, YEL)) if k > 0 else None
    elif m == "roba":
        q = lt > ok; bouncer(p, 500, 1410, t, 1.16, no=no < lt < ok, arms=(-70, 60) if no < lt < ok else (-70, -60)); x = 800; shadow(p, x, 1424, 74)
        if not q: person(p, x, 1424, 1.12, seed=1, t=t, flip=True, arms=(-60, -20), cut="tee", top=(110, 170, 230), legs_col=(70, 110, 180), face="flat" if lt > no else "smile", brow=-1 if lt > no else 0); cross(p, x, 1330, 66, n1); cross(p, x + 6, 1412, 40, pop(lt, no + .5))
        elif v.get("look") == "leather":
            j = 18 * beat; y = 1424 - j; person(p, x, y, 1.12, seed=1, t=t, flip=True, arms=(30, 70), cut="jacket", top=(34, 30, 44), legs_col=(24, 22, 32), shoe=(24, 22, 32), glasses=False, face="open", eyes_="happy", hold=glass)
            p.poly([(x - 84, y - 414), (x - 66, y - 480), (x + 66, y - 480), (x + 84, y - 414)], (34, 30, 44), INK, 6); p.rr(x - 86, y - 424, x + 86, y - 398, 8, (20, 18, 28), INK, 5); p.line([(x - 70, y - 411), (x + 70, y - 411)], (214, 218, 230), 5); [p.ell(x + 36 * k, y - 446, 6, None, (214, 218, 230), INK, 3) for k in (-1, 0, 1)]
            [p.star(x + a, 1010 + b, 18 + 6 * math.sin(t * 6 + a), YEL) for a, b in ((-130, 40), (130, 0), (-110, 240), (140, 220))]
        else: j = 18 * beat; person(p, x, 1424 - j, 1.12, seed=1, t=t, flip=True, arms=(30, 70), cut="jacket", top=(26, 24, 36), legs_col=(26, 24, 36), face="open", eyes_="happy", hold=glass); p.rr(x - 74, 1424 - j - 436, x + 74, 1424 - j - 418, 6, (30, 28, 40), INK, 4); p.rr(x - 46, 1424 - j - 520, x + 46, 1424 - j - 424, 6, (30, 28, 40), INK, 4); p.rr(x - 46, 1424 - j - 448, x + 46, 1424 - j - 432, 0, (190, 40, 60), None); [p.star(x + a, 1010 + b, 18 + 6 * math.sin(t * 6 + a), YEL) for a, b in ((-130, 40), (130, 0), (-110, 240), (140, 220))]
    elif m == "edat":
        bouncer(p, 520, 1410, t, 1.18, arms=(-70, 40), hold=lambda z, a, b: (z.rr(a - 44, b - 50, a + 40, b + 4, 8, (190, 220, 240), INK, 4), z.ell(a - 24, b - 24, 11, None, (240, 190, 150), None), z.line([(a - 4, b - 34), (a + 28, b - 34)], INK, 4), z.line([(a - 4, b - 18), (a + 20, b - 18)], INK, 4))); shadow(p, 830, 1424, 66)
        person(p, 830, 1424, 1.04, seed=6, t=t, flip=True, arms=(-60, -30), face="smile"); board(p, 820, 960, v.get("a", "20+"), 1.1, (255, 206, 60), INK, pop(lt, v.get("at", .8)))
    _rope(p, t) if m in ("cash", "no") and False else None
def punk(p, x, y, s, k, t, happy=True):
    """Friendly punks with mohawks."""
    c = [(90, 230, 120), (255, 80, 170), (90, 180, 255)][k % 3]; j = 14 * abs(math.sin(t * 6 + k)) if happy else 0; shadow(p, x, y, 58 * s); person(p, x, y - j, s, seed=k * 3 + 2, t=t + k, flip=True, arms=(-60, 50 if happy else -40), face="open" if happy else "sad", brow=0 if happy else -1, cut="jacket", top=(40, 36, 48), legs_col=(120, 40, 50), style="bald", hair=c)
    with p.at(x, y - j, s): [p.poly([(-14 + a, -372 + abs(a) * .3), (a * 1.7, -462 + abs(a) * .9), (14 + a, -372 + abs(a) * .3)], c, ol(c), 4) for a in (-36, -18, 0, 18, 36)]

def marato(p, lt, dur, v, t, first):
    """A party that outlives several nights: sun and moon race over the roofs while the dancers carry on (and slowly wilt). hores: number that counts up; until: second it stops; end: text shown then."""
    un = v.get("until", dur * .75); u = clamp(lt / un); n = v.get("nits", 3); ph = u * n; day = clamp(.5 - .8 * math.cos((ph + .02) * math.tau)); sky(p, day); a = (ph % 1) * math.tau - math.pi / 2
    sx, sy = 540 + 470 * math.cos(a - math.pi / 2 + math.pi / 2), 860 + 520 * math.sin(a); q = ph * math.tau; sun(p, 540 - 440 * math.cos(q / 1 - math.pi / 2), 860 - 440 * math.sin(q - math.pi / 2), .9, t); mx, my = 540 + 440 * math.cos(q - math.pi / 2), 860 + 440 * math.sin(q - math.pi / 2); p.ell(mx, my, 52, None, (250, 240, 214), None); p.ell(mx - 14, my - 10, 10, None, (222, 210, 186), None); p.ell(mx + 16, my + 14, 13, None, (222, 210, 186), None)
    p.image(skyline(True), 0, 640, a=1); p.image(skyline(False), 0, 640, a=day); p.rr(-20, 1160, W + 20, H, 0, grad(1160, H, (92, 46, 128), (26, 14, 52)), INK, 6); beat = abs(math.sin(t * 6.4))
    for j in range(5):
        for i in range(12): c = NEON[(i + j * 2 + int(t * 3)) % 5]; p.poly([(i * 90 + (i - 6) * j * 16, 1164 + j * 62), (i * 90 + 86 + (i - 5) * j * 16, 1164 + j * 62), (i * 90 + 86 + (i - 5) * (j + 1) * 16, 1222 + j * 62), (i * 90 + (i - 6) * (j + 1) * 16, 1222 + j * 62)], c, None, a=.28 + .2 * beat)
    tired = clamp((lt - un * .55) / (un * .45)); 
    if v.get("hores"): digits(p, 540, 965, f"{int(round(v['hores'] * u))} H", 1.0, (110, 240, 160) if u >= 1 else (255, 206, 60))
    for k, (x, sd) in enumerate(((330, 1), (510, 9), (690, 6), (870, 3))):
        w = tired if k in (1, 3) else tired * .3; j = 30 * abs(math.sin(t * 6.4 + k)) * (1 - w * .8); shadow(p, x, 1424, 66); up = 72 - 140 * w; person(p, x, 1424 - j, .88, seed=sd, t=t + k, arms=(up, 70 if k % 2 else up), face="open" if w < .6 else "flat", eyes_="happy" if k % 2 == 0 else ("open" if w < .6 else "closed"), talk=beat)
    if tired > .8: zzz(p, 560, 1080, t)
    p.glow(540, 1100, 640, NEON[int(t * 2) % 5], .22)

DECO = {"techno": ((52, 40, 96), 2), "disco": ((132, 46, 120), 0), "latin": ((196, 84, 56), 4), "punk": ((120, 40, 52), 0), "ski": ((90, 140, 190), 1), "house": ((40, 104, 120), 3), "chill": ((56, 110, 96), 3), "live": ((150, 98, 44), 4), "dnb": ((70, 46, 130), 1)}
def pisos(p, lt, dur, v, t, first):
    """A building cut open: every floor is a different party. rooms: list of rows, each a list of [kind, label]; kinds: DECO keys; focus: [row, col] lights one room (others dim) from `at`; pop rooms one after another until `until`."""
    R = v["rooms"]; sky(p, 0); moon(p, 940, 250); y0, y1 = v.get("y0", 900), 1440; h = (y1 - y0) / len(R); x0, x1 = 50, 1030; i = 0; tot = sum(len(r) for r in R); un = v.get("until", 1.4); fo = v.get("focus"); beat = abs(math.sin(t * 6.4))
    p.image(skyline(True), 0, 560); p.rr(-20, 1440, W + 20, H, 0, grad(1440, H, (60, 52, 86), (24, 20, 40)), INK, 5)
    p.poly([(x0 - 26, y0 - 6), (x0 + 60, y0 - 74), (x1 - 60, y0 - 74), (x1 + 26, y0 - 6)], (140, 70, 66), ol((140, 70, 66)), 6); p.rr(x0 - 16, y0 - 12, x1 + 16, y1 + 6, 4, (112, 92, 100), INK, 7)
    for j, row in enumerate(R):
        w = (x1 - x0) / len(row)
        for k, (kind, lab) in enumerate(row):
            a, b, c, d = x0 + k * w + 7, y0 + j * h + 7, x0 + (k + 1) * w - 7, y0 + (j + 1) * h - 7; col, n = DECO[kind]; on = prog(lt, un * i / max(1, tot) + .05, .18) if not first else 1; i += 1; G = poly([(a, b), (c, b), (c, d), (a, d)]); s = h / 470
            foc = 1 if fo is None or [j, k] == list(fo) else 1 - .72 * prog(lt, v.get("at", .8), .25)
            p.path(G, (26, 20, 44), None)
            with inside(p, G):
                if on > 0:
                    p.path(G, grad(b, d, light(col, .12), dark(col, .25)), None, a=on); p.glow((a + c) / 2, b, w * .7, NEON[(n + int(t * 3)) % 5], .55 * on)
                    for q in range(3): an = math.radians(90 + 40 * math.sin(t * 1.7 + q * 2 + i)); X = a + (q + .5) * (c - a) / 3; p.c.drawPath(poly([(X, b), (X + 900 * math.cos(an - .06), b + 900 * math.sin(an - .06)), (X + 900 * math.cos(an + .06), b + 900 * math.sin(an + .06))]), p.paint(NEON[(q + n) % 5], .22 * on, mode="Screen"))
                    p.rr(a, d - 16 * max(.6, s), c, d, 0, dark(col, .5), None)
                    if kind in ("disco", "house"): X = (a + c) / 2; r = 26 + 26 * s; p.line([(X, b), (X, b + r)], INK, 4); p.ell(X, b + r * 1.7, r, None, (190, 204, 230), INK, 4); [p.rr(X + r * (.3 * q - .1) , b + r * (1.3 + .32 * z), X + r * (.3 * q + .1), b + r * (1.5 + .32 * z), 1, WHITE if (q + z + int(t * 6)) % 2 else (140, 150, 190), None) for q in (-2, -1, 0, 1, 2) for z in range(3)]
                    if kind == "ski": p.poly([(a, d), (a + (c - a) * .3, b + 20), (a + (c - a) * .62, d)], (236, 244, 252), None, a=.7); [p.ell(a + ((q * 67 + t * 50) % (c - a)), b + (q * 43 + t * 90) % (d - b), 5, None, WHITE, None) for q in range(14)]
                    m = max(2, int((c - a) / (150 * s + 30))); m = min(m, 6)
                    for q in range(m):
                        X = a + (q + .5) * (c - a) / m; jj = (34 if kind != "chill" else 4) * s * abs(math.sin(t * (8 if kind in ("punk", "dnb") else 6.2) + q * 1.3)); S = .92 * s
                        if kind == "punk": punk(p, X, d - 10 * s, S, q + i, t)
                        else: person(p, X, d - 10 * s - jj, S, seed=i * 3 + q * 4, t=t + q, arms=(70 if q % 2 else 10, 72 if kind != "chill" else -40), face="open" if kind != "chill" else "smile", eyes_="happy" if q % 2 or kind == "chill" else "open", hold=glass if kind in ("latin", "ski") and q % 2 == 0 else None)
                    if foc < 1: p.path(G, (14, 10, 30), None, a=1 - foc)
            p.path(G, None, INK, 6)
            if lab and on > .6 and foc > .5: z = min(1.0, (c - a) / 330); q = pop(lt, un * (i - 1) / max(1, tot) + .12) if not first else 1; board(p, (a + c) / 2, b + 34 * z, lab, .62 * z * max(.7, min(1.15, s * 1.4)), NEON[n], INK, q)

def punks(p, lt, dur, v, t, first):
    """Three happy punks and a guitar on a small red stage; stage lights swing with the beat."""
    B = abs(math.sin(t * 8)); p.rr(0, 0, W, H, 0, grad(0, 1240, (34, 14, 34), (130, 30, 46)), None)
    for k in range(6): an = math.radians(90 + 34 * math.sin(t * 2 + k)); X = 90 + 180 * k; p.c.drawPath(poly([(X, 0), (X + 1300 * math.cos(an - .07), 1300 * math.sin(an - .07)), (X + 1300 * math.cos(an + .07), 1300 * math.sin(an + .07))]), p.paint(NEON[k % 5], .3, mode="Screen"))
    for sx in (110, 970): p.rr(sx - 96, 900, sx + 96, 1290, 10, (36, 32, 46), INK, 7); [p.ell(sx, y, r + 6 * B, None, (92, 88, 112), INK, 6) for y, r in ((1000, 52), (1170, 70))]
    p.rr(-20, 1300, W + 20, H, 0, grad(1300, H, (92, 40, 44), (26, 14, 26)), INK, 7)
    for k, x in enumerate((310, 540, 770)): punk(p, x, 1420, 1.2 if k == 1 else 1.06, k, t * 1.25)
    x, y = 540, 1420 - 14 * abs(math.sin(t * 7.5 + 1)); c = (240, 196, 60)
    with p.at(x + 6, y - 190, 1.2, rot=-24 + 5 * math.sin(t * 8)): p.rr(20, -9, 170, 9, 3, (120, 76, 54), INK, 4); p.rr(166, -18, 204, 18, 5, (40, 36, 46), INK, 4); p.path(soft([(-80, -56), (34, -18), (34, 18), (-80, 56), (-46, 0)], 10), c, ol(c), 5); [p.line([(-50, q), (170, q)], WHITE, 1.6, .8) for q in (-4, 0, 4)]
    for k, xx in enumerate((60, 230, 400, 690, 860, 1020)): j = 30 * abs(math.sin(t * 8 + k)); p.limb([(xx, 1660), (xx - 6, 1560 - j), (xx + 4, 1500 - j)], (30, 24, 40), 44, None); [p.limb([(xx + 4 + q, 1500 - j), (xx + 4 + q * 1.3, 1452 - j)], (30, 24, 40), 14, None) for q in (-16, 18)]

SETS = {"punks": punks, "club_ext": club_ext, "porta": porta, "marato": marato, "pisos": pisos}
def _ev(v, d, f):
    m = v.get("mode", "cash")
    if m in ("cash", "roba"): return [(v.get("no", 1.2), "boing"), (v.get("ok", 2.2), "cash")]
    if m == "no": return [(v.get("no", 1.2), "boing"), (v.get("ok", 2.2), "cash")]
    if m == "surt": return [(v.get("no", 1.2), "thud")]
    if m == "preu": return [(v.get("flip", 2.2), "clack")]
    if m in ("tard", "adhesiu", "ple"): return [(v.get("at", 1.6), "thud")]
    if m == "segell": return [(v.get("at", 1.2), "thud"), (v.get("at2", 2.2), "pop")]
    return [(v.get("at", .8), "pop")]
EVENTS = {"porta": _ev, "marato": lambda v, d, f: [(v.get("until", d * .75), "pop")], "club_ext": lambda v, d, f: ([(v["obre"], "thud")] if v.get("obre") is not None else []) + ([(v["dia"], "whoosh")] if v.get("dia") is not None else []),
          "pisos": lambda v, d, f: [(v.get("until", 1.4) * k / max(1, sum(map(len, v["rooms"]))) + .05, "tick") for k in range(sum(map(len, v["rooms"])))]}
