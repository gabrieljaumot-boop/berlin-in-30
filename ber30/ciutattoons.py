"""More Berlin (1 Jan 2027, evening; Gabriel: even more scenes): tram = the yellow M10 stops and its windows are a list · vaga = strike day, who runs and who doesn't · funkturm = a price that falls at a certain hour, trade fair under the radio tower ·
cartell = Bärli pastes posters on a Litfaß column · canal = a boat under the bridge over the Landwehrkanal · vaixell = the Bode-Museum sails away · clau = locked out in the stairwell ·
hbf = Hauptbahnhof cut open, three floors with a price each · coloms = three pigeons on a U-Bahn sign gossip.
Drawn from photos: trams M10 at Hauptbahnhof, Berliner Funkturm, Admiralbrücke and its lamps (assets/photo-search/2027-01-01-scenes-refs), Bode-Museum at sunrise, U-Bahn entrance on Alexanderplatz Hauptbahnhof with its ICE, regional train and U5 (assets/photos)."""
import functools, math, random
import skia
from .common import W, H, clamp, ease_out, prog
from .common import ease_back as _eb
from .toonkit import *
from .toonkit import WHITE, YEL, INK, dark, light, mix, poly, soft, spline, inside, layer, grad
from .toonparts import sky, tree, board, tick, cross, tv_tower
from .caricatura import cast, piece, canvi
from .storytoons import _bump, smooth, bear, fig, rain, TALK
from .carestoons import alt, coses, carro, bafarada, _fons, DAY, NIT
from .dadestoons import _ats
from .viatoons import cap
from . import kiez, decor
R = random.Random
def ease_back(u): return _eb(u) if u > 0 else 0.0          # exactly nothing before its time
TY, TB = (252, 204, 26), (26, 26, 34)
ST = dict(lean=0, head=0, an=(8, 14), af=(-8, -14), ln=(4, 0), lf=(-4, 0))
def pill(p, x, y, tx, s, c, ink=WHITE, e=1.0, rot=0.0, w=None):
    """A fat label; e = pop."""
    if e <= 0: return
    w = w or .46 * s * len(tx) + .7 * s
    with p.at(x, y, e, rot=rot): p.rr(-w / 2 + 5, -s * .62 + 8, w / 2 + 5, s * .62 + 8, s * .28, (16, 10, 36), None, a=.35, blur=5); p.rr(-w / 2, -s * .62, w / 2, s * .62, s * .28, c, INK, 7); p.text(0, 2, tx, s, ink, max_w=w - 24)

# ------------------------------------------------------------------ 1. the yellow tram
DOOR, WINS = (262, 440), ((468, 722), (750, 1004))
def _tramvia(p, t, line, to, V, lit_, day, obert, qui, diu):
    """Nose at x = 0, rails at y = 0, it runs to the left. obert 0..1 = doors."""
    gl = mix((255, 222, 150), (150, 190, 206), day); B = spline([(0, -60), (-4, -190), (34, -330), (120, -470), (210, -498), (700, -500), (2200, -500), (2200, -44), (700, -44), (20, -44)], True)
    for x in (170, 560, 1120, 1600): p.ell(x, -22, 34, None, (40, 38, 50), INK, 6); p.ell(x, -22, 12, None, (130, 130, 146), None)
    piece(p, soft([(20, -44), (4, -190), (40, -330), (122, -470), (190, -500), (2200, -500), (2200, -44)], 40), TY, 9)
    p.rr(150, -560, 2200, -494, 16, (236, 236, 238), INK, 7); [p.rr(x, -588, x + 190, -556, 8, (206, 208, 216), INK, 5) for x in (420, 900, 1500)]
    p.line([(700, -588), (760, -680)], INK, 8); p.line([(760, -680), (690, -742)], INK, 8); p.line([(650, -744), (740, -744)], INK, 10); p.line([(-900, -746), (2600, -746)], INK, 4, .8)
    p.path(soft([(30, -196), (56, -320), (128, -452), (196, -474), (2200, -474), (2200, -196)], 24), TB, INK, 6)          # one black band of glass
    p.path(soft([(50, -208), (74, -318), (136, -430), (190, -430), (190, -208)], 16), mix((70, 80, 120), (150, 186, 204), day), None); p.poly([(96, -214), (146, -420), (176, -420), (128, -214)], WHITE, None, a=.2)
    cap(p, 130, -290, .62, "inspector", t, "bored", yaw=-26)
    p.rr(66, -478, 236, -434, 8, (20, 18, 26), INK, 4); p.text(104, -456, line, 36, (255, 166, 50)); p.text(182, -456, to, 24, (255, 166, 50), max_w=92)
    p.path(spline([(10, -150), (40, -172), (74, -160), (52, -128), (16, -126)], True), (255, 252, 226), INK, 5); p.glow(30, -148, 170, (255, 246, 200), .7 - .4 * day); p.rr(30, -76, 2200, -44, 6, (60, 58, 72), INK, 5)
    for i, (x0, x1) in enumerate((DOOR,) + WINS + ((1040, 1290), (1320, 1570), (1600, 1850))):
        on = i < len(V) and lit_[i] > 0; y1 = -52 if i == 0 else -208; D = soft([(x0, -456), (x1, -456), (x1, y1), (x0, y1)], 12); p.path(D, grad(-456, -208, light(gl, .2 if on else 0), gl if on else dark(gl, .28)), INK, 6)
        with inside(p, D):
            [p.ell(x0 + 40 + 62 * k, -456 + 54 + 6 * math.sin(t * 3 + k), 12, 20, None, (90, 80, 90), 5) for k in range(4)]
            if i == 0 and obert > .4 and qui is None: p.rr(x0, -110, x1, -52, 0, (120, 110, 130), INK, 5)
            if i < len(V):
                n = V[i][2] if len(V[i]) > 2 else ("raver", "oma", "punk")[i % 3]; K = cast(n); s = 1.02; y = (-150 if i == 0 else -60) + (0 if i == 0 else 90); hop = 14 * abs(math.sin(t * 7 + i)) if on else 0; fig(p, (x0 + x1) / 2, -330 + alt(K, s) - hop, s, K, "hands_up" if on and i % 2 == 0 else "stand", "q", t + i, (255, 236, 214), .05, face="laugh" if on else "flat", yaw=10 * math.sin(t + i)) if i or not qui else None
            if i == 0 and qui: qui(p, (x0 + x1) / 2, -60)
        if i == 0:
            for sd in (-1, 1):
                w = (x1 - x0) / 2 * (1 - .86 * obert); a = x0 if sd < 0 else x1 - w; p.rr(a, -456, a + w, -52, 8, (150, 196, 214), INK, 6, a=.3); p.rr(a, -456, a + w, -52, 8, None, TY, 9); p.rr(a, -456, a + w, -52, 8, None, INK, 4)
        if on: e = ease_back(clamp(lit_[i])); x = (x0 + x1) / 2; pill(p, x, -226 if i else -560, V[i][0], 62, (236, 62, 72), WHITE, e, -3 + 2 * i); pill(p, x, -148 if i else -486, V[i][1], 46, WHITE, INK, e, 2 - 2 * i, w=None if len(V[i][1]) < 9 else 244)
def tram(p, lt, dur, v, t, first):
    """The yellow tram pulls in at a street stop: its door and two windows light up one by one with a list, at `at` the doors close on Bärli inside and it leaves, and somebody runs after it. vals: up to 3 [[big, small, cast name]] (default hours of a night) · ats · linia (M10) · cap: destination · diu: what the late one shouts · qui: who is late · dia."""
    V = v.get("vals", [["20:00", "SPÄTI", "hipster"], ["23:00", "KNEIPE", "oma"], ["03:00", "CLUB", "raver"]])[:3]; at = v.get("at", dur * .72); A = v.get("ats") or [.55 + (at - .9) * k / len(V) for k in range(len(V))]; day = float(v.get("dia", 0)); q0 = DAY if day > .5 else NIT; g = lt - at
    _fons(p, day, 1236, (), t, v.get("k", 0)); inn = 1 - ease_out(prog(lt, 0, .55)) if not first else 0; go = 620 * max(0, g - .25) ** 2.1; x = 22 + 1100 * inn - go
    p.rr(0, 1300, W, 1334, 0, (92, 88, 104), INK, 5); [p.rr(0, y, W, y + 9, 0, (196, 198, 212), INK, 3) for y in (1352, 1392)]
    hopu = smooth(prog(lt, at - .5, .4)); ob = smooth(prog(lt, .5, .25)) * (1 - smooth(prog(lt, at - .05, .22)))
    def dins(z, a, b): bear(z, a, b, 250, v.get("cara", "party") if g < .9 else "aww", (215, -35) if g < .6 else (120, 60), (.6, .2), TALK[0], 0, v.get("roba", "party"), None, None, t, amb=(255, 236, 214), ka=.05, sh=0)
    with p.at(x, 1376 + (3 * math.sin(t * 40) if go > 0 else 0), 1.03): _tramvia(p, t, v.get("linia", "M10"), v.get("cap", "WARSCHAUER"), V, [clamp((lt - a) / .25) for a in A], day, ob, dins if hopu >= 1 else None, None)
    p.image(kiez.voravia(0.0), 0, 1420) ; day > 0 and p.image(kiez.voravia(1.0), 0, 1420, a=day); p.line([(0, 1420), (W, 1420)], INK, 6)
    if hopu < 1: bx = 196 + 190 * hopu; bear(p, bx, 1560 - 190 * hopu - 110 * math.sin(math.pi * hopu), 290 - 30 * hopu, "star" if lt > .5 else "cold", (130, 50) if lt > .5 else (200, 20), (.7, -.5), TALK[0], 0, v.get("roba", "party"), None, None, t, **q0, rims=[((255, 220, 140), 9, -7, .8)])
    if g > .35:          # the one who is always late
        n = v.get("qui", "opa"); K = cast(n); u = prog(g, .35, .9); xx = 1220 - 500 * ease_out(u); run = u < .95
        fig(p, xx, 1560 - (26 * abs(math.sin(t * 13)) if run else 0), 1.3, K, "walk" if run else dict(ST, lean=14, head=10, an=(50, 130), af=(40, 120)), "side" if run else "q", t * 2.2 if run else t, q0["amb"], q0["ka"], [((255, 220, 140), 8, -7, .8)], ((40, 24, 80), -9, 6, .3), flip=True, face=canvi(g, 1.1, "scream", "cry")); bafarada(p, 760, 800, v.get("diu", "HALT! HAAALT!"), (xx - 20, 1120), ease_back(prog(g, .5, .22)), size=66)

# ------------------------------------------------------------------ 2. strike day
def _uentrada(p, x, y, name, t, tanc, day):
    """Street entrance of a U-Bahn station: blue sign on two posts, railing, stairs that go down."""
    p.rr(x - 210, y - 150, x + 210, y, 6, (44, 40, 58), INK, 8); [p.rr(x - 196 + 12 * k, y - 140 + 28 * k, x + 196 - 12 * k, y - 112 + 28 * k, 2, mix((150, 146, 160), (70, 64, 90), k / 5), INK, 4) for k in range(5)]
    for sd in (-1, 1): p.rr(x + sd * 222 - 15, y - 200, x + sd * 222 + 15, y + 6, 5, (206, 200, 190), INK, 6); p.rr(x + sd * 222 - 22, y - 214, x + sd * 222 + 22, y - 196, 4, (226, 222, 212), INK, 5); p.line([(x + sd * 222, y - 210), (x + sd * 222, y - 470)], INK, 20); p.line([(x + sd * 222, y - 210), (x + sd * 222, y - 470)], (70, 74, 92), 11)
    p.rr(x - 246, y - 620, x + 246, y - 440, 14, (18, 92, 176), INK, 9); p.rr(x - 234, y - 608, x + 234, y - 452, 9, None, WHITE, 5); p.text(x, y - 560, "U", 92, WHITE); p.text(x, y - 486, name, 44, WHITE, max_w=430); day < .5 and p.glow(x, y - 530, 380, (70, 150, 255), .5)
    if tanc > 0:          # the grille comes down
        h = 170 * tanc; G = skia.Path().addRect(skia.Rect.MakeLTRB(x - 206, y - 170, x + 206, y - 170 + h))
        with inside(p, G): [p.line([(x - 206, y - 170 + k), (x + 206, y - 170 + k)], (196, 198, 212), 5) for k in range(0, 180, 20)]; [p.line([(x - 200 + 40 * k, y - 170), (x - 200 + 40 * k, y)], (150, 152, 170), 5) for k in range(11)]
        p.rr(x - 212, y - 182 + h, x + 212, y - 162 + h, 5, (226, 60, 62), INK, 6)
def _patinet(p, x, y, t): p.line([(x - 70, y - 20), (x + 64, y - 20)], INK, 20); p.line([(x - 70, y - 20), (x + 64, y - 20)], (90, 200, 150), 11); p.line([(x + 64, y - 20), (x + 88, y - 230)], INK, 13); p.line([(x + 64, y - 230), (x + 104, y - 226)], INK, 13); [p.ell(x + q, y - 8, 20, None, (60, 56, 72), INK, 5) for q in (-76, 78)]
def vaga(p, lt, dur, v, t, first):
    """Strike day at a U-Bahn entrance: the grille falls, a board says line by line what runs and what doesn't, the whole city rolls past on scooters and shopping trolleys, and at `at` Bärli leaves too, on an office chair pushed by the punk. files: [["U-BAHN", 0], ["S-BAHN", 1], ...] up to 4 (1 = runs; check it at BVG / S-Bahn) · ats · nom: station · cartell: paper on the grille · nit."""
    F = v.get("files", [["U-BAHN", 0], ["TRAM", 0], ["S-BAHN", 1]])[:4]; at = v.get("at", dur * .72); A = v.get("ats") or [.45 + (at - .7) * k / len(F) for k in range(len(F))]; day = 0.0 if v.get("nit") else 1.0; q0 = DAY if day else NIT; g = lt - at; ri = [((255, 246, 214), 8, -7, .7)]; sd = ((60, 40, 100), -9, 6, .28)
    _fons(p, day, 1236, (("litfass", 60, 1.0), ("paperera", 1030, .9)), t, v.get("k", 0)); ta = ease_out(prog(lt, .1, .3)) if not first else .3; sh = 5 * math.sin(lt * 80) * _bump(lt, .32, .35); _uentrada(p, 660 + sh, 1296, v.get("nom", "ALEXANDERPLATZ"), t, ta, day)
    if ta >= 1:
        with p.at(660, 1196, ease_back(prog(lt, .4, .2)), rot=-5): p.rr(-118, -62, 118, 62, 4, (255, 252, 236), INK, 6); p.text(0, -22, "HEUTE", 44, INK); p.text(0, 24, v.get("cartell", "NICHT."), 50, (220, 50, 60)); [p.rr(a - 24, -74, a + 24, -54, 2, (240, 220, 120), None, a=.85) for a in (-90, 90)]
    n = len(F); y0 = 740          # the board on the left
    p.line([(120, y0 - 20), (120, 1400)], INK, 20); p.line([(120, y0 - 20), (120, 1400)], (126, 130, 138), 11); p.rr(24, y0 - 50, 398, y0 + 40 + 92 * n - 40, 16, (34, 34, 50), INK, 9)
    for k, (nm, ok) in enumerate(F):
        e = ease_back(prog(lt, float(A[k]), .24)); y = y0 + 92 * k
        if e > 0: p.rr(40, y - 38, 382, y + 38, 10, (50, 160, 96) if ok else (70, 64, 92), None); p.text(172, y + 2, nm, 56, WHITE if ok else (176, 168, 196), max_w=240); p.glow(336, y, 100, (120, 255, 170) if ok else (255, 70, 80), .5); tick(p, 336, y, 27 * e) if ok else cross(p, 336, y, 27 * e)
    def roda(k, x):          # who rolls past
        if k == 0: _patinet(p, x, 1446, t); K = cast("boss"); fig(p, x - 20, 1420, 1.24, K, dict(ST, lean=10, an=(44, 76), af=(40, 74)), "side", t, q0["amb"], q0["ka"], ri, sd, face="smug")
        elif k == 1:          # oma in the trolley
            K = cast("oma"); fig(p, x + 74, 1452, 1.0, K, dict(ST, lean=-6, an=(130, 160), af=(120, 150)), "q", t, q0["amb"], q0["ka"], ri, sd, face="laugh"); p.path(poly([(x - 30, 1290), (x + 176, 1290), (x + 150, 1410), (x, 1410)]), (190, 200, 214), None, a=.6); [p.line([(x - 30 + 30 * i, 1290), (x + 22 * i, 1410)], (120, 124, 146), 6) for i in range(8)]; [p.line([(x - 30 + 10 * i, 1290 + 40 * i), (x + 176 - 9 * i, 1290 + 40 * i)], INK, 7) for i in range(4)]; p.line([(x, 1410), (x + 150, 1430)], INK, 8); [p.ell(x + q, 1446, 15, None, (60, 56, 72), INK, 5) for q in (10, 146)]
            K = cast("student"); fig(p, x - 120, 1462, 1.16, K, "walk", "side", t * 2, q0["amb"], q0["ka"], ri, sd, face="open")
        else: [p.ell(x + q, 1452, 13, None, (255, 150, 60), INK, 4) for q in (-34, -12, 22, 44)]; K = cast("amt"); fig(p, x, 1440, 1.16, K, dict(ST, lean=-10, an=(60, 70), af=(-60, -70), ln=(20, 0), lf=(-14, -10)), "side", t, q0["amb"], q0["ka"], ri, sd, face="shock", hold=coses("amt"))
    for k in range(3): u = lt - (.5 + .95 * k) * min(1, dur / 4); u > 0 and roda(k, -260 + 620 * u)
    dx = 420 * max(0, g - .25) ** 1.7; bx = 900 + dx; bump = 6 * abs(math.sin(t * 22)) * (g > .1)          # the office chair
    if g > -.45:
        K = cast("punk"); u = ease_out(prog(lt, at - .45, .4)); fig(p, bx - 190 - 560 * (1 - u), 1572, 1.34, K, "walk" if u < 1 or g > .1 else dict(ST, lean=16, an=(56, 84), af=(50, 80)), "side", t * 2, q0["amb"], q0["ka"], ri, sd, face="grin")
    seat = True; p.line([(bx, 1470), (bx, 1548)], INK, 18); [(p.line([(bx, 1548), (bx + a, 1564)], INK, 15), p.ell(bx + a, 1572, 12, None, (60, 56, 72), INK, 4)) for a in (-84, -30, 40, 86)] if seat or True else None
    p.rr(bx - 116, 1236 - bump, bx - 72, 1450 - bump, 20, (52, 60, 90), INK, 8); bear(p, bx + 10 + (0 if seat else 30), 1500 - bump, 250, "yay" if g > .35 else "nervous" if g > -.3 else "grumpy" if lt > .4 else "normal", (130, 50) if g > .35 else None, (.7, 0), TALK[0], 0, v.get("roba", "office"), None, None, t, **q0, rims=ri, shade=sd, sh=0 if seat else .5)
    p.rr(bx - 104, 1446 - bump, bx + 100, 1482 - bump, 15, (66, 76, 112), INK, 8)
    if g > .15: [p.curve([(bx - 330 - 60 * k, 1300 + 70 * k), (bx - 420 - 60 * k, 1296 + 70 * k)], None, WHITE, 9, .7) for k in range(4)]; bafarada(p, 600, 1020, v.get("diu", "ICH KOMME\nZU SPÄT!"), (min(bx, 900), 1180), ease_back(prog(g, .15, .2)), size=62)

# ------------------------------------------------------------------ 3. the radio tower and the price that falls
def _funk(p, x, y, s, day, lit_, t):
    """Funkturm: lattice on four feet, the restaurant box low on it, a small deck on top."""
    c = mix((126, 110, 150), (232, 228, 224), day); c = mix(c, (255, 190, 90), .6 * lit_)
    with p.at(x, y, s):
        w = lambda yy: 104 * (1 - yy / -1000) ** 1.5 + 17; Y = [-k * 62 for k in range(15)]
        for a, b in zip(Y, Y[1:]): wa, wb = w(a), w(b); [p.line(q, INK, 11) for q in ([(-wa, a), (wb, b)], [(wa, a), (-wb, b)], [(-wb, b), (wb, b)])]; [p.line(q, c, 5) for q in ([(-wa, a), (wb, b)], [(wa, a), (-wb, b)], [(-wb, b), (wb, b)])]
        for sd in (-1, 1): L = [(sd * w(q), q) for q in Y]; p.line(L, INK, 19); p.line(L, c, 11)
        p.path(poly([(-96, -330), (96, -330), (70, -262), (-70, -262)]), dark(c, .25), INK, 7); p.rr(-112, -386, 112, -330, 5, c, INK, 8); [p.rr(-104 + 24 * k, -376, -86 + 24 * k, -344, 2, (255, 222, 130) if day < .5 or lit_ > .5 else (110, 150, 176), INK, 3) for k in range(9)]
        p.rr(-40, -930, 40, -886, 4, c, INK, 7); p.rr(-28, -966, 28, -930, 4, light(c, .2), INK, 6); p.line([(0, -966), (0, -1070)], INK, 9); p.line([(0, -966), (0, -1070)], (226, 60, 62), 4); p.glow(0, -1070, 60, (255, 70, 70), .5 + .4 * math.sin(t * 4)); lit_ > 0 and p.glow(0, -420, 620, (255, 180, 80), .4 * lit_)
def _vaca(p, x, y, s, t, tx):
    with p.at(x, y, s, rot=2 * math.sin(t * 2)):
        p.path(spline([(-150, 320), (-130, 90), (0, 40), (130, 90), (150, 320)], True), WHITE, INK, 9); p.path(spline([(40, 120), (120, 130), (130, 240), (60, 230)], True), (50, 44, 60), None)
        for sd in (-1, 1): p.path(spline([(sd * 92, -66), (sd * 190, -96 + 9 * math.sin(t * 5)), (sd * 180, -40), (sd * 100, -28)], True), (236, 190, 186), INK, 8); p.path(spline([(sd * 54, -110), (sd * 92, -176), (sd * 86, -112)], True), (240, 226, 190), INK, 7)
        p.path(spline([(-104, -90), (0, -138), (104, -90), (96, 30), (74, 100), (-74, 100), (-96, 30)], True), WHITE, INK, 9); p.path(spline([(-100, -80), (-40, -122), (-22, -40), (-60, 20), (-98, 10)], True), (50, 44, 60), None); p.path(spline([(-92, 46), (0, 14), (92, 46), (84, 116), (0, 136), (-84, 116)], True), (246, 176, 176), INK, 8); [p.ell(q, 70, 12, 16, (150, 80, 90), None) for q in (-34, 34)]
        bl = .1 if t % 2.6 < .12 else 1; [(p.ell(q, -38, 25, 27 * bl, WHITE, INK, 5), p.ell(q + 5, -34, 11, 12 * bl, INK, None)) for q in (-46, 46)]; cz = 12 * math.sin(t * 7); p.curve([(-26 + cz, 104), (4 + cz, 112), (34 + cz, 102)], None, INK, 6); p.line([(30 + cz, 102), (96 + cz, 86)], (90, 160, 70), 8); p.ell(104 + cz, 82, 15, None, (255, 220, 70), INK, 5)
        p.rr(112, -30, 196, 34, 8, (255, 206, 50), INK, 6); p.text(154, 3, tx, 40, INK, max_w=70)
def funkturm(p, lt, dur, v, t, first):
    """The fair under the Funkturm: the clock on the tower runs to the hour when it gets cheaper, at `at` the big price falls and breaks, the new one lights the whole tower, and a cow with a ticket is already in. abans / ara: prices (check them) · hora: the hour · de: hour the clock starts at · peu: small line under the new price · dia."""
    at = v.get("at", dur * .58); day = float(v.get("dia", 0)); q0 = DAY if day > .5 else NIT; g = lt - at; on = ease_out(prog(g, 0, .2)) if g > 0 else 0
    if day > .5: p.rr(0, 0, W, H, 0, grad(0, 1240, (112, 186, 236), (250, 236, 212)), None)
    else: sky(p, 0)
    p.image(decor.city(day < .5), 0, 30) if v.get("fons") else None; kiez.tv_far(p, 130, 1180, .34, day < .5); _funk(p, 540, 1236, 1.02, day, on if day < .5 else 0, t)
    hc = mix((84, 70, 112), (226, 216, 200), day); gl = (255, 220, 130) if day < .5 else (120, 156, 180)          # halls: long box + the round glass front
    p.rr(-20, 1046, 1100, 1250, 0, hc, INK, 7); p.rr(-20, 1030, 1100, 1054, 3, light(hc, .2), INK, 6); [p.rr(14 + 62 * k, 1078, 52 + 62 * k, 1180, 3, gl, INK, 4) for k in range(18)]
    p.rr(330, 986, 750, 1250, 10, light(hc, .1), INK, 8); [p.rr(350 + 48 * k, 1010, 384 + 48 * k, 1160, 3, gl, INK, 4) for k in range(8)]; p.rr(310, 1160, 770, 1206, 6, (240, 110, 40), INK, 7); p.text(540, 1185, v.get("cartell", "HALLEN 1-26"), 42, WHITE, max_w=430)
    p.image(kiez.voravia(0.0), 0, 1240); day > 0 and p.image(kiez.voravia(1.0), 0, 1240, a=day)
    h1 = float(str(v.get("hora", "14:00")).replace(":", ".").split(".")[0]); h0 = float(v.get("de", h1 - 4)); h = h0 + (h1 - h0) * clamp(lt / max(.2, at)); cx, cy, pu = 250, 860, 1 + .16 * _bump(lt, at, .3)
    with p.at(cx, cy, pu): p.ell(6, 12, 132, None, (10, 6, 24), None, a=.35, blur=8); p.ell(0, 0, 130, None, WHITE, INK, 11); p.ell(0, 0, 114, None, None, (226, 60, 62), 5); [p.line([(96 * math.sin(k * math.pi / 6), -96 * math.cos(k * math.pi / 6)), (108 * math.sin(k * math.pi / 6), -108 * math.cos(k * math.pi / 6))], INK, 8) for k in range(12)]; [p.line([(0, 0), (L * math.sin(a), -L * math.cos(a))], INK, w_) for L, a, w_ in ((58, h * math.tau / 12, 15), (88, h * math.tau, 9))]; p.ell(0, 0, 12, None, (226, 60, 62), INK, 4)
    hh = int(h); pill(p, cx, 1024, f"{hh}:{int((h - hh) * 60) // 15 * 15:02d}", 64, (34, 34, 50), (255, 190, 70))
    a_, b_ = v.get("abans", "€17"), v.get("ara", "€12"); P = 820          # the price hangs from the tower
    if g < .05: sw = 4 * math.sin(t * 2.4); _preu(p, P, 890, a_, (226, 52, 64), sw, 1)
    else:
        u = g; [_preu(p, P + sd * 120 * u * 3, 890 + 1500 * u * u - 200 * u, a_, (150, 120, 140), sd * 200 * u, 1, half=sd) for sd in (-1, 1)] if u < .7 else None; e = ease_back(prog(g, .12, .28)); p.glow(P, 900, 330, (120, 255, 170), .5 * min(1, e)); _preu(p, P, 890, b_, (44, 176, 100), 3 * math.sin(t * 2.4), max(.01, e)); v.get("peu", "") and pill(p, P, 1034, v["peu"], 44, WHITE, INK, ease_back(prog(g, .35, .25)))
    j = 26 * abs(math.sin(t * 8)) if g > 0 else 0; bear(p, 320, 1600 - j, 300, (v.get("cara", "yay") if g > 0 else "bored" if lt > .35 * at else "broke"), ((130, 50) if g > 0 else None), (.5, -.9), TALK[0], 0, v.get("roba", "tourist"), None, None, t, **q0, rims=[((255, 210, 130), 9, -8, .8)])
    if g > .45 and v.get("vaca", True): u = ease_back(prog(g, .45, .35)); _vaca(p, 800, 1720 - 310 * u, 1.2, t, v.get("vaca_tx", "VIP")); bafarada(p, 590, 1100, v.get("diu", "MUUUH."), (770, 1200), ease_back(prog(g, .75, .2)), size=64)
def _preu(p, x, y, tx, c, rot, e, half=0):
    w = 90 + 52 * len(tx)
    with p.at(x, y, e, rot=rot):
        p.c.save(); half and p.c.clipRect(skia.Rect.MakeLTRB(-400 if half < 0 else 0, -200, 0 if half < 0 else 400, 200)); p.rr(-w / 2 + 8, -86, w / 2 + 8, 102, 18, (10, 6, 24), None, a=.35, blur=8); p.rr(-w / 2, -94, w / 2, 90, 18, c, INK, 10); p.rr(-w / 2 + 12, -82, w / 2 - 12, 78, 12, None, WHITE, 5, .8); p.text(0, 0, tx, 132, WHITE, max_w=w - 44); p.c.restore()

# ------------------------------------------------------------------ 4. posters on a Litfaß column
PC = [(240, 84, 76), (54, 140, 190), (250, 190, 60), (88, 168, 110), (176, 106, 200)]
def _cartell(p, x, y, w, h, c, a, b, u, rot=0.0):
    """A poster that gets slapped on the column and smoothed from the top: u 0..1."""
    if u <= 0: return
    dk = INK if sum(c) > 480 else WHITE; z = 1 + .5 * (1 - min(1, u * 2.4))
    with p.at(x, y, z, rot=rot + 9 * (1 - min(1, u * 2))):
        D = poly([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]); p.path(D, c, INK, 7)
        with inside(p, D): p.ell(w * .34, -h * .2, h * .5, None, light(c, .22), None, a=.7); p.rr(-w / 2, -h / 2, w / 2, -h / 2 + 12, 0, dk, None, a=.35); [p.line([(-w / 2, -h / 2 + k), (w / 2, -h / 2 + k - 60)], WHITE, 14, .5 * (1 - u)) for k in range(0, int(h) + 60, 46)]
        p.text(0, -h * .17, a, h * .46, dk, max_w=w - 46); b and p.text(0, h * .27, b, h * .24, dk, max_w=w - 46)
def cartell(p, lt, dur, v, t, first):
    """Bärli with glue and a brush pastes posters on a giant Litfaß column, one line of a list each; at `at` the last one covers him too and his head bursts through the paper. vals: up to 3 [["SA 9", "FLOHMARKT"], ...] (big, small) · ats · final: words on the last poster (default "NO EXCUSES") · dia · roba."""
    V = v.get("vals", [["€0", "MUSEUM"], ["€0", "KONZERT"], ["€0", "AUSBLICK"]])[:3]; at = v.get("at", dur * .74); A = v.get("ats") or [.3 + (at - .4) * k / len(V) for k in range(len(V))]; day = float(v.get("dia", 1)); q0 = DAY if day > .5 else NIT; g = lt - at; ri = [((255, 246, 214), 9, -8, .7)]
    _fons(p, day, 1236, (("fanal", 1020, 1.1), ("bici", 120, 1.0)), t, v.get("k", 1)); X0, X1, Y0, Y1 = 200, 800, 750, 1500; cr = (70, 112, 98); shk = 5 * math.sin(lt * 70) * max([_bump(lt, float(a), .2) for a in A + [at]]); p.c.save(); p.c.translate(shk, 0)
    p.ell(500, Y1 + 30, 350, 30, (10, 6, 24), None, a=.4, blur=12); p.rr(X0 - 26, Y1 - 50, X1 + 26, Y1 + 30, 10, (156, 150, 154), INK, 9); B = skia.Path().addRect(skia.Rect.MakeLTRB(X0, Y0, X1, Y1 - 46)); p.path(B, (232, 222, 202), INK, 9); r = R(4)
    with inside(p, B):
        for k in range(16): x, y = r.uniform(X0, X1), r.uniform(Y0, Y1); w_, h_ = r.uniform(90, 200), r.uniform(70, 150); c = mix(PC[k % 5], (226, 216, 200), .62); p.path(poly([(x, y), (x + w_, y + 6), (x + w_ - 20, y + h_), (x + w_ * .5, y + h_ - 22), (x + 8, y + h_)]), c, dark(c, .25), 3); [p.line([(x + 14, y + 24 + 20 * i), (x + w_ - 40, y + 26 + 20 * i)], dark(c, .35), 5, .5) for i in range(3)]
        n = len(V); ph = 640 / n
        for k, (a, b) in enumerate((q[0], q[1] if len(q) > 1 else "") for q in V): _cartell(p, 500, Y0 + 30 + ph * (k + .5), 540, ph - 22, PC[(k + int(v.get("k", 0))) % 5], a, b, prog(lt, float(A[k]), .3), (-2, 2, -1)[k])
        p.rr(X1 - 130, Y0, X1, Y1, 0, (30, 14, 60), None, a=.24); p.rr(X0, Y0, X0 + 46, Y1, 0, (30, 14, 60), None, a=.16); p.rr(X0 + 70, Y0, X0 + 104, Y1, 0, WHITE, None, a=.13)
    [piece(p, spline([(q - 20, Y0 - 52), (q - 18, Y0 - 88), (q, Y0 - 108), (q + 18, Y0 - 88), (q + 20, Y0 - 52)], True), light(cr, .1), 5) for q in range(X0 + 20, X1, 80)]; piece(p, soft([(X0 - 34, Y0 + 12), (X1 + 34, Y0 + 12), (X1 + 10, Y0 - 56), (X0 - 10, Y0 - 56)], 9), cr, 8); p.c.restore()
    act = max([k for k in range(n) if lt >= float(A[k]) - .25] or [0]); yy = lambda k: 1330 + ph * (k - (n - 1) / 2) * .62; u = smooth(prog(lt, float(A[act]) - .25, .25)); by = yy(max(0, act - 1)) + (yy(act) - yy(max(0, act - 1))) * u
    for q in (826, 1010): p.line([(q, 1610), (q - 26, 760)], INK, 21); p.line([(q, 1610), (q - 26, 760)], (206, 156, 100), 12)          # the ladder
    for k in range(9): y = 820 + 92 * k; d = -26 * (1610 - y) / 850; p.line([(826 + d, y), (1010 + d, y)], INK, 18); p.line([(826 + d, y), (1010 + d, y)], (226, 180, 120), 10)
    if g < -.02:
        hit = max(_bump(lt, float(a) - .05, .32) for a in A); wob = math.sin(t * 9) * 10; bear(p, 900, by + 90, 300, v.get("cara", "determined"), (176 - 22 * hit + wob * .5, -35), (-.9, -.2), TALK[0], 0, v.get("roba", "painter"), None, None, t, **q0, rims=ri, sh=0)
        hx, hy = 690 + 24 * math.sin(t * 9), by - 250 - 60 * hit; p.line([(750, by - 96 - 40 * hit), (hx, hy)], INK, 20); p.line([(750, by - 96 - 40 * hit), (hx, hy)], (206, 156, 100), 11); p.path(soft([(hx - 66, hy - 16), (hx + 50, hy - 40), (hx + 60, hy + 2), (hx - 52, hy + 30)], 8), (240, 232, 210), INK, 7); [p.ell(hx - 40 + 30 * k, hy + 40 + (t * 160 + 50 * k) % 110, 6, 10, (246, 244, 236), INK, 3) for k in range(3)]
        p.line([(1000, by - 30), (1000, by + 30)], INK, 6); p.path(poly([(958, by + 30), (1042, by + 30), (1030, by + 116), (970, by + 116)]), (90, 160, 200), INK, 7); p.ell(1000, by + 30, 42, 11, WHITE, INK, 5)
    else:          # pasted over
        e = prog(g, -.02, .22); _cartell(p, 600, 1110, 780, 600, (255, 206, 50), "", "", e, -4); e >= .6 and p.text(590, 900, v.get("final", "NO EXCUSES"), 190, INK, max_w=700); hb = ease_back(prog(g, .42, .25))
        if 0 < g < .42 and e >= 1: q = 1 + .2 * abs(math.sin(g * 40)); p.path(spline([(540, 1260), (620, 1210), (700, 1260), (690, 1350), (620, 1370), (550, 1350)], True), (250, 190, 40), INK, 5 * q)
        if hb > 0:
            HO = spline([(620 + (158 + 26 * (k % 2)) * hb * math.cos(k * .524), 1270 + (142 + 26 * (k % 2)) * hb * math.sin(k * .524)) for k in range(12)], True); p.path(HO, (70, 50, 70), INK, 8)
            [p.path(poly([(620 + 160 * hb * math.cos(a - .2), 1270 + 146 * hb * math.sin(a - .2)), (620 + 160 * hb * math.cos(a + .2), 1270 + 146 * hb * math.sin(a + .2)), (620 + 232 * hb * math.cos(a), 1270 + 214 * hb * math.sin(a))]), (255, 232, 150), INK, 5) for a in (.5, 1.5, 2.7, 3.7, 4.6, 5.7)]
            CL = skia.Path(HO); CL.addRect(skia.Rect.MakeLTRB(400, 800, 840, 1270))
            with inside(p, CL): bear(p, 620, 1270 + 262 + 120 * (1 - hb), 268, "shock" if g < .9 else v.get("fi", "proud"), None, (.2, 0), TALK[0], 0, v.get("roba", "painter"), None, None, t, **q0, sh=0)
            r = R(3); [p.poly([(620 + a * g + 9, 1200 + b * g + 900 * g * g), (620 + a * g - 8, 1206 + b * g + 900 * g * g), (620 + a * g, 1220 + b * g + 900 * g * g)], PC[k % 5], None) for k in range(24) for a, b in ((r.uniform(-700, 700), r.uniform(-900, -100)),)]

# ------------------------------------------------------------------ 5. under the bridge
def _llanto(p, x, y, s, day):
    """The double lantern of the Admiralbrücke."""
    with p.at(x, y, s):
        p.line([(0, 0), (0, -330)], INK, 17); p.line([(0, 0), (0, -330)], (50, 66, 70), 9); p.curve([(-62, -300), (-40, -268), (0, -290), (40, -268), (62, -300)], None, INK, 11)
        for sd in (-1, 1): X = sd * 62; p.path(poly([(X - 19, -302), (X + 19, -302), (X + 30, -368), (X - 30, -368)]), (255, 232, 160) if day < .5 else (226, 236, 236), INK, 6); p.path(poly([(X - 36, -366), (X + 36, -366), (X, -402)]), (50, 66, 70), INK, 5); day < .5 and p.glow(X, -336, 190, (255, 206, 120), .7)
def _inflable(p, x, y, s, t, c=(246, 200, 50)):
    with p.at(x, y, s): p.path(spline([(-190, -40), (-206, 10), (-150, 54), (0, 64), (150, 54), (206, 10), (190, -40), (0, -14)], True), c, INK, 9); p.curve([(-180, 6), (0, 34), (180, 6)], None, light(c, .5), 9); p.text(0, 20, "B·OOT 30", 34, INK)
def canal(p, lt, dur, v, t, first):
    """Dusk on the Landwehrkanal, seen from the water: friends with beers sit on the railing of the Admiralbrücke, Bärli drifts out from under the arch in a rubber boat, a sign in the water says `preu`, and at `at` a window opens: too loud. preu: [text, small line] or None · ruhe: what the neighbour shouts · qui: three on the bridge · dia."""
    at = v.get("at", dur * .6); day = float(v.get("dia", .25)); g = lt - at; q0 = NIT if day < .5 else DAY; am = dict(amb=mix((120, 90, 150), (255, 236, 214), day), ka=.2); ri = [((255, 196, 120), 9, -8, .9)]; sd = ((50, 30, 100), -9, 6, .3)
    p.rr(0, 0, W, 1100, 0, grad(0, 1000, mix((44, 36, 104), (120, 190, 236), day), mix((214, 96, 120), (250, 226, 200), day), mix((255, 176, 110), (255, 240, 214), day)), None); kiez.tv_far(p, 560, 960, .4, day < .5)
    for sd_ in (-1, 1):          # houses and trees on both banks, towards the far end
        for k in range(3): z = 1 - .27 * k; w_ = 210 * z; x = 540 + sd_ * (440 - 130 * k); h_ = 420 * z; c = mix(((224, 190, 150), (206, 160, 140), (226, 206, 170))[k], (70, 50, 110), .5 * (1 - day)); p.rr(x - w_ / 2, 960 - h_, x + w_ / 2, 990, 0, c, INK, 6); p.rr(x - w_ / 2 - 6, 950 - h_, x + w_ / 2 + 6, 966 - h_, 2, light(c, .2), INK, 5); [p.rr(x - w_ / 2 + (20 + 48 * i) * z, 960 - h_ + (34 + 84 * j) * z, x - w_ / 2 + (48 + 48 * i) * z, 960 - h_ + (86 + 84 * j) * z, 2, (255, 214, 120) if (i * 3 + j * 5 + k) % 4 else dark(c, .4), INK, 3) for i in range(4) for j in range(4)]
        [tree(p, 540 + sd_ * (300 - 70 * k), 1000, .8 - .2 * k, mix((60, 70, 90), (90, 140, 80), .3 + .7 * day)) for k in range(2)]
    WA = mix((70, 52, 120), (110, 160, 180), day); p.rr(0, 985, W, H, 0, grad(985, H, mix(WA, (255, 170, 120), .55), WA, dark(WA, .45)), None)
    BY = 1010; c = mix((70, 84, 92), (110, 130, 130), day); AR = skia.Path(); AR.moveTo(-40, BY - 20); AR.lineTo(1120, BY - 20); AR.lineTo(1120, 1290); AR.lineTo(1000, 1290); AR.cubicTo(900, 1010 + 50, 180, 1010 + 50, 80, 1290); AR.lineTo(-40, 1290); AR.close(); p.path(AR, c, INK, 9)          # cast-iron arch
    with inside(p, AR): [p.line([(60 + 64 * k, BY - 20), (60 + 64 * k, 1290)], dark(c, .35), 7) for k in range(16)]; p.rr(-40, BY - 20, 1120, BY + 22, 0, light(c, .2), INK, 6); [p.ell(x, BY + 2, 9, None, light(c, .5), INK, 3) for x in range(30, 1080, 60)]
    bank = mix((110, 92, 130), (190, 180, 170), day); [p.path(poly([(x0, 1150), (x1, 1150), (x2, 1320), (x0, 1320)]), bank, INK, 8) for x0, x1, x2 in ((-20, 90, 140), (1100, 990, 940))]
    for a in (150, 930): _llanto(p, a, BY - 24, 1.0, day)
    N = v.get("qui", ["hipster", "punk", "student"]); hu = g > 0
    for k, (n, x) in enumerate(zip(N, (330, 545, 755))): K = cast(n); s = .96; fig(p, x, BY + 90, s, K, "sit", "q", t + k, am["amb"], am["ka"], ri, sd, flip=k == 2, face=canvi(lt, at + .15 + .08 * k, ("laugh", "open", "smile")[k], ("o", "shock", "worried")[k]), hold=coses("raver"), talk=.5 + .5 * math.sin(t * 12 + k) if not hu and k < 2 else 0)
    for x in range(20, 1080, 36): p.line([(x, BY - 20), (x, BY - 106)], INK, 7, .9) if not any(abs(x - q) < 92 for q in (330, 545, 755)) else None
    [p.line([(a, BY - 108), (b, BY - 108)], INK, 15) or p.line([(a, BY - 108), (b, BY - 108)], c, 7) for a, b in ((-10, 250), (424, 458), (636, 666), (846, 1090))]
    if not hu: [p.text(300 + 220 * k + 20 * math.sin(t * 2 + k), 740 - 70 * ((t * .7 + k * .37) % 1), q, 70, WHITE, a=.9 * (1 - (t * .7 + k * .37) % 1)) for k, q in enumerate(("HAHA", "PROST!", "HA!"))]
    sw = lambda y: 9 * math.sin(t * 2.2 + y * .02); [p.line([(x + sw(y), y), (x + w_ + sw(y), y)], mix((255, 210, 150), WHITE, day), 6, .5) for x, y, w_ in ((120, 1350, 130), (720, 1380, 190), (330, 1620, 160), (820, 1560, 120), (60, 1500, 110))]
    u = ease_out(prog(lt, 0, max(.6, at * .8))); bx, by, bs = 520 - 60 * u, 1290 + 210 * u, .62 + .5 * u; bo = 7 * math.sin(t * 2.4)
    p.ell(bx, by + 46 * bs, 240 * bs, 24 * bs, (20, 10, 50), None, a=.35, blur=9); p.path(spline([(bx - 180 * bs, by - 30 * bs + bo), (bx - 90 * bs, by - 74 * bs + bo), (bx + 90 * bs, by - 74 * bs + bo), (bx + 180 * bs, by - 30 * bs + bo), (bx, by + 10 * bs + bo)], True), (206, 156, 30), INK, 8 * bs); p.c.save(); p.c.clipRect(skia.Rect.MakeLTRB(0, 0, W, by + bo + 20 * bs)); bear(p, bx, by + bo + 86 * bs, 300 * bs, ("shush" if g < 1 else "scared") if hu else v.get("cara", "zen"), None, (0, -.6), TALK[0], 0, v.get("roba", "lake"), None, None, t, **am, rims=ri, shade=sd, sh=0); p.c.restore(); _inflable(p, bx, by + bo, bs * 1.06, t); [p.curve([(bx - a * bs, by + 60 * bs), (bx - (a + 60) * bs, by + 70 * bs)], None, WHITE, 6, .6) for a in (230, 300)]
    P = v.get("preu", ["€1.80", "SPÄTI BEER"])
    if P: e = ease_back(prog(lt, v.get("preu_at", dur * .25), .25)); e > 0 and (p.line([(858, 1360), (858, 1560)], INK, 18), pill(p, 858, 1330 + bo, P[0], 92, (44, 176, 100), WHITE, e, 3), len(P) > 1 and P[1] and pill(p, 858, 1424 + bo, P[1], 42, WHITE, INK, e, -2))
    if hu:          # the window
        e = ease_back(prog(g, 0, .2)); x, y = 905, 740; p.glow(x, y, 300 * e, (255, 220, 130), .6); p.rr(x - 92, y - 110 * e, x + 92, y + 110, 6, (255, 226, 140), INK, 9)
        with inside(p, skia.Path().addRect(skia.Rect.MakeLTRB(x - 88, y - 106 * e, x + 88, y + 106))): cap(p, x, y + 22, 1.15, v.get("veina", "oma"), t, "scream" if g < 1.1 else "suspicious", yaw=-22, talk=.5 + .5 * math.sin(t * 20))
        [p.rr(x + sd_ * 128 - 32, y - 112, x + sd_ * 128 + 32, y + 112, 4, (92, 130, 110), INK, 7) for sd_ in (-1, 1)]; p.rr(x - 110, y + 104, x + 110, y + 126, 4, WHITE, INK, 7); bafarada(p, 420, 690, v.get("ruhe", "RUHE!\nES IST ZEHN!"), (780, 750), ease_back(prog(g, .08, .22)), size=70)

# ------------------------------------------------------------------ 6. the museum that is a ship
def _bode(p, t, day, on):
    """Bode-Museum from the tip of the island: round front with columns, dome, two long wings. Origin = waterline under the tip; about 900 wide."""
    c = mix((120, 98, 140), (214, 196, 166), day); d = dark(c, .2); gl = (255, 220, 130) if day < .5 or on else (110, 140, 164)
    for sd in (-1, 1):
        p.path(poly([(sd * 170, -420), (sd * 520, -330), (sd * 520, -40), (sd * 170, 0)]), d if sd > 0 else c, INK, 8); p.path(poly([(sd * 170, -446), (sd * 530, -350), (sd * 530, -324), (sd * 170, -410)]), light(c, .15), INK, 6)
        for i in range(5):
            x = sd * (212 + 64 * i); k = 1 - .05 * i; top = -360 + 17 * i
            for y, h in ((top, 96), (top + 142, 92)): p.rr(x - 17, y, x + 17, y + h * k, 15 if y == top else 4, gl, INK, 5)
    for k, (w, y0, y1) in enumerate(((226, -40, 24), (206, -220, -40), (200, -430, -220))): p.rr(-w, y0, w, y1, 16, mix(c, WHITE, .08 * k), INK, 8)
    for i in range(7):          # the round front: arches below, columns above
        a = -1.2 + .4 * i; x = 186 * math.sin(a); w = 23 * math.cos(a) + 3; p.rr(x - w, -186, x + w, -60, w, gl, INK, 5); p.rr(x - w * .8, -392, x + w * .8, -262, 4, gl, INK, 5)
        if i < 6: b = a + .2; x = 196 * math.sin(b); p.rr(x - 8, -418, x + 8, -226, 3, light(c, .35), INK, 4)
    p.rr(-216, -452, 216, -426, 5, light(c, .25), INK, 7); p.rr(-216, -230, 216, -210, 5, light(c, .25), INK, 6); [p.path(spline([(x - 9, -452), (x - 8, -486), (x, -498), (x + 8, -486), (x + 9, -452)], True), light(c, .3), INK, 4) for x in (-200, -130, 130, 200)]
    DO = mix((74, 62, 92), (96, 92, 104), day); p.rr(-150, -512, 150, -450, 6, c, INK, 7); [p.ell(x, -482, 15, None, gl, INK, 4) for x in (-96, -48, 0, 48, 96)]; p.path(spline([(-156, -512), (-140, -606), (-70, -672), (0, -688), (70, -672), (140, -606), (156, -512)], False), DO, INK, 8); [p.curve([(x * 1.0, -514), (x * .86, -600), (x * .4, -676)], None, light(DO, .25), 6) for x in (-100, -50, 0, 50, 100)]; p.rr(-42, -716, 42, -684, 5, light(DO, .2), INK, 6)
def vaixell(p, lt, dur, v, t, first):
    """The Bode-Museum at the tip of Museum Island turns into a ship: Bärli is the captain on the dome, at `at` the horn blows, the whole building ploughs through the Spree towards us and a flag goes up. abans: small sign before (e.g. "€12") · diu: the flag ("€0") · peu: line under it · dia · roba."""
    at = v.get("at", dur * .48); day = float(v.get("dia", 1)); g = lt - at; mv = smooth(prog(g, 0, 1.2)) if g > 0 else 0; q0 = DAY if day > .5 else NIT
    p.rr(0, 0, W, 1260, 0, grad(0, 1200, mix((30, 26, 84), (104, 176, 232), day), mix((160, 90, 140), (255, 224, 180), day)), None); day < .5 and sky(p, 0); [p.ell(150 + 420 * k + 14 * t, 800 + 50 * (k % 2), 90, 26, WHITE, None, a=.6 * day + .1, blur=9) for k in range(3)]; kiez.tv_far(p, 180 - 30 * mv, 1210, .78, day < .5)
    for k in range(9): x = -30 + 140 * k; h = 90 + 50 * ((k * 7) % 3); c = mix((70, 56, 110), ((206, 176, 156), (226, 206, 176), (196, 150, 140))[k % 3], day); p.rr(x, 1230 - h, x + 136, 1250, 0, c, INK, 5); [p.rr(x + 18 + 38 * i, 1250 - h + 10 + 40 * j, x + 38 + 38 * i, 1250 - h + 32 + 40 * j, 2, (255, 214, 120) if day < .5 else (120, 150, 170), None) for i in range(3) for j in range(2)]
    WA = mix((40, 40, 96), (70, 136, 164), day); p.rr(0, 1236, W, H, 0, grad(1236, H, light(WA, .25), WA, dark(WA, .35)), None)
    rock = (2.2 * math.sin(t * 2.6)) * mv + 1.5 * math.sin(lt * 60) * _bump(lt, at, .5); S = .71 + .09 * mv; y = 1400 + 30 * mv + 10 * math.sin(t * 2.6 + 1) * mv
    with p.at(540, y, S, rot=rock):
        if g > 0: [p.ell(40 + 16 * math.sin(j) + 120 * u * u, -730 - 250 * u, 30 + 66 * u, None, (246, 246, 250), None, a=.8 * (1 - u), blur=6) for j in range(6) for u in ((g * .8 + j / 6) % 1,) if g > j / 8]
        _bode(p, t, day, g > 0); cp = (150, 120, 100); p.rr(-540, -8, 540, 60, 8, mix((90, 80, 110), (170, 160, 150), day), INK, 8) if mv < .02 else p.path(poly([(-540, -30), (-226, 10), (0, 26), (226, 10), (540, -30), (430, 120), (0, 170), (-430, 120)]), (200, 60, 62), INK, 9)
        bear(p, 0, -706, 190, (v.get("cara", "yay") if g > .05 else "smug"), (130, 50) if g > .05 else None, (0, .3), TALK[0], 0, v.get("roba", "sailor"), None, None, t, **q0, rims=[((255, 236, 190), 7, -6, .7)], sh=.3)
        tx = v.get("diu", "€0"); e = ease_back(prog(g, .35, .3))          # flag pole on the right wing
        p.line([(284, -390), (284, -800)], INK, 17); p.line([(284, -390), (284, -800)], (226, 206, 160), 8)
        if e > 0: y_ = -420 - 360 * min(1, e); wv = lambda q: 14 * math.sin(t * 7 - q * 3); F_ = [(284, y_), (374, y_ + wv(.6)), (474, y_ + wv(1.4)), (474, y_ + 150 + wv(1.4)), (374, y_ + 150 + wv(.6)), (284, y_ + 150)]; p.path(soft(F_, 6), (226, 54, 64), INK, 8); p.text(378, y_ + 76 + wv(.8) * .7, tx, 92, WHITE, max_w=160)
        elif v.get("abans"): pill(p, 380, -470, v["abans"], 66, WHITE, INK, 1, 4)
    if mv > .05:          # bow wave
        for sd in (-1, 1):
            for k in range(4): a = ((t * 1.3 + k / 4) % 1); X = 540 + sd * (90 + 480 * a); Y = y + 130 + 90 * a; p.path(spline([(X - sd * 90, Y + 24), (X, Y - 54 * (1 - a) * mv), (X + sd * 80, Y + 24)], True), WHITE, mix(WA, INK, .4), 5, a=.9 * (1 - a) + .05)
        r = R(int(t * 14)); [p.ell(540 + r.uniform(-330, 330), y + 110 - r.random() * 110, r.uniform(4, 13), None, WHITE, None, a=.85) for _ in range(26)]
    for k in range(9): X = (k * 167 + (t * 60 * (1 + 3 * mv)) * (1 if k % 2 else -1)) % 1240 - 80; p.curve([(X - 60, 1480 + 46 * (k % 5)), (X, 1470 + 46 * (k % 5)), (X + 60, 1480 + 46 * (k % 5))], None, WHITE, 6, .5)
    dx = -70 * mv; K = ((130, "#"),)          # a duck that has to get out of the way
    with p.at(150 + dx * .55, 1610 + 8 * math.sin(t * 5), 1.2, rot=-16 * mv): p.path(spline([(-62, 0), (-80, -36), (-40, -24), (20, -28), (62, -8), (40, 26), (-40, 26)], True), (150, 110, 80), INK, 6); p.ell(48, -50, 27, 25, (40, 130, 90), INK, 6); p.path(spline([(70, -54), (104, -46), (72, -38)], True), (250, 180, 50), INK, 5); p.ell(54, -56, 6, None, WHITE, INK, 3)
    if g > .3: bafarada(p, 330, 1330, v.get("quac", "QUAK?!"), (215, 1540), ease_back(prog(g, .6, .2)), size=56)
    if v.get("peu") and g > .5: pill(p, 700, 1600, v["peu"], 60, WHITE, INK, ease_back(prog(g, .5, .25)), -2)

# ------------------------------------------------------------------ 7. locked out
@functools.lru_cache(2)
def _replà(k=0):
    """Landing of an old house: tiled dado, stucco, wooden stairs going up, chequered floor."""
    def d(p):
        w = (222, 206, 166); p.rr(0, 0, W, H, 0, grad(0, 1400, dark(w, .28), w), None); p.rr(0, 250, W, 274, 0, light(w, .4), dark(w, .4), 5); r = R(5)
        for j in range(6):
            for i in range(13): c = ((44, 110, 100), (36, 96, 90))[(i + j) % 2]; x, y = i * 92 - 30 + 46 * (j % 2), 1000 + 74 * j; p.rr(x, y, x + 89, y + 71, 5, mix(c, WHITE, .12 * r.random()), dark(c, .5), 3); p.line([(x + 12, y + 12), (x + 44, y + 12)], WHITE, 5, .3)
        p.rr(0, 966, W, 1004, 0, (150, 60, 56), INK, 6)
        p.path(poly([(0, 1424), (W, 1424), (W, H), (0, H)]), (206, 190, 164), INK, 8)
        for j in range(5):
            for i in range(-8, 9):
                y0, y1 = 1424 + 496 * (j / 5) ** 1.3, 1424 + 496 * ((j + 1) / 5) ** 1.3; f = lambda i_, y: 540 + i_ * 110 * (1 + .9 * (y - 1424) / 496)
                if (i + j) % 2: p.poly([(f(i, y0), y0), (f(i + 1, y0), y0), (f(i + 1, y1), y1), (f(i, y1), y1)], (84, 60, 74), None)
        for k in range(9): x, y = 800 + 40 * k, 1424 - 62 * k; p.rr(x, y - 62, W + 20, y, 0, mix((170, 104, 66), (110, 66, 50), k / 9), INK, 6); p.rr(x - 10, y - 72, W + 20, y - 58, 3, (206, 140, 90), INK, 5)
        p.curve([(800, 1230), (940, 1010), (1100, 760)], None, INK, 30); p.curve([(800, 1230), (940, 1010), (1100, 760)], None, (130, 74, 54), 19); [p.line([(810 + 46 * k, 1216 - 72 * k), (810 + 46 * k, 1370 - 70 * k)], INK, 11) for k in range(6)]; p.ell(800, 1230, 26, None, (206, 150, 70), INK, 7)
    return layer(W, H, d)
def _porta(p, x, w, y0, y1, ob, nom, c=(118, 66, 50), dins=(255, 222, 150)):
    """Old flat door: panels, letter slot, peephole, brass name plate. ob 0..1 = open (hinge on the left)."""
    p.rr(x - 26, y0 - 34, x + w + 26, y1, 6, (236, 226, 202), INK, 8); p.rr(x, y0, x + w, y1, 0, dins, INK, 7); q = w * (1 - .72 * ob); sk = 46 * ob
    f = lambda a, b: (x + q * a, y0 + (y1 - y0) * b + sk * a * (2 * b - 1)); p.path(poly([f(0, 0), f(1, 0), f(1, 1), f(0, 1)]), c, INK, 8)
    for a0, a1, b0, b1 in ((.12, .46, .07, .42), (.54, .88, .07, .42), (.12, .46, .58, .92), (.54, .88, .58, .92)): p.path(poly([f(a0, b0), f(a1, b0), f(a1, b1), f(a0, b1)]), light(c, .1), dark(c, .5), 6)
    p.path(poly([f(.32, .48), f(.68, .48), f(.68, .53), f(.32, .53)]), (214, 166, 80), INK, 5); p.ell(*f(.5, .22), 10, None, (214, 166, 80), INK, 5); p.ell(*f(.9, .51), 15, None, (214, 166, 80), INK, 5); ob < .3 and (p.rr(x + w * .3, y0 + (y1 - y0) * .29, x + w * .7, y0 + (y1 - y0) * .345, 4, (226, 186, 100), INK, 4), p.text(x + w / 2, y0 + (y1 - y0) * .319, nom, 27, INK, max_w=w * .36))
def clau(p, lt, dur, v, t, first):
    """Locked out: Bärli only wanted to take the rubbish down, in pyjamas and slippers; the door slams at `tanca`, the locksmith appears with his bill, and at `at` the neighbour opens with the spare key. preu: the locksmith's price (checked!) · ara: what the neighbour's key costs (€0) · diu · veina: cast name."""
    ta = v.get("tanca", dur * .18); at = v.get("at", dur * .68); g = lt - at; q0 = dict(amb=(255, 226, 190), ka=.10); ri = [((255, 236, 180), 8, -7, .7)]; sd = ((70, 40, 90), -9, 6, .28); p.image(_replà()); p.line([(470, 0), (470, 560)], INK, 6); p.path(spline([(410, 590), (430, 556), (470, 544), (510, 556), (530, 590)], True), (236, 226, 190), INK, 6); p.glow(470, 620, 520, (255, 226, 150), .5)
    ob = 1 - ease_out(prog(lt, ta - .12, .12)); sh = 9 * math.sin(lt * 80) * _bump(lt, ta, .4); p.c.save(); p.c.translate(sh, 0); _porta(p, 70, 270, 800, 1424, ob, "BÄRLI"); p.c.restore()
    if _bump(lt, ta, .5) > 0: pill(p, 330, 800, "RUMMS!", 92, (226, 52, 64), WHITE, ease_back(prog(lt, ta, .15)), -8)
    o2 = ease_back(prog(g, 0, .25)) if g > 0 else 0; vn = v.get("veina", "oma"); K = cast(vn)
    _porta(p, 520, 250, 830, 1424, .9 * o2, "SCHMIDT", (70, 110, 100), (255, 226, 140) if g > 0 else (60, 44, 60))
    lk = lt > ta + .45 and g < .75          # locksmith
    if lk or 0 < g < 1.4:
        u = ease_back(prog(lt, ta + .45, .35)); out = 700 * max(0, g - .35) ** 1.5; M = cast("boss"); xx = 880 + 420 * (1 - u) + out; fig(p, xx, 1570, 1.34, M, "walk" if g > .35 else dict(ST, lean=-4, head=4 * math.sin(t * 3), an=(40, 104), af=(-14, -30)), "side" if g > .35 else "q", t * 1.8 if g > .35 else t, q0["amb"], q0["ka"], ri, sd, flip=g <= .35, face=canvi(lt, at + .1, "grin", "disgust"))
        z = ease_back(prog(lt, v.get("preu_at", ta + .8), .25)); z > 0 and (pill(p, 760 + out, 740, v.get("preu", "€€€"), 118, (226, 52, 64), WHITE, z * (1 + .05 * math.sin(t * 9)), 5), pill(p, 760 + out, 846, v.get("peu", "SCHLÜSSELDIENST"), 40, WHITE, INK, z, 2))
    if g > 0:          # the neighbour with the key
        u = ease_out(prog(g, .05, .3)); s = 1.2; fig(p, 690, 1480, s, K, dict(ST, lean=6, head=6 * math.sin(t * 2), an=(50, 112), af=(-10, -16)), "q", t, q0["amb"], q0["ka"], ri, sd, flip=True, a=u, face="smug" if g < .9 else "laugh"); kx, ky = 560, 1180 + 8 * math.sin(t * 5)
        with p.at(kx, ky, ease_back(prog(g, .2, .25)) * 1.5, rot=14 * math.sin(t * 6)): p.glow(0, 0, 150, (255, 230, 120), .9); p.ell(0, -30, 23, None, None, INK, 19); p.ell(0, -30, 23, None, None, (240, 190, 70), 10); p.line([(0, -8), (0, 60)], INK, 19); p.line([(0, -8), (0, 60)], (240, 190, 70), 10); [p.line([(0, y), (20, y)], INK, 14) or p.line([(0, y), (18, y)], (240, 190, 70), 7) for y in (38, 56)]
        pill(p, 560, 790, v.get("ara", "€0"), 128, (44, 176, 100), WHITE, ease_back(prog(g, .35, .25)), -4)
    f_ = "sleepy" if lt < ta else "shock" if lt < ta + .5 else ("crying" if lt > (ta + at) / 2 + .2 else "speechless") if g < .1 else "aww"; j = 22 * abs(math.sin(t * 8)) * (g > .3); bear(p, 300, 1590 - j, 320, f_, None if g < .3 else (136, 44), (.8 if lt > ta + .5 else -.5, -.2), TALK[0], 0, v.get("roba", "pyjamas"), None, None, t, **q0, rims=ri, shade=sd)
    with p.at(120, 1620, 1.1, rot=3 * math.sin(t * 2)): p.path(spline([(-64, 0), (-76, -66), (-30, -116), (0, -122), (30, -116), (76, -66), (64, 0)], True), (70, 74, 96), INK, 7); p.path(spline([(-18, -118), (-26, -158), (0, -140), (26, -158), (18, -118)], True), (90, 96, 120), INK, 6); p.curve([(-40, -70), (-30, -30)], None, light((70, 74, 96), .4), 7); [p.ell(50 * math.sin(t * 5 + k * 2), -170 + 24 * math.cos(t * 6 + k * 3), 5, None, INK, None) for k in range(2)]

# ------------------------------------------------------------------ 8. the central station, cut open
def _tren(p, k, t):
    """Side of a train, nose at x = 0 (it runs to the left), rails at y = 0, 150 high: ice (white, red stripe) · re (red double-decker) · u5 (yellow) · sbahn (ochre and red)."""
    for x in range(150, 1500, 260): p.ell(x, -12, 17, None, (60, 58, 70), INK, 5)
    gl = (70, 84, 110)
    if k == "ice":
        D = spline([(0, -34), (40, -70), (150, -128), (270, -150), (600, -152), (1600, -152), (1600, -20), (600, -20), (30, -18)], True); p.path(D, (244, 242, 236), INK, 7)
        with inside(p, D): p.rr(0, -60, 1600, -44, 0, (226, 40, 50), None); p.rr(0, -34, 1600, 0, 0, (200, 200, 206), None)
        p.path(spline([(104, -98), (190, -132), (232, -134), (222, -98)], True), (30, 30, 42), INK, 4); p.rr(290, -126, 1600, -84, 8, (34, 36, 50), INK, 4); [p.rr(300 + 86 * i, -120, 372 + 86 * i, -90, 6, (255, 226, 150), None, a=.9) for i in range(15)]; p.ell(46, -52, 13, 8, (255, 250, 220), INK, 3.4)
    elif k == "re":
        D = soft([(6, -20), (0, -96), (34, -168), (1600, -168), (1600, -20)], 16); p.path(D, (214, 40, 46), INK, 7); p.rr(20, -152, 84, -100, 8, gl, INK, 4); p.rr(10, -44, 1600, -22, 0, (120, 120, 132), INK, 3)
        [p.rr(120 + 84 * i, y, 186 + 84 * i, y + 38, 7, (255, 226, 150), INK, 4) for i in range(17) for y in (-152, -96)]; p.rr(104, -108, 1600, -102, 0, WHITE, None)
    else:
        c = TY if k == "u5" else (222, 170, 70); D = soft([(4, -18), (0, -120), (22, -156), (1600, -156), (1600, -18)], 14); p.path(D, c, INK, 7); k == "sbahn" and p.rr(6, -62, 1600, -20, 0, (200, 34, 44), INK, 3); p.path(soft([(6, -132), (26, -146), (70, -146), (70, -52), (6, -52)], 9), (26, 26, 34), INK, 4); p.ell(22, -36, 9, 6, (255, 250, 220), INK, 3)
        for i in range(9): x = 110 + 170 * i; p.rr(x, -138, x + 62, -26, 6, (34, 36, 50), INK, 4); p.line([(x + 31, -136), (x + 31, -28)], c, 4); p.rr(x + 8, -126, x + 26, -72, 3, (255, 226, 150), None); p.rr(x + 36, -126, x + 54, -72, 3, (255, 226, 150), None); p.rr(x + 76, -130, x + 156, -76, 7, (255, 226, 150), INK, 4)
def hbf(p, lt, dur, v, t, first):
    """Berlin Hauptbahnhof cut open, three floors of trains: one price or answer per floor while Bärli runs down the escalators with his suitcase, and at `at` the last one lights up as the winner and he jumps on. vals: 3 [[train, label, price]] from the top (train: ice re u5 sbahn) · ats · guanya: index of the winner (default the last) · dia."""
    V = v.get("vals", [["ice", "ICE", "€€€"], ["re", "REGIO", "€€"], ["u5", "U5", "€"]])[:3]; at = v.get("at", dur * .74); A = v.get("ats") or [.3 + (at - .5) * k / 3 for k in range(3)]; day = float(v.get("dia", 1)); q0 = DAY if day > .5 else NIT; g = lt - at; wi = int(v.get("guanya", len(V) - 1)); Y = (1000, 1236, 1472)
    if day > .5: p.rr(0, 0, W, H, 0, grad(0, 1000, (104, 176, 232), (240, 236, 220)), None)
    else: sky(p, 0)
    kiez.tv_far(p, 150, 780, .5, day < .5); st = mix((90, 90, 130), (150, 166, 180), day); gl = mix((60, 66, 120), (190, 220, 232), day)
    for x0, x1 in ((96, 300), (780, 984)): p.rr(x0, 560, x1, 900, 4, gl, INK, 8); [p.line([(x0, y), (x1, y)], st, 5) for y in range(594, 900, 34)]; [p.line([(x, 560), (x, 900)], st, 5) for x in range(x0 + 34, x1, 34)]          # the two glass blocks
    ar = skia.Path(); ar.moveTo(-60, 1010); ar.cubicTo(60, 640, 1020, 640, 1140, 1010); ar.close(); p.path(ar, gl, INK, 10)
    with inside(p, ar): [p.line([(540 + 1000 * math.sin(a), 1010 - 300 * math.cos(a)), (540 + 100 * math.sin(a), 1010)], st, 6) for a in [(-1.4 + .2 * k) for k in range(15)]]; [p.curve([(-60 + 600 * (1 - z), 1010), (540, 1010 - 300 * z * 1.05), (1140 - 600 * (1 - z), 1010)], None, st, 7) for z in (.35, .6, .82)]; p.rr(0, 880, W, 1010, 0, (255, 236, 200), None, a=.35)
    p.image(kiez.voravia(0.0), 0, 1496); day > 0 and p.image(kiez.voravia(1.0), 0, 1496, a=day); p.rr(400, 708, 680, 776, 8, (24, 50, 120), INK, 7); p.text(540, 743, "BERLIN HBF", 44, WHITE, max_w=256)
    for k, y in enumerate(Y):          # floors
        if k: p.rr(-10, Y[k - 1] + 22, W + 10, y, 0, grad(Y[k - 1], y, mix((52, 46, 84), (214, 208, 204), .75 - .25 * k), mix((40, 36, 70), (236, 228, 216), .75 - .25 * k)), None); [p.rr(x - 17, Y[k - 1] + 22, x + 17, y, 0, (150, 150, 164), INK, 6) for x in (60, 1020)]; [p.rr(100 + 180 * i, Y[k - 1] + 36, 210 + 180 * i, Y[k - 1] + 48, 4, (255, 250, 220), None) for i in range(5)]
        u = ease_out(prog(lt, float(A[k]) - .25, .4)) if k < len(V) else 0; go = 900 * max(0, g - .35) ** 2 if k == wi else 0
        if u > 0:
            with p.at(150 + 1100 * (1 - u) - go, y - 4, 1.06): _tren(p, V[k][0], t)
        p.rr(-10, y, W + 10, y + 24, 0, (206, 198, 190), INK, 7); p.rr(-10, y + 4, W + 10, y + 11, 0, WHITE, None)
        on = g > 0 and k == wi; dim = g > 0 and k != wi; dim and p.rr(-10, (Y[k - 1] + 24) if k else 740, W + 10, y, 0, (20, 14, 50), None, a=.5 * min(1, g * 5)) if k else None
        if u > 0 and k < len(V): e = ease_back(prog(lt, float(A[k]), .24)); pill(p, 560, y - 190 + 16, V[k][1], 46, WHITE, INK, e, -2); pill(p, 800, y - 176 + 10, V[k][2], 84, (44, 176, 100) if on else (120, 110, 140) if dim else (226, 52, 64), WHITE, e * (1 + .12 * on * abs(math.sin(t * 7))), 3)
    c_ = max([k for k in range(len(V)) if lt >= float(A[k]) - .12] or [0]); u = smooth(prog(lt, float(A[c_]) - .12, .4)) if c_ else 1; y = Y[max(0, c_ - 1)] + (Y[c_] - Y[max(0, c_ - 1)]) * u; x = 200 + 60 * math.sin(math.pi * u) * (c_ > 0); fin = Y[wi]
    if g > 0: y = Y[c_] + (fin - Y[c_]) * smooth(prog(g, 0, .25))
    run = u < 1; hop = 70 * math.sin(math.pi * prog(g, .05, .35)) if g > 0 else 16 * abs(math.sin(t * 13)) * run; gx = 900 * max(0, g - .35) ** 2
    for k in (1, 2): [p.line([(84 + o, Y[k - 1] + 20), (300 + o, Y[k])], INK, 30) or p.line([(84 + o, Y[k - 1] + 20), (300 + o, Y[k])], (120, 124, 146), 20) for o in (0,)]; [p.line([(90 + 21.6 * i, Y[k - 1] + 30 + 21.4 * i), (104 + 21.6 * i, Y[k - 1] + 30 + 21.4 * i)], WHITE, 4, .7) for i in range(10)]          # escalators
    bear(p, x + (230 if g > .2 else 0) * smooth(prog(g, .05, .3)) - gx, y - hop - (20 if g > .3 else 0), 172, ("star" if g > 0 else "scared" if run else "confused"), (130, 50) if g > 0 or run else None, (.6, -.2), TALK[0], 0, v.get("roba", "tourist"), None, None, t, **q0, rims=[((255, 246, 214), 6, -5, .7)])
    if g <= .2: z = y - hop * .6; p.rr(x + 82, z - 96, x + 148, z - 10, 9, (250, 150, 60), INK, 6); p.line([(x + 98, z - 96), (x + 98, z - 140), (x + 132, z - 140), (x + 132, z - 96)], INK, 6)
    if g > .5: n = v.get("qui", "inspector"); K = cast(n); fig(p, 860, Y[wi] + 2, .5, K, dict(ST, an=(40, 150)), "q", t, q0["amb"], q0["ka"], flip=True, a=min(1, (g - .5) * 5), face="bored")

# ------------------------------------------------------------------ 9. the pigeons know everything
def _colom(p, x, y, s, t, k, parla, fl=0.0, cara="open"):
    """A proper Berlin pigeon, 200 px high at s = 1, facing right; parla 0..1 opens the beak."""
    c = ((134, 142, 170), (164, 140, 130), (112, 118, 150))[k % 3]; nod = 10 * math.sin(t * 7 + k) * (parla > 0) + 4 * math.sin(t * 2 + k)
    with p.at(x, y, abs(s), sx=-1 if s < 0 else 1):
        if fl < .1: [(p.line([(q, -30), (q, -4)], (226, 104, 90), 9), [p.line([(q, -4), (q + a, 2)], (226, 104, 90), 7) for a in (-14, 6, 18)]) for q in (-14, 20)]
        p.path(poly([(-80, -74), (-166, -50), (-158, -22), (-70, -34)]), dark(c, .35), INK, 7); D = spline([(-100, -66), (-60, -116), (10, -136), (62, -116), (74, -70), (40, -26), (-30, -20)], True); p.path(D, c, INK, 8)
        if fl > .1: w = math.sin(t * 34 + k) * fl; [p.path(spline([(-20 + d, -104), (-90 + d, -180 - 90 * w), (10 + d, -200 - 110 * w), (36 + d, -104)], True), q, INK, 7) for d, q in ((16, dark(c, .2)), (-8, light(c, .2)))]
        else: p.path(spline([(-78, -66), (-40, -104), (20, -92), (24, -58), (-30, -36)], True), light(c, .22), INK, 6); [p.line([(-60 + 16 * i, -50), (-28 + 16 * i, -84)], INK, 8) for i in (0, 2)]
        p.path(spline([(22, -120), (26, -172), (60, -190), (92, -170), (88, -108), (54, -92)], True), (90, 170, 140), None); p.path(spline([(26, -122), (26, -170), (60, -190), (92, -168), (88, -112)], False), None, INK, 7)
        with p.at(60, -196 + nod * .6, 1, rot=nod):
            p.ell(0, 0, 47, 45, dark(c, .1), INK, 8); p.path(poly([(40, -14), (84, -4 - 12 * parla), (40, 4)]), (250, 190, 70), INK, 6); parla > .1 and p.path(poly([(38, 4), (76, 10 + 16 * parla), (36, 14)]), (240, 160, 60), INK, 6); p.ell(42, -14, 10, 7, WHITE, INK, 4)
            bl = .1 if (t + k * .7) % 2.3 < .1 else 1; p.ell(12, -12, 17, 18 * bl, (255, 150, 60), INK, 5); p.ell(16, -11, 7, 8 * bl, INK, None)
            if k % 3 == 0: p.path(poly([(-44, -28), (-32, -62), (34, -62), (42, -28)]), (34, 34, 48), INK, 6); p.rr(-58, -34, 62, -22, 5, (34, 34, 48), INK, 5)          # the old one wears a cap
            elif k % 3 == 1: p.curve([(-10, -48), (2, -84), (20, -50)], None, (236, 70, 150), 15)          # a punk tuft
            else: p.ell(12, -12, 26, 27, None, INK, 7); p.line([(-14, -12), (-40, -18)], INK, 7)          # round glasses
def coloms(p, lt, dur, v, t, first):
    """Three pigeons on the U-Bahn sign gossip: each one says a line of the list (they see everything), a döner crumb lands, and at `at` Bärli pops up behind the sign with the last word and they fly off. linies: 3 short texts (\\n for two lines) · ats · final: what Bärli says · nom: station on the sign · nit."""
    L = v.get("linies", ["RENT IS UP.", "BEER IS UP.", "WE LIVE\nFOR FREE."])[:3]; n = len(L); at = v.get("at", dur * .78); A = v.get("ats") or [.2 + (at - .3) * k / n for k in range(n)]; day = 0.0 if v.get("nit") else 1.0; q0 = DAY if day else NIT; g = lt - at
    _fons(p, day, 1590, (), t, v.get("k", 0), 5); Y = 1140; sh = 8 * math.sin(lt * 70) * _bump(lt, at, .35)
    for x in (230, 850): p.line([(x, Y + 20), (x, H)], INK, 46); p.line([(x, Y + 20), (x, H)], (70, 74, 92), 32)
    if g > -.05: e = ease_back(prog(g, -.05, .28)); bear(p, 540, Y + 560 - 270 * e, 360, "scheming" if g < .7 else v.get("cara", "laugh"), (130, 50), (0, .1), max(TALK[0], .5 * abs(math.sin(t * 14)) * (.1 < g < .9)), 0, v.get("roba", "detective"), None, None, t, **q0, sh=0)
    p.rr(96, Y + sh, 984, Y + 296 + sh, 26, (18, 92, 176), INK, 13); p.rr(116, Y + 20 + sh, 964, Y + 276 + sh, 16, None, WHITE, 8); p.text(540, Y + 96 + sh, "U", 168, WHITE); p.text(540, Y + 218 + sh, v.get("nom", "KOTTBUSSER TOR"), 92, WHITE, max_w=800); not day and p.glow(540, Y + 160, 620, (70, 150, 255), .45)
    c = max([k for k in range(n) if lt >= float(A[k])] or [-1])
    for k, x in enumerate((190, 510, 900)[:n] if n == 3 else (320, 760)[:n]):
        fl = prog(g, .04 + .05 * k, .2) if g > 0 else 0; live = k == c and g <= 0; u = max(0, g - .05 * k); s = (1.02, 1.14, -1.04)[k]; lk = _bump(lt, float(A[k]), .3)
        _colom(p, x + (k - 1) * 420 * u * (g > 0), Y + 2 - 22 * lk - 1500 * u ** 1.5 * (g > 0), s * (1 + .05 * lk), t, k, (.5 + .5 * math.sin(t * 20)) if live and lt < float(A[k]) + 1.0 else (1 if g > 0 else 0), fl)
    if c >= 0 and g < 0: bafarada(p, (330, 540, 750)[c], 740, L[c], ((250, 580, 836)[c], 890), ease_back(prog(lt, float(A[c]), .2)), size=82)
    if g > 0: r = R(8); [p.path(spline([(x, y), (x + 15, y - 9), (x + 32, y), (x + 15, y + 7)], True), (190, 196, 214), INK, 4, a=max(0, 1 - g / 1.8)) for k in range(12) for x, y in ((r.uniform(120, 960) + 40 * math.sin(t * 3 + k), 900 + 150 * r.random() + 160 * g),)]; bafarada(p, 540, 760, v.get("final", "I HEARD THAT."), (540, 900), ease_back(prog(g, .15, .22)), size=78)

SETS = dict(tram=tram, vaga=vaga, funkturm=funkturm, cartell=cartell, canal=canal, vaixell=vaixell, clau=clau, hbf=hbf, coloms=coloms)
def _ev(n, k0, d):          # seconds of a list: same defaults as the drawing
    return [k0 + d * k / max(1, n) for k in range(n)]
EVENTS = dict(tram=lambda v, d, f: [(a, "pop") for a in (v.get("ats") or _ev(len(v.get("vals", [1] * 3)[:3]), .55, v.get("at", d * .72) - .9))] + [(v.get("at", d * .72) + .2, "whoosh")],
    vaga=lambda v, d, f: [(.35, "thud")] + [(a, "pop") for a in (v.get("ats") or _ev(len(v.get("files", [1] * 3)[:4]), .45, v.get("at", d * .72) - .7))] + [(v.get("at", d * .72) + .1, "whoosh")],
    funkturm=lambda v, d, f: [(v.get("at", d * .58), "thud"), (v.get("at", d * .58) + .15, "cash")],
    cartell=lambda v, d, f: [(a, "thud") for a in (v.get("ats") or _ev(len(v.get("vals", [1] * 3)[:3]), .3, v.get("at", d * .74) - .4))] + [(v.get("at", d * .74), "whoosh"), (v.get("at", d * .74) + .42, "pop")],
    canal=lambda v, d, f: [(v.get("preu_at", d * .25), "pop"), (v.get("at", d * .6), "thud")],
    vaixell=lambda v, d, f: [(v.get("at", d * .48), "thud"), (v.get("at", d * .48) + .35, "whoosh")],
    clau=lambda v, d, f: [(v.get("tanca", d * .18), "thud"), (v.get("at", d * .68) + .35, "cash")],
    hbf=lambda v, d, f: [(float(a) - .2, "whoosh") for a in (v.get("ats") or _ev(3, .3, v.get("at", d * .74) - .5))] + [(v.get("at", d * .74), "cash")],
    coloms=lambda v, d, f: [(a, "pop") for a in (v.get("ats") or _ev(len(v.get("linies", [1] * 3)[:3]), .2, v.get("at", d * .78) - .3))] + [(v.get("at", d * .78), "boing"), (v.get("at", d * .78) + .1, "whoosh")])
