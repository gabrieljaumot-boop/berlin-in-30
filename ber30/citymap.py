"""Detailed Berlin map for the `map` template (v2).

Layers: real district borders, Spree / canals / lakes, parks, the real S-Bahn and U-Bahn network (U lines in their
line colours, S-Bahn green, Ringbahn emphasised), stations (+ names when zoomed in), U-line badges, district names,
scale bar, locator inset (in the emptiest corner), numbered drop pins with smart label placement, animated route /
closure ('cut') lines, zone halos, time banner, and a slow push-in so the map feels alive.

Story options (visual): kicker, pins [{place | lat+lon, label, color, n?, zone?}], route, along_ring, cuts [[i, j]],
zoom ("city" | factor), time, note, transit (default true), numbers (default: auto when labels start with "#n").
Data: ber30/geo/berlin.json (© OpenStreetMap contributors, ODbL; districts: Berlin open data) and
ber30/geo/transit.json (VBB open data, CC BY 4.0, via vbb-shapes / vbb-lines)."""
import json, math, os, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from .common import *

KX, KY = 67.8, 111.2                           # km per degree at 52.5 N
BOX = (44, 470, 1036, 1250)                     # map panel on the 1080x1920 canvas (Bärli steps down on map scenes)
RAIL_X, RAIL_Y = 948, 900                       # Instagram button rail: keep pins/labels left of this below RAIL_Y
_GEO = None; _TR = None; _CACHE = {}
OUTSIDE, LAND_A, LAND_B = (17, 22, 44), (34, 43, 82), (30, 39, 76)
BORDER, SHORE, WATER, PARK = (88, 104, 160), (120, 185, 255), (56, 128, 222), (36, 104, 78)
SBAHN, RING = (0, 141, 79), (0, 170, 90)
PIN_COLS = {"red": (230, 50, 50), "green": (40, 180, 90), "blue": (60, 120, 230), "orange": (255, 150, 40), "yellow": (255, 200, 40),
            "purple": (150, 80, 210), "pink": (255, 110, 180), "teal": (20, 170, 190)}
PUSH = 0.06                                     # slow push-in over the scene (6 %)

def geo():
    global _GEO
    if _GEO is None: _GEO = json.load(open(os.path.join(os.path.dirname(__file__), "geo", "berlin.json")))
    return _GEO

def transit():
    global _TR
    if _TR is None:
        p = os.path.join(os.path.dirname(__file__), "geo", "transit.json")
        _TR = json.load(open(p)) if os.path.exists(p) else {"lines": {}, "stations": []}
    return _TR

def ease_in_out(x): x = clamp(x); return x * x * (3 - 2 * x)

def _hex(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def _latlon(p, places):
    if p.get("lat") is not None: return p["lat"], p["lon"]
    return places.get(str(p.get("place", "")).lower(), (None, None))

def _inner():
    x0, y0, x1, y1 = BOX
    return (x0 + 130, y0 + 150, x1 - 130, y1 - 95)          # where pins should land: room for labels above and sides

def view(pins, places, zoom=None):
    """(centre lat, centre lon, px per km) so all pins fit inside the label-safe inner box."""
    x0, y0, x1, y1 = BOX
    if zoom == "city":
        bw, bh = x1 - x0 - 50, y1 - y0 - 50
        pts = [q for r in geo()["city"] for q in r]
        la0, la1 = min(q[0] for q in pts), max(q[0] for q in pts); lo0, lo1 = min(q[1] for q in pts), max(q[1] for q in pts)
        s = min(bw / ((lo1 - lo0) * KX), bh / ((la1 - la0) * KY))
        return (la0 + la1) / 2, (lo0 + lo1) / 2, s
    pts = [q for q in (_latlon(p, places) for p in pins) if q[0] is not None] or [(52.52, 13.405)]
    ix0, iy0, ix1, iy1 = _inner(); bw, bh = ix1 - ix0, iy1 - iy0
    la0, la1 = min(q[0] for q in pts), max(q[0] for q in pts); lo0, lo1 = min(q[1] for q in pts), max(q[1] for q in pts)
    span_x = max((lo1 - lo0) * KX, 2.4); span_y = max((la1 - la0) * KY, 2.4 * bh / bw)
    s = min(bw / span_x, bh / span_y) / (1 + PUSH)
    if isinstance(zoom, (int, float)): s *= zoom
    # centre of the inner box is slightly below the panel centre (labels go above pins)
    cl, co = (la0 + la1) / 2, (lo0 + lo1) / 2
    dy = ((iy0 + iy1) / 2 - ((y0 + y1) / 2 + 10)) / s / KY
    return cl + dy, co, s

def proj(vw):
    cl, co, s = vw; cx, cy = (BOX[0] + BOX[2]) / 2, (BOX[1] + BOX[3]) / 2 + 10
    return lambda lat, lon: (cx + (lon - co) * KX * s, cy - (lat - cl) * KY * s)

def _nice_km(s):
    for km in (0.2, 0.5, 1, 2, 5, 10, 20):
        if km * s >= 110: return km
    return 20

def _in(x, y, w, h, m=0): return -m <= x <= w + m and -m <= y <= h + m

def _fade(im, a):
    im = im.copy(); im.putalpha(im.getchannel("A").point(lambda q: int(q * a))); return im

def basemap(vw, transit_on=True, f=1.0):
    """Panel image for view vw, enlarged f times (same centre): w*f x h*f pixels at f*s px/km."""
    key = tuple(round(x, 5) for x in vw) + (transit_on, round(f, 4))
    if key in _CACHE: return _CACHE[key]
    g = geo(); cl, co, s = vw; s = s * f; vw = (cl, co, s); P0 = proj(vw)
    S = 2
    w0, h0 = BOX[2] - BOX[0], BOX[3] - BOX[1]; w, h = int(round(w0 * f)), int(round(h0 * f))
    cxp, cyp = (BOX[0] + BOX[2]) / 2, (BOX[1] + BOX[3]) / 2 + 10
    P = lambda lat, lon: (P0(lat, lon)[0] - cxp + w0 / 2 + BOX[0] + (w - w0) / 2, P0(lat, lon)[1] - cyp + h0 / 2 + 10 + BOX[1] + (h - h0) / 2)
    x0, y0 = BOX[0], BOX[1]
    Q = lambda lat, lon: ((P(lat, lon)[0] - x0) * S, (P(lat, lon)[1] - y0) * S)
    im = Image.new("RGBA", (w * S, h * S), OUTSIDE + (255,)); d = ImageDraw.Draw(im)
    # outside Berlin: faint diagonal hatch so the city shape reads at a glance
    for k in range(-h * S, w * S, 26 * S): d.line((k, 0, k + h * S, h * S), fill=(255, 255, 255, 7), width=2 * S)
    for i, dist in enumerate(g["districts"]):
        for r in dist["rings"]: d.polygon([Q(*c) for c in r], fill=(LAND_A if i % 2 else LAND_B) + (255,))
    for gr in g["green"]: d.polygon([Q(*c) for c in gr], fill=PARK + (255,))
    # water: shore halo, then fill
    for lk in g["lakes"]:
        d.polygon([Q(*c) for c in lk], fill=SHORE + (255,));
    for rv in g["rivers"]:
        big = (rv["name"] or "").startswith(("Spree", "river", "Havel"))
        wd = max(3.0, min(20.0, (0.11 if big else 0.045) * s)) * S
        d.line([Q(*c) for c in rv["line"]], fill=SHORE + (255,), width=int(wd + 2.5 * S), joint="curve")
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for lk in g["lakes"]: ld.polygon([Q(*c) for c in lk], fill=WATER + (255,))
    for rv in g["rivers"]:
        big = (rv["name"] or "").startswith(("Spree", "river", "Havel"))
        wd = max(3.0, min(20.0, (0.11 if big else 0.045) * s)) * S
        ld.line([Q(*c) for c in rv["line"]], fill=WATER + (255,), width=int(wd), joint="curve")
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(0.6 * S)))
    d = ImageDraw.Draw(im)
    for dist in g["districts"]:
        for r in dist["rings"]:
            pts = [Q(*c) for c in r] + [Q(*r[0])]
            d.line(pts, fill=BORDER + (120,), width=int(1.5 * S))
    for r in g["city"]: d.line([Q(*c) for c in r] + [Q(*r[0])], fill=(215, 222, 245, 220), width=4 * S, joint="curve")
    # ---- transit
    tr = transit()
    lw = max(2.2, min(6.0, s / 16))                                  # line width (px) grows with zoom
    if transit_on and tr["lines"]:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        for name, ln in tr["lines"].items():                         # dark casing under everything
            for shp in ln["shapes"]: sd.line([Q(*c) for c in shp], fill=(8, 11, 26, 230), width=int((lw + 3) * S), joint="curve")
        for name, ln in tr["lines"].items():
            if name.startswith("S"):
                for shp in ln["shapes"]: sd.line([Q(*c) for c in shp], fill=SBAHN + (255,), width=int(lw * S), joint="curve")
        for name, ln in sorted(tr["lines"].items()):
            if name.startswith("U"):
                for shp in ln["shapes"]: sd.line([Q(*c) for c in shp], fill=_hex(ln["color"]) + (255,), width=int(lw * S), joint="curve")
        im.alpha_composite(_fade(sh, 0.62 if s < 40 else 0.8))
    d = ImageDraw.Draw(im)
    ring = [Q(*c) for c in g["ring"]] + [Q(*g["ring"][0])]           # Ringbahn on top: the city's mental map
    d.line(ring, fill=(8, 11, 26, 255), width=int((lw + 5) * S), joint="curve")
    d.line(ring, fill=RING + (255,), width=int((lw + 1.5) * S), joint="curve")
    if transit_on and s > 38:                                        # stations
        r0 = (2.6 if s < 70 else 3.6) * S
        for n, la, lo, m in tr["stations"]:
            x, y = Q(la, lo)
            if _in(x, y, w * S, h * S):
                rr = r0 * (1.35 if len(m) > 1 else 1)
                d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 255, 255, 255), outline=(8, 11, 26, 255), width=int(1.2 * S))
    im = im.resize((w, h), Image.LANCZOS)
    # inner vignette for depth
    vg = Image.new("L", (w, h), 0); ImageDraw.Draw(vg).rounded_rectangle((18, 18, w - 18, h - 18), radius=60, fill=255)
    vg = vg.filter(ImageFilter.GaussianBlur(34)); dark = Image.new("RGBA", (w, h), (6, 8, 20, 120))
    dark.putalpha(Image.eval(vg, lambda q: int((255 - q) * 0.55))); im.alpha_composite(dark)
    d = ImageDraw.Draw(im)
    _CACHE[key] = im
    return im

def _corner_inset(vw, pin_xy, avoid_tl=False):
    """Locator inset in the panel corner farthest from every pin."""
    x0, y0, x1, y1 = BOX; iw, ih = 178, 126
    corners = {"tl": (x0 + 18, y0 + 18), "tr": (x1 - iw - 18, y0 + 18), "bl": (x0 + 18, y1 - ih - 112)}
    def score(c):
        cx, cy = c[0] + iw / 2, c[1] + ih / 2
        return min([math.hypot(px - cx, py - cy) for px, py in pin_xy] or [999])
    if avoid_tl: corners.pop("tl")
    name = max(corners, key=lambda k: score(corners[k]))
    return corners[name], (iw, ih)

def _inset(vw, size, s_now):
    g = geo(); cl, co, _ = vw; iw, ih = size
    ins = Image.new("RGBA", (iw, ih), (10, 13, 30, 235)); idr = ImageDraw.Draw(ins)
    k = min((iw - 16) / (0.66 * KX), (ih - 16) / (0.38 * KY)); ic = (iw / 2, ih / 2)
    IP = lambda la, lo: (ic[0] + (lo - 13.405) * KX * k, ic[1] - (la - 52.505) * KY * k)
    for r in g["city"]: idr.polygon([IP(*c) for c in r], fill=LAND_A + (255,), outline=(205, 214, 245, 255))
    for lk in g["lakes"]: idr.polygon([IP(*c) for c in lk], fill=WATER + (255,))
    idr.line([IP(*c) for c in g["ring"]] + [IP(*g["ring"][0])], fill=RING + (255,), width=2)
    w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
    hw, hh = (w / 2) / s_now, (h / 2) / s_now
    a_ = IP(cl + hh / KY, co - hw / KX); b_ = IP(cl - hh / KY, co + hw / KX)
    idr.rectangle((a_[0], a_[1], b_[0], b_[1]), outline=(255, 70, 70, 255), width=3)
    m = Image.new("L", (iw, ih), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, iw - 1, ih - 1), radius=18, fill=255)
    ins.putalpha(Image.fromarray(np.minimum(np.array(ins.getchannel("A")), np.array(m))))
    ImageDraw.Draw(ins).rounded_rectangle((1, 1, iw - 2, ih - 2), radius=18, outline=(255, 255, 255, 110), width=2)
    return ins

def _ring_path(a, b, vw):
    rg = geo()["ring"]
    def near(p):
        dd = [((q[0] - p[0]) * KY) ** 2 + ((q[1] - p[1]) * KX) ** 2 for q in rg]; i = int(np.argmin(dd)); return i, math.sqrt(dd[i])
    (i, da), (j, db) = near(a), near(b)
    if da > 0.6 or db > 0.6: return None
    n = len(rg); fw = [rg[(i + k) % n] for k in range(((j - i) % n) + 1)]; bw = [rg[(i - k) % n] for k in range(((i - j) % n) + 1)]
    L = lambda pts: sum(math.hypot((pts[k + 1][0] - pts[k][0]) * KY, (pts[k + 1][1] - pts[k][1]) * KX) for k in range(len(pts) - 1))
    return fw if L(fw) <= L(bw) else bw

def _partial(pts, frac):
    if frac >= 1 or len(pts) < 2: return pts
    seg = [math.hypot(pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1]) for k in range(len(pts) - 1)]
    tot = sum(seg) * max(0, frac); out = [pts[0]]
    for k, sl in enumerate(seg):
        if tot >= sl: out.append(pts[k + 1]); tot -= sl
        else:
            t = tot / sl if sl else 0; out.append((pts[k][0] + (pts[k + 1][0] - pts[k][0]) * t, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * t)); break
    return out

def _dashes(d, pts, col, width, dash=22, gap=16):
    acc = 0; on = True
    for k in range(len(pts) - 1):
        (xa, ya), (xb, yb) = pts[k], pts[k + 1]; L = math.hypot(xb - xa, yb - ya); pos = 0
        while pos < L:
            step = min((dash if on else gap) - acc, L - pos)
            if on:
                t0, t1 = pos / L, (pos + step) / L
                d.line([(xa + (xb - xa) * t0, ya + (yb - ya) * t0), (xa + (xb - xa) * t1, ya + (yb - ya) * t1)], fill=col, width=width)
            pos += step; acc += step
            if acc >= (dash if on else gap): acc = 0; on = not on

def _hit(r, rects): return any(r[0] < o[2] and r[2] > o[0] and r[1] < o[3] and r[3] > o[1] for o in rects)

def _overlap(r, rects):
    return sum(max(0, min(r[2], o[2]) - max(r[0], o[0])) * max(0, min(r[3], o[3]) - max(r[1], o[1])) for o in rects)

def _pin_number(pn):
    if pn.get("n") is not None: return str(pn["n"])
    m = re.match(r"\s*#(\d+)\b", pn.get("label", "")); return m.group(1) if m else None

def _draw_pin(img, x, yy, col, p, num, hot):
    """Teardrop pin with white rim; tip at (x, yy). Number inside when given."""
    r = 30 if num else 24
    lay = Image.new("RGBA", (r * 4, r * 5), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); cx, cy = r * 2, r * 2
    d.polygon([(cx - r * 0.78, cy + r * 0.55), (cx + r * 0.78, cy + r * 0.55), (cx, cy + r * 2.05)], fill=(255, 255, 255, 255))
    d.ellipse((cx - r - 5, cy - r - 5, cx + r + 5, cy + r + 5), fill=(255, 255, 255, 255))
    d.polygon([(cx - r * 0.62, cy + r * 0.5), (cx + r * 0.62, cy + r * 0.5), (cx, cy + r * 1.78)], fill=col + (255,))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (255,))
    if num:
        dark = 0.299 * col[0] + 0.587 * col[1] + 0.114 * col[2] > 150
        tl = text_layer(num, font(MONT, 34 if len(num) == 1 else 28, "Black"), NAVY if dark else WHITE)
        lay.alpha_composite(tl, (int(cx - tl.width / 2), int(cy - tl.height / 2) - 1))
    else:
        d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=(255, 255, 255, 255))
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0)); sh.putalpha(lay.getchannel("A").point(lambda q: int(q * 0.45)))
    sh = sh.filter(ImageFilter.GaussianBlur(5))
    paste(img, sh, x + 5, yy - r * 1.55 + 7, scale=p)
    paste(img, lay, x, yy - r * 1.55, scale=p)
    return r

def draw(img, lt, dur, v, inst, places, hot=None):
    pins = v.get("pins", []); vw = view(pins, places, v.get("zoom"))
    if v.get("time"):
        vw = (vw[0] + (60 / (vw[2] * 0.9)) / KY, vw[1], vw[2] * 0.9)
    tr_on = v.get("transit", True)
    a = 1 if inst else ease_out(prog(lt, 0, 0.35))
    if v.get("kicker"):
        sc = 1 if inst else ease_back(prog(lt, 0.0, 0.35))
        pill(img, v["kicker"].upper(), W / 2, 430, tuple(hot or YEL), NAVY, size=50, scale=sc)
    # slow push-in: basemap rendered at the final zoom, cropped/scaled per frame
    z1 = 1 + PUSH; z = 1 + PUSH * (1 if inst else ease_in_out(prog(lt, 0, max(1.0, dur))))
    big = basemap(vw, tr_on, z1)                                  # whole start view, at the final zoom's resolution
    w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]; Wb, Hb = big.size
    cw, ch = Wb / z, Hb / z
    base = big.resize((w, h), Image.BICUBIC, box=((Wb - cw) / 2, (Hb - ch) / 2, (Wb + cw) / 2, (Hb + ch) / 2))
    vnow = (vw[0], vw[1], vw[2] * z); P = proj(vnow)
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=40, fill=255)
    base = base.copy(); base.putalpha(Image.fromarray(np.minimum(np.array(base.getchannel("A")), np.array(m))))
    bd = ImageDraw.Draw(base)
    # scale bar + credits (fixed, not zoomed)
    km = _nice_km(vnow[2]); L = km * vnow[2]; bx, by = 30, h - 42
    bd.rounded_rectangle((bx - 12, by - 40, bx + max(L, 90) + 14, by + 20), radius=14, fill=(8, 11, 26, 170))
    bd.rectangle((bx, by, bx + L, by + 8), fill=(255, 255, 255, 235)); bd.rectangle((bx, by, bx + L / 2, by + 8), fill=(30, 30, 40, 235))
    tl = text_layer(f"{km:g} KM", font(MONT, 22, "Black"), WHITE); base.alpha_composite(tl, (int(bx), int(by - tl.height - 6)))
    cred = "© OpenStreetMap · VBB" if tr_on else "© OpenStreetMap"
    tl = text_layer(cred, font(MONT, 17, "Bold"), (205, 214, 245))
    cx_ = min(w - tl.width - 22, RAIL_X - BOX[0] - tl.width - 10)
    base.alpha_composite(_fade(tl, 0.65), (int(cx_), h - tl.height - 14))
    ImageDraw.Draw(base).rounded_rectangle((1, 1, w - 2, h - 2), radius=40, outline=(255, 255, 255, 100), width=3)
    if a < 1: base = _fade(base, a)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((BOX[0] + 6, BOX[1] + 16, BOX[2] + 6, BOX[3] + 16), radius=40, fill=(0, 0, 0, int(130 * a)))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    img.alpha_composite(base, (BOX[0], BOX[1]))
    d = ImageDraw.Draw(img)
    ll = [_latlon(p, places) for p in pins]
    xy = [P(*q) if q[0] is not None else None for q in ll]
    placed = []                                                   # rectangles labels must avoid
    # locator inset (emptiest corner) when zoomed in
    if vnow[2] > 22:
        (ix, iy), isz = _corner_inset(vnow, [q for q in xy if q], bool(v.get("time")))
        ins = _inset(vnow, isz, vnow[2]); img.alpha_composite(_fade(ins, a), (int(ix), int(iy)))
        placed.append((ix - 6, iy - 6, ix + isz[0] + 6, iy + isz[1] + 6))
    placed.append((BOX[0], BOX[3] - 90, BOX[0] + 240, BOX[3]))       # scale bar
    placed.append((RAIL_X, RAIL_Y, W, H))                           # Instagram button rail
    # U-line badges along their lines (zoomed in, transit on)
    tr = transit()
    pin_rects = []
    for q in xy:
        if q: pin_rects.append((q[0] - 40, q[1] - 80, q[0] + 40, q[1] + 8))
    if tr_on and vnow[2] > 30 and a > 0.5:
        fb = font(MONT, 22, "Black"); cxm, cym = (BOX[0] + BOX[2]) / 2, (BOX[1] + BOX[3]) / 2; badges = []
        for name, ln in sorted(tr["lines"].items()):
            if not name.startswith("U"): continue
            best = None
            for shp in ln["shapes"]:
                for c in shp[::2]:
                    x, y = P(*c)
                    if not (BOX[0] + 60 < x < BOX[2] - 60 and BOX[1] + 60 < y < BOX[3] - 100): continue
                    r = (x - 30, y - 18, x + 30, y + 18)
                    if _hit(r, placed + pin_rects + badges): continue
                    sc_ = math.hypot(x - cxm, y - cym) * 0.3 + 0
                    if best is None or sc_ < best[0]: best = (sc_, x, y, r)
            if best:
                _, x, y, r = best; badges.append(r)
                col = _hex(ln["color"]); tl = text_layer(name, fb, WHITE)
                d.rounded_rectangle(r, radius=9, fill=col + (255,), outline=(255, 255, 255, 255), width=2)
                img.alpha_composite(tl, (int(x - tl.width / 2), int(y - tl.height / 2) - 1))
        placed += badges
    # routes and cuts
    lines = [("route", k, k + 1) for k in range(len(pins) - 1)] if v.get("route") else []
    lines += [("cut", i, j) for i, j in v.get("cuts", [])]
    for n, (kind, i, j) in enumerate(lines):
        if xy[i] is None or xy[j] is None: continue
        fr = 1 if inst else ease_out(prog(lt, 0.45 + 0.25 * n, 0.8))
        if fr <= 0: continue
        path = _ring_path(ll[i], ll[j], vnow) if kind == "cut" or v.get("along_ring") else None
        pts = [P(*q) for q in path] if path else [xy[i], xy[j]]
        pts = _partial(pts, fr)
        if len(pts) < 2: continue
        if kind == "cut":
            d.line(pts, fill=(10, 14, 30, 255), width=24, joint="curve")
            d.line(pts, fill=(230, 40, 40, 255), width=15, joint="curve")
            _dashes(d, pts, (255, 255, 255, 255), 5)
        else:
            col = PIN_COLS.get(pins[i].get("color", "red"), (230, 50, 50))
            d.line(pts, fill=(10, 14, 30, 255), width=26, joint="curve"); d.line(pts, fill=(255, 255, 255, 255), width=19, joint="curve")
            d.line(pts, fill=col + (255,), width=11, joint="curve")
    # zone halos
    halos = []
    for k, (pn, q) in enumerate(zip(pins, xy)):
        if q is None or not pn.get("zone"): continue
        at = 0.25 + k * (dur * 0.45) / max(1, len(pins)); p = 1 if inst else ease_out(prog(lt, at, 0.5))
        col = PIN_COLS.get(pn.get("color", "red"), (230, 50, 50)); R = max(58, pn["zone"] * vnow[2])
        halos.append((q[0] - R - 6, q[1] - R - 6, q[0] + R + 6, q[1] + R + 6))
        if p <= 0: continue
        R *= p; pulse = 0 if inst else 0.12 * math.sin((lt - at) * 4.0)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); Rp = R * (1 + pulse * 0.25)
        ld.ellipse((q[0] - Rp - 22, q[1] - Rp - 22, q[0] + Rp + 22, q[1] + Rp + 22), fill=col + (int(70 * p),))
        ld.ellipse((q[0] - R, q[1] - R, q[0] + R, q[1] + R), fill=col + (int(150 * p),))
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3)))
        rim = [(q[0] + R * math.cos(t / 60 * 2 * math.pi), q[1] + R * math.sin(t / 60 * 2 * math.pi)) for t in range(61)]
        _dashes(d, rim, (255, 255, 255, int(235 * p)), 4, dash=14, gap=10)
    # time banner
    if v.get("time"):
        p = 1 if inst else ease_back(prog(lt, 0.15, 0.4))
        if p > 0:
            ft = font(MONT, 34, "Black"); tl = text_layer(v["time"].upper(), ft, WHITE)
            nl = text_layer(v["note"], font(MONT, 20, "Bold"), (205, 214, 240)) if v.get("note") else None
            bw_ = max(tl.width, nl.width if nl else 0) + 104; bh_ = 74 + (nl.height + 8 if nl else 0); bx_, by_ = BOX[0] + 22, BOX[1] + 22
            lay = Image.new("RGBA", (bw_, bh_), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            ld.rounded_rectangle((0, 0, bw_ - 1, bh_ - 1), radius=30, fill=(14, 18, 40, 240), outline=tuple(hot or YEL) + (255,), width=4)
            cx_, cy_, r_ = 40, 37, 21
            ld.ellipse((cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_), fill=tuple(hot or YEL) + (255,))
            ld.line([(cx_, cy_), (cx_, cy_ - 13)], fill=NAVY + (255,), width=5); ld.line([(cx_, cy_), (cx_ + 10, cy_ + 6)], fill=NAVY + (255,), width=5)
            lay.alpha_composite(tl, (76, int((74 - tl.height) / 2)))
            if nl: lay.alpha_composite(nl, (76, 68))
            if p < 1: lay = lay.resize((max(1, int(bw_ * p)), max(1, int(bh_ * p))))
            img.alpha_composite(lay, (int(bx_ + (bw_ - lay.width) / 2), int(by_ + (bh_ - lay.height) / 2)))
            placed.append((bx_ - 6, by_ - 6, bx_ + bw_ + 6, by_ + bh_ + 6))
    # pins: clamp inside, then station names for context, then markers and labels
    pos = []
    for q in xy:
        if q is None: pos.append(None); continue
        x, y = q; xm = BOX[2] - 40 if y < RAIL_Y else RAIL_X - 40
        pos.append((max(BOX[0] + 40, min(xm, x)), max(BOX[1] + 80, min(BOX[3] - 30, y))))
    pin_rects = [(x - 42, y - 104, x + 42, y + 10) for x, y in (q for q in pos if q)]
    # place every label first (stable across frames), then animate
    numbers = v.get("numbers", any(_pin_number(p) for p in pins))
    lab_slots = []; taken = placed + pin_rects + halos
    for k, (pn, q) in enumerate(zip(pins, pos)):
        if q is None or not pn.get("label"): lab_slots.append(None); continue
        x, y = q; lab = pn["label"].upper()
        if numbers and _pin_number(pn): lab = re.sub(r"^\s*#\d+\s*", "", lab) or lab
        lw = text_layer(lab, font(MONT, 32, "Black"), NAVY).width + 60; lh = 60
        best = None
        for dx, dy in ((0, -122), (lw / 2 + 48, -48), (-lw / 2 - 48, -48), (0, 50), (lw / 2 + 40, -125), (-lw / 2 - 40, -125),
                       (0, -190), (0, 120), (lw / 2 + 40, 40), (-lw / 2 - 40, 40)):
            lx = min(max(x + dx, BOX[0] + 22 + lw / 2), BOX[2] - 22 - lw / 2); ly = min(max(y + dy, BOX[1] + 42), BOX[3] - 42)
            if ly > RAIL_Y - lh: lx = min(lx, RAIL_X - 14 - lw / 2)
            rect = (lx - lw / 2 - 6, ly - lh / 2 - 6, lx + lw / 2 + 6, ly + lh / 2 + 6)
            cost = _overlap(rect, taken) * 10 + math.hypot(lx - x, ly - (y - 40)) * 0.5
            if best is None or cost < best[0]: best = (cost, lx, ly, rect)
            if _overlap(rect, taken) == 0: break
        _, lx, ly, rect = best; taken.append(rect); lab_slots.append((lab, lx, ly))
    # district names (muted, spaced caps) where nothing else sits
    fl = font(MONT, 24 if vnow[2] < 40 else 28, "Black")
    for dist in geo()["districts"]:
        x, y = P(*dist["c"]); nm = dist["name"].upper()
        tl = text_layer(" ".join(nm), fl, (205, 214, 245))
        if tl.width > (BOX[2] - BOX[0]) * 0.5 and "-" in nm:
            a_, b_ = nm.split("-", 1); tl = text_layer(" ".join(a_) + "-\n" + " ".join(b_), fl, (205, 214, 245))
        r = (x - tl.width / 2 - 8, y - tl.height / 2 - 8, x + tl.width / 2 + 8, y + tl.height / 2 + 8)
        if vnow[2] < 15 or r[0] < BOX[0] + 20 or r[2] > BOX[2] - 20 or r[1] < BOX[1] + 20 or r[3] > BOX[3] - 80: continue
        if _hit(r, taken): continue
        taken.append(r); img.alpha_composite(_fade(tl, 0.36 * a), (int(r[0] + 8), int(r[1] + 8)))
    if tr_on and vnow[2] > 60:
        fs = font(MONT, 20, "Bold"); cx0, cy0 = (BOX[0] + BOX[2]) / 2, (BOX[1] + BOX[3]) / 2
        near_pin = lambda sx, sy: min([math.hypot(sx - px, sy - py) for px, py in (q for q in pos if q)] or [9e9])
        cand = sorted(tr["stations"], key=lambda st: near_pin(*P(st[1], st[2])))[:14]
        st_rects = []
        for n, la, lo, md in cand:
            sx, sy = P(la, lo)
            if not (BOX[0] + 30 < sx < BOX[2] - 30 and BOX[1] + 30 < sy < BOX[3] - 30): continue
            nm = n.replace("str.", "str.").split(" (")[0]
            tl = text_layer(nm, fs, (232, 238, 255))
            for tx, ty in ((sx + 11, sy - tl.height / 2), (sx - 11 - tl.width, sy - tl.height / 2), (sx - tl.width / 2, sy + 9), (sx - tl.width / 2, sy - 9 - tl.height)):
                rect = (tx - 5, ty - 3, tx + tl.width + 5, ty + tl.height + 3)
                if rect[0] < BOX[0] + 14 or rect[2] > BOX[2] - 14: continue
                if _hit(rect, taken + st_rects): continue
                st_rects.append(rect)
                d.rounded_rectangle(rect, radius=8, fill=(8, 11, 26, int(150 * a)))
                img.alpha_composite(_fade(tl, 0.92 * a), (int(tx), int(ty))); break
            if len(st_rects) >= 6: break
    # leader lines (under the markers)
    for k, (pn, q) in enumerate(zip(pins, pos)):
        if q is None or lab_slots[k] is None: continue
        at = 0.25 + k * (dur * 0.45) / max(1, len(pins)); p = 1 if inst else prog(lt, at, 0.35)
        if p <= 0.3: continue
        sc = 1 if inst else min(1, (p - 0.3) / 0.7); _, lx, ly = lab_slots[k]; x, y = q
        if math.hypot(lx - x, ly - (y - 62)) > 95:
            d.line([(x, y - 30), (lx, ly)], fill=(10, 14, 30, int(200 * sc)), width=8)
            d.line([(x, y - 30), (lx, ly)], fill=(255, 255, 255, int(230 * sc)), width=4)
    # markers + labels
    for k, (pn, q) in enumerate(zip(pins, pos)):
        if q is None: continue
        at = 0.25 + k * (dur * 0.45) / max(1, len(pins)); p = 1 if inst else prog(lt, at, 0.35)
        if p <= 0: continue
        x, y = q; col = PIN_COLS.get(pn.get("color", "red"), (230, 50, 50))
        if not inst and p < 1:                                     # landing ripple
            rr = 18 + 50 * p; d.ellipse((x - rr, y - rr * 0.4, x + rr, y + rr * 0.4), outline=col + (int(200 * (1 - p)),), width=4)
        d.ellipse((x - 15, y - 6, x + 15, y + 6), fill=(0, 0, 0, int(110 * min(1, p * 2))))
        drop = (1 - ease_back(p)) * 80
        _draw_pin(img, x, y - drop, col, min(1, 0.4 + p), _pin_number(pn) if numbers else None, hot)
    for k, (pn, q) in enumerate(zip(pins, pos)):
        if q is None or lab_slots[k] is None: continue
        at = 0.25 + k * (dur * 0.45) / max(1, len(pins)); p = 1 if inst else prog(lt, at, 0.35)
        if p <= 0.3: continue
        sc = 1 if inst else min(1, (p - 0.3) / 0.7)
        lab, lx, ly = lab_slots[k]; x, y = q
        col = PIN_COLS.get(pn.get("color", "red"), (230, 50, 50))
        pill(img, lab, lx, ly, WHITE, NAVY, size=32, scale=ease_back(sc))
        # colour tab on the pill's left edge so labels match their pins
        lw = text_layer(lab, fit_font(lab, MONT, 32, 960 - 68, "Black", 28), NAVY).width + 68
        if sc >= 1: d.rounded_rectangle((lx - lw / 2 + 10, ly - 14, lx - lw / 2 + 20, ly + 14), radius=5, fill=col + (255,))
