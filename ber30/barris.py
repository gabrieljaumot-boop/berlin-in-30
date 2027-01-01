"""Quarters of Berlin to stand behind the people (1 Jan 2027, drawn from photos in assets/photos), so that it is not always the same street. lloc(p, name, day, y, t) draws everything between the sky and the pavement line y.
altbau (old houses) · hochbahn (elevated U-Bahn on its green steel viaduct, a train passes) · platte (Plattenbau blocks) · allee (Karl-Marx-Allee with the towers of Frankfurter Tor) · brauerei (yellow brick of the Kulturbrauerei) · kotti (Kottbusser Tor) · oberbaum (red brick bridge with two towers).
In a story: toon "lloc": "platte". Without it the number of the reel picks one. Sheet: python -m ber30.barris out.jpg"""
import functools, math, random
import skia
from .common import W, H
from .toonkit import *
from .toonkit import WHITE, INK, dark, light, mix, ol, poly, soft, spline, inside, layer, grad, NOW
from . import kiez
R = random.Random
m = lambda c, day: mix(mix(c, (42, 34, 86), .66), c, day)
LLUM = (255, 214, 130)
def _w(day, k, c=(118, 144, 162)): return LLUM if day < .5 and (k * 7 + k // 5) % 3 else m(c, day)
def altbau(p, day, y, t, k=0): kiez.carrer(p, day, y, .50, k)
def hochbahn(p, day, y, t, k=0):
    kiez.carrer(p, day, y - 8, .44, k + 1); st = mix((54, 74, 96), (98, 136, 122), day); yd = y - 372
    from .citytoons import ubahn_side
    im = ubahn_side(3); z = .40; x = W + 200 - ((t + 1.2 + k) % 6.0) * 900; w = im.width() * z
    if -w < x < W: p.c.save(); p.c.translate(x, yd - im.height() * z + 20); p.c.scale(z, z); p.image(im, 0, 0); p.c.restore(); day < .5 and p.glow(x + w / 2, yd - 80, 420, (255, 214, 120), .25)
    [p.line([(q, yd - 46), (q, yd)], INK, 4) for q in range(-10, W + 40, 44)]; p.line([(-20, yd - 46), (W + 20, yd - 46)], INK, 6)          # railing
    p.rr(-20, yd, W + 20, yd + 78, 0, st, INK, 6); [p.line([(a, yd + 4), (a + 66, yd + 74)], dark(st, .28), 5) for a in range(-60, W + 60, 66)]; [p.line([(a + 66, yd + 4), (a, yd + 74)], dark(st, .28), 5) for a in range(-60, W + 60, 66)]; p.rr(-20, yd - 4, W + 20, yd + 12, 0, light(st, .2), INK, 4); p.rr(-20, yd + 66, W + 20, yd + 82, 0, light(st, .1), INK, 4)
    for a in (150, 930):          # riveted pillars with their curved brackets
        p.rr(a - 19, yd + 80, a + 19, y + 8, 0, st, INK, 6); p.rr(a - 7, yd + 84, a + 7, y, 0, dark(st, .22), None); [p.ell(a + q, yd + 110 + 26 * j, 3, None, light(st, .4), None) for q in (-14, 14) for j in range(10)]; p.rr(a - 34, y - 26, a + 34, y + 12, 3, light(st, .1), INK, 5)
        for sd in (-1, 1): p.path(spline([(a + sd * 19, yd + 190), (a + sd * 42, yd + 116), (a + sd * 120, yd + 84), (a + sd * 96, yd + 82), (a + sd * 19, yd + 82)], True), st, INK, 5)
    day > .5 and p.rr(-20, yd + 82, W + 20, yd + 130, 0, (20, 20, 50), None, a=.16, blur=8)
def _bloc(p, x, y, n, fl, day, k, s=1.0):
    """One Plattenbau: n bays, fl floors, joints, loggias with coloured panels, roof hut."""
    c = m([(214, 206, 192), (196, 204, 206), (222, 200, 176)][k % 3], day); A = [(226, 120, 80), (90, 160, 170), (236, 190, 90)][k % 3]; b, h = 92 * s, 74 * s; top = y - fl * h - 20 * s
    p.rr(x + 20, top - 34 * s, x + 110 * s, top, 0, dark(c, .1), INK, 4); p.rr(x, top, x + n * b, y, 0, c, INK, 6)
    for j in range(fl):
        for i in range(n):
            X, Y = x + i * b, top + 12 * s + j * h; lo = i % 3 == 1; p.rr(X, Y - 4 * s, X + b, Y + h - 4 * s, 0, None, dark(c, .28), 2.6)
            if lo: p.rr(X + 7 * s, Y + 4 * s, X + b - 7 * s, Y + h - 12 * s, 1, _w(day, i + j * 3 + k, (84, 104, 124)), INK, 3); p.rr(X + 4 * s, Y + 32 * s, X + b - 4 * s, Y + h - 8 * s, 2, m(A if (j + k) % 2 else light(A, .35), day), INK, 3.4); (i + j + k) % 4 == 0 and p.ell(X + b - 16 * s, Y + 26 * s, 12 * s, 13 * s, WHITE, INK, 3)
            else: p.rr(X + 15 * s, Y + 12 * s, X + b - 15 * s, Y + 50 * s, 1, _w(day, i * 3 + j * 5 + k), INK, 3.4); p.line([(X + b / 2, Y + 12 * s), (X + b / 2, Y + 50 * s)], INK, 2.6)
    p.rr(x - 4, top - 10 * s, x + n * b + 4, top + 6 * s, 1, light(c, .2), INK, 4)
def platte(p, day, y, t, k=0):
    from .toonparts import tv_tower, tree
    _bloc(p, 330, y - 30, 5, 5, day, k + 2, .62); _bloc(p, -60, y, 5, 8, day, k, .94); _bloc(p, 664, y, 5, 7, day, k + 1, .98); p.rr(-20, y - 26, W + 20, y + 4, 0, m((122, 150, 90), day), INK, 4)
    for x, s in ((452, .62), (600, .5)): tree(p, x, y - 6, s, m((70, 120, 72), day))
    p.rr(470, y - 150, 486, y, 2, m((120, 116, 120), day), INK, 4); p.rr(604, y - 96, 612, y, 2, m((120, 116, 120), day), INK, 3)          # carpet beating bars of every yard
def allee(p, day, y, t, k=0):
    from .viatoons import _tor
    c = m((234, 220, 194), day)
    [_tor(p, 540 + sd * 300, y, 1.0, day, sd) for sd in (-1, 1)]; kiez.tv_far(p, 540, y, .62, day < .5)
    p.rr(-20, y - 34, W + 20, y + 4, 0, m((112, 146, 88), day), INK, 4); [(p.rr(x - 4, y - 90, x + 4, y - 20, 1, m((110, 80, 66), day), INK, 3), p.ell(x, y - 112, 40, 46, m((104, 156, 92), day), INK, 4)) for x in (92, 214, 862, 984)]
def _maons(p, d, x0, y0, x1, y1, c):
    with inside(p, d): [p.line([(x0, y), (x1, y)], dark(c, .14), 2, .7) for y in range(int(y0), int(y1), 13)]; [p.line([(x + 9 * (j % 2), y), (x + 9 * (j % 2), y + 13)], dark(c, .14), 2, .45) for j, y in enumerate(range(int(y0), int(y1), 13)) for x in range(int(x0), int(x1), 36)]
def brauerei(p, day, y, t, k=0):
    c = m((222, 180, 98), day); c2 = m((206, 160, 84), day); tr = light(c, .25)
    def arc(x, yy, w, h, kk): p.path(spline([(x - w, yy + h), (x - w, yy), (x - w * .7, yy - w * .75), (x, yy - w), (x + w * .7, yy - w * .75), (x + w, yy), (x + w, yy + h)], False), tr, INK, 4); q = skia.Path(); q.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - w + 9, yy - w + 9, x + w - 9, yy + h), w - 9, w - 9)); p.path(q, _w(day, kk, (96, 116, 132)), INK, 4); p.line([(x, yy - w + 9), (x, yy + h)], INK, 3); [p.line([(x - w + 9, yy + a), (x + w - 9, yy + a)], INK, 3) for a in (0, h * .5)]
    ch = poly([(604, y), (612, y - 600), (656, y - 600), (664, y)]); p.path(ch, c2, INK, 5); _maons(p, ch, 600, y - 600, 670, y, c2); p.rr(604, y - 622, 664, y - 598, 2, tr, INK, 4)          # chimney
    L = poly([(-20, y), (-20, y - 510), (150, y - 600), (430, y - 430), (430, y)]); p.path(L, c2, INK, 6); _maons(p, L, -20, y - 600, 430, y, c2); p.line([(-20, y - 510), (150, y - 600), (430, y - 430)], tr, 12)
    [p.rr(20 + 74 * i, y - 420 + 104 * j, 62 + 74 * i, y - 356 + 104 * j, 1, _w(day, i + 4 * j + k, (96, 116, 132)), INK, 4) for i in range(5) for j in range(2)]; p.text(210, y - 236, "FLASCHENBIER", 46, m((70, 50, 40), day), max_w=360); p.rr(-20, y - 190, 436, y - 174, 0, m((90, 90, 96), day), INK, 4); [arc(70 + 130 * i, y - 96, 44, 100, i + k) for i in range(3)]
    M = poly([(430, y), (430, y - 300), (700, y - 300), (700, y)]); p.path(M, c, INK, 5); _maons(p, M, 430, y - 300, 700, y, c); p.rr(426, y - 314, 704, y - 296, 1, tr, INK, 4); arc(565, y - 110, 72, 114, 4); [p.rr(470 + 76 * i, y - 262, 516 + 76 * i, y - 212, 1, _w(day, i * 2 + k, (96, 116, 132)), INK, 3.6) for i in range(3)]
    T = poly([(700, y), (700, y - 560), (760, y - 590), (900, y - 640), (1040, y - 590), (1100, y - 560), (1100, y)]); p.path(T, c, INK, 6); _maons(p, T, 700, y - 640, 1100, y, c); p.line([(700, y - 560), (760, y - 590), (900, y - 640), (1040, y - 590), (1100, y - 560)], tr, 13)
    [arc(x, y - 380, 50, 150, i * 3 + k) for i, x in enumerate((786, 1016))]; p.ell(900, y - 520, 46, None, (250, 246, 232), INK, 6); [p.line([(900, y - 520), (900 + q * math.sin(a), y - 520 - q * math.cos(a))], INK, 5) for q, a in ((32, t * .1 + 1), (22, 5.2))]; p.rr(864, y - 430, 936, y - 240, 2, _w(day, 7 + k, (96, 116, 132)), INK, 4); p.line([(900, y - 430), (900, y - 240)], INK, 3); [arc(790 + 110 * i, y - 96, 42, 100, i * 2 + k) for i in range(3)]
    if day < .5: p.glow(150, y - 330, 300, (255, 70, 60), .42); p.glow(900, y - 380, 300, (255, 210, 120), .35)
def kotti(p, day, y, t, k=0):
    from .llocstoons import _cases
    p.c.save(); p.c.clipRect(skia.Rect.MakeLTRB(0, -50, W, y + 4)); p.c.translate(0, y - 1180); _cases(p, day, t, cel=False); p.c.restore()
def oberbaum(p, day, y, t, k=0):
    c = m((206, 92, 66), day); d_ = dark(c, .22); g = mix((34, 30, 66), (176, 208, 224), day)
    kiez.tv_far(p, 540, y - 120, .55, day < .5); p.rr(-20, y - 250, W + 20, y, 0, c, INK, 6)
    from .citytoons import ubahn_side
    im = ubahn_side(3); z = .30; x = W + 100 - ((t + .6 + k) % 7.0) * 620; p.c.save(); p.c.translate(x, y - 250 - im.height() * z + 14); p.c.scale(z, z); p.image(im, 0, 0); p.c.restore()
    p.rr(-20, y - 262, W + 20, y - 236, 0, light(c, .12), INK, 4); [p.rr(a, y - 286, a + 24, y - 258, 0, c, INK, 4) for a in range(-10, W, 46)]; [p.line([(a, y - 226), (a + 18, y - 208), (a + 36, y - 226)], light(c, .35), 4, .8) for a in range(-20, W, 36)]
    for i in range(8):          # the arcade you walk through
        x = 68 + 135 * i; A = spline([(x - 46, y + 4), (x - 46, y - 120), (x - 32, y - 164), (x, y - 182), (x + 32, y - 164), (x + 46, y - 120), (x + 46, y + 4)], False); p.path(A, light(c, .18), INK, 5); B = spline([(x - 34, y + 4), (x - 34, y - 116), (x - 24, y - 150), (x, y - 164), (x + 24, y - 150), (x + 34, y - 116), (x + 34, y + 4)], False); p.path(B, g, INK, 4); p.line([(x - 34, y - 44), (x + 34, y - 44)], INK, 5); [p.line([(x + a, y - 44), (x + a, y)], INK, 3) for a in (-20, -7, 7, 20)]; day < .5 and p.glow(x, y - 120, 70, (255, 200, 110), .5)
    for x in (300, 780):          # the two towers
        p.rr(x - 84, y - 470, x + 84, y - 250, 0, c, INK, 6); p.poly([(x - 84, y - 470), (x + 84, y - 470), (x + 104, y - 500), (x - 104, y - 500)], d_, INK, 5); p.rr(x - 104, y - 566, x + 104, y - 500, 0, c, INK, 6); [p.ell(x + a, y - 533, 13, None, d_, INK, 4) for a in (-76, -38, 0, 38, 76)]; p.rr(x - 72, y - 720, x + 72, y - 566, 0, c, INK, 6); [p.line([(x - 72, y - 700 + 22 * j), (x + 72, y - 686 + 22 * j)], d_, 3, .7) for j in range(6)]; [p.rr(x - 80 + 34 * i, y - 746, x - 58 + 34 * i, y - 716, 0, c, INK, 4) for i in range(5)]
        p.poly([(x - 62, y - 744), (x, y - 900), (x + 62, y - 744)], light(c, .1), INK, 6); p.line([(x, y - 900), (x, y - 940)], INK, 5); p.ell(x, y - 942, 7, None, (90, 160, 140), INK, 3); [p.rr(x + a - 11, y - 440, x + a + 11, y - 380, 10, _w(day, a + x, (70, 60, 80)), INK, 4) for a in (-46, 0, 46)]; p.rr(x - 13, y - 660, x + 13, y - 610, 12, _w(day, x // 50, (70, 60, 80)), INK, 4)
NOMS = dict(altbau=altbau, hochbahn=hochbahn, platte=platte, allee=allee, brauerei=brauerei, kotti=kotti, oberbaum=oberbaum)
CICLE = ("altbau", "hochbahn", "platte", "brauerei", "altbau", "oberbaum", "allee", "kotti")
def tria(k=0): return NOW["lloc"] if NOW.get("lloc") in NOMS else CICLE[(int(NOW.get("seed") or 0) + k) % len(CICLE)]
def lloc(p, name, day, y, t=0.0, k=0): NOMS[name](p, day, y, t, k)
if __name__ == "__main__":
    import sys
    from PIL import Image
    from . import cartoon
    L = [(n, q) for q in (False, True) for n in NOMS]; S = Image.new("RGB", (7 * 286, 2 * 508))
    for i, (n, q) in enumerate(L): S.paste(cartoon.frame(dict(set="conversa", lloc=n, nit=q, shade=0), 1.2, 4).resize((286, 508)), (286 * (i % 7), 508 * (i // 7)))
    S.save(sys.argv[1])
