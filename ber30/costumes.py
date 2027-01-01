"""Costumes: food, Berlin things, animals, stories and parties (see wardrobe.py for how an outfit works).
Berlin things are drawn from photos in assets/photos: the TV tower's steel ball with its dark window band and red-white mast, the Trabant 601's face, the front of a yellow U-Bahn (F type)."""
from .tailor import *
from .wardrobe import outfit, hat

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

# ================================================================== food
@outfit("doenersuit", (226, 178, 112), "lettuce", sleeve=FUR, tags="döner, food reels, street food")
def _(p, part, C):
    if part == "legs": paws(p)
    if part == "over":
        for x, y, r, c in ((-40, 72, 10, (120, 190, 70)), (40, 72, 10, (120, 190, 70)), (-28, 70, 9, (226, 60, 50)), (28, 70, 9, (226, 60, 50)), (-14, 76, 10, (132, 76, 42)), (14, 76, 10, (132, 76, 42)), (0, 78, 9, (196, 110, 200)), (-34, 78, 9, (132, 76, 42)), (34, 78, 9, (132, 76, 42))): p.ell(x, y, r, r * .8, c, w=1.3); p.arc(x, y, r * .6, r * .45, 190, 320, light(c, .4), 1.2)
        d = shape(("M", -54, 82), ("Q", 0, 98, 54, 82), ("C", 52, 108, 30, 125, 0, 125), ("C", -30, 125, -52, 108, -54, 82)); p.path(d, grad(82, 125, light(C, .18), dark(C, .12)), w=1.7); shade(p, d); r = random.Random(4); [p.ell(r.uniform(-36, 36), r.uniform(96, 116), r.uniform(1.4, 3.4), r.uniform(1, 2), (190, 130, 66), None, a=.65) for _ in range(13)]; p.path(d, None, w=1.7)
        q = [(-50, 84), (-38, 90), (-30, 87.6), (-20, 94), (-8, 91), (2, 96), (14, 91.6), (24, 93.5), (36, 87), (50, 84)]; p.curve(q, None, INK, 6); p.curve(q, None, (252, 250, 240), 3.8)
@hat("lettuce")
def _(p): p.curve([(-42, 4), (-36, -14), (-24, -11), (-16, -25), (-4, -18), (8, -28), (18, -16), (30, -20), (34, -7), (43, 4), (20, 0), (0, 5), (-20, 0)], (128, 200, 76), close=True); [p.curve([(0, 2), (x * .5, -8), (x, -16)], None, (190, 232, 130), 1.5) for x in (-22, -6, 10, 24)]; p.ell(17, -4, 11, 9.4, (226, 62, 52)); p.ell(17, -4, 7.6, 6.2, (246, 120, 96), None); [p.ell(17 + 4.6 * math.cos(a), -4 + 3.6 * math.sin(a), 1.2, 1.7, (255, 226, 150), None) for a in (0, 1.57, 3.14, 4.71)]; p.ell(-16, -5, 10, 7, None, (206, 130, 210), 3.2); p.ell(-16, -5, 11.8, 8.8, None, INK, 1.1); p.ell(-16, -5, 8.2, 5.2, None, INK, 1.1)

@outfit("pretzelsuit", (252, 250, 246), "bakerhat", sleeve=(252, 250, 246), long=.55, cuff=(196, 84, 60), tags="bakery, Brezel, breakfast, German bread")
def _(p, part, C):
    if part == "legs": trousers(p, (122, 78, 52), long=.5); socks(p, WHITE, 117); shoes(p, (92, 58, 42), (60, 40, 30), "dress")
    if part == "body": checks(p, (196, 84, 60), 8, 3.4, .32); waist(p, (122, 78, 52), 103)
    if part == "over":
        q = [(-9, 72), (4, 88), (17, 104), (34, 108), (44, 92), (36, 76), (18, 74), (4, 84), (0, 91), (-4, 84), (-18, 74), (-36, 76), (-44, 92), (-34, 108), (-17, 104), (-4, 88), (9, 72)]
        for col, w in ((INK, 14.6), ((176, 98, 42), 11.8), ((206, 128, 62), 6.4)): p.curve(q, None, col, w)
        p.curve([(-36, 73), (-20, 71.4), (-8, 76)], None, (242, 190, 120), 2, a=.9); p.curve([(36, 73), (24, 71), (14, 73)], None, (242, 190, 120), 2, a=.9); r = random.Random(9); [p.rr(x - 1.3, y - 1.3, x + 1.3, y + 1.3, .4, WHITE, (150, 90, 40), .5) for x, y in ((-41, 84), (-42, 95), (-32, 106), (-22, 105), (-27, 75), (41, 84), (42, 95), (32, 106), (22, 105), (27, 75), (-3, 90), (6, 92), (-8, 82), (9, 80), (-13, 100), (13, 100))]
    if part == "neck": bowtie(p, (196, 84, 60), 70, .8)

@outfit("berliner", (206, 128, 60), "sugarhat", sleeve=FUR, tags="Pfannkuchen, New Year, carnival, bakery")
def _(p, part, C):
    if part == "legs": paws(p)
    if part == "over":
        d = oval(0, 95, 55, 30); p.path(d, grad(66, 125, light(C, .22), C, dark(C, .2)), w=1.8); shade(p, d, .18)
        with inside(p, d): p.poly([(-60, 93), (0, 99), (60, 93), (60, 101), (0, 107), (-60, 101)], (250, 220, 160), None); p.curve([(-54, 70), (-40, 84), (-26, 80), (-12, 88), (4, 83), (18, 88), (32, 80), (44, 83), (56, 68), (40, 50), (-40, 50)], (255, 252, 248), close=True, w=1.2); r = random.Random(3); [p.ell(r.uniform(-48, 48), r.uniform(86, 120), r.uniform(.5, 1.2), None, WHITE, None) for _ in range(46)]
        p.path(d, None, w=1.8); p.path(shape(("M", 20, 98), ("C", 15, 90, 34, 86, 38, 95), ("C", 41, 103, 36, 104, 36, 112), ("C", 35, 118, 30, 118, 30, 111), ("C", 29, 105, 23, 105, 20, 98)), (206, 24, 62)); p.ell(28, 95, 3.4, 1.8, (255, 150, 170), None)
@hat("sugarhat")
def _(p): d = shape(("M", -30, 2), ("C", -38, -22, -14, -28, 0, -28), ("C", 14, -28, 38, -22, 30, 2), ("Q", 0, 8, -30, 2)); p.path(d, (206, 128, 60)); p.curve([(-31, -6), (-20, -2), (-10, -8), (2, -3), (14, -8), (24, -3), (32, -8), (22, -24), (0, -28), (-22, -24)], (255, 252, 248), close=True, w=1.2); p.ell(7, -23, 5, 3, (206, 24, 62), w=1.1); p.ell(5.4, -24, 1.4, .7, (255, 160, 180), None)

@outfit("asparagus", (246, 240, 216), "asparagustip", tags="Spargelzeit, Beelitz, spring food")
def _(p, part, C):
    if part == "legs": suitlegs(p, C, (200, 180, 200))
    if part == "over":
        d = shape(("M", -40, 64), ("Q", -46, 92, -41, 122), ("Q", 0, 129, 41, 122), ("Q", 46, 92, 40, 64)); p.path(d, grad(-44, 44, WHITE, C, dark(C, .14), x=True), w=1.7)
        with inside(p, d): [p.curve([(x, 60), (x * 1.05, 92), (x, 128)], None, (214, 204, 176), 1.1) for x in (-28, -14, 2, 16, 30)]
        [p.path(shape(("M", x - 7, y), ("Q", x - 6, y - 12, x, y - 17), ("Q", x + 6, y - 12, x + 7, y), ("Q", x, y + 3, x - 7, y)), (216, 186, 214), w=1.2) for x, y in ((-22, 95), (20, 91), (-2, 114), (30, 117), (-32, 119))]
@hat("asparagustip")
def _(p):
    d = shape(("M", -47, 26), ("C", -52, -14, -28, -38, 0, -62), ("C", 28, -38, 52, -14, 47, 26), ("C", 40, 4, 20, -2, 0, -2), ("C", -20, -2, -40, 4, -47, 26)); p.path(d, (246, 240, 216), w=1.7); p.c.save(); p.c.clipPath(d, True)
    for y, n, w, h in ((-4, 5, 11, 18), (-16, 4, 11, 18), (-28, 3, 10, 17), (-40, 2, 8, 16), (-48, 1, 8, 16)): [p.path(shape(("M", x - w, y + 6), ("Q", x - w * .9, y - h * .5, x, y - h), ("Q", x + w * .9, y - h * .5, x + w, y + 6), ("Q", x, y + 10, x - w, y + 6)), mix((222, 196, 222), (176, 130, 186), (-y) / 50 if y < 0 else 0), w=1.2) for k in range(n) for x in [(k - (n - 1) / 2) * w * 1.75]]
    p.c.restore(); p.path(d, None, w=1.7)

@outfit("avocado", (88, 120, 62), "avohood", sleeve=(88, 120, 62), tags="brunch, avocado toast, healthy new year")
def _(p, part, C):
    if part == "legs": suitlegs(p, C, (60, 84, 46))
    if part == "over": d = shape(("M", -34, 62), ("C", -56, 88, -52, 122, 0, 123), ("C", 52, 122, 56, 88, 34, 62)); p.path(d, C, w=1.8); d2 = shape(("M", -27, 60), ("C", -46, 88, -42, 116, 0, 117), ("C", 42, 116, 46, 88, 27, 60)); p.path(d2, (236, 240, 160), (150, 190, 90), 3); p.ell(0, 96, 17, 16, grad(80, 112, (176, 108, 60), (110, 62, 38)), w=1.6); p.ell(-6, 90, 5, 4, (236, 190, 140), None, a=.8)
@hat("avohood")
def _(p): hood(p, (88, 120, 62), (236, 240, 160)); p.path(shape(("M", -3, -15), ("Q", -4, -24, -1, -28), ("L", 4, -28), ("Q", 2, -22, 3.4, -15)), (122, 84, 52)); p.path(shape(("M", 3, -22), ("Q", 14, -36, 27, -29), ("Q", 18, -17, 3, -22)), (130, 176, 76)); p.curve([(5, -22.6), (14, -27), (22, -28)], None, (70, 104, 48), 1.2)

@outfit("mate", (150, 84, 36), "bottlecap", sleeve=FUR, tags="Club drinks, Späti, mate, Pfand")
def _(p, part, C):
    if part == "legs": paws(p)
    if part == "over":
        d = shape(("M", -33, 62), ("C", -36, 74, -47, 76, -47, 88), ("L", -46, 120), ("Q", -45, 125, -39, 125), ("L", 39, 125), ("Q", 45, 125, 46, 120), ("L", 47, 88), ("C", 47, 76, 36, 74, 33, 62)); p.path(d, grad(-48, 48, (196, 120, 60), C, dark(C, .35), x=True), w=1.8)
        with inside(p, d): p.rr(-50, 84, 50, 114, 0, (255, 246, 226), w=1.3); p.rr(-50, 84, 50, 88, 0, (240, 120, 60), None); p.rr(-50, 110, 50, 114, 0, (240, 120, 60), None); p.line([(-41, 78), (-41, 122)], WHITE, 3, .5)
        p.path(d, None, w=1.8); p.ell(-22, 99, 9, None, (250, 176, 70), w=1.2); [p.line([(-22 + 6 * math.cos(a), 99 + 6 * math.sin(a)), (-22 + 11 * math.cos(a), 99 + 11 * math.sin(a))], (250, 176, 70), 1.4) for a in [j * math.pi / 4 for j in range(8)] if 0]; p.ell(-25, 97.6, 1, 1.5, INK, None); p.ell(-19, 97.6, 1, 1.5, INK, None); p.arc(-22, 99.4, 3.6, 3.4, 20, 160, INK, 1.2); p.text(12, 99, "MATE", 17, (60, 36, 24), max_w=36)
@hat("bottlecap")
def _(p): d = shape(*([("M", -40, 6)] + [("Q", -36 + 8 * k, 13, -32 + 8 * k, 6) for k in range(9)] + [("L", 33, -16), ("Q", 30, -24, 20, -24), ("L", -20, -24), ("Q", -30, -24, -33, -16)])); p.path(d, grad(-40, 40, (250, 170, 90), (240, 120, 60), (190, 84, 40), x=True)); [p.line([(-32 + 8 * k, 5), (-27 + 6.8 * k, -15)], (176, 76, 36), 1.3) for k in range(9)]; p.ell(0, -23, 22, 4.6, (255, 190, 120), w=1.1)

# ================================================================== Berlin
@outfit("tvtower", (206, 196, 184), "towerball", tags="Fernsehturm, Alexanderplatz, views, TV tower prices")
def _(p, part, C):
    if part == "legs": suitlegs(p, dark(C, .08), dark(C, .35))
    if part == "over":
        d = shape(("M", -30, 62), ("Q", -33, 96, -47, 122), ("Q", 0, 131, 47, 122), ("Q", 33, 96, 30, 62)); p.path(d, grad(-44, 44, light(C, .35), C, dark(C, .28), x=True), w=1.8)
        with inside(p, d): [p.curve([(x, 60), (x * 1.06, 96), (x * 1.5, 126)], None, dark(C, .16), 1) for x in (-20, -8, 6, 18)]; [p.ell(x, y, 1.5, 2, (70, 66, 76), None) for x, y in ((-12, 86), (10, 86), (-13, 100), (12, 100), (-15, 113), (14, 113))]
        p.path(d, None, w=1.8); p.rr(-35, 69, 35, 76, 3, light(C, .2), w=1.4); p.rr(-37, 77, 37, 81.6, 2.2, light(C, .1), w=1.4)
@hat("towerball")
def _(p):
    for k in range(7): p.poly([(-3.6 + .36 * k, -50 - 5.4 * k), (3.6 - .36 * k, -50 - 5.4 * k), (3.24 - .36 * k, -55.4 - 5.4 * k), (-3.24 + .36 * k, -55.4 - 5.4 * k)], (226, 52, 44) if k % 2 == 0 else WHITE, w=1.1)
    p.line([(0, -88), (0, -92)], INK, 1.6); p.rr(-8, -51, 8, -34, 1.6, (150, 152, 166), w=1.4); [p.line([(-7, -47 + 4 * j), (7, -47 + 4 * j)], (88, 90, 106), 1.3) for j in range(4)]; p.rr(-10, -53, 10, -49.6, 1.4, SILVER, w=1.2)
    d = oval(0, -10, 41, 29); p.path(d, grad(-40, 40, (244, 246, 250), (186, 192, 208), (110, 116, 140), x=True), w=1.8)
    with inside(p, d):
        for j in range(-4, 5): y = -10 + 6.4 * j; p.curve([(-42, y - 2), (0, y + 3), (42, y - 2)], None, (132, 138, 158), .9)
        for x in range(-36, 37, 9): p.curve([(x * .5, -40), (x, -10), (x * .5, 20)], None, (132, 138, 158), .9)
        p.curve([(-44, -8), (0, -2.4), (44, -8)], None, (50, 52, 70), 6.4); [p.rr(x - 1.6, -5.6 - abs(x) * .09, x + 1.6, -2.6 - abs(x) * .09, .4, (255, 214, 130), None) for x in range(-34, 35, 6)]
        [p.poly([(x, y), (x + 4, y - 3), (x + 7, y + 1), (x + 3, y + 4)], WHITE, None, a=.75) for x, y in ((-24, -24), (-14, -29), (-28, -16), (-18, 8))]
    p.path(d, None, w=1.8)

@outfit("trabi", (246, 244, 240), None, sleeve=(246, 244, 240), long=.55, cuff=(226, 84, 70), tags="Trabant, GDR, DDR Museum, 3 October")
def _(p, part, C):
    c = (126, 196, 190)
    if part == "legs": trousers(p, (70, 74, 92)); shoes(p, (226, 84, 70), WHITE, lace=WHITE)
    if part == "body": stripes(p, (226, 84, 70), (72, 79), 2.6)
    if part == "over":
        straps(p, (90, 70, 60), 24, 86); d = shape(("M", -57, 118), ("L", -58, 100), ("Q", -57, 90, -46, 88), ("Q", -24, 82, 0, 82), ("Q", 24, 82, 46, 88), ("Q", 57, 90, 58, 100), ("L", 57, 118)); p.path(d, grad(82, 120, light(c, .35), c), w=1.8); p.curve([(-36, 99), (-22, 88), (0, 86), (22, 88), (36, 99)], None, dark(c, .25), 1.3); p.ell(0, 90.4, 2.6, 1.9, SILVER, w=1)
        p.rr(-31, 97, 31, 109, 2.6, (232, 236, 240), w=1.5); [p.line([(-29, 99.6 + 2.5 * j), (29, 99.6 + 2.5 * j)], (134, 140, 156), 1.1) for j in range(4)]; [p.line([(x, 98), (x, 108)], (134, 140, 156), .8) for x in range(-26, 27, 6)]
        for sd in (-1, 1): p.ell(sd * 44, 99, 9.6, None, SILVER, w=1.5); p.ell(sd * 44, 99, 7.2, None, (255, 252, 236), w=1); p.ell(sd * 44 - 2.4, 96.4, 2, None, WHITE, None); p.line([(sd * 44, 92), (sd * 44, 106)], (206, 210, 216), .8); p.rr(sd * 44 - 4, 110, sd * 44 + 4, 113, 1, (255, 150, 50), w=1)
        p.rr(-60, 113.6, 60, 120, 3, (236, 240, 244), w=1.5); p.rr(-15, 112, 15, 121, 1.4, WHITE, w=1.4); p.text(0, 116.6, "B · 30", 7.6, INK)
    if part == "neck": rim(p, (226, 84, 70), 24, 9, 65, 2.4)

@outfit("ubahnsuit", (250, 186, 30), None, sleeve=FUR, tags="U-Bahn, BVG news, tickets, night trains")
def _(p, part, C):
    if part == "legs": paws(p)
    if part == "over":          # cardboard front of a yellow F train
        d = shape(("M", -52, 120), ("L", -53, 74), ("Q", -50, 64, 0, 62), ("Q", 50, 64, 53, 74), ("L", 52, 120)); p.path(d, grad(62, 120, light(C, .2), C, dark(C, .1)), w=1.8)
        p.rr(-24, 70.4, 24, 79, 1.6, (34, 34, 42), w=1.2); p.text(-15, 74.8, "U8", 7, WHITE); p.text(7, 74.8, "BÄRLI", 6.4, (255, 226, 150))
        [p.rr(x0, 82, x1, 99, 3, (50, 48, 54), w=1.3) for x0, x1 in ((-48, -13), (-10, 10), (13, 48))]; [p.line([(x, 97), (x + 9, 84)], WHITE, 2, .35) for x in (-42, -8, 18)]; p.line([(-11.5, 80), (-11.5, 116)], dark(C, .4), 1.1); p.line([(11.5, 80), (11.5, 116)], dark(C, .4), 1.1); p.text(0, 107, "30", 8, INK)
        [p.rr(sd * 39 - 7.6, 102, sd * 39 + 7.6, 110, 1.6, (226, 230, 236), w=1.3) or p.rr(sd * 39 - 5.6, 103.6, sd * 39 - .4, 108.4, 1, (255, 250, 230), None) or p.rr(sd * 39 + .4, 103.6, sd * 39 + 5.6, 108.4, 1, (255, 90, 110), None) for sd in (-1, 1)]; p.rr(-53, 115, 53, 122, 1.6, (36, 36, 44), w=1.4)

@outfit("movingbox", (206, 160, 106), "lampshade", sleeve=(240, 236, 228), long=.55, tags="moving, flat hunting, Anmeldung, new flat")
def _(p, part, C):
    if part == "legs": trousers(p, (84, 92, 116), rip=True); shoes(p, (236, 236, 240), (126, 190, 170), lace=(126, 190, 170))
    if part == "over":
        [p.poly([(sd * 50, 80), (sd * 70, 72), (sd * 66, 84), (sd * 49, 92)], dark(C, .1), w=1.5) for sd in (-1, 1)]; d = poly([(-51, 79), (51, 79), (48, 122), (-48, 122)]); p.path(d, grad(79, 122, light(C, .14), C), w=1.8); p.poly([(-51, 79), (51, 79), (44, 71), (-44, 71)], dark(C, .3), w=1.5); shade(p, d, .12)
        p.poly([(-7, 79), (7, 79), (7, 90), (4.6, 88.4), (2.3, 90), (0, 88.4), (-2.3, 90), (-4.6, 88.4), (-7, 90)], (236, 214, 176), w=1); p.text(-4, 99, "WG", 15, (74, 50, 36)); p.text(-4, 112, "KITCHEN", 7, (74, 50, 36)); p.line([(28, 112), (28, 97)], (190, 60, 50), 2.2); p.line([(23.6, 101.6), (28, 96.6), (32.4, 101.6)], (190, 60, 50), 2.2); p.line([(38, 112), (38, 97)], (190, 60, 50), 2.2); p.line([(33.6, 101.6), (38, 96.6), (42.4, 101.6)], (190, 60, 50), 2.2)
    if part == "neck": rim(p, (210, 204, 192), 24, 9, 64, 2.4)
@hat("lampshade")
def _(p): d = shape(("M", -50, 8), ("L", -29, -35), ("Q", 0, -41, 29, -35), ("L", 50, 8), ("Q", 0, 18, -50, 8)); p.path(d, grad(-50, 50, (255, 226, 190), (246, 176, 150), (206, 130, 120), x=True), w=1.7); p.c.save(); p.c.clipPath(d, True); [p.line([(x * .58, -40), (x, 16)], (226, 150, 130), 1.3) for x in range(-45, 46, 15)]; p.c.restore(); [p.ell(-46 + 11.5 * k, 10.5 + 4 * math.sin(math.pi * k / 8), 2.5, 3.4, (190, 90, 100), w=1) for k in range(9)]; p.line([(0, -38), (0, -44)], INK, 2.4)

@outfit("dustbin", (240, 116, 36), "binlid", sleeve=FUR, tags="recycling, BSR, bins, fines")
def _(p, part, C):
    if part == "legs": paws(p); [p.ell(sd * 41, 124, 7.6, None, (50, 50, 60)) or p.ell(sd * 41, 124, 3, None, SILVER, w=1) for sd in (-1, 1)]
    if part == "over": d = shape(("M", -50, 72), ("L", 50, 72), ("L", 44, 118), ("Q", 43, 123, 38, 123), ("L", -38, 123), ("Q", -43, 123, -44, 118)); p.path(d, grad(-50, 50, light(C, .25), C, dark(C, .2), x=True), w=1.8); [p.line([(x, 84), (x * .9, 118)], dark(C, .28), 1.6) for x in (-36, 36)]; p.rr(-54, 69, 54, 78, 3, dark(C, .12), w=1.6); p.ell(-8, 94, 2.5, 3.4, INK, None); p.ell(8, 94, 2.5, 3.4, INK, None); p.ell(-7.2, 92.6, .9, None, WHITE, None); p.ell(8.8, 92.6, .9, None, WHITE, None); p.path(shape(("M", -10, 102), ("Q", 0, 105, 10, 102), ("Q", 7, 112, 0, 112), ("Q", -7, 112, -10, 102)), (90, 30, 30), w=1.3); p.text(28, 92, "REST", 5.6, WHITE) if 0 else None
@hat("binlid")
def _(p): p.c.save(); p.c.rotate(-8); p.path(shape(("M", -52, 2), ("Q", -44, -20, 0, -21), ("Q", 44, -20, 52, 2)), grad(-50, 50, (250, 160, 90), (240, 116, 36), (196, 86, 26), x=True)); p.rr(-57, 0, 57, 8, 3.4, (206, 94, 28)); p.rr(-13, -27, 13, -19, 4, (196, 86, 26)); p.path(shape(("M", 22, -17), ("Q", 30, -36, 42, -30), ("Q", 36, -28, 38, -22), ("Q", 33, -12, 27, -14)), (255, 224, 120), w=1.2); p.line([(33, -27), (28, -17)], (200, 150, 50), 1.1); p.c.restore()

@outfit("mirrorball", (190, 198, 220), None, sleeve=(40, 36, 52), cuff=(255, 120, 200), tags="club openings, disco, party lists")
def _(p, part, C):
    if part == "legs": trousers(p, (40, 36, 52)); shoes(p, (255, 120, 200), WHITE, "boot")
    if part == "over":
        d = oval(0, 92, 52, 34); p.path(d, C, w=1.8); r = random.Random(7); cols = ((246, 248, 255), (170, 180, 210), (110, 116, 150), (255, 190, 230), (180, 240, 240), (214, 190, 255), (210, 216, 234), (140, 148, 180))
        with inside(p, d):
            for j in range(9):
                a0, a1 = -math.pi / 2 + math.pi * j / 9, -math.pi / 2 + math.pi * (j + 1) / 9; y0, y1 = 92 + 34 * math.sin(a0), 92 + 34 * math.sin(a1); w0, w1 = 52 * math.cos(a0), 52 * math.cos(a1)
                for i in range(14): u0, u1 = math.sin(-math.pi / 2 + math.pi * i / 14), math.sin(-math.pi / 2 + math.pi * (i + 1) / 14); p.poly([(u0 * w0, y0), (u1 * w0, y0), (u1 * w1, y1), (u0 * w1, y1)], r.choice(cols), (76, 78, 108), .8)
        shade(p, d, .22, 12); p.path(d, None, w=1.8)
        for x, y, s in ((-26, 82, 9), (20, 104, 6), (8, 80, 5)): p.poly([(x + (s if k % 2 == 0 else s * .22) * math.sin(k * math.pi / 4), y - (s if k % 2 == 0 else s * .22) * math.cos(k * math.pi / 4)) for k in range(8)], WHITE, None)
    if part == "face": glasses(p, (255, 120, 200), (40, 30, 60), 12, "star", 2.2, .8)

# ================================================================== animals of the city
def _ear(p, sd, pts, col, inner, k=.55): d = spline([(sd * x, y) for x, y in pts], True); p.path(d, col, w=1.6); mx, my = sum(q[0] for q in pts) / len(pts) * sd, sum(q[1] for q in pts) / len(pts); p.curve([(mx + (sd * x - mx) * k, my + 2 + (y - my) * k) for x, y in pts], inner, None, close=True)
@outfit("fox", (232, 120, 44), "foxhood", cuff=(60, 44, 46), glove=(60, 44, 46), tags="city foxes, wildlife, night walks")
def _(p, part, C):
    if part == "back": tail(p, [(26, 112), (50, 122), (70, 112), (76, 92), (70, 74)], C, lambda u: 5 + 9.5 * math.sin(math.pi * min(1, .1 + .86 * u)) ** .8 * (1 if u < .85 else 1 - .55 * (u - .85) / .15), (WHITE, .74))
    if part == "legs": suitlegs(p, C); [p.rr(19 * sd - 9.6, 118, 19 * sd + 9.6, 128, 1, (60, 44, 46), w=1.1) for sd in (-1, 1)]; shoes(p, (60, 44, 46), (110, 84, 84), "paw")
    if part == "body": p.curve([(-20, 60), (-24, 84), (-12, 96), (-6, 92), (0, 101), (6, 92), (12, 96), (24, 84), (20, 60)], WHITE, None, close=True); zipper(p, 0, (250, 190, 130), 64, 100)
@hat("foxhood")
def _(p):
    def ears(q, k): k and [_ear(q, sd, ((20, -8), (34, -36), (40, -36), (50, 4), (36, 2)), (232, 120, 44), (60, 44, 46), .5) for sd in (-1, 1)]
    hood(p, (232, 120, 44), (255, 244, 230), ears); [p.path(shape(("M", sd * 8, -12), ("Q", sd * 30, -14, sd * 44, 4), ("Q", sd * 26, -3, sd * 8, -2)), (255, 244, 230), None) for sd in ()]; p.ell(0, -1, 5, 3.4, (40, 30, 34), w=1); [p.ell(sd * 15, -7, 2, 2.6, (40, 30, 34), None) for sd in (-1, 1)]

@outfit("boar", (112, 88, 78), "boarhood", glove=(70, 54, 52), tags="wild boars, Grunewald, Teufelssee")
def _(p, part, C):
    if part == "legs": suitlegs(p, C); shoes(p, (56, 44, 44), (110, 90, 86), "paw")
    if part == "body": p.ell(0, 92, 25, 22, (160, 130, 112), None); r = random.Random(2); [p.line([(x, y), (x + 1.4, y + 4)], dark(C, .35), 1.2) for x, y in [(r.choice((-1, 1)) * r.uniform(27, 41), r.uniform(68, 102)) for _ in range(26)]]
@hat("boarhood")
def _(p):
    def ears(q, k): k and [_ear(q, sd, ((26, -8), (34, -24), (48, -26), (52, -2), (40, 2)), (112, 88, 78), (196, 140, 130), .5) for sd in (-1, 1)]
    [p.poly([(x - 4, -12), (x - 1 + x * .1, -27 - 3 * (k % 2)), (x + 4, -12)], (70, 54, 52), w=1.1) for k, x in enumerate(range(-20, 21, 5))]; hood(p, (112, 88, 78), (160, 130, 112), ears); p.ell(0, -1, 10.5, 7.4, (206, 150, 138), w=1.4); [p.ell(sd * 3.8, -1, 1.7, 2.5, (90, 56, 54), None) for sd in (-1, 1)]; [p.path(shape(("M", sd * 9, 4), ("Q", sd * 17, 4, sd * 17, -6), ("Q", sd * 12, -3, sd * 8, -1)), WHITE, w=1.1) for sd in (-1, 1)]; [p.ell(sd * 19, -8, 1.9, 2.5, (40, 30, 34), None) for sd in (-1, 1)]

@outfit("raccoon", (134, 138, 152), "raccoonhood", glove=(62, 62, 76), tags="raccoons, bins, night visitors, attic")
def _(p, part, C):
    if part == "back":
        q = [(28, 112), (54, 116), (70, 98), (72, 72)]; p.curve(q, None, INK, 24); p.curve(q, None, C, 21); d = spline(q); m = skia.PathMeasure(d, False); L = m.getLength()
        for k in (.34, .58, .82): pos, tan = m.getPosTan(L * k); x, y, tx, ty = pos.x(), pos.y(), tan.x(), tan.y(); p.c.drawPath(poly([(x - ty * 10.5, y + tx * 10.5), (x + ty * 10.5, y - tx * 10.5)], False), _butt(p, (62, 62, 76), 7))
    if part == "legs": suitlegs(p, C); shoes(p, (62, 62, 76), (110, 110, 128), "paw")
    if part == "body": p.ell(0, 90, 24, 22, (214, 216, 226), None); zipper(p, 0, (236, 238, 246), 64, 104)
def _butt(p, col, w): q = p.paint(col, w=w); q.setStrokeCap(skia.Paint.kButt_Cap); return q
@hat("raccoonhood")
def _(p):
    def ears(q, k): k and [_ear(q, sd, ((24, -10), (32, -25), (46, -23), (52, -2), (40, 2)), (134, 138, 152), (236, 238, 246), .55) for sd in (-1, 1)]
    hood(p, (134, 138, 152), (236, 238, 246), ears); [p.ell(sd * 15, -4, 9, 5.4, (62, 62, 76), None) for sd in (-1, 1)]; [p.ell(sd * 14, -4.6, 2, 2.6, WHITE, None) for sd in (-1, 1)]; p.ell(0, 1, 4, 2.8, (40, 36, 46), None)

@outfit("pigeon", (150, 156, 178), "pigeonhood", tags="pigeons, Alexanderplatz, city life")
def _(p, part, C):
    if part == "back": [p.path(shape(("M", sd * 30, 66), ("C", sd * 64, 60, sd * 72, 92, sd * 60, 118), ("Q", sd * 54, 110, sd * 50, 116), ("Q", sd * 46, 108, sd * 40, 112)), dark(C, .1)) for sd in (-1, 1)]
    if part == "legs": trousers(p, (150, 156, 178)); [p.rr(19 * sd - 9.8, 118, 19 * sd + 9.8, 135, 3, (240, 120, 110)) for sd in (-1, 1)]; [p.curve([(20 * sd - 13, 138), (20 * sd - 5, 129), (20 * sd, 137), (20 * sd + 5, 129), (20 * sd + 13, 138), (20 * sd, 139.4)], (240, 120, 110), close=True) for sd in (-1, 1)]
    if part == "body": p.ell(0, 94, 27, 22, (206, 210, 224), None); [p.arc(x, y, 5, 4, 10, 170, (160, 166, 188), 1.2) for x, y in ((-12, 84), (0, 86), (12, 84), (-6, 93), (6, 93), (-14, 95), (14, 95), (0, 101))]
    if part == "neck": p.path(shape(("M", -37, 60), ("Q", 0, 84, 37, 60), ("Q", 40, 74, 26, 79), ("Q", 0, 93, -26, 79), ("Q", -40, 74, -37, 60)), grad(-36, 36, (110, 200, 170), (150, 110, 200), (110, 200, 170), x=True), w=1.4)
@hat("pigeonhood")
def _(p): hood(p, (150, 156, 178), None); p.path(shape(("M", -9, -3), ("Q", 0, -10, 9, -3), ("Q", 7, 8, 0, 14), ("Q", -7, 8, -9, -3)), (70, 66, 82)); p.ell(0, -4.6, 8, 3.6, WHITE, w=1.1); [p.ell(sd * 22, -2, 5.6, None, (255, 130, 60), w=1.3) or p.ell(sd * 22, -2, 2.5, None, INK, None) for sd in (-1, 1)]

@outfit("unicorn", (250, 244, 252), "unicornhood", cuff=(255, 190, 224), tags="parties, Pride, kids, silly news")
def _(p, part, C):
    if part == "back": [tail(p, [(28, 100), (50 + 5 * j, 92 + 3 * j), (64 + 5 * j, 104 + 3 * j), (62 + 7 * j, 124 - j)], c_, lambda u: 5.4 - 2.6 * u) for j, c_ in enumerate(((255, 130, 190), (255, 190, 120), (150, 226, 200), (190, 150, 250)))]
    if part == "legs": suitlegs(p, C); shoes(p, (255, 170, 214), (220, 110, 170), "paw")
    if part == "body": p.ell(0, 92, 25, 22, (255, 222, 240), None); zipper(p, 0, (255, 150, 200), 64, 104); p.star(-28, 84, 3.4, (255, 190, 120)); p.star(29, 90, 2.8, (190, 150, 250))
@hat("unicornhood")
def _(p):
    def ears(q, k): k and [_ear(q, sd, ((26, -8), (32, -28), (42, -28), (48, -2), (38, 2)), (250, 244, 252), (255, 180, 216), .5) for sd in (-1, 1)]
    hood(p, (250, 244, 252), (255, 222, 240), ears); d = poly([(-7.5, -12), (7.5, -12), (1.4, -50), (-1.4, -50)]); [p.ell(x, y, 8.4, 7.4, c, w=1.4) for x, y, c in ((-21, -11, (255, 130, 190)), (-11, -15, (255, 190, 120)), (20, -11, (190, 150, 250)), (11, -15, (150, 226, 200)), (-27, -2, (190, 150, 250)), (27, -2, (255, 130, 190)))]; p.path(d, grad(-50, -12, (255, 250, 220), (255, 206, 100)), w=1.5); [p.line([(-6.4 + 1.1 * j, -17 - 7 * j), (6 - 1.3 * j, -21 - 7 * j)], (214, 150, 50), 1.5) for j in range(4)]

@outfit("dino", (110, 190, 120), "dinohood", tags="Natural History Museum, T. rex, kids, museums")
def _(p, part, C):
    if part == "back": d = shape(("M", 20, 100), ("C", 50, 108, 66, 118, 84, 104), ("C", 78, 134, 40, 134, 22, 122)); p.path(d, C); [p.poly([(x - 4.6, y + 2), (x + 4.6, y + 1), (x + 1, y - 8)], (255, 170, 80), w=1.2) for x, y in ((50, 108), (62, 110.6), (74, 108.6))]
    if part == "legs": suitlegs(p, C, (240, 250, 230))
    if part == "body": p.ell(0, 92, 24, 24, (226, 244, 196), None); [p.curve([(-24, y), (0, y + 2), (24, y)], None, (176, 214, 150), 1.4) for y in (78, 85, 92, 99)]; [p.ell(x, y, 3, 2.3, dark(C, .18), None) for x, y in ((-34, 78), (-31, 90), (34, 82), (31, 94), (-36, 98))]
@hat("dinohood")
def _(p): [p.poly([(x - 8, y + 4), (x + 8, y + 4), (x * 1.15, y - 13)], (255, 170, 80), w=1.5) for x, y in ((-24, -10), (0, -17), (24, -10))]; hood(p, (110, 190, 120), (226, 244, 196)); [p.poly([(x - 3, 4.4 + abs(x) * .16), (x + 3, 4.4 + abs(x + 3) * .16), (x, 11 + abs(x) * .16)], WHITE, w=.9) for x in range(-24, 25, 8)]; [p.ell(sd * 25, -6, 6, None, WHITE, w=1.4) or p.ell(sd * 25, -5.4, 2.4, 3.6, INK, None) for sd in (-1, 1)]; [p.ell(sd * 5, -7, 1.5, 1.1, dark((110, 190, 120), .5), None) for sd in (-1, 1)]

@outfit("bee", (255, 200, 50), "beehood", sleeve=(44, 38, 44), tags="honey, balconies, Tempelhof bees, allotments")
def _(p, part, C):
    if part == "back": [p.ell(sd * 52, 76, 21, 13, (250, 250, 255), w=1.5, a=.92) or p.ell(sd * 46, 96, 14, 9, (250, 250, 255), w=1.5, a=.92) or p.line([(sd * 40, 78), (sd * 64, 72)], (200, 202, 220), 1.2) for sd in (-1, 1)]
    if part == "legs": suitlegs(p, (44, 38, 44), (110, 96, 100))
    if part == "body": [p.curve([(-46, y - 4), (0, y + 1), (46, y - 4)], None, (44, 38, 44), 7) for y in (78, 93, 108)]
@hat("beehood")
def _(p): [p.curve([(sd * 13, -14), (sd * 18, -30), (sd * 30, -35)], None, INK, 3) or p.ell(sd * 31, -35, 5, None, (255, 200, 50), w=1.5) for sd in (-1, 1)]; hood(p, (44, 38, 44), (255, 200, 50))

@outfit("bunny", (244, 226, 232), "bunnyhood", tags="Easter, spring, Easter markets, shops closed")
def _(p, part, C):
    if part == "back": p.ell(46, 102, 10, None, WHITE)
    if part == "legs": suitlegs(p, C, (255, 170, 190))
    if part == "body": p.ell(0, 92, 25, 22, WHITE, None)
    if part == "over": p.path(shape(("M", -22, 92), ("L", 22, 92), ("L", 17, 114), ("L", -17, 114)), (190, 136, 84)); [p.line([(-20 + j, 97 + 5 * j), (20 - j, 97 + 5 * j)], (150, 100, 58), 1.2) for j in range(4)]; [p.ell(x, 89, 6, 7.4, c, w=1.2) or p.curve([(x - 5.4, 89), (x - 1.8, 87), (x + 1.8, 91), (x + 5.4, 89)], None, WHITE, 1.5) for x, c in ((-12, (255, 130, 170)), (0, (140, 210, 190)), (12, (190, 150, 240)))]; p.path(shape(("M", -23, 91), ("L", 23, 91), ("L", 22, 97), ("L", -22, 97)), (206, 154, 100), w=1.3)
    if part == "neck": bowtie(p, (255, 130, 170), 70.5, 1.1)
@hat("bunnyhood")
def _(p): [_ear(p, sd, ((8, -10), (9, -40), (16, -54), (25, -40), (23, -10)), (244, 226, 232), (255, 176, 196), .58) for sd in (1,)]; p.path(shape(("M", -24, -8), ("C", -28, -36, -20, -50, -15, -48), ("C", -24, -40, -40, -42, -46, -26), ("C", -40, -30, -30, -28, -24, -22)), (244, 226, 232), w=1.6) if 0 else _ear(p, -1, ((8, -10), (12, -38), (22, -50), (30, -36), (24, -10)), (244, 226, 232), (255, 176, 196), .58); hood(p, (244, 226, 232), WHITE)

# ================================================================== parties and seasons
@outfit("dirndl", (134, 62, 120), "flowercrown", sleeve=WHITE, long=.55, cuff=WHITE, tags="Oktoberfest in Berlin, beer gardens")
def _(p, part, C):
    if part == "legs": socks(p, WHITE, 112); shoes(p, (40, 34, 44), (90, 80, 96), "dress"); [p.rr(22 * sd - 4, 127.5, 22 * sd + 4, 131.5, 1, SILVER, w=1) for sd in (-1, 1)]
    if part == "body": p.poly([(-26, 50), (26, 50), (20, 78), (-20, 78)], WHITE, w=1.3); [p.curve([(-20 + 5 * k, 77), (-17.5 + 5 * k, 80), (-15 + 5 * k, 77)], WHITE, w=.9) for k in range(8)]; [p.line([(-8, 82 + 4 * j), (8, 85 + 4 * j)], SILVER, 1.3) or p.line([(8, 82 + 4 * j), (-8, 85 + 4 * j)], SILVER, 1.3) for j in range(3)]; [p.ell(sd * 9, 82 + 4 * j, 1.2, None, SILVER, w=.7) for sd in (-1, 1) for j in range(4)]
    if part == "over": d = shape(("M", -38, 94), ("C", -46, 104, -52, 112, -55, 119), ("Q", 0, 131, 55, 119), ("C", 52, 112, 46, 104, 38, 94), ("Q", 0, 104, -38, 94)); p.path(d, C); d2 = shape(("M", -22, 97), ("Q", -29, 110, -30, 122), ("Q", 0, 127, 30, 122), ("Q", 29, 110, 22, 97), ("Q", 0, 102, -22, 97)); p.path(d2, (255, 196, 210), w=1.3); [p.curve([(x * .8, 100), (x, 123)], None, (236, 156, 180), 1.1) for x in (-20, -10, 0, 10, 20)]; p.curve([(-39, 95), (0, 104), (39, 95)], None, INK, 5.4); p.curve([(-39, 95), (0, 104), (39, 95)], None, (255, 196, 210), 3.6); bowtie(p, (255, 196, 210), 103, .8); p.curve([(-54, 117), (0, 128.4), (54, 117)], None, WHITE, 1.3, a=.9)
    if part == "neck": p.ell(0, 76, 2.2, None, SILVER, w=.9)
@hat("flowercrown")
def _(p):
    p.curve([(-43, 5), (0, -6), (43, 5)], None, (96, 130, 84), 3.4)
    for k, (x, c) in enumerate(((-38, (255, 130, 170)), (-25, WHITE), (-12, (200, 140, 230)), (1, (255, 150, 110)), (14, WHITE), (27, (255, 130, 170)), (39, (200, 140, 230)))): y = -5.5 + .0068 * x * x; p.ell(x + 6, y + 3, 4, 2, (96, 140, 84), w=.9); flower(p, x, y, 4.8 + .8 * (k % 2), c, (255, 236, 190), 6)

@outfit("lederhosen", (252, 250, 246), "alpinehat", long=.55, tags="Oktoberfest in Berlin, beer, Bavarian clichés")
def _(p, part, C):
    c = (142, 92, 54)
    if part == "legs": trousers(p, c, long=.55, hem=dark(c, .25)); socks(p, (236, 228, 212), 119); shoes(p, (92, 60, 42), (54, 38, 30), "dress")
    if part == "body": checks(p, (190, 100, 60), 7, 2.4, .5); waist(p, c, 93); [p.line([(sd * 19, 56), (sd * 20, 96)], INK, 7.4) or p.line([(sd * 19, 56), (sd * 20, 96)], c, 5.2) for sd in (-1, 1)]; p.path(shape(("M", -18, 76), ("L", 18, 76), ("L", 18, 85), ("Q", 0, 89, -18, 85)), c, w=1.3); p.path(shape(("M", 0, 84), ("C", -5, 80, -5, 77, -2, 77.4), ("L", 0, 79), ("L", 2, 77.4), ("C", 5, 77, 5, 80, 0, 84)), (236, 214, 170), None); p.path(shape(("M", -12, 94), ("L", 12, 94), ("L", 10, 104), ("Q", 0, 107, -10, 104)), light(c, .12), w=1.2); [p.ell(sd * 9, 96.6, 1.4, None, (236, 214, 170), w=.8) for sd in (-1, 1)]; [p.curve([(sd * 24, 99), (sd * 30, 103), (sd * 26, 107)], None, (236, 214, 170), 1.2) for sd in (-1, 1)]
    if part == "neck": collar(p, WHITE, 15, 7)
@hat("alpinehat")
def _(p): p.ell(0, 4, 54, 8, (112, 112, 122)); p.path(shape(("M", -35, 3), ("C", -34, -22, -20, -36, -8, -34), ("Q", 2, -26, 12, -32), ("C", 24, -32, 33, -16, 35, 3), ("Q", 0, 10, -35, 3)), (132, 132, 144)); band(p, (92, 60, 42), 35.6, -6, 2, 3); p.curve([(-36, -2.6), (0, .8), (36, -2.6)], None, (236, 214, 170), 1.2); [p.curve([(25, -4), (30 + 2 * k, -22), (35 + 5 * k, -36 + 3 * k)], None, (INK if k == 0 else WHITE) if 0 else (250, 246, 236), 2.6) for k in range(3)]; p.ell(26, -3, 3.4, None, SILVER, w=1.1)

@outfit("carnival", (255, 96, 120), "plumes", sleeve=FUR, cuff=(255, 190, 70), tags="Karneval der Kulturen, street festivals, Pentecost")
def _(p, part, C):
    if part == "back":
        for k in range(11):
            a = math.radians(-168 + 15.6 * k); x, y = 66 * math.cos(a), 78 + 78 * math.sin(a); y = max(y, -8); c = ((255, 120, 60), (255, 70, 150), (150, 80, 220), (60, 200, 180))[k % 4]; bx, by = 20 * math.cos(a), 82 + 14 * math.sin(a); nx, ny = -(y - by), x - bx; L = math.hypot(nx, ny); nx, ny = nx / L * 8.5, ny / L * 8.5
            p.path(shape(("M", bx, by), ("Q", (bx + x) / 2 + nx, (by + y) / 2 + ny, x + nx * .6, y + ny * .6), ("Q", x * 1.06, y - 4, x - nx * .6, y - ny * .6), ("Q", (bx + x) / 2 - nx, (by + y) / 2 - ny, bx, by)), c); p.line([(bx, by), (x, y)], light(c, .5), 1.3)
    if part == "legs": paws(p); [p.rr(19 * sd - 9.8, 116, 19 * sd + 9.8, 122, 2.6, (255, 190, 70), w=1.2) for sd in (-1, 1)]
    if part == "body": p.c.drawPaint(p.paint(FUR)); p.ell(0, 84, 26, 22, MUZ, None); p.path(shape(("M", -46, 58), ("Q", 0, 96, 46, 58), ("L", 46, 72), ("Q", 0, 104, -46, 72)), C, w=1.3); [p.ell(x, 87 - .0078 * x * x, 2, None, (255, 240, 200), w=.8) for x in range(-36, 37, 8)]; waist(p, C, 100)
    if part == "over": [p.path(shape(("M", x - 5, 103 - abs(x) * .07), ("Q", x * 1.06 - 6, 114, x * 1.1, 122 - abs(x) * .1), ("Q", x * 1.06 + 6, 114, x + 5, 103 - abs(x) * .07)), ((255, 190, 70), (255, 70, 150), (60, 200, 180), (150, 80, 220))[k % 4], w=1.2) for k, x in enumerate(range(-36, 37, 8))]; p.curve([(-41, 99), (0, 106), (41, 99)], None, INK, 6); p.curve([(-41, 99), (0, 106), (41, 99)], None, (255, 190, 70), 4)
@hat("plumes")
def _(p):          # ostrich plumes and a glitter tiara, as the samba groups wear them
    for a, L, col in ((-152, 40, (255, 150, 60)), (-28, 40, (255, 150, 60)), (-128, 46, (255, 70, 150)), (-52, 46, (255, 70, 150)), (-106, 50, (150, 80, 220)), (-74, 50, (150, 80, 220)), (-90, 54, (60, 200, 180))):
        r = math.radians(a); n = 8; q = [(16 * math.cos(r) + L * u * math.cos(r + .5 * u * (1 if a > -90 else -1 if a < -90 else 0)), -3 + L * u * math.sin(r + .35 * u * (1 if a > -90 else -1 if a < -90 else 0))) for u in [k / n for k in range(n + 1)]]
        for o in (1, 0): [p.ell(x, y, (4.6 + 6.4 * math.sin(math.pi * min(1, .15 + .8 * k / n))) + 1.3 * o, None, INK if o else col, None) for k, (x, y) in enumerate(q)]
        p.curve(q, None, light(col, .6), 1.3); [p.arc(x, y, 5, 5, 200, 290, light(col, .35), 1.1) for x, y in q[2::2]]
    p.path(shape(("M", -42, 9), ("Q", -24, -1, -14, -4), ("L", 0, -19), ("L", 14, -4), ("Q", 24, -1, 42, 9), ("Q", 0, 1, -42, 9)), (255, 200, 80)); p.ell(0, -7, 4, 5, (255, 70, 150), w=1.2); p.ell(-1.2, -9, 1, None, WHITE, None); [p.ell(x, 2.6 + .003 * x * x, 2, None, WHITE, w=.9) for x in (-30, -21, -12, 12, 21, 30)]

@outfit("pirate", (250, 246, 240), "tricorn", cuff=(190, 50, 60), tags="Pirate party boats, treasure, flea markets, bargains")
def _(p, part, C):
    if part == "legs": trousers(p, (70, 56, 66), long=.62, rip=True); p.rr(-28.6, 118, -9.4, 139, 1, FUR_D, None, a=0); shoes(p, (60, 46, 46), (120, 90, 70), "boot")
    if part == "body": stripes(p, (190, 50, 60), (72, 80, 88, 96, 104), 3.8); [p.poly([(sd * 13, 58), (sd * 48, 54), (sd * 46, 110), (sd * 16, 112)], (58, 46, 58), w=1.4) for sd in (-1, 1)]; [p.ell(sd * 17.4, y, 1.5, None, GOLD, w=.8) for sd in (-1, 1) for y in (74, 82, 90)]
    if part == "over": p.curve([(-41, 96), (0, 102), (41, 96)], None, INK, 9); p.curve([(-41, 96), (0, 102), (41, 96)], None, (92, 58, 40), 6.6); p.rr(-6, 97, 6, 106, 1.4, GOLD, w=1.3); p.rr(-2.8, 99.6, 2.8, 103.4, .8, (92, 58, 40), None); p.line([(30, 99), (40, 122)], INK, 5); p.line([(30, 99), (40, 122)], SILVER, 3); p.arc(30, 97, 6.4, 5, 150, 330, GOLD, 2.2)
    if part == "face":
        p.line([(-44, 12), (40, 21)], INK, 2.2); p.path(shape(("M", 8.5, 17.5), ("L", 31, 20), ("Q", 31.5, 39, 20, 41), ("Q", 8, 37, 8.5, 17.5)), (34, 30, 40)); p.line([(13, 23), (21, 24.4)], (90, 84, 104), 1.4)
@hat("tricorn")
def _(p): d = shape(("M", -62, -6), ("C", -46, -14, -30, -44, 0, -42), ("C", 30, -44, 46, -14, 62, -6), ("C", 50, 8, 24, 10, 0, 1), ("C", -24, 10, -50, 8, -62, -6)); p.path(d, (44, 38, 50), w=1.7); p.curve([(-60, -6), (-38, 3), (0, -3), (38, 3), (60, -6)], None, GOLD, 2); p.ell(0, -21, 8, 7.2, WHITE, w=1.2); p.rr(-4.4, -17, 4.4, -11, 1.4, WHITE, w=1.1); p.ell(-3.2, -21, 2.1, None, INK, None); p.ell(3.2, -21, 2.1, None, INK, None); [p.line([(x, -14.4), (x, -11.4)], INK, .9) for x in (-1.8, 0, 1.8)]; [p.line([(-11 * s, -14), (11 * s, -7)], WHITE, 2.4) for s in ()]

@outfit("vampire", (250, 250, 252), "widowspeak", cuff=(226, 228, 238), tags="Halloween, night events, blood donation")
def _(p, part, C):
    if part == "back": p.path(shape(("M", -34, 60), ("C", -60, 84, -62, 112, -66, 128), ("Q", -52, 121, -44, 128), ("Q", -30, 120, -18, 127), ("L", 18, 127), ("Q", 30, 120, 44, 128), ("Q", 52, 121, 66, 128), ("C", 62, 112, 60, 84, 34, 60)), (36, 26, 40)); p.path(shape(("M", -34, 66), ("C", -52, 88, -54, 108, -56, 121), ("Q", -44, 118, -36, 123), ("L", 36, 123), ("Q", 44, 118, 56, 121), ("C", 54, 108, 52, 88, 34, 66)), (170, 22, 50), None)
    if part == "legs": trousers(p, (36, 30, 44)); shoes(p, (26, 22, 32), (80, 70, 90), "dress")
    if part == "body": [p.poly([(sd * 10, 58), (sd * 46, 54), (sd * 46, 112), (sd * 3, 104)], (120, 20, 44), w=1.3) for sd in (-1, 1)]; buttons(p, GOLD, 9, (86, 93, 100), 1.3); buttons(p, GOLD, -9, (86, 93, 100), 1.3); waist(p, (36, 30, 44), 105)
    if part == "over": [p.path(shape(("M", sd * 6, 70), ("C", sd * 24, 68, sd * 40, 50, sd * 54, 46), ("C", sd * 54, 66, sd * 44, 82, sd * 26, 84), ("Q", sd * 12, 80, sd * 6, 70)), (170, 22, 50), w=1.6) or p.curve([(sd * 52, 48), (sd * 49, 66), (sd * 27, 81)], None, (36, 26, 40), 2.6) for sd in (-1, 1)]
    if part == "neck": p.path(shape(("M", -5, 71), ("L", 5, 71), ("Q", 9, 82, 6, 89), ("Q", 0, 92, -6, 89), ("Q", -9, 82, -5, 71)), WHITE, w=1.2); p.ell(0, 72, 4.4, None, (200, 20, 50), GOLD, 1.8); p.ell(0, 72, 5.4, None, None, INK, .9)
    if part == "face": [p.poly([(sd * 7.4, 53), (sd * 4, 53.6), (sd * 5.6, 58.6)], WHITE, w=.9) for sd in (-1, 1)]
@hat("widowspeak")
def _(p): p.path(shape(("M", -45, 14), ("C", -50, -12, -24, -21, 0, -21), ("C", 24, -21, 50, -12, 45, 14), ("Q", 30, 2, 14, 4), ("Q", 6, 6, 0, 15), ("Q", -6, 6, -14, 4), ("Q", -30, 2, -45, 14)), (34, 28, 42)); p.curve([(-30, -6), (-10, -14), (14, -14)], None, (104, 92, 124), 2.4); p.curve([(8, -4), (22, -7), (34, -2)], None, (78, 68, 98), 1.5)

@outfit("ghost", (246, 248, 255), "ghostsheet", sleeve=(246, 248, 255), tags="Halloween, ghost stations, abandoned places")
def _(p, part, C):
    if part == "legs": paws(p)
    if part == "over": d = shape(("M", -40, 56), ("C", -50, 84, -58, 104, -60, 122), ("Q", -50, 133, -40, 122), ("Q", -30, 133, -20, 123), ("Q", -10, 134, 0, 123), ("Q", 10, 134, 20, 123), ("Q", 30, 133, 40, 122), ("Q", 50, 133, 60, 122), ("C", 58, 104, 50, 84, 40, 56)); p.path(d, grad(-60, 60, WHITE, C, (206, 212, 236), x=True), w=1.8); [p.curve([(x * .7, 72), (x * .92, 98), (x, 121)], None, (200, 206, 230), 1.7) for x in (-42, -21, 2, 22, 43)]
@hat("ghostsheet")
def _(p):
    d = skia.Path(); d.addPath(shape(("M", -53, 72), ("C", -62, 20, -50, -24, 0, -25), ("C", 50, -24, 62, 20, 53, 72), ("Q", 30, 82, 0, 80), ("Q", -30, 82, -53, 72))); d.addOval(skia.Rect.MakeLTRB(-34, 13, -4, 44)); d.addOval(skia.Rect.MakeLTRB(4, 13, 34, 44)); d.addOval(skia.Rect.MakeLTRB(-17, 45, 17, 66)); d.setFillType(skia.PathFillType.kEvenOdd)
    p.path(d, grad(-56, 56, WHITE, (246, 248, 255), (210, 216, 238), x=True), w=1.8); p.curve([(-42, -2), (-46, 20), (-44, 50)], None, (206, 212, 234), 1.7); p.curve([(43, 4), (47, 28), (44, 56)], None, (190, 198, 224), 1.7); [p.ell(sd * 40, 51, 5.4, 3, (255, 150, 170), None, a=.5, blur=.8) for sd in (-1, 1)]

@outfit("jester", (150, 60, 170), "jesterhat", tags="Fasching, Rosenmontag, carnival, April fools")
def _(p, part, C):
    o = (255, 150, 60)
    if part == "legs": trousers(p, C); p.c.save(); p.c.clipRect(skia.Rect.MakeLTRB(0, 90, 60, 128)); trousers(p, o); p.c.restore(); shoes(p, o, None, "clog"); [p.ell(22 * sd + sd * 13, 132, 2.6, None, GOLD, w=1) for sd in (-1, 1)]
    if part == "body": p.rr(0, 40, 60, 120, 0, o, None); [p.poly([(x, y - 7), (x + 5.4, y), (x, y + 7), (x - 5.4, y)], o if x < 0 else C, None) for x in (-30, -18, 18, 30) for y in (80, 97)]; p.line([(0, 60), (0, 112)], INK, 1.4); buttons(p, WHITE, 0, (84, 93, 102), 2.2)
    if part == "neck": [p.poly([(x - 6, 65), (x + 6, 65), (x * 1.16, 82 - abs(x) * .12)], C if k % 2 else o, w=1.3) or p.ell(x * 1.16, 83.4 - abs(x) * .12, 2.2, None, GOLD, w=1) for k, x in enumerate(range(-30, 31, 10))]
@hat("jesterhat")
def _(p):
    for sd, c in ((-1, (150, 60, 170)), (1, (255, 150, 60))): p.path(shape(("M", 0, -12), ("C", sd * 10, -40, sd * 44, -44, sd * 64, -12), ("C", sd * 50, -22, sd * 44, -10, sd * 44, 8), ("Q", sd * 20, 0, 0, 2)), c, w=1.7); p.ell(sd * 65, -9, 4.6, None, GOLD, w=1.3); p.line([(sd * 62, -8), (sd * 68, -8)], INK, 1)
    p.path(shape(("M", -15, -4), ("C", -16, -28, -8, -40, 4, -50), ("C", 2, -38, 16, -24, 15, -4)), (236, 80, 130), w=1.7); p.ell(4.6, -51, 4.6, None, GOLD, w=1.3); band(p, GOLD, 44, -3, 7, -5)

@outfit("hippie", (250, 236, 210), "flowerband", cuff=(230, 120, 80), tags="Mauerpark, flea market, 420, festivals, Fusion")
def _(p, part, C):
    if part == "legs": trousers(p, (104, 128, 160), wide=5.5, hem=(230, 120, 80)); shoes(p, LEATHER, (90, 56, 36), "clog")
    if part == "body":
        for k in range(7, 0, -1): p.ell(0, 88, 5.4 * k, 4.8 * k, ((255, 140, 90), (255, 200, 110), (240, 110, 150), (190, 120, 210), (120, 200, 180), (255, 200, 110), (255, 140, 90))[k - 1], None, a=.92)
        [p.line([(0, 88), (50 * math.cos(a), 88 + 50 * math.sin(a))], (255, 250, 240), 1.5, .55) for a in [j * math.pi / 6 + .2 for j in range(12)]]
    if part == "over": [p.poly([(sd * 20, 60), (sd * 45, 62), (sd * 44, 98), (sd * 24, 104)], (150, 98, 60), w=1.4) for sd in (-1, 1)]; [p.line([(sd * (25 + 4.6 * j), 103 - 1.4 * j), (sd * (25 + 4.8 * j), 113 - 1.4 * j)], (150, 98, 60), 2) for sd in (-1, 1) for j in range(5)]
    if part == "neck": p.curve([(-15, 68), (0, 86), (15, 68)], None, (110, 70, 44), 1.5); p.ell(0, 90, 6, None, None, INK, 3.4); p.ell(0, 90, 6, None, None, GOLD, 1.9); p.line([(0, 84), (0, 96)], GOLD, 1.8); p.line([(0, 90), (-4.2, 94)], GOLD, 1.8); p.line([(0, 90), (4.2, 94)], GOLD, 1.8)
    if part == "face": glasses(p, (200, 130, 70), (255, 150, 90), 10, "round", 1.8, .6)
@hat("flowerband")
def _(p): headband(p, (236, 120, 84), (255, 214, 150)); flower(p, 27, 6, 6, (255, 130, 170), (255, 226, 130)); flower(p, 38, 13, 4.4, WHITE, (255, 190, 110)); [p.curve([(sd * 44, 12), (sd * 49, 40), (sd * 46, 66)], None, INK, 7) or p.curve([(sd * 44, 12), (sd * 49, 40), (sd * 46, 66)], None, (190, 140, 84), 4.8) for sd in ()]

@outfit("witch", (74, 46, 104), "witchhat", cuff=(150, 220, 90), tags="Halloween, Walpurgisnacht, 30 April")
def _(p, part, C):
    if part == "legs": socks(p, (74, 46, 104), 102); [p.line([(19 * sd - 9, y), (19 * sd + 9, y)], (255, 150, 60), 3.4) for sd in (-1, 1) for y in (106, 113, 120, 127)]; shoes(p, (36, 28, 44), (90, 76, 104), "dress")
    if part == "body": [p.line([(-5, 76 + 5 * j), (5, 79 + 5 * j)], (150, 220, 90), 1.4) for j in range(3)]
    if part == "over": p.poly([(-37, 92), (-46, 108), (-50, 118), (-40, 113), (-34, 122), (-25, 114), (-16, 123), (-7, 115), (0, 124), (8, 115), (17, 123), (26, 114), (35, 122), (41, 113), (50, 118), (46, 108), (37, 92), (0, 104)], C, w=1.6); p.curve([(-39, 93), (0, 101), (39, 93)], None, INK, 7); p.curve([(-39, 93), (0, 101), (39, 93)], None, (36, 28, 44), 5); p.rr(-6, 95, 6, 105, 1.2, (150, 220, 90), w=1.3); p.rr(-3, 97.6, 3, 102.4, .8, (36, 28, 44), None)
    if part == "neck": p.path(shape(("M", -35, 62), ("Q", 0, 84, 35, 62), ("L", 39, 76), ("L", 28, 76), ("L", 22, 84), ("L", 12, 80), ("L", 0, 88), ("L", -12, 80), ("L", -22, 84), ("L", -28, 76), ("L", -39, 76)), (104, 70, 140), w=1.4)
@hat("witchhat")
def _(p): p.ell(0, 3, 64, 9.5, (54, 36, 76)); p.path(shape(("M", -37, 1), ("C", -28, -22, -22, -40, -8, -52), ("C", 2, -62, 22, -62, 34, -48), ("C", 22, -50, 16, -44, 20, -36), ("C", 28, -24, 34, -10, 37, 1), ("Q", 0, 9, -37, 1)), (74, 46, 104), w=1.7); [p.curve(q, None, (44, 28, 64), 1.5) for q in ([(-10, -44), (2, -40), (14, -42)], [(-18, -28), (-6, -25)])]; band(p, (255, 150, 60), 37, -9, 0, 4); p.rr(-7, -9, 7, 5, 1.4, (150, 220, 90), w=1.3); p.rr(-3.6, -5.6, 3.6, 1.6, 1, (255, 150, 60), None)

@outfit("pumpkin", (240, 130, 36), "pumpkinstem", sleeve=(60, 46, 70), tags="Halloween, pumpkin season, autumn")
def _(p, part, C):
    if part == "legs": trousers(p, (60, 46, 70)); shoes(p, (40, 32, 48), (110, 96, 124), "dress")
    if part == "over":
        [p.ell(x, 94, w, 31 - abs(x) * .1, c, w=1.6) for x, w, c in ((-36, 22, dark(C, .14)), (36, 22, dark(C, .2)), (-20, 21, C), (20, 21, dark(C, .06)), (0, 19, light(C, .12)))]
        g = (255, 226, 110); [p.poly([(sd * 21 - 8, 90), (sd * 21 + 8, 90), (sd * 21 - sd * 2, 78)], g, (120, 50, 16), 2) for sd in (-1, 1)]; p.poly([(-3.6, 96), (3.6, 96), (0, 91)], g, (120, 50, 16), 1.6); p.poly([(-30, 99), (-20, 103), (-16, 99.6), (-10, 105), (-4, 101), (4, 105.6), (9, 101), (16, 104.6), (20, 101.4), (30, 99), (21, 112), (10, 116), (6, 111.6), (0, 117), (-7, 112), (-12, 116), (-22, 111)], g, (120, 50, 16), 2)
@hat("pumpkinstem")
def _(p): p.curve([(-44, 4), (-30, -8), (-12, -11), (12, -11), (30, -8), (44, 4), (30, 3), (22, 10), (10, 3), (0, 9), (-10, 3), (-22, 10), (-30, 3)], (110, 150, 70), close=True); p.path(shape(("M", -7, -9), ("C", -5, -20, -8, -28, -14, -33), ("L", -3, -38), ("C", 4, -30, 6, -20, 8, -9)), (134, 120, 64)); p.curve([(-1, -10), (1, -22), (-6, -33)], None, (90, 80, 40), 1.3); p.curve([(10, -12), (22, -18), (26, -28), (34, -24), (30, -18), (38, -14)], None, INK, 3.2); p.curve([(10, -12), (22, -18), (26, -28), (34, -24), (30, -18), (38, -14)], None, (110, 150, 70), 1.8)

# ================================================================== stories
@outfit("superhero", (126, 60, 200), "heromask", cuff=(255, 110, 70), glove=(255, 110, 70), tags="money saved, hacks, we fixed it")
def _(p, part, C):
    if part == "back": p.path(shape(("M", -32, 62), ("C", -48, 84, -72, 104, -78, 124), ("Q", -58, 118, -50, 127), ("Q", -24, 120, 0, 126), ("Q", 24, 120, 50, 127), ("Q", 60, 117, 80, 120), ("C", 70, 100, 48, 84, 32, 62)), (255, 110, 70)); [p.curve([(sd * 32, 74), (sd * 46, 100), (sd * 52, 122)], None, (196, 70, 44), 1.6) for sd in (-1, 1)]
    if part == "legs": trousers(p, C); shoes(p, (255, 110, 70), (160, 50, 40), "boot")
    if part == "body": waist(p, (255, 110, 70), 99, (255, 236, 200), None); p.poly([(-15, 77), (15, 77), (19, 83), (0, 98), (-19, 83)], (255, 236, 200), w=1.6); p.text(0, 84.6, "B", 15, (226, 70, 50))
    if part == "neck": rim(p, (255, 110, 70), 31, 10, 64, 6)
@hat("heromask")
def _(p): d = skia.Path(); d.addPath(shape(("M", -45.5, 21), ("Q", -24, 11, 0, 18), ("Q", 24, 11, 45.5, 21), ("Q", 44, 40, 24, 42.5), ("Q", 8, 42, 0, 34), ("Q", -8, 42, -24, 42.5), ("Q", -44, 40, -45.5, 21))); d.addOval(skia.Rect.MakeLTRB(-30.5, 17.5, -7.5, 40.5)); d.addOval(skia.Rect.MakeLTRB(7.5, 17.5, 30.5, 40.5)); d.setFillType(skia.PathFillType.kEvenOdd); p.path(d, (255, 110, 70), w=1.4)

@outfit("astronaut", (246, 248, 252), "spacehelmet", cuff=(240, 120, 60), glove=(214, 220, 232), tags="space, Planetarium, ILA, moon, big news")
def _(p, part, C):
    if part == "back": p.rr(-46, 44, 46, 108, 9, (206, 212, 226)); [p.line([(sd * 40, 52), (sd * 40, 100)], (150, 156, 176), 2) for sd in (-1, 1)]
    if part == "legs": trousers(p, C, wide=1.6); [p.rr(19 * sd - 10.6, 113, 19 * sd + 10.6, 117.4, 1, (240, 120, 60), w=1.1) for sd in (-1, 1)]; shoes(p, (226, 230, 240), (130, 136, 156), "boot")
    if part == "body": [p.curve([(-46, y), (0, y + 3), (46, y)], None, (214, 220, 232), 1.3) for y in (70, 104)]
    if part == "over": p.rr(-18, 82, 18, 101, 3, (226, 230, 240), w=1.4); [p.ell(x, 88, 2.5, None, c, w=1) for x, c in ((-11, (236, 70, 70)), (-3.6, (255, 196, 60)), (3.8, (90, 200, 140)))]; p.rr(-13, 93, 5, 98, 1, (50, 54, 72), w=1); p.line([(-11, 96), (-7, 94.6), (-4, 96.6), (0, 94), (3, 95.6)], (120, 255, 190), 1); p.ell(12, 93, 3, None, SILVER, w=1); q = [(18, 92), (29, 98), (34, 88), (30, 76)]; p.curve(q, None, INK, 4.6); p.curve(q, None, (240, 120, 60), 2.8); p.rr(-33, 75, -21, 83, 1, (240, 120, 60), w=1); p.text(-27, 79, "30", 6, WHITE)
@hat("spacehelmet")
def _(p): p.ell(0, 68, 42, 8, (206, 212, 226), w=1.7); d = oval(0, 27, 60, 46); p.path(d, (214, 234, 250), None, a=.07); p.path(d, None, INK, 4.6); p.path(d, None, (246, 248, 252), 2.6); p.curve([(-46, 16), (-38, -2), (-20, -12)], None, WHITE, 5, a=.75); p.curve([(-49, 30), (-48.6, 25)], None, WHITE, 4.4, a=.75); p.curve([(40, 50), (48, 40), (51, 28)], None, WHITE, 2, a=.5); [p.rr(sd * 60 - 5, 18, sd * 60 + 5, 40, 4, (240, 120, 60), w=1.5) for sd in (-1, 1)]; p.line([(61, 18), (65, -8)], INK, 2.4); p.ell(65, -10, 3, None, (236, 70, 70), w=1.2)

@outfit("robot", (176, 190, 200), "robothead", rings=(130, 142, 156), glove=(240, 120, 70), tags="AI, apps, tech news, digital offices")
def _(p, part, C):
    if part == "back": p.rr(-46, 2, 46, 70, 8, (52, 62, 78), None)
    if part == "legs": trousers(p, (150, 164, 176)); [[p.line([(19 * sd - 9, y), (19 * sd + 9, y)], (104, 116, 132), 1.7) for y in (107, 113, 119, 125)] for sd in (-1, 1)]; shoes(p, (240, 120, 70), (90, 96, 112), "boot")
    if part == "over":
        d = skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-45, 62, 45, 118), 7, 7)); p.path(d, grad(-45, 45, light(C, .4), C, dark(C, .2), x=True), w=1.8); [p.ell(x, y, 1.6, None, (120, 132, 148), w=.8) for x in (-39, 39) for y in (84, 112)]; p.rr(-27, 80, 27, 100, 3, (36, 46, 60), w=1.5); p.line([(-23, 91), (-14, 91), (-10, 84), (-4, 97), (1, 88), (5, 91), (23, 91)], (110, 255, 200), 1.7)
        [p.rr(x - 4, 104.5, x + 4, 111, 1.4, c, w=1.1) for x, c in ((-20, (240, 90, 80)), (-8, (255, 190, 70)), (4, (100, 210, 160)))]; p.ell(19, 107.6, 5, None, (246, 248, 252), w=1.2); p.line([(19, 107.6), (22, 104.6)], RED, 1.4)
@hat("robothead")
def _(p): p.line([(0, -14), (0, -30)], INK, 4); p.line([(0, -14), (0, -30)], (176, 190, 200), 2); p.ell(0, -33, 5, None, (240, 90, 80), w=1.4); p.ell(-1.5, -34.5, 1.4, None, WHITE, None); d = skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-53, -15, 53, 71), 13, 13)); d.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-41, 6, 41, 64), 15, 15)); d.setFillType(skia.PathFillType.kEvenOdd); p.path(d, grad(-53, 53, (226, 234, 240), (176, 190, 200), (130, 144, 158), x=True), w=1.7); [p.rr(sd * 55 - 4.6, 20, sd * 55 + 4.6, 42, 3, (240, 120, 70), w=1.4) for sd in (-1, 1)]; [p.ell(x, y, 1.9, None, (120, 132, 148), w=.9) for x in (-46, 46) for y in (-7, 64)]; [p.line([(x, -9), (x, -1)], (110, 122, 138), 1.9) for x in (-12, -4, 4, 12)]

@outfit("ninja", (48, 44, 62), "ninjahood", cuff=(200, 60, 70), tags="insider tricks, avoid the queue, secret exits")
def _(p, part, C):
    if part == "back": p.c.save(); p.c.rotate(38, 0, 60); p.rr(-4, -2, 4, 40, 2, (200, 60, 70)); p.ell(0, 26, 9, 2.8, GOLD); p.rr(-3.6, 28, 3.6, 110, 2, (34, 30, 44)); p.c.restore()
    if part == "legs": trousers(p, C); [[p.line([(19 * sd - 9, y), (19 * sd + 9, y + 3)], (200, 60, 70), 1.9) for y in (113, 118, 123)] for sd in (-1, 1)]; shoes(p, (38, 34, 50), (90, 84, 110), "paw")
    if part == "body": p.poly([(-16, 58), (-6, 58), (14, 92), (4, 96)], (78, 72, 98), w=1.2); p.poly([(16, 58), (6, 58), (-14, 92), (-4, 96)], (78, 72, 98), w=1.2); p.curve([(-46, 95), (0, 100), (46, 95)], None, INK, 9); p.curve([(-46, 95), (0, 100), (46, 95)], None, (200, 60, 70), 6.6)
    if part == "over": p.path(shape(("M", 9, 100), ("L", 18, 99), ("L", 24, 119), ("L", 15, 121)), (200, 60, 70), w=1.3); p.star(-22, 82, 1, SILVER); p.poly([(-24 + (7 if k % 2 == 0 else 2.3) * math.sin(k * math.pi / 4), 99 - (7 if k % 2 == 0 else 2.3) * math.cos(k * math.pi / 4)) for k in range(8)], SILVER, w=1.1); p.ell(-24, 99, 1.3, None, INK, None)
@hat("ninjahood")
def _(p): hood(p, (48, 44, 62), None); p.curve([(-52, 9), (0, -3), (52, 9)], None, INK, 9); p.curve([(-52, 9), (0, -3), (52, 9)], None, (200, 60, 70), 6.6); p.rr(-15, -7, 15, 5, 1.6, SILVER, w=1.3); p.text(0, -1, "30", 8.4, (60, 60, 80)); p.path(shape(("M", 50, 7), ("Q", 64, 2, 76, 10), ("Q", 64, 12, 52, 13)), (200, 60, 70), w=1.3); p.path(shape(("M", 50, 9), ("Q", 64, 16, 70, 28), ("Q", 56, 22, 49, 14)), (170, 44, 56), w=1.3)

@outfit("king", (116, 44, 130), "kingcrown", cuff=(250, 248, 240), tags="Charlottenburg, Sanssouci, palaces, number one")
def _(p, part, C):
    def ermine(p, pts, w): p.curve(pts, None, INK, w + 2.4); p.curve(pts, None, (252, 250, 244), w)
    if part == "back": p.path(shape(("M", -34, 62), ("C", -56, 90, -66, 112, -70, 130), ("Q", 0, 140, 70, 130), ("C", 66, 112, 56, 90, 34, 62)), (190, 36, 66)); ermine(p, [(-69, 128), (-36, 134), (0, 135.4), (36, 134), (69, 128)], 7); [p.ell(x, 133 - .0012 * x * x, 1, 2, INK, None) for x in range(-60, 61, 12)]
    if part == "legs": trousers(p, (250, 236, 214), long=.5); socks(p, WHITE, 113); shoes(p, (60, 36, 60), GOLD, "dress"); [p.rr(22 * sd - 4, 126, 22 * sd + 4, 131, 1, GOLD, w=1) for sd in (-1, 1)]
    if part == "body": p.rr(-5, 50, 5, 112, 0, GOLD, w=1.2); [p.ell(0, y, 2.4, None, (226, 50, 80), w=.9) for y in (84, 93, 102)]; [flower(p, sd * x, y, 2.4, (190, 120, 200), GOLD, 4, .6) for sd in (-1, 1) for x, y in ((16, 84), (28, 92), (17, 100))]; waist(p, (190, 36, 66), 107)
    if part == "neck": [p.ell(-35 * math.cos(a), 63 + 13 * math.sin(a), 7, 6.2, (252, 250, 244), w=1.3) for k in range(9) for a in [math.pi * k / 8]]; [p.ell(-35 * math.cos(a), 64 + 13 * math.sin(a), 1, 2, INK, None) for k in range(9) for a in [math.pi * k / 8]]; chain(p, GOLD, 15, 73, 12, 1.5, 9); p.ell(0, 88, 4.6, None, GOLD, w=1.2); p.ell(0, 88, 2.2, None, (226, 50, 80), None)
@hat("kingcrown")
def _(p): p.path(shape(("M", -33, -4), ("C", -40, -28, -20, -38, 0, -38), ("C", 20, -38, 40, -28, 33, -4)), (190, 36, 66)); [p.curve(q, None, INK, 6.6) or p.curve(q, None, GOLD, 4.4) for q in ([(-38, -4), (-42, -26), (-20, -38), (0, -40)], [(38, -4), (42, -26), (20, -38), (0, -40)], [(0, -4), (0, -40)])]; p.ell(0, -44, 5.4, None, GOLD, w=1.4); p.line([(0, -48), (0, -57)], INK, 4.6); p.line([(-4.4, -53.4), (4.4, -53.4)], INK, 4.6); p.line([(0, -48), (0, -57)], GOLD, 2.6); p.line([(-4.4, -53.4), (4.4, -53.4)], GOLD, 2.6); band(p, GOLD, 41, -11, 0, 4); [p.ell(x, -4 - abs(x) * .05, 2.6, None, c, w=.9) for x, c in ((-29, (120, 230, 200)), (-14.5, (226, 50, 80)), (0, (120, 230, 200)), (14.5, (226, 50, 80)), (29, (120, 230, 200)))]; [p.ell(x, 4.6 - abs(x) * .03, 5.4, 4.8, (252, 250, 244), w=1.2) for x in range(-40, 41, 8)]; [p.ell(x, 5 - abs(x) * .03, .9, 1.7, INK, None) for x in range(-36, 37, 12)]

@outfit("knight", (190, 198, 212), "knighthelmet", rings=(140, 148, 168), glove=(150, 158, 178), tags="Spandau Citadel, medieval markets, castles")
def _(p, part, C):
    if part == "back": p.ell(0, 30, 48, 42, (70, 76, 96), None)
    if part == "legs": trousers(p, C); [p.ell(19 * sd, 114, 8.4, 6.4, light(C, .3), w=1.3) for sd in (-1, 1)]; shoes(p, (160, 168, 188), (90, 96, 116), "boot")
    if part == "body": d = BODY; p.ell(-16, 78, 9, 5, WHITE, None, a=.7)
    if part == "over":
        d = shape(("M", -25, 66), ("L", 25, 66), ("L", 29, 116), ("L", 15, 122), ("L", 0, 117), ("L", -15, 122), ("L", -29, 116)); p.path(d, WHITE, w=1.6); p.c.save(); p.c.clipPath(d, True); p.rr(0, 50, 40, 94, 0, (200, 50, 60), None); p.rr(-40, 94, 0, 130, 0, (200, 50, 60), None); p.c.restore(); p.path(d, None, w=1.6); p.curve([(-38, 99), (0, 104), (38, 99)], None, INK, 6.4); p.curve([(-38, 99), (0, 104), (38, 99)], None, LEATHER, 4.2); p.rr(-4, 99.6, 4, 107, 1, GOLD, w=1.1)
        p.ell(-9.6, 85, 5, 4.4, FUR, w=1.1); [p.ell(-9.6 + sd * 3.8, 81.4, 1.8, None, FUR, w=.9) for sd in (-1, 1)]; p.ell(-9.6, 86.4, 2.2, 1.6, MUZ, None); [p.ell(-9.6 + sd * 1.9, 84, .6, None, INK, None) for sd in (-1, 1)]; [p.ell(sd * 35, 73, 12, 9, light(C, .25), w=1.5) or p.ell(sd * 37, 70, 5, 2.6, WHITE, None, a=.8) for sd in (-1, 1)]
@hat("knighthelmet")
def _(p): p.curve([(2, -34), (-6, -56), (-28, -58), (-44, -40), (-52, -18), (-40, -28), (-26, -38), (-8, -36)], (200, 50, 60), close=True); [p.curve([(-4, -40), (-20 - 5 * j, -50 + 5 * j), (-40, -36 + 6 * j)], None, (240, 130, 130), 1.3) for j in range(2)]; d = skia.Path(); d.addOval(skia.Rect.MakeLTRB(-54, -36, 54, 74)); d.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-40, 8, 40, 65), 22, 24)); d.setFillType(skia.PathFillType.kEvenOdd); p.path(d, grad(-54, 54, (236, 240, 248), (190, 198, 212), (126, 134, 156), x=True), w=1.8); p.path(shape(("M", -50, 5), ("Q", 0, -27, 50, 5), ("Q", 48, 11, 44, 12), ("Q", 0, -9, -44, 12), ("Q", -48, 11, -50, 5)), (160, 168, 188), w=1.5); [p.line([(x - 5, -7.4 + .006 * x * x), (x + 5, -7.4 + .006 * (x + 3) ** 2)], INK, 2) for x in (-22, 0, 20)]; p.line([(0, -35), (0, -18)], (126, 134, 156), 2.4); [p.ell(sd * 49, 20, 4, None, GOLD, w=1.3) for sd in (-1, 1)]

@outfit("wizard", (92, 52, 150), "wizardhat", cuff=(255, 206, 90), tags="tricks, magic, escape rooms, tax tips")
def _(p, part, C):
    if part == "legs": shoes(p, (140, 60, 90), None, "clog")
    if part == "over": d = shape(("M", -39, 86), ("C", -46, 104, -50, 116, -52, 127), ("Q", 0, 136, 52, 127), ("C", 50, 116, 46, 104, 39, 86), ("Q", 0, 112, -39, 86)); p.path(d, C, w=1.7); p.curve([(-51, 125), (0, 133.4), (51, 125)], None, (255, 206, 90), 2.6); [p.star(x, y, r, (255, 226, 130)) for x, y, r in ((-34, 112, 3.6), (-18, 120, 2.6), (14, 121, 3.4), (33, 110, 3), (20, 107, 1.8))]; p.ell(-3, 113, 4.6, None, (255, 226, 130), None); p.ell(-.8, 112, 3.9, None, C, None); p.curve([(-41, 92), (0, 99), (41, 92)], None, INK, 5.4); p.curve([(-41, 92), (0, 99), (41, 92)], None, (255, 206, 90), 3.4)
    if part == "body": [p.star(x, y, r, (255, 226, 130)) for x, y, r in ((-28, 80, 2.8), (27, 82, 3.2), (33, 74, 1.8))]
    if part == "face":
        d = shape(("M", -31, 48), ("C", -24, 50, -18, 46, -15, 47), ("Q", -12, 58, 0, 60), ("Q", 12, 58, 15, 47), ("C", 18, 46, 24, 50, 31, 48), ("C", 31, 70, 16, 84, 2, 100), ("C", -8, 88, -30, 72, -31, 48)); p.path(d, (240, 240, 250), w=1.5); [p.curve(q, None, (196, 200, 222), 1.4) for q in ([(-20, 58), (-12, 72), (-2, 86)], [(20, 58), (13, 72), (4, 88)], [(-6, 64), (-3, 74), (1, 82)], [(7, 64), (5, 74), (3, 80)])]
@hat("wizardhat")
def _(p): p.ell(0, 3, 58, 9, (70, 38, 120)); p.path(shape(("M", -37, 1), ("C", -24, -20, -18, -44, 6, -66), ("C", 4, -50, 14, -44, 10, -38), ("C", 24, -26, 32, -12, 37, 1), ("Q", 0, 9, -37, 1)), (92, 52, 150), w=1.7); [p.star(x, y, r, (255, 226, 130)) for x, y, r in ((-12, -18, 4), (12, -15, 3), (-1, -36, 3.4), (20, -6, 2.2), (-24, -5, 2.4))]; band(p, (255, 206, 90), 37, -3, 2, 4)

@outfit("groom", (222, 226, 236), "tophatgrey", cuff=WHITE, tags="weddings, Standesamt, tax class, spring")
def _(p, part, C):
    if part == "legs": trousers(p, (120, 126, 146), stripe=(92, 98, 118)); shoes(p, (30, 28, 38), (90, 86, 104), "dress")
    if part == "body": vee(p, WHITE, 15, 92); [p.poly([(sd * 15, 62), (sd * 10, 62), (0, 90), (0, 102), (sd * 13, 96)], (255, 214, 220), w=1.2) for sd in (-1, 1)]; lapels(p, (200, 206, 220), 15, 101, 25); buttons(p, (150, 156, 176), 3, (104,), 1.6)
    if part == "over": flower(p, 24, 82, 4, WHITE, (255, 220, 150), 6, .8); flower(p, 29, 86, 3, (255, 170, 190), (255, 230, 170), 5, .8); p.ell(20, 87, 3.4, 1.6, (130, 170, 110), w=.8); p.path(shape(("M", -12, 97), ("Q", -40, 104, -43, 124), ("L", -29, 127), ("Q", -24, 110, -4, 103)), C, w=1.5) if 0 else None
    if part == "neck": p.path(shape(("M", -5, 69), ("L", 5, 69), ("Q", 9, 78, 6, 85), ("Q", 0, 88, -6, 85), ("Q", -9, 78, -5, 69)), (255, 190, 200), w=1.3); p.ell(0, 76, 1.8, None, WHITE, w=.8); collar(p, WHITE, 12, 5)
@hat("tophatgrey")
def _(p): p.path(shape(("M", -31, 2), ("L", -35, -46), ("Q", 0, -53, 35, -46), ("L", 31, 2)), grad(-35, 35, (226, 230, 240), (190, 196, 212), (150, 156, 176), x=True)); p.ell(0, -47, 35, 4.6, (236, 240, 248)); p.poly([(-32, -14), (32, -14), (31, 0), (-31, 0)], (255, 190, 200), w=1.2); p.ell(0, 3, 53, 7.6, (200, 206, 220)); flower(p, 23, -8, 4, WHITE, (255, 220, 150), 6, .9)

@outfit("bride", (255, 252, 250), "veil", sleeve=FUR, tags="weddings, Standesamt, bridal shops, love")
def _(p, part, C):
    if part == "legs": shoes(p, WHITE, (255, 190, 206), "dress")
    if part == "body": p.curve([(-46, 50), (-30, 76), (-12, 70), (0, 77), (12, 70), (30, 76), (46, 50)], FUR, w=1.3); [p.arc(x, y, 3.2, 2.6, 0, 180, (226, 214, 222), 1.1) for y in (84, 91) for x in range(-36, 37, 8)]
    if part == "over":
        [p.path(shape(("M", -38, y0), ("C", -46, y0 + 8, -50 - g, y0 + 14, -52 - g, y1), *[("Q", -52 - g + (104 + 2 * g) * (k + .5) / 8, y1 + 7, -52 - g + (104 + 2 * g) * (k + 1) / 8, y1) for k in range(8)], ("C", 50 + g, y0 + 14, 46, y0 + 8, 38, y0), ("Q", 0, y0 + 11, -38, y0)), c, w=1.5) for y0, y1, g, c in ((98, 124, 6, (255, 246, 246)), (95, 113, 1, (255, 252, 250)))]; p.curve([(-39, 95), (0, 103), (39, 95)], None, INK, 6); p.curve([(-39, 95), (0, 103), (39, 95)], None, (255, 190, 206), 4); bowtie(p, (255, 190, 206), 101, .9)
    if part == "neck": [p.ell(-20 * math.cos(a), 67 + 9 * math.sin(a), 2, None, WHITE, w=.9) for k in range(11) for a in [math.pi * (.08 + .84 * k / 10)]]
@hat("veil")
def _(p):
    for sd in (-1, 1): d = shape(("M", sd * 4, -16), ("C", sd * 40, -20, sd * 64, 20, sd * 64, 84), ("Q", sd * 58, 92, sd * 50, 86), ("Q", sd * 44, 92, sd * 42, 84), ("C", sd * 50, 40, sd * 46, 12, sd * 30, 2)); p.path(d, WHITE, None, a=.72); p.path(d, None, (190, 180, 200), w=1.3); p.curve([(sd * 30, -8), (sd * 52, 24), (sd * 55, 80)], None, (226, 220, 234), 1.5)
    for k, (x, c) in enumerate(((-30, WHITE), (-20, (255, 190, 206)), (-10, WHITE), (0, (255, 170, 190)), (10, WHITE), (20, (255, 190, 206)), (30, WHITE))): flower(p, x, -9 + .011 * x * x, 4.8, c, (255, 224, 160), 6, .9)

@outfit("grandma", (186, 150, 200), "headscarf", cuff=(150, 112, 168), tags="Berliner Oma, neighbours, Kaffee und Kuchen, Schnauze")
def _(p, part, C):
    if part == "legs": socks(p, (222, 190, 160), 112); shoes(p, (150, 112, 168), None, "slipper")
    if part == "body": opening(p, (252, 244, 236), 11); [flower(p, x, y, 1.8, (240, 130, 150), (255, 220, 130), 5, .5) for x, y in ((-5, 78), (4, 84), (-4, 91), (5, 98), (-3, 105))]; [p.line([(sd * x, 56), (sd * x * 1.1, 112)], dark(C, .14), 1.1) for sd in (-1, 1) for x in (17, 22, 27, 32, 37)]; buttons(p, GOLD, 14, (84, 92, 100), 1.7)
    if part == "over": p.path(shape(("M", -38, 97), ("C", -44, 106, -46, 114, -46, 121), ("Q", 0, 129, 46, 121), ("C", 46, 114, 44, 106, 38, 97), ("Q", 0, 110, -38, 97)), (130, 90, 110), w=1.5); [p.line([(x, 106 - abs(x) * .06), (x * 1.12, 123 - abs(x) * .03)], (100, 66, 86), 1.2) for x in (-30, -18, -6, 6, 18, 30)]; p.path(shape(("M", -30, 98), ("L", -14, 100), ("L", -11, 113), ("L", -33, 112)), (120, 76, 50), w=1.4); p.arc(-22, 99, 6.4, 8, 180, 360, INK, 3.4); p.arc(-22, 99, 6.4, 8, 180, 360, (120, 76, 50), 1.8); p.rr(-24, 103, -20, 107, .8, GOLD, w=.9)
    if part == "neck": [p.ell(-16 * math.cos(a), 69 + 9 * math.sin(a), 1.9, None, WHITE, w=.8) for k in range(9) for a in [math.pi * (.1 + .8 * k / 8)]]
    if part == "face": p.c.save(); p.c.translate(0, 5); glasses(p, (200, 150, 70), None, 9.6, "round", 1.9); p.c.restore()
@hat("headscarf")
def _(p):
    d = skia.Path(); d.addPath(shape(("M", -51, 54), ("C", -62, 10, -44, -19, 0, -19), ("C", 44, -19, 62, 10, 51, 54), ("Q", 30, 74, 0, 76), ("Q", -30, 74, -51, 54))); d.addOval(skia.Rect.MakeLTRB(-41, 5, 41, 69)); d.setFillType(skia.PathFillType.kEvenOdd); p.path(d, (222, 92, 110), w=1.7)
    with inside(p, d): [flower(p, x, y, 3.2, (255, 236, 226), (255, 206, 120), 5, .6) for x, y in ((-46, 20), (-38, 0), (-20, -10), (0, -6), (20, -11), (38, 0), (47, 20), (-48, 40), (48, 41), (-40, 58), (40, 58))]
    [p.ell(x, y, 6.6, 5.4, (226, 228, 238), w=1.3) for x, y in ((-22, 9), (-11, 5.6), (0, 4.6), (11, 5.6), (22, 9))]; p.ell(0, 73, 5, 4, (200, 70, 92), w=1.4); [p.path(shape(("M", sd * 2, 74), ("Q", sd * 16, 72, sd * 19, 84), ("Q", sd * 8, 84, 0, 77)), (222, 92, 110), w=1.4) for sd in (-1, 1)]
