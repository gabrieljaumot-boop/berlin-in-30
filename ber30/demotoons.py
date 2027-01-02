"""Drawn march scenes (NYE demos, 29 Dec 2026). Neutral on purpose: calm people from every corner, blank placards, no slogans, no symbols, no party colours."""
import functools, math
from .common import W, H, clamp, ease_out, ease_back, prog
from .toonkit import *
from .toonparts import *
from . import decor, kiez

def placard(c, w=62):
    """Blank cardboard sign on a stick, held in the hand."""
    def d(q, x, y): q.line([(x, y + 26), (x, y - 150)], (150, 108, 76), 9); q.rr(x - w, y - 246, x + w, y - 146, 5, c, ol(c), 5); [q.line([(x - w + 18, y - 222 + 24 * k), (x + w - (18 if k < 2 else 50), y - 222 + 24 * k)], dark(c, .22), 7, .55) for k in range(3)]
    return d
def lantern(q, x, y): q.line([(x, y), (x, y - 40)], (90, 80, 90), 5); q.rr(x - 18, y - 92, x + 18, y - 40, 8, (255, 206, 110), (120, 80, 60), 4); q.glow(x, y - 66, 130, (255, 196, 100), .55)
CARD = [(236, 214, 170), (246, 244, 236), (240, 196, 150), (222, 226, 238)]

def marxa(p, lt, dur, v, t, first):
    """A calm march past old houses at night. mode "marxa": people with blank signs walk by · "relleu": the clock reaches 22:00 at `at`; the first march leaves on the right, the second comes in from the left."""
    m = v.get("mode", "marxa"); at = v.get("at", 1.4); sky(p, 0); p.image(kiez.facana(0.0, 1), 0, 260); ground(p, 1236)
    for x in (150, 930): p.line([(x, 1250), (x, 830)], (44, 42, 62), 15); decor.lamp(p, x, 830, (255, 196, 110), t)
    def row(xs, y, s, seed, cc=0):
        for k, x in enumerate(xs):
            if -160 < x < W + 160:
                shadow(p, x, y, 62 * s); h = (placard(CARD[(k + cc) % 4]) if k % 2 == 0 else lantern if k % 4 == 1 else None)
                person(p, x, y, s, seed=seed + k * 7, t=t + k * .37, walk=.7, arms=(-58, 58 if h else -50), face=("smile", "open", "smile")[k % 3], look=(.5, 0), hold=h, cut=("jacket", "stripes", "knit")[k % 3])
    step = 62 * lt
    if m == "relleu":
        out = 780 * ease_out(prog(lt, at - .5, 1.5)); inn = 900 * (1 - ease_out(prog(lt, at + .1, 1.5)))
        row([330 + 190 * k + out + step for k in range(5)], 1350, .86, 2); row([k * 190 - 330 - inn + step * .6 for k in range(4)], 1430, 1.02, 23, 1)
        clock(p, 620, 960, 112, 20.6 + 1.4 * ease_out(prog(lt, .1, max(.4, at - .1)))); board(p, 620, 1124, "22:00", .86, (255, 206, 60), INK, pop(lt, at))
    else:
        row([-150 + 172 * k + step * .7 for k in range(8)], 1330, .82, 5); row([-120 + 214 * k + step for k in range(7)], 1430, 1.06, 31, 1)

SETS = {"marxa": marxa}
EVENTS = {"marxa": lambda v, d, f: [(v.get("at", 1.4), "clack")] if v.get("mode") == "relleu" else []}

SILVER, BLAU = (206, 212, 222), (28, 92, 190)
def polizeibus(p, x, y, s=1.0, t=0.0, ph=0.0):
    """Berlin police van seen from the side, front on the right, wheels at y (drawn from the photo Polizei Berlin 02)."""
    glass = grad(-330, -200, (120, 146, 190), (46, 58, 92)); on = .5 + .5 * math.sin((t * 2.1 + ph) * 2 * math.pi)
    with p.at(x, y, s):
        p.rr(-370, -14, 400, 22, 18, (0, 0, 0), None, a=.45, blur=12)
        body = spline([(-360, -40), (-362, -330), (-340, -372), (-280, -384), (190, -384), (238, -366), (300, -226), (378, -196), (396, -150), (398, -46), (380, -30), (-340, -30)], True)
        p.path(body, grad(-384, -30, (238, 241, 246), SILVER, (150, 158, 176)), INK, 8)
        with inside(p, body):
            p.rr(-380, -196, 420, -92, 0, grad(-196, -92, (44, 118, 220), BLAU), None); p.line([(-380, -199), (420, -199)], WHITE, 7); p.line([(-380, -89), (420, -89)], WHITE, 7)
            p.rr(-380, -62, 420, -26, 0, (54, 58, 74), None)
        for a, b in ((-330, -214), (-200, -84), (-70, 40)): p.rr(a, -336, b, -222, 12, glass, INK, 6); p.poly([(a + 18, -232), (a + 52, -326), (a + 74, -326), (a + 40, -232)], WHITE, None, a=.22)
        p.poly([(64, -336), (186, -336), (208, -322), (256, -222), (64, -222)], glass, INK, 6); p.poly([(100, -232), (134, -326), (158, -326), (124, -232)], WHITE, None, a=.22)
        for q in (52, 270): p.line([(q, -330 if q < 100 else -200), (q, -40)], (90, 98, 120), 4)
        p.rr(78, -186, 116, -174, 6, (30, 34, 50), None); p.text(-150, -144, "POLIZEI", 86, WHITE); p.rr(262, -262, 292, -206, 8, (30, 34, 50), INK, 4)
        p.rr(350, -166, 394, -120, 10, (255, 238, 180), INK, 5); p.rr(-364, -166, -346, -108, 5, (226, 54, 50), INK, 4); p.rr(366, -76, 410, -36, 9, (54, 58, 74), INK, 5)
        for q in (-226, 250): p.ell(q, -22, 66, None, (26, 26, 38), INK, 6); p.ell(q, -22, 35, None, (166, 172, 188), (70, 76, 96), 5); [p.ell(q + 21 * math.cos(k * 1.257), -22 + 21 * math.sin(k * 1.257), 5, None, (70, 76, 96), None) for k in range(5)]
        for q in (-230, 120): p.rr(q - 34, -424, q + 34, -382, 14, mix((22, 70, 190), (150, 214, 255), on), INK, 6); p.glow(q, -406, 90 + 190 * on, (60, 130, 255), .35 + .5 * on)
        p.poly([(396, -150), (900, -230), (900, 20), (396, -116)], (255, 236, 170), None, a=.16, blur=14)

def patrulla(p, lt, dur, v, t, first):
    """Quiet night street with two police vans, blue lights turning (no people, no fight on purpose)."""
    sky(p, 0); p.image(decor.house_front(0.0), 0, 260); ground(p, 1236)
    u = ease_out(prog(lt, 0, 1.1)); b = .5 + .5 * math.sin(t * 2.1 * 2 * math.pi)
    p.rr(0, 260, W, 1240, 0, (40, 90, 255), None, a=.05 + .13 * b); p.line([(955, 1250), (955, 830)], (44, 42, 62), 15); decor.lamp(p, 955, 830, (255, 196, 110), t)
    polizeibus(p, 720 - 240 * (1 - u), 1300, .74, t, .5); polizeibus(p, 400 - 700 * (1 - u), 1440, 1.0, t)
    for k in range(5): p.ell(200 + 180 * k, 1500 + 14 * (k % 2), 120, 9, (90, 150, 255), None, a=.10 + .22 * b, blur=6)

SETS["patrulla"] = patrulla
