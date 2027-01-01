"""Berlin street kit (1 Jan 2027, Gabriel: "que la gent vegi els dibuixos i sàpiga que és Berlín, no només amb edificis i carrers, sinó en tot"). Everything here was drawn with a photo open.
Each thing is f(p, x, y, s, t): (x, y) = where it touches the ground, s = 1 next to a person of s = 1 (~390 px). THINGS lists them; `furnish` puts two behind the people in every set that uses ground().
pumpe = green hand pump with a fish-mouth spout · litfass = advertising column · paperera = the orange bin that talks · rotol = street sign · fanal = green hook lamp · parada = bus stop column · bus = yellow double-decker, line 100 ·
tubs = the pink pipes over the street · mur = a piece of the Wall, painted · caixa_gris = grey electric box full of stickers · obra = building-site barrier · bici = locked bike · achteck = green eight-sided toilet · spree = excursion boat · trabi."""
import functools, math, random
import skia
from .common import W, H
from .toonkit import WHITE, YEL, INK, dark, light, mix, ol, poly, soft, spline, inside, layer, grad
from .caricatura import piece
R = random.Random
YB = (250, 206, 30)          # BVG yellow

def pumpe(p, x, y, s=1.0, t=0.0):
    c = (44, 128, 84)
    with p.at(x, y, s):
        piece(p, poly([(-46, 0), (46, 0), (38, -24), (-38, -24)]), c, 4); piece(p, soft([(-28, -24), (28, -24), (22, -150), (-22, -150)], 5), c, 4); [p.line([(a, -36), (a * .8, -140)], dark(c, .35), 4) for a in (-12, 0, 12)]
        piece(p, soft([(-34, -150), (34, -150), (30, -172), (-30, -172)], 6), light(c, .1), 4); piece(p, spline([(-30, -172), (-36, -206), (-26, -240), (26, -240), (36, -206), (30, -172)], True), c, 4); [p.curve([(a - 9, -184), (a, -204), (a + 9, -184)], None, light(c, .45), 3.4) for a in (-16, 0, 16)]
        piece(p, soft([(-24, -240), (24, -240), (18, -300), (-18, -300)], 5), c, 4); piece(p, spline([(-26, -300), (-20, -330), (0, -346), (20, -330), (26, -300)], True), light(c, .08), 4); p.ell(0, -352, 8, None, c, INK, 4)
        piece(p, spline([(28, -220), (62, -226), (84, -208), (90, -186), (78, -184), (68, -200), (32, -194)], True), c, 4); p.curve([(84, -206), (98, -208), (102, -220)], None, INK, 5); p.ell(60, -216, 4, None, WHITE, INK, 2.5)          # the fish mouth
        sw = 5 * math.sin(t * 1.6); p.line([(-16, -292), (-64, -296 + sw)], INK, 15); p.line([(-64, -296 + sw), (-78, -130 + sw)], INK, 15); p.line([(-16, -292), (-64, -296 + sw)], c, 7); p.line([(-64, -296 + sw), (-78, -130 + sw)], c, 7); p.ell(-78, -122 + sw, 11, None, c, INK, 4)
        u = (t * .8) % 1; p.ell(88, -180 + 176 * u * u, 4.5, 8, (150, 214, 250), INK, 2.4, a=1 if u < .93 else 0)
def litfass(p, x, y, s=1.0, t=0.0, k=0):
    with p.at(x, y, s):
        piece(p, soft([(-84, 0), (84, 0), (84, -46), (-84, -46)], 5), (150, 146, 150), 4.4); B = soft([(-78, -46), (78, -46), (78, -420), (-78, -420)], 3); piece(p, B, (236, 228, 210), 4.4)
        with inside(p, B):
            P = [((240, 90, 80), "TECHNO", "FR-MO"), ((70, 150, 190), "FLOHMARKT", "SONNTAG"), ((250, 196, 70), "ZIMMER", "GESUCHT!"), ((90, 170, 110), "CHOR", "KEINER HÖRT ZU"), ((180, 110, 200), "YOGA", "FÜR HUNDE")]
            for i in range(4):
                c, a, b = P[(i + k) % 5]; x0, y0 = (-80, -412) if i == 0 else (6, -396) if i == 1 else (-70, -232) if i == 2 else (20, -214); w = 82 if i % 2 == 0 else 76; h = 168; p.rr(x0, y0, x0 + w, y0 + h, 0, c, dark(c, .5), 3); p.text(x0 + w / 2, y0 + 40, a, 26, WHITE, max_w=w - 12); p.text(x0 + w / 2, y0 + 70, b, 18, INK, max_w=w - 12); p.ell(x0 + w / 2, y0 + 118, 24, None, light(c, .45), dark(c, .4), 3)
            p.rr(40, -420, 80, -46, 0, (20, 10, 40), None, a=.22); p.rr(-78, -420, -64, -46, 0, WHITE, None, a=.3)
        [piece(p, spline([(q - 8, -444), (q - 7, -462), (q, -472), (q + 7, -462), (q + 8, -444)], True), (64, 108, 96), 3) for q in (-78, -52, -26, 0, 26, 52, 78)]          # the little crown of the old columns
        piece(p, soft([(-92, -420), (92, -420), (84, -446), (-84, -446)], 5), (60, 104, 92), 4.4); pass
def paperera(p, x, y, s=1.0, t=0.0, k=0):
    c = (240, 106, 34); T = [("IMMER", "REIN DAMIT."), ("ICH BIN", "GANZ VOLL."), ("GIB'S MIR.", "BITTE."), ("KOMM,", "WIRF EIN.")][k % 4]
    with p.at(x, y, s):
        p.line([(0, 0), (0, -250)], INK, 17); p.line([(0, 0), (0, -250)], (150, 152, 160), 9)
        [p.path(q, a, INK, 3.6) for q, a in ((spline([(-34, -236), (-26, -262), (-6, -256), (-10, -232)], True), (230, 230, 236)), (soft([(6, -232), (12, -272), (34, -268), (30, -232)], 3), (246, 244, 238)))]; p.rr(12, -262, 34, -250, 0, (120, 80, 60), None)          # rubbish on top
        piece(p, spline([(-48, -96), (-50, -180), (-44, -226), (-22, -242), (22, -242), (44, -226), (50, -180), (48, -96), (0, -92)], True), c, 4.4); p.path(spline([(-30, -214), (0, -224), (30, -214), (26, -204), (0, -210), (-26, -204)], True), (70, 30, 24), INK, 3.4); p.rr(-52, -106, 52, -92, 4, dark(c, .2), INK, 4)
        p.text(0, -172, T[0], 24, WHITE, max_w=84); p.text(0, -146, T[1], 24, WHITE, max_w=84); p.ell(0, -120, 3.5, None, dark(c, .5), None)
def rotol(p, x, y, s=1.0, t=0.0, txt="Sonnenallee", num="34-31", dx=1):
    """Street sign as in the photo: white enamel in a grey frame, narrow letters, the little house-number tag under it."""
    w = max(130, 30 + 17 * len(txt))
    with p.at(x, y, s):
        p.line([(0, 0), (0, -470)], INK, 17); p.line([(0, 0), (0, -470)], (126, 130, 138), 9); p.ell(0, -474, 10, None, (126, 130, 138), INK, 4); x0, x1 = (8, 8 + w) if dx > 0 else (-8 - w, -8)
        piece(p, soft([(x0, -462), (x1, -462), (x1, -404), (x0, -404)], 10), (132, 134, 140), 4.4); p.rr(x0 + 7, -455, x1 - 7, -411, 5, (246, 246, 240), INK, 2.6); p.text((x0 + x1) / 2, -433, txt, 36, INK, max_w=w - 26); m = (x0 + x1) / 2; piece(p, soft([(m - 34, -404), (m + 34, -404), (m + 30, -380), (m - 30, -380)], 5), (132, 134, 140), 3.6, 0); p.rr(m - 27, -402, m + 27, -385, 3, (246, 246, 240), None); p.text(m, -393, num, 17, INK, max_w=50)
def fanal(p, x, y, s=1.0, t=0.0, on=True, dx=-1):
    c = (62, 104, 92)
    with p.at(x, y, s, sx=dx):
        piece(p, soft([(-17, 0), (17, 0), (13, -96), (-13, -96)], 4), c, 4); p.line([(0, -96), (0, -560)], INK, 19); p.line([(0, -96), (0, -560)], c, 11); [p.rr(-13, a, 13, a + 10, 3, light(c, .15), INK, 3) for a in (-180, -330, -500)]
        h = [(0, -556), (4, -612), (40, -640), (78, -618), (82, -586)]; p.curve(h, None, INK, 17); p.curve(h, None, c, 9); p.curve([(4, -540), (30, -566), (34, -600)], None, INK, 7)
        piece(p, spline([(66, -586), (98, -586), (106, -562), (128, -540), (36, -540), (58, -562)], True), c, 4.2); p.path(spline([(46, -538), (118, -538), (108, -506), (82, -494), (56, -506)], True), (255, 236, 170) if on else (226, 232, 236), INK, 4.2); on and p.glow(82, -510, 210, (255, 214, 130), .75)
def parada(p, x, y, s=1.0, t=0.0):
    with p.at(x, y, s):
        piece(p, soft([(-44, 0), (44, 0), (44, -430), (-44, -430)], 4), YB, 4.4); p.rr(-34, -420, 34, -12, 3, (236, 236, 232), INK, 3); p.ell(0, -382, 29, None, (40, 140, 84), INK, 3.4); p.ell(0, -382, 23, None, YEL, None); p.text(0, -381, "H", 36, (30, 120, 70)); p.text(0, -334, "100", 24, INK); p.text(0, -310, "200", 24, INK); [p.line([(-24, -286 + 13 * i), (24 - 9 * (i % 3), -286 + 13 * i)], (150, 150, 156), 3.4) for i in range(13)]; p.rr(-34, -106, 34, -12, 2, (222, 222, 218), INK, 3)
def bus(p, x, y, s=1.0, t=0.0, line="100", to="ZOO", driver=None):
    """The yellow double-decker seen from the front (photo: line 100)."""
    with p.at(x, y - 2 * abs(math.sin(t * 9)), s):
        [p.rr(sd * 104 - 20, -40, sd * 104 + 20, 6, 8, (30, 28, 36), INK, 4) for sd in (-1, 1)]; B = soft([(-142, -18), (142, -18), (142, -560), (-142, -560)], 16); piece(p, B, YB, 5)
        p.path(soft([(-138, -556), (138, -556), (138, -144), (-138, -144)], 14), (30, 30, 40), None); p.path(soft([(-128, -546), (128, -546), (128, -424), (-128, -424)], 12), grad(-548, -424, (150, 190, 214), (70, 92, 118)), INK, 4.6); p.line([(-130, -448), (130, -448)], INK, 10); p.line([(-130, -448), (130, -448)], YEL, 5); p.line([(0, -448), (0, -424)], YEL, 5)          # upstairs, front seats
        from .caricatura import head, cast
        for i, n in enumerate(("oma", "tourist")):
            with p.at(-62 + 124 * i, -470, .52): [head(p, dict(head=(0, 0), ha=0), cast(n), yaw=14 * math.sin(t + i), layer_=l, t=t + i, face="smile" if i == 0 else "open") for l in ("behind", "front")]
        p.rr(-132, -452, 132, -424, 0, (70, 92, 118), None, a=.0); p.rr(-132, -416, 132, -362, 4, (22, 22, 28), INK, 4); p.text(-84, -389, line, 46, (255, 214, 60)); p.text(38, -389, to, 38, (255, 214, 60), max_w=150)
        p.path(soft([(-128, -354), (128, -354), (128, -156), (-128, -156)], 14), grad(-354, -150, (136, 176, 200), (52, 70, 96)), INK, 4.6)
        with p.at(52, -210, .62): [head(p, dict(head=(0, 0), ha=0), cast(driver or "inspector"), yaw=-10, layer_=l, t=t, face="bored") for l in ("behind", "front")]
        p.ell(52, -150, 46, 20, None, INK, 8); p.rr(-142, -150, 142, -18, 6, YB, None); p.rr(-142, -44, 142, -18, 4, (70, 72, 82), INK, 4); p.line([(0, -354), (0, -150)], INK, 5); [(piece(p, soft([(sd * 84, -118), (sd * 134, -126), (sd * 134, -84), (sd * 92, -82)], 6), (250, 250, 236), 3.6, 0), p.glow(sd * 112, -104, 120, (255, 244, 200), .5), piece(p, soft([(sd * 146, -380), (sd * 176, -380), (sd * 176, -300), (sd * 146, -300)], 6), (44, 44, 54), 4)) for sd in (-1, 1)]
        p.rr(-44, -42, 44, -21, 3, WHITE, INK, 3); p.text(0, -31, "B·BÄ 30", 18, INK); p.rr(-142, -562, 142, -18, 16, None, INK, 5)
def tubs(p, x, y, s=1.0, t=0.0, c=(238, 92, 160), w=900, h=430):
    """The pink pipes that carry ground water over the street."""
    Q = [(0, 0), (0, -h), (w * .36, -h), (w * .36, -h + 90), (w * .58, -h + 90), (w * .58, -h), (w, -h), (w, 0)]
    with p.at(x, y, s):
        d = skia.Path(); d.moveTo(*Q[0]); [d.lineTo(*q) for q in Q[1:]]; r = skia.Path(); skia.Paint(PathEffect=skia.CornerPathEffect.Make(34)).getFillPath(d, r); p.path(r, None, INK, 46); p.path(r, None, c, 36); q = skia.Path(r); q.offset(-7, -8); p.path(q, None, light(c, .6), 7, a=.8); q = skia.Path(r); q.offset(9, 10); p.path(q, None, dark(c, .3), 7, a=.7)
        for a, b, v in ((0, -70, 1), (0, -h + 80, 1), (w * .18, -h, 0), (w * .47, -h + 90, 0), (w * .78, -h, 0), (w, -h + 80, 1), (w, -70, 1)): brida(p, a, b, v, c)
def brida(p, a, b, v, c):
    """Two bolted rings that join two lengths of pink pipe (v = on a vertical length)."""
    for sd in (-1, 1): X, Y = (30, 6) if v else (6, 30); ox, oy = (0, sd * 7) if v else (sd * 7, 0); p.rr(a - X + ox, b - Y + oy, a + X + ox, b + Y + oy, 3, light(c, .16), INK, 4)
    [p.ell(a + (k if v else 0), b + (0 if v else k), 2.6, None, INK, None) for k in (-20, 0, 20)]
def mur(p, x, y, s=1.0, t=0.0, w=620, k=0):
    """Segments of the Wall with the round pipe on top and something painted on it (our own pictures, not the famous ones)."""
    with p.at(x, y, s):
        n = max(2, round(w / 130)); C = [(250, 120, 90), (90, 180, 200), (250, 200, 80), (150, 110, 210), (110, 190, 120)]
        D = skia.Path().addRect(skia.Rect.MakeLTRB(0, -330, w, 0)); p.path(D, (190, 186, 184), INK, 9)
        with inside(p, D):
            p.rr(0, -330, w, 0, 0, grad(-330, 0, C[k % 5], C[(k + 1) % 5]), None); r = R(k); [p.ell(w * r.random(), -330 * r.random(), 40 + 80 * r.random(), None, C[(k + 2 + j) % 5], None, a=.55) for j in range(9)]
            m = k % 3
            if m == 0: [(p.ell(w * (i + .5) / n, -170, 50, None, WHITE, INK, 6), p.ell(w * (i + .5) / n + 14 * math.sin(t + i), -166, 20, None, INK, None)) for i in range(n)]
            elif m == 1: [p.curve([(w * i / 20, -165 + 90 * math.sin(i * .9 + j * .5)) for i in range(21)], None, C[j], 20) for j in range(5)]
            else: p.text(w / 2, -170, "WIR BLEIBEN WACH", 90, WHITE, max_w=w - 50, outline=INK) if False else p.text(w / 2, -170, "WIR BLEIBEN WACH", 90, WHITE, max_w=w - 50)
            [p.line([(w * i / n, -330), (w * i / n, 0)], INK, 5, .7) for i in range(1, n)]; [p.path(spline([(w * r.random() + a, -20 - 40 * r.random() + b) for a, b in ((0, 0), (26, -14), (40, 6), (10, 16))], True), (176, 170, 170), None) for _ in range(6)]; p.rr(0, -40, w, 0, 0, (40, 24, 60), None, a=.25)
        q = soft([(-8, -322), (w + 8, -322), (w + 8, -366), (-8, -366)], 22); piece(p, q, (206, 202, 200), 4.6)
def caixa_gris(p, x, y, s=1.0, t=0.0, k=0):
    with p.at(x, y, s):
        B = soft([(-92, 0), (92, 0), (92, -190), (-92, -190)], 4); piece(p, B, (168, 170, 166), 4.4); p.rr(-100, -206, 100, -186, 4, (140, 142, 140), INK, 4); p.line([(0, -184), (0, -4)], INK, 4); r = R(k + 3)
        with inside(p, B):
            for i in range(12): c = [(250, 90, 120), (90, 200, 210), (255, 206, 60), (240, 240, 236), (130, 90, 220), (80, 190, 120)][i % 6]; a, b = -84 + 160 * r.random(), -172 + 140 * r.random(); z = 9 + 14 * r.random(); (p.ell(a, b, z, None, c, dark(c, .5), 3) if i % 3 == 0 else p.rr(a - z * 1.3, b - z * .7, a + z * 1.3, b + z * .7, 3, c, dark(c, .5), 3))
            p.curve([(-70, -50), (-50, -110), (-34, -46), (-14, -104), (4, -50), (30, -100), (44, -44), (70, -96)], None, (30, 26, 40), 9)
def obra(p, x, y, s=1.0, t=0.0):
    with p.at(x, y, s):
        [(p.line([(a, -4), (a, -210)], INK, 15), p.line([(a, -4), (a, -210)], (230, 60, 50), 8), p.rr(a - 34, -14, a + 34, 0, 4, (50, 48, 58), INK, 4)) for a in (-120, 120)]
        for b in (-196, -104):
            D = soft([(-150, b), (150, b), (150, b + 46), (-150, b + 46)], 5); p.path(D, WHITE, INK, 8)
            with inside(p, D): [p.poly([(-170 + 62 * i, b + 46), (-142 + 62 * i, b + 46), (-116 + 62 * i, b), (-144 + 62 * i, b)], (226, 50, 44), None) for i in range(6)]
            p.path(D, None, INK, 4.4)
        for a in (-120, 120): f = math.sin(t * 7 + a) > 0; p.ell(a, -232, 21, None, (255, 180, 50) if f else (200, 120, 40), INK, 4.4); f and p.glow(a, -232, 120, (255, 180, 50), .8)
def bici(p, x, y, s=1.0, t=0.0, c=(70, 120, 200)):
    with p.at(x, y, s):
        p.curve([(-34, 0), (-34, -96), (-20, -112), (30, -112), (44, -96), (44, 0)], None, INK, 15); p.curve([(-34, 0), (-34, -96), (-20, -112), (30, -112), (44, -96), (44, 0)], None, (140, 144, 152), 8)          # the stand
        for a in (-92, 92): p.ell(a, -62, 58, None, None, INK, 13); p.ell(a, -62, 58, None, None, (70, 68, 80), 6); [p.line([(a, -62), (a + 54 * math.cos(q * .63), -62 + 54 * math.sin(q * .63))], (190, 192, 200), 2) for q in range(10)]; p.ell(a, -62, 8, None, (190, 192, 200), INK, 3)
        F = [[(-92, -62), (-36, -140), (-8, -62), (-92, -62)], [(-36, -140), (56, -146), (-8, -62)], [(92, -62), (52, -172)]]; [p.line(q, INK, 15) for q in F]; [p.line(q, c, 8) for q in F]; p.line([(-36, -140), (-42, -168)], INK, 9); piece(p, spline([(-72, -172), (-40, -182), (-16, -172), (-40, -164)], True), (40, 36, 46), 3.4); p.curve([(52, -172), (46, -190), (20, -190)], None, INK, 10); p.ell(-8, -62, 14, None, (190, 192, 200), INK, 4)
        piece(p, soft([(44, -190), (104, -190), (96, -148), (50, -148)], 5), (176, 126, 80), 3.8); [p.line([(54 + 12 * i, -186), (56 + 11 * i, -152)], (110, 74, 50), 3) for i in range(4)]; p.curve([(-20, -100), (-38, -70), (-20, -48), (0, -70)], None, INK, 11); p.curve([(-20, -100), (-38, -70), (-20, -48), (0, -70)], None, (250, 90, 60), 5)
def achteck(p, x, y, s=1.0, t=0.0):
    """Café Achteck, the green eight-sided iron toilet (photos: Alt-Tegel, Chamissoplatz, Unionstraße): plain panels with a small medallion, a band of cast-iron lattice you can see through, flat roof, little lantern on top, a screen before the door."""
    G = (52, 158, 88); D = dark(G, .28); L_ = light(G, .16)
    with p.at(x, y, s):
        p.ell(20, 2, 250, 14, (16, 12, 40), None, a=.3); piece(p, soft([(176, -6), (252, -6), (252, -292), (176, -292)], 4), D, 5); [p.line([(214, -286), (214, -12)], dark(G, .45), 3)]; [p.path(spline([(x_ - 9, -292), (x_, -312), (x_ + 9, -292)], False), D, INK, 3) for x_ in (186, 204, 222, 240)]
        for x0, x1, c in ((-196, -92, D), (-92, 92, G), (92, 196, dark(G, .14))):
            k = (x1 - x0); p.poly([(x0, -4 if x0 > -190 else -14), (x1, -4 if x1 < 190 else -14), (x1, -412), (x0, -412)], c, INK, 5); n = 2 if k > 120 else 1
            for q in range(n):
                a, b = x0 + 12 + q * k / n * .98, x0 + (q + 1) * k / n - 8; p.rr(a, -286, b, -26, 3, light(c, .07), INK, 3.2); p.rr(a + 9, -276, b - 9, -36, 2, None, dark(c, .25), 3); m = (a + b) / 2; p.ell(m, -160, 11, 24, light(c, .22), dark(c, .35), 3); p.ell(m, -160, 4, 11, dark(c, .2), None)
            p.rr(x0 + 4, -400, x1 - 4, -304, 0, (44, 58, 62), None)          # the lattice
            w_ = k / (3 if k > 120 else 2)
            for q in range(3 if k > 120 else 2): a, m, b = x0 + q * w_ + 3, x0 + (q + .5) * w_, x0 + (q + 1) * w_ - 3; [p.line(z, L_, 6) for z in ([(a, -400), (b, -304)], [(a, -304), (b, -400)])]; p.ell(m, -352, w_ * .24, 20, None, L_, 5); p.ell(m, -352, 6, None, L_, None)
            p.rr(x0, -308, x1, -292, 2, L_, INK, 3.4); p.rr(x0, -412, x1, -396, 2, L_, INK, 3.4)
        [p.path(spline([(q - 15, -412), (q, -386), (q + 15, -412)], False), D, INK, 3) for q in range(-180, 190, 30)]
        piece(p, poly([(-226, -412), (226, -412), (150, -470), (-150, -470)]), (126, 142, 138), 5); [p.line([(a, -412), (b, -470)], INK, 3, .6) for a, b in ((-96, -64), (96, 64))]; [p.ell(q, -420, 7, None, G, INK, 2.6) for q in range(-210, 220, 42)]
        piece(p, poly([(-62, -470), (62, -470), (54, -516), (-54, -516)]), G, 4.6); [p.rr(q - 9, -510, q + 9, -476, 7, (44, 58, 62), INK, 2.6) for q in (-32, 0, 32)]; piece(p, spline([(-84, -514), (-40, -538), (0, -562), (40, -538), (84, -514), (0, -508)], True), (126, 142, 138), 4.6, 0); p.ell(0, -566, 9, 13, G, INK, 3.4)

def trabi(p, x, y, s=1.0, t=0.0, c=(150, 206, 214), exp=None):
    """Trabant 601 from the side, nose to the right (photo): thin pillars, pale roof, round lamp in a fat wing, little tail fins."""
    wob = 2.2 * math.sin(t * 26)
    u = (t * .9) % 1; [p.ell(-246 - 70 * ((u + i / 4) % 1), -38 - 34 * ((u + i / 4) % 1), 9 + 24 * ((u + i / 4) % 1), None, (196, 200, 214), None, a=.55 * (1 - (u + i / 4) % 1)) for i in range(4)]
    with p.at(x, y, s):
        p.ell(0, 2, 236, 12, (20, 16, 40), None, a=.3)
        with p.at(0, wob * .6):
            GL = grad(-250, -150, (196, 224, 236), (112, 146, 176))
            piece(p, soft([(-150, -150), (-122, -252), (62, -256), (118, -150)], 14), light(c, .1), 4.6)
            p.path(soft([(-136, -152), (-112, -238), (-40, -240), (-40, -152)], 8), GL, INK, 3.6); p.path(soft([(-28, -152), (-28, -240), (54, -240), (98, -152)], 8), GL, INK, 3.6); p.line([(30, -240), (40, -152)], INK, 3)
            from .caricatura import head, cast
            with p.at(6, -186, .44): [head(p, dict(head=(0, 0), ha=0), cast(exp or "oma"), yaw=36, layer_=l, t=t, face="smile") for l in ("behind", "front")]
            p.line([(44, -160), (66, -196)], INK, 6)
            piece(p, spline([(-130, -244), (-118, -260), (58, -264), (78, -250), (58, -243), (-118, -240)], True), (246, 242, 230), 4.2, 0)
            p.line([(70, -262), (28, -330)], INK, 2.6)
            piece(p, spline([(-226, -62), (-232, -128), (-240, -160), (-214, -160), (-150, -154), (110, -154), (170, -146), (214, -130), (226, -100), (222, -58), (-60, -44)], True), c, 4.8)
            p.path(poly([(-218, -112), (196, -112), (204, -62), (-214, -62)]), light(c, .12), None, a=.55); p.line([(-226, -116), (150, -116)], (246, 246, 240), 5)
            p.line([(-34, -152), (-36, -58)], INK, 3.4); p.line([(94, -152), (104, -112), (96, -62)], INK, 3.4); p.rr(-26, -142, 2, -134, 3, (224, 226, 232), INK, 2.6)
            p.rr(84, -176, 104, -158, 4, (40, 38, 48), INK, 2.6); p.rr(-238, -134, -226, -96, 4, (226, 60, 50), INK, 3); p.rr(206, -92, 224, -80, 3, (246, 150, 40), INK, 2.6)
            p.ell(208, -122, 15, 21, (214, 216, 224), INK, 4); p.ell(212, -122, 9, 15, (255, 248, 210), None); p.glow(218, -122, 74, (255, 244, 196), .5)
            [p.path(spline([(a - 52, -46), (a - 46, -86), (a, -104), (a + 46, -86), (a + 52, -46)], False), (40, 36, 48), INK, 4) for a in (-148, 146)]
            piece(p, soft([(-246, -64), (-216, -66), (-216, -44), (-246, -46)], 7), (214, 216, 224), 3.6, 0); piece(p, soft([(206, -66), (246, -64), (246, -46), (206, -44)], 7), (214, 216, 224), 3.6, 0); p.rr(-96, -60, 92, -46, 3, light(c, .35), INK, 3)
        for a in (-148, 146):
            p.ell(a, -36, 37, None, (34, 32, 42), INK, 4); p.ell(a, -36, 21, None, (222, 220, 210), INK, 3.2); p.ell(a, -36, 8, None, (60, 58, 70), INK, 2.4)
            [p.ell(a + 14 * math.cos(t * 7 + k * 1.57), -36 + 14 * math.sin(t * 7 + k * 1.57), 2.6, None, (70, 68, 80), None) for k in range(4)]

@functools.lru_cache(12)
def voravia(dk, wet=True):
    """The Berlin pavement, 1080 x 700, same call as decor.cobbles: a strip of tiny mosaic stones along the house, the path of big granite slabs, mosaic again, granite kerb, cobbled road."""
    c = mix((92, 86, 120), (190, 184, 184), dk)
    def d(p):
        r = R(5); p.rr(0, 0, W, 700, 0, dark(c, .35), None); p.rr(0, 0, W, 20, 0, dark(c, .1), dark(c, .55), 4)
        def small(y0, y1, z):          # mosaic: every stone its own grey, laid in little arcs
            y = y0; j = 0
            while y < y1:
                x = -z * r.random(); h = z * .62
                while x < W: w = z * (.8 + .4 * r.random()); q = mix(dark(c, .30), light(c, .12), r.random()); p.rr(x + 1.5, y + 1.2 + 2.5 * math.sin(x * .03 + j), x + w - 1.5, y + h + 2.5 * math.sin(x * .03 + j), 3, q, None); x += w
                y += h; j += 1; z *= 1.03
        small(22, 96, 16); y = 98; V = lambda x, yy: 540 + (x - 540) * (.62 + yy / 560)          # the joints run away from us
        for j, h in enumerate((92, 122, 150)):          # the slabs: big, worn, never the same width
            x = -420 - 150 * (j % 2); w0 = 262
            while x < W + 420:
                w = w0 * (.82 + .4 * r.random()); q = mix(c, light(c, .22), .25 + .7 * r.random()); q = mix(q, (150, 120, 130), .10 * r.random()); D = soft([(V(x + 4, y + 3), y + 3), (V(x + w - 3, y + 3), y + 4), (V(x + w - 4, y + h - 3), y + h - 3), (V(x + 3, y + h - 3), y + h - 4)], 9); p.path(D, q, dark(c, .58), 4)
                with inside(p, D): [p.ell(V(x + w * r.random(), y + h / 2), y + h * r.random(), 1.2 + 1.8 * r.random(), None, dark(q, .35) if r.random() < .6 else light(q, .6), None) for _ in range(int(w * h / 420))]; p.line([(V(x + 10, y), y + 8), (V(x + w - 14, y), y + 8)], light(q, .5), 4, .55)
                x += w
            y += h
        small(y + 2, y + 62, 24); y += 64; p.rr(0, y, W, y + 40, 0, light(c, .16), dark(c, .6), 5); [p.line([(x, y), (x, y + 40)], dark(c, .5), 4) for x in range(120, W, 290)]; p.rr(0, y + 40, W, y + 52, 0, dark(c, .6), None); y += 50; small(y, 700, 46)
        for k in range(12): x, yy = W * r.random(), 30 + 620 * r.random(); q = [(214, 140, 60), (190, 90, 60), (150, 150, 80)][k % 3]; p.path(spline([(x, yy), (x + 11, yy - 7), (x + 24, yy + 1), (x + 11, yy + 7)], True), mix(q, c, .25), None, a=.85)
        p.ell(520, 76, 14, 8, (214, 170, 70), dark(c, .6), 3); p.line([(514, 76), (526, 76)], (120, 80, 30), 2.4)          # the crown cap between the stones
        if wet:
            for x, yy, a, b in ((210, 180, 150, 20), (840, 330, 190, 28)): q = spline([(x - a, yy), (x - a * .4, yy - b), (x + a * .5, yy - b * .8), (x + a, yy + b * .1), (x + a * .3, yy + b), (x - a * .6, yy + b * .8)], True); p.path(q, mix((54, 56, 104), (160, 196, 222), dk), None, a=.6); p.path(q, None, light(c, .2), 3, a=.5)
    return layer(W, 700, d)

def _paret(p, k, X, m, c, day):
    """What is on the windowless side wall: a ghost advert or a giant painting. Our own pictures, never the famous real ones."""
    q = lambda a: mix(mix(a, (40, 30, 80), .55), a, day); w = W - X; o = ol(q((120, 90, 100)))
    if k % 5 in (0, 3): a, b = (("KOHLEN", "& KARTOFFELN"), ("SEIFE", "SEIT 1904"))[k % 5 == 3]; p.text(m, 250, a, 92, dark(c, .25), max_w=w - 50); p.text(m, 330, b, 60, dark(c, .25), max_w=w - 50)
    elif k % 5 == 1:          # a pigeon with a crown, four floors high
        B = spline([(m - 120, 470), (m - 126, 330), (m - 70, 230), (m - 60, 130), (m, 84), (m + 64, 130), (m + 60, 230), (m + 120, 350), (m + 118, 470)], True); p.path(B, q((120, 140, 190)), o, 7); p.path(spline([(m - 66, 214), (m, 246), (m + 62, 214), (m + 74, 276), (m, 316), (m - 78, 276)], True), q((90, 190, 150)), None); p.ell(m + 14, 140, 22, None, q((250, 140, 60)), o, 5); p.ell(m + 14, 140, 9, None, o, None); p.path(poly([(m + 58, 136), (m + 112, 160), (m + 56, 172)]), q((240, 200, 120)), o, 5); p.path(poly([(m - 56, 92), (m - 62, 22), (m - 24, 58), (m + 2, 8), (m + 26, 58), (m + 62, 22), (m + 56, 92)]), q((250, 204, 70)), o, 6); [p.curve([(m - 80 + 50 * j, 380), (m - 60 + 50 * j, 412), (m - 40 + 50 * j, 380)], None, q((90, 106, 160)), 6) for j in range(4)]
    elif k % 5 == 2:          # two hands that hold a flower pot
        p.rr(X + 8, 30, W, 500, 0, q((240, 130, 110)), None); p.ell(m, 210, 118, None, q((252, 214, 110)), None); p.path(poly([(m - 56, 300), (m + 56, 300), (m + 40, 400), (m - 40, 400)]), q((250, 246, 236)), o, 6); [p.path(spline([(m, 300), (m + a * .5 - 18, 220), (m + a, 120 + abs(a) * .5), (m + a * .5 + 18, 230)], True), q((60, 150, 110)), o, 5) for a in (-90, -46, 0, 46, 90)]; [p.path(spline([(m + sd * 130, 500), (m + sd * 120, 400), (m + sd * 66, 356), (m + sd * 20, 404), (m + sd * 50, 450), (m + sd * 56, 500)], True), q((186, 120, 90) if sd < 0 else (250, 206, 176)), o, 6) for sd in (-1, 1)]
    else:          # ivy that climbs up
        r = R(k); [p.ell(X + w * (.5 + (r.random() - .5) * (1 - j / 300)), 880 - 860 * (j / 230), 14 + 16 * r.random(), None, q(mix((70, 130, 80), (150, 180, 90), r.random())), None) for j in range(230)]
@functools.lru_cache(8)
def facana(day=1.0, k=0):
    """Gründerzeit street front, 1080 x 1240: stucco, pediments, a double row of balconies with plants, washing and a satellite dish; plain rendered neighbour with the pale ghost of an old advert."""
    C = [(226, 190, 128), (206, 196, 176), (214, 150, 124), (170, 184, 168), (222, 206, 160)]; c = mix((90, 74, 112), C[k % 5], day); c2 = mix((74, 66, 104), C[(k + 1) % 5], day)
    def d(p):
        r = R(k * 7 + 2); X = 700 if k % 2 else 760
        def win(x, y, w, h, ped=0, lit=False):
            o = ol(c); p.rr(x - 15, y - 12, x + w + 15, y + h + 12, 2, light(c, .30), o, 4); (p.poly([(x - 26, y - 14), (x + w / 2, y - 52), (x + w + 26, y - 14)], light(c, .36), o, 4) if ped == 1 else p.path(spline([(x - 24, y - 14), (x + w / 2, y - 48), (x + w + 24, y - 14)], False), light(c, .36), o, 4) if ped == 2 else p.rr(x - 24, y - 26, x + w + 24, y - 12, 2, light(c, .36), o, 4))
            g = mix((52, 48, 86), (128, 162, 182), day); p.rr(x, y, x + w, y + h, 1, (255, 214, 130) if lit else g, o, 5); lit or p.poly([(x + 8, y + h - 8), (x + w * .5, y + 8), (x + w * .7, y + 8), (x + w * .3, y + h - 8)], WHITE, None, a=.16); [p.line(q, (246, 242, 232), 7) for q in ([(x + w / 2, y), (x + w / 2, y + h)], [(x, y + h * .32), (x + w, y + h * .32)])]; p.rr(x - 22, y + h + 8, x + w + 22, y + h + 20, 2, light(c, .2), o, 4)
        p.rr(0, 0, X, 1240, 0, grad(0, 1240, light(c, .08), dark(c, .12)), None); [p.line([(0, y), (X, y)], dark(c, .22), 3.4) for y in range(900, 1240, 44)]; [p.line([(a + (44 if j % 2 else 0), 900 + 44 * j), (a + (44 if j % 2 else 0), 944 + 44 * j)], dark(c, .22), 3.4) for j in range(8) for a in range(40, X, 130)]
        for y, h in ((-20, 26), (292, 22), (590, 22), (880, 34)): p.rr(0, y, X + 6, y + h, 0, light(c, .25), ol(c), 4); [p.rr(a, y + h, a + 15, y + h + 12, 1, light(c, .12), ol(c), 2.6) for a in range(6, X, 34)] if h > 24 else None
        nx = (X - 60) // 205
        for j, y in enumerate((74, 380, 676)):
            for i in range(nx):
                x = 40 + (X - 40) / nx * i + ((X - 40) / nx - 148) / 2; bal = i in ((1,) if nx < 4 else (1, 2)) and j > 0; win(x, y, 108, 168, (1, 2, 0)[(i + j) % 2 if j < 2 else 2], day < .5 and r.random() < .45)
                if bal:
                    o = INK; p.rr(x - 40, y + 168, x + 148, y + 184, 2, light(c, .2), ol(c), 4); [p.line([(x - 34 + 14 * q, y + 104), (x - 34 + 14 * q, y + 168)], o, 4) for q in range(14)]; p.line([(x - 38, y + 104), (x + 146, y + 104)], o, 8); [p.ell(x - 26 + 160 * r.random(), y + 100 - 14 * r.random(), 11, None, [(236, 90, 110), (110, 170, 100), (90, 150, 90), (250, 200, 80)][q % 4], (60, 100, 70), 2.4) for q in range(12)]
                    if (i + j) % 2: p.ell(x + 166, y + 70, 26, 30, (226, 226, 230), INK, 4); p.line([(x + 166, y + 70), (x + 186, y + 58)], INK, 4)          # satellite dish
        p.ell(40, 1010, 1, None, c, None); p.rr(X - 96, 946, X - 46, 988, 4, (36, 74, 150), WHITE, 4); p.text(X - 71, 967, str(14 + k * 9), 30, WHITE)          # blue enamel house number
        x0 = X - 290; o = ol(c); w_ = mix((60, 44, 70), [(104, 66, 50), (60, 96, 84), (110, 50, 54)][k % 3], day)          # the gateway: two heavy wings, arched light above, bell plate
        p.path(soft([(x0 - 18, 1242), (x0 - 18, 1000), (x0 + 20, 944), (x0 + 130, 944), (x0 + 168, 1000), (x0 + 168, 1242)], 40), light(c, .3), o, 5); p.path(soft([(x0, 1244), (x0, 1010), (x0 + 28, 962), (x0 + 122, 962), (x0 + 150, 1010), (x0 + 150, 1244)], 34), w_, o, 5); p.path(spline([(x0 + 14, 1030), (x0 + 30, 980), (x0 + 75, 970), (x0 + 120, 980), (x0 + 136, 1030)], True), mix((255, 214, 130), (128, 162, 182), day), o, 4); [p.line([(x0 + 75, 1028), (x0 + 75 + b, 976)], o, 3.4) for b in (-46, 0, 46)]
        p.line([(x0 + 75, 1034), (x0 + 75, 1240)], o, 4.4); [p.rr(x0 + b, h0, x0 + b + 46, h1, 3, light(w_, .12), o, 3.4) for b in (16, 88) for h0, h1 in ((1050, 1128), (1142, 1222))]; p.ell(x0 + 84, 1136, 5, None, (230, 190, 90), o, 2.4); p.rr(x0 + 182, 1060, x0 + 208, 1124, 3, (206, 206, 212), o, 3); [p.ell(x0 + 190 + 10 * (b % 2), 1070 + 11 * (b // 2), 2.4, None, (70, 66, 84), None) for b in range(10)]
        g = mix((52, 50, 76), (150, 154, 160), day); p.rr(36, 966, 330, 1242, 4, g, o, 5); [p.line([(36, y), (330, y)], dark(g, .22), 3.4) for y in range(984, 1240, 20)]; p.rr(26, 936, 340, 976, 4, [(70, 110, 100), (150, 60, 60), (60, 80, 130), (190, 130, 60), (90, 70, 110)][k % 5] if day > .5 else (56, 48, 86), o, 5); p.text(183, 957, ["SCHUSTER", "VIDEOTHEK", "CAFÉ ZU", "FAHRRÄDER", "BLUMEN"][k % 5], 30, (250, 240, 214), max_w=270, a=1 if day > .5 else .7)          # a shop with its shutter down
        from . import decor
        p.rr(X, -20, W, 1240, 0, grad(0, 1240, c2, dark(c2, .18)), ol(c2), 6); decor.stains(p, X, 0, W, 1240, c2, 12, k); m = (X + W) / 2; _paret(p, k, X, m, c2, day); [p.rr(m - 40, y, m + 40, y + 96, 1, (255, 214, 130) if y == 560 and day < .5 else mix((52, 48, 86), (128, 162, 182), day), INK, 5) for y in (560, 800)]
        for a, b, s_, q in ((120, 1110, 1.0, 1), (250, 1160, .7, 4), (X + 120, 1090, 1.1, 2)): decor.tag(p, a, b, s_, [(236, 70, 120), (60, 160, 210), (40, 36, 60), (250, 190, 50), (110, 200, 110)][(q + k) % 5], q + k, .85)
        decor.stickers(p, 340, 1040, X - 300, 1190, 6, k, c)
    return layer(W, 1240, d)

THINGS = dict(pumpe=pumpe, litfass=litfass, paperera=paperera, rotol=rotol, fanal=fanal, parada=parada, caixa_gris=caixa_gris, obra=obra, bici=bici, achteck=achteck, trabi=trabi, bus=bus, tubs=tubs, mur=mur)

# which two things stand in the street of each drawn set (left, right); anything else gets two by the number of the reel. Story toon "kiez": [] = none, or your own two names.
PLACES = {"tancat": ("paperera", None), "porta": (None, None), "calendari": (), "premsa": (), "kiosk": (), "patinet": ("litfass", None), "marxa": ("fanal", "fanal"), "tor": (), "club_ext": ("bici", "paperera"), "mapafals": ("fanal", "pumpe"), "alex": (None, None)}
POOL = ("pumpe", "litfass", "paperera", "caixa_gris", "bici", "parada", "fanal", "rotol", "obra")
def furnish(p, t, name, seed, y=1262, want=None):
    """Two things of a Berlin street, behind the people, at the edges of the picture."""
    L = list(want) if want is not None else list(PLACES[name]) if name in PLACES else [POOL[seed % 9], POOL[(seed * 2 + 4) % 9]]
    if len(L) == 2 and L[0] == L[1] and want is None and name not in PLACES: L[1] = POOL[(seed + 5) % 9]
    for n, x in zip(L, (78, 1004)):
        if n: p.ell(x, y, 80, 10, (10, 6, 24), None, a=.35, blur=7); THINGS[n](p, x, y, .84, t, **({"dx": 1 if x < 500 else -1} if n in ("rotol", "fanal") else {}))
def carrer(p, day=1.0, y=1240, s=.62, k=0):
    """A row of old Berlin houses standing on y, mixed between night (day 0) and day (day 1)."""
    from .toonparts import tv_tower
    for d_, a in ((0.0, 1), (1.0, day)):
        if a <= .01: continue
        x = -40
        for q in range(3 if s > .5 else 4):
            im = facana(d_, (k + q * 2) % 5); z = s * (1, 1.07, .96, 1.04)[q]; p.c.save(); p.c.translate(x, y - 1240 * z); p.c.scale(z, z); p.image(im, 0, 0, a=a)
            o = ol((120, 70, 70)); c = mix((70, 50, 84), (170, 92, 78), d_); p.path(poly([(0, 2), (40, -120), (1040, -120), (1080, 2)]), c, o, 6, a=a); [(p.path(poly([(w, -14), (w, -92), (w + 45, -126), (w + 90, -92), (w + 90, -14)]), light(c, .25), o, 5, a=a), p.rr(w + 20, -80, w + 70, -20, 2, (255, 214, 130) if d_ == 0 and w % 4 else (140, 170, 190), o, 4, a=a)) for w in (150, 430, 820)]; p.rr(620, -176, 690, -110, 2, dark(c, .2), o, 5, a=a); p.c.restore(); x += 1066 * z
def vista(p, x0, y0, x1, y1, day=0.0):
    """What you see from any Berlin window: roofs, the TV tower, a crane. Put the window frame on top afterwards."""
    from .toonparts import skyline
    with inside(p, skia.Path().addRect(skia.Rect.MakeLTRB(x0, y0, x1, y1))): w = x1 - x0; z = max(.4, w / 620); p.c.save(); p.c.translate(x1 - 940 * z, y1 - 470 * z); p.c.scale(z, z); p.image(skyline(day < .5), 0, 0); p.c.restore()
def tv_far(p, x, y, s=.55, ni=True):
    """The TV tower on the horizon."""
    from .toonparts import tv_tower; tv_tower(p, x, y, s, ni)
