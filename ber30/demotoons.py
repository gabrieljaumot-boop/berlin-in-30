"""Drawn march scenes (NYE demos, 29 Dec 2026). Neutral on purpose: calm people from every corner, blank placards, no slogans, no symbols, no party colours."""
import functools, math
from .common import W, H, clamp, ease_out, ease_back, prog
from .toonkit import *
from .toonparts import *
from . import decor, kiez

def placard(c, w=62):
    """Blank cardboard sign on a stick, held in the hand."""
    def d(q, x, y): q.line([(x, y + 26), (x, y - 150)], (150, 108, 76), 9); q.rr(x - w, y - 246, x + w, y - 146, 5, c, ol(c), 5); [q.line([(x - w + 18, y - 222 + 24 * k), (x + w - (18 if k < 2 else 50), y - 222 + 24 * k)], dark(c, .22), 7, .55) for k in range(3)]
    return d
def lantern(q, x, y): q.line([(x, y), (x, y - 40)], (90, 80, 90), 5); q.rr(x - 18, y - 92, x + 18, y - 40, 8, (255, 206, 110), (120, 80, 60), 4); q.glow(x, y - 66, 130, (255, 196, 100), .55)
CARD = [(236, 214, 170), (246, 244, 236), (240, 196, 150), (222, 226, 238)]

def marxa(p, lt, dur, v, t, first):
    """A calm march past old houses at night. mode "marxa": people with blank signs walk by · "relleu": the clock reaches 22:00 at `at`; the first march leaves on the right, the second comes in from the left."""
    m = v.get("mode", "marxa"); at = v.get("at", 1.4); sky(p, 0); p.image(kiez.facana(0.0, 1), 0, 260); ground(p, 1236)
    for x in (150, 930): p.line([(x, 1250), (x, 830)], (44, 42, 62), 15); decor.lamp(p, x, 830, (255, 196, 110), t)
    def row(xs, y, s, seed, cc=0):
        for k, x in enumerate(xs):
            if -160 < x < W + 160:
                shadow(p, x, y, 62 * s); h = (placard(CARD[(k + cc) % 4]) if k % 2 == 0 else lantern if k % 4 == 1 else None)
                person(p, x, y, s, seed=seed + k * 7, t=t + k * .37, walk=.7, arms=(-58, 58 if h else -50), face=("smile", "open", "smile")[k % 3], look=(.5, 0), hold=h, cut=("jacket", "stripes", "knit")[k % 3])
    step = 62 * lt
    if m == "relleu":
        out = 780 * ease_out(prog(lt, at - .5, 1.5)); inn = 900 * (1 - ease_out(prog(lt, at + .1, 1.5)))
        row([330 + 190 * k + out + step for k in range(5)], 1350, .86, 2); row([k * 190 - 330 - inn + step * .6 for k in range(4)], 1430, 1.02, 23, 1)
        clock(p, 620, 960, 112, 20.6 + 1.4 * ease_out(prog(lt, .1, max(.4, at - .1)))); board(p, 620, 1124, "22:00", .86, (255, 206, 60), INK, pop(lt, at))
    else:
        row([-150 + 172 * k + step * .7 for k in range(8)], 1330, .82, 5); row([-120 + 214 * k + step for k in range(7)], 1430, 1.06, 31, 1)

SETS = {"marxa": marxa}
EVENTS = {"marxa": lambda v, d, f: [(v.get("at", 1.4), "clack")] if v.get("mode") == "relleu" else []}
