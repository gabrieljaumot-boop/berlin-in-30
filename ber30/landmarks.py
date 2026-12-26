"""Little illustrated Berlin landmarks for the big map (bigmap.py), each drawn from real photos. 200 x 260 canvas, feet at the bottom centre."""
import functools, math
from PIL import Image, ImageDraw, ImageFilter

INK = (38, 30, 52); K = 4; CW, CH = 200, 260
STONE, STONE_D, STONE_L = (226, 200, 156), (184, 152, 108), (246, 228, 192)          # Berlin sandstone
BRICK, BRICK_D, BRICK_L = (200, 90, 58), (156, 62, 44), (226, 128, 90)
COPPER, COPPER_D, COPPER_L = (96, 160, 138), (62, 118, 104), (142, 196, 172)         # green copper roofs
GOLD, GOLD_D = (240, 190, 70), (196, 142, 44)
GLASS, GLASS_D, GLASS_L = (120, 172, 208), (78, 124, 168), (200, 228, 244)
CONC, CONC_D = (214, 210, 200), (168, 164, 158)

class Pen:
    def __init__(s): s.im = Image.new("RGBA", (CW * K, CH * K), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def p(s, pts, c):
        q = [(x * K, y * K) for x, y in pts]
        if len(c) == 3: s.d.polygon(q, fill=c); return
        lay = Image.new("RGBA", s.im.size, c[:3] + (0,)); ImageDraw.Draw(lay).polygon(q, fill=c); s.im.alpha_composite(lay)      # see-through shade
    def r(s, x0, y0, x1, y1, c, rad=0): s.d.rounded_rectangle((x0 * K, y0 * K, x1 * K, y1 * K), radius=rad * K, fill=c)
    def e(s, x0, y0, x1, y1, c): s.d.ellipse((x0 * K, y0 * K, x1 * K, y1 * K), fill=c)
    def l(s, pts, c, w=2): s.d.line([(x * K, y * K) for x, y in pts], fill=c, width=int(w * K), joint="curve")
    def pie(s, x0, y0, x1, y1, a, b, c): s.d.pieslice((x0 * K, y0 * K, x1 * K, y1 * K), a, b, fill=c)

def _arch(p, x, y0, w, y1, c=INK): p.pie(x - w / 2, y0, x + w / 2, y0 + w, 180, 360, c); p.r(x - w / 2, y0 + w / 2 - 1, x + w / 2, y1, c)
def _tower(p, x, w, top, base, c=STONE, cd=STONE_D): p.r(x - w / 2, top, x + w / 2, base, c); p.r(x + w * .18, top, x + w / 2, base, cd)

def fernsehturm(p):
    for x, w in ((58, 40), (142, 40)): p.p([(x - w, 254), (x, 226), (x + w, 254)], CONC_D)                       # folded roofs at the foot
    p.p([(90, 254), (95, 92), (105, 92), (110, 254)], CONC); p.p([(101, 254), (101, 92), (105, 92), (110, 254)], CONC_D)
    p.r(92, 48, 108, 60, CONC, 2); p.r(94, 40, 106, 50, CONC_D); p.e(76, 56, 124, 104, (176, 186, 200)); p.pie(76, 56, 124, 104, 300, 80, (128, 140, 160)); p.e(83, 62, 99, 78, (232, 240, 248))
    p.r(76, 76, 124, 84, (70, 82, 104)); [p.r(x, 77.6, x + 4, 82.4, GOLD) for x in range(79, 121, 7)]; p.r(90, 100, 110, 108, CONC, 2)
    for i in range(7): p.r(98 + i * .12, 40 - (i + 1) * 5.4, 102 - i * .12, 40 - i * 5.4, (222, 56, 52) if i % 2 == 0 else (250, 250, 250))

def tor(p):
    for x0, x1 in ((4, 40), (160, 196)): p.r(x0, 176, x1, 254, STONE_D); p.r(x0 - 2, 168, x1 + 2, 180, STONE); [p.r(x, 184, x + 4, 250, STONE_L) for x in range(x0 + 3, x1 - 2, 10)]
    p.r(34, 132, 166, 254, INK); p.r(34, 128, 166, 146, STONE); p.r(28, 118, 172, 130, STONE_L); p.r(34, 100, 166, 119, STONE); p.r(34, 100, 166, 104, STONE_L); p.r(76, 104, 124, 117, STONE_D)
    p.r(40, 146, 160, 254, (120, 190, 226)); p.r(40, 236, 160, 254, (150, 196, 130))
    for i in range(6): x = 34 + i * 23.8; p.r(x, 144, x + 13, 254, STONE); p.r(x + 8, 144, x + 13, 254, STONE_D); p.r(x - 2, 143, x + 15, 149, STONE_L); p.r(x - 2, 247, x + 15, 254, STONE_L)
    for x in range(42, 162, 12): p.r(x, 133, x + 6, 142, STONE_D)
    p.r(78, 92, 122, 101, STONE_D)                                                                                # the Quadriga
    for i, x in enumerate((80, 92, 104, 116)): p.e(x - 6, 74, x + 6, 86, COPPER if i % 2 else COPPER_D); p.l([(x + (3 if x > 100 else -3), 78), (x + (6 if x > 100 else -6), 66)], COPPER, 4.4); p.l([(x - 3, 84), (x - 3, 93)], COPPER_D, 2.4); p.l([(x + 3, 84), (x + 3, 93)], COPPER_D, 2.4)
    p.l([(100, 82), (100, 56)], COPPER, 6); p.e(96, 47, 104, 56, COPPER_L); p.p([(98, 62), (82, 50), (90, 70)], COPPER_L); p.p([(102, 62), (118, 50), (110, 70)], COPPER_L); p.l([(106, 76), (106, 40)], COPPER_D, 2); p.e(101, 34, 111, 44, COPPER_D); p.e(103.6, 36.6, 108.4, 41.4, COPPER_L)

def reichstag(p):
    p.r(58, 128, 142, 160, STONE_D); p.r(56, 126, 144, 132, STONE_L); p.pie(66, 88, 134, 172, 180, 360, GLASS_L); p.pie(66, 88, 134, 172, 300, 360, GLASS)
    for i in range(1, 6): a = i / 6; p.l([(66 + 68 * a, 131), (100 + (a - .5) * 22, 90)], GLASS_D, 1.3)
    for y, w in ((100, 23), (111, 30), (122, 33)): p.l([(100 - w, y), (100 + w, y)], GLASS_D, 1.3)
    p.r(16, 156, 184, 254, STONE); p.r(16, 156, 184, 162, STONE_L); p.r(16, 240, 184, 254, STONE_D)
    for x0 in (10, 154): p.r(x0, 132, x0 + 36, 254, STONE); p.r(x0 + 25, 132, x0 + 36, 254, STONE_D); p.r(x0 - 3, 130, x0 + 39, 138, STONE_L); _arch(p, x0 + 15, 168, 13, 206, GLASS_D); _arch(p, x0 + 15, 144, 9, 160, INK); p.r(x0 + 9, 216, x0 + 21, 236, INK)
    for x in (28, 172):
        p.l([(x, 131), (x, 96)], INK, 2)
        for k, c in enumerate((INK, (214, 44, 44), GOLD)): p.p([(x, 97 + k * 5), (x + 22, 99 + k * 5), (x + 22, 104 + k * 5), (x, 102 + k * 5)], c)
    for x in (54, 142): _arch(p, x, 176, 10, 208, GLASS_D); p.r(x - 5, 216, x + 5, 234, INK)
    p.r(64, 168, 136, 254, INK); p.p([(60, 168), (140, 168), (100, 142)], STONE_L); p.p([(72, 165), (128, 165), (100, 148)], STONE_D); p.r(60, 166, 140, 175, STONE)
    for i in range(6): x = 63 + i * 13.4; p.r(x, 174, x + 7, 244, STONE_L); p.r(x + 4.6, 174, x + 7, 244, STONE_D)
    p.p([(56, 254), (62, 242), (138, 242), (144, 254)], STONE_L)

def dom(p):
    G, GD = (206, 190, 158), (164, 146, 116)
    p.r(20, 170, 180, 254, G); p.r(20, 170, 180, 176, STONE_L); p.r(60, 122, 140, 174, G); p.r(116, 122, 140, 174, GD); [_arch(p, x, 130, 9, 164) for x in (74, 91, 108, 126)]
    p.pie(52, 60, 148, 190, 180, 360, COPPER); p.pie(52, 60, 148, 190, 296, 360, COPPER_D); [p.l([(100 + a * 46, 124), (100 + a * 16, 63)], COPPER_L, 2) for a in (-.8, -.4, 0, .4, .8)]; p.r(48, 120, 152, 127, STONE_L)
    p.r(93, 40, 107, 64, G); p.pie(91, 30, 109, 52, 180, 360, COPPER); p.r(98.4, 8, 101.6, 32, GOLD); p.r(92, 14, 108, 17.4, GOLD)
    for x in (34, 166):
        p.r(x - 17, 128, x + 17, 254, G); p.r(x + 7, 128, x + 17, 254, GD); p.r(x - 20, 126, x + 20, 132, STONE_L); p.pie(x - 17, 100, x + 17, 152, 180, 360, COPPER); p.pie(x - 17, 100, x + 17, 152, 300, 360, COPPER_D); p.l([(x, 102), (x, 88)], GOLD, 2.6); p.e(x - 3, 84, x + 3, 90, GOLD)
        _arch(p, x - 2, 140, 12, 164); _arch(p, x - 2, 186, 12, 214); p.r(x - 7, 224, x + 4, 240, INK)
    _arch(p, 100, 176, 56, 254, STONE_L); _arch(p, 100, 182, 44, 254, GD); p.pie(82, 186, 118, 222, 180, 360, GOLD); p.r(86, 208, 114, 254, INK)

def oberbaum(p):
    p.r(0, 236, 200, 254, (96, 176, 214))
    p.r(0, 190, 200, 206, BRICK); p.r(0, 206, 200, 214, BRICK_D)
    for x in range(-4, 204, 13):
        if not 44 < x < 156: p.r(x, 178, x + 13, 192, BRICK); _arch(p, x + 6.5, 181, 8, 192)
    p.r(0, 172, 200, 179, (232, 186, 60)); [p.r(x, 173.4, x + 7, 177.4, INK) for x in range(4, 198, 11)]                       # the yellow U-Bahn on top
    for x0, x1 in ((2, 46), (72, 128), (154, 198)): p.p([(x0 - 6, 214), (x1 + 6, 214), (x1 + 6, 240), (x0 - 6, 240)], BRICK); p.pie(x0, 214, x1, 266, 180, 360, (96, 176, 214)); p.r(x0, 239, x1, 241, (96, 176, 214))
    for x in (59, 141):
        p.r(x - 15, 206, x + 15, 246, BRICK_D); p.r(x - 11, 110, x + 11, 214, BRICK); p.r(x + 4, 110, x + 11, 214, BRICK_D); p.r(x - 15, 128, x + 15, 140, BRICK_L); [p.r(x - 15 + k * 7.6, 120, x - 11 + k * 7.6, 130, BRICK_L) for k in range(4)]
        p.p([(x - 11, 112), (x + 11, 112), (x, 58)], BRICK); p.p([(x + 3, 112), (x + 11, 112), (x, 58)], BRICK_D); p.l([(x, 60), (x, 44)], INK, 2.4); p.e(x - 4, 40, x + 4, 48, GOLD); _arch(p, x - 1, 150, 8, 168); _arch(p, x - 1, 184, 10, 204); p.r(x - 3, 116, x + 1, 124, INK)

def berghain(p):
    C, CD, CL = (196, 188, 172), (150, 142, 130), (222, 216, 202)
    p.r(16, 84, 184, 254, C); p.p([(150, 84), (184, 84), (184, 254), (150, 254)], CD); p.r(10, 74, 190, 86, CL); p.r(10, 82, 190, 86, CD)
    for i in range(8):
        x = 25 + i * 19.6; g = GLASS_D if x < 146 else (58, 84, 124)
        p.r(x, 94, x + 7, 104, INK); p.r(x - 1, 118, x + 9, 134, g); p.r(x - 1, 142, x + 9, 186, (232, 232, 226) if i % 3 == 1 else g); p.l([(x + 4, 142), (x + 4, 186)], CL, 1.2); p.r(x - 1, 196, x + 9, 212, g)
        if i: p.r(x - 6, 112, x - 4.4, 216, CL if x < 146 else C)
    p.r(16, 220, 184, 224, CD); p.r(84, 226, 112, 254, INK); p.r(80, 222, 116, 229, CL); p.e(93, 233, 103, 243, (240, 70, 60))
    for i, x in enumerate((8, 22, 36, 50, 64)): p.e(x - 4, 228, x + 4, 236, (250, 214, 180) if i % 2 else (214, 160, 120)); p.r(x - 5, 236, x + 5, 254, INK, 4)       # the queue

def charlottenburg(p):
    Y, YD, YL = (242, 212, 150), (206, 170, 110), (252, 236, 196)
    p.r(2, 196, 198, 254, Y); p.r(2, 190, 198, 198, YL); p.r(2, 222, 198, 225, YL); [p.r(x, 184, x + 2.4, 192, YL) for x in range(6, 196, 12)]
    for x in range(9, 196, 13):
        if not 70 < x < 128: _arch(p, x, 203, 6, 219, GLASS_D); _arch(p, x, 230, 6, 248, GLASS_D)
    p.p([(68, 192), (132, 192), (126, 176), (74, 176)], (176, 94, 72)); p.r(70, 186, 130, 254, Y); p.r(114, 186, 130, 254, YD); [_arch(p, x, 200, 10, 222, GLASS_D) for x in (82, 100, 118)]; [_arch(p, x, 230, 10, 254, INK) for x in (82, 100, 118)]
    p.r(80, 126, 120, 188, Y); p.r(108, 126, 120, 188, YD); p.r(76, 122, 124, 129, YL); _arch(p, 98, 140, 14, 172, GLASS_D)
    p.pie(76, 84, 124, 160, 180, 360, COPPER); p.pie(76, 84, 124, 160, 296, 360, COPPER_D); p.e(93, 104, 107, 118, YL); p.r(91, 66, 109, 88, COPPER_L); p.r(96, 70, 104, 86, INK); p.pie(89, 52, 111, 80, 180, 360, COPPER)
    p.l([(100, 54), (100, 40)], GOLD, 3); p.e(96, 28, 104, 38, GOLD); p.l([(100, 42), (112, 30)], GOLD, 3.4)

def teufelsberg(p):
    F, FD, W_, WD = (104, 156, 92), (74, 122, 72), (244, 244, 238), (204, 204, 200)
    p.p([(0, 254), (30, 214), (170, 208), (200, 254)], F); [p.e(x - 15, 216 + (x * 7) % 9, x + 15, 250, FD if x % 2 else F) for x in range(9, 200, 21)]
    p.r(28, 186, 138, 220, (62, 130, 184)); p.r(28, 186, 138, 191, WD); [p.r(x, 197, x + 13, 212, c) for x, c in ((34, (240, 96, 120)), (52, (250, 206, 80)), (70, (110, 200, 170)), (88, (240, 140, 60)))]
    p.r(106, 88, 148, 222, W_); p.r(134, 88, 148, 222, WD)
    for y in (104, 126, 148, 170, 192): p.r(106, y, 148, y + 9, (74, 80, 96)); [p.p([(x, y - 2), (x + 8, y - 2), (x + 3, y + 7)], W_) for x in (108, 122, 137)]
    def dome(x, y, r):
        p.e(x - r, y - r, x + r, y + r, W_); p.pie(x - r, y - r, x + r, y + r, -50, 70, WD)
        for a in range(0, 360, 60): c, s = math.cos(math.radians(a + 20)), math.sin(math.radians(a + 20)); p.l([(x + c * r * .36, y + s * r * .36), (x + c * r * .92, y + s * r * .92)], (166, 170, 178), 1.5); d_ = math.radians(a + 80); p.l([(x + c * r * .36, y + s * r * .36), (x + math.cos(d_) * r * .36, y + math.sin(d_) * r * .36)], (166, 170, 178), 1.5)
    dome(127, 58, 33); p.r(100, 84, 154, 92, WD); dome(66, 160, 31)

def zoo(p):
    S, SD = (190, 178, 160), (146, 134, 120); R = (150, 44, 40)
    p.r(30, 128, 170, 254, (150, 200, 140)); [p.l([(x, 200), (x, 254)], INK, 2) for x in range(72, 132, 7)]; p.l([(68, 204), (132, 204)], INK, 2.4)
    for x, m in ((46, 1), (154, -1)):
        p.r(x - 15, 120, x + 15, 190, S); p.r(x + 5, 120, x + 15, 190, SD); p.r(x - 19, 116, x + 19, 126, S)
        p.r(x - 23, 236, x + 23, 254, SD, 3); p.r(x - 19, 182, x + 19, 240, S, 13); p.e(x - 15, 172, x + 15, 206, S); p.e(x - 22, 176, x - 7, 204, SD); p.e(x + 7, 176, x + 22, 204, SD); p.l([(x, 196), (x, 216), (x + 4 * m, 230)], S, 9); p.l([(x - 7, 204), (x - 9, 214)], (250, 246, 232), 3); p.l([(x + 7, 204), (x + 9, 214)], (250, 246, 232), 3); p.e(x - 9, 184, x - 5, 188, INK); p.e(x + 5, 184, x + 9, 188, INK)
    o = [(4, 120), (22, 104), (46, 92), (62, 62), (100, 46), (138, 62), (154, 92), (178, 104), (196, 120)]; n = [(182, 126), (150, 114), (130, 84), (100, 72), (70, 84), (50, 114), (18, 126)]
    p.p(o + n, R); p.l(o, COPPER_D, 13); p.l(o, COPPER, 7); p.l(n, GOLD, 4); p.p([(72, 92), (100, 76), (128, 92), (122, 110), (78, 110)], GOLD_D); p.e(90, 82, 110, 100, GOLD); p.e(92, 30, 108, 46, GOLD)
    p.l([(100, 110), (100, 140)], INK, 2); p.r(92, 138, 108, 162, INK, 3); p.r(95, 142, 105, 158, (255, 226, 140))

def weltzeituhr(p):
    p.e(52, 236, 148, 256, (150, 150, 160)); p.r(90, 168, 110, 248, (120, 128, 142)); p.r(102, 168, 110, 248, (84, 92, 108))
    p.e(30, 150, 170, 192, (96, 104, 122)); p.r(30, 112, 170, 172, (222, 226, 232)); p.e(30, 92, 170, 132, (168, 176, 190))
    for i in range(7): x = 32 + i * 20; p.r(x, 118, x + 17, 146, ((90, 108, 140), (110, 128, 158))[i % 2], 2); [p.l([(x + 3, y), (x + 14, y)], (240, 244, 248), 1.6) for y in (125, 131, 137)]
    p.r(30, 150, 170, 162, (206, 60, 50)); [p.r(34 + i * 14, 152.6, 43 + i * 14, 159.6, (250, 250, 250)) for i in range(10)]
    for w, h, t in ((62, 26, 0), (50, 36, 1), (36, 44, 2)): p.d.arc(((100 - w) * K, (62 - h) * K, (100 + w) * K, (62 + h) * K), 0, 360, fill=(150, 160, 178), width=2 * K)
    p.l([(100, 104), (100, 60)], (110, 118, 134), 3)
    for x, y, r, c in ((100, 60, 11, GOLD), (44, 52, 6, (206, 60, 50)), (150, 74, 7, (70, 130, 200)), (76, 30, 5, COPPER), (128, 34, 5, (230, 140, 70))): p.e(x - r, y - r, x + r, y + r, c)

def molecule(p):
    M, MD = (190, 200, 214), (138, 150, 170); p.e(10, 226, 190, 258, (96, 176, 214)); p.e(40, 234, 160, 254, (140, 204, 232))
    def man(x, m, c):
        p.e(x - 12, 40, x + 12, 68, c); p.p([(x - 17, 72), (x + 17, 72), (x + 13, 142), (x - 13, 142)], c); p.l([(x - 8, 138), (x - 12 - 6 * m, 190), (x - 10 - 14 * m, 244)], c, 14); p.l([(x + 8, 138), (x + 14, 188), (x + 10, 244)], c, 14); p.l([(x + 13 * m, 80), (x + 36 * m, 104), (x + 46 * m, 78)], c, 11)
        for i, (a, b) in enumerate(((-6, 86), (6, 92), (-7, 104), (5, 112), (-3, 124), (8, 78), (-9, 160), (11, 160), (12, 200), (-14, 206), (0, 52))): p.e(x + a - 2.6, b - 2.6, x + a + 2.6, b + 2.6, (70, 130, 170))
    man(148, -1, MD); man(54, 1, M); man(101, 1, (214, 222, 232))

def hbf(p):
    p.r(4, 220, 196, 254, CONC); p.r(4, 238, 196, 254, CONC_D); [p.pie(x, 224, x + 26, 276, 180, 360, (110, 116, 132)) for x in (10, 44, 130, 164)]
    p.pie(14, 164, 186, 276, 180, 360, GLASS); [p.l([(100 + a * 84, 219), (100 + a * 62, 178 + abs(a) * 14)], GLASS_L, 1.6) for a in (-.9, -.7, -.5, .5, .7, .9)]; p.r(10, 216, 190, 222, (226, 60, 54))
    for x in (54, 108):
        p.r(x, 96, x + 38, 254, GLASS_L); p.r(x + 27, 96, x + 38, 254, GLASS_D)
        for y in range(104, 250, 13): p.l([(x, y), (x + 38, y)], (250, 252, 255), 1.6)
        for k in (9, 18, 27): p.l([(x + k, 96), (x + k, 254)], (250, 252, 255), 1.6)
        p.r(x - 3, 90, x + 41, 98, (112, 120, 138))
    p.r(92, 100, 108, 124, GLASS); p.r(84, 98, 116, 104, (112, 120, 138)); p.pie(90, 190, 110, 230, 180, 360, INK); p.r(90, 210, 110, 254, INK)

SITES = {   # key: (drawing, lat, lon, height at city scale (px), real height to draw at street level (m), from px/m)
    "fernsehturm": (fernsehturm, 52.52082, 13.40942, 230, 368, 0), "tor": (tor, 52.51628, 13.37770, 130, 62, 0), "reichstag": (reichstag, 52.51862, 13.37620, 96, 90, .09), "dom": (dom, 52.51907, 13.40108, 104, 110, .1),
    "oberbaum": (oberbaum, 52.50190, 13.44560, 135, 80, 0), "berghain": (berghain, 52.51110, 13.44300, 96, 60, .08), "charlottenburg": (charlottenburg, 52.52090, 13.29560, 140, 80, 0), "teufelsberg": (teufelsberg, 52.49730, 13.24110, 150, 110, 0),
    "zoo": (zoo, 52.50562, 13.33976, 86, 34, .09), "weltzeituhr": (weltzeituhr, 52.52115, 13.41330, 74, 26, .3), "molecule": (molecule, 52.49690, 13.45880, 92, 60, .1), "hbf": (hbf, 52.52510, 13.36940, 88, 90, .085),
}

@functools.lru_cache(None)
def sprite(key):
    """RGBA drawing at 4x with a dark outline and a white sticker edge."""
    p = Pen(); SITES[key][0](p); pad = 16 * K // 2; big = Image.new("RGBA", (CW * K + 2 * pad, CH * K + pad + pad), (0, 0, 0, 0)); big.paste(p.im, (pad, pad))
    big = big.resize((big.width // 2, big.height // 2), Image.LANCZOS); a = big.getchannel("A").point(lambda v: 255 if v > 90 else 0); out = Image.new("RGBA", big.size, (0, 0, 0, 0))
    for r, c in ((15, (255, 255, 255)), (7, INK)):
        m = a.filter(ImageFilter.MaxFilter(r)).filter(ImageFilter.GaussianBlur(1)); l = Image.new("RGBA", big.size, c + (0,)); l.putalpha(m); out.alpha_composite(l)
    out.alpha_composite(big); return out                                        # feet at (width / 2, height - 16)

if __name__ == "__main__":                                                          # contact sheet of every landmark
    import sys
    from PIL import ImageDraw as D
    ks = list(SITES); s = Image.new("RGB", (8 * 232, -(-len(ks) // 8) * 310), (150, 196, 150)); d = D.Draw(s)
    for i, k in enumerate(ks): im = sprite(k).resize((216, 276), Image.LANCZOS); s.paste(im, (i % 8 * 232 + 8, i // 8 * 310 + 6), im); d.text((i % 8 * 232 + 12, i // 8 * 310 + 288), k, fill=INK)
    s.save(sys.argv[1])
