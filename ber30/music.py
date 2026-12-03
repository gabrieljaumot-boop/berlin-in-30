"""Royalty-free background beat + transition whooshes, synthesized (no samples). Varies by seed."""
import numpy as np, soundfile as sf
from scipy.signal import butter, lfilter

PROGS = [[("A", [0, 3, 7]), ("F", [0, 4, 7]), ("C", [0, 4, 7]), ("G", [0, 4, 7])],
         [("D", [0, 3, 7]), ("A#", [0, 4, 7]), ("F", [0, 4, 7]), ("C", [0, 4, 7])],
         [("E", [0, 3, 7]), ("C", [0, 4, 7]), ("G", [0, 4, 7]), ("D", [0, 4, 7])],
         [("C", [0, 4, 7]), ("G", [0, 4, 7]), ("A", [0, 3, 7]), ("F", [0, 4, 7])]]
NOTE = {"C": 130.81, "C#": 138.59, "D": 146.83, "D#": 155.56, "E": 164.81, "F": 174.61, "F#": 185.0, "G": 196.0, "G#": 207.65, "A": 220.0, "A#": 233.08, "B": 246.94}

def make(T, starts, music_path, fx_path, seed=0, sr=48000):
    rng = np.random.default_rng(seed)
    N = int(T * sr); t = np.arange(N) / sr; bpm = [96, 100, 104, 108][seed % 4]; beat = 60 / bpm
    lp = lambda x, f: lfilter(*butter(2, f / (sr / 2)), x)
    hp = lambda x, f: lfilter(*butter(2, f / (sr / 2), "high"), x)
    mus = np.zeros(N)
    for k in np.arange(0, T, beat):
        i = int(k * sr); n = min(int(0.35 * sr), N - i); tt = np.arange(n) / sr
        mus[i:i + n] += 0.9 * np.sin(2 * np.pi * np.cumsum(50 + 90 * np.exp(-tt * 30)) / sr) * np.exp(-tt * 9)
    noise = hp(rng.normal(0, 1, N), 7000); env = np.zeros(N)
    for k in np.arange(beat / 2, T, beat):
        i = int(k * sr); n = min(int(0.06 * sr), N - i); env[i:i + n] += np.exp(-np.arange(n) / sr * 60)
    mus += 0.12 * noise * env
    prog = PROGS[seed % len(PROGS)]; pad = np.zeros(N); bass = np.zeros(N); bar = beat * 4
    for ci, k in enumerate(np.arange(0, T, bar)):
        root, iv = prog[ci % 4]; f0 = NOTE[root] * (2 if NOTE[root] < 150 else 1)
        i = int(k * sr); n = min(int(bar * sr), N - i); tt = np.arange(n) / sr
        e = np.minimum(1, tt / 0.3) * np.minimum(1, (bar - tt) / 0.2)
        for s in iv:
            f = f0 * 2 ** (s / 12)
            for det in (-0.12, 0.12): pad[i:i + n] += e * (2 * ((f * (1 + det / 100) * tt) % 1) - 1) * 0.06
        fb = f0 / 2 if f0 < 200 else f0 / 4
        for j in range(8):
            a = int(j * beat / 2 * sr); m = min(int(beat / 2 * sr * 0.9), n - a)
            if m <= 0: break
            tb = np.arange(m) / sr
            bass[i + a:i + a + m] += 0.35 * np.tanh(2 * np.sin(2 * np.pi * fb * tb)) * np.exp(-tb * 5) * np.minimum(1, tb / 0.005)
    pad = lp(pad, 1800); bass = lp(bass, 600); pump = np.ones(N)
    for k in np.arange(0, T, beat):
        i = int(k * sr); n = min(int(beat * sr), N - i); pump[i:i + n] = 0.45 + 0.55 * np.minimum(1, np.arange(n) / sr / 0.22)
    mus = lp(mus + (pad + bass) * pump, 12000) * np.minimum(1, t / 0.4) * np.minimum(1, (T - t) / 1.2)
    sf.write(music_path, (mus / (np.abs(mus).max() + 1e-9) * 0.9).astype(np.float32), sr)
    fx = np.zeros(N); wn = rng.normal(0, 1, N)
    for s in starts[1:]:
        c = int(s * sr); n = int(0.45 * sr); i = max(0, c - int(0.3 * sr)); seg = wn[i:i + n]; tt = np.arange(len(seg)) / max(1, len(seg))
        fx[i:i + len(seg)] += 0.35 * (lp(seg, 800) * (1 - tt) + hp(seg, 2500) * tt) * np.sin(np.pi * tt) ** 2
    i = int(0.02 * sr); n = int(0.6 * sr); tt = np.arange(n) / sr
    fx[i:i + n] += 0.8 * np.sin(2 * np.pi * (45 + 60 * np.exp(-tt * 20)) * tt) * np.exp(-tt * 6) + 0.15 * lp(wn[i:i + n], 3000) * np.exp(-tt * 12)
    sf.write(fx_path, (fx / (np.abs(fx).max() + 1e-9) * 0.8).astype(np.float32), sr)
