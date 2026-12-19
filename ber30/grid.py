"""Profile-grid preview: the new cover next to the covers of the reels before it, cropped 3:4 like Instagram's grid.
Usage:  python -m ber30.grid stories/<dir>/story.json [--n 9]   -> stories/<dir>/grid.jpg
The newest reel sits top-left, as on the profile. Use it to spot covers that look like their neighbours (same photo
type, same colour, same layout) before posting. build.py writes it automatically after the cover."""
import glob, os, sys
from PIL import Image, ImageDraw

def grid(story_path, n=9, w=300):
    base = os.path.dirname(os.path.abspath(story_path)); me = os.path.basename(base); root = os.path.dirname(base)
    dirs = [me] + sorted((os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(root, "*", "cover.jpg"))
                          if os.path.basename(os.path.dirname(p)) < me), reverse=True)
    covers = [os.path.join(root, d, "cover.jpg") for d in dirs if os.path.exists(os.path.join(root, d, "cover.jpg"))][:n]
    h = int(w * 4 / 3); cols = 3; rows = (len(covers) + cols - 1) // cols
    g = Image.new("RGB", (cols * w + (cols - 1) * 4, rows * h + (rows - 1) * 4), "white")
    for k, p in enumerate(covers):
        im = Image.open(p).convert("RGB"); W_, H_ = im.size; ch = int(W_ * 4 / 3); y0 = (H_ - ch) // 2
        g.paste(im.crop((0, y0, W_, y0 + ch)).resize((w, h)), ((k % cols) * (w + 4), (k // cols) * (h + 4)))
    if covers and covers[0].startswith(base):
        ImageDraw.Draw(g).rectangle((0, 0, w - 1, h - 1), outline=(255, 60, 60), width=5)   # the new reel
    out = os.path.join(base, "grid.jpg"); g.save(out, quality=85); return out

if __name__ == "__main__":
    n = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 9
    print(grid(sys.argv[1], n))
