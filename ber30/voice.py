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

def assemble(clips, scenes, out_wav, pause=0.2):
    """Per-scene clips [(audio, sr)] -> one mastered narration + timing. Trims silence, keeps scene pauses."""
    sr = 24000; parts = []; t = 0.0; timing = []
    for i, ((a, csr), s) in enumerate(zip(clips, scenes)):
        a = np.asarray(a, dtype=np.float32)
        if csr != sr:
            from scipy.signal import resample_poly
            from math import gcd
            g = gcd(sr, csr); a = resample_poly(a, sr // g, csr // g).astype(np.float32)
        idx = np.where(np.abs(a) > 0.008)[0]
        if len(idx): a = a[max(idx[0] - 240, 0):idx[-1] + 1200]
        timing.append({"start": t, "end": t + len(a) / sr, "show": s.get("show", s["say"])})
        p = 0.0 if i == len(scenes) - 1 else s.get("pause", pause)
        parts += [a, np.zeros(int(sr * p), dtype=np.float32)]; t += len(a) / sr + p
    raw = out_wav.replace(".wav", "_raw.wav")
    sf.write(raw, np.concatenate(parts), sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", MASTER, "-ar", "48000", "-ac", "1", out_wav], check=True)
    return timing
