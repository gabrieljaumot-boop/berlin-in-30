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

def draw(img, emo, x, y, lt, t, size=250):
    """x, y = top-centre of Panot's head. lt = time in current scene."""
    d = ImageDraw.Draw(img); s = size / 250; a = ease_out(prog(lt, 0.05, 0.25))
    if a <= 0: return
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
    P = int(0.7 * size); big = Image.new("RGBA", (lay.width + 2 * P, lay.height + 2 * P), (0, 0, 0, 0)); big.alpha_composite(lay, (P, P)); lay = big
    d = ImageDraw.Draw(lay); s = size / 250
    cx, top = lay.width / 2, lay.height / 2 - 0.785 * size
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
        d.rectangle((cx - 92 * s, top - 12 * s, cx + 92 * s, top + 4 * s), fill=(40, 110, 200))
        return lay
    elif kind == "beanie":
        d.chord((cx - 128 * s, top - 110 * s, cx + 128 * s, top + 70 * s), 180, 360, fill=(40, 110, 220), outline=(15, 40, 90), width=max(1, int(3 * s)))
        d.rounded_rectangle((cx - 135 * s, top - 22 * s, cx + 135 * s, top + 22 * s), radius=int(14 * s), fill=(250, 200, 40), outline=(120, 90, 10), width=max(1, int(3 * s)))
        r = 24 * s; d.ellipse((cx - r, top - 135 * s - r, cx + r, top - 135 * s + r), fill=(250, 200, 40))
    return lay
