"""Numbers told with Berlin itself (1 Jan 2027): torre = the TV tower is a thermometer, prices climb up its shaft · barres = the columns of the Brandenburg Gate are a bar chart and the quadriga lands on the winner · linia = steps, rules or hours as the stations of an U-Bahn line, the yellow train stops at each one.
Use them instead of plain bars / list templates. All numbers are facts: verify them."""
import functools, math, random
import skia
from .common import W, H, clamp, ease_out, ease_back, prog
from .toonkit import *
from .toonkit import WHITE, YEL, INK, dark, light, mix, ol, poly, soft, spline, inside, layer, grad
from .toonparts import sky, board, fireworks
from .caricatura import cast, piece
from . import kiez
from .storytoons import _bump, smooth, bear, fig, snow, TALK
from .carestoons import bafarada, alt
from .berlintoons import ubahn_front
R = random.Random
def _ats(v, d, n, a=.35, b=.9): return v.get("ats") or [a + (d - a - b) * k / max(1, n - 1) for k in range(n)]
def _nivells(V):
    """Height 0..1 of every value: the third entry of the row, or the number inside its text."""
    import re
    def num(s): m = re.search(r"\d[\d.,]*", s.replace(" ", "")); q = m.group(0) if m else "0"; q = q.replace(",", "") if re.search(r",\d{3}$", q) else q.replace(",", "."); q = q.replace(".", "") if re.search(r"\.\d{3}$", q) else q; return float(q.rstrip(".") or 0)
    L = [float(r[2]) if len(r) > 2 else num(r[1]) for r in V]; m = max(L) or 1; return [x / m for x in L]
# ------------------------------------------------------------------ 1. the thermometer
def torre(p, lt, dur, v, t, first):
    """The TV tower as a thermometer: the red climbs to the next price, its tag flaps out on the left; at the last one the ball glows and steams (calent=False: it stays cool). Bärli rides up on the window cleaner's platform. valors: [["2016", "€8.50"], ["2026", "€16"]] (2-4 rows, label + value, heights follow the numbers, or a third entry 0..1) · ats: seconds · nit."""
    V = v.get("valors", [["2015", "€6"], ["2020", "€9"], ["2026", "€14"]]); A = _ats(v, dur, len(V)); Lv = _nivells(V); nit = v.get("nit"); day = 0.0 if nit else 1.0; X, y0, y1 = 690, 1400, 830; fi = lt > A[-1] + .35 and v.get("calent", True)
    now = 0.0
    for a, l in zip(A, Lv): now += (l - now) * ease_back(prog(lt, a, .5)) if lt > a else 0
    Yl = lambda l: y0 - 40 - (y0 - 40 - y1) * l; ho = ease_out(prog(lt, A[-1] + .3, .5)) if fi else 0
    sky(p, day); ho and p.rr(0, 0, W, H, 0, (255, 70, 60), None, a=.16 * ho); [p.ell((150 + 380 * k + 12 * lt) % 1300 - 110, 470 + 120 * (k % 3), 150, 30, WHITE if day else (80, 62, 120), None, a=.6, blur=12) for k in range(5)]
    kiez.carrer(p, day, 1452, .36, 1); p.image(kiez.voravia(day), 0, 1446)
    c = mix((150, 146, 176), (214, 212, 212), day); S = poly([(X - 84, y0 + 60), (X - 40, y1 - 10), (X + 40, y1 - 10), (X + 84, y0 + 60)]); p.path(S, c, INK, 8)
    with inside(p, S): p.poly([(X + 30, y0 + 60), (X + 14, y1), (X + 60, y1), (X + 110, y0 + 60)], dark(c, .22), None, a=.8)
    wd = lambda y: 22 + 24 * (y - y1) / (y0 - y1); G = poly([(X - wd(y0), y0), (X - wd(y1), y1 + 6), (X + wd(y1), y1 + 6), (X + wd(y0), y0)]); p.path(G, mix((40, 34, 70), (250, 250, 252), day), INK, 6); yn = Yl(now)
    with inside(p, G):
        red = (232, 44, 60); p.rr(X - 90, yn, X + 90, y0 + 20, 0, grad(yn, y0, light(red, .12), dark(red, .2)), None); p.ell(X + 6 * math.sin(t * 5), yn, 60, 7, light(red, .35), None); [p.ell(X - 22 + 44 * R(k).random(), y0 - ((t * (70 + 30 * R(k).random()) + 90 * k) % max(20, y0 - yn)), 4 + 5 * R(k + 9).random(), None, WHITE, None, a=.55) for k in range(9)]; p.poly([(X - 30, y0), (X - 14, y1), (X - 6, y1), (X - 16, y0)], WHITE, None, a=.3)
    [p.line([(X - wd(y) - 4, y), (X - wd(y) - (30 if k % 2 == 0 else 18), y)], INK, 5) for k in range(0, 11) for y in [y0 - 40 - (y0 - 40 - y1) * k / 10]]
    # ball, shaft above, antenna
    by = y1 - 78; jig = 4 * math.sin(t * 46) * ho; bc = mix((180, 184, 206), (218, 222, 230), day); bc = mix(bc, (255, 90, 70), .85 * ho); p.rr(X - 26, by - 148, X + 26, by - 70, 4, c, INK, 6); [p.rr(X - 34, by - 140 + 24 * k, X + 34, by - 130 + 24 * k, 2, c, INK, 4) for k in range(3)]; [p.rr(X - 11, by - 148 - 46 * (k + 1), X + 11, by - 148 - 46 * k, 0, (226, 54, 60) if k % 2 else WHITE, INK, 4) for k in range(12)]
    ho and p.glow(X, by, 300, (255, 90, 60), .8 * ho); p.ell(X + jig, by, 112, None, bc, INK, 8)
    B = skia.Path(); B.addCircle(X + jig, by, 110)
    with inside(p, B):
        [p.line([(X - 120, by - 96 + 24 * k), (X + 120, by - 96 + 24 * k)], dark(bc, .2), 2.5, .6) for k in range(9)]; [p.line([(X + a, by - 110), (X + a * 1.5, by + 110)], dark(bc, .2), 2.5, .6) for a in range(-100, 101, 25)]; p.rr(X - 130, by + 6, X + 130, by + 42, 0, (255, 214, 120) if nit or ho else (88, 108, 138), INK, 5); [p.line([(X - 110 + 22 * k, by + 6), (X - 110 + 22 * k, by + 42)], INK, 3) for k in range(11)]; p.ell(X - 40, by - 50, 40, 26, WHITE, None, a=.55, blur=7)
    if ho: [(lambda u, sd, k: p.ell(X + sd * (100 + 150 * u), by - 30 - 90 * u, 16 + 40 * u, None, WHITE, None, a=.75 * (1 - u), blur=4))((t * 1.6 + k * .25) % 1, sd, k) for sd in (-1, 1) for k in range(4)]
    # tags
    for k, ((a, r, l)) in enumerate(zip(A, V, Lv)):
        e = ease_back(prog(lt, a + .25, .3)); y = Yl(l)
        if lt <= a + .25: continue
        last = k == len(V) - 1; p.line([(X - wd(y) - 30, y), (440, y)], INK, 6); big = last or (k == max([i for i, q in enumerate(A) if lt > q]))
        with p.at(440, y, e * (1.0 if big else .84)):
            p.poly([(6, 0), (-36, -62), (-392, -62), (-392, 62), (-36, 62)], (214, 40, 56) if last else (250, 246, 234), INK, 8); q = WHITE if last else INK; p.text(-214, -30, r[0], 42, q, "mont", max_w=300); p.text(-214, 20, r[1], 72, q, max_w=320)
    # the cleaner's platform
    py = min(Yl(now) + 130, 1428); bx = 912; [p.line([(bx + a, py - 210), (X + 60 + a * .25, by + 60)], (70, 62, 90), 4) for a in (-92, 92)]
    bear(p, bx, py, 160, v.get("cara", "shock" if fi else ("yay" if day else "party")), None, (-.7, -.2), TALK[0], 0, v.get("roba", "handyman"), None, None, t, rot=3 * math.sin(t * 2.4), amb=mix((96, 82, 150), (255, 244, 224), day), ka=.12 - .1 * day, rims=[((255, 246, 224), 7, -6, .6)], sh=0)
    p.rr(bx - 104, py - 10, bx + 104, py + 18, 5, (240, 180, 50), INK, 7); [p.rr(bx + a - 5, py - 96, bx + a + 5, py - 4, 2, (240, 180, 50), INK, 4) for a in (-98, 98)]; p.rr(bx - 100, py - 72, bx + 100, py - 58, 4, (240, 180, 50), INK, 5); p.rr(bx + 64, py - 4, bx + 88, py + 40, 4, (90, 150, 210), INK, 4)

# ------------------------------------------------------------------ 2. the gate as a bar chart
def _quadriga(p, x, y, s, qui=None):
    """Four horses side by side in green copper, seen from the front, and the chariot behind them; qui() draws who drives (feet at 0, -62)."""
    g = (92, 164, 140); d = dark(g, .30); hi = light(g, .22)
    with p.at(x, y, s):
        p.rr(-136, -16, 136, 0, 2, d, INK, 5); p.line([(64, -70), (64, -318)], INK, 12); p.line([(64, -70), (64, -318)], d, 6); p.ell(64, -336, 21, None, None, INK, 13); p.ell(64, -336, 21, None, None, g, 7); p.path(spline([(64, -378), (34, -366), (54, -358), (64, -346), (74, -358), (94, -366)], True), g, INK, 3.6)
        qui and qui(); piece(p, soft([(-58, -112), (58, -112), (48, -14), (-48, -14)], 12), d, 5); p.curve([(-46, -96), (0, -84), (46, -96)], None, hi, 5)
        for a in (-98, 98, -36, 36):
            sd = -1 if a < 0 else 1; h = 0 if abs(a) > 50 else -6
            with p.at(a, h, rot=5 * sd):
                [piece(p, soft([(q - 7, -62), (q + 7, -62), (q + 6, -2), (q - 6, -2)], 3), d, 3.6) for q in (-13, 13)]; piece(p, spline([(-25, -56), (-22, -96), (0, -110), (22, -96), (25, -56), (0, -44)], True), g, 4.4)
                piece(p, spline([(-13, -88), (-15, -140), (0, -154), (15, -140), (13, -88)], True), g, 4); [p.poly([(q * 13, -146), (q * 15, -172), (q * 3, -152)], g, INK, 3.4) for q in (-1, 1)]
                piece(p, spline([(-12, -144), (12, -144), (10, -112), (13, -96), (0, -88), (-13, -96), (-10, -112)], True), hi, 3.8); [p.ell(q * 8, -130, 3, 4, INK, None) for q in (-1, 1)]; [p.ell(q * 5, -98, 2.2, None, INK, None) for q in (-1, 1)]; p.path(spline([(-7, -156), (0, -166), (7, -156), (4, -138), (-4, -138)], True), d, INK, 3); p.curve([(-20, -78), (0, -70), (20, -78)], None, hi, 4)
def barres(p, lt, dur, v, t, first):
    """The Brandenburg Gate as a bar chart: one fluted column per value grows out of the ground, at the end the quadriga drops onto the winner (and the column cracks a little). valors: [["Mitte", "€21"], ...] 2-5 rows (heights follow the numbers, or a third entry 0..1) · guanya: index (default: the highest) · ats: seconds · at: when the quadriga lands · nit=False: daylight."""
    V = v.get("valors", [["SPÄTI", "€1.80"], ["KNEIPE", "€4"], ["CLUB", "€6"]]); n = len(V); A = _ats(v, dur, n, .4, 1.6); Lv = _nivells(V); g = v.get("guanya", max(range(n), key=lambda i: Lv[i])); at = v.get("at", A[-1] + .8); day = 1.0 if v.get("nit") is False else 0.0
    sky(p, day); [p.rr(x, 960, x + 190, 1290, 0, mix((62, 52, 96), (222, 212, 196), day), INK, 5) for x in (-60, 950)]; [p.rr(x + 20 + 44 * i, 990 + 62 * j, x + 46 + 44 * i, 1030 + 62 * j, 1, (255, 214, 130) if not day and (i + j) % 2 else mix((40, 36, 74), (110, 130, 150), day), INK, 3) for x in (-60, 950) for i in range(4) for j in range(4)]; kiez.tv_far(p, 150, 960, .5, not day)
    p.rr(-20, 1276, W + 20, H, 0, grad(1276, H, mix((84, 72, 104), (200, 190, 176), day), mix((34, 28, 58), (140, 132, 126), day)), INK, 5); [p.curve([(-40, 1400 + 60 * k), (540, 1376 + 64 * k), (W + 40, 1380 + 60 * k)], None, INK, 3, .22) for k in range(9)]; [p.line([(540 + 90 * k, 1350), (540 + 210 * k, H)], INK, 3, .16) for k in range(-9, 10)]
    sa = mix((226, 186, 120), (226, 208, 172), day); b = 1296; hmax = 350; cw = min(150, 760 / n); gap = (W - 130) / n; land = clamp((lt - at) / .22); hit = lt > at + .22
    day or p.glow(540, 1330, 640, (255, 200, 110), .5)
    p.rr(44, b, W - 44, b + 22, 3, light(sa, .15), INK, 6); p.rr(20, b + 22, W - 20, b + 46, 3, sa, INK, 6)
    if lt < .55:          # it starts as the real gate: the top flies off, the six columns sink, then the chart grows
        from .citytoons import gate
        u = prog(lt, .12, .4); im = gate(day); p.c.save(); p.c.clipRect(skia.Rect.MakeLTRB(0, -2000, W, b + 2)); p.c.save(); p.c.clipRect(skia.Rect.MakeLTRB(0, b - 358 + 420 * u * u, W, b + 2)); p.image(im, 40, b - 640 + 420 * u * u); p.c.restore(); p.c.save(); p.c.clipRect(skia.Rect.MakeLTRB(200, -2000, 872, b - 352 - 1300 * u * u)); p.image(im, 40, b - 640 - 1300 * u * u); p.c.restore(); p.c.restore()
    for k, r in enumerate(V):
        x = 65 + gap * (k + .5); e = ease_back(prog(lt, A[k], .55)); h = max(0, (70 + (hmax - 70) * Lv[k]) * e); sq = 10 * _bump(lt, at + .2, .35) if k == g else 0; y = b - h + sq
        if h < 8: continue
        C = poly([(x - cw * .44, b), (x - cw * .40, y), (x + cw * .40, y), (x + cw * .44, b)]); p.path(C, sa, INK, 7)
        with inside(p, C): [(p.rr(x - cw * .44 + cw * .147 * i, y, x - cw * .44 + cw * .147 * i + cw * .05, b, 0, dark(sa, .26), None), p.rr(x - cw * .44 + cw * .147 * i + cw * .055, y, x - cw * .44 + cw * .147 * i + cw * .085, b, 0, light(sa, .3), None, a=.7)) for i in range(7)]; p.rr(x + cw * .2, y, x + cw * .5, b, 0, dark(sa, .4), None, a=.35); [p.line([(x - cw, b - 96 * j), (x + cw, b - 96 * j)], dark(sa, .35), 3, .6) for j in range(1, 6)]
        p.rr(x - cw * .5, b - 16, x + cw * .5, b, 4, light(sa, .2), INK, 5); p.rr(x - cw * .46, y - 12, x + cw * .46, y + 4, 4, light(sa, .2), INK, 5); p.rr(x - cw * .56, y - 32, x + cw * .56, y - 12, 2, light(sa, .28), INK, 6)
        if k == g and hit: p.line([(x - 10, y + 4), (x + 8, y + 50), (x - 12, y + 88), (x + 4, y + 130)], INK, 5); [p.ell(x + q * (40 + 200 * (lt - at - .22)), y - 10 - 60 * (lt - at - .22) + 300 * (lt - at - .22) ** 2, 9, None, sa, INK, 3) for q in (-1.5, -1, 1, 1.5) if lt < at + 1.1]
        z = ease_back(prog(lt, A[k] + .35, .3)); up = (176 if k == g else 0) * smooth(prog(lt, at - .25, .25)); w_ = k == g and hit
        if z > 0:
            with p.at(x, y - 82, z): (p.text(0, 0, r[1], min(92, gap * .46), (255, 226, 120) if w_ else WHITE, out=INK, ow=12, max_w=gap * .98) if not (k == g and lt > at - .25) else None)
            p.text(x, b + 84, r[0], min(50, gap * .25), WHITE if not day else INK, "mont", out=INK if not day else None, ow=8, max_w=gap * .94)
        if k == g and lt > at - .25: p.text(x, min(y + 250, b - 46), r[1], min(104, gap * .5), (255, 226, 120), out=INK, ow=14, max_w=gap * 1.05)
        if k == g and lt > at - .05: qy = y - 32 - 900 * (1 - land) ** 1.5; _quadriga(p, x, qy, min(.86, gap / 265) * (1 + .1 * _bump(lt, at + .22, .3)), lambda: bear(p, 0, -62, 118, v.get("cara", "yay" if hit else "scared"), None if hit else (215, 215), (0, .2), TALK[0], 0, v.get("roba", "king"), None, None, t, sq=-.7 * _bump(lt, at + .22, .4), amb=mix((150, 120, 150), (255, 246, 230), day), ka=.05, rims=[((255, 226, 150), 7, -6, .6)], sh=0))
    hit and p.glow(65 + gap * (g + .5), b - hmax * Lv[g] - 120, 320, (255, 226, 140), .45)
    if hit and not day and v.get("focs", True): fireworks(p, lt - at, 3, 300, 560, 130)

# ------------------------------------------------------------------ 3. the line
def linia(p, lt, dur, v, t, first):
    """An U-Bahn line hangs on a tiled wall from top to bottom: every station is a step, a rule or an hour; the yellow train rides down and the station where it stops lights up. parades: [["22:00", "Doors open"], ...] 2-5 rows (left sign, name of the station) · num: number of the line ("U8") · color: its colour · ats: seconds the train arrives · mal: index of a station crossed out in red · rajola: colour of the tiles."""
    V = v.get("parades", [["1", "REGISTER"], ["2", "GET TAX ID"], ["3", "OPEN BANK"], ["4", "FIND FLAT"]]); n = len(V); A = _ats(v, dur, n, .45, .7); c = tuple(v.get("color", (30, 92, 168))); tl = tuple(v.get("rajola", (70, 150, 136))); y0, y1 = 790, 1370; X = 300; Y = [y0 + (y1 - y0) * k / (n - 1) for k in range(n)]; mal = v.get("mal")
    p.rr(0, 0, W, H, 0, dark(tl, .1), None); r = R(4)
    for j in range(34):
        for i in range(-1, 10): x, y = 124 * i + 62 * (j % 2), 58 * j; q = .05 * r.random(); p.rr(x + 2, y + 2, x + 122, y + 56, 4, dark(tl, q) if r.random() > .3 else light(tl, q), None); p.line([(x + 8, y + 7), (x + 112, y + 7)], WHITE, 3, .22)
    p.glow(540, 300, 900, (255, 250, 220), .30); p.rr(0, 1500, W, H, 0, grad(1500, H, (150, 142, 138), (70, 64, 76)), INK, 7); p.rr(0, 1500, W, 1530, 0, (240, 236, 224), INK, 5); [p.ell(r.random() * W, 1540 + 380 * r.random(), 3, None, (60, 54, 60), None, a=.5) for _ in range(90)]
    p.rr(120, 706, 996, 1456, 20, (20, 14, 40), None, a=.3, blur=14); p.rr(104, 694, 984, 1446, 20, (250, 249, 242), INK, 9); p.rr(120, 710, 968, 1430, 12, None, c, 6); [p.ell(a, b, 7, None, (190, 188, 184), INK, 3) for a in (132, 956) for b in (722, 1418)]
    p.line([(X, y0), (X, y1)], INK, 40); p.line([(X, y0 - 2), (X, y1 + 2)], c, 28); k = max([i for i, a in enumerate(A) if lt >= a] or [0]); ty = Y[0] - 130 * (1 - ease_out(prog(lt, 0, A[0])))
    for i in range(1, n): ty += (Y[i] - Y[i - 1]) * smooth(prog(lt, A[i] - min(.6, .7 * (A[i] - A[i - 1])), min(.6, .7 * (A[i] - A[i - 1]))))
    for i, (a, s) in enumerate(V):
        on = lt >= A[i]; e = 1 + .22 * _bump(lt, A[i], .35); bad = mal == i and on; y = Y[i]; sz = min(74, 400 / n)
        if i == k and on: p.rr(X + 66, y - min(62, 250 / n), 962, y + min(62, 250 / n), 12, (255, 226, 110) if not bad else (255, 190, 184), None, a=.95)
        p.ell(X, y, 31 * e, None, WHITE, INK, 9); p.ell(X, y, 15, None, (224, 50, 60) if bad else c if on else (200, 198, 196), None)
        with p.at(X - 42, y, e): w_ = min(118, 34 + 24 * len(a)); p.rr(-w_, -30, 0, 30, 8, c, INK, 5); p.text(-w_ / 2, 2, a, 42, WHITE, "mont", max_w=w_ - 16)
        L = s.split("\n"); [p.text(604, y + (q - (len(L) - 1) / 2) * sz * .9, l, sz * (1 if len(L) == 1 else .78), (INK if on else (170, 166, 172)) if not bad else (190, 30, 44), max_w=430) for q, l in enumerate(L)]
        if bad: u = ease_out(prog(lt, A[i] + .15, .2)); p.line([(X + 96, y + 8), (X + 96 + 420 * u, y - 10)], (214, 30, 46), 13)
    go = any(a - .6 < lt < a for a in A); ubahn_front(p, X + 3 * math.sin(t * 40) * go, ty + 58, .36, v.get("num", "U8"), "BERLIN", t); p.glow(X, ty + 70, 130, (255, 250, 210), .5)
    with p.at(880, 740, 1.0, rot=4): p.rr(-62, -40, 62, 40, 8, c, INK, 7); p.text(0, 3, v.get("num", "U8"), 62, WHITE, max_w=104)
    bad = mal is not None and k == mal and lt >= A[mal]; fi = k == n - 1 and lt >= A[-1]
    bear(p, 930, 1506, 156, v.get("cara", "shock" if bad else "yay" if fi else "whistle"), None, (-.7, -.5), TALK[0], 0, v.get("roba", "conductor"), None, None, t, sq=-.6 * _bump(lt, A[k], .35), amb=(255, 250, 230), ka=.03, rims=[((255, 250, 226), 6, -6, .6)], sh=.5)
SETS = dict(torre=torre, barres=barres, linia=linia)
EVENTS = dict(torre=lambda v, d, f: [(a + .25, "pop") for a in _ats(v, d, len(v.get("valors", [1] * 3)))], barres=lambda v, d, f: [(a, "pop") for a in _ats(v, d, len(v.get("valors", [1] * 3)), .4, 1.6)] + [(v.get("at", _ats(v, d, len(v.get("valors", [1] * 3)), .4, 1.6)[-1] + .8) + .2, "thud")], linia=lambda v, d, f: [(a, "ding") for a in _ats(v, d, len(v.get("parades", [1] * 4)), .45, .7)])
