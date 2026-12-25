"""Phoneme recogniser: which sounds are really spoken (schwa, open e/o, voiced z, ʎ)?"""
import glob, json, torch, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from huggingface_hub import hf_hub_download
from transformers import Wav2Vec2ForCTC, Wav2Vec2FeatureExtractor
N = "facebook/wav2vec2-lv-60-espeak-cv-ft"
m = Wav2Vec2ForCTC.from_pretrained(N).eval(); fe = Wav2Vec2FeatureExtractor.from_pretrained(N)
vocab = {i: t for t, i in json.load(open(hf_hub_download(N, "vocab.json"))).items()}; out = {}
for f in sorted(glob.glob("catala/*.flac")):
    a, sr = sf.read(f, dtype="float32"); a = resample_poly(a, 16000, sr).astype(np.float32)
    with torch.no_grad(): ids = m(fe(a, sampling_rate=16000, return_tensors="pt").input_values).logits[0].argmax(-1).tolist()
    s = [vocab[i] for k, i in enumerate(ids) if (k == 0 or i != ids[k - 1])]
    out[f] = " ".join(x for x in s if x not in ("<pad>", "<s>", "</s>"))
json.dump(out, open("catala/phones.json", "w"), indent=1, ensure_ascii=False)
