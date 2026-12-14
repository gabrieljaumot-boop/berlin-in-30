"""Narration with Kokoro (Apache-2.0). Sentence by sentence, trimmed, with pauses; then mastered."""
import os, subprocess, json
import numpy as np, soundfile as sf
from .common import MODELS

_k = None
def kokoro():
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(os.path.join(MODELS, "kokoro-v1.0.onnx"), os.path.join(MODELS, "voices-v1.0.bin"))
    return _k

def synth(scenes, out_wav, voice="am_puck", speed=1.1, pause=0.2, german=()):
    from . import german as de
    k = kokoro(); clips = []
    for s in scenes:
        ph = de.phonemes(s["say"], german)        # German names with German phonetics (Skip's choice)
        if ph: a, sr = k.create(ph, voice=voice, speed=speed, lang="en-us", is_phonemes=True)
        else: a, sr = k.create(s["say"], voice=voice, speed=speed, lang="en-us")
        clips.append((np.asarray(a, dtype=np.float32), sr))
    return assemble(clips, scenes, out_wav, pause)

MASTER = ("aresample=48000:resampler=soxr,highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2,"
          "equalizer=f=10000:t=q:w=1:g=1.5,deesser=i=0.3,acompressor=threshold=-18dB:ratio=2.5:attack=5:release=80:makeup=2,"
          "loudnorm=I=-15:TP=-1.5:LRA=7")

def tighten(a, sr, max_gap=0.3):
    """Shorten pauses inside a line to max_gap seconds (like a creator's jump cuts); speech itself is untouched."""
    hop = int(sr * 0.01); n = len(a) // hop
    if n < 3: return a
    fr = np.abs(a[: n * hop]).reshape(-1, hop).max(1); q = fr < max(fr.max() * 0.02, 1e-3)
    keep = np.ones(len(a), bool); i, lim = 0, int(max_gap * 100)
    while i < n:
        if q[i]:
            j = i
            while j < n and q[j]: j += 1
            if j - i > lim and i > 0 and j < n:
                c0 = (i + lim // 2) * hop; c1 = (j - lim // 2) * hop; keep[c0:c1] = False
            i = j
        else: i += 1
    return a[keep]

def assemble(clips, scenes, out_wav, pause=0.2, tempo=1.0, max_gap=None):
    """Per-scene clips [(audio, sr)] -> one mastered narration + timing. Trims silence, keeps scene pauses.
    tempo > 1 speeds the narration up without changing the pitch (rubberband, formants preserved)."""
    sr = 24000; parts = []; t = 0.0; timing = []
    for i, ((a, csr), s) in enumerate(zip(clips, scenes)):
        a = np.asarray(a, dtype=np.float32)
        if csr != sr:
            from scipy.signal import resample_poly
            from math import gcd
            g = gcd(sr, csr); a = resample_poly(a, sr // g, csr // g).astype(np.float32)
        idx = np.where(np.abs(a) > 0.008)[0]
        if len(idx): a = a[max(idx[0] - 240, 0):idx[-1] + 1200]
        if max_gap: a = tighten(a, sr, max_gap)
        timing.append({"start": t, "end": t + len(a) / sr, "show": s.get("show", s["say"])})
        p = 0.0 if i == len(scenes) - 1 else s.get("pause", pause)
        parts += [a, np.zeros(int(sr * p), dtype=np.float32)]; t += len(a) / sr + p
    raw = out_wav.replace(".wav", "_raw.wav")
    sf.write(raw, np.concatenate(parts), sr)
    af = (f"rubberband=tempo={tempo}:formant=preserved:pitchq=quality:window=short," if abs(tempo - 1) > 1e-3 else "") + MASTER
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", af, "-ar", "48000", "-ac", "1", out_wav], check=True)
    if abs(tempo - 1) > 1e-3:
        for seg in timing: seg["start"] /= tempo; seg["end"] /= tempo
    return timing


# ---------------------------------------------------------------- other engines (Qwen3-TTS, Chatterbox, Gemini)
# story.json: "tts": {"engine": "qwen-design", "ref": "assets/voice/barli.wav", ...}  (see ber30/voicelab.py for engines)
# Heavy engines can't run in cloud sessions (Hugging Face is blocked): the voice bot (.github/workflows/voice.yml)
# renders each scene into stories/<dir>/voice/ on push; the build reuses those clips while the scene's text is unchanged.
import hashlib

# Bärli's voice (Gabriel's pick, 14 Dec 2026, after 3 rounds in the voice lab): Gemini "en-us-podcaster-5", clear + brisk.
STYLE_BARLI = ("A friendly Berlin local hosting a top Instagram reel for people from all over the world, many of them still learning English. "
    "Brisk, upbeat pace like a confident creator who knows the viewer might scroll away, but every word crisp and clear. "
    "Warm, a smile in the voice, punchy on the hook and on number one, no long gaps between sentences. Never like a news announcer. "
    "German place names in German, everything else in clear standard English.")
PRESETS = {"barli": {"engine": "gemini", "model": "gemini-3.8-flash-tts", "voice": "en-us-podcaster-5", "style": STYLE_BARLI}}

def tts_of(story):
    t = story.get("tts")
    if isinstance(t, str): t = {"preset": t}
    if t and "preset" in t: t = dict(PRESETS[t["preset"]], **{k: v for k, v in t.items() if k != "preset"})
    return t

def clip_key(tts, scene):
    keep = {k: scene.get(k) for k in ("say", "say_tts", "style", "instruct") if scene.get(k)}
    return hashlib.sha1(json.dumps([tts, keep], sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:10]

def clip_paths(story_dir, story):
    tts = tts_of(story)
    return [os.path.join(story_dir, "voice", f"scene_{i}_{clip_key(tts, s)}.flac") for i, s in enumerate(story["scenes"])]

def render_missing(story_dir, story, scenes_idx=None):
    """Render the clips that are missing (where the engine can run: the voice bot, or here for Gemini with a key)."""
    from . import voicelab
    paths = clip_paths(story_dir, story); tts = dict(tts_of(story))
    todo = [i for i, p in enumerate(paths) if not os.path.exists(p)] if scenes_idx is None else scenes_idx
    if not todo: return []
    if tts["engine"] == "gemini" and tts.get("whole", True): todo = list(range(len(paths)))   # one continuous take
    tts.setdefault("id", os.path.basename(story_dir))
    clips = voicelab.ENGINES[tts["engine"]](tts, [story["scenes"][i] for i in todo], story.get("german", []))
    os.makedirs(os.path.join(story_dir, "voice"), exist_ok=True)
    keep = set(paths)
    for f in os.listdir(os.path.join(story_dir, "voice")):          # drop clips of old texts
        if f.startswith("scene_") and os.path.join(story_dir, "voice", f) not in keep: os.remove(os.path.join(story_dir, "voice", f))
    for i, (a, sr) in zip(todo, clips): sf.write(paths[i], a, sr)
    return todo

def narrate(story, story_dir, out_wav):
    """The build's entry point: Kokoro locally, or the cached clips of another engine."""
    scenes, pause = story["scenes"], story.get("pause", 0.2)
    tts = tts_of(story)
    if not tts or tts.get("engine") == "kokoro":
        tts = tts or {}
        return synth(scenes, out_wav, voice=tts.get("voice", story.get("voice", "am_michael")),
                     speed=tts.get("speed", story.get("speed", 1.12)), pause=pause, german=story.get("german", []))
    paths = clip_paths(story_dir, story)
    missing = [i for i, p in enumerate(paths) if not os.path.exists(p)]
    if missing and tts["engine"] == "gemini" and os.environ.get("GEMINI_API_KEY"):
        render_missing(story_dir, story); missing = []
    if missing:
        msg = (f"   ! VOICE: {tts['engine']} narration not rendered yet for scene(s) {', '.join(str(i + 1) for i in missing)}. "
               "Set GEMINI_API_KEY, or push story.json so the voice bot renders it (~3 min), git pull, build again.")
        if not story.get("voice_fallback", True): raise SystemExit(msg)
        print(msg + " Falling back to Kokoro for now: do NOT deliver this build.")
        return synth(scenes, out_wav, voice=story.get("voice", "am_michael"), speed=story.get("speed", 1.12), pause=pause, german=story.get("german", []))
    return assemble([sf.read(p, dtype="float32") for p in paths], scenes, out_wav, pause, tempo=tts.get("tempo", 1.0),
                    max_gap=tts.get("max_gap", 0.3 if tts["engine"] == "gemini" else None))


def bot(days=4):
    """Voice bot (GitHub Actions): render missing clips for recent stories that use a non-Kokoro engine."""
    import datetime, glob
    from .common import ROOT
    cutoff = (datetime.date.today() - datetime.timedelta(days=days)).isoformat()
    for p in sorted(glob.glob(os.path.join(ROOT, "stories", "*", "story.json"))):
        d = os.path.dirname(p)
        if os.path.basename(d)[:10] < cutoff: continue
        story = json.load(open(p)); tts = tts_of(story)
        if not tts or tts.get("engine") == "kokoro": continue
        try:
            done = render_missing(d, story)
            if done: print(f"voice: {os.path.basename(d)} scenes {[i + 1 for i in done]} ({tts['engine']})", flush=True)
        except Exception as e:
            import traceback; traceback.print_exc(); print(f"::warning::voice failed for {os.path.basename(d)}: {e}")

def engines_needed(days=4):
    """Engines the bot must install for the pending stories (printed for the workflow)."""
    import datetime, glob
    from .common import ROOT
    cutoff = (datetime.date.today() - datetime.timedelta(days=days)).isoformat(); need = set()
    for p in sorted(glob.glob(os.path.join(ROOT, "stories", "*", "story.json"))):
        d = os.path.dirname(p)
        if os.path.basename(d)[:10] < cutoff: continue
        story = json.load(open(p)); tts = tts_of(story)
        if tts and tts.get("engine") != "kokoro" and any(not os.path.exists(x) for x in clip_paths(d, story)): need.add(tts["engine"])
    return sorted(need)

if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["bot"]: bot()
    elif sys.argv[1:] == ["needed"]: print(" ".join(engines_needed()))
