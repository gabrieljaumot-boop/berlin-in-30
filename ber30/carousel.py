"""Companion carousel (1080x1350, 4:5) built from the reel's scenes: carousels drive saves.
Slide 1 = the hook cover + "SWIPE", one slide per scene, last slide = branded ending."""
import os
from PIL import Image
from .common import *
from . import brand

def make(r, outdir):
    os.makedirs(outdir, exist_ok=True)
    for f in os.listdir(outdir):
        if f.endswith(".jpg"): os.remove(os.path.join(outdir, f))
    r._still = True; n = len(r.starts); paths = []
    try:
        for i in range(n):
            s, e = r.starts[i], r.ends[i]
            t = e - 0.12 if i == n - 1 else (s + min(1.6, (e - s) * 0.6) if i == 0 else e - 0.3)
            im = r.frame(t, i).convert("RGBA").crop((0, 205, W, 205 + 1350))
            pill(im, f"{i + 1}/{n}", W - 110, 1290, (15, 20, 40), WHITE, size=30)
            if i == 0: pill(im, "SWIPE  →", W / 2, 1290, tuple(brand.hot_colour(r.story)), NAVY, size=40)
            p = os.path.join(outdir, f"{i + 1:02d}.jpg"); im.convert("RGB").save(p, quality=90); paths.append(p)
    finally:
        r._still = False
    return paths
