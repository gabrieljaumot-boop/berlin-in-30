import math
from PIL import Image, ImageDraw, ImageFilter

INK = (28, 30, 40); RED = (230, 52, 45); WHITE = (255, 255, 255)
FUR = (150, 98, 58); FUR_D = (104, 64, 36); FUR_L = (222, 182, 136); PAD = (92, 56, 34); SCARF = (220, 38, 44)
EYE = (34, 24, 30); EAR_IN = (236, 168, 150)
GOLD = (245, 192, 60); NEON = (120, 255, 90); PINK = (255, 70, 170)

# Clothes (outfit -> body colour, sleeve colour, sleeve length 1 = long / 0.55 = short, cuff colour, keeps the Berlin scarf?)
WEAR = {
    "indian":   dict(body=(18, 128, 136), long=1, cuff=GOLD, scarf=False),          # festive kurta + marigold garland
    "party":    dict(body=(22, 22, 28), long=0.55, cuff=None, scarf=False),          # all-black Berlin club look
    "chef":     dict(body=(250, 250, 250), long=1, cuff=(220, 220, 225), scarf=False),
    "office":   dict(body=(32, 52, 104), long=1, cuff=WHITE, scarf=False),           # blazer, shirt + tie, glasses
    "puffer":   dict(body=(232, 112, 44), long=1, cuff=(120, 52, 22), scarf=True),   # orange puffer (was green + red: read as Christmas, Gabriel 26 Dec 2026)
    "conductor": dict(body=(58, 66, 86), long=1, cuff=(190, 36, 44), scarf=False),   # U-Bahn / S-Bahn staff uniform + peaked cap (tickets, trains, strikes)
    "football": dict(body=(240, 240, 240), long=0.55, cuff=RED, scarf=True),
    "xmas":     dict(body=(36, 128, 72), long=1, cuff=WHITE, scarf=False),           # Christmas jumper
    "tourist":  dict(body=(40, 170, 170), long=0.55, cuff=None, scarf=False),        # flower shirt + camera
    "rain":     dict(body=(250, 200, 40), long=1, cuff=(210, 160, 20), scarf=True),  # yellow raincoat
    "hiviz":    dict(body=FUR, long=1, cuff=None, scarf=True, sleeve=FUR),           # construction vest (closures, Baustelle)
    "pyjamas":  dict(body=(150, 170, 230), long=1, cuff=WHITE, scarf=False),         # Sunday / Ruhezeit / sleepy
    "detective": dict(body=(196, 160, 104), long=1, cuff=(150, 115, 70), scarf=False),  # trench coat (secrets, locals don't tell you)
    "fancy":    dict(body=(24, 24, 30), long=1, cuff=WHITE, scarf=False),            # tuxedo (opera, Philharmonie, gala)
    "hoodie":   dict(body=(120, 124, 136), long=1, cuff=(95, 98, 110), scarf=False), # students, WG, Uni
    "tracksuit": dict(body=(214, 40, 46), long=1, cuff=WHITE, scarf=False),          # 90s Berlin red/white track jacket
    "lake":     dict(body=WHITE, long=0.55, cuff=None, scarf=False),                 # striped summer shirt (lakes)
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

def draw_bear(size=320, mouth=0.0, blink=0.0, arms=(215, -35), look=(0.0, 0.0), brows=0.0, squash=0.0, smile=0.6, eyes="normal", sweat=0.0, outline=True, t=0.0, wear=None, wear_col=None, prop=None):
    """Return an RGBA image of Bärli, the Berlin bear. Same API as the old Panot so every pose/emotion/move works.
    size = body width in px. arms: angles in degrees (0 = right, 90 = up). mouth 0..1; blink 0..1; look -1..1; brows -1..1.
    wear: clothes from WEAR; wear_col: (r, g, b) recolours them for one reel; prop: thing held in the right paw (PROPS).
    Hats are drawn by fx.outfit."""
    sc = size / 320
    W = dict(WEAR[wear]) if wear in WEAR else None
    if W:
        W.setdefault("sleeve", W["body"])
        if wear_col: W["body"] = W["sleeve"] = tuple(wear_col)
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
        _clothes(d, wear, cx, T, B, tw, th, sc, W)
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
    if prop:      # pad the layer evenly (keeps Bärli centred) so tall props (umbrella, balloon) are not cut off
        P = int(size * 0.5)
        big = Image.new("RGBA", (im.width + 2 * P, im.height + 2 * P), (0, 0, 0, 0)); big.alpha_composite(im, (P, P)); im = big
        d = ImageDraw.Draw(im)
        (hx, hy), _ = paws[1]
        _prop(d, prop, hx + P, hy + P, sc * (1.3 if prop in ("umbrella", "balloon") else 1.75), t)
    if outline:   # white sticker outline
        a = im.getchannel("A").point(lambda v: 255 if v > 140 else 0)
        big = a.filter(ImageFilter.MaxFilter(int(9 * sc) | 1)).filter(ImageFilter.GaussianBlur(1))
        st = Image.new("RGBA", im.size, (255, 255, 255, 0)); st.putalpha(big)
        st.alpha_composite(im); im = st
    return im

def _ell_x(cx, cy, a, b, y):
    """half-width of an ellipse (centre cx, cy, radii a, b) at height y"""
    v = 1 - ((y - cy) / b) ** 2
    return a * math.sqrt(v) if v > 0 else 0

def _clothes(d, wear, cx, T, B, tw, th, sc, W=None):
    """Details on the torso (the body ellipse is already filled with the clothes colour)."""
    top, bot = T + th * 0.72, B + th * 0.06
    if wear not in ("indian", "party", "chef", "office", "puffer", "football"):
        return _clothes_more(d, wear, cx, T, B, tw, th, sc, W)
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
            d.arc((cx - tw * 0.42, y - th * 0.06, cx + tw * 0.42, y + th * 0.06), 10, 170, fill=(170, 74, 24), width=int(4 * sc))
        d.line((cx, top, cx, bot - th * 0.05), fill=(240, 240, 240), width=int(5 * sc))
    elif wear == "football":  # white jersey, red stripe + number
        d.line((cx - tw * 0.42, top + th * 0.07, cx + tw * 0.42, top + th * 0.07), fill=RED, width=int(14 * sc))
        try:
            from .common import font, ANTON
            d.text((cx, top + th * 0.2), "30", font=font(ANTON, int(64 * sc)), fill=RED, anchor="mm", stroke_width=max(1, int(2 * sc)), stroke_fill=INK)
        except Exception:
            pass

def _stripes(d, cx, bcy, a, b, ys, col, w):
    for y in ys:
        hw = _ell_x(cx, bcy, a, b, y) - 3
        if hw > 4: d.line((cx - hw, y, cx + hw, y), fill=col, width=w)

def _clothes_more(d, wear, cx, T, B, tw, th, sc, W):
    top, bcy, a, b = T + th * 0.72, T + th * 0.80, tw * 0.43, th * 0.30
    u = sc
    if wear == "xmas":        # white zigzag band + snowflakes + little tree
        y = top + th * 0.05
        pts = [(cx - a * 0.92 + k * a * 0.115, y + (10 * u if k % 2 else -10 * u)) for k in range(17)]
        d.line(pts, fill=WHITE, width=int(7 * u))
        tx, ty = cx, top + th * 0.17
        d.polygon([(tx, ty - 26 * u), (tx - 26 * u, ty + 18 * u), (tx + 26 * u, ty + 18 * u)], fill=(20, 90, 45), outline=WHITE)
        d.rectangle((tx - 5 * u, ty + 18 * u, tx + 5 * u, ty + 28 * u), fill=(120, 70, 30))
        for dx, dy, c in ((-8, 0, RED), (8, 8, GOLD), (0, -12, RED)): d.ellipse((tx + dx * u - 4 * u, ty + dy * u - 4 * u, tx + dx * u + 4 * u, ty + dy * u + 4 * u), fill=c)
        for fx_, fy_ in ((-0.25, 0.22), (0.25, 0.20)):
            x, y2 = cx + tw * fx_, top + th * fy_
            for k in range(3):
                an = k * math.pi / 3; r = 11 * u
                d.line((x - r * math.cos(an), y2 - r * math.sin(an), x + r * math.cos(an), y2 + r * math.sin(an)), fill=WHITE, width=int(3 * u))
    elif wear == "tourist":   # flower shirt, open collar, camera hangs on the belly
        for fx_, fy_ in ((-0.28, 0.08), (0.22, 0.04), (-0.12, 0.2), (0.3, 0.18), (0.05, 0.27), (-0.3, 0.27)):
            x, y = cx + tw * fx_, top + th * fy_
            for k in range(5):
                an = k * 2 * math.pi / 5; r = 8 * u
                d.ellipse((x + r * math.cos(an) - 7 * u, y + r * math.sin(an) - 7 * u, x + r * math.cos(an) + 7 * u, y + r * math.sin(an) + 7 * u), fill=(255, 130, 90))
            d.ellipse((x - 5 * u, y - 5 * u, x + 5 * u, y + 5 * u), fill=(255, 225, 90))
        d.line((cx, top, cx, B), fill=(20, 120, 120), width=int(4 * u))
        cy_ = top + th * 0.16
        d.line((cx - tw * 0.2, top - th * 0.04, cx - tw * 0.06, cy_), fill=INK, width=int(4 * u))
        d.line((cx + tw * 0.2, top - th * 0.04, cx + tw * 0.06, cy_), fill=INK, width=int(4 * u))
        d.rounded_rectangle((cx - tw * 0.12, cy_ - th * 0.05, cx + tw * 0.12, cy_ + th * 0.07), radius=int(8 * u), fill=(45, 45, 52), outline=INK, width=int(3 * u))
        d.ellipse((cx - tw * 0.05, cy_ - th * 0.03, cx + tw * 0.05, cy_ + th * 0.07), fill=(20, 20, 24), outline=(150, 150, 165), width=int(4 * u))
        d.ellipse((cx + tw * 0.06, cy_ - th * 0.04, cx + tw * 0.1, cy_ - th * 0.01), fill=(250, 230, 120))
    elif wear == "rain":      # toggles + pocket flaps
        for k in range(3):
            y = top + th * (0.06 + 0.08 * k)
            d.rounded_rectangle((cx - 10 * u, y - 4 * u, cx + 10 * u, y + 4 * u), radius=int(3 * u), fill=(140, 90, 30))
        for side in (-1, 1):
            d.line((cx + side * tw * 0.14, top + th * 0.22, cx + side * tw * 0.30, top + th * 0.22), fill=(200, 150, 20), width=int(5 * u))
    elif wear == "hiviz":     # orange vest with reflective stripes, open in the middle
        for side in (-1, 1):
            pts = []
            for k in range(13):
                y = T + th * 0.62 + k * (B + th * 0.06 - (T + th * 0.62)) / 12
                pts.append((cx + side * _ell_x(cx, bcy, a, b, y), y))
            inner = [(cx + side * tw * 0.07, B + th * 0.06), (cx + side * tw * 0.07, T + th * 0.66)]
            d.polygon(pts + inner, fill=(255, 120, 20), outline=INK)
            for y in (top + th * 0.12, top + th * 0.24):
                x1 = cx + side * (_ell_x(cx, bcy, a, b, y) - 4); x2 = cx + side * tw * 0.07
                d.line((min(x1, x2), y, max(x1, x2), y), fill=(225, 230, 240), width=int(10 * u))
    elif wear == "pyjamas":   # white polka dots + buttons
        for k in range(14):
            x = cx + (((k * 37) % 9) - 4) * tw * 0.085; y = top + ((k * 53) % 7) * th * 0.05
            if abs(x - cx) < _ell_x(cx, bcy, a, b, y) - 10 * u and abs(x - cx) > 14 * u:
                d.ellipse((x - 6 * u, y - 6 * u, x + 6 * u, y + 6 * u), fill=WHITE)
        for k in range(3):
            y = top + th * (0.06 + 0.08 * k); d.ellipse((cx - 5 * u, y - 5 * u, cx + 5 * u, y + 5 * u), fill=(90, 110, 190))
    elif wear == "detective": # trench coat: lapels, belt, buttons
        for side in (-1, 1):
            d.polygon([(cx + side * tw * 0.04, top - th * 0.03), (cx + side * tw * 0.22, top - th * 0.04), (cx + side * tw * 0.06, top + th * 0.17)], fill=(170, 135, 82), outline=INK)
        y = top + th * 0.2
        _stripes(d, cx, bcy, a, b, [y], (110, 80, 45), int(16 * u))
        d.rounded_rectangle((cx - 13 * u, y - 11 * u, cx + 13 * u, y + 11 * u), radius=int(3 * u), outline=GOLD, width=int(4 * u))
        for k in range(2):
            for side in (-1, 1): d.ellipse((cx + side * tw * 0.1 - 5 * u, top + th * (0.08 + 0.2 * k) - 5 * u, cx + side * tw * 0.1 + 5 * u, top + th * (0.08 + 0.2 * k) + 5 * u), fill=(90, 60, 30))
    elif wear == "fancy":     # tux: white shirt front + studs
        d.polygon([(cx - tw * 0.13, top - th * 0.03), (cx + tw * 0.13, top - th * 0.03), (cx + tw * 0.07, B), (cx - tw * 0.07, B)], fill=WHITE, outline=INK)
        for k in range(3): y = top + th * (0.07 + 0.07 * k); d.ellipse((cx - 4 * u, y - 4 * u, cx + 4 * u, y + 4 * u), fill=INK)
        for side in (-1, 1): d.line((cx + side * tw * 0.13, top - th * 0.03, cx + side * tw * 0.07, B - th * 0.1), fill=(60, 60, 70), width=int(6 * u))
    elif wear == "hoodie":    # kangaroo pocket + strings
        y = top + th * 0.16
        d.rounded_rectangle((cx - tw * 0.2, y, cx + tw * 0.2, y + th * 0.13), radius=int(16 * u), fill=(105, 108, 120), outline=INK, width=int(3 * u))
        for side in (-1, 1):
            d.line((cx + side * tw * 0.06, top - th * 0.02, cx + side * tw * 0.07, top + th * 0.1), fill=WHITE, width=int(4 * u))
            d.ellipse((cx + side * tw * 0.07 - 4 * u, top + th * 0.1 - 2 * u, cx + side * tw * 0.07 + 4 * u, top + th * 0.1 + 6 * u), fill=WHITE)
    elif wear == "tracksuit": # white side stripes + zip
        d.line((cx, top - th * 0.03, cx, B + th * 0.05), fill=WHITE, width=int(5 * u))
        for side in (-1, 1):
            for off in (0.0, 0.035):
                pts = [(cx + side * (_ell_x(cx, bcy, a, b, y) - tw * (0.05 + off)), y) for y in [top + th * (k * 0.04) for k in range(9)]]
                d.line(pts, fill=WHITE, width=int(5 * u))
    elif wear == "conductor": # uniform jacket: lapels, red tie, brass buttons, shoulder tabs, ticket punch strap
        d.polygon([(cx - tw * 0.13, top - th * 0.03), (cx + tw * 0.13, top - th * 0.03), (cx, top + th * 0.15)], fill=WHITE, outline=INK)
        d.polygon([(cx - tw * 0.025, top - th * 0.01), (cx + tw * 0.025, top - th * 0.01), (cx + tw * 0.04, top + th * 0.10), (cx, top + th * 0.145), (cx - tw * 0.04, top + th * 0.10)], fill=RED, outline=INK)
        for side in (-1, 1):
            d.polygon([(cx + side * tw * 0.12, top - th * 0.05), (cx + side * tw * 0.21, top - th * 0.03), (cx + side * tw * 0.16, top + th * 0.08), (cx, top + th * 0.17)], fill=(40, 46, 64), outline=INK)
            d.line((cx + side * tw * 0.30, top + th * 0.01, cx + side * tw * 0.37, top + th * 0.04), fill=GOLD, width=int(9 * u))
            for k in range(2): x, y = cx + side * tw * 0.07, top + th * (0.20 + 0.07 * k); d.ellipse((x - 5 * u, y - 5 * u, x + 5 * u, y + 5 * u), fill=GOLD, outline=(140, 90, 0))
        d.rounded_rectangle((cx + tw * 0.17, top + th * 0.12, cx + tw * 0.30, top + th * 0.165), radius=int(3 * u), fill=WHITE, outline=INK, width=int(2 * u))
    elif wear == "lake":      # red-white Breton stripes (lakes, summer)
        _stripes(d, cx, bcy, a, b, [top + th * (0.02 + 0.07 * k) for k in range(5)], RED, int(10 * u))


PROPS = ("doener", "currywurst", "pretzel", "pizza", "coffee", "gluehwein", "icecream", "sparkler", "umbrella", "magnifier",
         "phone", "ticket", "gift", "bag", "book", "money", "balloon", "camera")

def _prop(d, kind, hx, hy, sc, t):
    """Something Bärli holds in his right paw (drawn on his layer, so it moves with him)."""
    u = sc; o = max(1, int(3 * u))
    if kind == "doener":
        d.polygon([(hx - 38 * u, hy - 70 * u), (hx + 38 * u, hy - 70 * u), (hx, hy + 12 * u)], fill=(236, 196, 130), outline=INK)
        for k, c in enumerate([(70, 170, 60), (200, 40, 40), (150, 90, 50), (70, 170, 60), (240, 240, 230)]):
            x = hx - 30 * u + k * 15 * u
            d.ellipse((x - 11 * u, hy - 86 * u, x + 11 * u, hy - 64 * u), fill=c, outline=INK, width=max(1, int(2 * u)))
        d.polygon([(hx - 25 * u, hy - 25 * u), (hx + 25 * u, hy - 25 * u), (hx, hy + 12 * u)], fill=WHITE, outline=INK)
    elif kind == "currywurst":
        d.polygon([(hx - 50 * u, hy - 50 * u), (hx + 50 * u, hy - 50 * u), (hx + 40 * u, hy - 20 * u), (hx - 40 * u, hy - 20 * u)], fill=WHITE, outline=INK)
        for k in range(4):
            x = hx - 33 * u + k * 22 * u
            d.ellipse((x - 11 * u, hy - 62 * u, x + 11 * u, hy - 42 * u), fill=(200, 90, 50), outline=INK, width=max(1, int(2 * u)))
        d.chord((hx - 45 * u, hy - 70 * u, hx + 45 * u, hy - 40 * u), 180, 360, fill=(190, 30, 30))
        for k in range(6): x = hx - 30 * u + k * 12 * u; d.ellipse((x - 3 * u, hy - 60 * u, x + 3 * u, hy - 54 * u), fill=(250, 200, 40))
        d.line((hx + 20 * u, hy - 50 * u, hx + 45 * u, hy - 95 * u), fill=(220, 50, 50), width=int(5 * u))
    elif kind == "pretzel":
        c = (160, 90, 40); w = int(13 * u); y = hy - 55 * u
        d.ellipse((hx - 46 * u, y - 34 * u, hx + 46 * u, y + 30 * u), outline=c, width=w)
        d.line((hx - 34 * u, y + 20 * u, hx + 18 * u, y - 24 * u), fill=c, width=w)
        d.line((hx + 34 * u, y + 20 * u, hx - 18 * u, y - 24 * u), fill=c, width=w)
        for k in range(7): x = hx - 36 * u + k * 12 * u; d.ellipse((x - 2.5 * u, y - 30 * u + (k % 3) * 22 * u, x + 2.5 * u, y - 25 * u + (k % 3) * 22 * u), fill=WHITE)
    elif kind == "pizza":
        d.polygon([(hx - 45 * u, hy - 85 * u), (hx + 45 * u, hy - 85 * u), (hx, hy + 5 * u)], fill=(250, 200, 70), outline=INK)
        d.rounded_rectangle((hx - 50 * u, hy - 98 * u, hx + 50 * u, hy - 80 * u), radius=int(8 * u), fill=(205, 140, 60), outline=INK, width=o)
        for x, y in ((-18, -62), (15, -55), (0, -32)): d.ellipse((hx + x * u - 9 * u, hy + y * u - 9 * u, hx + x * u + 9 * u, hy + y * u + 9 * u), fill=(200, 45, 40))
    elif kind in ("coffee", "gluehwein"):
        if kind == "coffee":
            d.polygon([(hx - 28 * u, hy - 85 * u), (hx + 28 * u, hy - 85 * u), (hx + 21 * u, hy - 10 * u), (hx - 21 * u, hy - 10 * u)], fill=WHITE, outline=INK)
            d.rectangle((hx - 26 * u, hy - 62 * u, hx + 26 * u, hy - 38 * u), fill=(150, 100, 60))
            d.rounded_rectangle((hx - 32 * u, hy - 95 * u, hx + 32 * u, hy - 83 * u), radius=int(5 * u), fill=(60, 50, 50))
        else:
            d.arc((hx + 14 * u, hy - 70 * u, hx + 48 * u, hy - 30 * u), 270, 90, fill=WHITE, width=int(9 * u))
            d.rounded_rectangle((hx - 30 * u, hy - 85 * u, hx + 30 * u, hy - 10 * u), radius=int(10 * u), fill=(200, 30, 45), outline=INK, width=o)
            d.polygon([(hx, hy - 70 * u), (hx - 14 * u, hy - 40 * u), (hx + 14 * u, hy - 40 * u)], fill=(40, 130, 70))
            d.ellipse((hx - 4 * u, hy - 76 * u, hx + 4 * u, hy - 68 * u), fill=GOLD)
        for k in range(2):
            ph = (t * 0.8 + k * 0.5) % 1; x = hx + (-10 + 20 * k) * u + 6 * u * math.sin(t * 4 + k)
            d.arc((x - 8 * u, hy - 130 * u - ph * 20 * u, x + 8 * u, hy - 100 * u - ph * 20 * u), 90, 270, fill=WHITE, width=max(1, int(4 * u)))
    elif kind == "icecream":
        d.polygon([(hx - 26 * u, hy - 55 * u), (hx + 26 * u, hy - 55 * u), (hx, hy + 10 * u)], fill=(225, 170, 90), outline=INK)
        d.ellipse((hx - 30 * u, hy - 85 * u, hx + 30 * u, hy - 45 * u), fill=(255, 160, 190), outline=INK, width=o)
        d.ellipse((hx - 26 * u, hy - 115 * u, hx + 26 * u, hy - 75 * u), fill=(150, 230, 190), outline=INK, width=o)
    elif kind == "sparkler":
        tip = (hx + 10 * u, hy - 110 * u)
        d.line((hx, hy, tip[0], tip[1]), fill=(120, 120, 130), width=int(5 * u))
        for k in range(12):
            an = k * math.pi / 6 + t * 7; r = (30 + 14 * math.sin(t * 30 + k * 2)) * u
            d.line((tip[0], tip[1], tip[0] + r * math.cos(an), tip[1] + r * math.sin(an)), fill=(255, 230, 120) if k % 2 else WHITE, width=max(1, int(3 * u)))
    elif kind == "umbrella":
        top = hy - 190 * u
        d.line((hx, hy + 10 * u, hx, top), fill=INK, width=int(6 * u))
        d.arc((hx, hy, hx + 24 * u, hy + 24 * u), 0, 180, fill=INK, width=int(6 * u))
        d.chord((hx - 110 * u, top - 60 * u, hx + 110 * u, top + 60 * u), 180, 360, fill=RED, outline=INK, width=o)
        for k in (-1, 1): d.chord((hx + k * 37 * u - 37 * u, top - 60 * u, hx + k * 37 * u + 37 * u, top + 60 * u), 180, 360, fill=WHITE, outline=INK, width=o)
    elif kind == "magnifier":
        d.line((hx, hy, hx + 35 * u, hy - 50 * u), fill=(110, 70, 40), width=int(12 * u))
        cx_, cy_ = hx + 60 * u, hy - 85 * u
        d.ellipse((cx_ - 38 * u, cy_ - 38 * u, cx_ + 38 * u, cy_ + 38 * u), fill=(200, 230, 250), outline=(80, 80, 90), width=int(8 * u))
        d.arc((cx_ - 24 * u, cy_ - 24 * u, cx_ + 24 * u, cy_ + 24 * u), 200, 260, fill=WHITE, width=int(5 * u))
    elif kind == "phone":
        d.rounded_rectangle((hx - 22 * u, hy - 85 * u, hx + 22 * u, hy - 5 * u), radius=int(8 * u), fill=(25, 25, 30), outline=INK, width=o)
        d.rounded_rectangle((hx - 17 * u, hy - 78 * u, hx + 17 * u, hy - 14 * u), radius=int(5 * u), fill=(90, 200, 255))
        _heart_small(d, hx, hy - 48 * u, 9 * u, (255, 80, 120))
    elif kind == "ticket":
        d.rounded_rectangle((hx - 40 * u, hy - 60 * u, hx + 40 * u, hy - 15 * u), radius=int(5 * u), fill=WHITE, outline=INK, width=o)
        d.rectangle((hx - 38 * u, hy - 58 * u, hx - 22 * u, hy - 17 * u), fill=RED)
        for k in range(3): d.line((hx - 14 * u, hy - 48 * u + k * 12 * u, hx + 32 * u, hy - 48 * u + k * 12 * u), fill=(170, 170, 180), width=int(4 * u))
    elif kind == "gift":
        d.rectangle((hx - 38 * u, hy - 70 * u, hx + 38 * u, hy - 5 * u), fill=RED, outline=INK, width=o)
        d.rectangle((hx - 7 * u, hy - 70 * u, hx + 7 * u, hy - 5 * u), fill=GOLD)
        d.rectangle((hx - 38 * u, hy - 44 * u, hx + 38 * u, hy - 32 * u), fill=GOLD)
        for k in (-1, 1): d.ellipse((hx + k * 16 * u - 15 * u, hy - 90 * u, hx + k * 16 * u + 15 * u, hy - 68 * u), outline=GOLD, width=int(6 * u))
    elif kind == "bag":
        d.arc((hx - 22 * u, hy - 30 * u, hx + 22 * u, hy + 10 * u), 180, 360, fill=INK, width=int(5 * u))
        d.polygon([(hx - 40 * u, hy - 10 * u), (hx + 40 * u, hy - 10 * u), (hx + 46 * u, hy + 70 * u), (hx - 46 * u, hy + 70 * u)], fill=(215, 170, 110), outline=INK)
        d.ellipse((hx - 12 * u, hy + 20 * u, hx + 12 * u, hy + 44 * u), fill=RED)
    elif kind == "book":
        d.rounded_rectangle((hx - 36 * u, hy - 80 * u, hx + 36 * u, hy - 5 * u), radius=int(4 * u), fill=(40, 110, 200), outline=INK, width=o)
        d.rectangle((hx + 28 * u, hy - 76 * u, hx + 34 * u, hy - 9 * u), fill=WHITE)
        d.rectangle((hx - 22 * u, hy - 62 * u, hx + 16 * u, hy - 50 * u), fill=GOLD)
    elif kind == "money":
        for k in range(2):
            dy = -k * 14 * u
            d.rounded_rectangle((hx - 50 * u + k * 8 * u, hy - 55 * u + dy, hx + 50 * u + k * 8 * u, hy - 5 * u + dy), radius=int(5 * u), fill=(120, 200, 140), outline=INK, width=o)
        try:
            from .common import font, MONT
            d.text((hx + 8 * u, hy - 44 * u), "€", font=font(MONT, int(36 * u) + 1, "Black"), fill=(30, 110, 60), anchor="mm")
        except Exception:
            pass
    elif kind == "balloon":
        bx, by = hx + 20 * u + 8 * u * math.sin(t * 2), hy - 200 * u
        d.line([(hx, hy), (hx + 10 * u, hy - 60 * u), (bx - 5 * u, hy - 120 * u), (bx, by + 50 * u)], fill=INK, width=int(3 * u), joint="curve")
        d.ellipse((bx - 42 * u, by - 52 * u, bx + 42 * u, by + 50 * u), fill=RED, outline=INK, width=o)
        d.ellipse((bx - 24 * u, by - 34 * u, bx - 10 * u, by - 14 * u), fill=(255, 150, 150))
    elif kind == "camera":
        d.rounded_rectangle((hx - 45 * u, hy - 70 * u, hx + 45 * u, hy - 10 * u), radius=int(8 * u), fill=(45, 45, 52), outline=INK, width=o)
        d.ellipse((hx - 22 * u, hy - 62 * u, hx + 22 * u, hy - 18 * u), fill=(20, 20, 24), outline=(150, 150, 165), width=int(5 * u))
        d.rectangle((hx + 20 * u, hy - 80 * u, hx + 38 * u, hy - 70 * u), fill=(45, 45, 52))

def _heart_small(d, x, y, r, col):
    d.ellipse((x - r, y - r * 0.75, x, y + r * 0.2), fill=col); d.ellipse((x, y - r * 0.75, x + r, y + r * 0.2), fill=col)
    d.polygon([(x - r * 0.98, y - r * 0.15), (x + r * 0.98, y - r * 0.15), (x, y + r)], fill=col)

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
    elif wear == "fancy":     # red bow tie
        y = T + th * 0.70
        d.polygon([(cx, y), (cx - tw * 0.11, y - th * 0.05), (cx - tw * 0.11, y + th * 0.05)], fill=RED, outline=INK)
        d.polygon([(cx, y), (cx + tw * 0.11, y - th * 0.05), (cx + tw * 0.11, y + th * 0.05)], fill=RED, outline=INK)
        d.ellipse((cx - 9 * sc, y - 9 * sc, cx + 9 * sc, y + 9 * sc), fill=(180, 30, 35), outline=INK)
    elif wear in ("hoodie", "tracksuit", "xmas", "pyjamas", "lake", "tourist", "detective"):   # simple collar / hood rim
        col = {"hoodie": (95, 98, 110), "tracksuit": WHITE, "xmas": WHITE, "pyjamas": WHITE, "lake": (30, 40, 90), "tourist": (20, 120, 120), "detective": (150, 115, 70)}[wear]
        d.arc((cx - tw * 0.30, T + th * 0.56, cx + tw * 0.30, T + th * 0.78), 15, 165, fill=col, width=int((14 if wear == "hoodie" else 8) * sc))
    elif wear == "office":    # shirt collar points
        y = T + th * 0.67
        for side in (-1, 1):
            d.polygon([(cx, y + th * 0.04), (cx + side * tw * 0.15, y - th * 0.01), (cx + side * tw * 0.09, y + th * 0.08)], fill=WHITE, outline=INK)


draw_panot = draw_bear   # backwards-compatible name used by render.py
