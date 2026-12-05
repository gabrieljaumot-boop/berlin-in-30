"""Detailed Berlin map for the `map` template: real district borders, Spree + canals + lakes, parks, the Ringbahn,
S-Bahn stations, scale bar, locator inset, drop pins with labels and animated route / closure ('cut') lines.
Data: ber30/geo/berlin.json (OpenStreetMap contributors, ODbL; districts from Berlin open data)."""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from .common import *

KX, KY = 67.8, 111.2                          # km per degree at 52.5 N
BOX = (60, 480, 1020, 1060)                    # map panel on the 1080x1920 canvas
_GEO = None; _CACHE = {}
LAND, LAND2, OUTSIDE = (36, 46, 88), (31, 40, 78), (19, 25, 50)
BORDER, WATER, GREEN, RING = (92, 108, 165), (62, 138, 228), (40, 112, 84), (0, 160, 80)
PIN_COLS = {"red": (230, 50, 50), "green": (40, 180, 90), "blue": (60, 120, 230), "orange": (255, 150, 40), "yellow": (255, 200, 40),
            "purple": (150, 80, 210), "pink": (255, 110, 180), "teal": (20, 170, 190)}

def geo():
    global _GEO
    if _GEO is None: _GEO = json.load(open(os.path.join(os.path.dirname(__file__), "geo", "berlin.json")))
    return _GEO

def _latlon(p, places):
    if p.get("lat") is not None: return p["lat"], p["lon"]
    return places.get(str(p.get("place", "")).lower(), (None, None))

def view(pins, places, zoom=None):
    """Return (cl, co, s): centre and pixels per km so all pins fit with padding."""
    x0, y0, x1, y1 = BOX; bw, bh = x1 - x0 - 200, y1 - y0 - 200
    if zoom == "city":
        bw, bh = x1 - x0 - 60, y1 - y0 - 60
        pts = [q for r in geo()["city"] for q in r]
    else:
        pts = [q for q in (_latlon(p, places) for p in pins) if q[0] is not None] or [(52.52, 13.405)]
    la0, la1 = min(q[0] for q in pts), max(q[0] for q in pts); lo0, lo1 = min(q[1] for q in pts), max(q[1] for q in pts)
    span_x = max((lo1 - lo0) * KX, 4.0); span_y = max((la1 - la0) * KY, 4.0 * bh / bw)
    s = min(bw / span_x, bh / span_y)
    if isinstance(zoom, (int, float)): s *= zoom
    return (la0 + la1) / 2, (lo0 + lo1) / 2, s

def proj(vw):
    cl, co, s = vw; cx, cy = (BOX[0] + BOX[2]) / 2, (BOX[1] + BOX[3]) / 2 + 10
    return lambda lat, lon: (cx + (lon - co) * KX * s, cy - (lat - cl) * KY * s)

def _nice_km(s):
    for km in (0.2, 0.5, 1, 2, 5, 10, 20):
        if km * s >= 110: return km
    return 20

def basemap(vw):
    key = tuple(round(x, 5) for x in vw)
    if key in _CACHE: return _CACHE[key]
    g = geo(); P = proj(vw); cl, co, s = vw
    S = 2                                                      # supersample for smooth edges
    x0, y0, x1, y1 = BOX; w, h = x1 - x0, y1 - y0
    im = Image.new("RGBA", (w * S, h * S), OUTSIDE + (255,)); d = ImageDraw.Draw(im)
    Q = lambda lat, lon: ((P(lat, lon)[0] - x0) * S, (P(lat, lon)[1] - y0) * S)
    for i, dist in enumerate(g["districts"]):                  # land, alternating tint
        for r in dist["rings"]: d.polygon([Q(*c) for c in r], fill=(LAND if i % 2 else LAND2) + (255,))
    for gr in g["green"]: d.polygon([Q(*c) for c in gr], fill=GREEN + (255,))
    for lk in g["lakes"]: d.polygon([Q(*c) for c in lk], fill=WATER + (255,))
    for rv in g["rivers"]:
        wd = 10 if (rv["name"] or "").startswith(("Spree", "river")) else 6
        wd = int(max(3, min(18, wd * s / 40)) * S)
        d.line([Q(*c) for c in rv["line"]], fill=WATER + (255,), width=wd, joint="curve")
    for dist in g["districts"]:                                # borders on top of water
        for r in dist["rings"]: d.line([Q(*c) for c in r] + [Q(*r[0])], fill=BORDER + (150,), width=2 * S)
    for r in g["city"]: d.line([Q(*c) for c in r] + [Q(*r[0])], fill=(200, 210, 240, 210), width=4 * S)
    ring = [Q(*c) for c in g["ring"]] + [Q(*g["ring"][0])]      # Ringbahn: dark casing + S-Bahn green
    d.line(ring, fill=(10, 14, 30, 255), width=int(min(12, max(7, s / 6)) * S), joint="curve")
    d.line(ring, fill=RING + (255,), width=int(min(7, max(4, s / 10)) * S), joint="curve")
    if s > 45:                                                 # zoomed in: S-Bahn stations
        for n, la, lo in g["stations"]:
            x, y = Q(la, lo)
            if 0 <= x < w * S and 0 <= y < h * S:
                r = 5 * S; d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 255), outline=(10, 14, 30, 255), width=2 * S)
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    # district names (muted), only when they fall inside the panel
    fl = font(MONT, 22 if s < 40 else 26, "Bold")
    for dist in g["districts"]:
        x, y = P(*dist["c"]); x -= x0; y -= y0
        lab = dist["name"].upper()
        tl = text_layer(lab, fl, (200, 210, 240))
        if tl.width > w * 0.45 and "-" in lab: tl = text_layer(lab.replace("-", "-\n"), fl, (200, 210, 240))
        if s >= 15 and 16 < x - tl.width / 2 and x + tl.width / 2 < w - 16 and 20 < y - tl.height / 2 and y + tl.height / 2 < h - 60:
            tl.putalpha(tl.getchannel("A").point(lambda v: int(v * 0.42)))
            im.alpha_composite(tl, (int(x - tl.width / 2), int(y - tl.height / 2)))
    # scale bar + credit
    km = _nice_km(s); L = km * s; bx, by = 34, h - 40
    d.rectangle((bx, by, bx + L, by + 8), fill=(255, 255, 255, 230)); d.rectangle((bx, by, bx + L / 2, by + 8), fill=(30, 30, 40, 230))
    tl = text_layer(f"{km:g} KM", font(MONT, 22, "Black"), WHITE); im.alpha_composite(tl, (int(bx), int(by - tl.height - 6)))
    tl = text_layer("© OpenStreetMap", font(MONT, 18, "Bold"), (200, 210, 240)); tl.putalpha(tl.getchannel("A").point(lambda v: int(v * 0.6)))
    im.alpha_composite(tl, (w - tl.width - 22, h - tl.height - 14))
    # locator inset when zoomed in
    if s > 22:
        iw, ih = 170, 120; ins = Image.new("RGBA", (iw, ih), (12, 16, 34, 230)); idr = ImageDraw.Draw(ins)
        ivw = (52.505, 13.405, min((iw - 16) / (0.66 * KX), (ih - 16) / (0.38 * KY)))
        ic = (iw / 2, ih / 2); IP = lambda la, lo: (ic[0] + (lo - ivw[1]) * KX * ivw[2], ic[1] - (la - ivw[0]) * KY * ivw[2])
        for r in g["city"]: idr.polygon([IP(*c) for c in r], fill=LAND + (255,), outline=(200, 210, 240, 255))
        idr.line([IP(*c) for c in g["ring"]] + [IP(*g["ring"][0])], fill=RING + (255,), width=2)
        hw, hh = (w / 2) / s, (h / 2) / s                     # view half-size in km
        a_ = IP(cl + hh / KY, co - hw / KX); b_ = IP(cl - hh / KY, co + hw / KX)
        idr.rectangle((a_[0], a_[1], b_[0], b_[1]), outline=(255, 70, 70, 255), width=3)
        m = Image.new("L", (iw, ih), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, iw - 1, ih - 1), radius=16, fill=255)
        ins.putalpha(Image.fromarray(np.minimum(np.array(ins.getchannel("A")), np.array(m))))
        im.alpha_composite(ins, (w - iw - 18, 18))
    # rounded panel mask + soft border
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=40, fill=255)
    im.putalpha(Image.fromarray(np.minimum(np.array(im.getchannel("A")), np.array(m))))
    ImageDraw.Draw(im).rounded_rectangle((1, 1, w - 2, h - 2), radius=40, outline=(255, 255, 255, 90), width=3)
    _CACHE[key] = im
    return im

def _ring_path(a, b, vw):
    """Points along the Ringbahn between the ring vertices nearest to a and b (shorter way), or None if a/b are not on the ring."""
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

def draw(img, lt, dur, v, inst, places, hot=None):
    pins = v.get("pins", []); vw = view(pins, places, v.get("zoom"))
    if v.get("time"):                       # leave room for the time banner: shrink a bit and push the pins down
        vw = (vw[0] + (75 / (vw[2] * 0.86)) / KY, vw[1], vw[2] * 0.86)
    P = proj(vw)
    a = 1 if inst else ease_out(prog(lt, 0, 0.35))
    if v.get("kicker"):
        sc = 1 if inst else ease_back(prog(lt, 0.0, 0.35))
        pill(img, v["kicker"].upper(), W / 2, 430, tuple(hot or YEL), NAVY, size=50, scale=sc)
    base = basemap(vw)
    if a < 1:
        base = base.copy(); base.putalpha(base.getchannel("A").point(lambda q: int(q * a)))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((BOX[0] + 6, BOX[1] + 14, BOX[2] + 6, BOX[3] + 14), radius=40, fill=(0, 0, 0, int(110 * a)))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    img.alpha_composite(base, (BOX[0], BOX[1]))
    d = ImageDraw.Draw(img)
    ll = [_latlon(p, places) for p in pins]
    xy = [P(*q) if q[0] is not None else None for q in ll]
    # routes (solid, colour of first pin) and cuts (red + white dashes), drawn progressively
    lines = [("route", k, k + 1) for k in range(len(pins) - 1)] if v.get("route") else []
    lines += [("cut", i, j) for i, j in v.get("cuts", [])]
    for n, (kind, i, j) in enumerate(lines):
        if xy[i] is None or xy[j] is None: continue
        fr = 1 if inst else ease_out(prog(lt, 0.45 + 0.25 * n, 0.8))
        if fr <= 0: continue
        path = _ring_path(ll[i], ll[j], vw) if kind == "cut" or v.get("along_ring") else None
        pts = [P(*q) for q in path] if path else [xy[i], xy[j]]
        pts = _partial(pts, fr)
        if len(pts) < 2: continue
        if kind == "cut":
            d.line(pts, fill=(10, 14, 30, 255), width=22, joint="curve")
            d.line(pts, fill=(230, 40, 40, 255), width=14, joint="curve")
            _dashes(d, pts, (255, 255, 255, 255), 5)
        else:
            col = PIN_COLS.get(pins[i].get("color", "red"), (230, 50, 50))
            d.line(pts, fill=(10, 14, 30, 255), width=18, joint="curve"); d.line(pts, fill=col + (255,), width=11, joint="curve")
    # zone halos: pins with "zone": <radius km> get a pulsing translucent area with a dashed rim (drawn under the pins)
    for k, (pn, q) in enumerate(zip(pins, xy)):
        if q is None or not pn.get("zone"): continue
        at = 0.25 + k * (dur * 0.45) / max(1, len(pins)); p = 1 if inst else ease_out(prog(lt, at, 0.5))
        if p <= 0: continue
        col = PIN_COLS.get(pn.get("color", "red"), (230, 50, 50)); R = max(58, pn["zone"] * vw[2]) * p
        pulse = 0 if inst else 0.12 * math.sin((lt - at) * 4.0)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        Rp = R * (1 + pulse * 0.25)
        ld.ellipse((q[0] - Rp - 22, q[1] - Rp - 22, q[0] + Rp + 22, q[1] + Rp + 22), fill=col + (int(70 * p),))
        ld.ellipse((q[0] - R, q[1] - R, q[0] + R, q[1] + R), fill=col + (int(150 * p),))
        lay = lay.filter(ImageFilter.GaussianBlur(3)); img.alpha_composite(lay)
        rim = [(q[0] + R * math.cos(t / 60 * 2 * math.pi), q[1] + R * math.sin(t / 60 * 2 * math.pi)) for t in range(61)]
        _dashes(d, rim, (255, 255, 255, int(235 * p)), 4, dash=14, gap=10)
    # time banner (top-left of the panel) and footnote (bottom centre)
    tb_rect = None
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
            ld.line([(cx_, cy_), (cx_, cy_ - 13)], fill=NAVY + (255,), width=5)
            ld.line([(cx_, cy_), (cx_ + 10, cy_ + 6)], fill=NAVY + (255,), width=5)
            lay.alpha_composite(tl, (76, int((74 - tl.height) / 2)))
            if nl: lay.alpha_composite(nl, (76, 68))
            if p < 1:
                lay = lay.resize((max(1, int(bw_ * p)), max(1, int(bh_ * p))))
            img.alpha_composite(lay, (int(bx_ + (bw_ - lay.width) / 2), int(by_ + (bh_ - lay.height) / 2)))
            tb_rect = (bx_ - 6, by_ - 6, bx_ + bw_ + 6, by_ + bh_ + 6)
    # pins: positions first (so labels avoid every pin), then markers, then labels with leader lines
    pos = []
    for k, (pn, q) in enumerate(zip(pins, xy)):
        if q is None: pos.append(None); continue
        x, y = q; pos.append((max(BOX[0] + 30, min(BOX[2] - 30, x)), max(BOX[1] + 70, min(BOX[3] - 20, y))))
    placed = [(x - 26, y - 62, x + 26, y + 4) for x, y in (q for q in pos if q)]
    placed.append((BOX[2] - 190, BOX[1], BOX[2], BOX[1] + 140))           # locator inset
    if tb_rect: placed.append(tb_rect)
    halos = [(q[0] - R, q[1] - R, q[0] + R, q[1] + R) for pn, q in zip(pins, pos) if q and pn.get("zone") for R in [max(58, pn["zone"] * vw[2]) + 6]]
    placed.append((BOX[0], BOX[3] - 80, BOX[0] + 220, BOX[3]))            # scale bar
    if vw[2] > 70:                                                           # station names for context when zoomed in
        fs = font(MONT, 21, "Bold"); cx0, cy0 = (BOX[0] + BOX[2]) / 2, (BOX[1] + BOX[3]) / 2
        cand = sorted(geo()["stations"], key=lambda st: (P(st[1], st[2])[0] - cx0) ** 2 + (P(st[1], st[2])[1] - cy0) ** 2)[:8]
        st_rects = []
        for n, la, lo in cand:
            sx, sy = P(la, lo)
            if not (BOX[0] + 30 < sx < BOX[2] - 30 and BOX[1] + 30 < sy < BOX[3] - 30): continue
            n = n.replace("S+U ", "").replace("S ", "", 1) if n.startswith(("S ", "S+U ")) else n
            tl = text_layer("S " + n, fs, (230, 236, 255)); tx, ty = sx + 12, sy - tl.height / 2
            if tx + tl.width > BOX[2] - 20: tx = sx - 12 - tl.width
            rect = (tx - 4, ty - 4, tx + tl.width + 4, ty + tl.height + 4)
            if any(rect[0] < o[2] and rect[2] > o[0] and rect[1] < o[3] and rect[3] > o[1] for o in placed + st_rects + halos): continue
            st_rects.append(rect); tl.putalpha(tl.getchannel("A").point(lambda q: int(q * 0.8 * a)))
            img.alpha_composite(tl, (int(tx), int(ty)))
    labels = []
    for k, (pn, q) in enumerate(zip(pins, pos)):
        if q is None: continue
        at = 0.25 + k * (dur * 0.45) / max(1, len(pins)); p = 1 if inst else prog(lt, at, 0.35)
        if p <= 0: continue
        x, y = q; col = PIN_COLS.get(pn.get("color", "red"), (230, 50, 50))
        drop = (1 - ease_back(p)) * 70; yy = y - drop; r = 22
        d.ellipse((x - 14 * p, y - 5 * p, x + 14 * p, y + 5 * p), fill=(0, 0, 0, int(120 * p)))
        d.polygon([(x - r * 0.72, yy - 30), (x + r * 0.72, yy - 30), (x, yy)], fill=col + (255,), outline=(255, 255, 255, 255))
        d.ellipse((x - r, yy - 34 - r, x + r, yy - 34 + r), fill=col + (255,), outline=(255, 255, 255, 255), width=5)
        d.ellipse((x - 8, yy - 42, x + 8, yy - 26), fill=(255, 255, 255, 255))
        if pn.get("label") and p > 0.3:
            lab = pn["label"].upper(); fl = font(MONT, 30, "Black"); lw = text_layer(lab, fl, NAVY).width + 56; lh = 56
            best = None
            for dx, dy in ((0, -100), (lw / 2 + 40, -34), (-lw / 2 - 40, -34), (0, 46), (lw / 2 + 40, -110), (-lw / 2 - 40, -110), (0, -160), (0, 110), (lw / 2 + 40, 50), (-lw / 2 - 40, 50)):
                lx = min(max(x + dx, BOX[0] + 20 + lw / 2), BOX[2] - 20 - lw / 2); ly = min(max(y + dy, BOX[1] + 40), BOX[3] - 40)
                rect = (lx - lw / 2 - 6, ly - lh / 2 - 6, lx + lw / 2 + 6, ly + lh / 2 + 6)
                if not any(rect[0] < o[2] and rect[2] > o[0] and rect[1] < o[3] and rect[3] > o[1] for o in placed): best = (lx, ly); placed.append(rect); break
            if best is None: best = (min(max(x, BOX[0] + 20 + lw / 2), BOX[2] - 20 - lw / 2), y - 100)
            labels.append((lab, best, (x, yy - 34), min(1, (p - 0.3) / 0.7) if not inst else 1))
    for lab, (lx, ly), (px, py), sc in labels:
        if math.hypot(lx - px, ly - py) > 80:                                  # leader line for far labels
            d.line([(px, py), (lx, ly)], fill=(255, 255, 255, int(220 * sc)), width=4)
    for lab, (lx, ly), _, sc in labels:
        pill(img, lab, lx, ly, WHITE, NAVY, size=30, scale=sc)
