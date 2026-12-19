"""Render full-size frames of an already-built story (re-uses work/timing.json + work/vo.wav, no voice synthesis).
Usage:  python -m ber30.frames stories/<dir>/story.json 0 3.5 12   -> stories/<dir>/work/frame_<t>.jpg (+ a side-by-side strip)
        add --scene N to grab the middle of scene N instead of times; --safe to shade Instagram's UI zones."""
import json, os, sys
from PIL import Image
from .render import Renderer
from .build import resolve_photos, apply_defaults, series_number

def main(argv):
    path = argv[0]; base = os.path.dirname(os.path.abspath(path)); work = os.path.join(base, "work")
    story = apply_defaults(json.load(open(path)), base)
    root_ = os.path.dirname(base)
    story.setdefault("accent_idx", sum(1 for d in os.listdir(root_) if d < os.path.basename(base) and os.path.isdir(os.path.join(root_, d))))
    if "cover" not in story:
        from .render import Mascot
        story["cover"] = Mascot.ORDER[story["accent_idx"] % len(Mascot.ORDER)]
    n = series_number(path, story)
    if n: story["scenes"][0]["visual"]["sticker"] = f"{story['series'].upper()} #{n}"
    resolve_photos(story)
    timing = json.load(open(os.path.join(work, "timing.json")))
    r = Renderer(story, timing, os.path.join(work, "vo.wav"))
    args = [a for a in argv[1:] if not a.startswith("--")]
    if "--scene" in argv:
        times = [(r.starts[int(a)] + r.ends[int(a)]) / 2 + 0.6 for a in args]
    else:
        times = [float(a) for a in args]
    ims = []
    for t in times:
        im = r.frame(min(t, r.T - 0.05))
        if "--safe" in argv: im = r.safe_overlay(im)
        p = os.path.join(work, f"frame_{t:.2f}.jpg"); im.save(p, quality=90); ims.append(im); print(p)
    if len(ims) > 1:
        strip = Image.new("RGB", (540 * len(ims), 960))
        for k, im in enumerate(ims): strip.paste(im.resize((540, 960)), (540 * k, 0))
        strip.save(os.path.join(work, "frames_strip.jpg"), quality=88); print(os.path.join(work, "frames_strip.jpg"))

if __name__ == "__main__":
    main(sys.argv[1:])
