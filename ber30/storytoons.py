"""Little films (31 Dec 2026, Gabriel: "milloris molt els dibuixos"). The rule for every set here: a camera that is never straight on, people with real
proportions (figures.py) lit by the lamps of the scene (llum.py), Bärli INSIDE the picture as an actor, and a joke with a beginning and an end:
davant = facing the bouncer, seen over his shoulder · vago6 = the U-Bahn at 6 am, ravers and people going to work · spaeti = the corner shop in the rain · doner = the döner counter from very close.
Scenes with Bärli in the drawing need `"bear": false` on the story scene, so he isn't pasted on top a second time. Invented places and people."""
import functools, math, random
import numpy as np
import skia
from .common import W, H, clamp, ease_out, ease_back, prog
from .toonkit import *
from .toonparts import *
from . import decor, mascot, fx
from .figures import figure, who, part, taper, d2
from .llum import lit, record, shadow as cast, beam, smoke, bokeh, sparks, silhouette, grade

R = random.Random
def _k(lt, a, d=.5): return smooth(prog(lt, a, d))
def _bump(lt, a, d=.4): u = (lt - a) / d; return math.sin(math.pi * u) if 0 < u < 1 else 0.0
def _beat(t, k=0.0): return abs(math.sin(t * 6.6 + k))
def fig(p, x, y, s, L, pose, view, t, amb, ka=.35, rims=(), shade=None, blur=0, a=1.0, fade=None, **k):
    """A figure lit by the scene."""
    q = s; b = (x - 230 * q, y - 520 * q, x + 230 * q, y + (250 if 'sit' in str(pose) else 60) * q); lit(p, lambda z: figure(z, x, y, s, L, pose, view, t=t, **k), b, amb=amb, ka=ka, rims=rims, shade=shade, blur=blur, a=a, fade=fade)

# ------------------------------------------------------------------ Bärli as an actor
@functools.lru_cache(64)
def _bear(size, eyes, arms, look, mouth, brows, wear, hat, prop, t):
    im = mascot.draw_bear(size, mouth=mouth, arms=arms, look=look, brows=brows, eyes=eyes, wear=wear, prop=prop, outline=False, t=t)
    if hat: im = fx.outfit(im, hat, size)
    a = np.ascontiguousarray(np.array(im)); return skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType, copy=True)
def bear(p, x, y, size, eyes="normal", arms=(215, -35), look=(0, 0), mouth=0.0, brows=0.0, wear="party", hat=None, prop=None, t=0.0, rot=0.0, sq=0.0, amb=(90, 60, 130), ka=.25, rims=(), shade=None, sh=.5):
    """Bärli standing on (x, y), in the light of the scene. sq: squash (+) / stretch (-)."""
    q = lambda z: round(z, 1); im = _bear(int(size), eyes, (round(arms[0] / 3) * 3, round(arms[1] / 3) * 3), (q(look[0]), q(look[1])), q(mouth), q(brows), wear, hat, prop, round(t * 6) / 6 if prop else 0.0)
    w, h = im.width(), im.height(); foot = h * .5 + .60 * size          # the soles, measured on the sprite
    if sh: p.ell(x, y, size * .42, size * .075, (8, 4, 20), None, a=sh, blur=9)
    p.c.save(); p.c.translate(x, y); p.c.rotate(rot); p.c.scale(1 + .10 * sq, 1 - .12 * sq)
    lit(p, lambda z: z.image(im, -w / 2, -foot), (-w / 2, -foot, w / 2, h - foot), amb=amb, ka=ka, rims=rims, shade=shade); p.c.restore()

def snow(p, t, n=70, seed=2, wind=40, a=.85, y1=H):
    r = R(seed)
    for k in range(n): z = .4 + r.random(); x, y = (r.random() * W + 30 * math.sin(t + k) + t * wind * z) % W, (r.random() * y1 + t * 190 * z) % y1; p.ell(x, y, 2 + 4 * z, None, WHITE, None, a=a, blur=.8 + 3 * (z > 1.2))
def breath(p, x, y, t, k=0.0, s=1.0, dx=1):
    """A cloud of breath in the cold."""
    u = (t * .42 + k) % 1
    if u < .7: v = u / .7; [p.ell(x + dx * (12 + 60 * v + 14 * j) * s, y - (4 + 22 * v + 7 * j) * s, (9 + 24 * v - 3 * j) * s, None, (226, 232, 255), None, a=.30 * math.sin(math.pi * v), blur=8 * s) for j in range(3)]

# ------------------------------------------------------------------ 1. facing the bouncer
@functools.lru_cache(1)
def _carrer():
    """A yard at night: old factory walls running away to a street lamp, wet ground, fences."""
    def d(p):
        r = R(4); vx, vy = 330, 1010
        p.rr(0, 0, W, H, 0, grad(0, 1100, (16, 14, 44), (46, 40, 92), (120, 92, 140)), None)
        for k in range(50): p.ell(r.random() * W, r.random() * 620, 1.3 + 2 * r.random(), None, WHITE, None, a=.6 * r.random())
        for x0, x1, h, c in ((120, 260, 250, (40, 34, 74)), (250, 400, 190, (48, 40, 84)), (380, 520, 280, (38, 32, 72))): p.rr(x0, vy - h, x1, vy + 40, 0, c, None); [p.rr(x0 + 18 + 32 * i, vy - h + 24 + 40 * j, x0 + 34 + 32 * i, vy - h + 46 + 40 * j, 2, (255, 206, 120), None, a=.75 if r.random() < .4 else .08) for i in range(4) for j in range(4)]
        tw = (300, vy - 620); p.line([(tw[0], tw[1]), (tw[0], vy - 200)], (60, 52, 100), 9); p.line([(tw[0], tw[1] - 90), (tw[0], tw[1])], (60, 52, 100), 4); p.ell(tw[0], tw[1] + 60, 24, None, (78, 68, 120), None); p.ell(tw[0], tw[1] - 88, 5, None, (255, 70, 70), None); p.glow(tw[0], tw[1] - 88, 46, (255, 70, 70), .7)
        P = lambda x, y, z: (vx + (x - vx) * z, vy + (y - vy) * z)          # z 1 = near, 0 = far
        for sd, x0 in ((-1, -260), (1, 1500)):
            top, bot = -260, 1560; q = [P(x0, top, 1), P(x0, top, .16), P(x0, bot, .16), P(x0, bot, 1)]; c = (98, 58, 74) if sd < 0 else (84, 56, 84)
            p.poly(q, grad(0, W, *((dark(c, .1), light(c, .1)) if sd < 0 else (light(c, .1), dark(c, .45))), x=True), INK, 6)
            for j in range(46):          # bricks in perspective
                y = top + (bot - top) * j / 46; p.line([P(x0, y, 1), P(x0, y, .16)], dark(c, .4), 3.4, .55)
                for i in range(22):
                    z = .16 + .84 * ((i + .5 * (j % 2)) / 22) ** 1.7; z2 = min(1, z * 1.075)
                    p.line([P(x0, y, z), P(x0, y + (bot - top) / 46, z)], dark(c, .4), 3 * z + .6, .5)
                    if r.random() < .16: y2 = y + (bot - top) / 46; p.poly([P(x0, y, z), P(x0, y, z2), P(x0, y2, z2), P(x0, y2, z)], (light(c, .22) if r.random() < .5 else dark(c, .3)), None, a=.55)
            for i, z in enumerate((.24, .34, .5, .76)):          # tall factory windows
                z2 = z * 1.24; W4 = [P(x0, 160, z), P(x0, 160, z2), P(x0, 900, z2), P(x0, 900, z)]; on = (i + (sd > 0)) % 2 == 0; p.poly(W4, grad(0, 1000, (255, 120, 190), (150, 60, 180)) if on else (30, 26, 58), INK, 5)
                for u in (.25, .5, .75): y = 160 + 740 * u; p.line([P(x0, y, z), P(x0, y, z2)], INK, 4)
                zm = (z + z2) / 2; p.line([P(x0, 160, zm), P(x0, 900, zm)], INK, 4)
        p.poly([P(-260, 1560, 1), P(-260, 1560, .16), P(1500, 1560, .16), P(1500, 1560, 1), (W, H), (0, H)], grad(1060, H, (96, 78, 128), (44, 38, 78)), None)
        for j in range(18):
            z = .17 + .83 * (j / 17) ** 1.8; p.line([P(-400, 1560, z), P(1700, 1560, z)], (30, 26, 58), 1.5 + 5 * z, .7)
            for i in range(30): x = -400 + 72 * i + 36 * (j % 2); z2 = .17 + .83 * (min(17, j + 1) / 17) ** 1.8; p.line([P(x, 1560, z), P(x, 1560, z2)], (30, 26, 58), 1 + 4 * z, .55)
        for x, y, rx in ((250, 1330, 170), (560, 1500, 260), (120, 1660, 190)): p.ell(x, y, rx, rx * .16, (170, 140, 210), None, a=.42, blur=5); p.ell(x - 10, y - 3, rx * .7, rx * .07, (255, 200, 170), None, a=.35, blur=4)
    return layer(W, H, d)
BOSS = dict(skin=(232, 184, 146), hair=(70, 54, 48), style="buzz", cut="coat", top=(26, 24, 36), sleeve=1, legs=(24, 22, 32), bottom="slim", shoe=(20, 18, 26), tall=1.0, wide=1.34, beard=True, lips=None, glasses=False, earring=False, iris=(80, 60, 40), seed=9, hat="beanie", hatc=(34, 32, 46))
def davant(p, lt, dur, v, t, first):
    """Facing the bouncer, seen over the bouncer's shoulder: Bärli and two friends look up, the queue disappears in the fog behind. at: second of the verdict · veu: "no" (finger wags, faces fall) | "si" (thumb up, confetti) | None (only the wait) · diu: word on the verdict sign · hora: clock text on the wall lamp."""
    at = v.get("at", dur * .62); vd = v.get("veu", "no"); q = _k(lt, at, .35) if vd else 0; no = vd == "no"; beat = _beat(t)
    neonc = mix((255, 60, 150), (150, 80, 255), .5 + .5 * math.sin(t * 1.1)); cam = 14 * math.sin(t * .5)
    p.c.save(); p.c.translate(cam * .3, 0); p.c.scale(1.02, 1.02); p.image(_carrer(), -10, 0); p.c.restore()
    p.glow(330, 842, 420, (255, 190, 120), .85); p.line([(330, 842), (330, 1060)], (24, 20, 40), 7); p.ell(330, 838, 20, 12, (255, 240, 210), None)          # street lamp behind the queue
    smoke(p, (0, 700, W, 1260), (210, 180, 230), .55, t, (26, -4), 2.4, 3)
    # the queue in the fog, far to near
    for k in range(11):
        z = k / 10; x = 352 + (150 * math.sin(k * 1.9)) * (.25 + z) - 70 * z; y = 1100 + 190 * z ** 1.3; s = .50 + .52 * z; po = ["phone", "stand", "talk", "stand", "drink", "stand"][k % 6]
        L = who(k + 30, cut=["puffer", "coat", "jacket", "hoodie"][k % 4]); L["tall"] = 1.0
        if k % 3 == 0: L.update(hat="beanie", hatc=[(214, 90, 90), (80, 150, 170), (230, 180, 80)][k % 3])
        p.ell(x, y, 46 * s, 9 * s, (10, 6, 26), None, a=.5, blur=5); fig(p, x + 3 * math.sin(t * 1.3 + k), y, s, L, po, "front" if k % 3 else "q", t, (92, 74, 140), .62 - .22 * z, [((255, 206, 150), 0, -5, .9)], k=k * 1.3, face="flat"); breath(p, x, y - 340 * s, t, k * .37, s, 1 if k % 2 else -1)
    smoke(p, (0, 900, W, 1420), (190, 160, 220), .42, t, (-34, -3), 2.2, 6)
    # the three in front
    tense = 2.0 * math.sin(t * 34) * (1 - q) * _k(lt, at - 1.1, .5)
    door = neonc; key = [(door, 9, -5, .75 + .2 * beat), ((255, 206, 150), -4, -7, .7)]; shd = ((24, 14, 60), -14, 2, .5); am = (86, 56, 132)
    A = who(5, skin=(156, 104, 72), hair=(34, 30, 42), style="afro", cut="puffer", top=(232, 176, 60), legs=(40, 38, 56), bottom="slim", beard=False, lips=(170, 50, 70), glasses=False, earring=True, tall=1.0, wide=1.0)
    B = who(7, skin=(255, 216, 182), hair=(222, 120, 170), style="fade", cut="coat", top=(62, 116, 122), under=(30, 28, 40), legs=(36, 34, 46), bottom="slim", beard=False, lips=None, glasses=True, earring=True, tall=1.04, wide=1.0)
    fa, fb = ("flat", "flat") if q < .5 else (("sad", "o") if no else ("open", "open")); ea, eb = ("open", "wide") if q < .5 else (("closed", "wide") if no else ("happy", "happy"))
    pa = "stand" if q < .5 else (dict(lean=6, head=16, an=(24, 150), af=(-8, -14), ln=(4, 0), lf=(-6, -4)) if no else "hands_up"); pb = "stand" if q < .5 or no else "hands_up"
    for x, y, L, po, f, e, k in ((148, 1590, A, pa, fa, ea, 0), (560, 1560, B, pb, fb, eb, 2)):
        p.ell(x, y, 110, 20, (8, 4, 20), None, a=.6, blur=10); fig(p, x + (tense if k else 0), y, 1.66, L, po, "q" if not k else "front", t, am, .30, key, shd, face=f, eyes=e, look=.9 if not k else .5, talk=.5 + .5 * math.sin(t * 13), k=k); breath(p, x + 30, y - 545, t, k * .31, 1.5)
    # Bärli between them, looking up
    bx, by = 356, 1604; up = -42 * abs(math.sin((lt - at) * 7)) * (1 - prog(lt, at + 1.6, .5)) if q > 0 and not no else 0
    ey, ar, sq = ("normal", (214, -34), 0) if q < .5 else (("sad", (238, -58), .5 * (1 - _k(lt, at + .5, .4))) if no else ("star", (140, 40), 0))
    bear(p, bx + tense, by + up, 262, ey, ar, (.75, -.9), 0 if q < .5 else .25 if no else .6, .5 if q < .5 else 0, t=t, sq=sq, amb=am, ka=.20, rims=key, shade=((24, 14, 60), -16, 2, .4), hat="beanie")
    if q < .5:          # a drop of sweat although it's freezing
        u = (t * .7) % 1; dy = 70 * u * u; p.path(spline([(bx - 96, by - 300 + dy), (bx - 84, by - 278 + dy), (bx - 96, by - 266 + dy), (bx - 108, by - 278 + dy)], True), (150, 220, 255), (60, 110, 190), 3, a=1 - u ** 4)
    if q > 0 and not no: r = R(5); [p.star(100 + 600 * r.random(), 700 + 900 * ((r.random() + (lt - at) * .5) % 1), 9 + 9 * r.random(), NEON[k % 5]) for k in range(34)]
    # the bouncer: a wall of black coat
    br = 1 + .008 * math.sin(t * 1.7); wag = 16 * math.sin((lt - at) * 13) * (1 - prog(lt, at + 1.0, .4)) if q else 0; hd = (8 * math.sin((lt - at) * 9) * (1 - prog(lt, at + 1.1, .3)) if no else 6 * abs(math.sin((lt - at) * 7)) * (1 - prog(lt, at + .9, .3))) if q else 3 * math.sin(t * .8)
    af = (-9 - 73 * q, -10 - (158 + wag) * q)
    def hnd(z, x, y, b):
        if q <= .3: return
        sk = BOSS["skin"]
        with z.at(x, y, 1, rot=-b):
            if no:          # the flat hand: stop
                for j, (fx_, fy, L_) in enumerate(((-11, 4, 25), (-4, 7, 30), (4, 7, 29), (11, 4, 23))): z.limb([(fx_ * .8, -2), (fx_ * 1.25, fy + L_)], sk, 6.4, ol(sk), 1.9)
                z.limb([(12, -10), (21, 0), (24, 11)], sk, 7, ol(sk), 1.9); part(z, spline([(-13, -14), (12, -14), (15, 2), (12, 12), (-12, 12), (-15, 0)], True), sk, 1.9); [z.curve([(j - 3, -3), (j, -6), (j + 3, -3)], None, ol(sk), 1.5, .6) for j in (-9, -2, 5)]
            else: z.limb([(9, -14), (18, 2 - 0)], sk, 9, ol(sk), 2); z.limb([(18, 2), (16, 20)], sk, 9, ol(sk), 2)
    def boss(z):
        def ex(w, J):
            nx, ny = J["neck"]; sk = BOSS["skin"]
            with w.at(*J["head"], 1, rot=J["ha"]):
                part(w, spline([(-37, -11), (-34, 12), (-24, 34), (0, 42), (24, 34), (34, 12), (37, -11), (0, -14)], True), sk, 2); w.path(spline([(-34, -10), (-30, 10), (-14, 20), (14, 20), (30, 10), (34, -10)], True), (70, 54, 48), None, a=.35, blur=5); [w.curve([(-16, 27 + 8 * j), (0, 30 + 8 * j), (16, 27 + 8 * j)], None, dark(sk, .45), 2.2, .7) for j in range(2)]
            w.curve([(nx - 46, ny - 34), (nx - 54, ny - 14), (nx - 44, ny + 4), (nx - 50, ny + 22)], None, (236, 236, 240), 3.4); w.ell(nx - 41, ny - 38, 5, 7, (40, 38, 50), INK, 2)
            for j in range(2): w.curve([(nx - 21, ny - 9 + 9 * j), (nx, ny - 4 + 9 * j), (nx + 21, ny - 9 + 9 * j)], None, dark(BOSS["skin"], .45), 2.6, .8)
            w.path(spline([(nx - 34, ny + 10), (nx, ny - 2), (nx + 34, ny + 10), (nx + 30, ny + 22), (nx, ny + 14), (nx - 30, ny + 22)], True), (40, 37, 54), INK, 2.6); w.line([(nx, ny + 22), (nx, ny + 128)], (12, 10, 20), 2.6, .8)
            w.text(nx, ny + 52, "CREW", 25, (226, 222, 236), "anton", a=.92)
        figure(z, 930, 2330, 4.05 * br, BOSS, dict(lean=0, head=hd * .6, an=(12, 6), af=af, ln=(4, 0), lf=(-4, 0)), "back", t=t, hold_f=hnd, extra=ex)
    p.ell(860, 1500, 330, 480, (6, 3, 18), None, a=.35, blur=60)
    lit(p, boss, (100, 380, 1400, 1960), amb=(30, 20, 60), ka=.42, rims=[((255, 190, 130), -7, -5, .9), (door, 10, -3, .8 + .2 * beat)], shade=((6, 4, 20), 26, 6, .55))
    if v.get("diu") and q > 0: board(p, 372, 668, v["diu"], 1.15, (232, 60, 60) if no else (80, 200, 120), WHITE, ease_back(prog(lt, at + .12, .35)), -4)
    snow(p, t, 60, 3, -36); grade(p, (150, 80, 200), .16)

# ------------------------------------------------------------------ 2. the U-Bahn at six in the morning
VX, VY = 540, 850
def _q(x, y, z): return (VX + (x - VX) * z, VY + (y - VY) * z)
WL, WR, CE, FL = -190, 1270, -190, 1800          # the car's cross-section at z = 1 (nearest)
WIN = [(.98, 1.7), (.60, .84), (.40, .52), (.285, .35)]          # windows between the doors, as depths
def _winpoly(sd, z0, z1): x = WL if sd < 0 else WR; return soft([_q(x, 330, z0), _q(x, 330, z1), _q(x, 1010, z1), _q(x, 1010, z0)], 26 * z1)
@functools.lru_cache(1)
def _vago():
    """Inside a Berlin U-Bahn car, looking down the whole train: light grey walls, dark speckled benches along both sides, yellow poles. The windows are holes."""
    def d(p):
        zf = .13; r = R(8); Q = _q
        p.poly([Q(WL, CE, 2), Q(WR, CE, 2), Q(WR, CE, zf), Q(WL, CE, zf)], grad(0, 760, (196, 202, 212), (232, 236, 240)), None)          # ceiling
        p.poly([Q(WL, FL, 2), Q(WR, FL, 2), Q(WR, FL, zf), Q(WL, FL, zf)], grad(960, H, (96, 92, 98), (66, 62, 72)), None)          # floor
        for k in range(240): z = zf + (1.35 - zf) * r.random() ** 1.6; x, y = Q(WL + (WR - WL) * r.random(), FL, z); p.ell(x, y, 3.4 * z, 1.5 * z, (186, 182, 190) if k % 2 else (40, 38, 48), None, a=.5)
        for sd, x in ((-1, WL), (1, WR)):
            p.poly([Q(x, CE, 2), Q(x, CE, zf), Q(x, FL, zf), Q(x, FL, 2)], grad(0, W, *(((214, 218, 226), (166, 172, 188)) if sd < 0 else ((168, 172, 190), (222, 224, 230))), x=True), None)
            p.poly([Q(x, CE, 2), Q(x, CE, zf), Q(x + sd * -170, CE, zf), Q(x + sd * -170, CE, 2)], (150, 156, 172), None); p.poly([Q(x - sd * 170, CE, 2), Q(x - sd * 170, CE, zf), Q(x - sd * 250, CE, zf), Q(x - sd * 250, CE, 2)], (255, 255, 250), None)          # light strips
            for z0, z1 in ((.86, .96), (.54, .585), (.365, .39), (.255, .275)):          # wall panels between window and door
                pass
            for z0, z1 in ((.845, .975), (.53, .595), (.355, .395)): p.poly([Q(x, CE + 210, z0), Q(x, CE + 210, z1), Q(x, FL, z1), Q(x, FL, z0)], grad(0, W, (236, 238, 242), (206, 210, 220), x=True) if sd < 0 else grad(0, W, (200, 204, 216), (238, 240, 244), x=True), (120, 124, 142), 3)
            for z0, z1 in WIN: w = _winpoly(sd, z0, z1); p.c.drawPath(w, p.paint((40, 40, 54), w=26 * z1)); p.c.drawPath(w, p.paint((0, 0, 0), mode="Clear"))
            for z in (.91, .56, .375): a = Q(x, 470, z); b = 34 * z; p.rr(a[0] - b * .32, a[1] - b, a[0] + b * .32, a[1] + b, 3, (40, 92, 170), None); p.ell(a[0], a[1] - b * .45, b * .16, None, WHITE, None); p.rr(a[0] - b * .14, a[1] - b * .2, a[0] + b * .14, a[1] + b * .5, 2, WHITE, None)
        # the far end: gangway after gangway
        for z in (.30, .23, .175, .13): a, b = Q(WL + 120, CE + 90, z), Q(WR - 120, FL, z); g = [(a[0], b[1]), (a[0], a[1]), (b[0], a[1]), (b[0], b[1])]; p.line(g, (120, 126, 146), 34 * z); p.line(g, (236, 238, 242), 14 * z); p.line([(a[0], b[1]), (b[0], b[1])], (50, 48, 58), 8 * z)
        a, b = Q(WL + 140, CE + 100, .13), Q(WR - 140, FL, .13); p.rr(a[0], a[1], b[0], b[1], 4, grad(a[1], b[1], (196, 200, 214), (110, 110, 128)), None); p.line([(VX, b[1]), (VX, a[1] + 20)], (150, 154, 170), 3)
        # benches
        for sd, x in ((-1, WL), (1, WR)):
            for z0, z1 in ((.965, 1.9), (.585, .85), (.385, .535), (.28, .36)):
                for part_, (xa, ya, xb, yb) in (("back", (x + 0, 1030, x, 1330)), ("seat", (x, 1330, x - sd * 330, 1352)), ("front", (x - sd * 330, 1352, x - sd * 300, 1470))):
                    g = [Q(xa, ya, z0), Q(xa, ya, z1), Q(xb, yb, z1), Q(xb, yb, z0)]; p.poly(g, (44, 40, 52) if part_ != "front" else (30, 27, 38), INK, 4)
                    if part_ == "front": continue
                    n = max(1, round((z1 - z0) / (.13 * z1))) if z1 < 1.5 else 4
                    for i in range(n):          # one speckled cushion per seat
                        u0, u1 = z0 + (z1 - z0) * (i + .07) / n, z0 + (z1 - z0) * (i + .93) / n; f = .10
                        c = [Q(xa + (xb - xa) * f, ya + (yb - ya) * f, u0), Q(xa + (xb - xa) * f, ya + (yb - ya) * f, u1), Q(xa + (xb - xa) * (1 - f), ya + (yb - ya) * (1 - f), u1), Q(xa + (xb - xa) * (1 - f), ya + (yb - ya) * (1 - f), u0)]; cu = soft(c, 9 * u1); p.path(cu, (70, 44, 72), (24, 20, 32), 3)
                        with inside(p, cu):
                            for _ in range(130): h, j = r.random(), r.random(); m = u0 + (u1 - u0) * h; a = Q(xa + (xb - xa) * j, ya + (yb - ya) * j, m); p.ell(a[0], a[1], 4.2 * m, 2.4 * m, [(232, 96, 150), (150, 90, 170), (96, 130, 200), (40, 30, 50)][_ % 4], None, a=.85)
        for y in (0,):          # grab rails along the ceiling
            for sd in (-1, 1): x = 540 + sd * 330; p.line([Q(x, 30, 2), Q(x, 30, .16)], (150, 104, 10), 18); p.line([Q(x, 30, 2), Q(x, 30, .16)], (255, 204, 30), 11)
    return layer(W, H, d)
def _pal(p, sd, z):
    """A yellow pole, bent at the bottom towards the bench."""
    x = 540 + sd * 330; pts = [_q(x, 30, z), _q(x, 900, z), _q(x, 1200, z), _q(x + sd * 40, 1400, z), _q(x + sd * 120, 1500, z)]; d = spline(pts); w = 34 * z
    p.c.drawPath(d, p.paint((120, 82, 8), w=w + 7 * z)); p.c.drawPath(d, p.paint((250, 196, 20), w=w)); p.c.save(); p.c.translate(-w * .2, 0); p.c.drawPath(d, p.paint((255, 240, 160), .9, w=w * .2)); p.c.restore()
def _strap(p, x, z, ang, col=(34, 32, 42)):
    a = _q(x, 30, z)
    with p.at(*a, z, rot=ang): p.line([(0, 0), (0, 96)], (90, 88, 100), 15); p.rr(-11, -12, 11, 26, 5, (52, 50, 62), INK, 3); p.path(spline([(0, 92), (-44, 176), (-30, 214), (30, 214), (44, 176)], True), None, INK, 24); p.path(spline([(0, 92), (-44, 176), (-30, 214), (30, 214), (44, 176)], True), None, col, 15); p.curve([(-38, 170), (-26, 206), (20, 208)], None, (120, 118, 134), 3, .8)
def vago6(p, lt, dur, v, t, first):
    """The U-Bahn at 6 am, seen down the whole train. Left: ravers who come from the party, asleep. Right: people on their way to work. Bärli sleeps hanging from a strap. alba: second the train comes out of the tunnel: sunlight floods in and every raver gets sunglasses at once · hora: text on the ceiling display (default "06:12") · control: second everybody on the right turns out to be a ticket inspector and holds up a badge (diu = sign, default "TICKETS, PLEASE")."""
    ct = v.get("control"); cq = _k(lt, ct, .3) if ct is not None else 0
    al = v.get("alba"); d = _k(lt, al, .55) if al is not None else 0; tun = 1 - d; sway = math.sin(t * 2.3) * 3.2 + math.sin(t * 5.1) * 1.1; jolt = 3 * math.sin(t * 21) * (.4 + .6 * abs(math.sin(t * 2.1)))
    # outside
    for sd in (-1, 1):
        for i, (z0, z1) in enumerate(WIN):
            with inside(p, _winpoly(sd, z0, z1)):
                p.rr(0, 0, W, H, 0, grad(300, 1000, mix((14, 12, 30), (255, 168, 120), d), mix((26, 22, 46), (255, 222, 160), d)), None)
                if tun > 0:          # tunnel lamps rushing past, cables
                    for k in range(5): u = (t * 1.5 + k / 5) % 1; z = .14 * (13 ** u); a, b = _q(WL - 90 if sd < 0 else WR + 90, 520, z), _q(WL - 90 if sd < 0 else WR + 90, 520, z * 1.16); p.line([a, b], (255, 236, 190), 20 * z, tun); p.line([a, b], (255, 214, 130), 70 * z, .35 * tun, 12)
                    for y in (640, 700, 790): p.line([_q(WL - 60 if sd < 0 else WR + 60, y + 10 * math.sin(t * 9 + i), z0), _q(WL - 60 if sd < 0 else WR + 60, y + 10 * math.sin(t * 9 + i + 1), z1)], (70, 62, 96), 5 * z1, tun)
                if d > 0:          # the city at sunrise
                    if sd > 0: s_ = _q(WR + 700, 640, z0 * .8 + .1); p.glow(s_[0], s_[1], 330, (255, 250, 210), d)
                    for k in range(9): u = (t * .22 + k / 9 + (.05 if sd > 0 else 0)) % 1; z = .15 * (12 ** u); h = [330, 210, 280, 380, 250][(k * 2) % 5]; x = WL - 420 if sd < 0 else WR + 420; c = mix((150, 84, 110), (214, 126, 120), u); p.poly([_q(x, 1010 - h * 1.4, z), _q(x, 1010 - h * 1.4, z * 1.22), _q(x, 1200, z * 1.22), _q(x, 1200, z)], c, None, a=d); [p.poly([_q(x, 1010 - h * 1.4 + 60 + 90 * j, z * (1.03 + .06 * m)), _q(x, 1010 - h * 1.4 + 60 + 90 * j, z * (1.06 + .06 * m)), _q(x, 1010 - h * 1.4 + 110 + 90 * j, z * (1.06 + .06 * m)), _q(x, 1010 - h * 1.4 + 110 + 90 * j, z * (1.03 + .06 * m))], (255, 232, 170), None, a=.7 * d) for j in range(4) for m in range(3)]
                q = [_q(WL if sd < 0 else WR, 330, z0), _q(WL if sd < 0 else WR, 1010, z1)]; p.line([(q[0][0] - 40, q[0][1] + 500), (q[0][0] + 80, q[0][1] - 40)], WHITE, 34 * z1, .10)
    p.c.save(); p.c.translate(540, 900); p.c.rotate(sway * .16); p.c.translate(-540, -900 + jolt * .4); p.c.scale(1.0, 1.0); p.image(_vago(), 0, 0)
    # display
    a, b = _q(540 - 250, 60, .42), _q(540 + 250, 190, .42); p.rr(a[0], a[1], b[0], b[1], 6, (18, 16, 26), (70, 72, 90), 4); p.text(540, (a[1] + b[1]) / 2, v.get("hora", "06:12"), 40, (255, 190, 60)); p.glow(540, (a[1] + b[1]) / 2, 90, (255, 180, 60), .4)
    # people, far to near
    am = mix((96, 104, 150), (255, 176, 120), d); key = [((235, 242, 255), 0, -7, .55 * tun + .1)] + ([((255, 226, 150), 9, -4, .95 * d)] if d > 0 else []); keyR = [((235, 242, 255), 0, -7, .55 * tun + .1)] + ([((255, 200, 130), 8, -5, .9 * d)] if d > 0 else []); shd = ((40, 24, 70), -12, 4, .45)
    on = d > .75; nod = 12 * max(0, math.sin(t * 1.5)) ** 2
    def cup(z, x, y, b): z.poly([(x - 9, y - 22), (x + 9, y - 22), (x + 7, y + 8), (x - 7, y + 8)], (244, 240, 230), INK, 2.4); z.rr(x - 10, y - 26, x + 10, y - 21, 2, (120, 74, 50), INK, 2)
    def news(z, x, y, b): z.poly([(x - 4, y - 46), (x + 52, y - 52), (x + 54, y + 16), (x - 2, y + 20)], (238, 234, 222), INK, 2.6); [z.line([(x + 6, y - 34 + 11 * j), (x + 44, y - 38 + 11 * j)], (120, 116, 124), 3) for j in range(5)]; z.rr(x + 6, y - 20, x + 26, y, 1, (160, 150, 150), None)
    def lap(z, x, y, b): z.poly([(x - 34, y + 6), (x + 16, y + 6), (x + 14, y + 12), (x - 36, y + 12)], (170, 176, 190), INK, 2.4); z.poly([(x + 14, y + 8), (x + 34, y - 34), (x + 38, y - 33), (x + 19, y + 10)], (120, 126, 146), INK, 2.4); z.glow(x + 4, y - 20, 50, (150, 210, 255), .5)
    def badge(z, x, y, b):
        q_ = z.at(x, y, 1.55); q_.__enter__(); x = y = 0; z.poly([(x - 24, y - 46), (x + 16, y - 50), (x + 19, y + 8), (x - 21, y + 12)], (250, 206, 40), INK, 3); z.ell(x - 3, y - 30, 8, None, (232, 184, 146), INK, 2); z.rr(x - 15, y - 17, x + 10, y - 12, 1, INK, None); z.rr(x - 15, y - 8, x + 6, y - 4, 1, INK, None); z.glow(x, y - 20, 70, (255, 230, 120), .8 * cq); q_.__exit__()
    slp = dict(sit=True, lean=-9 + 1.4 * math.sin(t * 1.3), head=30 + nod, an=(16, 62), af=(26, 72), ln=(84, 8), lf=(78, -4)); snr = dict(sit=True, lean=-14, head=-26 + 2 * math.sin(t * 1.4), an=(14, 58), af=(26, 72), ln=(80, 16), lf=(74, 2)); wake = dict(sit=True, lean=-8, head=-6 + 4 * math.sin(t * 2), an=(20, 70), af=(30, 76), ln=(84, 6), lf=(78, -4))
    left = [(.31, dict(cut="sequin", top=(90, 200, 210), style="pony", hair=(222, 120, 170)), slp), (.42, dict(cut="tank", top=(40, 38, 52), style="buzz", hair=(60, 48, 44), beard=True, skin=(156, 104, 72)), snr), (.64, dict(cut="vest", top=(210, 240, 70), under=(30, 28, 40), style="curly", hair=(120, 190, 120), skin=(255, 216, 182)), slp), (.84, dict(cut="sequin", top=(255, 90, 170), style="bun", hair=(236, 224, 200), skin=(208, 150, 110), lips=(200, 50, 110), beard=False, earring=True, hat="party", hatc=(110, 90, 220)), snr)]
    right = [(.31, dict(cut="jacket", top=(60, 72, 110), style="short"), "sit", None), (.42, dict(cut="vest", top=(255, 140, 40), style="short", hat="beanie", hatc=(50, 60, 90), beard=True, skin=(208, 150, 110)), "sit", cup), (.64, dict(cut="coat", top=(150, 104, 78), style="bob", hair=(178, 72, 44), lips=(170, 60, 70), beard=False, glasses=True, skin=(242, 192, 152)), dict(sit=True, lean=3, head=10, an=(34, 104), af=(40, 104), ln=(86, 4), lf=(80, -6)), lap), (.84, dict(cut="jacket", top=(54, 92, 104), under=(236, 232, 224), style="fade", hair=(190, 190, 202), glasses=True, beard=True, skin=(255, 216, 182)), dict(sit=True, lean=-2, head=4, an=(44, 112), af=(50, 118), ln=(86, 4), lf=(80, -6)), news)]
    for i in range(4):
        z, k, po = left[i]; hx, hy = _q(WL + (150 if i < 3 else 215), 1322, z); L = who(i + 40, **dict(dict(bottom="slim", legs=(44, 40, 60), glasses=False), **k)); L["tall"] = 1.0; aw = d > .6 or cq > .3 + .12 * i; L["shades"] = on
        fig(p, hx, hy, 2.05 * z, L, wake if aw else po, "side", t, am, .30, key, shd, face=("o" if cq else "flat") if aw else "snore", eyes="closed" if not aw else "wide", k=i)
        if not aw and i >= 2:
            u = (t * .45 + i * .4) % 1; p.text(hx + (90 + 60 * u) * z, hy - (520 + 150 * u) * z, "Z", (44 + 50 * u) * z, WHITE, "mont", a=math.sin(math.pi * u), out=(40, 30, 80), ow=8 * z)
        z, k, po, h = right[i]; hx, hy = _q(WR - (150 if i < 3 else 195), 1322, z); L = who(i + 60, **dict(dict(bottom="slim", legs=(52, 56, 78)), **k)); L["tall"] = 1.0
        if ct is not None and lt > ct + .10 * (3 - i): u = ease_back(prog(lt, ct + .10 * (3 - i), .3)); h = badge; po = dict(sit=True, lean=4, head=-4, an=(20 + 66 * u, 60 + 62 * u), af=(20, 60), ln=(86, 4), lf=(80, -6))
        fig(p, hx, hy, 2.05 * z, L, po, "side", t, am, .30, keyR, ((40, 24, 70), 12, 4, .45), flip=True, face="flat", look=.6 if on else 0, k=i + 2, hold=h)
        for sd in (-1, 1): _pal(p, sd, [.36, .535, .85, 1.12][i]) if i < 3 else None
        for sd in (-1, 1):
            for m in range(2): zz = [.30, .42, .62, .92][i] * (1 + .13 * m); (sd, i, m) != (1, 2, 1) and _strap(p, 540 + sd * 330, zz, sway * 3.4 + 3 * math.sin(t * 3 + m + i))
    # Bärli, too short for the strap and too tired to care
    r = R(12)
    for k in range(46): z = .3 + 1.1 * r.random() ** .8; a = _q(150 + 780 * r.random(), FL, z); q = p.at(*a, z, rot=360 * r.random(), sy=.5); q.__enter__(); p.rr(-9, -5, 9, 5, 1, NEON[k % 5], None, a=.7); q.__exit__()          # last night's confetti
    bxx = 560 + 230 * math.sin(t * .9); p.ell(bxx, 1640, 96, 15, (10, 6, 20), None, a=.4, blur=8)          # the empty bottle that rolls from side to side
    with p.at(bxx, 1622, 1): p.path(soft([(-92, -21), (20, -21), (44, -10), (92, -9), (92, 9), (44, 10), (20, 21), (-92, 21)], 9), (120, 78, 40), INK, 4); p.rr(-64, -21, -8, 21, 0, (238, 226, 196), None); p.star(-36, 8 * math.sin(bxx / 18), 10, (214, 60, 50)); p.line([(-84, -12), (80, -4)], (255, 230, 180), 4, .5); p.rr(86, -11, 98, 11, 3, (226, 190, 90), INK, 3)
    ax, ay = _q(690, 30, .80); an = sway * 2.4; Ln = 640 + 26 * math.sin(t * 5.1) + 10 * jolt / 3          # a strap that has stretched like chewing gum
    p.ell(540 + an * 8, 1470, 105, 17, (10, 6, 20), None, a=.45, blur=10); p.c.save(); p.c.translate(ax, ay); p.c.rotate(an); p.poly([(-9, 0), (9, 0), (4.5, Ln * .5), (9, Ln), (-9, Ln), (-4.5, Ln * .5)], (74, 72, 86), INK, 4); p.rr(-13, -14, 13, 30, 5, (52, 50, 62), INK, 4)
    lp = spline([(0, Ln - 4), (-34, Ln + 58), (-22, Ln + 88), (22, Ln + 88), (34, Ln + 58)], True); p.path(lp, None, INK, 22); p.path(lp, None, (52, 50, 62), 14)
    e = "shock" if cq > .4 else "sleepy" if d < .6 else "cool"; bear(p, -118, Ln + 338, 236, e, (228, 56), (0, 0), .15 if d < .6 else 0, 0, "party", None, None, t, rot=-an * .6, amb=am, ka=.16, rims=[((255, 246, 230), 0, -6, .5)] + ([((255, 226, 150), 9, -4, .9 * d)] if d else []), shade=((40, 24, 70), -12, 4, .35), sh=0); p.c.restore()
    p.c.restore()
    if cq: board(p, 540, 742, v.get("diu", "TICKETS, PLEASE"), 1.0, (250, 206, 40), INK, ease_back(prog(lt, ct + .3, .35)), -3, w=290)
    if d > 0:          # shafts of sun across the car
        for k, (x, y) in enumerate(((1100, 520), (1000, 640), (860, 700))): beam(p, x, y, 148 + 3 * k, 1150, 26, 120 - 24 * k, (255, 214, 140), .55 * d, 14)
        fl = _bump(lt, al, .8); p.rr(0, 0, W, H, 0, (255, 240, 200), None, a=.55 * fl); grade(p, (255, 170, 90), .30 * d)
        r = R(3); [p.ell((r.random() * W + 18 * t * (k % 3 - 1)) % W, (500 + 900 * r.random() - 14 * t) % 1500, 2 + 2.5 * r.random(), None, (255, 244, 200), None, a=.6 * d) for k in range(40)]
    if tun > 0: u = (t * 1.5) % 1; p.rr(0, 0, W, H, 0, (255, 236, 190), None, a=.07 * tun * math.sin(math.pi * u)); grade(p, (90, 110, 190), .22 * tun)

# ------------------------------------------------------------------ 3. the corner shop in the rain
SHOP = (196, 48, 52)
@functools.lru_cache(4)
def _botiga(nom, tancat):
    """A Berlin corner house at night with a Späti on the ground floor: red sign, fridges, shelves of bottles, crates, beer bench. Next to it a closed shop with its shutter down."""
    def d(p):
        r = R(11); wall = (150, 104, 92); G = 1330
        p.rr(0, 0, W, G, 0, grad(0, G, dark(wall, .62), dark(wall, .28)), None)
        decor.stains(p, 0, 0, W, 640, dark(wall, .4), 18, 3)
        for j in range(3):          # old stucco windows upstairs
            for i, x in enumerate((40, 330, 620)):
                y = 60 + 330 * j - 260; 
                if y > 430: continue
                on = (i, j) in ((0, 1), (2, 2)); p.rr(x - 18, y - 30, x + 218, y - 6, 4, dark(wall, .12), INK, 5); p.rr(x, y, x + 200, y + 250, 4, grad(y, y + 250, (255, 214, 130), (236, 150, 80)) if on else grad(y, y + 250, (40, 42, 78), (26, 26, 54)), INK, 7); p.line([(x + 100, y), (x + 100, y + 250)], dark(wall, .2), 9); p.line([(x, y + 80), (x + 200, y + 80)], dark(wall, .2), 9)
                if on: p.poly([(x + 4, y + 4), (x + 52, y + 4), (x + 30, y + 246), (x + 4, y + 246)], (250, 236, 210), None, a=.6)
                p.rr(x - 14, y + 250, x + 214, y + 268, 3, dark(wall, .05), INK, 5)
        for k in range(24): x, y = r.random() * W, 480 + 140 * r.random(); decor.tag(p, x, y, .5 + .4 * r.random(), [(240, 240, 250), (90, 220, 200), (240, 90, 150), (30, 28, 44)][k % 4], k, .5) if k % 4 == 0 else None
        # the shop: sign, awning, two windows and the door
        X0, X1 = 40, 838
        p.rr(X0, 656, X1, 812, 6, grad(656, 812, light(SHOP, .1), dark(SHOP, .25)), INK, 7); p.rr(X0 + 12, 668, X1 - 12, 800, 4, None, (255, 214, 90), 5)
        for w0, w1 in ((60, 330), (560, 820)):
            p.rr(w0, 872, w1, 1236, 5, grad(872, 1236, (255, 232, 170), (248, 180, 96)), INK, 8)
            with inside(p, skia.Path().addRect(skia.Rect.MakeLTRB(w0, 872, w1, 1236))):
                for j in range(4): y = 962 + 88 * j; p.rr(w0, y, w1, y + 9, 0, (120, 76, 50), None); p.rr(w0, y + 9, w1, y + 26, 0, (70, 40, 40), None, a=.35, blur=5); decor.bottles(p, w0 + 6, y, w1 - w0 - 12, 9, j * 3 + w0)
            p.poly([(w0 + 20, 1232), (w0 + 110, 876), (w0 + 150, 876), (w0 + 60, 1232)], WHITE, None, a=.14); p.rr(w0, 1236, w1, G, 0, (40, 62, 116), INK, 7); decor.stickers(p, w0 + 8, 1246, w1 - 8, G - 8, 22, int(w0), (40, 62, 116))
        for k, (x, y, tx, c) in enumerate(((104, 1150, "EIS", (90, 200, 230)), (742, 1146, "KAFFEE", (250, 200, 70)), (752, 906, "24h", (255, 90, 90)))): p.rr(x - 38, y - 24, x + 48, y + 24, 6, c, INK, 4); p.text(x + 5, y, tx, 32, INK, max_w=74)
        p.rr(346, 850, 544, G, 0, grad(850, G, (255, 240, 200), (255, 206, 140)), INK, 8)
        with inside(p, skia.Path().addRect(skia.Rect.MakeLTRB(350, 850, 540, G))):          # inside: fridges with blue light, counter
            for i, x in enumerate((350, 414, 478)): p.rr(x, 880, x + 62, 1130, 3, grad(880, 1130, (196, 240, 255), (120, 200, 240)), (60, 80, 110), 4); [decor.bottles(p, x + 3, 946 + 60 * j, 54, 4, i * 5 + j) for j in range(4)]; [p.line([(x, 948 + 60 * j), (x + 62, 948 + 60 * j)], (240, 250, 255), 4) for j in range(4)]
        x = 862          # neighbour with the shutter down
        p.rr(x, 700, W + 20, 806, 4, (92, 96, 110), INK, 6); p.text(x + 118, 752, "BÄCKEREI", 46, (170, 172, 186), max_w=196); p.rr(x, 850, W + 20, G, 0, (104, 108, 124), INK, 7); [p.line([(x, 850 + 26 * k), (W, 850 + 26 * k)], (70, 72, 90), 5) for k in range(1, 19)]; decor.tag(p, x + 100, 1010, 1.3, (110, 230, 190), 5); decor.tag(p, x + 130, 1110, 1.0, (250, 110, 160), 9)
        if tancat:
            with p.at(x + 112, 1262, 1, rot=-4): p.rr(-82, -52, 82, 52, 6, (250, 246, 232), INK, 5); p.text(0, -20, "SUNDAY", 34, (210, 50, 50)); p.text(0, 22, "CLOSED", 40, INK)
        p.rr(0, G, W, G + 26, 0, (120, 116, 136), INK, 5)
        for k in range(13): p.line([(k * 90 - 20, G), (k * 90 - 20, G + 26)], INK, 3, .5)
    return layer(W, 1360, d)
def _xarxa(p, x, y, n, col, k=0):
    """A stack of beer crates."""
    for j in range(n):
        c = col[(j + k) % len(col)]; y1 = y - 74 * j; p.rr(x - 74, y1 - 72, x + 74, y1, 7, grad(y1 - 72, y1, light(c, .12), dark(c, .2)), INK, 6)
        [p.rr(x - 62 + 44 * i, y1 - 52, x - 26 + 44 * i, y1 - 18, 6, dark(c, .55), None) for i in range(3)]; p.line([(x - 66, y1 - 62), (x + 66, y1 - 62)], light(c, .5), 4, .7)
    y1 = y - 74 * n
    for i in range(6): xx = x - 58 + 23 * i; p.rr(xx - 8, y1 - 26, xx + 8, y1, 4, (92, 60, 36), INK, 3); p.rr(xx - 7, y1 - 31, xx + 7, y1 - 24, 2, (226, 190, 90), INK, 2)
def rain(p, t, n=130, a=.45, y1=1700, seed=1):
    r = R(seed)
    for k in range(n):
        z = .4 + .8 * r.random(); x, y = (r.random() * (W + 300) - t * 260 * z) % (W + 300) - 40, (r.random() * y1 + t * 2100 * z) % y1; L_ = 60 * z; p.line([(x, y), (x - 8 * z, y + L_)], (206, 220, 255), 1.2 + 2.2 * z, a * z)
def cat(p, x, y, s, t, c=(38, 34, 48)):
    """A cat sitting, tail flicking."""
    with p.at(x, y, s):
        tl = 16 * math.sin(t * 2.2); p.limb([(34, -10), (72, -8), (86, -40 + tl), (72 + tl * .5, -66)], c, 13, ol(c), 3); part(p, spline([(-30, 0), (-34, -44), (-16, -84), (14, -84), (36, -44), (38, 0)], True), c, 2.6); part(p, spline([(-34, -92), (-30, -120), (0, -128), (30, -120), (34, -92), (0, -66)], True), c, 2.6)
        for sd in (-1, 1): p.poly([(sd * 32, -108), (sd * 30, -144), (sd * 8, -124)], c, ol(c), 3); p.ell(sd * 13, -99, 7, 8 if (t * .4) % 1 > .05 else 1, (240, 214, 90), None); p.ell(sd * 13, -99, 2.4, 7, INK, None)
        p.ell(0, -88, 3.4, 2.4, (240, 150, 160), None); [p.line([(sd * 8, -86), (sd * 34, -88 + 5 * j)], WHITE, 1.4, .7) for sd in (-1, 1) for j in (-1, 1)]
def spaeti(p, lt, dur, v, t, first):
    """A Späti on a rainy night, the only light in the street. Bärli sits on a beer crate next to the shop cat; upstairs somebody lowers a basket on a rope and pulls up a bottle. nom: sign (default "SPÄTKAUF") · preu: price tag that pops up at `at` · tancat: True = the bakery next door says SUNDAY CLOSED · cistella: second the basket starts to go down (default .4)."""
    G = 1356; pr = _k(lt, v.get("at", 1.2), .35) if v.get("preu") else 0; bz = .86 + .14 * (math.sin(t * 31) > -.4 or math.sin(t * 2.1) < .8)
    p.image(_botiga(v.get("nom", "SPÄTKAUF"), bool(v.get("tancat"))), 0, 0); p.text(439, 736, v.get("nom", "SPÄTKAUF"), 118, mix((160, 120, 40), (255, 226, 90), bz), out=(96, 20, 30), ow=12, max_w=720); p.glow(439, 736, 560, (255, 90, 80), .34 * bz, ry=190)
    p.rr(0, G, W, H, 0, grad(G, H, (58, 54, 88), (26, 24, 50)), None); 
    for j in range(8): y = G + 10 + 9 * j * j; p.line([(0, y), (W, y)], (30, 28, 54), 3 + .5 * j, .8); [p.line([(540 + (i * 96 + 48 * (j % 2)) * (1 + .16 * j), y), (540 + (i * 96 + 48 * (j % 2)) * (1 + .16 * (j + 1)), G + 10 + 9 * (j + 1) ** 2)], (30, 28, 54), 3, .7) for i in range(-8, 9)]
    for x0, x1, c in ((60, 330, (255, 196, 110)), (346, 544, (255, 224, 170)), (560, 820, (255, 196, 110))): p.path(poly([(x0, G), (x1, G), (x1 + (x1 - 440) * .5, H), (x0 + (x0 - 440) * .5, H)]), grad(G, 1760, (*c, 190), (*c, 0)), None, a=.55, blur=14, mode="Screen")
    warm = [((255, 206, 130), 0, -5, .5)]
    # the shopkeeper in the door
    L = who(4, skin=(208, 150, 110), hair=(60, 54, 62), style="short", cut="knit", top=(70, 120, 110), sleeve=1, legs=(50, 50, 70), bottom="slim", beard=True, lips=None, glasses=True, earring=False, tall=1.0, wide=1.12)
    b0 = v.get("cistella", .4); dn = _k(lt, b0, 1.0); up = _k(lt, b0 + 2.1, 1.2); by = 610 + 470 * dn - 470 * up; give = _bump(lt, b0 + .9, 1.0)
    fig(p, 446, 1352, 1.10, L, dict(lean=2 + 6 * give, an=(20 + 66 * give, 40 + 60 * give), af=(-8, -20), ln=(5, 0), lf=(-5, 0), head=3 * math.sin(t)), "front", t, (255, 200, 130), .16, [((190, 236, 255), 0, -6, .7)], ((60, 24, 50), -8, 4, .4), face="smile", look=.8)
    p.path(poly([(30, 812), (848, 812), (878, 872), (8, 872)]), (44, 40, 66), INK, 6)          # awning
    for k in range(11): x0, x1 = 30 + 74.4 * k, 30 + 74.4 * (k + 1); a0, a1 = 8 + 79 * k, 8 + 79 * (k + 1); p.path(poly([(x0, 812), (x1, 812), (a1, 872), (a0, 872)]), (226, 220, 214) if k % 2 else SHOP, INK, 3); p.path(spline([(a0, 872), (a0 + 6, 894), ((a0 + a1) / 2, 902), (a1 - 6, 894), (a1, 872)]), (226, 220, 214) if k % 2 else SHOP, INK, 3)
    for k in range(12): u = (t * 1.3 + k * .37) % 1; p.ell(20 + 76 * k, 904 + 420 * u * u, 3, 8, (200, 224, 255), None, a=.8)          # water dripping from it
    for k in range(14): c = NEON[k % 5]; x, y = 60 + 58 * k, 846 + 16 * math.sin(k * 1.3); p.ell(x, y, 7, 9, light(c, .4), None); p.glow(x, y, 42, c, .5 + .3 * math.sin(t * 3 + k * 2))
    # upstairs: basket on a rope
    wx = 946; p.rr(wx - 84, 392, wx + 90, 612, 4, grad(392, 612, (255, 214, 130), (240, 150, 84)), INK, 7); U = who(12, skin=(255, 216, 182), hair=(120, 74, 62), style="bun", cut="tee", top=(120, 150, 210), glasses=False, beard=False, lips=(190, 60, 70), tall=1.0, wide=1.0)
    with inside(p, skia.Path().addRect(skia.Rect.MakeLTRB(wx - 84, 392, wx + 90, 606))): fig(p, wx, 850, .98, U, dict(lean=0, head=10, an=(20, 96), af=(-24, -100), ln=(4, 0), lf=(-4, 0)), "front", t, (255, 180, 110), .2, [((255, 230, 160), 0, -5, .7)], face="open" if up > 0 else "smile", eyes="happy" if up > 0 else "open", talk=.3)
    p.rr(wx - 104, 606, wx + 110, 626, 3, (120, 84, 80), INK, 5); sw_ = 14 * math.sin(t * 2.4) * (dn - up); bx = wx - 30 + sw_ - 0; p.line([(wx - 30, 604), (bx, by)], (232, 214, 170), 5)
    if by > 640:
        p.curve([(bx - 42, by + 60), (bx - 34, by + 12), (bx, by - 4), (bx + 34, by + 12), (bx + 42, by + 60)], None, (150, 100, 56), 7)
        if lt > b0 + 1.95: p.rr(bx - 13, by + 6, bx + 13, by + 70, 6, (96, 62, 36), INK, 4); p.rr(bx - 7, by - 24, bx + 7, by + 10, 3, (96, 62, 36), INK, 4); p.rr(bx - 13, by + 26, bx + 13, by + 50, 0, (240, 230, 200), None)
        else: p.rr(bx - 24, by + 34, bx + 20, by + 62, 2, (120, 190, 140), INK, 3); p.text(bx - 2, by + 48, "€5", 20, WHITE)
        p.path(soft([(bx - 52, by + 58), (bx + 52, by + 58), (bx + 42, by + 112), (bx - 42, by + 112)], 9), (206, 150, 88), INK, 5); [p.line([(bx - 46, by + 72 + 13 * j), (bx + 46, by + 72 + 13 * j)], (140, 92, 50), 4, .8) for j in range(3)]
    u = (lt - b0 - 1.35) / .6          # the bottle flies into it
    if 0 < u < 1:
        x, y = 560 + (bx - 560) * u, 1090 + (by + 40 - 1090) * u - 4 * 170 * u * (1 - u)
        with p.at(x, y, 1.15, rot=400 * u): p.rr(-13, -22, 13, 34, 6, (110, 72, 40), INK, 4); p.rr(-6, -46, 6, -18, 3, (110, 72, 40), INK, 4); p.rr(-13, -4, 13, 18, 0, (240, 230, 200), None)
    # crates, bench, Bärli and the cat
    _xarxa(p, 770, 1420, 3, ((60, 120, 190), (214, 70, 60), (70, 150, 90))); _xarxa(p, 640, 1440, 1, ((230, 170, 50),)); cat(p, 640, 1340, .86, t)
    am = (110, 70, 120); key = [((255, 200, 120), 3, -8, .95), ((255, 110, 100), 8, -2, .4)]; shd = ((26, 16, 60), 6, 14, .5)
    p.ell(214, 1476, 250, 24, (8, 4, 20), None, a=.6, blur=12); _xarxa(p, 206, 1468, 2, ((214, 70, 60), (230, 170, 50))); bob = 3 * math.sin(t * 3)
    bear(p, 206, 1392 + bob * .3, 250, "star" if pr else "yum", (224, 50 + 6 * math.sin(t * 3)), (.6, -.5), .7 if pr else .2, 0, "hoodie", "beanie", "coffee", t, rot=2 * math.sin(t * 1.5), amb=am, ka=.14, rims=key, shade=shd, sh=0)
    if v.get("preu"): board(p, 488, 1262, v["preu"], .84, (255, 226, 90), INK, ease_back(prog(lt, v.get("at", 1.2), .35)), -5, w=176)
    # puddles and rain
    r = R(6)
    for k in range(26): u = (t * 1.7 + r.random()) % 1; x, y = r.random() * W, 1390 + 420 * r.random(); p.ell(x, y, 34 * u, 9 * u, None, (210, 224, 255), 3, a=.7 * (1 - u))
    # somebody hurries past in front of the camera
    wp = v.get("passa", 1.0); u = (lt - wp) / 1.9
    if 0 < u < 1:
        x = -340 + 1760 * u; M = who(21, cut="coat", top=(36, 34, 56), legs=(24, 22, 38), style="short", hair=(30, 26, 36)); 
        def um(z, x_, y_, b): z.line([(x_, y_), (x_ - 4, y_ - 150)], INK, 6); z.path(spline([(x_ - 118, y_ - 132), (x_ - 80, y_ - 200), (x_ - 4, y_ - 226), (x_ + 72, y_ - 200), (x_ + 110, y_ - 132), (x_ + 50, y_ - 146), (x_ - 4, y_ - 138), (x_ - 58, y_ - 146)], True), (60, 40, 90), INK, 5)
        P_ = dict(__import__("ber30.figures", fromlist=["POSES"]).POSES("walk", t)); P_["an"] = (30, 120)
        lit(p, lambda z: figure(z, x, 2230, 2.7, M, P_, "side", t=t, hold=um), (x - 700, 500, x + 700, 2300), amb=(24, 18, 50), ka=.62, rims=[((255, 190, 110), 0, -7, .8)], blur=5)
    rain(p, t); grade(p, (90, 80, 200), .16)

# ------------------------------------------------------------------ 4. the döner, from very close
def _ma(p, x, y, s, rot, sk, sleeve, flip=False, grip=True):
    """A big hand seen from the back, coming from below. (x, y) = the knuckles."""
    with p.at(x, y, s, rot=rot, sx=-1 if flip else 1):
        part(p, taper([(10, 40), (30, 190), (60, 420)], (120, 128, 180)), sk, 4); part(p, taper([(38, 210), (80, 520)], (190, 260), end=False, start=False), sleeve, 5); p.line([(-60, 236), (130, 196)], light(sleeve, .25), 16, .8)
        part(p, spline([(-78, -6), (-60, -44), (0, -58), (62, -40), (80, 10), (70, 80), (10, 104), (-62, 84)], True), sk, 4)
        [p.curve([(a - 12, -26), (a, -34), (a + 12, -26)], None, ol(sk), 3, .5) for a in (-46, -12, 24, 54)]; [p.curve([(a, 10), (a * .7 + 4, 52)], None, dark(sk, .3), 3, .35) for a in (-30, 2, 34)]
def _dits(p, x, y, s, rot, sk, flip=False):
    """The four fingers that close over something, from the front."""
    with p.at(x, y, s, rot=rot, sx=-1 if flip else 1):
        for j, (a, b, l) in enumerate(((0, -60, 118), (8, -20, 128), (6, 20, 120), (-2, 58, 100))):
            part(p, taper([(-30, b), (l * .5, b - 6), (l, b + 4)], (42, 40, 32)), sk, 3.6); p.path(spline([(l - 8, b - 9), (l + 9, b - 5), (l + 9, b + 9), (l - 8, b + 12)], True), light(sk, .5), ol(sk), 2.2); p.curve([(l * .42, b - 17), (l * .46, b - 4), (l * .42, b + 10)], None, dark(sk, .35), 2.6, .5)
def _spit(p, x, y0, y1, r0, r1, t, cut=0.0):
    """The rotating meat: a cone of scales that really turns. cut: how much has been sliced off the visible side."""
    p.rr(x - 9, y0 - 90, x + 9, y1 + 90, 4, grad(x - 9, x + 9, (230, 234, 240), (120, 126, 140), x=True), INK, 4); C = (176, 96, 48)
    RR = lambda u: (r0 + (r1 - r0) * u) * (1 - .10 * abs(2 * u - 1) ** 3)
    body = poly([(x - RR(k / 20), y0 + (y1 - y0) * k / 20) for k in range(21)] + [(x + RR(k / 20), y0 + (y1 - y0) * k / 20) for k in range(20, -1, -1)]); p.path(body, grad(x - r0, x + r0, (255, 170, 84), (184, 98, 50), (104, 50, 36), x=True), INK, 7)
    with inside(p, body):
        r = R(4)
        for k in range(330):
            u = r.random(); th = (r.random() * math.tau + t * .8) % math.tau; c = math.cos(th)
            if c < .02: continue
            a = RR(u); xx = x + a * math.sin(th); yy = y0 + (y1 - y0) * u; w = (24 + 34 * r.random()) * c + 3; q = r.random(); lit_ = .5 - .5 * math.sin(th); col = mix(mix((122, 58, 36), (226, 142, 74), q), (255, 190, 100), .5 * lit_); col = dark(col, .42 * (1 - lit_))
            p.path(spline([(xx - w, yy), (xx - w * .4, yy - 8 - 5 * q), (xx + w * .7, yy - 5), (xx + w, yy + 3), (xx, yy + 9 + 4 * q)], True), col, dark(col, .4), 2.4, .95)
            if q > .62: p.line([(xx - w * .5, yy - 4), (xx + w * .3, yy - 5)], (255, 226, 160), 3, .5 * c)
        for k in range(9): u = (t * .22 + k / 9) % 1; xx = x + RR(u) * math.sin(k * 2.2 + t * .8); p.ell(xx, y0 + (y1 - y0) * u, 4, 9, (255, 220, 140), None, a=.7)          # fat running down
    p.rr(x - r1 - 16, y1 - 4, x + r1 + 16, y1 + 22, 8, (190, 196, 208), INK, 6); p.rr(x - r0 + 20, y0 - 20, x + r0 - 20, y0 + 2, 8, (190, 196, 208), INK, 6); q = p.at(x, y0 - 30); q.__enter__(); p.ell(0, 0, 34, 28, (214, 60, 46), INK, 5); p.ell(-10, -8, 9, 6, (255, 190, 170), None, a=.8); p.curve([(-8, -26), (0, -34), (10, -27)], None, (70, 130, 60), 7); q.__exit__()
@functools.lru_cache(1)
def _parada():
    """Behind the counter at night: tiles, menu lights, steel hood, glowing grill."""
    def d(p):
        r = R(9); p.rr(0, 0, W, H, 0, grad(0, H, (40, 30, 62), (96, 52, 60)), None)
        for j in range(24):
            for i in range(14): x, y = i * 84 - 42 * (j % 2), j * 58; q = mix((38, 84, 104), (70, 128, 140), r.random()); p.rr(x + 3, y + 3, x + 81, y + 55, 5, q, None); p.line([(x + 8, y + 9), (x + 70, y + 9)], light(q, .4), 3, .5)
        p.rr(0, 0, W, 1400, 0, grad(0, 1400, (10, 8, 30, 210), (10, 8, 30, 60)), None)
        for k, (x, c) in enumerate(((560, (255, 226, 160)), (770, (255, 210, 130)), (980, (255, 226, 160)))): p.rr(x - 90, 660, x + 90, 800, 6, light(c, .1), INK, 6); [p.rr(x - 74, 676 + 28 * j, x - 74 + [90, 110, 76, 100][(j + k) % 4], 688 + 28 * j, 3, (120, 60, 50), None) for j in range(4)]; [p.rr(x + 40, 676 + 28 * j, x + 74, 688 + 28 * j, 3, (200, 50, 50), None) for j in range(4)]; p.glow(x, 730, 260, c, .4)
        for y0, c in ((0, (150, 156, 172)),): p.poly([(-20, 470), (470, 470), (430, 590), (-20, 590)], grad(470, 590, light(c, .2), dark(c, .35)), INK, 7)
        p.rr(-20, 590, 66, 1290, 6, (60, 30, 40), INK, 7); [p.rr(-10, 612 + 84 * j, 56, 676 + 84 * j, 8, grad(612, 1290, (255, 214, 110), (255, 104, 40)), None) for j in range(8)]
        p.rr(-20, 1290, 480, 1350, 6, (168, 174, 190), INK, 6)
    return layer(W, H, d)
def _fulla(p, x, y, w, a, c):
    with p.at(x, y, 1, rot=a): p.path(spline([(-w, 6), (-w * .8, -12), (-w * .3, -8), (0, -18), (w * .4, -8), (w * .8, -14), (w, 4), (w * .3, 14), (-w * .4, 12)], True), c, ol(c), 2.6); p.curve([(-w * .7, 2), (0, -3), (w * .7, 1)], None, light(c, .4), 2.6, .7)
def doner(p, lt, dur, v, t, first):
    """A döner made in front of your eyes, from very close: the spit turns, the knife slices, the bread fills up in layers. Bärli's eyes over the counter. omple: seconds of the layers [meat, salad, tomato, sauce] · abans / ara: old price crossed out, new price at `at` · cara: Bärli's face from `at` on (default "yum")."""
    f = v.get("omple") or [dur * .16, dur * .30, dur * .42, dur * .56]; at = v.get("at", dur * .72); p.image(_parada(), 0, 0); g = .82 + .18 * math.sin(t * 7) * math.sin(t * 3.1); p.glow(20, 940, 620, (255, 120, 40), .85 * g)
    warm = [((255, 170, 80), -9, -3, .9)]; sh = ((40, 16, 50), -14, 6, .45); am = (170, 90, 80)
    for k in range(5): u = (t * .22 + k / 5) % 1; p.ell(250 + 70 * math.sin(t * .8 + k * 2) + 60 * u, 620 - 330 * u, 60 + 80 * u, None, (255, 226, 210), None, a=.16 * math.sin(math.pi * u), blur=26)
    _spit(p, 236, 640, 1240, 152, 92, t)
    # Bärli behind the counter
    pr = lt >= at; ex = v.get("cara", "yum") if pr else ("star" if lt > f[1] else "normal"); hop = -16 * abs(math.sin(t * 5)) if pr else 0; bear(p, 800, 1392 + hop, 330, ex, (150, 30) if pr and ex != "shock" else (206, -26), (-.8 if lt < f[1] else -.2, .4), .15 if ex == "normal" else .5, .2, "puffer", None, None, t, amb=(255, 170, 100), ka=.14, rims=[((255, 160, 80), -8, -3, .8), ((255, 230, 180), 3, -8, .5)], shade=((40, 16, 50), -14, 4, .35), sh=0)
    # steel counter with little boxes of salad
    p.poly([(0, 1262), (W, 1262), (W, H), (0, H)], grad(1262, 1700, (206, 210, 222), (110, 112, 134), (54, 48, 78)), INK, 7); p.line([(0, 1276), (W, 1276)], WHITE, 6, .8); r = R(2)
    for k, c in enumerate(((120, 176, 80), (214, 66, 54), (238, 236, 226), (170, 70, 130))):
        x = 596 + 128 * k; p.rr(x - 58, 1300, x + 58, 1372, 10, (90, 94, 112), INK, 5); d = skia.Path().addRoundRect(skia.Rect.MakeLTRB(x - 48, 1288, x + 48, 1362), 10, 10)
        with inside(p, d): p.rr(x - 48, 1300, x + 48, 1364, 0, dark(c, .3), None); [_fulla(p, x - 44 + 88 * r.random(), 1306 + 50 * r.random(), 17, 360 * r.random(), mix(dark(c, .1), light(c, .3), r.random())) for _ in range(24)]
    # the knife: long blade sliding up and down the meat, slices fall
    ku = .5 - .5 * math.cos(t * 5.2); wk = 1 - _k(lt, f[1] - .1, .4); ky = 790 + 270 * ku; kx = 404 + 260 * (1 - wk)
    if wk > .02:
        with p.at(kx, ky - 40 * (1 - wk), 1, rot=-7 + 5 * math.cos(t * 5.2) + 30 * (1 - wk)):
            p.path(soft([(-24, -350), (8, -300), (12, 60), (-16, 60)], 6), grad(-24, 12, (255, 255, 255), (150, 160, 180), x=True), INK, 5); p.line([(-14, -300), (-9, 40)], (255, 200, 130), 5, .8); p.rr(-24, 56, 22, 196, 12, (46, 36, 50), INK, 5); [p.ell(-1, 86 + 40 * j, 5, None, (220, 214, 200), INK, 2) for j in range(3)]
        lit(p, lambda z: (_ma(z, kx + 14, ky + 126, .82, -64, (186, 128, 92), (40, 40, 58)), _dits(z, kx + 42, ky + 130, .60, 182, (186, 128, 92))), (kx - 200, ky - 160, W + 200, ky + 560), amb=am, ka=.14, rims=warm, shade=sh)
        for k in range(6):
            u = (t * .83 + k / 6) % 1; x, y = 378 + 40 * u + 20 * math.sin(k * 3), 860 + 60 * (k % 3) + 420 * u * u; q = p.at(x, y, 1, rot=200 * u + 50 * k); q.__enter__(); p.path(spline([(-26, -4), (-6, -12), (22, -6), (28, 6), (0, 10), (-22, 8)], True), (206, 122, 64), (96, 46, 30), 3, wk); p.line([(-14, -4), (12, -5)], (255, 206, 130), 3, .7 * wk); q.__exit__()
    r = R(7); [p.path(spline([(x - 24, y), (x, y - 10), (x + 26, y - 2), (x + 4, y + 8)], True), mix((214, 130, 70), (140, 70, 44), r.random()), (90, 44, 30), 2.6) for x, y in ((240 + 200 * (r.random() - .5) * 1.5, 1286 + 26 * r.random()) for _ in range(26))]
    # the bread: comes up, fills, ends as the star of the picture
    big = _k(lt, at - .5, .6); cx, cy, bs = 508 + 32 * big, 1480 - 130 * big, 1.12 + .20 * big; ro = -6 + 3 * math.sin(t * 1.4)
    sk = (186, 128, 92)
    lit(p, lambda z: (_ma(z, cx - 232 * bs, cy + 150 * bs, 1.18 * bs, 38, sk, (40, 40, 58), True), _ma(z, cx + 232 * bs, cy + 150 * bs, 1.18 * bs, -38, sk, (40, 40, 58))), (-300, 1000, W + 300, H + 60), amb=am, ka=.14, rims=warm, shade=sh)
    def bread(z):
        with z.at(cx, cy, bs, rot=ro):
            z.path(spline([(-250, 20), (-214, -120), (-110, -196), (20, -214), (140, -186), (232, -96), (254, 24), (120, 90), (-120, 90)], True), grad(-214, 60, (232, 168, 92), (206, 134, 66)), (110, 60, 34), 7)
            inn = spline([(-222, 20), (-190, -100), (-96, -166), (20, -182), (130, -156), (206, -80), (226, 24), (110, 70), (-110, 70)], True); z.path(inn, (250, 232, 196), None); r = R(3)
            with inside(z, inn): [z.ell(-200 + 400 * r.random(), -170 + 130 * r.random(), 5 + 9 * r.random(), 4 + 6 * r.random(), (224, 196, 150), None, a=.7) for _ in range(46)]
            def lay(k, n, fn, y0, wd):
                q = prog(lt, f[k], .55)
                if q <= 0: return
                r = R(20 + k)
                for i in range(n):
                    u = clamp(q * 1.6 - .6 * i / n); a, b, c_, e = (r.random() for _ in range(4)); x = (a * 2 - 1) * wd; yy = y0 - 46 * (1 - (x / wd) ** 2) + 26 * (b - .5)
                    if u > 0: fn(x, yy - 420 * (1 - u) ** 2, c_, e)
            lay(0, 44, lambda x, y, a, b: (lambda q: (q.__enter__(), z.path(spline([(-44, -4), (-10, -17), (36, -9), (46, 8), (2, 15), (-36, 11)], True), mix((236, 156, 86), (142, 74, 46), b), (92, 44, 30), 3.4), z.line([(-22, -6), (20, -8)], (255, 214, 140), 4, .6), q.__exit__()))(z.at(x, y, 1, rot=70 * (a - .5))), -44, 196)
            lay(1, 40, lambda x, y, a, b: _fulla(z, x, y, 38 + 14 * a, 140 * (a - .5), mix((96, 160, 70), (176, 214, 110), b) if b < .72 else (164, 76, 140)), -92, 188)
            lay(2, 11, lambda x, y, a, b: (lambda q: (q.__enter__(), z.path(spline([(-46, 6), (-30, -22), (8, -30), (42, -14), (48, 8), (0, 2)], True), (222, 60, 48), (120, 24, 30), 4), z.curve([(-34, 0), (0, -14), (36, 0)], None, (255, 160, 130), 6, .8), [z.ell(-16 + 17 * j, -9, 3.4, 5, (255, 226, 150), None) for j in range(3)], q.__exit__()))(z.at(x, y, 1, rot=60 * (a - .5))), -124, 160)
            q = prog(lt, f[3], .9)
            if q > 0:
                pts = [(-170 + 340 * i / 40, -128 - 44 * (1 - ((i - 20) / 20) ** 2) + 24 * math.sin(i * 1.25)) for i in range(41)][:max(2, int(41 * q))]; z.line(pts, (190, 160, 130), 25, .55); z.line(pts, (255, 252, 240), 18); z.line([(a, b - 4) for a, b in pts], WHITE, 6, .9)
                for i in (6, 15, 27, 35): i < len(pts) and z.path(spline([(pts[i][0] - 8, pts[i][1]), (pts[i][0] + 8, pts[i][1]), (pts[i][0] + 6, pts[i][1] + 30 + 26 * prog(lt, f[3] + .4, 1.5)), (pts[i][0] - 6, pts[i][1] + 30 + 26 * prog(lt, f[3] + .4, 1.5))], True), (255, 252, 240), None)
                r = R(5); [z.ell(-170 + 340 * r.random(), -160 + 70 * r.random(), 4.5, 3, (206, 40, 30), None) for _ in range(int(44 * prog(lt, f[3] + .5, .5)))]
                if q < 1: e = pts[-1]; z.path(soft([(e[0] - 11, e[1] - 60), (e[0] + 11, e[1] - 60), (e[0] + 5, e[1] - 8), (e[0] - 5, e[1] - 8)], 3), (230, 60, 50), INK, 4); z.rr(e[0] - 48, e[1] - 260, e[0] + 48, e[1] - 58, 18, (246, 244, 236), INK, 6); z.text(e[0], e[1] - 160, "SOSSE", 30, (60, 130, 80))
            crust = spline([(-256, 6), (-150, -34), (0, -44), (150, -34), (258, 6), (236, 118), (130, 196), (0, 214), (-130, 196), (-236, 118)], True); z.path(crust, grad(-40, 214, (244, 184, 104), (190, 112, 54)), (110, 60, 34), 7); r = R(8)
            with inside(z, crust):
                [z.curve([(-250, y), (-80, y - 16), (90, y - 14), (250, y)], None, (150, 84, 42), 6, .28) for y in (40, 88, 136)]; z.curve([(-240, 6), (-120, -24), (0, -32), (120, -24), (240, 6)], None, (255, 226, 160), 9, .7)
                for _ in range(60): x, y = -230 + 460 * r.random(), -20 + 210 * r.random(); q = z.at(x, y, 1, rot=180 * r.random()); q.__enter__(); z.ell(0, 0, 8, 4.4, (255, 240, 204) if _ % 5 else (50, 40, 46), (150, 100, 50), 1.8); q.__exit__()
                z.path(poly([(-270, 120), (-90, 90), (60, 128), (270, 86), (270, 260), (-270, 260)]), (240, 240, 244), (150, 150, 166), 4); [z.line([(-250 + 74 * j, 134), (-230 + 74 * j, 230)], (190, 192, 206), 4, .7) for j in range(8)]          # paper
    lit(p, bread, (cx - 400, cy - 760, cx + 400, cy + 330), amb=am, ka=.05, rims=[((255, 190, 110), -8, -4, .6)], shade=((60, 20, 40), -16, -10, .35))
    lit(p, lambda z: (_dits(z, cx - 262 * bs, cy + 108 * bs, 1.06 * bs, 14, sk), _dits(z, cx + 262 * bs, cy + 108 * bs, 1.06 * bs, -14, sk, True)), (-100, 1000, W + 100, H), amb=am, ka=.12, rims=warm, shade=sh)
    if lt > f[0]:          # it's hot
        for k in range(5): u = (t * .34 + k / 5) % 1; p.ell(cx - 130 + 65 * k + 26 * math.sin(t * 1.4 + k), cy - 200 - 230 * u, 26 + 46 * u, 40 + 60 * u, WHITE, None, a=.17 * math.sin(math.pi * u), blur=20)
    if v.get("abans"):
        k = ease_back(prog(lt, v.get("at0", .3), .35)); q = _k(lt, at, .3); board(p, 610, 736, v["abans"], 1.0, (244, 240, 228), (90, 84, 100), k, -5); q > 0 and p.line([(510, 768), (510 + 200 * q, 768 - 64 * q)], (226, 40, 40), 15)
        if v.get("ara"): board(p, 868, 806, v["ara"], 1.2, (230, 52, 45), WHITE, ease_back(prog(lt, at + .1, .35)), 4)
    grade(p, (255, 120, 60), .12)

# ------------------------------------------------------------------ 5. the flat viewing, through the peephole
@functools.lru_cache(1)
def _replans():
    """Berlin stairwell seen from a flat door: green tiles, wooden banister, stairs going down in the middle, a bulb."""
    def d(p):
        r = R(6); p.rr(-400, -200, W + 400, H + 200, 0, grad(300, 1500, (226, 206, 160), (190, 160, 122)), None); decor.stains(p, -200, 200, W + 200, 900, (210, 186, 140), 16, 5)
        p.rr(-400, 930, W + 400, 1420, 0, (62, 112, 96), None)
        for j in range(8):
            for i in range(30): x, y = -400 + i * 66, 934 + 62 * j; p.rr(x + 2, y + 2, x + 64, y + 60, 3, mix((52, 100, 86), (84, 142, 118), r.random()), None); p.line([(x + 7, y + 8), (x + 54, y + 8)], WHITE, 3, .16)
        p.rr(-400, 914, W + 400, 936, 0, (120, 74, 50), INK, 5)
        p.rr(70, 470, 330, 1240, 4, (120, 72, 50), INK, 8); p.rr(100, 500, 300, 820, 3, (146, 92, 62), INK, 5); p.rr(100, 860, 300, 1200, 3, (146, 92, 62), INK, 5); p.ell(296, 880, 13, None, (230, 190, 90), INK, 4); p.rr(150, 620, 252, 660, 4, (232, 210, 140), INK, 4); p.text(201, 640, "KRAUSE", 25, INK, max_w=90)
        for k in range(11):          # stairs going up to the right, with an iron banister
            x, y = 590 + 74 * k, 1300 - 62 * k; p.rr(x, y, W + 420, y + 76, 0, grad(y, y + 76, (150, 104, 74), (92, 60, 50)), INK, 4); p.rr(x - 8, y - 8, W + 420, y + 8, 2, (186, 134, 92), INK, 4)
        p.rr(452, 470, 560, 640, 4, (240, 234, 214), INK, 5); p.text(506, 508, "HAUS-", 30, (190, 40, 40)); p.text(506, 544, "ORDNUNG", 26, (190, 40, 40)); [p.line([(470, 574 + 15 * j), (542 - 14 * (j % 2), 574 + 15 * j)], (130, 124, 130), 4) for j in range(4)]
        p.rr(-400, 1420, W + 400, H + 200, 0, (128, 88, 66), None); [p.line([(-400, 1420 + 14 * j * j ** .5), (W + 400, 1420 + 14 * j * j ** .5)], (84, 54, 44), 4, .7) for j in range(18)]
        p.glow(540, 330, 760, (255, 236, 170), .7); p.line([(540, -100), (540, 300)], INK, 6); p.ell(540, 330, 30, 38, (255, 250, 220), (180, 150, 90), 4)
    s = skia.Surface(W + 400, H + 200); c = s.getCanvas(); c.translate(200, 100); d(Pen(c)); return s.makeImageSnapshot()
_LENS = None
def _fisheye(im, k=.42, r=520, c=(540, 1000)):
    """Bend the picture like the glass of a peephole."""
    global _LENS
    import cv2
    if _LENS is None:
        yy, xx = np.mgrid[0:1080, 0:1080].astype(np.float32); u, v_ = (xx - 540) / r, (yy - 540) / r; q = np.sqrt(u * u + v_ * v_); f = (1 - k) + k * q ** 2.2; _LENS = ((u * f * r * 1.42 + c[0]).astype(np.float32), (v_ * f * r * 1.42 + c[1]).astype(np.float32))
    return cv2.remap(im, *_LENS, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
_sf = {}
def espiell(p, lt, dur, v, t, first):
    """A flat viewing seen through the peephole: Bärli first in line with flowers, behind an endless queue of applicants, all pushing closer. preu: rent on the note stuck to the door · qui: number that counts up on a sign ("62 PEOPLE") at `at` · parpella: second the landlord's eye blinks (default 1.6)."""
    if "s" not in _sf: _sf["s"] = skia.Surface(W + 400, H + 200)
    S = _sf["s"]; c = S.getCanvas(); c.resetMatrix(); c.drawImage(_replans(), 0, 0); c.translate(200, 100); q = Pen(c); near = _k(lt, .2, dur * .8); am = (150, 110, 90); key = [((255, 240, 180), 0, -8, .8)]; shd = ((50, 26, 60), 6, 12, .45)
    for k in range(7):          # more of them all the way up the stairs
        x, y = 650 + 74 * k, 1296 - 62 * k; g = k + 50; L = who(g + 70); L["tall"] = 1.0; fig(q, x, y - 6 * abs(math.sin(t * 2.2 + k)), .92, L, ["phone", "stand", "talk"][k % 3], "q", t, am, .42, key, shd, flip=True, face=["flat", "smile"][k % 2], k=g)
        if k < 6: q.line([(x - 20, y + 10), (x - 20, y - 170)], (40, 34, 50), 7); q.line([(x - 20, y - 170), (x + 54, y - 232)], (120, 74, 50), 15)
    # the queue: rows from the stairs up to the door
    rows = [(6, .66, 1300, 130), (6, .86, 1400, 170), (5, 1.10, 1530, 232)]
    for j, (n, s_, y, gap) in enumerate(rows):
        for i in range(n):
            g = j * 10 + i; x = 540 + (i - (n - 1) / 2) * gap + 18 * math.sin(g * 2.3); y_ = y + 10 * math.sin(g) - 14 * abs(math.sin(t * 2.6 + g)) * (g % 3 == 0); L = who(g + 70); L["tall"] = .96 + .1 * ((g * 7) % 5) / 5
            k_ = g % 5; hold = None
            if k_ == 0: hold = lambda z, a, b, e: (z.rr(a - 20, b - 46, a + 24, b + 12, 2, (250, 248, 240), INK, 3), [z.line([(a - 12, b - 34 + 11 * m), (a + 16, b - 34 + 11 * m)], (120, 120, 140), 3) for m in range(4)])
            if k_ == 1: hold = lambda z, a, b, e: (z.rr(a - 26, b - 10, a + 26, b + 14, 4, (210, 150, 90), INK, 3), z.ell(a, b - 14, 24, 14, (240, 200, 130), INK, 3), [z.ell(a - 12 + 12 * m, b - 20, 4, None, (200, 50, 60), None) for m in range(3)])
            if k_ == 2: hold = lambda z, a, b, e: (z.rr(a - 34, b - 16, a + 34, b + 18, 3, (120, 190, 130), INK, 3), z.text(a, b, "€€€", 24, WHITE))
            po = dict(lean=3 * math.sin(t * 1.4 + g), head=8 * math.sin(t * 1.1 + g * 2), an=(24, 132) if hold else (8, 14), af=(-8, -14) if g % 4 else (-30, -150), ln=(4, 0), lf=(-5, 0))
            fig(q, x, y_, s_ * 1.28, L, po, "front", t, am, .34 - .1 * j, key, shd, face=["smile", "open", "smile", "flat", "smile"][g % 5], eyes=["open", "open", "happy", "wide"][g % 4], look=.5 * math.sin(t + g), k=g, hold=hold)
    bs = 330 + 150 * near; bl = _bump(lt, dur * .55, .5)
    bear(q, 540, 1600 + 120 * near, bs, "aww" if near > .5 else "happy", (150, 38), (.2 * math.sin(t * 1.3), -.35), .2, .2, "fancy", None, None, t, rot=3 * math.sin(t * 2), sq=.3 * bl, amb=am, ka=.10, rims=key, shade=shd, sh=0)
    fx_, fy_ = 540 + bs * .66, 1600 + 120 * near - bs * .74
    with q.at(fx_, fy_, bs / 330, rot=8 + 4 * math.sin(t * 3)):          # his bunch of flowers
        [q.line([(0, 70), (a, -30 + abs(a) * .3)], (70, 130, 80), 8) for a in (-46, -16, 18, 48)]; q.path(soft([(-52, -10), (52, -10), (14, 96), (-14, 96)], 6), (250, 240, 226), INK, 4)
        for m, (a, b) in enumerate(((-54, -40), (-20, -74), (20, -66), (56, -38), (0, -34), (-34, -16), (36, -12))): cc = [(255, 110, 130), (255, 200, 70), (240, 240, 250), (190, 120, 230)][m % 4]; [q.ell(a + 15 * math.cos(e * 1.2566), b + 15 * math.sin(e * 1.2566), 11, None, cc, ol(cc), 2.4) for e in range(5)]; q.ell(a, b, 8, None, (120, 70, 40), None)
    im = S.toarray(colorType=skia.kRGBA_8888_ColorType)[100:100 + H, 200:200 + W]; im = _fisheye(np.ascontiguousarray(im)); L_ = skia.Image.fromarray(im, colorType=skia.kRGBA_8888_ColorType, copy=True)
    # the door around it
    wood = (74, 44, 40); p.rr(0, 0, W, H, 0, grad(0, W, light(wood, .06), dark(wood, .3), x=True), None); decor.grain(p, 0, 0, W, H, wood, 60, 3)
    X, Y, RR = 540, 1040, 508; p.ell(X, Y + 14, RR + 40, None, (10, 6, 16), None, a=.6, blur=26); p.ell(X, Y, RR + 34, None, grad(Y - RR, Y + RR, (255, 226, 150), (150, 100, 50), (90, 56, 36)), INK, 8); p.ell(X, Y, RR + 10, None, (30, 20, 30), None)
    d = skia.Path().addCircle(X, Y, RR); p.c.save(); p.c.clipPath(d, True); p.c.drawImage(L_, X - 540, Y - 540, skia.SamplingOptions(skia.FilterMode.kLinear))
    p.c.drawCircle(X, Y, RR, p.paint(skia.GradientShader.MakeRadial((X, Y), RR, [0x00000000, 0x00000000, 0x70100818, 0xf0080410], [0, .62, .88, 1]))); p.path(spline([(X - 400, Y - 210), (X - 250, Y - 390), (X - 60, Y - 456), (X - 210, Y - 350), (X - 350, Y - 170)], True), WHITE, None, a=.22, blur=5)
    pb = _bump(lt, v.get("parpella", 1.6), .32); 
    if pb: p.rr(0, Y - RR - 20, W, Y - RR + 2 * RR * .52 * pb, 0, (20, 10, 16), None); p.rr(0, Y + RR - 2 * RR * .52 * pb, W, Y + RR + 20, 0, (20, 10, 16), None)
    p.c.restore()
    for k in range(9): u = k / 8; x, y = 700 + 330 * u, 1716 + 74 * math.sin(math.pi * u); q_ = p.at(x, y, 1, rot=40 - 80 * u + 90 * (k % 2)); q_.__enter__(); p.rr(-27, -14, 27, 14, 14, None, INK, 17); p.rr(-27, -14, 27, 14, 14, None, (222, 186, 96), 9); q_.__exit__()          # the door chain
    p.rr(640, 1688, 706, 1744, 8, (206, 166, 80), INK, 6); p.rr(1016, 1680, W + 20, 1752, 8, (206, 166, 80), INK, 6)
    if v.get("preu"):
        with p.at(214, 1520, 1, rot=-6): p.rr(-150, -92, 158, 100, 4, (8, 4, 14), None, a=.4, blur=9); p.rr(-154, -98, 152, 92, 4, (255, 236, 130), (150, 120, 50), 4); p.text(0, -44, v.get("nota", "WG ROOM"), 48, INK, max_w=270); p.text(0, 30, v["preu"], 80, (214, 46, 46), max_w=270); p.ell(0, -92, 13, None, (220, 50, 50), INK, 4)
    if v.get("qui"):
        n = "".join(z for z in v["qui"] if z.isdigit()); u = ease_out(prog(lt, v.get("at", 1.0), 1.1)); tx = v["qui"].replace(n, str(int(int(n) * u))) if n else v["qui"]; board(p, 770, 1530, tx, 1.1, (232, 60, 60), WHITE, ease_back(prog(lt, v.get("at", 1.0), .35)), 5, w=210)


# ------------------------------------------------------------------ 6. looking out of the wallet
def _moneda(p, x, y, r, txt, rot=0.0, sx=1.0, c=(226, 178, 74)):
    with p.at(x, y, 1, rot=rot, sx=max(.12, abs(sx))): p.ell(0, 5, r, None, dark(c, .45), INK, 5); p.ell(0, 0, r, None, grad(-r, r, light(c, .4), dark(c, .12)), INK, 5); p.ell(0, 0, r * .74, None, light((206, 210, 220), .1), dark(c, .4), 4); p.text(0, 0, txt, r * .95, dark(c, .55), max_w=r * 1.2); p.curve([(-r * .8, -r * .3), (-r * .5, -r * .7), (0, -r * .86)], None, WHITE, 6, .7)
def _bitllet(p, x, y, w, txt, c, rot=0.0, bend=0.0):
    h = w * .52
    with p.at(x, y, 1, rot=rot):
        d = spline([(-w / 2, -h / 2), (0, -h / 2 - bend), (w / 2, -h / 2), (w / 2 + 2, 0), (w / 2, h / 2), (0, h / 2 - bend), (-w / 2, h / 2), (-w / 2 - 2, 0)], True); d = poly([(-w / 2 + w * k / 14, -h / 2 - bend * math.sin(math.pi * k / 14)) for k in range(15)] + [(w / 2 - w * k / 14, h / 2 - bend * math.sin(math.pi * k / 14)) for k in range(15)]); p.path(d, grad(-w / 2, w / 2, light(c, .3), c, light(c, .15), x=True), ol(c), 5)
        with inside(p, d): p.ell(w * .2, -bend * .8, h * .36, None, None, dark(c, .25), 5, .7); [p.curve([(-w / 2, -h * .3 + 14 * j - bend * .3), (0, -h * .3 + 14 * j - bend), (w / 2, -h * .3 + 14 * j - bend * .3)], None, dark(c, .2), 2.4, .3) for j in range(int(h / 14))]; p.text(-w * .28, -bend * .7, txt, h * .42, dark(c, .5), out=light(c, .5), ow=5); p.star(w * .2, -bend * .8, h * .2, (250, 214, 90))
@functools.lru_cache(2)
def _folre(lea):
    """The inside of the wallet: dark lining, folds, card slots at the bottom."""
    def d(p):
        p.rr(0, 0, W, H, 0, grad(0, H, dark(lea, .62), dark(lea, .42), dark(lea, .7)), None); r = R(6)
        for k in range(900): p.ell(W * r.random(), H * r.random(), 2 + 2 * r.random(), 1.6, dark(lea, .8) if k % 2 else light(lea, .05), None, a=.35)
        for k in range(22): a = k * math.tau / 22; p.curve([(540 + 520 * math.cos(a), 870 + 540 * math.sin(a)), (540 + 640 * math.cos(a + .05), 870 + 760 * math.sin(a + .05)), (540 + 760 * math.cos(a), 870 + 1100 * math.sin(a))], None, dark(lea, .82), 10 + 8 * r.random(), .5, blur=5)
        for k, (c, tx) in enumerate((((84, 150, 190), "BIBLIOTHEK"), ((232, 180, 80), "DÖNER CLUB"))):
            x0 = 60 + 500 * k; p.rr(x0, 1720, x0 + 440, 1900, 20, c, INK, 6); p.text(x0 + 220, 1764, tx, 46, WHITE if k == 0 else INK)
        p.path(spline([(-60, 1800), (540, 1782), (1140, 1800), (1140, H + 90), (-60, H + 90)], True), grad(1780, H, dark(lea, .1), dark(lea, .4)), INK, 8); p.line([(-20, 1822), (540, 1806), (1100, 1822)], (240, 206, 150), 5, .7)
    return layer(W, H, d)
def cartera(p, lt, dur, v, t, first):
    """Seen from inside Bärli's wallet: the paws pull it open and the big face looks down at you. mode "buida": three coins, a cobweb, and a moth flies out at `at` · "plena": at `at` banknotes rain in and the eyes turn into euros. diu: sign at `at` · suma: coin texts (default ["1", "2", "50"])."""
    at = v.get("at", dur * .45); full = v.get("mode") == "plena"; ob = ease_out(prog(lt, 0, .45)) if not first else 1; q = _k(lt, at, .3); lea = v.get("color", (150, 84, 56)) and tuple(v.get("color", (150, 84, 56)))
    p.rr(0, 0, W, H, 0, grad(0, 1400, (84, 60, 130), (214, 120, 120), (255, 196, 130)), None); bokeh(p, 4, (0, 0, W, 1000), [(255, 210, 130), (255, 130, 170), (150, 200, 255), (255, 240, 200)], 26, (30, 90), t, .6)
    for sd in (-1, 1): p.line([(540 + sd * 300, -20), (540 + sd * 300, 120)], (40, 26, 50), 8); p.path(poly([(540 + sd * 300 - 120, 210), (540 + sd * 300 - 50, 110), (540 + sd * 300 + 50, 110), (540 + sd * 300 + 120, 210)]), (60, 40, 70), INK, 7); p.glow(540 + sd * 300, 230, 330, (255, 226, 160), .8)
    # the face
    ey = ("normal" if lt < at else "euro") if full else ("normal" if lt < at - .1 else "shock" if lt < at + .9 else "sad"); hop = -26 * abs(math.sin((lt - at) * 7)) * q if full else 10 * _k(lt, at + .9, .3); bl = 1.0 if (t * .4) % 1 < .04 else 0.0
    bear(p, 540, 1700 + hop, 690, ey, (150, 30), (.25 * math.sin(t * 1.6), -.9 if ey == "normal" else -.4), .7 if full and q else .1, .3 if not full else 0, v.get("roba", "hoodie"), None, None, t, rot=2.4 * math.sin(t * 1.2), amb=(255, 170, 130), ka=.10, rims=[((255, 236, 190), 0, -14, .8)], shade=((60, 24, 70), 0, 42, .55), sh=0)
    # the wallet all around: a slit that the paws pull open
    y0 = 1190; w_ = 1 - .55 * (1 - ob); X = lambda x: 540 + (x - 540) * w_
    hole = spline([(X(540), 372), (X(800), 420), (X(985), 640), (X(1030), 900), (X(960), 1180), (X(780), 1330), (540, 1372), (X(300), 1330), (X(120), 1180), (X(50), 900), (X(95), 640), (X(280), 420)], True)
    p.c.save(); p.c.clipPath(hole, skia.ClipOp.kDifference, True); p.image(_folre(tuple(lea)), 0, 0); p.c.restore()
    p.path(hole, None, (14, 6, 18), 64, .55); p.path(hole, None, INK, 44); p.path(hole, None, light(lea, .16), 32); p.path(hole, None, dark(lea, .12), 14); q_ = p.paint((246, 214, 160), .95, w=5); q_.setPathEffect(skia.DashPathEffect.Make([20, 13], 0)); p.c.drawPath(hole, q_)
    for sd in (-1, 1):          # the teeth of the zip end and the paws holding the edge
        ex = 540 + sd * 486 * w_; ey_ = 868 + 5 * math.sin(t * 5)
        for z in range(3): fyy = ey_ - 78 + 78 * z; part(p, taper([(ex + sd * 150, fyy + 6), (ex + sd * 40, fyy - 8), (ex - sd * 48, fyy + 6)], (84, 80, 72)), (134, 84, 48), 5); p.ell(ex - sd * 46, fyy + 6, 19, 24, (244, 168, 168), None, a=.95); p.curve([(ex - sd * 10, fyy - 34), (ex + sd * 40, fyy - 40), (ex + sd * 90, fyy - 34)], None, (214, 150, 100), 6, .7)
    if not full:
        for k in range(3): _moneda(p, 330 + 200 * k + 8 * math.sin(t * 2 + k), 1600 + 26 * (k % 2), 70 - 8 * (k == 1), (v.get("suma") or ["1", "2", "50"])[k % 3], 14 * math.sin(k * 5), 1, (226, 178, 74) if k < 2 else (214, 160, 90)); p.ell(330 + 200 * k, 1680, 70, 12, (6, 2, 12), None, a=.5, blur=8)
    else:
        r = R(5)
        for k in range(30):
            u = clamp((lt - at - .045 * k) / .55)
            if u <= 0: continue
            x = 110 + 860 * r.random(); yy = 1830 - 13 * k - 40 * r.random(); a = 60 * (r.random() - .5) + 260 * (1 - u) * (1 if k % 2 else -1); _bitllet(p, x + 60 * math.sin(6 * (1 - u)), yy - 1600 * (1 - ease_out(u)), 330, ["50", "20", "10", "100"][k % 4], [(240, 170, 90), (110, 160, 220), (226, 110, 110), (120, 190, 120)][k % 4], a, 40 * math.sin(k + t * 2) * (1 - .6 * u))
    if not full:
        cobweb(p, 60, 1400, 270, 1, 1, .7)
        if lt > at:          # the only one who lived there leaves
            u = lt - at; x = 540 + 230 * math.sin(u * 2.3) + 40 * math.sin(u * 9); y = 1560 - 480 * ease_out(clamp(u / 1.8)) - 40 * math.sin(u * 5); fl = .35 + .65 * abs(math.sin(t * 21))
            with p.at(x, y, 1.5, rot=16 * math.sin(u * 5)):
                for sd in (-1, 1):
                    with p.at(0, 0, 1, sx=sd * fl): p.path(spline([(4, -8), (52, -52), (86, -26), (62, 10), (18, 8)], True), (206, 190, 170), (90, 70, 80), 4); p.path(spline([(6, 6), (48, 14), (50, 46), (14, 32)], True), (180, 160, 146), (90, 70, 80), 4); p.ell(56, -24, 9, None, (110, 84, 90), None)
                p.ell(0, 4, 9, 26, (120, 96, 92), INK, 4); p.ell(0, -24, 11, None, (146, 120, 112), INK, 4); [p.curve([(sd * 4, -32), (sd * 14, -50), (sd * 26, -54)], None, INK, 3) for sd in (-1, 1)]; [p.ell(sd * 4.5, -26, 3, None, WHITE, None) for sd in (-1, 1)]
            [p.ell(540 + 200 * math.cos(k * 2.4) * clamp(u * 2), 1440 - 120 * u * (1 + .3 * math.sin(k * 7)), 7 + 9 * u, None, (240, 220, 200), None, a=.35 * clamp(1.4 - u), blur=5) for k in range(14)]
    if v.get("diu"): board(p, 540, 1392 if full else 1420, v["diu"], 1.2, (80, 190, 120) if full else (232, 60, 60), WHITE, ease_back(prog(lt, at + .2, .35)), -4)

# ------------------------------------------------------------------ 7. inside the bottle machine
@functools.lru_cache(1)
def _tub():
    def d(p):
        cx, cy = 540, 1000; p.rr(0, 0, W, H, 0, (16, 20, 30), None)
        for k in range(15): u = k / 14; r_ = 1240 - 830 * u ** .72; p.ell(cx, cy, r_, None, mix((30, 36, 50), (150, 162, 182), u * u), (12, 14, 24), 9 - 5 * u); p.ell(cx, cy, r_ - 9, None, None, (210, 222, 240), 3, .10 + .22 * u)
        for k in range(16): a = k * math.tau / 16; p.line([(cx + 412 * math.cos(a), cy + 412 * math.sin(a)), (cx + 1240 * math.cos(a), cy + 1240 * math.sin(a))], (12, 14, 24), 6, .7); e = a + .196; [p.ell(cx + q * math.cos(e), cy + q * math.sin(e), 6 + q / 90, None, (90, 100, 120), (12, 14, 24), 3) for q in (520, 700, 960)]
        p.c.drawCircle(cx, cy, 396, p.paint((0, 0, 0), mode="Clear")); p.ell(cx, cy, 404, None, None, (250, 206, 50), 26); p.ell(cx, cy, 390, None, None, (120, 84, 10), 6); p.ell(cx, cy, 419, None, None, (120, 84, 10), 6)
    return layer(W, H, d)
def pfand(p, lt, dur, v, t, first):
    """Seen from inside the bottle return machine: Bärli's face fills the round hole and a bottle comes straight at you; the red scanner reads it. torna: list of seconds, one bottle each (default two) · euros: text on the display after each bottle (default €0.25, €0.50; 25 cents is right for single-use plastic and cans, a glass beer bottle is 8) · nega: True = the last one is refused (red light, sad face)."""
    ts = v.get("torna") or [dur * .22, dur * .56]; txt = v.get("euros") or ["€%.2f" % (.25 * (k + 1)) for k in range(len(ts))]; ng = v.get("nega"); n = sum(lt > a + .7 for a in ts); bad = ng and n == len(ts); hole = skia.Path().addCircle(540, 1000, 402)
    p.c.save(); p.c.clipPath(hole, True); p.rr(0, 500, W, 1500, 0, grad(560, 1420, (236, 240, 236), (206, 214, 214)), None)          # the supermarket behind him
    for j in range(5): p.rr(0, 590 + 130 * j, W, 604 + 130 * j, 0, (150, 156, 170), None); [p.rr(120 + 44 * i, 520 + 130 * j, 156 + 44 * i, 590 + 130 * j, 4, [(226, 90, 80), (90, 150, 210), (240, 190, 80), (110, 176, 110), (236, 236, 230)][(i * 3 + j) % 5], (90, 90, 110), 2.4) for i in range(19)]
    p.rr(0, 500, W, 1500, 0, (240, 246, 255), None, a=.45)
    for k, (x, sd) in enumerate(((250, 41), (840, 48))): L = who(sd); fig(p, x, 1560, 1.7, L, "stand", "front", t, (190, 210, 230), .24, [((255, 255, 255), 0, -6, .8)], blur=3, face="flat", k=k)          # impatient people in the queue
    cur = next((a for a in ts if a - .5 <= lt < a + .9), None); ap = _bump(lt, cur - .5, 1.4) if cur is not None else 0; ey = "sad" if bad else "euro" if n and cur is None else "star" if n else "normal"
    bear(p, 540, 1478 + 14 * math.sin(t * 2) - 26 * ap, 560 + 50 * ap, ey, (206, -26), (.3 * math.sin(t * 1.7), .1), .6 if n and not bad else .15, .3, v.get("roba", "tracksuit"), None, None, t, rot=4 * math.sin(t * 1.3), amb=(200, 220, 240), ka=.08, rims=[((255, 255, 255), 0, -10, .7)], shade=((40, 40, 90), 0, 34, .4), sh=0); p.c.restore()
    p.image(_tub(), 0, 0); lamp_ = (255, 60, 60) if bad else (90, 255, 150) if n and cur is None else (255, 206, 60); p.ell(540, 1000, 404, None, None, lamp_, 10, .9); p.glow(540, 1000, 760, lamp_, .28 + .10 * math.sin(t * 9))
    # the bottle
    for k, a in enumerate(ts):
        u = (lt - a + .35) / 1.15
        if not 0 < u < 1: continue
        back = bad if False else (ng and k == len(ts) - 1); g = ease_out(clamp(u * 1.5)); g = g * (1 - _k(u, .68, .3)) if back else g; s_ = .55 + 2.2 * g + (0 if back else 2.0 * _k(u, .62, .38)); x, y = 540 + 60 * math.sin(g * 2), 1090 + 120 * g + (0 if back else 900 * _k(u, .66, .34)); gl = [(120, 196, 226), (120, 200, 150), (190, 210, 224)][k % 3]
        with p.at(x, y, s_ * .82, rot=-14 + 26 * g):          # a plastic bottle coming bottom first, the neck far behind
            N = 15
            for m in range(N + 1):
                e = m / N; rr_ = 15 if e < .16 else 15 + 72 * smooth((e - .16) / .34) if e < .5 else 87 + 5 * math.sin(e * 26); ox, oy = -74 * (1 - e) * (1.1 - g * .5), -190 * (1 - e); col = (220, 60, 60) if e < .1 else mix(dark(gl, .25), light(gl, .25), e); p.ell(ox, oy, rr_, rr_ * .96, col, ol(gl), 2.4)
                if .56 < e < .8: p.ell(ox, oy, rr_ + 1, rr_ * .96, [(240, 90, 70), (250, 200, 80)][k % 2], None)
            p.ell(0, 0, 92, 88, grad(-90, 90, light(gl, .55), gl), ol(gl), 5)
            for e in range(5): q5 = e * 1.2566 + .3; p.path(spline([(0, 0), (30 * math.cos(q5 - .32), 30 * math.sin(q5 - .32)), (74 * math.cos(q5 - .3), 71 * math.sin(q5 - .3)), (80 * math.cos(q5), 77 * math.sin(q5)), (74 * math.cos(q5 + .3), 71 * math.sin(q5 + .3)), (30 * math.cos(q5 + .32), 30 * math.sin(q5 + .32))], True), light(gl, .35), dark(gl, .3), 3)
            p.ell(0, 0, 12, None, dark(gl, .15), None); p.curve([(-70, -34), (-46, -62), (-10, -74)], None, WHITE, 9, .85)
        if .3 < u < .7: yy = 720 + 620 * ((u - .3) / .4); p.line([(60, yy), (1020, yy)], (255, 40, 60), 9, .95); p.line([(60, yy), (1020, yy)], (255, 60, 80), 60, .4, 22)
    # display
    p.rr(300, 1540, 780, 1700, 18, (14, 20, 24), (70, 80, 96), 9); tx = (v.get("no", "NEIN") if bad else txt[min(n, len(txt)) - 1]) if n else "€0.00"; pp = max([_bump(lt, a + .7, .35) for a in ts]); p.text(540, 1618, tx, 118 * (1 + .18 * pp), lamp_ if n else (120, 220, 170), max_w=440); p.glow(540, 1620, 330, lamp_, .4)
    for a in ts[:n if not ng else max(0, n - 1)]:
        for m in range(9): u = clamp((lt - a - .7) / .9); 0 < u < 1 and _moneda(p, 540 + (m - 4) * 110 * u + 10, 1560 - 520 * math.sin(math.pi * u) * (.7 + .3 * math.sin(m * 3)) + 200 * u, 34, "25", 300 * u * (m - 4) / 4, math.cos(u * 14 + m))

SETS = {"davant": davant, "vago6": vago6, "spaeti": spaeti, "doner": doner, "espiell": espiell, "cartera": cartera, "pfand": pfand}
EVENTS = {"davant": lambda v, d, f: [(v.get("at", d * .62), "thud" if v.get("veu", "no") == "no" else "pop")] if v.get("veu", "no") else [], "vago6": lambda v, d, f: [(v["alba"], "whoosh"), (v["alba"] + .45, "pop")] if v.get("alba") is not None else [], "spaeti": lambda v, d, f: [(v.get("at", 1.2), "cash")] if v.get("preu") else [], "doner": lambda v, d, f: [(v.get("at", d * .72), "cash")] if v.get("abans") else [(x, "pop") for x in (v.get("omple") or [d * .16, d * .30, d * .42])[:3]],
          "espiell": lambda v, d, f: [(v.get("at", 1.0), "pop")] if v.get("qui") else [], "cartera": lambda v, d, f: [(v.get("at", d * .45), "cash" if v.get("mode") == "plena" else "pop")], "pfand": lambda v, d, f: [(a + .7, "cash") for a in (v.get("torna") or [d * .22, d * .56])]}
