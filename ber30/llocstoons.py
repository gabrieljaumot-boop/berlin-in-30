"""Places everybody in Berlin knows (1 Jan 2027, drawn from photos in assets/photos): rellotge = waiting under the World Clock at Alexanderplatz · homes = the three giant men full of holes in the Spree have a house meeting · wannsee = a wicker beach chair at Strandbad Wannsee in winter · kotti = the platform window above Kottbusser Tor."""
import functools, math, random
import skia
from .common import W, H, clamp, ease_out, ease_back, prog
from .toonkit import *
from .toonkit import WHITE, YEL, INK, dark, light, mix, ol, poly, soft, spline, inside, layer, grad
from .toonparts import sky, board
from .caricatura import cast, piece, op
from . import kiez, barris, decor
from .storytoons import _bump, smooth, bear, fig, snow, breath, TALK
from .carestoons import coses, bafarada, alt
from .viatoons import cap
R = random.Random
# ------------------------------------------------------------------ 1. the World Clock
CIUTATS = ["BERLIN", "ATHEN\nKAIRO", "MOSKAU", "BAKU", "TASCHKENT", "DHAKA", "HANOI", "PEKING", "TOKIO", "SYDNEY", "", "", "", "", "", "", "", "", "", "RIO", "NEW YORK", "", "REYKJAVIK", "LONDON\nDUBLIN"]
def _alex(p, day):
    """Background: shaft of the TV tower, glass hall of the station, the long house with its square windows."""
    sky(p, day); c = mix((70, 64, 104), (206, 202, 196), day)
    pass
    d = poly([(100, 0), (228, 0), (252, 1250), (76, 1250)]); p.path(d, c, INK, 5)
    with inside(p, d): p.rr(60, 0, 128, 1250, 0, dark(c, .16), None, a=.7); p.rr(190, 0, 214, 1250, 0, light(c, .4), None, a=.5); [p.line([(70, y), (260, y)], dark(c, .2), 3, .5) for y in range(90, 1250, 170)]
    g = mix((58, 60, 104), (150, 178, 190), day); A = spline([(190, 1250), (200, 1080), (270, 930), (400, 830), (560, 800), (720, 830), (850, 930), (920, 1080), (930, 1250)], False); A.close(); p.path(A, mix((96, 92, 130), (206, 212, 214), day), INK, 6)
    B = spline([(226, 1250), (236, 1092), (300, 956), (416, 866), (560, 838), (704, 866), (820, 956), (884, 1092), (894, 1250)], False); B.close(); p.path(B, g, INK, 5)
    with inside(p, B): [p.line([(x, 800), (x, 1250)], dark(g, .35), 4) for x in range(240, 900, 34)]; [p.line([(200, y), (920, y)], dark(g, .35), 4) for y in (930, 1020, 1110)]; day < .6 and p.glow(560, 1150, 360, (255, 206, 120), .5 * (1 - day)); p.rr(200, 1120, 920, 1250, 0, mix((255, 200, 110), (110, 120, 130), day), None, a=.5)
    w = mix((84, 74, 112), (214, 196, 170), day); p.rr(850, 330, 1120, 1250, 0, w, INK, 6)
    for j in range(6):
        y = 362 + 138 * j; p.rr(850, y + 116, 1120, y + 126, 0, light(w, .2), INK, 2.6)
        for i in range(3): x = 872 + 76 * i; lit_ = (i * 7 + j * 5) % 3; f = (255, 214, 130) if day < .5 and lit_ else mix((40, 40, 74), (110, 134, 150), day); p.rr(x, y, x + 56, y + 92, 2, f, INK, 4); p.line([(x + 28, y), (x + 28, y + 92)], INK, 3); p.line([(x, y + 34), (x + 56, y + 34)], INK, 3)
def _orbites(p, x, y, t, day):
    """The steel solar system on top of the clock."""
    k = mix((26, 24, 42), (52, 50, 62), day); p.rr(x - 15, y, x + 15, y + 190, 3, k, INK, 4); [p.line([(x, y), (x + a, y + b)], k, 9) for a, b in ((-236, -20), (232, -44), (-180, 40), (150, 34))]
    O = ((290, 84, -7), (286, 92, 7), (270, 66, 3), (292, 60, -13), (262, 96, 15), (280, 76, 0))
    for rx, ry, a in O:
        with p.at(x, y, rot=a): p.ell(0, 0, rx, ry, None, k, 5)
    sv = mix((150, 150, 186), (224, 228, 232), day)
    for j, (rx, ry, a) in enumerate(O):
        q = t * (.5 + .13 * j) + 1.3 * j; u, w_ = rx * math.cos(q), ry * math.sin(q); b = math.radians(a); xx, yy = x + u * math.cos(b) - w_ * math.sin(b), y + u * math.sin(b) + w_ * math.cos(b); r = (14, 11, 17, 22, 12, 15)[j]
        p.ell(xx, yy, r, None, sv, INK, 4); p.ell(xx - r * .3, yy - r * .35, r * .32, None, WHITE, None); j == 3 and p.ell(xx, yy, r * 1.9, r * .55, None, INK, 5)
    p.ell(x, y, 36, None, sv, INK, 6); p.ell(x - 11, y - 12, 11, None, WHITE, None, a=.9)
def _tambor(p, x, y, r, h, day, snow_=0.0):
    """The drum with 24 faces: cities above and below, the band of hours between them turns. h = hour that stands under BERLIN right now (may be 18.4)."""
    e = .085 * r; al = mix((126, 122, 162), (216, 216, 218), day)
    def strip(k0, y0, y1, f, off=0.0):
        for k in sorted(range(24), key=lambda q: math.cos(math.radians(((q + off) * 15 + 180) % 360 - 180))):
            a = math.radians(((k + off) * 15 + 180) % 360 - 180); ca = math.cos(a)
            if ca < .04: continue
            h_ = math.radians(7.5); X0, X1 = x + r * math.sin(a - h_), x + r * math.sin(a + h_); E = lambda q: e * math.cos(q); f(k, [(X0, y0 + E(a - h_)), (X1, y0 + E(a + h_)), (X1, y1 + E(a + h_)), (X0, y1 + E(a - h_))], x + r * math.sin(a), (y0 + y1) / 2 + e * ca, ca)
    def city(j):
        def f(k, P, cx, cy, ca):
            c = dark(al, .05 + .34 * (1 - ca) + .05 * (k % 2)); p.poly(P, c, dark(al, .55), 3); n = (CIUTATS[k] if j == 0 else CIUTATS[(k + 12) % 24 if k else 0]) if not (j and k == 0) else "MITTE"; r_ = R(k + 50 * j)
            [p.ell(cx + 20 * ca * (r_.random() - .5), cy + 50 * (r_.random() - .5), 16 * ca, 20, dark(c, .10), None) for _ in range(2)]
            with p.at(cx, cy, sx=max(.1, ca)):
                L = n.split("\n") if n else []; [p.text(0, (i - (len(L) - 1) / 2) * 25, s, 30 if k == 0 else 22, INK, max_w=86) for i, s in enumerate(L)]
        return f
    def hour(k, P, cx, cy, ca):
        n = (24 if k == 0 else k); nit_ = n > 18 or n < 7; c = mix((150, 34, 44), (40, 44, 110), 1.0 if nit_ else 0.0); hot = abs((((n - h) + 12) % 24) - 12) < .5; p.poly(P, dark(c, .45 * (1 - ca)) if not hot else (236, 176, 50), INK, 4)
        with p.at(cx, cy, sx=max(.1, ca)): p.text(0, 2, str(n), 74, INK if hot else (240, 200, 110), max_w=84); [p.rr(q - 5, z - 4, q + 5, z + 4, 1, (240, 200, 110), None, a=.8) for q in range(-36, 40, 24) for z in (-47, 47)]
    g = mix((30, 26, 50), (70, 68, 78), day); B = skia.Path(); B.addOval(skia.Rect.MakeLTRB(x - r, y + 166, x + r, y + 166 + 2 * e)); p.path(B, g, INK, 7)
    strip(0, y - 180, y - 62, city(0)); strip(0, y + 58, y + 172, city(1)); strip(0, y - 60, y + 58, hour, -h)
    [p.curve([(x - r, z), (x - r * .7, z + e * .71), (x, z + e), (x + r * .7, z + e * .71), (x + r, z)], None, INK, 8) for z in (y - 180, y - 61, y + 58, y + 172)]
    if snow_ > 0: p.path(spline([(x - r, y - 178), (x - r * .9, y - 176 - 30 * snow_), (x - r * .4, y - 160 - 46 * snow_), (x, y - 152 - 40 * snow_), (x + r * .5, y - 162 - 50 * snow_), (x + r * .92, y - 178 - 26 * snow_), (x + r, y - 178), (x + r * .6, y - 148 + 14 * snow_), (x, y - 140 + 10 * snow_), (x - r * .6, y - 146 + 16 * snow_)], True), (240, 244, 255), (150, 160, 200), 4)
def rellotge(p, lt, dur, v, t, first):
    """Waiting under the World Clock at Alexanderplatz: the hours turn, the sky gets dark, snow piles up on those who wait; at `at` the late friend strolls in with a doener. de / a: first and last hour under BERLIN (18, 22) · qui: [who waits, who comes late] · diu: what the late one says · pensa: what Bärli says while waiting · neu: False = no snow."""
    at = v.get("at", dur * .62); u = clamp(lt / at); h0, h1 = v.get("de", 18), v.get("a", 22); h = h0 + (h1 - h0) * u; N = v.get("qui", ["boss", "raver"]); day = 1 - smooth(clamp(u * 1.5)); sn = 0 if v.get("neu") is False else u; late = lt > at
    _alex(p, day); k_ = int(h) + smooth(clamp((h % 1) * 1.8)) if h < h1 else h1
    _orbites(p, 540, 640, t + 2.2 * h, day); p.rr(0, 1236, W, H, 0, mix((66, 58, 96), (186, 178, 172), day), None)
    for j in range(5): p.ell(540, 1400, 300 + 150 * j, 60 + 34 * j, None, mix((96, 88, 130), (150, 142, 140), day), 7, a=.7)
    sn and p.rr(0, 1236, W, H, 0, (226, 232, 250), None, a=.75 * sn); p.ell(540, 1392, 330, 40, (20, 14, 44), None, a=.35, blur=12)
    col = mix((98, 92, 126), (184, 180, 174), day); p.rr(474, 1120, 606, 1396, 6, grad(1120, 1396, dark(col, .4), col), INK, 7); p.rr(574, 1140, 600, 1390, 4, dark(col, .25), None, a=.7); p.ell(540, 1262, 32, None, (250, 246, 232), INK, 5); m = h * math.tau; [p.line([(540, 1262), (540 + q * math.sin(z), 1262 - q * math.cos(z))], INK, w_) for q, z, w_ in ((24, m, 4), (15, m / 12, 6))]
    _tambor(p, 540, 950, 372, k_, day, sn); amb = mix((120, 110, 190), (255, 244, 224), day); ka = .30 - .24 * day; ri = [((255, 224, 160), 7, -5, .6)]; sh = ((26, 18, 66), -9, 5, .35)
    shk = (3.2 * math.sin(t * 46) * u) if not late else 0; x, s = 838, .92
    fig(p, x + shk, 1424, s, cast(N[0]), "point" if late else "stand", "q", t, amb, ka, ri, sh, flip=True, face="angry" if late else ("flat" if u < .5 else "sad"), eyes="open", hold=None); y = 1424 - alt(cast(N[0]), s) - 74 * s
    if sn > .15: p.path(spline([(x - 44 * s, y + 8), (x - 34 * s, y - 22 * sn), (x, y - 40 * sn), (x + 34 * s, y - 20 * sn), (x + 46 * s, y + 10), (x, y - 2)], True), WHITE, (160, 170, 210), 4)
    bx, sz = 236, 222; bear(p, bx + shk, 1426, sz, "grumpy" if late else ("bored" if u < .5 else "cold"), None, (.6 if late else .2, .3 if not late else -.1), TALK[0], 0, v.get("roba", "wintercoat"), None, None if late else "phone", t, amb=amb, ka=ka * .5, rims=ri, shade=sh)
    if sn > .15: [breath(p, a, b, t, k, 1.0, c) for a, b, k, c in ((bx + 40, 1260, 0, 1), (x - 50, y + 90, .5, -1))]
    if late:
        q = ease_out(prog(lt, at, .9)); X = 1260 - 650 * q; w_ = "walk" if q < 1 else "talk"; fig(p, X, 1470, 1.0, cast(N[1]), w_, "side" if q < 1 else "q", t, amb, ka * .6, ri, sh, flip=True, face="open", hold=lambda z, a, b, c: (piece(z, soft([(a - 24, b - 44), (a + 26, b - 40), (a + 6, b + 24), (a - 10, b + 24)], 8), (240, 222, 190), 4), [z.ell(a - 14 + 9 * i, b - 46, 8, None, [(120, 180, 80), (210, 70, 60), (170, 110, 70)][i % 3], INK, 2) for i in range(5)]), talk=.5 + .5 * math.sin(t * 12))
        bafarada(p, 236, 990, v.get("diu", "5 MINUTES,\nI SAID!"), (560, 1150), ease_back(prog(lt, at + .55, .3)), size=66)
    elif v.get("pensa", "WO BIST DU?") and lt > .5: bafarada(p, 236, 1010, v.get("pensa", "WO BIST DU?"), (250, 1116), ease_back(prog(lt, .5, .3)), size=54)
    if sn: snow(p, t, int(20 + 110 * u), 3, 60, .9)

# ------------------------------------------------------------------ 2. the three men of the Spree
def _gegant(p, x, y, s, dx, day, t, k=0, nou=0.0):
    """A flat giant seen from the side, leaning forward with both arms against the next one. dx = way he faces; nou = he lifts his arm to speak."""
    c = mix((74, 76, 120), (196, 202, 214), day); D = skia.Path()
    def limb(pts, ws):
        q = skia.Path(); n = 26; P = []
        for i in range(n + 1):
            u = i / n * (len(pts) - 1); j = min(int(u), len(pts) - 2); f = u - j; a, b = pts[j], pts[j + 1]; w0, w1 = ws[j], ws[j + 1]; q.addCircle(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, w0 + (w1 - w0) * f)
        return skia.Simplify(q) or q
    U = lambda a, b: skia.Op(a, b, skia.PathOp.kUnion_PathOp) or a
    D = limb([(64, -400), (96, -210), (50, -18)], [56, 40, 22]); D = U(D, limb([(50, -400), (-30, -214), (-126, -18)], [54, 38, 22]))
    for fx in (50, -126): q = skia.Path(); q.addOval(skia.Rect.MakeLTRB(fx - 26, -34, fx + 62, 4)); D = U(D, q)
    D = U(D, limb([(58, -404), (74, -500), (100, -590)], [60, 62, 74])); D = U(D, limb([(104, -630), (128, -676)], [32, 30])); q = skia.Path(); q.addOval(skia.Rect.MakeLTRB(88, -786, 180, -664)); D = U(D, q); q = skia.Path(); q.addOval(skia.Rect.MakeLTRB(160, -736, 192, -710)); D = U(D, q)
    D = U(D, limb([(112, -610), (196, -560 - 30 * nou), (276, -600 - 120 * nou)], [34, 26, 20])); D = U(D, limb([(100, -590), (170, -500), (262, -520)], [34, 26, 20]))
    F = skia.Path(); r = R(7 + k)
    for j in range(36):
        for i in range(24):
            xx, yy = -160 + 20 * i + 10 * (j % 2), -776 + 21.4 * j; F.addCircle(xx + 3 * r.random(), yy + 3 * r.random(), 5.2 + 2.6 * r.random())
    F = skia.Op(D, F, skia.PathOp.kDifference_PathOp) or D
    with p.at(x, y, s, sx=dx):
        p.path(F, c, None)
        with inside(p, D): p.ell(-30, -460, 90, 420, dark(c, .5), None, a=.38, blur=40)
        p.path(F, None, dark(c, .55), 2.4); p.path(D, None, INK, 7)
def homes(p, lt, dur, v, t, first):
    """Sunset on the Spree: the three giant men full of holes (30 m) argue like flatmates, one bubble after the other; Bärli rows past in a rubber boat and answers at the end. linies: [[0 left, 1 right or 2 Bärli, "text"], ...] · ats: seconds · nit."""
    L = v.get("linies", [[0, "WHO ATE\nMY CHEESE?"], [1, "NOT ME.\nI HAVE HOLES."], [2, "..."]]); A = v.get("ats") or [.35 + (dur - .9) * k / len(L) for k in range(len(L))]; nit = v.get("nit"); hz = 1130
    C = ((18, 16, 52), (88, 52, 118), (220, 104, 116)) if nit else ((70, 74, 150), (236, 128, 128), (255, 208, 140))
    p.rr(0, 0, W, hz + 6, 0, grad(0, hz, C[0], C[2]), None); p.ell(760, hz - 30, 96, None, (255, 236, 170), None, a=.95); p.glow(760, hz - 40, 560, (255, 190, 120), .7)
    for k in range(9): r = R(k); x = (1300 * r.random() + 12 * lt * (1 + k % 3)) % 1400 - 160; y = 240 + 84 * k; p.ell(x, y, 190 + 120 * r.random(), 15 + 10 * r.random(), mix(C[0], (255, 190, 170), .3 + .07 * k), None, a=.55, blur=7)
    sl = mix(C[0], (40, 26, 66), .7); r = R(3); [p.rr(x, hz - q, x + 92, hz + 4, 0, sl, None) for x in range(-20, W, 74) for q in [30 + 74 * r.random()]]; p.poly([(0, hz - 420), (120, hz - 430), (120, hz), (0, hz)], dark(sl, .2), None); [p.rr(16 + 32 * i, hz - 400 + 44 * j, 34 + 32 * i, hz - 374 + 44 * j, 1, (255, 210, 130), None, a=.7 * ((i * 5 + j * 3) % 4 == 0)) for i in range(3) for j in range(9)]
    kiez.tv_far(p, 950, hz - 60, .55, True); [p.rr(x, hz - 74, x + 14, hz, 0, sl, None) for x in (640, 690)]; [p.poly([(x - 4, hz - 74), (x + 7, hz - 112), (x + 18, hz - 74)], sl, None) for x in (640, 690)]
    p.rr(0, hz, W, H, 0, grad(hz, H, mix(C[2], (90, 60, 120), .35), (34, 30, 84)), None)
    for k in range(95): r = R(k); q = r.random() ** 1.5; y = hz + 8 + 760 * q; x = W * r.random() + 16 * math.sin(t * 1.3 + k); w_ = 20 + 130 * q; p.line([(x - w_, y), (x + w_, y + 2 * math.sin(t * 2 + k))], [(255, 196, 150), (110, 84, 160), (60, 50, 120)][k % 3], 2.5 + 5 * q, .55)
    for k in range(16): y = hz + 20 + 36 * k; w_ = (70 + 5 * k) * (.6 + .4 * math.sin(t * 3 + k)); p.line([(760 - w_, y), (760 + w_, y)], (255, 226, 160), 7, .6)
    day = .22 if nit else .55; now = max([i for i, a in enumerate(A) if lt >= a] or [-1]); who_ = L[now][0] if now >= 0 else -1; sw = lambda k: 5 * math.sin(t * 9) * (who_ == k)
    _gegant(p, 560, 1200, .65, 1, day * .6, t, 2); _gegant(p, 352 + sw(0), 1236, .74, 1, day, t, 0, _bump(lt, A[now], .7) if who_ == 0 else 0); _gegant(p, 768 + sw(1), 1236, .74, -1, day, t, 1, _bump(lt, A[now], .7) if who_ == 1 else 0)
    [p.ell(x, 1240, 62, 10, (255, 220, 190), None, a=.6) for x in (266, 400, 720, 856)]; [p.ell(540 + 12 * math.sin(t + k), 1280 + 40 * k, 250 - 40 * k, 9, (40, 34, 84), None, a=.4, blur=3) for k in range(4)]
    bx = -140 + 560 * ease_out(prog(lt, 0, max(1.2, dur * .8))); by = 1384 + 7 * math.sin(t * 2.2); am = (150, 96, 150); g = math.sin(t * 3.4); c = (236, 118, 56)
    bear(p, bx, by + 26, 190, v.get("cara", "suspicious") if who_ != 2 else v.get("cara2", "deadpan"), (60 + 20 * g, -60 - 20 * g), (.3, -.8), TALK[0], 0, v.get("roba", "sailor"), None, None, t, rot=2 * g, amb=am, ka=.16, rims=[((255, 200, 140), 9, -6, .8)], sh=0)
    with p.at(bx, by, rot=2 * g):
        p.line([(104, -76), (250, 40 + 30 * g)], (150, 100, 66), 13); p.ell(256, 48 + 30 * g, 18, 42, (190, 130, 80), INK, 5); B = spline([(-236, -44), (-196, -70), (0, -38), (196, -70), (236, -44), (206, 30), (0, 46), (-206, 30)], True); piece(p, B, c, 8); p.curve([(-214, -30), (0, 0), (214, -30)], None, WHITE, 6, .8); p.text(0, 24, v.get("nom", "MS WG"), 34, WHITE)
    p.ell(bx, by + 46, 280, 13, (255, 220, 190), None, a=.5); [p.line([(bx - 300 - 60 * k, by + 30 + 12 * k), (bx - 220 - 40 * k, by + 34 + 10 * k)], WHITE, 5, .5) for k in range(3)]
    if now >= 0: q, s_ = L[now][:2]; X, tip = ((250, 372), (870, 742), (bx, bx + 30))[q][0], ((424, 742), (700, 742), (bx + 50, 1146))[q]; bafarada(p, X, 912 if q != 2 else 1030, s_, tip, ease_back(prog(lt, A[now], .25)), size=64)

# ------------------------------------------------------------------ 3. a beach chair as a flat
def _vimet(p, d, c, y0, y1, x0, x1):
    """Wicker: woven light strokes inside the path d."""
    piece(p, d, c, 7)
    with inside(p, d): [p.line([(x + (12 if (j % 2) else 0), y), (x + 15 + (12 if (j % 2) else 0), y + 1)], dark(c, .22), 4, .8) for j, y in enumerate(range(int(y0), int(y1), 11)) for x in range(int(x0), int(x1), 24)]
def _korb(p, x, y, s, t, c=(246, 240, 226), st=(214, 62, 74), dins=None, obert=1.0):
    """A Strandkorb from the front, like the white ones on the Wannsee: wicker hood, striped lining, arm rests with little tables, drawer. dins(p) draws who sits in it. obert < 1 = the striped curtain is shut."""
    with p.at(x, y, s):
        p.ell(0, 4, 300, 26, (70, 40, 40), None, a=.38, blur=10); _vimet(p, soft([(-236, -560), (236, -560), (262, -230), (262, -20), (-262, -20), (-262, -230)], 54), c, -560, -10, -270, 270)
        I = soft([(-194, -520), (194, -520), (204, -150), (-204, -150)], 30); p.path(I, WHITE, INK, 6)
        with inside(p, I): [p.rr(-210 + 56 * i, -540, -182 + 56 * i, -140, 0, st, None) for i in range(8)]; p.rr(-210, -540, 210, -430, 0, (40, 20, 50), None, a=.35, blur=22)
        p.rr(-196, -176, 196, -96, 20, WHITE, INK, 6); [p.rr(-180 + 56 * i, -173, -152 + 56 * i, -99, 3, st, None) for i in range(7)]
        if dins: dins(p)
        if obert < .98:
            w_ = 200 * (1 - obert * .92)
            for sd in (-1, 1):
                X = soft([(sd * 204, -524), (sd * (204 - w_), -524), (sd * (200 - w_), -100), (sd * 206, -100)], 8); p.path(X, WHITE, INK, 5)
                with inside(p, X): [p.rr(min(q, q + 18 * sd), -540, max(q, q + 18 * sd), -90, 0, (70, 150, 160), None) for q in [sd * (204 - w_ * (i + .3) / 4) for i in range(4)]]
        for sd in (-1, 1): _vimet(p, soft([(sd * 204, -236), (sd * 272, -236), (sd * 272, -14), (sd * 204, -14)], 14), dark(c, .05), -230, -10, min(sd * 204, sd * 272), max(sd * 204, sd * 272)); p.rr(min(sd * 196, sd * 282), -250, max(sd * 196, sd * 282), -230, 6, (150, 104, 66), INK, 5)
        _vimet(p, soft([(-204, -98), (204, -98), (204, -10), (-204, -10)], 8), dark(c, .08), -92, -8, -204, 204); p.ell(0, -54, 13, None, None, (150, 104, 66), 6); p.curve([(-232, -548), (0, -574), (232, -548)], None, WHITE, 8, .7)
def wannsee(p, lt, dur, v, t, first):
    """Strandbad Wannsee: Bärli opens the curtain of a wicker beach chair that is for rent like a flat; at `at` the camera pulls back and the whole beach is queueing for the viewing. rotul / preu: the advert (a joke price or a checked one) · diu: what he says at the end · qui: who queues · estiu=True: summer, else a grey winter day with snow."""
    at = v.get("at", dur * .5); q = smooth(prog(lt, at, .7)); z = 1.62 - .62 * q; su = v.get("estiu"); hz = 900; N = v.get("qui", ["wg", "student", "boss", "hipster", "oma", "tourist", "punk", "raver"]); r = R(5)
    am = (255, 240, 210) if su else (198, 200, 232); ri = [((255, 246, 224), 7, -6, .5)]; sh = ((60, 40, 100), -8, 5, .25)
    p.c.save(); p.c.translate(W / 2, 1240); p.c.scale(z, z); p.c.translate(-W / 2 + 0 * (1 - q), -1240 + 30 * (1 - q))
    p.rr(-400, -400, W + 400, hz, 0, grad(0, hz, (92, 176, 236) if su else (112, 122, 160), (238, 244, 232) if su else (232, 214, 210)), None); [p.ell((160 + 330 * k + 9 * lt) % 1500 - 200, 480 + 80 * ((k * 2) % 4), 190, 40, WHITE if su else (160, 164, 196), None, a=.6, blur=16) for k in range(5)]
    w_ = (60, 84, 78) if su else (66, 66, 96); p.path(spline([(-80, hz), (-80, hz - 70), (160, hz - 92), (420, hz - 66), (700, hz - 98), (960, hz - 74), (1180, hz - 96), (1180, hz)], False), w_, INK, 4); p.rr(276, hz - 214, 290, hz - 80, 0, w_, INK, 3); p.rr(268, hz - 186, 298, hz - 170, 2, w_, INK, 3); [p.ell(-60 + 27 * k, hz - 74 - 12 * R(k).random(), 21, 26, dark(w_, .1 * (k % 3)), None) for k in range(46)]
    p.rr(-400, hz - 4, W + 400, 1086, 0, grad(hz, 1086, (84, 160, 200) if su else (142, 148, 178), (150, 206, 214) if su else (196, 196, 212)), None); [p.line([(W * R(k).random() + 10 * math.sin(t + k), hz + 8 + 20 * (k % 9)), (W * R(k).random() + 70 + 10 * math.sin(t + k), hz + 8 + 20 * (k % 9))], WHITE, 3.5, .5) for k in range(44)]
    for x, s in ((690 + 8 * lt, 1.0), (930 - 6 * lt, .7)): p.poly([(x, hz + 2), (x, hz - 78 * s), (x + 44 * s, hz - 4)], WHITE, INK, 3); p.rr(x - 18 * s, hz - 2, x + 46 * s, hz + 12 * s, 5, (200, 70, 70), INK, 3)
    sa = (240, 212, 158) if su else (222, 208, 200); p.path(spline([(-400, 1084), (100, 1070), (500, 1088), (900, 1068), (1480, 1084), (1480, 2300), (-400, 2300)], False), grad(1070, 1900, light(sa, .25), dark(sa, .16)), dark(sa, .3), 4); [p.ell(W * 1.3 * r.random() - 150, 1100 + 760 * r.random() ** 1.3, 20 + 30 * r.random(), 5 + 5 * r.random(), dark(sa, .14), None, a=.7) for _ in range(90)]
    for k, x in enumerate((70, 214, 890, 1030)): _korb(p, x, 1150 + 8 * (k % 2), .24, t, st=[(70, 150, 160), (240, 170, 60)][k % 2])
    # the queue: from the water to the front, one behind the other
    if q > 0:
        for k in range(11): x = 20 + 104 * k + 20 * R(k).random(); s = .25; fig(p, x, 1106 + 8 * (k % 2), s, cast(N[(k * 3 + 1) % len(N)]), 'stand', 'q', t + k, am, .12, ri, sh, flip=x > 540, face='worried')
        for k in range(len(N)):
            u = k / max(1, len(N) - 1); x, y, s = ((1000 - 62 * k, 1150 + 20 * k, .40 + .03 * k) if k < 4 else (20 + 70 * (k - 4), 1210 + 46 * (k - 4), .50 + .06 * (k - 4))); K = cast(N[k]); hop = 10 * abs(math.sin(t * 5 + k)) * (k % 3 == 0)
            p.ell(x, y, 60 * s, 9, (70, 40, 40), None, a=.35, blur=4); fig(p, x, y - hop, s, K, "hands_up" if k % 3 == 0 else "stand", "q", t + k, am, .04, ri, sh, flip=x > 540, face=["open", "worried", "smile", "grin"][k % 4], look=.5, hold=None if k % 3 == 0 else (lambda z_, a, b, c: piece(z_, soft([(a - 26, b - 34), (a + 26, b - 34), (a + 26, b + 34), (a - 26, b + 34)], 4), [(90, 150, 220), (240, 190, 70), (230, 110, 120)][k % 3], 4)))
    op_ = ease_out(prog(lt, .35, .6)); D = lambda z_: bear(z_, 0, -84, 205, v.get("cara", "smug" if lt < at else "shock"), None, (.1, -.1) if lt < at else (.7 * math.sin(t * 5), 0), TALK[0], 0, v.get("roba", "pyjamas" if not su else "beach"), None, v.get("prop", "coffee") if lt < at else None, t, amb=am, ka=.03, sh=0)
    _korb(p, 540, 1424, 1.0, t, dins=D, obert=op_)
    e = ease_back(prog(lt, .7, .3))
    if e > 0:
        with p.at(540, 890, e, rot=1.5 * math.sin(t * 2)):
            [p.line([(a, 40), (a * .9, -2)], INK, 5) for a in (-120, 120)]; p.rr(-216, -106, 216, 8, 10, (250, 246, 230), INK, 7); p.text(0, -72, v.get("rotul", "1 ROOM · LAKE VIEW"), 42, INK, max_w=400); p.text(0, -24, v.get("preu", "€900 WARM"), 50, (206, 44, 60), max_w=400)
    p.c.restore(); su or snow(p, t, 46, 4, 50, .9)
    if lt > at + .6 and v.get("diu", "NEXT, PLEASE!"): bafarada(p, 200, 700, v.get("diu", "NEXT, PLEASE!"), (478, 1160), ease_back(prog(lt, at + .7, .25)), size=56)

# ------------------------------------------------------------------ 4. above Kottbusser Tor
def _cases(p, day, t, cel=True):
    L = lambda k, c: (255, 212, 128) if day < .5 and (k * 7) % 3 else c; m = lambda c: mix(mix(c, (40, 34, 84), .68), c, day)
    if cel: p.rr(-20, 0, 1100, 1100, 0, grad(600, 1000, mix((26, 22, 66), (176, 200, 220), day), mix((110, 70, 120), (240, 236, 228), day)), None); kiez.tv_far(p, 400, 840, .5, day < .5)
    for X, n, y0, k0 in ((-40, 4, 700, 0), (860, 3, 640, 40)):          # the curved white block
        for j in range(8):
            for i in range(n): x, y = X + 92 * i, y0 + 56 * j + 9 * i * (1 if X < 0 else -1); p.rr(x, y, x + 92, y + 56, 0, m((232, 228, 216)), INK, 3); p.rr(x + 10, y + 6, x + 82, y + 30, 1, L(i + 4 * j + k0, m((104, 124, 140))), INK, 2.6); p.rr(x + 4, y + 31, x + 88, y + 53, 2, m([(226, 190, 90), (210, 206, 196), (200, 110, 80)][(i * 2 + j) % 3 if (i + j) % 2 else 1]), INK, 3); (i * 3 + j) % 4 == 0 and p.ell(x + 74, y + 30, 10, None, WHITE, INK, 2.6)
    for X, w_, y0, c, n in ((330, 190, 760, (222, 104, 84), 3), (520, 190, 730, (242, 238, 230), 3), (710, 150, 770, (238, 232, 220), 2)):
        p.poly([(X - 6, y0), (X + 20, y0 - 50), (X + w_ - 20, y0 - 50), (X + w_ + 6, y0)], m((160, 82, 66)), INK, 4); p.rr(X, y0, X + w_, 1160, 0, m(c), INK, 4); p.rr(X - 4, y0 - 4, X + w_ + 4, y0 + 10, 0, light(m(c), .3), INK, 3)
        for j in range(4):
            for i in range(n): x, y = X + (i + .5) * w_ / n, y0 + 30 + 84 * j; p.rr(x - 17, y, x + 17, y + 50, 2, L(i * 5 + j * 2 + X, m((92, 112, 132))), INK, 3); p.line([(x, y), (x, y + 50)], INK, 2); p.rr(x - 21, y - 9, x + 21, y - 3, 0, light(m(c), .35), INK, 2)
    [p.path(spline([(730 + a, 800 + b), (760 + a, 780 + b), (800 + a, 830 + b), (770 + a, 880 + b), (736 + a, 850 + b)], True), m(c), INK, 4) for a, b, c in ((0, 0, (226, 74, 96)), (40, 66, (80, 170, 200)), (6, 120, (240, 180, 60)))]
    p.rr(-20, 1096, 1100, 1180, 0, m((150, 96, 80)), INK, 4); [p.rr(20 + 136 * k, 1106, 136 + 136 * k, 1134, 3, [(214, 50, 60), (250, 196, 50), (40, 140, 110)][k % 3], INK, 3) for k in range(8)]; [p.rr(24 + 136 * k, 1138, 132 + 136 * k, 1180, 0, (255, 214, 140) if day < .5 else m((70, 80, 100)), INK, 3) for k in range(8)]
def kotti(p, lt, dur, v, t, first):
    """Behind the big steel window of the elevated platform at Kottbusser Tor: the white block, the old houses, the painted wall. Two people and Bärli lean on the sill; at `at` the station sign turns over and says `diu` (a price, a time, a word). rotul: the station (KOTTBUSSER TOR) · diu · color of the turned sign · qui: [left, right] · frase: bubble before · nit."""
    at = v.get("at", dur * .5); day = 0.0 if v.get("nit", False) else 1.0; N = v.get("qui", ["punk", "oma"]); st = mix((20, 22, 38), (44, 52, 56), day); sh_ = (5 * math.sin(t * 40)) if v.get("tren", True) and lt < .9 else 0
    p.c.save(); p.c.translate(sh_ * .5, 40 - 60); _cases(p, day, t); p.c.restore()
    for k in range(3): x = (300 * k + (190 if k % 2 else 130) * lt) % 1300 - 120; p.rr(x, 1124, x + 110, 1154, 10, [(240, 196, 60), (200, 60, 70), (230, 230, 236)][k], INK, 4); p.rr(x + 20, 1106, x + 84, 1128, 8, (120, 150, 170), INK, 4); [p.ell(x + a, 1156, 11, None, (30, 28, 38), INK, 3) for a in (24, 86)]
    if v.get("tren", True):          # the yellow train behind our back, mirrored in the glass
        X = W + 260 - 1500 * lt
        for k in range(3): x = X + 940 * k; p.rr(x, 610, x + 920, 1090, 30, (255, 200, 40), None, a=.42); [p.rr(x + 40 + 220 * i, 690, x + 190 + 220 * i, 850, 12, (255, 246, 206), None, a=.5) for i in range(4)]; p.rr(x, 960, x + 920, 976, 0, WHITE, None, a=.3)
    g = .5 + .5 * math.sin(t * .6); p.poly([(200 + 90 * g, 560), (330 + 90 * g, 560), (90 + 90 * g, 1170), (-40 + 90 * g, 1170)], WHITE, None, a=.10)
    p.rr(-20, -20, W + 20, 566, 0, grad(0, 566, dark(st, .55), dark(st, .2)), None); [p.poly([(a, -20), (a + 60, -20), (a + 150, 566), (a + 104, 566)], st, INK, 4) for a in (60, 620)]; p.rr(-20, 540, W + 20, 582, 0, st, INK, 6); [p.ell(24 + 54 * k, 561, 6, None, light(st, .25), INK, 2) for k in range(20)]
    for x in (-8, 250, 540, 830, 1076): p.rr(x - 9, 580, x + 9, 1180, 0, st, INK, 4)
    for y in (700, 960): p.rr(-20, y - 7, W + 20, y + 7, 0, st, INK, 4)
    u = prog(lt, at, .45); fl = abs(math.cos(math.pi * u)); b = u > .5; c = tuple(v.get("color", (24, 86, 160))) if b else (248, 248, 244)
    with p.at(540, 830, 1 + .08 * _bump(lt, at + .4, .3), sy=max(.04, fl)): p.rr(-420, -92, 420, 92, 6, c, INK, 9); b and p.rr(-404, -76, 404, 76, 4, None, WHITE, 5); s_ = v.get("diu", "€0") if b else v.get("rotul", "Kottbusser Tor"); p.text(0, 4, s_, 138 if b else 112, WHITE if b else INK, max_w=770)
    p.rr(-20, 1170, W + 20, 1236, 0, light(st, .12), INK, 7); [p.ell(24 + 54 * k, 1203, 7, None, light(st, .35), INK, 2) for k in range(20)]; p.rr(-20, 1236, W + 20, H, 0, grad(1236, H, mix((90, 84, 120), (184, 176, 170), day * .9), mix((40, 36, 66), (96, 92, 100), day)), None)
    [p.line([(0, 1236 + 660 * (q / 9) ** 1.7), (W, 1236 + 660 * (q / 9) ** 1.7)], INK, 4, .35) for q in range(1, 10)]; [p.line([(540 + 92 * k, 1240), (540 + 250 * k, H)], INK, 4, .35) for k in range(-9, 10)]; p.poly([(-20, 1266), (W + 20, 1266), (W + 20, 1300), (-20, 1300)], (244, 240, 226), None, a=.55 if day else .3)
    am = mix((130, 110, 180), (255, 240, 214), day); ri = [((255, 250, 226) if day else (255, 200, 120), 8, -8, .8)]; d_ = ((30, 24, 70), -9, 6, .35); late = lt > at + .2
    for k, (x, n) in enumerate(((190, N[0]), (880, N[1]))): s = 1.06; fig(p, x, 1470 + 60 * (n in ("punk", "raver")) * 0, s, cast(n), "point" if late and k == 0 else "stand", "q", t + k, am, .12 if day else .3, ri, d_, flip=k == 1, face=("laugh", "love")[k] if late else ("flat", "suspicious")[k], look=.5, hold=None if late and k == 0 else coses(n))
    bear(p, 540, 1470, 250, v.get("cara", "shock" if late else "bored"), None, (.1, -.9), TALK[0], 0, v.get("roba", "hoodie"), None, None, t, sq=-.5 * _bump(lt, at + .25, .4), amb=am, ka=.1, rims=ri, shade=d_)
    if v.get("frase") and not late: bafarada(p, 540, 1020, v["frase"], (540, 1110), ease_back(prog(lt, .5, .25)), size=58)

# ------------------------------------------------------------------ 5. the old power station
NEONS = [(255, 60, 90), (255, 60, 90), (255, 110, 60), (190, 80, 255), (70, 240, 120), (255, 60, 90), (80, 170, 255)]
def _central(p, x0, x1, y0, y1, day, t, beat):
    """The 1950s heating plant: pale stone, thin flat roof, pilasters, one row of very tall windows that glow red and green at night."""
    c = mix((88, 76, 104), (222, 206, 176), day); n = 13; w_ = (x1 - x0) / n; h = y1 - y0; Y = lambda q: y0 + h * q
    p.rr(x0, y0, x1, y1, 0, grad(y0, y1, light(c, .1), dark(c, .18)), INK, 6); p.rr(x0 - 18, y0 - 12, x1 + 18, y0 + 8, 2, light(c, .28), INK, 5); p.rr(x0, Y(.15), x1, Y(.175), 0, light(c, .25), INK, 3); p.rr(x0, Y(.80), x1, Y(.825), 0, light(c, .2), INK, 3)
    gl = mix((34, 32, 60), (116, 134, 146), day)
    for i in range(n):
        x = x0 + (i + .5) * w_; k = (i * 5 + int(t * 1.9)) % 7; on = (1 - day) * (.55 + .45 * beat * ((i + int(t * 3.8)) % 3 == 0)); f = mix(gl, NEONS[k], on) if i not in (0, 12) else gl
        i % 1 == 0 and p.rr(x - 5, Y(.09), x + 5, Y(.125), 0, gl, INK, 2); p.rr(x - w_ * .27, Y(.21), x + w_ * .27, Y(.31), 1, mix(gl, (255, 214, 130), (1 - day) * (i in (4, 5, 9))), INK, 3); p.rr(x - w_ * .27, Y(.35), x + w_ * .27, Y(.62), 1, f, INK, 3.4); [p.line([(x - w_ * .27, Y(q)), (x + w_ * .27, Y(q))], INK, 2) for q in (.42, .485, .55)]; p.line([(x, Y(.35)), (x, Y(.62))], INK, 2); p.rr(x - w_ * .27, Y(.66), x + w_ * .27, Y(.77), 1, gl, INK, 3)
        on > .3 and i not in (0, 12) and p.glow(x, Y(.485), 84, NEONS[k], .42 * on)
    for i in range(n + 1): x = x0 + i * w_; p.rr(x - 7, Y(.19), x + 7, Y(.80), 0, light(c, .16), INK, 2.6)
def _branca(p, x, y, s, t, k, day):
    """A bare bush against the light."""
    c = mix((30, 22, 52), (112, 92, 84), day); r = R(k)
    for a in range(-64, 65, 16): L = (150 + 90 * r.random()) * s; q = math.radians(a + 3 * math.sin(t + k)); m = (x + .55 * L * math.sin(q * .7), y - .55 * L); e = (x + L * math.sin(q), y - L * math.cos(q * .8)); p.curve([(x, y), m, e], None, c, 9 * s); [p.line([m, (m[0] + 50 * s * math.sin(q + b), m[1] - 52 * s)], c, 4 * s) for b in (-.8, .8)]
def central(p, lt, dur, v, t, first):
    """The long way to the old power station: fences, bikes, snow, a queue seen from behind against the spotlights, the tall windows glow with the beat. At `at` somebody comes back with the two famous words. diu (HEUTE\nNICHT.) · cau=False = nobody comes back · dies: how many times the sun rises while they wait (0) · hores: counts up to this on the board ("29 H") · rotul: fixed text on the board instead · qui: who queues · torna: who comes back."""
    at = v.get("at", dur * .55); n = v.get("dies", 0); u = clamp(lt / max(.1, dur - .5)); day = (.5 - .5 * math.cos(math.tau * u * n)) if n else 0.0; beat = abs(math.sin(t * 6.6)); N = v.get("qui", ["raver", "hipster", "wg", "punk", "student", "dj", "boss", "oma"]); hz = 1150; back = v.get("cau", True) and lt > at - .9
    sky(p, day); [p.ell((200 + 400 * k + 14 * lt) % 1400 - 150, 470 + 90 * (k % 2), 230, 26, mix((60, 46, 100), WHITE, day), None, a=.5, blur=12) for k in range(4)]
    _central(p, 130, 950, 716, hz, day, t, beat); sn = mix((110, 112, 168), (236, 240, 250), day); p.rr(-20, hz - 4, W + 20, H, 0, grad(hz, H, sn, dark(sn, .42)), None)
    p.rr(470, hz - 74, 590, hz, 0, mix((60, 50, 80), (120, 110, 104), day), INK, 4); p.rr(500, hz - 62, 530, hz, 0, (255, 240, 200), INK, 3); [p.rr(a, hz - 62, a + 26, hz, 0, c, INK, 2.5) for a, c in ((534, (90, 170, 160)), (562, (220, 90, 120)))]
    [_branca(p, x, hz + 14, s, t, k, day) for k, (x, s) in enumerate(((60, 1.3), (236, 1.0), (330, .7), (770, .8), (900, 1.05), (1040, 1.35)))]
    PR = lambda a, q: (540 + a * (46 + 560 * q), hz + 6 + 470 * q)          # a = -1 .. 1 across the way, q = 0 far .. 1 near
    p.poly([PR(-1, 0), PR(1, 0), PR(1, 1.9), PR(-1, 1.9)], light(sn, .35), None, a=.75); r = R(3); [p.ell(*PR(1.8 * r.random() - .9, r.random() ** 1.5 * 1.5), 26 * (.2 + q), 6 * (.2 + q), dark(sn, .2), None, a=.6) for q in [r.random() for _ in range(70)]]
    fe = mix((150, 146, 190), (150, 154, 160), day)
    for sd in (-1, 1):
        Q = [0, .05, .12, .22, .36, .56, .84, 1.2]; top = lambda q: (PR(sd * 1.12, q)[0], PR(0, q)[1] - 30 - 250 * q); [p.line([(PR(sd * 1.12, q)[0], PR(0, q)[1]), top(q)], fe, 3 + 9 * q) for q in Q]
        for a, b in zip(Q, Q[1:]): A, B, a1, b1 = (PR(sd * 1.12, a)[0], PR(0, a)[1]), (PR(sd * 1.12, b)[0], PR(0, b)[1]), top(a), top(b); [p.line([(A[0] + (a1[0] - A[0]) * z, A[1] + (a1[1] - A[1]) * z), (B[0] + (b1[0] - B[0]) * z, B[1] + (b1[1] - B[1]) * z)], fe, 1.6 + 3.4 * b, .8) for z in (.05, .28, .52, .76, 1)]; [p.line([(A[0] + (B[0] - A[0]) * z, A[1] + (B[1] - A[1]) * z), (a1[0] + (b1[0] - a1[0]) * z, a1[1] + (b1[1] - a1[1]) * z)], fe, 1.4 + 2 * b, .6) for z in (.2, .4, .6, .8)]
    [kiez.THINGS["bici"](p, PR(-.98, q)[0], PR(0, q)[1] + 6, .20 + .75 * q, t) for q in (.09, .17, .29)]
    if day < .8:
        for x, y, r_ in ((470, hz - 20, 150), (604, hz - 10, 130), (690, hz + 26, 120)): p.glow(x, y, r_ * 2.1, (255, 250, 230), .75 * (1 - day)); p.ell(x, y, 15, None, WHITE, None, a=1 - day)
    am = mix((74, 64, 128), (244, 238, 230), day); ri = [((255, 246, 220), -7, -7, .95 * (1 - day) + .25), ((255, 246, 220), 7, -6, .5)]; sh = ((16, 10, 44), 6, 8, .4)
    Q = [.02, .045, .075, .11, .16, .22, .30, .40, .53, .70]; mv = .5 * lt / dur; breath_ = []
    for k, q0 in enumerate(Q):
        q = max(.015, q0 * (1 - .22 * mv) - .01 * mv); x, y = PR(.66 + .09 * math.sin(k * 2.3), q); s = .10 + 1.16 * q; K = cast(N[k % len(N)]); g = 7 * s * beat * (k % 2); turn = k == 8
        p.ell(x, y, 62 * s, 10 * s, (14, 8, 36), None, a=.5, blur=5 * s + 1); p.poly([(x - 26 * s, y), (x + 26 * s, y), (x + 210 * s, y + 210 * s), (x + 96 * s, y + 230 * s)], (20, 14, 60), None, a=.28 * (1 - day)); fig(p, x, y - g, s, K, "phone" if turn else "stand", "q" if turn else "back", t + k, am, .42 * (1 - day) + .05, ri, sh, flip=turn, face="tired"); q > .2 and breath_.append((x - 20, y - alt(K, s), k))
    [breath(p, x, y, t, k * .3, .8, -1) for x, y, k in breath_]
    bx, by = 372, 1462; fed = lt > at + .15 and v.get("cau", True)
    if back:
        q = .04 + .30 * smooth(prog(lt, at - .9, 1.9)); x, y = PR(-.12, q); s = .10 + 1.16 * q; p.ell(x, y, 62 * s, 10, (14, 8, 36), None, a=.5, blur=5); fig(p, x, y, s, cast(v.get("torna", "tourist")), "tired" if lt > at + 1 else "walk", "front" if lt > at + 1 else "q", t, am, .25 * (1 - day), ri, sh, face="cry"); hy = y - alt(cast(v.get("torna", "tourist")), s)
        v.get("diu", "HEUTE\nNICHT.") and bafarada(p, 300, 1000, v.get("diu", "HEUTE\nNICHT."), (x - 30 * s, hy - 10), ease_back(prog(lt, at, .25)), size=70)
    bear(p, 210, 1440, 205, v.get("cara", ("nervous" if fed else ("cold" if u > .4 else "party"))), None, (.4, -.1), TALK[0], 0, v.get("roba", "goth"), None, None, t, sq=-.5 * _bump(lt, at + .15, .35), amb=am, ka=.14 * (1 - day), rims=[((255, 246, 220), 8, -6, .7)], shade=((16, 10, 44), -8, 6, .3), sh=.5); breath(p, 236, 1290, t, .2, 1.0, 1)
    b = v.get("rotul") or ("%d H" % round(v["hores"] * ease_out(u)) if v.get("hores") else None); b and board(p, 540, 776, b, 1.25, (20, 16, 30), (255, 70, 80), ease_back(prog(lt, .15, .3)), 0, w=130)
    snow(p, t, 60, 9, 40, .9)

# ------------------------------------------------------------------ 6. karaoke in the Mauerpark
@functools.lru_cache(8)
def _mosaic(txt, nx, ny):
    """Which seats lift a coloured card so that the hill spells the text."""
    from PIL import Image, ImageDraw, ImageFont
    from .common import ANTON
    EU = ("..#####..", ".#######.", ".###..##.", ".##......", "#######..", ".##......", "#######..", ".##......", ".###..##.", ".#######.", "..#####.."); f = ImageFont.truetype(ANTON, 200); G = []
    for ch in txt:
        if ch == "€": G.append([[c == "#" for c in r] for r in EU]); continue
        im = Image.new("L", (400, 320), 0); ImageDraw.Draw(im).text((60, 10), ch, font=f, fill=255); bb = im.getbbox()
        if not bb: G.append([[False] * 2] * 11); continue
        h_ = bb[3] - bb[1]; n = 11 if h_ > 110 else 3; w = max(2, round((bb[2] - bb[0]) / 170 * 11 * 1.05)); im = im.crop(bb).resize((w, n), Image.BOX); G.append([[False] * w] * (11 - n) + [[im.getpixel((a, b)) > 118 for a in range(w)] for b in range(n)])
    tot = sum(len(g[0]) + 1 for g in G) - 1
    if tot > nx - 1:          # long words: every letter a little narrower
        q = (nx - 1 - (len(G) - 1)) / (tot - len(G) + 1); G = [[[r[min(len(r) - 1, int(a / q))] for a in range(max(2, int(len(r) * q)))] for r in g] for g in G]; tot = sum(len(g[0]) + 1 for g in G) - 1
    O = set(); x = (nx - tot) // 2
    for g in G: O |= {(x + a, b + 1) for b, r in enumerate(g) for a, on in enumerate(r) if on}; x += len(g[0]) + 1
    return frozenset(O)
def _poll(p, x, y, r, k, t, card, c, joy, night):
    """One head of the hill with shoulders; card 0..1 = the card goes up."""
    q = R(k); sk = [(244, 200, 168), (206, 150, 110), (140, 92, 68), (232, 178, 142), (98, 64, 52)][k % 5]; hr = [(50, 36, 44), (120, 78, 48), (224, 180, 100), (196, 84, 52), (236, 230, 224), (240, 100, 160)][(k * 7) % 6]; tp = [(214, 70, 80), (60, 120, 180), (240, 190, 80), (60, 140, 110), (230, 226, 216), (70, 64, 92), (236, 130, 80)][(k * 3) % 7]
    y -= joy * 9 * abs(math.sin(t * 7 + k)); p.path(spline([(x - r * 1.2, y + r * 2.1), (x - r, y + r * .9), (x, y + r * .7), (x + r, y + r * .9), (x + r * 1.2, y + r * 2.1)], False), tp, INK, 2.6)
    if joy > .5 and card <= 0 and k % 3 == 0: [p.line([(x + sd * r * .9, y + r), (x + sd * r * 1.5, y - r * 1.0)], sk, 7) for sd in (-1, 1)]
    p.ell(x, y, r, r * 1.08, sk, INK, 2.6); p.path(spline([(x - r * 1.04, y + 1), (x - r * .9, y - r * .85), (x, y - r * 1.24), (x + r * .9, y - r * .85), (x + r * 1.04, y + 1), (x + r * .5, y - r * .5), (x - r * .4, y - r * .55)], True), hr, INK, 2.4)
    [p.ell(x + sd * r * .36, y + r * .05, 1.9, None, INK, None) for sd in (-1, 1)]; (p.ell(x, y + r * .52, r * .26, r * (.16 + .2 * joy), (110, 30, 44), None) if joy > .2 or k % 4 == 0 else p.line([(x - r * .25, y + r * .5), (x + r * .25, y + r * .5)], INK, 2))
    if card > 0:
        w = r * 1.5; p.c.save(); p.c.translate(x, y + r * .1); p.c.scale(1, max(.06, card)); p.rr(-w, -w * 1.0, w, w * .84, 2, c, dark(c, .35), 2.4); p.c.restore()
def karaoke(p, lt, dur, v, t, first):
    """Sunday karaoke in the stone arena of the Mauerpark: Bärli sings in front of a hill full of people (rainbow umbrella, speaker on a cargo bike); first nobody moves, at `at` the whole hill lifts cards and they spell `diu` (2-4 characters: "€0", "€3", "SOLD"; longer ones are hard to read). lletra: what he sings (bubble before) · color: of the cards · nit."""
    at = v.get("at", dur * .45); day = 0.0 if v.get("nit") else 1.0; nx, ny = 27, 14; txt = v.get("diu", "€0"); M = _mosaic(txt, nx, ny); c = tuple(v.get("color", (226, 44, 66))); joy = smooth(prog(lt, at + .5, .4)); m = lambda q: mix(mix(q, (42, 34, 86), .6), q, day)
    sky(p, day); [p.ell((140 + 460 * k + 12 * lt) % 1300 - 110, 300 + 90 * k, 120, 30, WHITE if day else (80, 64, 120), None, a=.6, blur=10) for k in range(3)]; kiez.tv_far(p, 930, 640, .42, not day)
    p.path(spline([(-40, 720), (250, 668), (640, 640), (1120, 690), (1120, 1300), (-40, 1300)], False), m((128, 156, 90)), INK, 5); [p.path(spline([(x - w, 690), (x - w * 1.1, 560), (x, h), (x + w * 1.1, 560), (x + w, 690)], True), m((92, 138, 74)), INK, 5) for x, w, h in ((70, 34, 420), (150, 26, 480), (860, 36, 410))]          # poplars
    [p.rr(x - 4, 480, x + 4, 690, 0, m((210, 210, 214)), INK, 3) for x in (1010,)]; p.ell(1010, 474, 30, 14, WHITE, INK, 3); day or p.glow(1010, 474, 200, (255, 246, 210), .8)
    for j in range(ny):
        y = 706 + 37 * j; [p.path(spline([(-20, y + 37), (540, y + 47), (W + 20, y + 37)], False), None, m((168, 164, 156)), 12, a=.8)] if j % 2 == 0 else None
        for i in range(nx):
            x = 540 + (i - (nx - 1) / 2) * 41.5 + 5 * (R(i * 7 + j * 53).random() - .5); yy = y + 12 * math.sin(math.pi * i / (nx - 1)) + 3 * R(i * 31 + j).random(); k = i * 31 + j * 17; wv = prog(lt, at + .022 * i + .012 * j, .22)
            _poll(p, x, yy, 13.6, k, t, ease_back(wv) if wv > 0 else 0, c if (i, j) in M else (250, 246, 232), joy * .6, day < .5)
    day or p.rr(0, 640, W, 1250, 0, (26, 18, 70), None, a=.34)
    # the round stone floor, cargo bike with umbrella, orange speaker
    st = m((196, 188, 178)); p.path(spline([(-60, 1300), (200, 1246), (540, 1232), (880, 1246), (1140, 1300), (1140, 2000), (-60, 2000)], False), grad(1232, H, st, dark(st, .34)), INK, 7); [p.curve([(-40, 1330 + 54 * k + k * k * 5), (540, 1270 + 54 * k + k * k * 5), (1120, 1330 + 54 * k + k * k * 5)], None, dark(st, .2), 4, .6) for k in range(9)]; r = R(6); [p.rr(x, y, x + 30 + 20 * r.random(), y + 9 + 5 * r.random(), 4, dark(st, .08 + .1 * r.random()), None, a=.7) for _ in range(90) for x, y in [(W * r.random(), 1290 + 600 * r.random())]]
    kiez.THINGS["bici"](p, 900, 1400, 1.15, t, **{}); p.rr(930, 1262, 1040, 1372, 8, (236, 120, 50), INK, 6); p.ell(985, 1318, 34, None, (40, 34, 50), INK, 5); p.ell(985, 1318, 14 + 4 * abs(math.sin(t * 8)), None, (90, 84, 104), INK, 3); p.ell(985, 1278, 9, None, (40, 34, 50), INK, 3)
    ux, uy = 836, 1096; p.line([(ux + 20, uy), (ux + 34, 1380)], INK, 9)
    U = [(236, 60, 60), (250, 170, 40), (255, 222, 70), (70, 170, 90), (60, 120, 210), (150, 80, 180)]; E = [-170 + 340 / 6 * i for i in range(7)]
    for i in range(6): p.path(spline([(ux, uy - 92), (ux + E[i] * .7, uy - 62), (ux + E[i], uy + 22), (ux + (E[i] + E[i + 1]) / 2, uy + 8), (ux + E[i + 1], uy + 22), (ux + E[i + 1] * .7, uy - 62)], True), m(U[i]), INK, 5)
    am = mix((110, 96, 170), (255, 244, 224), day); ri = [((255, 246, 220), 8, -7, .8)]; sg = lt < at; bear(p, 400, 1446, 236, v.get("cara", "scared" if at - .1 < lt < at + .5 else ("starstruck" if not sg else "love")), (150, 34) if sg else None, (.2, -.2), max(TALK[0], .5 + .5 * math.sin(t * 9) if sg else 0), 0, v.get("roba", "rocker"), None, None, t, rot=5 * math.sin(t * 3.3) * sg, amb=am, ka=.05 + .15 * (1 - day), rims=ri, shade=((60, 40, 100), -8, 6, .25), sh=.5)
    mx = 400 + 128; p.line([(mx, 1452), (mx, 1290)], INK, 12); p.line([(mx, 1290), (mx - 62, 1262)], INK, 10); p.ell(mx - 70, 1256, 20, 17, (150, 150, 166), INK, 5); p.ell(mx, 1454, 44, 9, (60, 54, 74), INK, 5)
    if sg:
        for k in range(4): u = (lt * .8 + k * .25) % 1; x, y = 600 + 150 * u + 30 * math.sin(6 * u + k), 1220 - 300 * u; p.text(x, y, "♪♫"[k % 2], 70, (255, 226, 110), "mont", a=1 - u, out=INK, ow=7)
        v.get("lletra", "99 LUFT…") and bafarada(p, 250, 1010, v.get("lletra", "ICH BIN EIN\nBÄRLINER!"), (372, 1150), ease_back(prog(lt, .25, .25)), size=54)
    else:
        for k in range(26): q = R(k); u = (lt - at) * (.5 + .5 * q.random()); x = W * q.random(); y = 620 + 700 * u * .8 + 60 * math.sin(t * 2 + k); p.rr(x - 8, y - 8, x + 8, y + 8, 2, U[k % 6], None, a=max(0, 1 - u * .5))

# ------------------------------------------------------------------ 7. something travels through the pink pipes
def _trac(Q, n=26, r=70):
    """Points every few px along a polyline with round corners."""
    d = skia.Path(); d.moveTo(*Q[0]); [d.lineTo(*q) for q in Q[1:]]; o = skia.Path(); skia.Paint(PathEffect=skia.CornerPathEffect.Make(r), Style=skia.Paint.kStroke_Style, StrokeWidth=0).getFillPath(d, o); m = skia.PathMeasure(o, False); L = m.getLength(); return o, [(*map(float, (lambda q: (q[0].x(), q[0].y(), q[1].x(), q[1].y()))(m.getPosTan(L * i / n))),) for i in range(n + 1)], L
def tuberia(p, lt, dur, v, t, first):
    """The pink pipes of Berlin swallow something at one end and spit something else out at the other, in front of an old street: entra and surt = [line1, line2] on the two tags (["€3,000", "GROSS"] and ["€2,000", "NET"], checked numbers only) · diu (Bärli at the end) · qui · at (when it pops out) · color of the last tag (bad red, good green: `be`) · lloc."""
    at = v.get("at", dur * .52); a0 = v.get("entrada", min(.5, at * .25)); day = 0.0 if v.get("nit") else 1.0; c = mix((120, 50, 130), (238, 92, 160), .35 + .65 * day); sky(p, day); [day and p.ell((140 + 460 * k + 12 * lt) % 1300 - 110, 420 + 80 * k, 120, 28, WHITE, None, a=.6, blur=10) for k in range(3)]; barris.lloc(p, barris.tria(3), day, 1240, t, 2); p.image(kiez.voravia(day), 0, 1240)
    Q = [(170, 800), (170, 1120), (420, 1120), (420, 700), (700, 700), (700, 890), (930, 890), (930, 1090)]; path, P, L = _trac(Q, 90, 84); u = prog(lt, a0 + .25, at - a0 - .25); go = a0 + .25 < lt < at; out = ease_back(prog(lt, at, .3)); sq = math.exp(-5 * (lt - at)) if lt > at else 0
    for x, y0 in ((420, 1120), (700, 890)): [p.rr(x - 46 + 74 * k, y0 + 24, x - 30 + 74 * k, 1300, 3, (150, 150, 160), INK, 5) for k in (0, 1)]; p.rr(x - 60, y0 + 20, x + 64, y0 + 44, 4, (176, 176, 186), INK, 5)          # supports
    for w_, col in ((70, INK), (56, c)): p.path(path, None, col, w_)
    if go:            # the lump that travels inside
        k = u * 90
        for w_, col in ((9, INK), (0, c)):
            for i, (x, y, tx, ty) in enumerate(P): z = 46 * math.exp(-((i - k) / 4.2) ** 2); z > 1.5 and p.ell(x, y, 28 + z + w_ * .75, None, col, None)
    for (o, col, w_) in (((-10, -12), light(c, .62), 9), ((12, 14), dark(c, .3), 9)): q = skia.Path(path); q.offset(*o); p.path(q, None, col, w_, a=.7)
    if go:
        x, y, tx, ty = P[int(min(90, k))]; p.ell(x - 18, y - 24, 24, 13, WHITE, None, a=.75); [p.line([(x + 92 * math.cos(g), y + 92 * math.sin(g)), (x + 118 * math.cos(g), y + 118 * math.sin(g))], WHITE, 6, .8) for g in (t * 3 + 1.05 * j for j in range(6))]
    for i, vert in ((8, 1), (26, 0), (40, 1), (54, 0), (64, 1), (74, 0)): x, y, tx, ty = P[i]; vert = abs(ty) > abs(tx); p.c.save(); p.c.translate(x, y); p.c.scale(1.5, 1.5); kiez.brida(p, 0, 0, vert, c); p.c.restore()
    boc = lambda x, y, up, s_: (p.path(skia.Path().addPoly([skia.Point(x - 30, y), skia.Point(x - 62 * s_, y + up * 64), skia.Point(x + 62 * s_, y + up * 64), skia.Point(x + 30, y)], True), c, INK, 7), p.ell(x, y + up * 64, 62 * s_, 15, dark(c, .55), INK, 7))
    boc(170, 806, -1, 1 + .25 * math.exp(-8 * abs(lt - a0 - .2))); boc(930, 1084, 1, 1 + .5 * sq)
    def eti(x, y, tx, s_, col, rot=0):
        if s_ > .03: p.c.save(); p.c.translate(x, y); p.c.rotate(rot); p.c.scale(s_, s_); p.rr(-130, -64, 130, 84, 18, INK, None, a=.3); p.rr(-130, -74, 130, 74, 18, WHITE, INK, 7); p.text(0, -20, tx[0], 86, col, max_w=232); p.text(0, 46, tx[1], 38, INK, max_w=226); p.c.restore()
    en, su = v.get("entra", ["€3,000", "GROSS"]), v.get("surt", ["€2,000", "NET"]); g = smooth(prog(lt, a0, .3)); eti(170, 610 - 8 * math.sin(t * 3) * (1 - g) + 150 * g, en, 1 - .97 * g, INK, 4 * math.sin(t * 2.4) * (1 - g))
    col = (28, 140, 80) if v.get("be") else (214, 38, 58); eti(800, 1330 + 10 * sq * math.sin(40 * (lt - at)), su, 1.12 * out, col, -5)
    if lt > at: [p.ell(930 + 150 * (lt - at) * math.cos(g_) * 1.7, 1170 + 130 * (lt - at) * math.sin(g_), 17 * max(0, 1 - 1.5 * (lt - at)), None, WHITE, INK, 3, a=max(0, 1 - 1.5 * (lt - at))) for g_ in (j * .7 for j in range(9))]
    am = mix((110, 96, 170), (255, 246, 232), day); hp = lt > at; x, y, *_ = P[int(min(90, max(0, u) * 90))]; gz = (clamp((x - 560) / 300, -1, 1), clamp((y - 1250) / 300, -1, .4)) if not hp else (1, .1)
    bear(p, 560, 1440, 236, v.get("cara", ("yay" if v.get("be") else "crying") if hp and lt > at + .25 else ("confused" if go else "thinking")), (100, 60) if hp else (20, 60), gz, TALK[0], 0, v.get("roba", "office"), None, None, t, rot=3 * math.sin(t * 2.2), amb=am, ka=.05 + .15 * (1 - day), rims=[((255, 210, 235), 8, -7, .7)], shade=((60, 40, 90), -8, 6, .25), sh=.5)
    v.get("diu", 1) and hp and bafarada(p, 400, 990, v.get("diu", "WHERE'S\nTHE REST?"), (520, 1150), ease_back(prog(lt, at + .35, .25)), size=54)

# ------------------------------------------------------------------ 8. the listening station on the Teufelsberg
def _radom(p, x, y, r, c, half=None, hexa=True):
    """A white ball of panels; half = "up" | "down" draws only that half."""
    o = skia.Path().addCircle(x, y, r); cut = skia.Path().addRect(skia.Rect.MakeLTRB(x - 2 * r, y - 2 * r, x + 2 * r, y) if half == "up" else skia.Rect.MakeLTRB(x - 2 * r, y if half else y - 2 * r, x + 2 * r, y + .8 * r)); o = skia.Op(o, cut, skia.PathOp.kIntersect_PathOp); p.path(o, skia.GradientShader.MakeRadial(skia.Point(x - .4 * r, y - .45 * r), r * 1.7, [skia.Color(*map(int, light(c, .5))), skia.Color(*map(int, c)), skia.Color(*map(int, dark(c, .36)))]), INK, 7)
    with inside(p, o):
        q = r / 3.3
        for j in range(-5, 6):
            for i in range(-5, 6):          # honeycomb, squeezed at the edges so that the ball looks round
                hx, hy = (i + (j % 2) * .5) * 1.73 * q, j * 1.5 * q; pts = []
                for k in range(6):
                    a, b = hx + q * math.cos(math.pi / 6 + k * math.pi / 3), hy + q * math.sin(math.pi / 6 + k * math.pi / 3); d = math.hypot(a, b); g = math.sin(min(1, d / (1.45 * r)) * math.pi / 2) * r / d if d > 1 else 1; pts.append((x + a * g, y + b * g))
                p.path(poly(pts), None, dark(c, .24), 3)
def escolta(p, lt, dur, v, t, first):
    """The old listening station on the Teufelsberg hears everything in Berlin: whispers fly into the big ball, at `at` it opens like an egg and Bärli with headphones shouts the secret. xiu: list of short whispers · secret (bubble, \\n) · nit (default) · cara."""
    at = v.get("at", dur * .5); day = 1.0 if v.get("dia") else 0.0; sky(p, day); c = mix((150, 142, 196), (232, 228, 218), day); m = lambda q: mix(mix(q, (40, 32, 84), .62), q, day); r_ = R(4); op_ = ease_back(prog(lt, at, .34)); hp = lt > at; X, Y, RR = 610, 930, 176
    [p.ell((200 + 520 * k + 14 * lt) % 1400 - 160, 560 + 190 * k, 190, 40, WHITE if day else (74, 60, 124), None, a=.5, blur=14) for k in range(3)]; kiez.tv_far(p, 1000, 1480, .62, not day)
    day or p.glow(X, Y, 420, (190, 150, 255), .35 + .4 * op_)
    # waves that come in
    if not hp:
        for k in range(5): u = (lt * .55 + k / 5) % 1; rr = 640 - 440 * u; p.path(skia.Path().addArc(skia.Rect.MakeLTRB(X - rr, Y - rr, X + rr, Y + rr), 190 if k % 2 else 290, 62), None, (200, 180, 255) if day < .5 else (120, 110, 190), 7, a=.8 * math.sin(math.pi * u))
    # tower of torn floors
    p.rr(X - 138, Y + 120, X + 138, 1420, 4, m((96, 92, 104)), INK, 7)
    for k in range(3):
        y = Y + 168 + 104 * k; p.rr(X - 132, y + 44, X + 132, y + 104, 0, m((52, 48, 64)), None); [p.rr(X - 120 + 42 * j, y + 44, X - 112 + 42 * j, y + 104, 0, m((120, 116, 126)), None) for j in range(6)]; (k == 1 or day) and [p.ell(X - 90 + 60 * j, y + 74, 13, None, [(255, 214, 120), (140, 230, 200), (255, 150, 180), (255, 214, 120)][j], None, a=.9 - .6 * day) for j in range(4)]
        e = [(X + 146, y), (X + 146, y + 46)]; n = 9; e += [(X + 146 - 292 * (j + .5) / n, y + (80 if j % 2 else 52) + 12 * r_.random() + 5 * math.sin(t * 3 + j + k) * (j % 2)) for j in range(n)] + [(X - 146, y + 46), (X - 146, y)]; p.path(poly(e), m((236, 232, 222)), INK, 6)          # torn canvas
    p.rr(X - 160, Y + 138, X + 160, Y + 166, 5, m((170, 166, 170)), INK, 6)
    # small ball and blue block
    _radom(p, 270, 1246, 128, c); p.rr(120, 1340, 640, 1500, 4, m((52, 124, 186)), INK, 7); p.rr(112, 1322, 648, 1350, 4, m((190, 186, 180)), INK, 6); q = R(9); [p.path(spline([(150 + 96 * k, 1420), (176 + 96 * k, 1376), (200 + 96 * k, 1424), (222 + 96 * k, 1380)], False), None, m([(250, 110, 120), (250, 210, 90), (120, 220, 160), (240, 240, 250), (250, 150, 210)][k]), 8) for k in range(5)]
    # big ball: lower shell, Bärli, upper shell
    am = mix((130, 110, 190), (255, 246, 232), day)
    if hp:
        p.ell(X, Y, RR, 34, m((70, 56, 110)), INK, 7); p.c.save(); p.c.clipPath(skia.Path().addRect(skia.Rect.MakeLTRB(0, 0, W, Y + 6)), True)
        yy = Y + 420 - 318 * op_; bear(p, X, yy, 236, v.get("cara", "mindblown" if lt < at + .55 else "scheming"), (150, 150) if lt < at + .55 else (150, 20), (-.4, .1), TALK[0], 0, v.get("roba", "dj"), None, None, t, rot=4 * math.sin(t * 4), amb=am, ka=.04 + .12 * (1 - day), rims=[((220, 190, 255), 8, -7, .8)], shade=((60, 40, 110), -8, 6, .25), sh=0); p.c.restore()
    _radom(p, X, Y, RR, c, "down"); hp and p.curve([(X - RR, Y), (X, Y + 36), (X + RR, Y)], None, INK, 7)
    p.c.save(); hp and p.c.rotate(112 * op_, X + RR, Y); hp or p.c.rotate(1.4 * math.sin(t * 22) * max(0, 1 - (at - lt) / .8), X, Y); _radom(p, X, Y, RR, c, "up"); p.c.restore()
    # whispers
    L = v.get("xiu", ["PSST…", "ONLY LOCALS KNOW", "DON'T TELL ANYONE"]); S0 = [(60, 800), (1010, 770), (80, 1060)]
    for k, tx in enumerate(L[:3]):
        a = .1 + (at - .9) * k / 3; u = smooth(prog(lt, a + .55, max(.5, at - a - .75))); b = ease_back(prog(lt, a, .25)); z = b * (1 - .9 * u)
        if b > 0 and u < .98: x0, y0 = S0[k]; x = x0 + (X - x0) * u; y = y0 + (Y - y0) * u - 90 * math.sin(math.pi * u); w = 23 * len(tx) + 60; x = clamp(x, w / 2 * z + 24, W - w / 2 * z - 24); p.c.save(); p.c.translate(x, y); p.c.rotate(5 * math.sin(t * 3 + k)); p.c.scale(z, z); p.rr(-w / 2, -46, w / 2, 46, 40, (250, 244, 255), INK, 6); p.text(0, 0, tx, 48, (80, 60, 130)); p.c.restore()
    if hp: [p.line([(X + 210 * math.cos(g), Y - 120 + 210 * math.sin(g)), (X + 262 * math.cos(g), Y - 120 + 262 * math.sin(g))], YEL, 9, max(0, 1 - 2 * (lt - at))) for g in (-math.pi * (j + .5) / 9 for j in range(9))]
    hp and bafarada(p, 226, 880, v.get("secret", "I HEARD\nEVERYTHING!"), (X - 118, Y - 100), ease_back(prog(lt, at + .3, .25)), size=54)
    # the wood on the hill
    m = lambda q: mix(mix(q, (34, 70, 92), .58), q, day)
    for j, (y, col) in enumerate(((1470, (150, 150, 80)), (1530, (190, 120, 60)), (1600, (90, 130, 70)), (1690, (150, 130, 70)), (1780, (80, 116, 66)))):
        q = R(j + 20); K = sorted(((x := -40 + 74 * k + 40 * q.random(), y - 30 * q.random() + 16 * math.sin(k * .7 + j), 46 + 26 * q.random(), mix(col, (110 + 90 * q.random(), 120, 60), .5 * q.random())) for k in range(17)), key=lambda z: z[1]); z0 = m(col); big = skia.Path().addRect(skia.Rect.MakeLTRB(-60, y + 10, 1160, H)); [p.rr(x - 5, y_, x + 5, y_ + 90, 0, m((90, 66, 60)), INK, 3) for x, y_, *_ in K[::3]]
        for x, y_, rr, c2 in K:
            sw = 3 * math.sin(t * 1.3 + x); cr = skia.Path(); [cr.addCircle(x + sw + rr * .62 * math.cos(g), y_ + rr * .5 * math.sin(g), rr * .62) for g in (1.047 * i for i in range(6))]; cr = skia.Simplify(cr) or cr; p.path(cr, m(c2), INK, 6)
            with inside(p, cr): p.ell(x + sw - rr * .4, y_ - rr * .5, rr * .8, rr * .6, m(light(c2, .3)), None, a=.8); p.ell(x + sw + rr * .3, y_ + rr * .9, rr * 1.2, rr * .7, m(dark(c2, .3)), None, a=.8)
        p.path(big, grad(y, H, m(dark(col, .2)), m(dark(col, .6))), None)

# ------------------------------------------------------------------ 9. the mirror funnel in the Reichstag dome as a fitting room
def cupula(p, lt, dur, v, t, first):
    """Inside the glass dome of the Reichstag: the mirror funnel shows Bärli in three versions, each gets a tick or a cross. Good for dress codes, types of people, seasons. opcions = [[outfit, "LABEL", true/false], ...] (3) · ats = seconds of each verdict · cara (Bärli below) · diu (bubble at the end) · nit."""
    O = v.get("opcions", [["tourist", "TOURIST", False], ["office", "SUIT", False], ["party", "BLACK", True]])[:3]; n = len(O); A = v.get("ats") or [dur * (.26 + .2 * k) for k in range(n)]; day = 0.0 if v.get("nit") else 1.0; m = lambda q: mix(mix(q, (40, 32, 84), .55), q, day); sky(p, day); cx, cy = 540, 1210
    [p.ell((120 + 430 * k + 12 * lt) % 1400 - 160, 470 + 150 * (k % 3), 190, 44, WHITE if day else (74, 60, 124), None, a=.7, blur=14) for k in range(4)]
    kiez.tv_far(p, 130, 1180, .5, not day); [p.rr(x, 1180 - h, x + w_, 1190, 0, m(mix((170, 160, 176), (210, 196, 180), R(x).random())), INK, 3) for x, w_, h in ((-20, 80, 70), (200, 70, 56), (276, 90, 92), (760, 70, 64), (836, 110, 88), (950, 60, 54), (1016, 90, 100))]
    # ribs and rings of the dome (seen from inside)
    ste = m((104, 110, 126)); ring = lambda y: 40 + 840 * math.sqrt(max(0, 1 - ((1200 - y) / 1330) ** 2))
    for y in (180, 330, 480, 630, 780, 920, 1050): w_ = ring(y); p.curve([(cx - w_, y + 46), (cx, y - 30), (cx + w_, y + 46)], None, INK, 17); p.curve([(cx - w_, y + 46), (cx, y - 30), (cx + w_, y + 46)], None, ste, 9); p.curve([(cx - w_, y + 64), (cx, y - 12), (cx + w_, y + 64)], None, light(ste, .35), 4, .8)
    for k in range(-6, 7): P = [(cx + k / 6 * 1.25 * ring(y), y) for y in range(-60, 1261, 60)]; p.path(spline(P, False), None, INK, 22); p.path(spline(P, False), None, ste, 13); p.path(spline([(x - 3, y) for x, y in P], False), None, light(ste, .4), 3, .8)
    # floor with the ramp rail
    p.path(spline([(-60, 1260), (200, 1206), (540, 1190), (880, 1206), (1140, 1260), (1140, H + 60), (-60, H + 60)], False), grad(1190, H, m((120, 122, 136)), m((58, 56, 76))), INK, 6); p.curve([(-40, 1150), (540, 1092), (1120, 1150)], None, INK, 13); p.curve([(-40, 1150), (540, 1092), (1120, 1150)], None, m((210, 214, 224)), 7); [p.line([(x, 1146 - 54 * (1 - ((x - 540) / 580) ** 2)), (x, 1252 - 54 * (1 - ((x - 540) / 580) ** 2))], m((170, 176, 190)), 6) for x in range(20, 1080, 104)]
    q = R(3); [p.ell(x, 1330 + 90 * q.random(), 60, 9, WHITE, None, a=.10, blur=6) for x in range(60, 1080, 130)]
    # funnel: wide above, waist, flare, round bench
    prof = lambda y: 232 + 236 * clamp((1110 - y) / 400, 0, 3) ** 1.1 if y < 1110 else 232 + 150 * ((y - 1110) / 170) ** 1.8
    Y = list(range(706, 1111, 27)) + list(range(1130, 1281, 25)) + [1284]; L_ = [(cx - prof(y), y) for y in Y]; R_ = [(cx + prof(y), y) for y in Y]; F = spline(L_ + R_[::-1], True)
    p.ell(cx, 1352, 500, 76, (30, 20, 40), None, a=.3, blur=12); p.path(skia.Path().addOval(skia.Rect.MakeLTRB(cx - 470, 1262, cx + 470, 1392)), m((92, 34, 34)), INK, 7); p.path(skia.Path().addOval(skia.Rect.MakeLTRB(cx - 470, 1244, cx + 470, 1366)), m((150, 62, 52)), INK, 7); [p.path(skia.Path().addOval(skia.Rect.MakeLTRB(cx - g, 1244 + (470 - g) * .13, cx + g, 1366 - (470 - g) * .13)), None, m((112, 42, 40)), 4) for g in (430, 388)]
    p.path(F, m((196, 206, 222)), INK, 8); AT = lambda k: clamp(float(A[k]), 0, 99); cur = max([k for k in range(n) if lt > AT(k) - .5] or [0])
    with inside(p, F):
        fx = lambda u, y: cx + u * prof(y)
        for k in range(n):
            a, b = -1 + 2 * k / n, -1 + 2 * (k + 1) / n; seen = ease_out(prog(lt, .15 + .16 * k, .3)); ok = bool(O[k][2]); dn = prog(lt, AT(k), .2); cc = mix((206, 216, 232), (150, 232, 176) if ok else (240, 150, 150), .75 * dn); p.path(poly([(fx(a, y), y) for y in Y] + [(fx(b, y), y) for y in Y[::-1]]), grad(700, 1290, m(light(cc, .55)), m(dark(cc, .22))), INK, 6)
            xm = fx((a + b) / 2, 950); sz = 124 * (1 + .05 * math.sin(t * 3 + k)); p.c.save(); p.c.translate(xm, 1064); p.c.scale(seen, 1.16)
            seen > .05 and bear(p, 0, 0, sz, ("yay" if ok else "offended") if dn > .5 else ("smug" if k == cur else "normal"), ((150, 150) if ok else (20, 20)) if dn > .5 else (40, 40), (0, .1), 0, 0, O[k][0], None, None, t + k, rot=5 * (a + b) + (6 * math.sin(t * 7) if ok and dn > .5 else 0), amb=mix((120, 110, 180), (236, 242, 255), day), ka=.12, sh=.3); p.c.restore()
            [p.path(poly([(fx(a + .05 + d, 700), 700), (fx(a + .11 + d, 700), 700), (fx(a + .11 + d, 1290), 1290), (fx(a + .05 + d, 1290), 1290)]), WHITE, None, a=.34) for d in (0, .1)]
        for y in range(1130, 1290, 44): p.curve([(cx - prof(y), y), (cx, y + 18), (cx + prof(y), y)], None, m((120, 130, 150)), 4, .8)
    p.curve([(cx - prof(706), 706), (cx, 728), (cx + prof(706), 706)], None, INK, 24); p.curve([(cx - prof(706), 706), (cx, 728), (cx + prof(706), 706)], None, m((226, 232, 242)), 12)
    for k in range(n):
        xm = cx + (-1 + (2 * k + 1) / n) * (prof(860) + 10); ok = bool(O[k][2]); dn = ease_back(prog(lt, AT(k), .25)); b_ = ease_back(prog(lt, .3 + .16 * k, .25)); w_ = min(250, 27 * len(O[k][1]) + 46); b_ > 0 and (p.rr(xm - w_ / 2 * b_, 748, xm + w_ / 2 * b_, 812, 14, WHITE, INK, 6), p.text(xm, 780, O[k][1], 46 * b_, INK, max_w=w_ - 24))
        if dn > 0: X, YY, z = cx + (-1 + (2 * k + 1) / n) * 250, 1092, 50 * dn; p.ell(X, YY, z, None, (40, 170, 90) if ok else (222, 40, 56), INK, 7); (p.line([(X - .5 * z, YY), (X - .12 * z, YY + .4 * z), (X + .52 * z, YY - .38 * z)], WHITE, 13) if ok else [p.line([(X - .4 * z, YY - .4 * z * g), (X + .4 * z, YY + .4 * z * g)], WHITE, 13) for g in (-1, 1)])
    end = lt > AT(n - 1) + .2; bear(p, 540, 1452, 190, v.get("cara", "starstruck" if end else "confused"), (150, 150) if end else (20, 130), ((-1 + 2 * cur / max(1, n - 1)) * .9, -.9), TALK[0], 0, v.get("roba", "hoodie"), None, None, t, rot=3 * math.sin(t * 3), amb=mix((110, 96, 170), (255, 250, 240), day), ka=.04, rims=[((220, 236, 255), 8, -7, .7)], sh=.5)
    v.get("diu") and end and bafarada(p, 250, 1240, v["diu"], (460, 1290), ease_back(prog(lt, AT(n - 1) + .4, .25)), size=50)

# ------------------------------------------------------------------ 10. the gate of letters at the city library in Breite Straße
def _things(p, k, t):
    """What you can borrow besides books: drill, mirror ball, guitar, game console, film reel, umbrella."""
    if k == 0: p.rr(-56, -34, 34, 10, 14, (255, 170, 50), INK, 6); p.line([(34, -12), (78, -12)], INK, 9); p.path(poly([(-44, 6), (-8, 6), (-16, 66), (-52, 66)]), (60, 54, 74), INK, 6); p.rr(-62, 58, -4, 78, 5, (255, 170, 50), INK, 5)
    elif k == 1: p.ell(0, 0, 54, None, (196, 208, 236), INK, 6); [p.rr(-40 + 17 * i, -38 + 17 * j, -27 + 17 * i, -25 + 17 * j, 2, [(255, 255, 255), (150, 164, 214), (255, 150, 210), (130, 220, 255)][(i * 3 + j * 5 + int(t * 7)) % 4], None) for i in range(5) for j in range(5) if (i - 2) ** 2 + (j - 2) ** 2 < 7]
    elif k == 2: p.ell(0, 36, 40, 36, (214, 130, 60), INK, 6); p.ell(0, -6, 28, 26, (214, 130, 60), INK, 6); p.rr(-7, -92, 7, 0, 3, (120, 74, 50), INK, 5); p.rr(-13, -112, 13, -88, 4, (120, 74, 50), INK, 5); p.ell(0, 24, 12, None, (70, 40, 40), None); [p.line([(x, -88), (x, 50)], WHITE, 1.8) for x in (-3, 3)]
    elif k == 3: p.rr(-70, -40, 70, 40, 14, (44, 40, 62), INK, 6); p.rr(-44, -32, 44, 32, 4, (110, 220, 240), INK, 4); p.rr(-72, -40, -46, 40, 12, (70, 150, 250), INK, 5); p.rr(46, -40, 72, 40, 12, (255, 90, 100), INK, 5); p.ell(0, 4, 13, 18, YEL, INK, 4)
    elif k == 4: p.ell(0, 0, 56, None, (90, 86, 110), INK, 6); [p.ell(32 * math.cos(g + t * 3), 32 * math.sin(g + t * 3), 13, None, (250, 244, 230), INK, 4) for g in (1.257 * j for j in range(5))]; p.ell(0, 0, 9, None, WHITE, INK, 3); p.path(spline([(40, 40), (80, 58), (110, 44)], False), None, INK, 12)
    else: p.rr(-46, -58, 46, 58, 5, (200, 60, 80), INK, 6); p.rr(-46, -58, -32, 58, 3, (150, 40, 60), INK, 4); p.rr(-20, -36, 34, -8, 3, (255, 240, 214), INK, 3)
def portal(p, lt, dur, v, t, first):
    """The steel gate full of letter A's at the city library (Breite Straße): Bärli beeps the library card and the plates flip into a list, one row per word. linies: up to 4 words (max 9 letters each) · ats: seconds of each row · at: things fly out at the end · carnet (text on the card) · nit · diu (bubble)."""
    L = [str(x).upper()[:9] for x in v.get("linies", ["FILMS", "GAMES", "DRILLS", "GUITARS"])][:4]; n = len(L); A = v.get("ats") or [dur * (.16 + .15 * k) for k in range(n)]; end = v.get("at", min(dur - .7, float(A[-1]) + .7)); day = 0.0 if v.get("nit") else 1.0; m = lambda q: mix(mix(q, (38, 32, 84), .6), q, day); bp = float(A[0]) - .35
    C, RW, S_ = 9, 6, 100; X0, Y0 = 540 - C * S_ / 2, 690; con = m((178, 172, 164)); p.rr(0, 0, W, 1280, 0, con, None); decor.grain(p, 0, 0, W, 1280, con, 60, 3)
    # upper floors: glass with the reading rooms behind
    for y in (40, 350):
        p.rr(-10, y, W + 10, y + 232, 0, m((70, 66, 74)), INK, 7)
        for k in range(8):
            x = -20 + 142 * k; p.rr(x + 8, y + 10, x + 134, y + 222, 2, grad(y, y + 222, mix((255, 206, 120), (170, 214, 224), .6 * day), mix((250, 170, 90), (120, 170, 186), .6 * day)), INK, 4); r = R(k + y)
            for j in (0, 1): q = y + 92 + 76 * j; p.rr(x + 10, q, x + 132, q + 8, 0, m((120, 80, 56)), None); [p.rr(x + 16 + 15 * i, q - 30 - 22 * r.random(), x + 28 + 15 * i, q, 1, m([(200, 70, 80), (70, 120, 180), (240, 190, 90), (90, 150, 110), (240, 236, 220)][r.randrange(5)]), None, a=.85) for i in range(7) if r.random() < .85]
            p.line([(x + 30, y + 214), (x + 100, y + 18)], WHITE, 14, .16)
        p.rr(-10, y + 232, W + 10, y + 262, 0, light(con, .14), INK, 6)
    p.rr(-10, 622, W + 10, 680, 0, light(con, .1), INK, 7)
    # warm light behind the gate, then the gate
    gl = .45 + .55 * smooth(prog(lt, bp, .3)); p.rr(X0 - 24, Y0 - 14, X0 + C * S_ + 24, Y0 + RW * S_ + 6, 0, mix((90, 60, 60), (255, 196, 96), gl), INK, 9); p.glow(540, 980, 560, (255, 200, 110), .5 * gl)
    for k in range(3): yy = Y0 + 150 + 190 * k; p.rr(X0, yy, X0 + C * S_, yy + 10, 0, (150, 96, 60), None, a=.6)
    st = m((64, 60, 70)); bars = [(X0 + S_ * i, 0) for i in range(C + 1)]; [p.rr(x - 7, Y0 - 10, x + 7, Y0 + RW * S_, 0, st, INK, 3) for x, _ in bars]; [p.rr(X0 - 8, Y0 + S_ * j - 7, X0 + C * S_ + 8, Y0 + S_ * j + 7, 0, st, INK, 3) for j in range(RW + 1)]
    V = ["A", "a", "Ä", "ä", "À", "á", "å", "ã", "Å", "æ"]; HC = [(255, 206, 60), (110, 214, 190), (255, 140, 170), (150, 190, 255)]; off = (4 - n) // 2
    for j in range(RW):
        w = L[j - off] if 0 <= j - off < n else None; a0 = float(A[j - off]) if w else 99; c0 = (C - len(w)) // 2 if w else 0
        for i in range(C):
            x, y = X0 + S_ * (i + .5), Y0 + S_ * (j + .5); q = R(i * 13 + j * 101); ch = w[i - c0] if w and c0 <= i < c0 + len(w) else None; u = prog(lt, a0 - .12 + .035 * i, .24) if w else 0; fl = abs(math.cos(math.pi * u)) if 0 < u < 1 else 1; on = u >= .5
            jit = math.exp(-7 * (lt - bp)) * math.sin(50 * (lt - bp) + i) * 5 if lt > bp else 0
            if on and not ch: k_, txt = mix((150, 152, 150), (110, 130, 130), q.random()), ""
            elif on: k_, txt = HC[(j - off) % 4], ch
            else: k_, txt = mix((168, 166, 160), (104, 132, 134), q.random()), V[q.randrange(10)]
            k_ = k_ if on and ch else m(k_); p.c.save(); p.c.translate(x + (q.random() - .5) * 7 * (not (on and ch)), y + jit); p.c.rotate((q.random() - .5) * 9 * (not (on and ch))); p.c.scale(max(.04, fl), 1); p.line([(0, -50), (0, 50)], INK, 6); p.rr(-36, -40, 36, 40, 3, grad(-40, 40, light(k_, .24), dark(k_, .12)), INK, 5); [p.ell((q.random() - .5) * 50, (q.random() - .5) * 60, 5 + 8 * q.random(), None, (176, 110, 70), None, a=.28, blur=3) for _ in range(3) if not (on and ch)]; txt and p.text(0, 2, txt, 74 if on else 56 + 12 * q.random(), INK if on else dark(k_, .5), ["anton", "mont"][q.randrange(2)] if not on else "anton"); p.c.restore()
    # handles, pavement
    [p.rr(540 + sd * 16 - 6, 1120, 540 + sd * 16 + 6, 1240, 6, (226, 184, 90), INK, 4) for sd in (-1, 1)]; p.image(kiez.voravia(day), 0, 1290); p.rr(-10, 1284, W + 10, 1302, 0, light(con, .2), INK, 5); day < .5 and p.glow(540, 1380, 460, (255, 200, 110), .35 * gl)
    kiez.THINGS["bici"](p, 120, 1400, .9, t)
    # things that fly out
    if lt > end:
        for k in range(6):
            u = clamp((lt - end - .07 * k) / 1.0, 0, 1.3); g = (-.95 + .38 * k); x = 540 + 560 * g * u * .9; y = 1230 - 620 * math.sin(min(1, u * .62) * math.pi) * (1 - .18 * (k % 3)) + 120 * u * u
            if u > 0: p.c.save(); p.c.translate(x, y); p.c.rotate(60 * g * u); p.c.scale(.5 + .75 * min(1, u), .5 + .75 * min(1, u)); _things(p, k, t); p.c.restore()
    am = mix((120, 104, 180), (255, 246, 232), day); hp = lt > end; up = smooth(prog(lt, bp - .25, .2)); BX = 800; bear(p, BX, 1446, 214, v.get("cara", "starstruck" if hp else ("yay" if lt > bp else "scheming")), (160, 20 + 20 * hp) if lt > bp - .25 else (40, 20), (-.7, -.5), TALK[0], 0, v.get("roba", "hoodie"), None, None, t, rot=3 * math.sin(t * 3), amb=am, ka=.05 + .1 * (1 - day), rims=[((255, 214, 140), -9, -6, .9)], shade=((60, 40, 90), 8, 6, .25), sh=.5)
    cx, cy = BX - 138, 1170 - 30 * up; p.c.save(); p.c.translate(cx, cy); p.c.rotate(-12 + 3 * math.sin(t * 4)); p.rr(-66, -42, 66, 42, 9, (60, 130, 230), INK, 6); p.rr(-66, -42, 66, -18, 8, (250, 246, 236), INK, 4); p.text(0, -30, v.get("carnet", "BIBLIOTHEK"), 19, INK, max_w=116); [p.rr(-50 + 8 * k, 0, -50 + 8 * k + (5 if k % 3 else 3), 28, 0, WHITE, None) for k in range(13)]; p.c.restore()
    if 0 < lt - bp < .5: [p.path(skia.Path().addArc(skia.Rect.MakeLTRB(cx - r_, cy - r_, cx + r_, cy + r_), 200, 90), None, YEL, 9, a=1 - 2 * (lt - bp)) for r_ in (90 + 200 * (lt - bp), 130 + 200 * (lt - bp))]
    v.get("diu") and hp and bafarada(p, 440, 1176, v["diu"], (690, 1230), ease_back(prog(lt, end + .25, .25)), size=52)

# ------------------------------------------------------------------ 11. the corridor of an old power station, we walk behind the signs
def passadis(p, lt, dur, v, t, first):
    """First person walk through the long corridor to a club in an old power station (concrete, steel doors, pipes, stickers): one sign after another comes towards us, at the end the red door opens. rotols: up to 4 [line, ok] (ok True green, False red, None white) or plain texts · ats: second when each sign is right in front · at: the door opens · color of the light · diu."""
    L = [(x if isinstance(x, (list, tuple)) else [x, None]) for x in v.get("rotols", [["NO PHOTOS", False], ["CASH ONLY", None], ["EARPLUGS", True]])][:4]; n = len(L); A = [float(a) for a in (v.get("ats") or [dur * (.14 + .19 * k) for k in range(n)])]; end = v.get("at", min(dur - .7, A[-1] + .8)); RC = tuple(v.get("color", (255, 50, 74)))
    Z = [3.2 + 2.9 * k for k in range(n)]; ZE = Z[-1] + 4.2; ks = [(-1.0, Z[0] - 2.9)] + [(a, z - 1.75) for a, z in zip(A, Z)] + [(end, ZE - 2.5), (end + 3, ZE - 2.0)]; cam = ks[-1][1]
    for (a, za), (b, zb) in zip(ks, ks[1:]):
        if a <= lt <= b: u = (lt - a) / max(.01, b - a); cam = za + (zb - za) * (.45 * u + .55 * smooth(u)); break
    bob = 7 * math.sin(t * 8.4); cy = 900 + bob; cx = 540 + 9 * math.sin(t * 4.2); F = 640; op_ = smooth(prog(lt, end, .35)); beat = max(0, math.sin(t * 13.4)) ** 3
    def q(x, y, z): d = max(.16, z - cam); return (cx + F * x / d, cy + F * y / d)
    fog = lambda c, z: mix(c, mix((16, 10, 22), RC, .22 + .2 * op_), clamp(1 - math.exp(-.24 * max(0, z - cam - .6)), 0, 1)); WA, FL, CE = (92, 90, 104), (112, 98, 102), (58, 56, 68); p.rr(0, 0, W, H, 0, (12, 8, 18), None); HI, LO = -1.45, 1.15
    z0 = math.floor(cam / .6) * .6 - .6
    for k in range(34, -1, -1):          # walls, floor and ceiling in slices
        a, b = max(cam + .17, z0 + .6 * k), z0 + .6 * (k + 1)
        if b <= cam + .18 or a >= ZE: continue
        b = min(b, ZE + .02); r = R(round((z0 + .6 * k) * 10) + 999); zz = (a + b) / 2; w_ = lambda c, d=0: fog(mix(c, dark(c, .4), d), zz)
        p.path(poly([q(-1, LO, a), q(1, LO, a), q(1, LO, b), q(-1, LO, b)]), w_(FL, .25 * r.random()), None); p.path(poly([q(-1, HI, a), q(1, HI, a), q(1, HI, b), q(-1, HI, b)]), w_(CE, .3 * r.random()), None)
        for sd in (-1, 1): p.path(poly([q(sd, HI, a), q(sd, LO, a), q(sd, LO, b), q(sd, HI, b)]), w_(WA, .22 * r.random()), None); p.line([q(sd, LO, a), q(sd, HI, a)], fog((40, 36, 48), zz), max(1, 6 / max(.5, zz - cam)))
        for _ in range(3): X, zf = r.uniform(-.8, .8), r.uniform(z0 + .6 * k, b); zf > cam + .5 and p.ell(*q(X, LO, zf), 70 / (zf - cam), 17 / (zf - cam), fog(dark(FL, .5), zf), None, a=.7)
    OBJ = []
    for k in range(-2, 24):
        z = .9 + 1.45 * k
        if cam + .25 < z < ZE - .3: OBJ.append((z, "paret", k))
        z = .3 + 1.9 * k
        if cam + .3 < z < ZE - .2: OBJ.append((z, "llum", k))
    OBJ += [(z, "rotol", k) for k, z in enumerate(Z) if z > cam + .5]; OBJ.append((ZE, "porta", 0))
    for z, kind, k in sorted(OBJ, reverse=True):
        d = z - cam; sc = F / d; r = R(k * 7 + 5)
        if kind == "porta":
            x0, y0 = q(-1, HI, ZE); x1, y1 = q(1, LO, ZE); p.rr(x0, y0, x1, y1, 0, mix((30, 14, 24), dark(RC, .6), .5), INK, 5)
            with inside(p, skia.Path().addRect(skia.Rect.MakeLTRB(x0, y0, x1, y1))):
                p.rr(x0, y0, x1, y1, 0, grad(y0, y1, light(RC, .5 * beat + .25), dark(RC, .35)), None)
                for g in range(5): an = 1.57 + .8 * math.sin(t * 1.9 + g * 1.4); xx = x0 + (x1 - x0) * (g + .5) / 5; p.path(poly([(xx - 6, y0), (xx + 6, y0), (xx + 900 * math.cos(an) + 40, y0 + 900), (xx + 900 * math.cos(an) - 40, y0 + 900)]), (255, 240, 230), None, a=.28)
                for g in range(9): xx = x0 + (x1 - x0) * (g + .5) / 9; h = (y1 - y0) * (.36 + .07 * (g % 3)) + 10 * abs(math.sin(t * 6.7 + g)) * sc / 300; rr = sc * .1; p.ell(xx, y1 - h, rr * .8, rr, (26, 10, 24), None); p.rr(xx - rr * 1.15, y1 - h + rr * .9, xx + rr * 1.15, y1 + 20, rr * .6, (26, 10, 24), None); g % 2 and p.limb([(xx + rr, y1 - h + rr * 1.6), (xx + rr * 1.9, y1 - h), (xx + rr * 1.5, y1 - h - rr * 1.9)], (26, 10, 24), rr * .55, None)
                for sd in (-1, 1):          # two steel leaves
                    e = (x1 - x0) / 2; xa = 0 if sd < 0 else e; off_ = sd * e * 1.02 * op_; X = x0 + xa + off_; p.rr(X, y0, X + e, y1, 0, grad(y0, y1, (112, 30, 48), (70, 18, 36)), INK, 6); [p.ell(X + e * u_, y0 + (y1 - y0) * w_2, .02 * sc, None, (160, 60, 76), INK, 2) for u_ in (.1, .9) for w_2 in (.08, .36, .64, .92)]; p.rr(X + (e * .78 if sd < 0 else e * .14), y0 + (y1 - y0) * .46, X + (e * .86 if sd < 0 else e * .22), y0 + (y1 - y0) * .6, 4, (210, 200, 190), INK, 3)
            p.glow((x0 + x1) / 2, (y0 + y1) / 2, 260 + 560 * op_, RC, .35 + .5 * op_ + .15 * beat); continue
        if kind == "paret":          # steel door on one side, switch boxes and stickers on the other, pipes
            sd = -1 if k % 2 else 1; zb = z + .75; c = [(64, 92, 84), (96, 54, 56), (70, 74, 110)][k % 3]; yT = -.62
            p.path(poly([q(sd, yT - .06, z - .05), q(sd, LO, z - .05), q(sd, LO, zb + .05), q(sd, yT - .06, zb + .05)]), fog((36, 32, 44), z), None); p.path(poly([q(sd, yT, z), q(sd, LO, z), q(sd, LO, zb), q(sd, yT, zb)]), fog(c, z), INK, 3); p.line([q(sd, .28, z + .12), q(sd, .42, z + .12)], fog((226, 210, 180), z), max(2, .05 * sc)); [p.line([q(sd, y, z + .08), q(sd, y, zb - .08)], fog(dark(c, .4), z), 3) for y in (-.3, .05, .7)]
            for j in range(7): zs_ = z + .1 + 1.2 * r.random(); y = -.5 + 1.1 * r.random(); w = .06 + .06 * r.random(); col = [(255, 210, 70), (110, 220, 200), (255, 120, 170), (240, 240, 240), (150, 140, 255)][r.randrange(5)]; zs_ > cam + .4 and p.path(poly([q(-sd, y, zs_), q(-sd, y + w, zs_ + .01), q(-sd, y + w + .02, zs_ + 1.2 * w), q(-sd, y + .01, zs_ + 1.2 * w)]), fog(col, zs_), INK, 2)
            T = [(-.1 + .05 * j, (.2 if j % 2 else -.02)) for j in range(6)]; p.path(spline([q(-sd, .55 + b_ * .8, z + .2 + 2.4 * (a_ + .1)) for a_, b_ in T], False), None, fog([(120, 240, 190), (255, 130, 190), (255, 210, 90)][k % 3], z), max(2, 8 / d))
        elif kind == "llum":
            x, y = q(0, HI, z); w = .34 * sc; on = .7 + .3 * (math.sin(t * 17 + k * 3) > -.6 if k % 3 == 1 else 1); p.rr(x - w, y, x + w, y + .05 * sc, 3, fog(mix((255, 246, 224), RC, clamp((z - cam) / 14, 0, .8)), z) if on > .8 else (120, 110, 120), INK, 3); on > .8 and p.glow(x, y + .04 * sc, min(620, 1.1 * sc), (255, 240, 214), .30)
            for xx, rr, cc in ((-.8, .07, (180, 90, 60)), (-.62, .05, (150, 150, 164)), (.78, .09, (110, 120, 140))): X, Y = q(xx, HI + .1, z); X2, Y2 = q(xx, HI + .1, min(ZE, z + 1.9)); p.line([(X, Y), (X2, Y2)], INK, rr * sc * 1.1 + 5); p.line([(X, Y), (X2, Y2)], fog(cc, z + .4), rr * sc); p.line([(X - rr * sc * .25, Y), (X2, Y2)], fog(light(cc, .5), z + .4), rr * sc * .18, .7)
        else:          # hanging sign
            tx, ok = str(L[k][0]), L[k][1]; x, y = q(0, -.28, z); w, h = .8 * sc, .2 * sc; sw = 2.2 * math.sin(t * 2 + k); al = clamp((d - .6) / .5, 0, 1); cc = (250, 246, 236) if ok is None else ((70, 200, 120) if ok else (232, 46, 62)); p.c.save(); p.c.translate(x, y); p.c.rotate(sw * .5); [p.line([(s_ * w * .8, -h), (s_ * w * .8, -h - .95 * sc)], fog((150, 150, 160), z), max(2, .018 * sc), al) for s_ in (-1, 1)]; cf = mix(cc, fog(cc, z), .6); p.rr(-w, -h, w, h, .05 * sc, cf, INK, max(3, .022 * sc), a=al); p.rr(-w + .04 * sc, -h + .04 * sc, w - .04 * sc, h - .04 * sc, .03 * sc, None, INK if ok is None else WHITE, max(2, .012 * sc), a=al); p.text(0, 0, tx, .27 * sc, INK if ok is None else WHITE, a=al, max_w=1.42 * sc); [p.ell(s_ * (w - .08 * sc), g_ * (h - .08 * sc), .018 * sc, None, INK, None, a=al) for s_ in (-1, 1) for g_ in (-1, 1)]; p.c.restore()
    am = mix((190, 170, 196), RC, .25 + .2 * op_); hp = lt > end; X = 540 + 60 * math.sin(t * 2.1) * (not hp); Y = 1446 - 16 * abs(math.sin(t * 8.4)) * (not hp); bear(p, X, Y, 218, v.get("cara", "party" if hp else "shush"), (150, 150) if hp else (20 + 20 * math.sin(t * 8.4), 130), (.1 * math.sin(t), -.1), TALK[0], 0, v.get("roba", "party"), None, None, t, rot=3 * math.sin(t * 8.4), amb=am, ka=.16, rims=[(light(RC, .35), 9, -8, 1.0), (light(RC, .35), -9, -8, .8)], shade=((40, 20, 50), 0, 8, .3), sh=.6)
    v.get("diu") and hp and bafarada(p, 270, 1010, v["diu"], (450, 1130), ease_back(prog(lt, end + .2, .25)), size=54)
SETS = dict(karaoke=karaoke, passadis=passadis, portal=portal, cupula=cupula, escolta=escolta, tuberia=tuberia, rellotge=rellotge, homes=homes, wannsee=wannsee, kotti=kotti, central=central)
EVENTS = dict(passadis=lambda v, d, f: [(float(a) - .1, 'whoosh') for a in (v.get('ats') or [d * (.14 + .19 * k) for k in range(3)])] + [(v.get('at', d * .72), 'thud')], portal=lambda v, d, f: [(float(a), 'tick') for a in (v.get('ats') or [d * (.16 + .15 * k) for k in range(4)])] + [(v.get('at', d * .8), 'whoosh')], cupula=lambda v, d, f: [(float(a), 'pop') for a in (v.get('ats') or [d * (.26 + .2 * k) for k in range(3)])], escolta=lambda v, d, f: [(v.get('at', d * .5), 'pop'), (v.get('at', d * .5) + .05, 'whoosh')], tuberia=lambda v, d, f: [(v.get('entrada', min(.5, v.get('at', d * .52) * .25)), 'whoosh'), (v.get('at', d * .52), 'pop'), (v.get('at', d * .52) + .05, 'cash')], karaoke=lambda v, d, f: [(v.get('at', d * .45), 'whoosh'), (v.get('at', d * .45) + .5, 'pop')], central=lambda v, d, f: [(v.get('at', d * .55), 'boing')] if v.get('cau', True) else [], rellotge=lambda v, d, f: [(v.get("at", d * .62) + .5, "pop")], homes=lambda v, d, f: [(a, "pop") for a in v.get("ats", [])], wannsee=lambda v, d, f: [(.35, "whoosh"), (.7, "pop"), (v.get("at", d * .5), "whoosh")], kotti=lambda v, d, f: [(v.get("at", d * .5), "whoosh"), (v.get("at", d * .5) + .4, "clack")])
