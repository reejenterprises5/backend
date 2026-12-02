#!/usr/bin/env python3
"""Synthesized sound-effect library + cue parser/resolver + sfx mixer.

Everything is generated locally with numpy (no downloads, no paid services):
every effect is a short 48 kHz mono WAV, peak-normalised to -1 dBFS and cached
in episodes/<ep>/work/sfx/NAME.wav (library.json next to them holds peak/RMS and
the loudness trim used when mixing).

Script format (a `Sound:` line under a paragraph, parsed by prep_script.py into
script.json paragraph["sound"]):

    Sound: name@word:N -6dB, name@2.5 -12dB, name@40% -18dB

    name       effect name (see `sfx.py EP list`); unknown names -> closest match + warning
    @word:N    at the Nth word of the paragraph (same approximation as render_scenes.py)
    @2.5       2.5 seconds after the paragraph's speech starts
    @40%       40% into the spoken line (@0% = start of the line)
    -6dB       level relative to the "voice level" reference (default -12 dB)
    Beds (ambience/drones/hums) run from the cue to the end of the paragraph and fade out.

    python3 pipeline/sfx.py EP list                  # all effects
    python3 pipeline/sfx.py EP build [--force]       # synthesize + cache the library, print peak/RMS table
    python3 pipeline/sfx.py EP resolve               # parse cues -> final/sfx-cues.json (+ warnings)
    python3 pipeline/sfx.py EP check                 # parse everything, verify library, no files written
    python3 pipeline/sfx.py EP preview NAME          # path of NAME.wav (builds it if missing)

`resolve` needs work/timing.json (build_timing.py). If it does not exist yet it
falls back to an ESTIMATE computed exactly like build_timing.py from the voice
files (flagged in the output); re-run `resolve` after build_timing.py.

HEAVY JOB (synthesizing the whole library takes a minute): run via pipeline/heavy.sh.
Claude cannot hear audio: levels/peaks are measured, never listened to.
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

from common import episode_dir, ffprobe_duration, load_json, load_script, save_json, voice_path

SR = 48000
SFX_VERSION = 3                 # bump to invalidate cached WAVs
PEAK_DB = -1.0                  # every library file is peak-normalised to this
REF_RMS_DB = -16.0              # "voice level" reference: active RMS of an effect is trimmed down to this
DEFAULT_CUE_DB = -12.0
MASTER_DB = 1.0                 # global sfx offset on top of the cue levels
DUCK_ONESHOT_DB = 3.0           # extra attenuation of one-shots while the voice speaks
DUCK_BED_DB = 3.0               # extra attenuation of beds while the voice speaks

# =====================================================================  DSP helpers


def T(dur: float) -> np.ndarray:
    return np.arange(int(round(dur * SR))) / SR


def phase(f) -> np.ndarray:
    return 2 * np.pi * np.cumsum(f) / SR


def sinef(f) -> np.ndarray:
    return np.sin(phase(f))


def white(r, n) -> np.ndarray:
    return r.standard_normal(n)


def fshape(x: np.ndarray, fn) -> np.ndarray:
    """Zero-phase filter: multiply the spectrum by fn(freqs)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X * fn(f), n=len(x))


def lp(x, fc, o=2):
    return fshape(x, lambda f: 1 / np.sqrt(1 + (f / fc) ** (2 * o)))


def hp(x, fc, o=2):
    return fshape(x, lambda f: 1 / np.sqrt(1 + (fc / np.maximum(f, 1e-3)) ** (2 * o)))


def bp(x, lo, hi, o=2):
    return hp(lp(x, hi, o), lo, o)


def pink(r, n):
    return fshape(white(r, n), lambda f: 1 / np.sqrt(np.maximum(f, 20.0)))


def brown(r, n):
    return fshape(white(r, n), lambda f: 1 / np.maximum(f, 20.0))


def formants(x, spec):
    """spec = [(centre_hz, bandwidth_hz, gain), ...]"""
    def g(f):
        out = np.full_like(f, 0.03)
        for c, bw, a in spec:
            out += a * np.exp(-0.5 * ((f - c) / bw) ** 2)
        return out
    return fshape(x, g)


def tv_filter(x, gain_fn, nfft=2048, hop=512):
    """Time-varying spectral filter (STFT). gain_fn(t_centres, freqs) -> (frames, bins)."""
    win = np.hanning(nfft)
    xp = np.pad(x, (nfft, nfft + hop))
    nfr = (len(xp) - nfft) // hop + 1
    idx = np.arange(nfft)[None, :] + hop * np.arange(nfr)[:, None]
    X = np.fft.rfft(xp[idx] * win, axis=1)
    tc = (hop * np.arange(nfr) + nfft / 2 - nfft) / SR
    f = np.fft.rfftfreq(nfft, 1 / SR)
    y = np.fft.irfft(X * gain_fn(tc, f), n=nfft, axis=1) * win
    out = np.zeros(len(xp))
    for i in range(nfr):
        out[hop * i:hop * i + nfft] += y[i]
    return (out / 1.5)[nfft:nfft + len(x)]


def sweep_noise(r, dur, fc, bw_oct=1.0, n=None):
    """Band-limited noise whose centre frequency follows fc(t) (Hz, callable of seconds)."""
    n = n or int(dur * SR)
    x = white(r, n)

    def g(tc, f):
        c = np.maximum(np.asarray(fc(tc), dtype=float), 60.0)[:, None]
        return np.exp(-0.5 * (np.log2(np.maximum(f, 1.0)[None, :] / c) / bw_oct) ** 2)
    return tv_filter(x, g)


def env_ad(t, attack, tau):
    return (1 - np.exp(-t / max(attack, 1e-5))) * np.exp(-t / tau)


def smooth_rand(r, n, hz, lo=0.0, hi=1.0):
    """Slow random positive curve (0..1) with ~hz bandwidth, scaled to lo..hi."""
    x = lp(white(r, n), hz, 2)
    x = (x - x.min()) / (x.max() - x.min() + 1e-12)
    return lo + (hi - lo) * x


def place(dst, x, t0, gain=1.0):
    i = int(round(t0 * SR))
    if i >= len(dst):
        return dst
    j = min(len(dst), i + len(x))
    dst[i:j] += gain * x[:j - i]
    return dst


def unit(x):
    """scale to unit standard deviation"""
    return x / (np.std(x) + 1e-12)


def place_wrap(dst, x, t0, gain=1.0):
    """like place() but the tail wraps around to the start (for seamless loops)"""
    n = len(dst)
    i = int(round(t0 * SR)) % n
    idx = (np.arange(len(x)) + i) % n
    np.add.at(dst, idx, gain * x)
    return dst


def reverb(r, x, rt=0.8, wet=0.2, pre=0.0):
    """Cheap diffuse reverb: convolution with decaying noise (FFT)."""
    n_ir = int(rt * SR)
    ir = white(r, n_ir) * np.exp(-6.9 * np.arange(n_ir) / SR / rt)
    ir = lp(ir, 5000, 1)
    ir[:int(pre * SR)] = 0
    ir /= np.sqrt(np.sum(ir ** 2)) + 1e-12
    n = len(x) + n_ir
    y = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n)
    xx = np.pad(x, (0, n_ir))
    return xx * (1 - wet) + y * wet * 1.5


def bell(f, dur, tau, partials=((1, 1.0), (2.0, 0.35), (3.0, 0.15)), atk=0.0012, drift=0.0):
    t = T(dur)
    x = np.zeros_like(t)
    for k, (m, a) in enumerate(partials):
        x += a * np.sin(2 * np.pi * f * m * t * (1 - drift * t) + 1.3 * k) * np.exp(-t / (tau / (1 + 0.5 * k)))
    return x * (1 - np.exp(-t / atk))


def chirp(dur, f0, f1, tc, tau, atk=0.001, h2=0.0):
    t = T(dur)
    f = f1 + (f0 - f1) * np.exp(-t / tc)
    x = np.sin(phase(f))
    if h2:
        x += h2 * np.sin(2 * phase(f))
    return x * np.exp(-t / tau) * (1 - np.exp(-t / atk))


def click(r, fc=2500, tau=0.004, dur=0.05, tone=0.0, tone_f=1000):
    t = T(dur)
    x = bp(white(r, len(t)), fc * 0.5, min(fc * 2, 12000), 2) * np.exp(-t / tau)
    if tone:
        x += tone * np.sin(2 * np.pi * tone_f * t) * np.exp(-t / (tau * 2.5))
    return x


def crackle(r, dur, rate, tau=0.004, fc_lo=1500, fc_hi=9000, amp_rand=1.0):
    n = int(dur * SR)
    env = np.zeros(n)
    k = np.exp(-np.arange(int(tau * 8 * SR)) / SR / tau)
    for pos in r.uniform(0, dur, int(rate * dur)):
        place(env, k, pos, 0.2 + amp_rand * r.random())
    return bp(white(r, n), fc_lo, fc_hi, 2) * env


def harm(f_curve, k_amp, cutoff=None, nmax=40):
    """Additive harmonic oscillator. k_amp(k) -> amplitude; cutoff(t) optional per-sample low-pass (Hz)."""
    ph = phase(f_curve)
    out = np.zeros(len(ph))
    for k in range(1, nmax + 1):
        a = k_amp(k)
        fk = f_curve * k
        if np.max(fk) > 11000:
            ok = fk < 11000
        else:
            ok = None
        w = a * np.ones(len(ph))
        if cutoff is not None:
            w = w / np.sqrt(1 + (fk / cutoff) ** 4)
        if ok is not None:
            w = w * ok
        out += w * np.sin(k * ph)
    return out


def formant_pulse(f_curve, fc_curve, bw=160.0, kmax=60):
    """Pulse-like source (harmonics of f) shaped by a moving resonance: stick-slip creaks etc."""
    ph = phase(f_curve)
    out = np.zeros(len(ph))
    for k in range(1, kmax + 1):
        w = np.exp(-0.5 * ((k * f_curve - fc_curve) / bw) ** 2)
        if w.max() < 1e-3:
            continue
        out += w * np.sin(k * ph + 0.7 * k)
    return out


def make_loop(gen, length, xfade=0.8):
    """Seamless loop of `length` seconds from a generator gen(n_samples) (crossfade tail into head)."""
    L, X = int(length * SR), int(xfade * SR)
    x = gen(L + X)
    ramp = np.linspace(0, np.pi / 2, X)
    out = x[:L].copy()
    out[:X] = x[:X] * np.sin(ramp) + x[L:L + X] * np.cos(ramp)
    return out


def fade(x, ms_in=3.0, ms_out=20.0):
    x = x.copy()
    a, b = int(ms_in * SR / 1000), int(ms_out * SR / 1000)
    if a:
        x[:a] *= np.linspace(0, 1, a)
    if b and b < len(x):
        x[-b:] *= np.linspace(1, 0, b)
    return x


def mix(*parts, length=None):
    n = length or max(len(p) for p in parts)
    out = np.zeros(n)
    for p in parts:
        out[:min(n, len(p))] += p[:n]
    return out


# =====================================================================  effect registry
EFFECTS: dict[str, dict] = {}


def fx(name, kind="oneshot", tags=""):
    def deco(fn):
        EFFECTS[name] = {"fn": fn, "kind": kind, "tags": tags.split(), "doc": (fn.__doc__ or "").strip()}
        return fn
    return deco


def _rng(name):
    return np.random.default_rng(int(hashlib.md5(name.encode()).hexdigest()[:8], 16))


# ---------- water / drops / bells
@fx("drip", tags="water drop plop")
def _(r):
    """water drop 'bloop' with a smaller echo drop"""
    a = chirp(0.5, 1750, 450, 0.03, 0.07, h2=0.25)
    x = np.zeros(int(0.7 * SR)); place(x, a, 0); place(x, chirp(0.4, 1500, 420, 0.03, 0.05, h2=0.2), 0.3, 0.3)
    return x


@fx("plink", tags="glass tap small")
def _(r):
    """small glassy plink"""
    return bell(2300, 0.5, 0.09, ((1, 1), (2.0, 0.3), (3.01, 0.12)))


@fx("raindrop-ping", tags="rain water ping drop")
def _(r):
    """bright water-drop ping"""
    x = chirp(0.7, 1900, 2700, 0.02, 0.09, h2=0.2)
    out = np.zeros(len(x)); place(out, x, 0); place(out, lp(x, 3000) * 0.3, 0.12)
    return reverb(r, out, 0.3, 0.12)


@fx("bubble", tags="water blip")
def _(r):
    """single rising bubble blip"""
    return chirp(0.3, 300, 900, 0.05, 0.07, atk=0.004)


@fx("bubbling", tags="bubbles boil simmer pot water")
def _(r):
    """pot of hot water bubbling: simmer hiss plus random bloops"""
    d = 2.6
    n = int(d * SR)
    t = np.linspace(0, 1, n)
    out = 0.25 * unit(bp(white(r, n), 300, 1400)) * np.sin(np.pi * t) ** 0.8 * 0.15
    for i in range(34):
        pos = r.uniform(0.05, d - 0.35)
        f0 = r.uniform(250, 600)
        w = np.sin(np.pi * min(1, pos / d)) ** 0.8
        place(out, chirp(0.3, f0, f0 * r.uniform(1.8, 2.8), 0.05, r.uniform(0.04, 0.09), atk=0.004), pos, 0.35 * w * r.uniform(0.5, 1))
    return out


@fx("ding", tags="bell ping")
def _(r):
    """clean single bell ding"""
    return reverb(r, bell(1320, 1.6, 0.55, ((1, 1), (2.0, 0.3), (2.99, 0.18), (4.2, 0.08))), 0.7, 0.12)


@fx("soft-chime", tags="chime gentle")
def _(r):
    """two soft descending chime notes"""
    out = np.zeros(int(1.9 * SR))
    place(out, bell(1568, 1.5, 0.5, ((1, 1), (2, 0.2)), atk=0.012), 0.0)
    place(out, bell(1047, 1.6, 0.6, ((1, 1), (2, 0.2)), atk=0.012), 0.2, 0.9)
    return reverb(r, out, 0.8, 0.15)


@fx("chime", tags="chime generic bell")
def _(r):
    """generic three-note chime"""
    out = np.zeros(int(2.0 * SR))
    for i, f in enumerate((784, 988, 1175)):
        place(out, bell(f, 1.5, 0.5, ((1, 1), (2, 0.25), (3, 0.1)), atk=0.006), 0.13 * i)
    return reverb(r, out, 0.8, 0.12)


@fx("question-chime", tags="chime rising question")
def _(r):
    """two rising notes that leave an open question"""
    out = np.zeros(int(1.6 * SR))
    place(out, bell(587, 1.0, 0.35, ((1, 1), (2, 0.25), (3, 0.1)), atk=0.01), 0)
    place(out, bell(880, 1.3, 0.55, ((1, 1), (2, 0.25), (3, 0.1)), atk=0.01), 0.22)
    return reverb(r, out, 0.6, 0.12)


@fx("cool-chime", tags="chime ice cold shimmer")
def _(r):
    """icy shimmer for 'cooling'"""
    t = T(1.8)
    x = sum(a * np.sin(2 * np.pi * f * t * (1 - 0.01 * t)) * (0.7 + 0.3 * np.sin(2 * np.pi * (6 + i) * t))
            for i, (f, a) in enumerate(((2093, 1), (3136, .6), (4186, .35), (2637, .5))))
    return reverb(r, x * np.exp(-t / 0.55) * (1 - np.exp(-t / 0.01)), 0.6, 0.1)


@fx("new-era-chime", tags="chime arpeggio hope")
def _(r):
    """bright rising arpeggio (a new era)"""
    out = np.zeros(int(2.4 * SR))
    for i, f in enumerate((523, 659, 784, 1047)):
        place(out, bell(f, 1.8, 0.7, ((1, 1), (2, 0.3), (3, 0.12)), atk=0.006), 0.11 * i, 1.0 if i < 3 else 1.3)
    return reverb(r, out, 1.0, 0.15)


@fx("tiny-bell", tags="bell small")
def _(r):
    """tiny high bell, two strikes"""
    out = np.zeros(int(1.1 * SR))
    place(out, bell(3136, 0.8, 0.22, ((1, 1), (2.4, 0.4), (4.1, 0.2))), 0)
    place(out, bell(3136, 0.8, 0.22, ((1, 1), (2.4, 0.4), (4.1, 0.2))), 0.2, 0.6)
    return out


@fx("ship-bell", tags="bell ship low")
def _(r):
    """ship's bell: two strikes"""
    out = np.zeros(int(3.6 * SR))
    b = bell(587, 2.8, 1.1, ((0.5, 0.5), (1, 1), (2.0, 0.6), (2.4, 0.5), (3.0, 0.35), (4.2, 0.25), (5.4, 0.15)))
    place(out, b, 0); place(out, b, 0.9, 0.85)
    return reverb(r, out, 1.2, 0.18)


@fx("sparkle", tags="magic glitter shimmer")
def _(r):
    """random high pings climbing (sparkle)"""
    out = np.zeros(int(1.5 * SR))
    for i in range(14):
        f = 2400 * 2 ** (r.uniform(0, 1.6))
        place(out, bell(f, 0.4, 0.07, ((1, 1), (2, 0.2))), i * 0.055 + r.uniform(0, 0.02), r.uniform(0.4, 1))
    return reverb(r, out, 0.6, 0.15)


# ---------- whooshes / air
def _whoosh(r, dur, f0, f1, bw=1.1, peak=0.5):
    n = int(dur * SR)
    x = sweep_noise(r, dur, lambda tc: f0 * (f1 / f0) ** np.clip(tc / dur, 0, 1), bw, n)
    t = np.arange(n) / n
    env = np.sin(np.pi * t ** (np.log(0.5) / np.log(peak))) ** 2
    return x * env


@fx("whoosh", tags="swoosh air pass")
def _(r):
    """generic air whoosh"""
    return _whoosh(r, 0.8, 350, 2600)


@fx("message-whoosh", tags="message send swoosh phone")
def _(r):
    """phone-style 'message sent' swoosh with a soft ping at the end"""
    x = _whoosh(r, 0.65, 500, 4200, 1.0, 0.6)
    out = np.zeros(int(1.0 * SR)); place(out, x, 0)
    place(out, bell(1760, 0.5, 0.1, ((1, 1), (2, 0.15))), 0.58, 0.28)
    return out


@fx("whoosh-up", tags="rise swoosh zoom up")
def _(r):
    """rising whoosh (camera zooming up)"""
    return _whoosh(r, 1.2, 250, 3800, 1.0, 0.75)


@fx("wind-gust", tags="wind blow gust")
def _(r):
    """single gust of wind"""
    x = sweep_noise(r, 1.8, lambda tc: 350 + 650 * np.sin(np.pi * np.clip(tc / 1.8, 0, 1)), 1.3)
    t = np.linspace(0, 1, len(x))
    return x * np.sin(np.pi * t) ** 1.5


@fx("page-flip", tags="paper flip turn")
def _(r):
    """paper page flip"""
    n = int(0.45 * SR)
    x = sweep_noise(r, 0.45, lambda tc: 4500 - 3200 * np.clip(tc / 0.2, 0, 1), 1.0, n)
    t = np.arange(n) / SR
    out = x * env_ad(t, 0.02, 0.1)
    out += crackle(r, 0.45, 70, 0.003, 2000, 8000) * np.exp(-t / 0.15) * 0.6
    flap = bp(white(r, int(0.04 * SR)), 300, 1500) * np.exp(-T(0.04) / 0.01)
    place(out, flap, 0.2, 0.5)
    return out


@fx("leaf-rustle", tags="leaves rustle foliage")
def _(r):
    """dry leaf rustle"""
    d = 1.4
    x = crackle(r, d, 90, 0.005, 2500, 9000)
    t = np.linspace(0, 1, len(x))
    return x * np.sin(np.pi * t) ** 1.2


@fx("map-unroll", tags="map paper unroll scroll")
def _(r):
    """paper map unrolling"""
    d = 1.6
    n = int(d * SR)
    t = np.linspace(0, 1, n)
    rustle = crackle(r, d, 140, 0.004, 1800, 9000) * (0.3 + 0.7 * np.sin(np.pi * t))
    roll = sweep_noise(r, d, lambda tc: 700 + 1200 * np.clip(tc / d, 0, 1), 0.9, n) * np.sin(np.pi * t) * 0.6
    out = rustle + roll
    place(out, chirp(0.15, 160, 90, 0.04, 0.05), 1.45, 0.5)
    return out


# ---------- impacts / thumps
@fx("thud", tags="impact bump low")
def _(r):
    """soft low thud"""
    x = chirp(0.5, 150, 55, 0.05, 0.12)
    x = np.tanh(2.2 * x) + 0.4 * lp(white(r, len(x)), 300) * np.exp(-T(0.5) / 0.02)
    return x


@fx("heavy-thud", tags="impact boom heavy weight")
def _(r):
    """heavy low thump with body"""
    t = T(1.0)
    x = np.tanh(2.8 * chirp(1.0, 130, 42, 0.08, 0.24))
    x += 0.6 * lp(white(r, len(t)), 220) * np.exp(-t / 0.05)
    return x


@fx("boom", tags="explosion impact low big")
def _(r):
    """deep boom"""
    t = T(1.6)
    x = np.tanh(2.0 * chirp(1.6, 110, 36, 0.12, 0.45)) + 0.5 * lp(white(r, len(t)), 180) * np.exp(-t / 0.15)
    return x


@fx("stamp", tags="stamp ka-chunk approve")
def _(r):
    """rubber stamp: 'ka-chunk'"""
    out = np.zeros(int(0.5 * SR))
    place(out, click(r, 3000, 0.005, 0.04, 0.3, 1800), 0, 0.5)
    place(out, np.tanh(2 * chirp(0.3, 170, 70, 0.04, 0.08)), 0.045)
    return out


@fx("splat", tags="wet impact squash")
def _(r):
    """wet splat"""
    d = 0.7
    x = sweep_noise(r, d, lambda tc: 1900 * np.exp(-tc * 3.5) + 350, 1.0)
    t = T(d)
    x = x * env_ad(t, 0.004, 0.1)
    return x + 0.8 * chirp(d, 320, 110, 0.05, 0.07)


@fx("squish", tags="squash wet knead dough")
def _(r):
    """kneading squish"""
    d = 0.7
    n = int(d * SR)
    t = T(d)
    x = sweep_noise(r, d, lambda tc: 600 - 300 * np.clip(tc / d, 0, 1), 0.8, n)
    x *= (0.55 + 0.45 * np.sin(2 * np.pi * 14 * t)) * env_ad(t, 0.04, 0.25)
    return x + 0.4 * chirp(d, 260, 120, 0.1, 0.1, atk=0.01)


@fx("squeeze-pop", tags="squeeze pop toothpaste extrude")
def _(r):
    """squeeze then pop (toothpaste)"""
    d = 0.75
    n = int(d * SR)
    t = T(d)
    x = sweep_noise(r, d, lambda tc: 350 + 1300 * np.clip(tc / 0.4, 0, 1), 0.9, n)
    x *= (0.6 + 0.4 * np.sin(2 * np.pi * 32 * t)) * np.clip(t / 0.05, 0, 1) * (t < 0.42)
    out = x * 0.7
    place(out, chirp(0.25, 1000, 260, 0.025, 0.04), 0.42)
    return out


@fx("pop", tags="pop bubble burst")
def _(r):
    """bubble pop"""
    x = chirp(0.2, 1150, 260, 0.02, 0.035, atk=0.0006)
    return x + 0.3 * click(r, 2500, 0.003, 0.2)[:len(x)]


@fx("cartoon-pop", tags="pop cartoon bwoop")
def _(r):
    """rounder cartoon pop"""
    x = chirp(0.4, 800, 150, 0.06, 0.09, atk=0.001, h2=0.4)
    return np.tanh(1.8 * x)


@fx("boing", tags="spring cartoon bounce")
def _(r):
    """cartoon spring boing"""
    t = T(1.0)
    f = 280 + 420 * np.exp(-t / 0.25) + 130 * np.exp(-t / 0.35) * np.sin(2 * np.pi * 17 * t)
    x = np.sin(phase(f)) + 0.3 * np.sin(2 * phase(f))
    return x * np.exp(-t / 0.3) * (1 - np.exp(-t / 0.004))


@fx("whee", tags="cartoon fun slide ride")
def _(r):
    """playful whee glide"""
    t = T(1.1)
    f = 520 + 1000 * np.sin(np.pi * np.clip(t / 0.95, 0, 1)) ** 0.8
    f *= 1 + 0.025 * np.sin(2 * np.pi * 7 * t)
    x = np.sin(phase(f)) + 0.25 * np.sin(2 * phase(f))
    return x * np.clip(t / 0.04, 0, 1) * np.clip((1.1 - t) / 0.15, 0, 1)


@fx("dizzy-wobble", tags="dizzy woozy spiral wobble")
def _(r):
    """woozy wobbling tone"""
    t = T(1.6)
    f = (650 - 330 * t / 1.6) * (1 + 0.16 * np.sin(2 * np.pi * 3.6 * t))
    x = np.sin(phase(f)) + 0.3 * np.sin(2 * phase(f))
    return x * (0.7 + 0.3 * np.sin(2 * np.pi * 3.6 * t + 1)) * np.clip(t / 0.05, 0, 1) * np.clip((1.6 - t) / 0.3, 0, 1)


@fx("spiral-whirr", tags="spiral swirl whirr spin")
def _(r):
    """swirling spiral whirr"""
    d = 1.5
    t = T(d)
    f = 250 * (1400 / 250) ** (t / d)
    x = np.sin(phase(f)) * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * t))
    x += 0.5 * sweep_noise(r, d, lambda tc: 400 + 1800 * np.clip(tc / d, 0, 1), 0.7, len(t))
    return x * np.sin(np.pi * (t / d) ** 0.8) ** 1.2


# ---------- clicks / ticks / mechanical
@fx("tick", tags="click clock tick")
def _(r):
    """single wood tick"""
    return click(r, 3200, 0.004, 0.14, 0.7, 1900)


@fx("click", tags="click mouse")
def _(r):
    """generic soft click"""
    return click(r, 2200, 0.005, 0.1, 0.4, 1400)


@fx("tick-tick-tick", tags="clock ticks three countdown")
def _(r):
    """three ticks, slightly different pitches"""
    out = np.zeros(int(0.9 * SR))
    for i, f in enumerate((3000, 3300, 3600)):
        place(out, click(r, f, 0.004, 0.14, 0.7, f * 0.6), 0.24 * i, 1.0)
    return out


@fx("telegraph-click", tags="telegraph morse key sounder")
def _(r):
    """telegraph sounder: dot dash dot (key down / key up clacks)"""
    out = np.zeros(int(1.1 * SR))
    for t0, du in ((0.0, 0.07), (0.22, 0.2), (0.6, 0.07)):
        place(out, click(r, 2000, 0.004, 0.08, 0.7, 1100), t0)
        place(out, click(r, 1500, 0.004, 0.08, 0.5, 800), t0 + du, 0.6)
    return out


@fx("rollercoaster-clack", tags="rollercoaster chain lift clack ratchet")
def _(r):
    """chain-lift clacks speeding up"""
    out = np.zeros(int(2.8 * SR))
    t0 = 0.0
    rate = 4.0
    while t0 < 2.3:
        place(out, click(r, 1200, 0.008, 0.08, 0.8, 650), t0, r.uniform(0.7, 1.0))
        t0 += 1 / rate
        rate = min(10, rate + 0.7)
    place(out, _whoosh(r, 0.5, 400, 2200, 1.0, 0.7), 2.25, 0.5)
    return out


@fx("stack-clank", tags="metal clank blocks stack")
def _(r):
    """metal blocks clanking together"""
    out = np.zeros(int(1.4 * SR))
    for t0, f in ((0, 640), (0.13, 790), (0.31, 540)):
        t = T(0.9)
        x = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / (0.2 / (1 + 0.4 * k)))
                for k, (m, a) in enumerate(((1, 1), (2.32, .6), (4.16, .35), (6.7, .2))))
        x = mix(x, 0.6 * click(r, 3500, 0.003, 0.05))
        place(out, x, t0, r.uniform(0.7, 1))
    return hp(out, 150)


@fx("cart-rattle", tags="cart wheel rattle wooden")
def _(r):
    """wooden cart rolling and rattling"""
    d = 2.0
    n = int(d * SR)
    t = T(d)
    x = lp(white(r, n), 450) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t)) * 1.5
    for pos in r.uniform(0.05, d - 0.2, 26):
        place(x, click(r, 1000, 0.01, 0.1, 0.9, 520), pos, r.uniform(0.2, 0.7))
    return x * np.clip(t / 0.1, 0, 1) * np.clip((d - t) / 0.35, 0, 1)


@fx("machine-whirr", tags="machine motor whirr factory gears")
def _(r):
    """motor spinning up with a gear hum"""
    d = 2.2
    t = T(d)
    f = 60 + 55 * (1 - np.exp(-t / 0.5))
    x = harm(f, lambda k: 1 / k, cutoff=2200, nmax=24) * (0.75 + 0.25 * np.sin(2 * np.pi * 33 * t))
    x += 0.15 * lp(white(r, len(t)), 1800)
    out = x * np.clip(t / 0.15, 0, 1) * np.clip((d - t) / 0.5, 0, 1)
    place(out, np.tanh(2 * chirp(0.2, 130, 60, 0.04, 0.05)), 0, 0.8)
    return out


@fx("record-scratch", tags="record vinyl scratch stop")
def _(r):
    """vinyl record scratch (needle drag)"""
    d = 0.75
    t = T(d)
    f = 120 + 1900 * np.exp(-t / 0.1) * (1 + 0.35 * np.sin(2 * np.pi * 9 * t))
    x = harm(f, lambda k: 1 / k, nmax=8)
    x += 0.5 * bp(white(r, len(t)), 1200, 5000) * (0.6 + 0.4 * np.sin(2 * np.pi * 21 * t))
    return lp(x * env_ad(t, 0.004, 0.17), 6500)


@fx("pencil-scribble", tags="pencil scribble write draw")
def _(r):
    """pencil scribbling back and forth"""
    d = 1.5
    n = int(d * SR)
    t = T(d)
    fr = 5 + 6 * smooth_rand(r, n, 1.5)
    x = bp(white(r, n), 1800, 6500) * np.abs(np.sin(phase(fr) / 2)) ** 0.7
    return x * np.clip(t / 0.08, 0, 1) * np.clip((d - t) / 0.12, 0, 1)


@fx("eraser", tags="eraser rub")
def _(r):
    """eraser rubbing"""
    d = 1.0
    n = int(d * SR)
    t = T(d)
    x = bp(white(r, n), 900, 3800) * (0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 4.5 * t)))
    return x * np.clip(t / 0.06, 0, 1) * np.clip((d - t) / 0.15, 0, 1)


@fx("cash-register", tags="cash register money bill ka-ching")
def _(r):
    """cash register: key clack, drawer, bright 'ching'"""
    out = np.zeros(int(1.7 * SR))
    place(out, click(r, 1800, 0.006, 0.06, 0.6, 700), 0, 0.8)
    place(out, np.tanh(chirp(0.2, 150, 90, 0.04, 0.05)), 0.02, 0.6)
    place(out, hp(white(r, int(0.2 * SR)), 1500) * np.exp(-T(0.2) / 0.08) * 0.15, 0.08)
    ch = bell(3136, 1.3, 0.55, ((1, 1), (1.5, 0.5), (2.76, 0.4), (4.07, 0.2)))
    place(out, ch, 0.14, 0.9)
    place(out, bell(2093, 1.0, 0.4, ((1, 1), (2.76, 0.3))), 0.16, 0.4)
    return out


@fx("slow-clap", tags="clap applause slow")
def _(r):
    """slow clap, five claps slowing down"""
    out = np.zeros(int(3.6 * SR))
    for t0 in (0.0, 0.5, 1.05, 1.7, 2.45):
        n = int(0.25 * SR)
        t = T(0.25)
        c = bp(white(r, n), 900, 4500) * np.exp(-t / 0.02) + 0.5 * np.sin(2 * np.pi * 330 * t) * np.exp(-t / 0.015)
        place(out, c, t0, r.uniform(0.8, 1.0))
    return reverb(r, out, 0.5, 0.18)


@fx("applause", tags="clap applause crowd")
def _(r):
    """short burst of applause"""
    d = 2.6
    t = np.linspace(0, 1, int(d * SR))
    x = crackle(r, d, 220, 0.006, 800, 6000, 1.0)
    return reverb(r, x * np.sin(np.pi * t ** 0.6) ** 1.1, 0.5, 0.25)


@fx("footsteps", tags="footsteps walk steps")
def _(r):
    """six soft footsteps"""
    out = np.zeros(int(3.0 * SR))
    for i in range(6):
        t0 = 0.1 + 0.42 * i
        a = r.uniform(0.7, 1.0)
        place(out, np.tanh(chirp(0.2, 140 - 12 * (i % 2), 60, 0.03, 0.05)), t0, a)
        place(out, lp(white(r, int(0.1 * SR)), 1500) * np.exp(-T(0.1) / 0.02), t0, 0.4 * a)
    return out


# ---------- water / sea
@fx("splash", tags="splash water plunge")
def _(r):
    """water splash with rising bubbles"""
    d = 1.5
    t = T(d)
    x = sweep_noise(r, d, lambda tc: 3200 * np.exp(-tc * 2.2) + 500, 1.2) * env_ad(t, 0.006, 0.28)
    out = x.copy()
    for i in range(10):
        place(out, chirp(0.2, 250 + 700 * r.random(), 900 + 600 * r.random(), 0.04, 0.05, atk=0.003),
              0.15 + i * 0.07 + r.uniform(0, 0.05), 0.12)
    return out


@fx("wave-slap", tags="wave slap hull water")
def _(r):
    """waves slapping a hull (two slaps)"""
    out = np.zeros(int(1.5 * SR))
    for t0, a in ((0.0, 1.0), (0.6, 0.65)):
        n = int(0.8 * SR)
        t = T(0.8)
        x = sweep_noise(r, 0.8, lambda tc: 1400 - 700 * np.clip(tc / 0.5, 0, 1), 1.2, n) * env_ad(t, 0.05, 0.16)
        place(out, mix(x, 0.7 * chirp(0.4, 110, 55, 0.06, 0.1)), t0, a)
    return out


@fx("sonar-ping", tags="sonar ping submarine radar")
def _(r):
    """sonar ping with two fading echoes"""
    t = T(1.3)
    p = (np.sin(2 * np.pi * 1250 * t) + 0.06 * np.sin(2 * np.pi * 2500 * t)) * env_ad(t, 0.006, 0.28)
    out = np.zeros(int(3.0 * SR))
    place(out, p, 0)
    place(out, lp(p, 2500, 1) * 0.35, 0.8)
    place(out, lp(p, 1800, 1) * 0.14, 1.5)
    return reverb(r, out, 1.4, 0.22)


# ---------- creaks / ship / tree
@fx("creak", tags="creak door wood")
def _(r):
    """single wooden creak"""
    d = 1.0
    t = T(d)
    f = 38 + 40 * np.sin(np.pi * t / d) ** 2 + 6 * np.sin(2 * np.pi * 11 * t)
    x = formant_pulse(f, 520 + 380 * t / d, 140) * np.sin(np.pi * t / d) ** 1.5
    return x + 0.05 * lp(white(r, len(t)), 700)


@fx("axe-chop", tags="axe chop wood chopping")
def _(r):
    """axe hitting wood: 'thock'"""
    t = T(0.55)
    x = np.sin(2 * np.pi * 165 * t) * np.exp(-t / 0.05) + 0.4 * np.sin(2 * np.pi * 330 * t) * np.exp(-t / 0.04)
    x += 0.8 * lp(white(r, len(t)), 3500) * np.exp(-t / 0.012) + 0.3 * np.sin(2 * np.pi * 950 * t) * np.exp(-t / 0.02)
    return x * (1 - np.exp(-t / 0.0008))


@fx("chop", tags="chop wood axe")
def _(r):
    """wood chop (two quick chops)"""
    out = np.zeros(int(0.9 * SR))
    place(out, EFFECTS["axe-chop"]["fn"](r)[:int(0.5 * SR)], 0)
    place(out, EFFECTS["axe-chop"]["fn"](r)[:int(0.5 * SR)], 0.4, 0.8)
    return out


@fx("tree-fall", tags="tree fall crash timber")
def _(r):
    """tree cracking, falling and landing"""
    out = np.zeros(int(2.8 * SR))
    for t0, a in ((0.0, 0.8), (0.08, 0.6), (0.17, 0.9)):
        place(out, bp(white(r, int(0.15 * SR)), 1200, 4500) * np.exp(-T(0.15) / 0.02), t0, a)
    d = 0.7
    tt = T(d)
    place(out, formant_pulse(55 + 25 * tt / d, 500 + 300 * tt / d, 150) * np.sin(np.pi * tt / d) * 0.5, 0.1)
    fall = sweep_noise(r, 0.9, lambda tc: 2000 * np.exp(-tc * 1.2) + 300, 1.0) * np.sin(np.pi * np.linspace(0, 1, int(0.9 * SR))) ** 1.5
    place(out, fall, 0.3, 0.7)
    place(out, np.tanh(2.5 * chirp(0.9, 120, 40, 0.08, 0.22)) + 0.5 * lp(white(r, int(0.9 * SR)), 250) * np.exp(-T(0.9) / 0.06), 1.15, 1.0)
    place(out, crackle(r, 1.2, 70, 0.005, 2000, 8000) * np.exp(-T(1.2) / 0.5), 1.25, 0.5)
    return out


@fx("crash", tags="crash smash break")
def _(r):
    """crashing debris"""
    d = 1.6
    t = T(d)
    x = bp(white(r, len(t)), 300, 7000) * env_ad(t, 0.002, 0.14)
    for k in range(8):
        place(x, bell(r.uniform(900, 4200), 0.4, 0.07, ((1, 1), (2.7, 0.4))), r.uniform(0.02, 0.6), r.uniform(0.2, 0.5))
    return x


@fx("ship-horn", tags="ship horn foghorn blast")
def _(r):
    """ship horn: two-tone low blast"""
    d = 2.2
    t = T(d)
    env = np.clip(t / 0.14, 0, 1) * np.clip((1.45 - t) / 0.55, 0, 1) * (t < 1.45)
    x = harm(np.full(len(t), 123.0), lambda k: 1 / k ** 0.8, cutoff=1500, nmax=20)
    x += 0.8 * harm(np.full(len(t), 155.6), lambda k: 1 / k ** 0.8, cutoff=1500, nmax=20)
    x = x * env + 0.05 * lp(white(r, len(t)), 700) * env
    return reverb(r, x, 1.0, 0.18)


@fx("sad-trombone", tags="trombone sad fail wah")
def _(r):
    """wah-wah-wah-waaah muted trombone"""
    notes = [(233.1, 0.5, 233.1), (220.0, 0.5, 220.0), (207.7, 0.5, 207.7), (196.0, 1.4, 170.0)]
    out = np.zeros(int(3.2 * SR))
    t0 = 0.0
    for i, (f0, d, f1) in enumerate(notes):
        t = T(d)
        f = f0 + (f1 - f0) * (t / d) ** 2
        if i == 3:
            f = f * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * t) * np.clip(t / 0.5, 0, 1))
        cut = 350 + 1300 * np.sin(np.pi * np.clip(t / (0.42 if i < 3 else 1.2), 0, 1)) ** 1.5
        x = harm(f, lambda k: 1 / k ** 0.7, cutoff=cut, nmax=22)
        env = np.clip(t / 0.05, 0, 1) * np.clip((d - t) / (0.08 if i < 3 else 0.35), 0, 1)
        place(out, x * env, t0)
        t0 += d + (0.0 if i < 3 else 0)
    return reverb(r, out, 0.7, 0.1)


@fx("anxious-cello-sting", tags="cello sting tension anxious strings")
def _(r):
    """tense low cello sting (minor second swell)"""
    d = 3.6
    t = T(d)
    env = np.clip(t / 0.9, 0, 1) ** 1.5 * np.clip((d - t) / 1.4, 0, 1)
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.4 * t) * np.clip(t / 1.0, 0, 1)
    x = harm(146.8 * vib, lambda k: 1 / k, cutoff=900 + 600 * t / d, nmax=22)
    x += 0.8 * harm(155.6 * vib * (1 + 0.001), lambda k: 1 / k, cutoff=900 + 600 * t / d, nmax=22)
    x += 0.1 * bp(white(r, len(t)), 200, 1800) * env
    return reverb(r, x * env, 1.0, 0.15)


@fx("elephant-trumpet", tags="elephant trumpet animal")
def _(r):
    """cartoon elephant trumpet"""
    d = 1.7
    t = T(d)
    f = 300 + 320 * (1 - np.exp(-t / 0.12)) - 220 * np.clip((t - 1.0) / 0.7, 0, 1) ** 1.5
    f = f * (1 + 0.012 * np.sin(2 * np.pi * 7 * t) * np.clip(t / 0.5, 0, 1))
    x = harm(f, lambda k: 1 / k ** 0.6, nmax=30)
    x = formants(x, [(900, 250, 1.0), (1700, 350, 0.8), (3200, 500, 0.3)])
    x += 0.4 * lp(white(r, len(t)), 1500) * np.exp(-t / 0.15) * (0.5 + 0.5 * np.sin(2 * np.pi * 70 * t))
    env = np.clip(t / 0.05, 0, 1) * np.clip((d - t) / 0.35, 0, 1)
    return lp(x * env, 6000)


@fx("owl", tags="owl hoot night bird")
def _(r):
    """owl: hoo, hoo-hoooo"""
    out = np.zeros(int(2.6 * SR))
    for t0, d in ((0.0, 0.35), (0.6, 0.3), (1.0, 0.8)):
        t = T(d)
        f = 430 - 45 * t / d
        x = (np.sin(phase(f)) + 0.2 * np.sin(2 * phase(f))) * np.clip(t / 0.06, 0, 1) * np.clip((d - t) / 0.18, 0, 1)
        place(out, x * (1 + 0.04 * np.sin(2 * np.pi * 5 * t)), t0)
    return reverb(r, out, 1.0, 0.2)


@fx("thinking-hum", tags="hum think hmm")
def _(r):
    """pondering 'hmmm'"""
    d = 2.2
    t = T(d)
    f = 190 + 40 * np.sin(np.pi * t / d * 0.9)
    f = f * (1 + 0.012 * np.sin(2 * np.pi * 5 * t) * np.clip(t / 0.6, 0, 1))
    x = harm(f, lambda k: 1 / k ** 1.2, cutoff=700, nmax=14)
    x = formants(x, [(260, 80, 1.0), (1100, 200, 0.2)])
    return x * np.clip(t / 0.2, 0, 1) * np.clip((d - t) / 0.4, 0, 1)


@fx("sizzle", tags="sizzle fry electric spark")
def _(r):
    """sizzling leak"""
    d = 1.8
    t = np.linspace(0, 1, int(d * SR))
    x = hp(white(r, len(t)), 3500) * 0.3 * np.sin(np.pi * t ** 0.7) + crackle(r, d, 180, 0.003, 3000, 10000) * 0.8
    return lp(x, 9500)


@fx("fizzle", tags="fizzle fade out leak")
def _(r):
    """fizzle-out of leaking signal"""
    d = 1.5
    t = T(d)
    x = bp(white(r, len(t)), 2500, 8000) * 0.4 * np.exp(-t / 0.45) + crackle(r, d, 120, 0.003, 3500, 10000) * np.exp(-t / 0.5)
    place(x, chirp(0.4, 900, 200, 0.2, 0.2) * 0.4, 0.05)
    return x


@fx("wrong-buzz", tags="buzz wrong incorrect error no")
def _(r):
    """game-show 'wrong' double buzz (soft)"""
    out = np.zeros(int(1.0 * SR))
    for t0, d, f in ((0.0, 0.22, 140.0), (0.3, 0.45, 110.0)):
        t = T(d)
        x = harm(np.full(len(t), f), lambda k: (1 / k) if k % 2 else 0, cutoff=1400, nmax=19)
        place(out, x * np.clip(t / 0.01, 0, 1) * np.clip((d - t) / 0.04, 0, 1), t0)
    return out


@fx("buzz", tags="buzz generic")
def _(r):
    """short soft buzz"""
    t = T(0.5)
    x = harm(np.full(len(t), 160.0), lambda k: 1 / k, cutoff=1500, nmax=20)
    return x * np.clip(t / 0.01, 0, 1) * np.clip((0.5 - t) / 0.06, 0, 1)


@fx("sneeze", tags="sneeze achoo cartoon")
def _(r):
    """cartoon 'ah... choo!' (inhale, burst)"""
    out = np.zeros(int(1.3 * SR))
    d = 0.5
    t = T(d)
    inh = sweep_noise(r, d, lambda tc: 900 + 900 * np.clip(tc / d, 0, 1), 0.8) * (np.clip(t / d, 0, 1) ** 2.2)
    place(out, inh, 0, 0.6)
    place(out, chirp(0.5, 520, 700, 0.3, 0.3) * np.clip(T(0.5) / 0.4, 0, 1) * 0.15, 0.0)
    d2 = 0.4
    t2 = T(d2)
    b = formants(white(r, len(t2)), [(900, 250, 1.0), (2200, 500, 0.7), (4500, 900, 0.3)]) * env_ad(t2, 0.006, 0.07)
    place(out, b, 0.62, 1.0)
    place(out, np.tanh(2 * chirp(0.3, 220, 80, 0.04, 0.07)), 0.62, 0.5)
    return out


@fx("cable-twang", tags="cable twang string pluck taut")
def _(r):
    """taut cable pluck with downward twang"""
    d = 1.6
    t = T(d)
    f = 196 * (1 + 0.06 * np.exp(-t / 0.06))
    x = sum((1 / k ** 1.1) * np.sin(k * phase(f)) * np.exp(-t / (0.5 / (1 + 0.3 * k))) for k in range(1, 14))
    return x * (1 - np.exp(-t / 0.001))


# ---------- crowds / voices
def _voices(r, n_samples, count, lo, hi, vowel, babble=False, dur=None):
    t = np.arange(n_samples) / SR
    out = np.zeros(n_samples)
    for _ in range(count):
        f = r.uniform(lo, hi) * (1 + 0.02 * np.sin(2 * np.pi * r.uniform(3, 6) * t + r.uniform(0, 6)))
        v = harm(f, lambda k: 1 / k, nmax=14)
        if babble:
            v = v * smooth_rand(r, n_samples, r.uniform(2, 5)) ** 2.5
        out += v
    return formants(out, vowel)


AAH = [(730, 110, 1.0), (1090, 140, 0.8), (2440, 250, 0.35)]


@fx("crowd-cheer", tags="crowd cheer happy applause")
def _(r):
    """small crowd cheering"""
    d = 3.0
    n = int(d * SR)
    t = np.linspace(0, 1, n)
    v = _voices(r, n, 28, 160, 420, AAH)
    env = np.sin(np.pi * np.clip(t, 0, 1) ** 0.6) ** 1.3
    c = crackle(r, d, 140, 0.006, 800, 6000) * 1.2
    return reverb(r, (unit(v) * 0.8 + unit(c) * 0.18) * env, 0.6, 0.15)


@fx("crowd-murmur", kind="bed", tags="crowd murmur chatter people")
def _(r):
    """bed: low crowd chatter"""
    return make_loop(lambda n: _voices(r, n, 22, 100, 260, [(500, 120, 1.0), (1000, 200, 0.7), (2300, 300, 0.2)], babble=True)
                     + 0.2 * lp(pink(r, n), 900), 10.0, 1.0)


# ---------- beds (loops: seamless when tiled)
@fx("jungle-ambience", kind="bed", tags="jungle forest birds insects ambience nature")
def _(r):
    """bed: hot wet forest: insects, a few birds, low air"""
    L = 12.0

    def gen(n):
        t = np.arange(n) / SR
        x = 0.30 * unit(lp(pink(r, n), 1400))
        x += 0.035 * unit(bp(white(r, n), 3300, 5600)) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.25 * t))
        for _ in range(14):
            t0, d = r.uniform(0, L - 1), r.uniform(0.25, 0.6)
            tt = T(d)
            f = r.uniform(3800, 4600)
            place(x, np.sin(2 * np.pi * f * tt) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * r.uniform(24, 32) * tt))) * np.sin(np.pi * tt / d) * 0.12, t0)
        for _ in range(5):
            t0 = r.uniform(0, L - 1)
            d = 0.28
            tt = T(d)
            f = r.uniform(1800, 2400) * (1 + 0.5 * np.sin(np.pi * tt / d) * r.choice([-1, 1]) * 0.5)
            place(x, np.sin(phase(f)) * np.sin(np.pi * tt / d) ** 2 * 0.15 * (1 + 0.04 * np.sin(2 * np.pi * 30 * tt)), t0)
        return x
    return make_loop(gen, L, 1.0)


@fx("insect-buzz", kind="bed", tags="insect buzz bug fly mosquito")
def _(r):
    """bed: bug buzzing past, wandering in and out"""
    L = 6.0
    t = np.arange(int(L * SR)) / SR
    f = 205 + 14 * np.sin(2 * np.pi * 3 * t / L * 2) + 9 * np.sin(2 * np.pi * 11 * t / L)
    x = harm(f, lambda k: 1 / k ** 0.9, cutoff=1900, nmax=14)
    x *= 0.6 + 0.4 * np.sin(2 * np.pi * 85 * t)
    x *= 0.4 + 0.6 * np.sin(np.pi * t / L) ** 2
    return x + 0.05 * bp(white(r, len(t)), 800, 3000)


@fx("underwater-hum", kind="bed", tags="underwater hum ocean deep sea")
def _(r):
    """bed: muffled deep-sea hum with slow swells and distant bubbles"""
    L = 10.0

    def gen(n):
        t = np.arange(n) / SR
        x = 0.5 * np.sin(2 * np.pi * 60 * t) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.2 * t)) + 0.3 * np.sin(2 * np.pi * 90.0 * t) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.3 * t + 1))
        x += 0.18 * np.sin(2 * np.pi * 120 * t)
        x += 1.5 * lp(brown(r, n), 220) / (np.std(lp(brown(r, n), 220)) + 1e-9) * 0.12
        for _ in range(5):
            place(x, chirp(0.25, 700, 320, 0.05, 0.06, atk=0.005) * 0.08, r.uniform(0, L - 0.5))
        return lp(x, 900)
    return make_loop(gen, L, 1.2)


@fx("wind", kind="bed", tags="wind breeze air outdoors")
def _(r):
    """bed: steady wind with slow gusts"""
    L = 10.0

    def gen(n):
        x = sweep_noise(r, n / SR, lambda tc: 350 + 300 * np.sin(2 * np.pi * tc / 6.5) + 120 * np.sin(2 * np.pi * tc / 2.3 + 1), 1.4, n)
        t = np.arange(n) / SR
        return x * (0.55 + 0.45 * np.sin(2 * np.pi * t / 4.0 + 0.5) * np.sin(2 * np.pi * t / 7.0))
    return make_loop(gen, L, 1.2)


@fx("engine-rumble", kind="bed", tags="engine rumble ship diesel motor")
def _(r):
    """bed: low ship-engine chug"""
    L = 6.0
    t = np.arange(int(L * SR)) / SR
    chug = np.zeros(len(t))
    k = chirp(0.2, 70, 50, 0.04, 0.07)
    for i in range(int(L * 9)):
        place_wrap(chug, k, i / 9.0, 0.8 + 0.2 * np.sin(i * 1.7))
    x = chug + 0.5 * lp(white(r, len(t)), 180) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * t))
    x += 0.25 * np.sin(2 * np.pi * 54 * t) + 0.1 * np.sin(2 * np.pi * 108 * t)
    return np.tanh(1.6 * x)


@fx("deep-rumble", kind="bed", tags="rumble deep low sea floor sinking")
def _(r):
    """bed: deep rumbling that swells"""
    L = 8.0

    def gen(n):
        t = np.arange(n) / SR
        x = 3 * lp(brown(r, n), 95) / (np.std(brown(r, n)) + 1e-9) * 0.05
        x = x / (np.std(x) + 1e-9) + 0.45 * bp(pink(r, n), 90, 280) / (np.std(bp(pink(r, n), 90, 280)) + 1e-9)
        return np.tanh(0.9 * x) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.25 * t))
    return make_loop(gen, L, 1.0)


@fx("low-drone", kind="bed", tags="drone dark tension low")
def _(r):
    """bed: dark low drone with slow beating (twist tension)"""
    L = 8.0
    t = np.arange(int(L * SR)) / SR
    x = np.sin(2 * np.pi * 55 * t) + 0.7 * np.sin(2 * np.pi * 82.5 * t + 1) + 0.6 * np.sin(2 * np.pi * 110.125 * t + 2)
    x += 0.3 * np.sin(2 * np.pi * 165 * t + 0.5) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.25 * t))
    x += 0.2 * np.sin(2 * np.pi * 220.25 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.125 * t))
    return np.tanh(0.8 * x) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.125 * t))


@fx("cable-pay-out", kind="bed", tags="cable rope pay out winch ratchet ship")
def _(r):
    """bed: cable running out over a ship's stern: ratchet ticks over a hum"""
    L = 5.0
    t = np.arange(int(L * SR)) / SR
    x = np.zeros(len(t))
    k = click(r, 1400, 0.008, 0.07, 0.9, 480)
    for i in range(int(L * 14)):
        place_wrap(x, k, i / 14.0, 0.7 + 0.3 * np.sin(i * 2.3))
    x += 0.35 * np.sin(2 * np.pi * 85 * t) + 0.12 * np.sin(2 * np.pi * 170 * t)
    x += 0.15 * lp(white(r, len(t)), 700) * (0.7 + 0.3 * np.sin(2 * np.pi * 2 * t))
    return x


@fx("ship-creak", kind="bed", tags="ship creak hull wood timbers")
def _(r):
    """bed: ship timbers creaking over a low sway"""
    L = 8.0

    def gen(n):
        x = 0.25 * lp(brown(r, n), 120) / 0.5
        t = np.arange(n) / SR
        x += 0.1 * np.sin(2 * np.pi * 0.125 * t) * lp(pink(r, n), 250) / 40
        for t0, d in ((0.6, 0.9), (3.1, 0.7), (5.4, 1.1)):
            tt = T(d)
            f = 32 + 38 * np.sin(np.pi * tt / d) ** 2 + 5 * np.sin(2 * np.pi * 9 * tt)
            place(x, formant_pulse(f, 450 + 350 * tt / d, 130) * np.sin(np.pi * tt / d) ** 1.5 * 0.5, t0)
        return x
    return make_loop(gen, L, 1.0)


# =====================================================================  synthesis + normalisation
def _active_rms_db(x: np.ndarray) -> float:
    w = int(0.05 * SR)
    n = len(x) // w
    if n == 0:
        return -90.0
    p = (x[:n * w].reshape(n, w) ** 2).mean(axis=1)
    keep = p > p.max() * 0.01          # within 20 dB of the loudest 50 ms
    return float(10 * np.log10(p[keep].mean() + 1e-20))


def synth(name: str) -> np.ndarray:
    e = EFFECTS[name]
    r = _rng(name)
    x = np.asarray(e["fn"](r), dtype=np.float64)
    x = np.nan_to_num(x)
    x = x - np.mean(x) if e["kind"] == "bed" else x
    x = hp(x, 25, 2) if e["kind"] == "bed" else x
    x = lp(x, 14000, 2)                                     # never harsh above 14 kHz
    if e["kind"] == "oneshot":
        x = fade(x, 1.5, 25)
    peak = np.max(np.abs(x)) + 1e-12
    return (x / peak * 10 ** (PEAK_DB / 20)).astype(np.float32)


def write_wav(path: Path, x: np.ndarray) -> None:
    pcm = np.clip(np.round(x * 32767), -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as w:
        assert w.getframerate() == SR and w.getnchannels() == 1, f"{path}: expected 48 kHz mono"
        return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768


def sfx_dir(ep: Path) -> Path:
    return ep / "work" / "sfx"


def build_library(ep: Path, names=None, force=False, quiet=False) -> dict:
    d = sfx_dir(ep)
    d.mkdir(parents=True, exist_ok=True)
    meta_path = d / "library.json"
    meta = load_json(meta_path, {}) or {}
    if meta.get("version") != SFX_VERSION:
        meta = {"version": SFX_VERSION, "sr": SR, "effects": {}}
        force = True
    for name in (names or sorted(EFFECTS)):
        wav = d / f"{name}.wav"
        if wav.exists() and not force and name in meta["effects"]:
            continue
        x = synth(name)
        write_wav(wav, x)
        rms = _active_rms_db(x.astype(np.float64))
        meta["effects"][name] = {
            "kind": EFFECTS[name]["kind"], "dur": round(len(x) / SR, 3),
            "peak_db": round(float(20 * np.log10(np.max(np.abs(x)) + 1e-12)), 2),
            "rms_active_db": round(rms, 2),
            "trim_db": round(min(0.0, REF_RMS_DB - rms), 2),
            "desc": EFFECTS[name]["doc"],
        }
        if not quiet:
            print(f"  built {name:22s} {meta['effects'][name]['dur']:5.2f}s  peak {meta['effects'][name]['peak_db']:6.1f}  "
                  f"rms {rms:6.1f}  trim {meta['effects'][name]['trim_db']:6.1f}", flush=True)
    save_json(meta_path, meta)
    return meta


# =====================================================================  cue parsing / resolving
CUE_RE = re.compile(r"^\s*(?P<name>[A-Za-z0-9_][A-Za-z0-9_\- ]*?)\s*(?:@\s*(?P<when>[^\s,]+))?\s*(?P<db>[+-]?\d+(?:\.\d+)?)?\s*(?:dB)?\s*$", re.I)
ALIASES = {
    "swoosh": "whoosh", "water-drop": "drip", "droplet": "drip", "bell": "ship-bell", "ship-horn-blast": "ship-horn",
    "foghorn": "ship-horn", "clap": "slow-clap", "clapping": "applause", "cheer": "crowd-cheer", "cheering": "crowd-cheer",
    "rain": "raindrop-ping", "trombone": "sad-trombone", "fail": "sad-trombone", "ka-ching": "cash-register",
    "cha-ching": "cash-register", "ambience": "jungle-ambience", "forest": "jungle-ambience", "birds": "jungle-ambience",
    "bug": "insect-buzz", "insects": "insect-buzz", "tick-tock": "tick", "clock": "tick", "scribble": "pencil-scribble",
    "rustle": "leaf-rustle", "crack": "tree-fall", "wave": "wave-slap", "waves": "wave-slap", "sonar": "sonar-ping",
    "ping": "sonar-ping", "ok": "ding", "success": "new-era-chime", "wrong": "wrong-buzz", "error": "wrong-buzz",
    "explosion": "boom", "stomp": "heavy-thud", "bump": "thud", "gust": "wind-gust", "breeze": "wind", "chirp": "jungle-ambience",
    "hum": "underwater-hum", "rumble": "deep-rumble", "motor": "machine-whirr", "twang": "cable-twang", "spring": "boing",
}
FALLBACK = "pop"


def find_effect(name: str):
    """Return (effect_name, warning|None)."""
    n = re.sub(r"[\s_]+", "-", name.strip().lower())
    if n in EFFECTS:
        return n, None
    if n in ALIASES:
        return ALIASES[n], f"unknown effect '{name}' -> alias '{ALIASES[n]}'"
    close = difflib.get_close_matches(n, EFFECTS, n=1, cutoff=0.7)
    if close:
        return close[0], f"unknown effect '{name}' -> closest '{close[0]}'"
    toks = set(n.split("-"))
    best, score = None, 0
    for k, e in EFFECTS.items():
        s = len(toks & (set(k.split("-")) | set(e["tags"]))) * 2 + len(toks & set(e["tags"]))
        if s > score:
            best, score = k, s
    if best:
        return best, f"unknown effect '{name}' -> best keyword match '{best}'"
    return FALLBACK, f"unknown effect '{name}' -> fallback '{FALLBACK}'"


def parse_cues(text: str):
    """'a@word:5 -10dB, b@40% -18dB' -> ([{name, when, db}], [problems])"""
    cues, problems = [], []
    for raw in re.split(r"\s*,\s*(?=[A-Za-z0-9_])", (text or "").strip()):
        if not raw.strip():
            continue
        m = CUE_RE.match(raw)
        if not m:
            problems.append(f"cannot parse cue {raw!r}")
            continue
        when = m["when"] or "0%"
        if m["db"] is None:
            problems.append(f"cue {raw!r} has no level -> default {DEFAULT_CUE_DB:g} dB")
        db = float(m["db"]) if m["db"] is not None else DEFAULT_CUE_DB
        if db > 0:
            problems.append(f"cue {raw!r}: level {db:g} dB is positive -> clamped to -3 dB")
            db = -3.0
        if db < -40:
            problems.append(f"cue {raw!r}: level {db:g} dB is below -40 dB -> clamped to -40 dB")
            db = -40.0
        if not re.fullmatch(r"word:\d+|\d+(?:\.\d+)?%|\d+(?:\.\d+)?s?", when, re.I):
            problems.append(f"cue {raw!r}: unknown time '{when}' -> 0%")
            when = "0%"
        cues.append({"name": m["name"].strip(), "when": when, "db": db})
    return cues, problems


def resolve_when(when: str, seg: dict, words: int, text: str, model="uniform"):
    """-> (absolute seconds on the final timeline, note|None). Same convention as render_scenes.resolve_time."""
    note = None
    sp, dur = seg["speech_start"], seg["speech"]
    w = when.lower()
    if w.endswith("%"):
        pct = float(w[:-1])
        if pct > 100:
            note, pct = f"{when} > 100% -> 100%", 100.0
        return sp + dur * pct / 100, note
    if w.startswith("word:"):
        n = int(w.split(":")[1])
        if n > words:
            note, n = f"word:{n} beyond the {words} words -> last word", words
        if model == "chars":                       # proportional to characters (spoken length), incl. pauses at punctuation
            toks = text.split()
            wts = [len(t) + (6 if re.search(r"[.?!]$", t) else 3 if re.search(r"[,;:]$", t) else 0) for t in toks]
            frac = sum(wts[:n]) / max(sum(wts), 1)
        else:                                      # 'uniform': what render_scenes.py does for visuals
            frac = n / max(words, 1)
        return sp + dur * frac, note
    s = float(w.rstrip("s"))
    if s > dur:
        note = f"{when}s is after the line ends ({dur:.1f}s) -> clamped"
        s = dur
    return sp + s, note


def estimate_timing(ep: Path, script: dict, lead_in=0.5) -> dict:
    """Exactly the arithmetic of build_timing.py, in memory (nothing is written)."""
    t, segs = lead_in, []
    for i, p in enumerate(script["paragraphs"]):
        speech = ffprobe_duration(voice_path(ep, p["id"]))
        start = t if i else 0.0
        end = t + speech + p["pause_after"]
        segs.append({"id": p["id"], "start": round(start, 3), "speech_start": round(t, 3), "speech": round(speech, 3),
                     "end": round(end, 3), "duration": round(end - start, 3)})
        t = end
    return {"total": round(t, 3), "lead_in": lead_in, "segments": segs, "estimated": True}


def load_timing(ep: Path, timing_path=None):
    p = Path(timing_path) if timing_path else ep / "work" / "timing.json"
    tm = load_json(p)
    if tm:
        return tm, f"timing.json ({p})"
    script = load_script(ep)
    return estimate_timing(ep, script), "ESTIMATE from voice files (work/timing.json not built yet; re-run after build_timing.py)"


def resolve_cues(ep: Path, timing=None, timing_source=None, model="uniform") -> dict:
    script = load_script(ep)
    if timing is None:
        timing, timing_source = load_timing(ep)
    segs = {s["id"]: s for s in timing["segments"]}
    out, warnings = [], []
    for p in script["paragraphs"]:
        seg = segs.get(p["id"])
        if not p.get("sound"):
            continue
        if seg is None:
            warnings.append(f"{p['id']}: no timing segment -> cues skipped")
            continue
        words = len(p["tts_text"].split())
        cues, problems = parse_cues(p["sound"])
        warnings += [f"{p['id']}: {x}" for x in problems]
        for i, c in enumerate(cues, 1):
            eff, w = find_effect(c["name"])
            if w:
                warnings.append(f"{p['id']}: {w}")
            at, note = resolve_when(c["when"], seg, words, p["tts_text"], model)
            if note:
                warnings.append(f"{p['id']}: {c['name']}: {note}")
            kind = EFFECTS[eff]["kind"]
            cue = {"id": f"{p['id']}-{i}", "paragraph": p["id"], "name": c["name"], "effect": eff, "kind": kind,
                   "when": c["when"], "at": round(at, 3), "db": c["db"]}
            if kind == "bed":
                cue["until"] = round(seg["end"], 3)
                if cue["until"] - cue["at"] < 1.5:
                    cue["until"] = round(min(timing["total"], cue["at"] + 1.5), 3)
                    warnings.append(f"{p['id']}: bed '{eff}' starts {seg['end'] - at:.1f}s before the paragraph ends -> extended to 1.5 s")
            if at > timing["total"]:
                warnings.append(f"{p['id']}: cue {c['name']} at {at:.1f}s is past the end of the video")
            out.append(cue)
    out.sort(key=lambda c: (c["at"], c["id"]))
    return {"episode": ep.name, "sample_rate": SR, "word_model": model, "timing_source": timing_source,
            "total": timing["total"], "cue_count": len(out), "warnings": warnings, "cues": out}


# =====================================================================  mixing
def _envelope(x, win=0.02):
    n = int(win * SR)
    m = len(x) // n
    e = np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(axis=1))
    return e


def duck_gain(voice: np.ndarray, depth_db: float, atk=0.04, rel=0.4) -> np.ndarray:
    """Per-sample gain (1.0 .. 10^-depth/20): lowered while the voice speaks (smoothed)."""
    win = 0.02
    e = _envelope(voice, win)
    thr = max(np.percentile(e, 98) * 10 ** (-32 / 20), 1e-5)
    speaking = (e > thr).astype(np.float64)
    # smooth with different attack/release (one-pole, frame rate)
    a_a, a_r = np.exp(-win / atk), np.exp(-win / rel)
    s, y = 0.0, np.zeros_like(speaking)
    for i, v in enumerate(speaking):
        a = a_a if v > s else a_r
        s = a * s + (1 - a) * v
        y[i] = s
    g = 10 ** (-depth_db * y / 20)
    per = np.repeat(g, int(win * SR))
    if len(per) < len(voice):
        per = np.pad(per, (0, len(voice) - len(per)), constant_values=g[-1] if len(g) else 1.0)
    return per[:len(voice)]


def render_sfx_layers(cues: list[dict], ep: Path, total_samples: int, master_db=MASTER_DB):
    """-> (oneshot_layer, bed_layer) float arrays at SR, before ducking."""
    lib = load_json(sfx_dir(ep) / "library.json", {})
    if lib.get("version") != SFX_VERSION:
        sys.exit("sfx library missing/outdated: run `pipeline/heavy.sh python3 pipeline/sfx.py EP build` first")
    one, bed = np.zeros(total_samples), np.zeros(total_samples)
    cache = {}
    for c in cues:
        name = c["effect"]
        if name not in cache:
            wav = sfx_dir(ep) / f"{name}.wav"
            if not wav.exists():
                sys.exit(f"missing {wav}: run `sfx.py EP build`")
            cache[name] = read_wav(wav)
        x = cache[name]
        trim = lib["effects"][name]["trim_db"]
        gain = 10 ** ((c["db"] + trim + master_db) / 20)
        i0 = int(round(c["at"] * SR))
        if i0 >= total_samples:
            continue
        if c["kind"] == "bed":
            n = int(round((c["until"] - c["at"]) * SR))
            n = min(n, total_samples - i0)
            y = np.resize(x, n).astype(np.float64) if len(x) < n else x[:n].astype(np.float64)
            fi, fo = min(n // 2, int(0.6 * SR)), min(n // 2, int(1.0 * SR))
            y[:fi] *= np.linspace(0, 1, fi)
            y[-fo:] *= np.linspace(1, 0, fo)
            bed[i0:i0 + n] += gain * y
        else:
            n = min(len(x), total_samples - i0)
            y = x[:n].astype(np.float64)
            if n < len(x):
                f = min(n, int(0.05 * SR)); y[-f:] *= np.linspace(1, 0, f)
            one[i0:i0 + n] += gain * y
    return one, bed


def mix_with_sfx(voice: np.ndarray, cues: list[dict], ep: Path, master_db=MASTER_DB,
                 duck_one=DUCK_ONESHOT_DB, duck_bed=DUCK_BED_DB):
    """voice: float32 mono at SR (-1..1). Returns (mix, stats) with sfx ducked under the voice."""
    n = len(voice)
    one, bed = render_sfx_layers(cues, ep, n, master_db)
    one_d = one * duck_gain(voice, duck_one, atk=0.05, rel=0.25)
    bed_d = bed * duck_gain(voice, duck_bed, atk=0.08, rel=0.6)
    sfx = one_d + bed_d
    out = voice.astype(np.float64) + sfx
    # stats (dB): RMS of each layer over the frames where it is audible (> -60 dBFS) vs. the voice while speaking
    e_v = _envelope(voice)
    thr = max(np.percentile(e_v, 98) * 10 ** (-32 / 20), 1e-5)

    def active_rms_db(layer):
        e = _envelope(layer)
        m = min(len(e), len(e_v))
        on = e[:m] > 1e-3
        return float(10 * np.log10((e[:m][on] ** 2).mean() + 1e-20)) if on.any() else -120.0
    voice_rms = float(10 * np.log10((e_v[e_v > thr] ** 2).mean() + 1e-20))
    pk = lambda x: round(float(20 * np.log10(np.abs(x).max() + 1e-12)), 1)
    stats = {
        "voice_rms_db_speaking": round(voice_rms, 1), "voice_peak_db": pk(voice),
        "oneshot_rms_db_when_playing": round(active_rms_db(one_d), 1),
        "bed_rms_db_when_playing": round(active_rms_db(bed_d), 1),
        "oneshot_below_voice_db": round(voice_rms - active_rms_db(one_d), 1),
        "bed_below_voice_db": round(voice_rms - active_rms_db(bed_d), 1),
        "sfx_peak_db": pk(sfx), "oneshot_peak_below_voice_peak_db": round(pk(voice) - pk(one_d), 1),
        "mix_peak_db_before_loudnorm": pk(out),
    }
    return out.astype(np.float32), stats


# =====================================================================  CLI
def _hdr(s):
    print(f"\n== {s}")


def cmd_check(ep: Path, a, write=False):
    script = load_script(ep)
    timing, src = load_timing(ep, a.timing)
    res = resolve_cues(ep, timing, src, a.word_model)
    names = sorted({c["effect"] for c in res["cues"]})
    print(f"{res['cue_count']} cues parsed from {sum(1 for p in script['paragraphs'] if p.get('sound'))} paragraphs; "
          f"{len(names)} distinct effects used; library has {len(EFFECTS)} effects")
    print("timing:", src)
    unknown = [c["name"] for c in res["cues"] if c["name"] != c["effect"]]
    print(f"exact-name matches: {res['cue_count'] - len(unknown)}/{res['cue_count']}")
    for w in res["warnings"]:
        print("WARN", w)
    print(f"{len(res['warnings'])} warnings")
    if write:
        final = ep / "final"
        final.mkdir(exist_ok=True)
        save_json(final / "sfx-cues.json", res)
        print("wrote", final / "sfx-cues.json")
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode")
    ap.add_argument("cmd", choices=["list", "build", "resolve", "check", "preview"])
    ap.add_argument("name", nargs="?")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--all", action="store_true", help="build: every effect (default: every effect)")
    ap.add_argument("--timing", help="timing.json to use instead of work/timing.json")
    ap.add_argument("--word-model", choices=["uniform", "chars"], default="uniform",
                    help="how word:N maps to time (uniform = same as render_scenes.py)")
    a = ap.parse_args()
    ep = episode_dir(a.episode)
    if a.cmd == "list":
        for k in sorted(EFFECTS):
            print(f"{k:22s} {EFFECTS[k]['kind']:8s} {EFFECTS[k]['doc']}")
        print(len(EFFECTS), "effects")
    elif a.cmd == "build":
        names = [a.name] if a.name else None
        meta = build_library(ep, names, a.force)
        print(f"{len(meta['effects'])} effects in {sfx_dir(ep)}")
    elif a.cmd == "preview":
        build_library(ep, [a.name], False, True)
        print(sfx_dir(ep) / f"{a.name}.wav")
    elif a.cmd == "check":
        cmd_check(ep, a, write=False)
    elif a.cmd == "resolve":
        cmd_check(ep, a, write=True)


if __name__ == "__main__":
    main()
