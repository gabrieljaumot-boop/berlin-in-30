import math
from PIL import Image, ImageDraw, ImageFilter

INK = (28, 30, 40); RED = (230, 52, 45); WHITE = (255, 255, 255)
FUR = (150, 98, 58); FUR_D = (104, 64, 36); FUR_L = (222, 182, 136); PAD = (92, 56, 34); SCARF = (220, 38, 44)
EYE = (34, 24, 30); EAR_IN = (236, 168, 150)
GOLD = (245, 192, 60); NEON = (120, 255, 90); PINK = (255, 70, 170)

# Clothes (outfit -> body colour, sleeve colour, sleeve length 1 = long / 0.55 = short, cuff colour, keeps the Berlin scarf?)
WEAR = {
    "indian": dict(body=(18, 128, 136), sleeve=(18, 128, 136), long=1, cuff=GOLD, scarf=False),   # festive kurta + marigold garland
    "party":  dict(body=(22, 22, 28), sleeve=(22, 22, 28), long=0.55, cuff=None, scarf=False),    # all-black Berlin club look
    "chef":   dict(body=(250, 250, 250), sleeve=(250, 250, 250), long=1, cuff=(220, 220, 225), scarf=False),
    "office": dict(body=(32, 52, 104), sleeve=(32, 52, 104), long=1, cuff=WHITE, scarf=False),    # blazer, shirt + tie, glasses
    "puffer": dict(body=(214, 40, 46), sleeve=(214, 40, 46), long=1, cuff=(150, 20, 28), scarf=True),
    "football": dict(body=(240, 240, 240), sleeve=(240, 240, 240), long=0.55, cuff=RED, scarf=True),
}

def _arm(d, x0, y0, ang, length, w, sc, sleeve=None, long=1, cuff=None):
    """Tapered two-segment arm with a cartoon paw. sleeve: clothes colour on the upper (and lower if long) segment."""
    a1 = math.radians(ang); a2 = math.radians(ang + 25 * (1 if ang < 90 else -1))
    x1, y1 = x0 + length * 0.55 * math.cos(a1), y0 - length * 0.55 * math.sin(a1)
    x2, y2 = x1 + length * 0.5 * math.cos(a2), y1 - length * 0.5 * math.sin(a2)
    c1 = sleeve or FUR; c2 = sleeve if (sleeve and long >= 1) else FUR
    for col, extra in ((INK, 6 * sc), (None, 0)):
        d.line((x0, y0, x1, y1), fill=col or c1, width=int(w * 1.15 + extra), joint="curve")
        d.line((x1, y1, x2, y2), fill=col or c2, width=int(w * 0.85 + extra), joint="curve")
        r = (w * 1.15 + extra) / 2; d.ellipse((x1 - r * 0.9, y1 - r * 0.9, x1 + r * 0.9, y1 + r * 0.9), fill=col or c1)
    if sleeve and cuff:     # cuff band where the sleeve ends
        ex, ey = (x2, y2) if long >= 1 else (x1, y1)
        r = w * (0.5 if long >= 1 else 0.62)
        d.ellipse((ex - r, ey - r, ex + r, ey + r), fill=cuff, outline=INK, width=int(3 * sc))
    r = w * 1.15
    ux, uy = math.cos(a2), -math.sin(a2)
    px, py = -uy, ux
    cx_, cy_ = x2 + ux * r * 0.4, y2 + uy * r * 0.4
    d.ellipse((cx_ - r, cy_ - r, cx_ + r, cy_ + r), fill=FUR, outline=INK, width=int(4 * sc))     # paw
    d.ellipse((cx_ - r * 0.45, cy_ - r * 0.35, cx_ + r * 0.45, cy_ + r * 0.45), fill=PAD)
    for k in (-1, 0, 1):
        tx, ty = cx_ + ux * r * 0.55 + px * r * 0.45 * k, cy_ + uy * r * 0.55 + py * r * 0.45 * k
        d.ellipse((tx - r * 0.17, ty - r * 0.17, tx + r * 0.17, ty + r * 0.17), fill=PAD)
    return (cx_, cy_), (x2, y2)

def _cute_eye(d, x, y, er, look, blink, sc, big=1.0, extra=False):
    """Big glossy dark eye with two highlights (the cute default)."""
    rw, rh = er * 0.86 * big, er * 1.06 * big
    x += look[0] * er * 0.22; y += look[1] * er * 0.18
    if blink > 0.6:
        d.arc((x - rw, y - rh * 0.5, x + rw, y + rh * 0.7), 20, 160, fill=INK, width=int(8 * sc)); return
    h = rh * (1 - 0.92 * blink)
    d.ellipse((x - rw, y - h, x + rw, y + h), fill=EYE)
    d.ellipse((x - rw * 0.7, y + h * 0.05, x + rw * 0.7, y + h * 0.85), fill=(70, 46, 48))        # warm lower iris
    hr = rw * 0.42
    d.ellipse((x + rw * 0.05, y - h * 0.62, x + rw * 0.05 + hr * 2, y - h * 0.62 + hr * 2 * (1 - blink)), fill=WHITE)
    d.ellipse((x - rw * 0.55, y + h * 0.28, x - rw * 0.55 + hr * 0.7, y + h * 0.28 + hr * 0.7), fill=WHITE)
    if extra:   # "aww": a third sparkle
        d.ellipse((x + rw * 0.35, y + h * 0.35, x + rw * 0.35 + hr * 0.45, y + h * 0.35 + hr * 0.45), fill=WHITE)

def _closed(d, x, y, er, sc, up=True):
    """^ (happy) or a down-curved closed lid (sleepy)."""
    if up: d.arc((x - er, y - er * 0.4, x + er, y + er * 1.4), 200, 340, fill=INK, width=int(9 * sc))
    else:  d.arc((x - er, y - er * 0.9, x + er, y + er * 0.5), 20, 160, fill=INK, width=int(8 * sc))

def _blush(im, cx, ey, er, tw, sc, strength, col=(240, 110, 120)):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for side in (-1, 1):
        bx, by = cx + side * tw * 0.30, ey + er * 1.45
        d.ellipse((bx - 21 * sc, by - 10 * sc, bx + 21 * sc, by + 10 * sc), fill=col + (int(255 * strength),))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3 * sc)))

def draw_bear(size=320, mouth=0.0, blink=0.0, arms=(215, -35), look=(0.0, 0.0), brows=0.0, squash=0.0, smile=0.6, eyes="normal", sweat=0.0, outline=True, t=0.0, wear=None):
    """Return an RGBA image of Bärli, the Berlin bear. Same API as the old Panot so every pose/emotion/move works.
    size = body width in px. arms: angles in degrees (0 = right, 90 = up). mouth 0..1; blink 0..1; look -1..1; brows -1..1.
    wear: clothes from WEAR (indian, party, chef, office, puffer, football); hats are drawn by fx.outfit."""
    sc = size / 320
    W = WEAR.get(wear) if wear else None
    Wd, Hd = int(size * 2.1), int(size * 1.85)
    im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    tw = size * (1 + 0.06 * squash); th = size * (1 - 0.06 * squash)
    cx = Wd / 2; top = Hd * 0.08 + (size - th)
    L, R, T, B = cx - tw / 2, cx + tw / 2, top, top + th
    ow = int(5 * sc)
    # shadow on floor
    sh = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((cx - tw * 0.55, B + size * 0.36, cx + tw * 0.55, B + size * 0.48), fill=(0, 0, 0, 90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10 * sc)))
    # legs + red sneakers (short, chubby legs)
    for lx in (cx - tw * 0.19, cx + tw * 0.19):
        d.line((lx, B - 5, lx, B + size * 0.3), fill=INK, width=int(64 * sc))
        d.line((lx, B - 5, lx, B + size * 0.3), fill=FUR_D, width=int(56 * sc))
        sx = lx + (10 if lx > cx else -10) * sc
        d.rounded_rectangle((sx - 36 * sc, B + size * 0.26, sx + 36 * sc, B + size * 0.38), radius=int(18 * sc), fill=RED, outline=INK, width=int(4 * sc))
        d.rounded_rectangle((sx - 38 * sc, B + size * 0.355, sx + 38 * sc, B + size * 0.39), radius=int(8 * sc), fill=WHITE, outline=INK, width=int(3 * sc))
        d.ellipse((sx - 22 * sc, B + size * 0.278, sx - 7 * sc, B + size * 0.305), fill=(255, 160, 150))
    # body + belly (or clothes)
    body = (cx - tw * 0.43, T + th * 0.50, cx + tw * 0.43, B + th * 0.10)
    d.ellipse(body, fill=W["body"] if W else FUR, outline=INK, width=ow)
    if not W:
        d.ellipse((cx - tw * 0.26, T + th * 0.68, cx + tw * 0.26, B + th * 0.05), fill=FUR_L)
    else:
        _clothes(d, wear, cx, T, B, tw, th, sc)
    # ears (round, pink inside)
    for side in (-1, 1):
        ex_, ey_, r = cx + side * tw * 0.33, T + th * 0.02, tw * 0.14
        d.ellipse((ex_ - r, ey_ - r, ex_ + r, ey_ + r), fill=FUR, outline=INK, width=ow)
        r2 = r * 0.56; d.ellipse((ex_ - r2, ey_ - r2 + 3 * sc, ex_ + r2, ey_ + r2 + 3 * sc), fill=EAR_IN)
    # head (bigger = cuter)
    d.ellipse((cx - tw * 0.47, T - th * 0.07, cx + tw * 0.47, T + th * 0.68), fill=FUR, outline=INK, width=ow)
    # little hair curl on top
    d.arc((cx - tw * 0.045, T - th * 0.15, cx + tw * 0.035, T - th * 0.07), 150, 440, fill=INK, width=int(5 * sc))
    d.line((cx - tw * 0.005, T - th * 0.07, cx + tw * 0.01, T - th * 0.045), fill=INK, width=int(5 * sc))
    # neck piece: Berlin scarf, marigold garland, bow tie...
    if not W or W["scarf"]:
        d.rounded_rectangle((cx - tw * 0.34, T + th * 0.63, cx + tw * 0.34, T + th * 0.74), radius=int(16 * sc), fill=SCARF, outline=INK, width=ow)
        d.line((cx - tw * 0.31, T + th * 0.685, cx + tw * 0.31, T + th * 0.685), fill=WHITE, width=int(7 * sc))
        d.polygon([(cx + tw * 0.13, T + th * 0.70), (cx + tw * 0.25, T + th * 0.70), (cx + tw * 0.29, T + th * 0.92), (cx + tw * 0.16, T + th * 0.90)], fill=SCARF, outline=INK)
        d.line((cx + tw * 0.20, T + th * 0.77, cx + tw * 0.23, T + th * 0.85), fill=WHITE, width=int(6 * sc))
    else:
        _neck(d, wear, cx, T, tw, th, sc)
    # muzzle + nose
    d.ellipse((cx - tw * 0.15, T + th * 0.39, cx + tw * 0.15, T + th * 0.60), fill=FUR_L, outline=INK, width=int(3 * sc))
    d.rounded_rectangle((cx - tw * 0.06, T + th * 0.405, cx + tw * 0.06, T + th * 0.458), radius=int(9 * sc), fill=INK)
    d.ellipse((cx - tw * 0.03, T + th * 0.41, cx + tw * 0.0, T + th * 0.425), fill=(130, 130, 140))
    # eyes (expressions)
    ey = T + th * 0.29; ex = tw * 0.19; er = tw * 0.095
    happy_face = eyes in ("happy", "heart", "star", "euro", "laugh", "wink", "yum", "party", "aww", "cheeky", "shy") or smile > 0.85
    _blush(im, cx, ey, er, tw, sc, 0.85 if happy_face else 0.45, (120, 170, 255) if eyes == "cold" else (240, 110, 120))
    d = ImageDraw.Draw(im)
    if eyes == "shock": er *= 1.25
    for side in (-1, 1):
        x = cx + side * ex
        if eyes in ("happy", "yum", "party"):
            _closed(d, x, ey, er, sc)
        elif eyes == "sleepy":
            _closed(d, x, ey + er * 0.2, er, sc, up=False)
        elif eyes in ("euro", "heart", "star"):
            d.ellipse((x - er, ey - er, x + er, ey + er), fill=WHITE, outline=INK, width=int(4 * sc))
            pulse = 1 + 0.12 * math.sin(t * 12)
            col = {"euro": (40, 170, 90), "heart": (230, 52, 70), "star": (245, 185, 30)}[eyes]
            r = er * 0.78 * pulse
            if eyes == "heart":
                d.ellipse((x - r, ey - r * 0.75, x, ey + r * 0.15), fill=col); d.ellipse((x, ey - r * 0.75, x + r, ey + r * 0.15), fill=col)
                d.polygon([(x - r * 0.98, ey - r * 0.2), (x + r * 0.98, ey - r * 0.2), (x, ey + r * 0.95)], fill=col)
            elif eyes == "star":
                pts = []
                for k in range(10):
                    rr = r if k % 2 == 0 else r * 0.45; aa = -math.pi / 2 + k * math.pi / 5
                    pts.append((x + rr * math.cos(aa), ey + rr * math.sin(aa)))
                d.polygon(pts, fill=col)
            else:
                d.ellipse((x - r, ey - r, x + r, ey + r), fill=col)
                d.arc((x - r * 0.55, ey - r * 0.55, x + r * 0.55, ey + r * 0.55), 50, 310, fill=WHITE, width=int(5 * sc))
                d.line((x - r * 0.75, ey - r * 0.12, x + r * 0.2, ey - r * 0.12), fill=WHITE, width=int(4 * sc))
                d.line((x - r * 0.75, ey + r * 0.15, x + r * 0.2, ey + r * 0.15), fill=WHITE, width=int(4 * sc))
        elif eyes in ("wink", "cheeky") and side == 1:
            d.arc((x - er, ey - er * 0.2, x + er, ey + er * 1.0), 200, 340, fill=INK, width=int(9 * sc))
        elif eyes in ("laugh", "cold"):     # > <
            s_ = -side
            d.line((x + s_ * er * 0.7, ey - er * 0.5, x - s_ * er * 0.6, ey), fill=INK, width=int(9 * sc))
            d.line((x + s_ * er * 0.7, ey + er * 0.5, x - s_ * er * 0.6, ey), fill=INK, width=int(9 * sc))
        elif eyes == "dizzy":
            pts = [(x + er * 0.08 * a * math.cos(a + t * 8 * side), ey + er * 0.08 * a * math.sin(a + t * 8 * side)) for a in [i * 0.35 for i in range(36)]]
            d.line(pts, fill=INK, width=int(6 * sc), joint="curve")
        elif eyes in ("smug", "grumpy"):     # half-closed lids
            _cute_eye(d, x, ey, er, (0, 0.3), 0, sc)
            lid = ey + (er * 0.05 if eyes == "smug" else -er * 0.1)
            d.rectangle((x - er * 1.2, ey - er * 1.5, x + er * 1.2, lid), fill=FUR)
            if eyes == "grumpy": d.line((x - er * 0.95, lid, x + er * 0.95, lid), fill=INK, width=int(8 * sc))
            else: d.arc((x - er * 0.95, lid - er * 0.5, x + er * 0.95, lid + er * 0.5), 0, 180, fill=INK, width=int(8 * sc))
        elif eyes == "cool":
            pass   # sunglasses drawn after the loop
        elif eyes == "shock":
            open_h = er * (1 - 0.92 * blink)
            d.ellipse((x - er, ey - open_h, x + er, ey + open_h), fill=WHITE, outline=INK, width=int(4 * sc))
            if blink < 0.7:
                pr2 = er * 0.32
                pxp, pyp = x + look[0] * er * 0.38, ey + look[1] * er * 0.3
                d.ellipse((pxp - pr2, pyp - pr2 * (1 - blink), pxp + pr2, pyp + pr2 * (1 - blink)), fill=INK)
                d.ellipse((pxp + pr2 * 0.1, pyp - pr2 * 0.6, pxp + pr2 * 0.5, pyp - pr2 * 0.2), fill=WHITE)
        elif eyes == "shy":
            _cute_eye(d, x, ey, er, (-0.6, 0.8), blink, sc)
        elif eyes == "aww":
            _cute_eye(d, x, ey, er, (0, 0), blink, sc, big=1.22, extra=True)
        else:
            _cute_eye(d, x, ey, er, look, blink, sc)
        # brows only when they say something (cleaner, cuter face)
        b = brows
        if eyes == "grumpy": b = min(b, -0.9)
        if eyes == "shy": b = min(b, -0.5)
        if abs(b) > 0.3 or eyes == "shock":
            by = ey - er * 1.15 - 8 * sc - max(b, 0) * 12 * sc
            tilt = (-b if b < 0 else 0) * 13 * sc * (-1 if eyes in ("sad", "shy") else 1)
            xi, xo = x - side * er * 0.7, x + side * er * 0.7
            d.line((xo, by - tilt * 0.3, xi, by + tilt), fill=INK, width=int(7 * sc))
    if eyes == "cool":
        gy = ey; gw = er * 1.25
        for side in (-1, 1):
            x = cx + side * ex
            d.rounded_rectangle((x - gw, gy - gw * 0.7, x + gw, gy + gw * 0.7), radius=int(gw * 0.45), fill=(15, 15, 20), outline=INK, width=int(4 * sc))
            d.line((x - gw * 0.55, gy - gw * 0.3, x - gw * 0.1, gy - gw * 0.3), fill=(200, 200, 220), width=int(5 * sc))
        d.line((cx - ex + gw, gy - gw * 0.3, cx + ex - gw, gy - gw * 0.3), fill=(15, 15, 20), width=int(8 * sc))
    elif wear == "office":    # round reading glasses
        for side in (-1, 1):
            x = cx + side * ex; gr = er * 1.3
            d.ellipse((x - gr, ey - gr, x + gr, ey + gr), outline=INK, width=int(5 * sc))
        d.arc((cx - ex + er * 1.3, ey - er * 0.6, cx + ex - er * 1.3, ey + er * 0.6), 200, 340, fill=INK, width=int(5 * sc))
    if eyes in ("laugh", "sad", "aww"):
        for side in (-1, 1):
            tx = cx + side * (ex + er * 0.9); ty = ey + er * 0.9 + ((t * 120 % 40) if eyes != "aww" else 0) * sc
            d.ellipse((tx - 8 * sc, ty - 8 * sc, tx + 8 * sc, ty + 12 * sc), fill=(120, 190, 255), outline=INK, width=int(2 * sc))
    if eyes == "shy":         # little blush hatching
        for side in (-1, 1):
            bx, by = cx + side * tw * 0.30, ey + er * 1.45
            for k in (-1, 0, 1):
                d.line((bx + k * 11 * sc - 4 * sc, by + 6 * sc, bx + k * 11 * sc + 4 * sc, by - 6 * sc), fill=(200, 60, 80), width=int(3 * sc))
    # sweat drop (worried)
    if sweat > 0.05:
        sx, sy = cx + tw * 0.40, T + th * 0.14 + 6 * sc * math.sin(t * 5)
        rr = 14 * sc * sweat
        d.polygon([(sx, sy - rr * 1.8), (sx - rr, sy), (sx + rr, sy)], fill=(120, 190, 255))
        d.ellipse((sx - rr, sy - rr, sx + rr, sy + rr), fill=(120, 190, 255), outline=INK, width=int(3 * sc))
    # mouth (under the nose)
    my = T + th * 0.52; mw = tw * 0.09 * (1 - 0.25 * mouth); mh = 5 * sc + tw * 0.085 * mouth
    if eyes == "shock": mw *= 0.8; mh = max(mh, tw * 0.08)
    if eyes in ("laugh", "party"): mw = tw * 0.11; mh = max(mh, tw * 0.10)
    if eyes in ("aww", "sleepy") and mouth < 0.3: mw, mh = tw * 0.035, tw * 0.045
    if eyes == "cool" and mouth < 0.06: smile = 1.0
    m0 = T + th * 0.475
    d.line((cx, T + th * 0.455, cx, m0), fill=INK, width=int(4 * sc))
    if eyes == "cold":        # chattering teeth
        jit = 2 * sc * math.sin(t * 60)
        d.rounded_rectangle((cx - tw * 0.085, my - tw * 0.03 + jit, cx + tw * 0.085, my + tw * 0.035 + jit), radius=int(6 * sc), fill=WHITE, outline=INK, width=int(4 * sc))
        for k in (-1, 0, 1): d.line((cx + k * tw * 0.04, my - tw * 0.03 + jit, cx + k * tw * 0.04, my + tw * 0.035 + jit), fill=INK, width=int(2 * sc))
    elif eyes in ("yum", "cheeky") and mouth < 0.25:      # ω mouth + tongue out
        mw2 = tw * 0.065
        d.arc((cx - mw2 * 2, m0 - mw2 * 0.7, cx, m0 + mw2 * 0.7), 0, 180, fill=INK, width=int(5 * sc))
        d.arc((cx, m0 - mw2 * 0.7, cx + mw2 * 2, m0 + mw2 * 0.7), 0, 180, fill=INK, width=int(5 * sc))
        tx_ = cx + (mw2 * 0.9 if eyes == "yum" else 0)
        d.chord((tx_ - mw2 * 0.75, m0 - mw2 * 0.3, tx_ + mw2 * 0.75, m0 + mw2 * 1.9), 0, 180, fill=(240, 100, 120), outline=INK, width=int(3 * sc))
        d.line((tx_, m0 + mw2 * 0.6, tx_, m0 + mw2 * 1.2), fill=(200, 60, 85), width=int(2 * sc))
    elif mouth > 0.06 or eyes in ("shock", "laugh", "party", "aww", "sleepy"):
        d.rounded_rectangle((cx - mw, my - mh * 0.45, cx + mw, my + mh * 0.55), radius=int(min(mw, mh) * 0.5 + 2), fill=(120, 25, 35), outline=INK, width=int(4 * sc))
        if mh > 14 * sc:
            d.ellipse((cx - mw * 0.55, my + mh * 0.1, cx + mw * 0.55, my + mh * 0.52), fill=(235, 95, 105))
    elif eyes == "smug":      # one-sided smirk
        d.arc((cx - mw * 0.4, m0 - mw * 0.9, cx + mw * 1.6, m0 + mw * 0.6), 10, 120, fill=INK, width=int(6 * sc))
    elif eyes == "grumpy":
        d.line((cx - mw, m0 + mw * 0.45, cx + mw, m0 + mw * 0.35), fill=INK, width=int(6 * sc))
    elif smile < 0:
        d.arc((cx - mw, m0 + mw * 0.2, cx + mw, m0 + mw * 1.1), 200, 340, fill=INK, width=int(6 * sc))
    else:                     # cute ω smile
        mw2 = tw * 0.06 * (0.8 + 0.4 * smile)
        d.arc((cx - mw2 * 2, m0 - mw2 * 0.8, cx, m0 + mw2 * 0.8), 0, 180, fill=INK, width=int(5 * sc))
        d.arc((cx, m0 - mw2 * 0.8, cx + mw2 * 2, m0 + mw2 * 0.8), 0, 180, fill=INK, width=int(5 * sc))
    # arms on top
    w = 32 * sc
    paws = []
    for side, ang in ((-1, arms[0]), (1, arms[1])):
        x0 = cx + side * tw * 0.35
        paws.append(_arm(d, x0, T + th * 0.78, ang, size * 0.40, w, sc,
                         sleeve=W["sleeve"] if W else None, long=W["long"] if W else 1, cuff=W["cuff"] if W else None))
    if wear == "party":       # neon glow-stick bracelets
        for (px_, py_), (wx, wy), col in zip([p[0] for p in paws], [p[1] for p in paws], (NEON, PINK)):
            r = w * 0.62
            d.ellipse((wx - r, wy - r, wx + r, wy + r), outline=col, width=int(8 * sc))
    if outline:   # white sticker outline
        a = im.getchannel("A").point(lambda v: 255 if v > 140 else 0)
        big = a.filter(ImageFilter.MaxFilter(int(9 * sc) | 1)).filter(ImageFilter.GaussianBlur(1))
        st = Image.new("RGBA", im.size, (255, 255, 255, 0)); st.putalpha(big)
        st.alpha_composite(im); im = st
    return im

def _clothes(d, wear, cx, T, B, tw, th, sc):
    """Details on the torso (the body ellipse is already filled with the clothes colour)."""
    top, bot = T + th * 0.72, B + th * 0.06
    if wear == "indian":      # kurta: gold embroidered placket + hem
        d.line((cx, top, cx, bot - th * 0.05), fill=GOLD, width=int(9 * sc))
        for k in range(4):
            y = top + th * 0.06 + k * th * 0.07
            d.ellipse((cx - 6 * sc, y - 6 * sc, cx + 6 * sc, y + 6 * sc), fill=(255, 235, 150), outline=INK, width=max(1, int(2 * sc)))
        d.arc((cx - tw * 0.40, B - th * 0.25, cx + tw * 0.40, B + th * 0.06), 25, 155, fill=GOLD, width=int(8 * sc))
        for k in range(-3, 4):
            a = math.radians(90 - k * 15); x = cx + tw * 0.40 * math.cos(a); y = B - th * 0.095 + th * 0.155 * math.sin(a)
            d.ellipse((x - 4 * sc, y - 4 * sc, x + 4 * sc, y + 4 * sc), fill=(255, 120, 60))
    elif wear == "party":     # black tee with a neon triangle print + bum bag across the chest
        y0 = T + th * 0.84
        d.polygon([(cx - tw * 0.08, y0 + th * 0.12), (cx + tw * 0.08, y0 + th * 0.12), (cx, y0)], outline=PINK, width=int(5 * sc))
        d.line((cx - tw * 0.30, T + th * 0.74, cx + tw * 0.26, B - th * 0.06), fill=NEON, width=int(9 * sc))
        bx, by = cx + tw * 0.26, B - th * 0.06
        d.rounded_rectangle((bx - tw * 0.11, by - th * 0.05, bx + tw * 0.11, by + th * 0.06), radius=int(12 * sc), fill=(40, 40, 46), outline=NEON, width=int(4 * sc))
        d.line((bx - tw * 0.08, by - th * 0.005, bx + tw * 0.08, by - th * 0.005), fill=(150, 150, 160), width=int(3 * sc))
    elif wear == "chef":      # double-breasted chef jacket
        for col_x in (-0.09, 0.09):
            for k in range(3):
                y = top + th * 0.08 + k * th * 0.08
                d.ellipse((cx + tw * col_x - 6 * sc, y - 6 * sc, cx + tw * col_x + 6 * sc, y + 6 * sc), fill=(150, 150, 160))
        d.line((cx + tw * 0.02, top, cx + tw * 0.02, bot - th * 0.05), fill=(205, 205, 212), width=int(4 * sc))
    elif wear == "office":    # white shirt V + red tie under a navy blazer
        d.polygon([(cx - tw * 0.14, top - th * 0.02), (cx + tw * 0.14, top - th * 0.02), (cx, B - th * 0.12)], fill=WHITE, outline=INK)
        d.polygon([(cx - tw * 0.03, top + th * 0.02), (cx + tw * 0.03, top + th * 0.02), (cx + tw * 0.045, B - th * 0.2), (cx, B - th * 0.15), (cx - tw * 0.045, B - th * 0.2)], fill=RED, outline=INK)
        d.ellipse((cx - tw * 0.05, B - th * 0.10, cx - tw * 0.05 + 12 * sc, B - th * 0.10 + 12 * sc), fill=(200, 200, 210))
    elif wear == "puffer":    # quilted stripes + zip
        for k in range(1, 4):
            y = top + k * th * 0.075
            d.arc((cx - tw * 0.42, y - th * 0.06, cx + tw * 0.42, y + th * 0.06), 10, 170, fill=(150, 20, 28), width=int(4 * sc))
        d.line((cx, top, cx, bot - th * 0.05), fill=(240, 240, 240), width=int(5 * sc))
    elif wear == "football":  # white jersey, red stripe + number
        d.line((cx - tw * 0.42, top + th * 0.07, cx + tw * 0.42, top + th * 0.07), fill=RED, width=int(14 * sc))
        try:
            from .common import font, ANTON
            d.text((cx, top + th * 0.2), "30", font=font(ANTON, int(64 * sc)), fill=RED, anchor="mm", stroke_width=max(1, int(2 * sc)), stroke_fill=INK)
        except Exception:
            pass

def _neck(d, wear, cx, T, tw, th, sc):
    if wear == "indian":      # marigold garland
        cols = [(255, 140, 20), (255, 196, 30)]
        n = 15
        for k in range(n):
            u = k / (n - 1); a = math.pi * (0.06 + 0.88 * u)
            x = cx - tw * 0.33 * math.cos(a); y = T + th * 0.64 + th * 0.26 * math.sin(a)
            r = 13 * sc
            d.ellipse((x - r, y - r, x + r, y + r), fill=cols[k % 2], outline=(170, 70, 10), width=max(1, int(2 * sc)))
            d.ellipse((x - r * 0.3, y - r * 0.3, x + r * 0.3, y + r * 0.3), fill=(200, 90, 10))
    elif wear == "party":     # sunglasses hooked into the T-shirt collar
        d.arc((cx - tw * 0.22, T + th * 0.58, cx + tw * 0.22, T + th * 0.76), 20, 160, fill=INK, width=int(6 * sc))
        gy = T + th * 0.75
        for side in (-1, 1):
            x = cx + side * tw * 0.075
            d.rounded_rectangle((x - tw * 0.065, gy - th * 0.03, x + tw * 0.065, gy + th * 0.035), radius=int(10 * sc), fill=(10, 10, 14), outline=PINK, width=int(3 * sc))
        d.line((cx - tw * 0.012, gy - th * 0.01, cx + tw * 0.012, gy - th * 0.01), fill=PINK, width=int(4 * sc))
    elif wear == "chef":      # red neckerchief knot (keeps the Berlin red)
        y = T + th * 0.68
        d.rounded_rectangle((cx - tw * 0.26, y - th * 0.03, cx + tw * 0.26, y + th * 0.04), radius=int(10 * sc), fill=SCARF, outline=INK, width=int(4 * sc))
        d.polygon([(cx - tw * 0.07, y), (cx + tw * 0.07, y), (cx, y + th * 0.13)], fill=SCARF, outline=INK)
    elif wear == "office":    # shirt collar points
        y = T + th * 0.67
        for side in (-1, 1):
            d.polygon([(cx, y + th * 0.04), (cx + side * tw * 0.15, y - th * 0.01), (cx + side * tw * 0.09, y + th * 0.08)], fill=WHITE, outline=INK)


draw_panot = draw_bear   # backwards-compatible name used by render.py
