"""Drawn scenes for the New Year's Day parties on Resident Advisor: a dragon dance in a brick hall (drac), the Prussian rocket lab on Eiswerder in 1829 (coets),
a burger counter that turns into a DJ booth (burgerdj). People and signs are invented, no brand logos."""
import functools, math
import skia
from .common import W, H, clamp, ease_out, ease_back, prog
from .toonkit import *
from .toonparts import *
from . import decor
from .cartoon import _seed, _cloud, confetti
from .kiosktoons import burger
from .nighttoons import crowd

GOLD = (255, 196, 64); ORA = (240, 108, 48); TEAL = (40, 190, 190); VIO = (126, 70, 200)

def lantern(p, x, y, s, t, c=ORA):
    r = 4 * math.sin(t * 1.6 + x); p.line([(x, y - 400), (x, y - 58 * s)], INK, 4)
    with p.at(x, y, s, rot=r):
        p.glow(0, 0, 170, (255, 170, 80), .5); p.ell(0, 0, 62, 50, grad(-50, 50, light(c, .35), c), ol(c), 5)
        for q in (-40, -14, 14, 40): p.curve([(q * .5, -49), (q, 0), (q * .5, 49)], None, dark(c, .2), 3, .6)
        for q in (-1, 1): p.rr(-26, q * 50 - 7, 26, q * 50 + 7, 4, GOLD, ol(GOLD), 4)
        [p.line([(k * 8, 58), (k * 8 + 5 * math.sin(t * 3 + k), 96)], GOLD, 4) for k in (-1, 0, 1)]

@functools.lru_cache(2)
def _hall_bg():
    """Old brick factory hall by night: arched iron windows, steel beams, hanging cables."""
    c = (112, 58, 66)
    def d(p):
        p.rr(0, 0, W, 1250, 0, grad(0, 1250, dark(c, .55), c), None); r = _seed(12)
        for j in range(52):
            for i in range(-1, 15): x, y = i * 78 + (j % 2) * 39, j * 24; p.rr(x + 2, y + 2, x + 75, y + 22, 3, mix(dark(c, .45), light(c, .08), r.random()), None, a=.62)
        for x in (60, 310, 560, 810):
            g = spline([(x, 1080), (x, 560), (x + 105, 440), (x + 210, 560), (x + 210, 1080)], False); g.close(); p.path(g, grad(440, 1080, (28, 26, 74), (72, 58, 130)), dark(c, .7), 14)
            with inside(p, g):
                for k in range(14): p.ell(x + 210 * r.random(), 460 + 330 * r.random(), 1.5 + 2 * r.random(), None, WHITE, None, a=.8)
                [p.line([(x + q, 430), (x + q, 1080)], (30, 22, 44), 7) for q in (52, 105, 158)]; [p.line([(x, y), (x + 210, y)], (30, 22, 44), 7) for y in range(560, 1080, 86)]
            p.path(g, None, light(c, .16), 4)
        for y in (0, 330): p.rr(-20, y + 30, W + 20, y + 74, 0, (52, 44, 66), INK, 5); [p.ell(x, y + 52, 6, None, (96, 86, 110), None) for x in range(20, W, 46)]
        for x in (22, 1058): p.rr(x - 26, 60, x + 26, 1250, 0, (58, 48, 70), INK, 5)
        decor.stains(p, 0, 700, W, 1240, c, 18, 4)
    return layer(W, 1250, d)

def _head(p, x, y, s, t, open_=.5):
    """Festival dragon head looking right."""
    with p.at(x, y, s, rot=6 * math.sin(t * 3.2)):
        for k in range(9):                                                     # mane
            a = math.radians(100 + 19 * k); L = 168 + 16 * math.sin(t * 7 + k); p.poly([(56 * math.cos(a - .25), -60 * math.sin(a - .25)), (L * math.cos(a), -L * math.sin(a)), (56 * math.cos(a + .25), -60 * math.sin(a + .25))], (TEAL, VIO, GOLD)[k % 3], ol((TEAL, VIO, GOLD)[k % 3]), 4)
        j = 20 + 34 * open_
        p.path(spline([(-40, 40), (40, 52 + j), (132, 44 + j), (150, 26 + j), (96, 16 + j * .5), (20, 14)], True), dark(ORA, .1), ol(ORA), 6)      # lower jaw
        p.path(spline([(10, 26), (60, 36 + j * .8), (128, 30 + j * .8), (110, 6), (40, 4)], True), (120, 20, 50), None); p.path(spline([(30, 34 + j * .4), (80, 40 + j * .7), (150, 24 + j * .7 + 6 * math.sin(t * 9)), (84, 28 + j * .5)], True), (255, 120, 150), ol((220, 70, 110)), 4)
        p.path(spline([(-92, 30), (-104, -50), (-50, -108), (30, -104), (84, -58), (150, -64), (182, -28), (164, 10), (90, 14), (10, 22), (-40, 56)], True), grad(-110, 50, light(ORA, .25), ORA), ol(ORA), 6)
        for k in range(5): p.poly([(62 + 22 * k, 10), (82 + 22 * k, 8), (72 + 22 * k, 32)], WHITE, ol((190, 180, 160)), 3); 
        for k in range(4): p.poly([(56 + 20 * k, 42 + j * .85), (74 + 20 * k, 44 + j * .85), (65 + 20 * k, 22 + j * .85)], WHITE, ol((190, 180, 160)), 3)
        p.path(spline([(-60, 10), (-20, 32), (40, 20), (20, -4), (-30, -6)], True), GOLD, None, a=.8); p.ell(158, -38, 11, 8, dark(ORA, .6), None); p.ell(146, -62, 24, 16, GOLD, ol(GOLD), 4)
        for sx in (-34, 18): p.limb([(sx, -96), (sx - 22, -150), (sx - 62, -176)], GOLD, 17, ol(GOLD), 4)
        p.ell(20, -56, 40, None, WHITE, ol((190, 180, 160)), 5); p.ell(32, -52, 19, None, INK, None); p.ell(26, -62, 7, None, WHITE, None); p.path(spline([(-26, -92), (18, -114), (70, -92), (20, -98)], True), TEAL, ol(TEAL), 4)
        for q in (0, 1): p.curve([(162, -8 + 12 * q), (212, 14 + 24 * q + 10 * math.sin(t * 4 + q)), (236, -24 + 60 * q + 16 * math.sin(t * 5 + q))], None, GOLD, 6)
        p.poly([(110, 60 + j), (124, 108 + j + 6 * math.sin(t * 6)), (86, 66 + j)], TEAL, ol(TEAL), 4)

def drac(p, lt, dur, v, t, first):
    """A dancing dragon, carried on poles, winds through an old brick hall. entra: seconds it takes to come in · fuig: second the old ghosts fly away (None = no ghosts) · confeti: second of the confetti."""
    p.image(_hall_bg()); beat = abs(math.sin(t * 6.4)); decor.beams(p, t)
    p.rr(-20, 1236, W + 20, H, 0, grad(1236, H, (92, 46, 110), (26, 14, 48)), INK, 6); [p.line([(540 + k * 90, 1240), (540 + k * 190, H)], (60, 30, 84), 4, .7) for k in range(-9, 10)]
    for x, y in ((110, 300), (330, 350), (750, 350), (970, 300)): lantern(p, x, y + 60, .9, t)
    f = v.get("fuig")
    if f is not None:
        for k, (x, y, s) in enumerate(((985, 960, .62), (1010, 1190, .5), (850, 850, .46))):
            u = ease_out(prog(lt, f + .12 * k, 1.0)); g = lt > f
            if u < 1: ghost(p, x + 420 * u, y - 520 * u, s, t, k, "o" if g else "smile", "shock" if g else "open", (-1, 0), arms=(60, 60) if g else (10, 20), wind=-.8 * u)
    crowd(p, [60, 210, 940, 1040], 1300, t, .62, seed=5, party=True)
    e = ease_out(prog(lt, 0 if first else -.2, v.get("entra", 1.1))); off = -900 * (1 - e)
    P = [(-200 + 124 * k + off, 1085 - 14 * k * (k > 5) + 46 * math.sin(t * 3.4 - k * .95)) for k in range(8)]
    for k in range(1, 7):                                                     # carriers behind the body, arms up on their pole
        x, y = P[k]; j = 12 * abs(math.sin(t * 6.4 + k)); sx = x - 6; shadow(p, sx, 1432, 60); person(p, sx, 1428 - j, .8, seed=k * 4 + 1, t=t + k * .4, walk=.8, arms=(68, 74), face="open" if k % 2 else "smile", eyes_="happy" if k % 3 == 0 else "open", cut="tee", top=((30, 28, 44), (60, 40, 96))[k % 2], legs_col=(38, 34, 58)); p.line([(x + 34, 1250 - j), (x + 10, y + 10)], INK, 15); p.line([(x + 34, 1250 - j), (x + 10, y + 10)], (206, 150, 96), 8)
    c = p.c; body = spline(P)
    for k in range(66):                                                       # back fins
        u = k / 65 * 6.9; i = int(u); w = u - i; a, b = P[i], P[min(7, i + 1)]; x, y = a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w; h = 34 + 9 * math.sin(t * 8 - k * .6)
        if k % 2 == 0: q = (TEAL, GOLD, VIO)[k // 2 % 3]; p.poly([(x - 14, y - 40), (x - 8, y - 44 - h), (x + 16, y - 40)], q, ol(q), 3.5)
    c.drawPath(body, p.paint(ol(ORA), w=104)); c.drawPath(body, p.paint(ORA, w=92)); c.save(); c.translate(0, -20); c.drawPath(body, p.paint(light(ORA, .28), .8, w=30)); c.restore(); c.save(); c.translate(0, 30); c.drawPath(body, p.paint(GOLD, w=22)); c.restore()
    m = skia.PathMeasure(body, False); L = m.getLength()
    for k in range(int(L // 30)):                                             # scales + fringe
        q, tg = m.getPosTan(k * 30 + 8); nx, ny = -tg.y(), tg.x()
        for o in (-20, 2): X, Y = q.x() + nx * (o + 4) + (12 if o > 0 else 0), q.y() + ny * (o + 4); p.c.drawArc(skia.Rect.MakeLTRB(X - 15, Y - 13, X + 15, Y + 13), 0, 180, False, p.paint(dark(ORA, .38), .85, w=4))
        X, Y = q.x() + nx * 46, q.y() + ny * 46; z = (TEAL, WHITE, VIO)[k % 3]; p.line([(X, Y), (X - 5 + 5 * math.sin(t * 7 + k), Y + 26)], z, 9)
    _head(p, P[7][0] + 62, P[7][1] - 24, 1.06, t, .4 + .6 * beat)
    for x, sd in ((90, 1), (985, -1)):                                        # drums
        shadow(p, x, 1530, 96); p.rr(x - 74, 1400, x + 74, 1524, 26, grad(1400, 1524, (214, 70, 80), (130, 30, 60)), INK, 6); p.ell(x, 1402, 76, 22, (250, 236, 206), INK, 6); [p.ell(x - 60 + 24 * k, 1432 + 7 * math.sin(k * .63), 5, None, GOLD, None) for k in range(6)]
        for q in (-1, 1): z = abs(math.sin(t * 12.8 + q)); p.line([(x + q * 24, 1396 - 40 * z), (x + q * 70, 1330 - 60 * z)], INK, 14); p.line([(x + q * 24, 1396 - 40 * z), (x + q * 70, 1330 - 60 * z)], (220, 170, 110), 8)
    if v.get("confeti") is not None and lt > v["confeti"]: confetti(p, lt - v["confeti"])
    p.glow(540, 1080, 620, NEON[int(t * 2) % 5], .16)

@functools.lru_cache(2)
def _lab():
    """Prussian brick workshops on the island, about 1829: 1080 x 560, foot at y 560."""
    c = (170, 86, 66); o = ol(c)
    def d(p):
        for x0, x1, y, g in ((40, 470, 250, 120), (560, 900, 300, 96)):
            p.rr(x0, y, x1, 560, 0, grad(y, 560, light(c, .06), dark(c, .22)), o, 6); r = _seed(int(x0))
            for k in range(150): x, q = x0 + 8 + (x1 - x0 - 50) * r.random(), y + 10 + (540 - y) * r.random(); p.rr(x, q, x + 30, q + 10, 2, mix(dark(c, .3), light(c, .22), r.random()), None, a=.65)
            p.poly([(x0 - 22, y), ((x0 + x1) / 2, y - g), (x1 + 22, y)], (72, 62, 82), INK, 6); [p.line([((x0 + x1) / 2 + (x0 - 22 - (x0 + x1) / 2) * k / 6, y - g + g * k / 6), ((x0 + x1) / 2 + (x1 + 22 - (x0 + x1) / 2) * k / 6, y - g + g * k / 6)], (98, 86, 108), 3) for k in range(1, 6)]
            n = int((x1 - x0) // 92)
            for k in range(n):
                x = x0 + 26 + k * ((x1 - x0 - 30) / n); w = 54; q = spline([(x, y + 170), (x, y + 74), (x + w / 2, y + 44), (x + w, y + 74), (x + w, y + 170)], False); q.close(); p.path(q, (255, 206, 116), light(c, .3), 7); p.path(q, None, o, 3); p.line([(x + w / 2, y + 48), (x + w / 2, y + 170)], o, 4); p.line([(x, y + 112), (x + w, y + 112)], o, 4)
            for y_ in (y + 18, y + 200): p.rr(x0, y_, x1, y_ + 12, 0, light(c, .2), None)
        p.poly([(480, 560), (490, 90), (536, 90), (546, 560)], dark(c, .1), o, 6); [p.line([(486, 120 + 40 * k), (540, 120 + 40 * k)], light(c, .1), 4, .6) for k in range(11)]; p.rr(480, 72, 546, 98, 3, light(c, .2), o, 5)
    return layer(W, 566, d)

def _soldier(p, x, y, s, t, seed, face, arms, flip=False, eyes_="open", hold=None):
    shadow(p, x, y, 60 * s); person(p, x, y, s, seed=seed, t=t, arms=arms, face=face, eyes_=eyes_, flip=flip, cut="jacket", top=(38, 58, 116), legs_col=(206, 204, 200), beard=seed % 2 == 0, glasses=False, hold=hold, style="short", extra=9)
    with p.at(x + 3 * math.sin(t * 1.9 + seed) * s, y, s): p.path(soft([(-46, -368), (-40, -430), (40, -430), (46, -368)], 9), (30, 28, 42), INK, 5); p.rr(-52, -376, 52, -362, 5, (24, 22, 34), INK, 4); p.star(0, -398, 17, GOLD, 8); p.rr(-6, -462, 6, -428, 5, WHITE, INK, 3)

def coets(p, lt, dur, v, t, first):
    """The secret rocket lab on the island: soldiers light a fuse, the rocket goes up. foc: second of the launch · secret: second of the TOP SECRET board."""
    f = v.get("foc", 1.4); sky(p, 0.0); moon(p, 900, 300, 1); g = lt > f; u = max(0, lt - f)
    for k in range(4): _cloud(p, (120 + 300 * k + 14 * t) % 1300 - 110, 640 + 40 * (k % 2), .7, .13)
    [p.ell(60 + 140 * k, 1070, 120, 74, (24, 34, 56), None) for k in range(9)]
    p.rr(-20, 1090, W + 20, 1330, 0, grad(1090, 1330, (36, 48, 104), (22, 26, 66)), None); [p.line([(x := (97 * k * 7 + 20 * t) % 1200 - 60, 1110 + 11 * (k % 9)), (x + 70, 1110 + 11 * (k % 9))], (130, 150, 214), 3, .45) for k in range(20)]
    p.path(spline([(-80, 1330), (-40, 1190), (240, 1166), (640, 1170), (960, 1180), (1120, 1230), (1140, 1330)], True), (54, 78, 70), ol((54, 78, 70)), 6); p.image(_lab(), 0, 640)
    p.rr(-20, 1200, W + 20, H, 0, grad(1200, H, (74, 82, 78), (26, 26, 44)), (30, 36, 48), 5); r = _seed(6)
    for k in range(80): x, y = W * r.random(), 1215 + 460 * r.random(); p.line([(x, y), (x + 5, y - 15)], mix((90, 116, 84), (50, 66, 66), r.random()), 4, .8)
    X = 700
    [p.line([(X + a, 1420), (X + b, 1170)], INK, 17) or p.line([(X + a, 1420), (X + b, 1170)], (150, 104, 72), 10) for a, b in ((-74, -10), (74, 10), (0, 0))]
    y = 1300 - 1500 * u * u - 260 * u
    if g:
        for k in range(26):
            a = u - .03 * k
            if a > 0: yy = 1330 - 1500 * a * a - 260 * a; z = 22 + 2.6 * k + 26 * u; p.ell(X + 22 * math.sin(k * 2.1 + t), yy + 60, z, None, mix((255, 210, 120), (190, 184, 206), clamp(k / 9)), None, a=.72 * (1 - k / 27), blur=7)
        for k in range(9): p.ell(X - 260 + 65 * k + 40 * math.sin(k * 3) * u, 1420, 50 + 60 * min(1, u), 30 + 40 * min(1, u), (206, 198, 214), None, a=.6 * max(0, 1 - u / 2.4), blur=12)
        p.glow(X, max(200, y + 120), 520, (255, 190, 90), .8 * max(.15, 1 - u / 1.6))
        if u > .95:
            for k, (x_, y_, q) in enumerate(((X - 60, 470, 0), (300, 560, .25), (900, 610, .45))): firework(p, x_, y_, u - .95 - q, 210, k, 2.0) if u - .95 - q > 0 else None
    if y > -300:
        with p.at(X, y + (5 * math.sin(t * 60) if f - .5 < lt < f else 0)):
            p.line([(0, 40), (0, 210)], INK, 13); p.line([(0, 40), (0, 210)], (196, 150, 100), 7); p.rr(-30, -110, 30, 66, 7, grad(-30, 30, (226, 70, 60), (150, 34, 52), x=True), INK, 6); [p.rr(-30, q, 30, q + 14, 0, GOLD, INK, 3) for q in (-84, 34)]; p.poly([(-40, -108), (40, -108), (0, -186)], (236, 214, 160), INK, 6)
            if g: p.path(spline([(-24, 68), (0, 200 + 30 * math.sin(t * 50)), (24, 68)], True), (255, 214, 90), (255, 130, 40), 7)
            elif lt > .1: q = 1 - prog(lt, .1, f - .1); p.curve([(0, 66), (-40, 96), (-60 - 60 * q, 110 + 6 * math.sin(t * 6))], None, (230, 220, 200), 5); p.glow(-60 - 60 * q, 110, 60, (255, 200, 80), 1); p.star(-60 - 60 * q, 110, 18 + 8 * math.sin(t * 40), (255, 240, 170), 7)
    _soldier(p, 430, 1430, .92, t, 4, "open" if g else "o", (70, 74) if g else (-60, 20), eyes_="happy" if g else "open", hold=None if g else (lambda z, a, b: (z.line([(a, b), (a + 66, b - 14)], (170, 120, 80), 8), z.star(a + 70, b - 16, 17, (255, 214, 90), 7), z.glow(a + 70, b - 16, 70, (255, 190, 90), .9))))
    _soldier(p, 930, 1440, .88, t, 7, "open" if g else "flat", (70, 70) if g else (52, 52), flip=True, eyes_="shock" if g else "closed")
    s = v.get("secret")
    if s is not None: board(p, 270, 1010, "TOP SECRET", .8, (214, 40, 50), WHITE, pop(lt, s), rot=-6)

def _menu(p, x, y, w, k, dj):
    """Lit board over the counter."""
    c = (92, 44, 150) if dj else (196, 74, 44); p.rr(x, y, x + w, y + 132, 10, grad(y, y + 132, light(c, .15), dark(c, .2)), INK, 6); p.glow(x + w / 2, y + 66, 170, light(c, .4), .3)
    if dj:
        if k == 1: p.text(x + w / 2, y + 66, "1 JAN  18:00", 54, (255, 236, 150), max_w=w - 26)
        else: [p.rr(x + 22 + 24 * j, y + 110 - (20 + 62 * abs(math.sin(dj * (6 + j * .7) + j + k))), x + 40 + 24 * j, y + 112, 3, NEON[(j + k) % 5], None) for j in range(int((w - 40) // 24))]
    else:
        if k == 0: burger(p, x + w / 2, y + 116, .72)
        elif k == 1: p.text(x + w / 2, y + 66, "BURGERS", 70, (255, 236, 200), max_w=w - 30)
        else: p.poly([(x + w / 2 - 36, y + 50), (x + w / 2 + 36, y + 50), (x + w / 2 + 26, y + 118), (x + w / 2 - 26, y + 118)], (240, 232, 214), INK, 4); [p.rr(x + w / 2 - 32 + 13 * j, y + 18 + 8 * (j % 3), x + w / 2 - 22 + 13 * j, y + 56, 2, YEL, ol((220, 150, 20)), 2.5) for j in range(5)]

def _deck(p, x, y, t, s=1.0):
    with p.at(x, y, s):
        p.rr(-120, -26, 120, 34, 8, (62, 58, 78), INK, 5); p.ell(-18, -22, 92, 26, (22, 20, 32), INK, 5); [p.ell(-18, -22, q, q * .28, None, (70, 66, 90), 2) for q in (74, 58, 44)]; p.ell(-18, -22, 28, 8, NEON[0], None); a = t * 5; p.line([(-18, -22), (-18 + 80 * math.cos(a), -22 + 22 * math.sin(a))], (150, 146, 170), 4, .7); p.line([(94, -44), (74, -30), (34, -22)], (220, 220, 230), 7); p.ell(96, -42, 11, 7, (180, 178, 190), INK, 3)

def burgerdj(p, lt, dur, v, t, first):
    """A burger counter turns into a DJ booth: `gira` = second it flips."""
    g = v.get("gira", 1.5); u = prog(lt, g, .45); dj = u >= .5; beat = abs(math.sin(t * 6.4)); wall = mix((206, 150, 96), (62, 36, 104), smooth(u))
    p.image(decor.tile_wall(tuple(int(z) for z in ((62, 36, 104) if dj else (214, 158, 104))), 1250, 90)); p.rr(0, 0, W, 1250, 0, grad(0, 1250, (*dark(wall, .5), 190), (*wall, 40)), None)
    p.rr(-20, 1236, W + 20, H, 0, grad(1236, H, *(((70, 36, 110), (22, 12, 44)) if dj else ((150, 96, 74), (60, 36, 48)))), INK, 6); [p.line([(540 + k * 110, 1240), (540 + k * 230, H)], (40, 22, 40), 4, .5) for k in range(-7, 8)]; [p.line([(0, y), (W, y)], (40, 22, 40), 4, .5) for y in (1290, 1370, 1490, 1660)]
    sq = max(.05, abs(math.cos(math.pi * smooth(u))))
    for k, x in enumerate((60, 380, 750)): w = (290, 340, 270)[k]; p.c.save(); p.c.translate(0, 906); p.c.scale(1, sq); p.c.translate(0, -906); _menu(p, x, 790 if k == 1 else 840, w, k, t if dj else 0); p.c.restore()
    [p.line([(x, 710), (x, 790 if 400 < x < 700 else 840)], INK, 6) for x in (120, 290, 440, 660, 810, 960)] if sq > .9 else None
    if dj:
        for k in range(6): a = math.radians(90 + 46 * math.sin(t * 1.3 + k * 1.4)); x0 = 90 + 180 * k; p.c.drawPath(poly([(x0, 700), (x0 + 1100 * math.cos(a - .05), 700 + 1100 * math.sin(a)), (x0 + 1100 * math.cos(a + .05), 700 + 1100 * math.sin(a))]), p.paint(NEON[k % 5], .22, mode="Screen", blur=5))
    person(p, 540, 1330 - 14 * beat * dj, 1.0, seed=3, t=t, legs=False, arms=(-20, 72) if dj else (-30, 40), face="open" if dj else "smile", eyes_="happy" if dj else "open", cut="tee", top=(30, 28, 44) if dj else (240, 236, 226), glasses=False, hold=None if dj else (lambda z, a, b: burger(z, a, b + 6, .62)))
    y0 = 1330 - 14 * beat * dj; hx = 540 + 3 * math.sin(t * 1.9 + 3); hy = y0 - 318
    if dj: p.curve([(hx - 60, hy - 4), (hx - 46, hy - 66), (hx, hy - 86), (hx + 46, hy - 66), (hx + 60, hy - 4)], None, INK, 17); [p.rr(hx + q * 62 - 15, hy - 26, hx + q * 62 + 15, hy + 24, 10, NEON[1], INK, 5) for q in (-1, 1)]
    else: p.path(soft([(hx - 58, hy - 48), (hx - 46, hy - 94), (hx + 46, hy - 94), (hx + 58, hy - 48)], 12), (196, 74, 44), INK, 5); p.path(spline([(hx - 62, hy - 48), (hx, hy - 58), (hx + 62, hy - 48), (hx + 74, hy - 36), (hx, hy - 42), (hx - 60, hy - 38)], True), (160, 54, 36), INK, 5)
    c = (92, 50, 150) if dj else (176, 92, 56); p.rr(120, 1190, 960, 1222, 9, light(c, .45), INK, 6); p.rr(140, 1222, 940, 1440, 8, grad(1222, 1440, light(c, .05), dark(c, .35)), INK, 6)
    [p.rr(166 + 128 * k, 1246, 276 + 128 * k, 1414, 8, light(c, .12) if not dj else NEON[(k + int(t * 3)) % 5], dark(c, .4), 4, a=1 if not dj else .55 + .4 * beat) for k in range(6)]
    if dj:
        _deck(p, 285, 1180, t); _deck(p, 795, 1180, t + 1); burger(p, 540, 1192, .55)
        for sx in (56, 1024): p.rr(sx - 62, 1030, sx + 62, 1430, 10, (36, 30, 54), INK, 7); [p.ell(sx, q, r_ + 5 * beat, None, (84, 76, 116), INK, 6) or p.ell(sx, q, r_ * .4, None, INK, None) for q, r_ in ((1110, 34), (1210, 44), (1330, 50))]
    else:
        for x, s in ((270, .8), (400, .68), (720, .74)): burger(p, x, 1192, s)
        p.rr(800, 1100, 912, 1192, 8, (54, 50, 66), INK, 5); p.rr(812, 1112, 900, 1152, 4, (130, 230, 170), None); p.text(856, 1133, "€", 34, (20, 60, 40))
    crowd(p, [345, 620, 780, 950], 1470, t, .76, seed=2, party=dj, walk=0)
    if dj: p.glow(540, 1100, 640, NEON[int(t * 2) % 5], .2); notes(p, t, 540, 960, 5, 330)
    p.rr(0, 0, W, H, 0, WHITE, None, a=.45 * max(0, 1 - abs(lt - g - .22) / .2))

SETS = {"drac": drac, "coets": coets, "burgerdj": burgerdj}
EVENTS = {"drac": lambda v, d, f: [(0.05, "whoosh")] + ([(v["fuig"], "whoosh")] if v.get("fuig") is not None else []) + ([(v["confeti"], "pop")] if v.get("confeti") is not None else []),
          "coets": lambda v, d, f: [(v.get("foc", 1.4), "whoosh"), (v.get("foc", 1.4) + .95, "thud")] + ([(v["secret"], "thud")] if v.get("secret") is not None else []), "burgerdj": lambda v, d, f: [(v.get("gira", 1.5), "whoosh"), (v.get("gira", 1.5) + .4, "pop")]}
