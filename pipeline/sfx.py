#!/usr/bin/env python3
"""Sound effects layer: synthesized locally (numpy + wave only - no downloads, no credits).

    python3 pipeline/sfx.py list                 # effect names + descriptions
    python3 pipeline/sfx.py build [NAME...]      # (re)synthesize into channel/sfx/*.wav + demo-reel.wav
    python3 pipeline/sfx.py preview NAME         # print stats and the file path to listen to
    python3 pipeline/sfx.py resolve EP           # show the cues of an episode as absolute times

Effects are mono 16-bit 48 kHz (the pipeline's mixing rate), peak-normalised to
-3 dBFS (ambient ones lower). assemble.py mixes them under the voice at
DEFAULT_GAIN_DB (-9 dB -> peaks about -12 dBFS) unless a cue sets gain_db.

CUE FORMATS (both optional; they are merged):
  1. In 02-script.md, a line right after a paragraph's Visual line:
         Sound: punch@0.4, whoosh@word:5 -6dB, bone-crack@40%
     items separated by "," or ";"; each = NAME[@WHEN][ GAINdB]
     WHEN (relative to the start of that paragraph's speech; default 0):
         2.5     seconds after speech start (may be negative: "-0.2")
         40%     40% through the spoken line
         word:9  at the 9th spoken word
  2. episodes/EP/sfx.json  - a list of objects:
         {"para": "p007", "at": "word:4", "name": "bone-crack", "gain_db": -6}
         {"time": 83.2, "name": "ding"}            # absolute seconds in the video
     "at" takes the same values as WHEN above (default 0). gain_db optional.
"""
from __future__ import annotations

import re
import sys
import wave
import zlib
from pathlib import Path

import numpy as np

SR = 48000
LIB_DIR = Path(__file__).resolve().parent.parent / "channel" / "sfx"
DEFAULT_GAIN_DB = -9.0          # applied on top of the library level (-3 dBFS peak)
EFFECTS: dict[str, tuple] = {}  # name -> (function, description, peak_dbfs)


# ---------------------------------------------------------------- DSP helpers
def tt(d):
    return np.arange(int(d * SR)) / SR


def rng_for(name):
    return np.random.default_rng(zlib.crc32(name.encode()))


def expdec(d, tau):
    return np.exp(-tt(d) / tau)


def fft_filter(x, fn):
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    return np.fft.irfft(X * fn(f), n)


def lp(x, fc, order=2):
    return fft_filter(x, lambda f: 1 / np.sqrt(1 + (f / fc) ** (2 * order)))


def hp(x, fc, order=2):
    return fft_filter(x, lambda f: 1 / np.sqrt(1 + (fc / np.maximum(f, 1e-3)) ** (2 * order)))


def bp(x, lo, hi):
    return hp(lp(x, hi), lo)


def sweep_bp(x, fcs, q=0.15):
    """Resonant band-pass with a moving centre frequency (state-variable filter)."""
    low = band = 0.0
    out = np.empty(len(x))
    f = 2 * np.sin(np.pi * np.clip(fcs, 20, SR / 6) / SR)
    for i in range(len(x)):
        low += f[i] * band
        high = x[i] - low - q * band
        band += f[i] * high
        out[i] = band
    return out


def place(buf, snd, at):
    i = int(at * SR)
    if i >= len(buf):
        return
    seg = snd[: len(buf) - i]
    buf[i:i + len(seg)] += seg


def sine_glide(f0, f1, d, tau, curve=6.0):
    t = tt(d)
    f = f1 + (f0 - f1) * np.exp(-curve * t / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / tau)


def ring(freqs, decays, amps, d, rng=None):
    t = tt(d)
    out = np.zeros_like(t)
    for f, dc, a in zip(freqs, decays, amps):
        out += a * np.sin(2 * np.pi * f * t + (rng.uniform(0, 6.28) if rng is not None else 0)) * np.exp(-t / dc)
    return out


def noise(d, rng):
    return rng.standard_normal(int(d * SR))


def reg(name, desc, peak=-3.0):
    def deco(fn):
        EFFECTS[name] = (fn, desc, peak)
        return fn
    return deco


# -------------------------------------------------------------------- effects
@reg("punch", "punch impact: low thud + skin slap")
def punch(r):
    d = 0.5
    x = sine_glide(150, 45, d, 0.07) * 1.0
    x += 0.5 * lp(noise(d, r), 900) * expdec(d, 0.05)
    x += 0.35 * bp(noise(d, r), 1500, 5000) * expdec(d, 0.012)
    return x


@reg("heavy-hit", "heavy hit: deep boom, crunch and rumble tail")
def heavy_hit(r):
    d = 1.4
    x = sine_glide(95, 28, d, 0.22, 5) * 1.2
    x += 0.7 * lp(noise(d, r), 250) * expdec(d, 0.35)
    x += 0.6 * lp(noise(d, r), 2500) * expdec(d, 0.07)
    x += 0.25 * bp(noise(d, r), 2000, 6000) * expdec(d, 0.015)
    return x


@reg("whoosh", "fast whoosh / speed pass")
def whoosh(r):
    d = 0.9
    t = tt(d)
    env = np.sin(np.pi * t / d) ** 2.2
    fc = 250 * (14 ** np.sin(np.pi * t / d * 0.5 + 0.0)) * (1 - 0.35 * t / d)
    return sweep_bp(noise(d, r), fc, 0.25) * env


@reg("swoosh", "soft swoosh for scene transitions (short, rising)")
def swoosh(r):
    d = 0.55
    t = tt(d)
    env = np.sin(np.pi * t / d) ** 1.5
    fc = 600 * (8 ** (t / d))
    return sweep_bp(noise(d, r), fc, 0.35) * env * 0.9


@reg("car-lift", "car lift: body strain groan + metal creaks + settle rattle")
def car_lift(r):
    d = 3.2
    t = tt(d)
    swell = np.clip(t / 2.2, 0, 1) ** 1.3 * np.clip((d - t) / 0.5, 0, 1)
    f0 = 52 + 38 * np.clip(t / 2.2, 0, 1) + 3 * np.sin(2 * np.pi * 7 * t)
    ph = 2 * np.pi * np.cumsum(f0) / SR
    groan = sum(np.sin(k * ph) / k for k in range(1, 7))
    groan = lp(groan, 700) * swell * (1 + 0.25 * np.sin(2 * np.pi * 9 * t))
    x = 0.55 * groan
    # stick-slip metal creaks
    pos = 0.15
    while pos < d - 0.5:
        f = r.uniform(520, 1500)
        c = ring([f, f * 2.01, f * 3.2], [0.07, 0.04, 0.02], [1, 0.4, 0.2], 0.25, r)
        c = c * (0.3 + 0.7 * swell[min(int(pos * SR), len(swell) - 1)] + 0.2)
        place(x, 0.28 * c, pos)
        pos += r.uniform(0.06, 0.32)
    # strain breath + final rattle/settle
    x += 0.12 * bp(noise(d, r), 300, 1800) * swell
    rattle = np.zeros_like(t)
    for k in range(7):
        place(rattle, ring([r.uniform(700, 2400)], [0.03], [1], 0.12, r), 2.6 + k * r.uniform(0.03, 0.09))
    x += 0.3 * rattle * (t > 2.5)
    return x


@reg("clank", "metal clank: ringing metal hit")
def clank(r):
    d = 1.1
    base = r.uniform(0.95, 1.05)
    fr = np.array([523, 1347, 2141, 3290, 4620, 6110]) * base
    x = ring(fr, [0.32, 0.22, 0.16, 0.1, 0.06, 0.04], [1, 0.8, 0.6, 0.45, 0.3, 0.2], d, r)
    x += 0.7 * bp(noise(d, r), 2000, 9000) * expdec(d, 0.01)
    x += 0.5 * sine_glide(110, 70, d, 0.05)
    return x


@reg("metal-thud", "dull metal thud (car dropped, panel hit)")
def metal_thud(r):
    d = 0.8
    x = sine_glide(120, 50, d, 0.09) * 1.0
    x += 0.5 * ring([310, 640, 1180], [0.12, 0.08, 0.05], [1, 0.7, 0.4], d, r)
    x += 0.5 * lp(noise(d, r), 3000) * expdec(d, 0.02)
    return x


@reg("bone-crack", "bone crack / snap: sharp crack, splinter ticks, dull pop")
def bone_crack(r):
    d = 0.7
    x = np.zeros(int(d * SR))
    place(x, hp(noise(0.12, r), 1500) * expdec(0.12, 0.006) * 1.0, 0.0)
    for at in (0.012, 0.03, 0.058, 0.09):
        place(x, hp(noise(0.08, r), 2500) * expdec(0.08, 0.004) * r.uniform(0.3, 0.6), at)
    place(x, sine_glide(330, 110, 0.2, 0.035) * 0.8, 0.0)
    crunch = bp(noise(0.25, r), 200, 2200) * expdec(0.25, 0.06) * (0.6 + 0.4 * np.sin(2 * np.pi * 80 * tt(0.25)))
    place(x, 0.5 * crunch, 0.015)
    return x


@reg("mend", "bone mending / healing: soft rising chime + warm shimmer + fading crackle", -5.0)
def mend(r):
    d = 2.8
    x = np.zeros(int(d * SR))
    notes = [523.25, 659.25, 783.99, 1046.5, 1318.5, 1568.0]
    for i, f in enumerate(notes):
        n = ring([f, f * 2, f * 3.01], [0.9, 0.35, 0.15], [1, 0.25, 0.08], 1.6, r)
        n *= np.minimum(tt(1.6) / 0.01, 1)
        place(x, n * (0.55 + 0.08 * i), 0.1 + i * 0.16)
    t = tt(d)
    shimmer = (np.sin(2 * np.pi * 1046.5 * t) + 0.7 * np.sin(2 * np.pi * 1568 * t + 1)
               + 0.5 * np.sin(2 * np.pi * 2093 * t)) * (0.55 + 0.45 * np.sin(2 * np.pi * 5.5 * t))
    x += 0.12 * shimmer * np.clip(t / 0.8, 0, 1) * np.exp(-np.maximum(t - 0.8, 0) / 0.9)
    # soft warm pad rising
    x += 0.14 * np.sin(2 * np.pi * np.cumsum(220 + 110 * t / d) / SR) * np.clip(t / 0.6, 0, 1) * np.exp(-t / 1.2)
    # crackle: knitting-together ticks, thinning out
    k = 0.0
    while k < 1.8:
        place(x, hp(noise(0.02, r), 3000) * expdec(0.02, 0.003) * r.uniform(0.15, 0.45), k)
        k += r.uniform(0.02, 0.06) * (1 + 1.5 * k)
    return x


@reg("air-rush", "air rush / wind surge", -6.0)
def air_rush(r):
    d = 2.0
    t = tt(d)
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.8
    fc = 500 + 1800 * np.sin(np.pi * t / d)
    return sweep_bp(noise(d, r), fc, 0.6) * env


@reg("crowd-rush", "crowd rush: swelling murmur / gasp of a crowd", -7.0)
def crowd_rush(r):
    d = 2.6
    t = tt(d)
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.6
    x = np.zeros_like(t)
    for _ in range(14):  # a dozen overlapping "voices": formant-filtered noise, syllable-rate modulation
        f1 = r.uniform(350, 900)
        v = bp(noise(d, r), f1, f1 * 1.6) + 0.5 * bp(noise(d, r), r.uniform(1200, 2200), 3000)
        mod = 0.5 + 0.5 * np.sin(2 * np.pi * r.uniform(2.5, 6) * t + r.uniform(0, 6.28))
        x += v * mod
    x += 0.4 * hp(noise(d, r), 3000) * 0.3
    return x * env


@reg("wall-crack", "wall / concrete crack: low boom, splitting crackle")
def wall_crack(r):
    d = 1.8
    x = np.zeros(int(d * SR))
    place(x, sine_glide(80, 38, 1.2, 0.2) * 0.9, 0.0)
    pos = 0.0
    while pos < 1.4:
        c = bp(noise(0.12, r), r.uniform(300, 1200), r.uniform(2500, 6000)) * expdec(0.12, 0.012)
        place(x, c * r.uniform(0.4, 1.0) * (1.2 - pos / 1.6), pos)
        pos += r.uniform(0.015, 0.1) * (1 + pos * 2)
    x += 0.3 * lp(noise(d, r), 400) * expdec(d, 0.4)
    return x


@reg("glass-crack", "glass crack / shatter: bright ticks and ringing shards")
def glass_crack(r):
    d = 1.3
    x = np.zeros(int(d * SR))
    place(x, hp(noise(0.1, r), 3000) * expdec(0.1, 0.006), 0.0)
    for _ in range(22):
        f = r.uniform(2500, 9500)
        place(x, ring([f], [r.uniform(0.02, 0.12)], [1], 0.2, r) * r.uniform(0.15, 0.5), r.uniform(0.0, 0.7) ** 1.5)
    return x


@reg("rubble", "rubble / debris falling: scattered stone clatter over a low rumble")
def rubble(r):
    d = 2.2
    x = np.zeros(int(d * SR))
    pos = 0.0
    while pos < 1.9:
        f = r.uniform(250, 3000)
        c = bp(noise(0.08, r), f, f * 2.2) * expdec(0.08, r.uniform(0.01, 0.03))
        place(x, c * r.uniform(0.3, 1.0) * (1.1 - pos / 2.2), pos)
        pos += r.uniform(0.008, 0.07) * (1 + pos)
    x += 0.35 * lp(noise(d, r), 220) * expdec(d, 0.6) * np.minimum(tt(d) / 0.05, 1)
    return x


@reg("ding", "ding / score: bright two-note bell", -4.0)
def ding(r):
    d = 1.4
    x = np.zeros(int(d * SR))
    for f, at, a in ((987.77, 0.0, 0.8), (1318.5, 0.11, 1.0)):
        n = ring([f, f * 2.76, f * 5.4], [0.7, 0.25, 0.1], [1, 0.2, 0.06], 1.2)
        place(x, n * a * np.minimum(tt(1.2) / 0.003, 1), at)
    return x


@reg("spark", "orange spark / sparkle: glittering high blips and a rising zip", -5.0)
def spark(r):
    d = 1.1
    x = np.zeros(int(d * SR))
    for _ in range(26):
        f = r.uniform(2200, 8500)
        place(x, ring([f, f * 1.5], [r.uniform(0.02, 0.08)] * 2, [1, 0.3], 0.25, r) * r.uniform(0.2, 0.8), r.uniform(0, 0.85) ** 1.3)
    t = tt(d)
    x += 0.15 * np.sin(2 * np.pi * np.cumsum(1200 + 4000 * (t / d) ** 2) / SR) * np.exp(-t / 0.4)
    k = 0.0
    while k < 0.9:
        place(x, hp(noise(0.01, r), 4000) * expdec(0.01, 0.002) * 0.3, k)
        k += r.uniform(0.01, 0.05)
    return x


def _steps(r, n, gap, jitter, weight):
    d = n * gap + 0.3
    x = np.zeros(int(d * SR))
    for i in range(n):
        side = 1 if i % 2 else 0.85
        s = sine_glide(r.uniform(110, 150) * weight, 55, 0.12, 0.02) * 0.8
        s += 0.8 * bp(noise(0.12, r), 400, 2800) * expdec(0.12, 0.012)
        s += 0.3 * np.pad(hp(noise(0.03, r), 3000) * expdec(0.03, 0.004), (0, int(0.09 * SR)))
        place(x, s * side * r.uniform(0.75, 1.0), 0.02 + i * gap + r.uniform(-jitter, jitter))
    return x


@reg("footsteps", "sprint patter: fast running footsteps", -5.0)
def footsteps(r):
    return _steps(r, 12, 0.165, 0.008, 1.0)


@reg("footsteps-walk", "slow walking footsteps", -5.0)
def footsteps_walk(r):
    return _steps(r, 6, 0.52, 0.02, 0.9)


# ------------------------------------------------------------------ file I/O
def write_wav(path: Path, x: np.ndarray, sr=SR):
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.clip(np.round(x * 32767), -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        x = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float64) / 32768
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    if sr != SR:
        x = np.interp(np.arange(int(len(x) * SR / sr)) / SR, np.arange(len(x)) / sr, x)
    return x


def synth(name: str) -> np.ndarray:
    fn, _, peak = EFFECTS[name]
    x = np.asarray(fn(rng_for(name)), dtype=np.float64)
    x = x - x.mean()
    x = x[: int(np.max(np.nonzero(np.abs(x) > 1e-4 * np.abs(x).max())[0])) + 1]
    x = np.concatenate([x, np.zeros(int(0.05 * SR))])
    x *= np.minimum(np.arange(len(x)) / (0.002 * SR), 1)                       # 2 ms fade-in (no click)
    fo = int(0.04 * SR)
    x[-fo:] *= np.linspace(1, 0, fo)                                              # 40 ms fade-out
    return x * (10 ** (peak / 20) / np.abs(x).max())


def get(name: str) -> np.ndarray:
    """Cached effect (channel/sfx/NAME.wav); synthesized on first use. A hand-dropped WAV of the same name wins."""
    p = LIB_DIR / f"{name}.wav"
    if p.exists():
        return read_wav(p)
    if name not in EFFECTS:
        raise KeyError(f"unknown sound effect '{name}' (python3 pipeline/sfx.py list)")
    x = synth(name)
    write_wav(p, x)
    return x


def known(name: str) -> bool:
    return name in EFFECTS or (LIB_DIR / f"{name}.wav").exists()


def build(names=None):
    names = names or list(EFFECTS)
    for n in names:
        write_wav(LIB_DIR / f"{n}.wav", synth(n))
    reel, gap = [], np.zeros(int(1.0 * SR))
    for n in EFFECTS:
        p = LIB_DIR / f"{n}.wav"
        if p.exists():
            reel += [read_wav(p), gap]
    write_wav(LIB_DIR / "demo-reel.wav", np.concatenate(reel))
    return names


# ------------------------------------------------------------- cue handling
CUE_RE = re.compile(r"^\s*([a-z0-9][\w-]*)\s*(?:@\s*(-?[\d.]+%?|word:\d+))?\s*([+-]?\d+(?:\.\d+)?)?\s*(?:db)?\s*$", re.I)


def parse_sound_line(line: str) -> list[dict]:
    """'punch@0.4, whoosh@word:5 -6dB' -> [{'name','at','gain_db'}...]. Raises ValueError on a bad item."""
    cues = []
    for item in re.split(r"[;,]", line):
        if not item.strip():
            continue
        m = CUE_RE.match(item)
        if not m:
            raise ValueError(f"bad sound cue {item.strip()!r} (format: name[@when][ -6dB])")
        c = {"name": m.group(1).lower(), "at": m.group(2) or 0}
        if m.group(3) is not None:
            c["gain_db"] = float(m.group(3))
        cues.append(c)
    return cues


def _offset(at, seg, text) -> float:
    """Seconds after the start of the paragraph's speech."""
    at = str(at)
    if at.startswith("word:"):
        n = max(int(at[5:]), 1)
        words = max(len(text.split()), 1)
        return seg["speech"] * min(n - 1, words) / words
    if at.endswith("%"):
        return seg["speech"] * float(at[:-1]) / 100
    return float(at)


def resolve(ep: Path, script: dict, timing: dict) -> list[dict]:
    """All cues of an episode as [{'t','name','gain_db','src'}] sorted by absolute time (seconds)."""
    import json
    segs = {s["id"]: s for s in timing["segments"]}
    paras = {p["id"]: p for p in script["paragraphs"]}
    raw = []
    for p in script["paragraphs"]:
        for c in parse_sound_line(p.get("sound", "")) if p.get("sound") else []:
            raw.append({**c, "para": p["id"], "src": f"{p['id']} Sound"})
    f = ep / "sfx.json"
    if f.exists():
        for i, c in enumerate(json.loads(f.read_text())):
            raw.append({**c, "src": f"sfx.json[{i}]"})
    out = []
    for c in raw:
        if "time" in c:
            t = float(c["time"])
        else:
            pid = c.get("para")
            if pid not in segs:
                raise ValueError(f"{c['src']}: unknown paragraph {pid!r}")
            t = segs[pid]["speech_start"] + _offset(c.get("at", 0), segs[pid], paras[pid]["text"])
        out.append({"t": round(max(t, 0.0), 3), "name": c["name"], "gain_db": c.get("gain_db"), "src": c["src"]})
    return sorted(out, key=lambda c: c["t"])


def render_track(cues: list[dict], total: float) -> np.ndarray:
    """Effects-only track, length = total seconds, with per-cue gain applied (default DEFAULT_GAIN_DB)."""
    track = np.zeros(int(round(total * SR)))
    for c in cues:
        g = DEFAULT_GAIN_DB if c.get("gain_db") is None else c["gain_db"]
        place(track, get(c["name"]) * 10 ** (g / 20), c["t"])
    return track


# ----------------------------------------------------------------------- CLI
def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("list", "build", "preview", "resolve"):
        sys.exit(__doc__)
    cmd = sys.argv[1]
    if cmd == "list":
        for n, (_, desc, peak) in EFFECTS.items():
            p = LIB_DIR / f"{n}.wav"
            print(f"{n:16s} {'built' if p.exists() else 'not built':9s} {desc}")
    elif cmd == "build":
        names = sys.argv[2:] or None
        for n in names or []:
            if n not in EFFECTS:
                sys.exit(f"unknown effect {n}")
        done = build(names)
        print(f"built {len(done)} effects into {LIB_DIR} (+ demo-reel.wav)")
    elif cmd == "preview":
        if len(sys.argv) < 3:
            sys.exit("usage: sfx.py preview NAME")
        n = sys.argv[2]
        x = get(n)
        rms = 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
        print(f"{n}: {len(x) / SR:.2f}s peak {20 * np.log10(np.abs(x).max()):.1f} dBFS rms {rms:.1f} dBFS\n"
              f"listen: {LIB_DIR / (n + '.wav')}   (Claude cannot hear it - the owner judges quality)")
    elif cmd == "resolve":
        from common import episode_dir, load_json, load_script
        ep = episode_dir(sys.argv[2])
        for c in resolve(ep, load_script(ep), load_json(ep / "work" / "timing.json")):
            print(f"{c['t']:8.2f}s {c['name']:14s} gain {c['gain_db']}  <- {c['src']}")


if __name__ == "__main__":
    main()
