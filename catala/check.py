"""Transcribe each take (forced Catalan) and ask which language it sounds like."""
import glob, json
from faster_whisper import WhisperModel
import soundfile as sf, numpy as np
from scipy.signal import resample_poly
def load(f):
    a, sr = sf.read(f, dtype='float32'); return resample_poly(a, 16000, sr).astype(np.float32)
m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=4); out = {}
for f in sorted(glob.glob("catala/*.flac")):
    a = load(f); lang, p, allp = m.detect_language(a)
    segs, _ = m.transcribe(a, language="ca", beam_size=5, word_timestamps=True); segs = list(segs)
    out[f] = {"language": lang, "p": {k: round(v, 3) for k, v in allp[:4]}, "heard": " ".join(s.text.strip() for s in segs),
              "unsure_words": [(w.word, round(w.probability, 2)) for s in segs for w in s.words if w.probability < .6]}
json.dump(out, open("catala/check.json", "w"), indent=1, ensure_ascii=False)
