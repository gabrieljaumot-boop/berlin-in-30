"""Free-licence photos from Wikimedia Commons, with credit lines.
CLI:  python -m ber30.photos search "Gendarmenmarkt Berlin" [--n 24]   -> list + contact sheet
      python -m ber30.photos get "File:Example.jpg"
Only licences that allow commercial reuse are accepted (CC0, PD, CC BY, CC BY-SA)."""
import json, os, re, sys, time, subprocess, urllib.parse
from .common import CACHE

UA = "BerlinIn30NewsReel/0.2 (personal Instagram news project)"
API = "https://commons.wikimedia.org/w/api.php"
OK = re.compile(r"^(CC0|Public domain|PD|CC BY(-SA)? \d\.\d|CC BY(-SA)?( \d\.\d)?|Copyrighted free use|Attribution)", re.I)
BAD = re.compile(r"NC|ND|fair use|non-free", re.I)

def _get(url, tries=5):
    for k in range(tries):
        r = subprocess.run(["curl", "-s", "-m", "40", "-A", UA, url], capture_output=True)
        out = r.stdout
        if out[:1] in (b"{", b"[") or (out[:3] == b"\xff\xd8\xff"):
            return out
        time.sleep(15 * (k + 1))            # rate limited -> back off
    raise RuntimeError(f"Wikimedia request failed: {url[:120]}")

def _clean(html): return re.sub(r"\s+", " ", re.sub("<[^>]+>", "", html or "")).strip()

def _info(pages):
    res = []
    for p in pages.values():
        if "imageinfo" not in p: continue
        ii = p["imageinfo"][0]; m = ii.get("extmetadata", {})
        lic = m.get("LicenseShortName", {}).get("value", "")
        res.append({"title": p["title"], "author": _clean(m.get("Artist", {}).get("value", ""))[:40] or "Unknown",
                    "license": lic, "ok": bool(OK.match(lic)) and not BAD.search(lic),
                    "w": ii.get("width"), "h": ii.get("height"), "thumb": ii.get("thumburl"), "page": ii.get("descriptionurl"),
                    "date": _clean(m.get("DateTimeOriginal", {}).get("value", ""))[:10], "index": p.get("index", 0)})
    return sorted(res, key=lambda r: r["index"])

def search(query, n=24, width=600):
    q = urllib.parse.urlencode({"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6, "gsrsearch": query,
                                "gsrlimit": n, "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": width})
    d = json.loads(_get(f"{API}?{q}"))
    return [r for r in _info(d.get("query", {}).get("pages", {})) if r["title"].lower().endswith((".jpg", ".jpeg", ".png"))]

def get(title, width=1920):
    """Download a Commons file (resized) to the cache. Returns dict with path + credit."""
    os.makedirs(os.path.join(CACHE, "photos"), exist_ok=True)
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", title)[:120]
    meta_p = os.path.join(CACHE, "photos", safe + ".json"); img_p = os.path.join(CACHE, "photos", safe + ".jpg")
    if os.path.exists(meta_p) and os.path.exists(img_p):
        return json.load(open(meta_p))
    q = urllib.parse.urlencode({"action": "query", "format": "json", "titles": title, "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": width})
    info = _info(json.loads(_get(f"{API}?{q}"))["query"]["pages"])
    if not info: raise RuntimeError(f"Not found on Commons: {title}")
    r = info[0]
    if not r["ok"]: raise RuntimeError(f"Licence not allowed for {title}: {r['license']}")
    data = _get(r["thumb"])
    open(img_p, "wb").write(data)
    r["author"] = re.split(r" from |\(|,", r["author"])[0].strip()[:28]
    r["path"] = img_p; r["credit"] = f"{r['author']} · {r['license']}"
    json.dump(r, open(meta_p, "w"), indent=1, ensure_ascii=False)
    time.sleep(1.5)
    return r

def contact_sheet(results, out):
    from PIL import Image, ImageDraw
    import io
    if not results: return None
    cols = 4; tw = 300; rows = (len(results) + cols - 1) // cols
    g = Image.new("RGB", (cols * tw, rows * (tw + 40)), "black"); d = ImageDraw.Draw(g)
    for k, r in enumerate(results):
        try:
            im = Image.open(io.BytesIO(_get(r["thumb"]))).convert("RGB"); im.thumbnail((tw, tw))
            g.paste(im, ((k % cols) * tw, (k // cols) * (tw + 40)))
        except Exception: pass
        d.text(((k % cols) * tw + 4, (k // cols) * (tw + 40) + tw + 2), f"{k}: {'OK' if r['ok'] else 'NO'} {r['license'][:14]}", fill="white")
        d.text(((k % cols) * tw + 4, (k // cols) * (tw + 40) + tw + 18), r["title"][5:45], fill=(180, 180, 180))
        time.sleep(0.4)
    g.save(out, quality=85); return out

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "search":
        n = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 24
        res = search(sys.argv[2], n)
        for k, r in enumerate(res):
            print(f"{k:2d} {'OK ' if r['ok'] else 'NO '} {r['w']}x{r['h']} {r['license'][:16]:16s} {r['date']:10s} {r['author'][:22]:22s} {r['title']}")
        os.makedirs(CACHE, exist_ok=True)
        print("contact sheet:", contact_sheet(res, os.path.join(CACHE, "search_sheet.jpg")))
    elif cmd == "get":
        print(json.dumps(get(sys.argv[2]), indent=1, ensure_ascii=False))
