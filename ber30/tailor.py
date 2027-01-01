"""The sewing kit for Bärli's clothes: small parts shared by wardrobe.py and costumes.py.
Units: 100 = his body width, origin = middle of the hairline (T). Body = ellipse (0, 80) 43 x 30, the chin hides everything above y ~66. Legs at x +-19, y 100-130, shoes y 126-139.
Shoulders (+-35, 78). Head = ellipse (0, 30.5) 47 x 37.5, ears (+-33, 2) r 14, eyes (+-19, 29)."""
import math, random
import skia
from .toonkit import WHITE, RED, mix, dark, light, inside, grad, rgba, poly, soft, spline
from .faces import P, INK, FUR, FUR_D, GOLD, MUZ

SILVER = (196, 202, 216); BLACK = (30, 30, 38); DENIM = (72, 98, 140); LEATHER = (122, 78, 46); CREAMY = (246, 236, 214); BURGUNDY = (140, 34, 56); STEEL = (120, 128, 146)
BODY = skia.Path().addOval(skia.Rect.MakeLTRB(-42.3, 50.7, 42.3, 109.3))
HEAD = skia.Path().addOval(skia.Rect.MakeLTRB(-47, -7, 47, 68))
def oval(x, y, rx, ry): return skia.Path().addOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry))
def shape(*cmds):
    """("M", x, y), ("L", x, y), ("Q", ...), ("C", ...) -> closed path"""
    d = skia.Path()
    for c, *v in cmds: getattr(d, {"M": "moveTo", "L": "lineTo", "Q": "quadTo", "C": "cubicTo"}[c])(*v)
    d.close(); return d
def half(y):
    """Half the body's width at height y."""
    v = 1 - ((y - 80) / 30) ** 2; return 43 * math.sqrt(v) if v > 0 else 0

# ---- below the belt
def trousers(p, col, stripe=None, long=1.0, wide=0.0, hem=None, rip=False):
    """long 1 = to the shoe, .45 = shorts. Drawn over the legs."""
    y1 = 100 + 29 * long
    for sd in (-1, 1):
        x = 19 * sd; a, b = 9.8, 9.8 + wide; d = shape(("M", x - a, 98), ("L", x + a, 98), ("L", x + b, y1), ("Q", x, y1 + 1.6, x - b, y1)); p.path(d, col)
        with inside(p, d):
            p.rr(x + 3.4, 96, x + 16, 134, 0, dark(col, .5), None, a=.35)
            if stripe: p.rr(x + sd * 5.6, 96, x + sd * 8.4, 134, 0, stripe, None)
            if hem: p.rr(x - 20, y1 - 3.6, x + 20, y1 + 4, 0, hem, INK, w=1)
            if rip: p.ell(x - 1, 117, 4.2, 2.3, FUR_D, WHITE, w=.9); p.line([(x - 4, 117), (x + 3, 117.6)], WHITE, .8)
        p.path(d, None)
def waist(p, col, y=96, belt=None, buckle=GOLD):
    """The trousers on the round body (clipped part)."""
    p.poly([(-50, y + 2.4), (-25, y + .6), (0, y), (25, y + .6), (50, y + 2.4), (50, 120), (-50, 120)], col, INK, w=1.2)
    if belt: p.curve([(-50, y + 4.4), (-25, y + 2.6), (0, y + 2), (25, y + 2.6), (50, y + 4.4)], None, INK, 6.4); p.curve([(-50, y + 4.4), (-25, y + 2.6), (0, y + 2), (25, y + 2.6), (50, y + 4.4)], None, belt, 4.4); buckle and p.rr(-4.2, y - 1.4, 4.2, y + 5.6, 1, buckle, w=1); buckle and p.rr(-1.9, y + .4, 1.9, y + 3.8, .6, belt, None)
def shoes(p, col=RED, sole=WHITE, kind="sneaker", lace=None):
    for sd in (-1, 1):
        x = 22 * sd
        if kind == "boot":
            p.rr(x - 11 - sd * 1, 118, x + 9 - sd * 1, 134, 3, col); p.rr(x - 11.6, 126, x + 11.6, 137.4, 5.5, col); p.rr(x - 11.1 - sd, 117, x + 9.1 - sd, 121.5, 2, light(col, .22), w=1.1); p.rr(x - 12.2, 134.6, x + 12.2, 139, 1.6, sole)
        elif kind == "clog": p.path(shape(("M", x - sd * 11, 138), ("L", x - sd * 11, 128), ("Q", x, 125, x + sd * 9, 131), ("Q", x + sd * 15, 134, x + sd * 14, 138)), col); p.ell(x - sd * 1.5, 128.6, 6, 1.8, dark(col, .4), None)
        elif kind == "slipper": p.rr(x - 12, 127, x + 12, 138.6, 6, col); [p.ell(x + q * 4.6 - 1, 128.5 + .4 * abs(q), 3, None, light(col, .25), None) for q in (-2, -1, 0, 1, 2)]; 
        elif kind == "skate": p.rr(x - 11, 119, x + 9, 133, 4, col); p.rr(x - 11.6, 126, x + 11.6, 134, 4, col); [p.line([(x - 3, 121 + 3.4 * j), (x + 4, 122.4 + 3.4 * j)], WHITE, 1.3) for j in range(3)]; p.line([(x - 8, 134), (x - 8, 137)], STEEL, 2); p.line([(x + 8, 134), (x + 8, 137)], STEEL, 2); p.line([(x - 12, 137.6), (x + 12, 137.6), (x + 14, 136)], INK, 3.2); p.line([(x - 12, 137.6), (x + 12, 137.6), (x + 14, 136)], SILVER, 1.6)
        elif kind == "roller": p.rr(x - 11, 117, x + 9, 132, 4, col); p.rr(x - 11.6, 124, x + 11.6, 133, 4, col); p.rr(x - 11, 131.6, x + 11, 134, 1, sole, w=1); [p.ell(x + q, 136.4, 3.1, None, lace or GOLD, w=1.1) for q in (-7.5, 7.5)]
        elif kind == "fin": p.path(shape(("M", x - sd * 9, 128), ("L", x + sd * 4, 126), ("L", x + sd * 22, 136.5), ("Q", x + sd * 15, 141, x - sd * 9, 138.6)), col); [p.line([(x + sd * 2, 129.5 + j * 2.6), (x + sd * 15, 135.6 + j * 1.2)], dark(col, .35), 1.1) for j in range(3)]
        elif kind == "paw": p.rr(x - 11.5, 126, x + 11.5, 138.8, 6, col); [p.ell(x + q, 134.5, 1.9, 2.4, dark(col, .5) if sole is None else sole, None) for q in (-5.4, 0, 5.4)]
        elif kind == "dress": p.rr(x - 11.5, 127.5, x + 11.5, 138, 5.2, col); p.rr(x - 11.8, 136, x + 11.8, 139, 1, dark(col, .5), w=1); p.ell(x - 4, 130.5, 3.6, 1.1, WHITE, None, a=.55)
        else:
            p.rr(x - 11.2, 126, x + 11.2, 138, 5.6, col); p.rr(x - 11.9, 135.5, x + 11.9, 139, 2.4, sole, w=1); p.ell(x - 4.4, 129.3, 2.6, 1.3, light(col, .6), None)
            if lace: [p.line([(x - 2, 128.4 + 2.5 * j), (x + 3.4, 129.2 + 2.5 * j)], lace, 1.2) for j in range(3)]
def socks(p, col, y=117, stripe=None):
    for sd in (-1, 1): p.rr(19 * sd - 9.6, y, 19 * sd + 9.6, 130, 2, col, w=1.2); stripe and [p.line([(19 * sd - 8.6, y + 3 + 3.4 * j), (19 * sd + 8.6, y + 3 + 3.4 * j)], stripe, 1.7) for j in range(2)]
# ---- on the body (clipped)
def stripes(p, col, ys, w=3.0, bow=2.5): [p.curve([(-46, y - bow), (-22, y + bow * .2), (0, y + bow * .6), (22, y + bow * .2), (46, y - bow)], None, col, w) for y in ys]
def checks(p, col, step=8, w=3.2, a=.55, rot=0):
    p.c.save(); p.c.rotate(rot, 0, 80) if rot else None; [p.line([(x, 45), (x, 115)], col, w, a) for x in range(-64, 65, step)]; [p.line([(-64, y), (64, y)], col, w, a) for y in range(40, 130, step)]; p.c.restore()
def dots(p, col, step=9, r=1.5): [p.ell(x + (step / 2 if j % 2 else 0), y, r, None, col, None) for j, y in enumerate(range(54, 112, max(2, int(step * .72)))) for x in range(-45, 46, step)]
def buttons(p, col, x=0, ys=(76, 84, 92), r=1.8): [(p.ell(x, y, r, None, col, w=.9), p.ell(x - r * .3, y - r * .3, r * .28, None, WHITE, None, a=.8)) for y in ys]
def zipper(p, x=0, col=SILVER, y0=60, y1=112): p.line([(x, y0), (x, y1)], INK, 2.8); p.line([(x, y0), (x, y1)], col, 1.5); p.rr(x - 1.4, 73, x + 1.4, 78, .8, col, w=.8)
def opening(p, col, w=11, y1=112, top=66):
    """What shows between the two halves of an open jacket."""
    p.poly([(-w - 3, top - 8), (w + 3, top - 8), (w, 86), (w * .8, y1), (-w * .8, y1), (-w, 86)], col, INK, w=1.2)
def vee(p, col, w=14, y=91): p.poly([(-w, 62), (w, 62), (0, y)], col, INK, w=1.2)
def lapels(p, col, w=12, y=92, W=21): [p.poly([(sd * (w - 1), 62), (sd * W, 65), (sd * (W - 1), 76), (sd * (W - 5), 77), (sd * (W - 4), 80), (0, y)], col, w=1.2) for sd in (-1, 1)]
def pocket(p, x, y, w=9, h=8, col=None, flap=None): p.rr(x - w / 2, y, x + w / 2, y + h, 1.5, col, w=1.1); flap and p.rr(x - w / 2 - .5, y - .5, x + w / 2 + .5, y + 2.4, 1, flap, w=1)
def apron(p, col, w=24, y=75, tie=None):
    """Bib + skirt."""
    p.path(shape(("M", -w * .62, y), ("L", w * .62, y), ("Q", w * .8, 86, w * 1.5, 89), ("L", w * 1.55, 114), ("L", -w * 1.55, 114), ("L", -w * 1.5, 89), ("Q", -w * .8, 86, -w * .62, y)), col, w=1.3)
    [p.line([(sd * w * .56, y), (sd * w * .8, 62)], INK, 4.2) or p.line([(sd * w * .56, y), (sd * w * .8, 62)], tie or col, 2.6) for sd in (-1, 1)]
def dungarees(p, col, y=80, button=GOLD):
    p.path(shape(("M", -17, y), ("L", 17, y), ("Q", 19, 92, 46, 94), ("L", 46, 114), ("L", -46, 114), ("L", -46, 94), ("Q", -19, 92, -17, y)), col, w=1.3)
    for sd in (-1, 1): p.line([(sd * 14, y + 2), (sd * 23, 60)], INK, 7); p.line([(sd * 14, y + 2), (sd * 23, 60)], col, 4.8); p.ell(sd * 14, y + 3, 2.4, None, button, w=1)
    p.path(shape(("M", -8, y + 5), ("L", 8, y + 5), ("L", 8, y + 14), ("Q", 0, y + 17, -8, y + 14)), light(col, .12), w=1.1); p.line([(-7, y + 7.4), (7, y + 7.4)], light(col, .5), .8)
def flower(p, x, y, r, col, mid=GOLD, n=5, w=.9): [p.ell(x + r * math.cos(k * 2 * math.pi / n), y + r * math.sin(k * 2 * math.pi / n), r * .68, None, col, w=w) for k in range(n)]; p.ell(x, y, r * .55, None, mid, w=w * .8)
def spot(p, x, y, t, size, col=WHITE, out=INK): p.text(x, y, t, size, col, out=out, ow=size * .16) if out else None; p.text(x, y, t, size, col)
# ---- under the chin (drawn over the head's lower edge)
def collar(p, col, w=15, d=8):
    for sd in (-1, 1): p.poly([(0, 70), (sd * w, 65.5), (sd * (w - 3), 65.5 + d + 2), (sd * 4, 65.5 + d)], col, w=1.2)
def tie(p, col, y=71, L=22, stripe=None):
    d = poly([(-2.6, y + 3), (2.6, y + 3), (4.6, y + L - 4), (0, y + L), (-4.6, y + L - 4)]); p.path(d, col, w=1.2)
    if stripe:
        with inside(p, d): [p.line([(-8, y + 6 + 5 * j), (8, y + 1 + 5 * j)], stripe, 1.6) for j in range(6)]
        p.path(d, None, w=1.2)
    p.poly([(-3.6, y - 1.5), (3.6, y - 1.5), (2.4, y + 3.6), (-2.4, y + 3.6)], col, w=1.2)
def bowtie(p, col, y=70.5, k=1.0): [p.path(shape(("M", 0, y), ("Q", sd * 6 * k, y - 7 * k, sd * 12 * k, y - 5.4 * k), ("Q", sd * 13.5 * k, y, sd * 12 * k, y + 5.4 * k), ("Q", sd * 6 * k, y + 7 * k, 0, y)), col, w=1.2) for sd in (-1, 1)]; p.rr(-2.6 * k, y - 3 * k, 2.6 * k, y + 3 * k, 1.4, dark(col, .2), w=1.1)
def scarf(p, col, stripe=None, tail=(13, 24), side=1):
    x0, x1 = tail; d = shape(("M", x0 * side, 70), ("L", x1 * side, 70), ("L", (x1 + 3) * side, 92), ("L", (x0 + 2) * side, 93)); p.path(d, col)
    if stripe:
        with inside(p, d): [p.line([(0, 78 + 6 * j), (side * 32, 77 + 6 * j)], stripe, 2.4) for j in range(3)]
    [p.line([(side * (x0 + 3 + 3 * j), 92.4), (side * (x0 + 3.4 + 3 * j), 95.4)], col, 1.5) for j in range(4)]
    d = skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-34, 62.5, 34, 74), 5.6, 5.6)); p.path(d, col)
    if stripe:
        with inside(p, d): [p.line([(x, 60), (x + 3, 76)], stripe, 3) for x in range(-32, 34, 11)]
    p.path(d, None)
def chain(p, col=GOLD, w=20, y=67, drop=17, link=1.9, n=13):
    for k in range(n): a = math.pi * (.04 + .92 * k / (n - 1)); p.ell(-w * math.cos(a), y + drop * math.sin(a), link, None, None, INK, 2.2); p.ell(-w * math.cos(a), y + drop * math.sin(a), link, None, None, col, 1.3)
def rim(p, col, w=30, h=11, y=66, t=3.0): p.arc(0, y, w, h, 14, 166, INK, t + 2); p.arc(0, y, w, h, 14, 166, col, t)
# ---- on the face (moves with it)
def glasses(p, col, lens=None, r=11.5, kind="round", w=2.2, a=.75):
    for sd in (-1, 1):
        x = 19 * sd
        d = oval(x, 29, r, r) if kind == "round" else poly([(x - sd * 11.5, 23), (x + sd * 15, 18), (x + sd * 11, 34), (x - sd * 7, 36)]) if kind == "cat" else skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 12, 21.5, x + 12, 36.5), 4, 4))
        if kind == "star": d = poly([(x + (14.5 if k % 2 == 0 else 7.4) * math.sin(k * math.pi / 5), 29.5 - (14.5 if k % 2 == 0 else 7.4) * math.cos(k * math.pi / 5)) for k in range(10)])
        if lens is not None: p.path(d, lens, None, a=a); p.line([(x - 6, 31), (x - 1, 24.5)], WHITE, 1.8, .55)
        p.path(d, None, INK, w=w + 1.4); p.path(d, None, col, w=w)
    p.arc(0, 29, 19 - r + .8, 4, 200, 340, INK, w + 1); p.arc(0, 29, 19 - r + .8, 4, 200, 340, col, w)
def moustache(p, col=(70, 44, 30), k=1.0, curl=False): [p.path(shape(("M", 0, 46.6), ("C", sd * 5 * k, 44.4, sd * 11 * k, 47, sd * 16 * k, 44.5 if curl else 50.5), ("C", sd * 15 * k, 52, sd * 6 * k, 54, 0, 49.6)), col, w=1.1) for sd in (-1, 1)]
# ---- hats
def dome(p, col, w=44, top=-36, base=6, out=INK): d = shape(("M", -w, base), ("C", -w, top * .9 + base * .1, -w * .55, top, 0, top), ("C", w * .55, top, w, top * .9 + base * .1, w, base)); p.path(d, col, out); return d
def brim(p, col, w=60, h=7, y=5): p.ell(0, y, w, h, col)
def band(p, col, w=46, y0=-3, y1=7, bow=3.5, out=INK): d = shape(("M", -w, y0), ("Q", 0, y0 + bow, w, y0), ("L", w, y1), ("Q", 0, y1 + bow, -w, y1)); p.path(d, col, out); return d
def headband(p, col, stripe=None):
    d = shape(("M", -44.5, 7), ("Q", 0, 1, 44.5, 7), ("L", 46.4, 15), ("Q", 0, 9, -46.4, 15)); p.path(d, col)
    if stripe:
        with inside(p, d): p.curve([(-47, 11), (0, 5), (47, 11)], None, stripe, 2.4)
        p.path(d, None)
def snapback(p, col, peak=None, badge=None, side=0):
    """Baseball cap, peak towards us."""
    dome(p, col, 42, -30, 4); [p.curve([(sd * 2, -29.5), (sd * 21, -18), (sd * 23, 2)], None, dark(col, .3), 1.1) for sd in (-1, 1)]; p.ell(0, -30, 3, 1.6, dark(col, .2), w=1)
    badge and badge(p); p.path(shape(("M", -35, 1), ("Q", 0, -6, 35, 1), ("Q", 40, 10, 30, 11), ("Q", 0, 3, -30, 11), ("Q", -40, 10, -35, 1)), peak or dark(col, .22))
def hood(p, col, inner=None, ears=None):
    """Hood of a onesie: his face looks out. ears(p) is drawn on top."""
    d = skia.Path(); d.addOval(skia.Rect.MakeLTRB(-54.5, -17, 54.5, 74)); d.addOval(skia.Rect.MakeLTRB(-40.5, 4.5, 40.5, 66)); d.setFillType(skia.PathFillType.kEvenOdd)
    ears and ears(p, 0); p.path(d, col, None); q = oval(0, 28.5, 54.5, 45.5)
    with inside(p, d): p.ell(13, 20, 56, 54, None, dark(col, .4), 9, a=.22); inner and p.ell(0, 35.2, 41.5, 32, None, inner, 5)
    p.path(q, None, w=1.7); p.ell(0, 35.2, 40.5, 30.8, None, INK, w=1.5); ears and ears(p, 1)

def paws(p): [p.rr(22 * sd - 11.5, 127, 22 * sd + 11.5, 138.8, 5.8, FUR_D) or [p.ell(22 * sd + q, 135, 1.9, 2.1, (70, 42, 26), None) for q in (-5.2, 0, 5.2)] for sd in (-1, 1)]

def suitlegs(p, col, toe=None): trousers(p, col); shoes(p, col, toe, "paw")

def tail(p, pts, col, rad, tip=None, n=46):
    """A fluffy tail: rad(u) = half its width at u (0 root, 1 tip), tip = (colour, from u)."""
    m = skia.PathMeasure(spline(pts), False); L = m.getLength(); q = [m.getPosTan(L * k / n)[0] for k in range(n + 1)]
    for o in (1, 0):
        for k, z in enumerate(q): u = k / n; p.ell(z.x(), z.y(), rad(u) + 1.5 * o, None, INK if o else (tip[0] if tip and u >= tip[1] else col), None)

def straps(p, col, x=22, y=80): [p.line([(sd * (x + 2), 60), (sd * x, y)], INK, 6.6) or p.line([(sd * (x + 2), 60), (sd * x, y)], col, 4.4) for sd in (-1, 1)]

def shade(p, d, k=.2, dx=9):
    """Soft shadow on the right and the bottom of a costume shape."""
    with inside(p, d): p.c.save(); p.c.translate(-dx, -4); q = skia.Path(d); q.setFillType(skia.PathFillType.kInverseWinding); p.c.drawPath(q, p.paint((60, 20, 40), k)); p.c.restore()

def ear(p, sd, pts, col, inner, k=.55): d = spline([(sd * x, y) for x, y in pts], True); p.path(d, col, w=1.6); mx, my = sum(q[0] for q in pts) / len(pts) * sd, sum(q[1] for q in pts) / len(pts); p.curve([(mx + (sd * x - mx) * k, my + 2 + (y - my) * k) for x, y in pts], inner, None, close=True)
