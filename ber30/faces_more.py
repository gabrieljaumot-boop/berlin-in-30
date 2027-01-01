"""26 more expressions (1 Jan 2027, second round for Gabriel). Same rules as faces.py; each one brings face, gesture (POSTURE), meaning (MEANS) and what floats around him (AIR)."""
import math
import skia
from .toonkit import WHITE, RED, mix, dark, light, inside, grad
from .faces import INK, FUR, MUZ, EYE, TEAR, TONGUE, MAW, GOLD, head_path, FACES, POSTURE, MEANS
from . import faces

AIR = {}          # name -> fn(k): k = dict with p, lt, t, a, pop and the helpers word, spark, puff, heart, loop
def face(name, means, air=None, blink=False, **posture):
    def deco(fn):
        FACES[name] = fn; MEANS[name] = means; POSTURE[name] = posture
        if air: AIR[name] = air
        if blink: faces.BLINKS = faces.BLINKS + (name,)
        return fn
    return deco
S = math.sin
def note(p, x, y, a=1, col=WHITE): p.ell(x, y, 3.6, 2.7, col, w=1, a=a); p.line([(x + 3.1, y), (x + 3.1, y - 12), (x + 8.4, y - 9)], col, 2, a)

@face("facepalm", "the same mistake again, Bürgeramt logic", lambda k: k["word"](57, -6, "OH MANN", 12, (200, 210, 240), 8), arms=(232, 60), reach=(None, (15, 31)), tilt=10, lean=4)
def _(f): f.cheeks(.3); f.shut(-1, False); f.shut(1, False); f.brows(-1, 3.5); f.muzzle(1); f.nose(.5); f.open(f.m * .6, 7, -1) if f.talks() else f.flat(7, 1)
@face("peekaboo", "a price you don't dare to look at, horror film", lambda k: k["word"](0, -24, "NEIN!", 16, (255, 120, 110), 3 * S(k["t"] * 8)), reach=((-22, 33), (22, 33)), tilt=3, shake=1)
def _(f): f.cheeks(.7, k=1.15); [f.wide(sd, 10.5, .3, (.3 * S(f.t * 2), -.2)) for sd in (-1, 1)]; f.brows(6, -4.5); f.muzzle(); f.nose(); f.open(f.m * .7, 8, -1, teeth=False) if f.talks() else f.wavy(7, 1.3, 53, 3, 9)
@face("salute", "deal, will do, ready to go", lambda k: k["word"](-57, -6, "AHOI!", 14, GOLD, -8), blink=True, arms=(250, 60), reach=(None, (37, 9)), lean=-4, jump=1)
def _(f): f.cheeks(.5); f.eyes(k=1.05, look=(0, -.15), shine=1.1); f.brows(2, 2.6, 3.4); f.muzzle(-1); f.nose(-1.4); f.open(f.m * .8, 9) if f.talks() else f.flat(8)
def _kiss_air(k):
    p, t = k["p"], k["t"]
    for j in range(3): u = k["loop"](j, 3, .8); an = -1.3 + .8 * j; k["spark"](30 + 30 * u * math.cos(an), 42 + 34 * u * S(an), (3 + 4 * (1 - u)) * k["a"], (GOLD, WHITE)[j % 2], min(1, 2 * (1 - u)))
    k["word"](-56, -4, "LECKER", 13, GOLD, -9)
@face("chefskiss", "perfect food, best bite of the week", _kiss_air, arms=(222, 60), reach=(None, (11, 61)), tilt=-7, lean=-3)
def _(f): f.cheeks(.95, k=1.2); [f.shut(sd, False, 1.05, 0, True) for sd in (-1, 1)]; f.brows(5, -2, bow=3.2); f.muzzle(); f.nose(); f.open(f.m * .6, 6) if f.talks(.3) else f.o(2.4, 52, 2.2)
@face("eyeroll", "oh, really, influencer tips, landlords", lambda k: k["word"](56, -5, "ACH JA", 13, WHITE, 8), arms=(238, -58), tilt=-9, lean=-2)
def _(f):
    u = f.t * 2.2; lk = (1.25 * math.cos(u), -1.0 + .25 * S(u)); f.cheeks(.25); [f.wide(sd, 9.8, .42, lk) for sd in (-1, 1)]
    with inside(f.p, head_path()): [f.p.path(skia.Path().addRect(skia.Rect.MakeLTRB(19 * sd - 11.4, 17, 19 * sd + 11.4, 22.4)), FUR, None) for sd in (-1, 1)]
    [f.p.line([(19 * sd - 10, 22.6), (19 * sd + 10, 22.6)], INK, 2.4) for sd in (-1, 1)]; f.brows(2, 1, bow=1); f.muzzle(); f.nose(); f.open(f.m * .5, 7, 0) if f.talks() else f.flat(6.5, .9)
@face("sideeye", "gossip, that flatmate, something is off", lambda k: k["word"](-56, -4, "SO SO", 14, (190, 170, 255), -8), blink=True, arms=(236, -56), tilt=6)
def _(f): f.cheeks(.35); f.eyes(look=(1.5, .15), lid=.34, tilt=.04, kx=1.06); f.brow(-1, 0, 2.4); f.brow(1, 3.4, .6, bow=2.6); f.muzzle(); f.nose(); f.open(f.m * .5, 6) if f.talks() else (f.phil(), f.p.curve([(-5, 52.8), (1, 53.2), (7, 50.8)], None, INK, 2))
@face("joytears", "so funny it hurts, absurd Berlin story", lambda k: [k["word"](sd * 54, -6 - 10 * u, "HAHA", 14, GOLD, 10 * sd, 1 - u) for sd, u in ((-1, k["loop"](0, 2, 1.2)), (1, k["loop"](1, 2, 1.2)))], arms=(238, 60), reach=(None, (30, 90)), tilt=-12, lean=-4, shake=1.4)
def _(f):
    f.cheeks(.95, k=1.2); [f.squeeze(sd, 1.05) for sd in (-1, 1)]; f.brows(3.5, -3); f.muzzle(.5); f.nose(-.5); f.open(max(.8 + .12 * S(f.t * 24), f.m), 12.5, 1.3, y=48.6)
    for sd in (-1, 1): q = 1 + .12 * S(f.t * 11 + sd); f.p.path(skia.Path().addOval(skia.Rect.MakeLTRB(33 * sd - 6 * q, 31, 33 * sd + 6 * q, 31 + 11 * q)), TEAR, w=1.2); f.p.ell(33 * sd - 2, 35, 1.5, 2, WHITE, None)
@face("gasp", "breaking news, you won't believe it", lambda k: [k["p"].line([((50 + 0) * sd, y), ((59 + 3 * S(k["t"] * 14)) * sd, y2)], WHITE, 2.6, k["a"]) for sd in (-1, 1) for y, y2 in ((6, 1), (16, 15), (26, 29))], reach=((-10, 58), (10, 58)), lean=-5, jump=1)
def _(f): f.cheeks(.75, k=1.1); [f.wide(sd, 11.4, .36, (0, .1)) for sd in (-1, 1)]; f.brows(7, -2, bow=3); f.muzzle(1); f.nose(); f.open(max(.55, f.m), 7, 0, teeth=False)
@face("lipbite", "shall I buy it, tempting, waiting for the result", None, blink=True, arms=(230, -50), tilt=9, shake=.5)
def _(f):
    f.cheeks(.85, k=1.15); f.eyes(look=(.7, -.5), lid=.1); f.brows(3.5, -4.5); f.muzzle(); f.nose()
    if f.talks(.3): f.open(f.m * .6, 7)
    else: f.phil(50); f.p.curve([(-9, 51), (-3, 54), (4, 54), (10, 50)], None, INK, 1.9); f.p.rr(-4, 51.6, -.2, 56.2, 1, WHITE, w=1); f.p.rr(.2, 51.6, 4, 56.2, 1, WHITE, w=1)
@face("stuffed", "all you can eat, one döner too many", lambda k: k["word"](57, -2, "PUH", 15, (255, 190, 120), 8 + 2 * S(k["t"] * 3)), reach=((-17, 92), (17, 92)), lean=-5, tilt=7)
def _(f): f.cheeks(.95, k=1.45); [f.shut(sd, False) for sd in (-1, 1)]; f.brows(1, -3.5); f.muzzle(0, .2 + .03 * S(f.t * 3)); f.nose(); f.open(f.m * .5, 6) if f.talks(.3) else f.cat(.8, 1); f.p.ell(9, 56, 1.3, 1, (214, 60, 50), None); f.p.ell(-11, 54, 1.1, None, (250, 220, 150), None)
def _ice(k): [k["p"].poly([(x, -14 + 3 * S(k["t"] * 20 + x)), (x + 5, -24), (x + 1, -23), (x + 7, -36), (x - 4, -22), (x, -23), (x - 4, -14)], (150, 220, 255), w=1.1, a=k["a"]) for x in (-24, 0, 24)]
@face("brainfreeze", "ice cream, cold beer, Glühwein too late", _ice, reach=((-32, 6), (32, 6)), lean=4, shake=1.2)
def _(f): f.tint((120, 200, 255), .75, -10, 32); f.cheeks(.6); [f.squeeze(sd, 1.1) for sd in (-1, 1)]; f.brows(-1.5, 5); f.muzzle(); f.nose(); f.open(f.m, 9, -1) if f.talks(.3) else f.teeth(10.5, 6, 49.6, -1.4, .5)
def _dream(k):
    p, a = k["p"], k["pop"]; y = -40 + 2 * S(k["t"] * 2); [p.ell(x, yy, r * a, None, WHITE, w=1.2) for x, yy, r in ((26, -12, 2.6), (33, -20, 4))]
    for o in (1, 0): [p.ell(44 + x * a, y + 2 + yy * a, r * a + 1.3 * o, None, INK if o else WHITE, None) for x, yy, r in ((-15, 3, 9), (-4, -6, 11), (10, -5, 11), (19, 4, 9), (2, 6, 12))]
    with p.at(46, y + 1, a * .8): p.rr(-9, -3, 9, 9, 1, (250, 200, 130), w=1.6); p.poly([(-12, -2), (0, -12), (12, -2)], (214, 84, 70), w=1.6); p.rr(-2.6, 2, 2.6, 9, .6, (110, 70, 50), w=1.1)
@face("dreamy", "a flat of your own, summer plans, one day", _dream, arms=(236, 60), reach=((-7, 77), (7, 77)), tilt=-9)
def _(f): f.cheeks(.95, k=1.2); f.eyes(k=1.14, look=(.55, -.95), shine=1.25, low=.12); f.brows(4.5, -3, bow=3); f.muzzle(); f.nose(); f.open(f.m * .6, 7) if f.talks() else f.cat(.95, .4)
@face("frozen", "minus ten degrees, waiting for the bus", lambda k: [k["p"].text(x, y + 5 * S(k["t"] * 1.5 + x), "*", 24, (200, 235, 255), a=k["a"]) for x, y in ((-58, 2), (57, -6), (60, 30), (-60, 36))], reach=((-27, 84), (27, 84)), shake=2)
def _(f):
    f.tint((130, 205, 250), .85, -40, 78); j = .5 * S(f.t * 50); f.eyes(look=(0, 0), lid=.2, tilt=-.2, dy=j); f.brows(1, -5, col=None) if 0 else f.brows(1, -5); f.cheeks(.8, (120, 150, 240)); f.muzzle(j * .5, col=(206, 206, 214)); f.nose(); f.open(f.m * .7, 9) if f.talks(.35) else f.teeth(10, 5.6, 49.6, 0, .9)
    for x, L in ((-9, 8), (-4, 5), (4, 6), (9, 9)): f.p.poly([(x - 2, 58.6), (x + 2, 58.6), (x, 58.6 + L)], (210, 240, 255), (90, 150, 200), w=.9)
    for x, w_ in ((-28, 9), (-12, 10), (6, 11), (24, 9)): f.p.ell(x, -4 + abs(x) * .18, w_, 4.5, WHITE, None)
    [f.p.ell(x, y, 1, None, WHITE, None) for x, y in ((-35, 20), (34, 18), (-38, 40), (38, 42), (0, 14))]
def _sums(k): [k["word"](x, y - 16 * u, s, 12, c, r, min(1, 2.5 * (1 - u))) for j, (x, y, s, c, r) in enumerate(((-54, 10, "x12", WHITE, -10), (54, 6, "+19%", (255, 130, 110), 9), (-50, -12, "=€?", GOLD, -6), (50, -16, "-5", (130, 240, 150), 7))) for u in [k["loop"](j, 4, .55)]]
@face("calculating", "price per month, rent maths, is it worth it", _sums, blink=True, arms=(228, 60), reach=(None, (17, 66)), tilt=-7)
def _(f): f.cheeks(.3); f.eyes(look=(.9 * S(f.t * 2.4), -.95), lid=.12); f.brow(-1, 4, 0); f.brow(1, -1, 3); f.muzzle(); f.nose(); f.open(f.m * .6, 6) if f.talks() else f.p.curve([(-5, 53.5), (0, 52), (4, 53), (7, 52)], None, INK, 2) or f.phil()
def _load(k): p = k["p"]; u = (k["t"] * .33) % 1; p.rr(-34, -26, 34, -16, 5, (20, 20, 36), WHITE, w=1.6, a=k["a"]); p.rr(-31.5, -23.5, -31.5 + 63 * min(.99, u * 1.05), -18.5, 2.5, (120, 240, 140), None, a=k["a"])
@face("loading", "website down, slow wifi, appointment portal", _load, arms=(240, -60))
def _(f):
    f.cheeks(.2)
    for sd in (-1, 1):
        x = 19 * sd; f.p.ell(x, 29, 10.6, None, WHITE, w=1.7)
        for j in range(8): an = j * math.pi / 4; q = ((j / 8 - f.t * 1.1) % 1); f.p.ell(x + 6.6 * math.cos(an), 29 + 6.6 * S(an), 1.7, None, mix((214, 216, 228), (40, 42, 60), 1 - q), None)
    f.brows(3, 0, bow=1.4); f.muzzle(); f.nose(); f.open(f.m * .5, 6, 0) if f.talks() else f.flat(6)
def _sun(k): p, t = k["p"], k["t"]; p.glow(40, -28, 30, (255, 200, 80), .6 * k["a"]); [p.line([(40 + 13 * math.cos(q), -28 + 13 * S(q)), (40 + 19 * math.cos(q), -28 + 19 * S(q))], (255, 206, 60), 3, k["a"]) for q in [j * math.pi / 4 + t for j in range(8)]]; p.ell(40, -28, 10 * k["pop"], None, (255, 206, 60), w=1.5)
@face("melting", "heatwave, no air con, full U-Bahn in July", _sun, arms=(246, -66), tilt=10, lean=6)
def _(f):
    f.tint((255, 110, 60), .5, 66, -10); f.eye(-1, lid=.5, tilt=-.25, dy=2); f.eye(1, lid=.56, tilt=-.3, dy=4); f.brow(-1, -1, -5); f.brow(1, -3, -5); f.muzzle(2); f.nose(1); f.open(max(.3, f.m), 9, -.2, teeth=False)
    for x, L, sp in ((-36, 12, 1.1), (-22, 8, 1.5), (30, 14, .9), (14, 7, 1.3)): u = .6 + .4 * S(f.t * sp + x); y = 4 + abs(x) * .2; d = skia.Path(); d.moveTo(x - 3.4, y); d.cubicTo(x - 3, y + L * u, x - 3.4, y + L * u + 4, x, y + L * u + 4.6); d.cubicTo(x + 3.4, y + L * u + 4, x + 3, y + L * u, x + 3.4, y); f.p.path(d, TEAR, w=1)
@face("shrugging", "nobody knows, that's Berlin, no reason given", lambda k: k["word"](0, -25, "TJA", 18, WHITE, 2 * S(k["t"] * 3)), blink=True, arms=(160, 20), tilt=12, lean=-2)
def _(f): f.cheeks(.45); f.eyes(look=(.5, -.6), lid=.16); f.brows(7, -2.5, bow=3); f.muzzle(); f.nose(); f.open(f.m * .6, 7) if f.talks() else f.frown(8.5, 3, 53.6)
def _bling(k): x = .5 + .5 * S(k["t"] * 3); k["spark"](8, 51, (4 + 6 * x) * k["a"], WHITE); k["word"](56, -6, "NA?", 16, (255, 160, 210), 9)
@face("grinning", "best deal, flirting, guess who got a table", _bling, blink=True, arms=(214, 52), tilt=-8, lean=-3)
def _(f): f.cheeks(.9, k=1.15); f.eye(-1, 1.06, low=.16); f.eye(1, 1.0, lid=.28, low=.14); f.brow(-1, 1.5, 1); f.brow(1, 6.5, 0, bow=3.6); f.muzzle(); f.nose(); f.open(f.m, 13, 1.2) if f.talks(.3) else f.teeth(13, 6.6, 48.4, 3.2)
@face("jealous", "someone pays 400 € warm, balcony envy", lambda k: k["word"](56, -5, "GRRR", 14, (150, 230, 100), 8 + 3 * S(k["t"] * 20)), arms=(238, -58), tilt=-6, lean=3, shake=.6)
def _(f): f.tint((90, 190, 70), .55, 74, 0); f.eyes(look=(1.2, .1), lid=.32, tilt=.28); f.brows(-1.5, 6, 3.8); f.cheeks(.3); f.muzzle(); f.nose(); f.open(f.m, 9, -1) if f.talks(.3) else f.wavy(9, 1.5, 53, 4, 12)
@face("listening", "overheard in the U-Bahn, rumours, podcast", lambda k: [k["p"].arc(54 + 7 * j, 2, 6 + 4 * j, 9 + 5 * j, -50, 50, WHITE, 2.4, k["a"] * (.3 + .7 * abs(S(k["t"] * 5 - j)))) for j in range(3)], blink=True, arms=(236, 60), reach=(None, (45, 9)), tilt=12, lean=6)
def _(f): f.cheeks(.5); f.eye(-1, 1.05, look=(1.1, -.3)); f.eye(1, .95, look=(1.1, -.3), lid=.2); f.brow(-1, 5, -1, bow=3); f.brow(1, 2, 1); f.muzzle(); f.nose(); f.open(f.m * .5, 5) if f.talks() else f.o(2.4, 52.8, 2)
@face("searching", "looking for a flat, a seat, the sun", lambda k: k["word"](-56, -6, "WO?", 15, (150, 220, 255), -9), arms=(236, 60), reach=(None, (27, 10)), lean=5)
def _(f): lk = (1.2 * S(f.t * 1.9), .05); f.cheeks(.5); f.eyes(look=lk, lid=.24, low=.08); f.brows(-.5, 2.4); f.muzzle(); f.nose(); f.open(f.m * .6, 7) if f.talks() else f.flat(6, .6)
@face("yawning", "6 am shift, early train, long speech", lambda k: [k["word"](40 + 18 * u, -6 - 26 * u, "GÄHN"[:4], 11, (190, 200, 240), 10, min(1, 3 * (1 - u))) for u in [k["loop"](0, 1, .45)]], arms=(150, 60), reach=(None, (15, 60)), tilt=-10, lean=-5)
def _(f): u = .5 + .5 * S(f.t * 2.2); f.cheeks(.6); [f.shut(sd, False, 1, 1) for sd in (-1, 1)]; f.brows(5, -4); f.muzzle(1); f.nose(-1); f.open(max(.55 + .5 * u, f.m), 9, 0, teeth=False, y=49.3); f.tear(-33, 33, .9)
@face("squinting", "small print, the sun at 3 pm, bouncer checks", lambda k: k["word"](57, -5, "WAS?", 14, WHITE, 8), lean=8, tilt=-4, arms=(232, -52))
def _(f): f.cheeks(.5); [f.eye(sd, 1.02, lid=.46, low=.30, kx=1.15, look=(.3, 0)) for sd in (-1, 1)]; f.brows(-3, 3.2, 3.2); [f.p.curve([(sd * 2.6, 20), (sd * 3.6, 24)], None, dark(FUR, .5), 1.3) for sd in (-1, 1)]; f.muzzle(); f.nose(); f.open(f.m * .7, 8) if f.talks() else f.teeth(9, 4.4, 50, -.8)
def _fire(k):
    p, t, a = k["p"], k["t"], k["a"]
    for j in range(12): u = k["loop"](j, 12, 1.7); x = 8 + 62 * u; y = 54 + 7 * S(j * 2.1) * u - 10 * u * u; c = mix((255, 236, 120), (236, 60, 30), min(1, u * 1.4)); p.ell(x, y, (4 + 11 * u) * a, None, c, None, a=min(1, 2.2 * (1 - u)))
@face("spicy", "hot sauce, Sichuan, scharf bitte", _fire, arms=(150, -40), lean=-6, shake=1.3)
def _(f): f.tint((240, 40, 20), .8, 74, -10); [f.squeeze(sd) for sd in (-1, 1)]; f.brows(0, 5, 3.6); f.cheeks(.9, (255, 70, 50)); f.muzzle(); f.nose(); f.open(max(.62, f.m), 9.5, 0, teeth=False); f.drop(-40, 12, 1.2, 1.1); f.drop(-30, 0, 1, .9)
def _gum(k): p = k["p"]; u = (k["t"] * .5) % 1; r = (3 + 17 * min(1, u / .82)); (p.ell(0, 54 + r * .2, r, r * .96, (255, 140, 190), w=1.5, a=.95), p.ell(-r * .35, 54 - r * .25, r * .22, r * .3, WHITE, None, a=.8)) if u < .82 else [p.line([(r * math.cos(q), 54 + r * S(q)), ((r + 9) * math.cos(q), 54 + (r + 9) * S(q))], (255, 140, 190), 3) for q in [j * math.pi / 5 for j in range(10)]]
@face("bubblegum", "so cool, waiting, nothing to do", _gum, arms=(240, -60), tilt=-6)
def _(f): f.cheeks(.6, k=1.1); f.eyes(lid=.36, look=(.6, -.3)); f.brow(-1, 1, .6); f.brow(1, 4.5, 0, bow=3); f.muzzle(); f.nose(); f.open(f.m * .5, 5) if f.talks(.3) else f.o(2.4, 53, 2.4)
@face("singing", "karaoke, concerts, Mauerpark, birthday", lambda k: [note(k["p"], sd * (40 + 22 * u) + 3 * S(k["t"] * 6), 22 - 46 * u, min(1, 2.6 * (1 - u)) * k["a"], c) for sd, j, c in ((-1, 0, GOLD), (1, 1, (255, 140, 200)), (-1, 2, (130, 220, 255)), (1, 3, WHITE)) for u in [k["loop"](j, 4, .6)]], arms=(150, 50), tilt=-8, lean=-4)
def _(f): f.cheeks(.9, k=1.15); [f.shut(sd, True, 1.08) for sd in (-1, 1)]; f.brows(6 + S(f.t * 5), -4, bow=2.6); f.muzzle(.5); f.nose(-.5); f.open(max(.6 + .25 * S(f.t * 7), f.m), 9.5, .3, y=49.4)
