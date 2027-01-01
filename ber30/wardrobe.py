"""Bärli's second wardrobe (1 Jan 2027, Gabriel: "moltíssimes més vestimentes, fes 50 nous vestits com a mínim"): whole outfits with trousers, shoes, hats and details.
One function per outfit: w(p, part, C). Parts, in drawing order: back (behind him) · legs · body (clipped to the torso) · over (on the torso, not clipped) · neck (under the chin) · face (glasses, moustache; turns with him).
C = the main colour (story "outfit_colour" replaces it). Food, animals and city costumes live in costumes.py. Parts kit and units: tailor.py.
NEVER: blue with yellow, red with green, red hat with white pompom (Gabriel). Everything on one sheet: python -m ber30.wardrobe sheet out.jpg [names] · faces out.jpg"""
from .tailor import *
from . import faces

OUT = {}          # name -> dict(fn, body, sleeve, long, cuff, hat, tags...)
HATS = {}         # hat name -> function(p)
HOODS = {"avohood", "foxhood", "boarhood", "raccoonhood", "pigeonhood", "unicornhood", "dinohood", "beehood", "bunnyhood", "ghostsheet", "robothead", "ninjahood", "knighthelmet", "headscarf", "firehelmet", "bikehelmet", "racehelmet", "skatelid", "hockeyhelmet", "headguard", "afro"}          # his own ears are inside
def ears(kind): return kind not in HOODS
def outfit(name, body, hat=None, sleeve=None, long=1, cuff=None, glove=None, rings=None, tags=""):
    def deco(fn): OUT[name] = dict(fn=fn, body=body, sleeve=sleeve or body, long=long, cuff=cuff, scarf=False, hat=hat, glove=glove, rings=rings, tags=tags); return fn
    return deco
def hat(name):
    def deco(fn): HATS[name] = fn; return fn
    return deco
def lap(p, *pts, col=INK, w=1.2): p.curve(list(pts), None, col, w)

# ================================================================== work
@outfit("baker", (250, 246, 238), "bakerhat", long=.55, tags="bread, Brötchen, Pfannkuchen, Sunday bakery")
def _(p, part, C):
    if part == "legs": trousers(p, (150, 150, 160)); [p.line([(19 * sd + x, 98), (19 * sd + x, 128)], WHITE, .9, .5) for sd in (-1, 1) for x in (-6, -2, 2, 6)]; shoes(p, WHITE, (210, 210, 220), "clog")
    if part == "body": apron(p, (196, 150, 104)); p.rr(-13, 92, 13, 104, 2, (182, 134, 88), w=1.1); [p.ell(x, y, r, None, WHITE, None, a=.8) for x, y, r in ((-20, 96, 2.4), (18, 100, 3), (-8, 84, 1.6), (22, 92, 1.5), (-24, 104, 1.8))]
    if part == "over": p.at; [p.path(shape(("M", x - 3, 94), ("Q", x - 4, 82 + d, x, 79 + d), ("Q", x + 4, 82 + d, x + 3, 94)), (214, 150, 74), w=1.1) or [p.line([(x - 2, 84 + d + 3 * j), (x + 2, 83 + d + 3 * j)], (246, 206, 140), 1) for j in range(3)] for x, d in ((-6, 2), (1, 0), (7, 3))]; p.rr(-11.8, 91.6, 11.8, 103.2, 2, (182, 134, 88), w=1.1)
    if part == "neck": collar(p, WHITE, 14, 7); bowtie(p, (196, 84, 60), 71, .7)
@hat("bakerhat")
def _(p): d = dome(p, WHITE, 40, -25, 2); [p.curve([(x, -4), (x * 1.06, -14), (x * .8, -21)], None, (206, 208, 220), 1.2) for x in (-26, -13, 0, 13, 26)]; band(p, (240, 240, 246), 42, -5, 4)

@outfit("barista", (94, 110, 104), "flatcap", cuff=(70, 84, 80), tags="coffee, cafés, work from a café")
def _(p, part, C):
    if part == "legs": trousers(p, (52, 54, 66), hem=(84, 88, 104)); shoes(p, (150, 90, 52), (236, 220, 190), lace=CREAMY)
    if part == "body": [p.line([(x, 55), (x, 110)], dark(C, .18), 1.1) for x in range(-40, 41, 5)]; apron(p, (92, 58, 40), tie=(60, 36, 26)); p.rr(-9, 80, 9, 94, 3, CREAMY, w=1.2); p.ell(10, 86, 3.4, 4, None, INK, 3); p.ell(10, 86, 3.4, 4, None, CREAMY, 1.4); p.ell(0, 80.6, 9, 2.2, (110, 66, 40), w=1); [p.curve([(x, 77), (x + 1.6, 74.5), (x, 72)], None, WHITE, 1.2, a=.8) for x in (-3, 2)]
    if part == "neck": collar(p, light(C, .18), 15, 7)
@hat("flatcap")
def _(p):
    d = shape(("M", -45, 4), ("C", -50, -18, -22, -27, 4, -26), ("C", 34, -25, 50, -12, 45, 5), ("Q", 0, -6, -45, 4)); p.path(d, (128, 112, 96))
    with inside(p, d): [p.line([(x, -40), (x + 20, 20)], (98, 84, 72), 1.2, .8) for x in range(-70, 60, 8)]; [p.line([(x, -40), (x - 20, 20)], (160, 142, 122), 1, .8) for x in range(-50, 80, 8)]
    p.path(d, None); p.path(shape(("M", -40, 2), ("Q", 0, -8, 40, 2), ("Q", 34, 12, 0, 8), ("Q", -34, 12, -40, 2)), (104, 90, 78)); p.ell(4, -26, 3, 1.6, (104, 90, 78), w=1)

@outfit("kebab", (252, 252, 252), "papercap", long=.55, tags="döner, Imbiss, late-night food")
def _(p, part, C):
    if part == "legs": trousers(p, (60, 62, 74)); shoes(p, (40, 40, 48), (220, 220, 226))
    if part == "body": apron(p, (196, 44, 48)); [p.line([(x, 88 - 12 * (abs(x) < 14)), (x, 112)], (236, 120, 110), 1.6, .8) for x in (-32, -26, -20, -13, -6.5, 0, 6.5, 13, 20, 26, 32)]; [p.ell(x, y, r, r * .8, (150, 84, 40), None, a=.75) for x, y, r in ((-9, 101, 2.2), (14, 93, 1.6))]
    if part == "over":          # a little doner spit on the bib
        p.line([(0, 76), (0, 103)], INK, 2.2); [p.rr(-r, y, r, y + 4.4, 2, c, w=1) for y, r, c in ((79, 10, (150, 82, 44)), (83, 9.2, (176, 100, 54)), (87, 8, (150, 82, 44)), (91, 6.6, (176, 100, 54)), (95, 5, (150, 82, 44)))]
@hat("papercap")
def _(p): p.path(shape(("M", -38, 3), ("L", -33, -20), ("Q", 0, -26, 33, -20), ("L", 38, 3), ("Q", 0, 9, -38, 3)), WHITE); d = band(p, (196, 44, 48), 39, -7, 3); p.curve([(-30, -17), (0, -14), (30, -17)], None, (206, 208, 220), 1.3)

@outfit("firefighter", (62, 56, 58), "firehelmet", cuff=(200, 255, 70), tags="fire brigade, emergency number 112, fireworks")
def _(p, part, C):
    if part == "legs": trousers(p, C); [p.rr(19 * sd - 9.2, 117, 19 * sd + 9.2, 122, 0, (200, 255, 70), w=1) or p.line([(19 * sd - 8.6, 119.5), (19 * sd + 8.6, 119.5)], (226, 232, 240), 1.6) for sd in (-1, 1)]; shoes(p, BLACK, (90, 90, 100), "boot")
    if part == "body": stripes(p, (200, 255, 70), (90, 100), 5.6); stripes(p, (230, 234, 242), (90, 100), 2); zipper(p, 0, (230, 234, 242)); pocket(p, -19, 76, 11, 8, dark(C, .1), dark(C, .25)); p.rr(13, 76, 25, 84, 1.5, RED, w=1.1); p.text(19, 80, "112", 6.4, WHITE)
    if part == "neck": rim(p, (40, 36, 40), 28, 10, 65, 5)
@hat("firehelmet")
def _(p): d = dome(p, (214, 36, 40), 47, -38, 6); p.path(shape(("M", -5, 4), ("L", -7, -37), ("Q", 0, -44, 7, -37), ("L", 5, 4)), (240, 74, 66)); p.path(shape(("M", -56, 11), ("Q", -46, -3, 0, -2), ("Q", 46, -3, 56, 11), ("Q", 0, 1, -56, 11)), (180, 26, 32)); p.path(shape(("M", -11, -4), ("L", -12, -20), ("Q", 0, -27, 12, -20), ("L", 11, -4), ("Q", 0, 2, -11, -4)), GOLD); p.path(shape(("M", 0, -6), ("C", -7, -8, -5, -14, -1, -19), ("C", 0, -15, 6, -13, 0, -6)), (226, 70, 30), None); p.ell(-26, -16, 6, 9, WHITE, None, a=.22)

@outfit("binman", (242, 110, 28), "orangecap", cuff=(226, 232, 240), glove=(70, 74, 86), tags="bins, recycling, Pfand, street cleaning")
def _(p, part, C):
    if part == "legs": trousers(p, C); [p.rr(19 * sd - 9.2, 114, 19 * sd + 9.2, 118.6, 0, (226, 232, 240), w=1) for sd in (-1, 1)]; shoes(p, (54, 48, 48), (120, 110, 100), "boot")
    if part == "body": stripes(p, (226, 232, 240), (88, 98), 4.2); zipper(p, 0, (250, 180, 110)); pocket(p, 20, 76, 11, 8, dark(C, .08), dark(C, .2)); [p.line([(sd * 20, 55), (sd * 20, 90)], (226, 232, 240), 3.6) for sd in (-1,)]
    if part == "neck": collar(p, dark(C, .15), 17, 8)
@hat("orangecap")
def _(p): snapback(p, (242, 110, 28), dark((242, 110, 28), .25), lambda q: q.rr(-27, -9, 27, -5, 1, (226, 232, 240), w=1))

@outfit("doctor", (248, 250, 252), "headmirror", tags="sick note, health insurance, vaccination")
def _(p, part, C):
    if part == "legs": trousers(p, (96, 178, 168)); shoes(p, WHITE, (200, 226, 222), "clog")
    if part == "body": vee(p, (96, 178, 168), 15, 98); lapels(p, (236, 240, 246), 13, 99, 22); p.line([(0, 98), (0, 112)], (190, 196, 210), 1.3); pocket(p, 24, 86, 12, 9); p.rr(20, 82, 21.8, 90, .6, RED, w=.7); p.rr(23, 81, 24.8, 90, .6, (40, 40, 50), w=.7); pocket(p, -24, 96, 13, 9); p.rr(-28, 82, -18, 88, 1, (255, 255, 255), w=1); p.line([(-23, 83), (-23, 87)], RED, 1.6); p.line([(-25, 85), (-21, 85)], RED, 1.6)
    if part == "neck":
        q = [(-17, 66), (-16, 78), (-6, 88), (4, 86), (11, 77), (14, 66)]; p.curve(q, None, INK, 3.6); p.curve(q, None, (70, 76, 92), 2); p.line([(-5, 87), (-5, 93)], (70, 76, 92), 2); p.ell(-5, 96, 4.4, None, SILVER, w=1.2); p.ell(-5, 96, 2.4, None, (236, 240, 246), w=.8)
@hat("headmirror")
def _(p): headband(p, (74, 78, 92)); p.ell(0, 2, 11, None, SILVER, w=1.6); p.ell(0, 2, 8, None, (226, 238, 246), w=1); p.ell(0, 2, 2.2, None, (50, 50, 64), None); p.line([(-5, 4), (-1, -4)], WHITE, 1.8)

@outfit("judge", (38, 34, 46), "judgecap", cuff=(70, 62, 84), tags="court ruling, new law, tenancy law")
def _(p, part, C):
    if part == "legs": shoes(p, (26, 24, 32), (70, 64, 80), "dress")
    if part == "body": [p.curve([(x * .8, 62), (x, 84), (x * 1.25, 112)], None, dark(C, .7) if k % 2 else light(C, .14), 1.5) for k, x in enumerate((-32, -25, -18, 18, 25, 32))]
    if part == "over":
        p.path(shape(("M", -40, 92), ("C", -43, 104, -45, 114, -46, 123), ("Q", -30, 128, -15, 124), ("Q", 0, 129, 15, 124), ("Q", 30, 128, 46, 123), ("C", 45, 114, 43, 104, 40, 92), ("Q", 0, 112, -40, 92)), C); [p.curve([(x * .9, 104 - abs(x) * .1), (x * 1.1, 123)], None, light(C, .18), 1.3) for x in (-32, -20, -7, 7, 20, 32)]
        [p.path(shape(("M", sd * 4, 66), ("L", sd * 13, 65), ("L", sd * 10, 112), ("L", sd * 3, 113)), (88, 70, 112), w=1.1) for sd in (-1, 1)]
    if part == "neck": p.path(shape(("M", -7, 68), ("L", 7, 68), ("Q", 11, 78, 8, 90), ("Q", 0, 94, -8, 90), ("Q", -11, 78, -7, 68)), WHITE); [p.curve([(-8 + .4 * j, 75 + 5 * j), (-3, 78 + 5 * j), (2, 75 + 5 * j), (8 - .4 * j, 77.5 + 5 * j)], None, (196, 200, 216), 1.1) for j in range(3)]; p.rr(-11, 65, 11, 70.6, 2, WHITE, w=1.2)
@hat("judgecap")
def _(p): d = shape(("M", -36, 2), ("L", -50, -18), ("Q", 0, -36, 50, -18), ("L", 36, 2), ("Q", 0, 9, -36, 2)); p.path(d, (38, 34, 46)); p.curve([(-49, -17.5), (0, -8), (49, -17.5)], None, (88, 70, 112), 2.4); band(p, (88, 70, 112), 37, -6, 3)

@outfit("graduate", (46, 40, 62), "mortarboard", cuff=(190, 60, 86), tags="university, language exam, B1, Studienkolleg")
def _(p, part, C):
    if part == "legs": trousers(p, (74, 78, 96)); shoes(p, (26, 24, 32), (70, 64, 80), "dress")
    if part == "body": vee(p, WHITE, 11, 84); [p.curve([(x * .8, 64), (x, 84), (x * 1.2, 112)], None, light(C, .15), 1.4) for x in (-30, -22, 22, 30)]; p.line([(0, 84), (0, 112)], INK, 1.4)
    if part == "neck": tie(p, (190, 60, 86), 70, 13); [p.path(shape(("M", sd * 9, 67), ("L", sd * 19, 65), ("L", sd * 15, 104), ("L", sd * 9, 108), ("L", sd * 5, 102)), (190, 60, 86), w=1.3) or p.line([(sd * 8, 97), (sd * 14, 95)], GOLD, 1.6) for sd in (-1, 1)]
@hat("mortarboard")
def _(p): band(p, (46, 40, 62), 38, -10, 5); p.poly([(0, -38), (62, -20), (0, -4), (-62, -20)], (60, 52, 80), w=1.7); p.poly([(-62, -20), (0, -4), (62, -20), (62, -17), (0, -.6), (-62, -17)], (34, 30, 48), w=1.3); p.ell(0, -21, 2.4, 1.5, GOLD, w=1); p.curve([(0, -21), (26, -18), (44, -14), (46, 2)], None, INK, 3); p.curve([(0, -21), (26, -18), (44, -14), (46, 2)], None, GOLD, 1.6); [p.line([(46, 2), (46 + x, 14)], GOLD, 1.7) for x in (-3, -1, 1, 3)]

@outfit("handyman", (236, 226, 206), "workcap", long=.55, tags="repairs, flat renovation, Hausmeister, heating")
def _(p, part, C):
    c = (64, 92, 104)
    if part == "legs": trousers(p, c, hem=dark(c, .3)); [p.rr(19 * sd - 6, 112, 19 * sd + 6, 120, 1.5, light(c, .15), w=1) for sd in (-1, 1)]; shoes(p, (176, 120, 66), (70, 50, 40), "boot")
    if part == "body": checks(p, (200, 90, 60), 9, 2.6, .5); dungarees(p, c, 80, SILVER); p.rr(-3, 79, -1, 90, .5, (230, 190, 70), w=.8); p.rr(2, 81, 4, 90, .5, SILVER, w=.8)
    if part == "over": p.line([(-40, 97), (40, 97)], INK, 6.4); p.line([(-40, 97), (40, 97)], LEATHER, 4.2); p.rr(-35, 96, -24, 108, 2, LEATHER, w=1.2); p.line([(-31, 97), (-31, 88)], INK, 3.4); p.line([(-31, 97), (-31, 88)], (226, 60, 50), 2); p.line([(-27, 97), (-27, 89)], SILVER, 2.2); p.line([(31, 98), (31, 112)], INK, 3.8); p.line([(31, 99), (31, 112)], (200, 150, 90), 2.4); p.rr(25, 92, 37, 97.5, 1.4, STEEL, w=1.2)
@hat("workcap")
def _(p): snapback(p, (64, 92, 104), dark((64, 92, 104), .3), lambda q: (q.ell(0, -13, 8, None, CREAMY, w=1.2), q.line([(-3.6, -9.4), (2, -15)], STEEL, 2.6), q.arc(3.4, -16.4, 2.8, 2.8, 20, 250, STEEL, 2)))

@outfit("painter", (244, 240, 250), "beret", tags="galleries, art, street art, renovation")
def _(p, part, C):
    if part == "legs": trousers(p, (92, 96, 116)); shoes(p, (232, 150, 70), WHITE); [p.ell(x, y, r, None, c, None) for x, y, r, c in ((-21, 112, 2, (236, 80, 130)), (16, 118, 2.4, (80, 200, 170)), (22, 108, 1.4, (255, 190, 60)))]
    if part == "body":
        r = random.Random(5)
        for c in ((236, 80, 130), (80, 196, 170), (255, 150, 60), (130, 90, 220), (236, 80, 130), (80, 196, 170), (255, 150, 60)): x, y = r.uniform(-32, 32), r.uniform(74, 104); k = r.uniform(2.4, 4.6); p.ell(x, y, k, k * .85, c, None); [p.ell(x + r.uniform(-7, 7), y + r.uniform(-5, 7), r.uniform(.6, 1.5), None, c, None) for _ in range(4)]
        pocket(p, 0, 93, 22, 11, (226, 220, 236)); 
    if part == "over": [p.line([(x, 97), (x + k, 84)], INK, 3) or p.line([(x, 97), (x + k, 84)], (210, 160, 100), 1.7) or p.rr(x + k - 1.7, 79, x + k + 1.7, 85.5, 1.2, c, w=.9) for x, k, c in ((-5, -2, (236, 80, 130)), (0, 0, (80, 196, 170)), (5, 2, (255, 150, 60)))]; p.rr(-10.6, 94, 10.6, 104, 1.5, (226, 220, 236), w=1)
    if part == "neck": scarf(p, (126, 74, 190), None, (6, 15), -1)
@hat("beret")
def _(p): p.path(shape(("M", -40, 2), ("C", -58, -14, -40, -34, -2, -31), ("C", 40, -30, 66, -14, 54, -1), ("C", 46, 8, 20, 3, 0, 2), ("Q", -24, 0, -40, 2)), (60, 48, 84)); p.curve([(-38, -14), (-20, -24), (4, -25)], None, (112, 92, 146), 2.4); p.curve([(-1, -31), (1, -36), (4, -38)], None, (60, 48, 84), 3.4); band(p, (42, 34, 62), 38, -2, 4, 2)

@outfit("bouncer", (32, 32, 40), None, cuff=(64, 64, 78), tags="club door, door policy, Berghain")
def _(p, part, C):
    if part == "legs": trousers(p, (26, 26, 32)); [p.rr(19 * sd + sd * 4 - 4, 109, 19 * sd + sd * 4 + 4, 118, 1, (44, 44, 54), w=1) for sd in (-1, 1)]; shoes(p, (24, 24, 30), (80, 80, 92), "boot")
    if part == "body": [p.curve([(x * .9, 62), (x, 82), (x * .9, 104)], None, (58, 58, 70), 1.4) for x in (-30, -20, 20, 30)]; zipper(p, 0, SILVER); waist(p, (50, 50, 62), 103); p.rr(13, 79, 29, 85.5, 1, WHITE, w=1); p.text(21, 82.4, "CREW", 5.2, INK)
    if part == "neck": rim(p, (54, 54, 66), 27, 10, 65, 5.4); q = [(39, 34), (43, 44), (38, 52), (41, 60), (34, 70)]; p.curve(q, None, INK, 2.4); p.curve(q, None, (230, 230, 240), 1.3)
    if part == "face": glasses(p, (16, 16, 22), (14, 14, 20), kind="square", a=.96)

@outfit("dj", (236, 74, 132), "cans", long=.55, tags="DJ, record shop, lineup")
def _(p, part, C):
    if part == "legs": trousers(p, (44, 40, 62), rip=True); shoes(p, WHITE, (236, 74, 132), lace=(236, 74, 132))
    if part == "body":
        p.ell(0, 89, 17, None, (26, 24, 34), w=1.4); [p.ell(0, 89, r, None, None, (74, 70, 92), .8) for r in (14.4, 12, 9.6)]; p.ell(0, 89, 6.4, None, (120, 255, 200), w=1); p.ell(0, 89, 1.3, None, INK, None); p.line([(-11, 81), (-7, 84)], WHITE, 1.6, .6); p.line([(11, 97), (7, 94)], WHITE, 1.6, .6)
    if part == "neck": rim(p, dark(C, .25), 26, 10, 65, 3)
@hat("cans")
def _(p):
    p.arc(0, 30, 52, 47, 190, 350, INK, 8.4); p.arc(0, 30, 52, 47, 190, 350, (44, 42, 58), 5.6); p.arc(0, 30, 53, 48, 235, 290, (110, 106, 136), 1.6)
    for sd in (-1, 1): p.rr(sd * 50 - 8, 14, sd * 50 + 8, 44, 7, (34, 32, 46)); p.rr(sd * 54 - 5, 18, sd * 54 + 5, 40, 5, (120, 255, 200), w=1.2); p.rr(sd * 44 - 3.4, 16, sd * 44 + 3.4, 42, 3, (70, 66, 88), w=1.2)

@outfit("scientist", (250, 252, 254), "goggles_up", tags="science, Lange Nacht der Wissenschaften, tests")
def _(p, part, C):
    if part == "legs": trousers(p, (70, 74, 92)); shoes(p, (126, 86, 206), WHITE)
    if part == "body": vee(p, (150, 110, 220), 14, 92); lapels(p, (236, 240, 246), 12, 93, 21); p.line([(0, 93), (0, 112)], (190, 196, 210), 1.3); buttons(p, (180, 186, 200), 4, (97, 104), 1.5); pocket(p, 24, 84, 13, 10); p.rr(-31, 92, -25, 104, 2.4, (226, 246, 240), w=1.1); p.rr(-30.4, 97, -25.6, 103.4, 2, (90, 230, 160), None); p.rr(-22, 94, -16, 106, 2.4, (246, 230, 246), w=1.1); p.rr(-21.4, 100, -16.6, 105.4, 2, (240, 90, 180), None)
    if part == "over": p.line([(20, 87), (20, 80)], (240, 90, 60), 1.9); p.line([(24, 87), (24, 79)], (40, 40, 52), 1.9); p.line([(28, 87), (28, 81)], (90, 200, 160), 1.9)
@hat("goggles_up")
def _(p):
    for k, (x, y, r) in enumerate(((-26, -12, 9), (-12, -20, 11), (4, -23, 12), (20, -18, 10), (30, -9, 8))): p.ell(x, y, r, None, (232, 236, 246), w=1.4)
    [p.ell(x, y, 10, None, (232, 236, 246), None) for x, y in ((-20, -8), (0, -12), (20, -8))]; headband(p, (60, 62, 78)); [p.ell(sd * 13.5, 4, 12.5, 9.6, (120, 255, 190), (60, 62, 78), 3.4, a=.9) or p.ell(sd * 13.5, 4, 14.2, 11.2, None, INK, 1.2) or p.line([(sd * 13.5 - 5, 7), (sd * 13.5, 0)], WHITE, 2, .8) for sd in (-1, 1)]

@outfit("pilot", (34, 36, 48), "pilotcap", cuff=(210, 214, 226), tags="BER airport, flights, luggage")
def _(p, part, C):
    if part == "legs": trousers(p, (34, 36, 48)); shoes(p, (20, 20, 26), (70, 70, 84), "dress")
    if part == "body": vee(p, WHITE, 13, 90); lapels(p, (48, 50, 66), 11, 92, 21); buttons(p, SILVER, -6, (94, 101), 1.9); buttons(p, SILVER, 6, (94, 101), 1.9); [p.path(shape(("M", 23, 82.5), ("Q", 23 + sd * 5, 78, 23 + sd * 11, 79.5), ("Q", 23 + sd * 7, 84, 23, 84.6)), SILVER, w=.9) for sd in (-1, 1)]; p.ell(23, 83, 2.4, None, (226, 60, 60), w=.9)
    if part == "neck": tie(p, (30, 30, 40), 70, 20); [p.line([(sd * 27, 69 + 2.6 * j), (sd * 36, 72 + 2.6 * j)], SILVER, 1.5) for sd in (-1, 1) for j in range(3)]
@hat("pilotcap")
def _(p):
    p.path(shape(("M", -42, -6), ("L", -55, -24), ("Q", -30, -40, 0, -40), ("Q", 30, -40, 55, -24), ("L", 42, -6)), WHITE); p.curve([(-50, -22), (0, -14), (50, -22)], None, (204, 208, 220), 1.5); band(p, (34, 36, 48), 43, -14, -1); p.path(shape(("M", -40, -1), ("Q", 0, 6, 40, -1), ("Q", 32, 14, 0, 14), ("Q", -32, 14, -40, -1)), (22, 22, 30)); p.arc(0, 1, 30, 9, 40, 140, (120, 124, 144), 1.6)
    [p.path(shape(("M", 0, -21), ("Q", sd * 8, -29, sd * 19, -27), ("Q", sd * 11, -19, 0, -17)), SILVER, w=1) for sd in (-1, 1)]; p.ell(0, -20, 4.6, None, (226, 60, 60), SILVER, 1.6)

@outfit("waiter", (252, 252, 252), None, cuff=(226, 228, 236), tags="restaurants, tipping, reservations")
def _(p, part, C):
    if part == "legs": trousers(p, (28, 28, 36)); shoes(p, (20, 20, 26), (70, 70, 84), "dress")
    if part == "body": [p.poly([(sd * 9, 62), (sd * 30, 60), (sd * 46, 80), (sd * 44, 112), (0, 112), (0, 96)], (34, 34, 44), w=1.3) for sd in (1, -1)]; buttons(p, GOLD, 0, (99, 105), 1.6); buttons(p, (40, 40, 50), 0, (78, 85, 92), 1.3); pocket(p, 22, 84, 10, 2.6, (54, 54, 68)); p.rr(18, 79.6, 26, 85, .8, WHITE, w=.9)
    if part == "over": p.path(shape(("M", -30, 97), ("Q", 0, 103, 30, 97), ("L", 31, 121), ("Q", 0, 126, -31, 121)), WHITE); [p.curve([(x, 102), (x * 1.04, 121)], None, (208, 212, 224), 1.1) for x in (-18, -5, 9, 21)]
    if part == "neck": collar(p, WHITE, 14, 6); bowtie(p, (30, 30, 38), 71, .9)
    if part == "face": moustache(p, (52, 34, 26), .95, True)

@outfit("courier", (20, 176, 166), "bikehelmet", cuff=(16, 120, 116), glove=(40, 44, 56), tags="food delivery, parcels, riders, side jobs")
def _(p, part, C):
    if part == "back": p.rr(-44, 22, 44, 92, 7, dark(C, .25)); p.rr(-44, 22, 44, 34, 6, C); p.line([(-42, 62), (42, 62)], (226, 240, 240), 4)
    if part == "legs": trousers(p, (38, 40, 52), long=.5); shoes(p, (38, 40, 52), (120, 250, 200), lace=(120, 250, 200))
    if part == "body": stripes(p, (226, 246, 244), (92,), 4); zipper(p, 0, (226, 246, 244)); [p.line([(sd * 22, 58), (sd * 30, 104)], INK, 7.4) or p.line([(sd * 22, 58), (sd * 30, 104)], (38, 40, 52), 5.2) for sd in (-1, 1)]; p.rr(-24, 80, 24, 83, 1, (38, 40, 52), w=1)
    if part == "over": p.rr(8, 84, 18, 99, 2, (26, 28, 38), w=1.3); p.rr(9.4, 86, 16.6, 96.4, .8, (120, 250, 200), None); p.line([(11, 93), (13, 90), (15, 91.5)], (26, 28, 38), 1.2)
    if part == "neck": rim(p, dark(C, .3), 27, 10, 65, 4)
@hat("bikehelmet")
def _(p): d = dome(p, (244, 246, 250), 48, -36, 5); [p.path(shape(("M", x - 4, -4), ("Q", x * .9 - 3, -18, x * .55 - 1, -29), ("Q", x * .95 + 4, -18, x + 4, -4)), (40, 44, 56), w=1) for x in (-31, -11, 11, 31)]; band(p, (20, 176, 166), 49, -2, 6); [p.line([(sd * 44, 8), (sd * 36, 58)], INK, 2.8) or p.line([(sd * 44, 8), (sd * 36, 58)], (90, 96, 112), 1.5) for sd in (-1, 1)]

# ================================================================== clubs, subculture, fashion
@outfit("punk", (36, 34, 42), "mohawk", sleeve=FUR, long=.55, tags="Kreuzberg, punk, 1 May, SO36 history")
def _(p, part, C):
    if part == "legs":
        trousers(p, (176, 34, 52), rip=False)
        for sd in (-1, 1):
            with inside(p, poly([(19 * sd - 9.4, 98), (19 * sd + 9.4, 98), (19 * sd + 9.4, 128), (19 * sd - 9.4, 128)])): [p.line([(19 * sd + x, 96), (19 * sd + x, 130)], (30, 24, 34), 2, .8) for x in (-6, 2)]; [p.line([(19 * sd - 10, y), (19 * sd + 10, y)], (30, 24, 34), 2, .8) for y in (104, 112, 120)]; [p.line([(19 * sd + x + 2.4, 96), (19 * sd + x + 2.4, 130)], (250, 220, 200), .8, .8) for x in (-6, 2)]
        shoes(p, (30, 28, 36), (240, 210, 70), "boot")
    if part == "body": opening(p, (236, 232, 226), 10); p.text(0, 89, "A", 15, (200, 30, 46)) if 0 else p.text(0, 88, "30", 14, (40, 34, 44)); [(p.poly([(sd * x - 1.9, y + 1.6), (sd * x + 1.9, y + 1.6), (sd * x, y - 2)], SILVER, w=.8)) for sd in (-1, 1) for x, y in ((18, 72), (23, 72), (28, 73), (16, 101), (21, 101), (26, 100), (31, 98))]; p.ell(-22, 85, 4.6, None, (255, 80, 170), w=1); p.ell(22, 84, 4, None, (120, 255, 120), w=1); p.line([(20.4, 82.4), (23.6, 85.6)], INK, 1.3); p.line([(23.6, 82.4), (20.4, 85.6)], INK, 1.3); p.rr(18, 90, 29, 96, .8, (200, 30, 46), w=1); p.line([(-25, 94), (-18, 94)], SILVER, 1.4); p.ell(-17.6, 94, 1.1, None, None, SILVER, 1)
    if part == "neck": p.rr(-24, 66, 24, 72.6, 3, (26, 24, 32)); [p.poly([(x - 2.2, 70), (x + 2.2, 70), (x, 77)], SILVER, w=.9) for x in range(-20, 21, 8)]
    if part == "face": p.ell(5.4, 47, 1.8, None, None, INK, 2); p.ell(5.4, 47, 1.8, None, None, SILVER, 1.1); p.line([(23, 10.5), (29, 12)], SILVER, 1.8)
@hat("mohawk")
def _(p):
    for k, (x, h) in enumerate(((-15, 25), (-9, 33), (-3, 38), (3, 38), (9, 33), (15, 25))): a = x * .055; p.path(shape(("M", x - 4.4, 1), ("Q", x * 1.5 - 5, -h * .6, x * 1.9, -h - 4), ("Q", x * 1.5 + 5, -h * .5, x + 4.4, 1)), ((255, 64, 160), (255, 96, 190))[k % 2], w=1.3)
    [p.line([(x * 1.05, -4), (x * 1.6, -h * .7)], (255, 190, 226), 1.2, .8) for x, h in ((-9, 33), (-3, 38), (3, 38), (9, 33))]; p.ell(41, 5, 2.4, None, None, SILVER, 1.6); p.ell(43, 10, 2.4, None, None, SILVER, 1.6)

@outfit("raver", (255, 92, 190), "visor", sleeve=FUR, long=.55, tags="Love Parade, rave, techno 90s, Rave the Planet")
def _(p, part, C):
    if part == "legs": trousers(p, (240, 244, 250), long=.5); [(p.rr(19 * sd - 13.5, 114, 19 * sd + 13.5, 135, 7, (120, 255, 110)), [p.line([(19 * sd - 12 + 4 * j, 116 + (j % 3) * 2), (19 * sd - 13 + 4.2 * j, 121 + (j % 3) * 2)], (220, 255, 200), 1.5) for j in range(7)], [p.line([(19 * sd - 11 + 4 * j, 125 + (j % 2) * 2), (19 * sd - 12 + 4.2 * j, 130 + (j % 2) * 2)], (60, 190, 70), 1.4) for j in range(7)]) for sd in (-1, 1)]; [p.rr(22 * sd - 14, 133, 22 * sd + 14, 139, 2, (240, 244, 250)) for sd in (-1, 1)]
    if part == "body": p.ell(0, 88, 11.5, None, (255, 236, 90), w=1.3); p.ell(-4, 86, 1.5, 2.3, INK, None); p.ell(4, 86, 1.5, 2.3, INK, None); p.arc(0, 88, 6.6, 6.4, 20, 160, INK, 1.7); waist(p, (240, 244, 250), 102)
    if part == "over": [p.line([(-38, 66), (30, 100)], c, w) for c, w in ((INK, 5.4), ((240, 244, 250), 3.4))]; p.rr(22, 95, 38, 106, 3, (240, 244, 250)); p.line([(24, 99), (36, 99)], (255, 92, 190), 1.4)
    if part == "neck": [p.ell(-22 * math.cos(a), 66 + 13 * math.sin(a), 2.5, None, c, w=.9) for k in range(13) for a, c in [(math.pi * (.05 + .9 * k / 12), ((120, 255, 110), (255, 236, 90), (190, 120, 255), (255, 140, 60))[k % 4])]]; p.line([(0, 79), (0, 84)], INK, 1); 
@hat("visor")
def _(p):
    for sd in (-1, 1): [p.path(shape(("M", sd * 30, -6), ("Q", sd * (44 + 4 * j), -26 + 6 * j, sd * (58 + 2 * j), -18 + 15 * j), ("Q", sd * (46 + 2 * j), -12 + 9 * j, sd * 34, 2)), ((120, 255, 110), (255, 92, 190), (120, 255, 110))[j], w=1.2) for j in range(3)]
    band(p, WHITE, 46, -1, 9); d = shape(("M", -40, 7), ("Q", 0, -2, 40, 7), ("Q", 40, 19, 26, 20), ("Q", 0, 12, -26, 20), ("Q", -40, 19, -40, 7)); p.path(d, (255, 150, 40), a=.82); p.curve([(-28, 12), (0, 6), (18, 8)], None, WHITE, 1.8, a=.7)

@outfit("goth", (28, 24, 36), "longhair", cuff=(120, 30, 60), tags="Dark wave, Wave parties, Halloween, KitKat")
def _(p, part, C):
    if part == "legs": [p.line([(19 * sd + x, 100), (19 * sd + x + 9, 128)], (28, 24, 36), 1, .9) for sd in (-1, 1) for x in (-9, -5, -1)]; [p.line([(19 * sd + x, 100), (19 * sd + x - 9, 128)], (28, 24, 36), 1, .9) for sd in (-1, 1) for x in (1, 5, 9)]; shoes(p, (24, 20, 30), (90, 84, 104), "boot"); [p.line([(22 * sd - 9, 124 + 4 * j), (22 * sd + 7, 124 + 4 * j)], SILVER, 1.4) for sd in (-1, 1) for j in range(2)]
    if part == "body": [p.line([(-6, 74 + 6 * j), (6, 79 + 6 * j)], (190, 40, 84), 1.3) or p.line([(6, 74 + 6 * j), (-6, 79 + 6 * j)], (190, 40, 84), 1.3) for j in range(4)]; [p.curve([(sd * 9, 62), (sd * 8, 84), (sd * 9, 106)], None, (76, 64, 94), 1.6) for sd in (-1, 1)]
    if part == "over": d = shape(("M", -36, 95), ("Q", -46, 108, -52, 117), ("L", -42, 114), ("L", -35, 121), ("L", -26, 115), ("L", -17, 122), ("L", -8, 116), ("L", 0, 123), ("L", 8, 116), ("L", 17, 122), ("L", 26, 115), ("L", 35, 121), ("L", 42, 114), ("L", 52, 117), ("Q", 46, 108, 36, 95), ("Q", 0, 108, -36, 95)); p.path(d, (40, 32, 52)); p.curve([(-37, 96), (0, 104), (37, 96)], None, (190, 40, 84), 2.4)
    if part == "neck": p.rr(-22, 66, 22, 71.6, 2, (20, 16, 26)); p.ell(0, 72, 2.6, None, None, SILVER, 1.5); p.line([(0, 75), (0, 86)], SILVER, 2.2); p.line([(-3.6, 78.6), (3.6, 78.6)], SILVER, 2.2)
    if part == "face": [p.curve([(19 * sd + sd * 7, 33), (19 * sd + sd * 9, 39), (19 * sd + sd * 7, 42)], None, INK, 1.4) for sd in (-1, 1)]; [p.line([(19 * sd + sd * 7, 23), (19 * sd + sd * 15, 18.5)], INK, 2.6) for sd in (-1, 1)]
@hat("longhair")
def _(p):
    c = (34, 26, 46)
    for sd in (-1, 1): p.path(shape(("M", 0, -12), ("C", sd * 30, -16, sd * 54, 0, sd * 55, 34), ("C", sd * 56, 56, sd * 50, 74, sd * 54, 88), ("L", sd * 44, 82), ("L", sd * 41, 89), ("C", sd * 38, 66, sd * 45, 46, sd * 38, 24), ("Q", sd * 22, 12, sd * 8, 8), ("L", 0, -4)), c); p.curve([(sd * 20, -6), (sd * 43, 10), (sd * 49, 40), (sd * 46, 72)], None, (88, 70, 120), 1.8)
    d = shape(("M", -36, 10), ("Q", -34, -12, 0, -13), ("Q", 34, -12, 36, 10), ("L", 24, 15), ("L", 14, 12), ("L", 4, 16), ("L", -6, 12), ("L", -16, 16), ("L", -26, 12)); p.path(d, c); p.curve([(-26, -2), (-4, -8), (18, -5)], None, (88, 70, 120), 2)

@outfit("disco", (150, 60, 210), "afro", cuff=(255, 170, 60), tags="disco, 70s party, roller disco, Schlager")
def _(p, part, C):
    if part == "legs": trousers(p, C, wide=4.5, stripe=(255, 170, 60)); shoes(p, (255, 170, 60), (90, 40, 120), "dress")
    if part == "body": vee(p, FUR, 12, 90); [p.ell(x, y, 1.4, None, FUR_D, None, a=.7) for x, y in ((-3, 76), (3, 78), (0, 82), (-1, 73))]; r = random.Random(3); [p.star(x, y, r.uniform(1.4, 2.8), (255, 220, 250)) for x, y in ((-28, 76), (-21, 88), (-30, 97), (-12, 99), (26, 78), (19, 90), (31, 94), (10, 102))]; waist(p, C, 103, (255, 240, 220), GOLD)
    if part == "neck": [p.poly([(sd * 7, 70), (sd * 12, 64), (sd * 35, 66), (sd * 30, 80)], light(C, .25), w=1.3) for sd in (-1, 1)]; chain(p, GOLD, 9, 72, 10, 1.3, 8); p.ell(0, 84, 3.6, None, GOLD, w=1)
    if part == "face": glasses(p, (255, 170, 60), (236, 90, 160), 12.5, "round", 2.4, .62)
@hat("afro")
def _(p):
    c = (62, 38, 34); d = skia.Path(); pts = [(61 * math.cos(a) * (1 + .03 * (k % 2)), 10 + 51 * math.sin(a) * (1 + .03 * (k % 2))) for k in range(27) for a in [math.pi * (.86 + 1.28 * k / 26)]]
    for x, y in pts: p.ell(x, y, 8.5, None, c, w=1.6)
    d.addOval(skia.Rect.MakeLTRB(-62, -42, 62, 62)); q = skia.Path(); q.addOval(skia.Rect.MakeLTRB(-41, 5, 41, 78)); p.c.save(); p.c.clipPath(q, skia.ClipOp.kDifference, True); p.c.clipRect(skia.Rect.MakeLTRB(-80, -80, 80, 44)); p.ell(0, 10, 60, 50, c, None); r = random.Random(2); [p.arc(r.uniform(-52, 52), r.uniform(-34, 30), 3.4, 3.4, r.uniform(0, 360), r.uniform(0, 360) + 200, (104, 70, 58), 1.1) for _ in range(46)]; p.c.restore(); p.arc(0, 41.5, 41, 36.5, 200, 340, INK, 1.5)
    headband(p, (255, 170, 60), (236, 90, 160))

@outfit("rocker", (34, 32, 40), "bandana", cuff=(90, 90, 104), tags="rock bar, concerts, motorbikes")
def _(p, part, C):
    if part == "legs": trousers(p, (70, 84, 116), rip=True); shoes(p, (34, 30, 36), (90, 80, 80), "boot")
    if part == "body": opening(p, (226, 224, 220), 12); d = (0, 88); p.ell(0, 86, 6.6, 6, (40, 36, 46), None); p.rr(-3.6, 89, 3.6, 94, 1, (40, 36, 46), None); p.ell(-2.6, 86, 1.7, None, WHITE, None); p.ell(2.6, 86, 1.7, None, WHITE, None); [p.line([(x, 91.5), (x, 94)], WHITE, .9) for x in (-1.6, 0, 1.6)]; lapels(p, (52, 50, 62), 12, 84, 24); p.line([(15, 82), (26, 104)], SILVER, 1.7); p.line([(-20, 88), (-30, 92)], SILVER, 1.5); waist(p, (70, 84, 116), 104, (26, 24, 30), SILVER); [p.ell(sd * x, 71.5 + .1 * x, 1, None, SILVER, None) for sd in (-1, 1) for x in (20, 24)]
    if part == "over": p.curve([(-26, 104), (-32, 114), (-37, 101)], None, SILVER, 1.7)
@hat("bandana")
def _(p):
    d = shape(("M", -45, 8), ("C", -46, -12, -22, -20, 0, -20), ("C", 22, -20, 46, -12, 45, 8), ("Q", 0, -2, -45, 8)); p.path(d, (190, 40, 50))
    with inside(p, d): [p.ell(x, y, 1.5, None, WHITE, None) or [p.ell(x + 3.4 * math.cos(q), y + 3.4 * math.sin(q), .8, None, WHITE, None) for q in (0, 1.57, 3.14, 4.71)] for x, y in ((-30, 0), (-14, -9), (3, -3), (18, -11), (32, 0), (-2, -15))]
    p.path(shape(("M", 44, 4), ("Q", 56, 2, 62, 12), ("Q", 54, 11, 46, 9)), (190, 40, 50)); p.path(shape(("M", 44, 6), ("Q", 54, 12, 54, 24), ("Q", 46, 18, 43, 9)), (160, 30, 42)); p.ell(44.5, 6.4, 3, None, (190, 40, 50), w=1.2)

@outfit("hiphop", (246, 246, 250), "snapback", long=.55, tags="hip hop, sneakers, basketball courts, Cypher")
def _(p, part, C):
    if part == "legs": trousers(p, (70, 74, 92), wide=3.4); shoes(p, WHITE, (230, 60, 60), lace=(230, 60, 60))
    if part == "body": p.text(0, 95, "30", 21, (30, 30, 40), out=(230, 60, 60), ow=3.4); p.text(0, 95, "30", 21, (30, 30, 40)); [p.line([(x, 55), (x, 110)], (214, 216, 228), 1) for x in (-33, -27, -21, 21, 27, 33)]
    if part == "over": p.path(shape(("M", -38, 96), ("Q", -42, 106, -40, 112), ("Q", 0, 122, 40, 112), ("Q", 42, 106, 38, 96), ("Q", 0, 116, -38, 96)), C); p.curve([(-39, 109), (0, 118), (39, 109)], None, (230, 60, 60), 2)
    if part == "neck": rim(p, (230, 60, 60), 26, 9, 65, 2.4); chain(p, GOLD, 19, 66, 13, 2.2, 13)
@hat("snapback")
def _(p): p.c.save(); p.c.rotate(-7); dome(p, (30, 30, 40), 44, -32, 4); p.text(-2, -14, "BLN", 15, WHITE); p.rr(-36, 0, 46, 8, 4, (230, 60, 60)); p.path(shape(("M", -10, 3), ("Q", 34, -4, 68, 5), ("Q", 66, 13, 52, 12), ("Q", 20, 7, -10, 9)), (230, 60, 60)); p.ell(0, -32, 3, 1.6, (230, 60, 60), w=1); p.c.restore()

@outfit("diva", (214, 160, 92), "bighat", cuff=(250, 240, 226), tags="KaDeWe, luxury, Ku'damm, fashion week")
def _(p, part, C):
    if part == "legs": shoes(p, (190, 30, 70), (90, 20, 44), "dress")
    def spots(seed, n, x0, x1, y0, y1):
        r = random.Random(seed)
        for k in range(n): x, y = x0 + (x1 - x0) * ((k * .618 + .1) % 1), y0 + (y1 - y0) * (k + .5) / n; p.ell(x, y, 2.9, 2.3, (172, 110, 50), None); p.arc(x, y, 3, 2.4, r.uniform(0, 360), r.uniform(0, 360) + 210, (52, 34, 26), 1.7)
    if part == "body": opening(p, (36, 30, 42), 7); spots(1, 15, -39, -10, 70, 108); spots(4, 15, 10, 39, 70, 108)
    if part == "over":
        d = shape(("M", -39, 92), ("C", -44, 102, -47, 112, -48, 121), ("Q", -28, 127, -6, 122), ("L", -5, 106), ("L", 5, 106), ("L", 6, 122), ("Q", 28, 127, 48, 121), ("C", 47, 112, 44, 102, 39, 92), ("Q", 0, 113, -39, 92)); p.path(d, C)
        with inside(p, d): spots(7, 16, -44, 44, 102, 124)
        p.path(d, None); [p.ell(x, 122 + (abs(x) > 24) * .8, 4, 3, (250, 240, 226), w=1) for x in (-44, -37, -30, -23, -16, -9, 9, 16, 23, 30, 37, 44)]
    if part == "neck": [p.ell(-33 * math.cos(a), 65 + 11 * math.sin(a), 6.4, 5.6, (250, 240, 226), w=1.2) for k in range(9) for a in [math.pi * k / 8]]; [p.ell(-17 * math.cos(a), 69 + 17 * math.sin(a), 1.9, None, WHITE, w=.8) for k in range(9) for a in [math.pi * (.14 + .72 * k / 8)]]
    if part == "face": glasses(p, (190, 30, 70), (30, 20, 34), kind="cat", a=.9)
@hat("bighat")
def _(p): p.c.save(); p.c.rotate(-6); p.ell(0, 2, 72, 12, (38, 32, 44)); p.arc(0, 1, 62, 8.4, 195, 300, (96, 86, 108), 1.6); p.path(shape(("M", -37, 0), ("C", -38, -24, -22, -31, 0, -31), ("C", 22, -31, 38, -24, 37, 0), ("Q", 0, 8, -37, 0)), (38, 32, 44)); band(p, (190, 30, 70), 37.4, -9, 0, 4); [p.path(shape(("M", 24, -5), ("Q", 24 + sd * 9, -17, 24 + sd * 15, -9), ("Q", 24 + sd * 12, 0, 24, -4)), (214, 46, 88), w=1.2) for sd in (-1, 1)]; p.ell(24, -5, 3, None, (150, 20, 54), w=1.1); p.c.restore()

@outfit("glitter", (196, 130, 236), "star_glasses_up", cuff=(250, 220, 255), tags="red carpet, Berlinale, karaoke, drag show, Eurovision")
def _(p, part, C):
    def sparkle(seed, n, box):
        r = random.Random(seed)
        for _ in range(n): x, y = r.uniform(box[0], box[2]), r.uniform(box[1], box[3]); p.ell(x, y, r.uniform(.7, 1.5), None, r.choice((WHITE, (255, 190, 240), (160, 110, 230), (200, 255, 250))), None, a=.95)
    if part == "legs": trousers(p, (150, 90, 210)); sparkle(8, 26, (-27, 101, -11, 126)); sparkle(9, 26, (11, 101, 27, 126)); shoes(p, (240, 240, 250), (255, 120, 200), "boot")
    if part == "body": sparkle(1, 190, (-42, 62, 42, 109)); vee(p, (34, 26, 46), 12, 92); lapels(p, (246, 226, 255), 10, 94, 23)
    if part == "neck": bowtie(p, (255, 120, 200), 70.5, 1.15)
    if part == "face": glasses(p, (255, 120, 200), (255, 190, 236), 12, "star", 2.2, .45)
@hat("star_glasses_up")
def _(p): p.path(shape(("M", -36, 4), ("C", -46, -20, -20, -40, 14, -36), ("C", 44, -32, 50, -14, 34, -16), ("C", 24, -18, 20, -10, 34, 2), ("Q", 0, -8, -36, 4)), (255, 150, 210)); p.curve([(-28, -8), (-14, -25), (14, -29), (34, -24)], None, (255, 214, 238), 2.4); p.curve([(-18, -4), (-4, -17), (14, -20)], None, (220, 90, 170), 1.5)

@outfit("bathrobe", (250, 236, 240), "toweltwist", cuff=(236, 206, 216), tags="day after, hangover, Sunday, spa, KitKat Sunday")
def _(p, part, C):
    if part == "legs": shoes(p, (255, 150, 180), None, "slipper"); [p.ell(22 * sd + k * 4, 125.5, 2.1, 4.2, (255, 190, 210), w=.9) for sd in (-1, 1) for k in (-1, 1)]
    if part == "body": vee(p, FUR, 11, 86); [p.path(shape(("M", sd * 10, 61), ("L", sd * 20, 62), ("Q", sd * 12, 84, -sd * 6, 100), ("L", -sd * 12, 96), ("Q", sd * 6, 80, sd * 10, 61)), (246, 214, 224), w=1.2) for sd in (-1, 1)]; pocket(p, 25, 88, 13, 10, (246, 224, 232)); r = random.Random(1); [p.arc(r.uniform(-40, 40), r.uniform(68, 108), 1.4, 1, 0, 180, (230, 196, 208), .8) for _ in range(40)]
    if part == "over": p.path(shape(("M", -40, 94), ("Q", -46, 108, -45, 119), ("Q", -20, 124, 2, 120), ("L", 6, 120), ("Q", 26, 124, 45, 119), ("Q", 46, 108, 40, 94), ("Q", 0, 110, -40, 94)), C); p.line([(3, 104), (4, 120)], (210, 176, 190), 1.4); p.curve([(-41, 95), (0, 102), (41, 95)], None, INK, 6.6); p.curve([(-41, 95), (0, 102), (41, 95)], None, (255, 150, 180), 4.6); p.path(shape(("M", 2, 101), ("Q", 12, 104, 10, 116), ("L", 5, 116), ("Q", 6, 108, -1, 103)), (255, 150, 180), w=1.2); p.path(shape(("M", -2, 101), ("Q", -9, 106, -6, 114), ("L", -11, 113), ("Q", -14, 104, -4, 100)), (255, 150, 180), w=1.2)
@hat("toweltwist")
def _(p): p.path(shape(("M", -44, 9), ("C", -50, -14, -30, -38, 2, -42), ("C", 26, -45, 40, -36, 30, -28), ("C", 46, -20, 50, -4, 44, 9), ("Q", 0, -4, -44, 9)), (250, 250, 254)); [p.curve(q, None, (200, 206, 222), 1.7) for q in ([(-38, 2), (-22, -18), (6, -30), (28, -29)], [(-26, 2), (-8, -14), (14, -22), (36, -18)], [(-6, 0), (14, -10), (40, -6)])]; p.curve([(-42, 5), (0, -6), (42, 5)], None, (255, 170, 196), 2.4)

@outfit("denim", (88, 124, 172), None, cuff=(224, 210, 190), tags="vintage shops, flea market, Mauerpark")
def _(p, part, C):
    if part == "legs": trousers(p, (48, 48, 60), hem=(84, 84, 100)); shoes(p, (232, 96, 70), WHITE, lace=WHITE)
    if part == "body": opening(p, WHITE, 13); [p.line([(-15, y), (15, y)], (232, 96, 70), 2.2) for y in (78, 85, 92, 99)]; [p.curve([(sd * 14, 60), (sd * 13, 84), (sd * 11, 112)], None, (236, 170, 100), 1, a=.9) for sd in (-1, 1)]; [pocket(p, sd * 26, 78, 12, 9, light(C, .08), dark(C, .15)) or p.ell(sd * 26, 80, 1.1, None, (230, 230, 236), w=.7) for sd in (-1, 1)]; p.ell(-27, 94, 4, None, (255, 180, 210), w=1); p.text(-27, 94, "30", 5, INK); p.star(25, 94, 4, (255, 255, 255)); [buttons(p, (226, 226, 232), 16, (74, 99, 106), 1.2)]
    if part == "neck": [p.poly([(sd * 9, 69), (sd * 13, 62), (sd * 36, 64), (sd * 30, 76)], (240, 226, 204), w=1.3) for sd in (-1, 1)]; [p.ell(sd * x, y, 1.4, None, (222, 202, 172), None) for sd in (-1, 1) for x, y in ((17, 67), (23, 69), (29, 68), (25, 73))]

@outfit("hipster", (186, 62, 56), "slouch", cuff=(120, 32, 36), tags="Neukölln, specialty coffee, craft beer, natural wine")
def _(p, part, C):
    if part == "legs": trousers(p, (58, 66, 88), hem=(120, 132, 160)); socks(p, (240, 200, 90), 121); trousers(p, (58, 66, 88), long=.78, hem=(120, 132, 160)); shoes(p, (122, 76, 46), (60, 42, 34), lace=CREAMY)
    if part == "body": checks(p, (40, 24, 34), 12, 4.6, .62); [p.line([(x + 6, 50), (x + 6, 112)], (250, 210, 190), .9, .6) for x in range(-48, 49, 12)]; p.line([(0, 60), (0, 112)], dark(C, .3), 5, .7); buttons(p, WHITE, 0, (76, 84, 92, 100), 1.4); [p.line([(sd * 16, 58), (sd * 20, 112)], INK, 4.6) or p.line([(sd * 16, 58), (sd * 20, 112)], LEATHER, 2.8) for sd in (-1, 1)]
    if part == "neck": collar(p, dark(C, .1), 16, 8)
    if part == "face":
        glasses(p, (46, 34, 40), None, 12, "square", 2.6)
@hat("slouch")
def _(p): d = shape(("M", -45, 8), ("C", -50, -22, -30, -38, 8, -44), ("C", 20, -46, 26, -40, 24, -32), ("C", 42, -26, 48, -10, 45, 8), ("Q", 0, -2, -45, 8)); p.path(d, (196, 142, 62)); p.c.save(); p.c.clipPath(d, True); [p.curve([(x, 10), (x * .9, -14), (x * .5 + 6, -42)], None, (160, 108, 40), 1.5) for x in range(-42, 43, 9)]; p.c.restore(); p.path(d, None); d = band(p, (210, 158, 78), 46, -3, 9, -4); p.c.save(); p.c.clipPath(d, True); [p.line([(x, -6), (x, 10)], (166, 116, 48), 1.4) for x in range(-44, 45, 6)]; p.c.restore(); p.rr(14, -4, 25, 5, 1, LEATHER, w=1)

@outfit("startup", (72, 74, 88), None, cuff=(72, 74, 88), tags="tech jobs, salary, coworking, Kreuzberg offices")
def _(p, part, C):
    if part == "legs": trousers(p, (150, 130, 104), hem=(176, 156, 130)); shoes(p, WHITE, (110, 220, 160), lace=(90, 90, 104))
    if part == "body": [p.poly([(sd * 8, 60), (sd * 46, 58), (sd * 46, 104), (sd * 9, 110)], (92, 132, 120), w=1.3) for sd in (-1, 1)]; [p.curve([(sd * 9, y), (sd * 26, y + 1.6), (sd * 46, y - 3)], None, (64, 96, 88), 1.4) for sd in (-1, 1) for y in (80, 88, 96)]; [p.line([(sd * 8.4, 60), (sd * 9, 110)], SILVER, 1.3) for sd in (-1, 1)]; waist(p, (150, 130, 104), 106)
    if part == "neck": p.rr(-22, 62, 22, 72, 4, (72, 74, 88)); p.line([(-20, 67), (20, 67)], (104, 106, 124), 1.3); p.line([(-15, 72), (-3, 90)], INK, 2.6); p.line([(15, 72), (3, 90)], INK, 2.6); p.line([(-15, 72), (-3, 90)], (240, 120, 70), 1.6); p.line([(15, 72), (3, 90)], (240, 120, 70), 1.6); p.rr(-7.5, 89, 7.5, 103, 1.6, WHITE, w=1.3); p.rr(-7, 89.6, 7, 93.6, 1, (240, 120, 70), None); p.ell(0, 96.6, 2, None, FUR, w=.7); p.line([(-4, 100.6), (4, 100.6)], (150, 154, 170), 1.3)
    if part == "face": glasses(p, (60, 60, 74), None, 12, "round", 1.5)

@outfit("wintercoat", (150, 92, 62), "ushanka", cuff=(246, 234, 214), glove=(236, 130, 80), tags="cold snap, snow, minus degrees, winter walks")
def _(p, part, C):
    if part == "legs": trousers(p, (74, 78, 98)); shoes(p, (110, 74, 54), (240, 228, 206), "boot"); [p.rr(21 * sd - 11.5, 115, 21 * sd + 11, 121, 3, (246, 234, 214), w=1.2) for sd in (-1, 1)]
    if part == "body": p.line([(0, 60), (0, 112)], dark(C, .35), 1.6); [p.rr(-7, y - 1.5, 7, y + 1.5, 1.5, (246, 226, 190), w=1) for y in (82, 90, 98)]; [pocket(p, sd * 24, 92, 13, 9, dark(C, .08), dark(C, .22)) for sd in (-1, 1)]
    if part == "over": p.path(shape(("M", -38, 94), ("Q", -43, 106, -42, 115), ("Q", 0, 124, 42, 115), ("Q", 43, 106, 38, 94), ("Q", 0, 112, -38, 94)), C); p.curve([(-42, 115), (0, 121.4), (42, 115)], None, INK, 7); p.curve([(-42, 115), (0, 121.4), (42, 115)], None, (246, 234, 214), 4.8)
    if part == "neck": scarf(p, (236, 130, 80), (250, 210, 170), (10, 22), -1)
@hat("ushanka")
def _(p):
    for sd in (-1, 1): p.path(shape(("M", sd * 40, -4), ("Q", sd * 60, 4, sd * 56, 36), ("Q", sd * 52, 50, sd * 42, 46), ("Q", sd * 38, 26, sd * 41, 6)), (150, 92, 62)); p.path(shape(("M", sd * 43, 4), ("Q", sd * 55, 10, sd * 52, 34), ("Q", sd * 49, 44, sd * 44, 41), ("Q", sd * 42, 24, sd * 43, 4)), (246, 234, 214), None)
    dome(p, (150, 92, 62), 43, -36, 4); [p.ell(x, -4 + abs(x) * .06, 8.6, 9, (246, 234, 214), w=1.5) for x in range(-42, 43, 12)]; [p.ell(x, -4 + abs(x) * .06, 7.6, 8, (246, 234, 214), None) for x in range(-42, 43, 6)]; r = random.Random(4); [p.arc(r.uniform(-44, 44), r.uniform(-9, 1), 2, 2, 20, 140, (214, 194, 164), 1) for _ in range(20)]

@outfit("flu", (136, 122, 196), "icebag", cuff=(108, 94, 168), tags="sick, flu season, sick note, pharmacy")
def _(p, part, C):
    if part == "legs": trousers(p, (226, 220, 244)); [p.ell(19 * sd + x, y, 1.2, None, (136, 122, 196), None) for sd in (-1, 1) for x, y in ((-5, 105), (3, 110), (-3, 116), (5, 121), (-6, 124))]; shoes(p, (255, 170, 120), None, "slipper")
    if part == "body": [p.line([(x, 55), (x, 110)], dark(C, .15), 1) for x in range(-40, 41, 6)]; buttons(p, WHITE, 0, (84, 92, 100), 1.7); pocket(p, 23, 84, 12, 10, light(C, .12)); p.poly([(18, 84), (29, 84), (30, 78), (26, 81), (23, 76), (20, 81), (17, 79)], WHITE, w=1)
    if part == "neck": scarf(p, (240, 120, 90), (255, 200, 160), (8, 20), 1); p.rr(-33, 66, 33, 78, 5, (240, 120, 90)); [p.line([(x, 67), (x + 2, 77)], (255, 200, 160), 3) for x in range(-28, 32, 11)]
@hat("icebag")
def _(p): p.path(shape(("M", -25, 2), ("C", -36, -20, -18, -24, -7, -27), ("L", 7, -27), ("C", 18, -24, 36, -20, 25, 2), ("Q", 0, 9, -25, 2)), (176, 226, 232)); p.rr(-8, -33, 8, -26, 2.4, (240, 120, 90)); [p.rr(x - 3, y - 3, x + 3, y + 3, 1, WHITE, (130, 190, 204), .9, a=.9) for x, y in ((-12, -8), (2, -13), (12, -6), (-2, -2))]; p.curve([(-20, -6), (-16, -15), (-9, -20)], None, WHITE, 2)

@outfit("sauna", (250, 250, 250), "felthat", sleeve=FUR, tags="sauna, spa, wellness, Vabali")
def _(p, part, C):
    if part == "legs": [(p.rr(22 * sd - 12, 135, 22 * sd + 12, 139, 2, (196, 140, 84)), p.rr(22 * sd - 11, 127, 22 * sd + 11, 137, 5, FUR_D), p.line([(22 * sd - 8, 136), (22 * sd, 129), (22 * sd + 8, 136)], (90, 190, 160), 3.2)) for sd in (-1, 1)]
    if part == "body": p.c.drawPaint(p.paint(FUR)); p.ell(0, 84, 26, 22, MUZ, None)
    if part == "over": d = shape(("M", -42, 84), ("Q", 0, 94, 42, 84), ("Q", 45, 104, 41, 120), ("Q", 0, 126, -41, 120), ("Q", -45, 104, -42, 84)); p.path(d, C); p.c.save(); p.c.clipPath(d, True); [p.curve([(-46, y), (0, y + 8), (46, y)], None, (90, 190, 160), 3) for y in (110, 115.4)]; r = random.Random(1); [p.arc(r.uniform(-40, 40), r.uniform(92, 120), 1.4, 1, 0, 180, (210, 214, 226), .8) for _ in range(40)]; p.c.restore(); p.path(shape(("M", 20, 88), ("Q", 30, 104, 26, 122), ("L", 18, 123), ("Q", 20, 106, 13, 90)), light(C, 0) if 0 else (238, 240, 246), w=1.2)
@hat("felthat")
def _(p): p.path(shape(("M", -40, 4), ("C", -40, -22, -18, -38, 0, -52), ("C", 18, -38, 40, -22, 40, 4), ("Q", 0, 12, -40, 4)), (222, 212, 194)); p.path(shape(("M", -54, 11), ("Q", -42, -2, 0, 2), ("Q", 42, -2, 54, 11), ("Q", 0, 16, -54, 11)), (204, 192, 172)); p.curve([(-36, -2), (0, 4), (36, -2)], None, (90, 190, 160), 2.6); p.curve([(-20, -18), (-10, -32), (-2, -40)], None, WHITE, 2, a=.6)

@outfit("gardener", (222, 130, 96), "gardenhat", long=.55, glove=(120, 168, 96), tags="allotments, Kleingarten, Prinzessinnengarten, spring, balcony")
def _(p, part, C):
    c = (110, 128, 84)
    if part == "legs": trousers(p, c); shoes(p, (92, 78, 62), (60, 50, 44), "boot")
    if part == "body": dots(p, (250, 214, 196), 9, 1.3); dungarees(p, c, 80, (230, 220, 190))
    if part == "over": [(p.poly([(x - 2.4, 84), (x + 2.4, 84), (x, 96)], (255, 140, 50), w=1), [p.line([(x, 84), (x + k, 78)], (90, 190, 80), 1.7) for k in (-2.6, 0, 2.6)]) for x in (-4, 2.6)]; p.path(shape(("M", -8, 88), ("L", 8, 88), ("L", 8, 95), ("Q", 0, 98, -8, 95)), light(c, .12), w=1.1)
    if part == "neck": bowtie(p, (250, 236, 214), 71, .01)
@hat("gardenhat")
def _(p): p.ell(0, 4, 66, 10, (226, 196, 130)); d = dome(p, (234, 206, 142), 36, -28, 4); [p.arc(0, 4, 60 - 8 * j, 8.6 - 1.2 * j, 10, 170, (190, 156, 92), .9) for j in range(3)]; band(p, (150, 96, 130), 37, -6, 3, 3); flower(p, 24, -5, 4.6, (255, 250, 250)); flower(p, 15, -1, 3.4, (255, 150, 180)); p.ell(33, -2, 4, 2, (110, 150, 84), w=.9)

# ================================================================== sport, outdoors
@outfit("swim", FUR, "swimcap", sleeve=FUR, tags="Freibad, pools, lakes, Badeschiff")
def _(p, part, C):
    if part == "legs": trousers(p, (255, 120, 90), long=.42); [flower(p, 19 * sd + x, y, 2, WHITE, (255, 220, 120), w=.5) for sd in (-1, 1) for x, y in ((-4, 103), (4, 108))]; [p.rr(22 * sd - 11.5, 128, 22 * sd + 11.5, 138, 5, FUR_D) or p.rr(22 * sd - 12.5, 136, 22 * sd + 12.5, 139.4, 1.6, (80, 210, 200)) or p.line([(22 * sd - 8, 136), (22 * sd, 129.6), (22 * sd + 8, 136)], (80, 210, 200), 3) for sd in (-1, 1)]
    if part == "body": p.ell(0, 84, 26, 22, MUZ, None); waist(p, (255, 120, 90), 104)
    if part == "over":          # flamingo ring
        d = oval(0, 97, 50, 14.5); p.path(d, grad(84, 112, (255, 176, 200), (250, 120, 160)))
        with inside(p, d): p.ell(-6, 87, 40, 6, WHITE, None, a=.35); [p.path(shape(("M", x - 7, 80), ("L", x + 7, 80), ("L", x + 9, 116), ("L", x - 5, 116)), WHITE, None, a=.85) for x in (-38, 36)]
        p.path(d, None); q = [(8, 104), (2, 94), (14, 86), (11, 77), (0, 76), (-3, 81)]; p.curve(q, None, INK, 10.6); p.curve(q, None, (255, 150, 185), 7.8); p.path(shape(("M", -7, 79), ("L", 1, 82), ("Q", -2, 91, -8, 90)), (50, 44, 56), w=1.1); p.ell(3, 75.6, 1.3, None, INK, None); p.ell(3.4, 75.2, .4, None, WHITE, None)
@hat("swimcap")
def _(p): d = shape(("M", -46, 12), ("C", -48, -20, -20, -24, 0, -24), ("C", 20, -24, 48, -20, 46, 12), ("Q", 0, 0, -46, 12)); p.path(d, (80, 210, 200)); p.c.save(); p.c.clipPath(d, True); [p.curve([(-50, y + 8), (0, y - 4), (50, y + 8)], None, WHITE, 2.8) for y in (-10, 2)]; p.c.restore(); p.path(d, None); p.ell(-22, -12, 6, 4, WHITE, None, a=.4); p.curve([(-46, 7), (0, -4), (46, 7)], None, INK, 4.4); p.curve([(-46, 7), (0, -4), (46, 7)], None, (40, 44, 60), 2.8); [p.ell(sd * 13, 0, 10, 7, (255, 140, 90), (40, 44, 60), 2.8) or p.line([(sd * 13 - 4, 2), (sd * 13, -3)], WHITE, 1.7) for sd in (-1, 1)]

@outfit("diver", (40, 44, 56), "snorkel", cuff=(255, 110, 70), glove=(60, 66, 82), tags="ice swimming, aquarium, lakes, flooded")
def _(p, part, C):
    if part == "back": [p.rr(x - 11, 46, x + 11, 100, 8, (255, 196, 70) if 0 else (226, 84, 60)) or p.rr(x - 5, 40, x + 5, 48, 2, SILVER) for x in (-31, 31)]
    if part == "legs": trousers(p, C, stripe=(255, 110, 70)); shoes(p, (255, 110, 70), None, "fin")
    if part == "body": [p.path(shape(("M", sd * 14, 58), ("Q", sd * 10, 84, sd * 16, 112), ("L", sd * 24, 112), ("Q", sd * 18, 84, sd * 22, 58)), (255, 110, 70), w=1.1) for sd in (-1, 1)]; zipper(p); p.curve([(-44, 98), (0, 103), (44, 98)], None, (90, 96, 112), 5.4); p.rr(-6, 98, 6, 107, 1, SILVER, w=1.1)
    if part == "over": q = [(30, 66), (40, 80), (30, 96), (24, 92)]; p.curve(q, None, INK, 4.4); p.curve(q, None, (90, 96, 112), 2.6); p.ell(23, 91, 5.2, None, WHITE, w=1.3); p.line([(23, 91), (25.6, 88.6)], RED, 1.4)
    if part == "neck": rim(p, (255, 110, 70), 28, 10, 65, 3.4)
@hat("snorkel")
def _(p):
    d = shape(("M", -47, 24), ("C", -50, -14, -22, -18, 0, -18), ("C", 22, -18, 50, -14, 47, 24), ("C", 42, 8, 22, 2, 0, 2), ("C", -22, 2, -42, 8, -47, 24)); p.path(d, (40, 44, 56)); p.curve([(-30, -6), (0, -12), (30, -6)], None, (92, 98, 118), 2)
    q = [(44, 44), (55, 34), (55, 0), (52, -34)]; p.curve(q, None, INK, 9); p.curve(q, None, (255, 110, 70), 6.2); p.line([(52.6, -26), (52, -34)], INK, 9); p.line([(52.6, -27), (52.1, -33)], WHITE, 6.2)
    d = skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-35, -11, 35, 11), 9, 9)); p.path(d, (150, 226, 236), a=.85); p.path(d, None, INK, w=6); p.path(d, None, (255, 110, 70), w=3.6); p.line([(-24, 6), (-14, -6)], WHITE, 3.4, .8); p.line([(-17, 7), (-10, -2)], WHITE, 1.8, .8)

@outfit("cyclist", (250, 90, 70), "racehelmet", long=.55, cuff=(40, 40, 52), glove=(40, 40, 52), tags="bike lanes, Mauerweg, ADFC, bike rules")
def _(p, part, C):
    if part == "legs": trousers(p, (36, 36, 48), long=.45); socks(p, WHITE, 120, (250, 90, 70)); shoes(p, WHITE, (250, 90, 70))
    if part == "body": p.c.save(); [p.poly([(-50, y), (50, y - 16), (50, y - 9), (-50, y + 7)], c, None) for y, c in ((92, WHITE), (101, (255, 170, 60)))]; p.c.restore(); zipper(p, 0, WHITE, 60, 90); waist(p, (36, 36, 48), 105)
    if part == "neck": rim(p, (40, 40, 52), 26, 9, 65, 3.6)
    if part == "face": d = shape(("M", -33, 21), ("Q", 0, 16, 33, 21), ("Q", 36, 37, 20, 38), ("Q", 6, 37, 0, 31), ("Q", -6, 37, -20, 38), ("Q", -36, 37, -33, 21)); p.path(d, grad(18, 38, (255, 120, 60), (200, 60, 160)), a=.8); p.path(d, None, INK, 1.8); p.line([(-25, 33), (-18, 22)], WHITE, 2.4, .7)
@hat("racehelmet")
def _(p): d = dome(p, (250, 90, 70), 46, -33, 4); [p.path(shape(("M", x * 1.0 - 5, -2), ("Q", x * .9 - 4, -18, x * .6, -27), ("Q", x * .95 + 5, -16, x + 5, -2)), (44, 40, 54), w=1) for x in (-27, 0, 27)]; band(p, WHITE, 47, -3, 4, -3); [p.line([(sd * 43, 6), (sd * 36, 58)], INK, 2.6) or p.line([(sd * 43, 6), (sd * 36, 58)], (110, 114, 130), 1.4) for sd in (-1, 1)]

@outfit("runner", (255, 130, 60), "sweatband", sleeve=FUR, tags="Berlin marathon, half marathon, new-year goals")
def _(p, part, C):
    if part == "legs": trousers(p, (50, 46, 74), long=.38, stripe=(255, 130, 60)); socks(p, WHITE, 121, (255, 130, 60)); shoes(p, (150, 255, 110), (255, 90, 150), lace=WHITE)
    if part == "body": [p.poly([(sd * 20, 55), (sd * 50, 55), (sd * 50, 90), (sd * 36, 84)], FUR, INK, w=1.3) for sd in (-1, 1)]; p.rr(-17, 79, 17, 99, 1.5, WHITE, w=1.3); p.rr(-17, 79, 17, 84, 1, (255, 90, 150), None); p.text(0, 81.6, "BERLIN", 4.6, WHITE); p.text(0, 91.6, "42,195", 10, INK, max_w=30); [p.ell(sx * 15, sy, .9, None, SILVER, w=.6) for sx in (-1, 1) for sy in (81, 97)]; waist(p, (50, 46, 74), 105)
    if part == "neck": p.line([(-16, 68), (-4, 88)], (255, 90, 150), .01)
    if part == "face": p.ell(37, 22, 1.5, 2.2, (150, 210, 255), w=.7)
@hat("sweatband")
def _(p): headband(p, WHITE, (255, 130, 60))

@outfit("skater", (128, 92, 200), "skatelid", tags="Tempelhofer Feld, skating, roller disco, parks")
def _(p, part, C):
    if part == "legs": trousers(p, (206, 190, 150), long=.55, wide=2); [p.rr(19 * sd - 9, 116, 19 * sd + 9, 123, 3, (50, 50, 62)) for sd in (-1, 1)]; shoes(p, (250, 250, 250), (255, 110, 150), "roller", (255, 190, 60))
    if part == "body": p.text(0, 88, "FELD", 14, (255, 220, 240), max_w=34); p.curve([(-18, 98), (-6, 95), (6, 99), (18, 96)], None, (255, 220, 240), 1.8)
    if part == "neck": rim(p, dark(C, .25), 26, 10, 66, 5); [p.line([(sd * 6, 75), (sd * 6.6, 87)], WHITE, 1.6) for sd in (-1, 1)]
@hat("skatelid")
def _(p): d = dome(p, (255, 110, 150), 48, -34, 7); [p.ell(x, y, 2.6, 3.6, (90, 30, 60), None) for x, y in ((-16, -18), (0, -21), (16, -18))]; p.ell(-29, -12, 4, 8, WHITE, None, a=.35); p.rr(12, -11, 27, 0, 1.5, WHITE, w=1); p.text(19.5, -5.6, "30", 9, INK); [p.line([(sd * 45, 8), (sd * 36, 58)], INK, 2.8) or p.line([(sd * 45, 8), (sd * 36, 58)], (70, 70, 84), 1.5) for sd in (-1, 1)]

@outfit("boxer", FUR, "headguard", sleeve=FUR, glove=(214, 36, 46), tags="fight, versus, gym, price battles")
def _(p, part, C):
    if part == "legs": trousers(p, (250, 250, 252), long=.55, wide=2, stripe=(214, 36, 46)); shoes(p, (250, 250, 252), (214, 36, 46), "boot", )
    if part == "body": p.ell(0, 84, 26, 22, MUZ, None); waist(p, (250, 250, 252), 97); p.curve([(-50, 100), (0, 97.6), (50, 100)], None, INK, 7); p.curve([(-50, 100), (0, 97.6), (50, 100)], None, (214, 36, 46), 5); p.text(0, 98, "BÄRLI", 5.2, WHITE)
    if part == "neck": p.path(shape(("M", -24, 65), ("L", -14, 67), ("L", -12, 90), ("L", -24, 90)), (250, 250, 252)); p.line([(-23, 85), (-13, 85)], (214, 36, 46), 2); p.path(shape(("M", 24, 65), ("L", 14, 67), ("L", 12, 86), ("L", 24, 86)), (250, 250, 252)); p.line([(13, 81), (23, 81)], (214, 36, 46), 2)
@hat("headguard")
def _(p):
    d = skia.Path(); d.addOval(skia.Rect.MakeLTRB(-52, -14, 52, 72)); d.addOval(skia.Rect.MakeLTRB(-36, 12, 36, 72)); d.setFillType(skia.PathFillType.kEvenOdd); p.c.save(); p.c.clipRect(skia.Rect.MakeLTRB(-60, -20, 60, 56)); p.path(d, (214, 36, 46), w=1.8); p.c.restore(); p.rr(-30, -7, 30, 9, 6, (236, 64, 66), w=1.3); p.text(0, 1, "30", 11, WHITE); [p.rr(sd * 46 - 6, 18, sd * 46 + 6, 48, 5, (236, 64, 66), w=1.3) for sd in (-1, 1)]; p.curve([(-36, -4), (-20, -10), (0, -11.6)], None, WHITE, 2, a=.4)

@outfit("yoga", (110, 190, 170), "yogaband", sleeve=FUR, tags="gym, yoga, new year, wellness, Urban Sports")
def _(p, part, C):
    if part == "back": p.c.save(); p.c.translate(0, 62); p.c.rotate(-24); p.rr(-58, -9, 58, 9, 9, (170, 110, 210)); [p.ell(sd * 52, 0, 5, 8, (200, 150, 236), w=1.2) for sd in (-1, 1)]; p.c.restore()
    if part == "legs": trousers(p, (76, 64, 110), hem=(110, 190, 170)); [p.rr(22 * sd - 11.5, 128, 22 * sd + 11.5, 138.8, 5.5, FUR_D) or [p.ell(22 * sd + q, 135, 1.8, 2, (70, 42, 26), None) for q in (-5, 0, 5)] for sd in (-1, 1)]
    if part == "body": [p.poly([(sd * 20, 55), (sd * 50, 55), (sd * 50, 90), (sd * 36, 84)], FUR, INK, w=1.3) for sd in (-1, 1)]; [p.path(shape(("M", 0, 97), ("Q", x - 5 * (x > 0) + 2, 90, x, 80 + abs(x) * .55), ("Q", x + 5 * (x < 0) + 2 * (x > 0), 92, 0, 97)), (236, 255, 246), w=1) for x in (-13, 13, -7, 7)]; p.path(shape(("M", 0, 97), ("Q", -6, 88, 0, 77), ("Q", 6, 88, 0, 97)), (236, 255, 246), w=1); waist(p, (76, 64, 110), 103)
    if part == "neck": p.line([(-36, 72), (34, 100)], INK, .01)
@hat("yogaband")
def _(p): headband(p, (170, 110, 210), (226, 190, 255))

@outfit("skier", (236, 84, 150), "skigoggles", cuff=(250, 250, 252), glove=(50, 50, 66), tags="snow, sledding, Teufelsberg, ski trips")
def _(p, part, C):
    if part == "legs": trousers(p, (60, 54, 82)); [(p.rr(22 * sd - 11, 118, 22 * sd + 10, 135, 4, (250, 250, 252)), [p.line([(22 * sd - 6, 122 + 4.4 * j), (22 * sd + 8, 123 + 4.4 * j)], (236, 84, 150), 2) for j in range(3)], p.path(shape(("M", 22 * sd - sd * 15, 135.4), ("L", 22 * sd + sd * 22, 135.4), ("Q", 22 * sd + sd * 30, 135, 22 * sd + sd * 31, 129), ("Q", 22 * sd + sd * 33, 139, 22 * sd + sd * 22, 139.4), ("L", 22 * sd - sd * 15, 139.4)), (120, 230, 220), w=1.3)) for sd in (-1, 1)]
    if part == "body": p.poly([(-50, 50), (50, 50), (50, 82), (0, 90), (-50, 82)], (250, 250, 252), w=1.2); p.poly([(-50, 82), (0, 90), (50, 82), (50, 88), (0, 96), (-50, 88)], (120, 230, 220), w=1.1); zipper(p, 0, (60, 54, 82)); p.rr(17, 74, 28, 81, 1, (255, 236, 120) if 0 else (255, 190, 220), w=1)
    if part == "neck": rim(p, (236, 84, 150), 29, 11, 65, 6)
@hat("skigoggles")
def _(p):
    d = dome(p, (120, 230, 220), 46, -34, 6); p.c.save(); p.c.clipPath(d, True); pts = [(-48 + 8 * k, -10 + (4 if k % 2 else -4)) for k in range(13)]; p.line(pts, (250, 250, 252), 3.6); p.line([(x, y - 9) for x, y in pts], (236, 84, 150), 3); p.c.restore(); p.path(d, None); [p.ell(3.4 * math.cos(a) * 1.6, -38 + 5.6 * math.sin(a), 4.4, None, c, w=1) for k in range(7) for a, c in [(k * .9, ((236, 84, 150), (255, 170, 210))[k % 2])]]
    p.curve([(-46, 4), (0, -2), (46, 4)], None, INK, 9); p.curve([(-46, 4), (0, -2), (46, 4)], None, (60, 54, 82), 6.6); d = shape(("M", -33, -7), ("Q", 0, -13, 33, -7), ("Q", 37, 9, 22, 12), ("Q", 8, 12, 0, 7), ("Q", -8, 12, -22, 12), ("Q", -37, 9, -33, -7)); p.path(d, grad(-12, 12, (255, 150, 90), (170, 70, 200))); p.path(d, None, INK, 5); p.path(d, None, (250, 250, 252), 2.8); p.line([(-22, 6), (-13, -6)], WHITE, 3, .7)

@outfit("hockey", (40, 46, 60), "hockeyhelmet", rings=(230, 234, 242), glove=(200, 40, 50), tags="ice hockey, ice rinks, Eisbären games")
def _(p, part, C):
    if part == "legs": trousers(p, (40, 46, 60), long=.5, wide=3); socks(p, (230, 234, 242), 114, (200, 40, 50)); shoes(p, (30, 30, 40), None, "skate")
    if part == "body": stripes(p, (230, 234, 242), (100,), 6); stripes(p, (200, 40, 50), (100,), 2.6); p.text(0, 88, "30", 17, WHITE, out=(200, 40, 50), ow=3.4); p.text(0, 88, "30", 17, WHITE)
    if part == "over": [p.ell(sd * 34, 72, 11, 8, C) or p.ell(sd * 35, 70, 6, 3, light(C, .25), None, a=.7) for sd in (-1, 1)]
    if part == "neck": collar(p, WHITE, 13, 5)
@hat("hockeyhelmet")
def _(p): d = dome(p, (230, 234, 242), 50, -33, 9); [p.line([(x, -24 + abs(x) * .2), (x, -10)], (40, 46, 60), 3) for x in (-24, -12, 12, 24)]; p.rr(-6, -34, 6, 2, 3, (200, 40, 50), w=1.1); [p.rr(sd * 48 - 6, 2, sd * 48 + 6, 30, 5, (230, 234, 242)) or p.ell(sd * 48, 18, 2.4, None, (40, 46, 60), None) for sd in (-1, 1)]; d = shape(("M", -46, 9), ("Q", 0, 3, 46, 9), ("L", 43, 24), ("Q", 0, 17, -43, 24)); p.path(d, (190, 226, 236), a=.35); p.path(d, None, INK, 1.2); p.line([(-30, 19), (-22, 10)], WHITE, 2.4, .8)

@outfit("basketball", (240, 120, 40), "sweatband2", sleeve=FUR, tags="basketball, street courts, Alba games")
def _(p, part, C):
    if part == "legs": trousers(p, C, long=.55, wide=2.6, stripe=(40, 34, 50)); socks(p, WHITE, 120); shoes(p, (40, 34, 50), WHITE, "boot", ); 
    if part == "body": [p.poly([(sd * 19, 55), (sd * 50, 55), (sd * 50, 92), (sd * 36, 84)], FUR, INK, w=1.3) or p.curve([(sd * 20, 58), (sd * 35, 84), (sd * 42, 92)], None, (40, 34, 50), 2.6) for sd in (-1, 1)]; p.text(0, 82, "BERLIN", 7.4, WHITE, max_w=26); p.text(0, 96, "30", 16, WHITE, out=(40, 34, 50), ow=3.2); p.text(0, 96, "30", 16, WHITE)
    if part == "neck": rim(p, (40, 34, 50), 20, 6, 66, 2)
@hat("sweatband2")
def _(p): headband(p, (40, 34, 50), (240, 120, 40))

@outfit("tennis", (252, 252, 252), "tennisvisor", long=.55, cuff=(110, 190, 120), tags="tennis, summer sport, clubs, padel")
def _(p, part, C):
    if part == "legs": trousers(p, (252, 252, 252), long=.4); socks(p, WHITE, 121, (110, 190, 120)); shoes(p, WHITE, (110, 190, 120), lace=(110, 190, 120))
    if part == "body": [p.line([(x, 88), (x, 112)], (214, 218, 230), 1.1) for x in range(-36, 37, 7)]; p.poly([(-50, 78), (50, 78), (50, 84), (-50, 84)], (110, 190, 120), None); p.poly([(-50, 86), (50, 86), (50, 88), (-50, 88)], (60, 90, 80), None); p.line([(0, 68), (0, 78)], (190, 196, 210), 1.3); p.ell(24, 74, 2.8, None, (214, 250, 70), w=1); p.arc(21.6, 74, 2.4, 2.6, -50, 50, WHITE, .8)
    if part == "neck": collar(p, (110, 190, 120), 16, 7)
@hat("tennisvisor")
def _(p): band(p, WHITE, 46, 0, 9, -4); p.curve([(-46, 5), (0, 0), (46, 5)], None, (110, 190, 120), 2); p.path(shape(("M", -38, 5), ("Q", 0, -4, 38, 5), ("Q", 44, 15, 30, 16), ("Q", 0, 7, -30, 16), ("Q", -44, 15, -38, 5)), WHITE); p.curve([(-28, 13), (0, 5), (28, 13)], None, (110, 190, 120), 2)

@outfit("hiker", (206, 86, 60), "bushhat", cuff=(150, 54, 40), tags="Grunewald, day trips, Spreewald, Saxon Switzerland")
def _(p, part, C):
    if part == "back": p.rr(-40, 18, 40, 100, 12, (120, 110, 70)); p.rr(-46, 10, 46, 24, 7, (176, 120, 160)); [p.rr(x - 3, 8, x + 3, 26, 1, LEATHER, w=1.1) for x in (-28, 28)]
    if part == "legs": trousers(p, (150, 136, 104), long=.55); socks(p, (226, 214, 190), 117, (206, 86, 60)); shoes(p, (124, 82, 50), (60, 46, 40), "boot"); [p.line([(22 * sd - 4, 124 + 3.4 * j), (22 * sd + 5, 125 + 3.4 * j)], (250, 200, 90), 1.3) for sd in (-1, 1) for j in range(2)]
    if part == "body": checks(p, (120, 34, 30), 11, 3, .5); p.line([(0, 60), (0, 112)], dark(C, .3), 1.4); waist(p, (150, 136, 104), 104, LEATHER); [p.line([(sd * 24, 56), (sd * 30, 104)], INK, 8.4) or p.line([(sd * 24, 56), (sd * 30, 104)], (100, 92, 58), 6) for sd in (-1, 1)]; p.rr(-27, 83, 27, 86, 1, (100, 92, 58), w=1.1); p.rr(-4, 82, 4, 87, 1, SILVER, w=1)
    if part == "over": p.line([(0, 72), (6, 92)], INK, .01); p.ell(-12, 95, 6, None, GOLD if 0 else (230, 224, 206), w=1.4); p.poly([(-12, 90.6), (-10.4, 95), (-12, 99.4), (-13.6, 95)], RED, None); p.line([(-12, 89), (-14, 82)], (60, 50, 40), 1.4)
    if part == "neck": collar(p, dark(C, .08), 16, 7)
@hat("bushhat")
def _(p): p.ell(0, 4, 62, 9, (164, 148, 104)); dome(p, (180, 164, 118), 37, -26, 4); band(p, (110, 92, 60), 38, -6, 2, 3); p.ell(-22, -3, 3, None, (206, 86, 60), w=1); [p.line([(sd * 36, 9), (sd * 8, 69)], (110, 92, 60), 1.5) for sd in ()]; p.path(shape(("M", 26, -4), ("Q", 34, -22, 44, -28), ("Q", 42, -12, 31, -2)), (214, 90, 60), w=1.2)

@outfit("sailor", (250, 250, 252), "sailorhat", rings=(36, 50, 92), tags="boat tours, Spree, Wannsee, house boats")
def _(p, part, C):
    if part == "legs": trousers(p, (36, 50, 92), wide=3); shoes(p, (30, 32, 44), (90, 94, 110), "dress")
    if part == "body": stripes(p, (36, 50, 92), (74, 81, 88, 95, 102), 3.2); 
    if part == "neck": [p.poly([(0, 84), (sd * 12, 63), (sd * 37, 62), (sd * 36, 76), (sd * 22, 80)], (36, 50, 92), w=1.3) or p.line([(sd * 4, 82), (sd * 23, 77), (sd * 34, 73.6)], WHITE, 1.3) for sd in (-1, 1)]; p.path(shape(("M", -4, 82), ("L", 4, 82), ("L", 8, 98), ("L", 1, 94), ("L", -7, 99)), (226, 50, 60), w=1.2); p.ell(0, 83, 3.4, 2.8, (226, 50, 60), w=1.2)
@hat("sailorhat")
def _(p): p.path(shape(("M", -34, 2), ("C", -38, -20, -18, -27, 0, -27), ("C", 18, -27, 38, -20, 34, 2)), WHITE); d = shape(("M", -46, -4), ("Q", 0, 6, 46, -4), ("L", 42, 9), ("Q", 0, 17, -42, 9)); p.path(d, (244, 246, 250)); p.curve([(-43, 2), (0, 11), (43, 2)], None, (36, 50, 92), 2); p.line([(0, -3), (0, -15)], (226, 50, 60), 1.01); p.ell(0, -17, 2, None, None, (36, 50, 92), 1.5); p.line([(0, -15), (0, -5)], (36, 50, 92), 2); p.arc(0, -9, 5, 4.6, 10, 170, (36, 50, 92), 2)

# ------------------------------------------------------------------ plumbing
from . import costumes as _costumes  # noqa: E402  (adds the food, animal, city and story costumes to OUT and HATS)
from . import closet as _closet, suits as _suits  # noqa: E402  (32 more sets of clothes, 36 more costumes)

def layer(im, name, part, cx, T, tw, th, col=None, dx=0.0, dy=0.0):
    """Draws one part of an outfit on the sprite."""
    o = OUT[name]; C = col or o["body"]
    def fn(p):
        if part == "body": p.c.clipPath(BODY, True)
        if dx or dy: p.c.translate(dx, dy)
        o["fn"](p, part, C)
    return faces.over(im, cx, T, tw, th, fn)
def has(name): return name in OUT
def put_hat(im, kind, size): return faces.over(im, im.width / 2, im.height / 2 - .777 * size, size, size, HATS[kind])

def suggest(text, n=3):
    """Outfits whose topics (tags) are named in the text, best first."""
    import re
    t = " " + re.sub(r"[^\w]+", " ", text.lower()) + " "; out = []
    for k, o in OUT.items():
        tags = o.get("tags") or ""; tags = tags.split(",") if isinstance(tags, str) else tags
        sc = sum(1 + tags_.count(" ") for tags_ in (re.sub(r"[^\w]+", " ", x.lower()).strip() for x in tags) if tags_ and re.search(r" %s(s|es)? " % re.escape(re.sub(r"s$", "", tags_)), t))
        if sc: out.append((-sc, k))
    return [k for _, k in sorted(out)[:n]]
def sheet(names, out, cols=6, size=185, title=None, faces_=False, emos=("happy", "normal", "smug", "star", "wink", "cheeky")):
    """A contact sheet to look at many at once."""
    from PIL import Image
    from . import mascot, fx
    from .common import text_layer, font, paste, MONT, ANTON, YEL
    cw, ch = int(size * 1.72), int(size * 2.2); head = 110 if title else 0; S = Image.new("RGBA", (cols * cw, head + -(-len(names) // cols) * ch), (24, 30, 58, 255))
    if title: paste(S, text_layer(title, font(ANTON, 66), YEL), S.width / 2, 62)
    for k, n in enumerate(names):
        x, y = k % cols * cw + cw // 2, head + k // cols * ch + int(ch * .56)
        if faces_: po = faces.POSTURE.get(n, {}); im = mascot.draw_bear(size, eyes=n, arms=po.get("arms") or (215, -35), reach=po.get("reach"), t=1.1, tilt=po.get("tilt", 0), lean=po.get("lean", 0))
        else: im = mascot.draw_bear(size, eyes=emos[k % len(emos)], wear=n, t=.8, smile=1, ears=ears(OUT[n]["hat"]) if n in OUT else True, hat=OUT[n]["hat"] if n in OUT else None)
        S.alpha_composite(im, (x - im.width // 2, y - im.height // 2)) if im.width <= S.width else None
        if faces_: faces.draw_effects(S, n, x, y - int(.92 * size), 1, 1.1, size)
        paste(S, text_layer(n, font(MONT, int(size * .105), "Bold"), WHITE), x, y + size * .80)
    S.convert("RGB").save(out, quality=88); return S

if __name__ == "__main__":
    import sys
    from ber30 import wardrobe as w          # the imported module, not __main__: one registry
    kind, out, *names = sys.argv[1:]
    w.sheet(names or list(w.OUT if kind == "sheet" else faces.FACES), out, faces_=kind == "faces")
