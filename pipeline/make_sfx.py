#!/usr/bin/env python3
"""Synthesize the channel's small sound-effect library into channel/sfx/*.wav.

Everything is generated locally with numpy (no downloads, no paid services, no
copyright worries). 48 kHz mono 16-bit, peak-normalised to -3 dBFS; the mix level
is set later by assemble.py relative to the voice.

    python3 pipeline/make_sfx.py            # (re)write all effects
    python3 pipeline/make_sfx.py --list     # names + durations
    python3 pipeline/make_sfx.py --only pop whoosh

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


def bandnoise(n, lo, hi):
    """Noise band-limited with an FFT mask."""
    spec = np.fft.rfft(RNG.standard_normal(n))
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


EFFECTS = {f.__name__: f for f in (tap, pop, boop, bzzt, boing, plop, scratch, whoosh, ding, blip)}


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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", help="effect names")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    names = a.only or list(EFFECTS)
    bad = [n for n in names if n not in EFFECTS]
    if bad:
        raise SystemExit(f"unknown effects {bad}; available: {', '.join(EFFECTS)}")
    gap = np.zeros(int(0.6 * SR), dtype=np.int16)
    preview = []
    for n in names:
        pcm = finish(EFFECTS[n]())
        if not a.list:
            write_wav(OUT / f"{n}.wav", pcm)
        preview += [pcm, gap]
        print(f"{n:8s} {len(pcm) / SR:.2f}s  peak {np.abs(pcm).max() / 32767:.2f}  {EFFECTS[n].__doc__.strip()}")
    if not a.list and not a.only:
        write_wav(OUT / "preview-all.wav", np.concatenate(preview))
        print("wrote", OUT, "(preview-all.wav plays every effect in order, 0.6 s apart)")


if __name__ == "__main__":
    main()
