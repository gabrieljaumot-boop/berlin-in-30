"""Berlin in 30 visual identity: Berlin granite pavement floor, topic colours, logo tile, tile-flip transition."""
import math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageOps
from .common import *
from .pavement_tex import tile_texture
from . import icons

GREY = (200, 200, 206)
TOPICS = {   # colour, icon
    "housing": ((222, 64, 56), "house"), "transport": ((242, 186, 30), "train"), "plans": ((40, 175, 105), "ticket"),
    "money": ((232, 156, 30), "euro"), "rules": ((60, 120, 230), "alert"), "wtf": ((150, 80, 210), "bolt"),
    "city": ((20, 170, 190), "sun"), "news": ((222, 64, 56), "bolt"),
}
# rotating accents so consecutive reels don't all look red
NEWS_ROT = [(222, 64, 56), (20, 170, 190), (150, 80, 210), (60, 120, 230), (232, 120, 30), (40, 175, 105)]
HOT_ROT = [(255, 214, 10), (90, 225, 255), (130, 240, 120), (255, 120, 190), (255, 175, 50)]
# 8-colour wheel: every new reel gets the next colour (sticker, badge, progress bar, transition tiles)
WHEEL = [(222, 64, 56), (255, 140, 30), (255, 214, 10), (40, 175, 105), (20, 170, 190), (60, 120, 230), (150, 80, 210), (240, 90, 160)]
def topic(story):
    _, ic = TOPICS.get(story.get("topic", "news"), TOPICS["news"])
    return WHEEL[story.get("accent_idx", 0) % len(WHEEL)], ic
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
def badge(sz, topic_name, col=None):
    """Topic tile with its icon (used next to the hook sticker)."""
    c, ic = TOPICS.get(topic_name, TOPICS["news"]); c = tuple(col) if col else c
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
