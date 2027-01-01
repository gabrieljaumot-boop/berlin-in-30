"""Emotion props drawn around Panot's head (not rotated with him): !!, ?, hearts, sparkles, coins, anger vein, speed lines."""
import math
from PIL import Image, ImageDraw
from .common import *

def _star(d, x, y, r, col):
    pts = [(x + (r if k % 2 == 0 else r * 0.4) * math.cos(-math.pi / 2 + k * math.pi / 4), y + (r if k % 2 == 0 else r * 0.4) * math.sin(-math.pi / 2 + k * math.pi / 4)) for k in range(8)]
    d.polygon(pts, fill=col)

def _heart(d, x, y, r, col):
    d.ellipse((x - r, y - r * 0.75, x, y + r * 0.2), fill=col); d.ellipse((x, y - r * 0.75, x + r, y + r * 0.2), fill=col)
    d.polygon([(x - r * 0.98, y - r * 0.15), (x + r * 0.98, y - r * 0.15), (x, y + r)], fill=col)

def draw(img, emo, x, y, lt, t, size=250, side=None):
    """x, y = top-centre of Panot's head. lt = time in current scene."""
    d = ImageDraw.Draw(img); s = size / 250; a = ease_out(prog(lt, 0.05, 0.25))
    if a <= 0: return
    from . import faces
    if emo in faces.FACES: faces.draw_effects(img, emo, x, y, lt, t, size, side); return
    if emo == "shock":
        pop = ease_back(prog(lt, 0.05, 0.3)) * (1 + 0.08 * math.sin(t * 14))
        for k, dx in enumerate((-30, 30)):
            lay = text_layer("!", font(ANTON, int(120 * s * pop) + 1), RED, stroke=6, stroke_fill=WHITE)
            paste(img, lay, x + (dx + 120) * s, y - 30 * s - k * 10, rot=-12 + k * 24)
        for k in range(8):   # burst lines
            an = k * math.pi / 4 + 0.3
            r1, r2 = 200 * s, (240 + 15 * math.sin(t * 20 + k)) * s
            d.line((x + r1 * math.cos(an), y + 40 * s + r1 * math.sin(an) * 0.7, x + r2 * math.cos(an), y + 40 * s + r2 * math.sin(an) * 0.7), fill=YEL + (int(230 * a),), width=int(8 * s))
    elif emo in ("heart",):
        for k in range(4):
            ph = (t * 0.9 + k * 0.25) % 1
            _heart(d, x + (-120 + 80 * k) * s + 15 * math.sin(t * 3 + k), y - 40 * s - ph * 180 * s, (18 + 8 * k % 3) * s, (235, 60, 90, int(255 * (1 - ph) * a)))
    elif emo in ("star", "happy"):
        for k in range(5):
            ph = (t * 1.2 + k * 0.2) % 1
            sc_ = math.sin(math.pi * ph)
            _star(d, x + math.cos(k * 1.3) * 170 * s, y + 20 * s + math.sin(k * 2.1) * 90 * s, 22 * s * sc_ + 1, YEL + (int(255 * a),))
    elif emo == "euro":
        for k in range(4):
            ph = (t * 0.8 + k * 0.25) % 1
            cx = x + (-150 + 100 * k) * s; cy = y - ph * 220 * s
            r = 26 * s; al = int(255 * (1 - ph) * a)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(250, 200, 50, al), outline=(150, 100, 0, al), width=int(4 * s))
            lay = text_layer("€", font(MONT, int(32 * s) + 1, "Black"), (150, 100, 0))
            paste(img, lay, cx, cy, alpha=(1 - ph) * a)
    elif emo == "angry":
        cx, cy, r = x + 120 * s, y + 10 * s, 26 * s * (1 + 0.15 * math.sin(t * 16))
        for k in range(4):
            an = k * math.pi / 2 + math.pi / 4
            d.arc((cx + math.cos(an) * r - r * 0.7, cy + math.sin(an) * r - r * 0.7, cx + math.cos(an) * r + r * 0.7, cy + math.sin(an) * r + r * 0.7),
                  math.degrees(an) + 120, math.degrees(an) + 240, fill=RED + (int(255 * a),), width=int(8 * s))
    elif emo == "laugh":
        for k, w in enumerate(("HA", "HA!")):
            ph = (t * 0.8 + k * 0.5) % 1
            lay = text_layer(w, font(ANTON, int(70 * s) + 1), YEL, stroke=5, stroke_fill=NAVY)
            paste(img, lay, x + (-150 + 300 * k) * s, y - ph * 120 * s, rot=(-15 if k == 0 else 15), alpha=(1 - ph) * a)
    elif emo == "cool":
        _star(d, x + 150 * s, y + 40 * s, (20 + 8 * math.sin(t * 9)) * s, WHITE + (int(255 * a),))
    elif emo == "sad":
        cx, cy = x, y - 60 * s
        for k in range(3): d.ellipse((cx - 90 * s + 55 * s * k, cy - 30 * s, cx - 20 * s + 55 * s * k, cy + 30 * s), fill=(150, 160, 180, int(230 * a)))
        for k in range(5):
            ph = (t * 2 + k * 0.2) % 1
            d.line((cx - 70 * s + 35 * s * k, cy + 30 * s + ph * 100 * s, cx - 74 * s + 35 * s * k, cy + 50 * s + ph * 100 * s), fill=(120, 190, 255, int(255 * (1 - ph) * a)), width=int(5 * s))
    elif emo == "think":
        for k in range(3):
            r = (8 + 6 * k) * s
            d.ellipse((x + (90 + 30 * k) * s - r, y - (10 + 40 * k) * s - r, x + (90 + 30 * k) * s + r, y - (10 + 40 * k) * s + r), fill=WHITE + (int(255 * a),))
        lay = text_layer("...", font(ANTON, int(60 * s) + 1), NAVY); paste(img, lay, x + 175 * s, y - 120 * s, alpha=a)
    elif emo == "yum":
        lay = text_layer("YUM!", font(ANTON, int(78 * s) + 1), YEL, stroke=6, stroke_fill=NAVY)
        pop = ease_back(prog(lt, 0.1, 0.4))
        paste(img, lay, x + 150 * s, y - 10 * s + 6 * math.sin(t * 6), rot=-10 + 4 * math.sin(t * 5), alpha=a * clamp(pop))
        for k in range(3):
            ph = (t * 1.1 + k * 0.33) % 1
            _star(d, x + (-170 + 60 * k) * s, y + (30 - 80 * ph) * s, 16 * s * math.sin(math.pi * ph) + 1, YEL + (int(255 * a),))
    elif emo == "shy":
        for k in range(2):
            ph = (t * 0.6 + k * 0.5) % 1
            _heart(d, x + (120 + 40 * k) * s, y - 10 * s - ph * 110 * s, 14 * s, (255, 120, 160, int(230 * (1 - ph) * a)))
    elif emo == "sleepy":
        for k in range(3):
            ph = (t * 0.5 + k * 0.33) % 1
            lay = text_layer("Z", font(ANTON, int((36 + 22 * k) * s) + 1), WHITE, stroke=4, stroke_fill=NAVY)
            paste(img, lay, x + (110 + 40 * ph + 25 * k) * s, y - (20 + 140 * ph) * s, rot=-12, alpha=(1 - ph) * a)
    elif emo == "dizzy":
        for k in range(4):
            an = t * 4 + k * math.pi / 2
            _star(d, x + 150 * s * math.cos(an), y + 10 * s + 40 * s * math.sin(an), 18 * s, YEL + (int(255 * a),))
    elif emo == "cold":
        for k in range(6):
            ph = (t * 0.35 + k / 6) % 1
            fx_, fy_ = x + (-200 + 80 * k) * s + 12 * math.sin(t * 2 + k), y - 120 * s + ph * 260 * s
            r = 12 * s; al = int(240 * a * math.sin(math.pi * ph))
            for j in range(3):
                an = j * math.pi / 3
                d.line((fx_ - r * math.cos(an), fy_ - r * math.sin(an), fx_ + r * math.cos(an), fy_ + r * math.sin(an)), fill=(220, 240, 255, al), width=max(1, int(4 * s)))
    elif emo == "party":
        cols = [(255, 70, 170), (120, 255, 90), (90, 200, 255), YEL]
        for k in range(12):
            ph = (t * 0.7 + k / 12) % 1
            side = 1 if k % 2 else -1          # confetti falls beside the head, never across the face
            px, py = x + side * (150 + 90 * abs(math.cos(k * 2.4))) * s, y - 120 * s + ph * 300 * s
            ww = 14 * s * abs(math.cos(t * 7 + k)) + 2
            d.rectangle((px - ww, py - 7 * s, px + ww, py + 7 * s), fill=cols[k % 4] + (int(255 * a * (1 - ph * 0.6)),))
        nx, ny = x + 150 * s, y - 40 * s + 12 * math.sin(t * 6)     # music note drawn by hand (fonts lack the glyph)
        col = WHITE + (int(255 * a),)
        d.ellipse((nx - 22 * s, ny + 20 * s, nx + 4 * s, ny + 40 * s), fill=col); d.ellipse((nx + 26 * s, ny + 10 * s, nx + 52 * s, ny + 30 * s), fill=col)
        d.line((nx + 2 * s, ny + 30 * s, nx + 2 * s, ny - 40 * s), fill=col, width=int(7 * s)); d.line((nx + 50 * s, ny + 20 * s, nx + 50 * s, ny - 50 * s), fill=col, width=int(7 * s))
        d.polygon([(nx - 1 * s, ny - 40 * s), (nx + 53 * s, ny - 50 * s), (nx + 53 * s, ny - 34 * s), (nx - 1 * s, ny - 24 * s)], fill=col)
    elif emo == "smug":
        _star(d, x + 140 * s, y + 70 * s, (22 + 8 * math.sin(t * 9)) * s, WHITE + (int(255 * a),))
        _star(d, x + 175 * s, y + 25 * s, (12 + 5 * math.sin(t * 9 + 1)) * s, YEL + (int(255 * a),))
    elif emo == "grumpy":
        cx, cy = x + 125 * s, y - 40 * s + 4 * math.sin(t * 3)
        for k, (dx, r) in enumerate(((-35, 30), (0, 40), (38, 30))):
            d.ellipse((cx + dx * s - r * s, cy - r * s, cx + dx * s + r * s, cy + r * s * 0.8), fill=(90, 95, 115, int(240 * a)))
        pts = [(cx - 40 * s + k * 16 * s, cy + (8 if k % 2 else -8) * s + 2 * math.sin(t * 20 + k)) for k in range(6)]
        d.line(pts, fill=NAVY + (int(255 * a),), width=max(1, int(4 * s)))
    elif emo == "aww":
        for k in range(4):
            ph = (t * 0.9 + k * 0.25) % 1
            sc_ = math.sin(math.pi * ph)
            _star(d, x + math.cos(k * 1.7 + 0.5) * 160 * s, y + 10 * s + math.sin(k * 2.3) * 70 * s, 15 * s * sc_ + 1, (255, 255, 255, int(255 * a)))
    elif emo == "cheeky":
        lay = text_layer("hehe", font(ANTON, int(54 * s) + 1), (255, 120, 170), stroke=5, stroke_fill=NAVY)
        paste(img, lay, x + 150 * s, y - 20 * s + 5 * math.sin(t * 7), rot=-8, alpha=a)
    elif emo == "shrug":
        lay = text_layer("?", font(ANTON, int(110 * s) + 1), YEL, stroke=6, stroke_fill=NAVY)
        paste(img, lay, x + 130 * s, y - 20 * s + 8 * math.sin(t * 5), rot=12 * math.sin(t * 3), alpha=a)

def speed_lines(img, x, y, direction, strength, size=250):
    if strength < 0.05: return
    d = ImageDraw.Draw(img); s = size / 250
    for k in range(4):
        yy = y + (-60 + 40 * k) * s; L = (90 + 30 * (k % 2)) * s * strength
        x0 = x - direction * 150 * s
        d.line((x0, yy, x0 - direction * L, yy), fill=(255, 255, 255, int(200 * strength)), width=int(6 * s))


def outfit(lay, kind, size):
    """Seasonal props drawn onto Panot's own layer (so they move/rotate with him)."""
    if not kind or kind == "none": return lay
    P = int((0.95 if kind in ("towerball", "wizardhat") else 0.7) * size); big = Image.new("RGBA", (lay.width + 2 * P, lay.height + 2 * P), (0, 0, 0, 0)); big.alpha_composite(lay, (P, P)); lay = big
    d = ImageDraw.Draw(lay); s = size / 250
    cx, top = lay.width / 2, lay.height / 2 - 0.785 * size
    from . import wardrobe
    if kind in wardrobe.HATS: return wardrobe.put_hat(lay, kind, size)
    if kind == "santa":
        tip = (cx + 150 * s, top - 70 * s)
        d.polygon([(cx - 125 * s, top + 8 * s), (cx + 120 * s, top + 8 * s), (cx + 100 * s, top - 40 * s), tip, (cx + 70 * s, top - 112 * s),
                   (cx - 10 * s, top - 95 * s)], fill=(210, 30, 40), outline=(90, 10, 15))
        d.polygon([(cx - 125 * s, top + 8 * s), (cx - 10 * s, top - 95 * s), (cx + 20 * s, top - 30 * s)], fill=(232, 48, 58))
        d.rounded_rectangle((cx - 140 * s, top - 14 * s, cx + 140 * s, top + 30 * s), radius=int(20 * s), fill=(250, 250, 250), outline=(180, 180, 190), width=max(1, int(3 * s)))
        r = 26 * s; d.ellipse((tip[0] - r, tip[1] - r, tip[0] + r, tip[1] + r), fill=(250, 250, 250), outline=(180, 180, 190), width=max(1, int(3 * s)))
        return lay
    elif kind == "summer":     # beach days: straw hat
        d.ellipse((cx - 170 * s, top - 20 * s, cx + 170 * s, top + 30 * s), fill=(235, 200, 120), outline=(140, 100, 40), width=max(1, int(4 * s)))
        d.chord((cx - 95 * s, top - 95 * s, cx + 95 * s, top + 60 * s), 180, 360, fill=(240, 210, 130), outline=(140, 100, 40), width=max(1, int(4 * s)))
        d.rectangle((cx - 92 * s, top - 12 * s, cx + 92 * s, top + 4 * s), fill=(210, 40, 50))
        return lay
    elif kind == "beanie":     # plain charcoal knit, rolled brim, no pompom (red + white read as a Santa hat, Gabriel 26 Dec 2026)
        d.chord((cx - 124 * s, top - 104 * s, cx + 124 * s, top + 74 * s), 180, 360, fill=(74, 78, 92), outline=(30, 32, 42), width=max(1, int(4 * s)))
        for k in range(-3, 4): d.line((cx + k * 32 * s, top - 15 * s, cx + k * 24 * s, top - 82 * s + abs(k) * 12 * s), fill=(54, 58, 70), width=max(1, int(5 * s)))
        d.rounded_rectangle((cx - 132 * s, top - 28 * s, cx + 132 * s, top + 20 * s), radius=int(14 * s), fill=(98, 103, 120), outline=(30, 32, 42), width=max(1, int(4 * s)))
        for k in range(-7, 8): d.line((cx + k * 17 * s, top - 20 * s, cx + k * 17 * s, top + 12 * s), fill=(74, 78, 92), width=max(1, int(4 * s)))
        d.rounded_rectangle((cx + 48 * s, top - 18 * s, cx + 84 * s, top + 10 * s), radius=int(3 * s), fill=(232, 112, 44), outline=(30, 32, 42), width=max(1, int(2 * s)))
    elif kind == "cap":        # peaked cap of the train staff
        d.polygon([(cx - 112 * s, top - 14 * s), (cx - 142 * s, top - 74 * s), (cx - 70 * s, top - 112 * s), (cx + 70 * s, top - 112 * s), (cx + 142 * s, top - 74 * s), (cx + 112 * s, top - 14 * s)], fill=(58, 66, 86), outline=(24, 26, 36), width=max(1, int(4 * s)))
        d.rectangle((cx - 114 * s, top - 40 * s, cx + 114 * s, top - 6 * s), fill=(196, 36, 46), outline=(24, 26, 36), width=max(1, int(3 * s)))
        d.chord((cx - 108 * s, top - 46 * s, cx + 108 * s, top + 34 * s), 0, 180, fill=(30, 32, 42), outline=(12, 12, 18), width=max(1, int(3 * s)))
        d.arc((cx - 84 * s, top - 34 * s, cx + 84 * s, top + 22 * s), 40, 140, fill=(110, 116, 136), width=max(1, int(4 * s)))
        r = 21 * s; d.ellipse((cx - r, top - 66 * s - r, cx + r, top - 66 * s + r), fill=(248, 200, 60), outline=(130, 90, 0), width=max(1, int(3 * s)))
        d.rounded_rectangle((cx - 11 * s, top - 77 * s, cx + 11 * s, top - 57 * s), radius=int(4 * s), fill=(58, 66, 86)); d.line((cx - 8 * s, top - 52 * s, cx + 8 * s, top - 52 * s), fill=(58, 66, 86), width=max(1, int(3 * s)))
    elif kind == "toque":      # chef's hat
        for k, dx in enumerate((-70, 0, 70)):
            r = (62 if k == 1 else 52) * s
            d.ellipse((cx + dx * s - r, top - 150 * s - r * (1.1 if k == 1 else 0.9), cx + dx * s + r, top - 150 * s + r), fill=(252, 252, 252), outline=(170, 170, 180), width=max(1, int(3 * s)))
        d.rectangle((cx - 95 * s, top - 140 * s, cx + 95 * s, top + 4 * s), fill=(252, 252, 252))
        d.line((cx - 95 * s, top - 140 * s, cx - 95 * s, top + 4 * s), fill=(170, 170, 180), width=max(1, int(3 * s)))
        d.line((cx + 95 * s, top - 140 * s, cx + 95 * s, top + 4 * s), fill=(170, 170, 180), width=max(1, int(3 * s)))
        d.rounded_rectangle((cx - 105 * s, top - 26 * s, cx + 105 * s, top + 20 * s), radius=int(10 * s), fill=(240, 240, 244), outline=(170, 170, 180), width=max(1, int(3 * s)))
    elif kind == "hardhat":    # construction / closures
        d.chord((cx - 118 * s, top - 95 * s, cx + 118 * s, top + 60 * s), 180, 360, fill=(250, 200, 30), outline=(130, 95, 0), width=max(1, int(3 * s)))
        d.rounded_rectangle((cx - 20 * s, top - 100 * s, cx + 20 * s, top - 5 * s), radius=int(8 * s), fill=(255, 215, 70))
        d.rounded_rectangle((cx - 150 * s, top - 14 * s, cx + 150 * s, top + 14 * s), radius=int(12 * s), fill=(250, 200, 30), outline=(130, 95, 0), width=max(1, int(3 * s)))
    elif kind == "nightcap":   # floppy sleeping cap
        d.polygon([(cx - 125 * s, top + 8 * s), (cx + 120 * s, top + 8 * s), (cx + 60 * s, top - 110 * s), (cx + 190 * s, top - 30 * s), (cx - 20 * s, top - 120 * s)], fill=(110, 130, 210), outline=(50, 60, 120))
        for x, y in ((-60, -40), (20, -70), (90, -50), (150, -35)): d.ellipse((cx + x * s - 7 * s, top + y * s - 7 * s, cx + x * s + 7 * s, top + y * s + 7 * s), fill=(250, 250, 250))
        d.rounded_rectangle((cx - 135 * s, top - 14 * s, cx + 135 * s, top + 26 * s), radius=int(18 * s), fill=(84, 100, 180), outline=(50, 60, 120), width=max(1, int(3 * s)))
        r = 24 * s; d.ellipse((cx + 190 * s - r, top - 30 * s - r, cx + 190 * s + r, top - 30 * s + r), fill=(250, 210, 90), outline=(150, 110, 20))
    elif kind == "tophat":
        d.rectangle((cx - 72 * s, top - 160 * s, cx + 72 * s, top), fill=(25, 25, 30), outline=(5, 5, 8), width=max(1, int(3 * s)))
        d.rectangle((cx - 72 * s, top - 40 * s, cx + 72 * s, top - 14 * s), fill=(210, 35, 45))
        d.ellipse((cx - 125 * s, top - 14 * s, cx + 125 * s, top + 16 * s), fill=(25, 25, 30), outline=(5, 5, 8), width=max(1, int(3 * s)))
    elif kind == "souwester":  # yellow rain hat
        d.chord((cx - 110 * s, top - 95 * s, cx + 110 * s, top + 60 * s), 180, 360, fill=(250, 200, 40), outline=(150, 110, 10), width=max(1, int(3 * s)))
        d.polygon([(cx - 165 * s, top + 30 * s), (cx - 120 * s, top - 15 * s), (cx + 120 * s, top - 15 * s), (cx + 165 * s, top + 30 * s), (cx + 120 * s, top + 10 * s), (cx - 120 * s, top + 10 * s)], fill=(250, 200, 40), outline=(150, 110, 10))
    elif kind == "bucket":     # tourist bucket hat
        d.polygon([(cx - 95 * s, top), (cx - 75 * s, top - 95 * s), (cx + 75 * s, top - 95 * s), (cx + 95 * s, top)], fill=(225, 205, 160), outline=(130, 110, 70))
        d.rectangle((cx - 92 * s, top - 22 * s, cx + 92 * s, top - 6 * s), fill=(40, 150, 150))
        d.polygon([(cx - 150 * s, top + 28 * s), (cx - 100 * s, top - 6 * s), (cx + 100 * s, top - 6 * s), (cx + 150 * s, top + 28 * s)], fill=(215, 195, 150), outline=(130, 110, 70))
    elif kind == "fedora":     # detective hat
        d.polygon([(cx - 85 * s, top), (cx - 70 * s, top - 95 * s), (cx, top - 75 * s), (cx + 70 * s, top - 95 * s), (cx + 85 * s, top)], fill=(120, 85, 50), outline=(60, 40, 20))
        d.rectangle((cx - 84 * s, top - 26 * s, cx + 84 * s, top - 6 * s), fill=(45, 30, 20))
        d.ellipse((cx - 150 * s, top - 18 * s, cx + 150 * s, top + 22 * s), fill=(120, 85, 50), outline=(60, 40, 20), width=max(1, int(3 * s)))
    elif kind == "crown":      # "#1" / best of
        pts = [(cx - 95 * s, top + 10 * s), (cx - 105 * s, top - 90 * s), (cx - 50 * s, top - 40 * s), (cx, top - 110 * s), (cx + 50 * s, top - 40 * s), (cx + 105 * s, top - 90 * s), (cx + 95 * s, top + 10 * s)]
        d.polygon(pts, fill=(250, 200, 40), outline=(150, 100, 0))
        for x in (-105, 0, 105): r = 12 * s; d.ellipse((cx + x * s - r, top - (90 if x else 110) * s - r, cx + x * s + r, top - (90 if x else 110) * s + r), fill=(250, 200, 40), outline=(150, 100, 0))
        for x in (-50, 0, 50): r = 11 * s; d.ellipse((cx + x * s - r, top - 18 * s - r, cx + x * s + r, top - 18 * s + r), fill=(220, 40, 50))
    elif kind == "headphones": # commute / music
        d.arc((cx - 135 * s, top - 70 * s, cx + 135 * s, top + 170 * s), 190, 350, fill=(30, 30, 36), width=int(16 * s))
        for side in (-1, 1):
            x = cx + side * 132 * s
            d.rounded_rectangle((x - 24 * s, top + 40 * s, x + 24 * s, top + 120 * s), radius=int(16 * s), fill=(30, 30, 36), outline=(255, 70, 170), width=max(1, int(4 * s)))
    elif kind == "party":      # New Year cone hat, tilted, with stripes + pompom
        base_l, base_r, tip = (cx - 70 * s, top + 10 * s), (cx + 80 * s, top + 4 * s), (cx + 40 * s, top - 170 * s)
        d.polygon([base_l, base_r, tip], fill=(140, 60, 220), outline=(60, 20, 110))
        for u in (0.3, 0.6):
            a = (base_l[0] + (tip[0] - base_l[0]) * u, base_l[1] + (tip[1] - base_l[1]) * u)
            b = (base_r[0] + (tip[0] - base_r[0]) * u, base_r[1] + (tip[1] - base_r[1]) * u)
            d.line((a, b), fill=(250, 200, 40), width=int(12 * s))
        for k in range(5):
            r = 10 * s; px, py = tip[0] + 18 * s * math.cos(k * 1.26), tip[1] + 18 * s * math.sin(k * 1.26)
            d.ellipse((px - r, py - r, px + r, py + r), fill=(255, 90, 170))
    return lay
