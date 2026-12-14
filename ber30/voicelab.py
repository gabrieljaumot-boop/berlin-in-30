"""Voice lab: render the same story narration with several TTS engines/settings, side by side, and score them.

Runs where the models can be downloaded (GitHub Actions, `.github/workflows/voice.yml`; Hugging Face is blocked
in cloud sessions). Each variant is rendered scene by scene, assembled with the same pauses and mastering as the
real build (voice.assemble), and written as MP3 + per-scene WAVs, so the winning take can be dropped into a build.

    python -m ber30.voicelab voicelab/<name>.json [--engine qwen]      # all variants, or only one engine
    python -m ber30.voicelab --score assets/voicelab/<name>            # MOS/WER table for rendered variants

Config (voicelab/<name>.json):
    {"story": "stories/.../story.json", "variants": [
        {"id": "kokoro-michael-1.2", "engine": "kokoro", "voice": "am_michael", "speed": 1.2},
        {"id": "qwen-ryan", "engine": "qwen", "speaker": "Ryan", "instruct": "..."},
        {"id": "qwen-design", "engine": "qwen-design", "design": "<voice description>", "instruct": "..."},
        {"id": "chatterbox-turbo", "engine": "chatterbox-turbo", "ref": "assets/voice/barli_ref.wav"}]}
"""
import json, os, re, sys, time
import numpy as np, soundfile as sf
from .common import ROOT

OUT = os.path.join(ROOT, "assets", "voicelab")
REF_TEXT = ("Hey, it's Bärli! I've lived in Berlin since before the Wall fell, so trust me on this one: "
            "the best Christmas market in town is free, and almost nobody knows about it.")


def say_text(scene, plain=False):
    """Narration as a TTS engine should read it: numbers are already words; turn list colons into commas."""
    t = scene["say"]
    if plain: t = t.replace("…", "...")
    return t


# ---------------------------------------------------------------- engines (each returns list of (audio, sr))
def eng_kokoro(v, scenes, german):
    from . import voice as V, german as de
    k = V.kokoro(); out = []
    for s in scenes:
        ph = de.phonemes(s["say"], german)
        a, sr = (k.create(ph, voice=v.get("voice", "am_michael"), speed=v.get("speed", 1.2), lang="en-us", is_phonemes=True) if ph
                 else k.create(s["say"], voice=v.get("voice", "am_michael"), speed=v.get("speed", 1.2), lang="en-us"))
        out.append((np.asarray(a, np.float32), sr))
    return out


_qwen = {}
def _qwen_model(kind, size="1.7B"):
    import torch
    from qwen_tts import Qwen3TTSModel
    key = f"Qwen/Qwen3-TTS-12Hz-{size}-{kind}"
    if key not in _qwen:
        torch.set_num_threads(os.cpu_count() or 4)
        _qwen[key] = Qwen3TTSModel.from_pretrained(key, device_map="cpu", dtype=torch.float32)
    return _qwen[key]

def _gen_kw(v):
    return {k: v[k] for k in ("temperature", "top_p", "top_k", "repetition_penalty") if k in v}

def eng_qwen(v, scenes, german):
    """Qwen3-TTS CustomVoice: built-in speaker (Ryan, Aiden) + a natural-language delivery instruction."""
    m = _qwen_model("CustomVoice", v.get("size", "1.7B")); out = []
    for s in scenes:
        wavs, sr = m.generate_custom_voice(text=say_text(s), language=v.get("language", "English"), speaker=v["speaker"],
                                           instruct=s.get("instruct", v.get("instruct", "")), **_gen_kw(v))
        out.append((np.asarray(wavs[0], np.float32), sr))
    return out

def qwen_reference(v, path):
    """Design a voice once from a text description (VoiceDesign) and keep the clip as the reusable reference."""
    if os.path.exists(path): a, sr = sf.read(path, dtype="float32"); return a, sr
    m = _qwen_model("VoiceDesign")
    wavs, sr = m.generate_voice_design(text=v.get("ref_text", REF_TEXT), language="English", instruct=v["design"], **_gen_kw(v))
    os.makedirs(os.path.dirname(path), exist_ok=True); sf.write(path, wavs[0], sr)
    return np.asarray(wavs[0], np.float32), sr

def eng_qwen_design(v, scenes, german):
    """VoiceDesign -> reference clip -> Base model voice clone: one consistent, made-to-measure Bärli voice."""
    ref = v.get("ref") or os.path.join(OUT, "_refs", v["id"] + ".wav")
    ra, rsr = qwen_reference(v, os.path.join(ROOT, ref) if not os.path.isabs(ref) else ref)
    m = _qwen_model("Base", v.get("size", "1.7B"))
    prompt = m.create_voice_clone_prompt(ref_audio=(ra, rsr), ref_text=v.get("ref_text", REF_TEXT))
    out = []
    for s in scenes:
        wavs, sr = m.generate_voice_clone(text=say_text(s), language=v.get("language", "English"), voice_clone_prompt=prompt, **_gen_kw(v))
        out.append((np.asarray(wavs[0], np.float32), sr))
    return out

_cb = {}
def eng_chatterbox(v, scenes, german):
    """Chatterbox (Resemble AI, MIT). turbo: fast, paralinguistic tags ([chuckle]); multilingual: exaggeration knob."""
    import torch
    torch.set_num_threads(os.cpu_count() or 4)
    kind = v["engine"]
    if kind not in _cb:
        if kind == "chatterbox-turbo":
            from chatterbox.tts_turbo import ChatterboxTurboTTS as C
        else:
            from chatterbox.tts import ChatterboxTTS as C
        _cb[kind] = C.from_pretrained(device="cpu")
    m = _cb[kind]; ref = v.get("ref")
    if ref and not os.path.isabs(ref): ref = os.path.join(ROOT, ref)
    out = []
    for i, s in enumerate(scenes):
        kw = dict(audio_prompt_path=ref) if (ref and i == 0) else {}
        if kind != "chatterbox-turbo":
            kw.update(exaggeration=v.get("exaggeration", 0.6), cfg_weight=v.get("cfg_weight", 0.4))
        if "temperature" in v: kw["temperature"] = v["temperature"]
        wav = m.generate(s.get("say_cb", say_text(s)), **kw)
        out.append((wav.squeeze(0).cpu().numpy().astype(np.float32), m.sr))
    return out

def gemini_tts(text, voice="Puck", style="", model="gemini-3.8-flash-tts", key=None):
    """One Gemini TTS call (Interactions API) -> (audio float32, sr). Needs GEMINI_API_KEY."""
    import base64, io, urllib.request
    key = key or os.environ["GEMINI_API_KEY"]
    item = {"type": "text", "text": text}
    if style: item["annotations"] = [{"type": "speech_metadata", "style": style}]
    body = {"model": model, "input": [{"type": "user_input", "content": [item]}], "response_format": {"type": "audio"},
            "generation_config": {"speech_config": [{"voice": voice}]}}
    for attempt in range(5):
        try:
            req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions", json.dumps(body).encode(),
                                         {"Content-Type": "application/json", "x-goog-api-key": key})
            r = json.load(urllib.request.urlopen(req, timeout=120)); break
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:300]
            if e.code in (429, 500, 503) and attempt < 4 and "per day" not in msg: print("   retry", e.code, msg[:120]); time.sleep(15 * (attempt + 1)); continue
            raise RuntimeError(f"Gemini {e.code}: {msg}")
    data = [c["data"] for st in r.get("steps", []) for c in st.get("content", []) if c.get("type") == "audio"]
    if not data and "output_audio" in r: data = [r["output_audio"]["data"]]
    a, sr = sf.read(io.BytesIO(base64.b64decode(data[-1])), dtype="float32")
    return a, sr

def split_on_pauses(a, sr, texts):
    """Cut one continuous take into len(texts) clips at the pauses that best match where each text should end
    (by word count). Dynamic programming over silent gaps; returns clips or raises if the take has too few pauses."""
    n = len(texts)
    if n == 1: return [a]
    hop = int(sr * 0.01); fr = np.abs(a[: len(a) // hop * hop]).reshape(-1, hop).max(1)
    quiet = fr < max(fr.max() * 0.02, 1e-3)
    gaps, i = [], 0                                     # (start, end) in frames of silent runs >= 0.18 s
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]: j += 1
            if j - i >= 18 and i > 0 and j < len(quiet): gaps.append((i, j))
            i = j
        else: i += 1
    if len(gaps) < n - 1: raise RuntimeError(f"take has {len(gaps)} pauses, needs {n - 1}")
    words = np.array([max(len(t.split()), 1) for t in texts], float); cum = np.cumsum(words)[:-1] / words.sum()
    speech = np.where(~quiet)[0]; t0, t1 = speech[0], speech[-1]
    exp = t0 + cum * (t1 - t0); mid = np.array([(g0 + g1) / 2 for g0, g1 in gaps]); ln = np.array([g1 - g0 for g0, g1 in gaps], float)
    sig = (t1 - t0) * 0.08
    cost = lambda k, g: ((mid[g] - exp[k]) / sig) ** 2 - 2.0 * np.log(ln[g] / 18)
    G = len(gaps); INF = 1e18
    D = np.full((n - 1, G), INF); B = np.zeros((n - 1, G), int)
    for g in range(G): D[0, g] = cost(0, g)
    for k in range(1, n - 1):
        best, arg = INF, -1
        for g in range(G):
            if g > 0 and D[k - 1, g - 1] < best: best, arg = D[k - 1, g - 1], g - 1
            if arg >= 0: D[k, g] = best + cost(k, g); B[k, g] = arg
    g = int(np.argmin(D[n - 2])); pick = [g]
    for k in range(n - 2, 0, -1): g = B[k, g]; pick.append(g)
    cuts = [int(mid[g] * hop) for g in reversed(pick)]
    return [a[x:y] for x, y in zip([0] + cuts, cuts + [len(a)])]

def _gaps(a, sr, min_s=0.12):
    hop = int(sr * 0.01); fr = np.abs(a[: len(a) // hop * hop]).reshape(-1, hop).max(1)
    quiet = fr < max(fr.max() * 0.02, 1e-3); out, i = [], 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]: j += 1
            if j - i >= min_s * 100 and i > 0 and j < len(quiet): out.append(((i + j) / 2 * hop, (j - i) * hop))
            i = j
        else: i += 1
    return out                                               # [(mid sample, length samples)]

def align_split(a, sr, scenes, german):
    """Cut one continuous take into scenes: render the same script with Kokoro (known scene boundaries), align the two
    takes with DTW on MFCCs, map each boundary across, snap it to the nearest pause. No speech recogniser needed."""
    import librosa
    ref = eng_kokoro({"voice": "am_michael", "speed": 1.1}, scenes, german)
    R, bounds, t = [], [], 0
    for i, (c, csr) in enumerate(ref):
        c = librosa.resample(np.asarray(c, np.float32), orig_sr=csr, target_sr=16000)
        idx = np.where(np.abs(c) > 0.008)[0]; c = c[idx[0]:idx[-1] + 1] if len(idx) else c
        R.append(c); t += len(c)
        if i < len(ref) - 1: R.append(np.zeros(4800, np.float32)); bounds.append(t + 2400); t += 4800
    r = np.concatenate(R); y = librosa.resample(np.asarray(a, np.float32), orig_sr=sr, target_sr=16000)
    def feat(x):
        m = librosa.feature.mfcc(y=x, sr=16000, n_mfcc=20, hop_length=160, n_fft=512)[1:]
        return (m - m.mean(1, keepdims=True)) / (m.std(1, keepdims=True) + 1e-6)
    _, wp = librosa.sequence.dtw(X=feat(r), Y=feat(y), metric="cosine")
    wp = wp[::-1]
    gaps = _gaps(a, sr); cuts = []
    for b in bounds:
        fb = b // 160; ty = wp[wp[:, 0] == fb, 1]
        tt = (ty.mean() if len(ty) else wp[np.argmin(np.abs(wp[:, 0] - fb)), 1]) * 160 / 16000 * sr
        near = [(abs(m - tt) - 0.5 * ln, m) for m, ln in gaps if abs(m - tt) < 0.6 * sr and (not cuts or m > cuts[-1])]
        cuts.append(int(min(near)[1]) if near else int(tt))
    return [a[x:y_] for x, y_ in zip([0] + cuts, cuts + [len(a)])]

def eng_gemini(v, scenes, german):
    """Google Gemini TTS: 30 voices, natural-language style, inline tags like <short pause>, <laugh>. Native German words.
    whole=True (default): the whole script in ONE request (continuous, natural flow; 1 request per reel, the free tier
    allows ~10 a day) with <long pause> between scenes, then cut back into scenes at those pauses."""
    texts = [s.get("say_tts", say_text(s)) for s in scenes]
    model = v.get("model", "gemini-3.8-flash-tts")
    if v.get("whole", True) and len(scenes) > 1:
        try:
            a, sr = gemini_tts(" <long pause> ".join(texts), v.get("voice", "Puck"), v.get("style", ""), model)
        except RuntimeError as e:          # free tier: 10 takes/day per model -> same voice on Flash-Lite
            if "per day" not in str(e) or "lite" in model: raise
            print("   ! Gemini daily limit reached: using gemini-3.8-flash-lite-tts for this take")
            a, sr = gemini_tts(" <long pause> ".join(texts), v.get("voice", "Puck"), v.get("style", ""), "gemini-3.8-flash-lite-tts")
        time.sleep(v.get("sleep", 0))
        if v.get("keep_take", True):
            os.makedirs(os.path.join(OUT, "_takes"), exist_ok=True); sf.write(os.path.join(OUT, "_takes", v["id"] + ".flac"), a, sr)
        return [(c, sr) for c in align_split(a, sr, scenes, german)]
    out = []
    for s, t in zip(scenes, texts):
        out.append(gemini_tts(t, v.get("voice", "Puck"), s.get("style", v.get("style", "")), model))
        time.sleep(v.get("sleep", 1))
    return out

ENGINES = {"gemini": eng_gemini, "kokoro": eng_kokoro, "qwen": eng_qwen, "qwen-design": eng_qwen_design,
           "chatterbox-turbo": eng_chatterbox, "chatterbox": eng_chatterbox}


# ---------------------------------------------------------------- run + score
def run(cfg_path, only=None):
    from . import voice as V
    cfg = json.load(open(cfg_path)); name = os.path.splitext(os.path.basename(cfg_path))[0]
    story = json.load(open(os.path.join(ROOT, cfg["story"])))
    scenes = story["scenes"]; german = story.get("german", [])
    d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True)
    for v in cfg["variants"]:
        if only and v["engine"] != only: continue
        if os.path.exists(os.path.join(d, v["id"] + ".mp3")) and not v.get("redo"): print("skip (done):", v["id"]); continue
        print(f"== {v['id']} ({v['engine']})", flush=True); t0 = time.time()
        try:
            clips = ENGINES[v["engine"]](v, [dict(s, **v.get("scene_overrides", {}).get(str(i), {})) for i, s in enumerate(scenes)], german)
        except Exception as e:
            import traceback; traceback.print_exc(); print(f"::warning::{v['id']} failed: {e}"); continue
        dt = time.time() - t0
        sd = os.path.join(d, v["id"]); os.makedirs(sd, exist_ok=True)
        for i, (a, sr) in enumerate(clips): sf.write(os.path.join(sd, f"scene_{i}.flac"), a, sr)
        wav = os.path.join(d, v["id"] + ".wav")
        timing = V.assemble(clips, scenes, wav, pause=v.get("pause", story.get("pause", 0.2)), tempo=v.get("tempo", 1.0))
        os.system(f"ffmpeg -y -loglevel error -i '{wav}' -c:a libmp3lame -b:a 160k '{wav[:-4]}.mp3'")
        for f in (wav, wav[:-4] + "_raw.wav"):
            if os.path.exists(f): os.remove(f)
        json.dump({"variant": v, "synth_seconds": round(dt, 1), "length": round(timing[-1]["end"], 2), "timing": timing},
                  open(os.path.join(sd, "meta.json"), "w"), indent=1)
        print(f"   {timing[-1]['end']:.1f}s audio in {dt:.0f}s", flush=True)


def score(d):
    """Predicted naturalness (UTMOS22, 1-5) + intelligibility (Whisper WER) + pacing for every rendered variant."""
    import torch, librosa
    from faster_whisper import WhisperModel
    utmos = None
    for tag in ("v1.2.0", "main"):
        try: utmos = torch.hub.load(f"tarepan/SpeechMOS:{tag}", "utmos22_strong", trust_repo=True); break
        except Exception as e: print("::warning::UTMOS", tag, e)
    asr = WhisperModel("small.en", device="cpu", compute_type="int8")
    rows = []
    for v in sorted(os.listdir(d)):
        md = os.path.join(d, v, "meta.json")
        if not os.path.exists(md): continue
        meta = json.load(open(md)); moss, ref, hyp = [], [], []
        for i, seg in enumerate(meta["timing"]):
            a, sr = librosa.load(os.path.join(d, v, f"scene_{i}.flac"), sr=16000)
            if utmos is not None:
                with torch.no_grad(): moss.append(float(utmos(torch.from_numpy(a).unsqueeze(0), 16000)))
            segs, _ = asr.transcribe(a, language="en", beam_size=1)
            hyp.append(" ".join(s.text for s in segs)); ref.append(seg["show"])
        a, sr = librosa.load(os.path.join(d, v + ".mp3"), sr=16000)
        f0, vf, _ = librosa.pyin(a, fmin=60, fmax=400, sr=sr, frame_length=1024)
        f0 = f0[vf & ~np.isnan(f0)]; st = 12 * np.log2(f0 / np.median(f0)) if len(f0) else np.zeros(1)
        words = sum(len(r.split()) for r in ref)
        rows.append({"id": v, "mos": round(float(np.mean(moss)), 2) if moss else 0, "wer": round(wer(" ".join(ref), " ".join(hyp)), 3),
                     "pitch_range_st": round(float(np.percentile(st, 95) - np.percentile(st, 5)), 1),
                     "words_per_s": round(words / meta["length"], 2), "length": meta["length"], "synth_s": meta["synth_seconds"],
                     "heard": " | ".join(hyp)})
        print(rows[-1], flush=True)
    rows.sort(key=lambda r: -r["mos"])
    json.dump(rows, open(os.path.join(d, "scores.json"), "w"), indent=1)
    with open(os.path.join(d, "SCORES.md"), "w") as f:
        f.write("| variant | MOS (UTMOS, 1-5) | WER | pitch range (st) | words/s | length s | synth s |\n|---|---|---|---|---|---|---|\n")
        for r in rows: f.write(f"| {r['id']} | {r['mos']} | {r['wer']} | {r['pitch_range_st']} | {r['words_per_s']} | {r['length']} | {r['synth_s']} |\n")
    return rows


def _norm(t):
    return re.sub(r"[^a-z0-9äöüß ]+", " ", t.lower().replace("-", " ")).split()

def wer(ref, hyp):
    r, h = _norm(ref), _norm(hyp)
    D = np.arange(len(h) + 1)
    for i in range(1, len(r) + 1):
        prev, D[0] = D.copy(), i
        for j in range(1, len(h) + 1):
            D[j] = min(prev[j] + 1, D[j - 1] + 1, prev[j - 1] + (r[i - 1] != h[j - 1]))
    return D[len(h)] / max(len(r), 1)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--score": score(a[1])
    else: run(a[0], a[a.index("--engine") + 1] if "--engine" in a else None)
