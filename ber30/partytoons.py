"""Party scenes that do NOT look like each other (31 Dec 2026, Gabriel: "no sempre pillar coses tan semblants quan parles de festa").
Every set has its own camera, its own colour and its own joke, so two party reels in a row never share a picture:
cabina = behind the DJ, orange · boira = silhouettes in red fog · cua = the queue seen from the roof, blue snow · lavabo = the toilets, acid green · guarda = the cloakroom, warm amber · matinada = friends by the river at sunrise, pink.
Invented places and people: never present one as a named club."""
import functools, math, random
import skia
from .common import W, H, clamp, ease_out, ease_back, prog
from .toonkit import *
from .toonparts import *
from . import decor

R = random.Random
def _beat(t, k=0.0): return abs(math.sin(t * 6.6 + k))

# ------------------------------------------------------------------ people from other angles
def esquena(p, x, y, s=1.0, t=0.0, top=(52, 46, 70), hair=(66, 44, 44), skin=(242, 192, 152), style="bun", rim=(255, 190, 120), phones=False, lean=0.0, arms=None, mark=0):
    """Someone seen from BEHIND, waist up; (x, y) = bottom of the back. arms: [(hand x, hand y) left, right] relative to the person, or None."""
    o, h, so = ol(top), ol(hair), ol(skin)
    with p.at(x, y, s, rot=lean):
        if arms:
            for sd, a in zip((-1, 1), arms):
                p.limb([(sd * 78, -196), ((sd * 104 + a[0]) / 2 + sd * 26, (a[1] - 196) / 2 + 22), a], top, 44, o, 5); p.limb([(sd * 84, -206), ((sd * 104 + a[0]) / 2 + sd * 26, (a[1] - 196) / 2 + 6), (a[0], a[1] - 12)], mix(top, rim, .55), 5, None)
                p.ell(a[0], a[1], 25, 23, skin, so, 5); [p.line([(a[0] + q, a[1] - 18), (a[0] + q * 1.3, a[1] - 30)], skin, 11) for q in (-13, 0, 13)]
        p.rr(-26, -270, 26, -205, 12, dark(skin, .2), so, 5)
        B = spline([(-104, 10), (-108, -120), (-96, -206), (-40, -236), (40, -236), (96, -206), (108, -120), (104, 10)], True); p.path(B, top, None)
        with inside(p, B):
            p.ell(0, -60, 60, 150, dark(top, .5), None, a=.45, blur=16); p.curve([(-100, -196), (-40, -226), (40, -226), (100, -196)], None, rim, 9, .75, blur=2); p.curve([(-104, 0), (-106, -120), (-94, -200)], None, rim, 7, .6); p.curve([(104, 0), (106, -120), (94, -200)], None, rim, 7, .6)
            for q in ([(-60, -170), (-40, -110), (-52, -40)], [(62, -160), (44, -100), (56, -30)], [(-14, -200), (0, -186), (14, -200)]): p.curve(q, None, dark(top, .45), 5, .7)
            if mark == 1: p.star(0, -112, 38, rim); p.star(0, -112, 20, top)
            if mark == 2: [p.line([(-120, -170 + 34 * k), (120, -170 + 34 * k)], light(top, .55), 13) for k in range(5)]
        p.path(B, None, o, 6)
        for sd in (-1, 1): p.ell(sd * 66, -312, 12, 16, skin, so, 4)
        d = spline([(-66, -300), (-62, -360), (0, -392), (62, -360), (66, -300), (44, -256), (0, -244), (-44, -256)], True)
        if style == "long": d = spline([(-66, -310), (-60, -364), (0, -392), (60, -364), (66, -310), (74, -220), (56, -168), (0, -158), (-56, -168), (-74, -220)], True)
        if style == "bald": d = spline([(-62, -306), (-56, -362), (0, -384), (56, -362), (62, -306), (42, -262), (0, -252), (-42, -262)], True); hair, h = skin, so
        p.path(d, hair, None)
        with inside(p, d):
            if style == "bald": [p.curve([(-36, -262 - 9 * k), (0, -256 - 9 * k), (36, -262 - 9 * k)], None, dark(skin, .3), 3.5, .7) for k in range(2)]
            else: [p.curve([(q * 4, -388), (q * 16, -330), (q * 17, -160)], None, dark(hair, .35) if q % 2 else light(hair, .2), 4, .7) for q in range(-4, 5)]
            p.curve([(-58, -330), (-40, -366), (0, -384), (40, -366), (58, -330)], None, rim, 9, .8, blur=2)
        p.path(d, None, h, 6)
        if style == "bun": p.ell(0, -398, 34, 30, hair, h, 6); p.curve([(-20, -404), (0, -418), (20, -404)], None, rim, 5, .8); p.curve([(-22, -376), (0, -370), (22, -376)], None, RED, 9)
        if style == "beanie": g = (208, 92, 96); d = spline([(-68, -314), (-62, -366), (0, -402), (62, -366), (68, -314)], True); p.path(d, g, ol(g), 6); p.rr(-72, -336, 72, -300, 13, dark(g, .15), ol(g), 6); [p.line([(-58 + 13 * k, -330), (-58 + 13 * k, -306)], ol(g), 3, .5) for k in range(10)]
        if phones:
            q = (40, 36, 52); p.curve([(-74, -312), (-64, -384), (0, -414), (64, -384), (74, -312)], None, INK, 25); p.curve([(-74, -312), (-64, -384), (0, -414), (64, -384), (74, -312)], None, light(q, .12), 14); [p.rr(sd * 76 - 21, -350, sd * 76 + 21, -272, 17, q, INK, 6) for sd in (-1, 1)]; [p.rr(sd * 82 - 6, -334, sd * 82 + 6, -288, 5, rim, None) for sd in (-1, 1)]

COATS = [(44, 42, 58), (62, 54, 72), (36, 40, 62), (212, 78, 74), (58, 58, 66), (236, 180, 74), (48, 44, 58), (70, 128, 134), (40, 38, 52), (150, 104, 168)]
def dalt(p, x, y, s, k, t, ang=0.0, walk=0.0):
    """Someone seen from ABOVE: shoulders, head, hat, long lamp shadow. ang = direction they look at, degrees (0 = right)."""
    c = COATS[k % 10]; hr = HAIRS[(k * 5) % 6]; o = ol(c); w = math.sin(t * 7 + k) * 13 * walk; sh = 3 * math.sin(t * 9 + k * 2)
    p.path(spline([(x - 24 * s, y + 8 * s), (x + 24 * s, y - 14 * s), (x + 150 * s, y + 92 * s), (x + 122 * s, y + 130 * s)], True), (24, 30, 74), None, a=.38, blur=6)
    with p.at(x + sh * .3, y, s, rot=ang):
        for sd in (-1, 1): p.ell(8 + sd * w, sd * 17, 23, 11, (40, 34, 50), INK, 4)
        p.limb([(0, -42), (22 + w * .4, -34), (30, -14)], c, 22, o, 4); p.limb([(0, 42), (22 - w * .4, 34), (30, 14)], c, 22, o, 4)
        p.ell(0, 0, 31, 55, c, o, 5); p.ell(-10, -14, 11, 26, light(c, .3), None, a=.5, blur=5); p.line([(-22, 0), (26, 0)], dark(c, .4), 4, .6)
        if k % 5 == 1: p.rr(-52, -26, -12, 26, 12, light(c, .25), o, 5); p.rr(-46, -14, -26, 14, 6, dark(c, .1), o, 3)
        if k % 3 == 0:
            g = [(208, 92, 96), (92, 150, 170), (240, 190, 90)][k % 4 % 3]; p.ell(2, 0, 29, None, g, ol(g), 5); [p.curve([(-20, q), (2, q * .4), (24, q)], None, dark(g, .25), 3.5, .8) for q in (-16, 0, 16)]; p.ell(2, 0, 7, None, light(g, .2), ol(g), 3)
        else:
            p.ell(30, 0, 7, 6, SKINS[k % 6], ol(SKINS[k % 6]), 3); p.ell(2, 0, 28, None, hr, ol(hr), 5); [p.curve([(-4, 0), (6 * math.cos(q), 12 * math.sin(q)), (22 * math.cos(q), 22 * math.sin(q))], None, light(hr, .25), 3, .7) for q in (0, 1, 2.1, 3.1, 4.2, 5.2)]
            if k % 4 == 2: p.ell(-24, 0, 15, None, hr, ol(hr), 4)
        if k % 4 == 1: p.rr(44, -12, 62, 14, 4, (30, 28, 44), INK, 3); p.rr(47, -9, 59, 11, 2, (170, 226, 255), None); p.glow(52, 0, 70, (150, 210, 255), .5)
    z = (t * .45 + k * .37) % 1; a = math.radians(ang); p.ell(x + (44 + 46 * z) * s * math.cos(a), y + (44 + 46 * z) * s * math.sin(a) - 16 * z, (10 + 20 * z) * s, None, WHITE, None, a=.42 * (1 - z), blur=7)

# ------------------------------------------------------------------ sets
def cabina(p, lt, dur, v, t, first):
    """Behind the DJ: big back in front, the whole crowd faces us. Orange. name: sign on the far wall · mans: second everybody's hands go up (default: always up)."""
    b = _beat(t); up = clamp((lt - v["mans"]) / .25) if v.get("mans") is not None else 1.0; A, B = (255, 150, 60), (255, 84, 60)
    p.rr(0, 0, W, H, 0, grad(0, 1250, (46, 14, 30), (190, 62, 36)), None); p.glow(540, 860, 900, A, .55 + .15 * b)
    for k in range(9): x = 60 + 120 * k; p.poly([(x - 26, 0), (x + 26, 0), (540 + (x - 540) * .36 + 9, 800), (540 + (x - 540) * .36 - 9, 800)], (66, 20, 32), None, a=.6)          # ceiling beams run to the far wall
    for j in range(5): y = 90 + 700 * (j / 5) ** .72; p.rr(0, y, W, y + 26 - 4 * j, 0, (40, 12, 26), None, a=.75); [p.ell(540 + (i - 3) * (205 - 30 * j), y + 40 - 5 * j, 13 - 1.6 * j, None, (255, 236, 190), None, a=.55 + .45 * (math.sin(t * 6.6 + i + j) > 0)) for i in range(7)]
    for k in range(10): a = math.radians(90 + (k - 4.5) * 13 + 7 * math.sin(t * 1.3 + k)); p.c.drawPath(poly([(540, 760), (540 + 1700 * math.cos(a - .035), 760 - 1700 * math.sin(a - .035)), (540 + 1700 * math.cos(a + .035), 760 - 1700 * math.sin(a + .035))]), p.paint(skia.GradientShader.MakeRadial((540, 760), 1100, [rgba((255, 214, 140), .8), rgba(A, 0)]), .30 + .2 * b * (k % 2), blur=5, mode="Screen"))
    if v.get("name"): neon(p, 540, 830, v["name"], B, 62, t, 380)
    r = R(9)
    for row in range(6):                                                                                                   # the crowd: far rows are dots, near rows have faces
        y, s, n = 900 + 52 * row + 5 * row * row, .22 + .085 * row, 15 - 2 * row; c = mix((226, 96, 48), (74, 24, 40), row / 5)
        for i in range(n + 1):
            x = (i + .5 * (row % 2)) * W / n + 14 * r.random() - 6; q = r.random(); j = 60 * s * _beat(t, q * 1.2)
            if row < 4:
                p.ell(x, y - j, 58 * s, 66 * s, c, None); p.rr(x - 84 * s, y + 52 * s - j, x + 84 * s, y + 260, 40 * s, c, None)
                if q < .75 * up + .15: sd = 1 if q < .4 else -1; p.limb([(x + sd * 66 * s, y + 90 * s - j), (x + sd * 110 * s, y - 10 * s - j), (x + sd * 84 * s, y - 130 * s * (.4 + .6 * up) - j)], c, 34 * s, None)
                p.curve([(x - 52 * s, y - 30 * s - j), (x - 28 * s, y - 56 * s - j), (x, y - 65 * s - j), (x + 28 * s, y - 56 * s - j), (x + 52 * s, y - 30 * s - j)], None, (255, 206, 130), 9 * s, .7)
            else: a = 62 * up - 50 * (1 - up); person(p, x, y + 330 * s - j, s * 1.12, seed=i * 3 + row, t=t + q, dance=1, light=((120, 30, 40), (255, 190, 110), -1 if x < 540 else 1, .14, .34), **raver(i * 5 + row * 3 + SHIFT[0]), arms=(a if q < .7 else -20, a if q > .25 else 10), face="open", eyes_="happy" if i % 2 else "open", talk=b)
    p.rr(-20, 1210, W + 20, 1250, 0, (255, 160, 90), None, a=.25, blur=14)
    p.poly([(-20, 1262), (W + 20, 1262), (W + 20, H + 20), (-20, H + 20)], grad(1262, 1700, (62, 42, 56), (26, 16, 30)), INK, 7); p.line([(0, 1268), (W, 1268)], (255, 178, 110), 5, .8)                       # the desk
    for sd, x in ((-1, 215), (1, 865)):                                                                                    # turntables
        p.poly([(x - 176, 1284), (x + 176, 1284), (x + 204, 1476), (x - 204, 1476)], (92, 84, 104), INK, 7); p.poly([(x - 168, 1290), (x + 168, 1290), (x + 170, 1304), (x - 170, 1304)], (150, 142, 160), None, a=.7)
        p.ell(x - 26, 1378, 138, 74, (24, 20, 30), INK, 6); [p.ell(x - 26, 1378, 124 - 17 * k, 66 - 9 * k, None, (74, 66, 86), 2.5, a=.9) for k in range(4)]; an = t * 3.4
        for q in (0, math.pi): p.poly([(x - 26, 1378), (x - 26 + 132 * math.cos(an + q), 1378 + 70 * math.sin(an + q)), (x - 26 + 132 * math.cos(an + q + .22), 1378 + 70 * math.sin(an + q + .22))], (255, 200, 150), None, a=.35)
        p.ell(x - 26, 1378, 48, 26, (255, 120, 70) if sd < 0 else (90, 200, 220), INK, 5); p.ell(x - 26 + 26 * math.cos(an), 1378 + 14 * math.sin(an), 7, 5, WHITE, None); p.ell(x - 26, 1378, 6, 4, INK, None)
        p.limb([(x + 150, 1316), (x + 156, 1390), (x + 84, 1412)], (222, 218, 230), 9, INK, 4); p.ell(x + 150, 1316, 19, 13, (190, 184, 200), INK, 5); p.rr(x + 62, 1402, x + 92, 1422, 4, (60, 54, 72), INK, 4)
    for sd in (-1, 1):
        x = 540 + sd * 400; p.rr(x - 190, 1530, x + 190, H + 30, 14, (44, 32, 48), INK, 7); p.rr(x - 190, 1530, x + 190, 1556, 6, (150, 140, 160), INK, 5); decor.stickers(p, x - 150, 1590, x + 150, 1880, 16, 5 + sd, (44, 32, 48)); p.curve([(x - sd * 130, 1476), (x - sd * 220, 1560), (x - sd * 230, 1700), (x - sd * 200, H)], None, (14, 10, 18), 10)
    p.poly([(436, 1284), (644, 1284), (658, 1476), (422, 1476)], (44, 38, 54), INK, 7); r = R(3)                             # mixer
    for i in range(4):
        x = 468 + 48 * i; [p.ell(x, 1312 + 34 * j, 12, 10, (208, 200, 214), INK, 4) for j in range(2)]; [p.line([(x, 1312 + 34 * j), (x + 9 * math.cos(r.random() * 6), 1312 + 34 * j - 7)], INK, 3.5) for j in range(2)]
        n = int(1 + 5 * abs(math.sin(t * (6 + i) + i))); [p.rr(x + 14, 1378 - 11 * z, x + 24, 1386 - 11 * z, 2, (110, 230, 130) if z < 3 else (255, 200, 70) if z < 4 else (255, 80, 70), None) for z in range(n)]
        z = 1440 + 20 * math.sin(t * 1.5 + i * 2); p.line([(x, 1404), (x, 1466)], (16, 12, 20), 7); p.rr(x - 13, z - 7, x + 13, z + 7, 3, (240, 236, 244), INK, 4)
    hx = 14 * math.sin(t * 6.6); esquena(p, 540, 1950, 1.62, t, top=(54, 40, 58), hair=(74, 44, 48), rim=(255, 176, 96), phones=True, style=v.get("dj", "bun"), lean=1.6 * math.sin(t * 3.3), arms=[(-190 + hx * .4, -318), (168, -300 + 8 * math.sin(t * 5))], mark=1)
    for k in range(18): z = (t * (.10 + .05 * (k % 4)) + k * .137) % 1; p.ell((k * 173) % W + 30 * math.sin(t + k), 1250 - 1000 * z, 3 + k % 3, None, (255, 214, 150), None, a=.7 * math.sin(math.pi * z))

@functools.lru_cache(1)
def _bunker():
    """Concrete hall with columns, all in red."""
    def d(p):
        r = R(12); p.rr(0, 0, W, 1300, 0, grad(0, 1300, (22, 4, 14), (150, 22, 30)), None); p.ell(540, 1010, 420, 520, (255, 92, 60), None, a=.75, blur=110); p.ell(540, 1060, 190, 330, (255, 206, 160), None, a=.8, blur=80)
        for j, (dx, w, h) in enumerate(((190, 34, 880), (300, 62, 640), (470, 128, 300))):
            q = mix((150, 28, 32), (20, 5, 14), .35 + .3 * j)
            for sd in (-1, 1):
                x = 540 + sd * dx; p.rr(x - w / 2, 0, x + w / 2, 1330, 0, q, None); e = x - sd * w / 2; p.line([(e, 0), (e, 1330)], (255, 110, 74), 5 + j, .55); [p.line([(x - w / 2, y), (x + w / 2, y)], dark(q, .5), 3, .7) for y in range(120 + 40 * j, 1300, 170)]
                for _ in range(7): a, b = x + w * (r.random() - .5), 1280 * r.random(); p.rr(a - 5, b, a + 6, b + 150, 5, (10, 2, 8), None, a=.3, blur=7)
            y = 60 + 150 * (2 - j); p.rr(540 - dx, y, 540 + dx, y + 26 + 12 * j, 0, q, None); p.line([(540 - dx, y + 26 + 12 * j), (540 + dx, y + 26 + 12 * j)], (255, 110, 74), 4, .45)
        for x, w in ((360, 20), (392, 14), (720, 18)): p.line([(x, 0), (x, 330)], (16, 4, 12), w)
    return layer(W, 1340, d)
def _sil(p, x, y, s, k, t, c, rim, up=True):
    """A dancing silhouette with a thin line of light; k picks hair, pose and what they carry."""
    j = 26 * s * _beat(t, k * .7); y -= j; ln = 5 * math.sin(t * 3.3 + k)
    with p.at(x, y, s, rot=ln):
        for sd in (-1, 1): p.limb([(sd * 24, -130), (sd * (34 + 8 * (k % 3)), -70), (sd * 30, 0 + j / s * .6)], c, 38, None); p.rr(sd * 30 - 22, -8 + j / s * .6, sd * 30 + 28, 14 + j / s * .6, 8, c, None)
        p.path(spline([(-50, -246), (0, -258), (50, -246), (56, -180), (48, -108), (-48, -108), (-56, -180)], True), c, None); p.limb([(0, -270), (0, -230)], c, 30, None); p.ell(0, -316, 55, 60, c, None); q = k % 6
        if q == 0: p.ell(6, -392, 26, None, c, None)
        elif q == 1: p.path(spline([(-58, -330), (0, -384), (58, -330), (76, -240), (50, -206), (-50, -206), (-76, -240)], True), c, None)
        elif q == 2: [p.ell(54 * math.cos(math.radians(180 + 20 * z)), -330 + 50 * math.sin(math.radians(180 + 20 * z)), 25, None, c, None) for z in range(10)]
        elif q == 3: [p.poly([(a - 13, -368), (a * 1.6, -442 + abs(a)), (a + 13, -368)], c, None) for a in (-32, -11, 11, 32)]
        elif q == 4: p.curve([(-62, -312), (-56, -376), (0, -398), (56, -376), (62, -312)], None, c, 20); [p.rr(sd * 62 - 16, -342, sd * 62 + 16, -286, 12, c, None) for sd in (-1, 1)]
        P = [((-78, -300), (-52, -400)), ((-112, -200), (-70, -140)), ((-104, -270), (-150, -350)), ((-96, -170), (-60, -120))][k % 4 if up else 3]; Q = [((104, -262), (128, -372)), ((84, -310), (40, -410)), ((108, -190), (74, -130)), ((100, -300), (84, -420))][(k * 3 + 1) % 4]
        for sd, (e, h) in ((-1, P), (1, Q)): p.limb([(sd * 46, -230), e, h], c, 27, None); p.ell(h[0], h[1], 17, None, c, None); p.curve([(sd * 48, -240), (e[0], e[1] - 13), (h[0] - 11 * sd, h[1])], None, rim, 5, .85)
        p.curve([(-46, -348), (-26, -368), (0, -376), (26, -368), (46, -348)], None, rim, 6, .9); p.curve([(-54, -330), (-55, -304), (-46, -284)], None, rim, 5, .7); p.curve([(54, -330), (55, -304), (46, -284)], None, rim, 5, .7)
def boira(p, lt, dur, v, t, first):
    """Red fog: a concrete hall with only silhouettes and one white strobe, plus one person lost in the music. ull: second they open their eyes · hora: digits on the wall."""
    b = _beat(t); p.rr(0, 0, W, H, 0, (22, 4, 14), None); p.image(_bunker(), 0, 0); st = max(0, 1 - ((t * 2.1) % 1) * 6)
    for k in range(3):                                                                                                      # moving light bars
        x = 540 + (k - 1) * 210; y = 300 + 60 * k + 40 * math.sin(t * 1.1 + k * 2); [p.line([(x + q, 0), (x + q, y)], (12, 2, 8), 4) for q in (-70, 70)]
        with p.at(x, y, rot=9 * math.sin(t * 1.4 + k)): p.rr(-104, -12, 104, 12, 8, (255, 232, 214), (90, 10, 20), 5); p.glow(0, 0, 230, (255, 120, 90), .7); p.c.drawPath(poly([(-96, 8), (96, 8), (230, 900), (-230, 900)]), p.paint(grad(0, 800, (255, 130, 96, 120), (255, 60, 50, 0)), .55 + .3 * b, blur=20, mode="Screen"))
    if v.get("hora"): digits(p, 540, 940, v["hora"], .8, (255, 214, 190))
    p.rr(0, 1230, W, H, 0, grad(1230, H, (150, 26, 30), (20, 4, 14)), None); p.ell(540, 1270, 430, 60, (255, 150, 110), None, a=.55, blur=36); r = R(7)
    for row, (y, s, n) in enumerate(((1236, .42, 9), (1310, .62, 7), (1420, .88, 5))):
        c = mix((112, 18, 28), (20, 5, 14), row / 2)
        for i in range(n):
            x = (i + .5) * W / n + 26 * (r.random() - .5)
            if row == 2 and abs(x - 540) < 130: continue
            _sil(p, x, y, s, i * 5 + row * 2, t, c, (255, 128, 90) if row else (255, 176, 130))
        z = (t * 30 * (row + 1)) % 500; [p.ell(-150 + 330 * k + z * .6, y + 6 - 60 * s, 270, 62 + 26 * row, (255, 96, 74), None, a=.26 - .05 * row, blur=36) for k in range(5)]
    op = v.get("ull") is not None and lt > v["ull"]; j = 20 * b; p.c.drawPath(poly([(500, 0), (580, 0), (730, 1440), (350, 1440)]), p.paint(grad(0, 1440, (255, 236, 220, 30), (255, 236, 220, 130)), .8, blur=18, mode="Screen")); p.ell(540, 1432, 190, 30, (255, 230, 210), None, a=.5, blur=16)
    shadow(p, 540, 1436, 84); person(p, 540, 1436 - j, 1.08, seed=3, t=t, arms=(58, 74), face="open" if op else "smile", eyes_="shock" if op else "closed", dance=.75, light=((90, 6, 20), (255, 236, 214), -1, .12, .3), **dict(raver([3, 1, 6, 4, 8, 9][(v.get("qui", 0) + SHIFT[0]) % 6])))
    if st > 0: p.rr(0, 0, W, H, 0, (255, 226, 210), None, a=.13 * st)
    decor.heads(p, t, 1700)

def _path(u):
    """The queue line, seen from the roof: u 0 = the door, 1 = off the picture."""
    P = [(330, 640), (420, 800), (700, 880), (890, 980), (760, 1110), (420, 1150), (190, 1260), (330, 1390), (700, 1420), (930, 1530), (700, 1680), (300, 1760), (60, 1930)]
    z = clamp(u) * (len(P) - 1.001); i = int(z); f = z - i; g = lambda k: P[max(0, min(len(P) - 1, k))]; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
    return tuple(.5 * (2 * b[q] + (c[q] - a[q]) * f + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * f * f + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * f ** 3) for q in (0, 1))
def _seed_pts(x, z): return [(56 * z * math.cos(k * 1.047 + x), 56 * z * math.sin(k * 1.047 + x), (36 + 7 * (k % 3)) * z) for k in range(6)] + [(0, 0, 44 * z)]
@functools.lru_cache(1)
def _pati():
    """A snowy yard from above: roof edge, trodden path, bikes, van, footprints."""
    def d(p):
        r = R(21); p.rr(0, 0, W, H, 0, grad(0, H, (126, 146, 206), (176, 194, 234)), None)
        for _ in range(240): x, y = W * r.random(), 560 + 1360 * r.random(); p.ell(x, y, 20 + 60 * r.random(), 8 + 16 * r.random(), WHITE if r.random() < .5 else (120, 138, 204), None, a=.14, blur=8)
        L = [_path(k / 80) for k in range(81)]; p.c.drawPath(spline(L), p.paint((112, 126, 186), .8, w=128, blur=14)); p.c.drawPath(spline(L), p.paint((134, 146, 196), .9, w=86, blur=7))
        for k in range(260): u = r.random(); x, y = _path(u); p.ell(x + 60 * (r.random() - .5), y + 60 * (r.random() - .5), 8, 5, (90, 100, 160), None, a=.45)
        for x0, y0, dx, dy, n in ((1080, 760, -26, 22, 11), (60, 1000, 20, 27, 9), (1060, 1240, -20, 30, 7)): [p.ell(x0 + dx * k + (8 if k % 2 else -8), y0 + dy * k, 8, 11, (104, 118, 184), None, a=.8) for k in range(n)]
        # the building: flat roof with snow, pipes, skylight, wall below
        p.rr(-20, 0, W + 20, 470, 0, (150, 166, 214), None); p.rr(-20, 0, W + 20, 440, 0, grad(0, 440, (96, 112, 176), (206, 218, 246)), None); p.rr(-20, 440, W + 20, 476, 0, (240, 246, 255), INK, 6); p.rr(-20, 476, W + 20, 600, 0, grad(476, 600, (70, 62, 100), (48, 42, 78)), INK, 6)
        for j in range(5): [p.rr(i * 74 - (37 if j % 2 else 0) + 3, 482 + 23 * j, i * 74 - (37 if j % 2 else 0) + 70, 502 + 23 * j, 3, mix((86, 72, 112), (120, 78, 96), r.random()), None, a=.7) for i in range(16)]
        for x in (600, 730, 860, 990): p.rr(x, 498, x + 74, 566, 3, (44, 40, 76), INK, 5); p.line([(x + 37, 498), (x + 37, 566)], INK, 4); p.rr(x - 5, 562, x + 79, 574, 3, WHITE, INK, 3)
        for x, y in ((180, 130), (800, 180)): p.ell(x + 30, y + 30, 62, 50, (60, 74, 140), None, a=.4, blur=10); p.rr(x - 50, y - 44, x + 50, y + 44, 10, (150, 158, 190), INK, 6); p.rr(x - 50, y - 44, x + 50, y - 22, 9, WHITE, INK, 4); [p.line([(x - 34, y - 6 + 14 * k), (x + 34, y - 6 + 14 * k)], INK, 5) for k in range(3)]
        p.rr(470, 90, 640, 210, 8, (74, 84, 140), INK, 6); [p.line([(470 + 57 * k, 90), (470 + 57 * k, 210)], INK, 5) for k in (1, 2)]
        for k in range(5):                                                                                                 # bikes against the wall
            x = 640 + 74 * k; c = [(214, 80, 80), (80, 150, 190), (240, 190, 80), (110, 170, 120), (170, 120, 190)][k]
            with p.at(x, 690, rot=-14): [p.ell(0, q, 9, 34, None, INK, 6) for q in (-38, 40)]; p.line([(0, -38), (0, 40)], c, 9); p.line([(-22, -26), (22, -26)], INK, 7); p.rr(-7, 14, 7, 34, 5, (60, 50, 60), INK, 3); p.ell(0, 0, 14, 8, WHITE, None, a=.85)
        with p.at(120, 1560, rot=8): p.rr(-84, -130, 92, 150, 26, (50, 62, 130), None, a=.45, blur=12); p.rr(-92, -146, 84, 134, 24, (238, 200, 84), INK, 7); p.rr(-78, -92, 70, -44, 10, (70, 96, 140), INK, 5); p.rr(-80, -30, 72, 122, 14, WHITE, None, a=.9); p.rr(-80, -30, 72, 122, 14, None, (176, 190, 226), 5)          # snowed-in taxi
        for x, y, z in ((1022, 1150, 1.0), (1040, 1770, 1.25), (48, 860, .8)):                                                # trees under snow
            p.ell(x + 40 * z, y + 46 * z, 96 * z, 88 * z, (50, 62, 130), None, a=.4, blur=14); q = _seed_pts(x, z); [p.ell(x + a, y + b, c, None, (84, 112, 128), INK, 6) for a, b, c in q]; [p.ell(x + a, y + b, c - 3, None, (84, 112, 128), None) for a, b, c in q]
            [p.ell(x + a * .9 - 7, y + b * .9 - 8, c * .72, None, (236, 242, 255), None) for a, b, c in q]; [p.curve([(x + a - c * .4, y + b), (x + a, y + b + c * .3), (x + a + c * .4, y + b)], None, (150, 168, 214), 4, .8) for a, b, c in q]
    return layer(W, H, d)
def cua(p, lt, dur, v, t, first):
    """The endless queue seen from the roof, in the snow. n: people · avanca: second the queue moves up one place · fora: second one person gives up and walks away · temps: sign with the waiting time (pops at `at`) · dy: moves the picture down, so a two-line hook title doesn't hide the door."""
    dy = v.get("dy", 0); p.rr(0, 0, W, dy + 2, 0, (96, 112, 176), None); p.c.save(); p.c.translate(0, dy); p.image(_pati(), 0, 0); x, y = 330, 600; adv = ease_out(prog(lt, v["avanca"], .8)) if v.get("avanca") is not None else 0; f0 = v.get("fora"); c = NEON[int(t * 1.6) % 3]
    p.poly([(x - 60, y - 118), (x + 60, y - 118), (x + 60, y), (x - 60, y)], light(c, .25), INK, 7); decor.club_inside(p, x - 56, y - 114, x + 56, y, t, c); p.c.drawPath(poly([(x - 60, y), (x + 60, y), (x + 210, y + 330), (x - 210, y + 330)]), p.paint(grad(y, y + 330, (255, 214, 130, 210), (255, 170, 110, 0)), .9, blur=16)); p.glow(x, y, 330, c, .5)
    n = v.get("n", 27); W_ = []
    for k in range(n):
        u = .055 + (k - adv) * .0345
        if u > 1: continue
        a, b = _path(max(.02, u)), _path(max(0, u - .012)); an = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); q = 0
        if f0 is not None and k == v.get("qui", 9) and lt > f0: q = ease_out(prog(lt, f0, 1.6)); a = (a[0] - 520 * q, a[1] + 60 * q); an = 175
        W_.append((a[1], a[0] + 10 * math.sin(k * 7), k, an + 14 * math.sin(k * 3 + t * .7), 1 if 0 < q < 1 or 0 < adv < 1 else 0))
    for b, a, k, an, w in sorted(W_): dalt(p, a, b, .60 + .42 * clamp((b - 640) / 1000), k, t, an, w)
    dalt(p, 215, 700, .92, 8, t, 20 + 8 * math.sin(t)); dalt(p, 455, 690, .92, 0, t, 160)                                   # two at the door
    if v.get("temps"): board(p, 640, 1262, v["temps"], 1.15, (255, 206, 60), INK, pop(lt, v.get("at", 1.0)), -3)
    p.c.restore(); r = R(2)
    for k in range(90): z = .4 + r.random(); a, b = (r.random() * W + 40 * math.sin(t + k) + t * 60) % W, (r.random() * H + t * 210 * z) % H; p.ell(a, b, 3 + 5 * z, None, WHITE, None, a=.85, blur=1 + 2.5 * (z > 1.1))

@functools.lru_cache(1)
def _wc():
    """Club toilets: green tiles drowned in stickers and tags, strip light, three cubicles."""
    def d(p):
        r = R(17); G = (120, 188, 120); p.rr(0, 0, W, 1250, 0, (40, 74, 58), None)
        for j in range(20):
            for i in range(17): x, y = i * 66 - 10, j * 66; q = mix(dark(G, .28), light(G, .16), r.random() * .8); p.rr(x + 2, y + 2, x + 63, y + 63, 5, q, None); p.poly([(x + 8, y + 8), (x + 34, y + 8), (x + 8, y + 32)], WHITE, None, a=.14)
        decor.stains(p, 0, 60, W, 1240, G, 16, 4)
        for k in range(3):                                                                                                  # cubicles
            x = 34 + 344 * k; q = [(224, 92, 122), (238, 190, 72), (92, 132, 214)][k]; p.rr(x, 600, x + 324, 1186, 6, (16, 30, 26), INK, 7); p.rr(x + 12, 612, x + 312, 1106, 4, grad(612, 1106, light(q, .08), dark(q, .22)), INK, 6)
            decor.stickers(p, x + 34, 640, x + 290, 1080, 34, k + 4, q); [decor.tag(p, x + 40 + 80 * z, 700 + 130 * ((z * 2 + k) % 3), .62, [(30, 26, 44), WHITE, (240, 250, 120)][(z + k) % 3], z + 5 * k) for z in range(3)]
            [decor.poster(p, x + 40 + 118 * z, 900 + 40 * ((z + k) % 2), 96, 128, z * 3 + k * 7 + 1, q, .12) for z in range(2)]; p.rr(x + 270, 846, x + 300, 880, 6, (214, 218, 226), INK, 4); p.ell(x + 285, 863, 7, None, [(230, 60, 60), (70, 200, 110), (230, 60, 60)][k], None)
        p.rr(0, 560, W, 604, 0, (196, 204, 210), INK, 6); p.rr(0, 1186, W, 1250, 0, (52, 92, 74), INK, 5)
        p.rr(0, 1236, W, H, 0, (70, 86, 92), None)
        for j in range(9):
            y0, y1 = 1236 + 8 * j * j + 22 * j, 1236 + 8 * (j + 1) ** 2 + 22 * (j + 1)
            for i in range(-9, 10): w0, w1 = 88 + 13 * j, 88 + 13 * (j + 1); p.poly([(540 + i * w0, y0), (540 + (i + 1) * w0, y0), (540 + (i + 1) * w1, y1), (540 + i * w1, y1)], (206, 220, 206) if (i + j) % 2 else (52, 78, 74), (40, 60, 58), 3)
        for x, y, k in ((160, 1520, 0), (830, 1580, 1), (640, 1450, 2)): p.path(spline([(x, y), (x + 40, y - 16), (x + 92, y - 6), (x + 70, y + 18), (x + 20, y + 20)], True), (246, 246, 240), (150, 160, 160), 4)
    return layer(W, H, d)
def _shoes(p, x, y, k, t):
    """Two feet under a cubicle door."""
    c = [((30, 28, 40), (30, 28, 40)), ((245, 90, 150), (214, 150, 110)), ((250, 250, 250), (60, 84, 150)), ((240, 190, 60), (40, 36, 52))][k % 4]
    for sd in (-1, 1): z = 9 * max(0, math.sin(t * 6.6 + sd + k)); p.line([(x + sd * 30, y - 74), (x + sd * 30, y - 24 - z)], INK, 40); p.line([(x + sd * 30, y - 74), (x + sd * 30, y - 24 - z)], c[1], 29); p.path(spline([(x + sd * 30 - 27, y - z * .3), (x + sd * 30 - 26, y - 34 - z), (x + sd * 30, y - 42 - z), (x + sd * 30 + 27, y - 34 - z), (x + sd * 30 + 29, y - z * .3)], True), c[0], INK, 5); p.line([(x + sd * 30 - 24, y - 8), (x + sd * 30 + 26, y - 8)], light(c[0], .5), 6)
def lavabo(p, lt, dur, v, t, first):
    """The club toilets, where strangers become best friends. Acid green. at: second the middle door flies open and four people fall out · diu: what the friend says (bubble) · pis: number of feet pairs behind the left door."""
    from . import toonkit; toonkit.LIGHT[0] = ((20, 70, 50), (226, 255, 190), -1, .10, .22)
    try: _lavabo(p, lt, dur, v, t, first)
    finally: toonkit.LIGHT[0] = None
def _lavabo(p, lt, dur, v, t, first):
    p.image(_wc(), 0, 0); f = 1 if math.sin(t * 17) > -.85 or math.sin(t * 2.7) < .5 else .35; at = v.get("at"); o = ease_back(prog(lt, at, .3)) if at is not None else 0
    for x in (300, 780): p.rr(x - 170, 250, x + 170, 284, 12, mix((90, 130, 100), (240, 255, 224), f), INK, 6); p.glow(x, 268, 460, (210, 255, 170), .55 * f)
    [_shoes(p, 120 + 74 * k, 1196, k, t) for k in range(v.get("pis", 2))]; _shoes(p, 884, 1196, 3, t); b = _beat(t)
    if o > 0:
        x0, x1 = 390, 690; p.rr(x0, 612, x1, 1186, 0, grad(612, 1186, (34, 22, 60), (120, 40, 110)), INK, 6); p.rr(x0 + 90, 1040, x1 - 90, 1170, 30, WHITE, INK, 6); p.rr(x0 + 80, 930, x1 - 80, 1050, 12, (232, 238, 240), INK, 6)
        if o < .95: z = 300 * (1 - clamp(o)); p.rr(x0, 612, x0 + z, 1106, 4, (238, 190, 72), INK, 6)
        w = 300 * (1 - .8 * o); p.poly([(x0, 612), (x0 - 8 - (300 - w) * .28, 590), (x0 - 8 - (300 - w) * .28, 1140), (x0, 1106)], dark((238, 190, 72), .2), INK, 6)
        for k, (dx, y, s, sd) in enumerate(((-92, 1250, .84, 12), (78, 1246, .84, 6), (-104, 1376, .98, 9), (112, 1392, 1.0, 22))):
            q = ease_out(prog(lt, at + .07 * k, .42)); j = 16 * _beat(t, k)
            if q > 0: shadow(p, 540 + dx * q, 1180 + (y - 1180) * q, 60 * s); person(p, 540 + dx * q, 1180 + (y - 1180) * q - j, s * (.7 + .3 * q), seed=sd, t=t + k, dance=1, **raver(sd + SHIFT[0]), arms=[(70, 20), (10, 72), (64, 68), (-40, 60)][k], face="open", eyes_="happy" if k % 2 else "open", talk=b, hold=glass if k == 1 else None)
    else: _shoes(p, 540, 1196, 2, t); _shoes(p, 480, 1196, 1, t + 1); _shoes(p, 610, 1196, 0, t + 2)
    for sd, x, s, fl in ((5, 165, 1.12, False), (10, 925, 1.12, True)):
        shadow(p, x, 1440, 78); person(p, x, 1440 - 5 * b, s, seed=sd, t=t, flip=fl, dance=.25, **(raver(4 + SHIFT[0]) if fl else raver(5 + SHIFT[0])), arms=(-50, 42 if fl else 30), face="open" if (at is not None and lt > at) or fl else "smile", eyes_="shock" if at is not None and at < lt < at + .9 else "open", look=(.8, -.1), talk=_beat(t * .8), hold=None if fl else lambda q, a, c: phone(q, a, c, (240, 255, 200)))
    if v.get("diu"): bubble(p, 700, 850, v["diu"], pop(lt, v.get("diu_at", .5)), .92, 1)
    p.rr(0, 0, W, H, 0, (170, 255, 120), None, a=.06 * f, mode="Screen")

@functools.lru_cache(1)
def _rack():
    """Cloakroom: three rails packed with (nearly all black) coats, number tags, shelves with bags and helmets."""
    def d(p):
        r = R(31); w = (150, 92, 58); p.rr(0, 0, W, 1330, 0, grad(0, 1330, (62, 34, 34), (164, 100, 62)), None); [p.line([(x, 0), (x, 1330)], dark(w, .5), 5, .55) for x in range(0, W, 120)]; decor.grain(p, 0, 0, W, 1330, w, 60, 3)
        for j, y in enumerate((330, 700, 1040)):
            p.rr(-20, y - 78, W + 20, y - 54, 3, light(w, .1), INK, 6)
            for k in range(8):                                                                                              # on the shelf: bags, helmets, boxes, hats
                x = 40 + 140 * k + 30 * r.random(); q = [(210, 90, 80), (70, 130, 150), (236, 190, 90), (120, 96, 150), (90, 110, 90)][int(5 * r.random())]; z = (k + j) % 4
                if z == 0: p.path(spline([(x - 44, y - 80), (x - 42, y - 124), (x, y - 146), (x + 42, y - 124), (x + 44, y - 80)], True), q, INK, 5); [p.line([(x + a, y - 134), (x + a * 1.2, y - 96)], dark(q, .4), 6) for a in (-20, 0, 20)]
                elif z == 1: p.rr(x - 42, y - 146, x + 42, y - 80, 14, q, INK, 5); p.rr(x - 28, y - 118, x + 28, y - 90, 6, light(q, .2), INK, 4); p.curve([(x - 16, y - 146), (x, y - 168), (x + 16, y - 146)], None, INK, 6)
                elif z == 2: p.rr(x - 50, y - 126, x + 50, y - 80, 4, (206, 160, 110), INK, 5); p.line([(x, y - 126), (x, y - 80)], (170, 120, 80), 10)
                else: p.ell(x, y - 84, 54, 13, q, INK, 5); p.path(spline([(x - 30, y - 88), (x - 26, y - 132), (x + 26, y - 132), (x + 30, y - 88)], True), q, INK, 5)
            p.line([(-20, y), (W + 20, y)], INK, 18); p.line([(-20, y), (W + 20, y)], (206, 196, 196), 10); x = -10; k = 0
            while x < W + 40:
                q = [(38, 36, 48), (52, 48, 62), (30, 32, 46), (62, 58, 70), (44, 40, 54)][int(5 * r.random())]; q = q if r.random() < .86 else [(214, 82, 74), (238, 190, 84), (78, 140, 150)][k % 3]; h = 230 + 60 * r.random(); o = ol(q); g = 34 + 18 * r.random()
                p.curve([(x, y + 26), (x, y + 6), (x + 7, y - 7), (x - 6, y - 9)], None, (220, 220, 230), 5); d_ = spline([(x - 10, y + 22), (x + 10, y + 22), (x + g, y + 52), (x + g + 6, y + h), (x - g - 6, y + h), (x - g, y + 52)], True); p.path(d_, q, o, 5)
                p.curve([(x - 4, y + 40), (x + 4, y + h * .6), (x - 2, y + h - 6)], None, light(q, .28), 4, .8); p.curve([(x + g * .6, y + 60), (x + g * .72, y + h - 10)], None, dark(q, .5), 7, .7); p.curve([(x - g + 5, y + 60), (x - g + 2, y + h - 16)], None, (255, 190, 110), 4, .5)
                if k % 2: p.rr(x - 13, y + 62, x + 15, y + 94, 4, (255, 240, 200), INK, 3.5); p.text(x + 1, y + 78, str(100 + int(890 * r.random())), 17, INK, kind="mont")
                x += 44 + 16 * r.random(); k += 1
            p.rr(0, y + 20, W, y + 300, 0, grad(y + 20, y + 300, (20, 8, 20, 0), (20, 8, 20, 130)), None)
    return layer(W, 1340, d)
def _planks(p):
    p.rr(-20, 1580, W + 20, H + 10, 0, grad(1580, H, (112, 70, 58), (52, 32, 40)), INK, 7); [p.line([(540 + (x - 540) * .9, 1584), (540 + (x - 540) * 1.5, H)], (60, 36, 40), 5) for x in range(-300, 1500, 110)]
def guarda(p, lt, dur, v, t, first):
    """The cloakroom at 6 am: four hundred black jackets and one lost ticket. Warm amber. a: number on the ticket · at: second the pile of coats lands on the counter · diu: bubble text."""
    with lighting((90, 40, 40), (255, 214, 140), 1, .12, .32): _guarda(p, lt, dur, v, t, first)
def _guarda(p, lt, dur, v, t, first):
    p.image(_rack(), 0, 0); at = v.get("at", 1.2); q = ease_out(prog(lt, at, .28)); hit = lt - at - .2; sk = 6 * math.sin(hit * 50) * math.exp(-8 * hit) if hit > 0 else 0
    for x in (270, 810): sw = 5 * math.sin(t * 1.2 + x); p.line([(x, 0), (x + sw, 560)], INK, 6); p.path(soft([(x + sw - 74, 612), (x + sw - 26, 556), (x + sw + 26, 556), (x + sw + 74, 612)], 8), (206, 84, 62), INK, 6); p.ell(x + sw, 616, 24, 17, (255, 244, 200), None); p.glow(x + sw, 640, 470, (255, 206, 120), .75); p.c.drawPath(poly([(x + sw - 70, 616), (x + sw + 70, 616), (x + 330, 1330), (x - 330, 1330)]), p.paint(grad(616, 1330, (255, 220, 140, 120), (255, 190, 110, 0)), .6, blur=22, mode="Screen"))
    b = _beat(t * .5); person(p, 330, 1470, 1.22, seed=v.get("qui", 13), t=t, arms=(-20, 40) if lt < at else (66, 70), face="flat" if lt < at else "open", brow=-.8, eyes_="open" if lt < at else "shock", look=(.6, 0), cut="shirt", top=(70, 130, 140), extra=5); sweat(p, 330, 1070, t) if lt > at else None
    p.rr(-20, 1316, W + 20, 1580, 0, grad(1316, 1580, (150, 90, 60), (84, 46, 44)), INK, 7); p.rr(-20, 1290, W + 20, 1334, 6, (206, 140, 92), INK, 7); p.line([(0, 1300), (W, 1300)], (255, 220, 160), 5, .7); [p.rr(30 + 262 * k, 1364, 262 + 262 * k, 1560, 8, None, (92, 52, 46), 7) for k in range(4)]; _planks(p); decor.stickers(p, 40, 1380, 1040, 1540, 24, 9, (130, 80, 56))
    n = 9
    for k in range(n):                                                                                                      # the pile
        z = ease_out(prog(lt, at + .035 * k - .25, .3)); y = 1284 - 40 * k; c = [(40, 38, 52), (58, 52, 68), (34, 36, 52), (66, 60, 76), (214, 82, 74), (46, 42, 58), (54, 50, 64), (36, 34, 48), (238, 190, 84)][k]; x = 640 + 16 * math.sin(k * 2.3) + sk * k * .5
        if z > 0: yy = y - 900 * (1 - z); p.path(spline([(x - 150 + 5 * k, yy), (x - 156 + 5 * k, yy - 34), (x - 60, yy - 52), (x + 60, yy - 46), (x + 152 - 5 * k, yy - 36), (x + 150 - 5 * k, yy + 2)], True), c, ol(c), 6); p.curve([(x - 130, yy - 28), (x - 40, yy - 40), (x + 110, yy - 32)], None, light(c, .3), 5, .8); p.limb([(x + (120 if k % 2 else -120), yy - 16), (x + (170 if k % 2 else -168), yy + 6), (x + (166 if k % 2 else -160), yy + 40)], c, 26, ol(c), 5)
    shadow(p, 940, 1640, 90); person(p, 940, 1640, 1.42, seed=v.get("client", 7), t=t, flip=True, dance=.5, **raver(v.get("client", 0) + SHIFT[0]), arms=(-50, 64), face="smile" if lt < at else "open", eyes_="open" if lt < at else "happy", talk=b, look=(.7, 0), hold=lambda z, a, c: (z.rr(a - 34, c - 58, a + 34, c + 2, 6, (255, 240, 200), INK, 5), None))
    with p.at(792, 1180, 1.05, rot=-4 + 5 * math.sin(t * 2)):
        if v.get("a"): k = pop(lt, .15); p.rr(-74 * k, -50 * k, 74 * k, 50 * k, 12, (255, 240, 200), INK, 6); p.ell(-54 * k, 0, 9 * k, None, (90, 50, 50), None); p.text(12, 0, v["a"], 74 * k, RED, max_w=100)
    if v.get("diu"): bubble(p, 340, 900, v["diu"], pop(lt, v.get("diu_at", at + .5)), .95, 1)
    for k in range(14): z = (t * .05 + k * .171) % 1; p.ell((k * 211) % W + 40 * math.sin(t * .6 + k), 1280 - 700 * z, 3, None, (255, 230, 170), None, a=.8 * math.sin(math.pi * z))

@functools.lru_cache(1)
def _riu():
    """River bank at sunrise: pink sky in bands, far roofs with the TV tower, trees."""
    def d(p):
        r = R(8); p.rr(0, 0, W, 1120, 0, skia.GradientShader.MakeLinear([(0, 0), (0, 1100)], [rgba(c) for c in ((96, 104, 184), (190, 128, 190), (255, 164, 150), (255, 220, 160))], [0, .4, .72, 1]), None)
        for k in range(13): x, y, w = W * r.random(), 300 + 560 * r.random(), 120 + 240 * r.random(); c = mix((255, 150, 160), (255, 226, 180), r.random()); p.rr(x - w, y, x + w, y + 14 + 12 * r.random(), 13, c, None, a=.5, blur=5); p.rr(x - w * .5, y - 15, x + w * .7, y + 4, 9, light(c, .3), None, a=.5, blur=4)
        [p.line([(x, y), (x + 12, y + 7), (x + 25, y - 1)], (80, 64, 110), 5) or p.line([(x, y), (x - 12, y + 6), (x - 24, y - 2)], (80, 64, 110), 5) for x, y in ((300, 960), (350, 936), (404, 966), (880, 900))]
    return layer(W, 1130, d)
def _doner(q, x, y): q.path(spline([(x - 32, y - 10), (x - 22, y - 58), (x + 24, y - 60), (x + 36, y - 12), (x, y + 16)], True), (232, 184, 120), ol((210, 150, 90)), 5); [q.ell(x - 20 + 13 * k, y - 60 - 4 * (k % 2), 11, None, [(110, 180, 80), (220, 70, 60), (150, 90, 60), (240, 240, 230)][k % 4], INK, 3) for k in range(4)]; q.poly([(x - 34, y - 18), (x + 37, y - 20), (x + 14, y + 40), (x - 12, y + 40)], WHITE, INK, 4); q.line([(x - 26, y - 4), (x + 28, y - 6)], RED, 6)
def matinada(p, lt, dur, v, t, first):
    """After the party: three friends on the river wall, seen from behind, the sun comes up. Pink. h: clock on the phone (e.g. 08:17) · x: people 1-4."""
    p.image(_riu(), 0, 0); u = ease_out(clamp(lt / max(1.5, dur))); sy = 1075 - 105 * u; p.glow(500, sy, 620, (255, 226, 150), .9); p.ell(500, sy, 92, None, (255, 240, 190), None); p.ell(500, sy, 92, None, None, (255, 206, 120), 7, a=.7)
    p.c.save(); p.c.clipRect(skia.Rect.MakeLTRB(0, 0, W, 1112)); p.image(skyline(False), 0, 590); p.rr(0, 640, W, 1112, 0, grad(640, 1112, (255, 150, 140, 40), (150, 70, 130, 150)), None); p.c.restore(); p.rr(0, 1096, W, 1112, 0, (96, 62, 110), None)
    p.rr(0, 1110, W, 1420, 0, grad(1110, 1420, (255, 190, 150), (112, 88, 160)), None); r = R(4)
    for k in range(75): y = 1118 + 290 * (k / 75) ** 1.3; w = 16 + 90 * (y - 1110) / 300; x = (W * r.random() + 26 * math.sin(t * 1.2 + k)) % W; near = math.exp(-abs(x - 500) / 170); p.line([(x - w, y), (x + w, y)], mix((206, 130, 170), (255, 244, 200), near), 4 + 5 * (y - 1110) / 300, .4 + .55 * near * (.6 + .4 * math.sin(t * 5 + k)))
    x = 1120 - 34 * t                                                                                                       # a barge drifts by
    with p.at(x, 1188): p.poly([(-170, -20), (180, -20), (150, 26), (-140, 26)], (72, 56, 96), INK, 5); p.rr(60, -70, 140, -20, 5, (236, 214, 200), INK, 5); p.rr(72, -58, 96, -38, 2, (255, 220, 130), INK, 3); p.rr(-130, -42, 30, -20, 4, (196, 90, 84), INK, 5); [p.line([(-150 + 60 * k, 36 + 3 * math.sin(t * 4 + k)), (-110 + 60 * k, 36 + 3 * math.sin(t * 4 + k))], WHITE, 4, .6) for k in range(6)]
    p.rr(-20, 1398, W + 20, H, 0, grad(1398, 1800, (120, 84, 112), (46, 30, 62)), INK, 7); p.rr(-20, 1384, W + 20, 1426, 5, (176, 128, 140), INK, 7); p.line([(0, 1392), (W, 1392)], (255, 214, 170), 6, .85); s_ = R(6)
    for j in range(9): [p.rr(i * 170 - (85 if j % 2 else 0) + 4, 1432 + 58 * j, i * 170 - (85 if j % 2 else 0) + 164, 1484 + 58 * j, 8, mix((112, 78, 108), (76, 52, 86), s_.random()), (52, 34, 66), 4) for i in range(8)]
    decor.tag(p, 60, 1610, 1.0, (255, 140, 160), 3); decor.tag(p, 780, 1640, .9, (120, 220, 220), 8)
    P = [dict(x=300, top=(66, 58, 88), hair=(196, 100, 56), style="long", skin=SKINS[0], mark=0), dict(x=560, top=(226, 96, 92), hair=(44, 40, 54), style="bun", skin=SKINS[3], mark=2), dict(x=800, top=(62, 110, 130), hair=(66, 44, 44), style="beanie", skin=SKINS[1], mark=1), dict(x=985, top=(90, 80, 110), hair=(60, 40, 40), style="bald", skin=SKINS[4], mark=0)][:v.get("x", 3)]
    for k, q in enumerate(P):
        q = dict(q); x = q.pop("x"); ln = (9 * smooth((lt - 1.0) / .9) + 1.2 * math.sin(t * 1.1)) if k == 0 else 1.5 * math.sin(t * .9 + k); esquena(p, x, 1412, .78, t, rim=(255, 226, 160), lean=ln, arms=[(-120, -40), (118, -36)] if k != 2 else [(-120, -40), (118, -196)], **q)
    if len(P) > 2: _doner(p, 896, 1240 + 4 * math.sin(t * 2)); [p.curve([(888 + 18 * k, 1160 - 60 * z), (896 + 18 * k + 8 * math.sin(t * 3 + k), 1140 - 60 * z), (888 + 18 * k, 1118 - 60 * z)], None, WHITE, 6, .55 * (1 - z)) for k in range(2) for z in [(t * .6 + k * .5) % 1]]
    for k, x in enumerate((140, 430)): p.path(soft([(x - 17, 1386), (x - 17, 1330), (x - 7, 1308), (x - 7, 1280), (x + 7, 1280), (x + 7, 1308), (x + 17, 1330), (x + 17, 1386)], 6), [(74, 130, 84), (150, 92, 50)][k], INK, 5); p.rr(x - 14, 1338, x + 14, 1366, 2, (250, 236, 200), None); p.line([(x - 10, 1322), (x - 10, 1378)], WHITE, 4, .6)
    pigeon(p, 72 + 6 * math.sin(t), 1386, .8, t)
    if v.get("h"): k = pop(lt, v.get("at", .5)); board(p, 540, 960, v["h"], 1.0, (255, 250, 236), INK, k)

SETS = {"cabina": cabina, "boira": boira, "cua": cua, "lavabo": lavabo, "guarda": guarda, "matinada": matinada}
EVENTS = {"cabina": lambda v, d, f: [(v["mans"], "whoosh")] if v.get("mans") is not None else [], "boira": lambda v, d, f: [(v["ull"], "pop")] if v.get("ull") is not None else [], "cua": lambda v, d, f: [(v.get("at", 1.0), "pop")] if v.get("temps") else [],
          "lavabo": lambda v, d, f: [(v["at"], "thud")] if v.get("at") is not None else [], "guarda": lambda v, d, f: [(v.get("at", 1.2), "thud")], "matinada": lambda v, d, f: [(v.get("at", .5), "pop")] if v.get("h") else []}
