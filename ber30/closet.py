"""Bärli's third wardrobe (1 Jan 2027, Gabriel wanted even more): 32 more sets of clothes. How an outfit works: wardrobe.py. Suits where he IS the thing: suits.py."""
from .tailor import *
from .wardrobe import outfit, hat, HOODS

def hair(p, pts, col, shine=None): p.curve(pts, col, close=True); shine and p.curve(shine, None, light(col, .45), 2, a=.7)

# ================================================================== work
@outfit("postie", (250, 200, 40), "postcap", cuff=(60, 60, 70), tags="parcels, post, Packstation, delivery, letters")
def _(p, part, C):
    if part == "legs": trousers(p, (66, 68, 80)); shoes(p, BLACK, (190, 190, 200), lace=WHITE)
    if part == "body": p.rr(-50, 50, 50, 73, 0, (60, 60, 70), None); p.line([(-50, 73), (50, 73)], INK, 1.2); stripes(p, (232, 236, 244), (97,), 4); zipper(p); pocket(p, 21, 80, 12, 9, dark(C, .08), dark(C, .22))
    if part == "over":          # shoulder bag full of letters
        p.line([(28, 64), (-30, 96)], INK, 7); p.line([(28, 64), (-30, 96)], (104, 70, 48), 4.6); [p.rr(x - 7, 85 - h, x + 7, 100, 1, c, w=1.1) for x, h, c in ((-36, 3, WHITE), (-28, 0, CREAMY), (-22, 4, WHITE))]; p.rr(-46, 92, -14, 114, 4, (140, 92, 58)); p.path(shape(("M", -46, 94), ("L", -14, 94), ("L", -18, 104), ("Q", -30, 109, -42, 104)), (160, 108, 70), w=1.3); p.ell(-30, 106, 2, None, GOLD, w=1)
    if part == "neck": collar(p, (60, 60, 70), 16, 7)
@hat("postcap")
def _(p): snapback(p, (60, 60, 70), (250, 200, 40), lambda q: (q.rr(-11, -18, 11, -5, 1.5, WHITE, w=1.2), q.line([(-11, -17.5), (0, -10), (11, -17.5)], INK, 1.3)))

@outfit("barber", (44, 42, 52), "quiff", long=.55, tags="haircut, barber shop, cash only, Friseur")
def _(p, part, C):
    if part == "legs": trousers(p, (120, 104, 90), hem=(160, 142, 124)); shoes(p, (110, 66, 42), (236, 224, 200), "dress")
    if part == "body": [p.line([(x, 50), (x, 112)], light(C, .14), 1.2) for x in range(-40, 41, 8)]; apron(p, (150, 104, 66), tie=(110, 72, 44)); p.rr(-15, 88, 15, 101, 2, (128, 86, 54), w=1.2)
    if part == "over":
        p.rr(-12, 77, -4, 92, 1, (236, 220, 180), w=1); [p.line([(-11.4, y), (-7, y)], INK, .9) for y in range(79, 91, 2)]; p.line([(2, 91), (8, 75)], SILVER, 2.2); p.line([(8, 91), (3, 75)], SILVER, 2.2); [p.ell(x, 91.4, 2.8, None, None, (214, 70, 80), 1.8) for x in (1, 9)]; p.rr(-15, 92, 15, 101, 2, (128, 86, 54), w=1.2)
    if part == "neck": collar(p, C, 14, 6)
    if part == "face": moustache(p, (60, 38, 28), 1.05, True)
@hat("quiff")
def _(p): hair(p, [(-40, 8), (-42, -8), (-28, -18), (-26, -32), (-4, -40), (22, -38), (36, -26), (30, -14), (41, -6), (40, 8), (22, -3), (0, -4), (-22, -3)], (60, 38, 28), [(-18, -25), (0, -32), (20, -30)]); p.curve([(-24, -12), (-4, -20), (22, -16)], None, (96, 64, 46), 1.6)

@outfit("beekeeper", (250, 248, 240), "beeveil", glove=(214, 176, 120), tags="honey, city bees, rooftops, spring")
def _(p, part, C):
    if part == "legs": trousers(p, C); shoes(p, (120, 116, 108), (80, 76, 70), "boot")
    if part == "body": zipper(p, 0, (190, 190, 200)); pocket(p, -21, 80, 13, 10, (240, 236, 224), (228, 222, 206)); pocket(p, 21, 80, 13, 10, (240, 236, 224), (228, 222, 206)); p.poly([(21 + 4.4 * math.cos(a), 92 + 4.4 * math.sin(a) + 4) for a in [j * math.pi / 3 for j in range(6)]], (246, 190, 60), w=1.1); waist(p, C, 104)
    if part == "over":
        for x, y, s in ((-26, 99, 1), (40, 62, -1)): p.ell(x - 3 * s, y - 3.4, 3.4, 2.3, (220, 240, 250), w=.8); p.ell(x, y, 4.4, 3, (250, 196, 60), w=1); p.line([(x - .6, y - 2.6), (x - .6, y + 2.6)], INK, 1.3)
@hat("beeveil")
def _(p):
    d = shape(("M", -50, 4), ("Q", -58, 44, -44, 76), ("Q", 0, 86, 44, 76), ("Q", 58, 44, 50, 4), ("Q", 0, 12, -50, 4))
    with inside(p, d): p.rr(-62, 0, 62, 90, 0, (40, 40, 50), None, a=.10); [p.line([(x, 0), (x, 90)], (50, 50, 60), .7, .38) for x in range(-60, 61, 5)]; [p.line([(-62, y), (62, y)], (50, 50, 60), .7, .38) for y in range(4, 90, 5)]
    p.path(d, None, w=1.4); p.ell(0, 3, 64, 9, (226, 200, 150)); dome(p, (238, 214, 166), 38, -28, 2); band(p, (110, 82, 56), 39, -7, 1)

@outfit("mechanic", (106, 116, 130), "backcap", cuff=(84, 92, 106), glove=(64, 64, 74), tags="bike repair, car, TÜV, workshop, second-hand")
def _(p, part, C):
    if part == "legs": trousers(p, C, hem=(84, 92, 106)); [p.ell(x, y, 4, 2.6, (54, 52, 60), None, a=.6) for x, y in ((-22, 112), (16, 120))]; shoes(p, (88, 62, 46), (50, 44, 44), "boot")
    if part == "body": zipper(p); pocket(p, 21, 78, 13, 9, light(C, .08), dark(C, .1)); p.rr(-30, 78, -12, 86, 3, WHITE, w=1.1); p.text(-21, 82, "BÄRLI", 5.6, (214, 84, 50)); [p.ell(x, y, r, r * .7, (54, 52, 60), None, a=.6) for x, y, r in ((-18, 98, 5), (10, 102, 3.4), (28, 96, 3))]; waist(p, C, 102, (70, 60, 56))
    if part == "over": p.line([(21, 88), (21, 72)], INK, 5); p.line([(21, 88), (21, 72)], SILVER, 3); p.arc(21, 68, 4.4, 4.4, 130, 410, INK, 4.6); p.arc(21, 68, 4.4, 4.4, 130, 410, SILVER, 2.6); pocket(p, 21, 80, 13, 9, light(C, .08), dark(C, .1))
    if part == "neck": collar(p, dark(C, .08), 15, 7)
@hat("backcap")
def _(p): dome(p, (214, 92, 52), 43, -30, 5); [p.curve([(sd * 2, -29.5), (sd * 21, -18), (sd * 24, 3)], None, dark((214, 92, 52), .3), 1.1) for sd in (-1, 1)]; band(p, dark((214, 92, 52), .2), 43.5, -2, 7); p.path(shape(("M", -15, 3), ("Q", 0, -14, 15, 3), ("Q", 0, 7, -15, 3)), FUR, w=1.2); p.rr(-13, 1, 13, 5, 1.6, dark((214, 92, 52), .35), w=1)

@outfit("chimneysweep", (40, 40, 48), "sweephat", tags="good luck, New Year, heating, Schornsteinfeger")
def _(p, part, C):
    if part == "back": p.arc(30, 46, 30, 30, 200, 480, INK, 5.6); p.arc(30, 46, 30, 30, 200, 480, (120, 112, 104), 3.4); [p.line([(55, 10), (55 + 15 * math.cos(a), 10 + 15 * math.sin(a))], INK, 3.4) for a in [j * math.pi / 8 for j in range(16)]]; p.ell(55, 10, 4.4, None, SILVER, w=1.2)
    if part == "legs": trousers(p, C); shoes(p, BLACK, (80, 78, 84), "boot")
    if part == "body": [(p.ell(sd * 10, y, 2.5, None, GOLD, w=1), p.ell(sd * 10 - .8, y - .8, .7, None, WHITE, None)) for sd in (-1, 1) for y in (77, 86, 95)]; p.line([(0, 62), (0, 112)], light(C, .2), 1.2); waist(p, C, 101, (90, 82, 78)); [p.ell(x, y, 5, 3, (92, 90, 96), None, a=.35) for x, y in ((-28, 84), (26, 98))]
    if part == "over":          # four-leaf clover
        [p.ell(-24 + 3.2 * math.cos(a), 84 + 3.2 * math.sin(a), 3, None, (110, 196, 110), w=.9) for a in (.78, 2.35, 3.93, 5.5)]; p.line([(-24, 85), (-22, 92)], (70, 150, 80), 1.5)
    if part == "neck": scarf(p, WHITE, None, (8, 17))
    if part == "face": [p.ell(x, y, r, r * .6, (50, 46, 52), None, a=.5, blur=.8) for x, y, r in ((-31, 40, 6), (28, 47, 4), (6, 12, 4))]
@hat("sweephat")
def _(p): p.ell(0, 3, 58, 7.4, (34, 34, 42)); p.path(shape(("M", -34, 2), ("L", -37, -44), ("Q", 0, -51, 37, -44), ("L", 34, 2), ("Q", 0, 8, -34, 2)), (44, 44, 54)); p.ell(0, -44.6, 37, 4.6, (62, 62, 74)); band(p, (90, 88, 100), 34.6, -10, -2, 4); p.line([(-26, -38), (-25, -12)], WHITE, 2.4, .22)

@outfit("nurse", (236, 150, 176), "scrubcap", long=.55, tags="hospital, emergency room, doctor's appointment, vaccination")
def _(p, part, C):
    if part == "legs": trousers(p, C); shoes(p, WHITE, (240, 190, 206), "clog")
    if part == "body": vee(p, WHITE, 13, 84); p.curve([(-13, 63), (0, 85), (13, 63)], None, dark(C, .18), 2.6); pocket(p, 20, 82, 14, 11); p.rr(16, 78, 18, 88, .6, (60, 60, 70), w=.7); p.rr(20, 77, 22, 88, .6, (110, 196, 180), w=.7); pocket(p, -22, 94, 14, 10); pocket(p, 20, 82, 14, 11, light(C, .1))
    if part == "over": p.line([(-20, 70), (-20, 80)], SILVER, 1.6); p.ell(-20, 85, 5.4, None, WHITE, w=1.3); p.line([(-20, 85), (-20, 81.6)], INK, 1.1); p.line([(-20, 85), (-17.6, 86)], INK, 1.1)
@hat("scrubcap")
def _(p):
    d = dome(p, (246, 176, 196), 45, -30, 6)
    with inside(p, d): r = random.Random(3); [p.path(shape(("M", x, y + 3), ("C", x - 6, y - 1, x - 3, y - 5, x, y - 2), ("C", x + 3, y - 5, x + 6, y - 1, x, y + 3)), WHITE, None) for x, y in ((-30, -4), (-14, -16), (4, -6), (18, -20), (32, -4), (-2, -26))]
    p.path(d, None); band(p, (226, 130, 160), 45.5, 0, 7)

@outfit("teacher", (196, 142, 72), None, sleeve=(196, 142, 72), tags="school, German course, A1, Volkshochschule, exam")
def _(p, part, C):
    if part == "legs": trousers(p, (96, 78, 72)); shoes(p, (74, 46, 40), (40, 30, 30), "dress")
    if part == "body": opening(p, (250, 246, 236), 13); [p.line([(x, 50), (x, 112)], dark(C, .12), 1.1) for x in (-38, -32, -26, -20, 20, 26, 32, 38)]; [p.line([(sd * 13, 62), (sd * 11, 112)], dark(C, .3), 3) for sd in (-1, 1)]; buttons(p, (90, 60, 44), 14, (84, 92, 100)); pocket(p, -25, 90, 13, 10, dark(C, .07), dark(C, .2)); p.rr(-30, 84, -28, 96, .5, (226, 90, 70), w=.8); p.rr(-26, 83, -24, 96, .5, (250, 250, 250), w=.8); pocket(p, -25, 92, 13, 8, dark(C, .07))
    if part == "neck": collar(p, WHITE, 14, 7); bowtie(p, (120, 60, 96), 71, .8)
    if part == "face": glasses(p, (110, 50, 60), (240, 248, 255), a=.16)

@outfit("photographer", (150, 142, 112), "backcap", sleeve=(70, 72, 84), tags="photo spots, golden hour, exhibition, C/O Berlin")
def _(p, part, C):
    if part == "legs": trousers(p, (78, 80, 92)); [pocket(p, 19 * sd, 108, 11, 9, (92, 94, 108), (66, 68, 80)) for sd in (-1, 1)]; shoes(p, (196, 140, 84), (240, 226, 200), lace=CREAMY)
    if part == "body": opening(p, (70, 72, 84), 9); [pocket(p, sd * 24, y, 14, 10, light(C, .07), dark(C, .16)) for sd in (-1, 1) for y in (74, 89)]; [p.line([(sd * 9.6, 62), (sd * 8, 112)], dark(C, .25), 2) for sd in (-1, 1)]
    if part == "over":
        p.curve([(-26, 64), (-17, 78), (-10, 86)], None, INK, 4.4); p.curve([(26, 64), (17, 78), (10, 86)], None, INK, 4.4); p.curve([(-26, 64), (-17, 78), (-10, 86)], None, (224, 96, 80), 2.6); p.curve([(26, 64), (17, 78), (10, 86)], None, (224, 96, 80), 2.6)
        p.rr(-15, 84, 15, 102, 3, (48, 48, 58), w=1.5); p.rr(-6, 80.6, 6, 86, 1.4, (48, 48, 58), w=1.3); p.rr(-15, 87, 15, 90, 0, (196, 198, 210), None); p.ell(0, 94, 7.6, None, (82, 84, 98), w=1.4); p.ell(0, 94, 5, None, (40, 60, 96), w=1); p.ell(-1.6, 92.2, 1.5, None, WHITE, None); p.ell(11, 86.6, 1.5, None, RED, None)

@outfit("reporter", (252, 250, 244), "presshat", tags="breaking news, newspaper, interview, press")
def _(p, part, C):
    if part == "legs": trousers(p, (92, 84, 84)); shoes(p, (96, 58, 42), (60, 40, 34), "dress")
    if part == "body": [p.line([(x, 50), (x, 112)], (206, 204, 214), .9) for x in range(-40, 41, 6)]; buttons(p, (150, 146, 160), 0, (82, 90)); waist(p, (92, 84, 84), 101, (70, 44, 36)); straps(p, (92, 60, 50), 20, 104)
    if part == "over": p.rr(13, 84, 29, 104, 1.4, (250, 244, 224), w=1.3); [p.line([(15.6, y), (26.4, y)], (130, 130, 150), 1.1) for y in (91, 94.4, 97.8, 101)]; p.rr(13, 84, 29, 88, 1, (214, 84, 70), w=1); [p.ell(x, 84, 1, None, INK, None) for x in (16, 21, 26)]; p.line([(31, 82), (25, 98)], INK, 3.6); p.line([(31, 82), (25, 98)], (250, 190, 70), 2)
    if part == "neck": collar(p, WHITE, 15, 7); tie(p, (110, 64, 90), 71, 20, (200, 150, 170))
@hat("presshat")
def _(p): p.ell(0, 5, 58, 8, (150, 122, 96)); p.path(shape(("M", -37, 5), ("C", -40, -20, -32, -34, -16, -31), ("Q", 0, -23, 14, -31), ("C", 32, -34, 40, -20, 37, 5), ("Q", 0, 11, -37, 5)), (172, 142, 112)); band(p, (76, 54, 50), 38.5, -8, 1); p.c.save(); p.c.rotate(9, 20, -12); p.rr(9, -24, 31, -8, .8, WHITE, w=1.2); p.text(20, -16, "PRESS", 7, (200, 50, 50)); p.c.restore()

@outfit("pizzaiolo", (252, 252, 252), "slouchtoque", long=.55, tags="pizza, Neapolitan, oven, late slice")
def _(p, part, C):
    if part == "legs": trousers(p, (70, 70, 82)); [p.line([(19 * sd + x, 98), (19 * sd + x, 128)], (110, 110, 126), 1) for sd in (-1, 1) for x in (-5, 0, 5)]; shoes(p, (50, 48, 56), (200, 200, 210), "clog")
    if part == "body": apron(p, (64, 60, 68))
    if part == "over":
        p.path(shape(("M", -12, 80), ("Q", 0, 74, 12, 80), ("L", 1, 104), ("Q", 0, 105, -1, 104)), (252, 206, 110), w=1.3); p.path(shape(("M", -13.4, 81.4), ("Q", 0, 73, 13.4, 81.4), ("Q", 14, 77, 11, 75), ("Q", 0, 69, -11, 75), ("Q", -14, 77, -13.4, 81.4)), (214, 142, 76), w=1.3); [p.ell(x, y, 2.8, None, (214, 74, 54), w=.9) for x, y in ((-5, 84), (4.6, 86), (-.6, 93))]; [p.ell(x, y, 6, 2.2, WHITE, None, a=.5) for x, y in ((-28, 98), (26, 104))]
    if part == "neck": scarf(p, (214, 84, 60), None, (6, 15))
    if part == "face": moustache(p, (50, 34, 28), 1.1)
@hat("slouchtoque")
def _(p): p.curve([(-40, -4), (-50, -18), (-36, -32), (-16, -30), (0, -40), (22, -34), (44, -30), (54, -14), (44, -2)], WHITE, close=True); [p.curve([(x, -6), (x + 4, -16), (x + 1, -24)], None, (206, 208, 220), 1.3) for x in (-26, -8, 10, 28)]; band(p, (238, 238, 246), 42, -8, 5)

@outfit("iceseller", (252, 246, 248), "boater", long=.55, tags="ice cream, summer, price of a scoop, Kugel Eis")
def _(p, part, C):
    if part == "legs": trousers(p, (250, 240, 236)); shoes(p, (240, 130, 160), WHITE, lace=WHITE)
    if part == "body": [p.rr(x, 48, x + 5, 114, 0, (244, 150, 178), None) for x in range(-43, 44, 10)]; apron(p, (255, 252, 250), tie=(244, 150, 178))
    if part == "over": p.poly([(-7, 88), (7, 88), (0, 105)], (226, 168, 96), w=1.3); p.line([(-4.5, 91), (2, 101)], (180, 120, 60), .9); p.line([(4.5, 91), (-2, 101)], (180, 120, 60), .9); [p.ell(x, y, 6, None, c, w=1.2) for x, y, c in ((-4.4, 84, (190, 226, 200)), (4.4, 84, (120, 76, 56)), (0, 77, (250, 170, 190)))]
    if part == "neck": bowtie(p, (244, 110, 150), 70.5, .9)
@hat("boater")
def _(p): p.ell(0, 3, 56, 7, (244, 224, 170)); p.path(shape(("M", -36, 2), ("L", -35, -21), ("Q", 0, -27, 35, -21), ("L", 36, 2), ("Q", 0, 8, -36, 2)), (250, 234, 188)); [p.curve([(-35, y), (0, y + 5), (35, y)], None, (222, 196, 136), .9) for y in (-18, -13)]; band(p, (244, 110, 150), 36.4, -9, 1, 5.5)

@outfit("bellhop", (150, 38, 62), "pillbox", cuff=GOLD, glove=WHITE, tags="hotels, overnight stays, luggage, city tax")
def _(p, part, C):
    if part == "legs": trousers(p, (60, 44, 60), GOLD); shoes(p, BLACK, (60, 56, 66), "dress")
    if part == "body": [(p.ell(sd * (15 - j * 1.6), 74 + 9 * j, 2.5, None, GOLD, w=1), p.line([(sd * (13 - j * 1.6), 74 + 9 * j), (0, 76 + 9 * j)], GOLD, 1.5)) for sd in (-1, 1) for j in range(4)]; p.line([(0, 60), (0, 112)], dark(C, .35), 1.3); waist(p, (60, 44, 60), 106)
    if part == "over": [(p.ell(sd * 35, 71, 9.6, 4.6, GOLD, w=1.3), [p.line([(sd * 35 + x, 73), (sd * 35 + x * 1.1, 79)], GOLD, 1.9) for x in (-7, -3.5, 0, 3.5, 7)]) for sd in (-1, 1)]
    if part == "neck": rim(p, GOLD, 27, 9, 66, 3.4)
@hat("pillbox")
def _(p): p.c.save(); p.c.rotate(-7); p.path(shape(("M", -25, -4), ("L", -23, -27), ("Q", 0, -32, 23, -27), ("L", 25, -4), ("Q", 0, 2, -25, -4)), (150, 38, 62)); p.ell(0, -27.4, 23, 3.6, (184, 60, 84)); p.curve([(-25, -7), (0, -2), (25, -7)], None, GOLD, 3); p.curve([(-23.4, -23), (0, -18), (23.4, -23)], None, GOLD, 2); p.ell(0, -29, 2.6, None, GOLD, w=1); p.c.restore()

# ================================================================== stage
@outfit("busker", (122, 84, 62), "flatcap", sleeve=(232, 222, 200), tags="street music, Mauerpark, Warschauer Brücke, live music")
def _(p, part, C):
    if part == "back": p.line([(26, 70), (64, 6)], INK, 9); p.line([(26, 70), (64, 6)], (110, 70, 46), 6.4); p.c.save(); p.c.rotate(31, 66, 2); p.rr(60, -14, 72, 5, 2, (80, 50, 36)); [p.ell(x, y, 1.5, None, SILVER, w=.7) for x in (59, 73) for y in (-10, -5, 0)]; p.c.restore()
    if part == "legs": trousers(p, (84, 88, 100), rip=True); shoes(p, (124, 78, 50), (70, 50, 40), "boot")
    if part == "body": opening(p, (232, 222, 200), 11); buttons(p, GOLD, 12.5, (82, 90)); p.ell(-20, 84, 4, None, (244, 120, 90), w=1); p.ell(-28, 92, 3.2, None, (120, 196, 180), w=1)
    if part == "over": p.line([(-34, 66), (30, 104)], INK, 6.6); p.line([(-34, 66), (30, 104)], (206, 110, 70), 4.4); [p.line([(-34 + 64 * u, 66 + 38 * u - 1.4), (-34 + 64 * u, 66 + 38 * u + 1.6)], CREAMY, 1.5) for u in (.15, .3, .45, .6, .75, .9)]
    if part == "neck": scarf(p, (150, 72, 96), (226, 170, 180), (8, 18), -1)

@outfit("mime", (252, 252, 252), "blackberet", glove=WHITE, rings=(40, 40, 50), tags="street theatre, silence, Ruhezeit, no words")
def _(p, part, C):
    if part == "legs": trousers(p, (40, 40, 50)); shoes(p, (40, 40, 50), (230, 230, 236), "dress")
    if part == "body": stripes(p, (40, 40, 50), (70, 79, 88, 97, 106), 4.6); waist(p, (40, 40, 50), 99); straps(p, (226, 60, 80), 19, 102)
    if part == "over": p.ell(19, 101, 2.4, None, GOLD, w=1); p.ell(-19, 101, 2.4, None, GOLD, w=1)
    if part == "neck": p.path(shape(("M", -18, 66), ("Q", 0, 74, 18, 66), ("L", 15, 71), ("Q", 0, 79, -15, 71)), (226, 60, 80), w=1.3)
    if part == "face": [(p.line([(19 * sd, 14.5), (19 * sd, 18.5)], INK, 1.9), p.line([(19 * sd, 40.5), (19 * sd, 46)], INK, 1.9)) for sd in (-1, 1)]; [p.ell(32 * sd, 44, 4.6, None, (244, 90, 110), None, a=.9) for sd in (-1, 1)]
@hat("blackberet")
def _(p): p.c.save(); p.c.rotate(-8); p.curve([(-42, 0), (-54, -12), (-34, -28), (2, -32), (36, -24), (46, -8), (38, 2)], (44, 44, 54), close=True); p.curve([(-36, 3), (0, -3), (38, 3)], None, INK, 5); p.line([(0, -31), (3, -38)], INK, 3.6); p.curve([(-36, -14), (-16, -24), (6, -26)], None, WHITE, 2, a=.25); p.c.restore()

@outfit("ballet", (248, 178, 200), "bun", sleeve=FUR, tags="Staatsballett, opera tickets, dance, Swan Lake")
def _(p, part, C):
    if part == "legs": [p.rr(19 * sd - 9.6, 98, 19 * sd + 9.6, 130, 2, (252, 224, 230), w=1.2) for sd in (-1, 1)]; [p.line([(19 * sd - 9, 112 + 5 * j), (19 * sd + 9, 116 + 5 * j)], (240, 140, 170), 1.8) or p.line([(19 * sd + 9, 112 + 5 * j), (19 * sd - 9, 116 + 5 * j)], (240, 140, 170), 1.8) for sd in (-1, 1) for j in range(2)]; shoes(p, (244, 150, 180), (214, 110, 146), "dress")
    if part == "back": [p.ell(0, 99, 62 - 3 * j, 16 - 2 * j, light(C, .25 + .15 * j), (226, 140, 170), 1.3) for j in range(2)]
    if part == "body": p.poly([(-50, 40), (50, 40), (50, 70), (20, 74), (0, 82), (-20, 74), (-50, 70)], FUR, None); p.curve([(-42, 70), (-20, 74), (0, 82), (20, 74), (42, 70)], None, WHITE, 2.6); [p.line([(0, 84), (x, 112)], (226, 140, 170), 1) for x in (-12, 0, 12)]
    if part == "over":
        d = [(-60, 100)]; r = random.Random(4); n = 15
        for k in range(n + 1): u = k / n; d.append((-60 + 120 * u, 104 + 10 * math.sin(math.pi * u) + (4 if k % 2 else -2)))
        d += [(60, 98), (40, 90), (0, 95), (-40, 90)]; p.curve(d, grad(88, 118, (255, 214, 226), (250, 184, 206)), close=True, w=1.5); [p.line([(x * .7, 95), (x, 110)], WHITE, 1.1, .8) for x in range(-50, 51, 10)]; [p.ell(x * .8, 103 + 4 * (1 - abs(x) / 50), 1, None, WHITE, None) for x in range(-50, 51, 14)]
@hat("bun")
def _(p): hair(p, [(-43, 12), (-45, -6), (-24, -17), (0, -19), (24, -17), (45, -6), (43, 12), (24, -2), (0, -6), (-24, -2)], (84, 52, 40), [(-26, -9), (0, -13), (22, -10)]); p.ell(0, -27, 15, 13, (84, 52, 40)); p.curve([(-8, -27), (0, -34), (8, -28), (2, -23)], None, (128, 86, 64), 1.8); p.curve([(-16, -18), (0, -14), (16, -18)], None, (244, 130, 170), 4); [p.ell(x, -7 + abs(x) * .14, 2, None, WHITE, w=.8) for x in (-24, -12, 0, 12, 24)]

@outfit("maestro", (34, 34, 42), "wildhair", cuff=WHITE, tags="Philharmonie, classical concerts, lunch concert, orchestra")
def _(p, part, C):
    if part == "back": [p.path(shape(("M", sd * 8, 90), ("L", sd * 40, 92), ("Q", sd * 38, 124, sd * 26, 134), ("L", sd * 12, 118)), C, w=1.5) for sd in (-1, 1)]
    if part == "legs": trousers(p, (34, 34, 42), (80, 80, 92)); shoes(p, BLACK, (70, 70, 80), "dress")
    if part == "body": opening(p, WHITE, 16); p.path(shape(("M", -15, 84), ("L", 0, 96), ("L", 15, 84), ("L", 14, 112), ("L", -14, 112)), (244, 244, 250), w=1.1); lapels(p, (54, 54, 66), 15, 97, 25); buttons(p, GOLD, 0, (82, 89), 1.5)
    if part == "neck": collar(p, WHITE, 13, 6); bowtie(p, WHITE, 71, .95)
@hat("wildhair")
def _(p): hair(p, [(-44, 22), (-60, 22), (-52, 10), (-66, 2), (-52, -6), (-58, -22), (-40, -20), (-36, -36), (-20, -27), (-6, -42), (6, -28), (22, -40), (28, -24), (46, -30), (44, -12), (62, -8), (52, 4), (64, 14), (50, 16), (46, 24), (40, 4), (22, -6), (0, -8), (-22, -6), (-40, 4)], (226, 228, 238)); [p.curve(q, None, (176, 180, 198), 1.5) for q in ([(-30, -8), (-38, -16), (-46, -14)], [(-8, -12), (-10, -24), (-16, -28)], [(12, -12), (18, -24), (24, -28)], [(34, -6), (44, -10), (50, -6)])]

@outfit("clown", (250, 236, 210), "clownhair", glove=WHITE, cuff=(240, 110, 70), tags="circus, kids, joke, Fasching, what a circus")
def _(p, part, C):
    if part == "legs": trousers(p, (150, 90, 200), wide=3, hem=(240, 110, 70)); [p.path(shape(("M", 22 * sd - 13, 138.8), ("Q", 22 * sd - 14, 126, 22 * sd, 127), ("Q", 22 * sd + 14 + 6 * sd, 124, 22 * sd + 14 + 6 * sd, 138.8)), (240, 110, 70)) for sd in (-1, 1)]
    if part == "body": [p.ell(x, y, 5, None, c, w=1) for x, y, c in ((-28, 80, (240, 110, 150)), (26, 78, (110, 200, 190)), (-16, 96, (250, 180, 80)), (18, 98, (150, 90, 200)), (36, 92, (240, 110, 150)), (-38, 96, (110, 200, 190)))]; [p.ell(0, y, 5.6, None, (240, 110, 70), w=1.2) for y in (84, 97)]
    if part == "neck":
        for k in range(13): a = math.pi * (.02 + .96 * k / 12); p.ell(-34 * math.cos(a), 64 + 13 * math.sin(a), 6.8, None, ((110, 200, 190), (255, 250, 244))[k % 2], w=1.2)
    if part == "face": p.ell(0, 43, 8, None, (240, 70, 90), w=1.3); p.ell(-2.6, 40, 2.2, None, WHITE, None, a=.9); [p.poly([(19 * sd, 9), (19 * sd + 3.4, 15), (19 * sd - 3.4, 15)], (150, 90, 200), None) for sd in (-1, 1)]
@hat("clownhair")
def _(p):
    for sd in (-1, 1): [p.ell(sd * x, y, r, None, (250, 140, 60), w=1.5) for x, y, r in ((46, 24, 13), (54, 8, 14), (42, -6, 13))]; [p.ell(sd * x, y, r, None, (250, 140, 60), None) for x, y, r in ((48, 22, 11.4), (53, 9, 12), (43, -3, 11))]; [p.arc(sd * x, y, 5, 5, 180, 330, (255, 190, 120), 1.5) for x, y in ((52, 6), (47, 22), (42, -7))]
    p.poly([(-15, -4), (15, -4), (3, -38)], (150, 90, 200)); [p.ell(x, y, 2.4, None, (255, 236, 200), None) for x, y in ((-4, -10), (6, -14), (1, -24))]; p.ell(3, -40, 5.6, None, (110, 200, 190), w=1.2); p.curve([(-16, -3), (0, 1), (16, -3)], None, (240, 110, 70), 4)

@outfit("gamer", (46, 42, 64), "catphones", cuff=(150, 90, 240), tags="gaming, Computerspielemuseum, esports, rainy day")
def _(p, part, C):
    if part == "legs": trousers(p, (60, 58, 76), (150, 90, 240)); shoes(p, (240, 240, 248), (150, 90, 240), lace=(90, 230, 210))
    if part == "body": p.poly([(-50, 66), (0, 90), (50, 66), (50, 72), (0, 97), (-50, 72)], (150, 90, 240), None); p.path(shape(("M", -26, 97), ("L", 26, 97), ("L", 30, 114), ("L", -30, 114)), dark(C, .2), w=1.2); [p.line([(sd * 6, 70), (sd * 7, 82)], WHITE, 1.8) for sd in (-1, 1)]
    if part == "over":
        d = shape(("M", -16, 84), ("Q", 0, 81, 16, 84), ("C", 24, 86, 27, 102, 20, 103), ("C", 15, 103, 13, 96, 9, 95.5), ("L", -9, 95.5), ("C", -13, 96, -15, 103, -20, 103), ("C", -27, 102, -24, 86, -16, 84)); p.path(d, (240, 240, 248), w=1.5); p.line([(-15, 90), (-8, 90)], INK, 2.6); p.line([(-11.5, 86.6), (-11.5, 93.4)], INK, 2.6); [p.ell(x, y, 1.7, None, c, w=.7) for x, y, c in ((12, 86.8, (240, 90, 130)), (15.4, 90, (90, 220, 200)), (12, 93, (250, 190, 70)), (8.6, 90, (150, 90, 240)))]
@hat("catphones")
def _(p): p.arc(0, 24, 49, 44, 186, 354, INK, 10); p.arc(0, 24, 49, 44, 186, 354, (240, 240, 248), 7); [(p.poly([(sd * 12, -19), (sd * 33, -10), (sd * 30, -33)], (240, 240, 248)), p.poly([(sd * 17, -18), (sd * 29, -13), (sd * 27.4, -27)], (90, 230, 210), None), p.rr(sd * 50 - 8, 12, sd * 50 + 8, 42, 6, (240, 240, 248)), p.rr(sd * 51 - 4, 17, sd * 51 + 4, 37, 4, (150, 90, 240), w=1.1)) for sd in (-1, 1)]; p.curve([(-50, 40), (-44, 56), (-26, 58)], None, INK, 4); p.curve([(-50, 40), (-44, 56), (-26, 58)], None, (200, 200, 216), 2); p.ell(-24, 58, 4, 3, (60, 58, 76), w=1.1)

@outfit("aerobics", (255, 90, 170), "sweatneon", sleeve=FUR, tags="gym, New Year goals, Urban Sports, 80s party")
def _(p, part, C):
    if part == "legs": [p.rr(19 * sd - 9.6, 98, 19 * sd + 9.6, 130, 2, (110, 80, 220), w=1.2) for sd in (-1, 1)]; [(p.rr(19 * sd - 11.6, 112, 19 * sd + 11.6, 129, 4, (120, 240, 200)), [p.curve([(19 * sd - 11, y), (19 * sd, y + 1.6), (19 * sd + 11, y)], None, (60, 180, 150), 1.1) for y in (116, 120, 124)]) for sd in (-1, 1)]; shoes(p, WHITE, (255, 190, 220), lace=(255, 90, 170))
    if part == "body": p.poly([(-50, 40), (-24, 40), (-20, 72), (0, 86), (20, 72), (24, 40), (50, 40), (50, 66), (-50, 66)], FUR, None); p.curve([(-24, 52), (-19, 72), (0, 86), (19, 72), (24, 52)], None, INK, 1.4); p.poly([(-50, 84), (50, 70), (50, 78), (-50, 93)], (120, 240, 200), None); p.poly([(-50, 96), (50, 82), (50, 86), (-50, 101)], (255, 236, 90), None); p.poly([(-50, 116), (-30, 104), (0, 102), (30, 104), (50, 116)], (110, 80, 220), w=1.3); p.curve([(-46, 101), (0, 106), (46, 101)], None, (255, 236, 90), 3.6)
@hat("sweatneon")
def _(p): hair(p, [(-36, 2), (-44, -12), (-30, -16), (-34, -30), (-16, -26), (-10, -40), (4, -28), (18, -38), (22, -24), (38, -26), (34, -12), (44, -4), (34, 2)], (240, 190, 100), [(-18, -18), (0, -22), (18, -20)]); headband(p, (120, 240, 200), (255, 90, 170))

@outfit("dandy", (116, 108, 112), "fedora20", tags="1920s, Babylon Berlin, Clärchens Ballhaus, swing")
def _(p, part, C):
    if part == "legs": trousers(p, C); [p.line([(19 * sd + x, 99), (19 * sd + x, 126)], (200, 194, 198), .8) for sd in (-1, 1) for x in (-6, -2, 2, 6)]; shoes(p, (60, 40, 40), (40, 30, 30), "dress"); [p.rr(22 * sd - 9, 124, 22 * sd + 9, 131.6, 2, WHITE, w=1.2) or [p.ell(22 * sd + 5, y, .9, None, INK, None) for y in (126.4, 129.4)] for sd in (-1, 1)]
    if part == "body": [p.line([(x, 50), (x, 112)], (200, 194, 198), .9) for x in range(-42, 43, 6)]; vee(p, WHITE, 15, 90); p.poly([(-12, 74), (12, 74), (8, 94), (0, 98), (-8, 94)], (150, 60, 80), w=1.1); lapels(p, (96, 88, 94), 13, 97, 24); buttons(p, (60, 50, 54), 0, (101,)); p.curve([(5, 88), (13, 96), (22, 90)], None, GOLD, 1.5); p.rr(20, 74, 28, 78, .5, WHITE, w=1); p.poly([(21, 75), (23, 70), (25, 74), (27, 70.6), (27.6, 75)], WHITE, w=1)
    if part == "neck": collar(p, WHITE, 13, 6); tie(p, (60, 46, 56), 71, 14)
    if part == "face": moustache(p, (50, 34, 30), .62)
@hat("fedora20")
def _(p): p.path(shape(("M", -58, 2), ("Q", -40, 14, 0, 11), ("Q", 40, 10, 58, -3), ("Q", 36, -2, 0, -3), ("Q", -36, -3, -58, 2)), (98, 90, 96)); p.path(shape(("M", -36, 1), ("C", -40, -24, -30, -37, -15, -33), ("Q", 0, -25, 15, -34), ("C", 31, -38, 39, -22, 36, 0), ("Q", 0, 7, -36, 1)), (120, 112, 118)); band(p, (48, 42, 48), 37.4, -12, -2)

@outfit("flapper", (40, 36, 48), "feather20", sleeve=FUR, tags="1920s, Babylon Berlin, Bohème Sauvage, Charleston")
def _(p, part, C):
    if part == "legs": [p.rr(19 * sd - 9.6, 112, 19 * sd + 9.6, 130, 2, (60, 54, 66), w=1.2) for sd in (-1, 1)]; shoes(p, (214, 170, 90), (150, 110, 50), "dress")
    if part == "body": p.poly([(-50, 40), (50, 40), (50, 66), (18, 70), (0, 80), (-18, 70), (-50, 66)], FUR, None); p.curve([(-44, 66), (-18, 70), (0, 80), (18, 70), (44, 66)], None, GOLD, 2); [p.poly([(x, 80 + 5 * (j % 2)), (x + 4, 86 + 5 * (j % 2)), (x, 92 + 5 * (j % 2)), (x - 4, 86 + 5 * (j % 2))], None, GOLD, 1.2) for j, x in enumerate(range(-32, 33, 8))]
    if part == "over":
        for y, w_, c in ((98, 46, GOLD), (107, 47, (60, 54, 70))): p.curve([(-w_ + 4, y - 5), (0, y), (w_ - 4, y - 5)], None, INK, 3); [p.line([(x, y - 2.4 - 3 * (abs(x) / 45) ** 2), (x * 1.04 + 1.5 * math.sin(x), y + 11 - 2 * (abs(x) / 45) ** 2)], INK, 3.6) for x in range(-42, 43, 5)]; [p.line([(x, y - 2.4 - 3 * (abs(x) / 45) ** 2), (x * 1.04 + 1.5 * math.sin(x), y + 11 - 2 * (abs(x) / 45) ** 2)], c, 2) for x in range(-42, 43, 5)]
    if part == "neck": [chain(p, WHITE, 20 + 3 * j, 66, 18 + 9 * j, 1.7, 15 + 3 * j) for j in range(2)]
@hat("feather20")
def _(p): p.path(shape(("M", 20, 4), ("C", 10, -22, 20, -46, 40, -58), ("C", 50, -44, 46, -16, 30, 6)), (244, 240, 248)); [p.line([(27, 2 - 10 * j), (27 + 14 * (1 if j % 2 else -.6), -8 - 10 * j)], (196, 190, 210), 1.1) for j in range(5)]; p.curve([(25, 4), (28, -24), (40, -56)], None, (150, 140, 170), 1.4); headband(p, (40, 36, 48), GOLD); p.poly([(27, -4), (34, 5), (27, 14), (20, 5)], GOLD, w=1.3); p.ell(27, 5, 3, None, (214, 60, 90), w=1)

@outfit("spy", (70, 72, 82), "spyhat", tags="Spy Museum, Glienicke Bridge, secrets, Cold War, Stasi")
def _(p, part, C):
    if part == "legs": trousers(p, (50, 50, 60)); shoes(p, BLACK, (70, 70, 80), "dress")
    if part == "body": p.line([(4, 60), (4, 112)], dark(C, .4), 1.4); [p.ell(x, y, 2.1, None, (40, 40, 48), w=.9) for x in (-9, 12) for y in (80, 90)]; p.curve([(-46, 97), (0, 103), (46, 97)], None, INK, 7.6); p.curve([(-46, 97), (0, 103), (46, 97)], None, dark(C, .2), 5.2); p.rr(-6, 98, 6, 107, 1.4, SILVER, w=1.2); p.rr(-3, 100.4, 3, 104.6, .6, dark(C, .2), None)
    if part == "over": p.path(shape(("M", -43, 84), ("Q", -46, 112, -40, 120), ("Q", 0, 128, 40, 120), ("Q", 46, 112, 43, 84), ("L", 40, 104), ("Q", 0, 112, -40, 104)), C, w=1.4); p.line([(4, 109), (5, 124)], dark(C, .4), 1.3)
    if part == "neck": [p.poly([(sd * 2, 76), (sd * 36, 52), (sd * 40, 66), (sd * 18, 82)], dark(C, .12), w=1.5) for sd in (-1, 1)]
    if part == "face": glasses(p, (24, 24, 30), (20, 20, 28), 10.5, "round", a=.93)
@hat("spyhat")
def _(p): p.path(shape(("M", -60, 10), ("Q", -40, -2, 0, 2), ("Q", 40, -2, 60, 10), ("Q", 30, 15, 0, 13), ("Q", -30, 15, -60, 10)), (64, 66, 76)); p.path(shape(("M", -38, 5), ("C", -41, -18, -32, -31, -15, -28), ("Q", 0, -20, 15, -28), ("C", 32, -31, 41, -18, 38, 5), ("Q", 0, 11, -38, 5)), (82, 84, 96)); band(p, (34, 34, 42), 39, -7, 3)

# ================================================================== sport
@outfit("lifeguard", (226, 62, 56), "sunvisor", sleeve=FUR, tags="Strandbad, Freibad, Wannsee, swimming, heatwave")
def _(p, part, C):
    if part == "legs": trousers(p, (252, 250, 246), C, long=.5); [(p.rr(22 * sd - 12, 135, 22 * sd + 12, 139, 2, (250, 200, 150)), p.rr(22 * sd - 11, 127, 22 * sd + 11, 137, 5, FUR_D), p.line([(22 * sd - 8, 136), (22 * sd, 129), (22 * sd + 8, 136)], C, 3.2)) for sd in (-1, 1)]
    if part == "body": p.poly([(-50, 40), (-22, 40), (-16, 70), (0, 75), (16, 70), (22, 40), (50, 40), (50, 64), (-50, 64)], FUR, None); [p.curve([(-18, y), (-9, y - 4), (0, y), (9, y + 4), (18, y)], None, WHITE, 3) for y in (84, 93)]; waist(p, (252, 250, 246), 103)
    if part == "over": p.arc(36, 96, 15, 15, 0, 360, INK, 10); p.arc(36, 96, 15, 15, 0, 360, WHITE, 7.4); [p.arc(36, 96, 15, 15, a, a + 45, C, 7.4) for a in (0, 90, 180, 270)]
    if part == "neck": p.curve([(-18, 66), (-8, 80), (-5, 84)], None, (250, 196, 80), 1.8); p.curve([(16, 66), (4, 80), (-3, 84)], None, (250, 196, 80), 1.8); p.rr(-9, 83, 1, 89, 2.6, SILVER, w=1.1); p.ell(-7, 86.6, 1, None, INK, None)
@hat("sunvisor")
def _(p): headband(p, WHITE, (226, 62, 56)); p.path(shape(("M", -36, 7), ("Q", 0, -2, 36, 7), ("Q", 46, 17, 36, 18), ("Q", 0, 7, -36, 18), ("Q", -46, 17, -36, 7)), (226, 62, 56))

@outfit("referee", (250, 250, 252), None, long=.55, sleeve=(40, 40, 50), tags="rules, fines, fair play, versus, penalty")
def _(p, part, C):
    if part == "legs": trousers(p, (40, 40, 50), long=.45); socks(p, (40, 40, 50), 115, WHITE); shoes(p, (40, 40, 50), (220, 255, 90), lace=(220, 255, 90))
    if part == "body": [p.rr(x, 46, x + 7, 114, 0, (40, 40, 50), None) for x in range(-45, 46, 14)]; waist(p, (40, 40, 50), 103); pocket(p, 21, 79, 12, 10, WHITE)
    if part == "over": p.c.save(); p.c.rotate(9, 21, 76); p.rr(17, 70, 27, 84, 1, (226, 50, 50), w=1.2); p.c.restore(); p.c.save(); p.c.rotate(-8, 18, 76); p.rr(13.6, 71, 23, 84, 1, (250, 206, 60), w=1.2); p.c.restore(); pocket(p, 21, 79, 12, 10, WHITE)
    if part == "neck": collar(p, (40, 40, 50), 15, 7); p.curve([(-20, 66), (-16, 80), (-13, 86)], None, (226, 50, 50), 1.9); p.curve([(4, 70), (-6, 82), (-12, 86)], None, (226, 50, 50), 1.9); p.ell(-14, 89, 4.2, None, SILVER, w=1.2); p.rr(-14, 85, -4, 88.6, 1, SILVER, w=1.1)

@outfit("climber", (90, 186, 170), "minibeanie", sleeve=FUR, tags="bouldering, climbing hall, Der Kegel, rainy day sport")
def _(p, part, C):
    if part == "legs": trousers(p, (122, 104, 92), long=.8, hem=(150, 130, 116)); [p.path(shape(("M", 22 * sd - sd * 10, 138), ("L", 22 * sd - sd * 10, 127), ("Q", 22 * sd, 124, 22 * sd + sd * 9, 130), ("Q", 22 * sd + sd * 15, 134, 22 * sd + sd * 13, 138)), (240, 120, 70)) or p.line([(22 * sd - sd * 6, 130), (22 * sd + sd * 6, 131)], WHITE, 2) for sd in (-1, 1)]
    if part == "body": p.poly([(-50, 40), (-22, 40), (-16, 70), (0, 75), (16, 70), (22, 40), (50, 40), (50, 62), (-50, 62)], FUR, None); p.poly([(-16, 94), (-4, 80), (2, 86), (8, 77), (20, 94)], WHITE, w=1.1); p.poly([(5, 81), (8, 77), (11.4, 82), (8.4, 83.6)], (90, 120, 130), None); waist(p, (122, 104, 92), 103)
    if part == "over": p.curve([(-34, 99), (0, 105), (34, 99)], None, INK, 7); p.curve([(-34, 99), (0, 105), (34, 99)], None, (240, 120, 70), 4.8); [p.ell(x, 110, 3, 5, None, INK, 3.4) or p.ell(x, 110, 3, 5, None, SILVER, 1.8) for x in (-22, -14)]; p.rr(22, 100, 37, 117, 4, (110, 80, 170), w=1.5); p.ell(29.5, 100.6, 7.4, 2.8, WHITE, w=1.2); [p.ell(x, y, r, None, WHITE, None, a=.8) for x, y, r in ((27, 96, 2), (33, 95, 1.5), (30, 92, 1.2))]
@hat("minibeanie")
def _(p): dome(p, (240, 120, 70), 36, -33, -4); [p.curve([(x, -6), (x * .9, -18), (x * .6, -28)], None, dark((240, 120, 70), .2), 1.3) for x in (-24, -12, 0, 12, 24)]; band(p, dark((240, 120, 70), .12), 38, -9, 1); p.rr(8, -5, 20, 3, 1, WHITE, w=1)

@outfit("pingpong", (248, 130, 70), "sweatping", long=.55, cuff=WHITE, tags="table tennis, parks, Rundlauf, free sport outside")
def _(p, part, C):
    if part == "legs": trousers(p, (64, 62, 76), long=.45); socks(p, WHITE, 116, C); shoes(p, WHITE, (210, 210, 220), lace=C)
    if part == "body": p.line([(0, 64), (0, 82)], dark(C, .3), 1.3); buttons(p, WHITE, 0, (74, 80), 1.3); stripes(p, WHITE, (92,), 3); waist(p, (64, 62, 76), 104)
    if part == "over": p.line([(24, 104), (30, 114)], INK, 8); p.line([(24, 104), (30, 114)], (214, 164, 106), 5.4); p.ell(20, 93, 12.4, 13.4, (196, 44, 56), w=1.6); p.path(shape(("M", 15, 105), ("L", 27, 103), ("L", 28, 107), ("L", 19, 109)), (214, 164, 106), w=1.1); p.arc(20, 93, 8.6, 9.6, 190, 260, WHITE, 1.8, .6); p.ell(-22, 84, 5, None, WHITE, w=1.3)
    if part == "neck": collar(p, WHITE, 15, 7)
@hat("sweatping")
def _(p): headband(p, WHITE, (248, 130, 70))

@outfit("karate", (252, 252, 252), "karateband", tags="self-defence, kick off, discipline, martial arts club")
def _(p, part, C):
    if part == "legs": trousers(p, C, wide=2.6); paws(p)
    if part == "body": p.poly([(-12, 60), (12, 60), (0, 82)], FUR, w=1.2); p.poly([(8, 60), (17, 60), (-16, 100), (-26, 100)], (238, 240, 248), w=1.3); p.poly([(-17, 60), (-8, 60), (4, 76), (-2, 83)], (238, 240, 248), w=1.3)
    if part == "over": p.curve([(-43, 95), (0, 101), (43, 95)], None, INK, 8.6); p.curve([(-43, 95), (0, 101), (43, 95)], None, (44, 42, 52), 6); [p.poly([(0, 100), (sd * 6, 101), (sd * 14, 119), (sd * 7, 121)], (44, 42, 52), w=1.3) for sd in (-1, 1)]; p.rr(-5, 96, 5, 106, 2, (60, 58, 70), w=1.3); [p.line([(sd * 9, 116.4), (sd * 13.4, 115)], GOLD, 1.8) for sd in (-1, 1)]
@hat("karateband")
def _(p): p.poly([(42, 8), (64, 2), (58, 10), (66, 16), (43, 14)], (44, 42, 52), w=1.3); headband(p, (44, 42, 52)); p.ell(0, 4.6, 4, 3, (240, 120, 70), None)

@outfit("varsity", (140, 44, 62), None, sleeve=(246, 236, 214), cuff=(140, 44, 62), tags="university, semester ticket, Erasmus, students, Mensa")
def _(p, part, C):
    if part == "back": p.rr(-38, 30, 38, 96, 14, (90, 96, 110))
    if part == "legs": trousers(p, (104, 108, 124), hem=(140, 146, 164)); shoes(p, (246, 236, 214), (140, 44, 62), lace=(140, 44, 62))
    if part == "body": opening(p, WHITE, 8); [(p.ell(10.4, y, 1.5, None, WHITE, w=.8)) for y in (76, 84, 92)]; p.text(-22, 83, "B", 19, (246, 236, 214), out=INK, ow=1.5); p.text(-22, 83, "B", 19, (246, 236, 214)); p.poly([(-50, 103), (0, 107), (50, 103), (50, 114), (-50, 114)], (246, 236, 214), w=1.2); p.curve([(-50, 107), (0, 110.6), (50, 107)], None, C, 1.9); [p.line([(sd * 25, 56), (sd * 31, 100)], INK, 7) or p.line([(sd * 25, 56), (sd * 31, 100)], (90, 96, 110), 4.8) for sd in (-1, 1)]
    if part == "neck": rim(p, C, 26, 10, 65, 5.4); p.arc(0, 65, 26, 10, 14, 166, (246, 236, 214), 1.4)

# ================================================================== home and weather
@outfit("duvet", (236, 226, 244), "messyhair", sleeve=(236, 226, 244), tags="heating costs, cold flat, sick day, stay in bed, Sunday")
def _(p, part, C):
    if part == "legs": [p.rr(22 * sd - 13, 127, 22 * sd + 13, 139, 6, (250, 190, 200)) or (p.ell(22 * sd - 4, 131, 1.3, None, INK, None), p.ell(22 * sd + 4, 131, 1.3, None, INK, None), p.ell(22 * sd, 134, 1.6, 1.1, (230, 100, 130), None)) for sd in (-1, 1)]
    if part == "over":
        d = shape(("M", -30, 58), ("C", -58, 68, -62, 104, -56, 126), ("Q", -30, 133, 0, 129), ("Q", 30, 133, 56, 126), ("C", 62, 104, 58, 68, 30, 58)); p.path(d, grad(58, 130, light(C, .3), dark(C, .08)), w=1.8); shade(p, d, .12)
        with inside(p, d): [p.curve([(x * .5, 56), (x * .9, 92), (x, 132)], None, (190, 176, 210), 1.5) for x in (-50, -26, 26, 50)]; [p.curve([(-62, y), (-20, y + 6), (20, y + 6), (62, y)], None, (190, 176, 210), 1.5) for y in (84, 106)]; [p.ell(x, y, 2.2, None, (246, 180, 200), None) for x, y in ((-44, 98), (-16, 76), (18, 98), (44, 76), (-36, 120), (38, 120))]
        p.path(d, None, w=1.8); p.path(shape(("M", -3, 62), ("Q", 2, 96, -2, 130), ("Q", 5, 130, 8, 128), ("Q", 9, 94, 4, 62)), light(C, .5), w=1.3)
        p.rr(-16, 84, 12, 110, 8, (226, 96, 96), w=1.5); p.rr(-6, 79, 2, 86, 2, (170, 60, 66), w=1.3); [p.line([(x, 90), (x, 105)], (190, 70, 74), 1.3) for x in (-10, -5, 1, 6)]
    if part == "neck": p.path(shape(("M", -36, 62), ("Q", 0, 74, 36, 62), ("Q", 40, 70, 34, 75), ("Q", 0, 86, -34, 75), ("Q", -40, 70, -36, 62)), light(C, .35), w=1.4)
@hat("messyhair")
def _(p): hair(p, [(-34, 2), (-46, -6), (-34, -11), (-42, -26), (-24, -20), (-22, -36), (-6, -24), (4, -42), (12, -24), (30, -33), (28, -17), (46, -16), (35, -5), (38, 3), (22, -5), (10, 2), (-2, -6), (-16, 2)], (112, 72, 46), [(-20, -12), (-4, -16), (14, -14)])

@outfit("raincape", (178, 150, 226), "rainhood", sleeve=(178, 150, 226), tags="rain, umbrella weather, November, open-air cancelled")
def _(p, part, C):
    if part == "legs": [p.rr(19 * sd - 9.6, 98, 19 * sd + 9.6, 120, 2, (90, 84, 110), w=1.2) for sd in (-1, 1)]; shoes(p, (250, 140, 120), (200, 90, 80), "boot")
    if part == "over":
        d = shape(("M", -28, 60), ("C", -50, 72, -58, 96, -60, 114), ("Q", -30, 122, 0, 121), ("Q", 30, 122, 60, 114), ("C", 58, 96, 50, 72, 28, 60)); p.path(d, C, w=1.7); shade(p, d, .14)
        with inside(p, d): [p.curve([(x * .4, 60), (x, 122)], None, light(C, .3), 1.6, a=.8) for x in (-46, -24, 24, 46)]; [(p.ell(x, y, 1.3, 1.9, WHITE, None, a=.9)) for x, y in ((-36, 86), (-18, 100), (14, 84), (34, 98), (-46, 106), (26, 112), (-8, 90))]
        p.path(d, None, w=1.7); p.line([(0, 72), (0, 121)], dark(C, .25), 1.4); [p.ell(0, y, 2.2, None, WHITE, w=1) for y in (82, 94, 106)]
@hat("rainhood")
def _(p): hood(p, (178, 150, 226), (214, 196, 246), lambda q, k: k and (q.poly([(-4, -17), (4, -17), (0, -25)], (178, 150, 226), w=1.4), [q.ell(x, y, 1.4, 2, WHITE, None, a=.9) for x, y in ((-30, -4), (22, -8), (44, 20), (-46, 30))], [q.line([(sd * 8, 66), (sd * 10, 84)], WHITE, 2) for sd in (-1, 1)]))
HOODS.add("rainhood")

@outfit("overslept", (226, 236, 244), "messyhair", tags="late, Monday, alarm, missed the train, after party")
def _(p, part, C):
    if part == "legs": [p.rr(19 * sd - 9.8, 96, 19 * sd + 9.8, 128 - 12 * (sd > 0), 2, ((110, 104, 116), (240, 170, 180))[sd > 0], w=1.3) for sd in (-1, 1)]; [p.ell(19 + x, y, 2, None, WHITE, None) for x, y in ((-4, 102), (4, 108))]; p.rr(-33, 127, -11, 138.6, 5.6, (70, 60, 70)); p.rr(11, 126, 34, 138.8, 6, (250, 170, 190)); p.rr(10, 124, 34, 130, 3, light((250, 170, 190), .4), w=1.1)
    if part == "body": [p.line([(x, 50), (x, 112)], (180, 200, 220), 1) for x in range(-42, 43, 6)]; p.line([(-3, 62), (4, 112)], (140, 150, 170), 1.3); [p.ell(x, y, 1.6, None, WHITE, w=.9) for x, y in ((-1, 76), (3, 86), (0, 96))]; p.poly([(3, 100), (24, 96), (40, 118), (2, 118)], (110, 104, 116), w=1.3); p.ell(-20, 90, 5, 4, (140, 92, 60), None, a=.6); p.ell(-15, 96, 2, None, (140, 92, 60), None, a=.6)
    if part == "over": p.path(shape(("M", 6, 98), ("Q", 20, 106, 34, 99), ("L", 32, 114), ("Q", 20, 118, 8, 113)), C, w=1.3)
    if part == "neck": p.poly([(0, 70), (-17, 63), (-20, 73), (-5, 79)], WHITE, w=1.3); p.poly([(0, 70), (15, 67), (11, 78), (3, 76)], WHITE, w=1.3); p.c.save(); p.c.rotate(24, 0, 72); tie(p, (200, 90, 110), 71, 24, (240, 180, 190)); p.c.restore()

@outfit("knit", (236, 220, 190), "earmuffs", cuff=(206, 184, 148), tags="autumn, cosy, candles, cold days, second-hand")
def _(p, part, C):
    if part == "legs": trousers(p, (150, 96, 72), hem=(180, 124, 98)); shoes(p, (110, 74, 54), (226, 206, 176), "boot")
    if part == "body":
        for x in (-28, -14, 0, 14, 28): [p.curve([(x + 3.4 * s_, y), (x - 3.4 * s_, y + 4), (x + 3.4 * s_, y + 8)], None, (196, 174, 138), 2) for s_ in (-1, 1) for y in range(52, 102, 8)]
        [p.line([(x, 50), (x, 104)], (214, 196, 162), 1.2) for x in (-35, -21, -7, 7, 21, 35)]; p.poly([(-50, 102), (0, 106), (50, 102), (50, 114), (-50, 114)], (220, 200, 166), w=1.2); [p.line([(x, 102), (x, 113)], (190, 168, 132), 1.3) for x in range(-40, 41, 4)]
    if part == "neck": p.path(shape(("M", -31, 60), ("Q", 0, 72, 31, 60), ("Q", 36, 70, 30, 76), ("Q", 0, 87, -30, 76), ("Q", -36, 70, -31, 60)), (226, 208, 174), w=1.4); [p.line([(x, 66 + 3 * (1 - (x / 30) ** 2)), (x * .97, 75 + 5 * (1 - (x / 30) ** 2))], (190, 168, 132), 1.3) for x in range(-27, 28, 5)]
@hat("earmuffs")
def _(p): p.arc(0, 24, 47, 42, 190, 350, INK, 7); p.arc(0, 24, 47, 42, 190, 350, (150, 96, 72), 4.6); r = random.Random(2); [(p.ell(sd * 49, 26, 13, 15, (250, 236, 226), w=1.6), [p.ell(sd * 49 + 9 * math.cos(a), 26 + 11 * math.sin(a), 5, None, (255, 246, 240), None) for a in [j * math.pi / 4 for j in range(8)]], [p.arc(sd * 49 + x, 26 + y, 3, 3, 20, 160, (222, 200, 190), 1.1) for x, y in ((-4, -4), (4, 1), (-3, 6))]) for sd in (-1, 1)]
