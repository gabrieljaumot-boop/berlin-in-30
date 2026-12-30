import numpy as np
"""Scene templates. Each template draws on a transparent 1080x1920 layer in 'graphics space'
(content between y~400 and y~1220; the layer is later scaled 0.92 and moved up).
Signature: tpl(img, lt, dur, v, t, inst)  lt = time in scene, dur = scene length, v = visual dict,
t = global time, inst = True for the first scene (main elements visible from frame 0)."""
import math
from PIL import Image, ImageDraw
from .common import *
from . import icons

def _pop(lt, at, inst, d=0.35):
    if inst and at <= 0.05: return 1 + 0.07 * math.exp(-lt * 7)
    return ease_back(prog(lt, at, d))

def _col(v, key, default):
    c = v.get(key, default)
    return COLORS.get(c, c) if isinstance(c, str) else tuple(c)

def _icon(img, name, cx, cy, size, col, t, scale=1.0, alpha=1.0):
    fn = icons.ICONS.get(name)
    if not fn or scale <= 0.01: return
    paste(img, fn(int(size), col, t), cx, cy, scale, alpha)

def _arrow(img, a, x1, y1, length=320, rise=90, col=GREEN):
    if a <= 0: return
    d = ImageDraw.Draw(img)
    x2, y2 = x1 + length * a, y1 - rise * a
    d.line((x1, y1, x2, y2), fill=col + (255,), width=14)
    ang = math.atan2(y2 - y1, x2 - x1)
    d.polygon([(x2 + 36 * math.cos(ang + k), y2 + 36 * math.sin(ang + k)) for k in (0, 2.4, -2.4)], fill=col + (255,))

def _after(img, lt, v, y=960):
    """Optional second beat: {'at': s, 'text': '...', 'color': 'yellow', 'arrow': 'up'|'down'}"""
    af = v.get("after")
    if not af or lt < af["at"]: return False
    pill(img, af["text"], W / 2, y, _col(af, "color", "yellow"), NAVY if af.get("color", "yellow") in ("yellow", "white") else WHITE, size=50, scale=ease_back(prog(lt, af["at"], 0.35)))
    if af.get("arrow") == "up": _arrow(img, ease_out(prog(lt, af["at"] + 0.25, 0.4)), 380, y + 150)
    if af.get("arrow") == "down": _arrow(img, ease_out(prog(lt, af["at"] + 0.25, 0.4)), 380, y + 60, rise=-90, col=RED)
    return True

def number(img, lt, dur, v, t, inst):
    """Big figure. v: label, label_color, value | count{from,to,fmt}, sub, icon, icon_color, after"""
    if v.get("label"):
        pill(img, v["label"], W / 2, 470, _col(v, "label_color", "red"), WHITE if v.get("label_color", "red") in ("red", "navy") else NAVY, size=54, scale=1 if inst else _pop(lt, 0.05, inst))
    val = v.get("value", "")
    if "count" in v and not inst:
        c = v["count"]; x = c["from"] + (c["to"] - c["from"]) * ease_out(prog(lt, c.get("at", 0.3), c.get("dur", 1.2)))
        val = c.get("fmt", "{:,.0f}").format(x)
    shake = 10 * math.exp(-lt * 6) * math.sin(lt * 60) if inst else 0
    f = fit_font(val, ANTON, 250, 900)
    text(img, val, f, W / 2 + shake, 700, _col(v, "color", "yellow"), scale=_pop(lt, 0.0 if inst else 0.2, inst, 0.45), stroke=6, stroke_fill=(30, 20, 0))
    if v.get("sub"):
        text(img, v["sub"].upper(), fit_font(v["sub"].upper(), MONT, 54, 960, "Black"), W / 2, 880, _col(v, "sub_color", "white"), alpha=1 if inst else ease_out(prog(lt, 0.6, 0.4)))
    shown = _after(img, lt, v)
    if v.get("icon") and not shown:
        a = 1.0 if inst else ease_out(prog(lt, 0.6, 0.4))
        af = v.get("after")
        if af: a *= 1 - ease_out(prog(lt, af["at"] - 0.2, 0.2))
        _icon(img, v["icon"], W / 2, 1040, 260, _col(v, "icon_color", "red"), t, alpha=a)
    if v.get("source"):
        text(img, v["source"], font(MONT, 28, "SemiBold"), W / 2, 1200, SOFT, alpha=1 if inst else ease_out(prog(lt, 1.0, 0.4)))

def headline(img, lt, dur, v, t, inst):
    """v: kicker, title, sub, stamp, stamp_at, icon"""
    if v.get("kicker"): text(img, v["kicker"].upper(), font(MONT, 44, "Black"), W / 2, 440, (238, 241, 247), stroke=3, stroke_fill=NAVY, alpha=1 if inst else ease_out(prog(lt, 0, 0.3)))
    lines = wrap(v["title"].upper(), font(ANTON, 200), 960)
    size = 200 if len(lines) == 1 else 150
    lines = wrap(v["title"].upper(), font(ANTON, size), 960)[:2]
    for k, ln in enumerate(lines):
        text(img, ln, fit_font(ln, ANTON, size, 980), W / 2, 590 + k * (size * 1.0) - (len(lines) - 1) * size * 0.3, WHITE, scale=_pop(lt, 0.05 + 0.1 * k, inst, 0.4))
    yb = 590 + len(lines) * size * 0.75
    if v.get("sub"):
        f = font(MONT, 36, "SemiBold")
        for k, ln in enumerate(wrap(v["sub"], f, 900)[:2]):
            text(img, ln, f, W / 2, yb + k * 48, SOFT, alpha=1 if inst else ease_out(prog(lt, 0.4, 0.4)))
    if v.get("stamp"):
        p = prog(lt, v.get("stamp_at", min(2.0, dur * 0.45)), 0.25)
        if p > 0:
            s = v["stamp"].upper(); f = fit_font(s, ANTON, 104, 640)
            tl = text_layer(s, f, _col(v, "stamp_color", "red"))
            lay = Image.new("RGBA", (tl.width + 80, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.rounded_rectangle((6, 6, lay.width - 6, 194), radius=26, outline=_col(v, "stamp_color", "red") + (255,), width=12)
            lay.alpha_composite(tl, ((lay.width - tl.width) // 2, (200 - tl.height) // 2))
            paste(img, lay, W / 2, 1000, scale=1.8 - 0.8 * ease_out(p), alpha=ease_out(p), rot=-7)
    elif v.get("icon"):
        _icon(img, v["icon"], W / 2, 1040, 240, _col(v, "icon_color", "yellow"), t, scale=_pop(lt, 0.6, inst))

def question(img, lt, dur, v, t, inst):
    """v: icon, line (small, white), big (yellow), big_at"""
    if v.get("icon"):
        _icon(img, v["icon"], W / 2, 640, 300, _col(v, "icon_color", "white"), t, scale=_pop(lt, 0.0, inst), alpha=0.9)
    if v.get("line"):
        s = v["line"].upper(); text(img, s, fit_font(s, MONT, 56, 980, "Black"), W / 2, 920, WHITE, alpha=1 if inst else ease_out(prog(lt, 0.2, 0.4)))
    if v.get("big"):
        s = v["big"].upper(); text(img, s, fit_font(s, ANTON, 130, 900), W / 2, 1060, YEL, scale=_pop(lt, v.get("big_at", min(1.5, dur * 0.6)), inst))

def bars(img, lt, dur, v, t, inst):
    """v: kicker, title, icon, bars[{label, value, max=100, suffix='%', color, at}]"""
    if v.get("kicker"): pill(img, v["kicker"].upper(), W / 2, 470, YEL, NAVY, size=54, scale=_pop(lt, 0.0, inst))
    if v.get("title"):
        s = v["title"].upper(); f = fit_font(s, ANTON, 170, 760)
        if v.get("icon"): _icon(img, v["icon"], W / 2 - text_layer(s, f, WHITE).width / 2 - 70, 640, 110, YEL, t, scale=_pop(lt, 0.6, inst))
        text(img, s, f, W / 2 + (40 if v.get("icon") else 0), 640, WHITE, scale=_pop(lt, 0.6, inst, 0.4))
    d = ImageDraw.Draw(img)
    n = len(v["bars"])
    for k, b in enumerate(v["bars"]):
        at = b.get("at", 1.2 + k * max(0.8, (dur - 2.0) / max(1, n)))
        a = ease_out(prog(lt, at, 0.3)); f = ease_out(prog(lt, at + 0.1, 0.9))
        if a <= 0: continue
        y = 860 + k * (210 if n <= 2 else 150); x0, bw, bh = 150, 780, 70 if n <= 2 else 56
        col = _col(b, "color", "yellow" if k == 0 else "white")
        mx = b.get("max", 100)
        d.rounded_rectangle((x0, y, x0 + bw, y + bh), radius=bh // 2, fill=(255, 255, 255, int(45 * a)))
        if f > 0: d.rounded_rectangle((x0, y, x0 + max(bh, bw * b["value"] / mx * f), y + bh), radius=bh // 2, fill=col + (255,))
        num = b["value"] * f
        dec = b.get("decimals", (2 if "€" in b.get("prefix", "") else 1) if isinstance(b["value"], float) and b["value"] % 1 else 0)
        txt = b.get("prefix", "") + (f"{num:.{dec}f}" if dec else f"{int(round(num))}") + b.get("suffix", "%")
        lay = text_layer(txt, font(ANTON, 96 if n <= 2 else 80), col)
        paste(img, lay, x0 + lay.width / 2, y - 55, alpha=a)
        text(img, b["label"].upper(), font(MONT, 40 if n <= 2 else 34, "Black"), x0 + lay.width + 30 + text_layer(b["label"].upper(), font(MONT, 40 if n <= 2 else 34, "Black"), WHITE).width / 2, y - 45, WHITE, alpha=a)

def icon_text(img, lt, dur, v, t, inst):
    """v: icon, icon_color, title, pill, pill_color, progress (bool) | progress_label"""
    if v.get("icon"):
        _icon(img, v["icon"], W / 2, 560, 300, _col(v, "icon_color", "yellow"), t, scale=_pop(lt, 0.0, inst) * (1 + 0.03 * math.sin(lt * 8)))
    s = v.get("title", "").upper(); y_end = 880
    if s:
        size = 150
        while size > 90 and len(wrap(s, font(ANTON, size), 980)) > 2: size -= 15
        lines = wrap(s, font(ANTON, size), 980)[:3]
        y0 = (600 if v.get("_card") else 830) - (len(lines) - 1) * size * 0.45   # photo card below: lift the title
        for k, ln in enumerate(lines):
            text(img, ln, fit_font(ln, ANTON, size, 980), W / 2, y0 + k * size * 0.95, WHITE, scale=_pop(lt, 0.35 + 0.1 * k, inst, 0.4))
        y_end = y0 + (len(lines) - 1) * size * 0.95 + size * 0.55
    if v.get("pill"):
        pill(img, v["pill"].upper(), W / 2, (y_end + 60) if v.get("_card") else max(990, y_end + 70), _col(v, "pill_color", "yellow"), NAVY if v.get("pill_color", "yellow") in ("yellow", "white") else WHITE, size=52, scale=_pop(lt, 0.8, inst))
    if v.get("progress"):
        a = ease_out(prog(lt, 1.0, 0.3)); fill = ease_out(prog(lt, 1.1, 1.8))
        if a > 0:
            d = ImageDraw.Draw(img); bx, by, bw, bh = W / 2 - 230, 1090, 440, 120
            d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=22, outline=(255, 255, 255, int(255 * a)), width=8)
            d.rounded_rectangle((bx + bw + 6, by + 35, bx + bw + 26, by + bh - 35), radius=6, fill=(255, 255, 255, int(255 * a)))
            if fill > 0: d.rounded_rectangle((bx + 16, by + 16, bx + 16 + (bw - 32) * fill, by + bh - 16), radius=12, fill=GREEN + (255,))
            text(img, f"{int(100 * fill)}%", font(MONT, 52, "Black"), W / 2 - 10, by + bh / 2, WHITE, alpha=a, stroke=5, stroke_fill=NAVY)

def listing(img, lt, dur, v, t, inst):
    """v: kicker, items [up to 4 short strings], icons [optional per item]"""
    if v.get("kicker"): pill(img, v["kicker"].upper(), W / 2, 470, _col(v, "kicker_color", "yellow"), NAVY, size=54, scale=_pop(lt, 0.0, inst))
    items = v["items"][:4]; n = len(items)
    for k, it in enumerate(items):
        at = v.get("at", [])[k] if k < len(v.get("at", [])) else 0.5 + k * max(0.6, (dur - 1.5) / n)
        a = ease_out(prog(lt, at, 0.35)); y = 620 + k * 150
        if a <= 0: continue
        dx = (1 - a) * 120
        ic = (v.get("icons") or [None] * n)[k] if k < len(v.get("icons") or []) else None
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((90 + dx, y - 58, 990 + dx, y + 58), radius=30, fill=(255, 255, 255, int(235 * a)))
        if ic: _icon(img, ic, 160 + dx, y, 80, RED, t, alpha=a)
        else: text(img, str(k + 1), font(ANTON, 80), 160 + dx, y, RED, alpha=a)
        s = it.upper(); f = fit_font(s, MONT, 46, 700, "Black", 26)
        lay = text_layer(s, f, NAVY); paste(img, lay, 230 + dx + lay.width / 2, y, alpha=a)

def versus(img, lt, dur, v, t, inst):
    """v: kicker, left{label,value}, right{label,value}, change (e.g. '+23%'), change_color
    or rows [{label, before, after, at, to, same, good}] = a before/after table (each row compares one thing with itself), heads [before, after]"""
    if v.get("rows"): return before_after(img, lt, dur, v, t, inst)
    if v.get("kicker"): pill(img, v["kicker"].upper(), W / 2, 470, YEL, NAVY, size=54, scale=_pop(lt, 0.0, inst))
    for k, side in enumerate(("left", "right")):
        s = v[side]; cx = W / 2 + (-265 if k == 0 else 265); at = 0.4 + k * min(1.2, dur * 0.25)
        a = _pop(lt, at, inst and k == 0)
        text(img, s["label"].upper(), font(MONT, 46, "Black"), cx, 620, SOFT if k == 0 else YEL, scale=a)
        val = s["value"]; text(img, val, fit_font(val, ANTON, 170, 400), cx, 760, WHITE if k == 0 else YEL, scale=a)
    if v.get("change"):
        p = ease_back(prog(lt, v.get("change_at", min(2.2, dur * 0.55)), 0.35))
        pill(img, v["change"], W / 2, 960, _col(v, "change_color", "red"), WHITE, size=70, scale=p)
    text(img, "→", font(MONT, 70, "Black"), W / 2, 765, WHITE, alpha=ease_out(prog(lt, 0.8, 0.3)))

def before_after(img, lt, dur, v, t, inst):
    """One card per row: the thing, its old price (struck through) and its new price. at / to = seconds or "@word" cues."""
    rows = v["rows"][:3]; n = len(rows); h1, h2 = v.get("heads", ["BEFORE", "NOW"])
    if v.get("kicker"): pill(img, v["kicker"].upper(), W / 2, 460, YEL, NAVY, size=54, scale=_pop(lt, 0.0, inst))
    ch = 330 if n == 1 else 262
    for k, r in enumerate(rows):
        at = r.get("at", 0.3 + k * dur * 0.45); to = max(at + 0.25, r.get("to", at + 0.9))
        a = ease_out(prog(lt, at, 0.3))
        if a <= 0.01: continue
        y0 = 545 + k * (ch + 26); lay = Image.new("RGBA", (1010, ch), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        col = WHITE if r.get("same") else GREEN if r.get("good") else YEL
        d.rounded_rectangle((3, 3, 1006, ch - 4), radius=40, fill=(13, 18, 34, 214), outline=(255, 255, 255, 60), width=3)
        text(lay, r["label"].upper(), fit_font(r["label"].upper(), MONT, 44, 900, "Black"), 505, 48, WHITE)
        ym = 88 + (ch - 100) * 0.60; big = 150 if n == 1 else 122
        text(lay, h1.upper(), font(MONT, 28, "Black"), 235, 98, SOFT)
        old = text_layer(r["before"], fit_font(r["before"], ANTON, int(big * 0.82), 290), SOFT); paste(lay, old, 235, ym)
        q = ease_out(prog(lt, to, 0.22))
        if q > 0:
            if not r.get("same"):
                x1, x2 = 235 - old.width / 2 - 12, 235 + old.width / 2 + 12
                d.line((x1, ym + 14, x1 + (x2 - x1) * q, ym + 14 - 28 * q), fill=RED + (255,), width=11)
            text(lay, h2.upper(), font(MONT, 28, "Black"), 745, 98, col, alpha=q)
            text(lay, r["after"], fit_font(r["after"], ANTON, big, 385), 745, ym, col, scale=_pop(lt, to, False, 0.3))
            if r.get("same"): text(lay, "=", font(MONT, 90, "Black"), 455, ym, WHITE, alpha=q)
        if not r.get("same"):
            x = 418 + 7 * math.sin(t * 5); d.line((x, ym, x + 52, ym), fill=(255, 255, 255, 230), width=11); d.polygon([(x + 48, ym - 24), (x + 84, ym), (x + 48, ym + 24)], fill=(255, 255, 255, 230))
        paste(img, lay, W / 2, y0 + ch / 2 + 40 * (1 - a), alpha=a)

def cta(img, lt, dur, v, t, inst):
    """v: line1, line2, bubble, follow_at (seconds; default dur-1.8)"""
    text(img, v.get("line1", "").upper(), fit_font(v.get("line1", "").upper(), ANTON, 170, 980), W / 2, 520, WHITE, scale=_pop(lt, 0.0, inst))
    if v.get("line2"):
        s = v["line2"].upper(); text(img, s, fit_font(s, ANTON, 140, 980), W / 2, 690, YEL, scale=_pop(lt, 0.15, inst))
    fa = v.get("follow_at", max(1.6, dur - 1.8))
    a = ease_back(prog(lt, 1.0, 0.4)) * (1 - ease_out(prog(lt, fa, 0.2)))   # bubble makes room for the follow pill
    if v.get("verdict"):                                   # Bärli's verdict: a rubber stamp slams down (recurring payoff ritual)
        va = v.get("verdict_at", min(1.0, dur * 0.3)); p = prog(lt, va, 0.22)
        if inst: p = 1.0
        if p > 0:
            s = v["verdict"].upper(); col = _col(v, "verdict_color", "green")
            f = fit_font(s, ANTON, 120, 700); tl = text_layer(s, f, col)
            bw, bh = tl.width + 110, tl.height + 90
            lay = Image.new("RGBA", (bw, bh + 56), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.rounded_rectangle((8, 8, bw - 8, bh - 8), radius=28, fill=(12, 18, 40, 150), outline=col + (255,), width=14)
            d.rounded_rectangle((24, 24, bw - 24, bh - 24), radius=18, outline=col + (150,), width=4)
            lay.alpha_composite(tl, ((bw - tl.width) // 2, (bh - tl.height) // 2))
            sub = text_layer("BÄRLI'S VERDICT", font(MONT, 30, "Black"), WHITE, stroke=4, stroke_fill=NAVY)
            lay.alpha_composite(sub, ((bw - sub.width) // 2, bh - 4))
            out = ease_out(prog(lt, fa - 0.15, 0.2))           # shrinks away to make room for the follow pill
            if out < 1: paste(img, lay, W / 2, 935, scale=(2.2 - 1.2 * ease_out(p)) * (1 - 0.6 * out), alpha=min(1.0, p * 1.6) * (1 - out), rot=-8)
        a = 0
    if a > 0.01 and v.get("bubble"):
        s = v["bubble"].upper(); tl = text_layer(s, fit_font(s, MONT, 46, 700, "Black"), NAVY)
        bw = tl.width + 90
        lay = Image.new("RGBA", (bw, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((0, 0, bw, 200), radius=50, fill=WHITE + (255,)); d.polygon([(120, 195), (200, 195), (110, 258)], fill=WHITE + (255,))
        lay.alpha_composite(tl, ((bw - tl.width) // 2, (200 - tl.height) // 2)); paste(img, lay, W / 2, 950, scale=a)
    if 1.4 < lt < fa and not v.get("verdict"):
        text(img, "↓", font(MONT, 120, "Black"), W / 2, 1150 + 18 * math.sin(lt * 7), YEL, alpha=ease_out(prog(lt, 1.4, 0.3)))
    if lt >= fa:
        r_ = (v.get("_reason") or "").upper()                   # v7: the pill says why to follow ("FOLLOW FOR LOCAL PRICES")
        s_ = ("FOLLOW " + (r_ if r_.startswith("FOR ") else "FOR " + r_)) if r_ else "FOLLOW  BERLIN IN 30"
        pill(img, s_, W / 2, 905, RED, WHITE, size=56, scale=ease_back(prog(lt, fa, 0.4)))
    for k, (fx, fy, fs, fr) in enumerate(v.get("flags") or []):
        paste(img, icons.ICONS[v.get("flag_icon", "flag_cl")](fs, None, t + k * 0.4), fx, fy, scale=_pop(lt, 0.3 + 0.1 * k, inst), rot=fr + 4 * math.sin(lt * 3 + k))

def hook(img, lt, dur, v, t, inst):
    """Clickbait title card. v: lines [str], hot [words to colour], icon, sticker (small tag above), color"""
    lines = v["lines"][:4]; hot = [h.upper() for h in v.get("hot", [])]
    full = v.get("_full"); bt = v.get("_beat")
    if full and bt is not None and lt >= bt and v.get("lines2"):        # hook v4 beat: the second line set replaces the first
        lines = v["lines2"][:4]; lt_l = lt - bt; inst_l = False
    else: lt_l, inst_l = lt, inst
    # rotating sunburst behind the hook (cover-frame punch); hook v4 keeps the real footage clean instead
    rays = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(rays)
    cx0, cy0 = W / 2, 700; R = 1400; n = 18; rot0 = lt * 0.25
    for k in range(n):
        a0 = rot0 + k * 2 * math.pi / n; a1 = a0 + math.pi / n * 0.55
        dr.polygon([(cx0, cy0), (cx0 + R * math.cos(a0), cy0 + R * math.sin(a0)), (cx0 + R * math.cos(a1), cy0 + R * math.sin(a1))], fill=tuple(v.get("_hot", YEL)) + (40,))
    if not full: img.alpha_composite(rays)
    if v.get("sticker"):
        from . import brand
        tn = v.get("_topic", "news"); tc = v.get("_tcol") or brand.TOPICS.get(tn, brand.TOPICS["news"])[0]
        if v.get("sticker_color"): tc = _col(v, "sticker_color", "yellow")
        dark_txt = (0.299 * tc[0] + 0.587 * tc[1] + 0.114 * tc[2] > 165)
        pill(img, v["sticker"].upper(), W / 2 + 45, 430, tc, NAVY if dark_txt else WHITE, size=46, scale=_pop(lt, 0.0, inst))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); pill(lay, v["sticker"].upper(), 0, -999, tc, WHITE, size=46)
        tw = text_layer(v["sticker"].upper(), fit_font(v["sticker"].upper(), MONT, 46, 892, "Black", 28), WHITE).width + 68
        paste(img, brand.badge(116, tn, tuple(tc), v.get("badge_icon")), W / 2 + 45 - tw / 2 - 62, 430, scale=_pop(lt, 0.0, inst), rot=-8 + 4 * math.sin(lt * 3))
    y = 560; shake = 12 * math.exp(-lt_l * 5) * math.sin(lt_l * 55)
    cm = v.get("comment")
    if cm:   # "Panot responds": a follower's real comment as a speech bubble above the hook lines (no Instagram branding)
        p = _pop(lt, 0.0, inst); d = ImageDraw.Draw(img)
        txt = "".join(ch for ch in cm["text"] if ord(ch) < 0x2000).strip(); fb = font(MONT, 40, "Bold"); ls = wrap(txt, fb, 760)[:3]
        h = 70 + 50 * len(ls); x0, y0 = 120, 525
        bub = Image.new("RGBA", (860, h + 40), (0, 0, 0, 0)); bd = ImageDraw.Draw(bub)
        bd.rounded_rectangle((0, 0, 860, h), radius=34, fill=(255, 255, 255, 245)); bd.polygon([(90, h - 2), (150, h - 2), (95, h + 36)], fill=(255, 255, 255, 245))
        bd.ellipse((26, 22, 70, 66), fill=(200, 205, 220))
        bub.alpha_composite(text_layer(cm.get("user", "@follower"), font(MONT, 32, "Black"), (120, 128, 150)), (86, 24))
        for i, l in enumerate(ls): bub.alpha_composite(text_layer(l, fb, NAVY), (30, 70 + 48 * i))
        paste(img, bub, W / 2, y0 + (h + 40) / 2, scale=p, rot=-2)
        y = y0 + h + 110
    for k, ln in enumerate(lines):
        words = ln.upper().split(); f = fit_font(ln.upper(), ANTON, 150, 840)
        hc = tuple(v.get("_hot", YEL))
        lays = [text_layer(w, f, (hc if (w.strip("…!?.,") in hot or w in hot or w.strip("…!?.,") in [h.strip("…!?.,") for h in hot]) else WHITE), stroke=9, stroke_fill=(0, 0, 0)) for w in words]
        gap = 26; total = sum(l.width for l in lays) + gap * (len(lays) - 1)
        lay = Image.new("RGBA", (total + 10, max(l.height for l in lays) + 10), (0, 0, 0, 0)); x = 0
        for l in lays: lay.alpha_composite(l, (x, 0)); x += l.width + gap
        a = _pop(lt_l, 0.0 if inst_l else 0.08 * k, inst_l and True, 0.25)
        if full and bt is not None and not v.get("lines2") and lt >= bt and any(h in ln.upper() for h in hot):
            a *= 1 + 0.22 * math.exp(-(lt - bt) * 9)               # no second text: the hot line re-slams on the beat
        paste(img, lay, W / 2 + shake * (1 if k % 2 else -1), y, scale=a, rot=(-3 if k % 2 == 0 else 2.5))
        y += lay.height * 1.04
    if v.get("icon") and not full:
        sc_ = (1.0 if inst else ease_back(prog(lt, 0.3, 0.35))) * (1 + 0.06 * math.sin(lt * 9))
        paste(img, icons.ICONS[v["icon"]](300, _col(v, "icon_color", "yellow"), t), v.get("icon_x", 250), y + 170, scale=sc_, rot=10 * math.sin(lt * 4))
    for k, (fx, fy, fs, fr) in enumerate(v.get("flags") or []):
        sc_ = (1.0 if inst else ease_back(prog(lt, 0.2 + 0.1 * k, 0.35))) * (1 + 0.04 * math.sin(lt * 7 + k))
        paste(img, icons.ICONS[v.get("flag_icon", "flag_cl")](fs, None, t + k * 0.4), fx, fy, scale=sc_, rot=fr + 4 * math.sin(lt * 3 + k))

def guess(img, lt, dur, v, t, inst):
    """Quiz: v: kicker, question, options [2-3], answer (index). The scene needs "pause": ~2.0 so the
    countdown (3-2-1) runs in silence at the end, then the right option lights up green."""
    cd = v.get("_cd", 2.0); t_cd = dur - cd; t_rev = dur - 0.55
    pill(img, (v.get("kicker") or "GUESS!").upper(), W / 2, 470, tuple(v.get("_hot", YEL)), NAVY, size=54, scale=_pop(lt, 0.0, inst))
    q = v["question"].upper(); f = fit_font(q, ANTON, 96, 900)
    for i, ln in enumerate(wrap(q, f, 900)[:2]): text(img, ln, f, W / 2, 590 + i * 100, WHITE, stroke=6, scale=_pop(lt, 0.1, inst))
    opts = v["options"][:3]; d = ImageDraw.Draw(img); revealed = lt >= t_rev
    for k, o in enumerate(opts):
        a = ease_out(prog(lt, 0.5 + 0.35 * k, 0.3)); y = 830 + k * 128
        if a <= 0: continue
        right = k == v.get("answer", 0)
        bg = (255, 255, 255, int(235 * a))
        if revealed: bg = (40, 190, 100, 255) if right else (255, 255, 255, 90)
        sc_ = 1 + (0.08 * math.exp(-(lt - t_rev) * 8) if revealed and right else 0)
        w2 = 400 * sc_
        d.rounded_rectangle((W / 2 - w2 - (1 - a) * 80, y - 54 * sc_, W / 2 + w2 - (1 - a) * 80, y + 54 * sc_), radius=30, fill=bg)
        lab = "ABC"[k]
        text(img, lab, font(ANTON, 70), W / 2 - w2 + 60, y, RED if not (revealed and right) else WHITE, alpha=a)
        s = o.upper(); fo = fit_font(s, MONT, 52, 560, "Black", 28)
        text(img, s, fo, W / 2 + 30, y, NAVY if not (revealed and right) else WHITE, alpha=a if not (revealed and not right) else 0.45)
        if revealed and right:
            cx_ = W / 2 + w2 - 70; d.line([(cx_ - 26, y), (cx_ - 6, y + 22), (cx_ + 30, y - 24)], fill=WHITE, width=14, joint="curve")
    if t_cd <= lt < t_rev:   # countdown ring
        p = (lt - t_cd) / max(0.1, t_rev - t_cd); n = 3 - min(2, int(p * 3))
        cx, cy, r = W - 250, 1200, 95
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(15, 20, 40, 220))
        d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * (1 - (p * 3 % 1)), fill=tuple(v.get("_hot", YEL)), width=12)
        text(img, str(n), font(ANTON, 120), cx, cy, WHITE, scale=1 + 0.25 * math.exp(-((p * 3) % 1) * 8))

def myth(img, lt, dur, v, t, inst):
    """Myth or true: v: kicker, statement, verdict ("MYTH"|"TRUE"), verdict_at, sub"""
    pill(img, (v.get("kicker") or "MYTH OR TRUE?").upper(), W / 2, 470, tuple(v.get("_hot", YEL)), NAVY, size=54, scale=_pop(lt, 0.0, inst))
    s = '"' + v["statement"].upper() + '"'; f = font(ANTON, 104)
    lines = wrap(s, f, 940)[:3]
    for i, ln in enumerate(lines): text(img, ln, f, W / 2, 610 + i * 110, WHITE, stroke=6, scale=_pop(lt, 0.08 * i, inst))
    mid = 610 + (len(lines) - 1) * 55
    if v.get("sub"):
        ys = 610 + len(lines) * 110 + 20
        text(img, v["sub"], fit_font(v["sub"], MONT, 44, 900, "Bold", 26), W / 2, ys, WHITE, alpha=ease_out(prog(lt, v.get("verdict_at", min(1.8, dur * 0.55)) + 0.4, 0.3)))
    at = v.get("verdict_at", min(1.8, dur * 0.55)); p = ease_back(prog(lt, at, 0.3))
    if p > 0:
        ok = v.get("verdict", "MYTH").upper() == "TRUE"; col = (40, 190, 100) if ok else RED
        lay = Image.new("RGBA", (620, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((10, 10, 610, 190), radius=26, fill=(255, 255, 255, 60), outline=col, width=16)
        paste(lay, text_layer("TRUE" if ok else "MYTH", font(ANTON, 140), col), 310, 100)
        paste(img, lay, W / 2, mid, scale=p * (1 + 0.6 * math.exp(-(lt - at) * 10)), rot=-10)

def rank(img, lt, dur, v, t, inst):
    """Countdown item: v: n (5..1), of (5), title, sub, icon"""
    n = int(v.get("n", 1)); hc = tuple(v.get("_hot", YEL))
    p = _pop(lt, 0.0, inst); d = ImageDraw.Draw(img)
    cx, cy, r = W / 2, 540, 125 * p
    if r > 2:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=hc + (255,), outline=WHITE, width=10)
        text(img, f"#{n}", font(ANTON, 140), cx, cy + 4, NAVY, scale=p)
    if v.get("of"):   # progress dots
        for k in range(int(v["of"])):
            on = (int(v["of"]) - k) >= n
            x = W / 2 + (k - (int(v["of"]) - 1) / 2) * 46
            d.ellipse((x - 12, 700 - 12, x + 12, 700 + 12), fill=(hc if on else (255, 255, 255)) + ((255,) if on else (90,)))
    title = v["title"].upper(); lines = wrap(title, font(ANTON, 116), 960)[:2]
    for i, ln in enumerate(lines): text(img, ln, font(ANTON, 116), W / 2, 800 + i * 118, WHITE, stroke=6, scale=_pop(lt, 0.15 + 0.08 * i, inst))
    if v.get("sub"):
        ys = 800 + len(lines) * 118 + 10
        pill(img, v["sub"], W / 2, ys, (15, 20, 40), WHITE, size=42, scale=_pop(lt, 0.4, inst))

# Berlin places for the map template (lat, lon)
PLACES = {
    "alexanderplatz": (52.5219, 13.4132), "brandenburger tor": (52.5163, 13.3777), "gendarmenmarkt": (52.5136, 13.3925),
    "potsdamer platz": (52.5096, 13.3759), "hauptbahnhof": (52.5251, 13.3694), "museumsinsel": (52.5169, 13.4019),
    "humboldt forum": (52.5174, 13.4020), "rotes rathaus": (52.5185, 13.4082), "fernsehturm": (52.5208, 13.4094),
    "breitscheidplatz": (52.5050, 13.3360), "kurfürstendamm": (52.5030, 13.3290), "schloss charlottenburg": (52.5208, 13.2957),
    "tempelhofer feld": (52.4730, 13.4040), "görlitzer park": (52.4970, 13.4370), "mauerpark": (52.5430, 13.4020),
    "east side gallery": (52.5050, 13.4397), "oberbaumbrücke": (52.5017, 13.4456), "warschauer straße": (52.5058, 13.4497),
    "ostkreuz": (52.5030, 13.4690), "südkreuz": (52.4753, 13.3655), "tiergarten": (52.5145, 13.3501),
    "kreuzberg": (52.4986, 13.4030), "friedrichshain": (52.5120, 13.4540), "neukölln": (52.4810, 13.4350),
    "prenzlauer berg": (52.5390, 13.4240), "schöneberg": (52.4830, 13.3540), "wedding": (52.5500, 13.3600),
    "richardplatz": (52.4744, 13.4425), "alt-rixdorf": (52.4744, 13.4425), "karl-marx-straße": (52.4766, 13.4396),
    "ber airport": (52.3667, 13.5033), "wannsee": (52.4210, 13.1790), "teufelsberg": (52.4977, 13.2410),
}
def _proj(pins):
    """Auto-fit projection for the pins (equal km scale on both axes), box x 110..970, y 540..950."""
    pts = [PLACES.get(str(p.get("place", "")).lower(), (p.get("lat"), p.get("lon"))) for p in pins]
    pts = [q for q in pts if q[0] is not None] or [(52.5200, 13.4050)]
    la0, la1 = min(q[0] for q in pts), max(q[0] for q in pts); lo0, lo1 = min(q[1] for q in pts), max(q[1] for q in pts)
    cl, co = (la0 + la1) / 2, (lo0 + lo1) / 2
    kx = 67.8; ky = 111.2                      # km per degree at 52.5 N
    span_km = max((lo1 - lo0) * kx / 860, (la1 - la0) * ky / 410, 2.5 / 860)   # km per px
    s = span_km * 1.35
    def f(lat, lon): return 540 + (co - co) + (lon - co) * kx / s + 0 + 0 * lat + (W / 2 - 540) + 0, 745 - (lat - cl) * ky / s
    return f

def bcnmap(img, lt, dur, v, t, inst):
    """Detailed Berlin map (see citymap.py): v: kicker, pins [{place | lat/lon, label, color}], route (bool), cuts [[i, j]], zoom ("city" | factor)"""
    from . import citymap
    citymap.draw(img, lt, dur, v, inst, PLACES, v.get("_hot"))

def citymap(img, lt, dur, v, t, inst):
    """Kicker of a big-map scene. The map itself, its pins and labels are the full-screen background (see bigmap.py)."""
    if v.get("kicker"): pill(img, v["kicker"].upper(), W / 2, 432, _col(v, "_hot", "yellow"), NAVY, size=50, scale=_pop(lt, 0.0, inst))

def split(img, lt, dur, v, t, inst):
    """Split screen (TOURIST vs LOCAL): photo on top, photo2 below (drawn by the renderer).
    v: top{label, place, price}, bottom{label, place, price}, strike_at, reveal_at. Top price gets a red strike, bottom price pops."""
    tp, bt = v.get("top", {}), v.get("bottom", {})
    sa = v.get("strike_at", min(1.5, dur * 0.38)); ra = v.get("reveal_at", min(1.9, dur * 0.48))
    a = _pop(lt, 0.05, inst)
    if tp.get("label"): pill(img, tp["label"].upper(), W / 2, 455, (90, 98, 118), WHITE, size=44, scale=a)
    if tp.get("place"): text(img, tp["place"].upper(), fit_font(tp["place"].upper(), MONT, 52, 900, "Black"), W / 2, 545, WHITE, scale=a, stroke=4, stroke_fill=NAVY)
    if tp.get("price"):
        f = fit_font(tp["price"], ANTON, 200, 700); text(img, tp["price"], f, W / 2, 700, WHITE, scale=a, stroke=6, stroke_fill=NAVY)
        k = ease_out(prog(lt, sa, 0.22))                     # red strike through the tourist price
        if k > 0:
            tw = text_layer(tp["price"], f, WHITE).width + 60; d = ImageDraw.Draw(img)
            x0, y0 = W / 2 - tw / 2, 735; x1, y1 = x0 + tw * k, 735 - 110 * k
            d.line((x0, y0, x1, y1), fill=RED + (255,), width=22)
    vs = ease_back(prog(lt, 0.25, 0.3))
    if vs > 0.01:
        lay = Image.new("RGBA", (150, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.ellipse((6, 6, 144, 144), fill=_col(v, "_hot", "yellow") + (255,), outline=NAVY + (255,), width=8)
        tl = text_layer("VS", font(ANTON, 64), NAVY); lay.alpha_composite(tl, ((150 - tl.width) // 2, (150 - tl.height) // 2))
        paste(img, lay, W / 2, 1067, scale=vs, rot=-8)
    b = ease_back(prog(lt, ra, 0.4))
    if bt.get("label"): pill(img, bt["label"].upper(), W / 2, 1185, GREEN, NAVY, size=44, scale=b)
    if bt.get("place"): text(img, bt["place"].upper(), fit_font(bt["place"].upper(), MONT, 52, 900, "Black"), W / 2, 1270, WHITE, scale=b, stroke=4, stroke_fill=NAVY)
    if bt.get("price"):
        f = fit_font(bt["price"], ANTON, bt.get("size", 240), 700); text(img, bt["price"], f, W / 2, 1420, YEL, scale=b * (1 + 0.12 * math.exp(-6 * max(0, lt - ra))), stroke=7, stroke_fill=NAVY)

TEMPLATES = {"split": split, "myth": myth, "rank": rank, "map": bcnmap, "citymap": citymap, "guess": guess, "hook": hook, "number": number, "headline": headline, "question": question, "bars": bars,
             "icon_text": icon_text, "list": listing, "versus": versus, "cta": cta}

# Mascot pose presets: list of (lt, left_arm, right_arm, brows, look_x, look_y); 'dur' resolved at runtime
def pose_keys(name, dur):
    P = {
        "neutral":   [(0, 215, -35, 0, 0, 0)],
        "surprised": [(0, 140, 40, 1, 0, -0.4), (min(1.9, dur * 0.5), 140, 40, 1, 0, -0.4), (min(2.4, dur * 0.6), 215, -35, 0.2, 0, 0)],
        "point_up":  [(0, 215, -35, 0, 0.5, -0.6), (0.4, 215, 65, 0.3, 0.7, -0.7), (max(0.5, dur - 0.5), 215, 65, -0.2, 0.7, -0.7), (dur, 215, -35, 0, 0, 0)],
        "shrug":     [(0, 215, -35, 0, 0, 0), (0.3, 150, 30, 1, -0.6, 0), (dur, 150, 30, 1, 0.6, 0)],
        "celebrate": [(0, 215, -35, 0.3, 0, 0), (0.4, 115, 65, 1, 0, -0.5), (dur, 115, 65, 0.6, 0, 0)],
        "excited":   [(0, 215, -35, 0.6, 0, 0), (0.3, 110, 70, 1, 0, -0.6), (dur, 110, 70, 0.6, 0, 0)],
        "explain":   [(0, 215, -35, 0.2, 0, 0), (0.5, 140, -35, 0.6, -0.5, -0.6), (1.5, 215, 30, 0.4, 0.5, -0.3), (max(1.6, dur - 0.4), 215, 30, 0.6, 0.3, -0.2), (dur, 215, -35, 0.3, 0, 0)],
        "worried":   [(0, 215, -35, -0.2, 0, 0.3), (0.4, 200, -20, -0.7, 0, 0.5), (dur, 200, -20, -0.7, -0.3, 0.5)],
        "point_down":[(0, 215, -35, 0.2, 0, 0.3), (0.6, 215, -60, 0.4, 0.4, 0.8), (dur, 215, -60, 0.4, 0.4, 0.8)],
    }
    return P.get(name, P["explain"])
