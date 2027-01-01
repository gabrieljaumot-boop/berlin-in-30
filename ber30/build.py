"""Build a reel from a story JSON.
Usage:  python -m ber30.build stories/2026-12-02-bicing/story.json [--preview]
Writes, next to the story: reel.mp4, caption.txt, preview.jpg (and work/ temp files)."""
import re, json, os, sys, subprocess, time
from .common import OFFSET, TAIL
from . import voice, photos, music, sfx, brand
from .render import Renderer

MAX_LEN = 60  # soft guide only: ~30 s is the target, longer is fine if the story holds attention

WHO_WITH = ("TOURIST VS LOCAL", "FREE BERLIN", "BEST OF BERLIN", "ONE STOP AWAY", "WEEKEND IN 30")

def resolve_photos(story):
    credits = []
    for sc in story["scenes"]:
        if sc.get("video"):
            try:
                v = photos.get_video(sc["video"]); sc["video_path"] = v["path"]; sc["vcredit"] = v["credit"]
                if v["author"] not in [c[0] for c in credits]: credits.append((v["author"], v["license"]))
            except Exception as e: print(f"  ! video skipped ({sc['video']}): {e}")
        if sc.get("photo"):
            try:
                r = photos.get(sc["photo"])
                sc["photo_path"] = r["path"]; sc["credit"] = r["credit"]
                import re
                a = re.split(r" from |\(|,| at | \d{1,2}:\d\d", r["author"])[0].strip()[:28]
                if not re.search(r"[A-Za-zÀ-ÿ]{2}", a): a = "Wikimedia Commons user"   # font can't draw some scripts
                if a not in [c[0] for c in credits]: credits.append((a, r["license"]))
            except Exception as e:
                print(f"  ! photo skipped ({sc['photo']}): {e}"); sc.pop("photo", None)
        if sc.get("photo2"):           # split scenes (TOURIST vs LOCAL): the bottom photo
            try:
                r = photos.get(sc["photo2"]); sc["photo2_path"] = r["path"]; sc["credit2"] = r["credit"]
                a = str(r.get("author", ""))[:28]
                if a and a not in [c[0] for c in credits]: credits.append((a, r["license"]))
            except Exception as e: print(f"  ! photo2 skipped ({sc['photo2']}): {e}")
        if sc.get("photo_b"):          # photo B: a second still inside the scene (soft cut mid-scene)
            try:
                r = photos.get(sc["photo_b"]); sc["photo_b_path"] = r["path"]; sc["credit_b"] = r["credit"]
                a = str(r.get("author", ""))[:28]
                if a and a not in [c[0] for c in credits]: credits.append((a, r["license"]))
            except Exception as e: print(f"  ! photo_b skipped ({sc['photo_b']}): {e}")
        cut = sc.get("cut")            # hook v4: second shot after the beat ({"photo": "File:..", "video": "File:..webm"})
        if isinstance(cut, dict):
            for key, fn in (("video", photos.get_video), ("photo", photos.get)):
                if cut.get(key):
                    try:
                        r = fn(cut[key]); cut[key + "_path"] = r["path"]; cut[key[0] + "credit"] = r["credit"]
                        a = str(r.get("author", ""))[:28]
                        if a and a not in [c[0] for c in credits]: credits.append((a, r["license"]))
                    except Exception as e: print(f"  ! hook cut {key} skipped ({cut[key]}): {e}")
    return credits

def caption_text(story, credits):
    c = story.get("caption", {})
    parts = [c.get("text", "").strip()]
    pn, ptot = brand.part_of(story)
    if pn and not parts[0].upper().startswith("PART"): parts[0] = f"PART {pn}/{ptot} · " + parts[0]
    if story.get("sources"): parts.append("Source: " + ", ".join(s["name"] for s in story["sources"]))
    if credits: parts.append("📸 Photos: " + ", ".join(f"{a} ({l})" for a, l in credits) + " via Wikimedia Commons")
    if any(sc["visual"]["type"] == "citymap" or sc.get("map") for sc in story["scenes"]): parts.append("🗺️ Map: © OpenStreetMap contributors, Overture Maps")
    if c.get("hashtags"): parts.append(" ".join("#" + h.lstrip("#") for h in c["hashtags"][:5]))
    alt = c.get("alt_text")
    out = "\n\n".join(p for p in parts if p)
    if alt: out += "\n\n---\nALT TEXT (Advanced settings → Accessibility):\n" + alt
    return out

def series_number(path, story):
    """Episode number for a recurring series (counts earlier stories with the same `series`)."""
    s = story.get("series")
    if not s: return None
    root = os.path.dirname(os.path.dirname(os.path.abspath(path))); me = os.path.basename(os.path.dirname(os.path.abspath(path)))
    n = 1
    for d in sorted(os.listdir(root)):
        if d >= me: continue
        try:
            if json.load(open(os.path.join(root, d, "story.json"))).get("series", "").upper() == s.upper(): n += 1
        except Exception: pass
    return n

def extras_text(story, has_b):
    out = []
    if story.get("pinned_comment"): out.append("PINNED COMMENT (post it yourself right after publishing, then pin it):\n" + story["pinned_comment"])
    sp = story.get("story_poll")
    if sp: out.append(f"STORY RESHARE (share the reel to your Story + poll sticker):\nQ: {sp['q']}\nA: {sp['a']}  /  B: {sp['b']}")
    tags = []
    for h in re.findall(r"@([A-Za-z0-9_.]*[A-Za-z0-9_])", story.get("caption", {}).get("text", "")):
        if h.lower() != "berlinin30" and h not in tags: tags.append(h)
    if tags: out.append("COLLAB INVITE (Tag people → Invite collaborator): " + ", ".join("@" + t for t in tags[:3]) +
                        ". If a venue accepts, the reel also shows to its followers; if not, nothing changes. Real venues only, never a fan account.")
    out.append("COVER: in 'Edit cover' pick the first frame (also saved as cover.jpg). It is already 3:4-grid safe.")
    pn, ptot = brand.part_of(story)
    if pn and pn < ptot: out.append(f"PART {pn} OF {ptot}: post Part {pn + 1} within ~24 h (Indian Part 2 went out ~19 h after Part 1 and set the "
                                    f"record: 2,463 views). When it is up, edit this caption's first line to add 'Part {pn + 1} is on the profile'.")
    if pn and pn > 1: out.append(f"PART {pn}: right after posting, comment on Part {pn - 1} 'Part {pn} is up 👉 @berlinin30' so its viewers find it.")
    if story.get("trial"): out.append("TRIAL REEL: post this one as a Trial reel (Instagram shows it to non-followers first; share it to your profile later only if it does well). Good for second-chance remakes and hook tests.")
    if has_b: out.append("A/B HOOK: reel_B.mp4 has an alternative hook. Post it as a TRIAL REEL (non-followers only) a few hours later and compare 3-second retention in Insights.")
    return "\n\n".join(out)

BAIT = ("comment yes", "comment below", "tell us in the comments", "tag a friend", "tag someone", "tag 3", "share this", "send this to",
        "like if", "double tap", "smash", "drop a")
def lint(story):
    """Engagement / format checks. Prints warnings; never blocks the build (except the hook rule)."""
    w = []; sc = story["scenes"]
    if not story.get("topic"): w.append("no 'topic' set (brand colour defaults to red)")
    if not story.get("teaser"): w.append("no 'teaser' (open loop) — retention drops without it")
    if sc[-1]["visual"]["type"] != "cta": w.append("last scene is not 'cta' (no branded ending / question)")
    if not (6 <= len(sc) <= 9): w.append(f"{len(sc)} scenes (aim for 6-9)")
    hk = sc[0]["visual"]
    if len(hk.get("lines", [])) > 3: w.append("hook has more than 3 lines")
    for l in hk.get("lines", []):
        if len(l) > 20: w.append(f"hook line too long to read in 1 s: '{l}'")
    first = story.get("caption", {}).get("text", "").split("\n")[0].lower()
    if "berlin" not in first: w.append("caption first line has no 'Berlin' keyword (Instagram search)")
    if (story.get("topic") == "plans" or (story.get("series") or "").upper() in WHO_WITH) and not re.search(r"(?i)friend|together|mates|date night|your (crew|flatmates|family|partner)|visitors?|who are you taking",
                                                                    " ".join(s_.get("say", "") for s_ in sc) + story.get("caption", {}).get("text", "")):
        w.append("no 'who with' line (friends / visitors / who are you taking): reels with one got 1.0% sends vs 0.4% (88 reels)")
    if not story.get("pinned_comment"): w.append("no 'pinned_comment'")
    txt = " ".join([s.get("say", "") + " " + s.get("show", "") for s in sc] + [story.get("caption", {}).get("text", "")]).lower()
    for p in BAIT:
        if p in txt: w.append(f"engagement bait phrase '{p}' (Instagram demotes it)")
    nop = [str(k + 1) for k, s_ in enumerate(sc) if not s_.get("photo") and not s_.get("toon") and not s_.get("map") and s_["visual"]["type"] != "citymap"]
    if nop: w.append(f"scene(s) {', '.join(nop)} without a real photo (Gabriel's rule: every scene of every reel has a real image)")
    if any(s_.get("toon") for s_ in sc) and not any(s_.get("photo") or s_.get("video") for s_ in sc): w.append("illustrated reel without any real photo (Gabriel wants about 20% real photos mixed in)")
    for x in w: print("   ! " + x)
    return w

def apply_defaults(story, base):
    """Date-based format defaults (shared by build and frames, so a frame check shows what the build renders)."""
    story.setdefault("date", os.path.basename(base)[:10])
    if story["date"] >= "2026-12-15":            # Gabriel merged the v4 hook + v5 look on 14 Dec 2026: default for every new reel
        story.setdefault("hook_style", "full"); story.setdefault("scene_style", "full"); story.setdefault("loop", True)
        # Gabriel, 15 Dec 2026: no sudden zooms (no jump cuts, no hook snap-in, no punch-ins on beats); scene transitions stay
        story.setdefault("jumps", False); story.setdefault("snap", False); story.setdefault("punches", False)
    if story.get("clean"): story.setdefault("floor", "none")   # clean look: no pavement under the ending
    return story

def main(path, preview_only=False):
    t0 = time.time(); base = os.path.dirname(os.path.abspath(path)); work = os.path.join(base, "work"); os.makedirs(work, exist_ok=True)
    story = json.load(open(path))
    if story["scenes"][0]["visual"]["type"] != "hook" and not story.get("one_shot") and not story.get("board"):
        sys.exit("ERROR: scene 1 must use the 'hook' template (frame 0 = the hook). Fix story.json and rebuild.")
    lint(story)
    apply_defaults(story, base)
    root_ = os.path.dirname(base)
    story.setdefault("accent_idx", sum(1 for d in os.listdir(root_) if d < os.path.basename(base) and os.path.isdir(os.path.join(root_, d))))
    if "cover" not in story:   # rotate cover layouts so neighbouring reels in the grid never look the same
        from .render import Mascot
        root = os.path.dirname(base); me = os.path.basename(base)
        idx = sum(1 for d in os.listdir(root) if d < me and os.path.isdir(os.path.join(root, d)))
        story["cover"] = Mascot.ORDER[idx % len(Mascot.ORDER)]
    print("   cover layout:", story["cover"])
    n = series_number(path, story)
    if n: story["scenes"][0]["visual"]["sticker"] = f"{story['series'].upper()} #{n}"
    pn, ptot = brand.part_of(story)
    if pn: story["scenes"][0]["visual"]["sticker"] = f"{(story.get('series') or 'BERLIN').upper()} · PART {pn}/{ptot}"
    print("1/5 photos"); credits = resolve_photos(story)
    miss = [str(k + 1) for k, s_ in enumerate(story["scenes"]) if not s_.get("photo_path") and not s_.get("toon") and not s_.get("map") and s_["visual"]["type"] != "citymap"]
    if miss: print(f"   ! NO REAL PHOTO in scene(s) {', '.join(miss)}: get them via the photo bot (photo-requests/) before delivering")
    print("2/5 voice"); vo = os.path.join(work, "vo.wav")
    timing = voice.narrate(story, base, vo)
    T = timing[-1]["end"] + OFFSET + TAIL
    print(f"   length: {T:.1f}s")
    if T > story.get("max_len", MAX_LEN): print(f"   note: {T:.1f}s is long; fine if every scene earns its place, otherwise tighten")
    json.dump(timing, open(os.path.join(work, "timing.json"), "w"), indent=1)
    r = Renderer(story, timing, vo)
    r.preview(os.path.join(base, "preview.jpg")); print("   preview:", os.path.join(base, "preview.jpg"))
    r.frame(0.0).save(os.path.join(base, "cover.jpg"), quality=92)
    try:
        from . import grid; print("   grid preview:", grid.grid(path))   # v7: the new cover in the profile grid
    except Exception as e: print("   ! grid preview skipped:", e)
    open(os.path.join(base, "caption.txt"), "w").write(caption_text(story, credits) + "\n\n---\n" + extras_text(story, bool(story.get("hook_b"))))
    if preview_only: return
    if story.get("carousel", story.get("topic") in ("plans", "money", "rules")):
        from . import carousel
        cp = carousel.make(r, os.path.join(base, "carousel")); print(f"   carousel: {len(cp)} slides")
    print("3/5 render"); video = r.render(os.path.join(work, "scenes"))
    print("4/5 music + mix")
    mp, fp, mix = os.path.join(work, "music.wav"), os.path.join(work, "fx.wav"), os.path.join(work, "mix.wav")
    music.make(r.T, r.starts, mp, fp, seed=story.get("seed", 0))
    sp = os.path.join(work, "sfx.wav"); sfx.make(r.T, sfx.events_for(story, r.starts, r.ends), sp)
    d = int(OFFSET * 1000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vo, "-i", mp, "-i", fp, "-i", sp, "-filter_complex",
        f"[0:a]adelay={d}|{d},apad=pad_dur=2,aformat=channel_layouts=stereo,asplit=2[vo][sc];[1:a]aformat=channel_layouts=stereo,volume=0.26[mu];"
        "[mu][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[mud];[2:a]aformat=channel_layouts=stereo,volume=0.35[fx];"
        "[3:a]aformat=channel_layouts=stereo,volume=0.45[sf];"
        "[vo][mud][fx][sf]amix=inputs=4:duration=shortest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9", "-t", f"{r.T:.3f}", "-ar", "48000", mix], check=True)
    print("5/5 mux"); out = os.path.join(base, "reel.mp4")
    # final encode: Instagram-friendly size (grain does not compress, so cap the bitrate: ~9 Mbps -> ~40 MB for 35 s)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", mix, "-map", "0:v", "-map", "1:a",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "9M", "-bufsize", "18M", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    # small preview for review on a phone (Gabriel can't open big files): 720p, ~4 MB
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out, "-vf", "scale=720:-2", "-c:v", "libx264", "-crf", "28", "-preset", "veryfast",
                    "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", os.path.join(base, "reel_preview.mp4")], check=True)
    print(f"   reel.mp4 {os.path.getsize(out) / 1e6:.0f} MB · reel_preview.mp4 {os.path.getsize(os.path.join(base, 'reel_preview.mp4')) / 1e6:.1f} MB")
    if story.get("hook_b"):
        print("B-hook variant")
        v0 = story["scenes"][0]["visual"]; vb = dict(v0); vb.update(story["hook_b"])
        story["scenes"][0]["visual"] = vb
        sd = os.path.join(work, "scenes"); bd = os.path.join(work, "scenes_b"); os.makedirs(bd, exist_ok=True)
        f0 = r.render_scene(0, bd)
        vid_b = r.concat([f0] + [os.path.join(sd, f"scene_{i}.mp4") for i in range(1, len(r.starts))], os.path.join(bd, "video_only.mp4"))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid_b, "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-shortest", "-movflags", "+faststart", os.path.join(base, "reel_B.mp4")], check=True)
        story["scenes"][0]["visual"] = v0
    print(f"done in {time.time() - t0:.0f}s -> {out}")
    from . import qa; qa.report(path)

if __name__ == "__main__":
    main(sys.argv[1], "--preview" in sys.argv)
