"""Free-licence photos from Wikimedia Commons, with credit lines.
CLI:  python -m ber30.photos search "Gendarmenmarkt Berlin" [--n 24]   -> list + contact sheet
      python -m ber30.photos get "File:Example.jpg"
Only licences that allow commercial reuse are accepted (CC0, PD, CC BY, CC BY-SA)."""
import json, os, re, sys, time, subprocess, urllib.parse
from .common import CACHE, ROOT
LIB = os.path.join(ROOT, "assets", "photos")     # photos used in published reels, committed so any session can rebuild them

UA = "BerlinIn30Bot/1.0 (Instagram news reels; Python/curl) bot"
API = "https://commons.wikimedia.org/w/api.php"
OK = re.compile(r"^(CC0|Public domain|PD|CC BY(-SA)? \d\.\d|CC BY(-SA)?( \d\.\d)?|Copyrighted free use|Attribution)", re.I)
BAD = re.compile(r"NC|ND|fair use|non-free", re.I)

_BLOCKED = False
def _get(url, tries=5):
    """Fetch with back-off on rate limits; fail fast (once per run) when the network cannot reach Wikimedia at all."""
    global _BLOCKED
    if _BLOCKED: raise RuntimeError("Wikimedia unreachable from this machine (skipping photos)")
    for k in range(tries):
        r = subprocess.run(["curl", "-s", "-m", "40", "-A", UA, "-w", "\n%{http_code}", url], capture_output=True)
        out, _, code = r.stdout.rpartition(b"\n")
        if out[:1] in (b"{", b"[") or (out[:3] == b"\xff\xd8\xff"):
            return out
        if r.returncode in (5, 6, 7, 35, 56) or code in (b"000", b"403", b"407"):   # DNS / proxy refusal: no point retrying
            _BLOCKED = True; raise RuntimeError(f"Wikimedia unreachable from this machine (curl {r.returncode}, HTTP {code.decode()})")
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
    # committed library first (assets/photos/, survives fresh cloud sessions where Wikimedia may be blocked), then the local cache
    for d in (LIB, os.path.join(CACHE, "photos")):
        meta_p = os.path.join(d, safe + ".json"); img_p = os.path.join(d, safe + ".jpg")
        if os.path.exists(meta_p) and os.path.exists(img_p):
            r = json.load(open(meta_p)); r["path"] = img_p; return r
    meta_p = os.path.join(CACHE, "photos", safe + ".json"); img_p = os.path.join(CACHE, "photos", safe + ".jpg")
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
    try:                                    # keep a copy in the committed library (free licences, credit stored alongside)
        import shutil; os.makedirs(LIB, exist_ok=True)
        shutil.copy(img_p, os.path.join(LIB, safe + ".jpg")); json.dump(r, open(os.path.join(LIB, safe + ".json"), "w"), indent=1, ensure_ascii=False)
    except OSError: pass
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
        d.rectangle(((k % cols) * tw, (k // cols) * (tw + 40), (k % cols) * tw + 34, (k // cols) * (tw + 40) + 22), fill="black")
        d.text(((k % cols) * tw + 4, (k // cols) * (tw + 40) + 4), str(k), fill="yellow")
        d.text(((k % cols) * tw + 4, (k // cols) * (tw + 40) + tw + 2), f"{k}: {'OK' if r['ok'] else 'NO'} {r['license'][:14]}", fill="white")
        d.text(((k % cols) * tw + 4, (k // cols) * (tw + 40) + tw + 18), r["title"][5:45], fill=(180, 180, 180))
        time.sleep(0.4)
    g.save(out, quality=85); return out

def sync(root=ROOT):
    """Run where Wikimedia is reachable (GitHub Actions: .github/workflows/photos.yml, or any laptop):
    1) every `photo` named in stories/*/story.json is downloaded into assets/photos/ (image + credit JSON);
    2) every photo-requests/<name>.txt (one search query per line) becomes assets/photo-search/<name>/ with a contact sheet
       per query (sheet_<k>.jpg) + results_<k>.json (titles, licences, authors), then the request file is removed.
    Cloud sessions push requests / story.json, wait for the bot commit, `git pull`, and build with real photos."""
    import glob
    flag = os.path.join(root, "photo-requests", "GEO_UPDATE")
    if os.path.exists(flag):                      # map data refresh rides along with the photo bot
        try:
            from . import geo_update; geo_update.main(); os.remove(flag)
        except Exception as e: print("FAILED geo update", e)
    titles = []
    for sp in sorted(glob.glob(os.path.join(root, "stories", "*", "story.json"))):
        try: st = json.load(open(sp))
        except Exception: continue
        for sc in st.get("scenes", []):
            if sc.get("photo") and sc["photo"] not in titles: titles.append(sc["photo"])
    for t in titles:
        safe = re.sub(r"[^A-Za-z0-9._-]", "_", t)[:120]
        if os.path.exists(os.path.join(LIB, safe + ".jpg")): continue
        try: r = get(t); print("got", t, "·", r["credit"])
        except Exception as e: print("FAILED", t, e)
    for rq in sorted(glob.glob(os.path.join(root, "photo-requests", "*.txt"))):
        name = os.path.splitext(os.path.basename(rq))[0]; out = os.path.join(root, "assets", "photo-search", name); os.makedirs(out, exist_ok=True)
        queries = [q.strip() for q in open(rq) if q.strip() and not q.startswith("#")]
        for k, q in enumerate(queries):
            try:
                res = [r for r in search(q, 16) if r["ok"]][:12]
                json.dump({"query": q, "results": res}, open(os.path.join(out, f"results_{k}.json"), "w"), indent=1, ensure_ascii=False)
                contact_sheet(res, os.path.join(out, f"sheet_{k}.jpg")); print("searched", q, len(res))
            except Exception as e: print("FAILED search", q, e)
        os.remove(rq)

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "sync": sync(); sys.exit(0)
    if cmd == "search":
        n = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 24
        res = search(sys.argv[2], n)
        for k, r in enumerate(res):
            print(f"{k:2d} {'OK ' if r['ok'] else 'NO '} {r['w']}x{r['h']} {r['license'][:16]:16s} {r['date']:10s} {r['author'][:22]:22s} {r['title']}")
        os.makedirs(CACHE, exist_ok=True)
        print("contact sheet:", contact_sheet(res, os.path.join(CACHE, "search_sheet.jpg")))
    elif cmd == "get":
        print(json.dumps(get(sys.argv[2]), indent=1, ensure_ascii=False))
