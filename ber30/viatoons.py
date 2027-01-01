"""Berlin on the move (1 Jan 2027): trabi = a Trabant full of friends comes straight at us down Karl-Marx-Allee · portes = the U-Bahn doors close on Bärli's nose · viaducte = under the elevated U1, the train drowns the one word you needed to hear.
Drawn from photos in assets/photos: Trabant 601 Universal, Frankfurter Tor (two towers, green domes), U-Bahn at Innsbrucker Platz / Frankfurter Tor, viaduct on Oberbaumstraße."""
import functools, math, random
import skia
from .common import W, H, clamp, ease_out, ease_back, prog
from .toonkit import *
from .toonkit import WHITE, YEL, INK, dark, light, mix, ol, poly, soft, spline, inside, layer, grad
from .toonparts import sky, tree, board
from .caricatura import cast, piece, head, op
from .llum import beam, smoke
from . import kiez
from .storytoons import _bump, smooth, bear, fig, TALK
from .carestoons import alt, coses, bafarada, DAY, NIT
R = random.Random
def cap(p, x, y, s, name, t, face="smile", yaw=10, talk=0, pitch=0, **o):
    """Only the head of somebody of the cast, centred on (x, y)."""
    with p.at(x, y, s): K = cast(name); [head(p, dict(head=(0, 0), ha=0), K, yaw=yaw, pitch=pitch, layer_=l, t=t, face=face, talk=talk, **o) for l in ("behind", "front")]

# ------------------------------------------------------------------ 1. the Trabi
def _tor(p, x, y, s, day, dx=1):
    """One of the two towers of Frankfurter Tor with its long block."""
    c = mix((96, 88, 128), (226, 214, 190), day); w_ = mix((255, 214, 130), (120, 140, 160), day)
    with p.at(x, y, s, sx=dx):
        p.rr(60, -230, 620, 0, 0, c, INK, 5); p.rr(54, -244, 630, -226, 3, light(c, .2), INK, 4); [p.rr(84 + 42 * i, -206 + 46 * j, 102 + 42 * i, -178 + 46 * j, 2, w_ if day > .5 or (i * 5 + j * 3) % 4 else dark(c, .3), INK, 2.4) for i in range(13) for j in range(4)]
        p.rr(-78, -420, 78, 0, 0, light(c, .06), INK, 5); p.rr(-88, -434, 88, -416, 3, light(c, .25), INK, 4); [p.rr(-56 + 40 * i, -396 + 44 * j, -38 + 40 * i, -366 + 44 * j, 2, w_ if day > .5 or (i + j) % 3 else dark(c, .3), INK, 2.4) for i in range(3) for j in range(8)]
        p.rr(-52, -470, 52, -434, 2, c, INK, 4); p.rr(-44, -560, 44, -470, 2, dark(c, .2), INK, 4); [p.rr(-42 + 20 * i, -556, -33 + 20 * i, -472, 1, light(c, .4), INK, 2.4) for i in range(5)]; p.rr(-52, -574, 52, -556, 3, light(c, .2), INK, 4); p.rr(-34, -606, 34, -574, 2, c, INK, 4)
        p.path(spline([(-38, -606), (-30, -644), (0, -662), (30, -644), (38, -606)], False), mix((70, 120, 130), (110, 190, 160), day), INK, 5); p.rr(-7, -686, 7, -658, 2, mix((70, 120, 130), (110, 190, 160), day), INK, 3); p.line([(0, -686), (0, -716)], INK, 5)
def trabi(p, lt, dur, v, t, first):
    """A Trabant full of friends rattles towards us from Frankfurter Tor, half a flat on its roof, Bärli at the wheel; at `at` it breaks down in a cloud and a sign says `diu`. qui: three passengers (next to him, back left, back right) · preu: on the number plate · at=None: it never stops · nit · color."""
    at = v.get("at", dur * .62); go = at is None or lt < at; day = 0.0 if v.get("nit") else 1.0; d_ = lt if go else at; N = v.get("qui", ["oma", "punk", "wg"]); c = tuple(v.get("color", (150, 206, 214))); hz = 1010; dead = 0 if go else lt - at
    if day: p.rr(0, 0, W, H, 0, grad(0, hz, (104, 182, 236), (250, 236, 212)), None); [p.ell((120 + 560 * k + 10 * lt + a) % 1300 - 80, 420 + 130 * (k % 2) + b, r_, None, WHITE, None, a=.9) for k in (0, 1, 2) for a, b, r_ in ((0, 0, 42), (54, -16, 54), (112, 4, 38))]
    else: sky(p, 0)
    zo = 1.16 - .10 * clamp(d_ / dur); [_tor(p, 540 + sd * 330 * zo, hz, .74 * zo, day, sd) for sd in (-1, 1)]; kiez.tv_far(p, 560, hz, .5, not day)
    p.rr(0, hz - 4, W, H, 0, grad(hz, H, mix((70, 62, 100), (176, 172, 176), day), mix((44, 38, 72), (128, 124, 134), day)), None); p.poly([(470, hz), (610, hz), (1500, H), (-420, H)], mix((58, 52, 86), (116, 114, 126), day), None)
    for k in range(15): u = ((k + d_ * 2.6) % 15) / 15; q = u ** 2.6; y = hz + (H - hz) * q; h_ = 4 + 74 * q; [p.poly([(x0 + (a - 540) * q, y), (x0 + (a - 540) * q + 4 + 34 * q, y), (x0 + (b - 540) * q + 4 + 44 * q, y + h_), (x0 + (b - 540) * q - 6 * q, y + h_)], mix((170, 160, 200), (246, 244, 238), day), None) for x0, a, b in ((500, 30, 0), (572, 1010, 1046))]
    for k in range(7):          # trees and lamps run past on both sides
        u = ((k + d_ * 1.5) % 7) / 7; q = u ** 2.4; y = hz + 560 * q; s = .12 + 1.5 * q
        for sd in (-1, 1):
            x = 540 + sd * (120 + 860 * q)
            if -240 < x < W + 240: (tree(p, x, y, s * 1.0, **({} if day else {})) if k % 2 == 0 else kiez.fanal(p, x, y, s * .8, t, not day, -sd))
    jx, jy = (3 * math.sin(t * 31), 5 * abs(math.sin(t * 15))) if go else (14 * math.exp(-5 * dead) * math.sin(dead * 60), 0); s = .95 + .17 * smooth(clamp(d_ / (at or dur))); x, y = 540 + 26 * math.sin(d_ * 1.1) + jx, 1500 - jy; am = DAY if day else NIT
    p.ell(x, y + 4, 400 * s, 26, (16, 10, 40), None, a=.4, blur=8)
    GL = grad(-560, -360, (196, 224, 236) if day else (70, 84, 130), (120, 156, 184) if day else (36, 40, 84))
    with p.at(x, y, s, rot=1.2 * math.sin(t * 13) * go):
        # what they carry on the roof
        with p.at(0, -596, rot=1.6 * math.sin(t * 12 + .6) * go):
            piece(p, soft([(-250, -50), (238, -56), (244, -6), (-254, -2)], 18), (240, 232, 214), 6); [p.line([(q, -52), (q + 4, -4)], (210, 130, 130), 5) for q in range(-220, 230, 40)]          # mattress
            piece(p, soft([(-226, -150), (-90, -150), (-90, -52), (-226, -52)], 10), (120, 78, 54), 6); p.rr(-212, -138, -128, -66, 8, (60, 80, 90), INK, 5); p.line([(-200, -128), (-180, -76)], WHITE, 6, .4); [p.ell(-108, -124 + 22 * q, 7, None, (230, 190, 90), INK, 3) for q in range(3)]; p.line([(-180, -150), (-216, -206)], INK, 5); p.line([(-150, -150), (-120, -200)], INK, 5)          # old TV
            sw = 10 * math.sin(t * 9); piece(p, soft([(60, -96), (128, -96), (118, -52), (70, -52)], 5), (206, 110, 74), 5); [p.path(spline([(94, -96), (94 + a * .5 - 9, -150), (94 + a + sw, -196 - 22 * (a == 0)), (94 + a * .5 + 9, -144)], True), (64, 156, 92), INK, 4.4) for a in (-64, -34, 0, 34, 64)]; piece(p, spline([(150, -56), (150, -104), (196, -112), (226, -92), (226, -56)], True), (226, 84, 96), 5)
            [p.line([(q, -2), (q * .96, -58)], (70, 60, 90), 6) for q in (-60, 30)]
        piece(p, soft([(-250, -372), (-196, -584), (196, -584), (250, -372)], 40), light(c, .1), 8); p.path(soft([(-216, -378), (-172, -556), (172, -556), (216, -378)], 30), GL, INK, 6)
        with inside(p, soft([(-216, -378), (-172, -556), (172, -556), (216, -378)], 30)):
            fb = ["laugh", "open", "smile"] if go else ["shock", "scream", "o"]; [cap(p, a, -470 + 5 * math.sin(t * 14 + i), .74, N[1 + i], t + i, fb[1 + i], yaw=14 * math.sin(t + i) - 8 * (1 if i else -1), talk=.5 + .5 * math.sin(t * 11 + i) if go and i == 0 else 0) for i, a in ((0, -42), (1, 52)) if len(N) > 1 + i]
            cap(p, -116, -432 + 6 * math.sin(t * 15 + 1), 1.02, N[0], t, fb[0], yaw=12); bear(p, 122, -258 + 4 * math.sin(t * 15), 250, v.get("cara", "star") if go else "shock", (250, -70), (-.2, .1), TALK[0], 0, v.get("roba", "tracksuit"), None, None, t, **am, sh=0)
            p.ell(118, -366, 62, 54, None, (34, 30, 46), 11); p.poly([(-170, -600), (-110, -600), (-190, -360), (-250, -360)], WHITE, None, a=.18)
        p.line([(-120, -374), (-20, -420)], INK, 6); p.line([(40, -374), (140, -420)], INK, 6); [piece(p, soft([(sd * 236, -420), (sd * 296, -424), (sd * 296, -372), (sd * 242, -370)], 10), (50, 48, 62), 5) for sd in (-1, 1)]
        [p.rr(sd * 232 - 46, -80, sd * 232 + 46, 0, 18, (32, 30, 40), INK, 6) for sd in (-1, 1)]
        hood = 0 if go else ease_back(prog(lt, at, .25)); B = spline([(-262, -364), (-322, -300), (-344, -200), (-340, -74), (0, -60), (340, -74), (344, -200), (322, -300), (262, -364), (0, -378)], True); piece(p, B, c, 9)
        with inside(p, B): p.ell(0, -372, 210, 90, light(c, .3), None, a=.6); p.rr(-400, -120, 400, -40, 0, dark(c, .12), None, a=.6)
        if hood > 0: p.path(soft([(-196, -346), (196, -346), (190, -250), (-190, -250)], 12), (44, 40, 54), INK, 6)
        p.c.save(); p.c.translate(0, -352); p.c.scale(1, 1 - 1.55 * hood); p.path(spline([(-206, 0), (-224, 96), (0, 116), (224, 96), (206, 0)], False), light(c, .08), INK, 6); hood < .5 and p.path(spline([(-20, 74), (0, 92), (20, 74), (0, 62)], True), (236, 240, 244), INK, 4); p.c.restore()
        GR = soft([(-176, -226), (176, -226), (166, -140), (-166, -140)], 16); piece(p, GR, (222, 226, 232), 6); [p.line([(-168, -212 + 14 * q), (168, -212 + 14 * q)], (120, 124, 140), 5) for q in range(6)]; [p.line([(-140 + 40 * q, -224), (-138 + 39 * q, -142)], (120, 124, 140), 4) for q in range(8)]
        for sd in (-1, 1): p.ell(sd * 256, -226, 56, None, (226, 230, 236), INK, 8); p.ell(sd * 256, -226, 41, None, (255, 250, 222), INK, 4); p.glow(sd * 256, -226, 210 if not day else 130, (255, 244, 196), .75 if not day else .4); [p.line([(sd * 256 - 22 + 14 * q, -258), (sd * 256 - 22 + 14 * q, -194)], (226, 220, 190), 3) for q in range(4)]; p.rr(sd * 256 - 30, -152, sd * 256 + 30, -126, 7, (246, 150, 40), INK, 5)
        piece(p, soft([(-360, -112), (360, -112), (364, -58), (-364, -58)], 20), (216, 220, 228), 8); p.rr(-142, -106, 142, -44, 8, WHITE, INK, 6); p.text(0, -73, v.get("preu", "B·ÄR 30"), 52, INK, max_w=250)
    if go: [p.ell(x + sd * (330 + 110 * u), y - 10 - 90 * u, 20 + 50 * u, None, (206, 206, 218), None, a=.5 * (1 - u), blur=5) for k in range(5) for sd in (-1, 1) for u in [((t * 1.1 + k / 5) % 1)]]
    else:
        for k in range(9): u = (dead * .7 + k / 9) % 1; on = clamp(dead * 3); p.ell(x + 190 * math.sin(k * 2.4) * (.3 + u), y - 340 * s - 520 * u, (40 + 110 * u), None, (232, 232, 240), None, a=.62 * (1 - u) * on, blur=8)
        e = ease_back(prog(lt, at + .15, .3)); e > 0 and board(p, 540, 770, v.get("diu", "PANNE!"), 1.75, YEL, INK, e, -5, w=230)

# ------------------------------------------------------------------ 2. Zurückbleiben, bitte
def portes(p, lt, dur, v, t, first):
    """Nose to the U-Bahn: the yellow car fills the picture, the crowd inside looks at us, Bärli runs up and at `at` the doors shut in his face; then the train leaves. diu: what the loudspeaker says · qui: who is inside · linia · surt: second the train starts to move · dins=True: he makes it and waves from inside."""
    at = v.get("at", dur * .55); surt = v.get("surt", at + .8); ok = v.get("dins", False); N = v.get("qui", ["boss", "raver", "oma", "hipster", "tourist", "spaeti"]); tl = prog(lt, at - .22, .26); sh = ease_out(tl); mv = 0 if lt < surt else 560 * (lt - surt) ** 2; shk = 7 * math.exp(-8 * max(0, lt - at)) * math.sin(lt * 90) * (lt > at); Y0, Y1 = 640, 1400
    tile = mix((96, 150, 160), (200, 214, 206), .5); p.rr(0, 0, W, H, 0, (54, 52, 66), None); p.rr(0, 300, W, 620, 0, grad(300, 620, (66, 62, 80), (90, 84, 100)), None)
    for k in range(5): x = 120 + 230 * k; p.rr(x - 84, 340, x + 84, 362, 4, (255, 250, 226), INK, 5); p.glow(x, 352, 150, (255, 246, 214), .5)
    p.rr(0, 384, W, 620, 0, (70, 128, 132), None); [p.rr(54 * i + (27 if j % 2 else 0) - 27, 384 + 34 * j, 54 * i + (27 if j % 2 else 0) + 24, 415 + 34 * j, 3, light((70, 128, 132), .04 + .16 * R(i * 9 + j).random()), None) for i in range(21) for j in range(6)]; p.rr(0, 378, W, 620, 0, grad(378, 620, (20, 20, 40, 90), (20, 20, 40, 10)), None)
    p.c.save(); p.c.translate(-mv + shk, 2 * math.sin(t * 17)); D0, D1 = 236, 844; mid = 540
    p.rr(-900, Y0 - 90, 3600, Y1 + 46, 0, grad(Y0 - 90, Y1, (255, 206, 58), (236, 170, 24)), INK, 9); p.rr(-900, Y0 - 90, 3600, Y0 - 52, 0, (206, 150, 24), INK, 5); p.rr(-900, Y1 + 46, 3600, Y1 + 130, 0, (34, 32, 42), None)
    for wx in (-560, 960, 1420, 1880, 2340): p.rr(wx, Y0 + 30, wx + 380, Y0 + 330, 34, (40, 40, 54), INK, 8); p.rr(wx + 14, Y0 + 44, wx + 366, Y0 + 316, 26, grad(Y0, Y0 + 320, (250, 236, 190), (214, 190, 140)), None); [cap(p, wx + 100 + 180 * q, Y0 + 236, 1.05, N[(q + int(wx / 400)) % len(N)], t + q + wx, "flat", yaw=20 - 40 * q) for q in range(2)]; p.poly([(wx + 60, Y0 + 44), (wx + 130, Y0 + 44), (wx + 60, Y0 + 316), (wx - 0, Y0 + 316)], WHITE, None, a=.16)
    # the doorway and the people packed in it
    DW = soft([(D0, Y0 - 16), (D1, Y0 - 16), (D1, Y1 + 46), (D0, Y1 + 46)], 20); p.path(DW, grad(Y0, Y1, (255, 240, 196), (222, 190, 136)), INK, 9)
    with inside(p, DW):
        [p.line([(D0, Y0 + 40 + q), (D1, Y0 + 40 + q)], (196, 200, 210), 10) for q in (0,)]; [p.path(soft([(a - 18, Y0 + 44), (a + 18, Y0 + 44), (a + 14, Y0 + 96), (a - 14, Y0 + 96)], 8), None, INK, 7) for a in (330, 470, 610, 750)]
        pos = [(320, 1.10, 860, 1), (770, 1.10, 850, -1), (545, 1.06, 830, 0), (400, 1.24, 1010, 1), (690, 1.24, 1020, -1), (545, 1.3, 1100, 0)]; fc = ["flat", "smile", "suspicious", "flat", "open", "smug"] if lt < at else ["laugh", "laugh", "o", "smug", "laugh", "grin"]; q0 = dict(amb=(255, 232, 190), ka=.06); ri = [((255, 250, 224), 0, -8, .7)]
        for i, (x, s, y, f) in enumerate(pos[:len(N)]): K = cast(N[i]); fig(p, x + 4 * math.sin(t * 1.9 + i), y + alt(K, s), s, K, dict(lean=2 * math.sin(t * 1.6 + i), head=4 * math.sin(t * 1.2 + i), an=(12, 60) if i % 2 else (10, 20), af=(-10, -18), ln=(4, 0), lf=(-4, 0)), "q" if f else "front", t + i, q0["amb"], q0["ka"], ri, flip=f < 0, face=fc[i % 6], look=.2, lookv=.4, hold=coses(N[i]) if i > 2 else None)
        if ok and lt > at - .5: bear(p, 540, 1470, 380, "party", (150 + 20 * math.sin(t * 12), -30), (0, 0), TALK[0], 0, v.get("roba", "hoodie"), None, None, t, amb=(255, 236, 204), ka=.05, sh=0)
        w_ = (D1 - D0) / 2
        for sd in (-1, 1):          # the two leaves
            x0 = mid - w_ if sd < 0 else mid; x = x0 + sd * w_ * .93 * (1 - sh); p.rr(x, Y0 - 20, x + w_, Y1 + 50, 0, grad(Y0, Y1, (255, 208, 62), (238, 172, 26)), INK, 8); g0 = soft([(x + 40, Y0 + 30), (x + w_ - 40, Y0 + 30), (x + w_ - 40, Y0 + 470), (x + 40, Y0 + 470)], 26); ins = None
            p.c.save(); p.c.clipPath(g0, skia.ClipOp.kIntersect, True); p.rr(x, Y0, x + w_, Y1, 0, grad(Y0, Y0 + 470, (250, 236, 190), (214, 190, 140)), None)
            if sh > .5: nm = N[4 if sd > 0 else 3] if len(N) > 4 else N[0]; cap(p, x + w_ / 2, Y0 + 250, 1.5, nm, t, "laugh" if not ok else "smile", yaw=-16 * sd, pitch=.3); cap(p, x + w_ / 2 + 90 * sd, Y0 + 130, 1.0, N[0 if sd < 0 else 1], t + 1, "smug", yaw=-20 * sd)
            p.poly([(x + 70, Y0), (x + 130, Y0), (x + 50, Y0 + 480), (x - 20, Y0 + 480)], WHITE, None, a=.22); p.c.restore(); p.path(g0, None, INK, 8); hx = mid + sd * 24 + (x - x0); p.line([(hx, Y0 + 520), (hx, Y0 + 640)], INK, 15); p.line([(hx, Y0 + 520), (hx, Y0 + 640)], (224, 228, 236), 8)
            p.path(soft([(x + w_ / 2 - 44, Y0 + 540), (x + w_ / 2 + 44, Y0 + 530), (x + w_ / 2 + 48, Y0 + 590), (x + w_ / 2 - 40, Y0 + 598)], 6), [(250, 250, 250), (90, 200, 220)][sd > 0], INK, 4); p.line([(x + w_ / 2 - 24, Y0 + 568), (x + w_ / 2 + 26, Y0 + 562)], INK, 5)
    bl = int(lt * 6) % 2 and at - 1.0 < lt < at + .1; [(p.ell(a, Y0 - 34, 17, None, (255, 70, 60) if bl else (120, 40, 44), INK, 6), bl and p.glow(a, Y0 - 34, 120, (255, 60, 50), .8)) for a in (D0 + 50, D1 - 50)]; from . import decor; decor.tag(p, 1000, 1180, 1.5, (40, 36, 60), 3, .85); decor.tag(p, -120, 1160, 1.5, (226, 60, 120), 5, .85); p.rr(890, 1036, 940, 1096, 4, WHITE, INK, 4); p.text(915, 1068, v.get("linia", "U8"), 34, INK, max_w=44)
    p.c.restore()
    # platform edge
    p.rr(0, 1500, W, H, 0, grad(1500, H, (150, 142, 140), (98, 92, 102)), None); p.rr(0, 1494, W, 1530, 0, (214, 208, 196), INK, 6); [p.rr(90 * q - 30, 1502, 90 * q + 14, 1524, 0, WHITE, None) for q in range(13)]; p.rr(0, 1620, W, 1680, 0, (196, 190, 184), None); [p.line([(24 * q, 1620), (24 * q - 10, 1680)], (150, 144, 146), 4) for q in range(48)]
    if mv > 30: [p.line([(R(k + int(t * 15)).random() * W, 700 + 46 * k), (R(k + int(t * 15)).random() * W + 260, 700 + 46 * k)], WHITE, 5, .25) for k in range(14)]
    if not ok:
        run = ease_out(prog(lt, .05, max(.3, at - .25))); hit = _bump(lt, at, .4); x = -260 + 610 * run; by = 1716 - 46 * abs(math.sin(lt * 11)) * (run < .98); q = dict(amb=(255, 236, 204), ka=.07); mood = "star" if lt < at - .05 else "shock" if lt < at + .7 else v.get("cara", "grumpy")
        bear(p, x, by + 8 * hit, 400, mood, (150 + 20 * math.sin(lt * 20), -40) if lt < at else ((198, -18) if lt < at + .7 else (212, -32)), (.2 if lt < at else 0, -.2), TALK[0], 0, v.get("roba", "hoodie"), None, v.get("prop", "coffee"), t, sq=.9 * hit, rot=9 * (1 - run), **q, rims=[((255, 250, 224), 0, -10, .8)], shade=((40, 20, 60), 0, 12, .3))
        if at <= lt < at + .8: u = (lt - at) / .8; [p.line([(x + 250 * math.cos(a) * (.8 + u), 1440 + 250 * math.sin(a) * (.8 + u)), (x + 330 * math.cos(a) * (.8 + u), 1440 + 330 * math.sin(a) * (.8 + u))], YEL, 12, 1 - u) for a in [math.pi + k * math.pi / 7 for k in range(8)]]
    d = v.get("diu", "ZURÜCKBLEIBEN,\nBITTE!")
    if d: e = ease_back(prog(lt, v.get("veu", max(.1, at - 1.0)), .3)); ex = lt > at + .3; L = d.split("\n"); e > 0 and not ex and bafarada(p, 540, 760, d, (870, 560), e, WHITE, size=92)
    if v.get("despres") and lt > surt + .45: e = ease_back(prog(lt, surt + .5, .3)); board(p, 540, 900, v["despres"], 1.9, (34, 32, 42), (255, 190, 60), e, 0, w=250)

# ------------------------------------------------------------------ 3. under the viaduct
@functools.lru_cache(2)
def _via(day):
    """Riveted steel viaduct of the U1 in perspective, pillars down the middle of the street (W x 1300, its deck at the top)."""
    st = mix((50, 62, 92), (92, 122, 116), day)
    def d(p):
        for k in (5, 4, 3, 2, 1, 0):          # from far to near
            z = 1 / (1 + .62 * k); cx = 540; y1 = 660 + 560 * z; yt = 660 - 300 * z; w = 620 * z
            for sd in (-1, 1):
                x = cx + sd * w; b = 30 * z; c = mix(st, mix((70, 64, 110), (214, 222, 222), day), .12 * k); p.rr(x - b, yt, x + b, y1, 0, c, INK, 6 * z + 1); p.rr(x - b * .45, yt, x + b * .45, y1, 0, dark(c, .2), INK, 3 * z + .6); p.path(soft([(x - 2.0 * b, y1), (x + 2.0 * b, y1), (x + 1.4 * b, y1 - 60 * z), (x - 1.4 * b, y1 - 60 * z)], 5), light(c, .1), INK, 5 * z + 1)
                [p.ell(x + q * b * .74, yt + (60 + 62 * j) * z, 4.4 * z, None, light(c, .35), None) for q in (-1, 1) for j in range(14)]; p.path(spline([(x, yt + 190 * z), (x - sd * 60 * z, yt + 70 * z), (x - sd * 190 * z, yt + 10 * z), (x - sd * 190 * z, yt - 14 * z), (x, yt - 14 * z)], True), c, INK, 5 * z + 1)
            c = mix(st, mix((70, 64, 110), (214, 222, 222), day), .12 * k); p.rr(cx - w - 50 * z, yt - 74 * z, cx + w + 50 * z, yt, 0, c, INK, 6 * z + 1); [p.line([(cx - w + 90 * z * j, yt - 70 * z), (cx - w + 90 * z * (j + 1), yt - 4 * z)], dark(c, .3), 5 * z + 1) for j in range(int(2 * 620 / 90))]
    return layer(W, 1300, d)
def viaducte(p, lt, dur, v, t, first):
    """Under the elevated U1: a landlord (or anybody) tells Bärli the one thing that matters, and exactly then the train thunders over: the bubble only shows RATTER RATTER. linia: start of the sentence · paraula: the drowned word, seen for a moment as the train has passed (None = never) · at: second the train comes · qui · resp: what Bärli says · nit."""
    from .citytoons import ubahn_side
    at = v.get("at", dur * .36); L_ = v.get("dura", 1.5); tr = at < lt < at + L_; day = 0.0 if v.get("nit") else 1.0; q0 = DAY if day else NIT; n = v.get("qui", "boss"); quake = (5 * math.sin(lt * 70), 7 * math.sin(lt * 57)) if tr else (0, 0); GY = 1260
    if day: p.rr(0, 0, W, H, 0, grad(300, GY, (150, 200, 232), (252, 238, 214)), None)
    else: sky(p, 0)
    p.c.save(); p.c.translate(*quake); z = .36
    for sd in (-1, 1): p.c.save(); p.c.translate(540 + sd * 430, 0); kiez_row(p, day, sd); p.c.restore()
    p.image(kiez.voravia(0.0), 0, GY); day and p.image(kiez.voravia(1.0), 0, GY); p.poly([(500, GY - 130), (580, GY - 130), (1300, GY + 20), (-220, GY + 20)], mix((60, 54, 90), (134, 130, 138), day), None); p.image(_via(day), 0, 40)
    # the train above
    if at - .3 < lt < at + L_ + .6:
        x = -2600 + 3900 * ((lt - at + .3) / (L_ + .6)); im = ubahn_side(3); w = im.width(); k = 1.5; p.c.save(); p.c.clipRect(skia.Rect.MakeLTRB(0, 0, W, 350)); p.c.translate(x - 400, 350 - im.height() * k + 46); p.c.scale(k, k); p.image(im); p.c.restore()
    p.rr(-20, 322, W + 20, 404, 0, mix((50, 62, 92), (92, 122, 116), day), INK, 8); [p.ell(36 + 72 * k, 363, 8, None, mix((90, 104, 140), (150, 176, 168), day), INK, 3) for k in range(15)]; [p.line([(60 * k, 322), (60 * k, 262)], INK, 5) for k in range(19)]; p.line([(-20, 264), (W + 20, 264)], INK, 8)
    r = R(int(lt * 20))
    if tr: [p.ell(W * r.random(), 420 + 800 * ((lt * 1.4 + r.random()) % 1), 3 + 5 * r.random(), None, (176, 160, 140), None, a=.7) for _ in range(40)]; [p.poly([(a, 404), (a + 46, 404), (a + 200, 1300), (a + 40, 1300)], (255, 232, 170), None, a=.14) for a in [(lt * 1500 + 260 * k) % 1300 - 160 for k in range(5)]]
    for nm, x, s in (("bici", 120, .9), ("paperera", 1010, .9)): kiez.THINGS[nm](p, x, GY + 40, s, t)
    sp = lt < at + L_; am = dict(amb=q0["amb"], ka=q0["ka"], rims=[((255, 246, 214), 8, -6, .7)], shade=((60, 40, 100), -9, 6, .28)); K = cast(n); s = min(1.5, 430 / alt(K)); fig(p, 800, 1450, s, K, "talk", "q", t, am["amb"], am["ka"], am["rims"], am["shade"], flip=True, face="open" if sp else "smug", talk=.5 + .5 * math.sin(t * 17) if sp else 0, hold=coses(n), yaw=30)
    post = lt >= at + L_; bear(p, 270, 1456, 390, "think" if lt < at else ("dizzy" if tr else v.get("cara", "shock")), (150, 30) if tr else ((214, -30) if not post else (196, -16)), (.7, -.1), TALK[0] if post else 0, 0, v.get("roba", "hoodie"), None, None, t, amb=am["amb"], ka=am["ka"], rims=am["rims"], shade=am["shade"]); p.c.restore()
    if lt < at: bafarada(p, 660, 740, v.get("linia", "THE RENT IS…"), (760, 960), ease_back(prog(lt, .1, .25)), size=84)
    elif tr:
        with p.at(540 + r.random() * 16, 800 + r.random() * 16, ease_back(prog(lt, at, .18)), rot=-5 + 3 * math.sin(lt * 50)):
            pts = [((430 if k % 2 else 540) * math.cos(a), (130 if k % 2 else 196) * math.sin(a)) for k, a in ((k, k * math.tau / 28) for k in range(28))]; p.poly([(a + 8, b + 12) for a, b in pts], (20, 10, 40), None, a=.3); p.poly(pts, YEL, INK, 9); p.text(0, 6, v.get("soroll", "RATTA-TATTA-TATTA"), 118, (226, 44, 64), max_w=760)
    else:
        w_ = v.get("paraula"); w_ and bafarada(p, 720, 620, w_, (790, 960), ease_back(prog(lt, at + L_, .25)), size=92); rs = v.get("resp", "WIE BITTE?"); rs and bafarada(p, 330, 800 if w_ else 720, rs, (290, 1010), ease_back(prog(lt, at + L_ + (.5 if w_ else .1), .25)), (255, 236, 170), size=88)
def kiez_row(p, day, sd):
    """Old houses on one side of the street, running away."""
    p.c.save(); p.c.translate(0, 1262); f = kiez.facana(day, 2 if sd > 0 else 4); m = skia.Matrix(); k = .62; w, h = f.width() * k, f.height() * k
    src = [skia.Point(0, 0), skia.Point(f.width(), 0), skia.Point(f.width(), f.height()), skia.Point(0, f.height())]; dst = [skia.Point(-120, -560), skia.Point(330, -1120), skia.Point(330, 30), skia.Point(-120, -120)] if sd > 0 else [skia.Point(-330, -1120), skia.Point(120, -560), skia.Point(120, -120), skia.Point(-330, 30)]
    m.setPolyToPoly(src, dst); p.c.concat(m); p.c.drawImage(f, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)); p.c.restore()
# ------------------------------------------------------------------ 4. Tempelhofer Feld
def _terminal(p, y, day):
    """The long curved airport building on the horizon, with its radar tower."""
    c = mix((70, 62, 100), (170, 168, 176), day); p.path(spline([(-20, y), (-20, y - 46), (300, y - 58), (700, y - 58), (1100, y - 44), (1100, y)], True), c, INK, 4); p.rr(360, y - 92, 640, y - 54, 2, light(c, .12), INK, 4); p.rr(430, y - 110, 560, y - 90, 2, c, INK, 4); [p.rr(20 + 48 * k, y - 38, 52 + 48 * k, y - 12, 1, mix((255, 214, 130), (84, 100, 126), day), None, a=.9) for k in range(22)]; [p.rr(376 + 30 * k, y - 84, 392 + 30 * k, y - 66, 1, mix((255, 214, 130), (84, 100, 126), day), None) for k in range(9)]
    p.line([(170, y - 56), (170, y - 150)], INK, 9); p.line([(196, y - 56), (196, y - 150)], INK, 9); [p.line([(170, y - 70 - 26 * q), (196, y - 92 - 26 * q)], INK, 4) for q in range(3)]; p.ell(183, y - 168, 24, None, light(c, .4), INK, 5)
def _estel(p, x, y, s, c, t, rot=0):
    with p.at(x, y, s, rot=rot + 8 * math.sin(t * 2.3 + x)):
        for k in range(1, 7): a, b = 14 * math.sin(t * 5 - k * .9) * k * .4, 74 + 26 * k; p.poly([(a - 12, b - 7), (a + 12, b + 7), (a + 12, b - 7), (a - 12, b + 7)], [(250, 210, 80), (240, 90, 110), (100, 190, 220)][k % 3], INK, 2.6)
        piece(p, poly([(0, -84), (56, -12), (0, 78), (-56, -12)]), c, 5); p.poly([(0, -84), (56, -12), (0, -12)], light(c, .35), None); p.line([(0, -84), (0, 78)], INK, 4); p.line([(-56, -12), (56, -12)], INK, 4); p.ell(-18, -24, 7, None, INK, None); p.ell(18, -24, 7, None, INK, None); p.curve([(-16, 8), (0, 20), (16, 8)], None, INK, 5)
def feld(p, lt, dur, v, t, first):
    """The old runway of Tempelhofer Feld: skaters, bikes and kites, Bärli rolls towards us on skates with a kite; at `at` a gust takes off with him and the sign says `diu`. diu (default "€0") · sota: small line under it · nit=sunset."""
    at = v.get("at", dur * .55); day = 1.0; hz = 930; up = max(0, lt - at); tot = smooth(clamp(up / .9)); P = lambda u, q: (540 + (u) * q, hz + (H + 60 - hz) * q)
    p.rr(0, 0, W, H, 0, grad(0, hz, (255, 150, 120) if v.get("nit") else (96, 178, 238), (255, 226, 170) if v.get("nit") else (232, 242, 236)), None); [p.ell((140 + 430 * k + (14 + 6 * k) * lt + a) % 1500 - 200, 300 + 150 * ((k * 2) % 3) + b, r_, None, WHITE, None, a=.9) for k in range(4) for a, b, r_ in ((0, 0, 44), (56, -18, 58), (118, 4, 40))]
    kiez.tv_far(p, 905, hz, .42, False); p.line([(0, hz - 8), (W, hz - 8)], (120, 150, 110), 18); _terminal(p, hz, day)
    p.rr(0, hz, W, H, 0, grad(hz, H, (176, 190, 104), (112, 150, 66)), None); r = R(4)
    for k in range(230): q = r.random() ** 2; x, y = W * r.random(), hz + 8 + (H - hz) * q; sw = math.sin(t * 2.6 + x * .01) * (4 + 16 * q) * (1 + up * .6); h_ = 10 + 50 * q; p.line([(x, y), (x + sw, y - h_)], [(214, 200, 120), (140, 170, 80), (226, 214, 150)][k % 3], 2 + 4 * q)
    p.poly([(508, hz), (576, hz), (1290, H), (-250, H)], grad(hz, H, (160, 154, 158), (112, 108, 118)), INK, 5); d_ = lt * .8
    for k in range(9): u = ((k + d_) % 9) / 9; q = u ** 2.3; y = hz + (H - hz) * q; w_, h_ = 2 + 40 * q, 6 + 130 * q; p.poly([(540 - w_, y), (540 + w_, y), (540 + w_ * 1.12, y + h_), (540 - w_ * 1.12, y + h_)], (244, 242, 236), None, a=.95)
    for sd in (-1, 1): p.line([(540 + sd * 24, hz), (540 + sd * 560, H)], (236, 200, 90), 7)
    am = (255, 240, 214); ri = [((255, 250, 226), 9, -8, .8)]; sd_ = ((70, 50, 110), -9, 6, .25)
    for k, (x, y, s, c) in enumerate(((150, 560, .9, (240, 90, 120)), (930, 470, .7, (120, 90, 200)), (700, 720, .5, (250, 150, 60)))): gx = x + 30 * math.sin(t * .7 + k); p.curve([(gx, y), ((gx + 300 + 240 * k) / 2 + 40, y + 260), (300 + 240 * k, hz + 60)], None, (70, 60, 90), 2.6); _estel(p, gx, y, s, c, t + k, -20 + 20 * k)
    for n, x0, vx, y, s, f in (("hipster", -60, 130, 1060, .36, False), ("student", 1120, -110, 1110, .44, True), ("oma", 1180, -60, 1210, .58, True)): x = x0 + vx * lt; K = cast(n); g = math.sin(t * 5 + x0); fig(p, x, y, s, K, dict(lean=12, head=-6, an=(40 * g, 50 * g + 20), af=(-40 * g, 10 - 50 * g), ln=(24 * g + 8, -14), lf=(-24 * g - 8, -40)), "side", t, am, .05, ri, sd_, flip=f, face="open"); [p.ell(x + q * s, y - 2, 8 * s, None, (230, 70, 90), INK, 2) for q in (-34, -12, 12, 34)]
    # Bärli
    z = ease_out(prog(lt, 0, at)); bx = 540 + 70 * math.sin(lt * 3.1) * (1 - tot) + 30 * math.sin(t * 2) * tot; by = 1150 + 350 * z - 330 * tot - 24 * math.sin(t * 3) * tot; sz = 170 + 230 * z - 40 * tot; kx, ky = min(bx + 300, 940), by - sz * 1.15 - 130 - 90 * tot
    p.ell(bx, 1150 + 352 * z, sz * (.42 - .2 * tot), 16, (30, 20, 50), None, a=.4 - .2 * tot, blur=8); hx, hy = bx + .50 * sz, by - sz * .86; p.curve([(hx, hy), ((hx + kx) / 2 + 30, (hy + ky) / 2 + 30), (kx, ky)], None, WHITE, 5)
    _estel(p, kx, ky, 1.35, (236, 60, 90), t, 24)
    if up > 0: [p.curve([(W * ((R(k).random() + up * .9) % 1.2) - 120, 760 + 90 * k), (W * ((R(k).random() + up * .9) % 1.2) + 60, 740 + 90 * k), (W * ((R(k).random() + up * .9) % 1.2) + 190, 770 + 90 * k)], None, WHITE, 7, .55) for k in range(8)]
    bear(p, bx, by, sz, "star" if lt < at else ("shock" if up < .7 else v.get("cara", "party")), (205 if lt < at else 150, 42), (.1, -.4), TALK[0], 0, v.get("roba", "tracksuit"), None, None, t, rot=8 * math.sin(lt * 3.1 + 1.2) * (1 - tot) + 13 * math.sin(t * 2.4) * tot, amb=am, ka=.04, rims=ri, shade=sd_, sh=0)
    for q in (-.27, .22): g = by + 3; [p.ell(bx + (q + w_) * sz, g + 8, .045 * sz, None, (250, 200, 80), INK, 4) for w_ in (-.07, .07)]
    d = v.get("diu", "€0")
    if d and lt > at + .3:
        e = ease_back(prog(lt, at + .35, .3)); x, y = 236, 1180
        with p.at(x, y + 190, e, rot=-3): p.rr(-14, -60, 14, 160, 3, (150, 110, 80), INK, 6); p.rr(-186, -260, 186, -50, 16, (24, 86, 160), INK, 9); p.rr(-172, -246, 172, -64, 10, None, WHITE, 5); p.text(0, -168 if v.get("sota", "LANDING FEE") else -152, d, 130, WHITE, max_w=320); v.get("sota", "LANDING FEE") and p.text(0, -88, v.get("sota", "LANDING FEE"), 40, YEL, max_w=320)

# ------------------------------------------------------------------ 5. inside the washing machine
def tambor(p, lt, dur, v, t, first):
    """From inside the drum of a laundrette machine: clothes tumble round the picture, Bärli presses his nose on the glass, the cast waits behind him and the Spätkauf shines across the street; at `at` something falls out of a pocket. preu: on the tag (checked!) · cau: word on the thing that falls (default "MIETVERTRAG", the rental contract) · diu."""
    at = v.get("at", dur * .55); a0 = lt * (150 if lt < at else 40); cx, cy, RR = 540, 1080, 372
    p.rr(0, 0, W, H, 0, grad(0, H, (126, 134, 152), (78, 84, 108)), None)
    p.c.save(); p.c.translate(cx, cy); p.c.rotate(a0 % 360)
    for j, rr_ in enumerate((470, 560, 660, 770, 890, 1010)): [p.ell(rr_ * math.cos(a), rr_ * math.sin(a), 13 + 2.4 * j, None, (44, 48, 70), (160, 168, 186), 4) for a in [math.tau * (i + .5 * (j % 2)) / (22 + 5 * j) for i in range(22 + 5 * j)]]
    for k in range(3): a = k * 120; p.c.save(); p.c.rotate(a); p.path(spline([(430, -56), (700, -84), (1200, -100), (1200, 100), (700, 84), (430, 56)], True), (176, 184, 200), INK, 8); p.line([(470, -14), (1180, -20)], WHITE, 10, .5); p.c.restore()
    p.c.restore()
    # the porthole: laundrette, street behind
    G = poly([(cx + RR * math.cos(k * math.tau / 60), cy + RR * math.sin(k * math.tau / 60)) for k in range(60)])
    with inside(p, G):
        p.rr(0, 600, W, 1500, 0, grad(700, 1460, (250, 236, 200), (226, 196, 160)), None); p.rr(236, 790, 844, 1180, 4, (26, 26, 66), INK, 8); kiez.vista(p, 244, 798, 836, 1172, 0.0); p.rr(560, 830, 836, 1172, 2, (70, 60, 100), INK, 5); p.rr(572, 842, 826, 912, 4, (40, 200, 130), INK, 4); p.text(700, 880, "SPÄTI", 62, WHITE); p.rr(590, 930, 810, 1172, 2, (255, 226, 150), INK, 4); p.glow(700, 1000, 220, (255, 220, 140), .6); [p.line([(x, 798), (x, 1172)], INK, 7) for x in (540,)]
        for k in range(5): x = 190 + 175 * k; p.rr(x - 78, 1196, x + 78, 1400, 10, (236, 240, 246), INK, 6); p.ell(x, 1306, 52, None, (80, 110, 150), INK, 7)
        for i, (n, x, s, y) in enumerate((("punk", 640, .8, 1010), ("oma", 800, .95, 1080))): K = cast(n); fig(p, x, y + alt(K, s), s, K, "phone" if i == 0 else dict(lean=2 * math.sin(t), head=4 * math.sin(t * 1.3), an=(20, 120), af=(-10, -20), ln=(4, 0), lf=(-4, 0)), "q", t + i, (255, 236, 206), .06, [((255, 250, 226), 7, -7, .7)], flip=i == 1, face="bored" if lt < at else "laugh")
        sq = .5 + .5 * math.sin(t * 1.1); bear(p, 430, 1496, 480, ("think" if lt < at else v.get("cara", "shock")), (150, 30), (.5 * math.sin(a0 * .0174 * 1), .5 * math.cos(a0 * .0174)) if lt < at else (0, .5), TALK[0], 0, v.get("roba", "pyjamas"), None, None, t, amb=(255, 236, 206), ka=.05, rims=[((255, 250, 226), 9, -9, .7)], shade=((60, 40, 90), -8, 8, .25), sh=0); p.ell(540, 1210 - 60, 62, 30, WHITE, None, a=.16 + .1 * sq, blur=10)
        [p.ell(300 + 480 * R(k).random(), 800 + 620 * ((R(k + 9).random() - lt * .05) % 1), 9 + 16 * R(k + 4).random(), None, None, WHITE, 3.4, a=.6) for k in range(16)]; p.poly([(330, 700), (470, 700), (250, 1460), (110, 1460)], WHITE, None, a=.16)
    p.ell(cx, cy, RR + 20, None, None, (52, 56, 78), 46); p.ell(cx, cy, RR + 44, None, None, INK, 8); p.ell(cx, cy, RR - 4, None, None, INK, 7); p.ell(cx, cy, RR + 22, None, None, (150, 158, 180), 8)
    # clothes round the edge
    def roba(k, x, y, rot, s):
        c = [(236, 70, 100), (70, 150, 200), (250, 196, 70), (120, 90, 190), (80, 170, 120), (40, 38, 54), (240, 240, 244)][k % 7]
        with p.at(x, y, s, rot=rot):
            if k % 4 == 0: piece(p, soft([(-60, -70), (-120, -40), (-96, 6), (-64, -10), (-62, 86), (62, 86), (64, -10), (96, 6), (120, -40), (60, -70), (26, -52), (-26, -52)], 10), c, 7); p.text(0, 20, ["TECHNO", "BERLIN"][k // 4 % 2], 40, WHITE)
            elif k % 4 == 1: [piece(p, spline([(q - 22, -80), (q + 22, -80), (q + 20, 10), (q + 62, 44), (q + 48, 74), (q - 14, 58), (q - 24, 10)], True), (244, 244, 248), 6) for q in (-34, 34)]; [p.line([(q - 21, -60 + 12 * j), (q + 21, -60 + 12 * j)], [(240, 90, 110), (70, 150, 200)][j % 2], 6) for q in (-34, 34) for j in range(2)]
            elif k % 4 == 2: piece(p, soft([(-64, -90), (64, -90), (78, 96), (16, 96), (0, -20), (-16, 96), (-78, 96)], 8), (52, 50, 70), 7); p.line([(-60, -66), (60, -66)], (150, 150, 170), 5)
            else: piece(p, soft([(-82, -46), (82, -46), (66, 20), (20, 52), (-20, 52), (-66, 20)], 12), c, 7); [p.ell(-44 + 30 * j, -14 + 10 * (j % 2), 7, None, WHITE, None) for j in range(4)]
    for k in range(9): a = math.radians(a0 * .9 + 40 * k); wob = 22 * math.sin(t * 3 + k); roba(k, cx + (560 + wob) * math.cos(a), cy + (590 + wob) * math.sin(a), a0 * 1.3 + 70 * k, 1.6)
    for k in range(26): a = math.radians(a0 * .7 + k * 53); q = 430 + 330 * R(k).random(); p.ell(cx + q * math.cos(a), cy + q * math.sin(a) * 1.15, 12 + 30 * R(k + 3).random(), None, WHITE, (170, 200, 226), 3.4, a=.75)
    if v.get("preu"): board(p, 540, 772, v["preu"], 1.5, WHITE, INK, ease_back(prog(lt, .2, .3)), -4, w=130)
    if lt > at and v.get("cau", "MIETVERTRAG"):
        u = prog(lt, at, .5); e = ease_back(u); yy = 1330
        with p.at(540, yy, .4 + .6 * e, rot=-7 + 200 * (1 - u)): piece(p, poly([(-250, -130), (-90, -120), (40, -134), (250, -122), (244, 130), (80, 118), (-60, 132), (-246, 122)]), (250, 246, 230), 8); p.text(0, -56, v.get("cau", "MIETVERTRAG"), 84, INK, max_w=440); [p.line([(-200, 6 + 30 * j), (200 - 70 * (j == 3), 4 + 30 * j + 6 * math.sin(j))], (120, 130, 170), 7, .55) for j in range(4)]; p.path(spline([(60, 60), (150, 30), (214, 70), (170, 112), (70, 106)], True), (90, 150, 210), None, a=.45)
        v.get("diu") and bafarada(p, 540, 800, v["diu"], (560, 950), ease_back(prog(lt, at + .5, .25)), size=90)
# ------------------------------------------------------------------ 6. the club under the S-Bahn arch
BRK = (150, 74, 66)
def _arc(a, n=28, x0=96, x1=984, sp=930, h=250):
    """Points of the segmental arch, a px outside its edge, from left to right."""
    return [(540 - ((x1 - x0) / 2 + a) * math.cos(math.pi * k / n), sp - (h + a) * math.sin(math.pi * k / n)) for k in range(n + 1)]
@functools.lru_cache(2)
def _bogen(num):
    """Front of a brick railway arch (photos of arches 343 and 482): concrete deck with railing, ring of bricks, stone plate with the number, drain pipes. W x 1440, the opening is transparent."""
    def d(p):
        hole = poly([(96, 1420)] + _arc(0) + [(984, 1420)]); wall = op(skia.Path().addRect(skia.Rect.MakeLTRB(-10, 392, W + 10, 1420)), hole, "Difference"); r = R(8)
        with inside(p, wall):
            p.rr(-10, 380, W + 10, 1430, 0, dark(BRK, .5), None)
            for j in range(38):
                for i in range(-1, 15):
                    x, y = i * 78 + (j % 2) * 39, 394 + j * 28; q = mix(dark(BRK, .32), light(BRK, .14), r.random()); p.rr(x + 1.5, y + 2, x + 76, y + 26, 3, q, None); p.line([(x + 5, y + 5), (x + 72, y + 5)], light(q, .25), 2, .5)
            for a in range(26): x, y = W * r.random(), 400 + 1000 * r.random(); p.ell(x, y, 60 * r.random() + 20, 90 * r.random() + 30, (30, 16, 30), None, a=.16, blur=16)
            p.rr(-10, 392, W + 10, 470, 0, grad(392, 470, (20, 10, 30, 190), (20, 10, 30, 0)), None)
        A, B = _arc(4, 54), _arc(70, 54)
        for k in range(54): q = mix(dark(BRK, .18), light(BRK, .22), r.random()); p.poly([A[k], B[k], B[k + 1], A[k + 1]], q, dark(BRK, .6), 2.5)
        p.curve(_arc(74), None, INK, 6); p.curve(_arc(0), None, INK, 9); p.line([(96, 930), (96, 1420)], INK, 9); p.line([(984, 930), (984, 1420)], INK, 9)
        for x in (26, 1054):
            p.line([(x, 400), (x, 1400)], INK, 34); p.line([(x, 400), (x, 1400)], (112, 124, 128), 23); p.line([(x - 6, 400), (x - 6, 1400)], (170, 182, 184), 5, .7); [p.rr(x - 24, y, x + 24, y + 18, 3, (90, 100, 106), INK, 4) for y in (560, 860, 1160)]
        p.rr(480, 612, 600, 676, 5, (206, 200, 186), INK, 6); p.text(540, 645, num, 50, INK, max_w=96)
        p.rr(-20, 330, W + 20, 398, 0, grad(330, 398, (170, 164, 166), (104, 98, 112)), INK, 7); p.line([(-20, 346), (W + 20, 346)], (214, 208, 206), 5, .7)
        [p.ell(30 + 1020 * r.random(), 362 + 30 * r.random(), 20, 14, (60, 54, 70), None, a=.3, blur=5) for _ in range(18)]
    return layer(W, 1440, d)
def club(p, lt, dur, v, t, first):
    """A club in a brick S-Bahn arch: DJ and our neighbours dance inside; at `at` the S-Bahn thunders over the roof, dust falls, everybody jumps and thinks it was the drop. diu: what the DJ shouts as it has passed (None = nothing) · name: neon on the back wall · num: number of the arch (made up) · qui: who dances (5) · tren=False = no train · cara: Bärli's face after it."""
    from .berlintoons import sbahn_side
    at, Lg = v.get("at", dur * .45), v.get("dura", 1.1); tren = v.get("tren", True); tr = tren and at < lt < at + Lg; post = tren and lt >= at + Lg; beat = abs(math.sin(t * 6.6)); C = [(255, 60, 120), (255, 150, 50), (200, 70, 255)]; c0 = C[int(t * 2.1) % 3]
    sky(p, 0); quake = (5 * math.sin(lt * 71), 9 * math.sin(lt * 57)) if tr else (0, 0); p.c.save(); p.c.translate(*quake)
    if at - .25 < lt < at + Lg + .4 and tren:
        im = sbahn_side(3); k = .76; u = (lt - at + .25) / (Lg + .65); x = -im.width() * k + (im.width() * k + W + 60) * u; p.c.save(); p.c.translate(x, 336 - im.height() * k + 4); p.c.scale(k, k); p.image(im); p.c.restore()
        r = R(int(lt * 24)); [p.star(W * r.random(), 326, 14 + 16 * r.random(), (200, 240, 255)) for _ in range(3)]
    # inside
    hole = poly([(96, 1420)] + _arc(0) + [(984, 1420)]); hop = 64 * math.sin(math.pi * clamp((lt - at - .08) / .5)) if tr else 0
    with inside(p, hole):
        p.rr(90, 660, 990, 1430, 0, grad(660, 1420, (58, 20, 52), (110, 30, 66)), None)
        for k in range(6, 0, -1):          # the vault runs away from us
            a = -34 * k; q = mix((120, 52, 60), (40, 12, 40), k / 7); p.curve(_arc(a), None, q, 15); p.curve(_arc(a - 9), None, light(q, .25), 4, .6); [p.line([(540 + sd * (444 + a), 930), (540 + sd * (444 + a), 1250)], q, 15) for sd in (-1, 1)]
        p.glow(540, 1000, 420, c0, .35 + .3 * beat)
        for k in range(5): beam(p, 220 + 160 * k, 760, 90 + 44 * math.sin(t * (1.1 + .2 * k) + k * 1.7), 760, 5, 60, C[k % 3], .5)
        if v.get("name"): p.glow(540, 850, 220, c0, .5); p.text(540, 850, v["name"], 74, WHITE, out=c0, ow=10, max_w=440)
        p.poly([(300, 1220), (780, 1220), (1010, 1430), (70, 1430)], (70, 26, 56), None); r = R(4); [p.ell(140 + 800 * r.random(), 1250 + 170 * r.random(), 46, 7, c0, None, a=.18) for _ in range(16)]
        am = dict(amb=(120, 40, 96), ka=.26, rims=[(c0, 8, -8, .85)], shade=((40, 10, 60), -9, 8, .34))
        K = cast("dj"); fig(p, 540, 1290 - 8 * beat - hop * .5, 250 / alt(K) * 1.35, K, "drum" if not (tr or post) else "hands_up", "front", t, am["amb"], am["ka"], am["rims"], am["shade"], face="smile" if not tr else "shock")
        for sd in (-1, 1):
            x = 540 + sd * 268; [(p.rr(x - 62, y, x + 62, y + 128, 8, (44, 34, 56), INK, 6), p.ell(x, y + 64, 42 + 6 * beat, None, (26, 20, 36), (96, 84, 116), 6), p.ell(x, y + 64, 15, None, (96, 84, 116), None)) for y in (994, 1126)]
        p.rr(390, 1130, 690, 1254, 8, (52, 38, 62), INK, 7); [p.rr(410 + 54 * k, 1146, 456 + 54 * k, 1238, 4, mix((40, 30, 52), C[(k + int(t * 6)) % 3], .7), None) for k in range(5)]; [p.ell(x, 1124, 52, 12, (30, 24, 40), INK, 5) for x in (452, 628)]
        smoke(p, (90, 960, 990, 1420), c0, .34, t)
        for k, (n, x, y, s) in enumerate(zip(v.get("qui", ["punk", "kurier", "oma", "gruender", "gaertnerin"]), (190, 890, 318, 770, 905), (1392, 1380, 1450, 1456, 1480), (.86, .84, .98, .98, 1.04))):
            K = cast(n); ps = ["groove", "hipshake", "fork", "hands_up", "twirl"][k]; fig(p, x, y - hop * (1 + .25 * (k % 3)), s * min(1, 400 / alt(K)), K, "jump" if tr else ("hands_up" if post else ps), ["q", "q", "side", "q", "side"][k], t, am["amb"], am["ka"], am["rims"], am["shade"], flip=k in (1, 3, 4), face="shock" if tr else ("laugh" if post else "grin"), eyes="open", k=k * 1.3)
        if tr or (post and lt < at + Lg + .7):          # dust and crumbs from the vault
            for k in range(46): r = R(k); a = (lt - at - .5 * r.random()) * 1.1; a > 0 and p.ell(130 + 820 * r.random(), 700 + 760 * a * a + 80 * a, 3 + 6 * r.random(), None, (214, 180, 160), None, a=clamp(1.1 - a))
    p.image(_bogen(str(v.get("num", "30"))), 0, 0)
    [p.line([(54 * k, 330), (54 * k, 262)], (40, 36, 58), 5) for k in range(21)]; p.line([(-20, 264), (W + 20, 264)], (40, 36, 58), 8); p.line([(-20, 298), (W + 20, 298)], (40, 36, 58), 4)
    p.c.restore(); p.image(kiez.voravia(0.0), 0, 1420); p.glow(540, 1470, 560, c0, .34 + .2 * beat, ry=90); kiez.THINGS["bici"](p, 120, 1490, .95, t)
    bear(p, 560, 1540 - hop * .8, 262, "cool" if lt < at or not tren else ("shock" if tr else v.get("cara", "party")), (200, -20) if not tr else (215, -35), (0, -.5) if tr else (0, 0), TALK[0], 0, v.get("roba", "party"), None, None, t, amb=(130, 60, 110), ka=.2, rims=[(c0, 7, -8, .7)], shade=((50, 20, 70), -8, 8, .25))
    if tr: p.text(540 + 7 * math.sin(lt * 60), 800, v.get("soroll", "RRRUMMS"), 150, WHITE, out=(226, 44, 64), ow=16, max_w=760)
    elif post and v.get("diu", "BEST DROP EVER!"): bafarada(p, 540, 770, v.get("diu", "BEST DROP EVER!"), (540, 900), ease_back(prog(lt, at + Lg, .25)), size=74)

SETS = dict(club=club, trabi=trabi, portes=portes, viaducte=viaducte, feld=feld, tambor=tambor)
EVENTS = dict(club=lambda v, d, f: [(v.get('at', d * .45), 'whoosh'), (v.get('at', d * .45) + .1, 'thud'), (v.get('at', d * .45) + v.get('dura', 1.1), 'pop')] if v.get('tren', True) else [], feld=lambda v, d, f: [(v.get('at', d * .55), 'whoosh'), (v.get('at', d * .55) + .4, 'pop')], tambor=lambda v, d, f: [(v.get('at', d * .55), 'whoosh'), (v.get('at', d * .55) + .35, 'thud')], trabi=lambda v, d, f: [] if v.get("at", 1) is None else [(v.get("at", d * .62), "boing"), (v.get("at", d * .62) + .2, "pop")], portes=lambda v, d, f: [(max(.1, v.get("at", d * .55) - 1.0), "ding"), (v.get("at", d * .55), "thud"), (v.get("surt", v.get("at", d * .55) + .8), "whoosh")], viaducte=lambda v, d, f: [(v.get("at", d * .36), "whoosh"), (v.get("at", d * .36) + .05, "thud"), (v.get("at", d * .36) + v.get("dura", 1.5) + .1, "pop")])
