"""Render a story to silent scene videos (one MP4 per scene) + concat."""
import math, os, re, subprocess, json
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter
from .common import *
from .templates import TEMPLATES, pose_keys
from . import mascot
from .mascot import draw_panot
from . import fx as emofx
from . import brand, cartoon, bigmap, faces, wardrobe

GS, GOY = 0.92, -22   # graphics layer below the Instagram top bar (safe zone: top 220 px, bottom 340 px, right 120 px)   # graphics layer scale / y offset

# ---------- backgrounds ----------
def map_spec(sc):
    """The big illustrated map as background: a scene of type `citymap`, or any other template with a `map` block behind it."""
    return sc["visual"] if sc["visual"]["type"] == "citymap" else sc.get("map")
def map_t0(sc):
    """Second at which the map takes over: 0, or the hook beat ("map": {"after_beat": true} = photo first, then the map)."""
    m = map_spec(sc); return (sc.get("_beat") or 0.0) if m and m.get("after_beat") else 0.0

def gradient_bg(seed=3):
    h2 = H
    y = np.linspace(0, 1, h2)[:, None]; x = np.linspace(0, 1, W)[None, :]
    base = np.zeros((h2, W, 3), np.float32)
    top = np.array([22, 28, 54]); bot = np.array([8, 10, 22])
    base[:] = (top * (1 - y[..., None]) + bot * y[..., None])
    for cx, cy, r, col, a in [(0.15, 0.25, 0.55, RED, 0.22), (0.9, 0.55, 0.5, YEL, 0.10), (0.3, 0.85, 0.5, RED, 0.12)]:
        d = np.sqrt(((x - cx) * W) ** 2 + ((y - cy) * h2) ** 2) / (r * W)
        g = np.exp(-d ** 2 * 2.2)[..., None]
        base = base * (1 - a * g) + np.array(col) * (a * g)
    base += np.random.default_rng(seed).normal(0, 3.0, base.shape)
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))

class VideoClip:
    """Real B-roll behind a scene: frames streamed from ffmpeg (sequential during render, seek for single frames)."""
    def __init__(self, path, w, h, start=0.0, speed=1.0, fx=0.5):
        self.path, self.w, self.h, self.start, self.speed, self.fx = path, w, h, start, speed, fx
        self.p = None; self.n = -1
    def _open(self, t):
        if self.p: self.p.kill()
        vf = (f"setpts={1 / self.speed:.4f}*PTS,fps={FPS},scale={self.w}:{self.h}:force_original_aspect_ratio=increase,"
              f"crop={self.w}:{self.h}:(iw-{self.w})*{self.fx}:(ih-{self.h})/2")
        self.p = subprocess.Popen(["ffmpeg", "-loglevel", "quiet", "-stream_loop", "-1", "-ss", f"{self.start + t * self.speed:.3f}",
                                   "-i", self.path, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.n = round(t * FPS) - 1
    def frame(self, lt):
        n = round(lt * FPS)
        if self.p is None or n <= self.n or n > self.n + FPS: self._open(lt)
        sz = self.w * self.h * 3; buf = None
        while self.n < n:
            buf = self.p.stdout.read(sz); self.n += 1
            if len(buf) < sz: self._open(lt); buf = self.p.stdout.read(sz); self.n = n; break
        if buf is None: self._open(lt); buf = self.p.stdout.read(sz); self.n = n
        return np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 3)

def photo_too_busy(path):
    """Look v5 guard: a very bright or text-heavy photo (receipts, documents, white sky) can't carry white titles full-bleed,
    so such scenes keep the framed photo card. Mean luminance + edge density of the central band, on a small copy."""
    try:
        g = Image.open(path).convert("L"); g.thumbnail((240, 240))
        a = np.asarray(g, np.float32); hh = a.shape[0]; band = a[int(hh * 0.15):int(hh * 0.6)]
        edges = np.abs(np.diff(band, axis=1)).mean()
        return band.mean() > 150
    except Exception:
        return False

ALT_FADE = 0.22   # photo B cross-fade length (s)


class Backgrounds:
    def __init__(self, scenes, dim=0.5):
        self.scenes = scenes; self.cache = {}; self.dim = dim; self.graded = True; self.dims = {}; self.lifts = {}
    def lift(self, i, a, key=None):
        """Hook exposure (round 46, 20 Dec 2026): full-style hooks with a dark centre band held 44.7% vs 58.8% (8/8 broke out
        vs 3/8). Lift the photo/clip's mid-tones with a soft gain so the centre band reaches the target (only ever brightens)."""
        t = self.lifts.get(i)
        if not t: return a
        k = ("lg", i, key)
        if k not in self.cache:
            h = a.shape[0]; m = float(a[int(h * 0.25):int(h * 0.75)].mean()) / 255.0
            self.cache[k] = float(np.clip(t * (1 - m) / (max(m, 0.03) * (1 - t)), 1.0, 2.2))
        g = self.cache[k]                       # y = g*x / (1 + (g-1)*x): mids up, black stays black (no milky shadows), no clipping
        if g <= 1.001: return a
        x = np.clip(a, 0, 255) / 255.0
        return 255.0 * g * x / (1 + (g - 1) * x)
    def dim_of(self, i): return self.dims.get(i, self.dim)
    def base(self, i):
        if i in self.cache: return self.cache[i]
        sc = self.scenes[i]; BW, BH = int(W * 1.12), int(H * 1.12)
        if sc["visual"]["type"] == "split" and sc.get("photo_path") and sc.get("photo2_path") and os.path.exists(sc["photo2_path"]):
            im = Image.new("RGB", (BW, BH)); hh = BH // 2
            for k_, (pp, fx) in enumerate(((sc["photo_path"], sc.get("focus", 0.5)), (sc["photo2_path"], sc.get("focus2", 0.5)))):
                ph = Image.open(pp).convert("RGB")
                # round 250: a wide photo in a half-height slot can be 2/3 empty sky (the Charlottenburg garden showed sky
                # behind "€0" and the garden itself under the captions): "zoom"/"zoom2" (1-1.5) + "focus_y"/"focus2_y" (0 top, 1 bottom).
                z, fy = sc.get(("zoom", "zoom2")[k_], 1.0), sc.get(("focus_y", "focus2_y")[k_], 0.5)
                kk = max(BW / ph.width, hh / ph.height) * z
                ph = ph.resize((int(ph.width * kk) + 1, int(ph.height * kk) + 1), Image.LANCZOS)
                x0 = int((ph.width - BW) * fx); y0 = int((ph.height - hh) * fy)
                im.paste(ph.crop((x0, y0, x0 + BW, y0 + hh)), (0, k_ * hh))
            a = np.asarray(im).astype(np.float32)
            if self.graded: a = brand.grade(a)
            yy = np.linspace(0, 1, BH)[:, None, None]
            dark = 0.22 + 0.30 * np.clip((0.25 - yy) / 0.25, 0, 1) + 0.45 * np.clip((yy - 0.72) / 0.28, 0, 1) + brand.vignette(BH, BW)
            dark = dark + 0.25 * np.exp(-((yy - 0.5) / 0.03) ** 2)       # soft dark seam behind the VS badge
            a = a * (1 - dark) + np.array(NAVY, np.float32) * dark
            a[hh - 4:hh + 4] = 255                                          # white seam
            im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
            self.cache[i] = im; return im
        if sc.get("photo_path") and os.path.exists(sc["photo_path"]):
            im = Image.open(sc["photo_path"]).convert("RGB")
            k = max(BW / im.width, BH / im.height)
            im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS)
            fx = sc.get("focus", 0.5)
            x0 = int((im.width - BW) * fx); y0 = (im.height - BH) // 2
            im = im.crop((x0, y0, x0 + BW, y0 + BH))
            if k > 1.8: im = im.filter(ImageFilter.GaussianBlur(min(4, (k - 1.8) * 3)))   # hide upscaling
            if sc.get("_card"): im = im.filter(ImageFilter.GaussianBlur(14))      # the sharp copy is on the card in front
            a = np.asarray(im).astype(np.float32)
            if self.graded: a = brand.grade(a)
            a = self.lift(i, a, "p")
            yy = np.linspace(0, 1, BH)[:, None, None]
            if sc.get("_fullbg"):                               # look v5: sharp photo, dark only behind the title (top) and captions (bottom)
                lum = float(a[int(BH * 0.12):int(BH * 0.42)].mean())   # bright / busy title area (white receipt, sky) gets extra shade
                top = 0.62 + 0.32 * clamp((lum - 90) / 70)
                dark = self.dim_of(i) + (top - 0.62) * np.clip((0.46 - yy) / 0.46, 0, 1) + 0.62 * np.clip((0.40 - yy) / 0.30, 0, 1) ** 1.3 + 0.55 * np.clip((yy - 0.66) / 0.34, 0, 1) + brand.vignette(BH, BW)
            else:
                dark = self.dim_of(i) + 0.30 * np.clip((0.25 - yy) / 0.25, 0, 1) + 0.35 * np.clip((yy - 0.6) / 0.4, 0, 1) + brand.vignette(BH, BW)
            a = a * (1 - dark) + np.array(NAVY, np.float32) * dark
            im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        else:
            acc = getattr(self, "accent", None)
            im = brand.brand_bg(i, tuple(acc), BW, BH, i not in getattr(self, "floor_scenes", ())) if acc else gradient_bg(i).resize((BW, BH))
        self.cache[i] = im; return im
    def photo(self, i):
        k = ("p", i)
        if k not in self.cache:
            im = Image.open(self.scenes[i]["photo_path"]).convert("RGB")
            self.cache[k] = brand.grade_img(im, 0.6) if self.graded else im
        return self.cache[k]
    def video(self, i, lt):
        sc = self.scenes[i]; k = ("v", i)
        if k not in self.cache:
            self.cache[k] = VideoClip(sc["video_path"], W, H, sc.get("video_start", 0.0), sc.get("video_speed", 0.75), sc.get("focus", 0.5))
            yy = np.linspace(0, 1, H)[:, None, None]
            self.cache[("vd", i)] = (self.dim_of(i) + 0.30 * np.clip((0.25 - yy) / 0.25, 0, 1) + 0.35 * np.clip((yy - 0.6) / 0.4, 0, 1) + brand.vignette(H, W)).astype(np.float32)
        a = self.cache[k].frame(lt).astype(np.float32); dark = self.cache[("vd", i)]
        if self.graded: a = brand.grade(a)
        a = self.lift(i, a, "v")
        a = a * (1 - dark) + np.array(NAVY, np.float32) * dark
        return Image.fromarray(a.astype(np.uint8))
    def cut(self, i, lt, dur):
        """Hook v4: the second shot after the beat (scene "cut": {"video"/"photo"}); falls back to a punched-in crop of shot 1."""
        c = self.scenes[i].get("cut") or {}
        if c.get("video_path") or c.get("photo_path"):
            if ("cut", i) not in self.cache:
                sub = dict(visual={"type": "hook"}, focus=c.get("focus", 0.5), video_start=c.get("video_start", 0.0), video_speed=c.get("video_speed", 0.9))
                if c.get("video_path"): sub["video_path"] = c["video_path"]
                if c.get("photo_path"): sub["photo_path"] = c["photo_path"]
                b = Backgrounds([sub], self.dim_of(i)); b.graded = self.graded; b.zoom = getattr(self, "zoom", 0.1); b.dims = {0: self.dim_of(i)}; b.lifts = {0: self.lifts.get(i)} if self.lifts.get(i) else {}
                self.cache[("cut", i)] = b
            return self.cache[("cut", i)].at(0, lt, dur)
        im = self.at(i, lt, dur, raw=True); z = 1.16 + 0.03 * clamp(lt / max(dur, 0.1))
        cw, ch = W / z, H / z
        return im.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) * 0.42, (W + cw) / 2, (H - ch) * 0.42 + ch))
    def alt(self, i):
        """Photo B: a second still for the same scene (scene "photo_b"), framed and graded the same way."""
        if ("alt", i) not in self.cache:
            sc = self.scenes[i]
            sub = dict(visual=sc["visual"], photo_path=sc["photo_b_path"], focus=sc.get("focus_b", sc.get("focus", 0.5)),
                       _fullbg=sc.get("_fullbg"), _card=sc.get("_card"))
            b = Backgrounds([sub], self.dim_of(i)); b.graded = self.graded; b.zoom = getattr(self, "zoom", 0.1); b.dims = {0: self.dim_of(i)}; b.lifts = {0: self.lifts.get(i)} if self.lifts.get(i) else {}
            b.accent = getattr(self, "accent", None); b.floor_scenes = ()
            self.cache[("alt", i)] = b
        return self.cache[("alt", i)]
    def photo_at(self, i, lt):
        """The sharp photo for card scenes: photo B after the soft cut."""
        sc = self.scenes[i]; a = sc.get("_alt")
        if a is None or lt < a: return self.photo(i)
        return self.alt(i).photo(0)
    def at(self, i, lt, dur, raw=False):
        sc = self.scenes[i]
        if cartoon.spec(sc): return cartoon.frame(cartoon.spec(sc), lt, dur, i == 0)      # illustrated scene: our own drawing instead of a photo
        m = map_spec(sc); cut_ = not raw and sc.get("_beat") is not None and lt >= sc["_beat"]; c_ = sc.get("cut") or {}
        if m and lt >= map_t0(sc) and not (cut_ and (c_.get("photo_path") or c_.get("video_path"))):      # the big flying map
            t0 = map_t0(sc); return bigmap.frame(m, lt - t0, dur - t0, i == 0 and not t0, dim=0.0 if m is sc["visual"] else m.get("dim", 0.16))
        if cut_:
            return self.cut(i, lt - sc["_beat"], dur - sc["_beat"])
        a = sc.get("_alt")
        if not raw and a is not None and lt >= a - ALT_FADE / 2:   # photo B: soft cut to a second still mid-scene (no zoom jump)
            im_b = self.alt(i).at(0, lt - a + ALT_FADE / 2 + 0.6, dur - a + 0.6)
            u = (lt - (a - ALT_FADE / 2)) / ALT_FADE
            if u >= 1: return im_b
            return Image.blend(self.at(i, lt, dur, raw=True), im_b, ease_out(clamp(u)))
        if sc.get("video_path") and os.path.exists(sc["video_path"]) and not sc.get("_card") and sc["visual"]["type"] != "map":
            return self.video(i, lt)
        base = self.base(i); u = clamp(lt / max(dur, 0.1))
        zz = getattr(self, 'zoom', 0.1); z = 1.0 + zz * (1 - u) if i % 2 == 0 else 1.0 + zz * u
        if i == 0 and getattr(self, "snap", False) and not raw and lt > 0:   # still hook: fast snap-in during the first 0.6 s (motion stops the scroll; frame 0 = cover unchanged)
            z *= 1 + 0.2 * (1 - ease_out(min(1.0, lt / 0.6)))
        jx = 0.0
        if sc.get("_jump") is not None and lt >= sc["_jump"]:   # look v5: jump cut inside a long scene (new framing, same photo)
            z *= 1.14; jx = 0.16 if i % 2 else -0.16
        cw, ch = base.width / z, base.height / z
        x0 = (base.width - cw) / 2 * (1 + jx); y0 = (base.height - ch) / 2
        return base.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))

# ---------- captions ----------
def caption_chunks(timing):
    out = []
    for seg in timing:
        words = seg["show"].split()
        wts = [len(w) + 2 + (5 if w[-1] in ",.?!…" else 0) for w in words]
        tot = sum(wts); t = seg["start"] + OFFSET; dur = seg["end"] - seg["start"]
        for k, (w, wt) in enumerate(zip(words, wts)):
            d = dur * wt / tot; out.append((t, t + d, w, k == len(words) - 1)); t += d
    chunks, cur = [], []
    for item in out:                      # never let a caption chunk span two scenes (no quiz spoilers)
        cur.append(item[:3]); n_chars = sum(len(x[2]) for x in cur)
        if item[3] or (item[2][-1] in ",.?!…" and (len(cur) >= 2 or n_chars > 6)) or len(cur) >= 3 or n_chars > 16:
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    return chunks

CAP_MAXW, CAP_CX = 840, 520

def draw_caption(img, chunks, t):
    for ch in chunks:
        if ch[0][0] - 0.05 <= t < ch[-1][1] + 0.05 or (ch is chunks[-1] and t >= ch[0][0]):
            f = font(MONT, 74, "Black")
            def colw(a, b, w):
                if a <= t < b + 0.02: return YEL
                return GREEN if any(c.isdigit() for c in w) or "€" in w else WHITE
            layers = [text_layer(w.upper(), font(MONT, 84 if (any(c.isdigit() for c in w) or "€" in w) else 74, "Black"), colw(a, b, w), stroke=7) for a, b, w in ch]
            gap = 22; total = sum(l.width for l in layers) + gap * (len(layers) - 1)
            # round 10: keep captions clear of Instagram's button rail (right ~120 px from y 900): max 840 px wide, centred at x 520
            if total > CAP_MAXW:
                k = CAP_MAXW / total; layers = [l.resize((int(l.width * k), int(l.height * k))) for l in layers]; total = CAP_MAXW; gap *= k
            pop = ease_back(prog(t, ch[0][0] - 0.05, 0.14))
            x = CAP_CX - total / 2 * pop
            for l in layers:
                paste(img, l, x + l.width * pop / 2, 1495, scale=pop); x += (l.width + gap) * pop
            return

# ---------- mascot ----------
class Mascot:
    def __init__(self, story, starts, ends, vo_path):
        self.story, self.starts, self.ends = story, starts, ends
        self.vo, self.sr = sf.read(vo_path)
        if self.vo.ndim > 1: self.vo = self.vo.mean(1)
        rng = np.random.default_rng(5); self.blinks = list(np.cumsum(rng.uniform(2.2, 4.0, 20)))
    def mouth(self, t):
        c = int((t - OFFSET) * self.sr); h = int(self.sr / 30)
        if c - h < 0 or c + h >= len(self.vo): return 0.0
        r = np.sqrt(np.mean(self.vo[c - h:c + h] ** 2)) + 1e-9
        return clamp((20 * math.log10(r) + 36) / 18)
    def blink(self, t):
        for b in self.blinks:
            if b <= t < b + 0.16: return math.sin(math.pi * (t - b) / 0.16)
        return 0.0
    def pose(self, t):
        k = max(i for i, s in enumerate(self.starts) if s <= t)
        sc = self.story["scenes"][k]; lt = t - self.starts[k]; dur = self.ends[k] - self.starts[k]
        keys = pose_keys(sc.get("pose", "explain"), dur)
        th = sc.get("then")
        if th and lt >= th["at"]:
            keys = [(0, *self._interp(pose_keys(sc.get("pose", "explain"), dur), th["at"]))] + [(a + 0.3, *r) for a, *r in pose_keys(th["pose"], max(0.5, dur - th["at"]))]
            lt = lt - th["at"]
        return self._interp(keys, lt)
    @staticmethod
    def _interp(keys, lt):
        if lt <= keys[0][0]: return list(keys[0][1:])
        for a, b in zip(keys, keys[1:]):
            if a[0] <= lt <= b[0]:
                u = (lt - a[0]) / max(1e-6, b[0] - a[0]); u = u * u * (3 - 2 * u)
                return [a[j] + (b[j] - a[j]) * u for j in range(1, 6)]
        return list(keys[-1][1:])
    # frame-0 cover layouts: (panot x, size, extra rotation, y offset, hook icon x). Varies per story so the grid never repeats.
    COVERS = {"center": (540, 250, 0, 0, 250), "left": (330, 270, 6, 0, 790), "right": (740, 270, -6, 0, 290),
              "big": (420, 350, 4, 40, 830), "lean": (790, 330, -16, 30, 280), "peek": (540, 400, 0, 150, 840)}
    ORDER = ["left", "big", "right", "lean", "peek", "center"]
    COVER_ARMS = {"center": (0, 0), "left": (0, 40), "right": (-40, 0), "big": (40, -40), "lean": (-40, -70), "peek": (-40, 40)}
    @classmethod
    def cover_style(cls, story):
        c = story.get("cover")
        if c in cls.COVERS: return c
        import zlib
        return cls.ORDER[zlib.crc32(story.get("slug", "x").encode()) % len(cls.ORDER)]
    HATS = ("santa", "beanie", "summer", "toque", "party", "hardhat", "nightcap", "tophat", "souwester", "bucket", "fedora", "crown", "headphones", "cap", "none")
    OWN_HAT = {"conductor": "cap", "chef": "toque", "puffer": "beanie", "tourist": "bucket", "rain": "souwester", "hiviz": "hardhat", "pyjamas": "nightcap",
               "detective": "fedora", "fancy": "tophat", "lake": "summer"}      # hat that comes with an outfit (outside the Santa season)
    def outfit(self, sc):
        """(clothes, hat) for a scene. Story/scene "outfit" = clothes (indian, party, chef, office, conductor, puffer...)
        or a hat name (old stories); "hat" = santa · beanie · summer · toque · party · none.
        1-25 Dec the Santa hat stays on whatever the clothes, unless "hat" is set explicitly (Gabriel, 8 Dec 2026)."""
        o = sc.get("outfit", self.story.get("outfit")); hat = sc.get("hat", self.story.get("hat"))
        from .mascot import WEAR
        if (o in self.HATS or o in wardrobe.HATS) and o not in WEAR and o not in wardrobe.OUT: hat, o = (hat or o), None
        if o == "nye": o, hat = "party", (hat or "party")
        if hat is None:
            import datetime
            try: dd = datetime.date.fromisoformat(self.story.get("date", "")[:10])
            except Exception: dd = datetime.date.today()
            hat = "santa" if (dd.month == 12 and dd.day <= 25) else wardrobe.OUT[o]["hat"] if o in wardrobe.OUT else self.OWN_HAT.get(o)
        return o, (None if hat == "none" else hat)
    def outfit_extra(self, sc):
        """per-reel outfit colour + the thing Bärli holds (story or scene "outfit_colour", "prop")"""
        col = sc.get("outfit_colour", self.story.get("outfit_colour"))
        return (tuple(col) if col else None), sc.get("prop", self.story.get("prop"))
    EMO = {"surprised": "shock", "celebrate": "happy", "excited": "star", "worried": "worried"}
    def draw(self, img, t):
        la, ra, br, lx, ly = self.pose(t)
        m = self.mouth(t)
        k = max(i for i, s in enumerate(self.starts) if s <= t); sc = self.story["scenes"][k]
        lt = t - self.starts[k]
        if cartoon.has_bear(sc, lt): return          # he's already in the drawing
        emo = sc.get("emotion") or self.EMO.get(sc.get("pose", ""), "normal")
        th = sc.get("then")
        if th and lt >= th["at"]: emo = th.get("emotion") or self.EMO.get(th["pose"], "normal")
        eyes, sweat, smile = emo, 0.0, 0.7
        if emo == "sad": eyes, smile, br = "sad", -1, -0.6
        if emo == "think": eyes, lx, ly = "normal", 0.7, -0.8
        if emo == "worried": eyes, sweat, smile, br = "normal", 1.0, -1, min(br, -0.7)
        if emo == "angry": eyes, smile, br = "normal", -1, -1.0
        if emo == "shock": br = max(br, 1.0)
        if emo in ("grumpy", "smug", "sleepy", "dizzy", "cold"): br = 0.0 if emo != "grumpy" else -0.9
        if emo == "grumpy": smile = -0.4
        prop_ = sc.get("prop", self.story.get("prop")); po = faces.POSTURE.get(emo, {}) if emo in faces.FACES else {}
        def gesture(e, s_, arms):          # the newer expressions bring their own gesture ("gesture": false keeps the scene's pose)
            q = faces.POSTURE.get(e, {}) if e in faces.FACES and s_.get("gesture", True) else {}; r = list(q.get("reach", (None, None))) if q else None
            if r and prop_: r[1] = None          # that paw is busy
            return q.get("arms", arms), r
        (la, ra), reach = gesture(emo, sc, (la, ra)); before = None
        own = lambda s_, o: (o or {}).get("emotion") or self.EMO.get((o or s_).get("pose", ""), "normal")
        if th and 0 <= lt - th["at"] < .28: p_ = self.pose(self.starts[k] + th["at"] - .01); before = (*gesture(sc.get("emotion") or own(sc, None), sc, tuple(p_[:2])), (lt - th["at"]) / .28)
        elif k and lt < .28: sp = self.story["scenes"][k - 1]; p_ = self.pose(self.starts[k] - .01); before = (*gesture(own(sp, sp.get("then")) if sp.get("then") else sp.get("emotion") or own(sp, None), sp, tuple(p_[:2])), lt / .28)
        if k == 1 and before and lt < .28: da, dr = self.COVER_ARMS[self.cover_style(self.story)]; before = ((before[0][0] + da, before[0][1] + dr),) + before[1:]
        # signature sign-off: on the branded ending Panot always winks and salutes (same gesture every reel)
        if k == len(self.starts) - 1 and sc["visual"]["type"] == "cta":
            fa = sc["visual"].get("follow_at", max(1.6, (self.ends[k] - self.starts[k]) - 1.8))
            if lt >= fa: emo = eyes = "wink"; smile = 1.0; ra = 95 + 8 * math.sin(t * 10); la = 200
        if k == 0:
            da, dr = self.COVER_ARMS[self.cover_style(self.story)]; la += da; ra += dr
        # gestures driven by speech energy
        ms = sum(self.mouth(t + d_ * .06) for d_ in range(-3, 4)) / 7          # the limbs follow the phrase, not every syllable
        g = 26 * ms
        la += g * math.sin(t * 6.3); ra -= g * math.sin(t * 6.3 + 1.3)
        # entrance pop + jumps
        squash = 0.9 * math.exp(-lt * 6) * math.cos(lt * 18) + 0.4 * m * math.sin(t * 9)
        jump = 0.0
        if emo in ("happy", "star", "euro", "heart", "shock", "party", "yum", "aww") or po.get("jump") or sc.get("jump"):
            if lt < 0.5: jump = math.sin(math.pi * lt / 0.5)
        bounce = abs(math.sin(t * 7)) * 22 * m
        rot = 5 * math.sin(t * 1.7) + 5 * m * math.sin(t * 8.5)
        if emo == "worried": rot += 3 * math.sin(t * 25) * (lt < 0.6)
        if emo == "cold": rot += 2.5 * math.sin(t * 45)                  # shivering
        if po.get("shake"): rot += po["shake"] * math.sin(t * 47)
        if emo == "dizzy": rot += 9 * math.sin(t * 3.5)                   # wobbling
        if emo == "party": bounce += 26 * abs(math.sin(t * 8.5))          # dancing on the beat
        if emo == "shy": rot += 6
        AUTO = ["shake", "hop", "dance", "spin", "peek", "slide", "bounce", "hop", "dance", "spin"]
        move = sc.get("move") or AUTO[k % len(AUTO)]
        # travel around the screen: each scene has its own spot, Panot hops there
        spots = [540, 690, 330, 670, 350, 540, 690, 330, 540, 670, 340]
        cx0, size, crot, cyo, _ = self.COVERS[self.cover_style(self.story)]
        spots[0] = cx0
        if k == 1 and abs(spots[1] - cx0) < 120: spots[1] = 330 if cx0 > 540 else 720
        if k > 0: size, crot, cyo = 250, 0, 0
        if k == 0 and sc["visual"].get("_full"):             # hook v4: Bärli reacts from the corner, the footage gets the frame
            spots[0], size, crot, cyo = sc.get("bear_x", 770 if sc.get("prop", self.story.get("prop")) else 820), 250, -6, 90   # round 140: a paw prop needs room on the right
        if k > 0 and (sc["visual"]["type"] in ("map", "split") or map_spec(sc) or sc.get("_card") or sc.get("_fullbg")): size = 205   # map / photo-card scenes: smaller Bärli, the picture gets the room
        size = sc.get("bear_size", size)
        last = len(self.starts) - 1
        if self.story["scenes"][last]["visual"]["type"] == "cta":
            spots[last % len(spots)] = 720            # ending: Panot right of centre, logo tile lands on the left
            if abs(spots[(last - 1) % len(spots)] - 720) < 100: spots[(last - 1) % len(spots)] = 360
        for j, sj in enumerate(self.story["scenes"]):          # photo-card scenes: Bärli steps to the side so the card + its label stay clear
            if j > 0 and (sj.get("_card") or sj.get("_fullbg") or sj["visual"]["type"] == "split"): spots[j % len(spots)] = 905 if j % 2 == 0 else 175
        for j, sj in enumerate(self.story["scenes"]):          # "bear_x" on any illustrated scene: keep him off the joke
            if j > 0 and (cartoon.spec(sj) or map_spec(sj) or sj.get("video_path")) and sj.get("bear_x") is not None: spots[j % len(spots)] = sj["bear_x"]
        mg = int(.97 * size); spots = [max(mg, min(1080 - mg, v)) for v in spots]          # both paws stay on the screen
        cur = spots[k % len(spots)]; prev = spots[(k - 1) % len(spots)] if k > 0 else cur
        u = ease_out(prog(lt, 0.0, 0.55)); hop = math.sin(math.pi * clamp(lt / 0.55)) if prev != cur else 0
        xpos = prev + (cur - prev) * u
        rot += 14 * hop * (1 if cur < prev else -1)
        sway = 14 * math.sin(t * 0.9)
        wear, hat = self.outfit(sc); wcol, prop = self.outfit_extra(sc)
        # the body is soft: the head follows late, nods on loud syllables, and each mood has its own posture
        lag = math.sin(t * 1.7 - .9); tilt = -4.5 * lag + 7 * (ms - .25) * math.sin(t * 4.1) + 5 * lx + {"think": 9, "aww": 10, "shy": 12, "sad": 8, "smug": -8, "cheeky": 10, "sleepy": 11, "love": 8}.get(emo, po.get("tilt", 0)); lean = 3.2 * math.sin(t * 1.7) + 4 * ms * math.sin(t * 5.3) + {"shock": -7, "smug": -5, "sad": 4, "grumpy": 3}.get(emo, po.get("lean", 0))
        if emo == "shock" and lt < .5: lean -= 9 * math.sin(math.pi * lt / .5)
        if move == "dance" or emo == "party": tilt += 11 * math.sin(t * 6.5 - .8); lean += 7 * math.sin(t * 6.5)
        tilt += 16 * hop * (1 if cur > prev else -1);
        lay = draw_panot(size, mouth=m, blink=self.blink(t) if eyes in ("normal", "shock", "shy", "aww") + faces.BLINKS else 0, arms=(la, ra), look=(lx, ly), brows=br, squash=squash, smile=smile, eyes=eyes, sweat=sweat, t=t,
                         wear=wear, wear_col=wcol, prop=prop, reach=reach, ears=wardrobe.ears(hat), hat=hat, tilt=tilt, lean=lean, before=before)
        ent = prog(lt, 0.0, 0.6)
        if move == "spin": rot += 360 * ease_out(ent) * (lt < 0.6)
        if move == "slide": xpos = (-260 if cur < 540 else 1340) + (cur - (-260 if cur < 540 else 1340)) * ease_out(prog(lt, 0, 0.45)); hop = 0
        if move == "dance": xpos += 38 * math.sin(t * 6.5); rot += 9 * math.sin(t * 6.5); bounce += 30 * abs(math.sin(t * 6.5))
        if move == "bounce": bounce += 45 * abs(math.sin(t * 5.2))
        if move == "shake": xpos += 9 * math.sin(t * 55) * (lt < 0.9)
        peek = (1 - ease_back(prog(lt, 0.0, 0.5))) * 520 if move == "peek" else 0
        rot += crot
        low = {"guess": 190, "list": 120, "versus": 70, "map": 200, "citymap": 200, "rank": 70, "bars": 180}.get(sc["visual"]["type"], 0)
        if sc.get("_card"): low = 240 if sc.get("where") else 200
        if sc["visual"]["type"] == "split": low = 230
        if sc.get("_fullbg"): low = max(low, 150) + (90 if sc["visual"]["type"] in ("guess", "list", "rank") else 0)   # photo card (+ label): Panot steps down + aside
        low += sc.get("bear_dy", 0)
        px, py = xpos + sway * (size == 250), 1250 + cyo + 5 * math.sin(t * 3.2) - 90 * max(jump, hop * 0.8) - bounce + peek + low
        if move not in ("slide", "dance"): px = max(.9 * size, min(1080 - .9 * size, px))
        emofx.speed_lines(img, px, py - 40, 1 if cur > prev else -1, hop)
        paste(img, lay, px, py, rot=rot)
        fxemo = "shrug" if (sc.get("pose") == "shrug" and emo == "normal") else emo
        emofx.draw(img, fxemo, px, py - 230 * size / 250, lt + (0.3 if k == 0 else 0), t, size=size, side=-1 if prop else None)

# ---------- frames ----------
_SELF = None
def _render_scene(i, outdir): return _SELF.render_scene(i, outdir)
class Renderer:
    def __init__(self, story, timing, vo_path):
        self.story, self.timing = story, timing
        self.starts = [0.0] + [seg["start"] + OFFSET - 0.15 for seg in timing[1:]]
        self.T = timing[-1]["end"] + OFFSET + TAIL
        self.ends = self.starts[1:] + [self.T]
        self.chunks = caption_chunks(timing)
        self.bg = Backgrounds(story["scenes"], story.get("dim", 0.42)); self.bg.zoom = story.get("zoom", 0.1); self.bg.graded = story.get("grade", True)
        n_ = len(story["scenes"]); fm = story.get("floor", "ends")
        self.floor_scenes = set(range(n_)) if fm == "all" else {0, n_ - 1} if fm == "ends" else set()
        self.bg.accent = brand.topic(story)[0]; self.bg.floor_scenes = self.floor_scenes
        # ---- hook v4 ("hook_style": "full", Dec 2026 analytics pass): real footage full-bleed on the hook, no pavement /
        # sunburst over it, Bärli small in the corner, and a BEAT (cut + flash + punch-in + second text) when the 2nd sentence starts.
        s0 = story["scenes"][0]; self.hook_full = story.get("hook_style") == "full" and bool(s0.get("photo_path") or s0.get("video_path") or cartoon.spec(s0) or map_spec(s0))
        if s0.get("map"): s0["map"].setdefault("fy", 1010)          # hook title on top: the place lands below it
        if self.hook_full:
            self.bg.snap = story.get("snap", not s0.get("video_path"))
            self.floor_scenes.discard(0); self.bg.dims[0] = story.get("hook_dim", 0.06)
            hl = story.get("hook_lift", 0.42 if str(story.get("date", "")) >= "2026-12-21" else 0)   # target centre luminance (0..1); 0 = off
            if hl: self.bg.lifts[0] = float(hl)
            s0["visual"]["_full"] = True
            b = s0.get("beat")
            if b is None:                                        # default: where the first sentence of the hook line ends
                ws = [w for ch in self.chunks for w in ch if w[0] < self.ends[0]]   # word timings of the hook line (same as captions)
                k_ = next((j for j, w in enumerate(ws[:-1]) if re.search(r"[.?!…:]$", w[2])), None)
                b = None if k_ is None else max(0.7, min(2.6, ws[k_ + 1][0] - 0.04))
            if b is not None and cartoon.spec(s0): cartoon.spec(s0).setdefault("_beat", float(b))
            if b is not None: s0["_beat"] = s0["visual"]["_beat"] = float(b)
        for k_, sc_ in enumerate(story["scenes"]):               # drawn scenes: "@word" (+0.3) in the toon = the moment that caption word is said, "@beat" = the hook beat
            tn_ = cartoon.spec(sc_)
            if tn_: tn_["_shift"] = int(story.get("seed", 0)) % 97; cartoon.cue(tn_, [(w[0] - self.starts[k_], w[2]) for ch in self.chunks for w in ch if self.starts[k_] - .01 <= w[0] < self.ends[k_]], s0.get("_beat"))
        for k_, sc_ in enumerate(story["scenes"]):               # per-scene exposure lift for a dark photo ("lift": 0.42); off by default
            if k_ > 0 and sc_.get("lift"): self.bg.lifts[k_] = float(sc_["lift"])
        CARD_OK = {"headline": lambda v: not v.get("stamp"), "number": lambda v: not v.get("after"), "icon_text": lambda v: not v.get("progress")}
        for k_, sc_ in enumerate(story["scenes"]):
            ok_ = sc_.get("photo_path") and not sc_.get("video_path") and k_ > 0 and sc_["visual"]["type"] in CARD_OK and CARD_OK[sc_["visual"]["type"]](sc_["visual"])
            sc_["_card"] = bool(ok_ and sc_.get("card", story.get("cards", True)))
            if story.get("scene_style") == "full" and k_ > 0 and sc_.get("photo_path") and not sc_.get("video_path") \
                    and sc_["visual"]["type"] not in ("map", "cta", "split") and sc_.get("full", not photo_too_busy(sc_["photo_path"])):
                sc_["_card"] = False; sc_["_fullbg"] = True; self.bg.dims[k_] = sc_.get("dim", story.get("scene_dim", 0.14))
        for k_, sc_ in enumerate(story["scenes"]):   # illustrated scenes: no photo treatment, no pavement; the text halo and the small Bärli of the full-bleed look
            tn_ = cartoon.spec(sc_)
            if not tn_: continue
            cartoon.check(tn_); tn_["_photo"] = sc_.get("photo_path"); sc_["_card"] = False; self.floor_scenes.discard(k_)
            if k_ > 0: sc_["_fullbg"] = True
        for k_, sc_ in enumerate(story["scenes"]):   # big map scenes: the map is the picture
            if not map_spec(sc_): continue
            sc_["_card"] = False; self.floor_scenes.discard(k_); sc_["_fullbg"] = k_ > 0 and sc_["visual"]["type"] != "citymap"
        if story.get("one_shot"): from . import oneshot; oneshot.prepare(self)
        if story.get("board"): from . import oneshot; oneshot.prepare_board(self)
        bigmap.warm([(map_spec(sc_), self.ends[k_] - self.starts[k_] - map_t0(sc_), k_ == 0 and not map_t0(sc_)) for k_, sc_ in enumerate(story["scenes"]) if map_spec(sc_)])
        for k_, sc_ in enumerate(story["scenes"]):   # photo B (Dec 2026 v7): a second still at a word boundary near the middle of the scene
            d_ = self.ends[k_] - self.starts[k_]; sc_.pop("_alt", None)
            if k_ == 0 or not sc_.get("photo_b_path") or map_spec(sc_) or not sc_.get("photo_path") or sc_.get("video_path") \
                    or sc_["visual"]["type"] in ("map", "guess", "cta", "split") or d_ < 2.6: continue
            if "b_at" in sc_: sc_["_alt"] = float(sc_["b_at"]); continue
            mid = self.starts[k_] + d_ * 0.5
            ws = [w[0] for ch in self.chunks for w in ch if self.starts[k_] + 1.1 < w[0] < self.ends[k_] - 0.9]
            sc_["_alt"] = (min(ws, key=lambda x: abs(x - mid)) - self.starts[k_] - 0.05) if ws else d_ * 0.5
        if story.get("jumps", story.get("scene_style") == "full"):   # look v5: a jump cut inside every scene longer than ~3.4 s
            for k_, sc_ in enumerate(story["scenes"]):
                d_ = self.ends[k_] - self.starts[k_]
                if k_ == 0 or d_ < 3.4 or sc_.get("_alt") is not None or sc_["visual"]["type"] in ("map", "guess", "cta", "split") or not sc_.get("photo_path") or sc_.get("video_path"): continue
                mid = self.starts[k_] + d_ * 0.5
                ws = [w[0] for ch in self.chunks for w in ch if self.starts[k_] + 1.4 < w[0] < self.ends[k_] - 1.2]
                if ws: sc_["_jump"] = min(ws, key=lambda x: abs(x - mid)) - self.starts[k_] - 0.03
        for k_, sc_ in enumerate(story["scenes"]):   # split: strike when the bottom label is said, pop its price when the price is said
            v_ = sc_["visual"]
            if v_.get("type") != "split": continue
            ws = [w for ch in self.chunks for w in ch if self.starts[k_] <= w[0] < self.ends[k_]]
            norm = lambda s: re.sub(r"[^\w€]", "", s.lower())
            lab = norm(v_.get("bottom", {}).get("label", "local")); pr = norm(v_.get("bottom", {}).get("price", ""))
            wl = next((w[0] for w in ws if lab and norm(w[2]) == lab), None)
            wp = next((w[0] for w in ws if pr and norm(w[2]) == pr and (wl is None or w[0] > wl)), None)
            if wl is not None and "strike_at" not in v_: v_["strike_at"] = max(0.6, wl - self.starts[k_] - 0.1)
            if wp is not None and "reveal_at" not in v_: v_["reveal_at"] = max((v_.get("strike_at", 0.6) + 0.3) if v_.get("strike_at", 0.6) < 90 else 0.6, wp - self.starts[k_] - 0.05)   # strike_at 99 = no strike: don't push the reveal out too
        from .sfx import events_for
        self.punches = [t0 for t0, n in events_for(story, self.starts, self.ends) if n in ("pop", "thud", "cash")]
        if self.hook_full and s0.get("_beat") is not None: self.punches.append(s0["_beat"])
        self.punches += [self.starts[k_] + sc_["_jump"] for k_, sc_ in enumerate(story["scenes"]) if sc_.get("_jump") is not None]
        if not story.get("punches", True): self.punches = []   # "punches": false = no camera punch-in on beats/pops
        self.mascot = Mascot(story, self.starts, self.ends, vo_path)
        self.tcol, _ = brand.topic(story)
        v0 = story["scenes"][0]["visual"]; v0.setdefault("_topic", story.get("topic", "news"))
        for sc_ in story["scenes"]:
            if sc_["visual"]["type"] in ("myth", "rank", "map", "citymap", "split"): sc_["visual"]["_hot"] = brand.hot_colour(story)
            if sc_["visual"]["type"] == "guess": sc_["visual"]["_cd"] = sc_.get("pause", 2.0); sc_["visual"]["_hot"] = brand.hot_colour(story)
        v0["_clean"] = bool(story.get("clean")); v0["_tcol"] = self.tcol; v0["_hot"] = brand.hot_colour(story)
        if story["scenes"][-1]["visual"]["type"] == "cta" and story.get("follow_reasons", True):
            story["scenes"][-1]["visual"]["_reason"] = brand.follow_reason(story)
        v0.setdefault("icon_x", Mascot.COVERS[Mascot.cover_style(story)][4])
    def _said(self, i):
        """Clean look: second of the scene when the voice reaches the big words (0 = from the start)."""
        if not hasattr(self, "_sd"): self._sd = {}
        if i not in self._sd:
            import re as _re
            v = self.story["scenes"][i]["visual"]; at = 0.0; n = lambda x: _re.sub(r"[^\wäöüß]", "", str(x).lower())
            if self.story.get("clean") and i > 0 and v["type"] in ("number", "headline") and not self.story["scenes"][i].get("_card"):
                want = [n(x) for x in str(v.get("value") or v.get("title") or "").split() if len(n(x)) > 1 and n(x) not in ("the", "under", "over", "from", "not", "no", "and")]
                hit = [w[0] - self.starts[i] for ch in self.chunks for w in ch if self.starts[i] - .01 <= w[0] < self.ends[i] and want and n(w[2]) == want[0]]
                if hit and hit[0] < self.ends[i] - self.starts[i] - .9: at = max(0.0, hit[0] - .25)
            self._sd[i] = at
        return self._sd[i]
    def _name(self, img, i):
        img.alpha_composite(brand.logo(68), (58, 252))
        img.alpha_composite(text_layer("BERLIN IN 30", font(MONT, 34, "Black"), WHITE, stroke=3, stroke_fill=NAVY), (140, 252))
        tag = getattr(self, "_tag", None)
        if tag is None:
            tag = self._tag = (self.story.get("series") or brand.TOPIC_LABEL.get(self.story.get("topic", "news"), "NEWS")).upper()
        if i > 0:                                                     # series / topic tag (the hook has its own sticker)
            tl = text_layer(tag, font(MONT, 20, "Black"), WHITE); dd = ImageDraw.Draw(img)
            dark = 0.299 * self.tcol[0] + 0.587 * self.tcol[1] + 0.114 * self.tcol[2] > 165
            if dark: tl = text_layer(tag, font(MONT, 20, "Black"), NAVY)
            dd.rounded_rectangle((141, 292, 141 + tl.width + 18, 292 + tl.height + 6), radius=(tl.height + 6) // 2, fill=tuple(self.tcol) + (255,))
            img.alpha_composite(tl, (150, 295))
    def header(self, img, t, i):
        clean = self.story.get("clean")                               # "clean": true (1 Jan 2027): only a small logo and the credit, nothing on the first frames
        if clean:
            if i > 0 or t > 2.5: img.alpha_composite(brand.logo(56), (60, 258))
        else: self._name(img, i)
        sc_ = self.story["scenes"][i]
        cr = sc_.get("vcredit") if sc_.get("video_path") and not sc_.get("_card") and sc_["visual"]["type"] != "map" else sc_.get("credit")
        if cartoon.spec(sc_) and not cartoon.shows_photo(cartoon.spec(sc_), t - self.starts[i]): cr = None
        cu = sc_.get("cut") if i == 0 and sc_.get("_beat") is not None and t >= sc_["_beat"] else None
        if cu and (cu.get("vcredit") or cu.get("pcredit")): cr = cu.get("vcredit") or cu.get("pcredit")
        if sc_.get("_alt") is not None and sc_.get("credit_b") and t - self.starts[i] >= sc_["_alt"]: cr = sc_["credit_b"]
        if sc_["visual"]["type"] == "split" and sc_.get("credit2") and t - self.starts[i] > (self.ends[i] - self.starts[i]) / 2: cr = sc_["credit2"]
        if map_spec(sc_) and t - self.starts[i] >= map_t0(sc_) and not (cu and (cu.get("photo_path") or cu.get("video_path"))):
            s = bigmap.CREDIT; f = font(MONT, 22, "SemiBold"); text(img, s, f, W - 150 - text_layer(s, f, WHITE).width / 2, 290, (230, 236, 246), stroke=2, stroke_fill=NAVY); cr = None
        if cr:
            import re as _re
            a, _, l = cr.partition(" · "); a = _re.split(r" from |\(|,| at | \d{1,2}:\d\d", a)[0].strip()[:28]
            if not _re.search(r"[A-Za-zÀ-ÿ]{2}", a): a = "Wikimedia Commons user"
            s = (("Archive video: " if self.story.get("archive") else "Video: ") if (cr is sc_.get("vcredit") or (cu and cr is cu.get("vcredit"))) else "Archive photo: " if self.story.get("archive") else "Photo: ") + a + (" · " + l if l else ""); f = fit_font(s, MONT, 26, 480, "SemiBold", 18)
            text(img, s, f, W - 150 - text_layer(s, f, WHITE).width / 2, 290, (220, 225, 235))
        d = ImageDraw.Draw(img)
        if not getattr(self, "_still", False) and not clean:     # story-style segmented progress: one segment per scene
            x0, x1, gap = 60, W - 60, 8; L = x1 - x0
            for k, (a_, b_) in enumerate(zip(self.starts, self.ends)):
                sx0 = x0 + L * a_ / self.T + (gap / 2 if k else 0); sx1 = x0 + L * b_ / self.T - (gap / 2 if k < len(self.starts) - 1 else 0)
                d.rounded_rectangle((sx0, 232, sx1, 242), radius=5, fill=(255, 255, 255, 70))
                f_ = clamp((t - a_) / max(0.01, b_ - a_))
                if f_ > 0: d.rounded_rectangle((sx0, 232, max(sx0 + 10, sx0 + (sx1 - sx0) * f_), 242), radius=5, fill=self.tcol + (255,))
    def frame(self, t, i=None):
        im = self._frame(t, i)
        lp = 0.4
        if self.story.get("loop") and not getattr(self, "_still", False) and t > self.T - lp:   # seamless loop: the last 0.4 s melt into frame 0
            if not hasattr(self, "_f0"): self._f0 = self._frame(0.0, 0)
            im = Image.blend(im, self._f0, ease_out(clamp((t - (self.T - lp)) / lp)))
        return im
    def _frame(self, t, i=None):
        if i is None: i = max(k for k, s in enumerate(self.starts) if s <= t)
        if self.story.get("one_shot"): from . import oneshot; return oneshot.frame(self, t, i)
        if self.story.get("board"): from . import oneshot; return oneshot.board_frame(self, t, i)
        s, e = self.starts[i], self.ends[i]; lt = t - s
        cartoon.talk(self.story["scenes"][i], self.mascot.mouth(t))      # Bärli inside a drawing speaks with the voice too
        bgi = self.bg.at(i, lt, e - s)
        if (self.story["scenes"][i].get("photo_path") or self.story["scenes"][i].get("video_path")) and not map_spec(self.story["scenes"][i]): bgi = brand.grain(bgi, round(t * FPS))
        img = bgi.convert("RGBA")
        fmode = self.story.get("floor", "ends")      # "ends" (hook + ending only, default) | "all" | "none"
        if i in self.floor_scenes:
            if not self.story["scenes"][i].get("photo_path"):      # the city stands on the pavement horizon
                img.alpha_composite(brand.skyline(tuple(self.tcol)), (0, 1330 - brand.SKY_H))
            brand.draw_floor(img, self.tcol)
        hl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); self.header(hl, t, i); img.alpha_composite(hl)
        sc = self.story["scenes"][i]; vis = sc["visual"]
        sl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if sc.get("_card"):                                        # real photo as a framed card where the icon would be
            vis = dict(vis); vis.pop("icon", None); vis["_card"] = True
            TEMPLATES[vis["type"]](sl, lt, e - s, vis, t, i == 0)
            brand.photo_card(sl, self.bg.photo_at(i, lt), W / 2, 1190 if vis["type"] == "number" else 1105, lt, e - s, rot=(-3 if i % 2 else 3), inst=(i == 0), label=(sc.get("where") if self.story.get("where_labels") else None))
        else:
            if sc.get("_fullbg"): vis = dict(vis); vis.pop("icon", None); vis["_full_bg"] = True
            TEMPLATES[vis["type"]](sl, lt - self._said(i), e - s, vis, t, i == 0)
        if self.story.get("clean") and i > 0 and vis["type"] in ("headline", "number", "question", "icon_text") and not sc.get("hold"):   # the big words make their point, then leave the picture alone
            w_ = self._said(i); q = 1.0 if lt < w_ else prog(lt, min(max(w_ + 1.6, (e - s) * .55), e - s - .3), .3)
            if q > 0: sl.putalpha(sl.getchannel("A").point(lambda v: int(v * (1 - q))))
        sl = sl.resize((int(W * GS), int(H * GS)), Image.BILINEAR)
        tz = self.story.get("teaser"); tz_on = bool(tz and not self.story.get("clean") and tz.get("from", 1) <= i <= tz.get("to", 99)) and not getattr(self, "_still", False)
        if sc.get("_fullbg"):                                       # look v5: soft dark halo under all text so it reads on any photo
            q = sl.getchannel("A").resize((sl.width // 4, sl.height // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5))
            q = q.point(lambda v: min(255, int(v * 1.6))).resize(sl.size, Image.BILINEAR)
            sh = Image.new("RGBA", sl.size, NAVY + (0,)); sh.putalpha(q.point(lambda v: int(v * 0.72)))
            img.alpha_composite(sh, (int((W - W * GS) / 2), GOY + 6 + (55 if tz_on else 0)))
        img.alpha_composite(sl, (int((W - W * GS) / 2), GOY + (55 if tz_on else 0)))
        self.mascot.draw(img, t)
        rh = sc.get("rehook")
        if rh and not getattr(self, "_still", False):           # re-hook (25 Dec 2026): a "BUT..." sticker slides in at ~10 s, where viewers leave
            p_ = prog(lt, rh.get("at", 0.08), 0.28); out_ = prog(lt, rh.get("hold", 1.7), 0.3)
            if p_ > 0 and out_ < 1:
                s_ = rh.get("text", "BUT…").upper(); col_ = tuple(rh.get("color", YEL))
                tl_ = text_layer(s_, font(ANTON, 118), NAVY)
                bw_, bh_ = tl_.width + 90, tl_.height + 56
                lay_ = Image.new("RGBA", (bw_ + 20, bh_ + 20), (0, 0, 0, 0)); d_ = ImageDraw.Draw(lay_)
                d_.rounded_rectangle((14, 16, bw_ + 14, bh_ + 16), radius=30, fill=(0, 0, 0, 110))      # drop shadow
                d_.rounded_rectangle((4, 4, bw_ + 4, bh_ + 4), radius=30, fill=col_ + (255,), outline=WHITE + (255,), width=8)
                lay_.alpha_composite(tl_, (4 + (bw_ - tl_.width) // 2, 4 + (bh_ - tl_.height) // 2 - 6))
                # slides in from the left into the free band between the photo card and the captions (Bärli stands right), no zoom
                x_ = rh.get("x", 400) - (W * 0.9) * (1 - ease_back(p_)) - 260 * ease_out(out_)
                paste(img, lay_, x_, rh.get("y", 1325), alpha=1 - out_, rot=rh.get("rot", -7))
        if i == len(self.starts) - 1 and vis["type"] == "cta" and not self.story.get("clean"):
            brand.end_stamp(img, lt, vis.get("follow_at", max(1.6, (e - s) - 1.8)), self.tcol, self.story.get("topic") in ("money", "plans") and not cartoon.spec(sc))
        if getattr(self, "_still", False): return img.convert("RGB")
        if tz_on:
            brand.teaser(img, tz["text"].upper(), W / 2, 362, brand.hot_colour(self.story), t, ease_back(prog(t, self.starts[tz.get("from", 1)], 0.35)))
        draw_caption(img, self.chunks, t)
        if i > 0 and self.story.get("transition") == "tiles": brand.tile_flip(img, lt, self.tcol)   # old panot wall (opt-in only)
        bt = self.story["scenes"][i].get("_beat") if i == 0 else None
        if bt is not None and 0 <= lt - bt < 0.16:                # white flash on the hook beat (the cut)
            img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(150 * (1 - (lt - bt) / 0.16)))))
        # camera punch-in on visual beats
        z = 0.0
        for p in self.punches:
            if 0 <= t - p < 0.25: z = max(z, 0.035 * (1 - (t - p) / 0.25))
        tr = self.story.get("transition", "punch")
        if i > 0 and tr == "punch" and lt < 0.24:            # default scene change: zoom-settle punch (+ whip blur on the first frames)
            z = max(z, 0.08 * (1 - ease_out(lt / 0.24)))
        if z > 0.002:
            cw, ch = W / (1 + z), H / (1 + z)
            img = img.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
        if i > 0 and tr == "punch" and lt < 0.09:
            a_ = np.asarray(img.convert("RGB")).astype(np.uint16); sh = int(46 * (1 - lt / 0.09)) * (1 if i % 2 else -1)
            acc = a_.copy()
            for k_ in (1, 2, 3): acc += np.roll(a_, sh * k_ // 3, axis=1)
            return Image.fromarray((acc // 4).astype(np.uint8))
        return img.convert("RGB")
    def render_scene(self, i, outdir):
        s, e = self.starts[i], self.ends[i]; n0, n1 = round(s * FPS), round(e * FPS)
        tmp, fin = f"{outdir}/tmp_{i}.mp4", f"{outdir}/scene_{i}.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
        for n in range(n0, n1): p.stdin.write(self.frame(n / FPS, i).tobytes())
        p.stdin.close(); p.wait()
        if p.returncode != 0: raise RuntimeError(f"ffmpeg failed on scene {i}")
        os.replace(tmp, fin); print(f"  scene {i}: {n1 - n0} frames", flush=True)
        return fin
    @staticmethod
    def concat(files, out):
        lst = out + ".txt"
        with open(lst, "w") as f:
            for fn in files: f.write(f"file '{os.path.abspath(fn)}'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True)
        return out
    def render(self, outdir):
        os.makedirs(outdir, exist_ok=True)
        import multiprocessing as mp                      # scenes are independent: render them on all cores
        global _SELF; _SELF = self                         # the forked workers inherit it: nothing has to be pickled
        with mp.get_context("fork").Pool(min(len(self.starts), os.cpu_count() or 1)) as pool:
            files = pool.starmap(_render_scene, [(i, outdir) for i in range(len(self.starts))], chunksize=1)
        return self.concat(files, f"{outdir}/video_only.mp4")
    @staticmethod
    def safe_overlay(im):
        """Shade where Instagram's UI sits on a Reel (top bar, caption block, button rail) + 3:4 grid-crop lines."""
        o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
        for box in ((0, 0, W, 220), (0, H - 340, W, H), (W - 120, 900, W, H - 340)): d.rectangle(box, fill=(255, 0, 60, 70))
        for y in (240, 1680): d.line((0, y, W, y), fill=(0, 255, 255, 200), width=4)
        return Image.alpha_composite(im.convert("RGBA"), o).convert("RGB")
    def preview(self, path, times=None, safe=True):
        times = times or [0.0] + [(s + e) / 2 + 0.5 for s, e in zip(self.starts, self.ends)]
        ims = [(self.safe_overlay(f) if safe else f).resize((270, 480)) for f in (self.frame(min(t, self.T - 0.05)) for t in times)]
        cols = 4; rows = (len(ims) + cols - 1) // cols
        g = Image.new("RGB", (270 * cols, 480 * rows), "black")
        for k, im in enumerate(ims): g.paste(im, ((k % cols) * 270, (k // cols) * 480))
        g.save(path, quality=88); return path
