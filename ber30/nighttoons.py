"""Drawn nightlife scenes. Buildings follow real photos (Berghain's grey block, the Mitte power plant with its three chimneys, brick breweries); people, bouncers and signs are invented."""
import functools, math
import skia
from .common import W, H, clamp, ease_out, ease_back, prog
from .toonkit import *
from .toonparts import *
from . import decor, kiez
from .cartoon import _seed, _cloud, confetti

BOUNCERS = [dict(style="bald", beard=True, hair=(52, 40, 44), skin=(242, 192, 152), cut="jacket", top=(34, 32, 46)), dict(style="bun", beard=False, hair=(40, 34, 46), skin=(156, 104, 72), cut="puffer", top=(46, 42, 60)),
            dict(style="undercut", beard=True, hair=(206, 200, 206), skin=(255, 216, 182), cut="jacket", top=(58, 34, 44)), dict(style="braids", beard=False, hair=(34, 28, 36), skin=(118, 78, 56), cut="jacket", top=(30, 44, 54)), dict(style="beanie", beard=True, hair=(120, 70, 46), skin=(252, 206, 174), cut="puffer", top=(36, 36, 44))]
def bouncer(p, x, y, t, s=1.2, no=False, flip=False, **k):
    """The person at the door: another one in every reel."""
    b = BOUNCERS[(SHIFT[0] // 5) % 5]; shadow(p, x, y, 84); person(p, x, y, s, seed=4 - SHIFT[0], t=t * .5, flip=flip, arms=k.get("arms", (-70, 62 if no else -70)), face="flat", brow=1.0, legs_col=(28, 26, 38), shoe="boot", glasses=False, extra=9, hold=k.get("hold"), **b)
    if k.get("ear", True): [p.line([(x + 62 * s, y - 300 * s), (x + 66 * s, y - 262 * s), (x + 50 * s, y - 232 * s)], (230, 230, 240), 3 * s, .8)]
def crowd(p, xs, y, t, s=.9, walk=0.0, seed=0, flip=True, party=False, look=(.6, -.2), night=False):
    for k, x in enumerate(xs):
        j = 22 * abs(math.sin(t * 6.4 + k)) if party else 0; shadow(p, x, y, 60 * s); person(p, x, y - j, s, seed=seed + k * 5 + 1, t=t + k * .7, walk=walk, flip=flip, dance=1.0 if party else 0.0, **(raver(seed + k * 5 + 1 + SHIFT[0]) if party or (night and k % 2) else {}), arms=((66, 72) if k % 2 else (20, 70)) if party else ((-60, -50), (-58, -20), (-66, -62))[k % 3], face="open" if party or k % 3 == 1 else "smile", eyes_="happy" if party and k % 2 else "open", look=look)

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
    sh = 5 * math.sin(t * 40) * math.exp(-8 * ((t * 2.1) % 1)) if boom else 0; st = v.get("style", "berghain"); p.c.save(); p.c.translate(sh, 336)
    if st == "berghain":          # the real one: pilasters, one row of tall windows that change colour with the beat
        from .llocstoons import _central
        _central(p, 90, 990, 44, 904, day, t, abs(math.sin(t * 6.6)))
    else: p.image(facade(st, 0.0), a=1); (p.image(facade(st, 1.0), a=day) if day > 0 else None)
    p.c.restore()
    if boom:
        for k in range(3): z = (t * 1.05 + k / 3) % 1; p.ell(540, 1010, 160 + 520 * z, 90 + 330 * z, None, NEON[k], 9, a=.55 * (1 - z))
    if st == "berghain": [tree(p, x, 1260, s, mix((36, 52, 66), (96, 130, 74), day)) for x, s in ((40, 1.1), (1050, 1.15))]
    ground(p, 1236, day); _door(p, 540, 1240, op, NEON[int(t * 1.5) % 3] if op else NEON[2], t)
    if v.get("sign"): neon(p, 540, 930, v["sign"], NEON[0], 76, t)
    if v.get("clock", True):
        h0, h1 = v.get("from_", 0), v.get("to", 1); clock(p, 170, 1010, 84, h0 + (h1 - h0) * ease_out(prog(lt, .15, max(.3, v.get("at", 1.6) - .15))))
    if v.get("bouncer", True): bouncer(p, 745, 1390, t, 1.12, no=op < .5 and day < .5 and v.get("focs", False))
    n = v.get("queue", 5)
    if d0 is None: crowd(p, [470 - 118 * k for k in range(n)], 1410, t, .84, look=(.6, -.3), night=True, flip=False, party=op > .5)
    else:
        for k in range(n):
            u = ease_out(prog(lt, d0 + .06 * k, .7)) if k else 0; x = 520 - 104 * k - 760 * u
            if x > -90: shadow(p, x, 1410, 52); person(p, x, 1410, .82, seed=k * 5 + 1, t=t + k, walk=1 if 0 < u < 1 else 0, flip=bool(u), arms=(-60, -50), face=("smile" if day > .5 else "flat"), eyes_="happy" if k == 0 and day > .5 else "open", brow=-.5 if day < .5 else 0, hold=(lambda q, a, b: _coffee(q, a, b)) if k == 0 and v.get("cafe") else None)
        if day > .5: pigeon(p, 260, 1440, .6, t); pigeon(p, 140, 1470, .55, t + 1, flip=True)
def _coffee(q, x, y): q.poly([(x - 18, y - 54), (x + 18, y - 54), (x + 13, y + 2), (x - 13, y + 2)], WHITE, INK, 4); q.rr(x - 21, y - 64, x + 21, y - 52, 4, (120, 76, 54), INK, 3); q.rr(x - 17, y - 40, x + 17, y - 18, 0, (190, 130, 80), None)

LLOCS = ["mao", "contenidor", "formigo", "pati", "soterrani"]
MOOD = {"mao": ((40, 20, 80), (190, 130, 255)), "contenidor": ((60, 20, 60), (255, 170, 90)), "formigo": ((16, 50, 80), (150, 240, 220)), "pati": ((20, 50, 50), (255, 206, 120)), "soterrani": ((20, 50, 70), (255, 236, 150))}
def _lloc(v): return v.get("lloc") or ("mao" if v.get("wall") else LLOCS[(SHIFT[0] + int(v.get("var", 0))) % 5])
@functools.lru_cache(5)
def _entrada(k):
    """The wall and floor around a club door, 1080 x 1920, five different places. The door itself stands at x 320, foot y 1240."""
    def d(p):
        r = _seed(LLOCS.index(k) * 9 + 5)
        if k == "contenidor":                                                      # yard of stacked shipping containers at night, bulbs, pallets, gravel
            p.rr(0, 0, W, 1240, 0, grad(0, 900, (30, 22, 66), (150, 70, 110)), None); [p.ell(W * r.random(), 420 * r.random(), 1.5 + 2 * r.random(), None, WHITE, None, a=.7) for _ in range(50)]
            for x, y, w, h, c in ((-60, 330, 640, 300, (54, 110, 150)), (600, 250, 560, 380, (226, 150, 60)), (-120, 640, 760, 604, (196, 66, 62)), (650, 640, 520, 604, (70, 132, 120))):
                o = ol(c); p.rr(x, y, x + w, y + h, 5, grad(y, y + h, light(c, .06), dark(c, .3)), o, 7)
                for q in range(int(w // 38)): a = x + 14 + 38 * q; p.poly([(a, y + 26), (a + 12, y + 26), (a + 18, y + h - 26), (a + 6, y + h - 26)], dark(c, .32), None, a=.75); p.line([(a + 20, y + 28), (a + 24, y + h - 28)], light(c, .3), 4, .6)
                for yy in (y + 4, y + h - 26): p.rr(x, yy, x + w, yy + 22, 3, dark(c, .1), o, 5); p.line([(x + 6, yy + 5), (x + w - 6, yy + 5)], light(c, .4), 3, .6)
                [p.rr(a, b, a + 26, b + 22, 3, (60, 54, 66), INK, 4) for a in (x, x + w - 26) for b in (y + 4, y + h - 26)]
                for _ in range(16): a, b = x + w * r.random(), y + h * r.random(); p.ell(a, b, 5 + 13 * r.random(), 4 + 6 * r.random(), (120, 60, 44), None, a=.4); p.line([(a, b), (a + 1, b + 30 + 50 * r.random())], (120, 60, 44), 5, .28)
            [decor.poster(p, a, b, 108, 146, z, (70, 132, 120), .1) for z, (a, b) in enumerate(((700, 900), (832, 880), (958, 918)))]; decor.tag(p, 690, 800, 1.1, (255, 230, 120), 6); decor.stickers(p, 480, 960, 630, 1180, 14, 4, (196, 66, 62))
            for a, b, n in ((880, 1240, 3),):
                for q in range(n): yy = b - 34 * q; p.rr(a, yy - 32, a + 190, yy - 20, 2, (196, 146, 96), INK, 4); p.rr(a, yy - 10, a + 190, yy, 2, (170, 120, 78), INK, 4); [p.rr(a + z, yy - 21, a + z + 26, yy - 9, 1, (140, 96, 64), INK, 3) for z in (4, 82, 160)]
            p.rr(0, 1236, W, H, 0, grad(1236, H, (112, 88, 110), (48, 36, 62)), None)
            for _ in range(560): a = r.random() ** .7; yy = 1244 + 676 * a; z = 4 + 15 * a; c = mix((90, 72, 98), (170, 140, 150), r.random()); p.ell(W * r.random(), yy, z, z * .6, c, dark(c, .5), 2)
        elif k == "formigo":                                                       # brutalist concrete, cold floodlight, weeds, steel stairs shadow
            c = (112, 140, 150); p.rr(0, 0, W, 1240, 0, grad(0, 1240, (30, 52, 74), light(c, .05)), None)
            for a in range(5):
                for b in range(6):
                    x, y = a * 232 - 40, b * 214 - 30; q = mix(dark(c, .42 - .04 * b), light(c, .06), .25 + .4 * r.random()); p.rr(x + 3, y + 3, x + 229, y + 211, 2, q, None, a=.85); p.line([(x + 6, y + 6), (x + 226, y + 6)], light(q, .25), 4, .6); [p.ell(x + u, y + w, 8, None, dark(q, .55), light(q, .15), 3) for u in (34, 198) for w in (34, 180)]
                    [p.ell(x + 230 * r.random(), y + 210 * r.random(), 2 + 4 * r.random(), None, dark(q, .4), None, a=.5) for _ in range(12)]
            decor.stains(p, 0, 0, W, 1230, c, 30, 9); [p.rr(150, y, 1090, y + 40, 0, dark(c, .55), INK, 6) or p.line([(156, y + 6), (1080, y + 6)], light(c, .3), 5) for y in (610,)]
            p.text(820, 1050, "24", 230, (240, 196, 60), a=.8, max_w=250); decor.stains(p, 640, 650, 1000, 1000, c, 9, 2); decor.tag(p, 700, 1080, 1.2, (250, 110, 90), 3); decor.stickers(p, 500, 960, 620, 1200, 16, 8, c)
            for x in (30, 470, 640, 900, 1010): [p.curve([(x + 6 * z, 1240), (x + 8 * z + 6 * math.sin(z), 1200), (x + 17 * z, 1168 + 9 * abs(z))], None, mix((90, 170, 110), (60, 120, 90), r.random()), 6) for z in range(-3, 4)]
            p.rr(0, 1236, W, H, 0, grad(1236, H, (96, 120, 132), (30, 44, 62)), None)
            for a in range(8): y0 = 1236 + 10 * a * a + 24 * a; p.line([(0, y0), (W, y0)], (40, 60, 78), 5, .8); p.line([(0, y0 + 5), (W, y0 + 5)], (160, 190, 194), 3, .5); [p.line([(540 + (x - 540) * (1 + .13 * a), y0), (540 + (x - 540) * (1 + .13 * (a + 1)), y0 + 34 + 20 * a)], (40, 60, 78), 5, .8) for x in range(-500, 1700, 210)]
            for a, b, z in ((300, 1520, 190), (840, 1640, 230)): p.path(spline([(a - z, b), (a - 40, b - 34), (a + z, b - 8), (a + 60, b + 36)], True), (70, 120, 140), None, a=.7)
        elif k == "pati":                                                          # wooden garden gate under trees
            p.rr(0, 0, W, 1240, 0, grad(0, 1100, (16, 34, 62), (60, 96, 92)), None); [p.ell(W * r.random(), 520 * r.random(), 1.5 + 2 * r.random(), None, WHITE, None, a=.7) for _ in range(40)]
            for x, y, z in ((40, 420, 210), (260, 300, 190), (900, 360, 240), (1060, 560, 220), (560, 200, 150), (700, 520, 130), (80, 640, 170)):
                p.ell(x, y, z * .95, z * .7, (22, 62, 62), None, blur=14)
                for q in range(150):
                    a = q * 2.4; m = z * (q / 150) ** .5 * 1.12; h = .5 - .5 * math.sin(a) * m / z; c = mix((26, 78, 68), (112, 176, 98), clamp(.75 * h + .3 * r.random())); X, Y = x + m * math.cos(a), y + m * .75 * math.sin(a); b = r.random() * 6.3; L_ = 17 + 12 * r.random(); u, w = L_ * math.cos(b), L_ * math.sin(b)
                    p.path(spline([(X - u, Y - w), (X - w * .45, Y + u * .45), (X + u, Y + w), (X + w * .45, Y - u * .45)], True), c, None)
            [p.limb([(x, 1230), (x + 14, 900), (x - 10, 520)], (92, 66, 62), 40, INK, 5) for x in (590, 1020)]
            for a in range(19):
                x = a * 60 - 12; c = mix((150, 98, 66), (206, 146, 92), r.random()); y = 742 + 22 * (a % 2) + 8 * r.random(); p.path(soft([(x, 1240), (x, y + 24), (x + 28, y), (x + 56, y + 24), (x + 56, 1240)], 6), grad(y, 1240, light(c, .06), dark(c, .35)), ol(c), 4.5); [p.curve([(x + 10 + 16 * z, y + 40), (x + 14 + 16 * z + 5 * math.sin(z + a), y + 230), (x + 9 + 16 * z, 1220)], None, dark(c, .3), 3, .6) for z in range(3)]; [p.ell(x + 28, yy, 4, None, (70, 60, 70), None) for yy in (850, 1150)]
            for y in (836, 1136): p.rr(-10, y, W + 10, y + 26, 3, (134, 84, 60), INK, 5)
            [decor.poster(p, a, b, 116, 156, z + 6, (170, 116, 78), .08) for z, (a, b) in enumerate(((660, 900), (800, 880), (936, 910)))]; decor.stickers(p, 480, 880, 630, 1120, 12, 6, (170, 116, 78))
            for x in (520, 1000): p.poly([(x - 62, 1240), (x - 50, 1160), (x + 50, 1160), (x + 62, 1240)], (92, 96, 120), INK, 5); [p.curve([(x + 13 * z, 1164), (x + 17 * z, 1130 - 9 * abs(z)), (x + 26 * z, 1112 + 7 * abs(z))], None, (86, 164, 96), 8) for z in range(-4, 5)]; [p.ell(x + 22 * z, 1122 + 6 * abs(z), 11, None, NEON[(z + 5) % 5], INK, 3) for z in (-2, 0, 2)]
            p.rr(0, 1236, W, H, 0, grad(1236, H, (92, 104, 82), (30, 42, 44)), None)
            for _ in range(420): a = r.random(); y = 1240 + 670 * a; x = W * r.random(); z = 8 + 22 * a; c = mix((60, 104, 70), (120, 150, 84), r.random()); p.line([(x, y), (x + 6 * (r.random() - .5) * z, y - z)], c, 3 + 3 * a, .8)
            for a in range(9): y = 1262 + 62 * a + 3 * a * a; x = 330 + 46 * a + 20 * math.sin(a); p.path(spline([(x - 90 - 9 * a, y), (x, y - 20 - a), (x + 92 + 9 * a, y - 2), (x + 20, y + 22 + 2 * a)], True), (150, 146, 150), (70, 72, 86), 5); p.curve([(x - 60, y - 4), (x, y - 13), (x + 50, y - 6)], None, WHITE, 4, .35)
        else:                                                                      # an underground passage: glazed tiles, stairs down, strip light
            c = (232, 186, 72); g = (30, 104, 116); p.rr(0, 0, W, 1240, 0, (34, 50, 60), None); y = -10; b = 0
            while y < 1240:
                x = -40 - (30 if b % 2 else 0); cc = g if 560 < y < 640 or y > 1090 else c
                while x < W: q = mix(dark(cc, .22), light(cc, .22), r.random()); p.rr(x + 2, y + 2, x + 76, y + 36, 5, q, None); p.line([(x + 9, y + 9), (x + 58, y + 9)], WHITE, 4, .35); x += 78
                y += 38; b += 1
            decor.stains(p, 0, 0, W, 1230, c, 24, 6); p.rr(0, 0, W, 250, 0, grad(0, 250, (12, 20, 30, 235), (12, 20, 30, 0)), None)
            for x in (560,): p.rr(x - 14, 0, x + 66, 1240, 4, (70, 84, 96), INK, 6); p.line([(x + 2, 0), (x + 2, 1240)], light((70, 84, 96), .5), 7, .7); [p.ell(x + 26, yy, 7, None, (180, 190, 196), INK, 3) for yy in range(40, 1240, 86)]
            [decor.poster(p, a, b_, 120, 164, z + 11, c, .06) for z, (a, b_) in enumerate(((676, 830), (822, 850), (956, 826)))]; decor.tag(p, 690, 740, 1.0, (200, 50, 70), 5); decor.stickers(p, 652, 1010, 1040, 1080, 14, 5, c); decor.tag(p, 20, 1060, .9, (30, 40, 60), 8)
            p.rr(0, 1236, W, H, 0, (60, 74, 86), None)
            for a in range(9):
                y0, y1 = 1236 + 8 * a * a + 20 * a, 1236 + 8 * (a + 1) ** 2 + 20 * (a + 1)
                for b in range(-8, 9): w0, w1 = 104 + 14 * a, 104 + 14 * (a + 1); q = mix((96, 114, 126), (134, 150, 158), r.random()); p.poly([(540 + b * w0, y0), (540 + (b + 1) * w0, y0), (540 + (b + 1) * w1, y1), (540 + b * w1, y1)], q, (50, 62, 74), 4); p.ell(540 + (b + .5) * w0, (y0 + y1) / 2, 4 + a, 2 + a * .6, dark(q, .3), None, a=.4)
            for x, yy in ((130, 1500), (760, 1560), (420, 1660)): p.path(spline([(x, yy), (x + 34, yy - 12), (x + 76, yy - 2), (x + 40, yy + 14)], True), (240, 240, 232), (120, 130, 136), 4)
    return layer(W, H, d)
def _hall(p, v, c, open_=.55, t=0.0, wall=(58, 50, 84)):
    """Entrance from close by. The place changes with every reel (LLOCS) unless `lloc` names one."""
    k = _lloc(v); name = v.get("name")
    if k == "mao": p.image(decor.brick_wall(tuple(wall)), 0, 0); p.glow(320, 760, 620, c, .45); p.image(kiez.voravia(0.0), 0, 1236)
    else: p.image(_entrada(k), 0, 0); p.glow(320, 860, 560, MOOD[k][1], .28)
    if k in ("contenidor", "pati"): decor.fairy(p, 560, t, 15, 60); decor.fairy(p, 380, t + 1, 12, 80)
    if k == "soterrani":
        f = 1 if math.sin(t * 19) > -.9 or math.sin(t * 2.1) < .3 else .4
        for x in (240, 800): p.rr(x - 190, 300, x + 190, 326, 11, mix((120, 130, 120), (255, 252, 226), f), INK, 6); p.glow(x, 313, 420, (255, 244, 190), .5 * f)
    if k == "formigo": p.c.drawPath(poly([(1000, 380), (1040, 420), (760, 1500), (-60, 1420)]), p.paint(skia.GradientShader.MakeLinear([(1010, 400), (300, 1400)], [rgba((200, 255, 236), .5), rgba((160, 240, 230), 0)]), .8, blur=26, mode="Screen")); p.rr(980, 350, 1060, 430, 8, (50, 60, 74), INK, 6); p.poly([(972, 384), (1016, 438), (996, 452), (956, 402)], (230, 255, 246), INK, 5); p.glow(984, 420, 220, (200, 255, 240), .8)
    _door(p, 320, 1240, open_, c, t, 130, 330); decor.lamp(p, 320, 846, c, t) if not name else None
    if name: neon(p, 320, 850, name, c, 66, t, 420)
def _rope(p, t):
    for x in (600, 1020): p.rr(x - 22, 1424, x + 22, 1440, 6, (170, 140, 60), INK, 4); p.line([(x, 1428), (x, 1250)], INK, 20); p.line([(x, 1428), (x, 1250)], (230, 194, 90), 12); p.ell(x, 1244, 18, None, (240, 206, 110), INK, 4)
    d = [(600, 1270), (700, 1340 + 5 * math.sin(t * 2)), (810, 1362 + 6 * math.sin(t * 2)), (920, 1340 + 5 * math.sin(t * 2)), (1020, 1270)]; p.limb(d, (190, 34, 56), 18, INK, 5)
def porta(p, lt, dur, v, t, first):
    """At the club door (see _porta for the modes). `lloc`: mao | contenidor | formigo | pati | soterrani; without it every reel gets another place."""
    a, b = MOOD[_lloc(v)]
    with lighting(a, b, -1, .16, .30): _porta(p, lt, dur, v, t, first)
def _porta(p, lt, dur, v, t, first):
    """At the club door. mode:
    "cash": a card is refused (no), cash gets in (ok) · "no": the bouncer says no (no), the money flies back (ok) · "surt": someone steps out for air, the door slams (no) · "preu": the price board flips a -> b at `flip`
    "tard": someone runs in too late (at) · "segell": stamp on the hand, price tag a / b (at, at2) · "gratis": the till shows EUR 0, a jar for donations · "ple": early birds are in, latecomers wait (at) · "adhesiu": sticker on the phone camera (at)
    "roba": jeans and sneakers are out (no), a 1920s look is in (ok; `look`: "leather" = black leather and a cap) · "edat": age sign `a`."""
    m = v.get("mode", "cash"); c = NEON[v.get("c", 2)]; no, ok = v.get("no", 1.2), v.get("ok", 2.2); wall = tuple(v["wall"]) if v.get("wall") else (58, 50, 84); n1, k1 = pop(lt, no), pop(lt, ok); beat = abs(math.sin(t * 6.4))
    shut = m == "surt" and lt > no; _hall(p, v, c, (0 if shut else .9) if m == "surt" else (.0 if m == "tard" else .75), t, wall)
    if m == "cash":
        bouncer(p, 560, 1410, t, 1.16, no=no < lt < ok); q = lt > ok
        def h(z, a, b): (wallet if q else lambda z, a, b: (z.rr(a - 40, b - 46, a + 34, b + 2, 6, (90, 150, 230), INK, 4), z.rr(a - 34, b - 38, a + 28, b - 28, 0, INK, None)))(z, a, b)
        shadow(p, 885, 1424, 70); person(p, 885, 1424 - (18 * beat if q else 0), 1.08, seed=1, t=t, **raver(1 + SHIFT[0]), dance=.8 if q else 0, flip=True, arms=(-60, 24), hold=h, face="open" if q else ("flat" if lt > no else "smile"), brow=-1 if no < lt < ok else 0, eyes_="happy" if q else "open")
        cross(p, 745, 1190, 52, n1 if not q else 0); tick(p, 745, 1180, 56, k1)
        if q: [coin(p, 640 + 90 * k + 10 * math.sin(t * 5 + k), 1040 - 26 * abs(math.sin(t * 6 + k)), 34, sq=math.cos(t * 6 + k)) for k in range(4)]
    elif m == "no":
        bouncer(p, 500, 1410, t, 1.2, no=lt > no); back = lt > ok
        shadow(p, 885, 1424, 70); person(p, 885, 1424, 1.06, seed=9, t=t, **raver(9 + SHIFT[0]), dance=.8 if back else 0, flip=True, arms=(-60, 50 if back else -40), face="open" if back else ("sad" if lt > no else "smile"), brow=0 if back or lt < no else -1.2, eyes_="happy" if back else "open")
        cross(p, 690, 1130, 58, n1)
        if back:
            for k in range(5): u = clamp((lt - ok) / .7 - .12 * k); z = ease_out(u); bill(p, 560 + (300 + 26 * k) * z, 1180 - 260 * math.sin(math.pi * z) * (1 - .12 * k) - 40 * z, .8, 20 * math.sin(t * 5 + k), "€") if u > 0 else None
    elif m == "surt":
        if not shut: p.c.save(); person(p, 320 + 330 * ease_out(prog(lt, .1, no - .3)), 1400, 1.1, seed=14, t=t, **raver(14 + SHIFT[0]), walk=1 if lt < no - .3 else 0, arms=(-50, -30), face="smile"); p.c.restore()
        else: sk = 8 * math.sin(lt * 60) * math.exp(-9 * (lt - no)); p.rr(190 + sk, 1080, 450 + sk, 1160, 10, (214, 40, 50), INK, 6); p.text(320 + sk, 1121, "NO RE-ENTRY", 50, WHITE, max_w=230); shadow(p, 660, 1410, 70); person(p, 660, 1400, 1.1, seed=14, t=t, **raver(14 + SHIFT[0]), flip=True, arms=(70, 74), face="open", brow=-1.4, eyes_="shock"); sweat(p, 660, 1000, t); p.glow(320, 1240, 300, WHITE, .5 * (1 - prog(lt, no, .3)))
        crowd(p, [900, 1010], 1440, t, .8, night=True, seed=3)
    elif m == "preu":
        fl = v.get("flip", 2.2); q = prog(lt, fl, .3); hi = q > .5; sq = max(.06, abs(math.cos(math.pi * q)))
        with p.at(320, 905, .95, sy=sq): p.rr(-150, -72, 150, 72, 16, (24, 22, 32), (214, 180, 90), 8); p.text(0, 2, v["b"] if hi else v["a"], 110, (255, 100, 80) if hi else (110, 240, 150), max_w=260)
        bouncer(p, 520, 1410, t, 1.1)
        for k, x in enumerate((690, 825, 960)): punk(p, x, 1430, .9, k, t, happy=not hi)
    elif m == "tard":
        a = v.get("at", 1.6); q = ease_out(prog(lt, .1, a)); x = 1180 - 520 * q; digits(p, 320, 900, v.get("a", "21:00") if lt < a else v.get("b", "21:01"), 1.05); board(p, 320, 1080, "SORRY", 1.0, (214, 40, 50), WHITE, pop(lt, a)); bouncer(p, 500, 1410, t, 1.16, no=lt > a)
        shadow(p, x, 1424, 70); person(p, x, 1424, 1.04, seed=16, t=t, **raver(16 + SHIFT[0]), walk=1 if lt < a else 0, flip=True, arms=(20, 40) if lt < a else (70, 74), face="open", brow=-1.3, eyes_="open" if lt < a else "shock", hold=lambda z, a_, b_: paper(z, a_, b_)); sweat(p, x, 1010, t)
    elif m == "segell":
        a, b = pop(lt, v.get("at", 1.2)), pop(lt, v.get("at2", 2.2)); bouncer(p, 500, 1410, t, 1.14); shadow(p, 735, 1424, 70); person(p, 735, 1424 - 14 * beat, 1.06, seed=11, t=t, **raver(11 + SHIFT[0]), dance=1, flip=True, arms=(-60, 66), face="open", eyes_="happy")
        with p.at(955, 1000, .8, rot=6): p.path(spline([(-90, 120), (-96, 0), (-70, -70), (0, -96), (70, -74), (92, 10), (84, 120)], True), (236, 180, 140), ol((210, 140, 100)), 6); p.ell(0, 20, 54, None, None, (90, 60, 200), 9, a=clamp(a)); p.star(0, 20, 34, (90, 60, 200)) if a > .3 else None
        board(p, 320, 960, v.get("a", ""), .8, (255, 206, 60), INK, a) if v.get("a") else None; board(p, 320, 1085, v.get("b", ""), .8, (110, 230, 150), INK, b) if v.get("b") else None
    elif m == "gratis":
        p.rr(480, 1230, 760, 1430, 8, (120, 78, 60), INK, 6); p.rr(470, 1210, 770, 1240, 6, (160, 110, 80), INK, 5); shadow(p, 640, 1440, 160); board(p, 620, 1330, "€0", .9, (110, 230, 150), INK, pop(lt, v.get("at", .8)))
        person(p, 560, 1210 + 112, 1.0, seed=8, t=t, legs=False, arms=(-30, 40), face="smile"); p.rr(684, 1130, 750, 1212, 12, (200, 226, 240), (110, 130, 150), 5, a=.8); [coin(p, 700 + 17 * (k % 3), 1196 - 13 * (k // 3), 13, sq=.9) for k in range(5)]; z = (t * .8) % 1; coin(p, 717, 1050 + 90 * z, 17, sq=math.cos(t * 9)); crowd(p, [860, 985], 1440, t, .96, night=True, seed=6, party=True)
    elif m == "ple":
        a = v.get("at", 1.6); q = lt > a; bouncer(p, 540, 1410, t, 1.16, no=q)
        if not q: crowd(p, [320 - 40 + 130 * (1 - prog(lt, 0, a)), 660, 780], 1430, t, .94, night=True, walk=1, seed=2)
        else: board(p, 320, 1080, "FULL", 1.1, (214, 40, 50), WHITE, pop(lt, a)); crowd(p, [700, 820, 940], 1440, t, .94, night=True, seed=12); sweat(p, 820, 1080, t)
    elif m == "adhesiu":
        a = v.get("at", 1.8); bouncer(p, 520, 1410, t, 1.16, arms=(-70, 30)); shadow(p, 930, 1424, 60); person(p, 930, 1424, 1.0, seed=6, t=t, **raver(6 + SHIFT[0]), flip=True, arms=(-60, 10), face="open" if lt > a else "smile", eyes_="shock" if a < lt < a + .8 else "open")
        with p.at(735, 1130, 1.5, rot=-7 + 3 * math.sin(t * 2)): p.rr(-60, -118, 60, 118, 18, (32, 30, 46), INK, 6); p.rr(-44, -102, -4, -38, 12, (56, 54, 72), None); [p.ell(-24, y, 12, None, (120, 160, 200), INK, 4) for y in (-86, -56)]; k = pop(lt, a); (p.ell(-24, -71, 36 * k, None, (255, 80, 150), WHITE, 6 * k), p.star(-24, -71, 18 * k, YEL)) if k > 0 else None
    elif m == "roba":
        q = lt > ok; bouncer(p, 500, 1410, t, 1.16, no=no < lt < ok, arms=(-70, 60) if no < lt < ok else (-70, -60)); x = 800; shadow(p, x, 1424, 74)
        if not q: person(p, x, 1424, 1.12, seed=1, t=t, flip=True, arms=(-60, -20), cut="tee", top=(110, 170, 230), legs_col=(70, 110, 180), face="flat" if lt > no else "smile", brow=-1 if lt > no else 0); cross(p, x, 1330, 66, n1); cross(p, x + 6, 1412, 40, pop(lt, no + .5))
        elif v.get("look") == "leather":
            j = 18 * beat; y = 1424 - j; person(p, x, y, 1.12, seed=1, t=t, flip=True, arms=(30, 70), cut="harness", top=(34, 30, 44), legs_col=(24, 22, 32), shoe="boot", style="leathercap", glasses=False, dance=.8, face="open", eyes_="happy", hold=glass)
            [p.star(x + a, 1010 + b, 18 + 6 * math.sin(t * 6 + a), YEL) for a, b in ((-130, 40), (130, 0), (-110, 240), (140, 220))]
        else: j = 18 * beat; person(p, x, 1424 - j, 1.12, seed=1, t=t, flip=True, arms=(30, 70), cut="jacket", top=(26, 24, 36), legs_col=(26, 24, 36), style="tophat", dance=.7, face="open", eyes_="happy", hold=glass); [p.star(x + a, 1010 + b, 18 + 6 * math.sin(t * 6 + a), YEL) for a, b in ((-130, 40), (130, 0), (-110, 240), (140, 220))]
    elif m == "edat":
        bouncer(p, 520, 1410, t, 1.18, arms=(-70, 40), hold=lambda z, a, b: (z.rr(a - 44, b - 50, a + 40, b + 4, 8, (190, 220, 240), INK, 4), z.ell(a - 24, b - 24, 11, None, (240, 190, 150), None), z.line([(a - 4, b - 34), (a + 28, b - 34)], INK, 4), z.line([(a - 4, b - 18), (a + 20, b - 18)], INK, 4))); shadow(p, 830, 1424, 66)
        person(p, 830, 1424, 1.04, seed=6, t=t, flip=True, arms=(-60, -30), face="smile"); board(p, 820, 960, v.get("a", "20+"), 1.1, (255, 206, 60), INK, pop(lt, v.get("at", .8)))
    _rope(p, t) if m in ("cash", "no") and False else None
def punk(p, x, y, s, k, t, happy=True):
    """Friendly punks with mohawks."""
    c = [(90, 230, 120), (255, 80, 170), (90, 180, 255)][k % 3]; j = 14 * abs(math.sin(t * 6 + k)) if happy else 0; shadow(p, x, y, 58 * s); person(p, x, y - j, s, seed=k * 3 + 2, t=t + k, flip=True, arms=(-60, 50 if happy else -40), face="open" if happy else "sad", brow=0 if happy else -1, cut=("vest", "harness", "tank")[k % 3], top=(40, 36, 48), legs_col=[(120, 40, 50), (60, 90, 70), (70, 60, 110)][k % 3], shoe="boot", style="mohawk", hair=c, glasses=False, beard=k % 3 == 1, dance=1.0 if happy else 0)

@functools.lru_cache(2)
def _terrat():
    """Roof terrace deck with parapet, chimneys, booth, crates and plants (foot of the wall y 1190), 1080 x 1920."""
    def d(p):
        r = _seed(15); c = (150, 78, 74)
        for x, w, h in ((40, 120, 200), (905, 140, 250)):
            p.rr(x, 1180 - h, x + w, 1190, 3, c, ol(c), 6); [p.rr(x + 6 + 38 * a - (16 if b % 2 else 0), 1186 - h + 20 * b, x + 38 + 38 * a - (16 if b % 2 else 0), 1202 - h + 20 * b, 2, mix(dark(c, .2), light(c, .2), r.random()), None, a=.8) for a in range(int(w // 38)) for b in range(h // 20 - 1)]; p.rr(x - 10, 1164 - h, x + w + 10, 1186 - h, 3, light(c, .15), ol(c), 5); [p.rr(x + 14 + 44 * a, 1130 - h, x + 40 + 44 * a, 1166 - h, 4, (206, 120, 84), INK, 4) for a in range(w // 48)]
        p.rr(-10, 1128, W + 10, 1192, 0, (98, 84, 116), INK, 6); p.rr(-10, 1116, W + 10, 1138, 3, (156, 142, 170), INK, 5); decor.stickers(p, 30, 1146, 1050, 1182, 26, 3, (98, 84, 116)); decor.tag(p, 220, 1160, .5, NEON[1], 4); decor.tag(p, 760, 1160, .5, NEON[3], 7)
        for j in range(12):
            y0, y1 = 1190 + 4 * j * j + 18 * j, 1190 + 4 * (j + 1) ** 2 + 18 * (j + 1); g = mix((150, 98, 78), (112, 70, 72), r.random()); p.rr(-10, y0, W + 10, y1, 0, g, dark(g, .5), 4); p.line([(0, y0 + 5), (W, y0 + 5)], light(g, .3), 3, .6)
            for _ in range(6): x = W * r.random(); p.curve([(x, y0 + (y1 - y0) * .3), (x + 80, y0 + (y1 - y0) * .5), (x + 190, y0 + (y1 - y0) * .4)], None, dark(g, .3), 3, .6)
            x = W * r.random(); p.line([(x, y0), (x, y1)], dark(g, .6), 5); [p.ell(x + q, (y0 + y1) / 2, 3, None, (60, 44, 54), None) for q in (-12, 12)]
        for _ in range(60): x, y, a = W * r.random(), 1230 + 400 * r.random(), 180 * r.random(); c = NEON[int(5 * r.random())]; p.poly([(x, y), (x + 13, y - 3), (x + 16, y + 5), (x + 2, y + 8)], c, None, a=.75)
    return layer(W, H, d)
def marato(p, lt, dur, v, t, first):
    """A party that outlives several nights: sun and moon race over the roofs while the dancers carry on (and slowly wilt). hores: number that counts up; until: second it stops; end: text shown then."""
    un = v.get("until", dur * .75); u = clamp(lt / un); n = v.get("nits", 3); ph = u * n; day = clamp(.5 - .8 * math.cos((ph + .02) * math.tau)); sky(p, day); a = (ph % 1) * math.tau - math.pi / 2
    sx, sy = 540 + 470 * math.cos(a - math.pi / 2 + math.pi / 2), 860 + 520 * math.sin(a); q = ph * math.tau; sun(p, 540 - 440 * math.cos(q / 1 - math.pi / 2), 860 - 440 * math.sin(q - math.pi / 2), .9, t); mx, my = 540 + 440 * math.cos(q - math.pi / 2), 860 + 440 * math.sin(q - math.pi / 2); p.ell(mx, my, 52, None, (250, 240, 214), None); p.ell(mx - 14, my - 10, 10, None, (222, 210, 186), None); p.ell(mx + 16, my + 14, 13, None, (222, 210, 186), None)
    p.image(skyline(True), 0, 620, a=1); p.image(skyline(False), 0, 620, a=day); p.image(_terrat(), 0, 0); beat = abs(math.sin(t * 6.4)); tired = clamp((lt - un * .55) / (un * .45)); ni = 1 - day
    p.rr(0, 1110, W, H, 0, grad(1110, H, (30, 16, 74), (16, 8, 40)), None, a=.42 * ni); decor.fairy(p, 905, t, 15, 54); q_ = NEON[int(t * 2) % 5]
    amb, key = mix((30, 16, 80), (255, 210, 150), day), mix(q_, (255, 240, 190), day)
    with lighting(amb, key, -1 if sx < 540 else 1, .12 * ni + .04, .32):
        for k, (x, sd) in enumerate(((236, 4), (440, 8), (640, 7), (850, 2))): j = 20 * abs(math.sin(t * 6.4 + k * 1.3)) * (1 - tired); person(p, x, 1262 - j, .56, seed=sd, t=t + k * .3, dance=1 - tired, **raver(sd + SHIFT[0]), arms=[(70, 20), (30, 74), (-40, 70), (74, 60)][k] if tired < .7 else (-60, -50), face="open" if tired < .7 else "flat", eyes_="happy" if k % 2 else "open")
        person(p, 540, 1226, .62, seed=5, t=t, legs=False, dance=.6, **raver(5 + SHIFT[0]), arms=(-20, 66 if beat > .4 else 30), face="smile")
        p.rr(400, 1130, 680, 1252, 10, (52, 42, 74), INK, 6); p.rr(388, 1116, 692, 1140, 5, (90, 78, 118), INK, 5); [p.ell(x, 1116, 44, 11, (28, 24, 40), INK, 4) for x in (456, 624)]; [p.rr(412 + 24 * k, 1238 - 14 - 68 * abs(math.sin(t * (5 + k * .6) + k)), 428 + 24 * k, 1238, 3, NEON[k % 5], None) for k in range(11)]
        for x in (372, 708): p.rr(x - 34, 1040, x + 34, 1252, 6, (40, 34, 56), INK, 5); [p.ell(x, y, 22 + 3 * beat, None, (96, 86, 126), INK, 4) for y in (1090, 1150, 1208)]
        if v.get("hores"): digits(p, 540, 918, f"{int(round(v['hores'] * u))} H", .9, (110, 240, 160) if u >= 1 else (255, 206, 60))
        for k, (x, sd) in enumerate(((130, 1), (330, 9), (752, 6), (950, 3))):
            w = tired if k in (1, 3) else tired * .25; j = 34 * abs(math.sin(t * 6.4 + k)) * (1 - w * .9); shadow(p, x, 1448, 78); up = [(70, 20), (74, 66), (10, 74), (68, 72)][k]; A = tuple(a - (a + 62) * w for a in up); person(p, x, 1448 - j, .98, seed=sd, t=t + k * .4, dance=1 - w, **raver(sd + SHIFT[0]), arms=A, face="open" if w < .6 else "flat", eyes_="happy" if k % 2 == 0 else ("open" if w < .6 else "closed"), talk=beat)
    if tired > .8: zzz(p, 385, 1040, t); zzz(p, 990, 1040, t + .4)
    p.glow(540, 1150, 560, q_, .26 * ni)

DECO = {"techno": ((52, 40, 96), 2), "disco": ((132, 46, 120), 0), "latin": ((196, 84, 56), 4), "punk": ((120, 40, 52), 0), "ski": ((90, 140, 190), 1), "house": ((40, 104, 120), 3), "chill": ((56, 110, 96), 3), "live": ((150, 98, 44), 4), "dnb": ((70, 46, 130), 1)}
def pisos(p, lt, dur, v, t, first):
    """A building cut open: every floor is a different party. rooms: list of rows, each a list of [kind, label]; kinds: DECO keys; focus: [row, col] lights one room (others dim) from `at`; pop rooms one after another until `until`."""
    R = v.get("rooms", [[["techno", "TECHNO"], ["house", "HOUSE"]], [["chill", "CHILL"]]]); sky(p, 0); moon(p, 940, 250); y0, y1 = v.get("y0", 900), 1440; h = (y1 - y0) / len(R); x0, x1 = 50, 1030; i = 0; tot = sum(len(r) for r in R); un = v.get("until", 1.4); fo = v.get("focus"); beat = abs(math.sin(t * 6.4))
    p.image(skyline(True), 0, 560); p.image(kiez.voravia(0.0), 0, 1420); p.glow(540, 1470, 620, (255, 190, 120), .4, ry=120); [tree(p, x, 1446, .9, (44, 74, 78)) for x in (-6, 1090)]
    p.poly([(x0 - 26, y0 - 6), (x0 + 60, y0 - 74), (x1 - 60, y0 - 74), (x1 + 26, y0 - 6)], (140, 70, 66), ol((140, 70, 66)), 6); p.rr(x0 - 16, y0 - 12, x1 + 16, y1 + 6, 4, (112, 92, 100), INK, 7); [p.rr(x, y0 - 128, x + 44, y0 - 66, 3, (150, 84, 74), INK, 5) for x in (210, 800)]; [p.ell(232 + 590 * q + 26 * z, y0 - 140 - 90 * z, 12 + 22 * z, None, (200, 190, 220), None, a=.35 * (1 - z), blur=7) for q in (0, 1) for z in [(t * .4 + q * .5) % 1]]; decor.fairy(p, y0 - 34, t, 15, 20)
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
                        else: person(p, X, d - 10 * s - jj, S, seed=i * 3 + q * 4, t=t + q, dance=0 if kind == "chill" else 1, **(raver(i * 3 + q * 4 + SHIFT[0]) if kind in ("techno", "house", "dnb", "disco") else {}), arms=(70 if q % 2 else 10, 72 if kind != "chill" else -40), face="open" if kind != "chill" else "smile", eyes_="happy" if q % 2 or kind == "chill" else "open", hold=glass if kind in ("latin", "ski") and q % 2 == 0 else None)
                    if foc < 1: p.path(G, (14, 10, 30), None, a=1 - foc)
            p.path(G, None, INK, 6)
            if lab and on > .6 and foc > .5: z = min(1.0, (c - a) / 330); q = pop(lt, un * (i - 1) / max(1, tot) + .12) if not first else 1; board(p, (a + c) / 2, d - 30 * z, lab, .62 * z * max(.7, min(1.15, s * 1.4)), NEON[n], INK, q)

def punks(p, lt, dur, v, t, first):
    """Three happy punks and a guitar on a small red stage; stage lights swing with the beat."""
    B = abs(math.sin(t * 8)); p.rr(0, 0, W, H, 0, grad(0, 1240, (34, 14, 34), (130, 30, 46)), None)
    for k in range(6): an = math.radians(90 + 34 * math.sin(t * 2 + k)); X = 90 + 180 * k; p.c.drawPath(poly([(X, 0), (X + 1300 * math.cos(an - .07), 1300 * math.sin(an - .07)), (X + 1300 * math.cos(an + .07), 1300 * math.sin(an + .07))]), p.paint(NEON[k % 5], .3, mode="Screen"))
    for sx in (110, 970): p.rr(sx - 96, 900, sx + 96, 1290, 10, (36, 32, 46), INK, 7); [p.ell(sx, y, r + 6 * B, None, (92, 88, 112), INK, 6) for y, r in ((1000, 52), (1170, 70))]
    p.rr(-20, 1300, W + 20, H, 0, grad(1300, H, (92, 40, 44), (26, 14, 26)), INK, 7)
    for k, x in enumerate((310, 540, 770)): punk(p, x, 1420, 1.2 if k == 1 else 1.06, k, t * 1.25)
    x, y = 540, 1420 - 14 * abs(math.sin(t * 7.5 + 1)); c = (240, 196, 60)
    with p.at(x + 6, y - 190, 1.2, rot=-24 + 5 * math.sin(t * 8)): p.rr(20, -9, 170, 9, 3, (120, 76, 54), INK, 4); p.rr(166, -18, 204, 18, 5, (40, 36, 46), INK, 4); p.path(soft([(-80, -56), (34, -18), (34, 18), (-80, 56), (-46, 0)], 10), c, ol(c), 5); [p.line([(-50, q), (170, q)], WHITE, 1.6, .8) for q in (-4, 0, 4)]
    from .partytoons import esquena
    tops = ((64, 34, 44), (38, 40, 54), (74, 40, 30), (40, 34, 58), (54, 30, 40)); hairs = ((232, 74, 140), (36, 30, 38), (96, 210, 120), (70, 46, 40), (70, 150, 232))
    for k, xx in enumerate((60, 300, 540, 790, 1020)):
        hop_ = 30 * abs(math.sin(t * 7 + k * .9)); u = [(-150, -470 - 30 * math.sin(t * 7 + k)), (150, -430 - 30 * math.cos(t * 7 + k))]
        esquena(p, xx, 1960 - hop_ + 30 * (k % 2), 1.05, t + k * .3, top=tops[k], hair=hairs[k], style=("bun", "short", "long")[k % 3], rim=(255, 110, 90), arms=u if k != 2 else None, lean=4 * math.sin(t * 3.5 + k))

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
