"""Bärli's second set of expressions (1 Jan 2027, Gabriel: "encara moltes més expressions ... 30 noves com a minim").
Each one is a whole face (eyes, brows, cheeks, mouth) plus a posture (POSTURE: arms, head tilt, trunk lean) and something in the air (effects).
Units: 100 = Bärli's body width; origin = middle of the head, y 0 at the hairline. Eyes sit at (+-19, 29), the muzzle at (0, 49.5), the head is 94 x 75 around (0, 30.5).
Sheet of everything: python -m ber30.wardrobe faces out.jpg"""
import math
import skia
from PIL import Image
from .toonkit import Pen, WHITE, rgba, mix, dark, light, inside, grad, skfont

INK = (30, 26, 40); FUR = (150, 98, 58); FUR_D = (104, 64, 36); MUZ = (222, 182, 136); EYE = (34, 24, 30); RED = (230, 52, 45)
TEAR = (120, 196, 255); TONGUE = (240, 102, 116); MAW = (112, 22, 40); GOLD = (250, 200, 50)

class P(Pen):
    """toonkit's pen with outlines for this small scale."""
    def path(s, d, fill=None, out=INK, w=1.4, a=1.0, blur=0, mode=None): Pen.path(s, d, fill, out, w, a, blur, mode)
    def rr(s, x0, y0, x1, y1, r=0, fill=None, out=INK, w=1.4, a=1.0, blur=0, mode=None): Pen.rr(s, x0, y0, x1, y1, r, fill, out, w, a, blur, mode)
    def ell(s, x, y, rx, ry=None, fill=None, out=INK, w=1.4, a=1.0, blur=0, mode=None): Pen.ell(s, x, y, rx, ry, fill, out, w, a, blur, mode)
    def poly(s, pts, fill=None, out=INK, w=1.4, a=1.0, blur=0, mode=None, close=True): Pen.poly(s, pts, fill, out, w, a, blur, mode, close)
    def curve(s, pts, fill=None, out=INK, w=1.4, a=1.0, close=False, blur=0): Pen.curve(s, pts, fill, out, w, a, close, blur)
    def line(s, pts, col=INK, w=1.4, a=1.0, blur=0): Pen.line(s, pts, col, w, a, blur)
    def limb(s, pts, col, w, out=INK, ow=1.4): Pen.limb(s, pts, col, w, out, ow)
    def arc(s, x, y, rx, ry, a0, a1, col=INK, w=1.4, a=1.0):
        d = skia.Path(); d.addArc(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry), a0, a1 - a0); s.c.drawPath(d, s.paint(col, a, w=w))
    def text(s, x, y, t, size, col=INK, kind="anton", a=1.0, out=None, ow=1.4, max_w=None): return Pen.text(s, x, y, t, size, col, kind, a, out, ow, max_w)

def over(im, cx, T, sx, sy, fn, box=None):
    """Runs fn(pen) in the units above and lays the result over the PIL image im. box = the pixels that can change (faster)."""
    x0, y0, x1, y1 = box or (0, 0, im.width, im.height); x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(im.width, int(x1)), min(im.height, int(y1))
    if x1 <= x0 or y1 <= y0: return im
    s = skia.Surface(x1 - x0, y1 - y0); c = s.getCanvas(); c.clear(0); c.translate(cx - x0, T - y0); c.scale(sx / 100, sy / 100); fn(P(c))
    im.alpha_composite(Image.fromarray(s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)), (x0, y0)); return im

def head_path(): return skia.Path().addOval(skia.Rect.MakeLTRB(-47, -7, 47, 68))

# ------------------------------------------------------------------ parts
class F:
    """Everything a face function needs: f.p pen, f.t time, f.m mouth 0-1 (the voice), f.bl blink, f.look."""
    def __init__(f, p, t, m, bl, look): f.p, f.t, f.m, f.bl, f.look = p, t, m, bl, look
    # eyes
    def eye(f, sd, k=1.0, look=None, lid=0.0, tilt=0.0, low=0.0, dy=0.0, shine=1.0, wet=False, kx=1.0):
        """The big glossy eye. lid 0-1 = the upper lid comes down (tilt > 0: angry, < 0: sad) · low = the lower lid pushes up (smiling eyes)."""
        p = f.p; x, y = 19 * sd, 29 + dy; lk = look or f.look; rx, ry = 8.3 * k * kx, 10.2 * k
        if f.bl > .6: p.arc(x, y + 1, rx, ry * .55, 20, 160, INK, 2.4); return
        ry *= 1 - .9 * f.bl; d = skia.Path().addOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry))
        top = y - ry + 2 * ry * lid; t_ = tilt * sd * rx * 1.25; p.c.save()
        if lid or low:
            q = skia.Path(); b = y + ry - 2 * ry * low
            q.moveTo(x - rx * 1.3, top - (-t_) if 0 else top + t_ * -1); q.lineTo(x + rx * 1.3, top + t_); q.lineTo(x + rx * 1.3, b + (0 if low else 3)); q.quadTo(x, b - ry * .9 * (low > 0) + (0 if low else 3), x - rx * 1.3, b + (0 if low else 3)); q.close(); p.c.clipPath(q, True)
        p.path(d, EYE, None); px, py = x + lk[0] * 2.2, y + lk[1] * 2.2
        with inside(p, d):
            p.ell(px, py + ry * .52, rx * .78, ry * .46, (92, 58, 56), None); p.ell(px, py + ry * .72, rx * .55, ry * .26, (140, 92, 84), None, a=.7)
            if shine:
                p.ell(px + rx * .34, py - ry * .30, rx * .40 * shine, None, WHITE, None); p.ell(px - rx * .34, py + ry * .42, rx * .18 * shine, None, WHITE, None)
                if wet: p.ell(px + rx * .32, py + ry * .55, rx * .15, None, WHITE, None); p.ell(px - rx * .36, py - ry * .36, rx * .13, None, WHITE, None); p.ell(x, y + ry * .98, rx * .95, ry * .34, TEAR, None, a=.75)
        p.c.restore()
        if lid: p.line([(x - rx * 1.12, top - t_ * .86), (x + rx * 1.12, top + t_ * .86)], INK, 2.5)
        if low: p.arc(x, y + ry - 2 * ry * low + ry * .02, rx * .95, ry * .42, 200, 340, INK, 1.8)
    def eyes(f, **k): [f.eye(sd, **k) for sd in (-1, 1)]
    def wide(f, sd, r=10.5, pup=.32, look=None, dx=0, dy=0, ring=0):
        """A white staring eye with a small pupil."""
        p = f.p; x, y = 19 * sd + dx, 29 + dy; lk = look or f.look
        if f.bl > .6: p.arc(x, y + 1, r * .8, r * .5, 20, 160, INK, 2.4); return
        p.ell(x, y, r, None, WHITE, w=1.7); d = skia.Path().addOval(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r))
        with inside(p, d): p.ell(x, y - r * 1.25, r * 1.1, r * .6, (60, 50, 110), None, a=.22)
        q = r * pup; px, py = x + lk[0] * r * .45, y + lk[1] * r * .4; p.ell(px, py, q, None, EYE, None); p.ell(px + q * .35, py - q * .4, q * .34, None, WHITE, None)
        if ring: p.arc(x, y + r * .5, r * 1.15, r * 1.0, 35, 145, dark(FUR, .45), 1.4, a=ring)
    def shut(f, sd, up=True, k=1.0, dy=0, lash=False):
        """^ smiling or a resting closed eye."""
        p = f.p; x, y = 19 * sd, 29 + dy
        if up: p.curve([(x - 9 * k, y + 3.6), (x - 4.6 * k, y - 2.6), (x, y - 4.4), (x + 4.6 * k, y - 2.6), (x + 9 * k, y + 3.6)], None, INK, 2.8)
        else: p.curve([(x - 9 * k, y - .6), (x - 4.6 * k, y + 4), (x, y + 5.3), (x + 4.6 * k, y + 4), (x + 9 * k, y - .6)], None, INK, 2.6)
        if lash: [p.line([(x + sd * q * k, y + (4.3 if q < 6 else 2.2)), (x + sd * (q + 2) * k, y + (7.6 if q < 6 else 5))], INK, 1.4) for q in (3.5, 7.4)]
    def squeeze(f, sd, k=1.0):
        x, y = 19 * sd, 29; f.p.poly([(x + sd * 7 * k, y - 5.5 * k), (x - sd * 5.5 * k, y), (x + sd * 7 * k, y + 5.5 * k)], None, INK, 2.8, close=False)
        f.p.line([(x + sd * 10 * k, y - 1), (x + sd * 12 * k, y - 2)], INK, 1.4); f.p.line([(x + sd * 10 * k, y + 2), (x + sd * 12 * k, y + 3)], INK, 1.4)
    def brow(f, sd, h=0.0, ang=0.0, w=2.9, bow=1.6, L=8.5, dx=0):
        """h up, ang > 0 = the inner end goes down (angry), < 0 = up (worried)."""
        x, y = 19 * sd + dx, 14.5 - h; i, o = x - sd * L, x + sd * L; f.p.curve([(o, y - ang * .55 + bow * .5), (x, y - bow), (i, y + ang)], None, INK, w)
    def brows(f, *a, **k): [f.brow(sd, *a, **k) for sd in (-1, 1)]
    # cheeks, skin
    def cheeks(f, a=.55, col=(240, 110, 120), k=1.0): [f.p.ell(30 * sd, 43, 7.2 * k, 3.7 * k, col, None, a=a, blur=.9) for sd in (-1, 1)]
    def hatch(f, col=(206, 62, 84)): [f.p.line([(30 * sd + 3.4 * j - 1.3, 45), (30 * sd + 3.4 * j + 1.3, 41)], col, 1) for sd in (-1, 1) for j in (-1, 0, 1)]
    def tint(f, col, a=.5, y0=-8, y1=70, up=False):
        with inside(f.p, head_path()): f.p.c.drawRect(skia.Rect.MakeLTRB(-50, -10, 50, 70), f.p.paint(skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [rgba(col, a if not up else a), rgba(col, 0)] if not up else [rgba(col, 0), rgba(col, a)])))
    def muzzle(f, dy=0.0, puff=0.0, col=MUZ):
        p = f.p; f.my = dy
        p.ell(0, 49.5 + dy, 15 * (1 + puff), 10.5 * (1 + puff * .5), col, w=1)
        if puff: [p.ell(13.5 * sd, 51 + dy, 7.5 * (1 + puff), 7 * (1 + puff), col, w=1) for sd in (-1, 1)]; p.ell(0, 49.2 + dy, 14 * (1 + puff * .7), 9.3, col, None)
    def nose(f, dy=0.0, dx=0.0, k=1.0): y = 43 + dy + f.my * .5; f.p.ell(dx, y, 6.2 * k, 3.3 * k, INK, None); f.p.ell(dx - 1.8, y - 1.1, 1.9, .9, (150, 148, 164), None)
    # mouths (the line under the nose first)
    def phil(f, y=47.6): f.p.line([(0, 45.5 + f.my * .5), (0, y)], INK, 1.3)
    def cat(f, k=1.0, dy=0.0, x=0): f.phil(); [f.p.arc(x + 5.6 * k * sd, 47.5 + dy, 5.6 * k, 4.6 * k, 0, 180, INK, 1.7) for sd in (-1, 1)]
    def frown(f, w=8, h=4, y=55, x=0): f.phil(); f.p.curve([(x - w, y), (x - w * .5, y - h * .8), (x, y - h), (x + w * .5, y - h * .8), (x + w, y)], None, INK, 1.9)
    def flat(f, w=8, tilt=0.0, y=52.5): f.phil(); f.p.line([(-w, y + tilt), (w, y - tilt)], INK, 1.9)
    def wavy(f, w=9.5, h=1.5, y=52.5, n=4, sp=6): f.phil(); f.p.curve([(-w + 2 * w * j / (2 * n), y + h * (1 if j % 2 else -1) * (1 + .25 * math.sin(f.t * sp + j))) for j in range(2 * n + 1)], None, INK, 1.8)
    def open(f, m, w=9.5, smile=1.0, teeth=True, tongue=True, y=50.3, h=None):
        """An open mouth that follows the voice. smile 1 = D shape, -1 = upside down."""
        p = f.p; f.phil(y); w *= 1 - .2 * m; h = h if h is not None else 2.5 + 11.5 * m; d = skia.Path()
        if smile >= 0: d.moveTo(-w, y - 1.4 * smile); d.quadTo(0, y + 1.6 * smile, w, y - 1.4 * smile); d.cubicTo(w * 1.02, y + h * .8, w * .55, y + h, 0, y + h); d.cubicTo(-w * .55, y + h, -w * 1.02, y + h * .8, -w, y - 1.4 * smile)
        else: d.moveTo(-w, y + h); d.cubicTo(-w * .9, y + h * .1, -w * .5, y, 0, y); d.cubicTo(w * .5, y, w * .9, y + h * .1, w, y + h); d.quadTo(0, y + h * .72, -w, y + h)
        d.close(); p.path(d, MAW, None)
        with inside(p, d):
            if tongue and h > 4: p.ell(0, y + h * 1.02, w * .66, h * .42, TONGUE, None)
            if teeth and h > 5 and smile >= 0: p.rr(-w * .5, y - 2, -.3, y + min(2.8, h * .28), .8, WHITE, None); p.rr(.3, y - 2, w * .5, y + min(2.8, h * .28), .8, WHITE, None)
        p.path(d, None, INK, 1.7)
    def teeth(f, w=10, h=6.5, y=49.5, curve=1.5, jit=0.0):
        """Clenched grin."""
        p = f.p; f.phil(y); j = jit * math.sin(f.t * 55); d = skia.Path(); d.moveTo(-w, y - curve * .6); d.quadTo(0, y + curve, w, y - curve * .6); d.quadTo(w * 1.08, y + h * .8 + j, w * .5, y + h + j + curve * .3); d.quadTo(0, y + h + curve + j, -w * .5, y + h + j + curve * .3); d.quadTo(-w * 1.08, y + h * .8 + j, -w, y - curve * .6); d.close(); p.path(d, WHITE, None)
        with inside(p, d): [p.line([(x, y - 3), (x, y + h + 4)], (120, 116, 136), .9) for x in (-w * .6, -w * .2, w * .2, w * .6)]; p.curve([(-w, y + h * .45), (0, y + h * .55 + curve), (w, y + h * .45)], None, (120, 116, 136), .9)
        p.path(d, None, INK, 1.7)
    def o(f, r=3.4, y=53, ry=None, x=0): f.p.line([(0, 45.5), (x * .4, 47.4)], INK, 1.3); f.p.ell(x, y, r, ry or r * 1.15, MAW, w=1.6); f.p.ell(x, y + (ry or r) * .6, r * .55, r * .35, TONGUE, None)
    def tear(f, x, y, k=1.0): d = skia.Path(); d.moveTo(x, y - 4.4 * k); d.quadTo(x + 3.2 * k, y, x + 2.4 * k, y + 1.6 * k); d.arcTo(skia.Rect.MakeLTRB(x - 2.6 * k, y - 1.2 * k, x + 2.6 * k, y + 4 * k), 0, 180, False); d.quadTo(x - 3.2 * k, y, x, y - 4.4 * k); d.close(); f.p.path(d, TEAR, w=1); f.p.ell(x - .8 * k, y + .8 * k, .7 * k, None, WHITE, None)
    def drop(f, x, y, k=1.0, sp=.8): u = (f.t * sp) % 1; f.tear(x, y + 7 * u * u, k * min(1, 3 * u + .4))
    def talks(f, lim=.12): return f.m > lim

def _b(f, **k): f.cheeks(**k) if k else f.cheeks()

# ------------------------------------------------------------------ the expressions
def proud(f):
    f.cheeks(.75); [f.shut(sd, False, 1.05, -1) for sd in (-1, 1)]; f.brows(2.5, -1.5, bow=3); f.muzzle(-1); f.nose(-1.5)
    f.open(f.m * .6) if f.talks() else (f.phil(), f.p.curve([(-12, 46.5), (-7, 51.5), (0, 53), (7, 51.5), (12, 46.5)], None, INK, 2), f.p.line([(-13.2, 47.6), (-10.8, 45.4)], INK, 1.4), f.p.line([(13.2, 47.6), (10.8, 45.4)], INK, 1.4))
def kiss(f):
    f.cheeks(.95, k=1.2); f.eye(-1, 1.05, low=.14); f.shut(1, True); f.brow(-1, 2.5, -2); f.brow(1, 0, -1); f.muzzle(); f.nose()
    k = 1 + .10 * math.sin(f.t * 7); f.phil(48); c = (226, 70, 104)
    if f.talks(.3): f.open(f.m * .6, 6)
    else: f.p.curve([(-1.6, 49), (3.8 * k, 50.2), (.8, 52.3), (3.8 * k, 54.6), (-1.6, 55.8)], None, c, 2.9); f.p.curve([(-1.6, 49), (3.8 * k, 50.2), (.8, 52.3), (3.8 * k, 54.6), (-1.6, 55.8)], None, INK, .7, a=.35)
def scheming(f):
    f.cheeks(.3); f.eyes(lid=.42, tilt=.32, low=.1); f.brows(1, 5.5, 3.4, bow=.6); f.muzzle(); f.nose()
    f.open(f.m * .7, 11) if f.talks(.25) else f.teeth(12.5, 5.2, 48.8, 3)
def confused(f):
    f.cheeks(.4); f.eye(-1, 1.12); f.eye(1, .92, lid=.34, tilt=.1); f.brow(-1, 5.5, -2, bow=3); f.brow(1, -2.5, 3, bow=.5); f.muzzle(); f.nose(); f.open(f.m * .7, 7) if f.talks() else f.wavy(7.5, 1.3, 52.8, 3)
def suspicious(f):
    lk = (.9 * (1 if math.sin(f.t * 1.3) > -.2 else -1), .1); f.cheeks(.3); [f.eye(sd, 1.0, look=lk, lid=.40, low=.22, kx=1.08) for sd in (-1, 1)]; f.brow(-1, -3, 3.4, bow=.6); f.brow(1, 2.5, 1.4, bow=1.6); f.muzzle(); f.nose(); f.open(f.m * .6, 7) if f.talks() else f.flat(6, 1.1)
def blushing(f):
    f.tint((236, 62, 84), .55, 62, 12); f.cheeks(.95, (255, 84, 110), 1.45); f.eyes(look=(-.9, .5), lid=.16, tilt=-.14); f.brows(2, -4); f.hatch((190, 30, 60)); f.muzzle(); f.nose(); f.open(f.m * .5, 6) if f.talks() else f.wavy(6.5, 1.1, 52.6, 3, 9); f.drop(40, 10, 1.25, .6)
def crying(f):
    for sd in (-1, 1):          # two rivers
        x = 19 * sd; q = skia.Path(); q.moveTo(x - 7, 31); q.cubicTo(x - 8 + 3 * sd, 42, x - 6 + 8 * sd, 52, x - 5 + 10 * sd, 66); q.lineTo(x + 6 + 10 * sd, 62); q.cubicTo(x + 6 + 6 * sd, 50, x + 8 + 2 * sd, 42, x + 7, 31); q.close()
        with inside(f.p, head_path()): f.p.path(q, TEAR, out=(70, 130, 210), w=1, a=.95); [f.p.line([(x + 3 * j + 2 * sd * u_, 34 + 30 * u_), (x + 3 * j + 5 * sd * u_, 38 + 30 * u_)], WHITE, 1.3, a=.8) for j in (-1, 1) for u_ in [(f.t * 1.5 + .5 * (j > 0)) % .8]]
        f.p.curve([(x - 9, 27), (x, 32), (x + 9, 27)], None, INK, 2.8)
    f.brows(1.5, -6.5); f.muzzle(1); f.nose(0); f.open(max(f.m, .55), 10.5, -1, teeth=False, y=50); f.cheeks(.5)
def furious(f):
    f.tint((226, 28, 34), .78, -8, 66); f.eyes(lid=.34, tilt=.42, k=1.02, shine=.7); f.brows(-3, 8, 4.4, bow=-.3, L=10); f.muzzle(); f.nose(k=1.05)
    [f.p.curve([(sd * 7.8, 41), (sd * 9.2, 43), (sd * 8, 45)], None, INK, 1.2) for sd in (-1, 1)]; f.open(f.m, 11, -1) if f.talks(.3) else f.teeth(11, 6.8, 49.4, -2.2, .35)
    j = 1 + .15 * math.sin(f.t * 16)          # throbbing vein
    with f.p.at(31, 6, j): [f.p.curve([(1.4 * a, 5 * b), (1.6 * a, 1.6 * b), (5 * a, 1.4 * b)], None, (150, 0, 14), 1.8) for a in (-1, 1) for b in (-1, 1)]
def disgusted(f):
    f.tint((96, 150, 40), .5, 66, 8); f.eye(-1, .95, lid=.44, low=.14, tilt=.12); f.eye(1, .95, lid=.30, low=.26, tilt=.2); f.brow(-1, -2, 4); f.brow(1, 1, 5.5); [f.p.curve([(sd * 2.5, 33), (sd * 3.5, 36), (sd * 2.5, 39)], None, dark(FUR, .5), 1.2) for sd in (-1, 1)]
    f.muzzle(-.6); f.nose(-1); f.open(max(.25, f.m * .7), 9, -1, teeth=False, tongue=False, y=49.3); f.p.curve([(-5, 53.5), (-5.2, 60), (0, 62.5), (5.2, 60), (5, 53.5)], TONGUE, close=True, w=1.5); f.p.line([(0, 54.5), (0, 59)], (200, 62, 84), 1.1)
def sick(f):
    f.tint((92, 176, 84), .62, -8, 80); f.eyes(lid=.40, tilt=-.2, shine=.8); f.brows(1, -4.5); f.cheeks(.5, (70, 140, 70), 1.1); f.muzzle(); f.nose(); f.open(f.m * .5, 6, -1) if f.talks() else f.wavy(8, 1.3, 53, 3, 4)
    p = f.p; p.line([(5, 52.5), (23, 57.5)], INK, 4.6); p.line([(5, 52.5), (23, 57.5)], WHITE, 2.8); p.line([(10, 53.9), (22, 57.2)], RED, 1.1)          # thermometer
def scared(f):
    f.tint((70, 96, 190), .72, -8, 40); j = .5 * math.sin(f.t * 48); [f.wide(sd, 11, .2, (0, .1), j) for sd in (-1, 1)]; f.brows(5.5, -5); f.muzzle(); f.nose(); [f.p.line([(x, -2 + abs(x) * .05), (x, 8 - abs(x) * .1)], (44, 50, 120), 1.2, .7) for x in (-10, -5, 0, 5, 10)]
    f.open(max(.35, f.m), 9, -1, teeth=False) if f.talks(.3) else f.teeth(9.5, 5.6, 50, -1.5, .6); f.drop(40, 14, 1.1, 1.1)
def relieved(f):
    f.cheeks(.65); [f.shut(sd, False) for sd in (-1, 1)]; f.brows(1.5, -4); f.muzzle(); f.nose(); f.open(f.m * .6, 7) if f.talks() else f.o(2.7, 52.5, 2.3, 2); f.tear(37, 15, 1.1)
def bored(f):
    f.cheeks(.25); f.eyes(lid=.52, look=(.7 * math.sin(f.t * .8), -.3)); f.brows(-1, .5, bow=.4); f.muzzle(); f.nose(); f.open(f.m * .45, 7, 0) if f.talks() else f.p.line([(0, 45), (0, 48)], INK, 1.3) or f.p.line([(-6.5, 52.4), (7, 53.2)], INK, 1.9)
def tired(f):
    for sd in (-1, 1): f.p.ell(19 * sd, 36.5, 9.4, 6, (88, 48, 92), None, a=.55, blur=1); 
    f.eye(-1, lid=.56, tilt=-.14); f.eye(1, lid=.64, tilt=-.14)
    for sd in (-1, 1): f.p.arc(19 * sd, 36, 8.5, 5.5, 25, 155, dark(FUR, .55), 1.3); f.p.line([(19 * sd - 3, 30.5), (19 * sd - 5.5, 29.5)], (200, 50, 60), .7, 0)
    f.brows(0, -5.5); f.muzzle(1); f.nose(.5); f.open(f.m * .5, 6, 0) if f.talks() else f.frown(6, 2.2, 54.5)
def mindblown(f):
    f.cheeks(.5); [f.wide(sd, 11.6, .16 + .05 * math.sin(f.t * 20), (0, 0)) for sd in (-1, 1)]; f.brows(7, -1, bow=3); f.muzzle(1); f.nose(); f.open(max(.62, f.m), 8.5, .2, teeth=False)
def drooling(f):
    f.cheeks(.85, k=1.15); f.eyes(k=1.15, shine=1.3, look=(.1, -.1)); f.brows(4, -2.5, bow=2.5); f.muzzle(); f.nose(); f.open(max(.35, f.m), 9.5)
    u = .5 + .5 * math.sin(f.t * 2.4); y = 62 + 4 * u; d = skia.Path(); d.moveTo(4.6, 55); d.cubicTo(5.6, 58, 5.4, y - 4, 4.2, y); d.cubicTo(4.2, y + 4.4, 10.2, y + 4.4, 10.2, y); d.cubicTo(8.8, y - 4, 8.6, 57, 8.8, 52.6); d.close(); f.p.path(d, (176, 222, 255), w=1); f.p.ell(6.2, y, .8, 1.3, WHITE, None)
def munch(f):
    c = math.sin(f.t * 11); f.cheeks(.95, k=1.25); [f.shut(sd) for sd in (-1, 1)]; f.brows(1.5 + .6 * c, -1); f.muzzle(.6 * c, .24 + .05 * c); f.nose(); f.open(f.m * .5, 7) if f.talks(.3) else f.p.curve([(-5.5 - c, 52.5), (-2, 54 + .8 * c), (2, 52.2 - .8 * c), (5.5 + c, 53.6)], None, INK, 1.8); [f.p.ell(x, y, r, None, (214, 150, 70), w=.6) for x, y, r in ((-13, 56, 1.3), (11.5, 58.5, 1), (15, 53, 1.2))]
def whistle(f):
    f.cheeks(.6); f.eyes(look=(.75, -.95)); f.brows(5, -1.5, bow=3); f.muzzle(); f.nose(); f.open(f.m * .6, 6) if f.talks(.3) else f.o(2.5 + .4 * math.sin(f.t * 9), 53, 2.7, 3.2)
    f.p.arc(10.5, 52, 3.5, 4, -45, 45, INK, 1, .6)
def shush(f):
    f.cheeks(.45); f.eyes(lid=.22, low=.1, look=(.6, 0)); f.brow(-1, 3, 1.5); f.brow(1, -1.5, 3.4); f.muzzle(); f.nose(); f.open(f.m * .5, 5) if f.talks(.3) else f.o(2.3, 52.6, 2.4)
def determined(f):
    f.cheeks(.5)
    for sd in (-1, 1):
        f.eye(sd, 1.06, lid=.24, tilt=.3, shine=0); x = 19 * sd
        for k, c in ((1, (255, 120, 20)), (.62, (255, 214, 70))):          # a little flame in each eye
            h = 7.4 * k * (1 + .12 * math.sin(f.t * 17 + sd)); d = skia.Path(); d.moveTo(x, 36.4); d.cubicTo(x - 5.6 * k, 36, x - 5 * k, 31, x - 2 * k, 29.6); d.quadTo(x - 1.2 * k, 31, x - .6 * k, 31); d.quadTo(x - 1 * k, 28, x + 1.2 * k, 36.4 - h * 1.35); d.quadTo(x + 1.4 * k, 31, x + 4 * k, 31.5); d.cubicTo(x + 5.6 * k, 34, x + 3 * k, 36.4, x, 36.4); d.close(); f.p.path(d, c, None)
    f.brows(-1.5, 6.5, 4, bow=.2, L=9.5); f.muzzle(); f.nose(); f.open(f.m * .8, 9) if f.talks() else f.p.curve([(-9, 53), (-4, 51.3), (4, 51.3), (9, 52)], None, INK, 2.2) or f.phil()
def begging(f):
    f.cheeks(.8, k=1.15); f.eyes(k=1.24, shine=1.15, wet=True, look=(0, -.35), dy=1); f.brows(3, -7.5, bow=.5); f.muzzle(.6); f.nose(); f.open(f.m * .6, 6, 0) if f.talks() else f.frown(4.6, 2.6, 54.3); f.p.curve([(-2.4, 57), (0, 56.3), (2.4, 57)], None, dark(MUZ, .5), 1)
def hypnotised(f):
    f.tint((150, 60, 210), .3, -8, 70)
    for sd in (-1, 1):
        x = 19 * sd; f.p.ell(x, 29, 11, None, WHITE, w=1.7)
        with inside(f.p, skia.Path().addCircle(x, 29, 10.4)):
            for k in range(6, 0, -1): r = (k * 2.3 + f.t * 7) % 13.8
            for r in sorted([(k * 2.3 + f.t * 7) % 13.8 for k in range(6)], reverse=True): f.p.ell(x, 29, r, None, None, (126, 40, 200), 1.25)
    f.brows(5, 0, bow=2.5); f.muzzle(); f.nose(); f.open(max(.28, f.m), 7, .3, teeth=False); f.cheeks(.5)
def ouch(f):
    f.cheeks(.75); f.squeeze(-1); f.eye(1, .9, lid=.3, tilt=-.3, low=.2); f.tear(31, 35, 1.05); f.brow(-1, -1, 5); f.brow(1, 1, -5); f.muzzle(); f.nose(); f.open(f.m, 10, -1) if f.talks(.3) else f.teeth(10.5, 6, 49.8, -1.8)
    with f.p.at(-17, 1, .95, -18): [(f.p.rr(-8, -2.9, 8, 2.9, 2.6, (250, 206, 160), w=1.1), f.p.rr(-2.6, -2.9, 2.6, 2.9, 0, (236, 176, 126), None)) for _ in (0,)]; f.p.ell(0, 0, .5, None, (180, 110, 70), None)          # a plaster
    f.p.c.save(); f.p.c.restore()
def hot(f):
    f.tint((255, 84, 30), .6, 66, 0); f.eyes(lid=.46, tilt=-.16); f.brows(1, -4.5); f.cheeks(.95, (255, 60, 50), 1.3); f.muzzle(); f.nose(); b = .25 + .1 * math.sin(f.t * 12); f.open(max(b, f.m), 9, .8, tongue=False)
    k = math.sin(f.t * 12); f.p.curve([(-4.5, 53), (-5, 60 + k), (0, 64 + k), (5, 60 + k), (4.5, 53)], TONGUE, close=True, w=1.5); f.p.line([(0, 54), (0, 60 + k)], (200, 62, 84), 1.1); f.drop(39, 10, 1.2, .9); f.drop(-41, 18, 1, .7); f.drop(-30, 2, .9, .8)
def yay(f):
    f.cheeks(.95, k=1.2); [f.shut(sd, True, 1.12, -1) for sd in (-1, 1)]; f.brows(5 + math.sin(f.t * 9), -1.5, bow=3); f.muzzle(.5); f.nose(-.5); f.open(max(.72, f.m), 12, 1.2, y=48.8)
def skeptical(f):
    f.cheeks(.3); f.eye(-1, lid=.46, look=(.4, .1)); f.eye(1, 1.05, lid=.14, look=(-.1, .1)); f.brow(-1, -3, 1.4, 3.3, bow=.4); f.brow(1, 7.5, -1, 3.3, bow=4); f.muzzle(); f.nose(); f.open(f.m * .6, 7) if f.talks() else (f.phil(), f.p.curve([(-7, 53.4), (0, 52.6), (5, 52), (9, 49.6)], None, INK, 2))
def deadpan(f):
    f.cheeks(.15); [f.p.line([(19 * sd - 8.5, 29), (19 * sd + 8.5, 29)], INK, 3.2) for sd in (-1, 1)]; f.muzzle(); f.nose(); f.open(f.m * .4, 6, 0) if f.talks() else f.flat(6.5)
def nervous(f):
    j = .35 * math.sin(f.t * 42); f.cheeks(.6); f.eyes(k=.96, look=(.8 * math.sin(f.t * 2.6), 0), dy=j); f.brows(3, -5.5); f.muzzle(); f.nose(); f.open(f.m * .7, 8) if f.talks(.3) else f.teeth(11, 5.4, 49.3, 2.4, .25); f.drop(40, 8, 1.3, .9); f.drop(-41, 20, .95, .7)
def sneeze(f):
    u = (f.t % 1.6) / 1.6; f.cheeks(.9, (255, 92, 92), 1.1)
    if u < .55: [f.eye(sd, lid=.44 + .3 * u, tilt=-.2, look=(0, -.8)) for sd in (-1, 1)]; f.brows(3 + 4 * u, -4); f.muzzle(-1.5 * u); f.p.ell(0, 43 - 1.5 * u, 6.6, 3.7, (206, 62, 60), w=1.2); f.open(max(.2 + .8 * u, f.m), 7, 0, teeth=False)
    else: [f.squeeze(sd, 1.05) for sd in (-1, 1)]; f.brows(-2.5, 4.5); f.muzzle(1.4, .08); f.p.ell(0, 44.5, 7, 3.8, (206, 62, 60), w=1.2); f.open(.8, 9.5, 0, teeth=True)
    f.p.ell(-1.8, 42 - (1.5 * u if u < .55 else -1), 1.8, .9, (255, 190, 180), None)
def angel(f):
    f.cheeks(.95, k=1.15); f.eyes(k=1.14, look=(0, -.8), shine=1.2); f.brows(4, -3, bow=3); f.muzzle(); f.nose(); f.open(f.m * .7, 8) if f.talks() else f.cat(.95, .4)
def devil(f):
    f.tint((170, 10, 40), .36, -8, 66); f.cheeks(.45); f.eyes(lid=.30, tilt=.3, low=.1, shine=.9); f.brows(1, 6.5, 3.8, bow=.2, L=9.5); f.muzzle(); f.nose(); f.open(max(.3, f.m), 11.5, 1.4, teeth=False)
    [f.p.poly([(sd * 7.2, 50.3), (sd * 4, 50.9), (sd * 5.8, 54.6)], WHITE, w=.9) for sd in (-1, 1)]
    for sd in (-1, 1): d = skia.Path(); d.moveTo(sd * 11, 2); d.cubicTo(sd * 9, -8, sd * 15, -12, sd * 27, -12.5); d.cubicTo(sd * 21, -7, sd * 22, -2, sd * 23, 5); d.quadTo(sd * 17, 0, sd * 11, 2); d.close(); f.p.path(d, (214, 30, 44), w=1.5); f.p.curve([(sd * 14, -1), (sd * 14.5, -6), (sd * 20, -9.5)], None, (255, 120, 120), 1.3)
def zen(f):
    f.cheeks(.6); [f.shut(sd, False, 1.05, 0, True) for sd in (-1, 1)]; f.brows(2.5, -1, 2.4, bow=2.6); f.muzzle(); f.nose(); f.open(f.m * .5, 6) if f.talks() else f.cat(.8, .2)
def broke(f):
    f.cheeks(.2)
    for sd in (-1, 1):
        x = 19 * sd; f.p.ell(x, 29, 10.6, None, WHITE, w=1.7); f.p.text(x, 29, "0", 15, (210, 36, 44)); f.p.arc(x, 24, 11.5, 9, 200, 340, INK, 2)
    f.brows(3.5, -6); f.muzzle(); f.nose(); f.open(f.m * .7, 8, -1) if f.talks() else f.wavy(8.5, 1.4, 53.3, 3); f.drop(40, 10, 1.1)
def idea(f):
    f.cheeks(.85); f.eyes(k=1.16, look=(.25, -.9), shine=1.25); f.brows(7, -1, bow=3.4); f.muzzle(); f.nose(); f.open(max(.4, f.m), 10)
def speechless(f):
    f.cheeks(.25); [f.p.ell(19 * sd, 29, 3.3, 3.9, EYE, None) for sd in (-1, 1)]; [f.p.ell(19 * sd + 1, 27.6, 1.1, None, WHITE, None) for sd in (-1, 1)]; f.brows(3.5, 0, 2.6, bow=.8); f.muzzle(); f.nose(); f.open(f.m * .5, 6, 0) if f.talks() else None; f.tear(39, 12, 1.5)
def pout(f):
    f.cheeks(.95, k=1.3); [f.p.ell(30 * sd, 46, 11, 9, light(FUR, .08), None, a=.9, blur=1.2) for sd in (-1, 1)]; f.cheeks(.8, k=1.25); f.eyes(lid=.26, tilt=.16, look=(-.9, .1)); f.brows(-1, 5); [f.p.arc(36 * sd, 47, 7, 8, (-60 if sd > 0 else 120), (80 if sd > 0 else 260), dark(FUR, .5), 1.3) for sd in (-1, 1)]
    f.muzzle(); f.nose(); f.open(f.m * .6, 6, -1) if f.talks() else (f.phil(), f.p.curve([(-4.4, 54), (-2.2, 51.6), (0, 52.8), (2.2, 51.6), (4.4, 54)], None, INK, 2), f.p.curve([(-2.4, 56.2), (0, 57), (2.4, 56.2)], None, dark(MUZ, .5), 1.1))
def starstruck(f):
    f.cheeks(.95, k=1.25); q = 1 + .08 * math.sin(f.t * 9)
    for sd in (-1, 1): f.eye(sd, 1.3, shine=0); f.p.star(19 * sd, 29.5, 8.6 * q, (255, 214, 70)); f.p.ell(19 * sd + 4, 23, 1.9, None, WHITE, None); f.p.ell(19 * sd - 5, 35.5, 1.1, None, WHITE, None)
    f.brows(6, -2, bow=3); f.muzzle(); f.nose(); f.open(max(.5, f.m), 10.5, 1.2)
def offended(f):
    f.cheeks(.5); [f.shut(sd, False, 1, 0, True) for sd in (-1, 1)]; f.brows(6, 2.4, 3, bow=3.4); f.muzzle(-2); f.nose(-2.6); f.open(f.m * .5, 6, -1) if f.talks() else f.frown(6, 2.6, 53.5, -2)
def giggle(f):
    f.cheeks(.95, k=1.25); f.shut(-1); f.squeeze(1, .95); f.brows(3, -3); f.muzzle(); f.nose(); f.open(max(.34 + .1 * math.sin(f.t * 22), f.m), 8.5, 1.2); f.tear(33, 30, .9)

FACES = {k: v for k, v in globals().items() if callable(v) and k in (
    "proud kiss scheming confused suspicious blushing crying furious disgusted sick scared relieved bored tired mindblown drooling munch whistle shush determined begging hypnotised "
    "ouch hot yay skeptical deadpan nervous sneeze angel devil zen broke idea speechless pout starstruck offended giggle").split()}
BLINKS = ("confused", "skeptical", "suspicious", "nervous", "blushing", "begging", "drooling", "idea", "angel", "whistle", "shush", "pout", "tired", "bored", "sick", "scared", "scheming", "disgusted")
# arms (left, right) in degrees or None (keeps the scene's pose) · tilt = head, lean = trunk · jump = he hops when the scene starts · shake = degrees he trembles
POSTURE = {
    "proud": dict(reach=((-41, 92), (41, 92)), lean=-4, tilt=-5), "kiss": dict(arms=(205, 60), reach=(None, (26, 64)), tilt=9), "scheming": dict(reach=((-9, 84), (9, 82)), lean=4, tilt=5), "confused": dict(arms=(205, 62), reach=(None, (44, 6)), tilt=13), "suspicious": dict(tilt=-8, lean=4),
    "blushing": dict(arms=(238, -58), tilt=12), "crying": dict(arms=(150, 30), tilt=5, shake=1.2), "furious": dict(arms=(150, 30), shake=2, lean=-3), "disgusted": dict(arms=(165, 15), lean=-8, tilt=-8), "sick": dict(arms=(240, -60), tilt=10, lean=5),
    "scared": dict(reach=((-43, 47), (43, 47)), shake=2.2), "relieved": dict(arms=(215, 60), reach=(None, (36, 8)), tilt=6), "bored": dict(arms=(240, -60), tilt=13, lean=4), "tired": dict(arms=(250, -70), tilt=12, lean=6), "mindblown": dict(reach=((-49, 20), (49, 20)), jump=1), "drooling": dict(reach=((-34, 62), (34, 62)), tilt=6),
    "munch": dict(tilt=3), "whistle": dict(arms=(235, -55), tilt=-8), "shush": dict(arms=(222, 60), reach=(None, (4, 67)), lean=3, tilt=4), "determined": dict(arms=(232, 60), reach=(None, (58, 34)), lean=-4, jump=1), "begging": dict(reach=((-9, 76), (9, 76)), tilt=8), "hypnotised": dict(arms=(182, -2), tilt=3),
    "ouch": dict(reach=((-45, 14), None), arms=(118, -40), tilt=-10), "hot": dict(arms=(205, 40), tilt=8, lean=3), "yay": dict(arms=(122, 58), jump=1), "skeptical": dict(arms=(232, 60), reach=(None, (13, 68)), tilt=-7), "deadpan": dict(arms=(240, -60)), "nervous": dict(reach=((-10, 80), (10, 80)), shake=1),
    "sneeze": dict(arms=(222, -42), lean=-3), "angel": dict(reach=((-8, 78), (8, 78)), tilt=6), "devil": dict(arms=(215, 60), reach=(None, (60, 50)), lean=-3, tilt=-4), "zen": dict(arms=(196, -16)), "broke": dict(arms=(200, -20), tilt=7), "idea": dict(arms=(222, 60), reach=(None, (59, 22)), jump=1),
    "speechless": dict(arms=(240, -60)), "pout": dict(reach=((-41, 92), (41, 92)), tilt=-9), "starstruck": dict(reach=((-37, 56), (37, 56)), jump=1), "offended": dict(arms=(232, -30), tilt=-8, lean=-3), "giggle": dict(arms=(222, 60), reach=(None, (13, 63)), tilt=8, shake=.8)}
MEANS = {          # what each one is for, in the words of a reel
    "proud": "we did it, local pride", "kiss": "thank you, love for a place", "scheming": "a trick to pay less", "confused": "a rule nobody understands", "suspicious": "too good to be true, scams", "blushing": "awkward moments, dating", "crying": "sold out, closed, rent went up",
    "furious": "strike, fine, the train left", "disgusted": "toilets, awful food", "sick": "flu, sick note, hangover", "scared": "a fine, a letter from the Finanzamt", "relieved": "it's free / deadline moved", "bored": "waiting room, queue", "tired": "after the club, Monday", "mindblown": "a fact nobody knew",
    "drooling": "food before the first bite", "munch": "eating", "whistle": "pretending not to know, no ticket", "shush": "secret spot, Ruhezeit", "determined": "marathon, gym, new year", "begging": "please, one more Sunday", "hypnotised": "techno, scrolling, offers", "ouch": "a price that hurts", "hot": "heatwave, spicy food, sauna",
    "yay": "opening, tickets won", "skeptical": "'really?', landlord's promise", "deadpan": "Berlin service", "nervous": "exam, flat viewing, control", "sneeze": "pollen, winter", "angel": "I always buy a ticket", "devil": "tempting offer, extra döner", "zen": "sauna, lake, quiet", "broke": "end of the month", "idea": "tip, hack",
    "speechless": "no words", "pout": "no data, no cash, closed", "starstruck": "Berlinale, celebrities, premiere", "offended": "you called it a doughnut", "giggle": "funny German word"}

def finger(im, cx, T, tw, th):
    """PSST: one finger in front of the mouth."""
    return over(im, cx, T, tw, th, lambda p: (p.line([(3.5, 60), (1.5, 50)], INK, 9), p.line([(3.5, 61), (1.5, 50)], FUR, 6.4), p.line([(.2, 52), (.3, 50)], light(FUR, .3), 1.4)))

def paint(im, emo, cx, T, tw, th, look=(0, 0), mouth=0.0, blink=0.0, t=0.0, mx=None):
    """Draws the face emo on Bärli's empty head (mascot._draw_bear calls it)."""
    fx_, fy_ = 4.5 * look[0], 2.8 * look[1]
    def fn(p):
        f = F(p, t, mouth, blink if emo in BLINKS else 0.0, look); f.my = 0.0; muz, nose = f.muzzle, f.nose
        p.c.translate(fx_, fy_)
        def muzzle(*a, **k): p.c.translate(fx_ * .5, fy_ * .35); muz(*a, **k)          # muzzle, nose and mouth stick out: they turn a bit more
        f.muzzle = muzzle; FACES[emo](f)
    return over(im, cx, T, tw, th, fn, (cx - .62 * tw, T - .30 * th, cx + .62 * tw, T + .80 * th))

# ------------------------------------------------------------------ in the air
def effects(p, emo, lt, t, side=1):
    """What floats around his head (same units). lt = seconds since the scene began. side -1: the word goes on his left (right edge of the screen, or a prop in his paw)."""
    a = min(1.0, max(0.0, (lt - .05) / .25)); pop = a + .25 * math.sin(math.pi * a)
    if a <= 0: return
    def heart(x, y, r, col, al=1.0): d = skia.Path(); d.moveTo(x, y + r); d.cubicTo(x - r * 1.9, y - r * .3, x - r * .9, y - r * 1.4, x, y - r * .4); d.cubicTo(x + r * .9, y - r * 1.4, x + r * 1.9, y - r * .3, x, y + r); d.close(); p.path(d, col, INK, 1.2, a=al); p.ell(x - r * .5, y - r * .45, r * .2, None, WHITE, None, a=.8 * al)
    def spark(x, y, r, col=GOLD, al=1.0): p.poly([(x + (r if k % 2 == 0 else r * .36) * math.sin(k * math.pi / 4), y - (r if k % 2 == 0 else r * .36) * math.cos(k * math.pi / 4)) for k in range(8)], col, None, a=al)
    def puff(x, y, r, col, al): [p.ell(x + dx * r, y + dy * r, r * k, None, col, None, a=al) for dx, dy, k in ((-.7, .2, .62), (0, -.25, .8), (.75, .15, .6), (.1, .35, .7))]
    def word(x, y, s, size, col, rot=0, al=1.0):
        x, rot = x * side, rot * side
        with p.at(x, y, pop, rot): p.text(0, 0, s, size, col, out=(13, 18, 34), ow=size * .26, a=al); p.text(0, 0, s, size, col, a=al)
    loop = lambda k, n, sp=.8: (t * sp + k / n) % 1
    if emo in MORE.AIR: MORE.AIR[emo](dict(p=p, lt=lt, t=t, a=a, pop=pop, word=word, spark=spark, puff=puff, heart=heart, loop=loop)); return
    if emo == "proud": [spark(x, y, (4.5 + 2.5 * math.sin(t * 5 + k)) * a) for k, (x, y) in enumerate(((-56, 4), (57, -6), (50, 20)))]
    elif emo == "kiss": [heart(24 + 34 * u + 4 * math.sin(6 * u), 42 - 55 * u, (3 + 5 * u) * a, (236, 60, 100), min(1, 2.5 * (1 - u))) for u in (loop(0, 2, .7), loop(1, 2, .7))]
    elif emo == "scheming": word(56, -8, "HEH", 15, (190, 120, 255), 10 + 3 * math.sin(t * 9))
    elif emo == "confused": [word(x, y + 2 * math.sin(t * 3 + k), "?", s, c, r + 6 * math.sin(t * 2.2 + k)) for k, (x, y, s, c, r) in enumerate(((54, -12, 27, GOLD, 14), (-54, -4, 18, WHITE, -16)))]
    elif emo == "suspicious": word(56, -4, "HMM", 15, GOLD, 8)
    elif emo == "crying": [p.ell(sd * (44 + 22 * u), 48 - 34 * u + 60 * u * u, 2.6, 3.2, TEAR, w=.9, a=a) for sd in (-1, 1) for u in (loop(0, 2, 1.3), loop(1, 2, 1.3))]
    elif emo == "furious":
        for sd in (-1, 1): [puff(sd * (48 + 24 * u), 2 - 18 * u, 4 + 8 * u, WHITE, .9 * (1 - u) * a) for u in (loop(0, 3, 1.6), loop(1, 3, 1.6), loop(2, 3, 1.6))]
    elif emo == "disgusted": word(57, -6, "IGITT", 14, (160, 220, 70), 9 + 3 * math.sin(t * 8))
    elif emo == "sick": [p.ell(x + 3 * math.sin(t * 2 + k), 2 - 24 * u, 3.5 * (1 - u) + 1, None, None, (150, 220, 120), 1.3, a=(1 - u) * a) for k, x in enumerate((-50, -42, 48, 55)) for u in [loop(k, 4, .6)]]
    elif emo == "scared": word(0, -24, "AAAH", 17, (150, 190, 255), 3 * math.sin(t * 30))
    elif emo == "relieved": [puff(26 + 34 * u, 54 + 2 * u, 3 + 7 * u, WHITE, .85 * (1 - u) * a) for u in [loop(0, 1, .7)]]
    elif emo == "bored": [p.ell(44 + 8 * k, -4, 2.4, None, WHITE, None, a=a * (1 if int(t * 2.5) % 4 > k else .15)) for k in range(3)]
    elif emo == "tired": word(56, -8, "UFF", 15, (190, 200, 230), 8 + 2 * math.sin(t * 2))
    elif emo == "mindblown":
        for k in range(11): an = math.pi * (1.08 + .84 * k / 10); r0, r1 = 46, 58 + 9 * (k % 2) + 4 * math.sin(t * 18 + k); p.line([(r0 * math.cos(an), 30 + r0 * math.sin(an)), (r1 * math.cos(an), 30 + r1 * math.sin(an))], (255, 190, 50) if k % 2 else (255, 96, 50), 3.2, a=a)
        for x, y, r, c in ((0, -25, 11, (255, 150, 60)), (-12, -33, 10, (255, 200, 90)), (12, -34, 11, (255, 200, 90)), (0, -42, 13, (255, 226, 150))): p.ell(x, y + math.sin(t * 9 + x), r * pop, None, c, None)
        [p.ell(x, y, r * pop, None, (255, 244, 214), None) for x, y, r in ((-4, -44, 7), (7, -38, 5))]
    elif emo == "drooling": [spark(x, y, (3.5 + 3 * math.sin(t * 6 + 2 * k)) * a, WHITE) for k, (x, y) in enumerate(((-55, 0), (54, -8), (59, 16)))]
    elif emo == "munch": word(57, 0 - 2 * abs(math.sin(t * 5.5)), "MMM", 15, GOLD, 9)
    elif emo in ("whistle",):
        for k in range(2): u = loop(k, 2, .55); x, y = 30 + 32 * u, 40 - 42 * u + 4 * math.sin(t * 5 + k); q = min(1, 3 * (1 - u)) * a; p.ell(x, y, 3.4, 2.5, WHITE, w=1, a=q); p.line([(x + 3, y), (x + 3, y - 11), (x + 8, y - 8)], WHITE, 1.9, q)
    elif emo == "shush": word(56, 2, "PSST", 15, WHITE, 8 + 2 * math.sin(t * 10))
    elif emo == "determined": [p.line([(x, 20), (x, 6 - 12 * abs(math.sin(t * 7 + k)))], (255, 140, 40), 2.4, .8 * a) for k, x in enumerate((-60, -54, 54, 60))]
    elif emo == "hypnotised": [p.ell(0, -12 - 4 * k, 20 + 11 * ((t * .8 + k / 3) % 1), 5, None, (190, 120, 255), 1.6, a=(1 - (t * .8 + k / 3) % 1) * a) for k in range(3)]
    elif emo == "ouch": word(54, -8, "AUA!", 17, (255, 96, 80), 12 + 4 * math.sin(t * 14)); [spark(-46, 0, 7 * (1 + .2 * math.sin(t * 15)), GOLD)]
    elif emo == "hot":
        for k, x in enumerate((-54, 54)): p.curve([(x + 3 * math.sin(j * 1.4 + t * 5 + k), 20 - 8 * j) for j in range(6)], None, (255, 150, 60), 2.6, a=.85 * a)
        with p.at(0, -30, pop, t * 25): p.ell(0, 0, 8.5, None, (255, 206, 60), w=1.3); [p.line([(11.5 * math.cos(q), 11.5 * math.sin(q)), (16 * math.cos(q), 16 * math.sin(q))], (255, 206, 60), 2.6) for q in [j * math.pi / 4 for j in range(8)]]
    elif emo == "yay":
        cols = ((255, 70, 170), (120, 255, 90), (90, 200, 255), (255, 206, 60), (255, 110, 70))
        for k in range(16):
            an = -math.pi * (.06 + .88 * ((k * .618) % 1)); u = loop(k, 16, .9); r = 42 + 42 * u; x, y = r * math.cos(an), 20 + r * math.sin(an) + 16 * u * u
            with p.at(x, y, 1, t * 300 + 60 * k): p.rr(-2.6, -1.3, 2.6, 1.3, .4, cols[k % 5], None, a=min(1, 2.5 * (1 - u)) * a)
    elif emo == "skeptical": word(58, -8, "ECHT?", 14, WHITE, 8)
    elif emo == "deadpan": word(55, -4, "...", 22, WHITE)
    elif emo == "nervous": [p.curve([(sd * 52, 8 + 9 * j + 0), (sd * 55, 12 + 9 * j), (sd * 52, 15 + 9 * j)], None, WHITE, 1.7, a=(.35 + .65 * abs(math.sin(t * 9 + j))) * a) for sd in (-1, 1) for j in range(3)]
    elif emo == "sneeze":
        u = (t % 1.6) / 1.6
        if u > .55: v = (u - .55) / .45; word(54, -10, "HATSCHI!", 13, (160, 220, 255), 10, 1 - .6 * v); [p.ell((20 + 40 * v) * math.cos(q), 54 + (14 + 24 * v) * abs(math.sin(q)) * .8, 1.9, None, TEAR, None, a=(1 - v)) for q in [-.5 + .36 * j + (.15 * (j % 2)) for j in range(11)]]
    elif emo == "angel": p.ell(0, -19 + 1.5 * math.sin(t * 3), 20, 5.2, None, (190, 130, 10), 5.2, a=a); p.ell(0, -19 + 1.5 * math.sin(t * 3), 20, 5.2, None, (255, 222, 90), 3, a=a); [spark(x, y, (3 + 2.5 * math.sin(t * 5 + k)) * a, WHITE) for k, (x, y) in enumerate(((-52, 0), (53, -10)))]
    elif emo == "devil": word(57, 0, "HEHE", 14, (255, 90, 80), 9 + 3 * math.sin(t * 9))
    elif emo == "zen": [p.ell(0, 32, 58 + 16 * u, 48 + 14 * u, None, (170, 240, 220), 1.5, a=.8 * (1 - u) * a) for u in (loop(0, 2, .4), loop(1, 2, .4))]
    elif emo == "broke":
        x, y = 50 + 5 * math.sin(t * 2), -10 + 4 * math.sin(t * 3.7); w_ = abs(math.sin(t * 13)) * .7 + .3          # a moth leaves the empty wallet
        for sd in (-1, 1): p.ell(x + sd * 4.6 * w_, y - 1, 4.8 * w_, 5.4, (214, 204, 186), w=1, a=a); p.ell(x + sd * 3.6 * w_, y + 4, 3 * w_, 3.2, (190, 178, 158), w=1, a=a)
        p.ell(x, y + 1, 1.5, 4.6, (120, 104, 90), w=.9, a=a); p.curve([(x - 22, y + 20), (x - 14, y + 14), (x - 10, y + 17), (x - 5, y + 9)], None, WHITE, 1, a=.5 * a)
    elif emo == "idea":
        y = -32; on = lt > .25
        with p.at(0, y, pop):
            if on: p.glow(0, 0, 30, (255, 224, 110), .75); [p.line([(17 * math.cos(q), 17 * math.sin(q)), ((22 + 1.5 * math.sin(t * 9)) * math.cos(q), (22 + 1.5 * math.sin(t * 9)) * math.sin(q))], (255, 222, 90), 2.4) for q in [math.pi * (.85 + .26 * j) for j in range(6)]]
            p.ell(0, -1, 11, None, (255, 226, 100) if on else (210, 214, 226), w=1.5); p.rr(-5, 8.5, 5, 15, 1.6, (176, 180, 196), w=1.3); p.line([(-5, 11.8), (5, 11.8)], INK, 1); p.curve([(-4, 8), (-3, 0), (0, 3), (3, 0), (4, 8)], None, (200, 120, 20), 1.3); p.ell(-4.5, -5.5, 2.4, None, WHITE, None, a=.9)
    elif emo == "speechless": [p.line([(x, -24), (x, -24 + 11 * a)], (150, 170, 220), 2.2) for x in (-9, -3, 3, 9)]
    elif emo == "pout": word(56, -4, "HMPF", 14, (255, 130, 150), 8 + 2 * math.sin(t * 4))
    elif emo == "starstruck": [spark(x, y, (5 + 4 * math.sin(t * 6 + 1.7 * k)) * a, c) for k, (x, y, c) in enumerate(((-56, -2, GOLD), (57, -10, WHITE), (60, 20, GOLD), (-60, 24, WHITE), (20, -24, GOLD), (-22, -22, WHITE)))]
    elif emo == "offended": word(56, -4, "TSS", 15, WHITE, 9)
    elif emo == "giggle": [word(sd * 55, -2 - 14 * u, "HIHI", 13, (255, 140, 190), 10 * sd, 1 - u) for sd, u in ((-1, loop(0, 2, .9)), (1, loop(1, 2, .9)))]
    elif emo == "begging": word(57, -4, "BITTE", 14, (255, 190, 210), 8 + 2 * math.sin(t * 5))
    elif emo == "blushing": [p.curve([(x + 2 * math.sin(j * 1.5 + t * 4 + x), -14 - 5 * j) for j in range(4)], None, (255, 160, 170), 2, a=.8 * a) for x in (-16, 0, 16)]

def draw_effects(img, emo, x, y, lt, t, size, side=None):
    """For render.py: x, y = top centre of his head on the PIL frame."""
    side = side or (-1 if x > 760 and img.width == 1080 else 1); oy = y + .143 * size; return over(img, x, oy, size, size, lambda p: effects(p, emo, lt, t, side), (x - 1.05 * size, oy - .75 * size, x + 1.05 * size, oy + 1.0 * size))

from . import faces_more as MORE          # 26 more, registered in FACES, POSTURE, MEANS and BLINKS
