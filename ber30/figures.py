"""The new cast: people with real proportions and a skeleton, seen from the side, three quarters, front or back.
    figure(p, x, y, s, who(seed), pose="walk", view="side", t=t)
(x, y) = the floor under the feet (or the seat, when the pose sits). s = 1 is a person 400 px tall. flip=True looks left.
Pose = angles in degrees of each bone, 0 = hanging down, 90 = pointing forward (right), 180 = up, negative = backwards / left. Keys:
    lean, head · an, af = near and far arm (upper, fore) · ln, lf = near and far leg (thigh, shin) · up = jump · sit = True
In front and back views n is the arm or leg on the right of the picture. POSES holds the ready-made ones; pose may also be a dict (missing keys = standing).
Light them with llum.lit; nothing here knows about the scene."""
import functools, math, random
import skia
from .common import clamp
from .toonkit import INK, WHITE, RED, YEL, SKINS, dark, grad, inside, light, mix, ol, poly, soft, spline

def d2(a, L): a = math.radians(a); return math.sin(a) * L, math.cos(a) * L
def _samp(pts, n=9):
    """Points along a smooth curve through pts."""
    if len(pts) < 3: (a, b), (c, d) = pts; return [(a + (c - a) * k / n, b + (d - b) * k / n) for k in range(n + 1)]
    o = []; m = len(pts); g = lambda i: pts[max(0, min(m - 1, i))]
    for i in range(m - 1):
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        for k in range(n):
            u = k / n; o.append(tuple(.5 * (2 * b[q] + (c[q] - a[q]) * u + (2 * a[q] - 5 * b[q] + 4 * c[q] - e[q]) * u * u + (3 * b[q] - a[q] - 3 * c[q] + e[q]) * u ** 3) for q in (0, 1)))
    return o + [pts[-1]]
def taper(pts, ws, n=9, end=True, start=True):
    """A limb: smooth line whose width changes along ws."""
    S = _samp(pts, n); N = len(S) - 1; L, R = [], []
    for i, (x, y) in enumerate(S):
        a, b = S[max(0, i - 1)], S[min(N, i + 1)]; h = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; nx, ny = -(b[1] - a[1]) / h, (b[0] - a[0]) / h; u = i / N * (len(ws) - 1); k = min(int(u), len(ws) - 2); w = (ws[k] + (ws[k + 1] - ws[k]) * (u - k)) / 2; L.append((x + nx * w, y + ny * w)); R.append((x - nx * w, y - ny * w))
    (x0, y0), (x1, y1) = S[0], S[-1]; q = skia.Path(); q.addPoly([skia.Point(*z) for z in L + R[::-1]], True); q = skia.Simplify(q) or q
    for (a, b), w in ((((x0, y0), ws[0]),) if start else ()) + ((((x1, y1), ws[-1]),) if end else ()): q = skia.Op(q, skia.Path().addCircle(a, b, w / 2), skia.PathOp.kUnion_PathOp) or q
    return q
def part(p, d, c, w=3.2, sh=.34, side=1):
    """One solid piece: colour, soft shade on one side, light on the other, thin outline in its own colour."""
    p.path(d, None, ol(c), w * 2); p.c.drawPath(d, p.paint(c)); b = d.getBounds(); m = min(b.width(), b.height()); q = max(4, min(26, m * .34))
    with inside(p, d): p.c.save(); p.c.translate(-side * q * .8, -q * .35); p.c.drawPath(d, p.paint(dark(c, .55), sh, w=q * 1.6, blur=q * .45)); p.c.translate(side * q * 1.75, q * .9); p.c.drawPath(d, p.paint(light(c, .55), .30, w=q * .7, blur=q * .3)); p.c.restore()

# ------------------------------------------------------------------ who
HAIR = [(46, 34, 38), (92, 58, 40), (150, 92, 52), (222, 176, 104), (34, 30, 42), (178, 72, 44), (120, 74, 62), (236, 224, 200)]
CLOTH = [(196, 62, 70), (44, 96, 150), (232, 172, 62), (48, 128, 104), (112, 74, 150), (226, 116, 72), (232, 226, 214), (38, 40, 56), (214, 110, 146), (92, 140, 170)]
def who(seed, **k):
    """A person: look decided by the seed; override anything: skin, hair, style, top, cut, sleeve, bottom, legs, shoe, tall, wide, beard, lips, glasses, earring."""
    r = random.Random(seed * 131 + 5); fem = r.random() < .5
    L = dict(skin=SKINS[r.randrange(6)], hair=HAIR[r.randrange(8)], style=r.choice(["bob", "long", "bun", "pony", "curly", "afro", "wavy"] if fem else ["short", "fade", "curly", "buzz", "quiff", "bun", "short"]), top=CLOTH[r.randrange(10)],
             cut=r.choice(["tank", "crop", "dress", "jacket", "sequin", "shirt", "tee"] if fem else ["tee", "shirt", "jacket", "hoodie", "tank", "tee"]), legs=[(48, 60, 98), (36, 34, 46), (120, 104, 84), (70, 76, 92), (150, 158, 176)][r.randrange(5)], bottom=r.choice(["skirt", "wide", "slim", "shorts"] if fem else ["slim", "wide", "slim", "shorts"]),
             shoe=[(240, 238, 234), (40, 36, 46), (190, 56, 60), (230, 190, 80)][r.randrange(4)], heel=fem and r.random() < .4, tall=.94 + .14 * r.random(), wide=.92 + .2 * r.random(), beard=not fem and r.random() < .45, lips=(190, 60, 70) if fem else None, glasses=r.random() < .18, earring=fem or r.random() < .2, iris=[(92, 60, 40), (70, 110, 130), (84, 110, 70)][r.randrange(3)], seed=seed)
    L.update(k); return L
SLEEVE = dict(tank=0, crop=0, dress=0, sequin=.42, tee=.55, shirt=.62, jacket=1, hoodie=1, puffer=1, coat=1, knit=1, vest=1)

# ------------------------------------------------------------------ poses
def POSES(name, t, k=0.0):
    """Poses that move. k shifts the phase so two people never do the same thing at once."""
    w = t * 6.6 + k * 2.1; sn, cs = math.sin(w), math.cos(w); sl = math.sin(t * 1.6 + k * 2.4)
    return dict(
        stand=dict(lean=1.5 * sl, head=2 * sl, an=(6, 12), af=(-4, 10), ln=(4, -2), lf=(-5, -8)),
        walk=dict(lean=5, head=-2, an=(-30 * sn, -30 * sn + 26), af=(30 * sn, 30 * sn + 26), ln=(28 * sn, 28 * sn - 22 * max(0, -cs) - 6), lf=(-28 * sn, -28 * sn - 22 * max(0, cs) - 6), up=5 * abs(cs)),
        tired=dict(lean=14 + 3 * sl, head=20 + 3 * sl, an=(8 + 4 * sl, 14), af=(16, 22), ln=(12, -8), lf=(-4, -16)),
        groove=dict(lean=8 * sn, head=-10 * sn, an=(50 + 20 * sn, 128 + 20 * sn), af=(20 - 24 * sn, 104 - 14 * sn), ln=(16 + 8 * sn, -18 + 4 * sn), lf=(-10 + 8 * sn, -34 + 6 * sn)),
        hipshake=dict(lean=-7 * sn, head=8 * sn, an=(58, 172 + 12 * sn), af=(-62, -20 + 14 * sn), ln=(9 + 12 * sn, -4), lf=(-9 + 12 * sn, 4)),
        hands_up=dict(lean=4 * sn, head=-8 + 5 * sn, an=(150 + 10 * sn, 172 + 14 * sn), af=(-150 + 10 * sn, -170 + 14 * sn), ln=(10, 2), lf=(-12, -6), up=22 * abs(sn)),
        point=dict(lean=-6 + 2 * sn, head=-8, an=(140, 158 + 5 * sn), af=(-34, 40), ln=(14, 2), lf=(-14, -12)),
        twirl=dict(lean=-4, head=12 * sn, an=(166, 196), af=(-78, -66 + 10 * sn), ln=(4, 2), lf=(-30 - 6 * sn, -92 - 10 * sn)),
        jump=dict(lean=-3, head=-10, an=(140, 160), af=(-128, -150), ln=(40, -58), lf=(-30, -104), up=70 * abs(sn) + 10),
        phone=dict(lean=2, head=18, an=(16, 122 + 2 * sl), af=(10, 108), ln=(5, -2), lf=(-6, -9)),
        talk=dict(lean=3 * sl, head=5 * math.sin(t * 2.3 + k), an=(26, 116 + 18 * math.sin(t * 3.1 + k)), af=(4, 30), ln=(6, 0), lf=(-7, -8)),
        drink=dict(lean=-3 + 2 * sl, head=-4 + 3 * sl, an=(34, 138 + 6 * sl), af=(6, 24), ln=(8, 0), lf=(-6, -8)),
        lean_wall=dict(lean=-9, head=8 + 3 * sl, an=(8, 74), af=(20, 96), ln=(26, 12), lf=(38, -50)),
        sit=dict(sit=True, lean=-3 + 1.5 * sl, head=3 * sl, an=(28, 78), af=(36, 84), ln=(86, 4), lf=(80, -6)),
        sit_edge=dict(sit=True, lean=-14 + 2 * sl, head=2 * sl, an=(-30, -14), af=(-38, -22), ln=(78, 14 + 10 * math.sin(t * 2 + k)), lf=(72, -4 + 10 * math.sin(t * 2 + k + 2))),
        asleep=dict(sit=True, lean=-9 + 1.6 * math.sin(t * 1.3 + k), head=-24 + 2 * math.sin(t * 1.3 + k), an=(16, 62), af=(26, 72), ln=(82, 12), lf=(74, 2)),
        nod=dict(sit=True, lean=9 + 1.6 * math.sin(t * 1.3 + k), head=34 + 9 * max(0, math.sin(t * 1.3 + k)) ** 3, an=(24, 70), af=(32, 76), ln=(84, 6), lf=(78, -4)),
        crouch=dict(lean=38 + 4 * sn, head=-16, an=(110, 150), af=(80, 140), ln=(92, -34), lf=(66, -64)),
        hug=dict(lean=8 + 2 * sl, head=16, an=(74, 100), af=(66, 112), ln=(8, 2), lf=(-10, -10)),
        pole=dict(lean=-5 + 3 * math.sin(t * 2.2 + k), head=10 + 5 * sl, an=(150, 172), af=(-8, 8), ln=(12, -4), lf=(-12, -10)),
        drum=dict(lean=-4, head=4 * sn, an=(24, 92 + 26 * sn), af=(14, 92 - 26 * sn), ln=(14, 2), lf=(-10, -14)),
        fork=dict(lean=4, head=-10, an=(34 + 5 * sn, 102 + 5 * sn), af=(74 + 5 * sn, 132 + 5 * sn), ln=(30 + 10 * sn, -4), lf=(-24, -44)),
    )[name]

# ------------------------------------------------------------------ the drawing
SH, NK, TH, SN, UA, FA = 104, 18, 98, 94, 62, 60          # spine, neck, thigh, shin, upper arm, forearm
def bones(L, P, view):
    """Joint positions, hip at (0, 0)."""
    side = view == "side"; q = view == "q"; w = L["wide"]; hs = 4 if side else 15 if q else 21; ss = 5 if side else 31 if q else 44; J = {}
    le = P.get("lean", 0); ux, uy = math.sin(math.radians(le)), -math.cos(math.radians(le)); J["neck"] = (ux * SH, uy * SH); nx, ny = -uy, ux
    for k, sd in (("n", 1), ("f", -1)):
        hx = sd * hs * w; a, b = P.get("l" + k, (4 * sd, 0)); m = d2(a, TH); e = d2(b, SN); J["h" + k] = (hx, 4); J["k" + k] = (hx + m[0], 4 + m[1]); J["a" + k] = (hx + m[0] + e[0], 4 + m[1] + e[1])
        sx = sd * ss * w * (1 if not q else (.9 if sd > 0 else 1.0)); o = 12; S = (J["neck"][0] + nx * sx - ux * o, J["neck"][1] + ny * sx - uy * o); a, b = P.get("a" + k, (6 * sd, 10)); m = d2(a, UA); e = d2(b, FA); J["s" + k] = S; J["e" + k] = (S[0] + m[0], S[1] + m[1]); J["w" + k] = (S[0] + m[0] + e[0], S[1] + m[1] + e[1]); J["ang" + k] = b
    hd = le * .5 + P.get("head", 0); J["ha"] = hd; vx, vy = math.sin(math.radians(hd)), -math.cos(math.radians(hd)); J["head"] = (J["neck"][0] + vx * (NK + 32), J["neck"][1] + vy * (NK + 32)); return J
def facing(P):
    """A pose made for the side view, opened out for front and back: each arm and leg stays on its own side."""
    P = dict(P)
    for k, sd in (("an", 1), ("af", -1), ("ln", 1), ("lf", -1)):
        if k in P and sd * sum(P[k]) < 0: P[k] = tuple(-a for a in P[k])
    return P
def figure(p, x, y, s=1.0, L=None, pose="stand", view="side", t=0.0, k=0.0, flip=False, face="smile", eyes="open", look=0.0, talk=0.0, hold=None, hold_f=None, arms_back=False, extra=None, **over):
    """hold(p, x, y, angle) draws what the near hand carries, hold_f the far one. face: smile | open | flat | sad | o | kiss | snore · eyes: open | closed | happy | wide · extra(p, joints) draws on top. Returns the joints in screen pixels."""
    L = L if isinstance(L, dict) else who(L or 0); L = dict(L, **over) if over else L; P = POSES(pose, t, k) if isinstance(pose, str) else pose; P = facing(P) if view in ("front", "back") else P; J = bones(L, P, view); sit = P.get("sit"); K = s * L["tall"]
    low = 0 if sit else max(J["an"][1], J["af"][1]) + 14 + (12 if L.get("heel") else 0) + P.get("up", 0); fr = view in ("front", "back"); sk, tp, lg = L["skin"], L["top"], L["legs"]; cut = L["cut"]
    with p.at(x, y, K, sx=-1 if flip else 1):
        p.c.translate(0, -low)
        far = lambda c: dark(c, .16) if not fr else c
        def leg(k_, c):
            h, kn, a = J["h" + k_], J["k" + k_], J["a" + k_]; b = L["bottom"]; W_ = (46, 35, 26, 27, 17); toe = 1 if not fr else (.35 if k_ == "n" else -.35); cloth = far(c) if k_ == "f" else c; skn = far(sk) if k_ == "f" else sk
            bare = b in ("skirt", "shorts", "dress")
            if bare or b == "slim" and L.get("ankle"): part(p, taper([h, kn, a], W_), skn)
            foot(a, toe, k_)
            if b == "wide": m = ((kn[0] + a[0]) / 2, (kn[1] + a[1]) / 2); part(p, taper([h, kn, m, (a[0], a[1] - 2)], (50, 45, 48, 54, 56), end=False), cloth); folds(kn, cloth, 22)
            elif b == "slim": part(p, taper([h, kn, (a[0], a[1] - 4)], (48, 39, 31, 30, 24), end=False), cloth); folds(kn, cloth, 16); p.line([(a[0] - 11, a[1] - 5), (a[0] + 11, a[1] - 5)], light(cloth, .28), 5, .7)
            elif b == "shorts": m = (h[0] + (kn[0] - h[0]) * .72, h[1] + (kn[1] - h[1]) * .72); part(p, taper([h, m], (52, 56), end=False), cloth)
        def folds(q, c, w): [p.curve([(q[0] - w * .6, q[1] + z), (q[0] - 2, q[1] + z + 5), (q[0] + w * .5, q[1] + z - 1)], None, dark(c, .45), 2.6, .55) for z in (-7, 3, 12)]
        def foot(a, toe, k_):
            c = far(L["shoe"]) if k_ == "f" else L["shoe"]; ax, ay = a; b = P.get("l" + k_, (0, 0))[1]; r = 0 if sit or P.get("flat") else clamp(-b / 60) * 58
            with p.at(ax, ay, 1, rot=r, sx=1 if toe >= 0 else -1):
                if fr: part(p, spline([(-12, -4), (-14, 10), (0, 16), (14, 10), (12, -4)], True), c); p.line([(-12, 12), (12, 12)], light(c, .5), 3.5); return
                if L.get("heel"): part(p, spline([(-11, -10), (6, -8), (26, 14), (44, 22), (40, 27), (18, 25), (-2, 10), (-10, 12)], True), c); p.poly([(-12, 6), (-5, 8), (-9, 27), (-13, 27)], c, ol(c), 3); return
                if L.get("bare"): part(p, spline([(-12, -8), (8, -8), (24, 4), (40, 9), (40, 15), (-12, 15), (-15, 6)], True), far(sk) if k_ == "f" else sk, 2.6); [p.line([(z, 3 + .12 * (z - 24)), (z + 1.5, 10)], ol(sk), 1.6, .7) for z in (26, 31, 36)]; return
                part(p, spline([(-13, -10), (8, -11), (20, -1), (38, 5), (42, 13), (-14, 13), (-16, 3)], True), c); p.rr(-17, 9, 43, 16, 4, (250, 248, 244), ol(c), 2.6); [p.line([(6 + 6 * z, -7 + 5 * z), (12 + 6 * z, -10 + 5 * z)], (250, 250, 250) if sum(c) < 500 else (90, 90, 110), 2.6) for z in range(3)]
        def arm(k_, holder):
            S, E, Wr = J["s" + k_], J["e" + k_], J["w" + k_]; b = J["ang" + k_]; f = k_ == "f" and not fr; skn = far(sk) if f else sk; c = far(tp) if f else tp; q = L.get("sleeve", SLEEVE[cut]); hx, hy = Wr[0] + d2(b, 9)[0], Wr[1] + d2(b, 9)[1]
            if q < 1: part(p, taper([S, E, Wr], (25, 22, 18, 19, 13)), skn, 2.8)
            hand(hx, hy, b, skn, k_)
            if q >= 1: u = 40 if cut in ("puffer", "coat") else 33; part(p, taper([S, E, (Wr[0] - d2(b, 3)[0], Wr[1] - d2(b, 3)[1])], (u, u - 2, u - 5, u - 6, u - 8), end=False), c); folds(E, c, 13); n = d2(b + 90, 12); p.line([(Wr[0] - n[0], Wr[1] - n[1]), (Wr[0] + n[0], Wr[1] + n[1])], dark(c, .3), 7)
            elif q > 0: g = q * 2; m = (S[0] + (E[0] - S[0]) * min(1, g * .8), S[1] + (E[1] - S[1]) * min(1, g * .8)); part(p, taper([S, m], (34, 34), end=False), c)
            if L.get("band") and q < 1: n = d2(b + 90, 9); m = (Wr[0] - d2(b, 8)[0], Wr[1] - d2(b, 8)[1]); p.line([(m[0] - n[0], m[1] - n[1]), (m[0] + n[0], m[1] + n[1])], L["band"], 6)
            if holder: holder(p, hx + d2(b, 8)[0], hy + d2(b, 8)[1], b)
        def hand(hx, hy, b, c, k_):
            with p.at(hx, hy, 1, rot=-b):
                part(p, spline([(-9, -8), (9, -8), (11, 6), (8, 20), (-7, 21), (-10, 7)], True), c, 2.6); p.limb([(8 if k_ == "n" else -8, -2), (14 if k_ == "n" else -14, 9)], c, 6, ol(c), 2); [p.line([(z, 11), (z * .9, 19)], ol(c), 1.8, .7) for z in (-3, 2.5)]
        def torso():
            N = J["neck"]; le = P.get("lean", 0); w = L["wide"]
            with p.at(0, 0, 1, rot=le):
                if view == "side": B = [(-14, -SH + 2), (8, -SH + 2), (24 * w, -SH + 34), (22 * w, -48), (25 * w, -14), (23 * w, 14), (-24 * w, 14), (-27 * w, -10), (-19 * w, -46), (-28 * w, -78)]
                elif view == "q": B = [(-14, -SH + 2), (12, -SH + 2), (38 * w, -SH + 14), (33 * w, -56), (28 * w, -34), (33 * w, 12), (-32 * w, 12), (-28 * w, -34), (-38 * w, -62), (-42 * w, -SH + 16)]
                else: B = [(-15, -SH + 1), (15, -SH + 1), (50 * w, -SH + 13), (42 * w, -58), (33 * w, -34), (38 * w, 12), (-38 * w, 12), (-33 * w, -34), (-42 * w, -58), (-50 * w, -SH + 13)]
                b = L["bottom"]; bc = tp if cut == "dress" else lg; back = view == "back"; hem = 10 if cut in ("jacket", "coat", "hoodie", "puffer") else 0 if cut != "coat" else 40; D = skia.Op(spline(B, True), skia.Path().addRect(skia.Rect.MakeLTRB(-120, -200, 120, hem)), skia.PathOp.kIntersect_PathOp)
                part(p, D, sk if cut in ("crop", "tank", "dress") else tp, 3)
                with inside(p, D):
                    if cut in ("crop", "tank") : p.rr(-90, -13, 90, 60, 0, bc, None); p.line([(-90, -13), (90, -13)], dark(bc, .4), 4)
                    if cut in ("crop", "tank", "dress"): yb = -38 if cut == "crop" else 2; d = spline([(-52, -SH + 26), (-20, -SH + 34), (4 if view == "side" else 0, -SH + (30 if back else 40)), (22, -SH + 34), (52, -SH + 26), (56, yb), (-56, yb)], True); p.rr(-60, -SH + 40, 60, yb, 0, tp, None); p.path(d, tp, None); [p.line([(sd * 25, -SH + 40), (sd * 21, -SH)], tp, 7) for sd in (-1, 1)]
                    if cut == "crop": p.line([(-60, -38), (60, -38)], dark(tp, .4), 4); not back and p.ell(9 if view != "front" else 0, -22, 2.4, 4, dark(sk, .5), None)
                    if cut in ("sequin",): r = random.Random(L["seed"]); [p.ell(-54 + 9 * i + 4 * (j % 2), -SH + 4 + 9 * j, 4.6, None, mix(dark(tp, .4), WHITE, clamp(.35 + .75 * math.sin(t * 5 + i * 1.7 + j * 2.3))), None) for j in range(11) for i in range(13)]
                    if cut == "shirt": pt = L["seed"] % 3; [(p.ell(-44 + 22 * i + 11 * (j % 2), -SH + 10 + 20 * j, 6, 8, light(tp, .55), None), p.ell(-44 + 22 * i + 11 * (j % 2), -SH + 10 + 20 * j, 3, None, mix(tp, YEL, .6), None)) if pt == 0 else p.line([(-50 + 14 * i, -SH), (-50 + 14 * i, 20)], light(tp, .45), 4, .8) if pt == 1 else p.line([(-60, -SH + 8 + 16 * j), (60, -SH + 8 + 16 * j)], light(tp, .5), 6, .8) for j in range(7) for i in range(6 if pt == 0 else (8 if j == 0 else 0) if pt == 1 else 1)]
                    if cut in ("tee",) and not back and view != "side": p.star(2, -SH + 42, 13, light(tp, .7))
                    if cut in ("jacket", "coat", "vest") and not back: z = 12 if view == "side" else 0; p.poly([(z - 12, -SH - 4), (z + 14, -SH - 4), (z + 22, 20), (z - 8, 20)], light(L.get("under", (226, 222, 214)), .1), dark(tp, .5), 3)
                    if cut == "vest": [p.rr(-70, y0, 70, y0 + 9, 0, (238, 240, 236), None) for y0 in (-SH + 46, -SH + 66)]
                    if cut == "puffer": [p.curve([(-60, -SH + 22 + 20 * j), (0, -SH + 29 + 20 * j), (60, -SH + 22 + 20 * j)], None, dark(tp, .4), 4, .8) for j in range(6)]
                    if cut == "knit": [p.line([(-60 + 12 * i, -SH + 20 + 18 * j + (4 if i % 2 else -4)) for i in range(11)], light(tp, .45), 4, .7) for j in range(6)]
                    [p.curve(q, None, dark(tp, .5), 2.8, .45) for q in ([(-34, -30), (-16, -22), (0, -27)], [(34, -44), (18, -34), (6, -38)], [(-30, -70), (-22, -56), (-26, -44)])]
                p.path(D, None, ol(tp if cut not in ("crop", "tank") else sk), 3)
                if cut == "hoodie": part(p, spline([(-24, -SH + 8), (0, -SH + (22 if not back else 34)), (24, -SH + 8), (20, -SH - 8), (0, -SH - 2), (-20, -SH - 8)], True), light(tp, .1), 2.6)
                if cut in ("shirt", "jacket", "coat", "vest") and not back: [p.poly([(z + sd * 4, -SH + 2), (z + sd * 18, -SH - 8), (z + sd * 21, -SH + 18)], light(tp, .22), ol(tp), 2.6) for z in ((8,) if view == "side" else (0,)) for sd in (-1, 1)]
                if L.get("bag"): c = L["bag"]; p.line([(-26, -SH + 10), (30, -26)], ol(c), 9); p.line([(-26, -SH + 10), (30, -26)], c, 5); part(p, soft([(12, -34), (48, -34), (50, 0), (10, 0)], 7), c, 2.8)
        def skirt():
            b = L["bottom"]
            if b not in ("skirt", "dress") and cut != "dress": return
            c = tp if cut == "dress" else lg; w = L["wide"]; sw = 7 * math.sin(t * 6.6 + k * 2.1 - .6) if not sit else 0; ln = L.get("long", .60); A, B = J["kn"], J["kf"]; hx = lambda q: (J["hn"][0] * (1 - ln) + q[0] * ln, 4 + (q[1] - 4) * ln)
            a, f = hx(A), hx(B); r, l = (a, f) if a[0] >= f[0] else (f, a); z = 28 * w if not fr else 38 * w
            if sit: d = spline([(-z * .9, -12), (z * .6, -14), (r[0] + 6, r[1] - 26), (r[0] + 14, r[1] + 20), (10, 22), (-z, 16)], True)
            else: d = spline([(-z * .86, -12), (0, -16), (z * .86, -12), (max(r[0] + 24, z + 10) + sw, r[1] - 4), (sw * .6 + (r[0] + l[0]) / 2, max(r[1], l[1]) + 12), (min(l[0] - 24, -z - 10) + sw, l[1] - 2)], True)
            part(p, d, c); [p.curve([(q * z * .5, -8), (q * z * .8 + sw * .5, 28), (q * z * 1.0 + sw, 54)], None, dark(c, .5), 3, .5) for q in (-.8, -.1, .6)] if not sit else None
        def hips():
            w = L["wide"]; z = 24 if view == "side" else 32 if view == "q" else 37; c = tp if cut == "dress" else lg
            with p.at(0, 0, 1, rot=P.get("lean", 0) * .5): part(p, spline([(-z * w, -16), (z * w * .9, -16), (z * w, 6), (z * w * .7, 24), (-z * w * .7, 24), (-z * w, 6)], True), c, 2.6)
        # order
        if view != "back" and not (fr and not arms_back): arm("f", hold_f)
        if fr and arms_back: arm("n", hold)
        if view == "back": arm("f", hold_f); arm("n", hold)
        head(p, J, L, view, "behind", t, face, eyes, look, talk, k); hips(); leg("f", lg); leg("n", lg); skirt() if sit else None
        nk = J["neck"]; hd = J["head"]; part(p, taper([(nk[0], nk[1] + 14), (nk[0] * .5 + hd[0] * .5, nk[1] * .5 + hd[1] * .5 + 8)], (27, 24)), dark(sk, .12), 2.8); torso(); None if sit else skirt()
        if cut in ("tank", "crop", "dress", "tee", "sequin"): p.ell(nk[0] + (5 if view == "side" else 0), nk[1] + 7, 15 if view != "side" else 11, 8, dark(sk, .1), None)
        head(p, J, L, view, "front", t, face, eyes, look, talk, k)
        if view == "q" or view == "side": arm("n", hold)
        elif view == "front" and not arms_back: arm("f", hold_f); arm("n", hold)
        if extra: extra(p, J)
    m = -1 if flip else 1; return {a: (x + m * v[0] * K, y + (v[1] - low) * K) for a, v in J.items() if isinstance(v, tuple)}

def head(p, J, L, view, layer_, t, face, eyes, look, talk, k):
    """Head in local space, chin down. layer_: behind (hair that falls behind the body) | front."""
    sk, hr, st = L["skin"], L["hair"], L["style"]; so, ho = ol(sk), ol(hr); side, q, back = view == "side", view == "q", view == "back"; f = 1 if side else .5 if q else 0; sw = 5 * math.sin(t * 6.6 + k * 2.1 - .8)
    def strands(d, n=6, x0=-40, x1=40, y0=-46, y1=70):
        with inside(p, d):
            for z in range(n): u = z / (n - 1); a = x0 + (x1 - x0) * u; p.curve([(a * .4, y0), (a * .95, (y0 + y1) / 2 - 10), (a * 1.05 + sw * .5, y1)], None, light(hr, .28) if z % 2 else dark(hr, .4), 2.6, .6)
    with p.at(*J["head"], 1, rot=J["ha"]):
        if layer_ == "behind":
            if back: return
            if st in ("long", "wavy"): z = -10 * f; e = 8 if st == "wavy" else 0; d = spline([(z - 36, -20), (z - 45 - e, 20), (z - 40, 52), (z - 46 - e + sw, 92), (z - 10 + sw, 100), (z + 30 * (1 - f) + sw, 96), (z + 45 * (1 - f) + 6, 50), (z + 40 * (1 - f) + 10, -10)], True); part(p, d, dark(hr, .12), 2.8); strands(d, 7, z - 40, z + 40, -30, 100)
            if st == "bob": z = -8 * f; d = spline([(z - 38, -16), (z - 47, 22), (z - 38, 46), (z, 44), (z + 40 * (1 - f * .6), 46), (z + 46 * (1 - f * .7), 20), (z + 36, -16)], True); part(p, d, dark(hr, .12), 2.8)
            if st == "afro": part(p, spline([(-58 - 6 * f, 4), (-52, -44), (0, -72), (52, -46), (56 - 14 * f, 0), (40 - 10 * f, 34), (-42 - 6 * f, 38)], True), hr, 3)
            if st == "pony": z = -34 if f else 30; d = spline([(z, -34), (z - 26 * (1 if f else -1), -30 + sw * .4), (z - 34 * (1 if f else -1) + sw, 24), (z - 22 * (1 if f else -1) + sw * 1.6, 66), (z - 12 * (1 if f else -1) + sw, 24), (z + 4, -16)], True); part(p, d, hr, 2.8)
            return
        # the skull
        if side: F = spline([(-30, -8), (-27, -32), (-4, -43), (20, -36), (28, -18), (28, -8), (38, 6), (30, 11), (32, 18), (29, 24), (28, 34), (16, 42), (-2, 34), (-14, 24), (-26, 14)], True)
        elif q: F = spline([(-31, -6), (-27, -32), (0, -43), (26, -34), (33, -8), (31, 14), (22, 34), (10, 42), (-4, 38), (-22, 24)], True)
        else: F = spline([(-33, -6), (-29, -32), (0, -43), (29, -32), (33, -6), (30, 16), (15, 38), (0, 43), (-15, 38), (-30, 16)], True)
        if not side and not back: [part(p, spline([(sd * 32 - 3 * f * 4, -6), (sd * 40 - 3 * f * 4, -8), (sd * 39 - 12 * f, 8), (sd * 32 - 12 * f, 10)], True), sk, 2.4) for sd in ((-1, 1) if view == "front" else (-1,))]
        if back:
            [part(p, spline([(sd * 32, -4), (sd * 40, -8), (sd * 39, 8), (sd * 32, 10)], True), sk, 2.4) for sd in (-1, 1)]; D = {"long": [(-37, -8), (-32, -34), (0, -48), (32, -34), (37, -8), (44, 40), (40 + sw, 92), (sw, 98), (-40 + sw, 92), (-44, 40)], "bob": [(-37, -8), (-32, -34), (0, -48), (32, -34), (37, -8), (45, 28), (30, 44), (0, 46), (-30, 44), (-45, 28)], "afro": [(-58, 0), (-48, -46), (0, -72), (48, -46), (58, 0), (38, 36), (0, 42), (-38, 36)]}.get("long" if st in ("long", "wavy") else st, [(-36, -4), (-31, -33), (0, -46), (31, -33), (36, -4), (28, 20), (14, 30), (0, 32), (-14, 30), (-28, 20)])
            part(p, F, sk, 2.8); d = spline(D, True); part(p, d, hr if st != "buzz" else mix(hr, sk, .3), 3)
            if st in ("afro", "curly"):
                r = random.Random(L["seed"])
                with inside(p, d): [p.curve([(a - 6, b + 2), (a - 1, b - 5), (a + 6, b)], None, light(hr, .34) if z % 2 else dark(hr, .4), 2.6, .7) for z, (a, b) in enumerate((56 * (2 * r.random() - 1), -70 + 104 * r.random()) for _ in range(46))]
            else: strands(d, 7, -40, 40, -46, 60)
            if st == "bun": part(p, spline([(-20, -46), (-14, -70), (12, -70), (20, -46), (0, -38)], True), hr, 3)
            if st == "pony": d = spline([(-10, -30), (10, -30), (18 + sw, 40), (sw * 1.6, 84), (-16 + sw, 40)], True); part(p, d, hr, 3); p.line([(-9, -26), (9, -26)], L["top"], 7)
            hats(p, L, view); return
        part(p, F, sk, 2.8)
        cx = 13 * f if not side else 17; ey = -5; c1 = dark(sk, .35)
        with inside(p, F):
            p.ell(cx + (16 if not side else 2), 13, 11, 7, (232, 92, 92), None, a=.30, blur=5); None if side else p.ell(cx - 18, 13, 11, 7, (232, 92, 92), None, a=.30, blur=5)
            if L["beard"]: bd = [(-30, 0), (-24, 14), (-4, 16), (cx, 13), (cx + 10, 15), (40, 10), (40, 50), (-30, 50)] if not side else [(-14, -4), (-8, 12), (10, 18), (34, 15), (36, 46), (-14, 46)]; p.path(spline(bd, True), hr if st != "buzz" else dark(hr, .1), None, a=.92); p.ell(cx + (5 if side else 0), 26, 9, 4, sk if side else dark(sk, .1), None)
        # features
        bl = (t * .31 + L["seed"] * .37) % 1 < .035; sg = ((-1, 1) if not side else (1,)); gx = 13 if view == "front" else 12.5
        for sd in sg:
            ex = cx + sd * gx - (3 if side else 0) if not side else 17; w = 7.6 * (1 if not q else (.86 if sd > 0 else 1.04)); lx = look * 2.4
            if eyes == "closed" or bl: p.curve([(ex - w, ey), (ex, ey + 4), (ex + w, ey - .5)], None, INK, 3); [p.line([(ex + z * w * .6, ey + 3), (ex + z * w * .8, ey + 6.5)], INK, 1.8) for z in (-1, 0, 1)] if L["lips"] else None
            elif eyes == "happy": p.curve([(ex - w, ey + 3), (ex, ey - 4.5), (ex + w, ey + 3)], None, INK, 3.2)
            else:
                big = 1.35 if eyes == "wide" else 1; e = spline([(ex - w, ey + 1), (ex - w * .3, ey - 5.4 * big), (ex + w * .6, ey - 4.6 * big), (ex + w, ey + 1), (ex + w * .2, ey + 4.8 * big), (ex - w * .6, ey + 3.8 * big)], True); p.path(e, (252, 250, 246), None)
                with inside(p, e): xx = ex + lx + (2.6 if side else 1.4 * f); r = 4.7 if eyes != "wide" else 3.6; p.ell(xx, ey - .4, r, None, L["iris"], dark(L["iris"], .5), 1); p.ell(xx, ey - .4, r * .55, None, INK, None); p.ell(xx - 1.6, ey - 2.4, 1.5, None, WHITE, None); p.rr(ex - w, ey - 9, ex + w, ey - 3.4 * big, 0, dark(sk, .5), None, a=.25)
                p.curve([(ex - w, ey + .5), (ex - w * .3, ey - 5.6 * big), (ex + w * .6, ey - 5 * big), (ex + w + (3 if L["lips"] else 1), ey - (1.5 if L["lips"] else 0))], None, INK, 3.1 if L["lips"] else 2.5); p.curve([(ex - w * .6, ey + 4.6 * big), (ex + w * .3, ey + 5.2 * big)], None, c1, 1.6, .7)
            by = ey - (15 if eyes == "wide" else 12); sd_ = {"sad": -2.6, "o": 0}.get(face, 0); p.curve([(ex - w * 1.05, by + 2.5 - sd_ * sd), (ex, by - 1.5), (ex + w * 1.05, by + 2 + sd_ * sd)], None, dark(hr, .25) if sum(hr) < 560 else dark(hr, .4), 3.6 if not L["lips"] else 2.8)
        if side: p.curve([(29, 11), (32, 10.5)], None, c1, 2.6)
        else: p.curve([(cx + 1, -3), (cx + 5 + 3 * f, 8), (cx + 3 + 3 * f, 11.5), (cx - 2, 11.5)], None, c1, 2.6, .9)
        mx, my = (25, 24) if side else (cx + 1, 23); lp = L["lips"] or dark(sk, .45); W_ = 8 if side else 10
        if face in ("open", "snore"):
            o = (6 + 6 * talk) if face == "open" else 6 + 2 * math.sin(t * 1.3); d = spline([(mx - W_, my - 2), (mx, my - 1), (mx + W_ * (.55 if side else 1), my - 2), (mx + W_ * .5 * (.6 if side else 1), my + o * .8), (mx, my + o), (mx - W_ * .6, my + o * .7)], True); p.path(d, (96, 22, 36), None)
            with inside(p, d): p.rr(mx - 12, my - 3, mx + 12, my + 1.8, 1, (252, 250, 246), None); p.ell(mx, my + o, 6, 4, (222, 92, 100), None)
            p.path(d, None, lp, 2.4)
        elif face == "smile": p.curve([(mx - W_, my - 2), (mx - 1, my + 3.5), (mx + W_ * (.5 if side else 1), my - 2.5)], None, lp, 3.4 if L["lips"] else 2.8)
        elif face == "flat": p.line([(mx - W_ * .7, my), (mx + W_ * (.4 if side else .7), my)], lp, 3)
        elif face == "sad": p.curve([(mx - W_ * .8, my + 3), (mx, my - 1), (mx + W_ * (.4 if side else .8), my + 3)], None, lp, 3)
        elif face == "o": p.ell(mx - (2 if side else 0), my + 1, 4.4, 6, (96, 22, 36), lp, 2.4)
        elif face == "kiss": p.ell(mx + (3 if side else 0), my, 4, 3.4, lp, None)
        if side: part(p, spline([(-9, -7), (0, -9), (2, 3), (-4, 11), (-9, 5)], True), sk, 2.4); p.curve([(-5, -3), (-1, -2), (-3, 5)], None, c1, 1.8, .8)
        if L["earring"]: a, b = (-4, 14) if side else (-34 - 4 * f, 13); p.ell(a, b + 3, 4.2, None, None, (246, 206, 90), 2.2)
        if L["glasses"]: [p.ell((cx + sd * gx) if not side else 18, ey, 10.5, 10, (200, 230, 255), (44, 36, 50), 2.8, a=.35) or p.ell((cx + sd * gx) if not side else 18, ey, 10.5, 10, None, (44, 36, 50), 2.8) for sd in sg]; p.line([(8, ey - 2), (-6, ey - 3)] if side else [(cx - 3, ey - 1), (cx + 3, ey - 1)], (44, 36, 50), 2.8)
        if L.get("shades"): [p.path(soft([(a - 11, ey - 8), (a + 11, ey - 8), (a + 9, ey + 7), (a - 9, ey + 7)], 5), (26, 22, 34), INK, 2.4) for a in [(cx + sd * gx) if not side else 19 for sd in sg]]; [p.line([(a - 6, ey - 4), (a - 1, ey - 5)], WHITE, 2.4, .8) for a in [(cx + sd * gx) if not side else 19 for sd in sg]]; p.line([(8, ey - 4), (-6, ey - 4)] if side else [(cx - 4, ey - 5), (cx + 4, ey - 5)], INK, 3)
        # hair in front
        z = f; hd = None
        if st in ("short", "quiff", "fade", "bun", "pony", "long", "bob", "wavy"):
            if side: hd = [(-34, 6), (-37, -20), (-26, -44), (2, -53), (24, -44), (30, -26), (16, -30), (4, -24), (-4, -8), (-12, -8), (-16, 14), (-26, 20)]
            elif st in ("short", "fade", "quiff"): hd = [(-35 , 0), (-36, -26), (-20, -48), (6, -53), (28 + 4 * z, -42), (36, -22), (34, -4), (29, -18), (14 + 4 * z, -27), (-8, -25), (-25, -14)]
            else: hd = [(-36, 8), (-37, -24), (-20, -47), (4, -52), (28 + 2 * z, -42), (36, -20), (36, 6), (30, -8), (18 + 8 * z, -29), (6, -34), (-14, -24), (-29, -4)]
            if st == "quiff": hd = [(a, b - (12 if a > 0 and b < -36 else 0)) for a, b in hd]
        if hd: d = spline(hd, True); part(p, d, hr, 2.8); strands(d, 6, -30, 34, -54, -6)
        if st == "fade": p.ell(-20 if side else -31, -4, 7 if side else 4, 12, hr, None, a=.35, blur=3)
        if st == "buzz": d = spline([(-34, 0), (-34, -26), (-18, -44), (4, -48), (28, -36), (31, -20), (10, -30), (-14, -26), (-26, -6)], True); p.path(d, hr, None, a=.75); 
        if st in ("curly", "afro"):
            r = random.Random(L["seed"]); a0, a1 = (150, 372) if not side else (118, 330); n = 11
            C = [((40 if st == "afro" else 34) * math.cos(math.radians(a0 + (a1 - a0) * i / n)) - 3 * z, -14 + (42 if st == "afro" else 35) * math.sin(math.radians(a0 + (a1 - a0) * i / n)), 10 + 4 * r.random()) for i in range(n + 1)] + [(-14, -42, 12), (6, -44, 12), (22 - 4 * z, -36, 10), (-4, -34, 10)]
            [p.ell(a, b, c + 2.8, None, ho, None) for a, b, c in C]; [p.ell(a, b, c, None, hr, None) for a, b, c in C]; [p.curve([(a - c * .5, b), (a - c * .1, b - c * .5), (a + c * .4, b - c * .2)], None, light(hr, .35), 2.4, .7) for a, b, c in C]
        if st == "bun": part(p, spline([(-24 * z - 14, -46), (-20 * z - 14, -70), (-20 * z + 12, -72), (-22 * z + 16, -48), (-20 * z, -40)], True), hr, 2.8)
        if st == "pony": p.line([(-37 * (1 if f else -1), -36), (-29 * (1 if f else -1), -22)], L["top"], 7)
        hats(p, L, view)
def hats(p, L, view):
    h = L.get("hat"); c = L.get("hatc", (206, 70, 74)); f = {"side": 1, "q": .5}.get(view, 0)
    if h == "beanie": d = spline([(-40, -14), (-38, -44), (0, -64), (36, -44), (38, -16), (0, -20)], True); part(p, d, c, 2.8); part(p, soft([(-42, -28), (40, -30), (40, -13), (-42, -10)], 7), dark(c, .14), 2.8); [p.line([(-34 + 9 * k, -26), (-34 + 9 * k, -14)], dark(c, .4), 2, .6) for k in range(8)]
    if h == "party": d = poly([(-20, -40), (18, -44), (-10, -98)]); part(p, d, c, 2.8); [p.ell(a, b, 4, None, YEL, None) for a, b in ((-6, -56), (4, -50), (-9, -74))]; p.star(-10, -100, 11, YEL)
    if h == "hood": d = spline([(-44, 34), (-46, -20), (-20, -54), (14, -58), (34, -40), (30 + 4 * f, -28), (6 + 14 * f, -36), (-14 + 12 * f, -18), (-14 + 12 * f, 20), (0 + 6 * f, 44)], True); part(p, d, c, 2.8)
