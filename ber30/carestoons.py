"""Scenes carried by faces and by the people of Berlin (1 Jan 2027, Gabriel: "millorar moltíssim com fas les caricatures"). The cast lives in caricatura.CAST: bouncer raver oma spaeti hipster punk student boss inspector dj tourist wg.
reaccio = one huge face reads a price and changes · conversa = two neighbours (or Bärli) argue in speech bubbles · tipus = types of Berliners, one by one, each with a street sign · desfilada = the whole Kiez walks past Bärli · bus100 = upstairs, front row of the double-decker."""
import functools, math, random
import skia
from .common import W, H, clamp, ease_out, ease_back, prog
from .toonkit import *
from .toonkit import WHITE, YEL, INK, dark, light, mix, ol, poly, soft, spline, inside, layer, grad
from .toonparts import sky, tree, board, tv_tower
from .caricatura import figure, cast, piece, bones
from . import kiez
from .storytoons import _k, _bump, smooth, bear, fig, lit, beam, TALK
R = random.Random
DAY = dict(amb=(255, 236, 214), ka=.05); NIT = dict(amb=(96, 80, 150), ka=.30)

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
    tv_tower(p, 838, y - 300, .98, day < .5); kiez.carrer(p, day, y, .50, k); p.image(kiez.voravia(0.0), 0, y); day > 0 and p.image(kiez.voravia(1.0), 0, y, a=day)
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
        K = cast(N[i]); fig(p, x, 1430 - 22 * hop, 1.5 * (1 + .03 * hop), K, "talk" if sp else dict(lean=1.5 * math.sin(t * 1.5 + i) + 4 * nod, head=3 * math.sin(t * 1.3 + i) + 8 * nod, an=(14, 96) if N[i] not in ("oma",) else (20, 34), af=(-4, 10), ln=(4, -2), lf=(-5, -8)), "q", t + i, q0["amb"], q0["ka"], ri, sd, flip=bool(i), face=face(i), talk=.5 + .5 * math.sin(t * 19) if sp else 0, hold=coses(N[i]), yaw=34 if sp else 24 + 8 * math.sin(t * .8 + i))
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
    z = .50 + .55 * u; p.c.save(); p.c.translate(540, HZ + 14 + 40 * u); p.c.scale(z, z); p.image(gate(day), -500, -640); p.c.restore()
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
    def seat(z, x): piece(z, soft([(x - 150, 1560), (x + 150, 1560), (x + 170, H + 40), (x - 170, H + 40)], 46), (48, 70, 120), 8); z.rr(x - 120, 1530, x + 120, 1566, 16, YEL, INK, 7); r = R(int(x)); [z.rr(x - 120 + 230 * r.random(), 1600 + 260 * r.random(), x - 120 + 230 * r.random() + 20, 1612 + 260 * r.random(), 5, [(240, 120, 90), (110, 200, 220), (250, 220, 130)][k % 3], None) if False else z.ell(x - 126 + 252 * r.random(), 1600 + 280 * r.random(), 7, None, [(240, 120, 90), (110, 200, 220), (250, 220, 130)][k % 3], None) for k in range(26)]
    bear(p, 540, 1640 - 26 * _bump(lt, at, .4), 440, "star" if ex else "happy", (150 if ex else 212, -40), (-.2, -.2), TALK[0], 0, v.get("roba", "tourist"), None, None, t, rot=2 * math.sin(t * 2), amb=am, ka=.08, rims=ri, shade=sd, sh=0)
    [lit(p, lambda z, x=x: seat(z, x), (x - 200, 1500, x + 200, H), amb=am, ka=.16, rims=ri, shade=sd) for x in (190, 540, 890)]
    tx = v.get("preu") if ex and v.get("preu") else v.get("diu", "WAGEN HÄLT") if ex else "100 " + v.get("cap", "ZOO"); w = 300; p.rr(540 - w, 196, 540 + w, 316, 14, (20, 20, 26), INK, 9); p.text(540, 258, tx, 92, (255, 190, 50), max_w=2 * w - 50); p.glow(540, 256, 320, (255, 170, 40), .22 + .5 * _bump(lt, at, .5)); ex and not day and p.glow(540, 256, 460, (255, 170, 40), .2)

SETS = {"reaccio": reaccio, "conversa": conversa, "tipus": tipus, "desfilada": desfilada, "bus100": bus100}
def _ts(v, d, n, a=.15, b=.5): return v.get("ats") or [a + (d - b) * k / n for k in range(n)]
EVENTS = {"reaccio": lambda v, d, f: [(v.get("at", d * .5), "thud"), (v.get("at", d * .5) + .05, "boing")], "conversa": lambda v, d, f: [(a, "pop") for a in _ts(v, d, len(v.get("linies", [0, 0])))], "tipus": lambda v, d, f: [(a + .25, "pop") for a in _ts(v, d, len(v.get("qui", [0] * 3)), .05, .3)], "desfilada": lambda v, d, f: [(v.get("at", d * .55), "pop")] if v.get("diu") else [], "bus100": lambda v, d, f: [(v.get("at", d * .55), "ding")]}
