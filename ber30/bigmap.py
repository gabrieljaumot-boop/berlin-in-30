"""The big illustrated Berlin map: real streets, buildings (with height), parks, trees, the Spree, lakes, U-Bahn, S-Bahn and neighbourhoods
(data: ber30/geo/berlin_city.npz, see geodata.py), drawn in the Berlin in 30 style and filmed with a flying camera. North at the top.
Full-screen background of `citymap` scenes; see CLAUDE.md ("The big Berlin map") for the story.json options.
Try one without a story:  python -m ber30.bigmap '{"pins": [{"place": "alexanderplatz", "label": "Fernsehturm"}]}' out.jpg"""
import functools, hashlib, json, math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from .common import *
from .geodata import KX, KY, LON0, LAT0, Q, KINDS, OUT as DATA, norm

ROT = 0.0; CA, SA = math.cos(ROT), math.sin(ROT)                   # north at the top
TILT = 0.76; RISE = 0.62                                            # oblique view: ground squash, building height factor
LV = [0.09 * 2 ** k for k in range(5)]                              # px per metre of each detail level
TS, SS = 768, 2                                                     # tile size, supersampling
PERSP = 0.24                                                        # how much the far end shrinks
FX, FY = 540, 760                                                   # where the camera target sits on screen
VERSION = "1"
CREDIT = "© OpenStreetMap · Overture Maps"                              # licence: must stay on screen and in the caption

def plane(lat, lon):
    return ground((lon - LON0) * KX, (lat - LAT0) * KY)
def ground(x, y):
    """metres east/north -> map plane (right, down) in metres"""
    return x * CA - y * SA, -(x * SA + y * CA) * TILT

THEMES = {
    "day": dict(sea=(54, 160, 214), shallow=(96, 194, 226), foam=(226, 246, 250), water=(96, 190, 226), land=(244, 234, 214), urban=(238, 223, 200), farm=(234, 228, 190),
                forest=(120, 178, 104), green=(160, 208, 122), sand=(250, 226, 160), plaza=(250, 243, 228), pitch=(136, 196, 128),
                road=(255, 255, 255), case=(214, 196, 168), big=(255, 205, 92), bigcase=(222, 160, 60), path=(236, 224, 196), rail=(176, 168, 164), sbahn=(64, 150, 92), ring=(176, 74, 44), shore=(178, 222, 236),
                roofs=[(240, 172, 130), (246, 196, 152), (250, 214, 176), (234, 162, 126), (248, 226, 200), (228, 150, 116), (244, 234, 218), (240, 200, 168)], tower=(214, 226, 236),
                wall=0.80, wall2=0.64, edge=1.08, shadow=(60, 50, 90), sha=0.26, tree=(88, 158, 84), tree2=(120, 186, 102), pier=(232, 220, 200),
                ink=(13, 18, 34), halo=(255, 255, 255), sealab=(232, 248, 255), haze=(200, 226, 240)),
    "night": dict(sea=(12, 26, 66), shallow=(20, 44, 96), foam=(66, 104, 168), water=(18, 40, 90), land=(33, 37, 70), urban=(33, 37, 70), farm=(32, 38, 68),
                  forest=(18, 44, 52), green=(26, 62, 62), sand=(84, 74, 88), plaza=(50, 52, 88), pitch=(28, 72, 72),
                  road=(255, 190, 96), case=(120, 74, 60), big=(255, 226, 150), bigcase=(190, 110, 60), path=(84, 74, 100), rail=(70, 72, 110), sbahn=(70, 150, 120), ring=(226, 112, 70), shore=(34, 62, 118),
                  roofs=[(62, 68, 120), (70, 76, 132), (56, 60, 110), (78, 80, 138), (66, 62, 120), (86, 84, 142)], tower=(110, 130, 190),
                  wall=0.78, wall2=0.60, edge=1.22, shadow=(4, 6, 20), sha=0.45, tree=(22, 66, 60), tree2=(32, 86, 72), pier=(60, 62, 100),
                  ink=(255, 255, 255), halo=(13, 18, 34), sealab=(120, 160, 224), haze=(20, 26, 60)),
}
#        class: 0 motorway/trunk, 1 primary, 2 secondary, 3 tertiary, 4 street, 5 pedestrian, 6 service, 7 path
WIDTH = [20, 19, 14, 10, 7.5, 6, 3.5, 2.0]; SHOW = [2, 3, 5, 6, 7]; MINPX = [2.6, 1.9, 1.5, 1.2, 1.0, 1.0, .8, .8]

# ------------------------------------------------------------------ data
class Layer:
    """Shapes of one kind in plane coordinates, with bounding boxes for fast lookups."""
    def __init__(s, z, key):
        xy = np.cumsum(z[key + "_xy"], axis=1).astype(np.float32) * Q; s.xy = np.stack(ground(xy[0], xy[1]), 1)
        s.n, s.r, s.at = z[key + "_n"], z[key + "_r"].astype(int), z[key + "_at"]
        s.p0 = np.concatenate([[0], np.cumsum(s.n)]); s.r0 = np.concatenate([[0], np.cumsum(s.r)])
        first = s.p0[s.r0[:-1]]; s.lo = np.minimum.reduceat(s.xy, first); s.hi = np.maximum.reduceat(s.xy, first)
    def hit(s, b): return np.where((s.lo[:, 0] < b[2]) & (s.hi[:, 0] > b[0]) & (s.lo[:, 1] < b[3]) & (s.hi[:, 1] > b[1]))[0]
    def rings(s, i): return [s.xy[s.p0[j]:s.p0[j + 1]] for j in range(s.r0[i], s.r0[i + 1])]

@functools.lru_cache(1)
def data():
    z = np.load(DATA); d = {k: Layer(z, k) for k in ("water", "area", "road", "rail", "bldg", "pier", "barri", "metro")}
    t = np.cumsum(z["trees"], axis=1) * Q; t = np.stack(ground(t[0], t[1]), 1); d["trees"] = t[np.argsort(t[:, 1])]
    for k in ("road_names", "barri_names", "district_names", "metro_names", "metro_col", "station_names", "station_line"): d[k] = z[k]
    s = z["station_xy"]; d["station"] = np.stack(ground(s[:, 0], s[:, 1]), 1)
    b = d["bldg"]; d["order"] = np.empty(len(b.hi), int); d["order"][np.argsort(b.hi[:, 1])] = np.arange(len(b.hi)); return d

# ------------------------------------------------------------------ tiles
def _mix(c, k): return tuple(int(min(255, v * k)) for v in c)

def draw_tile(lv, tx, ty, th, d=None, ground_fn=None):
    """d, ground_fn: close-up of another town drawn over the region map (regionmap.py)."""
    town = d is not None; d, T, s = d or data(), THEMES[th], LV[lv] * SS
    up = int(110 * RISE * LV[lv]) + 24                                  # extra strip below: tall buildings there reach into this tile
    w, h = TS * SS, (TS + up) * SS; ox, oy = tx * TS / LV[lv], ty * TS / LV[lv]
    b = (ox - 30, oy - 30, ox + TS / LV[lv] + 30, oy + (TS + up) / LV[lv] + 30)
    P = lambda a, dy=0.0: np.round((a - (ox, oy)) * (s * 16) + (0, dy * 16)).astype(np.int32)
    fill = lambda im, rs, c, dy=0.0: cv2.fillPoly(im, [P(r, dy) for r in rs], c, cv2.LINE_AA, 4)
    if town: im = ground_fn(ox, oy, w, h, s)
    else: im = np.empty((h, w, 3), np.uint8); im[:] = T["land"]
    A = d["area"]
    for i in A.hit(b):
        k = KINDS[A.at[i, 0]]
        if lv < 2 and k in ("plaza", "pitch") or town and (k in ("forest", "farm") or k == "green" and max(A.hi[i] - A.lo[i]) > 900): continue
        fill(im, A.rings(i), T[k])
    W = d["water"]; hit = W.hit(b); rs = [r for i in hit for r in W.rings(i)]                       # shore first, so touching pieces of a river stay one river
    if rs: cv2.polylines(im, [P(r) for r in rs], True, T["shore"], max(2, int(min(7 * s, 9 * SS))), cv2.LINE_AA, 4)
    for i in hit: fill(im, W.rings(i), T["water"])
    for i in d["pier"].hit(b): fill(im, d["pier"].rings(i), T["pier"])
    # rail, then roads: all casings first, small streets under big ones
    if lv >= 2:
        for i in d["rail"].hit(b): cv2.polylines(im, [P(d["rail"].rings(i)[0])], False, T["sbahn"] if d["rail"].at[i, 0] == 2 else T["rail"], max(2, int(2.5 * s)), cv2.LINE_AA, 4)
    R = d["road"]; hit = R.hit(b); cl = R.at[hit, 0]
    for c in range(SHOW[lv], -1, -1):
        px = max(MINPX[c] * SS, WIDTH[c] * s); ls = [P(R.rings(i)[0]) for i in hit[cl == c]]
        if c < 7 and lv > 0: cv2.polylines(im, ls, False, T["bigcase"] if c == 0 else T["case"], int(round(px + 1.6 * SS)), cv2.LINE_AA, 4) if ls else None
        if ls and c == 7: cv2.polylines(im, ls, False, T["path"], max(1, int(round(px))), cv2.LINE_AA, 4)
    for c in range(min(6, SHOW[lv]), -1, -1):
        px = max(MINPX[c] * SS, WIDTH[c] * s); ls = [P(R.rings(i)[0]) for i in hit[cl == c]]
        col = T["big"] if c == 0 else T["plaza"] if c == 5 and th == "day" else T["road"]
        if th == "night" and c > 1: col = tuple(int(T["land"][j] + (col[j] - T["land"][j]) * (0.72, .72, .72, .55, .38, .32, .2)[c]) for j in range(3))
        if ls: cv2.polylines(im, ls, False, col, max(1, int(round(px))), cv2.LINE_AA, 4)
    if lv < 2:                                                           # the S-Bahn, and above all the Ring: how Berliners read their city
        M = d["metro"]; ln = [(str(d["metro_names"][i]) == "S41", i) for i in M.hit(b) if str(d["metro_names"][i])[0] == "S"]
        for ring, i in sorted(ln):
            q = [P(M.rings(i)[0])]; px = (5.4 if ring else 2.4) * SS * (1 + .25 * lv)
            if ring: cv2.polylines(im, q, True, T["halo"], int(px + 3 * SS), cv2.LINE_AA, 4)
            cv2.polylines(im, q, ring, T["ring" if ring else "sbahn"], int(px), cv2.LINE_AA, 4)
    # buildings (and trees in between, back to front)
    B = d["bldg"]; hit = B.hit(b); hit = hit[np.argsort(d["order"][hit])]; H_ = B.at[:, 0]; flat = lv < 2
    if not flat:                                                         # soft shadows towards the lower right
        sh = np.zeros((h // 2, w // 2), np.uint8)
        for i in hit:
            k = H_[i] / 10 * 0.55; r = B.rings(i)[0]; o = np.array([k, k * 0.35])
            q_ = np.round((np.concatenate([r, r + o]) - (ox, oy)) * (s * 8)).astype(np.int32); cv2.fillConvexPoly(sh, cv2.convexHull(q_), 255, cv2.LINE_AA, 4) if len(r) < 9 else cv2.fillPoly(sh, [q_[len(r):]], 255, cv2.LINE_AA, 4)
        m = cv2.resize(cv2.GaussianBlur(sh, (0, 0), 1.2), (w, h), interpolation=cv2.INTER_LINEAR)[..., None].astype(np.float32) / 255 * T["sha"]
        im = (im * (1 - m) + np.array(T["shadow"], np.float32) * m).astype(np.uint8)
    tr = d["trees"]; tr = tr[np.searchsorted(tr[:, 1], b[1]):np.searchsorted(tr[:, 1], b[3])] if lv >= 3 else tr[:0]
    tr = tr[(tr[:, 0] > b[0]) & (tr[:, 0] < b[2])]; ti = 0; tq = (tr - (ox, oy)) * s; r0 = 3.4 * s
    def tree(j):
        x, y = tq[j]; k = 0.8 + 0.4 * ((int(tr[j, 0] * 7) % 10) / 10); r = r0 * k; pt = lambda dx, dy: (int((x + dx * r) * 16), int((y + dy * r) * 16))
        cv2.circle(im, pt(0, -1.0), int(r * 16), T["tree"], -1, cv2.LINE_AA, 4); cv2.circle(im, pt(-0.25, -1.3), int(r * 10), T["tree2"], -1, cv2.LINE_AA, 4)
    for i in hit:
        rs = B.rings(i); hm = H_[i] / 10; low = B.hi[i, 1]
        while ti < len(tr) and tr[ti, 1] < low: tree(ti); ti += 1
        key = (int(B.lo[i, 0]) * 31 + int(B.lo[i, 1]) * 17); roof = T["tower"] if hm > 45 else T["roofs"][key % len(T["roofs"])]
        if flat and hm < 28: fill(im, rs, roof); continue
        dy = -min(hm, 170) * RISE * s; r = rs[0]; nx = np.roll(r, -1, 0) - r
        if np.sum(r[:, 0] * np.roll(r[:, 1], -1) - np.roll(r[:, 0], -1) * r[:, 1]) < 0: nx = -nx       # orientation -> outward normal test
        a, c = P(r), P(np.roll(r, -1, 0)); A2, C2 = a + (0, int(dy * 16)), c + (0, int(dy * 16))
        w1, w2 = _mix(roof, T["wall"]), _mix(roof, T["wall2"])
        for j in np.where(nx[:, 0] < 0)[0]:                                                             # walls that face the viewer
            cv2.fillConvexPoly(im, np.array([a[j], c[j], C2[j], A2[j]]), w1 if nx[j, 1] * 1 < 0 else w2, cv2.LINE_AA, 4)
        fill(im, rs, roof, dy)
        if lv >= 3: cv2.polylines(im, [P(q_, dy) for q_ in rs], True, _mix(roof, T["edge"]), max(1, int(0.7 * s)), cv2.LINE_AA, 4)
    while ti < len(tr): tree(ti); ti += 1
    im = cv2.resize(im, (TS, TS + up), interpolation=cv2.INTER_AREA)[:TS]
    return im if town else bake_labels(im, lv, ox, oy, T)

# ------------------------------------------------------------------ names printed on the map
def _txt(s, size, fill, halo, w="Bold", sp=0):
    f = font(MONT, size, w)
    if not sp: return text_layer(s, f, fill, max(2, size // 9), halo)
    ls = [text_layer(c, f, fill, max(2, size // 9), halo) if c != " " else None for c in s]
    # letter-spaced: draw on a common baseline
    x, pos = 0, []
    for c in s: pos.append(x); x += f.getlength(c) + sp
    im = Image.new("RGBA", (int(x) + 12, int(size * 1.6)), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    for c, px in zip(s, pos): dr.text((px + 6, size * 0.2), c, font=f, fill=fill, stroke_width=max(2, size // 9), stroke_fill=halo)
    return im

PLACENAMES = [("GRUNEWALD", 52.4760, 13.2300, 0, 2, 30, "hill"), ("TEGELER FORST", 52.6080, 13.2700, 0, 1, 26, "hill"), ("TIERGARTEN", 52.5135, 13.3560, 0, 3, 22, "hill"), ("TEMPELHOFER FELD", 52.4730, 13.4020, 0, 3, 20, "hill"),
              ("TREPTOWER PARK", 52.4880, 13.4700, 1, 3, 20, "hill"), ("HASENHEIDE", 52.4825, 13.4150, 2, 3, 24, "hill"), ("VOLKSPARK FRIEDRICHSHAIN", 52.5278, 13.4350, 2, 3, 20, "hill"), ("MAUERPARK", 52.5430, 13.4025, 2, 4, 22, "hill"),
              ("GÖRLITZER PARK", 52.4968, 13.4370, 2, 4, 22, "hill"), ("WUHLHEIDE", 52.4590, 13.5500, 0, 2, 24, "hill"), ("WANNSEE", 52.4300, 13.1720, 0, 2, 24, "sea"), ("TEGELER SEE", 52.5780, 13.2520, 0, 2, 20, "sea"),
              ("MÜGGELSEE", 52.4360, 13.6480, 0, 2, 26, "sea"), ("HAVEL", 52.4740, 13.1930, 0, 2, 22, "sea"), ("POTSDAM", 52.3980, 13.0600, 0, 1, 26, "town"), ("SCHÖNEFELD", 52.3850, 13.5100, 0, 1, 24, "town"),
              ("FALKENSEE", 52.5600, 13.0900, 0, 1, 22, "town"), ("HENNIGSDORF", 52.6370, 13.2050, 0, 1, 22, "town"), ("BERNAU", 52.6790, 13.5870, 0, 1, 22, "town"), ("TELTOW", 52.4020, 13.2700, 0, 1, 22, "town"),
              ("ORANIENBURG", 52.7540, 13.2420, 0, 1, 22, "town"), ("KÖNIGS WUSTERHAUSEN", 52.2970, 13.6270, 0, 1, 20, "town"), ("STRAUSBERG", 52.5800, 13.8850, 0, 1, 22, "town"), ("LUDWIGSFELDE", 52.3020, 13.2580, 0, 1, 22, "town"),
              ("ERKNER", 52.4240, 13.7530, 0, 1, 22, "town"), ("NAUEN", 52.6060, 12.8770, 0, 1, 22, "town"), ("HOPPEGARTEN", 52.5170, 13.6720, 0, 1, 20, "town"), ("BLANKENFELDE", 52.3370, 13.4000, 0, 1, 20, "town"),
              ("HOHEN NEUENDORF", 52.6720, 13.2840, 0, 1, 20, "town"), ("WERDER", 52.3780, 12.9350, 0, 1, 22, "town"), ("ZOSSEN", 52.2170, 13.4490, 0, 1, 22, "town"), ("RÜDERSDORF", 52.4720, 13.7850, 0, 1, 20, "town"),
              ("WANDLITZ", 52.7420, 13.4580, 0, 1, 20, "town"), ("VELTEN", 52.6880, 13.1780, 0, 1, 20, "town"), ("GROSSBEEREN", 52.3570, 13.3080, 0, 1, 20, "town")]
FIRST = ("Mitte", "Kreuzberg", "Neukölln", "Friedrichshain", "Prenzlauer Berg", "Charlottenburg", "Schöneberg", "Wedding", "Moabit", "Spandau", "Pankow", "Lichtenberg", "Steglitz", "Köpenick", "Wilmersdorf", "Marzahn", "Tempelhof",
         "Zehlendorf", "Dahlem", "Reinickendorf", "Tegel", "Weißensee", "Treptow", "Alt-Treptow", "Gesundbrunnen", "Rudow", "Britz", "Hellersdorf")

@functools.lru_cache(8)
def labels(lv):
    """Names for one level: [(text layer builder args, centre u, v, angle, half size in px)], free of overlaps."""
    from shapely.geometry import Polygon
    from shapely.ops import polylabel, unary_union
    d, out, used = data(), [], []
    def add(s, u, v, size, kind, ang=0.0, sp=0):
        f = font(MONT, size, "Black"); w = f.getlength(s) + sp * len(s) + 14; h = size * 1.3; c, k = abs(math.cos(ang)), abs(math.sin(ang))
        x, y = u * LV[lv], v * LV[lv]; bw, bh = (w * c + h * k) / 2, (w * k + h * c) / 2; r = (x - bw, y - bh, x + bw, y + bh)
        if any(r[0] < q[2] and r[2] > q[0] and r[1] < q[3] and r[3] > q[1] for q in used): return False
        used.append(r); out.append((s, size, kind, sp, u, v, ang, r)); return True
    from .landmarks import SITES
    for _, la, lo, px, m, smin in SITES.values():                          # keep the landmark stickers free of text
        if LV[lv] < smin: continue
        x, y = (q * LV[lv] for q in plane(la, lo)); hh = px * (1.05, 1.0, .75, .75, .9)[lv]; used.append((x - hh * .4, y - hh, x + hh * .4, y + 4))
    for s, la, lo, a, b, size, kind in PLACENAMES:
        if a <= lv <= b: add(s, *plane(la, lo), int(size * 1.35), kind, sp=size // 4 if kind == "sea" else size // 8)
    N = d["barri"]; polys = [Polygon(N.rings(i)[0]).buffer(0) for i in range(len(N.r))]
    if lv <= 3:                                                            # Berliners say Kreuzberg, not Friedrichshain-Kreuzberg: always the Ortsteil
        nm = [str(n) for n in d["barri_names"]]; big = [max((p for p, a in zip(polys, N.at) if a[0] == k), key=lambda q: q.area) for k in range(len(nm))]
        for k in sorted(range(len(nm)), key=lambda k: (FIRST.index(nm[k]) if nm[k] in FIRST else 99, -big[k].area)):
            if lv == 0 and nm[k] not in FIRST or nm[k] in ("Tiergarten", "Hansaviertel") and lv < 2: continue
            if nm[k] == "Mitte": p = _pt(*plane(52.5185, 13.3930))
            else: p = polylabel(big[k], 15)
            sz = (32, 34, 30, 38)[lv]; sz = sz if nm[k] in FIRST[:8] else int(sz * .84)
            if not add(nm[k].upper(), p.x, p.y, sz, "dist", sp=1): c = big[k].centroid; add(nm[k].upper(), c.x, c.y, int(sz * .9), "dist", sp=1)
    if lv >= 2:                                                            # street names along their straightest stretch
        from shapely.ops import linemerge
        from shapely.geometry import LineString, MultiLineString
        R = d["road"]; by = {}
        for i in np.where((R.at[:, 1] > 0) & (R.at[:, 0] <= (0, 0, 2, 4, 5)[lv]))[0]: by.setdefault(int(R.at[i, 1]), []).append(i)
        size = (0, 0, 18, 25, 32)[lv]; cand = []
        for nm, ix in by.items():
            s = str(d["road_names"][nm]); need = font(MONT, size, "Bold").getlength(s) / LV[lv] * 1.12
            m = linemerge(MultiLineString([R.rings(i)[0] for i in ix])) if len(ix) > 1 else LineString(R.rings(ix[0])[0]); rank = int(R.at[ix, 0].min())
            for g in getattr(m, "geoms", [m]):
                L = g.length; n = int(L // max(need * 1.0, 1))
                for q in range(n):
                    a, b = g.interpolate(q * need), g.interpolate((q + 1) * need)
                    if a.distance(b) > 0.985 * need: cand.append((rank, -L, s, (a.x + b.x) / 2, (a.y + b.y) / 2, math.atan2(b.y - a.y, b.x - a.x)))
        last = {}
        for rank, _, s, u, v, ang in sorted(cand, key=lambda c: c[:3]):
            if any(math.hypot(u - x, v - y) < (0, 0, 1500, 700, 380)[lv] for x, y in last.get(s, [])): continue
            ang = (ang + math.pi / 2) % math.pi - math.pi / 2
            if add(s, u, v, size, "street", ang): last.setdefault(s, []).append((u, v))
    return out
def _pt(x, y):
    from shapely.geometry import Point
    return Point(x, y)

def bake_labels(im, lv, ox, oy, T):
    x0, y0 = ox * LV[lv], oy * LV[lv]; pil = None; day = T is THEMES["day"]
    for s, size, kind, sp, u, v, ang, r in labels(lv):
        if r[2] < x0 or r[0] > x0 + TS or r[3] < y0 or r[1] > y0 + TS: continue
        pil = pil or Image.fromarray(im).convert("RGBA")
        col, halo, al = {"sea": (T["sealab"], T["sea"], .6), "hill": ((44, 96, 44) if day else (130, 190, 150), T["forest"], .9), "town": ((96, 40, 30) if day else (236, 238, 255), T["halo"] if day else (20, 24, 50), .92),
                         "dist": ((96, 40, 30) if day else (236, 238, 255), T["halo"] if day else (20, 24, 50), .92), "street": ((92, 84, 92) if day else (255, 224, 170), T["halo"] if day else (30, 30, 56), .95)}[kind]
        l = _txt(s, size, col, halo, "Black" if kind != "street" else "Bold", sp)
        if abs(ang) > .01: l = l.rotate(-math.degrees(ang), Image.BICUBIC, expand=True)
        l.putalpha(l.getchannel("A").point(lambda q: int(q * al)))
        X, Y = round(u * LV[lv] - x0 - l.width / 2), round(v * LV[lv] - y0 - l.height / 2); tmp = Image.new("RGBA", pil.size, (0, 0, 0, 0)); tmp.paste(l, (X, Y)); pil.alpha_composite(tmp)
    return np.asarray(pil.convert("RGB")).copy() if pil else im

@functools.lru_cache(1)
def _stamp():
    src = open(os.path.abspath(__file__), "rb").read().split(b"# ---- camera")[0]
    return hashlib.md5(src + str(os.path.getsize(DATA)).encode() + VERSION.encode()).hexdigest()[:10]

@functools.lru_cache(160)
def tile(lv, tx, ty, th):
    return cached(tile_file(lv, tx, ty, th), draw_tile, lv, tx, ty, th)
def tile_file(lv, tx, ty, th): return os.path.join(CACHE, "map", f"{th}-{_stamp()}", f"{lv}_{tx}_{ty}.png")
def cached(f, draw, *a):
    im = cv2.imread(f) if os.path.exists(f) else None
    if im is None:
        im = cv2.cvtColor(draw(*a), cv2.COLOR_RGB2BGR); os.makedirs(os.path.dirname(f), exist_ok=True)
        cv2.imwrite(f + f".{os.getpid()}.png", im, [cv2.IMWRITE_PNG_COMPRESSION, 1]); os.replace(f + f".{os.getpid()}.png", f)
    return im[:, :, ::-1].copy()

# ---- camera
class Cam:
    """Target (u, v) in plane metres, s = px per metre at the target. Slight perspective: the far end shrinks."""
    def __init__(c, u, v, s, fy=FY): c.u, c.v, c.s, c.fy = u, v, s, fy
    def xy(c, u, v):
        x, y = (np.asarray(u) - c.u) * c.s, (np.asarray(v) - c.v) * c.s; w = 1 - PERSP * y / 1000
        return FX + x / w, c.fy + y / w
    def scale_at(c, v): return c.s / (1 - PERSP * (v - c.v) * c.s / 1000)
    def inv(c, X, Y):
        a = (Y - c.fy) / 1000; y = 1000 * a / (1 + PERSP * a); w = 1 - PERSP * y / 1000
        return c.u + (X - FX) * w / c.s, c.v + y / c.s

def ground_view(c, lv, th, LV=LV, tile=tile):
    L = LV[lv]; cs = [c.inv(X, Y) for X in (0, W) for Y in (0, H)]
    x0, x1 = (int(math.floor(f(p[0] for p in cs) * L / TS)) for f in (min, max)); y0, y1 = (int(math.floor(f(p[1] for p in cs) * L / TS)) for f in (min, max))
    big = np.empty(((y1 - y0 + 1) * TS, (x1 - x0 + 1) * TS, 3), np.uint8)
    for ty in range(y0, y1 + 1):
        for tx in range(x0, x1 + 1): big[(ty - y0) * TS:(ty - y0 + 1) * TS, (tx - x0) * TS:(tx - x0 + 1) * TS] = tile(lv, tx, ty, th)
    dst = np.float32([(X, Y) for X in (0, W) for Y in (0, H)]); src = np.float32([(p[0] * L - x0 * TS, p[1] * L - y0 * TS) for p in cs])
    return cv2.warpPerspective(big, cv2.getPerspectiveTransform(src, dst), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def ground_img(c, th, LV=LV, tile=tile):
    f = math.log2(c.s / LV[0]); k = min(len(LV) - 1, max(0, math.ceil(f))); im = ground_view(c, k, th, LV, tile)
    if 0 < k and f < k - 0.72:                                                   # crossfade right after a level switch
        a = (f - (k - 1)) / 0.28; im = cv2.addWeighted(im, a, ground_view(c, k - 1, th, LV, tile), 1 - a, 0)
    return im

# ------------------------------------------------------------------ places
PLACES = {   # nicknames and spots people ask for (lat, lon). Anything else: python -m ber30.geodata find "<name>" (check the address!), or lat/lon in the pin
    "alexanderplatz": (52.5219, 13.4132), "alex": (52.5219, 13.4132), "fernsehturm": (52.52082, 13.40942), "brandenburger tor": (52.51628, 13.37770), "reichstag": (52.51862, 13.37620), "berliner dom": (52.51907, 13.40108),
    "museumsinsel": (52.5188, 13.3985), "humboldt forum": (52.51723, 13.40200), "rotes rathaus": (52.51859, 13.40838), "weltzeituhr": (52.52115, 13.41330), "gendarmenmarkt": (52.5136, 13.3925), "checkpoint charlie": (52.50746, 13.39040),
    "potsdamer platz": (52.5096, 13.3759), "philharmonie": (52.50999, 13.36970), "hauptbahnhof": (52.52510, 13.36940), "siegessäule": (52.51451, 13.35011), "bellevue": (52.5175, 13.3533), "tiergarten": (52.5145, 13.3561),
    "breitscheidplatz": (52.5050, 13.3360), "gedächtniskirche": (52.50492, 13.33520), "zoo": (52.50562, 13.33976), "kurfürstendamm": (52.5037, 13.3310), "kudamm": (52.5037, 13.3310), "kadewe": (52.50160, 13.34120),
    "schloss charlottenburg": (52.52090, 13.29560), "funkturm": (52.50502, 13.27814), "olympiastadion": (52.51473, 13.23950), "teufelsberg": (52.49730, 13.24110), "drachenberg": (52.50278, 13.24806),
    "tempelhofer feld": (52.4730, 13.4030), "hasenheide": (52.4830, 13.4150), "görlitzer park": (52.49660, 13.43700), "mauerpark": (52.54327, 13.40203), "viktoriapark": (52.48817, 13.38100), "treptower park": (52.4885, 13.4700), "wannsee": (52.4210, 13.1790),
    "east side gallery": (52.50503, 13.43969), "oberbaumbrücke": (52.50190, 13.44560), "molecule man": (52.49690, 13.45880), "warschauer straße": (52.5058, 13.4497), "raw": (52.50776, 13.45400), "uber arena": (52.50631, 13.44373), "ostkreuz": (52.5030, 13.4690),
    "kottbusser tor": (52.4991, 13.4180), "kotti": (52.4991, 13.4180), "markthalle neun": (52.50217, 13.43149), "hermannplatz": (52.4870, 13.4247), "boxhagener platz": (52.51090, 13.45950), "kulturbrauerei": (52.53916, 13.41370), "prater": (52.54007, 13.40991),
    "richardplatz": (52.4744, 13.4425), "stadtbad neukölln": (52.47918, 13.43982), "südkreuz": (52.4753, 13.3655), "ber": (52.3667, 13.5033), "ber airport": (52.3667, 13.5033), "bierpinsel": (52.46147, 13.32470),
    "berghain": (52.51110, 13.44300), "tresor": (52.51067, 13.41946), "kitkat": (52.51123, 13.41675), "sisyphos": (52.49314, 13.49142), "kater": (52.51193, 13.42535), "holzmarkt": (52.51151, 13.42639), "about blank": (52.50311, 13.46246), "renate": (52.49740, 13.46520),
    "so36": (52.50042, 13.42214), "yaam": (52.50921, 13.43069), "oxi": (52.50774, 13.47487), "void": (52.50749, 13.47647), "beate uwe": (52.51737, 13.41904), "urban spree": (52.50758, 13.45153), "alte münze": (52.51566, 13.40909), "arena": (52.49640, 13.45437),
    "curry 36": (52.49346, 13.38778), "konnopke": (52.54047, 13.41212), "zur letzten instanz": (52.51737, 13.41375), "gemello": (52.54354, 13.41909), "madame ngo": (52.50621, 13.31812),
}
ALIAS = {"tv tower": "fernsehturm", "brandenburg gate": "brandenburger tor", "victory column": "siegessäule", "berlin cathedral": "berliner dom", "kater blau": "kater", "tempelhof field": "tempelhofer feld", "görli": "görlitzer park", "hbf": "hauptbahnhof",
         "museum island": "museumsinsel", "charlottenburg palace": "schloss charlottenburg", "world clock": "weltzeituhr", "ku'damm": "kudamm"}

@functools.lru_cache(None)
def _alias(): return {norm(k): v for k, v in ALIAS.items()}

@functools.lru_cache(None)
def _places():
    d = data(); out = {norm(k): plane(*v) for k, v in PLACES.items()}
    for n, p in zip(d["station_names"], d["station"]): out.setdefault("metro " + norm(str(n)), tuple(p)); out.setdefault(norm(str(n)), tuple(p))
    return out

def locate(p):
    """Pin -> plane coordinates. p: {"lat","lon"} or {"place": known place | metro station | neighbourhood | district}"""
    if p.get("lat") is not None: return plane(p["lat"], p["lon"])
    k = norm(p.get("place", "")); k = norm(_alias().get(k, k))
    if k in _places(): return _places()[k]
    r = area(k)
    if r:
        g = max(r, key=lambda q: cv2.contourArea(q.astype(np.float32))); return tuple((g.min(0) + g.max(0)) / 2)
    raise ValueError(f"citymap: unknown place '{p.get('place')}'. Find its coordinates with: python -m ber30.geodata find \"{p.get('place')}\" and use lat/lon")

@functools.lru_cache(None)
def _areas():
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    d = data(); N = d["barri"]; P = [Polygon(N.rings(i)[0]).buffer(0) for i in range(len(N.r))]; out = {}
    def rings(ix):
        g = unary_union([P[i].buffer(6) for i in ix]).buffer(-6); return [np.asarray(q.exterior.coords) for q in getattr(g, "geoms", [g])]
    for k, n in enumerate(d["barri_names"]): out[norm(str(n))] = rings(np.where(N.at[:, 0] == k)[0])
    for k, n in enumerate(d["district_names"]): out["bezirk " + norm(str(n))] = r = rings(np.where(N.at[:, 1] == k)[0]); out.setdefault(norm(str(n)), r)
    out["berlin"] = rings(range(len(P))); return out

def area(name):
    """Outline of a neighbourhood (Ortsteil) or Bezirk, or None. "bezirk Mitte" style prefix forces the district."""
    A = _areas(); k = norm(name)
    return A.get(k)

# ------------------------------------------------------------------ walking route along real streets
@functools.lru_cache(16)
def street_path(a, b):
    """Shortest way on foot between two plane points: (points, metres). Falls back to a straight line."""
    import heapq
    R = data()["road"]; m = 450; bb = (min(a[0], b[0]) - m, min(a[1], b[1]) - m, max(a[0], b[0]) + m, max(a[1], b[1]) + m); adj = {}
    dist = lambda p, q: math.hypot(p[0] - q[0], (p[1] - q[1]) / TILT); near = lambda p: min(adj, key=lambda n: dist(n, p))
    for i in R.hit(bb):
        if R.at[i, 0] == 0: continue
        r = [(round(float(x) * 2) / 2, round(float(y) * 2) / 2) for x, y in R.rings(i)[0]]; k = 1.0 if R.at[i, 0] in (3, 4, 5) else 1.12
        for p, q in zip(r, r[1:]):
            w = dist(p, q) * k; adj.setdefault(p, []).append((q, w)); adj.setdefault(q, []).append((p, w))
    line = ([a, b], dist(a, b))
    if not adj: return line
    s, t = near(a), near(b); D, prev, h = {s: 0}, {}, [(dist(s, t), 0, s)]
    while h:
        _, d, u = heapq.heappop(h)
        if u == t: break
        if d > D[u]: continue
        for v, w in adj[u]:
            if d + w < D.get(v, 1e12): D[v] = d + w; prev[v] = u; heapq.heappush(h, (d + w + dist(v, t), d + w, v))
    if t not in D: return line
    o = [t]
    while o[-1] in prev: o.append(prev[o[-1]])
    o = [a] + o[::-1] + [b]; return o, sum(dist(p, q) for p, q in zip(o, o[1:]))

LINE = {"RING": "S41", "RINGBAHN": "S41", "S42": "S41"}
# ------------------------------------------------------------------ choreography
COL = {"red": RED, "yellow": YEL, "green": (24, 166, 92), "blue": (36, 104, 220), "orange": (245, 130, 32), "purple": (132, 66, 190), "pink": (236, 72, 153), "teal": (14, 150, 160), "navy": NAVY}
def colour(c, default=RED): return tuple(c) if isinstance(c, (list, tuple)) else COL.get(c, default)
SAFE = (90, 440, 970, 1100)                                          # where pins and their labels may sit
CITY = (52.5060, 13.3920, 0.068)                                     # the opening view: everything inside the Ring

def _smooth(x): x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10)

def _fly(a, b, f):
    """Zoom-and-pan like a plane: (u, v, s) at progress f (van Wijk & Nuij, smooth and efficient)."""
    (u0, v0, s0), (u1, v1, s1) = a, b; w0, w1 = 1000 / s0, 1000 / s1; d = math.hypot(u1 - u0, v1 - v0); rho = 1.25
    if d < 1: k = math.exp(math.log(w1 / w0) * f); return u0 + (u1 - u0) * f, v0 + (v1 - v0) * f, 1000 / (w0 * k)
    b0 = (w1 * w1 - w0 * w0 + rho ** 4 * d * d) / (2 * w0 * rho ** 2 * d); b1 = (w1 * w1 - w0 * w0 - rho ** 4 * d * d) / (2 * w1 * rho ** 2 * d)
    r0, r1 = math.log(-b0 + math.sqrt(b0 * b0 + 1)), math.log(-b1 + math.sqrt(b1 * b1 + 1)); S = (r1 - r0) / rho; q = f * S
    w = w0 * math.cosh(r0) / math.cosh(rho * q + r0); u = w0 / rho ** 2 * (math.cosh(r0) * math.tanh(rho * q + r0) - math.sinh(r0)) / d
    return u0 + (u1 - u0) * u, v0 + (v1 - v0) * u, 1000 / w

def _settle(s):
    """A resting zoom that is not in the middle of a crossfade between two detail levels."""
    k = max(0, math.ceil(math.log2(s / LV[0]))); return LV[k - 1] * 0.93 if 0 < k < len(LV) and LV[k - 1] * 0.94 < s < LV[k - 1] * 1.23 and k > 1 else s

def _fit(pts, head, foot, lo=0.034, hi=0.85, settle=_settle, SAFE=SAFE):
    """Camera that shows all plane points inside SAFE. head / foot: px needed above / below each point (pin, landmark, label)."""
    p, head, foot = np.array(pts, float), np.array(head, float), np.array(foot, float); c = (p.min(0) + p.max(0)) / 2; best = None
    for s in np.geomspace(hi, lo, 60):
        cam = Cam(c[0], c[1], settle(s))
        for _ in range(5):                                            # recentre (perspective shifts the middle)
            x, y = cam.xy(p[:, 0], p[:, 1]); cam.u += ((x.min() + x.max()) / 2 - (SAFE[0] + SAFE[2]) / 2) / cam.s; cam.v += (((y - head).min() + (y + foot).max()) / 2 - (SAFE[1] + SAFE[3]) / 2) / cam.s
        x, y = cam.xy(p[:, 0], p[:, 1]); best = (cam.u, cam.v, cam.s)
        if x.min() >= SAFE[0] + 60 and x.max() <= SAFE[2] - 60 and (y - head).min() >= SAFE[1] - 4 and (y + foot).max() <= SAFE[3] + 4: break
    return best

def _shape(a):
    """Rings of a lit area: "poly" [[lat, lon], ...], "streets" (stretches [[lat, lon], [lat, lon]] that follow the real street, "half" m wide each side), else the Ortsteil / district "name"."""
    if a.get("poly"): return [np.array([plane(*q) for q in a["poly"]], float)]
    if a.get("streets"):
        from shapely.geometry import LineString
        from shapely.ops import unary_union
        g = unary_union([LineString(street_path(plane(*p), plane(*q))[0]).buffer(a.get("half", 24)) for st in a["streets"] for p, q in zip(st, st[1:])])
        return [np.array(p.exterior.coords, float) for p in getattr(g, "geoms", [g])]
    return area(a["name"])

@functools.lru_cache(32)
def _plan(key, dur, first):
    """Everything about a scene that does not change from frame to frame: camera stops, pin times, routes."""
    v = json.loads(key); pins = v.get("pins") or []; P = [locate(p) for p in pins]; n = len(pins)
    from .landmarks import SITES
    site = [min(((math.dist(q, plane(la, lo)), k) for k, (_, la, lo, *_r) in SITES.items()), default=(1e9, None)) for q in P]
    site = [k if dd < 130 and v.get("landmarks", True) else None for dd, k in site]
    areas = [dict(a, rings=_shape(a)) for a in (v.get("areas") or [])]
    for a in areas:
        if not a["rings"]: raise ValueError(f"citymap: unknown neighbourhood or district '{a.get('name')}'")
    d = data(); lines = []
    for l in v.get("lines") or []:
        l = l if isinstance(l, dict) else {"name": l}
        for i, nm in enumerate(d["metro_names"]):
            if str(nm) == LINE.get(l["name"].upper(), l["name"].upper()): lines.append((i, l, d["metro"].rings(i)[0])); break
        else: raise ValueError(f"citymap: unknown line '{l['name']}'. Known: {', '.join(map(str, d['metro_names']))}")
    view = v.get("view") or ("fly" if n == 1 else "all"); z = 1000.0 / v.get("width", 1100); z = min(1.44, max(0.055, z))
    pts = list(P) + [q for a in areas for r in a["rings"] for q in (r.min(0), r.max(0), (r[:, 0].min(), r[:, 1].max()), (r[:, 0].max(), r[:, 1].min()))]
    if not P and not areas: pts += [q for _, _, r in lines for q in r[::6]]
    city = (*plane(*CITY[:2]), CITY[2]); fr = v.get("from", "city" if view in ("fly", "tour") else "near")
    route = None
    if v.get("route") and n > 1:
        seg = [street_path(a, b) for a, b in zip(P, P[1:])] if v["route"] == "walk" else [([a, b], 0) for a, b in zip(P, P[1:])]
        q = np.array([p for s in seg for p in s[0]]); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]); ends = np.cumsum([0] + [float(np.hypot(*np.diff(np.array(s[0]), axis=0).T).sum()) for s in seg]); route = (q, L, ends, sum(s[1] for s in seg))
        if v["route"] == "walk": pts += list(q[::5])
    paths = []
    for a in v.get("paths") or []:                                      # marches, closures: exact way through "via" points, along real streets
        w = [plane(*q) for q in a["via"]]; q = np.array([p for x, y in zip(w, w[1:]) for p in street_path(x, y)[0]]); q = q[np.r_[True, np.hypot(*np.diff(q, axis=0).T) > .01]]
        paths.append((a, q, np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]))); pts += list(q[::4]) if a.get("fit", True) else []
    zi = lambda i: min(1.44, max(0.055, 1000.0 / pins[i]["width"])) if pins[i].get("width") else z   # pin "width": its own zoom in a tour
    low = lambda i: (P[i][0], P[i][1] - (190 / zi(i) if site[i] else 0), zi(i))          # a landmark needs room above: aim higher
    k0 = _k0(v, n); head = [215 * k0 + (95 if q else 0) for q in site] + [0] * (len(pts) - n); foot = [(120 if p.get("sub") else 80) if p.get("label") else 10 for p in pins] + [60 if areas else 0] * (len(pts) - n)
    if view == "tour" and n > 1: stops = [low(i) for i in range(n)]
    elif view == "city": stops = [city]
    elif n == 1 and not areas: stops = [low(0)]
    elif pts: stops = [_fit(pts, head, foot, hi=max(z, .2))]
    else: stops = [city]
    start = city if fr == "city" else None
    if isinstance(fr, dict) or (isinstance(fr, str) and fr not in ("city", "near", "none")): start = (*locate(fr if isinstance(fr, dict) else {"place": fr}), z)
    if fr == "near": start = (stops[0][0], stops[0][1], stops[0][2] * 0.80)
    if v.get("from_cam"): start = tuple(v["from_cam"])                 # one-shot reels: go on from where the last scene's camera stopped
    if start is None: start = stops[0]
    keys = []; t = 0.0 if first else 0.15                              # camera keys: (t0, t1, from, to)
    if v.get("shots"):                                                 # free camera: [{"at": 0, "secs": 2, "fit": [places] | "place": .., "width": m}]
        prev = start; at = [0.6 + .5 * i for i in range(n)]
        for q in v["shots"]:
            if q.get("fit"): w = [locate(x if isinstance(x, dict) else {"place": x}) for x in q["fit"]]; to = _fit(w, [q.get("head", 60)] * len(w), [q.get("foot", 60)] * len(w), hi=1.4)
            else: to = (*locate(q), 1000.0 / q["width"])
            keys.append((q.get("at", 0.0), q.get("at", 0.0) + max(.01, q.get("secs", 2.0)), prev, to)); prev = to
        if first and not v.get("from_cam") and keys[0][0] <= 0 and "from" not in v: keys[0] = (*keys[0][:2], keys[0][3], keys[0][3])
    elif view == "tour" and n > 1:
        slot = (dur - t) / n; fly = v.get("fly", min(1.7, slot * 0.6))
        go = [p.get("go", t + i * slot) for i, p in enumerate(pins)]     # pin "go": second its flight starts (to land on the spoken name)
        for i, s in enumerate(stops): keys.append((go[i], go[i] + fly, start if i == 0 else stops[i - 1], s))
        at = [g + fly * 0.72 for g in go]
    else:
        fly = v.get("fly", min(2.3, dur * 0.5) if fr != "near" else min(1.2, dur * .35)); keys.append((t, t + fly, start, stops[0]))
        t1 = t + fly * (0.74 if fr != "near" else 0.35); left = max(0.3, dur - t1 - 0.9); at = [t1 + i * min(0.7, left / max(1, n)) for i in range(n)]
    if first and view != "tour": at = [-1.0] * n if fr in ("near", "none") else at
    at = [p.get("at", a) for p, a in zip(pins, at)]
    return dict(site=site, v=v, pins=pins, P=P, at=at, keys=keys, areas=areas, lines=lines, route=route, paths=paths, dur=dur)

def plan(v, dur, first=False):
    return _plan(json.dumps({k: x for k, x in v.items() if not k.startswith("_")}, sort_keys=True), round(dur, 3), first)

def pin_times(v, dur, first=False): return [t for t in plan(v, dur, first)["at"] if t > 0]

def camera(pl, lt):
    ks = pl["keys"]; k = [q for q in ks if q[0] <= lt] or ks[:1]; t0, t1, a, b = k[-1]
    u, v, s = _fly(a, b, _smooth((lt - t0) / max(0.01, t1 - t0)))
    return Cam(u, v, s * (1 + min(0.06, 0.012 * max(0.0, lt - t0))), fy=pl["v"].get("fy", FY))             # never quite still: slow push-in

# ------------------------------------------------------------------ overlays
def blit(im, spr, ax, ay, x, y, k=1.0, rot=0.0, alpha=1.0):
    """Paste a premultiplied RGBA float sprite with subpixel accuracy: sprite point (ax, ay) lands on screen (x, y)."""
    if k <= 0.02 or alpha <= 0.01: return
    c, s = math.cos(rot) * k, math.sin(rot) * k; h, w = spr.shape[:2]; xs = [c * (X - ax) - s * (Y - ay) + x for X in (0, w) for Y in (0, h)]; ys = [s * (X - ax) + c * (Y - ay) + y for X in (0, w) for Y in (0, h)]
    x0, x1, y0, y1 = max(0, int(min(xs)) - 1), min(W, int(max(xs)) + 2), max(0, int(min(ys)) - 1), min(H, int(max(ys)) + 2)
    if x1 <= x0 or y1 <= y0: return
    M = np.float32([[c, -s, x - x0 - c * ax + s * ay], [s, c, y - y0 - s * ax - c * ay]])
    q = cv2.warpAffine(spr, M, (x1 - x0, y1 - y0), flags=cv2.INTER_AREA if k < .5 else cv2.INTER_LINEAR); r = im[y0:y1, x0:x1].astype(np.float32); a = q[..., 3:] * alpha
    im[y0:y1, x0:x1] = np.clip(r * (1 - a) + q[..., :3] * alpha, 0, 255).astype(np.uint8)

def _pm(pil):
    a = np.asarray(pil.convert("RGBA")).astype(np.float32); a[..., 3] /= 255; a[..., :3] *= a[..., 3:]; return a

@functools.lru_cache(None)
def _site(key, k):
    from .landmarks import sprite
    s = sprite(key); return _pm(s.resize((s.width * k // 4, s.height * k // 4), Image.LANCZOS))

@functools.lru_cache(None)
def _pin(col, icon, num):
    """Drop pin: coloured teardrop, white disc with an icon, a number or a dot. Tip at (90, 226)."""
    k = 3; im = Image.new("RGBA", (180 * k, 236 * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); X = lambda *a: [v * k for v in a]
    def drop(r, tip, c):
        a = [math.radians(q) for q in range(152, 389, 4)]; d.polygon([(90 * k + r * k * math.cos(q), 86 * k + r * k * math.sin(q)) for q in a] + [(90 * k, tip * k)], fill=c)
    drop(80, 230, WHITE + (255,)); drop(71, 215, tuple(col) + (255,)); d.ellipse(X(41, 37, 139, 135), fill=WHITE + (255,))
    im = im.resize((180, 236), Image.LANCZOS)
    if icon:
        from . import icons
        ic = icons.ICONS[icon](240, tuple(col)).resize((84, 84), Image.LANCZOS); im.alpha_composite(ic, (48, 44))
    elif num: l = text_layer(str(num), font(ANTON, 66), tuple(col)); im.alpha_composite(l, (90 - l.width // 2, 86 - l.height // 2))
    else: ImageDraw.Draw(im).ellipse((66, 62, 114, 110), fill=tuple(col) + (255,))
    return _pm(im)

@functools.lru_cache(None)
def _tag(label, sub, col, size, more=()):
    """White label card with an optional second line in the pin colour. more: further (label, sub) pairs on the same card."""
    if more:
        c = [_tag(l, s, col, size) for l, s in ((label, sub),) + more]; m = 14; w = max(q.shape[1] for q in c); body = [q[m + 8:q.shape[0] - m - 14] for q in c]
        im = Image.new("RGBA", (w, sum(q.shape[0] for q in body) + 2 * m + 22), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((m, m + 6, w - m, im.height - m), 24, fill=(13, 18, 34, 110))
        im = im.filter(ImageFilter.GaussianBlur(5)); d = ImageDraw.Draw(im); d.rounded_rectangle((m, m, w - m, im.height - m - 6), 24, fill=WHITE + (255,)); y = m + 8
        for i, (l, s) in enumerate(((label, sub),) + more):
            a, b = _tag_lines(l, s, col, size); im.alpha_composite(a, ((w - a.width) // 2, y + 9))
            if b: im.alpha_composite(b, ((w - b.width) // 2, y + 21 + a.height))
            y += body[i].shape[0]
        return _pm(im)
    a, b = _tag_lines(label, sub, col, size)
    w = max(a.width, b.width if b else 0) + 48; h = a.height + (b.height + 12 if b else 0) + 34; m = 14; im = Image.new("RGBA", (w + 2 * m, h + 2 * m + 6), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((m, m + 6, m + w, m + h + 6), 24, fill=(13, 18, 34, 110)); im = im.filter(ImageFilter.GaussianBlur(5)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((m, m, m + w, m + h), 24, fill=WHITE + (255,)); im.alpha_composite(a, (m + (w - a.width) // 2, m + 17))
    if b: im.alpha_composite(b, (m + (w - b.width) // 2, m + 17 + a.height + 12))
    return _pm(im)

def _tag_lines(label, sub, col, size):
    return text_layer(label, fit_font(label, MONT, size, 560, "Black", 26), NAVY), text_layer(sub, fit_font(sub, ANTON, int(size * 1.25), 560, None, 30), tuple(col)) if sub else None

def _pin_tag(p, v, n):
    """The label card of one pin. "more": [["Renate", "60 h"]] adds a neighbour that shares the pin."""
    return _tag(p["label"], p.get("sub"), colour(p.get("color"), colour(v.get("color"), RED)), 44 if n <= 2 else 38 if n <= 4 else 32, tuple(tuple(q) for q in p.get("more", ())))

def _near(p, m=2500):
    """Cut a line into the pieces near the screen: far points overflow OpenCV's fixed-point numbers and draw stray diagonals."""
    ok = (p[0] > -m) & (p[0] < W + m) & (p[1] > -m) & (p[1] < H + m)
    if ok.all(): return [p]
    ix = np.where(ok)[0]; return [p[:, g] for g in np.split(ix, np.where(np.diff(ix) > 1)[0] + 1) if len(g) > 1] if len(ix) else []

def _poly(im, pts, col, wd, closed=False, alpha=1.0):
    if not closed: pts = [g for p in pts for g in _near(np.asarray(p))]
    q = [np.round(np.stack(p, 1) * 16).astype(np.int32) for p in pts]
    if alpha >= .99: cv2.polylines(im, q, closed, col, max(1, int(round(wd))), cv2.LINE_AA, 4); return im
    o = im.copy(); cv2.polylines(o, q, closed, col, max(1, int(round(wd))), cv2.LINE_AA, 4); return cv2.addWeighted(o, alpha, im, 1 - alpha, 0)

def _dense(r, step=60.0):
    n = np.maximum(1, (np.hypot(*np.diff(r, axis=0).T) / step).astype(int)); return np.concatenate([np.linspace(a, b, k, endpoint=False) for a, b, k in zip(r[:-1], r[1:], n)] + [r[-1:]])

def _part(q, L, l):
    """First l metres of a polyline."""
    i = int(np.searchsorted(L, l)); i = min(max(i, 1), len(q) - 1); f = clamp((l - L[i - 1]) / max(1e-6, L[i] - L[i - 1])); return np.vstack([q[:i], q[i - 1] + (q[i] - q[i - 1]) * f])

def _hero(pl, k):
    """Height in px of a landmark that carries a pin: grows as the camera lands."""
    return (300 if len(pl["pins"]) == 1 or pl["v"].get("view") == "tour" else 130) * clamp(0.35 + 0.65 * math.log2(max(k, .1) / .1) / 2.2, .35 if len(pl["pins"]) == 1 or pl["v"].get("view") == "tour" else .9, 1)
def _top(key):
    """Share of the sticker height that is really drawn (some landmarks are low)."""
    from .landmarks import sprite
    s = sprite(key); return (s.height - 16 - s.getbbox()[1]) / 520

def _areas_on(im, pl, c, lt, first):
    """Chosen neighbourhoods (or comarques) light up, everything else steps back."""
    v = pl["v"]
    t0 = v.get("areas_at", 0.0 if first else 0.5 * pl["keys"][0][1]); fade = 1.0 if first else ease_out(prog(lt, t0, 0.5)); m = np.zeros((H, W), np.uint8); outl = []
    for i, a in enumerate(pl["areas"]):
        f = 1.0 if first else ease_out(prog(lt, a.get("at", t0 + 0.25 * i), 0.45)); a["_f"] = f; rs = [np.stack(c.xy(*_dense(r).T), 1) for r in a["rings"]]; a["_s"] = rs
        k = np.zeros((H, W), np.uint8); cv2.fillPoly(k, [np.round(r * 16).astype(np.int32) for r in rs], 255, cv2.LINE_AA, 4); m = np.maximum(m, k)
        g = (k.astype(np.float32) / 255 * f * a.get("tint", 0.38))[..., None]; im = (im * (1 - g) + np.array(colour(a.get("color")), np.float32) * g).astype(np.uint8)
    g = ((255 - m).astype(np.float32) / 255 * 0.5 * fade)[..., None]; im = (im * (1 - g) + np.array((16, 24, 60), np.float32) * g).astype(np.uint8)
    for a in pl["areas"]:
        q = [np.round(r * 16).astype(np.int32) for r in a["_s"]]
        for wd, cc in ((16, WHITE), (8, colour(a.get("color")))):
            o = im.copy(); cv2.polylines(o, q, True, cc, wd, cv2.LINE_AA, 4); im = cv2.addWeighted(o, a["_f"], im, 1 - a["_f"], 0) if a["_f"] < 1 else o
    return im

def _ripples(im, pl, c, lt, k0):
    """Rings on the ground around each pin."""
    v = pl["v"]
    for p, q_, at in zip(pl["pins"], pl["P"], pl["at"]):
        t = lt - max(0, at) - 0.3; x, y = (float(z) for z in c.xy(*q_))
        if t <= 0 or not (-200 < x < W + 200 and -100 < y < H + 100): continue
        for j in range(2):
            ph = (t / 1.5 + j * 0.5) % 1.0; r = (26 + 95 * ph) * 16 * k0; o = im.copy()
            cv2.ellipse(o, (int(x * 16), int(y * 16)), (int(r), int(r * TILT)), 0, 0, 360, colour(p.get("color"), colour(v.get("color"), RED)), 7, cv2.LINE_AA, 4); cv2.addWeighted(o, 0.8 * (1 - ph), im, 1 - 0.8 * (1 - ph), 0, im)

def _route_on(im, pl, c, lt, dur):
    """Route with a running head."""
    v = pl["v"]
    q, L, ends, _ = pl["route"]; n = len(pl["at"]); t = [a if a > -1 else 0.2 + 0.7 * i for i, a in enumerate(pl["at"])]; l = 0.0
    for i in range(n - 1): l = ends[i] + (ends[i + 1] - ends[i]) * _smooth(prog(lt, t[i] + 0.25, max(0.5, t[i + 1] - t[i] - 0.1))) if lt > t[i] + 0.25 else l
    if v.get("route") == "walk" and n == 2: l = ends[1] * _smooth(prog(lt, t[0] + 0.3, max(0.8, min(2.6, dur - t[0] - 1.0)))); t[1] = t[0] + 0.3
    if l > 1:
        p = c.xy(*_dense(_part(q, L, l), 25).T); col = colour(v.get("route_color"), (36, 104, 220)); _poly(im, [p], WHITE, 24); _poly(im, [p], col, 14); x, y = float(p[0][-1]), float(p[1][-1])
        if l < L[-1] - 2: cv2.circle(im, (int(x * 16), int(y * 16)), 17 * 16, WHITE, -1, cv2.LINE_AA, 4); cv2.circle(im, (int(x * 16), int(y * 16)), 11 * 16, col, -1, cv2.LINE_AA, 4)

def _paths_on(im, pl, c, lt):
    """"paths": coloured ways that draw themselves from "at" during "secs", with an arrow at the head ("faded": already there, thin)."""
    for a, q, L in pl["paths"]:
        f = 1.0 if a.get("at", .5) <= -1 else _smooth(prog(lt, a.get("at", .5), a.get("secs", 2.4)))
        if f <= .002: continue
        p = np.stack(c.xy(*_dense(_part(q, L, L[-1] * f), 20).T), 1); col = colour(a.get("color")); k = .55 if a.get("faded") else 1.0
        _poly(im, [p.T], WHITE, 26 * k, alpha=.5 if a.get("faded") else 1); _poly(im, [p.T], col, 16 * k, alpha=.6 if a.get("faded") else 1)
        if a.get("faded"): continue
        b = p[-1]; j = np.where(np.hypot(*(p - b).T) > 26)[0]; d = b - p[j[-1]] if len(j) else np.array([1.0, 0]); d = d / max(1e-6, np.hypot(*d)); n = np.array([-d[1], d[0]])
        for g, cc in ((1.35, WHITE), (1.0, col)): cv2.fillPoly(im, [np.round(np.array([b + d * 34 * g, b - d * 14 * g + n * 30 * g, b - d * 14 * g - n * 30 * g]) * 16).astype(np.int32)], cc, cv2.LINE_AA, 4)

def _sky(im, T, s, dim):
    """Sky haze on top, darker foot for the subtitles."""
    yy = np.arange(H, dtype=np.float32)[:, None, None]; far = clamp(1 - math.log2(max(s, .09) / .09) / 2.2)
    hz = np.clip((520 - yy) / 520, 0, 1) ** 1.3 * 0.75 * far; im = im * (1 - hz) + np.array(T["haze"], np.float32) * hz
    dk = np.clip((330 - yy) / 330, 0, 1) * 0.42 + np.clip((yy - 1330) / 420, 0, 1) * 0.42; dk = np.maximum(dk, dim); return (im * (1 - dk) + np.array(NAVY, np.float32) * dk).astype(np.uint8)

def frame(v, lt, dur, first=False, dim=0.0):
    """One full-screen frame of the map (PIL RGB)."""
    pl = plan(v, dur, first); th = v.get("theme", "day"); T = THEMES[th]; c = camera(pl, lt); im = ground_img(c, th); s = c.s
    show = lambda at, d=0.45: 1.0 if at <= -1 else prog(lt, at, d)
    if pl["areas"]: im = _areas_on(im, pl, c, lt, first)
    # metro lines, drawn station by station
    if pl["lines"]:
        g = v.get("fade", 0.22); im = cv2.addWeighted(im, 1 - g, np.full_like(im, 255 if th == "day" else 20), g, 0); d = data(); t0 = v.get("lines_at", 0.0 if first else 0.3)
        for i, o, r in pl["lines"]:
            col = tuple(int(x) for x in d["metro_col"][i]); r = _dense(r, 80); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(r, axis=0).T))]); f = 1.0 if first else _smooth(prog(lt, t0, min(2.4, dur * 0.55)))
            if v.get("drawn") or o.get("drawn"): f = 1.0
            if f <= 0.001: continue
            q = c.xy(*_part(r, L, L[-1] * f).T); wd = max(11, min(26, 40 * s)); _poly(im, [q], WHITE, wd + 8); _poly(im, [q], col, wd)
            ix = np.where(d["station_line"] == i)[0]; shut = [norm(x) for x in (o.get("closed") or [])]
            for j in ix:
                p = d["station"][j]
                if L[np.argmin(np.hypot(*(r - p).T))] > L[-1] * f: continue
                x, y = (float(z) for z in c.xy(*p))
                if not (-300 < x < W + 300 and -300 < y < H + 300): continue
                R_ = wd * 0.62; bad = norm(str(d["station_names"][j])) in shut; pt = (int(x * 16), int(y * 16)); cv2.circle(im, pt, int((R_ + (7 if bad else 0)) * 16), WHITE, -1, cv2.LINE_AA, 4); cv2.circle(im, pt, int((R_ + (7 if bad else 0)) * 16), RED if bad else NAVY, 5 if bad else 3, cv2.LINE_AA, 4)
                if bad: k = R_ * .6; [cv2.line(im, (int((x - k) * 16), int((y - e * k) * 16)), (int((x + k) * 16), int((y + e * k) * 16)), RED, 5, cv2.LINE_AA, 4) for e in (1, -1)]
        for cu in v.get("cuts") or []: _cut_on(im, pl, c, lt, cu)
    for a in v.get("rails") or []: _rail_on(im, c, lt, a)
    _ripples(im, pl, c, lt, _k0(v, len(pl["pins"])))
    # landmarks: big stickers over the city, true size in the street
    if v.get("landmarks", True):
        from .landmarks import SITES
        fl = [];
        for key, (_, la, lo, px, m, smin) in SITES.items():
            u, w_ = plane(la, lo); x, y = c.xy(u, w_)
            if not (-150 < x < W + 150 and 150 < y < H + 200): continue
            k = c.scale_at(w_); hh = max(px * (0.62 + 0.38 * clamp(math.log2(max(k, .09) / .1) / 2)), min(m * k * 0.9, 520)); vis = 1.0 if smin == 0 else ease_out(prog(k, smin, 0.08))
            if key in pl["site"]: hh = max(hh, _hero(pl, k)); vis = 1.0
            fl.append((float(y), key, float(x), hh, vis))
        for y, key, x, hh, vis in sorted(fl):
            q = 1 if hh < 150 else 2 if hh < 330 else 4; sp = _site(key, q); f = hh / (260.0 * q / 2); blit(im, sp, sp.shape[1] / 2, sp.shape[0] - 16 * q / 4, x, y, f, alpha=vis * (1 - 0.45 * bool(pl["lines"] or pl["areas"])))
    if pl["route"]: _route_on(im, pl, c, lt, dur)
    if pl["paths"]: _paths_on(im, pl, c, lt)
    im = _sky(im, T, s, dim)
    _pins(im, pl, c, lt, first); return Image.fromarray(im)

def line_part(name, a, b):
    """The stretch of a metro / S-Bahn line between two places (plane points, a -> b)."""
    d = data(); i = [str(q) for q in d["metro_names"]].index(name); r = _dense(d["metro"].rings(i)[0], 60); j, k = (int(np.argmin(np.hypot(*(r - np.array(locate(x if isinstance(x, dict) else {"place": x}))).T))) for x in (a, b))
    return r[j:k + 1] if j <= k else r[k:j + 1][::-1]

@functools.lru_cache(32)
def smooth_way(key):
    """A soft curve through places (regional railway and other ways that are not in the map data)."""
    P = np.array([locate(x if isinstance(x, dict) else {"place": x}) for x in json.loads(key)], float); P = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]); out = []
    for a, b, c_, d_ in zip(P, P[1:], P[2:], P[3:]):
        t = np.linspace(0, 1, 24, endpoint=False)[:, None]; out.append(.5 * (2 * b + (c_ - a) * t + (2 * a - 5 * b + 4 * c_ - d_) * t ** 2 + (3 * b - a - 3 * c_ + d_) * t ** 3))
    return np.concatenate(out + [P[-2:-1]])

def way(o): return smooth_way(json.dumps(o["via"])) if o.get("via") else line_part(o["line"], o["from"], o["to"])

def _cut_on(im, pl, c, lt, cu):
    """A closed stretch: the line goes grey and a red dashed band runs along it."""
    f = 1.0 if cu.get("at", 0) <= -1 else _smooth(prog(lt, cu.get("at", 0), cu.get("secs", 1.0)))
    if f <= .01: return
    r = way(cu); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(r, axis=0).T))]); p = np.stack(c.xy(*_dense(_part(r, L, L[-1] * f), 20).T), 1); wd = max(13, min(28, 44 * c.s))
    _poly(im, [p.T], WHITE, wd + 12); _poly(im, [p.T], (70, 74, 92), wd); l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); g = wd * 2.3; k = np.arange(0, l[-1], g)
    for a in k:
        q = np.array([[np.interp(a + e, l, p[:, j]) for j in (0, 1)] for e in np.linspace(0, g * .42, 4) if a + e <= l[-1]])
        if len(q) > 1: cv2.polylines(im, [np.round(q * 16).astype(np.int32)], False, (255, 70, 58), max(1, int(wd * .62)), cv2.LINE_AA, 4)

def _rail_on(im, c, lt, a):
    f = 1.0 if a.get("at", 0) <= -1 else _smooth(prog(lt, a.get("at", 0), a.get("secs", 1.6)))
    if f <= .01: return
    r = way(a); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(r, axis=0).T))]); p = np.stack(c.xy(*_dense(_part(r, L, L[-1] * f), 20).T), 1); wd = a.get("px", 18)
    _poly(im, [p.T], WHITE, wd + 12); _poly(im, [p.T], colour(a.get("color")), wd)
    for x in a.get("stops") or []:
        u = np.array(locate(x if isinstance(x, dict) else {"place": x})); j = int(np.argmin(np.hypot(*(r - u).T)))
        x_, y_ = (float(z) for z in c.xy(*r[j]))
        if L[j] <= L[-1] * f + 1 and -300 < x_ < W + 300 and -300 < y_ < H + 300: pt = (int(x_ * 16), int(y_ * 16)); cv2.circle(im, pt, int(wd * .95 * 16), WHITE, -1, cv2.LINE_AA, 4); cv2.circle(im, pt, int(wd * .95 * 16), NAVY, 4, cv2.LINE_AA, 4)

def _k0(v, n): return v.get("pin_size", 0.7 if v.get("route") else 0.92 if n <= 2 else 0.8 if n <= 4 else 0.68)

def _pins(im, pl, c, lt, first):
    v = pl["v"]; n = len(pl["pins"]); tour = v.get("view") == "tour" and n > 1; ks = pl["keys"]; k0 = _k0(v, n)
    lift = _lift(pl, c); xy = [tuple(float(q) for q in c.xy(*p)) for p in pl["P"]]; order = sorted(range(n), key=lambda i: xy[i][1]); final = Cam(*ks[-1][3], fy=v.get("fy", FY)) if not tour else None
    lay = _layout(pl, final, k0) if not tour else None
    for i in order:                                                     # pins, far ones first
        p, (x, y), at = pl["pins"][i], xy[i], pl["at"][i]; f = 1.0 if at <= -1 else prog(lt, at, 0.42); col = colour(p.get("color"), colour(v.get("color"), RED))
        if f <= 0 or not (-200 < x < W + 200 and -100 < y < H + 300): continue
        t = lt - max(0, at)
        if not pl["site"][i]: cv2.ellipse(im, (int(x), int(y)), (int(24 * k0), int(10 * k0)), 0, 0, 360, tuple(int(q * 0.45) for q in col), -1, cv2.LINE_AA)
        drop = (1 - f) ** 2 * 420; sq = 1 + 0.10 * math.exp(-max(0, t - .42) * 9) * math.sin(max(0, t - .42) * 26); sp = _pin(col, p.get("icon"), (i + 1) if v.get("numbers") else 0)
        blit(im, sp, 90, 226, x, y - drop - lift[i], k0 * sq, alpha=clamp(f * 4))
    for i in range(n):                                                  # labels on top of every pin
        p, (x, y), at = pl["pins"][i], xy[i], pl["at"][i]; f = 1.0 if at <= -1 else ease_back(prog(lt, at + 0.28, 0.32))
        if not p.get("label") or f <= 0: continue
        if tour: a = prog(abs(x - FX) + max(0, abs(y - 860) - 200), 420, 160); f *= 1 - a
        sp = _pin_tag(p, v, n); h, w = sp.shape[:2]; dx, dy = lay[i] if lay else p.get("label_at") or (0, h / 2 + 14)
        cx = min(max(x + dx, 24 + w / 2), 1056 - w / 2); blit(im, sp, w / 2, h / 2, cx, y + dy, f)
    for a in pl["areas"]:                                               # neighbourhood labels
        if a.get("label"):
            r = np.concatenate(a["_s"]); f = ease_back(clamp(a["_f"] * 1.0)); sp = _tag(a["label"], a.get("sub"), colour(a.get("color")), 40 if len(pl["areas"]) <= 3 else 30); h, w = sp.shape[:2]; o = a.get("offset", (0, 0))
            blit(im, sp, w / 2, h / 2, min(max((r[:, 0].min() + r[:, 0].max()) / 2 + o[0], 24 + w / 2), 1056 - w / 2), (r[:, 1].max() + h / 2 - 16 if r[:, 1].max() - r[:, 1].min() < 420 else (r[:, 1].min() + r[:, 1].max()) / 2) + o[1], f)

def _lift(pl, c):
    """How far each pin floats above the ground (over its landmark)."""
    out = []
    for p, k in zip(pl["P"], pl["site"]):
        if not k: out.append(0.0); continue
        from .landmarks import SITES
        g = c.scale_at(p[1])
        if "site_h" in pl: out.append(pl["site_h"](k, g) * _top(k) - 4); continue
        px, m = SITES[k][3:5]; out.append(max(px * (0.62 + 0.38 * clamp(math.log2(max(g, .09) / .1) / 2)), min(m * g * 0.9, 520), _hero(pl, g)) * _top(k) - 4)
    return out

def _layout(pl, cam, k0):
    """Label offsets for the settled view: no label covers a pin or another label."""
    if "_lay" in pl: return pl["_lay"]
    v, n = pl["v"], len(pl["pins"]); xy = [tuple(float(q) for q in cam.xy(*p)) for p in pl["P"]]; lift = _lift(pl, cam); heads = [(x - 66 * k0, y - 215 * k0 - l, x + 66 * k0, y + 6) for (x, y), l in zip(xy, lift)]; used, out = [], [None] * n
    low = v.get("fy", FY) - FY                                       # "fy": the target sits lower on screen (room for a hook title)
    way = np.concatenate([np.stack(cam.xy(*_dense(r).T), 1) for r in ([pl["route"][0]] if pl["route"] else []) + [q for _, q, _ in pl["paths"]]] or [np.zeros((0, 2))])
    over = lambda a, b: max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
    for i in sorted(range(n), key=lambda i: xy[i][1]):
        p, (x, y) = pl["pins"][i], xy[i]
        if not p.get("label"): out[i] = (0, 0); continue
        h, w = _pin_tag(p, v, n).shape[:2]; best = None
        top = -226 * k0 - lift[i]
        if p.get("label_at"):                                           # by hand: label centre, px from the pin tip
            dx, dy = p["label_at"]; used.append((x + dx - w / 2, y + dy - h / 2, x + dx + w / 2, y + dy + h / 2)); out[i] = (dx, dy); continue
        for rank, (dx, dy) in enumerate(((0, h / 2 + 10), (0, top - h / 2 + 6), (w / 2 + 62 * k0, -140 * k0), (-w / 2 - 62 * k0, -140 * k0), (w / 2 + 30, -20), (-w / 2 - 30, -20), (0, h / 2 + 70), (0, top - h - 20))):
            cx = min(max(x + dx, 24 + w / 2), 1056 - w / 2); r = (cx - w / 2 + 12, y + dy - h / 2 + 12, cx + w / 2 - 12, y + dy + h / 2 - 12)
            cost = rank * 300 + 6 * sum(over(r, q) for q in used) + 4 * sum(over(r, q) for j, q in enumerate(heads)) + 700 * int(((way[:, 0] > r[0]) & (way[:, 0] < r[2]) & (way[:, 1] > r[1]) & (way[:, 1] < r[3])).sum()) + (0 if SAFE[1] - 40 < r[1] - low and r[3] - low < 1130 else 40000)
            if best is None or cost < best[0]: best = (cost, dx, dy, r)
        used.append(best[3]); out[i] = best[1:3]
    pl["_lay"] = out; return out

def warm(specs, m=None):
    """Draw every tile a set of (visual, dur, first) scenes needs, on all cores, before the scenes are rendered in parallel. m: the map module."""
    import multiprocessing as mp
    m = m or sys.modules[__name__]; LV = m.LV; need = set()
    for v, dur, first in specs:
        pl = m.plan(v, dur, first)
        for k in range(int(dur * 10) + 1):
            c = camera(pl, k / 10); f = math.log2(c.s / LV[0]); lv = min(len(LV) - 1, max(0, math.ceil(f)))
            for l in {lv, lv - 1 if lv > 0 and f < lv - 0.7 else lv}:
                q = [c.inv(X, Y) for X in (0, W) for Y in (0, H)]; r = [int(math.floor(z * LV[l] / TS)) for z in (min(p[0] for p in q), max(p[0] for p in q), min(p[1] for p in q), max(p[1] for p in q))]
                need |= {(l, x, y, v.get("theme", "day")) for x in range(r[0], r[1] + 1) for y in range(r[2], r[3] + 1)}
    need = sorted(n for n in need if not os.path.exists(m.tile_file(*n)))
    if not need: return 0
    m.data(); [m.labels(l) for l in {n[0] for n in need}]; m.ready(); cv2.setNumThreads(1)
    with mp.get_context("fork").Pool(os.cpu_count() or 1) as p: p.map(functools.partial(_warm1, m.__name__), need, chunksize=2)
    cv2.setNumThreads(-1); return len(need)
def ready(): pass
def _warm1(name, n): sys.modules[name].tile.__wrapped__(*n)

if __name__ == "__main__":
    v = json.loads(sys.argv[1]); out = sys.argv[2] if len(sys.argv) > 2 else "map.jpg"; dur = float(v.pop("dur", 5)); print("tiles drawn:", warm([(v, dur, False)]))
    fs = [frame(v, dur * k, dur) for k in (0.05, 0.3, 0.45, 0.6, 0.95)]; g = Image.new("RGB", (540 * 5, 960)); [g.paste(f.resize((540, 960), Image.LANCZOS), (540 * i, 0)) for i, f in enumerate(fs)]; g.save(out, quality=90); print(out)
