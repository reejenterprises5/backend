#!/usr/bin/env python3
"""Synthesize the channel's sound-effect library into channel/sfx/*.wav.

Owner rule (2026-11-30): background sound effects YES, music NEVER. So every
sound here is shaped NOISE (filtered noise bursts with envelopes) - there are no
oscillators, no pitched notes, no melodic or tonal loops. Fully local (numpy),
deterministic (fixed seeds), no downloads, no paid APIs, no licences.

    python3 pipeline/sfx_library.py            # (re)build channel/sfx/*.wav
    python3 pipeline/sfx_library.py --check    # exit 1 if any file is missing

Each effect is normalised to the same "active RMS" (REF_DBFS) so the level in
channel/sfx/config.json means "dB relative to the narration" (which is ~-14 LUFS).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
LIB = REPO / "channel" / "sfx"
SR = 48000
REF_DBFS = -16.0      # active RMS of every effect (close to the narration's RMS)
VARIANTS = 3

# name -> (builder, length seconds); builders get (rng, n_samples)
SOUNDS: dict = {}


def sound(name, seconds):
    def deco(fn):
        SOUNDS[name] = (fn, seconds)
        return fn
    return deco


# ---------- helpers (noise + FFT filters, no oscillators) ----------
def noise(rng, n):
    return rng.standard_normal(n)


def band(x, lo=None, hi=None, slope=4):
    """Static smooth band-pass by FFT magnitude shaping (butterworth-like)."""
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = np.ones_like(f)
    if lo:
        g *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * slope))
    if hi:
        g *= 1 / np.sqrt(1 + (f / hi) ** (2 * slope))
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))


def tilt(x, db_per_oct):
    """Spectral tilt (e.g. -3 dB/oct = pink, -6 = brown)."""
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = (np.maximum(f, 20) / 1000) ** (db_per_oct / 6.02)
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))


def sweep(x, lo_hz, hi_hz, frame=1024):
    """Time-varying band-pass: centre moves from lo_hz -> hi_hz (arrays per frame ok)."""
    hop = frame // 2
    win = np.hanning(frame)
    n = len(x)
    frames = max(1, (n - frame) // hop + 1)
    out = np.zeros(n + frame)
    f = np.fft.rfftfreq(frame, 1 / SR)
    cs = np.geomspace(lo_hz, hi_hz, frames) if np.isscalar(lo_hz) else np.asarray(lo_hz)
    for i in range(frames):
        s = i * hop
        seg = x[s:s + frame]
        if len(seg) < frame:
            seg = np.pad(seg, (0, frame - len(seg)))
        c = cs[min(i, len(cs) - 1)]
        g = np.exp(-0.5 * (np.log2(np.maximum(f, 1) / c) / 0.9) ** 2)  # ~2 octave wide, no resonance
        out[s:s + frame] += np.fft.irfft(np.fft.rfft(seg * win) * g, frame) * win
    return out[:n]


def env_exp(n, attack, decay):
    t = np.arange(n) / SR
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    return a * np.exp(-np.maximum(t - attack, 0) / decay)


def env_hump(n, peak_frac=0.5, power=2.0):
    t = np.linspace(0, 1, n)
    up = np.clip(t / peak_frac, 0, 1)
    down = np.clip((1 - t) / (1 - peak_frac), 0, 1)
    return (np.minimum(up, down) ** power)


def fade(x, ms_in=2, ms_out=15):
    a, b = int(SR * ms_in / 1000), int(SR * ms_out / 1000)
    if a:
        x[:a] *= np.linspace(0, 1, a)
    if b:
        x[-b:] *= np.linspace(1, 0, b)
    return x


def normalise(x, ref_dbfs=REF_DBFS):
    """Scale so the RMS of the 'active' part (within 30 dB of peak envelope) = ref."""
    e = np.abs(x)
    k = max(1, int(SR * 0.01))
    sm = np.convolve(e, np.ones(k) / k, "same")
    act = x[sm > sm.max() * 10 ** (-30 / 20)]
    rms = np.sqrt(np.mean(act ** 2)) if len(act) else 1.0
    y = x * (10 ** (ref_dbfs / 20) / max(rms, 1e-9))
    pk = np.abs(y).max()
    return y / pk * 0.98 if pk > 0.98 else y


# ---------- the sounds ----------
@sound("pop", 0.09)
def pop(rng, n):
    """Soft pop: tiny low-mid noise puff, fast decay (circle / dot appears)."""
    x = band(noise(rng, n), 250, 1800, 2) * env_exp(n, 0.002, 0.016)
    x += 0.5 * band(noise(rng, n), 90, 300, 2) * env_exp(n, 0.001, 0.025)
    return fade(x)


@sound("tick", 0.05)
def tick(rng, n):
    """Paper tick: very short bright noise click (label / small text appears)."""
    x = band(noise(rng, n), 1800, 7000, 2) * env_exp(n, 0.0007, 0.006)
    x += 0.35 * band(noise(rng, n), 400, 1500, 2) * env_exp(n, 0.001, 0.012)
    return fade(x, 0, 8)


@sound("pencil", 2.0)
def pencil(rng, n):
    """Pencil scribble on paper: grainy high noise with irregular stroke rhythm (paths/lines)."""
    grain = band(noise(rng, n), 2500, 9000, 3)
    # stroke rhythm 6-10 Hz from smoothed random steps (noise-driven, not periodic)
    k = int(SR * 0.04)
    ctrl = np.convolve(np.abs(rng.standard_normal(n // k + 2)), [0.25, 0.5, 0.25], "same")
    ctrl = np.interp(np.arange(n), np.arange(len(ctrl)) * k, ctrl)
    crackle = (rng.random(n) < 0.0015) * rng.standard_normal(n) * 3
    x = grain * (0.4 + ctrl) + band(crackle, 1500, 8000, 2)
    return fade(x, 8, 60)


@sound("marker", 2.0)
def marker(rng, n):
    """Felt marker on paper: smoother, lower, breathier than pencil (orange accent strokes/arrows)."""
    body = band(noise(rng, n), 900, 4500, 2)
    k = int(SR * 0.06)
    ctrl = np.convolve(np.abs(rng.standard_normal(n // k + 2)), [0.25, 0.5, 0.25], "same")
    ctrl = np.interp(np.arange(n), np.arange(len(ctrl)) * k, ctrl)
    x = body * (0.6 + 0.6 * ctrl)
    return fade(x, 10, 80)


@sound("whoosh", 0.45)
def whoosh(rng, n):
    """Light paper swish for a scene change: band sweeps up then fades."""
    x = sweep(noise(rng, n), 500, 3500) * env_hump(n, 0.45, 1.6)
    return fade(x, 5, 40)


@sound("chapter", 0.9)
def chapter(rng, n):
    """Chapter swish: longer, fuller sweep plus a soft low noise thump at the end."""
    x = sweep(noise(rng, n), 250, 2800) * env_hump(n, 0.62, 1.4)
    t0 = int(n * 0.62)
    th = np.zeros(n)
    m = n - t0
    th[t0:] = band(noise(rng, m), 40, 220, 3) * env_exp(m, 0.004, 0.07) * 1.6
    return fade(x + th, 5, 60)


@sound("reveal", 0.6)
def reveal(rng, n):
    """Reveal accent (MYTH stamps, big orange highlights, sparks): soft noise thump
    + a short spray of tiny high noise grains ('sparkle'). No pitched content."""
    th = band(noise(rng, n), 50, 260, 3) * env_exp(n, 0.003, 0.06)
    th += 0.4 * band(noise(rng, n), 300, 1200, 2) * env_exp(n, 0.002, 0.03)
    grains = np.zeros(n)
    for _ in range(26):
        p = int(rng.uniform(0.02, 0.45) * SR)
        g = min(n - p, int(SR * 0.012))
        grains[p:p + g] += rng.standard_normal(g) * np.exp(-np.arange(g) / (SR * 0.002)) * rng.uniform(0.3, 1)
    sp = band(grains, 4000, 12000, 2) * env_exp(n, 0.02, 0.2)
    return fade(th + 0.55 * sp, 1, 60)


def ambience(seconds=8.0, seed=1000):
    """Room/paper tone loop: brown-ish noise, gently band-limited, slow level drift.
    Built to loop seamlessly (circular FFT filtering)."""
    rng = np.random.default_rng(seed)
    n = int(SR * seconds)
    x = tilt(noise(rng, n), -4.5)
    x = band(x, 60, 2200, 2)
    x += 0.08 * band(noise(rng, n), 2500, 7000, 2)  # faint air
    # slow drift (periodic over the loop, so it still loops cleanly)
    k = np.fft.rfft(rng.standard_normal(n))
    k[6:] = 0
    drift = np.fft.irfft(k, n)
    drift = 1 + 0.15 * drift / np.abs(drift).max()
    y = x * drift
    y *= 10 ** (REF_DBFS / 20) / np.sqrt(np.mean(y ** 2))
    return y


def write_wav(path: Path, x: np.ndarray):
    import soundfile as sf
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(path), np.clip(x, -1, 1).astype(np.float32), SR, subtype="PCM_16")


def expected_files():
    files = [LIB / f"{name}-{v + 1}.wav" for name in SOUNDS for v in range(VARIANTS)]
    return files + [LIB / "ambience-room.wav"]


def is_real_wav(p: Path) -> bool:
    """False if missing or a Git LFS pointer instead of audio."""
    try:
        with open(p, "rb") as f:
            return f.read(4) == b"RIFF"
    except OSError:
        return False


def build():
    for i, (name, (fn, secs)) in enumerate(sorted(SOUNDS.items())):
        for v in range(VARIANTS):
            rng = np.random.default_rng(1000 * (i + 1) + v)
            x = normalise(fn(rng, int(SR * secs)))
            write_wav(LIB / f"{name}-{v + 1}.wav", x)
    write_wav(LIB / "ambience-room.wav", ambience())
    print(f"wrote {len(expected_files())} files to {LIB}")


def ensure():
    """Build the library if any file is missing (fresh checkout / LFS pointer)."""
    if not all(is_real_wav(p) for p in expected_files()):
        build()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.check:
        bad = [p.name for p in expected_files() if not is_real_wav(p)]
        print("missing:", bad) if bad else print("library complete")
        sys.exit(1 if bad else 0)
    build()


if __name__ == "__main__":
    main()
