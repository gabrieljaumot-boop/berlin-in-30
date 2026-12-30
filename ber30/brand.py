"""Berlin in 30 visual identity: Berlin granite pavement floor, topic colours, logo tile, tile-flip transition."""
import math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageOps, ImageFilter
from .common import *
from .pavement_tex import tile_texture
from . import icons

GREY = (200, 200, 206)
TOPICS = {   # colour, icon
    "housing": ((222, 64, 56), "house"), "transport": ((242, 186, 30), "train"), "plans": ((40, 175, 105), "ticket"),
    "money": ((232, 156, 30), "euro"), "rules": ((60, 120, 230), "alert"), "wtf": ((150, 80, 210), "bolt"),
    "city": ((20, 170, 190), "sun"), "news": ((222, 64, 56), "bolt"),
}
TOPIC_LABEL = {"housing": "Housing", "transport": "Transport", "plans": "Plans", "money": "Money", "rules": "Rules",
               "wtf": "WTF Germany", "city": "City", "news": "News"}
# rotating accents so consecutive reels don't all look red
NEWS_ROT = [(222, 64, 56), (20, 170, 190), (150, 80, 210), (60, 120, 230), (232, 120, 30), (40, 175, 105)]
HOT_ROT = [(255, 214, 10), (90, 225, 255), (130, 240, 120), (255, 120, 190), (255, 175, 50)]
# legacy 8-colour wheel (rotation replaced by fixed series colours on 8 Dec 2026; kept for reference)
WHEEL = [(222, 64, 56), (255, 140, 30), (255, 214, 10), (40, 175, 105), (20, 170, 190), (60, 120, 230), (150, 80, 210), (240, 90, 160)]
# Fixed colour per series (Gabriel, 8 Dec 2026): the profile grid reads by colour ("the green ones are free plans").
# Follow reason in the follow pill (v7, Dec 2026: 40k views gave ~90 follows; "FOLLOW FOR LOCAL PRICES" tells people what they get)
FOLLOW_REASON = {
    "TOURIST VS LOCAL": "LOCAL PRICES", "FREE BERLIN": "FREE BERLIN", "ONE STOP AWAY": "DAY TRIPS", "WEEKEND IN 30": "WEEKEND PLANS",
    "LOCALS DON'T TELL YOU": "BERLIN SECRETS", "BÄRLI RESPONDS": "BERLIN SECRETS", "BEST OF BERLIN": "BERLIN'S BEST",
    "BUREAUCRACY HACKS": "BERLIN HACKS", "RENT WATCH": "RENT FACTS", "SURVIVAL GERMAN": "BERLIN GERMAN", "WTF GERMANY": "GERMANY EXPLAINED",
}
TOPIC_REASON = {"money": "MONEY TIPS", "plans": "BERLIN PLANS", "transport": "BERLIN TIPS", "housing": "RENT FACTS"}
def part_of(story):
    """story "part": [n, total] (or just n, total 2) for multi-part reels -> (n, total), else (0, 0)."""
    p = story.get("part")
    if not p: return 0, 0
    if isinstance(p, int): return p, max(2, p)
    return int(p[0]), int(p[1])

def follow_reason(story):
    v = story["scenes"][-1].get("visual", {})
    if "follow_reason" in v: return v["follow_reason"] or ""
    if "follow_reason" in story: return story["follow_reason"] or ""
    n, tot = part_of(story)
    if n and n < tot: return f"PART {n + 1}"          # pill reads "FOLLOW FOR PART 2"
    s = (story.get("series") or "").upper()
    return FOLLOW_REASON.get(s) or TOPIC_REASON.get(story.get("topic", ""), "BERLIN TIPS")

SERIES_COL = {
    "RENT WATCH": (222, 64, 56),            # red
    "BUREAUCRACY HACKS": (60, 120, 230),    # blue
    "TOURIST VS LOCAL": (255, 140, 30),     # orange
    "SURVIVAL GERMAN": (255, 214, 10),      # yellow
    "FREE BERLIN": (40, 175, 105),          # green
    "ONE STOP AWAY": (40, 175, 105),        # green (plans family)
    "WEEKEND IN 30": (40, 175, 105),        # green (plans family)
    "LOCALS DON'T TELL YOU": (150, 80, 210),  # purple
    "BÄRLI RESPONDS": (150, 80, 210),       # purple (same Sunday slot)
    "WTF GERMANY": (240, 90, 160),          # pink
    "BEST OF BERLIN": (20, 170, 190),       # teal
}
# one-off reels (no series) take their topic's colour; transport news = cyan so it never looks like a series
TOPIC_COL = {"housing": (222, 64, 56), "transport": (20, 170, 190), "plans": (40, 175, 105), "money": (255, 140, 30),
             "rules": (60, 120, 230), "wtf": (240, 90, 160), "city": (150, 80, 210), "news": (222, 64, 56)}
def accent(story):
    if story.get("colour"): return tuple(story["colour"])
    s = (story.get("series") or "").upper().replace("Ä", "Ä")
    if s in SERIES_COL: return SERIES_COL[s]
    return TOPIC_COL.get(story.get("topic", "news"), TOPIC_COL["news"])
def topic(story):
    _, ic = TOPICS.get(story.get("topic", "news"), TOPICS["news"])
    return accent(story), ic
def _hue_close(a, b):
    import colorsys
    ha = colorsys.rgb_to_hsv(*[x / 255 for x in a])[0]; hb = colorsys.rgb_to_hsv(*[x / 255 for x in b])[0]
    d = abs(ha - hb); return min(d, 1 - d) < 0.09
def hot_colour(story):
    i = story.get("accent_idx", 0); tc = topic(story)[0]
    for k in range(len(HOT_ROT)):
        c = HOT_ROT[(i + k) % len(HOT_ROT)]
        if not _hue_close(c, tc): return c
    return HOT_ROT[i % len(HOT_ROT)]

@functools.lru_cache(maxsize=64)
def tile(sz, tint=GREY, border=True):
    tex = tile_texture(sz).convert("RGB"); g = ImageOps.grayscale(tex)
    col = ImageOps.colorize(g, tuple(int(c * 0.38) for c in tint), tuple(min(255, int(c * 1.12)) for c in tint)).convert("RGBA")
    m = Image.new("L", (sz, sz), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, sz - 1, sz - 1), radius=max(2, sz // 9), fill=255)
    col.putalpha(m)
    if not border: return col
    b = max(2, sz // 30); out = Image.new("RGBA", (sz + 2 * b, sz + 2 * b), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle((0, 0, sz + 2 * b - 1, sz + 2 * b - 1), radius=sz // 9 + b, fill=WHITE + (255,))
    out.alpha_composite(col, (b, b)); return out

@functools.lru_cache(maxsize=8)
def badge(sz, topic_name, col=None, icon=None):
    """Topic tile with its icon (used next to the hook sticker)."""
    c, ic = TOPICS.get(topic_name, TOPICS["news"]); c = tuple(col) if col else c; ic = icon or ic
    t = tile(sz, c).copy()
    icol = (120, 70, 30) if ic == "poop" else WHITE
    paste(t, icons.ICONS[ic](int(sz * 0.62), icol, 0.5), t.width / 2, t.height / 2)
    return t

@functools.lru_cache(maxsize=4)
def logo(sz):
    t = tile(sz).copy()
    paste(t, text_layer("30", font(ANTON, int(sz * 0.52)), RED, stroke=max(2, sz // 22), stroke_fill=WHITE), t.width / 2, t.height / 2)
    return t

@functools.lru_cache(maxsize=1)
def floor(accent=None, top=1290, h=H):
    """Berlin pavement in perspective, fading in from `top`. Precomputed once."""
    ts = 220; n = 14
    src = Image.new("RGB", (ts * n, ts * 8), (90, 90, 95))
    t = tile(ts - 6, GREY, border=False).convert("RGB")
    ta = tile(ts - 6, accent, border=False).convert("RGB") if accent else t
    for i in range(n):
        for j in range(8): src.paste(ta if (accent and (i * 3 + j * 5) % 11 == 0) else t, (i * ts + 3, j * ts + 3))
    S = np.asarray(src).astype(np.float32); sh, sw = S.shape[:2]
    fh = h - top; ys = np.arange(fh); z = 1.0 / (0.18 + 0.82 * ys / fh)          # depth
    v = (z.max() - z) / (z.max() - z.min()) * (sh - 1)
    scale = 1 / z * 2.2
    xs = np.arange(W) - W / 2
    u = (sw / 2 + xs[None, :] / scale[:, None]) % sw
    out = S[v.astype(int)[:, None], u.astype(int)]
    shade = (0.35 + 0.35 * ys / fh)[:, None, None]
    out = (out * shade).clip(0, 255).astype(np.uint8)
    a = np.clip(ys / 120, 0, 1) * 235
    rgba = np.dstack([out, np.repeat(a[:, None], W, 1).astype(np.uint8)])
    im = Image.fromarray(rgba, "RGBA")
    d = ImageDraw.Draw(im)
    return im, top

def draw_floor(img, accent=None):
    im, top = floor(accent); img.alpha_composite(im, (0, top))

def end_stamp(img, lt, t_at, tint, save=False):
    """Signature ending: the logo tile slams onto the pavement (+ SAVE IT tile on money/plans reels)."""
    p = lt - t_at
    if p < 0: return
    drop = ease_back(prog(p, 0, 0.35)); y = 1180 - 500 * (1 - min(1, prog(p, 0, 0.25)))
    sq = 1 + 0.18 * math.exp(-max(0, p - 0.25) * 12) * (p > 0.25)
    paste(img, logo(170), 230, y, scale=drop * sq, rot=-8)
    paste(img, text_layer("BERLIN IN 30", font(ANTON, 60), WHITE, stroke=6, stroke_fill=NAVY), 230, y + 135, alpha=ease_out(prog(p, 0.3, 0.3)))
    paste(img, text_layer("@berlinin30", font(MONT, 34, "Black"), tuple(tint), stroke=4, stroke_fill=NAVY), 230, y + 188, alpha=ease_out(prog(p, 0.45, 0.3)))
    if save:
        s2 = ease_back(prog(p, 0.45, 0.35))
        st = tile(150, tint).copy(); paste(st, text_layer("SAVE IT", font(ANTON, 44), WHITE, stroke=5, stroke_fill=NAVY), st.width / 2, st.height / 2)
        paste(img, st, 850, 960, scale=s2 * (1 + 0.05 * math.sin(lt * 7)), rot=10)

def tile_flip(img, lt, tint, dur=0.36):
    """Scene transition: a wall of panots (grey + topic colour) flips away in a diagonal wave."""
    if lt >= dur: return
    ts = 180; cols, rows = 6, 11; d0 = 0.014
    for r in range(rows):
        for c in range(cols):
            p = prog(lt, (c + r) * d0, 0.13)
            if p >= 1: continue
            w = int(ts * math.cos(p * math.pi / 2))
            if w < 3: continue
            col = tint if (r + c) % 2 else GREY
            t = tile(ts - 8, col)
            t = t.resize((max(2, int(t.width * w / ts)), t.height))
            img.alpha_composite(t, (int(c * ts + (ts - t.width) / 2), int(r * ts - 20 + (ts - t.height) / 2)))

# ---------- Berlin skyline (procedural silhouette: Funkturm, Siegessäule, Brandenburger Tor, Fernsehturm,
# Rotes Rathaus, Oberbaumbrücke, Plattenbau blocks and the obligatory construction crane) ----------
SKY_H = 520
def _skyline_shapes(rng):
    """List of polygons / ellipses (kind, pts) in a 1080 x SKY_H box, baseline at y = SKY_H."""
    B = SKY_H; S = []
    poly = lambda *pts: S.append(("p", list(pts)))
    rect = lambda x0, y0, x1, y1: poly((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    # background blocks (Altbau roofs + Plattenbau) across the whole width
    x = -10
    while x < 1090:
        w = rng.integers(46, 110); h = rng.integers(70, 190)
        if rng.random() < 0.5: poly((x, B), (x, B - h), (x + w * 0.5, B - h - rng.integers(10, 34)), (x + w, B - h), (x + w, B))   # gable
        else: rect(x, B - h, x + w, B)
        x += w - 4
    # Funkturm (lattice radio tower)
    poly((58, B), (84, B - 300), (92, B - 300), (118, B)); rect(76, B - 320, 100, B - 300); rect(86, B - 380, 90, B - 320)
    # Siegessäule (column + gilded figure)
    rect(170, B - 40, 230, B); rect(186, B - 250, 214, B - 40); rect(180, B - 262, 220, B - 250)
    poly((192, B - 262), (200, B - 300), (208, B - 262)); poly((188, B - 286), (200, B - 296), (214, B - 280))
    # Brandenburger Tor
    rect(292, B - 196, 508, B - 172); rect(300, B - 172, 500, B - 160)
    for k in range(6): rect(306 + k * 36, B - 160, 322 + k * 36, B)
    poly((350, B - 196), (400, B - 236), (450, B - 196)); rect(378, B - 262, 422, B - 228)
    # Fernsehturm (the icon: tallest)
    poly((586, B), (596, B - 330), (604, B - 330), (614, B)); S.append(("e", (568, B - 392, 632, B - 328)))
    rect(588, B - 404, 612, B - 388); rect(597, B - 500, 603, B - 404); rect(592, B - 352, 608, B - 330)
    # Rotes Rathaus tower
    rect(690, B - 160, 800, B); rect(722, B - 270, 768, B - 160); rect(728, B - 300, 762, B - 270); poly((734, B - 300), (745, B - 330), (756, B - 300))
    # Oberbaumbrücke: two towers + deck with arches
    rect(830, B - 92, 1080, B - 70)
    for tx in (880, 960):
        rect(tx, B - 210, tx + 36, B - 70); poly((tx - 4, B - 210), (tx + 18, B - 262), (tx + 40, B - 210))
    # crane (Berlin is never finished)
    rect(1006, B - 360, 1014, B); rect(940, B - 364, 1076, B - 356); poly((1010, B - 364), (1010, B - 392), (1022, B - 364))
    return S

@functools.lru_cache(maxsize=16)
def skyline(accent=(255, 210, 63), seed=30):
    """RGBA silhouette, 1080 x SKY_H: dark city with an accent rim light, a few lit windows and a fade to the bottom."""
    rng = np.random.default_rng(seed); shapes = _skyline_shapes(rng)
    def mask(dy=0, grow=0):
        m = Image.new("L", (W, SKY_H + 40), 0); d = ImageDraw.Draw(m)
        for kind, pts in shapes:
            if kind == "p": d.polygon([(x, y + dy) for x, y in pts], fill=255, outline=255, width=grow or 1)
            else: x0, y0, x1, y1 = pts; d.ellipse((x0 - grow, y0 + dy - grow, x1 + grow, y1 + dy + grow), fill=255)
        return m
    body = mask(); rim = mask(grow=5)
    out = Image.new("RGBA", body.size, (0, 0, 0, 0))
    glow = Image.new("RGBA", body.size, tuple(accent) + (0,)); glow.putalpha(rim.filter(ImageFilter.GaussianBlur(10)).point(lambda q: int(q * 0.55)))
    out.alpha_composite(glow)
    edge = Image.new("RGBA", body.size, tuple(accent) + (0,)); edge.putalpha(rim.point(lambda q: int(q * 0.9))); out.alpha_composite(edge)
    dark = Image.new("RGBA", body.size, (9, 12, 28, 0)); dark.putalpha(body); out.alpha_composite(dark)
    d = ImageDraw.Draw(out); b = np.asarray(body)
    for _ in range(140):                                          # warm windows
        x, y = int(rng.integers(10, W - 10)), int(rng.integers(SKY_H - 180, SKY_H - 20))
        if b[y, x] and b[y - 8, x] and b[y + 8, x] and rng.random() < 0.55:
            d.rectangle((x, y, x + 6, y + 9), fill=(255, 214, 120, int(rng.integers(90, 200))))
    # Fernsehturm beacon + sphere highlight
    d.ellipse((596, SKY_H - 506, 604, SKY_H - 498), fill=(255, 60, 60, 255))
    fade = np.clip((np.arange(out.height) - (SKY_H - 60)) / 80, 0, 1)
    a = np.asarray(out.getchannel("A")).astype(np.float32) * (1 - fade[:, None])
    out.putalpha(Image.fromarray(a.astype(np.uint8))); return out

@functools.lru_cache(maxsize=32)
def brand_bg(i, accent, BW, BH, sky=True):
    """Background for scenes without a photo: night-navy gradient, a soft glow in the reel's colour,
    faint granite-slab grid and the Berlin skyline along the bottom."""
    y = np.linspace(0, 1, BH)[:, None, None]; x = np.linspace(0, 1, BW)[None, :, None]
    top, bot = np.array([26, 32, 64], np.float32), np.array([7, 9, 20], np.float32)
    a = top * (1 - y) + bot * y + np.zeros((BH, BW, 3), np.float32)
    acc = np.array(accent, np.float32)
    cx = 0.18 if i % 2 == 0 else 0.82
    g = np.exp(-(((x - cx) * BW) ** 2 + ((y - 0.16) * BH) ** 2) / (2 * (0.42 * BW) ** 2))
    a = a * (1 - 0.30 * g) + acc * 0.30 * g
    g2 = np.exp(-(((x - (1 - cx)) * BW) ** 2 + ((y - 0.78) * BH) ** 2) / (2 * (0.35 * BW) ** 2))
    a = a * (1 - 0.12 * g2) + np.array([230, 52, 45], np.float32) * 0.12 * g2
    a += np.random.default_rng(i).normal(0, 2.6, a.shape)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    gl = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(gl); step = 150   # granite slab grid (Berlin sidewalk), very faint
    for gx in range(0, BW, step): d.line((gx, 0, gx, BH), fill=(255, 255, 255, 9), width=2)
    for gy in range(0, BH, step): d.line((0, gy, BW, gy), fill=(255, 255, 255, 9), width=2)
    im.alpha_composite(gl)
    if sky: sk = skyline(tuple(accent)); im.alpha_composite(sk, (int((BW - W) / 2), int(BH * 0.86 - SKY_H)))
    return im.convert("RGB")

def teaser(img, s, cx, cy, hot, t, scale=1.0):
    """Open-loop teaser: a dark glass pill with a pulsing 'play-forward' marker, quieter than the scene's own kicker."""
    f = font(MONT, 30, "Black"); tl = text_layer(s, f, WHITE)
    w, h = tl.width + 104, tl.height + 26
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=(10, 14, 32, 215), outline=tuple(hot) + (255,), width=3)
    r = 15 * (1 + 0.12 * math.sin(t * 7)); cx0, cy0 = 38, h / 2
    d.ellipse((cx0 - r, cy0 - r, cx0 + r, cy0 + r), fill=tuple(hot) + (255,))
    d.polygon([(cx0 - 5, cy0 - 8), (cx0 - 5, cy0 + 8), (cx0 + 8, cy0)], fill=NAVY + (255,))
    lay.alpha_composite(tl, (66, 13))
    paste(img, lay, cx, cy, scale=scale)

def month_strip(img, months, cur, prev, q, cx, cy, hot, enter=1.0):
    """The year as one row of small words; the marker slides from the last scene's month to this one's (q 0..1)."""
    f = font(MONT, 28, "Black"); gap = 40
    ws = [text_layer(m, f, WHITE).width for m in months]; w = sum(ws) + gap * (len(ws) - 1) + 64; h = 62
    lay = Image.new("RGBA", (int(w), h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=(10, 14, 32, 215), outline=(255, 255, 255, 70), width=2)
    xs = []; x = 32
    for w_ in ws: xs.append(x); x += w_ + gap
    b = months.index(cur); a = months.index(prev) if prev in months else b
    x0 = xs[a] + (xs[b] - xs[a]) * q; w0 = ws[a] + (ws[b] - ws[a]) * q
    d.rounded_rectangle((x0 - 18, 8, x0 + w0 + 18, h - 9), radius=22, fill=tuple(hot) + (255,))
    for k, m in enumerate(months):
        text(lay, m, f, xs[k] + ws[k] / 2, h / 2, (NAVY if sum(hot) > 380 else WHITE) if k == b else (150, 158, 180) if k < b else (215, 220, 232))
    paste(img, lay, cx, cy - 60 * (1 - enter), alpha=enter)

_CARD = {}
def _card_img(photo, cw, ch):
    k_ = (id(photo), cw, ch)
    if k_ not in _CARD:
        k = max(cw * 1.12 / photo.width, ch * 1.12 / photo.height)
        _CARD[k_] = photo.resize((int(photo.width * k) + 1, int(photo.height * k) + 1), Image.LANCZOS)
    return _CARD[k_]

def photo_card(img, photo, cx, cy, lt, dur, rot=3, inst=False, cw=620, ch=360, label=None):
    """The scene's real photo, sharp, in a white-framed card with a soft shadow; slow zoom inside, pops in.
    label: polaroid-style caption under the photo with a red map pin ("Tempelhofer Feld · Neukölln")."""
    big = _card_img(photo, cw, ch); u = clamp(lt / max(dur, 0.1)); z = 1.0 + 0.10 * u
    sw, sh = big.width / (1.12 * z), big.height / (1.12 * z)            # source window keeps the card's aspect
    sw, sh = (sw, sw * ch / cw) if sw * ch / cw <= big.height else (sh * cw / ch, sh)
    x0 = (big.width - sw) / 2 + (big.width - sw) * 0.3 * (u - 0.5); y0 = (big.height - sh) / 2
    pic = big.resize((cw, ch), Image.BICUBIC, box=(x0, y0, x0 + sw, y0 + sh)).convert("RGBA")
    m = Image.new("L", (cw, ch), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, cw - 1, ch - 1), radius=22, fill=255); pic.putalpha(m)
    b = 12; lb = 58 if label else 0
    card = Image.new("RGBA", (cw + 2 * b, ch + 2 * b + lb), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((0, 0, cw + 2 * b - 1, ch + 2 * b + lb - 1), radius=30, fill=(255, 255, 255, 255))
    card.alpha_composite(pic, (b, b))
    if label:
        f = font(MONT, 30, "ExtraBold"); fs = 30
        while cd.textlength(label, font=f) > cw - 70 and fs > 18: fs -= 1; f = font(MONT, fs, "ExtraBold")
        tw = cd.textlength(label, font=f); x = (card.width - tw - 34) / 2; y = ch + b + 8 + (lb - 8) / 2
        cd.ellipse((x, y - 12, x + 22, y + 10), fill=(225, 38, 45, 255)); cd.polygon([(x + 3, y + 4), (x + 19, y + 4), (x + 11, y + 20)], fill=(225, 38, 45, 255))
        cd.ellipse((x + 7, y - 6, x + 15, y + 2), fill=(255, 255, 255, 255))
        cd.text((x + 34, y), label, font=f, fill=NAVY + (255,), anchor="lm")
        cy -= lb / 2
    sh_ = Image.new("RGBA", (card.width + 80, card.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh_).rounded_rectangle((40, 52, card.width + 40, card.height + 52), radius=34, fill=(0, 0, 0, 150))
    sh_ = sh_.filter(ImageFilter.GaussianBlur(18))
    p = 1 if inst else ease_back(prog(lt, 0.35, 0.45))
    if p <= 0.01: return
    paste(img, sh_, cx, cy + 10, scale=p, rot=rot); paste(img, card, cx, cy, scale=p, rot=rot)

# ---------- brand colour grade: "Berlin Night" (same look on every photo + video) ----------
_SH = np.array([16, 30, 66], np.float32)     # shadows lean navy (the brand background colour)
_HI = np.array([255, 212, 168], np.float32)  # highlights lean warm street-light amber
def grade(a, strength=1.25):
    """a: float32 HxWx3 in 0..255 -> graded float32. Gentle contrast, a bit more colour, navy shadows, amber highlights."""
    x = a / 255.0
    L = (0.299 * x[..., 0] + 0.587 * x[..., 1] + 0.114 * x[..., 2])[..., None]
    x = L + (x - L) * (1 + 0.14 * strength)                         # saturation
    x = 0.5 + (x - 0.5) * (1 + 0.10 * strength)                     # contrast
    ws = (1 - L) ** 2 * 0.22 * strength; wh = L ** 2 * 0.10 * strength
    x = x * (1 - ws - wh) + (_SH / 255) * ws + (_HI / 255) * wh     # split tone
    return np.clip(x * 255, 0, 255)

def grade_img(im, strength=1.0):
    return Image.fromarray(grade(np.asarray(im.convert("RGB")).astype(np.float32), strength).astype(np.uint8))

_GRAIN = None
def grain(img_rgb, n, amp=3.5):
    """Fine film grain on the background (moves every frame). img_rgb: PIL RGB, returns PIL RGB."""
    global _GRAIN
    w, h = img_rgb.size
    if _GRAIN is None or _GRAIN[0].shape != (h, w):
        rng = np.random.default_rng(30)
        _GRAIN = [rng.normal(0, 1, (h, w)).astype(np.float32) for _ in range(4)]
    a = np.asarray(img_rgb).astype(np.float32) + amp * _GRAIN[n % 4][..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def vignette(h, w, k=0.16):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / 1.414
    return (k * np.clip((r - 0.45) / 0.55, 0, 1) ** 1.6)[..., None]
