#!/usr/bin/env python3
"""Synthesize the channel's small sound-effect library into channel/sfx/*.wav.

Everything is generated locally with numpy (no downloads, no paid services, no
copyright worries). 48 kHz mono 16-bit, peak-normalised to -3 dBFS; the mix level
is set later by assemble.py relative to the voice.

    python3 pipeline/make_sfx.py            # (re)write all effects
    python3 pipeline/make_sfx.py --list     # names + durations
    python3 pipeline/make_sfx.py --only pop whoosh            # write just these
    python3 pipeline/make_sfx.py --only thud fwump --preview  # ... and rebuild preview-all.wav

Every run computes ALL effects in the order of EFFECTS (it takes well under a second), so an
effect sounds the same whether it is written alone or with the rest. The first ten effects
share one seeded random stream; effects added later get their own stream (seeded from the
name) so new ones never change the old ones. Add new effects at the END of EFFECTS.

Claude cannot hear audio: the owner must listen to the effects (channel/sfx/preview-all.wav
plays them one after another with a gap) and say which to change.
"""
from __future__ import annotations

import argparse
import wave
from pathlib import Path

import numpy as np

SR = 48000
OUT = Path(__file__).resolve().parent.parent / "channel" / "sfx"
RNG = np.random.default_rng(7)  # fixed seed -> identical files every run


def t_(dur):
    return np.arange(int(dur * SR)) / SR


def env(n, attack=0.003, decay=None):
    """Fast attack, exponential decay envelope over n samples."""
    t = np.arange(n) / SR
    e = np.exp(-t / (decay if decay else n / SR / 5))
    a = max(1, int(attack * SR))
    e[:a] *= np.linspace(0, 1, a)
    return e


def sweep(f0, f1, dur, curve="exp"):
    """Sine whose frequency glides f0 -> f1."""
    t = t_(dur)
    k = t / dur
    f = f0 * (f1 / f0) ** k if curve == "exp" else f0 + (f1 - f0) * k
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.zeros_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * v + a * acc
        y[i] = acc
    return y


def bandnoise(n, lo, hi, rng=None):
    """Noise band-limited with an FFT mask."""
    spec = np.fft.rfft((rng or RNG).standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    spec[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(spec, n)


# ---- the effects ---------------------------------------------------------------
def tap():
    """Soft finger tap on glass: short click + low thump."""
    n = int(0.12 * SR)
    thump = sweep(220, 90, 0.12) * env(n, 0.001, 0.025)
    click = bandnoise(n, 2000, 7000) * env(n, 0.0005, 0.004)
    return 0.8 * thump + 0.5 * click


def pop():
    """Bubble pop."""
    n = int(0.15 * SR)
    return sweep(300, 1100, 0.15) * env(n, 0.002, 0.035)


def boop():
    """Friendly two-note blip (Pip landing)."""
    a = sweep(520, 520, 0.09) * env(int(0.09 * SR), 0.004, 0.05)
    b = sweep(780, 780, 0.16) * env(int(0.16 * SR), 0.004, 0.07)
    return np.concatenate([a, b])


def bzzt():
    """Wrong-answer buzzer."""
    t = t_(0.5)
    saw = 2 * ((t * 110) % 1) - 1
    wob = 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 28 * t))
    e = np.minimum(1, t / 0.01) * np.minimum(1, (0.5 - t) / 0.06)
    return lowpass(saw * wob, 3500) * e


def boing():
    """Spring: wobbling falling-rising pitch."""
    dur = 0.7
    t = t_(dur)
    f = 260 + 520 * np.exp(-t * 4.5) * np.cos(2 * np.pi * 9 * t) ** 2 + 120 * np.exp(-t * 3)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return x * env(len(t), 0.004, 0.25)


def plop():
    """Water drop landing."""
    n = int(0.25 * SR)
    drop = sweep(900, 260, 0.25) * env(n, 0.002, 0.06)
    splash = bandnoise(n, 800, 5000) * env(n, 0.001, 0.015) * 0.25
    return drop + splash


def scratch():
    """Record scratch: fast back-and-forth noisy glide."""
    dur = 0.6
    t = t_(dur)
    f = 900 + 700 * np.sin(2 * np.pi * 5 * t) * np.exp(-t * 2.5) + 300 * np.sin(2 * np.pi * 11 * t)
    tone = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5
    x = tone + 0.8 * bandnoise(len(t), 600, 6000)
    return lowpass(x, 6000) * np.minimum(1, t / 0.01) * np.minimum(1, (dur - t) / 0.12) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 5 * t)))


def whoosh():
    """Air swoosh: noise band sweeping upward then fading."""
    dur = 0.6
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = RNG.standard_normal(n)
    out = np.zeros(n)
    # sweep the centre frequency with a few overlapping filtered chunks
    for c in np.linspace(0, 1, 12):
        fc = 400 * (6000 / 400) ** c
        band = bandnoise(n, fc * 0.7, fc * 1.4)
        w = np.exp(-((t / dur - (0.15 + 0.6 * c)) ** 2) / (2 * 0.12 ** 2))
        out += band * w
    return out * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5


def ding():
    """Bright success bell."""
    t = t_(0.8)
    x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d)
            for f, a, d in ((880, 1, 5), (1760, 0.4, 7), (2640, 0.2, 9)))
    x[:int(0.002 * SR)] *= np.linspace(0, 1, int(0.002 * SR))
    return x


def blip():
    """Tiny electronic blip (a sensor reading)."""
    return sweep(1200, 1200, 0.06, "lin") * env(int(0.06 * SR), 0.002, 0.03)


# ---- added 2026-12-05 (Ep07). Each uses its own random stream: see the module docstring.
def own_rng(name):
    return np.random.default_rng(sum(name.encode()) * 1009 + len(name))


def fade_io(n, fin, fout):
    e = np.ones(n)
    a, b = int(fin * SR), int(fout * SR)
    if a:
        e[:a] = np.linspace(0, 1, a)
    if b:
        e[-b:] *= np.linspace(1, 0, b) ** 2
    return e


def slidewhistle():
    """Slide whistle falling: breathy tone gliding down (a phone falling)."""
    rng = own_rng("slidewhistle")
    dur = 1.1
    t = t_(dur)
    k = t / dur
    f = 1700 * (380 / 1700) ** (k ** 1.3) * (1 + 0.012 * np.sin(2 * np.pi * 6 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) + 0.12 * np.sin(2 * ph)
    breath = bandnoise(len(t), 600, 4000, rng) * 0.06
    return (tone + breath) * (1 - 0.6 * k) * fade_io(len(t), 0.03, 0.18)


def wind():
    """Wind rush that swells and fades (free fall), 2.4 s."""
    rng = own_rng("wind")
    dur = 2.4
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for i, (lo, hi) in enumerate(((150, 500), (400, 1200), (900, 2600), (2000, 5000))):
        gust = 0.75 + 0.25 * np.sin(2 * np.pi * (0.7 + 0.35 * i) * t + i)
        out += bandnoise(n, lo, hi, rng) * gust / (1 + 0.5 * i)
    swell = np.clip(t / 0.9, 0, 1) ** 1.5
    return out * swell * fade_io(n, 0.0, 0.9)


def hum():
    """Vibration hum: buzzy 170 Hz drone with a fast shimmer (a vibrating mass), 2 s."""
    dur = 2.0
    t = t_(dur)
    ph = 2 * np.pi * 170 * t + 0.4 * np.sin(2 * np.pi * 4 * t)
    x = sum(np.sin(h * ph) / h ** 0.8 for h in range(1, 8))
    x *= 0.8 + 0.2 * np.sin(2 * np.pi * 23 * t)
    return x * fade_io(len(t), 0.06, 0.5)


def sproing():
    """Short spring twang with a quick wobble (Wally on his springs)."""
    dur = 0.45
    t = t_(dur)
    f = 330 + 260 * (1 - np.exp(-t * 14)) + 110 * np.sin(2 * np.pi * 21 * t) * np.exp(-t * 6)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.35 * np.sin(2.76 * ph) * np.exp(-t * 12)
    return x * env(len(t), 0.002, 0.14)


def thud():
    """Dull thud of a phone hitting a hard floor: low knock + short clatter."""
    rng = own_rng("thud")
    dur = 0.35
    n = int(dur * SR)
    body = sweep(170, 60, dur) * env(n, 0.001, 0.06)
    knock = bandnoise(n, 120, 900, rng) * env(n, 0.0005, 0.02) * 0.9
    clack = bandnoise(n, 1500, 4500, rng) * env(n, 0.0003, 0.006) * 0.35
    return body + knock + clack


def fwump():
    """Soft fwump of landing on a pillow or couch: muffled, no click."""
    rng = own_rng("fwump")
    dur = 0.4
    n = int(dur * SR)
    t = np.arange(n) / SR
    soft = np.clip(t / 0.012, 0, 1) * np.exp(-t / 0.07)
    air = bandnoise(n, 80, 700, rng) * soft
    body = sweep(140, 70, dur) * soft * 0.6
    return air + body


def stamp():
    """Rubber-stamp thunk for a label slammed onto the screen."""
    rng = own_rng("stamp")
    dur = 0.25
    n = int(dur * SR)
    knock = sweep(240, 110, dur) * env(n, 0.0008, 0.035)
    slap = bandnoise(n, 300, 2800, rng) * env(n, 0.0005, 0.012) * 0.8
    return knock + slap


# ---- Ep8 additions (appended at the END of EFFECTS so older sounds stay identical) ----------------
def beep():
    """Payment-terminal approval: two quick 2.7 kHz tones."""
    t1 = t_(0.11)
    one = np.sin(2 * np.pi * 2700 * t1) * env(len(t1), 0.004, 0.2)
    gap = np.zeros(int(0.06 * SR))
    return np.concatenate([one, gap, one * 1.0, ])


def chargeup():
    """Rising whine, a capacitor filling: pitch climbs 300 -> 1800 Hz over 0.8 s, with a small flutter."""
    dur = 0.8
    n = int(dur * SR)
    t = t_(dur)
    f = 300 * (1800 / 300) ** (t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.35 * np.sin(2 * ph)
    x *= (0.75 + 0.25 * np.sin(2 * np.pi * 18 * t)) * np.minimum(1, t / 0.03) * (0.35 + 0.65 * t / dur)
    return x * np.minimum(1, (dur - t) / 0.04)


def warble():
    """Fast flutter (load modulation): a tone wobbling between 600 and 900 Hz at about 16 times a second."""
    dur = 0.5
    t = t_(dur)
    f = 750 + 150 * np.sin(2 * np.pi * 16 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    return x * np.minimum(1, t / 0.02) * np.minimum(1, (dur - t) / 0.08)


def lockclick():
    """Short metal click (a key box shutting): two tiny clacks 70 ms apart."""
    rng = own_rng("lockclick")
    n = int(0.16 * SR)
    a = bandnoise(n, 2500, 9000, rng) * env(n, 0.0004, 0.006)
    b = sweep(1800, 900, 0.16) * env(n, 0.0004, 0.01)
    x = 0.8 * a + 0.5 * b
    y = np.zeros(int(0.23 * SR))
    y[:n] += x
    s = int(0.07 * SR)
    y[s:s + n] += 0.7 * (0.9 * bandnoise(n, 1500, 6000, rng) * env(n, 0.0004, 0.008) + 0.4 * sweep(1200, 600, 0.16) * env(n, 0.0004, 0.012))
    return y


EFFECTS = {f.__name__: f for f in (tap, pop, boop, bzzt, boing, plop, scratch, whoosh, ding, blip,
                                   slidewhistle, wind, hum, sproing, thud, fwump, stamp,
                                   beep, chargeup, warble, lockclick)}


def finish(x, peak_db=-3.0):
    x = x - np.mean(x)
    x = x / (np.max(np.abs(x)) or 1) * 10 ** (peak_db / 20)
    fade = int(0.004 * SR)
    x[-fade:] *= np.linspace(1, 0, fade)
    return np.round(x * 32767).astype(np.int16)


def write_wav(path: Path, pcm: np.ndarray):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def generate_all():
    """Every effect as int16 PCM, computed in EFFECTS order (keeps the shared random stream stable)."""
    global RNG
    RNG = np.random.default_rng(7)
    return {n: finish(f()) for n, f in EFFECTS.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", help="effect names")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--preview", action="store_true", help="with --only: also rebuild preview-all.wav (all effects)")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    names = a.only or list(EFFECTS)
    bad = [n for n in names if n not in EFFECTS]
    if bad:
        raise SystemExit(f"unknown effects {bad}; available: {', '.join(EFFECTS)}")
    gap = np.zeros(int(0.6 * SR), dtype=np.int16)
    pcms = generate_all()
    for n in names:
        pcm = pcms[n]
        if not a.list:
            write_wav(OUT / f"{n}.wav", pcm)
        print(f"{n:12s} {len(pcm) / SR:.2f}s  peak {np.abs(pcm).max() / 32767:.2f}  {EFFECTS[n].__doc__.strip()}")
    if not a.list and (not a.only or a.preview):
        write_wav(OUT / "preview-all.wav", np.concatenate([x for p in pcms.values() for x in (p, gap)]))
        print("wrote", OUT, "(preview-all.wav plays every effect in order, 0.6 s apart)")


if __name__ == "__main__":
    main()
