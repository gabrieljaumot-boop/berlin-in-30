"""Illustrated sets for the burger kiosk under the elevated U-Bahn at Schlesisches Tor (drawn after two Commons photos: riveted steel viaduct with lattice arches,
dark green pavilion with a band of lit arched windows, low green wall with gold letters) and for Berlin paperwork. Used by cartoon.py through berlintoons.SETS."""
import functools, math
from .common import W, H, clamp, ease_out, ease_back, prog
from .toonkit import *
from .cartoon import _seed, _cloud, confetti
from .berlintoons import shadow, cross, ubahn_side, _altbau

GRN, GOLD_ = (22, 84, 66), (236, 196, 120)

def burger(p, x, y, s=1.0):
    """Cheeseburger, about 150 px wide; (x, y) = bottom middle."""
    B, o = (226, 150, 70), ol((190, 110, 50))
    with p.at(x, y, s):
        p.path(soft([(-70, -26), (70, -26), (62, 0), (-62, 0)], 12), B, o, 5); p.rr(-74, -48, 74, -24, 11, (104, 58, 40), ol((104, 58, 40)), 5)
        p.poly([(-76, -52), (76, -52), (44, -44), (26, -26), (8, -44), (-34, -46), (-50, -32), (-62, -46)], YEL, ol((220, 150, 20)), 4); p.path(spline([(-80, -56), (-50, -48), (-20, -58), (10, -48), (44, -58), (80, -52), (72, -66), (-72, -66)], True), (112, 186, 76), ol((112, 186, 76)), 4)
        D = spline([(-74, -62), (-70, -98), (-36, -124), (0, -130), (36, -124), (70, -98), (74, -62)], True); p.path(D, grad(-130, -60, light(B, .3), B), o, 5); [p.ell(a, b, 5, 3.4, (255, 240, 206), None) for a, b in ((-40, -98), (-16, -112), (12, -104), (36, -110), (50, -88), (-4, -90), (-54, -80))]

@functools.lru_cache(4)
def _viaduct(ni):
    """Sky, old house fronts, steel viaduct (rails at y 838) and the street."""
    S = (64, 62, 72) if not ni else (40, 38, 56)
    def d(p):
        p.rr(0, 0, W, H, 0, grad(0, 1200, *(((14, 14, 46), (58, 42, 98)) if ni else ((112, 180, 230), (238, 240, 232)))), None)
        if ni: r = _seed(5); [p.ell(r.random() * W, r.random() * 700, 1.5 + 2.5 * r.random(), None, WHITE, None, a=.8) for _ in range(60)]
        else: _cloud(p, 250, 330, 1.0); _cloud(p, 840, 240, .8)
        with p.at(-90, 560, .92): p.image(_altbau())
        p.rr(0, 540, W, 1300, 0, (16, 12, 44) if ni else (246, 236, 214), None, a=.62 if ni else .34)
        if ni: r = _seed(9); [p.rr(x, y, x + 34, y + 46, 3, (255, 214, 120), None, a=.85) for x, y in ((60, 640), (330, 690), (610, 650), (880, 700), (950, 640))]
        p.rr(-20, 1262, W + 20, 1380, 0, grad(1262, 1380, *(((40, 32, 66), (56, 46, 84)) if ni else ((132, 124, 136), (176, 168, 170)))), None)
        p.rr(-20, 1376, W + 20, H, 0, grad(1376, H, *(((66, 58, 92), (30, 24, 50)) if ni else ((168, 162, 164), (108, 102, 114)))), None); p.rr(-20, 1376, W + 20, 1396, 0, light(S, .45), ol(S), 4)
        r = _seed(3)
        for j in range(8):
            for i in range(-1, 12): x, y = i * 104 + (j % 2) * 52, 1412 + j * 64; c = mix((62, 54, 88), (44, 36, 68), r.random()) if ni else mix((152, 146, 150), (128, 122, 132), r.random()); p.rr(x, y, x + 98, y + 57, 12, c, dark(c, .3), 3)
        o = ol(S); lo = light(S, .28)
        # dark underside, lattice girder, big riveted arches
        p.rr(-20, 930, W + 20, 1080, 0, grad(930, 1080, dark(S, .6), dark(S, .2)), None, a=.55)
        for k in range(12): x = -40 + k * 100; p.line([(x, 936), (x + 100, 1030)], S, 13); p.line([(x + 100, 936), (x, 1030)], S, 13); p.line([(x, 936), (x + 100, 1030)], lo, 3, .5)
        p.line([(-20, 1036), (W + 20, 1036)], o, 24); p.line([(-20, 1036), (W + 20, 1036)], S, 15)
        for sd in (-1, 1):
            cx = 540 + sd * 500; A = [(cx, 1390), (cx, 1230), (cx - sd * 50, 1120), (cx - sd * 170, 1056), (cx - sd * 330, 1038)]; p.limb(A, S, 26, o, 5); p.limb([(a - 5, b) for a, b in A], lo, 4, None)
            p.rr(cx - 27, 930, cx + 27, 1390, 4, grad(930, 1390, lo, S), o, 5); p.rr(cx - 42, 1352, cx + 42, 1392, 4, S, o, 5); [p.ell(cx + q * 16, y, 4, None, lo, None) for q in (-1, 1) for y in range(950, 1350, 34)]
        p.rr(-20, 850, W + 20, 936, 0, grad(850, 936, light(S, .5), light(S, .16)), o, 6)
        for k in range(11): x = 20 + k * 106; p.rr(x - 9, 846, x + 9, 948, 2, light(S, .34), o, 4)
        [p.ell(x, 924, 3.4, None, dark(S, .2), None) for x in range(10, W, 26)]
    return layer(W, H, d)
@functools.lru_cache(2)
def _railing(ni):
    S = (64, 62, 72) if not ni else (40, 38, 56)
    def d(p):
        for x in range(0, W + 1, 27): p.line([(x, 20), (x, 92)], S, 5)
        for k in range(11): x = 20 + k * 106; p.rr(x - 6, 8, x + 6, 94, 2, light(S, .2), ol(S), 3)
        p.line([(0, 16), (W, 16)], ol(S), 14); p.line([(0, 16), (W, 16)], light(S, .3), 8)
    return layer(W, 100, d)

def _pavilion(p, x, t, sign=1.0, ni=False, cook=True, wall=True):
    """The green pavilion, 560 px wide, floor at y 1384. sign: 0 = WC, 1 = BURGER, between = the board is turning."""
    G, o = GRN, ol(GRN); old = sign < .5
    p.rr(x - 280, 1090, x + 280, 1384, 6, grad(1090, 1384, light(G, .12), dark(G, .2)), o, 6)
    p.path(soft([(x - 312, 1094), (x - 268, 1054), (x + 268, 1054), (x + 312, 1094)], 8), grad(1050, 1096, light(G, .3), G), o, 6)
    for k in range(7):                                       # arched lattice windows
        a = x - 252 + k * 74; g = spline([(a, 1158), (a + 3, 1122), (a + 30, 1106), (a + 57, 1122), (a + 60, 1158)], True); p.path(g, (255, 214, 126) if not old else (150, 170, 166), None)
        with inside(p, g): [p.line([(a + q, 1100), (a + q + 60, 1164)], o, 3) or p.line([(a + q + 60, 1100), (a + q, 1164)], o, 3) for q in (-40, -10, 20)]
        p.path(g, None, o, 4)
    if old:
        for sd, q in ((-1, "H"), (1, "D")):                       # Herren / Damen
            a = x + sd * 120; p.rr(a - 62, 1178, a + 62, 1384, 6, grad(1178, 1384, (120, 140, 132), (84, 102, 98)), o, 6); p.ell(a, 1222, 24, None, WHITE, o, 4); p.text(a, 1222, q, 32, INK); p.ell(a + 44, 1290, 7, None, (210, 200, 160), o, 3); [p.line([(a - 44, y), (a + 24, y)], dark(G, .3), 4, .6) for y in (1330, 1344, 1358)]
        p.line([(x - 20, 1210), (x - 8, 1260), (x - 18, 1300)], o, 4, .7)
    else:
        w = (x - 236, 1174, x + 236, 1300); p.rr(*w, 6, grad(1174, 1300, (255, 230, 160), (250, 180, 96)), o, 6)
        if cook:
            with inside(p, poly([(w[0], w[1]), (w[2], w[1]), (w[2], w[3]), (w[0], w[3])])):
                p.rr(x + 60, 1184, x + 226, 1206, 3, (120, 70, 40), None); [p.rr(x + 74 + 26 * i, 1158, x + 92 + 26 * i, 1184, 3, c, None) for i, c in enumerate(((220, 60, 50), (240, 190, 50), (90, 160, 80), (220, 60, 50)))]
                person(p, x - 90, 1476, .8, seed=5, t=t, legs=False, arms=(-20, 30 + 24 * math.sin(t * 7)), face="smile", cut="tee", top=(250, 250, 250), style="cap", hair=(40, 36, 44), hold=lambda q, a, b: (q.line([(a, b), (a + 34, b - 34)], (150, 150, 160), 8), q.rr(a + 20, b - 70, a + 66, b - 28, 6, (180, 180, 190), (80, 80, 90), 4)))
                person(p, x + 130, 1476, .8, seed=2, t=t + 1, legs=False, arms=(-30, -10), face="open", cut="tee", top=(250, 250, 250), talk=abs(math.sin(t * 8)))
        p.rr(x - 262, 1294, x + 262, 1318, 5, (176, 120, 70), ol((176, 120, 70)), 5); [burger(p, x + q, 1296, .46) for q in (-190, 10, 196)]
        p.glow(x, 1250, 420, (255, 206, 120), .55 if ni else .2)
    q = abs(math.cos(math.pi * clamp(sign))); q = max(.05, q)              # the board on the roof flips over
    with p.at(x, 1014, sy=q):
        c = (238, 240, 236) if old else (22, 84, 66)
        [p.rr(sd * 120 - 6, 0, sd * 120 + 6, 44, 2, (70, 68, 76), None) for sd in (-1, 1)]
        p.rr(-196, -52, 196, 52, 12, c, INK, 7); p.rr(-184, -40, 184, 40, 8, None, (60, 70, 80) if old else GOLD_, 4); p.text(0, 2, "WC" if old else "BURGERS", 74, (40, 90, 160) if old else GOLD_, max_w=330)
    if not old and ni: p.glow(x, 1014, 260, (255, 220, 140), .5)
    if wall and not old:
        p.rr(x - 300, 1318, x + 300, 1390, 4, grad(1318, 1390, light(G, .16), G), o, 6); [p.line([(x + sd * 270, 1354), (x + sd * 190, 1354)], GOLD_, 4) or p.star(x + sd * 230, 1354, 15, GOLD_, 4) for sd in (-1, 1)]; p.text(x, 1355, "SINCE 2006", 42, GOLD_)

def _train(p, lt, t0, dirn=1, ni=False):
    """The yellow U-Bahn runs over the viaduct."""
    u = prog(lt, t0, 2.4); im = ubahn_side(2); k = .5
    if 0 < u < 1:
        x = -1240 + (W + 1300) * u; p.c.save(); p.c.translate(x, 846 - 428 * k); p.c.scale(k, k); p.image(im); p.c.restore()

def kiosk(p, lt, dur, v, t, first):
    """The kiosk under the viaduct. mode "flip": WC until `flip`, then the board turns to BURGERS and a queue walks in (at: second when somebody desperate for the toilet appears) ·
    "schutz": a painter wants to paint it pink, the glass dome comes down and says no (dome, nix: seconds) · "nacht": 4 am, clubbers eating burgers under the viaduct (uhr: second when the clock strikes 4)."""
    m = v.get("mode", "flip"); ni = m == "nacht"; p.image(_viaduct(ni))
    if ni: p.ell(880, 330, 62, None, (255, 244, 206), None); p.ell(906, 314, 54, None, (20, 18, 54), None); p.glow(880, 330, 220, (255, 240, 190), .35)
    _train(p, lt, v.get("train", .1)); p.image(_railing(ni), 0, 756)
    if m == "flip":
        f = v.get("flip", 3.8); s = ease_out(prog(lt, f, .35)); _pavilion(p, 476, t, s)
        if s < .5:                                                                  # somebody in a hurry
            j = 14 * abs(math.sin(t * 13)); shadow(p, 885, 1420, 62); person(p, 885 + 5 * math.sin(t * 22), 1420 - j, 1.0, seed=11, t=t, arms=(-108, -72), face="flat", brow=-1.2, eyes_="open", look=(-.9, -.3), top=(70, 150, 200), cut="tee"); [p.ell(825 + 120 * k, 1050 + (t * 120 + 40 * k) % 70, 7, 11, (150, 214, 250), ol((110, 180, 230)), 3) for k in (0, 1)]
        for k in range(4):
            q = ease_out(prog(lt, f + .15 + .16 * k, .75))
            if q > 0: x = 660 + 122 * k + 800 * (1 - q); shadow(p, x, 1436, 56); person(p, x, 1436, .84, seed=(3, 9, 6, 1)[k], t=t + k, walk=1 - q if q < 1 else 0, flip=True, arms=(-60, -20 if k % 2 else -50), face="open" if k % 2 else "smile", eyes_="happy" if k == 1 else "open", look=(.6, -.3))
    elif m == "schutz":
        dm, nx = v.get("dome", 1.4), v.get("nix", 2.0); _pavilion(p, 540, t, 1.0)
        q = ease_back(prog(lt, dm, .4)); hit = prog(lt, dm + .15, .3)
        pink = clamp((min(lt, dm) - .35) / 1.0)
        if pink > 0:
            with inside(p, poly([(740, 1092), (820, 1092), (820, 1384), (740, 1384)])): p.rr(740, 1384 - 292 * pink, 820, 1384, 0, (255, 120, 190), None, a=.9 * (1 - ease_out(prog(lt, nx, .4))))
        px = 905 + 60 * hit; shadow(p, px, 1430, 70); up = 60 * math.sin(t * 7) if lt < dm else 0
        person(p, px, 1430, 1.05, seed=7, t=t, flip=True, arms=(-60, 30 + up * .5 if lt < dm else 74), face="smile" if lt < dm else "open", brow=0 if lt < dm else -1.4, cut="tee", top=(240, 240, 244), style="cap", hair=(250, 250, 250),
               hold=lambda z, a, b: (z.line([(a, b + 30), (a, b - 46)], (200, 160, 110), 9), z.rr(a - 34, b - 82, a + 34, b - 46, 12, (255, 120, 190), ol((255, 120, 190)), 5)))
        p.rr(px + 34, 1390, px + 84, 1436, 6, (210, 212, 220), (90, 90, 104), 5); p.ell(px + 59, 1390, 25, 8, (255, 120, 190), (150, 50, 100), 4)
        if q > 0:
            dy = -620 * (1 - min(1, q)); D = spline([(196, 1396 + dy), (190, 1120 + dy), (300, 970 + dy), (540, 936 + dy), (780, 970 + dy), (868, 1120 + dy), (862, 1396 + dy)])
            p.path(D, (190, 230, 255), None, a=.26); p.path(D, None, (226, 246, 255), 9, a=.95); p.curve([(250, 1290 + dy), (246, 1130 + dy), (326, 1024 + dy)], None, WHITE, 16, .75); p.curve([(282, 1300 + dy), (280, 1190 + dy)], None, WHITE, 9, .6); p.rr(170, 1384 + dy, 890, 1414 + dy, 10, (190, 150, 90), ol((190, 150, 90)), 6)
            if hit > 0 and hit < 1: p.glow(540, 1390, 520, WHITE, .7 * (1 - hit))
        cross(p, px - 78, 1180, 60, ease_back(prog(lt, nx, .25)))
    else:
        _pavilion(p, 540, t, 1.0, ni=True); u = v.get("uhr", 1.2); beat = abs(math.sin(t * 6.4))
        with p.at(150, 640, .1 + .9 * ease_back(prog(lt, .1, .35))):                     # station clock runs to 4 o'clock
            p.rr(-8, 78, 8, 220, 3, (60, 58, 72), None); p.ell(0, 0, 92, None, (250, 248, 240), INK, 11); [p.line([(70 * math.sin(k * math.pi / 6), -70 * math.cos(k * math.pi / 6)), (80 * math.sin(k * math.pi / 6), -80 * math.cos(k * math.pi / 6))], INK, 7 if k % 3 == 0 else 4) for k in range(12)]
            h = 4 * ease_out(prog(lt, .2, u)); a = h * math.pi / 6; b = h * 2 * math.pi; p.line([(0, 0), (44 * math.sin(a), -44 * math.cos(a))], INK, 11); p.line([(0, 0), (66 * math.sin(b), -66 * math.cos(b))], (214, 44, 50), 7); p.ell(0, 0, 9, None, INK, None)
            if lt > u + .1: p.glow(0, 0, 200, (255, 230, 140), .4)
        for k, (x, sd, st) in enumerate(((318, 1, .5), (762, 9, 1.1), (936, 6, 1.7))):
            j = 20 * abs(math.sin(t * 6.4 + st)); shadow(p, x, 1436, 64); bite = math.sin(t * 5 + st) > .2
            person(p, x, 1436 - j, .9, seed=sd, t=t + k, arms=(66 if k % 2 else -40, 44), face="open", eyes_="happy", talk=.8 if bite else .2, hold=lambda q, a, b: burger(q, a + 6, b + 4, .56), flip=k == 2)
            y = 1436 - j - 290
            if k == 1: p.rr(x - 52, y - 16, x - 4, y + 16, 9, (20, 18, 30), (255, 90, 180), 4); p.rr(x + 6, y - 16, x + 54, y + 16, 9, (20, 18, 30), (255, 90, 180), 4)
            if k == 0: p.line([(x - 30, 1436 - j - 206), (x + 28, 1436 - j - 206)], (110, 255, 120), 8)
        p.rr(0, 0, W, H, 0, (255, 90, 180) if int(t * 3) % 2 else (90, 160, 255), None, a=.03 + .04 * beat)

def amt(p, lt, dur, v, t, first):
    """Three years at a German office: the calendar flips, the paper towers grow, so does the applicant's beard; at `ok` the stamp comes down and a toilet pops up."""
    ok = v.get("ok", 2.6); n = min(2, int(3 * clamp(lt / (ok - .25)))); g = clamp(lt / (ok - .2))
    p.rr(0, 0, W, 1240, 0, grad(0, 1240, (196, 204, 190), (226, 224, 204)), None); p.rr(0, 1236, W, H, 0, grad(1236, H, (150, 122, 104), (92, 70, 74)), None); p.rr(0, 1222, W, 1246, 0, (170, 150, 130), (96, 80, 80), 4)
    for k in range(6): p.line([(k * 230 - 140 + 60, 1246), (k * 330 - 460, H)], (112, 86, 80), 4, .6)
    p.c.save(); p.c.translate(14, 1236 * .32); p.c.scale(.68, .68)
    p.rr(40, 760, 330, 1236, 6, (150, 156, 160), (76, 80, 92), 6); [(p.rr(58, 780 + 112 * j, 312, 880 + 112 * j, 4, (172, 178, 182), (92, 96, 108), 4), p.rr(150, 812 + 112 * j, 222, 832 + 112 * j, 4, (240, 238, 226), (92, 96, 108), 3)) for j in range(4)]
    p.path(spline([(186, 760), (150, 690), (120, 640), (170, 660), (186, 610), (204, 660), (256, 636), (222, 692)], True), (120, 170, 100) if n < 2 else (176, 146, 90), ol((90, 130, 80)), 5); p.rr(150, 716, 222, 764, 6, (190, 100, 70), ol((190, 100, 70)), 5); p.c.restore()       # office plant withers
    # calendar
    wob = 6 * math.sin(lt * 30) * math.exp(-6 * ((lt * 3 / (ok - .25)) % 1))
    with p.at(556, 905, .66, rot=wob): p.rr(-128, -112, 128, 124, 12, (0, 0, 0), None, a=.25, blur=12); p.rr(-128, -120, 128, 116, 12, (252, 250, 242), (90, 84, 96), 6); p.rr(-128, -120, 128, -58, 12, (214, 50, 50), (110, 24, 30), 5); [p.ell(q, -120, 9, None, (90, 84, 96), None) for q in (-60, 60)]; p.text(0, -89, "YEAR", 42, WHITE); p.text(0, 28, str(n + 1), 150, INK)
    if n == 2: cobweb(p, 1080, 640, 190, -1, 1)
    # clerk behind the desk
    st = lt - ok; arm = 76 if st < 0 else 76 - 96 * ease_out(prog(lt, ok, .12)); person(p, 720, 1400, 1.12, seed=12, t=t if st > -.3 else t * .4, legs=False, arms=(-40, arm if lt > ok - .4 else -10), flip=True, face="flat" if st < .1 else "smile", eyes_="open", glasses=True, cut="shirt", top=(120, 140, 170), style="bald",
        hold=(lambda q, a, b: (q.rr(a - 12, b - 6, a + 12, b + 34, 5, (120, 70, 50), INK, 4), q.rr(a - 32, b + 30, a + 32, b + 52, 5, (190, 40, 46), INK, 4))) if lt > ok - .4 else None)
    p.rr(400, 1250, 1060, 1286, 6, (178, 124, 80), ol((178, 124, 80)), 6); p.rr(430, 1286, 1030, 1430, 0, grad(1286, 1430, (160, 106, 70), (118, 76, 58)), ol((150, 100, 70)), 6)
    r = _seed(4)
    for x, m, d0 in ((944, 17, 0), (1022, 12, .1)):                                      # towers of forms
        for k in range(int(m * clamp(g * 1.15 - d0))): q = r.random(); xx = x + 14 * (q - .5) + k * .5 * math.sin(t * 2); y = 1248 - k * 24; p.rr(xx - 50, y - 24, xx + 50, y, 3, mix((255, 252, 240), (232, 214, 170), q), (140, 124, 110), 3); p.line([(xx - 38, y - 12), (xx + 18, y - 12)], (150, 150, 170), 3)
    if st > .1:                                                                          # what it was all about
        q = ease_back(prog(lt, ok + .1, .3))
        with p.at(545, 1252, q): p.rr(-42, -170, 42, -96, 8, WHITE, (110, 120, 140), 6); p.path(spline([(-54, -92), (54, -92), (44, -48), (22, -30), (24, 0), (-24, 0), (-22, -30), (-44, -48)], True), grad(-92, 0, WHITE, (206, 216, 230)), (110, 120, 140), 6); p.ell(0, -94, 58, 15, (232, 238, 246), (110, 120, 140), 6); p.rr(16, -160, 34, -150, 3, (170, 180, 196), None)
        for k in range(7): a = k * math.pi / 6; rr = 110 + 40 * prog(lt, ok + .1, .4); p.star(545 + rr * math.cos(a), 1170 - rr * math.sin(a), 15, YEL)
    # applicant: beard grows with the years
    shadow(p, 470 - 90, 1424, 80); fx = 380; person(p, fx, 1424, 1.14, seed=3, t=t, arms=(-60, -20 if st < 0 else -58), face="flat" if st < .1 else "open", brow=-.8 if st < 0 else 0, look=(.8, 0), cut="shirt", top=(190, 70, 60), style="short", beard=False, hair=(90, 60, 46), glasses=False)
    L = 118 * clamp(g * 1.1 - .12)
    if L > 8:
        y = 1424 - 318 * 1.14 + 34; q = spline([(fx - 60, y - 34), (fx - 58, y + 20), (fx - 34, y + 30 + L * .7), (fx + 4 * math.sin(t * 3), y + 38 + L), (fx + 34, y + 30 + L * .7), (fx + 58, y + 20), (fx + 60, y - 34), (fx + 30, y - 4), (fx, y - 10), (fx - 30, y - 4)], True); c = mix((90, 60, 46), (170, 160, 156), g); p.path(q, c, ol(c), 5); [p.curve([(fx + a, y + 16), (fx + a * .7, y + 20 + L * .8)], None, light(c, .25), 3.5, .7) for a in (-26, 0, 26)]
        p.ell(fx + 2, y + 6, 13, 6 if st < .1 else 15, (120, 40, 50), ol((120, 40, 50)), 3)
    if 0 <= st < .3: p.glow(620, 1240, 260, WHITE, .7 * (1 - st / .3))

SETS = {"kiosk": kiosk, "amt": amt}
def _ev_kiosk(v, d, f):
    m = v.get("mode", "flip")
    if m == "flip": return [(v.get("flip", 3.8), "whoosh"), (v.get("flip", 3.8) + .3, "pop")]
    if m == "schutz": return [(v.get("dome", 1.4), "whoosh"), (v.get("dome", 1.4) + .2, "thud"), (v.get("nix", 2.0), "boing")]
    return [(v.get("uhr", 1.2), "clack")]
EVENTS = {"kiosk": _ev_kiosk, "amt": lambda v, d, f: [(k * (v.get("ok", 2.6) - .25) / 3, "clack") for k in (1, 2)] + [(v.get("ok", 2.6) + .05, "thud"), (v.get("ok", 2.6) + .15, "pop")]}
