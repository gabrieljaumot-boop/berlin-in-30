"""Drawn food scenes: they tell the story around the plate (the wait, the game, the noise in the kitchen); the food itself is always shown in real photos."""
import functools, math
import skia
from .common import W, H, clamp, ease_out, ease_back, prog
from .toonkit import *
from .toonparts import *
from . import decor
from .cartoon import _seed, _cloud, confetti

STEEL = (150, 160, 176)
def _tiles(p, c, y1=1240, s=74):
    p.image(decor.tile_wall(tuple(int(z) for z in c), y1, s), 0, 0)
def _counter(p, y=1236, c=(168, 112, 74)): p.image(_front(y, tuple(c)), 0, y - 40)
@functools.lru_cache(12)
def _front(y, c):
    st = max(c) - min(c) < 40                                                      # grey = steel, else wood with drawers
    def d(p):
        p.rr(-20, 40, W + 20, H - y + 80, 0, grad(40, H - y, c, dark(c, .5)), ol(c), 6)
        for k in range(4): x = 24 + 262 * k; p.rr(x, 86, x + 244, 330, 8, grad(86, 330, light(c, .10), dark(c, .12)), dark(c, .5), 5); p.line([(x + 12, 96), (x + 230, 96)], light(c, .4), 4, .6); p.rr(x + 80, 116, x + 164, 132, 7, (210, 206, 214) if st else (226, 186, 100), INK, 4)
        if not st: decor.grain(p, 0, 60, W, H - y, c, 40, y)
        else: [p.poly([(x, 60), (x + 60, 60), (x - 60, 600), (x - 120, 600)], WHITE, None, a=.06) for x in (260, 620, 980)]
        p.rr(-20, 14, W + 20, 54, 4, light(c, .25), ol(c), 6); p.line([(0, 22), (W, 22)], WHITE, 4, .45); p.rr(0, 54, W, 84, 0, grad(54, 84, (0, 0, 0, 110), (0, 0, 0, 0)), None)
    return layer(W, H - y + 60, d)
def chef(p, x, y, s, t, seed=2, apron=(250, 250, 250), flip=False, star=False, **k):
    """A cook with a tall hat."""
    kw = dict(arms=(-40, 30), face="smile", cut="jacket", top=apron, style="short", beard=False, legs=False, extra=9); kw.update(k); person(p, x, y, s, seed=seed, t=t, flip=flip, **kw)
    with p.at(x + 3 * math.sin(t * 1.9 + seed) * s, y - 2.5 * math.sin(t * 2.6 + seed * 1.7) * s, s): h = [(-58, -420), (-34, -446), (0, -436), (36, -448), (60, -420), (46, -390), (-46, -390)]; p.path(spline(h, True), WHITE, (150, 150, 170), 5); p.rr(-52, -396, 52, -352, 6, WHITE, (150, 150, 170), 5); p.star(0, -374, 17, (230, 60, 60)) if star else None
def steam(p, x, y, t, n=3, h=150, w=40):
    for k in range(n): z = (t * .45 + k / n) % 1; xx = x + (k - (n - 1) / 2) * w; p.curve([(xx + 12 * math.sin(t * 2 + k), y - h * z), (xx - 14, y - h * z - 34), (xx + 14, y - h * z - 68)], None, WHITE, 11, .7 * math.sin(math.pi * z))
def olla(p, lt, dur, v, t, first):
    """The huge pot that simmers for hours behind the shop window: the clock spins, a hungry face sticks to the glass (at)."""
    _tiles(p, (92, 150, 140)); h = v.get("hores", 12); u = clamp(lt / max(1.0, dur - .8)); clock(p, 870, 960, 92, 9 + h * u); wx = 250; decor.jars(p, 600, 760, 420, 6, 2); p.rr(70, 720, 520, 1120, 10, grad(720, 1120, (24, 20, 56), (90, 60, 110)), (90, 56, 46), 18); [p.ell(110 + 80 * k, 780 + 40 * (k % 3), 16, None, (255, 206, 120), None, a=.5, blur=6) for k in range(5)]
    a = pop(lt, v.get("at", .8)); G = poly([(78, 728), (512, 728), (512, 1112), (78, 1112)])
    with inside(p, G):
        if a > 0: person(p, 300, 1290 + 260 * (1 - min(1, a)), 1.14, seed=9, t=t, legs=False, arms=(84, 88), face="o", eyes_="shock" if math.sin(t * 2) > -.4 else "happy", look=(.5, .4)); [p.ell(300 + sd * 130, 975, 28, 34, (236, 180, 140), None, a=.0) for sd in (-1, 1)]
        p.ell(300, 1010, 66, 30, WHITE, None, a=.28 + .1 * math.sin(t * 3), blur=10); [p.poly([(120 + 210 * k, 1112), (240 + 210 * k, 728), (280 + 210 * k, 728), (160 + 210 * k, 1112)], WHITE, None, a=.12) for k in range(2)]
    p.line([(295, 728), (295, 1112)], (90, 56, 46), 9); _counter(p, 1290, (96, 100, 116)); o = ol(STEEL); x, y = 640, 1262; [p.poly([(x - 120 + 48 * k, y + 4), (x - 104 + 48 * k, y - 26 - 10 * math.sin(t * 16 + k)), (x - 88 + 48 * k, y + 4)], (90, 150, 255), None) for k in range(6)]
    p.rr(x - 170, y - 250, x + 170, y - 14, 16, skia.GradientShader.MakeLinear([(x - 170, 0), (x + 170, 0)], [rgba(dark(STEEL, .3)), rgba(light(STEEL, .6)), rgba(STEEL), rgba(dark(STEEL, .35))]), o, 7); p.ell(x, y - 250, 170, 30, (120, 70, 44), o, 7); [p.ell(x + 110 * math.sin(k * 2.1), y - 252 + 12 * math.cos(k * 3), 12 + 7 * math.sin(t * 6 + k), 6, (216, 150, 90), None) for k in range(6)]; [p.limb([(x + sd * 170, y - 180), (x + sd * 208, y - 160), (x + sd * 170, y - 130)], STEEL, 13, o, 4) for sd in (-1, 1)]
    sp = 40 * math.sin(t * 2.6); p.line([(x + sp, y - 260), (x + 60 + sp * 1.6, y - 400)], (150, 100, 66), 15); steam(p, x, y - 290, t, 4, 230, 66); chef(p, 900, 1420, 1.0, t, seed=6, flip=True, arms=(-50, 16), apron=(60, 60, 78))
    [p.star(560 + 60 * k, 1276, 13, (180, 110, 60), 6) for k in (4,)]
def tancat(p, lt, dur, v, t, first):
    """A restaurant door. mode "pausa": the CLOSED sign with the hours drops in front of a hungry guest (at; a = text) · "obre": the door opens and the first in line get the table (at)."""
    m = v.get("mode", "pausa"); at = v.get("at", 1.2); C = tuple(v.get("col", (180, 60, 60))); day = float(v.get("day", 1)); op = ease_out(prog(lt, at, .4)) if m == "obre" else 0; c = mix((80, 66, 100), (232, 212, 176), day); p.image(decor.house_front(round(day, 1)), 0, 0); ground(p, 1236, day)
    p.rr(60, 860, 1020, 1240, 6, C, ol(C), 8); p.poly([(30, 860), (1050, 860), (1010, 760), (70, 760)], light(C, .15), ol(C), 7); [p.poly([(30 + 146 * k, 860), (103 + 146 * k, 860), (112 + 134 * k, 760), (70 + 134 * k + 0, 760)], WHITE, None, a=.85) for k in range(7)]
    lit = (255, 220, 140) if m == "obre" and lt > at else mix((50, 40, 70), (110, 130, 146), day); [p.rr(a, 910, b, 1160, 6, lit, ol(C), 8) for a, b in ((100, 380), (700, 980))]; [p.rr(a + 20, 1100, a + 250, 1116, 3, (150, 100, 70), None) for a in (110, 710)]; _dr(p, 540, 1240, op, t)
    for a, b in ((106, 374), (706, 974)): [(p.line([(x, 912), (x, 950)], INK, 4), p.poly([(x - 22, 972), (x + 22, 972), (x + 12, 948), (x - 12, 948)], (250, 214, 130), INK, 3), p.glow(x, 976, 90, (255, 220, 130), .5)) for x in (a + 60, b - 60)]; p.rr(a + 60, 1076, a + 200, 1090, 3, (150, 100, 70), INK, 4); [p.rr(x, 1090, x + 10, 1156, 0, (150, 100, 70), INK, 3) for x in (a + 76, a + 176)]; p.ell(a + 130, 1070, 26, 7, WHITE, INK, 3); p.poly([(a + 10, 1158), (a + 110, 912), (a + 150, 912), (a + 50, 1158)], WHITE, None, a=.2)
    p.rr(420, 960, 446, 1000, 3, (40, 60, 52), INK, 3) if False else None; decor.plant(p, 60, 1300, 1.0, t); decor.plant(p, 1026, 1290, .9, t + 1); p.rr(130, 1200, 250, 1390, 5, (150, 100, 70), INK, 6); p.rr(144, 1214, 236, 1350, 3, (44, 62, 56), None); [p.line([(158, 1240 + 22 * k), (222 - 14 * (k % 2), 1240 + 22 * k)], (236, 240, 230), 4, .85) for k in range(5)]
    a = pop(lt, at) if m == "pausa" else pop(lt, at)
    if m == "pausa":
        with p.at(540, 1080, max(.01, a), rot=4 * math.sin(t * 2.4)): p.line([(-110, -54), (0, -130), (110, -54)], INK, 6); p.rr(-180, -66, 180, 70, 14, (214, 44, 50), WHITE, 8); p.text(0, -22, "CLOSED", 60, WHITE); p.text(0, 38, v.get("a", ""), 44, (255, 226, 130), max_w=320)
        shadow(p, 830, 1430, 74); s = lt > at; person(p, 830, 1430 + 0, 1.08, seed=9, t=t, flip=True, arms=(-104, -78), face="sad" if s else "open", brow=-1.2 if s else 0, look=(.5, -.2)); (bubble(p, 700, 960, "GRRR", pop(lt, at + .4), .8, 1), sweat(p, 830, 1060, t)) if s else None
    else:
        board(p, 540, 960, "OPEN", .9, (80, 190, 110), WHITE, a)
        for k in range(5): x = 690 + 105 * k - (260 * ease_out(prog(lt, at + .2, .8)) if k < 2 else 60 * ease_out(prog(lt, at + .4, .6))); shadow(p, x, 1430, 56); person(p, x, 1430 - (14 * abs(math.sin(t * 7)) if k < 2 and lt > at else 0), .94, seed=3 + k * 4, t=t + k, flip=True, walk=.7 if at < lt < at + .9 else 0, arms=(60, 70) if k < 2 and lt > at else (-60, -50), face="open" if k < 2 else "flat", eyes_="happy" if k < 2 and lt > at else "open")
def _dr(p, x, y, q, t): p.rr(x - 92, y - 330, x + 92, y, 4, (70, 44, 40), INK, 7); p.rr(x - 78, y - 316, x + 78, y, 2, mix((34, 24, 40), (255, 214, 130), q), None); w = 156 * (1 - .8 * q); p.rr(x - 78, y - 316, x - 78 + w, y, 2, (130, 80, 60), INK, 5); p.rr(x - 62, y - 290, x - 78 + w - 16, y - 130, 4, (120, 150, 170), INK, 4) if q < .5 else p.glow(x, y - 150, 320, (255, 214, 130), .7)
def table(p, y=1300, c=(170, 112, 76), cloth=None): p.path(soft([(60, y), (1020, y), (1060, y + 62), (20, y + 62)], 18), cloth or light(c, .1), ol(cloth or c), 7); None if cloth else p.image(_grain(tuple(c)), 40, y + 4); p.rr(34, y + 62, 1046, H + 20, 0, grad(y + 62, H, dark(cloth or c, .12), dark(cloth or c, .55)), ol(cloth or c), 6); [p.curve([(x, y + 70), (x + 10, y + 200), (x - 6, H)], None, dark(cloth or c, .35), 6, .5) for x in range(110, 1040, 124)]; p.rr(26, y + 58, 1054, y + 82, 4, dark(cloth or c, .15), ol(c), 5)
@functools.lru_cache(4)
def _grain(c): return layer(1000, 56, lambda p: decor.grain(p, 30, 4, 970, 52, c, 12, 3))
def dough(p, x, y, s=1.0, bite=False, mustard=False):
    """A Berliner Pfannkuchen: round, pale belt, powdered sugar."""
    c = (206, 126, 62); o = ol(c)
    with p.at(x, y, s):
        p.ell(0, -34, 60, 40, c, o, 5); p.rr(-59, -38, 59, -28, 5, (244, 214, 160), None); p.ell(0, -58, 44, 16, WHITE, None, a=.9); r = _seed(3); [p.ell(-40 + 80 * r.random(), -62 + 18 * r.random(), 3, None, WHITE, None) for _ in range(12)]
        if bite: q = (240, 190, 30) if mustard else (190, 30, 60); p.ell(56, -40, 28, 30, (250, 232, 200), None); p.ell(48, -38, 14, 13, q, ol(q), 3); p.path(spline([(44, -30), (60, -26), (56, 2), (46, 8), (42, -8)], True), q, None)
def mostassa(p, lt, dur, v, t, first):
    """The New Year's Eve doughnut game: four friends bite, one gets the mustard (at). sort: [good, bad] seconds of the two verdict signs."""
    a = v.get("at", 1.7); b = a - .5; hit = lt > a; p.image(decor.room_wall((132, 70, 128), .4, 2), 0, 0); decor.furnish(p, t, 'party'); [p.poly([(k * 110 - 20, 640 + 30 * math.sin(k * .8)), (k * 110 + 60, 640 + 30 * math.sin(k * .8 + .6)), (k * 110 + 20, 710 + 30 * math.sin(k * .8))], NEON[k % 5], INK, 4) for k in range(11)]; B = abs(math.sin(t * 7))
    for k, (x, sd) in enumerate(((160, 9), (400, 3), (680, 1), (920, 6))):
        me = k == 2; red = me and hit; sh = 7 * math.sin(t * 50) if red else 0; h = None if lt < b or red else (lambda q, X, Y: dough(q, X, Y + 20, .62, True))
        person(p, x + sh, 1370 - (18 * B if hit and not me else 0), 1.12, seed=sd, t=t + k, legs=False, arms=((70, 74) if red else ((-20, 66) if lt >= b else (-60, -50))), face="o" if red else ("open" if lt >= b else "smile"), eyes_="shock" if red else ("happy" if hit else "open"), look=(0, 0) if me or not hit else (.8 if x < 680 else -.8, 0), hold=h, skin=(240, 96, 76) if red else None)
        if red: [p.poly([(x + sd2 * 80, 1010 - 6 * j), (x + sd2 * (170 + 26 * B), 990 - 26 * j + 20), (x + sd2 * 82, 1030 - 4 * j)], WHITE, None, a=.8) for sd2 in (-1, 1) for j in range(3)]; p.path(spline([(x - 22 + sh, 1048), (x + 22 + sh, 1048), (x + 16 + sh, 1100), (x + 4 + sh, 1120 + 8 * B), (x - 12 + sh, 1096)], True), (246, 200, 40), ol((220, 160, 20)), 4)
    table(p, 1330, (150, 92, 70), (240, 236, 246)); [dough(p, x, 1372, .95) for x in ((250, 400, 540, 690, 830) if lt < b else (250, 830))]; confetti(p, t, 34) if hit else None
    if v.get("sort"): g, z = v["sort"]; board(p, 300, 950, "LUCKY?", .9, (110, 230, 150), INK, pop(lt, g), -6); board(p, 800, 930, "UNLUCKY?", .9, (228, 60, 60), WHITE, pop(lt, z), 6)
def forn(p, lt, dur, v, t, first):
    """At the bakery: the newcomer says the wrong word (no), the baker corrects it (ok). a / b: the two words."""
    no, ok = v.get("no", 1.0), v.get("ok", 2.4); c = (236, 206, 160); _tiles(p, c, 1240, 90); [p.rr(60, 760 + 150 * j, 640, 776 + 150 * j, 3, (150, 100, 70), ol((150, 100, 70)), 4) for j in range(2)]; [p.path(spline([(100 + 108 * k, 756 + 150 * j), (110 + 108 * k, 716 + 150 * j), (150 + 108 * k, 702 + 150 * j), (186 + 108 * k, 720 + 150 * j), (192 + 108 * k, 756 + 150 * j)], True), (200, 130, 70), ol((190, 120, 60)), 4) for k in range(5) for j in range(2)]
    p.c.save(); p.c.clipRect(skia.Rect.MakeLTRB(0, 1236, W, H)); p.image(decor.room_wall((200, 170, 130), .8, 3), 0, 0); p.c.restore(); decor.jars(p, 720, 800, 300, 4, 4); decor.frame_pic(p, 760, 830, 0, 0) if False else None; [(p.line([(x, 0), (x, 610)], INK, 5), p.poly([(x - 60, 680), (x + 60, 680), (x + 26, 606), (x - 26, 606)], (214, 120, 80), INK, 5), p.glow(x, 700, 300, (255, 226, 160), .5)) for x in (200, 520)]
    chef(p, 300, 1330, 1.12, t, seed=4, arms=(-40, 60 if lt > ok else -30), face="open" if lt > ok else ("flat" if lt > no else "smile"), brow=1.2 if no < lt < ok else 0, glasses=True, style="bald", look=(.7, 0)); shadow(p, 860, 1450, 80); person(p, 860, 1450, 1.1, seed=9, t=t, flip=True, arms=(-60, 20 if lt < ok else 60), face="open", eyes_="shock" if no + .3 < lt < ok else "open")
    p.rr(60, 1240, 660, 1460, 10, (226, 232, 240), (110, 110, 130), 7); p.rr(80, 1262, 640, 1400, 6, (180, 206, 220), (110, 110, 130), 4, a=.8); [dough(p, 150 + 105 * k, 1392, .78) for k in range(5)]; p.rr(40, 1216, 680, 1248, 6, (150, 100, 70), ol((150, 100, 70)), 6)
    if lt < ok: bubble(p, 800, 930, v.get("a", "BERLINER"), pop(lt, no - .3), .95, 1); cross(p, 800, 930, 66, pop(lt, no + .35))
    bubble(p, 430, 930, v.get("b", "PFANNKUCHEN"), pop(lt, ok), .95, -1, (110, 230, 150))
def biang(p, lt, dur, v, t, first):
    """The noodle cook slaps the dough on the table; everything jumps (cops: [seconds]). mode "cinturo": somebody wears the noodle as a belt (at)."""
    m = v.get("mode", "cuina"); N = (246, 224, 172); no = ol((220, 180, 110)); _tiles(p, (196, 80, 66)); [p.rr(130 + 260 * k, 620, 150 + 260 * k, 700, 3, INK, None) or p.ell(140 + 260 * k, 740 + 6 * math.sin(t * 2 + k), 52, 62, (226, 60, 50), ol((190, 40, 40)), 5) or p.rr(112 + 260 * k, 676, 168 + 260 * k, 690, 3, YEL, INK, 3) for k in range(4)]
    if m == "cinturo":
        p.c.save(); p.c.clipRect(skia.Rect.MakeLTRB(0, 1236, W, H)); p.image(decor.room_wall((180, 90, 70), .5, 5), 0, 0); p.c.restore(); decor.jars(p, 60, 1000, 300, 4, 1); decor.jars(p, 740, 1000, 290, 4, 3); a = pop(lt, v.get("at", .7)); shadow(p, 540, 1450, 100); person(p, 540, 1450, 1.5, seed=9, t=t, arms=(-40, 60), face="open", eyes_="happy", cut="tee", top=(110, 160, 220), legs_col=(60, 70, 110)); w = 12 * math.sin(t * 4)
        if a > 0: p.limb([(462, 1282), (540, 1296), (618, 1282)], N, 44 * min(1, a), no, 6); p.limb([(480, 1294), (440, 1360), (456 + w, 1450), (420 + w, 1520)], N, 40 * min(1, a), no, 6); p.rr(508, 1262, 574, 1326, 8, None, (240, 190, 60), 12); [p.star(540 + sd * 190, 1180 + 100 * (sd > 0), 24 + 6 * math.sin(t * 6), YEL) for sd in (-1, 1)]
        chef(p, 200, 1440, .96, t, seed=6, arms=(-40, 20), face="open", legs=True); shadow(p, 200, 1440, 60); return
    decor.jars(p, 40, 980, 270, 4, 1); decor.jars(p, 780, 980, 270, 4, 3); C = v.get("cops", [.8, 1.6]); near = min(((lt - c) for c in C if lt >= c), default=9); nxt = min((c - lt for c in C if c > lt), default=9); up = clamp(1 - nxt / .35) if nxt < .35 else 0; imp = math.exp(-7 * near); ang = 74 * up + (-6) * (1 - up); Y = 1280
    chef(p, 540, 1400, 1.36, t, seed=6, arms=(ang, ang), face="open" if near < .5 or up > .2 else "smile", brow=.6)
    hy = 1400 - 230 * 1.36; r = math.radians(ang); X = 45 * 1.36 + 96 * 1.36 * math.cos(r); yy = hy - 96 * 1.36 * math.sin(r + .15); sag = 60 + 60 * up; D = [(540 - X, yy), (540 - X * .5, yy + sag), (540, yy + sag * 1.2), (540 + X * .5, yy + sag), (540 + X, yy)]
    if near < .5 and up <= 0: D = [(540 - 300, Y - 14), (540 - 150, Y - 22), (540, Y - 12), (540 + 150, Y - 22), (540 + 300, Y - 14)]
    _counter(p, Y + 10, (178, 122, 80)); p.limb(D, N, 50, no, 6); p.limb([(a, b - 10) for a, b in D], light(N, .5), 9, None)
    for k, (x, c) in enumerate(((130, (90, 150, 210)), (930, (240, 240, 236)))): j = 70 * imp * abs(math.sin(near * 9)); p.path(soft([(x - 74, Y - 66 - j), (x + 74, Y - 66 - j), (x + 44, Y + 2 - j), (x - 44, Y + 2 - j)], 16), c, ol(c), 6); p.ell(x, Y - 66 - j, 74, 15, (190, 60, 40), ol(c), 5)
    if near < .6: k = C.index(max(c for c in C if lt >= c)); [p.ell(540 + (q - 5.5) * 60 * (1 + near), Y - 30 - 160 * near * (1 + (q % 3) * .4), 24 + 60 * near, None, WHITE, None, a=.6 * (1 - near / .6), blur=8) for q in range(12)]; q = pop(near, 0, .18); p.star(540 + (-230 if k % 2 == 0 else 230), 1010, 150 * q, YEL, 11); p.text(540 + (-230 if k % 2 == 0 else 230), 1012, "BIANG!", 84 * max(.2, q), (214, 40, 50), out=WHITE, ow=12)
def compartir(p, lt, dur, v, t, first):
    """Friends share small plates: the plates travel around the table (at). mode "estrella": the vegan kitchen of the star restaurant: vegetables line up for a medal (at)."""
    m = v.get("mode", "taula"); a = v.get("at", 1.0)
    if m == "estrella":
        _tiles(p, (112, 150, 118)); decor.jars(p, 50, 960, 280, 4, 2); decor.jars(p, 760, 960, 280, 4, 0); q = pop(lt, a); chef(p, 540, 1370, 1.3, t, seed=11, arms=(-30, 66), face="open", eyes_="happy" if lt > a else "open", star=True); _counter(p, 1310, (110, 114, 130))
        with p.at(690, 940, max(.01, q), rot=8 * math.sin(t * 2)): p.glow(0, 0, 200, (255, 230, 140), .8); p.star(0, 0, 118, (255, 200, 60)); p.text(0, 8, "1", 78, WHITE)
        for k, (x, c, kind) in enumerate(((150, (240, 130, 50), 0), (300, (130, 90, 160), 1), (790, (220, 70, 60), 2), (940, (190, 150, 110), 3))): j = 26 * abs(math.sin(t * 7 + k)) if lt > a else 0; veg(p, x, 1322 - j, 1.15, c, kind, t + k)
        return
    p.image(decor.restaurant(), 0, 0); [(p.line([(270 * k + 130, 0), (270 * k + 130, 600)], INK, 5), p.poly([(270 * k + 70, 660), (270 * k + 190, 660), (270 * k + 160, 590), (270 * k + 100, 590)], (60, 110, 100), INK, 5), p.glow(270 * k + 130, 700, 260, (255, 236, 170), .5)) for k in range(4)]
    for k, (x, sd) in enumerate(((160, 1), (410, 9), (670, 3), (920, 5))): person(p, x, 1452, 1.12, seed=sd, t=t + k, legs=False, arms=(-20, 10 + 26 * math.sin(t * 3 + k)), face="open" if k % 2 else "smile", eyes_="happy" if k % 2 else "open", look=(.8 * math.cos(t + k), .7), hold=lambda q, X, Y: (q.line([(X, Y + 10), (X + 10, Y - 50)], (190, 194, 206), 7), [q.line([(X + 4 + 7 * z, Y - 44), (X + 6 + 7 * z, Y - 74)], (190, 194, 206), 4) for z in range(3)]))
    table(p, 1340, (150, 96, 70)); decor.spread(p, 1356, t); C = [(120, 180, 90), (230, 150, 60), (190, 60, 70), (240, 210, 120)]
    for k in range(4): u = ease_out(prog(lt, a, .8)) + ease_out(prog(lt, a + 1.2, .8)); x = 170 + 250 * ((k + u) % 4); p.ell(x, 1392, 104, 24, (0, 0, 0), None, a=.3, blur=8); p.ell(x, 1384, 100, 25, WHITE, (150, 150, 170), 5); p.ell(x, 1382, 74, 16, None, (200, 206, 224), 3); [p.ell(x - 44 + 22 * z, 1376 - 5 * (z % 2), 15, 10, (110, 170, 90) if z % 2 else (80, 140, 80), ol((90, 150, 80)), 3) for z in range(5)]; [(p.ell(x - 36 + 36 * z, 1364 - 9 * (z == 1), 25, 19, C[k], ol(C[k]), 4), p.ell(x - 42 + 36 * z, 1356 - 9 * (z == 1), 9, 5, WHITE, None, a=.55), p.ell(x - 30 + 36 * z, 1352 - 9 * (z == 1), 5, 4, (110, 180, 90), ol((90, 150, 80)), 2)) for z in range(3)]
def veg(p, x, y, s, c, kind, t):
    with p.at(x, y, s):
        [p.limb([(sd * 14, -12), (sd * 18, 8)], INK, 8, None) for sd in (-1, 1)]
        if kind == 0: p.path(spline([(0, -4), (-34, -80), (-36, -128), (0, -142), (36, -128), (34, -80)], True), c, ol(c), 5); [p.limb([(0, -138), (q * 20, -190)], (90, 170, 80), 11, ol((90, 170, 80)), 4) for q in (-1, 0, 1)]
        elif kind == 1: p.path(spline([(0, -4), (-44, -40), (-34, -110), (0, -142), (34, -110), (44, -40)], True), c, ol(c), 5); p.path(spline([(-26, -134), (0, -160), (26, -134), (0, -122)], True), (90, 170, 80), ol((90, 170, 80)), 4)
        elif kind == 2: p.ell(0, -62, 56, 54, c, ol(c), 5); p.star(0, -114, 26, (90, 170, 80))
        else: p.rr(-22, -80, 22, -4, 14, (246, 232, 206), ol(c), 5); p.path(spline([(-62, -76), (-48, -124), (0, -146), (48, -124), (62, -76)], True), c, ol(c), 5)
        eyes(p, 0, -70 if kind != 3 else -52, 15, 9, (0, 0)); mouth(p, 0, -48 if kind != 3 else -30, 11, "smile"); [p.limb([(sd * 38, -60), (sd * 62, -90 - 10 * math.sin(t * 8))], INK, 6, None) for sd in (-1, 1)]
@functools.lru_cache(1)
def _pub():
    def d(p):
        c = (208, 172, 124); decor.stains(p, 0, 0, W, 900, c, 16, 3); r = _seed(4); [p.ell(W * r.random(), 1240 * r.random(), 3 + 6 * r.random(), None, light(c, .5) if k % 2 else dark(c, .3), None, a=.2) for k in range(160)]
        for y in (560, 940): decor.grain(p, 0, y + 4, W, y + 40, (112, 70, 50), 8, y)
        decor.bottles(p, 400, 1090, 300, 8, 2); decor.frame_pic(p, 770, 1000, 150, 180, 2); decor.frame_pic(p, 420, 1120, 0, 0) if False else None; q = (92, 58, 46); p.rr(0, 1230, W, 1420, 0, q, ol(q), 5); decor.grain(p, 0, 1236, W, 1400, q, 16, 9)
    return layer(W, 1430, d)
def taverna(p, lt, dur, v, t, first):
    """The 400-year-old pub: a guest from 1621 with ruff and mug sits next to today's friends. anys: the year sign counts from a to b; at: second the modern guests pop in; cake: a birthday cake with candles instead."""
    WD = (112, 70, 50); a = v.get("at", 1.6); p.rr(0, 0, W, H, 0, grad(0, 1300, (226, 200, 150), (190, 146, 100)), None); [p.rr(-20, y, W + 20, y + 44, 3, WD, ol(WD), 5) for y in (560, 940)]; [p.rr(x, 560, x + 40, 1300, 3, WD, ol(WD), 5) for x in (20, 1020)]; [p.poly([(60, 940), (330, 604), (370, 604), (100, 940)], WD, ol(WD), 5), p.poly([(1020, 940), (750, 604), (710, 604), (980, 940)], WD, ol(WD), 5)]; G = (60, 130, 110); p.rr(60, 990, 330, 1230, 4, G, ol(G), 6); [p.rr(70 + 64 * k, 1000 + 56 * j, 128 + 64 * k, 1050 + 56 * j, 2, light(G, .25 + .1 * ((k + j) % 2)), None) for k in range(4) for j in range(4)]
    p.image(_pub(), 0, 0); [(p.line([(x, 604), (x, 690)], INK, 5), p.rr(x - 34, 690, x + 34, 770, 8, (255, 224, 140), INK, 6), p.line([(x, 690), (x, 770)], INK, 4), p.glow(x, 740, 320, (255, 220, 130), .6 + .06 * math.sin(t * 9 + x))) for x in (420, 660)]; B = abs(math.sin(t * 5)); mug = lambda q, X, Y: (q.rr(X - 26, Y - 66, X + 20, Y + 4, 8, (190, 190, 200), INK, 4), q.rr(X + 20, Y - 50, X + 36, Y - 12, 8, None, INK, 6), q.ell(X - 3, Y - 68, 27, 12, WHITE, INK, 3))
    def old(x, sd, k): person(p, x, 1390, 1.14, seed=sd, t=t + k, legs=False, arms=(-40, 50 + 14 * B), face="open" if k else "smile", eyes_="happy" if k else "open", cut="jacket", top=(150, 70, 60), style="short", beard=True, hair=(170, 110, 64), glasses=False, hold=mug); hy = 1390 - 262 * 1.14; [p.ell(x + 17 * q, hy + 10 + 5 * (q % 2) - 2 * abs(q) * -1, 15, 20, WHITE, (170, 164, 170), 3) for q in range(-4, 5)]; p.path(spline([(x - 118, hy - 118), (x - 50, hy - 132), (x - 44, hy - 200), (x + 44, hy - 200), (x + 50, hy - 132), (x + 118, hy - 118), (x, hy - 104)], True), (70, 100, 90), INK, 5); p.curve([(x + 40, hy - 140), (x + 110, hy - 220), (x + 150, hy - 190), (x + 100, hy - 160)], WHITE, (170, 164, 170), 4, close=True)
    old(420, 5, 0)
    if not v.get("cake"): old(200, 12, 1)
    q = min(1, pop(lt, a)); [person(p, x, 1390 + 420 * (1 - q), 1.1, seed=sd, t=t + k, legs=False, arms=(-30, 56 + 14 * B), face="open", eyes_="happy" if k else "open", hold=phone if k else mug) for k, (x, sd) in enumerate(((680, 9), (890, 3)))] if q > 0 else None
    table(p, 1340, (150, 98, 66))
    if v.get("cake"): cx = 220; p.rr(cx - 120, 1250, cx + 120, 1364, 12, (250, 220, 190), ol((220, 170, 130)), 6); p.path(spline([(cx - 124, 1262), (cx - 60, 1290), (cx, 1270), (cx + 60, 1292), (cx + 124, 1262), (cx + 118, 1236), (cx - 118, 1236)], True), (240, 110, 140), ol((230, 90, 120)), 5); [(p.rr(cx - 92 + 44 * k, 1186, cx - 80 + 44 * k, 1240, 3, NEON[k], None), p.ell(cx - 86 + 44 * k, 1172, 7, 13 + 2 * math.sin(t * 14 + k), (255, 200, 70), None), p.glow(cx - 86 + 44 * k, 1172, 60, (255, 210, 110), .6)) for k in range(5)]
    if v.get("anys"): n0, n1 = v["anys"]; digits(p, 850, 925, str(int(round(n0 + (n1 - n0) * ease_out(prog(lt, .2, v.get("fins", 1.6))))), ), .8, (255, 206, 60))
def plom(p, lt, dur, v, t, first):
    """Melting lead over a candle: the smoke grins (at). mode "carpa": the carp gives a scale and the wallet fills up (at)."""
    m = v.get("mode", "toxic"); a = v.get("at", 1.4)
    if m == "carpa":
        _tiles(p, (96, 160, 180)); decor.jars(p, 600, 830, 420, 6, 1); [(p.line([(x, 640), (x, 700)], INK, 5), p.ell(x, 742, 40, 44, (214, 130, 80), INK, 5), p.ell(x - 12, 728, 9, 14, WHITE, None, a=.5)) for x in (90, 200)]; p.line([(30, 640), (270, 640)], INK, 10); _counter(p, 1290, (150, 98, 70)); c = (190, 146, 80); o = ol(c); x, y = 360, 1150 + 14 * math.sin(t * 3); wg = 20 * math.sin(t * 6)
        p.path(spline([(x - 190, y), (x - 300, y - 90 + wg), (x - 270, y), (x - 300, y + 90 + wg)], True), dark(c, .1), o, 6); p.path(spline([(x - 60, y - 90), (x, y - 160), (x + 90, y - 96)], True), dark(c, .1), o, 6); F = spline([(x - 210, y), (x - 90, y - 96), (x + 90, y - 104), (x + 210, y - 30), (x + 226, y + 10), (x + 180, y + 60), (x + 60, y + 100), (x - 100, y + 84)], True); p.path(F, grad(y - 100, y + 100, light(c, .2), light(c, .5)), None)
        with inside(p, F): [p.path(spline([(x - 200 + 44 * i + (j % 2) * 22, y - 100 + 32 * j), (x - 170 + 44 * i + (j % 2) * 22, y - 84 + 32 * j), (x - 200 + 44 * i + (j % 2) * 22, y - 66 + 32 * j)]), None, o, 4, a=.5) for i in range(7) for j in range(7)]
        p.path(F, None, o, 7); eyes(p, x + 130, y - 34, 0, 22, (.6, 0)); p.curve([(x + 214, y + 12), (x + 196, y + 22), (x + 204, y + 34)], None, INK, 7); p.rr(x + 60, y - 170, x + 190, y - 128, 4, (40, 36, 50), INK, 4); p.rr(x + 84, y - 240, x + 166, y - 160, 4, (40, 36, 50), INK, 4)
        u = ease_out(prog(lt, a - .5, .6)); w = (140, 88, 60); W2 = 820; p.path(soft([(W2 - 150, 1200), (W2 + 150, 1200), (W2 + 150, 1380), (W2 - 150, 1380)], 22), w, ol(w), 7)
        if lt > a: [bill(p, W2 - 100 + 50 * k, 1180 - 30 * abs(math.sin(t * 6 + k)) - 20 * (k % 2), 1.0, -16 + 8 * k, "€") for k in range(5)]; [coin(p, W2 - 130 + 66 * k, 1010 - ((lt * 130 + 60 * k) % 150), 27, sq=math.cos(t * 6 + k)) for k in range(5)]
        p.path(soft([(W2 - 160, 1240), (W2 + 160, 1240), (W2 + 156, 1396), (W2 - 156, 1396)], 22), light(w, .1), ol(w), 7); p.rr(W2 + 90, 1290, W2 + 170, 1336, 10, w, ol(w), 5); p.ell(W2 + 112, 1313, 9, None, YEL, INK, 3); p.ell(380 + 430 * u, 1130 - 260 * math.sin(math.pi * u) + 110 * u, 30, 26, (240, 214, 140), o, 5) if 0 < u < 1 else None; return
    p.image(decor.room_wall((84, 66, 104), .1, 4), 0, 0); [(p.rr(x - 6, 716, x + 226, 1054, 5, (150, 104, 84), INK, 6), p.rr(x + 14, 736, x + 206, 1034, 0, grad(736, 1034, (18, 18, 54), (84, 52, 112)), None), firework(p, x + 110, 850, lt + s_, 74, s_ * 3, 1.4), p.line([(x + 110, 736), (x + 110, 1034)], (150, 104, 84), 10), p.line([(x + 14, 880), (x + 206, 880)], (150, 104, 84), 10)) for x, s_ in ((60, 0), (800, .7))]; decor.fairy(p, 660, t, sag=30); _counter(p, 1330, (120, 76, 60)); tx = lt > a; x = 540; p.rr(x - 34, 1210, x + 34, 1340, 6, (244, 236, 214), ol((220, 200, 160)), 5); p.line([(x, 1212), (x, 1196)], INK, 5); f = 5 * math.sin(t * 13); p.path(spline([(x, 1206), (x - 20, 1180), (x + f, 1120), (x + 20, 1180)], True), (255, 176, 50), None); p.path(spline([(x, 1202), (x - 9, 1184), (x + f * .5, 1150), (x + 9, 1184)], True), (255, 244, 170), None); p.glow(x, 1160, 380, (255, 196, 90), .6)
    p.ell(x, 1090, 92, 34, (120, 124, 140), INK, 6); p.ell(x, 1080, 78, 22, (206, 212, 226), (90, 94, 110), 4); p.ell(x - 20, 1076, 26, 7, WHITE, None, a=.8); p.limb([(x + 90, 1088), (x + 300, 1050)], (150, 100, 70), 22, INK, 5)
    G = (120, 220, 110) if tx else (200, 200, 216); k = pop(lt, a) if tx else .5; y = 890
    for j in range(5): z = (t * .4 + j / 5) % 1; p.ell(x + 60 * math.sin(j * 2 + t), 1060 - 200 * z, 34 + 44 * z, None, G, None, a=.5 * (1 - z), blur=12)
    if tx:
        with p.at(x, y + 60 + 8 * math.sin(t * 3), k * .9): p.glow(0, 0, 330, G, .6); p.path(spline([(-110, -10), (-90, -110), (0, -150), (90, -110), (110, -10), (62, 40), (58, 90), (-58, 90), (-62, 40)], True), light(G, .5), ol(G), 8); [p.ell(sd * 44, -26, 32, 36, (30, 60, 40), None) for sd in (-1, 1)]; p.poly([(-12, 34), (0, 10), (12, 34)], (30, 60, 40), None); [p.line([(q * 24, 60), (q * 24, 90)], (30, 60, 40), 6) for q in (-1, 0, 1)]
    person(p, 860, 1480, 1.14, seed=9, t=t, flip=True, legs=False, arms=(70, 74) if tx else (-50, -6), face="o" if tx else "smile", eyes_="shock" if tx else "open"); person(p, 210, 1480, 1.14, seed=3, t=t + 1, legs=False, arms=(70, 74) if tx else (-60, -50), face="o" if tx else "open", eyes_="shock" if tx else "happy", look=(.7, 0))
def casino(p, lt, dur, v, t, first):
    """The 1920s ball: phones stay in a cage (at), play money rains (pluja). mode "roulette": wheel and chips on the table."""
    m = v.get("mode", "gabia"); a = v.get("at", .8); B = abs(math.sin(t * 6)); p.image(decor.velvet(), 0, 0); g = (232, 190, 96); decor.chandelier(p, 540, 640, t)
    if m == "roulette":
        flapper(p, 170, 1410, 1.0, t, 9, back=True); flapper(p, 920, 1410, 1.0, t + 1, 3, hat=True, back=True)
        p.path(soft([(20, 1290), (1060, 1290), (1100, 1480), (-20, 1480)], 30), grad(1290, 1480, (30, 120, 80), (14, 70, 50)), (110, 64, 44), 16); cx, cy = 540, 1210; p.ell(cx, cy + 40, 260, 90, (110, 64, 44), INK, 7); p.ell(cx, cy + 14, 236, 74, (150, 96, 60), INK, 5)
        for k in range(18): a0, a1 = k * math.tau / 18 + t * 2.2, (k + 1) * math.tau / 18 + t * 2.2; p.poly([(cx, cy + 14)] + [(cx + 210 * math.cos(q), cy + 14 + 62 * math.sin(q)) for q in (a0, (a0 + a1) / 2, a1)], (30, 28, 36) if k % 2 else (206, 40, 50), g, 2)
        p.ell(cx, cy + 10, 90, 28, (150, 96, 60), INK, 4); p.rr(cx - 10, cy - 60, cx + 10, cy + 6, 5, g, INK, 4); p.ell(cx, cy - 66, 18, None, g, INK, 4); an = -t * 4; p.ell(cx + 178 * math.cos(an), cy + 10 + 52 * math.sin(an), 13, None, WHITE, INK, 3)
        for x, c, n in ((180, (70, 130, 220), 5), (270, (230, 60, 70), 3), (830, g, 6), (920, (90, 190, 120), 4)): [p.ell(x, 1390 - 14 * j, 44, 15, c, ol(c), 4) for j in range(n)]
    else:
        q = ease_out(prog(lt, a, .4)); cx = 270; p.rr(cx - 150, 1130, cx + 150, 1430, 12, (40, 20, 30), INK, 5)
        for k in range(6): x, y = cx - 90 + 90 * (k % 3), 1390 - 100 * (k // 3); with_ = p.at(x, y, .9, rot=(k * 37) % 40 - 20); with_.__enter__(); phone(p, 0, 0, (120, 210, 255)); with_.__exit__()
        [p.line([(cx - 150 + 38 * k, 1130), (cx - 150 + 38 * k, 1430)], g, 8) for k in range(9)]; p.rr(cx - 164, 1116, cx + 164, 1142, 6, g, ol(g), 5); p.rr(cx - 164, 1420, cx + 164, 1446, 6, g, ol(g), 5); 
        with p.at(cx, 1290, max(.01, pop(lt, a))): p.path(spline([(-30, -30), (-30, -74), (0, -92), (30, -74), (30, -30)]), None, (190, 194, 206), 14); p.rr(-50, -36, 50, 44, 12, g, ol(g), 6); p.ell(0, 0, 11, None, INK, None)
        flapper(p, 620, 1430, 1.08, t, 9); flapper(p, 880, 1430, 1.08, t + .6, 3, hat=True)
        if v.get("pluja") is not None and lt > v["pluja"]: z = lt - v["pluja"]; [bill(p, 60 + (k * 173) % 980, -80 + ((z * 700 + k * 137) % 1500) if z * 700 > (k * 137) % 1500 else -200, .95, 40 * math.sin(t * 4 + k), "50M") for k in range(22)]
def flapper(p, x, y, s, t, sd, hat=False, back=False):
    B = abs(math.sin(t * 7)); c = (30, 28, 40) if hat else (60, 170, 150); shadow(p, x, y, 66) if not back else None; person(p, x, y - 26 * B, s, seed=sd, t=t, legs=not back, arms=(20 + 50 * B, 70 - 40 * B), face="open", eyes_="happy", cut="jacket" if hat else "knit", top=c, legs_col=(30, 28, 40) if hat else (236, 190, 160), style="short")
    with p.at(x + 3 * math.sin(t * 1.9 + sd) * s, y - 26 * B, s):
        if hat: p.rr(-84, -384, 84, -368, 6, (30, 28, 40), INK, 4); p.rr(-50, -470, 50, -376, 6, (30, 28, 40), INK, 4); p.rr(-50, -396, 50, -380, 0, (200, 50, 70), None)
        else: p.rr(-60, -366, 60, -350, 6, (232, 190, 96), INK, 3); p.star(44, -360, 26, WHITE); p.ell(44, -360, 9, None, (230, 60, 110), None); [p.line([(-52 + 13 * k, -112), (-52 + 13 * k + 6 * math.sin(t * 9 + k), -78)], (232, 190, 96), 5) for k in range(9)]

def khink(p, x, y, s=1.0, fuga=0.0, seed=0):
    """A khinkali: round pleated dumpling with a doughy top knot; fuga 0..1 = it collapses as the soup runs out."""
    c = (246, 232, 204); o = ol((214, 184, 140)); h = 1 - .34 * fuga; w = 1 + .16 * fuga
    with p.at(x, y, s):
        p.ell(0, 2, 128 * w, 22, (0, 0, 0), None, a=.28, blur=8)
        p.path(spline([(-118 * w, -30 * h), (-96 * w, -84 * h), (-40, -128 * h), (-20, -158 * h), (20, -158 * h), (40, -128 * h), (96 * w, -84 * h), (118 * w, -30 * h), (82 * w, 2), (0, 10), (-82 * w, 2)], True), grad(-160 * h, 10, light(c, .35), dark(c, .1)), o, 7)
        for k in range(-4, 5): p.curve([(4.2 * k, -150 * h), (11 * k, -112 * h), (24 * k * w, -44 * h - 3 * (4 - abs(k))), (23 * k * w, -14 * h)], None, dark(c, .22), 5, .75)
        p.path(spline([(-22, -150 * h), (-34, -190 * h), (-26, -212 * h), (0, -204 * h), (28, -214 * h), (34, -190 * h), (22, -150 * h)], True), light(c, .15), o, 6); [p.line([(8 * k, -198 * h), (6 * k, -156 * h)], dark(c, .22), 4, .7) for k in (-1, 0, 1)]
        p.ell(-52 * w, -78 * h, 17, 9, WHITE, None, a=.6)
def knot(p, x, y, s=1.0, r=0):
    """The doughy top knot nobody eats."""
    c = (246, 232, 204); o = ol((214, 184, 140))
    with p.at(x, y, s, rot=r): p.path(spline([(-24, 0), (-34, -40), (-24, -62), (0, -52), (26, -64), (34, -40), (24, 0), (0, 8)], True), light(c, .1), o, 5); [p.line([(8 * k, -48), (7 * k, -6)], dark(c, .25), 4, .7) for k in (-1, 0, 1)]
def khinkali(p, lt, dur, v, t, first):
    """Georgian dumplings. mode "forquilla": a fork stabs the dumpling (at) and the soup spurts out · "nus": the top knots pile up on two friends' plates (at: list of seconds), the winner cheers (guanya)."""
    m = v.get("mode", "forquilla"); p.image(decor.restaurant(), 0, 0)
    if m == "nus":
        A = v.get("at", [.5, .9, 1.3, 1.7, 2.1, 2.5]); g = v.get("guanya", 3.0); n = sum(lt >= a for a in A); win = lt > g; B = abs(math.sin(t * 7))
        person(p, 330, 1400 - (22 * B if win else 0), 1.3, seed=9, t=t, legs=False, arms=(70, 74) if win else (-40, 40), face="open" if win or n % 2 else "smile", eyes_="happy" if win else "open", look=(.6, .6)); person(p, 790, 1400, 1.3, seed=3, t=t + 1, legs=False, arms=(-40, -30), face="flat" if win else "smile", eyes_="open", look=(-.8, .3), flip=True)
        table(p, 1320, (150, 96, 70))
        for x, c in ((310, n), (790, max(0, min(2, n - 1)))):
            p.ell(x, 1392, 206, 44, WHITE, (150, 150, 170), 6); p.ell(x, 1388, 160, 30, None, (206, 210, 226), 4)
            for k in range(c): z = pop(lt, A[k if x < 500 else k + 1]); row = k // 4; knot(p, x - 108 + 72 * (k % 4) + 36 * row, 1392 - 48 * row, 1.0 * max(.01, z), 14 * math.sin(k * 2.3))
            board(p, x + (20 if x < 500 else 0), 1236, str(c), .72, (255, 206, 60) if x < 500 and win else (240, 236, 246), INK, 1 if c else 0)
        if win: confetti(p, t, 34)
        return
    a = v.get("at", 1.2); hit = lt > a; q = ease_out(prog(lt, a, .9)); sh = 6 * math.sin(t * 46) * math.exp(-3 * max(0, lt - a)) if hit else 0
    person(p, 540 + sh, 1330, 1.5, seed=v.get("seed", 9), t=t, legs=False, arms=(-46, 70 if hit else -10), face="o" if hit else "smile", eyes_="shock" if hit else "happy", brow=-1.2 if hit else 0, look=(0, .7)); table(p, 1290, (150, 96, 70))
    p.ell(540, 1400, 360, 74, WHITE, (150, 150, 170), 7); p.ell(540, 1394, 286, 54, None, (206, 210, 226), 5)
    if hit: p.ell(540, 1402, 100 + 200 * q, 20 + 34 * q, (236, 176, 70), ol((214, 150, 50)), 4, a=.92); p.ell(470, 1396, 60 * q, 8, WHITE, None, a=.45)
    khink(p, 540, 1404, 1.55, q)
    fy = 1130 - 210 * (1 - ease_out(prog(lt, a - .3, .3))) if lt < a + 9 else 1130
    with p.at(622, fy + 118, 1.25, rot=24): S = (206, 212, 226); o = ol((150, 156, 176)); p.rr(-13, -330, 13, -110, 10, S, o, 5); p.path(soft([(-44, -112), (44, -112), (40, -58), (-40, -58)], 14), S, o, 5); [p.rr(x - 8, -66, x + 8, 44, 6, S, o, 4) for x in (-32, 0, 32)]
    if hit:
        for k in range(16):
            u = (lt - a) * (1.1 + .1 * (k % 4)) - .02 * k
            if 0 < u < 1.15: vx = (k - 7.5) * 62; p.ell(560 + vx * u, 1230 - 620 * u + 760 * u * u, 13 + 5 * (k % 3), 17 + 5 * (k % 3), (244, 190, 84), ol((214, 150, 50)), 4)
        cross(p, 860, 1010, 84, pop(lt, a + .35))
    else: steam(p, 540, 1080, t, 3, 130, 60)

SETS = {"khinkali": khinkali, "olla": olla, "tancat": tancat, "mostassa": mostassa, "forn": forn, "biang": biang, "compartir": compartir, "taverna": taverna, "plom": plom, "casino": casino}
EVENTS = {"khinkali": lambda v, d, f: [(a, "pop") for a in v.get("at", [])] + [(v.get("guanya", 3.0), "cash")] if v.get("mode") == "nus" else [(v.get("at", 1.2), "boing"), (v.get("at", 1.2) + .35, "pop")], "olla": lambda v, d, f: [(v.get("at", .8), "pop")], "tancat": lambda v, d, f: [(v.get("at", 1.2), "clack")], "mostassa": lambda v, d, f: [(v.get("at", 1.7), "boing")] + [(a, "pop") for a in v.get("sort", [])], "forn": lambda v, d, f: [(v.get("no", 1) + .35, "boing"), (v.get("ok", 2.4), "pop")],
          "biang": lambda v, d, f: [(a, "thud") for a in v.get("cops", [])] if v.get("mode") != "cinturo" else [(v.get("at", .7), "pop")], "compartir": lambda v, d, f: [(v.get("at", 1.0), "pop")], "taverna": lambda v, d, f: [(v.get("at", 1.6), "pop")], "plom": lambda v, d, f: [(v.get("at", 1.4), "cash" if v.get("mode") == "carpa" else "boing")],
          "casino": lambda v, d, f: [(v[k], s) for k, s in (("at", "clack"), ("pluja", "cash")) if k in v]}
