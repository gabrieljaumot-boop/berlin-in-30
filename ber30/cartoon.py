"""Illustrated scenes ("toons"): full-screen animated drawings made by us, used instead of a photo (ported from BCN in 30, 26 Dec 2026).
In story.json:  "toon": {"set": "ubahn", ...options}  next to any `visual`.
Each set is a function set(p, lt, dur, v, t, first): p = Pen (toonkit.py), lt = seconds into the scene, v = the options (v["_beat"] = the hook beat, if any).
Sets live in berlintoons.py; add new ones to its SETS. Layout: text at y 380-900, characters' feet near y 1400, subtitles at y 1495, nothing important below 1580.
Try one:  python -m ber30.cartoon '{"set": "ubahn"}' out.jpg [seconds]"""
import functools, json, math, random, sys
import cv2
import numpy as np
import skia
from PIL import Image, ImageFilter, ImageOps
from .common import W, H, clamp, ease_out, ease_back, prog
from . import toonkit
from .toonkit import *
from . import decor

SR = random.Random
def _img(pil):
    a = np.asarray(pil.convert("RGBA")); return skia.Image.fromarray(a.copy(), colorType=skia.kRGBA_8888_ColorType, copy=True)
def _seed(k): return SR(k * 101 + 7)

def confetti(p, t, n=46):
    for k in range(n):
        r = _seed(k); x = r.random() * W + 26 * math.sin(t * 2 + k); y = (r.random() * 1500 + t * (150 + 130 * r.random())) % 1500; q = math.cos(t * 6 + k)
        p.poly([(x + a * 12, y + b * 9 * q) for a, b in ((-1, -1), (1, -.6), (1, 1), (-1, .6))], [RED, YEL, (80, 200, 230), (120, 220, 130), (240, 120, 200)][k % 5], None)

def _cloud(p, x, y, s=1.0, a=.95):
    for c, dy in (((214, 230, 246), 10), (WHITE, 0)):
        for dx, r in ((-70, 34), (-24, 52), (34, 44), (78, 28)): p.ell(x + dx * s, y + dy * s - r * .3 * s, r * s, None, c, None, a=a)
        p.rr(x - 100 * s, y + (dy - 12) * s, x + 104 * s, y + (dy + 22) * s, 17 * s, c, None, a=a)
def club(p, lt, dur, v, t, first):
    """Club: DJ, lasers, mirror ball, a crowd that jumps to the beat. name: neon sign · confetti: bool · people: 0-14"""
    beat = abs(math.sin(t * 6.6)); N = [(255, 60, 160), (70, 200, 255), (150, 90, 255), (90, 255, 170)]
    p.rr(0, 0, W, H, 0, grad(0, 1300, (18, 10, 44), (64, 22, 96)), None)
    for k in range(8):
        a = math.radians(90 + 52 * math.sin(t * (0.9 + .13 * k) + k * 1.3)); x0 = 100 + k * 126; L = 1500; q = p.paint(skia.GradientShader.MakeRadial((x0, 90), L, [rgba(N[k % 4], .75), rgba(N[k % 4], 0)]), .55, mode="Screen")
        p.c.drawPath(poly([(x0, 90), (x0 + L * math.cos(a - .05), 90 + L * math.sin(a - .05)), (x0 + L * math.cos(a + .05), 90 + L * math.sin(a + .05))]), q)
    p.line([(540, 0), (540, 330)], INK, 8); p.ell(540, 410, 92, None, (176, 190, 222), INK, 8); c = p.c; c.save(); c.clipPath(skia.Path().addCircle(540, 410, 88), True)
    for j in range(9):
        for i in range(-6, 7): r = _seed(j * 20 + i + int(t * 6)); p.rr(540 + (i + (t * 1.4) % 1) * 24 - 11, 322 + j * 21, 540 + (i + (t * 1.4) % 1) * 24 + 11, 341 + j * 21, 2, mix((120, 130, 180), WHITE, r.random()), None)
    c.restore(); p.ell(540, 410, 92, None, None, INK, 8)
    for sx in (90, 990):
        p.rr(sx - 84, 700, sx + 84, 1150, 12, (40, 32, 62), INK, 8)
        for y, r in ((800, 58), (980, 68)): p.ell(sx, y, r + 6 * beat, None, (86, 76, 120), INK, 7); p.ell(sx, y, (r + 6 * beat) * .4, None, INK, None)
    if v.get("name"): p.text(540, 640, v["name"], 100, WHITE, out=N[0], ow=14, max_w=700); p.glow(540, 640, 420, N[0], .35 + .3 * beat)
    person(p, 540, 1130 - 14 * beat, .95, seed=v.get("dj", 4), t=t, legs=False, arms=(-30, 60 + 24 * beat), face="open", eyes_="happy")
    p.rr(270, 950, 810, 1130, 18, (52, 40, 84), INK, 8); p.rr(288, 968, 792, 1112, 10, None, N[int(t * 2) % 4], 6)
    for x in (390, 690): p.ell(x, 942, 86, 20, (30, 26, 44), INK, 6); p.ell(x, 942, 26, 7, YEL, None)
    for k in range(9): h = 20 + 64 * abs(math.sin(t * (7 + k * .7) + k)); p.rr(384 + k * 36, 1098 - h, 408 + k * 36, 1098, 4, N[k % 4], None)
    p.rr(-20, 1230, W + 20, H, 0, grad(1230, H, (96, 40, 130), (22, 12, 48)), None)
    for k in range(v.get("people", 9)):
        row = k % 2; x = 60 + k * 122 + 14 * math.sin(k * 5); j = abs(math.sin(t * 6.6 + (k % 3) * .5)) * 46; up = 70 if (k + int(t * 1.6)) % 3 else 20
        person(p, x, 1400 + row * 60 - j, .78, seed=k + v.get("seed", 0), t=t, arms=(up, 75 if k % 2 else up), face="open", eyes_="happy" if k % 3 else "open", talk=beat)
    p.rr(0, 0, W, H, 0, N[int(t * 2.1) % 4], None, a=.05 + .07 * beat)
    if v.get("confetti"): confetti(p, t)


def photo(path, w, h, focus=.5, box=None): return _photo(path, int(w), int(h), focus, tuple(box) if box else None)
@functools.lru_cache(8)
def _photo(path, w, h, focus, box):
    """A real photo cropped to w x h as a skia image. box: x0, y0, x1, y1 fractions to crop first."""
    im = Image.open(path).convert("RGB")
    if box: im = im.crop((int(box[0] * im.width), int(box[1] * im.height), int(box[2] * im.width), int(box[3] * im.height)))
    k = max(w / im.width, h / im.height); im = im.resize((math.ceil(im.width * k), math.ceil(im.height * k)), Image.LANCZOS); x = int((im.width - w) * focus); y = (im.height - h) // 2; return _img(im.crop((x, y, x + w, y + h)))


SETS = {"club": club}
def _mods():
    from . import berlintoons, kiosktoons, nighttoons, citytoons, foodtoons, ranytoons, demotoons, maptoons, noutoons, partytoons, carestoons, viatoons, llocstoons, dadestoons, storytoons
    return berlintoons, kiosktoons, nighttoons, citytoons, foodtoons, ranytoons, demotoons, maptoons, noutoons, partytoons, carestoons, viatoons, llocstoons, dadestoons, storytoons
def _load():
    for m in _mods():
        for k, f in m.SETS.items(): SETS.setdefault(k, f)

# ------------------------------------------------------------------ engine
@functools.lru_cache(8)
def _photo_full(path, focus, box, dy, lift=0):
    """A real photo as a full-screen shot, moved down by dy px so its subject sits below the headline (the gap on top is its own soft mirror image). lift: 0..1 brightens a dark photo."""
    im = Image.fromarray(_photo(path, W, H, focus, box).toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3])
    if lift: im = im.point([round(255 * (k / 255) ** (1 - .6 * lift)) for k in range(256)] * 3)
    if dy > 0:
        out = Image.new("RGB", (W, H)); out.paste(im, (0, dy)); top = ImageOps.flip(im.crop((0, 0, W, dy + 60))).filter(ImageFilter.GaussianBlur(26))
        out.paste(top, (0, 0), Image.fromarray(np.repeat(np.clip((dy + 60 - np.arange(dy + 60)) * 255 / 60, 0, 255).astype(np.uint8)[:, None], W, 1))); im = out
    return _img(im)
def spec(sc):
    """The toon of a scene, if any."""
    return sc.get("toon")
def check(v):
    _load()
    if v.get("set") not in SETS: raise SystemExit(f"ERROR: unknown toon set '{v.get('set')}'. Choose from: {', '.join(SETS)}")
def cue(v, words, beat=None):
    """Turn "@word", "@word+0.3" and "@beat" into seconds of the scene (words = [(second, caption word)])."""
    norm = lambda s: "".join(c for c in s.lower() if c.isalnum() or c in "€-")
    def one(x):
        if isinstance(x, list): return [one(y) for y in x]
        if not isinstance(x, str) or not x.startswith("@"): return x
        w, _, d = x[1:].partition("+"); d = float(d or 0)
        if w == "beat": return (beat or 2.0) + d
        t = next((a for a, b in words if norm(b) == norm(w)), None)
        if t is None: raise SystemExit(f"ERROR: toon cue '{x}': no such word in the caption: {' '.join(b for _, b in words)}")
        return max(0, t) + d
    for k in list(v): v[k] = one(v[k])
def shows_photo(v, lt):
    """Is the scene's real photo on screen inside the drawing at this moment? (then its credit must be too)"""
    return bool(v.get("_photo")) and lt >= v.get("photo_at", 0) and lt < v.get("photo_until", 1e9)
def has_bear(sc, lt):
    """Is Bärli an actor inside this drawing right now? Then he isn't pasted on top. Story scene "bear": true / false overrides."""
    v = spec(sc)
    if not v or shows_photo(v, lt): return False
    return not sc["bear"] if "bear" in sc else any(v.get("set") in m.SETS for m in _mods()[-5:]) and v.get("set") not in ("detalls",)
def talk(sc, m):
    if spec(sc): _mods()[-1].TALK[0] = m
_surf = {}
# depth per set: wet = the floor mirrors what stands above this y (a = strength), night = coloured lights near the lens, heads = dark crowd in front of the camera
DEPTH = {"passadis": dict(bokeh=0), "portal": dict(bokeh=0), "cupula": dict(bokeh=0), "escolta": dict(bokeh=0), "karaoke": dict(bokeh=0), "torre": dict(bokeh=0), "barres": dict(bokeh=0), "linia": dict(bokeh=0), "central": dict(bokeh=0), "rellotge": dict(bokeh=0), "homes": dict(bokeh=0), "wannsee": dict(bokeh=0), "kotti": dict(bokeh=0), "trabi": dict(bokeh=0), "feld": dict(bokeh=0), "tambor": dict(bokeh=0), "portes": dict(bokeh=0), "viaducte": dict(bokeh=0), "reaccio": dict(bokeh=0), "conversa": dict(bokeh=0), "tipus": dict(bokeh=0), "desfilada": dict(bokeh=0), "bus100": dict(bokeh=0), "finestres": dict(bokeh=0), "grafit": dict(bokeh=0), "hof": dict(bokeh=0), "spree": dict(bokeh=0), "sofa": dict(bokeh=0), "currywurst": dict(bokeh=0), "nomina": dict(bokeh=0), "sol": dict(bokeh=0), "perduts": dict(bokeh=0), "cubells": dict(bokeh=0), "diumenge": dict(bokeh=0), "taxi": dict(bokeh=0), "ronyo": dict(bokeh=0), "casting": dict(bokeh=0), "bustia": dict(bokeh=0), "caixa": dict(bokeh=0), "candau": dict(bokeh=0), "sauna": dict(bokeh=0), "davant": dict(night=True, bokeh=0), "vago6": dict(bokeh=0), "spaeti": dict(wet=1440, a=.30, night=True), "doner": dict(bokeh=0), "espiell": dict(bokeh=0), "cartera": dict(bokeh=0), "pfand": dict(bokeh=0), "espera": dict(bokeh=0), "museu": dict(bokeh=0), "detalls": dict(bokeh=0), "altbau": dict(bokeh=0), "llac": dict(bokeh=0), "manillar": dict(bokeh=0), "objectiu": dict(bokeh=0), "esmorzar": dict(bokeh=0), "mans": dict(bokeh=0), "dormir": dict(bokeh=0), "vinil": dict(bokeh=0), "barra": dict(bokeh=0), "panell": dict(bokeh=0), "bol": dict(bokeh=0), "ring": dict(bokeh=0), "mescla": dict(bokeh=0), "mercat": dict(bokeh=0), "marxa": dict(wet=1440, a=.3, night=True), "club_ext": dict(wet=1420, night=True), "porta": dict(wet=1440, night=True), "marato": dict(night=True), "punks": dict(night=True), "sbahn_nit": dict(wet=1440, night=True), "tor": dict(wet=1452, a=.22, night=True),
         "alex": dict(wet=1440, night=True), "turo": dict(night=True), "pisos": dict(night=True), "premsa": dict(night=True), "casino": dict(night=True), "roda": dict(night=True), "aeroport": dict(night=True), "patinet": dict(bokeh=0), "dni": dict(bokeh=0), "altar": dict(bokeh=0), "peixera": dict(bokeh=0), "got": dict(night=True), "cabina": dict(bokeh=0), "boira": dict(bokeh=0), "cua": dict(bokeh=0), "lavabo": dict(wet=1452, a=.16, bokeh=0), "guarda": dict(bokeh=0), "matinada": dict(bokeh=0), "piscina": dict(bokeh=0), "calendari": dict(bokeh=0)}
CLOSER = dict(amt=1.2, punks=1.2, turo=1.22, pont=1.2, alex=1.18, tren_vell=1.18, jutge=1.2, biblio=1.14, sabates=1.18, khinkali=1.1, olla=1.14, forn=1.14, biang=1.16, compartir=1.1, plom=1.16, casino=1.16, coets=1.18, roda=1.1, peixera=1.12, got=1.18, altar=1.16, llit=1.18, club=1.12, taverna=1.1, sbahn_nit=1.08, lavabo=1.08)          # older sets whose people stood small at the bottom: the camera steps nearer (feet stay at y 1440). Toon "closer": 1 = as before
def frame(v, lt, dur, first=False, t=None):
    """One full-screen frame (PIL RGB). v["shade"] 0..1: darkens the area behind the text."""
    check(v); toonkit.SHIFT[0] = v.get("_shift", 0); toonkit.NOW.update(set=v["set"], seed=v["seed"] if v.get("seed") is not None else v.get("_shift"), kiez=v.get("kiez"), lloc=v.get("lloc"), t=lt if t is None else t)
    if "s" not in _surf: _surf["s"] = skia.Surface(W, H)
    s = _surf["s"]; c = s.getCanvas(); c.resetMatrix(); c.clear(0xff101020); p = Pen(c); T = lt if t is None else t
    full = v.get("_photo") and v.get("photo_full") and v.get("photo_at", 0) + .16 <= lt < v.get("photo_until", 1e9) - .16      # the photo hides the drawing completely
    if not full:
        k = 1 + .04 * clamp(lt / max(1, dur)); c.save(); c.translate(540, 1240); c.scale(k, k); c.translate(-540, -1240); z = v.get("closer", CLOSER.get(v["set"], 1)); c.translate(540, 1440); c.scale(z, z); c.translate(-540, -1440)                # slow, even push-in
        SETS[v["set"]](p, lt, dur, v, T, first); fx = DEPTH.get(v["set"], {}); c.restore()
        if fx.get("wet") and not (v["set"] == "porta" and sys.modules["ber30.nighttoons"]._lloc(v) == "pati"): decor.reflect(p, s, 1240 + (1440 + (fx["wet"] - 1440) * z - 1240) * k, fx.get("a", .32))
        if fx.get("heads"): decor.heads(p, T, fx["heads"])
        if fx.get("bokeh", 1): decor.bokeh(p, T, night=fx.get("night", False), n=9)
    if v.get("_photo") and v.get("photo_full"):       # the real place, full screen, for a moment (photo_at .. photo_until)
        q = prog(lt, v.get("photo_at", 0), .16) * (1 - prog(lt, v.get("photo_until", 1e9) - .16, .16))
        if q > 0: p.image(_photo_full(v["_photo"], v.get("focus", .5), tuple(v["box"]) if v.get("box") else None, v.get("photo_dy", 0), v.get("photo_lift", 0)), a=q)
    k = v.get("shade", .35)
    if k: p.rr(0, 0, W, 960, 0, grad(0, 960, (12, 10, 32, 255), (12, 10, 32, 190), (12, 10, 32, 0)), None, a=k)
    p.rr(0, 1380, W, H, 0, grad(1380, H, (12, 10, 32, 0), (12, 10, 32, 210)), None, a=.8)
    return Image.fromarray(finish(s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3], int(lt * 30)))
@functools.lru_cache(1)
def _finish_maps():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot((xx - W / 2) / (W * .78), (yy - H * .47) / (H * .62)); vig = np.clip(1.03 - .34 * np.clip(d - .45, 0, 1) ** 1.6, 0, 1)
    g = [cv2.GaussianBlur(np.random.default_rng(k).normal(0, 5, (H, W)).astype(np.float32), (0, 0), .8) for k in range(4)]
    return cv2.merge([(vig * 255).astype(np.uint8)] * 3), [cv2.merge([np.clip(128 + q, 0, 255).astype(np.uint8)] * 3) for q in g]
def finish(a, n):
    """Film look: highlights bloom, corners fall off, light grain."""
    vig, grain = _finish_maps(); a = np.ascontiguousarray(a); lo = cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA); hi = cv2.GaussianBlur(cv2.subtract(lo, (168, 168, 168, 0)), (0, 0), 9)
    a = cv2.addWeighted(a, 1, cv2.resize(hi, (W, H)), .75, 0); a = cv2.multiply(a, vig, scale=1 / 255); g = cv2.cvtColor(cv2.cvtColor(a, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB); a = cv2.addWeighted(a, 1.16, g, -.16, 2); return cv2.addWeighted(a, 1, grain[(n // 2) % 4], 1, -128)

def events(v, dur, first=False):
    """Sound effects of the set: (seconds, name)."""
    f = {k: g for m in _mods() for k, g in m.EVENTS.items()}.get(v["set"]); return f(v, dur, first) if f else []

if __name__ == "__main__":
    _v = json.loads(sys.argv[1]); from ber30 import cartoon as _c; _ts = [float(x) for x in sys.argv[3:]] or [2.0]
    _f = [_c.frame(_v, x, 5.0, _v.get("first", False)) for x in _ts]; _g = Image.new("RGB", (W * len(_f), H)); [_g.paste(im, (W * k, 0)) for k, im in enumerate(_f)]; _g.resize((_g.width // 2, H // 2)).save(sys.argv[2], quality=90)
