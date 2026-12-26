"""Small shared parts for the drawn Berlin scenes: skies, fireworks, clocks, signs, streets, things people hold. All pure drawing, no story facts."""
import functools, math
from .common import W, H, clamp, ease_out, ease_back, prog
from .toonkit import *
from .cartoon import _seed, _cloud

NEON = [(255, 70, 160), (70, 200, 255), (160, 100, 255), (90, 255, 170), (255, 190, 60)]
def shadow(p, x, y, rx, ry=16, a=.45): p.ell(x, y, rx, ry, (10, 6, 24), None, a=a, blur=ry * .7)
def sky(p, day=0.0, stars=True):
    """day 0 = night, 1 = daylight."""
    p.rr(0, 0, W, H, 0, grad(0, 1200, mix((12, 12, 42), (104, 174, 228), day), mix((66, 44, 104), (240, 236, 222), day)), None)
    if stars and day < .9:
        r = _seed(5); [p.ell(r.random() * W, r.random() * 760, 1.5 + 2.5 * r.random(), None, WHITE, None, a=.8 * (1 - day)) for _ in range(60)]
def moon(p, x=870, y=320, a=1.0): p.ell(x, y, 58, None, (255, 244, 206), None, a=a); p.ell(x + 24, y - 14, 50, None, (24, 20, 58), None, a=a); p.glow(x, y, 210, (255, 240, 190), .35 * a)
def sun(p, x=870, y=320, s=1.0, t=0.0):
    p.glow(x, y, 340 * s, (255, 236, 150), .8); [p.line([(x + 84 * s * math.cos(k * .785 + t * .4), y + 84 * s * math.sin(k * .785 + t * .4)), (x + 112 * s * math.cos(k * .785 + t * .4), y + 112 * s * math.sin(k * .785 + t * .4))], (255, 206, 60), 12 * s) for k in range(8)]
    p.ell(x, y, 66 * s, None, (255, 218, 80), ol((240, 160, 30)), 5 * s)
def firework(p, x, y, lt, r=190, seed=0, period=1.5):
    """One rocket burst that repeats every `period` s."""
    u = (lt / period + seed * .37) % 1; c = NEON[int(seed + lt // period) % 5]
    if u < .22: v = u / .22; p.line([(x, y + 420 * (1 - v)), (x, y + 420 * (1 - v) + 60)], (255, 230, 170), 7, .9); return
    v = (u - .22) / .78; q = ease_out(v); a = (1 - v) ** .7; p.glow(x, y, r * 1.5, c, .5 * a)
    for k in range(18):
        an = k * math.tau / 18 + seed; R = r * q * (1 if k % 2 else .68); x1, y1 = x + R * math.cos(an), y + R * math.sin(an) + 60 * v * v; x0, y0 = x + R * .62 * math.cos(an), y + R * .62 * math.sin(an) + 40 * v * v
        p.line([(x0, y0), (x1, y1)], light(c, .35), 6, a); p.ell(x1, y1, 7, None, WHITE, None, a=a)
def fireworks(p, lt, n=4, y0=180, y1=520, r=190):
    s = _seed(77); [firework(p, 120 + 840 * ((k * .618) % 1), y0 + (y1 - y0) * s.random(), lt, r * (.7 + .5 * s.random()), k) for k in range(n)]
def ground(p, y=1236, day=0.0, warm=False):
    c = mix((60, 52, 86), (172, 166, 168), day); p.rr(-20, y, W + 20, H, 0, grad(y, H, c, dark(c, .45)), dark(c, .5), 5); r = _seed(3)
    for j in range(10):
        for i in range(-1, 12): x, yy = i * 104 + (j % 2) * 52, y + 34 + j * 64; q = mix(dark(c, .12), light(c, .06), r.random()); p.rr(x, yy, x + 98, yy + 57, 12, q, dark(q, .3), 3)
def clock(p, x, y, r, hours, digital=False):
    with p.at(x, y, r / 100):
        p.ell(0, 0, 100, None, (250, 248, 240), INK, 12); [p.line([(76 * math.sin(k * math.pi / 6), -76 * math.cos(k * math.pi / 6)), (87 * math.sin(k * math.pi / 6), -87 * math.cos(k * math.pi / 6))], INK, 8 if k % 3 == 0 else 4) for k in range(12)]
        a, b = hours * math.pi / 6, hours * math.tau; p.line([(0, 0), (46 * math.sin(a), -46 * math.cos(a))], INK, 12); p.line([(0, 0), (70 * math.sin(b), -70 * math.cos(b))], (214, 44, 50), 7); p.ell(0, 0, 10, None, INK, None)
def digits(p, x, y, txt, s=1.0, col=(255, 80, 60)):
    with p.at(x, y, s): w = 34 * len(txt); p.rr(-w - 6, -56, w + 6, 56, 14, (22, 20, 30), (70, 66, 86), 6); p.text(0, 2, txt, 84, col, max_w=w * 1.8); p.glow(0, 0, 150, col, .35)
def board(p, x, y, txt, s=1.0, col=(255, 252, 240), ink=INK, k=1.0, rot=0.0, w=None):
    """A sign; k = pop-in 0..1."""
    if k <= 0: return
    w = w or max(120, 30 * len(txt))
    with p.at(x, y, s * k, rot=rot): p.rr(-w, -50, w, 54, 14, (0, 0, 0), None, a=.3, blur=8); p.rr(-w, -54, w, 50, 14, col, ol(col), 6); p.text(0, -2, txt, 72, ink, max_w=2 * w - 30)
def neon(p, x, y, txt, col, size=90, t=0.0, max_w=520):
    f = .75 + .25 * (math.sin(t * 9) > -.9); p.glow(x, y, size * 3.2, col, .5 * f); p.text(x, y, txt, size, WHITE, out=col, ow=size * .13, max_w=max_w)
def cross(p, x, y, r, k=1.0):
    if k > 0:
        for c, w in ((WHITE, 34), ((228, 34, 44), 20)): [p.line([(x - r * k, y - sd * r * k), (x + r * k, y + sd * r * k)], c, w) for sd in (-1, 1)]
def tick(p, x, y, r, k=1.0):
    if k > 0:
        for c, w in ((WHITE, 34), ((40, 176, 96), 20)): p.line([(x - r * k, y), (x - r * .25 * k, y + r * .7 * k), (x + r * k, y - r * .75 * k)], c, w)
def tree(p, x, y, s=1.0, c=(70, 120, 72)):
    with p.at(x, y, s): p.limb([(0, 0), (4, -120), (-6, -200)], (96, 70, 60), 26, ol((96, 70, 60)), 5); [p.ell(a, b, r, None, mix(c, light(c, .2), k / 5), ol(c) if k < 1 else None, 5) for k, (a, b, r) in enumerate(((0, -270, 130), (-70, -240, 74), (70, -230, 78), (-20, -330, 80), (40, -310, 60)))]
def tv_tower(p, x, y, s=1.0, ni=True):
    """Fernsehturm: tapering concrete shaft, steel ball with a band of windows, red-white antenna. (x, y) = foot; about 760 px tall."""
    c = (150, 146, 170) if ni else (206, 204, 206); o = ol(c)
    with p.at(x, y, s):
        p.poly([(-26, 0), (-11, -500), (11, -500), (26, 0)], grad(0, 1, c, c) if False else c, o, 4); p.poly([(4, 0), (3, -500), (11, -500), (26, 0)], dark(c, .3), None, a=.6)
        for k in range(8): p.rr(-5, -600 - 22 * (k + 1), 5, -600 - 22 * k, 0, (220, 60, 60) if k % 2 else WHITE, None)
        p.line([(0, -776), (0, -800)], o, 4); p.ell(0, -540, 58, None, (176, 180, 200) if ni else (206, 210, 220), o, 5); p.ell(-18, -560, 22, 16, WHITE, None, a=.6, blur=6); p.rr(-56, -540, 56, -524, 4, (255, 214, 120) if ni else (90, 110, 140), None); p.rr(-12, -606, 12, -590, 3, c, o, 4)
        if ni: p.ell(0, -802, 6, None, (255, 70, 70), None); p.glow(0, -802, 50, (255, 70, 70), .8)
@functools.lru_cache(4)
def skyline(ni=True, tower=True):
    """Low line of Berlin roofs with the TV tower, 1080 x 520."""
    c = (44, 36, 78) if ni else (150, 160, 186)
    def d(p):
        r = _seed(21); x = -10
        while x < W + 20:
            w, h = 60 + 90 * r.random(), 90 + 150 * r.random(); q = mix(c, light(c, .14), r.random()); p.rr(x, 520 - h, x + w, 530, 2, q, None)
            for a in range(int(x + 12), int(x + w - 16), 24):
                for b in range(int(520 - h + 14), 510, 30):
                    if r.random() < .5: p.rr(a, b, a + 11, b + 15, 1, (255, 214, 120) if ni else (210, 224, 236), None, a=.85)
            x += w
        if tower: tv_tower(p, 760, 520, .62, ni)
    return layer(W, 530, d)
def phone(q, x, y, col=(150, 226, 255), s=1.0): q.rr(x - 22 * s, y - 58 * s, x + 24 * s, y + 26 * s, 9, (30, 28, 44), (12, 10, 24), 4); q.rr(x - 16 * s, y - 50 * s, x + 18 * s, y + 17 * s, 5, col, None)
def glass(q, x, y, c=(255, 226, 130)): q.line([(x, y), (x, y - 30)], (220, 230, 245), 5); q.poly([(x - 13, y - 84), (x + 13, y - 84), (x + 8, y - 30), (x - 8, y - 30)], c, (210, 220, 240), 4)
def wallet(q, x, y): q.rr(x - 38, y - 40, x + 38, y + 14, 8, (130, 80, 54), ol((130, 80, 54)), 4); q.rr(x - 26, y - 62, x + 22, y - 32, 3, (150, 200, 150), (60, 110, 70), 3); q.rr(x + 14, y - 22, x + 38, y - 4, 5, (170, 112, 80), None)
def paper(q, x, y, c=(255, 252, 240)): q.rr(x - 26, y - 62, x + 26, y + 6, 4, c, (120, 110, 120), 4); [q.line([(x - 16, y - 48 + 12 * k), (x + 14, y - 48 + 12 * k)], (150, 150, 170), 3) for k in range(4)]
def note(p, x, y, s, c, a=1.0):
    with p.at(x, y, s, rot=-8): p.ell(-14, 0, 15, 11, c, None, a=a); p.line([(-2, -2), (-2, -58), (26, -64), (26, -10)], c, 7, a); p.ell(14, -8, 15, 11, c, None, a=a)
def notes(p, t, x, y, n=4, spread=200):
    for k in range(n): z = (t * .45 + k / n) % 1; note(p, x + spread * (k / max(1, n - 1) - .5) * 2 + 20 * math.sin(t * 3 + k), y - 230 * z, .9, NEON[k % 5], 1 - z)
def coin(p, x, y, r, txt="€", c=(240, 196, 70), sq=1.0):
    with p.at(x, y, sx=max(.08, abs(sq))): p.ell(0, 0, r, None, c, ol(c), r * .1); p.ell(0, 0, r * .78, None, light(c, .25), dark(c, .25), r * .05); p.text(0, 0, txt, r * .95, dark(c, .55), max_w=r * 1.3)
def bill(p, x, y, s=1.0, rot=0.0, txt="100", c=(150, 196, 150)):
    with p.at(x, y, s, rot=rot): p.rr(-62, -32, 62, 32, 5, c, ol(c), 4); p.ell(0, 0, 21, None, light(c, .5), dark(c, .3), 3); p.text(0, 0, txt, 26, dark(c, .6), max_w=38); [p.rr(a, b, a + 16, b + 10, 2, light(c, .4), None) for a, b in ((-54, -24), (38, 14))]
def ticket(p, x, y, s=1.0, rot=0.0, c=(255, 206, 60), txt="TICKET", k=1.0):
    if k <= 0: return
    with p.at(x, y, s * k, rot=rot):
        d = soft([(-92, -44), (92, -44), (92, 44), (-92, 44)], 10); p.path(d, c, ol(c), 5); [p.ell(sd * 92, 0, 13, None, (30, 24, 50), ol(c), 4) for sd in (-1, 1)]; p.line([(48, -34), (48, 34)], dark(c, .35), 4, .7); p.text(-22, 0, txt, 40, INK, max_w=118)
def zzz(p, x, y, t):
    for k in range(3): z = (t * .5 + k / 3) % 1; p.text(x + 50 * z + 8 * math.sin(t * 2 + k), y - 130 * z, "Z", 40 + 34 * z, WHITE, a=1 - z, out=(60, 60, 110), ow=8)
def sweat(p, x, y, t, n=2): [p.ell(x + (k * 2 - 1) * 58, y + (t * 120 + 40 * k) % 70, 7, 11, (150, 214, 250), ol((110, 180, 230)), 3) for k in range(n)]
def bubble(p, x, y, txt, k=1.0, s=1.0, tail=-1, col=WHITE):
    if k <= 0: return
    w = 22 + 19 * len(txt)
    with p.at(x, y, s * k): p.poly([(tail * 20, 40), (tail * 50, 92), (tail * 58, 30)], col, INK, 6); p.rr(-w, -52, w, 50, 34, col, INK, 6); p.poly([(tail * 22, 34), (tail * 48, 80), (tail * 54, 30)], col, None); p.text(0, 0, txt, 58, INK, max_w=2 * w - 36)
def pop(lt, at, d=.35): return ease_back(prog(lt, at, d)) if at is not None else 0
