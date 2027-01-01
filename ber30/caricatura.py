"""Caricatures (1 Jan 2027, Gabriel: "millorar Moltisim com fas les caricatures"). Same call as figures.figure, so every drawn set can use them:
    figure(p, x, y, s, who(seed), pose="walk", view="side", t=t, face="smug")          or   figure(p, x, y, s, cast("oma"), ...)
(x, y) = floor under the feet (or the seat). s = 1 is ~390 px tall. What makes them caricatures: a head of one third of the body that turns (yaw) and nods (pitch), 8 head shapes, 7 noses, 20 hairstyles,
6 builds, hands that gesture, thick ink line + hard cartoon shade (the line of Bärli), 20 expressions that melt into each other.
face = one of EXPR, or (from, to, u) to morph between two. eyes: open | closed | happy | wide. Everything is decided by the seed; override any key of who()."""
import functools, math, random
import skia
from .common import clamp
from .toonkit import WHITE, YEL, SKINS, dark, inside, light, mix, poly, soft, spline
from .figures import POSES, SLEEVE, d2, taper, _samp

INK = (32, 24, 44)
SH, TH, SN, UA, FA = 96, 74, 70, 58, 54          # spine, thigh, shin, upper arm, forearm
smooth = lambda x: (lambda q: q * q * (3 - 2 * q))(clamp(x))
def lum(c): return .3 * c[0] + .59 * c[1] + .11 * c[2]
def grow(d, w):
    """The path made fatter by w on every side."""
    q = skia.Path(); skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=2 * w, StrokeJoin=skia.Paint.kRound_Join).getFillPath(d, q); return skia.Op(skia.Simplify(q) or q, skia.Simplify(d) or d, skia.PathOp.kUnion_PathOp) or q
def op(a, b, k): return skia.Op(a, b, getattr(skia.PathOp, "k%s_PathOp" % k)) or a
def rounded(d, k=11):
    """The same path with its corners rounded off (hair never ends in a square cut)."""
    q = skia.Path(); skia.Paint(PathEffect=skia.CornerPathEffect.Make(k)).getFillPath(skia.Simplify(d) or d, q); return q
def piece(p, d, c, w=4.4, sh=.20, dx=-7, dy=-5, hi=.16, out=INK):
    """One solid piece in the cartoon manner: ink contour, flat colour, one hard shadow on the far side of the light, one thin light edge."""
    if w: p.path(d, None, out, w * 2)
    p.c.drawPath(d, p.paint(c))
    with inside(p, d):
        q = skia.Path(d); q.offset(dx, dy); p.c.drawPath(op(d, q, "Difference"), p.paint(mix(dark(c, .9), c, 1 - sh) if sh else c)) if sh else None
        if hi: q = skia.Path(d); q.offset(-dx * .55, -dy * .55); p.c.drawPath(op(d, q, "Difference"), p.paint(light(c, .7), hi))

# ------------------------------------------------------------------ who
HEADS = dict(egg=(45, 47, 35, 17, 62), long=(38, 40, 34, 18, 74), square=(46, 48, 47, 30, 60), pear=(37, 50, 56, 33, 61), round=(51, 56, 47, 24, 55), heart=(52, 49, 29, 10, 62), bean=(42, 45, 41, 24, 68), potato=(47, 55, 52, 36, 57))          # temple, cheek, jaw, chin, half height
NOSES = ("bulb", "long", "hook", "button", "up", "wide", "pointy")
BUILD = dict(slim=(31, 20, 24, 0), avg=(41, 30, 31, 2), stocky=(47, 50, 44, 15), big=(54, 70, 56, 32), vee=(73, 40, 33, 2), pear=(33, 38, 54, 9))          # shoulder, waist, hip, belly
HAIR = [(42, 32, 40), (88, 54, 40), (156, 94, 50), (236, 190, 106), (30, 28, 42), (196, 78, 44), (122, 70, 60), (242, 230, 206)]
WILD = [(255, 92, 160), (70, 200, 190), (120, 90, 230), (150, 220, 80), (250, 120, 60)]
CLOTH = [(214, 62, 74), (42, 102, 170), (240, 176, 56), (40, 142, 112), (122, 78, 170), (236, 118, 66), (240, 232, 216), (44, 46, 66), (232, 112, 160), (88, 156, 190)]
F_ST = ["bob", "long", "bun", "pony", "curly", "afro", "wavy", "micro", "spacebuns", "braids", "mullet"]; M_ST = ["short", "fade", "curly", "buzz", "quiff", "topknot", "curtains", "mullet", "bald", "dreads", "comb"]
def who(seed, **k):
    """A person decided by the seed. Keys: skin hair style top cut sleeve bottom legs shoe boot tall wide beard tache lips glasses shades earring · head (HEADS) nose (NOSES) nose_s build (BUILD) brow (thickness) eye (size) lid (0 awake .. .5 sleepy by nature) ears wrinkles freckles age."""
    r = random.Random(seed * 131 + 5); fem = r.random() < .5; R_ = random.Random(seed * 77 + 9); wild = R_.random() < .16
    L = dict(skin=SKINS[r.randrange(6)], hair=HAIR[r.randrange(8)], style=r.choice(F_ST if fem else M_ST), top=CLOTH[r.randrange(10)], cut=r.choice(["tank", "crop", "dress", "jacket", "sequin", "shirt", "tee"] if fem else ["tee", "shirt", "jacket", "hoodie", "tank", "tee"]),
             legs=[(52, 74, 130), (40, 38, 54), (150, 122, 92), (82, 92, 118), (164, 170, 190)][r.randrange(5)], bottom=r.choice(["skirt", "wide", "slim", "shorts"] if fem else ["slim", "wide", "slim", "shorts"]), shoe=[(244, 242, 238), (44, 40, 54), (214, 62, 66), (240, 196, 76)][r.randrange(4)], heel=False, boot=R_.random() < .3,
             tall=.93 + .15 * r.random(), wide=1.0, beard=not fem and r.random() < .40, tache=not fem and R_.random() < .2, lips=(206, 62, 80) if fem and R_.random() < .7 else None, glasses=r.random() < .2, earring=fem or r.random() < .25, iris=(92, 60, 40),
             head=R_.choice(["egg", "heart", "round", "bean", "long", "egg"] if fem else list(HEADS)), nose=R_.choice(["button", "up", "long", "bulb", "pointy", "hook"] if fem else NOSES), nose_s=.85 + .5 * R_.random(), build=R_.choice(["slim", "avg", "pear", "slim", "stocky"] if fem else ["slim", "avg", "stocky", "big", "vee"]),
             brow=(.7 if fem else 1.0) + .5 * R_.random(), eye=(1.06 if fem else .92) + .18 * R_.random(), lid=R_.choice([0, 0, .08, .2, .3]), ears=.85 + .6 * R_.random(), leg=.84 + .34 * R_.random(), big=.94 + .16 * R_.random(), freckles=R_.random() < .2, wrinkles=False, fem=fem, seed=seed)
    if wild: L["hair"] = R_.choice(WILD)
    L.update(k); return L
CAST = dict(
    bouncer=dict(leg=.92, big=.86, post=-5, seed=3, head="square", nose="wide", nose_s=1.25, build="vee", style="bald", beard=True, hair=(44, 34, 40), cut="coat", top=(36, 36, 52), bottom="slim", legs=(40, 40, 56), boot=True, shoe=(38, 34, 46), brow=1.6, eye=.72, lid=.35, tall=1.1, earring=True, fem=False, lips=None, glasses=False, skin=(214, 160, 122)),
    raver=dict(leg=1.22, big=1.0, post=-7, seed=7, head="heart", nose="pointy", build="slim", style="micro", hair=(38, 32, 46), cut="crop", top=(40, 38, 54), bottom="shorts", legs=(44, 42, 60), boot=True, shoe=(38, 34, 46), lips=(150, 40, 80), eye=1.12, lid=.25, earring=True, fem=True, beard=False, shades=False, skin=(250, 216, 190)),
    oma=dict(leg=.72, big=1.14, post=17, seed=11, head="pear", nose="bulb", nose_s=1.2, build="pear", style="perm", hair=(232, 226, 240), cut="coat", top=(178, 92, 132), bottom="skirt", legs=(110, 92, 130), shoe=(110, 70, 60), glasses=True, wrinkles=True, eye=.9, lid=.15, tall=.80, lips=(200, 70, 90), fem=True, beard=False, earring=True, skin=(246, 206, 180)),
    spaeti=dict(leg=.74, big=1.05, post=-7, seed=15, head="potato", nose="hook", nose_s=1.35, build="big", style="comb", hair=(46, 38, 46), tache=True, beard=False, cut="knit", top=(74, 140, 110), bottom="slim", legs=(80, 84, 108), brow=1.7, eye=.9, lid=.2, tall=.95, fem=False, lips=None, glasses=False, skin=(206, 150, 108)),
    hipster=dict(leg=1.34, big=.94, post=9, seed=19, head="long", nose="long", nose_s=1.1, build="slim", style="topknot", hair=(150, 86, 46), beard=True, tache=True, cut="shirt", top=(196, 92, 60), bottom="slim", legs=(70, 84, 120), ankle=True, glasses=True, brow=1.1, lid=.25, tall=1.08, fem=False, lips=None, skin=(252, 214, 184)),
    punk=dict(leg=1.24, big=1.0, post=8, seed=23, head="bean", nose="up", build="slim", style="mohawk", hair=(255, 84, 150), cut="vest", top=(48, 46, 66), under=(226, 60, 70), bottom="slim", legs=(190, 60, 70), boot=True, shoe=(36, 32, 44), brow=1.2, earring=True, lid=.12, fem=False, beard=False, lips=None, skin=(250, 210, 186), glasses=False),
    student=dict(leg=.9, big=1.12, post=8, seed=27, head="round", nose="button", build="avg", style="curly", hair=(84, 50, 40), cut="hoodie", top=(250, 176, 60), bottom="wide", legs=(70, 96, 150), eye=1.15, lid=0, fem=True, beard=False, glasses=True, freckles=True, lips=None, skin=(170, 112, 76)),
    boss=dict(leg=.82, big=1.08, post=-9, seed=31, head="pear", nose="pointy", nose_s=1.2, build="stocky", style="comb", hair=(150, 140, 146), cut="jacket", top=(58, 72, 112), tie=(214, 58, 70), bottom="slim", legs=(50, 62, 98), shoe=(70, 46, 40), brow=1.3, eye=.8, lid=.2, wrinkles=True, fem=False, beard=False, lips=None, glasses=False, skin=(246, 196, 166)),
    inspector=dict(leg=1.2, big=1.0, post=-4, seed=35, head="long", nose="long", nose_s=1.3, build="avg", style="short", hair=(120, 110, 110), tache=True, cut="jacket", top=(66, 78, 108), bottom="slim", legs=(50, 56, 80), hat="cap", hatc=(50, 58, 88), brow=1.4, eye=.8, lid=.3, fem=False, beard=False, lips=None, glasses=False, skin=(244, 200, 172)),
    dj=dict(leg=1.0, big=1.06, post=6, seed=39, head="egg", nose="wide", build="avg", style="dreads", hair=(40, 30, 40), cut="tee", top=(240, 90, 120), phones=True, brow=1.0, lid=.3, fem=False, beard=True, lips=None, bottom="wide", legs=(50, 46, 70), skin=(124, 80, 56), glasses=False),
    tourist=dict(leg=.86, big=1.08, post=-8, seed=43, head="round", nose="bulb", nose_s=1.2, build="stocky", style="short", hair=(214, 164, 90), cut="shirt", top=(60, 180, 200), bottom="shorts", legs=(216, 196, 150), hat="bucket", hatc=(250, 230, 180), lid=0, eye=1.1, fem=False, beard=False, lips=None, skin=(255, 196, 170), bag=(230, 110, 70), glasses=False),
    wg=dict(leg=1.05, big=1.05, post=6, seed=47, head="heart", nose="hook", nose_s=.9, build="slim", style="bun", hair=(196, 78, 44), cut="knit", top=(120, 150, 90), bottom="wide", legs=(150, 110, 80), glasses=True, lid=.28, brow=.9, fem=True, beard=False, lips=None, freckles=True, skin=(255, 220, 196)),
    opa=dict(leg=1.1, big=1.04, post=12, seed=51, head="long", nose="bulb", nose_s=1.35, build="slim", style="pony", hair=(236, 236, 242), beard=True, tache=True, cut="vest", top=(72, 104, 160), under=(44, 42, 58), bottom="slim", legs=(50, 52, 74), boot=True, shoe=(110, 66, 44), shades=True, wrinkles=True, brow=1.5, fem=False, lips=None, earring=True, glasses=False, skin=(246, 196, 166)),
    amt=dict(leg=.8, big=1.1, post=14, seed=55, head="pear", nose="pointy", nose_s=1.3, build="pear", style="bob", hair=(176, 92, 74), cut="knit", top=(128, 142, 116), bottom="skirt", legs=(96, 88, 110), shoe=(96, 74, 64), glasses=True, lid=.46, eye=.86, brow=.9, tall=.92, wrinkles=True, fem=True, beard=False, lips=(190, 84, 90), earring=True, skin=(250, 214, 190)),
    kurier=dict(leg=1.18, big=.98, post=16, seed=59, head="egg", nose="hook", nose_s=1.0, build="slim", style="short", hair=(40, 32, 40), hat="helm", hatc=(250, 246, 236), cut="jacket", top=(255, 126, 50), bottom="shorts", legs=(44, 42, 60), lid=.1, eye=1.1, fem=False, beard=True, lips=None, earring=False, boot=False, glasses=False, motxilla=(70, 190, 170), caixa=True, skin=(170, 112, 76)),
    backer=dict(leg=.76, big=1.1, post=-5, seed=63, head="round", nose="button", nose_s=1.2, build="stocky", style="bun", hair=(226, 180, 96), hat="tuch", hatc=(214, 62, 84), cut="shirt", top=(250, 246, 240), bottom="skirt", legs=(214, 62, 84), shoe=(244, 242, 238), brow=1.1, tall=.9, fem=True, beard=False, lips=(206, 62, 80), freckles=True, glasses=False, earring=True, skin=(255, 214, 190)),
    gruender=dict(leg=1.14, big=.96, post=-6, seed=67, head="heart", nose="up", build="avg", style="quiff", hair=(110, 70, 48), cut="jacket", top=(40, 62, 84), under=(222, 230, 240), bottom="slim", legs=(196, 176, 140), ankle=True, shoe=(250, 250, 250), lid=0, eye=1.14, fem=False, beard=False, tache=False, lips=None, earring=False, boot=False, glasses=True, skin=(252, 212, 184)),
    neu=dict(leg=.96, big=1.14, post=17, seed=71, head="egg", nose="button", build="slim", style="braids", hair=(44, 32, 40), cut="hoodie", top=(90, 190, 170), bottom="wide", legs=(84, 104, 160), lid=0, eye=1.24, fem=True, beard=False, lips=None, boot=False, glasses=False, motxilla=(236, 80, 90), skin=(206, 150, 110)),
    kellner=dict(leg=1.2, big=.98, post=-12, seed=75, head="long", nose="hook", nose_s=1.35, build="slim", style="comb", hair=(36, 30, 38), tache=True, cut="jacket", top=(40, 36, 50), under=(250, 248, 244), bottom="slim", legs=(36, 34, 46), shoe=(30, 28, 36), lid=.5, brow=1.5, fem=False, beard=False, lips=None, earring=False, boot=False, glasses=False, skin=(248, 206, 178)),
    gaertnerin=dict(leg=.9, big=1.06, post=6, seed=79, head="bean", nose="long", nose_s=1.1, build="pear", style="long", hair=(206, 200, 210), hat="bucket", hatc=(226, 190, 110), cut="tee", top=(250, 196, 70), bottom="wide", legs=(92, 140, 96), boot=True, shoe=(70, 130, 100), wrinkles=True, fem=True, beard=False, lips=None, glasses=False, earring=True, skin=(240, 188, 152)))
def cast(name, **k): d = dict(dict(freckles=False, shades=False), **CAST[name]); return who(d.pop("seed"), **dict(d, **k))

# ------------------------------------------------------------------ expressions
# brow: up (+) in px, tilt (+ = angry, inner end down), asym (one brow up) · top, bot = how far each lid covers the eye 0..1 · pup = pupil size · mouth: curve (-1 sad .. 1), open 0..1, width, teeth 0 none 1 top 2 clenched, skew (-1..1)
_E = lambda brow=0, tilt=0, asym=0, top=.12, bot=0, pup=1, curve=.5, open=0, width=1, teeth=0, skew=0, cheek=0, tongue=0: dict(brow=brow, tilt=tilt, asym=asym, top=top, bot=bot, pup=pup, curve=curve, open=open, width=width, teeth=teeth, skew=skew, cheek=cheek, tongue=tongue)
EXPR = dict(smile=_E(2, -.1, 0, .12, .10, 1, .75, 0, 1.05, cheek=.4), open=_E(4, -.1, 0, .08, .08, 1, .8, .45, 1.05, 1, cheek=.4), flat=_E(0, .05, .1, .24, .06, 1, 0, 0, .8), sad=_E(3, -.9, 0, .30, 0, 1.1, -.9, 0, .8), o=_E(10, -.25, 0, 0, 0, .8, 0, .5, .45),
    kiss=_E(3, -.2, .3, .3, .1, 1, 0, .12, .26), snore=_E(-1, -.2, 0, 1, 0, 1, 0, .42, .5), laugh=_E(9, -.3, 0, .9, .6, 1, 1, .95, 1.25, 1, cheek=1, tongue=1), angry=_E(-5, 1.0, 0, .26, .16, .8, -.8, .30, 1.0, 2), smug=_E(2, .25, .9, .46, .18, 1, .55, 0, .95, 0, .9, cheek=.3), worried=_E(6, -.95, 0, .04, 0, .75, -.45, .18, .85, 2),
    shock=_E(15, -.3, 0, -.06, 0, .55, -.15, .9, .7), disgust=_E(-2, .55, .6, .34, .34, .9, -.65, .2, .9, 1, -.8, tongue=1), bored=_E(-1, 0, 0, .56, .04, 1, -.25, 0, .9, 0, .25), scream=_E(12, -.7, 0, -.05, 0, .45, -.35, 1.2, .9, 1, tongue=1), love=_E(7, -.4, 0, .05, .2, 1.35, .9, .25, .9, 1, cheek=1), yum=_E(5, -.2, .2, .85, .5, 1, .9, .18, .9, 0, .4, cheek=.9, tongue=2),
    suspicious=_E(-3, .5, 1.0, .5, .3, .85, -.25, 0, .7, 0, -.7), tired=_E(-1, -.35, 0, .62, .10, .95, -.35, 0, .75), cry=_E(5, -1, 0, .34, .2, 1.2, -1, .55, 1.0, 1), grin=_E(3, .1, .3, .2, .25, 1, 1, .34, 1.25, 2, cheek=.6))
def expr(f):
    if isinstance(f, tuple):          # (before, after, 0..1): a blink in the middle and a small overshoot, as in hand-drawn animation (idea shared by Bcnin30's cares.py)
        a, b, w = expr(f[0]), expr(f[1]), clamp(f[2]); u = smooth(w) + .22 * math.sin(math.pi * clamp((w - .45) / .55)) * (w > .45); o = {k: a[k] + (b[k] - a[k]) * u if k not in ("teeth", "tongue") else (b if w > .5 else a)[k] for k in a}; o["open"] = max(0, o["open"]); z = math.sin(math.pi * clamp(w / .6)) if w < .6 else 0; o["top"] = max(o["top"], .95 * z); return o
    return f if isinstance(f, dict) else EXPR.get(f, EXPR["smile"])
def canvi(t, at, a, b, d=.24):
    """Face that changes from a to b at second `at`: face=canvi(lt, 2.0, "smile", "shock")."""
    return a if t <= at else b if t >= at + d else (a, b, (t - at) / d)
GEST = dict(hands_up="open", twirl="open", point="point", phone="hold", drink="hold", talk="open", walk="fist", groove="fist", drum="fist", pole="hold", jump="open", hug="open")
LIVELY = ("groove", "hipshake", "hands_up", "twirl", "jump", "fork", "walk", "drum")

# ------------------------------------------------------------------ skeleton
def bones(L, P, view):
    side, q = view == "side", view == "q"; sw, _, hw, belly = BUILD[L["build"]]; w = L["wide"]; hs = 5 if side else hw * .36 if q else hw * .46; ss = 5 if side else sw * .78 if q else sw - 9; J = {}; TH_, SN_ = TH * L.get("leg", 1), SN * L.get("leg", 1); SH_ = SH
    le = P.get("lean", 0); ux, uy = math.sin(math.radians(le)), -math.cos(math.radians(le)); J["neck"] = (ux * SH, uy * SH); nx, ny = -uy, ux
    for k, sd in (("n", 1), ("f", -1)):
        hx = sd * hs * w; a, b = P.get("l" + k, (4 * sd, 0)); m, e = d2(a, TH_), d2(b, SN_); J["h" + k] = (hx, 2); J["k" + k] = (hx + m[0], 2 + m[1]); J["a" + k] = (hx + m[0] + e[0], 2 + m[1] + e[1])
        sx = sd * ss * w; o = 14; S = (J["neck"][0] + nx * sx - ux * o, J["neck"][1] + ny * sx - uy * o); a, b = P.get("a" + k, (6 * sd, 10)); m, e = d2(a, UA), d2(b, FA); J["s" + k] = S; J["e" + k] = (S[0] + m[0], S[1] + m[1]); J["w" + k] = (S[0] + m[0] + e[0], S[1] + m[1] + e[1]); J["ang" + k] = b
    hd = le * .45 + P.get("head", 0) * .8; J["ha"] = hd; H = HEADS[L["head"]][4]; vx, vy = math.sin(math.radians(hd)), -math.cos(math.radians(hd)); z = (H - 2) * L.get("big", 1) + 6 * (L["build"] not in ("big", "vee")); J["head"] = (J["neck"][0] + vx * z + (6 if side else 0), J["neck"][1] + vy * z); return J
def facing(P):
    P = dict(P)
    for k, sd in (("an", 1), ("af", -1), ("ln", 1), ("lf", -1)):
        if k in P and sd * sum(P[k]) < 0: P[k] = tuple(-a for a in P[k])
    for k, sd in (("an", 1), ("af", -1)):          # arms leave the body, they don't stick to it
        if k in P: a, b = P[k]; P[k] = (sd * max(abs(a), 14) if abs(a) < 40 else a, b)
    return P

YAW = dict(front=0, q=34, side=64, back=180)
def figure(p, x, y, s=1.0, L=None, pose="stand", view="side", t=0.0, k=0.0, flip=False, face="smile", eyes="open", look=0.0, talk=0.0, hold=None, hold_f=None, arms_back=False, extra=None, yaw=None, pitch=0.0, lookv=0.0, gest=None, **over):
    """See figures.figure. New: yaw (degrees the head turns away from us, default by view), pitch (-1 up .. 1 down), look / lookv = where the pupils go, gest = hand shape: open fist point hold relax peace up (or a pair near, far)."""
    L = L if isinstance(L, dict) else who(L or 0); L = dict(who(L.get("seed", 0)), **L); L = dict(L, **over) if over else L; P = dict(POSES(pose, t, k)) if isinstance(pose, str) else dict(pose); name = pose if isinstance(pose, str) else ""; post = L.get("post", 0)
    if post and name in ("stand", "walk", "talk", "drink", "phone", "tired", ""): P["lean"] = P.get("lean", 0) + post * (1 if view in ("side", "q") else .35); P["head"] = P.get("head", 0) - post * .8
    if name == "stand": P["ln"] = (P.get("ln", (4, 0))[0] + 5, P.get("ln", (4, 0))[1]); P["an"] = (P.get("an", (0, 0))[0] - 4, P.get("an", (0, 0))[1] + 12)          # weight on one leg, elbows never locked
    P = facing(P) if view in ("front", "back") else P; J = bones(L, P, view); sit = P.get("sit"); K = s * L["tall"]
    live = name in LIVELY; fr = view in ("front", "back"); back = view == "back"; sk, tp, lg, cut, bt = L["skin"], L["top"], L["legs"], L["cut"], L["bottom"]; sw_, wa_, hw_, belly = (z * L["wide"] for z in BUILD[L["build"]])
    sole = 20 + (10 if L.get("boot") or L.get("heel") else 0); low = 0 if sit else max(J["an"][1], J["af"][1]) + sole + P.get("up", 0); br = 1.3 * math.sin(t * 2.3 + k); J["head"] = (J["head"][0], J["head"][1] + br); lag = (6 * math.sin(t * 6.6 + k * 2.1 - .9) if live else 2 * math.sin(t * 1.7 + k)); g_ = gest if isinstance(gest, tuple) else (gest or GEST.get(name, "relax"),) * 2
    fat = 1.22 if L["build"] in ("big", "vee") else 1.1 if L["build"] == "stocky" else 1.0
    with p.at(x, y, K, sx=-1 if flip else 1):
        p.c.translate(0, -low); far = (lambda c: dark(c, .18)) if not fr else (lambda c: c)
        def shoe(a, k_, ang):
            c = far(L["shoe"]) if k_ == "f" else L["shoe"]; r = 0 if sit or P.get("flat") else clamp((-ang - 7) / 53) * 58; bo = L.get("boot"); S_ = 1.18
            with p.at(a[0], a[1], S_, rot=r, sx=(1 if k_ == "n" or not fr else -1)):
                if L.get("bare"): piece(p, spline([(-13, -8), (8, -8), (26, 2), (42, 7), (42, 15), (-12, 15), (-16, 4)], True), far(sk) if k_ == "f" else sk, 3.6); return
                if fr:
                    if bo: piece(p, soft([(-15, -26), (15, -26), (18, 8), (-16, 8)], 5), c, 3.8)
                    piece(p, spline([(-15, 4), (-12, -9), (2, -12), (17, -7), (22, 6), (20, 13), (-15, 13)], True), c, 3.8); piece(p, soft([(-17, 8), (24, 8), (24, 24 if bo else 17), (-17, 24 if bo else 17)], 4), (250, 248, 244) if not bo else dark(c, .3), 3.6, .1); [p.line([(-3, -4 + 5 * z), (9, -5 + 5 * z)], light(c, .6) if lum(c) < 150 else dark(c, .5), 2.6) for z in range(2)]; return
                if L.get("heel"): piece(p, spline([(-12, -10), (7, -8), (28, 14), (46, 21), (42, 27), (18, 25), (-2, 10), (-11, 12)], True), c, 3.6); p.poly([(-12, 6), (-5, 8), (-8, 27), (-13, 27)], c, INK, 3); return
                if bo: piece(p, soft([(-17, -34), (13, -34), (15, 6), (-17, 6)], 5), c, 3.8); [p.line([(3, -26 + 8 * z), (14, -27 + 8 * z)], (250, 220, 120), 2.6) for z in range(4)]
                piece(p, spline([(-17, -6), (-12, -14), (10, -13), (24, -4), (42, 0), (48, 10), (-16, 11)], True), c, 3.8); piece(p, soft([(-20, 7), (50, 7), (49, 25 if bo else 17), (-20, 25 if bo else 17)], 4), (250, 248, 244) if not bo else dark(c, .35), 3.6, .1)
                [p.line([(8 + 7 * z, -11 + 5 * z), (15 + 7 * z, -15 + 5 * z)], light(c, .7) if lum(c) < 160 else dark(c, .5), 2.8) for z in range(3)] if not bo else [p.line([(-14 + 10 * z, 24), (-14 + 10 * z, 18)], INK, 2.4) for z in range(7)]
        def leg(k_):
            h, kn, a = J["h" + k_], J["k" + k_], J["a" + k_]; c = far(lg) if k_ == "f" else lg; skn = far(sk) if k_ == "f" else sk; f_ = fat * (1.12 if L["build"] in ("pear", "big") else 1); ang = P.get("l" + k_, (0, 0))[1]; bare = bt in ("skirt", "shorts", "dress") or cut == "dress"
            if bare or bt == "slim" and L.get("ankle"): piece(p, taper([h, kn, a], (40 * f_, 31 * f_, 24 * f_, 27 * f_, 17)), skn, 4, dx=-6, dy=0)
            if bare and not L.get("bare"): p.c.save(); q = taper([((kn[0] + a[0]) / 2 * .4 + a[0] * .6, (kn[1] + a[1]) / 2 * .4 + a[1] * .6), a], (23 * f_, 20)); piece(p, q, (246, 244, 240) if not L.get("fem") or L["seed"] % 2 else (60, 54, 74), 3.6, dx=-5, dy=0); p.c.restore()
            shoe(a, k_, ang)
            if bt == "wide" and cut != "dress": m = ((kn[0] + a[0]) / 2, (kn[1] + a[1]) / 2); piece(p, taper([h, kn, m, (a[0], a[1] + 2)], (48 * f_, 44 * f_, 46 * f_, 52 * f_, 56 * f_), end=False), c, 4.4, dx=-8, dy=-2)
            elif bt == "slim" and cut != "dress": e_ = (a[0], a[1] - (16 if L.get("ankle") else 2)); piece(p, taper([h, kn, e_], (46 * f_, 38 * f_, 32 * f_, 30 * f_, 24 * f_), end=False), c, 4.4, dx=-7, dy=-1); n = d2(ang + 90, 13 * f_); p.line([(e_[0] - n[0], e_[1] - n[1] - 3), (e_[0] + n[0], e_[1] + n[1] - 3)], light(c, .35), 6)
            elif bt == "shorts" and cut != "dress": u = .78; m = (h[0] + (kn[0] - h[0]) * u, h[1] + (kn[1] - h[1]) * u); piece(p, taper([h, m], (50 * f_, 56 * f_), end=False), c, 4.4)
            if bt in ("slim", "wide") and cut != "dress": [p.curve([(kn[0] - 12 + 3 * z, kn[1] - 4 + 9 * z), (kn[0], kn[1] + 2 + 9 * z), (kn[0] + 11 - 2 * z, kn[1] - 3 + 9 * z)], None, dark(c, .55), 2.8, .7) for z in range(2)]
        def hand(hx, hy, b, c, k_, kind):
            with p.at(hx, hy, 1.22 * (1.1 if fat > 1.1 else 1), rot=-b, sx=(1 if k_ == "n" else -1)):
                cap = lambda a, e, w=8.4: piece(p, taper([a, e], (w, w * .94)), c, 3.0, .0, hi=0)
                if kind == "fist": piece(p, soft([(-12, -5), (11, -6), (14, 8), (9, 19), (-9, 19), (-14, 8)], 6), c, 3.4); [p.curve([(-8 + 6 * z, 10), (-8 + 6 * z, 18)], None, INK, 2.2, .7) for z in range(1, 3)]; cap((9, 1), (1, 9), 8)
                elif kind == "open": [cap((-7 + 5 * z, 9), (-15 + 10 * z, 29 - 2 * abs(z - 1.5)), 8) for z in range(4)]; piece(p, soft([(-12, -6), (11, -6), (12, 12), (-11, 13)], 6), c, 3.2, .1, hi=0); [p.c.drawCircle(-7 + 5 * z, 11, 3.4, p.paint(c)) for z in range(4)]; cap((9, 0), (22, 8), 8.6)
                elif kind == "point": cap((5, 8), (8, 34), 8.4); piece(p, soft([(-12, -5), (11, -6), (12, 9), (7, 18), (-9, 18), (-13, 8)], 6), c, 3.4); [p.curve([(-7 + 6 * z, 10), (-7 + 6 * z, 17)], None, INK, 2.2, .7) for z in range(2)]; cap((9, 0), (17, 9), 8)
                elif kind == "peace": cap((-4, 8), (-10, 33), 8); cap((4, 8), (11, 33), 8); piece(p, soft([(-12, -5), (11, -6), (12, 9), (7, 16), (-9, 16), (-13, 8)], 6), c, 3.4); cap((10, 2), (0, 10), 8)
                elif kind == "up": piece(p, soft([(-12, -5), (11, -6), (13, 8), (9, 18), (-9, 18), (-13, 8)], 6), c, 3.4); cap((9, 2), (25, -8), 9)
                elif kind == "hold": piece(p, soft([(-12, -6), (11, -6), (13, 8), (8, 20), (-8, 20), (-13, 8)], 6), c, 3.4); [cap((9, 2 + 6 * z), (-3, 4 + 6 * z), 7) for z in range(3)]
                else: piece(p, spline([(-11, -7), (11, -7), (14, 8), (10, 24), (0, 28), (-10, 23), (-13, 8)], True), c, 3.4); [p.curve([(-4 + 7 * z, 14), (-4 + 6.5 * z, 24)], None, INK, 2.2, .7) for z in range(2)]; cap((10, -1), (17, 12), 8)
        def arm(k_, holder):
            S, E, W_ = J["s" + k_], J["e" + k_], J["w" + k_]; b = J["ang" + k_]; f = k_ == "f" and not fr; skn = far(sk) if f else sk; c = far(tp) if f else tp; q = L.get("sleeve", SLEEVE.get(cut, 0 if cut in ("mesh", "harness") else 1)); hx, hy = W_[0] + d2(b, 7)[0], W_[1] + d2(b, 7)[1]; w = fat
            if q < 1:
                piece(p, taper([S, E, W_], (26 * w, 23 * w, 18 * w, 20 * w, 14 * w)), skn, 4, dx=-5, dy=-2); hand(hx, hy, b, skn, k_, g_[0] if k_ == "n" else g_[1])
                if cut == "mesh": n_ = 7; [p.line([(a[0] + sd * 9, a[1] - 8), (a[0] - sd * 9, a[1] + 8)], tp, 2.6, .9) for z in range(n_) for a in [(E[0] + (S[0] - E[0]) * (1 - z / n_ * 2) if z < n_ / 2 else E[0] + (W_[0] - E[0]) * (z / n_ * 2 - 1), E[1] + (S[1] - E[1]) * (1 - z / n_ * 2) if z < n_ / 2 else E[1] + (W_[1] - E[1]) * (z / n_ * 2 - 1))] for sd in (-1, 1)]
                if cut not in ("tank", "crop", "dress") and q > 0: g = min(1, q * 1.5); m = (S[0] + (E[0] - S[0]) * g, S[1] + (E[1] - S[1]) * g); piece(p, taper([S, m], (38 * w, 41 * w), end=False), c, 4.2, dx=-6, dy=-3)
                else: p.c.drawCircle(S[0], S[1], 10 * w, p.paint(skn))
            else:
                hand(hx, hy, b, skn, k_, g_[0] if k_ == "n" else g_[1]); u = (45 if cut in ("puffer",) else 37 if cut in ("coat", "hoodie", "knit") else 33) * w; e_ = (W_[0] - d2(b, 2)[0], W_[1] - d2(b, 2)[1]); piece(p, taper([S, E, e_], (u, u * .94, u * .84, u * .86, u * .80), end=False), c, 4.2, dx=-7, dy=-3); n = d2(b + 90, u * .36); m = (e_[0] - d2(b, 5)[0], e_[1] - d2(b, 5)[1]); p.line([(m[0] - n[0], m[1] - n[1]), (m[0] + n[0], m[1] + n[1])], dark(c, .42), 4)
                [p.curve([(E[0] - 9, E[1] - 6 + 8 * z), (E[0] + 1, E[1] - 1 + 8 * z), (E[0] + 10, E[1] - 7 + 8 * z)], None, dark(c, .5), 2.6, .7) for z in range(2)]
                if cut == "puffer": [p.curve([tuple((S if z < 3 else E)[i] + ((E if z < 3 else e_)[i] - (S if z < 3 else E)[i]) * ((z % 3 + .7) / 3) + o * d2((J["ang" + k_]) + 90, u * .46)[i] for i in (0, 1)) for o in (-1, 1)], None, dark(c, .45), 3.4) for z in range(6)]
            if L.get("band") and q < 1: n = d2(b + 90, 9); m = (W_[0] - d2(b, 8)[0], W_[1] - d2(b, 8)[1]); p.line([(m[0] - n[0], m[1] - n[1]), (m[0] + n[0], m[1] + n[1])], L["band"], 7)
            if holder: holder(p, hx + d2(b, 12)[0], hy + d2(b, 12)[1], b)
        side, q_ = view == "side", view == "q"; qf = .90 if q_ else 1
        def profile(hem=10, loose=0.0):
            """The trunk as a closed path in the leaning frame."""
            sh, wa, hi = sw_ * qf + loose * 3, (wa_ + loose * 9) * qf, (hw_ + loose * 7) * qf
            if side: f_ = 20 + sw_ * .10; b_ = 15 + wa_ * .14; return spline([(-12, -SH), (10, -SH), (f_ + 2, -SH + 26), (b_ + 6 + belly + loose * 6, -40 + belly * .5), (b_ + 4 + belly * .7 + loose * 7, hem - 8), (b_ + belly * .4 + loose * 6, hem), (-20 - hw_ * .12 - loose * 5, hem), (-22 - hw_ * .16 - loose * 5, hem - 12), (-17 - loose * 5, -46), (-25 - sw_ * .08 - loose * 2, -SH + 26)], True)
            a = 6 if q_ else 0; return spline([(-15, -SH), (15 + a, -SH), (sh * .72 + a, -SH + 5), (sh, -SH + 24), (wa + belly * (.35 if q_ else .12), -42), (hi + belly * (.3 if q_ else 0), hem - 10), (hi * .96, hem), (-hi * .96, hem), (-hi, hem - 10), (-wa, -42), (-sh, -SH + 24), (-sh * .72, -SH + 5)], True)
        def torso():
            le = P.get("lean", 0); loose = {"hoodie": .7, "knit": .6, "puffer": 1.3, "coat": .8, "jacket": .4, "tee": .35, "shirt": .3, "vest": .5}.get(cut, 0); cr = cut == "crop"; zf = 14 if side else 7 if q_ else 0
            with p.at(0, 0, 1, rot=le):
                if cut in ("crop", "tank", "dress"): piece(p, profile(6), sk, 4.2, dx=-8, dy=-3)
                if cut in ("mesh", "harness"):
                    D = profile(6); piece(p, D, sk, 4.2, dx=-8, dy=-3)
                    with inside(p, D):
                        if cut == "mesh": [(p.line([(-120 + 15 * z, -SH), (-20 + 15 * z, 20)], tp, 2.8, .9), p.line([(120 - 15 * z, -SH), (20 - 15 * z, 20)], tp, 2.8, .9)) for z in range(-4, 14)]; back or p.path(spline([(-70, -SH + 24), (zf, -SH + 34), (70, -SH + 24), (70, -SH + 60), (zf, -SH + 66), (-70, -SH + 60)], True), tp, INK, 3.6)
                        else: q = tp if lum(tp) < 120 else (30, 26, 38); c_ = (zf, -SH + 48); [(p.line([(zf + sd * 44, -SH + 4), c_], q, 12), p.line([(zf + sd * 74, -SH + 72), c_], q, 12)) for sd in (-1, 1)]; p.ell(*c_, 11, None, None, (228, 228, 238), 5.5); p.ell(zf, -14, 3, 4.5, dark(sk, .6), None)
                    return
                hem = {"hoodie": 16, "knit": 14, "puffer": 14, "jacket": 20, "vest": 12, "tee": 14, "shirt": 15, "sequin": 8, "coat": 24}.get(cut, 8)
                if cut in ("crop", "tank", "dress"):
                    B = op(profile(6, .12), (lambda y1: spline([(-90, -SH + 20), (-26, -SH + 24), (zf, -SH + (42 if not back else 26)), (26 + zf, -SH + 24), (90, -SH + 20), (90, y1), (-90, y1)], True))(-34 if cr else 30), "Intersect"); [p.line([(sd * 21 + zf * .6, -SH + 30), (sd * 18 + zf * .6, -SH - 1)], INK, 14) for sd in (-1, 1)]; [p.line([(sd * 21 + zf * .6, -SH + 32), (sd * 18 + zf * .6, -SH + 1)], tp, 7) for sd in (-1, 1)]; piece(p, B, tp, 4, dx=-8, dy=-3)
                    if cr and not back: p.ell(zf * 1.3, -14, 2.8, 4.5, dark(sk, .6), None); p.curve([(zf - 14, -26), (zf - 10, -20)], None, dark(sk, .5), 2.6, .6)
                    return
                D = profile(hem, loose)
                if cut == "coat": a = sw_ * qf if not side else 26; z_ = 50; D = op(D, spline([(-a * .8, -40), (a * .8 + belly * .6, -40), (a * 1.08 + belly * .7 + lag, z_), (lag, z_ + 7), (-a * 1.08 + lag, z_)], True), "Union") if not sit else D
                if L.get("motxilla") and not fr:          # a rucksack (neu) or a delivery box (kurier) on the back
                    c = L["motxilla"]; x1 = -sw_ * .35; bx = L.get("caixa"); wd = 74 if bx else 66; y0, y1 = -SH - (40 if bx else 26) + lag * .3, -SH + (62 if bx else 92)
                    piece(p, soft([(x1 - wd, y0), (x1 + 8, y0), (x1 + 10, y1), (x1 - wd, y1)], 5 if bx else 20), c, 4.6, dx=-9, dy=-4); p.line([(x1 - wd + 4, y0 + 24), (x1 + 4, y0 + 24)], dark(c, .4), 4)
                    if bx: p.rr(x1 - wd + 14, y0 + 40, x1 - 12, y0 + 58, 3, (250, 246, 236), None)
                    else: piece(p, soft([(x1 - wd - 8, y0 - 24), (x1 + 6, y0 - 24), (x1 + 6, y0 + 2), (x1 - wd - 8, y0 + 2)], 12), (90, 130, 200), 4); [p.line([(x1 - q, y0 - 24), (x1 - q, y0 + 4)], INK, 4) for q in (14, 50)]; piece(p, soft([(x1 - wd + 8, y0 + 54), (x1 - 16, y0 + 54), (x1 - 16, y1 - 8), (x1 - wd + 8, y1 - 8)], 9), light(c, .14), 3.8)
                    p.curve([(x1 + 4, y0 + 12), (x1 + 26, -SH - 6), (4, -SH + 6)], None, INK, 11)
                piece(p, D, tp, 4.4, dx=-9, dy=-3)
                with inside(p, D):
                    sp = L["seed"]; r = random.Random(sp); c2 = light(tp, .6) if lum(tp) < 170 else dark(tp, .35)
                    if cut == "sequin": [p.ell(-66 + 11 * i + 5 * (j % 2), -SH + 4 + 10 * j, 5.2, None, mix(dark(tp, .35), WHITE, clamp(.3 + .8 * math.sin(t * 5 + i * 1.7 + j * 2.3))), None) for j in range(12) for i in range(13)]
                    if cut == "shirt":
                        pt = sp % 4
                        if pt == 0: [(p.ell(-60 + 24 * i + 12 * (j % 2), -SH + 14 + 23 * j, 9, 5, c2, None), p.ell(-60 + 24 * i + 12 * (j % 2), -SH + 14 + 23 * j, 5, 9, c2, None), p.ell(-60 + 24 * i + 12 * (j % 2), -SH + 14 + 23 * j, 3.2, None, YEL, None)) for j in range(6) for i in range(6)]
                        elif pt == 1: [p.line([(-66 + 15 * i, -SH), (-66 + 15 * i, 30)], c2, 5) for i in range(10)]
                        elif pt == 2: [p.line([(-70, -SH + 10 + 20 * j), (70, -SH + 10 + 20 * j)], c2, 7, .8) for j in range(7)]; [p.line([(-60 + 22 * i, -SH), (-60 + 22 * i, 30)], dark(tp, .4), 5, .5) for i in range(7)]
                        else: [p.ell(-62 + 18 * i + 9 * (j % 2), -SH + 10 + 16 * j, 3.4, None, c2, None) for j in range(8) for i in range(8)]
                        not back and (p.line([(zf, -SH), (zf, 30)], INK, 3.2), [p.ell(zf - 6, -SH + 26 + 20 * j, 2.8, None, INK, None) for j in range(5)])
                    if cut == "tee" and not back:
                        pt = sp % 4; cx, cy = zf * 1.1, -SH + 46
                        if pt == 0: p.star(cx, cy, 18, c2)
                        elif pt == 1: p.text(cx, cy, ["BLN", "TECHNO", "JA!", "NEIN"][sp // 4 % 4], 30, c2, max_w=56)
                        elif pt == 2: [p.rr(-90, -SH + 18 + 22 * j, 90, -SH + 28 + 22 * j, 0, c2, None) for j in range(6)]
                        else: p.ell(cx, cy, 15, None, c2, None); p.curve([(cx - 7, cy + 2), (cx, cy + 8), (cx + 7, cy + 2)], None, tp, 3.4); [p.ell(cx + z * 5, cy - 4, 2.4, None, tp, None) for z in (-1, 1)]
                    if cut in ("jacket", "coat", "vest") and not back:
                        un = L.get("under", (244, 240, 232)); p.poly([(zf - 17, -SH - 6), (zf + 17, -SH - 6), (zf + 5, -SH + 54), (zf + 3, 80), (zf - 3, 80), (zf - 5, -SH + 54)], un, INK, 3.6)
                        if L.get("tie"): p.poly([(zf - 6, -SH + 2), (zf + 6, -SH + 2), (zf + 4, -SH + 12), (zf + 8, -SH + 46), (zf, -SH + 56), (zf - 8, -SH + 46), (zf - 4, -SH + 12)], L["tie"], INK, 3)
                        [p.poly([(zf + sd * 16, -SH - 6), (zf + sd * 32, -SH + 16), (zf + sd * 24, -SH + 22), (zf + sd * 26, -SH + 30), (zf + sd * 4, -SH + 58)], light(tp, .14), INK, 3.6) for sd in (-1, 1)]; [p.ell(zf + 9, -SH + 68 + 17 * j, 3.6, None, (250, 220, 130) if cut != "coat" else dark(tp, .5), INK, 2) for j in range(2)]
                        p.line([(zf + 20, -18), (zf + 36, -22)], dark(tp, .5), 4)
                    if cut == "vest": [p.star(-sw_ * .6 + 8 * j, -30 + 16 * j, 9, [(255, 210, 80), (90, 220, 210), (255, 100, 150)][j]) for j in range(3)]
                    if L.get("hiviz"): [p.rr(-90, y0, 90, y0 + 11, 0, (240, 244, 238), None) for y0 in (-SH + 42, -SH + 66)]
                    if cut == "puffer": [p.curve([(-90, -SH + 20 + 21 * j), (0, -SH + 29 + 21 * j), (90, -SH + 20 + 21 * j)], None, dark(tp, .45), 4.4) for j in range(6)]; not back and p.line([(zf, -SH), (zf, 30)], INK, 4)
                    if cut == "knit": [p.line([(-78 + 13 * i, -SH + 22 + 24 * j + (6 if i % 2 else -6)) for i in range(13)], c2, 5.5, .85) for j in (1, 2)]; p.line([(-90, hem - 9), (90, hem - 9)], dark(tp, .35), 4)
                    if cut == "hoodie" and not back: p.path(soft([(zf - 24, -26), (zf + 24, -26), (zf + 32, 4), (zf - 32, 4)], 8), dark(tp, .12), dark(tp, .5), 3.6)
                    if belly > 14 and cut not in ("puffer",): p.curve([(zf - 30, -6), (zf + 4, 5), (zf + 42, -8)], None, dark(tp, .5), 3.4, .7)
                if cut == "hoodie": piece(p, spline([(-30, -SH + 6), (-18, -SH - 9), (18, -SH - 9), (30, -SH + 6), (zf, -SH + (24 if not back else 42))], True), light(tp, .08), 4, dx=-4, dy=-5); not back and [(p.line([(zf + sd * 9, -SH + 18), (zf + sd * 11 + lag * .4, -SH + 44)], INK, 6), p.line([(zf + sd * 9, -SH + 18), (zf + sd * 11 + lag * .4, -SH + 43)], WHITE, 3)) for sd in (-1, 1)]
                elif cut == "puffer": piece(p, soft([(-24, -SH + 10), (-22, -SH - 14), (24, -SH - 14), (26, -SH + 10)], 8), light(tp, .1), 4)
                elif cut in ("knit",): piece(p, soft([(-19, -SH + 6), (-17, -SH - 11), (19, -SH - 11), (21, -SH + 6)], 6), light(tp, .1), 4)
                elif cut == "shirt" and not back: [piece(p, poly([(zf, -SH + 8), (zf + sd * 9, -SH - 9), (zf + sd * 27, -SH + 2), (zf + sd * 20, -SH + 20)]), light(tp, .22), 3.4, 0) for sd in (-1, 1)]
                elif cut in ("tee", "sequin"): p.path(spline([(-17 + zf * .4, -SH - 4), (17 + zf * .6, -SH - 4), (zf, -SH + 13)], True), dark(sk, .10), INK, 3.4)
                if L.get("scarf"): c = L["scarf"]; piece(p, soft([(zf + 4, -SH + 6), (zf + 28, -SH + 2), (zf + 32 + lag, -SH + 66), (zf + 8 + lag, -SH + 70)], 5), dark(c, .1), 4); piece(p, spline([(-30, -SH - 2), (zf, -SH + 8), (34, -SH - 2), (32, -SH + 18), (zf, -SH + 30), (-30, -SH + 18)], True), c, 4)
                L.get("motxilla") and not fr and (p.curve([(-6, -SH - 2), (8, -SH + 34), (-16, -SH + 74)], None, INK, 14), p.curve([(-6, -SH - 2), (8, -SH + 34), (-16, -SH + 74)], None, dark(L["motxilla"], .15), 8))
                if L.get("bag"): c = L["bag"]; p.line([(-sw_ * .6, -SH + 8), (hw_ * .9, -18)], INK, 12); p.line([(-sw_ * .6, -SH + 8), (hw_ * .9, -18)], c, 6); piece(p, soft([(6, -30), (50, -30), (52, 8), (4, 8)], 9), c, 4)
        def skirt():
            if bt not in ("skirt", "dress") and cut != "dress": return
            c = tp if cut == "dress" else lg; ln = L.get("long", .66); A, B = J["kn"], J["kf"]; hx = lambda q: (J["hn"][0] * (1 - ln) + q[0] * ln, 2 + (q[1] - 2) * ln); a, f = hx(A), hx(B); r, l = (a, f) if a[0] >= f[0] else (f, a); z = (hw_ if fr else hw_ * .86 if q_ else 25 + belly * .5)
            d = spline([(-z, -12), (z * .6, -14), (r[0] + 8, r[1] - 28), (r[0] + 16, r[1] + 20), (10, 24), (-z, 18)], True) if sit else spline([(-z, -16), (0, -19), (z, -16), (max(r[0] + 30, z + 16) + lag, r[1] - 2), (lag * .6 + (r[0] + l[0]) / 2, max(r[1], l[1]) + 11), (min(l[0] - 30, -z - 16) + lag, l[1] - 1)], True)
            piece(p, d, c, 4.4, dx=-9, dy=-3); [p.curve([(q * z * .5, -8), (q * z * .85 + lag * .5, 26), (q * z * 1.15 + lag, 52)], None, dark(c, .5), 3.2, .7) for q in (-.8, -.05, .65)] if not sit else None
        def hips(w_=4.2):
            c = tp if cut == "dress" else lg; z = (21 + belly * .3) if side else hw_ * qf
            with p.at(0, 0, 1, rot=P.get("lean", 0) * .5): piece(p, spline([(-z, -18), (z, -18), (z * 1.02, 6), (z * .62, 25), (-z * .62, 25), (-z * 1.02, 6)], True), c, w_, .20 if w_ else 0, dx=-8, dy=-2, hi=.16 if w_ else 0)
        yw = yaw if yaw is not None else YAW[view] + (3 * math.sin(t * .9 + k) if view != "back" else 0); HD = dict(p=p, J=J, L=L, yaw=yw, pitch=pitch + P.get("head", 0) / 60, t=t, face=face, eyes=eyes, look=look, lookv=lookv, talk=talk, k=k, lag=lag)
        # order
        if view != "back" and not (fr and not arms_back): arm("f", hold_f)
        if fr and arms_back: arm("n", hold)
        if back: arm("f", hold_f); arm("n", hold)
        head(layer_="behind", **HD); (hips(), leg("f"), leg("n"), hips(0)) if L.get("legs_on", True) else _half(p, max(hw_, wa_ * .96), tp if cut in ("coat", "dress") or bt in ("skirt", "dress") else lg, cut in ("coat", "dress") or bt in ("skirt", "dress")); skirt() if sit else None
        nk, hd = J["neck"], J["head"]; f_ = 1.5 if L["build"] == "vee" else 1.25 if L["build"] == "big" else 1; piece(p, taper([(nk[0], nk[1] + 14), (nk[0] * .6 + hd[0] * .4, nk[1] * .6 + hd[1] * .4)], (30 * f_, 27 * f_)), dark(sk, .14), 4, 0); torso(); None if sit else skirt()
        if view in ("q", "side"): head(layer_="front", **HD); arm("n", hold)
        elif view == "front" and not arms_back: arm("f", hold_f); arm("n", hold); head(layer_="front", **HD)
        else: head(layer_="front", **HD)
        if extra: extra(p, J)
    m = -1 if flip else 1; return {a: (x + m * v[0] * K, y + (v[1] - low) * K) for a, v in J.items() if isinstance(v, tuple)}

# ------------------------------------------------------------------ the head
def _half(p, w, c, skirt_=False):
    """What shows of somebody who stands behind a table: hips and the top of two thighs (or a skirt), wide enough to carry the jacket."""
    if skirt_: piece(p, soft([(-w * 1.06, -14), (w * 1.06, -14), (w * 1.5, 146), (-w * 1.5, 146)], 10), c, 4.2); return
    for sd in (-1, 1): piece(p, soft([(sd * 2, 6), (sd * w * 1.10, -4), (sd * w * 1.34, 146), (sd * w * .26, 146)], 9), c, 4.2)
    piece(p, spline([(-w * 1.06, -16), (w * 1.06, -16), (w * 1.13, 16), (w * .5, 40), (0, 44), (-w * .5, 40), (-w * 1.13, 16)], True), c, 0, .2, dx=-8, dy=-2, hi=.16); p.curve([(-w * 1.1, -12), (-w * 1.14, 18)], None, INK, 4.2); p.curve([(w * 1.1, -12), (w * 1.14, 18)], None, INK, 4.2); p.line([(0, 8), (0, 46)], INK, 3, .7)
def head(p, J, L, yaw=0, pitch=0, layer_="front", t=0, face="smile", eyes="open", look=0, lookv=0, talk=0, k=0, lag=0):
    """A head that turns. Centre (0, 0), chin at +H. Features sit on a round face at their own angle, so yaw moves them like a real head does."""
    back = abs(yaw) > 110; a_ = math.radians(0 if back else yaw); sy, cy = math.sin(a_), math.cos(a_); tw, cw, jw, dw, H = HEADS[L["head"]]; sk, hr, st = L["skin"], L["hair"], L["style"]; E = dict(expr(face)); R = cw * .96; py = pitch * 10; seed = L["seed"]; old = L.get("wrinkles")
    sg = 1 if sy >= 0 else -1; A = abs(sy)
    fx = lambda deg, r=1.0: math.sin(a_ + math.radians(deg)) * R * r; vis = lambda deg: math.cos(a_ + math.radians(deg))
    def contour():
        o = []
        for (x, y) in ((0, -H), (tw * .74, -.84 * H), (tw, -.40 * H), (cw, .12 * H), (jw, .64 * H), (dw, .95 * H), (0, H), (-dw, .95 * H), (-jw, .64 * H), (-cw, .12 * H), (-tw, -.40 * H), (-tw * .74, -.84 * H)):
            f_ = x * sg > 0; up = clamp((.3 * H - y) / H); x2 = x * (1 - .10 * A if f_ else 1 + (.16 * up - .22 * (1 - up)) * A) + sg * A * (9 if y > .3 * H else -5); o.append((x2, y))
        return spline(o, True)
    F = contour()
    with p.at(*J["head"], L.get("big", 1), rot=J["ha"]):
        hair = lambda d, w=4.4, sh=.24, c=hr: piece(p, d, c, w, sh, dx=-8, dy=-7, hi=.22)
        def locks(d, pts, c=None):
            with inside(p, d): [p.curve(q, None, dark(hr, .5) if z % 2 else light(hr, .35), 3.2, .75) for z, q in enumerate(pts)]
        bx = -sg * A          # towards the back of the head
        if layer_ == "behind":
            if back: return
            if st in ("long", "wavy", "mullet", "dreads", "braids"):
                z = bx * 16; w_ = cw + (8 if st == "wavy" else 2); ln = {"mullet": H + 22, "dreads": H + 34, "braids": H + 8}.get(st, H + 52); x0, x1 = z - w_ * (1 - .1 * A), z + w_ * (1 - .5 * A) if sg > 0 else z + w_; x0 = x0 if sg > 0 else z - w_ * (1 - .5 * A); wv = 7 if st == "wavy" else 0
                if st == "mullet": x0, x1 = (x0 + 8, x1 - 8) if A < .5 else ((z - w_ * .95, z + 4) if sg > 0 else (z - 4, z + w_ * .95))
                d = spline([(x0 + 6, -20), (x0 - wv, H * .4), (x0 + 4, H * .8), (x0 - 4 - wv + lag, ln - 8), ((x0 + x1) / 2 + lag, ln + 4), (x1 + 4 + wv + lag, ln - 8), (x1 - 4, H * .8), (x1 + wv, H * .4), (x1 - 6, -20)], True); hair(d, c=dark(hr, .14)); locks(d, [[(x0 + (x1 - x0) * u, 0), (x0 + (x1 - x0) * u + 5, H * .7), (x0 + (x1 - x0) * u + lag, ln)] for u in (.15, .32, .5, .68, .85)])
            if st == "bob": z = bx * 12; w_ = cw + 13; d = spline([(z - w_ + 8, -24), (z - w_ - 3, H * .3), (z - w_ + 4, H * .74), (z, H * .70), (z + w_ - 4, H * .74), (z + w_ + 3, H * .3), (z + w_ - 8, -24)], True); hair(d, c=dark(hr, .14))
            if st == "afro": n = 15; r0 = cw + 26; d = spline([((r0 + 5 * (i % 2)) * math.cos(6.283 * i / (n * 2)) + bx * 8, -H * .36 + (r0 * .92 + 5 * (i % 2)) * math.sin(6.283 * i / (n * 2))) for i in range(n * 2)], True); hair(d)
            if st in ("pony", "braids"):
                for sd in ((-1, 1) if st == "braids" else (-1 if sg > 0 else 1,)):
                    x0 = (bx * (tw + 6) if A > .3 else sd * (tw - 4)) if st == "pony" else fx(sd * 95, 1.05); y0 = -H * .55 if st == "pony" else H * .45; o = sd if st == "braids" else (-sg)
                    if st == "pony": d = spline([(x0, y0 - 8), (x0 + o * 30, y0 - 16 + lag), (x0 + o * 44 + lag, y0 + 34), (x0 + o * 30 + 2 * lag, y0 + 92), (x0 + o * 20 + lag, y0 + 50), (x0 + 4 * o, y0 + 16)], True); hair(d); piece(p, spline([(x0 - 4 * o, y0 - 12), (x0 + 9 * o, y0 - 12), (x0 + 9 * o, y0 + 16), (x0 - 4 * o, y0 + 16)], True), L["top"], 3.6)
                    else: [hair(spline([(x0 - 11 + z, y0 + 20 * i), (x0 + z, y0 - 8 + 20 * i), (x0 + 11 + z, y0 + 20 * i), (x0 + z, y0 + 15 + 20 * i)], True), 3.6) for i in range(4) for z in (lag * i * .3,)]; p.ell(x0 + lag * 1.2, y0 + 72, 6, 5, YEL, INK, 3)
            if st == "spacebuns": [hair(spline([(x - 20, y), (x - 12, y - 19), (x + 12, y - 19), (x + 20, y), (x + 10, y + 18), (x - 10, y + 18)], True)) for sd in (-1, 1) for x, y in ((sd * tw * .82 * (1 - .25 * A) + bx * 10, -H * .96),)]
            if A < .5: [ear(p, sd * (cw - 1) * (1 - (.10 if sd * sg > 0 else -.02) * A) - sg * 3 * A, .06 * H + py * .4, sd, sk, L) for sd in (-1, 1)] if st not in ("bob", "afro") else None
            return
        # skull
        if back:
            piece(p, F, sk, 4.6)
            if st in ("bald",): ear_ = [ear(p, sd * (cw - 1), .06 * H, sd, sk, L) for sd in (-1, 1)]; p.curve([(-16, H * .72), (0, H * .78), (16, H * .72)], None, dark(sk, .4), 3); hats(p, L, tw, H, 0, sk); return
            [ear(p, sd * (cw - 1), .06 * H, sd, sk, L) for sd in (-1, 1)]; lo = {"long": H + 50, "wavy": H + 50, "mullet": H + 20, "bob": H * .8, "dreads": H + 34}.get(st, H * .62); g = op(grow(F, 7 if st not in ("buzz", "fade") else 2), skia.Path().addRect(skia.Rect.MakeLTRB(-200, -200, 200, min(lo, H * .55))), "Intersect")
            if lo > H * .6: g = op(g, spline([(-cw - 6, 0), (-cw - 6 + lag, lo - 8), (lag, lo + 4), (cw + 6 + lag, lo - 8), (cw + 6, 0), (0, -H)], True), "Union")
            if st in ("afro", "curly", "perm"): r0 = cw + (26 if st == "afro" else 10); g = spline([((r0 + 5 * (i % 2)) * math.cos(.2094 * i), -H * .30 + (r0 * .9 + 5 * (i % 2)) * math.sin(.2094 * i)) for i in range(30)], True)
            hair(g); locks(g, [[(q * tw * .25, -H), (q * tw * .8, -H * .2), (q * tw * .9 + lag, lo)] for q in (-1, -.6, -.2, .2, .6, 1)]) if st not in ("afro", "curly", "perm") else scribble(p, g, hr, seed, H)
            if st in ("bun", "topknot"): hair(spline([(-22, -H * .9), (-14, -H - 26), (14, -H - 26), (22, -H * .9), (0, -H * .78)], True))
            if st == "pony": d = spline([(-9, -H * .5), (9, -H * .5), (20 + lag, H * .3), (lag * 2, H * 1.05), (-18 + lag, H * .3)], True); hair(d); p.line([(-10, -H * .46), (10, -H * .46)], L["top"], 9)
            if st == "mohawk": hair(spline([(-10, -H - 34), (10, -H - 34), (13, H * .4), (-13, H * .4)], True), c=hr)
            hats(p, L, tw, H, 0, sk); return
        if st == "curly": n = 12; r0 = cw + 12; d = spline([((r0 + 7 * (i % 2)) * math.cos(6.283 * i / (n * 2)) + bx * 9, -H * .30 + (r0 * .86 + 7 * (i % 2)) * math.sin(6.283 * i / (n * 2))) for i in range(n * 2)], True); hair(d)
        piece(p, F, sk, 4.6, dx=-9, dy=-6)
        with inside(p, F):          # cheeks, freckles, beard, lines of age
            ck = mix(sk, (240, 70, 80), .5); [p.ell(fx(sd * 46), .34 * H + py, 13 * max(.3, vis(sd * 46)), 9, ck, None, a=.34 + .34 * E["cheek"], blur=3) for sd in (-1, 1) if vis(sd * 46) > .1]
            if L["freckles"]: [p.ell(fx(sd * (34 + 7 * q)), (.26 + .07 * (q % 2)) * H + py, 2, None, dark(sk, .4), None) for sd in (-1, 1) for q in range(3) if vis(sd * (34 + 7 * q)) > .2]
            if L["beard"]:
                yb = .34 * H + py; c = fx(0); m = L.get("full", 1); q = spline([(-140, yb - .5 * H), (fx(-74) if vis(-74) > 0 else -R, yb - .30 * H), (fx(-52) if vis(-52) > 0 else -R * .9, yb + .10 * H), (c - 17 * cy, yb + .02 * H), (c, yb + .05 * H), (c + 17 * cy, yb + .02 * H), (fx(52) if vis(52) > 0 else R, yb + .10 * H), (fx(74) if vis(74) > 0 else R * 1.05, yb - .30 * H), (140, yb - .5 * H), (140, 160), (-140, 160)], True); hb = hr if st != "bald" else L["hair"]; p.path(q, hb, None); p.path(q, None, dark(hb, .4), 3.4, .5); [p.curve([(c + z * 13, .72 * H), (c + z * 12, .9 * H)], None, light(hb, .25), 3, .6) for z in (-2, -1, 0, 1, 2)]
        pass
        ey = -.10 * H + py * .9; er = 15.5 * L["eye"]; nx, ny = fx(0) + sg * 5 * A, .17 * H + py * 1.1; C = []
        # the eyes
        bl = (t * .29 + seed * .37) % 1; blink = max(0, 1 - abs(bl - .02) / .018) if bl < .05 else 0
        cl, hp, wd = eyes == "closed" or (isinstance(face, str) and face == "snore"), eyes == "happy", eyes == "wide"
        for sd in (-1, 1):
            an = sd * (29 if cw < 50 else 27); v = vis(an)
            if v < .16: continue
            X = fx(an, .98); rx, ry = er * max(.42, v ** .7) * (1.08 if wd else 1), er * 1.16 * (1.12 if wd else 1); near = sd * sg < 0; top = max(E["top"] + L["lid"] * .8, blink) if not wd else -.05; C.append((X, rx, v, sd))
            if hp or (E["top"] > .84 and not cl): p.curve([(X - rx * .95, ey + 5), (X, ey - ry * .55), (X + rx * .95, ey + 5)], None, INK, 5.4); p.curve([(X - rx * .7, ey + 11), (X, ey + 8), (X + rx * .7, ey + 11)], None, dark(sk, .35), 2.6, .7); continue
            if cl or top > .93: p.curve([(X - rx, ey + 1), (X, ey + 8), (X + rx, ey + 1)], None, INK, 5); L["lips"] and [p.line([(X + z * rx * .7, ey + 6), (X + z * rx * .95, ey + 12)], INK, 3) for z in (-1, 0, 1)]; continue
            d = skia.Path().addOval(skia.Rect.MakeLTRB(X - rx, ey - ry, X + rx, ey + ry)); p.path(d, WHITE, INK, 4.4)
            with inside(p, d):
                pr = 7.4 * L["eye"] * E["pup"] * (.7 if wd else 1); gx = X + (look * .55 + sy * .35 - sd * .10) * (rx - pr * .7); gy = ey + (lookv * .6 + .06 + pitch * .3) * (ry - pr); p.ell(gx, gy, pr * max(.72, v), pr * 1.08, INK, None); p.ell(gx - pr * .30, gy - pr * .38, pr * .36, None, WHITE, None)
                lidc = dark(mix(sk, (200, 110, 130) if L["lips"] else sk, .35), .12); yl = ey - ry + 2 * ry * max(0, top); tl = E["tilt"] * sd * 6
                if top > 0: p.poly([(X - rx - 4, ey - ry - 9), (X + rx + 4, ey - ry - 9), (X + rx + 4, yl - tl), (X - rx - 4, yl + tl)], lidc, INK, 4.2)
                if E["bot"] > .02: yb = ey + ry - 1.5 * ry * E["bot"]; p.path(spline([(X - rx - 6, yb + 4), (X, yb - 3), (X + rx + 6, yb + 4), (X + rx + 6, ey + ry + 9), (X - rx - 6, ey + ry + 9)], True), lidc, INK, 3.6)
            p.path(d, None, INK, 4.4)
            if L["lips"]: o = sd if A < .5 else -sg * (1 if near else -1); [p.curve([(X + o * rx * (.72 + .12 * z), ey - ry * (.62 - .25 * z)), (X + o * (rx + 6), ey - ry * (.86 - .30 * z))], None, INK, 3.4) for z in range(2)]
            if old or L["lid"] > .25 or face in ("tired", "bored"): p.curve([(X - rx * .8, ey + ry + 5), (X, ey + ry + 8), (X + rx * .8, ey + ry + 5)], None, dark(sk, .4), 2.8, .7)
        # glasses, then nose over them
        if L["glasses"] and C:
            [p.rr(X - rx - 7, ey - er * 1.3, X + rx + 7, ey + er * 1.45, 15 if seed % 2 else 8, (220, 240, 255), None, a=.10) or p.rr(X - rx - 7, ey - er * 1.3, X + rx + 7, ey + er * 1.45, 15 if seed % 2 else 8, None, L.get("frame", INK), 5.4) for X, rx, v, sd in C]
            if len(C) == 2: p.curve([(C[0][0] + C[0][1] + 7, ey - 1), (nx, ey - 6), (C[1][0] - C[1][1] - 7, ey - 1)], None, L.get("frame", INK), 5)
            if A > .3: X, rx = C[0][:2] if sg > 0 else C[-1][:2]; p.line([(X - sg * (rx + 7), ey - 2), (fx(-88 * sg), ey - 4)], L.get("frame", INK), 5)
        # brows
        for X, rx, v, sd in C:
            th = (6.2 if st != "bald" else 6.6) * L["brow"]; up = E["brow"] + (E["asym"] * 9 if sd == (1 if seed % 2 else -1) else 0) + (5 if wd else 0); by = ey - er * 1.42 - up * (.9 + .2 * L["eye"]) - (4 if L["glasses"] else 0); ti = E["tilt"] * 8 * sd; hb = dark(hr, .12) if 70 < lum(hr) < 205 and hr not in WILD else (70, 50, 54) if lum(hr) >= 205 or hr in WILD else hr; x0, x1 = X - rx * 1.12, X + rx * 1.12; d = taper([(x0, by - ti), (X, by - 5 - 2 * abs(E["tilt"]) * 0), (x1, by + ti)][::1 if sd > 0 else -1], (th * 1.25, th * 1.15, th * .55)); p.path(d, hb, INK, 2.6)
        if old: [p.curve([(fx(-18), -.62 * H + 8 * z), (fx(0), -.66 * H + 8 * z), (fx(18), -.62 * H + 8 * z)], None, dark(sk, .35), 2.6, .7) for z in range(2)]
        if L["beard"]: zz = .60 * H + py; p.c.save(); p.c.clipPath(F, doAntiAlias=True); p.ell(fx(0, .86) + sg * 2 * A, zz + 1, 25 * (.55 + .45 * cy) * E["width"], 10, dark(sk, .06), None); p.c.restore()
        E["F"] = F; mouth_(p, L, E, fx(0, .86) , .60 * H + py, cy, sg, A, sk, talk, old, t, hr, vis, H)
        nose_(p, L, nx, ny, sg, A, sk, face)
        if L.get("glitter"): [p.star(X + sd * (4 + 7 * z), ey + er * 1.5 + 6 * (z % 2), 5.5 + 2 * math.sin(t * 9 + z * 2 + sd), L["glitter"], 4) for X, rx, v, sd in C for z in range(3)]
        if face == "cry": [p.path(spline([(X - 5, ey + 16 + 42 * u), (X, ey + 4 + 42 * u), (X + 5, ey + 16 + 42 * u), (X, ey + 24 + 42 * u)], True), (120, 200, 255), INK, 2.8) for X, rx, v, sd in C for u in [(t * 1.3 + sd * .25) % 1]]
        if L.get("shades") and C:
            [p.path(soft([(X - rx - 7, ey - 13), (X + rx + 7, ey - 13), (X + rx + 3, ey + 13), (X - rx - 3, ey + 13)], 7), (26, 22, 36), INK, 4) for X, rx, v, sd in C]; [p.line([(X - rx * .5, ey - 6), (X + 1, ey - 7)], WHITE, 4, .8) for X, rx, v, sd in C]; p.line([(C[0][0], ey - 9), (C[-1][0], ey - 9)], INK, 6) if len(C) == 2 else None; X, rx = C[0][:2] if sg > 0 else C[-1][:2]; A > .3 and p.line([(X - sg * rx, ey - 8), (fx(-88 * sg), ey - 6)], INK, 6)
        hair_front(p, L, F, hair, locks, fx, vis, A, sg, bx, tw, cw, H, R, hr, st, seed, lag, sk, sy, cy, py)
        if A >= .5 and st not in ("bob", "afro", "long", "wavy", "micro"): ear(p, fx(-90 * sg), .08 * H + py * .5, -sg, sk, L, flat=True)
        if L["earring"]: X = fx(-90 * sg) - sg * 4 if A >= .5 else -sg * (cw + 4) ; st not in ("bob", "afro") and p.ell(X, .30 * H + py * .5 + 4, 6, None, None, INK, 7) ; st not in ("bob", "afro") and p.ell(X, .30 * H + py * .5 + 4, 6, None, None, (255, 212, 90), 3.6)
        hats(p, L, tw, H, sy, sk)
        if L.get("phones"): p.path(spline([(-cw - 5 + 8 * A, 0), (-tw - 2, -H * .7), (0, -H - 12), (tw + 2, -H * .7), (cw + 5 - 8 * A, 0)], False), None, INK, 15); p.path(spline([(-cw - 5 + 8 * A, 0), (-tw - 2, -H * .7), (0, -H - 12), (tw + 2, -H * .7), (cw + 5 - 8 * A, 0)], False), None, (255, 200, 70), 8); [piece(p, soft([(X - 13, -18), (X + 13, -18), (X + 13, 24), (X - 13, 24)], 10), (60, 56, 80), 4) for X in ((-cw - 4, cw + 4) if A < .5 else (fx(-90 * sg),))]

def ear(p, x, y, sd, sk, L, flat=False):
    e = L["ears"]; w = (13 if not flat else 12) * e; d = spline([(x - sd * 4, y - 13 * e), (x + sd * w * .8, y - 15 * e), (x + sd * w, y - 1), (x + sd * w * .5, y + 13 * e), (x - sd * 4, y + 12 * e)], True); piece(p, d, sk, 4, .12, hi=0); p.curve([(x + sd * w * .6, y - 8 * e), (x + sd * w * .25, y - 2), (x + sd * w * .4, y + 5 * e)], None, dark(sk, .5), 3)
def nose_(p, L, x, y, sg, A, sk, face):
    """Nose: a solid bump that points where the face looks; only its lower edge is inked, so it grows out of the face."""
    n, s = L["nose"], L["nose_s"] * {"long": .74, "hook": .74, "pointy": .74, "wide": .80, "bulb": .92}.get(L["nose"], 1); c = mix(sk, (236, 96, 90), .22); o = sg * A; f = 1 - A
    with p.at(x, y, s, sx=sg if A > .15 else (1 if L["seed"] % 2 else -1)):
        D = dict(bulb=([(-10, -18), (0, -20), (8, -14), (16 + 6 * A, -4), (16 + 7 * A, 8), (4, 15), (-10 + 4 * A, 11), (-13 + 6 * A, 0)], 2), button=([(-7, -6), (0, -10), (8, -7), (12 + 4 * A, 1), (7, 9), (-6, 9), (-10, 2)], 2), wide=([(-7, -18), (5, -18), (12, -6), (23 - 4 * A, 2), (20 - 2 * A, 13), (0, 15), (-20 + 12 * A, 13), (-23 + 14 * A, 2), (-12, -7)], 1),
                 long=([(-8, -26), (4, -28), (12 + 6 * A, -8), (18 + 12 * A, 12), (13 + 10 * A, 23), (-1, 20), (-11 + 5 * A, 11), (-10, -6)], 2), hook=([(-8, -28), (6 + 6 * A, -27), (17 + 8 * A, -12), (19 + 8 * A, 8), (11 + 8 * A, 20), (-1, 13), (-12 + 5 * A, 10), (-10, -8)], 2), up=([(-7, -18), (3, -18), (10 + 2 * A, -8), (20 + 7 * A, -9), (20 + 7 * A, 2), (8, 11), (-8, 9), (-11, 0)], 2), pointy=([(-8, -22), (2, -24), (14 + 6 * A, -6), (28 + 10 * A, 9), (16, 15), (-4, 13), (-11, 6)], 2))[n]
        q = spline(D[0], True); p.c.drawPath(q, p.paint(c, blur=0))
        with inside(p, q): z = skia.Path(q); z.offset(-3, -6); p.c.drawPath(op(q, z, "Difference"), p.paint(dark(c, .22))); p.ell(8 + 5 * A, -4, 5, 4, light(c, .7), None, a=.8)
        p.path(spline(D[0][D[1]:], False), None, INK, 4.2)
        if n == "wide" or f > .7 and n in ("bulb", "up"): [p.ell(z * 7 + 2, 9, 3.2, 2.2, dark(sk, .7), None) for z in (-1, 1)]
def mouth_(p, L, E, x, y, cy, sg, A, sk, talk, old, t, hr, vis, H):
    w = 23 * E["width"] * (.55 + .45 * cy); op_ = max(0, E["open"]) + .55 * clamp(talk); cu, skw = E["curve"], E["skew"] * sg; x += sg * A * 2; lp = L["lips"]; y -= op_ * 5; x0, x1 = x - w, x + w * (1 - .25 * A if sg > 0 else 1); x0 = x - w * (1 - .25 * A) if sg < 0 else x0; cL, cR = y - cu * 8 + skw * 6, y - cu * 8 - skw * 6; xm = (x0 + x1) / 2
    if op_ < .07:
        m = y + cu * 7
        if lp: p.path(spline([(x0 + 3, cL), (xm - 6, m - 7), (xm, m - 5), (xm + 6, m - 7), (x1 - 3, cR), (xm, m + 8)], True), lp, INK, 3)
        p.curve([(x0, cL), (xm + skw * 4, m), (x1, cR)], None, INK, 4.6); [p.curve([(a - 4 * o, b - 5), (a + 3 * o, b), (a - 1 * o, b + 5)], None, INK, 3.4) for a, b, o in ((x0, cL, -1), (x1, cR, 1))] if abs(cu) > .5 else None
        None if lp else p.curve([(xm - 8, m + 11), (xm, m + 13), (xm + 8, m + 11)], None, dark(sk, .35), 3, .7)
    else:
        ho = 33 * op_; u = y - 2 - 4 * op_ + cu * 3; d = spline([(x0, cL), (x0 + w * .5, u - 1), (xm, u), (x1 - w * .5, u - 1), (x1, cR), (x1 - w * .28, y + ho * .72), (xm, y + ho), (x0 + w * .28, y + ho * .72)], True) if E["width"] > .6 else skia.Path().addOval(skia.Rect.MakeLTRB(xm - w, y - ho * .45, xm + w, y + ho * .75))
        if lp: p.path(grow(d, 4.5), lp, INK, 3.2)
        p.path(d, (98, 24, 44), INK, 4.6)
        with inside(p, d):
            if E["tongue"] == 1 or op_ > .35: p.ell(xm, y + ho * 1.0, w * .62, ho * .42, (238, 104, 118), INK, 2.6)
            if E["teeth"] == 1: p.path(spline([(x0 - 4, cL - 12), (x0 + 3, cL + 5), (xm, u + 7 + 3 * op_), (x1 - 3, cR + 5), (x1 + 4, cR - 12)], True), WHITE, INK, 2.6)
            if E["teeth"] == 2: p.rr(x0 - 9, y - 40, x1 + 9, y + 60, 0, WHITE, None); [p.line([(x0 + (x1 - x0) * z / 6, y - 30), (x0 + (x1 - x0) * z / 6, y + 40)], INK, 2.6, .8) for z in range(1, 6)]; p.curve([(x0, cL + 3), (xm, y + ho * .42 + cu * 3), (x1, cR + 3)], None, INK, 2.8)
        p.path(d, None, INK, 4.6)
    if E["tongue"] == 2: d = spline([(x1 - w * .9, y + 6), (x1 - w * .2, y + 2), (x1 - w * .1, y + 20), (x1 - w * .5, y + 26), (x1 - w * .88, y + 19)], True); p.path(d, (240, 110, 126), INK, 3.6)
    if L["tache"]: c = L["hair"]; yy = y - 11 - cu * 1; p.path(spline([(xm, yy - 8), (x1 - 2, yy - 2), (x1 + 11, yy + 6 - cu * 4), (x1 + 2, yy + 8), (xm, yy + 3), (x0 - 2, yy + 8), (x0 - 11, yy + 6 - cu * 4), (x0 + 2, yy - 2)], True), c, INK, 3.6); [p.curve([(xm + z * 8, yy - 3), (xm + z * 13, yy + 4)], None, light(c, .35), 2.8) for z in (-1, 1)]
    with inside(p, E["F"]): (E["cheek"] > .5 or old) and abs(cu) > .2 and [p.curve([(a + o * 7, b - 15), (a + o * 12, b - 5), (a + o * 9, b + 6)], None, dark(sk, .45), 3.2, .8) for a, b, o in ((x0, cL, -1), (x1, cR, 1)) if vis(o * 30) > .25]
def scribble(p, d, hr, seed, H):
    r = random.Random(seed)
    with inside(p, d): [p.curve([(a - 8, b + 3), (a - 2, b - 7), (a + 7, b - 2), (a + 3, b + 6)], None, light(hr, .32) if z % 3 == 0 else dark(hr, .5), 3.2, .8) for z, (a, b) in enumerate((90 * (2 * r.random() - 1), -H * 1.6 + H * 2.4 * r.random()) for _ in range(58))]
def hair_front(p, L, F, hair, locks, fx, vis, A, sg, bx, tw, cw, H, R, hr, st, seed, lag, sk, sy, cy, py):
    """Hair = the skull made fatter minus a window for the face; the window's upper edge is the hairline."""
    if st == "bald": p.ell(fx(-14), -.74 * H, 13, 6, light(sk, .7), None, a=.8, blur=1.5); L["beard"] and None; return
    wx = sy * R * .90; ww = cw * (.90 + .06 * A) + 3; HT = L.get("hat"); yt = {"buzz": -.52, "fade": -.50, "micro": -.30, "bob": -.34, "curtains": -.60, "comb": -.74, "perm": -.50, "mohawk": -.50, "dreads": -.56, "afro": -.52, "curly": -.48}.get(st, -.50) * H + py * .6; l, r_ = wx - ww, wx + ww
    top = {"micro": [(l, yt), (l + 6, yt), (wx, yt + 2), (r_ - 6, yt), (r_, yt)], "bob": [(l - 2, yt + 8), (l + 8, yt + 4), (wx, yt), (r_ - 8, yt + 4), (r_ + 2, yt + 8)], "curtains": [(l, yt + 42), (l + 16, yt + 20), (wx, yt - 8), (r_ - 16, yt + 20), (r_, yt + 42)], "comb": [(l, yt + 30), (l + 6, yt + 6), (wx, yt), (r_ - 6, yt + 6), (r_, yt + 30)]}.get(st, [(l, yt + 26), (l + ww * .35, yt + 2), (wx + sg * 4, yt - 5), (r_ - ww * .35, yt + 7), (r_, yt + 28)])
    if st in ("short", "quiff", "long", "wavy", "pony", "bun") and seed % 2: top = [(l, yt + 34), (l + ww * .4, yt + 16), (wx + ww * .25, yt - 8), (r_ - ww * .3, yt + 4), (r_, yt + 30)]
    win = skia.Path(); win.moveTo(*top[0]); z = spline(top, False); win = skia.Path(z); win.lineTo(r_ + 4, 300); win.lineTo(l - 4, 300); win.close()
    g = 2.5 if st in ("buzz", "fade") else 0 if st == "mohawk" else 11 if st in ("long", "wavy", "bob", "micro") else 8; lo = {"bob": .74, "micro": .62, "long": .9, "wavy": .9, "curtains": .30}.get(st, .22) * H; cap = op(grow(F, g) if g else F, win, "Difference"); ex = fx(-94 * sg); cut = skia.Path().addRect(skia.Rect.MakeLTRB(-300, -300, 300, lo)); nape = poly([(ex + sg * 16, -300), (ex + sg * 12, .02 * H), (ex - sg * 6, .30 * H), (ex - sg * 26, .58 * H if st not in ("bob", "micro") else .8 * H), (ex - sg * 200, .58 * H if st not in ("bob", "micro") else .8 * H), (ex - sg * 200, -300)]); high = op(cut, skia.Path().addRect(skia.Rect.MakeLTRB(-300, -300, 300, -.10 * H if st not in ("bob", "micro") else lo)), "Intersect"); cap = op(cap, op(high, nape, "Union") if A > .5 else cut, "Intersect")
    if st == "micro" and A < .6: lo = .62 * H
    if st in ("quiff", "short") and not HT: q = 20 if st == "quiff" else 7; cap = op(cap, spline([(wx - tw * .8, -H * .70), (wx - tw * .5, -H - q * .6), (wx + tw * .2, -H - q * 1.25), (wx + tw * .85, -H - q * .9), (wx + tw * .9, -H * .72), (wx, -H * .62)], True), "Union")
    if st == "comb":
        c = op(cap, skia.Path().addRect(skia.Rect.MakeLTRB(-300, -.45 * H, 300, .58 * H)), "Intersect"); hair(rounded(c))
        if HT: return
        [p.curve([(bx * 20 - tw * .9, -.50 * H + 3 * z), (wx * .5, -H - 4 + 6 * z), (wx + tw * .72, -.66 * H + 4 * z)], None, INK, 7) or p.curve([(bx * 20 - tw * .9, -.50 * H + 3 * z), (wx * .5, -H - 4 + 6 * z), (wx + tw * .72, -.66 * H + 4 * z)], None, hr, 3.4) for z in range(4)]; return
    if st == "buzz": p.path(cap, mix(hr, sk, .25), INK, 3); r = random.Random(seed); 
    if st == "buzz":
        with inside(p, cap): [p.line([(a, b), (a + 2, b + 4)], dark(hr, .4), 2.2, .7) for a, b in ((tw * 1.3 * (2 * r.random() - 1), -H * 1.05 + H * 1.0 * r.random()) for _ in range(60))]
        return
    if st == "mohawk": p.path(cap, mix(sk, (70, 60, 80), .25), None, a=.8); x = sy * -6; d = spline([(x - 20, -.50 * H), (x - 26, -H * .9), (x - 34 + lag, -H - 30), (x - 12, -H - 18), (x - 8 + lag, -H - 54), (x + 6, -H - 24), (x + 18 + lag, -H - 50), (x + 16, -H - 16), (x + 36 + lag, -H - 22), (x + 24, -H * .84), (x + 18, -.50 * H)], True) if A < .5 else spline([(wx + sg * 4, -.60 * H)] + [(wx + sg * (10 - 26 * i) + (sg * -8 if i % 2 else 0) + lag, -H * .78 - (46 if i % 2 else 14) + 7 * max(0, i - 3) ** 1.5) for i in range(7)] + [(bx * (tw + 4), .1 * H), (bx * tw * .8, -.3 * H), (0, -.80 * H)], True); hair(d); return
    if st == "perm": n = 9; hair(rounded(cap)); [hair(spline([(a + 15 * math.cos(q * 1.047), b + 14 * math.sin(q * 1.047)) for q in range(6)], True), 3.8) for a, b in [((cw + 4) * math.cos(math.radians(188 + 164 * i / n)) + bx * 6, -H * .18 + (H * .86) * math.sin(math.radians(188 + 164 * i / n))) for i in range(n + 1)] + [(wx - 24, -H * .74), (wx, -H * .78), (wx + 24, -H * .74)]]; return
    if st in ("short", "quiff", "long", "wavy", "pony", "bun", "topknot", "mullet", "curtains", "braids"):          # loose strands break the edge of the fringe, a few stick out at the crown
        q = random.Random(seed * 3 + 1); pm = skia.PathMeasure(z, False); n_ = pm.getLength()
        for u in (.20 + .06 * q.random(), .42 + .08 * q.random(), .70 + .08 * q.random()):
            a, b = pm.getPosTan(n_ * u)[0]; le = (11 + 8 * q.random()) * (.35 if HT else 1); o = (1 if u < .5 else -1) * (4 + 6 * q.random()); cap = op(cap, op(taper([(a - o, b - 12), (a - o * .2, b + 1), (a + o + lag * .2, b + le)], (11, 8, 1.2)), F, "Intersect"), "Union")
        if not HT and st not in ("bun", "topknot"):
            for o in (-1, 1)[:1 + seed % 2]: x = wx * .3 + bx * 16; cap = op(cap, taper([(x, -H + 4), (x + o * 7, -H - 9), (x + o * 20 + lag * .5, -H - 15 - 5 * q.random())], (10, 7, 1.2)), "Union")
    cap = rounded(cap); hair(cap)
    if st in ("afro", "curly"):
        scribble(p, cap, hr, seed, H)
        if st == "curly": [hair(spline([(a + 13 * math.cos(q * 1.047), b + 12 * math.sin(q * 1.047)) for q in range(6)], True), 3.6) for a, b in ((wx - ww * .62, yt + 5), (wx - ww * .2, yt - 4), (wx + ww * .25, yt - 2), (wx + ww * .66, yt + 7))]
        return
    locks(cap, [[(wx * .3 + bx * 10, -H - 6), (wx + q * tw * .7, -H * .74), (wx + q * tw * 1.04, -H * .36)] for q in (-1, -.62, -.25, .15, .5, .9)] if st not in ("micro", "bob") else [[(wx * .3, -H - 8), (wx + q * ww * .9, -H * .7), (wx + q * ww, yt)] for q in (-.8, -.45, -.1, .25, .6, .95)])
    if st in ("bun", "topknot") and not HT: x = bx * 22; d = spline([(x - 21, -H * .92), (x - 17, -H - 28), (x + 4, -H - 38), (x + 22, -H - 22), (x + 19, -H * .90)], True); hair(d); p.curve([(x - 9, -H - 24), (x + 4, -H - 18), (x + 8, -H - 6)], None, dark(hr, .5), 3.4); p.line([(x - 15, -H * .95), (x + 15, -H * .95)], INK, 11); p.line([(x - 14, -H * .95), (x + 14, -H * .95)], L["top"], 6)
    if st == "dreads": [hair(taper([(wx + q * tw * .8, -H * .86), (wx * .6 + q * (tw + 8), -H * .30), (wx * .4 + q * (cw + 9) + lag, H * .30 + 9 * abs(q))], (11, 12, 9)), 3.4, .1) for q in (-1.05, -.82, .82, 1.05)]; [hair(taper([(wx + q * 10, -H - 4), (wx + q * 26, -H * .78), (wx + q * 34, yt + 5)], (11, 11, 8)), 3.4, .1) for q in (-1, -.35, .35, 1)]
def hats(p, L, tw, H, sy, sk):
    h = L.get("hat"); c = L.get("hatc", (92, 76, 160)); o = sy * 12
    if h == "beanie": piece(p, spline([(-tw - 9, -H * .36), (-tw - 5, -H * .92), (-4, -H - 24), (tw + 5, -H * .92), (tw + 9, -H * .36), (0, -H * .46)], True), c, 4.6, dx=-9, dy=-4); piece(p, soft([(-tw - 12, -H * .58), (tw + 12, -H * .58), (tw + 11, -H * .26), (-tw - 11, -H * .26)], 9), light(c, .14), 4.4); [p.line([(-tw + 2 + 13 * i, -H * .52), (-tw + 2 + 13 * i, -H * .32)], dark(c, .4), 3.2, .7) for i in range(int(2 * tw / 13))]
    if h == "helm": piece(p, spline([(-tw - 10, -H * .44), (-tw - 6, -H * 1.0), (0, -H - 26), (tw + 6, -H * 1.0), (tw + 10, -H * .44), (o, -H * .56)], True), c, 4.6); [piece(p, soft([(q * tw * .5 - 7 + o, -H - 14 + 12 * abs(q)), (q * tw * .5 + 7 + o, -H - 14 + 12 * abs(q)), (q * tw * .66 + 6 + o, -H * .74), (q * tw * .66 - 6 + o, -H * .74)], 5), (52, 48, 64), 3) for q in (-1, 0, 1)]; [p.line([(q * (tw + 3), -H * .44), (q * tw * .55, H * .92)], INK, 5) for q in (-1, 1)]
    if h == "tuch": piece(p, spline([(-tw - 7, -H * .40), (-tw - 4, -H * .94), (0, -H - 15), (tw + 4, -H * .94), (tw + 7, -H * .40), (o, -H * .62)], True), c, 4.6); [p.ell(q * tw * .7 + o * .5, -H * .84 - 8 * (1 - abs(q)), 5, None, WHITE, None) for q in (-.8, -.3, .3, .8)]
    if h == "party": piece(p, poly([(-22 + o, -H * .88), (20 + o, -H * .92), (-6 + o, -H - 66)]), c, 4.4); [p.ell(a + o, b, 5, None, YEL, None) for a, b in ((-7, -H - 4), (4, -H - 20), (-7, -H - 36))]; p.star(-6 + o, -H - 68, 14, YEL)
    if h == "cap": piece(p, spline([(-tw - 7, -H * .48), (-tw - 2, -H - 2), (0, -H - 20), (tw + 2, -H - 2), (tw + 7, -H * .48)], True), c, 4.6); piece(p, spline([(-tw * .9 + o * 1.5, -H * .46), (o * 2, -H * .58), (tw * .9 + o * 2.6, -H * .46), (tw * .8 + o * 3, -H * .32), (o * 2.4, -H * .30), (-tw * .8 + o * 1.5, -H * .32)], True), dark(c, .3), 4.2); p.line([(-tw - 3, -H * .56), (tw + 3, -H * .56)], YEL, 6)
    if h == "toque": piece(p, spline([(-tw * .8 + o, -H * .8), (-tw * 1.1 + o, -H - 30), (-tw * .5 + o, -H - 62), (o, -H - 50), (tw * .5 + o, -H - 62), (tw * 1.1 + o, -H - 30), (tw * .8 + o, -H * .8)], True), (250, 250, 252), 4.6); piece(p, soft([(-tw * .92 + o, -H * .98), (tw * .92 + o, -H * .98), (tw * .96 + o, -H * .60), (-tw * .96 + o, -H * .60)], 6), (250, 250, 252), 4.4)
    if h == "tophat": piece(p, soft([(-tw * .7 + o, -H * .7), (-tw * .8 + o, -H - 62), (tw * .8 + o, -H - 62), (tw * .7 + o, -H * .7)], 5), c, 4.6); p.line([(-tw * .7 + o, -H * .92), (tw * .7 + o, -H * .92)], (200, 60, 90), 12); piece(p, soft([(-tw - 18 + o, -H * .82), (tw + 18 + o, -H * .82), (tw + 14 + o, -H * .64), (-tw - 14 + o, -H * .64)], 7), c, 4.4)
    if h == "bucket": piece(p, spline([(-tw * .86, -H * .56), (-tw * .72, -H - 12), (tw * .72, -H - 12), (tw * .86, -H * .56)], True), c, 4.6); piece(p, spline([(-tw - 20, -H * .28), (-tw * .8, -H * .66), (tw * .8, -H * .66), (tw + 20, -H * .28), (o, -H * .46)], True), light(c, .15), 4.4)
    if h == "hood": piece(p, op(grow(spline([(-tw - 4, -H * .5), (0, -H - 4), (tw + 4, -H * .5), (tw + 2, H * .8), (-tw - 2, H * .8)], True), 10), skia.Path().addOval(skia.Rect.MakeLTRB(-tw * .9 + o, -H * .72, tw * .9 + o, H * 1.1)), "Difference"), c, 4.4)

# ------------------------------------------------------------------ the old call of toonkit.person, drawn with the new people
_ST = dict(buns="spacebuns", undercut="topknot", beanie="short", bucket="short", cap="short", leathercap="short", tophat="short")
def neighbour(p, x, y, s=1.0, seed=0, t=0.0, walk=0.0, arms=(-60, -60), face="smile", eyes_="open", look=(0, 0), flip=False, sit=False, hold=None, legs=True, talk=0.0, brow=0.0, dance=0.0, shift=0, **o):
    """Signature of toonkit.person: every older set gets the new cast without changing a line in it."""
    o = {k: v for k, v in o.items() if v is not None}; q = int(seed + shift); L = who(q); st = o.get("style"); ex = o.pop("extra", (q * 7 + 3) % 6); hat = {"bucket": "bucket", "cap": "cap", "leathercap": "cap", "beanie": "beanie", "tophat": "tophat"}.get(st)
    for a, b in (("skin", "skin"), ("top", "top"), ("legs_col", "legs"), ("glasses", "glasses"), ("shades", "shades"), ("glitter", "glitter"), ("bare", "bare"), ("head", "head"), ("build", "build"), ("hat", "hat"), ("hatc", "hatc"), ("nose", "nose")):
        if a in o: L[b] = o[a]
    if hat: L["hat"] = hat; L["hatc"] = o.get("hair", (60, 60, 90)); L["hair"] = (70, 54, 50) if "hair" in o else L["hair"]
    elif "hair" in o: L["hair"] = o["hair"]
    if st: L["style"] = _ST.get(st, st)
    if "beard" in o: L["beard"] = o["beard"]; L["tache"] = False
    elif st in ("bob", "buns", "long", "pony", "braids"): L["beard"] = L["tache"] = False
    if L["beard"]: L["lips"] = None
    c = o.get("cut"); L["cut"] = {"stripes": "tee"}.get(c, c) if c else L["cut"] if L["cut"] != "dress" else "knit"
    if c == "stripes": L["seed"] = q // 4 * 4 + 2
    sh = o.get("shoe"); L["boot"] = sh in ("boot", "platform") or (L["boot"] and not sh)
    if sh: L["shoe"] = {"boot": (42, 38, 52), "platform": (92, 80, 120)}.get(sh, sh) if isinstance(sh, str) else sh
    L["bottom"] = "wide" if o.get("wide") else "slim" if "legs_col" in o or L["bottom"] in ("skirt", "dress") else L["bottom"]; L["tall"] = 1.0; L["leg"] = .92 + .16 * (L["leg"] - .84) / .34; L["legs_on"] = legs; L["wide"] = 1.0
    if L["build"] in ("big", "vee") and "build" not in o and (L["fem"] or q % 3): L["build"] = "stocky"
    if ex == 0: L["bag"] = [(96, 72, 84), (150, 90, 60), (210, 80, 90), (60, 120, 130)][q % 4]
    elif ex == 1 and L["cut"] != "hoodie": L["scarf"] = [(224, 96, 80), (240, 190, 80), (90, 160, 190), (150, 110, 190)][q % 4]
    elif ex == 3 and not L.get("hat"): L["phones"] = q % 2 == 0
    P = dict(POSES("walk", t * 1.35, seed) if walk > .05 else POSES("sit", t, seed) if sit else POSES("stand", t, seed))
    if dance > .05: D = POSES(["groove", "hipshake", "hands_up", "twirl", "groove"][q % 5], t, 0); P = {k: (P.get(k, 0) + (D.get(k, 0) - P.get(k, 0)) * dance) if not isinstance(D.get(k, 0), tuple) else tuple(a + (b - a) * dance for a, b in zip(P[k], D[k])) for k in set(P) | set(D)}
    for k, sd, a in (("af", -1, arms[0]), ("an", 1, arms[1])):
        a = a + 5 * math.sin(t * 3 + seed + sd); z = clamp((a - 25) / 30); up = clamp((a + 20) / 60); u_ = a + 90 - 12 * up - 10 * z; f_ = a + 90 + (28 if a < 20 else 18) * (1 if a > -75 else -.4) + 6 * z; f_ = 168 + (f_ - 168) * .25 if f_ > 168 and a < 80 else f_; P[k] = (sd * u_, sd * f_)
    if "hands_up" in face: face = "open"
    F = dict(expr(face)); F["tilt"] += brow * .9; F["brow"] += -3 * max(0, brow) + 3 * max(0, -brow)
    if face == "flat" and brow < -.5: F["curve"] = -.55
    if eyes_ == "shock": F = dict(EXPR["shock"] if face in ("o", "open") else dict(F, top=-.05, pup=.6, brow=12))
    view = "q" if walk > .05 or flip or q % 3 == 1 and not dance else "front"; g = ["open" if a > 25 else "relax" for a in arms]
    if hold: g[1] = "hold"
    figure(p, x, y, s, L, P, view, t=t, k=seed * 1.7, flip=flip, face=F, eyes={"shock": "open"}.get(eyes_, eyes_), look=look[0], lookv=look[1], talk=talk, hold=(lambda z, a, b, c: hold(z, a, b)) if hold else None, gest=(g[1], g[0]), yaw=look[0] * 26 + (16 if view == "q" else 0) + 4 * math.sin(t * .8 + seed), pitch=look[1] * .5)
