"""Simple flat icons drawn with PIL. Every icon: draw_<name>(size, color) -> RGBA image (size x size)."""
import math
from PIL import Image, ImageDraw

def _canvas(s): im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)

def bike(s, col, t=0.0):
    im, d = _canvas(s); c = col + (255,); w = max(4, s // 22)
    r = s * 0.2; by = s * 0.62; bx, fx = s * 0.24, s * 0.76
    for wx in (bx, fx):
        d.ellipse((wx - r, by - r, wx + r, by + r), outline=c, width=w)
        for k in range(4):
            a = t * 6 + k * math.pi / 4
            d.line((wx - r * .85 * math.cos(a), by - r * .85 * math.sin(a), wx + r * .85 * math.cos(a), by + r * .85 * math.sin(a)), fill=col + (140,), width=max(2, w // 3))
    crank = (s * 0.47, by); seat = (s * 0.4, s * 0.36); head = (s * 0.66, s * 0.33)
    d.line((bx, by, crank[0], crank[1], seat[0], seat[1], bx, by), fill=c, width=w, joint="curve")
    d.line((crank[0], crank[1], head[0], head[1] + s * .06, seat[0], seat[1]), fill=c, width=w, joint="curve")
    d.line((head[0], head[1] + s * .06, fx, by), fill=c, width=w)
    d.line((head[0], head[1], head[0], head[1] + s * .06), fill=c, width=w)
    d.line((head[0] - s * .06, head[1], head[0] + s * .07, head[1] - s * .02), fill=c, width=w)
    d.line((seat[0] - s * .07, seat[1], seat[0] + s * .06, seat[1]), fill=c, width=w + 2)
    return im

def bolt(s, col, t=0.0):
    im, d = _canvas(s)
    pts = [(0.58, 0.02), (0.18, 0.56), (0.45, 0.56), (0.36, 0.98), (0.82, 0.4), (0.55, 0.4), (0.68, 0.02)]
    d.polygon([(x * s, y * s) for x, y in pts], fill=col + (255,)); return im

def house(s, col, t=0.0):
    im, d = _canvas(s); c = col + (255,)
    d.polygon([(s * .5, s * .1), (s * .92, s * .48), (s * .08, s * .48)], fill=c)
    d.rectangle((s * .18, s * .46, s * .82, s * .9), fill=c)
    d.rectangle((s * .42, s * .62, s * .58, s * .9), fill=(0, 0, 0, 0))
    d.rectangle((s * .25, s * .55, s * .36, s * .66), fill=(0, 0, 0, 0)); d.rectangle((s * .64, s * .55, s * .75, s * .66), fill=(0, 0, 0, 0))
    return im

def euro(s, col, t=0.0):
    im, d = _canvas(s); c = col + (255,); w = max(6, s // 9)
    d.arc((s * .18, s * .12, s * .9, s * .88), 50, 310, fill=c, width=w)
    d.line((s * .08, s * .42, s * .62, s * .42), fill=c, width=w // 2 + 2); d.line((s * .08, s * .58, s * .62, s * .58), fill=c, width=w // 2 + 2)
    return im

def train(s, col, t=0.0):
    im, d = _canvas(s); c = col + (255,)
    d.rounded_rectangle((s * .22, s * .08, s * .78, s * .78), radius=int(s * .12), fill=c)
    d.rounded_rectangle((s * .3, s * .18, s * .7, s * .44), radius=int(s * .04), fill=(0, 0, 0, 0))
    for x in (.35, .65): d.ellipse((s * x - s * .05, s * .56, s * x + s * .05, s * .66), fill=(0, 0, 0, 0))
    d.line((s * .32, s * .8, s * .18, s * .95), fill=c, width=max(4, s // 18)); d.line((s * .68, s * .8, s * .82, s * .95), fill=c, width=max(4, s // 18))
    return im

def calendar(s, col, t=0.0):
    im, d = _canvas(s); c = col + (255,); w = max(5, s // 16)
    d.rounded_rectangle((s * .1, s * .18, s * .9, s * .9), radius=int(s * .08), outline=c, width=w)
    d.rectangle((s * .1, s * .18, s * .9, s * .36), fill=c)
    for x in (.3, .7): d.line((s * x, s * .08, s * x, s * .26), fill=c, width=w)
    for i in range(3):
        for j in range(2): d.rectangle((s * (.22 + i * .2), s * (.48 + j * .18), s * (.32 + i * .2), s * (.58 + j * .18)), fill=c)
    return im

def alert(s, col, t=0.0):
    im, d = _canvas(s); c = col + (255,)
    d.polygon([(s * .5, s * .06), (s * .96, s * .9), (s * .04, s * .9)], fill=c)
    d.rectangle((s * .45, s * .32, s * .55, s * .64), fill=(0, 0, 0, 0)); d.ellipse((s * .44, s * .7, s * .56, s * .82), fill=(0, 0, 0, 0))
    return im

def music(s, col, t=0.0):
    im, d = _canvas(s); c = col + (255,)
    d.ellipse((s * .1, s * .62, s * .38, s * .86), fill=c); d.ellipse((s * .58, s * .52, s * .86, s * .76), fill=c)
    d.rectangle((s * .3, s * .14, s * .38, s * .74), fill=c); d.rectangle((s * .78, s * .06, s * .86, s * .64), fill=c)
    d.polygon([(s * .3, s * .14), (s * .86, s * .04), (s * .86, s * .18), (s * .3, s * .28)], fill=c)
    return im

def sun(s, col, t=0.0):
    im, d = _canvas(s); c = col + (255,)
    d.ellipse((s * .3, s * .3, s * .7, s * .7), fill=c)
    for k in range(8):
        a = k * math.pi / 4 + t
        d.line((s * .5 + s * .3 * math.cos(a), s * .5 + s * .3 * math.sin(a), s * .5 + s * .46 * math.cos(a), s * .5 + s * .46 * math.sin(a)), fill=c, width=max(5, s // 14))
    return im

def drop(s, col, t=0.0):
    im, d = _canvas(s); c = col + (255,)
    d.polygon([(s * .5, s * .06), (s * .2, s * .58), (s * .8, s * .58)], fill=c); d.ellipse((s * .2, s * .38, s * .8, s * .94), fill=c)
    return im

def plane(s, col, t=0.0):
    im, d = _canvas(s); c = col + (255,)
    d.polygon([(s * .5, s * .04), (s * .58, s * .38), (s * .95, s * .58), (s * .95, s * .66), (s * .58, s * .56), (s * .56, s * .82), (s * .68, s * .92), (s * .68, s * .97),
               (s * .5, s * .92), (s * .32, s * .97), (s * .32, s * .92), (s * .44, s * .82), (s * .42, s * .56), (s * .05, s * .66), (s * .05, s * .58), (s * .42, s * .38)], fill=c)
    return im

def ticket(s, col, t=0.0):
    im, d = _canvas(s); c = col + (255,)
    d.rounded_rectangle((s * .06, s * .26, s * .94, s * .74), radius=int(s * .06), fill=c)
    for y in (.26, .74): d.ellipse((s * .6 - s * .06, s * y - s * .06, s * .6 + s * .06, s * y + s * .06), fill=(0, 0, 0, 0))
    for k in range(5): d.rectangle((s * .595, s * (.34 + k * .07), s * .605, s * (.37 + k * .07)), fill=(0, 0, 0, 0))
    return im

def people(s, col, t=0.0):
    im, d = _canvas(s); c = col + (255,)
    for cx, r in ((.32, .13), (.68, .13)):
        d.ellipse((s * (cx - r), s * .14, s * (cx + r), s * (.14 + 2 * r)), fill=c)
        d.pieslice((s * (cx - .22), s * .48, s * (cx + .22), s * 1.2), 180, 360, fill=c)
    return im

def arrow_up(s, col, t=0.0):
    im, d = _canvas(s); c = col + (255,)
    d.polygon([(s * .5, s * .06), (s * .9, s * .5), (s * .64, s * .5), (s * .64, s * .94), (s * .36, s * .94), (s * .36, s * .5), (s * .1, s * .5)], fill=c); return im

def arrow_down(s, col, t=0.0):
    return arrow_up(s, col, t).rotate(180)

def poop(s, col=(120, 72, 40), t=0.0):
    im, d = _canvas(s); c = (124, 78, 44, 255); dk = (90, 55, 30, 255)
    for (x0, y0, x1, y1) in ((.12, .62, .88, .92), (.2, .4, .8, .68), (.3, .2, .7, .46)):
        d.ellipse((s * x0, s * y0, s * x1, s * y1), fill=c, outline=dk, width=max(3, s // 40))
    d.polygon([(s * .5, s * .04), (s * .38, s * .26), (s * .62, s * .26)], fill=c)
    for ex in (.4, .6):
        d.ellipse((s * (ex - .07), s * .5, s * (ex + .07), s * .64), fill=(255, 255, 255, 255))
        d.ellipse((s * (ex - .03), s * .54, s * (ex + .03), s * .61), fill=(20, 20, 20, 255))
    d.arc((s * .38, s * .66, s * .62, s * .84), 20, 160, fill=(20, 20, 20, 255), width=max(3, s // 30))
    return im

def flag_cl(s, col=None, t=0.0):
    """Chilean flag (full colour, waving). Ignores col."""
    w, h = int(s * 0.92), int(s * 0.61)
    fl = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(fl)
    d.rectangle((0, 0, w, h // 2), fill=(255, 255, 255, 255)); d.rectangle((0, h // 2, w, h), fill=(213, 43, 30, 255))
    d.rectangle((0, 0, h // 2, h // 2), fill=(0, 57, 166, 255))
    cx, cy, R = h / 4, h / 4, h * 0.13
    d.polygon([(cx + (R if k % 2 == 0 else R * 0.38) * math.sin(k * math.pi / 5), cy - (R if k % 2 == 0 else R * 0.38) * math.cos(k * math.pi / 5)) for k in range(10)], fill=(255, 255, 255, 255))
    d.rectangle((0, 0, w - 1, h - 1), outline=(0, 0, 0, 90), width=max(2, s // 90))
    im, _ = _canvas(s); amp = s * 0.035
    for x in range(w):
        dy = amp * math.sin(x / w * 2 * math.pi * 1.2 - t * 7) * (x / w)
        im.alpha_composite(fl.crop((x, 0, x + 1, h)), (int((s - w) / 2) + x, int((s - h) / 2 + dy)))
    return im

def flag_mx(s, col=None, t=0.0):
    """Mexican flag (full colour, waving; simplified round emblem over a green wreath). Ignores col."""
    w, h = int(s * 0.92), int(s * 0.53)
    fl = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(fl)
    d.rectangle((0, 0, w // 3, h), fill=(0, 104, 71, 255)); d.rectangle((w // 3, 0, 2 * w // 3, h), fill=(255, 255, 255, 255))
    d.rectangle((2 * w // 3, 0, w, h), fill=(206, 17, 38, 255))
    cx, cy, R = w / 2, h / 2, h * 0.25
    lw = max(2, int(R * 0.2))
    d.arc((cx - R, cy - R, cx + R, cy + R), 15, 165, fill=(0, 104, 71, 255), width=lw)             # wreath
    d.ellipse((cx - R * 0.62, cy - R * 0.78, cx + R * 0.62, cy + R * 0.46), fill=(150, 98, 44, 255))  # emblem
    d.ellipse((cx - R * 0.36, cy - R * 0.52, cx + R * 0.36, cy + R * 0.2), fill=(196, 150, 60, 255))
    d.rectangle((0, 0, w - 1, h - 1), outline=(0, 0, 0, 90), width=max(2, s // 90))
    im, _ = _canvas(s); amp = s * 0.035
    for x in range(w):
        dy = amp * math.sin(x / w * 2 * math.pi * 1.2 - t * 7) * (x / w)
        im.alpha_composite(fl.crop((x, 0, x + 1, h)), (int((s - w) / 2) + x, int((s - h) / 2 + dy)))
    return im

def flag_in(s, col=None, t=0.0):
    """Indian flag (full colour, waving; saffron/white/green with the navy 24-spoke Ashoka Chakra). Ignores col."""
    w, h = int(s * 0.92), int(s * 0.61)
    fl = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(fl)
    d.rectangle((0, 0, w, h // 3), fill=(255, 153, 51, 255)); d.rectangle((0, h // 3, w, 2 * h // 3), fill=(255, 255, 255, 255))
    d.rectangle((0, 2 * h // 3, w, h), fill=(19, 136, 8, 255))
    cx, cy, R = w / 2, h / 2, h * 0.14
    navy = (0, 0, 128, 255); lw = max(1, int(R * 0.12))
    d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=navy, width=lw)
    for k in range(24):
        a = k * math.pi / 12
        d.line((cx, cy, cx + R * math.cos(a), cy + R * math.sin(a)), fill=navy, width=max(1, lw // 2))
    d.ellipse((cx - R * 0.2, cy - R * 0.2, cx + R * 0.2, cy + R * 0.2), fill=navy)
    d.rectangle((0, 0, w - 1, h - 1), outline=(0, 0, 0, 90), width=max(2, s // 90))
    im, _ = _canvas(s); amp = s * 0.035
    for x in range(w):
        dy = amp * math.sin(x / w * 2 * math.pi * 1.2 - t * 7) * (x / w)
        im.alpha_composite(fl.crop((x, 0, x + 1, h)), (int((s - w) / 2) + x, int((s - h) / 2 + dy)))
    return im

def flag_ge(s, col=None, t=0.0):
    """Georgian flag (full colour, waving; white, red St George's cross, four small red crosses). Ignores col."""
    w, h = int(s * 0.92), int(s * 0.61)
    red = (218, 41, 28, 255)
    fl = Image.new("RGBA", (w, h), (255, 255, 255, 255)); d = ImageDraw.Draw(fl)
    b = h * 0.1                                    # half the width of the big cross (1/5 of the height)
    d.rectangle((w / 2 - b, 0, w / 2 + b, h), fill=red); d.rectangle((0, h / 2 - b, w, h / 2 + b), fill=red)
    R, k = h * 0.115, h * 0.036
    for cx in ((w / 2 - b) / 2, w - (w / 2 - b) / 2):
        for cy in ((h / 2 - b) / 2, h - (h / 2 - b) / 2):
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):      # each arm widens slightly towards its end
                px, py = -dy, dx
                d.polygon([(cx + px * k * .7, cy + py * k * .7), (cx + dx * R + px * k * 1.3, cy + dy * R + py * k * 1.3),
                           (cx + dx * R - px * k * 1.3, cy + dy * R - py * k * 1.3), (cx - px * k * .7, cy - py * k * .7)], fill=red)
            d.rectangle((cx - k, cy - k, cx + k, cy + k), fill=red)
    d.rectangle((0, 0, w - 1, h - 1), outline=(0, 0, 0, 90), width=max(2, s // 90))
    im, _ = _canvas(s); amp = s * 0.035
    for x in range(w):
        dy = amp * math.sin(x / w * 2 * math.pi * 1.2 - t * 7) * (x / w)
        im.alpha_composite(fl.crop((x, 0, x + 1, h)), (int((s - w) / 2) + x, int((s - h) / 2 + dy)))
    return im

def flag_tr(s, col=None, t=0.0):
    """Turkish flag (full colour, waving; white crescent + star on red, official proportions). Ignores col."""
    w, h = int(s * 0.92), int(s * 0.61); K = 3     # crescent + star are drawn at 3x, then scaled down
    red, white = (227, 10, 23, 255), (255, 255, 255, 255)
    big = Image.new("RGBA", (w * K, h * K), red); d = ImageDraw.Draw(big); G = h * K; cy = G / 2
    disc = lambda cx, r, c: d.ellipse((cx * G - r * G, cy - r * G, cx * G + r * G, cy + r * G), fill=c)
    disc(0.5, 0.25, white); disc(0.5625, 0.2, red)
    sx, R = 0.8208 * G, 0.125 * G                  # one star point faces the crescent
    d.polygon([(sx + (R if k % 2 == 0 else R * 0.382) * math.cos(math.pi + k * math.pi / 5),
                cy + (R if k % 2 == 0 else R * 0.382) * math.sin(math.pi + k * math.pi / 5)) for k in range(10)], fill=white)
    fl = big.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(fl)
    d.rectangle((0, 0, w - 1, h - 1), outline=(0, 0, 0, 90), width=max(2, s // 90))
    im, _ = _canvas(s); amp = s * 0.035
    for x in range(w):
        dy = amp * math.sin(x / w * 2 * math.pi * 1.2 - t * 7) * (x / w)
        im.alpha_composite(fl.crop((x, 0, x + 1, h)), (int((s - w) / 2) + x, int((s - h) / 2 + dy)))
    return im

ICONS = {k: v for k, v in globals().items() if callable(v) and not k.startswith("_")}
