"""Detail for the drawn scenes: worn walls, posters, wet streets, furnished rooms, kitchens, depth (haze, bokeh, floor reflections).
Everything that stands still is drawn once and reused. Invented posters and tags only, no brands, no facts."""
import functools, math, random
import numpy as np
import skia
from .common import W, H, clamp
from .toonkit import *

NEON = [(255, 70, 160), (70, 200, 255), (160, 100, 255), (90, 255, 170), (255, 190, 60)]
R = random.Random

def stains(p, x0, y0, x1, y1, c, n=14, seed=1):
    """Rain marks and soot running down a wall."""
    r = R(seed)
    for _ in range(n): x, y, w, h = x0 + (x1 - x0) * r.random(), y0 + (y1 - y0) * .6 * r.random(), 10 + 40 * r.random(), 90 + 260 * r.random(); p.rr(x, y, x + w, min(y1, y + h), w / 2, dark(c, .75), None, a=.10 + .14 * r.random(), blur=9)
def tag(p, x, y, s, c, seed=0, a=.8):
    """A scribbled graffiti tag (no words)."""
    r = R(seed); X = [(k * 22 + 10 * r.random(), (-34 if k % 2 else 26) * (.5 + .8 * r.random())) for k in range(8)]
    with p.at(x, y, s, rot=-8 + 10 * r.random()): p.curve(X, None, c, 9, a); p.curve([(0, 44), (70, 34), (170, 46)], None, c, 7, a); p.ell(X[3][0], X[3][1] - 34, 5, None, c, None, a=a); [p.line([(X[k][0], 40), (X[k][0], 40 + 20 + 34 * r.random())], c, 4, a * .7) for k in (1, 4, 6)]
def poster(p, x, y, w, h, seed, wall, fade=.22):
    """A gig poster: invented shapes, torn corner, staples."""
    r = R(seed); c = mix(NEON[seed % 5], wall, fade); d = mix((250, 244, 230), wall, fade); k = seed % 4; ink = mix(INK, wall, .2)
    with p.at(x, y, rot=-4 + 8 * r.random()):
        p.rr(5, 7, w + 5, h + 7, 2, (0, 0, 0), None, a=.35, blur=6); b = [(0, 0), (w, 0), (w, h * .82), (w * .84, h * .9), (w * .78, h), (0, h)]; p.poly(b, c if k != 1 else d, dark(c, .55), 3)
        with inside(p, poly(b)):
            if k == 0: [p.ell(w / 2, h * .42, w * (.40 - .09 * j), None, d if j % 2 == 0 else ink, None) for j in range(4)]
            elif k == 1: [p.poly([(w * .1 + j * w * .28, h * .7), (w * .24 + j * w * .28, h * .14), (w * .38 + j * w * .28, h * .7)], c if j % 2 else ink, None) for j in range(3)]
            elif k == 2: p.rr(w * .2, h * .16, w * .8, h * .62, 6, ink, None); [p.ell(w * .5, y_ * h, w * q, None, d, ink, 3) for y_, q in ((.28, .09), (.47, .15))]
            else: [p.line([(w * -.1, h * (.1 + .13 * j)), (w * 1.1, h * (.0 + .13 * j))], ink if j % 2 else d, h * .05) for j in range(5)]
            [p.rr(w * .1, h * (.76 + .07 * j), w * (.9 - .25 * j), h * (.80 + .07 * j), 1, ink, None, a=.85) for j in range(3)]
            p.poly([(0, 0), (w * .5, 0), (w * .16, h), (0, h)], WHITE, None, a=.10)
        [p.ell(q, 7, 3, None, (220, 220, 230), None) for q in (8, w - 8)]
def stickers(p, x0, y0, x1, y1, n, seed, wall):
    r = R(seed)
    for k in range(n):
        x, y, s, c = x0 + (x1 - x0) * r.random(), y0 + (y1 - y0) * r.random(), 11 + 10 * r.random(), mix(NEON[k % 5], wall, .15)
        with p.at(x, y, rot=50 * r.random() - 25): (p.ell(0, 0, s, None, c, WHITE, 3) if k % 3 == 0 else p.rr(-s * 1.4, -s * .8, s * 1.4, s * .8, 3, c if k % 3 == 1 else WHITE, dark(c, .4), 2.5)); p.line([(-s * .6, 0), (s * .6, 0)], INK, 3, .8)

@functools.lru_cache(8)
def brick_wall(wall):
    """Old Berlin yard wall, 1080 x 1240: single bricks with light edge and shadow, plaster patch, posters, tags, pipe, cables, cage lamp."""
    def d(p):
        r = R(6); p.rr(0, 0, W, 1240, 0, grad(0, 1240, dark(wall, .62), dark(wall, .12)), None)
        for j in range(36):
            for i in range(-1, 12):
                x, y = i * 106 + (j % 2) * 53, j * 35; q = mix(dark(wall, .34), light(wall, .13), r.random()); q = mix(q, (150, 74, 74), .22 * r.random())
                p.rr(x + 2, y + 3, x + 104, y + 33, 4, q, None, a=.92); p.line([(x + 7, y + 6), (x + 99, y + 6)], light(q, .22), 2.5, .55); p.line([(x + 7, y + 31), (x + 101, y + 31)], dark(q, .6), 3, .6)
                if r.random() < .16: p.ell(x + 20 + 60 * r.random(), y + 12 + 10 * r.random(), 7, 4, dark(q, .6), None, a=.6)
        stains(p, 0, 0, W, 1230, wall, 26, 3)
        P = spline([(700, 640), (820, 610), (990, 650), (1100, 700), (1100, 1010), (960, 1040), (860, 990), (760, 1010), (690, 860)], True); pl = light(mix(wall, (190, 176, 170), .35), .02); p.path(P, pl, dark(pl, .5), 5, a=.85)
        with inside(p, P): [p.ell(700 + 380 * r.random(), 620 + 400 * r.random(), 60, 22, dark(pl, .4), None, a=.16, blur=9) for _ in range(12)]; p.curve([(800, 620), (840, 720), (810, 800), (870, 900), (850, 1010)], None, dark(pl, .6), 4, .7); p.curve([(840, 720), (910, 760), (930, 830)], None, dark(pl, .6), 3, .7)
        for k, (x, y, w, h) in enumerate(((742, 860, 124, 168), (880, 838, 132, 180), (690, 1010, 112, 150), (820, 1030, 128, 170), (960, 1010, 116, 160), (560, 1050, 96, 130))): poster(p, x, y, w, h, 3 + 5 * k + k, wall)
        tag(p, 30, 1120, .9, mix(NEON[3], wall, .25), 4); tag(p, 520, 990, .8, mix(NEON[1], wall, .3), 9); tag(p, 850, 1206, .7, mix(NEON[0], wall, .2), 2)
        for w, c in ((34, dark(wall, .8)), (24, mix((132, 128, 146), wall, .35))): p.line([(1046, -10), (1046, 1240)], c, w)
        p.line([(1040, 0), (1040, 1240)], light(wall, .4), 4, .5); [p.rr(1024, y, 1068, y + 20, 3, dark(wall, .3), INK, 4) for y in (260, 640, 1000)]
        [p.curve([(-10, y), (300, y + g), (700, y + g * .7), (1030, y - 20)], None, dark(wall, .85), 6) for y, g in ((300, 60), (322, 84))]
        p.rr(0, 1206, W, 1240, 0, grad(1206, 1240, (0, 0, 0, 0), (0, 0, 0, 170)), None)
    return layer(W, 1240, d)
def weather(p, x0, y0, x1, y1, c, seed=0, base=True):
    """Wear on a building front: panel joints, soot, posters, stickers and tags along the foot."""
    r = R(seed + 31); [p.line([(x0 + 4, y), (x1 - 4, y)], dark(c, .35), 2.5, .45) for y in range(int(y0) + 60, int(y1), 74)]; stains(p, x0, y0, x1 - 30, y1, c, 24, seed)
    for _ in range(60): x, y = x0 + (x1 - x0) * r.random(), y0 + (y1 - y0) * r.random(); p.ell(x, y, 3 + 9 * r.random(), 3 + 5 * r.random(), dark(c, .5) if r.random() < .6 else light(c, .3), None, a=.18)
    if base:
        for k in range(9): x = x0 + 12 + (x1 - x0 - 90) * r.random(); poster(p, x, y1 - 150 + 40 * r.random(), 58, 78, 2 + 3 * k, c, .3) if not 400 < x < 640 else None
        tag(p, x0 + 24, y1 - 60, .8, mix(NEON[3], c, .3), seed); tag(p, x1 - 190, y1 - 70, .8, mix(NEON[0], c, .3), seed + 1); tag(p, x1 - 330, y1 - 190, .55, mix(NEON[1], c, .35), seed + 2)
def club_inside(p, x0, y0, x1, y1, t, c):
    """What you see through the open door: beams, a mirror ball, dancing silhouettes."""
    with inside(p, poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])):
        w, h = x1 - x0, y1 - y0; p.rr(x0, y0, x1, y1, 0, grad(y0, y1, dark(c, .55), light(c, .15)), None)
        for k in range(4): a = math.radians(90 + 40 * math.sin(t * 1.7 + k * 1.5)); X = x0 + w * (k + .5) / 4; p.c.drawPath(poly([(X, y0), (X + h * 1.2 * math.cos(a) + 24, y0 + h * 1.2), (X + h * 1.2 * math.cos(a) - 24, y0 + h * 1.2)]), p.paint(NEON[(k + int(t * 2)) % 5], .5, mode="Screen", blur=4))
        p.ell((x0 + x1) / 2, y0 + 34, 17, None, (230, 236, 250), INK, 3); [p.line([((x0 + x1) / 2 - 16, y0 + 24 + 9 * k), ((x0 + x1) / 2 + 16, y0 + 24 + 9 * k)], (150, 160, 200), 2) for k in range(3)]
        for k in range(6):
            X = x0 + w * (k + .4) / 5.6; j = 9 * abs(math.sin(t * 6.4 + k)); Y = y1 - h * (.34 + .07 * (k % 2)) - j; q = dark(c, .82); p.ell(X, Y, 15, 17, q, None); p.rr(X - 19, Y + 15, X + 19, y1 + 9, 9, q, None); sd = 1 if k % 2 else -1; p.limb([(X + sd * 14, Y + 26), (X + sd * 26, Y - 4), (X + sd * 18, Y - 32)], q, 9, None)
def lamp(p, x, y, c, t):
    """Cage lamp over the door, flickers a little."""
    f = .85 + .15 * math.sin(t * 13) * (math.sin(t * 2.3) > .6); p.rr(x - 30, y - 34, x + 30, y - 14, 5, (60, 56, 72), INK, 4); p.ell(x, y + 4, 25, 27, light(c, .75), INK, 4); [p.line([(x + q, y - 14), (x + q * .8, y + 27)], INK, 3) for q in (-15, 0, 15)]; p.glow(x, y + 6, 190, light(c, .5), .55 * f)
    p.c.drawPath(poly([(x - 26, y + 20), (x + 26, y + 20), (x + 250, y + 560), (x - 250, y + 560)]), p.paint(grad(y + 20, y + 560, (*light(c, .6), 70), (*c, 0)), f, blur=26, mode="Screen"))

@functools.lru_cache(8)
def cobbles(dk, wet=True):
    """Pavement seen from above at an angle, 1080 x 700: rows get larger towards the viewer; worn stones, moss joints, drain, leaves, puddles."""
    c = mix((74, 66, 100), (168, 162, 166), dk)
    def d(p):
        r = R(3); p.rr(0, 0, W, 700, 0, grad(0, 700, dark(c, .35), dark(c, .62)), None); p.rr(0, 0, W, 26, 0, light(c, .20), dark(c, .5), 4); [p.line([(x, 0), (x - 6, 26)], dark(c, .4), 4) for x in range(90, W, 180)]
        y = 32; j = 0
        while y < 700:
            h = 24 + 5.2 * j; w = 58 + 9 * j; x = -w * (.5 if j % 2 else 0) - 10
            while x < W + 10:
                ww = w * (.84 + .3 * r.random()); q = mix(dark(c, .3), light(c, .10), r.random()); q = mix(q, (110, 92, 140), .18 * r.random()); p.rr(x + 3, y + 2, x + ww - 3, y + h - 3, min(13, h * .32), q, dark(q, .5), 3); p.rr(x + 9, y + 5, x + ww - 12, y + 5 + h * .22, 5, light(q, .24), None, a=.5); x += ww
            y += h; j += 1
        for k in range(16): x, yy = W * r.random(), 40 + 640 * r.random(); q = [(214, 140, 60), (190, 90, 60), (150, 150, 80)][k % 3]; p.path(spline([(x, yy), (x + 11, yy - 7), (x + 24, yy + 1), (x + 11, yy + 7)], True), mix(q, c, .25), None, a=.85)
        p.rr(836, 74, 964, 112, 5, dark(c, .7), dark(c, .85), 5); [p.line([(852 + 16 * k, 80), (850 + 16 * k, 106)], dark(c, .25), 5) for k in range(8)]
        if wet:
            for x, yy, a, b in ((250, 250, 190, 30), (790, 330, 230, 38), (480, 470, 260, 44)):
                q = spline([(x - a, yy), (x - a * .4, yy - b), (x + a * .5, yy - b * .8), (x + a, yy + b * .1), (x + a * .3, yy + b), (x - a * .6, yy + b * .8)], True); p.path(q, mix((44, 48, 92), (150, 190, 220), dk), None, a=.75); p.path(q, None, light(c, .2), 3, a=.5); p.line([(x - a * .4, yy - b * .3), (x + a * .3, yy - b * .4)], WHITE, 3, .4)
    return layer(W, 700, d)

@functools.lru_cache(12)
def ofen(p, x, y, s=1.0, c=(52, 116, 84)):
    """The tall tiled stove that still stands in old Berlin flats (drawn from photos); x = centre, y = floor."""
    c0 = p.c; c0.save(); c0.translate(x, y); c0.scale(s, s)
    def tiles(x0, y0, n, m, w, h, rel):
        for j in range(m):
            for i in range(n):
                a, b = x0 + i * w, y0 + j * h; k = mix(c, dark(c, .25), r_(i, j + int(-y0) % 7)); p.rr(a, b, a + w, b + h, 3, grad(b, b + h, light(k, .22), dark(k, .18)), dark(c, .62), 4); rel and p.rr(a + 12, b + 12, a + w - 12, b + h - 12, 12, None, dark(k, .28), 4); p.path(skia.Path().addPoly([skia.Point(a + 9, b + h * .5), skia.Point(a + 9, b + 9), skia.Point(a + w * .5, b + 9)], False), None, light(k, .62), 5, a=.75)
    p.rr(-142, -150, 142, 0, 4, c, INK, 8); tiles(-138, -146, 4, 2, 69, 71, False); p.rr(-152, -172, 152, -146, 6, light(c, .14), INK, 6)
    p.rr(-122, -640, 122, -170, 4, c, INK, 8); tiles(-118, -636, 3, 6, 78.6, 77.6, True)
    p.path(spline([(-150, -640), (-150, -672), (-118, -690), (-60, -696), (0, -736), (60, -696), (118, -690), (150, -672), (150, -640)], True), light(c, .1), INK, 7); p.ell(0, -690, 22, 20, dark(c, .2), INK, 5); p.line([(-136, -658), (136, -658)], light(c, .5), 6, .8)
    p.rr(-74, -548, 74, -462, 4, (34, 24, 30), INK, 7); p.ell(0, -478, 30, 18, (214, 120, 60), INK, 5); p.rr(-62, -330, 62, -232, 6, (64, 54, 58), INK, 7); p.rr(-52, -320, -2, -242, 4, None, (110, 96, 100), 4); p.rr(2, -320, 52, -242, 4, None, (110, 96, 100), 4); p.ell(-12, -282, 6, None, (214, 176, 96), INK, 3); p.ell(12, -282, 6, None, (214, 176, 96), INK, 3); [p.rr(-40 + 22 * k, -256, -30 + 22 * k, -248, 2, (255, 150, 60), None) for k in range(4)]
    c0.restore()
def stuck(p, q, y=196):
    """Plaster cornice and ceiling rose of an Altbau."""
    k = light(q, .5); p.rr(-10, -10, W + 10, y - 60, 0, grad(0, y, dark(k, .22), dark(k, .08)), None)
    for a, b, g in ((y - 60, y - 38, .1), (y - 38, y + 8, .0), (y + 8, y + 26, .16)): p.rr(-10, a, W + 10, b, 0, dark(k, g), dark(q, .3), 4)
    for i in range(25): x = 22 + 45 * i; p.ell(x, y - 15, 15, 17, light(k, .4), dark(q, .2), 3.4); p.curve([(x - 8, y - 10), (x, y - 26), (x + 8, y - 10)], None, dark(q, .15), 3, .7)
    p.rr(-10, y + 26, W + 10, y + 62, 0, dark(q, .25), None, a=.35, blur=8); [p.ell(540, 60, 250 - 62 * i, 44 - 11 * i, light(k, .2 * (i % 2)), dark(q, .25), 4) for i in range(4)]
def room_wall(q, day, seed=0):
    """A room in an old Berlin flat, 1080 x 1920: high plaster wall with cornice, panels, tiled stove, tall skirting, old floorboards."""
    def d(p):
        r = R(seed + 11); p.rr(0, 0, W, 1250, 0, grad(0, 1250, dark(q, .26), light(q, .10)), None); s = light(q, .2)
        for x0, x1 in ((24, 330), (368, 712), (750, 1056)):          # thin plaster frames on the wall
            p.rr(x0, 300, x1, 1060, 10, None, dark(q, .2), 9, a=.5); p.rr(x0, 300, x1, 1060, 10, None, s, 4, a=.9); p.rr(x0 + 20, 320, x1 - 20, 1040, 6, None, s, 3, a=.5); [p.ell(x, y, 15, None, mix(q, s, .6), s, 3, a=.8) for x in (x0, x1) for y in (300, 1060)]
        p.ell(540, 1000, 620, 420, light(q, .5), None, a=.22, blur=60); stuck(p, q)
        seed < 90 and ofen(p, 986 if seed % 2 == 0 else 96, 1262, .92, mix([(52, 116, 84), (150, 74, 48), (124, 176, 160)][seed % 3], (54, 44, 90), .34 * (1 - day)))
        sk = light(q, .5); p.rr(-10, 1168, (868 if seed % 2 == 0 and seed < 90 else W + 10), 1250, 0, grad(1168, 1250, light(sk, .3), sk), dark(q, .45), 5) if seed % 2 == 0 else p.rr(214, 1168, W + 10, 1250, 0, grad(1168, 1250, light(sk, .3), sk), dark(q, .45), 5); p.line([(0 if seed % 2 == 0 else 220, 1186), (860 if seed % 2 == 0 else W, 1186)], dark(sk, .2), 4, .7)
        f = mix((104, 70, 74), (188, 136, 96), day)
        p.rr(-10, 1248, W + 10, H, 0, f, INK, 5)
        for i in range(-11, 13):          # long boards that run into the room
            a, b = 540 + 62 * i, 540 + 62 * (i + 1); g = mix(f, dark(f, .26), r.random() * .8); p.path(poly([(a, 1252), (b, 1252), (540 + (b - 540) * 2.6, H), (540 + (a - 540) * 2.6, H)]), g, dark(f, .55), 4)
            for _ in range(3): u = r.random(); k = 1 + 1.6 * u; y = 1252 + 660 * u; x = 540 + (a + 31 - 540) * k; p.ell(x, y, 5 + 5 * u, 9 + 12 * u, None, dark(g, .3), 3, a=.6)
            u = .15 + .7 * r.random(); k = 1 + 1.6 * u; p.line([(540 + (a - 540) * k, 1252 + 668 * u), (540 + (b - 540) * k, 1252 + 668 * u)], dark(f, .55), 4)
        p.rr(0, 1250, W, 1300, 0, grad(1250, 1300, dark(f, .6), f), None, a=.4)
    return layer(W, H, d)
def plant(p, x, y, s=1.0, t=0.0):
    G = (70, 150, 96)
    with p.at(x, y, s):
        for k, a in enumerate((-62, -34, -8, 20, 46, 70)):
            b = math.radians(a + 2.5 * math.sin(t * 1.3 + k)); L = 150 + 34 * (k % 3); tx, ty = L * math.sin(b), -70 - L * math.cos(b); m = (tx * .5 - 18 * math.cos(b), -70 - L * .55 * math.cos(b)); n = (tx * .5 + 20 * math.cos(b), -70 - L * .5 * math.cos(b)); g = mix(G, light(G, .25), k % 3 / 2)
            p.path(spline([(0, -66), m, (tx, ty), n], True), g, ol(G), 4); p.curve([(0, -66), ((m[0] + n[0]) / 2, (m[1] + n[1]) / 2), (tx, ty)], None, light(g, .35), 3, .8)
        p.poly([(-46, -72), (46, -72), (34, 0), (-34, 0)], (214, 124, 88), INK, 5); p.rr(-52, -84, 52, -62, 5, (230, 146, 106), INK, 5); p.line([(-32, -56), (-26, -8)], WHITE, 5, .3)
def fairy(p, y, t, n=13, sag=46):
    """String of small warm bulbs."""
    X = [(-20 + (W + 40) * k / (n - 1), y + sag * math.sin(math.pi * ((k * 3 / (n - 1)) % 1))) for k in range(n)]; p.curve(X, None, (40, 32, 54), 4)
    for k, (x, b) in enumerate(X): c = ((255, 214, 120), (255, 150, 120), (150, 220, 255))[k % 3]; g = .6 + .4 * math.sin(t * 3 + k * 1.7); p.glow(x, b + 14, 60, c, .55 * g); p.ell(x, b + 14, 8, 11, light(c, .4), None)

@functools.lru_cache(12)
def tile_wall(c, y1, s):
    """Glazed kitchen tiles with highlights, a steel rail with tools, a shelf with jars."""
    def d(p):
        r = R(4); p.rr(0, 0, W, y1, 0, grad(0, y1, dark(c, .35), dark(c, .2)), None)
        for j in range(-1, int(y1 / s) + 1):
            for i in range(-1, 16): x, y = i * s, j * s; q = mix(dark(c, .10), light(c, .16), r.random()); p.rr(x + 3, y + 3, x + s - 3, y + s - 3, 6, q, None); p.poly([(x + 9, y + 9), (x + s * .55, y + 9), (x + 9, y + s * .5)], WHITE, None, a=.13); p.line([(x + 8, y + s - 7), (x + s - 8, y + s - 7)], dark(q, .4), 3, .45)
        stains(p, 0, 200, W, y1, c, 8, 5); p.rr(0, y1 - 90, W, y1, 0, grad(y1 - 90, y1, (0, 0, 0, 0), (0, 0, 0, 120)), None)
    return layer(W, int(y1), d)
def jars(p, x, y, w, n=5, seed=0, wood=(150, 100, 70)):
    """A wooden shelf with jars, a plant pot and bowls standing on y."""
    r = R(seed); p.rr(x - 12, y, x + w + 12, y + 18, 3, wood, INK, 5); p.line([(x - 6, y + 5), (x + w + 6, y + 5)], light(wood, .35), 4, .8); [p.poly([(q, y + 18), (q + 18, y + 18), (q + 9, y + 50)], dark(wood, .2), INK, 4) for q in (x + 14, x + w - 32)]
    for k in range(n):
        a = x + w * (k + .5) / n; h = 54 + 36 * r.random(); b = min(30, w / n * .42); c = [(214, 90, 70), (230, 180, 80), (110, 160, 90), (170, 120, 80), (240, 226, 200)][(k + seed) % 5]
        if k % 3 == 2: p.path(spline([(a - b, y - 30), (a + b, y - 30), (a + b * .5, y - 2), (a - b * .5, y - 2)], True), light(c, .2), INK, 4); p.line([(a - b * .8, y - 27), (a + b * .8, y - 27)], WHITE, 4, .5)
        else: p.rr(a - b, y - h, a + b, y - 1, 8, (222, 236, 240), INK, 4, a=.9); p.rr(a - b + 4, y - h * .66, a + b - 4, y - 5, 5, c, None); [p.ell(a - b + 9 + (2 * b - 18) * r.random(), y - 10 - h * .5 * r.random(), 4, None, light(c, .4), None) for _ in range(6)]; p.rr(a - b - 2, y - h - 12, a + b + 2, y - h + 3, 4, dark(wood, .1), INK, 4); p.line([(a - b + 7, y - h + 10), (a - b + 7, y - 12)], WHITE, 5, .55)
def bottles(p, x, y, w, n=7, seed=0):
    r = R(seed); p.rr(x - 12, y, x + w + 12, y + 16, 3, (120, 78, 60), INK, 5)
    for k in range(n):
        a = x + w * (k + .5) / n; h = 80 + 40 * r.random(); c = [(70, 130, 90), (170, 100, 50), (110, 60, 90), (200, 210, 200), (190, 60, 60)][(k * 2 + seed) % 5]; p.path(soft([(a - 15, y - 1), (a - 15, y - h * .6), (a - 6, y - h * .75), (a - 6, y - h), (a + 6, y - h), (a + 6, y - h * .75), (a + 15, y - h * .6), (a + 15, y - 1)], 5), c, INK, 4); p.rr(a - 12, y - h * .5, a + 12, y - h * .2, 2, (244, 234, 210), None); p.line([(a - 9, y - h * .58), (a - 9, y - 8)], WHITE, 4, .5)

@functools.lru_cache(4)
def city(ni=True):
    """Two rows of Berlin roofs: hazy far blocks, near houses with gables, chimneys, dormers, aerials and lit windows, a dome and a crane, 1080 x 620."""
    c = (52, 42, 92) if ni else (150, 162, 190); lit = [(255, 214, 120), (255, 180, 110), (190, 220, 255)] if ni else [(214, 228, 240)] * 3
    def d(p):
        r = R(5); x = -20
        while x < W + 20: w, h = 50 + 90 * r.random(), 190 + 170 * r.random(); q = mix(c, (150, 110, 170) if ni else (214, 220, 232), .42); p.rr(x, 620 - h, x + w, 630, 0, q, None); [p.rr(x + 9 + 20 * a, 620 - h + 12 + 24 * b, x + 17 + 20 * a, 620 - h + 22 + 24 * b, 0, lit[0], None, a=.35) for a in range(int(w // 22)) for b in range(9) if r.random() < .3]; x += w
        p.rr(0, 240, W, 630, 0, grad(240, 630, (*((130, 90, 160) if ni else (236, 240, 244)), 0), (*((130, 90, 160) if ni else (236, 240, 244)), 120)), None)
        q = mix(c, (90, 150, 140), .35); p.rr(150, 380, 310, 630, 0, q, ol(q), 4); p.path(spline([(160, 384), (172, 320), (230, 284), (288, 320), (300, 384)], True), light(q, .12), ol(q), 4); p.rr(216, 240, 244, 290, 3, q, ol(q), 4); p.line([(230, 240), (230, 196)], ol(q), 5); p.ell(230, 192, 7, None, (240, 206, 110), None)      # dome
        k_ = (214, 160, 70); [p.line(z, mix(k_, c, .45), 6) for z in ([(925, 630), (925, 200)], [(800, 226), (1070, 226)], [(925, 200), (820, 226)], [(925, 200), (1050, 226)], [(840, 226), (840, 300)])]; p.ell(925, 198, 5, None, (255, 80, 80), None)                       # crane
        x = -30; j = 0
        while x < W + 20:
            w, h = 118 + 70 * r.random(), 130 + 110 * r.random(); y = 630 - h; q = mix(c, light(c, .22), r.random()); q = mix(q, (170, 90, 90) if j % 3 == 0 else (90, 100, 150), .16); o = ol(q); ro = mix(dark(q, .25), (140, 60, 60), .3)
            p.rr(x, y, x + w, 640, 0, grad(y, 630, light(q, .08), dark(q, .18)), o, 4); p.poly([(x - 6, y), (x + 14, y - 44), (x + w - 14, y - 44), (x + w + 6, y)], ro, o, 4); [p.rr(a, y - 74, a + 16, y - 36, 0, dark(ro, .1), o, 3) for a in (x + 26, x + w - 44)]
            if j % 2: p.line([(x + w * .5, y - 44), (x + w * .5, y - 100)], o, 3); [p.line([(x + w * .5 - 14, y - 94 + 13 * b), (x + w * .5 + 14, y - 94 + 13 * b)], o, 3) for b in range(3)]
            p.rr(x + w * .5 - 12, y - 34, x + w * .5 + 12, y - 10, 2, lit[j % 3], o, 3)
            for a in range(int((w - 20) // 34)):
                for b in range(int((h - 10) // 44)):
                    X, Y = x + 14 + 34 * a, y + 14 + 44 * b; on = r.random() < (.5 if ni else .9); p.rr(X, Y, X + 20, Y + 27, 2, lit[int(3 * r.random())] if on else dark(q, .5), o, 2.5); p.line([(X + 10, Y), (X + 10, Y + 27)], o, 2); p.rr(X - 3, Y + 27, X + 23, Y + 31, 0, light(q, .25), None)
            x += w; j += 1
    return layer(W, 640, d)

def bokeh(p, t, n=11, night=True, seed=0):
    """Out-of-focus lights drifting close to the lens: gives depth."""
    r = R(seed + 8)
    for k in range(n):
        x, y, s = W * r.random() + 26 * math.sin(t * .5 + k), 120 + 1640 * r.random() - 30 * ((t * .3 + k) % 3), 12 + 34 * r.random(); c = NEON[k % 5] if night else (255, 244, 214)
        p.ell(x % W, y, s, None, c, None, a=.09 + .05 * math.sin(t * 1.4 + k), blur=9)
def beams(p, t, y=1240, n=4):
    """Soft moving light shafts from above."""
    for k in range(n): a = math.radians(90 + 24 * math.sin(t * .8 + k * 1.9)); x = W * (k + .5) / n; L = 1500; p.c.drawPath(poly([(x - 10, -20), (x + 10, -20), (x + L * math.cos(a) + 150, L), (x + L * math.cos(a) - 150, L)]), p.paint(grad(0, y, (*NEON[k % 5], 60), (*NEON[k % 5], 0)), .8, blur=22, mode="Screen"))
@functools.lru_cache(2)
def _mask():
    a = np.zeros((480, W, 4), np.uint8); g = (np.linspace(1, 0, 480) ** 1.6 * 255).astype(np.uint8)[:, None]; a[..., :3] = 255; a[..., 3] = g; return skia.Image.fromarray(a.copy(), colorType=skia.kRGBA_8888_ColorType, copy=True)
def reflect(p, surf, y, a=.3):
    """The wet ground mirrors everything that stands above y."""
    im = surf.makeImageSnapshot(skia.IRect.MakeLTRB(0, int(y - 480), W, int(y))); c = p.c; c.save(); c.clipRect(skia.Rect.MakeLTRB(0, y, W, y + 480)); c.saveLayer(None, skia.Paint(Alphaf=a))
    c.save(); c.translate(0, 2 * y); c.scale(1, -1); c.drawImage(im, 0, y - 480, skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(ImageFilter=skia.ImageFilters.Blur(3, 9))); c.restore()
    c.drawImage(_mask(), 0, y, skia.SamplingOptions(), skia.Paint(BlendMode=skia.BlendMode.kDstIn)); c.restore(); c.restore()
def heads(p, t, y=1690, seed=0, party=True):
    """Dark blurred crowd right in front of the camera."""
    r = R(seed + 2)
    for k in range(7): x = -20 + 190 * k + 40 * r.random(); j = 16 * abs(math.sin(t * 6.4 + k)) if party else 4 * math.sin(t + k); p.ell(x, y - j + 30 * r.random(), 74, 84, (12, 9, 26), None, a=.92, blur=7); p.rr(x - 120, y + 70 - j, x + 120, H + 40, 70, (12, 9, 26), None, a=.92, blur=7)

# ------------------------------------------------------------------ interiors
def grain(p, x0, y0, x1, y1, c, n=26, seed=0):
    """Wood grain with a few knots."""
    r = R(seed + 5)
    for k in range(n): y = y0 + (y1 - y0) * (k + r.random()) / n; x = x0 + (x1 - x0) * r.random() * .7; L = 120 + 380 * r.random(); p.curve([(x, y), (min(x1, x + L * .5), y + 5 * r.random() - 2), (min(x1, x + L), y + 2)], None, dark(c, .35) if k % 3 else light(c, .25), 2.5 + 1.5 * r.random(), .45)
    for _ in range(3): x, y = x0 + (x1 - x0) * r.random(), y0 + (y1 - y0) * r.random(); p.ell(x, y, 15, 7, None, dark(c, .4), 3, a=.5); p.ell(x, y, 7, 3, dark(c, .45), None, a=.6)
def frame_pic(p, x, y, w, h, kind=0, wood=(130, 84, 60)):
    """Framed picture: 0 the TV tower, 1 abstract, 2 portrait of a bear in a ruff, 3 the river."""
    p.rr(x + 6, y + 9, x + w + 6, y + h + 9, 3, (0, 0, 0), None, a=.35, blur=7); p.rr(x, y, x + w, y + h, 3, wood, INK, 5); p.rr(x + 4, y + 4, x + w - 4, y + 12, 2, light(wood, .35), None, a=.8); a, b, c, d = x + 14, y + 14, x + w - 14, y + h - 14; G = poly([(a, b), (c, b), (c, d), (a, d)])
    p.path(G, (238, 226, 200), None)
    with inside(p, G):
        if kind == 0:          # the TV tower behind the roofs, as a naive painting
            p.rr(a, b, c, d, 0, grad(b, d, (150, 200, 220), (246, 220, 170)), None); m = a + (c - a) * .62; z = (d - b) / 150; p.line([(m, d), (m, b + 10)], (150, 110, 130), 5 * z); p.ell(m, b + (d - b) * .36, 15 * z, None, (226, 110, 90), (150, 70, 80), 3); p.ell(a + 24, b + 22, 11, None, (255, 214, 110), None); [p.poly([(a + (c - a) * q, d), (a + (c - a) * q, d - h * z), (a + (c - a) * (q + .125), d - (h + 20) * z), (a + (c - a) * (q + .25), d - h * z), (a + (c - a) * (q + .25), d)], k, (110, 70, 80), 3) for q, h, k in ((0, 44, (120, 160, 130)), (.25, 34, (230, 150, 110)), (.5, 42, (240, 200, 120)), (.75, 30, (130, 150, 190)))]
        elif kind == 1: [p.ell(a + (c - a) * q, b + (d - b) * z, s, None, k, None, a=.9) for q, z, s, k in ((.35, .4, 26, (230, 90, 80)), (.65, .5, 20, (60, 120, 160)), (.5, .75, 15, (240, 190, 70)))]; p.line([(a, d), (c, b)], INK, 4)
        elif kind == 2: m = (a + c) / 2; p.rr(a, b, c, d, 0, (70, 84, 80), None); p.ell(m, d + 6, 40, 30, (90, 50, 60), INK, 3); [p.ell(m + q * 11, d - 24, 9, 8, WHITE, INK, 2) for q in range(-2, 3)]; [p.ell(m + sd * 19, d - 72, 9, None, (130, 84, 56), INK, 3) for sd in (-1, 1)]; p.ell(m, d - 50, 25, 24, (130, 84, 56), INK, 3); p.ell(m, d - 42, 12, 9, (226, 196, 160), None); [p.ell(m + sd * 9, d - 55, 3, None, INK, None) for sd in (-1, 1)]; p.ell(m, d - 46, 4, 3, INK, None)
        else: p.rr(a, b, c, d, 0, grad(b, d, (244, 196, 150), (90, 130, 170)), None); [p.line([(a, b + (d - b) * (.55 + .12 * k)), (c, b + (d - b) * (.55 + .12 * k))], WHITE, 3, .5) for k in range(4)]; p.rr(a + 10, b + (d - b) * .3, a + 50, b + (d - b) * .52, 0, (120, 70, 80), None)
    p.poly([(a, b), (a + (c - a) * .4, b), (a, b + (d - b) * .7)], WHITE, None, a=.14)
@functools.lru_cache(6)
def restaurant(kind="warm"):
    """Dining room wall 1080 x 1400: plaster, panelling, bottle shelves, pictures, window with evening lights, hanging plants."""
    c = {"warm": (206, 150, 108), "green": (84, 128, 112)}[kind]; wd = (124, 78, 56)
    def d(p):
        r = R(9); p.rr(0, 0, W, 1400, 0, grad(0, 1200, dark(c, .42), light(c, .16)), None); stains(p, 0, 0, W, 1000, c, 8, 8); [p.ell(W * r.random(), 1000 * r.random(), 3 + 5 * r.random(), None, light(c, .4), None, a=.18) for _ in range(120)]
        p.rr(60, 700, 380, 1060, 6, wd, INK, 7); G = poly([(82, 722), (358, 722), (358, 1040), (82, 1040)]); p.path(G, grad(722, 1040, (28, 26, 66), (120, 76, 110)), None)
        with inside(p, G): [p.ell(82 + 276 * r.random(), 760 + 280 * r.random(), 10 + 16 * r.random(), None, [(255, 206, 120), (255, 130, 110), (130, 200, 255)][k % 3], None, a=.35, blur=5) for k in range(6)]; __import__('ber30.kiez', fromlist=['x']).vista(p, 82, 722, 358, 1040, 0.0); p.poly([(90, 1040), (190, 722), (230, 722), (130, 1040)], WHITE, None, a=.12)
        [p.line(z, wd, 9) for z in ([(220, 722), (220, 1040)], [(82, 880), (358, 880)])]; p.rr(44, 1056, 396, 1080, 4, light(wd, .2), INK, 5)
        bottles(p, 660, 830, 350, 9, 1); bottles(p, 660, 1000, 350, 8, 4); frame_pic(p, 450, 730, 150, 180, 0); frame_pic(p, 466, 936, 118, 110, 1)
        q = dark(wd, .1); p.rr(0, 1110, W, 1400, 0, grad(1110, 1400, light(q, .08), dark(q, .3)), INK, 5); p.rr(-5, 1096, W + 5, 1120, 3, light(q, .3), INK, 4)
        for k in range(8): p.rr(18 + 135 * k, 1146, 130 + 135 * k, 1390, 5, None, dark(q, .4), 5); p.line([(24 + 135 * k, 1152), (124 + 135 * k, 1152)], light(q, .3), 3, .6)
    return layer(W, 1400, d)
@functools.lru_cache(4)
def velvet():
    """Ballroom of the twenties: heavy curtains, gold fan pattern, parquet."""
    def d(p):
        g = (232, 190, 96); p.rr(0, 0, W, 1240, 0, grad(0, 1240, (58, 12, 32), (124, 30, 48)), None)
        for j in range(9):
            for i in range(-1, 7): x, y = i * 180 + (90 if j % 2 else 0), 120 + j * 132; [p.ell(x, y, 28 * q, None, None, g, 2.5, a=.17) for q in (1, 2, 3)]; [p.line([(x, y), (x + 84 * math.cos(a), y - 84 * math.sin(a))], g, 2, .15) for a in (.5, 1.05, 1.57, 2.1, 2.64)]
        for sd in (0, 1):
            for k in range(6):
                x = (k * 34) if not sd else W - k * 34; b = 1230 - 10 * k; w = 26; q = mix((150, 24, 48), (84, 10, 34), (k % 2) * .8); f = -1 if sd else 1; p.path(spline([(x, 0), (x + f * w, 0), (x + f * (w + 6), 500), (x + f * (w - 40 + 10 * k * .3), 860), (x + f * w * .9, b), (x - f * 8, b), (x - f * 16, 860), (x, 500)], True), q, dark(q, .5), 4); p.curve([(x + f * 9, 10), (x + f * 13, 500), (x - f * 6, 860), (x + f * 7, b - 20)], None, light(q, .3), 5, .5)
            x = 90 if not sd else W - 90; p.rr(x - 100, 846, x + 100, 874, 10, g, ol(g), 5); p.path(spline([(x - 14, 874), (x + 14, 874), (x + 20, 960), (x - 20, 960)], True), g, ol(g), 4); [p.line([(x - 12 + 6 * k, 900), (x - 15 + 7.5 * k, 958)], dark(g, .4), 3) for k in range(5)]
        for y in (0, 1): [p.path(spline([(k * 180 - 100, -10), (k * 180 + 100, -10), (k * 180 + 60, 90 - 30 * y), (k * 180, 124 - 40 * y), (k * 180 - 60, 90 - 30 * y)], True), mix((150, 24, 48), (100, 14, 40), y), dark((120, 20, 44), .5), 5) for k in range(7)]
        p.rr(0, 1200, W, 1240, 0, (60, 30, 36), g, 4); f = (116, 72, 56); p.rr(0, 1240, W, H, 0, dark(f, .45), None); j = 0; y = 1240
        while y < H:
            h = 30 + 9 * j; w = 110 + 26 * j
            for i in range(-1, 12): x = i * w + (w / 2 if j % 2 else 0); q = mix(f, dark(f, .35), r_(i, j)); p.poly([(x, y), (x + w, y), (x + w - w * .22, y + h), (x - w * .22, y + h)], q, dark(f, .6), 3); p.line([(x + 6, y + 5), (x + w - 8, y + 5)], light(q, .3), 3, .4)
            y += h; j += 1
        p.rr(0, 1240, W, H, 0, grad(1240, H, (0, 0, 0, 0), (0, 0, 0, 120)), None)
    return layer(W, H, d)
def r_(i, j): return ((i * 73 + j * 151) % 97) / 97
def chandelier(p, x, y, t):
    g = (240, 200, 110); p.line([(x, -10), (x, y - 60)], ol(g), 8); p.line([(x, -10), (x, y - 60)], g, 4); p.glow(x, y, 460, (255, 220, 150), .55)
    for w, z in ((190, 0), (120, -44)):
        p.curve([(x - w, y + z), (x, y + z + 34), (x + w, y + z)], None, ol(g), 12); p.curve([(x - w, y + z), (x, y + z + 34), (x + w, y + z)], None, g, 7)
        for k in range(7): u = k / 6 * 2 - 1; X, Y = x + w * u, y + z + 34 * (1 - u * u) * .95; p.rr(X - 5, Y - 34, X + 5, Y - 6, 2, (250, 244, 226), ol(g), 2.5); p.ell(X, Y - 44, 6, 11 + 2 * math.sin(t * 11 + k * 2), (255, 224, 130), None); p.glow(X, Y - 44, 46, (255, 220, 130), .7); p.poly([(X, Y + 6), (X + 7, Y + 20), (X, Y + 36), (X - 7, Y + 20)], (226, 240, 255), (150, 170, 200), 2, a=.85)
@functools.lru_cache(2)
def court():
    """Dark panelled courtroom with law books."""
    c = (120, 74, 56)
    def d(p):
        p.rr(0, 0, W, 1400, 0, grad(0, 1300, dark(c, .6), c), None); grain(p, 0, 0, W, 1300, c, 90, 2)
        for k in range(4): x = 26 + 262 * k; p.rr(x, 330, x + 242, 1000, 6, dark(c, .12), ol(c), 6); p.rr(x + 22, 356, x + 220, 974, 4, None, light(c, .22), 4, a=.6); p.rr(x + 30, 364, x + 212, 966, 4, grad(364, 966, dark(c, .38), dark(c, .1)), dark(c, .5), 4)
        r = R(3)
        for sd in (0, 1):
            x0 = 34 if not sd else 812; p.rr(x0, 620, x0 + 234, 1200, 4, dark(c, .45), ol(c), 7)
            for j in range(4):
                y = 754 + 146 * j; x = x0 + 10
                while x < x0 + 200: w, h = 18 + 12 * r.random(), 92 + 30 * r.random(); q = [(150, 50, 50), (60, 90, 80), (170, 130, 70), (60, 66, 110)][int(4 * r.random())]; p.rr(x, y - h, x + w, y, 2, q, INK, 3); [p.rr(x + 3, y - h + a, x + w - 3, y - h + a + 5, 0, (236, 200, 110), None) for a in (12, 24, h - 22)]; x += w + 2
                p.rr(x0, y, x0 + 234, y + 14, 0, light(c, .15), ol(c), 4)
        p.rr(0, 1180, W, 1400, 0, dark(c, .3), ol(c), 5)
    return layer(W, 1400, d)
@functools.lru_cache(4)
def house_front(day=1.0):
    """The old Berlin house above a restaurant: plaster front, stucco windows, flower boxes, ivy, balcony, 1080 x 780."""
    c = mix((96, 78, 108), (232, 204, 160), day)
    def d(p):
        p.rr(0, 0, W, 1240, 0, grad(0, 1240, light(c, .10), dark(c, .15)), None); stains(p, 0, 0, W, 780, c, 14, 4); [p.line([(0, y), (W, y)], dark(c, .18), 3, .6) for y in range(560, 780, 40)]
        for k in range(4):
            x = 66 + 256 * k
            for y in (60, 400): 
                o = ol(c); p.rr(x - 18, y - 12, x + 178, y + 250, 3, light(c, .28), o, 4); p.poly([(x - 28, y - 16), (x + 80, y - 58), (x + 188, y - 16)], light(c, .34), o, 4); g = mix((60, 54, 90), (120, 156, 176), day); p.rr(x, y, x + 160, y + 236, 2, g, o, 5)
                if (k + y) % 3 == 0: p.rr(x + 4, y + 4, x + 156, y + 232, 0, (255, 220, 140), None, a=.55)
                [p.path(spline([(x + 4 if sd < 0 else x + 156, y + 4), (x + 80 + sd * 14, y + 4), (x + 80 + sd * 56, y + 150), (x + 4 if sd < 0 else x + 156, y + 190)], True), WHITE, None, a=.45) for sd in (-1, 1)]; p.poly([(x + 10, y + 226), (x + 70, y + 6), (x + 96, y + 6), (x + 36, y + 226)], WHITE, None, a=.16); [p.line(z, (248, 244, 234), 8) for z in ([(x + 80, y), (x + 80, y + 236)], [(x, y + 80), (x + 160, y + 80)])]
                p.rr(x - 20, y + 236, x + 180, y + 262, 3, (150, 90, 70), o, 4); r = R(k * 7 + y); [p.ell(x - 10 + 180 * r.random(), y + 232 - 22 * r.random(), 12, None, [(236, 90, 110), (250, 200, 80), (110, 170, 100), (90, 150, 90), (240, 240, 240)][q % 5], ol((90, 140, 90)), 2.5) for q in range(22)]
        r = R(12); [p.ell(1000 + 120 * r.random() - .10 * y, y, 20, 14, mix((66, 120, 80), (120, 170, 100), r.random()), (40, 80, 60), 2.5) for y in range(0, 760, 9)]
    return layer(W, 1240, d)
@functools.lru_cache(2)
def factory(lit=False):
    """Mint hall: brick, tall iron windows, pipes, gauges, 1080 x 1240."""
    c = (108, 84, 104) if not lit else (74, 40, 110)
    def d(p):
        p.image(brick_plain(c), 0, 0)
        for k in range(3):
            x = 60 + 340 * k; g = spline([(x, 900), (x, 640), (x + 120, 560), (x + 240, 640), (x + 240, 900)], True); G = soft([(x, 900), (x, 610), (x + 60, 556), (x + 180, 556), (x + 240, 610), (x + 240, 900)], 40); q = NEON[k] if lit else (250, 206, 130); p.path(G, grad(556, 900, light(q, .25), dark(q, .15)), INK, 9)
            with inside(p, G): [p.line([(x + a, 540), (x + a, 900)], (52, 44, 66), 8) for a in (60, 120, 180)]; [p.line([(x, b), (x + 240, b)], (52, 44, 66), 8) for b in (640, 724, 808)]; p.poly([(x + 10, 900), (x + 110, 540), (x + 160, 540), (x + 60, 900)], WHITE, None, a=.16)
            p.rr(x - 14, 896, x + 254, 918, 3, light(c, .25), INK, 5)
        for y, q in ((470, (150, 100, 80)), (508, (120, 128, 146))): p.line([(-10, y), (W, y)], INK, 32); p.line([(-10, y), (W, y)], q, 22); p.line([(-10, y - 5), (W, y - 5)], light(q, .5), 5, .7); [p.rr(a, y - 19, a + 18, y + 19, 4, dark(q, .1), INK, 4) for a in (160, 520, 900)]
        [(p.ell(a, 1010, 42, None, (240, 238, 226), INK, 7), [p.line([(a + 28 * math.cos(z), 1010 - 28 * math.sin(z)), (a + 35 * math.cos(z), 1010 - 35 * math.sin(z))], INK, 4) for z in (0, .8, 1.57, 2.3, 3.14)], p.line([(a, 1010), (a + 24, 990)], (220, 50, 50), 5)) for a in (720, 850)]; p.rr(620, 1090, 1010, 1230, 6, (70, 80, 104), INK, 6); [p.ell(660 + 62 * k, 1130, 13, None, [(255, 90, 80), (110, 230, 150), (255, 206, 60)][k % 3], INK, 4) for k in range(6)]; [p.rr(650 + 90 * k, 1166, 716 + 90 * k, 1206, 5, (44, 46, 62), INK, 4) for k in range(4)]
    return layer(W, 1240, d)
@functools.lru_cache(4)
def brick_plain(c):
    def d(p):
        r = R(2); p.rr(0, 0, W, 1240, 0, dark(c, .5), None)
        for j in range(36):
            for i in range(-1, 12): x, y = i * 106 + (j % 2) * 53, j * 35; q = mix(dark(c, .26), light(c, .12), r.random()); p.rr(x + 2, y + 3, x + 104, y + 33, 3, q, None); p.line([(x + 7, y + 6), (x + 99, y + 6)], light(q, .2), 2.5, .5)
        stains(p, 0, 0, W, 1240, c, 20, 2)
    return layer(W, 1240, d)
def balloons(p, t, spots, y1=1500):
    for k, (x, y) in enumerate(spots): c = NEON[k % 5]; a, b = x + 9 * math.sin(t * 1.2 + k), y + 10 * math.sin(t * .9 + k * 2); p.curve([(a, b + 52), (a + 9, b + 130), (a - 5, b + 210)], None, (230, 226, 240), 3, .7); p.ell(a, b, 42, 50, c, ol(c), 5); p.ell(a - 14, b - 18, 10, 15, WHITE, None, a=.65); p.poly([(a - 8, b + 58), (a + 8, b + 58), (a, b + 46)], c, ol(c), 3)
def furnish(p, t, kind):
    """Things that make a room lived in."""
    if kind == "sofa": frame_pic(p, 60, 830, 170, 200, 1); frame_pic(p, 262, 860, 130, 160, 0); fairy(p, 640, t); plant(p, 1010, 1330, 1.25, t); p.rr(26, 1100, 40, 1330, 3, (90, 70, 80), INK, 4); p.poly([(-20, 1100), (86, 1100), (62, 1020), (4, 1020)], (255, 226, 160), INK, 5); p.glow(32, 1080, 300, (255, 214, 140), .55)
    elif kind == "bed": frame_pic(p, 120, 800, 150, 170, 3); frame_pic(p, 300, 830, 116, 130, 1); fairy(p, 700, t, sag=34); plant(p, 1016, 1300, .8, t)
    elif kind == "hall": fairy(p, 760, t); plant(p, 1016, 1440, 1.2, t); frame_pic(p, 440, 780, 200, 130, 1); balloons(p, t, ((70, 860), (980, 830)))
    elif kind == "party": fairy(p, 760, t, sag=60); balloons(p, t, ((80, 900), (1000, 880), (920, 960))); frame_pic(p, 450, 840, 180, 130, 0)
def spread(p, y, t, seed=0):
    """Glasses, candles and napkins on a table top."""
    for x in (330, 750): p.rr(x - 13, y - 66, x + 13, y, 3, (250, 240, 214), INK, 4); p.ell(x, y - 82, 7, 14 + 2 * math.sin(t * 13 + x), (255, 214, 110), None); p.glow(x, y - 80, 130, (255, 214, 120), .6)
    for x in (120, 465, 615, 965): p.line([(x, y), (x, y - 30)], (226, 236, 246), 5); p.path(soft([(x - 20, y - 82), (x + 20, y - 82), (x + 14, y - 32), (x - 14, y - 32)], 9), (230, 240, 250), (150, 160, 190), 4, a=.85); p.path(soft([(x - 17, y - 62), (x + 17, y - 62), (x + 13, y - 34), (x - 13, y - 34)], 7), (170, 40, 70), None); p.ell(x, y, 17, 5, (226, 236, 246), (150, 160, 190), 3)
