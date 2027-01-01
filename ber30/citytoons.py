"""Drawn city scenes: Brandenburg Gate, Alexanderplatz, Oberbaumbrücke, Drachenberg, S-Bahn at night, the historic party train, bed, phone, office, court, library, pool.
City landmarks follow real photos (columns, quadriga, brick towers, class 165 train in crimson and ochre)."""
import functools, math
import skia
from .common import W, H, clamp, ease_out, ease_back, prog
from .toonkit import *
from .toonparts import *
from . import decor
from .cartoon import _seed, _cloud, confetti
from .berlintoons import ubahn_side, sbahn_side, machine, _platform
from .nighttoons import crowd, bouncer, NEON

# ------------------------------------------------------------------ Brandenburg Gate
@functools.lru_cache(2)
def gate(day):
    """Six double-deep columns, entablature, stepped attic, green quadriga, two small side temples. 1000 x 640, foot at y 640."""
    c = (240, 214, 160) if day < .5 else (226, 214, 190); g = (92, 160, 140); o = ol(c)
    def d(p):
        for sd in (0, 1):                                                          # side temples
            x = 10 if not sd else 830; p.rr(x, 440, x + 160, 640, 0, dark(c, .35), o, 5); [p.rr(x + 10 + 36 * k, 470, x + 26 + 36 * k, 640, 2, c, o, 3) for k in range(5)]; p.poly([(x - 8, 440), (x + 80, 392), (x + 168, 440)], c, o, 5); p.rr(x - 8, 438, x + 168, 464, 2, light(c, .2), o, 4)
        p.rr(176, 280, 824, 640, 0, (60, 44, 70) if day < .5 else (150, 140, 136), None)
        for k in range(5): p.rr(196 + 126 * k + (0), 300, 300 + 126 * k, 640, 0, (44, 34, 66) if day < .5 else (170, 196, 214), None)
        for k in range(6):
            x = 190 + 117 * k; w = 52; p.rr(x - 6, 618, x + w + 6, 642, 2, light(c, .1), o, 4); p.rr(x, 300, x + w, 620, 3, skia.GradientShader.MakeLinear([(x, 0), (x + w, 0)], [rgba(dark(c, .3)), rgba(light(c, .35)), rgba(c), rgba(dark(c, .35))]), o, 4); [p.line([(x + 9 + 11 * q, 312), (x + 9 + 11 * q, 612)], dark(c, .3), 2.5, .6) for q in range(4)]; p.rr(x - 9, 284, x + w + 9, 304, 4, light(c, .3), o, 4)
        p.rr(168, 226, 832, 286, 0, grad(226, 286, light(c, .2), c), o, 5); [p.rr(182 + 40 * k, 236, 204 + 40 * k, 276, 0, dark(c, .18), None) for k in range(16)]; p.rr(156, 210, 844, 230, 2, light(c, .35), o, 5)
        p.rr(206, 164, 794, 212, 0, c, o, 5); p.rr(330, 128, 670, 168, 0, light(c, .1), o, 5); p.rr(348, 138, 652, 160, 0, dark(c, .15), None)
        for k in range(4):                                                         # quadriga: four horses, chariot, goddess with staff
            x = 420 + 42 * k; p.curve([(x - 16, 128), (x - 16, 92), (x - 4, 80), (x + 6, 54), (x + 20, 50), (x + 24, 62), (x + 14, 70), (x + 16, 128)], g, ol(g), 4, close=True)
        p.rr(476, 70, 530, 108, 6, dark(g, .1), ol(g), 4); p.curve([(486, 92), (490, 40), (503, 28), (516, 40), (520, 92)], light(g, .1), ol(g), 4, close=True); p.ell(503, 20, 10, None, light(g, .15), ol(g), 4); p.curve([(486, 60), (452, 30), (478, 44)], light(g, .1), ol(g), 3, close=True); p.curve([(520, 60), (554, 30), (528, 44)], light(g, .1), ol(g), 3, close=True); p.line([(540, 96), (540, -2)], ol(g), 6); p.ell(540, 6, 12, None, None, ol(g), 5)
    return layer(1000, 646, d)
def tor(p, lt, dur, v, t, first):
    """Brandenburg Gate. mode "festa": fireworks + crowd (zero: €0 sign) · "correr": runners by day, slow ones with a flag (flag), a snail overtakes · "ple": so full that the S-Bahn station sign gets crossed out (no)."""
    m = v.get("mode", "festa"); day = 1.0 if m == "correr" else 0.0; sky(p, day)
    if day: sun(p, 900, 330, .8, t); _cloud(p, 240 + 10 * t, 420, .9); _cloud(p, 700 + 8 * t, 300, .7)
    else: fireworks(p, lt, 6, 140, 520, 200)
    p.image(gate(day), 40, 610); p.glow(540, 1000, 560, (255, 214, 130), .35 if not day else 0); ground(p, 1236, day)
    if m == "festa":
        crowd(p, [70, 215, 360, 505, 650, 795, 940], 1390, t, .72, party=True, seed=2); crowd(p, [140, 300, 780, 930], 1470, t, .9, party=True, seed=9, flip=False); board(p, 540, 1290, "€0", 1.2, (110, 230, 150), INK, pop(lt, v.get("zero"))); confetti(p, t, 40)
    elif m == "correr":
        for k in range(5):
            x = 1000 - 205 * k - 40 + 46 * math.sin(lt * .8 + k); y = 1410 + 26 * (k % 2); shadow(p, x, y, 60); fl = k == 0 and v.get("flag", True)
            person(p, x, y, .96, seed=k * 3 + 1, t=t * .8 + k, walk=.8, arms=(30, 78 if fl else 20), face="open" if k % 2 else "smile", eyes_="happy" if k % 2 else "open", cut="tee", hold=_flag if fl else (_coffee2 if k == 2 else None)); p.rr(x - 27, y - 212, x + 27, y - 172, 4, WHITE, INK, 3); p.text(x, y - 192, str((27, 5, 90, 1, 44)[k]), 30, INK)
        snail(p, 120 + 74 * lt, 1462, 1.0, t)
    elif m == "ple":
        n = v.get("no", 1.4); [crowd(p, [40 + 125 * k + 20 * j for k in range(9)], 1330 + 46 * j, t, .74, seed=j * 7, flip=j % 2 == 0) for j in range(3)]
        p.line([(860, 1440), (860, 1010)], INK, 22); p.line([(860, 1440), (860, 1010)], (110, 114, 126), 14); p.rr(740, 912, 980, 1008, 12, (40, 90, 160), WHITE, 8); p.text(860, 962, "STATION", 56, WHITE, max_w=200); cross(p, 860, 960, 78, pop(lt, n))
def _flag(q, x, y): w = 8; q.line([(x, y + 30), (x, y - 150)], (200, 180, 150), 8); q.curve([(x, y - 150), (x + 50, y - 160), (x + 100, y - 142), (x + 100, y - 84), (x + 50, y - 98), (x, y - 88)], (255, 206, 60), ol((255, 206, 60)), 4, close=False); q.text(x + 50, y - 122, "SLOW", 32, INK)
def _coffee2(q, x, y): q.poly([(x - 16, y - 50), (x + 16, y - 50), (x + 12, y), (x - 12, y)], WHITE, INK, 4); q.rr(x - 19, y - 60, x + 19, y - 48, 4, (120, 76, 54), INK, 3)
def snail(p, x, y, s, t):
    with p.at(x, y, s):
        st = 8 * math.sin(t * 6); c = (190, 170, 120); p.curve([(-80 - st, 0), (-60, -16), (30, -20), (52, -60), (76, -66), (84, -40), (66, 0)], c, ol(c), 5, close=True); p.ell(-8, -52, 46, None, (206, 116, 84), ol((206, 116, 84)), 5); p.ell(-8, -52, 26, None, None, ol((206, 116, 84)), 5); p.ell(-8, -52, 9, None, ol((206, 116, 84)), None)
        for a in (62, 82): p.line([(a, -60), (a + 8, -92)], ol(c), 5); p.ell(a + 9, -96, 8, None, WHITE, INK, 3)
        p.rr(-34, -72, 18, -34, 4, WHITE, INK, 3); p.text(-8, -53, "1", 34, INK)

# ------------------------------------------------------------------ hill and bridge at midnight
def turo(p, lt, dur, v, t, first):
    """Drachenberg at midnight: dark hill over the whole city. pack: [seconds] when tea, blanket and torch appear; zero: second of the €0 sign."""
    sky(p, 0); fireworks(p, lt, 7, 200, 640, 170); p.image(skyline(True), 0, 720); p.rr(0, 1236, W, 1300, 0, (30, 24, 60), None)
    p.path(spline([(-60, 1330), (200, 1230), (540, 1196), (860, 1226), (1140, 1320), (1140, H + 60), (-60, H + 60)], True), grad(1196, H, (46, 74, 66), (16, 24, 36)), (20, 26, 40), 7); r = _seed(4)
    for k in range(60): x, y = W * r.random(), 1300 + 500 * r.random(); p.line([(x, y), (x + 5, y - 18)], (72, 108, 84), 4, .7)
    P = v.get("pack"); q = [pop(lt, a) for a in P] if P else [0, 0, 0]
    if q[1] > 0: p.path(soft([(190, 1420), (880, 1420), (950, 1476), (120, 1476)], 14), (206, 74, 70), ol((206, 74, 70)), 6, a=min(1, q[1])); [p.line([(240 + 105 * k, 1422), (190 + 125 * k, 1474)], (250, 220, 200), 7, .8 * min(1, q[1])) for k in range(7)]
    for k, (x, sd) in enumerate(((300, 1), (470, 8), (650, 5), (820, 12))):
        shadow(p, x, 1440, 60); h = (lambda z, a, b: _coffee2(z, a, b)) if k % 2 == 0 and (not P or q[0] > 0) else None
        person(p, x, 1440, .98, seed=sd, t=t + k, arms=(60 if k % 2 else -40, 72 if not h else 20), face="open", eyes_="happy" if k % 2 else "open", look=(0, -1), hold=h)
    if q[0] > 0: [p.curve([(330 + 350 * z + 8 * math.sin(t * 3), 1160), (322 + 350 * z, 1130), (336 + 350 * z, 1100)], None, WHITE, 6, .6) for z in (0, 1)]
    if q[2] > 0: x, y = 905, 1370; p.c.drawPath(poly([(x, y), (x - 420, y - 330), (x - 260, y - 470)]), p.paint((255, 246, 190), .35 * min(1, q[2]), blur=10, mode="Screen")); p.rr(x - 26, y - 20, x + 60, y + 18, 8, (70, 74, 92), INK, 5); p.ell(x - 26, y, 12, 24, (255, 246, 190), INK, 4)
    board(p, 540, 1080, "€0", 1.5, (110, 230, 150), INK, pop(lt, v.get("zero")))
@functools.lru_cache(2)
def _oberbaum(ni=True):
    """Oberbaumbrücke: red-brick arches, covered walkway arcade, two towers with pointed roofs. 1080 x 560, water line at y 560."""
    c = (168, 82, 70) if ni else (196, 98, 72); o = ol(c)
    def d(p):
        p.rr(-10, 330, W + 10, 450, 0, c, o, 5)
        for k in range(18): x = -10 + 62 * k; g = soft([(x + 10, 446), (x + 10, 366), (x + 31, 346), (x + 52, 366), (x + 52, 446)], 12); p.path(g, (255, 206, 120) if ni else (110, 70, 66), o, 4)
        p.rr(-10, 316, W + 10, 334, 0, light(c, .2), o, 4); p.rr(-10, 446, W + 10, 474, 0, light(c, .1), o, 5)
        for k in range(5): x = 20 + 215 * k; p.poly([(x - 36, 470), (x + 36, 470), (x + 46, 566), (x - 46, 566)], dark(c, .12), o, 5)
        for k in range(-1, 5): x = 20 + 215 * k; p.curve([(x + 40, 566), (x + 60, 500), (x + 107, 478), (x + 155, 500), (x + 176, 566)], dark(c, .55), o, 5)
        for x in (390, 690):
            p.rr(x - 48, 120, x + 48, 470, 0, light(c, .06), o, 6); p.poly([(x - 60, 124), (x, -20), (x + 60, 124)], dark(c, .2), o, 6); p.rr(x - 60, 112, x + 60, 134, 3, light(c, .25), o, 5); [p.rr(x + a - 9, b, x + a + 9, b + 54, 8, (255, 206, 120) if ni else (80, 56, 66), o, 4) for a in (-22, 22) for b in (170, 260)]; p.line([(x, -20), (x, -52)], o, 6)
    return layer(W, 570, d)
def pont(p, lt, dur, v, t, first):
    """Oberbaumbrücke at midnight: the U1 rolls over the top, fireworks mirrored in the Spree, a couple on the bank."""
    sky(p, 0); fireworks(p, lt, 7, 170, 560, 190); p.image(skyline(True), 0, 560, a=.8); im = ubahn_side(2); k = .34; p.c.save(); p.c.translate(-500 + 180 * lt, 996 - 428 * k); p.c.scale(k, k); p.image(im); p.c.restore(); p.image(_oberbaum(), 0, 660)
    p.rr(-20, 1222, W + 20, H, 0, grad(1222, H, (52, 44, 104), (12, 14, 44)), None); p.c.save(); p.c.clipRect(skia.Rect.MakeLTRB(0, 1224, W, H)); p.c.translate(0, 2448); p.c.scale(1, -1); q = p.paint(WHITE, .33); p.c.saveLayer(None, q); fireworks(p, lt, 7, 170 + 620, 560 + 560, 190); p.image(_oberbaum(), 0, 660); p.c.restore(); p.c.restore()
    r = _seed(9); [p.line([(x, y), (x + 60 + 60 * r.random(), y)], (150, 170, 240), 4, .35 + .25 * math.sin(t * 3 + y)) for x, y in ((W * r.random() - 60, 1240 + 260 * r.random()) for _ in range(38))]
    p.rr(-20, 1436, W + 20, H, 0, (40, 34, 58), INK, 6); shadow(p, 480, 1450, 60); person(p, 480, 1450, 1.0, seed=5, t=t, arms=(-50, 60), face="open", look=(0, -1)); shadow(p, 610, 1450, 60); person(p, 610, 1450, 1.0, seed=12, t=t + 1, arms=(66, -30), face="open", eyes_="happy", look=(0, -1))

# ------------------------------------------------------------------ Alexanderplatz
def rocket(q, x, y, s=1.0): q.line([(x, y + 40 * s), (x, y - 110 * s)], (200, 170, 120), 7 * s); q.rr(x - 15 * s, y - 130 * s, x + 15 * s, y - 50 * s, 5, (230, 52, 60), INK, 4); q.poly([(x - 20 * s, y - 128 * s), (x, y - 170 * s), (x + 20 * s, y - 128 * s)], (255, 206, 60), INK, 4); q.line([(x - 13 * s, y - 80 * s), (x + 13 * s, y - 100 * s)], WHITE, 6 * s)
def alex(p, lt, dur, v, t, first):
    """Alexanderplatz with the TV tower. mode "bossa": an officer finds the rocket in the bag (no) · "hores": the clock runs from 18:00 to 06:00 and the ban sign stays (at) · "edat": 18+ gets the rocket, a kid gets a sparkler (at)."""
    m = v.get("mode", "bossa"); u = prog(lt, .2, dur - .8) if m == "hores" else 0; day = .55 * clamp((u - .75) * 4); sky(p, day); moon(p, 900 - 260 * u, 330 + 200 * u, 1 - day); p.image(skyline(True, False), 0, 720); tv_tower(p, 330, 1240, 1.06); ground(p, 1236, .12 + .3 * day)
    if m == "bossa":
        n = v.get("no", 1.6); up = ease_back(prog(lt, n - .35, .4)); c = (70, 130, 190); shadow(p, 760, 1430, 80); person(p, 800, 1430, 1.1, seed=1, t=t, flip=True, arms=(70, 74) if lt > n else (-60, -50), face="o" if lt > n else "smile", eyes_="shock" if lt > n else "open", brow=-1 if lt > n else 0); shadow(p, 420, 1430, 80)
        person(p, 420, 1430, 1.16, seed=10, t=t, arms=(-60, 26), face="flat", brow=.6, cut="jacket", top=(36, 60, 110), legs_col=(30, 40, 74), style="cap", hair=(30, 48, 96), beard=False); rocket(p, 610, 1330 - 120 * up, 1.1) if up > 0 else None
        p.path(soft([(530, 1300), (690, 1300), (706, 1432), (514, 1432)], 20), c, ol(c), 6); p.curve([(560, 1300), (570, 1250), (650, 1250), (660, 1300)], None, ol(c), 9); p.rr(560, 1350, 660, 1410, 8, light(c, .2), ol(c), 4); cross(p, 610, 1130, 74, pop(lt, n + .1))
    elif m == "hores":
        clock(p, 770, 1080, 124, 6 + 12 * u); a = pop(lt, v.get("at", .4))
        with p.at(520, 1330, max(.01, a)): p.line([(0, 110), (0, 0)], (120, 124, 140), 14); p.ell(0, -60, 100, None, WHITE, (220, 40, 50), 24); rocket(p, 0, -20, .7); p.line([(-68, -128), (68, 8)], (220, 40, 50), 22)
        crowd(p, [220, 340], 1440, t, .8, seed=4)
    else:
        a = v.get("at", 1.0); shadow(p, 420, 1430, 80); person(p, 420, 1430, 1.16, seed=9, t=t, arms=(-60, 40), face="smile", hold=rocket); board(p, 420, 930, "18+", 1.0, (255, 206, 60), INK, pop(lt, a)); shadow(p, 780, 1430, 54); person(p, 780, 1430, .74, seed=6, t=t, flip=True, arms=(-60, 62), face="open", eyes_="happy", hold=lambda z, x, y: (z.line([(x, y), (x, y - 90)], (120, 120, 130), 5), [z.line([(x, y - 90), (x + 44 * math.cos(k * .7 + t * 9), y - 90 + 44 * math.sin(k * .7 + t * 9))], (255, 230, 140), 4) for k in range(9)], z.glow(x, y - 90, 110, (255, 220, 120), .8)))

# ------------------------------------------------------------------ S-Bahn at night, party train
def _viaduct(p, y, day=0.0):
    c = mix((120, 66, 70), (190, 110, 84), day); o = ol(c); p.rr(-20, y, W + 20, 1240, 0, c, o, 6); p.rr(-20, y - 12, W + 20, y + 14, 0, light(c, .25), o, 5)
    for k in range(4): x = 20 + 275 * k; g = soft([(x, 1244), (x, y + 110), (x + 60, y + 50), (x + 160, y + 50), (x + 220, y + 110), (x + 220, 1244)], 50); p.path(g, grad(y + 50, 1240, (40, 28, 56), (92, 60, 80)), o, 6); p.glow(x + 110, y + 190, 130, (255, 190, 100), .35)
def taxi(p, x, y, s=1.0):
    """Berlin taxi: cream saloon."""
    c = (240, 228, 188); o = ol((190, 170, 120))
    with p.at(x, y, s):
        shadow(p, 0, 2, 200, 16); p.path(spline([(-190, -40), (-184, -92), (-120, -104), (-70, -160), (60, -164), (118, -108), (182, -94), (194, -40)], True), c, o, 6); p.path(soft([(-100, -106), (-60, -148), (-6, -148), (-6, -106)], 10), (90, 120, 146), o, 4); p.path(soft([(8, -106), (8, -148), (54, -150), (96, -106)], 10), (90, 120, 146), o, 4); p.rr(-34, -190, 34, -162, 6, (255, 206, 60), INK, 4); p.text(0, -176, "TAXI", 24, INK)
        for q in (-112, 112): p.ell(q, -26, 34, None, (40, 36, 46), INK, 5); p.ell(q, -26, 14, None, (190, 190, 200), None)
        p.ell(184, -72, 10, 14, (255, 244, 190), o, 3); p.glow(200, -72, 90, (255, 240, 180), .5)
def sbahn_nit(p, lt, dur, v, t, first):
    """The S-Bahn glides over the brick viaduct all night while the taxis below stand still. mode "taxi" | "anell": a clock, a new train every pass (cada: label) | "casa": sleepy passenger gets home (zero)."""
    m = v.get("mode", "taxi"); sky(p, 0); moon(p); (fireworks(p, lt, 4, 160, 460, 150) if v.get("focs", True) else None); p.image(skyline(True), 0, 520); y = 940; per = v.get("per", 2.4); u = (lt / per + .32) % 1; im = sbahn_side(2); k = .5
    if m != "casa": p.c.save(); p.c.translate(-1240 + (W + 1300) * u, y - 460 * k); p.c.scale(k, k); p.image(im, blur=(5, 0)); p.c.restore()
    _viaduct(p, y); ground(p, 1236, .05)
    if m == "taxi":
        taxi(p, 210, 1420, .95); taxi(p, 600, 1420, .95); taxi(p, 985, 1420, .95); shadow(p, 420, 1470, 60); person(p, 420, 1476, .92, seed=9, t=t, arms=(-50, 74), face="open", look=(.2, -1)); n = pop(lt, v.get("no", 1.0)); cross(p, 760, 1330, 74, n)
    elif m == "anell": clock(p, 540, 1130, 108, 11 + 6 * clamp(lt / max(1, dur - .6))); board(p, 540, 1330, v.get("cada", "EVERY 10 MIN"), 1.0, (255, 206, 60), INK, pop(lt, v.get("at", .8))); crowd(p, [150, 270], 1440, t, .9, party=True); crowd(p, [830, 950], 1440, t, .9, party=True, seed=6)
@functools.lru_cache(1)
def _wagon():
    """Fittings of the old carriage: roof ribs, luggage nets, leather straps, small enamel plates, wood grain."""
    def d(p):
        c = (214, 214, 190); [p.line([(x, 0), (x, 600)], dark(c, .22), 7, .7) for x in range(20, W, 130)]; [p.line([(x + 6, 0), (x + 6, 600)], WHITE, 3, .5) for x in range(20, W, 130)]; [p.ell(20 + 130 * i, 60 + 90 * j, 4, None, dark(c, .4), None) for i in range(9) for j in range(6)]
        p.line([(-10, 470), (W, 470)], INK, 14); p.line([(-10, 470), (W, 470)], (214, 180, 100), 8); [(p.line([(x, 470), (x, 548)], (120, 74, 50), 9), p.path(soft([(x - 24, 548), (x + 24, 548), (x + 16, 594), (x - 16, 594)], 9), None, (90, 56, 44), 9)) for x in range(90, W, 180)]
    return layer(W, 700, d)
def tren_vell(p, lt, dur, v, t, first):
    """Inside the old class 165 train (wooden walls, green benches, round lamps): a toast, fireworks in the windows, nobody mentions the toilet. mode "brindis" | "wc": everybody crosses their legs, WC sign crossed (no) | "wc2": the break: a dash to the door (at)."""
    m = v.get("mode", "brindis"); jig = 3 * math.sin(t * 15) + 2 * math.sin(t * 26); WD = (150, 88, 56); o = ol(WD); beat = abs(math.sin(t * 6))
    with p.at(0, jig):
        p.rr(-20, -20, W + 20, H, 0, grad(0, 900, (196, 206, 184), (236, 232, 206)), None); p.image(_wagon(), 0, 0); [(p.ell(150 + 260 * k, 330, 54, 26, (255, 246, 206), (150, 150, 130), 5), p.glow(150 + 260 * k, 350, 240, (255, 236, 170), .4)) for k in range(4)]; p.rr(-20, 600, W + 20, 1240, 0, grad(600, 1240, light(WD, .12), dark(WD, .1)), None); p.image(_panels(WD), 0, 600)
        for k in range(3):
            x0, x1 = 50 + 340 * k, 350 + 340 * k; g = soft([(x0, 660), (x1, 660), (x1, 1000), (x0, 1000)], 26); p.path(g, grad(660, 1000, (18, 16, 48), (66, 46, 104)), None)
            with inside(p, g):
                fireworks(p, lt, 5, 700, 860, 110) if v.get("focs", True) else None; [p.rr((q * 170 - t * 260) % 1500 - 200, 920 - 30 * (q % 3), (q * 170 - t * 260) % 1500 - 90, 1010, 0, (34, 28, 62), None) for q in range(9)]; p.poly([(x0 + 40, 1010), (x0 + 130, 650), (x0 + 170, 650), (x0 + 80, 1010)], WHITE, None, a=.1)
            p.path(g, None, o, 16); p.path(g, None, light(WD, .3), 6)
        p.rr(-20, 1236, W + 20, H, 0, grad(1236, H, (84, 116, 104), (34, 48, 56)), o, 5); [p.path(soft([(a, 1130), (a + 200, 1130), (a + 200, 1330), (a, 1330)], 26), grad(1130, 1330, (76, 140, 112), (40, 88, 78)), ol((50, 110, 92)), 6) for a in (-60, 170, 720, 950)]
    n = v.get("no", 1.2); wc = m == "wc" and lt > n
    for k, (x, sd) in enumerate(((200, 5), (400, 1), (640, 10), (850, 3))):
        if m == "wc2":
            q = ease_out(prog(lt, v.get("at", 1.4) + .1 * k, .9)); X = x + 1100 * q; shadow(p, X, 1430, 60); person(p, X, 1430 - 10 * abs(math.sin(t * 16)) * (1 if q == 0 else 0), .98, seed=sd, t=t * 1.6 + k, walk=1.2 if q > 0 else 0, arms=(-100, -78) if q == 0 else (30, 40), face="o" if q == 0 else "open", brow=-1.2, eyes_="open")
        else: shadow(p, x, 1430, 60); jj = (6 * abs(math.sin(t * 15 + k)) if wc else 18 * beat * (k % 2)); person(p, x + (4 * math.sin(t * 24 + k) if wc else 0), 1430 - jj, .98, seed=sd, t=t + k, arms=(-104, -76) if wc else (-40, 60 + 12 * beat), face="flat" if wc else "open", brow=-1.2 if wc else 0, eyes_="open" if wc or k % 2 else "happy", hold=None if wc else glass); sweat(p, x, 1080, t + k * .3) if wc else None
    if m != "brindis":
        c = pop(lt, n) if m == "wc" else 1; p.rr(480, 1012, 600, 1112, 12, (40, 100, 180), WHITE, 6); p.text(540, 1062, "W C", 58, WHITE, max_w=96); cross(p, 540, 1062, 56, c) if m == "wc" else tick(p, 620, 1010, 46, pop(lt, v.get("at", 1.4)))
    if m == "brindis" and v.get("focs", True): confetti(p, t, 26)

# ------------------------------------------------------------------ home, phone, office
def _room(p, day=0.0, c=(96, 84, 140), seed=0):
    q = tuple(int(z) for z in mix(c, (236, 214, 180), day)); p.image(decor.room_wall(q, round(day, 1), seed), 0, 0)
@functools.lru_cache(3)
def _panels(c):
    def d(p):
        decor.grain(p, 0, 0, W, 640, c, 60, 7); [(p.line([(q * 72, 0), (q * 72, 640)], dark(c, .4), 4, .7), p.line([(q * 72 + 4, 0), (q * 72 + 4, 640)], light(c, .3), 2.5, .5)) for q in range(16)]
    return layer(W, 640, d)
def _window(p, x, y, w, h, lt, t, day=0.0, focs=False):
    p.rr(x, y, x + w, y + h, 8, grad(y, y + h, mix((16, 16, 50), (120, 186, 236), day), mix((70, 48, 110), (236, 240, 232), day)), None)
    with inside(p, poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])):
        if focs: fireworks_box(p, lt, x, y, w, h)
        from . import kiez; kiez.vista(p, x, y, x + w, y + h, day)
        if day > 0: sun(p, x + w * .7, y + h * .9 - h * .55 * day, .6, t)
        if day < .6 and not focs: p.ell(x + w * .22, y + h * .22, 24, None, (255, 244, 206), None)
    p.rr(x, y, x + w, y + h, 8, None, (240, 232, 220), 16); p.line([(x + w / 2, y), (x + w / 2, y + h)], (240, 232, 220), 11); p.rr(x - 16, y + h, x + w + 16, y + h + 18, 4, (240, 232, 220), INK, 3)
def fireworks_box(p, lt, x, y, w, h): [firework(p, x + w * (.2 + .3 * k), y + h * (.3 + .18 * (k % 2)), lt, min(w, h) * .3, k, 1.3) for k in range(3)]
def llit(p, lt, dur, v, t, first):
    """In bed while the others party. focs: fireworks in the window ("all": also after waking up); wake: second the alarm rings (hora = text on the clock), then out of bed and dancing (`ball`); dormir only: no wake."""
    w = v.get("wake"); up = w is not None and lt > w; day = float(v.get("day", 0)) if w is None else ease_out(prog(lt, w - .4, .6)) * float(v.get("day", 1)); _room(p, day, seed=90); decor.furnish(p, t, 'bed'); _window(p, 660, 760, 300, 330, lt, t, day, v.get("focs", False) and (not up or v["focs"] == "all")); B = (120, 80, 66); beat = abs(math.sin(t * 6.4))
    p.rr(90, 1040, 130, 1440, 8, B, ol(B), 5); p.rr(90, 1250, 800, 1330, 8, B, ol(B), 6); p.rr(760, 1240, 800, 1440, 8, B, ol(B), 5); p.path(soft([(126, 1160), (780, 1160), (786, 1262), (126, 1262)], 30), (240, 236, 246), (170, 160, 190), 5); p.path(soft([(140, 1100), (330, 1100), (336, 1178), (136, 1178)], 36), WHITE, (170, 160, 190), 5); Q = (90, 120, 210)
    if not up:
        br = 7 * math.sin(t * 2.2); p.c.save(); p.c.clipRect(skia.Rect.MakeLTRB(0, 0, W, 1258)); p.c.translate(620, 1300); p.c.rotate(-64); person(p, 0, 0, .92, seed=v.get("seed", 9), extra=9, t=0, legs=False, arms=(-80, -80), face="smile", eyes_="closed", cut="tee", top=(180, 190, 230)); p.c.restore(); p.path(spline([(300, 1262), (310, 1150 - br), (420, 1112 - br), (600, 1120 - br), (760, 1140), (800, 1262), (790, 1320), (300, 1320)], True), Q, ol(Q), 6); [p.star(400 + 110 * k, 1200 + 40 * (k % 2), 17, light(Q, .5)) for k in range(4)]; [p.curve([(360 + 120 * k, 1140 - br), (380 + 118 * k, 1220), (352 + 124 * k, 1306)], None, dark(Q, .35), 6, .5) for k in range(4)]; p.path(spline([(300, 1262), (306, 1170 - br), (400, 1118 - br), (470, 1112 - br), (400, 1190), (372, 1300), (310, 1310)], True), light(Q, .45), ol(Q), 5); zzz(p, 330, 1000, t)
    else:
        p.path(spline([(420, 1262), (440, 1190), (560, 1160), (700, 1180), (790, 1262), (780, 1330), (430, 1320)], True), Q, ol(Q), 6); j = 26 * beat if v.get("ball", True) else 0; shadow(p, 560, 1450, 80); person(p, 560, 1450 - j, 1.14, seed=v.get("seed", 9), t=t, arms=(60, 74), face="open", eyes_="happy", cut="tee", top=(255, 90, 160), hold=v.get("_h")); notes(p, t, 560, 1030, 4, 250) if v.get("ball", True) else None
    x, y = 905, 1290; p.rr(840, 1310, 990, 1440, 8, B, ol(B), 6); r = 9 * math.sin(t * 60) if up and lt < w + .9 else 0
    with p.at(x + r, y - 10): digits(p, 0, -26, v.get("hora", "9:55") if up or w is None else v.get("hora0", "3:00"), .62, (255, 80, 60)); [p.line([(sd * 88, -60), (sd * 118, -84)], YEL, 8) for sd in (-1, 1)] if r else None
def mobil(p, lt, dur, v, t, first):
    """Friends on the sofa all staring at one giant phone. The counter hits the hour (`at`), tickets rain down. hora, dia (small text on the screen)."""
    a = v.get("at", 1.8); go = lt > a; _room(p, .35, (70, 90, 150)); decor.furnish(p, t, 'sofa'); S = (190, 84, 90); beat = abs(math.sin(t * 7))
    with p.at(540, 1060, 1.0, rot=2 * math.sin(t * 1.6) + (6 * math.sin(t * 40) if 0 < lt - a < .35 else 0)):
        p.rr(-170, -170, 170, 330, 36, (24, 22, 34), INK, 8); p.rr(-150, -146, 150, 310, 22, grad(-146, 310, (120, 70, 200), (240, 90, 150)) if go else grad(-146, 310, (50, 60, 110), (90, 80, 150)), None); p.rr(-46, -160, 46, -140, 10, (10, 8, 18), None); p.text(0, -86, v.get("dia", "MON 28 DEC"), 44, WHITE, max_w=260); p.text(0, 10, v.get("hora", "10:00") if go else v.get("hora0", "9:59"), 110, WHITE, max_w=260); k = 1 + .06 * beat if go else 1
        with p.at(0, 130, k): p.rr(-120, -44, 120, 44, 22, (110, 230, 150) if go else (120, 116, 150), INK, 5); p.text(0, 0, "GET TICKET", 42, INK if go else (190, 186, 210), max_w=200)
    p.path(soft([(60, 1330), (1020, 1330), (1040, 1480), (40, 1480)], 40), S, ol(S), 7)
    for k, (x, sd) in enumerate(((170, 9), (340, 3), (745, 6), (915, 1))): j = 34 * abs(math.sin(t * 7 + k)) if go else 0; person(p, x, 1500 - j, .98, seed=sd, t=t + k, legs=False, arms=(66, 74) if go else (-50, 24), face="open" if go else "flat", eyes_="happy" if go and k % 2 else "open", look=(.6 if x < 540 else -.6, -.2), hold=None if go else phone)
    p.path(soft([(30, 1420), (1050, 1420), (1050, 1510), (30, 1510)], 34), light(S, .1), ol(S), 7)
    if go: [ticket(p, 90 + (k * 197) % 940, 720 + ((k * 151 + (lt - a) * 420) % 620), .7, 20 * math.sin(t * 3 + k), [(255, 206, 60), (110, 230, 150), (255, 140, 190)][k % 3], "€0") for k in range(9)]
def calendari(p, lt, dur, v, t, first):
    """The calendar loses its holidays. mode "cau": four red days fall off and one is caught (at) · "cap": the red days sit on Saturday and Sunday (at: [s, s, s]) · "platja": four days off at the desk turn into a hammock (at)."""
    m = v.get("mode", "cau"); _room(p, .75, (120, 130, 180)); a = v.get("at", 1.6)
    if m == "platja":
        q = ease_out(prog(lt, a, .4)); shadow(p, 540, 1470, 330)
        if q < 1: p.rr(300, 1240, 800, 1270, 6, (178, 124, 80), ol((178, 124, 80)), 6); [p.rr(x, 1270, x + 24, 1440, 3, (150, 100, 66), INK, 4) for x in (320, 756)]; person(p, 560, 1330, 1.0, seed=7, t=t, legs=False, arms=(-20, -10), face="flat", brow=-.8, cut="shirt"); p.rr(590, 1130, 740, 1240, 8, (60, 64, 84), INK, 5); r = _seed(3); [p.rr(330 + 6 * r.random(), 1216 - 20 * k, 440, 1238 - 20 * k, 2, (250, 246, 230), (150, 140, 130), 3) for k in range(9)]
        if q > 0:
            p.rr(0, 0, W, H, 0, grad(0, 1240, (110, 200, 240), (240, 246, 226)), None, a=q); sun(p, 880, 480, 1.0 * q, t); p.rr(-20, 1150, W + 20, 1250, 0, (60, 160, 200), None, a=q); p.rr(-20, 1236, W + 20, H, 0, grad(1236, H, (246, 220, 160), (214, 170, 110)), None, a=q)
            for x, sd in ((130, 1), (950, -1)): p.limb([(x, 1450), (x + 20 * sd, 1200), (x + 60 * sd, 940)], (150, 104, 70), 30, ol((150, 104, 70)), 5); [p.curve([(x + 60 * sd, 940), (x + 60 * sd + 130 * math.cos(k), 900 + 90 * math.sin(k)), (x + 60 * sd + 170 * math.cos(k), 980 + 90 * math.sin(k))], None, (70, 160, 90), 26) for k in (-2.6, -1.8, -1.0, -.4, .3, 3.0)]
            sw = 12 * math.sin(t * 1.8); p.curve([(200, 1130), (360, 1300 + sw), (540, 1350 + sw), (720, 1300 + sw), (880, 1130)], (255, 120, 90), ol((255, 120, 90)), 7, close=True)
            with p.at(560, 1290 + sw, rot=-68): person(p, 0, 140, .92, seed=7, t=t, legs=True, arms=(110, 60), face="smile", eyes_="closed", cut="tee", top=(255, 206, 60)); 
            p.curve([(210, 1140), (370, 1330 + sw), (540, 1384 + sw), (710, 1330 + sw), (870, 1140)], None, (255, 120, 90), 44); p.curve([(210, 1140), (370, 1330 + sw), (540, 1384 + sw), (710, 1330 + sw), (870, 1140)], None, (255, 190, 150), 12)
        return
    x0, y0 = 150, 905; cw, ch = 112, 96; p.rr(x0 - 24, y0 - 40, x0 + 7 * cw + 24, y0 + 4 * ch + 24, 18, (0, 0, 0), None, a=.25, blur=14); p.rr(x0 - 24, y0 - 46, x0 + 7 * cw + 24, y0 + 4 * ch + 18, 18, (252, 250, 242), (100, 90, 110), 7); p.rr(x0 - 24, y0 - 46, x0 + 7 * cw + 24, y0 + 26, 14, (214, 50, 50), (120, 30, 40), 5); [p.text(x0 + (k + .5) * cw, y0 - 8, d, 40, WHITE, "mont") for k, d in enumerate("MTWTFSS")]
    H4 = [(1, 1), (3, 2), (0, 3), (4, 3)]; at3 = a if isinstance(a, list) else [a] * 3; W3 = [(5, 1), (6, 2), (5, 3), (6, 3)]
    for j in range(1, 4):
        for k in range(7): x, y = x0 + k * cw, y0 + 30 + (j - 1) * (ch + 22) + 6; p.rr(x + 6, y, x + cw - 6, y + ch + 8, 10, (238, 232, 244) if k > 4 else (246, 244, 236), (206, 198, 206), 3)
    if m == "cap":
        for i, (k, j) in enumerate(W3):
            q = pop(lt, at3[min(i, 2)]); x, y = x0 + (k + .5) * cw, y0 + 36 + (j - 1) * (ch + 22) + ch / 2 + 4
            if q > 0:
                with p.at(x, y, q): p.rr(-48, -48, 48, 48, 12, (230, 60, 66), (130, 24, 34), 5); p.text(0, 0, ("1 MAY", "3 OCT", "25", "26")[i], 40, WHITE, max_w=82)
        person(p, 540, 1560, 1.0, seed=12, t=t, legs=False, arms=(-104 + 160, 74), face="sad", brow=-1.2)
    else:
        for i, (k, j) in enumerate(H4):
            u = clamp((lt - .25 - .2 * i) / .9); x, y = x0 + (k + .5) * cw, y0 + 36 + (j - 1) * (ch + 22) + ch / 2 + 4; caught = lt > a + .12 * i; X, Y = (540 + (i - 1.5) * 74, 1330 - 14 * i % 3) if caught else (x, y + 520 * u * u)
            with p.at(X, Y, 1, rot=(0 if caught else 200 * u * (1 if i % 2 else -1)) + (8 * (i - 1.5) if caught else 0)): p.rr(-48, -48, 48, 48, 12, (230, 60, 66), (130, 24, 34), 5); p.star(0, 0, 26, WHITE)
        shadow(p, 540, 1470, 90); run = 0 if lt > a else 140 * math.sin(lt * 5); person(p, 540 + run, 1470, 1.0, seed=7, t=t, walk=0 if lt > a else 1, arms=(18, 22), face="open", eyes_="happy" if lt > a else "shock", look=(0, -1), cut="shirt"); p.path(soft([(400 + run, 1290), (680 + run, 1290), (650 + run, 1360), (430 + run, 1360)], 14), (190, 130, 80), ol((190, 130, 80)), 6) if lt <= a else None

# ------------------------------------------------------------------ tickets
def bitllet(p, lt, dur, v, t, first):
    """U-Bahn platform. mode "puja": the ticket price climbs from a to b at `at` · "esquirol": a squirrel hoards tickets like nuts (at) · "segell": stamping at home is wrong (no), on the platform is right (ok)."""
    m = v.get("mode", "puja"); a = v.get("at", 1.6)
    if m == "segell":
        no, ok = v.get("no", 1.2), v.get("ok", 2.3); q = lt > ok - .3
        if not q: _room(p, .5, (170, 120, 110)); p.rr(560, 1240, 1000, 1270, 6, (178, 124, 80), ol((178, 124, 80)), 6)
        else: p.image(_platform("x")); im = ubahn_side(2); p.c.save(); p.c.translate(-1300 + 500 * ease_out(prog(lt, ok - .3, .8)), 852); p.image(im); p.c.restore(); p.rr(-20, 1282, W + 20, 1308, 0, (240, 236, 226), (90, 80, 88), 4)
        c = (240, 236, 224); x, y = 790, 1240 if not q else 1440; p.rr(x - 74, y - 250, x + 74, y, 12, c, ol(c), 6) ; p.rr(x - 50, y - 226, x + 50, y - 150, 6, (250, 206, 40), ol(c), 4); p.text(x, y - 188, "BITTE", 34, INK, max_w=80); p.rr(x - 44, y - 120, x + 44, y - 100, 4, (40, 20, 30), None); ticket(p, x - 90, y - 110, .5, 0); shadow(p, 470, 1440, 80); person(p, 470, 1440, 1.14, seed=9, t=t, arms=(-60, 14), face="open" if q else "smile", eyes_="happy" if q else "open"); cross(p, x, y - 130, 90, pop(lt, no) if not q else 0); tick(p, x, y - 300, 60, pop(lt, ok)); return
    p.image(_platform("x")); im = ubahn_side(2); p.c.save(); p.c.translate(-1300 + 90 * lt, 852); p.image(im); p.c.restore(); p.rr(-20, 1282, W + 20, 1308, 0, (240, 236, 226), (90, 80, 88), 4)
    if m == "puja":
        q = ease_back(prog(lt, a, .4)); up = lt > a
        for k in range(4): p.rr(250 + 130 * k, 1420 - 62 * k, 384 + 130 * k, 1440, 6, light((90, 110, 190), .1 * k), ol((90, 110, 190)), 5)
        i = 3 * (ease_out(prog(lt, .3, a)) if not up else 1); x, y = 316 + 130 * i, 1420 - 62 * i - 26 * abs(math.sin(i * math.pi)); 
        with p.at(x, y, 1.15): [p.limb([(sd * 26, -40), (sd * 26, 0)], INK, 10, None) for sd in (-1, 1)]; p.path(soft([(-72, -210), (72, -210), (72, -40), (-72, -40)], 14), (255, 206, 60), ol(YEL), 6); eyes(p, 0, -150, 26, 17, (.4, -.3)); mouth(p, 0, -112, 20, "open" if up else "smile", .5); p.text(0, -72, v.get("b", "€€") if up else v.get("a", "€"), 48, (200, 30, 40) if up else INK, max_w=128)
        shadow(p, 950, 1450, 70); person(p, 960, 1450, 1.0, seed=9, t=t, flip=True, arms=(70, 74) if up else (-60, -50), face="o" if up else "smile", eyes_="shock" if up else "open", look=(.6, -.2)); board(p, 540, 960, "+80 CENTS", .9, (228, 50, 56), WHITE, pop(lt, a + .25)) if v.get("mes") else None
    else:
        n = v.get("n", 5); T = (120, 90, 70); p.path(soft([(690, 1450), (680, 1040), (930, 1040), (920, 1450)], 30), T, ol(T), 7); p.ell(805, 1230, 84, 110, (50, 34, 40), ol(T), 6); [p.line([(700 + 40 * k, 1060), (704 + 38 * k, 1440)], dark(T, .25), 4, .6) for k in (0, 5)]
        for k in range(n): u = ease_out(prog(lt, a + .22 * k, .35)); ticket(p, 430 + 370 * u, 1180 - 130 * math.sin(math.pi * u) + (40 + 12 * k) * u, .62 * (1 - .12 * u), 30 * u - 12 + 9 * k) if u > 0 else None
        squirrel(p, 410, 1440, 1.25, t)
        if v.get("save"): board(p, 805, 950, v["save"], .9, (110, 230, 150), INK, pop(lt, a + .25 * n))
def squirrel(p, x, y, s, t):
    c = (206, 104, 56); o = ol(c)
    with p.at(x, y, s):
        shadow(p, 0, 0, 100); w = 8 * math.sin(t * 5); p.path(spline([(-50, -20), (-130, -60), (-160 + w, -170), (-120 + w, -270), (-50 + w, -280), (-40, -220), (-84, -190), (-76, -110), (-30, -70)], True), light(c, .08), o, 6)
        p.path(spline([(-56, 0), (-60, -90), (-30, -150), (30, -150), (54, -90), (56, 0)], True), c, o, 6); p.ell(8, -66, 32, 52, (250, 226, 190), None); [p.path(spline([(sd * 20 + 4, -236), (sd * 38 + 4, -292), (sd * 48 + 4, -232)], True), c, o, 5) for sd in (-1, 1)]; p.ell(4, -196, 62, 54, c, o, 6); p.ell(12, -178, 34, 26, (250, 226, 190), None); eyes(p, 8, -208, 25, 15, (.5, 0)); p.ell(14, -186, 8, 6, INK, None); p.rr(6, -170, 22, -152, 3, WHITE, INK, 3); [p.limb([(sd * 40, -120), (60 + 8 * sd, -96)], c, 20, o, 4) for sd in (-1, 1)]; [p.ell(sd * 30, -2, 32, 14, c, o, 5) for sd in (-1, 1)]; ticket(p, 88, -110, .55, -10)

# ------------------------------------------------------------------ money factory, court, library, pool, shoes
def premsa(p, lt, dur, v, t, first):
    """The coin press. mode "rave": the coins become mirror discs and dance (at) · "monedes": three kinds of coins roll out in turn (at: [s, s, s], txt: [..])."""
    m = v.get("mode", "rave"); a = v.get("at", 1.6); c = (92, 104, 128); o = ol(c); rv = m == "rave" and lt > a; B = abs(math.sin(t * 7)); p.image(decor.factory(rv), 0, 0); decor.beams(p, t) if rv else None; ground(p, 1236, .1)
    pr = clamp(math.sin(t * 7)) * 60; p.rr(120, 900, 180, 1420, 6, c, o, 6); p.rr(440, 900, 500, 1420, 6, c, o, 6); p.rr(90, 860, 530, 940, 14, light(c, .15), o, 7); p.rr(260, 930, 360, 1100 + pr, 6, (170, 176, 190), o, 5); p.rr(216, 1090 + pr, 404, 1150 + pr, 10, light(c, .25), o, 6); p.rr(100, 1250, 520, 1420, 10, c, o, 7); p.rr(200, 1214, 420, 1254, 8, (180, 184, 196), o, 5); p.ell(310, 900, 22, None, (255, 80, 60), INK, 5); p.ell(150, 1330, 34, None, (240, 200, 80), INK, 5)
    [p.ell(x, y, 7, None, light(c, .3), o, 3) for x in (112, 508) for y in (880, 920)]; [p.ell(x, y, 7, None, light(c, .35), o, 3) for x in (122, 498) for y in (1272, 1398)]; [p.line([(136, y), (136, y + 60)], light(c, .4), 6, .5) for y in (960, 1080)]; p.rr(240, 1300, 470, 1380, 6, (40, 44, 60), INK, 5); [p.ell(276 + 52 * k, 1340, 17, None, (240, 238, 226), INK, 4) for k in range(4)]; [p.line([(276 + 52 * k, 1340), (276 + 52 * k + 11 * math.cos(t * 5 + k), 1340 - 11 * abs(math.sin(t * 5 + k)))], (220, 50, 50), 4) for k in range(4)]
    if pr > 50: p.glow(310, 1215, 200, (255, 230, 150), .8)
    p.poly([(520, 1290), (980, 1410), (980, 1440), (520, 1330)], (130, 134, 150), o, 5)
    if m == "monedes":
        for k in range(3): u = ease_out(prog(lt, a[k], .55)); x = 520 + (430 - 190 * k) * u; (coin(p, x, 1230 + (x - 520) * .26 - 12, 88, v["txt"][k], [(196, 200, 210), (206, 210, 216), (240, 196, 70)][k]) if u > 0 else None)
    else:
        for k in range(4):
            u = (lt * .55 + k / 4) % 1; x = 540 + 440 * u; y = 1290 + (x - 520) * .26 - 60
            if not rv: coin(p, x, y, 50, sq=1, c=(240, 196, 70))
        if rv:
            for k, x in enumerate((610, 780, 945)):
                j = 40 * abs(math.sin(t * 7 + k)); y = 1440 - j; [p.limb([(x + sd * 20, y - 60), (x + sd * 26, y)], INK, 11, None) for sd in (-1, 1)]; [p.limb([(x + sd * 74, y - 150), (x + sd * 112, y - 200 - 24 * B)], INK, 10, None) for sd in (-1, 1)]; coin(p, x, y - 130, 82, ""); eyes(p, x, y - 145, 26, 16, (0, 0), mood="happy" if k % 2 else "open"); mouth(p, x, y - 104, 24, "open", B)
            notes(p, t, 760, 1080, 4, 200)
def jutge(p, lt, dur, v, t, first):
    """A judge at the last court: black robe and white tie as in German courts (no wig, no gavel), the rubber stamp falls (at) and the evidence is a plate of meatballs."""
    a = v.get("at", 1.4); WD = (120, 74, 56); o = ol(WD); p.rr(0, 0, W, H, 0, dark(WD, .3), None); p.image(decor.court(), 0, 0); p.glow(540, 760, 520, (255, 220, 150), .45); g = (214, 180, 90)
    p.line([(540, 640), (540, 900)], g, 10); w = 10 * math.sin(t * 1.6); p.line([(380, 700 + w), (700, 700 - w)], g, 12); [(p.line([(x - 50, y + 90), (x, y), (x + 50, y + 90)], g, 5), p.poly([(x - 62, y + 90), (x + 62, y + 90), (x + 34, y + 120), (x - 34, y + 120)], g, ol(g), 4)) for x, y in ((380, 700 + w), (700, 700 - w))]
    person(p, 540, 1290, 1.2, seed=13, t=t, legs=False, arms=(-50, 60 - 84 * ease_out(prog(lt, a - .12, .12))), face="open" if lt > a else "flat", brow=.8, glasses=True, cut="jacket", top=(30, 26, 38), style="bald", beard=False, hold=lambda q, x, y: (q.rr(x - 9, y - 18, x + 9, y + 34, 6, (150, 96, 60), INK, 5), q.ell(x, y - 22, 17, None, (150, 96, 60), INK, 5), q.rr(x - 36, y + 30, x + 36, y + 52, 6, (60, 54, 70), INK, 5)))
    hy = 1290 - 236 * 1.2; p.path(spline([(446, 1216), (452, hy + 70), (488, hy + 20), (540, hy + 8), (592, hy + 20), (628, hy + 70), (634, 1216)], False), (34, 30, 42), INK, 6); p.poly([(500, hy + 14), (580, hy + 14), (560, 1216), (520, 1216)], (70, 34, 52), INK, 4); p.poly([(528, hy + 10), (552, hy + 10), (566, hy + 84), (540, hy + 98), (514, hy + 84)], WHITE, INK, 4)
    p.rr(150, 1230, 930, 1480, 8, grad(1230, 1480, light(WD, .1), dark(WD, .15)), o, 7); p.rr(130, 1206, 950, 1246, 6, light(WD, .22), o, 6); p.ell(770, 1204, 60, 14, (170, 116, 76), o, 4); q = pop(lt, a + .1)
    if q > 0:
        with p.at(320, 1204, q * 1.1): p.ell(0, 0, 130, 24, WHITE, (150, 150, 170), 5); p.ell(0, -8, 104, 17, (250, 232, 190), None); [(p.ell(x, -34, 35, 30, (186, 124, 84), ol((186, 124, 84)), 4), p.ell(x - 8, -46, 18, 9, (252, 240, 210), None), p.ell(x + 8, -50, 5, None, (90, 130, 60), None)) for x in (-62, 0, 62)]; [p.curve([(x + 6 * math.sin(t * 3), -80), (x - 8, -104), (x + 6, -130)], None, WHITE, 6, .6) for x in (-40, 30)]
    if 0 < lt - a < .25: p.glow(770, 1190, 220, WHITE, .8)
def biblio(p, lt, dur, v, t, first):
    """The library of things: instead of books the shelves hold a drill, a disco ball, a karaoke machine... mode "taulell": the librarian hands over a game console (at) · "festa": the reading room turns into a party (at) · "karaoke": somebody sings, the neighbour upstairs suffers."""
    m = v.get("mode", "taulell"); a = v.get("at", 1.4)
    if m == "karaoke":
        B = abs(math.sin(t * 6)); p.rr(0, 0, W, H, 0, (60, 52, 80), None); p.image(decor.brick_plain((92, 78, 104)), 0, 0); p.rr(0, 1200, W, H, 0, (40, 34, 58), None); [(p.c.save(), p.c.clipRect(skia.Rect.MakeLTRB(40, a_, 1040, b_)), p.image(decor.room_wall(q_, d_, s_), 0, b_ - 1316), p.c.restore(), p.rr(40, a_, 1040, b_, 0, None, INK, 10)) for a_, b_, q_, d_, s_ in ((560, 960, (110, 124, 170), .2, 6), (990, 1460, (196, 84, 124), .4, 7))]; decor.frame_pic(p, 100, 610, 130, 150, 3); decor.frame_pic(p, 90, 1040, 140, 120, 1); decor.plant(p, 960, 1000 - 44, .7, t); [p.c.drawPath(poly([(X_, 994), (X_ + 160 * math.sin(t * 2 + X_), 1450), (X_ + 160 * math.sin(t * 2 + X_) + 130, 1450)]), p.paint(NEON[int(X_) % 5], .28, mode="Screen", blur=6)) for X_ in (300, 541, 782)]; sh = 5 * math.sin(t * 40) * B
        p.rr(300, 880, 820, 960, 10, (150, 100, 76), INK, 6); person(p, 480 + sh, 1000, .9, seed=13, t=t, legs=False, arms=(96, 82), face="sad", brow=1.2, eyes_="open"); p.rr(300, 900, 820, 990, 10, (90, 120, 200), INK, 6); [p.line([(560 + 40 * k, 990), (545 + 40 * k + sh, 972)], WHITE, 6, .8) for k in range(5)]; digits(p, 910, 800, "3:12", .55)
        shadow(p, 520, 1440, 80); person(p, 520, 1440 - 16 * B, 1.06, seed=1, t=t, arms=(60, 34), face="open", eyes_="happy", talk=B, hold=lambda q, x, y: (q.line([(x, y + 10), (x - 16, y - 40)], INK, 14), q.ell(x - 20, y - 54, 19, None, (170, 176, 190), INK, 5))); p.rr(800, 1230, 980, 1440, 12, (50, 46, 66), INK, 6); [p.ell(890, y, r, None, (90, 86, 110), INK, 5) for y, r in ((1290, 34 + 4 * B), (1380, 44 + 4 * B))]; notes(p, t, 560, 1200, 5, 330); [p.star(150 + 60 * k, 1130 + 90 * (k % 2), 18, YEL) for k in range(3)]; return
    on = m == "festa" and lt > a; W1 = (150, 100, 70); p.rr(0, 0, W, H, 0, grad(0, 1240, (212, 196, 170), (240, 226, 200)) if not on else grad(0, 1240, (40, 20, 80), (120, 40, 130)), None)
    for j in range(3):
        y = 720 + 190 * j - 40; p.rr(40, y + 130, 1040, y + 152, 3, W1, ol(W1), 5); r = _seed(j + 2); x = 60
        while x < 1000:
            k = int((x + j * 130) / 200) % 5; w = 20 + 16 * r.random(); cx = x + 60
            if r.random() < .16 and x < 900:
                it = (j * 2 + k) % 4
                if it == 0: p.ell(cx, y + 78, 48, None, (190, 204, 230), INK, 5); [p.rr(cx - 34 + 24 * q, y + 44 + 24 * z, cx - 18 + 24 * q, y + 60 + 24 * z, 2, WHITE if (q + z + int(t * 3)) % 2 else (140, 150, 190), None) for q in range(3) for z in range(3)]
                elif it == 1: drill(p, cx, y + 130, .8)
                elif it == 2: p.rr(cx - 44, y + 40, cx + 44, y + 130, 10, (60, 56, 76), INK, 5); p.ell(cx, y + 86, 28, None, (120, 116, 140), INK, 5)
                else: guitar_(p, cx, y + 128, .7)
                x += 130
            else: h = 84 + 42 * r.random(); q = [(200, 80, 70), (70, 120, 170), (90, 150, 110), (230, 180, 80), (130, 90, 160)][int(r.random() * 5)]; p.rr(x, y + 130 - h, x + w, y + 130, 3, q, ol(q), 3); x += w + 3
    p.rr(-20, 1246, W + 20, H, 0, grad(1246, H, (160, 120, 90), (96, 66, 60)), INK, 5)
    if m == "taulell":
        q = ease_back(prog(lt, a, .4)); person(p, 380, 1350, 1.08, seed=8, t=t, legs=False, arms=(-40, 30 if lt > a else -30), face="smile", glasses=True, cut="knit", top=(100, 150, 130)); p.rr(150, 1230, 620, 1450, 8, W1, ol(W1), 7); p.rr(130, 1206, 640, 1240, 6, light(W1, .25), ol(W1), 6); x = 500 + 200 * q; console(p, x, 1190 - 60 * math.sin(math.pi * clamp(q)), 1.0) if lt > a else None
        shadow(p, 850, 1450, 80); person(p, 850, 1450 - (22 * abs(math.sin(t * 7)) if q >= 1 else 0), 1.1, seed=9, t=t, flip=True, arms=(-60, 34) if lt > a else (-60, 30), face="open", eyes_="happy" if q > .8 else "open", hold=(lambda z, x, y: (z.rr(x - 40, y - 46, x + 36, y + 6, 8, (110, 200, 150), INK, 4), z.text(x - 2, y - 20, "CARD", 26, INK))) if lt < a else None)
    else:
        B = abs(math.sin(t * 6.4)); q = pop(lt, a); Y = 1010; p.line([(540, 0), (540, Y - 90 * q)], INK, 7) if on else None
        if on:
            p.ell(540, Y, 84 * q, None, (190, 204, 236), INK, 6); [p.rr(540 + 30 * i - 13, Y - 60 + 30 * j, 540 + 30 * i + 13, Y - 34 + 30 * j, 3, WHITE if (i + j + int(t * 7)) % 3 == 0 else (140, 152, 200), None) for i in range(-2, 3) for j in range(4) if i * i + (j - 1.5) ** 2 < 6.5]
            for k in range(7): an = math.radians(200 + 23 * k + 14 * math.sin(t)); p.c.drawPath(poly([(540, Y), (540 + 1100 * math.cos(an + 2.9), Y + 900 * math.sin(an + 2.9)), (540 + 1100 * math.cos(an + 2.98), Y + 900 * math.sin(an + 2.98))]), p.paint(NEON[k % 5], .3, mode="Screen"))
        for k, (x, sd) in enumerate(((190, 5), (380, 9), (700, 3), (890, 8))): j = 34 * B * (k % 2 or .5) if on else 0; shadow(p, x, 1450, 64); person(p, x, 1450 - j, 1.0, seed=sd, t=t + k, arms=(66, 70) if on else (-50, 10), face="open" if on else "flat", eyes_="happy" if on and k % 2 else "open", glasses=k % 2 == 0, look=(0, 0) if on else (.5, .8), hold=None if on else paper)
        if on: notes(p, t, 540, 1240, 5, 380)
def drill(p, x, y, s=1.0):
    c = (240, 160, 50)
    with p.at(x, y, s): p.rr(-20, -78, 16, 0, 8, dark(c, .15), ol(c), 4); p.rr(-34, -16, 30, 4, 5, (50, 48, 60), INK, 4); p.rr(-46, -124, 40, -72, 14, c, ol(c), 5); p.poly([(40, -112), (62, -104), (62, -92), (40, -84)], (90, 88, 100), INK, 4); p.line([(62, -98), (96, -98)], (150, 150, 160), 7)
def guitar_(p, x, y, s=1.0):
    c = (206, 120, 60)
    with p.at(x, y, s, rot=12): p.rr(-8, -190, 8, -80, 2, (90, 60, 50), INK, 4); p.ell(0, -80, 34, None, c, ol(c), 5); p.ell(0, -36, 46, 40, c, ol(c), 5); p.ell(0, -62, 14, None, INK, None)
def console(p, x, y, s=1.0):
    """A handheld game console of no particular brand."""
    with p.at(x, y, s, rot=-4): p.rr(-110, -56, 110, 56, 22, (52, 50, 66), INK, 6); p.rr(-108, -54, -66, 54, 20, (255, 110, 90), None); p.rr(66, -54, 108, 54, 20, (80, 180, 230), None); p.rr(-62, -42, 62, 42, 5, (120, 220, 180), INK, 4); p.star(0, 0, 24, YEL); p.ell(-86, -22, 12, None, INK, None); [p.ell(87 + a, b - 14, 5, None, INK, None) for a, b in ((-9, 0), (9, 0), (0, -9), (0, 9))]
def piscina(p, lt, dur, v, t, first):
    """The Roman-looking pool: two rows of columns, barrel vault, turquoise water; Romans with laurel wreaths swim laps. tancat: second when the CLOSED sign drops; obre: second it flips to OPEN."""
    c = (232, 218, 190); o = ol((190, 160, 120)); p.rr(0, 0, W, H, 0, grad(0, 1100, (250, 240, 214), (222, 200, 164)), None); [p.poly([(k * 135 - 10, 420), (k * 135 + 90, 420), (k * 90 + 220, 860), (k * 90 + 160, 860)], (255, 252, 238), None, a=.5) for k in range(8)]; p.path(spline([(360, 1080), (360, 880), (540, 780), (720, 880), (720, 1080)], True), light(c, .2), o, 6); g = soft([(450, 1080), (450, 930), (490, 890), (590, 890), (630, 930), (630, 1080)], 40); p.path(g, (150, 206, 226), o, 6)
    for k in range(4):
        z = (.42, .58, .78, 1.05)[k]
        for sd in (-1, 1): x = 540 + sd * (560 * z - 60); w = 40 * z; y0, y1 = 1080 - 420 * z, 1080 + 130 * z; p.rr(x - w, y0, x + w, y1, 3, skia.GradientShader.MakeLinear([(x - w, 0), (x + w, 0)], [rgba(dark(c, .3)), rgba(light(c, .5)), rgba(dark(c, .25))]), o, 5); p.rr(x - w * 1.5, y0 - 26 * z, x + w * 1.5, y0, 5, light(c, .3), o, 5); p.rr(x - w * 1.4, y1 - 14, x + w * 1.4, y1 + 12 * z, 4, light(c, .2), o, 5)
    P = poly([(400, 1096), (680, 1096), (1120, H), (-40, H)]); p.path(P, grad(1096, 1700, (120, 220, 226), (20, 130, 170)), (240, 236, 220), 16)
    with inside(p, P): [p.curve([(x, y + 6 * math.sin(t * 2 + y)), (x + 50, y - 8 + 6 * math.sin(t * 2 + y)), (x + 100, y + 6 * math.sin(t * 2 + y))], None, WHITE, 5, .45) for y in range(1130, 1800, 46) for x in range(-40 + (y % 92), W, 210)]
    for k, (x, y, s) in enumerate(((500, 1220, .7), (650, 1330, .95), (330, 1430, 1.1))):
        if v.get("tancat") is not None: break
        X = x + 40 * math.sin(t * 1.2 + k); b = 8 * math.sin(t * 3 + k); q = poly([(0, 0), (W, 0), (W, y + b), (0, y + b)]); p.c.save(); p.c.clipPath(q); person(p, X, y + 235 * s + b, s, seed=(4, 9, 1)[k], t=t, legs=False, arms=(50 + 30 * math.sin(t * 5 + k), 50 - 30 * math.sin(t * 5 + k)), face="open", eyes_="happy" if k % 2 else "open", cut="tee", top=(250, 246, 236)); hy = y + 235 * s + b - 318 * s; [p.ell(X + sd * (30 + 11 * j) * s, hy - (52 - 14 * j) * s, 14 * s, 8 * s, (110, 170, 80), ol((90, 140, 70)), 3) for sd in (-1, 1) for j in range(3)]; p.c.restore(); p.ell(X, y + b, 100 * s, 14 * s, WHITE, None, a=.6)
    if v.get("tancat") is not None:
        a = pop(lt, v["tancat"]); ob = v.get("obre"); fl = prog(lt, ob, .3) if ob is not None else 0; q = fl > .5; k = max(.05, abs(math.cos(math.pi * fl)))
        with p.at(540, 1190, max(.01, a), rot=3 * math.sin(t * 2)): p.line([(-150, -60), (0, -170), (150, -60)], INK, 7); p.c.scale(1, k); p.rr(-210, -72, 210, 72, 16, (70, 180, 110) if q else (214, 50, 50), WHITE, 9); p.text(0, 0, "OPEN SAT" if q else "CLOSED", 100, WHITE, max_w=360)
def sabates(p, lt, dur, v, t, first):
    """The entrance where all shoes stay: a wall of shoes, people dance barefoot."""
    _room(p, .3, (150, 80, 140)); decor.furnish(p, t, 'hall'); W1 = (150, 104, 76); r = _seed(6)
    for j in range(3):
        y = 960 + 112 * j; p.rr(40, y, 1040, y + 16, 3, W1, ol(W1), 4)
        for k in range(9): x = 60 + 110 * k + 16 * r.random(); c = [(230, 70, 80), (70, 140, 220), (50, 46, 60), (250, 200, 80), (90, 180, 130), (240, 240, 236)][int(6 * r.random())]; [(p.path(spline([(x + a, y - 2), (x + a, y - 40), (x + a + 22, y - 44), (x + a + 40, y - 22), (x + a + 62, y - 14), (x + a + 62, y - 2)], True), c, ol(c), 4), p.rr(x + a - 2, y - 8, x + a + 64, y, 3, WHITE, INK, 2)) for a in (14, 0)]
    for k, (x, sd) in enumerate(((270, 9), (540, 3), (810, 6))):
        b = abs(math.sin(t * 6 + k)); shadow(p, x, 1452, 70); person(p, x, 1452 - 20 * b, 1.06, seed=sd, t=t + k, arms=(60, 70) if k != 1 else (20, 74), face="open", eyes_="happy" if k % 2 else "open", bare=True)
def boles(p, lt, dur, v, t, first):
    """A ball pit for grown-ups: somebody jumps in (at) and the balls fly."""
    a = v.get("at", 1.2); C = [(240, 70, 80), (80, 160, 240), (255, 206, 60), (100, 210, 130), (250, 140, 190)]; B = abs(math.sin(t * 6.4)); p.rr(0, 0, W, H, 0, grad(0, 1240, (60, 24, 90), (170, 60, 130)), None); [p.glow(140 + 200 * k, 500 + 60 * math.sin(t * 2 + k), 320, NEON[(k + int(t * 2)) % 5], .4) for k in range(5)]; decor.beams(p, t); decor.fairy(p, 700, t, sag=60); decor.balloons(p, t, ((80, 820), (180, 900), (930, 830), (1010, 930)))
    for k, (x, sd) in enumerate(((220, 9), (430, 3), (880, 11))): person(p, x, 1440 - 12 * B * (k % 2), 1.02, seed=sd, t=t + k, legs=False, arms=(60, 72), face="open", eyes_="happy" if k % 2 == 0 else "open", hold=(lambda c: lambda q, X, Y: q.ell(X, Y - 26, 26, None, c, ol(c), 4))(C[k]))
    u = clamp((lt - a + .55) / .55); y = 700 + 700 * u * u
    if lt > a - .55 and u < 1:
        with p.at(660, y, 1.0, rot=30 * (1 - u)): person(p, 0, 200, .98, seed=1, t=t, arms=(70, 74), face="open", eyes_="happy", shoe=(240, 190, 150))
    elif u >= 1: person(p, 660, 1470 - 10 * B, 1.02, seed=1, t=t, legs=False, arms=(66, 74), face="open", eyes_="happy")
    r = _seed(11)
    for j in range(9):
        for i in range(-1, 14): x = i * 84 + (j % 2) * 42 + 8 * r.random(); yy = 1310 + j * 66 + 7 * math.sin(t * 3 + i + j); c = C[int(5 * r.random())]; p.ell(x, yy, 46, None, c, ol(c), 4); p.ell(x - 14, yy - 16, 13, 9, WHITE, None, a=.55)
    e = lt - a
    if 0 < e < 1.1: [p.ell(660 + (k - 6.5) * 74 * e, 1290 - (760 + 60 * (k % 4)) * e + 1100 * e * e, 38, None, C[k % 5], ol(C[k % 5]), 4) for k in range(14)]

SETS = {"tor": tor, "turo": turo, "pont": pont, "alex": alex, "sbahn_nit": sbahn_nit, "tren_vell": tren_vell, "llit": llit, "mobil": mobil, "calendari": calendari, "bitllet": bitllet, "premsa": premsa, "jutge": jutge, "biblio": biblio, "piscina": piscina, "sabates": sabates, "boles": boles}
def _at(n, *ks): return lambda v, d, f: [(v[k], n) for k in ks if isinstance(v.get(k), (int, float))]
EVENTS = {"tor": _at("pop", "zero", "no"), "turo": lambda v, d, f: [(a, "pop") for a in v.get("pack", [])] + ([(v["zero"], "cash")] if "zero" in v else []), "alex": _at("boing", "no", "at"), "sbahn_nit": lambda v, d, f: [(k * v.get("per", 2.4) + 1.2, "whoosh") for k in range(int(d / v.get("per", 2.4)) + 1)],
          "tren_vell": _at("boing", "no", "at"), "llit": _at("cash", "wake"), "mobil": _at("cash", "at"), "calendari": lambda v, d, f: [(a, "pop") for a in (v["at"] if isinstance(v.get("at"), list) else [v.get("at", 1.6)])], "bitllet": _at("pop", "at", "no", "ok"),
          "premsa": lambda v, d, f: [(a, "clack") for a in (v["at"] if isinstance(v.get("at"), list) else [v.get("at", 1.6)])], "jutge": _at("thud", "at"), "biblio": _at("pop", "at"), "piscina": _at("clack", "tancat", "obre"), "boles": _at("pop", "at")}
