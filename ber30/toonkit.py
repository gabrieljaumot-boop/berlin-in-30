"""Drawing kit for the illustrated scenes (cartoon.py): a skia pen with ink outlines, plus the recurring cast: people, ghosts, animals, vehicles.
Everything is drawn in screen pixels (1080 x 1920). Characters stand on (x, y) = the point between their feet; s = size (1.0 = a person 400 px tall)."""
import functools, math, random
import numpy as np
import skia
from .common import ANTON, MONT, W, H, clamp, ease_out, ease_back, prog

INK = (38, 30, 52); WHITE = (255, 255, 255); RED = (230, 52, 45); YEL = (255, 206, 60); CREAM = (250, 236, 206)

def rgba(c, a=1.0): return skia.Color(int(c[0]), int(c[1]), int(c[2]), int(255 * clamp(a * (c[3] / 255 if len(c) > 3 else 1))))
def mix(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))
def dark(c, k=0.25): return mix(c, (20, 14, 44), k)
def light(c, k=0.3): return mix(c, WHITE, k)
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)

@functools.lru_cache(None)
def _face(path): return skia.Typeface.MakeFromFile(path)
@functools.lru_cache(None)
def _mont(w):
    pos = skia.FontArguments.VariationPosition; co = pos.Coordinates([pos.Coordinate(int.from_bytes(b"wght", "big"), w)])
    a = skia.FontArguments(); a.setVariationDesignPosition(pos(co)); return _face(MONT).makeClone(a)
def skfont(size, kind="anton"):
    f = skia.Font(_face(ANTON) if kind == "anton" else _mont(900), size); f.setSubpixel(True); return f

class Pen:
    """fill = colour, a gradient made with grad(), or None · out = outline colour (None = no outline) · w = outline width · a = opacity."""
    def __init__(s, canvas): s.c = canvas
    def paint(s, col, a=1.0, w=None, blur=0, mode=None):
        q = skia.Paint(AntiAlias=True)
        if isinstance(col, skia.Shader): q.setShader(col); q.setAlphaf(clamp(a))
        else: q.setColor(rgba(col, a))
        if w: q.setStyle(skia.Paint.kStroke_Style); q.setStrokeWidth(w); q.setStrokeCap(skia.Paint.kRound_Cap); q.setStrokeJoin(skia.Paint.kRound_Join)
        if blur: q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        if mode: q.setBlendMode(getattr(skia.BlendMode, "k" + mode))
        return q
    def path(s, d, fill=None, out=INK, w=6, a=1.0, blur=0, mode=None):
        if fill is not None: s.c.drawPath(d, s.paint(fill, a, blur=blur, mode=mode))
        if out is not None and w: s.c.drawPath(d, s.paint(out, a, w=w))
    def rr(s, x0, y0, x1, y1, r=0, fill=None, out=INK, w=6, a=1.0, blur=0, mode=None):
        s.path(skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y0, x1, y1), r, r)), fill, out, w, a, blur, mode)
    def ell(s, x, y, rx, ry=None, fill=None, out=INK, w=6, a=1.0, blur=0, mode=None):
        ry = rx if ry is None else ry; s.path(skia.Path().addOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry)), fill, out, w, a, blur, mode)
    def poly(s, pts, fill=None, out=INK, w=6, a=1.0, blur=0, mode=None, close=True): s.path(poly(pts, close), fill, out, w, a, blur, mode)
    def curve(s, pts, fill=None, out=INK, w=6, a=1.0, close=False, blur=0): s.path(spline(pts, close), fill, out, w, a, blur)
    def line(s, pts, col=INK, w=6, a=1.0, blur=0): s.c.drawPath(poly(pts, False), s.paint(col, a, w=w, blur=blur))
    def limb(s, pts, col, w, out=INK, ow=6):
        """A noodle arm or leg: smooth thick line with an outline."""
        d = spline(pts)
        if out is not None: s.c.drawPath(d, s.paint(out, w=w + 2 * ow))
        s.c.drawPath(d, s.paint(col, w=w))
    def star(s, x, y, r, col, n=5): s.poly([(x + (r if k % 2 == 0 else r * .45) * math.sin(k * math.pi / n), y - (r if k % 2 == 0 else r * .45) * math.cos(k * math.pi / n)) for k in range(2 * n)], col, None)
    def text(s, x, y, t, size, col=INK, kind="anton", a=1.0, out=None, ow=6, max_w=None):
        f = skfont(size, kind); w = f.measureText(t)
        if max_w and w > max_w: size *= max_w / w; f = skfont(size, kind); w = f.measureText(t)
        b = skia.TextBlob.MakeFromString(t, f); yy = y + size * (0.43 if kind == "anton" else 0.36)
        if out is not None: s.c.drawTextBlob(b, x - w / 2, yy, s.paint(out, a, w=ow))
        s.c.drawTextBlob(b, x - w / 2, yy, s.paint(col, a)); return w
    def glow(s, x, y, r, col, a=0.5, mode="Screen", ry=None):
        """Soft pool of light."""
        sh = skia.GradientShader.MakeRadial((0, 0), r, [rgba(col, 1), rgba(col, 0.35), rgba(col, 0)], [0, 0.45, 1])
        with s.at(x, y, sy=(ry or r) / r): q = s.paint(sh, a, mode=mode); s.c.drawCircle(0, 0, r, q)
    def at(s, x=0, y=0, k=1.0, rot=0.0, sx=1.0, sy=1.0): return _At(s.c, x, y, k, rot, sx, sy)
    def image(s, im, x=0, y=0, a=1.0, blur=(0, 0)):
        q = skia.Paint(AntiAlias=True); q.setAlphaf(clamp(a))
        if blur[0] or blur[1]: q.setImageFilter(skia.ImageFilters.Blur(*blur))
        s.c.drawImage(im, x, y, skia.SamplingOptions(skia.FilterMode.kLinear), q)
class _At:
    def __init__(s, c, x, y, k, rot, sx, sy): s.c, s.v = c, (x, y, k, rot, sx, sy)
    def __enter__(s): x, y, k, r, sx, sy = s.v; s.c.save(); s.c.translate(x, y); s.c.rotate(r); s.c.scale(k * sx, k * sy)
    def __exit__(s, *e): s.c.restore()

def poly(pts, close=True):
    d = skia.Path(); d.moveTo(*pts[0])
    for q in pts[1:]: d.lineTo(*q)
    if close: d.close()
    return d
def soft(pts, r):
    """Polygon with rounded corners."""
    d = skia.Path(); n = len(pts)
    for i in range(n):
        (ax, ay), (bx, by), (cx, cy) = pts[i - 1], pts[i], pts[(i + 1) % n]; la, lc = math.hypot(ax - bx, ay - by), math.hypot(cx - bx, cy - by); qa, qc = min(r, la / 2) / la, min(r, lc / 2) / lc
        a = (bx + (ax - bx) * qa, by + (ay - by) * qa); d.moveTo(*a) if i == 0 else d.lineTo(*a); d.quadTo(bx, by, bx + (cx - bx) * qc, by + (cy - by) * qc)
    d.close(); return d
def spline(pts, close=False):
    """Smooth curve through the points."""
    n = len(pts); d = skia.Path(); d.moveTo(*pts[0])
    if n < 3 and not close: d.lineTo(*pts[-1]); return d
    g = (lambda i: pts[i % n]) if close else (lambda i: pts[max(0, min(n - 1, i))])
    for i in range(n if close else n - 1):
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        d.cubicTo(b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (e[0] - b[0]) / 6, c[1] - (e[1] - b[1]) / 6, *c)
    if close: d.close()
    return d
def grad(y0, y1, *cols, x=False):
    """Linear gradient, top to bottom (or left to right with x=True)."""
    a, b = ((y0, 0), (y1, 0)) if x else ((0, y0), (0, y1)); return skia.GradientShader.MakeLinear([a, b], [rgba(c) for c in cols])
def layer(w, h, draw):
    """Draw once, reuse in every frame: returns a skia image."""
    s = skia.Surface(int(w), int(h)); s.getCanvas().clear(0); draw(Pen(s.getCanvas())); return s.makeImageSnapshot()

# ------------------------------------------------------------------ faces
def ol(c): return mix(dark(c, .62), INK, .35)          # outline in a darker shade of the colour itself: softer than black
def inside(p, d):
    """Draw only inside path d (shading, patterns): with inside(p, d): ..."""
    return _In(p.c, d)
class _In:
    def __init__(s, c, d): s.c, s.d = c, d
    def __enter__(s): s.c.save(); s.c.clipPath(s.d, True)
    def __exit__(s, *e): s.c.restore()
IRIS = [(96, 62, 40), (60, 110, 150), (70, 120, 80), (58, 44, 40)]
def eyes(p, x, y, gap, r, look=(0, 0), blink=0.0, mood="open", iris=None):
    for sd in (-1, 1):
        ex = x + sd * gap
        if mood == "happy": p.curve([(ex - r * 1.1, y + r * .45), (ex, y - r * .65), (ex + r * 1.1, y + r * .45)], None, INK, r * .46); continue
        if mood == "closed" or blink > .6:
            p.curve([(ex - r * 1.1, y - r * .1), (ex, y + r * .5), (ex + r * 1.1, y - r * .1)], None, INK, r * .4)
            for k in (-1, 0, 1): p.line([(ex + k * r * .6, y + r * (.42 - .2 * abs(k))), (ex + k * r * .85, y + r * (.85 - .15 * abs(k)))], INK, r * .2)
            continue
        big = 1.35 if mood == "shock" else 1; d = skia.Path().addOval(skia.Rect.MakeLTRB(ex - r * big, y - r * 1.2 * big, ex + r * big, y + r * 1.2 * big)); p.path(d, WHITE, None)
        q = r * (.42 if mood == "shock" else .68); px, py = ex + look[0] * r * .38, y + look[1] * r * .45
        with inside(p, d):
            if iris: p.ell(px, py, q * 1.12, None, iris, dark(iris, .5), q * .16); p.ell(px, py + q * .45, q * .7, q * .4, light(iris, .5), None, a=.6)
            p.ell(px, py, q * (.62 if iris else 1), None, INK, None); p.ell(ex, y - r * 1.5 * big, r * 1.3 * big, r * .75 * big, (40, 30, 70), None, a=.22, blur=r * .15)
        p.ell(px - q * .4, py - q * .45, q * .36, None, WHITE, None); p.ell(px + q * .4, py + q * .4, q * .17, None, WHITE, None, a=.9); p.path(d, None, INK, r * .2)
        p.curve([(ex - r * big * 1.04 * math.cos(math.radians(q_)), y - r * 1.22 * big * math.sin(math.radians(q_))) for q_ in range(18, 163, 18)], None, INK, r * .34)
def brows(p, x, y, gap, r, tilt=0.0, col=INK):
    for sd in (-1, 1): p.curve([(x + sd * (gap + r), y + tilt * r * .5), (x + sd * gap, y - r * .3), (x + sd * (gap - r), y - tilt * r * .6)], None, col, r * .42)
def mouth(p, x, y, w, kind="smile", m=0.0):
    if kind == "smile": p.curve([(x - w, y - w * .15), (x, y + w * .45), (x + w, y - w * .15)], None, INK, max(3, w * .22))
    elif kind == "open":
        d = _dmouth(x, y, w * 1.1, w * (1.05 + .5 * m)); p.path(d, (112, 24, 44), None)
        with inside(p, d): p.rr(x - w * 1.2, y - 2, x + w * 1.2, y + w * .24, 2, WHITE, None); p.ell(x, y + w * (1.0 + .4 * m), w * .7, w * .42, (238, 104, 118), None)
        p.path(d, None, INK, max(3, w * .18))
    elif kind == "o": p.ell(x, y, w * .5, w * .7, (112, 24, 44), INK, max(3, w * .2)); p.ell(x, y + w * .36, w * .3, w * .2, (238, 104, 118), None)
    elif kind == "sad": p.curve([(x - w, y + w * .3), (x, y - w * .25), (x + w, y + w * .3)], None, INK, max(3, w * .22))
    elif kind == "flat": p.line([(x - w * .8, y), (x + w * .8, y)], INK, max(3, w * .22))
def _dmouth(x, y, w, h):
    d = skia.Path(); d.moveTo(x - w, y); d.quadTo(x, y + h * .12, x + w, y); d.cubicTo(x + w, y + h * 1.25, x - w, y + h * 1.25, x - w, y); d.close(); return d

# ------------------------------------------------------------------ people
SKINS = [(255, 216, 182), (242, 192, 152), (208, 150, 110), (156, 104, 72), (118, 78, 56), (252, 206, 174)]
HAIRS = [(66, 44, 44), (128, 78, 46), (228, 174, 88), (44, 40, 54), (200, 98, 52), (190, 190, 202)]
TOPS = [(226, 78, 80), (56, 126, 206), (246, 182, 64), (66, 164, 124), (146, 96, 198), (236, 130, 70), (236, 232, 226), (40, 150, 166)]
STYLES = ["short", "bun", "long", "curly", "cap", "bald", "pony", "beanie"]; CUTS = ["hoodie", "stripes", "jacket", "tee", "shirt", "knit"]
RIM = [(255, 170, 220)]          # colour of the back light on people
NOW = {}          # what is being drawn: set (name), kiez (street furniture asked for by the story); cartoon.frame fills it
SHIFT = [0]          # per-reel offset, so each reel gets its own faces
def look_of(seed):
    q = int(seed); st = STYLES[q % 8]
    return dict(skin=SKINS[(q * 5 + q // 6) % 6], hair=HAIRS[(q * 7 + 1 + q // 5) % 6], top=TOPS[(q * 3 + q // 8) % 8], legs=[(58, 78, 128), (74, 74, 92), (124, 96, 74), (44, 48, 70)][(q * 3 + 1) % 4],
                style=st, beard=st in ("short", "bald", "cap") and q % 3 == 0, glasses=q % 5 == 2, cut=CUTS[(q * 5 + 2) % 6], iris=IRIS[q % 4], shoe=[(240, 240, 244), (214, 70, 66), (60, 50, 64), (244, 196, 70)][q % 4])

def _hand(p, x, y, b, sd, sk):
    """Mitten hand with a thumb; b = direction of the arm."""
    o = ol(sk); ux, uy = sd * math.cos(b), -math.sin(b); tx, ty = x + ux * 4 + uy * 12 * sd, y + uy * 4 - ux * 12 * sd
    p.limb([(x + ux * 2, y + uy * 2), (tx + ux * 6, ty + uy * 6)], sk, 10, o, 3.5); p.ell(x + ux * 8, y + uy * 8, 17, 16, sk, o, 4)
    for k in (-1, 1): p.line([(x + ux * 14 - uy * 5 * k, y + uy * 14 + ux * 5 * k), (x + ux * 22 - uy * 6 * k, y + uy * 22 + ux * 6 * k)], o, 2.6, .7)
def person(p, x, y, s=1.0, seed=0, t=0.0, **k):
    """See _person. Adds the light of the scene (LIGHT) to the whole figure, so nobody looks pasted on the background."""
    lit = k.pop("light", LIGHT[0])
    if not lit: return _person(p, x, y, s, seed, t, **k)
    amb, key, side, aa, ka = lit; R_ = skia.Rect.MakeLTRB(x - 300 * s, y - 640 * s, x + 300 * s, y + 60 * s); p.c.saveLayer(R_, None); _person(p, x, y, s, seed, t, **k)
    def wash(sh, a): q = skia.Paint(BlendMode=skia.BlendMode.kSrcATop); q.setShader(sh); q.setAlphaf(a); p.c.drawRect(R_, q)
    wash(grad(y - 460 * s, y, (*amb, 70), (*amb, 255)), aa); x0, x1 = (x - 110 * s, x + 40 * s) if side < 0 else (x + 110 * s, x - 40 * s); wash(skia.GradientShader.MakeLinear([(x0, y - 420 * s), (x1, y - 240 * s)], [rgba(key, 1), rgba(key, 0)]), ka); p.c.restore()
LIGHT = [None]          # light of the scene: (ambient colour, key colour, side -1 left / 1 right, ambient strength, key strength); set with `with lighting(...)`
class lighting:
    def __init__(s, amb, key, side=-1, aa=.32, ka=.5): s.v = (amb, key, side, aa, ka)
    def __enter__(s): s.old = LIGHT[0]; LIGHT[0] = s.v
    def __exit__(s, *e): LIGHT[0] = s.old
def _pose(dance, t, seed):
    """Body language: (lean, hip x, crouch, head tilt, left foot lift, right foot lift). dance 0 = standing at ease, 1 = full on. Everyone has their own move."""
    w = t * 6.6; h = seed * 2.399; m = int(seed) % 5; d = dance; b = abs(math.sin(w))
    rest = (1.3 * math.sin(t * 1.1 + h), 4 * math.sin(h), 0, 3.2 * math.sin(t * .9 + h * 1.7), 0, 0)
    mv = [(9 * math.sin(w), 16 * math.sin(w), 14 * b, -12 * math.sin(w), 0, 0),                                        # side to side
          (4 * math.sin(w / 2), 8 * math.sin(w / 2), 26 * b, 9 * math.sin(w), 0, 0),                                    # deep bounce
          (-7 + 5 * math.sin(w), 10, 10 * b, 14 + 5 * math.sin(w), max(0, math.sin(w)) * 46, 0),                        # stomp left
          (7 + 5 * math.sin(w), -10, 10 * b, -14 + 5 * math.sin(w), 0, max(0, -math.sin(w)) * 46),                      # stomp right
          (13 * math.sin(w / 2), -14 * math.sin(w / 2), 8 + 8 * b, -8 * math.sin(w / 2 + .6), max(0, math.sin(w / 2)) * 30, max(0, -math.sin(w / 2)) * 30)][m]     # swing
    return tuple(a * (1 - d) + c * d for a, c in zip(rest, mv))
def raver(seed):
    """Clothes, hair and make-up for a night out: pass as person(..., **raver(k)). 12 different people."""
    P = [dict(style="mohawk", hair=(255, 90, 170), cut="vest", top=(44, 40, 54), legs_col=(46, 42, 58), shoe="boot", shades=True, beard=False, glasses=False),
         dict(style="buns", hair=(120, 220, 210), cut="mesh", top=(34, 30, 44), legs_col=(92, 70, 150), wide=True, shoe="platform", glitter=(130, 240, 255), beard=False),
         dict(style="bald", cut="harness", top=(38, 34, 46), legs_col=(34, 32, 42), shoe="boot", beard=True, hair=(60, 44, 44), glasses=False),
         dict(style="bob", hair=(34, 30, 44), cut="sequin", top=(196, 200, 222), legs_col=(30, 28, 40), shoe="boot", glitter=(255, 214, 120), beard=False),
         dict(style="afro", hair=(58, 40, 40), cut="puffer", top=(240, 120, 60), legs_col=(52, 60, 96), wide=True, beard=False),
         dict(style="short", hair=(236, 236, 226), cut="tank", top=(236, 236, 230), legs_col=(120, 128, 92), wide=True, shoe="boot", shades=True, beard=False, glasses=False),
         dict(style="braids", hair=(52, 36, 40), cut="mesh", top=(210, 60, 120), legs_col=(38, 34, 48), shoe="platform", glitter=(255, 120, 200), beard=False),
         dict(style="bucket", hair=(150, 96, 56), cut="puffer", top=(80, 170, 160), legs_col=(60, 56, 74), beard=False),
         dict(style="long", hair=(70, 60, 200), cut="harness", top=(60, 50, 84), legs_col=(30, 28, 42), shoe="platform", beard=False, glasses=False),
         dict(style="curly", hair=(214, 110, 60), cut="sequin", top=(230, 150, 70), legs_col=(70, 50, 70), wide=True, glitter=(255, 230, 150), beard=False),
         dict(style="undercut", hair=(110, 230, 130), cut="tank", top=(40, 36, 50), legs_col=(150, 50, 60), shoe="boot", beard=False),
         dict(style="bun", hair=(80, 54, 50), cut="vest", top=(180, 70, 70), legs_col=(44, 42, 60), wide=True, shades=True, beard=True, glasses=False)]
    return dict(P[int(seed) % 12], extra=2 if int(seed) % 4 == 1 else 9)
def _person(p, x, y, s=1.0, seed=0, t=0.0, **k):
    """Draws the caricatures (caricatura.neighbour, 1 Jan 2027); the signature is the one of _person_old below."""
    from .caricatura import neighbour
    neighbour(p, x, y, s, seed, t, shift=SHIFT[0], **k)
def _person_old(p, x, y, s=1.0, seed=0, t=0.0, walk=0.0, arms=(-60, -60), face="smile", eyes_="open", look=(0, 0), flip=False, sit=False, hold=None, legs=True, talk=0.0, brow=0.0, dance=0.0, **over):
    """A cartoon neighbour. arms: angle of (left, right) arm, -90 = hanging, 0 = straight out, 90 = up. walk: 0..1 stride. hold: function(p, x, y) drawn in the right hand. brow: >0 cross, <0 worried.
    Appearance comes from `seed`; override with skin, hair, top, legs_col, style, beard, glasses, cut (hoodie, stripes, jacket, tee, shirt, knit)."""
    L = dict(look_of(seed + SHIFT[0])); L.update({k: v for k, v in over.items() if v is not None}); sk, hr, tp, cut = L["skin"], L["hair"], L["top"], L["cut"]; lg = L.get("legs_col", L["legs"]); so, to, lo = ol(sk), ol(tp), ol(lg)
    st = math.sin(t * 9 + seed); bob = abs(st) * 10 * walk + 2.5 * math.sin(t * 2.6 + seed * 1.7); short = cut in ("tee", "mesh", "harness", "tank", "sequin", "vest"); ln, hipx, cr, tilt, fl_, fr_ = _pose(0 if sit or walk else dance, t, seed); leg_w = 44 if L.get("wide") else 33; boot = L["shoe"] if isinstance(L["shoe"], str) else None
    def shoe(cx, cy):
        if boot:
            bc = (40, 36, 48) if boot == "boot" else (70, 62, 84); hgt = 0 if boot == "boot" else 12; cy -= hgt; p.path(soft([(cx - 21, cy - 54), (cx + 19, cy - 54), (cx + 21, cy - 24), (cx + 38, cy - 14), (cx + 40, cy), (cx - 23, cy)], 9), bc, ol(bc), 4.5); p.line([(cx - 14, cy - 48), (cx - 14, cy - 8)], light(bc, .3), 4, .7)
            [p.line([(cx - 2, cy - 48 + 9 * k), (cx + 14, cy - 46 + 9 * k)], light(bc, .55), 3) for k in range(4)]; p.rr(cx - 26, cy - 5, cx + 43, cy + 3 + hgt, 4, dark(bc, .35) if boot == "boot" else (236, 232, 240), INK, 3.5); [p.line([(cx - 16 + 13 * k, cy - 1), (cx - 16 + 13 * k, cy + 2 + hgt)], INK, 2, .5) for k in range(5)]; return
        if L.get("bare"):
            sk = L["skin"]; p.path(spline([(cx - 20, cy), (cx - 21, cy - 24), (cx - 2, cy - 27), (cx + 16, cy - 15), (cx + 36, cy - 10), (cx + 38, cy)], True), sk, ol(sk), 4.5); [p.line([(cx + 22 + 6 * z, cy - 10), (cx + 23 + 6 * z, cy - 3)], ol(sk), 2) for z in range(2)]; return
        p.path(spline([(cx - 22, cy - 2), (cx - 22, cy - 24), (cx - 2, cy - 28), (cx + 16, cy - 16), (cx + 33, cy - 9), (cx + 34, cy - 3)], True), L["shoe"], ol(L["shoe"]), 4.5); p.rr(cx - 24, cy - 6, cx + 37, cy + 2, 4, WHITE, INK, 3.5)
        for k in range(2): p.line([(cx + 2 + k * 8, cy - 24 + k * 6), (cx + 10 + k * 8, cy - 19 + k * 5)], INK, 2.6, .7)
    with p.at(x, y, s, sx=-1 if flip else 1):
        if legs:
            for sd in (-1, 1):
                if sit: K = [(sd * 24, -120), (sd * 30 + 6, -84), (sd * 30 + 6, -20)]; f, lift = 6, 0
                else: f = sd * st * 46 * walk; lift = max(0, sd * math.cos(t * 9 + seed)) * 22 * walk; up_ = fl_ if sd < 0 else fr_; lift += up_; K = [(sd * 24 + hipx, -128 - bob + cr), (sd * (28 + cr * .5 + up_ * .35) + f * .4 + hipx * .5, -66 - up_ * .8 + cr * .3), (sd * (27 + 7 * dance) + f, -24 - lift)]
                p.limb(K, lg if sd > 0 else dark(lg, .16), leg_w, lo, 4.5); p.curve([(K[0][0] + sd * 9, K[0][1] + 14), (K[1][0] + sd * 8, K[1][1]), (K[2][0] + sd * 10, K[2][1] - 4)], None, dark(lg, .4), 5, .5); [p.curve([(K[1][0] - 13, K[1][1] + q), (K[1][0], K[1][1] + q + 5), (K[1][0] + 12, K[1][1] + q - 2)], None, dark(lg, .45), 3, .6) for q in (-4, 7)]; p.limb([(a - 8, b) for a, b in K], light(lg, .16), 5, None)
                p.line([(K[2][0] - 17, K[2][1] - 6), (K[2][0] + 17, K[2][1] - 6)], light(lg, .3), 5); shoe(K[2][0], (0 if sit else -lift))
        yb = -bob; sway = 3 * math.sin(t * 1.9 + seed); hx, hy = sway, -318 + yb
        p.c.save(); p.c.translate(hipx, cr - 116); p.c.rotate(ln); p.c.translate(0, 116)
        def tilted(on): (p.c.save(), p.c.translate(0, -262), p.c.rotate(tilt), p.c.translate(0, 262)) if on else p.c.restore()
        def arm(sd, ang):
            a = math.radians(ang + 5 * math.sin(t * 3 + seed + sd)); x0, y0 = sd * 45, -230 + yb; z_ = clamp((ang - 25) / 30); L_ = 46 + 13 * z_; x1, y1 = x0 + sd * L_ * math.cos(a), y0 - L_ * math.sin(a); b = a + math.radians(22 - 14 * z_)
            x2, y2 = x1 + sd * (L_ - 2) * math.cos(b), y1 - (L_ - 2) * math.sin(b); c = tp if sd > 0 else dark(tp, .12)
            if short:
                p.limb([(x0, y0), (x1, y1), (x2, y2)], sk, 22, so, 4); p.limb([(x0, y0 - 5), (x1, y1 - 5), (x2, y2 - 4)], light(sk, .35), 4, None)
                if cut in ("tee", "harness"): p.limb([(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2), ((x0 + 2 * x1) / 3, (y0 + 2 * y1) / 3)], c, 32, to, 4.5)
                elif cut == "mesh":
                    for k in range(7): u = k / 6; q0, q1 = (x0 + (x1 - x0) * min(1, 2 * u), y0 + (y1 - y0) * min(1, 2 * u)), 0; q0 = (q0[0] + (x2 - x1) * max(0, 2 * u - 1), q0[1] + (y2 - y1) * max(0, 2 * u - 1)); p.line([(q0[0] - 9, q0[1] - 8), (q0[0] + 9, q0[1] + 8)], tp, 2.6, .85); p.line([(q0[0] + 9, q0[1] - 8), (q0[0] - 9, q0[1] + 8)], tp, 2.6, .85)
                else: p.ell(x0 - sd * 3, y0 - 2, 14, 15, sk, None)
                if L.get("glitter") or cut in ("vest", "harness"): q = (x1 * .25 + x2 * .75, y1 * .25 + y2 * .75); nx, ny = math.sin(b) * sd, math.cos(b); [p.line([(q[0] - nx * 12 + k * 5 * sd * math.cos(b), q[1] - ny * 12 - k * 5 * math.sin(b)), (q[0] + nx * 12 + k * 5 * sd * math.cos(b), q[1] + ny * 12 - k * 5 * math.sin(b))], c_, 5) for k, c_ in enumerate(((255, 206, 60), (255, 90, 160), (90, 220, 230)))]
            else:
                p.limb([(x0, y0), (x1, y1), (x2, y2)], c, 28, to, 4.5); p.limb([(x0, y0 - 6), (x1, y1 - 6), (x2, y2 - 5)], light(c, .2), 4, None)
                nx, ny = math.sin(b) * sd, math.cos(b); p.line([(x2 - nx * 12, y2 - ny * 12), (x2 + nx * 12, y2 + ny * 12)], light(c, .35) if cut != "jacket" else dark(c, .35), 9)
            _hand(p, x2 + sd * 5 * math.cos(b), y2 - 5 * math.sin(b), b, sd, sk); return x2, y2
        if arms[0] < 40: arm(-1, arms[0])
        ho = ol(hr); tilted(True)
        if L["style"] == "braids":
            for sd in (-1, 1): [(p.ell(hx + sd * (58 + 3 * k + 5 * math.sin(t * 5 + k * .5) * dance), hy + 4 + 21 * k, 13 - k * .6, 14, hr, ho, 4), p.curve([(hx + sd * (58 + 3 * k) - 8, hy + 2 + 21 * k), (hx + sd * (58 + 3 * k) + 2, hy + 8 + 21 * k)], None, light(hr, .3), 3, .8)) for k in range(7)]; p.ell(hx + sd * 78, hy + 146, 9, None, (255, 206, 60), ol((230, 170, 40)), 3)
        if L["style"] == "afro": [p.ell(hx + 74 * math.cos(q * .5236), hy - 26 + 70 * math.sin(q * .5236), 34, None, hr, ho, 5) for q in range(12)]; p.ell(hx, hy - 26, 84, 80, hr, None)
        if L["style"] == "bob": d = spline([(hx - 62, hy - 14), (hx - 74, hy + 30), (hx - 70, hy + 62), (hx, hy + 58), (hx + 70, hy + 62), (hx + 74, hy + 30), (hx + 62, hy - 14)], True); p.path(d, dark(hr, .1), ho, 5)
        if L["style"] == "long":
            d = spline([(hx - 62, hy - 14), (hx - 76, hy + 56), (hx - 62, hy + 104), (hx - 20, hy + 96), (hx + 20, hy + 96), (hx + 62, hy + 104), (hx + 76, hy + 56), (hx + 62, hy - 14)], True); p.path(d, dark(hr, .15), ho, 5)
        if L["style"] == "pony":
            p.curve([(hx + 40, hy - 52), (hx + 92, hy - 60 + 8 * st * walk), (hx + 112, hy + 6), (hx + 96, hy + 48 + 6 * math.sin(t * 3)), (hx + 74, hy + 10), (hx + 58, hy - 20)], hr, ho, 5, close=True); p.curve([(hx + 66, hy - 44), (hx + 92, hy - 22), (hx + 94, hy + 20)], None, light(hr, .3), 4, .8); p.ell(hx + 52, hy - 44, 9, 14, RED, ol(RED), 3.5)
        tilted(False); p.limb([(0, -262 + yb), (hx * .5, -240 + yb)], dark(sk, .14), 32, so, 4)                                    # neck
        B = spline([(-48, -246 + yb), (-20, -256 + yb), (20, -256 + yb), (48, -246 + yb), (56, -180 + yb), (52, -112 + yb), (0, -104 + yb), (-52, -112 + yb), (-56, -180 + yb)], True); p.path(B, tp, None)
        with inside(p, B):
            if cut in ("mesh", "vest"): p.rr(-70, -270 + yb, 70, -90 + yb, 0, sk, None); p.curve([(-26, -196 + yb), (0, -190 + yb), (26, -196 + yb)], None, dark(sk, .25), 4, .6); p.ell(0, -130 + yb, 4, 6, dark(sk, .4), None)
            if cut == "mesh": [(p.line([(-80 + 15 * k, -260 + yb), (20 + 15 * k, -100 + yb)], tp, 2.8, .85), p.line([(80 - 15 * k, -260 + yb), (-20 - 15 * k, -100 + yb)], tp, 2.8, .85)) for k in range(-6, 12)]; p.path(spline([(-60, -226 + yb), (0, -214 + yb), (60, -226 + yb), (58, -172 + yb), (0, -164 + yb), (-58, -172 + yb)], True), tp, to, 4)
            if cut == "vest": [(p.path(soft([(sd * 16, -262 + yb), (sd * 70, -262 + yb), (sd * 70, -92 + yb), (sd * 22, -98 + yb)], 6), tp, to, 5), [p.ell(sd * (34 + 11 * (k % 2)), -232 + 15 * k + yb, 3.4, None, (230, 226, 236), None) for k in range(8)]) for sd in (-1, 1)]
            if cut == "sequin": [p.ell(-58 + 11 * i + (5 if j % 2 else 0), -248 + 10.5 * j + yb, 5.4, None, mix(dark(tp, .45), WHITE, .5 + .5 * math.sin(t * 8 + i * 1.9 + j * 2.7)), None) for j in range(15) for i in range(12)]
            if cut == "puffer": [(p.rr(-66, -254 + 27 * k + yb, 66, -229 + 27 * k + yb, 12, light(tp, .08), None), p.line([(-50, -246 + 27 * k + yb), (30, -246 + 27 * k + yb)], light(tp, .55), 5, .7), p.line([(-66, -229 + 27 * k + yb), (66, -229 + 27 * k + yb)], dark(tp, .4), 4.5)) for k in range(6)]; p.line([(0, -256 + yb), (0, -100 + yb)], dark(tp, .5), 5)
            if cut == "harness": q = (24, 20, 30) if sum(tp) > 170 else (196, 60, 80); [(p.line([(sd * 46, -250 + yb), (0, -186 + yb)], q, 11), p.line([(sd * 60, -150 + yb), (0, -186 + yb)], q, 11)) for sd in (-1, 1)]; p.line([(-60, -124 + yb), (60, -124 + yb)], q, 11); p.ell(0, -186 + yb, 12, None, None, (226, 226, 236), 6); [p.ell(a, b + yb, 3, None, (226, 226, 236), None) for a, b in ((-32, -230), (32, -230), (-34, -166), (34, -166), (-30, -124), (0, -124), (30, -124))]
            if cut == "tank": [p.ell(sd * 58, -238 + yb, 26, 40, sk, to, 4) for sd in (-1, 1)]; p.ell(0, -258 + yb, 26, 26, sk, to, 4)
            if cut == "stripes":
                for k in range(6): p.line([(-64, -232 + yb + 24 * k), (0, -227 + yb + 24 * k), (64, -232 + yb + 24 * k)], light(tp, .72) if sum(tp) < 640 else (60, 80, 140), 10)
            if cut == "knit":
                for k in range(3): p.line([(-64 + 16 * j, -206 + yb + 30 * k + (6 if j % 2 else -6)) for j in range(9)], light(tp, .5), 6)
                p.rr(-60, -124 + yb, 60, -100 + yb, 0, dark(tp, .18), None)
            if cut == "shirt":
                for k in range(-2, 3): p.line([(k * 24, -260 + yb), (k * 24, -100 + yb)], light(tp, .4), 4, .7)
                for k in range(5): p.line([(-64, -236 + yb + k * 28), (64, -236 + yb + k * 28)], dark(tp, .22), 4, .5)
            p.path(spline([(18, -264 + yb), (34, -190 + yb), (24, -100 + yb), (80, -96 + yb), (80, -264 + yb)], True), dark(tp, .5), None, a=.30, blur=5); p.ell(-30, -214 + yb, 16, 34, light(tp, .5), None, a=.35, blur=9); p.ell(0, -252 + yb, 52, 20, dark(tp, .7), None, a=.35, blur=6)
            for q in ([(-50, -150 + yb), (-22, -138 + yb), (-6, -146 + yb)], [(52, -168 + yb), (28, -152 + yb), (10, -156 + yb)], [(-46, -128 + yb), (-10, -118 + yb), (30, -126 + yb)], [(-44, -214 + yb), (-34, -196 + yb), (-38, -178 + yb)]): p.curve(q, None, dark(tp, .45), 4, .5)
            p.curve([(-50, -240 + yb), (-55, -180 + yb), (-50, -114 + yb)], None, light(tp, .65), 6, .65); p.curve([(52, -236 + yb), (56, -180 + yb), (52, -116 + yb)], None, RIM[0], 7, .55)
        p.path(B, None, to, 5)
        if cut == "hoodie":
            p.curve([(-46, -248 + yb), (0, -222 + yb), (46, -248 + yb), (34, -268 + yb), (0, -256 + yb), (-34, -268 + yb)], light(tp, .14), to, 4.5, close=True); p.path(spline([(-30, -142 + yb), (30, -142 + yb), (40, -112 + yb), (-40, -112 + yb)], True), light(tp, .12), to, 4)
            for sd in (-1, 1): p.line([(sd * 13, -230 + yb), (sd * 14, -198 + yb + 2 * math.sin(t * 5))], WHITE, 4)
        elif cut == "jacket":
            p.poly([(-15, -254 + yb), (15, -254 + yb), (11, -108 + yb), (-11, -108 + yb)], light(tp, .8), to, 4)
            for sd in (-1, 1): p.poly([(sd * 12, -256 + yb), (sd * 34, -254 + yb), (sd * 28, -212 + yb), (sd * 12, -196 + yb)], light(tp, .16), to, 4); p.rr(min(sd * 22, sd * 42), -150 + yb, max(sd * 22, sd * 42), -142 + yb, 3, dark(tp, .4), None)
        elif cut == "shirt":
            p.line([(0, -240 + yb), (0, -108 + yb)], to, 3.5); [p.ell(0, -222 + yb + 28 * k, 3.6, None, WHITE, to, 2) for k in range(4)]
            for sd in (-1, 1): p.poly([(0, -244 + yb), (sd * 26, -260 + yb), (sd * 30, -232 + yb)], light(tp, .4), to, 4)
        elif cut == "puffer": p.rr(-40, -274 + yb, 40, -246 + yb, 13, light(tp, .1), to, 4.5)
        elif cut in ("tee", "stripes", "knit"): p.curve([(-24, -254 + yb), (0, -238 + yb), (24, -254 + yb)], None, light(tp, .35), 7); 
        if cut == "tee": p.star(0, -186 + yb, 20, light(tp, .75))
        # what they carry: chosen by the look number, so a person always has the same things
        ex_ = L.get("extra", (int(seed + SHIFT[0]) * 7 + 3) % 6)
        if ex_ == 0:                                                               # crossbody bag
            bc = [(60, 48, 60), (150, 90, 60), (210, 80, 90), (60, 120, 130)][int(seed) % 4]; p.line([(-34, -250 + yb), (44, -138 + yb)], ol(bc), 13); p.line([(-34, -250 + yb), (44, -138 + yb)], bc, 7); p.rr(20, -152 + yb, 66, -112 + yb, 8, bc, ol(bc), 4.5); p.rr(20, -152 + yb, 66, -136 + yb, 7, light(bc, .2), ol(bc), 3.5); p.ell(43, -136 + yb, 4, None, (244, 214, 120), None)
        elif ex_ == 1 and cut != "hoodie":                                         # scarf
            q = [(224, 96, 80), (240, 190, 80), (90, 160, 190), (150, 110, 190)][int(seed) % 4]; p.path(spline([(-44, -262 + yb), (0, -242 + yb), (44, -262 + yb), (46, -236 + yb), (0, -216 + yb), (-46, -236 + yb)], True), q, ol(q), 4.5); p.path(soft([(8, -230 + yb), (36, -236 + yb), (38, -172 + yb), (14, -168 + yb)], 5), dark(q, .08), ol(q), 4.5); [p.line([(16 + 6 * k, -168 + yb), (16 + 6 * k, -158 + yb)], q, 4) for k in range(4)]; [p.line([(12, -214 + 14 * k + yb), (36, -218 + 14 * k + yb)], light(q, .5), 4) for k in range(3)]
        elif ex_ == 2:                                                             # chain with a pendant
            p.curve([(-22, -250 + yb), (0, -214 + yb), (22, -250 + yb)], None, (150, 110, 40), 5.5); p.curve([(-22, -250 + yb), (0, -214 + yb), (22, -250 + yb)], None, (250, 214, 110), 3); p.ell(0, -210 + yb, 7, None, (250, 214, 110), (150, 110, 40), 2.5)
        elif ex_ == 3:                                                             # headphones round the neck
            q = (52, 48, 66); p.curve([(-42, -246 + yb), (0, -228 + yb), (42, -246 + yb)], None, q, 10); [(p.rr(sd * 40 - 13, -262 + yb, sd * 40 + 13, -226 + yb, 8, light(q, .15), INK, 4), p.rr(sd * 40 - 6, -254 + yb, sd * 40 + 6, -234 + yb, 4, (255, 90, 150), None)) for sd in (-1, 1)]
        elif ex_ == 4 and cut in ("jacket", "shirt", "hoodie"):                    # button badges
            for k, q in enumerate(((255, 206, 60), (90, 200, 220), (255, 100, 150))): p.ell(-38 + 13 * (k % 2), -206 + 15 * k + yb, 7, None, q, INK, 2.5)
        # head
        tilted(True)
        for sd in (-1, 1): p.ell(hx + sd * 59, hy + 8, 11, 14, sk, so, 4); p.ell(hx + sd * 60, hy + 9, 5, 7, dark(sk, .2), None)
        F = spline([(hx - 58, hy - 8), (hx - 46, hy - 50), (hx, hy - 66), (hx + 46, hy - 50), (hx + 58, hy - 8), (hx + 48, hy + 38), (hx, hy + 62), (hx - 48, hy + 38)], True); p.path(F, sk, None)
        with inside(p, F):
            p.ell(hx + 66, hy + 14, 44, 74, dark(sk, .5), None, a=.26, blur=9); p.ell(hx, hy - 58, 62, 30, dark(sk, .6), None, a=.24, blur=6); p.ell(hx - 22, hy + 6, 20, 28, WHITE, None, a=.18, blur=9); p.curve([(hx + 40, hy - 44), (hx + 56, hy - 6), (hx + 45, hy + 38), (hx + 8, hy + 58)], None, RIM[0], 6, .55); p.ell(hx, hy + 50, 26, 9, dark(sk, .5), None, a=.25, blur=4)
            for sd in (-1, 1): p.ell(hx + sd * 37 + look[0] * 4, hy + 24, 13, 9, (240, 86, 100), None, a=.42, blur=4)
            if L["beard"]:
                p.path(spline([(hx - 66, hy + 2), (hx - 48, hy + 22), (hx - 24, hy + 18), (hx, hy + 14), (hx + 24, hy + 18), (hx + 48, hy + 22), (hx + 66, hy + 2), (hx + 60, hy + 74), (hx - 60, hy + 74)], True), hr, None); [p.line([(hx - 40 + 16 * k, hy + 38), (hx - 38 + 15 * k, hy + 50)], light(hr, .25), 3, .7) for k in range(6)]
        p.path(F, None, so, 5)
        bl = 1.0 if (t * .37 + seed * .31) % 1 < .04 else 0.0; ex = hx + look[0] * 6
        eyes(p, ex, hy, 22, 12, look, bl, eyes_, L["iris"]); brows(p, ex, hy - (27 if eyes_ == "shock" else 21), 22, 12, brow, dark(hr, .2)); p.curve([(ex - 2 + look[0] * 3, hy + 10), (ex + 5 + look[0] * 3, hy + 18), (ex - 3 + look[0] * 3, hy + 21)], None, dark(sk, .38), 4)
        _hair(p, hx, hy, hr, L["style"], tp)
        if L.get("glitter"): g_ = L["glitter"]; [p.star(hx + sd * (34 + 7 * (k % 2)), hy + 14 + 8 * k, (7 - k) * (.75 + .35 * math.sin(t * 9 + k * 2 + sd)), g_, 4) for sd in (-1, 1) for k in range(3)]; [p.curve([(ex + sd * 12, hy - 15), (ex + sd * 24, hy - 21), (ex + sd * 38, hy - 13)], None, g_, 5, .75) for sd in (-1, 1)] if eyes_ != "shock" else None
        if L.get("shades"): p.path(soft([(ex - 52, hy - 16), (ex, hy - 11), (ex + 52, hy - 16), (ex + 46, hy + 13), (ex + 12, hy + 14), (ex, hy + 2), (ex - 12, hy + 14), (ex - 46, hy + 13)], 8), grad(hy - 16, hy + 14, (30, 26, 50), (150, 70, 170)), INK, 5); [p.line([(ex + sd * 28 - 9, hy + 6), (ex + sd * 28 + 5, hy - 9)], WHITE, 5, .75) for sd in (-1, 1)]
        elif L["glasses"]:
            for sd in (-1, 1): p.ell(ex + sd * 23, hy + 1, 20, 19, (190, 226, 255), None, a=.25); p.ell(ex + sd * 23, hy + 1, 20, 19, None, (60, 40, 60), 5); p.line([(ex + sd * 23 - 9, hy - 6), (ex + sd * 23 - 3, hy - 11)], WHITE, 4, .8)
            p.curve([(ex - 5, hy - 1), (ex, hy - 4), (ex + 5, hy - 1)], None, (60, 40, 60), 5)
        p.ell(ex + 1, hy + 12, 5, 4, WHITE, None, a=.45)                              # light on the nose
        if L["style"] in ("bun", "long", "pony", "curly") and int(seed) % 2: [(p.ell(hx + sd * 60, hy + 27, 7, None, None, (180, 130, 40), 5), p.ell(hx + sd * 60, hy + 27, 7, None, None, (255, 220, 120), 2.6)) for sd in (-1, 1)]
        mouth(p, ex, hy + 34, 14, face, talk)
        tilted(False)
        if arms[0] >= 40: arm(-1, arms[0])
        x2, y2 = arm(1, arms[1])
        if hold: hold(p, x2 + 10, y2)
        p.c.restore()
def _hair(p, x, y, c, style, top):
    o = ol(c)
    if style == "bald": p.curve([(x - 30, y - 46), (x - 12, y - 53)], None, WHITE, 6, .6); return
    if style == "mohawk": [p.path(spline([(x + a - 15, y - 58 + abs(a) * .25), (x + a * 1.7 - 5, y - 132 + abs(a) * .8), (x + a * 1.8 + 4, y - 128 + abs(a) * .8), (x + a + 15, y - 58 + abs(a) * .25)], True), mix(c, WHITE, .2 * (k % 2)), o, 4.5) for k, a in enumerate((-36, 36, -18, 18, 0))]; [p.ell(x + sd * 52, y - 34, 9, 15, dark(c, .5), None, a=.3, blur=3) for sd in (-1, 1)]; return
    if style == "undercut":
        d = spline([(x - 52, y - 34), (x - 58, y - 62), (x - 20, y - 88), (x + 44, y - 80), (x + 78, y - 38), (x + 70, y + 8), (x + 48, y - 22), (x + 6, y - 40)], True); [p.ell(x - 52 + 3 * k, y - 22 + 5 * k, 5, 9, dark(c, .55), None, a=.35, blur=2) for k in range(3)]; p.path(d, c, o, 5); [p.curve([(x - 40 + 10 * k, y - 62), (x + 6 + 12 * k, y - 74 + 5 * k), (x + 50 + 5 * k, y - 32 + 6 * k)], None, light(c, .35), 4, .7) for k in range(3)]; return
    if style == "bucket":
        q = top; qo = ol(q); [p.curve([(x + sd * 56, y - 20), (x + sd * 63, y + 8), (x + sd * 50, y + 2)], c, o, 4, close=True) for sd in (-1, 1)]; p.path(soft([(x - 48, y - 28), (x - 40, y - 82), (x + 40, y - 82), (x + 48, y - 28)], 16), q, qo, 5); p.path(spline([(x - 48, y - 40), (x, y - 34), (x + 48, y - 40), (x + 84, y - 10), (x, y - 20), (x - 84, y - 10)], True), light(q, .12), qo, 5); [p.curve([(x - 70 + 8 * k, y - 17 - 5 * k), (x, y - 27 - 4 * k), (x + 70 - 8 * k, y - 17 - 5 * k)], None, dark(q, .3), 2.6, .7) for k in range(3)]; p.star(x + 16, y - 60, 12, light(q, .7)); return
    if style in ("leathercap", "tophat"):
        q, bnd = ((34, 30, 44), (20, 18, 28)) if style == "leathercap" else ((30, 28, 40), (190, 40, 60)); [p.curve([(x + sd * 58, y - 24), (x + sd * 62, y + 2), (x + sd * 52, y - 4)], c, o, 4, close=True) for sd in (-1, 1)]
        if style == "leathercap": p.path(spline([(x - 60, y - 36), (x - 80, y - 74), (x, y - 100), (x + 80, y - 74), (x + 60, y - 36)], True), q, INK, 5); p.curve([(x - 56, y - 76), (x, y - 90), (x + 40, y - 84)], None, light(q, .5), 6, .7); p.path(spline([(x - 58, y - 38), (x, y - 44), (x + 58, y - 38), (x + 50, y - 16), (x, y - 10), (x - 50, y - 16)], True), bnd, INK, 5); p.line([(x - 50, y - 40), (x + 50, y - 40)], (214, 218, 230), 5); p.star(x, y - 62, 12, (226, 226, 236))
        else: p.rr(x - 46, y - 136, x + 46, y - 34, 7, q, INK, 5); p.rr(x - 46, y - 58, x + 46, y - 40, 0, bnd, None); p.line([(x - 34, y - 126), (x - 34, y - 64)], light(q, .5), 6, .6); p.ell(x, y - 34, 78, 13, q, INK, 5)
        return
    if style in ("cap", "beanie"):
        q = dark(top, .3) if style == "cap" else [(92, 104, 132), (74, 128, 140), (150, 116, 168)][int(sum(top)) % 3]; qo = ol(q)
        for sd in (-1, 1): p.curve([(x + sd * 58, y - 26), (x + sd * 62, y - 2), (x + sd * 52, y - 6)], c, o, 4, close=True)
        d = spline([(x - 63, y - 18), (x - 56, y - 56), (x, y - 84), (x + 56, y - 56), (x + 63, y - 18), (x, y - 26)], True); p.path(d, q, None)
        with inside(p, d):
            p.ell(x + 62, y - 40, 40, 56, dark(q, .6), None, a=.35, blur=8); p.ell(x - 26, y - 62, 20, 12, WHITE, None, a=.28, blur=5)
            for k in range(-3, 4): p.curve([(x + k * 9, y - 84), (x + k * 17, y - 54), (x + k * 19, y - 14)], None, dark(q, .25), 3.5, .8 if style == "beanie" or k % 3 == 0 else 0)
        p.path(d, None, qo, 5)
        if style == "cap": p.path(spline([(x + 2, y - 28), (x + 50, y - 34), (x + 104, y - 18), (x + 98, y - 8), (x + 40, y - 14)], True), dark(q, .15), qo, 5); p.ell(x, y - 82, 6, None, q, qo, 4)
        else:
            p.rr(x - 66, y - 36, x + 66, y - 10, 11, dark(q, .15), qo, 5); [p.line([(x - 54 + 12 * k, y - 32), (x - 54 + 12 * k, y - 14)], qo, 2.6, .5) for k in range(10)]
        return
    if style == "curly":
        P = [(x + 57 * math.cos(math.radians(184 + k * 19.6)), y - 10 + 57 * math.sin(math.radians(184 + k * 19.6)), 21 + 4 * (k % 2)) for k in range(10)] + [(x - 26, y - 46, 20), (x + 4, y - 52, 22), (x + 32, y - 44, 19)]
        for a, b, r in P: p.ell(a, b, r, None, c, o, 5)
        for a, b, r in P: p.ell(a, b, r - 2, None, c, None)
        for a, b, r in P: p.curve([(a - r * .5, b - r * .1), (a - r * .1, b - r * .5), (a + r * .4, b - r * .2)], None, light(c, .32), 4, .75); p.curve([(a - r * .2, b + r * .3), (a + r * .3, b + r * .4)], None, dark(c, .35), 3, .6)
        return
    if style == "buns": [(p.ell(x + sd * 44, y - 72, 25, None, c, o, 5), p.curve([(x + sd * 44 - 13, y - 78), (x + sd * 44, y - 86), (x + sd * 44 + 13, y - 76)], None, light(c, .5), 4, .8), p.curve([(x + sd * 44 - 12, y - 66), (x + sd * 44 + 2, y - 62), (x + sd * 44 + 12, y - 68)], None, dark(c, .3), 3.5, .7)) for sd in (-1, 1)]
    if style == "afro": [p.ell(x + 60 * math.cos(math.radians(190 + 20 * k)), y - 26 + 44 * math.sin(math.radians(190 + 20 * k)), 24, None, c, None) for k in range(9)]; [p.curve([(x + a - 7, y + b), (x + a, y + b - 6), (x + a + 7, y + b)], None, light(c, .3), 3.5, .8) for a, b in ((-62, -60), (-30, -84), (8, -92), (44, -78), (70, -48), (-10, -62), (28, -60))]; return
    if style == "bob": d = spline([(x - 64, y + 34), (x - 66, y - 34), (x - 32, y - 72), (x + 6, y - 78), (x + 42, y - 68), (x + 66, y - 34), (x + 64, y + 34), (x + 50, y + 20), (x + 50, y - 22), (x, y - 27), (x - 50, y - 22), (x - 50, y + 20)], True); p.path(d, c, o, 5); p.curve([(x - 46, y - 48), (x - 8, y - 62), (x + 34, y - 56)], None, light(c, .5), 9, .6, blur=1.5); [p.line([(x - 40 + 13 * k, y - 46), (x - 42 + 14 * k, y - 27)], light(c, .2), 3, .6) for k in range(7)]; return
    if style == "bun": p.ell(x + 4, y - 84, 26, None, c, o, 5); p.curve([(x - 10, y - 92), (x + 4, y - 102), (x + 18, y - 92)], None, light(c, .35), 4, .8); p.curve([(x - 8, y - 76), (x + 6, y - 82), (x + 20, y - 74)], None, dark(c, .3), 3.5, .8); p.curve([(x - 14, y - 64), (x + 4, y - 60), (x + 22, y - 64)], None, RED, 7)
    if style == "short": d = spline([(x - 63, y + 2), (x - 64, y - 40), (x - 34, y - 72), (x + 6, y - 82), (x + 44, y - 68), (x + 64, y - 36), (x + 62, y + 2), (x + 50, y - 22), (x + 30, y - 32), (x + 14, y - 22), (x - 8, y - 36), (x - 30, y - 24), (x - 48, y - 30)], True)
    else: d = spline([(x - 63, y + 6), (x - 62, y - 40), (x - 32, y - 70), (x + 10, y - 74), (x + 48, y - 56), (x + 63, y + 6), (x + 48, y - 20), (x + 14, y - 36), (x - 22, y - 40), (x - 46, y - 16)], True)
    p.path(d, c, None)
    with inside(p, d):
        p.ell(x + 58, y - 20, 36, 60, dark(c, .6), None, a=.4, blur=8)
        for k in range(7): u = -44 + k * 15; p.curve([(x + 6, y - 82), (x + u * .8, y - 58), (x + u * 1.35, y - 6)], None, dark(c, .28) if k % 2 else light(c, .22), 3.4, .7)
        p.curve([(x - 42, y - 44), (x - 14, y - 60), (x + 20, y - 60)], None, light(c, .55), 8, .55, blur=2)
    p.path(d, None, o, 5)

# ------------------------------------------------------------------ ghosts and animals
def ghost(p, x, y, s=1.0, t=0.0, seed=0, face="smile", eyes_="open", look=(0, 0), arms=(20, 20), hat=None, wind=0.0, col=(226, 236, 255), a=.93, extra=None, glow=True, rim=(150, 220, 255), flip=False):
    """Friendly ghost floating over (x, y): a translucent sheet lit from inside, with folds. hat: bowler | beret | bow | cap | None · wind: -1..1 bends the sheet · extra: function(p) in ghost space · rim: colour of the light on its edge."""
    fl = 12 * math.sin(t * 2.4 + seed * 2.1); O = (74, 84, 150)
    if glow: p.glow(x, y - 170 * s, 300 * s, (120, 170, 255), .42)
    p.ell(x, y, 74 * s, 12 * s, (10, 8, 30), None, a=.42, blur=8 * s)
    with p.at(x, y - 26 * s + fl * s, s, sx=-1 if flip else 1):
        wx = lambda yy: wind * 105 * max(0, (yy + 300) / 300) ** 1.6 + 5 * math.sin(t * 2 + yy * .012 + seed) * max(0, (yy + 260) / 260)
        L, R, B = [], [], []; n = 10
        for k in range(6): yy = -232 + 42 * k; q = 76 + 26 * (k / 5) ** 1.5; L.append((-q + wx(yy), yy)); R.append((q + wx(yy), yy))
        for k in range(n + 1): u = k / n; B.append((102 - 204 * u + wx(0), (12 + 8 * math.sin(k * 2.7 + seed) if k % 2 else -20) + 9 * math.sin(t * 4.4 + k * 1.1 + seed)))
        d = spline([(-52, -296), (0, -318), (52, -296)] + R + B[1:-1] + L[::-1], True); body = lambda q=1.0: grad(-318, 24, (*light(col, .6), 255), (*col, int(250 * q)), (*mix(col, (150, 176, 250), .5), int(212 * q)))
        for sd in (-1, 1):
            an = math.radians(arms[0 if sd < 0 else 1] + 10 * math.sin(t * 4 + seed + sd)); x0, y0 = sd * 62 + wx(-170), -176; e = (x0 + sd * 40 * math.cos(an), y0 - 40 * math.sin(an)); h = (x0 + sd * 72 * math.cos(an + .4), y0 - 72 * math.sin(an + .4))
            c = mix(col, (150, 176, 250), .3 if sd > 0 else .05); p.limb([(x0, y0), e, h], c, 36, O, 4.5); p.limb([(x0, y0 - 9), (e[0], e[1] - 9), (h[0], h[1] - 7)], WHITE, 6, None); 
        p.path(d, body(), None, a=a)
        with inside(p, d):
            p.ell(-10 + wx(-120), -120, 60, 130, WHITE, None, a=.38, blur=26); p.ell(98 + wx(-110), -120, 58, 220, (86, 104, 196), None, a=.42, blur=20)
            for k, u in enumerate((-.62, -.28, .1, .46, .78)):                                                   # folds of the sheet
                xb = 100 * u + wx(0); p.curve([(xb * .55 + wx(-130) * .5, -138 + 14 * (k % 2)), (xb * .8 + wx(-60) * .5, -66), (xb + 5 * math.sin(t * 4 + k), 14)], None, (104, 124, 206), 9, .42, blur=3); p.curve([(xb * .55 - 9 + wx(-130) * .5, -120 + 14 * (k % 2)), (xb * .8 - 11 + wx(-60) * .5, -60), (xb - 13 + 5 * math.sin(t * 4 + k), 14)], None, WHITE, 6, .55, blur=2)
            p.path(d, None, rim, 16, .55); p.ell(-38, -270, 15, 24, WHITE, None, a=.95, blur=4)
        p.path(d, None, O, 5)
        eyes(p, look[0] * 10, -228 + look[1] * 6, 28, 17, look, 1.0 if (t * .33 + seed * .4) % 1 < .04 else 0, eyes_, (70, 100, 190)); 
        if eyes_ != "happy": brows(p, look[0] * 10, -262 - (8 if eyes_ == "shock" else 0), 28, 12, -.5 if face in ("sad", "o") else 0, O)
        for sd in (-1, 1): p.ell(sd * 52 + look[0] * 6, -194, 16, 10, (255, 120, 160), None, a=.5, blur=4)
        mouth(p, look[0] * 12, -188, 17, face, .4 + .4 * math.sin(t * 8))
        if hat == "bowler":
            c = (70, 54, 74); h = spline([(-54, -300), (-50, -348), (0, -372), (50, -348), (54, -300)], True); p.path(h, c, None)
            with inside(p, h): p.ell(-20, -350, 16, 26, WHITE, None, a=.22, blur=8); p.ell(52, -330, 26, 50, (20, 14, 34), None, a=.5, blur=8); p.rr(-60, -322, 60, -298, 0, (196, 50, 60), None); p.rr(-60, -322, 60, -316, 0, (236, 96, 96), None)
            p.path(h, None, INK, 5); p.path(spline([(-86, -304), (-60, -298), (0, -292), (60, -298), (86, -304), (70, -286), (0, -278), (-70, -286)], True), light(c, .1), INK, 5)
        elif hat == "beret": p.curve([(-70, -296), (-50, -338), (10, -354), (74, -328), (66, -294), (0, -286)], RED, ol(RED), 5, close=True); p.ell(-20, -330, 26, 9, WHITE, None, a=.3, blur=5); p.line([(8, -352), (14, -370)], ol(RED), 8)
        elif hat == "bow":
            c = (250, 92, 138)
            for sd in (-1, 1): p.curve([(30, -300), (30 + sd * 42, -332), (30 + sd * 50, -302), (30 + sd * 44, -274)], c, ol(c), 5, close=True); p.curve([(30 + sd * 12, -302), (30 + sd * 30, -314)], None, ol(c), 3.5, .7); p.ell(30 + sd * 34, -316, 8, 4, WHITE, None, a=.5)
            p.ell(30, -301, 13, None, light(c, .15), ol(c), 5)
        elif hat == "cap": c = (52, 72, 124); p.path(spline([(-58, -294), (-50, -338), (4, -356), (54, -334), (60, -294)], True), c, INK, 5); p.rr(-58, -308, 58, -294, 4, (196, 50, 60), None); p.path(spline([(-66, -296), (0, -302), (66, -296), (52, -280), (0, -276), (-52, -280)], True), (26, 32, 58), INK, 5); p.ell(0, -326, 11, None, YEL, ol(YEL), 4); p.ell(-22, -334, 12, 6, WHITE, None, a=.3, blur=3)
        if extra: extra(p)

def rat(p, x, y, s=1.0, t=0.0, flip=False, run=0.0):
    with p.at(x, y, s, sx=-1 if flip else 1):
        p.curve([(-66, -24), (-110, -20), (-130, -50 + 8 * math.sin(t * 6)), (-158, -40)], None, INK, 15); p.curve([(-66, -24), (-110, -20), (-130, -50 + 8 * math.sin(t * 6)), (-158, -40)], None, (240, 150, 160), 7)
        for k, dx in enumerate((-40, 34)): p.rr(dx - 10 + 14 * run * math.sin(t * 26 + k * 3), -14, dx + 12 + 14 * run * math.sin(t * 26 + k * 3), 1, 6, (240, 150, 160), INK, 5)
        p.curve([(-74, -26), (-52, -70), (0, -80), (44, -72), (92, -34), (70, -10), (0, -6), (-60, -8)], (134, 128, 150), INK, 6, close=True)
        p.ell(30, -76, 21, None, (134, 128, 150), INK, 6); p.ell(30, -76, 11, None, (240, 150, 160), None); p.ell(58, -46, 7, 8, INK, None); p.ell(56, -49, 2.6, None, WHITE, None); p.ell(92, -34, 8, None, (240, 120, 140), INK, 5)
        for d in (-1, 0, 1): p.line([(76, -30), (112, -26 + d * 14)], INK, 3, .8)
def spider(p, x, y, s=1.0, t=0.0, top=0):
    p.line([(x, top), (x, y - 30 * s)], WHITE, 3, .7)
    with p.at(x, y, s, rot=5 * math.sin(t * 2)):
        for sd in (-1, 1):
            for k in range(4): a = math.radians(-46 + 32 * k + 6 * math.sin(t * 7 + k)); p.curve([(sd * 20, 0), (sd * 56 * math.cos(a), 56 * math.sin(a) - 22), (sd * 74 * math.cos(a), 74 * math.sin(a) + 10)], None, INK, 7)
        p.ell(0, 0, 38, 35, (112, 78, 150), INK, 6); eyes(p, 0, -4, 14, 11, (0, .5)); mouth(p, 0, 17, 9, "smile")
def pigeon(p, x, y, s=1.0, t=0.0, flip=False, fly=False):
    peck = max(0, math.sin(t * 5)) * 16 if not fly else 0
    with p.at(x, y, s, sx=-1 if flip else 1):
        if not fly:
            for dx in (-8, 12): p.line([(dx, -20), (dx, 0), (dx + 12, 0)], (232, 110, 90), 6)
        p.curve([(-86, -34), (-40, -66), (10, -70), (36, -44), (10, -18), (-40, -20)], (150, 158, 182), INK, 6, close=True); p.ell(36 + peck * .5, -80 + peck, 21, None, (110, 122, 156), INK, 6)
        p.curve([(18, -60), (30, -52 + peck), (46, -56 + peck)], None, (110, 190, 160), 9); p.poly([(54 + peck * .5, -84 + peck), (76 + peck * .5, -76 + peck), (54 + peck * .5, -72 + peck)], YEL, INK, 4); p.ell(41 + peck * .5, -84 + peck, 5, None, (240, 90, 40), INK, 3)
        w = math.sin(t * 22) if fly else 0; p.curve([(-50, -52), (-10, -62 - 50 * max(0, w)), (12, -44), (-20, -26 - 20 * w)], (190, 196, 214), INK, 5, close=True)
def cobweb(p, x, y, r, sx=1, sy=1, a=.55):
    pts = [[(x + sx * r * u * math.cos(math.radians(q)), y + sy * r * u * math.sin(math.radians(q))) for q in range(0, 91, 18)] for u in (.3, .5, .72, .96)]
    for q in range(0, 91, 18): p.line([(x, y), (x + sx * r * 1.08 * math.cos(math.radians(q)), y + sy * r * 1.08 * math.sin(math.radians(q)))], WHITE, 2.4, a)
    for ring in pts:
        for i in range(5): m = ((ring[i][0] + ring[i + 1][0]) / 2 + (x - ring[i][0]) * .09, (ring[i][1] + ring[i + 1][1]) / 2 + (y - ring[i][1]) * .09); p.curve([ring[i], m, ring[i + 1]], None, WHITE, 2.4, a)

# ------------------------------------------------------------------ vehicles
