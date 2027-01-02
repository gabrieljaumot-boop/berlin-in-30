"""One-shot reels (1 Jan 2027): the whole reel is ONE camera move over the Berlin map. Nothing cuts: the camera flies on from where the last scene stopped,
real photos open out of their place on the map and close again, and one object (a train with Bärli at the wheel) lives through the whole story.
story: "one_shot": true. Every scene: visual {"type": "citymap" (scene 1 too), "shots": [...], "lines", "cuts", "rails", "pins", ...} (bigmap.py) plus, all optional:
  "trains":  [{"kind": "sbahn|ubahn|regio|bus", "line"/"via"/"from"/"to" (a way), "at": s, "secs": s, "bear": true, "stop": .8 (stops there, shaking), "text": "S1"}]
  "windows": [{"use": "photo" | "photo_b" | "video", "place": where it opens, "at": s, "until": s}]
             "use": "toon" opens the scene's drawing ("toon": {...}, cartoon.py) instead of a photo
  "fires":   [{"place" / "lat", "lon", "at": s, "kind": "fire" | "hit" | "ok"}]  a flame (burst, green tick) that stays burning on the map until the reel ends
  "board":   the LED display of "board" reels, as the running clock of the story
  "title":   {"lines": ["NO TRAINS", "FOR 2 WEEKS"], "hot": 1, "at": 0, "until": s}
  "count":   story-level {"label": "WAYS AROUND", "total": 3, "from": scene}; scene "tick": [n, s] fills circle n at second s
  "pill":    {"text": "FOLLOW @BERLININ30", "at": s}
Any time may be "@word" or "@word+0.3": the moment the voice says it (word as in "show")."""
import functools, json, math, re
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from .common import *
from . import bigmap, brand
from .mascot import draw_bear
NIGHT = (22, 26, 52)

def _times(o, words, dur):
    if isinstance(o, dict): return {k: _times(x, words, dur) for k, x in o.items()}
    if isinstance(o, list): return [_times(x, words, dur) for x in o]
    m = re.fullmatch(r"@([^+\-]+)([+-][\d.]+)?", o) if isinstance(o, str) and o.startswith("@") else None
    if not m: return o
    k, off = m.group(1).lower(), float(m.group(2) or 0)
    if k == "end": return dur + off
    for t, w in words:
        if re.sub(r"[^\wäöüß]", "", w.lower()).startswith(re.sub(r"[^\wäöüß]", "", k)): return max(0.0, round(t + off, 3))
    raise ValueError(f"one_shot: the voice never says '{k}' here: {' '.join(w for _, w in words)}")

def prepare(r):
    """Resolve "@word" times and chain the cameras: each scene starts where the one before ended."""
    sc = r.story["scenes"]; cam = None
    for k, s in enumerate(sc):
        dur = r.ends[k] - r.starts[k]; ws = [(w[0] - r.starts[k], w[2]) for ch in r.chunks for w in ch if r.starts[k] - .01 <= w[0] < r.ends[k]]
        for f in ("visual", "trains", "windows", "title", "tick", "pill", "tree", "board", "fires"):
            if s.get(f) is not None: s[f] = _times(s[f], ws, dur)
        v = s["visual"]; v.setdefault("landmarks", True)
        if cam and "from" not in v: v["from_cam"] = cam
        c = bigmap.camera(bigmap.plan(v, dur, k == 0), dur); cam = [round(float(x), 4) for x in (c.u, c.v, c.s)]
        s["_card"] = False; s["_fullbg"] = False
    r.bg.dims.update({k: .10 for k in range(len(sc))})

# ------------------------------------------------------------------ vehicles, seen from the front (so that driving up or down the map looks right)
CARS = {"sbahn": ((236, 190, 92), (188, 32, 40)), "ubahn": ((250, 196, 24), (250, 196, 24)), "regio": ((214, 32, 38), (214, 32, 38)), "bus": ((250, 196, 24), (250, 196, 24)), "lorry": ((240, 120, 20), (240, 120, 20))}
WIN = (38, 46, 202, 142)                                             # windscreen of the 240 x 250 px cab
@functools.lru_cache(None)
def cab(kind, label, k=3):
    top, low = CARS[kind]; im = Image.new("RGBA", (240 * k, 262 * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); R = lambda b, r, **q: d.rounded_rectangle([x * k for x in b], r * k, **q)
    d.ellipse([x * k for x in (16, 222, 224, 260)], fill=(8, 10, 26, 120)); im = im.filter(ImageFilter.GaussianBlur(5 * k)); d = ImageDraw.Draw(im)
    R((14, 6, 226, 240), 42, fill=WHITE + (255,)); R((21, 13, 219, 233), 36, fill=top + (255,))
    if low != top: d.rectangle([x * k for x in (21, 152, 219, 200)], fill=low + (255,)); R((21, 170, 219, 233), 30, fill=low + (255,))
    R((21, 198, 219, 233), 26, fill=(44, 46, 58, 255)); d.rectangle([x * k for x in (21, 198, 219, 212)], fill=(44, 46, 58, 255))
    if kind == "regio": d.rectangle([x * k for x in (21, 176, 219, 186)], fill=WHITE + (255,))
    R((32, 40, 208, 148), 24, fill=(24, 28, 44, 255)); hole = Image.new("L", im.size, 0); ImageDraw.Draw(hole).rounded_rectangle([x * k for x in WIN], 18 * k, fill=255)
    for x in (34, 168): R((x, 158, x + 38, 174), 8, fill=(255, 250, 214, 255), outline=NAVY + (255,), width=2 * k)
    R((70, 17, 170, 39), 7, fill=(16, 18, 26, 255))
    if label: t = text_layer(label, font(MONT, 20 * k, "Black"), (255, 190, 70)); im.alpha_composite(t, (120 * k - t.width // 2, 28 * k - t.height // 2))
    if kind in ("sbahn", "regio"):
        c = (20, 130, 70) if kind == "sbahn" else None
        if c: d.ellipse([x * k for x in (104, 156, 136, 188)], fill=c + (255,), outline=WHITE + (255,), width=2 * k); t = text_layer("S", font(MONT, 24 * k, "Black"), WHITE); im.alpha_composite(t, (120 * k - t.width // 2, 172 * k - t.height // 2))
        else: R((98, 156, 142, 186), 5, fill=WHITE + (255,), outline=(214, 32, 38, 255), width=3 * k); t = text_layer("DB", font(MONT, 20 * k, "Black"), (214, 32, 38)); im.alpha_composite(t, (120 * k - t.width // 2, 171 * k - t.height // 2))
    if kind == "ubahn": t = text_layer("U", font(MONT, 30 * k, "Black"), (24, 60, 150)); im.alpha_composite(t, (120 * k - t.width // 2, 175 * k - t.height // 2))
    al = np.asarray(im).copy(); h = np.asarray(hole)[..., None] / 255.0; glass = np.array([0, 0, 0, 0]); al = (al * (1 - h) + glass * h).astype(np.uint8)
    q = Image.fromarray(al); g = ImageDraw.Draw(q); g.line([x * k for x in (62, 128, 96, 60)], fill=(255, 255, 255, 70), width=7 * k); return q.resize((480, 524), Image.LANCZOS)

@functools.lru_cache(None)
def _inside(): return Image.new("RGBA", (WIN[2] - WIN[0] + 8, WIN[3] - WIN[1] + 8), (150, 206, 232, 255))

def car(kind, label, bear=None, size=1.0):
    """The cab as an RGBA image, 480 x 524. bear: draw_bear arguments, or None for an empty cab."""
    o = Image.new("RGBA", (480, 524), (0, 0, 0, 0)); o.paste(_inside().resize((_inside().width * 2, _inside().height * 2)), (WIN[0] * 2 - 8, WIN[1] * 2 - 8))
    if bear:
        b = draw_bear(300, **bear); w, h = (WIN[2] - WIN[0]) * 2, (WIN[3] - WIN[1]) * 2; b = b.resize((int(b.width * 1.0), int(b.height * 1.0)), Image.LANCZOS)
        x = (b.width - w) // 2; o.paste(b.crop((x, 14, x + w, 14 + h)), (WIN[0] * 2, WIN[1] * 2), b.crop((x, 14, x + w, 14 + h)))
    o.alpha_composite(cab(kind, label)); return o

def _way(tr):
    r = bigmap.way(tr); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(r, axis=0).T))]); return r, L
def trains(rd, img, sc, k, lt, t):
    dur = rd.ends[k] - rd.starts[k]; c = bigmap.camera(bigmap.plan(sc["visual"], dur, k == 0), lt)
    for tr in sc.get("trains") or []:
        a, n = tr.get("at", 0.0), max(.05, tr.get("secs", 2.0))
        if lt < a and not tr.get("wait"): continue
        r, L = _way(tr); q0, q1 = tr.get("f0", 0.0), tr.get("stop", 1.0); f = q0 + (q1 - q0) * (bigmap._smooth(prog(lt, a, n)) if not tr.get("linear") else clamp((lt - a) / n)); l = L[-1] * f
        u, v = (float(np.interp(l, L, r[:, j])) for j in (0, 1)); x, y = (float(z) for z in c.xy(u, v)); hit = lt - a - n * .86
        rot = 2.2 * math.sin(t * 7); sz = tr.get("size", 200) / 240
        if tr.get("crash") and hit > 0: y += tr.get("dy", 1) * 20 * math.exp(-hit * 5) * math.sin(hit * 30); rot = 9 * math.exp(-hit * 3.5) * math.sin(hit * 26)
        b = None
        if tr.get("bear"):
            e = tr.get("emotion", "happy"); e = tr.get("then", "shock") if tr.get("crash") and hit > 0 else e; m = rd.mascot.mouth(t); eyes = e if e not in ("worried", "think") else "normal"
            b = dict(mouth=m, blink=rd.mascot.blink(t) if eyes == "normal" else 0, arms=(200, -20), look=(0, .2), brows=1.0 if e == "shock" else -.6 if e == "worried" else 0, smile=-1 if e in ("worried", "sad") else .7, eyes=eyes, sweat=1.0 if e == "worried" else 0.0, t=t)
        pop = (ease_back(prog(lt, a, .3)) if tr.get("pop") else 1.0) * (1.0 if tr.get("stay") else 1 - ease_out(prog(lt, dur - .22, .2)))
        if tr.get("kind") == "walk":                                  # no vehicle: Bärli himself stands or walks there
            im = draw_bear(300, **dict(b or {}, wear=rd.mascot.outfit(sc)[0])); paste(img, im, x + tr.get("dx", 0), y - 180 * sz * pop, scale=sz * pop, rot=rot); continue
        im = car(tr.get("kind", "sbahn"), tr.get("text", ""), b); paste(img, im, x + tr.get("dx", 0), y - 40 * sz, scale=sz / 2 * pop, rot=rot)

# ------------------------------------------------------------------ Christmas trees waiting on the pavement ("forest": {"areas": [names], "each": 7})
@functools.lru_cache(None)
def _fir(k=4):
    im = Image.new("RGBA", (120 * k, 150 * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); P = lambda q, **o: d.polygon([(x * k, y * k) for x, y in q], **o)
    d.ellipse([x * k for x in (18, 126, 102, 146)], fill=(8, 10, 26, 60)); d.rectangle([x * k for x in (52, 112, 68, 136)], fill=(122, 78, 44, 255))
    T = [(60, 6, 27, 48), (60, 32, 38, 82), (60, 60, 49, 118)]
    for x, y, w, b in T: P([(x, y - 5), (x - w - 7, b + 5), (x + w + 7, b + 5)], fill=WHITE + (255,))
    d.rectangle([x * k for x in (47, 118, 73, 124)], fill=WHITE + (255,))
    for j, (x, y, w, b) in reversed(list(enumerate(T))):
        P([(x, y + 2), (x - w, b), (x + w, b)], fill=(30, 122 - 12 * j, 74 - 6 * j, 255)); P([(x, y + 2), (x + w * .15, b), (x + w, b)], fill=(18, 92 - 10 * j, 58 - 5 * j, 255))
    return im.resize((240, 300), Image.LANCZOS)

@functools.lru_cache(64)
def _spots(name, n):
    """n places well inside a neighbourhood, always the same ones."""
    from shapely.geometry import Point, Polygon
    g = max((Polygon(r) for r in bigmap.area(name)), key=lambda q: q.area); g = g.buffer(-.1 * math.sqrt(g.area)); x0, y0, x1, y1 = g.bounds; rng = np.random.default_rng(sum(map(ord, name))); best = []
    for _ in range(4000):
        q = (float(rng.uniform(x0, x1)), float(rng.uniform(y0, y1)))
        if g.contains(Point(q)) and all(math.hypot(q[0] - a[0], q[1] - a[1]) > .62 * math.sqrt(g.area / n) for a in best): best.append(q)
        if len(best) == n: break
    return tuple(best)

def forest(rd, img, k, lt):
    q = rd.story.get("forest")
    if not q: return
    sc = rd.story["scenes"][k]; c = bigmap.camera(bigmap.plan(sc["visual"], rd.ends[k] - rd.starts[k], k == 0), lt); t = rd.starts[k] + lt; gone = {}; todo = []; a0, a1 = (c.xy(*bigmap.locate({"lat": 52.5, "lon": q_}))[0] for q_ in (13.40, 13.41)); z = clamp((float(a1 - a0) / 100) ** .8, .5, 1.0)   # smaller from high up
    for j, s in enumerate(rd.story["scenes"][:k + 1]):
        for a in s["visual"].get("areas") or []: gone.setdefault(a["name"], rd.starts[j] + a.get("at", 0) + .15)
    tags = []                                                         # keep the neighbourhood names readable
    for a in bigmap.plan(sc["visual"], rd.ends[k] - rd.starts[k], k == 0)["areas"]:
        if a.get("label") and a.get("_f", 0) > .05 and a.get("_s"):
            r = np.concatenate(a["_s"]); h = r[:, 1].max() - r[:, 1].min(); ox, oy = a.get("offset", (0, 0)); tags.append(((r[:, 0].min() + r[:, 0].max()) / 2 + ox, oy + r[:, 1].max() + 20 if h < 420 else oy + (r[:, 1].min() + r[:, 1].max()) / 2, 14 * len(a["label"]) + 50))
    for n in q["areas"]:
        for i, (u, v) in enumerate(_spots(n, q.get("each", 7))):
            f = clamp((t - gone.get(n, 1e9) - .09 * i) / .4); x, y = (float(z) for z in c.xy(u, v))
            if f < 1 and -80 < x < W + 80 and 0 < y < H + 150 and not any(abs(x - X) < w_ and -45 < y - Y < 95 for X, Y, w_ in tags): todo.append((y, x, f, i))
    for y, x, f, i in sorted(todo): paste(img, _fir(), x, y - 42 - 190 * f ** 1.5, scale=q.get("size", .36) * z * (1 + .25 * math.sin(math.pi * f)) * (1 - f ** 3), rot=2.5 * math.sin(t * 2 + i) + 200 * f * f)

def bigtree(rd, img, sc, k, lt):
    """Scene "tree": {"lat", "lon", "size", "at", "balls": s they fall off, "bag": s a plastic bag drops over it, "off": s it is torn off again, "taken": s it flies away}."""
    q = sc.get("tree")
    if not q: return
    dur = rd.ends[k] - rd.starts[k]; c = bigmap.camera(bigmap.plan(sc["visual"], dur, k == 0), lt); x, y = (float(z) for z in c.xy(*bigmap.locate(q))); f = ease_back(prog(lt, q.get("at", 0), .35)) if q.get("at", 0) > 0 else 1.0; go = clamp((lt - q.get("taken", 99)) / .6); z = q.get("size", 480) / 300 * f * (1 - go ** 3)
    if z < .02: return
    bag, off = q.get("bag", 99), q.get("off", 99); b = ease_out(prog(lt, bag, .28)); o = prog(lt, off, .45); sh = 7 * math.sin(lt * 34) * (b if lt < off else 0) * .6
    lay = Image.new("RGBA", (560, 640), (0, 0, 0, 0)); lay.alpha_composite(_fir().resize((480, 600), Image.LANCZOS), (40, 30)); d = ImageDraw.Draw(lay)
    if "balls" in q:
        for i, (bx, by, col) in enumerate(((.42, .36, RED), (.60, .44, YEL), (.34, .60, (70, 150, 240)), (.57, .66, RED), (.44, .78, YEL), (.70, .76, (236, 72, 153)))):
            u = max(0, lt - q["balls"] - .07 * i); px, py = 40 + 480 * bx + (bx - .5) * 500 * u, 30 + 600 * by + 1500 * u * u - 200 * u
            if py < 640: d.ellipse((px - 20, py - 20, px + 20, py + 20), fill=col + (255,), outline=WHITE + (255,), width=5)
    paste(img, lay, x, y - 290 * z * 300 / 480 - 300 * go, scale=z * .62, rot=sh + 1.5 * math.sin(lt * 2) + 120 * go * go)
    if lt >= bag and o < 1:
        g = Image.new("RGBA", (620, 760), (0, 0, 0, 0)); e = ImageDraw.Draw(g); P = [(70, 130), (200, 70), (310, 92), (420, 70), (550, 130), (590, 400), (565, 720), (310, 745), (55, 720), (30, 400)]
        e.polygon(P, fill=(70, 130, 235, 150)); e.line(P + P[:1], fill=WHITE + (255,), width=12, joint="curve")
        for x0, y0, x1, y1 in ((150, 190, 120, 610), (250, 140, 262, 420), (430, 180, 470, 640), (360, 500, 340, 700)): e.line((x0, y0, x1, y1), fill=(235, 244, 255, 150), width=14)
        paste(img, g, x + 900 * o * o, y - 300 * z * .62 - 700 * (1 - b) - 420 * o, scale=z * .62, rot=sh - 70 * o, alpha=1 - o ** 4)

# ------------------------------------------------------------------ what happened where: marks that stay on the map
@functools.lru_cache(40)
def _mark(kind, n):
    import skia
    from . import storytoons as st, toonkit as tk
    sf = skia.Surface(360, 420); c = sf.getCanvas(); c.clear(0); p = tk.Pen(c); t = n / 12
    if kind == "fire": st._foc(p, 180, 350, .44, t)
    else:
        col, k = ((255, 206, 60), 1) if kind == "hit" else ((70, 214, 130), 0); p.glow(180, 250, 170, col, .6); a = .1 * math.sin(t * math.tau)
        if k: p.poly([(180 + r * math.cos(q * math.pi / 9 + a), 250 + r * math.sin(q * math.pi / 9 + a)) for q in range(18) for r in [(104, 64)[q % 2]]], col, WHITE, 9); p.line([(180, 205), (180, 260)], (30, 26, 60), 20); p.ell(180, 290, 12, None, (30, 26, 60), None)
        else: p.ell(180, 250, 82, None, col, WHITE, 10); p.line([(142, 252), (170, 282), (222, 220)], WHITE, 20)
    a = sf.toarray(colorType=skia.kRGBA_8888_ColorType).copy(); yy, xx = np.mgrid[0:420, 0:360].astype(np.float32); e = np.clip((1 - np.hypot((xx - 180) / 180, (yy - 235) / 185)) / .22, 0, 1)
    a[..., 3] = (a[..., 3] * e).astype(np.uint8); return Image.fromarray(a, "RGBA")

def fires(rd, img, k, lt, t):
    sc = rd.story["scenes"][k]; c = None
    for j, s in enumerate(rd.story["scenes"][:k + 1]):
        for i, q in enumerate(s.get("fires") or []):
            u = t - rd.starts[j] - q.get("at", 0)
            if u < 0 and not (j == 0 and q.get("at", 0) <= 0): continue
            c = c or bigmap.camera(bigmap.plan(sc["visual"], rd.ends[k] - rd.starts[k], k == 0), lt); x, y = (float(z) for z in c.xy(*bigmap.locate(q))); f = ease_back(prog(u, 0, .4)) if u < .4 else 1.0
            if not (-200 < x < W + 200 and -100 < y < H + 300): continue
            z = q.get("size", 1.0) * (1.0 if k == j else .62); z = z if k == j else q.get("size", 1.0) * (1 - .38 * ease_out(prog(lt, 0, .8))) if k == j + 1 else z
            paste(img, _mark(q.get("kind", "fire"), int(t * 12 + 5 * i + 3 * j) % 12 if q.get("kind", "fire") != "fire" else int(t * 12 + 5 * i) % 24), x, y - (140 if q.get("kind", "fire") == "fire" else 40) * z, scale=f * z)

# ------------------------------------------------------------------ photos that open out of the map
def window(rd, img, sc, k, lt):
    """Returns the credit of the open photo, if any."""
    dur = rd.ends[k] - rd.starts[k]; cr = None; c = None
    for w in sc.get("windows") or []:
        a, b = w.get("at", 0.0), w.get("until", dur + 9); f = bigmap._smooth(prog(lt, a, .5)) * (1 - bigmap._smooth(prog(lt, b, .45)))
        if f <= .004: continue
        use = w.get("use", "photo"); key = ("win", k, use)
        if key not in rd.bg.cache:
            from .render import Backgrounds, VideoClip
            if use == "toon": rd.bg.cache[key] = True
            elif use == "video": rd.bg.cache[key] = VideoClip(sc["video_path"], W, H, sc.get("video_start", 0.0), sc.get("video_speed", 1.0), w.get("focus", .5))
            else: rd.bg.cache[key] = brand.grade_img(Image.open(sc[use + "_path"]).convert("RGB"), .6)
        src = rd.bg.cache[key]; u = clamp((lt - a) / max(.1, min(b, dur) - a))
        if use == "toon":
            from . import cartoon
            im = cartoon.frame(sc["toon"], lt, dur, k == 0)
        elif use == "video": im = Image.fromarray(brand.grade(src.frame(lt - a).astype(np.float32)).astype(np.uint8))
        else:
            z = max(W / src.width, H / src.height) * (1.04 + .05 * u); cw, ch = W / z, H / z; x0 = (src.width - cw) * w.get("focus", .5) + (u - .5) * w.get("pan", 60); x0 = min(max(0, x0), src.width - cw); y0 = (src.height - ch) * .5
            im = src.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
        yy = np.linspace(0, 1, H)[:, None, None]; d = .30 * np.clip((.24 - yy) / .24, 0, 1) + .42 * np.clip((yy - .62) / .38, 0, 1); im = Image.fromarray((np.asarray(im) * (1 - d) + np.array(NAVY) * d).astype(np.uint8))
        c = c or bigmap.camera(bigmap.plan(sc["visual"], dur, k == 0), lt); x, y = (float(q) for q in c.xy(*bigmap.locate(w if "lat" in w else {"place": w["place"]})))
        X0, Y0, X1, Y1 = x * (1 - f) - 14 * f, y * (1 - f) - 14 * f, x * (1 - f) + (W + 14) * f, y * (1 - f) + (H + 14) * f; ww, hh = int(X1 - X0), int(Y1 - Y0)
        if ww < 6 or hh < 6: continue
        rad = int(60 * (1 - f) + 14); m = Image.new("L", (ww, hh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, ww - 1, hh - 1), min(rad, ww // 2), fill=255)
        ImageDraw.Draw(img).rounded_rectangle((X0 - 10, Y0 - 10, X1 + 10, Y1 + 10), rad + 10, fill=WHITE + (255,)); img.paste(im.resize((ww, hh), Image.BILINEAR), (int(X0), int(Y0)), m)
        if f > .5 and use == "toon": cr = " "
        elif f > .5: cr = ("Video: " + sc["vcredit"]) if use == "video" and sc.get("vcredit") else "Photo: " + (sc.get("credit_b") if use == "photo_b" else sc.get("credit") or "")
        sc["_open"] = f
    return cr

# ------------------------------------------------------------------ the few words on screen
def title(img, sc, lt, first):
    q = sc.get("title")
    if not q: return
    a = q.get("at", 0.0); f = 1.0 if first and a <= 0 else ease_back(prog(lt, a, .32)); f *= 1 - prog(lt, q.get("until", 99), .25)
    if f <= .01: return
    y = q.get("y", 470)
    for j, l in enumerate(q["lines"]):
        hot = j == q.get("hot", -1); fo = fit_font(l, ANTON, q.get("size", 190), 940); text(img, l, fo, W / 2, y + text_layer(l, fo, WHITE).height / 2, YEL if hot else WHITE, scale=f, stroke=10, stroke_fill=NAVY); y += text_layer(l, fo, WHITE).height + 34

def counter(rd, img, k, lt, t):
    q = rd.story.get("count")
    if not q or k < q.get("from", 1) or k > q.get("to", 99): return
    done = 0
    for j, s in enumerate(rd.story["scenes"][:k + 1]):
        if s.get("tick") and (j < k or lt >= s["tick"][1]): done = s["tick"][0]; last = t - rd.starts[j] - s["tick"][1]
    a = ease_back(prog(t - rd.starts[q.get("from", 1)], q.get("at", 0.1), .35)) * (1 - (prog(lt, rd.ends[k] - rd.starts[k] - .3, .3) if k == q.get("to", 99) else 0)); n = q["total"]; tl = text_layer(q["label"], font(MONT, 40, "Black"), WHITE); w = tl.width + 78 * n + 84
    lay = Image.new("RGBA", (w, 104), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); d.rounded_rectangle((0, 0, w - 1, 103), 52, fill=NIGHT + (235,), outline=WHITE + (255,), width=5); lay.alpha_composite(tl, (40, 52 - tl.height // 2)); x = 40 + tl.width + 60
    for j in range(n):
        on = j < done; r = 30 * (1 + .45 * math.exp(-last * 6) if on and j == done - 1 else 1); r = min(r, 44); d.ellipse((x - r, 52 - r, x + r, 52 + r), fill=(GREEN if on else (60, 66, 104)) + (255,))
        g = text_layer(str((q.get("marks") or range(1, n + 1))[j]), font(ANTON, 40), NAVY if on else (170, 176, 210)); lay.alpha_composite(g, (int(x - g.width / 2), int(52 - g.height / 2))); x += 78
    if a > .01: paste(img, lay, W / 2, 400, scale=a)

def small_credit(img, s):
    a, _, l = s.partition(" · "); f = fit_font(s, MONT, 24, 620, "SemiBold", 17); text(img, s, f, W - 60 - text_layer(s, f, WHITE).width / 2, 285, (230, 236, 246), stroke=2, stroke_fill=NAVY)

def frame(rd, t, i):
    from .render import draw_caption
    k, sc = i, rd.story["scenes"][i]; lt = t - rd.starts[k]; dur = rd.ends[k] - rd.starts[k]; sc["_open"] = 0.0
    img = bigmap.frame(sc["visual"], lt, dur, k == 0).convert("RGBA"); forest(rd, img, k, lt); bigtree(rd, img, sc, k, lt); fires(rd, img, k, lt, t); trains(rd, img, sc, k, lt, t); cr = window(rd, img, sc, k, lt)
    if cr and " · " in cr: a, _, l = cr.partition(" · "); cr = re.split(r" from |\(|,| at ", a)[0].strip()[:36] + " · " + l
    if cr and rd.story.get("archive"): cr = cr.replace("Photo:", "Archive photo:").replace("Video:", "Archive video:")
    (cr or "x").strip() and small_credit(img, cr or bigmap.CREDIT)
    if k > 0 or t > 2.5: img.alpha_composite(brand.logo(56), (60, 258))
    board(rd, img, k, lt, t); title(img, sc, lt, k == 0); counter(rd, img, k, lt, t)
    if sc.get("bear", False) and not (sc["_open"] > .12 and sc.get("toon")): rd.mascot.draw(img, t)
    p = sc.get("pill")
    if p and lt >= p["at"]:
        tl = text_layer(p["text"], font(MONT, 40, "Black"), NAVY); lay = Image.new("RGBA", (tl.width + 76, 92), (0, 0, 0, 0)); ImageDraw.Draw(lay).rounded_rectangle((0, 0, tl.width + 75, 91), 46, fill=YEL + (255,), outline=WHITE + (255,), width=5); lay.alpha_composite(tl, (38, 46 - tl.height // 2)); paste(img, lay, W / 2, 1365, scale=ease_back(prog(lt, p["at"], .35)))
    if not getattr(rd, "_still", False): draw_caption(img, rd.chunks, t)
    return img.convert("RGB")

# ------------------------------------------------------------------ the stop's LED board as the reel's only headline ("board": true)
@functools.lru_cache(64)
def _led(s, h, col):
    """Text as amber dots, like the displays at Berlin's stops."""
    f = font(MONT, 30, "Black"); l = text_layer(s, f, WHITE).getchannel("A"); k = 20 / 30; q = np.asarray(l.resize((max(1, int(l.width * k)), 22), Image.LANCZOS)) > 105; d = max(3, h // 22); m = np.zeros((q.shape[0] * d, q.shape[1] * d), np.uint8)
    for y, x in zip(*np.where(q)): cv2.circle(m, (int((x + .5) * d * 8), int((y + .5) * d * 8)), int(d * .47 * 8), 255, -1, cv2.LINE_AA, 3)
    a = np.zeros((*m.shape, 4), np.uint8); a[..., :3] = col; a[..., 3] = m; im = Image.fromarray(a); g = im.filter(ImageFilter.GaussianBlur(7)); g.alpha_composite(im); return g

AMBER = (255, 178, 40)
def board(rd, img, k, lt, t):
    """One display for the whole reel; its rows change on spoken words. scene "board": [{"at": s, "rows": [[left, right], ...], "count": [from, to, secs], "hot": row}]. "{n}" in a row = the running number."""
    cur = None; since = 0
    for j, s in enumerate(rd.story["scenes"][:k + 1]):
        for b in s.get("board") or []:
            if j < k or lt >= b.get("at", 0): cur = b; since = t - rd.starts[j] - b.get("at", 0)
    if not cur: return
    rows = cur["rows"]; rh = 150 if len(rows) == 1 else 124; w, h = 960, rh * len(rows) + 50; lay = Image.new("RGBA", (w + 40, h + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((20, 42, w + 20, h + 62), 26, fill=(0, 0, 0, 130)); lay = lay.filter(ImageFilter.GaussianBlur(9)); d = ImageDraw.Draw(lay)
    for x in (180, w - 140): d.rectangle((x, 0, x + 26, 40), fill=(60, 66, 92))
    d.rounded_rectangle((20, 30, w + 20, h + 50), 26, fill=(34, 40, 62), outline=WHITE + (255,), width=5); d.rounded_rectangle((40, 50, w, h + 30), 12, fill=(12, 10, 12))
    n = None
    if cur.get("count"): a, b_, s_ = cur["count"]; n = int(round(a + (b_ - a) * clamp(since / s_)))
    for j, r in enumerate(rows):
        col = (120, 255, 140) if cur.get("hot") == j else AMBER; y = 62 + rh * j; L = [_led(str(x).replace("{n}", str(n)), rh - 8, col) for x in r]
        tot = sum(l.width for l in L); k_ = min(1, (w - 110 - 30 * (len(L) - 1)) / tot)
        for i, l in enumerate(L):
            l = l.resize((int(l.width * k_), int(l.height * k_)), Image.LANCZOS) if k_ < 1 else l; x = 58 if i == 0 and len(L) > 1 else (w + 20 - 38 - l.width if len(L) > 1 else (w + 40 - l.width) // 2)
            if t < .5 or not .05 < since - .05 * j < .1: lay.alpha_composite(l, (int(x), int(y + (rh - 26 - l.height) / 2)))
    sway = .35 * math.sin(t * 1.3); paste(img, lay, W / 2, 330 + lay.height / 2, rot=sway)

def board_frame(rd, t, i):
    from .render import draw_caption
    from . import cartoon
    k, sc = i, rd.story["scenes"][i]; lt = t - rd.starts[k]; dur = rd.ends[k] - rd.starts[k]; cartoon.talk(sc, rd.mascot.mouth(t)); img = rd.bg.at(k, lt, dur).convert("RGBA")
    cr = None if cartoon.spec(sc) and not cartoon.shows_photo(cartoon.spec(sc), lt) else sc.get("vcredit") if sc.get("video_path") else sc.get("credit")
    if sc.get("_alt") is not None and sc.get("credit_b") and lt >= sc["_alt"]: cr = sc["credit_b"]
    if sc["visual"]["type"] == "citymap": small_credit(img, bigmap.CREDIT)
    elif cr: a, _, l = cr.partition(" · "); small_credit(img, ("Video: " if sc.get("video_path") else "Photo: ") + re.split(r" from |\(|,| at ", a)[0].strip()[:30] + " · " + l)
    if k > 0 or t > 2.5: img.alpha_composite(brand.logo(56), (60, 258))
    board(rd, img, k, lt, t)
    if sc.get("bear", True): rd.mascot.draw(img, t)
    p = sc.get("pill")
    if p and lt >= p["at"]:
        tl = text_layer(p["text"], font(MONT, 40, "Black"), NAVY); lay = Image.new("RGBA", (tl.width + 76, 92), (0, 0, 0, 0)); ImageDraw.Draw(lay).rounded_rectangle((0, 0, tl.width + 75, 91), 46, fill=YEL + (255,), outline=WHITE + (255,), width=5); lay.alpha_composite(tl, (38, 46 - tl.height // 2)); paste(img, lay, 400, 1365, scale=ease_back(prog(lt, p["at"], .35)))
    if not getattr(rd, "_still", False): draw_caption(img, rd.chunks, t)
    return img.convert("RGB")

def prepare_board(r):
    for k, s in enumerate(r.story["scenes"]):
        dur = r.ends[k] - r.starts[k]; ws = [(w[0] - r.starts[k], w[2]) for ch in r.chunks for w in ch if r.starts[k] - .01 <= w[0] < r.ends[k]]
        for f in ("board", "pill"):
            if s.get(f) is not None: s[f] = _times(s[f], ws, dur)
        s["_card"] = False; s["_fullbg"] = True; r.floor_scenes.discard(k)

def events(story, starts, ends):
    """Sounds: everything that moves makes its own noise, nothing else does (no pop on every scene)."""
    ev = [(0.0, "doors")]
    for k, sc in enumerate(story["scenes"]):
        s, dur = starts[k], ends[k] - starts[k]
        for tr in sc.get("trains") or []:
            a = max(0, tr.get("at", 0)); ev.append((s + a, "rail"))
            if tr.get("crash"): ev.append((s + max(0, tr.get("at", 0) + tr.get("secs", 2) * .86 - .42), "brake"))
        for w in sc.get("windows") or []: ev.append((s + w.get("at", 0), "whoosh")); ("until" in w and w["until"] < dur) and ev.append((s + w["until"], "whoosh"))
        if sc.get("tick"): ev += [(s + sc["tick"][1], "pop"), (s + sc["tick"][1] + .05, "cash")] if sc["tick"][0] == (story.get("count") or {}).get("total") else [(s + sc["tick"][1], "pop")]
        for p in sc["visual"].get("pins") or []: ev.append((s + (p.get("at") if isinstance(p.get("at"), (int, float)) else .6) + .3, "pop"))
        for b in sc.get("board") or []:
            a = b.get("at", 0); ev.append((s + a, "relay"))
            if b.get("hot") is not None: ev.append((s + a + .04, "cash"))
            if b.get("count"): n = abs(b["count"][1] - b["count"][0]); ev += [(s + a + b["count"][2] * j / n, "tick") for j in range(1, int(n) + 1)]
        if sc.get("pill"): ev.append((s + sc["pill"]["at"], "jingle"))
        if sc.get("toon"): from . import cartoon; ev += [(s + max(0, q), n) for q, n in cartoon.events(sc["toon"], dur, k == 0)]
    return sorted((t, n) for t, n in ev if t < ends[-1])
