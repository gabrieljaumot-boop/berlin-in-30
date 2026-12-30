"""Drawn scenes for the "new in 2027" reels: the Spreepark Ferris wheel (roda), e-scooters on the street (patinet), your own box at the counter (got),
the giant shark tank (peixera), the ID card on the phone (dni), a stage on the old airfield (aeroport), the altar under its sheet (altar).
People, stages and signs are invented; no brand logos, no real artists."""
import functools, math
from .common import W, H, clamp, ease_out, prog
from .toonkit import *
from .toonparts import *
from . import decor
from .cartoon import _seed, _cloud, confetti
from .nighttoons import crowd

CAB = [(236, 84, 84), (250, 196, 70), (70, 176, 190), (120, 190, 110), (240, 130, 70), (150, 110, 210)]
STEEL = (206, 212, 226)

# ------------------------------------------------------------------ Ferris wheel
def _wheel(p, x, y, R, rot, lit, t, rust):
    c = mix(STEEL, (150, 96, 70), rust); o = ol(c)
    for q in (-1, 1): p.line([(x + q * 36, y), (x + q * 210, y + R + 96)], o, 34); p.line([(x + q * 36, y), (x + q * 210, y + R + 96)], c, 22)
    for r_, w in ((R, 15), (R - 46, 9)): p.ell(x, y, r_, None, None, o, w + 9); p.ell(x, y, r_, None, None, c, w)
    for k in range(20):
        a = rot + k * math.tau / 20; X, Y = math.cos(a), math.sin(a); p.line([(x, y), (x + R * X, y + R * Y)], o, 7); p.line([(x, y), (x + R * X, y + R * Y)], c, 3.5)
        b = a + math.tau / 40; p.line([(x + R * X, y + R * Y), (x + (R - 46) * math.cos(b), y + (R - 46) * math.sin(b))], c, 4)
        if lit > 0:
            for r_ in (R, R * .74, R * .48): q = NEON[(k + int(t * 4)) % 5]; p.ell(x + r_ * X, y + r_ * Y, 7, None, light(q, .5), None, a=lit); p.glow(x + r_ * X, y + r_ * Y, 34, q, .7 * lit)
    p.ell(x, y, 46, None, c, o, 7); p.ell(x, y, 20, None, light(c, .4), o, 5)
    for k in range(10):
        a = rot + k * math.tau / 10; X, Y = x + R * math.cos(a), y + R * math.sin(a); q = mix(CAB[k % 6], (128, 100, 92), rust * .75)
        with p.at(X, Y, 1, rot=4 * math.sin(t * 1.7 + k)):
            p.line([(0, 0), (0, 24)], INK, 8); p.path(spline([(-44, 60), (-34, 26), (0, 16), (34, 26), (44, 60), (32, 94), (0, 102), (-32, 94)], True), grad(16, 102, light(q, .3), dark(q, .12)), ol(q), 6)
            p.rr(-32, 38, 32, 66, 12, (255, 232, 160) if lit > .3 else (74, 84, 118), ol(q), 4); p.line([(-42, 76), (42, 76)], light(q, .5), 5)
            if lit > .3 and k % 2: p.ell(-11, 54, 9, None, SKINS[k % 6], INK, 3); p.ell(12, 55, 9, None, SKINS[(k + 2) % 6], INK, 3)

def roda(p, lt, dur, v, t, first):
    """The old Ferris wheel of Spreepark over its pool. at: second when the rusty wheel wakes up: lights on, it turns again, people arrive · mode "gira": it is already turning · mode "festa": turning + confetti."""
    m = v.get("mode", ""); at = 0 if m else v.get("at", 1.5); u = 1.0 if m else smooth(prog(lt, at, .7)); run = max(0, lt - at) + (5 if m else 0)
    sky(p, .12 + .22 * u); moon(p, 940, 250, 1 - .4 * u); r = _seed(8)
    for k in range(4): _cloud(p, (160 + 310 * k + 16 * t) % 1320 - 120, 360 + 70 * (k % 3), .8, .16)
    for k in range(13): x = -40 + 96 * k; tree(p, x, 1230, .8 + .35 * r.random(), mix((40, 78, 76), (66, 124, 84), u * r.random()))
    _wheel(p, 540, 830, 330, .22 * run + (0 if u else 0), u, t, 1 - u)
    p.rr(-20, 1226, W + 20, 1500, 0, grad(1226, 1500, mix((26, 44, 84), (46, 86, 150), u), (18, 22, 60)), INK, 6)      # the pool
    for k in range(34): x = (r.random() * 1240 + 26 * t * (1 + k % 3)) % 1240 - 80; y = 1246 + 240 * r.random(); p.line([(x, y), (x + 50 + 50 * r.random(), y)], light((90, 130, 210), .3), 4, .45)
    if u > 0:
        for k in range(12): a = .22 * run + k * math.tau / 12; X = 540 + 330 * math.cos(a); Y = 1236 + (1236 - (830 + 330 * math.sin(a))) * .32; p.ell(X + 7 * math.sin(t * 4 + k), min(1486, Y), 26, 8, NEON[k % 5], None, a=.6 * u, blur=5)
    p.rr(-20, 1486, W + 20, H, 0, grad(1486, H, (112, 94, 98), (40, 32, 56)), INK, 6); [p.line([(x, 1490), (540 + (x - 540) * 1.8, H)], (70, 56, 74), 4, .7) for x in range(-120, 1260, 74)]
    for x in range(20, W, 96): p.line([(x, 1408), (x, 1490)], INK, 13); p.line([(x, 1408), (x, 1490)], STEEL, 7)
    p.line([(-20, 1412), (W + 20, 1412)], INK, 15); p.line([(-20, 1412), (W + 20, 1412)], STEEL, 9)
    if not m and u < 1:
        for x, s in ((820, .9), (905, .7)): ghost(p, x, 1410 - 460 * u, s, t, int(x), "o", "shock" if lt > at - .2 else "open", (-1, -1), wind=-.6 * u)
    if u > .1:
        e = ease_out(prog(lt, at + .15, .6)) if not m else 1
        for k, (x, sd) in enumerate(((700, 3), (830, 9), (950, 14))): X = x + 520 * (1 - e); shadow(p, X, 1560, 66); person(p, X, 1560, .92, seed=sd, t=t + k, walk=.7 * (e < 1), arms=(64, 74) if k != 1 else (-40, 70), face="open", eyes_="happy" if k else "open", look=(-1, -1), flip=k == 1)
    if m == "festa": confetti(p, lt)

# ------------------------------------------------------------------ e-scooters
def scooter(p, x, y, s, t, c=(70, 200, 150), blink=0.0, roll=1.0):
    with p.at(x, y, s):
        for q in (-108, 116): p.ell(q, -26, 27, None, (30, 28, 40), INK, 6); p.ell(q, -26, 13, None, (170, 176, 196), INK, 4); a = -t * 9 * roll; p.line([(q - 11 * math.cos(a), -26 - 11 * math.sin(a)), (q + 11 * math.cos(a), -26 + 11 * math.sin(a))], INK, 4)
        p.path(soft([(-140, -66), (84, -66), (96, -44), (-126, -44)], 9), grad(-66, -44, light(c, .2), dark(c, .2)), ol(c), 6)
        p.line([(110, -34), (84, -300)], ol(c), 24); p.line([(110, -34), (84, -300)], c, 14); p.line([(54, -304), (116, -296)], INK, 17); p.line([(54, -304), (116, -296)], (70, 66, 86), 8)
        p.ell(101, -262, 13, None, (255, 244, 180), INK, 4); p.glow(130, -262, 100, (255, 240, 170), .6)
        p.ell(-138, -62, 8, None, (255, 60, 60), INK, 3)
        if blink: f = math.sin(t * 13) > 0; p.ell(122, -300, 13, None, (255, 170, 30) if f else (130, 86, 40), INK, 4); p.glow(122, -300, 130, (255, 170, 40), .95) if f else None

@functools.lru_cache(2)
def _street():
    """Old Berlin fronts by day, 1080 x 1240."""
    def d(p):
        p.rr(0, 0, W, 1240, 0, grad(0, 1240, (120, 186, 232), (244, 232, 214)), None)
        for x0, w, c, top in ((-20, 330, (232, 186, 128), 470), (310, 380, (186, 208, 196), 400), (690, 410, (228, 160, 148), 500)):
            o = ol(c); p.rr(x0, top, x0 + w, 1240, 0, grad(top, 1240, light(c, .12), dark(c, .12)), o, 6); p.rr(x0 - 8, top - 26, x0 + w + 8, top, 4, light(c, .35), o, 5); p.poly([(x0, top - 26), (x0 + 36, top - 118), (x0 + w - 36, top - 118), (x0 + w, top - 26)], (166, 84, 74), o, 6)
            n = 3; g = w / n
            for j in range(3):
                for i in range(n):
                    X, Y = x0 + g * i + g / 2, top + 44 + 178 * j; p.path(soft([(X - 36, Y), (X + 36, Y), (X + 36, Y + 116), (X - 36, Y + 116)], 6), light(c, .5), o, 5); p.rr(X - 26, Y + 10, X + 26, Y + 106, 3, grad(Y, Y + 106, (120, 160, 200), (196, 220, 236)), o, 4); p.line([(X, Y + 10), (X, Y + 106)], WHITE, 5); p.line([(X - 26, Y + 44), (X + 26, Y + 44)], WHITE, 5); p.rr(X - 46, Y - 16, X + 46, Y - 2, 3, light(c, .4), o, 4)
                    if (i + j) % 3 == 0: p.rr(X - 40, Y + 104, X + 40, Y + 124, 4, (150, 92, 66), o, 4); [p.ell(X - 30 + 15 * q, Y + 100, 11, None, ((236, 84, 110), (250, 200, 80), (120, 180, 90))[(q + i) % 3], None) for q in range(5)]
            p.rr(x0 + 30, 1056, x0 + w - 30, 1240, 6, (84, 98, 122), o, 6); [p.rr(x0 + 30 + (w - 60) / 6 * k, 1024, x0 + 30 + (w - 60) / 6 * (k + 1), 1074, 0, WHITE if k % 2 else (212, 80, 76), o, 4) for k in range(6)]; p.rr(x0 + 48, 1092, x0 + w - 130, 1212, 4, (255, 226, 160), o, 4); p.rr(x0 + w - 110, 1092, x0 + w - 48, 1240, 4, (110, 72, 62), o, 5)
    return layer(W, 1240, d)

def patinet(p, lt, dur, v, t, first):
    """E-scooters. mode "dos": two people on one scooter, a police hand and the fine tag land at `at` (txt) · "vorera": riding on the pavement between pedestrians, tag at `at` · "fletxa": red light with the green arrow sign: the scooter stops, then turns right at `at` · "blinker": indicators flash from `at`."""
    m = v.get("mode", "dos"); at = v.get("at", 1.6); go = m in ("dos", "vorera"); p.image(_street()); 
    p.rr(-20, 1226, W + 20, 1396, 0, grad(1226, 1396, (196, 190, 196), (170, 160, 172)), INK, 6); [p.line([(x + 40, 1230), (x - 20, 1394)], (140, 130, 146), 4, .8) for x in range(-40, 1200, 120)]; p.line([(0, 1308), (W, 1308)], (140, 130, 146), 4, .8)
    p.rr(-20, 1396, W + 20, H, 0, grad(1396, H, (92, 92, 112), (44, 42, 62)), INK, 7); off = (t * 420) % 260 if go and lt < at else 0
    for k in range(-1, 6): p.poly([(k * 260 - off, 1640), (k * 260 + 130 - off, 1640), (k * 260 + 110 - off, 1664), (k * 260 - 24 - off, 1664)], (240, 238, 230), None, a=.85)
    stop = lt >= at
    if m in ("dos", "vorera"):
        y = 1560 if m == "dos" else 1376; bob = 0 if stop else 5 * math.sin(t * 17); x = 470
        if m == "vorera":
            for k, (px, sd) in enumerate(((150, 5), (830, 10))): shadow(p, px, 1370, 60); person(p, px, 1370, .98, seed=sd, t=t, arms=(60, 66), face="o", eyes_="shock", flip=k == 0, brow=.6)
        shadow(p, x, y + 4, 180, 20); scooter(p, x, y + bob, 1.18, t, (70, 200, 150) if m == "dos" else (240, 130, 70), roll=0 if stop else 1)
        if m == "dos": person(p, x - 84, y - 70 + bob, .98, seed=6, t=t, arms=(-20, 4), face="o" if stop else "open", eyes_="shock" if stop else "happy", style="curly", glasses=False)
        person(p, x + 22, y - 70 + bob, .98, seed=13, t=t + .3, arms=(-30, 20), face="o" if stop else "open", eyes_="shock" if stop else "open", glasses=False)
        if not stop: [p.line([(x - 260 - 40 * k, y - 60 - 70 * k), (x - 370 - 40 * k + 20 * math.sin(t * 20 + k), y - 60 - 70 * k)], WHITE, 8, .7) for k in range(4)]
        k = pop(lt, at)
        if k > 0:
            q = ease_out(prog(lt, at - .1, .35)); X = 1180 - 270 * q; person(p, X, 1590, 1.12, seed=8, t=t, flip=True, arms=(-60, 62), face="flat", brow=.7, cut="shirt", top=(44, 74, 140), style="cap", hair=(30, 34, 60), beard=False, glasses=False, extra=9)
            board(p, 300, 985 if m == "dos" else 850, v.get("txt", "€25"), 1.35, (236, 58, 56), WHITE, k, rot=-6, w=150)
    elif m == "fletxa":
        X = 790; p.line([(X, 1400), (X, 800)], INK, 30); p.line([(X, 1400), (X, 800)], (150, 156, 172), 18); p.rr(X - 62, 760, X + 62, 1080, 24, (36, 36, 48), INK, 7)
        for j, c in enumerate(((255, 64, 56), (92, 78, 40), (36, 84, 56))): p.ell(X, 815 + 104 * j, 40, None, c, INK, 5)
        p.glow(X, 815, 190, (255, 70, 60), .85); g = 1 + .06 * math.sin(t * 6)
        with p.at(X + 146, 1020, g): p.rr(-66, -66, 66, 66, 10, (22, 24, 32), INK, 7); p.line([(-34, 0), (20, 0)], (60, 230, 120), 21); p.poly([(8, -34), (46, 0), (8, 34)], (60, 230, 120), None); p.glow(0, 0, 130, (60, 230, 120), .5)
        u = smooth(prog(lt, at, 1.3)); x = 330 + 900 * u; shadow(p, x, 1564, 180, 20); scooter(p, x, 1560, 1.18, t, (90, 150, 240), blink=1, roll=1 if u > 0 else 0); person(p, x + 4, 1490, 1.0, seed=13, t=t, arms=(-30, 20), face="open" if stop else "flat", eyes_="happy" if stop else "open", look=(1, -.5), glasses=False)
    else:
        x = 520; shadow(p, x, 1564, 200, 20); scooter(p, x, 1560, 1.4, t, (150, 110, 220), blink=1 if stop else 0); person(p, x + 4, 1476, 1.14, seed=13, t=t, arms=(-30, 20), face="open", eyes_="happy" if stop else "open", glasses=False)

# ------------------------------------------------------------------ your own box
def _box(q, x, y, kind, full=0.0):
    if kind == 0:                                                              # mug
        q.path(spline([(x + 28, y - 46), (x + 62, y - 44), (x + 60, y - 10), (x + 26, y - 12)]), None, ol((90, 170, 200)), 13); q.rr(x - 34, y - 66, x + 34, y + 8, 9, grad(y - 66, y + 8, (120, 206, 230), (60, 140, 180)), INK, 5); q.ell(x, y - 66, 34, 9, (104, 62, 40) if full else (236, 248, 252), INK, 4)
    elif kind == 1:                                                            # lunch box
        q.rr(x - 74, y - 52, x + 74, y + 10, 12, grad(y - 52, y + 10, (250, 206, 90), (226, 156, 50)), INK, 5); [q.ell(x - 50 + 20 * k, y - 56, 17, 13, ((150, 190, 80), (226, 90, 70), (246, 226, 180))[k % 3], INK, 3) for k in range(6)] if full else None; q.rr(x - 80, y - 58, x + 80, y - 44, 6, (255, 236, 170), INK, 4)
    else:                                                                      # the family soup pot
        c = (214, 74, 74); [q.path(spline([(x + sd * 112, y - 120), (x + sd * 152, y - 122), (x + sd * 150, y - 88), (x + sd * 112, y - 90)]), None, INK, 18) for sd in (-1, 1)]; q.rr(x - 116, y - 160, x + 116, y + 10, 22, grad(y - 160, y + 10, light(c, .15), dark(c, .2)), INK, 7); q.ell(x, y - 158, 116, 26, (224, 150, 70) if full else (236, 236, 240), INK, 6)
        if full: [q.ell(x - 76 + 30 * k, y - 160 + 7 * (k % 2), 15, 8, ((110, 170, 80), (250, 210, 110))[k % 2], None) for k in range(6)]

def _steam(p, x, y, t): [p.curve([(x + 34 * k, y), (x + 34 * k + 16 * math.sin(t * 3 + k), y - 50), (x + 34 * k - 14 * math.sin(t * 3 + k), y - 100)], None, WHITE, 9, .55) for k in (-1, 0, 1)]
def got(p, lt, dur, v, t, first):
    """The takeaway counter and your own box. mode "olla" (default): a customer puts an absurdly big soup pot on the counter (at), the cook is stunned · "tassa": a mug is filled, tag at `at` (txt, default €0 EXTRA) · "brut": a dirty box gets a red cross (at) · "cua": everybody in the queue holds their own cup, tick at `at`."""
    m = v.get("mode", "olla"); at = v.get("at", 1.6); p.image(decor.tile_wall((96, 170, 160), 1250, 90)); p.rr(0, 0, W, 1250, 0, grad(0, 1250, (20, 44, 60, 170), (96, 170, 160, 20)), None)
    decor.jars(p, 60, 860, 330, 5, 3); decor.jars(p, 700, 860, 320, 5, 7); decor.fairy(p, 640, t)
    p.rr(-20, 1236, W + 20, H, 0, grad(1236, H, (166, 110, 80), (64, 38, 48)), INK, 6)
    hit = lt >= at; big = m == "olla"
    if m == "cua":
        for k, x in enumerate((170, 420, 670, 910)):
            shadow(p, x, 1500, 70); person(p, x, 1500 - (12 * abs(math.sin(t * 6 + k)) if hit else 0), 1.14, seed=k * 5 + 3, t=t + k, arms=(-40, 58), face="open" if hit or k % 2 else "smile", eyes_="happy" if hit and k % 2 else "open", hold=lambda z, a, b, k=k: _box(z, a, b + 6, k % 2, 0))
        tick(p, 860, 960, 74, pop(lt, at)) if hit else None; return
    e = "shock" if hit and m != "tassa" else ("happy" if hit else "open")
    person(p, 330, 1330, 1.16, seed=21, t=t, legs=False, arms=(-30, 30) if not hit or m == "tassa" else (62, 66), face="o" if e == "shock" else "open", eyes_=e, look=(1, 0), cut="shirt", top=(240, 240, 236), style="short", beard=True, glasses=False, extra=9)
    hx = 330 + 3.5 * math.sin(t * 1.9 + 21); p.path(soft([(hx - 74, 916), (hx - 88, 838), (hx - 40, 806), (hx + 46, 806), (hx + 90, 838), (hx + 74, 916)], 26), WHITE, INK, 5); p.rr(hx - 72, 900, hx + 72, 926, 6, (232, 236, 240), INK, 4)
    drop = 1 if m == "tassa" else ease_out(prog(lt, at - .28, .28)); shake = 7 * math.sin(lt * 70) * max(0, 1 - (lt - at) / .35) if big and hit else 0
    person(p, 800, 1330, 1.16, seed=2, t=t, legs=False, flip=True, arms=(70, 66) if big and not hit else (-30, 20), face="open", eyes_="happy", glasses=False)
    c = (176, 112, 74); p.rr(-20, 1200 + shake, W + 20, 1240 + shake, 8, light(c, .4), INK, 7); p.rr(-20, 1240, W + 20, 1540, 0, grad(1240, 1540, c, dark(c, .35)), INK, 7); [p.rr(24 + 214 * k, 1272, 204 + 214 * k, 1500, 10, light(c, .1), dark(c, .35), 5) for k in range(5)]
    if big:
        y = 1206 + shake - 330 * (1 - drop); _box(p, 566, y, 2, 1 if lt > at + .5 else 0); (_steam(p, 566, y - 190, t) if lt > at + .5 else None); (board(p, 566, 950, v["txt"], 1.0, (255, 206, 60), INK, pop(lt, at + .6), rot=-4) if v.get("txt") else None)
        if hit and lt < at + .4: [p.line([(566 + 150 * math.cos(a), 1190 - 60 * math.sin(a)), (566 + 210 * math.cos(a), 1190 - 90 * math.sin(a))], WHITE, 9) for a in (.2, .6, 2.5, 2.9)]
    elif m == "tassa":
        with p.at(566, 1206, 1.7): _box(p, 0, 0, 0, 1 if lt > .7 else 0)
        if lt < at: p.path(poly([(538, 960), (594, 960), (604, 1010), (528, 1010)]), (190, 196, 210), INK, 6); p.line([(566, 1010), (566, 1086)], (104, 62, 40), 16)
        _steam(p, 566, 1040, t) if hit else None; board(p, 566, 830, v.get("txt", "€0 EXTRA"), 1.05, (46, 176, 104), WHITE, pop(lt, at), rot=-4)
    else:
        with p.at(566, 1206, 1.5):
            _box(p, 0, 0, 1, 0); [p.ell(-50 + 25 * k, -20 + 9 * (k % 2), 10, 8, (110, 130, 60), None, a=.85) for k in range(5)]
            for k in range(3): a = t * 5 + k * 2.1; p.ell(80 * math.cos(a), -96 + 24 * math.sin(a * 1.4), 6, None, INK, None); p.ell(80 * math.cos(a) + 5, -102 + 24 * math.sin(a * 1.4), 6, 4, WHITE, None, a=.7)
        cross(p, 566, 1160, 104, pop(lt, at)) if hit else None

# ------------------------------------------------------------------ the shark tank
def shark(p, x, y, s, t, flip=False, c=(118, 140, 170)):
    w = math.sin(t * 4); o = ol(c)
    with p.at(x, y, s, sx=-1 if flip else 1, rot=2.5 * math.sin(t * 1.4)):
        p.path(spline([(-190, 0), (-268, -84 + 26 * w), (-250, -6 + 12 * w), (-262, 66 + 26 * w)], True), dark(c, .1), o, 6); p.path(spline([(-10, -62), (18, -150), (54, -142), (66, -52)], True), dark(c, .1), o, 6)
        B = spline([(226, -4), (150, -58), (30, -76), (-110, -40), (-214, -4), (-110, 34), (40, 58), (160, 40)], True); p.path(B, grad(-76, 60, light(c, .12), dark(c, .05)), None)
        with inside(p, B): p.path(spline([(240, 14), (120, 16), (-60, 18), (-220, 10), (-220, 90), (240, 90)], True), (232, 238, 246), None); [p.ell(-150 + 46 * k, -34 + 13 * (k % 3), 12, 8, dark(c, .3), None, a=.5) for k in range(8)]
        p.path(B, None, o, 6); p.path(spline([(50, 34), (4, 116 + 8 * w), (-34, 112 + 8 * w), (0, 34)], True), dark(c, .1), o, 6); [p.curve([(98 - 17 * k, -22), (92 - 17 * k, 2), (98 - 17 * k, 24)], None, o, 5) for k in range(4)]
        p.ell(166, -20, 13, None, WHITE, INK, 4); p.ell(170, -19, 7, None, INK, None); p.curve([(206, 16), (172, 28), (136, 16)], None, INK, 6); [p.poly([(196 - 16 * k, 21), (186 - 16 * k, 23), (190 - 16 * k, 33)], WHITE, INK, 2) for k in range(3)]

def _fish(p, x, y, s, t, c, flip=False):
    with p.at(x, y, s, sx=-1 if flip else 1): p.poly([(-26, 0), (-54, -22 + 7 * math.sin(t * 9)), (-54, 22 + 7 * math.sin(t * 9))], dark(c, .1), ol(c), 4); p.ell(0, 0, 34, 22, c, ol(c), 4); [p.line([(q, -17), (q, 17)], WHITE, 6, .85) for q in (-9, 9)]; p.ell(20, -5, 6, None, WHITE, INK, 2.5); p.ell(21, -5, 3, None, INK, None)

def peixera(p, lt, dur, v, t, first):
    """The giant tank: a shark glides past the glass, tiny visitors in front. at: second when the big shark comes in · mode "vaixell": a boat with visitors on the surface, the shark below · tag: text of a sign that pops up at `tag_at`."""
    m = v.get("mode", ""); at = v.get("at", .5); boat = m == "vaixell"; r = _seed(21); surf = 1010 if boat else -20
    p.rr(0, 0, W, H, 0, grad(0, 1500, (60, 190, 224) if not boat else (150, 214, 238), (12, 50, 120)), None)
    if boat: p.rr(-20, surf, W + 20, H, 0, grad(surf, 1560, (48, 176, 214), (10, 44, 112)), None)
    for k in range(6): a = 80 + 180 * k + 40 * math.sin(t * .5 + k); p.poly([(a, max(0, surf)), (a + 90, max(0, surf)), (a + 250, 1500), (a - 40, 1500)], WHITE, None, a=.09, blur=12)
    for k in range(9): x = -20 + 135 * k; c = ((236, 96, 120), (250, 170, 80), (150, 110, 210), (90, 200, 170))[k % 4]; [p.limb([(x + 18 * j, 1400), (x + 24 * j + 8 * math.sin(t * 1.5 + k + j), 1320 - 30 * (j % 2)), (x + 38 * j, 1250 - 34 * r.random())], c, 24, ol(c), 5) for j in range(-1, 2)]
    for k in range(24): z = (t * .16 + r.random()) % 1; y = 1400 - (1400 - max(200, surf + 20)) * z; p.ell(W * r.random() + 14 * math.sin(t * 2 + k), y, 5 + 9 * r.random(), None, WHITE, light((60, 160, 210), .6), 3, a=.35)
    for k in range(13): d = 1 if k % 2 else -1; x = (W * r.random() * 1.3 + d * t * (46 + 40 * r.random())) % 1300 - 110; _fish(p, x, max(surf + 90, 430) + 760 * r.random() * (.6 if boat else 1), .7 + .5 * r.random(), t + k, CAB[k % 6], d < 0)
    u = lt - at; x = -420 + 620 * max(0, u) if not first else 240 + 260 * lt; shark(p, min(x, 640 + 70 * max(0, u - 1.6)), 1230 if boat else 1080, 1.45, t); shark(p, 1300 - 150 * lt, 1420 if boat else 760, .66, t + 1, True, (140, 130, 160))
    if boat:
        y = surf + 6 + 8 * math.sin(t * 2); [person(p, 380 + 105 * k, y + 44, .72, seed=4 * k + 1, t=t + k, legs=False, arms=(60, 60) if u > .6 else (-40, 30), face="o" if u > .6 else "smile", eyes_="shock" if u > .6 else "open", look=(0, 1)) for k in range(4)]
        p.path(spline([(270, y - 64), (300, y + 12), (400, y + 40), (690, y + 40), (790, y + 12), (826, y - 70), (550, y - 52)], True), (240, 246, 250), INK, 7); p.line([(296, y - 20), (806, y - 22)], (232, 74, 74), 15); p.curve([(q * 60, surf + 7 * math.sin(t * 3 + q)) for q in range(-1, 20)], None, WHITE, 10, .8)
    else:
        p.rr(-20, 1400, W + 20, H, 0, grad(1400, H, (30, 34, 66), (14, 12, 34)), INK, 8); p.rr(-20, 1386, W + 20, 1412, 0, (90, 100, 140), INK, 6); [p.line([(x_, 0), (x_, 1390)], (170, 224, 240), 9, .4) for x_ in (362, 724)]
        for k, (x_, sd) in enumerate(((150, 2), (300, 9), (800, 12), (940, 5))): shadow(p, x_, 1570, 60); person(p, x_, 1570, .86, seed=sd, t=t + k, arms=(66, 70) if u > .7 else (-40, 50), face="open" if u > .7 else "smile", eyes_="shock" if u > .7 and k % 2 else "open", look=(0, -1), flip=k > 1)
    if v.get("tag"): board(p, 540, 960, v["tag"], 1.1, (255, 206, 60), INK, pop(lt, v.get("tag_at", 1.5)), rot=-3)

# ------------------------------------------------------------------ the ID card on the phone
def _card(p, x, y, s=1.0, rot=0.0, seed=3):
    """An invented ID card: a bear portrait and grey lines, no real layout."""
    with p.at(x, y, s, rot=rot):
        p.rr(-170, -106, 170, 106, 20, (0, 0, 0), None, a=.35, blur=14); p.rr(-170, -106, 170, 106, 20, grad(-170, 170, (170, 220, 226), (226, 206, 236), x=True), INK, 6); [p.curve([(-160, -70 + 26 * k), (-60, -96 + 26 * k), (60, -50 + 26 * k), (160, -78 + 26 * k)], None, WHITE, 4, .6) for k in range(7)]
        p.rr(-148, -58, -56, 62, 8, (246, 246, 250), INK, 4); [p.ell(-102 + q * 27, -34, 13, None, (150, 96, 64), INK, 4) for q in (-1, 1)]; p.ell(-102, 0, 38, 36, (150, 96, 64), INK, 4); p.ell(-102, 14, 17, 13, (226, 186, 144), None); p.ell(-102, 7, 7, 5, INK, None); [p.ell(-102 + q * 14, -8, 5, None, INK, None) for q in (-1, 1)]
        p.text(52, -78, "ID CARD", 38, (44, 66, 110)); [p.rr(-36, -46 + 28 * k, -36 + (170, 120, 150, 90)[k], -32 + 28 * k, 6, (92, 106, 144), None, a=.8) for k in range(4)]; p.rr(104, 40, 148, 74, 7, (240, 200, 90), INK, 3)

def _phone(p, x, y, s, rot=0.0, inner=None):
    with p.at(x, y, s, rot=rot):
        p.rr(-236, -400, 236, 410, 58, (0, 0, 0), None, a=.45, blur=30); p.rr(-232, -404, 232, 404, 56, (30, 28, 42), INK, 8); p.rr(-206, -376, 206, 376, 34, grad(-376, 376, (96, 120, 240), (150, 96, 220)), None); p.rr(-56, -366, 56, -344, 11, (14, 12, 22), None)
        if inner: inner(p)
def dni(p, lt, dur, v, t, first):
    """Your ID card moves into the phone. mode "" (default): the card flies in at `at`, tick · "policia": the officer wants to see the plastic card: phone crossed out (no), card shown (ok) · "pin": the six stars of the PIN pop up, starting at `at`."""
    m = v.get("mode", ""); at = v.get("at", 1.5); p.image(decor.room_wall((92, 104, 190), .9, 4)) if m == "x" else None
    if m == "policia":
        no, ok = v.get("no", 1.2), v.get("ok", 2.4); p.image(_street()); p.rr(-20, 1226, W + 20, H, 0, grad(1226, H, (190, 184, 194), (92, 84, 112)), INK, 6); [p.line([(540 + k * 110, 1230), (540 + k * 250, H)], (140, 130, 146), 4, .8) for k in range(-7, 8)]
        a, b = lt >= no, lt >= ok; shadow(p, 290, 1520, 90); shadow(p, 800, 1520, 90)
        person(p, 800, 1520, 1.34, seed=8, t=t, flip=True, arms=(-60, 30 if b else 60), face="smile" if b else "flat", brow=0 if b else .7, cut="shirt", top=(44, 74, 140), style="cap", hair=(30, 34, 60), beard=False, glasses=False, extra=9)
        person(p, 290, 1520, 1.34, seed=13, t=t, arms=(-50, 40), face="open" if b else ("o" if a else "smile"), eyes_="happy" if b else ("shock" if a else "open"), glasses=False, hold=None if b else phone)
        if a and not b: cross(p, 545, 1130, 84, pop(lt, no))
        if b: _card(p, 545, 1120, .92 * pop(lt, ok), -5); tick(p, 690, 1010, 50, pop(lt, ok + .3)) if lt > ok + .3 else None
        return
    p.rr(0, 0, W, H, 0, grad(0, H, (38, 34, 96), (96, 56, 140)), None); r = _seed(3); [p.ell(W * r.random(), 1700 * r.random(), 70 + 150 * r.random(), None, NEON[k % 5], None, a=.12, blur=40) for k in range(12)]
    p.rr(-20, 1420, W + 20, H, 0, grad(1420, H, (120, 78, 92), (48, 30, 56)), INK, 6); hit = lt >= at
    if m == "pin":
        def inner(q):
            q.text(0, -250, "PIN", 110, WHITE); [q.rr(-180 + 62 * k, -130, -128 + 62 * k, -56, 10, (255, 255, 255), INK, 4, a=.95) for k in range(6)]
            for k in range(6): z = pop(lt, at + .16 * k, .2); q.star(-154 + 62 * k, -92, 24 * z, (90, 60, 190)) if z > 0 else None
            [q.ell(-112 + 112 * (k % 3), 26 + 96 * (k // 3), 38, None, (255, 255, 255), None, a=.24) or q.text(-112 + 112 * (k % 3), 26 + 96 * (k // 3), "1234567890"[k], 48, WHITE) for k in range(9)]
        _phone(p, 540, 1110, .84, 2 * math.sin(t * 1.4), inner); return
    u = 1.0 if lt >= at else smooth(prog(lt, at - .55, .55)); g = pop(lt, at)
    def inner(q):
        if hit: _card(q, 0, -120, 1.08); tick(q, 0, 150, 92, g); q.glow(0, 0, 420, (130, 255, 190), .35 * max(.3, 1 - (lt - at)))
        else: [q.rr(-150, -60 + 60 * k, 150 - 60 * (k % 2), -30 + 60 * k, 12, WHITE, None, a=.2) for k in range(4)]
    _phone(p, 600, 1110, .84, 2 * math.sin(t * 1.4), inner)
    if not hit: _card(p, 220 + 380 * u, 1290 - 290 * u + 12 * math.sin(t * 3) * (1 - u), 1.15 - .25 * u, -14 * (1 - u))
    else: [p.star(600 + 330 * math.cos(k * .7 + 1) * min(1, .4 + lt - at), 1090 + 380 * math.sin(k * .7 + 1) * min(1, .4 + lt - at), 15 + 7 * math.sin(t * 6 + k), (255, 226, 120), 4) for k in range(9)]

# ------------------------------------------------------------------ concert on the airfield
def _stage(p, x, y, s, t, c, seed, name=None):
    with p.at(x, y, s):
        p.path(spline([(-300, 0), (-290, -250), (-150, -352), (0, -384), (150, -352), (290, -250), (300, 0)]), (34, 28, 60), INK, 8); p.rr(-250, -286, 250, -10, 8, grad(-286, 0, dark(c, .35), light(c, .1)), INK, 6)
        for k in range(5): a = math.radians(90 + 32 * math.sin(t * 1.5 + k * 1.3 + seed)); q = -200 + 100 * k; p.c.drawPath(poly([(q, -286), (q + 420 * math.cos(a - .09), -286 + 420 * math.sin(a)), (q + 420 * math.cos(a + .09), -286 + 420 * math.sin(a))]), p.paint(light(NEON[(k + seed) % 5], .3), .45, mode="Screen", blur=7))
        for q in (-1, 1): p.rr(q * 272 - 30, -270, q * 272 + 30, -10, 6, (26, 24, 38), INK, 5); [p.ell(q * 272, -240 + 46 * k, 17, None, (76, 70, 98), INK, 4) for k in range(5)]
        p.rr(-310, -10, 310, 34, 5, (54, 46, 84), INK, 6)
        if name: p.text(0, -330, name, 54, WHITE, max_w=260)

def aeroport(p, lt, dur, v, t, first):
    """Open-air stage on the old airfield, a retired plane next to it, a sea of people. mode "" · "duel": two stages, two crowds, the friend in the middle can't decide (at: second it turns into panic); a / b: short stage labels · dies: list of [second, text] boards that pop up one after the other."""
    m = v.get("mode", ""); sky(p, .28); at = v.get("at", 1.6); beat = abs(math.sin(t * 6.4)); [p.rr(0, 760 + 60 * k, W, 830 + 60 * k, 0, mix((240, 130, 110), (120, 70, 140), k / 6), None, a=.4, blur=20) for k in range(6)]
    p.rr(-20, 1060, W + 20, 1190, 0, (92, 80, 118), INK, 5); [p.rr(18 + 54 * k, 1088, 46 + 54 * k, 1160, 0, (255, 214, 130) if (k * 7) % 3 else (60, 54, 88), INK, 3) for k in range(20)]; p.rr(440, 1010, 640, 1190, 0, (108, 94, 134), INK, 5) if m != "duel" else None
    p.rr(-20, 1186, W + 20, H, 0, grad(1186, H, (74, 92, 84), (24, 26, 44)), INK, 5); p.poly([(470, 1186), (610, 1186), (1000, H), (80, H)], (84, 82, 102), INK, 5); [p.poly([(535 - 2 * k, 1220 + 90 * k), (545 + 2 * k, 1220 + 90 * k), (549 + 4 * k, 1262 + 96 * k), (531 - 4 * k, 1262 + 96 * k)], WHITE, None, a=.85) for k in range(5)]
    if m == "duel":
        _stage(p, 235, 1290, .72, t, (220, 70, 130), 0, v.get("a")); _stage(p, 845, 1290, .72, t + 1, (60, 130, 230), 2, v.get("b"))
        crowd(p, [50, 170, 300, 400], 1430, t, .56, seed=3, party=True); crowd(p, [690, 800, 910, 1030], 1430, t + .3, .56, seed=8, party=True)
        z = lt >= at; shadow(p, 540, 1560, 90); person(p, 540, 1560, 1.24, seed=13, t=t, arms=(72, 72) if z else (8, 8), face="o" if z else "flat", eyes_="shock" if z else "open", look=(math.sin(t * (9 if z else 3)), 0), glasses=False); sweat(p, 540, 1120, t) if z else None
    else:
        c = (214, 220, 232); p.path(spline([(700, 1236), (740, 1196), (980, 1180), (1140, 1190), (1140, 1262), (760, 1262)], True), c, INK, 6); [p.ell(790 + 34 * k, 1212, 7, None, (90, 130, 190), INK, 3) for k in range(9)]; p.poly([(900, 1236), (1010, 1300), (1060, 1300), (990, 1236)], dark(c, .15), INK, 5)
        _stage(p, 400, 1330, 1.06, t, (200, 70, 150), 1); person(p, 400, 1330 - 10 * beat, .62, seed=9, t=t, arms=(50, 78), face="open", eyes_="happy", glasses=False)
        crowd(p, [40, 150, 270, 390, 510, 630, 750, 870, 990], 1500, t, .72, seed=6, party=True); decor.heads(p, t, 1700)
        if lt > at: [firework(p, x, y, lt - at - .2 * k, 170, k, 1.6) for k, (x, y) in enumerate(((180, 560), (820, 520), (520, 640))) if lt - at > .2 * k]
    for k, (a, txt) in enumerate(v.get("dies", [])): board(p, 540, 930 + 0 * k, txt, 1.0, (CAB[1], CAB[2], CAB[0], CAB[4])[k % 4], INK, pop(lt, a) if (k + 1 >= len(v["dies"]) or lt < v["dies"][k + 1][0]) else 0, rot=(-4, 3)[k % 2])

# ------------------------------------------------------------------ the altar under its sheet
@functools.lru_cache(2)
def _hall():
    """A bright museum hall with a glass roof, 1080 x 1920."""
    def d(p):
        p.rr(0, 0, W, H, 0, grad(0, H, (206, 220, 232), (226, 212, 196)), None); [p.rr(20 + 178 * k, 60, 184 + 178 * k, 560, 4, grad(60, 560, (150, 200, 236), (226, 242, 250)), (150, 156, 176), 8) for k in range(6)]; [p.line([(0, y), (W, y)], (150, 156, 176), 7) for y in (180, 310, 440)]
        p.rr(-20, 556, W + 20, 600, 0, (238, 228, 214), (150, 134, 130), 6); p.rr(-20, 1290, W + 20, H, 0, grad(1290, H, (196, 180, 172), (92, 78, 98)), (110, 94, 104), 6)
        for k in range(-8, 9): p.line([(540 + 100 * k, 1294), (540 + 250 * k, H)], (150, 134, 136), 4, .7)
        [p.line([(0, y), (W, y)], (150, 134, 136), 4, .7) for y in (1340, 1420, 1540, 1720)]
    return layer(W, H, d)
@functools.lru_cache(2)
def _altar():
    """Stairs between two wings with a frieze, a row of columns on top, 1000 x 640 (drawn after the museum's reconstruction)."""
    c = (236, 224, 206); o = (140, 118, 112)
    def d(p):
        p.rr(30, 40, 970, 84, 3, light(c, .3), o, 5); p.rr(50, 84, 950, 330, 0, (176, 160, 160), o, 5)
        for k in range(15): x = 66 + 61 * k; p.rr(x - 13, 100, x + 13, 322, 2, grad(x - 13, x + 13, light(c, .4), dark(c, .16), x=True), o, 4); p.rr(x - 21, 84, x + 21, 104, 5, c, o, 4); p.rr(x - 19, 316, x + 19, 332, 2, c, o, 4)
        for x0, x1 in ((0, 300), (700, 1000)):
            p.rr(x0, 330, x1, 640, 0, grad(330, 640, light(c, .1), dark(c, .14)), o, 6); p.rr(x0 - 6, 326, x1 + 6, 352, 3, light(c, .35), o, 5); p.rr(x0, 372, x1, 540, 0, (190, 172, 164), o, 5); r = _seed(int(x0) + 3)
            for k in range(5):                                                 # figures of the frieze: gods and giants in relief
                x = x0 + 34 + 58 * k; a = -20 + 60 * r.random(); p.limb([(x - 4, 530), (x + 10, 496), (x, 462)], c, 17, o, 3.5); p.limb([(x + 20, 530), (x + 14, 494), (x, 462)], c, 17, o, 3.5); p.limb([(x, 470), (x + 5, 426)], c, 29, o, 3.5); p.limb([(x + 4, 432), (x + 34, 420 - a * .5), (x + 48, 398 - a * .3)], c, 12, o, 3.5); p.limb([(x + 2, 434), (x - 24, 448), (x - 26, 414)], c, 12, o, 3.5); p.ell(x + 8, 400, 13, 15, light(c, .15), o, 3.5)
            p.rr(x0 - 4, 540, x1 + 4, 562, 0, light(c, .25), o, 5); [p.line([(x0, y), (x1, y)], o, 3, .5) for y in (590, 616)]
        for k in range(13): y = 332 + 24 * k; p.rr(300, y, 700, y + 24, 0, light(c, .32 - .02 * k), o, 3.5)
    return layer(1006, 644, d)
def altar(p, lt, dur, v, t, first):
    """The Pergamon Altar in its hall. at: second when the dust sheet drops · nus True: no sheet at all · tag: text of a sign that pops up at `tag_at`."""
    at = v.get("at", 1.5); bare = v.get("nus"); p.image(_hall()); a, b = 40, 730
    for k in range(4): p.poly([(100 + 260 * k, 60), (220 + 260 * k, 60), (60 + 260 * k, 1400), (-140 + 260 * k, 1400)], WHITE, None, a=.13, blur=16)
    p.rr(20, 1356, 1060, 1392, 0, (0, 0, 0), None, a=.3, blur=14); p.image(_altar(), a, b); u = 1 if bare else smooth(prog(lt, at, .75))
    if u < 1:
        y = 700 * u; w = 9 * math.sin(t * 2.4); P = [(20, 790 + y), (60, 742 + y), (300, 736 + y + w), (540, 748 + y), (780, 736 + y - w), (1020, 742 + y), (1062, 790 + y), (1070, 1400), (820, 1412), (540, 1400), (260, 1412), (10, 1400)]
        with inside(p, poly([(0, 0), (W, 0), (W, 1420), (0, 1420)])):
            S = spline(P, True); p.path(S, grad(740 + y, 1410, (214, 222, 240), (150, 156, 190)), (92, 92, 130), 8)
            with inside(p, S): [p.curve([(60 + 88 * k, 730 + y), (76 + 88 * k + 14 * math.sin(t * 1.6 + k), 1060), (50 + 88 * k, 1410)], None, (120, 126, 166), 12, .5) for k in range(12)]
        if u > 0: [p.ell(90 + 100 * k, 1390, 70 + 60 * u, 40 + 30 * u, (236, 230, 226), None, a=.7 * (1 - u), blur=14) for k in range(10)]
    z = u > .4; e = [(170, 7), (380, 18), (900, 11)]
    for k, (x, sd) in enumerate(e): shadow(p, x, 1590, 80); person(p, x, 1590, 1.06, seed=sd, t=t + k, arms=(70, 74) if z else (-50, 20), face="open" if z else "flat", eyes_=("happy" if k % 2 else "shock") if z else "open", look=(0, -1), flip=k == 2, hold=phone if z and k == 0 else None)
    if v.get("tag"): board(p, 540, 960, v["tag"], 1.1, (255, 206, 60), INK, pop(lt, v.get("tag_at", 1.5)), rot=-3)

SETS = {"roda": roda, "patinet": patinet, "got": got, "peixera": peixera, "dni": dni, "aeroport": aeroport, "altar": altar}
def _ev(name, dflt=1.6): return lambda v, d, f: [(v.get("at", dflt), name)]
EVENTS = {"roda": lambda v, d, f: [] if v.get("mode") else [(v.get("at", 1.5), "whoosh"), (v.get("at", 1.5) + .5, "pop")], "patinet": lambda v, d, f: [(v.get("at", 1.6), "whoosh" if v.get("mode") == "fletxa" else "thud")],
          "got": lambda v, d, f: [(v.get("at", 1.6), {"olla": "thud", "tassa": "cash", "brut": "boing"}.get(v.get("mode", "olla"), "pop"))], "peixera": lambda v, d, f: [(v.get("at", .5), "whoosh")] + ([(v.get("tag_at", 1.5), "pop")] if v.get("tag") else []),
          "dni": lambda v, d, f: [(v.get("no", 1.2), "boing"), (v.get("ok", 2.4), "pop")] if v.get("mode") == "policia" else ([(v.get("at", 1.5) + .16 * k, "clack") for k in range(6)] if v.get("mode") == "pin" else [(v.get("at", 1.5), "pop")]),
          "aeroport": lambda v, d, f: [(v.get("at", 1.6), "boing" if v.get("mode") == "duel" else "pop")] + [(a, "clack") for a, _ in v.get("dies", [])], "altar": lambda v, d, f: ([] if v.get("nus") else [(v.get("at", 1.5), "whoosh")]) + ([(v.get("tag_at", 1.5), "pop")] if v.get("tag") else [])}
