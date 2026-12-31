"""Light for the drawn scenes. Anything drawn with the Pen can be lit afterwards: the scene's colour soaks into it, a bright edge appears on the side of
the lamp and the far side falls into shade. So nobody looks pasted on the background.
    lit(p, draw, box, amb=(...), ka=.4, rims=[(colour, dx, dy, strength)], shade=(colour, dx, dy, strength))
draw = function(pen). box = (x0, y0, x1, y1) around the drawing. (dx, dy) = where the light comes FROM, in pixels: (-9, -4) is a lamp on the left; a longer vector gives a wider edge."""
import functools, math, random
import numpy as np
import skia
from .common import W, H, clamp
from .toonkit import Pen, WHITE, grad, mix, rgba

def record(draw, box=(-W, -H, 2 * W, 2 * H)):
    """Turn a drawing into something that can be stamped many times."""
    r = skia.PictureRecorder(); draw(Pen(r.beginRecording(skia.Rect.MakeLTRB(*box)))); return r.finishRecordingAsPicture()
def _lay(mode="SrcOver", a=1.0, blur=0):
    q = skia.Paint(BlendMode=getattr(skia.BlendMode, "k" + mode)); q.setAlphaf(clamp(a))
    if blur: q.setImageFilter(skia.ImageFilters.Blur(blur, blur))
    return q
def _stamp(p, draw, box, q=1.0):
    """The drawing as an image as sharp as the canvas needs, so every edge below costs one copy instead of drawing everything again. Only the part inside the screen."""
    m = p.c.getTotalMatrix(); k = max(.2, min(2.0, math.hypot(m.getScaleX(), m.getSkewY()))) * q; R = skia.Rect.MakeLTRB(*box); cl = p.c.getLocalClipBounds()
    if not R.intersect(cl.makeOutset(40, 40)): return None
    s = skia.Surface(int(R.width() * k) + 2, int(R.height() * k) + 2); c = s.getCanvas(); c.clear(0); c.scale(k, k); c.translate(-R.left(), -R.top())
    c.drawPicture(draw) if isinstance(draw, skia.Picture) else draw(Pen(c)); return s.makeImageSnapshot(), R, k
_LIN = skia.SamplingOptions(skia.FilterMode.kLinear)
def _put(c, st, q=None, dx=0, dy=0): im, R, k = st; c.drawImageRect(im, skia.Rect.MakeXYWH(R.left() + dx, R.top() + dy, im.width() / k, im.height() / k), _LIN, q)
def _edge(p, st, col, dx, dy, a, mode, soft):
    """Colour only where the drawing, moved away from the lamp, no longer covers itself. Worked out small (light is soft), then laid on the drawing."""
    im, R, k = st; z = k * (.5 if soft < 3 else .3); s = skia.Surface(int(R.width() * z) + 2, int(R.height() * z) + 2); c = s.getCanvas(); c.clear(0); c.scale(z, z); c.translate(-R.left(), -R.top())
    q = skia.Paint(); q.setShader(col) if isinstance(col, skia.Shader) else q.setColor(rgba(col)); c.drawPaint(q); _put(c, st, _lay("DstOut", 1, soft * .7 if soft >= 3 else 0), -dx, -dy); _put(p.c, (s.makeImageSnapshot(), R, z), _lay(mode, a))
def lit(p, draw, box, amb=None, ka=.4, rims=(), shade=None, fade=None, a=1.0, blur=0):
    """See the top of the file. fade = (y0, y1, colour): the lower part melts into that colour (fog, dark floor)."""
    st = _stamp(p, draw, box, .4 if blur > 6 else 1.0)
    if st is None: return
    c = p.c; R = st[1]; c.saveLayer(R, _lay("SrcOver", a, blur)); _put(c, st)
    if amb is not None:
        q = _lay("SrcATop", ka); q.setShader(amb if isinstance(amb, skia.Shader) else grad(box[1], box[3], amb, amb)); c.drawRect(R, q)
    if shade: _edge(p, st, shade[0], -shade[1], -shade[2], shade[3], "SrcATop", max(abs(shade[1]), abs(shade[2])) * .4)
    for col, dx, dy, k in rims: _edge(p, st, col, dx, dy, k * .55, "SrcATop", max(abs(dx), abs(dy)) * .5); _edge(p, st, col, dx * .42, dy * .42, k, "SrcATop", 1.2)
    if fade:
        q = _lay("SrcATop"); q.setShader(grad(fade[0], fade[1], (*fade[2], 0), (*fade[2], 255))); c.drawRect(R, q)
    c.restore()
def silhouette(p, draw, box, col, a=1.0, blur=0):
    """Only the outline of a drawing, in one colour."""
    c = p.c; R = skia.Rect.MakeLTRB(*box); c.saveLayer(R, _lay("SrcOver", a, blur)); c.drawPicture(draw) if isinstance(draw, skia.Picture) else draw(p); q = _lay("SrcATop"); q.setShader(col if isinstance(col, skia.Shader) else grad(box[1], box[3], col, col)); c.drawRect(R, q); c.restore()
def shadow(p, pic, x, y, sx=.8, sy=-.32, col=(10, 6, 26), a=.45, blur=7, skew=0.0):
    """The shadow a figure standing on (x, y) throws on the floor. pic was drawn standing on (0, 0). sy < 0: towards the viewer."""
    c = p.c; c.save(); m = skia.Matrix(); m.setAll(sx, skew, x, 0, sy, y, 0, 0, 1); c.concat(m); silhouette(p, pic, (-400, -620, 400, 60), col, a, blur); c.restore()
def mirror(p, y, draw, a=.35, blur=(3, 14), depth=420):
    """Wet floor: what is above y, upside down below it."""
    c = p.c; q = skia.Paint(); q.setAlphaf(a); q.setImageFilter(skia.ImageFilters.Blur(*blur)); c.saveLayer(skia.Rect.MakeLTRB(-60, y, W + 60, y + depth), q); c.translate(0, 2 * y); c.scale(1, -1); draw(p); c.restore()
def beam(p, x, y, ang, L, w0, w1, col, a=.4, blur=10):
    """Shaft of light from (x, y), ang in degrees (90 = down)."""
    q = math.radians(ang); ux, uy = math.cos(q), math.sin(q); nx, ny = -uy, ux; d = skia.Path(); d.addPoly([skia.Point(x + nx * w0, y + ny * w0), skia.Point(x + ux * L + nx * w1, y + uy * L + ny * w1), skia.Point(x + ux * L - nx * w1, y + uy * L - ny * w1), skia.Point(x - nx * w0, y - ny * w0)], True)
    p.c.drawPath(d, p.paint(skia.GradientShader.MakeRadial((x, y), L, [rgba(col, .95), rgba(col, .4), rgba(col, 0)], [0, .4, 1]), a, blur=blur, mode="Screen"))
@functools.lru_cache(6)
def _smoke(seed):
    """A tile of soft cloud, white with a wavy alpha (repeats seamlessly)."""
    r = np.random.default_rng(seed); n = 512; f = np.fft.fftfreq(n); k = np.hypot(*np.meshgrid(f, f)); k[0, 0] = 1; z = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) / k ** 1.75).real; z = (z - z.min()) / (z.max() - z.min())
    a = (np.clip((z - .40) / .42, 0, 1) ** 1.3 * 255).astype(np.uint8); im = np.full((n, n, 4), 255, np.uint8); im[..., 3] = a; return skia.Image.fromarray(im, colorType=skia.kRGBA_8888_ColorType, copy=True)
def smoke(p, box, col, a=.5, t=0.0, v=(20, -8), k=2.6, seed=1, mode="Screen", edge=.5):
    """Drifting smoke that fades towards the edges of the box. col: colour or shader-friendly tuple."""
    x0, y0, x1, y1 = box; c = p.c; R = skia.Rect.MakeLTRB(*box); q = _lay(mode, a); c.saveLayer(R, q); m = skia.Matrix(); m.setScale(k * 1.5, k); m.postTranslate(v[0] * t % (512 * k * 1.5), v[1] * t % (512 * k))
    u = skia.Paint(); u.setShader(_smoke(seed).makeShader(skia.TileMode.kRepeat, skia.TileMode.kRepeat, skia.SamplingOptions(skia.FilterMode.kLinear), m)); c.drawRect(R, u); w = _lay("SrcIn"); w.setShader(grad(y0, y1, col, col)); c.drawRect(R, w)
    if edge:
        for A, B in (((0, y0), (0, y1)),): g = skia.Paint(BlendMode=skia.BlendMode.kDstIn); g.setShader(skia.GradientShader.MakeLinear([A, B], [0x00ffffff, 0xffffffff, 0xffffffff, 0x00ffffff], [0, edge * .7, 1 - edge * .6, 1])); c.drawRect(R, g)
    c.restore()
def bokeh(p, seed, box, cols, n=22, r=(18, 60), t=0.0, a=.5):
    """Lights out of focus: soft discs with a brighter ring."""
    q = random.Random(seed)
    for k in range(n):
        x, y = box[0] + (box[2] - box[0]) * q.random(), box[1] + (box[3] - box[1]) * q.random(); R = r[0] + (r[1] - r[0]) * q.random() ** 1.6; c = cols[k % len(cols)]; w = a * (.45 + .55 * q.random()) * (.8 + .2 * math.sin(t * (1 + q.random()) + k)); x += 8 * math.sin(t * .4 + k)
        p.ell(x, y, R, None, c, None, a=w * .95, blur=1.5, mode="Screen"); p.ell(x, y, R * .95, None, None, mix(c, WHITE, .35), R * .09, a=w * .7)
def sparks(p, x, y, t, n=70, L=420, spread=360, ang=-90, g=520, col=((255, 250, 220), (255, 196, 90), (255, 110, 30)), life=.8, seed=0, w=4.0, rate=1.0):
    """A spray of burning sparks from (x, y): each flies, falls and cools from white to red."""
    for k in range(n):
        r = random.Random(seed * 991 + k); u = (t * rate / life + r.random()) % 1; A = math.radians(ang + (r.random() - .5) * spread); v = L * (.35 + .85 * r.random()) / life; s = u * life
        def P(z): z = max(0, z); return x + v * z * math.cos(A) * (1 - .35 * z / life), y + v * z * math.sin(A) * (1 - .35 * z / life) + g * z * z
        c = mix(col[0], col[1], u * 2) if u < .5 else mix(col[1], col[2], u * 2 - 1); q = p.paint(c, 1 - u ** 3, w=w * (1.15 - u) * (.6 + .7 * r.random()), mode="Plus"); a, b = P(s - .035), P(s); p.c.drawLine(a[0], a[1], b[0], b[1], q)
def grade(p, col, a=.25, mode="SoftLight"):
    """One colour over the whole picture ties everything together."""
    p.c.drawRect(skia.Rect.MakeWH(W, H), p.paint(grad(0, H, col, col) if not isinstance(col, skia.Shader) else col, a, mode=mode))
