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

def search(query, n=24, width=600, kind="image"):
    """kind="video": Commons video clips (webm/ogv); thumb is a still frame for the contact sheet."""
    gs = query + (" filetype:video" if kind == "video" else "")
    q = urllib.parse.urlencode({"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6, "gsrsearch": gs,
                                "gsrlimit": n, "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": width})
    import time
    for wait in (0, 15, 45, 90):                         # Commons throttles the runner: an "error" body (not HTTP) used to read as 0 hits
        if wait: print(f"  search throttled, retry in {wait}s:", query); time.sleep(wait)
        d = json.loads(_get(f"{API}?{q}"))
        if "error" not in d and ("query" in d or "batchcomplete" in d): break
    time.sleep(3)                                        # be gentle between queries
    ext = (".webm", ".ogv", ".mpg", ".mpeg") if kind == "video" else (".jpg", ".jpeg", ".png")
    return [r for r in _info(d.get("query", {}).get("pages", {})) if r["title"].lower().endswith(ext)]

VLIB = os.path.join(ROOT, "assets", "videos")       # B-roll clips (H.264, no audio, <= 12 s), committed like the photos

def get_video(title, max_s=12):
    """Download a Commons video (a <=720p derivative), trim to max_s, re-encode small. Returns dict with path + credit."""
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", title)[:120]
    meta_p = os.path.join(VLIB, safe + ".json"); vid_p = os.path.join(VLIB, safe + ".mp4")
    if os.path.exists(meta_p) and os.path.exists(vid_p):
        r = json.load(open(meta_p)); r["path"] = vid_p; return r
    q = urllib.parse.urlencode({"action": "query", "format": "json", "titles": title, "prop": "videoinfo",
                                "viprop": "url|size|extmetadata|derivatives"})
    pages = json.loads(_get(f"{API}?{q}"))["query"]["pages"]
    p = next(iter(pages.values()))
    if "videoinfo" not in p: raise RuntimeError(f"Not a video on Commons: {title}")
    vi = p["videoinfo"][0]; m = vi.get("extmetadata", {}); lic = m.get("LicenseShortName", {}).get("value", "")
    if not (OK.match(lic) and not BAD.search(lic)): raise RuntimeError(f"Licence not allowed for {title}: {lic}")
    ders = [x for x in vi.get("derivatives", []) if x.get("height") and x["height"] <= 1080 and "video" in x.get("type", "")]
    ders.sort(key=lambda x: (-(x["height"] <= 720), -x["height"]))
    src = ders[0]["src"] if ders else vi["url"]
    os.makedirs(VLIB, exist_ok=True); tmp = vid_p + ".src"
    r = subprocess.run(["curl", "-s", "-L", "-m", "300", "-A", UA, "-o", tmp, src]); 
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-t", str(max_s), "-an", "-vf", "scale=-2:'min(1080,ih)'",
                    "-c:v", "libx264", "-crf", "26", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", vid_p], check=True)
    os.remove(tmp)
    author = re.split(r" from |\(|,", _clean(m.get("Artist", {}).get("value", ""))[:40] or "Unknown")[0].strip()[:28]
    r = {"title": title, "author": author, "license": lic, "credit": f"{author} · {lic}", "page": vi.get("descriptionurl"), "path": vid_p}
    json.dump(r, open(meta_p, "w"), indent=1, ensure_ascii=False)
    return r

def find(words):
    """Search the committed photo + video library (titles and the queries that fetched them)."""
    import glob
    ws = [w.lower() for w in words.split()]; out = []
    for mp in glob.glob(os.path.join(LIB, "*.json")) + glob.glob(os.path.join(VLIB, "*.json")):
        try: r = json.load(open(mp))
        except Exception: continue
        hay = (r.get("title", "") + " " + r.get("query", "")).lower()
        sc = sum(w in hay for w in ws)
        if sc: out.append((sc, r["title"], r.get("license", ""), "video" if mp.startswith(VLIB) else "photo"))
    return sorted(out, key=lambda x: -x[0])

_STOP = set("the a an and or of in on at to for with from by is it its this that you your are was be file jpg jpeg png webm berlin germany deutschland "
             "one two three four five six seven eight nine ten zero euro euros here there just only still not no all every day days".split())

# photos never to use as a main subject (sponsor logos, faces in the foreground): checked by eye in earlier sessions
AVOID = {"File:Tauentzienstraße Berlin-Charlottenburg with Christmas illumination 2024-12-10 02.jpg",
         "File:Tauentzienstraße Berlin-Charlottenburg with Christmas illumination 2024-12-10 03.jpg"}

def suggest(story_path, n=3, min_words=9):
    """Round 56 (20 Dec 2026): photo B candidates from the library for every scene that holds one still too long.
    Ranks library photos by words shared with the scene's photo title + spoken line; skips photos used in the last 14 days,
    in this story, or narrower than 1200 px. Prints titles to paste as "photo_b" (always open the photo before using it)."""
    import glob
    from .qa import recent_photos
    st = json.load(open(story_path)); used = recent_photos(story_path)
    mine = {sc.get(k) for sc in st["scenes"] for k in ("photo", "photo_b", "photo2", "video")}
    lib = []
    for mp in glob.glob(os.path.join(LIB, "*.json")):
        try: r = json.load(open(mp))
        except Exception: continue
        if not r.get("ok", True) or r.get("w", 0) < 1200 or r["title"] in used or r["title"] in mine or r["title"] in AVOID: continue
        hay = set(re.findall(r"[a-zäöüß]{3,}", (r["title"] + " " + r.get("query", "")).lower())) - _STOP
        lib.append((r, hay))
    import math
    df = {}
    for _, hay in lib:
        for w in hay: df[w] = df.get(w, 0) + 1
    idf = {w: math.log((len(lib) + 1) / c) for w, c in df.items()}      # rare shared words (a dish, a place) count more than "christmas"
    out = {}
    for i, sc in enumerate(st["scenes"]):
        t = sc["visual"]["type"]
        if t in ("hook", "cta", "split", "map", "citymap", "guess") or sc.get("photo_b") or sc.get("video"): continue
        if len(sc.get("say", "").split()) < min_words: continue          # ~2.3 words/s: under ~3.6 s needs no second still
        key = set(re.findall(r"[a-zäöüß]{3,}", (sc.get("photo", "") + " " + sc.get("say", "")).lower())) - _STOP
        ranked = sorted(((round(sum(idf[w] for w in key & hay), 1), r["title"]) for r, hay in lib if key & hay), reverse=True)[:n]
        out[i] = ranked
    return out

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
            if sc.get("photo2") and sc["photo2"] not in titles: titles.append(sc["photo2"])   # split scenes: second photo
            if sc.get("photo_b") and sc["photo_b"] not in titles: titles.append(sc["photo_b"])   # photo B: second still inside a scene
            if sc.get("video"):
                try: get_video(sc["video"]); print("video", sc["video"])
                except Exception as e: print("FAILED video", sc["video"], e)
            cu = sc.get("cut") if isinstance(sc.get("cut"), dict) else {}   # hook v4: second shot after the beat
            if cu.get("photo") and cu["photo"] not in titles: titles.append(cu["photo"])
            if cu.get("video"):
                try: get_video(cu["video"]); print("video", cu["video"])
                except Exception as e: print("FAILED video", cu["video"], e)
    for t in titles:
        safe = re.sub(r"[^A-Za-z0-9._-]", "_", t)[:120]
        if os.path.exists(os.path.join(LIB, safe + ".jpg")): continue
        try: r = get(t); print("got", t, "·", r["credit"])
        except Exception as e: print("FAILED", t, e)
    for rq in sorted(glob.glob(os.path.join(root, "photo-requests", "*.txt"))):
        name = os.path.splitext(os.path.basename(rq))[0]; out = os.path.join(root, "assets", "photo-search", name); os.makedirs(out, exist_ok=True)
        queries = [q.strip() for q in open(rq) if q.strip() and not q.startswith("#")]
        for k, q in enumerate(queries):
            if q.startswith("+"):                        # "+ query": add the top 4 free photos straight to the library
                try:
                    for r0 in [r for r in search(q[1:].strip(), 12) if r["ok"] and (r["w"] or 0) >= 1200][:4]:
                        r1 = get(r0["title"], 1600); mp = os.path.join(LIB, re.sub(r"[^A-Za-z0-9._-]", "_", r0["title"])[:120] + ".json")
                        if os.path.exists(mp): d_ = json.load(open(mp)); d_["query"] = q[1:].strip(); json.dump(d_, open(mp, "w"), indent=1, ensure_ascii=False)
                    print("library", q)
                except Exception as e: print("FAILED library", q, e)
                continue
            kind = "video" if q.lower().startswith("video:") else "image"; q = q.split(":", 1)[1].strip() if kind == "video" else q
            try:
                res = [r for r in search(q, 16, kind=kind) if r["ok"]][:12]
                json.dump({"query": q, "results": res}, open(os.path.join(out, f"results_{k}.json"), "w"), indent=1, ensure_ascii=False)
                contact_sheet(res, os.path.join(out, f"sheet_{k}.jpg")); print("searched", q, len(res))
            except Exception as e: print("FAILED search", q, e)
        os.remove(rq)

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "sync": sync(); sys.exit(0)
    if cmd == "find":
        for sc, t, lic, kind in find(" ".join(sys.argv[2:]))[:30]: print(f"{kind:5s} {lic[:14]:14s} {t}")
        sys.exit(0)
    if cmd == "suggest":
        for i, ranked in suggest(sys.argv[2]).items():
            print(f"scene {i + 1}: " + ("no library match: add a '+ query' line to photo-requests/" if not ranked else ""))
            for sc_, t in ranked: print(f"   {sc_}  {t}")
        sys.exit(0)
    if cmd == "search":
        n = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 24
        res = search(sys.argv[2], n)
        for k, r in enumerate(res):
            print(f"{k:2d} {'OK ' if r['ok'] else 'NO '} {r['w']}x{r['h']} {r['license'][:16]:16s} {r['date']:10s} {r['author'][:22]:22s} {r['title']}")
        os.makedirs(CACHE, exist_ok=True)
        print("contact sheet:", contact_sheet(res, os.path.join(CACHE, "search_sheet.jpg")))
    elif cmd == "get":
        print(json.dumps(get(sys.argv[2]), indent=1, ensure_ascii=False))
