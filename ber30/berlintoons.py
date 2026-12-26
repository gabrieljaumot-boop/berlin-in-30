"""Berlin's own illustrated sets and cast (used by cartoon.py). Everything that exists in the city is drawn after photos, never from memory:
U-Bahn train (F series, yellow, three-part black windscreen), S-Bahn (series 481: ochre window band, crimson body), BVG ticket machine (white cabinet, yellow panel).
No BVG / S-Bahn logos, no Ampelmann, no Buddy Bear: protected marks. Quick look:  python -m ber30.cartoon '{"set": "automat"}' out.jpg 0.5 2.5"""
import functools, math
import skia
from .common import W, H, clamp, ease_out, ease_back, prog
from .toonkit import *
from .cartoon import _seed, _cloud, confetti, photo

UY, UYD = (247, 196, 22), (214, 150, 16)          # U-Bahn yellow and its shade
SR_, SO = (168, 26, 48), (232, 190, 96)           # S-Bahn crimson and ochre
FUR, FURD, CRM = (196, 128, 72), (150, 88, 50), (252, 238, 216)

# ------------------------------------------------------------------ cast
def _tuft(p, pts, c, o, w=4.5): p.path(spline(pts, True), c, o, w)
def shadow(p, x, y, rx, ry=16, a=.45): p.ell(x, y, rx, ry, (10, 6, 24), None, a=a, blur=ry * .7)
def dog(p, x, y, s=1.0, t=0.0, mood="sad", look=(0, 0), muzzle=False, leash=None, shades=0.0, paw=None, tilt=0.0, ticket=False, wag=1.0, wind=0.0, col=FUR, body=True, talk=0.0):
    """A big shaggy dog sitting and facing us; (x, y) = between its front paws, about 430 px tall at s = 1. mood: sad | shock | happy | grumpy. paw: angle of a raised right paw. leash: (x, y) where its other end is, in screen px."""
    d_, o = dark(col, .28), ol(col); br = 3 * math.sin(t * 2.6)
    if leash: p.limb([(x + 30 * s, y - 215 * s), ((x + 30 * s + leash[0]) / 2, max(y - 215 * s, leash[1]) + 46), leash], (214, 60, 66), 8, ol((214, 60, 66)), 3)
    with p.at(x, y, s):
        if body:
            w = 24 * math.sin(t * (13 if mood == "happy" else 4)) * wag; p.limb([(92, -52), (150, -78 + w * .4), (178 + w * .5, -150 + w)], col, 38, o, 5); p.ell(180 + w * .5, -156 + w, 21, 24, CRM, None, blur=3)
            for sd in (-1, 1): p.path(spline([(sd * 60, -128), (sd * 124, -92), (sd * 132, -26), (sd * 96, -2), (sd * 40, -6)], True), d_, o, 5); p.ell(sd * 112, -8, 40, 17, light(col, .1), o, 4.5)
            B = spline([(-66, -262), (0, -276), (66, -262), (92, -170), (88, -70), (56, -18), (0, -8), (-56, -18), (-88, -70), (-92, -170)], True); p.path(B, grad(-270, -10, light(col, .12), dark(col, .14)), None)
            with inside(p, B):
                p.path(spline([(-44, -250), (44, -250), (56, -170), (34, -84 + br), (12, -62), (0, -46 + br), (-14, -64), (-36, -88 + br), (-56, -170)], True), CRM, None); p.ell(82, -130, 36, 130, dark(col, .6), None, a=.32, blur=14)
                for k in range(16): r = _seed(k + 40); a, b = -80 + 160 * r.random(), -240 + 200 * r.random(); p.curve([(a, b), (a + 5, b + 14), (a - 2, b + 28)], None, dark(CRM, .22) if abs(a) < 42 else dark(col, .32), 4, .55)
            p.path(B, None, o, 5.5)
            for sd in (-1, 1):
                if sd == 1 and paw is not None: continue
                p.limb([(sd * 38, -120), (sd * 40, -60), (sd * 38, -16)], col, 42, o, 5); p.path(spline([(sd * 38 - 34, -4), (sd * 38 - 28, -30), (sd * 38, -36), (sd * 38 + 28, -30), (sd * 38 + 34, -4), (sd * 38, 4)], True), CRM, o, 5); [p.line([(sd * 38 + q, -4), (sd * 38 + q, -17)], o, 4) for q in (-11, 11)]
        hx, hy = 5 * math.sin(t * 1.5), -340 + br
        with p.at(hx, hy, rot=tilt + 2 * math.sin(t * 1.7)):
            er = 10 * math.sin(t * 3) * (2 if mood == "happy" else .5); up = 34 if mood == "shock" else 0
            for sd in (-1, 1):
                E_ = [(sd * 58, -84), (sd * 118, -80 - up), (sd * 152 - wind * 60, 0 - up * 1.6 + er), (sd * 142 - wind * 110, 74 - up * 2 + er), (sd * 106 - wind * 40, 72 - up * 1.4), (sd * 80, -10)]; _tuft(p, E_, FURD if col == FUR else dark(col, .4), o, 5.5); p.curve([(sd * 106, -52 - up), (sd * 128 - wind * 50, 8 - up), (sd * 122 - wind * 80, 50 - up * 1.5 + er)], None, light(FURD, .22), 6, .6)
            F = spline([(-92, -30), (-78, -92), (-30, -122), (0, -112), (30, -122), (78, -92), (92, -30), (84, 40), (46, 86), (0, 96), (-46, 86), (-84, 40)], True); p.path(F, grad(-120, 90, light(col, .2), col), None)
            with inside(p, F):
                p.path(spline([(-14, -124), (14, -124), (20, -50), (62, 6), (70, 100), (-70, 100), (-62, 6), (-20, -50)], True), CRM, None); p.ell(96, 10, 42, 110, dark(col, .55), None, a=.30, blur=12)
                for sd in (-1, 1): p.ell(sd * 62, 34, 19, 13, (246, 110, 110), None, a=.40, blur=5)
                for k in range(10): r = _seed(k + 80); sd = 1 if k % 2 else -1; a, b = sd * (46 + 40 * r.random()), -96 + 60 * r.random(); p.curve([(a, b), (a + sd * 8, b + 12), (a + sd * 6, b + 24)], None, dark(col, .3), 4, .5)
            p.path(F, None, o, 5.5)
            _tuft(p, [(-26, -112), (-38, -144), (-8, -128), (4, -156), (16, -128), (42, -140), (28, -108), (0, -100)], light(col, .15), o, 5)
            ey = {"happy": "happy", "shock": "shock"}.get(mood, "open"); bl = 1.0 if (t * .33 + .5) % 1 < .04 else 0
            eyes(p, 0, -28, 40, 19 if mood != "sad" else 22, look if mood != "sad" else (look[0], look[1] - .25), bl, ey, (110, 66, 36)); brows(p, 0, -70 - (12 if mood == "shock" else 0), 40, 17, {"sad": 1.3, "grumpy": -1.3, "shock": .5}.get(mood, 0), dark(col, .5))
            # snout
            jaw = 14 + 12 * talk if mood in ("happy", "shock") else 0
            if jaw: d = spline([(-26, 46), (26, 46), (20, 62 + jaw * 1.6), (0, 72 + jaw * 1.8), (-20, 62 + jaw * 1.6)], True); p.path(d, (112, 24, 44), o, 5)
            if mood == "happy": p.path(spline([(-15, 60), (17, 60), (19, 96 + jaw), (2, 108 + jaw + 4 * math.sin(t * 12)), (-14, 96 + jaw)], True), (244, 118, 134), ol((244, 118, 134)), 4); p.line([(2, 66), (2, 92 + jaw)], (206, 76, 98), 4)
            p.path(spline([(-52, 30), (-34, 4), (0, -6), (34, 4), (52, 30), (38, 56), (10, 54), (0, 48), (-10, 54), (-38, 56)], True), WHITE, o, 5)
            for sd in (-1, 1): [p.ell(sd * (24 + 9 * (k % 2)), 30 + 9 * k, 2.6, None, dark(CRM, .5), None) for k in range(2)]
            p.path(spline([(-22, 2), (0, -10), (22, 2), (12, 20), (0, 26), (-12, 20)], True), (44, 34, 44), INK, 4); p.ell(-7, 2, 7, 4, WHITE, None, a=.75)
            if ticket:
                with p.at(34, 58, rot=-8 + 3 * math.sin(t * 3)): _ticket(p, 0, 0, .62)
            if muzzle:
                K = (46, 44, 58); p.curve([(-56, 4), (-88, -14), (-100, -24)], None, K, 11); p.curve([(56, 4), (88, -14), (100, -24)], None, K, 11)
                M = spline([(-60, 4), (0, -22), (60, 4), (56, 56), (30, 78), (0, 82), (-30, 78), (-56, 56)], True); p.path(M, (30, 28, 44), None, a=.20); p.path(M, None, K, 9)
                for q in (-34, -12, 12, 34): p.curve([(q, -14 + abs(q) * .25), (q * 1.15, 30), (q * .9, 78)], None, K, 6)
                for q in (18, 46): p.curve([(-60, q), (0, q + 14), (60, q)], None, K, 6)
                p.curve([(-50, 14), (-46, 44)], None, (130, 130, 154), 4, .8)
            if shades > 0: _shades(p, 0, -28 - 90 * (1 - shades), 40, 1.25, a=min(1, shades * 2))
        if body: p.path(spline([(-62, -262), (0, -238), (62, -262), (66, -244), (0, -216), (-66, -244)], True), (214, 60, 66), ol((214, 60, 66)), 4.5); p.ell(0, -212, 17, None, YEL, ol(YEL), 4)
        if body and paw is not None:
            a = math.radians(paw); e = (52 + 62 * math.cos(a), -170 - 62 * math.sin(a)); h = (52 + 126 * math.cos(a + .1), -170 - 126 * math.sin(a + .1)); p.limb([(48, -170), e, h], col, 42, o, 5); p.ell(h[0], h[1], 30, 27, CRM, o, 5); [p.line([(h[0] + q, h[1] - 14), (h[0] + q, h[1] - 25)], o, 4) for q in (-9, 9)]
def _shades(p, x, y, gap, k=1.0, a=1.0):
    p.line([(x - gap * 2.1, y - 10 * k), (x + gap * 2.1, y - 10 * k)], (24, 22, 34), 9 * k, a)
    for sd in (-1, 1): p.path(soft([(x + sd * gap - 34 * k, y - 16 * k), (x + sd * gap + 34 * k, y - 16 * k), (x + sd * gap + 26 * k, y + 20 * k), (x + sd * gap - 26 * k, y + 20 * k)], 12 * k), (30, 28, 44), (12, 10, 20), 4 * k, a); p.line([(x + sd * gap - 20 * k, y - 6 * k), (x + sd * gap - 6 * k, y + 8 * k)], WHITE, 5 * k, .7 * a)
def cat_head(p, x, y, s, t, mood="smug", shades=0.0, look=(0, 0), col=(116, 118, 138)):
    o = ol(col)
    with p.at(x, y, s, rot=2 * math.sin(t * 1.4)):
        for sd in (-1, 1): p.path(soft([(sd * 26, -58), (sd * 74, -112), (sd * 84, -26)], 9), col, o, 5); p.path(soft([(sd * 44, -62), (sd * 68, -90), (sd * 74, -46)], 6), (244, 170, 178), None)
        F = spline([(-88, -10), (-66, -62), (0, -78), (66, -62), (88, -10), (66, 46), (0, 62), (-66, 46)], True); p.path(F, grad(-78, 60, light(col, .2), col), None)
        with inside(p, F):
            for q in (-20, 0, 20): p.line([(q, -80), (q * .8, -48)], dark(col, .4), 9)
            for sd in (-1, 1): [p.line([(sd * 92, -8 + 20 * k), (sd * 62, -4 + 16 * k)], dark(col, .4), 8) for k in range(2)]
            p.ell(0, 46, 46, 34, (244, 240, 240), None); p.ell(80, 6, 34, 70, dark(col, .6), None, a=.3, blur=9)
        p.path(F, None, o, 5)
        if mood == "happy": eyes(p, 0, -12, 36, 18, look, 0, "happy")
        else:
            eyes(p, 0, -12, 36, 19, look, 0, "open", (120, 190, 70))
            if mood == "smug": [p.path(poly([(sd * 36 - 25, -40), (sd * 36 + 25, -40), (sd * 36 + 25, -16), (sd * 36 - 25, -16)]), light(col, .05), None) or p.line([(sd * 36 - 23, -16), (sd * 36 + 23, -16)], INK, 6) for sd in (-1, 1)]
        p.poly([(-9, 14), (9, 14), (0, 24)], (240, 130, 146), INK, 3); p.curve([(-24, 28), (-12, 37), (0, 26), (12, 37), (26, 26)], None, INK, 4.5)
        for sd in (-1, 1): [p.line([(sd * 34, 24 + 9 * k), (sd * 104, 14 + 16 * k)], WHITE, 3.4, .85) for k in range(3)]
        if shades > 0: _shades(p, 0, -10 - 80 * (1 - shades), 36, 1.05, min(1, shades * 2))
def carrier(p, x, y, s=1.0, t=0.0, shades=0.0, mood="smug", look=(0, 0), col=(60, 150, 176)):
    """Closed pet box with a cat behind the grille; (x, y) = middle of its base."""
    o = ol(col); shadow(p, x, y, 170 * s, 15 * s)
    with p.at(x, y, s, rot=.8 * math.sin(t * 5)):
        p.rr(-52, -318, 52, -268, 20, None, o, 26); p.rr(-52, -318, 52, -268, 20, None, light(col, .2), 15)
        p.path(soft([(-160, -4), (-166, -150), (-128, -272), (128, -272), (166, -150), (160, -4)], 34), grad(-272, 0, light(col, .25), dark(col, .2)), o, 6)
        for k in range(3): [p.rr(sd * 146 - 6, -190 + 38 * k, sd * 146 + 6, -168 + 38 * k, 5, dark(col, .55), None) for sd in (-1, 1)]
        D = soft([(-122, -30), (-122, -178), (-92, -244), (92, -244), (122, -178), (122, -30)], 26); p.path(D, (38, 30, 54), None)
        with inside(p, D):
            p.glow(0, -90, 190, (255, 214, 150), .55); p.rr(-130, -58, 130, 0, 0, (236, 120, 130), None); p.ell(0, -24, 92, 62, (104, 106, 126), ol((104, 106, 126)), 5); cat_head(p, 0, -118, .98, t, mood, shades, look)
            [p.ell(sd * 34, -40, 24, 16, (244, 240, 240), INK, 4) for sd in (-1, 1)]
        for q in range(-3, 4): p.line([(q * 34, -244 + abs(q) * 8), (q * 34, -30)], (226, 230, 240), 5, .62)
        for q in (-190, -44): p.line([(-122, q), (122, q)], (226, 230, 240), 6, .8)
        p.path(D, None, (226, 230, 240), 9); p.path(D, None, o, 3); p.rr(108, -150, 134, -116, 6, (250, 200, 60), o, 4)
def tag(p, x, y, txt, col, s=1.0, rot=-6):
    """Price tag that pops up."""
    if s <= 0: return
    with p.at(x, y, s, rot=rot):
        d = soft([(-128, 0), (-84, -62), (128, -62), (128, 62), (-84, 62)], 16); p.c.save(); p.c.translate(6, 9); p.path(d, (0, 0, 0), None, a=.35, blur=8); p.c.restore(); p.path(d, grad(-62, 62, light(col, .22), col), WHITE, 9); p.path(d, None, ol(col), 3); p.ell(-86, 0, 12, None, (30, 24, 44), WHITE, 4); p.text(22, 0, txt, 96, WHITE, max_w=180)
def _ticket(p, x, y, s=1.0):
    with p.at(x, y, s): p.rr(-86, -46, 86, 46, 6, (255, 250, 232), ol((210, 180, 90)), 5); p.rr(-86, -46, 86, -18, 6, UY, None); p.ell(-46, 14, 14, 11, (120, 80, 60), None); [p.ell(-46 + q, 0 + abs(q) * .25, 5.5, 7, (120, 80, 60), None) for q in (-15, -5, 5, 15)]; [p.line([(-12, 4 + 14 * k), (66 - 20 * k, 4 + 14 * k)], (150, 140, 150), 6) for k in range(3)]
def cross(p, x, y, r, s=1.0):
    if s <= 0: return
    with p.at(x, y, s):
        for w, c in ((r * .62, WHITE), (r * .40, (226, 40, 46))): p.line([(-r, -r), (r, r)], c, w); p.line([(r, -r), (-r, r)], c, w)

# ------------------------------------------------------------------ trains
def ubahn_front(p, x, y, s=1.0, line="U8", to="", t=0.0):
    """Nose of the yellow large-profile train (F series), 300 px wide; (x, y) = rail level, middle."""
    Y, o = UY, ol(UYD)
    with p.at(x, y, s):
        p.rr(-134, -52, 134, -4, 8, (44, 40, 52), (18, 16, 24), 4); p.rr(-26, -60, 26, -14, 6, (92, 88, 100), (18, 16, 24), 4); [p.rr(q - 9, -18, q + 9, 2, 3, (110, 104, 112), (18, 16, 24), 3) for q in (-104, 104)]
        B = soft([(-150, -52), (-152, -240), (-134, -330), (-92, -362), (92, -362), (134, -330), (152, -240), (150, -52)], 22); p.path(B, grad(-360, -50, light(Y, .3), Y, UYD), None)
        with inside(p, B):
            p.rr(-160, -372, 160, -346, 0, (150, 146, 150), None); p.ell(-90, -200, 60, 150, WHITE, None, a=.16, blur=20); p.rr(-160, -70, 160, -46, 0, dark(UYD, .25), None)
        p.rr(-92, -344, 92, -304, 9, (22, 20, 28), (10, 8, 14), 3); p.rr(-84, -339, -36, -309, 5, (46, 86, 160), None); p.text(-60, -324, line, 25, WHITE, "mont"); p.text(26, -324, to, 22, (255, 240, 200), "mont", max_w=108)
        for a, b in ((-128, -44), (-34, 34), (44, 128)):
            g = soft([(a, -290), (b, -290), (b, -172), (a + (6 if a < -100 else 0), -172)], 14); p.path(g, grad(-290, -170, (74, 92, 110), (26, 32, 46)), (14, 12, 20), 5)
            with inside(p, g): p.poly([(a + 14, -168), (a + 44, -294), (a + 64, -294), (a + 34, -168)], WHITE, None, a=.22)
        p.line([(-39, -300), (-39, -56)], dark(UYD, .35), 4); p.line([(39, -300), (39, -56)], dark(UYD, .35), 4); p.line([(-86, -186), (-60, -262)], (14, 12, 20), 5); p.ell(28, -132, 6, None, (120, 90, 30), None)
        for sd in (-1, 1): p.rr(sd * 100 - 26, -142, sd * 100 + 26, -100, 8, (70, 60, 60), (30, 20, 20), 4); p.rr(sd * 100 - 20, -136, sd * 100 + 1, -106, 5, (255, 250, 224), None); p.rr(sd * 100 + 3, -136, sd * 100 + 20, -106, 5, (170, 30, 40), None); p.glow(sd * 100 - 8, -121, 130, (255, 244, 200), .75)
        p.path(B, None, o, 6)
@functools.lru_cache(2)
def ubahn_side(cars=2):
    """Side of the yellow train: 1200 px per car, 430 px high: single leaf pairs of doors with rounded windows, grey roof."""
    def d(p):
        for q in range(cars):
            x = q * 1200 + 8; p.rr(x, 24, x + 1180, 400, 16, grad(24, 400, light(UY, .28), UY, UYD), ol(UYD), 6); p.rr(x, 8, x + 1180, 38, 8, (150, 146, 150), (80, 76, 86), 4); p.rr(x + 20, 396, x + 1160, 428, 0, (40, 36, 48), None)
            def win(a, b, k):
                g = soft([(a, 104), (b, 104), (b, 232), (a, 232)], 16); p.path(g, grad(104, 232, (255, 246, 214), (220, 200, 176)), None)
                with inside(p, g):
                    if k is not None: person(p, (a + b) / 2, 330, .56, seed=k, t=k, legs=False, arms=(-70, -70), face=("smile", "flat", "open")[k % 3])
                    p.poly([(a + 8, 236), (a + 46, 100), (a + 70, 100), (a + 32, 236)], WHITE, None, a=.3)
                p.path(g, None, (40, 32, 40), 5)
            for k in range(3):
                a = x + 150 + k * 380; p.rr(a, 60, a + 150, 392, 10, grad(60, 392, light(UY, .4), UY), dark(UYD, .4), 5); p.line([(a + 75, 62), (a + 75, 390)], dark(UYD, .5), 5); win(a + 14, a + 64, None); win(a + 86, a + 136, None)
                if k < 2: win(a + 176, a + 256, k * 2 + q * 3 + 1); win(a + 272, a + 352, k * 2 + q * 3 + 2)
            win(x + 30, x + 120, 4 + q)
    return layer(cars * 1200, 432, d)
@functools.lru_cache(2)
def sbahn_side(cars=2):
    """Side of the new S-Bahn (class 483, drawn from a photo): ochre body, bright red skirt, black doors, dark glass and a black front. 1200 px per car."""
    def d(p):
        for q in range(cars):
            x = q * 1200 + 8; nose = q == cars - 1; X1 = x + 1184
            B = soft([(x, 28), (X1 - (66 if nose else 0), 28), (X1 - (16 if nose else 0), 120), (X1, 250), (X1, 398), (x, 398)], 18); R4 = (214, 24, 40); K4 = (44, 44, 54); p.path(B, grad(28, 398, light(SO, .35), SO, dark(SO, .12)), None)
            with inside(p, B):
                p.rr(x - 5, 268, X1 + 5, 380, 0, grad(268, 380, light(R4, .12), dark(R4, .12)), None); p.rr(x - 5, 24, X1 + 5, 42, 0, (176, 170, 160), None); p.rr(x - 5, 372, X1 + 5, 400, 0, (62, 56, 66), None)
                if nose: p.poly([(X1 - 40, 60), (X1 + 10, 60), (X1 + 10, 300), (X1 - 26, 300)], K4, None)
            def win(a, b, k):
                g = soft([(a, 98), (b, 98), (b, 214), (a, 214)], 12); p.path(g, grad(98, 214, (70, 84, 104), (150, 170, 184)), None)
                with inside(p, g):
                    if k is not None: person(p, (a + b) / 2, 312, .56, seed=k, t=k, legs=False, arms=(-70, -70))
                    p.poly([(a + 8, 220), (a + 46, 92), (a + 70, 92), (a + 32, 220)], WHITE, None, a=.25)
                p.path(g, None, (34, 26, 36), 5)
            for k in range(3):
                a = x + 130 + k * 350; p.rr(a, 62, a + 140, 370, 8, grad(62, 370, light(K4, .16), K4), dark(K4, .5), 5); p.line([(a + 70, 64), (a + 70, 368)], dark(K4, .6), 5); [p.ell(a + 70 + sd * 12, 262, 5, None, (110, 230, 140), None) for sd in (-1, 1)]; win(a + 12, a + 60, None); win(a + 80, a + 128, None)
                if k < 2 : win(a + 156, a + 332, None if (nose and k == 1) else k + q * 2 + 1)
            if nose:
                g = soft([(X1 - 62, 74), (X1 - 32, 74), (X1 - 10, 190), (X1 - 58, 196)], 10); p.path(g, grad(74, 196, (40, 46, 60), (110, 130, 150)), (20, 16, 26), 5); p.rr(X1 - 30, 240, X1 - 4, 262, 7, (255, 250, 224), (60, 20, 30), 4)
            p.path(B, None, ol(SO), 6); p.rr(x + 40, 398, x + 1140, 418, 0, (40, 36, 46), None)
            for c in (190, 300, 880, 990): p.ell(x + c, 424, 34, None, (70, 66, 78), (24, 20, 30), 6); p.ell(x + c, 424, 11, None, (160, 160, 172), None)
    return layer(cars * 1200, 464, d)

# ------------------------------------------------------------------ inside the U-Bahn
SPOTS = [(40, 38, 48), (214, 216, 222), (120, 122, 134), (247, 196, 22), (86, 90, 108)]
@functools.lru_cache(2)
def _car(party=False):
    """Inside a yellow train, drawn once: long bench along the wall, speckled seat fabric, yellow poles."""
    def d(p):
        wall = grad(520, 1240, (244, 240, 226), (222, 214, 196))
        p.rr(0, 0, W, 640, 0, grad(0, 640, (150, 150, 162), (236, 234, 230)), None)
        for sd in (-1, 1): Q = [(540 + sd * 170, 0), (540 + sd * 300, 0), (540 + sd * 200, 560), (540 + sd * 120, 560)]; p.poly(Q, (255, 253, 240), (170, 170, 182), 4); p.glow(540 + sd * 210, 260, 400, (255, 250, 226), .35)
        for q in range(-3, 4): p.line([(540 + q * 30, 0), (540 + q * 16, 560)], (120, 120, 134), 5, .6)
        p.rr(-20, 560, W + 20, 1260, 0, wall, None); p.rr(-20, 556, W + 20, 640, 0, grad(556, 640, (252, 250, 244), (226, 220, 206)), (170, 160, 150), 4)
        # line strip above the window
        p.line([(110, 600), (970, 600)], (0, 90, 160), 9); [p.ell(110 + 860 * q / 17, 600, 8, None, WHITE, (40, 38, 50), 3) for q in range(18)]
        # bench
        p.rr(-20, 1240, W + 20, 1290, 0, (206, 198, 184), (150, 140, 132), 4); p.rr(-20, 1480, W + 20, H, 0, grad(1480, H, (112, 110, 124), (62, 60, 76)), (60, 56, 70), 5); r = _seed(5); [p.ell(r.random() * W, 1486 + r.random() * 430, 2.8, None, (180, 180, 190) if q % 2 else (60, 58, 72), None, a=.6) for q in range(260)]
        p.rr(-20, 1410, W + 20, 1482, 0, grad(1410, 1482, (70, 66, 82), (34, 30, 46)), None)
        for k in range(5):
            a = -70 + k * 246
            for y0, y1, rad in ((1130, 1322, 34), (1326, 1414, 24)):
                S = soft([(a, y0), (a + 236, y0), (a + 236, y1), (a, y1)], rad); p.path(S, (96, 98, 114), None)
                with inside(p, S):
                    for q in range(150): u, v_ = a + 236 * r.random(), y0 + (y1 - y0) * r.random(); z = 7 + 13 * r.random(); an = r.random() * 3.14; p.path(spline([(u + z * math.cos(an + j * 1.57) * (1 if j % 2 else .5), v_ + z * math.sin(an + j * 1.57) * (1 if j % 2 else .5)) for j in range(4)], True), SPOTS[int(r.random() * 5)], None, a=.85)
                    p.rr(a, y0, a + 236, y1, 0, grad(y0, y1, (255, 255, 255, 60), (20, 14, 44, 110)), None)
                p.path(S, None, (44, 40, 56), 5)
    return layer(W, H, d)
def _pole(p, x, y0=0, y1=1500):
    p.rr(x - 13, y0, x + 13, y1, 10, skia.GradientShader.MakeLinear([(x - 13, 0), (x + 13, 0)], [rgba((190, 130, 10)), rgba((255, 224, 90)), rgba((255, 250, 200)), rgba((247, 196, 22)), rgba((160, 104, 10))], [0, .3, .42, .65, 1]), (110, 74, 10), 4)
def ubahn(p, lt, dur, v, t, first):
    """Inside a moving U-Bahn. mode "control": an inspector asks a big dog for its ticket; at the hook beat the light moves to the cat in its box, with sunglasses and a EUR 0 tag ("final": the dog proudly shows a ticket) ·
    "party": the whole car celebrates the dog that rides free (monthly pass flies in at `at`)."""
    mode, bt = v.get("mode", "control"), v.get("_beat", 2.2); fin = v.get("final"); jig = 2.5 * math.sin(t * 17) + 1.6 * math.sin(t * 29); x0, y0, x1, y1 = 60, 690, 1020, 1090
    with p.at(0, jig):
        p.image(_car())
        G = skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y0, x1, y1), 52, 52))
        with inside(p, G):
            p.rr(x0, y0, x1, y1, 0, grad(y0, y1, (22, 20, 46), (52, 44, 78)), None)
            for k in range(6): x = x0 + (k * 400 - t * 1500) % 2000 - 300; p.rr(x, y0, x + 60, y1, 0, (74, 62, 100), None); p.ell(x + 200, y0 + 80, 44, 10, (255, 230, 150), None, blur=5); p.glow(x + 200, y0 + 80, 190, (255, 214, 120), .6)
            for q in (.66, .76, .86): p.line([(x0, y0 + (y1 - y0) * q), (x1, y0 + (y1 - y0) * q)], (110, 96, 140), 8)
            for a, w in ((90, 90), (260, 34), (640, 130)): p.poly([(x0 + a, y1), (x0 + a + 200, y0), (x0 + a + 200 + w, y0), (x0 + a + w, y1)], WHITE, None, a=.09)
        p.path(G, None, (60, 56, 70), 22); p.path(G, None, (206, 204, 206), 10); p.line([(540, y0), (540, y1)], (60, 56, 70), 16)
        p.line([(0, 664), (W, 664)], (130, 90, 10), 20); p.line([(0, 664), (W, 664)], UY, 14); p.line([(0, 660), (W, 660)], (255, 244, 170), 4)
        for k in range(4): x = 190 + k * 235; sw = 7 * math.sin(t * 2.2 + k); p.line([(x, 668), (x + sw, 716)], (40, 36, 48), 8); p.rr(x + sw - 24, 712, x + sw + 24, 756, 12, None, (40, 36, 48), 9)      # hanging loops
    if mode == "party":
        beat = abs(math.sin(t * 6.4)); C = [(255, 80, 160), (80, 200, 255), (255, 206, 60), (110, 240, 150)]
        for k in range(5):
            a = math.radians(90 + 44 * math.sin(t * 1.3 + k * 1.4)); xx = 120 + 210 * k; q = p.paint(skia.GradientShader.MakeRadial((xx, 640), 1100, [rgba(C[k % 4], .8), rgba(C[k % 4], 0)]), .55, mode="Screen"); p.c.drawPath(poly([(xx, 640), (xx + 1100 * math.cos(a - .09), 640 + 1100 * math.sin(a - .09)), (xx + 1100 * math.cos(a + .09), 640 + 1100 * math.sin(a + .09))]), q)
        for k, (x, sd) in enumerate(((330, 1), (985, 6), (760, 3))): j = 26 * abs(math.sin(t * 6.4 + k)); shadow(p, x, 1392, 70); person(p, x, 1392 - j, .93, seed=sd, t=t + k, arms=(70, 74 if k % 2 else 50), face="open", eyes_="happy", talk=beat)
        shadow(p, 560, 1424, 170, 20); dog(p, 560, 1424 - 16 * beat, 1.04, t, "happy", shades=ease_back(prog(lt, .35, .4)), wag=2.0, talk=beat, tilt=8 * math.sin(t * 6.4))
        q = ease_back(prog(lt, v.get("at", 1.6), .4))
        if q > 0:
            with p.at(815, 880 + 8 * math.sin(t * 3), q * 1.0, rot=8 + 3 * math.sin(t * 2.4)): p.rr(-150, -92, 156, 100, 20, (0, 0, 0), None, a=.4, blur=12); p.rr(-150, -94, 150, 94, 20, grad(-94, 94, light(UY, .25), UY), WHITE, 9); p.text(0, -52, "MONTHLY PASS", 38, INK, max_w=260); p.line([(-124, -22), (124, -22)], INK, 4, .5); p.text(-28, 32, "+ 1 DOG", 62, INK, max_w=170); p.ell(92, 44, 21, 17, INK, None); [p.ell(92 + z, 20 + abs(z) * .3, 8, 10, INK, None) for z in (-23, -8, 8, 23)]
        confetti(p, t, 56); _pole(p, 40)
        return
    b = 0.0 if fin else ease_out(prog(lt, bt, .18)); ptk = ease_back(prog(lt, .35, .35)) if fin else 0
    cx, dx = 800, 480
    # commuter who sees nothing, on the bench
    phone = lambda q, x, y: (q.rr(x - 22, y - 56, x + 24, y + 26, 9, (30, 28, 44), (12, 10, 24), 4), q.rr(x - 16, y - 48, x + 18, y + 16, 5, (150, 226, 255), None))
    # inspector leans in from the right in scene part one
    ins = 1 - ease_out(prog(lt, bt, .3)) if not fin else 1
    if ins > 0:
        def dev(q, x, y): q.rr(x - 30, y - 92, x + 34, y + 22, 10, (52, 50, 66), (16, 14, 24), 5); q.rr(x - 20, y - 80, x + 24, y - 34, 5, ((255, 90, 90) if math.sin(t * 14) > -.3 else (120, 30, 40)) if not fin else (110, 240, 150), None); q.glow(x, y - 56, 70, (255, 90, 90) if not fin else (110, 240, 150), .5); [q.ell(x - 10 + 12 * k, y - 14, 4, None, (200, 200, 214), None) for k in range(3)]
        ix = 905 + 420 * (1 - ins); shadow(p, ix, 1392, 80); person(p, ix, 1392, 1.22, seed=8, t=t, flip=True, arms=(-55, 6 + 8 * math.sin(t * 9)), hold=dev, face="smile" if fin else "open", talk=abs(math.sin(t * 10)), brow=0 if fin else -1.2, look=(.8, .4), cut="jacket", top=(58, 70, 104), hair=(60, 44, 40), style="short", glasses=False, beard=False, skin=(242, 192, 152))
    k = 1.0 if not first or lt > 0 else 1
    shadow(p, dx, 1420, 170, 20); dog(p, dx - 40 * b, 1420, 1.12 - .16 * b, t, "happy" if fin else ("shock" if lt < bt or b < 1 else "sad"), look=(.7, -.1), wag=.4 if not fin else 1.6, tilt=-5 if not fin else 6 * math.sin(t * 5), ticket=ptk > .5, talk=.5)
    if fin: carrier(p, 690, 1436, .60, t, 1.0)
    if not fin and lt < bt: p.line([(dx + 120, 760 + 100), (dx + 120, 861)], WHITE, 1, .01); [p.ell(dx + sd * (120 + 10 * j) , 990 + 26 * j + (t * 130 + 40 * j) % 60, 8, 12, (150, 214, 250), ol((110, 180, 230)), 3, a=.95) for sd in (-1, 1) for j in range(2)]      # sweat
    if b > 0:
        q = ease_back(prog(lt, bt, .32)); cx = 775
        p.rr(0, 0, W, H, 0, (16, 10, 36), None, a=.42 * b)
        p.c.drawPath(poly([(cx - 70, 560), (cx + 70, 560), (cx + 300, 1430), (cx - 300, 1430)]), p.paint(grad(560, 1430, (255, 236, 170, 210), (255, 236, 170, 40)), .8 * b, blur=16, mode="Screen")); p.glow(cx, 1250, 420, (255, 230, 150), .5 * b)
        carrier(p, cx, 1420 + 700 * (1 - min(1, q)), 1.34 * max(.4, q), t, ease_back(prog(lt, bt + .45, .35)))
        tag(p, cx + 92, 985, "€0", (40, 170, 100), ease_back(prog(lt, bt + .7, .3)), 8 + 4 * math.sin(t * 5)); [p.star(cx + a, c + 10 * math.sin(t * 5 + a), 18 + 8 * math.sin(t * 9 + a), (255, 240, 160)) for a, c in ((-230, 1010), (216, 1120), (-180, 1300)) if lt > bt + .5]
    _pole(p, 40); _pole(p, 1040)

# ------------------------------------------------------------------ platform
def _platform_bg(name):
    def d(p):
        p.rr(0, 0, W, H, 0, grad(0, 900, (196, 150, 92), (226, 196, 150)), None); r = _seed(12)
        for j in range(26):                                                      # tiled back wall
            for i in range(-1, 14): x, y = i * 84 + (j % 2) * 42, 420 + j * 34; c = mix((74, 150, 150), (52, 118, 126), r.random()); p.rr(x + 2, y + 2, x + 82, y + 32, 4, grad(y, y + 34, light(c, .16), dark(c, .08)), None); p.line([(x + 8, y + 7), (x + 60, y + 7)], WHITE, 2.4, .28)
        p.rr(0, 0, W, 420, 0, grad(0, 420, (78, 66, 70), (150, 128, 112)), None); [p.poly([(200 + 340 * k - 90, 330), (200 + 340 * k + 90, 330), (200 + 340 * k + 76, 352), (200 + 340 * k - 76, 352)], (255, 252, 232), (120, 110, 110), 4) for k in range(3)]; [p.glow(200 + 340 * k, 360, 420, (255, 244, 210), .5) for k in range(3)]
        p.rr(-20, 1296, W + 20, H, 0, grad(1296, H, (206, 196, 184), (120, 110, 116)), (90, 80, 88), 6); [p.ell(r.random() * W, 1300 + r.random() * 600, 2 + 4 * r.random(), None, (150, 140, 136) if q % 2 else (230, 222, 210), None, a=.6) for q in range(320)]
        for q in range(-5, 12): p.line([(q * 150 + 60, 1300), (q * 150 + 60 + (q - 4) * 90, H)], (120, 110, 112), 4, .4)
    return layer(W, H, d)
_platform = functools.lru_cache(2)(_platform_bg)
def machine(p, x, y, s=1.0, t=0.0, txt="€2.50", lit=0.0):
    """BVG ticket machine after photos: white cabinet on a dark plinth, yellow panel, blue touch screen, card reader, slot at the bottom. No logo."""
    shadow(p, x, y, 200 * s, 18 * s)
    with p.at(x, y, s):
        p.rr(-146, -96, 146, 0, 4, grad(-96, 0, (84, 82, 92), (50, 48, 58)), (26, 24, 34), 6); B = soft([(-158, -92), (-164, -600), (164, -600), (158, -92)], 18); p.path(B, grad(-600, -92, WHITE, (222, 222, 230)), None)
        with inside(p, B): p.ell(150, -330, 40, 320, (90, 90, 120), None, a=.25, blur=18)
        p.path(B, None, (92, 92, 108), 6); p.text(-52, -566, "Fahrscheine", 27, (40, 38, 50), "mont"); p.text(-85, -537, "Tickets", 24, (150, 150, 162), "mont")
        p.path(soft([(-126, -512), (134, -512), (134, -246), (-126, -246)], 14), grad(-512, -246, light(UY, .15), UY), UYD, 5)
        p.rr(-104, -478, 58, -302, 8, (30, 34, 52), (20, 18, 28), 5); p.rr(-96, -470, 50, -310, 5, grad(-470, -310, (60, 150, 230), (24, 84, 176)), None); p.glow(-20, -390, 150, (110, 190, 255), .35 + .3 * lit)
        p.rr(-88, -462, 42, -428, 4, (255, 255, 255), None, a=.92); p.text(-23, -446, "1 x", 26, (24, 60, 130), "mont"); p.ell(14, -443, 8, 6, (24, 60, 130), None); [p.ell(14 + z, -452 + abs(z) * .3, 3, 4, (24, 60, 130), None) for z in (-8, -3, 3, 8)]
        p.text(-23, -376, txt, 58, WHITE, max_w=132); p.rr(-70, -340, 24, -318, 6, (110, 240, 150) if lit else (255, 206, 60), None)
        p.rr(76, -490, 122, -420, 5, (52, 50, 62), (20, 18, 28), 4); p.rr(82, -414, 116, -402, 3, (110, 240, 150), None); p.rr(74, -380, 124, -352, 5, (52, 50, 62), (20, 18, 28), 4); p.rr(74, -330, 124, -280, 5, (206, 206, 214), (20, 18, 28), 4)
        p.rr(-100, -206, 24, -146, 8, (38, 36, 48), (92, 92, 108), 6); p.ell(96, -170, 15, None, (190, 190, 202), (92, 92, 108), 4)
def automat(p, lt, dur, v, t, first):
    """A big dog buys its own ticket at the machine; a yellow train pulls in behind. at: second when the ticket comes out."""
    at = v.get("at", 2.3); p.image(_platform("x"))
    z = ease_out(prog(lt, .1, 1.5)); ty = 1296; s = .72 + .32 * z; fx = 430 - 330 * (1 - z)                                   # the train arrives from the left background
    im = ubahn_side(2); p.rr(-20, 1236, W + 20, 1300, 0, (40, 32, 48), None)
    p.c.save(); k = 1.02; p.c.translate(-1500 + 1080 * z, 1284 - 432 * k); p.c.scale(k, k); p.image(im, blur=(26 * (1 - z), 0)); p.c.restore()
    p.rr(-20, 1282, W + 20, 1308, 0, (240, 236, 226), (90, 80, 88), 4)
    out = ease_out(prog(lt, at, .3)); got = lt > at + .75
    machine(p, 800, 1404, .98, t, "€2.50", lit=1.0 if lt > at else 0)
    if out > 0 and not got: _ticket(p, 762, 1404 - 160 + 46 * out, .72)
    tap = 6 * math.sin(t * 14) if lt < at else 0; shadow(p, 470, 1420, 170, 20)
    dog(p, 470, 1420, 1.0, t, "happy" if got else "sad", look=(.8, -.2), paw=None if got else 34 + tap, tilt=6 if not got else -6, ticket=got, talk=.4, wag=1.8 if got else .5)
    pg = 1010 - 60 * lt; pigeon(p, pg, 1452, .5, t, flip=True)

def tasche(p, lt, dur, v, t, first):
    """Who counts as small: the cat in its box, a sausage dog in a tote bag, and a huge dog that squeezes into a handbag until it bursts. dachs / big: seconds when they pop up."""
    p.image(_platform("x")); im = ubahn_side(2); p.c.save(); p.c.translate(-1300 + 60 * lt, 852); p.image(im); p.c.restore(); p.rr(-20, 1282, W + 20, 1308, 0, (240, 236, 226), (90, 80, 88), 4)
    a, b = v.get("dachs", 3.0), v.get("big")          # no "big" = only cat and sausage dog, larger
    cx = 400 if b else 450; carrier(p, cx, 1410, .98, t, 1.0); tag(p, cx + 56, 1040, "€0", (40, 170, 100), .74 * ease_back(prog(lt, v.get("tag", 1.9), .3)), 7)
    q = ease_back(prog(lt, a, .35)); col = (122, 72, 52); o = ol(col)
    if q > 0:
        with p.at(660 if b else 775, 1412, q * (1 if b else 1.3)):
            shadow(p, 0, 0, 110, 13)
            up = 10 * abs(math.sin(t * 5)); p.path(spline([(-48, -150), (-38, -250 - up), (0, -276 - up), (38, -250 - up), (48, -150)], True), col, o, 5)
            for sd in (-1, 1): p.path(spline([(sd * 36, -262 - up), (sd * 74, -250 - up), (sd * 82, -190 - up), (sd * 58, -176 - up), (sd * 42, -214 - up)], True), dark(col, .3), o, 5)
            p.path(spline([(-32, -200 - up), (0, -214 - up), (32, -200 - up), (24, -162 - up), (0, -152 - up), (-24, -162 - up)], True), (222, 156, 100), o, 4.5); p.ell(0, -192 - up, 13, 10, INK, None); p.ell(-4, -195 - up, 4, 3, WHITE, None); eyes(p, 0, -234 - up, 20, 11, (0, 0), 0, "open", (110, 66, 36)); mouth(p, 0, -172 - up, 12, "open", .3)
            [p.curve([(sd * 66, -140), (sd * 58, -210), (sd * 30, -226)], None, (150, 60, 90), 9) for sd in (-1, 1)]
            p.path(soft([(-88, -152), (88, -152), (74, -2), (-74, -2)], 12), grad(-152, 0, (246, 130, 150), (206, 74, 110)), ol((206, 74, 110)), 6); p.star(0, -76, 34, (255, 236, 190)); [p.ell(sd * 40, -150, 18, 13, (222, 156, 100), o, 4) for sd in (-1, 1)]
    q = ease_back(prog(lt, b, .35)) if b else 0
    if q > 0:
        pop = prog(lt, b + .75, .2); wob = 4 * math.sin(t * 34) * (1 - pop)
        with p.at(890 + wob, 1416, q * .92):
            dog(p, 0, -74 + 30 * pop, .98, t, "shock" if pop < 1 else "sad", look=(-.4, .2), wag=0, wind=0); 
            c = (70, 60, 120)
            if pop < 1: p.path(soft([(-104, -120), (104, -120), (122, 0), (-122, 0)], 26), grad(-120, 0, light(c, .25), c), ol(c), 7); p.rr(-24, -128, 24, -96, 8, YEL, ol(YEL), 5)
            else:
                for sd in (-1, 1):
                    with p.at(sd * 92, -10, rot=sd * 34): p.path(soft([(-60, -84), (44, -96), (30, -52), (56, -24), (-50, 6)], 12), c, ol(c), 6)
        cross(p, 900, 1180, 74, ease_back(prog(lt, b + .85, .25)))

def street(p, lt, t, ni=False):
    """Berlin street: Altbau fronts, kerb, cobbles."""
    p.rr(0, 0, W, 1000, 0, grad(0, 1000, (108, 176, 226), (226, 238, 240)), None); _cloud(p, 260 + 10 * t, 420, 1.0); _cloud(p, 820 + 8 * t, 300, .8); p.image(_altbau(), -80 - 16 * lt, 470); p.rr(-20, 1236, W + 20, H, 0, grad(1236, H, (176, 170, 172), (104, 98, 112)), (80, 74, 88), 6)
    r = _seed(3)
    for j in range(9):
        for i in range(-1, 12): x, y, w = i * 104 + (j % 2) * 52, 1310 + j * 66, 98; c = mix((150, 144, 150), (124, 118, 130), r.random()); p.rr(x, y, x + w, y + 58, 12, c, dark(c, .3), 3)
@functools.lru_cache(1)
def _altbau():
    C = [(232, 206, 160), (196, 122, 104), (214, 216, 200), (238, 182, 112), (168, 186, 190)]
    def d(p):
        x = 0; r = _seed(2)
        for k, w in enumerate((280, 260, 300, 270, 280)):
            c = C[k]; o = ol(c); p.rr(x, 40, x + w, 780, 2, grad(40, 780, light(c, .15), dark(c, .1)), o, 5); p.poly([(x - 4, 40), (x + 22, -20), (x + w - 22, -20), (x + w + 4, 40)], (150, 84, 70), ol((150, 84, 70)), 5); p.rr(x - 6, 34, x + w + 6, 54, 3, light(c, .45), o, 4)
            for j in range(4):
                for i in range(3):
                    a, b = x + 30 + i * (w - 60) / 3 + 6, 90 + j * 140; ww = (w - 60) / 3 - 18; p.rr(a - 6, b - 12, a + ww + 6, b - 2, 2, light(c, .5), o, 3); p.rr(a, b, a + ww, b + 88, 3, grad(b, b + 88, (92, 124, 150), (190, 214, 224)), (70, 60, 70), 4); p.line([(a + ww / 2, b), (a + ww / 2, b + 88)], WHITE, 5); p.line([(a, b + 30), (a + ww, b + 30)], WHITE, 5); p.rr(a - 8, b + 88, a + ww + 8, b + 97, 2, light(c, .4), o, 3)
                    if (i + j + k) % 4 == 0: [p.ell(a + 8 + q * 12, b + 84, 7, None, [(226, 66, 80), (96, 170, 90)][q % 2], None) for q in range(int(ww / 12))]
            p.rr(x + w / 2 - 42, 640, x + w / 2 + 42, 780, 8, (96, 60, 50), o, 5); p.line([(x + w / 2, 646), (x + w / 2, 780)], (60, 36, 34), 4); x += w
    return layer(1400, 790, d)
def maulkorb(p, lt, dur, v, t, first):
    """Dog with leash and muzzle next to its owner; the paw that sneaks onto the seat is stopped (nix: second of the red cross). With a scene `photo`, the real picture drops in as a polaroid at photo_at (peu = what it really shows)."""
    m = v.get("at", 1.4); nx = v.get("nix", 3.9); p.image(_car()); G = (60, 690, 1020, 1090)
    p.rr(*G, 52, grad(690, 1090, (60, 130, 140), (120, 180, 176)), (60, 56, 70), 22); 
    with inside(p, skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(*G), 52, 52))):
        for k in range(8): x = (k * 190 - 40 * t) % 1500 - 200; p.rr(x, 690, x + 22, 1090, 0, WHITE, None, a=.12)
        p.poly([(200, 1090), (400, 690), (500, 690), (300, 1090)], WHITE, None, a=.14)
    p.line([(540, 690), (540, 1090)], (60, 56, 70), 16); p.line([(0, 664), (W, 664)], (130, 90, 10), 20); p.line([(0, 664), (W, 664)], UY, 14)
    shadow(p, 235, 1400, 80); person(p, 235, 1400, 1.15, seed=1, t=t, arms=(-60, -20), face="smile", look=(.6, .3), cut="stripes", hair=(128, 78, 46), hold=lambda q, x, y: q.ell(x, y, 13, None, None, (214, 60, 66), 8))
    on = lt >= m; sn = ease_out(prog(lt, nx - .5, .35)) * (1 - ease_out(prog(lt, nx + .35, .3))); shadow(p, 545, 1424, 170, 20)
    dog(p, 545, 1424, 1.08, t, "grumpy" if on else "happy", look=(.5 * sn, .1), muzzle=on, leash=(391, 1150) if lt > v.get("leash", 1.0) else None, wag=.4 if on else 1.4, paw=10 + 30 * sn if sn > .02 else None, tilt=-4)
    if on and lt < m + .25: p.glow(545, 1080, 260, WHITE, .8 * (1 - (lt - m) / .25))
    cross(p, 748, 1225, 64, ease_back(prog(lt, nx, .25)))
    if v.get("_photo") and not v.get("photo_full"):
        a = v.get("photo_at", 1.9); q = ease_back(prog(lt, a, .4)); u = v.get("photo_until", 1e9); q *= 1 - ease_out(prog(lt, u - .25, .25))
        if q > 0:
            with p.at(815, 1010, q, rot=6 + 1.5 * math.sin(t * 1.6)): p.rr(-178, -190, 190, 214, 6, (0, 0, 0), None, a=.5, blur=14); p.rr(-184, -196, 184, 206, 6, (252, 248, 240), (120, 110, 110), 3); p.image(photo(v["_photo"], 344, 316, v.get("focus", .5), v.get("box")), -172, -184); p.text(0, 168, v.get("peu", "REAL PHOTO"), 34, (60, 44, 60), max_w=320)
    _pole(p, 1040)

# ------------------------------------------------------------------ out of town
def _tvtower(p, x, y, s=1.0):
    """Fernsehturm: tapering concrete shaft, steel ball with a band of windows, red-white antenna."""
    with p.at(x, y, s):
        p.poly([(-26, 0), (-9, -430), (9, -430), (26, 0)], grad(-26, 26, (226, 222, 220), (150, 146, 156), x=True), (100, 96, 110), 4); p.rr(-7, -640, 7, -500, 2, WHITE, (100, 96, 110), 3); [p.rr(-7, -636 + 40 * k, 7, -618 + 40 * k, 0, (222, 50, 56), None) for k in range(4)]; p.rr(-3, -740, 3, -640, 1, (222, 50, 56), (100, 96, 110), 2); p.rr(-16, -520, 16, -500, 3, (190, 188, 196), (100, 96, 110), 3)
        B = skia.Path().addOval(skia.Rect.MakeLTRB(-52, -512, 52, -408)); p.path(B, grad(-512, -408, (240, 244, 250), (130, 136, 156)), None)
        with inside(p, B): p.rr(-60, -462, 60, -444, 0, (70, 80, 104), None); [p.line([(q, -515), (q * .9, -405)], (150, 156, 174), 2, .7) for q in range(-48, 49, 12)]; p.ell(-20, -490, 14, 9, WHITE, None, a=.9, blur=3)
        p.path(B, None, (90, 90, 108), 4)
def _pine(p, x, y, s, t):
    with p.at(x, y, s, rot=1.2 * math.sin(t * 1.5 + x)):
        p.poly([(-9, 0), (-5, -250), (5, -250), (9, 0)], (176, 104, 70), ol((150, 88, 60)), 4); c = (60, 120, 84)
        for a, b, r in ((-40, -230, 44), (38, -240, 46), (0, -290, 54), (-10, -220, 38)): p.ell(a, b, r, r * .7, c, ol(c), 4)
        for a, b, r in ((-40, -230, 44), (38, -240, 46), (0, -290, 54), (-10, -220, 38)): p.ell(a, b, r - 2, r * .7 - 2, c, None); p.ell(a - 8, b - 9, r * .5, r * .3, light(c, .3), None, a=.7, blur=3)
def grenze(p, lt, dur, v, t, first):
    """The S-Bahn rolls out of Berlin into Brandenburg, the dog at the window with flying ears; the ride ends at a barrier with a sign: other rules beyond it. at: second when the barrier comes down."""
    at = v.get("at", dur - 1.5); u = smooth(clamp(lt / max(.8, at))); off = 1500 * u; G = 1300; spd = clamp((at - lt) / .8)
    p.rr(0, 0, W, H, 0, grad(200, 1200, (96, 172, 228), (250, 232, 196)), None); p.glow(860, 760, 520, (255, 236, 170), .7)
    for a, b, s in ((180, 470, 1.0), (760, 400, .8), (1300, 520, 1.1)): _cloud(p, a - off * .12, b, s)
    for x, w, h in ((-60, 160, 150), (110, 120, 220), (240, 170, 170), (520, 150, 210), (680, 190, 160), (880, 140, 200)): xx = x - off * .45; c = mix((150, 170, 200), (120, 140, 180), (x % 7) / 7); p.rr(xx, 1150 - h, xx + w, 1240, 2, c, dark(c, .15), 3); [p.rr(xx + 16 + 34 * i, 1150 - h + 20 + 40 * j, xx + 34 + 34 * i, 1150 - h + 44 + 40 * j, 1, light(c, .45), None) for i in range(int((w - 20) / 34)) for j in range(int(h / 44))]
    _tvtower(p, 640 - off * .45, 1210, .78)
    p.path(spline([(-40, 1150)] + [(q * 160, 1140 + 26 * math.sin(q * 1.3 + off * .004)) for q in range(9)] + [(1200, 1150), (1200, 1400), (-40, 1400)], False), grad(1120, 1300, (140, 190, 120), (96, 156, 90)), None)
    for k in range(13): x = 980 + k * 118 - off * .82; -200 < x < 1280 and _pine(p, x, 1226 + 10 * (k % 3), .82 + .2 * (k % 2), t)
    sx = 1120 - off * .82
    if -200 < sx < 1300: p.rr(sx - 7, 1080, sx + 7, 1240, 2, (130, 130, 142), (70, 70, 84), 3); p.rr(sx - 150, 990, sx + 150, 1084, 10, (252, 210, 40), (40, 36, 30), 6); p.text(sx, 1038, "BRANDENBURG", 48, (30, 28, 30), max_w=270)
    p.rr(-20, G + 34, W + 20, H, 0, grad(G, H, (150, 136, 128), (92, 82, 92)), None); r = _seed(7); [p.ell((r.random() * 1500 - off * 1.3) % 1300 - 100, G + 44 + r.random() * 540, 6 + 8 * r.random(), 5, mix((176, 162, 150), (110, 98, 104), r.random()), None) for q in range(150)]
    for k in range(-1, 12): x = (k * 120 - off * 1.3) % 1440 - 160; p.rr(x, G + 50, x + 66, G + 84, 5, (112, 78, 66), (60, 40, 42), 4)
    for y in (G + 44,): p.rr(-20, y, W + 20, y + 13, 3, (196, 200, 212), (80, 80, 96), 3)
    bob = 2.4 * math.sin(t * 19) * spd; im = sbahn_side(2); k = .86; X = -1420 + 40 * u; Y = G + 44 - 458 * k + bob
    p.c.save(); p.c.translate(X, Y); p.c.scale(k, k); p.image(im); p.c.restore()
    # the dog leans out of the last big window
    wx, wy = X + (1200 + 8 + 130 + 350 + 244) * k, Y + 214 * k
    with inside(p, poly([(wx - 170, 0), (wx + 170, 0), (wx + 170, wy + 2), (wx - 170, wy + 2)])): dog(p, wx, wy + 214, .74, t, "happy", look=(.7, 0), wind=.9 * spd + .15 * math.sin(t * 16) * spd, talk=.6, wag=0, tilt=4)
    [p.ell(wx + q, wy + 1, 26, 17, CRM, ol(FUR), 4.5) for q in (-48, 48)]
    for q in range(6): spd > .1 and p.line([((q * 230 - t * 1600) % 1400 - 200, 1010 + q * 46), ((q * 230 - t * 1600) % 1400 - 60, 1010 + q * 46)], WHITE, 5, .4 * spd)
    # barrier
    q = ease_back(prog(lt, at - .15, .35)); bx = 940 + 330 * (1 - ease_out(prog(lt, at - .7, .55)))
    if lt > at - .8:
        p.rr(bx - 20, 1130, bx + 20, G + 60, 6, (220, 222, 230), (60, 58, 74), 5)
        with p.at(bx, 1168, rot=78 * (1 - q)):
            p.rr(-250, -15, 14, 15, 8, WHITE, (60, 58, 74), 5); [p.poly([(-232 + 62 * j, -13), (-202 + 62 * j, -13), (-214 + 62 * j, 13), (-244 + 62 * j, 13)], (222, 44, 50), None) for j in range(4)]
        w = ease_back(prog(lt, at + .2, .3))
        if w > 0:
            with p.at(bx - 96, 1040, w, rot=-3): p.rr(-140, -62, 140, 62, 12, (40, 90, 170), WHITE, 7); p.text(0, -22, "FROM HERE:", 34, WHITE); p.text(0, 24, "OTHER DOG RULES", 42, YEL, max_w=250)

SETS = {"ubahn": ubahn, "automat": automat, "tasche": tasche, "maulkorb": maulkorb, "grenze": grenze}
def _ev_ubahn(v, d, f):
    if v.get("mode") == "party": return [(.35, "pop"), (v.get("at", 1.6), "cash")]
    if v.get("final"): return [(.4, "pop")]
    b = v.get("_beat", 2.2); return [(.05, "boing"), (b - .5, "riser"), (b, "thud"), (b + .7, "cash")]
EVENTS = {"ubahn": _ev_ubahn, "automat": lambda v, d, f: [(v.get("at", 2.3), "cash"), (v.get("at", 2.3) + .75, "pop")],
          "tasche": lambda v, d, f: [(v.get("tag", 1.9), "cash"), (v.get("dachs", 3.0), "pop"), *([(v["big"], "boing"), (v["big"] + .8, "thud")] if v.get("big") else [])],
          "maulkorb": lambda v, d, f: [(v.get("at", 1.4), "clack"), (v.get("nix", 3.9), "thud")] + ([(v.get("photo_at", 1.9), "whoosh")] if v.get("_photo") and not v.get("photo_full") else []),
          "grenze": lambda v, d, f: [(v.get("at", d - 1.5), "thud"), (v.get("at", d - 1.5) + .2, "boing")]}
