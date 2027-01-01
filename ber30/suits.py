"""36 more costumes (1 Jan 2027): Berlin things, things from home, food, animals, characters. How an outfit works: wardrobe.py.
Berlin things are drawn from photos in assets/photos: S-Bahn class 483 (ochre body, black front, red skirt), the yellow double-decker of bus 100, the Brandenburg Gate (six columns, stepped attic, green quadriga), the Wall at the East Side Gallery (round pipe on top), Currywurst on its paper tray."""
from .tailor import *
from .wardrobe import outfit, hat, HOODS

def box(p, d, col, k=.12, to=(60, 124)): p.path(d, grad(to[0], to[1], light(col, .16), col), w=1.8); shade(p, d, k); p.path(d, None, w=1.8)
def hair(p, pts, col): p.curve(pts, col, close=True)
def rrp(x0, y0, x1, y1, r): return skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y0, x1, y1), r, r))
def face(p, x, y, s=1, out=INK): [p.ell(x + sd * 4 * s, y, 1 * s, 1.5 * s, out, None) for sd in (-1, 1)]; p.arc(x, y + 1.6 * s, 2.6 * s, 2.4 * s, 20, 160, out, 1.1 * s)

# ================================================================== Berlin
@outfit("currywurst", (250, 246, 238), "fries", sleeve=FUR, tags="Currywurst, Imbiss, snacks, street food, Konnopke")
def _(p, part, C):
    if part == "legs": paws(p)
    if part == "over":          # the paper tray with sausage, sauce and curry powder
        p.path(shape(("M", -50, 84), ("Q", 0, 74, 50, 84), ("L", 48, 94), ("L", -48, 94)), (236, 228, 214), w=1.5); r = random.Random(5)
        for x, y in ((-36, 86), (-22, 82), (-8, 85), (7, 81), (21, 85), (35, 84), (-29, 92), (-14, 92), (1, 91), (15, 92), (29, 92)): p.ell(x, y, 8.6, 6.6, (176, 92, 54), w=1.4); p.ell(x - .6, y - .8, 6, 4.3, (232, 168, 124), None)
        p.path(shape(("M", -34, 82), ("C", -22, 74, -10, 84, 2, 77), ("C", 14, 72, 30, 78, 33, 84), ("C", 34, 94, 20, 88, 16, 95), ("C", 8, 98, 4, 88, -6, 92), ("C", -16, 98, -36, 94, -34, 82)), (206, 52, 32), w=1.4); p.curve([(-24, 82), (-8, 83), (6, 81), (20, 82)], None, (250, 120, 84), 2.2, a=.8); [p.ell(r.uniform(-28, 28), r.uniform(80, 91), .9, None, (250, 190, 70), None) for _ in range(34)]
        d = poly([(-53, 92), (53, 92), (44, 122), (-44, 122)]); box(p, d, C, .1, (92, 122)); p.curve([(-52, 96), (-36, 93), (-18, 97), (0, 93), (18, 97), (36, 93), (52, 96)], None, (214, 206, 192), 2); p.text(0, 110, "CURRY", 14, (206, 52, 32), max_w=60); p.line([(-44, 101), (-38, 120)], (214, 206, 192), 1.3); p.line([(44, 101), (38, 120)], (214, 206, 192), 1.3)
@hat("fries")
def _(p): [(p.c.save(), p.c.rotate(a, x, 0), p.rr(x - 4, -h, x + 4, 4, 1, c, w=1.3), p.line([(x - 1.6, -h + 3), (x - 1.6, 0)], WHITE, 1.2, .5), p.c.restore()) for x, h, a, c in ((-22, 30, -16, (250, 204, 96)), (-12, 40, -7, (246, 194, 84)), (22, 32, 15, (250, 204, 96)), (12, 42, 7, (246, 194, 84)), (0, 36, 0, (255, 214, 112)), (-17, 24, -12, (255, 214, 112)), (17, 25, 11, (255, 214, 112)))]; p.path(shape(("M", -32, -12), ("Q", 0, -2, 32, -12), ("L", 28, 9), ("Q", 0, 15, -28, 9)), WHITE); [p.path(poly([(x, -8 + 3 * (1 - abs(x) / 32)), (x + 7, -8 + 3 * (1 - abs(x + 7) / 32)), (x + 6, 11), (x + .6, 11)]), (224, 62, 48), None) for x in (-26, -11, 4, 19)]; p.path(shape(("M", -32, -12), ("Q", 0, -2, 32, -12), ("L", 28, 9), ("Q", 0, 15, -28, 9)), None)

@outfit("sbahn", (226, 164, 62), None, sleeve=FUR, tags="S-Bahn, Ringbahn, delays, closures, replacement bus")
def _(p, part, C):
    if part == "legs": paws(p)
    if part == "over":
        d = shape(("M", -52, 122), ("L", -53, 76), ("Q", -49, 61, 0, 60), ("Q", 49, 61, 53, 76), ("L", 52, 122)); box(p, d, C)
        with inside(p, d): p.path(shape(("M", -45, 130), ("L", -46, 78), ("Q", -42, 67, 0, 66), ("Q", 42, 67, 46, 78), ("L", 45, 130)), (34, 34, 42), w=1.3); p.poly([(-60, 110), (60, 110), (60, 130), (-60, 130)], (176, 36, 46), w=1.3)
        p.rr(-26, 69, 26, 77.6, 1.5, (20, 20, 26), (90, 90, 104), 1); p.text(-17, 73.4, "S41", 6.6, WHITE); p.text(8, 73.4, "RING", 6.6, (255, 176, 70)); p.path(shape(("M", -39, 81), ("L", 39, 81), ("L", 36, 100), ("Q", 0, 103, -36, 100)), (66, 72, 88), w=1.3); [p.line([(x, 98), (x + 11, 84)], WHITE, 2.4, .3) for x in (-28, 14)]; p.line([(0, 81), (0, 101)], (20, 20, 26), 1.6)
        [p.rr(sd * 36 - 7, 102.6, sd * 36 + 7, 108.4, 1.6, (255, 250, 228), w=1.2) or p.ell(sd * 36, 105.5, 10, 6, (255, 244, 200), None, a=.3, blur=3) for sd in (-1, 1)]; p.text(0, 116, "30", 8, WHITE); p.path(d, None, w=1.8)

@outfit("bus", (252, 200, 40), "buslens", sleeve=FUR, tags="bus 100, night bus, cheap sightseeing, M29")
def _(p, part, C):
    if part == "legs": paws(p)
    if part == "over":          # front of the double-decker
        d = shape(("M", -50, 122), ("L", -51, 66), ("Q", -50, 57, -40, 57), ("L", 40, 57), ("Q", 50, 57, 51, 66), ("L", 50, 122)); box(p, d, C); p.rr(-45, 60, 45, 76, 4, (48, 52, 64), w=1.3); [p.line([(x, 73), (x + 8, 63)], WHITE, 2.2, .32) for x in (-34, 20)]; p.rr(-34, 79, 34, 87, 1.4, (24, 24, 30), w=1.2); p.text(-22, 83.2, "100", 6.8, (255, 190, 70)); p.text(9, 83.2, "TIERGARTEN", 5.8, (255, 190, 70), max_w=38); p.rr(-45, 89.6, 45, 107, 3.4, (56, 62, 76), w=1.3); [p.line([(x, 104), (x + 9, 92)], WHITE, 2.2, .32) for x in (-36, 16)]; p.line([(-2, 106), (-24, 97)], INK, 1.6); p.line([(4, 106), (26, 97)], INK, 1.6); p.rr(18, 91.4, 42, 96, 1, WHITE, w=.8); p.text(30, 93.8, "BÄRLI", 4, INK)
        [p.ell(sd * 38, 114, 5.4, None, (255, 252, 236), w=1.4) or p.ell(sd * 38, 114, 2.6, None, (236, 240, 250), None) for sd in (-1, 1)]; p.rr(-13, 110.6, 13, 117, 1, WHITE, w=1); p.text(0, 114, "B · 30", 5, INK); p.rr(-52, 118.6, 52, 124, 1.6, (48, 48, 56), w=1.4); [(p.line([(sd * 50, 76), (sd * 60, 80)], INK, 3), p.rr(sd * 62 - 4, 78, sd * 62 + 4, 94, 2, (44, 44, 52), w=1.3)) for sd in (-1, 1)]
@hat("buslens")
def _(p): p.path(shape(("M", -30, 8), ("L", -26, -20), ("Q", 0, -28, 26, -20), ("L", 30, 8), ("Q", 0, 16, -30, 8)), (252, 200, 40)); p.ell(0, -9, 13, 9.6, WHITE, w=1.4); p.text(0, -8.6, "H", 14, (60, 60, 70)); p.rr(-31, 4, 31, 11, 3, (48, 48, 56), w=1.3)

@outfit("gate", (232, 206, 152), "quadriga", sleeve=FUR, tags="Brandenburger Tor, sights, tourists, first time in Berlin")
def _(p, part, C):
    if part == "legs": paws(p)
    if part == "over":
        d = poly([(-54, 84), (54, 84), (54, 124), (-54, 124)]); p.path(d, (74, 62, 78), w=1.6)
        for k in range(6): x = -46.5 + 18.6 * k; p.rr(x - 5, 84, x + 5, 124, .6, grad(x - 5, x + 5, light(C, .3), C, dark(C, .24), x=True), w=1.3); [p.line([(x + q, 88), (x + q, 120)], dark(C, .22), .8) for q in (-2.2, 0, 2.2)]; p.rr(x - 6.6, 83, x + 6.6, 87, .6, light(C, .2), w=1); p.rr(x - 6.6, 120, x + 6.6, 124.6, .6, light(C, .1), w=1)
        p.poly([(-57, 72), (57, 72), (55, 84), (-55, 84)], grad(72, 84, light(C, .3), C), w=1.6); [p.rr(x - 2.6, 76, x + 2.6, 81.4, .3, dark(C, .18), None) for x in range(-48, 49, 12)]; p.rr(-52, 62, 52, 72, .6, C, w=1.5); [p.line([(sd * 20, 62 + 2.6 * j), (sd * (30 + 6 * j), 62 + 2.6 * j)], dark(C, .25), 1.1) for sd in (-1, 1) for j in range(1, 4)]; p.rr(-19, 58, 19, 71, .6, light(C, .22), w=1.4); p.rr(-15, 61.6, 15, 68.4, .4, dark(C, .14), None); [p.ell(x, 65, 1.4, 2.2, dark(C, .32), None) for x in range(-12, 13, 4)]
@hat("quadriga")
def _(p):
    G = (126, 178, 158); p.rr(-34, -4, 34, 7, 1.5, (232, 206, 152)); p.rr(-27, -9, 27, -3, 1, light((232, 206, 152), .2), w=1.3)
    p.path(shape(("M", -9, -9), ("Q", -10, -24, -3, -27), ("L", 3, -27), ("Q", 10, -24, 9, -9)), G, w=1.4); p.ell(0, -31, 4.2, None, G, w=1.3); p.line([(8, -12), (8, -52)], INK, 3.4); p.line([(8, -12), (8, -52)], light(G, .2), 1.8); p.ell(8, -47, 4.4, None, None, INK, 3); p.ell(8, -47, 4.4, None, None, light(G, .2), 1.6); p.path(shape(("M", 8, -52), ("Q", 0, -62, -4, -60), ("Q", 2, -55, 8, -52), ("Q", 14, -55, 20, -60), ("Q", 16, -62, 8, -52)), G, w=1.1)
    for sd in (-1, 1):
        for x in (13, 24): p.path(shape(("M", sd * x - 5 * sd, -8), ("L", sd * x - 4 * sd, -18), ("Q", sd * x - 4 * sd, -28, sd * x + 1 * sd, -30), ("L", sd * x + 2 * sd, -33), ("L", sd * x + 4 * sd, -29), ("Q", sd * x + 11 * sd, -25, sd * x + 9 * sd, -22), ("L", sd * x + 4 * sd, -22), ("Q", sd * x + 8 * sd, -14, sd * x + 5 * sd, -8)), G, w=1.3); p.ell(sd * x + 4.4 * sd, -26, .8, None, INK, None); p.line([(sd * x + 5 * sd, -15), (sd * x + 10 * sd, -18), (sd * x + 9 * sd, -12)], INK, 1.5)

@outfit("wall", (206, 204, 200), None, sleeve=FUR, tags="Berlin Wall, East Side Gallery, Mauerweg, history")
def _(p, part, C):
    if part == "legs": paws(p)
    if part == "over":
        d = poly([(-52, 70), (52, 70), (54, 124), (-54, 124)]); p.path(d, C, w=1.8)
        with inside(p, d):
            p.path(shape(("M", -60, 128), ("C", -50, 92, -30, 104, -16, 84), ("C", -4, 72, -30, 62, -60, 66)), (246, 130, 160), None); p.path(shape(("M", -18, 130), ("C", -14, 98, 8, 108, 14, 88), ("C", 20, 74, 44, 84, 62, 72), ("L", 62, 130)), (110, 200, 196), None); p.path(shape(("M", 22, 130), ("C", 24, 108, 44, 112, 62, 96), ("L", 62, 130)), (250, 180, 80), None); p.line([(-19, 68), (-19, 126)], (150, 146, 146), 1.6); p.line([(19, 68), (19, 126)], (150, 146, 146), 1.6)
            p.text(0, 98, "30", 27, WHITE, out=INK, ow=2.4); p.text(0, 98, "30", 27, WHITE); p.path(shape(("M", -36, 112), ("C", -50, 102, -42, 92, -36, 99), ("C", -30, 92, -22, 102, -36, 112)), (230, 60, 90), w=1.4); [p.ell(x, y, r, None, INK, None) for x, y, r in ((36, 92, 6),)]; face(p, 36, 91, .9, WHITE); [p.line([(x, y), (x, y + h)], c, 1.9) for x, y, h, c in ((-6, 106, 9, WHITE), (7, 107, 6, WHITE), (-33, 110, 9, (230, 60, 90)))]
        p.path(d, None, w=1.8); p.rr(-56, 60, 56, 73, 6.5, grad(60, 73, (232, 230, 226), (196, 194, 192), (160, 158, 160)), w=1.7); [p.line([(x, 61), (x, 72.4)], (150, 146, 146), 1.2) for x in (-19, 19)]

@outfit("trafficlight", (62, 66, 74), "lighthood", sleeve=FUR, tags="red light fines, crossing the street, pedestrians, cyclists")
def _(p, part, C):
    if part == "legs": paws(p)
    if part == "over":
        d = rrp(-32, 60, 32, 125, 9); box(p, d, C)
        for y, c, on in ((77, (255, 74, 64), True), (95.5, (250, 186, 60), False), (114, (90, 210, 120), False)):
            on and p.ell(0, y, 16, None, c, None, a=.35, blur=4); p.ell(0, y, 8.8, None, c if on else dark(c, .55), w=1.5); p.ell(-2.6, y - 2.8, 2.2, None, WHITE, None, a=.8 if on else .2); p.path(shape(("M", -10.4, y - 2), ("C", -11, y - 14, 11, y - 14, 10.4, y - 2), ("C", 8, y - 9, -8, y - 9, -10.4, y - 2)), dark(C, .35), w=1.2)
@hat("lighthood")
def _(p): p.path(shape(("M", -26, 5), ("L", -24, -14), ("Q", 0, -24, 24, -14), ("L", 26, 5), ("Q", 0, 12, -26, 5)), (62, 66, 74)); p.ell(0, -4, 7.4, None, (255, 74, 64), w=1.3); p.ell(-2, -6, 2, None, WHITE, None, a=.8); p.ell(0, -4, 13, None, (255, 74, 64), None, a=.3, blur=4)

@outfit("litfass", (236, 232, 224), "columncap", sleeve=FUR, tags="posters, events, concerts, what's on, Litfaßsäule")
def _(p, part, C):
    if part == "legs": paws(p)
    if part == "over":
        d = shape(("M", -47, 64), ("Q", 0, 74, 47, 64), ("L", 47, 116), ("Q", 0, 127, -47, 116)); p.path(d, grad(-47, 47, dark(C, .1), light(C, .3), dark(C, .2), x=True), w=1.8)
        with inside(p, d):
            for x, y, w_, h, c, a, t, tc in ((-45, 70, 27, 34, (226, 84, 120), -3, "RAVE", WHITE), (-15, 74, 30, 42, (250, 190, 70), 2, "OPER", INK), (17, 68, 30, 30, (96, 190, 180), -2, "KINO", INK), (18, 99, 28, 24, (110, 80, 170), 2, "WG?", WHITE), (-44, 105, 27, 20, WHITE, 1, "€0", (210, 60, 60))): p.c.save(); p.c.rotate(a, x + w_ / 2, y + h / 2); p.rr(x, y, x + w_, y + h, .6, c, w=1.2); p.text(x + w_ / 2, y + min(9, h * .5), t, 9.4, tc, max_w=w_ - 5); [p.line([(x + 5, y + 18 + 4.6 * j), (x + w_ - 5 - 3 * (j % 2), y + 18 + 4.6 * j)], tc, 1.1, .6) for j in range(int((h - 20) / 4.6))]; p.c.restore()
            p.ell(-1, 103, 7, None, INK, None); p.ell(-1, 103, 2, None, (250, 190, 70), None)
        p.path(d, None, w=1.8); p.path(shape(("M", -50, 115), ("Q", 0, 126, 50, 115), ("L", 50, 121), ("Q", 0, 132, -50, 121)), (104, 110, 106), w=1.5)
@hat("columncap")
def _(p): p.path(shape(("M", -45, 4), ("Q", -40, -16, 0, -26), ("Q", 40, -16, 45, 4), ("Q", 0, 14, -45, 4)), (96, 132, 118)); [p.curve([(0, -25), (x * .6, -14), (x, 7 - abs(x) * .06)], None, (66, 96, 86), 1.3) for x in (-28, -10, 10, 28)]; p.path(shape(("M", -49, 2), ("Q", 0, 13, 49, 2), ("L", 48, 8), ("Q", 0, 19, -48, 8)), (118, 156, 140), w=1.5); p.ell(0, -29, 4.6, None, GOLD, w=1.3); p.line([(0, -33), (0, -40)], INK, 2.4)

# ================================================================== things
@outfit("parcel", (210, 164, 108), "parcelbow", sleeve=FUR, tags="parcels, Packstation, neighbours, online shopping, returns")
def _(p, part, C):
    if part == "legs": paws(p)
    if part == "over":
        d = poly([(-51, 68), (51, 68), (49, 123), (-49, 123)]); box(p, d, C); p.poly([(-51, 68), (-42, 60), (42, 60), (51, 68)], light(C, .2), w=1.5); p.poly([(-8, 60), (8, 60), (9, 68), (9, 84), (5, 82), (0, 84), (-5, 82), (-9, 84), (-9, 68)], (236, 208, 160), w=1.1); p.rr(-43, 88, -6, 116, 1.5, WHITE, w=1.3); p.text(-24.5, 94, "AN: BÄRLI", 6, INK, max_w=31); [p.line([(-39, y), (-39 + q, y)], (150, 150, 160), 1.2) for y, q in ((99.4, 24), (103, 18))]; [p.line([(-39 + 2.6 * k, 106.6), (-39 + 2.6 * k, 113)], INK, (1, 1.8, .8)[k % 3]) for k in range(12)]
        p.rr(8, 90, 42, 104, 1.5, None, (196, 52, 52), 2); p.text(25, 97.4, "FRAGILE", 8, (196, 52, 52), max_w=29); [p.line([(x, 118), (x, 109)], (110, 74, 46), 2) or p.line([(x - 3.6, 112), (x, 108), (x + 3.6, 112)], (110, 74, 46), 2) for x in (18, 32)]
@hat("parcelbow")
def _(p): [p.path(shape(("M", 0, -12), ("C", sd * 12, -36, sd * 38, -32, sd * 30, -14), ("C", sd * 24, -2, sd * 8, -6, 0, -12)), (240, 120, 130), w=1.5) or p.path(shape(("M", sd * 6, -14), ("C", sd * 14, -26, sd * 27, -25, sd * 24, -15), ("C", sd * 20, -10, sd * 12, -10, sd * 6, -14)), (196, 76, 92), w=1.1) or p.poly([(sd * 2, -9), (sd * 8, -9), (sd * 20, 6), (sd * 12, 9)], (240, 120, 130), w=1.3) for sd in (-1, 1)]; p.ell(0, -12, 6.4, 5.6, (250, 150, 156), w=1.4)

@outfit("letter", (252, 248, 238), "stampbeanie", sleeve=FUR, tags="post from the Amt, letters, Rundfunkbeitrag, deadlines, tax office")
def _(p, part, C):
    if part == "legs": paws(p)
    if part == "over":
        d = rrp(-54, 66, 54, 122, 3); box(p, d, C, .1); p.line([(-53, 121), (-10, 92)], (196, 188, 176), 1.4); p.line([(53, 121), (10, 92)], (196, 188, 176), 1.4); p.path(shape(("M", -53, 67), ("L", -4, 100), ("Q", 0, 102.6, 4, 100), ("L", 53, 67)), grad(66, 102, WHITE, (238, 232, 218)), w=1.6); p.ell(0, 99, 9.6, None, (196, 44, 56), w=1.5); p.ell(0, 99, 6.6, None, None, (238, 120, 120), 1.2); p.text(0, 99.2, "§", 10, (255, 226, 214)); [p.line([(x, 117), (x + 22 - abs(x) * .2, 117)], (150, 150, 166), 1.3) for x in (-46,)]; p.text(32, 115, "URGENT", 7.6, (196, 44, 56), max_w=28)
@hat("stampbeanie")
def _(p):
    p.c.save(); p.c.rotate(-7, 0, -10); [p.ell(-24 + 6 * k, y, 2.4, None, INK, None) for k in range(9) for y in (-38, 6)]; d = rrp(-27, -38, 27, 7, 1); p.path(d, WHITE); p.rr(-22, -33, 22, 2, .6, (130, 190, 220), w=1.1); p.path(shape(("M", -22, 2), ("L", -22, -8), ("L", -14, -8), ("L", -14, -14), ("L", -6, -14), ("L", -6, -6), ("L", 3, -6), ("L", 3, -24), ("L", 6, -24), ("L", 6, -6), ("L", 14, -6), ("L", 14, -12), ("L", 22, -12), ("L", 22, 2)), (70, 110, 150), None); p.ell(4.5, -21, 3.6, None, (70, 110, 150), None); p.text(-13, -26, "95", 9, WHITE); p.c.restore()

@outfit("piggybank", (248, 164, 184), "pighood", tags="saving money, Sparen, interest rates, budget, bank account")
def _(p, part, C):
    if part == "legs": suitlegs(p, C, (226, 120, 150))
    if part == "body": p.ell(0, 96, 27, 22, light(C, .3), None); p.rr(-11, 74, 11, 77.6, 1.8, (110, 50, 70), w=1.1)
    if part == "over": p.ell(0, 68, 8.6, None, GOLD, w=1.5); p.ell(0, 68, 6.2, None, None, (196, 138, 30), 1.1); p.text(0, 68.3, "€", 9.6, (140, 92, 20)); p.poly([(-12, 72), (12, 72), (12, 77), (-12, 77)], C, None); p.rr(-11, 73.6, 11, 77.4, 1.8, (110, 50, 70), w=1.1)
@hat("pighood")
def _(p):
    def ears(q, k): k and [ear(q, sd, ((16, -10), (24, -30), (40, -36), (47, -22), (40, -1)), (248, 164, 184), (226, 110, 146), .5) for sd in (-1, 1)]
    hood(p, (248, 164, 184), (255, 206, 218), ears); p.ell(0, -6, 11.6, 7, (236, 130, 160), w=1.4); [p.ell(sd * 4, -6, 1.7, 2.6, (150, 60, 90), None) for sd in (-1, 1)]
HOODS.add("pighood")

@outfit("receipt", (254, 254, 250), None, sleeve=FUR, tags="prices, supermarket, inflation, Kassenbon, what it costs")
def _(p, part, C):
    if part == "legs": paws(p)
    if part == "over":
        pts = [(-38, 60), (38, 60), (41, 90), (37, 124)] + [(37 - 74 * k / 14, 124 + (5 if k % 2 else 0)) for k in range(1, 14)] + [(-37, 124), (-41, 92)]; d = poly(pts); box(p, d, C, .09); p.text(0, 75.4, "BÄRLI MARKT", 7.4, INK, max_w=46); p.line([(-31, 80.4), (31, 80.4)], (130, 130, 140), 1)
        for y, a, b in ((85.4, "BROT", "4,20"), (91.8, "KÄSE", "3,90"), (98.2, "KAFFEE", "8,49")): p.text(-20, y, a, 6.4, (70, 70, 82), max_w=24); p.text(24, y, b, 6.4, (70, 70, 82))
        p.line([(-31, 102.6), (31, 102.6)], (130, 130, 140), 1); p.text(-17, 108, "SUMME", 7.4, INK, max_w=28); p.text(20, 108, "AUA!", 10.4, (210, 50, 50)); [p.line([(-29 + 2.5 * k, 114), (-29 + 2.5 * k, 120.6)], INK, (1, 1.8, .7)[k % 3]) for k in range(24)]

@outfit("washer", (244, 246, 250), "detergent", sleeve=FUR, tags="laundry, Waschsalon, Ruhezeit, cellar, shared washing machine")
def _(p, part, C):
    if part == "legs": paws(p)
    if part == "over":
        d = rrp(-48, 60, 48, 124, 5); box(p, d, C); p.line([(-48, 74.4), (48, 74.4)], (190, 194, 208), 1.4); p.rr(-42, 63.4, -16, 71, 1.4, (226, 230, 240), w=1.1); p.ell(0, 67, 4, None, (110, 196, 190), w=1.2); p.line([(0, 67), (0, 64)], INK, 1.2); p.rr(12, 63.4, 40, 71, 1.4, (34, 40, 50), w=1.1); p.text(26, 67.4, "60:00", 6.4, (120, 240, 200)); p.ell(0, 98, 23, None, (196, 200, 214), w=1.6); q = oval(0, 98, 17.6, 17.6); p.path(q, (120, 170, 196), None)
        with inside(p, q): p.path(shape(("M", -20, 102), ("Q", -10, 94, 0, 100), ("Q", 10, 106, 20, 98), ("L", 20, 120), ("L", -20, 120)), (170, 214, 232), None); p.curve([(-14, 104), (-4, 90), (4, 100), (-4, 110)], (240, 110, 140), close=True, w=1.1); p.curve([(2, 106), (12, 94), (15, 106), (8, 113)], (250, 180, 80), close=True, w=1.1); [p.ell(x, y, r, None, WHITE, None, a=.85) for x, y, r in ((-9, 93, 2.6), (-5, 89, 1.8), (8, 91, 2.2), (-12, 108, 2))]; p.arc(0, 98, 13, 13, 200, 260, WHITE, 3, .7)
        p.path(q, None, w=1.5); p.rr(19, 94, 25, 102, 2, WHITE, w=1.2)
@hat("detergent")
def _(p): hair(p, [(-34, 7), (-44, -4), (-34, -16), (-24, -14), (-18, -28), (0, -25), (8, -36), (22, -26), (22, -15), (38, -14), (43, -2), (34, 7), (0, 2)], (250, 252, 255)); [p.ell(x, y, r, None, (226, 240, 250), (150, 176, 200), 1) or p.ell(x - r * .3, y - r * .3, r * .25, None, WHITE, None) for x, y, r in ((-24, -3, 7), (-6, -12, 8), (14, -6, 7), (28, -4, 5), (6, -24, 5), (36, -28, 4), (-38, -25, 3.4))]

@outfit("radiator", (246, 246, 248), "woolhat", tags="heating costs, Nebenkosten, cold flat, winter bill")
def _(p, part, C):
    if part == "legs": trousers(p, (126, 104, 150)); shoes(p, (236, 160, 120), (250, 226, 206), "slipper")
    if part == "over":
        for k in range(7): x = -42 + 14 * k; p.rr(x - 6.6, 64 + .006 * x * x, x + 6.6, 122 - .004 * x * x, 6, grad(x - 7, x + 7, WHITE, C, (196, 198, 212), x=True), w=1.5); p.line([(x - 2.6, 72), (x - 2.6, 114)], WHITE, 2)
        [p.rr(-50, y, 50, y + 3.6, 1.6, (224, 226, 234), w=1) for y in (71, 113)]; p.line([(48, 115), (58, 115)], INK, 5); p.rr(52, 108, 64, 121, 3.4, WHITE, w=1.4); [p.line([(54 + 3 * k, 109.6), (54 + 3 * k, 119)], (180, 184, 200), 1) for k in range(4)]; [p.curve([(x, 62), (x - 3, 56), (x + 3, 51), (x, 45)], None, (255, 140, 90), 2, a=.75) for x in (-46, 46)]
@hat("woolhat")
def _(p): dome(p, (150, 120, 180), 42, -33, 3); [p.curve([(x, 0), (x * .9, -16), (x * .55, -29)], None, dark((150, 120, 180), .18), 1.5) for x in (-32, -20, -7, 7, 20, 32)]; band(p, (236, 180, 120), 43.5, -3, 7); [p.line([(x, -1), (x, 5 + 3 * (1 - abs(x) / 43))], dark((236, 180, 120), .2), 1.3) for x in range(-38, 39, 6)]; [p.ell(4 * math.cos(a) * 2, -35 + 7 * math.sin(a), 5, None, (236, 180, 120), None) for a in [j * math.pi / 4 for j in range(8)]]; p.ell(0, -35, 11, 10, (236, 180, 120), None); [p.arc(x, y, 3, 3, 20, 160, dark((236, 180, 120), .2), 1.2) for x, y in ((-4, -38), (4, -35), (-2, -31))]

@outfit("clock", (250, 244, 230), "alarmbells", sleeve=FUR, tags="opening hours, deadlines, time change, alarm, quiet hours")
def _(p, part, C):
    if part == "legs": paws(p)
    if part == "over":
        d = oval(0, 93, 45, 33); p.path(d, (240, 120, 96), w=1.8); shade(p, d, .16); q = oval(0, 93, 38, 27); p.path(q, C, w=1.5)
        for k in range(12): a = math.pi * k / 6; p.line([(33 * math.sin(a), 93 - 22.6 * math.cos(a)), (36 * math.sin(a), 93 - 25 * math.cos(a))], INK, 2.4 if k % 3 == 0 else 1.3)
        [p.text(x, y, t, 7, INK) for x, y, t in ((0, 75, "12"), (28, 93.4, "3"), (0, 112, "6"), (-28, 93.4, "9"))]; p.line([(0, 93), (-15, 85)], INK, 3.6); p.line([(0, 93), (13, 78)], INK, 2.6); p.line([(0, 93), (5, 110)], (220, 60, 60), 1.4); p.ell(0, 93, 3, None, GOLD, w=1.2)
@hat("alarmbells")
def _(p): p.line([(-18, 2), (18, 2)], INK, 5); [p.line([(sd * 15, 2), (sd * 21, -10)], INK, 3.4) or (p.c.save(), p.c.rotate(sd * 24, sd * 22, -12), p.path(shape(("M", sd * 22 - 16, -10), ("C", sd * 22 - 15, -32, sd * 22 + 15, -32, sd * 22 + 16, -10), ("Q", sd * 22, -5, sd * 22 - 16, -10)), (240, 120, 96)), p.arc(sd * 22, -14, 10, 10, 200, 260, WHITE, 2.4, .6), p.c.restore()) for sd in (-1, 1)]; p.line([(0, 2), (0, -18)], INK, 2.6); p.ell(0, -20, 4, None, GOLD, w=1.3); [p.arc(sd * 44, -28, 8, 8, -60 if sd > 0 else 180, (20 if sd > 0 else 260), (255, 226, 150), 2) for sd in (-1, 1)]

# ================================================================== food
@outfit("coffeecup", (250, 248, 244), "cuplid", sleeve=FUR, tags="coffee prices, cafés, third wave, flat white, morning")
def _(p, part, C):
    if part == "legs": paws(p)
    if part == "over": d = shape(("M", -45, 62), ("L", 45, 62), ("L", 35, 124), ("Q", 0, 130, -35, 124)); box(p, d, C); q = shape(("M", -43.4, 78), ("Q", 0, 85, 43.4, 78), ("L", 38, 110), ("Q", 0, 117, -38, 110)); p.path(q, (176, 120, 76), w=1.5); [p.line([(x, 82), (x * .88, 113)], (150, 98, 60), 1.3) for x in range(-36, 37, 9)]; p.ell(0, 97, 13, 12, CREAMY, w=1.4); [p.ell(sd * 9, 87.6, 3.4, None, CREAMY, w=1.2) for sd in (-1, 1)]; p.ell(0, 97, 12.2, 11.2, CREAMY, None); face(p, 0, 95, 1.2); p.ell(0, 97.6, 1.6, 1.1, INK, None)
@hat("cuplid")
def _(p): p.path(shape(("M", -36, -2), ("L", -32, -18), ("Q", 0, -25, 32, -18), ("L", 36, -2)), (70, 56, 54)); p.ell(0, -19, 32, 5, (92, 76, 72), w=1.3); p.rr(8, -22, 20, -18.6, 1.6, INK, None); p.path(shape(("M", -44, -4), ("Q", 0, 6, 44, -4), ("L", 43, 5), ("Q", 0, 16, -43, 5)), (70, 56, 54)); [p.curve([(x, -26), (x - 4, -33), (x + 4, -40), (x, -47)], None, WHITE, 2.6, a=.6) for x in (-10, 6)]

@outfit("icecream", (226, 168, 96), "icescoops", sleeve=FUR, tags="ice cream, Eisdiele, summer, price per scoop")
def _(p, part, C):
    if part == "legs": paws(p)
    if part == "over":
        d = shape(("M", -48, 70), ("L", 48, 70), ("L", 20, 124), ("Q", 0, 133, -20, 124)); p.path(d, grad(70, 124, light(C, .2), C), w=1.8); shade(p, d, .16)
        with inside(p, d): [p.line([(x, 66), (x + 46, 134)], dark(C, .24), 1.5) or p.line([(x + 46, 66), (x, 134)], dark(C, .24), 1.5) for x in range(-92, 60, 14)]
        p.path(d, None, w=1.8); p.path(shape(("M", -54, 62), ("Q", 0, 54, 54, 62), ("Q", 57, 74, 48, 76), ("Q", 44, 84, 36, 77), ("Q", 28, 74, 24, 80), ("Q", 18, 92, 11, 80), ("Q", 2, 74, -6, 79), ("Q", -14, 86, -20, 78), ("Q", -28, 74, -34, 80), ("Q", -42, 84, -47, 76), ("Q", -57, 74, -54, 62)), (250, 190, 206), w=1.6); r = random.Random(8); [(p.c.save(), p.c.rotate(r.uniform(0, 180), x, y), p.rr(x - 2.6, y - .9, x + 2.6, y + .9, .9, r.choice(((110, 200, 190), WHITE, (150, 90, 200), (250, 220, 110))), None), p.c.restore()) for x, y in ((-42, 69), (-28, 72), (-14, 76), (12, 80), (28, 72), (43, 69), (20, 73), (-36, 76))]
@hat("icescoops")
def _(p): p.ell(-15, -14, 20, 18, (176, 226, 200), w=1.6); p.ell(16, -14, 20, 18, (250, 240, 214), w=1.6); p.ell(0, -32, 19, 17, (126, 82, 62), w=1.6); [p.arc(x, y, 12, 10, 200, 260, WHITE, 2.4, .6) for x, y in ((-15, -14), (16, -14), (0, -32))]; p.path(shape(("M", -38, -6), ("Q", 0, -16, 38, -6), ("Q", 41, 6, 33, 5), ("Q", 26, -1, 20, 7), ("Q", 12, 12, 7, 4), ("Q", 0, -1, -7, 5), ("Q", -14, 11, -20, 4), ("Q", -27, -2, -33, 5), ("Q", -42, 5, -38, -6)), (250, 240, 214), w=1.4); p.ell(3, -52, 6, None, (220, 50, 80), w=1.4); p.ell(1, -54, 1.5, None, WHITE, None); p.curve([(4, -57), (8, -65), (15, -67)], None, INK, 1.8)

@outfit("pizza", (252, 206, 104), None, sleeve=FUR, tags="pizza, cheap eats, late-night slice, Neapolitan")
def _(p, part, C):
    if part == "legs": paws(p)
    if part == "over":
        d = shape(("M", -55, 72), ("Q", 0, 54, 55, 72), ("L", 6, 128), ("Q", 0, 133, -6, 128)); p.path(d, C, w=1.8); shade(p, d, .12); p.path(shape(("M", 20, 108), ("Q", 24, 122, 20, 124), ("Q", 15, 124, 16, 113)), C, w=1.3)
        with inside(p, d): [p.ell(x, y, 10, None, (206, 66, 48), w=1.4) or p.ell(x - 3, y - 3, 2, None, (240, 120, 90), None) for x, y in ((-28, 84), (2, 92), (30, 83), (-6, 114), (14, 110))]; [p.ell(x, y, 5, 3.6, (255, 236, 180), None) for x, y in ((-14, 78), (16, 79), (-14, 99), (19, 97))]; [p.path(shape(("M", x, y), ("Q", x + 5, y - 6, x + 11, y - 1), ("Q", x + 5, y + 4, x, y)), (96, 150, 76), w=1) for x, y in ((-12, 86), (12, 85), (-20, 94))]
        p.path(d, None, w=1.8); p.path(shape(("M", -58, 76), ("C", -64, 62, -50, 58, -42, 60), ("Q", 0, 47, 42, 60), ("C", 50, 58, 64, 62, 58, 76), ("Q", 0, 58, -58, 76)), (214, 146, 78), w=1.7); [p.ell(x, y, 6, 2.6, (160, 98, 52), None, a=.6) for x, y in ((-36, 64), (-8, 58.6), (26, 61))]

@outfit("burger", (222, 156, 82), "buntop", sleeve=FUR, tags="burgers, Burgermeister, fast food, late-night eats")
def _(p, part, C):
    if part == "legs": paws(p)
    if part == "over":
        p.path(shape(("M", -50, 104), ("L", 50, 104), ("Q", 50, 126, 34, 126), ("L", -34, 126), ("Q", -50, 126, -50, 104)), grad(104, 126, light(C, .2), C), w=1.8); p.rr(-54, 90, 54, 106, 8, (112, 66, 46), w=1.7); [p.ell(x, y, 2, 1.2, (84, 48, 36), None) for x, y in ((-36, 97), (-18, 101), (4, 96), (22, 101), (40, 97))]; p.poly([(-54, 86), (54, 86), (46, 92), (34, 103), (20, 91), (-8, 92), (-22, 104), (-38, 92)], (252, 196, 72), w=1.5); p.path(shape(("M", -57, 82), ("Q", -48, 92, -39, 83), ("Q", -30, 93, -20, 84), ("Q", -10, 94, 0, 84), ("Q", 10, 94, 20, 84), ("Q", 30, 93, 39, 83), ("Q", 48, 92, 57, 82), ("L", 54, 77), ("L", -54, 77)), (150, 206, 96), w=1.5); [p.rr(x - 15, 72, x + 15, 79.4, 3.4, (226, 96, 70), w=1.4) for x in (-34, 0, 34)]; p.path(shape(("M", -52, 74), ("C", -54, 60, -30, 58, 0, 58), ("C", 30, 58, 54, 60, 52, 74)), grad(58, 74, light(C, .2), C), w=1.7)
@hat("buntop")
def _(p): dome(p, (222, 156, 82), 46, -38, 6); p.arc(-4, -4, 32, 26, 200, 260, WHITE, 3.4, .5); [(p.c.save(), p.c.rotate(a, x, y), p.ell(x, y, 3.2, 1.9, (255, 240, 206), w=1), p.c.restore()) for x, y, a in ((-26, -14, -40), (-12, -25, -20), (3, -18, 10), (16, -28, 20), (28, -13, 40), (-4, -33, 0), (-34, -2, -50), (12, -7, 0), (-14, -9, 10), (36, -1, 50))]; p.line([(8, -36), (22, -56)], INK, 3); p.line([(8, -36), (22, -56)], (232, 200, 150), 1.5); p.poly([(21, -58), (40, -54), (26, -45)], (120, 200, 190), w=1.3)

@outfit("egg", (254, 252, 246), "shellcap", sleeve=FUR, tags="brunch, breakfast, Easter, bakery Sunday, eggs")
def _(p, part, C):
    if part == "legs": paws(p)
    if part == "over":
        q = 9; top = [(-50 + 100 * k / q, 62 + 7 * (k % 2) + 5 * (1 - (abs(2 * k - q) / q) ** 2)) for k in range(q + 1)]
        d = skia.Path(); d.moveTo(*top[0]); [d.lineTo(*z) for z in top[1:]]; d.cubicTo(58, 96, 40, 128, 0, 128); d.cubicTo(-40, 128, -58, 96, *top[0]); d.close(); box(p, d, C, .12); p.line([(30, 70), (25, 82), (31, 88), (26, 97)], (170, 164, 158), 1.5); p.line([(-36, 70), (-31, 78), (-36, 84)], (170, 164, 158), 1.5); p.ell(0, 101, 14, 12, (255, 190, 60), w=1.4); p.ell(-4, 97, 4, 2.6, WHITE, None, a=.8); face(p, 0, 102, 1.1)
@hat("shellcap")
def _(p): q = 9; d = skia.Path(); pts = [(-43 + 86 * k / q, 7 - 8 * (k % 2)) for k in range(q + 1)]; d.moveTo(*pts[0]); d.cubicTo(-46, -28, -22, -45, 0, -45); d.cubicTo(22, -45, 46, -28, *pts[-1]); [d.lineTo(*z) for z in pts[::-1]]; d.close(); p.path(d, grad(-45, 7, WHITE, (240, 234, 222))); p.arc(-4, -12, 30, 24, 200, 250, WHITE, 4, .9); p.line([(14, -43), (10, -33), (17, -28), (14, -20)], (170, 164, 158), 1.5)

@outfit("pineapple", (250, 190, 70), "pineleaves", sleeve=FUR, tags="tropical, Tropical Islands, heat, fruit market, summer party")
def _(p, part, C):
    if part == "legs": paws(p)
    if part == "over":
        d = shape(("M", -38, 60), ("C", -56, 78, -54, 112, -34, 124), ("Q", 0, 131, 34, 124), ("C", 54, 112, 56, 78, 38, 60)); p.path(d, grad(60, 126, light(C, .2), C, (236, 140, 50)), w=1.8)
        with inside(p, d): [p.line([(x, 56), (x + 50, 132)], (196, 120, 40), 1.7) or p.line([(x + 50, 56), (x, 132)], (196, 120, 40), 1.7) for x in range(-104, 64, 15)]; [p.ell(x + 7.5 * (j % 2), y, 1.5, None, (150, 86, 30), None) for j, y in enumerate((69.5, 81, 92.5, 104, 115.5)) for x in range(-45, 50, 15)]
        shade(p, d, .15); p.path(d, None, w=1.8); p.ell(0, 92, 21, 14.4, light(C, .5), w=1.4); [p.rr(sd * 9 - 7, 87, sd * 9 + 7, 95, 3.4, (36, 36, 44), w=1.1) for sd in (-1, 1)]; p.line([(-3, 89), (3, 89)], INK, 2); p.arc(0, 96, 6, 4.6, 20, 160, INK, 1.6); [p.line([(sd * 9 - 4, 93), (sd * 9, 89)], WHITE, 1.4, .7) for sd in (-1, 1)]
@hat("pineleaves")
def _(p): [(p.c.save(), p.c.rotate(a, 0, 4), p.path(shape(("M", -8, 4), ("Q", -11, -h * .5, 0, -h), ("Q", 11, -h * .5, 8, 4)), c, w=1.5), p.line([(0, 0), (0, -h * .7)], dark(c, .25), 1.2), p.c.restore()) for a, h, c in ((-58, 40, (88, 156, 96)), (58, 40, (88, 156, 96)), (-36, 50, (104, 176, 108)), (36, 50, (104, 176, 108)), (-15, 56, (120, 192, 118)), (15, 56, (120, 192, 118)), (0, 44, (146, 210, 130)))]

@outfit("mushroom", (250, 240, 222), "toadcap", sleeve=FUR, tags="foraging, Grunewald, autumn, Pfifferlinge, forest")
def _(p, part, C):
    if part == "legs": paws(p)
    if part == "over": d = shape(("M", -33, 62), ("C", -34, 84, -52, 98, -44, 120), ("Q", 0, 133, 44, 120), ("C", 52, 98, 34, 84, 33, 62)); box(p, d, C); [p.line([(x, 88), (x * 1.2, 116)], (222, 204, 176), 1.5) for x in (-30, -18, 18, 30)]; p.path(shape(("M", -42, 68), ("Q", -46, 78, -36, 76), ("Q", -28, 84, -20, 77), ("Q", -10, 86, 0, 78), ("Q", 10, 86, 20, 77), ("Q", 28, 84, 36, 76), ("Q", 46, 78, 42, 68), ("Q", 0, 76, -42, 68)), light(C, .5), w=1.5); [p.path(shape(("M", x, 124), ("Q", x - 3, 112, x - 7 * s_, 108), ("Q", x + 2, 112, x + 4, 124)), (120, 176, 90), w=1.1) for x, s_ in ((-34, 1), (-27, -1), (30, 1), (36, -1))]; face(p, 0, 102, 1.5)
@hat("toadcap")
def _(p):
    d = shape(("M", -64, 6), ("C", -62, -26, -32, -44, 0, -44), ("C", 32, -44, 62, -26, 64, 6), ("Q", 0, 20, -64, 6)); p.path(d, grad(-44, 10, (216, 142, 86), (176, 100, 60)))
    with inside(p, d): [p.ell(x, y, r, r * .8, CREAMY, None) for x, y, r in ((-34, -14, 9), (-8, -30, 7), (20, -18, 11), (46, -2, 7), (-10, -4, 6), (-54, 2, 5))]
    p.path(d, None); p.path(shape(("M", -64, 6), ("Q", 0, 20, 64, 6), ("Q", 40, 20, 0, 19), ("Q", -40, 20, -64, 6)), CREAMY, w=1.4)

@outfit("cactus", (122, 176, 120), "cactusflower", sleeve=(122, 176, 120), glove=(122, 176, 120), tags="plants, balcony, dating, leave me alone, botanical garden")
def _(p, part, C):
    if part == "legs": p.path(shape(("M", -36, 108), ("L", 36, 108), ("L", 30, 138), ("L", -30, 138)), (214, 128, 86)) or p.rr(-40, 102, 40, 114, 2.5, (230, 146, 102)); p.ell(-14, 127, 1.6, 2.2, INK, None); p.ell(14, 127, 1.6, 2.2, INK, None); p.arc(0, 128, 6, 5, 20, 160, INK, 1.7)
    if part == "body": [p.curve([(x * .5, 50), (x, 80), (x * .7, 112)], None, dark(C, .22), 1.5) for x in (-32, -16, 0, 16, 32)]; [p.line([(x - 2.6, y - 2), (x, y), (x + 2.6, y - 2)], WHITE, 1.3) or p.line([(x, y), (x, y + 3)], WHITE, 1.3) for x, y in ((-24, 74), (-8, 84), (8, 74), (24, 84), (-24, 94), (8, 96), (-8, 70), (24, 72))]
    if part == "over": p.path(shape(("M", -42, 101), ("Q", 0, 110, 42, 101), ("L", 41, 113), ("Q", 0, 121, -41, 113)), (230, 146, 102), w=1.6)
@hat("cactusflower")
def _(p): dome(p, (122, 176, 120), 30, -27, 1); [p.curve([(x, 2), (x * .8, -14), (x * .4, -25)], None, (92, 142, 92), 1.4) for x in (-15, 0, 15)]; [p.line([(x - 2.4, y - 2), (x, y), (x + 2.4, y - 2)], WHITE, 1.3) for x, y in ((-20, -8), (8, -10), (-7, -18), (21, -6))]; flower(p, 4, -30, 9, (250, 120, 170), GOLD); flower(p, -20, -20, 5.6, (255, 190, 210), GOLD)

# ================================================================== animals
def wing(p, sd, col, tip, n=4): p.path(shape(("M", sd * 30, 66), ("C", sd * 58, 76, sd * 60, 100, sd * 50, 120), ("Q", sd * 45, 116, sd * 44, 110), ("Q", sd * 39, 116, sd * 34, 112), ("Q", sd * 34, 90, sd * 26, 76)), col, w=1.5); [p.curve([(sd * (52 - 6 * j), 92), (sd * (50 - 6 * j), 104), (sd * (46 - 6 * j), 110)], None, tip, 1.5) for j in range(2)]
def birdfeet(p, col, legs): trousers(p, legs); [p.path(shape(("M", 19 * sd - 5, 128), ("Q", 20 * sd, 124, 19 * sd + 5, 128), ("L", 22 * sd + 14, 138.6), ("Q", 22 * sd + 7, 134, 22 * sd + 4, 138.8), ("Q", 22 * sd, 134, 22 * sd - 4, 138.8), ("Q", 22 * sd - 7, 134, 22 * sd - 14, 138.6)), col, w=1.5) for sd in (-1, 1)]

@outfit("crow", (176, 178, 190), "crowhood", sleeve=(44, 44, 54), glove=(44, 44, 54), tags="hooded crow, Nebelkrähe, birds, parks, stolen snacks")
def _(p, part, C):
    if part == "legs": birdfeet(p, (70, 68, 78), (120, 122, 136))
    if part == "back": [wing(p, sd, (44, 44, 54), (90, 90, 106)) for sd in (-1, 1)]; p.poly([(-12, 104), (12, 104), (18, 130), (8, 126), (0, 131), (-8, 126), (-18, 130)], (44, 44, 54), w=1.4)
    if part == "body": [p.curve([(x - 4, y), (x, y + 3.4), (x + 4, y)], None, (140, 142, 158), 1.5) for x, y in ((-24, 86), (-8, 90), (8, 86), (24, 90), (-16, 99), (0, 103), (16, 99))]; p.path(shape(("M", -50, 46), ("L", 50, 46), ("L", 50, 70), ("L", 30, 74), ("L", 22, 70), ("L", 12, 82), ("L", 0, 74), ("L", -12, 82), ("L", -22, 70), ("L", -30, 74), ("L", -50, 70)), (44, 44, 54), None)
@hat("crowhood")
def _(p): hood(p, (44, 44, 54), (90, 90, 106), lambda q, k: k or [q.curve([(x, -12), (x + 2, -24), (x + 9, -29)], None, INK, 4) for x in (-8, 0, 7)]); p.path(shape(("M", -11, -4), ("Q", 0, -13, 11, -4), ("Q", 6, 7, 0, 17), ("Q", -6, 7, -11, -4)), (78, 76, 88), w=1.5); [p.ell(sd * 20, -4, 4.4, None, WHITE, w=1.2) or p.ell(sd * 19.4, -3.4, 2.2, None, INK, None) for sd in (-1, 1)]
HOODS.add("crowhood")

@outfit("duck", (255, 218, 92), "duckhood", tags="rubber duck, bath, Spree, canal, lakes, rain")
def _(p, part, C):
    if part == "legs": birdfeet(p, (246, 140, 50), C)
    if part == "over": p.path(shape(("M", -48, 92), ("Q", 0, 82, 48, 92), ("Q", 55, 106, 45, 112), ("Q", 0, 124, -45, 112), ("Q", -55, 106, -48, 92)), (246, 120, 150), w=1.6); [p.path(shape(("M", x - 4, 89 + .0 * x), ("L", x + 5, 88.6), ("L", x + 7, 116 - .003 * x * x), ("L", x - 6, 116.6 - .003 * x * x)), WHITE, None) for x in (-28, 0, 28)]; p.path(shape(("M", -48, 92), ("Q", 0, 82, 48, 92), ("Q", 55, 106, 45, 112), ("Q", 0, 124, -45, 112), ("Q", -55, 106, -48, 92)), None, w=1.6); p.arc(-10, 104, 30, 10, 200, 250, WHITE, 2.4, .7)
    if part == "body": [p.curve([(x - 4, y), (x, y + 3), (x + 4, y)], None, (230, 180, 50), 1.5) for x, y in ((-14, 76), (0, 79), (14, 76))]
@hat("duckhood")
def _(p): hood(p, (255, 218, 92), (255, 238, 170), lambda q, k: k or [q.curve([(x, -14), (x + 2, -26), (x + 9, -30)], None, INK, 7) or q.curve([(x, -14), (x + 2, -26), (x + 9, -30)], None, (255, 218, 92), 4) for x in (-6, 2)]); p.path(shape(("M", -17, 1), ("Q", 0, -11, 17, 1), ("Q", 20, 10, 0, 11), ("Q", -20, 10, -17, 1)), (246, 140, 50), w=1.5); p.curve([(-14, 4), (0, 2), (14, 4)], None, (190, 92, 24), 1.5); [p.ell(sd * 23, -4, 3, 3.8, INK, None) or p.ell(sd * 23 - .8, -5.2, 1, None, WHITE, None) for sd in (-1, 1)]
HOODS.add("duckhood")

@outfit("squirrel", (206, 106, 54), "squirrelhood", tags="parks, Tiergarten, autumn, saving up, nuts")
def _(p, part, C):
    if part == "legs": suitlegs(p, C, (150, 70, 34))
    if part == "back": tail(p, [(20, 112), (50, 118), (66, 92), (56, 62), (62, 36), (78, 34)], C, lambda u: 6 + 15 * math.sin(math.pi * min(1, u * .9 + .08)) ** .8, (light(C, .25), .72))
    if part == "body": p.ell(0, 92, 24, 26, (252, 238, 220), None)
    if part == "over": p.ell(0, 97, 9, 11, (190, 130, 70), w=1.5); p.arc(-2, 96, 5, 7, 190, 250, WHITE, 2, .6); p.path(shape(("M", -11, 91), ("Q", 0, 78, 11, 91), ("Q", 0, 95, -11, 91)), (120, 80, 50), w=1.5); p.line([(0, 84.5), (2, 79)], INK, 2.4)
@hat("squirrelhood")
def _(p):
    def ears(q, k): k and [[q.line([(sd * (35 + j * 3), -24), (sd * (34 + j * 5), -42 + abs(j) * 3)], INK, 3.4) or q.line([(sd * (35 + j * 3), -24), (sd * (34 + j * 5), -41 + abs(j) * 3)], (150, 66, 30), 1.9) for j in (-1, 0, 1)] and ear(q, sd, ((22, -9), (28, -28), (40, -28), (47, -4), (38, 1)), (206, 106, 54), (252, 226, 200), .5) for sd in (-1, 1)]
    hood(p, (206, 106, 54), (252, 238, 220), ears)
HOODS.add("squirrelhood")

@outfit("panda", (250, 250, 250), "pandahood", sleeve=(44, 42, 50), glove=(44, 42, 50), tags="Zoo Berlin, pandas, lazy Sunday, bamboo")
def _(p, part, C):
    if part == "legs": suitlegs(p, (44, 42, 50), (90, 86, 98))
    if part == "body": p.poly([(-60, 40), (60, 40), (60, 76), (-60, 76)], (44, 42, 50), None); p.curve([(-50, 72), (0, 78), (50, 72)], None, (44, 42, 50), 6)
    if part == "over": p.c.save(); p.c.rotate(-24, 24, 92); p.rr(21, 74, 27, 112, 1.5, (140, 196, 100), w=1.4); [p.line([(20.6, y), (27.4, y)], (90, 146, 66), 1.8) for y in (84, 95, 105)]; [p.path(shape(("M", 27, y), ("Q", 34, y - 8, 42, y - 6), ("Q", 36, y + 2, 27, y)), (120, 180, 86), w=1.2) for y in (80, 92)]; p.c.restore()
@hat("pandahood")
def _(p): hood(p, (250, 250, 250), (226, 226, 234), lambda q, k: k or [q.ell(sd * 37, -12, 14, None, (44, 42, 50), w=1.6) or q.ell(sd * 37, -11, 7.4, None, (84, 80, 92), None) for sd in (-1, 1)]); [(p.c.save(), p.c.rotate(sd * 28, sd * 17, -4), p.ell(sd * 17, -4, 6, 7.4, (44, 42, 50), None), p.c.restore(), p.ell(sd * 16, -5, 2, None, WHITE, None)) for sd in (-1, 1)]; p.ell(0, 1, 3.6, 2.5, (44, 42, 50), None)
HOODS.add("pandahood")

@outfit("frog", (134, 200, 96), "froghood", tags="rain, lakes, puddles, pond, spring")
def _(p, part, C):
    if part == "legs": trousers(p, C); [p.path(shape(("M", 22 * sd - 13, 138.8), ("Q", 22 * sd - 16, 132, 22 * sd - 9, 130), ("Q", 22 * sd, 122, 22 * sd + 9, 130), ("Q", 22 * sd + 16, 132, 22 * sd + 13, 138.8)), dark(C, .1)) or [p.line([(22 * sd + q, 132), (22 * sd + q, 137.6)], dark(C, .4), 1.5) for q in (-5, 5)] for sd in (-1, 1)]
    if part == "body": p.ell(0, 94, 28, 26, (232, 244, 190), None); [p.ell(x, y, r, r * .8, dark(C, .16), None) for x, y, r in ((-37, 76, 4), (35, 80, 5), (38, 94, 3))]
    if part == "over": p.path(shape(("M", -4, 98), ("C", -16, 88, -8, 78, 0, 86), ("C", 8, 78, 16, 88, 4, 98), ("L", 0, 102)), (246, 150, 180), w=1.4)
@hat("froghood")
def _(p): hood(p, (134, 200, 96), (232, 244, 190), lambda q, k: k or [q.ell(sd * 27, -16, 15, 14, (134, 200, 96), w=1.6) for sd in (-1, 1)]); [p.ell(sd * 27, -18, 10, None, WHITE, w=1.4) or p.ell(sd * 26, -17, 5.4, None, INK, None) or p.ell(sd * 26 - 1.6, -19, 1.8, None, WHITE, None) for sd in (-1, 1)]; p.curve([(-17, -4), (0, 2), (17, -4)], None, (70, 130, 50), 2)
HOODS.add("froghood")

@outfit("owl", (150, 108, 76), "owlhood", tags="night owls, night buses, can't sleep, late opening")
def _(p, part, C):
    if part == "legs": birdfeet(p, (240, 170, 70), (206, 166, 124))
    if part == "back": [wing(p, sd, dark(C, .18), dark(C, .42)) for sd in (-1, 1)]
    if part == "body": p.ell(0, 92, 30, 28, (242, 222, 190), None); [p.path(shape(("M", x - 4, y), ("Q", x, y + 8, x + 4, y)), (196, 146, 100), w=1) for y, xs in ((74, (-12, 0, 12)), (83, (-18, -6, 6, 18)), (92, (-12, 0, 12)), (101, (-6, 6))) for x in xs]
@hat("owlhood")
def _(p):
    def ears(q, k): k and [ear(q, sd, ((18, -10), (30, -26), (52, -36), (47, -12), (38, 0)), (122, 84, 58), (196, 146, 100), .4) for sd in (-1, 1)]
    hood(p, (150, 108, 76), (242, 222, 190), ears); [p.ell(sd * 13, -7, 11, 10, (242, 222, 190), w=1.3) or p.ell(sd * 13, -7, 7, None, (250, 180, 60), w=1.2) or p.ell(sd * 13, -7, 3.8, None, INK, None) or p.ell(sd * 13 - 1.4, -8.6, 1.3, None, WHITE, None) for sd in (-1, 1)]; p.poly([(-4, -4), (4, -4), (0, 5)], (240, 150, 50), w=1.2)
HOODS.add("owlhood")

@outfit("cat", (78, 76, 92), "cathood", tags="pets in flats, cat café, do not disturb, landlord rules")
def _(p, part, C):
    if part == "legs": suitlegs(p, C, WHITE)
    if part == "back": tail(p, [(22, 110), (50, 116), (60, 96), (54, 78), (64, 62)], C, lambda u: 6.4 - 1.4 * u, (WHITE, .84))
    if part == "body": p.ell(0, 90, 22, 26, WHITE, None); [p.line([(sd * 44, y), (sd * 30, y + 3)], dark(C, .35), 2.6) for sd in (-1, 1) for y in (82, 91, 100)]
    if part == "neck": p.curve([(-28, 66), (0, 76), (28, 66)], None, INK, 7.4); p.curve([(-28, 66), (0, 76), (28, 66)], None, (240, 110, 130), 5); p.ell(0, 81, 6, None, GOLD, w=1.4); p.line([(-3.6, 82), (3.6, 82)], INK, 1.4); p.line([(0, 82), (0, 86)], INK, 1.4)
@hat("cathood")
def _(p):
    def ears(q, k): k and [ear(q, sd, ((14, -12), (28, -40), (34, -41), (50, 0), (40, 2)), (78, 76, 92), (250, 170, 190), .5) for sd in (-1, 1)]
    hood(p, (78, 76, 92), WHITE, ears); [p.line([(x, -15), (x * .8, -7)], (46, 44, 58), 2.8) for x in (-8, 0, 8)]
HOODS.add("cathood")

@outfit("hedgehog", (236, 208, 168), "hedgehood", tags="gardens, autumn leaves, parks at night, Igel, Tiergarten")
def _(p, part, C):
    if part == "legs": suitlegs(p, C, (196, 152, 110))
    if part == "back":
        for o, w_ in ((1, 7), (0, 4)): [p.line([(42 * math.cos(a), 88 + 30 * math.sin(a)), ((58 + 4 * (k % 2)) * math.cos(a), 88 + (43 + 3 * (k % 2)) * math.sin(a))], INK if o else ((132, 92, 66), (164, 120, 84))[k % 2], w_) for k, a in enumerate([-.7 + .165 * j for j in range(28)])]
    if part == "body": p.ell(0, 92, 24, 26, (252, 240, 220), None)
    if part == "over": p.ell(22, 100, 8, 7.4, (214, 70, 60), w=1.4); p.curve([(22, 94), (24, 88)], None, INK, 1.8); p.arc(20, 99, 4, 4, 190, 260, WHITE, 1.6, .7)
@hat("hedgehood")
def _(p):
    for o, w_ in ((1, 8), (0, 4.8)): [p.line([(44 * math.cos(a), 24 + 32 * math.sin(a)), ((60 + 6 * (k % 2)) * math.cos(a), 24 + (50 + 6 * (k % 2)) * math.sin(a))], INK if o else ((132, 92, 66), (164, 120, 84))[k % 2], w_) for k, a in enumerate([-3.5 + .15 * j for j in range(27)])]
    hood(p, (132, 92, 66), (236, 208, 168)); [p.line([(x, y), (x * 1.1, y - 8)], (190, 146, 106), 2.4) for x, y in ((-34, 2), (-22, -3), (-11, -6), (0, -6), (11, -6), (22, -3), (34, 2), (-45, 14), (45, 14))]; [p.ell(sd * 41, 2, 9, 8, (164, 120, 84), w=1.4) or p.ell(sd * 41, 3, 5, 4.4, (246, 190, 180), None) for sd in (-1, 1)]
HOODS.add("hedgehood")

# ================================================================== characters
@outfit("mummy", (240, 232, 212), "mummywrap", sleeve=(240, 232, 212), glove=(240, 232, 212), rings=(196, 184, 156), tags="Halloween, sick, Neues Museum, Egypt, bandages")
def _(p, part, C):
    if part == "legs": suitlegs(p, C, (226, 216, 190)); [p.line([(19 * sd - 9, 104 + 7 * j), (19 * sd + 9, 101 + 7 * j + 4 * (j % 2))], (190, 176, 146), 1.6) for sd in (-1, 1) for j in range(4)]
    if part == "body": [p.line([(-50, 62 + 9 * j + 5 * (j % 2)), (50, 66 + 9 * j - 5 * (j % 2))], (190, 176, 146), 1.7) for j in range(7)]; p.path(shape(("M", -12, 84), ("L", 8, 81), ("L", 12, 86), ("L", -10, 89)), (150, 92, 54), w=1.1)
    if part == "over": p.curve([(30, 104), (42, 112), (40, 124), (47, 130)], None, INK, 8); p.curve([(30, 104), (42, 112), (40, 124), (47, 130)], None, C, 5.4)
@hat("mummywrap")
def _(p):
    d = shape(("M", -45, 12), ("C", -48, -12, -28, -24, 0, -24), ("C", 28, -24, 48, -12, 45, 12), ("L", 20, 5), ("L", 4, 12), ("L", -18, 4)); p.path(d, (240, 232, 212))
    with inside(p, d): [p.line([(-50, a), (50, b)], (190, 176, 146), 1.7) for a, b in ((-14, -24), (-2, -12), (-16, -3), (8, -2), (-6, 10))]
    p.path(d, None); p.curve([(-43, 8), (-56, 12), (-52, 26), (-60, 34)], None, INK, 8); p.curve([(-43, 8), (-56, 12), (-52, 26), (-60, 34)], None, (240, 232, 212), 5.4)

@outfit("skeleton", (38, 36, 46), "skullhood", rings=WHITE, glove=(38, 36, 46), tags="Halloween, X-ray, starving, end of the month, Charité museum")
def _(p, part, C):
    if part == "legs": suitlegs(p, C, (240, 240, 244)); [p.line([(19 * sd, 104), (19 * sd, 121)], WHITE, 4.4) or p.ell(19 * sd, 104, 4, 2.8, WHITE, None) or p.ell(19 * sd, 121, 4, 2.8, WHITE, None) for sd in (-1, 1)]
    if part == "body": p.line([(0, 64), (0, 100)], WHITE, 4.6); [p.curve([(0, y), (sd * w_ * .7, y - 2), (sd * w_, y + 5)], None, WHITE, 4.2) for sd in (-1, 1) for y, w_ in ((72, 27), (81, 26), (90, 20))]; p.path(shape(("M", 0, 98), ("C", -22, 92, -26, 106, -12, 109), ("L", 0, 104), ("L", 12, 109), ("C", 26, 106, 22, 92, 0, 98)), WHITE, None)
    if part == "over": p.path(shape(("M", -15, 84), ("C", -24, 76, -19, 69, -15, 74), ("C", -11, 69, -6, 76, -15, 84)), (244, 80, 110), w=1.2)
@hat("skullhood")
def _(p): hood(p, (38, 36, 46), (110, 106, 124)); p.ell(0, -6, 12, 9.4, WHITE, w=1.2); p.rr(-6, -1, 6, 6, 2, WHITE, w=1.1); p.rr(-5, -2, 5, 4, 1, WHITE, None); [p.ell(sd * 4.6, -6, 3, 3.4, INK, None) for sd in (-1, 1)]; p.poly([(-1.4, -1), (1.4, -1), (0, -3.4)], INK, None); [p.line([(x, 2.4), (x, 5.4)], INK, 1) for x in (-2.4, 0, 2.4)]
HOODS.add("skullhood")

@outfit("alien", (140, 226, 160), "antennae", sleeve=(190, 196, 214), cuff=(150, 90, 220), glove=(140, 226, 160), tags="new in town, culture shock, planetarium, feeling foreign")
def _(p, part, C):
    if part == "legs": suitlegs(p, (190, 196, 214), (150, 90, 220))
    if part == "body": p.rr(-60, 40, 60, 120, 0, grad(-45, 45, (170, 176, 198), (226, 230, 242), (160, 166, 190), x=True), None); p.poly([(-60, 62), (0, 84), (60, 62), (60, 69), (0, 92), (-60, 69)], (150, 90, 220), None); waist(p, (150, 90, 220), 103)
    if part == "over": p.ell(0, 91, 9.6, None, (60, 50, 80), w=1.5); p.ell(0, 91, 6.6, None, (130, 255, 190), None); p.ell(0, 91, 14, None, (130, 255, 190), None, a=.3, blur=4); p.ell(-2, 89, 2, None, WHITE, None); [p.ell(x, 101.6, 2, None, c, w=.8) for x, c in ((-22, (255, 110, 150)), (-15, (255, 210, 100)), (15, (110, 220, 255)), (22, (255, 110, 150)))]
    if part == "neck": p.path(shape(("M", -38, 50), ("Q", -30, 74, 0, 78), ("Q", 30, 74, 38, 50), ("Q", 30, 64, 0, 68), ("Q", -30, 64, -38, 50)), (150, 90, 220), w=1.5)
@hat("antennae")
def _(p): headband(p, (150, 90, 220), (130, 255, 190)); [p.curve([(sd * 15, -2), (sd * 18, -22), (sd * 30, -38)], None, INK, 5) or p.curve([(sd * 15, -2), (sd * 18, -22), (sd * 30, -38)], None, (140, 226, 160), 2.8) or p.ell(sd * 31, -41, 13, None, (130, 255, 190), None, a=.35, blur=4) or p.ell(sd * 31, -41, 7, None, (140, 226, 160), w=1.5) or p.ell(sd * 31 - 2, -43, 2, None, WHITE, None) for sd in (-1, 1)]; p.ell(0, 1, 6, 7, WHITE, w=1.4); p.ell(0, 2, 3.2, 4, INK, None); p.ell(-1, 0, 1.2, None, WHITE, None)

@outfit("viking", (146, 104, 72), "hornhelmet", sleeve=(222, 208, 180), cuff=(96, 64, 46), tags="winter swim, tough, battle for a flat, cold, fearless")
def _(p, part, C):
    if part == "legs": trousers(p, (110, 104, 100)); shoes(p, (110, 72, 48), (70, 46, 34), "boot"); [p.line([(19 * sd - 9, 116), (19 * sd + 9, 124)], CREAMY, 1.7) or p.line([(19 * sd + 9, 116), (19 * sd - 9, 124)], CREAMY, 1.7) for sd in (-1, 1)]
    if part == "body": [p.line([(x, 50), (x, 114)], dark(C, .2), 1.2) for x in (-26, 26)]; [p.ell(x, y, 2.2, None, SILVER, w=.9) for x in (-13, 0, 13) for y in (82, 92)]; waist(p, (74, 50, 40), 101, GOLD)
    if part == "over": p.ell(33, 102, 16, None, (70, 120, 130), w=1.7); [p.path(shape(("M", 33, 102), ("L", 33 + 14 * math.cos(a), 102 + 14 * math.sin(a)), ("L", 33 + 14 * math.cos(a + .78), 102 + 14 * math.sin(a + .78))), (226, 150, 80), None) for a in (0, 1.57, 3.14, 4.71)]; p.ell(33, 102, 15, None, None, SILVER, 2.4); p.ell(33, 102, 4.6, None, SILVER, w=1.3)
    if part == "neck":
        d = [(-42, 62)]; [d.append((-42 + 84 * k / 16, 74 + 12 * math.sin(math.pi * k / 16) + 4 * (k % 2))) for k in range(17)]; p.curve(d + [(42, 62), (0, 66)], (196, 174, 150), close=True, w=1.5)
    if part == "face": p.path(shape(("M", -45, 38), ("C", -46, 56, -34, 66, -26, 68), ("L", -20, 76), ("L", -12, 73), ("L", 0, 83), ("L", 12, 73), ("L", 20, 76), ("L", 26, 68), ("C", 34, 66, 46, 56, 45, 38), ("Q", 36, 50, 24, 47), ("Q", 18, 62, 0, 63), ("Q", -18, 62, -24, 47), ("Q", -36, 50, -45, 38)), (214, 130, 60), w=1.6); [p.curve([(x, 60), (x * .92, 65), (x * .8, 70)], None, (170, 92, 36), 1.4) for x in (-27, -14, 0, 14, 27)]
@hat("hornhelmet")
def _(p): [p.path(shape(("M", sd * 35, -2), ("C", sd * 58, 0, sd * 66, -20, sd * 58, -42), ("C", sd * 54, -26, sd * 46, -20, sd * 34, -18)), (250, 240, 216), w=1.6) or p.curve([(sd * 48, -4), (sd * 50, -12), (sd * 46, -18)], None, (206, 186, 150), 1.5) for sd in (-1, 1)]; dome(p, (176, 182, 198), 43, -34, 3); p.arc(-4, -4, 30, 22, 200, 260, WHITE, 3, .7); p.path(shape(("M", -5, -33), ("Q", 0, -36, 5, -33), ("L", 6, 4), ("L", -6, 4)), (206, 160, 80), w=1.3); band(p, (206, 160, 80), 44, -5, 5); [p.ell(x, 1.6 + 4.4 * (1 - (x / 43) ** 2), 1.9, None, WHITE, w=.9) for x in (-32, -16, 0, 16, 32)]

@outfit("cupid", (252, 246, 250), "laurelgold", sleeve=FUR, tags="Valentine's Day, dating in Berlin, love, singles")
def _(p, part, C):
    if part == "back":
        for sd in (-1, 1): p.path(shape(("M", sd * 24, 74), ("C", sd * 40, 44, sd * 72, 44, sd * 74, 58), ("Q", sd * 76, 68, sd * 66, 70), ("Q", sd * 70, 82, sd * 58, 82), ("Q", sd * 58, 94, sd * 44, 92), ("Q", sd * 32, 92, sd * 24, 82)), WHITE, w=1.6); [p.curve([(sd * 32, y), (sd * 48, y - 4), (sd * 62, y - 6)], None, (200, 206, 226), 1.5) for y in (70, 79)]
    if part == "legs": paws(p)
    if part == "body": p.poly([(-50, 40), (50, 40), (50, 62), (-30, 92), (-50, 92)], FUR, None); p.line([(50, 61), (-34, 94)], GOLD, 2.6); [p.curve([(20 - 12 * j, 76 + 5 * j), (18 - 10 * j, 94), (12 - 6 * j, 112)], None, (214, 200, 220), 1.5) for j in range(4)]
    if part == "over": p.curve([(-40, 78), (-27, 92), (-38, 116)], None, INK, 4.6); p.curve([(-40, 78), (-27, 92), (-38, 116)], None, GOLD, 2.8); p.line([(-40, 78), (-38, 116)], WHITE, 1.1); p.line([(-52, 98), (-6, 94)], INK, 3.2); p.line([(-52, 98), (-6, 94)], (200, 150, 90), 1.7); p.path(shape(("M", -8, 100), ("C", -18, 92, -12, 85, -7, 90), ("C", -2, 84, 6, 90, -8, 100)), (244, 80, 120), w=1.3)
@hat("laurelgold")
def _(p):
    p.curve([(-41, 12), (-28, -6), (0, -11), (28, -6), (41, 12)], None, INK, 3); p.curve([(-41, 12), (-28, -6), (0, -11), (28, -6), (41, 12)], None, GOLD, 1.5)
    for sd in (-1, 1):
        for k, (x, y, a) in enumerate(((42, 9, -10), (38, 0, -28), (30, -7, -46), (20, -11, -64), (10, -13, -80))): p.c.save(); p.c.translate(sd * x, y); p.c.rotate(sd * (a + 90) * .9); p.path(shape(("M", 0, 4), ("Q", -6, -4, 0, -13), ("Q", 6, -4, 0, 4)), (250, 206, 90), w=1.2); p.c.restore()

@outfit("roman", (250, 246, 238), "centurion", sleeve=FUR, cuff=GOLD, tags="Pergamon, museums, ancient, Museum Island, legion")
def _(p, part, C):
    if part == "legs": [p.rr(22 * sd - 11, 132, 22 * sd + 11, 138.8, 2, (120, 76, 50)) or p.rr(22 * sd - 11, 126, 22 * sd + 11, 136, 5, FUR_D) or [p.line([(19 * sd - 9, y), (19 * sd + 9, y + 4)], (120, 76, 50), 2.6) for y in (112, 119)] or [p.line([(22 * sd - 9, 133), (22 * sd + 9, 129)], (120, 76, 50), 2.8)] for sd in (-1, 1)]
    if part == "back": p.path(shape(("M", -34, 64), ("C", -52, 84, -56, 110, -54, 128), ("Q", 0, 136, 54, 128), ("C", 56, 110, 52, 84, 34, 64)), (160, 50, 80), w=1.6)
    if part == "body": p.rr(-60, 40, 60, 120, 0, grad(-45, 45, (222, 170, 80), (255, 224, 140), (200, 146, 60), x=True), None); p.curve([(-26, 76), (-12, 86), (0, 82), (12, 86), (26, 76)], None, (160, 110, 40), 2); p.line([(0, 82), (0, 102)], (160, 110, 40), 1.6); [p.arc(sd * 7, 92, 6, 4, 20, 160, (160, 110, 40), 1.4) for sd in (-1, 1)]
    if part == "over": [p.path(poly([(x - 4.6, 100), (x + 4.6, 100), (x * 1.1 + 4.6, 117 - .004 * x * x), (x * 1.1, 121 - .004 * x * x), (x * 1.1 - 4.6, 117 - .004 * x * x)]), (150, 92, 56), w=1.3) or p.ell(x * 1.07, 112 - .004 * x * x, 1.7, None, GOLD, w=.8) for x in (-30, -20, -10, 0, 10, 20, 30)]; p.curve([(-37, 98), (0, 104), (37, 98)], None, INK, 7); p.curve([(-37, 98), (0, 104), (37, 98)], None, GOLD, 4.8); [p.ell(sd * 30, 69, 5, None, GOLD, w=1.4) for sd in (-1, 1)]
@hat("centurion")
def _(p):
    for o in (1, 0): [p.line([(16 * math.cos(a), -28 + 10 * math.sin(a)), (40 * math.cos(a), -28 + 27 * math.sin(a))], INK if o else ((206, 62, 96), (176, 44, 78))[k % 2], 7.4 if o else 4.8) for k, a in enumerate([math.pi * (1.02 + .096 * j) for j in range(11)])]
    dome(p, (236, 186, 96), 44, -33, 4); p.arc(-4, -4, 31, 22, 200, 255, WHITE, 3, .7); band(p, (206, 150, 64), 45, -4, 5); [p.path(shape(("M", sd * 46, 8), ("Q", sd * 52, 34, sd * 42, 48), ("Q", sd * 34, 46, sd * 36, 36), ("L", sd * 39, 10)), (236, 186, 96), w=1.5) for sd in (-1, 1)]; p.ell(0, -33, 8, 3, (206, 150, 64), w=1.3)
