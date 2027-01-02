"""Little films (31 Dec 2026, Gabriel: "milloris molt els dibuixos"). The rule for every set here: a camera that is never straight on, people with real
proportions (figures.py) lit by the lamps of the scene (llum.py), Bärli INSIDE the picture as an actor, and a joke with a beginning and an end:
davant = facing the bouncer, seen over his shoulder · vago6 = the U-Bahn at 6 am, ravers and people going to work · spaeti = the corner shop in the rain · doner = the döner counter from very close.
Bärli is part of these drawings and speaks with the voice there; render.py doesn't paste him on top (scene `"bear": true` brings the pasted one back). Invented places and people."""
import functools, math, random
import numpy as np
import skia
from .common import W, H, clamp, ease_out, ease_back, prog
from .toonkit import *
from .toonparts import *
from . import decor, mascot, fx, faces, wardrobe, kiez
from .caricatura import figure, who, cast as cara
from .figures import part, taper, d2
from .llum import lit, record, shadow as cast, beam, smoke, bokeh, sparks, silhouette, grade

R = random.Random
def _k(lt, a, d=.5): return smooth(prog(lt, a, d))
def _bump(lt, a, d=.4): u = (lt - a) / d; return math.sin(math.pi * u) if 0 < u < 1 else 0.0
def _beat(t, k=0.0): return abs(math.sin(t * 6.6 + k))
def fig(p, x, y, s, L, pose, view, t, amb, ka=.35, rims=(), shade=None, blur=0, a=1.0, fade=None, **k):
    """A figure lit by the scene."""
    q = s; b = (x - 300 * q, y - 640 * q, x + 300 * q, y + (250 if 'sit' in str(pose) else 60) * q); lit(p, lambda z: figure(z, x, y, s, L, pose, view, t=t, **k), b, amb=amb, ka=ka, rims=rims, shade=shade, blur=blur, a=a, fade=fade)

# ------------------------------------------------------------------ Bärli as an actor
TALK = [0.0]          # how open the mouth is for the voice right now (render.py sets it)
@functools.lru_cache(160)
def _bear(size, eyes, arms, look, mouth, brows, wear, hat, prop, t, tilt=0, lean=0, reach=None):
    im = mascot.draw_bear(size, mouth=mouth, arms=arms, look=look, brows=brows, eyes=eyes, wear=wear, prop=prop, outline=False, t=t, reach=reach, ears=wardrobe.ears(hat), hat=hat, tilt=tilt, lean=lean)
    a = np.ascontiguousarray(np.array(im)); return skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType, copy=True)
def bear(p, x, y, size, eyes="normal", arms=None, look=(0, 0), mouth=0.0, brows=0.0, wear="party", hat=None, prop=None, t=0.0, rot=0.0, sq=0.0, amb=(90, 60, 130), ka=.25, rims=(), shade=None, sh=.5, tilt=None, lean=None, air=True):
    """Bärli standing on (x, y), in the light of the scene. tilt / lean: degrees his head and trunk bend (by default he breathes, sways and nods). sq: squash (+) / stretch (-).
    arms=None: the gesture of the expression (faces.POSTURE). hat=None: the one that belongs to the outfit, "none" = bare head. air=False: no "PSST", steam, bulb... around him."""
    po = faces.POSTURE.get(eyes, {}); reach = None
    if arms is None: arms = po.get("arms", (215, -35)); reach = po.get("reach"); reach = (reach[0], None) if reach and prop else reach
    if hat is None and wear in wardrobe.OUT: hat = wardrobe.OUT[wear]["hat"]
    hat = None if hat == "none" else hat; live = eyes in faces.FACES          # the newer faces move by themselves
    k_ = 2.0 if "party" in str(eyes) else 1.0; tilt = tilt if tilt is not None else -4 * math.sin(t * 1.7 - .9) * k_ + 5 * look[0] + 9 * TALK[0] * math.sin(t * 4.1) + {"sad": 8, "aww": 10, "shy": 12, "smug": -8, "cheeky": 9, "sleepy": 10}.get(eyes, po.get("tilt", 0)); lean = lean if lean is not None else 3 * math.sin(t * 1.7) * k_ + (-6 if eyes == "shock" else po.get("lean", 0))
    mouth = max(mouth, TALK[0] if eyes != "sleepy" else 0); q = lambda z: round(z, 1); im = _bear(int(size), eyes, (round(arms[0] / 3) * 3, round(arms[1] / 3) * 3), (q(look[0]), q(look[1])), q(mouth), q(brows), wear, hat, prop, round(t * 15) / 15 if live else round(t * 6) / 6 if prop else 0.0, round(tilt / 1.5) * 1.5, round(lean / 1.5) * 1.5, reach)
    w, h = im.width(), im.height(); foot = h * .5 + .60 * size          # the soles, measured on the sprite
    if sh: p.ell(x, y, size * .42, size * .075, (8, 4, 20), None, a=sh, blur=9)
    p.c.save(); p.c.translate(x, y); p.c.rotate(rot); p.c.scale(1 + .10 * sq, 1 - .12 * sq)
    lit(p, lambda z: z.image(im, -w / 2, -foot), (-w / 2, -foot, w / 2, h - foot), amb=amb, ka=ka, rims=rims, shade=shade)
    if live and air: p.c.translate(0, -1.377 * size); p.c.scale(size / 100, size / 100); faces.effects(faces.P(p.c), eyes, 1, t, -1 if prop or x > 760 else 1)
    p.c.restore()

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
    if tun > 0: u = (t * 1.5) % 1; p.rr(0, 0, W, H, 0, (255, 236, 190), None, a=.07 * tun * math.sin(math.pi * u)); grade(p, grad(200, 1700, (255, 176, 110), (236, 90, 170), (90, 70, 210)), .52 * tun)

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
    L = cara("spaeti")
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
        x = -340 + 1760 * u; M = cara("boss"); 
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
        with p.at(178, 870, .95, rot=-6): p.rr(-150, -92, 158, 100, 4, (8, 4, 14), None, a=.4, blur=9); p.rr(-154, -98, 152, 92, 4, (255, 236, 130), (150, 120, 50), 4); p.text(0, -44, v.get("nota", "WG ROOM"), 48, INK, max_w=270); p.text(0, 30, v["preu"], 80, (214, 46, 46), max_w=270); p.ell(0, -92, 13, None, (220, 50, 50), INK, 4)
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
    """Seen from inside the bottle return machine: Bärli's face fills the round hole and a bottle comes straight at you; the red scanner reads it. torna: list of seconds, one bottle each (default two) · The last bottle opens the flood: the whole queue pushes theirs in (needs ~1.5 s after it). euros: text on the display after each bottle (default €0.25, €0.50; 25 cents is right for single-use plastic and cans, a glass beer bottle is 8) · nega: True = the last one is refused (red light, sad face)."""
    ts = v.get("torna") or [dur * .22, dur * .56]; txt = v.get("euros") or ["€%.2f" % (.25 * (k + 1)) for k in range(len(ts))]; ng = v.get("nega"); n = sum(lt > a + .7 for a in ts); bad = ng and n == len(ts); hole = skia.Path().addCircle(540, 1000, 402)
    p.c.save(); p.c.clipPath(hole, True); p.rr(0, 500, W, 1500, 0, grad(560, 1420, (236, 240, 236), (206, 214, 214)), None)          # the supermarket behind him
    for j in range(5): p.rr(0, 590 + 130 * j, W, 604 + 130 * j, 0, (150, 156, 170), None); [p.rr(120 + 44 * i, 520 + 130 * j, 156 + 44 * i, 590 + 130 * j, 4, [(226, 90, 80), (90, 150, 210), (240, 190, 80), (110, 176, 110), (236, 236, 230)][(i * 3 + j) % 5], (90, 90, 110), 2.4) for i in range(19)]
    p.rr(0, 500, W, 1500, 0, (240, 246, 255), None, a=.45)
    fi = lt - ts[-1] - (99 if ng else 1.15); pu = ease_out(clamp(fi / .35))          # the ending: the whole queue pushes its bottles in at once
    for k, (x, sd) in enumerate(((250, 41), (840, 48))): L = who(sd); fig(p, x + (70 - 140 * k) * pu, 1560 - 60 * pu, 1.7 + .5 * pu, L, "stand", "front", t, (190, 210, 230), .24, [((255, 255, 255), 0, -6, .8)], blur=3, face="flat", k=k)          # impatient people in the queue
    cur = next((a for a in ts if a - .5 <= lt < a + .9), None); ap = _bump(lt, cur - .5, 1.4) if cur is not None else 0; ey = "sad" if bad else "shock" if fi > .1 else "euro" if n and cur is None else "star" if n else "normal"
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
    if fi > 0:
        for m in range(26):
            u = (fi - m * .055) / .95
            if not 0 < u < 1: continue
            an = m * 2.4; g = u * u * .75 + u * .25; x = 540 + math.cos(an) * (120 + 620 * g); y = 960 + math.sin(an) * (90 + 260 * g) + 900 * g * g; c = [(120, 196, 226), (110, 180, 110), (200, 130, 60), (240, 90, 70), (190, 200, 216)][m % 5]
            with p.at(x, y, .55 + 1.9 * g, rot=m * 47 + 260 * u):
                if m % 3 == 2: p.rr(-34, -56, 34, 56, 12, c, ol(c), 4); p.rr(-34, -14, 34, 16, 0, WHITE, None, a=.75); p.ell(0, -54, 30, 8, (214, 220, 230), ol(c), 3)
                else: p.path(spline([(-14, -96), (-14, -62), (-36, -30), (-36, 74), (0, 82), (36, 74), (36, -30), (14, -62), (14, -96)], True), c, ol(c), 4); p.rr(-16, -108, 16, -90, 5, (240, 200, 70), ol(c), 3); p.rr(-36, -8, 36, 40, 0, WHITE, None, a=.8); p.line([(-22, -26), (-22, 66)], WHITE, 6, .6)
    # display
    p.rr(300, 1540, 780, 1700, 18, (14, 20, 24), (70, 80, 96), 9); tx = (v.get("no", "NEIN") if bad else txt[min(n, len(txt)) - 1]) if n else "€0.00"; pp = max([_bump(lt, a + .7, .35) for a in ts]); p.text(540, 1618, tx, 118 * (1 + .18 * pp), lamp_ if n else (120, 220, 170), max_w=440); p.glow(540, 1620, 330, lamp_, .4)
    for a in ts[:n if not ng else max(0, n - 1)]:
        for m in range(9): u = clamp((lt - a - .7) / .9); 0 < u < 1 and _moneda(p, 540 + (m - 4) * 110 * u + 10, 1560 - 520 * math.sin(math.pi * u) * (.7 + .3 * math.sin(m * 3)) + 200 * u, 34, "25", 300 * u * (m - 4) / 4, math.cos(u * 14 + m))

# ------------------------------------------------------------------ 8. waiting at the Bürgeramt
@functools.lru_cache(1)
def _sala():
    """A waiting room in one-point perspective from a corner: lino floor, orange plastic chairs, a wall of forms, a tall window (a hole)."""
    def d(p):
        r = R(14); p.rr(0, 0, W, 1330, 0, grad(0, 1330, (176, 190, 170), (226, 222, 190)), None); [(p.rr(150 + 520 * k, 0, 470 + 520 * k, 46, 4, (255, 255, 246), (150, 156, 150), 5), p.glow(310 + 520 * k, 40, 560, (255, 255, 230), .5)) for k in range(2)]; p.rr(0, 440, W, 452, 0, (150, 160, 146), None, a=.5); p.rr(0, 1010, W, 1330, 0, (128, 156, 140), None); p.line([(0, 1010), (W, 1010)], (92, 116, 104), 9)
        p.poly([(0, 1330), (W, 1330), (W, H), (0, H)], grad(1330, H, (150, 128, 108), (92, 76, 76)), None)
        for j in range(10):
            y0, y1 = 1330 + 6 * j * j + 14 * j, 1330 + 6 * (j + 1) ** 2 + 14 * (j + 1)
            for i in range(-10, 11): a0, a1 = 110 + 13 * j, 110 + 13 * (j + 1); (i + j) % 2 and p.poly([(540 + i * a0, y0), (540 + (i + 1) * a0, y0), (540 + (i + 1) * a1, y1), (540 + i * a1, y1)], (186, 166, 140), None)
        p.rr(0, 1318, W, 1340, 0, (92, 84, 84), INK, 4)
        for i in range(5):          # shelves full of forms
            for j in range(4): x, y = 700 + 74 * i, 676 + 84 * j; p.rr(x, y, x + 68, y + 76, 3, (120, 92, 76), INK, 4); h = 14 + 44 * r.random(); p.rr(x + 8, y + 72 - h, x + 60, y + 72, 1, (246, 244, 236), (150, 140, 140), 2.5); [p.line([(x + 10, y + 72 - 7 * q), (x + 58, y + 72 - 7 * q)], (190, 184, 180), 1.6) for q in range(1, int(h / 7))]
        p.rr(60, 620, 420, 1120, 6, (236, 232, 220), INK, 8); p.rr(86, 646, 394, 1094, 2, (0, 0, 0), None, mode="Clear"); p.line([(240, 640), (240, 1100)], (236, 232, 220), 18); p.line([(80, 800), (400, 800)], (236, 232, 220), 16); p.rr(40, 1116, 440, 1146, 4, (236, 232, 220), INK, 6)
        with p.at(566, 930, 1, rot=2): p.rr(-96, -70, 96, 74, 3, (250, 248, 240), INK, 4); p.text(0, -36, "BITTE", 40, (200, 50, 50)); p.text(0, 8, "WARTEN", 40, (200, 50, 50)); p.text(0, 48, "please wait", 24, INK, "mont")
        p.rr(476, 1230, 0, 0, 0, None, None)
    return layer(W, H, d)
def espera(p, lt, dur, v, t, first):
    """Waiting at the Bürgeramt while the year goes by in the window: snow, spring, summer, autumn; the seedling next to Bärli becomes a tree, spiders move in, the beard grows. num: the number on Bärli's ticket (default 734) · de / a: the display counts from .. to .. (default 611, 733: one short) · at: second when the display flips to "PAUSE" (default 78 %) · None keeps it."""
    u = clamp(lt / max(.1, dur * .74)); se = u * 4; k_ = int(min(3.999, se)); f = se - k_; SK = [((140, 170, 214), (226, 236, 250)), ((120, 190, 236), (214, 240, 220)), ((70, 160, 240), (255, 236, 170)), ((190, 120, 110), (250, 190, 110)), ((140, 170, 214), (226, 236, 250))]; w = smooth(clamp((f - .7) / .3)); a, b = (mix(SK[k_][q], SK[k_ + 1][q], w) for q in (0, 1)); at = v.get("at", dur * .78)
    p.rr(60, 620, 420, 1120, 0, grad(640, 1100, a, b), None)          # the window
    with inside(p, skia.Path().addRect(skia.Rect.MakeLTRB(86, 646, 394, 1094))):
        dy = (se * 6) % 1; sx, sy = 86 + 308 * dy, 900 - 210 * math.sin(math.pi * dy); p.ell(sx, sy, 30, None, (255, 240, 170), None); p.glow(sx, sy, 130, (255, 236, 150), .7)          # days fly by
        kiez.vista(p, 86, 646, 394, 1094, 1.0)
        cr = [(236, 244, 255), (250, 190, 210), (90, 170, 90), (232, 130, 50), (236, 244, 255)]; cc = mix(cr[k_], cr[k_ + 1], w); p.limb([(330, 1100), (324, 1000), (336, 920)], (90, 64, 56), 17); r = R(3); [p.ell(330 + 74 * (r.random() - .5) * 1.6, 880 + 90 * (r.random() - .5) * 1.5, 26 + 14 * r.random(), None, mix(cc, WHITE, .25 * r.random()), ol(cc), 3) for _ in range(13)]
        for q in range(26):
            z = r.random(); yy = 640 + (r.random() * 460 + t * (90 + 60 * z)) % 460; xx = 86 + (r.random() * 308 + 30 * math.sin(t * 2 + q)) % 308
            if k_ in (0,) : p.ell(xx, yy, 5 + 3 * z, None, WHITE, None, a=.95)
            elif k_ in (1, 3): q_ = p.at(xx, yy, 1, rot=200 * t + 40 * q); q_.__enter__(); q % 2 and p.ell(0, 0, 9, 5, cc, None, a=.9); q_.__exit__()
    p.image(_sala(), 0, 0); p.path(poly([(86, 1330), (394, 1330), (700, 1800), (260, 1800)]), (*b, 255), None, a=.30, blur=16, mode="Screen")
    # clock with racing hands, display
    p.c.save(); clock(p, 566, 742, 76, lt * 9); p.c.restore(); n0, n1 = v.get("de", 611), v.get("a", 733); n = int(n0 + (n1 - n0) * smooth(u)); pz = v.get("at", 0) is not None and lt > at
    p.rr(486, 560, 646, 640, 0, None, None); p.line([(870, 380), (870, 520)], (90, 90, 100), 9); p.rr(690, 512, 1050, 646, 12, (24, 24, 32), (90, 92, 110), 7); tx = v.get("fi", "PAUSE") if pz else str(n); p.text(870, 578, tx, 104, (255, 80, 60), max_w=320, a=1 if not pz or math.sin(t * 11) > -.5 else .25); p.glow(870, 578, 230, (255, 70, 50), .4)
    # chairs
    for i in range(4):
        x = 214 + 226 * i; p.line([(x - 60, 1462), (x - 66, 1560)], (90, 92, 104), 10); p.line([(x + 60, 1462), (x + 66, 1560)], (90, 92, 104), 10); p.path(spline([(x - 84, 1290), (x - 70, 1210), (x, 1196), (x + 70, 1210), (x + 84, 1290), (x + 80, 1430), (x - 80, 1430)], True), grad(1196, 1430, (244, 150, 60), (206, 100, 44)), INK, 6); p.path(spline([(x - 90, 1424), (x, 1410), (x + 90, 1424), (x + 86, 1466), (x, 1476), (x - 86, 1466)], True), (250, 166, 76), INK, 6)
    p.line([(130, 1494), (950, 1494)], (90, 92, 104), 12); am = (170, 180, 160); key = [((255, 246, 214), -8, -5, .8)]; shd = ((50, 40, 80), 12, 6, .4)
    # the neighbours: one leaves for good, one is only a skeleton-thin newspaper by the end
    gone = _k(lt, dur * .30, .7); L = cara("boss"); L["tall"] = 1.0
    po = dict(sit=True, lean=0, head=22 + 8 * math.sin(t), an=(16, 122), af=(10, 108), ln=(70, 4), lf=(62, -6)) if gone <= 0 else "walk"
    if gone < 1: fig(p, 880 + 420 * gone, 1440 + (130 if gone > 0 else 0), 1.42, L, po, "side" if gone else "q", t, am, .16, key, shd, face="sad", eyes="open")
    M = who(26, style="bun", hair=mix((120, 74, 62), (214, 210, 216), u), cut="knit", top=(214, 110, 146), legs=(70, 76, 92), bottom="slim", beard=False, lips=(180, 60, 80), glasses=True); M["tall"] = 1.0
    def scarf(z, x, y, b): z.path(spline([(x - 14, y - 6), (x + 14, y - 6), (x + 18 + 5 * math.sin(t * 2), y + 40 + 150 * u), (x - 10 + 5 * math.sin(t * 2), y + 44 + 150 * u)], True), (240, 190, 70), INK, 3); [z.line([(x - 11, y + 16 * j), (x + 14, y + 16 * j)], (214, 80, 80), 5) for j in range(1, int(1 + 9.5 * u))]; z.line([(x - 26, y - 22), (x + 16, y + 2)], (200, 200, 214), 5); z.line([(x + 26, y - 22), (x - 14, y + 2)], (200, 200, 214), 5)
    fig(p, 666, 1440, 1.42, M, dict(sit=True, lean=0, head=14, an=(26, 96 + 8 * math.sin(t * 9)), af=(18, 92 - 8 * math.sin(t * 9)), ln=(66, 4), lf=(58, -6)), "q", t, am, .16, key, shd, face="flat", hold=scarf)          # she knits a scarf that gets longer and longer
    # the plant that grows up
    g = smooth(u); px, py = 124, 1610; p.path(soft([(px - 62, py - 92), (px + 62, py - 92), (px + 46, py), (px - 46, py)], 8), (206, 104, 74), INK, 6); hh = 40 + 560 * g; p.limb([(px, py - 90), (px + 10 * math.sin(t), py - 90 - hh * .5), (px + 26 * g, py - 90 - hh)], mix((90, 160, 80), (110, 78, 56), g), 9 + 17 * g, INK, 4); r = R(8)
    for q in range(26): e = q / 26; m = clamp(g * 1.5 - e * .5); m > .05 and (lambda a_, y_: p.path(spline([(px + 20 * g, y_), (px + math.cos(a_) * 66 * m, y_ - 36 * m), (px + math.cos(a_) * 140 * m, y_ - 10 + 26 * math.sin(a_ * 3)), (px + math.cos(a_) * 66 * m, y_ + 12)], True), mix((80, 160, 84), (130, 196, 100), r.random()), (40, 80, 60), 3.4))(q * 2.4 + .1 * math.sin(t * 2), py - 110 - hh * (.35 + .65 * e))
    # Bärli
    tired = u > .45; e = "shock" if pz and lt < at + .8 else "sad" if pz else "sleepy" if .5 < u < .8 else "grumpy" if tired else "happy"; bear(p, 400, 1520, 268, e, (212, 40), (.5, -.6), 0, 0, v.get("roba", "office"), None, None, t, rot=(5 * math.sin(t * 1.2) if tired else 0), amb=am, ka=.10, rims=key, shade=shd, sh=0)
    if u > .3:          # the beard
        q = clamp((u - .3) / .6); bx, by = 400 + 6 * math.sin(t * 1.2) * tired, 1310; B = spline([(bx - 58, by - 4), (bx - 20, by + 12), (bx + 20, by + 12), (bx + 58, by - 4), (bx + 50, by + 40 + 60 * q), (bx + 12 + 8 * math.sin(t * 2), by + 50 + 170 * q), (bx - 34, by + 50 + 90 * q)], True); p.path(B, (226, 222, 226), (120, 112, 130), 4, a=clamp(q * 4)); [p.curve([(bx + z, by + 14), (bx + z * .9, by + 40 + 50 * q), (bx + z * .4 + 8 * math.sin(t * 2), by + 50 + 130 * q)], None, (170, 164, 176), 3, .8 * clamp(q * 4)) for z in (-34, -12, 12, 34)]
    with p.at(566, 1372, 1, rot=8 + 3 * math.sin(t * 2)): p.path(poly([(-50, -62), (50, -62), (50, 50)] + [(50 - 10 * j, 50 + 8 * (j % 2)) for j in range(11)]), (252, 250, 240), INK, 5); p.text(0, -36, "NR.", 24, (120, 116, 130)); p.text(0, 8, str(v.get("num", 734)), 58, INK, max_w=88)
    if u > .5: cobweb(p, 1050, 660, 210 * clamp((u - .5) * 3), -1, 1, .7); spider(p, 960, 900 + 30 * math.sin(t * 1.4), .8, t, 660) if u > .7 else None
    if v.get("diu"): board(p, 740, 1650, v["diu"], 1.15, (232, 60, 60), WHITE, ease_back(prog(lt, v.get("diu_at", at + .2), .35)), -4)

# ------------------------------------------------------------------ 9. free museum
@functools.lru_cache(1)
def _museu():
    def d(p):
        p.rr(0, 0, W, 1420, 0, grad(0, 1420, (58, 112, 104), (44, 134, 118), (34, 104, 96)), None); r = R(3)
        for i in range(12):
            for j in range(13): x, y = 46 + i * 92 + 46 * (j % 2), 60 + j * 92; p.path(spline([(x, y - 26), (x + 15, y), (x, y + 26), (x - 15, y)], True), None, (70, 140, 126), 3, .35); p.ell(x, y, 4, None, (90, 160, 140), None, a=.4)
        p.rr(0, 1200, W, 1420, 0, (92, 56, 48), INK, 6); [p.rr(24 + 180 * i, 1232, 180 + 180 * i, 1390, 4, (112, 70, 58), dark((92, 56, 48), .4), 5) for i in range(6)]; p.rr(0, 1186, W, 1212, 3, (136, 88, 66), INK, 5)
        p.rr(0, 1420, W, H, 0, grad(1420, H, (150, 96, 66), (84, 50, 48)), INK, 6)
        for j in range(9):          # parquet
            y0, y1 = 1420 + 5 * j * j + 14 * j, 1420 + 5 * (j + 1) ** 2 + 14 * (j + 1)
            for i in range(-9, 10): a0, a1 = 120 + 14 * j, 120 + 14 * (j + 1); s_ = .5 * (j % 2); p.poly([(540 + (i + s_) * a0, y0), (540 + (i + 1 + s_) * a0, y0), (540 + (i + 1 + s_) * a1, y1), (540 + (i + s_) * a1, y1)], mix((166, 106, 70), (128, 78, 58), r.random()), (74, 44, 42), 2.6)
    return layer(W, H, d)
def _marc(p, x0, y0, x1, y1):
    """Gold frame."""
    g = (222, 172, 72); p.rr(x0 - 6, y0 + 8, x1 + 18, y1 + 26, 6, (4, 10, 16), None, a=.5, blur=14); p.rr(x0 - 34, y0 - 34, x1 + 34, y1 + 34, 8, grad(y0, y1, light(g, .3), g, dark(g, .3)), INK, 6); p.rr(x0 - 16, y0 - 16, x1 + 16, y1 + 16, 4, None, dark(g, .4), 5)
    for x, y in ((x0 - 24, y0 - 24), (x1 + 24, y0 - 24), (x0 - 24, y1 + 24), (x1 + 24, y1 + 24)): p.ell(x, y, 20, None, light(g, .2), INK, 4); p.ell(x, y, 9, None, dark(g, .2), None)
    [p.ell(x0 + (x1 - x0) * k / 8, y0 - 25, 6, None, dark(g, .25), None) for k in range(1, 8)]; [p.ell(x0 + (x1 - x0) * k / 8, y1 + 25, 6, None, dark(g, .25), None) for k in range(1, 8)]
def museu(p, lt, dur, v, t, first):
    """Old portraits follow Bärli with their eyes; at `at` the ticket price flips to €0 and the paintings party inside their frames; the guard pretends to see nothing, then joins in. abans / ara: prices (default €14, €0)."""
    at = v.get("at", dur * .5); q = _k(lt, at, .3); p.image(_museu(), 0, 0); wx = 170 + 640 * smooth(clamp(lt / max(.1, at))) ; am = (90, 130, 120)
    P3 = [(96, 640, 330, 960, 0), (424, 600, 700, 990, 1), (794, 640, 1000, 960, 2)]
    for x0, y0, x1, y1, k in P3:
        _marc(p, x0, y0, x1, y1); c = [(86, 60, 52), (52, 62, 84), (70, 80, 56)][k]; cx, cy = (x0 + x1) / 2, y1; dr = clamp((wx - cx) / 340, -1, 1)
        with inside(p, skia.Path().addRect(skia.Rect.MakeLTRB(x0, y0, x1, y1))):
            p.rr(x0, y0, x1, y1, 0, skia.GradientShader.MakeRadial((cx, y0 + 130), 330, [rgba(light(c, .35)), rgba(dark(c, .3))]), None)
            if q: [p.ell(x0 + (x1 - x0) * R(k * 9 + m).random(), y0 + (y1 - y0) * R(k * 9 + m + 40).random(), 20 + 12 * _beat(t, m), None, NEON[(m + int(t * 3)) % 5], None, a=.4 * q, blur=9) for m in range(9)]
            L = [who(3, style="wavy", hair=(110, 70, 50), cut="dress", top=(130, 40, 56), skin=(250, 222, 190), lips=(180, 60, 70), beard=False, glasses=False, earring=True), who(14, style="curly", hair=(226, 222, 214), cut="coat", top=(40, 56, 100), under=(240, 236, 226), sleeve=1, skin=(242, 200, 168), beard=False, lips=None, glasses=False, earring=False), who(8, style="short", hair=(70, 54, 48), cut="coat", top=(66, 52, 44), sleeve=1, skin=(208, 150, 110), beard=True, lips=None, glasses=False, earring=False)][k]; L["tall"] = 1.0
            if q > .4: L["shades"] = k != 0
            po = dict(lean=0, head=2 * math.sin(t + k), an=(6, 30), af=(-6, -30), ln=(3, 0), lf=(-3, 0)) if q < .4 else dict(lean=8 * math.sin(t * 6.6 + k), head=-10 * math.sin(t * 6.6 + k), an=(130 + 12 * math.sin(t * 6.6), 172), af=(-60 - 60 * (k % 2), -160 + 12 * math.sin(t * 6.6)), ln=(3, 0), lf=(-3, 0))
            s_ = 1.5 if k == 1 else 1.28; fig(p, cx, cy + s_ * 205, s_, L, po, "front", t, (230, 190, 130), .07, [((255, 230, 170), -4, -8, .8)], ((40, 24, 30), 10, 8, .5), face="flat" if q < .4 else "open", look=dr * 1.9, eyes="open" if q < .4 else "happy" if k == 0 else "open", talk=.6)
            if q < .5: r = R(k); [p.line([(x0 + (x1 - x0) * r.random(), y0 + (y1 - y0) * r.random()) for _ in range(1)] + [(x0 + (x1 - x0) * r.random(), y0 + (y1 - y0) * r.random())], (30, 20, 20), 1.6, .10) for _ in range(16)]          # cracks in the varnish
        p.rr(cx - 46, y1 + 58, cx + 46, y1 + 84, 3, (222, 190, 110), INK, 3); p.poly([(cx - 26, y0 - 86), (cx + 26, y0 - 86), (cx + 46, y0 - 58), (cx - 46, y0 - 58)], (210, 170, 80), INK, 4); p.c.drawPath(poly([(cx - 40, y0 - 58), (cx + 40, y0 - 58), (x1 + 60, y1 + 60), (x0 - 60, y1 + 60)]), p.paint(grad(y0 - 58, y1 + 60, (255, 236, 170, 200), (255, 236, 170, 0)), .34, blur=16, mode="Screen"))
    # rope, guard, ticket sign
    G = cara("inspector"); G["tall"] = 1.0; g2 = lt > at + .8; G["shades"] = g2; gj = 24 * abs(math.sin(t * 6.6)) * g2; p.ell(960, 1622, 100, 17, (8, 4, 14), None, a=.5, blur=9)
    fig(p, 960, 1618 - gj, 1.42, G, dict(lean=9 * math.sin(t * 6.6), head=-10 * math.sin(t * 6.6), an=(60 + 20 * math.sin(t * 6.6), 150), af=(-130, -172 + 14 * math.sin(t * 6.6)), ln=(9 * math.sin(t * 6.6), 0), lf=(-9 * math.sin(t * 6.6), -12)) if g2 else dict(lean=0, head=(3 * math.sin(t) if q < .4 else 5 * math.sin(t * 6.6)), an=(8, 20), af=(-8, -20), ln=(4, 0), lf=(-6 + (6 * abs(math.sin(t * 6.6)) if q > .4 else 0), 0)), "front", t, am, .22, [((255, 236, 170), -5, -8, .7)], ((20, 16, 50), 10, 6, .45), face="open" if g2 else "flat", look=-1.4 if q < .4 else 1.6)
    for a in (60, 330, 600): p.rr(a - 9, 1390, a + 9, 1560, 3, (222, 180, 90), INK, 5); p.ell(a, 1384, 17, None, (240, 204, 110), INK, 5); p.ell(a, 1564, 40, 11, (200, 156, 70), INK, 5)
    for a in (60, 330): p.curve([(a, 1410), (a + 135, 1490 + 6 * math.sin(t * 2)), (a + 270, 1410)], None, INK, 26); p.curve([(a, 1410), (a + 135, 1490 + 6 * math.sin(t * 2)), (a + 270, 1410)], None, (180, 36, 56), 17)
    wk = lt < at; bear(p, wx, 1660 - (14 * abs(math.sin(t * 8)) if wk else 26 * abs(math.sin(t * 6.6))), 290, "normal" if wk else "party", (214, -34) if wk else (150, 30), (.2, -.9) if wk else (0, 0), 0 if wk else .6, .3, v.get("roba", "tourist"), "bucket", None, t, rot=5 * math.sin(t * 8) if wk else 8 * math.sin(t * 6.6), amb=am, ka=.16, rims=[((255, 236, 170), 0, -9, .8)], shade=((20, 16, 50), 8, 10, .4))
    fl = lt - at; sx_ = abs(math.cos(math.pi * clamp(fl / .35))) if 0 < fl < .35 else 1; new = fl > .175
    with p.at(236, 1180, 1.42 + .12 * _bump(lt, at + .15, .3), rot=-4, sx=max(.05, sx_)): p.rr(-124, -84, 132, 92, 12, (0, 0, 0), None, a=.35, blur=9); p.rr(-128, -88, 128, 88, 12, (80, 196, 120) if new else (250, 246, 234), INK, 6); p.text(0, -50, v.get("rotul", "TICKET"), 34, WHITE if new else (120, 116, 130), max_w=220); p.text(0, 26, v.get("ara", "€0") if new else v.get("abans", "€14"), 104, WHITE if new else INK, max_w=220)
    if q: r = R(5); [(lambda a_: (a_.__enter__(), p.rr(-8, -5, 8, 5, 1, NEON[m % 5], None), a_.__exit__()))(p.at(W * r.random(), 500 + (1200 * r.random() + 330 * (lt - at)) % 1200, 1, rot=360 * r.random() + 200 * t)) for m in range(60)]; grade(p, NEON[int(t * 3.3) % 5], .10 * q)

# ------------------------------------------------------------------ 10. the club in close-ups
def _botes(p, u, t, c):
    """Platform boots stamping in a puddle, seen from the floor."""
    p.rr(0, 0, W, H, 0, grad(0, H, dark(c, .82), dark(c, .35), dark(c, .85)), None); bokeh(p, 7, (0, 200, W, 1100), [c, light(c, .4), (255, 220, 170)], 22, (30, 110), t, .55); [beam(p, 160 + 260 * k, -60, 90 + 24 * math.sin(t * 1.4 + k * 2), 1700, 10, 130, light(c, .3), .30, 14) for k in range(4)]
    for k, (x, s_) in enumerate(((150, .55), (930, .6), (610, .5))): z = 26 * _beat(t, k); p.c.save(); p.c.translate(x, 1330 - z); p.c.scale(s_, s_); _bota(p, (30, 24, 44), c, .5, (k + 1) % 3); p.c.restore()
    p.rr(0, 1330, W, H, 0, grad(1330, H, dark(c, .55), (10, 6, 20)), None, a=.92); p.ell(540, 1560, 620, 150, light(c, .2), None, a=.35, blur=30)
    st = (t * 2.1) % 1; up = 150 * math.sin(math.pi * clamp(st / .62)) if st < .62 else 0
    for x, z, cc in ((330, 0, (34, 30, 44)), (730, up, (34, 30, 44))): p.ell(x + 30, 1560, 210 - z * .4, 32, (0, 0, 8), None, a=.6, blur=12); p.c.save(); p.c.translate(x, 1546 - z); p.c.rotate(-z * .06); _bota(p, cc, c, 1, 0); p.c.restore()
    if st > .62: e = (st - .62) / .38; [p.ell(760 + 330 * math.cos(math.pi * (1 + k / 13)) * (.4 + e), 1556 + 360 * math.sin(math.pi * (1 + k / 13)) * e * (1.25 - e) * 1.3 - 10, 13 * (1.2 - e), 18 * (1.2 - e), light(c, .6), None, a=1 - e * .6) for k in range(14)]; p.ell(760, 1562, 220 + 300 * e, 30 + 40 * e, None, light(c, .7), 7, a=1 - e)
def _bota(p, col, c, k, cama=0):
    d = taper([(-6, -2900), (0, -1500), (4, -1000), (-6, -600)], (420, 330, 250, 178)); part(p, d, [(196, 140, 110), (52, 44, 70), (120, 80, 62)][cama], 7)
    with inside(p, d):
        if cama != 1: [p.line([(-880 + 46 * j, -2900), (180 + 46 * j, -560)], (20, 14, 28), 5, .85) or p.line([(880 - 46 * j, -2900), (-180 - 46 * j, -560)], (20, 14, 28), 5, .85) for j in range(-6, 30)]          # fishnet
        else: [p.curve([(-110, -1300 + 160 * j), (0, -1270 + 160 * j), (100, -1310 + 160 * j)], None, (30, 24, 46), 9, .6) for j in range(5)]
        p.curve([(-110, -1500), (-84, -1000), (-70, -600)], None, light(c, .4), 16, .7 * k, blur=3)
    part(p, spline([(-96, -640), (100, -640), (112, -330), (96, -190), (-96, -190), (-116, -330)], True), col, 7); part(p, spline([(-104, -200), (92, -206), (150, -130), (262, -104), (286, -40), (-112, -40)], True), col, 7); part(p, soft([(-122, -46), (296, -46), (288, 14), (-116, 14)], 14), (20, 18, 28), 7); [p.line([(-96 + 44 * j, -34), (-96 + 44 * j, 10)], light(c, .2), 7, .8) for j in range(9)]
    [(p.line([(-12, -590 + 62 * j), (94, -606 + 62 * j)], (214, 214, 226), 11), p.ell(-14, -590 + 62 * j, 11, None, (190, 190, 206), INK, 4), p.ell(96, -606 + 62 * j, 11, None, (190, 190, 206), INK, 4)) for j in range(7)]; p.curve([(-88, -620), (-98, -330), (-84, -210)], None, light(c, .45), 12, .9 * k); p.curve([(150, -118), (250, -92), (272, -56)], None, light(c, .5), 10, .8 * k)
def _ulleres(p, u, t, c):
    """Mirror sunglasses fill the screen; the whole club dances in the lenses."""
    sk = (214, 156, 118); p.rr(0, 0, W, H, 0, grad(0, H, dark(c, .55), (50, 20, 70), (20, 10, 34)), None); bokeh(p, 5, (0, 0, W, H), [c, (90, 220, 255), (255, 90, 190)], 24, (40, 130), t, .5); nod = 16 * _beat(t); r = R(4)
    p.c.save(); p.c.translate(0, nod * .4); part(p, spline([(330, 1500), (350, 1760), (60, 1850), (-60, H + 60), (1140, H + 60), (1020, 1850), (730, 1760), (750, 1500)], True), dark(sk, .16), 8); p.path(spline([(360, 1560), (540, 1690), (720, 1560), (730, 1720), (540, 1790), (350, 1720)], True), dark(sk, .55), None, a=.45, blur=24)
    p.path(spline([(-80, 1960), (60, 1840), (330, 1790), (540, 1880), (750, 1790), (1020, 1840), (1160, 1960)], False), None, INK, 40); [p.ell(140 + 100 * k, 1846 + 40 * abs(math.sin(k)), 15, None, (230, 230, 240), INK, 4) for k in range(9)]; p.c.restore()          # spiked collar
    p.c.save(); p.c.translate(0, nod); hr = (40, 226, 190)
    for sd in (-1, 1): part(p, spline([(540 + sd * 384, 850), (540 + sd * 470, 800), (540 + sd * 492, 900), (540 + sd * 446, 1040), (540 + sd * 384, 1060)], True), dark(sk, .08), 7); p.curve([(540 + sd * 410, 870), (540 + sd * 452, 860), (540 + sd * 436, 980)], None, dark(sk, .5), 7, .7); [p.ell(540 + sd * (446 - 6 * k), 1064 + 44 * k, 25 - 4 * k, None, None, (240, 240, 250), 9) for k in range(3)]
    F = spline([(150, 820), (170, 520), (350, 330), (540, 290), (730, 330), (910, 520), (930, 820), (908, 1120), (800, 1400), (640, 1560), (540, 1580), (440, 1560), (280, 1400), (172, 1120)], True); part(p, F, sk, 8)
    with inside(p, F):
        p.ell(120, 1000, 190, 700, c, None, a=.55, blur=60); p.ell(980, 1000, 170, 700, (70, 40, 150), None, a=.65, blur=60); [p.ell(x, 1240, 120, 74, (244, 90, 110), None, a=.42, blur=28) for x in (292, 788)]; p.ell(540, 1150, 46, 120, light(sk, .5), None, a=.35, blur=22); p.ell(540, 1540, 120, 34, light(sk, .4), None, a=.4, blur=18); p.path(spline([(120, 560), (540, 470), (960, 560), (960, 640), (540, 560), (120, 640)], True), dark(sk, .5), None, a=.4, blur=18)
        [p.star(200 + 170 * r.random() + 510 * (k % 2), 1160 + 150 * r.random(), 7 + 13 * r.random(), light(NEON[k % 5], .55 + .4 * math.sin(t * 6 + k))) for k in range(30)]
    for k in range(15):          # a spiky crest, strand by strand
        u_ = k / 14; x = 170 + 740 * u_; an = -34 + 68 * u_ + 4 * math.sin(t * 6.6 + k); h = 300 + 90 * math.sin(k * 2.2); q_ = p.at(x, 560 - 210 * math.sin(math.pi * u_), 1, rot=an); q_.__enter__(); part(p, spline([(-58, 60), (-46, -h * .5), (6, -h), (44, -h * .45), (60, 60), (0, 96)], True), mix(hr, (30, 120, 210), .7 * (k % 3) / 2), 6); [p.curve([(z, 50), (z * .8, -h * .4), (6, -h * .85)], None, light(hr, .5) if z < 0 else (10, 110, 120), 5, .6) for z in (-24, 20)]; q_.__exit__()
    [p.path(spline([(540 + sd * 90, 752), (540 + sd * 230, 700), (540 + sd * 380, 752), (540 + sd * 230, 726)], True), (24, 90, 90), INK, 5) for sd in (-1, 1)]          # eyebrows
    p.path(spline([(470, 1230), (500, 1200), (540, 1212), (580, 1200), (610, 1230), (580, 1262), (540, 1256), (500, 1262)], True), dark(sk, .10), None); p.curve([(462, 1220), (470, 1254), (506, 1250), (540, 1268), (574, 1250), (610, 1254), (618, 1220)], None, dark(sk, .55), 8); p.curve([(600, 1080), (596, 1150), (616, 1210)], None, dark(sk, .4), 7, .6); p.ell(616, 1262, 15, None, None, (240, 240, 250), 7)
    ja = 20 * _beat(t); p.path(spline([(410, 1396), (478, 1356), (540, 1372), (602, 1356), (670, 1396), (610, 1440 + ja), (540, 1456 + ja), (470, 1440 + ja)], True), (200, 40, 100), ol((200, 40, 100)), 7); p.path(spline([(434, 1396), (540, 1388), (646, 1396), (540, 1404 + ja)], True), (80, 12, 44), None); ja > 6 and p.rr(480, 1390, 600, 1396 + ja * .4, 4, WHITE, None); p.curve([(486, 1424 + ja), (540, 1434 + ja), (590, 1424 + ja)], None, WHITE, 7, .55)
    for sd in (-1, 1):
        cx = 540 + sd * 214; d = soft([(cx - 192, 800 - 26 * (sd < 0)), (cx + 192, 800 - 26 * (sd > 0)), (cx + 176 - 10 * sd, 1030), (cx + 60, 1090), (cx - 60, 1090), (cx - 176 - 10 * sd, 1030)], 60); p.path(d, (16, 10, 30), None)
        with inside(p, d):
            p.rr(cx - 220, 780, cx + 220, 1110, 0, grad(790, 1100, dark(c, .5), c, (255, 200, 150)), None); [beam(p, cx + 90 * (k - 1), 790, 90 + 34 * math.sin(t * 2.4 + k * 2), 330, 4, 46, WHITE, .5, 7) for k in range(3)]; p.rr(cx - 70, 930, cx + 70, 1010, 5, (20, 14, 36), None); p.ell(cx, 905, 24, 28, (20, 14, 36), None); p.limb([(cx + 20, 950), (cx + 64, 910), (cx + 76, 850 - 26 * _beat(t))], (20, 14, 36), 15, None)
            for k in range(9): x = cx - 190 + 47 * k; h = 40 + 26 * _beat(t, k * 1.3); p.ell(x, 1080 - h, 21, 24, (20, 12, 34), None); p.rr(x - 26, 1100 - h, x + 26, 1140, 14, (20, 12, 34), None); k % 2 and p.limb([(x + 16, 1110 - h), (x + 30, 1070 - h), (x + 18, 1020 - h - 16 * _beat(t, k))], (20, 12, 34), 13, None)
            p.path(poly([(cx - 170, 1100), (cx - 60, 780), (cx + 0, 780), (cx - 110, 1100)]), WHITE, None, a=.22)
        p.path(d, None, INK, 30); p.path(d, None, (240, 240, 250), 13)
    p.curve([(490, 880), (540, 856), (590, 880)], None, INK, 30); p.curve([(490, 880), (540, 856), (590, 880)], None, (240, 240, 250), 13); p.c.restore()
def _segell(p, u, t, c):
    """The stamp comes down on a wrist and glows under black light."""
    p.rr(0, 0, W, H, 0, grad(0, H, (16, 8, 50), (60, 20, 130), (14, 8, 44)), None); bokeh(p, 9, (0, 0, W, 900), [(120, 60, 255), (255, 60, 190), (70, 190, 255)], 20, (30, 100), t, .5); sk = (150, 110, 160)
    sk = (168, 118, 150)
    part(p, taper([(1200, 1560), (900, 1370), (620, 1240)], (380, 330, 290), start=False), sk, 9)
    for k, (a, b, e, f, g, h, w_) in enumerate(((250, 1000, 120, 960, 10, 990, 84), (226, 1100, 70, 1080, -50, 1110, 88), (230, 1200, 74, 1200, -40, 1230, 84), (262, 1296, 130, 1316, 36, 1350, 74))): part(p, taper([(a + 60, b), (e, f), (g, h)], (w_ * 1.06, w_, w_ * .8)), sk, 8); p.ell(g - 6 + 14, h, 25, 20, (120, 255, 190), INK, 5); p.curve([(e + 6, f - w_ * .3), (e - 6, f), (e + 6, f + w_ * .3)], None, dark(sk, .3), 5)
    part(p, taper([(600, 1040), (480, 900), (350, 842)], (124, 96, 70)), sk, 8); p.ell(352, 838, 24, 20, (120, 255, 190), INK, 5)
    part(p, spline([(700, 1090), (560, 1000), (400, 950), (270, 980), (226, 1100), (232, 1240), (300, 1350), (470, 1400), (650, 1390), (760, 1330)], True), sk, 9, 0) if False else p.path(spline([(720, 1100), (560, 1000), (400, 950), (270, 980), (226, 1100), (232, 1240), (300, 1350), (470, 1400), (650, 1390), (770, 1330)], False), sk, INK, 9); [p.curve([(270, y_ - 18), (286, y_), (270, y_ + 18)], None, dark(sk, .28), 5) for y_ in (1010, 1104, 1200, 1290)]
    for q_, c_ in enumerate(((255, 90, 170), (90, 220, 255), (255, 220, 100))): p.path(taper([(742 + 46 * q_, 1120 + 24 * q_), (700 + 46 * q_, 1250 + 24 * q_), (690 + 46 * q_, 1382 + 26 * q_)], (24, 26, 24)), c_, INK, 5)
    ex = smooth(clamp((u - .66) / .14))
    if ex > 0:          # the black light finds the stamps of the other nights
        beam(p, 1120, 640, 118, 1000, 60, 560, (150, 90, 255), .55 * ex, 24)
        for q_, (x_, y_, l_, a_) in enumerate(((880, 1352, "FRI", 24), (996, 1424, "THU", 30))):
            with p.at(x_, y_, ease_back(clamp((u - .70 - .07 * q_) / .10)), rot=a_): p.ell(0, 0, 60, None, None, (150, 255, 170), 8); p.text(0, 2, l_, 50, (190, 255, 200))
    p.path(taper([(330, 1080), (450, 1190), (520, 1330)], (60, 200, 60)), light(sk, .3), None, a=.35, blur=26); q = smooth(clamp((u - .30) / .12)); off = smooth(clamp((u - .55) / .2)); hit = _bump(u, .40, .10)
    if u > .42: a = 1.0; [p.glow(480, 1190, 330, (90, 255, 150), .34 + .1 * math.sin(t * 8))]; p.ell(480, 1190, 128, None, (70, 44, 110), None, a=.75, blur=10); s_ = p.at(480, 1190, 1, rot=-18); s_.__enter__(); p.ell(0, 0, 136, None, None, (150, 255, 170), 13); p.ell(0, 0, 112, None, None, (150, 255, 170), 5); p.text(0, -40, "IN", 96, (190, 255, 200)); p.text(0, 46, "BERLIN", 56, (190, 255, 200)); [p.star(118 * math.cos(k * .785), 118 * math.sin(k * .785), 9, (190, 255, 200)) for k in range(8)]; s_.__exit__()
    y = 1190 - 620 * (1 - q) - 760 * off + 10 * hit
    with p.at(480 + 60 * (1 - q) + 120 * off, y, 1, rot=-18 + 16 * (1 - q)): part(p, soft([(-150, -70), (150, -70), (158, 6), (-158, 6)], 16), (60, 46, 70), 8); part(p, spline([(-44, -70), (-34, -170), (-76, -270), (0, -340), (76, -270), (34, -170), (44, -70)], True), (196, 110, 70), 8); [part(p, taper([(250, -330 + 58 * j), (90, -290 + 50 * j), (-20, -270 + 48 * j)], (66, 62, 50)), (232, 184, 146), 6) for j in range(3)]; part(p, taper([(330, -240), (700, -460)], (230, 300), end=False), (28, 24, 40), 8)
    if hit: [p.line([(480 + 210 * math.cos(k * .52), 1190 + 210 * math.sin(k * .52)), (480 + 300 * math.cos(k * .52), 1190 + 300 * math.sin(k * .52))], WHITE, 11, hit) for k in range(12)]
def _altaveu(p, u, t, c):
    """A speaker cone pumping; dust and a plastic cup jump with every kick."""
    p.rr(0, 0, W, H, 0, grad(0, H, dark(c, .78), dark(c, .55), dark(c, .85)), None); r = R(8); [p.ell(W * r.random(), H * r.random(), 2.4, None, (90, 84, 104), None, a=.5) for _ in range(500)]; st = (t * 2.1) % 1; k = math.exp(-st * 5.5)
    p.rr(40, 420, 1040, 1700, 30, grad(420, 1700, mix((66, 58, 80), c, .22), mix((26, 22, 36), c, .12)), INK, 12); [p.ell(x, y, 22, None, (130, 128, 146), INK, 5) or p.line([(x - 12, y - 12), (x + 12, y + 12)], INK, 6) for x in (100, 980) for y in (480, 1640)]; cx, cy = 540, 1060; p.glow(cx, cy, 760, c, .55 + .45 * k)
    p.ell(cx, cy, 440, None, (30, 26, 38), INK, 12); p.ell(cx, cy, 418, None, None, light(c, .1), 12, .5 + .5 * k); [p.ell(cx, cy, z, None, (56 + 5 * j, 50 + 5 * j, 66 + 6 * j), INK, 5) for j, z in enumerate((396 + 8 * k, 366 + 12 * k, 336 + 18 * k))]
    p.ell(cx, cy, 306 + 26 * k, None, skia.GradientShader.MakeRadial((cx - 80, cy - 100), 420, [rgba((120, 112, 136)), rgba((44, 38, 54)), rgba((20, 16, 28))]), INK, 6); [p.ell(cx, cy, z + 26 * k * z / 300, None, None, (20, 16, 28), 3, .5) for z in range(150, 300, 22)]; p.ell(cx, cy + 6, 126 + 30 * k, None, skia.GradientShader.MakeRadial((cx - 50, cy - 60), 200, [rgba(light(c, .5)), rgba(dark(c, .3)), rgba(dark(c, .7))]), INK, 7); p.ell(cx - 44, cy - 54, 30, 18, WHITE, None, a=.6, blur=5)
    for j in range(3): e = (st + j * .33) % 1; p.ell(cx, cy, 440 + 520 * e, None, None, light(c, .3), 12 * (1 - e), a=.7 * (1 - e))
    for j in range(60): a = r.random() * math.tau; z = 150 + 330 * r.random() + 160 * (1 - math.exp(-st * 4)) * r.random(); p.ell(cx + z * math.cos(a), cy + z * math.sin(a) - 60 * math.sin(math.pi * st), 3 + 5 * r.random(), None, light(c, .7), None, a=.9 - .6 * st)
    y = 1560 - 90 * math.sin(math.pi * clamp(st / .5)) * (st < .5)
    with p.at(800, y, 1, rot=10 * k): p.path(soft([(-66, -170), (66, -170), (50, 10), (-50, 10)], 10), (236, 244, 250), INK, 6, a=.75); p.path(soft([(-60, -110), (60, -110), (49, 4), (-49, 4)], 8), (250, 190, 70), None, a=.85); p.ell(0, -112, 60, 11, (255, 240, 210), None); [p.ell(-40 + 28 * j, -190 - 60 * k * (1 + j % 2), 8, 11, (250, 200, 90), INK, 3) for j in range(4) if st < .4]
def detalls(p, lt, dur, v, t, first):
    """The club told in close-ups, one cut every `pas` seconds (default: the scene divided by the list), from `des` on: what = list of "botes" (platform boots stamp in a puddle), "ulleres" (the dance floor in mirror glasses), "segell" (door stamp under black light), "altaveu" (speaker cone). No crowd, no faces in a row."""
    W4 = v.get("what") or ["altaveu", "botes", "segell", "ulleres"]; n = len(W4); t0 = v.get("des", 0); st = v.get("pas") or (dur - t0) / n; lt = max(0, lt - t0); k = min(n - 1, int(lt / st)); u = clamp((lt - k * st) / st); c = v.get("color") or [(255, 70, 150), (70, 160, 255), (160, 90, 255), (255, 120, 60)][k % 4]
    p.c.save(); z = 1 + .035 * u; p.c.translate(540, 1100); p.c.scale(z, z); p.c.translate(-540, -1100); {"botes": _botes, "ulleres": _ulleres, "segell": _segell, "altaveu": _altaveu}[W4[k]](p, u, t, tuple(c)); p.c.restore()

# ------------------------------------------------------------------ 11. the house cut open
ROOMS = {"dalt": (70, 640, 1010, 916), "mig": (70, 946, 1010, 1262), "baix": (70, 1292, 1010, 1610)}
@functools.lru_cache(2)
def _casa(nit=True):
    """An Altbau cut open like a doll's house: three floors with stucco, parquet and furniture; the cut walls show their bricks."""
    def d(p):
        r = R(6); p.rr(0, 0, W, H, 0, grad(0, H, (18, 20, 58), (60, 48, 104), (30, 26, 60)) if nit else grad(0, H, (130, 196, 240), (214, 236, 246), (150, 170, 190)), None)
        if nit: [p.ell(r.random() * W, r.random() * 560, 1.4 + 2 * r.random(), None, WHITE, None, a=.7 * r.random()) for _ in range(60)]
        for x, h in ((-30, 760), (930, 820)): p.rr(x, h, x + 180, H, 0, (34, 30, 66) if nit else (150, 160, 184), None)
        p.poly([(10, 610), (150, 470), (930, 470), (1070, 610)], (120, 58, 60), INK, 8); [p.curve([(150 + 52 * k - (k - 7.5) * 8, 474), (150 + 52 * k + (k - 7.5) * 13, 606)], None, (84, 40, 50), 4, .8) for k in range(16)]; p.rr(720, 380, 800, 500, 3, (134, 76, 66), INK, 6); p.rr(708, 366, 812, 390, 3, (170, 110, 84), INK, 5)
        p.rr(30, 604, 1050, 1650, 4, (150, 86, 70), INK, 8)
        for j in range(40): [p.line([(x0, 612 + 26 * j), (x0 + 36, 612 + 26 * j)], (96, 50, 48), 4) for x0 in (34, 1010)]
        C = {"dalt": ((70, 96, 140), (54, 72, 116)), "mig": ((168, 72, 84), (126, 50, 74)), "baix": ((86, 122, 92), (60, 94, 84))}
        for nm, (x0, y0, x1, y1) in ROOMS.items():
            c0, c1 = C[nm]; p.rr(x0, y0, x1, y1, 0, grad(y0, y1, c0, c1), INK, 6)
            for i in range(26): x = x0 + 18 + 36 * i; nm != "mig" and p.line([(x, y0 + 26), (x, y1 - 50)], light(c0, .12), 7, .5) or (nm == "mig" and [p.path(spline([(x, y - 11), (x + 7, y), (x, y + 11), (x - 7, y)], True), light(c0, .16), None, a=.6) for y in range(int(y0 + 44 + 18 * (i % 2)), int(y1 - 60), 40)])
            p.rr(x0, y0, x1, y0 + 14, 0, (240, 232, 214), INK, 4); [p.ell(x0 + 14 + 24 * i, y0 + 19, 7, None, (240, 232, 214), INK, 2.5) for i in range(39)]; p.rr(x0, y1 - 46, x1, y1 - 20, 0, (232, 222, 206), INK, 3.4); p.poly([(x0, y1 - 20), (x1, y1 - 20), (x1, y1), (x0, y1)], (166, 104, 66), INK, 3); [p.line([(x0 + 60 * i, y1 - 20), (x0 + 60 * i - 12, y1)], (108, 64, 48), 3) for i in range(1, 16)]
            p.rr(30, y1, 1050, y1 + 30, 0, (112, 72, 58), INK, 5); [p.rr(60 + 74 * i, y1 + 6, 100 + 74 * i, y1 + 24, 2, (150, 100, 70), (80, 48, 42), 3) for i in range(13)]          # joists
        for x, y, f in ((560, 690, 1), (500, 1010, 1)):          # tall windows
            p.rr(x - 62, y, x + 62, y + 158, 3, (240, 234, 222), INK, 5); p.rr(x - 50, y + 12, x + 50, y + 146, 1, grad(y, y + 150, (26, 30, 80), (70, 60, 120)) if nit else grad(y, y + 150, (150, 214, 250), (226, 242, 250)), None); p.ell(x + 16, y + 46, 17, None, (255, 246, 204) if nit else (255, 226, 110), None); p.line([(x, y + 8), (x, y + 150)], (240, 234, 222), 8); p.line([(x - 54, y + 70), (x + 54, y + 70)], (240, 234, 222), 7); p.line([(x - 118, y - 12), (x + 118, y - 12)], (214, 170, 90), 8); [(p.path(poly([(x + s_ * 48, y - 8), (x + s_ * 112, y - 8), (x + s_ * 118, y + 178), (x + s_ * 62, y + 178), (x + s_ * 76, y + 96)]), (226, 176, 90) if y < 900 else (90, 60, 120), INK, 4), [p.line([(x + s_ * (62 + 14 * q), y - 4), (x + s_ * (78 + 11 * q), y + 170)], dark((226, 176, 90) if y < 900 else (90, 60, 120), .3), 3) for q in range(4)]) for s_ in (-1, 1)]
        # top: bookcase and cot; middle: record shelf; bottom: tiled stove, pictures
        p.rr(90, 690, 210, 896, 4, (130, 84, 62), INK, 5)
        for j in range(4): xx = 100; p.rr(98, 698 + 49 * j, 202, 742 + 49 * j, 1, (74, 48, 50), None); [(lambda w_, h_: p.rr(98 + 11 * q, 742 + 49 * j - h_, 98 + 11 * q + w_, 742 + 49 * j, 1, NEON[int(r.random() * 5)] if r.random() < .4 else mix((230, 210, 180), (90, 110, 150), r.random()), (50, 36, 44), 2))(9, 26 + 15 * r.random()) for q in range(9)]
        p.rr(812, 1080, 990, 1242, 4, (70, 50, 70), INK, 5); [p.rr(822 + 12 * q, 1090 + 78 * j, 831 + 12 * q, 1150 + 78 * j, 1, mix((240, 220, 180), (60, 120, 170), r.random()), (40, 30, 44), 2) for q in range(13) for j in range(2)]
        p.rr(90, 1330, 196, 1592, 5, (236, 228, 206), INK, 5); [p.rr(96 + 50 * (q % 2), 1338 + 36 * (q // 2), 142 + 50 * (q % 2), 1370 + 36 * (q // 2), 2, (244, 238, 220), (170, 160, 140), 3) for q in range(12)]; p.rr(116, 1556, 170, 1586, 2, (60, 44, 48), INK, 4)
        for x, y, c in ((286, 1374, (230, 170, 90)), (380, 1360, (120, 170, 210)), (840, 1370, (220, 120, 130))): p.rr(x - 36, y - 26, x + 36, y + 30, 2, c, (200, 160, 80), 7); p.path(spline([(x - 30, y + 26), (x - 6, y - 2), (x + 10, y + 12), (x + 30, y + 26)], True), dark(c, .3), None)
    return layer(W, H, d)
def altbau(p, lt, dur, v, t, first):
    """Quiet hours in a house cut open. Bärli makes noise on the middle floor; upstairs the parents of a sleeping baby, downstairs a neighbour with a broom, who at `at` breaks through the ceiling. soroll: "festa" (speaker, night) or "trepant" (drill, a sunny Sunday) · rotul: the sign that drops at `at` (default "22:00")."""
    at = v.get("at", dur * .58); tr = v.get("soroll", "festa") == "trepant"; nit = v.get("nit", not tr); on = lt < at; b = _beat(t); sh_ = 5 * math.sin(t * 60) * on * (.5 + .5 * (tr or b > .6)); p.c.save()
    if v.get("camera", True):          # the camera visits: Bärli, the baby upstairs, the neighbour below, then the whole house
        K = [(0, 1090, 1.42), (dur * .20, 1090, 1.42), (dur * .30, 800, 1.42), (dur * .40, 800, 1.42), (at - .55, 1440, 1.42), (at - .15, 1440, 1.42), (at + .55, 1100, 1.0)]; cy, zz = K[-1][1:]
        for (t0, y0, z0), (t1, y1, z1) in zip(K, K[1:]):
            if t0 <= lt < t1: e = smooth((lt - t0) / max(.01, t1 - t0)); cy, zz = y0 + (y1 - y0) * e, z0 + (z1 - z0) * e; break
        fx_ = 540 + (430 - 540) * (zz - 1) / .42 * (1 - smooth(clamp((lt - dur * .3) / (dur * .15)))) + 70 * (zz - 1) / .42 * smooth(clamp((lt - dur * .3) / (dur * .15))); fx_ = min(max(fx_, 540 / zz), W - 540 / zz); p.c.translate(540, 1100); p.c.scale(zz, zz); p.c.translate(-fx_, -cy)
    p.c.translate(0, sh_ * .5); p.image(_casa(nit), 0, 0); p.image(kiez.voravia(0.0 if nit else 1.0), 0, 1650)
    am = (70, 60, 130) if nit else (150, 140, 150); ka = .30 if nit else .12; hot = [((255, 210, 140), 5, -5, .7)]; sd = ((30, 16, 60), -8, 6, .4)
    # light of the party
    if not tr: p.glow(480, 1110, 330, NEON[int(t * 3.3) % 5], .55 * on); [beam(p, 640, 962, 40 + 100 * math.sin(t * 2 + 2 * k) + 40 * k, 330, 5, 50, NEON[(k + int(t * 2)) % 5], .45 * on, 6) for k in range(3)]; p.line([(640, 960), (640, 984)], INK, 4); p.ell(640, 1000, 22, None, (214, 220, 240), INK, 4); [p.line([(620, 992 + 8 * k), (660, 992 + 8 * k)], (120, 126, 160), 2.4) for k in range(3)]
    p.glow(790, 700, 190, (255, 200, 120), .45); p.glow(600, 1400, 240, (255, 196, 110), .5)
    # upstairs: cot with a baby, parents who dare not breathe
    bx, by = 330, 896; aw = _k(lt, dur * .22, .2) * on; j_ = -26 * b * aw; p.rr(bx - 92, by - 24, bx + 92, by - 8, 3, (240, 220, 190), INK, 4)
    with p.at(bx + 24, by - 74 + j_, 1, rot=8 * math.sin(t * 9) * aw): p.ell(0, 0, 33, 30, (250, 206, 170), INK, 4); p.path(spline([(-30, -12), (0, -34), (30, -12), (0, -20)], True), (250, 250, 250), INK, 3.4); [p.curve([(x - 6, -2), (x, 3 - 6 * aw), (x + 6, -2)], None, INK, 3.4) for x in (-12, 12)]; (p.ell(0, 14, 9 + 4 * b, 9 + 3 * b, (150, 40, 60), INK, 3) if aw > .5 else p.ell(0, 13, 7, None, (90, 180, 230), INK, 3)); aw > .5 and [p.ell(s_ * (24 + 30 * ((t * 2 + k / 3) % 1)), -4 - 20 * math.sin(math.pi * ((t * 2 + k / 3) % 1)), 4, 6, (110, 200, 255), None) for s_ in (-1, 1) for k in range(3)]
    p.path(spline([(bx - 86, by - 40), (bx - 20, by - 62 + j_ * .5), (bx + 60, by - 50), (bx + 88, by - 40), (bx + 88, by - 16), (bx - 86, by - 16)], True), (240, 190, 90), INK, 4); [p.rr(bx - 92 + 23 * k - 3, by - 74, bx - 92 + 23 * k + 3, by, 2, (250, 240, 220), INK, 2.6) for k in range(9)]; p.rr(bx - 98, by - 82, bx + 98, by - 72, 3, (250, 240, 220), INK, 4)
    if aw < .5: [p.text(bx + 60 + 24 * k + 8 * ((t * .8) % 1), by - 110 - 26 * k - 16 * ((t * .8) % 1), "z", 40 + 8 * k, WHITE, "bubbly", a=.9) for k in range(2)]
    M = who(31, style="bun", hair=(150, 80, 50), cut="shirt", top=(150, 190, 220), legs=(150, 190, 220), glasses=False, beard=False); D_ = who(15, style="short", cut="shirt", top=(190, 210, 160), bottom="slim", legs=(150, 170, 130), beard=True, glasses=True)
    for L, x, k in ((M, 700, 0), (D_, 860, 1)): L["tall"] = 1.0; po = dict(lean=0, head=0, an=(20, 150), af=(-20, -150), ln=(3, 0), lf=(-3, 0)) if aw > .5 else dict(lean=6, head=8, an=(30, 130), af=(10, 20), ln=(10 + 8 * math.sin(t * 2 + k), 0), lf=(-6, -10)); fig(p, x, 898, .60, L, po, "front" if aw > .5 else "q", t + k, am, ka, hot, sd, face="o" if aw > .5 else "flat", flip=True) if False else fig(p, x, 898, .60, L, po, "front", t + k, am, ka, hot, sd, face="o" if aw > .5 else "smile", eyes="open" if aw > .5 else "sleep")
    # downstairs: the neighbour and the broom
    N = cara("oma"); N["tall"] = 1.0; wk = _k(lt, dur * .12, .2); kn = abs(math.sin(t * 9)) * wk * on; up = _k(lt, at, .12); nx = 640; hy = 1420 - 34 * kn - 96 * up
    p.path(spline([(nx - 214, 1592), (nx - 206, 1470), (nx - 120, 1440), (nx - 34, 1470), (nx - 30, 1592)], True), (190, 80, 70), INK, 5); p.rr(nx - 228, 1530, nx - 20, 1594, 16, (210, 96, 80), INK, 5)
    cat(p, nx - 124, 1534, .62, t) if "cat" in globals() else None
    tip = 1300 - 30 * up * 1.0; tip = 1306 + 60 * (1 - max(kn, up)) - 210 * up; p.limb([(nx + 58, hy + 160), (nx + 58, tip + 34)], (214, 160, 90), 11, INK, 4)
    def cap(z): z.path(poly([(nx + 26, tip + 40), (nx + 90, tip + 40), (nx + 100, tip - 14), (nx + 16, tip - 14)]), (240, 200, 90), INK, 4); [z.line([(nx + 26 + 10 * k, tip + 34), (nx + 20 + 12 * k, tip - 12)], (180, 130, 50), 3) for k in range(8)]
    if up < .05: cap(p)
    fig(p, nx, 1592, .66, N, dict(lean=0, head=-8, an=(60, 168 - 10 * kn), af=(48, 150 - 10 * kn), ln=(4, 0), lf=(-4, 0)) if wk > .1 else "stand", "front", t, am, ka, hot, sd, face="grr" if wk > .1 else "smile", look=.3)
    if kn > .9: [p.line([(nx + 58 + 60 * math.cos(a), 1290 + 40 * math.sin(a)), (nx + 58 + 96 * math.cos(a), 1290 + 66 * math.sin(a))], WHITE, 6, .9) for a in (.3, .9, 2.2, 2.8)]
    if on:
        for k in range(4): e = (t * 1.6 + k / 4) % 1; [p.curve([(cx - 60 - 140 * e, cy), (cx, cy + s_ * (30 + 150 * e)), (cx + 60 + 140 * e, cy)], None, WHITE, 7 * (1 - e), .55 * (1 - e)) for cx, cy, s_ in ((450, 1010, -1), (450, 1200, 1))]
    # Bärli and his noise
    if tr:
        p.ell(330, 1110, 13, None, (40, 26, 40), None); w_ = 5 * math.sin(t * 90) * on; bear(p, 520 + w_, 1244, 212, "smug" if on else "shock", (186, 40) if on else (150, 30), (-.8, -.1), 0 if on else .8, 0, "hiviz", None, None, t, amb=am, ka=ka, rims=hot, shade=sd, sh=.4)
        if on: p.path(soft([(352, 1086), (440, 1086), (446, 1126), (420, 1130), (424, 1180), (388, 1180), (390, 1130), (352, 1126)], 8), (40, 160, 130), INK, 5); p.line([(352, 1106), (326 + w_, 1106)], (190, 194, 206), 10); [p.ell(320 - 60 * ((t * 3 + k / 5) % 1), 1106 + (k - 2) * 24 * ((t * 3 + k / 5) % 1) + 40 * ((t * 3 + k / 5) % 1) ** 2, 6, None, (240, 214, 190), None) for k in range(5)]
    else:
        for x in (150, 760): s_ = 1 + .06 * b * on; p.rr(x - 56 * s_, 1246 - 220 * s_, x + 56 * s_, 1246, 6, (36, 32, 50), INK, 5); [p.ell(x, y, z * s_ * (1 + .1 * b * on), None, (80, 74, 100), INK, 4) or p.ell(x, y, z * .4, None, NEON[int(t * 3) % 5] if on else (60, 56, 76), None) for y, z in ((1088, 30), (1184, 44))]
        bear(p, 400, 1244 - 34 * b * on, 220, "party" if on else "shock", (150 - 30 * b, 30 + 30 * b) if on else (200, -20), (0, 0) if on else (.8, .6), .7, .3, v.get("roba", "party"), None, None, t, rot=8 * math.sin(t * 6.6) * on, amb=am, ka=ka, rims=[(NEON[int(t * 3.3) % 5], 5, -5, .9)] if on else hot, shade=sd, sh=.4)
    if on:
        [music(p, 280 + 130 * k, 1040 - 60 * ((t + k * .3) % 1), t, k) if False else p.text(270 + 150 * k + 14 * math.sin(t * 4 + k), 1050 - 50 * ((t * .9 + k * .37) % 1), "♪" if False else "BUM" if not tr else "BRRR", 38, WHITE, "bubbly", a=.9 * (1 - (t * .9 + k * .37) % 1), out=INK) for k in ((0, 2) if not tr else (0,))]
    # the broom comes through
    if up >= .05:
        cx = nx + 58; p.path(poly([(cx - 62, 1262), (cx - 40, 1236), (cx - 16, 1250), (cx + 12, 1230), (cx + 40, 1250), (cx + 66, 1262), (cx + 50, 1296), (cx - 50, 1296)]), (30, 16, 24), INK, 5); p.limb([(cx, 1330), (cx, tip + 34)], (214, 160, 90), 11, INK, 4); cap(p); r = R(3); q = lt - at
        for k in range(16): a = math.pi * (1 + r.random()); s_ = 240 + 340 * r.random(); x, y = cx + math.cos(a) * s_ * q, 1240 + math.sin(a) * s_ * q + 620 * q * q; y < 1262 and (lambda z: (z.__enter__(), p.rr(-13, -4, 13, 4, 1, (196, 128, 80), INK, 3), z.__exit__()))(p.at(x, y, 1, rot=500 * q * r.random()))
        [p.ell(cx + (k - 2) * 44, 1246 - 10 * k % 3, 40 * (1 + q), None, (226, 206, 190), None, a=.5 * clamp(1 - q * 1.2), blur=14) for k in range(5)]
    p.c.restore()
    if v.get("rotul", "22:00"): board(p, 850, 1010, v.get("rotul", "22:00"), 1.0, (232, 50, 60), WHITE, ease_back(prog(lt, at + .25, .35)), -4)

# ------------------------------------------------------------------ 12. a winter dip, half under water
def _peix(p, x, y, s, c, t, dirx=1, gorra=False):
    with p.at(x, y, s, rot=3 * math.sin(t * 3 + x), sx=dirx * s, sy=s):
        w_ = 14 * math.sin(t * 8 + x); p.path(spline([(-84, 0), (-140, -40 + w_), (-126, 0), (-140, 40 + w_)], True), dark(c, .15), INK, 5); p.path(spline([(20, -42), (-10, -84), (-50, -36)], True), dark(c, .1), INK, 5); p.path(spline([(104, 4), (40, -48), (-50, -34), (-96, 0), (-50, 34), (40, 46)], True), grad(-50, 50, dark(c, .1), light(c, .35)), INK, 6); [p.curve([(-50 + 26 * k, -14), (-40 + 26 * k, 0), (-50 + 26 * k, 14)], None, dark(c, .3), 4, .7) for k in range(3)]; p.ell(62, -12, 15, None, WHITE, INK, 4); p.ell(66, -12, 7, None, INK, None); p.curve([(96, 12), (84, 18), (74, 14)], None, INK, 4); p.path(spline([(10, 10), (-24, 34), (-6, 6)], True), dark(c, .2), INK, 4)
        if gorra: p.path(spline([(26, -40), (34, -84), (70, -86), (92, -36), (60, -30)], True), (150, 100, 240), INK, 5); p.ell(48, -92, 12, None, (190, 240, 90), INK, 4); p.path(spline([(20, 40), (34, 50), (14, 104 + w_), (-6, 98 + w_)], True), (240, 120, 50), INK, 4)
def _radom(p, x, y, s=1.0):
    """Teufelsberg on the horizon: the white domes of the old listening station (photo: NSA-Station Teufelsberg)."""
    c = (236, 238, 244); d = (150, 156, 176)
    with p.at(x, y, s):
        p.path(spline([(-330, 60), (-160, -6), (60, -24), (250, 10), (380, 60)], False), (120, 136, 160), d, 4); p.rr(-112, -60, 70, 0, 2, (96, 140, 176), INK, 4)
        p.rr(20, -230, 96, -6, 3, c, INK, 4); [p.rr(22, -214 + 42 * k, 94, -196 + 42 * k, 0, (92, 98, 118), None) for k in range(5)]
        for a, b, r_ in ((58, -270, 56), (-62, -102, 54)):
            p.ell(a, b, r_, None, c, INK, 4.6); q = [(a + r_ * .5 * math.cos(k * math.pi / 3), b + r_ * .5 * math.sin(k * math.pi / 3)) for k in range(6)]; p.poly(q, None, d, 2.6); [p.line([q[k], (a + r_ * .94 * math.cos(k * math.pi / 3), b + r_ * .94 * math.sin(k * math.pi / 3))], d, 2.6) for k in range(6)]
@functools.lru_cache(1)
def _llac():
    """A Berlin lake in January: pines with snow, mist, a jetty; the camera is half under water, so the lower half is green and deep."""
    def d(p):
        r = R(9); p.rr(0, 0, W, 1180, 0, grad(0, 1180, (120, 158, 208), (214, 214, 236), (255, 226, 214)), None); p.glow(780, 900, 520, (255, 226, 180), .8); p.ell(780, 890, 46, None, (255, 246, 214), None); _radom(p, 610, 900, .62)
        for z, c in ((0, (170, 180, 208)), (1, (112, 132, 164)), (2, (62, 88, 112))):
            for i in range(26 - 4 * z):
                x = -30 + (46 + 8 * z) * i + 20 * r.random(); h = 120 + 70 * z + 90 * r.random(); y = 1090 + 14 * z
                if z == 2 and 210 < x < 800: continue
                for q in range(5): w_ = (20 + 9 * q) * (1 + .3 * z); yy = y - h + h * .19 * q; p.path(poly([(x, yy - 26), (x + w_, yy + h * .22), (x - w_, yy + h * .22)]), c, dark(c, .3) if z else None, 3); z and p.path(spline([(x, yy - 26), (x + w_ * .5, yy + h * .08), (x + w_ * .1, yy + h * .06), (x - w_ * .3, yy + h * .10)], True), (240, 246, 255), None, a=.95)
            p.rr(0, 1070 + 14 * z, W, 1110 + 14 * z, 0, mix((255, 255, 255), c, .3), None); p.rr(-60, 1000 + 20 * z, W + 60, 1070 + 14 * z, 30, WHITE, None, a=.20, blur=24)
        # under water
        p.rr(0, 1150, W, H, 0, grad(1150, H, (70, 176, 176), (26, 104, 126), (10, 44, 76)), None); p.path(spline([(-40, 1840), (200, 1770), (480, 1830), (760, 1760), (1120, 1830), (1120, H + 60), (-40, H + 60)], True), (26, 58, 70), INK, 6)
        for x, y, w_ in ((150, 1812, 70), (620, 1830, 90), (900, 1800, 60)): p.path(spline([(x - w_, y + 20), (x - w_ * .6, y - 34), (x + w_ * .3, y - 44), (x + w_, y + 14)], True), (60, 92, 104), INK, 5)
        with p.at(420, 1826, 1, rot=-64): bottle(p, 0, 0, 1.2) if "bottle" in globals() else p.rr(-20, -60, 20, 60, 8, (90, 60, 40), INK, 5)
    return layer(W, H, d)
def llac(p, lt, dur, v, t, first):
    """Winter swimming, the lens half in the water: Bärli runs off the jetty, a splash, silence, and he comes back up as a block of ice (`at` = the jump, default 32 %). temp: sign (default "3 °C") · gel: False = he comes up happy instead · amics: friends on the jetty (2)."""
    at = v.get("at", dur * .30); q = lt - at; T = .55; sf = 1168; p.image(_llac(), 0, 0); wv = lambda x: sf + 12 * math.sin(x * .012 + t * 1.6) + 7 * math.sin(x * .027 - t * 2.3)
    for k in range(6): x = 100 + 190 * k + 40 * math.sin(t * .5 + k); p.path(poly([(x, sf + 10), (x + 60, sf + 10), (x - 40, 1860), (x - 200, 1860)]), (190, 255, 240), None, a=.10 + .05 * math.sin(t + k), blur=16, mode="Screen")
    for x in (170, 330): p.limb([(x, 1070), (x + 4, 1840)], (92, 66, 66), 34, INK, 6); p.path(poly([(x - 18, sf), (x + 20, sf), (x + 20, 1850), (x - 16, 1850)]), (30, 110, 130), None, a=.45)          # jetty piles
    for k in range(9): x = 40 + 120 * k + 40 * (k % 2); h = 130 + 50 * (k % 3); p.limb([(x, 1850), (x + 16 * math.sin(t * 1.3 + k), 1850 - h * .5), (x + 34 * math.sin(t * 1.3 + k + .6), 1850 - h)], (50, 130, 90) if k % 2 else (80, 150, 80), 11, INK, 3)
    sc = q > T; dx = 1 if not sc else 1; _peix(p, (300 + 60 * t) % 1400 - 160, 1620 + 20 * math.sin(t), .7, (150, 180, 190), t); _peix(p, 820 + (30 * math.sin(t * .8) if not sc else 0), 1440 + 14 * math.sin(t * 1.4), 1.05, (240, 170, 90), t, -1, True); [_peix(p, (1200 - 90 * t - 74 * k) % 1500 - 200, 1716 + 26 * (k % 2), .34, (190, 210, 214), t + k, -1) for k in range(5)]
    am = (150, 170, 214); key = [((255, 226, 190), 6, -6, .8)]; shd = ((50, 60, 120), -10, 6, .35)
    # friends wrapped in towels
    p.poly([(-40, 1040), (440, 1050), (470, 1082), (-40, 1082)], (150, 108, 92), INK, 6); [p.line([(30 + 62 * k, 1042), (34 + 64 * k, 1080)], (90, 62, 66), 4) for k in range(7)]; p.rr(-40, 1078, 466, 1102, 0, (108, 76, 76), INK, 5); p.path(spline([(-40, 1036), (100, 1026), (260, 1038), (430, 1044), (440, 1056), (-40, 1050)], True), WHITE, None)
    wet = _bump(q, T, .5)
    for k, x in enumerate(range(84, 84 + 150 * v.get("amics", 2), 150)):
        L = who(3 + 11 * k, cut="hoodie", top=[(240, 200, 90), (230, 110, 130)][k % 2], bottom="slim", legs=(70, 80, 110)); L["tall"] = 1.0; jo = q > T and q < T + .9; fig(p, x, 1052, 1.04, L, dict(lean=-6 * wet, head=6 * wet, an=(150, 172), af=(-150, -172), ln=(4, 0), lf=(-4, 0)) if (q > -.6 and not jo) else dict(lean=0, head=0, an=(26, 146), af=(-26, -146), ln=(3, 0), lf=(-3, 0)), "front", t + k, am, .12, key, shd, face="open" if not jo else "o", look=1.4); breath(p, x + 30, 830, t, k * .4, .8)
    # Bärli: run, jump, splash, down, up
    if q < 0: u = clamp(1 + q / .7); x, y = 300 + 130 * u, 1050 - 18 * abs(math.sin(lt * 14)) * (u > 0); bear(p, x, y, 236, "cold" if u <= 0 else "party", (200, -20) if u <= 0 else (150, 30), (.8, .3), .2 if u <= 0 else .8, .3, "lake", None, None, t, rot=2 * math.sin(t * 40) * (u <= 0), amb=am, ka=.12, rims=key, shade=shd)
    elif q < T: u = q / T; x, y = 440 + 190 * u, 1050 - 620 * u * (1 - u) * 1.15 + 210 * u; bear(p, x, y, 236, "party", (150, 30), (0, .5), 1, .4, "lake", None, None, t, rot=-20 + 200 * 0 * u + 26 * u, sq=-.6, amb=am, ka=.12, rims=key, shade=shd, sh=0)
    else:
        u = q - T; dn = 330 * math.sin(math.pi * clamp(u / 1.7)) if u < 1.7 else 0; gel = v.get("gel", True); fz = _k(u, .5, .4) * gel; y = 1360 + dn - 80 * _k(u, 1.2, .5) + 10 * math.sin(t * 2.2); x = 630; ro = 8 * math.sin(t * 1.6) * _k(u, 1.5, .4)
        for k in range(26): e = (u * .8 + k * .061) % 1; r = R(k); u < 3 and p.ell(x + 170 * (r.random() - .5) * 2 + 10 * math.sin(t * 6 + k), y - 60 - e * max(30, y - 60 - sf), 5 + 13 * r.random(), None, (220, 255, 250), (255, 255, 255), 3, a=.55 * (1 - e) * clamp(1.6 - u * .5))
        p.c.save(); p.c.translate(x, y - 130); p.c.rotate(ro)
        if fz > .02: p.path(soft([(-168, -186), (170, -190), (176, 168), (-172, 172)], 26), (150, 214, 250), (226, 246, 255), 8, a=.35 * fz)
        bear(p, 0, 130, 236, ("shock" if u < .5 else "cold") if gel else ("shock" if u < .5 else "star"), (150, 30) if u < .5 or gel else (140, 40), (0, 0), .6 if u < .5 else .2, .4, "lake", None, None, 0 if fz > .9 else t, amb=(130, 210, 240), ka=.14 + .06 * fz, rims=[((220, 255, 255), 0, -7, .8)], shade=((10, 60, 110), 0, 12, .4), sh=0)
        if fz > .02: p.path(soft([(-168, -186), (170, -190), (176, 168), (-172, 172)], 26), (190, 234, 255), None, a=.07 * fz); [p.path(poly(P_), WHITE, None, a=.55 * fz) for P_ in ([(-140, -160), (-104, -162), (-150, 40), (-154, -20)], [(-90, -162), (-76, -163), (-140, 110), (-148, 80)])]; p.curve([(60, -186), (90, -110), (70, -60), (110, 0)], None, WHITE, 4, .8 * fz); p.path(soft([(-168, -186), (170, -190), (176, 168), (-172, 172)], 26), None, (240, 252, 255), 7, a=fz)
        p.c.restore()
    # the water line on the lens
    top = [(x, wv(x)) for x in range(-20, W + 41, 40)]; p.path(spline(top + [(W + 40, H), (-20, H)], True), (60, 170, 190), None, a=.20); p.curve(top, None, (236, 255, 255), 13, .85); p.curve([(x, y + 15) for x, y in top], None, (30, 110, 140), 8, .6)
    if 0 < q - T < 1.1:
        u = q - T; r = R(5)
        for k in range(44): a = math.pi * (1.12 + .76 * r.random()); s_ = 420 + 700 * r.random(); x, y = 630 + math.cos(a) * s_ * u, sf + math.sin(a) * s_ * 1.35 * u + 1500 * u * u; y < sf + 20 and p.ell(x, y, 7 + 13 * r.random(), 9 + 16 * r.random(), (226, 250, 255), (120, 200, 226), 3, a=.95)
        up = math.sin(math.pi * clamp(u / 1.0)); [p.path(spline([(630 + a * 60 - 34, sf + 20), (630 + a * (90 + 130 * u) - 16, sf - h * up * .6), (630 + a * (130 + 210 * u), sf - h * up), (630 + a * (90 + 130 * u) + 20, sf - h * up * .5), (630 + a * 60 + 40, sf + 20)], True), c_, (120, 200, 226), 5, a=.92 * clamp(1.5 - 1.2 * u)) for a, h, c_ in ((-1.5, 210, (196, 236, 250)), (1.5, 230, (196, 236, 250)), (-1.0, 340, (220, 247, 255)), (1.0, 320, (220, 247, 255)), (-.5, 430, (206, 242, 252)), (.55, 460, (206, 242, 252)), (0, 380, (232, 250, 255)))]
    if q > T: [(p.ell(x, y + 40 * clamp(q - T - .3) * (k % 3), 9 + 5 * (k % 3), 13 + 6 * (k % 3), (220, 244, 255), WHITE, 3, a=.6 * clamp(2.6 - q + T))) for k, (x, y) in enumerate(((150, 720), (890, 660), (520, 640), (980, 980), (70, 1000), (740, 760)))]          # drops on the lens
    if v.get("temp", "3 °C"): p.limb([(972, 1090), (972, 1330)], (110, 78, 74), 16, INK, 5); board(p, 952, 1030, v.get("temp", "3 °C"), 1.0, (70, 130, 230), WHITE, 1, 4, w=112)
    snow(p, t, 40, 5, 30, .8, sf)

# ------------------------------------------------------------------ 13. riding through Berlin
@functools.lru_cache(1)
def _avinguda():
    def d(p):
        r = R(12); vy = 1010; p.rr(0, 0, W, 1040, 0, grad(0, 1040, (54, 60, 140), (196, 110, 160), (255, 180, 120), (255, 224, 160)), None); p.glow(560, 960, 560, (255, 220, 150), .8); p.ell(660, 930, 60, None, (255, 244, 206), None)
        for y, x, w_ in ((520, 200, 230), (640, 830, 280), (760, 300, 200), (440, 700, 180)): p.ell(x, y, w_, 14, (255, 200, 190), None, a=.5, blur=7)
        for k in range(18): x = -20 + 64 * k; h = 40 + 70 * r.random(); p.rr(x, vy - h, x + 62, vy + 20, 0, mix((150, 90, 130), (190, 120, 130), r.random()), None)
        x = 470; c = (110, 74, 124); p.path(poly([(x - 9, vy), (x + 9, vy), (x + 5, 640), (x - 5, 640)]), c, None); p.ell(x, 640, 33, None, grad(607, 673, (236, 200, 214), c), INK, 4); p.rr(x - 8, 560, x + 8, 612, 2, c, INK, 3); p.line([(x, 560), (x, 440)], (230, 110, 110), 6); p.ell(x, 438, 6, None, (255, 80, 70), None); p.glow(x, 438, 40, (255, 80, 70), .7); [p.line([(x - 31, 634 + 5 * k), (x + 31, 634 + 5 * k)], dark(c, .2), 2) for k in range(3)]
    return layer(W, H, d)
def manillar(p, lt, dur, v, t, first):
    """Riding a bike through Berlin at sunset in first person: Bärli's paws on the bars, his face in the mirror, a pigeon in the basket. At `at` a parked car's door opens into the lane and the bell rings (`porta`: False = a clear road). vel: the number on the bike computer (default "25 km/h") · mobil: a pop-up on the phone holder at `at` (e.g. "€55")."""
    at = v.get("at", dur * .55); dv = v.get("porta", True); br = _k(lt, at + .1, .4) if dv else 0; dist = min(lt, at + .1) + (0 if dv else max(0, lt - at - .1)) + (max(0, lt - at - .1) * .0); vx, vy = 540, 1010; sw = 1.6 * math.sin(t * 2.2) * (1 - br); p.c.save(); p.c.rotate(sw * .5, 540, 1400); p.c.translate(540, 1010); p.c.scale(1.05, 1.05); p.c.translate(-540, -1010); p.image(_avinguda(), 0, 0); p.rr(-60, -60, 2, 1040, 0, grad(0, 1040, (54, 60, 140), (196, 110, 160), (255, 180, 120), (255, 224, 160)), None)
    P = lambda x, z: (vx + x * z, vy + 560 * z)          # x in px at z = 1
    p.poly([(-40, vy + 8), (W + 40, vy + 8), (W + 40, H + 40), (-40, H + 40)], grad(vy, H, (110, 84, 118), (62, 52, 84)), None); p.poly([P(-330, .01), P(330, .01), P(330, 1.9), P(-330, 1.9)], grad(vy, 1700, (170, 84, 96), (176, 66, 74)), None); [p.poly([P(x - 12, .02), P(x + 12, .02), P(x + 12, 1.9), P(x - 12, 1.9)], WHITE, None, a=.9) for x in (-330, 330)]
    for k in range(16):          # marks running towards us
        u = ((k - dist * 3.2) % 16) / 16; z = .02 + 1.9 * (1 - u) ** 2.6; z2 = .02 + 1.9 * (1 - min(1, u + .02)) ** 2.6
        p.line([P(-330, z), P(330, z)], (120, 40, 60), 1 + 3 * z, .35); k % 2 and [p.poly([P(x - 14, z), P(x + 14, z), P(x + 14, z2), P(x - 14, z2)], WHITE, None, a=.8) for x in (900, -900)]
        if k % 8 == 0: b0 = lambda a, b: P(a * 1.2, max(.02, z * (1 - b * .0016)));  [p.ell(*P(s_ * 80, z), 62 * z, 26 * z, None, WHITE, 11 * z + 1) for s_ in (-1, 1)]; p.line([P(-80, z), (P(-20, z)[0], P(0, z)[1] - 40 * z), (P(56, z)[0], P(0, z)[1] - 40 * z), P(80, z)], WHITE, 11 * z + 1); p.line([P(-80, z), P(10, z), (P(56, z)[0], P(0, z)[1] - 40 * z)], WHITE, 11 * z + 1)
    items = []          # houses, trees, lamps, cars in depth order
    for sd in (-1, 1):
        for k in range(9): items.append((((k + (sd > 0) * .4 - dist * .55) % 9) / 9, sd, "casa", k))
        for k in range(8): items.append((((k + (sd > 0) * .5 - dist * .49) % 8) / 8, sd, "arbre", k))
    for k in range(7): items.append((((k - dist * .43) % 7) / 7, 1, "cotxe", k))
    items = [(u, s_, n_, k) for u, s_, n_, k in items if u > .03]; items.sort(reverse=True)
    for u, sd, nm, k in items:
        z = .03 + 1.5 * (1 - u) ** 2.4; r = R(k * 7 + (sd > 0)); fd = clamp((1 - u) * 5); haze = clamp(u * 1.25 - .3)
        if nm == "casa":
            x0 = sd * 1500; z2 = z * 1.42; h = 1500 + 500 * r.random(); c = mix([(226, 170, 120), (200, 130, 130), (150, 150, 180), (226, 200, 150), (170, 110, 130)][k % 5], (250, 180, 140), haze); q = lambda y, zz: (vx + x0 * zz, vy + 560 * zz - y * zz); p.path(poly([q(0, z), q(h, z), (q(h, z)[0] + sd * 900 * z, q(h, z)[1]), (q(0, z)[0] + sd * 900 * z, q(0, z)[1])]), dark(c, .22), ol(c), 5 * min(1, z * 3), a=fd); p.path(poly([q(0, z), q(h, z), q(h, z2), q(0, z2)]), c, ol(c), 5 * min(1, z * 3), a=fd); p.path(poly([q(h, z), q(h + 90, z), q(h + 90, z2), q(h, z2)]), (150, 70, 74), INK, 4 * min(1, z * 3), a=fd); p.path(poly([q(0, z), q(250, z), q(250, z2), q(0, z2)]), dark(c, .3), None, a=fd * .8)
            for i in range(4):
                za, zb = z + (z2 - z) * (i + .22) / 4, z + (z2 - z) * (i + .74) / 4
                for j in range(4): y = 330 + 330 * j; y + 210 < h and p.path(poly([q(y, za), q(y + 210, za), q(y + 210, zb), q(y, zb)]), (255, 216, 130) if r.random() < .55 else dark(c, .5), WHITE, 5 * min(1.4, z), a=fd)
        elif nm == "arbre":
            x, y = P(sd * 1120, z); g = mix((90, 130, 96), (250, 180, 140), haze); p.limb([(x, y), (x + 6 * z, y - 420 * z)], mix((92, 62, 66), (250, 180, 140), haze), 44 * z + 1, INK, 5 * z); [p.ell(x + a * 210 * z, y - (520 + b * 170) * z, 190 * z, 160 * z, light(g, .12 * (q % 3)), INK, 5 * z) for q, (a, b) in enumerate(((-.8, 0), (.8, .1), (0, .9), (-.4, 1.4), (.5, 1.5), (0, .2)))]
        else:
            x, y = P(600, z); c = mix([(80, 140, 200), (230, 200, 90), (220, 220, 230), (200, 80, 80)][k % 4], (250, 180, 140), haze); s_ = z * 1.15; W5 = lambda a, b: (x + a * s_, y - b * s_); p.ell(x, y + 8 * s_, 230 * s_, 24 * s_, (20, 10, 40), None, a=.4, blur=6 * z + 1)
            [p.rr(*W5(a, 60), *W5(a + 60, -14), 12 * s_, (24, 22, 34), INK, 3) for a in (-186, 126)]; p.path(soft([W5(-200, 40), W5(200, 40), W5(206, 190), W5(150, 220), W5(110, 340), W5(-110, 340), W5(-150, 220), W5(-206, 190)], 24 * s_), c, INK, 6 * min(1, z * 1.6)); p.path(soft([W5(-126, 214), W5(126, 214), W5(96, 322), W5(-96, 322)], 12 * s_), (60, 60, 100), INK, 4 * z + 1); [p.rr(*W5(a, 176), *W5(a + 60, 130), 8 * s_, (255, 60, 70), INK, 3) for a in (-190, 130)]; p.rr(*W5(-60, 110), *W5(60, 74), 3, WHITE, INK, 2)
    if dv and lt > at - .02:          # the door of the car we are about to pass
        o = ease_back(prog(lt, at, .3)); z = .80; x, y = P(560, z); c = (214, 70, 80); p.ell(x + 90, y + 10, 330, 30, (20, 10, 40), None, a=.5, blur=9)
        [p.ell(x + a, y - 14, 58, 66, (24, 22, 34), INK, 7) for a in (60,)]; p.path(soft([(x - 40, y - 40), (x + 460, y - 40), (x + 460, y - 420), (x + 130, y - 420), (x + 30, y - 260), (x - 46, y - 230)], 30), c, INK, 8); p.path(soft([(x + 60, y - 256), (x + 460, y - 256), (x + 460, y - 392), (x + 144, y - 392)], 14), (60, 60, 100), INK, 6); p.rr(x - 44, y - 200, x + 10, y - 150, 8, (255, 60, 70), INK, 5)
        w_ = 310 * o; D = soft([(x + 60, y - 60), (x + 60 - w_, y - 20), (x + 60 - w_, y - 250), (x + 60 - w_ * .8, y - 430), (x + 90, y - 400)], 18); p.path(D, light(c, .1), INK, 9); w_ > 60 and p.path(soft([(x + 56, y - 250), (x + 76 - w_, y - 236), (x + 70 - w_ * .78, y - 396), (x + 76, y - 372)], 12), (150, 200, 226), INK, 6); p.rr(x + 80 - w_, y - 196, x + 130 - w_, y - 180, 4, (240, 240, 244), INK, 4)
        L = who(40, cut="shirt", glasses=True); L["tall"] = 1.0; fig(p, x + 60, y + 120, 1.0, L, dict(lean=-8, head=-6, an=(-40, -20), af=(-20, -10), ln=(3, 0), lf=(-3, 0)), "front", t, (150, 90, 130), .2, [((255, 210, 150), -6, -5, .8)], ((40, 20, 70), 10, 6, .4), face="o", look=-1.6) if False else None
    p.c.restore()
    # the bike: basket, bars, paws, mirror; everything leans with the road
    p.c.save(); p.c.translate(540, 1700); p.c.rotate(-sw * 2.4 + 5 * br * math.sin(lt * 30) * clamp(1 - (lt - at) * 1.4)); p.c.translate(-540, -1700 + 5 * math.sin(t * 17) * (1 - br)); am = (120, 70, 120); rm = [((255, 206, 140), 0, -9, .9)]
    def bici(z):
        z.path(spline([(360, 1520), (720, 1520), (684, 1760), (396, 1760)], True), (170, 118, 76), INK, 8)
        with inside(z, spline([(360, 1520), (720, 1520), (684, 1760), (396, 1760)], True)): [z.line([(330 + 40 * k, 1500), (360 + 37 * k, 1780)], (120, 76, 56), 8) for k in range(11)]; [z.line([(340, 1540 + 34 * k), (740, 1540 + 34 * k)], (206, 156, 100), 13) for k in range(7)]
        z.rr(346, 1500, 734, 1536, 16, (200, 146, 92), INK, 8); z.limb([(540, 1690), (540, 1990)], (52, 60, 80), 48, INK, 8); z.curve([(-40, 1760), (150, 1728), (330, 1790), (540, 1776), (750, 1790), (930, 1728), (1120, 1760)], None, INK, 54); z.curve([(-40, 1760), (150, 1728), (330, 1790), (540, 1776), (750, 1790), (930, 1728), (1120, 1760)], None, (196, 202, 220), 38); z.curve([(-40, 1750), (150, 1718), (330, 1780), (540, 1766), (750, 1780), (930, 1718), (1120, 1750)], None, WHITE, 8, .7)
        for s_ in (-1, 1): x = 540 + s_ * 420; z.limb([(x - s_ * 70, 1748), (x + s_ * 200, 1756)], (60, 44, 56), 66, INK, 8); z.limb([(x - s_ * 60, 1690), (x + s_ * 90, 1668)], (70, 72, 90), 14, INK, 5)
    lit(p, bici, (-60, 1480, 1140, 1990), amb=am, ka=.18, rims=rm)
    def pigeon2(z):          # a pigeon enjoying the ride
        y = 1500 - 6 * abs(math.sin(t * 8)); z.path(spline([(470, y + 40), (430, y - 40), (470, y - 110), (560, y - 120), (640, y - 60), (700, y - 20), (640, y + 40)], True), (138, 146, 176), INK, 7); z.path(spline([(520, y - 60), (600, y - 70), (690, y - 20), (600, y + 10), (530, y - 6)], True), (108, 116, 150), INK, 5); z.path(spline([(452, y - 60), (446, y - 140), (490, y - 178), (532, y - 140), (536, y - 70), (490, y - 44)], True), (110, 150, 150), INK, 7); z.path(spline([(452, y - 74), (490, y - 54), (534, y - 80), (536, y - 60), (490, y - 36), (452, y - 54)], True), (170, 100, 180), None); z.ell(490, y - 146, 38, 36, (120, 130, 164), INK, 7); z.ell(476, y - 152, 13, None, (255, 170, 60), INK, 4); z.ell(474, y - 152, 6 + 4 * br, None, INK, None); z.path(poly([(452, y - 146), (420, y - 134), (454, y - 128)]), (90, 80, 90), INK, 4); z.path(spline([(450, y - 160), (464, y - 196), (520, y - 194), (532, y - 158)], True), (130, 90, 235), INK, 6); z.rr(444, y - 168, 538, y - 152, 6, (255, 200, 80), INK, 5); [z.path(spline([(530, y - 100), (600 + 60 * k * .4, y - 130 + 20 * k + 16 * math.sin(t * 14 + k)), (640 + 20 * k, y - 96 + 20 * k + 20 * math.sin(t * 14 + k)), (534, y - 82)], True), (240, 200, 80), INK, 4) for k in range(2)]
    lit(p, pigeon2, (400, 1260, 760, 1560), amb=am, ka=.15, rims=[((255, 214, 150), 6, -6, .9)], shade=((50, 30, 90), -8, 8, .4))
    ring = _bump(lt, at, .5) if dv else _bump(lt % 2.6, 1.2, .4); fu = (128, 78, 46)
    def potes(z):
        for s_ in (-1, 1):
            x = 540 + s_ * 440; part(z, taper([(540 + s_ * 660, 2060), (540 + s_ * 560, 1880), (x + s_ * 20, 1790)], (240, 200, 160)), v.get("jaqueta", (244, 130, 50)), 8); [z.curve([(540 + s_ * (520 + 34 * k), 1836 + 60 * k), (540 + s_ * (600 + 34 * k), 1880 + 50 * k)], None, dark((244, 130, 50), .3), 6, .6) for k in range(3)]; part(z, spline([(x - 84, 1744), (x - 70, 1676), (x, 1652), (x + 74, 1678), (x + 88, 1748), (x + 62, 1822), (x, 1838), (x - 62, 1820)], True), fu, 9); [z.curve([(x - 40 + 40 * k, 1664), (x - 44 + 44 * k, 1712)], None, dark(fu, .5), 7) for k in range(3)]
            a = 24 * ring * (s_ < 0); part(z, taper([(x - s_ * 66, 1746), (x - s_ * 118, 1726 - a), (x - s_ * 146, 1742 - a)], (54, 50, 42)), fu, 8)
    lit(p, potes, (-60, 1620, 1140, 1990), amb=am, ka=.20, rims=rm, shade=((40, 20, 70), 0, 14, .4))
    p.ell(300, 1716 - 10 * ring, 46, 40, (222, 226, 240), INK, 7); p.ell(288, 1702 - 10 * ring, 14, 9, WHITE, None); ring > .05 and [p.curve([(300 + s_ * (62 + 26 * k), 1660 - 20 * k), (300 + s_ * (80 + 30 * k), 1700), (300 + s_ * (62 + 26 * k), 1740 + 20 * k)], None, WHITE, 9, ring) for s_ in (-1, 1) for k in range(2)]
    p.limb([(258, 1740), (226, 1560), (182, 1420)], (52, 60, 80), 15, INK, 6); mx, my = 182, 1322; p.ell(mx, my, 118, None, (52, 60, 80), INK, 8)          # the mirror
    with inside(p, skia.Path().addCircle(mx, my, 102)): p.rr(mx - 110, my - 110, mx + 110, my + 110, 0, grad(my - 110, my + 110, (120, 90, 160), (255, 190, 140)), None); sp = dist * 260; [p.rr(mx - 130 + (k * 80 + sp) % 320 - 30, my - 60, mx - 90 + (k * 80 + sp) % 320 - 20, my + 110, 0, (150, 90, 130), None, a=.7) for k in range(4)]; bear(p, mx, my + 176, 196, "shock" if br > .2 else v.get("cara", "happy"), (225, -45), (0, 0), .8 if br > .2 else .2, .3, "puffer", "hardhat" if v.get("casc", True) else None, None, t, rot=3 * math.sin(t * 5), amb=am, ka=.12, rims=rm, sh=0); p.path(poly([(mx - 90, my + 60), (mx - 10, my - 110), (mx + 20, my - 110), (mx - 60, my + 90)]), WHITE, None, a=.22)
    p.ell(mx, my, 103, None, None, (230, 234, 246), 8)
    s_ = .92; p.rr(546, 1650, 746, 1748, 16, (30, 30, 42), INK, 7); km = 0 if br > .5 else None; p.text(646, 1698, "0 km/h" if km == 0 else v.get("vel", "25 km/h"), 48, (120, 255, 190), max_w=180)
    p.c.restore()
    if br < .5: [p.line([(540 + math.cos(a) * z, 1060 + math.sin(a) * z), (540 + math.cos(a) * (z + 130), 1060 + math.sin(a) * (z + 130))], WHITE, 5, .34) for a, z in ((((k * 2.39 + int(t * 14) * .7) % 6.28), 520 + 60 * (k % 4)) for k in range(9))]
    if v.get("mobil"): board(p, 540, 1130, v["mobil"], 1.5, (232, 50, 60), WHITE, ease_back(prog(lt, at + .15, .35)), -5)

# ------------------------------------------------------------------ 14. through the phone's own camera
def objectiu(p, lt, dur, v, t, first):
    """What the phone sees while Bärli films himself at the club door: at `at` a giant fingertip sticks a round sticker over the lens and only a rim of light is left (REC keeps running). txt: the words on the sticker (default "NO PHOTOS")."""
    at = v.get("at", dur * .5); q = lt - at; near = smooth(clamp((q + .45) / .45)); on = q >= 0; hx, hy = 7 * math.sin(t * 2.3), 6 * math.sin(t * 1.7); p.rr(0, 0, W, H, 0, (6, 4, 12), None)
    p.c.save(); p.c.translate(540 + hx, 1100 + hy); p.c.rotate(1.6 * math.sin(t * 1.3)); p.c.scale(1.06, 1.06); p.c.translate(-540, -1100)
    p.rr(-60, -60, W + 60, H + 60, 0, grad(0, H, (24, 18, 52), (70, 34, 90), (30, 20, 50)), None); r = R(6)
    for j in range(46):          # concrete wall with a steel door full of light
        p.line([(-60, 45 * j), (W + 60, 45 * j)], (18, 12, 40), 2, .25)
    for i in range(5): p.rr(-40 + 240 * i, 100, 190 + 240 * i, 1540, 4, grad(100, 1540, (74, 66, 110), (52, 40, 84)), (26, 20, 50), 6); [p.ell(-10 + 240 * i + 170 * a, 150 + 1340 * b, 7, None, (34, 26, 60), None) for a in (0, 1) for b in (0, .33, .66, 1)]
    p.rr(560, 640, 960, 1560, 6, (14, 10, 26), INK, 9); c = NEON[int(t * 3.3) % 5]; p.rr(590, 670, 930, 1560, 2, grad(670, 1560, dark(c, .2), light(c, .35)), None); p.glow(760, 1100, 620, c, .75); [beam(p, 760, 690, 60 + 26 * math.sin(t * 2 + k * 2) + 26 * k, 900, 8, 100, WHITE, .5, 10) for k in range(3)]
    for k in range(6): x = 610 + 58 * k; h = 210 + 40 * _beat(t, k * 1.4) + 30 * (k % 3); p.ell(x, 1540 - h, 30, 34, (20, 10, 34), None); p.rr(x - 38, 1570 - h, x + 38, 1580, 26, (20, 10, 34), None); k % 2 and p.limb([(x + 20, 1590 - h), (x + 40, 1530 - h), (x + 26, 1450 - h - 26 * _beat(t, k))], (20, 10, 34), 19, None)
    p.rr(-60, 1550, W + 60, H + 60, 0, grad(1550, H, (70, 54, 104), (24, 18, 48)), INK, 7); p.path(poly([(590, 1560), (930, 1560), (1100, H), (300, H)]), c, None, a=.4, blur=20); snow(p, t, 40, 8, 20, .8)
    am = (70, 40, 120); e = "shock" if near > .3 else "cheeky"; bear(p, 370, 1700, 560, e, (150, 40) if near < .3 else (165, 15), (0, 0) if near < .3 else (.3, -.4), .1 if near < .3 else 1, .4, v.get("roba", "party"), None, None, t, rot=4 * math.sin(t * 3), amb=am, ka=.22, rims=[(c, 12, -5, 1.0)], shade=((20, 8, 50), -16, 8, .45)); breath(p, 480, 1360, t, 0, 1.6); p.c.restore()
    if near > 0:          # the fingertip and its sticker get closer until everything is orange and dark
        z = .30 + 1.05 * near ** 2; fy = 1100 + 900 * (1 - near); co = v.get("color", (255, 190, 40)); p.rr(0, 0, W, H, 0, (10, 4, 16), None, a=.6 * near)
        p.c.save(); p.c.translate(540 + 260 * (1 - near), fy); p.c.scale(z, z); lift = smooth(clamp((q - .45) / .5)) * 1500
        p.c.save(); p.c.translate(260 * lift / 1500, lift); part(p, taper([(520, 1500), (260, 700), (40, 60)], (640, 560, 470), start=False), (206, 146, 110), 12); [p.curve([(-150 + 20 * k, 60 + 34 * k), (30, -120 + 62 * k), (220 - 14 * k, 70 + 40 * k)], None, (150, 92, 74), 7, .55) for k in range(5)]; p.c.restore()
        if q < 1.6 or True: p.ell(0, 0, 470, None, skia.GradientShader.MakeRadial((0, 0), 480, [rgba(light(co, .25)), rgba(co), rgba(dark(co, .35))]) , dark(co, .5), 10, a=1); p.ell(0, 0, 430, None, None, dark(co, .45), 9); r = R(3); [p.line([(-420 + 60 * k, -20 + 10 * r.random()), (-420 + 60 * k + 40, 20 * r.random())], light(co, .4), 3, .3) for k in range(14)]
        p.c.save(); p.c.rotate(-8); p.icon("phone" if False else "alert", 0, 0, 1) if False else None; p.rr(-96, -262, 96, 26, 26, None, dark(co, .75), 17); p.ell(0, -204, 27, None, None, dark(co, .75), 13); p.line([(-186, 34), (186, -274)], (214, 40, 50), 28); T_ = v.get("txt", "NO PHOTOS"); p.text(0, 136, T_, 132, dark(co, .8), max_w=690); p.c.restore(); p.c.restore()
    # viewfinder
    for sx in (-1, 1):
        for sy in (-1, 1): x, y = 540 + sx * 440, 1080 + sy * 560; p.line([(x - sx * 90, y), (x, y), (x, y - sy * 90)], WHITE, 7, .85)
    if t % 1 < .6: p.ell(170, 1580, 17, None, (255, 50, 60), None); p.glow(170, 1580, 50, (255, 50, 60), .7)
    p.text(260, 1582, "REC", 46, WHITE); s_ = int(41 + lt); p.text(846, 1582, "00:%02d:%02d" % (s_ // 60, s_ % 60), 46, WHITE, max_w=190)

# ------------------------------------------------------------------ 15. breakfast from above
def _plat(p, x, y, z, c=(246, 244, 238)): p.ell(x + 12, y + 18, z, None, (60, 30, 30), None, a=.35, blur=12); p.ell(x, y, z, None, c, (150, 140, 150), 5); p.ell(x, y, z * .74, None, light(c, .5), dark(c, .12), 4)
def _panet(p, x, y, s, a):
    with p.at(x, y, s, rot=a): p.path(spline([(-84, 0), (-60, -48), (0, -60), (62, -46), (84, 4), (56, 50), (-4, 60), (-62, 46)], True), grad(-60, 60, (240, 184, 100), (200, 126, 60)), INK, 6); p.path(spline([(-64, 4), (0, -13), (64, 2), (0, 17)], True), (255, 226, 170), (180, 110, 60), 4); p.path(spline([(-50, -30), (0, -46), (40, -36), (0, -34)], True), WHITE, None, a=.4)
def esmorzar(p, lt, dur, v, t, first):
    """A long Berlin breakfast seen from straight above: rolls, eggs, coffee with Bärli's face mirrored in it, hands that reach in; the sun crosses the table while everybody else is queuing. dia: day on the phone (from `at`), hora: from / to (default "11:00" -> "13:30")."""
    at = v.get("at", dur * .55); u = clamp(lt / dur); r = R(2); p.c.save(); p.c.translate(540, 1100); p.c.rotate(-7 + 3 * u); p.c.scale(1.12, 1.12); p.c.translate(-540, -1100)
    for k in range(-1, 9): c = mix((176, 112, 72), (196, 130, 84), R(k).random()); p.rr(160 * k - 40, -200, 160 * k + 122, H + 200, 0, c, (112, 66, 52), 6); [p.curve([(160 * k + 10 + 34 * j, -200), (160 * k + 22 + 34 * j + 16 * math.sin(k + j), 700), (160 * k + 4 + 34 * j, 1500), (160 * k + 16 + 34 * j, H + 200)], None, dark(c, .2), 3, .5) for j in range(3)]
    # sun through the window crosses the table
    x = -500 + 900 * u; [p.path(poly([(x + 330 * k, -200), (x + 330 * k + 250, -200), (x + 330 * k + 800, H + 200), (x + 330 * k + 550, H + 200)]), (255, 236, 170), None, a=.36, blur=10, mode="Screen") for k in range(3)]
    p.path(poly([(200, 560), (880, 560), (880, 1800), (200, 1800)]), (226, 90, 90), INK, 5); [p.line([(200 + 68 * k, 560), (200 + 68 * k, 1800)], (250, 240, 230), 20, .55) for k in range(1, 10)]; [p.line([(200, 560 + 69 * k), (880, 560 + 69 * k)], (250, 240, 230), 20, .55) for k in range(1, 18)]
    # bread basket, eggs, jam, cheese
    p.ell(552, 770, 214, 166, (40, 20, 24), None, a=.4, blur=16); p.ell(540, 754, 214, 166, (156, 100, 60), INK, 7); [p.curve([(540 + math.cos(a) * 170, 754 + math.sin(a) * 128), (540 + math.cos(a + .12) * 208, 754 + math.sin(a + .12) * 160)], None, (208, 152, 96), 13) for a in [k * .2 for k in range(32)]]; p.ell(540, 754, 166, 122, (110, 66, 46), None); taken = _k(lt, dur * .22, .6); [_panet(p, 540 + a, 754 + b, .92, c) for a, b, c in ((-84, 20, 20), (20, -50, -30), (0, 60, 70), (92, -6, 10))[: 4 if taken < .5 else 3]]
    p.c.save(); p.c.translate(20, 590); _plat(p, 820, 1120, 156, (90, 140, 200)); p.path(spline([(730, 1090), (790, 1030), (880, 1040), (912, 1110), (880, 1180), (800, 1200), (740, 1160)], True), WHITE, (190, 180, 190), 4); p.ell(796, 1096, 40, None, (255, 190, 50), (220, 140, 40), 4); p.ell(858, 1138, 38, None, (255, 190, 50), (220, 140, 40), 4); p.ell(786, 1086, 12, 8, WHITE, None, a=.8); p.ell(848, 1128, 12, 8, WHITE, None, a=.8); [p.ell(760 + 130 * r.random(), 1060 + 120 * r.random(), 3, None, (60, 50, 50), None) for _ in range(16)]; p.c.restore()
    for x_, y_, c in ((250, 660, (200, 40, 70)), (346, 600, (250, 170, 60))): p.ell(x_ + 8, y_ + 14, 58, None, (40, 20, 24), None, a=.4, blur=10); p.ell(x_, y_, 58, None, (230, 236, 244), INK, 6); p.ell(x_, y_, 44, None, c, dark(c, .3), 4); p.ell(x_ - 14, y_ - 14, 13, 8, WHITE, None, a=.7); p.line([(x_ + 10, y_ + 10), (x_ + 84, y_ - 60)], (210, 214, 226), 11)
    p.c.save(); p.c.translate(-20, 620); _plat(p, 250, 1060, 130, (214, 230, 240)); [(lambda q: (q.__enter__(), p.rr(-46, -34, 46, 34, 8, (250, 206, 96), (190, 140, 50), 4), [p.ell(a, b, 7, None, (224, 170, 60), None) for a, b in ((-20, -10), (16, 8), (22, -18))], q.__exit__()))(p.at(230 + 26 * k, 1036 + 30 * k, 1, rot=16 * k)) for k in range(3)]; p.c.restore()
    with p.at(796, 640, 1, rot=16 + 5 * math.sin(t)): [p.path(poly([(-60 + 24 * k, -90), (-40 + 24 * k, -90), (10 + 6 * k, 60), (0 + 6 * k, 60)]), (120, 190, 90), INK, 3) for k in range(6)]; [p.ell(-56 + 26 * k, -96 - 18 * (k % 2), 27, None, (255, 120 + 20 * (k % 3), 160), INK, 4) for k in range(6)]; p.ell(10, 70, 42, None, (120, 170, 220), INK, 6)          # flowers
    # hands reach in
    for a0, x0, y0, x1, y1, sk, sl in ((dur * .10, 1240, 560, 700, 742, (150, 100, 74), (250, 200, 80)), (dur * .42, -180, 1500, 190, 1640, (240, 190, 156), (110, 170, 150))):
        k = _k(lt, a0, .55) * (1 - _k(lt, a0 + .75, .6)); ex, ey = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k; an = math.atan2(y1 - y0, x1 - x0); ox, oy = math.cos(an), math.sin(an)
        if k > .01:
            part(p, taper([(ex - ox * 900, ey - oy * 900), (ex - ox * 60, ey - oy * 60)], (150, 96)), sk, 7); part(p, taper([(ex - ox * 900, ey - oy * 900), (ex - ox * 260, ey - oy * 260)], (190, 170), end=False), sl, 7); [part(p, taper([(ex - oy * 30 * j * .8, ey + ox * 30 * j * .8), (ex + ox * (86 - 8 * abs(j)) - oy * 24 * j, ey + oy * (86 - 8 * abs(j)) + ox * 24 * j)], (34, 26)), sk, 6) for j in (-1.5, -.5, .5, 1.5)]; p.ell(ex - ox * 20, ey - oy * 20, 54, None, sk, None); lt > a0 + .6 and x0 > 0 and _panet(p, ex + ox * 60, ey + oy * 60, .9, 20)
    # the big cup: Bärli's face in the coffee
    cx, cy = 400, 1210; p.ell(cx + 16, cy + 24, 258, None, (40, 14, 20), None, a=.45, blur=18); p.ell(cx, cy, 252, None, grad(cy - 250, cy + 250, (250, 250, 252), (206, 210, 226)), INK, 8); p.rr(cx + 150, cy - 34, cx + 304, cy + 34, 30, (240, 242, 248), INK, 8); p.ell(cx, cy, 196, None, (236, 238, 246), INK, 7); cf = skia.Path().addCircle(cx, cy, 170); p.path(cf, (96, 54, 40), INK, 5)
    with inside(p, cf): p.glow(cx - 60, cy - 60, 260, (226, 160, 100), .7); w_ = 4 * math.sin(t * 2.2); bear(p, cx + w_, cy + 318, 330, "yum" if lt < at else "smug", (225, -45), (0, 0), 0, 0, "pyjamas" if lt < at else "party", None, None, t, rot=2 * math.sin(t), amb=(120, 66, 40), ka=.34, rims=[((255, 220, 170), -5, -6, .7)], sh=0); [p.ell(cx, cy, 60 + 120 * ((t * .35 + k / 3) % 1), None, None, (255, 226, 190), 4, a=.30 * (1 - (t * .35 + k / 3) % 1)) for k in range(3)]; p.path(spline([(cx - 150, cy - 40), (cx - 110, cy - 120), (cx - 20, cy - 156), (cx - 90, cy - 100)], True), WHITE, None, a=.35)
    [p.curve([(cx - 60 + 60 * k + 14 * math.sin(t * 2 + k), cy - 90), (cx - 40 + 60 * k + 26 * math.sin(t * 2 + k + 1), cy - 190), (cx - 70 + 60 * k + 30 * math.sin(t * 2 + k + 2), cy - 300)], None, WHITE, 40, .13, blur=24) for k in range(3)]
    # phone with the day, sunglasses ready
    with p.at(850, 1210, 1.05, rot=7):
        k = _k(lt, at, .3); p.rr(-108, -196, 132, 214, 30, (30, 14, 20), None, a=.4, blur=14); p.rr(-118, -208, 118, 204, 30, (24, 24, 34), INK, 7); p.rr(-104, -192, 104, 188, 20, grad(-190, 190, (70, 40, 130), (220, 80, 150)), None); a_, b_ = v.get("hores", ["11:00", "13:30"]); h0, h1 = (int(z[:2]) * 60 + int(z[3:]) for z in (a_, b_)); m = int(h0 + (h1 - h0) * smooth(u)); p.text(0, -96, "%02d:%02d" % (m // 60, m % 60), 84, WHITE, max_w=190); p.text(0, -10, v.get("dia", "SUNDAY"), 50, (255, 226, 120), max_w=180)
        if k: s_ = ease_back(k); p.rr(-94 * s_, 60, 94 * s_, 150, 18, WHITE, None); s_ > .7 and p.text(0, 106, v.get("diu", "NOW WE GO"), 40, (120, 30, 90), max_w=164)
    p.c.save(); p.c.translate(520, 1690); p.c.rotate(-14); [p.path(spline([(s_ * 12, -8), (s_ * 60, -26), (s_ * 100, -10), (s_ * 90, 30), (s_ * 40, 36), (s_ * 14, 14)], True), grad(-30, 40, (90, 50, 160), (255, 120, 160)), INK, 8) for s_ in (-1, 1)]; p.line([(-12, -6), (12, -6)], INK, 9); p.c.restore(); p.c.restore()

# ------------------------------------------------------------------ 16. two stamps, two prices
def mans(p, lt, dur, v, t, first):
    """Coming back in: two arms stretched out under the black light of the door, a glowing stamp on each. At `at` the left one costs a coin, at `at2` the right one gets a tick. a / b: [name, price]."""
    at, at2 = v.get("at", dur * .35), v.get("at2", dur * .65); (na, pa), (nb, pb) = v.get("a", ["KATER", "€5"]), v.get("b", ["OXI", "€0"]); p.rr(0, 0, W, H, 0, grad(0, H, (14, 8, 44), (56, 22, 120), (16, 8, 46)), None)
    for i in range(6): p.rr(-20 + 190 * i, -20, 160 + 190 * i, 1130, 3, (40, 20, 96), (22, 10, 60), 6, a=.8)
    bokeh(p, 11, (0, 100, W, 1000), [(120, 60, 255), (255, 60, 190), (70, 190, 255)], 16, (24, 80), t, .45)
    p.rr(190, 966, 890, 1000, 12, (36, 28, 66), INK, 7); p.rr(214, 996, 866, 1022, 9, (190, 130, 255), None); p.glow(540, 1012, 420, (150, 80, 255), .8); p.path(poly([(214, 1022), (866, 1022), (1120, H), (-40, H)]), (150, 90, 255), None, a=.30, blur=24, mode="Screen")          # UV lamp
    for sd, sk, sl, na_, pr, tm, L_ in ((-1, (168, 120, 150), (40, 30, 66), na, pa, at, 0), (1, (120, 78, 110), (60, 200, 170), nb, pb, at2, 1)):
        up = 22 * math.sin(t * 1.9 + sd); hit = _bump(lt, tm, .4); x, y = 540 + sd * 236, 1330 + up + 26 * hit; on = lt >= tm; g = (150, 255, 170) if sd > 0 else (255, 150, 230)
        part(p, taper([(540 + sd * 640, H + 160), (540 + sd * 430, 1700 + up), (x + sd * 34, y + 110)], (290, 230, 168), end=False), sk, 9); part(p, taper([(540 + sd * 700, H + 200), (540 + sd * 500, 1800 + up)], (330, 290), end=False), sl, 9); [p.ell(540 + sd * (300 + 40 * k) + sd * 20, 1520 + 66 * k + up, 100 - 2 * k, 27, None, [NEON[1], NEON[3], (255, 230, 90)][k], 15) for k in range(2 + L_)]
        for k in range(4): a = math.radians(-90 + sd * (-34 + 24 * k)); bx, by = x + sd * (-66 + 42 * k), y - 96; l_ = (150, 172, 164, 130)[k]; part(p, taper([(bx, by + 30), (bx + math.cos(a) * l_ * .55, by + math.sin(a) * l_ * .55), (bx + math.cos(a) * l_, by + math.sin(a) * l_)], (56, 50, 40)), sk, 7); p.ell(bx + math.cos(a) * (l_ - 4), by + math.sin(a) * (l_ - 4), 17, 21, NEON[(k + L_ * 2) % 5], INK, 4)
        part(p, taper([(x - sd * 60, y + 40), (x - sd * 128, y - 20), (x - sd * 150, y - 90)], (76, 58, 44)), sk, 7); part(p, spline([(x - 108, y - 70), (x - 40, y - 116), (x + 50, y - 112), (x + 108, y - 60), (x + 100, y + 60), (x + 50, y + 130), (x - 50, y + 130), (x - 104, y + 60)], True), sk, 8); p.ell(x, y - 4, 82, None, (60, 30, 110), None, a=.7, blur=9)
        p.glow(x, y, 230, g, .45 + .15 * math.sin(t * 7 + sd)); s_ = p.at(x, y - 2, 1, rot=sd * 9); s_.__enter__(); p.ell(0, 0, 92, None, None, g, 10); p.ell(0, 0, 76, None, None, g, 4); p.text(0, 0, na_, 58, light(g, .4), max_w=136); s_.__exit__()
        if on: k = ease_back(prog(lt, tm, .32)); pc = (255, 206, 60) if sd < 0 else (90, 220, 130); q_ = p.at(x + sd * 6, 860, k, rot=sd * -5); q_.__enter__(); p.rr(-190, -112, 200, 124, 24, (0, 0, 0), None, a=.45, blur=12); p.rr(-196, -120, 196, 116, 24, pc, INK, 8); p.text(0, 0, pr, 176, INK, max_w=350); q_.__exit__()
        if on and sd < 0:          # a coin leaves the hand
            u = clamp((lt - tm) / .8); u < 1 and p.ell(x - 40 - 230 * u, y - 60 - 520 * u * (1 - u) + 260 * u * u, 40 * max(.15, abs(math.cos(u * 14))), 40, (255, 210, 80), INK, 5)
        if on and sd > 0: u = clamp((lt - tm) / .7); [p.star(x + math.cos(k * .7) * (110 + 200 * u), y + math.sin(k * .7) * (110 + 200 * u), 22 * (1 - u), (200, 255, 210)) for k in range(9) if u < 1]
    e = "worried" if at <= lt < at2 else "star" if lt >= at2 else "happy"; bear(p, 540, 2010, 330, e, (205, -25), ((-.8 if at <= lt < at2 else .8 if lt >= at2 else 0), -.8), .7 if lt >= at2 else 0, .3, v.get("roba", "party"), None, None, t, amb=(90, 50, 190), ka=.30, rims=[((200, 150, 255), 0, -9, 1.0)], shade=((20, 6, 60), 0, 16, .5), sh=0)

# ------------------------------------------------------------------ 17. sleeping it off, from the ceiling
def dormir(p, lt, dur, v, t, first):
    """The bedroom from the ceiling: Bärli sleeps through the day while the light of the window crosses the floor, turning over again and again; at `at` the alarm rings and he is wide awake. hores: [from, to] · dy: how far down the bed sits (250, clear of a headline)."""
    at = v.get("at", dur * .72); u = clamp(lt / at); aw = lt >= at; nt = smooth(clamp((u - .45) / .4)); a_, b_ = v.get("hores", ["14:00", "22:00"]); h0, h1 = (int(z[:2]) * 60 + int(z[3:]) for z in (a_, b_)); m = int(h0 + (h1 - h0) * smooth(u)); r = R(4)
    dy = v.get("dy", 250); p.c.save(); p.c.translate(540, 1120 + dy); p.c.rotate(5 - 3 * u); p.c.scale(1.12, 1.12); p.c.translate(-540, -1120)
    for i in range(-1, 11):          # long floorboards
        for j in range(-2, 5): c = mix((190, 134, 92), (164, 110, 78), r.random()); y0 = 620 * j + 230 * (i % 3) - 200; p.rr(116 * i, y0, 116 * i + 113, y0 + 616, 2, c, (112, 70, 58), 4); [p.curve([(116 * i + 24 + 30 * q, y0 + 10), (116 * i + 34 + 30 * q, y0 + 300), (116 * i + 22 + 30 * q, y0 + 606)], None, dark(c, .2), 2.5, .5) for q in range(3)]; [p.ell(116 * i + a, y0 + b, 4, None, (90, 56, 50), None) for a in (16, 98) for b in (18, 598)]
    p.path(spline([(60, 1500), (300, 1420), (760, 1440), (1010, 1540), (1000, 1830), (700, 1900), (260, 1890), (70, 1800)], True), (80, 150, 160), INK, 7); p.path(spline([(110, 1520), (310, 1460), (750, 1478), (960, 1560), (950, 1800), (690, 1856), (280, 1846), (120, 1770)], True), None, (240, 220, 170), 13)
    # clothes trail from the door to the bed
    for x, y, a, c in ((880, 1700, 20, (30, 26, 44)), (700, 1610, -30, (240, 90, 150))): q_ = p.at(x, y, 1, rot=a); q_.__enter__(); p.path(spline([(-80, -60), (-30, -76), (30, -70), (84, -56), (112, 0), (70, 10), (66, 76), (-60, 80), (-66, 6), (-112, 0)], True), c, INK, 6); p.curve([(-40, -30), (0, 10), (-20, 60)], None, light(c, .3), 5, .7); q_.__exit__()
    for x, y, a in ((250, 1700, -20), (360, 1760, 40)): q_ = p.at(x, y, 1, rot=a); q_.__enter__(); p.path(spline([(-34, -80), (30, -84), (44, 0), (36, 84), (-32, 84), (-44, 0)], True), (30, 28, 40), INK, 6); p.ell(0, -40, 26, 30, (70, 60, 90), INK, 4); [p.line([(-18, 6 + 17 * k), (20, 2 + 17 * k)], WHITE, 5) for k in range(4)]; q_.__exit__()
    p.rr(212, 520, 900, 1486, 30, (30, 14, 24), None, a=.45, blur=22); p.rr(190, 500, 880, 1470, 26, (134, 86, 62), INK, 9); p.rr(214, 540, 856, 1446, 22, (238, 236, 244), INK, 6); p.rr(180, 486, 890, 548, 16, (112, 68, 54), INK, 8)
    for x, w_ in ((370, 4), (700, -5)): q_ = p.at(x, 660, 1, rot=w_); q_.__enter__(); p.path(spline([(-140, -84), (0, -96), (140, -84), (150, 0), (140, 86), (0, 96), (-140, 86), (-150, 0)], True), grad(-90, 90, WHITE, (206, 212, 234)), INK, 6); p.curve([(-70, -30), (0, -8), (70, -34)], None, (180, 186, 210), 6); q_.__exit__()
    # Bärli turns over: a new position every few moments
    POS = [(430, 1010, -14, (212, -30)), (640, 990, 24, (150, 30)), (520, 1030, 176, (160, 20)), (420, 1000, -52, (200, 40)), (560, 1000, 8, (150, 30))]; k_ = u * (len(POS) - 1.001); i = int(k_); f = smooth(clamp((k_ - i - .62) / .38)); A, B = POS[i], POS[i + 1]; am = mix((250, 220, 180), (70, 80, 170), nt)
    if aw: x, y, a, ar = 540, 1010 - 60 * _bump(lt, at, .4), 0, (150, 30)
    else: x, y, a = (A[q] + (B[q] - A[q]) * f for q in range(3)); y -= 40 * math.sin(math.pi * f); ar = A[3] if f < .5 else B[3]
    p.c.save(); p.c.translate(x, y); p.c.rotate(a); bear(p, 0, 150, 430, "shock" if aw else "sleepy", ar, (0, 0), 1 if aw else .25 + .15 * math.sin(t * 2.4), .5 if aw else 0, "pyjamas", "none" if False else None, None, 0, amb=am, ka=.12 + .16 * nt, rims=[(mix((255, 236, 180), (130, 160, 255), nt), -7, -5, .8)], shade=((30, 20, 70), 12, 12, .35), sh=0); p.c.restore()
    fy = 960 + 46 * math.sin(k_ * 1.7) + (60 if aw else 0); fx_ = 40 * math.sin(k_ * 2.3); c = (236, 120, 96); D = spline([(196, fy + 40), (330, fy - 20 + fx_), (520, fy + 36), (720, fy - 26 - fx_), (878, fy + 50), (900, 1300), (884, 1486), (540, 1510), (190, 1490), (172, 1300)], True); p.path(D, (60, 20, 40), None, a=.35, blur=14); p.path(D, grad(1040, 1500, light(c, .15), dark(c, .15)), INK, 7)
    with inside(p, D): [p.ell(230 + 110 * q + 55 * (j % 2), fy + 60 + 92 * j, 25, None, (255, 226, 190), None) for q in range(7) for j in range(6)]; [p.curve([(260 + 190 * q, fy + 10), (290 + 190 * q + fx_, fy + 150), (250 + 190 * q, 1480)], None, dark(c, .35), 9, .5) for q in range(4)]
    cat(p, 760, 1330, 1.15, t) if not aw else cat(p, 900 + 300 * clamp((lt - at) * 2), 1240, 1.15, t)
    # the sunlight slides over the floor and turns blue
    x = -420 + 900 * u; L_ = mix((255, 226, 150), (120, 150, 255), nt)
    for q in range(2): p.path(poly([(x + 300 * q, 300), (x + 300 * q + 240, 340), (x + 300 * q + 520, 2000), (x + 300 * q + 260, 2000)]), L_, None, a=.42 - .16 * nt, blur=10, mode="Screen")
    # bedside table with the clock
    p.rr(918, 520, 1130, 800, 14, (30, 14, 24), None, a=.4, blur=14); p.rr(900, 506, 1120, 780, 14, (150, 98, 70), INK, 8); p.c.restore(); p.rr(0, 0, W, H, 0, (16, 16, 70), None, a=.46 * nt * (0 if aw else 1) + .20 * aw)
    sh_ = 10 * math.sin(t * 60) * aw; q_ = p.at(858 + sh_, 960 + dy, 1.05 if aw else .92, rot=-5 + sh_ * .4); q_.__enter__(); p.rr(-170, -80, 180, 96, 26, (0, 0, 0), None, a=.45, blur=14); p.rr(-176, -88, 172, 88, 26, (32, 26, 46), INK, 8); p.rr(-150, -64, 146, 64, 12, (12, 10, 20), None); p.text(-2, 0, "%02d:%02d" % (m // 60, m % 60), 120, (255, 90, 80), max_w=270); p.glow(0, 0, 250, (255, 80, 70), .45); q_.__exit__()
    if aw: [p.curve([(858 + s_ * (200 + 34 * k), 880 + dy - 10 * k), (858 + s_ * (226 + 38 * k), 960 + dy), (858 + s_ * (200 + 34 * k), 1040 + dy + 10 * k)], None, WHITE, 11, .9 * (1 - (t * 3 + k * .3) % 1)) for s_ in (-1,) for k in range(3)]
    else: [p.text(x + 150 + 46 * k + 12 * math.sin(t * 2 + k), y + dy - 150 - 70 * k - 30 * ((t * .6) % 1), "Z", 60 + 24 * k, WHITE, "bubbly", a=.95 - .2 * k, out=INK) for k in range(3)] if f < .1 or f > .9 else None

# ------------------------------------------------------------------ 18. the record that counts the hours
def vinil(p, lt, dur, v, t, first):
    """A giant record as the dance floor of a never-ending party: tiny ravers dance on the grooves and ride round, the needle travels inwards and the label counts hores (default 82); the first to fall asleep are swept off by the needle, Bärli runs on the spot in front of it. diu: sign at the end (default None)."""
    H_ = v.get("hores", 82); u = smooth(clamp(lt / max(.1, dur * .84))); c = [(255, 60, 150), (70, 160, 255), (150, 90, 255), (255, 170, 50)][int(u * 3.99)]; p.rr(0, 0, W, H, 0, grad(0, H, dark(c, .82), dark(c, .55), dark(c, .85)), None); bokeh(p, 14, (0, 60, W, 900), [c, (90, 220, 255), (255, 90, 190)], 18, (30, 110), t, .5); [beam(p, 180 + 240 * k, -80, 80 + 30 * math.sin(t * 1.6 + 2 * k), 1300, 12, 120, light(c, .3), .28, 14) for k in range(4)]
    cx, cy, rx, ry = 540, 1330, 620, 300; ang = t * .9
    p.rr(-60, cy + 40, W + 60, H + 60, 0, grad(cy, H, (44, 36, 60), (18, 14, 28)), INK, 8); p.ell(cx, cy + 74, rx + 26, ry + 16, (6, 3, 12), None, a=.7, blur=20)
    p.ell(cx, cy + 34, rx, ry, (14, 12, 20), INK, 8); p.ell(cx, cy, rx, ry, (26, 22, 36), INK, 8)
    disc = skia.Path().addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry))
    with inside(p, disc):
        for s_ in (0, math.pi):          # the light turns with the record
            for k in range(7): a = ang * .25 + s_ + (k - 3) * .05; p.path(poly([(cx, cy), (cx + math.cos(a - .05) * 700, cy + math.sin(a - .05) * 340), (cx + math.cos(a + .05) * 700, cy + math.sin(a + .05) * 340)]), light(c, .4), None, a=.13, blur=5)
        [p.ell(cx, cy, rx * z, ry * z, None, (70, 62, 90), 2.2, a=.55) for z in [.36 + .035 * k for k in range(18)]]; [p.ell(cx, cy, rx * z, ry * z, None, (10, 8, 16), 6, a=.9) for z in (.52, .70, .86)]
    p.ell(cx, cy, rx * .33, ry * .33, grad(cy - 100, cy + 100, light(c, .15), dark(c, .15)), INK, 7); p.ell(cx, cy, rx * .30, ry * .30, None, WHITE, 4, a=.6)
    p.c.save(); p.c.translate(cx, cy); p.c.scale(1, .62); p.text(0, -20, str(int(round(H_ * u))), 176, WHITE, out=INK, ow=10); p.text(0, 86, v.get("unitat", "HOURS"), 52, (255, 236, 150)); p.c.restore()
    # ravers on two grooves; at the back first
    n = 13; am = mix(dark(c, .3), (60, 40, 110), .4); gone = int(n * .62 * u); th = []
    for k in range(n): z = .80 if k % 2 else .60; a = ang * (1 if k % 2 else 1.15) + math.tau * k / n; th.append((math.sin(a), k, z, a))
    ar = -.62 + .0 * u; order = sorted(th)
    def raver_(s_, k, z, a):
        x, y = cx + math.cos(a) * rx * z, cy + math.sin(a) * ry * z; q = .40 + .12 * (math.sin(a) + 1) / 2 * 1.6; L = who(k * 7 + 3); L["tall"] = 1.0; sl = k < gone; j = t * 6.6 + k * 1.7
        if sl: p.c.save(); p.c.translate(x, y + 4); fig(p, 0, 0, q, L, dict(sit=True, lean=0, head=24, an=(16, 100), af=(10, 96), ln=(66, 4), lf=(58, -6)), "q", t, am, .28, [(c, 5, -5, .9)], None, face="flat", eyes="sleep"); p.text(34, -150, "z", 40, WHITE, "bubbly", a=.5 + .5 * math.sin(t * 3 + k)); p.c.restore()
        else: p.ell(x, y, 60 * q * 2, 13 * q * 2, (0, 0, 8), None, a=.5, blur=5); fig(p, x, y - 14 * abs(math.sin(j)), q, L, dict(lean=9 * math.sin(j), head=-9 * math.sin(j), an=(150 + 20 * math.sin(j), 175), af=(-60 - 50 * (k % 3 > 0), -160 + 14 * math.sin(j)), ln=(10 * math.sin(j), 0), lf=(-10 * math.sin(j), -14)), "front", t + k, am, .25, [(c, 5, -5, .9)], ((20, 8, 50), -8, 6, .4), face="open" if k % 3 else "smile")
    for s_, k, z, a in order: s_ < 0 and raver_(s_, k, z, a)
    for s_, k, z, a in order: s_ >= 0 and s_ < .55 and raver_(s_, k, z, a)
    # the arm of the record player crosses the picture
    nx, ny = cx + 470 - 170 * u, cy + 40 + 60 * u + 3 * math.sin(t * 9)
    def arm(z):
        z.limb([(1120, 700), (1010, 900), (nx + 90, ny - 200), (nx + 20, ny - 40)], (206, 212, 230), 30, INK, 7); z.curve([(1112, 700), (1002, 900), (nx + 82, ny - 200)], None, WHITE, 7, .8); q_ = z.at(nx, ny - 30, 1, rot=16); q_.__enter__(); z.path(soft([(-52, -52), (40, -60), (50, 26), (-44, 34)], 12), (40, 36, 56), INK, 7); z.rr(-30, -34, 26, -10, 5, c, None); z.path(poly([(-20, 32), (0, 32), (-14, 62)]), (230, 234, 246), INK, 4); q_.__exit__()
    p.ell(nx, ny + 26, 70, 13, (0, 0, 8), None, a=.6, blur=8); lit(p, arm, (nx - 100, 640, 1180, ny + 80), amb=am, ka=.15, rims=[(light(c, .3), -5, -5, .8)])
    for q in range(6): e = (t * 2 + q / 6) % 1; p.ell(nx - 16 - 60 * e + 14 * math.sin(q * 9), ny + 26 - 90 * e, 6 * (1 - e), None, (255, 230, 150), None)
    # Bärli runs against the turn of the record
    tr = u > .72; bx = 206 + 16 * math.sin(t * 2.2); bear(p, bx, 1690 - 22 * abs(math.sin(t * (11 if not tr else 7))), 262, "party" if u < .4 else "dizzy" if tr else "shock", (150, 30) if u < .4 else (200 + 20 * math.sin(t * 11), -20 + 20 * math.sin(t * 11)), (.6, 0), .6, .3, v.get("roba", "party"), None, None, t, rot=9 * math.sin(t * 11) * (.6 + .6 * u), amb=am, ka=.22, rims=[(light(c, .2), 7, -6, 1.0)], shade=((20, 8, 50), -12, 10, .4))
    if u > .4: [p.path(spline([(bx + 120 + 40 * k, 1330 - 30 * k + 40 * ((t * 2 + k * .4) % 1)), (bx + 134 + 40 * k, 1352 - 30 * k + 40 * ((t * 2 + k * .4) % 1)), (bx + 120 + 40 * k, 1364 - 30 * k + 40 * ((t * 2 + k * .4) % 1)), (bx + 108 + 40 * k, 1352 - 30 * k + 40 * ((t * 2 + k * .4) % 1))], True), (120, 210, 255), INK, 3) for k in range(2)]
    if v.get("diu"): board(p, 540, 950, v["diu"], 1.3, (255, 226, 90), INK, ease_back(prog(lt, v.get("at", dur * .8), .35)), -4)

# ------------------------------------------------------------------ 19. the bar through a glass
def barra(p, lt, dur, v, t, first):
    """The bar seen from inside a glass on the counter: bubbles rise, ice and a slice of lemon float in front of the lens, everything behind is bent by the drink; the barkeeper shows the price at `at`, Bärli's face comes close to the glass and he drinks: the level sinks. preu: price (default "€3.50") · que: drink (default "CLUB SODA") · color: colour of the drink."""
    at = v.get("at", dur * .45); co = tuple(v.get("color", (250, 180, 50))); dr = _k(lt, dur * .72, dur * .25); lv = 760 + 560 * dr; p.rr(0, 0, W, H, 0, grad(0, H, (40, 20, 60), (90, 40, 90), (40, 22, 50)), None)
    for j in range(3):          # shelves with bottles, lit from behind
        y = 470 + 250 * j; p.rr(-20, y - 190, W + 20, y, 0, grad(y - 190, y, (255, 130, 90), (180, 50, 120)), None, a=.8); r = R(j + 2)
        for k in range(17): x = -10 + 66 * k; h = 110 + 60 * r.random(); cc = [(40, 110, 80), (170, 90, 40), (70, 60, 130), (200, 210, 230), (150, 30, 60)][int(r.random() * 5)]; p.path(soft([(x, y), (x, y - h * .62), (x + 17, y - h * .74), (x + 17, y - h), (x + 35, y - h), (x + 35, y - h * .74), (x + 52, y - h * .62), (x + 52, y)], 6), cc, INK, 4); p.rr(x + 7, y - h * .48, x + 45, y - h * .20, 2, (250, 240, 214), None); p.line([(x + 9, y - h * .58), (x + 9, y - 8)], WHITE, 4, .4)
        p.rr(-20, y, W + 20, y + 24, 0, (70, 36, 50), INK, 5)
    am = (150, 70, 90); K = cara("punk"); K["tall"] = 1.0; k = _k(lt, at - .25, .3)
    fig(p, 700, 1700, 2.0, K, dict(lean=0, head=4 * math.sin(t * 2), an=(24 + 14 * k, 60 + 34 * k), af=(-20, -50 + 14 * math.sin(t * 6)), ln=(3, 0), lf=(-3, 0)), "front", t, am, .18, [((255, 170, 120), -6, -6, .9)], ((40, 10, 50), 10, 8, .4), face="smile", look=-1)
    p.rr(-30, 1300, W + 30, H + 20, 0, grad(1300, H, (150, 70, 62), (70, 30, 54)), INK, 9); [p.rr(20 + 180 * q, 1390, 172 + 180 * q, 1760, 10, grad(1390, 1760, (178, 88, 70), (100, 44, 60)), (96, 40, 52), 5) for q in range(6)]; p.rr(-30, 1286, W + 30, 1346, 12, grad(1286, 1346, (255, 196, 130), (190, 104, 80)), INK, 8); p.line([(0, 1300), (W, 1300)], WHITE, 6, .6)          # the counter
    for x_, c_ in ((120, (255, 90, 160)), (196, (90, 210, 230))): p.path(poly([(x_ - 30, 1190), (x_ + 30, 1190), (x_ + 20, 1290), (x_ - 20, 1290)]), c_, INK, 6, a=.9); p.line([(x_ + 6, 1186), (x_ + 26, 1130)], WHITE, 8)
    if k > 0:
        with p.at(884, 1190 + 40 * (1 - k), k, rot=4 + 1.5 * math.sin(t * 3)): p.rr(-150, -112, 156, 122, 12, (0, 0, 0), None, a=.4, blur=10); p.rr(-154, -116, 150, 116, 12, (34, 46, 44), (150, 100, 66), 12); p.text(0, -58, v.get("que", "CLUB SODA"), 46, (240, 240, 226), max_w=260); p.text(0, 36, v.get("preu", "€3.50"), 118, (255, 226, 90), max_w=262)
    # Bärli comes to the glass
    n = _k(lt, dur * .56, .6); s_ = 330 + 330 * n; bear(p, 330 + 60 * n, 1740 + 250 * n, s_, "happy" if n < .5 else "star" if dr > .85 else "aww", (212, -32), (.4, -.4) if n < .5 else (0, .4), 0 if dr < .05 or dr > .9 else .8, .2, v.get("roba", "hoodie"), None, None, t, rot=3 * math.sin(t * 2), amb=am, ka=.16, rims=[((255, 170, 120), 6, -6, .9)], shade=((40, 10, 50), -10, 10, .4), sh=0)
    # the glass around the camera
    sl = lambda x, k_=0: lv + 26 * math.sin(x * .006 + t * 2.4 + k_) * (1 + 2 * _bump(lt, dur * .72, .8)); top = [(x, sl(x)) for x in range(-40, W + 81, 60)]; D = spline(top + [(W + 60, H + 60), (-60, H + 60)], True); p.path(D, grad(760, H, (*light(co, .45), 40), (*light(co, .1), 84)), None); p.path(spline(top + [(x, sl(x, .9) + 46) for x in range(W + 60, -61, -60)], True), light(co, .55), None, a=.55); p.curve(top, None, WHITE, 9, .8)
    r = R(8)
    for q in range(60): z = .4 + r.random(); y = H + 40 - ((r.random() * 1300 + t * 330 * z) % 1300); x = r.random() * W + 16 * math.sin(t * 5 + q); y > sl(x) + 16 and (p.ell(x, y, 5 + 12 * z, None, WHITE, None, a=.16), p.ell(x, y, 5 + 12 * z, None, None, WHITE, 3, a=.75), p.ell(x - 3 * z, y - 4 * z, 3 * z, None, WHITE, None, a=.9))
    for x, y0, a, w_ in ((170, 60, 16, 200), (330, 130, -22, 150)):          # ice cubes
        with p.at(x + 14 * math.sin(t * 1.1 + x), sl(x) + y0, 1, rot=a + 7 * math.sin(t * .9 + x)): d_ = soft([(-w_ / 2, -w_ / 2), (w_ / 2, -w_ / 2 - 10), (w_ / 2 + 12, w_ / 2), (-w_ / 2 - 6, w_ / 2 + 8)], 30); p.path(d_, (236, 248, 255), None, a=.34); p.path(d_, None, WHITE, 8, a=.75); p.path(soft([(-w_ * .3, -w_ * .32), (w_ * .2, -w_ * .36), (w_ * .12, -w_ * .1), (-w_ * .34, 0)], 16), WHITE, None, a=.5); p.curve([(-w_ * .2, w_ * .3), (w_ * .1, w_ * .1), (w_ * .34, w_ * .3)], None, WHITE, 5, .5)
    ey = _k(lt, dur * .80, dur * .12)
    with p.at(930 - 392 * ey + 10 * math.sin(t) * (1 - ey), (sl(930) + 40) * (1 - ey) + 1262 * ey, 1 + .06 * ey, rot=14 * math.sin(t * .8) + 200 * ey): p.ell(0, 0, 118, None, (255, 220, 60), (226, 160, 30), 9, a=.95); p.ell(0, 0, 98, None, (255, 246, 180), None); [p.path(spline([(math.cos(q * math.pi / 4 + .08) * 20, math.sin(q * math.pi / 4 + .08) * 20), (math.cos(q * math.pi / 4 + .1) * 86, math.sin(q * math.pi / 4 + .1) * 86), (math.cos(q * math.pi / 4 + .68) * 86, math.sin(q * math.pi / 4 + .68) * 86), (math.cos(q * math.pi / 4 + .70) * 20, math.sin(q * math.pi / 4 + .70) * 20)], True), (255, 214, 60), None) for q in range(8)]
    [p.path(spline([(x, 300), (x + 30 * s2, 900), (x + 16 * s2, 1800), (x + 60 * s2, 1800), (x + 84 * s2, 900), (x + 44 * s2, 300)], True), WHITE, None, a=.20, blur=5) for x, s2 in ((20, 1), (1060, -1))]          # reflections on the glass
    for q in range(12): x, y = 60 + 960 * r.random(), 330 + 420 * r.random(); y2 = y + 60 * ((t * .2 + r.random()) % 1); p.ell(x, y2, 8 + 7 * r.random(), 12 + 9 * r.random(), WHITE, None, a=.28); p.ell(x - 3, y2 - 4, 3, None, WHITE, None, a=.8)

# ------------------------------------------------------------------ 20. the departure board
def _flap(p, x, y, w_, h, ch, k, col=(250, 236, 190)):
    """One split-flap letter; k 0..1 = how far it has fallen."""
    p.rr(x + 2, y + 2, x + w_ - 2, y + h - 2, 7, (24, 24, 32), (8, 8, 14), 3); ch != " " and p.text(x + w_ / 2, y + h / 2, ch, h * (.66 if ch != 'M' and ch != 'W' else .56), col)
    if 0 < k < 1: z = abs(math.cos(math.pi * k)); (p.rr(x + 2, y + h / 2 - h / 2 * z, x + w_ - 2, y + h / 2, 6, (52, 52, 66), (8, 8, 14), 3) if k < .5 else p.rr(x + 2, y + h / 2, x + w_ - 2, y + h / 2 + h / 2 * z, 6, (64, 64, 80), (8, 8, 14), 3))
    p.line([(x + 2, y + h / 2), (x + w_ - 2, y + h / 2)], (6, 6, 12), 4)
def panell(p, lt, dur, v, t, first):
    """A huge split-flap board in a station hall, seen from below: the letters clatter into place, then at `at` one row changes. files: up to 4 rows [time, place, note], canvi: [row, new note] (default: the first train goes from "ON TIME" to "+90 MIN"). Bärli waits below with a suitcase, his coffee and his patience shrink."""
    F_ = v.get("files", [["18:04", "POTSDAM", "ON TIME"], ["18:09", "SPANDAU", "ON TIME"], ["18:15", "FLUGHAFEN", "ON TIME"]])[:4]; at = v.get("at", dur * .5); cv = v.get("canvi", [0, "+90 MIN"]); q = lt - at
    p.rr(0, 0, W, H, 0, grad(0, H, (90, 130, 190), (200, 190, 200), (80, 70, 100)), None)
    for k in range(-7, 8): p.line([(540 + 60 * k, 300), (540 + 230 * k, -80)], (54, 60, 92), 14); 1          # glass roof running away
    for j in range(7): y = 300 - 380 * (j / 6) ** 1.6; w_ = 460 + 900 * (j / 6) ** 1.6; p.curve([(540 - w_, y + 60), (540, y - 40), (540 + w_, y + 60)], None, (54, 60, 92), 8 + 2 * j)
    p.path(poly([(0, 420), (W, 420), (W, 1500), (0, 1500)]), grad(420, 1500, (176, 120, 106), (126, 84, 92)), None); [p.line([(0, 440 + 34 * j), (W, 440 + 34 * j)], (110, 70, 80), 3, .6) for j in range(32)]; [p.line([(40 + 90 * i + 45 * (j % 2), 440 + 34 * j), (40 + 90 * i + 45 * (j % 2), 474 + 34 * j)], (110, 70, 80), 3, .6) for j in range(31) for i in range(13)]
    for x in (-60, 940): p.path(spline([(x, 1500), (x, 1180), (x + 100, 1080), (x + 200, 1180), (x + 200, 1500)], False), (60, 50, 84), INK, 8); p.glow(x + 100, 1330, 170, (255, 210, 130), .7)
    p.path(poly([(0, 1500), (W, 1500), (W, H), (0, H)]), grad(1500, H, (196, 186, 190), (96, 88, 116)), INK, 6); [p.line([(540 + (x - 540) * .75, 1500), (540 + (x - 540) * 1.9, H)], (140, 130, 146), 4, .7) for x in range(-400, 1500, 130)]; [p.line([(0, 1500 + 14 * j * j + 30 * j), (W, 1500 + 14 * j * j + 30 * j)], (140, 130, 146), 4, .7) for j in range(1, 5)]
    # board
    y0, rh = 742, 124; n = len(F_); p.c.save(); sh = 6 * math.sin(t * 50) * _bump(lt, at + .5, .4); p.c.translate(sh, 0); [p.line([(x, 300), (x, y0 - 80)], (50, 52, 70), 13) for x in (180, 900)]; p.rr(30, y0 - 86, 1062, y0 + rh * n + 38, 16, (0, 0, 0), None, a=.45, blur=18); p.rr(22, y0 - 94, 1058, y0 + rh * n + 28, 16, (44, 46, 64), INK, 9); p.text(130, y0 - 44, "ABFAHRT", 46, WHITE, max_w=180); p.text(960, y0 - 44, "%02d:%02d" % (int(F_[0][0][:2]), int(F_[0][0][3:]) - 2 if int(F_[0][0][3:]) > 1 else 0), 50, (255, 214, 90))
    al = " ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789:+"; 
    for i, (tm, pl, no) in enumerate(F_):
        ch = i == cv[0] and q > 0; no2 = cv[1] if ch else no; y = y0 + rh * i; cells = [(38, 5, 41, tm, (255, 214, 90)), (254, 9, 46, pl[:9], (250, 246, 234)), (682, 7, 52, no2[:7], (255, 80, 70) if ch else (120, 230, 150))]
        for x, m, w_, s_, col in cells:
            for k in range(m):
                c = s_[k] if k < len(s_) else " "; t0 = .06 * k + .16 * i if not (ch and x == 682) else at + .05 * k; el = lt - t0; T = .55
                if first and not (ch and x == 682): _flap(p, x + w_ * k, y, w_, 104, c, 0, col)
                elif el < 0 or el < T and el >= 0: z = max(0, el) / .07; _flap(p, x + w_ * k, y, w_, 104, al[(int(z) * 7 + k * 5 + i * 3) % len(al)] if el >= 0 else (no[k] if ch and x == 682 and k < len(no) else " "), z % 1, col)
                else: _flap(p, x + w_ * k, y, w_, 104, c, 0, col)
        if ch and q > .7: p.rr(674, y - 7, 1052, y + 111, 9, None, (255, 80, 70), 8, a=.5 + .5 * math.sin(t * 9))
    p.c.restore(); am = (150, 120, 140); ky = [((255, 226, 180), -6, -6, .8)]; sd = ((50, 30, 80), 10, 8, .4)
    # travellers: they all turn into statues of patience
    for k, (x, y, s_, sd2) in enumerate(((160, 1640, .98, 5), (930, 1660, 1.04, 28))): L = who(sd2, cut="coat", top=[(70, 110, 140), (190, 120, 60)][k], bottom="slim"); L["tall"] = 1.0; p.ell(x, y, 90, 15, (30, 20, 50), None, a=.4, blur=8); fig(p, x, y, s_, L, dict(lean=0, head=-12, an=(8, 24), af=(-10, -20), ln=(3, 0), lf=(-4, 0)) if q < .6 else dict(lean=0, head=4, an=(34, 158), af=(-34, -158), ln=(3, 0), lf=(-4, 0)), "back" if q < .6 else "front", t + k, am, .12, ky, sd, face="o")
    sit = _k(lt, at + 1.0, .3); bx = 520; p.ell(bx + 170, 1716, 110, 18, (30, 20, 50), None, a=.45, blur=9); p.rr(bx + 90, 1520, bx + 260, 1700, 20, (60, 150, 160), INK, 8); [p.line([(bx + 130 + 45 * k, 1530), (bx + 130 + 45 * k, 1692)], (40, 116, 130), 8) for k in range(3)]; p.path(spline([(bx + 140, 1520), (bx + 144, 1470), (bx + 206, 1470), (bx + 210, 1520)], False), None, INK, 13); [p.ell(x, 1706, 15, None, (40, 36, 50), INK, 4) for x in (bx + 120, bx + 230)]; p.rr(bx + 110, 1560, bx + 160, 1596, 5, (255, 210, 90), INK, 3)
    bear(p, bx - 10, 1716, 290, "happy" if q < .15 else "shock" if q < 1.0 else "grumpy", (212, -30) if q > .15 else (212, 40), (.3, -.9) if q < 1.0 else (0, 0), .8 if .15 < q < 1 else 0, .3, v.get("roba", "puffer"), None, None, t, amb=am, ka=.10, rims=ky, shade=sd)
    pg = _k(lt, at + 1.15, .45)          # patience: a pigeon moves in on his head
    if pg > 0:
        x, y = bx - 10 + 420 * (1 - pg), 1296 - 330 * (1 - pg); fl_ = pg < .98
        with p.at(x, y, .82, sx=-1): p.path(poly([(-96, -30), (-160, -14), (-152, -50), (-92, -62)]), (104, 112, 140), INK, 6); p.path(spline([(-108, -38), (-60, -84), (10, -88), (52, -116), (86, -104), (84, -56), (50, -8), (-30, 2)], True), (142, 150, 180), INK, 7); p.ell(66, -110, 36, None, (110, 120, 150), INK, 6); p.path(poly([(98, -116), (128, -104), (98, -96)]), (255, 190, 80), INK, 4); p.ell(74, -116, 9, None, (255, 150, 60), INK, 3); p.path(spline([(-70, -56), (-20, -70 - (90 * abs(math.sin(t * 22)) if fl_ else 0)), (20, -44), (-30, -22)], True), (112, 120, 152), INK, 5); p.path(spline([(36, -74), (62, -64), (92, -76), (82, -52), (46, -48)], True), (120, 200, 170), None, a=.8); fl_ or [p.line([(-10 + 24 * q_, 0), (-12 + 24 * q_, 16)], (255, 150, 90), 7) for q_ in range(2)]
    sx_ = -190 + 1010 * clamp(lt / dur); bo = 10 * math.sin(t * 5)          # a snail is faster than this train
    with p.at(sx_, 1836, 1.05): p.ell(0, 6, 180, 18, (30, 20, 50), None, a=.45, blur=9); p.path(spline([(-190, 0), (-120, -30), (60, -40), (118, -120), (170, -126), (178, -84), (140, -20), (110 + bo, 2)], True), (240, 200, 130), INK, 8); [(p.line([(150 + 18 * e, -122), (164 + 34 * e, -178 + bo * e)], INK, 13), p.line([(150 + 18 * e, -122), (164 + 34 * e, -178 + bo * e)], (240, 200, 130), 6), p.ell(164 + 34 * e, -184 + bo * e, 15, None, WHITE, INK, 5), p.ell(168 + 34 * e, -184 + bo * e, 6, None, INK, None)) for e in (-1, 1)]; p.curve([(140, -86), (154, -76), (170, -86)], None, INK, 6); p.ell(-34, -104, 98, None, (236, 110, 90), INK, 8); p.curve([(math.cos(a_) * a_ * 9 - 34, math.sin(a_) * a_ * 9 - 104) for a_ in [q_ * .5 for q_ in range(20)]], None, (150, 50, 70), 9); [p.line([(-230 - 60 * q_, -40 - 46 * q_), (-160 - 60 * q_, -40 - 46 * q_)], WHITE, 8, .7) for q_ in range(3)]

# ------------------------------------------------------------------ 21. from the bottom of the bowl
def bol(p, lt, dur, v, t, first):
    """Noodle soup seen from the bottom of the bowl: a round hole of light with Bärli's hungry face, noodles, egg, spring onion and broth above the lens; the chopsticks dive in, lift the noodles, and at `at` he slurps: the soup drops and the price is written on the bowl's rim. preu: price (e.g. "€9") · nom: the dish · color: broth."""
    at = v.get("at", dur * .55); br = tuple(v.get("color", (214, 120, 50))); dr = _k(lt, at, dur * .35); cx, cy, rd = 540, 1080, 452; am = mix(br, (90, 40, 50), .3)
    p.rr(0, 0, W, H, 0, skia.GradientShader.MakeRadial((cx, cy), 1080, [rgba((232, 236, 246)), rgba((160, 60, 60)), rgba((92, 26, 44)), rgba((40, 12, 30))], [0, .42, .62, 1.0]), None)
    for k in range(40):          # glazed pattern round the wall of the bowl
        a = math.tau * k / 40; z = 640; q = p.at(cx + math.cos(a) * z, cy + math.sin(a) * z, 1, rot=math.degrees(a) + 90); q.__enter__(); p.path(poly([(-44, 34), (-44, -34), (30, -34), (30, 12), (-16, 12), (-16, -10), (6, -10)]), None, (246, 214, 150), 8, a=.8); q.__exit__()
    p.ell(cx, cy, 560, None, None, (246, 214, 150), 7, a=.8); p.ell(cx, cy, 730, None, None, (246, 214, 150), 7, a=.6); p.ell(cx, cy, rd + 26, None, (250, 244, 232), INK, 8)
    hole = skia.Path().addCircle(cx, cy, rd)
    with inside(p, hole):
        p.rr(0, 0, W, H, 0, grad(600, 1560, (70, 40, 90), (190, 90, 80)), None); [(p.line([(x, 560), (x, y)], INK, 5), p.ell(x, y + 60, 62, 72, (232, 60, 60), INK, 6), [p.curve([(x - 30 + 30 * j, y - 6), (x - 44 + 44 * j, y + 60), (x - 30 + 30 * j, y + 126)], None, (170, 30, 44), 4) for j in range(3)], p.glow(x, y + 60, 190, (255, 120, 80), .6)) for x, y in ((210, 700), (400, 650), (690, 650), (880, 700))]
        bear(p, cx, 1700 - 40 * _k(lt, at - .2, .3) + 5 * math.sin(t * 2), 560, "star" if lt < at else "yum" if dr > .8 else "happy", (225, -45), (0, .9), .15 if lt < at else (.9 if dr < .8 else 0), .4, v.get("roba", "hoodie"), None, None, t, rot=2 * math.sin(t * 1.4), amb=am, ka=.12, rims=[((255, 190, 130), 0, -9, .8)], shade=((70, 20, 50), 0, 16, .35), sh=0)
    # broth over the lens
    soup = skia.Path().addCircle(cx, cy, rd - 0)
    al = .42 * (1 - dr); p.rr(0, 0, W, H, 0, br, None, a=al * .55); p.ell(cx, cy, rd * 1.16, None, br, None, a=al); r = R(7)
    for q in range(26): a, z = r.random() * math.tau, 330 + 260 * r.random(); x, y = cx + math.cos(a + t * .12) * z, cy + math.sin(a + t * .12) * z; s_ = 16 + 40 * r.random(); al > .02 and (p.ell(x, y, s_, s_ * .92, (255, 206, 110), None, a=.26 * (1 - dr)), p.ell(x, y, s_, s_ * .92, None, (255, 236, 170), 4, a=.7 * (1 - dr)), p.ell(x - s_ * .3, y - s_ * .3, s_ * .2, None, WHITE, None, a=.8 * (1 - dr)))
    # toppings round the edge
    out = 170 * dr
    def egg(z, x, y, a):
        with z.at(x, y, 1, rot=a): z.path(spline([(-112, 0), (-70, -84), (20, -92), (112, -20), (96, 60), (0, 92), (-84, 66)], True), (252, 250, 240), INK, 7); z.ell(4, -4, 56, 52, grad(-50, 50, (255, 190, 60), (240, 130, 40)), (200, 100, 40), 5); z.ell(-14, -22, 15, 10, WHITE, None, a=.8)
    egg(p, 190 - out, 1370 + 8 * math.sin(t * 1.2), 20 + 6 * math.sin(t)); egg(p, 330 - out, 1500 + out * .5 + 8 * math.sin(t * 1.4), -16 + 6 * math.sin(t * .8))
    with p.at(880 + out, 1330 + 10 * math.sin(t), 1, rot=10 * math.sin(t * .7)): p.path(spline([(100 * math.cos(q * math.tau / 24) * (1 + .10 * (q % 2)), 100 * math.sin(q * math.tau / 24) * (1 + .10 * (q % 2))) for q in range(24)], True), (252, 246, 240), INK, 6); p.curve([(math.cos(q * .5) * (8 + 4.4 * q), math.sin(q * .5) * (8 + 4.4 * q)) for q in range(15)], None, (255, 90, 140), 14)          # narutomaki
    with p.at(850 + out, 860 - out * .5, 1, rot=-24): p.path(soft([(-90, -170), (90, -170), (84, 170), (-86, 160)], 10), (30, 60, 50), INK, 7); [p.line([(-70, -140 + 34 * q), (70, -150 + 34 * q)], (56, 96, 76), 5, .6) for q in range(9)]          # nori
    for q in range(22): a, z = math.tau * q / 22 + t * .08 + .3 * r.random(), 330 + 170 * r.random() + out; x, y = cx + math.cos(a) * z, cy + math.sin(a) * z; p.ell(x, y, 25, 23, (150, 214, 90), (50, 110, 50), 5); p.ell(x, y, 12, 11, (226, 246, 190), (90, 160, 70), 3)
    # noodles: a tangle, a bundle goes up with the chopsticks
    nl = (255, 222, 130); up = _k(lt, dur * .26, .5); lift = 330 * up * (1 + 0 * dr); gone = dr
    for q in range(26):          # the tangle on the bottom, right in front of the lens
        y0 = 1610 + 13 * q + 330 * gone; f_ = .0052 + .0022 * ((q * 7) % 5) / 4; A_ = 34 + 22 * ((q * 3) % 4); pts = [(x_, y0 + A_ * math.sin(x_ * f_ + q * 1.9 + .25 * math.sin(t * 1.2 + q)) + 90 * ((x_ - 540) / 540) ** 2 * -1) for x_ in range(-60, W + 90, 60)]; cc = mix(nl, (240, 180, 80), .35 * ((q * 5) % 3) / 2); p.curve(pts, None, dark(cc, .5), 34); p.curve(pts, None, cc, 26); p.curve([(a - 2, b - 6) for a, b in pts], None, WHITE, 5, .45)
    dive = _k(lt, dur * .06, .4); ex, ey = 560, 700 + 760 * dive - lift * 1.25; pull = 1 - _k(lt, at, dur * .3)
    if up > .02:
        for q in range(9): x = ex - 70 + 17 * q; w_ = 10 * math.sin(t * 5 + q); y1 = ey + 40; b_ = 1800 - 620 * (1 - pull); b_ > y1 + 20 and (lambda P_: (p.curve(P_, None, dark(nl, .45), 25), p.curve(P_, None, nl if q % 2 else light(nl, .2), 18)))([(x, y1), (x + w_, (y1 + b_) / 2), (x - 50 + 14 * q + w_ * 2, b_)])
    def bast(z):
        for s_ in (-1, 1): z.limb([(ex + 500 + 60 * s_, ey - 760 - 40 * s_), (ex + 60 * (1 - up) * s_ + 20 * s_, ey + 60 + 14 * s_)], (190, 60, 56), 25, INK, 7); z.line([(ex + 160 + 40 * s_, ey - 250), (ex + 230 + 42 * s_, ey - 356)], (250, 214, 130), 15)
    lit(p, bast, (300, -200, 1180, 1700), amb=am, ka=.08, rims=[((255, 220, 170), -4, -4, .8)])
    [p.path(spline([(x + 26 * math.sin(t * 1.4 + k), 900), (x - 50 + 40 * math.sin(t * 1.1 + k), 640), (x + 40 + 40 * math.sin(t * 1.3 + k), 360)], False), None, WHITE, 80, a=.07, blur=26) for k, x in enumerate((300, 560, 800))]
    if lt > at: r2 = R(9); u = lt - at; [p.ell(cx + math.cos(a_) * 520 * u * s2, 1150 + math.sin(a_) * 420 * u * s2 + 700 * u * u, 9 + 9 * s2, None, light(br, .3), None, a=clamp(1.4 - u)) for a_, s2 in ((r2.random() * math.tau, .4 + r2.random()) for _ in range(20))] if u < 1.4 else None
    if v.get("preu"): board(p, 250, 1010, v["preu"], 1.35, (255, 226, 90), INK, ease_back(prog(lt, v.get("preu_at", at + .3), .35)), -7, w=150)

# ------------------------------------------------------------------ 22. the Ring as a merry-go-round
def ring(p, lt, dur, v, t, first):
    """The circle line as a fairground ride seen from a drone at night: a small S-Bahn runs round and round a toy Berlin (TV tower, blocks, river, trees), the clock in the middle counts the minutes of one lap and Bärli, giant, sits in the centre as the operator with a lever. min: minutes of a lap (default 60) · nit: True · diu: sign at the end."""
    M_ = v.get("min", 60); u = clamp(lt / max(.1, dur * .84)); u = u * u * (3 - 2 * u); nit = v.get("nit", True); cx, cy, rx, ry = 540, 1230, 486, 330; sk = [(20, 22, 64), (70, 50, 120)] if nit else [(120, 190, 240), (220, 240, 246)]; am = (70, 60, 130) if nit else (150, 150, 170); ka = .26 if nit else .08
    p.rr(0, 0, W, H, 0, grad(0, H, *sk, sk[0]), None); r = R(5)
    if nit: [p.ell(r.random() * W, r.random() * 760, 1.4 + 2 * r.random(), None, WHITE, None, a=.8 * r.random()) for _ in range(60)]
    else: [p.ell(x, y, 130, 40, WHITE, None, a=.7, blur=6) for x, y in ((200, 560), (860, 640))]
    # the disc of the city, floating
    p.ell(cx, cy + 250, rx + 20, 90, (6, 4, 20), None, a=.45, blur=30); p.path(spline([(cx - rx - 60, cy + 20), (cx - 380, cy + 330), (cx - 120, cy + 470), (cx + 160, cy + 450), (cx + 400, cy + 310), (cx + rx + 60, cy + 20)], True), grad(cy, cy + 460, (120, 82, 74), (50, 32, 56)), INK, 8); [p.path(poly([(x - 30, y), (x + 34, y - 8), (x + 12, y + 60)]), (150, 104, 86), INK, 4) for x, y in ((250, 1500), (430, 1580), (650, 1570), (840, 1480))]
    gr = (70, 130, 90) if not nit else (46, 96, 92); p.ell(cx, cy + 12, rx + 66, ry + 52, dark(gr, .35), INK, 8); p.ell(cx, cy, rx + 66, ry + 52, grad(cy - ry, cy + ry, light(gr, .05), dark(gr, .12)), INK, 7)
    with inside(p, skia.Path().addOval(skia.Rect.MakeLTRB(cx - rx - 60, cy - ry - 46, cx + rx + 60, cy + ry + 46))): p.curve([(-20, cy - 40), (200, cy - 90), (380, cy + 60), (560, cy - 10), (720, cy + 110), (900, cy + 30), (1120, cy + 90)], None, (60, 120, 190), 46); p.curve([(-20, cy - 46), (200, cy - 96), (380, cy + 54), (560, cy - 16), (720, cy + 104), (900, cy + 24), (1120, cy + 84)], None, (130, 190, 240), 7, .7)
    P = lambda a, k=1.0: (cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k)
    ov = lambda k: skia.Rect.MakeLTRB(cx - rx * k, cy - ry * k, cx + rx * k, cy + ry * k)          # tracks
    p.ell(cx, cy, rx, ry, None, (70, 60, 74), 40); [p.line([P(a, .955), P(a, 1.045)], (130, 100, 84), 9) for a in [math.tau * q / 72 for q in range(72)]]; [p.ell(cx, cy, rx * k, ry * k, None, (214, 218, 232), 5) for k in (.978, 1.022)]
    things = []
    for q in range(110):
        a, z = q * 2.39996, .22 + .66 * math.sqrt(q / 110); x, y = P(a, z); x += 14 * r.random(); h = 46 + 74 * r.random() * (1.5 - z)
        if (abs(x - cx) < 150 and y > cy - 40) or abs(y - (cy + 20 + (x - cx) * .12)) < 26: continue
        things.append((y, "casa" if r.random() < .66 else "arbre", x, h, q))
    for q in range(12): a = math.tau * q / 12 + .13; x, y = P(a, 1.10); things.append((y, "arbre", x, 70, q))
    things.append((cy - 130, "torre", cx - 226, 0, 0)); base = -math.pi / 2 + math.tau * u
    for j in range(3):
        for s2 in range(6): a = base - .155 * j - .024 * s2; x, y = P(a); things.append((y + .01 * s2, "tren", x, a, (j, s2)))
    things.append((cy + 70, "ossa", 0, 0, 0))
    for y, n_, x, h, q in sorted(things, key=lambda z: z[0]):
        if n_ == "casa":
            c = [(226, 160, 110), (200, 110, 120), (150, 150, 190), (230, 206, 150)][q % 4]; c = mix(c, (60, 50, 130), .35) if nit else c; w_ = 25; p.path(poly([(x + w_, y), (x + w_ + 20, y - 12), (x + w_ + 20, y - h - 12), (x + w_, y - h)]), dark(c, .35), INK, 4); p.rr(x - w_, y - h, x + w_, y, 2, c, INK, 4); p.path(poly([(x - w_, y - h), (x + w_, y - h), (x + w_ + 20, y - h - 12), (x - w_ + 20, y - h - 12)]), (150, 70, 70) if q % 3 else light(c, .2), INK, 4); [p.rr(x - 20 + 16 * i, y - h + 12 + 22 * j, x - 11 + 16 * i, y - h + 24 + 22 * j, 1, (255, 220, 130) if (i * 3 + j * 5 + q) % 3 else dark(c, .5), None) for i in range(3) for j in range(int((h - 14) / 22))]
        elif n_ == "arbre": p.line([(x, y), (x, y - 30)], (90, 60, 60), 9); p.ell(x, y - 46, 25, 29, mix((90, 170, 90), (50, 60, 130), .3 * nit), INK, 4); p.ell(x - 7, y - 54, 9, 8, WHITE, None, a=.25)
        elif n_ == "torre": c = (190, 194, 220); p.path(poly([(x - 14, y), (x + 14, y), (x + 6, y - 250), (x - 6, y - 250)]), c, INK, 5); p.line([(x, y - 290), (x, y - 420)], (230, 90, 90), 9); p.ell(x, y - 262, 36, None, grad(y - 300, y - 226, WHITE, (130, 134, 170)), INK, 5); p.line([(x - 35, y - 262), (x + 35, y - 262)], (90, 94, 130), 6); p.glow(x, y - 420, 50, (255, 80, 80), .5 + .5 * math.sin(t * 5))
        elif n_ == "tren":
            a = h; j, s2 = q; tx, ty = -math.sin(a) * rx, math.cos(a) * ry; m = math.hypot(tx, ty); tx, ty = tx / m, ty / m; L_ = 13; p.path(poly([(x - tx * L_, y - ty * L_ + 4), (x + tx * L_, y + ty * L_ + 4), (x + tx * L_, y + ty * L_ - 18), (x - tx * L_, y - ty * L_ - 18)]), (170, 40, 50), (170, 40, 50), 5); p.path(poly([(x - tx * L_, y - ty * L_ - 18), (x + tx * L_, y + ty * L_ - 18), (x + tx * L_, y + ty * L_ - 54), (x - tx * L_, y - ty * L_ - 58)]), (240, 190, 80), (236, 184, 80), 5); s2 % 2 == 0 and p.path(poly([(x - tx * 8, y - ty * 8 - 26), (x + tx * 8, y + ty * 8 - 26), (x + tx * 8, y + ty * 8 - 46), (x - tx * 8, y - ty * 8 - 46)]), (255, 244, 200) if nit else (60, 60, 80), INK, 2.5); p.line([(x - tx * L_, y - ty * L_ - 58), (x + tx * L_, y + ty * L_ - 58)], (90, 80, 90), 11); j == 0 and s2 == 0 and nit and p.glow(x + tx * 40, y + ty * 40 - 20, 110, (255, 240, 180), .9)
        else:
            p.ell(cx, cy + 96, 150, 40, (20, 14, 40), None, a=.5, blur=9); p.rr(cx - 104, cy + 34, cx + 104, cy + 112, 14, (214, 60, 80), INK, 7); [p.ell(cx - 84 + 28 * i, cy + 50, 7, None, (255, 236, 150) if (i + int(t * 6)) % 2 else (200, 120, 60), None) for i in range(7)]; p.glow(cx, cy - 40, 330, (255, 210, 130), .62); bear(p, cx, cy + 60, 226, "sleepy" if .55 < u < .93 else "dizzy" if u >= .93 else "party", (212, 60 + 20 * math.sin(t * 4)), (0, 0), .4 if u < .5 else .2, .3, v.get("roba", "conductor"), "cap", None, t, rot=(7 * math.sin(t * 1.5) if u > .55 else 3 * math.sin(t * 5)), amb=(255, 220, 170), ka=.05, rims=[((255, 210, 140), 6, -6, .9)], shade=((20, 10, 60), -8, 8, .35), sh=0); p.line([(cx + 118, cy + 60), (cx + 150 + 12 * math.sin(t * 4), cy - 30)], (200, 206, 226), 13); p.ell(cx + 150 + 12 * math.sin(t * 4), cy - 36, 18, None, (255, 210, 80), INK, 5)
    with p.at(590, 700, 1): p.rr(-196, -86, 206, 96, 28, (0, 0, 0), None, a=.4, blur=12); p.rr(-202, -92, 200, 90, 28, (28, 26, 44), (240, 200, 90), 9); [p.ell(-184 + 36.6 * i, y, 7, None, (255, 240, 160) if (i + int(t * 5)) % 2 else (190, 110, 60), None) for i in range(11) for y in (-74, 72)]; p.text(0, -1, "%d MIN" % round(M_ * u), 112, (255, 240, 200), max_w=350)
    if v.get("diu"): board(p, 540, 880, v["diu"], 1.15, (90, 220, 130), INK, ease_back(prog(lt, v.get("at", dur * .82), .35)), -4)

# ------------------------------------------------------------------ 23. two options on the mixing desk
def mescla(p, lt, dur, v, t, first):
    """A DJ desk from above: two turning records are two options, two hands work, the crossfader slides to the winner at `at` and its side lights up. a / b: [name, value], guanya: "a" or "b" (default "b"). Bärli peeks over the edge of the desk."""
    at = v.get("at", dur * .58); at2 = v.get("at_b", dur * .32); (na, pa), (nb, pb) = v.get("a", ["CLUB A", "€25"]), v.get("b", ["CLUB B", "€0"]); w = -1 if v.get("guanya", "b") == "a" else 1; f = _k(lt, at, .45); wb = .5 + .5 * _beat(t); on = lt >= at
    p.rr(0, 0, W, H, 0, grad(0, H, (58, 30, 92), (84, 50, 130), (40, 24, 74)), None); r = R(3); [p.ell(r.random() * W, r.random() * H, 1.6, None, (110, 104, 140), None, a=.35) for _ in range(260)]; [p.glow(540 + s_ * 420, 980, 620, c, (.30 if not on else .62 if s_ == w else .06)) for s_, c in ((-1, (255, 60, 150)), (1, (60, 220, 190)))]; [beam(p, 540 + s_ * 420, -60, 90 + s_ * 20 + 16 * math.sin(t * 1.7 + s_), 1500, 30, 300, c, .30, 20) for s_, c in ((-1, (255, 60, 150)), (1, (60, 220, 190))) if not on or s_ == w]
    for j in range(4):          # the crowd in front of the desk, seen over the decks
        for k in range(8):
            x = 50 + 142 * k + 70 * (j % 2) + 6 * math.sin(k * 7); sd_ = -1 if x < 540 else 1; liv = 1.0 if not on or sd_ == w else .25; y = 450 + 88 * j - 26 * liv * abs(math.sin(t * 6.6 + k * 1.3 + j)); cc = mix((255, 60, 150) if sd_ < 0 else (60, 220, 190), (24, 14, 50), .62 - .10 * j if liv == 1 else .88); sz = .74 + .10 * j
            for e in (-1, 1):
                if (k + j + e) % 3: p.limb([(x + e * 34 * sz, y + 50 * sz), (x + e * 56 * sz, y - 10 * sz), (x + (e * 44 + 12 * math.sin(t * 6.6 + k)) * sz, y - 92 * sz * (.55 + .45 * liv))], cc, 19 * sz, INK, 4)
            p.path(spline([(x - 62 * sz, y + 120 * sz), (x - 50 * sz, y + 50 * sz), (x, y + 34 * sz), (x + 50 * sz, y + 50 * sz), (x + 62 * sz, y + 120 * sz)], True), dark(cc, .15), INK, 5); p.ell(x, y, 34 * sz, 39 * sz, cc, INK, 5); (k * 3 + j) % 4 == 0 and p.ell(x, y - 40 * sz, 18 * sz, None, cc, INK, 4); (k + j) % 4 == 1 and p.path(poly([(x - 26 * sz, y - 28 * sz), (x + 26 * sz, y - 28 * sz), (x, y - 92 * sz)]), light(cc, .25), INK, 4)
    p.rr(-20, 668, W + 20, H + 20, 0, grad(668, H, (72, 48, 116), (52, 30, 88), (30, 18, 56)), INK, 9); p.line([(0, 682), (W, 682)], (200, 160, 255), 5, .5); [p.glow(540 + s_ * 300, 980, 560, c, .34 if not on else .6 if s_ == w else .05) for s_, c in ((-1, (255, 60, 150)), (1, (60, 220, 190)))]          # the desk
    for s_, nm, pr, c, t0 in ((-1, na, pa, (255, 70, 150), .15), (1, nb, pb, (60, 220, 190), at2)):
        x, y = 540 + s_ * 292, 960; live = not on or s_ == w; sp = t * 2.6 * (1 if live else max(0, 1 - (lt - at) * 2)); g = 1 if live else 1 - .55 * f
        p.rr(x - 244, y - 262, x + 244, y + 292, 22, (8, 6, 16), None, a=.6, blur=16); p.rr(x - 252, y - 270, x + 236 + 8, y + 284, 22, grad(y - 270, y + 284, (78, 74, 100), (46, 42, 64)), INK, 8)
        p.ell(x, y, 226, None, (18, 16, 26), INK, 7); [p.ell(x, y, z, None, None, (58, 52, 76), 2.4, a=.8) for z in range(112, 222, 11)]; [p.path(poly([(x, y), (x + math.cos(sp * .3 + q + d_) * 222, y + math.sin(sp * .3 + q + d_) * 222), (x + math.cos(sp * .3 + q - d_) * 222, y + math.sin(sp * .3 + q - d_) * 222)]), light(c, .4), None, a=.20, blur=5) for q in (0, math.pi) for d_ in (.16,)]
        p.ell(x, y, 122, None, mix((70, 66, 90), c, g), INK, 6); p.c.save(); p.c.translate(x, y); p.c.rotate(14 * math.sin(sp * .5)); p.text(0, -40, nm, 50, INK if live else (30, 28, 40), max_w=190); lt >= t0 and p.text(0, 32, pr, 98, WHITE, max_w=204, out=INK, ow=8); p.c.restore(); p.ell(x, y - 92, 7, None, (20, 18, 28), None)
        an = 7 + 2 * math.sin(t * 7); p.c.save(); p.c.translate(x + 200, y - 224); p.c.rotate(an); p.ell(0, 0, 36, None, (190, 194, 214), INK, 6); p.limb([(0, 0), (-6, 190), (-34, 262)], (214, 218, 234), 13, INK, 5); p.rr(-58, 250, -14, 306, 6, (40, 36, 54), INK, 5); p.c.restore()          # tone arm
        [p.rr(x - 226 + 50 * k, y + 238, x - 190 + 50 * k, y + 266, 6, NEON[k % 5] if (int(t * 6.6) + k) % 4 == 0 and live else (62, 58, 82), INK, 3.4) for k in range(9)]
    # mixer
    p.rr(330, 1290, 750, 1760, 20, (8, 6, 16), None, a=.6, blur=16); p.rr(322, 1280, 758, 1750, 20, grad(1280, 1750, (92, 88, 116), (54, 50, 74)), INK, 8)
    for s_ in (-1, 1):
        live = not on or s_ == w; h = int((13 if live else 13 * (1 - f)) * (.55 + .45 * abs(math.sin(t * 6.6 + s_)))); [p.rr(540 + s_ * 58 - 24, 1700 - 25 * k - 340, 540 + s_ * 58 + 24, 1718 - 25 * k - 340, 3, ((90, 230, 130) if k < 8 else (255, 210, 70) if k < 11 else (255, 70, 80)) if k < h else (40, 36, 54), None) for k in range(3, 3)]; [p.rr(540 + s_ * 30 - 17, 1560 - 19 * k, 540 + s_ * 30 + 17, 1573 - 19 * k, 2, ((90, 230, 130) if k < 8 else (255, 210, 70) if k < 11 else (255, 70, 80)) if k < h else (38, 34, 52), None) for k in range(13)]
        for k in range(3): x, y = 540 + s_ * 136, 1340 + 84 * k; a = math.radians(-90 + 70 * math.sin(t * (1 + .3 * k) + k + s_)); p.ell(x, y, 33, None, (34, 30, 48), INK, 6); p.ell(x, y, 23, None, grad(y - 23, y + 23, (150, 146, 176), (84, 80, 106)), INK, 4); p.line([(x, y), (x + math.cos(a) * 26, y + math.sin(a) * 26)], WHITE, 7)
    p.rr(396, 1650, 684, 1672, 9, (18, 16, 26), INK, 4); [p.line([(410 + 32.5 * k, 1626), (410 + 32.5 * k, 1642)], (170, 166, 196), 4) for k in range(9)]; fx_ = 540 + 108 * (math.sin(t * 2.4) * .45 * (1 - f) + w * f); p.rr(fx_ - 25, 1612, fx_ + 25, 1712, 8, grad(1612, 1712, WHITE, (150, 150, 176)), INK, 6); p.line([(fx_, 1622), (fx_, 1702)], (255, 60, 90), 7)
    # hands: one on the winner's record, one on the crossfader
    am = (70, 50, 110); rm = [(((255, 90, 160) if w < 0 else (90, 240, 200)) if on else (200, 170, 255), -6, -7, .9)]
    def hand(z, x, y, a, sk, sl, n=4, L_=1.0):          # Bärli's paw from above
        fur = (150, 94, 62)
        with z.at(x, y, L_, rot=a):
            part(z, taper([(30, 760), (14, 300), (0, 90)], (196, 160, 150), end=False), fur, 8); part(z, taper([(44, 820), (20, 300)], (262, 226), end=False), sl, 9); [z.line([(-96 + 38 * q, 316), (-92 + 38 * q, 352)], dark(sl, .3), 6) for q in range(6)]
            for k in range(4): bx = -72 + 48 * k; by = -34 - (16, 34, 34, 16)[k]; z.path(poly([(bx - 9, by - 22), (bx + 9, by - 22), (bx, by - 58)]), (60, 40, 40), INK, 4); part(z, spline([(bx - 34, by + 20), (bx - 26, by - 22), (bx, by - 36), (bx + 26, by - 22), (bx + 34, by + 20)], True), fur, 7)
            part(z, spline([(-106, 60), (-92, -14), (-40, -44), (40, -44), (92, -14), (106, 60), (70, 134), (0, 152), (-70, 134)], True), fur, 8); z.ell(-34, 10, 34, 20, light(fur, .3), None, a=.5, blur=8); z.rr(-104, 170, 104, 200, 10, (120, 255, 150), INK, 6)
    hx, hy = 540 + w * 292 - w * 40, 1080 + 16 * math.sin(t * 6.6); lit(p, lambda z: hand(z, hx + 90 * w, hy + 130, w * -24, None, (70, 60, 96)), (-60, 880, W + 60, H + 60), amb=am, ka=.22, rims=rm, shade=((20, 8, 50), 8, 12, .4)) if on or lt > dur * .12 and False else None
    lit(p, lambda z: hand(z, fx_ + 4, 1790, -w * 14, None, (70, 60, 96)), (100, 1500, 980, H + 60), amb=am, ka=.22, rims=rm, shade=((20, 8, 50), 8, 12, .4))
    if on:
        x, y = 540 + w * 292, 960; q = lt - at; [p.star(x + math.cos(k * .7) * (240 + 170 * q), y + math.sin(k * .7) * (240 + 170 * q), 26 * max(0, 1 - q), WHITE) for k in range(9) if q < 1]; p.ell(x, y, 238 + 10 * wb, None, None, (255, 90, 160) if w < 0 else (110, 255, 214), 13, a=.6 + .4 * wb); [p.text(x + 150 * math.sin(t * 1.6 + 2.1 * k), y - 330 - 80 * ((t * .7 + k / 3) % 1), "♪", 90, WHITE, a=.9) for k in range(0)]

# ------------------------------------------------------------------ 24. the flea market gets cheaper
def mercat(p, lt, dur, v, t, first):
    """A Sunday flea market seen from inside a box of junk: treasures round the edge, above them Bärli and the seller bargain; the sun goes down and the price tag falls step by step. preus: list of prices (default €30, €15, €5) · hores: list of hours · cosa: "lampada" or "gramola"."""
    P_ = v.get("preus", ["€30", "€15", "€5"]); Q = v.get("hores", ["10:00", "14:00", "17:00"]); n = len(P_); st = v.get("ats") or [dur * .85 * k / n for k in range(n)]; k_ = max([k for k in range(n) if lt >= st[k]] or [0]); fl = lt - st[k_] if k_ else 9; u = clamp(lt / dur)
    sk = [((90, 170, 236), (214, 236, 246)), ((110, 180, 230), (255, 236, 190)), ((90, 70, 150), (255, 150, 90))]; e = u * 2; j = min(1, int(e)); a_, b_ = (mix(sk[j][q], sk[j + 1][q], smooth(e - j)) for q in (0, 1)); p.rr(0, 0, W, H, 0, grad(0, 1300, a_, b_), None); sx, sy = 200 + 640 * u, 640 + 330 * (2 * u - 1) ** 2 * (1 if u > .5 else .4); p.ell(sx, sy, 62, None, (255, 246, 196), None); p.glow(sx, sy, 300, (255, 236, 160), .8)
    from .toonparts import tv_tower; tv_tower(p, 905, 1180, .98, False); r = R(4)          # the tower, trees and gazebos behind
    for q in range(9): x = -30 + 140 * q; p.limb([(x, 1300), (x + 8, 1000)], (110, 80, 70), 17, INK, 4); [p.ell(x + a, 960 + b, 78, 66, mix((120, 170, 90), b_, .25), ol((90, 140, 80)), 4) for a, b in ((-50, 10), (50, 0), (0, -60))]
    for x, c in ((-60, (230, 90, 80)), (300, (80, 160, 200)), (800, (250, 190, 70))): p.line([(x + 20, 1080), (x + 20, 1500)], (220, 220, 230), 11); p.line([(x + 320, 1080), (x + 320, 1500)], (220, 220, 230), 11); p.path(poly([(x, 1090), (x + 170, 960), (x + 340, 1090)]), c, INK, 7); [p.path(spline([(x + 42.5 * i, 1088), (x + 42.5 * i + 42, 1088), (x + 42.5 * i + 21, 1128)], True), light(c, .3) if i % 2 else c, INK, 4) for i in range(8)]
    am = mix((190, 170, 150), b_, .4); ky = [(mix((255, 250, 220), (255, 180, 100), u), -7 + 14 * u, -6, .9)]; sd = ((60, 30, 80), 9 - 18 * u, 9, .4)
    S = cara("oma"); S["tall"] = 1.0; sad = k_ == n - 1; fig(p, 890, 2010, 2.1, S, dict(lean=-3, head=6 * math.sin(t * 2.2), an=(34, 150 + 10 * math.sin(t * 3)), af=(-20, -40), ln=(3, 0), lf=(-3, 0)), "front", t, am, .08, ky, sd, face="open" if not sad else "sad", look=-1.4, talk=.6)
    bear(p, 236, 1790, 480, ["shock", "smug", "star"][min(2, k_ + (n < 3))] if fl > .15 else "shock", (212, 40) if k_ else (150, 30), (.7, .1), .6 if k_ == 0 or sad else 0, .3, v.get("roba", "hoodie"), None, None, t, rot=3 * math.sin(t * 2), amb=am, ka=.08, rims=ky, shade=sd, sh=0)
    # the treasure between them
    ox, oy = 640, 1440
    def cosa(z):
        if v.get("cosa", "gramola") == "lampada": z.path(spline([(ox - 60, oy), (ox - 26, oy - 40), (ox - 18, oy - 160), (ox + 18, oy - 160), (ox + 26, oy - 40), (ox + 60, oy)], True), (220, 170, 80), INK, 7); z.path(poly([(ox - 60, oy - 330), (ox + 60, oy - 330), (ox + 130, oy - 150), (ox - 130, oy - 150)]), (250, 130, 90), INK, 8); [z.line([(ox - 50 + 33 * q, oy - 326), (ox - 108 + 72 * q, oy - 154)], (200, 80, 60), 6) for q in range(4)]
        else:          # a gramophone with a big brass horn
            z.rr(ox - 120, oy - 80, ox + 120, oy, 10, (140, 84, 56), INK, 8); z.rr(ox - 96, oy - 56, ox + 96, oy - 22, 5, (176, 112, 72), (100, 60, 44), 4); z.ell(ox, oy - 92, 108, 22, (24, 20, 30), INK, 6); z.ell(ox, oy - 94, 34, 8, (230, 70, 80), None); z.limb([(ox + 90, oy - 96), (ox + 120, oy - 190), (ox + 50, oy - 236)], (214, 164, 70), 22, INK, 6); H_ = spline([(ox + 66, oy - 220), (ox + 10, oy - 300), (ox - 60, oy - 440), (ox - 170, oy - 380), (ox - 190, oy - 270), (ox - 130, oy - 190), (ox + 20, oy - 214)], True); z.path(H_, grad(oy - 440, oy - 190, (255, 220, 130), (200, 130, 50)), INK, 8); z.c.save(); z.c.translate(ox - 128, oy - 314); z.c.rotate(-28); z.ell(0, 0, 74, 128, (150, 90, 40), INK, 8); z.ell(6, 0, 52, 98, (100, 56, 34), None); z.ell(16, 0, 22, 44, (52, 28, 26), None); [z.line([(math.cos(q * .785) * 24, math.sin(q * .785) * 46), (math.cos(q * .785) * 70, math.sin(q * .785) * 122)], (190, 124, 54), 4) for q in range(8)]; z.c.restore()
    lit(p, cosa, (ox - 260, oy - 480, ox + 220, oy + 20), amb=am, ka=.06, rims=ky, shade=sd); [p.text(ox - 220 - 60 * ((t * .5 + q / 3) % 1), oy - 340 - 200 * ((t * .5 + q / 3) % 1), "♪", 1, WHITE) for q in range(0)]
    # price tag on a string: each hour it flips over
    sw = 7 * math.sin(t * 2.6) + 20 * math.sin(fl * 12) * math.exp(-fl * 3) * (k_ > 0); fx_ = abs(math.cos(math.pi * clamp(fl / .28))) if k_ and fl < .28 else 1; show = P_[k_] if not (k_ and fl < .14) else P_[k_ - 1]; c = [(255, 246, 220), (255, 226, 110), (110, 226, 140)][min(2, k_ + (n < 3) * (k_ > 0))]
    p.curve([(-20, 700), (300, 760), (540, 772), (800, 758), (1100, 690)], None, (90, 60, 70), 7); [p.path(poly([(x, y), (x + 54, y), (x + 27, y + 52)]), NEON[q % 5], INK, 4) for q, (x, y) in enumerate(((20, 710), (110, 732), (200, 748), (290, 758), (720, 766), (810, 758), (900, 742), (990, 720)))]
    with p.at(540, 772, 1.0 + .10 * k_, rot=sw, sx=max(.06, fx_) * (1 + .1 * k_), sy=1 + .10 * k_): p.path(poly([(-40, 0), (40, 0), (118, 66), (118, 214), (-118, 214), (-118, 66)]), (0, 0, 0), None, a=.35, blur=10); p.path(poly([(-40, -6), (40, -6), (112, 60), (112, 206), (-112, 206), (-112, 60)]), c, INK, 7); p.ell(0, 28, 13, None, (70, 50, 60), INK, 4); p.text(0, 130, show, 112, INK, max_w=200)
    with p.at(886, 900, 1): p.rr(-124, -54, 124, 54, 22, (34, 30, 50), INK, 7); p.text(0, 0, Q[min(k_, len(Q) - 1)], 74, (255, 226, 120), max_w=210)
    # inside the box: junk round the lens
    bx = [(-40, 1700), (170, 1640), (420, 1690), (640, 1650), (900, 1700), (1120, 1630), (1120, H + 60), (-40, H + 60)]; p.path(poly([(-40, 1610), (W + 40, 1610), (W + 40, H + 60), (-40, H + 60)]), grad(1610, H, (150, 104, 74), (70, 44, 48)), INK, 9); [p.line([(x, 1614), (x + (x - 540) * .3, H + 40)], (110, 74, 58), 7) for x in range(0, W, 110)]; p.rr(-40, 1588, W + 40, 1640, 10, (186, 134, 92), INK, 8)
    with p.at(140, 1800, 1, rot=-16): p.rr(-110, -150, 110, 150, 8, (60, 120, 150), INK, 7); p.text(0, -60, "BERLIN", 50, (250, 236, 200), max_w=180); p.text(0, 0, "1987", 60, (250, 236, 200)); p.rr(-110, -150, -84, 150, 4, (40, 90, 116), INK, 4)
    p.ell(400, 1840, 120, None, (240, 240, 246), INK, 7); p.ell(400, 1840, 84, None, None, (90, 140, 200), 9); p.ell(400, 1840, 50, None, (226, 230, 242), None); [p.ell(400 + 102 * math.cos(q * .52), 1840 + 102 * math.sin(q * .52), 9, None, (90, 140, 200), None) for q in range(12)]
    with p.at(664, 1830, 1, rot=12): p.rr(-120, -80, 120, 90, 16, (50, 46, 62), INK, 7); p.rr(-60, -104, 40, -78, 5, (90, 86, 104), INK, 5); p.ell(10, 6, 62, None, (120, 124, 144), INK, 7); p.ell(10, 6, 42, None, (40, 50, 80), INK, 5); p.ell(-4, -8, 12, None, WHITE, None, a=.8); p.rr(-104, -62, -64, -36, 4, (240, 220, 150), INK, 3)
    with p.at(940, 1830, 1, rot=-10): p.path(spline([(-70, 90), (-84, 0), (-40, -60), (-20, -130), (20, -130), (40, -60), (84, 0), (70, 90)], True), (210, 90, 110), INK, 7); p.path(spline([(-80, 10), (-30, -14), (30, 20), (80, -4), (78, 30), (20, 54), (-40, 20), (-80, 44)], True), (250, 214, 130), None)

# ------------------------------------------------------------------ 25. the locked bike that disappears
def candau(p, lt, dur, v, t, first):
    """Time-lapse from the pavement: a bike locked to a post, days and nights race past and every morning one part is missing, until only the lock is left and Bärli comes back with a helmet. dies: labels (default DAY 1, 3, 7) · at: when Bärli returns · diu: his sign."""
    at = v.get("at", dur * .72); D = v.get("dies", ["DAY 1", "DAY 3", "DAY 7"]); u = clamp(lt / at); n = 6; ph = u * n; day = .5 + .5 * math.cos(ph * 2 * math.pi) if u < 1 else 1.0; k_ = min(n, int(ph + .5)) if u < 1 else n
    a_, b_ = mix((22, 20, 66), (96, 176, 236), day), mix((92, 60, 130), (255, 226, 190), day); p.rr(0, 0, W, H, 0, grad(0, 1350, a_, b_), None)
    if day < .5: r = R(9); [p.ell(r.random() * W, r.random() * 800, 2.4, None, WHITE, None, a=(1 - 2 * day) * r.random()) for _ in range(60)]
    arc = (ph + .5) % 1; x, y = -100 + 1280 * arc, 900 - 420 * math.sin(math.pi * arc); s_ = u < 1 and day > .5 or u >= 1; x, y = (840, 560) if u >= 1 else (x, y); p.glow(x, y, 300, (255, 226, 140) if s_ else (190, 200, 255), .8); p.ell(x, y, 66, None, (255, 240, 180) if s_ else (236, 238, 255), None)
    # houses across the street, windows light up at night
    from . import barris; n_ = barris.tria(2); kiez.carrer(p, day, 1306, .56, 1) if n_ == 'altbau' else barris.lloc(p, n_, day, 1306, t); p.image(kiez.voravia(0.0), 0, 1300); day > .01 and p.image(kiez.voravia(1.0), 0, 1300, a=day)
    if u < 1:          # people as blurred streaks: time is racing
        for q in range(5): w_ = (t * (2.2 + .3 * q) + q * .37) % 1.3 - .15; xx = W * (w_ if q % 2 else 1 - w_); [p.limb([(xx - 26 * i * (1 if q % 2 else -1), 1010), (xx - 26 * i * (1 if q % 2 else -1), 1300)], NEON[q % 5], 60, None, 0, a=.16) if False else p.ell(xx - 30 * i * (1 if q % 2 else -1), 1170, 34, 130, mix(NEON[q % 5], (40, 30, 80), .5 * (1 - day)), None, a=.20 - .03 * i, blur=9) for i in range(5)]
    am = mix((70, 60, 150), (255, 230, 200), day); ky = [(mix((150, 160, 255), (255, 244, 200), day), -6, -7, .9)]
    gx, gy = 540, 1420; W1, W2 = (290, 1290), (770, 1290); st = (118, 220, 180); fr = v.get("color", (240, 80, 90))
    p.ell(540, gy + 4, 420, 26, (20, 14, 40), None, a=.35 if k_ < n else .12, blur=12)
    def wheel(z, x, y): z.ell(x, y, 134, None, None, INK, 30); z.ell(x, y, 134, None, None, (54, 50, 64), 18); z.ell(x, y, 116, None, None, (210, 214, 226), 6); [z.line([(x, y), (x + 114 * math.cos(q * math.pi / 6 + .2), y + 114 * math.sin(q * math.pi / 6 + .2))], (190, 194, 210), 2.6) for q in range(12)]; z.ell(x, y, 16, None, (160, 164, 180), INK, 5)
    def draw(z):
        z.rr(512, 760, 552, gy, 8, grad(512, 552, (188, 194, 210), (110, 114, 136), x=True), INK, 7); z.rr(500, 744, 564, 772, 8, (150, 154, 172), INK, 6)          # the post
        if k_ < 1: wheel(z, *W1)
        if k_ < 4: wheel(z, *W2)
        if k_ < 6:
            T = lambda pts, w=22: z.limb(pts, fr, w, INK, 6); T([(690, 1010), (W2[0], W2[1])], 16); T([(400, 1040), (520, 1290), (690, 1070), (400, 1070)]); T([(690, 990), (694, 1090)], 24); T([(395, 1000), (520, 1290)]); T([W1, (520, 1290)], 14); T([W1, (400, 1070)], 14)
            z.ell(520, 1290, 42, None, None, INK, 14); z.ell(520, 1290, 42, None, None, (176, 180, 196), 7); z.line([(520, 1290), (556, 1352)], INK, 17); z.line([(520, 1290), (556, 1352)], (176, 180, 196), 9); z.rr(530, 1346, 588, 1362, 5, (50, 46, 60), INK, 4)
            if k_ < 2: z.path(spline([(320, 984), (400, 960), (480, 976), (470, 1000), (400, 1010), (330, 1012)], True), (60, 44, 50), INK, 7)          # saddle
            if k_ < 5: z.limb([(690, 990), (690, 950), (770, 930), (800, 968)], (120, 124, 144), 15, INK, 6); z.limb([(778, 940), (804, 974)], (60, 44, 50), 24, INK, 5)
            if k_ < 3: z.path(poly([(704, 1000), (880, 1000), (856, 1112), (724, 1112)]), (206, 160, 100), INK, 7); [z.line([(716 + 28 * q, 1004), (730 + 22 * q, 1108)], (150, 106, 66), 5) for q in range(6)]; [z.line([(712, 1032 + 30 * q), (872, 1032 + 30 * q)], (150, 106, 66), 5) for q in range(3)]; [(z.ell(760 + 40 * q, 980, 24, None, NEON[q], INK, 4), z.ell(760 + 40 * q, 980, 8, None, (255, 230, 120), None)) for q in range(3)]
        ly = 1190 if k_ < 6 else gy - 34 - 30 * abs(math.sin((lt - at) * 9)) * math.exp(-max(0, lt - at) * 3)          # the lock: the only survivor
        z.ell(532, ly, 78, 40, None, INK, 28); z.ell(532, ly, 78, 40, None, (120, 90, 220), 17); z.rr(500, ly + 22, 566, ly + 82, 10, (255, 210, 80), INK, 6); z.ell(533, ly + 46, 8, None, INK, None); z.line([(533, ly + 48), (533, ly + 64)], INK, 6)
    lit(p, draw, (120, 720, 930, 1520), amb=am, ka=.10, rims=ky, shade=((40, 20, 90), 8, 10, .35))
    if 0 < k_ <= 6 and u < 1:          # a puff where the part was
        q = ph + .5 - int(ph + .5); cx, cy = {1: W1, 2: (400, 990), 3: (790, 1050), 4: W2, 5: (740, 950), 6: (520, 1150)}[k_]
        if q < .55: q /= .55; [p.ell(cx + math.cos(i * .9) * (60 + 110 * q), cy + math.sin(i * .9) * (60 + 110 * q), 44 * (1 - q) + 6, None, WHITE, None, a=.85 * (1 - q)) for i in range(7)]; p.star(cx, cy, 80 * (1 - q), (255, 230, 120))
    j = min(len(D) - 1, int(u * len(D))); bp = 1 + .16 * _bump(u * len(D) % 1, 0, .3)
    with p.at(232, 850, bp, rot=-4): p.rr(-150, -56, 150, 56, 16, WHITE, INK, 7); p.rr(-150, -56, 150, -30, 12, (240, 80, 90), INK, 5); p.text(0, 16, D[j], 66, INK, max_w=260)
    if lt >= at - .1:          # Bärli is back, ready to ride
        w_ = _k(lt, at - .1, .5); sh_ = lt > at + .55; bx_ = 1240 - 440 * w_; bear(p, bx_, 1560, 330, "shock" if sh_ else "happy", (215, -35) if not sh_ else (150, 30), (-.8, .1), .6 if sh_ else .2, .4, "hoodie", None, None, t, rot=0, sq=.5 * _bump(lt, at + .5, .35), amb=(255, 230, 200), ka=.06, rims=ky, sh=.35)
        def helm(z):          # a bike helmet with air slots
            z.path(spline([(-160, 24), (-150, -60), (-90, -122), (0, -142), (90, -122), (150, -60), (160, 24), (80, 6), (0, 0), (-80, 6)], True), grad(-142, 24, (170, 120, 255), (110, 70, 210)), INK, 8); [z.path(spline([(x - 15, -10), (x * .7 - 11, -106), (x * .7 + 11, -106), (x + 15, -10)], True), (50, 34, 96), INK, 4) for x in (-88, 0, 88)]
        with p.at(bx_, 1080 + 24 * _bump(lt, at + .5, .35), .98): helm(p)
        if sh_:
            q = ease_back(prog(lt, at + .55, .3))
            with p.at(300, 1120, q, rot=-5): bubble_ = v.get("diu", "AT LEAST THE LOCK WORKS"); wd = bubble_.split(); m = (len(wd) + 1) // 2; p.path(poly([(120, 60), (210, 130), (180, 40)]), WHITE, INK, 7); p.rr(-220, -100, 220, 92, 28, WHITE, INK, 7); p.text(0, -42, " ".join(wd[:m]), 74, INK, max_w=390); p.text(0, 36, " ".join(wd[m:]), 74, (230, 60, 80), max_w=390)

# ------------------------------------------------------------------ 26. sauna: the hourglass
def sauna(p, lt, dur, v, t, first):
    """A wooden sauna seen from the stove: glowing stones in front, Bärli melts on the bench between two calm regulars, the hourglass on the wall runs out, somebody pours water and everything turns to steam at `at`; outside the window it snows. in the end he is outside in the snow. graus: "90 °C" · fora: "-3 °C" · preu: a price on the towel (checked)."""
    at = v.get("at", dur * .55); u = clamp(lt / dur); st = .62 * _k(lt, at + .1, .45) * (1 - .62 * _k(lt, at + .6, .7)); hot = .45 + .55 * u
    p.rr(0, 0, W, H, 0, (150, 92, 56), None)
    vx, vy = 540, 960; bk = (190, 480, 890, 1240)          # back wall, planks
    for sd, P4 in (("l", [(0, 0), (bk[0], bk[1]), (bk[0], bk[3]), (0, H)]), ("r", [(W, 0), (bk[2], bk[1]), (bk[2], bk[3]), (W, H)])):
        p.poly(P4, grad(0, W, *(((120, 70, 46), (190, 122, 72)) if sd == "l" else ((190, 122, 72), (110, 62, 44))), x=True), INK, 6); x0 = 0 if sd == "l" else W; x1 = P4[1][0]; [p.line([(x0, H * q / 13), (x1, bk[1] + (bk[3] - bk[1]) * q / 13)], (96, 54, 38), 5, .7) for q in range(1, 13)]
    p.poly([(0, 0), (W, 0), (bk[2], bk[1]), (bk[0], bk[1])], grad(0, 480, (96, 56, 44), (160, 98, 60)), INK, 6); [p.line([(W * q / 10, 0), (bk[0] + 700 * q / 10, bk[1])], (80, 44, 34), 5, .7) for q in range(1, 10)]
    p.rr(*bk, 0, grad(480, 1240, (214, 146, 88), (180, 110, 66)), INK, 6); [p.line([(bk[0], bk[1] + 76 * q), (bk[2], bk[1] + 76 * q)], (130, 78, 48), 5, .8) for q in range(1, 10)]; r = R(5); [p.ell(200 + r.random() * 680, 500 + r.random() * 720, 9, 6, (130, 76, 48), None, a=.7) for _ in range(16)]
    p.rr(650, 716, 870, 920, 12, grad(716, 920, (30, 36, 96), (110, 120, 190)), INK, 9)          # window: winter
    p.c.save(); p.c.translate(34, -40); p.c.save(); p.c.clipRect(skia.Rect.MakeLTRB(622, 762, 830, 954)); p.ell(790, 800, 22, None, (250, 246, 220), None); p.path(spline([(600, 930), (680, 900), (760, 920), (860, 890), (860, 980), (600, 980)], True), (226, 234, 255), None); [p.path(poly([(x, 924), (x + 24, 846), (x + 48, 924)]), (40, 70, 90), INK, 3) for x in (636, 700)]; [p.ell(622 + (37 * q + 20 * math.sin(t + q)) % 210, 762 + (t * 60 + 41 * q) % 195, 3.4, None, WHITE, None) for q in range(18)]; p.c.restore(); p.line([(726, 760), (726, 956)], INK, 7); p.c.restore()
    with p.at(826, 690, 1): p.rr(-80, -30, 80, 30, 10, (40, 60, 110), INK, 5); p.text(0, 0, v.get("fora", "-3 °C"), 44, (190, 220, 255), max_w=140)
    # the hourglass
    hx, hy = 300, 800
    with p.at(hx, hy, 1.0):
        p.rr(-64, -112, 64, -92, 6, (120, 70, 46), INK, 5); p.rr(-64, 92, 64, 112, 6, (120, 70, 46), INK, 5); G_ = spline([(-50, -90), (-44, -40), (-6, 0), (-44, 40), (-50, 90), (50, 90), (44, 40), (6, 0), (44, -40), (50, -90)], True); p.path(G_, (255, 250, 240), None, a=.55)
        p.c.save(); p.c.clipPath(G_, True); p.rr(-60, -90 + 88 * u, 60, 0, 0, (250, 150, 70), None); p.rr(-60, 90 - 70 * u, 60, 92, 0, (250, 150, 70), None); p.ell(0, 92 - 70 * u, 44, 12, (250, 150, 70), None); p.line([(0, 0), (0, 90)], (250, 150, 70), 5) if u < .97 else None; p.c.restore(); p.path(G_, None, INK, 6); p.line([(-34, -76), (-28, -44)], WHITE, 6, .8)
    am = mix((230, 150, 100), (255, 90, 50), .5 * u); ky = [((255, 170, 80), 0, 10, .9)]; sd = ((70, 20, 50), 0, -12, .35)
    p.poly([(120, 1230), (960, 1230), (1060, 1330), (20, 1330)], grad(1230, 1330, (226, 160, 100), (196, 124, 74)), INK, 7); p.rr(20, 1330, 1060, 1480, 0, grad(1330, 1480, (150, 90, 56), (96, 54, 44)), INK, 7); [p.line([(20, 1366 + 38 * q), (1060, 1366 + 38 * q)], (80, 44, 38), 5, .8) for q in range(3)]
    for q, (x, sk_, fl) in enumerate(((190, 7, 1), (890, 21, -1))):          # two regulars in towels: heads, shoulders, towel
        def reg(z, x=x, q=q, fl=fl):
            c = ((236, 176, 146), (150, 100, 76))[q]; b_ = 5 * math.sin(t * 1.1 + q); hy_ = 1010 + b_; tl = ((90, 190, 200), (250, 130, 150))[q]
            z.path(spline([(x - 116, 1330), (x - 124, 1200), (x - 96, 1112), (x - 30, 1086), (x + 30, 1086), (x + 96, 1112), (x + 124, 1200), (x + 116, 1330)], True), c, INK, 8); z.limb([(x - 100, 1150), (x - 134, 1240), (x - 60, 1300)], c, 40, INK, 7); z.limb([(x + 100, 1150), (x + 134, 1240), (x + 60, 1300)], c, 40, INK, 7)
            z.path(poly([(x - 126, 1262), (x + 126, 1262), (x + 140, 1400), (x - 140, 1400)]), tl, INK, 8); [z.line([(x - 130, 1370 + 12 * i), (x + 130, 1370 + 12 * i)], WHITE, 5) for i in range(2)]
            z.rr(x - 24, 1050 + b_, x + 24, 1110, 12, c, INK, 6); z.ell(x, hy_, 64, 76, c, INK, 8); z.path(spline([(x - 72, hy_ - 16), (x - 56, hy_ - 84), (x, hy_ - 120), (x + 56, hy_ - 84), (x + 72, hy_ - 16), (x, hy_ - 34)], True), (226, 214, 190), INK, 7)          # felt hat
            [z.curve([(x + e * 26 - 13, hy_ + 2), (x + e * 26, hy_ + 11), (x + e * 26 + 13, hy_ + 2)], None, INK, 6) if not (lt > at + .95 and e == fl) else (z.ell(x + e * 26, hy_ + 4, 15, 17, WHITE, INK, 4), z.ell(x + e * 26 + fl * 6, hy_ + 5, 7, None, INK, None)) for e in (-1, 1)]; z.curve([(x - 16, hy_ + 38), (x, hy_ + 46), (x + 16, hy_ + 38)], None, INK, 5); [z.ell(x + e * 40, hy_ + 24, 13, 9, (240, 110, 90), None, a=.7) for e in (-1, 1)]
            if q: z.path(spline([(x - 50, hy_ + 22), (x - 40, hy_ + 84), (x, hy_ + 108), (x + 40, hy_ + 84), (x + 50, hy_ + 22), (x + 20, hy_ + 30), (x - 20, hy_ + 30)], True), (210, 204, 210), INK, 6); z.curve([(x - 14, hy_ + 46), (x, hy_ + 52), (x + 14, hy_ + 46)], None, INK, 5)
        lit(p, reg, (x - 170, 860, x + 170, 1420), amb=am, ka=.12, rims=ky, shade=sd)
    ml = clamp((lt - .2) / max(.1, dur)); aft = lt >= at + .25; out = lt >= at + .62
    if out:          # he has fled: out in the snow, steaming with relief
        p.c.save(); p.c.clipRect(skia.Rect.MakeLTRB(657, 723, 863, 913)); bear(p, 760, 962 - 10 * abs(math.sin(t * 5)), 172, "star", (150, 30), (0, 0), .6, .3, None, "none", None, t, rot=6 * math.sin(t * 5), amb=(150, 170, 255), ka=.10, sh=0); [p.ell(760 + 50 * math.sin(q * 2.2), 850 - 130 * ((t * .8 + q / 6) % 1), 20 + 16 * ((t * .8 + q / 6) % 1), None, WHITE, None, a=.5 * (1 - (t * .8 + q / 6) % 1), blur=6) for q in range(6)]; [p.ell(660 + (37 * q) % 205, 723 + (t * 90 + 41 * q) % 190, 4, None, WHITE, None) for q in range(16)]; p.c.restore()
        z = clamp((lt - at - .62) / .6); [p.limb([(540 + e * 40, 1330), (540 + e * 70, 1392)], (150, 214, 250), 10, None, 0) for e in ()]; [p.path(spline([(x, 1290), (x + 26, 1310), (x + 8, 1326), (x - 26, 1318)], True), (150, 214, 250), INK, 4) for x in (470, 540, 612)]
    else: bear(p, 540, 1392 + 14 * ml, 330, "dizzy" if aft else "worried", (205 - 25 * ml, -25 + 20 * ml), (0, .2), .5 if aft else .1, .3, "lake" if False else None, "none", None, t, rot=3 * math.sin(t * 2.4) * (1 + ml), sq=.25 + .9 * ml + .3 * math.sin(t * 3) * ml, amb=(255, 90, 60), ka=.05 + .24 * ml, rims=ky, shade=sd, sh=0)
    p.path(poly([(436, 1330), (644, 1330), (668, 1440), (412, 1440)]), (250, 246, 240), INK, 8); v.get("preu") and p.text(540, 1386, v["preu"], 74, (230, 60, 60), max_w=200)
    for q in range(0 if out else 7): z = (t * .9 + q * .29) % 1; x = 400 + 47 * q; p.path(spline([(x, 1060 + 260 * z), (x - 11, 1084 + 260 * z), (x, 1098 + 260 * z), (x + 11, 1084 + 260 * z)], True), (150, 214, 250), INK, 3, a=1 - z * .6)          # sweat
    # stove right under the lens
    p.rr(0, 1480, W, H, 0, grad(1480, 1700, (70, 36, 44), (150, 50, 30)), None); p.glow(540, 1760, 800, (255, 110, 40), .9 + .1 * math.sin(t * 6)); r = R(8)
    for j in range(3):
        for i in range(8 - j % 2): x, y = 40 + 146 * i + 73 * (j % 2), 1660 + 104 * j; s_ = 78 + 22 * r.random(); c = mix((96, 84, 100), (255, 120, 50), .12 + .25 * j + .3 * r.random() * (1 + .3 * math.sin(t * 5 + i))); p.path(spline([(x + s_ * math.cos(a) * (.9 + .2 * r.random()), y + s_ * .74 * math.sin(a) * (.9 + .2 * r.random())) for a in [k * math.pi / 3.5 for k in range(7)]], True), grad(y - 70, y + 70, light(mix(c, (110, 100, 116), .4), .15), mix(c, (255, 90, 30), .55)), INK, 7)
    # the ladle
    la = _k(lt, at - .5, .4) * (1 - _k(lt, at + .8, .4))
    if la > 0:
        tl = _k(lt, at - .05, .2)
        with p.at(1130 - 330 * la, 1500, 1, rot=-22 - 34 * tl): p.limb([(40, 0), (460, 40)], (190, 130, 80), 24, INK, 7); p.path(spline([(-110, -30), (-96, 50), (-30, 80), (40, 50), (60, -30)], True), (206, 146, 90), INK, 8); p.ell(-25, -30, 86, 22, (120, 200, 240), INK, 6)
        if tl > 0 and lt < at + .7: [p.ell(690 - 60 * z + 26 * math.sin(q * 2.1), 1530 + 170 * z, 13, 18, (150, 214, 250), INK, 3) for q in range(9) for z in [((lt - at) * 2.4 + q / 9) % 1]]
    if st > 0:
        smoke(p, (-100, 300, W + 100, H), (255, 244, 232), .85 * st, t, v=(10, -160), k=2.2, seed=4)
        [p.ell(540 + 420 * math.sin(q * 2.3), 1700 - (lt - at) * 620 - 90 * (q % 5), 150 + 130 * (lt - at), None, (255, 248, 240), None, a=.28 * st, blur=40) for q in range(12)]
    grade(p, grad(0, H, (255, 190, 120), (255, 90, 40)), .30 * hot)
    with p.at(540, 800, 1 + .05 * _bump(lt, at + .2, .4), rot=3 * math.sin(t * 1.4)) if False else p.at(516, 800, .98 + .14 * _bump(lt, at + .2, .4)): p.rr(-118, -52, 118, 52, 16, (60, 30, 30), INK, 7); p.text(0, 0, v.get("graus", "90 °C"), 82, mix((255, 210, 120), (255, 90, 60), u), max_w=210)

# ------------------------------------------------------------------ 27. inside the letterbox
def bustia(p, lt, dur, v, t, first):
    """From inside the letterbox: dark metal, a slot of daylight with Bärli's eyes; envelopes drop towards us one by one and the important one lands on top at `at`. cartes: small labels of the first ones · carta: [big line, small line] of the last (default the broadcasting fee: check the amount) · to: "bad" (Bärli panics) or "good" (he cheers)."""
    at = v.get("at", dur * .55); big, sm = (v.get("carta", ["€18.36", "EVERY MONTH"]) + [""])[:2]; good = v.get("to", "bad") == "good"; C = v.get("cartes", ["PIZZA", "WERBUNG", "YOGA"]); on = lt >= at + .25; op = _k(lt, .05, .35)
    p.rr(0, 0, W, H, 0, (40, 38, 56), None); B = (170, 560, 910, 1330)          # the front plate far away
    for P4, c0, c1, hz in (([(0, 0), (W, 0), (B[2], B[1]), (B[0], B[1])], (30, 28, 44), (84, 82, 110), 0), ([(0, H), (W, H), (B[2], B[3]), (B[0], B[3])], (60, 56, 80), (120, 114, 140), 0), ([(0, 0), (B[0], B[1]), (B[0], B[3]), (0, H)], (26, 24, 40), (104, 100, 130), 1), ([(W, 0), (B[2], B[1]), (B[2], B[3]), (W, H)], (26, 24, 40), (92, 88, 118), 1)):
        x0, x1 = (0, B[0]) if P4[0][0] == 0 else (W, B[2]); p.poly(P4, grad(x0, x1, c0, c1, x=True) if hz else (grad(0, B[1], c0, c1) if P4[0][1] == 0 else grad(B[3], H, c1, c0)), INK, 7)
    p.rr(*B, 0, grad(B[1], B[3], (112, 108, 140), (74, 70, 98)), INK, 8); [p.ell(x, y, 11, None, (150, 146, 176), INK, 4) for x in (206, 874) for y in (596, 1294)]
    r = R(3); [p.line([(x, y), (x + 20 + 50 * r.random(), y - 8)], (150, 146, 176), 2.5, .35) for _ in range(26) for x, y in [(200 + 620 * r.random(), 600 + 680 * r.random())]]
    S = (236, 770, 844, 1046 if op else 780); hh = 276 * op; S = (236, 1046 - hh, 844, 1046)          # the slot
    if op > .05:
        p.glow(540, 910, 620, (255, 220, 160), .55 * op); p.c.save(); p.c.clipRect(skia.Rect.MakeLTRB(*S)); p.rr(S[0], 700, S[2], 1100, 0, grad(760, 1050, (150, 214, 240), (255, 232, 190)), None); [p.ell(x, 1010, 110, 90, (120, 190, 110), None) for x in (250, 830)]
        nr = 1 if on else 0; dy = 8 * math.sin(t * 2.3); jit = 5 * math.sin(t * 40) * (on and not good) * math.exp(-max(0, lt - at - .25) * 1.2)
        bear(p, 540 + jit, 1590 + dy, 690, ("star" if good else "shock") if on else "normal", (215, -35), (.5 * math.sin(t * 1.4), .7 if not on else .3), 0, .4 if on else 0, v.get("roba", "hoodie"), None, None, t, amb=(255, 226, 190), ka=.06, rims=[((255, 246, 210), 0, -8, .8)], sh=0); p.c.restore()
        p.rr(*S, 6, None, INK, 10); p.poly([(S[0] - 14, S[1] - 6), (S[2] + 14, S[1] - 6), (S[2] + 50, S[1] - 56 * op - 8), (S[0] - 50, S[1] - 56 * op - 8)], grad(S[1] - 60, S[1], (170, 166, 196), (100, 96, 126)), INK, 7)
        beam(p, 540, 960, 90, 1100, 560, 1300, (255, 224, 170), .24 * op, 40)
        [p.ell(230 + (q * 83 + 24 * math.sin(t + q)) % 640, 1080 + (q * 97 + 36 * t) % 560, 2.5 + q % 3, None, (255, 240, 200), None, a=.5) for q in range(22)]
    if on: q = _k(lt, at + .25, .3); [p.ell(x, 1056, 62, 36, (142, 88, 58), INK, 7) for x in (330, 750)] if not good else None          # paws grip the edge
    def env(z, w, h, c, lab, wn=False, ox=0):
        z.rr(-w / 2 + 8, -h / 2 + 14, w / 2 + 8, h / 2 + 14, 8, (0, 0, 0), None, a=.35, blur=10); z.rr(-w / 2, -h / 2, w / 2, h / 2, 8, c, INK, 7); z.path(poly([(-w / 2, -h / 2), (0, h * .10), (w / 2, -h / 2)]), light(c, .2), INK, 5) if not wn else None; lab and z.text(ox, h * .30, lab, 58, dark(c, .55), max_w=w * (.8 if not ox else .42))
    n = len(C)
    for q, lab in enumerate(C):
        a = .35 + (at - .55) * q / max(1, n); u = clamp((lt - a) / .45); fx, fy, fr = ((286, 1610, -12), (806, 1640, 10), (530, 1780, -4))[q % 3]
        if lt >= a: e = u * u; x, y, sc = 540 + (fx - 540) * e, 990 + (fy - 990) * e, .32 + .78 * e; [None for _ in ()]; p.c.save(); p.c.translate(x, y); p.c.rotate(fr * 4 * (1 - e) + fr); p.c.scale(sc, sc * (1 - .4 * math.sin(math.pi * u))); env(p, 460, 280, ((255, 200, 90), (150, 214, 160), (250, 160, 180))[q % 3], lab, ox=(-112, 112, 0)[q % 3]); p.c.restore()
    if lt >= at:          # THE letter
        u = clamp((lt - at) / .5); e = u * u; im = _bump(lt, at + .5, .3); x, y = 540, 980 + 270 * e; sc = .3 + .74 * e + .08 * im; col = (240, 236, 226) if not good else (190, 246, 200)
        p.c.save(); p.c.translate(x, y); p.c.rotate(26 * (1 - e) - 3 + 1.2 * math.sin(t * 2)); p.c.scale(sc, sc); env(p, 800, 340, col, None, True); p.rr(-370, -140, 370, 140, 6, None, (240, 80, 80) if not good else (60, 180, 110), 6)
        p.rr(270, -128, 350, -44, 4, (90, 140, 220), INK, 4); p.star(310, -86, 28, (255, 230, 120)); p.text(-20, -30, big, 170, (226, 50, 60) if not good else (30, 140, 80), max_w=560); p.text(-10, 90, sm, 66, INK, max_w=690); p.c.restore()

# ------------------------------------------------------------------ 28. the fastest checkout in the world
def caixa(p, lt, dur, v, t, first):
    """Supermarket checkout seen along the belt: the cashier's arm is a blur, food flies past the scanner, Bärli's mountain grows until it buries him at `at`; the display counts up to `total`. diu: what the cashier says."""
    at = v.get("at", dur * .62); tot = v.get("total", 23.40); u = clamp(lt / at); n = 13; ph = u * n; k_ = int(ph); done = lt >= at
    p.rr(0, 0, W, H, 0, grad(0, 1100, (226, 240, 246), (255, 240, 214)), None); vx, vy = 470, 760
    for q in range(5): y = 90 + 120 * q; p.poly([(vx - 60 - 560 * (1 - q / 6), y), (vx + 60 + 560 * (1 - q / 6), y), (vx + 60 + 530 * (1 - q / 6), y + 26), (vx - 60 - 530 * (1 - q / 6), y + 26)], WHITE, (180, 200, 214), 4)          # ceiling lights
    for sd in (-1, 1):          # shelves both sides
        for q in range(4):
            z0, z1 = .30 + .24 * q, .30 + .24 * (q + 1); X = lambda z: vx + sd * 620 * z; Y = lambda y, z: vy + (y - vy) * z; p.poly([(X(z0), Y(470, z0)), (X(z1), Y(470, z1)), (X(z1), Y(1200, z1)), (X(z0), Y(1200, z0))], ((200, 220, 226), (184, 208, 218))[q % 2], INK, 5); r = R(q + 7 * (sd > 0))
            for j in range(4):
                y = 560 + 160 * j; p.line([(X(z0), Y(y + 80, z0)), (X(z1), Y(y + 80, z1))], (110, 130, 150), 7)
                for i in range(4): z = z0 + (z1 - z0) * (i + .5) / 4; h = (60 + 50 * r.random()) * z; w = 26 * z; p.rr(X(z) - w, Y(y + 78, z) - h, X(z) + w, Y(y + 78, z), 4, NEON[int(r.random() * 5)] if r.random() < .6 else (250, 200, 120), INK, 3)
    p.rr(0, 1080, W, H, 0, grad(1080, H, (214, 206, 200), (160, 150, 156)), None)
    am = (236, 226, 224); ky = [((255, 250, 226), -5, -8, .8)]; sd_ = ((90, 60, 110), 8, 8, .3)
    S = cara("wg"); S["tall"] = 1.0          # the cashier, bored, at light speed
    fig(p, 300, 1690, 1.75, S, dict(lean=2, head=3 * math.sin(t * 2), an=(50 + 26 * math.sin(t * 27) * (not done), 88 + 30 * math.sin(t * 27 + 1) * (not done)), af=(-14 - 20 * math.sin(t * 27) * (not done), -64), ln=(3, 0), lf=(-3, 0)), "front", t, am, .04, ky, sd_, face="smile" if done else "open" if False else "smug" if False else "smile", look=1.2)
    bur = _k(lt, at, .35); bx = 800; bear(p, bx, 1500 + 60 * bur, 420, "dizzy" if done else ("worried" if u < .35 else "shock"), (150 + 40 * math.sin(t * 17), 30 - 40 * math.sin(t * 17 + 1)) if not done else (150, 30), (-.8, .4), .5, .3, v.get("roba", "hoodie"), None, "bag" if False else None, t, rot=4 * math.sin(t * 13) * (not done), amb=am, ka=.04, rims=ky, shade=sd_, sh=0)
    # the belt, coming towards us
    p.poly([(60, 1330), (1120, 1330), (1240, 1900), (-160, 1900)], grad(1330, 1900, (190, 196, 210), (120, 124, 146)), INK, 8); p.poly([(110, 1346), (1060, 1346), (1150, 1640), (-60, 1640)], grad(1346, 1640, (70, 68, 86), (44, 42, 58)), INK, 6)
    mv = (ph if not done else n) * .8; [p.line([(110 + 950 * f - 0, 1346), (-60 + 1210 * f, 1640)], (96, 94, 116), 5, .8) for f in [((q + mv) % 9) / 9 for q in range(9)]]
    p.poly([(420, 1350), (600, 1350), (616, 1420), (404, 1420)], (30, 30, 44), INK, 6); fl = max(0, 1 - (ph - k_) * 2.4) if not done else 0; p.line([(420, 1386), (602, 1386)], (255, 50, 60), 8, .5 + .5 * fl); fl and p.glow(510, 1386, 190, (255, 60, 70), .8 * fl)
    def item(z, q, s):
        z.c.save(); z.c.scale(s, s); q %= 7
        if q == 0: z.rr(-42, -110, 42, 0, 8, (240, 246, 255), INK, 6); z.path(poly([(-42, -110), (0, -146), (42, -110)]), (90, 150, 230), INK, 6); z.rr(-42, -66, 42, -30, 0, (90, 150, 230), None); z.text(0, -48, "MILCH", 28, WHITE, max_w=74)
        elif q == 1: z.path(spline([(-90, -30), (-70, -64), (0, -74), (70, -64), (90, -30), (70, 0), (-70, 0)], True), (206, 140, 76), INK, 6); [z.line([(x, -62), (x + 18, -40)], (150, 92, 50), 6) for x in (-46, -6, 34)]
        elif q == 2: [z.ell(x, y, 34, None, (232, 60, 60), INK, 5) for x, y in ((-34, -32), (34, -32), (0, -74))]; z.line([(0, -106), (8, -124)], (80, 130, 60), 7)
        elif q == 3: z.rr(-22, -150, 22, -90, 6, (90, 60, 40), INK, 5); z.rr(-38, -100, 38, 0, 14, (120, 76, 46), INK, 6); z.rr(-38, -74, 38, -26, 0, (255, 220, 130), INK, 4)
        elif q == 4: z.path(spline([(-90, -40), (-30, 0), (50, -8), (96, -74), (80, -84), (40, -46), (-20, -40), (-80, -66)], True), (255, 216, 70), INK, 6)
        elif q == 5: z.path(poly([(-96, 0), (96, 0), (70, -76)]), (255, 200, 80), INK, 6); [z.ell(x, y, 10, None, (220, 156, 50), INK, 3) for x, y in ((-20, -14), (40, -30), (60, -56))]
        else: z.rr(-52, -120, 52, 0, 10, (150, 90, 200), INK, 6); z.ell(0, -62, 32, None, (255, 230, 180), INK, 4); z.ell(0, -62, 14, None, (110, 60, 40), None)
        z.c.restore()
    # Bärli and the mountain
    P_ = [(660, 0), (780, 0), (900, 0), (1010, 0), (710, 1), (840, 1), (960, 1), (770, 2), (900, 2), (600, 0), (830, 3), (1040, 1), (690, 2)]
    def pile(z):
        for q in range(min(k_ + (1 if done else 0), n)): x, lv = P_[q]; z.c.save(); z.c.translate(x, 1590 - 84 * lv - 40 * bur * (lv > 0)); z.c.rotate((q * 47) % 31 - 15); item(z, q, 1.15); z.c.restore()
    lit(p, pile, (480, 1060, 1120, 1640), amb=am, ka=.03, rims=ky, shade=sd_)
    if not done:          # flying food with speed lines, and the arm as a fan
        f = ph - k_; x0, y0 = 250, 1370; x1, lv = P_[min(k_, n - 1)]; y1 = 1590 - 84 * lv; x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f - 300 * math.sin(math.pi * f); [p.line([(x - 60 - 60 * q, y + 14 * q - 60), (x - 150 - 60 * q, y + 20 * q - 40)], WHITE, 9, .7) for q in range(3)]; p.c.save(); p.c.translate(x, y); p.c.rotate(360 * f); item(p, k_, 1.2); p.c.restore()
    # till display
    val = tot * (min(1, k_ / n) if not done else 1); bp = _bump(lt, at, .4)
    with p.at(300, 830, 1 + .16 * bp, rot=-3): p.rr(-190, -74, 190, 74, 18, (26, 40, 40), INK, 8); p.text(0, 0, f"€{val:.2f}", 112, (110, 255, 170) if not done else (255, 220, 90), max_w=340)
    if lt >= at + .35:
        with p.at(740, 812, ease_back(prog(lt, at + .35, .3)), rot=2): d_ = v.get("diu", "KARTE ODER BAR?"); p.path(poly([(-190, 40), (-330, 150), (-110, 56)]), WHITE, INK, 7); p.rr(-230, -62, 230, 62, 28, WHITE, INK, 7); p.text(0, 0, d_, 76, INK, max_w=410)

# ------------------------------------------------------------------ 29. the shared-flat interview as a talent show
def casting(p, lt, dur, v, t, first):
    """A WG interview seen from behind the jury: three flatmates at a kitchen table, Bärli under the lamp on a stool with a cactus as a present, score cards go up one by one from `at`, then the stamp. notes: three cards (default 3, 5, 2) · num: his number · veu: "no" or "si" · preu: the rent on the fridge."""
    at = v.get("at", dur * .42); N = v.get("notes", ["3", "5", "2"]); ok = v.get("veu", "no") == "si"; ts = [at + .32 * q for q in range(3)]; en = ts[-1] + .45; fi = lt >= en
    p.rr(0, 0, W, H, 0, grad(0, 1300, (54, 70, 110), (104, 130, 160)), None)
    for q in range(9):          # kitchen tiles
        for j in range(4): p.rr(-10 + 124 * q, 836 + 92 * j, 106 + 124 * q, 920 + 92 * j, 7, mix((170, 200, 206), (130, 160, 180), ((q * 7 + j * 3) % 5) / 5), (80, 104, 132), 3)
    p.rr(-20, 1190, W + 20, H, 0, grad(1190, 1700, (150, 96, 84), (70, 44, 62)), INK, 7); [p.line([(540 + (q - 6) * 110, 1192), (540 + (q - 6) * 390, 1660)], (90, 54, 64), 4, .6) for q in range(13)]
    # fridge with notes, window at night, shelf with pots
    p.rr(740, 660, 990, 1240, 24, grad(740, 990, (244, 226, 200), (196, 170, 160), x=True), INK, 8); p.line([(744, 850), (986, 850)], INK, 6); p.limb([(770, 780), (770, 826)], (150, 150, 170), 12, INK, 4); p.limb([(770, 880), (770, 960)], (150, 150, 170), 12, INK, 4)
    for x, y, c, l, a in ((888, 740, (255, 226, 110), "PUTZPLAN", -5), (900, 990, (250, 160, 180), "MY MILK!", 6)):
        with p.at(x, y, 1, rot=a): p.rr(-74, -52, 74, 52, 4, c, INK, 5); p.text(0, 6, l, 36, INK, max_w=126); p.ell(0, -44, 10, None, (230, 60, 80), INK, 3)
    if v.get("preu"):
        with p.at(880, 1110, 1, rot=-4): p.rr(-86, -50, 86, 50, 6, WHITE, INK, 5); p.text(0, 2, v["preu"], 64, (226, 50, 60), max_w=150)
    p.rr(90, 700, 330, 1000, 12, grad(700, 1000, (26, 24, 76), (110, 80, 150)), INK, 9); p.ell(140, 750, 24, None, (255, 244, 200), None); kiez.vista(p, 95, 705, 325, 995); p.line([(210, 702), (210, 998)], INK, 7); p.line([(92, 850), (328, 850)], INK, 7)
    p.rr(400, 700, 690, 722, 5, (190, 130, 90), INK, 5) if False else None
    # lamp and light cone on the stool
    sw = 2.4 * math.sin(t * 1.5); p.c.save(); p.c.translate(540, -20); p.c.rotate(sw); p.line([(0, 0), (0, 700)], INK, 9); p.path(poly([(-40, 690), (40, 690), (130, 790), (-130, 790)]), grad(690, 790, (255, 130, 90), (210, 70, 80)), INK, 8); p.ell(0, 796, 44, 26, (255, 250, 210), INK, 4); p.c.restore(); lx = 540 - 800 * math.sin(math.radians(sw)) * .0
    p.rr(0, 0, W, H, 0, (20, 10, 50), None, a=.34); beam(p, lx, 790, 90, 640, 150, 560, (255, 236, 180), .55, 16); p.ell(540, 1372, 290, 52, (255, 232, 180), None, a=.55, blur=10); p.glow(540, 800, 240, (255, 236, 180), .8)
    am = (255, 226, 190); ky = [((255, 246, 200), 0, -9, 1.0)]; sd = ((50, 20, 80), 0, 10, .4)
    jy = -40 * abs(math.sin(t * 8)) if fi and ok else 0; tr = 3 * math.sin(t * 34) * (not fi) * (lt > at - .3)
    lit(p, lambda z: (z.limb([(490, 1300), (460, 1400)], (170, 110, 70), 17, INK, 6), z.limb([(590, 1300), (620, 1400)], (170, 110, 70), 17, INK, 6), z.ell(540, 1296, 96, 24, (214, 146, 90), INK, 7)), (420, 1260, 660, 1420), amb=am, ka=.05, rims=ky, shade=sd)
    bear(p, 540 + tr, 1290 + jy, 330, ("star" if ok else "sad") if fi else ("worried" if lt > at - .3 else "happy"), (212, 40 + 12 * math.sin(t * 5)) if not (fi and ok) else (150, 30), (0, .2), .6 if fi and ok else .1, .3, v.get("roba", "hoodie"), None, None, t, sq=.12 * math.sin(t * 5), amb=am, ka=.03, rims=ky, shade=sd, sh=0)
    def cactus(z): z.path(poly([(676, 1130), (756, 1130), (744, 1200), (688, 1200)]), (220, 120, 80), INK, 6); z.limb([(716, 1130), (716, 1050)], (90, 180, 110), 44, INK, 6); z.limb([(716, 1096), (752, 1088), (752, 1066)], (90, 180, 110), 20, INK, 5); z.star(716, 1022, 20, (255, 120, 170)); z.path(poly([(676, 1150), (756, 1150), (754, 1168), (678, 1168)]), (255, 226, 120), INK, 4)
    if not fi or ok: lit(p, cactus, (650, 990, 790, 1210), amb=am, ka=.04, rims=ky, shade=sd)
    with p.at(540 + tr, 1236 + jy, 1, rot=-3): p.rr(-62, -34, 62, 34, 6, WHITE, INK, 5); p.text(0, 2, v.get("num", "No. 47"), 46, INK, max_w=112)
    # the jury from behind
    p.path(poly([(-40, 1650), (W + 40, 1650), (W + 40, H + 20), (-40, H + 20)]), grad(1650, H, (120, 74, 70), (56, 34, 60)), INK, 9); p.line([(-40, 1668), (W + 40, 1668)], (190, 130, 100), 7, .8)
    ja = (46, 34, 96); jk = [((255, 226, 160), 0, -9, 1.0)]
    for q, (x, sk_, hc, tc, hd) in enumerate(((176, (230, 170, 140), (240, 90, 160), (70, 150, 180), 0), (540, (130, 84, 62), (40, 30, 44), (240, 170, 60), 1), (904, (240, 190, 160), (230, 190, 110), (110, 90, 200), 2))):
        b_ = 5 * math.sin(t * 1.7 + 2 * q); up = ease_back(prog(lt, ts[q], .28)) if lt >= ts[q] else 0
        def j_(z, x=x, sk_=sk_, hc=hc, tc=tc, hd=hd, b_=b_, up=up):
            z.path(spline([(x - 156, H + 40), (x - 150, 1720), (x - 96, 1650 + b_), (x, 1628 + b_), (x + 96, 1650 + b_), (x + 150, 1720), (x + 156, H + 40)], True), tc, INK, 9); z.rr(x - 30, 1590 + b_, x + 30, 1660 + b_, 14, sk_, INK, 7); [z.ell(x + e * 84, 1560 + b_, 18, 26, sk_, INK, 6) for e in (-1, 1)]
            if hd == 0: z.ell(x, 1540 + b_, 88, 96, hc, INK, 8); z.ell(x + 8, 1424 + b_, 48, 42, hc, INK, 8); [z.curve([(x - 60 + 30 * i, 1480 + b_), (x - 70 + 34 * i, 1550 + b_), (x - 50 + 26 * i, 1616 + b_)], None, dark(hc, .3), 5) for i in range(5)]
            elif hd == 1: [z.ell(x + 84 * math.cos(k * .62), 1530 + b_ + 80 * math.sin(k * .62), 42, None, hc, INK, 7) for k in range(11)]; z.ell(x, 1532 + b_, 92, 88, hc, None); [z.curve([(x - 54 + 27 * (k % 5) - 9, 1480 + 40 * (k // 5) + b_), (x - 54 + 27 * (k % 5), 1470 + 40 * (k // 5) + b_), (x - 54 + 27 * (k % 5) + 9, 1480 + 40 * (k // 5) + b_)], None, light(hc, .25), 5) for k in range(15)]
            else: z.ell(x, 1536 + b_, 86, 96, hc, INK, 8); z.path(spline([(x - 98, 1540 + b_), (x - 88, 1440 + b_), (x, 1404 + b_), (x + 88, 1440 + b_), (x + 98, 1540 + b_), (x, 1562 + b_)], True), (90, 200, 170), INK, 8); z.rr(x - 100, 1520 + b_, x + 100, 1572 + b_, 18, (70, 170, 146), INK, 7)
            if up > 0: X = x + (112, 26, -92)[q]; Y = 1700 - 330 * up; z.limb([(X, Y + 330), (X, Y + 90)], tc, 50, INK, 8); z.ell(X, Y + 82, 34, None, sk_, INK, 6)
        lit(p, j_, (x - 200, 1330, x + 200, H + 40), amb=ja, ka=.34, rims=jk, shade=((20, 8, 50), 0, 14, .4))
        if up > 0:
            X = x + (112, 26, -92)[q]; Y = 1700 - 330 * up; g = N[q] if q < len(N) else "0"; good = float(g) >= 6 if g.replace(".", "").isdigit() else ok
            with p.at(X, Y, 1 + .1 * _bump(lt, ts[q] + .1, .3), rot=(-6, 4, 7)[q] + 2 * math.sin(t * 3 + q)): p.rr(-80, -96, 80, 88, 14, (255, 250, 236), INK, 8); p.text(0, 0, g, 150, (40, 160, 90) if good else (230, 50, 60), max_w=136); fc = mix(sk_, (80, 56, 120), .22); p.limb([(0, 176), (2, 118)], fc, 42, INK, 6); p.rr(-36, 150, 36, 184, 10, light(tc, .2), INK, 6); p.ell(0, 112, 36, 30, fc, INK, 6); [p.limb([(-27 + 18 * i, 104), (-27 + 18 * i, 66 - 5 * (i in (1, 2)))], fc, 16, INK, 5) for i in range(4)]; p.rr(-24, 92, 26, 116, 10, fc, None)
    if fi:
        q = prog(lt, en, .16); sc = 1 + 1.6 * (1 - q)
        with p.at(540, 1160, sc, rot=-6): c = (40, 170, 90) if ok else (226, 40, 60); p.rr(-290, -74, 290, 74, 16, (255, 250, 240), None, a=.94); p.rr(-290, -74, 290, 74, 16, None, c, 12); p.text(0, 2, v.get("diu", "WELCOME HOME" if ok else "WE'LL CALL YOU"), 104, c, max_w=530)

# ------------------------------------------------------------------ 30. the bum bag that knows the door rules
THINGS = "id cash taps ulleres xiclet aigua clau foto pal ampolla mobil paraigua".split()
def _thing(z, n):
    """Small objects for the bag, about 200 px, centred on (0, 0)."""
    if n == "id": z.rr(-100, -64, 100, 64, 14, (170, 214, 236), INK, 7); z.rr(-82, -40, -22, 40, 6, (250, 236, 210), INK, 4); z.ell(-52, -8, 17, None, (142, 88, 58), INK, 3); z.ell(-64, -24, 6, None, (142, 88, 58), INK, 3); z.ell(-40, -24, 6, None, (142, 88, 58), INK, 3); [z.line([(0, y), (78, y)], (60, 90, 130), 7) for y in (-28, 0, 28)]
    elif n == "cash": [(z.c.save(), z.c.rotate(a), z.rr(-104, -52, 104, 52, 8, c, INK, 7), z.ell(0, 0, 32, None, light(c, .4), INK, 4), z.text(0, 2, "€", 50, INK), z.c.restore()) for a, c in ((-14, (240, 150, 110)), (6, (120, 200, 150)))]
    elif n == "taps": [(z.ell(x, 20, 30, 44, (255, 150, 60), INK, 7), z.rr(x - 20, -70, x + 20, 0, 16, (255, 196, 90), INK, 7)) for x in (-48, 48)]; z.curve([(-48, -70), (0, -130), (48, -70)], None, (90, 200, 220), 9)
    elif n == "ulleres": [z.rr(x - 56, -36, x + 56, 40, 26, grad(-36, 40, (40, 30, 60), (150, 60, 170)), INK, 9) for x in (-64, 64)]; z.line([(-14, -10), (14, -10)], INK, 13); [z.line([(x - 26, -16), (x - 8, 14)], WHITE, 7, .7) for x in (-64, 64)]
    elif n == "xiclet": z.rr(-90, -30, 90, 34, 8, (90, 210, 160), INK, 7); z.rr(-90, -30, -40, 34, 8, WHITE, INK, 5); z.text(24, 4, "GUM", 48, WHITE, out=INK, ow=5)
    elif n == "aigua": z.rr(-34, -120, 34, -92, 6, (80, 140, 230), INK, 6); z.path(spline([(-30, -92), (-54, -50), (-54, 100), (54, 100), (54, -50), (30, -92)], True), (170, 224, 250), INK, 7); z.rr(-54, -20, 54, 44, 0, (80, 140, 230), INK, 4)
    elif n == "clau": z.ell(-50, 0, 44, None, None, INK, 34); z.ell(-50, 0, 44, None, None, (255, 210, 90), 20); z.line([(-6, 0), (100, 0)], INK, 32); z.line([(-6, 0), (98, 0)], (255, 210, 90), 18); [z.line([(x, 0), (x, 34)], INK, 24) or z.line([(x, 4), (x, 28)], (255, 210, 90), 12) for x in (62, 92)]
    elif n == "foto": z.rr(-104, -62, 104, 76, 18, (60, 56, 76), INK, 8); z.rr(-46, -92, 46, -58, 8, (84, 80, 104), INK, 6); z.ell(0, 8, 54, None, (140, 144, 166), INK, 7); z.ell(0, 8, 36, None, (40, 50, 84), INK, 5); z.ell(-12, -4, 11, None, WHITE, None); z.rr(62, -44, 90, -22, 4, (255, 226, 120), INK, 3)
    elif n == "pal": z.line([(-90, 110), (60, -60)], INK, 24); z.line([(-90, 110), (60, -60)], (190, 194, 214), 12); z.line([(-104, 126), (-66, 82)], (240, 80, 120), 30); z.c.save(); z.c.translate(66, -76); z.c.rotate(20); z.rr(-38, -64, 38, 64, 10, (40, 36, 56), INK, 6); z.rr(-29, -50, 29, 48, 3, (120, 210, 250), None); z.c.restore()
    elif n == "ampolla": z.path(spline([(-20, -130), (-20, -60), (-46, -20), (-46, 104), (46, 104), (46, -20), (20, -60), (20, -130)], True), (70, 150, 90), INK, 7); z.rr(-46, 0, 46, 64, 0, (255, 240, 200), INK, 4); z.star(0, 32, 24, (230, 60, 80)); z.rr(-24, -146, 24, -124, 5, (255, 210, 90), INK, 5)
    elif n == "paraigua": z.path(spline([(-110, 10), (-80, -70), (0, -104), (80, -70), (110, 10), (55, -8), (0, 10), (-55, -8)], True), (240, 90, 130), INK, 7); z.limb([(0, 0), (0, 96), (30, 104), (36, 80)], (110, 80, 70), 11, INK, 5)
    else: z.rr(-54, -100, 54, 100, 18, (40, 36, 56), INK, 8); z.rr(-42, -82, 42, 78, 5, grad(-82, 78, (255, 120, 180), (110, 90, 240)), None); z.ell(26, -68, 9, None, (20, 18, 30), WHITE, 3)
def ronyo(p, lt, dur, v, t, first):
    """Close-up of Bärli's giant bum bag, its zip is a hungry mouth: things you may bring fly in and are eaten (tick), forbidden ones are spat back at the camera (cross). coses: list of [object, "si" / "no", label]; objects: id cash taps ulleres xiclet aigua clau foto pal ampolla mobil paraigua · ats: the second each one is said. Check the club's own rules first."""
    C = v.get("coses", [["id", "si", "ID"], ["taps", "si", "EAR PLUGS"], ["foto", "no", "CAMERA"], ["cash", "si", "CASH"]]); n = len(C); st = v.get("ats") or [.1 + (dur - .3) * k / n for k in range(n)]; k_ = max([k for k in range(n) if lt >= st[k]] or [0]); u = lt - st[k_]; it = C[k_]; no = it[1] == "no"; T0 = .42
    p.rr(0, 0, W, H, 0, grad(0, H, (36, 18, 76), (110, 34, 110), (30, 16, 60)), None); hue = NEON[k_ % 5]
    for q in range(4): beam(p, 540 + (q - 1.5) * 60, 420, 90 + (q - 1.5) * 44 + 12 * math.sin(t * 1.4 + q), 1600, 30, 330, NEON[(q + k_) % 5], .34, 22)
    bokeh(p, 7, (0, 300, W, 1500), [(255, 90, 180), (90, 200, 255), (255, 200, 90)], 24, (14, 50), t, .5)
    bt = _beat(t); ch = max(0, 1 - abs(u - T0 - .12) / .16) if u > 0 else 0; am = (90, 60, 150); ky = [((255, 110, 200), -10, -6, .9)]; sd = ((90, 220, 255), 9, 2, .3)
    bear(p, 540, 1900 + 14 * bt, 830, "shock" if no and u > T0 + .1 else ("star" if u > T0 + .1 else "normal"), (215, -35), (.1, .8), .5 if u > T0 else .1, .3, None, "none", None, t, rot=1.6 * math.sin(t * 3.3), amb=am, ka=.16, rims=ky, shade=sd, sh=0)
    cy = 1370 + 10 * bt; op = clamp(u / .22) * (1 - _k(u, T0 + .05, .16)) if not no else max(clamp(u / .22) * (1 - _k(u, T0 + .02, .1)), _bump(u, T0 + .16, .4)); op = max(.06, op); sq = 1 + .07 * ch
    p.limb([(-80, 1230), (240, cy - 40)], (24, 20, 34), 74, INK, 8); p.limb([(1160, 1230), (840, cy - 40)], (24, 20, 34), 74, INK, 8)          # strap
    p.c.save(); p.c.translate(540, cy); p.c.scale(sq, 2 - sq)
    def bag(z):
        z.path(spline([(-380, -110), (-300, -190), (0, -214), (300, -190), (380, -110), (372, 60), (270, 190), (0, 226), (-270, 190), (-372, 60)], True), grad(-214, 226, (124, 74, 240), (66, 34, 150)), INK, 12); z.curve([(-330, 90), (-200, 158), (0, 178), (200, 158), (330, 90)], None, (44, 24, 110), 7)
        h = 128 * op; m = spline([(-290, -56), (-150, -76 - h * .55), (0, -82 - h * .72), (150, -76 - h * .55), (290, -56), (150, -30 + h * .7), (0, -24 + h), (-150, -30 + h * .7)], True); z.path(m, (34, 10, 44), INK, 11)
        if op > .2: z.c.save(); z.c.clipPath(m, True); z.ell(0, 30 + h * .7, 150, 66, (250, 100, 130), INK, 5); z.c.restore()
        for s_ in (-1, 1):          # zip teeth
            for k in range(17): x = -256 + 32 * k; f = 1 - (x / 290) ** 2; y = -56 + (-(26 + h * .72) * f if s_ < 0 else (32 + h) * f); z.rr(x - 9, y - 9 + s_ * -7, x + 9, y + 9 + s_ * -7, 3, (255, 214, 100), INK, 3)
        z.limb([(300, -52), (352, -30 + 12 * math.sin(t * 9))], (255, 214, 100), 24, INK, 6)
        for e in (-1, 1): z.ell(e * 120, -196, 58, None, WHITE, INK, 8); z.ell(e * 120 + 6 * math.sin(t * 2), -196 + (14 if u > T0 else -14), 26, None, INK, None); z.ell(e * 120 - 8, -206, 9, None, WHITE, None); no and u > T0 and z.line([(e * 62, -232), (e * 178, -266)], INK, 17)
        z.star(0, 178, 26, (255, 120, 190))
    lit(p, bag, (-420, -300, 420, 260), amb=(150, 110, 220), ka=.10, rims=ky, shade=sd); p.c.restore()
    side = -1 if k_ % 2 else 1; mx, my = 540, cy - 40
    def thing(x, y, s, r_): p.c.save(); p.c.translate(x, y); p.c.rotate(r_); p.c.scale(s, s); lit(p, lambda z: _thing(z, it[0]), (-160, -170, 160, 150), amb=(200, 170, 240), ka=.05, rims=[((255, 240, 220), -4, -5, .8)]); p.c.restore()
    if 0 <= u < T0: e = u / T0; thing(540 + side * 420 * (1 - e), 880 + (my - 880) * e - 230 * math.sin(math.pi * e) * .8, 1.45 - .75 * e, side * (50 - 90 * e))
    elif no and u >= T0 + .14: e = clamp((u - T0 - .14) / .42); e = 1 - (1 - e) ** 2; thing(540 - side * 60 * e, my + (1010 - my) * e, .7 + 1.35 * e, -side * 300 * (1 - e) + 5 * math.sin(t * 5)); e < 1 and [p.ell(540 + 330 * math.cos(q) * e, my - 260 * e + 160 * math.sin(q * 1.7) * e, 13, 17, (170, 224, 250), INK, 3) for q in range(8)]
    elif not no and T0 <= u < T0 + .5: e = (u - T0) / .5; [p.star(540 + 380 * math.cos(q * .9) * e, my - 60 + 240 * math.sin(q * .9) * e, 30 * (1 - e), (255, 226, 120)) for q in range(8)]
    if u > T0 + .08:          # verdict pill
        q = ease_back(prog(u, T0 + .08, .22)); c = (230, 50, 70) if no else (50, 180, 100); lab = it[2] if len(it) > 2 else it[0].upper()
        with p.at(540, 780, q, rot=-3 if no else 2):
            p.rr(-330, -70, 330, 70, 34, WHITE, INK, 9); p.ell(-262, 0, 50, None, c, INK, 6); (p.line([(-282, -20), (-242, 20)], WHITE, 13), p.line([(-282, 20), (-242, -20)], WHITE, 13)) if no else p.line([(-284, 0), (-268, 20), (-238, -20)], WHITE, 13); p.text(50, 2, lab, 92, c if no else INK, max_w=490)

# ------------------------------------------------------------------ 31. the taxi home
def taxi(p, lt, dur, v, t, first):
    """From the back seat of a taxi at night: wet city lights stream past, the meter climbs, Bärli's eyes in the mirror get bigger, and at `at` the night bus overtakes with its own price. puja: [from, to] in euros · bus: big text on the bus side (checked) · diu: small line under it."""
    at = v.get("at", dur * .60); a_, b_ = v.get("puja", [6.0, 38.0]); u = clamp(lt / max(.1, at)); val = a_ + (b_ - a_) * u ** 1.15; sh = 4 * math.sin(t * 9) + 3 * math.sin(t * 23)
    vx, vy = 540, 900; p.rr(0, 0, W, H, 0, grad(0, 1100, (12, 12, 44), (60, 40, 110), (190, 90, 120)), None); r = R(6)
    p.line([(700, 860), (700, 640)], (90, 84, 130), 9); p.ell(700, 690, 24, None, (120, 112, 160), INK, 3); p.line([(700, 640), (700, 560)], (230, 90, 90), 4); p.glow(700, 560, 40, (255, 80, 80), .5 + .5 * math.sin(t * 4))
    for sd in (-1, 1):          # houses rushing by in perspective
        for k in range(9, -1, -1):
            z = ((k / 10 - t * .55) % 1) ** 2.4 * 2.4 + .05; z2 = z * 1.55; X = lambda q: vx + sd * (90 + 560 * q); y0 = lambda q: vy - 640 * q * (.8 + .35 * ((k * 7) % 5) / 5); c = mix(((90, 60, 120), (70, 56, 130), (110, 60, 100))[k % 3], (40, 30, 80), .3)
            p.poly([(X(z), y0(z)), (X(z2), y0(z2)), (X(z2), vy + 260 * z2), (X(z), vy + 260 * z)], c, INK, 2 + 3 * min(1, z))
            for i in range(3):
                for j in range(4):
                    f0, f1 = (i + .22) / 3, (i + .72) / 3; q0, q1 = z + (z2 - z) * f0, z + (z2 - z) * f1; h = lambda q, g: y0(q) + (vy + 200 * q - y0(q)) * g
                    if (i * 5 + j * 3 + k) % 4: p.poly([(X(q0), h(q0, .10 + .22 * j)), (X(q1), h(q1, .10 + .22 * j)), (X(q1), h(q1, .24 + .22 * j)), (X(q0), h(q0, .24 + .22 * j))], ((255, 206, 110), (255, 150, 170), (150, 210, 255))[(i + j + k) % 3], None)
    p.poly([(vx - 60, vy + 12), (vx + 60, vy + 12), (W + 500, 1500), (-500, 1500)], grad(vy, 1500, (90, 60, 120), (34, 26, 66)), None)
    for k in range(9): z = ((k / 9 + t * .9) % 1) ** 2.2; z2 = z * 1.18 + .01; p.poly([(vx - 7 * z, vy + 12 + 600 * z), (vx + 7 * z, vy + 12 + 600 * z), (vx + 12 * z2, vy + 12 + 600 * z2), (vx - 12 * z2, vy + 12 + 600 * z2)], WHITE, None, a=.8)
    bokeh(p, 11, (0, 500, W, 1050), [(255, 90, 120), (255, 200, 90), (90, 210, 255)], 20, (12, 44), t * 3, .6)
    bz = _k(lt, at, 1.0)          # the night bus overtakes on the left lane
    if lt >= at:
        x0 = -960 + 1010 * bz; y0 = 640 + 5 * math.sin(t * 11)
        def bus(z):
            z.path(poly([(x0, y0 - 150), (x0 + 640, y0 - 60), (x0 + 640, y0 + 420), (x0, y0 + 620)]), grad(y0 - 150, y0 + 620, (255, 214, 60), (232, 160, 40)), INK, 9)
            for j in range(2):
                for i in range(4): xa, xb = x0 + 24 + 154 * i, x0 + 160 + 154 * i; T = lambda x, g: (x, (y0 - 150 + 90 * (x - x0) / 640) + g * (770 - 290 * (x - x0) / 640) / 770); g0 = (40, 330)[j]; z.path(poly([T(xa, g0), T(xb, g0), T(xb, g0 + 130), T(xa, g0 + 130)]), grad(y0 - 100, y0 + 400, (255, 244, 200), (250, 200, 130)), INK, 5); hx, hy = T((xa + xb) / 2, g0 + 104); z.ell(hx, hy - 24, 25, None, ((230, 170, 140), (130, 84, 62), (240, 190, 160))[(i + j) % 3], INK, 4); z.path(spline([(hx - 42, hy + 24), (hx - 26, hy - 2), (hx + 26, hy - 2), (hx + 42, hy + 24)], True), NEON[(i + 2 * j) % 5], INK, 4)
            z.path(poly([(x0, y0 + 178), (x0 + 640, y0 + 146), (x0 + 640, y0 + 178 + 16), (x0, y0 + 210)]), (60, 40, 80), None)
        lit(p, bus, (-1000, 440, 760, 1300), amb=(170, 110, 160), ka=.10, rims=[((255, 230, 180), 0, -6, .8)])
        [p.line([(x0 - 40 - 150 * q, y0 + 40 + 120 * q), (x0 - 240 - 150 * q, y0 + 40 + 130 * q)], WHITE, 7, .6 * (1 - bz)) for q in range(3)]
    # rain on the windscreen: drops with a small highlight, some run down
    for q in range(46): x, y = (q * 137 + 11 * math.sin(t + q)) % 900 + 90, 520 + (q * 89 + t * (30 + 160 * (q % 4 == 0))) % 640; w_ = 4 + q % 5; q % 4 == 0 and p.line([(x, y - 70), (x, y)], (210, 224, 255), 5, .22); p.ell(x, y, w_, w_ * 1.5, (210, 224, 255), None, a=.55); p.ell(x - w_ * .3, y - w_ * .4, w_ * .3, None, WHITE, None, a=.9)
    # the car around us
    dk = (30, 24, 46)
    p.path(poly([(-20, -20), (W + 20, -20), (W + 20, 470), (930, 520), (150, 520), (-20, 470)]), grad(0, 520, (22, 18, 36), (52, 44, 76)), INK, 8); p.path(poly([(-20, 420), (110, 506), (40, 1240), (-20, 1300)]), dk, INK, 8); p.path(poly([(W + 20, 420), (970, 506), (1040, 1240), (W + 20, 1300)]), dk, INK, 8)
    p.path(spline([(-40, 1230), (200, 1160), (540, 1140), (880, 1160), (1120, 1230), (1120, H + 40), (-40, H + 40)], True), grad(1140, H, (72, 60, 100), (24, 18, 40)), INK, 9); p.rr(470, 1470, 1000, 1640, 26, (34, 28, 52), INK, 7); [p.ell(560 + 116 * q, 1555, 44, None, (22, 18, 36), INK, 6) or p.line([(560 + 116 * q, 1555), (560 + 116 * q + 30 * math.cos(q + .4), 1555 - 30 * math.sin(q + .4))], (160, 150, 190), 7) for q in range(4)]
    [p.line([(q, 1140), (q + 210 * math.sin(.55 + .5 * math.sin(t * 2.6)), 1140 - 240 * math.cos(.55 + .5 * math.sin(t * 2.6)))], INK, 9) for q in (240, 560)]          # wipers
    # mirror with Bärli's eyes
    p.c.save(); p.c.translate(0, 92); p.line([(540, 380), (540, 560)], INK, 22); mw = 250; p.rr(540 - mw - 14, 546, 540 + mw + 14, 746, 60, (24, 20, 36), INK, 8); p.c.save(); cl = skia.Path(); cl.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(540 - mw, 560, 540 + mw, 732), 48, 48)); p.c.clipPath(cl, True); p.rr(540 - mw, 560, 540 + mw, 732, 0, grad(560, 732, (90, 70, 140), (60, 44, 100)), None)
    fx_ = "shock" if u > .55 and lt < at + .5 else "star" if lt >= at + .5 else "worried" if u > .25 else "sleepy"; bear(p, 540 + sh, 1262 + 10 * math.sin(t * 2) * (u < .25), 590, fx_, (215, -35), ((.0, .2) if lt < at else (-.9, .1)), 0, .3, "party", None, None, t, amb=(150, 110, 190), ka=.10, sh=0); p.path(poly([(300, 560), (420, 560), (340, 732), (220, 732)]), WHITE, None, a=.12); p.c.restore(); p.rr(540 - mw, 560, 540 + mw, 732, 48, None, INK, 7); p.c.restore()
    # the meter
    bp = _bump(u * 14 % 1, 0, .5) * (u < 1); hot = _k(u, .5, .5)
    with p.at(700, 1290 + sh, 1 + .05 * bp + .10 * _bump(lt, at, .3)): p.rr(-250, -112, 250, 112, 22, (18, 16, 30), INK, 9); p.rr(-228, -90, 228, 90, 12, mix((24, 60, 50), (90, 20, 30), hot), (80, 74, 104), 5); p.text(0, 6, f"€{val:.2f}", 148, mix((120, 255, 180), (255, 110, 90), hot), max_w=420); p.glow(0, 0, 330, mix((90, 255, 170), (255, 80, 70), hot), .30)
    # the driver, from behind, and the headrests
    am = (60, 44, 110); ky = [(mix((120, 255, 190), (255, 110, 90), hot), 8, -4, .8)]; dy = 5 * math.sin(t * 2.2)
    def seat(z, x, w): z.path(spline([(x - w, H + 60), (x - w * .96, 1640), (x - w * .55, 1540), (x + w * .55, 1540), (x + w * .96, 1640), (x + w, H + 60)], True), grad(1540, H, (92, 74, 120), (46, 34, 74)), INK, 10); z.rr(x - w * .52, 1330, x + w * .52, 1530, 50, grad(1330, 1530, (104, 86, 134), (60, 46, 92)), INK, 9); [z.line([(x + e * w * .22, 1526), (x + e * w * .22, 1552)], (170, 170, 190), 15) for e in (-1, 1)]
    def drv(z): z.ell(270, 1290 + dy, 92, 104, (150, 100, 76), INK, 8); [z.ell(270 + e * 92, 1306 + dy, 17, 27, (150, 100, 76), INK, 6) for e in (-1, 1)]; z.path(spline([(174, 1290 + dy), (182, 1190 + dy), (270, 1160 + dy), (358, 1190 + dy), (366, 1290 + dy), (270, 1310 + dy)], True), (70, 74, 100), INK, 8); z.path(spline([(168, 1284 + dy), (270, 1310 + dy), (372, 1284 + dy), (366, 1312 + dy), (270, 1336 + dy), (174, 1312 + dy)], True), (50, 54, 78), INK, 6)
    lit(p, drv, (120, 1120, 420, 1460), amb=am, ka=.26, rims=ky); lit(p, lambda z: seat(z, 270, 230), (0, 1300, 540, H + 80), amb=am, ka=.26, rims=ky)
    if lt >= at + .45:
        q = ease_back(prog(lt, at + .45, .3))
        with p.at(330, 990, q, rot=-5): p.rr(-270, -96, 270, 96, 24, (255, 250, 236), INK, 9); p.text(0, -22 if v.get("diu", "NIGHT BUS") else 0, v.get("bus", "€4"), 128, (40, 160, 90), max_w=490); v.get("diu", "NIGHT BUS") and p.text(0, 58, v.get("diu", "NIGHT BUS"), 54, INK, max_w=480)

# ------------------------------------------------------------------ 32. the recycling bins have opinions
CUB = {"blau": ((60, 120, 210), "PAPIER"), "groc": ((250, 190, 50), "WERTSTOFFE"), "marro": ((138, 92, 58), "BIO"), "gris": ((104, 108, 126), "HAUSMÜLL"), "verd": ((70, 160, 100), "GLAS")}
def _cosa(p, k, s=1.0):
    p.c.save(); p.c.scale(s, s)
    if k == "pizza": p.rr(-92, -70, 92, 70, 10, grad(-70, 70, (226, 180, 124), (190, 140, 90)), INK, 6); p.ell(0, 0, 50, None, (236, 90, 70), INK, 5); [p.ell(x, y, 15, 10, (120, 80, 50), None, a=.5) for x, y in ((-60, 44), (56, -46), (66, 36))]
    elif k == "platan": p.path(spline([(-80, -30), (-30, 34), (40, 34), (86, -34), (60, -44), (20, -6), (-24, -10), (-62, -46)], True), (255, 214, 80), INK, 6); p.path(spline([(-10, 20), (-30, 74), (-6, 66), (14, 30)], True), (255, 232, 140), INK, 5)
    elif k == "ampolla": p.path(spline([(-14, -100), (-14, -60), (-38, -26), (-38, 82), (0, 90), (38, 82), (38, -26), (14, -60), (14, -100)], True), (90, 180, 120), INK, 6); p.rr(-38, 0, 38, 46, 0, WHITE, INK, 4)
    else: p.poly([(-62, -62), (62, -62), (46, 74), (-46, 74)], grad(-62, 74, WHITE, (210, 220, 236)), INK, 6); p.poly([(-57, -30), (57, -30), (50, 34), (-50, 34)], (240, 100, 140), None); p.ell(0, -62, 64, 16, (244, 240, 230), INK, 5); p.ell(0, 2, 20, None, (255, 230, 240), None); p.path(spline([(30, -66), (84, -96), (92, -70), (60, -52)], True), (206, 212, 226), INK, 5)
    p.c.restore()
@functools.lru_cache(1)
def _hof():
    def d(p):          # a Berlin back yard seen from the ground
        r = R(9); p.rr(0, 0, W, H, 0, grad(0, 900, (120, 190, 236), (214, 236, 246)), None); vx, vy = 540, 420; kiez.tv_far(p, 420, 860, 1.15, False)
        for sd in (-1, 1):
            X = lambda u: 540 + sd * (190 + 470 * u); Y = lambda u, h: 640 - 40 * u - h * (500 + 900 * u); c = (226, 186, 140) if sd < 0 else (206, 160, 132)
            p.poly([(X(0), Y(0, 0) + 200), (X(1), 1200), (X(1), -900), (X(0), Y(0, 1))], grad(0, W, light(c, .15), dark(c, .1), x=True) if sd < 0 else grad(0, W, dark(c, .3), dark(c, .05), x=True), INK, 6)
            for i in range(3):
                for j in range(5):
                    a, b = .10 + .30 * i, .27 + .30 * i; h0, h1 = .06 + .19 * j, .18 + .19 * j; p.poly([(X(a), Y(a, h0)), (X(b), Y(b, h0)), (X(b), Y(b, h1)), (X(a), Y(a, h1))], (90, 130, 170) if r.random() < .75 else (255, 224, 150), INK, 4); m = (a + b) / 2; p.line([(X(m), Y(m, h0)), (X(m), Y(m, h1))], (250, 244, 232), 5)
        p.rr(0, 860, W, H, 0, (170, 92, 74), None)
        for j in range(9):
            for i in range(-1, 12): x = i * 104 + 52 * (j % 2); p.rr(x + 3, 868 + 44 * j, x + 99, 906 + 44 * j, 4, light((170, 92, 74), .16 * r.random()) if r.random() < .6 else dark((170, 92, 74), .18 * r.random()), None)
        p.rr(-20, 838, W + 20, 874, 6, (206, 190, 176), INK, 6); decor.tag(p, 160, 1000, 1.2, (90, 220, 220), 3); decor.tag(p, 900, 1010, 1.1, (255, 130, 190), 5)
        p.rr(0, 1500, W, H, 0, grad(1500, H, (130, 124, 134), (84, 80, 96)), None)
    return layer(W, H, d)
def cubells(p, lt, dur, v, t, first):
    """Back yard from the ground: three hungry bins with eyes, their lid is the mouth. Bärli throws something over the wall; the wrong bin chews and spits it back in his face, the right one swallows it at `at`, loves it and burps. cosa: iogurt | pizza | platan | ampolla · cubells: three of blau groc marro gris verd · mal / be: index of the wrong / right one. Check the rule at BSR first."""
    B = v.get("cubells", ["blau", "groc", "marro"]); ml, be = v.get("mal", 0), v.get("be", 1); it = v.get("cosa", "iogurt"); at = v.get("at", dur * .66); a0 = v.get("des", min(.5, dur * .1)); eat0 = a0 + .45; spit = eat0 + max(.35, (at - eat0) * .42); hit = spit + .4; a1 = at - .45; X = (190, 540, 890)
    p.rr(0, 0, W, 160, 0, (120, 190, 236), None); p.c.save(); p.c.translate(0, 130); p.image(_hof(), 0, 0); p.glow(860, 160, 500, (255, 240, 190), .5)          # 130 down: his face stays under the headline
    shy = hit <= lt < a1; e = "dizzy" if hit <= lt < hit + .5 else "think" if shy else "star" if lt > at + .3 else "cheeky" if lt < eat0 else "worried"; k_ = _bump(lt, hit - .02, .35); th = max(_bump(lt, a0 - .2, .5), _bump(lt, a1 - .2, .5))
    p.c.save(); p.c.clipRect(skia.Rect.MakeLTRB(0, 0, W, 842)); bear(p, 540, 1010 - 26 * th + 14 * k_, 330, e, (150 if th > .1 else 205, 60 if lt > at + .3 else -26), (-.5 if ml == 0 and lt < spit else .1, .5), .2, .3, v.get("roba", "hoodie"), None, None, t, rot=-14 * k_ + 2 * math.sin(t * 2), amb=(255, 240, 220), ka=.06, rims=[((255, 250, 220), 9, -6, .8)], sh=0); p.c.restore(); [p.ell(x, 846, 38, 24, (150, 94, 60), INK, 6) for x in (420, 660)] if th < .1 and lt <= at + .3 else None
    def bin_(k):
        c, lab = CUB[B[k]]; x = X[k]; me = k == ml; yes = k == be; ch = eat0 + .1 < lt < spit if me else at + .12 < lt < at + .95 if yes else False
        op = .12 + .05 * math.sin(t * 2 + k * 2)
        if me: op = max(op, _k(lt, a0, .3) * (lt < eat0 + .05), _bump(lt, spit - .06, .5) * 1.0)
        if yes: op = max(op, _k(lt, a1, .3) * (lt < at + .06), .5 * _bump(lt, at + 1.05, .45))
        if ch: op = .10 + .16 * abs(math.sin(lt * 13))
        jx = 9 * math.sin(lt * 26) * ch + (12 * math.sin(lt * 60) if me and spit - .25 < lt < spit else 0); jy = -30 * abs(math.sin((lt - at) * 7)) if yes and lt > at + 1 else 0; sq = (.06 * math.sin(lt * 26) if ch else 0) + (.10 * _bump(lt, at + 1.0, .4) if yes else 0)
        p.ell(x, 1690, 180, 26, (20, 14, 40), None, a=.5, blur=12); p.c.save(); p.c.translate(x + jx, 1690 + jy); p.c.scale(1 + sq, 1 - sq)
        p.poly([(-150, -560), (150, -560), (128, -20), (-128, -20)], grad(-150, 150, light(c, .18), dark(c, .26), x=True), INK, 8); [p.line([(q, -520), (q * .86, -50)], dark(c, .28), 6, .6) for q in (-96, 96)]; [p.ell(q, -18, 34, None, (40, 38, 52), INK, 7) or p.ell(q, -18, 13, None, (150, 150, 164), None) for q in (-104, 104)]
        p.rr(-112, -466, 112, -398, 10, light(c, .75), INK, 5); p.text(0, -432, lab, 46, INK, max_w=200); p.line([(-122, -480), (-112, -120)], WHITE, 12, .35)
        g = 190 * op          # the mouth: dark hole, tongue (a bin bag), then the lid with the eyes on top
        p.rr(-150, -574 - g, 150, -540, 14, (44, 20, 40), INK, 7); g > 50 and p.path(spline([(-80, -552), (-60, -590 - g * .2), (0, -604 - g * .22), (60, -590 - g * .2), (80, -552)], True), (240, 100, 130), INK, 5)
        [p.poly([(q - 20, -574 - g), (q + 20, -574 - g), (q, -574 - g + min(34, g * .5))], WHITE, INK, 4) for q in (-104, -36, 36, 104)] if g > 40 else None
        with p.at(0, -574 - g, 1, rot=(-9 if k != 2 else 9) * op):
            p.rr(-168, -46, 168, 6, 20, grad(-46, 6, light(c, .3), c), INK, 8); p.rr(-60, -62, 60, -42, 8, dark(c, .2), INK, 5)
            for q in (-66, 66):
                sour = me and eat0 + .3 < lt < hit + .5; love = yes and at + .3 < lt; p.ell(q, -96, 48, None, WHITE, INK, 7); lx = clamp((540 - x) / 350, -1, 1) * 14
                if love: p.star(q, -96, 34, (255, 200, 60))
                elif sour: p.line([(q - 26 * (1 if q < 0 else -1), -122), (q + 20 * (1 if q < 0 else -1), -96), (q - 26 * (1 if q < 0 else -1), -70)], INK, 11)
                else: p.ell(q + lx, -108 if lt < at else -92, 22, None, INK, None); p.ell(q + lx - 7, -116 if lt < at else -100, 7, None, WHITE, None)
            if me and sour_(lt, eat0, hit): p.glow(0, -90, 190, (120, 230, 90), .5)
        p.c.restore()
    for k in (0, 2, 1) if be == 1 else (0, 1, 2): bin_(k)
    def fly(a, b, d_, P0, P1, h, sp):
        u = (lt - a) / d_
        if 0 <= u < 1: x, y = P0[0] + (P1[0] - P0[0]) * u, P0[1] + (P1[1] - P0[1]) * u - h * 4 * u * (1 - u); p.c.save(); p.c.translate(x, y); p.c.rotate(sp * u); _cosa(p, it, b); p.c.restore()
    if lt < a0: p.c.save(); p.c.translate(716, 790); p.c.rotate(8 * math.sin(t * 3)); _cosa(p, it, .9); p.c.restore()
    fly(a0, 1.0, .5, (664, 800), (X[ml], 1080), 170, -420); fly(spit, 1.05, .4, (X[ml], 1060), (540, 800), 190, 500)
    if hit <= lt < a1 + .02: u = clamp((lt - hit) / .2); p.c.save(); p.c.translate(540 + 176 * u, 800 - 14 * u); p.c.rotate(-20 * (1 - u)); _cosa(p, it, .95); p.c.restore()
    if 0 < lt - hit < .4: burst(p, 540, 780, 60 + 220 * (lt - hit) * 2.5, (255, 240, 160), lt) if False else [p.line([(540 + math.cos(q * .785) * (90 + 260 * (lt - hit)), 780 + math.sin(q * .785) * (90 + 260 * (lt - hit))), (540 + math.cos(q * .785) * (130 + 420 * (lt - hit)), 780 + math.sin(q * .785) * (130 + 420 * (lt - hit)))], (255, 236, 140), 12) for q in range(8)]
    fly(a1, 1.0, .5, (650, 800), (X[be], 1080), 210, 380)
    if lt > spit and lt < a1 + .3: q = ease_back(clamp((lt - spit) / .25)); p.c.save(); p.c.translate(X[ml], 1128); p.c.rotate(-8); p.c.scale(q, q); p.rr(-150, -56, 150, 56, 20, (240, 70, 80), WHITE, 9); p.text(0, 2, v.get("no", "NEIN!"), 82, WHITE, max_w=260); p.c.restore()
    if lt > at + 1.0: q = ease_back(clamp((lt - at - 1.0) / .3)); p.c.save(); p.c.translate(X[be], 1128); p.c.rotate(6); p.c.scale(q, q); p.rr(-160, -58, 160, 58, 20, (50, 176, 100), WHITE, 9); p.text(0, 2, v.get("si", "DANKE!"), 82, WHITE, max_w=280); p.c.restore(); [p.ell(X[be] + 30 * math.sin(m * 2.1 + t) + 20 * m, 950 - (90 * (lt - at - 1) + 34 * m), 16 + 7 * m, None, (210, 246, 200), (90, 160, 90), 4, .8) for m in range(3)]
    p.c.restore()
def sour_(lt, a, b): return a + .3 < lt < b + .5

# ------------------------------------------------------------------ 33. a Sunday street where every shop sleeps
def diumenge(p, lt, dur, v, t, first):
    """A Sunday street where the shops are asleep: shutters are eyelids, doors snore. The camera walks along with Bärli on tiptoe in his pyjamas; at `at` he rings a bell, the whole street opens one eye and says `diu`. botigues: four signs · dia: the word on the calendar page. For Sundays and public holidays (check which shops may open)."""
    at = v.get("at", dur * .62); N = v.get("botigues", ["SUPERMARKT", "DROGERIE", "BAUMARKT", "MÖBEL"]); wk = lt >= at + .12; w = _k(lt, at + .12, .14); cam = 900 * smooth(clamp(lt / max(.1, at - .15))); sh = 10 * math.exp(-5 * max(0, lt - at - .12)) * math.sin(lt * 70) * wk
    p.rr(0, 0, W, H, 0, grad(0, 1200, (96, 120, 196), (250, 196, 170), (255, 226, 190)), None); p.glow(820 - cam * .1, 640, 520, (255, 236, 190), .8); r = R(5)
    for i in range(16): x = i * 150 - cam * .3 - 60; h = 190 + 150 * r.random(); p.rr(x, 900 - h, x + 156, 1300, 0, (176, 150, 190), None); [p.rr(x + 22 + 42 * a, 924 - h + 52 * b, x + 44 + 42 * a, 954 - h + 52 * b, 2, (206, 184, 212), None) for a in range(3) for b in range(4)]
    x = 250 - cam * .3; p.rr(x + 330, 420, x + 344, 900, 4, (176, 150, 190), None); p.ell(x + 337, 520, 42, None, (188, 160, 200), None)
    C = [(236, 120, 110), (100, 180, 170), (240, 180, 90), (150, 130, 210)]; p.c.save(); p.c.translate(-cam + sh, 0)
    for k, n in enumerate(N[:4]):
        x0 = -40 + 520 * k; c = C[k % 4]; br = 7 * math.sin(t * 1.9 + k * 1.3) * (1 - w); m = x0 + 255; p.c.save(); p.c.translate(m, 1440); p.c.scale(1 - .0012 * br, 1 + .0022 * br + .05 * _bump(lt, at + .12, .3)); p.c.translate(-m, -1440)
        top = 700 + 40 * (k % 2); p.rr(x0, top, x0 + 510, 1440, 6, grad(top, 1440, light(c, .34), c), INK, 8); p.rr(x0 - 12, top - 26, x0 + 522, top + 14, 8, light(c, .55), INK, 7); decor.grain(p, x0 + 10, top + 20, x0 + 500, 1430, dark(c, .2), 16, k)
        p.rr(x0 + 60, top + 44, x0 + 450, top + 128, 16, dark(c, .55), INK, 6); p.text(m, top + 88, n, 60, (255, 240, 210), max_w=350)
        for sd in (-1, 1):          # shop windows are the eyes, roller shutters the eyelids
            a, b = (m - 216, m - 26) if sd < 0 else (m + 26, m + 216); y0, y1 = top + 170, top + 350; p.rr(a, y0, b, y1, 40, (250, 250, 255), INK, 8); see = w * (1 if (sd > 0) == (k % 2 == 0) else .45); ex = (a + b) / 2; bx = clamp(((lt < 99) * (cam + 560) - ex) / 500, -1, 1) * 34
            p.ell(ex + bx, (y0 + y1) / 2 + 26, 46, None, dark(c, .35), INK, 6); p.ell(ex + bx, (y0 + y1) / 2 + 26, 22, None, INK, None); p.ell(ex + bx - 12, (y0 + y1) / 2 + 10, 11, None, WHITE, None)
            ly = y1 - (y1 - y0 - 14) * see; p.c.save(); p.c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(a + 4, y0 + 4, b - 4, y1 - 4), 36, 36), True); p.rr(a, y0 - 10, b, ly, 0, grad(y0, y1, (196, 200, 216), (150, 154, 176)), None); [p.line([(a, ly - 22 * j), (b, ly - 22 * j)], (110, 114, 140), 5) for j in range(10)]; p.rr(a, ly - 10, b, ly + 2, 0, (90, 94, 120), None); p.c.restore(); p.rr(a, y0, b, y1, 40, None, INK, 8)
            ly > y1 - 30 and [p.line([(ex - 60 + 40 * j, y1 + 4), (ex - 66 + 44 * j, y1 + 26)], INK, 7) for j in range(4)]; p.line([(a + 6, y0 - 26 + 20 * w * (-sd)), (b - 6, y0 - 26 + 20 * w * sd)], dark(c, .5), 15)
        my = top + 440; op = (.35 + .35 * math.sin(t * 1.9 + k * 1.3)) if not wk else .15; p.rr(m - 62, my + 20 - 40 * op, m + 62, 1440, 56, grad(my, 1440, (90, 50, 66), (50, 30, 50)), INK, 8); p.rr(m - 38, 1370, m + 38, 1440, 30, (240, 120, 140), INK, 5)
        if not wk:          # the snoring bubble and the z's
            bu = 30 + 26 * (1 + math.sin(t * 1.9 + k * 1.3)); p.ell(m + 92, my - 6, bu, None, (214, 240, 255), INK, 5, .75); p.ell(m + 82, my - 18, bu * .24, None, WHITE, None)
            for j in range(3): u = (t * .35 + j / 3 + k * .2) % 1; p.text(m + 60 + 150 * u + 16 * math.sin(6 * u), top - 30 - 330 * u, "Z", 40 + 60 * u, WHITE)
        p.c.restore()
    p.c.restore()
    p.rr(0, 1440, W, H, 0, grad(1440, H, (196, 186, 200), (120, 110, 146)), None); p.line([(0, 1440), (W, 1440)], INK, 8); [p.line([(q * 130 - cam % 130, 1444), (q * 190 - 300 - (cam % 130) * 1.46, H)], (140, 130, 160), 4) for q in range(-1, 12)]; p.line([(0, 1580), (W, 1580)], (140, 130, 160), 4)
    for q, (n, x) in enumerate((('pumpe', 480), ('paperera', 1010), ('litfass', 1520))): p.ell(x - cam, 1500, 70, 10, (40, 30, 70), None, a=.35, blur=6); kiez.THINGS[n](p, x - cam, 1500, .92, t)
    for q in range(5): xx = (q * 310 + t * 70 - cam) % 1300 - 100; p.c.save(); p.c.translate(xx, 1650 + 22 * math.sin(t * 3 + q)); p.c.rotate(t * 90 + 70 * q); p.path(spline([(-20, 0), (0, -13), (24, 0), (0, 13)], True), (240, 160, 70), INK, 4); p.c.restore()
    go = lt < at - .15; st = abs(math.sin(lt * 7)) if go else 0; bear(p, 560, 1722 - 24 * st - 20 * _bump(lt, at + .12, .3), 350, "shock" if wk else "cheeky" if go else "shy", (130 if at - .2 < lt < at + .12 else 205, -20), (.3, 0 if go else -.6), .25, .4 * wk, v.get("roba", "pyjamas"), None, v.get("prop", "bag"), t, rot=5 * math.sin(lt * 7) if go else 0, sq=-.4 * st if go else .5 * _bump(lt, at + .1, .3), amb=(255, 220, 190), ka=.07, rims=[((255, 244, 214), 8, -8, .8)])
    if wk: q = ease_back(clamp((lt - at - .15) / .28)); p.c.save(); p.c.translate(540, 1122); p.c.rotate(-3); p.c.scale(q, q); p.rr(-330, -80, 330, 80, 40, WHITE, INK, 9); p.poly([(-60, -74), (0, -140), (40, -74)], WHITE, None); p.line([(-60, -80), (0, -140), (40, -80)], INK, 9); p.text(0, 4, v.get("diu", "PSST! IT'S SUNDAY"), 92, (226, 50, 70), max_w=590); p.c.restore()


# ------------------------------------------------------------------ 34. the lost-property office on the morning after
@functools.lru_cache(1)
def _fund():
    def d(p):
        r = R(12); p.rr(0, 0, W, H, 0, grad(0, 1200, (58, 74, 84), (96, 116, 116)), None)
        for j in range(5):          # shelves crammed with lost things, a paper tag on each
            y = 330 + 214 * j; p.rr(-10, y - 190, W + 10, y, 0, grad(y - 190, y, (34, 42, 54), (52, 62, 72)), None); x = 24
            while x < W - 40:
                k = r.randrange(9); w = 74 + r.random() * 50; m = x + w / 2; c = [(214, 96, 92), (92, 150, 200), (232, 180, 84), (120, 172, 120), (180, 120, 190), (220, 220, 214), (120, 100, 140)][r.randrange(7)]; o = INK
                if k == 0: p.rr(x, y - 96, x + w, y - 6, 18, grad(y - 96, y, light(c, .1), dark(c, .2)), o, 4); p.curve([(m - 22, y - 96), (m, y - 134), (m + 22, y - 96)], None, o, 7); p.rr(m - 26, y - 56, m + 26, y - 22, 6, dark(c, .2), o, 3)
                elif k == 1: p.path(spline([(m - 14, y - 150), (m + 14, y - 150), (m + 18, y - 40), (m + 46, y - 20), (m + 46, y - 4), (m - 18, y - 4)], True), c, o, 4)
                elif k == 2: p.ell(m, y - 46, 42, None, (196, 206, 230), o, 4); [p.line([(m - 38, y - 46 + q), (m + 38, y - 46 + q)], (130, 140, 176), 2) for q in (-20, 0, 20)]; [p.line([(m + q, y - 84), (m + q, y - 8)], (130, 140, 176), 2) for q in (-20, 0, 20)]
                elif k == 3: [p.rr(m - 44 + 30 * q, y - 150 + 10 * q, m - 20 + 30 * q, y - 6, 8, light(c, .12 * q), o, 3) for q in range(3)]
                elif k == 4: p.path(spline([(m - 40, y - 60), (m, y - 96), (m + 40, y - 60)], False), None, o, 12); p.path(spline([(m - 40, y - 60), (m, y - 96), (m + 40, y - 60)], False), None, c, 7); [p.rr(q - 14, y - 66, q + 14, y - 14, 10, c, o, 4) for q in (m - 40, m + 40)]
                elif k == 5: p.line([(m - 30, y - 6), (m + 20, y - 160)], o, 13); p.line([(m - 30, y - 6), (m + 20, y - 160)], c, 8); p.path(poly([(m - 26, y - 10), (m + 2, y - 60), (m + 36, y - 150), (m - 2, y - 130)]), c, o, 4)
                elif k == 6: p.path(spline([(m - 50, y - 8), (m - 30, y - 64), (m + 30, y - 64), (m + 50, y - 8)], True), c, o, 4); p.rr(m - 54, y - 22, m + 54, y - 6, 8, light(c, .3), o, 4)
                elif k == 7: p.rr(x + 6, y - 72, x + w - 6, y - 6, 6, (196, 150, 104), o, 4); p.rr(m - 9, y - 72, m + 9, y - 6, 0, (230, 200, 150), None)
                else: p.rr(m - 24, y - 92, m + 24, y - 6, 9, (36, 38, 52), o, 4); p.rr(m - 18, y - 84, m + 18, y - 18, 4, (110, 160, 220), None)
                p.line([(m + 8, y - 40), (m + 16, y - 8)], WHITE, 2); p.rr(m + 2, y - 10, m + 38, y + 14, 4, (255, 240, 200), o, 2.4); x += w + 14
            p.rr(-10, y, W + 10, y + 20, 0, (150, 116, 84), INK, 5)
    return layer(W, H, d)
def perduts(p, lt, dur, v, t, first):
    """Lost-property office the morning after: Bärli, the clerk, lifts one absurd thing after another onto the counter and tags it (`coses`: up to four of bola · sabata · dents · pernil · guitarra · mobil); the last one, at `at`, is a raver still asleep, tag on the foot. diu: his line · num: first tag number. The real office of the BVG is the BVG Fundbüro: check address, hours and fees before saying them."""
    at = v.get("at", dur * .60); K = v.get("coses", ["sabata", "bola", "dents"])[:4]; n = len(K); st = (at - .15) / n; wk = lt >= at + .2; slam = _bump(lt, at + .28, .25); num = v.get("num", 412)
    p.image(_fund(), 0, 6 * slam); p.c.save(); sw = 5 * math.sin(t * 1.6); p.c.translate(540, 0); p.c.rotate(sw * .5); p.line([(0, 0), (0, 700)], INK, 7); p.path(poly([(-90, 780), (90, 780), (44, 700), (-44, 700)]), (40, 120, 104), INK, 7); p.ell(0, 784, 40, 20, (255, 246, 200), None); p.c.restore(); beam(p, 540, 790, 90 - sw * .5, 720, 90, 640, (255, 232, 170), .32, 30); p.glow(540, 860, 620, (255, 226, 160), .38)
    i = min(n - 1, int(lt / st)); u = (lt - i * st) / st; up = ease_back(clamp(u / .28)) if lt < at else 0
    bear(p, 270, 1500 - 16 * up * (lt < at) - 30 * slam, 440, "shock" if at + .2 < lt < at + .9 else "smug" if lt >= at + .9 else ("dizzy", "star", "shock", "yum")[i % 4] if u > .3 else "sleepy" if first else "grumpy", (150, 30) if lt < at and u < .5 else (205, -25), (.3 if wk else .7, .5), .2, .3, v.get("roba", "office"), None, None, t, rot=2 * math.sin(t * 2), amb=(255, 226, 180), ka=.10, rims=[((255, 240, 200), 0, -10, .9)], shade=((30, 40, 60), 0, 30, .35), sh=0)
    p.rr(-20, 1236 + 8 * slam, W + 20, 1310 + 8 * slam, 10, grad(1236, 1310, (222, 170, 112), (176, 122, 76)), INK, 8); p.rr(-20, 1310, W + 20, H, 0, grad(1310, H, (126, 82, 58), (66, 42, 44)), None); [p.rr(30 + 262 * q, 1350, 262 + 262 * q, 1720, 12, None, (92, 58, 46), 7) for q in range(4)]; decor.grain(p, 0, 1244, W, 1304, (140, 92, 58), 20, 4)
    def cosa(k):
        if k == "bola":
            p.ell(0, -120, 118, None, grad_r((-36, -160), 190, WHITE, (110, 124, 190)) if "grad_r" in globals() else (186, 198, 232), INK, 7); p.c.save(); p.c.clipPath(skia.Path().addCircle(0, -120, 114), True)
            for a in range(9):
                for b in range(9): q = (a * 7 + b * 5 + int(t * 6)) % 9; xx = 114 * math.sin((a - 4) * .36); p.rr(xx - 18 * math.cos((a - 4) * .36), -226 + 25 * b, xx + 18 * math.cos((a - 4) * .36), -205 + 25 * b, 2, [(240, 244, 255), (150, 164, 214), (255, 170, 220), (120, 220, 230), (190, 200, 236)][q % 5], None, a=.9)
            p.c.restore(); p.ell(0, -120, 118, None, None, INK, 7)
            for q in range(10): an = t * .7 + q * .628; p.ell(540 * math.cos(an), -260 + 300 * math.sin(an * 1.3 + q), 26, 16, (255, 250, 230), None, a=.35, blur=4)
        elif k == "sabata": p.path(spline([(-130, -18), (-126, -200), (-40, -206), (-30, -120), (60, -84), (140, -60), (146, -18)], True), grad(-200, 0, (255, 110, 180), (200, 50, 130)), INK, 8); p.rr(-140, -44, 152, 0, 16, WHITE, INK, 7); [p.line([(-20 + 28 * q, -118 + 16 * q), (12 + 28 * q, -148 + 16 * q)], WHITE, 9) for q in range(3)]; [p.curve([(-90 + 60 * q, -230), (-76 + 60 * q, -262), (-94 + 60 * q, -290 - 12 * math.sin(t * 5 + q))], None, (150, 210, 90), 9, .8) for q in range(3)]
        elif k == "dents":
            op = 46 * abs(math.sin(lt * 9))
            for sg in (-1, 1): y = -84 + sg * (20 + op / 2) - (op / 2 if sg < 0 else -0) ; p.path(spline([(-110, y), (-96, y + sg * 52), (0, y + sg * 70), (96, y + sg * 52), (110, y), (0, y + sg * 14)], True), (240, 110, 130), INK, 7); [p.rr(-88 + 30 * q, min(y - sg * 24, y + sg * 12), -62 + 30 * q, max(y - sg * 24, y + sg * 12), 7, WHITE, INK, 4) for q in range(6)]
        elif k == "guitarra": p.c.save(); p.c.rotate(-32); p.rr(-16, -420, 16, -160, 4, (120, 76, 52), INK, 6); p.path(spline([(-70, -190), (70, -190), (52, -120), (96, -40), (0, 6), (-96, -40), (-52, -120)], True), (232, 140, 60), INK, 8); p.ell(0, -96, 28, None, (60, 34, 40), INK, 5); [p.line([(q, -400), (q, -40)], (250, 240, 220), 2) for q in (-8, 0, 8)]; p.c.restore()
        elif k == "pernil": p.path(spline([(-150, -70), (-60, -150), (70, -130), (120, -70), (60, -14), (-70, -10)], True), (206, 92, 84), INK, 8); p.rr(104, -84, 190, -56, 10, (250, 240, 226), INK, 6); p.path(spline([(-110, -70), (-40, -112), (30, -96)], False), None, (250, 214, 206), 12)
        else: p.rr(-62, -230, 62, 0, 18, (34, 36, 50), INK, 7); p.rr(-52, -216, 52, -18, 8, (110, 170, 230), None); p.text(0, -150, "MAMA", 46, WHITE); p.text(0, -90, "99", 80, (255, 220, 120))
    def tag(x, y, rot, k, s=1.0): p.c.save(); p.c.translate(x, y); p.c.rotate(rot); p.c.scale(s, s); p.line([(-70, 0), (-120, -26)], WHITE, 5); p.path(poly([(-92, 0), (-62, -40), (92, -40), (92, 40), (-62, 40)]), (255, 238, 190), INK, 6); p.ell(-66, 0, 8, None, INK, None); p.text(16, 2, "#%d" % k, 58, (200, 50, 60)); p.c.restore()
    if lt < at:
        q = up; out = clamp((u - .84) / .16) if i < n - 1 or True else 0; p.c.save(); p.c.translate(690 + 800 * out * out, 1262 + 330 * (1 - min(1, q)) - 26 * max(0, q - 1)); p.c.scale(1.5, 1.5); p.ell(0, 0, 130, 14, (40, 20, 20), None, a=.35, blur=6); cosa(K[i]); u > .42 and tag(150, -60, 9, num + i, ease_back(clamp((u - .42) / .16))); p.c.restore()
    else:          # the last lost object
        e = ease_out(clamp((lt - at) / .28)); L = who(v.get("qui", 23)); y = 1262 - 700 * (1 - e) - 30 * slam; br = 3 * math.sin(t * 2.4)
        p.c.save(); p.c.translate(580, y); p.c.scale(.93, .93); p.ell(60, 6, 420, 20, (40, 20, 20), None, a=.4 * e, blur=8)          # lying on the counter, one arm hanging down in front
        sk, top = L.get("skin", (226, 170, 140)), (150, 220, 90); p.limb([(120, -58), (270, -92 + br), (400, -40)], (44, 42, 66), 74, INK, 7); p.limb([(120, -50), (300, -44), (420, -36)], (54, 52, 80), 74, INK, 7); p.path(spline([(410, -4), (404, -92), (440, -150), (486, -146), (480, -60), (482, -4)], True), (250, 250, 255), INK, 7); p.rr(400, -12, 490, 6, 8, (255, 90, 160), INK, 5)
        p.path(spline([(-160, -8), (-170, -104 - br), (-40, -126 - br * 1.6), (130, -108 - br), (160, -8)], True), grad(-126, 0, light(top, .2), dark(top, .2)), INK, 8); p.star(-20, -66, 34, (255, 80, 160)); p.limb([(-90, -56), (-110, 60), (-84, 178 + 6 * math.sin(t * 2))], sk, 40, INK, 6); [p.rr(-124, 86 + 20 * q, -74, 100 + 20 * q, 5, [(255, 80, 160), (90, 220, 230), (255, 214, 70)][q], INK, 3) for q in range(3)]; p.ell(-82, 190 + 6 * math.sin(t * 2), 27, 32, sk, INK, 6)
        p.ell(-246, -84, 84, 78, sk, INK, 8); p.path(spline([(-326, -100), (-316, -186), (-230, -206), (-166, -160), (-170, -110), (-214, -150), (-280, -136)], True), (110, 70, 220), INK, 7); [p.curve([(-286 + 60 * q, -84), (-268 + 60 * q, -72), (-250 + 60 * q, -84)], None, INK, 7) for q in range(2)]; p.ell(-236, -44, 13 + 5 * math.sin(t * 2.4), None, (110, 40, 60), INK, 5); bu = 26 + 22 * (1 + math.sin(t * 2.4)); p.ell(-300 - bu * .5, -36, bu, None, (214, 240, 255), INK, 4, .75)
        lt < at + .8 and [p.text(-110 + 90 * w_ + 14 * math.sin(3 * w_ + q), -180 - 190 * w_, "Z", 50 + 50 * w_, WHITE) for q in range(2) for w_ in [(t * .4 + q / 2) % 1]]
        lt > at + .55 and tag(300, -190, 6, num + n, 1.1 * ease_back(clamp((lt - at - .55) / .2))); p.c.restore()
        if slam > 0: [p.ell(560 + sg * (380 + 80 * slam), 1270 - 20 * q, 26 * slam * (1 + q * .3), None, (240, 220, 190), None, a=.6, blur=6) for sg in (-1, 1) for q in range(3)]
        if lt > at + .8: q = ease_back(clamp((lt - at - .8) / .25)); p.c.save(); p.c.translate(700, 880); p.c.rotate(3); p.c.scale(q, q); p.rr(-300, -78, 300, 78, 38, WHITE, INK, 9); p.poly([(-250, 60), (-330, 120), (-170, 74)], WHITE, None); p.line([(-262, 70), (-330, 120), (-168, 78)], INK, 9); p.text(0, 4, v.get("diu", "ANYONE'S?"), 100, INK, max_w=530); p.c.restore()


# ------------------------------------------------------------------ 35. the payslip is a cake
def nomina(p, lt, dur, v, t, first):
    """The salary as a cake: Bärli has fork and napkin ready, then hands in suits come from both sides and carry the slices away; the small one that stays is the net pay. brut / net: [big text] shown before and at the end · trossos: [[label, share of the cake 0..1], ...] in order · at: when the net price lands. Numbers are placeholders: take them from a real gross-net calculator and say the tax class."""
    T = v.get("trossos", [["INCOME TAX", .11], ["PENSION", .09], ["HEALTH", .09], ["UNEMPLOYMENT", .04]]); at = v.get("at", dur * .72); n = len(T); a0 = v.get("des", dur * .2); st = (at - .1 - a0) / n; done = lt >= at; cx, cy, rx, ry, hh = 540, 1160, 372, 196, 120; r = R(6)
    p.rr(0, 0, W, H, 0, grad(0, 900, (250, 214, 160), (246, 184, 150)), None)          # an office kitchen in the afternoon
    [p.poly([(x, 0), (x + 200, 0), (x - 260, 900), (x - 460, 900)], (255, 240, 200), None, a=.4) for x in (300, 700, 1200)]
    p.rr(372, 400, 712, 800, 8, WHITE, INK, 8); p.rr(388, 416, 696, 784, 0, grad(416, 640, (140, 200, 236), (232, 240, 236)), None); kiez.vista(p, 388, 360, 696, 624, 1.0); p.line([(542, 404), (542, 796)], WHITE, 12)
    for x0, c in ((70, (90, 150, 170)), (770, (206, 110, 110))):          # folders on a shelf
        p.rr(x0 - 30, 660, x0 + 270, 682, 4, (150, 100, 74), INK, 6); [p.rr(x0 + 48 * q, 500 + 16 * (q % 2), x0 + 44 + 48 * q, 660, 5, mix(c, WHITE, .12 * q), INK, 5) or p.rr(x0 + 10 + 48 * q, 540, x0 + 34 + 48 * q, 584, 3, WHITE, None) for q in range(5)]
    p.rr(0, 930, W, H, 0, grad(930, H, (214, 236, 232), (120, 160, 170)), INK, 8); [p.poly([(x, 934), (x + 60, 934), (x * 1.5 - 210, H), (x * 1.5 - 300, H)], WHITE, None, a=.35) for x in range(-60, 1200, 170)]
    k = min(n, max(0, int((lt - a0) / st) + (lt >= a0))) if lt >= a0 else 0; sad = lt >= a0 + .3; ps = _bump(lt, at + .05, .3)
    bear(p, 540, 1330 - 14 * ps, 470, "sad" if done else ("yum" if not sad else ("shock", "worried")[k % 2]), (205, -25) if sad else (150, 30), ((-.6, .6)[k % 2] if sad and not done else 0, .7), .2, .4 * sad, v.get("roba", "office"), None, None, t, rot=2 * math.sin(t * 2) + (4 * math.sin(lt * 18) if sad and not done else 0), amb=(255, 220, 180), ka=.07, rims=[((255, 244, 210), 8, -8, .8)], sh=0)
    p.path(spline([(440, 930), (540, 1000), (640, 930), (610, 910), (540, 940), (470, 910)], True), WHITE, INK, 6) if not done else None
    p.rr(0, 1010, W, 1012, 0, None, None); p.ell(cx, cy + hh + 34, rx + 120, ry + 60, (60, 90, 104), None, a=.4, blur=16); p.rr(0, 1000, 0, 1000, 0, None, None)
    p.ell(cx, cy + hh + 16, rx + 74, ry + 42, dark((236, 236, 246), .12), INK, 7); p.ell(cx, cy + hh, rx + 74, ry + 42, (246, 246, 252), INK, 7); p.ell(cx, cy + hh, rx + 30, ry + 16, (228, 230, 242), None)
    P = lambda a, q=1.0: (rx * q * math.cos(math.radians(a)), ry * q * math.sin(math.radians(a)))
    tot = sum(x[1] for x in T); net = 1 - tot; ang = 90 - 360 * net / 2; spans = [(ang, 90 + 360 * net / 2)]; b = 90 + 360 * net / 2
    for q in T: spans.append((b, b + 360 * q[1])); b += 360 * q[1]
    def wedge(a, b_, dx=0, dy=0, sc=1.0):          # one slice: sponge, cream line, glaze
        N = max(3, int((b_ - a) / 5)); arc = [P(a + (b_ - a) * i / N) for i in range(N + 1)]; full = b_ - a > 359; pts = arc if full else [(0, 0)] + arc; p.c.save(); p.c.translate(cx + dx, cy + dy); p.c.scale(sc, sc)
        d = poly(pts); p.c.save(); p.c.translate(0, hh); p.path(d, INK, INK, 13); p.c.restore()
        for y in range(hh, -1, -4): p.c.save(); p.c.translate(0, y); p.path(d, INK, INK, 12) if y == 0 or y % 40 == 0 else None; p.path(d, (252, 238, 214) if 52 <= y <= 70 else (232, 168, 100) if y > 24 else (240, 110, 150), None); p.c.restore()
        p.path(d, (255, 142, 178), INK, 6); mid = math.radians((a + b_) / 2)
        for i in range(int((b_ - a) / 24) + 1):
            g = a + 12 + 24 * i
            if g > b_ - 6: break
            x, y = P(g, .84); p.ell(x, y - 6, 27, 20, WHITE, INK, 4); p.ell(x - 4, y - 24, 14, 13, (232, 50, 70), INK, 4)
        for i in range(int((b_ - a) / 7)): x, y = P(a + 4 + (b_ - a - 8) * r.random(), .2 + .5 * r.random()); p.rr(x - 7, y - 3, x + 7, y + 3, 3, [(255, 240, 120), (120, 220, 230), WHITE][i % 3], None)
        p.c.restore()
    if lt < a0: wedge(-270, 90)
    else:
        order = sorted(range(len(spans)), key=lambda i: math.sin(math.radians(sum(spans[i]) / 2)))
        for i in order:
            a, b_ = spans[i]
            if i == 0: wedge(a, b_, 0, 0, 1 + .05 * ps); continue
            u = (lt - a0 - (i - 1) * st) / (st * 1.25)
            if u <= .32: wedge(a, b_)
        for i in range(1, len(spans)):          # the hands, above everything
            a, b_ = spans[i]; u = (lt - a0 - (i - 1) * st) / (st * 1.25)
            if not 0 < u < 1: continue
            m = math.radians((a + b_) / 2); mx, my = rx * .62 * math.cos(m), ry * .62 * math.sin(m); sd = -1 if (i % 2) else 1; inn = smooth(u / .32) if u < .32 else 1 - ease_out((u - .32) / .68) if False else 1 - smooth((u - .32) / .68)
            hx = cx + mx + sd * 860 * (1 - inn); hy = cy + my - 90 * (1 - inn) - 40; c = ((46, 58, 92), (90, 96, 112), (120, 60, 76), (50, 100, 96))[i % 4]
            if u > .32: wedge(a, b_, hx - cx - mx, hy - cy - my + 10)
            p.limb([(hx + sd * 760, hy + 60), (hx + sd * 190, hy + 6)], c, 150, INK, 8); p.limb([(hx + sd * 210, hy + 8), (hx + sd * 160, hy + 4)], WHITE, 126, INK, 7); p.ell(hx + sd * 84, hy, 78, 58, [(236, 188, 156), (150, 100, 74), (214, 160, 126), (250, 210, 180)][i % 4], INK, 7); [p.limb([(hx + sd * 60, hy - 34 + 24 * q), (hx - sd * (6 + 8 * (q % 2)), hy - 38 + 25 * q)], [(236, 188, 156), (150, 100, 74), (214, 160, 126), (250, 210, 180)][i % 4], 25, INK, 5) for q in range(4)]
            g = ease_back(clamp((u - .12) / .2)); lx = clamp(hx + sd * 330, 205, 875) if abs(hx - 540) < 700 else hx + sd * 330; p.c.save(); p.c.translate(lx, hy - 128); p.c.rotate(sd * 3); p.c.scale(.88 * g, .88 * g); p.rr(-215, -52, 215, 52, 18, (255, 250, 236), INK, 7); p.text(0, 2, T[i - 1][0], 72, (200, 46, 60), max_w=380); p.c.restore()
    def flag(txt, sub, col, q, y): p.c.save(); p.c.translate(540, y); p.c.scale(q, q); p.c.rotate(-2); p.line([(0, 60), (0, 190)], (250, 240, 220), 12); p.rr(-240, -82, 240, 82, 22, col, WHITE, 9); p.text(0, -22, txt, 98, WHITE, max_w=420); p.text(0, 52, sub, 46, WHITE); p.c.restore()
    if lt < a0 + .15: flag(v.get("brut", "€3,000"), "BRUTTO", (40, 150, 110), 1 - _k(lt, a0, .15), 1030)
    if done: flag(v.get("net", "€2,010"), "NETTO", (226, 60, 74), ease_back(clamp((lt - at) / .28)), 1080)

# ------------------------------------------------------------------ 36. Berlin winter: the sun comes out for a moment
def sol(p, lt, dur, v, t, first):
    """Tempelhof-like field in the grey: people in coats, seen from behind. The big cloud (it has a face) lifts itself at `at`, the sun appears, coats fly, arms go up, Bärli in sunglasses; `tanca` seconds later the cloud sits down again. diu: the sign while it shines (e.g. hours of sun in a month: check at DWD). tanca: seconds of sun (default 1.5; false = it stays)."""
    at = v.get("at", dur * .38); tc = v.get("tanca", max(1.4, dur * .34)); s1 = 1 - math.exp(-9 * max(0, lt - at)); g = s1 if tc is False or lt < at + tc else s1 * (1 - _k(lt, at + tc, .3)); hy = 1130; M = lambda a, b: mix(a, b, g)
    p.rr(0, 0, W, H, 0, grad(0, hy, M((92, 98, 116), (60, 150, 226)), M((156, 160, 172), (250, 224, 170))), None)
    sx, sy = 560, 790; g > .02 and [p.glow(sx, sy, 1000, (255, 226, 130), .8 * g), [p.poly([(sx, sy), (sx + 1500 * math.cos(q * .3927 + t * .12), sy + 1500 * math.sin(q * .3927 + t * .12)), (sx + 1500 * math.cos(q * .3927 + .16 + t * .12), sy + 1500 * math.sin(q * .3927 + .16 + t * .12))], (255, 244, 190), None, a=.26 * g) for q in range(16)], p.ell(sx, sy, 150 * (1 + .04 * math.sin(t * 5)), None, (255, 222, 90), (240, 160, 50), 8), [p.ell(sx + q * 48, sy - 14, 14, 20, (120, 70, 30), None) for q in (-1, 1)], p.curve([(sx - 50, sy + 32), (sx, sy + 66), (sx + 50, sy + 32)], None, (120, 70, 30), 10), [p.ell(sx + q * 88, sy + 26, 20, 13, (255, 150, 110), None, a=.8) for q in (-1, 1)]]
    r = R(8); c0 = M((112, 116, 134), (150, 150, 190))
    from .viatoons import _terminal
    kiez.tv_far(p, 900, hy, .62, False); _terminal(p, hy, .45 + .55 * g); p.rr(0, 0, W, hy, 0, (120, 126, 146), None, a=.30 * (1 - g))          # the old airport of Tempelhof on the horizon
    p.rr(0, hy, W, H, 0, grad(hy, H, M((120, 128, 118), (150, 196, 96)), M((74, 82, 84), (70, 140, 84))), None); p.poly([(500, hy), (600, hy), (1240, H), (-60, H)], grad(hy, H, M((140, 142, 150), (226, 212, 186)), M((98, 100, 114), (170, 156, 150))), None); [p.poly([(547 - 1.6 * q, hy + q * q * 9), (553 + 1.6 * q, hy + q * q * 9), (556 + 2 * q, hy + q * q * 9 + 20 + 9 * q), (544 - 2 * q, hy + q * q * 9 + 20 + 9 * q)], WHITE, None, a=.7) for q in range(1, 9)]
    # the cloud, a heavy animal that sits on the sun
    lift = g; X, Y = 560 + 120 * lift + 8 * math.sin(t * 1.2), 800 - 585 * lift + 6 * math.sin(t * 1.7); pk = .06 * math.sin(t * 1.7); col = M((186, 190, 204), (250, 250, 255)); p.c.save(); p.c.translate(X, Y); p.c.scale(1.12 + pk * .4 + .10 * _bump(lt, at + (tc or 99) + .25, .3), 1 - pk * .5 - .14 * _bump(lt, at - .18, .3)); p.c.rotate(-7 * lift)
    puffs = ((-330, 30, 130), (-190, -60, 160), (0, -96, 190), (190, -56, 160), (330, 34, 126), (-110, 60, 150), (120, 66, 156)); [p.ell(x, y, q, q * .84, None, INK, 16) for x, y, q in puffs]; [p.ell(x, y, q, q * .84, dark(col, .1), None) for x, y, q in puffs]; [p.ell(x - 10, y - 18, q * .88, q * .70, col, None) for x, y, q in puffs]
    ea = lt > at - .25 and g > .3
    for q in (-90, 90): p.ell(q, -20, 32, 38, WHITE, INK, 6) if ea else p.curve([(q - 34, -14), (q, 4), (q + 34, -14)], None, INK, 9); ea and p.ell(q + 6, -4, 15, None, INK, None)
    p.ell(0, 48, 22, 16 + 10 * ea, (110, 60, 80), INK, 6) if ea else p.curve([(-30, 52), (0, 40), (30, 52)], None, INK, 9); not ea and lt < at and [p.text(150 + 80 * w_, -120 - 150 * w_, "Z", 54 + 50 * w_, WHITE) for q in range(2) for w_ in [(t * .4 + q / 2) % 1]]; p.c.restore()
    if g < .5: [p.line([(x, y), (x - 6, y + 34)], (206, 214, 230), 3.4, .5) for q in range(60) for x, y in [((q * 137) % W, (q * 211 + t * 1100) % 1500)]]
    # people from behind
    for i, (x, y, s, sd) in enumerate(((150, 1330, 1.0, 11), (330, 1290, .86, 7), (770, 1290, .88, 19), (940, 1335, 1.02, 4))):
        w = clamp((g - .25 - .1 * (i % 3)) * 4); L = who(sd, cut="coat" if w < .5 else "tee", bottom="slim", legs=(56, 60, 84)); L["top"] = [(84, 90, 108), (96, 88, 100), (76, 92, 100), (100, 100, 112)][i] if w < .5 else [(255, 90, 140), (90, 210, 220), (255, 180, 60), (150, 110, 240)][i]
        fig(p, x, y, s, L, "tired" if w < .5 else ("hands_up", "twirl", "jump", "hands_up")[i], "back", t, M((130, 136, 156), (255, 224, 160)), .3 - .15 * g, [((255, 236, 160), 0, -10, .95 * g)] if g > .3 else (), k=i)
        ln = 170 * g; ln > 8 and p.ell(x, y + 40, 40 * s, 14 + ln * .3, (20, 40, 50), None, a=.25 * g, blur=8)
        u = (lt - at - .1 - .05 * i) / 1.1
        if 0 < u < 1: p.c.save(); p.c.translate(x + (i - 1.5) * 150 * u, y - 330 * s - 520 * math.sin(math.pi * u * .8)); p.c.rotate(420 * u * (1 if i % 2 else -1)); p.path(spline([(-54, -70), (0, -56), (54, -70), (96, 30), (66, 44), (54, 90), (-54, 90), (-66, 44), (-96, 30)], True), [(84, 90, 108), (96, 88, 100), (76, 92, 100), (100, 100, 112)][i], INK, 6); p.line([(0, -56), (0, 88)], INK, 4); p.c.restore()
    hot = g > .4; bear(p, 545, 1700 - 26 * abs(math.sin(t * 6)) * hot, 400, "cool" if hot else "grumpy" if lt < at else "sad", (150, 30) if hot else (225, -45), (0, -.3), .2, .2, "lake" if hot else "puffer", None, None, t, rot=6 * math.sin(t * 6) * hot, amb=M((140, 146, 170), (255, 226, 160)), ka=.28 - .2 * g, rims=[((255, 236, 160), 0, -10, .9 * g)] if hot else ())
    if hot: q = ease_back(clamp((lt - at - .15) / .3)) * clamp((g - .4) * 4); p.c.save(); p.c.translate(540, 1046); p.c.rotate(-3); p.c.scale(q, q); p.rr(-300, -76, 300, 76, 30, (255, 96, 70), WHITE, 9); p.text(0, 4, v.get("diu", "SUN! RUN!"), 106, WHITE, max_w=540); p.c.restore()

# ------------------------------------------------------------------ 37. the classroom with no windows left
def _blocs(p, t):
    """Outside the hole: prefab blocks, a Berlin street lamp and the Fernsehturm far away, under the last rockets."""
    p.rr(0, 500, W, 1300, 0, grad(560, 1260, (24, 20, 70), (74, 52, 124), (190, 104, 130)), None); r = R(8)
    for k in range(34): p.ell(r.random() * W, 560 + r.random() * 330, 1.4 + 2 * r.random(), None, WHITE, None, a=.6)
    tv_tower(p, 760, 1236, .62)
    for x0, w, h, c in ((60, 250, 300, (58, 54, 104)), (330, 170, 210, (70, 60, 112)), (560, 150, 170, (62, 54, 106)), (830, 220, 260, (54, 48, 98))):
        p.rr(x0, 1250 - h, x0 + w, 1300, 0, grad(1250 - h, 1300, light(c, .08), dark(c, .2)), INK, 5)
        for j in range(int(h / 42)):
            p.line([(x0, 1250 - h + 42 * j), (x0 + w, 1250 - h + 42 * j)], dark(c, .35), 3)
            for i in range(int(w / 42)): on = r.random() < .42; p.rr(x0 + 12 + 41 * i, 1260 - h + 42 * j, x0 + 36 + 41 * i, 1282 - h + 42 * j, 2, (255, 210, 120) if on else (36, 32, 74), None)
def aula(p, lt, dur, v, t, first):
    """A classroom from a pupil's seat just after fireworks blew out its window front (news of 1 January 2027; nobody in the picture is hurt). A flash, the frame flies out into the night, smoke, papers in the draught; Bärli, the detective, comes up from behind a desk with a torch at `at`. des: second of the bang."""
    d0 = v.get("des", 0) + .05; at = v.get("at", d0 + .9); u = max(0, lt - d0); sh = 26 * math.exp(-4.5 * u) * (u > 0); fl = math.exp(-6 * u); X0, Y0, X1, Y1 = 96, 760, 984, 1236
    p.c.save(); p.c.translate(540 + sh * math.sin(t * 61), 960 + sh * math.cos(t * 53)); p.c.rotate(-2.2 + .5 * math.sin(t * .8)); p.c.scale(1.06, 1.06); p.c.translate(-540, -960)
    _blocs(p, t); fireworks(p, t + .7, 3, 640, 860, 130)
    hole = [(X0, Y0 + 30), (X0 + 60, Y0 - 16), (X0 + 190, Y0 + 14), (X0 + 330, Y0 - 26), (X0 + 480, Y0 + 8), (X0 + 640, Y0 - 20), (X0 + 800, Y0 + 12), (X1 + 10, Y0 - 8), (X1 - 18, Y0 + 130), (X1 + 16, Y0 + 260), (X1 - 10, Y0 + 400), (X1 + 8, Y1 + 4), (X0 + 700, Y1 - 14), (X0 + 520, Y1 + 12), (X0 + 350, Y1 - 10), (X0 + 170, Y1 + 10), (X0 - 8, Y1 - 6), (X0 + 18, Y0 + 340), (X0 - 14, Y0 + 180)]
    # the frame, torn out in one piece, falls away from us
    q = clamp(u / 1.0)
    if q < 1:
        p.c.save(); p.c.clipPath(poly(hole), True); p.c.translate(540 + 120 * q, 1000 - 190 * math.sin(math.pi * q * .8) + 260 * q * q); p.c.rotate(64 * q); z = 1 - .84 * ease_out(q); p.c.scale(z, z)
        p.rr(-444, -238, 444, 238, 4, None, (236, 232, 222), 30); [p.line([(x, -238), (x, 238)], (236, 232, 222), 24) for x in (-148, 148)]; p.line([(-444, -60), (444, -60)], (236, 232, 222), 16); p.rr(-444, -238, 444, 238, 4, None, INK, 4); p.c.restore()
    # the wall around the hole
    wl = skia.Path(); wl.addRect(skia.Rect.MakeLTRB(-80, -80, W + 80, 1400)); wl.addPath(poly(hole)); wl.setFillType(skia.PathFillType.kEvenOdd); p.path(wl, grad(200, 1400, (34, 50, 78), (66, 98, 122), (52, 74, 100)), None)
    p.path(poly(hole), None, (150, 78, 66), 34); r = R(3)
    for k in range(len(hole)):
        (a, b), (c, d) = hole[k], hole[(k + 1) % len(hole)]; n = max(1, int(math.hypot(c - a, d - b) / 40))
        for j in range(n): m = (j + .5) / n; x, y = a + (c - a) * m, b + (d - b) * m; p.c.save(); p.c.translate(x + 8 * r.random() - 4, y); p.c.rotate(math.degrees(math.atan2(d - b, c - a)) + 16 * r.random() - 8); p.rr(-18, -13, 18, 13, 3, [(196, 98, 78), (172, 82, 70), (214, 122, 92)][k % 3], dark((150, 70, 60), .5), 3.4); p.c.restore()
    for s_, x, y in ((1, X0, Y0), (-1, X1, Y0), (1, X0, Y1), (-1, X1, Y1)): [p.curve([(x, y), (x - s_ * (22 + 10 * k), y + (k - 1) * 60), (x - s_ * 74, y + (k - 1) * 118)], None, (24, 34, 58), 5) for k in range(3)]
    p.glow(540, 1000, 760, (255, 150, 110), .30 + .10 * math.sin(t * 5)); p.ell(540, 700, 460, 84, (14, 10, 22), None, a=.45, blur=44)
    # children's drawings on the wall, shaking in the draught
    for k, (x, y, c) in enumerate(((60, 640, (255, 214, 110)), (1010, 620, (150, 220, 200)))):
        with p.at(x, y, 1, rot=(-8, 7)[k] + 7 * math.sin(t * 9 + k)): p.rr(-78, -60, 78, 78, 3, (252, 248, 236), INK, 4); p.ell(0, 14, 34, None, (150, 100, 70) if k == 0 else c, INK, 4); [p.ell(e * 26, -16, 12, None, (150, 100, 70) if k == 0 else c, INK, 4) for e in (-1, 1)]; p.curve([(-14, 22), (0, 34), (14, 22)], None, INK, 4)
    p.rr(140, 1262, 940, 1338, 8, (212, 216, 222), INK, 6); [p.line([(160 + 32 * k, 1270), (160 + 32 * k, 1330)], (150, 156, 170), 6) for k in range(25)]          # the radiator stayed
    p.rr(-80, 1380, W + 80, H + 80, 0, grad(1380, H, (128, 92, 84), (52, 36, 58)), INK, 7); [p.line([(540 + (k - 7) * 110, 1384), (540 + (k - 7) * 330, H + 40)], (80, 54, 62), 4, .6) for k in range(15)]
    for k in range(46): x, y = 30 + 1020 * r.random(), 1410 + 470 * r.random() ** .8; z = .5 + (y - 1400) / 420; g = .5 + .5 * math.sin(t * 3 + k * 1.9); p.poly([(x, y), (x + 26 * z, y - 10 * z), (x + 15 * z, y + 13 * z)], mix((130, 176, 214), WHITE, g), None, a=.55 + .4 * g)
    for k_ in range(9):          # exercise sheets in the wind
        z = (t * .32 + k_ / 9) % 1; x, y = 1180 * ((k_ * 73 % 97) / 97) + 90 * math.sin(t * 2 + k_), 1560 - 820 * z; p.c.save(); p.c.translate(x, y); p.c.rotate(200 * z + 50 * k_); p.c.scale(1, .45 + .5 * abs(math.sin(t * 2.4 + k_))); p.rr(-32, -42, 32, 42, 3, (250, 248, 238), (120, 110, 130), 3, a=.92); [p.line([(-20, -24 + 14 * j), (20, -24 + 14 * j)], (140, 160, 200), 3) for j in range(4)]; p.c.restore()
    # Bärli comes up behind the desk
    k = ease_back(clamp((lt - at) / .4)); am, rm = (96, 84, 140), [((255, 170, 130), 0, -9, .9)]
    if k > 0: p.c.save(); p.c.clipRect(skia.Rect.MakeLTRB(-90, 0, W + 90, 1500)); bear(p, 540, 2060 - 430 * k, 350, "shock", (215, -35), (.5 * math.sin(t * 1.8), -.3), .2, .4, "detective", None, None, t, amb=am, ka=.14, rims=rm, shade=((20, 10, 50), 0, 10, .35), sh=0); p.c.restore()
    def desk(x, y, s, rot):
        with p.at(x, y, s, rot=rot): [p.limb([(e * 150, 20), (e * 176, 260)], (120, 130, 150), 16, INK, 5) for e in (-1, 1)]; p.rr(-210, -26, 210, 26, 10, grad(-26, 26, (240, 190, 120), (190, 130, 84)), INK, 7); p.rr(-180, 26, 180, 66, 6, (120, 84, 70), INK, 5)
    desk(560, 1500, 1.35, 0); desk(120, 1660, 1.1, -24)
    with p.at(560, 1462, 1, rot=0): p.rr(-210, -18, -90, 2, 4, (230, 80, 90), INK, 4); p.rr(-200, -36, -84, -18, 4, (90, 150, 210), INK, 4); p.ell(190, -44, 42, None, (90, 170, 220), INK, 5); p.path(spline([(168, -64), (196, -72), (206, -44), (180, -34)], True), (120, 190, 110), None); p.line([(190, -2), (190, 6)], INK, 9)
    p.c.restore()
    smoke(p, (0, 620, W, 1500), (196, 176, 190), .22 + .5 * math.exp(-1.3 * u), t, (34, -26), seed=5)
    if u > 0 and fl > .02: sparks(p, 540, 1010, u, 90, 620, 520, rate=1.0) if u < .8 else None; p.rr(0, 0, W, H, 0, (255, 236, 200), None, a=min(.95, fl))



def _moto(p, x, y, s, rot, c):
    """A motorbike lying half over, side view."""
    with p.at(x, y, s, rot=rot):
        for q in (-120, 126): p.ell(q, -52, 56, None, (24, 24, 34), INK, 7); p.ell(q, -52, 34, None, (96, 100, 120), INK, 5); p.ell(q, -52, 9, None, (200, 204, 216), None)
        p.line([(126, -52), (78, -190)], (150, 156, 174), 15); p.line([(-120, -52), (-10, -84), (60, -84)], (110, 114, 134), 17)
        p.rr(-52, -118, 54, -46, 12, (74, 78, 98), INK, 6); [p.line([(-40, -104 + 15 * k), (40, -104 + 15 * k)], (130, 136, 156), 5) for k in range(4)]
        p.path(spline([(-40, -126), (-26, -176), (40, -186), (86, -160), (70, -122)], True), c, INK, 7); p.path(spline([(-176, -148), (-110, -166), (-34, -142), (-46, -118), (-130, -124)], True), (38, 34, 48), INK, 6)
        p.line([(78, -190), (44, -222)], INK, 13); p.ell(100, -172, 22, None, (255, 240, 190), INK, 5); p.line([(-40, -50), (-160, -36)], (170, 176, 192), 13)

def _foc(p, x, y, s, t, k0=1.0, seed=0):
    """A bonfire: tongues of flame that lick upwards, a white heart, embers in the air."""
    k = s * k0
    if k < .03: return
    p.glow(x, y - 190 * k, 760 * k, (255, 130, 40), .50 + .09 * math.sin(t * 9)); p.ell(x, y + 6, 300 * k, 40 * k, (255, 150, 60), None, a=.5, blur=18)
    for n, (c, z, m) in enumerate((((214, 50, 30), 1.0, 9), ((250, 116, 26), .80, 8), ((255, 190, 50), .58, 6), ((255, 244, 190), .32, 4))):
        for j in range(m):
            u = (j + .5) / m * 2 - 1; h = k * z * (430 - 250 * u * u) * (.78 + .22 * math.sin(t * (8 + j % 3) + j * 2.1 + n + seed)); w = k * (74 - 8 * n) * (1.1 - .3 * abs(u)); bx = x + u * 210 * k * z; sw = 36 * k * math.sin(t * 5.3 + j * 1.3 + n)
            p.path(spline([(bx - w, y), (bx - w * .8, y - h * .36), (bx - w * .15 + sw * .5, y - h * .74), (bx + sw, y - h), (bx + w * .5 + sw * .3, y - h * .58), (bx + w * .85, y - h * .28), (bx + w, y)], True), c, None, a=.95)
    for j in range(26): z = (t * (.5 + .03 * (j % 7)) + j * .137) % 1; p.ell(x + (j * 61 % 400 - 200) * k + 70 * math.sin(t * 2 + j) * z, y - 200 * k - 760 * k * z, 5.5 * (1 - z) + 1.5, None, (255, 206, 110), None, a=1 - z)

def foguera(p, lt, dur, v, t, first):
    """Fire in the street on New Year's Eve, no people on purpose. mode "patinets": Frankfurter Tor at night, e-scooters fly into a bonfire one after the other (first one at `des`) · "motos": old houses, a bin and three motorbikes in flames.
    At `at` Bärli the firefighter opens the hose and the fire shrinks."""
    from .viatoons import _tor
    from .noutoons import scooter
    from . import kiez
    m = v.get("mode", "patinets"); at = v.get("at", dur * .72); des = v.get("des", .1); w = ease_out(prog(lt, at + .15, 1.3)); k0 = 1 - .62 * w; fl = .5 + .5 * math.sin(t * 8.7) * math.sin(t * 5.1)
    sky(p, 0)
    if m == "patinets":
        fireworks(p, t, 2, 620, 800, 90); _tor(p, 232, 1240, .98, .10, -1); _tor(p, 848, 1240, .98, .10, 1)
    else: p.image(decor.house_front(0.0), 0, 260)
    p.image(kiez.voravia(0.0), 0, 1236); kiez.rotol(p, 176, 1262, 1.0, t, *(("Frankfurter Tor", "") if m == "patinets" else ("Kiehlufer", "")))
    p.rr(0, 560, W, 1240, 0, grad(560, 1240, (255, 120, 40, 0), (255, 120, 40, 255)), None, a=.16 + .08 * fl)
    if m == "patinets":
        for x, y, r, c in ((420, 1452, 62, (70, 200, 150)), (640, 1458, -58, (236, 84, 90)), (560, 1420, 12, (250, 200, 60))): p.c.save(); p.c.translate(x, y); p.c.rotate(r); scooter(p, 0, 0, .78, 0, c, roll=0); p.c.restore()
        _foc(p, 530, 1440, 1.0, t, k0)
        for j in range(v.get("n", 5)):
            a = des + j * max(.36, (at - des - .5) / max(1, v.get("n", 5))); u = (lt - a) / .78
            if 0 < u < 1:
                e = 1 if j % 2 == 0 else -1; x = 530 - e * 760 * (1 - u); y = 1400 - 620 * math.sin(math.pi * (.16 + .84 * u)) * 1.0; p.c.save(); p.c.translate(x, y); p.c.rotate(e * (420 * u - 60)); scooter(p, 0, 130, .86, t, [(70, 200, 150), (236, 84, 90), (250, 200, 60), (120, 150, 240)][j % 4], roll=2); p.c.restore()
            if 0 < u - 1 < .9: sparks(p, 530, 1330, (u - 1) * .78, 46, 460, 200, seed=j)
    else:
        _moto(p, 300, 1420, 1.02, -7, (200, 52, 52)); _moto(p, 800, 1424, 1.02, 8, (60, 120, 200))
        with p.at(548, 1400, 1.0, rot=-13): p.rr(-96, -250, 96, 0, 14, (70, 76, 84), INK, 8); p.rr(-110, -282, 110, -240, 14, (232, 176, 40), INK, 8); [p.line([(q, -220), (q, -24)], (48, 52, 62), 7) for q in (-52, 0, 52)]
        _foc(p, 540, 1380, .96, t, k0); _foc(p, 250, 1400, .46, t + 1, k0, 2); _foc(p, 840, 1404, .5, t + 2, k0, 5); _moto(p, 560, 1500, 1.12, 3, (40, 44, 60)); _foc(p, 600, 1480, .36, t + 3, k0, 7)
    k = ease_back(prog(lt, at - .35, .4))
    if k > 0:
        bx, by = 920 + 420 * (1 - k), 1452; hx, hy = bx - 128, 1318
        if lt > at:
            q = prog(lt, at, .25); P = [(hx - 250 * u_ * q, hy - 150 * math.sin(math.pi * .62 * u_ * q) + 60 * u_ * u_) for u_ in [i / 10 for i in range(11)]]; p.line(P, (150, 210, 255), 46, .55); p.line(P, (225, 244, 255), 20, .9)
            for j in range(16): z = (t * 2.2 + j / 16) % 1; x, y = P[min(10, int(z * 10))]; p.ell(x + 30 * math.sin(j * 9), y + 26 * math.cos(j * 7), 7, None, (225, 244, 255), None, a=.8)
            smoke(p, (-300, 620, 1400, 1480), (206, 210, 226), .5 * w, t, (16, -60), seed=3)
        bear(p, bx, by, 190, v.get("cara", "determined"), (150, -35), (-.8, .1), .2, -.3, "firefighter", None, None, t, amb=(90, 60, 120), ka=.16, rims=[((255, 150, 60), -9, 0, .9)], sh=0)
        p.limb([(bx + 240, 1600), (bx + 60, 1606), (bx - 96, 1560), (bx - 104, 1420), (hx, hy)], (226, 190, 60), 22, INK, 6); p.rr(hx - 34, hy - 16, hx + 20, hy + 16, 6, (190, 196, 210), INK, 5)


SETS = {"foguera": foguera, "aula": aula, "nomina": nomina, "sol": sol, "perduts": perduts, "cubells": cubells, "diumenge": diumenge, "taxi": taxi, "ronyo": ronyo, "casting": casting, "bustia": bustia, "caixa": caixa, "candau": candau, "sauna": sauna, "davant": davant, "vago6": vago6, "spaeti": spaeti, "doner": doner, "espiell": espiell, "cartera": cartera, "pfand": pfand, "espera": espera, "museu": museu, "detalls": detalls, "altbau": altbau, "llac": llac, "manillar": manillar, "objectiu": objectiu, "esmorzar": esmorzar, "mans": mans, "dormir": dormir, "vinil": vinil, "barra": barra, "panell": panell, "bol": bol, "ring": ring, "mescla": mescla, "mercat": mercat}
EVENTS = {"foguera": lambda v, d, f: [(v.get("des", .1) + .7 + j * max(.36, (v.get("at", d * .72) - v.get("des", .1) - .5) / 5), "thud") for j in range(v.get("n", 5)) if v.get("mode", "patinets") == "patinets"] + [(v.get("at", d * .72), "whoosh")], "aula": lambda v, d, f: [(v.get("des", 0) + .05, "thud"), (v.get("des", 0) + .15, "whoosh"), (v.get("at", v.get("des", 0) + .95), "pop")], "nomina": lambda v, d, f: [(v.get("des", d * .2) + q * (v.get("at", d * .72) - .1 - v.get("des", d * .2)) / len(v.get("trossos", [0] * 4)) + .15, "whoosh") for q in range(len(v.get("trossos", [0] * 4)))] + [(v.get("at", d * .72), "thud")], "sol": lambda v, d, f: [(v.get("at", d * .38), "whoosh"), (v.get("at", d * .38) + .2, "pop")] + ([] if v.get("tanca") is False else [(v.get("at", d * .38) + v.get("tanca", max(1.4, d * .34)) + .25, "thud")]),
          "perduts": lambda v, d, f: [(q * (v.get("at", d * .6) - .15) / len(v.get("coses", [0] * 3)[:4]) + .1, "pop") for q in range(len(v.get("coses", [0] * 3)[:4]))] + [(v.get("at", d * .6) + .28, "thud")],
          "cubells": lambda v, d, f: [(v.get("des", min(.5, d * .1)), "whoosh"), (v.get("at", d * .66) - .45, "whoosh"), (v.get("at", d * .66), "pop"), (v.get("at", d * .66) + 1.0, "boing")], "diumenge": lambda v, d, f: [(v.get("at", d * .62), "ding" if False else "pop"), (v.get("at", d * .62) + .12, "thud")],
          "taxi": lambda v, d, f: [(v.get("at", d * .60) * k / 5, "clack") for k in range(1, 5)] + [(v.get("at", d * .60), "whoosh"), (v.get("at", d * .60) + .45, "cash")], "ronyo": lambda v, d, f: [(a + .42, "boing" if c[1] == "no" else "pop") for c, a in zip(v.get("coses", [["", "si"], ["", "si"], ["", "no"], ["", "si"]]), v.get("ats") or [.1 + (d - .3) * k / len(v.get("coses", [0] * 4)) for k in range(len(v.get("coses", [0] * 4)))])], "casting": lambda v, d, f: [(v.get("at", d * .42) + .32 * q, "pop") for q in range(3)] + [(v.get("at", d * .42) + 1.09, "thud")], "bustia": lambda v, d, f: [(.1, "clack")] + [(.75 + (v.get("at", d * .55) - .55) * q / 3, "pop") for q in range(3)] + [(v.get("at", d * .55) + .5, "thud")], "caixa": lambda v, d, f: [(v.get("at", d * .62) * k / 13, "ding" if False else "pop") for k in range(1, 13, 2)] + [(v.get("at", d * .62), "cash")], "candau": lambda v, d, f: [(v.get("at", d * .72) * (k - .5) / 6, "pop") for k in range(1, 7)] + [(v.get("at", d * .72) + .55, "boing")], "sauna": lambda v, d, f: [(v.get("at", d * .55), "whoosh")], "davant": lambda v, d, f: [(v.get("at", d * .62), "thud" if v.get("veu", "no") == "no" else "pop")] if v.get("veu", "no") else [], "vago6": lambda v, d, f: [(v["alba"], "whoosh"), (v["alba"] + .45, "pop")] if v.get("alba") is not None else [], "spaeti": lambda v, d, f: [(v.get("at", 1.2), "cash")] if v.get("preu") else [], "doner": lambda v, d, f: [(v.get("at", d * .72), "cash")] if v.get("abans") else [(x, "pop") for x in (v.get("omple") or [d * .16, d * .30, d * .42])[:3]],
          "espiell": lambda v, d, f: [(v.get("at", 1.0), "pop")] if v.get("qui") else [], "cartera": lambda v, d, f: [(v.get("at", d * .45), "cash" if v.get("mode") == "plena" else "pop")], "pfand": lambda v, d, f: [(a + .7, "cash") for a in (v.get("torna") or [d * .22, d * .56])] + ([] if v.get("nega") else [((v.get("torna") or [d * .56])[-1] + 1.2, "whoosh")]),
          "espera": lambda v, d, f: [(v.get("at") or d * .78, "thud")], "museu": lambda v, d, f: [(v.get("at", d * .5), "cash"), (v.get("at", d * .5) + .1, "pop")], "detalls": lambda v, d, f: [(v.get("des", 0) + (v.get("pas") or (d - v.get("des", 0)) / len(v.get("what") or [0] * 4)) * k, "whoosh") for k in range(1, len(v.get("what") or [0] * 4))],
          "altbau": lambda v, d, f: [(v.get("at", d * .58), "thud"), (v.get("at", d * .58) + .3, "pop")], "llac": lambda v, d, f: [(v.get("at", d * .30) + .55, "whoosh")], "manillar": lambda v, d, f: [(v.get("at", d * .55), "ding" if False else "pop")],
          "objectiu": lambda v, d, f: [(v.get("at", d * .5), "thud")], "esmorzar": lambda v, d, f: [(v.get("at", d * .55), "pop")], "mans": lambda v, d, f: [(v.get("at", d * .35), "cash"), (v.get("at2", d * .65), "pop")], "dormir": lambda v, d, f: [(v.get("at", d * .72), "boing")],
          "vinil": lambda v, d, f: [(v.get("at", d * .8), "pop")] if v.get("diu") else [], "barra": lambda v, d, f: [(v.get("at", d * .45), "pop")], "panell": lambda v, d, f: [(.1, "clack"), (.35, "clack"), (.6, "clack"), (v.get("at", d * .5), "clack"), (v.get("at", d * .5) + .25, "clack"), (v.get("at", d * .5) + .6, "thud")],
          "bol": lambda v, d, f: [(d * .06 + .2, "pop"), (v.get("at", d * .55), "whoosh")], "ring": lambda v, d, f: [(v.get("at", d * .82), "pop")],
          "mescla": lambda v, d, f: [(v.get("at_b", d * .32), "pop"), (v.get("at", d * .58), "whoosh"), (v.get("at", d * .58) + .3, "cash")], "mercat": lambda v, d, f: [(x, "pop") for x in (v.get("ats") or [d * .85 * k / len(v.get("preus", [0] * 3)) for k in range(len(v.get("preus", [0] * 3)))])[1:]]}
