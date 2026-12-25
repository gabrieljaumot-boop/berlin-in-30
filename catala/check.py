"""Transcribe each take (forced Catalan) and ask which language it sounds like."""
import glob, json
from faster_whisper import WhisperModel
from faster_whisper.audio import decode_audio
m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=4); out = {}
for f in sorted(glob.glob("catala/*.flac")):
    a = decode_audio(f); lang, p, allp = m.detect_language(a)
    segs, _ = m.transcribe(a, language="ca", beam_size=5, word_timestamps=True); segs = list(segs)
    out[f] = {"language": lang, "p": {k: round(v, 3) for k, v in allp[:4]}, "heard": " ".join(s.text.strip() for s in segs),
              "unsure_words": [(w.word, round(w.probability, 2)) for s in segs for w in s.words if w.probability < .6]}
json.dump(out, open("catala/check.json", "w"), indent=1, ensure_ascii=False)
