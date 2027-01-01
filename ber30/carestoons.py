"""Scenes carried by faces and by the people of Berlin (1 Jan 2027, Gabriel: "millorar moltíssim com fas les caricatures"). The cast lives in caricatura.CAST: bouncer raver oma spaeti hipster punk student boss inspector dj tourist wg.
reaccio = one huge face reads a price and changes · conversa = two neighbours (or Bärli) argue in speech bubbles · tipus = types of Berliners, one by one, each with a street sign · desfilada = the whole Kiez walks past Bärli · bus100 = upstairs, front row of the double-decker."""
import functools, math, random
import skia
from .common import W, H, clamp, ease_out, ease_back, prog
from .toonkit import *
from .toonkit import WHITE, YEL, INK, dark, light, mix, ol, poly, soft, spline, inside, layer, grad
from .toonparts import sky, tree, board, tv_tower
from .caricatura import figure, cast, piece, bones, head, canvi
from . import kiez, barris, decor
from .storytoons import _k, _bump, smooth, bear, fig, lit, beam, TALK
R = random.Random
DAY = dict(amb=(255, 236, 214), ka=.05); NIT = dict(amb=(96, 80, 150), ka=.30)

def alt(L, s=1.0, view="front"):
    """Pixels from the soles to the middle of the head: y = where you want the face + alt(L, s)."""
    J = bones(L, dict(lean=0, head=0, an=(8, 14), af=(-8, -14), ln=(4, 0), lf=(-4, 0)), view); return (max(J["an"][1], J["af"][1]) - J["head"][1] + 20) * s * L.get("tall", 1)
def carro(p, x, y, s=1.0):          # the shopping trolley every Berlin grandmother owns
    with p.at(x, y, s): p.line([(0, -150), (26, -34)], INK, 10); p.line([(0, -150), (-22, -150)], INK, 11); piece(p, soft([(-8, -128), (52, -134), (72, -26), (10, -20)], 9), (190, 60, 70), 4); [p.line([(2 + 16 * k, -128), (18 + 16 * k, -24)], (240, 220, 190), 3.4) for k in range(4)]; [p.line([(-4 + 5 * k, -104 + 26 * k), (60 + 4 * k, -108 + 26 * k)], (110, 30, 50), 3.4) for k in range(4)]; p.curve([(-4, -130), (22, -144), (56, -134)], None, INK, 7); p.ell(24, -12, 15, None, (50, 48, 58), INK, 4); p.ell(24, -12, 5, None, (200, 200, 210), None); p.path(spline([(20, -140), (16, -176), (28, -184), (34, -142)], True), (90, 170, 90), INK, 3.4); p.path(spline([(36, -138), (44, -186), (56, -182), (50, -136)], True), (230, 180, 110), INK, 3.4)
def coses(name):
    """What each one carries, as a `hold` for figure(): the thing says who they are."""
    def f(z, x, y, b):
        if name in ("raver", "punk"): piece(z, soft([(x - 9, y - 30), (x + 9, y - 30), (x + 9, y + 20), (x - 9, y + 20)], 5), (110, 72, 40), 3.4); z.rr(x - 4, y - 50, x + 4, y - 28, 2, (110, 72, 40), INK, 3); z.rr(x - 9, y - 16, x + 9, y + 4, 0, (240, 230, 200), None)
        elif name == "hipster": piece(z, poly([(x - 13, y - 24), (x + 13, y - 24), (x + 9, y + 14), (x - 9, y + 14)]), WHITE, 3.4); z.rr(x - 15, y - 30, x + 15, y - 23, 2, (60, 50, 60), INK, 3)
        elif name == "student": piece(z, soft([(x - 24, y - 6), (x + 24, y - 6), (x + 18, y + 34), (x - 18, y + 34)], 5), (206, 110, 74), 3.6); [z.path(spline([(x, y - 6), (x + a * .5 - 8, y - 46), (x + a, y - 70 - 10 * (a == 0)), (x + a * .5 + 8, y - 40)], True), (70, 160, 90), INK, 3.2) for a in (-38, -16, 0, 20, 40)]
        elif name == "boss": piece(z, soft([(x - 34, y + 4), (x + 34, y + 4), (x + 34, y + 54), (x - 34, y + 54)], 6), (120, 76, 50), 3.8); z.rr(x - 11, y - 5, x + 11, y + 6, 4, None, INK, 5)
        elif name in ("tourist", "wg", "dj"): piece(z, soft([(x - 11, y - 30), (x + 11, y - 30), (x + 11, y + 12), (x - 11, y + 12)], 4), (40, 40, 52), 3.4); z.rr(x - 7, y - 26, x + 7, y + 7, 2, (150, 220, 255), None)
        elif name == "spaeti": piece(z, soft([(x - 46, y - 34), (x + 46, y - 34), (x + 46, y + 16), (x - 46, y + 16)], 4), (230, 170, 50), 3.8); [z.rr(x - 38 + 20 * k, y - 62, x - 28 + 20 * k, y - 32, 2, (70, 120, 70), INK, 3) for k in range(4)]; [z.rr(x - 36 + 26 * k, y - 20, x - 18 + 26 * k, y + 4, 3, (150, 100, 30), None) for k in range(3)]
        elif name == "inspector": piece(z, soft([(x - 16, y - 36), (x + 16, y - 36), (x + 16, y + 12), (x - 16, y + 12)], 4), (90, 96, 112), 3.4); z.rr(x - 11, y - 30, x + 11, y - 10, 2, (160, 240, 170), INK, 2.4); [z.ell(x - 8 + 8 * k, y + 1, 2.6, None, WHITE, None) for k in range(3)]
        elif name == "opa": z.c.save(); z.c.translate(x, y); z.ell(0, 0, 46, None, (36, 32, 46), INK, 3.6); z.ell(0, 0, 30, None, None, (80, 74, 96), 2.4); z.ell(0, 0, 16, None, (255, 140, 60), INK, 3); z.ell(0, 0, 3, None, INK, None); z.c.restore()
        elif name == "amt": piece(z, soft([(x - 30, y + 2), (x + 30, y + 2), (x + 30, y + 26), (x - 30, y + 26)], 5), (150, 84, 60), 3.6); z.rr(x - 7, y - 22, x + 7, y + 4, 4, (90, 60, 50), INK, 3.2); z.ell(x, y - 26, 13, 10, (90, 60, 50), INK, 3.2)
        elif name == "kurier": piece(z, soft([(x - 52, y - 6), (x + 52, y - 6), (x + 52, y + 10), (x - 52, y + 10)], 3), (226, 180, 124), 3.6); piece(z, soft([(x - 52, y - 22), (x + 52, y - 22), (x + 52, y - 6), (x - 52, y - 6)], 3), (240, 200, 146), 3.6); [z.curve([(x - 20 + 20 * k, y - 32), (x - 26 + 20 * k, y - 46), (x - 18 + 20 * k, y - 60)], None, WHITE, 4, .8) for k in range(3)]
        elif name == "backer": piece(z, poly([(x - 34, y - 8), (x + 34, y - 8), (x + 26, y + 30), (x - 26, y + 30)]), (176, 120, 70), 3.6); [(z.ell(x + q, y - 16 - 8 * (q == 0), 17, 12, (232, 170, 92), INK, 3.2), z.line([(x + q - 8, y - 18 - 8 * (q == 0)), (x + q + 8, y - 18 - 8 * (q == 0))], (160, 100, 50), 3)) for q in (-20, 20, 0)]
        elif name == "gruender": piece(z, soft([(x - 46, y - 8), (x + 46, y - 8), (x + 46, y + 2), (x - 46, y + 2)], 3), (150, 154, 170), 3.4); piece(z, soft([(x - 40, y - 62), (x + 40, y - 62), (x + 46, y - 8), (x - 46, y - 8)], 4), (176, 180, 196), 3.4); z.rr(x - 34, y - 56, x + 34, y - 14, 2, (70, 200, 190), None); z.path(spline([(x - 26, y - 22), (x - 8, y - 34), (x + 6, y - 28), (x + 26, y - 50)], False), None, WHITE, 4)
        elif name == "kellner": piece(z, spline([(x - 64, y - 12), (x, y - 20), (x + 64, y - 12), (x, y - 2)], True), (196, 200, 214), 3.6); [(z.rr(x + q - 13, y - 62, x + q + 13, y - 16, 4, (255, 200, 70), INK, 3.4), z.rr(x + q - 15, y - 72, x + q + 15, y - 56, 7, WHITE, INK, 3.2)) for q in (-28, 16)]
        elif name == "gaertnerin": piece(z, poly([(x - 30, y - 4), (x + 22, y - 4), (x + 18, y + 40), (x - 26, y + 40)]), (70, 160, 150), 3.6); z.line([(x + 20, y + 8), (x + 58, y - 22)], INK, 10); z.line([(x + 20, y + 8), (x + 58, y - 22)], (70, 160, 150), 6); z.ell(x + 62, y - 26, 12, 8, (70, 160, 150), INK, 3.2)
        elif name == "neu": piece(z, soft([(x - 26, y - 30), (x + 26, y - 30), (x + 26, y + 30), (x - 26, y + 30)], 3), (250, 246, 232), 3.4); [z.line([(x - 18, y - 18 + 11 * k), (x + 18 - 8 * (k % 2), y - 18 + 11 * k)], (120, 130, 180), 3) for k in range(5)]
        elif name == "oma": carro(z, x + 6, y + 148)
    return f
def bafarada(p, x, y, txt, tip, u=1.0, c=WHITE, w=None, size=62, dy=70):
    """Speech bubble centred on (x, y), its tail to tip (x, y); u = pop."""
    if u <= 0: return
    L = txt.split("\n"); w = w or min(560, 76 + .43 * size * max(len(q) for q in L)); h = 46 + size * 1.02 * len(L); x = min(max(x, 46 + w / 2), W - 46 - w / 2)
    with p.at(x, y, u):
        d = skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-w / 2, -h / 2, w / 2, h / 2), 44, 44)); q = skia.Path(); tx, ty = tip[0] - x, tip[1] - y; bx = min(max(tx * .55, -w / 2 + 70), w / 2 - 70); q.addPoly([skia.Point(bx - 34, h / 2 - 12), skia.Point(tx, ty), skia.Point(bx + 30, h / 2 - 12)], True); d = skia.Op(d, q, skia.PathOp.kUnion_PathOp) or d
        s_ = skia.Path(d); s_.offset(7, 10); p.path(s_, (20, 10, 40), None, a=.28); p.path(d, c, INK, 8); [p.text(0, (k - (len(L) - 1) / 2) * size * 1.02 + 3, l, size, INK, max_w=w - 44) for k, l in enumerate(L)]
def _fons(p, day, y=1236, things=(), t=0, k=0, blur=0):
    """A Berlin street behind the people: sky, tower, old houses, pavement, the things that stand there ((name, x, scale) ...)."""
    if blur: p.c.save(); p.c.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(blur, blur)))
    if day > .5: p.rr(0, 0, W, H, 0, grad(0, 1240, (126, 190, 232), (250, 232, 206)), None)
    else: sky(p, 0)
    n_ = barris.tria(); n_ in ('altbau', 'hochbahn', 'platte') and tv_tower(p, 838, y - 300, .98, day < .5); barris.lloc(p, n_, day, y, t, k); p.image(kiez.voravia(0.0), 0, y); day > 0 and p.image(kiez.voravia(1.0), 0, y, a=day)
    for n, x, s in things: p.ell(x, y + 34, 84 * s, 11, (10, 6, 24), None, a=.35, blur=7); kiez.THINGS[n](p, x, y + 34, s, t)
    if blur: p.c.restore(); p.c.restore()

# ------------------------------------------------------------------ 1. a huge face
def reaccio(p, lt, dur, v, t, first):
    """One huge face: reads the tag calmly, then at `at` it explodes. qui: cast name (oma) · de / a: expression before and after (smile, shock; list in caricatura.EXPR) · abans: what the tag says first (None = tag comes in at `at`) · ara: what it says after · diu: bubble after · nit: True = night."""
    at = v.get("at", dur * .5); q = v.get("qui", "oma"); day = 0.0 if v.get("nit") else 1.0; L = cast(q); u = clamp((lt - at) / .16); post = lt >= at; bu = _bump(lt, at, .34); sk = 12 * math.exp(-5 * max(0, lt - at)) * math.sin(lt * 80) * post; bad = v.get("a", "shock") not in ("smile", "love", "laugh", "grin", "yum", "open", "smug")
    _fons(p, day, 1330, (("fanal", 120, 1.5), ("litfass", 960, 1.25)), t, v.get("k", 0), 7)
    if post:          # speed lines out of the face
        r = R(int(t * 12)); p.rr(0, 0, W, H, 0, (226, 40, 70) if bad else (255, 200, 60), None, a=.34 * math.exp(-1.2 * (lt - at)) + .10)
        for k in range(34): a = k * math.tau / 34 + .1 * r.random(); d0 = 560 + 120 * r.random(); p.poly([(540 + d0 * math.cos(a), 1040 + d0 * math.sin(a)), (540 + 1500 * math.cos(a - .03), 1040 + 1500 * math.sin(a - .03)), (540 + 1500 * math.cos(a + .03), 1040 + 1500 * math.sin(a + .03))], WHITE, None, a=.55)
    J0 = bones(L, dict(lean=0, head=0, an=(8, 14), af=(-8, -14), ln=(4, 0), lf=(-4, 0)), 'front'); z = 4.5 * (1 + .03 * lt / max(dur, 1) + .10 * bu); y0 = 1080 + (max(J0['an'][1], J0['af'][1]) - J0['head'][1] + 16) * z * L.get('tall', 1)
    p.c.save(); p.c.translate(540 + sk, 1400); p.c.scale(1 - .06 * bu, 1 + .09 * bu); p.c.translate(-540, -1400)
    hu = ease_out(prog(lt, at + .04, .26)) if v.get('mans', bad) else 0          # both hands in the air
    look = .75 if lt < at - .1 else .1; face = (v.get("de", "smile"), v.get("a", "shock"), ease_out(u))
    lit(p, lambda g: figure(g, 540, y0, z, L, dict(lean=1.5 * math.sin(t * 1.4), head=3 * math.sin(t * 1.1) + (9 * math.sin(t * 9) * math.exp(-2.5 * (lt - at)) if post else 5), an=(8 + 20 * hu, 14 + 140 * hu + 4 * math.sin(t * 17) * hu), af=(-8 - 20 * hu, -14 - 140 * hu + 4 * math.sin(t * 17) * hu), ln=(4, 0), lf=(-4, 0)), "front", t=t, gest="open" if hu > .5 else None, face=face, look=look, lookv=.35 if lt < at else -.05, yaw=(16 if lt < at else 0) + 5 * math.sin(t * .9), talk=TALK[0] * (1 if post and v.get("parla", False) else 0)), (-60, 420, W + 60, H + 30), amb=(255, 236, 214) if day else (110, 80, 160), ka=.05 if day else .22, rims=[((255, 246, 214), 10, -9, .8)], shade=((70, 30, 90), -14, 8, .28))
    if post and bad:
        for k in range(7): e = ((lt - at) * 1.5 + k / 7) % 1; a = -2.6 + .35 * k; X, Y = 540 + (330 + 260 * e) * math.cos(a), 880 + (300 + 220 * e) * math.sin(a) + 260 * e * e; p.path(spline([(X, Y - 26), (X + 15, Y + 6), (X, Y + 18), (X - 15, Y + 6)], True), (150, 214, 250), INK, 5, a=1 - e)
    p.c.restore()
    a_, b_ = v.get("abans"), v.get("ara", "€9"); tx = b_ if post else a_
    if tx:          # the tag on its string
        e = ease_back(prog(lt, at if post and not a_ else .1, .35)); sw = 5 * math.sin(t * 2.2) + 15 * math.exp(-3 * max(0, lt - at)) * math.sin(lt * 16) * post; w = 110 + 46 * len(tx); zz = 1 + .35 * bu
        with p.at(868, 690, e * zz, rot=sw):
            p.line([(0, 0), (0, -330)], INK, 9); p.line([(0, 0), (0, -330)], (240, 226, 190), 4); d = poly([(-w / 2, 46), (-46, -14), (46, -14), (w / 2, 46), (w / 2, 190), (-w / 2, 190)]); piece(p, d, (226, 44, 64) if post and bad else (255, 214, 60), 8); p.ell(0, 20, 15, None, (60, 40, 70), INK, 5); p.text(0, 118, tx, 118, WHITE if post and bad else INK, max_w=w - 34)
    if v.get("diu"): bafarada(p, 300, 800, v["diu"], (400, 1000), ease_back(prog(lt, at + .25, .3)), size=70)

# ------------------------------------------------------------------ 2. two neighbours talk
def conversa(p, lt, dur, v, t, first):
    """Two people at the bus stop, bubbles one after the other. qui: [left, right] cast names, "barli" for the bear (default oma, tourist) · linies: [[0 or 1, "text"], ...] (0 = left; \\n = new line; 18 letters a line at most) · ats: seconds (default: evenly) · cares: an expression per line for the one who speaks · escolta: expression per line for the one who listens · nit."""
    N = v.get("qui", ["oma", "tourist"]); L = v.get("linies", [[1, "WO IST BERLIN?"], [0, "DU STEHST DRAUF."]]); n = len(L); ts = v.get("ats") or [.15 + (dur - .5) * k / n for k in range(n)]; c = max([k for k in range(n) if lt >= ts[k]] or [-1]); day = 0.0 if v.get("nit") else 1.0; F = v.get("cares") or ["open"] * n; E = v.get("escolta") or ["flat", "suspicious", "shock", "laugh"][:n] + ["flat"] * n
    _fons(p, day, 1236, tuple(tuple(q) for q in v.get("coses", (("parada", 540, 1.0), ("paperera", 1010, .9)))), t, v.get("k", 1)); q0 = NIT if not day else DAY; ri = [((255, 246, 214), 8, -6, .7)]; sd = ((60, 40, 100), -9, 6, .28)
    def face(i):
        if c < 0: return "smile"
        now = F[c] if L[c][0] == i else E[c]; old = "smile" if c == 0 else (F[c - 1] if L[c - 1][0] == i else E[c - 1]); return (old, now, ease_out(prog(lt, ts[c] + (0 if L[c][0] == i else .18), .2)))
    for i, x in ((0, 290), (1, 790)):
        sp = c >= 0 and L[c][0] == i and lt < ts[c] + 1.5; dr = -1 if i else 1; hop = _bump(lt, ts[c] if c >= 0 and L[c][0] == i else -9, .3); nod = (0 if sp else _bump(lt, ts[c] + .2, .5) if c >= 0 else 0)
        if N[i] == "barli": bear(p, x + (40 if i else -40), 1430 - 24 * hop, 360, {"open": "happy", "flat": "normal", "o": "shock", "suspicious": "smug"}.get(face(i)[1] if c >= 0 else "happy", face(i)[1] if c >= 0 and face(i)[1] in ("shock", "happy", "sad", "laugh", "smug", "angry", "grumpy", "worried", "cool", "sleepy") else "happy"), (150 if sp else 212, -30), (dr * .8, -.1), TALK[0] if sp else 0, 0, v.get("roba", "hoodie"), None, None, t, **q0, rims=ri, shade=sd); continue
        K = cast(N[i]); fig(p, x, 1430 - 22 * hop, min(1.5, 425 / alt(K)) * (1 + .03 * hop), K, "talk" if sp else dict(lean=1.5 * math.sin(t * 1.5 + i) + 4 * nod, head=3 * math.sin(t * 1.3 + i) + 8 * nod, an=(14, 96) if N[i] not in ("oma",) else (20, 34), af=(-4, 10), ln=(4, -2), lf=(-5, -8)), "q", t + i, q0["amb"], q0["ka"], ri, sd, flip=bool(i), face=face(i), talk=.5 + .5 * math.sin(t * 19) if sp else 0, hold=coses(N[i]), yaw=34 if sp else 24 + 8 * math.sin(t * .8 + i))
    for k in range(max(0, c - 1), c + 1):
        i, s_ = L[k][0], L[k][1]; live = k == c
        if live or L[k][0] != L[c][0]: bafarada(p, 330 if i == 0 else 750, (690 if k % 2 == 0 else 800) - (0 if live else 0), s_, (330 if i == 0 else 740, 880), ease_back(prog(lt, ts[k], .26)) * (1 if live else .86), WHITE if live else (226, 220, 236), size=74)

# ------------------------------------------------------------------ 3. types of Berliners
def tipus(p, lt, dur, v, t, first):
    """Types of Berliners: one after the other steps to the front, strikes a pose and gets a street sign; those who had their turn wait in the row behind. qui: [[cast name, "Label", "small line", expression], ...] 2-5 · ats: seconds · nit."""
    Q = v.get("qui", [["hipster", "Kaffeeweg", "€6", "smug"], ["oma", "Omastraße", "1961", "suspicious"], ["raver", "Montag?", "noch wach", "grin"]]); n = len(Q); ts = v.get("ats") or [.05 + (dur - .3) * k / n for k in range(n)]; c = max([k for k in range(n) if lt >= ts[k]] or [0]); day = 0.0 if v.get("nit") else 1.0; q0 = NIT if not day else DAY
    _fons(p, day, 1236, (("fanal", 60, 1.0),), t, v.get("k", 2)); ri = [((255, 246, 214), 9, -7, .8)]; sd = ((60, 40, 100), -9, 6, .28); S = [["hipshake", "stand", "groove", "point", "phone", "talk"][(c_ * 2 + len(Q[c_][0])) % 6] for c_ in range(n)]
    for k in range(c):          # the row behind
        u = _k(lt, ts[k + 1], .4); x = 330 + ((110, 985, 800, 660)[k % 4] - 330) * u; fig(p, x, 1420 - 130 * u, 1.72 - .92 * u, cast(Q[k][0]), "stand", "q" if k % 2 else "front", t + k, q0["amb"], q0["ka"] + .1 * u, ri, sd, face=Q[k][3] if len(Q[k]) > 3 else "smile", hold=coses(Q[k][0]) if Q[k][0] != "oma" else None)
    q = Q[c]; u = prog(lt, ts[c], .34); x = -260 + 590 * ease_back(u); gl = _bump(lt, ts[c] + .3, .5); K = cast(q[0]); a = lt - ts[c]
    p.glow(330, 1120, 420, (255, 240, 190), .30 + .5 * gl); pose = "walk" if u < .85 else dict(oma=dict(lean=2, head=3 * math.sin(t), an=(20, 34), af=(-30, 40), ln=(5, 0), lf=(-6, -6)), spaeti=dict(lean=-5, head=4 * math.sin(t * 2), an=(30, 96), af=(24, 92), ln=(6, 0), lf=(-7, -8)), student=dict(lean=-4, head=4 * math.sin(t * 2), an=(28, 104), af=(18, 92), ln=(6, 0), lf=(-7, -8))).get(q[0], S[c]); fig(p, x, 1420, 1.72, K, pose, "q", t, q0["amb"], q0["ka"], ri, sd, face=("smile", q[3] if len(q) > 3 else "smile", ease_out(prog(a, .4, .25))), hold=coses(q[0]), yaw=30 - 22 * prog(a, .35, .3))
    e = ease_back(prog(a, .22, .32))          # the sign shoots out of the pavement and wobbles
    if e > 0:
        with p.at(570, 1424, 1.0, rot=7 * math.exp(-4 * max(0, a - .3)) * math.sin(a * 24)):
            p.c.save(); p.c.clipRect(skia.Rect.MakeLTRB(-300, -1200, 700, 2)); p.c.translate(0, 180 + 820 * (1 - min(e, 1.08))); kiez.rotol(p, 0, 0, 1.95, t, q[1], q[2] if len(q) > 2 else "1-9"); p.c.restore()
        for k in range(6): w = clamp(a / .6); p.ell(600 + (k - 2.5) * 34 * (1 + w), 1424 - 40 * math.sin(math.pi * w), 16 * (1 - w) + 2, None, (190, 180, 190), INK, 4, a=1 - w) if w < 1 else None

# ------------------------------------------------------------------ 4. the Kiez walks past
def desfilada(p, lt, dur, v, t, first):
    """Everybody of the Kiez walks past, each with their own walk and their own thing, and Bärli greets them from the advertising column. qui: cast names in order of appearance · diu: what Bärli says at `at` · nit."""
    Q = v.get("qui", ["oma", "raver", "student", "boss", "spaeti", "punk", "tourist", "hipster"]); day = 0.0 if v.get("nit") else 1.0; q0 = NIT if not day else DAY; ri = [((255, 246, 214), 8, -6, .7)]; sd = ((60, 40, 100), -9, 6, .28)
    _fons(p, day, 1236, (("litfass", 610, 1.12), ("paperera", 60, .95), ("pumpe", 950, 1.0)), t, v.get("k", 0)); V = dict(oma=150, raver=250, student=230, boss=380, spaeti=210, punk=260, tourist=190, hipster=240, inspector=220, bouncer=180, dj=260, wg=300)
    M = []
    for i, n in enumerate(Q):
        d = 1 if i % 2 == 0 else -1; x = 120 + 150 * i * d + (900 if d < 0 else 0) if False else None; sp = V.get(n, 230); L_ = 1500; x = (i * 397 + sp * (lt + .6)) % L_ - 210; M.append((i % 2, n, x if d > 0 else W - x, d, i))
    def one(n, x, d, i, row):
        y, s = ((1272, .92), (1350, 1.16), (1520, 1.5))[row]; w = dict(oma=.62, boss=1.5, raver=.9, tourist=.75, spaeti=.8).get(n, 1.0); tt = t * w + i; sn = math.sin(tt * 6.6); cs = math.cos(tt * 6.6); G = dict(lean=5, head=-2, an=(-30 * sn, -30 * sn + 26), af=(30 * sn, 30 * sn + 26), ln=(28 * sn, 28 * sn - 22 * max(0, -cs) - 6), lf=(-28 * sn, -28 * sn - 22 * max(0, cs) - 6), up=5 * abs(cs))
        G.update(dict(oma=dict(lean=13, head=8, an=(-26, -18), ln=(16 * sn, 16 * sn - 10), lf=(-16 * sn, -16 * sn - 10)), raver=dict(lean=-6 + 8 * sn, head=-14 * sn, an=(30, 120 + 10 * sn)), student=dict(an=(30, 104), lean=-4), spaeti=dict(an=(26, 92), af=(20, 88), lean=-7), boss=dict(lean=14, an=(6, 4)), punk=dict(lean=-8, head=10 * sn, an=(20, 120)), tourist=dict(head=-16 + 8 * math.sin(t), an=(40, 130)), hipster=dict(lean=-5, head=-6, an=(24, 120)), wg=dict(head=20, an=(20, 116)), inspector=dict(lean=2, an=(20, 110))).get(n, {}))
        fig(p, x, y, s, cast(n), G, "side", tt, q0["amb"], q0["ka"], ri, sd, flip=d < 0, face=dict(oma="suspicious", raver="grin", boss="angry", tourist="open", punk="bored", student="worried", spaeti="smile", hipster="smug").get(n, "smile"), hold=coses(n), talk=.5 + .5 * math.sin(t * 17) if n == "boss" else 0)
    for row in (0, 1):
        [one(n, x, d, i, r_) for r_, n, x, d, i in M if r_ == row]
        if row == 1:
            at = v.get("at", dur * .55); nx = min((abs(x - 500), x) for _, _, x, _, _ in M)[1]; bear(p, 540, 1450, 330, "star" if at <= lt < at + 1.4 else "happy", (150 + 14 * math.sin(t * 8), -28) if math.sin(t * 1.4) > -.2 else (212, -30), (clamp((nx - 540) / 300, -1, 1), -.3), TALK[0], 0, v.get("roba", "hoodie"), None, v.get("prop"), t, **q0, rims=ri, shade=sd)
    if v.get("diu"): bafarada(p, 360, 790, v["diu"], (500, 1020), ease_back(prog(lt, v.get("at", dur * .55), .3)))
    [one(n, x, d, i, r_) for r_, n, x, d, i in M if r_ == 2 and False]

# ------------------------------------------------------------------ 5. front row of line 100
def bus100(p, lt, dur, v, t, first):
    """Upstairs in the double-decker, front row: the Brandenburg Gate comes closer under the trees. preu: what the display shows at `at` (one checked fare!) · diu: the same for words (default "WAGEN HÄLT") · qui: two neighbours in the front row (oma, tourist), Bärli sits between them · nit."""
    from .citytoons import gate
    at = v.get("at", dur * .55); day = 0.0 if v.get("nit") else 1.0; u = smooth(clamp(lt / dur)); sh = 3 * math.sin(t * 9) + 2 * math.sin(t * 23); HZ = 1010
    p.c.save(); p.c.translate(.4 * sh, sh)
    if day: p.rr(-20, -20, W + 20, HZ + 20, 0, grad(0, HZ, (112, 180, 232), (252, 234, 206)), None)
    else: sky(p, 0)
    tv_tower(p, 250, HZ + 30, .62, not day)
    p.rr(-20, HZ, W + 20, H, 0, grad(HZ, 1500, (128, 122, 136) if day else (60, 52, 92), (92, 88, 106) if day else (34, 28, 64)), None)
    z = .46 + .42 * u; p.c.save(); p.c.translate(540, HZ + 14 + 40 * u); p.c.scale(z, z); p.image(gate(day), -500, -640); p.c.restore()
    for k in range(9): q = ((k / 9 + t * .16) % 1) ** 2.6; y = HZ + 16 + 700 * q; p.poly([(540 - 5 - 20 * q, y), (540 + 5 + 20 * q, y), (540 + 6 + 32 * q, y + 8 + 110 * q), (540 - 6 - 32 * q, y + 8 + 110 * q)], (244, 242, 236), None, a=.9)
    for k in sorted(range(7), key=lambda k: (k / 7 + t * .10) % 1):          # lime trees and lamps stream past
        q = ((k / 7 + t * .10) % 1) ** 2.2; s_ = .16 + 1.7 * q
        for sd in (-1, 1): x = 540 + sd * (330 + 900 * q); y = HZ + 20 + 420 * q; (tree(p, x, y, s_ * 1.0) if k % 2 == 0 else kiez.fanal(p, x, y, s_ * .9, t, not day, dx=sd))
    p.c.restore()
    # the bus round the window: yellow frame, pole, the ledge with the legs of the front row
    F = skia.Path().addRect(skia.Rect.MakeLTRB(-30, -30, W + 30, H + 30)); F = skia.Op(F, skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(46, 330, W - 46, 1330), 60, 60)), skia.PathOp.kDifference_PathOp); p.path(F, (74, 74, 92) if day else (48, 44, 74), INK, 9); q = skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(28, 312, W - 28, 1348), 74, 74)); p.path(q, None, kiez.YB, 15); p.path(q, None, INK, 4)
    p.poly([(120, 340), (330, 340), (90, 1000), (60, 1000), (60, 520)], WHITE, None, a=.10); p.line([(60, 1230), (W - 60, 1230)], INK, 32); p.line([(60, 1230), (W - 60, 1230)], YEL, 22); p.line([(60, 1225), (W - 60, 1225)], (255, 240, 170), 5)
    am = (150, 140, 180) if day else (80, 66, 130); ri = [((255, 246, 214), 0, -9, 1.0)]; sd = ((30, 16, 60), 0, 12, .35); N = v.get("qui", ["oma", "tourist"]); ex = lt > at
    from .caricatura import cast as C_
    for i, x in ((0, 190), (1, 890)):          # from behind, heads turn to each other when the price comes
        fig(p, x, 1990 - 120 * (N[i] in ('oma', 'spaeti')), 1.9, C_(N[i]), dict(lean=2 * math.sin(t * 1.3 + i), head=4 * math.sin(t * 1.1 + i), an=(20, 30) if i or not ex else (150, 160), af=(-20, -30), ln=(3, 0), lf=(-3, 0)), "back", t + i, am, .16, ri, sd)
    for a in (360, 720): p.line([(a, 330), (a, 712)], INK, 18); p.line([(a, 330), (a, 712)], (150, 150, 166), 9)
    tx = v.get("preu") if ex and v.get("preu") else v.get("diu", "WAGEN HÄLT") if ex else "100 " + v.get("cap", "ZOO"); w = 300; p.rr(540 - w, 706, 540 + w, 822, 14, (20, 20, 26), INK, 9); p.text(540, 766, tx, 92, (255, 190, 50), max_w=2 * w - 50); p.glow(540, 764, 320, (255, 170, 40), .22 + .5 * _bump(lt, at, .5)); ex and not day and p.glow(540, 764, 460, (255, 170, 40), .2)
    def seat(z, x): piece(z, soft([(x - 150, 1560), (x + 150, 1560), (x + 170, H + 40), (x - 170, H + 40)], 46), (48, 70, 120), 8); z.rr(x - 120, 1530, x + 120, 1566, 16, YEL, INK, 7); r = R(int(x)); [z.rr(x - 120 + 230 * r.random(), 1600 + 260 * r.random(), x - 120 + 230 * r.random() + 20, 1612 + 260 * r.random(), 5, [(240, 120, 90), (110, 200, 220), (250, 220, 130)][k % 3], None) if False else z.ell(x - 126 + 252 * r.random(), 1600 + 280 * r.random(), 7, None, [(240, 120, 90), (110, 200, 220), (250, 220, 130)][k % 3], None) for k in range(26)]
    bear(p, 540, 1640 - 26 * _bump(lt, at, .4), 440, "star" if ex else "happy", (150 if ex else 212, -40), (-.2, -.2), TALK[0], 0, v.get("roba", "tourist"), None, None, t, rot=2 * math.sin(t * 2), amb=am, ka=.08, rims=ri, shade=sd, sh=0)
    [lit(p, lambda z, x=x: seat(z, x), (x - 200, 1500, x + 200, H), amb=am, ka=.16, rims=ri, shade=sd) for x in (190, 540, 890)]

SETS = {"reaccio": reaccio, "conversa": conversa, "tipus": tipus, "desfilada": desfilada, "bus100": bus100}
def _ts(v, d, n, a=.15, b=.5): return v.get("ats") or [a + (d - b) * k / n for k in range(n)]
EVENTS = {"reaccio": lambda v, d, f: [(v.get("at", d * .5), "thud"), (v.get("at", d * .5) + .05, "boing")], "conversa": lambda v, d, f: [(a, "pop") for a in _ts(v, d, len(v.get("linies", [0, 0])))], "tipus": lambda v, d, f: [(a + .25, "pop") for a in _ts(v, d, len(v.get("qui", [0] * 3)), .05, .3)], "desfilada": lambda v, d, f: [(v.get("at", d * .55), "pop")] if v.get("diu") else [], "bus100": lambda v, d, f: [(v.get("at", d * .55), "ding")]}

# ------------------------------------------------------------------ 6. one Plattenbau, every window a life
@functools.lru_cache(4)
def _platte(day):
    """Front of a Plattenbau, 1080 x 1920: concrete slabs with exposed pebbles, dark joints, rows of identical windows and loggias with coloured panels (holes at FIN)."""
    c = mix((74, 70, 106), (206, 200, 190), day)
    def d(p):
        r = R(4); p.rr(0, 0, W, H, 0, c, None)
        for j in range(6):
            for i in range(3):
                x, y = 360 * i, 330 * j + 120 - 330; q = mix(c, dark(c, .10), r.random()); p.rr(x + 3, y + 3, x + 357, y + 327, 3, q, None); [p.ell(x + 8 + 344 * r.random(), y + 8 + 314 * r.random(), 1.4 + 2.2 * r.random(), None, dark(q, .2) if r.random() < .6 else light(q, .4), None) for _ in range(420)]; p.rr(x, y, x + 360, y + 330, 0, None, dark(c, .45), 7)
                if r.random() < .6: p.path(spline([(x + 40 + 200 * r.random(), y + 8), (x + 90 + 200 * r.random(), y + 8), (x + 100 + 180 * r.random(), y + 90)], True), dark(c, .25), None, a=.25)
    return layer(W, H, d)
FIN = [(360 * i + 46, 330 * j + 152) for j in range(4) for i in range(3)]          # top left corner of each window, 268 x 206
def finestres(p, lt, dur, v, t, first):
    """One Plattenbau front, twelve windows, twelve lives: the camera starts on one window and pulls back to the whole house; rents drop onto the windows one by one. preus: list (from the top left; None = no tag; the first six are under the headline, so use 6-11) · qui: cast names per window · ats: seconds of the tags · des: window the camera starts on (default 7) · fi: window that turns red or gold at the end, `at` · nit (default True)."""
    N = v.get("qui", ["wg", "oma", "dj", "boss", "student", "spaeti", "hipster", "punk", "oma", "raver", "tourist", "inspector"]); nit = v.get("nit", True); PR = v.get("preus", [None] * 6 + ["€480", "€1,250", "€690"]); n = sum(1 for q in PR if q); ts = iter(v.get("ats") or [dur * .34 + (dur * .5) * k / max(1, n) for k in range(n)]); T = [next(ts, 99) if q else None for q in PR]
    d0 = v.get("des", 7); u = _k(lt, v.get("obre", dur * .16), .9); z = 2.5 - 1.5 * u; cx, cy = FIN[d0][0] + 134, FIN[d0][1] + 110; fx, fy = 540 + (cx - 540) * (1 - u), 960 + (cy - 960) * (1 - u); ty = 960 + 100 * (1 - u)
    p.c.save(); p.c.translate(540, ty); p.c.scale(z, z); p.c.translate(-min(max(fx, 540 / z), W - 540 / z), -max(fy, ty / z)); p.image(_platte(0.0 if nit else 1.0), 0, 0)
    PAP = [(250, 200, 120), (246, 168, 120), (160, 200, 190), (230, 190, 210), (250, 214, 110), (190, 210, 150)]
    for i, (x, y) in enumerate(FIN):
        q = N[i % len(N)]; on = math.sin(i * 7.7) > -.75 or i == d0; L = cast(q); box = skia.Path().addRect(skia.Rect.MakeLTRB(x, y, x + 268, y + 206)); wall = PAP[i % 6] if on else (44, 42, 82); p.rr(x - 12, y - 12, x + 280, y + 218, 3, (236, 234, 228) if not nit else (120, 114, 150), INK, 6); p.rr(x, y, x + 268, y + 206, 0, grad(y, y + 206, light(wall, .15), dark(wall, .12)), None)
        with inside(p, box):
            r = R(i * 5); [p.line([(x + 22 * k, y), (x + 22 * k, y + 206)], dark(wall, .07), 6) for k in range(13)] if i % 2 else [p.ell(x + 20 + 34 * (k % 8), y + 20 + 40 * (k // 8), 6, None, dark(wall, .10), None) for k in range(40)]
            if on:
                lx = x + 60 + 150 * (i % 2); p.line([(lx, y), (lx, y + 34)], INK, 3.4); p.path(poly([(lx - 12, y + 32), (lx + 12, y + 32), (lx + 28, y + 56), (lx - 28, y + 56)]), [(226, 70, 70), (70, 150, 160), (250, 250, 240)][i % 3], INK, 3.4); p.glow(lx, y + 66, 120, (255, 236, 170), .8)
                X = x + 134 + 34 * (-1) ** i; party = q in ("raver", "dj", "punk"); fc = dict(oma="suspicious", raver="grin", boss="angry", student="tired", spaeti="laugh", hipster="smug", punk="scream", tourist="love", wg="yum", dj="bored", inspector="flat", bouncer="kiss").get(q, "smile"); hit = T[i] is not None and i < len(PR) and lt > T[i] if i < len(PR) else False
                if party: [p.glow(x + 60 + 90 * k, y + 40, 110, [(240, 60, 160), (60, 200, 250), (250, 220, 70)][(int(t * 3) + k) % 3], .7) for k in range(3)]
                fig(p, X, y + 104 + alt(L, .80), .80, L, "groove" if party else dict(lean=2 * math.sin(t * 1.2 + i), head=6 * math.sin(t * 1.1 + i), an=(24, 120 + 8 * math.sin(t * 2 + i)), af=(-14, -30), ln=(3, 0), lf=(-3, 0)), ["front", "q"][i % 2], t + i, (255, 220, 170), .10, [((255, 240, 190), 4, -6, .7)], ((60, 30, 80), -6, 5, .3), face="shock" if hit else fc, hold=coses(q) if q in ("hipster", "raver", "student") else None)
                if i % 4 == 3: p.rr(x + 196, y + 130, x + 262, y + 206, 3, (120, 80, 60), INK, 3.4); [p.rr(x + 202 + 11 * k, y + 138, x + 211 + 11 * k, y + 166, 1, [(230, 90, 80), (90, 170, 200), (250, 200, 80)][k % 3], INK, 2) for k in range(5)]
            else: p.path(poly([(x + 10, y + 206), (x + 130, y), (x + 176, y), (x + 60, y + 206)]), WHITE, None, a=.08); p.ell(x + 200, y + 160, 7, None, (250, 230, 120), None); p.ell(x + 222, y + 160, 7, None, (250, 230, 120), None)          # only the cat is at home
            cu = [(230, 110, 90), (110, 150, 200), (240, 232, 214)][i % 3]; [p.path(spline([(a, y - 4), (b, y - 4), (b - sd * 8, y + 100), (b + sd * 5, y + 210), (a, y + 210)], False), cu, INK, 3.4) for a, b, sd in ((x - 4, x + 42, 1), (x + 272, x + 228, -1))]
        p.rr(x, y, x + 268, y + 206, 0, None, INK, 5); p.line([(x + 134, y), (x + 134, y + 206)], (236, 234, 228) if not nit else (150, 144, 176), 0.1)
        lo = [(226, 120, 90), (240, 190, 90), (100, 160, 150), (110, 130, 190)][(i * 3 + i // 3) % 4]; p.rr(x - 22, y + 172, x + 290, y + 246, 4, mix(lo, (50, 44, 90), .45 if nit else 0), INK, 6); [p.line([(x - 22 + 39 * k, y + 176), (x - 22 + 39 * k, y + 242)], INK, 2.4, .35) for k in range(1, 8)]; p.rr(x - 26, y + 164, x + 294, y + 180, 3, (150, 150, 166), INK, 4)
        if i % 3 == 1: p.ell(x + 262, y + 150, 24, 28, (224, 224, 232), INK, 4); p.line([(x + 262, y + 150), (x + 244, y + 140)], INK, 4)
        elif i % 3 == 0: [p.ell(x + 10 + 26 * k, y + 160 - 5 * (k % 2), 15, None, [(90, 160, 90), (236, 90, 110), (110, 180, 100)][k % 3], INK, 3) for k in range(5)]
    p.image(kiez.voravia(0.0 if nit else 1.0), 0, 1668); p.rr(372, 1446, 708, 1672, 4, (70, 90, 110) if nit else (120, 150, 170), INK, 7); p.rr(392, 1468, 536, 1668, 3, (255, 226, 150), INK, 5); p.rr(544, 1468, 688, 1668, 3, (255, 226, 150), INK, 5); p.glow(540, 1570, 260, (255, 226, 150), .6); p.rr(330, 1424, 750, 1452, 4, (200, 90, 70), INK, 6); [kiez.THINGS[a](p, b, 1700, .8, t) for a, b in (("bici", 150), ("caixa_gris", 960))]
    for i, (x, y) in enumerate(FIN):
        if i < len(PR) and PR[i] and lt >= T[i]:
            e = ease_back(prog(lt, T[i], .3)); fi = v.get("fi") == i and lt > v.get("at", dur * .85)
            with p.at(x + 134, y + 206, e * (1 + .25 * _bump(lt, v.get("at", dur * .85), .4) * fi), rot=-3 + 6 * (i % 2)): w = 44 + 23 * len(PR[i]); p.rr(-w - 2, -44, w + 2, 50, 12, (226, 44, 64) if fi else (255, 214, 60), INK, 8); p.text(0, 5, PR[i], 84, WHITE if fi else INK, max_w=2 * w - 20)
    p.c.restore()

# ------------------------------------------------------------------ 7. something is written on the Wall
def grafit(p, lt, dur, v, t, first):
    """Night, a painted piece of the Wall: somebody sprays `text` on it letter by letter while the neighbour keeps watch; at the end the torch of the inspector catches them. text: 1-2 lines (\\n), up to 9 letters a line · color · des / at: first second of spraying, second when it is finished · pilla: False = nobody comes · qui: who sprays (raver) · barli: False = without him."""
    TX = v.get("text", "€0\nEINTRITT").split("\n"); a0, at = v.get("des", .3), v.get("at", dur * .68); u = clamp((lt - a0) / max(.1, at - a0)); pill = v.get("pilla", True) and lt > at + .25; c = tuple(v.get("color", (255, 214, 60))); sky(p, 0); tv_tower(p, 880, 760, .70, True); kiez.carrer(p, 0.0, 800, .34, 1)
    p.image(kiez.voravia(0.0), 0, 1330); kiez.mur(p, -40, 1346, 1.9, t, w=620, k=1); D = skia.Path().addRect(skia.Rect.MakeLTRB(0, 760, W, 1340))
    with inside(p, D): p.rr(30, 790, W - 30, 1180, 120, (36, 26, 70), None, a=.80, blur=10)
    n = sum(len(q) for q in TX); k = u * n; i = 0; tip = (200, 980); size = 250 if len(TX) == 1 else 184
    for j, q in enumerate(TX):
        y = 985 if len(TX) == 1 else 886 + 186 * j; wid = min(900, .52 * size * len(q)); sz = size
        for m, ch in enumerate(q):
            x = 540 - wid / 2 + wid * (m + .5) / len(q); w = clamp(k - i); i += 1
            if w > 0:
                with p.at(x, y, 1, rot=5 * math.sin(i * 2.3)): p.text(5, 9, ch, sz, dark(c, .55), a=w, max_w=wid / len(q) * 1.15); p.text(0, 0, ch, sz, c, a=w, max_w=wid / len(q) * 1.15); w > .9 and i % 2 and (lambda h: (p.line([(10, 50), (10, 50 + h)], c, 8), p.ell(10, 50 + h, 6, None, c, None)))(70 * clamp((k - i) / 3 + .2))
                tip = (x + 30 * math.sin(t * 20), y + 50 * math.cos(t * 13)) if 0 < w < 1 or w >= 1 and i <= k + 1 else tip
    am = (80, 64, 130); ri = [((255, 236, 170), 8, -8, .9)] if pill else [((255, 200, 120), 7, -7, .5)]; sd = ((24, 14, 60), -8, 6, .4); q = v.get("qui", "raver"); px = min(max(tip[0] + 150, 200), 940) if u < 1 else 800; run = prog(lt, at + .7, .8) if pill else 0
    for g in range(9 if 0 < u < 1 else 0): e = (t * 4 + g / 9) % 1; p.ell(tip[0] + (px - 70 - tip[0]) * (1 - e) * .7 + 20 * math.sin(g * 9 + t * 30) * e, tip[1] + 90 * (1 - e) + 24 * math.cos(g * 5 + t * 22) * e, 8 + 26 * e, None, c, None, a=.34 * (1 - e * .6), blur=5)
    def can(z, x, y, b): piece(z, soft([(x - 11, y - 34), (x + 11, y - 34), (x + 11, y + 20), (x - 11, y + 20)], 4), c, 3.6); z.rr(x - 6, y - 46, x + 6, y - 34, 2, WHITE, INK, 3)
    fig(p, px + 500 * run * run, 1470, 1.42, cast(q), dict(lean=-4, head=-14 + 4 * math.sin(t * 5), an=(118 + 16 * math.sin(t * 13), 150 + 18 * math.sin(t * 13)), af=(16, 60), ln=(10, 2), lf=(-12, -10)) if run <= 0 and not pill else "walk" if run > 0 else "hands_up", "side", t * (2.2 if run > 0 else 1), am, .28, ri, sd, flip=run <= 0, face="shock" if pill else "grin", hold=can)
    if v.get("barli", True): bear(p, 130, 1560, 236, "shock" if pill else "cheeky", (150, 40) if pill else (214, -30), (.6, -.4) if not pill else (.9, 0), TALK[0], 0, v.get("roba", "detective"), None, None, t, rot=3 * math.sin(t * 2), amb=am, ka=.20, rims=ri, shade=sd)
    if pill: e = ease_out(prog(lt, at + .25, .2)); p.path(poly([(W + 60, 1180), (W + 60, 1260), (-80, 1640), (-80, 760)]), (255, 246, 190), None, a=.34 * e, blur=14, mode="Screen"); p.glow(1060, 1216, 300, (255, 246, 200), e); v.get("diu", "HALLO?!") and bafarada(p, 800, 716, v.get("diu", "HALLO?!"), (1130, 1150), ease_back(prog(lt, at + .35, .28)), YEL, size=78)

# ------------------------------------------------------------------ 8. currywurst, from inside the tray
def currywurst(p, lt, dur, v, t, first):
    """Giant paper tray at a snack stand at night: the sausage slices bathe in sauce like in a hot tub, curry powder falls like snow, the wooden fork dives in at `at` and takes one; the others scream. preu: on the sign of the stand · qui: who eats (punk, boss ...) · nom: name of the stand."""
    at = v.get("at", dur * .62); sky(p, 0); kiez.carrer(p, 0.0, 1120, .44, 2); tv_tower(p, 150, 820, .7, True)
    p.image(kiez.voravia(0.0), 0, 1120); p.rr(0, 1120, W, H, 0, (20, 12, 50), None, a=.25); p.rr(300, 520, W + 40, 1130, 10, grad(520, 1130, (190, 60, 56), (120, 34, 50)), INK, 8); p.rr(360, 690, W + 40, 1000, 6, grad(690, 1000, (255, 226, 150), (246, 170, 90)), INK, 8); p.glow(760, 840, 520, (255, 210, 130), .7)
    p.c.save(); p.c.clipRect(skia.Rect.MakeLTRB(364, 400, W, 1010)); fig(p, 610, 880 + alt(cast("spaeti"), 1.35), 1.35, cast("spaeti", hat="toque", cut="tee", top=(240, 240, 236)), dict(lean=2, head=6 * math.sin(t * 2), an=(30, 120 + 20 * math.sin(t * 6)), af=(-20, -60), ln=(3, 0), lf=(-3, 0)), "front", t, (255, 220, 170), .1, [((255, 240, 190), 0, -6, .8)], face="smile"); p.c.restore(); p.rr(296, 1000, W + 40, 1130, 6, (150, 46, 54), INK, 8); [p.rr(300 + 60 * k, 1016, 330 + 60 * k, 1116, 2, (220, 90, 80), None, a=.5) for k in range(14)]
    [p.path(spline([(290 + 80 * k, 500), (370 + 80 * k, 500), (382 + 80 * k, 620), (342 + 80 * k, 650), (296 + 80 * k, 620)], True), (250, 244, 232) if k % 2 else (226, 60, 60), INK, 6) for k in range(11)]; v.get("nom") and board(p, 800, 560, v["nom"], 1.35, YEL, INK, 1, -2, w=340)
    if v.get("preu"): board(p, 930, 820, v["preu"], 1.3, (34, 40, 50), (255, 240, 200), ease_back(prog(lt, v.get("preu_at", .5), .3)), 4, w=170)
    E = v.get("qui", "punk"); am = (150, 110, 130); ri = [((255, 210, 130), 9, -8, .9)]; sd = ((40, 16, 60), -9, 7, .35); ok = lt > at + .75
    p.c.save(); p.c.clipRect(skia.Rect.MakeLTRB(0, 0, W, 1500)); fig(p, 190, 1030 + alt(cast(E), 1.95), 1.95, cast(E), dict(lean=5, head=8 + 3 * math.sin(t * 2), an=(30, 60), af=(-10, 10), ln=(3, 0), lf=(-3, 0)), "q", t, am, .16, ri, sd, face=("love" if lt < at + .5 else "yum") if E else "yum", lookv=.5); p.c.restore()
    # the tray
    T_ = [(70, 1250), (1040, 1230), (980, 1610), (150, 1630)]; p.ell(560, 1630, 520, 40, (8, 4, 20), None, a=.5, blur=14); piece(p, poly(T_), (250, 244, 232), 9); [p.line([(x, 1246 - (x - 70) * .02), (150 + (x - 70) * .856, 1626)], (222, 208, 190), 5) for x in range(130, 1030, 70)]; S_ = spline([(84, 1262), (300, 1214), (560, 1226), (820, 1206), (1026, 1250), (1000, 1330), (740, 1352), (420, 1344), (130, 1346)], True); p.path(S_, grad(1210, 1350, (226, 64, 40), (160, 26, 30)), INK, 8); p.path(spline([(150, 1262), (320, 1234), (560, 1244), (540, 1258), (330, 1256)], True), (255, 150, 110), None, a=.7)
    fo = at; dv = _k(lt, fo - .3, .3); up = _k(lt, fo + .12, .6); G = 2
    for k, (x, y) in enumerate(((190, 1262), (372, 1246), (560, 1262), (750, 1240), (920, 1258))):
        bob = 7 * math.sin(t * 2.2 + k * 1.4); scare = clamp((lt - fo + .1) * 6) if lt > fo - .1 else 0; lift = 640 * up if k == G else 0; x_, y_ = x - 260 * up * (k == G), y + bob - lift
        if k == G and up >= .98: continue
        with p.at(x_, y_, 1, rot=8 * math.sin(t * 1.7 + k) + (20 * math.sin(t * 30) * .3 if scare else 0)):
            piece(p, spline([(-82, -18), (-60, -74), (0, -92), (60, -74), (82, -18), (76, 40), (0, 58), (-76, 40)], True), (206, 120, 74), 7); p.ell(0, -30, 66, 48, (244, 184, 140), INK, 5); [p.ell(-40 + 80 * R(k * 9 + m).random(), -56 + 50 * R(k * 7 + m).random(), 4, None, (214, 130, 100), None) for m in range(7)]
            for e in (-1, 1): p.ell(e * 22, -42, 14 + 5 * scare, 15 + 7 * scare, WHITE, INK, 4); p.ell(e * 22 + (5 * (1 if k < G else -1) if scare else 3 * math.sin(t + k)), -40 - (4 if scare else 0), 6.5, None, INK, None)
            (p.ell(0, -12, 12, 15, (110, 20, 40), INK, 4) if scare else p.curve([(-15, -18), (0, -6), (15, -18)], None, INK, 5)); k in (0, 3) and not scare and (p.rr(-38, -52, -8, -34, 7, INK, None), p.rr(8, -52, 38, -34, 7, INK, None), p.line([(-10, -46), (10, -46)], INK, 5))
            p.path(spline([(-84, 34), (-40, 20), (0, 32), (44, 18), (86, 34), (70, 64), (-70, 64)], True), (196, 42, 34), None) if k != G or up <= 0 else None
    p.path(spline([(96, 1300), (300, 1286), (560, 1300), (820, 1284), (1014, 1300), (990, 1342), (560, 1356), (130, 1346)], True), (190, 38, 34), None); [p.ell(120 + 830 * R(k).random(), 1322 - 10 * ((t * .8 + k * .31) % 1), 9 * ((t * .8 + k * .31) % 1) + 3, None, (232, 90, 60), INK, 2.6) for k in range(9)]
    piece(p, poly([(104, 1340), (1012, 1326), (980, 1612), (150, 1632)]), (250, 244, 232), 9); [p.line([(x, 1340), (150 + (x - 104) * .914, 1626)], (222, 208, 190), 5) for x in range(160, 1000, 70)]; p.curve([(104 + 35 * k, 1342 + 9 * (k % 2) - .4 * k) for k in range(27)], None, (214, 198, 176), 7); [p.path(spline([(x - w, y), (x, y - w * .6), (x + w, y), (x, y + w * .7)], True), (238, 214, 176), None) for x, y, w in ((260, 1420, 40), (800, 1560, 54), (560, 1600, 24))]
    if -.3 < lt - fo < .9: X, Y = 560 - 260 * up + 20, 1210 - 640 * up - 500 * (1 - dv); p.line([(X + 250, Y - 380), (X + 20, Y - 60)], INK, 34); p.line([(X + 250, Y - 380), (X + 20, Y - 60)], (226, 178, 116), 22); [(p.line([(X + 20 + a, Y - 64 + a * .5), (X - 20 + a, Y + 20 + a * .5)], INK, 20), p.line([(X + 20 + a, Y - 64 + a * .5), (X - 20 + a, Y + 20 + a * .5)], (226, 178, 116), 10)) for a in (-24, 24)]
    r = R(3)
    for k in range(70): z = r.random(); y = (r.random() * 1000 + t * (110 + 120 * z)) % 900 + 420; x = r.random() * W + 20 * math.sin(t * 2 + k); y < 1290 and p.ell(x, y, 3 + 4 * z, None, [(250, 190, 50), (236, 150, 30)][k % 2], None, a=.9)          # curry snow
# ------------------------------------------------------------------ 9. the back yard, from the bottom
def hof(p, lt, dur, v, t, first):
    """Flat on your back in a Berlin back yard: four walls run up to a small square of sky; Bärli leans over you and at `at` every window opens and a neighbour looks down. diu: what they shout · pregunta: what Bärli calls before · qui: who looks out · cel: "nit" or "dia"."""
    at = v.get("at", dur * .45); nit = v.get("cel", "dia") == "nit"; N = v.get("qui", ["oma", "boss", "punk", "wg", "hipster", "spaeti", "student", "raver"]); c0, c1 = (360, 560), (720, 880); day = 0.0 if nit else 1.0; sw = 3 * math.sin(t * .8)
    A = [(-900, -1500), (W + 900, -1500), (W + 620, 1480), (-620, 1480)]; B = [(330 + sw, 250), (750 + sw, 250), (710 + sw, 470), (370 + sw, 470)]
    C = [mix((70, 60, 100), q, day) for q in ((222, 190, 140), (196, 176, 156), (206, 156, 130), (232, 214, 176))]; L_ = lambda a, b, u: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u); dp = lambda f: 1 - (1 - f) ** 1.0 * 1.0
    def P(w, a, h):          # wall w (0 top, 1 right, 2 bottom, 3 left), a along it 0..1, h height 0 (ground) .. 1 (roof), with perspective
        z = 1 / (1 + 4.2 * h); z1 = 1 / 5.2; u = (1 - z) / (1 - z1); g = L_(A[w], A[(w + 1) % 4], a); r = L_(B[w], B[(w + 1) % 4], a); return L_(g, r, u)
    p.rr(0, 0, W, H, 0, grad(230, 480, (26, 24, 76) if nit else (110, 186, 240), (70, 60, 130) if nit else (214, 238, 250)), None)
    if nit: [p.ell(340 + 400 * R(k).random(), 250 + 220 * R(k + 50).random(), 2.6, None, WHITE, None) for k in range(26)]; p.ell(640, 330, 34, None, (255, 244, 206), None); p.glow(640, 330, 150, (255, 244, 206), .6)
    else: x = 330 + (t * 26) % 460; [p.ell(x + a, 350 + b, r_, None, WHITE, None) for a, b, r_ in ((0, 0, 30), (34, -10, 38), (72, 2, 28))]
    W_ = []
    for w in (1, 3, 2):
        q = poly([P(w, 0, 0), P(w, 1, 0), P(w, 1, 1), P(w, 0, 1)]); p.path(q, mix(C[w], (30, 20, 60), (.10, .10, .0, .24)[w]), INK, 6); p.poly([P(w, 0, .97), P(w, 1, .97), P(w, 1, 1), P(w, 0, 1)], (150, 84, 74) if day else (70, 50, 84), INK, 5)
        for f in range(4):
            h0, h1 = .12 + .22 * f, .25 + .22 * f; p.line([P(w, 0, h0 - .05), P(w, 1, h0 - .05)], dark(C[w], .25), 4)
            for a in ((.27, .36), (.41, .50), (.55, .64), (.69, .78)) if w == 2 else (((.72, .78), (.84, .90)) if w == 1 else ((.10, .16), (.22, .28))):
                d = poly([P(w, a[0], h0), P(w, a[1], h0), P(w, a[1], h1), P(w, a[0], h1)]); k = len(W_); lit_ = (k * 7) % 5 < 2; p.path(d, light(C[w], .35), INK, 9); p.path(d, (255, 220, 140) if lit_ and nit or (lit_ and lt > at) else (70, 84, 124) if nit else (124, 164, 196), INK, 4); m = ((a[0] + a[1]) / 2); p.line([P(w, m, h0), P(w, m, h1)], (246, 242, 232), 5 / (1 + f * .5)); p.line([P(w, a[0], h0 + .08), P(w, a[1], h0 + .08)], (246, 242, 232), 5 / (1 + f * .5)); W_.append((w, f, P(w, m, h0 + .035), 1 / (1 + 4.2 * h0), P(w, a[0], h0), P(w, a[1], h0)))
    p.image(kiez.voravia(day), 0, 1476); q = poly([(470, 1482), (470, 1400), (610, 1400), (610, 1482)]); [kiez.THINGS[a](p, b, 1530, c_, t) for a, b, c_ in (('bici', 920, .95), ('bici', 1040, .9))]
    for k, (c_, l_) in enumerate((((70, 120, 200), 'PAPIER'), ((240, 190, 60), 'WERTSTOFFE'), ((140, 96, 66), 'BIO'))): x = 70 + 112 * k; piece(p, soft([(x - 46, 1300), (x + 46, 1300), (x + 38, 1500), (x - 38, 1500)], 6), c_, 5); p.rr(x - 54, 1276, x + 54, 1304, 8, dark(c_, .2), INK, 5); p.rr(x - 34, 1350, x + 34, 1376, 3, WHITE, INK, 2.4); p.text(x, 1364, l_, 18, INK, max_w=62)
    wa = [P(1, .80, .42), P(3, .20, .42)]; p.curve([wa[0], ((wa[0][0] + wa[1][0]) / 2, wa[0][1] + 60), wa[1]], None, INK, 4)          # the washing line across
    for k in range(5): u = .18 + .16 * k; x = wa[0][0] + (wa[1][0] - wa[0][0]) * u; y = wa[0][1] + (wa[1][1] - wa[0][1]) * u + 62 * 4 * u * (1 - u) * .9; q = 8 * math.sin(t * 2 + k); c = [(240, 90, 110), (250, 250, 250), (90, 170, 210), (250, 200, 80), (150, 120, 210)][k]; p.path(poly([(x - 17, y), (x + 17, y), (x + 20 + q, y + 56), (x - 14 + q, y + 56)]) if k % 2 else spline([(x - 9, y), (x + 9, y), (x + 9 + q, y + 34), (x + 24 + q, y + 50), (x - 6 + q, y + 54)], True), c, INK, 4)
    pick = [17, 20, 2, 10, 23, 24, 3, 13, 26, 19]; on = lt >= at; am = (255, 236, 214) if day else (130, 110, 180)
    for j, n in enumerate(N):
        w, f, (x, y), z, e0, e1 = W_[pick[j % 10] % len(W_)]; e = ease_back(prog(lt, at + .05 * j, .25))
        if e <= 0: continue
        nx, ny = {0: (0, 1), 1: (-.5, -.2), 2: (0, -.2), 3: (.5, -.2)}[w]; s_ = 1.5 * z + .18; rot = {0: 180, 1: -90, 2: 0, 3: 90}[w] * (.0 if w != 0 else 0); X, Y = x + nx * 42 * s_ * e, y + ny * 42 * s_ * e; sh = 3 * math.sin(t * 23 + j)
        with p.at(X + sh, Y, s_ * e, rot={1: -24, 3: 24}.get(w, 0)): K = cast(n); [head(p, dict(head=(0, 0), ha=0), K, yaw={1: -36, 3: 36}.get(w, 12 * math.sin(j)), pitch=.3, layer_=l, t=t + j, face=v.get("cara", "angry"), talk=.5 + .5 * math.sin(t * 15 + j)) for l in ("behind", "front")]
    q = TALK[0]; a = "shock" if on else "happy"; bear(p, 540, 1660, 390, a, (150, 30) if not on else (196, -16), (.1, -.5), q, 0, v.get("roba", "hoodie"), None, v.get("prop"), t, rot=2 * math.sin(t * 1.6), amb=am, ka=.10, rims=[((200, 230, 255), 0, -11, .9)], shade=((30, 16, 60), 0, 14, .35), sh=0)
    if v.get("pregunta") and not on: bafarada(p, 700, 900, v["pregunta"], (600, 1120), ease_back(prog(lt, .15, .3)), size=76)
    if v.get("diu", "RUHE!"): bafarada(p, 540, 740 + 4 * math.sin(t * 30) * on, v.get("diu", "RUHE!"), (660, 905), ease_back(prog(lt, at + .28, .26)), YEL, size=110)


# ------------------------------------------------------------------ 10. the Spree from the water
def spree(p, lt, dur, v, t, first):
    """Water level on the Spree by the Oberbaum bridge: the excursion boat full of tourists passes with its price on the side; Bärli drifts by on a rubber ring. preu: price of the boat (checked!) · teu: his own tag (default "€0") at `at` · nit."""
    from .citytoons import _oberbaum, skyline, ubahn_side
    at = v.get("at", dur * .58); nit = v.get("nit", False); day = 0.0 if nit else 1.0; WL = 1130
    if nit: sky(p, 0)
    else: p.rr(0, 0, W, H, 0, grad(0, WL, (110, 184, 236), (252, 236, 210)), None); [p.ell(200 + 620 * k + 12 * lt + a, 330 + 90 * k + b, r_, None, WHITE, None, a=.9) for k in (0, 1) for a, b, r_ in ((0, 0, 44), (56, -16, 58), (116, 4, 40))]
    p.image(skyline(nit), 0, 560, a=.75); im = ubahn_side(2); k = .34; p.c.save(); p.c.translate(-620 + 170 * lt, 906 - 428 * k); p.c.scale(k, k); p.image(im); p.c.restore(); p.image(_oberbaum(), 0, 570)
    wv = lambda x, y, a: y + a * math.sin(x * .011 + t * 2.1 + y * .02) + .5 * a * math.sin(x * .023 - t * 1.5)
    def sea(y, c, a, up=None): p.path(skia.Path().addPoly([skia.Point(x, wv(x, y, a)) for x in range(-40, W + 60, 20)] + [skia.Point(W + 60, H + 20), skia.Point(-40, H + 20)], True), c, None); p.curve([(x, wv(x, y, a)) for x in range(-40, W + 60, 40)], None, up or light((90, 150, 180), .3), 4)
    w0, w1 = ((44, 50, 110), (20, 24, 66)) if nit else ((104, 164, 176), (48, 104, 130)); sea(WL, w0, 5)
    for q in range(34): r = R(q); y = WL + 20 + 190 * r.random(); x = (W * 1.2 * r.random() + 30 * math.sin(t + q)) % (W + 100) - 50; p.line([(x, y), (x + 40 + 60 * r.random(), y)], (255, 226, 170) if nit else (214, 240, 240), 4, .35 + .25 * math.sin(t * 3 + q))
    # the boat
    bx = -760 + (1200 + 130) * smooth(clamp(lt / (dur * .8))) + 20 * lt; by = 1290 + 4 * math.sin(t * 1.7); am = (255, 236, 214) if day else (110, 90, 160); ka = .05 if day else .25; ri = [((255, 246, 214), 8, -6, .7)]
    p.c.save(); p.c.translate(bx, by); p.c.rotate(.6 * math.sin(t * 1.3)); N = ["tourist", "oma", "boss", "wg", "tourist", "student"]
    for q, n in enumerate(N):
        K = cast(n, seed=q * 9 + 2) if False else cast(n); fig(p, -330 + 128 * q, -196 + alt(K, .72), .72, K, "phone" if q % 3 == 0 else dict(lean=3 * math.sin(t + q), head=5 * math.sin(t * 1.4 + q), an=(150 + 14 * math.sin(t * 8), 168) if q % 3 == 1 else (20, 110), af=(-10, -30), ln=(3, 0), lf=(-3, 0)), "q", t + q, am, ka, ri, face="open" if lt < at else "shock", look=.8, lookv=.5)
    piece(p, spline([(-470, -70), (-440, 70), (300, 78), (440, 30), (520, -92)], True), (236, 240, 244), 8); p.path(poly([(-464, 20), (430, 22), (300, 78), (-440, 72)]), (190, 50, 60), INK, 5); p.rr(-462, -96, 500, -66, 8, (70, 110, 160), INK, 6); [p.line([(a, -96), (a, -170)], INK, 7) for a in range(-440, 480, 115)]; p.line([(-446, -168), (470, -168)], INK, 9); p.line([(-446, -168), (470, -168)], (240, 240, 244), 4); [p.ell(20 + 130 * q, -16, 26, None, (140, 190, 214), INK, 6) for q in range(3)]
    p.line([(-440, -96), (-440, -330)], INK, 8); p.path(poly([(-436, -326), (-330 + 8 * math.sin(t * 5), -300), (-436, -262)]), (226, 60, 70), INK, 5); pr = v.get("preu"); p.rr(-420, -62, -60, 48, 10, WHITE, INK, 6); p.text(-240, -8, pr or "BERLIN 1 H", 96 if pr else 64, (226, 44, 64) if pr else INK, max_w=340); p.c.restore()
    sea(1330, mix(w0, w1, .35), 9); sea(1420, mix(w0, w1, .6), 12)
    # Bärli on his ring, a duck behind him
    x = 786 - 14 * lt; y = wv(x, 1500, 12); ro = 5 * math.sin(t * 1.9); cool = lt > at; p.c.save(); p.c.translate(x, y); p.c.rotate(ro)
    d = spline([(-210, -6), (-180, -52), (0, -72), (180, -52), (210, -6), (170, 46), (0, 64), (-170, 46)], True); piece(p, d, (250, 120, 160), 8); [p.path(spline([(a, -66 + abs(a) * .1), (a + 44, -62 + abs(a) * .1), (a + 40, 56 - abs(a) * .1), (a - 4, 60 - abs(a) * .1)], True), WHITE, INK, 4) for a in (-150, -22, 104)]; p.c.restore()
    p.c.save(); p.c.clipRect(skia.Rect.MakeLTRB(0, 0, W, y - 26)); bear(p, x, y + 84, 310, "cool" if cool else "happy", (150 if cool else 205, -34), (-.5, -.2), TALK[0], 0, v.get("roba", "lake"), None, v.get("prop", "coffee"), t, rot=ro, amb=am, ka=ka, rims=ri, shade=((60, 40, 100), -9, 6, .28), sh=0); p.c.restore()
    dx = (x - 330 + 30 * lt); dy = wv(dx, 1470, 12)
    with p.at(dx, dy, 1.1): piece(p, spline([(-50, -8), (-62, -40), (-30, -30), (10, -34), (40, -10), (20, 14), (-30, 14)], True), (150, 120, 100), 5); piece(p, spline([(12, -30), (10, -66), (34, -80), (54, -62), (44, -34), (34, -18)], True), (40, 130, 90), 5); p.path(poly([(52, -66), (78, -58), (52, -50)]), (250, 180, 60), INK, 4); p.ell(36, -62, 4, None, WHITE, INK, 2.4); p.line([(14, -32), (38, -28)], WHITE, 5)
    sea(1560, mix(w0, w1, .9), 12)
    if cool and v.get("teu", "€0"): e = ease_back(prog(lt, at, .3)); board(p, x + 20, 1010, v.get("teu", "€0"), 1.5, (60, 190, 110), WHITE, e, -5, w=116)

# ------------------------------------------------------------------ 11. moving house, fifth floor, no lift
def sofa(p, lt, dur, v, t, first):
    """Moving day in an Altbau staircase: two friends and a sofa climb floor after floor past the neighbours, Bärli sits on the sofa and gives orders; at `at` they reach the top and the door says `diu`. pisos: floor signs · qui: [front, back] · diu (default "FALSCHES HAUS" = wrong house)."""
    at = v.get("at", dur * .72); F_ = v.get("pisos", ["1. OG", "2. OG", "3. OG", "4. OG", "5. OG"]); u = smooth(clamp(lt / at)) * (len(F_) - .5); DX, DY = 900, 380; cx, cy = u * DX, -u * DY; go = lt < at; top = 1490; wall = (206, 186, 142)
    p.rr(0, 0, W, H, 0, grad(0, H, light(wall, .18), dark(wall, .10)), None); p.c.save(); p.c.translate(-cx, -cy)
    for k in range(-1, len(F_) + 1):
        X, Y = k * DX, -k * DY + top
        p.poly([(X - 40, Y - 430), (X + DX - 40, Y - 430 - DY), (X + DX - 40, Y + 900 - DY), (X - 40, Y + 900)], (74, 112, 96), None); p.line([(X - 40, Y - 430), (X + DX - 40, Y - 430 - DY)], (236, 214, 160), 12); p.line([(X - 40, Y - 404), (X + DX - 40, Y - 404 - DY)], INK, 4, .5)          # green oil paint half way up, like every old staircase
        # window with coloured glass, door with a neighbour, floor sign
        wx, wy = X + 300, Y - 1010; p.path(soft([(wx, wy + 330), (wx, wy + 90), (wx + 50, wy), (wx + 150, wy), (wx + 200, wy + 90), (wx + 200, wy + 330)], 50), (120, 78, 54), INK, 7); p.path(soft([(wx + 18, wy + 314), (wx + 18, wy + 96), (wx + 60, wy + 20), (wx + 140, wy + 20), (wx + 182, wy + 96), (wx + 182, wy + 314)], 40), grad(wy, wy + 314, (190, 226, 244), (250, 240, 210)), INK, 5); [p.poly([(wx + 18 + 55 * q, wy + 100), (wx + 73 + 55 * q, wy + 100), (wx + 45 + 55 * q, wy + 156)], [(230, 80, 80), (250, 200, 70), (70, 150, 120)][q], INK, 4) for q in range(3)]; p.line([(wx + 100, wy + 20), (wx + 100, wy + 314)], INK, 5)
        if 0 <= k < len(F_):
            sx, sy = X + 640, Y - 980; piece(p, soft([(sx - 96, sy - 50), (sx + 96, sy - 50), (sx + 96, sy + 50), (sx - 96, sy + 50)], 10), (36, 74, 150), 7); p.text(sx, sy + 4, F_[k], 72, WHITE, max_w=170)
    ST = 7; sw_, sh_ = DX / ST, DY / ST
    for k in range(-ST, (len(F_) + 1) * ST):          # the steps with their red runner
        x, y = k * sw_, top - k * sh_
        if -200 < x - cx < W + 200: p.rr(x, y, x + sw_ + 2, y + 1300, 0, mix((132, 82, 56), (104, 62, 48), (k % 2) * .5), None); p.rr(x - 10, y, x + sw_ + 2, y + 15, 3, (176, 116, 74), INK, 4); p.rr(x + 8, y + 15, x + sw_, y + sh_, 0, (170, 44, 54), None); p.line([(x, y + 15), (x, y + sh_)], INK, 4); p.line([(x + 6, y + sh_ - 4), (x + sw_, y + sh_ - 4)], (230, 190, 90), 5)
    sd_ = lambda o: [(-DX, top + DY + o), ((len(F_) + 1) * DX, top - (len(F_) + 1) * DY + o)]; (a0, b0), (a1, b1_) = sd_(118); p.poly([(a0, b0), (a1, b1_), (a1, b1_ + 2200), (a0, b0 + 2200)], (186, 168, 140), INK, 7); p.line([(a0, b0 + 26), (a1, b1_ + 26)], (116, 72, 50), 40)          # plaster under the flight, with what stands there
    for k in range(-1, len(F_) + 1):
        X, Y = k * DX + 520, top - k * DY - 520 * DY / DX + 330
        if k % 2 == 0: p.rr(X, Y, X + 190, Y + 900, 4, (104, 70, 56), INK, 7); p.rr(X + 30, Y + 60, X + 160, Y + 124, 4, WHITE, INK, 4); p.text(X + 95, Y + 94, "KELLER", 38, INK, max_w=116); p.ell(X + 164, Y + 260, 9, None, (230, 190, 90), INK, 4)
        else: [(p.rr(X + 92 * (q % 3), Y + 96 * (q // 3), X + 84 + 92 * (q % 3), Y + 86 + 96 * (q // 3), 4, (168, 172, 180), INK, 5), p.rr(X + 14 + 92 * (q % 3), Y + 18 + 96 * (q // 3), X + 70 + 92 * (q % 3), Y + 30 + 96 * (q // 3), 2, (70, 72, 84), None), p.rr(X + 14 + 92 * (q % 3), Y + 48 + 96 * (q // 3), X + 62 + 92 * (q % 3), Y + 64 + 96 * (q // 3), 1, WHITE, INK, 2)) for q in range(9)]
        from . import decor; decor.tag(p, X - 260, Y + 420, 1.3, [(236, 70, 120), (60, 160, 210), (40, 36, 60)][k % 3], k + 3, .8)
    p.c.restore(); h = lambda x: top - (x + cx) * DY / DX + cy * -1 + (0) if False else top - (x + cx) * DY / DX - cy          # height of the stairs at screen x
    am = (255, 232, 200); ri = [((255, 246, 214), 8, -6, .7)]; sd = ((60, 30, 70), -8, 6, .3); a, b = v.get("qui", ["bouncer", "student"]); b1 = 10 * abs(math.sin(t * 6.6)) * go; puff = .6 + .4 * math.sin(t * 7); xa, xb = 810, 190; sn, cs = math.sin(t * 6.6), math.cos(t * 6.6); G = lambda an, af, ln: dict(lean=ln, head=6 * sn, an=an, af=af, ln=(34 + 26 * sn, -30 + 20 * sn) if go else (14, -6), lf=(-10 - 20 * sn, -40 - 10 * sn) if go else (-10, -16), up=3 * abs(cs))
    ya, yb = h(xa + 30) + 20, h(xb) + 20; fig(p, xa, ya, 1.08, cast(a), G((-70, -100), (-64, -96), 12), "side", t, am, .05, ri, sd, face="tired" if go else "shock", talk=puff * .6)
    ang = -math.degrees(math.atan2(DY, DX)) * .86; sx, sy = (xa + xb) / 2 - 10, (ya + yb) / 2 - 292 - b1
    p.c.save(); p.c.translate(sx, sy); p.c.rotate(ang + 2.5 * sn * go); p.c.scale(.94, .94); bear(p, 20, 30, 215, ("cheeky" if int(lt * 1.2) % 2 else "happy") if go else "shock", (150 + 16 * math.sin(t * 7), -30) if go else (196, -16), (.6, -.3), TALK[0], 0, v.get("roba", "hoodie"), None, v.get("prop"), t, rot=-ang * .8, amb=am, ka=.04, rims=ri, shade=sd, sh=0)
    so = v.get("color", (70, 150, 160)); piece(p, soft([(-250, -86), (-196, -86), (-190, -6), (190, -6), (196, -86), (250, -86), (256, 70), (-256, 70)], 24), so, 8); piece(p, soft([(-190, -14), (-4, -14), (-4, 32), (-190, 32)], 14), light(so, .16), 6); piece(p, soft([(4, -14), (190, -14), (190, 32), (4, 32)], 14), light(so, .16), 6); [p.rr(q - 9, 66, q + 9, 104, 3, (120, 78, 54), INK, 5) for q in (-220, 220)]; p.path(soft([(60, 32), (110, 26), (114, 62), (62, 66)], 4), (250, 200, 90), INK, 4); p.line([(66, 40), (108, 36)], INK, 2.6); p.c.restore()
    fig(p, xb, yb, 1.08, cast(b), G((138, 168), (132, 162), 12), "side", t + .4, am, .05, ri, sd, face="scream" if go else "cry", talk=puff)
    for q in range(6): e = (t * 1.7 + q / 6) % 1; X, Y = ((xa, ya - 415), (xb, yb - 415))[q % 2]; go and p.path(spline([(X + 70 * e * (1 if q % 3 else -1), Y - 60 * e + 150 * e * e - 12), (X + 70 * e * (1 if q % 3 else -1) + 8, Y - 60 * e + 150 * e * e + 6), (X + 70 * e * (1 if q % 3 else -1) - 8, Y - 60 * e + 150 * e * e + 6)], True), (150, 214, 250), INK, 3.4, a=1 - e)
    if not go:
        e = ease_back(prog(lt, at + .05, .3))
        with p.at(600, 1350, e * .92, rot=-4): p.rr(-400, -84, 400, 84, 14, (250, 246, 236), INK, 10); p.text(0, 6, v.get("diu", "FALSCHES HAUS"), 130, (226, 44, 64), max_w=740)
SETS.update(finestres=finestres, grafit=grafit, currywurst=currywurst, hof=hof)
EVENTS.update(hof=lambda v, d, f: [(v.get("at", d * .45) + .05 * k, "pop") for k in range(0, 8, 2)] + [(v.get("at", d * .45) + .28, "thud")], finestres=lambda v, d, f: [(v.get("obre", d * .16), "whoosh")] + [(a, "pop") for a in (v.get("ats") or [d * .34 + d * .5 * k / max(1, sum(1 for q in v.get("preus", [1, 1, 1]) if q)) for k in range(sum(1 for q in v.get("preus", [1, 1, 1]) if q))])], grafit=lambda v, d, f: [(v.get("at", d * .68) + .25, "thud")] if v.get("pilla", True) else [], currywurst=lambda v, d, f: [(v.get("at", d * .62) - .15, "whoosh"), (v.get("at", d * .62) + .05, "pop")])
SETS.update(spree=spree, sofa=sofa)
EVENTS.update(spree=lambda v, d, f: [(v.get("at", d * .58), "pop")], sofa=lambda v, d, f: [(v.get("at", d * .72) + .05, "thud")])

# ------------------------------------------------------------------ the counter, seen from the clerk's side
def finestreta(p, lt, dur, v, t, first):
    """Bürgeramt from behind the counter: the newcomer pushes papers through the slot, the clerk ticks or rejects each, then the rubber stamp falls. papers: up to 3 [["PASSPORT", true], ...] · ats: when each is judged · at: stamp · segell: text ("ANGEMELDET", "FEHLT!") · be: green stamp · num on the display · diu: what the clerk says. Check the list of papers at service.berlin.de."""
    D = v.get("papers", [["PASSPORT", True], ["FORM", True], ["LANDLORD'S\nPAPER", False]])[:3]; n = len(D); A = [float(a) for a in (v.get("ats") or [dur * (.2 + .17 * k) for k in range(n)])]; at = v.get("at", min(dur - .8, A[-1] + .7)); ok = v.get("be", all(x[1] for x in D)); gone = lt - at; DY = 1150
    wall = (206, 214, 196); p.rr(0, 0, W, H, 0, grad(0, DY, dark(wall, .12), wall), None); p.rr(0, 560, W, 590, 0, (120, 150, 130), None, a=.8)
    # the hall behind the glass
    p.rr(60, 640, 1020, DY, 0, grad(640, DY, (226, 226, 206), (196, 196, 180)), None); kiez.vista(p, 96, 760, 330, 990, 1.0); p.rr(88, 752, 338, 998, 4, None, (240, 240, 236), 14); p.line([(213, 756), (213, 994)], (240, 240, 236), 10); p.ell(800, 800, 46, None, WHITE, INK, 6); [p.line([(800, 800), (800 + r_ * math.sin(a), 800 - r_ * math.cos(a))], INK, 6) for r_, a in ((32, t * 1.9), (20, t * .3 + 2))]
    for k, nm in enumerate(("opa", "student", "kurier", "gaertnerin")): fig(p, 150 + 240 * k, 1330, .92, cast(nm), dict(lean=4, head=6 + 6 * math.sin(t + k), an=(4, 30), af=(-4, 20), ln=(3, 0), lf=(-4, -3)), "q" if k % 2 else "front", t + k, (206, 210, 214), .2, (), None, face=("snore", "bored", "tired", "flat")[k], blur=2.2)
    # the newcomer
    bad = [k for k in range(n) if lt > A[k] and not D[k][1]]; push = max([_k(lt, a - .62, .2) * (1 - _k(lt, a - .3, .2)) for a in A] + [0]); nf = ("love" if ok else "cry") if gone > .1 else ("worried" if bad else "open" if push > .3 else "smile"); ri = [((255, 250, 226), 8, -7, .8)]; sd = ((70, 60, 100), -9, 6, .26)
    up = gone > .1 and ok; fig(p, 430, 1500 - 20 * push - 26 * abs(math.sin(t * 9)) * up, 1.62, cast("neu"), "hands_up" if up else dict(lean=3, head=4 * math.sin(t * 2), an=(20 + 30 * push, 70 + 20 * push), af=(14 + 30 * push, 64 + 20 * push), ln=(3, 0), lf=(-4, 0)), "front", t, (255, 250, 240), .04, ri, sd, face=nf, look=.7)
    [p.path(poly([(x, 640), (x + 70, 640), (x - 110, DY), (x - 180, DY)]), WHITE, None, a=.16) for x in (420, 540, 980)]
    for x0, x1 in ((40, 74), (1006, 1040)): p.rr(x0, 620, x1, DY, 4, (150, 160, 158), INK, 6)
    p.rr(40, 612, 1040, 650, 5, (150, 160, 158), INK, 6); p.rr(390, 704, 690, 772, 8, (36, 34, 44), INK, 6); p.text(540, 738, v.get("num", "B 734"), 54, (255, 92, 70)); p.glow(540, 738, 150, (255, 80, 60), .22)
    # desk
    p.rr(-10, DY, W + 10, H, 0, grad(DY, H, (206, 158, 110), (120, 84, 64)), INK, 8); p.rr(-10, DY - 4, W + 10, DY + 20, 0, (232, 190, 140), INK, 6); p.rr(300, DY - 30, 620, DY + 8, 8, (30, 28, 38), INK, 6); r = random.Random(5); [p.curve([(W * r.random() - 100, y), (W * r.random(), y + 9), (W * r.random() + 200, y - 3)], None, (150, 108, 76), 4, .5) for y in range(DY + 50, H, 52)]
    X = [150, 400, 650] if n == 3 else [230, 530] if n == 2 else [400]
    for k in range(n):
        a = A[k] - .55; u = ease_out(prog(lt, a, .34))
        if lt < a: continue
        x, y, s = 460 + (X[k] - 460) * u, DY + 160 * u, .25 + .75 * u; rot = (k - 1) * 4 - 14 * (1 - u); jd = ease_back(prog(lt, A[k], .2)); ok_ = D[k][1]; shk = 9 * math.sin(60 * (lt - A[k])) * math.exp(-9 * (lt - A[k])) if lt > A[k] and not ok_ else 0
        with p.at(x + shk, y, s, rot=rot):
            p.rr(-112, -124, 122, 138, 4, (40, 20, 30), None, a=.25, blur=7); p.rr(-116, -132, 116, 130, 4, (252, 250, 240), INK, 6); ln = str(D[k][0]).split("\n"); [p.text(0, -92 + 40 * j, q, 40, INK, max_w=206) for j, q in enumerate(ln)]; y0 = -58 + 40 * (len(ln) - 1); [p.line([(-90, yy), (90 - 40 * (j % 2), yy)], (170, 176, 196), 6) for j, yy in enumerate(range(y0, 110, 24))]
            if jd > 0: p.ell(66, 82, 44 * jd, None, (44, 170, 92) if ok_ else (222, 40, 56), INK, 6); p.line([(44, 82), (60, 100), (90, 62)], WHITE, 12) if ok_ else [p.line([(48, 82 - 18 * g), (84, 82 + 18 * g)], WHITE, 12) for g in (-1, 1)]
    # the clerk, close to us, and the stamp
    lift = _k(lt, at - .5, .3) * (1 - prog(lt, at - .09, .09)); cf = ("grin" if ok else "smug") if gone > .1 else ("disgust" if bad and lt < A[bad[-1]] + .6 else "bored"); fig(p, 960, 1950, 2.4, cast("amt"), dict(lean=8, head=6 * math.sin(t * 1.3) - 8 * lift, an=(30 + 70 * lift, 70 + 70 * lift), af=(20, 60), ln=(3, 0), lf=(-4, 0)), "q", t, (250, 238, 220), .05, [((255, 250, 226), -8, -7, .8)], sd, flip=True, face=cf, hold=coses("amt") if gone < 0 else None, talk=.6 if v.get("diu") and gone > .4 else 0)
    if gone > 0:
        z = 1 + 1.6 * math.exp(-16 * gone); col = (30, 150, 84) if ok else (214, 32, 50); tx = v.get("segell", "ANGEMELDET" if ok else "FEHLT!"); w = min(640, 46 * len(tx) + 110)
        with p.at(400, 1296, z, rot=-9 + 3 * math.exp(-8 * gone) * math.sin(50 * gone)): p.rr(-w / 2, -82, w / 2, 82, 16, (255, 252, 244), col, 15, a=.95); p.rr(-w / 2 + 20, -62, w / 2 - 20, 62, 8, None, col, 5); p.text(0, 2, tx, 104, col, max_w=w - 70)
    v.get("diu") and gone > .35 and bafarada(p, 700, 790, v["diu"], (900, 1090), ease_back(prog(lt, at + .35, .25)), size=52)
SETS.update(finestreta=finestreta)
EVENTS.update(finestreta=lambda v, d, f: [(float(a), "pop") for a in (v.get("ats") or [d * (.2 + .17 * k) for k in range(3)])] + [(v.get("at", d * .72), "thud")])

# ------------------------------------------------------------------ the replacement bus
def _esclafat(p, x, y, s, name, t, face, yaw=0, flip=False):
    """A face squashed against the window: wider head, flat cheek and nose, breath on the glass."""
    from .viatoons import cap
    k = cast(name)["skin"]; p.ell(x, y + 18 * s, 92 * s, 74 * s, WHITE, None, a=.22, blur=9)
    with p.at(x, y, 1.0): p.c.scale(1.16, .90); cap(p, 0, 0, s, name, t, face, yaw=yaw)
    sd = -1 if flip else 1; c = spline([(x + sd * 12 * s, y + 4 * s), (x + sd * 50 * s, y - 4 * s), (x + sd * 62 * s, y + 24 * s), (x + sd * 40 * s, y + 46 * s), (x + sd * 14 * s, y + 34 * s)], True); p.path(c, mix(light(k, .3), (255, 170, 160), .25), dark(k, .45), 4); p.line([(x + sd * 24 * s, y + 12 * s), (x + sd * 42 * s, y + 8 * s)], WHITE, 5, .7)
    for j in range(5): a = .5 * j - 1.0; p.ell(x - sd * (62 + 9 * math.cos(a * 2)) * s, y + (52 + 15 * j) * s, 9 * s, 7 * s, k, dark(k, .5), 3) if j < 4 else None
def sev(p, lt, dur, v, t, first):
    """Ersatzverkehr: the yellow replacement bus is so full that faces stick to the windows; at `at` Bärli squeezes in, the bus swells and somebody pops out of the roof hatch. linia: closed line ("U6") · rotul: front display · diu: bubble of the one on the roof · nit · lloc."""
    at = v.get("at", dur * .5); gone = lt - at; day = 0.0 if v.get("nit") else 1.0; q0 = NIT if not day else DAY; _fons(p, day, 1236, (), t, 1); sw = (1 - math.exp(-9 * gone) * math.cos(20 * gone)) if gone > 0 else 0; swb = .35 + .65 * sw; am = q0["amb"]; yb = (246, 190, 30); body = mix(mix(yb, (90, 70, 150), .5), yb, day); jig = 3 * math.sin(t * 15); drive = 0 if gone < 1.2 else 260 * (gone - 1.2) ** 2
    p.ell(470 - drive, 1400, 620, 26, (20, 10, 30), None, a=.4, blur=9)
    # Bärli runs up, then only his legs stick out of the door
    p.c.save(); p.c.translate(-drive + jig * (1 if gone > 0 else .4), 1410 * .13); p.c.scale(.87, .87); b = 46 * swb; T_, B_ = 690 - b * .5, 1350
    hy = T_ + 10 - 168 * ease_back(prog(lt, at + .12, .3))
    if gone > .1:
        with p.at(300, hy, 1.0, rot=5 * math.sin(t * 5)): p.c.save(); p.c.clipRect(skia.Rect.MakeLTRB(-200, -400, 200, T_ + 14 - hy)); fig(p, 0, 330, 1.08, cast("oma"), "hands_up", "front", t, am, .05, [((255, 246, 214), 8, -6, .7)], None, face="scream"); p.c.restore()
        p.path(soft([(214, T_ + 6), (230, T_ - 120 + 30 * math.sin(t * 9)), (250, T_ - 120 + 30 * math.sin(t * 9)), (236, T_ + 8)], 4), (230, 230, 226), INK, 5) ; p.rr(196, T_ - 12, 404, T_ + 14, 6, (60, 58, 70), INK, 6)
    D = spline([(-120, T_ + 24), (100, T_ - b * .2), (480, T_ - b * .5), (860, T_), (986, T_ + 46), (1004 + b * .3, 1020), (992, B_ - 12), (940, B_), (480, B_ + b * .3), (-120, B_)], True); p.path(D, grad(T_, B_, light(body, .16), dark(body, .14)), INK, 10)
    with inside(p, D):
        p.rr(-140, B_ - 74, 1100, B_ + 40, 0, (70, 70, 84), INK, 5); p.curve([(-120, T_ + 40), (480, T_ + 14 - b * .5), (900, T_ + 30)], None, light(body, .6), 12, .8)
    N = v.get("qui", ["boss", "raver", "hipster", "student", "kurier", "backer", "tourist", "amt", "punk", "neu"]); FA = ["worried", "bored", "disgust", "scream", "tired", "o", "cry", "flat", "shock", "angry"]
    for w in range(3):          # windows
        x0 = -60 + 262 * w; G = spline([(x0, 800 - b * .3), (x0 + 120, 792 - b * .5), (x0 + 236, 800 - b * .3), (x0 + 242 + b * .1, 940), (x0 + 236, 1086 + b * .2), (x0 + 118, 1094 + b * .3), (x0, 1086 + b * .2), (x0 - b * .1, 940)], True); p.path(G, (62, 60, 78), INK, 9)
        with inside(p, G):
            p.rr(x0 - 40, 760, x0 + 300, 1140, 0, grad(780, 1100, (255, 238, 190), (226, 190, 130)), None); [p.ell(x0 + 30 + 62 * j, 846 + 8 * math.sin(t * 3 + j), 36, 42, dark(cast(N[(w * 3 + j + 4) % len(N)])["hair"], .1), INK, 5) for j in range(4)]
            for j in range(2): _esclafat(p, x0 + 66 + 112 * j, 924 + 84 * (j ^ (w % 2)) + 4 * math.sin(t * 4 + j + w), 1.0 + .07 * swb, N[(w * 2 + j) % len(N)], t + w + j, FA[(w * 2 + j) % len(FA)] if gone < 0 or j else "shock", yaw=14 - 28 * j, flip=bool((w + j) % 2))
            [p.poly([(x0 + d, 780), (x0 + d + 34, 780), (x0 + d - 90, 1110), (x0 + d - 124, 1110)], WHITE, None, a=.24) for d in (130, 260)]
        p.path(G, None, INK, 9)
    # door with Bärli stuck in it
    p.rr(742, 790, 920, B_ - 20, 12, (44, 42, 56), INK, 9); p.rr(756, 804, 906, B_ - 30, 8, grad(800, B_, (255, 236, 186), (200, 160, 110)), None); p.c.save(); p.c.clipRect(skia.Rect.MakeLTRB(756, 804, 906, B_ - 24)); [fig(p, 790 + 76 * k, 1420, 1.2, cast(N[(6 + k) % len(N)]), "stand", "front", t + k, am, .05, (), None, face=("angry", "worried")[k], flip=bool(k)) for k in range(2)]; p.c.restore()
    if gone > 0:
        fl = 20 * math.sin(t * 16); bear(p, 832, 1372 - 6 * abs(math.sin(t * 16)), 178, v.get("cara", "ouch"), (120 + fl, 120 - fl), (0, -.2), TALK[0], 0, v.get("roba", "office"), None, None, t, rot=6 * math.sin(t * 9), amb=am, ka=.05, sh=0); [p.path(soft([(x - 15, 800), (x + 15, 800), (x + 15, B_ - 22), (x - 15, B_ - 22)], 5), body, INK, 7) for x in (770 - 26 * (1 - sw), 896 + 26 * (1 - sw))]
    [(p.ell(x, B_ + 10, 70, None, (34, 32, 42), INK, 8), p.ell(x, B_ + 10, 34, None, (170, 172, 184), INK, 6), [p.ell(x + 20 * math.cos(a + drive / 60), B_ + 10 + 20 * math.sin(a + drive / 60), 5, None, INK, None) for a in (0, 1.57, 3.14, 4.71)]) for x in (90, 640)]
    p.rr(20, T_ + 50, 700, T_ + 112, 9, (22, 22, 28), INK, 6); p.text(360, T_ + 82, v.get("rotul", "ERSATZVERKEHR"), 56, (255, 206, 60), max_w=650); p.ell(954, 1230, 22, 30, (255, 250, 220), INK, 5); p.glow(970, 1230, 150, (255, 246, 200), .5); p.c.restore()
    # the stop with the closed line
    ln = v.get("linia", "U6"); z = ease_back(prog(lt, .25, .3))
    with p.at(936, 790, max(.01, z) * .9, rot=4 * math.sin(t * 2)): p.rr(-112, -76, 112, 76, 14, (70, 110, 190), INK, 8); p.text(0, 3, ln, 110, WHITE, max_w=190); p.line([(-130, 74), (130, -74)], INK, 30); p.line([(-130, 74), (130, -74)], (226, 40, 54), 18)
    if gone < 0: u = prog(lt, .1, max(.3, at - .1)); X = 1290 - 440 * u; bear(p, X, 1452 - 34 * abs(math.sin(t * 11)), 200, "worried", (140, 60 + 40 * math.sin(t * 11)), (-.9, 0), TALK[0], 0, v.get("roba", "office"), None, None, t, rot=-10, amb=am, ka=.05, sh=.5)

    v.get("diu", 1) and gone > .5 and drive < 300 and bafarada(p, 600, 750, v.get("diu", "ONE MORE\nFITS, THEY SAID!"), (330, 715), ease_back(prog(lt, at + .5, .25)), size=42)

# ------------------------------------------------------------------ the shared fridge, seen from inside
FRIDGE = ("llet", "formatge", "birra", "mostassa", "pizza", "ous", "iogurt", "pa")
def _menjar(p, k, t):
    """Food on a shelf; origin = middle of its foot."""
    if k == "llet": p.path(poly([(-44, 0), (44, 0), (44, -150), (26, -186), (-26, -186), (-44, -150)]), (246, 248, 252), INK, 6); p.rr(-44, -110, 44, -46, 0, (70, 140, 220), None); p.rr(-30, -206, 30, -184, 4, (246, 248, 252), INK, 5); p.text(0, -78, "MILCH", 30, WHITE)
    elif k == "formatge": p.path(poly([(-80, 0), (80, 0), (80, -60), (-80, -96)]), (255, 206, 80), INK, 6); [p.ell(x, y, r, r * .8, (226, 160, 50), None) for x, y, r in ((-40, -40, 15), (10, -28, 11), (48, -42, 13), (-4, -58, 9))]
    elif k == "birra": [(p.rr(x - 21, -120, x + 21, 0, 8, (120, 74, 40), INK, 5), p.rr(x - 9, -176, x + 9, -114, 4, (120, 74, 40), INK, 5), p.rr(x - 11, -186, x + 11, -170, 3, (230, 190, 80), INK, 4), p.rr(x - 21, -84, x + 21, -34, 0, (240, 232, 210), INK, 3)) for x in (-30, 30)]
    elif k == "mostassa": p.rr(-36, -110, 36, 0, 10, (240, 190, 50), INK, 6); p.rr(-38, -132, 38, -106, 5, (214, 60, 60), INK, 5); p.rr(-36, -82, 36, -30, 0, WHITE, None); p.text(0, -56, "SENF", 30, (200, 60, 50))
    elif k == "pizza": p.rr(-110, -40, 110, 0, 5, (226, 186, 130), INK, 6); p.rr(-110, -62, 110, -38, 5, (240, 204, 150), INK, 6); p.path(spline([(60, -40), (84, -12), (70, 14), (96, 30)], False), None, (250, 214, 110), 10)
    elif k == "ous": p.rr(-90, -40, 90, 0, 8, (176, 176, 190), INK, 6); [p.ell(-62 + 42 * i, -46, 20, 26, (250, 232, 208) if i % 2 else (232, 190, 150), INK, 5) for i in range(4)]; p.rr(-90, -34, 90, 0, 8, (176, 176, 190), INK, 5)
    elif k == "iogurt": p.path(poly([(-42, -84), (42, -84), (32, 0), (-32, 0)]), WHITE, INK, 6); p.rr(-48, -96, 48, -80, 4, (240, 110, 150), INK, 5); p.ell(0, -42, 20, 18, (230, 60, 90), None)
    else: p.path(spline([(-100, 0), (-104, -50), (-60, -84), (40, -84), (100, -56), (100, 0)], True), (206, 138, 76), INK, 6); [p.line([(-50 + 44 * i, -70), (-34 + 44 * i, -44)], (140, 86, 46), 7) for i in range(4)]
def nevera(p, lt, dur, v, t, first):
    """The fridge of a shared flat seen from inside: the door opens, the light goes on and the flatmates look in; every product has a name note or a price. coses: up to 4 [[food, "LABEL", ok]] (food: llet formatge birra mostassa pizza ous iogurt pa; ok true green, false red, None = yellow sticky note) · ats · obre: second the door opens · at: Bärli's paw takes the last product · diu: what a flatmate shouts."""
    C = v.get("coses", [["llet", "LENA!", None], ["formatge", "NOT YOURS", None], ["pizza", "2024?", None], ["birra", "FREE", True]])[:4]; n = len(C); ob = v.get("obre", .25); u = .45 + .55 * ease_out(prog(lt, ob, .35)); A = v.get("ats") or [ob + .35 + (dur * .5 - ob) * k / n for k in range(n)]; at = v.get("at", dur * .74); gone = lt - at
    wall = (150, 190, 176); p.rr(0, 0, W, H, 0, grad(0, H, dark(wall, .1), light(wall, .2)), None); kiez.vista(p, 640, 430, 1000, 800, v.get("dia", 0)); p.rr(636, 426, 1004, 804, 4, None, (244, 240, 230), 18); p.line([(820, 430), (820, 800)], (244, 240, 230), 12); p.rr(60, 470, 420, 490, 3, (150, 100, 70), INK, 5); [p.ell(110 + 80 * k, 440, 32, 30, [(240, 120, 90), (250, 210, 90), (110, 180, 200), (240, 240, 232)][k], INK, 5) for k in range(4)]
    with p.at(300, 690, 1, rot=-3): p.rr(-120, -130, 120, 130, 4, (250, 246, 232), INK, 5); p.text(0, -94, "PUTZPLAN", 40, (214, 60, 60)); [(p.line([(-96, -46 + 42 * j), (-10, -46 + 42 * j)], (150, 150, 166), 6), p.text(56, -46 + 42 * j, "?", 40, INK)) for j in range(4)]
    ri = [((230, 244, 255), 0, -9, .9)]; am = (232, 240, 255); sh_ = lt > at + .2
    fig(p, 215, 1560, 1.7, cast("wg"), dict(lean=3, head=5 * math.sin(t * 2), an=(20, 120) if sh_ else (8, 20), af=(-10, 20), ln=(3, 0), lf=(-4, 0)), "q", t, am, .06, ri, None, face="scream" if sh_ else ("suspicious" if u > .8 else "flat"), talk=.7 if sh_ else 0); fig(p, 900, 1520, 1.55, cast("hipster"), dict(lean=2, head=4 * math.sin(t * 1.5 + 1), an=(10, 30), af=(-10, 20), ln=(3, 0), lf=(-4, 0)), "q", t + 1, am, .06, ri, None, flip=True, face="shock" if sh_ else "smug")
    bear(p, 560, 1500, 400, v.get("cara", ("munch" if lt > at + .6 else "smug") if sh_ else "drooling"), (30, 30), (0, .5), TALK[0], 0, v.get("roba", "pyjamas"), None, None, t, rot=2 * math.sin(t * 2), amb=am, ka=.04, rims=[((230, 244, 255), 0, -9, .9)], sh=0)
    # the fridge around us
    FR = (232, 242, 250); k_ = .35 + .65 * u; cf = lambda c: mix(dark(c, .62), c, k_); L_, R_, T_, B_ = 74, 1006, 250, 1700
    sh_d = skia.Path(); sh_d.addRect(skia.Rect.MakeLTRB(0, 0, W, H)); hole = soft([(L_, T_), (R_, T_), (R_, B_), (L_, B_)], 40); p.path(op_diff(sh_d, hole), cf(FR), None); p.path(hole, None, INK, 9); [p.line([(x, 0), (x2, T_)], cf((180, 200, 216)), 5) for x, x2 in ((0, L_), (W, R_))]; p.glow(540, 120, 640, (236, 248, 255), .7 * u); p.rr(440, 60, 640, 104, 14, mix((120, 130, 140), (255, 255, 240), u), INK, 6)
    X = [190, 420, 655, 885][:n] if n == 4 else [230, 540, 850][:n]; YS = [1216, 1216, 1216, 1216]
    for y in (1216,): p.rr(20, y, 1060, y + 26, 5, cf((190, 226, 240)), INK, 7); p.rr(20, y + 4, 1060, y + 10, 0, WHITE, None, a=.8 * k_); p.rr(10, y + 26, 1070, y + 70, 0, (40, 60, 90), None, a=.18, blur=8)
    for k in range(n):
        take = k == n - 1; d = ease_out(prog(lt, at + .15, .5)) if take else 0
        with p.at(X[k] + (610 - X[k]) * d, YS[k] + 20 * d - 120 * math.sin(3.14 * d), 1.0 - .2 * d, rot=4 * math.sin(t * 9 + k) * (_bump(lt, float(A[k]), .25))): _menjar(p, C[k][0], t)
        e = ease_back(prog(lt, float(A[k]), .22))
        if e > 0 and not (take and d > .9):
            c = (255, 232, 110) if C[k][2] is None else ((60, 186, 106) if C[k][2] else (226, 46, 60)); tx = str(C[k][1]); w = max(150, 27 * len(tx) + 40); w = min(w, 216)
            with p.at(X[k] + 4, YS[k] + 74, e, rot=(-5, 4, -3, 5)[k]): p.rr(-w / 2 + 6, -42, w / 2 + 6, 56, 3, (30, 40, 60), None, a=.3, blur=5); p.rr(-w / 2, -50, w / 2, 48, 4, c, INK, 6); p.text(0, 0, tx, 58, INK if C[k][2] is None else WHITE, max_w=w - 24)
    if gone > -.35:          # the paw that takes it
        d = ease_out(prog(lt, at - .35, .35)); b2 = ease_out(prog(lt, at + .15, .5)); px, py = X[-1] + (640 - X[-1]) * b2, 1160 + 30 * b2 - 120 * math.sin(3.14 * b2); sx, sy = 690, 1420; q = (sx + (px - sx) * d, sy + (py - sy) * d); p.limb([(640, 1500), ((640 + q[0]) / 2 + 60, 1500 + (q[1] - 1500) * .4), q], (120, 78, 50), 70, INK); p.ell(*q, 52, 48, (120, 78, 50), INK, 7); [p.ell(q[0] + a, q[1] + b, r, None, (226, 160, 140), None) for a, b, r in ((0, 8, 17), (-24, -16, 9), (0, -25, 9), (24, -16, 9))]
    1 - u > .01 and p.rr(0, 0, W, H, 0, (8, 12, 30), None, a=.86 * (1 - u))
    if u < 1: xx = W * u * 1.02; p.rr(xx, 0, W + 40, H, 0, (14, 18, 36), None); p.rr(xx - 8, 0, xx + 12, H, 0, (255, 250, 226), None, a=.9 if u > .01 else .3)
    sh_ and bafarada(p, 330, 860, v.get("diu", "THAT'S\nMINE!"), (270, 1000), ease_back(prog(lt, at + .3, .22)), size=58)
def op_diff(a, b): return skia.Op(a, b, skia.PathOp.kDifference_PathOp) or a
SETS.update(sev=sev, nevera=nevera)
EVENTS.update(sev=lambda v, d, f: [(v.get("at", d * .5), "thud"), (v.get("at", d * .5) + .15, "boing")], nevera=lambda v, d, f: [(v.get("obre", .25), "whoosh"), (v.get("at", d * .74), "pop")])

# ------------------------------------------------------------------ the three cups, a quiz that moves
def gots3(p, lt, dur, v, t, first):
    """Quiz as the street game with three cups, on a cardboard box in front of the painted Wall: Bärli shuffles fast, then every cup shows an option, at `at` the right one goes up. opcions: 3 texts (["€5", "€12", "€25"]) · bona: 0..2 · prem: text under the right cup (default the option) · fi: second when the shuffling ends · at · nit. Put the spoken question over it; the next scene states the answer."""
    O = [str(x) for x in v.get("opcions", ["€5", "€12", "€25"])][:3]; g = int(v.get("bona", 1)); at = v.get("at", dur * .78); fi = v.get("fi", min(at - .6, dur * .46)); gone = lt - at; day = 0.0 if v.get("nit") else 1.0; q0 = NIT if not day else DAY; am = q0["amb"]; YT = 1236
    p.rr(0, 0, W, H, 0, grad(0, 1100, (126, 190, 232), (250, 232, 206)), None) if day else sky(p, 0); kiez.tv_far(p, 900, 720, .62, not day); p.image(kiez.voravia(day), 0, 1180); [kiez.mur(p, -60 + 590 * k, 1196, 1.28, t, w=460, k=int(v.get("k", 1)) + k) for k in range(2)]; ri = [((255, 246, 214), 8, -7, .8)]; sd = ((60, 40, 100), -9, 6, .28); ex = lt > at - .5
    for x, nm, sg, f0 in ((130, "tourist", 1, "open"), (958, "oma", -1, "suspicious")): fig(p, x, 1500, 1.5 if nm == "tourist" else 1.62, cast(nm), dict(lean=9, head=6 * math.sin(t * 3) * (not ex) + 6, an=(14, 60), af=(-8, 30), ln=(3, 0), lf=(-4, 0)), "q", t, am, q0["ka"], ri, sd, flip=sg < 0, face=("shock" if nm == "tourist" else "smug") if gone > .05 else ("worried" if ex else f0))
    # shuffle: a chain of swaps
    n = max(3, int(fi / .26)); T0 = .15; S_ = [(0, 1), (1, 2), (0, 2)]; r = random.Random(int(v.get("k", 1)) * 7 + 3); SW = []
    for i in range(n): c = r.choice([z for z in S_ if not SW or z != SW[-1]]); SW.append(c)
    X0 = [270, 540, 810]; slot = [0, 1, 2]; k_ = (lt - T0) / ((fi - T0) / n); done = int(clamp(k_, 0, n)); pos = [0, 1, 2]
    for a, b in SW[:done]: ia, ib = pos.index(a), pos.index(b); pos[ia], pos[ib] = b, a
    P = [[X0[pos[i]], YT, 1.0] for i in range(3)]; act = None
    if 0 <= k_ < n:
        a, b = SW[done]; u = smooth(k_ - done); ia, ib = pos.index(a), pos.index(b); xa, xb = X0[a], X0[b]; P[ia] = [xa + (xb - xa) * u, YT + 46 * math.sin(math.pi * u), 1.07]; P[ib] = [xb + (xa - xb) * u, YT - 40 * math.sin(math.pi * u), .93]; act = (ia, ib)
    # Bärli behind the box
    hands = [P[i][:2] for i in act] if act else ([[X0[g], YT - 200 * ease_back(prog(lt, at, .25))], [X0[(g + 1) % 3], YT + 10]] if gone > -.25 else [[400, YT + 30], [680, YT + 30]]); hands.sort(); bear(p, 540, 1352, 316, v.get("cara", "smug" if gone < .1 else "yay") if not act else "scheming", (18, 18), (clamp((hands[1][0] - 540) / 300, -1, 1), .7), TALK[0], 0, v.get("roba", "detective"), None, None, t, rot=3 * math.sin(t * 9) * bool(act), amb=am, ka=.05, rims=ri, sh=0)
    # the box
    p.path(poly([(120, YT + 20), (960, YT + 20), (1010, YT + 92), (70, YT + 92)]), (222, 176, 120), INK, 8); p.rr(84, YT + 92, 996, 1700, 0, grad(YT + 90, 1700, (206, 156, 100), (140, 96, 70)), INK, 8); p.rr(470, YT + 92, 610, 1700, 0, (232, 200, 150), None, a=.55); p.text(262, 1620, "ZU VERSCHENKEN", 40, (120, 78, 52), a=.8, max_w=320); [p.line([(x, YT + 30), (540 + (x - 540) * 1.1, YT + 84)], (190, 140, 90), 5, .6) for x in (330, 750)]
    for x, y in hands: p.path(spline([(540 + (70 if x > 540 else -70), 1180), ((x + 540) / 2 + (60 if x > 540 else -60), max(1120, y - 90)), (x, y - 128)], False), None, INK, 54); p.path(spline([(540 + (70 if x > 540 else -70), 1180), ((x + 540) / 2 + (60 if x > 540 else -60), max(1120, y - 90)), (x, y - 128)], False), None, (176, 146, 104), 42)
    C = [(236, 70, 90), (60, 150, 220), (250, 180, 50)]; lab = lt > fi + .05
    for i in sorted(range(3), key=lambda i: P[i][1]):
        x, y, s = P[i]; sl = min(range(3), key=lambda z: abs(X0[z] - x)); right = lab and sl == g; up = ease_back(prog(lt, at, .25)) if right and gone > 0 else 0; fade = .0 if not (gone > 0 and lab and not right) else .45 * prog(gone, 0, .3); p.ell(x, y + 52, 92 * s, 15, (60, 30, 20), None, a=.4, blur=6)
        if up > 0: p.glow(x, y - 10, 230, (255, 226, 110), .8 * min(1, up)); tx = str(v.get("prem", O[g])); [p.line([(x + 96 * math.cos(a), y + 10 + 60 * math.sin(a)), (x + 138 * math.cos(a), y + 10 + 92 * math.sin(a))], YEL, 8, .9) for a in (t * 2 + .785 * j for j in range(8))]; p.text(x, y + 14, tx, 88, (34, 150, 84), out=WHITE, ow=14, max_w=230)
        with p.at(x, y - 226 * up + 50, s, rot=-16 * up + (0 if not act or i not in act else 5 * math.sin(t * 30))):
            c = C[i]; c = mix(c, (150, 140, 150), fade); B = poly([(-88, 0), (88, 0), (58, -176), (-58, -176)]); p.path(B, grad_x(-88, 88, light(c, .3), c, dark(c, .3)), INK, 8); p.rr(-96, -18, 96, 6, 7, light(c, .2), INK, 6); p.ell(0, -176, 58, 11, dark(c, .2), INK, 6)
            if lab: e = ease_back(prog(lt, fi + .08 + .12 * sl, .22)); e > 0 and (p.rr(-70 * e, -124 * e - 6, 70 * e, -34, 10, WHITE, INK, 5), p.text(0, -80, O[sl], 62 * e, INK, max_w=120))
    for x, y in hands: (p.ell(x, y - 130, 50, 40, (120, 78, 50), INK, 7), [p.line([(x + a, y - 112), (x + a, y - 98)], INK, 5) for a in (-16, 0, 16)])
    if act: [p.curve([(P[i][0] - 130, P[i][1] - 20 - 30 * j), (P[i][0] - 100, P[i][1] - 26 - 30 * j), (P[i][0] - 84, P[i][1] - 20 - 30 * j)], None, WHITE, 6, .7) for i in act for j in (0, 2, 4)]
def grad_x(x0, x1, *c): return skia.GradientShader.MakeLinear([skia.Point(x0, 0), skia.Point(x1, 0)], [skia.Color(*map(int, z)) for z in c])
SETS.update(gots3=gots3)
EVENTS.update(gots3=lambda v, d, f: [(.15 + .26 * k, "tick") for k in range(int(v.get("fi", d * .46) / .26))] + [(v.get("at", d * .78), "pop"), (v.get("at", d * .78) + .05, "cash")])

# ------------------------------------------------------------------ red light at 3 am
def semafor(p, lt, dur, v, t, first):
    """Empty street at 3 am, no car for miles, and everybody still waits at the red light; Bärli lifts one foot and the whole pavement turns to look at him. At `at` it turns green (or `cau`: he crosses on red and gets the price tag `multa`, checked). h: clock · diu: what grandma says · pensa: Bärli's thought · qui: who waits. The lamp is a plain standing and walking man, not the East German one."""
    at = v.get("at", dur * .7); cau = v.get("cau", bool(v.get("multa"))); gone = lt - at; q0 = NIT; am = q0["amb"]; sky(p, 0); temp = lt > dur * .22 and gone < 0; gr = gone > 0 and not cau; lc = (70, 230, 130) if gr else (255, 60, 60); barris.lloc(p, barris.tria(4), 0.0, 1120, t, 3)
    # far pavement, road with the crossing in perspective, our pavement
    p.rr(-10, 1112, W + 10, 1140, 0, (120, 112, 140), INK, 5); p.rr(-10, 1138, W + 10, 1310, 0, grad(1138, 1310, (48, 42, 74), (66, 58, 92)), INK, 5); [p.path(poly([(a, 1306), (a + 62, 1306), (a + 52 + (540 - a) * .05, 1144), (a + 8 + (540 - a) * .05, 1144)]), (214, 208, 226), None, a=.8) for a in range(-40, 1100, 118)]; p.image(kiez.voravia(0.0), 0, 1306)
    tw = (lt * .34) % 1; p.ell(-120 + 1320 * tw, 1226 - 24 * abs(math.sin(t * 5)), 30, 26, (150, 110, 70), INK, 4) ; [p.curve([(-120 + 1320 * tw + 24 * math.cos(a + t * 6), 1226 - 24 * abs(math.sin(t * 5)) + 20 * math.sin(a + t * 6)), (-120 + 1320 * tw, 1226 - 24 * abs(math.sin(t * 5))), (-120 + 1320 * tw - 20, 1210 - 24 * abs(math.sin(t * 5)))], None, (90, 60, 40), 3) for a in (0, 2, 4)]          # tumbleweed
    p.rr(120, 742, 330, 822, 9, (22, 20, 32), INK, 6); p.text(225, 784, v.get("h", "03:12"), 64, (255, 190, 70)); p.glow(225, 784, 130, (255, 180, 60), .3); p.rr(216, 822, 234, 1120, 0, (84, 80, 104), INK, 5)
    # the lamp
    X = 856; p.rr(X - 13, 800, X + 13, 1400, 0, (92, 88, 112), INK, 6); p.rr(X - 84, 712, X + 84, 1024, 22, (38, 36, 52), INK, 8)
    for k, (yy, on, c) in enumerate(((790, not gr, (255, 64, 64)), (944, gr, (70, 230, 130)))):
        p.ell(X, yy, 64, None, (22, 20, 30), INK, 5); q = c if on else mix(c, (30, 28, 40), .82); m_ = lambda *z, w=13: p.line(list(z), q, w); p.ell(X, yy - 36, 12, None, q, None); m_((X, yy - 20), (X, yy + 12), w=20)
        if k == 0: m_((X - 30, yy - 10), (X + 30, yy - 10), w=10); m_((X - 7, yy + 10), (X - 7, yy + 48), w=11); m_((X + 7, yy + 10), (X + 7, yy + 48), w=11)
        else: z = math.sin(t * 9) * on; m_((X, yy + 8), (X - 20 * z - 6, yy + 46), w=11); m_((X, yy + 8), (X + 20 * z + 8, yy + 46), w=11); m_((X, yy - 12), (X + 24, yy + 6), w=9); m_((X, yy - 12), (X - 22, yy + 8), w=9)
        on and p.glow(X, yy, 360, c, .55)
    Q = v.get("qui", ["oma", "raver", "boss", "punk"]); XS = [150, 330, 700, 1046]; ri = [(lc, 9, -7, .9)]; sd = ((26, 18, 60), -9, 6, .34)
    for i, n in enumerate(Q[:4]):
        x = XS[i]; go = gone > .25 and not cau; xx = x + (900 * max(0, gone - .25 - .08 * i) ** 1.4 if go else 0); look_ = temp or (cau and gone > 0); flip = (x > 520) if look_ else False; K = cast(n)
        fig(p, xx, 1440 + 14 * (i % 2), 1.42, K, "walk" if go else dict(lean=2, head=2 * math.sin(t + i) - (6 if look_ else 0), an=(4, 14), af=(-4, 14), ln=(3, 0), lf=(-4, 0)), "side" if go else "q", t * 1.4 + i, am, .22, ri, sd, flip=flip, face=(("disgust", "shock", "angry", "suspicious")[i % 4] if look_ else ("flat", "tired", "flat", "bored")[i % 4]) if not go else "smile", hold=coses(n) if n != "oma" else None)
    bx = 515 + (300 * smooth(prog(gone, 0, .8)) if gone > 0 and not cau else 0); by = 1446; 
    if cau and gone > -.3: u = smooth(prog(lt, at - .3, .7)); by = 1446 - 190 * u; bx = 515 + 20 * u
    sc = 214 * (1 - .18 * (1446 - by) / 190); bear(p, bx, by - (20 * abs(math.sin(t * 7)) if gone > 0 else 0), sc, v.get("cara", ("yay" if not cau else ("ouch" if v.get("multa") else "scheming")) if gone > .15 else ("nervous" if temp else "bored")), (20, 20) if gone < 0 else (140, 140), (.3, -.5) if not temp else (-.9, 0), TALK[0], 0, v.get("roba", "party"), None, None, t, rot=(7 * smooth(prog(lt, dur * .2, .3)) if temp else 0), amb=am, ka=.2, rims=[(lc, 9, -7, .9)], shade=((26, 18, 60), -8, 6, .3), sh=.5)
    temp and v.get("diu", 1) and bafarada(p, 300, 960, v.get("diu", "DENK AN\nDIE KINDER!"), (190, 1120), ease_back(prog(lt, dur * .27, .25)), size=50)
    if cau and v.get("multa") and gone > .5: e = ease_back(prog(lt, at + .5, .25)); board(p, 540, 880, v["multa"], 1.8, (226, 40, 54), WHITE, e, -5)
SETS.update(semafor=semafor)
EVENTS.update(semafor=lambda v, d, f: [(d * .22, "boing"), (v.get("at", d * .7), "pop")] + ([(v.get("at", d * .7) + .5, "thud")] if v.get("multa") else []))

# ------------------------------------------------------------------ dinner on the pavement
def _plat(p, k, t):
    """One dish on a plate or in a bowl; origin = middle of the plate, 220 px wide."""
    def plate(c=WHITE): p.ell(6, 12, 112, 34, (40, 16, 20), None, a=.35, blur=7); p.ell(0, 0, 110, 34, c, INK, 6); p.ell(0, -3, 82, 23, dark(c, .07), None)
    def bowl(c, inn): p.ell(6, 18, 92, 26, (40, 16, 20), None, a=.35, blur=7); p.path(spline([(-98, -46), (-84, 2), (-40, 24), (40, 24), (84, 2), (98, -46)], True), c, INK, 6); p.ell(0, -46, 98, 27, light(c, .25), INK, 6); p.ell(0, -44, 82, 20, inn, None)
    if k == "sopa": bowl((66, 110, 170), (226, 130, 60)); [p.curve([(-60 + 24 * i, -44), (-46 + 24 * i, -56), (-34 + 24 * i, -40)], None, (255, 226, 150), 7) for i in range(5)]; p.ell(34, -52, 24, 13, WHITE, INK, 3.5); p.ell(34, -52, 11, 7, (255, 180, 50), None); [p.ell(-46 + 20 * i, -48 + 5 * (i % 2), 7, 4, (80, 160, 80), None) for i in range(4)]
    elif k == "dumplings": plate((236, 228, 210)); [(p.path(spline([(x - 32, y), (x - 24, y - 34), (x, y - 46), (x + 24, y - 34), (x + 32, y), (x, y + 10)], True), (250, 236, 206), INK, 5), [p.curve([(x + q * .3, y - 42), (x + q, y - 20)], None, (196, 166, 130), 3.5) for q in (-16, 0, 16)]) for x, y in ((-52, -8), (52, -8), (0, 4))]
    elif k == "pa": plate((120, 84, 60)); p.path(spline([(-112, -12), (-60, -48), (0, -54), (60, -48), (112, -12), (60, 16), (0, 20), (-60, 16)], True), (222, 158, 84), INK, 6); p.ell(0, -18, 58, 22, (255, 226, 130), (190, 120, 50), 5); p.ell(4, -20, 20, 10, (255, 170, 40), None)
    elif k == "arros": plate(); p.path(spline([(-74, 0), (-50, -44), (0, -62), (50, -44), (74, 0), (0, 12)], True), (250, 206, 96), INK, 5); r = R(3); [p.line([(x, y), (x + 7, y - 3)], light((250, 206, 96), .5), 4) for x, y in ((r.uniform(-50, 50), r.uniform(-40, -4)) for _ in range(20))]; [p.ell(-34 + 24 * i, -26 + 9 * (i % 2), 9, 6, ((214, 70, 60), (90, 160, 80))[i % 2], INK, 2.5) for i in range(4)]
    elif k == "amanida": bowl((150, 100, 70), (70, 140, 70)); [p.path(spline([(x - 24, -44), (x, -74 - 8 * (i % 2)), (x + 24, -44)], True), ((110, 180, 80), (150, 206, 100))[i % 2], INK, 4) for i, x in enumerate((-54, -18, 20, 56))]; [p.ell(x, -52, 12, 10, (224, 64, 60), INK, 3) for x in (-36, 38)]
    else: bowl((190, 90, 60), (214, 120, 40)); [p.ell(-44 + 30 * i, -48 + 6 * (i % 2), 15, 9, (244, 224, 180), INK, 3) for i in range(4)]; [p.ell(-30 + 30 * i, -42, 5, 3, (70, 150, 70), None) for i in range(3)]
def _pardal(p, x, y, s, t, fly=0.0, bite=None):
    """A Berlin sparrow. fly 0..1 = wings out; bite(p) draws what hangs from its beak."""
    with p.at(x, y, s):
        fl = math.sin(t * 46) * fly; p.path(poly([(-44, -34), (-92, -52), (-88, -26), (-40, -18)]), (112, 76, 54), INK, 5); p.path(spline([(-50, -30), (-20, -66), (26, -62), (44, -30), (20, -4), (-26, -4)], True), (206, 190, 172), INK, 5.5)
        p.ell(34, -72, 30, 27, (128, 84, 58), INK, 5.5); p.path(spline([(18, -60), (36, -52), (52, -60), (44, -38), (26, -38)], True), (60, 46, 50), None); p.ell(30, -66, 11, 9, (232, 222, 208), None); p.ell(42, -78, 6, None, INK, None); p.ell(44, -80, 2, None, WHITE, None); p.path(poly([(60, -78), (82, -68), (60, -62)]), (90, 80, 84), INK, 4)
        if fly > .05: [p.path(spline([(-10 + d, -52), (-50 + d, -110 - 50 * fl), (10 + d, -96 - 60 * fl), (24 + d, -52)], True), c, INK, 5) for d, c in ((10, (96, 66, 48)), (-6, (140, 96, 66)))]
        else: p.path(spline([(-36, -36), (-8, -58), (20, -42), (-6, -16)], True), (140, 92, 62), INK, 5); [p.line([(q, -4), (q, 10)], (214, 140, 90), 5) for q in (-8, 10)]
        if bite: p.c.translate(82, -56); bite(p)
def taules(p, lt, dur, v, t, first):
    """Dinner at a beer table on a Berlin pavement: the dishes land one by one with their price, and at `at` a sparrow steals the last bite from under everybody's fork. plats: up to 3 [[food, "€9"]] (food: sopa dumplings pa arros amanida curry; the last dish should be dumplings) · ats · at (None = no sparrow) · qui: the two friends · diu: what one of them shouts · dia: 0..1 · lloc: quarter."""
    P = v.get("plats", [["sopa", "€9"], ["pa", "€7"], ["dumplings", "€8"]])[:3]; n = len(P); A = v.get("ats") or [.3 + (dur * .5) * k / n for k in range(n)]; at = v.get("at", dur * .7); day = float(v.get("dia", 0)); q0 = DAY if day > .5 else NIT; rob = at is not None and lt > at; u = (lt - at) if at is not None else -9
    _fons(p, day, 1236, (("fanal", 70, 1.1),), t, v.get("k", 0)); wm = (255, 196, 110); ri = [(wm, 8, -8, .8)]; sh = ((60, 30, 90), -9, 7, .26)
    for k in range(13):          # bulbs over the table
        x = 90 * k; y = 690 + 46 * math.sin(math.pi * ((k % 6) / 6)); k and p.line([(x - 90, 690 + 46 * math.sin(math.pi * (((k - 1) % 6) / 6))), (x, y)], INK, 4); p.ell(x, y + 16, 12, 15, (255, 226, 140) if (k + int(t * 2)) % 5 else (255, 190, 90), INK, 3.5); day < .6 and p.glow(x, y + 16, 70, wm, .6)
    X = {1: [540], 2: [330, 750], 3: [200, 540, 880]}[n]; lk = .6 * math.sin(t * 1.4); Q = v.get("qui", ["wg", "gruender"])
    for k, (nm, x) in enumerate(zip(Q, (196, 884))):
        K = cast(nm); s = 1.42 * min(1, 400 / alt(K)); land = max(_bump(lt, float(a), .3) for a in A); fk = lambda z, X_, Y_, b: ([z.line([(X_, Y_ + 24), (X_ + 6, Y_ - 46)], INK, 11), z.line([(X_, Y_ + 24), (X_ + 6, Y_ - 46)], (206, 210, 224), 6)], [z.line([(X_ + q, Y_ - 46), (X_ + q, Y_ - 74)], (206, 210, 224), 5) for q in (-5, 6, 17)], z.line([(X_ - 6, Y_ - 46), (X_ + 18, Y_ - 46)], (206, 210, 224), 6))
        fig(p, x, 968 + alt(K, s) - 10 * land, s, K, dict(lean=8 if not rob else -6, head=4 * math.sin(t * 2 + k), an=(36, 108 + 8 * math.sin(t * 5 + k)) if not rob else (126, 168), af=(20, 84), ln=(3, 0), lf=(-4, 0)), "q", t + k, q0["amb"], q0["ka"], ri, sh, flip=k == 1, face=canvi(lt, at, "yum", "shock" if k else "scream") if rob else canvi(lt, float(A[0]) + .2, "grin", "yum"), talk=.7 if rob and k == 0 else 0, hold=fk, yaw=24)
    bear(p, 540, 1490, 360, ("shock" if rob and u < .9 else "crying" if rob else "yum" if lt > A[-1] else "drooling"), (206, -26) if rob else (150, 30), (.7, -.8) if rob else (lk, .6), TALK[0], 0, v.get("roba", "hoodie"), None, None, t, amb=q0["amb"], ka=q0["ka"] * .7, rims=ri, shade=sh, sh=0)
    # the table: orange varnished planks, green steel legs
    WO = (214, 122, 62); T = poly([(40, 1196), (1040, 1196), (1120, 1352), (-40, 1352)]); p.poly([(-20, 1380), (1100, 1380), (1000, 1420), (80, 1420)], (20, 10, 34), None, a=.3)
    for x in (150, 930): [p.line([(x + a, 1380), (x + b, 1640)], INK, 27) for a, b in ((-34, 34), (34, -34))]; [p.line([(x + a, 1380), (x + b, 1640)], (52, 104, 78), 16) for a, b in ((-34, 34), (34, -34))]
    p.path(T, grad(1190, 1352, light(WO, .22), WO), INK, 8)
    with inside(p, T): [p.line([(40 + 250 * k, 1190), (-40 + 290 * k, 1356)], dark(WO, .4), 4) for k in range(1, 4)]; r = R(6); [p.curve([(x, y), (x + 60, y + 3), (x + 130, y)], None, dark(WO, .25), 3, .5) for x, y in ((r.uniform(-20, 1000), r.uniform(1206, 1344)) for _ in range(22))]; p.glow(540, 1230, 520, (255, 226, 160), .4, ry=70)
    p.rr(-40, 1350, 1120, 1386, 0, grad(1350, 1386, dark(WO, .15), dark(WO, .42)), INK, 8)
    bb = lambda z: (z.path(spline([(-24, 20), (-18, -8), (0, -18), (18, -8), (24, 20), (0, 28)], True), (250, 236, 206), INK, 4))
    for k in range(n):
        d = prog(lt, float(A[k]), .2)
        if d <= 0: continue
        y = 1292 - 240 * (1 - d) ** 2; sq = .12 * _bump(lt, float(A[k]) + .18, .25); p.c.save(); p.c.translate(X[k], y); p.c.scale((1.16 + sq), (1.16 - sq)); _plat(p, P[k][0], t); p.c.restore()
        if day < .8 and d >= 1 and P[k][0] in ("sopa", "curry", "arros", "pa"): [p.curve([(X[k] - 24 + 46 * j + 9 * math.sin(t * 3 + i + j), 1210 - 22 * i - (t * 40) % 22) for i in range(4)], None, WHITE, 8, .22) for j in range(2)]
        e = ease_back(prog(lt, float(A[k]) + .2, .22))
        if e > 0 and P[k][1]:
            with p.at(X[k] + 92, 1330, e, rot=5 * math.sin(t * 2 + k) + 3): p.line([(0, 0), (0, -70)], INK, 10); p.line([(0, 0), (0, -70)], (230, 196, 140), 5); w = max(112, 32 * len(P[k][1]) + 36); p.rr(-w / 2, -150, w / 2, -62, 9, (40, 46, 52), (222, 170, 110), 8); p.text(0, -105, P[k][1], 64, WHITE, max_w=w - 22)
    if at is not None and lt > at - .75:          # the thief
        x1, y1 = X[-1] - 10, 1236
        if lt < at: w_ = smooth(prog(lt, at - .7, .45)); _pardal(p, -90 + (x1 + 30) * w_, 820 + (y1 - 820) * w_ ** 2, 1.25, t, 1 - .7 * w_)
        else: w_ = prog(lt, at + .08, 1.1); _pardal(p, x1 - 60 + 200 * w_ ** 2, y1 - 560 * w_, 1.25 + .3 * w_, t, 1, bb); u < .3 and p.star(x1, y1 - 40, 90 * (1 - u / .3), WHITE)
        for j, (bx_, d_) in enumerate(((430, .85), (700, 1.1))):          # second beat: its friends heard about it
            w_ = smooth(prog(u, d_, .4)); w_ > 0 and _pardal(p, -90 + (bx_ + 90) * w_, 760 + (1222 - 760) * w_ ** 2 - 14 * abs(math.sin(t * 8 + j)) * (w_ >= 1), 1.05, t + j, 1 - w_)
        if u > .25 and v.get("diu", "MY DUMPLING!"): bafarada(p, 330, 770, v.get("diu", "MY DUMPLING!"), (226, 890), ease_back(prog(u, .25, .2)), size=58)
SETS.update(taules=taules)
EVENTS.update(taules=lambda v, d, f: [(float(a) + .18, "thud") for a in (v.get("ats") or [.3 + d * .5 * k / max(1, len(v.get("plats", [1] * 3)[:3])) for k in range(len(v.get("plats", [1] * 3)[:3]))])] + ([(v.get("at", d * .7) - .6, "whoosh"), (v.get("at", d * .7), "pop")] if v.get("at", 1) is not None else []))

# ------------------------------------------------------------------ the ticket queue on the phone
def entrades(p, lt, dur, v, t, first):
    """Online tickets, first person: Bärli's paws hold the phone in the U-Bahn while the queue number falls, everybody in the car looks at the same page, and at `at` the answer comes. cua: [from, to] numbers in the queue (or None: a clock hora0 -> hora) · que: top line on the screen ("FREE TICKETS") · res: the answer ("€0", "SOLD OUT") · be: True good / False bad · peu: small line under it · senyal=True: the tunnel eats the signal instead · qui: the two passengers."""
    from .berlintoons import _car, _pole
    at = v.get("at", dur * .62); be, sg = v.get("be", True), v.get("senyal"); ok = lt >= at; G, B_ = (70, 200, 120), (230, 56, 70); c = (G if be and not sg else B_) if ok else (96, 110, 200); jig = 3 * math.sin(t * 17) + 2 * math.sin(t * 29); am = dict(amb=(255, 240, 214), ka=.05); dk = clamp((lt - at) / .2) * .5 if sg else 0
    p.c.save(); p.c.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(2.2, 2.2))); p.c.translate(-60, jig - 150); p.c.scale(1.112, 1.112); p.image(_car())
    Gw = soft([(60, 690), (1020, 690), (1020, 1090), (60, 1090)], 50)
    with inside(p, Gw): p.rr(60, 690, 1020, 1090, 0, grad(690, 1090, (22, 20, 46), (52, 44, 78)), None); [(p.rr(x, 690, x + 60, 1090, 0, (74, 62, 100), None), p.ell(x + 200, 770, 60, 10, (255, 230, 150), None, blur=5)) for x in (60 + (k * 400 - t * 1500) % 2000 - 300 for k in range(6))]; [p.line([(60, y), (1020, y)], (110, 96, 140), 8) for y in (950, 990, 1030)]
    p.path(Gw, None, (60, 56, 70), 22); p.path(Gw, None, (206, 204, 206), 10); p.c.restore(); p.c.restore()
    Q = v.get("qui", ["amt", "raver"]); mob = coses("dj")
    for k, (n, x) in enumerate(zip(Q, (168, 916))):
        K = cast(n); s = 640 / alt(K); hop = 46 * abs(math.sin((lt - at) * 9)) if ok and be and not sg else 0; fig(p, x, 830 + alt(K, s) - hop + jig, s, K, dict(lean=7 if not ok else -5, head=16 if not ok else -6, an=(24, 128) if not (ok and be and not sg) else (150, 172), af=(14, 100), ln=(3, 0), lf=(-4, 0)), "q", t + k, am["amb"], am["ka"], [(light(c, .3), 8 if k == 0 else -8, 2, .8)], ((60, 40, 110), -9, 7, .26), flip=k == 1, face=canvi(lt, at, "flat", "laugh" if be and not sg else "scream"), lookv=.9 if not ok else 0, hold=mob, yaw=24)
    _pole(p, 60, 0, 1500); dk and p.rr(0, 0, W, H, 0, (10, 6, 30), None, a=dk)
    sh = 9 * math.sin(lt * 70) * math.exp(-4 * max(0, lt - at)) if ok else 0
    with p.at(540 + sh, 1090 + 1.4 * jig, 1.0 + .05 * _bump(lt, at, .3), rot=1.3 * math.sin(t * 1.5)):
        p.glow(0, 0, 520, c, .45); p.rr(-226, -388, 246, 404, 52, (10, 6, 24), None, a=.4, blur=16); p.rr(-236, -396, 236, 396, 54, (34, 32, 46), INK, 10); S = soft([(-212, -370), (212, -370), (212, 370), (-212, 370)], 34); p.path(S, grad(-370, 370, (250, 250, 255), (226, 230, 246)) if not ok else grad(-370, 370, light(c, .2), dark(c, .12)), INK, 5); p.rr(-60, -360, 60, -330, 15, (24, 22, 34), None)
        for k in range(4): p.rr(118 + 18 * k, -336 - 7 * k, 130 + 18 * k, -326, 2, (WHITE if ok else INK) if not (ok and sg) else dark(B_, .3), None)
        p.text(0, -262, v.get("que", "FREE TICKETS"), 62, WHITE if ok else INK, max_w=380)
        if not ok:
            u = clamp(lt / max(.2, at)); cu = v.get("cua", [4812, 1])
            if cu: k_ = round(cu[0] + (cu[1] - cu[0]) * u ** .55); p.text(0, -176, "YOUR PLACE IN THE QUEUE", 34, (120, 124, 150), max_w=360); p.text(0, -66, f"{k_:,}", 168, (54, 60, 150), max_w=380)
            else: p.text(0, -66, v.get("hora0", "9:59"), 176, (54, 60, 150), max_w=380)
            p.rr(-176, 74, 176, 112, 19, (206, 210, 230), INK, 5); p.rr(-172, 78, -172 + max(30, 344 * u), 108, 15, (255, 196, 50), None); x = -172 + 344 * u; cap_ = 7 * abs(math.sin(t * 12))          # a small bear walks along the bar
            p.ell(x, 50 - cap_, 27, 25, (140, 86, 50), INK, 5); [p.ell(x + q, 30 - cap_, 9, None, (140, 86, 50), INK, 4) for q in (-20, 20)]; [p.ell(x + q, 48 - cap_, 3.4, None, INK, None) for q in (-7, 11)]; p.ell(x + 3, 58 - cap_, 9, 6, (236, 196, 150), None)
            p.text(0, 176, "DON'T REFRESH!", 46, (214, 60, 70), max_w=340); a = t * 5; p.curve([(34 * math.cos(a + q * .5), 262 + 34 * math.sin(a + q * .5)) for q in range(10)], None, (96, 110, 200), 11)
        else:
            e = ease_back(prog(lt, at, .25)); tx = v.get("res", "NO SIGNAL" if sg else "€0")
            with p.at(0, -40, max(.01, e), rot=-4): p.text(0, 0, tx, 250 if len(tx) < 5 else 124, WHITE, out=dark(c, .5), ow=14, max_w=390)
            p.text(0, 120, v.get("peu", "TRY AFTER THE TUNNEL" if sg else ("YOU'RE IN!" if be else "GONE IN 60 SECONDS")), 50, WHITE, max_w=370)
            if be and not sg: p.ell(0, 246, 62, None, WHITE, INK, 6); p.line([(-28, 248), (-6, 272), (32, 222)], G, 17)
            else: p.ell(0, 246, 62, None, WHITE, INK, 6); [p.line([(-24, 246 + q * 24), (24, 246 - q * 24)], B_, 16) for q in (-1, 1)]
        p.poly([(-120, 360), (60, -366), (130, -366), (-50, 360)], WHITE, None, a=.10); BR = (150, 94, 56)
        for sd in (-1, 1):          # the paws
            p.path(spline([(sd * 560, 940), (sd * 400, 480), (sd * 320, 270), (sd * 262, 170), (sd * 216, 190), (sd * 214, 300), (sd * 262, 470), (sd * 350, 940)], True), BR, INK, 9); z = 8 * math.sin(t * 9 + sd) * (not ok); p.path(spline([(sd * 268, 230), (sd * 222, 176 + z), (sd * 164, 190 + z), (sd * 168, 236 + z), (sd * 226, 272)], True), light(BR, .08), INK, 8); p.ell(sd * 188, 212 + z, 17, 13, (238, 150, 150), None)
    if ok and be and not sg: confetti_(p, lt - at)
def confetti_(p, u):
    r = R(9); CC = [(255, 206, 60), (90, 200, 240), (240, 110, 170), (110, 220, 130), (255, 120, 70)]
    for k in range(60):
        a, sp = r.uniform(-2.7, -.45), r.uniform(700, 1700); x, y = 540 + sp * math.cos(a) * u, 900 + sp * math.sin(a) * u + 1300 * u * u; q = math.cos(u * 14 + k); p.poly([(x - 13, y - 9 * q), (x + 13, y - 5 * q), (x + 13, y + 9 * q), (x - 13, y + 5 * q)], CC[k % 5], None)
SETS.update(entrades=entrades)
EVENTS.update(entrades=lambda v, d, f: [(v.get("at", d * .62), "cash" if v.get("be", True) and not v.get("senyal") else "thud")])

# ------------------------------------------------------------------ airing the flat
def finestra(p, lt, dur, v, t, first):
    """Winter in an Altbau flat: behind a tilted window the heating money flies out, at `at` Bärli throws both wings wide open (Stoßlüften): storm, snow, the flatmate freezes and the clock counts the minutes. abans: sign on the tilted window ("TILTED ALL DAY") · ara: sign after ("5 MIN, WIDE OPEN") · min: minutes on the clock (5) · diu: what the flatmate shouts · qui · dia 0..1."""
    from .toonparts import coin
    from .storytoons import snow, breath
    at = v.get("at", dur * .48); day = float(v.get("dia", 1)); u = ease_back(prog(lt, at, .28)); op_ = lt >= at; g = lt - at; q0 = DAY if day > .5 else NIT; wl = mix((84, 80, 130), (214, 190, 150), day); p.image(decor.room_wall(tuple(int(c) for c in wl), round(day, 1), 90), 0, 0)
    X0, X1, Y0, Y1 = 250, 830, 700, 1190; FR = (246, 240, 226); sky(p, day) if False else None
    p.rr(X0, Y0, X1, Y1, 0, grad(Y0, Y1, mix((30, 26, 70), (150, 190, 220), day), mix((90, 66, 120), (226, 232, 236), day)), None); kiez.vista(p, X0, Y0, X1, Y1, day)
    with inside(p, skia.Path().addRect(skia.Rect.MakeLTRB(X0, Y0, X1, Y1))): snow(p, t, 90, 4, 60, .95, 1300)
    p.rr(X0 - 34, Y0 - 120, X1 + 34, Y0 - 8, 6, light(FR, .2), INK, 7); p.rr(X0 - 50, Y0 - 140, X1 + 50, Y0 - 112, 6, FR, INK, 7); p.rr(X0 - 20, Y0 - 8, X1 + 20, Y1 + 12, 4, None, INK, 44); p.rr(X0 - 20, Y0 - 8, X1 + 20, Y1 + 12, 4, None, FR, 30); p.rr(X0 - 64, Y1 + 22, X1 + 64, Y1 + 54, 5, light(FR, .3), INK, 7)
    def leaf(x, sd, w, skew, tilt):          # one wing: hinge at x, w wide (seen), skew = it comes towards us, tilt = it leans into the room at the top
        a, b = x, x + sd * w; P = [(a - sd * tilt * .2, Y0 - tilt), (b - sd * tilt * .0, Y0 - tilt - skew), (b, Y1 + skew), (a, Y1)]; d = poly(P); p.path(d, mix((120, 130, 190), (214, 236, 246), day), None, a=.34); L = lambda m, n: (P[0][0] + (P[1][0] - P[0][0]) * m + 0, P[0][1] + (P[1][1] - P[0][1]) * m + ((P[3][1] + (P[2][1] - P[3][1]) * m) - (P[0][1] + (P[1][1] - P[0][1]) * m)) * n)
        for c, z in ((INK, 40), (FR, 27)): p.path(d, None, c, z); p.line([L(0, .3), L(1, .3)], c, z * .72)
        p.ell(*L(.93, .62), 10, 21, (214, 170, 70), INK, 5); p.line([L(.2, .9), L(.5, .4)], WHITE, 9, .35)
    if not op_:
        ti = 46 + 3 * math.sin(t * 2); leaf(X0, 1, 290, 0, 0); leaf(X1, -1, 290, 0, ti)
        for k in range(9):          # the money slips out through the gap at the top
            z = (t * .55 + k / 9) % 1; x = 690 + 60 * math.sin(k * 2.4) * (1 - z) + 40 * z; y = 1230 - 560 * z; coin(p, x + 16 * math.sin(t * 3 + k), y, 30 * (1 - .35 * z), sq=max(.25, abs(math.cos(t * 4 + k))))
    else:
        w = 290 - 190 * u; leaf(X0, -1, w * .9 + 40, 50 * u, 0); leaf(X1, 1, w * .9 + 40, 50 * u, 0); r = R(5); blow = math.exp(-.5 * max(0, g - .2))
        for k in range(16): y = r.uniform(760, 1400); z = (g * (1.1 + r.random()) + r.random()) % 1; x = 540 + (620 * z) * (1 if k % 2 else -1); p.curve([(x - 90, y), (x - 30, y - 16), (x + 30, y + 8), (x + 90, y - 6)], None, WHITE, 7, .55 * blow * (1 - z))
        snow(p, t, 60, 9, 220, .9 * blow)
    for sd, x in ((-1, X0 - 60), (1, X1 + 60)):          # curtains
        b = (110 + 40 * math.sin(t * 7)) * u * math.exp(-.25 * max(0, g)) if op_ else 5 * math.sin(t * 2); c = (226, 110, 84); p.path(spline([(x - sd * 20, 560), (x + sd * 96, 560), (x + sd * 100 + sd * b * .4, 900), (x + sd * 90 + sd * b, 1232), (x - sd * 6 + sd * b * .9, 1236), (x - sd * 24 + sd * b * .3, 900)], True), c, INK, 7); [p.curve([(x + sd * (8 + 28 * k), 580), (x + sd * (8 + 28 * k) + sd * b * .35, 900), (x + sd * (8 + 26 * k) + sd * b * .9, 1216)], None, dark(c, .28), 5, .7) for k in range(3)]
    p.line([(120, 560), (960, 560)], INK, 19); p.line([(120, 560), (960, 560)], (200, 156, 84), 10); [p.ell(x, 560, 17, None, (200, 156, 84), INK, 6) for x in (116, 964)]
    hot = 0 if op_ else .5 + .5 * math.sin(t * 5)
    for k in range(9): x = 318 + 50 * k; p.rr(x, 1262, x + 42, 1424, 17, grad(1262, 1424, mix(FR, (255, 150, 110), .5 * hot), dark(FR, .12)), INK, 6)
    p.ell(790, 1290, 23, None, WHITE, INK, 6); p.text(790, 1291, "0" if op_ else "5", 32, (226, 60, 60)); p.glow(540, 1330, 320, (255, 150, 90), .4 * hot)
    for nm, k in ((v.get("qui", "wg"), 0),):
        K = cast(nm); s = 1.32 * min(1, 400 / alt(K)); sk = 5 * math.sin(t * 52) if op_ else 0; fig(p, 884 + sk, 1560, s, K, dict(lean=4, head=-4 if op_ else 6, an=(40, 118), af=(44, 112), ln=(3, 0), lf=(-4, 0)), "q", t, q0["amb"], q0["ka"], [((210, 236, 255) if op_ else (255, 200, 150), 8, 0, .8)], ((60, 50, 130), -9, 6, .24), flip=True, face=canvi(lt, at, "flat", "scream") if g < 1.2 else canvi(lt, at + 1.2, "scream", "sad"), talk=.6 if op_ and g < 1.2 else 0, yaw=20)
        bl = (96, 142, 150); sway = 5 * math.sin(t * 2); p.path(spline([(800 + sk, 1186), (884 + sk, 1152), (968 + sk, 1186), (1000 + sk, 1340), (990 + sk + sway, 1470), (886 + sk, 1492), (778 + sk + sway, 1470), (770 + sk, 1340)], True), bl, INK, 7); [p.line([(790 + sk + 4 * z, 1216 + 56 * z), (984 + sk, 1216 + 56 * z)], light(bl, .35), 9, .8) for z in range(5)]; [p.line([(820 + sk + 44 * z, 1190), (816 + sk + 46 * z, 1476)], dark(bl, .25), 6, .6) for z in range(4)]
        op_ and breath(p, 800, 1080, t, 0, 1.3, -1)
    bear(p, 236, 1570, 330, ("smug" if g > .7 else "yay") if op_ else "cold", ((214, -34) if g < .9 else (150, 30)) if op_ else (30, 30), (.6, -.2), TALK[0], 0, v.get("roba", "wintercoat"), None, None, t, amb=q0["amb"], ka=q0["ka"], rims=[((225, 240, 255) if op_ else (255, 200, 150), 8, 0, .8)], shade=((60, 50, 130), -9, 6, .24), sq=.10 * _bump(lt, at - .1, .3), air=op_)
    tx = v.get("ara", "5 MIN, WIDE OPEN") if op_ else v.get("abans", "TILTED ALL DAY"); e = ease_back(prog(lt, at + .25 if op_ else .15, .22))
    if tx and e > 0:
        with p.at(540, 812, e, rot=-4): w = min(560, 34 * len(tx) + 60); p.rr(-w / 2 + 6, -46, w / 2 + 6, 60, 14, (20, 14, 40), None, a=.35, blur=6); p.rr(-w / 2, -54, w / 2, 50, 14, (52, 176, 104) if op_ else (226, 52, 64), WHITE, 8); p.text(0, -1, tx, 66, WHITE, max_w=w - 40)
    if op_:          # kitchen clock that runs through the minutes
        z = ease_back(prog(lt, at + .45, .22)); m = v.get("min", 5) * clamp((g - .6) / max(.3, dur - at - 1.0))
        if z > 0:
            with p.at(540, 1010, z): p.ell(0, 0, 92, None, WHITE, INK, 9); p.c.drawPath(poly([(0, 0)] + [(76 * math.sin(a * .1), -76 * math.cos(a * .1)) for a in range(int(m / 60 * 62.8) + 1)] + [(76 * math.sin(m / 60 * math.tau), -76 * math.cos(m / 60 * math.tau))]), p.paint((110, 210, 150), 1)) if m > .2 else None; [p.line([(74 * math.sin(k * math.tau / 12), -74 * math.cos(k * math.tau / 12)), (84 * math.sin(k * math.tau / 12), -84 * math.cos(k * math.tau / 12))], INK, 5) for k in range(12)]; a = m / 60 * math.tau; p.line([(0, 0), (64 * math.sin(a), -64 * math.cos(a))], (226, 52, 64), 9); p.ell(0, 0, 11, None, INK, None)
        if v.get("diu", "IT'S SNOWING!") and g > .5: bafarada(p, 800, 905, v.get("diu", "IT'S SNOWING!"), (850, 1000), ease_back(prog(g, .5, .2)), size=50)
SETS.update(finestra=finestra)
EVENTS.update(finestra=lambda v, d, f: [(v.get("at", d * .48), "whoosh"), (v.get("at", d * .48) + .1, "thud")])

# ------------------------------------------------------------------ free stuff on the pavement
def _trasto(p, k, t):
    """Something somebody left on the pavement; origin = middle of its foot, a person is ~390 high."""
    if k == "llum": p.line([(0, 0), (0, -300)], INK, 14); p.line([(0, 0), (0, -300)], (200, 160, 90), 7); p.ell(0, -4, 52, 14, (120, 90, 70), INK, 6); p.path(poly([(-44, -360), (44, -360), (76, -262), (-76, -262)]), (250, 196, 90), INK, 6); [p.line([(q * .6, -358), (q, -264)], (210, 140, 60), 4, .6) for q in (-46, -16, 16, 46)]
    elif k == "planta": p.path(poly([(-52, -86), (52, -86), (38, 0), (-38, 0)]), (206, 110, 74), INK, 6); p.rr(-60, -104, 60, -80, 5, (224, 130, 90), INK, 6); [p.path(spline([(0, -100), (a * .4 - 20, -170), (a, -250 - b), (a * .5 + 22, -170)], True), ((70, 160, 90), (100, 184, 100))[i % 2], INK, 5) for i, (a, b) in enumerate(((-110, -20), (-56, 40), (0, 76), (58, 36), (112, -24)))]
    elif k == "tele": p.rr(-96, -150, 96, -10, 16, (150, 96, 60), INK, 7); p.rr(-78, -134, 40, -28, 20, (70, 84, 104), INK, 5); p.poly([(-60, -128), (-30, -128), (-54, -36), (-72, -36)], WHITE, None, a=.25); [p.ell(68, -112 + 32 * i, 10, None, (230, 200, 150), INK, 4) for i in range(2)]; [p.line([(0, -150), (q, -224)], INK, 7) for q in (-56, 50)]; [p.line([(q, -12), (q * 1.1, 2)], INK, 11) for q in (-60, 60)]
    elif k == "llibres": [(p.rr(-66 + d, -34 * i - 34, 66 + d, -34 * i, 5, c, INK, 5.5), p.line([(-40 + d, -34 * i - 17), (20 + d, -34 * i - 17)], light(c, .5), 5)) for i, (c, d) in enumerate((((214, 74, 70), 0), ((70, 130, 180), 9), ((240, 180, 70), -7), ((90, 160, 110), 5)))]
    elif k == "cadira": [p.line(q, INK, 17) or p.line(q, (226, 186, 120), 9) for q in ([(-54, 0), (-46, -130)], [(54, 0), (46, -130)], [(-46, -130), (-52, -290)], [(46, -130), (52, -290)])]; [p.rr(-50, y, 50, y + 26, 6, (226, 186, 120), INK, 5.5) for y in (-284, -230)]; p.rr(-62, -150, 62, -122, 9, (226, 90, 90), INK, 6)
    else: p.path(poly([(-80, -110), (80, -110), (70, 0), (-70, 0)]), (210, 164, 112), INK, 7); p.path(poly([(-80, -110), (-120, -150), (-20, -140), (0, -110)]), (226, 184, 132), INK, 6); p.path(poly([(80, -110), (118, -146), (24, -140), (0, -110)]), (226, 184, 132), INK, 6)
def verschenken(p, lt, dur, v, t, first):
    """"Zu verschenken": the sofa and the things people leave on a Berlin pavement for anybody. The things drop in with a €0 label, Bärli tries the sofa, and at `at` two neighbours carry it away with him on it. coses: up to 2 [[thing, "LABEL"]] (thing: llum planta tele llibres cadira caixa) · sofa: label of the sofa ("€0") · ats · at (None = nobody comes) · qui: the two · rotul · diu · dia · lloc."""
    at = v.get("at", dur * .55); C = v.get("coses", [["llum", "€0"], ["planta", "€0"]])[:2]; A = v.get("ats") or [.25, .25 + dur * .16, .25 + dur * .3][:len(C) + 1]; day = float(v.get("dia", 1)); q0 = DAY if day > .5 else NIT; g = (lt - at) if at is not None else -9; up = ease_out(clamp(g / .25)) if g > 0 else 0; am = (q0["amb"], q0["ka"], [((255, 246, 214), 8, -6, .7)], ((60, 40, 100), -9, 6, .26))
    _fons(p, day, 1236, (("paperera", 1010, 1.0),), t, v.get("k", 0))
    dx = 260 * max(0, g - .3) ** 1.25 if g > 0 else 0; bob = 9 * math.sin(t * 13) * (g > .3); GY = 1440; X, Y = 540 + dx, GY - 92 * up + bob
    def pop_(k): u = prog(lt, float(A[k]), .22); return u, -520 * (1 - u) ** 2, .10 * _bump(lt, float(A[k]) + .2, .25)
    for i, (k, lab) in enumerate(C):
        u, oy, sq = pop_(i + 1)
        if u <= 0: continue
        x = (128, 962)[i]; p.ell(x, GY - 62, 80, 12, (10, 6, 24), None, a=.35, blur=7); p.c.save(); p.c.translate(x, GY - 66 + oy); p.c.scale(1.12 + sq, 1.12 - sq); _trasto(p, k, t); p.c.restore()
        e = ease_back(prog(lt, float(A[i + 1]) + .2, .2)); e > 0 and board(p, x, GY - 20 + (0 if i else 0), lab, .62 * e, (52, 176, 104), WHITE, 1)
    u, oy, sq = pop_(0); col = (226, 104, 96)
    if g > -.5 and at is not None:          # the two who carry
        for i, n in enumerate(v.get("qui", ["kurier", "gaertnerin"])):
            K = cast(n); s = 1.16 * min(1, 400 / alt(K)); sd = -1 if i == 0 else 1; w = ease_out(prog(lt, at - .5, .4)); x = X + sd * 330 + (1 - w) * sd * 420; mv = g > .3 or w < 1; sn = math.sin(t * 9 + i * 2) if mv else 0
            fig(p, x, GY + 6 + (bob * .3), s, K, dict(lean=5 * (1 if i == 0 else -1) * (1 if i == 0 else -1), head=-4, an=(56, 74), af=(50, 70), ln=(26 * sn, 26 * sn - 16), lf=(-26 * sn, -26 * sn - 16)), "q" if i == 0 else "side", t, *am, flip=(i == 1) if g < .3 else False, face=canvi(lt, at, "smug", "grin"), eyes="open")
    if u > 0:
        p.ell(X, GY + 4, 300, 22, (10, 6, 24), None, a=.42 * (1 - .4 * up), blur=9); p.c.save(); p.c.translate(X, Y + oy); p.c.rotate(2.2 * math.sin(t * 13) * (g > .3)); p.c.scale(1 + sq, 1 - sq)
        [p.rr(q - 13, -34, q + 13, 4, 4, (110, 74, 56), INK, 6) for q in (-226, 226)]; p.path(soft([(-250, -270), (250, -270), (258, -90), (-258, -90)], 46), grad(-270, -90, light(col, .12), col), INK, 8); [p.line([(q, -262), (q, -130)], dark(col, .3), 6, .6) for q in (-84, 84)]; [p.ell(a, -206, 7, None, dark(col, .4), None) for a in (-168, 0, 168)]
        sit = lt > float(A[0]) + .7
        if sit: hop = 150 * (1 - prog(lt, float(A[0]) + .7, .25)) ** 2; bear(p, 0, -44 - hop, 262, ("shock" if g < .8 else "yay") if g > 0 else "relief", (206, -26) if 0 < g < .8 else (150, 30), (0, 0), TALK[0], 0, v.get("roba", "hoodie"), None, None, t, amb=q0["amb"], ka=q0["ka"], rims=am[2], shade=am[3], sh=0)
        p.rr(-262, -150, 262, -34, 26, grad(-150, -34, light(col, .18), dark(col, .12)), INK, 8) if not sit else p.path(soft([(-262, -112), (262, -112), (262, -34), (-262, -34)], 22), grad(-112, -34, light(col, .18), dark(col, .12)), INK, 8); [p.path(soft([(sd * 222, -196), (sd * 296, -196), (sd * 300, -30), (sd * 222, -30)], 28), light(col, .08), INK, 8) for sd in (-1, 1)]
        p.path(poly([(-54, -84), (-20, -92), (-24, -52), (-58, -48)]), (250, 206, 110), INK, 5); [p.line([(-50 + 10 * k, -94), (-52 + 10 * k, -46)], (200, 130, 60), 3) for k in range(3)]          # a patch
        with p.at(120, -66, 1, rot=-4): p.poly([(-118, -36), (112, -40), (118, 34), (-112, 38)], (214, 170, 118), INK, 6); p.text(0, -1, v.get("rotul", "ZU VERSCHENKEN"), 42, (60, 40, 40), max_w=206)
        p.c.restore(); e = ease_back(prog(lt, float(A[0]) + .2, .2)); e > 0 and v.get("sofa", "€0") and board(p, X - 150, Y - 40, v.get("sofa", "€0"), .74 * e, (52, 176, 104), WHITE, 1)
    if g > .35 and v.get("diu", "I LIVE HERE NOW?"): bafarada(p, min(X, 700), 780, v.get("diu", "I LIVE HERE NOW?"), (X + 10, 900), ease_back(prog(g, .35, .2)), size=62)
SETS.update(verschenken=verschenken)
EVENTS.update(verschenken=lambda v, d, f: [(float(a) + .2, "thud") for a in (v.get("ats") or [.25, .25 + d * .16, .25 + d * .3])] + ([(v.get("at", d * .55), "boing")] if v.get("at", 1) is not None else []))
