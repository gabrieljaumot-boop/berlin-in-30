"""Synthesized sound effects (no samples, royalty-free) placed on visual beats."""
import numpy as np, soundfile as sf
from scipy.signal import butter, lfilter

SR = 48000
def _lp(x, f): return lfilter(*butter(2, f / (SR / 2)), x)
def _hp(x, f): return lfilter(*butter(2, f / (SR / 2), "high"), x)
def _t(d): return np.arange(int(d * SR)) / SR

def pop():
    t = _t(0.12); f = 900 * np.exp(-t * 18) + 300
    return 0.6 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 35)

def clack():
    """Signature tile 'clack' on scene changes: knock + short ceramic click."""
    t = _t(0.18); knock = np.sin(2 * np.pi * (220 * np.exp(-t * 20) + 140) * t) * np.exp(-t * 30)
    click = _hp(np.random.default_rng(5).normal(0, 1, len(t)), 2500) * np.exp(-t * 90)
    return 0.55 * knock + 0.35 * click

def tick():
    t = _t(0.03); return 0.25 * np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 120)

def thud():
    t = _t(0.35); f = 120 * np.exp(-t * 10) + 45
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    noise = _lp(np.random.default_rng(1).normal(0, 1, len(t)), 1200) * np.exp(-t * 30)
    return 0.9 * body + 0.3 * noise

def cash():
    """'cha-ching': quick noise burst + two bright bell tones."""
    t = _t(0.9); out = np.zeros(len(t))
    n = _hp(np.random.default_rng(2).normal(0, 1, int(0.08 * SR)), 3000) * np.exp(-_t(0.08) * 40)
    out[:len(n)] += 0.35 * n
    for start, f in ((0.07, 2093), (0.16, 2637)):
        i = int(start * SR); tt = t[: len(t) - i]
        bell = sum(np.sin(2 * np.pi * f * h * tt) / h for h in (1, 2.01, 3.03)) * np.exp(-tt * 6)
        out[i:] += 0.28 * bell
    return out

def boing():
    t = _t(0.4); f = 220 + 160 * np.sin(2 * np.pi * 6 * t) * np.exp(-t * 4)
    return 0.4 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6)

def riser(d=0.6):
    t = _t(d); n = np.random.default_rng(3).normal(0, 1, len(t))
    return 0.25 * _hp(n, 1500) * (t / d) ** 2

def whoosh(d=0.26):
    """Soft air whoosh for the punch transition (replaces the tile clack, Gabriel 14 Dec 2026)."""
    t = _t(d); n = np.random.default_rng(7).normal(0, 1, len(t))
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    return 0.22 * _lp(_hp(n, 700), 5000) * env

def jingle():
    """Sonic logo: three bright mallet notes ("B-C-N") + a low tile knock ("in 30")."""
    out = np.zeros(int(0.95 * SR))
    for k, f in enumerate((784.0, 988.0, 1175.0)):          # G5 B5 D6
        t = _t(0.5); n = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) + 0.12 * np.sin(2 * np.pi * 3.01 * f * t)) * np.exp(-t * 9)
        i = int(k * 0.13 * SR); out[i:i + len(n)] += 0.38 * n
    t = _t(0.35); knock = np.sin(2 * np.pi * (180 * np.exp(-t * 18) + 110) * t) * np.exp(-t * 16)
    i = int(0.46 * SR); out[i:i + len(knock)] += 0.6 * knock
    return out

# ---- the city's own sounds (1 Jan 2027): one-shot and board reels
def doors():
    """Train doors about to close: three falling notes, a bit of platform echo."""
    out = np.zeros(int(1.1 * SR))
    for k, f in enumerate((880.0, 698.5, 587.3)):
        t = _t(0.34); n = (np.sin(2 * np.pi * f * t) + .28 * np.sin(4 * np.pi * f * t) + .1 * np.sin(6 * np.pi * f * t)) * np.minimum(1, t * 90) * np.exp(-t * 5)
        for d, a in ((0, .34), (.09, .1), (.17, .05)): i = int((k * .2 + d) * SR); out[i:i + len(n)] += a * n
    return out

def rail(d=1.9):
    """A train running through: low rumble and the double knock of the rail joints."""
    t = _t(d); r = np.random.default_rng(11).normal(0, 1, len(t)); out = .5 * _lp(r, 190) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .7
    for b in np.arange(.12, d - .3, .46):
        for q in (0, .11): i = int((b + q) * SR); k = _t(.07); out[i:i + len(k)] += .30 * np.sin(2 * np.pi * 150 * k) * np.exp(-k * 60) * np.sin(np.pi * b / d)
    return out

def brake():
    """Short squeal and a bump."""
    t = _t(.55); f = 2300 - 500 * t / .55; q = .07 * np.sin(2 * np.pi * np.cumsum(f) / SR + 2 * np.sin(2 * np.pi * 31 * t)) * np.sin(np.pi * t / .55); b = .6 * thud(); i = int(.42 * SR); out = np.zeros(i + len(b)); out[:len(q)] += q; out[i:] += b; return out

def relay():
    """The display at the stop changes its text: a few dry clicks."""
    out = np.zeros(int(.16 * SR))
    for k, a in ((0, .3), (.03, .2), (.055, .26), (.1, .14)): t = _t(.02); n = _hp(np.random.default_rng(int(k * 999)).normal(0, 1, len(t)), 2000) * np.exp(-t * 260); i = int(k * SR); out[i:i + len(n)] += a * n
    return out

SOUNDS = {"doors": doors, "rail": rail, "brake": brake, "relay": relay, "jingle": jingle, "clack": clack, "pop": pop, "tick": tick, "thud": thud, "cash": cash, "boing": boing, "riser": riser, "whoosh": whoosh}

def events_for(story, starts, ends):
    """Derive sound events from the story's scenes and templates."""
    ev = []
    if story.get("one_shot") or story.get("board"): from . import oneshot; return oneshot.events(story, starts, ends)
    if story.get("teaser"): ev.append((starts[story["teaser"].get("from", 1)], "boing"))
    for k, sc in enumerate(story["scenes"]):
        s, e = starts[k], ends[k]; dur = e - s; v = sc["visual"]; typ = v["type"]
        ev.append((s + (0.02 if k == 0 else 0.12), "pop"))
        if k > 0:
            if story.get("transition") == "tiles": ev += [(s + 0.0, "clack"), (s + 0.12, "clack")]
            elif story.get("transition") != "cut": ev.append((s - 0.1, "whoosh"))
        if sc.get("toon"):                                     # illustrated scene: the drawing's own sounds
            from . import cartoon
            ev += [(s + max(0, q), n) for q, n in cartoon.events(sc["toon"], dur, k == 0) if n in SOUNDS]
        val = str(v.get("value", "")) + str(v.get("title", ""))
        if "€" in val or sc.get("emotion") == "euro": ev.append((s + 0.35, "cash"))
        if typ == "number" and "count" in v and k > 0:
            for j in range(10): ev.append((s + v["count"].get("at", 0.3) + j * 0.09, "tick"))
        if v.get("after"): ev += [(s + v["after"]["at"] - 0.5, "riser"), (s + v["after"]["at"], "pop")]
        if typ == "headline" and v.get("stamp"): ev.append((s + v.get("stamp_at", min(2.0, dur * 0.45)) + 0.2, "thud"))
        if typ == "question" and v.get("big"): ev.append((s + v.get("big_at", min(1.5, dur * 0.6)), "thud"))
        if typ == "versus": ev += [(s + 0.4, "pop"), (s + 0.4 + min(1.2, dur * 0.25), "pop"), (s + v.get("change_at", min(2.2, dur * 0.55)), "thud")]
        if typ == "list":
            n = len(v["items"][:4])
            for j in range(n): ev.append((s + 0.5 + j * max(0.6, (dur - 1.5) / n), "pop"))
        if typ == "bars":
            n = len(v["bars"])
            for j, b in enumerate(v["bars"]): ev.append((s + b.get("at", 1.2 + j * max(0.8, (dur - 2.0) / max(1, n))), "pop"))
        if typ == "hook": ev += [(s + 0.02, "thud")] + [(s + 0.12 * j, "pop") for j in range(1, len(v["lines"][:4]))]
        if typ == "myth": ev.append((s + v.get("verdict_at", min(1.8, dur * 0.55)), "thud"))
        if typ == "rank": ev += [(s + 0.05, "thud")]
        mp = v if typ == "citymap" else sc.get("map")
        if mp:
            from . import bigmap; from .render import map_t0
            t0 = map_t0(sc); ev += [(s + t0 + q + 0.3, "pop") for q in bigmap.pin_times(mp, dur - t0, k == 0 and not t0)]
        if typ == "map": ev += [(s + 0.25 + j * (dur * 0.55) / max(1, len(v.get("pins", []))), "pop") for j in range(len(v.get("pins", [])))]
        if typ == "guess":
            cd = sc.get("pause", 2.0); t_cd = dur - cd; t_rev = dur - 0.55
            ev += [(s + t_cd + j * (t_rev - t_cd) / 3, "tick") for j in range(3)] + [(s + t_rev, "cash"), (s + t_rev + 0.02, "thud")]
        if typ == "split":
            ev += [(s + v.get("strike_at", min(1.5, dur * 0.38)), "whoosh"), (s + v.get("reveal_at", min(1.9, dur * 0.48)), "cash"), (s + v.get("reveal_at", min(1.9, dur * 0.48)) + 0.02, "thud")]
        if typ == "cta" and v.get("verdict"): ev.append((s + v.get("verdict_at", min(1.0, dur * 0.3)) + 0.2, "thud"))
        if typ == "cta": fa = v.get("follow_at", max(1.6, dur - 1.8)); ev += [(s + fa - 0.2, "jingle"), (s + fa + 0.25, "thud"), (s + fa + 0.27, "clack")]
        if sc.get("then"): ev.append((s + sc["then"]["at"], "boing"))
        if sc.get("rehook"): a_ = sc["rehook"].get("at", 0.08); ev += [(s + a_ - 0.05, "whoosh"), (s + a_ + 0.22, "thud")]
    return sorted(ev)

def make(T, events, path):
    out = np.zeros(int(T * SR) + SR)
    for t0, name in events:
        snd = SOUNDS[name](); i = int(max(0, t0) * SR)
        out[i:i + len(snd)] += snd[: len(out) - i]
    out = out[: int(T * SR)]
    sf.write(path, (out / max(1.0, np.abs(out).max()) * 0.9).astype(np.float32), SR)
    return path
