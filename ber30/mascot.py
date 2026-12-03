import math
from PIL import Image, ImageDraw, ImageFilter

INK = (28, 30, 40); RED = (230, 52, 45); WHITE = (255, 255, 255)

def _arm(d, x0, y0, ang, length, w, sc):
    """Tapered two-segment arm with a cartoon glove (thumb + cuff)."""
    a1 = math.radians(ang); a2 = math.radians(ang + 25 * (1 if ang < 90 else -1))
    x1, y1 = x0 + length * 0.55 * math.cos(a1), y0 - length * 0.55 * math.sin(a1)
    x2, y2 = x1 + length * 0.5 * math.cos(a2), y1 - length * 0.5 * math.sin(a2)
    for col, extra in ((INK, 6 * sc), (FUR, 0)):
        d.line((x0, y0, x1, y1), fill=col, width=int(w * 1.15 + extra), joint="curve")
        d.line((x1, y1, x2, y2), fill=col, width=int(w * 0.85 + extra), joint="curve")
        r = (w * 1.15 + extra) / 2; d.ellipse((x1 - r * 0.9, y1 - r * 0.9, x1 + r * 0.9, y1 + r * 0.9), fill=col)
    # glove
    r = w * 1.15
    ux, uy = math.cos(a2), -math.sin(a2)          # direction of forearm
    px, py = -uy, ux                              # perpendicular
    cx_, cy_ = x2 + ux * r * 0.4, y2 + uy * r * 0.4
    d.ellipse((cx_ - r, cy_ - r, cx_ + r, cy_ + r), fill=FUR, outline=INK, width=int(4 * sc))     # paw
    d.ellipse((cx_ - r * 0.45, cy_ - r * 0.35, cx_ + r * 0.45, cy_ + r * 0.45), fill=PAD)
    for k in (-1, 0, 1):
        tx, ty = cx_ + ux * r * 0.55 + px * r * 0.45 * k, cy_ + uy * r * 0.55 + py * r * 0.45 * k
        d.ellipse((tx - r * 0.17, ty - r * 0.17, tx + r * 0.17, ty + r * 0.17), fill=PAD)
    return cx_, cy_

FUR = (150, 98, 58); FUR_D = (104, 64, 36); FUR_L = (222, 182, 136); PAD = (92, 56, 34); SCARF = (220, 38, 44)

def draw_bear(size=320, mouth=0.0, blink=0.0, arms=(215, -35), look=(0.0, 0.0), brows=0.0, squash=0.0, smile=0.6, eyes="normal", sweat=0.0, outline=True, t=0.0):
    """Return an RGBA image of Bärli, the Berlin bear. Same API as the old Panot so every pose/emotion/move works.
    size = body width in px. arms: angles in degrees (0 = right, 90 = up). mouth 0..1; blink 0..1; look -1..1; brows -1..1."""
    sc = size / 320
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
    # legs + red sneakers
    for lx in (cx - tw * 0.2, cx + tw * 0.2):
        d.line((lx, B - 5, lx, B + size * 0.3), fill=INK, width=int(58 * sc))
        d.line((lx, B - 5, lx, B + size * 0.3), fill=FUR_D, width=int(50 * sc))
        sx = lx + (10 if lx > cx else -10) * sc
        d.rounded_rectangle((sx - 34 * sc, B + size * 0.27, sx + 34 * sc, B + size * 0.38), radius=int(16 * sc), fill=RED, outline=INK, width=int(4 * sc))
        d.rounded_rectangle((sx - 36 * sc, B + size * 0.355, sx + 36 * sc, B + size * 0.39), radius=int(8 * sc), fill=WHITE, outline=INK, width=int(3 * sc))
        d.ellipse((sx - 20 * sc, B + size * 0.285, sx - 6 * sc, B + size * 0.31), fill=(255, 160, 150))
    # body + belly
    d.ellipse((cx - tw * 0.45, T + th * 0.50, cx + tw * 0.45, B + th * 0.10), fill=FUR, outline=INK, width=ow)
    d.ellipse((cx - tw * 0.27, T + th * 0.66, cx + tw * 0.27, B + th * 0.04), fill=FUR_L)
    # ears
    for side in (-1, 1):
        ex_, ey_, r = cx + side * tw * 0.31, T + th * 0.05, tw * 0.135
        d.ellipse((ex_ - r, ey_ - r, ex_ + r, ey_ + r), fill=FUR, outline=INK, width=ow)
        r2 = r * 0.55; d.ellipse((ex_ - r2, ey_ - r2 + 2 * sc, ex_ + r2, ey_ + r2 + 2 * sc), fill=FUR_L)
    # head
    d.ellipse((cx - tw * 0.43, T - th * 0.03, cx + tw * 0.43, T + th * 0.66), fill=FUR, outline=INK, width=ow)
    # red-white Berlin scarf
    d.rounded_rectangle((cx - tw * 0.36, T + th * 0.60, cx + tw * 0.36, T + th * 0.72), radius=int(16 * sc), fill=SCARF, outline=INK, width=ow)
    d.line((cx - tw * 0.33, T + th * 0.66, cx + tw * 0.33, T + th * 0.66), fill=WHITE, width=int(7 * sc))
    d.polygon([(cx + tw * 0.14, T + th * 0.68), (cx + tw * 0.26, T + th * 0.68), (cx + tw * 0.30, T + th * 0.92), (cx + tw * 0.17, T + th * 0.90)], fill=SCARF, outline=INK)
    d.line((cx + tw * 0.21, T + th * 0.75, cx + tw * 0.24, T + th * 0.84), fill=WHITE, width=int(6 * sc))
    # muzzle + nose
    d.ellipse((cx - tw * 0.18, T + th * 0.37, cx + tw * 0.18, T + th * 0.60), fill=FUR_L, outline=INK, width=int(3 * sc))
    d.ellipse((cx - tw * 0.075, T + th * 0.385, cx + tw * 0.075, T + th * 0.45), fill=INK)
    d.ellipse((cx - tw * 0.035, T + th * 0.393, cx + tw * 0.005, T + th * 0.41), fill=(120, 120, 130))
    # eyes (expressions)
    ey = T + th * 0.27; ex = tw * 0.17; er = tw * 0.085
    if eyes == "shock": er *= 1.25
    for side in (-1, 1):
        x = cx + side * ex
        if eyes == "happy":            # ^ ^ closed happy eyes
            d.arc((x - er, ey - er * 0.4, x + er, ey + er * 1.4), 200, 340, fill=INK, width=int(9 * sc))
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
        elif eyes == "wink" and side == 1:
            d.arc((x - er, ey - er * 0.2, x + er, ey + er * 1.0), 200, 340, fill=INK, width=int(9 * sc))
        elif eyes == "laugh":
            d.line((x - er * 0.8, ey - er * 0.4, x + er * 0.6, ey), fill=INK, width=int(9 * sc))
            d.line((x - er * 0.8, ey + er * 0.4, x + er * 0.6, ey), fill=INK, width=int(9 * sc)) if side < 0 else None
            if side > 0:
                d.line((x + er * 0.8, ey - er * 0.4, x - er * 0.6, ey), fill=INK, width=int(9 * sc))
                d.line((x + er * 0.8, ey + er * 0.4, x - er * 0.6, ey), fill=INK, width=int(9 * sc))
        elif eyes == "cool":
            pass   # sunglasses drawn after the loop
        else:
            open_h = er * (1 - 0.92 * blink)
            d.ellipse((x - er, ey - open_h, x + er, ey + open_h), fill=WHITE, outline=INK, width=int(4 * sc))
            if blink < 0.7:
                pr2 = er * (0.32 if eyes == "shock" else 0.5)
                pxp, pyp = x + look[0] * er * 0.38, ey + look[1] * er * 0.3
                d.ellipse((pxp - pr2, pyp - pr2 * (1 - blink), pxp + pr2, pyp + pr2 * (1 - blink)), fill=INK)
                d.ellipse((pxp - pr2 * 0.15 + pr2 * 0.35, pyp - pr2 * 0.55, pxp + pr2 * 0.45, pyp - pr2 * 0.05), fill=WHITE)
                d.ellipse((pxp - pr2 * 0.5, pyp + pr2 * 0.15, pxp - pr2 * 0.2, pyp + pr2 * 0.45), fill=WHITE)
        # brows: brows>0 raised/surprised, brows<0 angry/worried (inner end tilts)
        by = ey - er - 12 * sc - max(brows, 0) * 14 * sc
        tilt = (-brows if brows < 0 else 0) * 14 * sc * (-1 if eyes == "sad" else 1)
        xi, xo = x - side * er * 0.85, x + side * er * 0.85
        d.line((xo, by - tilt * 0.3, xi, by + tilt), fill=INK, width=int(9 * sc))
    if eyes == "cool":
        gy = ey; gw = er * 1.25
        for side in (-1, 1):
            x = cx + side * ex
            d.rounded_rectangle((x - gw, gy - gw * 0.7, x + gw, gy + gw * 0.7), radius=int(gw * 0.45), fill=(15, 15, 20), outline=INK, width=int(4 * sc))
            d.line((x - gw * 0.55, gy - gw * 0.3, x - gw * 0.1, gy - gw * 0.3), fill=(200, 200, 220), width=int(5 * sc))
        d.line((cx - ex + gw, gy - gw * 0.3, cx + ex - gw, gy - gw * 0.3), fill=(15, 15, 20), width=int(8 * sc))
    if eyes in ("laugh", "sad"):
        for side in (-1, 1):
            tx = cx + side * (ex + er * 0.9); ty = ey + er * 0.9 + (t * 120 % 40) * sc
            d.ellipse((tx - 9 * sc, ty - 9 * sc, tx + 9 * sc, ty + 13 * sc), fill=(120, 190, 255), outline=INK, width=int(2 * sc))
    # blush when happy/excited
    if eyes in ("happy", "heart", "star", "euro", "laugh", "wink") or smile > 0.85:
        for side in (-1, 1):
            bx = cx + side * tw * 0.29
            d.ellipse((bx - 18 * sc, ey + er * 1.5, bx + 18 * sc, ey + er * 1.5 + 13 * sc), fill=(235, 120, 110))
    # sweat drop (worried)
    if sweat > 0.05:
        sx, sy = cx + tw * 0.40, T + th * 0.16 + 6 * sc * math.sin(t * 5)
        rr = 14 * sc * sweat
        d.polygon([(sx, sy - rr * 1.8), (sx - rr, sy), (sx + rr, sy)], fill=(120, 190, 255))
        d.ellipse((sx - rr, sy - rr, sx + rr, sy + rr), fill=(120, 190, 255), outline=INK, width=int(3 * sc))
    # mouth (under the nose)
    my = T + th * 0.52; mw = tw * 0.10 * (1 - 0.25 * mouth); mh = 5 * sc + tw * 0.09 * mouth
    if eyes == "shock": mw *= 0.8; mh = max(mh, tw * 0.08)
    if eyes == "laugh": mw = tw * 0.12; mh = max(mh, tw * 0.10)
    if eyes == "cool" and mouth < 0.06: smile = 1.0
    if mouth > 0.06 or eyes in ("shock", "laugh"):
        d.rounded_rectangle((cx - mw, my - mh * 0.45, cx + mw, my + mh * 0.55), radius=int(min(mw, mh) * 0.5 + 2), fill=(120, 25, 35), outline=INK, width=int(4 * sc))
        if mh > 14 * sc:
            d.ellipse((cx - mw * 0.55, my + mh * 0.1, cx + mw * 0.55, my + mh * 0.52), fill=(235, 95, 105))
    elif smile < 0:
        d.arc((cx - mw, my, cx + mw, my + mw * 0.9), 200, 340, fill=INK, width=int(6 * sc))
    else:
        d.arc((cx - mw, my - mw * smile * 0.8, cx + mw, my + mw * smile * 0.6), 20, 160, fill=INK, width=int(6 * sc))
    # arms on top
    w = 32 * sc
    for side, ang in ((-1, arms[0]), (1, arms[1])):
        x0 = cx + side * tw * 0.36
        _arm(d, x0, T + th * 0.76, ang, size * 0.42, w, sc)
    if outline:   # white sticker outline
        a = im.getchannel("A").point(lambda v: 255 if v > 140 else 0)
        big = a.filter(ImageFilter.MaxFilter(int(9 * sc) | 1)).filter(ImageFilter.GaussianBlur(1))
        st = Image.new("RGBA", im.size, (255, 255, 255, 0)); st.putalpha(big)
        st.alpha_composite(im); im = st
    return im


draw_panot = draw_bear   # backwards-compatible name used by render.py
