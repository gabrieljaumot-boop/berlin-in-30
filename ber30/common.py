"""Shared paths, constants, drawing helpers."""
import math, os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.environ.get("BER30_MODELS", os.path.join(ROOT, "models"))
CACHE = os.environ.get("BER30_CACHE", os.path.join(ROOT, "cache"))
ANTON = os.path.join(ROOT, "assets/fonts/Anton-Regular.ttf")
MONT = os.path.join(ROOT, "assets/fonts/Montserrat[wght].ttf")

W, H, FPS = 1080, 1920, 30
OFFSET = 0.2      # voice starts 0.2 s into the video
TAIL = 0.6        # seconds after the last word

NAVY = (13, 18, 34); RED = (230, 52, 45); YEL = (255, 210, 63); WHITE = (255, 255, 255)
GREY = (120, 130, 150); GREEN = (70, 220, 140); SOFT = (205, 210, 225)
COLORS = {"red": RED, "yellow": YEL, "white": WHITE, "green": GREEN, "grey": GREY, "navy": NAVY}

_fc = {}
def font(path, size, weight=None):
    k = (path, size, weight)
    if k not in _fc:
        f = ImageFont.truetype(path, size)
        if weight:
            try: f.set_variation_by_name(weight)
            except Exception: pass
        _fc[k] = f
    return _fc[k]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_back(x):
    x = clamp(x); c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def prog(t, a, d): return clamp((t - a) / d)

def text_layer(text, f, fill, stroke=0, stroke_fill=(0, 0, 0)):
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    l, t, r, b = tmp.textbbox((0, 0), text, font=f, stroke_width=stroke)
    im = Image.new("RGBA", (max(1, r - l + 8), max(1, b - t + 8)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - l, 4 - t), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im

def paste(img, layer, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
    if alpha <= 0.01 or scale <= 0.01: return
    if abs(scale - 1) > 0.005:
        layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.BICUBIC)
    if abs(rot) > 0.05:
        layer = layer.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 0.999:
        a = layer.getchannel("A").point(lambda v: int(v * alpha)); layer.putalpha(a)
    img.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))

def fit_font(s, path, size, max_w, weight=None, min_size=40):
    """Largest font size <= size whose rendering of s fits max_w."""
    while size > min_size:
        f = font(path, size, weight)
        l, t, r, b = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textbbox((0, 0), s, font=f)
        if r - l <= max_w: return f
        size -= 6
    return font(path, min_size, weight)

def text(img, s, f, cx, cy, fill=WHITE, scale=1.0, alpha=1.0, stroke=0, rot=0.0, stroke_fill=(0, 0, 0)):
    paste(img, text_layer(s, f, fill, stroke, stroke_fill), cx, cy, scale, alpha, rot)

def pill(img, s, cx, cy, bg, fg, size=46, alpha=1.0, scale=1.0, pad=(34, 16), max_w=960):
    f = fit_font(s, MONT, size, max_w - 2 * pad[0], "Black", 28)
    tl = text_layer(s, f, fg)
    w, h = tl.width + pad[0] * 2, tl.height + pad[1] * 2
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=bg + (255,))
    lay.alpha_composite(tl, (pad[0], pad[1]))
    paste(img, lay, cx, cy, scale, alpha)

def wrap(s, f, max_w):
    words, lines, cur = s.split(), [], ""
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    for w in words:
        t = (cur + " " + w).strip()
        if d.textbbox((0, 0), t, font=f)[2] <= max_w or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines
